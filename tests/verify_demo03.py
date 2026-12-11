"""Verification suite for Demo 03 (Paper 13 Coached Caching & Accelerated Seasonal Ecology).

Verifies:
1. Exact Kneedle knee & knee-stopped vs. full-asymptote curve geometry (Paper 13 §1.3).
2. All Paper 13 world-side coaching & ecological invariants:
   - Class 1 Anchored Feed Tube blocks lifting/scent-masking; cache zone inactive (`s[2]=s[3]=s[6]=0`).
   - LIMA Humane Hierarchy: `Observation.pain == 0.0` on timeouts, open-floor drops, raw eating,
     and scavenger losses; `pain >= 0.30` strictly on authentic physical wall collisions.
   - Class 2 `0.70x` carry speed scalar, `1x1 -> 2x2` in-place burrow expansion, bridging treat
     schedule thinning (`100% -> 100% -> 75% -> 50% -> 25% -> 0%`), and rim-settle deposit.
   - Class 3 & Phase 4 pure natural ecology: strictly zero coaching treats/crumbs, zero wild
     spawns inside the `2x2` zone (200 spawns), `0.5d` scavenger decay, `1.0d -> 2x` maturation,
     held-food non-maturation, and `2.5d` Summer <-> `2.5d` Winter (zero wild spawns in Winter).
3. Exact Python <-> JS numerical parity (< 1e-9) across BOTH `MVPFullOrganism v1.1` (Classes 1..4)
   and frozen `MVPFullOrganism v1.0`.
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
from worlds.coached_caching.python.world import (
    CoachedCachingConfig,
    CoachedCachingWorld,
    normalized_log_knee,
)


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


def verify_paper13_invariants() -> None:
    # 1. Exact Kneedle Knee Math (Paper 13 §1.3)
    x_star, y_star = normalized_log_knee(0.08, 100.0)
    expected_x = (1.0 / math.log(9.0)) - (1.0 / 8.0)
    assert abs(x_star - expected_x) < 1e-12, f"Knee x* mismatch: {x_star} vs {expected_x}"
    assert 0.329 < x_star < 0.331 and 0.588 < y_star < 0.591

    w_knee = CoachedCachingWorld(CoachedCachingConfig(mode="coached_knee", seed=101))
    w_asym = CoachedCachingWorld(CoachedCachingConfig(mode="coached_asymptote", seed=101))
    assert abs(w_knee._c1_curve[-1]["x"] - 48.0) < 1e-9
    assert w_knee._c1_curve[-1]["y_frac"] < 0.73
    assert abs(w_asym._c1_curve[-1]["x"] - 100.0) < 1e-9
    assert abs(w_asym._c1_curve[-1]["y_frac"] - 1.0) < 1e-9

    # 2. Class 1 Anchored Feed Tube & Zone Isolation
    w1 = CoachedCachingWorld(CoachedCachingConfig(mode="coached_knee", start_phase=1, seed=42))
    assert not w1.zone_active and len(w1.foods) == 1 and w1.foods[0].anchored
    w1.foods[0].x = w1.x + 8.0
    w1.foods[0].y = w1.y
    w1.theta = 0.0

    # Attempting to GRAB anchored feed-tube food must NOT lift it and must give 0 pain & 0 energy
    grab_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.9, 0.0]))
    tel = w1.step(grab_bb)
    assert tel["sensors"][2] == 0.0 and tel["sensors"][3] == 0.0 and tel["sensors"][6] == 0.0
    assert not tel["carrying"] and tel["total_grabs"] == 0 and tel["absorbed_energy"] == 0.0
    assert tel["pain"] == 0.0

    # Eating anchored feed-tube food feeds naturally (0.36) and passes Class 1 trial
    eat_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.9]))
    tel_e = w1.step(eat_bb)
    assert abs(tel_e["absorbed_energy"] - 0.36) < 1e-9
    assert tel_e["captures"] == 1 and tel_e["coaching"]["total_passes"] == 1 and tel_e["pain"] == 0.0

    # 3. Class 2 Schedule Thinning, 0.70x Carry Speed, In-Place 1x1 -> 2x2 Burrow, LIMA Zero Pain
    w2 = CoachedCachingWorld(CoachedCachingConfig(mode="coached_knee", start_phase=2, seed=42))
    probs = []
    crumbs = []
    sealed_flags = []
    sizes = []
    for li in range(w2.config.c2_lessons):
        w2.lesson_idx = li
        sc = w2._current_c2_schedule()
        probs.append(sc["deposit_treat_prob"])
        crumbs.append(sc["pickup_crumb"])
        sealed_flags.append(sc["sealed_raw"])
        sizes.append("2x2" if sc["use_full_2x2"] else "1x1")
    assert probs == [1.0, 1.0, 0.75, 0.50, 0.25, 0.0], f"Unexpected Class 2 thinning: {probs}"
    assert crumbs[-1] == 0.0 and probs[-1] == 0.0, "Final Class 2 lesson must be strictly 0% treats!"
    assert sealed_flags[0] is True and sealed_flags[-1] is False, "Final Class 2 lesson must unlock raw cheese!"
    assert sizes[:2] == ["1x1", "1x1"] and sizes[2:] == ["2x2", "2x2", "2x2", "2x2"]

    # Check 0.70x carry speed scalar strictly inside world physics
    w_emp = CoachedCachingWorld(CoachedCachingConfig(mode="wild_baseline", seed=42))
    w_emp.x, w_emp.y, w_emp.theta = 60.0, 210.0, 0.0
    w_emp.foods = []
    fwd_bb = BlackBoxAgent(_ScriptedAgent(lambda t, o: [1.0, 1.0, 0.0, 0.0]))
    for _ in range(90):
        tel_emp = w_emp.step(fwd_bb)
    v_empty = tel_emp["velocity"][0]

    w_car = CoachedCachingWorld(CoachedCachingConfig(mode="wild_baseline", seed=42))
    w_car.x, w_car.y, w_car.theta = 60.0, 210.0, 0.0
    w_car.foods = []
    w_car._add_food(68.0, 210.0)
    grab_fwd = BlackBoxAgent(_ScriptedAgent(lambda t, o: [1.0, 1.0, 0.8 if t == 0 else 0.0, 0.0]))
    for _ in range(90):
        tel_car = w_car.step(grab_fwd)
        assert tel_car["absorbed_energy"] == 0.0, "Wild grab/carry must give strictly 0 energy!"
    assert tel_car["carrying"] and abs((tel_car["velocity"][0] / v_empty) - 0.70) < 1e-4

    # Check LIMA Level 5 open-floor drop time-out in Class 2 -> zero pain!
    w2_lima = CoachedCachingWorld(CoachedCachingConfig(mode="coached_knee", start_phase=2, seed=42))
    w2_lima.x, w2_lima.y, w2_lima.theta = 200.0, 260.0, 0.0
    w2_lima.foods[0].x, w2_lima.foods[0].y = 208.0, 260.0
    w2_lima.step(BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.9, 0.0])))
    assert w2_lima.held_food_id is not None
    tel_drop = w2_lima.step(BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, -0.9, 0.0])))
    assert tel_drop["pain"] == 0.0, "LIMA VIOLATION: open-floor drop caused pain!"
    assert tel_drop["coaching"]["timeout_remaining"] > 2.0

    # Check authentic physical wall collision produces pain >= 0.30
    w_wall = CoachedCachingWorld(CoachedCachingConfig(mode="wild_baseline", seed=42))
    w_wall.x, w_wall.y, w_wall.theta = 18.0, 210.0, math.pi
    tel_wall = None
    for _ in range(15):
        tel_wall = w_wall.step(fwd_bb)
        if tel_wall["pain"] > 0.0:
            break
    assert tel_wall is not None and tel_wall["pain"] >= 0.30, "Wall collision must emit authentic nociception!"

    # Check Class 2 cache-rim overlap settle (pad = 6.0) + unsealing + bridge treat
    w2_dep = CoachedCachingWorld(CoachedCachingConfig(mode="coached_knee", start_phase=2, seed=42))
    w2_dep.x, w2_dep.y, w2_dep.theta = 458.0, 90.0, 0.0  # nose at x=478 -> 2 px outside zone_x=480 (within 6px rim!)
    w2_dep.foods[0].x, w2_dep.foods[0].y = 466.0, 90.0
    w2_dep.step(BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.9, 0.0])))
    tel_dep = w2_dep.step(BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, -0.9, 0.0])))
    assert tel_dep["cache_deposits"] == 1
    assert abs(tel_dep["absorbed_energy"] - w2_dep.config.c2_deposit_treat) < 1e-9
    cached = [f for f in w2_dep.foods if f.in_cache_zone]
    assert len(cached) == 1 and not cached[0].sealed_raw and cached[0].x >= 488.0

    # 4. Class 3 & Phase 4 Pure Natural Ecology (Zero Treats, Zero Zone Spawns, 0.5d Decay, 1.0d -> 2x, Seasons)
    w4 = CoachedCachingWorld(CoachedCachingConfig(mode="wild_baseline", seed=777))
    for _ in range(200):
        w4.foods = []
        w4._spawn_wild_summer_food()
        for f in w4.foods:
            assert not w4._is_in_zone(f.x, f.y), f"Wild food spawned inside 2x2 cache: ({f.x}, {f.y})"

    # Zero treats on cache deposit in Phase 4 + held non-maturation + 1.0d -> 2x + 0.5d scavenger
    w_eco = CoachedCachingWorld(CoachedCachingConfig(mode="wild_baseline", seed=99))
    w_eco.x, w_eco.y, w_eco.theta = 520.0, 60.0, 0.0
    w_eco.foods = []
    f_cache = w_eco._add_food(526.0, 60.0)
    f_wild = w_eco._add_food(180.0, 300.0)
    noop = BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.0]))
    # Grab and hold for > 0.5d -> wild item scavenged at 0.5d, held item still immature!
    w_eco.step(BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.9, 0.0])))
    assert w_eco.last_absorbed == 0.0 and w_eco.pickup_crumbs_given == 0
    for _ in range(int(76.0 * 60)):
        w_eco.step(noop)
    assert not any(f.id == f_wild.id for f in w_eco.foods), "Wild item must be scavenged at 0.5d!"
    assert w_eco.scavenged_count >= 1
    held = w_eco._get_food_by_id(f_cache.id)
    assert held is not None and held.held and not held.is_mature and held.cache_age == 0.0

    # Drop in 2x2 during Phase 4 -> strictly 0.0 energy, matures at 1.0d to 2x (0.72)
    tel_wdrop = w_eco.step(BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, -0.9, 0.0])))
    assert tel_wdrop["absorbed_energy"] == 0.0 and tel_wdrop["bridge_treats_given"] == 0
    for _ in range(int(151.0 * 60)):
        w_eco.step(noop)
    mat_item = w_eco._get_food_by_id(f_cache.id)
    assert mat_item is not None and mat_item.is_mature
    tel_weat = w_eco.step(BlackBoxAgent(_ScriptedAgent(lambda t, o: [0.0, 0.0, 0.0, 0.9])))
    assert abs(tel_weat["absorbed_energy"] - 0.72) < 1e-9 and tel_weat["mature_captures"] == 1

    # Verify Summer (2.5d = 375s) -> Winter (2.5d = 375s, ZERO wild spawns!) -> Summer cycle 2
    w_sea = CoachedCachingWorld(CoachedCachingConfig(mode="wild_baseline", seed=505))
    assert w_sea.season_name == "summer" and w_sea.season_cycle == 1
    for _ in range(int(376.0 * 60)):
        w_sea.step(noop)
    assert w_sea.season_name == "winter" and w_sea.season_cycle == 1
    # Clear any summer leftovers and verify ZERO wild spawns occur across an entire 2.4d Winter
    w_sea.foods = []
    for _ in range(int(360.0 * 60)):
        w_sea.step(noop)
        assert len(w_sea.foods) == 0, "Winter famine must spawn ZERO wild food!"
    # Cross into Summer cycle 2
    for _ in range(int(20.0 * 60)):
        w_sea.step(noop)
    assert w_sea.season_name == "summer" and w_sea.season_cycle == 2 and len(w_sea.foods) >= 1


def _run_py_segment(seed: int, version: str, mode: str, start_phase: int, n_ticks: int) -> dict:
    w = CoachedCachingWorld(CoachedCachingConfig(mode=mode, start_phase=start_phase, seed=seed))
    org = MVPFullOrganism(
        PortConfig(num_actuators=4, num_sensors=7, num_proprio=4, dt=1.0 / 60.0, seed=seed),
        version=version,
    )
    bb = BlackBoxAgent(org)
    tel = None
    for _ in range(n_ticks):
        tel = w.step(bb)
    return {
        "day": tel["day"],
        "pose": list(tel["pose"]),
        "actuators": tel["actuators"],
        "sensors": tel["sensors"],
        "proprio": tel["proprio"],
        "carrying": tel["carrying"],
        "captures": tel["captures"],
        "cache_deposits": tel["cache_deposits"],
        "bridge_treats_given": tel["bridge_treats_given"],
        "pickup_crumbs_given": tel["pickup_crumbs_given"],
        "phase_idx": tel["coaching"]["phase_idx"],
        "lesson_idx": tel["coaching"]["lesson_idx"],
        "season": tel["season"],
        "foods": tel["foods"],
        "inspect": org.inspect(),
    }


def run_python_parity() -> dict:
    return {
        "v11_c1": _run_py_segment(505, "1.1", "coached_knee", 1, 600),
        "v11_c2": _run_py_segment(506, "1.1", "coached_knee", 2, 420),
        "v11_c3": _run_py_segment(507, "1.1", "coached_knee", 3, 360),
        "v11_p4": _run_py_segment(508, "1.1", "coached_knee", 4, 360),
        "v11_asym": _run_py_segment(509, "1.1", "coached_asymptote", 1, 360),
        "v11_wild": _run_py_segment(510, "1.1", "wild_baseline", 4, 360),
        "v10_c1": _run_py_segment(505, "1.0", "coached_knee", 1, 450),
    }


def run_js_parity() -> dict:
    js_code = """
