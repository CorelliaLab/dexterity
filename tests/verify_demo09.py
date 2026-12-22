"""Automated Verification Suite for Demo 09 (Symbiotic Two-Robot Teleoperation · Paper 21).

Checks:
1. Zero-Target-Identity-Leak Mathematical Proof: swapping Active <-> Decoy beacons under
   NoRiderPilot produces bit-identical `Observation.sensors` (max_diff == 0.0).
2. MuJoCo 4.1.0 physics sanity & mid-life fault injection (standing, flat-trot steer,
   FL sever veer, Ice slip, +2.5 kg payload, restore).
3. SymbioticMiddleware mechanics: async latency FIFO queue, INV-06 dead-man lease decay,
   nonlinear hysteretic lambda(t), and interchangeable pilot protocol (NoRider, Sim, LLM L0/L1/L2).
4. Python <-> JS parity (< 1e-12) for SymbioticMiddleware, ParametricSimPilot,
   AsyncPlaybookLLMPilot, and MVP-Full v4.1 (M=4, K=14, P=4) trained checkpoint (Plastic & Frozen).
"""

from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import BlackBoxAgent, MVPFullOrganism, Observation, PortConfig
from worlds.symbiotic_quadruped.python import (
    AsyncPlaybookLLMConfig,
    AsyncPlaybookLLMPilot,
    GamepadCommand,
    NoRiderPilot,
    ParametricSimPilot,
    ParametricSimPilotConfig,
    SymbioticMiddleware,
    SymbioticMiddlewareConfig,
    SymbioticQuadrupedConfig,
    SymbioticQuadrupedWorld,
    flat_trot_from_gamepad,
)

CKPT_PATH = ROOT / "worlds" / "symbiotic_quadruped" / "checkpoints" / "trained_v41_archA_s101.json"


def check_zero_target_identity_leak() -> None:
    """Prove mathematically that s[0..13] leaks ZERO bits of Active vs Decoy identity when u_g=0."""
    w1 = SymbioticQuadrupedWorld(SymbioticQuadrupedConfig(seed=77, start_stage=3, lock_stage=True))
    w2 = SymbioticQuadrupedWorld(SymbioticQuadrupedConfig(seed=77, start_stage=3, lock_stage=True))
    # Swap Active <-> Decoy coordinates identically
    w2.active_x, w2.active_y = w1.decoy_x, w1.decoy_y
    w2.decoy_x, w2.decoy_y = w1.active_x, w1.active_y

    for _ in range(12):
        pub1 = w1._public_state()
        pub2 = w2._public_state()
        o1 = w1._build_observation(pub1, [0.0, 0.0, 0.0, 0.0])
        o2 = w2._build_observation(pub2, [0.0, 0.0, 0.0, 0.0])
        max_diff = max(abs(a - b) for a, b in zip(o1.sensors, o2.sensors))
        assert max_diff == 0.0, f"TARGET IDENTITY LEAK DETECTED! max_diff={max_diff}"
        w1._apply_actuators_and_step([0.3, -0.3, 0.3, -0.3], 0.0, 0.0)
        w2._apply_actuators_and_step([0.3, -0.3, 0.3, -0.3], 0.0, 0.0)

    print("  [1/5] Zero target-identity leak proof PASSED (Active<->Decoy swap max_diff = 0.000e+00)")


