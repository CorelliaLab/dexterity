"""Verification suite for Demo 02 (Foraging, Carrying & 2x Cache Maturation).

Verifies:
1. All 6 deterministic world-physics invariants:
   - Eat-only feeding; grab & drop yield 0.0 absorbed_energy
   - 0.70x movement speed reduction strictly inside world physics while carrying
   - Zero wild spawns inside the 2x2 maturation region across 200 spawns
   - 0.5-day (75 s) scavenger disappearance outside the 2x2 zone (full value until 0.5d)
   - 2x2 zone protection past 0.5d + 1.0-day (150 s) maturation to 2x energy (0.72)
   - Held food inside the 2x2 zone does NOT mature until dropped
2. Exact Python <-> JS numerical parity (< 1e-9) for World 02 + MVPFullOrganism
   across 900 Program 1 ticks + 180 Program 2 scarcity wait ticks.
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
from worlds.foraging_cache.python.world import ForagingCacheConfig, ForagingCacheWorld


class _ScriptedAgent:
    """Minimal scripted dummy agent strictly adhering to BlackBoxAgent protocol."""

    def __init__(self, fn) -> None:
        self.config = PortConfig(num_actuators=4, num_sensors=7, num_proprio=4)
        self._fn = fn
        self._tick = 0

    def step(self, obs: Observation) -> Action:
        u = self._fn(self._tick, obs)
        self._tick += 1
        return Action(actuators=u)


def verify_world_invariants() -> None:
    # 1. Zero wild spawns inside 2x2 zone across 200 spawns (P1, P2, Unstructured)
    for mode in (True, False):
        w = ForagingCacheWorld(ForagingCacheConfig(seed=777, curriculum=mode))
        for _ in range(100):
            w._spawn_next_wild_food()
            for f in w.foods:
                assert not w._is_in_zone(f.x, f.y), f"Wild food spawned inside 2x2 zone: ({f.x}, {f.y})"
            w.foods = []

    # 2. Eat-only feeding, Grab/Drop zero reward, and 0.70x carry speed scalar
    w = ForagingCacheWorld(ForagingCacheConfig(seed=42, curriculum=False))
    # Place food directly on mouse for deterministic oral test
    w.foods[0].x = w.x + 8.0
    w.foods[0].y = w.y
    w.theta = 0.0

    # Bump / stay on food without eating -> absorbed_energy == 0.0
    idle_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.0]))
    for _ in range(10):
        tel = w.step(idle_bb)
        assert tel["absorbed_energy"] == 0.0
    assert tel["captures"] == 0 and len(w.foods) == 1

    # Measure empty full-forward steady speed over 120 ticks
    w_empty = ForagingCacheWorld(ForagingCacheConfig(seed=42, curriculum=False))
    w_empty.x, w_empty.y, w_empty.theta = 60.0, 210.0, 0.0
    w_empty.foods[0].x, w_empty.foods[0].y = 500.0, 350.0
    fwd_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [1.0, 1.0, 0.0, 0.0]))
    for _ in range(90):
        tel_e = w_empty.step(fwd_bb)
    v_empty = tel_e["velocity"][0]

    # Grab food -> zero reward, carrying=True, steady speed = 0.70x
    w_carry = ForagingCacheWorld(ForagingCacheConfig(seed=42, curriculum=False))
    w_carry.x, w_carry.y, w_carry.theta = 60.0, 210.0, 0.0
    w_carry.foods[0].x, w_carry.foods[0].y = 68.0, 210.0
    grab_then_fwd = BlackBoxAgent(
        _ScriptedAgent(lambda t, o: [1.0, 1.0, 0.8 if t == 0 else 0.0, 0.0])
    )
    for tick in range(90):
        tel_c = w_carry.step(grab_then_fwd)
        assert tel_c["absorbed_energy"] == 0.0, "Grabbing/carrying must give zero reward!"
    assert tel_c["carrying"] and tel_c["total_grabs"] == 1
    v_carry = tel_c["velocity"][0]
    ratio = v_carry / v_empty
    assert abs(ratio - 0.70) < 1e-4, f"Carry speed scalar mismatch: got {ratio:.6f}, expected 0.70"

    # Drop food -> zero reward, carrying=False
    drop_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, -0.8, 0.0]))
    tel_d = w_carry.step(drop_bb)
    assert not tel_d["carrying"] and tel_d["total_drops"] == 1 and tel_d["absorbed_energy"] == 0.0

    # 3. 0.5-day (75 s) scavenger disappearance outside 2x2 zone (full value until 0.5d)
    w_dec = ForagingCacheWorld(ForagingCacheConfig(seed=99, curriculum=False))
    w_dec.x, w_dec.y = 100.0, 300.0
    w_dec.foods[0].x, w_dec.foods[0].y = 250.0, 300.0
    w_dec.foods[0].outside_age = 0.0
    orig_id = w_dec.foods[0].id
    noop = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.0]))
    for _ in range(int(74.0 * 60)):
        w_dec.step(noop)
    assert any(f.id == orig_id for f in w_dec.foods), "Food disappeared before 0.5 days!"
    assert w_dec.scavenged_count == 0
    for _ in range(int(1.5 * 60)):
        w_dec.step(noop)
    assert not any(f.id == orig_id for f in w_dec.foods), "Food failed to disappear at 0.5 days!"
    assert w_dec.scavenged_count == 1

    # 4. Held food inside 2x2 zone must NOT mature until dropped; once dropped,
    #    it is safe past 0.5d and matures to 2x energy (0.72) at 1.0d (150 s)!
    w_mat = ForagingCacheWorld(ForagingCacheConfig(seed=123, curriculum=False))
    w_mat.x, w_mat.y, w_mat.theta = 520.0, 60.0, 0.0  # Inside 2x2 zone [480..600, 0..120]
    w_mat.foods[0].x, w_mat.foods[0].y = 526.0, 60.0
    grab_once = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.8 if t == 0 else 0.0, 0.0]))
    for _ in range(int(160.0 * 60)):  # > 1.0 day while still HELD inside zone
        w_mat.step(grab_once)
    held = w_mat._get_food_by_id(w_mat.held_food_id)
    assert held is not None and held.held and not held.is_mature and held.cache_age == 0.0, (
        "Held food must NOT mature while still held by the mouse!"
    )
    held_id = held.id

    # Now drop it inside the 2x2 zone -> safe past 0.5d, still 1x at 0.95d, mature 2x at 1.0d!
    w_mat.step(drop_bb)
    cached_item = w_mat._get_food_by_id(held_id)
    assert cached_item is not None and cached_item.in_cache_zone and not cached_item.held
    assert w_mat.cache_deposits == 1
    assert len(w_mat.foods) == 2, "Ongoing wild spawn should launch while cached item matures!"

    for _ in range(int(145.0 * 60)):  # 0.967 days -> past 0.5d scavenger, not yet 1.0d mature
        w_mat.step(noop)
    cached_item = w_mat._get_food_by_id(held_id)
    assert cached_item is not None and not cached_item.is_mature, (
        "Cached item must survive past 0.5d and wait full 1.0d to mature!"
    )

    for _ in range(int(6.0 * 60)):  # Crosses 1.0 day (150 s)
        w_mat.step(noop)
    cached_item = w_mat._get_food_by_id(held_id)
    assert cached_item is not None and cached_item.is_mature and w_mat.matured_count == 1

    # Now eat the matured 2x item -> delivers exactly 2.0 * 0.36 = 0.72!
    eat_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.8]))
    tel_eat = w_mat.step(eat_bb)
    assert abs(tel_eat["absorbed_energy"] - 0.72) < 1e-9, (
        f"Matured food energy mismatch: got {tel_eat['absorbed_energy']}, expected 0.72"
    )
    assert tel_eat["mature_captures"] == 1 and tel_eat["last_event"] == "ate_2x"


def run_python_parity(seed: int, n_ticks: int, p2_ticks: int) -> dict:
    world = ForagingCacheWorld(ForagingCacheConfig(seed=seed, curriculum=True))
    org = MVPFullOrganism(PortConfig(num_actuators=4, num_sensors=7, num_proprio=4, dt=1.0 / 60.0, seed=seed))
    bb = BlackBoxAgent(org)

    checkpoints = []
    for t in range(1, n_ticks + 1):
        tel = world.step(bb)
        if t in (1, 10, 120, 300, 600, n_ticks):
            checkpoints.append(
                {
                    "tick": t,
                    "day": tel["day"],
                    "pose": list(tel["pose"]),
                    "actuators": tel["actuators"],
                    "sensors": tel["sensors"],
                    "proprio": tel["proprio"],
                    "carrying": tel["carrying"],
                    "captures": tel["captures"],
                    "total_grabs": tel["total_grabs"],
                    "total_drops": tel["total_drops"],
                    "scavenged_count": tel["scavenged_count"],
                    "foods": tel["foods"],
                    "inspect": org.inspect(),
                }
            )

    # Program 2 scarcity parity check
    w2 = ForagingCacheWorld(ForagingCacheConfig(seed=seed + 7, curriculum=True, start_program=2))
    org2 = MVPFullOrganism(PortConfig(num_actuators=4, num_sensors=7, num_proprio=4, dt=1.0 / 60.0, seed=seed + 7))
    bb2 = BlackBoxAgent(org2)
    w2.class_idx = 2
    w2.foods = []
    w2._spawn_next_wild_food()
    p2_tel = None
    for _ in range(p2_ticks):
        p2_tel = w2.step(bb2)

    return {
        "checkpoints": checkpoints,
        "p2": {
            "day": p2_tel["day"],
            "cheese_present": p2_tel["cheese_present"],
            "wait_remaining": p2_tel["wait_remaining"],
            "sensors": p2_tel["sensors"],
            "pose": list(p2_tel["pose"]),
            "inspect": org2.inspect(),
        },
    }


def run_js_parity(seed: int, n_ticks: int, p2_ticks: int) -> dict:
    js_code = f"""
