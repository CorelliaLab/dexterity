"""Multi-seed Modular Curriculum Benchmark for Demo 04.1 (Manipulation & Delayed-Gratification Lab).

Evaluates the unmodified `MVP-Full v1.1` organism across five modular configurations,
including a head-to-head A/B comparison of `v4.1` (full-world burrow backward chaining)
versus `v4.0` (original 85% outside burrow):
  1. v4.1 Default Ascending (`C1 -> C2 -> C3`, 0s delay)
  2. v4.1 Solo Class 2 (100% Full-World -> Inside Rim -> Outside Large -> 1x1)
  3. v4.0 Solo Class 2 (Original 85% Outside -> 1x1, A/B control)
  4. v4.1 Solo Class 3 (Marshmallow Gate · Sated vs. Hungry observer split)
  5. v4.1 Rest-Delayed Ascending (`C1 -> 1.0d Rest -> C2 -> 1.0d Rest -> C3`)

Defaults to the parity-verified ES Module JS engine (`max_rel_diff = 2.3e-13`) for fast multi-decade
simulation, with `--engine python` available for pure-Python execution.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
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
        "1. v4.1 Default Ascending (C1 -> C2 -> C3, 0s delay)",
        "4.1",
        [
            {"id": "c1", "enabled": True, "delay_after_sec": 0.0},
            {"id": "c2", "enabled": True, "delay_after_sec": 0.0},
            {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
        ],
    ),
    (
        "2. v4.1 Solo Class 2 (100% Full-World -> Inside Rim -> Outside -> 1x1)",
        "4.1",
        [
            {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
            {"id": "c2", "enabled": True, "delay_after_sec": 0.0},
            {"id": "c3", "enabled": False, "delay_after_sec": 0.0},
        ],
    ),
    (
        "3. v4.0 Solo Class 2 (Legacy 85% Outside -> 1x1 A/B Control)",
        "4.0",
        [
            {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
            {"id": "c2", "enabled": True, "delay_after_sec": 0.0},
            {"id": "c3", "enabled": False, "delay_after_sec": 0.0},
        ],
    ),
    (
        "4. v4.1 Solo Class 3 (Marshmallow Gate · Sated vs. Hungry)",
        "4.1",
        [
            {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
            {"id": "c2", "enabled": False, "delay_after_sec": 0.0},
            {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
        ],
    ),
    (
        "5. v4.1 Rest-Delayed Ascending (C1 -> 1.0d -> C2 -> 1.0d -> C3)",
        "4.1",
        [
            {"id": "c1", "enabled": True, "delay_after_sec": 150.0},
            {"id": "c2", "enabled": True, "delay_after_sec": 150.0},
            {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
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
  let t = null;
  let c3SatDel = 0, c3SatTot = 0, c3HunDel = 0, c3HunTot = 0;
  let minAreaPct = 100.0;
  for (let i = 0; i < ticks; i++) {{
    t = world.step(bb);
    if (t.curriculum.current_class === 'c2' && t.zone.active && t.zone.area_pct < minAreaPct) {{
      minAreaPct = t.zone.area_pct;
    }}
    if (t.last_event === 'chose_delayed' || t.last_event === 'chose_immediate') {{
      const satedBefore = org.inspect().b0a.e_fast >= 0.65;
      const isDel = t.last_event === 'chose_delayed';
      if (satedBefore) {{ c3SatTot++; if (isDel) c3SatDel++; }}
      else {{ c3HunTot++; if (isDel) c3HunDel++; }}
    }}
  }}
  const ins = org.inspect();
  const c2Step = t.curriculum.c2_step;
  const lessonAreaPct = c2Step ? (100.0 * c2Step.w * c2Step.h) / (600.0 * 420.0) : 0.0;
  out.push({{
    seed,
    lab_version: labVersion,
    current_class: t.curriculum.current_class,
    lesson_idx: t.curriculum.lesson_idx,
    lesson_area_pct: lessonAreaPct,
    min_area_pct: minAreaPct,
    graduated: t.curriculum.graduated,
    graduated_day: t.curriculum.graduated_day,
    class_completed_days: t.curriculum.class_completed_days,
    food_eaten: t.food_eaten,
    potato_grabs: t.potato_grabs,
    hold_milestones_paid: t.hold_milestones_paid,
    burrow_deliveries: t.burrow_deliveries,
    burrow_deliveries_inside: t.burrow_deliveries_inside,
    burrow_deliveries_outside: t.burrow_deliveries_outside,
    burrow_deliveries_no_snack: t.burrow_deliveries_no_snack,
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
        t = None
        c3_sat_del = c3_sat_tot = c3_hun_del = c3_hun_tot = 0
        min_area_pct = 100.0
        for _ in range(ticks):
            t = world.step(bb)
            if t["curriculum"]["current_class"] == "c2" and t["zone"]["active"] and t["zone"]["area_pct"] < min_area_pct:
                min_area_pct = t["zone"]["area_pct"]
            if t["last_event"] in ("chose_delayed", "chose_immediate"):
                sated_before = org.inspect()["b0a"]["e_fast"] >= 0.65
                is_del = t["last_event"] == "chose_delayed"
                if sated_before:
                    c3_sat_tot += 1
                    if is_del:
                        c3_sat_del += 1
                else:
                    c3_hun_tot += 1
                    if is_del:
                        c3_hun_del += 1
        ins = org.inspect()
        c2_step = t["curriculum"]["c2_step"]
        lesson_area_pct = (100.0 * c2_step["w"] * c2_step["h"]) / (600.0 * 420.0) if c2_step else 0.0
        out.append(
            {
                "seed": seed,
                "lab_version": lab_version,
                "current_class": t["curriculum"]["current_class"],
                "lesson_idx": t["curriculum"]["lesson_idx"],
                "lesson_area_pct": lesson_area_pct,
                "min_area_pct": min_area_pct,
                "graduated": t["curriculum"]["graduated"],
                "graduated_day": t["curriculum"]["graduated_day"],
                "class_completed_days": t["curriculum"]["class_completed_days"],
                "food_eaten": t["food_eaten"],
                "potato_grabs": t["potato_grabs"],
                "hold_milestones_paid": t["hold_milestones_paid"],
                "burrow_deliveries": t["burrow_deliveries"],
                "burrow_deliveries_inside": t["burrow_deliveries_inside"],
                "burrow_deliveries_outside": t["burrow_deliveries_outside"],
                "burrow_deliveries_no_snack": t["burrow_deliveries_no_snack"],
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
    parser = argparse.ArgumentParser(description="Demo 04.1 vs 04.0 Modular Manipulation & Patience Benchmark")
    parser.add_argument("--days", type=float, default=45.0, help="Simulated days per seed (1 day = 150s)")
    parser.add_argument("--engine", choices=("js", "python"), default="js")
    parser.add_argument("--seeds", type=int, nargs="+", default=[101, 202, 303, 404, 505, 606])
    args = parser.parse_args()

    runner = run_js_preset if args.engine == "js" else run_py_preset
    print(
        f"=== Demo 04.1 vs 04.0 · Manipulation & Delayed-Gratification Lab Benchmark "
        f"({args.days:.1f} sim days, {len(args.seeds)} seeds, engine={args.engine}, unmodified MVP-Full v1.1) ===",
        flush=True,
    )
    with ThreadPoolExecutor(max_workers=len(PRESETS)) as pool:
        futs = [pool.submit(runner, ver, sched, args.seeds, args.days) for _, ver, sched in PRESETS]
        preset_results = [f.result() for f in futs]

    for (label, _, _), rows in zip(PRESETS, preset_results):
        print(f"\n{label}:", flush=True)
        for r in rows:
            done = r["class_completed_days"]
            c3_tot = r["c3_delayed_choices"] + r["c3_immediate_choices"]
            c3_pct = (100.0 * r["c3_delayed_choices"] / c3_tot) if c3_tot > 0 else 0.0
            area_tag = f"@{r['lesson_area_pct']:4.1f}%" if r["current_class"] == "c2" else ""
            print(
                f"  seed {r['seed']}: {r['current_class'].upper()}L{r['lesson_idx']}{area_tag:7s} "
                f"(C1={str(done['c1']):4s}, C2={str(done['c2']):4s}, C3={str(done['c3']):4s}) | "
                f"burrow={r['burrow_deliveries']:3d} (in={r['burrow_deliveries_inside']:2d} out={r['burrow_deliveries_outside']:2d} 0sn={r['burrow_deliveries_no_snack']:2d}) | "
                f"C3={r['c3_delayed_choices']:3d}/{c3_tot:<3d} ({c3_pct:4.1f}%) | "
                f"E_f={r['e_fast']:.2f} E_s={r['e_slow']:.2f}",
                flush=True,
            )
        n = len(rows)
        c1_done = sum(1 for r in rows if r["class_completed_days"]["c1"] is not None)
        c2_done = sum(1 for r in rows if r["class_completed_days"]["c2"] is not None)
        c3_done = sum(1 for r in rows if r["class_completed_days"]["c3"] is not None)
        mean_del = sum(r["burrow_deliveries"] for r in rows) / n
        mean_in = sum(r["burrow_deliveries_inside"] for r in rows) / n
        mean_out = sum(r["burrow_deliveries_outside"] for r in rows) / n
        mean_ns = sum(r["burrow_deliveries_no_snack"] for r in rows) / n
        c2_rows = [r for r in rows if r["current_class"] == "c2"]
        mean_area = (sum(r["lesson_area_pct"] for r in c2_rows) / len(c2_rows)) if c2_rows else 0.0
        tot_c3_del = sum(r["c3_delayed_choices"] for r in rows)
        tot_c3_all = sum(r["c3_delayed_choices"] + r["c3_immediate_choices"] for r in rows)
        tot_sat_del = sum(r["c3_sat_del"] for r in rows)
        tot_sat_all = sum(r["c3_sat_tot"] for r in rows)
        tot_hun_del = sum(r["c3_hun_del"] for r in rows)
        tot_hun_all = sum(r["c3_hun_tot"] for r in rows)
        c3_rate_str = f"{100.0 * tot_c3_del / tot_c3_all:.1f}%" if tot_c3_all > 0 else "n/a"
        sat_rate_str = f"{100.0 * tot_sat_del / tot_sat_all:.1f}%" if tot_sat_all > 0 else "n/a"
        hun_rate_str = f"{100.0 * tot_hun_del / tot_hun_all:.1f}%" if tot_hun_all > 0 else "n/a"
        print(
            f"  -> SUMMARY: C1={c1_done}/{n} C2={c2_done}/{n} C3={c3_done}/{n} | "
            f"mean burrow={mean_del:.1f} (in={mean_in:.1f}, out={mean_out:.1f}, 0sn={mean_ns:.1f}) | "
            f"end C2 area={mean_area:.1f}% | C3={c3_rate_str} (sat={sat_rate_str}, hun={hun_rate_str})",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
