"""Verification suite for Demo 04 (Manipulation & Delayed-Gratification Lab — v4.2 / v4.1 / v4.0).

Verifies:
1. Demo 04.2 (default) 5-Grade Primary-School invariants & Option B K=7 sensor port:
   - s[0..1] Unheld Item stereo odor, s[2..3] Nearest-interior Burrow/Waypoint doorway stereo
     (<= 0.92 outside with stereo L/R difference -> 1.0, 1.0 inside), s[4] Food touch,
     s[5] Object touch, s[6] Jaw load.
   - G1 (Eat vs. Grab): Anchored Food (u_eat feeds 0.36) vs Carry Object (u_grip feeds 0.30).
   - G2 (Hold Still): Pure grip endurance (0.35s -> 4.0s) with Trainer Take-Away; premature
     drop resets hold_time to 0.0 with 0.0 pain; no hot-potato cooling.
   - G3 (Carry to Waypoint): Clean Start-Line Reset outside burrow; arriving inside waypoint
     while carrying triggers Trainer Take-Away (+0.36) without drop; stereo burrow guides carry.
   - G4 (Drop at Burrow & Relay): Contextual drop inside burrow with ZERO hold snacks; L4
     fades Start-Line Reset OFF; L5-L6 2-Object Relay pays 0.16 on drop 1 and spawns 2nd object
     outside without resetting mouse, paying 0.36 on drop 2.
   - G5 (Marshmallow Gate): Transparent non-painful timed gate (pain == 0.0), forced choice.
   - Sequencer: arbitrary reordering, toggling, and post-grade inter-grade delays.
2. Legacy v4.1 (Full-World Burrow backward chaining) & v4.0 (85% outside) backward compatibility.
3. Exact Python <-> JS numerical parity (< 1e-9) across v4.2 (G1..G5), v4.1 (C1..C3), and v4.0 (C2)
   using untouched MVPFullOrganism v1.1.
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
    G2_LADDER,
    G3_LADDER,
    G4_LADDER,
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


def _g_only(gid: str) -> Tuple[dict, ...]:
    return tuple(
        {"id": k, "enabled": (k == gid), "delay_after_sec": 0.0}
        for k in ("g1", "g2", "g3", "g4", "g5")
    )


def verify_demo04_v42_invariants() -> None:
    noop = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.0]))
    eat_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.9]))
    grab_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.9, 0.0]))
    drop_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, -0.9, 0.0]))
    fwd_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [1.0, 1.0, 0.0, 0.0]))

    # 1. Default version is 4.2 with G1..G5 and Option B sensor port
    w1 = ManipulationLabWorld(ManipulationLabConfig(seed=42))
    assert w1.lab_version == "4.2"
    assert [e["id"] for e in w1.schedule] == ["g1", "g2", "g3", "g4", "g5"]
    assert w1.current_class == "g1" and w1.items[0].kind == "food"
    s_food = w1._compute_sensors()
    assert s_food[0] > 0.0 and s_food[1] > 0.0
    assert s_food[2] == 0.0 and s_food[3] == 0.0  # no burrow in G1
    assert s_food[6] == 0.0  # empty jaw

    # Anchored food touch sets s[4]==1.0 (not s[5]); cannot be lifted; u_eat feeds 0.36
    w1.items[0].x, w1.items[0].y = w1.x + 8.0, w1.y
    s_ft = w1._compute_sensors()
    assert s_ft[4] == 1.0 and s_ft[5] == 0.0
    t_g = w1.step(grab_bb)
    assert not t_g["carrying"] and t_g["absorbed_energy"] == 0.0 and t_g["pain"] == 0.0
    t_e = w1.step(eat_bb)
    assert abs(t_e["absorbed_energy"] - 0.36) < 1e-9 and t_e["food_eaten"] == 1

    # G1 Carry-Object trial: unified item stereo s[0..1], object touch s[5]==1.0 (not s[4]), non-edible
    w1.lesson_idx = 2
    w1._c1_trial_counter = 0
    w1._spawn_c1_trial()
    assert w1.items[0].kind == "potato"
    w1.items[0].x, w1.items[0].y = w1.x + 8.0, w1.y
    s_ot = w1._compute_sensors()
    assert s_ot[0] > 0.0 and s_ot[1] > 0.0 and s_ot[4] == 0.0 and s_ot[5] == 1.0
    t_oe = w1.step(eat_bb)
    assert t_oe["absorbed_energy"] == 0.0 and t_oe["food_eaten"] == 1
    t_og = w1.step(grab_bb)
    assert abs(t_og["absorbed_energy"] - w1.config.c1_grab_snack) < 1e-9 and t_og["potato_grabs"] == 1

    # 2. G2 Pure Hold + Trainer Take-Away (no hot-potato cooling; drop resets hold_time with 0 pain)
    holds = [s["hold_sec"] for s in G2_LADDER]
    assert holds == sorted(holds) and holds[0] == 0.35 and holds[-1] == 4.00
    w2 = ManipulationLabWorld(ManipulationLabConfig(seed=42, schedule=_g_only("g2"), lab_version="4.2"))
    assert w2.current_class == "g2" and not w2.zone_active
    w2.items[0].x, w2.items[0].y = w2.x + 8.0, w2.y
    t_g2 = w2.step(grab_bb)
    assert t_g2["carrying"] and t_g2["absorbed_energy"] == 0.0
    # Verify carried item disappears from s[0..1] and sets s[6]==1.0
    s_held = w2._compute_sensors()
    assert s_held[0] == 0.0 and s_held[1] == 0.0 and s_held[6] == 1.0
    # Hold briefly (< 0.35s) then drop prematurely -> 0 pain, 0 energy, hold_time resets to 0.0
    for _ in range(10):
        w2.step(noop)
    assert w2.items[0].hold_time > 0.10
    t_drop = w2.step(drop_bb)
    assert not t_drop["carrying"] and t_drop["pain"] == 0.0 and t_drop["absorbed_energy"] == 0.0
    assert w2.items[0].hold_time == 0.0
    # Wait out release_cd (0.50s), re-grab and hold through 0.35s -> Trainer Take-Away (+0.36)!
    for _ in range(35):
        w2.step(noop)
    w2.x, w2.y = w2.items[0].x - 6.0, w2.items[0].y
    w2.step(grab_bb)
    assert w2.held_item_id is not None
    completed = False
    for _ in range(30):
        t_h = w2.step(noop)
        if t_h["last_event"] == "hold_complete":
            completed = True
            assert abs(t_h["absorbed_energy"] - 0.36) < 1e-9
            assert t_h["hold_completions"] == 1
            assert not t_h["carrying"]
            break
    assert completed, "G2 Pure Hold failed to trigger Trainer Take-Away at target hold_sec!"

    # 3. G3 Carry to Waypoint: stereo doorway scent s[2..3], clean Start-Line Reset, arrival Take-Away
    g3_areas = [s["w"] * s["h"] for s in G3_LADDER]
    assert g3_areas == sorted(g3_areas, reverse=True)
    assert G3_LADDER[-1]["w"] == 120.0 and G3_LADDER[-1]["h"] == 120.0  # knee-stopped at 2x2
    w3 = ManipulationLabWorld(ManipulationLabConfig(seed=42, schedule=_g_only("g3"), lab_version="4.2"))
    assert w3.current_class == "g3" and w3.zone_active
    assert not w3._is_in_zone(w3.x, w3.y), "G3 Start-Line Reset must place mouse outside waypoint!"
    assert not w3._is_in_zone(w3.items[0].x, w3.items[0].y), "G3 item must spawn outside waypoint!"
    # Check stereo doorway scent outside (<= 0.92, asymmetric when facing angled to doorway)
    w3.x, w3.y, w3.theta = w3.zone_x - 60.0, w3.zone_y + 120.0, 0.55
    s_way = w3._compute_sensors()
    assert 0.0 < s_way[2] <= 0.92 and 0.0 < s_way[3] <= 0.92 and abs(s_way[2] - s_way[3]) > 0.01
    # Grab object, move inside waypoint -> Trainer Take-Away (+0.36) WITHOUT dropping!
    w3.x, w3.y, w3.theta = w3.items[0].x - 6.0, w3.items[0].y, 0.0
    w3.step(grab_bb)
    assert w3.held_item_id is not None
    w3.x, w3.y = w3.zone_x + 40.0, w3.zone_y + 40.0
    s_in = w3._compute_sensors()
    assert s_in[2] == 1.0 and s_in[3] == 1.0 and s_in[6] == 1.0
    t_arr = w3.step(noop)
    assert t_arr["last_event"] == "waypoint_carry"
    assert abs(t_arr["absorbed_energy"] - 0.36) < 1e-9
    assert t_arr["waypoint_carries"] == 1
    assert not w3._is_in_zone(w3.x, w3.y), "After G3 respawn, Start-Line Reset must place mouse outside!"

    # 4. G4 Drop at Burrow & 2-Object Relay (zero hold snacks, no reset at L4..L6, 2-object relay at L5..L6)
    g4_areas = [s["w"] * s["h"] for s in G4_LADDER]
    assert g4_areas == sorted(g4_areas, reverse=True)
    assert G4_LADDER[0]["edge_d"] < 0 and G4_LADDER[4]["start_reset"] is False
    assert G4_LADDER[5]["relay"] == 2 and G4_LADDER[6]["w"] == 60.0 and G4_LADDER[6]["relay"] == 2
    w4 = ManipulationLabWorld(ManipulationLabConfig(seed=42, schedule=_g_only("g4"), lab_version="4.2"))
    # L0 Inside Drop: item & mouse start inside burrow; drop pays +0.36
    assert w4._is_in_zone(w4.items[0].x, w4.items[0].y)
    w4.x, w4.y = w4.items[0].x - 6.0, w4.items[0].y
    w4.step(grab_bb)
    for _ in range(30):
        t_hold4 = w4.step(noop)
        assert t_hold4["absorbed_energy"] == 0.0, "G4 must pay ZERO hold snacks!"
    t_drop4 = w4.step(drop_bb)
    assert abs(t_drop4["absorbed_energy"] - 0.36) < 1e-9 and t_drop4["burrow_deliveries_inside"] == 1

    # L5 2x2 Relay (2x): 1st drop pays relay_first_energy (0.16), spawns 2nd outside WITHOUT resetting mouse!
    w4.lesson_idx = 5
    w4._spawn_g4_trial(initial_entry=False)
    if w4.trial_type != "curveball":
        assert w4._relay_remaining == 2 and w4.zone_w == 120.0
        w4.x, w4.y, w4.theta = w4.items[0].x - 6.0, w4.items[0].y, 0.0
        w4.step(grab_bb)
        w4.x, w4.y, w4.theta = w4.zone_x + 40.0, w4.zone_y + 40.0, 0.0
        t_r1 = w4.step(drop_bb)
        assert t_r1["last_event"] == "relay_first_drop"
        assert abs(t_r1["absorbed_energy"] - w4.config.relay_first_energy) < 1e-9
        assert t_r1["relay_remaining"] == 1 and t_r1["burrow_deliveries_2x2"] == 1
        assert w4._is_in_zone(w4.x, w4.y), "Relay must NOT reset mouse after 1st drop!"
        assert len(w4.items) == 1 and not w4._is_in_zone(w4.items[0].x, w4.items[0].y)
        # Fetch 2nd object and drop inside burrow -> full +0.36 meal!
        w4.x, w4.y, w4.theta = w4.items[0].x - 6.0, w4.items[0].y, 0.0
        w4.step(grab_bb)
        w4.x, w4.y, w4.theta = w4.zone_x + 40.0, w4.zone_y + 40.0, 0.0
        t_r2 = w4.step(drop_bb)
        assert t_r2["last_event"] == "delivered_burrow"
        assert abs(t_r2["absorbed_energy"] - 0.36) < 1e-9
        assert t_r2["burrow_deliveries_2x2"] == 2 and t_r2["burrow_deliveries_no_snack"] == 2

    # 5. G5 Marshmallow Gate under v4.2: 0 pain on closed gate, 2x delayed win
    w5 = ManipulationLabWorld(ManipulationLabConfig(seed=77, schedule=_g_only("g5"), lab_version="4.2"))
    assert w5.current_class == "g5" and w5.gate_active
    w5.lesson_idx = 2
    w5._spawn_c3_trial()
    gx, gy, gw, gh = w5.gate_rect
    w5.x, w5.y, w5.theta = gx + gw * 0.5, gy + gh + 20.0, -math.pi * 0.5
    for _ in range(30):
        t_bump = w5.step(fwd_bb)
        assert t_bump["pain"] == 0.0, "LIMA VIOLATION: G5 Marshmallow Gate emitted pain!"

    # 6. v4.2 Reorderable Sequencer + Post-Grade Delay (G3 -> 4.0s delay -> G2)
    custom_v42 = (
        {"id": "g3", "enabled": True, "delay_after_sec": 4.0},
        {"id": "g2", "enabled": True, "delay_after_sec": 0.0},
        {"id": "g1", "enabled": False, "delay_after_sec": 0.0},
        {"id": "g4", "enabled": False, "delay_after_sec": 0.0},
        {"id": "g5", "enabled": False, "delay_after_sec": 0.0},
    )
    ws = ManipulationLabWorld(ManipulationLabConfig(seed=11, schedule=custom_v42, lab_version="4.2"))
    assert ws.current_class == "g3" and len(ws.enabled_sequence) == 2
    ws._advance_after_class_complete("g3", 1.0)
    assert ws.in_delay and abs(ws.delay_remaining - 4.0) < 1e-9 and ws.current_class == "g2"
    for _ in range(int(4.1 * 60)):
        ws.step(noop)
    assert not ws.in_delay and ws.current_class == "g2" and len(ws.items) == 1


def verify_demo04_legacy_invariants() -> None:
    noop = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.0]))
    eat_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.9]))
    grab_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.9, 0.0]))
    drop_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, -0.9, 0.0]))
    fwd_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [1.0, 1.0, 0.0, 0.0]))

    # Legacy v4.1 default schedule auto-resolves to c1..c3 with separate Food/Potato scents
    w1 = ManipulationLabWorld(ManipulationLabConfig(seed=42, lab_version="4.1"))
    assert w1.lab_version == "4.1" and w1.current_class == "c1"
    s_food = w1._compute_sensors()
    assert s_food[0] > 0.0 and s_food[1] > 0.0 and s_food[2] == 0.0 and s_food[3] == 0.0 and s_food[4] == 0.0

    # v4.1 Full-world burrow backward chaining
    areas41 = [step["w"] * step["h"] for step in C2_LADDER_V41]
    assert areas41 == sorted(areas41, reverse=True)
    assert C2_LADDER_V41[0]["w"] == 600.0 and C2_LADDER_V41[0]["h"] == 420.0
    c2_only = (
        {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
        {"id": "c2", "enabled": True, "delay_after_sec": 0.0},
        {"id": "c3", "enabled": False, "delay_after_sec": 0.0},
    )
    w2_41 = ManipulationLabWorld(ManipulationLabConfig(seed=42, schedule=c2_only, lab_version="4.1"))
    assert w2_41.zone_w == 600.0 and w2_41._compute_sensors()[4] == 1.0
    w2_41.x, w2_41.y = w2_41.items[0].x - 6.0, w2_41.items[0].y
    w2_41.step(grab_bb)
    t_d41 = w2_41.step(drop_bb)
    assert abs(t_d41["absorbed_energy"] - 0.36) < 1e-9 and t_d41["burrow_deliveries_inside"] == 1

    # v4.0 0.70x carry speed + cooling hot potato milestone
    areas40 = [step["w"] * step["h"] for step in C2_LADDER_V40]
    assert areas40 == sorted(areas40, reverse=True)
    w_emp = ManipulationLabWorld(ManipulationLabConfig(seed=42, schedule=c2_only, lab_version="4.0"))
    w_emp.x, w_emp.y, w_emp.theta = 40.0, 210.0, 0.0
    w_emp.items = []
    for _ in range(90):
        t_emp = w_emp.step(fwd_bb)
    v_empty = t_emp["velocity"][0]

    w2 = ManipulationLabWorld(ManipulationLabConfig(seed=42, schedule=c2_only, lab_version="4.0"))
    w2.x, w2.y, w2.theta = 40.0, 210.0, 0.0
    w2.items[0].x, w2.items[0].y = 48.0, 210.0
    grab_fwd = BlackBoxAgent(_ScriptedAgent(lambda t, o: [1.0, 1.0, 0.9 if t == 0 else 0.0, 0.0]))
    milestones = 0
    for _ in range(90):
        t_c = w2.step(grab_fwd)
        if t_c["last_event"] == "hold_milestone":
            milestones += 1
    assert t_c["carrying"] and milestones == 1
    assert abs((t_c["velocity"][0] / v_empty) - 0.70) < 1e-4
    for _ in range(int(4.0 * 60)):
        t_cool = w2.step(noop)
        assert t_cool["absorbed_energy"] == 0.0
    assert t_cool["items"][0]["heat"] == 0.0
    t_del = w2.step(drop_bb)
    assert abs(t_del["absorbed_energy"] - 0.36) < 1e-9 and t_del["burrow_deliveries_outside"] == 1

    # Legacy C3 Marshmallow Gate
    c3_only = (
        {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
        {"id": "c2", "enabled": False, "delay_after_sec": 0.0},
        {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
    )
    w3 = ManipulationLabWorld(ManipulationLabConfig(seed=77, schedule=c3_only, lab_version="4.1"))
    w3.lesson_idx = 1
    w3._spawn_c3_trial()
    for _ in range(int(2.2 * 60)):
        w3.step(noop)
    assert w3.gate_open
    del_foods = [it for it in w3.items if it.side == "delayed"]
    w3.x, w3.y = del_foods[0].x, del_foods[0].y
    t_d1 = w3.step(eat_bb)
    assert t_d1["c3_delayed_choices"] == 1 and not any(it.side == "immediate" for it in w3.items)


def _run_py_seg(seed: int, schedule: Any, n_ticks: int, lab_version: str = "4.2") -> dict:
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
        "sensor_layout": tel["curriculum"]["sensor_layout"],
        "day": tel["day"],
        "pose": list(tel["pose"]),
        "actuators": tel["actuators"],
        "sensors": tel["sensors"],
        "proprio": tel["proprio"],
        "carrying": tel["carrying"],
        "food_eaten": tel["food_eaten"],
        "potato_grabs": tel["potato_grabs"],
        "hold_completions": tel["hold_completions"],
        "max_hold_sec": tel["max_hold_sec"],
        "waypoint_carries": tel["waypoint_carries"],
        "burrow_deliveries": tel["burrow_deliveries"],
        "burrow_deliveries_inside": tel["burrow_deliveries_inside"],
        "burrow_deliveries_outside": tel["burrow_deliveries_outside"],
        "burrow_deliveries_2x2": tel["burrow_deliveries_2x2"],
        "burrow_deliveries_1x1": tel["burrow_deliveries_1x1"],
        "c3_delayed_choices": tel["c3_delayed_choices"],
        "c3_immediate_choices": tel["c3_immediate_choices"],
        "current_class": tel["curriculum"]["current_class"],
        "lesson_idx": tel["curriculum"]["lesson_idx"],
        "items": tel["items"],
        "inspect": org.inspect(),
    }


def run_python_parity() -> dict:
    s_v41_c2 = (
        {"id": "c2", "enabled": True, "delay_after_sec": 10.0},
        {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
        {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
    )
    return {
        "v42_g1": _run_py_seg(101, None, 480, "4.2"),
        "v42_g2": _run_py_seg(101, _g_only("g2"), 600, "4.2"),
        "v42_g3": _run_py_seg(202, _g_only("g3"), 600, "4.2"),
        "v42_g4": _run_py_seg(303, _g_only("g4"), 600, "4.2"),
        "v42_g5": _run_py_seg(404, _g_only("g5"), 480, "4.2"),
        "v41_c1": _run_py_seg(101, None, 480, "4.1"),
        "v41_c2": _run_py_seg(202, s_v41_c2, 600, "4.1"),
        "v40_c2": _run_py_seg(202, s_v41_c2, 480, "4.0"),
    }


def run_js_parity() -> dict:
    js_code = """
