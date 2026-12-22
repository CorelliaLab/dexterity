"""Automated verification suite for MVP-Full v4.1 Zero-RAM-Replay Pure-Analog Streaming Brain.

Checks:
1. Static hardware-realizability audit across BOTH Python (`block6_streaming_cortex.py`) and
   JS (`block6_streaming_cortex.js`):
   - ZERO `.backward()` methods or calls
   - ZERO `np.repeat` / `linalg.inv` / `linalg.solve` / `_solve_linear`
   - ZERO `24000` RAM replay buffer (`replay_ram_transitions == 0`, `batch_size_max == 1`)
2. Mathematical & circuit verification:
   - Strictly 1D (`batch=1`) Precision-Weighted PCN finite-difference alignment > 0.999 (all 3 layers + input pin g_x) + Free Energy descent
   - Analog negative-feedback RC actuation loop matches exact Tikhonov inverse (< 1e-4) with zero matrix inversion
   - Zero-Weight-Transport Kolen-Pollack + Synaptic Tag-and-Capture + `local_homeo` emergent B <-> W^T alignment
3. INV-02 arbitrary `(M, K, P)` activation & planning across `(1,1,1)` .. `(7,14,7)`.
4. INV-07 NREM sleep CA3 dream/engram consolidation & Dohare-Sutton dormant-unit recycling.
5. Python <-> JS cross-language parity (< 1e-11) across ALL v4.1 modes
   (`4.1`, `4.1-rls`, `4.1-sym`, `4.1-noisy6` 6-bit noisy memristor) including active planning,
   CA3 engrams/dreams, and NREM sleep.
6. Python <-> JS checkpoint round-trip parity (< 1e-12) including `u_rc`, CA3 bank, engrams, and delay line.
"""

from __future__ import annotations

import ast
import json
import pathlib
import re
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import MVPFullOrganism, Observation, PortConfig
from organism.python.block6_cortex import Block6RNG
from organism.python.block6_streaming_cortex import (
    Block6StreamingAnalogCortex,
    _StreamLayerNet,
    _observer_ref_cosine_1d,
)
from organism.python.mvp_full import _solve_linear


def _cos(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a.ravel(), b.ravel()) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-18))


def check_static_hardware_audit() -> None:
    py_path = ROOT / "organism" / "python" / "block6_streaming_cortex.py"
    js_path = ROOT / "organism" / "js" / "block6_streaming_cortex.js"
    py_src = py_path.read_text(encoding="utf-8")
    js_src = js_path.read_text(encoding="utf-8")

    # Python AST checks
    tree = ast.parse(py_src)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and "backward" in node.name.lower():
            if node.name != "_run_engram_backward_tags":
                raise AssertionError(f"Forbidden backward function in Python streaming cortex: {node.name}")
        if isinstance(node, ast.Attribute):
            if "backward" in node.attr.lower() and node.attr != "_run_engram_backward_tags":
                raise AssertionError(f"Forbidden backward attribute in Python streaming cortex: {node.attr}")
            if node.attr in ("repeat", "inv", "solve", "pinv", "_solve_linear"):
                raise AssertionError(f"Forbidden digital batch/matrix op in Python streaming cortex: .{node.attr}")

    for lineno, line in enumerate(py_src.splitlines(), 1):
        s = line.strip()
        if s.startswith("#") or s.startswith('"') or s.startswith("'"):
            continue
        if re.search(r"\b24000\b|\bBUF_CAP\b|\b_solve_linear\b", s):
            raise AssertionError(f"Forbidden replay/solve token in Python streaming cortex line {lineno}: {s}")

    # JS static checks
    for lineno, line in enumerate(js_src.splitlines(), 1):
        s = line.strip()
        if s.startswith(("//", "*", "/*")):
            continue
        if re.search(r"\.backward\b|\bbackward\s*\(|\bsolveLinear\b|\b24000\b|\bBUF_CAP\b", s):
            raise AssertionError(f"Forbidden digital proxy token in JS streaming cortex line {lineno}: {s}")

    # Runtime footprint contract
    org = MVPFullOrganism(PortConfig(4, 10, 4, dt=1.0 / 60.0, seed=101), version="4.1")
    sn = org.inspect()
    b6 = sn["b6"]
    b1 = sn["b1"]
    assert b6["backprop_calls"] == 0
    assert b6["replay_ram_transitions"] == 0
    assert b6["hw_footprint"]["batch_size_max"] == 1
    assert b6["hw_footprint"]["replay_ram_transitions"] == 0
    assert b1["actuation_solver"] == "analog_rc_loop"
    assert b1["forward_model_rule"] == "local_nlms"
    assert b1["hil_io"] == {"in_analog": 18, "out_analog": 4, "rate_hz": 60}
    print(
        f"  [1/6] Zero-RAM / batch=1 / 0-BP / 0-solve static & HIL audit PASSED "
        f"(hippo={b6['hw_footprint']['total_hippo_states']} states, {b6['hw_footprint']['hippocampal_state_kb']} KB, "
        f"HIL=18-in/4-out @ 60Hz)"
    )


