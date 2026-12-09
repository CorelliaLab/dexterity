"""Multi-seed A/B benchmark for MVP-Full in the blind Olfactory + 2-Wheel world.

Compares:
  1. MVP-Full trained with the world-side Parental Logarithmic Curriculum
     (organism stays 100% blind to class index, difficulty, and deadlines)
  2. MVP-Full trained unstructured from blank slate (uniform full-arena spawns)
  3. Unlearned Random Explorer baseline

All trained agents are evaluated on an identical unseen Full-Arena Exam
(`curriculum=False`, fresh RNG seed `seed + 10000`).
"""

from __future__ import annotations

import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import (
    Action,
    BlackBoxAgent,
    Mulberry32,
    MVPFullOrganism,
    Observation,
    PortConfig,
)
from worlds.olfactory_2wheel.python import Olfactory2WheelWorld, WorldConfig


class RandomExplorerAgent:
    """Unlearned control baseline: random motor chords + identical recoil, zero learning."""

    def __init__(self, seed: int = 42) -> None:
        self.config = PortConfig(2, 2, 2, seed=seed)
        self._rng = Mulberry32(seed)
        self._timer = 0.0
        self._u = [0.7, 0.5]
        self._recoil = 0.0

    def step(self, obs: Observation) -> Action:
        if obs.pain > 0.08 and self._recoil <= 0.05:
            self._recoil = 0.35
            self._u = [
                -0.7 * self._u[0] + self._rng.uniform(-0.4, 0.4),
                -0.7 * self._u[1] + self._rng.uniform(-0.4, 0.4),
            ]
        if self._recoil > 0.0:
            self._recoil -= obs.dt
            return Action(self._u[:])
        self._timer += obs.dt
        if self._timer >= 1.1:
            self._timer = 0.0
            self._u = [self._rng.uniform(-0.9, 0.9), self._rng.uniform(-0.9, 0.9)]
        return Action(self._u[:])

    def inspect(self):
        return {}


def run_ab_trial(
    agent_type: str,
    seed: int,
    curriculum: bool,
    train_sec: int = 300,
    exam_sec: int = 120,
):
    train_world = Olfactory2WheelWorld(WorldConfig(seed=seed, curriculum=curriculum))
    if agent_type == "mvp":
        org = MVPFullOrganism(PortConfig(2, 2, 2, dt=1.0 / 60.0, seed=seed))
    else:
        org = RandomExplorerAgent(seed=seed)
    bb = BlackBoxAgent(org)

    if train_sec > 0 and agent_type == "mvp":
        for _ in range(int(train_sec * 60)):
            train_world.step(bb)
    tr_tel = train_world.telemetry()
    tr_curr = tr_tel["curriculum"]

    exam_world = Olfactory2WheelWorld(
        WorldConfig(seed=seed + 10000, curriculum=False)
    )
    for _ in range(int(exam_sec * 60)):
        exam_world.step(bb)
    ex_tel = exam_world.telemetry()

    cls_str = "N/A"
    if tr_curr["enabled"]:
        cls_str = "GRAD" if tr_curr["graduated"] else f"C{tr_curr['class_idx']}"

    return {
        "seed": seed,
        "cls": cls_str,
        "tr_caps": tr_tel["captures"],
        "tr_eff": tr_tel["mean_efficiency"] or 0.0,
        "tr_eff10": tr_tel["recent_efficiency"] or 0.0,
        "ex_caps": ex_tel["captures"],
        "ex_eff": ex_tel["mean_efficiency"] or 0.0,
        "ex_bumps": ex_tel["wall_bumps"],
        "snap": org.inspect(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Olfactory + 2-Wheel A/B Benchmark")
    parser.add_argument("--train-sec", type=int, default=300)
    parser.add_argument("--exam-sec", type=int, default=120)
    args = parser.parse_args()

    seeds = [101, 202, 303, 404, 505, 606]
    print(
        f"=== Blind Olfactory + 2-Wheel A/B Benchmark "
        f"({args.train_sec}s train -> {args.exam_sec}s Full-Arena Exam, {len(seeds)} seeds) ==="
    )

    for label, agent_type, curr in [
        ("MVP-Full + Parental Logarithmic Curriculum", "mvp", True),
        ("MVP-Full + Unstructured Blank-Slate", "mvp", False),
        ("Random Explorer Baseline (Exam Only)", "rnd", False),
    ]:
        print(f"\n{label}:")
        results = [
            run_ab_trial(
                agent_type, s, curr, train_sec=args.train_sec, exam_sec=args.exam_sec
            )
            for s in seeds
        ]
        for r in results:
            if agent_type == "mvp":
                s = r["snap"]
                print(
                    f"  seed {r['seed']}: cls={r['cls']:4s} | "
                    f"train caps={r['tr_caps']:2d} recent_eff={r['tr_eff10']*100:5.1f}% | "
                    f"EXAM caps={r['ex_caps']:2d} eff={r['ex_eff']*100:5.1f}% | "
                    f"swr={s['b5']['swr_bursts']:2d} sleep={s['b0b']['sleep_cycles']}"
                )
            else:
                print(
                    f"  seed {r['seed']}: EXAM caps={r['ex_caps']:2d} eff={r['ex_eff']*100:5.1f}%"
                )

        mean_tr_eff10 = sum(r["tr_eff10"] for r in results) / len(seeds)
        mean_ex_caps = sum(r["ex_caps"] for r in results) / len(seeds)
        mean_ex_eff = sum(r["ex_eff"] for r in results) / len(seeds)
        solved_seeds = sum(1 for r in results if r["ex_caps"] > 0)
        if agent_type == "mvp":
            print(
                f"  -> MEAN: train recent_eff={mean_tr_eff10*100:.1f}% | "
                f"EXAM caps={mean_ex_caps:.2f} eff={mean_ex_eff*100:.1f}% | "
                f"reliable={solved_seeds}/{len(seeds)} seeds"
            )
        else:
            print(
                f"  -> MEAN: EXAM caps={mean_ex_caps:.2f} eff={mean_ex_eff*100:.1f}%"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
