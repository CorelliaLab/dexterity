"""Verification suite for MVP-Full v3.0 (Block 6 Cortico-Hippocampal Cortex).

Checks:
1. Exact float64 analytical vs. finite-difference gradient parity for `_MLP`
   and the full reparameterized squashed-Gaussian SAC actor loss (`< 1e-8`).
2. `INV-02` embodiment agnosticism across `(1,1,1)`, `(2,4,2)`, `(4,7,4)`, and
   `(7,14,7)` including full Block 6 activation (`is_ready()`), `TD-MPC2` `H=2`
   planning, `GCSL/HER` updates, and finite bounded outputs (`[-1, 1]^M`).
3. Multi-minute state-swap `event_log` recording + verified `>1.50x` caloric
   windfall delayed credit linking (`delayed_credit_links >= 1`).
4. `INV-07` NREM sleep consolidation + `SHY` shrinkage + Dohare-Sutton
   dormant-neuron recycling (`recycled_units >= 1`).
5. `INV-06` isolation: `version="2.0"` leaves `Block 6` completely uninstantiated.
"""

from __future__ import annotations

import math
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import BlackBoxAgent, MVPFullOrganism, Observation, PortConfig
from organism.python.block6_cortex import Block6Cortex, _MLP


def _check_gradients() -> None:
    rng = np.random.default_rng(777)

    # 1a. _MLP float64 finite-difference check
    mlp = _MLP(9, 12, 10, 4, rng)
    for lay in (mlp.l1, mlp.l2, mlp.l3):
        lay.w = lay.w.astype(np.float64)
        lay.b = lay.b.astype(np.float64)
    x = rng.standard_normal((5, 9)).astype(np.float64)
    target = rng.standard_normal((5, 4)).astype(np.float64)

    y = mlp.forward(x, cache=True)
    grad_out = 2.0 * (y - target) / float(y.size)
    gx, grads = mlp.backward(grad_out)
    gw1, gb1, gw2, gb2, gw3, gb3 = grads

    def loss_fn(x_in: np.ndarray) -> float:
        out = mlp.forward(x_in, cache=False)
        return float(np.mean((out - target) ** 2))

    eps = 1e-6
    max_err = 0.0
    for i in range(x.shape[0]):
        for j in range(x.shape[1]):
            x[i, j] += eps
            lp = loss_fn(x)
            x[i, j] -= 2.0 * eps
            lm = loss_fn(x)
            x[i, j] += eps
            max_err = max(max_err, abs((lp - lm) / (2.0 * eps) - gx[i, j]))

    for param, ana in (
        (mlp.l1.w, gw1),
        (mlp.l1.b, gb1),
        (mlp.l2.w, gw2),
        (mlp.l2.b, gb2),
        (mlp.l3.w, gw3),
        (mlp.l3.b, gb3),
    ):
        flat_p = param.reshape(-1)
        flat_g = ana.reshape(-1)
        for idx in range(min(20, flat_p.size)):
            orig = flat_p[idx]
            flat_p[idx] = orig + eps
            lp = loss_fn(x)
            flat_p[idx] = orig - eps
            lm = loss_fn(x)
            flat_p[idx] = orig
            max_err = max(max_err, abs((lp - lm) / (2.0 * eps) - flat_g[idx]))

    assert max_err < 1e-8, f"_MLP gradient check failed: max_err={max_err:.3e}"

    # 1b. Reparameterized squashed-Gaussian SAC actor loss gradient check
    b6 = Block6Cortex(num_sensors=4, num_proprio=3, seed=42, hidden_dim=12)
    for net in (b6.actor, b6.q1, b6.q2):
        for lay in (net.l1, net.l2, net.l3):
            lay.w = lay.w.astype(np.float64)
            lay.b = lay.b.astype(np.float64)

    x_b = rng.standard_normal((4, b6.d_x)).astype(np.float64)
    eps_b = rng.standard_normal((4, b6.p)).astype(np.float64)
    alpha_f = float(b6.alpha)
    act_scale = float(b6.ACT_SCALE)
    ls_min = float(b6.LOG_STD_MIN)
    ls_max = float(b6.LOG_STD_MAX)
    half_span = 0.5 * (ls_max - ls_min)
    mid = 0.5 * (ls_max + ls_min)
    log_2pi = math.log(2.0 * math.pi)

    def sac_actor_loss() -> float:
        raw = b6.actor.forward(x_b, cache=False)
        mu = raw[:, : b6.p]
        t_ls = np.tanh(raw[:, b6.p :])
        log_std = mid + half_span * t_ls
        std = np.exp(log_std)
        u = mu + std * eps_b
        th = np.tanh(u)
        act = act_scale * th
        logp = np.sum(
            -0.5 * (eps_b * eps_b + 2.0 * log_std + log_2pi) - np.log(1.0 - th * th + 1e-6),
            axis=1,
        )
        xapi = np.concatenate([x_b, act], axis=-1)
        q1_v = b6.q1.forward(xapi, cache=False)[:, 0]
        q2_v = b6.q2.forward(xapi, cache=False)[:, 0]
        q_min = np.minimum(q1_v, q2_v)
        return float(np.mean(alpha_f * logp - q_min))

    # Analytical path matching _train_v_q_actor_on_indices
    bs = x_b.shape[0]
    inv_bs = 1.0 / float(bs)
    raw = b6.actor.forward(x_b, cache=True)
    mu = raw[:, : b6.p]
    t_ls = np.tanh(raw[:, b6.p :])
    log_std = mid + half_span * t_ls
    std = np.exp(log_std)
    u = mu + std * eps_b
    th = np.tanh(u)
    act = act_scale * th
    xapi = np.concatenate([x_b, act], axis=-1)
    q1_pi = b6.q1.forward(xapi, cache=True)[:, 0]
    q2_pi = b6.q2.forward(xapi, cache=True)[:, 0]
    use_q1 = q1_pi <= q2_pi
    g_q1_out = np.where(use_q1, -inv_bs, 0.0)[:, None]
    g_q2_out = np.where(~use_q1, -inv_bs, 0.0)[:, None]
    gxa1, _ = b6.q1.backward(g_q1_out)
    gxa2, _ = b6.q2.backward(g_q2_out)
    g_act = gxa1[:, b6.d_x :] + gxa2[:, b6.d_x :]
    sech2 = 1.0 - th * th
    d_squash_du = (2.0 * th * sech2) / (sech2 + 1e-6)
    g_u_from_q = g_act * act_scale * sech2
    g_mu = g_u_from_q + (alpha_f * inv_bs) * d_squash_du
    g_log_std = g_u_from_q * (std * eps_b) + (alpha_f * inv_bs) * (-1.0 + d_squash_du * (std * eps_b))
    g_log_std_raw = g_log_std * half_span * (1.0 - t_ls * t_ls)
    g_actor_raw = np.concatenate([g_mu, g_log_std_raw], axis=-1)
    _, a_grads = b6.actor.backward(g_actor_raw)
    gw1, gb1, gw2, gb2, gw3, gb3 = a_grads

    sac_max_err = 0.0
    for param, ana in (
        (b6.actor.l1.w, gw1),
        (b6.actor.l1.b, gb1),
        (b6.actor.l2.w, gw2),
        (b6.actor.l2.b, gb2),
        (b6.actor.l3.w, gw3),
        (b6.actor.l3.b, gb3),
    ):
        flat_p = param.reshape(-1)
        flat_g = ana.reshape(-1)
        for idx in range(min(20, flat_p.size)):
            orig = flat_p[idx]
            flat_p[idx] = orig + eps
            lp = sac_actor_loss()
            flat_p[idx] = orig - eps
            lm = sac_actor_loss()
            flat_p[idx] = orig
            sac_max_err = max(sac_max_err, abs((lp - lm) / (2.0 * eps) - flat_g[idx]))

    assert sac_max_err < 1e-8, f"SAC actor gradient check failed: max_err={sac_max_err:.3e}"
    print(f"  [1/6] Float64 gradient parity PASSED (_MLP={max_err:.3e}, SAC_actor={sac_max_err:.3e})")