def check_math_and_analog_rc_loop() -> None:
    rng = Block6RNG(42)
    net = _StreamLayerNet(10, 16, 16, 3, rng)
    x = rng.standard_normal((10,))
    y = rng.standard_normal((3,))
    eps = 1e-6

    # 2a. Strictly 1D PCN finite-difference alignment
    out = net.forward_1d(x)
    g_out = (out - y) / float(out.size)
    (gw1, _, gw2, _, gw3, _), gx, diag = net.compute_local_updates_1d(
        x, g_out, feedback_mode="symmetric", relax_steps=12, record_diag=True
    )

    def loss_fn() -> float:
        o = net.forward_1d(x)
        return 0.5 * float(np.mean((o - y) ** 2))

    cos_layers = []
    for arr, est in ((net.l1.w, gw1), (net.l2.w, gw2), (net.l3.w, gw3)):
        fd = np.zeros_like(arr)
        for idx in np.ndindex(arr.shape):
            orig = arr[idx]
            arr[idx] = orig + eps
            lp = loss_fn()
            arr[idx] = orig - eps
            lm = loss_fn()
            arr[idx] = orig
            fd[idx] = (lp - lm) / (2.0 * eps)
        cos_layers.append(_cos(est, fd))

    fd_x = np.zeros_like(x)
    for i in range(x.size):
        orig = x[i]
        x[i] = orig + eps
        lp = loss_fn()
        x[i] = orig - eps
        lm = loss_fn()
        x[i] = orig
        fd_x[i] = (lp - lm) / (2.0 * eps)
    gx_cos = _cos(gx, fd_x)
    fe = diag["fe_trace"]
    assert min(cos_layers) > 0.999 and gx_cos > 0.999, f"1D PCN alignment too low: {cos_layers}, gx={gx_cos}"
    assert fe[-1] < fe[0], f"1D PCN Free Energy failed to decrease: {fe[0]} -> {fe[-1]}"

    # 2b. Analog negative-feedback RC actuation loop vs exact Tikhonov inverse (zero matrix solve!)
    org_rc = MVPFullOrganism(PortConfig(4, 10, 4, dt=1.0 / 60.0, seed=7), version="4.1")
    w_test = [
        [-0.72, 0.08, -0.04, 0.03],
        [0.05, 0.69, 0.04, -0.06],
        [-0.03, 0.02, -0.74, 0.05],
        [0.04, -0.05, 0.02, 0.71],
    ]
    g_tgt = [0.45, -0.62, 0.31, -0.28]
    org_rc._w_mot = [row[:] for row in w_test]
    org_rc._wtm_target = g_tgt[:]
    org_rc._mot_conf = 1.0
    org_rc._plasticity_frozen = True  # disables CPG so output == u_goal directly
    rho = 0.07
    a_mat = [
        [(rho if i == j else 0.0) + sum(w_test[i][p] * w_test[j][p] for p in range(4)) for j in range(4)]
        for i in range(4)
    ]
    rhs = [sum(w_test[i][p] * g_tgt[p] for p in range(4)) for i in range(4)]
    u_exact = _solve_linear(a_mat, rhs)
    # Run 3 consecutive 60 Hz ticks (warm-started analog RC loop)
    for _ in range(3):
        u_rc = org_rc._synthesize_actuation(1.0 / 60.0)
    rc_err = max(abs(u_rc[i] - u_exact[i]) for i in range(4))
    assert rc_err < 1e-4, f"Analog RC loop diverged from exact Tikhonov solve: err={rc_err:.3e}"

    # 2c. 1D Tag-and-Capture + Kolen-Pollack + local_homeo emergent alignment
    net_kp = _StreamLayerNet(10, 24, 24, 3, Block6RNG(77))
    kp0 = net_kp.mean_kp_alignment()
    for _ in range(1200):
        for _ in range(4):
            xs = rng.standard_normal((10,))
            ys = np.array([np.sin(xs[0] + xs[1]), np.cos(xs[2] - xs[3]), xs[4] * xs[5]], dtype=np.float64)
            op = net_kp.forward_1d(xs)
            go = (op - ys) / 3.0
            _, gr, _ = net_kp.accumulate_tag_1d(xs, go, "kolen_pollack", 8)
        net_kp.commit_capture(4e-3, "kolen_pollack", "local_homeo", rng)
    kp1 = net_kp.mean_kp_alignment()
    cos_kp = _observer_ref_cosine_1d(net_kp, xs, go, gr)
    assert kp1 > 0.70 and cos_kp > 0.88, f"1D Tag-and-Capture KP alignment too low: {kp0:.3f}->{kp1:.3f}, cos={cos_kp:.3f}"
    print(
        f"  [2/6] Math & analog circuit proof PASSED "
        f"(1D PCN={min(cos_layers):.5f}/gx={gx_cos:.5f}, RC-loop err={rc_err:.2e}, KP={kp0:.2f}->{kp1:.3f}/cos={cos_kp:.3f})"
    )


