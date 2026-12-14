"""Verification suite for Demo 04 (Manipulation & Delayed-Gratification Lab — v4.4 / v4.3 / v4.2 / v4.1 / v4.0).

Verifies:
1. Demo 04.4 (default) Exponential Progression & Unseen-Reward Wait Pad invariants:
   - Default lab_version=="4.4" with curve_mode=="exponential" and 7-grade schedule [g1..g6].
   - Convex exponential G1 curve (beta=2.2): strictly accelerating step sizes (30.0 -> 320.0 px).
   - Un-cheatable G6 Unseen-Reward Wait Pad (L0-L1 Charge Pad -> L2-L6 Leave It & Silent Wait):
     * ZERO food items exist inside the Wait Pad until sustained dwell completes.
     * Upon dwell completion, zone_active turns False immediately and unseen 2x/3x food bursts out.
     * Eating 1x immediate food clears arena, enforces compensatory empty ITI (18-28 s), pain == 0.0.
     * Stateless DumbChemotaxisAgent scores 0/20 = 0.0% across L2..L6 (falsification gate).
2. Demo 04.3 (7-Grade Return Journey & Multi-Axis Relay), v4.2, v4.1, and v4.0 backward compatibility.
3. Exact Python <-> JS numerical parity (< 1e-9) across v4.4 (G1/G6 L0/G6 L5), v4.3 (G1/G4/G4.5/G5R/G6),
   v4.2 (G1..G5), v4.1 (C1..C2), and v4.0 (C2) using untouched MVPFullOrganism v1.1.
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
    G4_LADDER_V43,
    G45_LADDER,
    G5_RELAY_LADDER,
    G6_UNSEEN_LADDER,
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


def _g43_only(gid: str) -> Tuple[dict, ...]:
    return tuple(
        {"id": k, "enabled": (k == gid), "delay_after_sec": 0.0}
        for k in ("g1", "g2", "g3", "g4", "g45", "g5r", "g6")
    )


def verify_demo04_v44_invariants() -> None:
    noop = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.0]))
    eat_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.9]))

    # 1. Default version is 4.4 with convex exponential G1 curve and 7-grade schedule
    w = ManipulationLabWorld(ManipulationLabConfig(seed=42))
    assert w.lab_version == "4.4"
    tel0 = w.telemetry()
    assert tel0["curriculum"]["curve_mode"] == "exponential"
    assert [e["id"] for e in w.schedule] == ["g1", "g2", "g3", "g4", "g45", "g5r", "g6"]
    pts = [p["value"] for p in tel0["curriculum"]["curve_points"]]
    assert len(pts) == 6 and abs(pts[0] - 30.0) < 1e-6 and abs(pts[-1] - 320.0) < 1e-6
    deltas = [pts[i + 1] - pts[i] for i in range(len(pts) - 1)]
    for i in range(len(deltas) - 1):
        assert deltas[i + 1] > deltas[i] + 1.0, f"v4.4 G1 curve must be strictly convex/accelerating: {deltas}"

    # 2. G6 L0 Charge Pad: ZERO food inside Wait Pad before sustained dwell completes
    assert len(G6_UNSEEN_LADDER) == 7
    w6 = ManipulationLabWorld(ManipulationLabConfig(seed=77, schedule=_g43_only("g6"), lab_version="4.4"))
    assert w6.current_class == "g6" and w6.lesson_idx == 0
    assert w6.zone_active and not w6._g6_reward_spawned and not w6._g6_has_temptation
    assert len(w6.items) == 0, "G6 L0 Charge Pad must start with ZERO food items!"
    pad_cx = w6.zone_x + w6.zone_w * 0.5
    pad_cy = w6.zone_y + w6.zone_h * 0.5
    w6.x, w6.y = pad_cx, pad_cy
    spawned = False
    for _ in range(90):
        t = w6.step(noop)
        assert t["pain"] == 0.0
        if t["last_event"] == "wait_reward_spawned":
            spawned = True
            break
    assert spawned, "Sustained dwell inside L0 Wait Pad must materialize unseen food!"
    assert not w6.zone_active and w6.gate_open and len(w6.items) == 2
    assert all(it.kind == "food" and it.side == "delayed" for it in w6.items)
    # Eating L0 non-temptation charge-pad reward must NOT inflate temptation delayed_choices
    for it in list(w6.items):
        w6.x, w6.y = it.x, it.y
        w6.step(eat_bb)
    assert w6.c3_delayed_choices == 0, "Non-temptation Charge Pad L0-L1 must not count as temptation delayed choice!"

    # 3. G6 L4 Temptation Trial: ZERO food inside Wait Pad, edge-graze decay, compensatory ITI on 1x
    w6.lesson_idx = 4
    w6._spawn_g6_unseen_trial()
    assert w6._g6_has_temptation and len(w6.items) == 1 and w6.items[0].side == "immediate"
    assert not w6._is_in_zone(w6.items[0].x, w6.items[0].y)
    # Verify dwell accumulates inside pad and decays outside pad (anti-edge-graze)
    w6.x, w6.y = w6.zone_x + w6.zone_w * 0.5, w6.zone_y + w6.zone_h * 0.5
    for _ in range(30):
        w6.step(noop)
    dw_in = w6.wait_dwell
    assert dw_in > 0.40
    w6.x, w6.y = 300.0, 380.0
    for _ in range(20):
        w6.step(noop)
    assert w6.wait_dwell < dw_in - 0.15, "Wait dwell must decay when stepping outside pad!"
    # Eating 1x immediate food clears arena & enforces compensatory empty ITI (22.0 s on L4)
    imm_food = w6.items[0]
    w6.x, w6.y = imm_food.x, imm_food.y
    t_imm = w6.step(eat_bb)
    assert t_imm["last_event"] == "chose_immediate" and t_imm["pain"] == 0.0
    assert len(w6.items) == 0 and not w6.zone_active and w6._g6_iti_remaining > 20.0
    assert w6.c3_immediate_choices == 1

    # 4. Falsification Gate: Stateless DumbChemotaxisAgent MUST score 0/20 = 0.0% on L2..L6!
    def _dumb_chemo(_t: int, o: Observation) -> List[float]:
        diff = o.sensors[1] - o.sensors[0]
        turn = max(-1.0, min(1.0, 8.0 * diff))
        return [max(-1.0, min(1.0, 0.85 - turn)), max(-1.0, min(1.0, 0.85 + turn)), 0.0, 1.0 if o.sensors[4] > 0.5 else 0.0]

    dumb_bb = BlackBoxAgent(_ScriptedAgent(_dumb_chemo))
    total_del, total_imm = 0, 0
    for lvl in range(2, 7):
        wd = ManipulationLabWorld(ManipulationLabConfig(seed=900 + lvl, schedule=_g43_only("g6"), lab_version="4.4"))
        wd.lesson_idx = lvl
        wd._spawn_g6_unseen_trial()
        for _ in range(14000):
            pd, pi = wd.c3_delayed_choices, wd.c3_immediate_choices
            wd.step(dumb_bb, include_telemetry=False)
            if wd.c3_delayed_choices > pd or wd.c3_immediate_choices > pi:
                wd.lesson_idx = lvl
                wd._lesson_window = []
                if wd.c3_delayed_choices + wd.c3_immediate_choices >= 4:
                    break
        total_del += wd.c3_delayed_choices
        total_imm += wd.c3_immediate_choices
    assert total_imm == 20 and total_del == 0, f"DumbChemotaxisAgent MUST score 0/20 on v4.4 G6, got {total_del}/{total_del + total_imm}!"


def verify_demo04_v43_invariants() -> None:
    noop = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.0]))
    eat_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.9]))
    grab_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.9, 0.0]))
    drop_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, -0.9, 0.0]))
    fwd_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [1.0, 1.0, 0.0, 0.0]))

    # 1. Explicit v4.3 preserves 7-grade schedule G1..G6, knee_log curve, and Option B stereo burrow port
    w = ManipulationLabWorld(ManipulationLabConfig(seed=42, lab_version="4.3"))
    assert w.lab_version == "4.3"
    assert [e["id"] for e in w.schedule] == ["g1", "g2", "g3", "g4", "g45", "g5r", "g6"]
    assert w.telemetry()["curriculum"]["sensor_layout"] == "v4.2_stereo_burrow"
    assert w.current_class == "g1"

    # 2. v4.3 G4 ladder has 5 single-trip lessons all with start_reset=True and relay=1
    assert len(G4_LADDER_V43) == 5
    assert all(s["start_reset"] and s["relay"] == 1 for s in G4_LADDER_V43)
    assert G4_LADDER_V43[-1]["w"] == 120.0 and G4_LADDER_V43[-1]["h"] == 120.0

    # 3. G4.5A (Leave Nest): mouse starts empty-handed inside 2x2 burrow, anchored food outside (+0.36)
    assert len(G45_LADDER) == 6
    w45 = ManipulationLabWorld(ManipulationLabConfig(seed=42, schedule=_g43_only("g45"), lab_version="4.3"))
    assert w45.current_class == "g45" and w45.zone_w == 120.0 and w45.zone_h == 120.0
    assert w45._is_in_zone(w45.x, w45.y), "G4.5A must start mouse inside 2x2 burrow!"
    assert len(w45.items) == 1 and w45.items[0].kind == "food" and w45.items[0].anchored
    assert not w45._is_in_zone(w45.items[0].x, w45.items[0].y), "G4.5A food must spawn outside burrow!"
    w45.x, w45.y = w45.items[0].x, w45.items[0].y
    t_leave = w45.step(eat_bb)
    assert t_leave["last_event"] == "g45_left_nest"
    assert abs(t_leave["absorbed_energy"] - 0.36) < 1e-9
    assert t_leave["g45_leave_completions"] == 1

    # 4. G4.5B (Drop -> Outside Food): drop inside 2x2 pays 0.0 inside & spawns +0.36 food outside!
    w45.lesson_idx = 2
    w45._spawn_g45_trial(initial_entry=False)
    while w45._g45_active_step["mode"] != "drop_out_food":
        w45._spawn_g45_trial(initial_entry=False)
    assert w45._g45_phase == "drop_for_out_food"
    assert len(w45.items) == 1 and w45.items[0].kind == "potato"
    w45.x, w45.y, w45.theta = w45.items[0].x - 6.0, w45.items[0].y, 0.0
    w45.step(grab_bb)
    assert w45.held_item_id is not None
    w45.x, w45.y, w45.theta = w45.zone_x + 50.0, w45.zone_y + 50.0, 0.0
    t_b1 = w45.step(drop_bb)
    assert t_b1["last_event"] == "g45_drop_spawn_food"
    assert t_b1["absorbed_energy"] == 0.0, "G4.5B drop inside burrow must pay 0.0 inside!"
    assert w45._is_in_zone(w45.x, w45.y), "G4.5B must NOT teleport mouse after drop!"
    assert w45._g45_phase == "eat_out" and len(w45.items) == 1 and w45.items[0].kind == "food"
    assert not w45._is_in_zone(w45.items[0].x, w45.items[0].y)
    w45.x, w45.y = w45.items[0].x, w45.items[0].y
    t_b2 = w45.step(eat_bb)
    assert t_b2["last_event"] == "g45_ate_outside_reward"
    assert abs(t_b2["absorbed_energy"] - 0.36) < 1e-9
    assert t_b2["g45_out_food_completions"] == 1

    # 5. G4.5C (Fading Bridge Relay): drop 1 pays 0.0 inside, spawns 2nd obj + bridge snack; drop 2 pays +0.36!
    w45.lesson_idx = 4
    w45._spawn_g45_trial(initial_entry=False)
    while w45._g45_active_step["mode"] != "bridge" or w45._g45_active_step["food_prob"] < 1.0:
        w45._spawn_g45_trial(initial_entry=False)
    assert w45._g45_phase == "bridge_drop1"
    w45.x, w45.y, w45.theta = w45.items[0].x - 6.0, w45.items[0].y, 0.0
    w45.step(grab_bb)
    w45.x, w45.y, w45.theta = w45.zone_x + 50.0, w45.zone_y + 50.0, 0.0
    t_c1 = w45.step(drop_bb)
    assert t_c1["last_event"] == "g45_bridge_first_drop" and t_c1["absorbed_energy"] == 0.0
    assert w45._g45_phase == "bridge_drop2"
    kinds = sorted(it.kind for it in w45.items)
    assert kinds == ["food", "potato"], f"Expected bridge food + 2nd carry obj, got {kinds}"
    bridge_food = [it for it in w45.items if it.kind == "food"][0]
    w45.x, w45.y = bridge_food.x, bridge_food.y
    t_bs = w45.step(eat_bb)
    assert t_bs["last_event"] == "g45_bridge_snack" and abs(t_bs["absorbed_energy"] - 0.20) < 1e-9
    assert w45._g45_phase == "bridge_drop2" and len(w45.items) == 1 and w45.items[0].kind == "potato"
    w45.x, w45.y, w45.theta = w45.items[0].x - 6.0, w45.items[0].y, 0.0
    w45.step(grab_bb)
    w45.x, w45.y, w45.theta = w45.zone_x + 50.0, w45.zone_y + 50.0, 0.0
    t_c2 = w45.step(drop_bb)
    assert t_c2["last_event"] == "g45_bridge_relay" and abs(t_c2["absorbed_energy"] - 0.36) < 1e-9
    assert t_c2["g45_bridge_relays"] == 1

    # 6. G5 (g5r, Relaxed 2-Object Relay): zero outside food, zero reset between objects, 2x2 & 1x1 tracking
    assert len(G5_RELAY_LADDER) == 5
    assert all(s["relay"] == 2 for s in G5_RELAY_LADDER)
    w5r = ManipulationLabWorld(ManipulationLabConfig(seed=42, schedule=_g43_only("g5r"), lab_version="4.3"))
    w5r.lesson_idx = 1  # 2x2 Close Relay (120x120 @ +28px)
    w5r._spawn_g5r_trial(initial_entry=False)
    while w5r._g5r_active_step["w"] != 120.0:
        w5r._spawn_g5r_trial(initial_entry=False)
    w5r.x, w5r.y, w5r.theta = w5r.items[0].x - 6.0, w5r.items[0].y, 0.0
    w5r.step(grab_bb)
    w5r.x, w5r.y, w5r.theta = w5r.zone_x + 50.0, w5r.zone_y + 50.0, 0.0
    t_r1 = w5r.step(drop_bb)
    assert t_r1["last_event"] == "relay_first_drop"
    assert abs(t_r1["absorbed_energy"] - w5r.config.relay_first_energy) < 1e-9
    assert w5r._is_in_zone(w5r.x, w5r.y), "G5 Relay must NOT reset mouse after 1st drop!"
    assert len(w5r.items) == 1 and w5r.items[0].kind == "potato"
    assert not w5r._is_in_zone(w5r.items[0].x, w5r.items[0].y)
    w5r.x, w5r.y, w5r.theta = w5r.items[0].x - 6.0, w5r.items[0].y, 0.0
    w5r.step(grab_bb)
    w5r.x, w5r.y, w5r.theta = w5r.zone_x + 50.0, w5r.zone_y + 50.0, 0.0
    t_r2 = w5r.step(drop_bb)
    assert t_r2["last_event"] == "relay_complete" and abs(t_r2["absorbed_energy"] - 0.36) < 1e-9
    assert t_r2["pure_relays_completed"] == 1 and t_r2["pure_relays_2x2"] == 1 and t_r2["pure_relays_1x1"] == 0

    # L4 1x1 Precision Relay (60x60)
    w5r.lesson_idx = 4
    w5r._spawn_g5r_trial(initial_entry=False)
    while w5r._g5r_active_step["w"] != 60.0:
        w5r._spawn_g5r_trial(initial_entry=False)
    for _ in range(2):
        w5r.x, w5r.y, w5r.theta = w5r.items[0].x - 6.0, w5r.items[0].y, 0.0
        w5r.step(grab_bb)
        w5r.x, w5r.y, w5r.theta = w5r.zone_x + 30.0, w5r.zone_y + 30.0, 0.0
        t_1x1 = w5r.step(drop_bb)
    assert t_1x1["pure_relays_completed"] == 2 and t_1x1["pure_relays_1x1"] == 1

    # 7. G6 Marshmallow Gate (0 pain on closed gate)
    w6 = ManipulationLabWorld(ManipulationLabConfig(seed=77, schedule=_g43_only("g6"), lab_version="4.3"))
    assert w6.current_class == "g6" and w6.gate_active
    w6.lesson_idx = 2
    w6._spawn_c3_trial()
    gx, gy, gw, gh = w6.gate_rect
    w6.x, w6.y, w6.theta = gx + gw * 0.5, gy + gh + 20.0, -math.pi * 0.5
    for _ in range(30):
        t_bump = w6.step(fwd_bb)
        assert t_bump["pain"] == 0.0, "LIMA VIOLATION: G6 Marshmallow Gate emitted pain!"

    # 8. v4.3 Sequencer reorder + post-grade delay (g45 -> 3.0s delay -> g5r)
    custom_v43 = (
        {"id": "g45", "enabled": True, "delay_after_sec": 3.0},
        {"id": "g5r", "enabled": True, "delay_after_sec": 0.0},
        {"id": "g1", "enabled": False, "delay_after_sec": 0.0},
        {"id": "g2", "enabled": False, "delay_after_sec": 0.0},
        {"id": "g3", "enabled": False, "delay_after_sec": 0.0},
        {"id": "g4", "enabled": False, "delay_after_sec": 0.0},
        {"id": "g6", "enabled": False, "delay_after_sec": 0.0},
    )
    ws = ManipulationLabWorld(ManipulationLabConfig(seed=11, schedule=custom_v43, lab_version="4.3"))
    assert ws.current_class == "g45" and len(ws.enabled_sequence) == 2
    ws._advance_after_class_complete("g45", 1.0)
    assert ws.in_delay and abs(ws.delay_remaining - 3.0) < 1e-9 and ws.current_class == "g5r"
    for _ in range(int(3.1 * 60)):
        ws.step(noop)
    assert not ws.in_delay and ws.current_class == "g5r" and len(ws.items) == 1


def verify_demo04_v42_invariants() -> None:
    noop = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.0]))
    eat_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.9]))
    grab_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.9, 0.0]))
    drop_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, -0.9, 0.0]))
    fwd_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [1.0, 1.0, 0.0, 0.0]))

    # 1. Explicit v4.2 mode preserves G1..G5 and Option B sensor port
    w1 = ManipulationLabWorld(ManipulationLabConfig(seed=42, lab_version="4.2"))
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


def _run_py_seg(
    seed: int,
    schedule: Any,
    n_ticks: int,
    lab_version: str = "4.3",
    start_lesson: int = 0,
) -> dict:
    w = ManipulationLabWorld(ManipulationLabConfig(seed=seed, schedule=schedule, lab_version=lab_version))
    if start_lesson > 0:
        w.lesson_idx = start_lesson
        w._spawn_current_trial(initial_entry=True)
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
        "g45_leave_completions": tel["g45_leave_completions"],
        "g45_out_food_completions": tel["g45_out_food_completions"],
        "g45_bridge_relays": tel["g45_bridge_relays"],
        "pure_relays_completed": tel["pure_relays_completed"],
        "pure_relays_2x2": tel["pure_relays_2x2"],
        "pure_relays_1x1": tel["pure_relays_1x1"],
        "g45_phase": tel["g45_phase"],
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
        "v44_g1": _run_py_seg(101, None, 480, "4.4"),
        "v44_g6_l0": _run_py_seg(202, _g43_only("g6"), 480, "4.4", 0),
        "v44_g6_l5": _run_py_seg(404, _g43_only("g6"), 480, "4.4", 5),
        "v43_g1": _run_py_seg(101, None, 480, "4.3"),
        "v43_g4": _run_py_seg(303, _g43_only("g4"), 600, "4.3"),
        "v43_g45_leave": _run_py_seg(404, _g43_only("g45"), 600, "4.3", 0),
        "v43_g45_drop_out": _run_py_seg(404, _g43_only("g45"), 600, "4.3", 2),
        "v43_g45_bridge": _run_py_seg(505, _g43_only("g45"), 600, "4.3", 4),
        "v43_g5r_l0": _run_py_seg(505, _g43_only("g5r"), 600, "4.3", 0),
        "v43_g5r_l1": _run_py_seg(606, _g43_only("g5r"), 600, "4.3", 1),
        "v43_g6": _run_py_seg(404, _g43_only("g6"), 480, "4.3"),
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

function g43Only(gid) {
  return ['g1', 'g2', 'g3', 'g4', 'g45', 'g5r', 'g6'].map((k) => ({ id: k, enabled: k === gid, delay_after_sec: 0.0 }));
}

function runSeg(seed, schedule, nTicks, labVersion = '4.4', startLesson = 0) {
  const w = new ManipulationLabWorld(createManipulationLabConfig({ seed, schedule, lab_version: labVersion }));
  if (startLesson > 0) {
    w.lesson_idx = startLesson;
    w._spawnCurrentTrial(true);
  }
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
    g45_leave_completions: tel.g45_leave_completions,
    g45_out_food_completions: tel.g45_out_food_completions,
    g45_bridge_relays: tel.g45_bridge_relays,
    pure_relays_completed: tel.pure_relays_completed,
    pure_relays_2x2: tel.pure_relays_2x2,
    pure_relays_1x1: tel.pure_relays_1x1,
    g45_phase: tel.g45_phase,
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
  v44_g1: runSeg(101, null, 480, '4.4'),
  v44_g6_l0: runSeg(202, g43Only('g6'), 480, '4.4', 0),
  v44_g6_l5: runSeg(404, g43Only('g6'), 480, '4.4', 5),
  v43_g1: runSeg(101, null, 480, '4.3'),
  v43_g4: runSeg(303, g43Only('g4'), 600, '4.3'),
  v43_g45_leave: runSeg(404, g43Only('g45'), 600, '4.3', 0),
  v43_g45_drop_out: runSeg(404, g43Only('g45'), 600, '4.3', 2),
  v43_g45_bridge: runSeg(505, g43Only('g45'), 600, '4.3', 4),
  v43_g5r_l0: runSeg(505, g43Only('g5r'), 600, '4.3', 0),
  v43_g5r_l1: runSeg(606, g43Only('g5r'), 600, '4.3', 1),
  v43_g6: runSeg(404, g43Only('g6'), 480, '4.3'),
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
    verify_demo04_v44_invariants()
    verify_demo04_v43_invariants()
    verify_demo04_v42_invariants()
    verify_demo04_legacy_invariants()
    print(
        "PASS: All Demo 04 invariants verified (v4.4 Exponential + Unseen-Reward Wait Pad + 0% Chemotaxis Gate, "
        "v4.3 Return Journey & Multi-Axis Relay, v4.2 Option B stereo burrow G1-G5, LIMA 0-pain, Sequencer, + legacy v4.1 & v4.0)."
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
        f"PASS: Demo 04 Python <-> JS parity verified across v4.4 (G1/G6 L0/L5), v4.3 (G1/G4/G4.5/G5R/G6), "
        f"v4.2 (G1-G5), v4.1 (C1-C2), and v4.0 (C2) (max_rel_diff = {max_rel:.3e} < 1e-9, max_abs_diff = {max_abs:.3e})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
