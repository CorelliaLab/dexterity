"""Static + runtime zero-cheat Black-Box isolation audit for organism/ and worlds/.

Verifies BOTH halves of the blind boundary:
1. Organism code (organism/) has ZERO references to world geometry, cheese, wheels,
   noses, scent fields, global coordinates, or specific worlds.
2. World code (worlds/) interacts ONLY with the opaque BlackBoxAgent contract and
   NEVER imports MVPFullOrganism or accesses inspect() / internal brain state.
"""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import Action, BlackBoxAgent, MVPFullOrganism, Observation, PortConfig

FORBIDDEN_IN_ORGANISM = [
    r"(?:from|import)\s+worlds\b",
    r"['\"][^'\"]*worlds/",
    r"\bcheese\b",
    r"\bwheel\b",
    r"\bmouse\b",
    r"\bnose\b",
    r"\bscent\b",
    r"\bolfact",
    r"\barena\b",
    r"\bwall_bump",
    r"\bcheese_x\b",
    r"\bcheese_y\b",
    r"\btheta\b",
    r"\bcarry_speed\b",
    r"\bcache_zone\b",
    r"\bscaveng",
    r"\bjaw_grip\b",
    r"\bbite_eat\b",
    r"\bfeed_tube\b",
    r"\bbridge_treat\b",
    r"\bburrow\b",
    r"\bseason\b",
    r"\bsummer\b",
    r"\bwinter\b",
    r"\bknee_stop\b",
    r"\bcoached_caching\b",
    r"\bfinger\b",
    r"\bscrew\b",
    r"\bwrist\b",
    r"\bspindle\b",
    r"\btri_finger\b",
    r"\bquadruped\b",
    r"\bmujoco\b",
    r"\bleg_gain",
    r"\bfoot_fl\b",
    r"\bbeacon\b",
]

FORBIDDEN_IN_WORLDS = [
    r"\bMVPFullOrganism\b",
    r"\bmvp_full\b",
    r"\.inspect\s*\(",
    r"\b_w_mot\b",
    r"\b_w_d1\b",
    r"\b_w_d2\b",
    r"\b_e_fast\b",
    r"\b_sleep_state\b",
    r"\b_b5_buffer\b",
]


def scan_files(base: pathlib.Path, exts: tuple[str, ...], patterns: list[str], label: str) -> list[str]:
    failures: list[str] = []
    for path in sorted(base.rglob("*")):
        if not path.is_file() or path.suffix not in exts:
            continue
        text = path.read_text(encoding="utf-8")
        # Strip docstrings / comments only lightly? No — check full code cleanly!
        for lineno, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith(("#", "//", "*", "/*")):
                continue
            for pat in patterns:
                if re.search(pat, line, re.IGNORECASE):
                    failures.append(
                        f"[{label}] {path.relative_to(ROOT)}:{lineno} matched forbidden pattern {pat!r}: {stripped}"
                    )
    return failures


def verify_runtime_proxy() -> list[str]:
    failures: list[str] = []
    cfg = PortConfig(num_actuators=3, num_sensors=4, num_proprio=2, seed=7)
    org = MVPFullOrganism(cfg)
    bb = BlackBoxAgent(org)

    if hasattr(bb, "inspect"):
        failures.append("[runtime] BlackBoxAgent MUST NOT expose inspect()")

    obs = Observation(
        dt=1.0 / 60.0,
        sensors=[0.1, 0.2, 0.3, 0.4],
        proprio=[0.0, 0.0],
    )
    act = bb.step(obs)
    if not isinstance(act, Action) or len(act.actuators) != 3:
        failures.append(f"[runtime] Expected Action(len=3), got {act}")
    if any(not (-1.0 <= v <= 1.0) for v in act.actuators):
        failures.append(f"[runtime] Out-of-bounds actuator output: {act.actuators}")

    # Verify arbitrary dimensionality generalization (INV-02: M=1..7, K=1..14, P=1..7) for v1.0–v4.1
    for ver in (
        "1.0", "1.1", "1.2", "2.0", "3.0", "3.1", "3.2",
        "4.0", "4.0-kp", "4.0-eqprop", "4.0-analog",
        "4.1", "4.1-analog", "4.1-rls", "4.1-sym",
    ):
        for m, k, p in [(1, 1, 1), (4, 5, 3), (3, 1, 4), (4, 7, 4), (4, 10, 4), (2, 4, 2), (7, 14, 7)]:
            o = MVPFullOrganism(PortConfig(m, k, p, seed=13), version=ver)
            proxy = BlackBoxAgent(o)
            a = proxy.step(Observation(dt=0.02, sensors=[0.2] * k, proprio=[0.1] * p))
            if len(a.actuators) != m:
                failures.append(f"[runtime] INV-02 mismatch for v{ver} (M={m},K={k},P={p})")

    return failures


def main() -> int:
    failures: list[str] = []
    failures.extend(
        scan_files(ROOT / "organism", (".py", ".js"), FORBIDDEN_IN_ORGANISM, "organism-zero-oracle")
    )
    failures.extend(
        scan_files(ROOT / "worlds", (".py", ".js"), FORBIDDEN_IN_WORLDS, "world-blind-blackbox")
    )
    failures.extend(verify_runtime_proxy())

    if failures:
        print("BLACK-BOX LEAK AUDIT FAILED:")
        for f in failures:
            print("  -", f)
        return 1

    print("BLACK-BOX LEAK AUDIT PASSED: 0 organism leaks, 0 world leaks, arbitrary (M,K,P) verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
