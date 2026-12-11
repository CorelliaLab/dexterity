"""Multi-seed Modular Curriculum Benchmark for Demo 04 (Manipulation & Delayed-Gratification Lab).

Evaluates the unmodified `MVP-Full v1.1` organism across four modular sequencer configurations:
  1. Default Sequence (`C1 -> C2 -> C3`, 0s delay): Ascending Eat/Grab -> Shrinking Burrow -> Marshmallow
  2. Solo Class 2 (`C2` only): Isolates Cooling Hot-Potato hold milestones + Shrinking Burrow (85% -> 1x1)
  3. Solo Class 3 (`C3` only): Isolates Marshmallow Gate delayed choice + observer-only Sated vs. Hungry split
  4. Rest-Delayed Sequence (`C1 -> 1.0d Rest -> C2 -> 1.0d Rest -> C3`): Tests configurable post-class rest periods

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
        "1. Default Ascending (C1 -> C2 -> C3, 0s delay)",
        [
            {"id": "c1", "enabled": True, "delay_after_sec": 0.0},
            {"id": "c2", "enabled": True, "delay_after_sec": 0.0},
            {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
        ],
    ),
    (
        "2. Solo Class 2 (Cooling Potato & Shrinking Burrow)",
        [
            {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
            {"id": "c2", "enabled": True, "delay_after_sec": 0.0},
            {"id": "c3", "enabled": False, "delay_after_sec": 0.0},
        ],
    ),
    (
        "3. Solo Class 3 (Marshmallow Gate · Sated vs. Hungry)",
        [
            {"id": "c1", "enabled": False, "delay_after_sec": 0.0},
            {"id": "c2", "enabled": False, "delay_after_sec": 0.0},
            {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
        ],
    ),
    (
        "4. Rest-Delayed Ascending (C1 -> 1.0d -> C2 -> 1.0d -> C3)",
        [
            {"id": "c1", "enabled": True, "delay_after_sec": 150.0},
            {"id": "c2", "enabled": True, "delay_after_sec": 150.0},
            {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
        ],
    ),
]


def run_js_preset(schedule: List[Dict[str, Any]], seeds: List[int], days: float) -> List[Dict[str, Any]]:
    js_code = f"""
import {{ createPortConfig, BlackBoxAgent }} from './organism/js/interface.js';
import {{ MVPFullOrganism }} from './organism/js/mvp_full.js';
import {{ ManipulationLabWorld, createManipulationLabConfig }} from './worlds/manipulation_lab/js/world.js';

