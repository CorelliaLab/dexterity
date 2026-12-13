"""Multi-seed Curriculum Benchmark for Demo 04.3 (Return Journey & Multi-Axis 2x Relay vs. v4.2 / v4.1 / v4.0).

Evaluates the unmodified `MVP-Full v1.1` organism across six configurations:
  1. v4.3 Full 7-Grade Track (`G1 -> G2 -> G3 -> G4 -> G4.5 -> G5R -> G6`)
  2. v4.3 Caching Track (`G1 -> G2 -> G3 -> G4 -> G4.5 -> G5R`, dedicated return-journey & 2x relay track)
  3. v4.3 Solo G6 (`Marshmallow Gate`, Option B sensors, Sated vs. Hungry observer split)
  4. v4.2 Full 5-Grade Track (`G1 -> G2 -> G3 -> G4 -> G5`, A/B control without G4.5 Return Journey)
  5. v4.1 Solo C2 (Legacy Full-World Burrow, scalar burrow sensor, A/B control)
  6. v4.0 Solo C2 (Legacy 85% Outside Burrow, scalar burrow sensor, A/B control)

Defaults to the parity-verified ES Module JS engine (`max_rel_diff = 2.7e-12`) for fast multi-decade
simulation, with `--engine python` available for pure-Python execution.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
import pathlib
import subprocess
import sys
from typing import Any, Dict, List

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import BlackBoxAgent, MVPFullOrganism, PortConfig
from worlds.manipulation_lab.python import ManipulationLabConfig, ManipulationLabWorld


PRESETS = [
    (
        "1. v4.3 Full 7-Grade Track (G1 -> G2 -> G3 -> G4 -> G4.5 -> G5R -> G6)",
        "4.3",
        [
            {"id": "g1", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g2", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g3", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g4", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g45", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g5r", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g6", "enabled": True, "delay_after_sec": 0.0},
        ],
    ),
    (
        "2. v4.3 Manipulation & Relay Track (G2 -> G3 -> G4 -> G4.5 Return -> G5R 2x Relay)",
        "4.3",
        [
            {"id": "g1", "enabled": False, "delay_after_sec": 0.0},
            {"id": "g2", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g3", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g4", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g45", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g5r", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g6", "enabled": False, "delay_after_sec": 0.0},
        ],
    ),
    (
        "3. v4.3 Solo G6 (Marshmallow Gate · Sated vs. Hungry)",
        "4.3",
        [
            {"id": "g1", "enabled": False, "delay_after_sec": 0.0},
            {"id": "g2", "enabled": False, "delay_after_sec": 0.0},
            {"id": "g3", "enabled": False, "delay_after_sec": 0.0},
            {"id": "g4", "enabled": False, "delay_after_sec": 0.0},
            {"id": "g45", "enabled": False, "delay_after_sec": 0.0},
            {"id": "g5r", "enabled": False, "delay_after_sec": 0.0},
            {"id": "g6", "enabled": True, "delay_after_sec": 0.0},
        ],
    ),
    (
        "4. v4.2 Full 5-Grade Track (G1 -> G2 -> G3 -> G4 -> G5 · No G4.5 Control)",
        "4.2",
        [
            {"id": "g1", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g2", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g3", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g4", "enabled": True, "delay_after_sec": 0.0},
            {"id": "g5", "enabled": True, "delay_after_sec": 0.0},
        ],
    ),
    (
        "5. v4.1 Solo C2 (Legacy Full-World Burrow · Scalar Burrow Control)",
        "4.1",
        [
            {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
            {"id": "c2", "enabled": True, "delay_after_sec": 0.0},
            {"id": "c3", "enabled": False, "delay_after_sec": 0.0},
        ],
    ),
    (
        "6. v4.0 Solo C2 (Legacy 85% Outside · Scalar Burrow Control)",
        "4.0",
        [
            {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
            {"id": "c2", "enabled": True, "delay_after_sec": 0.0},
            {"id": "c3", "enabled": False, "delay_after_sec": 0.0},
        ],
    ),
]


def run_js_preset(lab_version: str, schedule: List[Dict[str, Any]], seeds: List[int], days: float) -> List[Dict[str, Any]]:
    js_code = f"""
