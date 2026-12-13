"""Demo 06 Verification Suite: TriFingerRigWorld physics, LIMA ethics, gait impossibility, and Python <-> JS parity."""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from organism.python.interface import Action, BlackBoxAgent, Observation, PortConfig
from organism.python.mvp_full import MVPFullOrganism
from worlds.tri_finger_rig.python.world import TriFingerRigConfig, TriFingerRigWorld


class _ConstantSingleStrokeAgent:
    """Clamps fingers tightly and pushes wrist CW forever without ever releasing."""

    def __init__(self) -> None:
        self.config = TriFingerRigWorld.PORT_SPEC

    def step(self, obs: Observation) -> Action:
        return Action(actuators=[0.85, 0.7, 0.85, 0.7, 0.85, 0.7, 1.0])


class _ScriptedGaitAgent:
    """Physically grounded cyclical gaiting controller using ONLY obs.sensors & obs.proprio."""

    def __init__(self) -> None:
        self.config = TriFingerRigWorld.PORT_SPEC
        self.phase = "grip"
        self.t_phase = 0.0

    def step(self, obs: Observation) -> Action:
        self.t_phase += obs.dt
        s = obs.sensors
        p = obs.proprio
        min_fn = min(s[0], s[1], s[2])
        max_fn = max(s[0], s[1], s[2])
        w_pos = s[9] - s[10]

        if self.phase == "grip":
            if min_fn > 0.25 or self.t_phase > 0.7:
                self.phase = "twist"
                self.t_phase = 0.0
            return Action(actuators=[0.75, 0.0, 0.75, 0.0, 0.75, 0.0, 0.0])
        elif self.phase == "twist":
            if w_pos > 0.86 or self.t_phase > 0.9:
                self.phase = "release"
                self.t_phase = 0.0
            rad_u = 0.15 if max_fn < 0.45 else -0.05
            return Action(actuators=[rad_u, 0.75, rad_u, 0.75, rad_u, 0.75, 0.95])
        elif self.phase == "release":
            if max_fn < 0.02 and self.t_phase > 0.22:
                self.phase = "unwind"
                self.t_phase = 0.0
            return Action(actuators=[-0.95, 0.0, -0.95, 0.0, -0.95, 0.0, 0.0])
        else:  # unwind
            if w_pos < -0.68 or self.t_phase > 1.0:
                self.phase = "grip"
                self.t_phase = 0.0
            return Action(actuators=[-0.5, -0.8, -0.5, -0.8, -0.5, -0.8, -0.95])


def _verify_gait_impossibility_and_scripted_gait() -> None:
    # 1. Single-stroke (never release) CANNOT reach 180 deg on D5!
    sched_d5 = [{"id": "d5", "enabled": True, "delay_sec": 0.0}]
    w_stuck = TriFingerRigWorld(TriFingerRigConfig(seed=101, schedule=sched_d5))
    bb_stuck = BlackBoxAgent(_ConstantSingleStrokeAgent())
    for _ in range(900):  # 15s
        w_stuck.step(bb_stuck, emit_telemetry=False)
    tel_stuck = w_stuck.telemetry()
    assert tel_stuck["rod"]["phi_deg"] < 115.0, (
        f"Single stroke turned too far without regrip: {tel_stuck['rod']['phi_deg']:.1f} deg"
    )
    assert tel_stuck["metrics"]["gait_cycles"] == 0, "Single stroke should record 0 gait cycles"
    assert tel_stuck["metrics"]["slam_ticks"] > 0, "Holding wrist at stop should trigger physical stop-slam pain"

    # 2. Scripted cyclical gaiting MUST turn > 180 deg & record real gait cycles with 0 crush/slam!
    w_gait = TriFingerRigWorld(TriFingerRigConfig(seed=101, schedule=sched_d5))
    bb_gait = BlackBoxAgent(_ScriptedGaitAgent())
    max_deg = 0.0
    for _ in range(1800):  # 30s
        tel = w_gait.step(bb_gait, emit_telemetry=True)
        if tel["rod"]["phi_deg"] > max_deg:
            max_deg = tel["rod"]["phi_deg"]
    tel_gait = w_gait.telemetry()
    assert tel_gait["metrics"]["gait_cycles"] >= 3, (
        f"Expected >= 3 real gait cycles, got {tel_gait['metrics']['gait_cycles']}"
    )
    assert tel_gait["metrics"]["cum_cw_deg"] >= 220.0, (
        f"Expected >= 220 deg cumulative CW screw rotation, got {tel_gait['metrics']['cum_cw_deg']:.1f}"
    )
    assert tel_gait["metrics"]["crush_ticks"] == 0, "Gentle scripted gait should have 0 crush pain"
    assert tel_gait["metrics"]["slam_ticks"] == 0, "Bounded scripted gait should have 0 wrist slam pain"

    # 3. Verify LIMA zero-pain coaching: idling/failing D1/D2/D4/D6 yields 0.0 pain
    for cid in ("d1", "d2", "d4", "d6"):
        w_idle = TriFingerRigWorld(TriFingerRigConfig(seed=101, schedule=[{"id": cid, "enabled": True, "delay_sec": 0.0}]))
        class _Idle:
            config = TriFingerRigWorld.PORT_SPEC
            def step(self, obs: Observation) -> Action:
                return Action(actuators=[0.0] * 7)
        bb_idle = BlackBoxAgent(_Idle())
        max_p = 0.0
        for _ in range(300):
            tel = w_idle.step(bb_idle, emit_telemetry=True)
            if tel["pain"] > max_p:
                max_p = tel["pain"]
        assert max_p == 0.0, f"LIMA violation: idle agent received pain={max_p} in {cid}"