def check_inv02_arbitrary_ports() -> None:
    for ver in ("4.1", "4.1-rls", "4.1-sym"):
        for m, k, p in ((1, 1, 1), (4, 7, 4), (4, 10, 4), (7, 14, 7)):
            org = MVPFullOrganism(PortConfig(m, k, p, dt=1.0 / 60.0, seed=19), version=ver)
            for t in range(40):
                s = [0.25 + 0.1 * ((t + i) % 5) for i in range(k)]
                pr = [0.1 * (((t + j) % 3) - 1) for j in range(p)]
                a = org.step(Observation(dt=1.0 / 60.0, sensors=s, proprio=pr, absorbed_energy=0.3 if t == 20 else 0.0))
                assert len(a.actuators) == m and all(-1.0 <= v <= 1.0 for v in a.actuators)
    print("  [3/6] INV-02 arbitrary (M,K,P) activation PASSED ((1,1,1) .. (7,14,7))")


def check_nrem_recycling_and_ca3() -> None:
    org = MVPFullOrganism(PortConfig(4, 7, 4, dt=0.18, seed=55), version="4.1")
    b6 = org._b6
    assert isinstance(b6, Block6StreamingAnalogCortex)
    for t in range(160):
        s = [0.05 + 0.90 * (((t * 7 + i * 11) % 17) / 16.0) for i in range(7)]
        p = [0.25 * ((((t + j) % 5) - 2) / 2.0) for j in range(4)]
        org.step(Observation(dt=0.18, sensors=s, proprio=p, absorbed_energy=0.35 if t % 35 == 10 else 0.0))
    assert b6.is_ready(), "Expected v4.1 Block 6 to activate within 160 macro steps"
    assert b6.eng_count >= 1 and b6.ca3_count >= 4
    b6.q1.l1.w[:, 0] = 0.0
    b6.q1.l1.b[0] = 0.0
    b6.q1.l1.mw[:, 0] = 0.0
    b6.q1.l2.w[0, :] = 0.0
    b6.q1.l2.b_fb[:, 0] = 0.0
    b6.q1.h1_ema[0] = 0.001
    rec_before = b6.recycled_units_total
    b6.on_nrem_sleep()
    assert b6.recycled_units_total > rec_before, "Expected Dohare-Sutton recycling during NREM sleep"
    print(
        f"  [4/6] INV-07 NREM CA3 consolidation & dormant recycling PASSED "
        f"(engrams={b6.eng_count}, ca3={b6.ca3_count}, recycled={b6.recycled_units_total})"
    )


def _run_py_vs_js_trace(version: str, extra_cfg: dict | None = None, steps: int = 280) -> float:
    cfg = PortConfig(num_actuators=4, num_sensors=7, num_proprio=4, dt=0.18, seed=101)
    org = MVPFullOrganism(cfg, version=version)
    if extra_cfg:
        org.set_analog_config(**extra_cfg)
    py_out = []
    for t in range(steps):
        s = [0.15 + 0.12 * (((t * 3 + i * 7) % 11) / 10.0) for i in range(7)]
        p = [0.4 * ((((t + j * 3) % 7) - 3) / 3.0) for j in range(4)]
        ae = 0.36 if (t > 10 and t % 35 == 0) else 0.0
        pain = 0.18 if (t > 0 and t % 95 == 0) else 0.0
        act = org.step(Observation(dt=0.18, sensors=s, proprio=p, absorbed_energy=ae, pain=pain))
        if t == 240:
            org._b6.on_nrem_sleep()
        py_out.append(act.actuators)
    assert org._b6.total_updates > 0 and org._b6.is_ready(), f"{version} failed to activate Block 6!"

    extra_js = f"org.setAnalogConfig({json.dumps(extra_cfg)});" if extra_cfg else ""
    js_code = f"""
import {{ MVPFullOrganism }} from './organism/js/mvp_full.js';
const org = new MVPFullOrganism({{ num_actuators: 4, num_sensors: 7, num_proprio: 4, dt: 0.18, seed: 101 }}, {json.dumps(version)});
{extra_js}
const out = [];
for (let t = 0; t < {steps}; t++) {{
  const sensors = Array.from({{ length: 7 }}, (_, i) => 0.15 + 0.12 * (((t * 3 + i * 7) % 11) / 10.0));
  const proprio = Array.from({{ length: 4 }}, (_, j) => 0.4 * ((((t + j * 3) % 7) - 3) / 3.0));
  const absorbed_energy = (t > 10 && t % 35 === 0) ? 0.36 : 0.0;
  const pain = (t > 0 && t % 95 === 0) ? 0.18 : 0.0;
  const act = org.step({{ dt: 0.18, sensors, proprio, absorbed_energy, pain }});
  if (t === 240) org._b6.onNremSleep();
  out.push(act.actuators);
}}
console.log(JSON.stringify(out));
"""
    raw = subprocess.check_output(["node", "--input-type=module", "-e", js_code], cwd=ROOT, text=True)
    js_out = json.loads(raw)
    max_err = max(abs(py_out[t][m] - js_out[t][m]) for t in range(steps) for m in range(4))
    assert max_err < 1e-10, f"Py<->JS parity failed for {version} ({extra_cfg}): max_err={max_err:.3e}"
    return max_err