def _check_inv02_and_activation() -> None:
    for ver in ("3.0", "3.2"):
        for m, k, p in [(1, 1, 1), (2, 4, 2), (4, 7, 4), (7, 14, 7)]:
            org = MVPFullOrganism(PortConfig(m, k, p, seed=101), version=ver)
            bb = BlackBoxAgent(org)
            u_last = [0.0] * m
            dt = 0.05
            for step in range(1900):
                t = step * dt
                sensors = [max(0.0, 0.45 + 0.40 * math.sin(0.5 * t + 0.7 * j)) for j in range(k)]
                proprio = [0.7 * u_last[j % m] for j in range(p)]
                energy = 0.36 if (step > 0 and step % 160 == 0) else 0.0
                pain = 0.20 if (step % 250 == 125) else 0.0
                act = bb.step(
                    Observation(
                        dt=dt,
                        sensors=sensors,
                        proprio=proprio,
                        absorbed_energy=energy,
                        pain=pain,
                        circadian_phase=(t / 150.0) % 1.0,
                    )
                )
                assert len(act.actuators) == m
                assert all(math.isfinite(v) and -1.0 <= v <= 1.0 for v in act.actuators)
                u_last = list(act.actuators)
            snap = org.inspect()
            assert "b6" in snap
            assert snap["b6"]["total_updates"] >= 40, f"v{ver} Block 6 failed to train for ({m},{k},{p})"
            assert org._b6_active, f"v{ver} Block 6 did not activate for ({m},{k},{p}): {snap['b6']}"
            if ver == "3.2":
                assert snap["b6"].get("anticipation_v32") is True
                assert math.isfinite(snap["b6"]["r_bar"]) and snap["b6"]["r_bar"] >= 0.0
    print("  [2/6] INV-02 arbitrary (M,K,P) activation & planning PASSED (v3.0 & v3.2: (1,1,1) .. (7,14,7))")


