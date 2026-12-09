"""Cross-language parity test proving Python canonical MVP-Full == JS ES-Module port.

Runs both runtimes identically seeded on the blind Olfactory + 2-Wheel world for 600 ticks
(10 full seconds including B1 RLS calibration, B4 selection, and B5 tagging) plus a
forced caloric absorption breakthrough + SWR burst + sleep-entry check, asserting
max absolute difference < 1e-9 on actuators, world pose, and internal organism vitals.
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import BlackBoxAgent, MVPFullOrganism, Observation, PortConfig
from worlds.olfactory_2wheel.python import Olfactory2WheelWorld, WorldConfig


def run_python_trace() -> dict:
    seed = 101
    world = Olfactory2WheelWorld(WorldConfig(seed=seed))
    org = MVPFullOrganism(PortConfig(2, 2, 2, dt=1.0 / 60.0, seed=seed))
    bb = BlackBoxAgent(org)

    checkpoints = []
    for t in range(1, 601):
        tel = world.step(bb)
        if t in (1, 10, 60, 180, 360, 600):
            snap = org.inspect()
            checkpoints.append(
                {
                    "tick": t,
                    "pose": [tel["pose"]["x"], tel["pose"]["y"], tel["pose"]["theta"]],
                    "actuators": tel["actuators"],
                    "e_fast": snap["b0a"]["e_fast"],
                    "e_slow": snap["b0a"]["e_slow"],
                    "w_mot": snap["b1"]["w_mot"],
                    "da": snap["b3"]["da"],
                    "ne": snap["b3"]["ne"],
                    "ach": snap["b3"]["ach"],
                    "active_slot": snap["b4"]["active_slot"],
                    "swr_bursts": snap["b5"]["swr_bursts"],
                    "process_s": snap["b0b"]["process_s"],
                }
            )

    # Also test a synthetic caloric breakthrough + SWR replay step directly
    act_swr = bb.step(
        Observation(
            dt=1.0 / 60.0,
            sensors=[0.92, 0.88],
            proprio=[0.5, 0.1],
            absorbed_energy=0.36,
            pain=0.0,
            damage=0.0,
            strain=0.04,
            circadian_phase=0.75,
        )
    )
    snap_swr = org.inspect()
    return {
        "checkpoints": checkpoints,
        "swr_act": act_swr.actuators,
        "swr_bursts": snap_swr["b5"]["swr_bursts"],
        "v_now": snap_swr["b2"]["v_now"],
        "e_fast_after": snap_swr["b0a"]["e_fast"],
    }


def run_js_trace() -> dict:
    script = """
    import { createPortConfig, BlackBoxAgent } from './organism/js/interface.js';
    import { MVPFullOrganism } from './organism/js/mvp_full.js';
    import { Olfactory2WheelWorld, createWorldConfig } from './worlds/olfactory_2wheel/js/world.js';

    const seed = 101;
    const world = new Olfactory2WheelWorld(createWorldConfig({ seed }));
    const org = new MVPFullOrganism(createPortConfig({
      num_actuators: 2, num_sensors: 2, num_proprio: 2, dt: 1.0 / 60.0, seed
    }));
    const bb = new BlackBoxAgent(org);

    const checkpoints = [];
    for (let t = 1; t <= 600; t++) {
      const tel = world.step(bb);
      if ([1, 10, 60, 180, 360, 600].includes(t)) {
        const snap = org.inspect();
        checkpoints.push({
          tick: t,
          pose: [tel.pose.x, tel.pose.y, tel.pose.theta],
          actuators: tel.actuators,
          e_fast: snap.b0a.e_fast,
          e_slow: snap.b0a.e_slow,
          w_mot: snap.b1.w_mot,
          da: snap.b3.da,
          ne: snap.b3.ne,
          ach: snap.b3.ach,
          active_slot: snap.b4.active_slot,
          swr_bursts: snap.b5.swr_bursts,
          process_s: snap.b0b.process_s,
        });
      }
    }

    const actSwr = bb.step({
      dt: 1.0 / 60.0,
      sensors: [0.92, 0.88],
      proprio: [0.5, 0.1],
      absorbed_energy: 0.36,
      pain: 0.0,
      damage: 0.0,
      strain: 0.04,
      circadian_phase: 0.75,
    });
    const snapSwr = org.inspect();
    console.log(JSON.stringify({
      checkpoints,
      swr_act: actSwr.actuators,
      swr_bursts: snapSwr.b5.swr_bursts,
      v_now: snapSwr.b2.v_now,
      e_fast_after: snapSwr.b0a.e_fast,
    }));
    """
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", script],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def max_diff(a, b, path="root") -> tuple[float, str]:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b)), path
    if isinstance(a, list) and isinstance(b, list):
        assert len(a) == len(b), f"Length mismatch at {path}: {len(a)} vs {len(b)}"
        best = (0.0, path)
        for i, (x, y) in enumerate(zip(a, b)):
            d = max_diff(x, y, f"{path}[{i}]")
            if d[0] > best[0]:
                best = d
        return best
    if isinstance(a, dict) and isinstance(b, dict):
        best = (0.0, path)
        for k in a:
            d = max_diff(a[k], b[k], f"{path}.{k}")
            if d[0] > best[0]:
                best = d
        return best
    assert a == b, f"Mismatch at {path}: {a!r} vs {b!r}"
    return 0.0, path


def main() -> int:
    py = run_python_trace()
    js = run_js_trace()
    diff, where = max_diff(py, js)
    if diff > 1e-9:
        print(f"PARITY FAILED: max_abs_diff={diff:.3e} at {where}")
        return 1
    print(f"PYTHON <-> JS PARITY PASSED: 600 world ticks + SWR burst, max_abs_diff={diff:.3e} (at {where})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
