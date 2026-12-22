"""Headless Multi-Seed Benchmark Suite for Paper 21: Symbiotic Two-Robot Teleoperation
(Architecture A: Pure Sensory-Port Structural Coupling on Testbed A — 3D MuJoCo Quadruped).

Runs all four primary empirical stages cleanly separated from Demo 07 (`mujoco_quadruped`):
  - Symb-Bench 01 : Pure Structural Coupling ("Can a Blind Horse Learn the Reins?")
                    Compares A1 (Plastic v4.1 + Pilot-Sim, ambiguous & blind antennas),
                    A2 (No-Rider u_g=0 chance ceiling), A3 (Inverted-Rein polarity learning),
                    and A4 (Frozen blank-slate v4.1).
  - Symb-Bench 02 : Coupled-Oscillator Rate & Latency Phase Diagram
                    Sweeps pilot learning rate eta_P x latency L with biased/mismatched rider
                    (plus linear vs nonlinear hysteretic middleware coupling).
  - Symb-Bench 03 : Mid-Life Physical Trauma Under Active Symbiotic Teleop
                    Severed FL leg (0%), Ice floor (mu=0.16), Heavy payload (+2.5 kg):
                    S1 (Co-Adaptive: Plastic Horse + Adaptive Rider) vs
                    S2 (Horse-Only) vs S3 (Rider-Only / Frozen Horse) vs S4 (Flat Trot).
  - Symb-Bench 04 : Interchangeable Async Riders (Pilot-LLM L0 vs L1 vs L2 Continuous vs
                    L2 Sleep-Synced) + INV-06 Live Hot-Swap & Unplug Verification.

Usage:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 tests/bench_symbiotic_teleop.py \
        --suite all --seeds 101,202,303 --workers 4 --save-ckpt worlds/symbiotic_quadruped/checkpoints/trained_v41_archA_s101.json
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import math
import multiprocessing
import os
import pathlib
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import BlackBoxAgent, MVPFullOrganism, PortConfig
from worlds.symbiotic_quadruped.python import (
    AsyncPlaybookLLMConfig,
    AsyncPlaybookLLMPilot,
    NoRiderPilot,
    ParametricSimPilot,
    ParametricSimPilotConfig,
    SymbioticMiddlewareConfig,
    SymbioticQuadrupedConfig,
    SymbioticQuadrupedWorld,
)


def _train_archA_horse(
    seed: int,
    train_days: int = 12,
    antenna_mode: str = "ambiguous",
    rein_bridge: float = 0.0,
    steer_sign: float = 1.0,
    pilot_period_s: float = 0.25,
    latency_s: float = 0.10,
    no_rider: bool = False,
    frozen: bool = False,
) -> Tuple[MVPFullOrganism, Dict[str, Any]]:
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    cfg = SymbioticQuadrupedConfig(
        seed=seed,
        start_stage=0,
        lock_stage=False,
        antenna_mode=antenna_mode,
        rein_bridge_energy=rein_bridge,
        middleware=SymbioticMiddlewareConfig(
            pilot_period_s=pilot_period_s,
            latency_s=latency_s,
            coupling_mode="nonlinear",
        ),
    )
    w = SymbioticQuadrupedWorld(cfg)
    org = MVPFullOrganism(PortConfig(4, 14, 4, dt=1.0 / 60.0, seed=seed), version="4.1")
    if frozen:
        org.set_plasticity_frozen(True)
    bb = BlackBoxAgent(org)
    pilot = (
        NoRiderPilot()
        if no_rider
        else ParametricSimPilot(ParametricSimPilotConfig(seed=seed, init_steer_gain=1.05 * steer_sign))
    )
    for _ in range(train_days * 9000):
        w.step(bb, pilot, include_telemetry=False)
    tel = w.get_telemetry()
    return org, {
        "train_stage": tel["stage"],
        "train_caps": tel["captures"],
        "train_decoys": tel["decoy_hits"],
        "train_falls": tel["falls"],
        "train_sync": tel["sync_corr"],
    }


def _eval_on_stage(
    ckpt: Dict[str, Any],
    seed: int,
    pilot: Any,
    mw_cfg: SymbioticMiddlewareConfig,
    eval_days: int = 3,
    stage: int = 3,
    antenna_mode: str = "ambiguous",
    frozen_horse: bool = False,
    flat_baseline: bool = False,
    fault: Optional[str] = None,
    unplug_after_day: Optional[float] = None,
) -> Dict[str, Any]:
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    w = SymbioticQuadrupedWorld(
        SymbioticQuadrupedConfig(
            seed=seed + 700,
            start_stage=stage,
            lock_stage=True,
            antenna_mode=antenna_mode,
            rein_bridge_energy=0.0,  # Strictly zero bridge in all evaluations!
            middleware=mw_cfg,
        )
    )
    if fault == "fl":
        w.set_leg_gain(0, 0.0)
    elif fault == "br":
        w.set_leg_gain(3, 0.0)
    elif fault == "ice":
        w.set_floor_friction(0.16)
    elif fault == "payload":
        w.set_payload_kg(2.5)

    org: Optional[MVPFullOrganism] = None
    bb: Optional[BlackBoxAgent] = None
    if not flat_baseline:
        org = MVPFullOrganism(PortConfig(4, 14, 4, dt=1.0 / 60.0, seed=seed), version="4.1")
        org.load_checkpoint(ckpt, reset_episode_clock=True)
        org.set_plasticity_frozen(frozen_horse)
        bb = BlackBoxAgent(org)

    total_ticks = eval_days * 9000
    late_start = max(0, (eval_days - 2) * 9000) if eval_days >= 3 else (total_ticks // 2)
    late_cap0 = late_dec0 = late_to0 = 0
    unplugged = False
    no_rider = NoRiderPilot()
    unplug_falls0 = 0

    for tick in range(total_ticks):
        if tick == late_start:
            late_cap0, late_dec0, late_to0 = w.captures, w.decoy_hits, w.timeouts
        active_pilot = pilot
        if unplug_after_day is not None and (tick / 9000.0) >= unplug_after_day:
            if not unplugged:
                unplugged = True
                unplug_falls0 = w.falls
            active_pilot = no_rider
        if flat_baseline:
            w.step_flat_baseline(active_pilot, include_telemetry=False)
        else:
            assert bb is not None
            w.step(bb, active_pilot, include_telemetry=False)

    tel = w.get_telemetry()
    tot = max(1, w.captures + w.decoy_hits + w.timeouts)
    choices = max(1, w.captures + w.decoy_hits)
    lc = w.captures - late_cap0
    ld = w.decoy_hits - late_dec0
    lt = w.timeouts - late_to0
    late_tot = max(1, lc + ld + lt)
    late_choices = max(1, lc + ld)

    out: Dict[str, Any] = {
        "caps": w.captures,
        "decoys": w.decoy_hits,
        "timeouts": w.timeouts,
        "falls": w.falls,
        "wr": round(w.captures / tot, 4),
        "disc": round(w.captures / choices, 4),
        "late_wr": round(lc / late_tot, 4),
        "late_disc": round(lc / late_choices, 4),
        "sync_corr": round(tel["sync_corr"], 4),
        "sync_lag_s": round(tel["sync_lag_s"], 3),
        "lambda_auth": round(tel["lambda_auth"], 3),
        "rms_yaw_jerk": round(tel["rms_yaw_jerk"], 2),
        "chatter_hz": round(tel["chatter_hz"], 3),
        "pilot_state": pilot.get_pilot_state(),
    }
    if unplug_after_day is not None:
        out["unplug_falls"] = w.falls - unplug_falls0
    if org is not None:
        sn = org.inspect()
        out["e_slow"] = round(float(sn["b0a"]["e_slow"]), 3)
        out["w_mot_diag"] = [round(float(sn["b1"]["w_mot"][i][i]), 3) for i in range(4)]
    return out


# -----------------------------------------------------------------------------
# Symb-Bench 01: Pure Structural Coupling ("Can a Blind Horse Learn the Reins?")
# -----------------------------------------------------------------------------


def _job_bench01(
    arm: str,
    seed: int,
    train_days: int,
    eval_days: int,
    bridge: float,
    ckpt_cache_dir: str = "",
) -> Dict[str, Any]:
    t0 = time.time()
    if arm == "A1_ambig":
        org, tr = _train_archA_horse(seed, train_days, "ambiguous", bridge, 1.0)
        pilot = ParametricSimPilot(ParametricSimPilotConfig(seed=seed, init_steer_gain=1.05))
        amode, fz = "ambiguous", False
    elif arm == "A1_blind":
        org, tr = _train_archA_horse(seed, train_days, "off", bridge, 1.0)
        pilot = ParametricSimPilot(ParametricSimPilotConfig(seed=seed, init_steer_gain=1.05))
        amode, fz = "off", False
    elif arm == "A3_inverted":
        org, tr = _train_archA_horse(seed, train_days, "ambiguous", bridge, -1.0)
        pilot = ParametricSimPilot(ParametricSimPilotConfig(seed=seed, init_steer_gain=-1.05))
        amode, fz = "ambiguous", False
    elif arm == "A2_no_rider":
        org, tr = _train_archA_horse(seed, train_days, "ambiguous", 0.0, 1.0, no_rider=True)
        pilot = NoRiderPilot()
        amode, fz = "ambiguous", False
    elif arm == "A4_frozen":
        org, tr = _train_archA_horse(seed, 1, "ambiguous", 0.0, 1.0, frozen=True)
        pilot = ParametricSimPilot(ParametricSimPilotConfig(seed=seed, init_steer_gain=1.05))
        amode, fz = "ambiguous", True
    else:
        raise ValueError(arm)

    ckpt = org.export_checkpoint()
    if arm == "A1_ambig" and ckpt_cache_dir:
        cp = pathlib.Path(ckpt_cache_dir) / f"archA_v41_s{seed}.json"
        cp.parent.mkdir(parents=True, exist_ok=True)
        cp.write_text(json.dumps(ckpt), encoding="utf-8")

    ev = _eval_on_stage(
        ckpt, seed, pilot,
        SymbioticMiddlewareConfig(pilot_period_s=0.25, latency_s=0.10),
        eval_days=eval_days, stage=3, antenna_mode=amode, frozen_horse=fz,
    )
    return {"bench": "B01", "arm": arm, "seed": seed, "wall_s": round(time.time() - t0, 1), **tr, **ev}


# -----------------------------------------------------------------------------
# Symb-Bench 02: Coupled-Oscillator Rate & Latency Phase Diagram
# -----------------------------------------------------------------------------


def _job_bench02(
    ckpt: Dict[str, Any],
    seed: int,
    eta_p: float,
    latency_s: float,
    coupling_mode: str,
    eval_days: int,
) -> Dict[str, Any]:
    t0 = time.time()
    # Start pilot with a deliberate systematic steering bias (+0.32) & slightly mismatched gain (0.75)
    # so both learners must co-adapt across latency L!
    pilot = ParametricSimPilot(
        ParametricSimPilotConfig(
            seed=seed + 31,
            init_steer_gain=0.75,
            init_steer_bias=0.32,
            eta_pilot=eta_p,
            noise_std=0.04,
            use_coaching_cues=(coupling_mode == "nonlinear"),
        )
    )
    period = max(0.25, latency_s * 0.65)
    ev = _eval_on_stage(
        ckpt, seed, pilot,
        SymbioticMiddlewareConfig(
            pilot_period_s=period,
            latency_s=latency_s,
            coupling_mode=coupling_mode,
            coaching_enabled=(coupling_mode == "nonlinear"),
        ),
        eval_days=eval_days, stage=3, antenna_mode="ambiguous", frozen_horse=False,
    )
    return {
        "bench": "B02",
        "eta_p": eta_p,
        "latency_s": latency_s,
        "coupling": coupling_mode,
        "seed": seed,
        "wall_s": round(time.time() - t0, 1),
        **ev,
    }


# -----------------------------------------------------------------------------
# Symb-Bench 03: Mid-Life Physical Faults Under Active Symbiotic Teleop
# -----------------------------------------------------------------------------


def _job_bench03(
    ckpt: Dict[str, Any],
    seed: int,
    arm: str,
    fault: str,
    eval_days: int,
) -> Dict[str, Any]:
    t0 = time.time()
    # S1: Co-Adaptive (Plastic Horse + Adaptive Rider eta_P=0.10)
    # S2: Horse-Only (Plastic Horse + Frozen Rider eta_P=0.0)
    # S3: Rider-Only (Frozen Horse + Adaptive Rider eta_P=0.10)
    # S4: Flat-Output Drone Equivalent (Open-Loop Scripted Trot + Adaptive Rider eta_P=0.10)
    eta_p = 0.0 if arm == "S2_horse_only" else 0.10
    frozen_h = arm == "S3_rider_only"
    flat = arm == "S4_flat_trot"
    pilot = ParametricSimPilot(
        ParametricSimPilotConfig(seed=seed + 55, init_steer_gain=1.05, eta_pilot=eta_p)
    )
    ev = _eval_on_stage(
        ckpt, seed, pilot,
        SymbioticMiddlewareConfig(pilot_period_s=0.35, latency_s=0.20, coupling_mode="nonlinear"),
        eval_days=eval_days, stage=3, antenna_mode="ambiguous",
        frozen_horse=frozen_h, flat_baseline=flat, fault=fault,
    )
    return {
        "bench": "B03",
        "arm": arm,
        "fault": fault,
        "seed": seed,
        "wall_s": round(time.time() - t0, 1),
        **ev,
    }


# -----------------------------------------------------------------------------
# Symb-Bench 04: Async Pilot-LLM Tiers (L0 vs L1 vs L2 Cont vs L2 Sleep) + INV-06
# -----------------------------------------------------------------------------


def _job_bench04(
    ckpt: Dict[str, Any],
    seed: int,
    arm: str,
    eval_days: int,
) -> Dict[str, Any]:
    t0 = time.time()
    # Authentic asynchronous LLM timing: 1.0 Hz query period, 0.85 s round-trip latency,
    # rookie oversteering (1.45), and mild mid-life Ice/Payload or nominal stress!
    mw = SymbioticMiddlewareConfig(
        pilot_period_s=1.0,
        latency_s=0.85,
        coupling_mode="nonlinear",
        coaching_enabled=(arm != "LLM_L0_static"),
    )
    if arm == "LLM_L0_static":
        pilot = AsyncPlaybookLLMPilot(AsyncPlaybookLLMConfig(tier="L0", seed=seed, init_oversteer=1.45))
    elif arm == "LLM_L1_hud":
        pilot = AsyncPlaybookLLMPilot(AsyncPlaybookLLMConfig(tier="L1", seed=seed, init_oversteer=1.45))
    elif arm == "LLM_L2_continuous":
        pilot = AsyncPlaybookLLMPilot(
            AsyncPlaybookLLMConfig(tier="L2", sleep_sync_only=False, seed=seed, init_oversteer=1.45)
        )
    elif arm == "LLM_L2_sleep_sync":
        pilot = AsyncPlaybookLLMPilot(
            AsyncPlaybookLLMConfig(tier="L2", sleep_sync_only=True, seed=seed, init_oversteer=1.45)
        )
    elif arm == "LLM_L2_polarity_flip":
        # Rookie LLM initially commands INVERTED reins and discovers polarity purely from Goggles sync!
        pilot = AsyncPlaybookLLMPilot(
            AsyncPlaybookLLMConfig(
                tier="L2", sleep_sync_only=False, seed=seed, init_polarity_error=True, init_oversteer=1.20
            )
        )
    elif arm == "INV06_midrun_unplug":
        pilot = AsyncPlaybookLLMPilot(
            AsyncPlaybookLLMConfig(tier="L2", sleep_sync_only=False, seed=seed, init_oversteer=1.35)
        )
        ev = _eval_on_stage(
            ckpt, seed, pilot, mw, eval_days=eval_days, stage=3, unplug_after_day=eval_days * 0.5
        )
        return {"bench": "B04", "arm": arm, "seed": seed, "wall_s": round(time.time() - t0, 1), **ev}
    else:
        raise ValueError(arm)

    ev = _eval_on_stage(ckpt, seed, pilot, mw, eval_days=eval_days, stage=3)
    return {"bench": "B04", "arm": arm, "seed": seed, "wall_s": round(time.time() - t0, 1), **ev}


def main() -> int:
    ap = argparse.ArgumentParser(description="Paper 21 Symbiotic Two-Robot Teleoperation Benchmarks")
    ap.add_argument("--suite", default="all", help="all, b01, b02, b03, b04 (comma-separated)")
    ap.add_argument("--seeds", default="101,202,303")
    ap.add_argument("--train-days", type=int, default=14)
    ap.add_argument("--eval-days", type=int, default=4)
    ap.add_argument("--bridge", type=float, default=0.0, help="Optional training rein micro-bridge (0=sparse)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--load-ckpt", default="", help="Optional existing Arch-A checkpoint for B02-B04")
    ap.add_argument("--ckpt-cache-dir", default="/tmp/archA_ckpts", help="Directory caching per-seed trained A1_ambig checkpoints")
    ap.add_argument("--save-ckpt", default="", help="Optional path to export trained seed-0 Arch-A checkpoint")
    ap.add_argument("--b03-faults", default="fl,ice,payload", help="Subset of B03 faults")
    ap.add_argument("--b04-arms", default="", help="Optional comma-separated subset of B04 arms")
    ap.add_argument("--b02-lats", default="0.10,0.50,1.00,1.50", help="Subset of B02 latencies")
    ap.add_argument("--b02-raw", action="store_true", help="Include raw linear coupling ablation in B02")
    ap.add_argument("--b02-no-nonlinear", action="store_true", help="Skip nonlinear grid in B02 (run raw only)")
    ap.add_argument("--out", default="/tmp/symbiotic_teleop_results.json")
    args = ap.parse_args()

    suites = {s.strip().lower() for s in args.suite.split(",")}
    if "all" in suites:
        suites = {"b01", "b02", "b03", "b04"}
    seeds = [int(s.strip()) for s in args.seeds.split(",") if s.strip()]
    mp_ctx = multiprocessing.get_context("spawn")
    results: Dict[str, Any] = {"config": vars(args), "b01": [], "b02": [], "b03": [], "b04": []}

    # Train or load shared Arch-A checkpoints per seed for B02-B04
    seed_ckpts: Dict[int, Dict[str, Any]] = {}
    if args.load_ckpt and pathlib.Path(args.load_ckpt).exists():
        loaded = json.loads(pathlib.Path(args.load_ckpt).read_text(encoding="utf-8"))
        for sd in seeds:
            seed_ckpts[sd] = loaded

    if "b01" in suites:
        print(f"\n=== SYMB-BENCH 01: Pure Structural Coupling (Arch A, train={args.train_days}d, bridge={args.bridge}) ===", flush=True)
        arms = ["A1_ambig", "A1_blind", "A3_inverted", "A2_no_rider", "A4_frozen"]
        with ProcessPoolExecutor(max_workers=args.workers, mp_context=mp_ctx) as ex:
            futs = [
                ex.submit(_job_bench01, arm, sd, args.train_days, args.eval_days, args.bridge, args.ckpt_cache_dir)
                for arm in arms for sd in seeds
            ]
            for f in as_completed(futs):
                r = f.result()
                results["b01"].append(r)
                print(
                    f"  B01 {r['arm']:12s} s{r['seed']} | train:S{r['train_stage']} cap={r['train_caps']:3d} "
                    f"| S3({args.eval_days}d): cap={r['caps']:2d} dec={r['decoys']:2d} to={r['timeouts']:2d} "
                    f"disc={r['disc']:.1%} wr={r['wr']:.1%} sync={r['sync_corr']:+.2f} falls={r['falls']} ({r['wall_s']}s)",
                    flush=True,
                )

    # Load any cached per-seed checkpoints from --ckpt-cache-dir
    if args.ckpt_cache_dir:
        for sd in seeds:
            cp = pathlib.Path(args.ckpt_cache_dir) / f"archA_v41_s{sd}.json"
            if sd not in seed_ckpts and cp.exists():
                seed_ckpts[sd] = json.loads(cp.read_text(encoding="utf-8"))

    if (suites & {"b02", "b03", "b04"}) and any(sd not in seed_ckpts for sd in seeds):
        missing = [sd for sd in seeds if sd not in seed_ckpts]
        print(f"\n=== Training Shared Arch-A v4.1 Horses (seeds={missing}, {args.train_days}d) ===", flush=True)
        results["shared_train"] = []
        with ProcessPoolExecutor(max_workers=min(args.workers, len(missing)), mp_context=mp_ctx) as ex:
            futs = {
                ex.submit(_train_archA_horse, sd, args.train_days, "ambiguous", args.bridge, 1.0): sd
                for sd in missing
            }
            for f in as_completed(futs):
                sd = futs[f]
                org, tr = f.result()
                seed_ckpts[sd] = org.export_checkpoint()
                results["shared_train"].append({"seed": sd, **tr})
                if args.ckpt_cache_dir:
                    cp = pathlib.Path(args.ckpt_cache_dir) / f"archA_v41_s{sd}.json"
                    cp.parent.mkdir(parents=True, exist_ok=True)
                    cp.write_text(json.dumps(seed_ckpts[sd]), encoding="utf-8")
                print(
                    f"  Trained s{sd}: S{tr['train_stage']} cap={tr['train_caps']} dec={tr['train_decoys']} sync={tr['train_sync']:+.2f}",
                    flush=True,
                )

    if args.save_ckpt and seeds[0] in seed_ckpts:
        p = pathlib.Path(args.save_ckpt)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(seed_ckpts[seeds[0]]), encoding="utf-8")
        print(f"  Saved Arch-A checkpoint -> {p} ({p.stat().st_size/1024:.1f} KB)", flush=True)

    if "b02" in suites:
        print("\n=== SYMB-BENCH 02: Coupled-Oscillator Rate & Latency Phase Diagram ===", flush=True)
        etas = [0.0, 0.03, 0.12, 0.35]
        lats = [float(x.strip()) for x in args.b02_lats.split(",") if x.strip()]
        jobs = []
        if not args.b02_no_nonlinear:
            jobs.extend((sd, ep, lt, "nonlinear") for ep in etas for lt in lats for sd in seeds)
        if args.b02_raw or (not args.b02_no_nonlinear and args.b02_lats == "0.10,0.50,1.00,1.50"):
            raw_lats = [lt for lt in lats if lt >= 0.50] if args.b02_raw else [0.50, 1.00, 1.50]
            jobs.extend((sd, 0.12, lt, "raw") for lt in raw_lats for sd in seeds)
        with ProcessPoolExecutor(max_workers=args.workers, mp_context=mp_ctx) as ex:
            futs = [ex.submit(_job_bench02, seed_ckpts[sd], sd, ep, lt, cm, args.eval_days) for sd, ep, lt, cm in jobs]
            for f in as_completed(futs):
                r = f.result()
                results["b02"].append(r)
                print(
                    f"  B02 {r['coupling']:9s} eta={r['eta_p']:.2f} L={r['latency_s']:.2f}s s{r['seed']} | "
                    f"disc={r['disc']:.1%} wr={r['wr']:.1%} late_wr={r['late_wr']:.1%} "
                    f"sync={r['sync_corr']:+.2f} jerk={r['rms_yaw_jerk']:5.1f} drift={r['pilot_state']['drift_chase']:.4f}",
                    flush=True,
                )

    if "b03" in suites:
        print("\n=== SYMB-BENCH 03: Mid-Life Physical Trauma Under Active Symbiotic Teleop ===", flush=True)
        arms = ["S1_coadapt", "S2_horse_only", "S3_rider_only", "S4_flat_trot"]
        faults = [x.strip() for x in args.b03_faults.split(",") if x.strip()]
        with ProcessPoolExecutor(max_workers=args.workers, mp_context=mp_ctx) as ex:
            futs = [
                ex.submit(_job_bench03, seed_ckpts[sd], sd, arm, flt, args.eval_days)
                for flt in faults for arm in arms for sd in seeds
            ]
            for f in as_completed(futs):
                r = f.result()
                results["b03"].append(r)
                print(
                    f"  B03 {r['fault']:7s} {r['arm']:13s} s{r['seed']} | "
                    f"cap={r['caps']:2d} dec={r['decoys']:2d} wr={r['wr']:.1%} late_wr={r['late_wr']:.1%} "
                    f"disc={r['disc']:.1%} jerk={r['rms_yaw_jerk']:5.1f} wFL={r.get('w_mot_diag', [0])[0]:.2f}",
                    flush=True,
                )

    if "b04" in suites:
        print("\n=== SYMB-BENCH 04: Async Pilot-LLM Tiers (L0/L1/L2) + Sleep Sync + INV-06 ===", flush=True)
        default_arms = [
            "LLM_L0_static",
            "LLM_L1_hud",
            "LLM_L2_continuous",
            "LLM_L2_sleep_sync",
            "LLM_L2_polarity_flip",
            "INV06_midrun_unplug",
        ]
        arms = [x.strip() for x in args.b04_arms.split(",") if x.strip()] if args.b04_arms else default_arms
        with ProcessPoolExecutor(max_workers=args.workers, mp_context=mp_ctx) as ex:
            futs = [
                ex.submit(_job_bench04, seed_ckpts[sd], sd, arm, args.eval_days)
                for arm in arms for sd in seeds
            ]
            for f in as_completed(futs):
                r = f.result()
                results["b04"].append(r)
                extra = f" unplug_falls={r['unplug_falls']}" if "unplug_falls" in r else ""
                print(
                    f"  B04 {r['arm']:20s} s{r['seed']} | cap={r['caps']:2d} dec={r['decoys']:2d} "
                    f"wr={r['wr']:.1%} late_wr={r['late_wr']:.1%} disc={r['disc']:.1%} "
                    f"chatter={r['chatter_hz']:.2f}Hz jerk={r['rms_yaw_jerk']:5.1f}{extra}",
                    flush=True,
                )

    out_p = pathlib.Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nSaved benchmark results -> {out_p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
