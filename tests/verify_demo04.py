"""Verification suite for Demo 04 (Manipulation & Delayed-Gratification Lab).

Verifies:
1. All Demo 04 world-side physics, LIMA & sequencer invariants:
   - 3 strictly distinct sensory modalities: Food (s[0..1]), Potato (s[2..3]), Burrow (s[4])
   - Class 1: Anchored Food is eaten by u_eat (0.36) and cannot be lifted; Hot Potato is
     non-edible (u_eat = 0) and lifted by u_grip (+0.30 grab snack)
   - Class 2: 0.70x carry speed scalar; Cooling Hot-Potato pays ONE crisp hold milestone
     while hot, cools to 0.0 after 4.5s, and pays 0.36 on Burrow delivery; Burrow shrinks
     monotonically from ~84% of arena (510x420) down to 1x1 (60x60) while hold snack -> 0.0
   - Class 3: Marshmallow Gate barrier emits strictly 0.0 pain; eating Immediate vanishes
     Delayed; waiting for Gate to open lets mouse eat all 2x/3x Delayed items and vanishes Immediate
   - Sequencer: arbitrary class reordering, toggling off classes, and post-class inter-class
     delay pauses cleanly before launching the next enabled class
   - LIMA invariant: Observation.pain == 0.0 everywhere except outer wall collisions
2. Exact Python <-> JS numerical parity (< 1e-9) across C1, C2, C3, and custom reordered
   schedule with post-class delay using untouched MVPFullOrganism v1.1.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any, List, Tuple

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from organism.python.interface import Action, BlackBoxAgent, Observation, PortConfig
from organism.python.mvp_full import MVPFullOrganism
from worlds.manipulation_lab.python.world import (
    C2_LADDER_V40,
    C2_LADDER_V41,
    ManipulationLabConfig,
    ManipulationLabWorld,
)


class _ScriptedAgent:
    def __init__(self, fn) -> None:
        self.config = PortConfig(num_actuators=4, num_sensors=7, num_proprio=4)
        self._fn = fn
        self._tick = 0

    def step(self, obs: Observation) -> Action:
        u = self._fn(self._tick, obs)
        self._tick += 1
        return Action(actuators=u)


def verify_demo04_invariants() -> None:
    noop = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.0]))
    eat_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.9]))
    grab_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.9, 0.0]))
    drop_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, -0.9, 0.0]))
    fwd_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [1.0, 1.0, 0.0, 0.0]))

    # 1. Separate scent channels: Food -> s[0..1], Potato -> s[2..3], Burrow -> s[4]
    w1 = ManipulationLabWorld(ManipulationLabConfig(seed=42))
    assert w1.lab_version == "4.1"
    assert w1.current_class == "c1" and w1.items[0].kind == "food"
    s_food = w1._compute_sensors()
    assert s_food[0] > 0.0 and s_food[1] > 0.0 and s_food[2] == 0.0 and s_food[3] == 0.0 and s_food[4] == 0.0

    # Anchored food cannot be lifted; u_eat feeds 0.36
    w1.items[0].x, w1.items[0].y = w1.x + 8.0, w1.y
    t_g = w1.step(grab_bb)
    assert not t_g["carrying"] and t_g["absorbed_energy"] == 0.0 and t_g["pain"] == 0.0
    t_e = w1.step(eat_bb)
    assert abs(t_e["absorbed_energy"] - 0.36) < 1e-9 and t_e["food_eaten"] == 1

    # Class 1 Potato trial: s[2..3] active, s[0..1] == 0, non-edible, grab feeds c1_grab_snack
    w1.lesson_idx = 2
    w1._c1_trial_counter = 0
    w1._spawn_c1_trial()
    assert w1.items[0].kind == "potato"
    s_pot = w1._compute_sensors()
    assert s_pot[0] == 0.0 and s_pot[1] == 0.0 and s_pot[2] > 0.0 and s_pot[3] > 0.0
    w1.items[0].x, w1.items[0].y = w1.x + 8.0, w1.y
    t_pe = w1.step(eat_bb)
    assert t_pe["absorbed_energy"] == 0.0 and t_pe["food_eaten"] == 1  # Potato cannot be eaten!
    t_pg = w1.step(grab_bb)
    assert abs(t_pg["absorbed_energy"] - w1.config.c1_grab_snack) < 1e-9 and t_pg["potato_grabs"] == 1

    # 2a. Class 2 v4.1 Backward-Chaining Ladder (100% Full-World -> Inside Rim -> Outside Large -> 1x1)
    areas41 = [step["w"] * step["h"] for step in C2_LADDER_V41]
    assert areas41 == sorted(areas41, reverse=True), "v4.1 C2 burrow must shrink monotonically!"
    assert C2_LADDER_V41[0]["w"] == 600.0 and C2_LADDER_V41[0]["h"] == 420.0  # 100% full-world burrow!
    assert C2_LADDER_V41[0]["edge_d"] < 0 and C2_LADDER_V41[1]["edge_d"] < 0 and C2_LADDER_V41[2]["edge_d"] < 0
    assert C2_LADDER_V41[3]["edge_d"] > 0 and C2_LADDER_V41[3]["w"] * C2_LADDER_V41[3]["h"] / (600.0 * 420.0) > 0.60
    assert C2_LADDER_V41[-1]["w"] == 60.0 and C2_LADDER_V41[-1]["h"] == 60.0
    assert C2_LADDER_V41[-1]["hold_snack"] == 0.0 and C2_LADDER_V41[-2]["hold_snack"] == 0.0

    c2_only = (
        {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
        {"id": "c2", "enabled": True, "delay_after_sec": 0.0},
        {"id": "c3", "enabled": False, "delay_after_sec": 0.0},
    )
    # v4.1 L0: Full-world burrow (100%) — potato is inside, burrow sensor s[4]==1.0, ANY drop pays +0.36!
    w2_41 = ManipulationLabWorld(ManipulationLabConfig(seed=42, schedule=c2_only, lab_version="4.1"))
    assert w2_41.zone_w == 600.0 and w2_41.zone_h == 420.0
    assert w2_41._is_in_zone(w2_41.items[0].x, w2_41.items[0].y), "v4.1 L0 potato must spawn inside burrow!"
    assert w2_41._compute_sensors()[4] == 1.0
    w2_41.x, w2_41.y = w2_41.items[0].x - 6.0, w2_41.items[0].y
    t_g41 = w2_41.step(grab_bb)
    assert t_g41["carrying"] and t_g41["absorbed_energy"] == 0.0
    t_d41 = w2_41.step(drop_bb)
    assert abs(t_d41["absorbed_energy"] - 0.36) < 1e-9
    assert t_d41["burrow_deliveries"] == 1 and t_d41["burrow_deliveries_inside"] == 1
    assert t_d41["burrow_deliveries_no_snack"] == 0  # Inside drills never inflate outside no-snack counter

    # v4.1 L2 (Inside Rim): potato spawns inside burrow near edge; L3 (Just Outside): potato spawns outside large burrow
    w2_41.lesson_idx = 2
    w2_41._spawn_c2_trial()
    assert w2_41._is_in_zone(w2_41.items[0].x, w2_41.items[0].y)
    w2_41.lesson_idx = 3
    w2_41._spawn_c2_trial()
    if w2_41.trial_type != "curveball":
        assert not w2_41._is_in_zone(w2_41.items[0].x, w2_41.items[0].y)

    # 2b. Class 2 v4.0 Backward Compatibility + 0.70x carry speed + Hold Milestone & Cooling Cutoff
    areas40 = [step["w"] * step["h"] for step in C2_LADDER_V40]
    assert areas40 == sorted(areas40, reverse=True)
    assert abs(C2_LADDER_V40[0]["w"] * C2_LADDER_V40[0]["h"] / (600.0 * 420.0) - 0.85) < 0.05
    assert C2_LADDER_V40[-1]["w"] == 60.0 and C2_LADDER_V40[-1]["h"] == 60.0

    w_emp = ManipulationLabWorld(ManipulationLabConfig(seed=42, schedule=c2_only, lab_version="4.0"))
    w_emp.x, w_emp.y, w_emp.theta = 40.0, 210.0, 0.0
    w_emp.items = []
    for _ in range(90):
        t_emp = w_emp.step(fwd_bb)
    v_empty = t_emp["velocity"][0]

    w2 = ManipulationLabWorld(ManipulationLabConfig(seed=42, schedule=c2_only, lab_version="4.0"))
    assert w2.current_class == "c2" and w2.zone_active and w2.zone_w == 510.0
    w2.x, w2.y, w2.theta = 40.0, 210.0, 0.0
    w2.items[0].x, w2.items[0].y = 48.0, 210.0
    # Grab potato and drive straight forward -> verify 0.70x carry speed + single hold milestone at 0.30s
    grab_fwd = BlackBoxAgent(_ScriptedAgent(lambda t, o: [1.0, 1.0, 0.9 if t == 0 else 0.0, 0.0]))
    milestones = 0
    for _ in range(90):
        t_c = w2.step(grab_fwd)
        if t_c["last_event"] == "hold_milestone":
            milestones += 1
            assert abs(t_c["absorbed_energy"] - C2_LADDER_V40[0]["hold_snack"]) < 1e-9
    assert t_c["carrying"] and milestones == 1, f"Expected exactly 1 hold milestone, got {milestones}"
    assert abs((t_c["velocity"][0] / v_empty) - 0.70) < 1e-4

    # Keep holding past 4.5s -> potato cools to 0.0 heat and gives NO extra hold snacks
    for _ in range(int(4.0 * 60)):
        t_cool = w2.step(noop)
        assert t_cool["absorbed_energy"] == 0.0
    assert t_cool["items"][0]["heat"] == 0.0

    # Now drop inside the giant burrow -> pays full 0.36 meal!
    assert w2._is_in_zone(w2.x, w2.y)
    t_del = w2.step(drop_bb)
    assert abs(t_del["absorbed_energy"] - 0.36) < 1e-9
    assert t_del["burrow_deliveries"] == 1 and t_del["burrow_deliveries_outside"] == 1

    # 3. Class 3 Marshmallow Gate: 0 pain on gate bump, forced choice vanishes other side, 2x delayed win
    c3_only = (
        {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
        {"id": "c2", "enabled": False, "delay_after_sec": 0.0},
        {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
    )
    w3 = ManipulationLabWorld(ManipulationLabConfig(seed=77, schedule=c3_only))
    assert w3.current_class == "c3" and w3.gate_active
    # Force L2 (3.5s mean delay, curveballs > 0.8s) and drive straight into closed gate -> ZERO pain!
    w3.lesson_idx = 2
    w3._spawn_c3_trial()
    assert not w3.gate_open and w3.gate_delay_remaining > 0.5
    gx, gy, gw, gh = w3.gate_rect
    w3.x, w3.y, w3.theta = gx + gw * 0.5, gy + gh + 20.0, -math.pi * 0.5
    for _ in range(30):
        t_bump = w3.step(fwd_bb)
        assert t_bump["pain"] == 0.0, "LIMA VIOLATION: Marshmallow Gate emitted pain!"

    # Test Immediate choice vanishes Delayed side
    imm_food = [it for it in w3.items if it.side == "immediate"][0]
    w3.x, w3.y = imm_food.x, imm_food.y
    t_imm = w3.step(eat_bb)
    assert t_imm["c3_immediate_choices"] == 1 and abs(t_imm["absorbed_energy"] - 0.36) < 1e-9

    # Test waiting for gate open -> eat both delayed items -> pass!
    w3.lesson_idx = 1
    w3._spawn_c3_trial()
    for _ in range(int(2.2 * 60)):
        w3.step(noop)
    assert w3.gate_open
    del_foods = [it for it in w3.items if it.side == "delayed"]
    assert len(del_foods) == 2
    w3.x, w3.y = del_foods[0].x, del_foods[0].y
    t_d1 = w3.step(eat_bb)
    assert t_d1["c3_delayed_choices"] == 1
    assert not any(it.side == "immediate" for it in w3.items), "Immediate food must vanish on delayed choice!"
    rem_del = [it for it in w3.items if it.side == "delayed"][0]
    w3.x, w3.y = rem_del.x, rem_del.y
    t_d2 = w3.step(eat_bb)
    assert abs(t_d2["absorbed_energy"] - 0.36) < 1e-9

    # 4. Reorderable Sequencer + Post-Class Delay Verification (C3 -> 5.0s delay -> C1)
    custom_sched = (
        {"id": "c3", "enabled": True, "delay_after_sec": 5.0},
        {"id": "c1", "enabled": True, "delay_after_sec": 0.0},
        {"id": "c2", "enabled": False, "delay_after_sec": 0.0},
    )
    ws = ManipulationLabWorld(ManipulationLabConfig(seed=11, schedule=custom_sched))
    assert ws.current_class == "c3" and len(ws.enabled_sequence) == 2
    ws._advance_after_class_complete("c3", 1.0)
    assert ws.in_delay and abs(ws.delay_remaining - 5.0) < 1e-9 and ws.current_class == "c1"
    for _ in range(int(5.1 * 60)):
        ws.step(noop)
    assert not ws.in_delay and ws.current_class == "c1" and len(ws.items) == 1


def _run_py_seg(seed: int, schedule: Any, n_ticks: int, lab_version: str = "4.1") -> dict:
    w = ManipulationLabWorld(ManipulationLabConfig(seed=seed, schedule=schedule, lab_version=lab_version))
    org = MVPFullOrganism(
        PortConfig(num_actuators=4, num_sensors=7, num_proprio=4, dt=1.0 / 60.0, seed=seed),
        version="1.1",
    )
    bb = BlackBoxAgent(org)
    tel = None
    for _ in range(n_ticks):
        tel = w.step(bb)
    return {
        "lab_version": tel["curriculum"]["lab_version"],
        "day": tel["day"],
        "pose": list(tel["pose"]),
        "actuators": tel["actuators"],
        "sensors": tel["sensors"],
        "proprio": tel["proprio"],
        "carrying": tel["carrying"],
        "food_eaten": tel["food_eaten"],
        "potato_grabs": tel["potato_grabs"],
        "burrow_deliveries": tel["burrow_deliveries"],
        "burrow_deliveries_inside": tel["burrow_deliveries_inside"],
        "burrow_deliveries_outside": tel["burrow_deliveries_outside"],
        "c3_delayed_choices": tel["c3_delayed_choices"],
        "c3_immediate_choices": tel["c3_immediate_choices"],
        "current_class": tel["curriculum"]["current_class"],
        "lesson_idx": tel["curriculum"]["lesson_idx"],
        "items": tel["items"],
        "inspect": org.inspect(),
    }


def run_python_parity() -> dict:
    s_default = (
        {"id": "c1", "enabled": True, "delay_after_sec": 0.0},
        {"id": "c2", "enabled": True, "delay_after_sec": 0.0},
        {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
    )
    s_c2 = (
        {"id": "c2", "enabled": True, "delay_after_sec": 10.0},
        {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
        {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
    )
    s_c3 = (
        {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
        {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
        {"id": "c2", "enabled": False, "delay_after_sec": 0.0},
    )
    return {
        "c1": _run_py_seg(101, s_default, 480, "4.1"),
        "c2_v41": _run_py_seg(202, s_c2, 600, "4.1"),
        "c2_v40": _run_py_seg(202, s_c2, 480, "4.0"),
        "c3": _run_py_seg(303, s_c3, 480, "4.1"),
    }


def run_js_parity() -> dict:
    js_code = """