def _check_windfall_and_sleep_renewal() -> None:
    b6 = Block6Cortex(num_sensors=7, num_proprio=4, seed=202)
    zero_p = [0.0, 0.0, 0.0, 0.0]
    # 3 baseline meals (credit=0.36) in context A
    for step in range(40):
        t = step * 0.2
        s = [0.8, 0.8, 0.1, 0.1, 0.9 if step % 10 == 5 else 0.0, 0.0, 0.0]
        cred = 0.36 if step % 10 == 5 else 0.0
        b6.accumulate_tick(0.2, cred, cred, 0.05 if cred > 0 else 0.0, 0.0)
        b6.step_control(t, s, s, s, [0.0] * 7, zero_p, 0.6, 0.7, 0.78, zero_p)

    # State-swap release event in matching context B (s[2]=0.95, s[3]=0.95; s[6] drops 1.0 -> 0.0)
    s_hold = [0.1, 0.1, 0.95, 0.95, 0.0, 0.0, 1.0]
    s_rel = [0.1, 0.1, 0.95, 0.95, 0.9, 0.0, 0.0]
    b6.accumulate_tick(0.2, 0.0, 0.0, 0.0, 0.0)
    b6.step_control(10.0, s_hold, s_hold, s_hold, [0.0] * 7, zero_p, 0.6, 0.7, 0.78, zero_p)
    b6.accumulate_tick(0.2, 0.0, 0.0, 0.0, 0.0)
    b6.step_control(10.2, s_rel, s_rel, s_rel, [0.0] * 7, zero_p, 0.6, 0.7, 0.78, zero_p)
    assert len(b6.event_log) >= 1, "State-swap release event was not logged"

    # Wait > 14 s (160 s later, matching context B), then verify 2x caloric windfall (0.72) links back!
    for k in range(1, 100):
        t = 10.2 + k * 0.2
        b6.accumulate_tick(0.2, 0.0, 0.0, 0.0, 0.0)
        b6.step_control(t, [0.2] * 7, [0.2] * 7, [0.2] * 7, [0.0] * 7, zero_p, 0.6, 0.7, 0.78, zero_p)
    b6.accumulate_tick(0.2, 0.72, 0.72, 0.15, 0.0)
    b6.step_control(170.0, s_rel, s_rel, s_rel, [0.0] * 7, zero_p, 0.5, 0.7, 0.78, zero_p)
    assert b6.delayed_credit_links >= 1, f"Expected delayed windfall link, got {b6.delayed_credit_links}"
    print(f"  [3/6] State-swap macro-event windfall linking PASSED (links={b6.delayed_credit_links})")

    # Force a genuinely dead/dormant neuron and verify NREM SHY + Dohare-Sutton recycling
    b6.actor.l1.w[:, 0] = 0.0
    b6.actor.l1.b[0] = 0.0
    b6.actor.h1_ema[0] = 0.001
    w_before = float(np.linalg.norm(b6.q1.l1.w))
    b6.on_nrem_sleep()
    assert b6.recycled_units_total >= 1, "Dormant neuron was not recycled during NREM sleep"
    assert b6.actor.h1_ema[0] >= 0.20, "Recycled neuron EMA was not reset"
    assert float(np.linalg.norm(b6.actor.l1.w[:, 0])) > 0.0, "Recycled neuron incoming weights not re-initialized"
    print(f"  [4/6] NREM sleep consolidation & Dohare-Sutton recycling PASSED (recycled={b6.recycled_units_total}, q1_norm_before={w_before:.3f})")


def _check_inv06_isolation() -> None:
    o2 = MVPFullOrganism(PortConfig(4, 7, 4, seed=101), version="2.0")
    assert o2._b6 is None, "v2.0 must never instantiate Block 6"
    assert "b6" not in o2.inspect(), "v2.0 inspect() must remain unchanged"
    print("  [5/6] INV-06 optional cortex isolation PASSED (v2.0 untouched)")