import { createPortConfig, BlackBoxAgent } from './organism/js/interface.js';
import { MVPFullOrganism } from './organism/js/mvp_full.js';
import { CoachedCachingWorld, createCoachedCachingConfig } from './worlds/coached_caching/js/world.js';

function runSeg(seed, version, mode, startPhase, nTicks) {
  const w = new CoachedCachingWorld(createCoachedCachingConfig({ mode, start_phase: startPhase, seed }));
  const org = new MVPFullOrganism(
    createPortConfig({ num_actuators: 4, num_sensors: 7, num_proprio: 4, dt: 1.0 / 60.0, seed }),
    { version },
  );
  const bb = new BlackBoxAgent(org);
  let tel = null;
  for (let i = 0; i < nTicks; i++) tel = w.step(bb);
  return {
    day: tel.day,
    pose: tel.pose,
    actuators: tel.actuators,
    sensors: tel.sensors,
    proprio: tel.proprio,
    carrying: tel.carrying,
    captures: tel.captures,
    cache_deposits: tel.cache_deposits,
    bridge_treats_given: tel.bridge_treats_given,
    pickup_crumbs_given: tel.pickup_crumbs_given,
    phase_idx: tel.coaching.phase_idx,
    lesson_idx: tel.coaching.lesson_idx,
    season: tel.season,
    foods: tel.foods,
    inspect: org.inspect(),
  };
}