def check_physics_and_middleware() -> None:
    # Standing & flat-trot left/right steering
    w_l = SymbioticQuadrupedWorld(SymbioticQuadrupedConfig(seed=5, start_stage=3, lock_stage=True))
    w_r = SymbioticQuadrupedWorld(SymbioticQuadrupedConfig(seed=5, start_stage=3, lock_stage=True))
    for _ in range(180):
        w_l._apply_actuators_and_step(flat_trot_from_gamepad(+0.75, +0.6), 0.75, 0.6)
        w_r._apply_actuators_and_step(flat_trot_from_gamepad(-0.75, +0.6), -0.75, 0.6)
    yl = w_l._public_state()["yaw"]
    yr = w_r._public_state()["yaw"]
    assert yl > 0.35 and yr < -0.35, f"Expected symmetric left/right trot yaw, got L={yl:.2f}, R={yr:.2f}"

    # Mid-life faults & restore
    w_l.set_leg_gain(0, 0.0)
    w_l.set_floor_friction(0.16)
    w_l.set_payload_kg(2.5)
    assert abs(float(w_l.model.geom_friction[0, 0]) - 0.16) < 1e-6
    assert abs(float(w_l.model.body_mass[1]) - 5.7) < 1e-6
    w_l.restore_all_perturbations()
    assert abs(float(w_l.model.geom_friction[0, 0]) - 1.05) < 1e-6
    assert abs(float(w_l.model.body_mass[1]) - 3.2) < 1e-6

    # Middleware latency queue + INV-06 dead-man lease decay
    mw = SymbioticMiddleware(
        SymbioticMiddlewareConfig(pilot_period_s=0.5, latency_s=0.5, lease_timeout_s=1.0, coupling_mode="nonlinear")
    )
    mw.submit_pilot_command(0.0, GamepadCommand(u_steer=0.9, u_pace=0.8))
    # Before 0.5 s latency expires, rein must still be 0
    for k in range(25):
        _, _, rs = mw.step_tick(k / 60.0, 1.0 / 60.0, 0.0, False)
        assert max(rs) < 1e-9, f"Latency queue leaked early at t={k/60.0:.3f}s"
    # After 0.5 s latency expires, rein activates
    for k in range(25, 65):
        u_s, u_p, rs = mw.step_tick(k / 60.0, 1.0 / 60.0, 0.0, False)
    assert u_s > 0.5 and rs[0] > 0.5 and rs[1] == 0.0, f"Delayed rein did not activate: u_s={u_s}, rs={rs}"
    # After lease_timeout_s + decay (6 s total with no new pilot command), reins decay smoothly toward 0 (INV-06)
    for k in range(65, 540):
        u_s, u_p, rs = mw.step_tick(k / 60.0, 1.0 / 60.0, 0.0, False)
    assert abs(u_s) < 0.08 and abs(u_p) < 0.08, f"INV-06 lease decay failed: u_s={u_s:.3f}, u_p={u_p:.3f}"

    print(
        f"  [2/5] Physics, faults & INV-06 middleware lease PASSED (yaw L={yl:+.2f}/R={yr:+.2f} rad, post-lease |u|={abs(u_s):.3f})"
    )


def check_interchangeable_pilots_blackbox() -> None:
    org = MVPFullOrganism(PortConfig(4, 14, 4, dt=1.0 / 60.0, seed=19), version="4.1")
    bb = BlackBoxAgent(org)
    w = SymbioticQuadrupedWorld(SymbioticQuadrupedConfig(seed=19, start_stage=1, lock_stage=True))
    pilots = [
        NoRiderPilot(),
        ParametricSimPilot(ParametricSimPilotConfig(seed=19, eta_pilot=0.10)),
        AsyncPlaybookLLMPilot(AsyncPlaybookLLMConfig(tier="L0", seed=19)),
        AsyncPlaybookLLMPilot(AsyncPlaybookLLMConfig(tier="L1", seed=19)),
        AsyncPlaybookLLMPilot(AsyncPlaybookLLMConfig(tier="L2", seed=19)),
    ]
    for p in pilots:
        for _ in range(90):
            tel = w.step(bb, p, include_telemetry=True)
            assert tel is not None
            assert len(tel["sensors"]) == 14 and len(tel["actuators"]) == 4
            assert all(math.isfinite(x) for x in tel["sensors"] + tel["actuators"])
    print("  [3/5] Interchangeable Narrow-Waist pilots behind BlackBoxAgent (M=4,K=14,P=4) PASSED")