def _run_py_parity_trace(ver: str, cid: str, steps: int = 420) -> Dict[str, Any]:
    sched = [{"id": cid, "enabled": True, "delay_sec": 0.0}]
    w = TriFingerRigWorld(TriFingerRigConfig(seed=202, schedule=sched))
    org = MVPFullOrganism(
        PortConfig(num_actuators=7, num_sensors=14, num_proprio=7, dt=1.0 / 60.0, seed=202),
        version=ver,
    )
    bb = BlackBoxAgent(org)
    for _ in range(steps):
        w.step(bb, emit_telemetry=False)
    return {"world": w.telemetry(), "org": org.inspect()}


def _run_js_parity_traces(cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    js_code = r"""
import { MVPFullOrganism } from './organism/js/mvp_full.js';
import { BlackBoxAgent, createPortConfig } from './organism/js/interface.js';
import { TriFingerRigWorld, createTriFingerRigConfig } from './worlds/tri_finger_rig/js/world.js';

const cases = JSON.parse(process.argv[1]);
const out = [];
for (const c of cases) {
  const sched = [{ id: c.cid, enabled: true, delay_sec: 0.0 }];
  const w = new TriFingerRigWorld(createTriFingerRigConfig({ seed: 202, schedule: sched }));
  const org = new MVPFullOrganism(
    createPortConfig({ num_actuators: 7, num_sensors: 14, num_proprio: 7, dt: 1.0 / 60.0, seed: 202 }),
    c.ver
  );
  const bb = new BlackBoxAgent(org);
  for (let t = 0; t < c.steps; t++) w.step(bb, false);
  out.push({ world: w.telemetry(), org: org.inspect() });
}
process.stdout.write(JSON.stringify(out));
"""
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", js_code, json.dumps(cases)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def _max_diff(a: Any, b: Any, path: str = "") -> tuple[float, str]:
    if isinstance(a, bool) or isinstance(b, bool):
        return (0.0 if a == b else 1.0), path
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b)), path
    if isinstance(a, list) and isinstance(b, list):
        assert len(a) == len(b), f"Length mismatch at {path}: {len(a)} vs {len(b)}"
        best = (0.0, path)
        for idx, (va, vb) in enumerate(zip(a, b)):
            d = _max_diff(va, vb, f"{path}[{idx}]")
            if d[0] > best[0]:
                best = d
        return best
    if isinstance(a, dict) and isinstance(b, dict):
        best = (0.0, path)
        for k in a.keys():
            if k not in b:
                continue
            d = _max_diff(a[k], b[k], f"{path}.{k}")
            if d[0] > best[0]:
                best = d
        return best
    return (0.0 if a == b else 1.0), path


def main() -> int:
    _verify_gait_impossibility_and_scripted_gait()

    cases = [
        {"ver": "2.0", "cid": "d1", "steps": 420},
        {"ver": "2.0", "cid": "d4", "steps": 420},
        {"ver": "2.0", "cid": "d5", "steps": 480},
        {"ver": "2.0", "cid": "d6", "steps": 480},
        {"ver": "1.2", "cid": "d5", "steps": 420},
        {"ver": "1.1", "cid": "d5", "steps": 420},
    ]
    py_out = [_run_py_parity_trace(c["ver"], c["cid"], c["steps"]) for c in cases]
    js_out = _run_js_parity_traces(cases)

    worst = 0.0
    worst_loc = ""
    for c, p_res, j_res in zip(cases, py_out, js_out):
        diff, loc = _max_diff(p_res, j_res, f"v{c['ver']}_{c['cid']}")
        if diff > worst:
            worst = diff
            worst_loc = loc
        assert diff < 1e-9, f"Parity failure on {c}: diff={diff:.3e} at {loc}"

    print(
        f"PASS: Demo 06 TriFingerRigWorld physics, gait impossibility, LIMA zero-pain, "
        f"and Python <-> JS parity verified across D1/D4/D5/D6 and v2.0/v1.2/v1.1 "
        f"(max_abs_diff = {worst:.3e} < 1e-9 at {worst_loc})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
