"""Multi-seed Paper 13 §5.1 4-Arm Ablation Benchmark for Demo 03 (Coached Caching & Seasons).

Compares all four falsifiable ablation arms from Paper 13 (`Coaching_Curricula_for_Autopoietic_Constructs.md`):
  - Arm A (Wild Baseline):        MVP-Full v1.1 straight into Phase 4 Summer/Winter (0 coaching)
  - Arm B (Frozen v1.0 Coached):  MVP-Full v1.0 + Knee-Stopped 3-Class Curriculum (tests v1.0 ceiling)
  - Arm C (Asymptote Coached):    MVP-Full v1.1 + Full-Asymptote 3-Class Curriculum (y_max = 1.0)
  - Arm D (Knee-Stopped Coached): MVP-Full v1.1 + Knee-Stopped 3-Class Curriculum (x_stop = 0.48, y = 0.719)

Defaults to the parity-verified ES Module JS engine (`max_abs_diff = 6e-11`) for fast multi-decade
simulation, with `--engine python` available for pure-Python execution.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
from typing import Any, Dict, List

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import BlackBoxAgent, MVPFullOrganism, PortConfig
from worlds.coached_caching.python import CoachedCachingConfig, CoachedCachingWorld


ARMS = [
    ("Arm D · v1.1 + Coached Knee-Stop (Paper 13)", "1.1", "coached_knee"),
    ("Arm C · v1.1 + Coached Full Asymptote (Control)", "1.1", "coached_asymptote"),
    ("Arm A · v1.1 + Wild Seasons Only (Baseline)", "1.1", "wild_baseline"),
    ("Arm B · v1.0 Frozen + Coached Knee-Stop (Ceiling)", "1.0", "coached_knee"),
]


def run_js_arm(version: str, mode: str, seeds: List[int], days: float) -> List[Dict[str, Any]]:
    js_code = f"""
import {{ createPortConfig, BlackBoxAgent }} from './organism/js/interface.js';
import {{ MVPFullOrganism }} from './organism/js/mvp_full.js';
import {{ CoachedCachingWorld, createCoachedCachingConfig }} from './worlds/coached_caching/js/world.js';