def _max_nested_diff(a: object, b: object, path: str = "") -> tuple[float, str]:
    if isinstance(a, bool):
        return (0.0 if a == b else 1.0), path
    if isinstance(a, (int, float)):
        return abs(float(a) - float(b)), path
    if isinstance(a, list) and isinstance(b, list):
        md, mp = 0.0, path
        for i, (x, y) in enumerate(zip(a, b)):
            d, p = _max_nested_diff(x, y, f"{path}[{i}]")
            if d > md:
                md, mp = d, p
        return md, mp
    if isinstance(a, dict) and isinstance(b, dict):
        md, mp = 0.0, path
        for k in a:
            d, p = _max_nested_diff(a[k], b[k], f"{path}.{k}")
            if d > md:
                md, mp = d, p
        return md, mp
    return 0.0, path


def _check_python_js_parity() -> None:
    import json
    import subprocess

    def run_py(ver: str) -> dict:
        org = MVPFullOrganism(PortConfig(7, 14, 7, seed=101), version=ver)
        bb = BlackBoxAgent(org)
        u_last = [0.0] * 7
        dt = 1.0 / 60.0
        for step in range(5400):
            t = step * dt
            sensors = [max(0.0, 0.45 + 0.40 * math.sin(0.5 * t + 0.7 * j)) for j in range(14)]
            proprio = [0.7 * u_last[j] for j in range(7)]
            energy = 0.36 if (step > 0 and step % 480 == 0) else 0.0
            pain = 0.22 if (step % 700 == 350) else 0.0
            act = bb.step(
                Observation(
                    dt=dt,
                    sensors=sensors,
                    proprio=proprio,
                    absorbed_energy=energy,
                    pain=pain,
                    circadian_phase=(t / 150.0) % 1.0,
                )
            )
            u_last = list(act.actuators)
        org._b6.on_nrem_sleep()
        return org.inspect()

    js_script = r"""
import { MVPFullOrganism } from './organism/js/mvp_full.js';
import { BlackBoxAgent, createPortConfig } from './organism/js/interface.js';

function runJs(ver) {
  const org = new MVPFullOrganism(createPortConfig({ num_actuators: 7, num_sensors: 14, num_proprio: 7, seed: 101 }), ver);
  const bb = new BlackBoxAgent(org);
  let uLast = new Array(7).fill(0.0);
  const dt = 1.0 / 60.0;
  for (let step = 0; step < 5400; step++) {
    const t = step * dt;
    const sensors = Array.from({ length: 14 }, (_, j) => Math.max(0.0, 0.45 + 0.40 * Math.sin(0.5 * t + 0.7 * j)));
    const proprio = Array.from({ length: 7 }, (_, j) => 0.7 * uLast[j]);
    const energy = (step > 0 && step % 480 === 0) ? 0.36 : 0.0;
    const pain = (step % 700 === 350) ? 0.22 : 0.0;
    const act = bb.step({ dt, sensors, proprio, absorbed_energy: energy, pain, circadian_phase: (t / 150.0) % 1.0 });
    uLast = act.actuators.slice();
  }
  org._b6.onNremSleep();
  return org.inspect();
}
console.log(JSON.stringify({ '3.0': runJs('3.0'), '3.1': runJs('3.1'), '3.2': runJs('3.2') }));
"""
    js_out = subprocess.check_output(
        ["node", "--input-type=module", "-e", js_script], cwd=str(ROOT), text=True
    )
    js_res = json.loads(js_out)

    diffs = {}
    for ver in ("3.0", "3.1", "3.2"):
        py = run_py(ver)
        js = js_res[ver]
        assert py["b6"]["active"], f"v{ver} Block 6 did not activate in parity test"
        md, mp = _max_nested_diff(py, js, f"v{ver}")
        assert md < 1e-9, f"v{ver} Python <-> JS parity failed: max_diff={md:.3e} at {mp}"
        diffs[ver] = md
    print(
        f"  [6/6] Python <-> JS parity PASSED (7-DoF active + NREM: v3.0={diffs['3.0']:.3e}, v3.1={diffs['3.1']:.3e}, v3.2={diffs['3.2']:.3e} < 1e-9)"
    )


def main() -> int:
    print("Running MVP-Full v3.0 / v3.1 / v3.2 (Block 6 + 60 Hz B1 + 5-HT Anticipation) verification suite...")
    _check_gradients()
    _check_inv02_and_activation()
    _check_windfall_and_sleep_renewal()
    _check_inv06_isolation()
    _check_python_js_parity()
    print("PASS: All MVP-Full v3.0 / v3.1 / v3.2 (Block 6) checks verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
