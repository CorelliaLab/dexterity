"""Multi-seed headless learning verification for MVP-Full in the blind Olfactory + 2-Wheel world."""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import Action, BlackBoxAgent, Mulberry32, MVPFullOrganism, Observation, PortConfig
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


def run_trial(agent_type: str, seed: int, seconds: int = 300):
    world = Olfactory2WheelWorld(WorldConfig(seed=seed))
    if agent_type == "mvp":
        org = MVPFullOrganism(PortConfig(2, 2, 2, dt=1.0 / 60.0, seed=seed))
    else:
        org = RandomExplorerAgent(seed=seed)
    bb = BlackBoxAgent(org)
    steps = int(seconds * 60)
    early_caps = 0
    for t in range(steps):
        world.step(bb)
        if t == steps // 2 - 1:
            early_caps = world.captures
    late_caps = world.captures - early_caps
    tel = world.telemetry()
    return {
        "seed": seed,
        "caps": world.captures,
        "early": early_caps,
        "late": late_caps,
        "bumps": world.wall_bumps,
        "eff": tel["mean_efficiency"] or 0.0,
        "snap": org.inspect(),
    }


def main() -> int:
    seeds = [101, 202, 303, 404, 505, 606]
    seconds = 300
    mvp_res = [run_trial("mvp", s, seconds=seconds) for s in seeds]
    rnd_res = [run_trial("rnd", s, seconds=seconds) for s in seeds]

    print(f"=== Blind Olfactory + 2-Wheel Benchmark ({seconds}s, {len(seeds)} seeds) ===")
    print("MVP-Full (Zero-Oracle Blank Slate):")
    for r in mvp_res:
        s = r["snap"]
        wmot = [[round(x, 2) for x in row] for row in s["b1"]["w_mot"]]
        print(
            f"  seed {r['seed']}: caps={r['caps']:2d} (early={r['early']:2d}, late={r['late']:2d}) | "
            f"bumps={r['bumps']:3d} | eff={r['eff']:.2f} | E_f={s['b0a']['e_fast']:.2f} | "
            f"swr={s['b5']['swr_bursts']:2d} | sleep={s['b0b']['sleep_cycles']} | "
            f"pruned={s['b0b']['pruned_slots_total']} | W_mot={wmot}"
        )

    mvp_mean = sum(r["caps"] for r in mvp_res) / len(seeds)
    mvp_early = sum(r["early"] for r in mvp_res) / len(seeds)
    mvp_late = sum(r["late"] for r in mvp_res) / len(seeds)
    rnd_mean = sum(r["caps"] for r in rnd_res) / len(seeds)
    rnd_early = sum(r["early"] for r in rnd_res) / len(seeds)
    rnd_late = sum(r["late"] for r in rnd_res) / len(seeds)

    print(f"\nMEAN MVP-Full : caps={mvp_mean:.2f} (early={mvp_early:.2f} -> late={mvp_late:.2f})")
    print(f"MEAN Random   : caps={rnd_mean:.2f} (early={rnd_early:.2f} -> late={rnd_late:.2f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
