"""Headless Multi-Seed Benchmark for MVP-Full v4.1 Zero-RAM-Replay Pure-Analog Streaming Cortex.

Evaluates v4.1 (zero 24k RAM replay buffer, strictly batch=1 single-vector analog crossbars,
Synaptic Tag-and-Capture, 12x12 CA3 Winning Sequence Engrams, 64-slot CA3 Place/Dream Bank,
serial WTA planner, local NLMS + analog RC actuation loop in B1_ACT) on the canonical
Demo 04.2 (No G4.5) 5-grade benchmark:

  - 4.1        : Full Zero-RAM Pure-Analog Streaming (PCN + KP 0-WT + local_homeo + NLMS + RC loop)
  - 4.1-rls    : Same Zero-RAM Streaming Cortex + analog RC loop with 4x4 RLS in B1_ACT
  - 4.1-sym    : Same Zero-RAM Streaming Cortex with symmetric W^T crossbar feedback
  - 4.1-noisy6 : 4.1 + live memristor write noise (sigma=0.012) + 6-bit conductance quantization

Usage:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 tests/bench_v41_streaming.py \
        --arms 4.1,4.1-noisy6 --seeds 101,202,303,606 --days 60 --workers 4 \
        --ckpt-dir /tmp/v41_ckpts --out /tmp/v41_demo042_results.json
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import os
import pathlib
import pickle
import sys
import time
from typing import Any, Dict, List, Tuple

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import BlackBoxAgent, MVPFullOrganism, PortConfig
from worlds.manipulation_lab.python import ManipulationLabConfig, ManipulationLabWorld


ARM_SPECS: Dict[str, Tuple[str, Dict[str, Any]]] = {
    "4.1": ("4.1", {}),
    "4.1-rls": ("4.1-rls", {}),
    "4.1-sym": ("4.1-sym", {}),
    "4.1-noisy6": ("4.1", {"conductance_noise": 0.012, "bit_precision": 6}),
}


def _collect_metrics(
    arm: str,
    seed: int,
    done_days: int,
    total_wall: float,
    w: ManipulationLabWorld,
    org: MVPFullOrganism,
) -> Dict[str, Any]:
    sn = org.inspect()
    b6 = sn.get("b6", {})
    comp = w.class_completed_days
    g3_day = comp.get("g3")
    g4_day = comp.get("g4")
    g5_day = comp.get("g5")
    deliv_tot = int(w.burrow_deliveries)
    deliv_2x2 = int(w.burrow_deliveries_2x2)
    relays_1x1 = int(w.burrow_deliveries_1x1)
    g5_rate = float(w.c3_delayed_choices / max(1, w.c3_delayed_choices + w.c3_immediate_choices))
    grabs_per = float(w.potato_grabs / max(1, w.burrow_deliveries + w.waypoint_carries))
    return {
        "arm": arm,
        "seed": seed,
        "days": done_days,
        "wall_s": round(total_wall, 1),
        "stage": "GRAD(G5)" if w.graduated else f"{w.current_class.upper()} L{w.lesson_idx}",
        "g3_day": g3_day,
        "g4_day": g4_day,
        "g5_day": g5_day,
        "deliv_tot": deliv_tot,
        "deliv_2x2": deliv_2x2,
        "relays_1x1": relays_1x1,
        "grabs_per": round(grabs_per, 1),
        "g5_delayed": round(g5_rate, 2),
        "e_slow": round(float(sn["b0a"]["e_slow"]), 2),
        "cos_v": round(float(b6.get("cos_align_v", 1.0)), 3),
        "cos_q": round(float(b6.get("cos_align_q", 1.0)), 3),
        "cos_actor": round(float(b6.get("cos_align_actor", 1.0)), 3),
        "cos_dyn": round(float(b6.get("cos_align_dyn", 1.0)), 3),
        "cos_mean": round(float(b6.get("cos_align_mean", 1.0)), 3),
        "kp_align": round(float(b6.get("kp_fb_align", 1.0)), 3),
        "updates": int(b6.get("total_updates", 0)),
        "ca3_dreams": int(b6.get("ca3_dreams_total", 0)),
        "engrams": int(b6.get("engram_count", 0)),
        "ca3_slots": int(b6.get("ca3_count", 0)),
        "replay_ram": int(b6.get("replay_ram_transitions", 0)),
        "recycled": int(b6.get("recycled_units", 0)),
    }


def run_single(arm: str, seed: int, target_days: int, step_days: int, ckpt_dir: str) -> Dict[str, Any]:
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    ver, extra = ARM_SPECS[arm]
    ckpt_path = pathlib.Path(ckpt_dir) / f"{arm}_s{seed}.pkl" if ckpt_dir else None

    done_days = 0
    total_wall = 0.0
    if ckpt_path and ckpt_path.exists():
        with ckpt_path.open("rb") as fh:
            state = pickle.load(fh)
        w = state["world"]
        org = state["org"]
        done_days = int(state["done_days"])
        total_wall = float(state["total_wall"])
        bb = BlackBoxAgent(org)
    else:
        w = ManipulationLabWorld(ManipulationLabConfig(seed=seed, lab_version="4.2"))
        org = MVPFullOrganism(PortConfig(4, 7, 4, dt=1.0 / 60.0, seed=seed), version=ver)
        if extra:
            org.set_analog_config(**extra)
        bb = BlackBoxAgent(org)

    rem = max(0, target_days - done_days)
    run_days = min(rem, step_days) if step_days > 0 else rem

    t0 = time.time()
    ticks_per_day = 9000
    days_left = run_days
    while days_left > 0:
        sub_days = min(5, days_left)
        t_sub = time.time()
        for _ in range(sub_days * ticks_per_day):
            w.step(bb, include_telemetry=False)
        sub_wall = time.time() - t_sub
        done_days += sub_days
        total_wall += sub_wall
        days_left -= sub_days

        if ckpt_path:
            ckpt_path.parent.mkdir(parents=True, exist_ok=True)
            tmp_path = ckpt_path.with_suffix(".pkl.tmp")
            with tmp_path.open("wb") as fh:
                pickle.dump(
                    {"world": w, "org": org, "done_days": done_days, "total_wall": total_wall},
                    fh,
                    protocol=5,
                )
            tmp_path.replace(ckpt_path)

        if days_left > 0:
            mid = _collect_metrics(arm, seed, done_days, total_wall, w, org)
            print(
                f"    [{arm:10s} s{seed}] d{done_days:02d}/{target_days} (+{sub_days}d in {sub_wall:4.1f}s) | "
                f"{mid['stage']:8s} | G3={str(mid['g3_day']):>3s} G4={str(mid['g4_day']):>3s} G5={str(mid['g5_day']):>3s} | "
                f"deliv={mid['deliv_tot']:3d} 1x1={mid['relays_1x1']:3d} drm={mid['ca3_dreams']:4d} cos={mid['cos_mean']:.3f} kp={mid['kp_align']:.3f}",
                flush=True,
            )

    wave_wall = time.time() - t0
    res = _collect_metrics(arm, seed, done_days, total_wall, w, org)
    tag = "DONE" if done_days >= target_days else f"{done_days}/{target_days}d"
    print(
        f"  [{arm:10s} s{seed}] {tag:>7s} (+{run_days:2d}d in {wave_wall:5.1f}s) | stage={res['stage']:8s} | "
        f"G3={str(res['g3_day']):>3s} G4={str(res['g4_day']):>3s} G5={str(res['g5_day']):>3s} | "
        f"deliv={res['deliv_tot']:3d} (2x2={res['deliv_2x2']:3d}, 1x1={res['relays_1x1']:3d}) g/d={res['grabs_per']:4.1f} | "
        f"drm={res['ca3_dreams']:4d} cos={res['cos_mean']:.3f} kp={res['kp_align']:.3f} Es={res['e_slow']:.2f}",
        flush=True,
    )
    return res


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--arms", default="4.1,4.1-noisy6")
    parser.add_argument("--seeds", default="101,202,303,606")
    parser.add_argument("--days", type=int, default=60)
    parser.add_argument("--step-days", type=int, default=0)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--ckpt-dir", default="")
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    arms = [a.strip() for a in args.arms.split(",") if a.strip()]
    seeds = [int(s.strip()) for s in args.seeds.split(",") if s.strip()]
    jobs = [(arm, seed) for arm in arms for seed in seeds]
    print(
        f"=== MVP-Full v4.1 Zero-RAM Streaming Benchmark on Demo 04.2 (No G4.5) · {len(jobs)} jobs "
        f"(target={args.days}d, step={args.step_days or args.days}d) ===",
        flush=True,
    )

    existing: Dict[Tuple[str, int], Dict[str, Any]] = {}
    out_path = pathlib.Path(args.out) if args.out else None
    if out_path and out_path.exists():
        try:
            for item in json.loads(out_path.read_text(encoding="utf-8")):
                existing[(item["arm"], int(item["seed"]))] = item
        except Exception:
            pass

    results: List[Dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max(1, args.workers)) as ex:
        futs = [ex.submit(run_single, arm, seed, args.days, args.step_days, args.ckpt_dir) for arm, seed in jobs]
        for fut in as_completed(futs):
            res = fut.result()
            results.append(res)
            existing[(res["arm"], int(res["seed"]))] = res
            if out_path:
                out_path.parent.mkdir(parents=True, exist_ok=True)
                ordered = sorted(existing.values(), key=lambda r: (r["arm"], int(r["seed"])))
                out_path.write_text(json.dumps(ordered, indent=2), encoding="utf-8")

    print("\n=== SUMMARY BY ARM (THIS WAVE) ===", flush=True)
    for arm in arms:
        sub = [r for r in results if r["arm"] == arm]
        n = len(sub)
        g3 = sum(1 for r in sub if r["g3_day"] is not None)
        g4 = sum(1 for r in sub if r["g4_day"] is not None)
        g5 = sum(1 for r in sub if r["g5_day"] is not None)
        tot_1x1 = sum(r["relays_1x1"] for r in sub)
        avg_deliv = sum(r["deliv_tot"] for r in sub) / max(1, n)
        avg_cos = sum(r["cos_mean"] for r in sub) / max(1, n)
        avg_kp = sum(r["kp_align"] for r in sub) / max(1, n)
        avg_drm = sum(r["ca3_dreams"] for r in sub) / max(1, n)
        print(
            f"  {arm:10s} | G3={g3}/{n} G4={g4}/{n} G5={g5}/{n} | "
            f"avg_deliv={avg_deliv:5.1f} tot_1x1={tot_1x1:3d} | drm={avg_drm:6.1f} cos={avg_cos:.3f} kp={avg_kp:.3f}",
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