const out = {
  v11_c1: runSeg(505, '1.1', 'coached_knee', 1, 600),
  v11_c2: runSeg(506, '1.1', 'coached_knee', 2, 420),
  v11_c3: runSeg(507, '1.1', 'coached_knee', 3, 360),
  v11_p4: runSeg(508, '1.1', 'coached_knee', 4, 360),
  v11_asym: runSeg(509, '1.1', 'coached_asymptote', 1, 360),
  v11_wild: runSeg(510, '1.1', 'wild_baseline', 4, 360),
  v10_c1: runSeg(505, '1.0', 'coached_knee', 1, 450),
};
console.log(JSON.stringify(out));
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
    max_abs = 0.0
    max_rel = 0.0
    mismatches: List[str] = []
    if isinstance(a, bool) or isinstance(b, bool):
        if a != b:
            mismatches.append(f"{path}: {a!r} != {b!r}")
        return max_abs, max_rel, mismatches
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        fa, fb = float(a), float(b)
        diff = abs(fa - fb)
        scale = max(1.0, abs(fa), abs(fb))
        rel = diff / scale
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
    verify_paper13_invariants()
    print("PASS: All Paper 13 world-side coaching, LIMA & seasonal ecology invariants verified.")

    py_out = run_python_parity()
    js_out = run_js_parity()
    max_abs, max_rel, mismatches = compare_trees(py_out, js_out)
    if mismatches:
        print(f"FAIL: Python <-> JS Demo 03 parity failed ({len(mismatches)} mismatches):")
        for m in mismatches[:15]:
            print("  -", m)
        return 1
    print(
        f"PASS: Demo 03 Python <-> JS parity verified across all 4 arms (v1.1 C1..P4, asym, wild & v1.0; "
        f"max_rel_diff = {max_rel:.3e} < 1e-9, max_abs_diff = {max_abs:.3e})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