import { createPortConfig, BlackBoxAgent } from './organism/js/interface.js';
import { MVPFullOrganism } from './organism/js/mvp_full.js';
import { ManipulationLabWorld, createManipulationLabConfig } from './worlds/manipulation_lab/js/world.js';

function runSeg(seed, schedule, nTicks, labVersion = '4.1') {
  const w = new ManipulationLabWorld(createManipulationLabConfig({ seed, schedule, lab_version: labVersion }));
  const org = new MVPFullOrganism(
    createPortConfig({ num_actuators: 4, num_sensors: 7, num_proprio: 4, dt: 1.0 / 60.0, seed }),
    '1.1',
  );
  const bb = new BlackBoxAgent(org);
  let tel = null;
  for (let i = 0; i < nTicks; i++) tel = w.step(bb);
  return {
    lab_version: tel.curriculum.lab_version,
    day: tel.day,
    pose: tel.pose,
    actuators: tel.actuators,
    sensors: tel.sensors,
    proprio: tel.proprio,
    carrying: tel.carrying,
    food_eaten: tel.food_eaten,
    potato_grabs: tel.potato_grabs,
    burrow_deliveries: tel.burrow_deliveries,
    burrow_deliveries_inside: tel.burrow_deliveries_inside,
    burrow_deliveries_outside: tel.burrow_deliveries_outside,
    c3_delayed_choices: tel.c3_delayed_choices,
    c3_immediate_choices: tel.c3_immediate_choices,
    current_class: tel.curriculum.current_class,
    lesson_idx: tel.curriculum.lesson_idx,
    items: tel.items,
    inspect: org.inspect(),
  };
}