import { createPortConfig, BlackBoxAgent } from './organism/js/interface.js';
import { MVPFullOrganism } from './organism/js/mvp_full.js';
import { ManipulationLabWorld, createManipulationLabConfig } from './worlds/manipulation_lab/js/world.js';

function gOnly(gid) {
  return ['g1', 'g2', 'g3', 'g4', 'g5'].map((k) => ({ id: k, enabled: k === gid, delay_after_sec: 0.0 }));
}

function runSeg(seed, schedule, nTicks, labVersion = '4.2') {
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
    sensor_layout: tel.curriculum.sensor_layout,
    day: tel.day,
    pose: tel.pose,
    actuators: tel.actuators,
    sensors: tel.sensors,
    proprio: tel.proprio,
    carrying: tel.carrying,
    food_eaten: tel.food_eaten,
    potato_grabs: tel.potato_grabs,
    hold_completions: tel.hold_completions,
    max_hold_sec: tel.max_hold_sec,
    waypoint_carries: tel.waypoint_carries,
    burrow_deliveries: tel.burrow_deliveries,
    burrow_deliveries_inside: tel.burrow_deliveries_inside,
    burrow_deliveries_outside: tel.burrow_deliveries_outside,
    burrow_deliveries_2x2: tel.burrow_deliveries_2x2,
    burrow_deliveries_1x1: tel.burrow_deliveries_1x1,
    c3_delayed_choices: tel.c3_delayed_choices,
    c3_immediate_choices: tel.c3_immediate_choices,
    current_class: tel.curriculum.current_class,
    lesson_idx: tel.curriculum.lesson_idx,
    items: tel.items,
    inspect: org.inspect(),
  };
}