import {{ createPortConfig, BlackBoxAgent }} from './organism/js/interface.js';
import {{ MVPFullOrganism }} from './organism/js/mvp_full.js';
import {{ ManipulationLabWorld, createManipulationLabConfig }} from './worlds/manipulation_lab/js/world.js';

const seeds = {json.dumps(seeds)};
const schedule = {json.dumps(schedule)};
const labVersion = {json.dumps(lab_version)};
const ticks = Math.round({days} * 150 * 60);
const out = [];
for (const seed of seeds) {{
  const world = new ManipulationLabWorld(createManipulationLabConfig({{ seed, schedule, lab_version: labVersion }}));
  const org = new MVPFullOrganism(
    createPortConfig({{ num_actuators: 4, num_sensors: 7, num_proprio: 4, dt: 1.0 / 60.0, seed }}),
    '1.1',
  );
  const bb = new BlackBoxAgent(org);
  let c3SatDel = 0, c3SatTot = 0, c3HunDel = 0, c3HunTot = 0;
  for (let i = 0; i < ticks; i++) {{
    world.step(bb, false);
    if (world.last_event === 'chose_delayed' || world.last_event === 'chose_immediate') {{
      const satedBefore = org.inspect().b0a.e_fast >= 0.65;
      const isDel = world.last_event === 'chose_delayed';
      if (satedBefore) {{ c3SatTot++; if (isDel) c3SatDel++; }}
      else {{ c3HunTot++; if (isDel) c3HunDel++; }}
    }}
  }}
  const t = world.telemetry();
  const ins = org.inspect();
  out.push({{
    seed,
    lab_version: labVersion,
    current_class: t.curriculum.current_class,
    lesson_idx: t.curriculum.lesson_idx,
    graduated: t.curriculum.graduated,
    graduated_day: t.curriculum.graduated_day,
    class_completed_days: t.curriculum.class_completed_days,
    food_eaten: t.food_eaten,
    potato_grabs: t.potato_grabs,
    hold_completions: t.hold_completions,
    max_hold_sec: t.max_hold_sec,
    waypoint_carries: t.waypoint_carries,
    burrow_deliveries: t.burrow_deliveries,
    burrow_deliveries_inside: t.burrow_deliveries_inside,
    burrow_deliveries_outside: t.burrow_deliveries_outside,
    burrow_deliveries_no_snack: t.burrow_deliveries_no_snack,
    burrow_deliveries_2x2: t.burrow_deliveries_2x2,
    burrow_deliveries_1x1: t.burrow_deliveries_1x1,
    g45_leave_completions: t.g45_leave_completions,
    g45_out_food_completions: t.g45_out_food_completions,
    g45_bridge_relays: t.g45_bridge_relays,
    pure_relays_completed: t.pure_relays_completed,
    pure_relays_2x2: t.pure_relays_2x2,
    pure_relays_1x1: t.pure_relays_1x1,
    c3_delayed_choices: t.c3_delayed_choices,
    c3_immediate_choices: t.c3_immediate_choices,
    c3_sat_del: c3SatDel,
    c3_sat_tot: c3SatTot,
    c3_hun_del: c3HunDel,
    c3_hun_tot: c3HunTot,
    e_fast: ins.b0a.e_fast,
    e_slow: ins.b0a.e_slow,
    sleep_cycles: ins.b0b.sleep_cycles,
  }});
}}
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


