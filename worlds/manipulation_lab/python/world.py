"""Blind Manipulation & Delayed-Gratification Lab World (Demo 04 — Canonical Python).

Strictly adheres to the zero-cheat `BlackBoxAgent` boundary (`PortConfig(M=4, K=7, P=4)`)
with zero changes to the organism core. Every sensory channel keeps a single consistent
physical meaning across all 3 classes regardless of user-configured class order:

  Actuators (M=4): [wheel_L, wheel_R, u_grip (>+0.35 grab, <-0.35 drop), u_eat (>+0.35 eat)]
  Proprio   (P=4): [v_fwd / max_speed, omega / max_turn, jaw_grip_pos, bite_jaw_pos]
  Sensors   (K=7):
    s[0], s[1] : Edible Food stereo odor (Left, Right) — distinct amber modality
    s[2], s[3] : Hot-Potato stereo odor (Left, Right) — distinct violet modality (non-edible)
    s[4]       : Burrow earth/nest odor (0.55 * exp(-d_edge / 195) outside -> 1.0 inside)
    s[5]       : Jaw load (1.0 carrying potato, 0.0 empty)
    s[6]       : Snout contact (1.0 within interact_radius of any unheld food or potato)

Three Modular, Reorderable, Toggleable Classes with Configurable Post-Class Delays:
  - `c1` (Class 1 — Eat vs. Grab): Anchored Food (u_eat feeds 0.36) + Non-edible Hot Potato
         (u_grip picks up & holds) interleaved across a knee-stopped distance curve.
  - `c2` (Class 2 — Cooling Hot Potato & Shrinking Burrow): Hold-duration caloric milestones
         (0.3s -> 2.5s, fading to 0.0 once burrow reaches 2x2) + cooling cutoff + errorless
         spatial shaping where the burrow shrinks from ~84% of the arena down to 1x1 (60x60).
  - `c3` (Class 3 — The Marshmallow Gate): Forced-choice delayed gratification comparing
         1x immediate ungated food vs. 2x/3x food behind a transparent non-painful timed gate
         (0.0s -> 16.0s; randomized Left/Right; eating one side removes the other).

Ethical Invariant (LIMA): `Observation.pain` is reserved EXCLUSIVELY for outer wall impacts
(never coaching failures, never drops, never bumping the transparent Marshmallow Gate).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from organism.python.interface import BlackBoxAgent, Observation, PortConfig
from organism.python.prng import Mulberry32

CLASS_META: Dict[str, Dict[str, str]] = {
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
        "summary": "Cooling hot-potato hold milestones + burrow shrinks 84% -> 1x1",
    },
    "c3": {
        "code": "C3",
        "name": "Marshmallow Gate",
        "short": "Marshmallow Gate",
        "summary": "Forced-choice 1x now vs. 2x/3x behind non-painful timed gate",
    },
}

DEFAULT_SCHEDULE: Tuple[Dict[str, Any], ...] = (
    {"id": "c1", "enabled": True, "delay_after_sec": 0.0},
    {"id": "c2", "enabled": True, "delay_after_sec": 0.0},
    {"id": "c3", "enabled": True, "delay_after_sec": 0.0},
)

# Class 2 shrinking burrow ladders (anchored at top-right corner x=600, y=0):
# Signed `edge_d`: negative = potato spawns INSIDE burrow (|edge_d| px from inner edge);
#                  positive = potato spawns OUTSIDE burrow (edge_d px outside border).

# v4.0 (original): 7 lessons starting outside an 85% burrow
C2_LADDER_V40: Tuple[Dict[str, Any], ...] = (
    {"w": 510.0, "h": 420.0, "hold_sec": 0.30, "hold_snack": 0.14, "edge_d": 24.0, "stage": "Outside (85%)"},
    {"w": 440.0, "h": 380.0, "hold_sec": 0.75, "hold_snack": 0.11, "edge_d": 36.0, "stage": "Outside (66%)"},
    {"w": 360.0, "h": 330.0, "hold_sec": 1.25, "hold_snack": 0.08, "edge_d": 54.0, "stage": "Shrink + Carry"},
    {"w": 280.0, "h": 270.0, "hold_sec": 1.80, "hold_snack": 0.05, "edge_d": 76.0, "stage": "Shrink + Carry"},
    {"w": 200.0, "h": 200.0, "hold_sec": 2.30, "hold_snack": 0.02, "edge_d": 102.0, "stage": "Shrink + Carry"},
    {"w": 120.0, "h": 120.0, "hold_sec": 2.60, "hold_snack": 0.00, "edge_d": 132.0, "stage": "2x2 (No Snack)"},
    {"w": 60.0, "h": 60.0, "hold_sec": 2.80, "hold_snack": 0.00, "edge_d": 162.0, "stage": "1x1 (No Snack)"},
)

# v4.1 (default): 9-lesson errorless backward-chaining progression:
#   L0:      100% full-world burrow (can't miss; pure Grab -> Drop-in-Burrow = +0.36 meal)
#   L1..L2:  Shrink burrow while shifting potato toward the inner burrow edge (0 hold snack)
#   L3..L4:  Move potato OUTSIDE while keeping the burrow large (66% -> 54%)
#   L5..L8:  Shrink burrow toward 1x1 (60x60) while moving potato farther away & fading hold snack to 0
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

# Class 3 Marshmallow Gate ladder (delay in seconds, delayed quantity 2x -> 3x)
C3_LADDER: Tuple[Dict[str, float], ...] = (
    {"delay_sec": 0.0, "delayed_count": 2},
    {"delay_sec": 1.5, "delayed_count": 2},
    {"delay_sec": 3.5, "delayed_count": 2},
    {"delay_sec": 6.5, "delayed_count": 2},
    {"delay_sec": 11.0, "delayed_count": 3},
    {"delay_sec": 16.0, "delayed_count": 3},
)


def normalized_log_knee(log_k: float = 0.08, x_max: float = 100.0) -> Tuple[float, float]:
    alpha = max(1e-6, log_k * x_max)
    ln_term = math.log(1.0 + alpha)
    x_tilde = (1.0 / ln_term) - (1.0 / alpha)
    y_star = math.log(1.0 + alpha * x_tilde) / ln_term
    return x_tilde, y_star


@dataclass
class WorldItem:
    id: int
    kind: str  # "food" | "potato"
    x: float
    y: float
    anchored: bool = False
    held: bool = False
    side: str = ""  # "", "immediate", "delayed" (Class 3)
    hold_time: float = 0.0
    heat: float = 1.0  # 1.0 hot -> 0.0 cooled (Class 2 potato)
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
    potato_cool_sec: float = 4.5
    day_period_sec: float = 150.0
    grab_threshold: float = 0.35
    drop_threshold: float = -0.35
    eat_threshold: float = 0.35
    dt: float = 1.0 / 60.0
    seed: int = 101

    # Knee-stopped log progression for Class 1 distance & lesson mastery gates
    x_max: float = 100.0
    log_k: float = 0.08
    spacing_power: float = 1.85
    knee_stop_frac: float = 0.48
    c1_lessons: int = 6
    c1_d_min: float = 30.0
    c1_d_max: float = 430.0
    pass_threshold: float = 0.75
    window_size: int = 8
    min_trials_promote: int = 4
    variance_frac: float = 0.08
    curveball_prob: float = 0.15
    zinger_prob: float = 0.10

    # Flexible ordered curriculum schedule: list of {"id": "c1"|"c2"|"c3", "enabled": bool, "delay_after_sec": float}
    schedule: Tuple[Dict[str, Any], ...] = field(default_factory=lambda: DEFAULT_SCHEDULE)
    # World revision: "4.1" (default: full-world burrow backward chaining) | "4.0" (original 85% outside)
    lab_version: str = "4.1"


def _normalize_schedule(raw: Any) -> List[Dict[str, Any]]:
    valid_ids = {"c1", "c2", "c3"}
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
    for d in DEFAULT_SCHEDULE:
        if d["id"] not in seen:
            out.append(dict(d))
    if not any(e["enabled"] for e in out):
        out[0]["enabled"] = True
    return out


def _get_c2_ladder(lab_version: str) -> Tuple[Dict[str, Any], ...]:
    return C2_LADDER_V40 if str(lab_version) == "4.0" else C2_LADDER_V41


def _build_c1_curve(c: ManipulationLabConfig) -> List[Dict[str, float]]:
    denom = math.log(1.0 + c.log_k * c.x_max)
    x_end = c.x_max * c.knee_stop_frac
    n = max(2, c.c1_lessons)
    pts: List[Dict[str, float]] = []
    for idx in range(n):
        frac = float(idx) / float(n - 1)
        x_val = x_end * (frac ** c.spacing_power)
        y_frac = math.log(1.0 + c.log_k * x_val) / denom
        val = c.c1_d_min + (c.c1_d_max - c.c1_d_min) * y_frac
        pts.append({"lesson_idx": idx, "x": x_val, "y_frac": y_frac, "value": val})
    return pts


def _build_c2_curve(c: ManipulationLabConfig) -> List[Dict[str, Any]]:
    ladder = _get_c2_ladder(c.lab_version)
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


def _build_c3_curve(c: ManipulationLabConfig) -> List[Dict[str, float]]:
    n = len(C3_LADDER)
    x_end = c.x_max * c.knee_stop_frac
    max_d = max(1.0, C3_LADDER[-1]["delay_sec"])
    pts: List[Dict[str, float]] = []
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
    """Demo 04 Blind World: Reorderable 3-Class Manipulation & Delayed-Gratification Lab."""

    PORT_SPEC = PortConfig(num_actuators=4, num_sensors=7, num_proprio=4)

    def __init__(self, config: ManipulationLabConfig | None = None) -> None:
        self.config = config or ManipulationLabConfig()
        self.lab_version: str = "4.0" if str(self.config.lab_version) == "4.0" else "4.1"
        self._c2_ladder: Tuple[Dict[str, Any], ...] = _get_c2_ladder(self.lab_version)
        self._rng = Mulberry32(self.config.seed)
        self._c1_curve = _build_c1_curve(self.config)
        self._c2_curve = _build_c2_curve(self.config)
        self._c3_curve = _build_c3_curve(self.config)
        self.reset()

    def reset(self, seed: int | None = None, schedule: Any = None) -> None:
        if seed is not None:
            self._rng = Mulberry32(seed)
        else:
            self._rng = Mulberry32(self.config.seed)

        c = self.config
        raw_sched = schedule if schedule is not None else c.schedule
        self.schedule: List[Dict[str, Any]] = _normalize_schedule(raw_sched)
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

        # Curriculum sequencer state
        self.seq_idx: int = 0
        self.current_class: str = self.enabled_sequence[0]["id"]
        self.graduated: bool = False
        self.graduated_day: Optional[int] = None
        self.class_completed_days: Dict[str, Optional[int]] = {"c1": None, "c2": None, "c3": None}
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
        self.trial_subtype: str = "food"  # c1: "food"|"potato", c2: "deliver", c3: "choice"
        self.trial_target_val: float = 30.0
        self.trial_active_time: float = 0.0
        self.trial_time_limit: float = 15.0
        self.trial_paused: bool = False
        self._still_streak: float = 0.0
        self._c1_trial_counter: int = 0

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
        self.burrow_deliveries: int = 0
        self.burrow_deliveries_inside: int = 0
        self.burrow_deliveries_outside: int = 0
        self.burrow_deliveries_no_snack: int = 0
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
    def _active_curve(self, cls_id: Optional[str] = None) -> List[Dict[str, float]]:
        cid = cls_id or self.current_class
        if cid == "c1":
            return self._c1_curve
        if cid == "c2":
            return self._c2_curve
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

        if self.in_delay:
            return
        if self.current_class == "c1":
            self._c1_trial_counter = 0
            self._spawn_c1_trial()
        elif self.current_class == "c2":
            self._spawn_c2_trial(reposition_near_potato=True)
        else:
            self._spawn_c3_trial()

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

    def _spawn_c3_trial(self) -> None:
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
    def step(self, agent: BlackBoxAgent) -> Dict[str, Any]:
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

        # Class 3 transparent non-painful Marshmallow Gate barrier (pain = 0.0!)
        if self.gate_active and not self.gate_open:
            gx, gy, gw, gh = self.gate_rect
            pad = r + 2.0
            in_gate_box = (gx - pad) <= nx <= (gx + gw + pad) and (gy - pad) <= ny <= (gy + gh + pad)
            if in_gate_box:
                # Push cleanly back outside the closed gate perimeter without emitting pain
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
            return self._finish_step(dt, pain, absorbed, u0, u1, u_grip, u_eat, bumped)

        # 3. Active Class Mechanics
        cls_before = self.current_class
        lesson_before = self.lesson_idx
        seq_before = self.seq_idx
        need_respawn = False

        # Decrement item release cooldowns
        for it in self.items:
            if it.release_cd > 0.0:
                it.release_cd = max(0.0, it.release_cd - dt)

        # 3a. Class 3 Gate Timer
        if self.current_class == "c3" and self.gate_active and not self.gate_open:
            self.gate_delay_remaining = max(0.0, self.gate_delay_remaining - dt)
            if self.gate_delay_remaining <= 0.0:
                self.gate_open = True
                self.last_event = "gate_opened"

        # 3b. EAT Action (only works on "food" items, never on non-edible "potato")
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

                if self.current_class == "c1":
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
                elif self.current_class == "c3":
                    if target_food.side == "immediate":
                        self.c3_immediate_choices += 1
                        self.last_event = "chose_immediate"
                        self.last_banner_fx = (target_food.x, target_food.y, self.time, "1× NOW")
                        self.items = []
                        self._record_outcome(False)
                        if (
                            not self.in_delay
                            and not self.graduated
                            and self.current_class == cls_before
                            and self.seq_idx == seq_before
                        ):
                            need_respawn = True
                    elif target_food.side == "delayed":
                        if self.c3_choice_locked != "delayed":
                            self.c3_choice_locked = "delayed"
                            self.c3_delayed_choices += 1
                            self.last_event = "chose_delayed"
                            self.last_banner_fx = (target_food.x, target_food.y, self.time, "DELAYED WIN!")
                            # Remove immediate option once delayed food is claimed
                            self.items = [it for it in self.items if it.side == "delayed"]
                        else:
                            self.last_event = "ate_delayed_extra"
                        # Trial completes once all clustered delayed foods are eaten!
                        if not any(it.side == "delayed" for it in self.items):
                            self._record_outcome(True)
                            if (
                                not self.in_delay
                                and not self.graduated
                                and self.current_class == cls_before
                                and self.seq_idx == seq_before
                            ):
                                need_respawn = True

        # 3c. GRAB / HOLD / DROP (Potato manipulation in C1 & C2; anchored food cannot be lifted)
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
                    # In Class 1 potato trials, grabbing & holding briefly completes the grab task!
                    if self.current_class == "c1" and target_grab.kind == "potato":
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
                else:
                    self.last_event = "dropped_outside"

        # 3d. Class 2 Cooling Hot-Potato Hold-Duration Milestone (single crisp snack, then cools off!)
        if (
            self.current_class == "c2"
            and held_item is not None
            and absorbed == 0.0
            and not self.in_delay
            and self.seq_idx == seq_before
        ):
            held_item.hold_time += dt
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

        # 4. Trial Timers & Soft Resets (LIMA: zero pain on timeout)
        if not self.in_delay and self.current_class == cls_before and self.seq_idx == seq_before:
            if need_respawn or (self.lesson_idx != lesson_before):
                if self.current_class == "c1":
                    self._spawn_c1_trial()
                elif self.current_class == "c2":
                    self._spawn_c2_trial(reposition_near_potato=False)
                else:
                    self._spawn_c3_trial()
            else:
                if self._still_streak >= 0.45 and self.current_class != "c3":
                    self.trial_paused = True
                else:
                    self.trial_paused = False
                    self.trial_active_time += dt
                    timeout_mult = 2.2 if self.current_class == "c1" else 1.6
                    if self.trial_active_time > self.trial_time_limit * timeout_mult:
                        self._record_outcome(False)
                        if not self.in_delay and self.current_class == cls_before and self.seq_idx == seq_before:
                            if self.current_class == "c1":
                                self._spawn_c1_trial()
                            elif self.current_class == "c2":
                                self._spawn_c2_trial(reposition_near_potato=False)
                            else:
                                self._spawn_c3_trial()

        return self._finish_step(dt, pain, absorbed, u0, u1, u_grip, u_eat, bumped)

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
    ) -> Dict[str, Any]:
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

        return self.telemetry()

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
        c3_step = C3_LADDER[min(self.lesson_idx, len(C3_LADDER) - 1)] if self.current_class == "c3" else None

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
                "side": self.gate_side,
                "rect": list(self.gate_rect),
                "delay_total": self.gate_delay_total,
                "delay_remaining": self.gate_delay_remaining,
                "open": self.gate_open,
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
            "burrow_deliveries": self.burrow_deliveries,
            "burrow_deliveries_inside": self.burrow_deliveries_inside,
            "burrow_deliveries_outside": self.burrow_deliveries_outside,
            "burrow_deliveries_no_snack": self.burrow_deliveries_no_snack,
            "c3_delayed_choices": self.c3_delayed_choices,
            "c3_immediate_choices": self.c3_immediate_choices,
            "c3_delayed_rate": c3_delayed_rate,
            "wall_bumps": self.wall_bumps,
            "total_distance": self.total_distance,
            "curriculum": {
                "lab_version": self.lab_version,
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