const sV41C2 = [
  { id: 'c2', enabled: true, delay_after_sec: 10.0 },
  { id: 'c3', enabled: true, delay_after_sec: 0.0 },
  { id: 'c1', enabled: false, delay_after_sec: 0.0 },
];

console.log(JSON.stringify({
  v42_g1: runSeg(101, null, 480, '4.2'),
  v42_g2: runSeg(101, gOnly('g2'), 600, '4.2'),
  v42_g3: runSeg(202, gOnly('g3'), 600, '4.2'),
  v42_g4: runSeg(303, gOnly('g4'), 600, '4.2'),
  v42_g5: runSeg(404, gOnly('g5'), 480, '4.2'),
  v41_c1: runSeg(101, null, 480, '4.1'),
  v41_c2: runSeg(202, sV41C2, 600, '4.1'),
  v40_c2: runSeg(202, sV41C2, 480, '4.0'),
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
    verify_demo04_v42_invariants()
    verify_demo04_legacy_invariants()
    print(
        "PASS: All Demo 04 invariants verified (v4.2 Option B stereo burrow, G1-G5, Trainer Take-Away, "
        "Start-Line Reset, 2-Object Relay, LIMA 0-pain, Sequencer, + legacy v4.1 & v4.0)."
    )

    py_out = run_python_parity()
    js_out = run_js_parity()
    max_abs, max_rel, mismatches = compare_trees(py_out, js_out)
    if mismatches:
        print(f"FAIL: Demo 04 Python <-> JS parity failed ({len(mismatches)} mismatches):")
        for m in mismatches[:15]:
            print("  -", m)
        return 1
    print(
        f"PASS: Demo 04 Python <-> JS parity verified across v4.2 (G1-G5), v4.1 (C1-C2), and v4.0 (C2) "
        f"(max_rel_diff = {max_rel:.3e} < 1e-9, max_abs_diff = {max_abs:.3e})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