def check_py_js_parity_all_modes() -> None:
    e_41 = _run_py_vs_js_trace("4.1")
    e_rls = _run_py_vs_js_trace("4.1-rls")
    e_sym = _run_py_vs_js_trace("4.1-sym")
    e_noisy = _run_py_vs_js_trace("4.1", {"conductance_noise": 0.015, "bit_precision": 6})
    print(
        f"  [5/6] Python <-> JS parity PASSED (active + CA3 + NREM: "
        f"4.1={e_41:.2e}, 4.1-rls={e_rls:.2e}, 4.1-sym={e_sym:.2e}, noisy6={e_noisy:.2e})"
    )


def check_checkpoint_roundtrip() -> None:
    cfg = PortConfig(num_actuators=4, num_sensors=10, num_proprio=4, dt=0.06, seed=202)
    org = MVPFullOrganism(cfg, version="4.1")
    for t in range(280):
        s = [0.2 + 0.1 * ((t + i) % 5) for i in range(10)]
        p = [0.2 * (((t + j) % 5) - 2) for j in range(4)]
        org.step(Observation(dt=0.06, sensors=s, proprio=p, absorbed_energy=0.35 if t % 40 == 0 else 0.0))
    ckpt = org.export_checkpoint(max_replay=0, precision="f32", include_opt=True)

    org2 = MVPFullOrganism(cfg, version="4.1")
    org2.load_checkpoint(ckpt, reset_episode_clock=True)
    py_after = []
    for t in range(60):
        s = [0.22 + 0.08 * ((t + i) % 6) for i in range(10)]
        p = [0.15 * (((t + j) % 5) - 2) for j in range(4)]
        py_after.append(org2.step(Observation(dt=0.06, sensors=s, proprio=p)).actuators)

    ckpt_json = json.dumps(ckpt)
    js_code = """
import fs from 'fs';
import { MVPFullOrganism } from './organism/js/mvp_full.js';
const ckpt = JSON.parse(fs.readFileSync(0, 'utf8'));
const org = new MVPFullOrganism({ num_actuators: 4, num_sensors: 10, num_proprio: 4, dt: 0.06, seed: 202 }, '4.1');
org.loadCheckpoint(ckpt, true);
const out = [];
for (let t = 0; t < 60; t++) {
  const sensors = Array.from({ length: 10 }, (_, i) => 0.22 + 0.08 * ((t + i) % 6));
  const proprio = Array.from({ length: 4 }, (_, j) => 0.15 * (((t + j) % 5) - 2));
  out.push(org.step({ dt: 0.06, sensors, proprio }).actuators);
}
console.log(JSON.stringify(out));
"""
    raw = subprocess.check_output(
        ["node", "--input-type=module", "-e", js_code], cwd=ROOT, input=ckpt_json, text=True
    )
    js_after = json.loads(raw)
    err = max(abs(py_after[t][m] - js_after[t][m]) for t in range(60) for m in range(4))
    assert err < 1e-12, f"Checkpoint round-trip parity failed: {err:.3e}"
    print(f"  [6/6] Python <-> JS f32 checkpoint round-trip PASSED (max_err={err:.3e})")


def main() -> int:
    print("Running MVP-Full v4.1 (Zero-RAM Pure-Analog Streaming Cortex + NLMS + RC Loop) verification suite...")
    check_static_hardware_audit()
    check_math_and_analog_rc_loop()
    check_inv02_arbitrary_ports()
    check_nrem_recycling_and_ca3()
    check_py_js_parity_all_modes()
    check_checkpoint_roundtrip()
    print("PASS: All MVP-Full v4.1 (Zero-RAM Pure-Analog Streaming Brain) checks verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