const seeds = {json.dumps(seeds)};
const schedule = {json.dumps(schedule)};
const ticks = Math.round({days} * 150 * 60);
const out = [];
for (const seed of seeds) {{
  const world = new ManipulationLabWorld(createManipulationLabConfig({{ seed, schedule }}));
  const org = new MVPFullOrganism(
    createPortConfig({{ num_actuators: 4, num_sensors: 7, num_proprio: 4, dt: 1.0 / 60.0, seed }}),
    '1.1',
  );
  const bb = new BlackBoxAgent(org);
  let t = null;
  let c3SatDel = 0, c3SatTot = 0, c3HunDel = 0, c3HunTot = 0;
  let maxC2L = -1, maxC3L = -1;
  for (let i = 0; i < ticks; i++) {{
    t = world.step(bb);
    if (t.curriculum.current_class === 'c2' && t.curriculum.lesson_idx > maxC2L) maxC2L = t.curriculum.lesson_idx;
    if (t.curriculum.current_class === 'c3' && t.curriculum.lesson_idx > maxC3L) maxC3L = t.curriculum.lesson_idx;
    if (t.last_event === 'chose_delayed' || t.last_event === 'chose_immediate') {{
      const satedBefore = org.inspect().b0a.e_fast >= 0.65;
      const isDel = t.last_event === 'chose_delayed';
      if (satedBefore) {{ c3SatTot++; if (isDel) c3SatDel++; }}
      else {{ c3HunTot++; if (isDel) c3HunDel++; }}
    }}
  }}
  const ins = org.inspect();
  out.push({{
    seed,
    current_class: t.curriculum.current_class,
    lesson_idx: t.curriculum.lesson_idx,
    max_c2_l: maxC2L,
    max_c3_l: maxC3L,
    graduated: t.curriculum.graduated,
    graduated_day: t.curriculum.graduated_day,
    class_completed_days: t.curriculum.class_completed_days,
    food_eaten: t.food_eaten,
    potato_grabs: t.potato_grabs,
    hold_milestones_paid: t.hold_milestones_paid,
    burrow_deliveries: t.burrow_deliveries,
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


def run_py_preset(schedule: List[Dict[str, Any]], seeds: List[int], days: float) -> List[Dict[str, Any]]:
    ticks = round(days * 150.0 * 60.0)
    out = []
    for seed in seeds:
        world = ManipulationLabWorld(ManipulationLabConfig(seed=seed, schedule=tuple(schedule)))
        org = MVPFullOrganism(
            PortConfig(num_actuators=4, num_sensors=7, num_proprio=4, dt=1.0 / 60.0, seed=seed),
            version="1.1",
        )
        bb = BlackBoxAgent(org)
        t = None
        c3_sat_del = c3_sat_tot = c3_hun_del = c3_hun_tot = 0
        max_c2_l = max_c3_l = -1
        for _ in range(ticks):
            t = world.step(bb)
            if t["curriculum"]["current_class"] == "c2" and t["curriculum"]["lesson_idx"] > max_c2_l:
                max_c2_l = t["curriculum"]["lesson_idx"]
            if t["curriculum"]["current_class"] == "c3" and t["curriculum"]["lesson_idx"] > max_c3_l:
                max_c3_l = t["curriculum"]["lesson_idx"]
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
        out.append(
            {
                "seed": seed,
                "current_class": t["curriculum"]["current_class"],
                "lesson_idx": t["curriculum"]["lesson_idx"],
                "max_c2_l": max_c2_l,
                "max_c3_l": max_c3_l,
                "graduated": t["curriculum"]["graduated"],
                "graduated_day": t["curriculum"]["graduated_day"],
                "class_completed_days": t["curriculum"]["class_completed_days"],
                "food_eaten": t["food_eaten"],
                "potato_grabs": t["potato_grabs"],
                "hold_milestones_paid": t["hold_milestones_paid"],
                "burrow_deliveries": t["burrow_deliveries"],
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
    parser = argparse.ArgumentParser(description="Demo 04 Modular Manipulation & Delayed-Gratification Benchmark")
    parser.add_argument("--days", type=float, default=45.0, help="Simulated days per seed (1 day = 150s)")
    parser.add_argument("--engine", choices=("js", "python"), default="js")
    parser.add_argument("--seeds", type=int, nargs="+", default=[101, 202, 303, 404, 505, 606])
    args = parser.parse_args()

    runner = run_js_preset if args.engine == "js" else run_py_preset
    print(
        f"=== Demo 04 · Manipulation & Delayed-Gratification Lab Benchmark "
        f"({args.days:.1f} sim days, {len(args.seeds)} seeds, engine={args.engine}, unmodified MVP-Full v1.1) ===",
        flush=True,
    )
    with ThreadPoolExecutor(max_workers=len(PRESETS)) as pool:
        futs = [pool.submit(runner, sched, args.seeds, args.days) for _, sched in PRESETS]
        preset_results = [f.result() for f in futs]

    for (label, _), rows in zip(PRESETS, preset_results):
        print(f"\n{label}:", flush=True)
        for r in rows:
            done = r["class_completed_days"]
            c3_tot = r["c3_delayed_choices"] + r["c3_immediate_choices"]
            c3_pct = (100.0 * r["c3_delayed_choices"] / c3_tot) if c3_tot > 0 else 0.0
            sat_str = f"{r['c3_sat_del']}/{r['c3_sat_tot']}" if r["c3_sat_tot"] > 0 else "-"
            hun_str = f"{r['c3_hun_del']}/{r['c3_hun_tot']}" if r["c3_hun_tot"] > 0 else "-"
            print(
                f"  seed {r['seed']}: {r['current_class'].upper()}L{r['lesson_idx']} "
                f"(C1={done['c1']}, C2={done['c2']}, C3={done['c3']}) | "
                f"eat={r['food_eaten']:3d} grab={r['potato_grabs']:3d} holdM={r['hold_milestones_paid']:2d} "
                f"burrow={r['burrow_deliveries']:2d}(0sn={r['burrow_deliveries_no_snack']:2d}) | "
                f"C3={r['c3_delayed_choices']:3d}/{c3_tot:<3d} ({c3_pct:4.1f}% · sat={sat_str} hun={hun_str}) | "
                f"E_f={r['e_fast']:.2f} E_s={r['e_slow']:.2f}",
                flush=True,
            )
        n = len(rows)
        c1_done = sum(1 for r in rows if r["class_completed_days"]["c1"] is not None)
        c2_done = sum(1 for r in rows if r["class_completed_days"]["c2"] is not None)
        c3_done = sum(1 for r in rows if r["class_completed_days"]["c3"] is not None)
        mean_del = sum(r["burrow_deliveries"] for r in rows) / n
        mean_ns = sum(r["burrow_deliveries_no_snack"] for r in rows) / n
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
            f"  -> SUMMARY: C1_grad={c1_done}/{n} C2_grad={c2_done}/{n} C3_grad={c3_done}/{n} | "
            f"mean burrow_del={mean_del:.1f} (noSnack={mean_ns:.1f}) | "
            f"C3 delayed={c3_rate_str} (sated={sat_rate_str}, hungry={hun_rate_str})",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