def run_py_preset(lab_version: str, schedule: List[Dict[str, Any]], seeds: List[int], days: float) -> List[Dict[str, Any]]:
    ticks = round(days * 150.0 * 60.0)
    out = []
    for seed in seeds:
        world = ManipulationLabWorld(
            ManipulationLabConfig(seed=seed, schedule=tuple(schedule), lab_version=lab_version)
        )
        org = MVPFullOrganism(
            PortConfig(num_actuators=4, num_sensors=7, num_proprio=4, dt=1.0 / 60.0, seed=seed),
            version="1.1",
        )
        bb = BlackBoxAgent(org)
        c3_sat_del = c3_sat_tot = c3_hun_del = c3_hun_tot = 0
        for _ in range(ticks):
            world.step(bb, include_telemetry=False)
            if world.last_event in ("chose_delayed", "chose_immediate"):
                sated_before = org.inspect()["b0a"]["e_fast"] >= 0.65
                is_del = world.last_event == "chose_delayed"
                if sated_before:
                    c3_sat_tot += 1
                    if is_del:
                        c3_sat_del += 1
                else:
                    c3_hun_tot += 1
                    if is_del:
                        c3_hun_del += 1
        t = world.telemetry()
        ins = org.inspect()
        out.append(
            {
                "seed": seed,
                "lab_version": lab_version,
                "current_class": t["curriculum"]["current_class"],
                "lesson_idx": t["curriculum"]["lesson_idx"],
                "graduated": t["curriculum"]["graduated"],
                "graduated_day": t["curriculum"]["graduated_day"],
                "class_completed_days": t["curriculum"]["class_completed_days"],
                "food_eaten": t["food_eaten"],
                "potato_grabs": t["potato_grabs"],
                "hold_completions": t["hold_completions"],
                "max_hold_sec": t["max_hold_sec"],
                "waypoint_carries": t["waypoint_carries"],
                "burrow_deliveries": t["burrow_deliveries"],
                "burrow_deliveries_inside": t["burrow_deliveries_inside"],
                "burrow_deliveries_outside": t["burrow_deliveries_outside"],
                "burrow_deliveries_no_snack": t["burrow_deliveries_no_snack"],
                "burrow_deliveries_2x2": t["burrow_deliveries_2x2"],
                "burrow_deliveries_1x1": t["burrow_deliveries_1x1"],
                "g45_leave_completions": t["g45_leave_completions"],
                "g45_out_food_completions": t["g45_out_food_completions"],
                "g45_bridge_relays": t["g45_bridge_relays"],
                "pure_relays_completed": t["pure_relays_completed"],
                "pure_relays_2x2": t["pure_relays_2x2"],
                "pure_relays_1x1": t["pure_relays_1x1"],
                "c3_delayed_choices": t["c3_delayed_choices"],
                "c3_immediate_choices": t["c3_immediate_choices"],
                "c3_sat_del": c3_sat_del,
                "c3_sat_tot": c3_sat_tot,
                "c3_hun_del": c3_hun_del,
                "c3_hun_tot": c3_hun_tot,
                "e_fast": ins["b0a"]["e_fast"],
                "e_slow": ins["b0a"]["e_slow"],
                "sleep_cycles": ins["b0b"]["sleep_cycles"],
            }
        )
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Demo 04.3 vs 04.2/04.1/04.0 Manipulation & Relay Benchmark")
    parser.add_argument("--days", type=float, default=75.0, help="Simulated days per seed (1 day = 150s)")
    parser.add_argument("--engine", choices=("js", "python"), default="js")
    parser.add_argument("--seeds", type=int, nargs="+", default=[101, 202, 303, 404, 505, 606])
    parser.add_argument(
        "--presets",
        type=int,
        nargs="+",
        default=list(range(1, len(PRESETS) + 1)),
        help="1-indexed preset numbers to run (default: all)",
    )
    args = parser.parse_args()

    selected = [PRESETS[i - 1] for i in args.presets if 1 <= i <= len(PRESETS)]
    runner = run_js_preset if args.engine == "js" else run_py_preset
    print(
        f"=== Demo 04.3 vs 04.2/04.1/04.0 · Return Journey & Multi-Axis Relay Benchmark "
        f"({args.days:.1f} sim days, {len(args.seeds)} seeds, {len(selected)} presets, "
        f"engine={args.engine}, unmodified MVP-Full v1.1) ===",
        flush=True,
    )
    workers = max(1, min(len(selected), os.cpu_count() or 2))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futs = [(p, pool.submit(runner, p[1], p[2], args.seeds, args.days)) for p in selected]
        preset_results = [(p, f.result()) for p, f in futs]

    for (label, ver, _), rows in preset_results:
        print(f"\n{label}:", flush=True)
        for r in rows:
            done = r["class_completed_days"]
            c3_tot = r["c3_delayed_choices"] + r["c3_immediate_choices"]
            c3_pct = (100.0 * r["c3_delayed_choices"] / c3_tot) if c3_tot > 0 else 0.0
            if ver == "4.3":
                done_str = (
                    f"G1={str(done['g1']):4s} G2={str(done['g2']):4s} G3={str(done['g3']):4s} "
                    f"G4={str(done['g4']):4s} G45={str(done['g45']):4s} G5R={str(done['g5r']):4s} G6={str(done['g6']):4s}"
                )
                print(
                    f"  seed {r['seed']}: {r['current_class'].upper():3s}L{r['lesson_idx']} ({done_str}) | "
                    f"2x2={r['burrow_deliveries_2x2']:3d} | "
                    f"G45(ex={r['g45_leave_completions']:2d} of={r['g45_out_food_completions']:2d} br={r['g45_bridge_relays']:2d}) | "
                    f"Pure2x={r['pure_relays_completed']:2d}(2x2={r['pure_relays_2x2']:2d},1x1={r['pure_relays_1x1']:2d}) | "
                    f"G6={r['c3_delayed_choices']:3d}/{c3_tot:<3d} ({c3_pct:4.1f}%) | E_s={r['e_slow']:.2f}",
                    flush=True,
                )
            elif ver == "4.2":
                done_str = (
                    f"G1={str(done['g1']):4s} G2={str(done['g2']):4s} G3={str(done['g3']):4s} "
                    f"G4={str(done['g4']):4s} G5={str(done['g5']):4s}"
                )
                print(
                    f"  seed {r['seed']}: {r['current_class'].upper()}L{r['lesson_idx']} ({done_str}) | "
                    f"hold={r['hold_completions']:2d} (max={r['max_hold_sec']:4.1f}s) way={r['waypoint_carries']:2d} | "
                    f"drop={r['burrow_deliveries']:3d} (out={r['burrow_deliveries_outside']:2d} 2x2={r['burrow_deliveries_2x2']:2d} 1x1={r['burrow_deliveries_1x1']:2d}) | "
                    f"G5={r['c3_delayed_choices']:3d}/{c3_tot:<3d} ({c3_pct:4.1f}%) | E_s={r['e_slow']:.2f}",
                    flush=True,
                )
            else:
                done_str = f"C1={str(done['c1']):4s} C2={str(done['c2']):4s} C3={str(done['c3']):4s}"
                print(
                    f"  seed {r['seed']}: {r['current_class'].upper()}L{r['lesson_idx']} ({done_str}) | "
                    f"burrow={r['burrow_deliveries']:3d} (in={r['burrow_deliveries_inside']:2d} out={r['burrow_deliveries_outside']:2d} 0sn={r['burrow_deliveries_no_snack']:2d}) | "
                    f"E_s={r['e_slow']:.2f}",
                    flush=True,
                )
        n = len(rows)
        mean_del = sum(r["burrow_deliveries"] for r in rows) / n
        mean_out = sum(r["burrow_deliveries_outside"] for r in rows) / n
        mean_ns = sum(r["burrow_deliveries_no_snack"] for r in rows) / n
        mean_2x2 = sum(r["burrow_deliveries_2x2"] for r in rows) / n
        mean_1x1 = sum(r["burrow_deliveries_1x1"] for r in rows) / n
        tot_c3_del = sum(r["c3_delayed_choices"] for r in rows)
        tot_c3_all = sum(r["c3_delayed_choices"] + r["c3_immediate_choices"] for r in rows)
        tot_sat_del = sum(r["c3_sat_del"] for r in rows)
        tot_sat_all = sum(r["c3_sat_tot"] for r in rows)
        tot_hun_del = sum(r["c3_hun_del"] for r in rows)
        tot_hun_all = sum(r["c3_hun_tot"] for r in rows)
        c3_rate_str = f"{100.0 * tot_c3_del / tot_c3_all:.1f}%" if tot_c3_all > 0 else "n/a"
        sat_rate_str = f"{100.0 * tot_sat_del / tot_sat_all:.1f}%" if tot_sat_all > 0 else "n/a"
        hun_rate_str = f"{100.0 * tot_hun_del / tot_hun_all:.1f}%" if tot_hun_all > 0 else "n/a"
        if ver == "4.3":
            g_counts = {
                g: sum(1 for r in rows if r["class_completed_days"][g] is not None)
                for g in ("g1", "g2", "g3", "g4", "g45", "g5r", "g6")
            }
            tot_br = sum(r["g45_bridge_relays"] for r in rows)
            seeds_br = sum(1 for r in rows if r["g45_bridge_relays"] > 0)
            tot_pr = sum(r["pure_relays_completed"] for r in rows)
            tot_pr_2x2 = sum(r["pure_relays_2x2"] for r in rows)
            seeds_pr = sum(1 for r in rows if r["pure_relays_completed"] > 0)
            print(
                f"  -> SUMMARY: G1={g_counts['g1']}/{n} G2={g_counts['g2']}/{n} G3={g_counts['g3']}/{n} "
                f"G4={g_counts['g4']}/{n} G4.5={g_counts['g45']}/{n} G5R={g_counts['g5r']}/{n} G6={g_counts['g6']}/{n} | "
                f"mean 2x2={mean_2x2:.1f} | G4.5C bridge={tot_br} ({seeds_br}/{n} seeds) | "
                f"G5R pure 2x={tot_pr} (2x2={tot_pr_2x2}, {seeds_pr}/{n} seeds) | "
                f"G6={c3_rate_str} (sat={sat_rate_str}, hun={hun_rate_str})",
                flush=True,
            )
        elif ver == "4.2":
            g_counts = {
                g: sum(1 for r in rows if r["class_completed_days"][g] is not None)
                for g in ("g1", "g2", "g3", "g4", "g5")
            }
            mean_max_h = sum(r["max_hold_sec"] for r in rows) / n
            mean_way = sum(r["waypoint_carries"] for r in rows) / n
            print(
                f"  -> SUMMARY: G1={g_counts['g1']}/{n} G2={g_counts['g2']}/{n} G3={g_counts['g3']}/{n} "
                f"G4={g_counts['g4']}/{n} G5={g_counts['g5']}/{n} | "
                f"mean max_hold={mean_max_h:.1f}s way={mean_way:.1f} | "
                f"mean drop={mean_del:.1f} (out/0sn={mean_out:.1f}, 2x2={mean_2x2:.1f}, 1x1={mean_1x1:.1f}) | "
                f"G5={c3_rate_str} (sat={sat_rate_str}, hun={hun_rate_str})",
                flush=True,
            )
        else:
            c2_done = sum(1 for r in rows if r["class_completed_days"]["c2"] is not None)
            print(
                f"  -> SUMMARY: C2={c2_done}/{n} | "
                f"mean burrow={mean_del:.1f} (out={mean_out:.1f}, 0sn={mean_ns:.1f})",
                flush=True,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