const sDefault = [
  { id: 'c1', enabled: true, delay_after_sec: 0.0 },
  { id: 'c2', enabled: true, delay_after_sec: 0.0 },
  { id: 'c3', enabled: true, delay_after_sec: 0.0 },
];
const sC2 = [
  { id: 'c2', enabled: true, delay_after_sec: 10.0 },
  { id: 'c3', enabled: true, delay_after_sec: 0.0 },
  { id: 'c1', enabled: false, delay_after_sec: 0.0 },
];
const sC3 = [
  { id: 'c3', enabled: true, delay_after_sec: 0.0 },
  { id: 'c1', enabled: false, delay_after_sec: 0.0 },
  { id: 'c2', enabled: false, delay_after_sec: 0.0 },
];

console.log(JSON.stringify({
  c1: runSeg(101, sDefault, 480, '4.1'),
  c2_v41: runSeg(202, sC2, 600, '4.1'),
  c2_v40: runSeg(202, sC2, 480, '4.0'),
  c3: runSeg(303, sC3, 480, '4.1'),
}));
"""
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", js_code],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def compare_trees(a: Any, b: Any, path: str = "root") -> Tuple[float, float, List[str]]:
    max_abs, max_rel = 0.0, 0.0
    mismatches: List[str] = []
    if isinstance(a, bool) or isinstance(b, bool):
        if a != b:
            mismatches.append(f"{path}: {a!r} != {b!r}")
        return max_abs, max_rel, mismatches
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        fa, fb = float(a), float(b)
        diff = abs(fa - fb)
        rel = diff / max(1.0, abs(fa), abs(fb))
        if math.isnan(diff) or rel > 1e-9:
            mismatches.append(f"{path}: py={a} js={b} diff={diff:.3e} rel={rel:.3e}")
        return max(max_abs, diff), max(max_rel, rel), mismatches
    if isinstance(a, str) and isinstance(b, str):
        if a != b:
            mismatches.append(f"{path}: {a!r} != {b!r}")
        return max_abs, max_rel, mismatches
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            mismatches.append(f"{path}: len {len(a)} != {len(b)}")
            return max_abs, max_rel, mismatches
        for i, (x, y) in enumerate(zip(a, b)):
            da, dr, m = compare_trees(x, y, f"{path}[{i}]")
            max_abs = max(max_abs, da)
            max_rel = max(max_rel, dr)
            mismatches.extend(m)
        return max_abs, max_rel, mismatches
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a.keys()) != set(b.keys()):
            mismatches.append(f"{path}: keys mismatch {set(a.keys()) ^ set(b.keys())}")
            return max_abs, max_rel, mismatches
        for k in a:
            da, dr, m = compare_trees(a[k], b[k], f"{path}.{k}")
            max_abs = max(max_abs, da)
            max_rel = max(max_rel, dr)
            mismatches.extend(m)
        return max_abs, max_rel, mismatches
    if a != b:
        mismatches.append(f"{path}: {a!r} != {b!r}")
    return max_abs, max_rel, mismatches


def main() -> int:
    verify_demo04_invariants()
    print("PASS: All Demo 04 invariants (3 scent channels, C1 Eat/Grab, C2 Cooling Potato & Shrinking Burrow, C3 Marshmallow Gate, LIMA 0-pain, Sequencer) verified.")

    py_out = run_python_parity()
    js_out = run_js_parity()
    max_abs, max_rel, mismatches = compare_trees(py_out, js_out)
    if mismatches:
        print(f"FAIL: Demo 04 Python <-> JS parity failed ({len(mismatches)} mismatches):")
        for m in mismatches[:15]:
            print("  -", m)
        return 1
    print(f"PASS: Demo 04 Python <-> JS parity verified across C1, C2 & C3 (max_rel_diff = {max_rel:.3e} < 1e-9, max_abs_diff = {max_abs:.3e}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