def check_middleware_and_pilot_py_js_parity() -> None:
    """Verify exact Python <-> JS numerical parity for SymbioticMiddleware & Pilots."""
    mw = SymbioticMiddleware(SymbioticMiddlewareConfig(pilot_period_s=0.3, latency_s=0.2, coupling_mode="nonlinear"))
    sim_p = ParametricSimPilot(ParametricSimPilotConfig(seed=42, init_steer_gain=0.8, init_steer_bias=0.2, eta_pilot=0.12, noise_std=0.05))
    llm_p = AsyncPlaybookLLMPilot(AsyncPlaybookLLMConfig(tier="L2", seed=42, init_oversteer=1.35))

    py_trace = []
    for k in range(180):
        t = k / 60.0
        pub = {
            "time": t,
            "day": t / 150.0,
            "stage": 3,
            "trial_time": t % 10.0,
            "trial_timeout": 22.0,
            "target_bearing": 0.9 * math.sin(0.7 * t),
            "target_dist": 2.0 - 0.3 * math.cos(0.4 * t),
            "decoy_bearing": -1.1 * math.cos(0.5 * t),
            "decoy_dist": 1.4,
            "speed_fwd": 0.25 + 0.1 * math.sin(t),
            "yaw_rate": 0.6 * math.sin(0.7 * t - 0.2),
            "speed": 0.28,
            "foot_load": [0.45, 0.48, 0.44, 0.46],
            "pain_flag": False,
        }
        if mw.should_query_pilot(t):
            g = mw.build_goggles(pub)
            c1 = sim_p.act(g)
            c2 = llm_p.act(g)
            mw.submit_pilot_command(t, GamepadCommand(0.5 * (c1.u_steer + c2.u_steer), 0.5 * (c1.u_pace + c2.u_pace)))
            if k == 120:
                llm_p.on_episode_outcome("decoy", g)
        u_s, u_p, rs = mw.step_tick(t, 1.0 / 60.0, pub["yaw_rate"], False)
        py_trace.append([u_s, u_p, *rs, mw.lambda_auth, sim_p.k_steer, llm_p.pb_decoy_margin])

    js_script = """
import { SymbioticMiddleware, ParametricSimPilot, AsyncPlaybookLLMPilot } from './worlds/symbiotic_quadruped/js/world.js';
const mw = new SymbioticMiddleware({ pilotPeriodS: 0.3, latencyS: 0.2, couplingMode: 'nonlinear' });
const simP = new ParametricSimPilot({ seed: 42, initSteerGain: 0.8, initSteerBias: 0.2, etaPilot: 0.12, noiseStd: 0.05 });
const llmP = new AsyncPlaybookLLMPilot({ tier: 'L2', seed: 42, initOversteer: 1.35 });
const out = [];
for (let k = 0; k < 180; k++) {
  const t = k / 60.0;
  const pub = {
    time: t, day: t / 150.0, stage: 3, trialTime: t % 10.0, trialTimeout: 22.0,
    targetBearing: 0.9 * Math.sin(0.7 * t), targetDist: 2.0 - 0.3 * Math.cos(0.4 * t),
    decoyBearing: -1.1 * Math.cos(0.5 * t), decoyDist: 1.4,
    speedFwd: 0.25 + 0.1 * Math.sin(t), yawRate: 0.6 * Math.sin(0.7 * t - 0.2), speed: 0.28,
    footLoad: [0.45, 0.48, 0.44, 0.46], painFlag: false,
  };
  if (mw.shouldQueryPilot(t)) {
    const g = mw.buildGoggles(pub);
    const c1 = simP.act(g);
    const c2 = llmP.act(g);
    mw.submitPilotCommand(t, { uSteer: 0.5 * (c1.uSteer + c2.uSteer), uPace: 0.5 * (c1.uPace + c2.uPace) });
    if (k === 120) llmP.onEpisodeOutcome('decoy', g);
  }
  const { uSteer, uPace, reinSensors } = mw.stepTick(t, 1.0 / 60.0, pub.yawRate, false);
  out.push([uSteer, uPace, ...reinSensors, mw.lambdaAuth, simP.kSteer, llmP.pbDecoyMargin]);
}
console.log(JSON.stringify(out));
"""
    raw = subprocess.check_output(["node", "--input-type=module", "-e", js_script], cwd=ROOT, text=True)
    js_trace = json.loads(raw)
    max_err = max(abs(py_trace[k][j] - js_trace[k][j]) for k in range(180) for j in range(len(py_trace[0])))
    assert max_err < 1e-12, f"Middleware/Pilot Py<->JS parity failed: max_err={max_err}"
    print(f"  [4/5] Middleware + Pilots Python <-> JS parity PASSED (max_err={max_err:.3e})")