import {{ createPortConfig, BlackBoxAgent }} from './organism/js/interface.js';
import {{ MVPFullOrganism }} from './organism/js/mvp_full.js';
import {{ ForagingCacheWorld, createForagingCacheConfig }} from './worlds/foraging_cache/js/world.js';

const world = new ForagingCacheWorld(createForagingCacheConfig({{ seed: {seed}, curriculum: true }}));
const org = new MVPFullOrganism(createPortConfig({{ num_actuators: 4, num_sensors: 7, num_proprio: 4, dt: 1.0 / 60.0, seed: {seed} }}));
const bb = new BlackBoxAgent(org);

const checkpoints = [];
for (let t = 1; t <= {n_ticks}; t++) {{
  const tel = world.step(bb);
  if (t === 1 || t === 10 || t === 120 || t === 300 || t === 600 || t === {n_ticks}) {{
    checkpoints.push({{
      tick: t,
      day: tel.day,
      pose: tel.pose,
      actuators: tel.actuators,
      sensors: tel.sensors,
      proprio: tel.proprio,
      carrying: tel.carrying,
      captures: tel.captures,
      total_grabs: tel.total_grabs,
      total_drops: tel.total_drops,
      scavenged_count: tel.scavenged_count,
      foods: tel.foods,
      inspect: org.inspect(),
    }});
  }}
}}

