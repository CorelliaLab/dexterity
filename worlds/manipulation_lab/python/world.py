"""Blind Manipulation & Delayed-Gratification Lab World (Demo 04 — Canonical Python).

Strictly adheres to the zero-cheat `BlackBoxAgent` boundary (`PortConfig(M=4, K=7, P=4)`)
with zero changes to the organism core.

Actuators (M=4): [wheel_L, wheel_R, u_grip (>+0.35 grab, <-0.35 drop), u_eat (>+0.35 eat)]
Proprio   (P=4): [v_fwd / max_speed, omega / max_turn, jaw_grip_pos, bite_jaw_pos]

Sensors (K=7):
  v4.2 (Default — Option B Stereo Burrow Port, aligned with MVP-Full v1.1 12-pair cap):
    s[0], s[1] : Unheld Item stereo odor (Left, Right) — pair (0,1)
    s[2], s[3] : Burrow / Waypoint doorway stereo odor (Left, Right) — pair (2,3);
                 min(0.92, exp(-d_doorway / 195)) outside -> (1.0, 1.0) inside
    s[4]       : Edible-Food snout contact (1.0 within interact_radius -> u_eat)
    s[5]       : Carry-Object snout contact (1.0 within interact_radius -> u_grip)
    s[6]       : Jaw load (1.0 carrying object, 0.0 empty) — pairs (2,6), (3,6)
  v4.1 / v4.0 (Legacy):
    s[0], s[1] : Edible Food stereo odor (Left, Right)
    s[2], s[3] : Hot-Potato stereo odor (Left, Right)
    s[4]       : Scalar Burrow odor (0.55 * exp(-d_edge / 195) outside -> 1.0 inside)
    s[5]       : Jaw load (1.0 carrying potato, 0.0 empty)
    s[6]       : Generic snout contact (1.0 within interact_radius of any unheld item)

Demo 04.2 Five-Grade Primary-School Decomposition (reorderable, toggleable, post-grade delays):
  - `g1` (Grade 1 — Eat vs. Grab): Item stereo chemotaxis + Food touch (u_eat) vs Object touch (u_grip).
  - `g2` (Grade 2 — Hold Still): Pure grip endurance (0.35s -> 4.0s) with Trainer Take-Away (no hot-potato).
  - `g3` (Grade 3 — Carry to Waypoint): Stereo Waypoint carrying down to 2x2 (1x1 zingers), Trainer Take-Away,
         and clean Start-Line Reset to prevent empty-burrow Conditioned Place Preference (CPP).
  - `g4` (Grade 4 — Drop at Burrow & Relay): Contextual release inside burrow (zero hold snacks), shrinking
         from inside-drop -> 2x2 Free-Drop (no reset) -> 2x2 & 1x1 2-Object Relay.
  - `g5` (Grade 5 — The Marshmallow Gate): Forced-choice delayed gratification (1x now vs 2x/3x behind 0->16s gate).

Legacy v4.1 / v4.0 preserve the original 3-class (`c1`, `c2`, `c3`) lab identically.
Ethical Invariant (LIMA): `Observation.pain` is reserved EXCLUSIVELY for outer wall impacts.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from organism.python.interface import BlackBoxAgent, Observation, PortConfig
from organism.python.prng import Mulberry32

CLASS_META: Dict[str, Dict[str, str]] = {
    # Legacy v4.0 / v4.1 3-class IDs
    "c1": {
        "code": "C1",
        "name": "Eat vs. Grab",
        "short": "Eat / Grab",
        "summary": "Separate edible Food (u_eat) & non-edible Potato (u_grip)",
    },
    "c2": {
        "code": "C2",
        "name": "Potato & Shrinking Burrow",
        "short": "Shrinking Burrow",
        "summary": "Cooling hot-potato hold milestones + burrow shrinks 100%/85% -> 1x1",
    },
    "c3": {
        "code": "C3",
        "name": "Marshmallow Gate",
        "short": "Marshmallow Gate",
        "summary": "Forced-choice 1x now vs. 2x/3x behind non-painful timed gate",
    },
    # Demo 04.2 / 04.3 Primary-School Decomposition IDs
    "g1": {
        "code": "G1",
        "name": "Eat vs. Grab",
        "short": "Eat / Grab",
        "summary": "Stereo item chemotaxis + Food touch (u_eat) vs. Object touch (u_grip)",
    },
    "g2": {
        "code": "G2",
        "name": "Hold Still (Endurance)",
        "short": "Pure Hold",
        "summary": "Pure grip inhibition 0.35s -> 4.0s with Trainer Take-Away (no hot-potato)",
    },
    "g3": {
        "code": "G3",
        "name": "Carry to Waypoint",
        "short": "Stereo Carry",
        "summary": "Carry along stereo Waypoint scent (s[2..3]) to 2x2 with Trainer Take-Away",
    },
    "g4": {
        "code": "G4",
        "name": "Drop at Burrow",
        "short": "Burrow Drop",
        "summary": "Contextual release inside Burrow (0 snacks) shrinking to 2x2",
    },
    "g45": {
        "code": "G4.5",
        "name": "The Return Journey",
        "short": "Return Journey",
        "summary": "Leave nest (4.5A) -> Drop pays food outside (4.5B) -> Bridge to next pickup (4.5C)",
    },
    "g5r": {
        "code": "G5",
        "name": "Continuous 2x Relay",
        "short": "2x Relay",
        "summary": "Multi-axis relaxed continuous 2-object relay (0 resets, 0 outside food) -> 2x2 & 1x1",
    },
    "g5": {
        "code": "G5",
        "name": "Marshmallow Gate",
        "short": "Marshmallow Gate",
        "summary": "Forced-choice 1x now vs. 2x/3x behind non-painful timed gate (0 -> 16s)",
    },
    "g6": {
        "code": "G6",
        "name": "Marshmallow Gate",
        "short": "Marshmallow Gate",
        "summary": "Forced-choice 1x now vs. 2x/3x behind non-painful timed gate (0 -> 16s)",
    },
}

DEFAULT_SCHEDULE_V40: Tuple[Dict[str, Any], ...] = (
    {"id": "c1", "enabled": True, "delay_after_sec": 0.0},
    {"id": "c2", "enabled": True, "delay_after_sec": 0.0},
    {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
)

DEFAULT_SCHEDULE_V42: Tuple[Dict[str, Any], ...] = (
    {"id": "g1", "enabled": True, "delay_after_sec": 0.0},
    {"id": "g2", "enabled": True, "delay_after_sec": 0.0},
    {"id": "g3", "enabled": True, "delay_after_sec": 0.0},
    {"id": "g4", "enabled": True, "delay_after_sec": 0.0},
    {"id": "g5", "enabled": True, "delay_after_sec": 0.0},
)

DEFAULT_SCHEDULE_V43: Tuple[Dict[str, Any], ...] = (
    {"id": "g1", "enabled": True, "delay_after_sec": 0.0},
    {"id": "g2", "enabled": True, "delay_after_sec": 0.0},
    {"id": "g3", "enabled": True, "delay_after_sec": 0.0},
    {"id": "g4", "enabled": True, "delay_after_sec": 0.0},
    {"id": "g45", "enabled": True, "delay_after_sec": 0.0},
    {"id": "g5r", "enabled": True, "delay_after_sec": 0.0},
    {"id": "g6", "enabled": True, "delay_after_sec": 0.0},
)

DEFAULT_SCHEDULE: Tuple[Dict[str, Any], ...] = DEFAULT_SCHEDULE_V43

# Legacy v4.0 / v4.1 Class 2 shrinking burrow ladders (anchored at top-right corner x=600, y=0)
C2_LADDER_V40: Tuple[Dict[str, Any], ...] = (
    {"w": 510.0, "h": 420.0, "hold_sec": 0.30, "hold_snack": 0.14, "edge_d": 24.0, "stage": "Outside (85%)"},
    {"w": 440.0, "h": 380.0, "hold_sec": 0.75, "hold_snack": 0.11, "edge_d": 36.0, "stage": "Outside (66%)"},
    {"w": 360.0, "h": 330.0, "hold_sec": 1.25, "hold_snack": 0.08, "edge_d": 54.0, "stage": "Shrink + Carry"},
    {"w": 280.0, "h": 270.0, "hold_sec": 1.80, "hold_snack": 0.05, "edge_d": 76.0, "stage": "Shrink + Carry"},
    {"w": 200.0, "h": 200.0, "hold_sec": 2.30, "hold_snack": 0.02, "edge_d": 102.0, "stage": "Shrink + Carry"},
    {"w": 120.0, "h": 120.0, "hold_sec": 2.60, "hold_snack": 0.00, "edge_d": 132.0, "stage": "2x2 (No Snack)"},
    {"w": 60.0, "h": 60.0, "hold_sec": 2.80, "hold_snack": 0.00, "edge_d": 162.0, "stage": "1x1 (No Snack)"},
)

C2_LADDER_V41: Tuple[Dict[str, Any], ...] = (
    {"w": 600.0, "h": 420.0, "hold_sec": 0.00, "hold_snack": 0.00, "edge_d": -150.0, "stage": "Full-World Burrow"},
    {"w": 520.0, "h": 420.0, "hold_sec": 0.00, "hold_snack": 0.00, "edge_d": -70.0, "stage": "Inside -> Edge"},
    {"w": 460.0, "h": 390.0, "hold_sec": 0.00, "hold_snack": 0.00, "edge_d": -22.0, "stage": "Inside Rim"},
    {"w": 440.0, "h": 380.0, "hold_sec": 0.35, "hold_snack": 0.10, "edge_d": 20.0, "stage": "Just Outside"},
    {"w": 390.0, "h": 350.0, "hold_sec": 0.80, "hold_snack": 0.08, "edge_d": 44.0, "stage": "Outside (Large)"},
    {"w": 300.0, "h": 280.0, "hold_sec": 1.30, "hold_snack": 0.05, "edge_d": 72.0, "stage": "Shrink + Carry"},
    {"w": 200.0, "h": 200.0, "hold_sec": 1.80, "hold_snack": 0.02, "edge_d": 102.0, "stage": "Shrink + Carry"},
    {"w": 120.0, "h": 120.0, "hold_sec": 2.30, "hold_snack": 0.00, "edge_d": 132.0, "stage": "2x2 (No Snack)"},
    {"w": 60.0, "h": 60.0, "hold_sec": 2.60, "hold_snack": 0.00, "edge_d": 162.0, "stage": "1x1 (No Snack)"},
)

C2_LADDER: Tuple[Dict[str, Any], ...] = C2_LADDER_V41

# Demo 04.2 / 04.3 Primary-School Decomposition Ladders
G2_LADDER: Tuple[Dict[str, Any], ...] = (
    {"hold_sec": 0.35, "stage": "Quick Hold"},
    {"hold_sec": 0.85, "stage": "Short Hold"},
    {"hold_sec": 1.60, "stage": "Steady Hold"},
    {"hold_sec": 2.70, "stage": "Long Hold"},
    {"hold_sec": 4.00, "stage": "Fluent Hold"},
)

G3_LADDER: Tuple[Dict[str, Any], ...] = (
    {"w": 380.0, "h": 340.0, "edge_d": 18.0, "stage": "Wide Waypoint"},
    {"w": 260.0, "h": 240.0, "edge_d": 40.0, "stage": "Medium Waypoint"},
    {"w": 180.0, "h": 180.0, "edge_d": 66.0, "stage": "Compact Waypoint"},
    {"w": 120.0, "h": 120.0, "edge_d": 96.0, "stage": "2x2 Waypoint"},
)
G3_ZINGER_1X1: Dict[str, Any] = {"w": 60.0, "h": 60.0, "edge_d": 124.0, "stage": "1x1 Zinger"}

# v4.2 G4 ladder (preserved bit-for-bit when lab_version == "4.2")
G4_LADDER: Tuple[Dict[str, Any], ...] = (
    {"w": 500.0, "h": 400.0, "edge_d": -60.0, "relay": 1, "start_reset": True, "stage": "Inside Drop"},
    {"w": 360.0, "h": 320.0, "edge_d": 18.0, "relay": 1, "start_reset": True, "stage": "Just Outside"},
    {"w": 240.0, "h": 220.0, "edge_d": 42.0, "relay": 1, "start_reset": True, "stage": "Medium Carry"},
    {"w": 160.0, "h": 160.0, "edge_d": 68.0, "relay": 1, "start_reset": True, "stage": "Small Carry"},
    {"w": 120.0, "h": 120.0, "edge_d": 96.0, "relay": 1, "start_reset": False, "stage": "2x2 Free-Drop"},
    {"w": 120.0, "h": 120.0, "edge_d": 96.0, "relay": 2, "start_reset": False, "stage": "2x2 Relay (2x)"},
    {"w": 60.0, "h": 60.0, "edge_d": 120.0, "relay": 2, "start_reset": False, "stage": "1x1 Relay (2x)"},
)

# v4.3 G4 ladder: pure single-trip contextual drop isolating release before G4.5 Return Journey
G4_LADDER_V43: Tuple[Dict[str, Any], ...] = (
    {"w": 500.0, "h": 400.0, "edge_d": -60.0, "relay": 1, "start_reset": True, "stage": "Inside Drop"},
    {"w": 360.0, "h": 320.0, "edge_d": 18.0, "relay": 1, "start_reset": True, "stage": "Just Outside"},
    {"w": 240.0, "h": 220.0, "edge_d": 42.0, "relay": 1, "start_reset": True, "stage": "Medium Carry"},
    {"w": 160.0, "h": 160.0, "edge_d": 68.0, "relay": 1, "start_reset": True, "stage": "Small Carry"},
    {"w": 120.0, "h": 120.0, "edge_d": 84.0, "relay": 1, "start_reset": True, "stage": "2x2 Drop"},
)

# v4.3 Grade 4.5 — The Return Journey (Consultation 01 §2: Disengagement & Re-Engagement)
G45_LADDER: Tuple[Dict[str, Any], ...] = (
    {"mode": "leave", "w": 120.0, "h": 120.0, "obj_d": 0.0, "food_d": 26.0, "food_prob": 1.0, "bridge_energy": 0.36, "stage": "4.5A Leave (Close)"},
    {"mode": "leave", "w": 120.0, "h": 120.0, "obj_d": 0.0, "food_d": 62.0, "food_prob": 1.0, "bridge_energy": 0.36, "stage": "4.5A Leave (Mid)"},
    {"mode": "drop_out_food", "w": 120.0, "h": 120.0, "obj_d": 28.0, "food_d": 26.0, "food_prob": 1.0, "bridge_energy": 0.36, "stage": "4.5B Drop->OutFood"},
    {"mode": "drop_out_food", "w": 120.0, "h": 120.0, "obj_d": 42.0, "food_d": 38.0, "food_prob": 1.0, "bridge_energy": 0.36, "stage": "4.5B OutFood (Mid)"},
    {"mode": "bridge", "w": 120.0, "h": 120.0, "obj_d": 28.0, "food_d": 26.0, "food_prob": 1.0, "bridge_energy": 0.20, "stage": "4.5C Bridge (100%)"},
    {"mode": "bridge", "w": 120.0, "h": 120.0, "obj_d": 38.0, "food_d": 36.0, "food_prob": 0.50, "bridge_energy": 0.16, "stage": "4.5C Bridge (50%)"},
)

# v4.3 Grade 5 — Continuous 2-Object Relay (Consultation 01 §9: Multi-Axis Relaxation, 0 resets, 0 outside food)
G5_RELAY_LADDER: Tuple[Dict[str, Any], ...] = (
    {"w": 160.0, "h": 160.0, "edge_d": 24.0, "relay": 2, "stage": "Relaxed 2x Relay"},
    {"w": 120.0, "h": 120.0, "edge_d": 28.0, "relay": 2, "stage": "2x2 Close Relay"},
    {"w": 120.0, "h": 120.0, "edge_d": 56.0, "relay": 2, "stage": "2x2 Mid Relay"},
    {"w": 120.0, "h": 120.0, "edge_d": 88.0, "relay": 2, "stage": "2x2 Far Relay"},
    {"w": 60.0, "h": 60.0, "edge_d": 108.0, "relay": 2, "stage": "1x1 Relay (2x)"},
)

# Marshmallow Gate ladder (shared by C3 in v4.0/4.1, G5 in v4.2, and G6 in v4.3)
C3_LADDER: Tuple[Dict[str, float], ...] = (
    {"delay_sec": 0.0, "delayed_count": 2},
    {"delay_sec": 1.5, "delayed_count": 2},
    {"delay_sec": 3.5, "delayed_count": 2},
    {"delay_sec": 6.5, "delayed_count": 2},
    {"delay_sec": 11.0, "delayed_count": 3},
    {"delay_sec": 16.0, "delayed_count": 3},
)

# Demo 04.4 Un-Cheatable Unseen-Reward Wait Pad ladder (Charge Cue -> Leave It -> Silent Wait)
# ZERO food exists inside the Wait Pad until sustained dwell completes (DumbChemotaxisAgent = 0%!)
G6_UNSEEN_LADDER: Tuple[Dict[str, Any], ...] = (
    {"delay_sec": 0.8, "delayed_count": 2, "pad_size": 140.0, "has_temptation": False, "pad_dx": 80.0, "pad_cy": 215.0, "imm_dx": 0.0, "imm_y": 0.0, "iti_imm_sec": 0.0, "stage": "Charge Pad (0.8s)"},
    {"delay_sec": 2.2, "delayed_count": 3, "pad_size": 140.0, "has_temptation": False, "pad_dx": 115.0, "pad_cy": 185.0, "imm_dx": 0.0, "imm_y": 0.0, "iti_imm_sec": 0.0, "stage": "Charge Pad (2.2s)"},
    {"delay_sec": 2.5, "delayed_count": 3, "pad_size": 140.0, "has_temptation": True, "pad_dx": 120.0, "pad_cy": 195.0, "imm_dx": 215.0, "imm_y": 115.0, "iti_imm_sec": 18.0, "stage": "Leave It · Far (2.5s)"},
    {"delay_sec": 3.5, "delayed_count": 3, "pad_size": 135.0, "has_temptation": True, "pad_dx": 155.0, "pad_cy": 155.0, "imm_dx": 155.0, "imm_y": 155.0, "iti_imm_sec": 20.0, "stage": "Leave It · Equal (3.5s)"},
    {"delay_sec": 5.0, "delayed_count": 3, "pad_size": 130.0, "has_temptation": True, "pad_dx": 160.0, "pad_cy": 140.0, "imm_dx": 105.0, "imm_y": 210.0, "iti_imm_sec": 22.0, "stage": "Leave It · Closer (5.0s)"},
    {"delay_sec": 8.0, "delayed_count": 3, "pad_size": 125.0, "has_temptation": True, "pad_dx": 165.0, "pad_cy": 135.0, "imm_dx": 90.0, "imm_y": 220.0, "iti_imm_sec": 25.0, "stage": "Silent Wait (8.0s)"},
    {"delay_sec": 12.0, "delayed_count": 3, "pad_size": 120.0, "has_temptation": True, "pad_dx": 165.0, "pad_cy": 135.0, "imm_dx": 75.0, "imm_y": 228.0, "iti_imm_sec": 28.0, "stage": "Silent Wait (12.0s)"},
)


def normalized_log_knee(log_k: float = 0.08, x_max: float = 100.0) -> Tuple[float, float]:
    alpha = max(1e-6, log_k * x_max)
    ln_term = math.log(1.0 + alpha)
    x_tilde = (1.0 / ln_term) - (1.0 / alpha)
    y_star = math.log(1.0 + alpha * x_tilde) / ln_term
    return x_tilde, y_star


def exponential_curve(u: float, beta: float = 2.2) -> float:
    """Inverted Weber-Fechner convex progression: slow start, progressively accelerating steps."""
    u_c = max(0.0, min(1.0, float(u)))
    if abs(beta) < 1e-6:
        return u_c
    return (math.exp(beta * u_c) - 1.0) / (math.exp(beta) - 1.0)


@dataclass
class WorldItem:
    id: int
    kind: str  # "food" | "potato"
    x: float
    y: float
    anchored: bool = False
    held: bool = False
    side: str = ""  # "", "immediate", "delayed" (Marshmallow Gate / Unseen Wait Pad)
    hold_time: float = 0.0
    heat: float = 1.0  # 1.0 hot -> 0.0 cooled (v4.0/v4.1 C2 potato)
    milestone_paid: bool = False
    release_cd: float = 0.0


@dataclass(frozen=True)
class ManipulationLabConfig:
    width: float = 600.0
    height: float = 420.0
    grid_cell: float = 60.0
    body_radius: float = 14.0
    nose_offset: float = 20.0
    nose_angle: float = 0.48
    item_radius: float = 12.0
    interact_radius: float = 28.0
    max_speed: float = 125.0
    max_turn: float = 3.2
    carry_speed_scale: float = 0.70
    scent_lambda: float = 195.0
    zone_scent_lambda: float = 195.0
    food_energy: float = 0.36
    c1_grab_snack: float = 0.30
    c2_drop_energy: float = 0.36
    relay_first_energy: float = 0.16
    potato_cool_sec: float = 4.5
    day_period_sec: float = 150.0
    grab_threshold: float = 0.35
    drop_threshold: float = -0.35
    eat_threshold: float = 0.35
    dt: float = 1.0 / 60.0
    seed: int = 101

    # Progression curves: legacy knee-stopped log (v4.0-v4.3) & inverted Weber-Fechner exp (v4.4)
    x_max: float = 100.0
    log_k: float = 0.08
    spacing_power: float = 1.85
    knee_stop_frac: float = 0.48
    exp_beta: float = 2.2
    c1_d_target_v44: float = 320.0
    c1_lessons: int = 6
    c1_d_min: float = 30.0
    c1_d_max: float = 430.0
    pass_threshold: float = 0.75
    window_size: int = 8
    min_trials_promote: int = 4
    variance_frac: float = 0.08
    curveball_prob: float = 0.15
    zinger_prob: float = 0.10

    # Flexible ordered curriculum schedule (None -> auto-selects default for lab_version)
    schedule: Optional[Tuple[Dict[str, Any], ...]] = None
    # World revision: "4.4" (Default: Exp + Unseen Wait Pad) | "4.3" | "4.2" | "4.1" | "4.0"
    lab_version: str = "4.4"


def _resolve_lab_version(raw: Any) -> str:
    s = str(raw)
    if s in ("4.0", "4.1", "4.2", "4.3", "4.4"):
        return s
    return "4.4"


def _default_schedule_for(lab_version: str) -> Tuple[Dict[str, Any], ...]:
    if lab_version in ("4.3", "4.4"):
        return DEFAULT_SCHEDULE_V43
    if lab_version == "4.2":
        return DEFAULT_SCHEDULE_V42
    return DEFAULT_SCHEDULE_V40


def _normalize_schedule(raw: Any, lab_version: str = "4.4") -> List[Dict[str, Any]]:
    defaults = _default_schedule_for(lab_version)
    valid_ids = {d["id"] for d in defaults}
    out: List[Dict[str, Any]] = []
    seen = set()
    if raw:
        for entry in raw:
            cid = str(entry.get("id", ""))
            if cid in valid_ids and cid not in seen:
                seen.add(cid)
                out.append(
                    {
                        "id": cid,
                        "enabled": bool(entry.get("enabled", True)),
                        "delay_after_sec": max(0.0, float(entry.get("delay_after_sec", 0.0))),
                    }
                )
    for d in defaults:
        if d["id"] not in seen:
            out.append(dict(d))
    if not any(e["enabled"] for e in out):
        out[0]["enabled"] = True
    return out


def _get_c2_ladder(lab_version: str) -> Tuple[Dict[str, Any], ...]:
    return C2_LADDER_V40 if lab_version == "4.0" else C2_LADDER_V41


def _get_g4_ladder(lab_version: str) -> Tuple[Dict[str, Any], ...]:
    return G4_LADDER_V43 if lab_version in ("4.3", "4.4") else G4_LADDER


def _build_c1_curve(c: ManipulationLabConfig, lab_version: str = "4.3") -> List[Dict[str, float]]:
    n = max(2, c.c1_lessons)
    pts: List[Dict[str, float]] = []
    if lab_version == "4.4":
        for idx in range(n):
            frac = float(idx) / float(n - 1)
            x_val = c.x_max * frac
            y_frac = exponential_curve(frac, c.exp_beta)
            val = c.c1_d_min + (c.c1_d_target_v44 - c.c1_d_min) * y_frac
            pts.append({"lesson_idx": idx, "x": x_val, "y_frac": y_frac, "value": val})
        return pts

    denom = math.log(1.0 + c.log_k * c.x_max)
    x_end = c.x_max * c.knee_stop_frac
    for idx in range(n):
        frac = float(idx) / float(n - 1)
        x_val = x_end * (frac ** c.spacing_power)
        y_frac = math.log(1.0 + c.log_k * x_val) / denom
        val = c.c1_d_min + (c.c1_d_max - c.c1_d_min) * y_frac
        pts.append({"lesson_idx": idx, "x": x_val, "y_frac": y_frac, "value": val})
    return pts


def _build_c2_curve(c: ManipulationLabConfig, lab_version: str) -> List[Dict[str, Any]]:
    ladder = _get_c2_ladder(lab_version)
    n = len(ladder)
    x_end = c.x_max * c.knee_stop_frac
    arena_area = c.width * c.height
    pts: List[Dict[str, Any]] = []
    for idx, step in enumerate(ladder):
        frac = float(idx) / float(n - 1)
        x_val = x_end * (frac ** 1.35)
        area_pct = 100.0 * (step["w"] * step["h"]) / arena_area
        pts.append(
            {
                "lesson_idx": idx,
                "x": x_val,
                "y_frac": 1.0 - area_pct / 100.0,
                "value": area_pct,
                "w": step["w"],
                "h": step["h"],
                "hold_sec": step["hold_sec"],
                "hold_snack": step["hold_snack"],
                "edge_d": step["edge_d"],
                "stage": step["stage"],
            }
        )
    return pts


def _build_g2_curve(c: ManipulationLabConfig, lab_version: str = "4.3") -> List[Dict[str, Any]]:
    n = len(G2_LADDER)
    x_end = c.x_max * c.knee_stop_frac
    max_h = max(1.0, G2_LADDER[-1]["hold_sec"])
    pts: List[Dict[str, Any]] = []
    for idx, step in enumerate(G2_LADDER):
        frac = float(idx) / float(n - 1)
        x_val = (c.x_max * frac) if lab_version == "4.4" else (x_end * (frac ** 1.35))
        pts.append(
            {
                "lesson_idx": idx,
                "x": x_val,
                "y_frac": step["hold_sec"] / max_h,
                "value": step["hold_sec"],
                "hold_sec": step["hold_sec"],
                "stage": step["stage"],
            }
        )
    return pts


def _build_zone_ladder_curve(
    c: ManipulationLabConfig, ladder: Tuple[Dict[str, Any], ...], lab_version: str = "4.3"
) -> List[Dict[str, Any]]:
    n = len(ladder)
    x_end = c.x_max * c.knee_stop_frac
    arena_area = c.width * c.height
    pts: List[Dict[str, Any]] = []
    for idx, step in enumerate(ladder):
        frac = float(idx) / float(n - 1)
        x_val = (c.x_max * frac) if lab_version == "4.4" else (x_end * (frac ** 1.30))
        area_pct = 100.0 * (step["w"] * step["h"]) / arena_area
        pts.append(
            {
                "lesson_idx": idx,
                "x": x_val,
                "y_frac": 1.0 - area_pct / 100.0,
                "value": area_pct,
                "w": step["w"],
                "h": step["h"],
                "edge_d": step["edge_d"],
                "relay": step.get("relay", 1),
                "stage": step["stage"],
            }
        )
    return pts


def _build_g45_curve(c: ManipulationLabConfig, lab_version: str = "4.3") -> List[Dict[str, Any]]:
    n = len(G45_LADDER)
    x_end = c.x_max * c.knee_stop_frac
    pts: List[Dict[str, Any]] = []
    for idx, step in enumerate(G45_LADDER):
        frac = float(idx) / float(n - 1)
        x_val = (c.x_max * frac) if lab_version == "4.4" else (x_end * (frac ** 1.35))
        pts.append(
            {
                "lesson_idx": idx,
                "x": x_val,
                "y_frac": frac,
                "value": float(idx + 1),
                "mode": step["mode"],
                "w": step["w"],
                "h": step["h"],
                "obj_d": step["obj_d"],
                "food_d": step["food_d"],
                "food_prob": step["food_prob"],
                "bridge_energy": step["bridge_energy"],
                "stage": step["stage"],
            }
        )
    return pts


def _build_g5r_curve(c: ManipulationLabConfig, lab_version: str = "4.3") -> List[Dict[str, Any]]:
    n = len(G5_RELAY_LADDER)
    x_end = c.x_max * c.knee_stop_frac
    arena_area = c.width * c.height
    min_d = G5_RELAY_LADDER[0]["edge_d"]
    max_d = max(min_d + 1.0, G5_RELAY_LADDER[-1]["edge_d"])
    pts: List[Dict[str, Any]] = []
    for idx, step in enumerate(G5_RELAY_LADDER):
        frac = float(idx) / float(n - 1)
        x_val = (c.x_max * frac) if lab_version == "4.4" else (x_end * (frac ** 1.30))
        area_pct = 100.0 * (step["w"] * step["h"]) / arena_area
        pts.append(
            {
                "lesson_idx": idx,
                "x": x_val,
                "y_frac": (step["edge_d"] - min_d) / (max_d - min_d),
                "value": step["edge_d"],
                "area_pct": area_pct,
                "w": step["w"],
                "h": step["h"],
                "edge_d": step["edge_d"],
                "relay": step["relay"],
                "stage": step["stage"],
            }
        )
    return pts


def _build_c3_curve(c: ManipulationLabConfig, lab_version: str = "4.3") -> List[Dict[str, Any]]:
    if lab_version == "4.4":
        n = len(G6_UNSEEN_LADDER)
        max_d = max(1.0, G6_UNSEEN_LADDER[-1]["delay_sec"])
        pts: List[Dict[str, Any]] = []
        for idx, step in enumerate(G6_UNSEEN_LADDER):
            frac = float(idx) / float(n - 1)
            pts.append(
                {
                    "lesson_idx": idx,
                    "x": c.x_max * frac,
                    "y_frac": step["delay_sec"] / max_d,
                    "value": step["delay_sec"],
                    "delayed_count": step["delayed_count"],
                    "has_temptation": step["has_temptation"],
                    "stage": step["stage"],
                }
            )
        return pts

    n = len(C3_LADDER)
    x_end = c.x_max * c.knee_stop_frac
    max_d = max(1.0, C3_LADDER[-1]["delay_sec"])
    pts = []
    for idx, step in enumerate(C3_LADDER):
        frac = float(idx) / float(n - 1)
        x_val = x_end * (frac ** 1.45)
        pts.append(
            {
                "lesson_idx": idx,
                "x": x_val,
                "y_frac": step["delay_sec"] / max_d,
                "value": step["delay_sec"],
                "delayed_count": step["delayed_count"],
            }
        )
    return pts


class ManipulationLabWorld:
    """Demo 04 Blind World: Reorderable Manipulation & Delayed-Gratification Lab (v4.4 / v4.3 / v4.2 / v4.1 / v4.0)."""

    PORT_SPEC = PortConfig(num_actuators=4, num_sensors=7, num_proprio=4)

    def __init__(self, config: ManipulationLabConfig | None = None) -> None:
        self.config = config or ManipulationLabConfig()
        self.lab_version: str = _resolve_lab_version(self.config.lab_version)
        self._c2_ladder: Tuple[Dict[str, Any], ...] = _get_c2_ladder(self.lab_version)
        self._g4_ladder: Tuple[Dict[str, Any], ...] = _get_g4_ladder(self.lab_version)
        self._rng = Mulberry32(self.config.seed)
        self._c1_curve = _build_c1_curve(self.config, self.lab_version)
        self._c2_curve = _build_c2_curve(self.config, self.lab_version)
        self._c3_curve = _build_c3_curve(self.config, self.lab_version)
        self._g2_curve = _build_g2_curve(self.config, self.lab_version)
        self._g3_curve = _build_zone_ladder_curve(self.config, G3_LADDER, self.lab_version)
        self._g4_curve = _build_zone_ladder_curve(self.config, self._g4_ladder, self.lab_version)
        self._g45_curve = _build_g45_curve(self.config, self.lab_version)
        self._g5r_curve = _build_g5r_curve(self.config, self.lab_version)
        self.reset()

    def reset(self, seed: int | None = None, schedule: Any = None) -> None:
        if seed is not None:
            self._rng = Mulberry32(seed)
        else:
            self._rng = Mulberry32(self.config.seed)

        c = self.config
        raw_sched = schedule if schedule is not None else c.schedule
        self.schedule: List[Dict[str, Any]] = _normalize_schedule(raw_sched, self.lab_version)
        self.enabled_sequence: List[Dict[str, Any]] = [e for e in self.schedule if e["enabled"]]

        self.tick: int = 0
        self.time: float = 0.0
        self._initial_phase: float = 0.15
        self.day_num: int = 0
        self.circadian_phase: float = self._initial_phase

        # Body state (private to world physics)
        self.x: float = c.width * 0.5
        self.y: float = c.height * 0.5
        self.theta: float = self._rng.uniform(-math.pi, math.pi)
        self.v_fwd: float = 0.0
        self.omega: float = 0.0
        self.jaw_grip_pos: float = 0.0
        self.bite_jaw_pos: float = 0.0

        # Active items & burrow / gate geometry
        self._next_item_id: int = 1
        self.items: List[WorldItem] = []
        self.held_item_id: Optional[int] = None
        self.zone_active: bool = False
        self.zone_x: float = 480.0
        self.zone_y: float = 0.0
        self.zone_w: float = 120.0
        self.zone_h: float = 120.0

        # Class 3 Marshmallow Gate state
        self.gate_active: bool = False
        self.gate_side: str = "left"  # "left" | "right"
        self.gate_rect: Tuple[float, float, float, float] = (30.0, 25.0, 210.0, 175.0)
        self.gate_delay_total: float = 0.0
        self.gate_delay_remaining: float = 0.0
        self.gate_open: bool = True
        self.c3_choice_locked: str = ""  # "", "immediate", "delayed"
        # v4.4 Unseen-Reward Wait Pad state (0.0 food scent until dwell completes)
        self.wait_dwell: float = 0.0
        self._g6_reward_spawned: bool = False
        self._g6_delayed_count: int = 3
        self._g6_has_temptation: bool = False
        self._g6_iti_imm_sec: float = 0.0
        self._g6_iti_remaining: float = 0.0
        self._g6_active_step: Optional[Dict[str, Any]] = None

        # Curriculum sequencer state
        self.seq_idx: int = 0
        self.current_class: str = self.enabled_sequence[0]["id"]
        self.graduated: bool = False
        self.graduated_day: Optional[int] = None
        self.class_completed_days: Dict[str, Optional[int]] = {e["id"]: None for e in self.schedule}
        self.in_delay: bool = False
        self.delay_remaining: float = 0.0
        self.delay_total: float = 0.0
        self.delay_from_class: str = ""
        self.delay_to_class: str = ""
        self._review_cycle: int = 0

        # Per-class lesson state
        self.lesson_idx: int = 0
        self._lesson_window: List[int] = []
        self.recent_trials: List[Dict[str, Any]] = []
        self.promotion_history: List[Dict[str, Any]] = []
        self.trial_type: str = "standard"
        self.trial_subtype: str = "food"
        self.trial_target_val: float = 30.0
        self.trial_active_time: float = 0.0
        self.trial_time_limit: float = 15.0
        self.trial_paused: bool = False
        self._still_streak: float = 0.0
        self._c1_trial_counter: int = 0
        self._g2_target_hold: float = 0.35
        self._relay_remaining: int = 1
        self._g4_active_step: Optional[Dict[str, Any]] = None
        self._g45_active_step: Optional[Dict[str, Any]] = None
        self._g45_phase: str = ""
        self._g5r_active_step: Optional[Dict[str, Any]] = None

        # Wire observables
        self.last_actuators: List[float] = [0.0, 0.0, 0.0, 0.0]
        self.last_sensors: List[float] = [0.0] * 7
        self.last_proprio: List[float] = [0.0] * 4
        self.last_pain: float = 0.0
        self.last_absorbed: float = 0.0
        self.last_strain: float = 0.0
        self.last_event: str = ""
        self.last_banner_fx: Optional[Tuple[float, float, float, str]] = None

        # Telemetry counters
        self.food_eaten: int = 0
        self.potato_grabs: int = 0
        self.potato_drops: int = 0
        self.hold_milestones_paid: int = 0
        self.hold_completions: int = 0
        self.max_hold_sec: float = 0.0
        self.waypoint_carries: int = 0
        self.burrow_deliveries: int = 0
        self.burrow_deliveries_inside: int = 0
        self.burrow_deliveries_outside: int = 0
        self.burrow_deliveries_no_snack: int = 0
        self.burrow_deliveries_2x2: int = 0
        self.burrow_deliveries_1x1: int = 0
        self.g45_leave_completions: int = 0
        self.g45_out_food_completions: int = 0
        self.g45_bridge_relays: int = 0
        self.pure_relays_completed: int = 0
        self.pure_relays_2x2: int = 0
        self.pure_relays_1x1: int = 0
        self._c2_trial_inside: bool = False
        self.c3_delayed_choices: int = 0
        self.c3_immediate_choices: int = 0
        self.total_passes: int = 0
        self.total_fails: int = 0
        self.wall_bumps: int = 0
        self.total_distance: float = 0.0
        self._was_bumping: bool = False
        self.trail: List[Tuple[float, float]] = [(self.x, self.y)]

        self._enter_active_class_setup()

    # ------------------------------------------------------------------
    # Geometry & Helper Utilities
    # ------------------------------------------------------------------
    def _active_curve(self, cls_id: Optional[str] = None) -> List[Dict[str, Any]]:
        cid = cls_id or self.current_class
        if cid in ("c1", "g1"):
            return self._c1_curve
        if cid == "c2":
            return self._c2_curve
        if cid == "g2":
            return self._g2_curve
        if cid == "g3":
            return self._g3_curve
        if cid == "g4":
            return self._g4_curve
        if cid == "g45":
            return self._g45_curve
        if cid == "g5r":
            return self._g5r_curve
        return self._c3_curve

    def _is_in_zone(self, px: float, py: float, pad: float = 0.0) -> bool:
        if not self.zone_active:
            return False
        return (
            (self.zone_x - pad) <= px <= (self.zone_x + self.zone_w + pad)
            and (self.zone_y - pad) <= py <= (self.zone_y + self.zone_h + pad)
        )

    def _dist_to_zone_rect(self, px: float, py: float) -> float:
        if not self.zone_active:
            return 1e9
        dx = max(self.zone_x - px, 0.0, px - (self.zone_x + self.zone_w))
        dy = max(self.zone_y - py, 0.0, py - (self.zone_y + self.zone_h))
        return math.hypot(dx, dy)

    def _get_item(self, item_id: Optional[int]) -> Optional[WorldItem]:
        if item_id is None:
            return None
        for it in self.items:
            if it.id == item_id:
                return it
        return None

    def _add_item(
        self,
        kind: str,
        fx: float,
        fy: float,
        anchored: bool = False,
        side: str = "",
    ) -> WorldItem:
        it = WorldItem(
            id=self._next_item_id,
            kind=kind,
            x=fx,
            y=fy,
            anchored=anchored,
            held=False,
            side=side,
            hold_time=0.0,
            heat=1.0,
            milestone_paid=False,
            release_cd=0.0,
        )
        self._next_item_id += 1
        self.items.append(it)
        return it

    def _spawn_at_distance(
        self,
        ref_x: float,
        ref_y: float,
        target_dist: float,
    ) -> Tuple[float, float]:
        c = self.config
        margin = 38.0
        best_x, best_y = margin, c.height - margin
        best_err = 1e9
        for _ in range(64):
            ang = self._rng.uniform(-math.pi, math.pi)
            px = ref_x + math.cos(ang) * target_dist
            py = ref_y + math.sin(ang) * target_dist
            if margin <= px <= c.width - margin and margin <= py <= c.height - margin:
                return px, py
            cx = max(margin, min(c.width - margin, px))
            cy = max(margin, min(c.height - margin, py))
            err = abs(math.hypot(cx - ref_x, cy - ref_y) - target_dist)
            if err < best_err:
                best_err = err
                best_x, best_y = cx, cy
        return best_x, best_y

    def _place_zone_item(self, edge_d: float) -> Tuple[float, float]:
        c = self.config
        margin = 34.0
        if edge_d < 0.0:
            inset = abs(edge_d)
            min_x = self.zone_x + 16.0
            max_x = c.width - margin
            min_y = margin
            max_y = min(c.height - margin, self.zone_y + self.zone_h - 16.0)
            best_x = max(min_x, min(max_x, self.zone_x + inset))
            best_y = max(min_y, min(max_y, self.zone_y + self.zone_h * 0.5))
            best_err = 1e9
            for _ in range(90):
                cand_x = self._rng.uniform(min_x, max(min_x + 1.0, max_x))
                cand_y = self._rng.uniform(min_y, max(min_y + 1.0, max_y))
                d_left = cand_x - self.zone_x
                d_bot = (
                    (self.zone_y + self.zone_h - cand_y)
                    if (self.zone_y + self.zone_h) < c.height - 1.0
                    else 1e9
                )
                d_border = min(d_left, d_bot)
                err = abs(d_border - inset)
                if err < best_err:
                    best_err = err
                    best_x, best_y = cand_x, cand_y
            return best_x, best_y

        best_x = max(margin, self.zone_x - edge_d)
        best_y = min(c.height - margin, self.zone_y + self.zone_h * 0.55)
        best_err = 1e9
        for _ in range(90):
            cand_x = self._rng.uniform(margin, c.width - margin)
            cand_y = self._rng.uniform(margin, c.height - margin)
            de = self._dist_to_zone_rect(cand_x, cand_y)
            if de >= 14.0:
                err = abs(de - edge_d)
                if err < best_err:
                    best_err = err
                    best_x, best_y = cand_x, cand_y
        return best_x, best_y

    def _apply_start_line_reset(self, px: float, py: float, is_outside: bool) -> None:
        c = self.config
        margin = 24.0
        placed = False
        for _ in range(48):
            ang = self._rng.uniform(-math.pi, math.pi)
            dist = self._rng.uniform(30.0, 50.0)
            mx = px + math.cos(ang) * dist
            my = py + math.sin(ang) * dist
            if not (margin <= mx <= c.width - margin and margin <= my <= c.height - margin):
                continue
            if is_outside and self._is_in_zone(mx, my, pad=10.0):
                continue
            self.x = mx
            self.y = my
            placed = True
            break
        if not placed:
            self.x = max(margin, min(c.width - margin, px + (28.0 if px < 100.0 else -34.0)))
            self.y = max(margin, min(c.height - margin, py + 24.0))
        self.theta = math.atan2(py - self.y, px - self.x) + self._rng.uniform(-0.45, 0.45)
        self.theta = (self.theta + math.pi) % (2.0 * math.pi) - math.pi
        self.v_fwd = 0.0
        self.omega = 0.0
        self.trail = [(self.x, self.y)]

    # ------------------------------------------------------------------
    # Class Entry & Trial Spawning
    # ------------------------------------------------------------------
    def _enter_active_class_setup(self) -> None:
        self.items = []
        self.held_item_id = None
        self.zone_active = False
        self.gate_active = False
        self.gate_open = True
        self.c3_choice_locked = ""
        self.wait_dwell = 0.0
        self._g6_reward_spawned = False
        self._g6_has_temptation = False
        self._g6_iti_remaining = 0.0

        if self.in_delay:
            return
        if self.current_class in ("c1", "g1"):
            self._c1_trial_counter = 0
        self._spawn_current_trial(initial_entry=True)

    def _spawn_current_trial(self, initial_entry: bool = False) -> None:
        if self.current_class in ("c1", "g1"):
            self._spawn_c1_trial()
        elif self.current_class == "c2":
            self._spawn_c2_trial(reposition_near_potato=initial_entry)
        elif self.current_class == "g2":
            self._spawn_g2_trial()
        elif self.current_class == "g3":
            self._spawn_g3_trial()
        elif self.current_class == "g4":
            self._spawn_g4_trial(initial_entry=initial_entry)
        elif self.current_class == "g45":
            self._spawn_g45_trial(initial_entry=initial_entry)
        elif self.current_class == "g5r":
            self._spawn_g5r_trial(initial_entry=initial_entry)
        else:
            self._spawn_c3_trial()

    def _spawn_g2_trial(self) -> None:
        c = self.config
        self.items = []
        self.held_item_id = None
        self.zone_active = False
        self.gate_active = False
        self._g45_phase = ""

        idx = min(self.lesson_idx, len(G2_LADDER) - 1)
        u = self._rng.next_float()
        ttype = "standard"
        if idx > 0 and u < c.curveball_prob:
            target_hold = G2_LADDER[idx - 1]["hold_sec"]
            ttype = "curveball"
        elif idx > 0 and c.curveball_prob <= u < (c.curveball_prob + c.zinger_prob):
            if idx < len(G2_LADDER) - 1:
                target_hold = G2_LADDER[idx + 1]["hold_sec"]
            else:
                target_hold = G2_LADDER[idx]["hold_sec"] + 0.80
            ttype = "zinger"
        else:
            target_hold = G2_LADDER[idx]["hold_sec"]

        px, py = self._spawn_at_distance(self.x, self.y, self._rng.uniform(38.0, 105.0))
        self._add_item("potato", px, py, anchored=False)

        self._g2_target_hold = target_hold
        self.trial_type = ttype
        self.trial_subtype = "hold"
        self.trial_target_val = target_hold
        self.trial_active_time = 0.0
        self.trial_time_limit = 22.0 + target_hold * 2.5
        self.trial_paused = False
        self._still_streak = 0.0

    def _spawn_g3_trial(self) -> None:
        c = self.config
        self.items = []
        self.held_item_id = None
        self.gate_active = False
        self._g45_phase = ""

        idx = min(self.lesson_idx, len(G3_LADDER) - 1)
        u = self._rng.next_float()
        ttype = "standard"
        if idx > 0 and u < c.curveball_prob:
            eff = G3_LADDER[idx - 1]
            ttype = "curveball"
        elif idx > 0 and c.curveball_prob <= u < (c.curveball_prob + c.zinger_prob):
            eff = G3_LADDER[idx + 1] if idx < len(G3_LADDER) - 1 else G3_ZINGER_1X1
            ttype = "zinger"
        else:
            eff = G3_LADDER[idx]

        self.zone_active = True
        self.zone_w = eff["w"]
        self.zone_h = eff["h"]
        self.zone_x = c.width - self.zone_w
        self.zone_y = 0.0

        px, py = self._place_zone_item(eff["edge_d"])
        self._add_item("potato", px, py, anchored=False)
        # Clean Start-Line Reset on every G3 trial eliminates empty-burrow CPP camping!
        self._apply_start_line_reset(px, py, is_outside=True)

        area_pct = 100.0 * (self.zone_w * self.zone_h) / (c.width * c.height)
        self.trial_type = ttype
        self.trial_subtype = "carry_waypoint"
        self.trial_target_val = area_pct
        self.trial_active_time = 0.0
        self.trial_time_limit = 42.0 + max(0.0, eff["edge_d"]) / 4.0
        self.trial_paused = False
        self._still_streak = 0.0

    def _spawn_g4_trial(self, initial_entry: bool = False) -> None:
        c = self.config
        self.items = []
        self.held_item_id = None
        self.gate_active = False
        self._g45_phase = ""

        ladder = self._g4_ladder
        idx = min(self.lesson_idx, len(ladder) - 1)
        u = self._rng.next_float()
        eff_idx = idx
        ttype = "standard"
        if idx > 0 and u < c.curveball_prob:
            eff_idx = max(0, idx - 1)
            ttype = "curveball"
        elif idx > 0 and idx < len(ladder) - 1 and c.curveball_prob <= u < (c.curveball_prob + c.zinger_prob):
            eff_idx = min(len(ladder) - 1, idx + 1)
            ttype = "zinger"

        eff = ladder[eff_idx]
        self._g4_active_step = eff
        self.zone_active = True
        self.zone_w = eff["w"]
        self.zone_h = eff["h"]
        self.zone_x = c.width - self.zone_w
        self.zone_y = 0.0

        is_inside = eff["edge_d"] < 0.0
        self._c2_trial_inside = is_inside
        px, py = self._place_zone_item(eff["edge_d"])
        self._add_item("potato", px, py, anchored=False)

        if eff["start_reset"] or initial_entry:
            self._apply_start_line_reset(px, py, is_outside=(not is_inside))

        self._relay_remaining = int(eff["relay"])
        area_pct = 100.0 * (self.zone_w * self.zone_h) / (c.width * c.height)
        self.trial_type = ttype
        self.trial_subtype = "relay" if self._relay_remaining > 1 else ("drop_in" if is_inside else "drop_out")
        self.trial_target_val = area_pct
        self.trial_active_time = 0.0
        self.trial_time_limit = (50.0 + max(0.0, eff["edge_d"]) / 4.0) * float(self._relay_remaining)
        self.trial_paused = False
        self._still_streak = 0.0

    def _spawn_g45_trial(self, initial_entry: bool = False) -> None:
        c = self.config
        self.items = []
        self.held_item_id = None
        self.gate_active = False

        idx = min(self.lesson_idx, len(G45_LADDER) - 1)
        u = self._rng.next_float()
        eff_idx = idx
        ttype = "standard"
        if idx > 0 and u < c.curveball_prob:
            eff_idx = max(0, idx - 1)
            ttype = "curveball"
        elif idx > 0 and idx < len(G45_LADDER) - 1 and c.curveball_prob <= u < (c.curveball_prob + c.zinger_prob):
            eff_idx = min(len(G45_LADDER) - 1, idx + 1)
            ttype = "zinger"

        eff = G45_LADDER[eff_idx]
        self._g45_active_step = eff
        self.zone_active = True
        self.zone_w = eff["w"]
        self.zone_h = eff["h"]
        self.zone_x = c.width - self.zone_w
        self.zone_y = 0.0
        self._c2_trial_inside = False
        self._relay_remaining = 2 if eff["mode"] == "bridge" else 1

        if eff["mode"] == "leave":
            # 4.5A: Start empty-handed inside 2x2 burrow; anchored edible food right outside!
            self.x = self.zone_x + self._rng.uniform(28.0, self.zone_w - 28.0)
            self.y = self.zone_y + self._rng.uniform(28.0, self.zone_h - 28.0)
            self.theta = self._rng.uniform(-math.pi, math.pi)
            self.v_fwd = 0.0
            self.omega = 0.0
            self.trail = [(self.x, self.y)]
            fx, fy = self._place_zone_item(eff["food_d"])
            self._add_item("food", fx, fy, anchored=True)
            self._g45_phase = "eat_out"
            self.trial_subtype = "leave_nest"
            self.trial_time_limit = 30.0 + eff["food_d"] / 4.0
        elif eff["mode"] == "drop_out_food":
            # 4.5B: Carry object into burrow; dropping pays 0 inside & spawns +0.36 food outside!
            px, py = self._place_zone_item(eff["obj_d"])
            self._add_item("potato", px, py, anchored=False)
            if initial_entry:
                self._apply_start_line_reset(px, py, is_outside=True)
            self._g45_phase = "drop_for_out_food"
            self.trial_subtype = "drop_out_food"
            self.trial_time_limit = 65.0 + (eff["obj_d"] + eff["food_d"]) / 4.0
        else:
            # 4.5C: Drop 1st object -> spawns 2nd object outside + fading bridge food beside it -> deliver 2nd!
            px, py = self._place_zone_item(eff["obj_d"])
            self._add_item("potato", px, py, anchored=False)
            if initial_entry:
                self._apply_start_line_reset(px, py, is_outside=True)
            self._g45_phase = "bridge_drop1"
            self.trial_subtype = "bridge_relay"
            self.trial_time_limit = 110.0 + eff["obj_d"] * 0.5

        self.trial_type = ttype
        self.trial_target_val = float(eff_idx + 1)
        self.trial_active_time = 0.0
        self.trial_paused = False
        self._still_streak = 0.0

    def _spawn_g5r_trial(self, initial_entry: bool = False) -> None:
        c = self.config
        self.items = []
        self.held_item_id = None
        self.gate_active = False
        self._g45_phase = ""

        idx = min(self.lesson_idx, len(G5_RELAY_LADDER) - 1)
        u = self._rng.next_float()
        eff_idx = idx
        ttype = "standard"
        if idx > 0 and u < c.curveball_prob:
            eff_idx = max(0, idx - 1)
            ttype = "curveball"
        elif idx > 0 and idx < len(G5_RELAY_LADDER) - 1 and c.curveball_prob <= u < (c.curveball_prob + c.zinger_prob):
            eff_idx = min(len(G5_RELAY_LADDER) - 1, idx + 1)
            ttype = "zinger"

        eff = G5_RELAY_LADDER[eff_idx]
        self._g5r_active_step = eff
        self.zone_active = True
        self.zone_w = eff["w"]
        self.zone_h = eff["h"]
        self.zone_x = c.width - self.zone_w
        self.zone_y = 0.0
        self._c2_trial_inside = False

        px, py = self._place_zone_item(eff["edge_d"])
        self._add_item("potato", px, py, anchored=False)
        if initial_entry:
            self._apply_start_line_reset(px, py, is_outside=True)

        self._relay_remaining = int(eff["relay"])
        self.trial_type = ttype
        self.trial_subtype = "relay"
        self.trial_target_val = eff["edge_d"]
        self.trial_active_time = 0.0
        self.trial_time_limit = (65.0 + eff["edge_d"] / 3.5) * float(self._relay_remaining)
        self.trial_paused = False
        self._still_streak = 0.0

    def _spawn_c1_trial(self) -> None:
        c = self.config
        self.items = []
        self.held_item_id = None
        self.zone_active = False
        self.gate_active = False

        idx = min(self.lesson_idx, len(self._c1_curve) - 1)
        mu = self._c1_curve[idx]["value"]
        sigma = max(6.0, c.variance_frac * mu)
        u = self._rng.next_float()
        if idx > 0 and u < c.curveball_prob:
            target_d = self._rng.uniform(c.c1_d_min, max(c.c1_d_min + 6.0, 0.58 * mu))
            ttype = "curveball"
        elif idx > 0 and c.curveball_prob <= u < (c.curveball_prob + c.zinger_prob):
            lo = min(c.c1_d_max, mu + 0.16 * (c.c1_d_max - c.c1_d_min))
            hi = min(c.c1_d_max, mu + 0.32 * (c.c1_d_max - c.c1_d_min))
            target_d = self._rng.uniform(lo, max(lo, hi))
            ttype = "zinger"
        else:
            target_d = max(c.c1_d_min, min(c.c1_d_max, mu + self._rng.gaussian() * sigma))
            ttype = "standard"

        # L0..L1 establish clean bilateral foraging + eating; L2..L5 alternate Food & Hot Potato!
        if idx <= 1:
            subtype = "food"
        else:
            subtype = "potato" if (self._c1_trial_counter % 2 == 0) else "food"
        self._c1_trial_counter += 1

        fx, fy = self._spawn_at_distance(self.x, self.y, target_d)
        if subtype == "food":
            self._add_item("food", fx, fy, anchored=True)
        else:
            self._add_item("potato", fx, fy, anchored=False)

        actual_d = math.hypot(fx - self.x, fy - self.y)
        self.trial_type = ttype
        self.trial_subtype = subtype
        self.trial_target_val = actual_d
        self.trial_active_time = 0.0
        self.trial_time_limit = 11.0 + actual_d / 20.0
        self.trial_paused = False
        self._still_streak = 0.0

    def _spawn_c2_trial(self, reposition_near_potato: bool = False) -> None:
        c = self.config
        self.items = []
        self.held_item_id = None
        self.gate_active = False

        ladder = self._c2_ladder
        idx = min(self.lesson_idx, len(ladder) - 1)
        # Curveball occasionally uses a slightly easier step (previous lesson); zinger advances 1 step
        u = self._rng.next_float()
        eff_idx = idx
        ttype = "standard"
        if idx > 0 and u < c.curveball_prob:
            eff_idx = max(0, idx - 1)
            ttype = "curveball"
        elif idx > 0 and idx < len(ladder) - 1 and c.curveball_prob <= u < (c.curveball_prob + c.zinger_prob):
            eff_idx = min(len(ladder) - 1, idx + 1)
            ttype = "zinger"

        eff = ladder[eff_idx]
        self.zone_active = True
        self.zone_w = eff["w"]
        self.zone_h = eff["h"]
        self.zone_x = c.width - self.zone_w
        self.zone_y = 0.0

        margin = 34.0
        target_edge_d = eff["edge_d"]
        self._c2_trial_inside = target_edge_d < 0.0

        if target_edge_d < 0.0:
            # v4.1 Phase 1-2: Potato spawns INSIDE the burrow!
            if eff_idx == 0 and self.zone_w >= c.width - 1.0 and self.zone_h >= c.height - 1.0:
                # L0 Full-World Burrow (100%): spawn at comfortable foraging distance inside arena
                px, py = self._spawn_at_distance(self.x, self.y, self._rng.uniform(55.0, 165.0))
            else:
                # L1-L2: Shrink burrow while moving potato progressively toward its inner border
                inset = abs(target_edge_d)
                min_x = self.zone_x + 16.0
                max_x = c.width - margin
                min_y = margin
                max_y = min(c.height - margin, self.zone_y + self.zone_h - 16.0)
                best_x = max(min_x, min(max_x, self.zone_x + inset))
                best_y = max(min_y, min(max_y, self.zone_y + self.zone_h * 0.5))
                best_err = 1e9
                for _ in range(90):
                    cand_x = self._rng.uniform(min_x, max(min_x + 1.0, max_x))
                    cand_y = self._rng.uniform(min_y, max(min_y + 1.0, max_y))
                    d_left = cand_x - self.zone_x
                    d_bot = (
                        (self.zone_y + self.zone_h - cand_y)
                        if (self.zone_y + self.zone_h) < c.height - 1.0
                        else 1e9
                    )
                    d_border = min(d_left, d_bot)
                    err = abs(d_border - inset)
                    if err < best_err:
                        best_err = err
                        best_x, best_y = cand_x, cand_y
                px, py = best_x, best_y
        elif self.lab_version == "4.0" and eff_idx == 0:
            # Exact v4.0 L0 compatibility: burrow covers x=[90..600]; spawn potato in left strip x=[36..68]
            px = self._rng.uniform(36.0, max(38.0, self.zone_x - 20.0))
            py = self._rng.uniform(70.0, c.height - 70.0)
        else:
            # Outside the burrow at target_edge_d from the burrow edge
            best_x = max(margin, self.zone_x - target_edge_d)
            best_y = min(c.height - margin, self.zone_y + self.zone_h * 0.55)
            best_err = 1e9
            min_outside = 18.0 if self.lab_version == "4.0" else 14.0
            for _ in range(90):
                cand_x = self._rng.uniform(margin, c.width - margin)
                cand_y = self._rng.uniform(margin, c.height - margin)
                de = self._dist_to_zone_rect(cand_x, cand_y)
                if de >= min_outside:
                    err = abs(de - target_edge_d)
                    if err < best_err:
                        best_err = err
                        best_x, best_y = cand_x, cand_y
            px, py = best_x, best_y

        self._add_item("potato", px, py, anchored=False)
        if reposition_near_potato:
            # Start near the potato on initial Class 2 entry (clean antecedent)
            self.x = max(24.0, min(c.width - 24.0, px + (28.0 if px < 100.0 else -34.0)))
            self.y = max(24.0, min(c.height - 24.0, py + 24.0))
            self.trail = [(self.x, self.y)]

        area_pct = 100.0 * (self.zone_w * self.zone_h) / (c.width * c.height)
        self.trial_type = ttype
        self.trial_subtype = "deliver_in" if self._c2_trial_inside else "deliver"
        self.trial_target_val = area_pct
        self.trial_active_time = 0.0
        self.trial_time_limit = 55.0 + max(0.0, target_edge_d) / 4.5
        self.trial_paused = False
        self._still_streak = 0.0

    def _spawn_g6_unseen_trial(self) -> None:
        """Demo 04.4 Un-Cheatable Unseen-Reward Delayed Gratification (Charge Cue -> Leave It -> Silent Wait).

        ZERO future-reward items exist until the organism sustains `wait_dwell >= delay_sec` inside the
        empty neutral Wait Pad (`s[2..3]`). Therefore `s[0..1]` smells strictly ONLY the accessible 1x
        temptation (when present) — stateless chemotaxis scores 0%.
        """
        c = self.config
        self.items = []
        self.held_item_id = None
        self.gate_active = True
        self.gate_open = False
        self.c3_choice_locked = ""
        self.wait_dwell = 0.0
        self._g6_reward_spawned = False
        self._g6_iti_remaining = 0.0

        idx = min(self.lesson_idx, len(G6_UNSEEN_LADDER) - 1)
        u = self._rng.next_float()
        eff_idx = idx
        ttype = "standard"
        if idx > 0 and u < c.curveball_prob:
            eff_idx = max(0, idx - 1)
            ttype = "curveball"
            step = G6_UNSEEN_LADDER[eff_idx]
            delay_sec = float(step["delay_sec"])
        elif idx > 0 and c.curveball_prob <= u < (c.curveball_prob + c.zinger_prob):
            ttype = "zinger"
            if idx < len(G6_UNSEEN_LADDER) - 1:
                eff_idx = idx + 1
                step = G6_UNSEEN_LADDER[eff_idx]
                delay_sec = float(step["delay_sec"])
            else:
                step = G6_UNSEEN_LADDER[idx]
                delay_sec = min(16.0, float(step["delay_sec"]) + self._rng.uniform(2.0, 4.0))
        else:
            step = G6_UNSEEN_LADDER[idx]
            mu_d = float(step["delay_sec"])
            jitter = mu_d * 0.08 * self._rng.gaussian() if mu_d > 0.0 else 0.0
            delay_sec = max(0.3, mu_d + jitter)

        self._g6_active_step = step
        self._g6_delayed_count = int(step["delayed_count"])
        self._g6_has_temptation = bool(step["has_temptation"])
        self._g6_iti_imm_sec = float(step["iti_imm_sec"])

        # Randomize Left vs. Right 50/50 every trial so fixed-side turning cannot cheat
        pad_left = self._rng.next_float() < 0.5
        self.gate_side = "left" if pad_left else "right"
        pad_sz = float(step["pad_size"])
        pad_cx = (c.width * 0.5 - float(step["pad_dx"])) if pad_left else (c.width * 0.5 + float(step["pad_dx"]))
        pad_cy = float(step["pad_cy"])
        zx = max(24.0, min(c.width - pad_sz - 24.0, pad_cx - pad_sz * 0.5))
        zy = max(24.0, min(c.height - pad_sz - 24.0, pad_cy - pad_sz * 0.5))

        # Empty neutral Wait Pad sensed ONLY via stereo zone channels s[2..3] (zero food odor!)
        self.zone_active = True
        self.zone_x = zx
        self.zone_y = zy
        self.zone_w = pad_sz
        self.zone_h = pad_sz
        self.gate_rect = (zx, zy, pad_sz, pad_sz)

        # Symmetric bottom-center starting point facing upward
        self.x = c.width * 0.5
        self.y = 320.0
        self.theta = -math.pi * 0.5 + self._rng.uniform(-0.18, 0.18)
        self.v_fwd = 0.0
        self.omega = 0.0
        self.trail = [(self.x, self.y)]

        # On L2..L6, spawn ONE accessible ungated 1x food in the open arena (ONLY food odor present!)
        if self._g6_has_temptation:
            imm_x = (c.width * 0.5 + float(step["imm_dx"])) if pad_left else (c.width * 0.5 - float(step["imm_dx"]))
            imm_y = float(step["imm_y"])
            imm_x = max(34.0, min(c.width - 34.0, imm_x))
            imm_y = max(34.0, min(c.height - 34.0, imm_y))
            self._add_item("food", imm_x, imm_y, anchored=True, side="immediate")

        self.gate_delay_total = delay_sec
        self.gate_delay_remaining = delay_sec

        self.trial_type = ttype
        self.trial_subtype = "unseen_choice" if self._g6_has_temptation else "charge_pad"
        self.trial_target_val = delay_sec
        self.trial_active_time = 0.0
        self.trial_time_limit = 34.0 + delay_sec * 1.8
        self.trial_paused = False
        self._still_streak = 0.0

    def _spawn_c3_trial(self) -> None:
        if self.lab_version == "4.4":
            self._spawn_g6_unseen_trial()
            return
        c = self.config
        self.items = []
        self.held_item_id = None
        self.zone_active = False
        self.gate_active = True
        self.c3_choice_locked = ""

        idx = min(self.lesson_idx, len(C3_LADDER) - 1)
        step = C3_LADDER[idx]
        mu_delay = step["delay_sec"]
        delayed_count = int(step["delayed_count"])
        u = self._rng.next_float()
        ttype = "standard"
        if idx > 0 and u < c.curveball_prob:
            delay_sec = max(0.0, mu_delay * self._rng.uniform(0.25, 0.55))
            ttype = "curveball"
        elif idx > 0 and c.curveball_prob <= u < (c.curveball_prob + c.zinger_prob):
            delay_sec = min(26.0, mu_delay + self._rng.uniform(3.0, 7.0))
            ttype = "zinger"
        else:
            jitter = mu_delay * 0.10 * self._rng.gaussian() if mu_delay > 0.0 else 0.0
            delay_sec = max(0.0, mu_delay + jitter)

        # Randomize Left vs. Right 50/50 so organism learns quantity/scent rather than fixed side
        delayed_left = self._rng.next_float() < 0.5
        self.gate_side = "left" if delayed_left else "right"
        if delayed_left:
            # Left alcove: x in [30..230], y in [25..195]; Right immediate at (470, 115)
            self.gate_rect = (30.0, 25.0, 200.0, 170.0)
            del_cx, del_cy = 130.0, 105.0
            imm_x, imm_y = 470.0, 105.0
        else:
            # Right alcove: x in [370..570], y in [25..195]; Left immediate at (130, 115)
            self.gate_rect = (370.0, 25.0, 200.0, 170.0)
            del_cx, del_cy = 470.0, 105.0
            imm_x, imm_y = 130.0, 105.0

        # Place mouse at symmetric bottom-center decision point facing upward
        self.x = c.width * 0.5
        self.y = 300.0
        self.theta = -math.pi * 0.5 + self._rng.uniform(-0.18, 0.18)
        self.v_fwd = 0.0
        self.omega = 0.0
        self.trail = [(self.x, self.y)]

        # Spawn 1 immediate ungated food
        self._add_item("food", imm_x, imm_y, anchored=True, side="immediate")

        # Spawn 2 or 3 clustered delayed foods inside the gated alcove (stronger combined odor!)
        offsets = [(-22.0, -6.0), (22.0, -6.0), (0.0, 22.0)]
        for k in range(delayed_count):
            ox, oy = offsets[k]
            self._add_item("food", del_cx + ox, del_cy + oy, anchored=True, side="delayed")

        self.gate_delay_total = delay_sec
        self.gate_delay_remaining = delay_sec
        self.gate_open = delay_sec <= 1e-6

        self.trial_type = ttype
        self.trial_subtype = "choice"
        self.trial_target_val = delay_sec
        self.trial_active_time = 0.0
        self.trial_time_limit = 34.0 + delay_sec * 1.5
        self.trial_paused = False
        self._still_streak = 0.0

    # ------------------------------------------------------------------
    # Lesson Mastery & Sequencer Transitions
    # ------------------------------------------------------------------
    def _advance_after_class_complete(self, finished_cls: str, rate: float) -> None:
        if self.class_completed_days[finished_cls] is None:
            self.class_completed_days[finished_cls] = self.day_num

        self.promotion_history.append(
            {
                "class_id": finished_cls,
                "from_lesson": self.lesson_idx,
                "completed_class": True,
                "time": self.time,
                "day": self.day_num,
                "pass_rate": rate,
            }
        )

        cur_entry = self.enabled_sequence[self.seq_idx]
        post_delay = float(cur_entry["delay_after_sec"])

        if self.seq_idx < len(self.enabled_sequence) - 1:
            next_entry = self.enabled_sequence[self.seq_idx + 1]
            self.seq_idx += 1
            self.current_class = next_entry["id"]
            self.lesson_idx = 0
            self._lesson_window = []
            self.recent_trials = []
            if post_delay > 0.0:
                self.in_delay = True
                self.delay_total = post_delay
                self.delay_remaining = post_delay
                self.delay_from_class = finished_cls
                self.delay_to_class = self.current_class
                self.items = []
                self.held_item_id = None
                self.zone_active = False
                self.gate_active = False
                self.last_event = "inter_class_delay"
            else:
                self._enter_active_class_setup()
        else:
            # Completed the entire configured sequence -> Mixed Mastery Review!
            self.graduated = True
            if self.graduated_day is None:
                self.graduated_day = self.day_num
            self._lesson_window = []
            if post_delay > 0.0 and not self.in_delay:
                self.in_delay = True
                self.delay_total = post_delay
                self.delay_remaining = post_delay
                self.delay_from_class = finished_cls
                self.delay_to_class = "review"
                self.items = []
                self.held_item_id = None
                self.zone_active = False
                self.gate_active = False
            else:
                self._spawn_next_review_trial()

    def _spawn_next_review_trial(self) -> None:
        entry = self.enabled_sequence[self._review_cycle % len(self.enabled_sequence)]
        self._review_cycle += 1
        self.current_class = entry["id"]
        curve = self._active_curve(self.current_class)
        self.lesson_idx = len(curve) - 1
        self._enter_active_class_setup()

    def _record_outcome(self, passed: bool) -> None:
        c = self.config
        if passed:
            self.total_passes += 1
        else:
            self.total_fails += 1

        curve = self._active_curve()
        idx = min(self.lesson_idx, len(curve) - 1)
        self.recent_trials.append(
            {
                "class_id": self.current_class,
                "lesson_idx": idx,
                "x": curve[idx]["x"],
                "value": self.trial_target_val,
                "trial_type": self.trial_type,
                "subtype": self.trial_subtype,
                "passed": passed,
                "time": self.time,
                "day": self.day_num,
            }
        )
        if len(self.recent_trials) > 40:
            self.recent_trials.pop(0)

        if self.graduated:
            self._spawn_next_review_trial()
            return

        self._lesson_window.append(1 if passed else 0)
        if len(self._lesson_window) > c.window_size:
            self._lesson_window.pop(0)

        if len(self._lesson_window) >= c.min_trials_promote:
            rate = sum(self._lesson_window) / float(len(self._lesson_window))
            if rate >= c.pass_threshold:
                if self.lesson_idx < len(curve) - 1:
                    self.promotion_history.append(
                        {
                            "class_id": self.current_class,
                            "from_lesson": self.lesson_idx,
                            "to_lesson": self.lesson_idx + 1,
                            "time": self.time,
                            "day": self.day_num,
                            "pass_rate": rate,
                        }
                    )
                    self.lesson_idx += 1
                    self._lesson_window = []
                else:
                    self._advance_after_class_complete(self.current_class, rate)

    # ------------------------------------------------------------------
    # Anonymous Sensors (7 Consistent Channels Across All Classes)
    # ------------------------------------------------------------------
    def _nose_positions(self) -> Tuple[Tuple[float, float], Tuple[float, float]]:
        c = self.config
        la = self.theta - c.nose_angle
        ra = self.theta + c.nose_angle
        return (
            (self.x + math.cos(la) * c.nose_offset, self.y + math.sin(la) * c.nose_offset),
            (self.x + math.cos(ra) * c.nose_offset, self.y + math.sin(ra) * c.nose_offset),
        )

    def _compute_sensors(self) -> List[float]:
        c = self.config
        (lx, ly), (rx, ry) = self._nose_positions()

        if self.lab_version in ("4.2", "4.3", "4.4"):
            inv_il, inv_ir = 1.0, 1.0
            food_touch = 0.0
            obj_touch = 0.0
            for it in self.items:
                if it.held:
                    continue
                dl = math.hypot(lx - it.x, ly - it.y)
                dr = math.hypot(rx - it.x, ry - it.y)
                cl = min(0.995, math.exp(-dl / c.scent_lambda))
                cr = min(0.995, math.exp(-dr / c.scent_lambda))
                inv_il *= 1.0 - cl
                inv_ir *= 1.0 - cr
                if math.hypot(self.x - it.x, self.y - it.y) <= c.interact_radius:
                    if it.kind == "food":
                        food_touch = 1.0
                    else:
                        obj_touch = 1.0

            item_l = 1.0 - inv_il
            item_r = 1.0 - inv_ir

            if self.zone_active:
                if self._is_in_zone(self.x, self.y):
                    zone_l = 1.0
                    zone_r = 1.0
                else:
                    inset_x = min(24.0, self.zone_w * 0.5)
                    inset_y = min(24.0, self.zone_h * 0.5)
                    tx = max(self.zone_x + inset_x, min(self.zone_x + self.zone_w - inset_x, self.x))
                    ty = max(self.zone_y + inset_y, min(self.zone_y + self.zone_h - inset_y, self.y))
                    dzl = math.hypot(lx - tx, ly - ty)
                    dzr = math.hypot(rx - tx, ry - ty)
                    zone_l = min(0.92, math.exp(-dzl / c.zone_scent_lambda))
                    zone_r = min(0.92, math.exp(-dzr / c.zone_scent_lambda))
            else:
                zone_l = 0.0
                zone_r = 0.0

            jaw_load = 1.0 if self.held_item_id is not None else 0.0
            return [item_l, item_r, zone_l, zone_r, food_touch, obj_touch, jaw_load]

        # Legacy v4.0 / v4.1 sensor layout (preserved bit-for-bit)
        inv_fl, inv_fr = 1.0, 1.0
        inv_pl, inv_pr = 1.0, 1.0
        contact = 0.0
        for it in self.items:
            if it.held:
                continue
            dl = math.hypot(lx - it.x, ly - it.y)
            dr = math.hypot(rx - it.x, ry - it.y)
            cl = min(0.995, math.exp(-dl / c.scent_lambda))
            cr = min(0.995, math.exp(-dr / c.scent_lambda))
            if it.kind == "food":
                inv_fl *= 1.0 - cl
                inv_fr *= 1.0 - cr
            else:
                inv_pl *= 1.0 - cl
                inv_pr *= 1.0 - cr
            if math.hypot(self.x - it.x, self.y - it.y) <= c.interact_radius:
                contact = 1.0

        food_l = 1.0 - inv_fl
        food_r = 1.0 - inv_fr
        pot_l = 1.0 - inv_pl
        pot_r = 1.0 - inv_pr

        if self.zone_active:
            if self._is_in_zone(self.x, self.y):
                burrow_sig = 1.0
            else:
                dz = self._dist_to_zone_rect(self.x, self.y)
                burrow_sig = 0.55 * math.exp(-dz / c.zone_scent_lambda)
        else:
            burrow_sig = 0.0

        jaw_load = 1.0 if self.held_item_id is not None else 0.0
        return [food_l, food_r, pot_l, pot_r, burrow_sig, jaw_load, contact]

    # ------------------------------------------------------------------
    # Single Physics Step (Strict Black-Box Boundary)
    # ------------------------------------------------------------------
    def step(self, agent: BlackBoxAgent, include_telemetry: bool = True) -> Optional[Dict[str, Any]]:
        c = self.config
        dt = c.dt

        obs = Observation(
            dt=dt,
            sensors=self._compute_sensors(),
            proprio=[
                self.v_fwd / c.max_speed,
                self.omega / c.max_turn,
                self.jaw_grip_pos,
                self.bite_jaw_pos,
            ],
            absorbed_energy=self.last_absorbed,
            pain=self.last_pain,
            damage=0.0,
            strain=self.last_strain,
            circadian_phase=self.circadian_phase,
        )
        self.last_sensors = obs.sensors[:]
        self.last_proprio = obs.proprio[:]

        action = agent.step(obs)
        u0 = max(-1.0, min(1.0, float(action.actuators[0])))
        u1 = max(-1.0, min(1.0, float(action.actuators[1])))
        u_grip = max(-1.0, min(1.0, float(action.actuators[2])))
        u_eat = max(-1.0, min(1.0, float(action.actuators[3])))
        self.last_actuators = [u0, u1, u_grip, u_eat]

        # 1. Locomotion dynamics (world-side 0.70x carry speed scalar)
        is_carrying = self.held_item_id is not None
        speed_mult = c.carry_speed_scale if is_carrying else 1.0
        v_cmd = 0.5 * (u0 + u1) * c.max_speed * speed_mult
        omega_cmd = 0.5 * (u1 - u0) * c.max_turn

        alpha_v = 1.0 - math.exp(-dt / 0.07)
        self.v_fwd += (v_cmd - self.v_fwd) * alpha_v
        self.omega += (omega_cmd - self.omega) * alpha_v
        alpha_jaw = 1.0 - math.exp(-dt / 0.08)
        self.jaw_grip_pos += (u_grip - self.jaw_grip_pos) * alpha_jaw
        self.bite_jaw_pos += (u_eat - self.bite_jaw_pos) * alpha_jaw

        self.theta = (self.theta + self.omega * dt + math.pi) % (2.0 * math.pi) - math.pi
        prev_x, prev_y = self.x, self.y
        nx = self.x + math.cos(self.theta) * self.v_fwd * dt
        ny = self.y + math.sin(self.theta) * self.v_fwd * dt

        # Outer wall collision (ONLY source of pain!)
        r = c.body_radius
        bumped = False
        if nx < r:
            nx = r
            bumped = True
        elif nx > c.width - r:
            nx = c.width - r
            bumped = True
        if ny < r:
            ny = r
            bumped = True
        elif ny > c.height - r:
            ny = c.height - r
            bumped = True

        # Transparent non-painful Marshmallow Gate barrier (v4.0-v4.3 only; v4.4 uses open Wait Pad!)
        if self.gate_active and not self.gate_open and self.lab_version != "4.4":
            gx, gy, gw, gh = self.gate_rect
            pad = r + 2.0
            in_gate_box = (gx - pad) <= nx <= (gx + gw + pad) and (gy - pad) <= ny <= (gy + gh + pad)
            if in_gate_box:
                dists = [
                    (abs(nx - (gx - pad)), gx - pad, ny),
                    (abs(nx - (gx + gw + pad)), gx + gw + pad, ny),
                    (abs(ny - (gy + gh + pad)), nx, gy + gh + pad),
                ]
                _, nx, ny = min(dists, key=lambda t: t[0])
                nx = max(r, min(c.width - r, nx))
                ny = max(r, min(c.height - r, ny))
                self.v_fwd *= 0.25

        self.x, self.y = nx, ny
        moved = math.hypot(self.x - prev_x, self.y - prev_y)
        self.total_distance += moved
        if moved < 0.08:
            self._still_streak += dt
        else:
            self._still_streak = 0.0

        pain = 0.0
        if bumped:
            speed_ratio = abs(self.v_fwd) / c.max_speed
            pain = max(0.30, min(1.0, 0.30 + 0.55 * speed_ratio))
            self.v_fwd *= -0.15
            if not self._was_bumping:
                self.wall_bumps += 1
        self._was_bumping = bumped

        held_item = self._get_item(self.held_item_id)
        if held_item is not None:
            carry_dist = c.body_radius + 8.0
            held_item.x = max(14.0, min(c.width - 14.0, self.x + math.cos(self.theta) * carry_dist))
            held_item.y = max(14.0, min(c.height - 14.0, self.y + math.sin(self.theta) * carry_dist))

        # 2. Inter-Class Delay Countdown (when configured by Sequencer UI)
        absorbed = 0.0
        self.last_event = ""
        if self.in_delay:
            self.delay_remaining = max(0.0, self.delay_remaining - dt)
            if self.delay_remaining <= 0.0:
                self.in_delay = False
                if self.graduated:
                    self._spawn_next_review_trial()
                else:
                    self._enter_active_class_setup()
            return self._finish_step(dt, pain, absorbed, u0, u1, u_grip, u_eat, bumped, include_telemetry)

        # 2b. Demo 04.4 Compensatory Post-Choice Inter-Trial Interval (equalizes trial cycle duration!)
        if self._g6_iti_remaining > 0.0:
            self._g6_iti_remaining = max(0.0, self._g6_iti_remaining - dt)
            if self._g6_iti_remaining <= 0.0:
                self._spawn_current_trial(initial_entry=False)
            return self._finish_step(dt, pain, absorbed, u0, u1, u_grip, u_eat, bumped, include_telemetry)

        # 3. Active Class Mechanics
        cls_before = self.current_class
        lesson_before = self.lesson_idx
        seq_before = self.seq_idx
        need_respawn = False

        # Decrement item release cooldowns
        for it in self.items:
            if it.release_cd > 0.0:
                it.release_cd = max(0.0, it.release_cd - dt)

        # 3a. Marshmallow Gate Timer (v4.0-v4.3) vs. Unseen-Reward Wait Pad Dwell (v4.4)
        if self.lab_version == "4.4" and self.current_class == "g6":
            if self.zone_active and not self._g6_reward_spawned:
                if self._is_in_zone(self.x, self.y):
                    self.wait_dwell += dt
                else:
                    self.wait_dwell = max(0.0, self.wait_dwell - 0.75 * dt)
                self.gate_delay_remaining = max(0.0, self.gate_delay_total - self.wait_dwell)
                if self.wait_dwell >= self.gate_delay_total:
                    self._g6_reward_spawned = True
                    self.gate_open = True
                    self.zone_active = False
                    self.gate_delay_remaining = 0.0
                    self.items = []
                    pad_cx = self.zone_x + self.zone_w * 0.5
                    pad_cy = self.zone_y + self.zone_h * 0.5
                    offsets = [(-22.0, -8.0), (22.0, -8.0), (0.0, 20.0)]
                    for k in range(self._g6_delayed_count):
                        ox, oy = offsets[k]
                        self._add_item("food", pad_cx + ox, pad_cy + oy, anchored=True, side="delayed")
                    self.last_event = "wait_reward_spawned"
                    self.last_banner_fx = (pad_cx, pad_cy, self.time, f"UNSEEN {self._g6_delayed_count}×!")
        elif self.current_class in ("c3", "g5", "g6") and self.gate_active and not self.gate_open:
            self.gate_delay_remaining = max(0.0, self.gate_delay_remaining - dt)
            if self.gate_delay_remaining <= 0.0:
                self.gate_open = True
                self.last_event = "gate_opened"

        # 3b. EAT Action (only works on "food" items, never on non-edible carry objects)
        if u_eat > c.eat_threshold:
            target_food: Optional[WorldItem] = None
            best_d = 1e9
            for it in self.items:
                if it.kind != "food" or it.held:
                    continue
                d = math.hypot(self.x - it.x, self.y - it.y)
                if d <= c.interact_radius and d < best_d:
                    best_d = d
                    target_food = it

            if target_food is not None:
                absorbed = c.food_energy
                self.food_eaten += 1
                self.items = [it for it in self.items if it.id != target_food.id]

                if self.current_class in ("c1", "g1"):
                    self.last_event = "ate_food"
                    passed = self.trial_active_time <= self.trial_time_limit
                    self._record_outcome(passed)
                    if (
                        not self.in_delay
                        and not self.graduated
                        and self.current_class == cls_before
                        and self.seq_idx == seq_before
                    ):
                        need_respawn = True
                elif self.current_class == "g45":
                    if self._g45_phase == "eat_out":
                        is_leave = (
                            self._g45_active_step is not None
                            and self._g45_active_step["mode"] == "leave"
                        )
                        if is_leave:
                            self.g45_leave_completions += 1
                            self.last_event = "g45_left_nest"
                            self.last_banner_fx = (target_food.x, target_food.y, self.time, "+EXIT!")
                        else:
                            self.g45_out_food_completions += 1
                            self.last_event = "g45_ate_outside_reward"
                            self.last_banner_fx = (target_food.x, target_food.y, self.time, "+OUTSIDE!")
                        passed = self.trial_active_time <= self.trial_time_limit
                        self._record_outcome(passed)
                        if (
                            not self.in_delay
                            and not self.graduated
                            and self.current_class == cls_before
                            and self.seq_idx == seq_before
                        ):
                            need_respawn = True
                    elif self._g45_phase == "bridge_drop2":
                        absorbed = (
                            float(self._g45_active_step["bridge_energy"])
                            if self._g45_active_step is not None
                            else 0.16
                        )
                        self.last_event = "g45_bridge_snack"
                        self.last_banner_fx = (target_food.x, target_food.y, self.time, "+BRIDGE!")
                elif self.current_class in ("c3", "g5", "g6"):
                    if target_food.side == "immediate":
                        self.c3_immediate_choices += 1
                        self.last_event = "chose_immediate"
                        self.last_banner_fx = (
                            target_food.x,
                            target_food.y,
                            self.time,
                            "1× NOW (ITI)" if self.lab_version == "4.4" else "1× NOW",
                        )
                        self.items = []
                        if self.lab_version == "4.4":
                            self.zone_active = False
                            self.gate_active = False
                        self._record_outcome(False)
                        if (
                            not self.in_delay
                            and not self.graduated
                            and self.current_class == cls_before
                            and self.seq_idx == seq_before
                        ):
                            if self.lab_version == "4.4" and self._g6_iti_imm_sec > 0.0:
                                self._g6_iti_remaining = self._g6_iti_imm_sec
                            else:
                                need_respawn = True
                    elif target_food.side == "delayed":
                        if self.c3_choice_locked != "delayed":
                            self.c3_choice_locked = "delayed"
                            if self.lab_version != "4.4" or self._g6_has_temptation:
                                self.c3_delayed_choices += 1
                            self.last_event = "chose_delayed"
                            banner = (
                                ("ANTICIPATED 3×!" if self._g6_has_temptation else "PAD CHARGED!")
                                if self.lab_version == "4.4"
                                else "DELAYED WIN!"
                            )
                            self.last_banner_fx = (target_food.x, target_food.y, self.time, banner)
                            self.items = [it for it in self.items if it.side == "delayed"]
                        else:
                            self.last_event = "ate_delayed_extra"
                        if not any(it.side == "delayed" for it in self.items):
                            if self.lab_version == "4.4":
                                self.zone_active = False
                                self.gate_active = False
                            self._record_outcome(True)
                            if (
                                not self.in_delay
                                and not self.graduated
                                and self.current_class == cls_before
                                and self.seq_idx == seq_before
                            ):
                                if self.lab_version == "4.4":
                                    self._g6_iti_remaining = 0.8 if self._g6_has_temptation else 0.4
                                else:
                                    need_respawn = True

        # 3b-ii. G3 Carry-to-Waypoint Arrival (Trainer Take-Away checked cleanly before jaw drop)
        if (
            self.current_class == "g3"
            and held_item is not None
            and absorbed == 0.0
            and not self.in_delay
            and self.current_class == cls_before
            and self.seq_idx == seq_before
            and self._is_in_zone(self.x, self.y)
        ):
            absorbed = c.c2_drop_energy
            self.waypoint_carries += 1
            self.held_item_id = None
            held_item = None
            self.items = []
            self.last_event = "waypoint_carry"
            self.last_banner_fx = (self.x, self.y, self.time, "+WAYPOINT!")
            passed = self.trial_active_time <= self.trial_time_limit
            self._record_outcome(passed)
            if (
                not self.in_delay
                and not self.graduated
                and self.current_class == cls_before
                and self.seq_idx == seq_before
            ):
                need_respawn = True

        # 3c. GRAB / DROP (Carry-object manipulation; anchored food cannot be lifted)
        if absorbed == 0.0 and not self.in_delay and self.current_class == cls_before and self.seq_idx == seq_before:
            if held_item is None and u_grip > c.grab_threshold:
                best_d = 1e9
                target_grab: Optional[WorldItem] = None
                for it in self.items:
                    if it.held or it.anchored or it.release_cd > 0.0:
                        continue
                    d = math.hypot(self.x - it.x, self.y - it.y)
                    if d <= c.interact_radius and d < best_d:
                        best_d = d
                        target_grab = it
                if target_grab is not None:
                    target_grab.held = True
                    self.held_item_id = target_grab.id
                    held_item = target_grab
                    self.potato_grabs += 1
                    self.last_event = "grabbed_potato"
                    if self.current_class in ("c1", "g1") and target_grab.kind == "potato":
                        absorbed = c.c1_grab_snack
                        self.last_banner_fx = (self.x, self.y, self.time, "+GRAB!")
                        self.held_item_id = None
                        held_item = None
                        self.items = []
                        passed = self.trial_active_time <= self.trial_time_limit
                        self._record_outcome(passed)
                        if (
                            not self.in_delay
                            and not self.graduated
                            and self.current_class == cls_before
                            and self.seq_idx == seq_before
                        ):
                            need_respawn = True
            elif held_item is not None and u_grip < c.drop_threshold:
                drop_x = max(18.0, min(c.width - 18.0, self.x + math.cos(self.theta) * c.nose_offset))
                drop_y = max(18.0, min(c.height - 18.0, self.y + math.sin(self.theta) * c.nose_offset))
                in_z = self._is_in_zone(drop_x, drop_y, pad=6.0)
                if in_z:
                    drop_x = max(self.zone_x + 8.0, min(self.zone_x + self.zone_w - 8.0, drop_x))
                    drop_y = max(self.zone_y + 8.0, min(self.zone_y + self.zone_h - 8.0, drop_y))
                held_item.x = drop_x
                held_item.y = drop_y
                held_item.held = False
                held_item.release_cd = 0.50
                if self.current_class in ("g2", "g3", "g4", "g45", "g5r"):
                    held_item.hold_time = 0.0
                self.held_item_id = None
                held_item = None
                self.potato_drops += 1

                if in_z and self.current_class == "c2":
                    absorbed = c.c2_drop_energy
                    self.burrow_deliveries += 1
                    if self._c2_trial_inside:
                        self.burrow_deliveries_inside += 1
                    else:
                        self.burrow_deliveries_outside += 1
                    step_cfg = self._c2_ladder[min(self.lesson_idx, len(self._c2_ladder) - 1)]
                    if step_cfg["hold_snack"] <= 0.0 and not self._c2_trial_inside:
                        self.burrow_deliveries_no_snack += 1
                    self.last_event = "delivered_burrow"
                    self.last_banner_fx = (drop_x, drop_y, self.time, "+BURROW!")
                    self.items = []
                    passed = self.trial_active_time <= self.trial_time_limit
                    self._record_outcome(passed)
                    if (
                        not self.in_delay
                        and not self.graduated
                        and self.current_class == cls_before
                        and self.seq_idx == seq_before
                    ):
                        need_respawn = True
                elif in_z and self.current_class == "g4":
                    self.burrow_deliveries += 1
                    if self._c2_trial_inside:
                        self.burrow_deliveries_inside += 1
                    else:
                        self.burrow_deliveries_outside += 1
                        self.burrow_deliveries_no_snack += 1
                        if self.zone_w <= 122.0:
                            self.burrow_deliveries_2x2 += 1
                        if self.zone_w <= 62.0:
                            self.burrow_deliveries_1x1 += 1
                    self._relay_remaining -= 1
                    if self._relay_remaining > 0:
                        absorbed = c.relay_first_energy
                        self.last_event = "relay_first_drop"
                        self.last_banner_fx = (drop_x, drop_y, self.time, "+1/2 RELAY!")
                        self.items = []
                        edge_d = (
                            self._g4_active_step["edge_d"]
                            if self._g4_active_step is not None
                            else 96.0
                        )
                        nx_item, ny_item = self._place_zone_item(edge_d)
                        self._add_item("potato", nx_item, ny_item, anchored=False)
                    else:
                        absorbed = c.c2_drop_energy
                        self.last_event = "delivered_burrow"
                        is_relay = (
                            self._g4_active_step is not None
                            and int(self._g4_active_step["relay"]) > 1
                        )
                        banner = "+2/2 RELAY!" if is_relay else "+BURROW!"
                        self.last_banner_fx = (drop_x, drop_y, self.time, banner)
                        self.items = []
                        passed = self.trial_active_time <= self.trial_time_limit
                        self._record_outcome(passed)
                        if (
                            not self.in_delay
                            and not self.graduated
                            and self.current_class == cls_before
                            and self.seq_idx == seq_before
                        ):
                            need_respawn = True
                elif in_z and self.current_class == "g45":
                    self.burrow_deliveries += 1
                    self.burrow_deliveries_outside += 1
                    self.burrow_deliveries_no_snack += 1
                    if self.zone_w <= 122.0:
                        self.burrow_deliveries_2x2 += 1
                    if self.zone_w <= 62.0:
                        self.burrow_deliveries_1x1 += 1
                    eff45 = self._g45_active_step or G45_LADDER[0]
                    if self._g45_phase == "drop_for_out_food":
                        # 4.5B: ZERO reward inside burrow -> edible food (+0.36) spawns immediately outside!
                        self.last_event = "g45_drop_spawn_food"
                        self.last_banner_fx = (drop_x, drop_y, self.time, "FOOD OUTSIDE ->")
                        self.items = []
                        fx, fy = self._place_zone_item(eff45["food_d"])
                        self._add_item("food", fx, fy, anchored=True)
                        self._g45_phase = "eat_out"
                    elif self._g45_phase == "bridge_drop1":
                        # 4.5C: 1st drop spawns 2nd carry obj outside + optional bridge food beside it!
                        self.last_event = "g45_bridge_first_drop"
                        self.last_banner_fx = (drop_x, drop_y, self.time, "1/2 -> EXIT!")
                        self.items = []
                        nx_item, ny_item = self._place_zone_item(eff45["obj_d"])
                        self._add_item("potato", nx_item, ny_item, anchored=False)
                        if self._rng.next_float() < eff45["food_prob"]:
                            fx2 = max(34.0, min(c.width - 34.0, nx_item + self._rng.uniform(-22.0, 22.0)))
                            fy2 = max(34.0, min(c.height - 34.0, ny_item + self._rng.uniform(-22.0, 22.0)))
                            self._add_item("food", fx2, fy2, anchored=True)
                        self._relay_remaining = 1
                        self._g45_phase = "bridge_drop2"
                    elif self._g45_phase == "bridge_drop2":
                        absorbed = c.c2_drop_energy
                        self.g45_bridge_relays += 1
                        self._relay_remaining = 0
                        self.last_event = "g45_bridge_relay"
                        self.last_banner_fx = (drop_x, drop_y, self.time, "+2/2 BRIDGE!")
                        self.items = []
                        passed = self.trial_active_time <= self.trial_time_limit
                        self._record_outcome(passed)
                        if (
                            not self.in_delay
                            and not self.graduated
                            and self.current_class == cls_before
                            and self.seq_idx == seq_before
                        ):
                            need_respawn = True
                elif in_z and self.current_class == "g5r":
                    self.burrow_deliveries += 1
                    self.burrow_deliveries_outside += 1
                    self.burrow_deliveries_no_snack += 1
                    if self.zone_w <= 122.0:
                        self.burrow_deliveries_2x2 += 1
                    if self.zone_w <= 62.0:
                        self.burrow_deliveries_1x1 += 1
                    self._relay_remaining -= 1
                    if self._relay_remaining > 0:
                        absorbed = c.relay_first_energy
                        self.last_event = "relay_first_drop"
                        self.last_banner_fx = (drop_x, drop_y, self.time, "+1/2 RELAY!")
                        self.items = []
                        edge_d = (
                            self._g5r_active_step["edge_d"]
                            if self._g5r_active_step is not None
                            else 28.0
                        )
                        nx_item, ny_item = self._place_zone_item(edge_d)
                        self._add_item("potato", nx_item, ny_item, anchored=False)
                    else:
                        absorbed = c.c2_drop_energy
                        self.pure_relays_completed += 1
                        if self.zone_w <= 122.0:
                            self.pure_relays_2x2 += 1
                        if self.zone_w <= 62.0:
                            self.pure_relays_1x1 += 1
                        self.last_event = "relay_complete"
                        self.last_banner_fx = (drop_x, drop_y, self.time, "+2/2 RELAY!")
                        self.items = []
                        passed = self.trial_active_time <= self.trial_time_limit
                        self._record_outcome(passed)
                        if (
                            not self.in_delay
                            and not self.graduated
                            and self.current_class == cls_before
                            and self.seq_idx == seq_before
                        ):
                            need_respawn = True
                else:
                    self.last_event = "dropped_outside"

        # 3d. Hold Timers (Legacy C2 Hot-Potato vs v4.2/v4.3 G2 Pure Hold & G3/G4/G4.5/G5R hold tracking)
        if held_item is not None and absorbed == 0.0 and not self.in_delay and self.seq_idx == seq_before:
            if self.current_class == "c2":
                held_item.hold_time += dt
                if held_item.hold_time > self.max_hold_sec:
                    self.max_hold_sec = held_item.hold_time
                held_item.heat = max(0.0, 1.0 - held_item.hold_time / c.potato_cool_sec)
                step_cfg = self._c2_ladder[min(self.lesson_idx, len(self._c2_ladder) - 1)]
                if (
                    not held_item.milestone_paid
                    and step_cfg["hold_snack"] > 0.0
                    and held_item.heat > 0.0
                    and held_item.hold_time >= step_cfg["hold_sec"]
                ):
                    absorbed = step_cfg["hold_snack"]
                    held_item.milestone_paid = True
                    self.hold_milestones_paid += 1
                    self.last_event = "hold_milestone"
                    self.last_banner_fx = (self.x, self.y, self.time, f"+HOLD {step_cfg['hold_sec']:.1f}s")
            elif self.current_class == "g2":
                held_item.hold_time += dt
                if held_item.hold_time > self.max_hold_sec:
                    self.max_hold_sec = held_item.hold_time
                if held_item.hold_time >= self._g2_target_hold:
                    # Pure Hold complete -> Trainer Take-Away (no drop needed yet!)
                    absorbed = c.food_energy
                    self.hold_completions += 1
                    self.held_item_id = None
                    held_item = None
                    self.items = []
                    self.last_event = "hold_complete"
                    self.last_banner_fx = (self.x, self.y, self.time, f"+HOLD {self._g2_target_hold:.1f}s!")
                    passed = self.trial_active_time <= self.trial_time_limit
                    self._record_outcome(passed)
                    if (
                        not self.in_delay
                        and not self.graduated
                        and self.current_class == cls_before
                        and self.seq_idx == seq_before
                    ):
                        need_respawn = True
            elif self.current_class in ("g3", "g4", "g45", "g5r"):
                held_item.hold_time += dt
                if held_item.hold_time > self.max_hold_sec:
                    self.max_hold_sec = held_item.hold_time

        # 4. Trial Timers & Soft Resets (LIMA: zero pain on timeout)
        if not self.in_delay and self.current_class == cls_before and self.seq_idx == seq_before:
            if need_respawn or (self.lesson_idx != lesson_before):
                self._spawn_current_trial(initial_entry=False)
            else:
                if self._still_streak >= 0.45 and self.current_class not in ("c3", "g5", "g6"):
                    self.trial_paused = True
                else:
                    self.trial_paused = False
                    self.trial_active_time += dt
                    timeout_mult = 2.2 if self.current_class in ("c1", "g1") else 1.6
                    if self.trial_active_time > self.trial_time_limit * timeout_mult:
                        self._record_outcome(False)
                        if not self.in_delay and self.current_class == cls_before and self.seq_idx == seq_before:
                            self._spawn_current_trial(initial_entry=False)

        return self._finish_step(dt, pain, absorbed, u0, u1, u_grip, u_eat, bumped, include_telemetry)

    def _finish_step(
        self,
        dt: float,
        pain: float,
        absorbed: float,
        u0: float,
        u1: float,
        u_grip: float,
        u_eat: float,
        bumped: bool,
        include_telemetry: bool = True,
    ) -> Optional[Dict[str, Any]]:
        c = self.config
        self.last_pain = pain
        self.last_absorbed = absorbed
        carry_strain = 0.04 if self.held_item_id is not None else 0.0
        self.last_strain = min(
            1.0,
            0.08 * (u0 * u0 + u1 * u1)
            + 0.03 * (u_grip * u_grip + u_eat * u_eat)
            + carry_strain
            + (0.25 if bumped else 0.0),
        )

        self.tick += 1
        self.time += dt
        total_days = self._initial_phase + self.time / c.day_period_sec
        self.day_num = int(math.floor(total_days))
        self.circadian_phase = total_days - float(self.day_num)

        if self.tick % 4 == 0:
            self.trail.append((self.x, self.y))
            if len(self.trail) > 220:
                self.trail.pop(0)

        return self.telemetry() if include_telemetry else None

    def telemetry(self) -> Dict[str, Any]:
        c = self.config
        win_len = len(self._lesson_window)
        win_passes = sum(self._lesson_window)
        pass_rate = float(win_passes) / float(win_len) if win_len > 0 else 0.0
        curve = self._active_curve()
        knee_x_tilde, knee_y = normalized_log_knee(c.log_k, c.x_max)
        c3_total = self.c3_delayed_choices + self.c3_immediate_choices
        c3_delayed_rate = float(self.c3_delayed_choices) / float(c3_total) if c3_total > 0 else 0.0
        c2_step = (
            self._c2_ladder[min(self.lesson_idx, len(self._c2_ladder) - 1)]
            if self.current_class == "c2"
            else None
        )
        g2_step = (
            G2_LADDER[min(self.lesson_idx, len(G2_LADDER) - 1)]
            if self.current_class == "g2"
            else None
        )
        g3_step = (
            G3_LADDER[min(self.lesson_idx, len(G3_LADDER) - 1)]
            if self.current_class == "g3"
            else None
        )
        g4_step = (
            self._g4_ladder[min(self.lesson_idx, len(self._g4_ladder) - 1)]
            if self.current_class == "g4"
            else None
        )
        g45_step = (
            G45_LADDER[min(self.lesson_idx, len(G45_LADDER) - 1)]
            if self.current_class == "g45"
            else None
        )
        g5r_step = (
            G5_RELAY_LADDER[min(self.lesson_idx, len(G5_RELAY_LADDER) - 1)]
            if self.current_class == "g5r"
            else None
        )
        if self.current_class in ("c3", "g5", "g6"):
            if self.lab_version == "4.4":
                c3_step = G6_UNSEEN_LADDER[min(self.lesson_idx, len(G6_UNSEEN_LADDER) - 1)]
            else:
                c3_step = C3_LADDER[min(self.lesson_idx, len(C3_LADDER) - 1)]
        else:
            c3_step = None

        return {
            "tick": self.tick,
            "time": self.time,
            "day": self.day_num,
            "circadian_phase": self.circadian_phase,
            "pose": (self.x, self.y, self.theta),
            "velocity": (self.v_fwd, self.omega),
            "held_item_id": self.held_item_id,
            "carrying": self.held_item_id is not None,
            "items": [
                {
                    "id": it.id,
                    "kind": it.kind,
                    "x": it.x,
                    "y": it.y,
                    "anchored": it.anchored,
                    "held": it.held,
                    "side": it.side,
                    "hold_time": it.hold_time,
                    "heat": it.heat,
                    "milestone_paid": it.milestone_paid,
                }
                for it in self.items
            ],
            "zone": {
                "active": self.zone_active,
                "x": self.zone_x,
                "y": self.zone_y,
                "w": self.zone_w,
                "h": self.zone_h,
                "area_pct": 100.0 * (self.zone_w * self.zone_h) / (c.width * c.height)
                if self.zone_active
                else 0.0,
            },
            "gate": {
                "active": self.gate_active,
                "mode": "unseen_wait_pad"
                if (self.lab_version == "4.4" and self.current_class == "g6")
                else "transparent_barrier",
                "side": self.gate_side,
                "rect": list(self.gate_rect),
                "delay_total": self.gate_delay_total,
                "delay_remaining": self.gate_delay_remaining,
                "open": self.gate_open,
                "wait_dwell": self.wait_dwell,
                "reward_spawned": self._g6_reward_spawned,
                "iti_remaining": self._g6_iti_remaining,
                "has_temptation": self._g6_has_temptation,
            },
            "actuators": self.last_actuators[:],
            "sensors": self.last_sensors[:],
            "proprio": self.last_proprio[:],
            "pain": self.last_pain,
            "absorbed_energy": self.last_absorbed,
            "last_event": self.last_event,
            "food_eaten": self.food_eaten,
            "potato_grabs": self.potato_grabs,
            "potato_drops": self.potato_drops,
            "hold_milestones_paid": self.hold_milestones_paid,
            "hold_completions": self.hold_completions,
            "max_hold_sec": self.max_hold_sec,
            "waypoint_carries": self.waypoint_carries,
            "burrow_deliveries": self.burrow_deliveries,
            "burrow_deliveries_inside": self.burrow_deliveries_inside,
            "burrow_deliveries_outside": self.burrow_deliveries_outside,
            "burrow_deliveries_no_snack": self.burrow_deliveries_no_snack,
            "burrow_deliveries_2x2": self.burrow_deliveries_2x2,
            "burrow_deliveries_1x1": self.burrow_deliveries_1x1,
            "g45_leave_completions": self.g45_leave_completions,
            "g45_out_food_completions": self.g45_out_food_completions,
            "g45_bridge_relays": self.g45_bridge_relays,
            "pure_relays_completed": self.pure_relays_completed,
            "pure_relays_2x2": self.pure_relays_2x2,
            "pure_relays_1x1": self.pure_relays_1x1,
            "g45_phase": self._g45_phase,
            "relay_remaining": self._relay_remaining,
            "g2_target_hold": self._g2_target_hold,
            "c3_delayed_choices": self.c3_delayed_choices,
            "c3_immediate_choices": self.c3_immediate_choices,
            "c3_delayed_rate": c3_delayed_rate,
            "wall_bumps": self.wall_bumps,
            "total_distance": self.total_distance,
            "curriculum": {
                "lab_version": self.lab_version,
                "curve_mode": "exponential" if self.lab_version == "4.4" else "knee_log",
                "exp_beta": c.exp_beta,
                "sensor_layout": "v4.2_stereo_burrow"
                if self.lab_version in ("4.2", "4.3", "4.4")
                else "v4.0_separate_scents",
                "schedule": [dict(e) for e in self.schedule],
                "enabled_sequence": [dict(e) for e in self.enabled_sequence],
                "seq_idx": self.seq_idx,
                "current_class": self.current_class,
                "lesson_idx": self.lesson_idx,
                "num_lessons": len(curve),
                "graduated": self.graduated,
                "graduated_day": self.graduated_day,
                "class_completed_days": dict(self.class_completed_days),
                "in_delay": self.in_delay,
                "delay_remaining": self.delay_remaining,
                "delay_total": self.delay_total,
                "delay_from_class": self.delay_from_class,
                "delay_to_class": self.delay_to_class,
                "trial_type": self.trial_type,
                "trial_subtype": self.trial_subtype,
                "trial_target_val": self.trial_target_val,
                "trial_active_time": self.trial_active_time,
                "trial_time_limit": self.trial_time_limit,
                "trial_paused": self.trial_paused,
                "c2_step": dict(c2_step) if c2_step else None,
                "g2_step": dict(g2_step) if g2_step else None,
                "g3_step": dict(g3_step) if g3_step else None,
                "g4_step": dict(g4_step) if g4_step else None,
                "g45_step": dict(g45_step) if g45_step else None,
                "g5r_step": dict(g5r_step) if g5r_step else None,
                "c3_step": dict(c3_step) if c3_step else None,
                "knee_x": knee_x_tilde * c.x_max,
                "knee_y": knee_y,
                "knee_stop_x": c.knee_stop_frac * c.x_max,
                "window_passes": win_passes,
                "window_len": win_len,
                "window_size": c.window_size,
                "min_trials_promote": c.min_trials_promote,
                "pass_rate": pass_rate,
                "pass_threshold": c.pass_threshold,
                "total_passes": self.total_passes,
                "total_fails": self.total_fails,
                "curve_points": curve,
                "recent_trials": self.recent_trials[:],
                "promotions": self.promotion_history[:],
            },
        }