const seeds = {json.dumps(seeds)};
const ticks = Math.round({days} * 150 * 60);
const out = [];
for (const seed of seeds) {{
  const world = new CoachedCachingWorld(createCoachedCachingConfig({{ mode: {json.dumps(mode)}, seed }}));
  const org = new MVPFullOrganism(
    createPortConfig({{ num_actuators: 4, num_sensors: 7, num_proprio: 4, dt: 1.0 / 60.0, seed }}),
    {json.dumps(version)},
  );
  const bb = new BlackBoxAgent(org);
  let t = null;
  for (let i = 0; i < ticks; i++) t = world.step(bb);
  const ins = org.inspect();
  out.push({{
    seed,
    phase_idx: t.coaching.phase_idx,
    lesson_idx: t.coaching.lesson_idx,
    class_completed_days: t.coaching.class_completed_days,
    graduated: t.coaching.graduated,
    graduated_day: t.coaching.graduated_day,
    captures: t.captures,
    mature_captures: t.mature_captures,
    cache_deposits: t.cache_deposits,
    post_fade_deposits: t.post_fade_deposits,
    matured_count: t.matured_count,
    scavenged_count: t.scavenged_count,
    bridge_treats_given: t.bridge_treats_given,
    summer_cached: t.season.summer_cached,
    winter_eaten: t.season.winter_eaten,
    winter_mature_eaten: t.season.winter_mature_eaten,
    winter_mature_share: t.season.winter_mature_share,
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


def run_py_arm(version: str, mode: str, seeds: List[int], days: float) -> List[Dict[str, Any]]:
    ticks = round(days * 150.0 * 60.0)
    out = []
    for seed in seeds:
        world = CoachedCachingWorld(CoachedCachingConfig(mode=mode, seed=seed))
        org = MVPFullOrganism(
            PortConfig(num_actuators=4, num_sensors=7, num_proprio=4, dt=1.0 / 60.0, seed=seed),
            version=version,
        )
        bb = BlackBoxAgent(org)
        t = None
        for _ in range(ticks):
            t = world.step(bb)
        ins = org.inspect()
        out.append(
            {
                "seed": seed,
                "phase_idx": t["coaching"]["phase_idx"],
                "lesson_idx": t["coaching"]["lesson_idx"],
                "class_completed_days": t["coaching"]["class_completed_days"],
                "graduated": t["coaching"]["graduated"],
                "graduated_day": t["coaching"]["graduated_day"],
                "captures": t["captures"],
                "mature_captures": t["mature_captures"],
                "cache_deposits": t["cache_deposits"],
                "post_fade_deposits": t["post_fade_deposits"],
                "matured_count": t["matured_count"],
                "scavenged_count": t["scavenged_count"],
                "bridge_treats_given": t["bridge_treats_given"],
                "summer_cached": t["season"]["summer_cached"],
                "winter_eaten": t["season"]["winter_eaten"],
                "winter_mature_eaten": t["season"]["winter_mature_eaten"],
                "winter_mature_share": t["season"]["winter_mature_share"],
                "e_fast": ins["b0a"]["e_fast"],
                "e_slow": ins["b0a"]["e_slow"],
                "sleep_cycles": ins["b0b"]["sleep_cycles"],
            }
        )
    return out


from concurrent.futures import ThreadPoolExecutor


def main() -> int:
    parser = argparse.ArgumentParser(description="Paper 13 §5.1 4-Arm Coached Caching Benchmark")
    parser.add_argument("--days", type=float, default=60.0, help="Simulated days per seed (1 day = 150s)")
    parser.add_argument("--engine", choices=("js", "python"), default="js")
    parser.add_argument("--seeds", type=int, nargs="+", default=[101, 202, 303, 404, 505, 606])
    args = parser.parse_args()

    runner = run_js_arm if args.engine == "js" else run_py_arm
    print(
        f"=== Demo 03 · Paper 13 §5.1 4-Arm Benchmark "
        f"({args.days:.1f} sim days, {len(args.seeds)} seeds, engine={args.engine}) ===",
        flush=True,
    )
    with ThreadPoolExecutor(max_workers=len(ARMS)) as pool:
        futs = [pool.submit(runner, ver, mode, args.seeds, args.days) for _, ver, mode in ARMS]
        arm_results = [f.result() for f in futs]

    for (label, _, _), rows in zip(ARMS, arm_results):
        print(f"\n{label}:", flush=True)
        for r in rows:
            c1 = r["class_completed_days"].get("1")
            if c1 is None:
                c1 = r["class_completed_days"].get(1)
            c2 = r["class_completed_days"].get("2")
            if c2 is None:
                c2 = r["class_completed_days"].get(2)
            c3 = r["class_completed_days"].get("3")
            if c3 is None:
                c3 = r["class_completed_days"].get(3)
            print(
                f"  seed {r['seed']}: P{r['phase_idx']}L{r['lesson_idx']} "
                f"(C1={c1}, C2={c2}, C3={c3}) | "
                f"dep={r['cache_deposits']:3d} postFade={r['post_fade_deposits']:3d} "
                f"mat={r['matured_count']:2d} ate2x={r['mature_captures']:2d} cap={r['captures']:3d} | "
                f"sumC={r['summer_cached']:2d} win2x={r['winter_mature_eaten']}/{r['winter_eaten']} | "
                f"E_f={r['e_fast']:.2f} E_s={r['e_slow']:.2f}",
                flush=True,
            )
        n = len(rows)
        c1_done = sum(
            1
            for r in rows
            if (r["class_completed_days"].get("1") is not None or r["class_completed_days"].get(1) is not None)
        )
        c2_done = sum(
            1
            for r in rows
            if (r["class_completed_days"].get("2") is not None or r["class_completed_days"].get(2) is not None)
        )
        grad_n = sum(1 for r in rows if r["graduated"])
        mean_dep = sum(r["cache_deposits"] for r in rows) / n
        mean_pf = sum(r["post_fade_deposits"] for r in rows) / n
        mean_mat = sum(r["matured_count"] for r in rows) / n
        mean_2x = sum(r["mature_captures"] for r in rows) / n
        mean_es = sum(r["e_slow"] for r in rows) / n
        print(
            f"  -> SUMMARY: C1_grad={c1_done}/{n} C2_grad={c2_done}/{n} P4_wild={grad_n}/{n} | "
            f"mean dep={mean_dep:.1f} postFade={mean_pf:.1f} mat={mean_mat:.1f} ate2x={mean_2x:.1f} E_s={mean_es:.2f}",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