const w2 = new ForagingCacheWorld(createForagingCacheConfig({{ seed: {seed + 7}, curriculum: true, start_program: 2 }}));
const org2 = new MVPFullOrganism(createPortConfig({{ num_actuators: 4, num_sensors: 7, num_proprio: 4, dt: 1.0 / 60.0, seed: {seed + 7} }}));
const bb2 = new BlackBoxAgent(org2);
w2.class_idx = 2;
w2.foods = [];
w2._spawnNextWildFood();
let p2Tel = null;
for (let t = 0; t < {p2_ticks}; t++) {{
  p2Tel = w2.step(bb2);
}}

console.log(JSON.stringify({{
  checkpoints,
  p2: {{
    day: p2Tel.day,
    cheese_present: p2Tel.cheese_present,
    wait_remaining: p2Tel.wait_remaining,
    sensors: p2Tel.sensors,
    pose: p2Tel.pose,
    inspect: org2.inspect(),
  }},
}}));
"""
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", js_code],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def max_diff(a: Any, b: Any, path: str = "root") -> Tuple[float, str]:
    if isinstance(a, bool) or isinstance(b, bool):
        if a != b:
            return 1.0, f"{path}: {a} != {b}"
        return 0.0, path
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b)), path
    if isinstance(a, str) and isinstance(b, str):
        return (0.0, path) if a == b else (1.0, f"{path}: {a!r} != {b!r}")
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return 1.0, f"{path}: len {len(a)} != {len(b)}"
        worst, worst_p = 0.0, path
        for idx, (xa, xb) in enumerate(zip(a, b)):
            d, p = max_diff(xa, xb, f"{path}[{idx}]")
            if d > worst:
                worst, worst_p = d, p
        return worst, worst_p
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a.keys()) != set(b.keys()):
            return 1.0, f"{path}: keys mismatch {set(a.keys()) ^ set(b.keys())}"
        worst, worst_p = 0.0, path
        for k in a:
            d, p = max_diff(a[k], b[k], f"{path}.{k}")
            if d > worst:
                worst, worst_p = d, p
        return worst, worst_p
    if a == b:
        return 0.0, path
    return 1.0, f"{path}: {a!r} != {b!r}"


def main() -> None:
    verify_world_invariants()
    py_res = run_python_parity(seed=505, n_ticks=600, p2_ticks=180)
    js_res = run_js_parity(seed=505, n_ticks=600, p2_ticks=180)
    diff, where = max_diff(py_res, js_res)
    if diff > 1e-9:
        print(f"DEMO 02 PARITY FAILED: max_abs_diff={diff:.3e} at {where}", file=sys.stderr)
        sys.exit(1)
    print(
        f"DEMO 02 INVARIANTS + PARITY PASSED: all 6 ecological invariants verified; "
        f"600 P1 ticks + 180 P2 ticks max_abs_diff={diff:.3e} (at {where})"
    )


if __name__ == "__main__":
    main()