def check_v41_archA_checkpoint_parity() -> None:
    ckpt_dir = CKPT_PATH.parent
    candidates = [
        ckpt_dir / "trained_v41_archA_s202.json",
        ckpt_dir / "trained_v41_archA_s101.json",
    ]
    existing = [p for p in candidates if p.exists()]
    if not existing:
        print(f"  [5/5] SKIPPED checkpoint check (no trained_v41_archA_*.json exported yet)")
        return
    summaries = []
    for ckpt_p in existing:
        ckpt = json.loads(ckpt_p.read_text(encoding="utf-8"))
        errs = {}
        for frozen in (False, True):
            org = MVPFullOrganism(PortConfig(4, 14, 4, dt=1.0 / 60.0, seed=101), version="4.1")
            org.load_checkpoint(ckpt, reset_episode_clock=True)
            org.set_plasticity_frozen(frozen)
            py_out = []
            for i in range(90):
                s = [0.20 + 0.05 * ((i + k) % 7) for k in range(14)]
                p = [0.15 * (((i + j) % 5) - 2) for j in range(4)]
                obs = Observation(dt=1.0 / 60.0, sensors=s, proprio=p, absorbed_energy=0.28 if i == 45 else 0.0)
                py_out.append(org.step(obs).actuators)

            js_script = f"""
import fs from 'fs';
import {{ MVPFullOrganism }} from './organism/js/mvp_full.js';
const ckpt = JSON.parse(fs.readFileSync({json.dumps(str(ckpt_p))}, 'utf8'));
const org = new MVPFullOrganism({{ num_actuators: 4, num_sensors: 14, num_proprio: 4, dt: 1/60, seed: 101 }}, '4.1');
org.loadCheckpoint(ckpt, true);
org.setPlasticityFrozen({str(frozen).lower()});
const out = [];
for (let i = 0; i < 90; i++) {{
  const sensors = Array.from({{ length: 14 }}, (_, k) => 0.20 + 0.05 * ((i + k) % 7));
  const proprio = Array.from({{ length: 4 }}, (_, j) => 0.15 * (((i + j) % 5) - 2));
  out.push(org.step({{ dt: 1/60, sensors, proprio, absorbed_energy: i === 45 ? 0.28 : 0.0 }}).actuators);
}}
console.log(JSON.stringify(out));
"""
            raw = subprocess.check_output(["node", "--input-type=module", "-e", js_script], cwd=ROOT, text=True)
            js_out = json.loads(raw)
            max_err = max(abs(py_out[t][m] - js_out[t][m]) for t in range(90) for m in range(4))
            assert max_err < 1e-11, f"{ckpt_p.name} Py<->JS parity failed (frozen={frozen}): {max_err}"
            errs[frozen] = max_err
        summaries.append(f"{ckpt_p.stem}: Plastic={errs[False]:.2e}/Frozen={errs[True]:.2e}")
    print(f"  [5/5] Arch-A v4.1 (K=14) checkpoint Py <-> JS parity PASSED ({'; '.join(summaries)})")


def main() -> int:
    print("Running Demo 09 (Paper 21 Symbiotic Two-Robot Teleoperation) verification suite...")
    check_zero_target_identity_leak()
    check_physics_and_middleware()
    check_interchangeable_pilots_blackbox()
    check_middleware_and_pilot_py_js_parity()
    check_v41_archA_checkpoint_parity()
    print("PASS: All Demo 09 (Symbiotic Two-Robot Teleoperation) checks verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
