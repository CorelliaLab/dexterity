"""Blind Coached Caching & Accelerated Seasonal Ecology World (Demo 03 — Canonical Python).

Implements the Paper 13 world-side coaching curriculum strictly behind the
zero-cheat `BlackBoxAgent` interface (`PortConfig(M=4, K=7, P=4)`) without
modifying the organism:

- Hierarchy: Coaching -> Curriculum -> Classes (1..3) -> Lessons (0..N-1) -> Phase 4 Wild Seasons
- Modes (Paper 13 §5.1 Ablation Arms):
    * `coached_knee` (Arm B — default): Knee-stopped logarithmic coaching (stops at
      x_stop_frac = 0.48, y_stop = 0.719, slightly past the exact Kneedle knee x* = 0.330).
    * `coached_asymptote` (Arm C — control): Same 3 Classes pushed to full flat asymptote (y = 1.0).
    * `wild_baseline` (Arm A — baseline): Immediate Phase 4 seasonal wild ecology (zero coaching).
- Ethical & Zero-Cheat Invariants (LIMA Humane Hierarchy):
    * `Observation.pain` is reserved EXCLUSIVELY for physical wall collisions (never coaching).
    * Coaching bridging treats in Class 2 are real physical caloric crumbs (`absorbed_energy`)
      that schedule-fade strictly to 0.0 before Class 3 and Phase 4 begin.
    * Class 1 uses an Anchored Feed Tube (antecedent arrangement: food cannot be lifted or
      scent-masked by premature grabbing; grabbing self-extinguishes harmlessly).
    * Class 2 unlocks movable food (`0.70x` carry speed), starts with an adjacent `1x1` cache
      pad + bridging treats, expands distances and pad size (`1x1 -> 2x2`), and fades treats
      100% -> 50% -> 25% -> 0% while ramping maturation toward 1.0 simulated day (`150 s`).
    * Class 3 runs pure natural ecology (0 coaching treats) with Abundance bursts and mild gaps.
    * Phase 4 runs repeating Accelerated Summer (2.5d abundance, 0.5d scavenger decay) <->
      Accelerated Winter (2.5d famine, zero wild spawns; self-cached 2x food + E_s sustain life).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from organism.python.interface import BlackBoxAgent, Observation, PortConfig
from organism.python.prng import Mulberry32


def normalized_log_knee(log_k: float = 0.08, x_max: float = 100.0) -> Tuple[float, float]:
    """Exact Kneedle maximum-curvature knee (x_tilde*, y*) of y(x) = ln(1 + alpha x) / ln(1 + alpha)."""
    alpha = max(1e-6, log_k * x_max)
    ln_term = math.log(1.0 + alpha)
    x_tilde = (1.0 / ln_term) - (1.0 / alpha)
    y_star = math.log(1.0 + alpha * x_tilde) / ln_term
    return x_tilde, y_star


@dataclass
class FoodItem:
    id: int
    x: float
    y: float
    is_trial_food: bool = False
    anchored: bool = False
    sealed_raw: bool = False
    held: bool = False
    in_cache_zone: bool = False
    outside_age: float = 0.0
    cache_age: float = 0.0
    is_mature: bool = False
    crumb_claimed: bool = False
    release_cd: float = 0.0
    was_cached: bool = False


@dataclass(frozen=True)
class CoachedCachingConfig:
    width: float = 600.0
    height: float = 420.0
    grid_cell: float = 60.0
    body_radius: float = 14.0
    nose_offset: float = 20.0
    nose_angle: float = 0.48
    cheese_radius: float = 12.0
    interact_radius: float = 28.0
    max_speed: float = 125.0
    max_turn: float = 3.2
    carry_speed_scale: float = 0.70
    scent_lambda: float = 195.0
    zone_scent_lambda: float = 195.0
    cheese_energy: float = 0.36
    mature_multiplier: float = 2.0
    day_period_sec: float = 150.0
    food_decay_days: float = 0.5
    cache_mature_days: float = 1.0
    grab_threshold: float = 0.35
    drop_threshold: float = -0.35
    eat_threshold: float = 0.35

    # Full 2x2 ecological cache region (top-right cols 8..10, rows 0..2)
    full_zone_x: float = 480.0
    full_zone_y: float = 0.0
    full_zone_w: float = 120.0
    full_zone_h: float = 120.0
    max_foods: int = 16
    dt: float = 1.0 / 60.0
    seed: int = 505

    # Paper 13 Curriculum Mode: "coached_knee" (Arm B) | "coached_asymptote" (Arm C) | "wild_baseline" (Arm A)
    mode: str = "coached_knee"
    start_phase: int = 1  # 1=Class1, 2=Class2, 3=Class3, 4=Phase4 Seasonal Wild

    # Knee-Stopped Logarithmic Geometry (Paper 13 §1.3)
    x_max: float = 100.0
    log_k: float = 0.08
    spacing_power: float = 1.85
    knee_stop_frac: float = 0.48  # Slightly past exact knee x* = 0.330 -> y_stop = 0.719

    # Class Lesson Counts & Wilson 85%-Rule Mastery Gate (75% floor)
    c1_lessons: int = 6
    c2_lessons: int = 6
    c3_lessons: int = 5
    pass_threshold: float = 0.75
    window_size: int = 8
    min_trials_promote: int = 4
    variance_frac: float = 0.08
    curveball_prob: float = 0.15
    zinger_prob: float = 0.10

    # Class 1: Anchored Feed Tube Distance Span (px)
    c1_d_min: float = 30.0
    c1_d_max: float = 430.0

    # Class 2: Caching Mechanics (Burrow-edge distance, bridging treats -> fade)
    c2_pad_d_min: float = 20.0
    c2_pad_d_max: float = 220.0
    c2_pickup_crumb: float = 0.06
    c2_deposit_treat: float = 0.22
    c2_sealed_early_lessons: int = 5  # L0..L4 cache-pod antecedent; L5 unlocks normal raw food at 0% treats!
    c2_drop_timeout_sec: float = 2.5  # LIMA Level 5 brief non-painful pause on open-floor drop

    # Class 3: Pure-Ecology Abundance Burst + Mild Gap Span (seconds)
    c3_gap_min: float = 12.0
    c3_gap_max: float = 110.0

    # Phase 4: Accelerated Multi-Season Wild Ecology (Summer <-> Winter)
    summer_days: float = 2.5  # 375 s abundance
    winter_days: float = 2.5  # 375 s famine (zero wild spawns)
    summer_spawn_interval: float = 22.0
    summer_max_wild: int = 3


def build_lesson_curve(
    c: CoachedCachingConfig,
    num_lessons: int,
    v_min: float,
    v_max: float,
    knee_stopped: bool,
) -> List[Dict[str, float]]:
    """Build discrete power-spaced lessons along the normalized logarithmic curve.

    If `knee_stopped` is True (Paper 13 Arm B), lessons terminate at `x_stop = x_max * knee_stop_frac`
    (slightly past the exact Kneedle knee x* = 0.330) rather than grinding along the flat asymptote.
    """
    denom = math.log(1.0 + c.log_k * c.x_max)
    x_end = c.x_max * c.knee_stop_frac if knee_stopped else c.x_max
    n = max(2, num_lessons)
    pts: List[Dict[str, float]] = []
    for idx in range(n):
        frac = float(idx) / float(n - 1)
        x_val = x_end * (frac ** c.spacing_power)
        y_frac = math.log(1.0 + c.log_k * x_val) / denom
        val = v_min + (v_max - v_min) * y_frac
        pts.append(
            {
                "lesson_idx": idx,
                "x": x_val,
                "y_frac": y_frac,
                "value": val,
            }
        )
    return pts


class CoachedCachingWorld:
    """Demo 03 Blind World: Paper 13 Coaching Curriculum -> Accelerated Seasonal Wild Ecology."""

    PORT_SPEC = PortConfig(num_actuators=4, num_sensors=7, num_proprio=4)

    def __init__(self, config: CoachedCachingConfig | None = None) -> None:
        self.config = config or CoachedCachingConfig()
        self._rng = Mulberry32(self.config.seed)
        self._build_curves()
        self.reset()

    def _build_curves(self) -> None:
        c = self.config
        knee_stopped = c.mode == "coached_knee"
        self._c1_curve = build_lesson_curve(c, c.c1_lessons, c.c1_d_min, c.c1_d_max, knee_stopped)
        self._c2_curve = build_lesson_curve(c, c.c2_lessons, c.c2_pad_d_min, c.c2_pad_d_max, knee_stopped)
        self._c3_curve = build_lesson_curve(c, c.c3_lessons, c.c3_gap_min, c.c3_gap_max, knee_stopped)

    def reset(self, seed: int | None = None) -> None:
        if seed is not None:
            self._rng = Mulberry32(seed)
        else:
            self._rng = Mulberry32(self.config.seed)

        c = self.config
        self._build_curves()

        self.tick: int = 0
        self.time: float = 0.0
        self._initial_phase: float = 0.15
        self.day_num: int = 0
        self.circadian_phase: float = self._initial_phase

        # Body state (private to world physics — NEVER exposed to organism!)
        self.x: float = c.width * 0.5
        self.y: float = c.height * 0.5
        self.theta: float = self._rng.uniform(-math.pi, math.pi)
        self.v_fwd: float = 0.0
        self.omega: float = 0.0
        self.jaw_grip_pos: float = 0.0
        self.bite_jaw_pos: float = 0.0

        # Active dynamic cache zone (inactive in Class 1, 1x1 -> 2x2 in Class 2, full 2x2 in Class 3 & Phase 4)
        self.zone_active: bool = False
        self.zone_x: float = c.full_zone_x
        self.zone_y: float = c.full_zone_y
        self.zone_w: float = c.full_zone_w
        self.zone_h: float = c.full_zone_h

        # Food & carrying state
        self._next_food_id: int = 1
        self.foods: List[FoodItem] = []
        self.held_food_id: Optional[int] = None
        self.last_event: str = ""
        self.last_scavenged_pos: Optional[Tuple[float, float, float]] = None
        self.last_treat_pos: Optional[Tuple[float, float, float, str]] = None

        # Coaching Curriculum State (world-only — NEVER exposed to organism!)
        if c.mode == "wild_baseline":
            self.phase_idx: int = 4
        else:
            self.phase_idx = max(1, min(4, int(c.start_phase)))

        self.lesson_idx: int = 0
        self.class_completed_days: Dict[int, Optional[int]] = {1: None, 2: None, 3: None}
        self.coaching_graduated: bool = self.phase_idx == 4
        self.coaching_graduated_day: Optional[int] = 0 if self.phase_idx == 4 else None
        self._lesson_window: List[int] = []
        self.promotion_history: List[Dict[str, Any]] = []
        self.trial_type: str = "standard"
        self.trial_target_val: float = c.c1_d_min
        self.trial_target_dist: float = c.c1_d_min
        self.trial_active_time: float = 0.0
        self.trial_time_limit: float = 12.0
        self.trial_paused: bool = False
        self._still_streak: float = 0.0
        self.total_passes: int = 0
        self.total_fails: int = 0
        self.recent_trials: List[Dict[str, Any]] = []

        # LIMA Level 5 brief non-painful spawn time-out (Class 2 open-floor drop)
        self.timeout_remaining: float = 0.0
        self.c3_gap_remaining: float = 0.0
        self.c3_gap_total: float = 0.0
        self.c3_in_gap: bool = False
        self.c3_burst_deposited: int = 0
        self.c3_burst_eaten: int = 0

        # Phase 4 Accelerated Seasonal Ecology State
        self.season_name: str = "summer"  # "summer" | "winter"
        self.season_cycle: int = 1
        self.season_elapsed: float = 0.0
        self._summer_spawn_cd: float = 0.0
        self.wild_start_time: Optional[float] = 0.0 if self.phase_idx == 4 else None
        self.wild_start_day: Optional[int] = 0 if self.phase_idx == 4 else None

        # Latest external world-observable signals
        self.last_actuators: List[float] = [0.0, 0.0, 0.0, 0.0]
        self.last_sensors: List[float] = [0.0] * 7
        self.last_proprio: List[float] = [0.0] * 4
        self.last_pain: float = 0.0
        self.last_absorbed: float = 0.0
        self.last_strain: float = 0.0

        # External Telemetry (Paper 13 §5.1 metrics)
        self.captures: int = 0
        self.mature_captures: int = 0
        self.total_grabs: int = 0
        self.total_drops: int = 0
        self.cache_deposits: int = 0
        self.post_fade_deposits: int = 0
        self.matured_count: int = 0
        self.scavenged_count: int = 0
        self.bridge_treats_given: int = 0
        self.pickup_crumbs_given: int = 0
        self.summer_eaten: int = 0
        self.summer_cached: int = 0
        self.winter_eaten: int = 0
        self.winter_mature_eaten: int = 0
        self.winter_energy_total: float = 0.0
        self.winter_energy_from_mature: float = 0.0
        self.capture_times: List[float] = []
        self.capture_durations: List[float] = []
        self.capture_efficiencies: List[float] = []
        self.wall_bumps: int = 0
        self.total_distance: float = 0.0
        self.stationary_time: float = 0.0
        self._spawn_dist: float = 30.0
        self._since_last_capture: float = 0.0
        self._dist_since_capture: float = 0.0
        self._was_bumping: bool = False
        self.trail: List[Tuple[float, float]] = [(self.x, self.y)]

        self._enter_current_phase_setup()

    # ------------------------------------------------------------------
    # Class / Lesson Configuration Helpers (100% World-Side)
    # ------------------------------------------------------------------
    def _active_curve(self) -> List[Dict[str, float]]:
        if self.phase_idx == 1:
            return self._c1_curve
        if self.phase_idx == 2:
            return self._c2_curve
        return self._c3_curve

    def _current_c2_schedule(self) -> Dict[str, Any]:
        """Return Class 2's nested sub-ramp parameters for the current lesson (Paper 13 §4.3)."""
        c = self.config
        idx = self.lesson_idx
        n = max(2, c.c2_lessons)
        frac = float(idx) / float(n - 1)

        # Pickup crumb fades 0.06 -> 0.06 -> 0.03 -> 0.00 by mid-Class 2
        if idx <= 1:
            crumb = c.c2_pickup_crumb
        elif idx == 2:
            crumb = c.c2_pickup_crumb * 0.5
        else:
            crumb = 0.0

        # Deposit bridging treat schedule thinning: 100% -> 100% -> 75% -> 50% -> 25% -> 0%
        if idx >= n - 1:
            treat_prob = 0.0
        elif idx == n - 2:
            treat_prob = 0.25
        elif idx == n - 3:
            treat_prob = 0.50
        elif idx == n - 4:
            treat_prob = 0.75
        else:
            treat_prob = 1.0

        # Pad expands in place from 1x1 (60x60) in L0..L1 to full 2x2 (120x120) in L2..L5
        use_full_2x2 = idx >= 2
        # Early maturation is fast (15s -> 150s) so organism experiences 2x payoff inside B5 window
        mat_days = min(1.0, 0.10 + 0.90 * (frac ** 1.35))
        # Sealed pod antecedent during early shaping; unlocked to normal raw cheese at final fade lesson
        sealed_raw = idx < c.c2_sealed_early_lessons
        # Scavenger turns on smoothly in final 2 lessons of Class 2
        scavenger_on = idx >= max(2, n - 2)
        food_d = 42.0 + 135.0 * frac

        return {
            "pickup_crumb": crumb,
            "deposit_treat": c.c2_deposit_treat if treat_prob > 0.0 else 0.0,
            "deposit_treat_prob": treat_prob,
            "use_full_2x2": use_full_2x2,
            "mature_sec": mat_days * c.day_period_sec,
            "sealed_raw": sealed_raw,
            "scavenger_on": scavenger_on,
            "food_dist": food_d,
        }

    def _current_mature_sec(self) -> float:
        c = self.config
        if self.phase_idx == 2:
            return self._current_c2_schedule()["mature_sec"]
        return c.cache_mature_days * c.day_period_sec

    def _scavenger_active(self) -> bool:
        if self.phase_idx == 1:
            return False
        if self.phase_idx == 2:
            return self._current_c2_schedule()["scavenger_on"]
        return True

    def _treats_faded(self) -> bool:
        if self.phase_idx >= 3:
            return True
        if self.phase_idx == 2:
            return self._current_c2_schedule()["deposit_treat_prob"] <= 0.0
        return False

    # ------------------------------------------------------------------
    # Spatial & Zone Geometry Helpers
    # ------------------------------------------------------------------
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

    def _get_food_by_id(self, food_id: Optional[int]) -> Optional[FoodItem]:
        if food_id is None:
            return None
        for f in self.foods:
            if f.id == food_id:
                return f
        return None

    def _get_trial_food(self) -> Optional[FoodItem]:
        for f in self.foods:
            if f.is_trial_food:
                return f
        return None

    def _clamp_inside_margin(self, px: float, py: float, margin: float) -> Tuple[float, float]:
        c = self.config
        return (
            max(margin, min(c.width - margin, px)),
            max(margin, min(c.height - margin, py)),
        )

    def _spawn_at_distance(
        self,
        ref_x: float,
        ref_y: float,
        target_dist: float,
        avoid_zone: bool = True,
    ) -> Tuple[float, float]:
        c = self.config
        margin = 38.0
        zone_pad = c.cheese_radius + 10.0
        best_x, best_y = margin, c.height - margin
        best_err = 1e9

        for _ in range(64):
            ang = self._rng.uniform(-math.pi, math.pi)
            px = ref_x + math.cos(ang) * target_dist
            py = ref_y + math.sin(ang) * target_dist
            in_bounds = margin <= px <= c.width - margin and margin <= py <= c.height - margin
            zone_ok = (not avoid_zone) or (not self._is_in_zone(px, py, pad=zone_pad))
            if in_bounds and zone_ok:
                return px, py
            cx, cy = self._clamp_inside_margin(px, py, margin)
            if (not avoid_zone) or (not self._is_in_zone(cx, cy, pad=zone_pad)):
                err = abs(math.hypot(cx - ref_x, cy - ref_y) - target_dist)
                if err < best_err:
                    best_err = err
                    best_x, best_y = cx, cy

        for cx, cy in (
            (margin, margin),
            (margin, c.height - margin),
            (c.width - margin, c.height - margin),
            (c.width * 0.5, c.height - margin),
        ):
            if (not avoid_zone) or (not self._is_in_zone(cx, cy, pad=zone_pad)):
                err = abs(math.hypot(cx - ref_x, cy - ref_y) - target_dist)
                if err < best_err:
                    best_err = err
                    best_x, best_y = cx, cy

        return best_x, best_y

    def _sample_lesson_value(self, v_min: float, v_max: float, floor_sigma: float) -> Tuple[float, str]:
        """Sample lesson difficulty with Gaussian variance + easy curveballs + stretch zingers."""
        c = self.config
        curve = self._active_curve()
        cur = curve[self.lesson_idx]
        mu = cur["value"]
        sigma = max(floor_sigma, c.variance_frac * mu)

        u = self._rng.next_float()
        if self.lesson_idx > 0 and u < c.curveball_prob:
            hi = max(v_min + floor_sigma, 0.58 * mu)
            return self._rng.uniform(v_min, hi), "curveball"
        if self.lesson_idx > 0 and c.curveball_prob <= u < (c.curveball_prob + c.zinger_prob):
            # Zingers can intentionally probe PAST the knee exit into transfer territory (Bjork, 1994)!
            lo = min(v_max, mu + 0.16 * (v_max - v_min))
            hi = min(v_max, mu + 0.34 * (v_max - v_min))
            return self._rng.uniform(lo, max(lo, hi)), "zinger"

        val = mu + self._rng.gaussian() * sigma
        return max(v_min, min(v_max, val)), "standard"

    def _add_food(
        self,
        fx: float,
        fy: float,
        is_trial_food: bool = False,
        anchored: bool = False,
        sealed_raw: bool = False,
    ) -> FoodItem:
        c = self.config
        if len(self.foods) >= c.max_foods:
            for idx, f in enumerate(self.foods):
                if not f.held and not f.is_trial_food:
                    self.foods.pop(idx)
                    break
        item = FoodItem(
            id=self._next_food_id,
            x=fx,
            y=fy,
            is_trial_food=is_trial_food,
            anchored=anchored,
            sealed_raw=sealed_raw,
            held=False,
            in_cache_zone=False,
            outside_age=0.0,
            cache_age=0.0,
            is_mature=False,
            crumb_claimed=False,
        )
        self._next_food_id += 1
        self.foods.append(item)
        return item

    # ------------------------------------------------------------------
    # Phase Entry & Spawning Logic
    # ------------------------------------------------------------------
    def _enter_current_phase_setup(self) -> None:
        c = self.config
        self.held_food_id = None
        self.foods = []
        self.timeout_remaining = 0.0
        self.c3_in_gap = False
        self.c3_gap_remaining = 0.0
        self.c3_gap_total = 0.0

        if self.phase_idx == 1:
            # Class 1: Nursery Feed Tube ONLY (no cache zone distracting sensory channels yet)
            self.zone_active = False
            self._spawn_class1_trial()
        elif self.phase_idx == 2:
            # Class 2: Caching Mechanics — place pupil beside the 1x1 burrow entrance (antecedent arrangement)
            self.x = c.full_zone_x - 45.0
            self.y = c.full_zone_y + c.grid_cell * 2.1
            self.trail = [(self.x, self.y)]
            self._spawn_class2_trial()
        elif self.phase_idx == 3:
            # Class 3: Pure-Ecology Abundance Bursts + Mild Gaps (full 2x2 cache, zero treats!)
            self.zone_active = True
            self.zone_x = c.full_zone_x
            self.zone_y = c.full_zone_y
            self.zone_w = c.full_zone_w
            self.zone_h = c.full_zone_h
            self._spawn_class3_burst()
        else:
            # Phase 4: Free-Living Accelerated Seasonal Wild Ecology (zero coaching!)
            self.zone_active = True
            self.zone_x = c.full_zone_x
            self.zone_y = c.full_zone_y
            self.zone_w = c.full_zone_w
            self.zone_h = c.full_zone_h
            self.season_name = "summer"
            self.season_cycle = 1
            self.season_elapsed = 0.0
            self._summer_spawn_cd = 0.0
            if self.wild_start_time is None:
                self.wild_start_time = self.time
                self.wild_start_day = self.day_num
            self._spawn_wild_summer_food()
            self._spawn_wild_summer_food()

    def _spawn_class1_trial(self) -> None:
        c = self.config
        self.zone_active = False
        # Clear any leftover trial foods
        self.foods = [f for f in self.foods if not f.is_trial_food]
        target_d, ttype = self._sample_lesson_value(c.c1_d_min, c.c1_d_max, 6.0)
        fx, fy = self._spawn_at_distance(self.x, self.y, target_d, avoid_zone=False)
        self._add_food(fx, fy, is_trial_food=True, anchored=True, sealed_raw=False)
        actual_d = math.hypot(fx - self.x, fy - self.y)
        self.trial_type = ttype
        self.trial_target_val = actual_d
        self.trial_target_dist = actual_d
        self._spawn_dist = max(actual_d, 1.0)
        self.trial_active_time = 0.0
        self.trial_time_limit = 9.5 + actual_d / 22.0
        self.trial_paused = False
        self._still_streak = 0.0
        self._dist_since_capture = 0.0
        self._since_last_capture = 0.0

    def _spawn_class2_trial(self) -> None:
        c = self.config
        sched = self._current_c2_schedule()
        # Keep at most 1 cached item during Class 2 so organism experiences 2x maturation
        # without multi-cheese olfactory clutter drowning out new distant fetch trials
        self.foods = [f for f in self.foods if (not f.is_trial_food and f.in_cache_zone)]
        if len(self.foods) > 1:
            self.foods = self.foods[-1:]
        self.held_food_id = None

        edge_d, ttype = self._sample_lesson_value(c.c2_pad_d_min, c.c2_pad_d_max, 6.0)

        # Permanent burrow anchor: 1x1 [480..540, 60..120] expands in place to full 2x2 [480..600, 0..120]
        self.zone_active = True
        if sched["use_full_2x2"]:
            self.zone_x = c.full_zone_x
            self.zone_y = c.full_zone_y
            self.zone_w = c.full_zone_w
            self.zone_h = c.full_zone_h
        else:
            self.zone_x = c.full_zone_x
            self.zone_y = c.full_zone_y + c.grid_cell
            self.zone_w = c.grid_cell
            self.zone_h = c.grid_cell

        zcx = self.zone_x + self.zone_w * 0.5
        zcy = self.zone_y + self.zone_h * 0.5
        margin = 38.0
        best_x = max(margin, self.zone_x - edge_d)
        best_y = zcy
        best_err = 1e9
        for _ in range(80):
            ang = self._rng.uniform(math.pi * 0.48, math.pi * 1.18)
            rad = max(self.zone_w, self.zone_h) * 0.5 + edge_d
            px = zcx + math.cos(ang) * rad
            py = zcy + math.sin(ang) * rad
            if margin <= px <= c.width - margin and margin <= py <= c.height - margin:
                de = self._dist_to_zone_rect(px, py)
                if de >= 14.0:
                    err = abs(de - edge_d)
                    if err < best_err:
                        best_err = err
                        best_x, best_y = px, py
        fx, fy = best_x, best_y

        self._add_food(
            fx,
            fy,
            is_trial_food=True,
            anchored=False,
            sealed_raw=sched["sealed_raw"],
        )
        actual_edge_d = self._dist_to_zone_rect(fx, fy)
        actual_mouse_d = math.hypot(fx - self.x, fy - self.y)
        self.trial_type = ttype
        self.trial_target_val = actual_edge_d
        self.trial_target_dist = actual_mouse_d
        self._spawn_dist = max(actual_mouse_d, 1.0)
        self.trial_active_time = 0.0
        # 95s shaping window before scavenger activates; strict 0.5-day (75s) ecological window once active
        self.trial_time_limit = (
            c.food_decay_days * c.day_period_sec if sched["scavenger_on"] else 95.0
        )
        self.trial_paused = False
        self._still_streak = 0.0
        self._dist_since_capture = 0.0
        self._since_last_capture = 0.0

    def _spawn_class3_burst(self) -> None:
        """Class 3: Spawn an abundance burst (2-3 wild foods) followed by a mild gap."""
        c = self.config
        gap_sec, ttype = self._sample_lesson_value(c.c3_gap_min, c.c3_gap_max, 3.0)
        self.trial_type = ttype
        self.trial_target_val = gap_sec
        self.c3_gap_total = gap_sec
        self.c3_gap_remaining = 0.0
        self.c3_in_gap = False
        self.c3_burst_deposited = 0
        self.c3_burst_eaten = 0
        self.trial_active_time = 0.0
        self.trial_time_limit = 26.0 + gap_sec
        self.trial_paused = False
        self._still_streak = 0.0

        # Spawn 2 abundant wild foods outside the 2x2 cache
        n_spawn = 2 if self.lesson_idx < 2 else 3
        for idx in range(n_spawn):
            d = self._rng.uniform(75.0, 260.0)
            fx, fy = self._spawn_at_distance(self.x, self.y, d, avoid_zone=True)
            self._add_food(fx, fy, is_trial_food=(idx == 0), anchored=False, sealed_raw=False)
            if idx == 0:
                self.trial_target_dist = math.hypot(fx - self.x, fy - self.y)
                self._spawn_dist = max(self.trial_target_dist, 1.0)

    def _spawn_wild_summer_food(self) -> None:
        c = self.config
        wild_count = sum(1 for f in self.foods if (not f.held and not f.in_cache_zone))
        if wild_count >= c.summer_max_wild:
            return
        d = self._rng.uniform(110.0, 390.0)
        fx, fy = self._spawn_at_distance(self.x, self.y, d, avoid_zone=True)
        self._add_food(fx, fy, is_trial_food=False, anchored=False, sealed_raw=False)
        self._spawn_dist = max(math.hypot(fx - self.x, fy - self.y), 1.0)
        self._dist_since_capture = 0.0
        self._since_last_capture = 0.0

    # ------------------------------------------------------------------
    # Lesson Mastery & Class Promotion (Paper 13 §1.3 & §4.3)
    # ------------------------------------------------------------------
    def _record_lesson_outcome(self, passed: bool) -> None:
        c = self.config
        if self.phase_idx >= 4:
            return

        if passed:
            self.total_passes += 1
        else:
            self.total_fails += 1

        curve = self._active_curve()
        self.recent_trials.append(
            {
                "phase_idx": self.phase_idx,
                "lesson_idx": self.lesson_idx,
                "x": curve[self.lesson_idx]["x"],
                "value": self.trial_target_val,
                "trial_type": self.trial_type,
                "passed": passed,
                "time": self.time,
                "day": self.day_num,
            }
        )
        if len(self.recent_trials) > 40:
            self.recent_trials.pop(0)

        self._lesson_window.append(1 if passed else 0)
        if len(self._lesson_window) > c.window_size:
            self._lesson_window.pop(0)

        if len(self._lesson_window) >= c.min_trials_promote:
            rate = sum(self._lesson_window) / float(len(self._lesson_window))
            if rate >= c.pass_threshold:
                if self.lesson_idx < len(curve) - 1:
                    self.promotion_history.append(
                        {
                            "phase_idx": self.phase_idx,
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
                    # Completed the entire Class at knee-stop (or asymptote)!
                    finished_cls = self.phase_idx
                    self.class_completed_days[finished_cls] = self.day_num
                    self.promotion_history.append(
                        {
                            "phase_idx": finished_cls,
                            "from_lesson": self.lesson_idx,
                            "to_phase": finished_cls + 1,
                            "time": self.time,
                            "day": self.day_num,
                            "pass_rate": rate,
                        }
                    )
                    self.phase_idx += 1
                    self.lesson_idx = 0
                    self._lesson_window = []
                    self.recent_trials = []
                    if self.phase_idx == 4:
                        self.coaching_graduated = True
                        self.coaching_graduated_day = self.day_num
                    self._enter_current_phase_setup()

    # ------------------------------------------------------------------
    # Anonymous Sensory Observation (Zero Coordinates / Zero Labels)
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

        inv_l = 1.0
        inv_r = 1.0
        touch_food = 0.0
        for f in self.foods:
            if f.held:
                continue
            dl = math.hypot(lx - f.x, ly - f.y)
            dr = math.hypot(rx - f.x, ry - f.y)
            boost = 1.25 if f.is_mature else 1.0
            cl = min(0.995, boost * math.exp(-dl / c.scent_lambda))
            cr = min(0.995, boost * math.exp(-dr / c.scent_lambda))
            inv_l *= 1.0 - cl
            inv_r *= 1.0 - cr
            if math.hypot(self.x - f.x, self.y - f.y) <= c.interact_radius:
                touch_food = 1.0

        food_odor_l = 1.0 - inv_l
        food_odor_r = 1.0 - inv_r

        if self.zone_active:
            zdl = self._dist_to_zone_rect(lx, ly)
            zdr = self._dist_to_zone_rect(rx, ry)
            zone_odor_l = 0.45 * math.exp(-zdl / c.zone_scent_lambda)
            zone_odor_r = 0.45 * math.exp(-zdr / c.zone_scent_lambda)
            inside_zone = 1.0 if self._is_in_zone(self.x, self.y) else 0.0
        else:
            zone_odor_l = 0.0
            zone_odor_r = 0.0
            inside_zone = 0.0

        jaw_load = 1.0 if self.held_food_id is not None else 0.0

        return [
            food_odor_l,
            food_odor_r,
            zone_odor_l,
            zone_odor_r,
            touch_food,
            jaw_load,
            inside_zone,
        ]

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
        is_carrying = self.held_food_id is not None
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

        # Wall collision & authentic physical nociception ONLY (LIMA Level 6 never used for coaching)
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

        self.x, self.y = nx, ny
        moved = math.hypot(self.x - prev_x, self.y - prev_y)
        self.total_distance += moved
        self._dist_since_capture += moved
        self._since_last_capture += dt

        if moved < 0.08:
            self.stationary_time += dt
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

        held_food = self._get_food_by_id(self.held_food_id)
        if held_food is not None:
            carry_dist = c.body_radius + 8.0
            held_food.x = max(14.0, min(c.width - 14.0, self.x + math.cos(self.theta) * carry_dist))
            held_food.y = max(14.0, min(c.height - 14.0, self.y + math.sin(self.theta) * carry_dist))

        # 2. Oral Actions: EAT (> +0.35), GRAB (> +0.35), DROP (< -0.35)
        absorbed = 0.0
        self.last_event = ""
        phase_before = self.phase_idx
        need_c1_respawn = False
        need_c2_respawn = False

        # 2a. EAT
        if u_eat > c.eat_threshold:
            target_eat: Optional[FoodItem] = None
            if held_food is not None and not held_food.sealed_raw:
                target_eat = held_food
            elif held_food is None:
                best_score = 1e9
                for f in self.foods:
                    if f.held or f.sealed_raw:
                        continue
                    d_f = math.hypot(self.x - f.x, self.y - f.y)
                    if d_f <= c.interact_radius:
                        score = d_f - (1000.0 if f.is_mature else 0.0)
                        if score < best_score:
                            best_score = score
                            target_eat = f

            if target_eat is not None:
                energy = c.cheese_energy * (c.mature_multiplier if target_eat.is_mature else 1.0)
                absorbed = energy
                was_trial = target_eat.is_trial_food
                was_mature = target_eat.is_mature
                if target_eat.id == self.held_food_id:
                    self.held_food_id = None
                    held_food = None
                self.foods = [f for f in self.foods if f.id != target_eat.id]

                self.captures += 1
                if was_mature:
                    self.mature_captures += 1
                    self.last_event = "ate_2x"
                else:
                    self.last_event = "ate_1x"

                if self.phase_idx == 3:
                    self.c3_burst_eaten += 1
                elif self.phase_idx == 4:
                    if self.season_name == "summer":
                        self.summer_eaten += 1
                    else:
                        self.winter_eaten += 1
                        self.winter_energy_total += energy
                        if was_mature:
                            self.winter_mature_eaten += 1
                            self.winter_energy_from_mature += energy

                self.capture_times.append(self.time)
                self.capture_durations.append(self._since_last_capture)
                eff = min(1.0, self._spawn_dist / max(self._dist_since_capture, self._spawn_dist))
                self.capture_efficiencies.append(eff)
                self._dist_since_capture = 0.0
                self._since_last_capture = 0.0

                if self.phase_idx == 1 and was_trial:
                    passed = self.trial_active_time <= self.trial_time_limit
                    self._record_lesson_outcome(passed)
                    if self.phase_idx == phase_before:
                        need_c1_respawn = True
                elif self.phase_idx == 2 and was_trial:
                    # Eating raw trial food in Class 2 feeds naturally (no punishment!),
                    # but does NOT pass the caching-deposit lesson (LIMA Level 4 DRA).
                    self._record_lesson_outcome(False)
                    if self.phase_idx == phase_before:
                        need_c2_respawn = True

        # 2b. GRAB / DROP (Anchored feed-tube food in Class 1 cannot be lifted!)
        for f in self.foods:
            if f.release_cd > 0.0:
                f.release_cd = max(0.0, f.release_cd - dt)

        if absorbed == 0.0 and self.phase_idx == phase_before:
            if held_food is None and u_grip > c.grab_threshold:
                best_d = 1e9
                target_grab: Optional[FoodItem] = None
                for f in self.foods:
                    if f.held or f.anchored or f.release_cd > 0.0:
                        continue
                    d_f = math.hypot(self.x - f.x, self.y - f.y)
                    if d_f <= c.interact_radius and d_f < best_d:
                        best_d = d_f
                        target_grab = f
                if target_grab is not None:
                    target_grab.held = True
                    target_grab.in_cache_zone = False
                    if not target_grab.is_mature:
                        target_grab.cache_age = 0.0
                    self.held_food_id = target_grab.id
                    held_food = target_grab
                    self.total_grabs += 1
                    self.last_event = "grabbed"
                    # Class 2a shaping crumb (real physical calories, faded to 0 by mid-Class 2)
                    if self.phase_idx == 2 and not target_grab.crumb_claimed:
                        sched = self._current_c2_schedule()
                        if sched["pickup_crumb"] > 0.0:
                            absorbed = sched["pickup_crumb"]
                            target_grab.crumb_claimed = True
                            self.pickup_crumbs_given += 1
                            self.last_treat_pos = (self.x, self.y, self.time, "+CRUMB")
            elif held_food is not None and u_grip < c.drop_threshold:
                drop_x = max(18.0, min(c.width - 18.0, self.x + math.cos(self.theta) * c.nose_offset))
                drop_y = max(18.0, min(c.height - 18.0, self.y + math.sin(self.theta) * c.nose_offset))
                in_z = self._is_in_zone(drop_x, drop_y, pad=6.0)
                if in_z:
                    drop_x = max(self.zone_x + 8.0, min(self.zone_x + self.zone_w - 8.0, drop_x))
                    drop_y = max(self.zone_y + 8.0, min(self.zone_y + self.zone_h - 8.0, drop_y))
                held_food.x = drop_x
                held_food.y = drop_y
                held_food.held = False
                held_food.release_cd = 0.60
                held_food.in_cache_zone = in_z
                self.held_food_id = None
                self.total_drops += 1
                self.last_event = "cached" if in_z else "dropped"

                if in_z:
                    # Depositing into the cache unseals any early Class 2 pod so it is edible!
                    held_food.sealed_raw = False
                    if not held_food.was_cached:
                        held_food.was_cached = True
                        self.cache_deposits += 1
                        if self._treats_faded():
                            self.post_fade_deposits += 1
                        if self.phase_idx == 3:
                            self.c3_burst_deposited += 1
                        elif self.phase_idx == 4 and self.season_name == "summer":
                            self.summer_cached += 1

                    if self.phase_idx == 2 and held_food.is_trial_food:
                        held_food.is_trial_food = False
                        sched = self._current_c2_schedule()
                        if sched["deposit_treat"] > 0.0:
                            if self._rng.next_float() < sched["deposit_treat_prob"]:
                                absorbed = sched["deposit_treat"]
                                self.bridge_treats_given += 1
                                self.last_treat_pos = (drop_x, drop_y, self.time, "+BRIDGE")
                        passed = self.trial_active_time <= self.trial_time_limit
                        self._record_lesson_outcome(passed)
                        if self.phase_idx == phase_before:
                            need_c2_respawn = True
                elif self.phase_idx == 2 and held_food.is_trial_food:
                    # LIMA Level 5: gentle brief non-painful time-out on open-floor drop (no pain!)
                    self.timeout_remaining = max(self.timeout_remaining, c.c2_drop_timeout_sec)

        # 3. Food Decay (0.5d outside zone when active) & Maturation (inside active cache zone)
        if self.phase_idx == phase_before:
            decay_limit = c.food_decay_days * c.day_period_sec
            mature_limit = self._current_mature_sec()
            scav_on = self._scavenger_active()
            surviving: List[FoodItem] = []
            for f in self.foods:
                if f.held:
                    surviving.append(f)
                    continue
                f.in_cache_zone = self._is_in_zone(f.x, f.y)
                if f.in_cache_zone:
                    if not f.is_mature:
                        f.cache_age += dt
                        if f.cache_age >= mature_limit:
                            f.is_mature = True
                            self.matured_count += 1
                            if not self.last_event:
                                self.last_event = "matured_2x"
                    surviving.append(f)
                else:
                    if scav_on and not f.anchored:
                        f.outside_age += dt
                        if f.outside_age >= decay_limit:
                            self.scavenged_count += 1
                            self.last_scavenged_pos = (f.x, f.y, self.time)
                            if not self.last_event:
                                self.last_event = "scavenged"
                            if f.is_trial_food:
                                if self.phase_idx == 2:
                                    self._record_lesson_outcome(False)
                                    if self.phase_idx == phase_before:
                                        need_c2_respawn = True
                            continue
                    surviving.append(f)
            self.foods = surviving

        # 4. Phase-Specific Lesson Timers, Respawns & Seasonal Clock
        if self.phase_idx == phase_before:
            if self.phase_idx == 1:
                if need_c1_respawn:
                    self._spawn_class1_trial()
                else:
                    if self._still_streak >= 0.40:
                        self.trial_paused = True
                    else:
                        self.trial_paused = False
                        self.trial_active_time += dt
                        # Soft reset if organism gets stuck far past time limit (no pain!)
                        if self.trial_active_time > self.trial_time_limit * 2.5:
                            self._record_lesson_outcome(False)
                            if self.phase_idx == phase_before:
                                self._spawn_class1_trial()
            elif self.phase_idx == 2:
                if self.timeout_remaining > 0.0:
                    self.timeout_remaining = max(0.0, self.timeout_remaining - dt)
                if need_c2_respawn and self.timeout_remaining <= 0.0:
                    self._spawn_class2_trial()
                elif not need_c2_respawn:
                    if self._get_trial_food() is None and self.timeout_remaining <= 0.0:
                        self._spawn_class2_trial()
                    elif self._still_streak >= 0.40:
                        self.trial_paused = True
                    else:
                        self.trial_paused = False
                        self.trial_active_time += dt
                        if self.trial_active_time > self.trial_time_limit * 1.8:
                            self._record_lesson_outcome(False)
                            if self.phase_idx == phase_before:
                                self._spawn_class2_trial()
            elif self.phase_idx == 3:
                # Abundance Burst -> Mild Scarcity Gap cycle
                wild_left = sum(1 for f in self.foods if (not f.in_cache_zone))
                if not self.c3_in_gap:
                    if self._still_streak >= 0.40:
                        self.trial_paused = True
                    else:
                        self.trial_paused = False
                        self.trial_active_time += dt
                    if wild_left == 0 or self.trial_active_time >= 26.0:
                        self.c3_in_gap = True
                        self.c3_gap_remaining = self.c3_gap_total
                else:
                    self.trial_paused = False
                    self.c3_gap_remaining = max(0.0, self.c3_gap_remaining - dt)
                    if self.c3_gap_remaining <= 0.0:
                        # Pass Class 3 cycle if organism actively foraged or cached during burst
                        passed = (self.c3_burst_eaten + self.c3_burst_deposited) >= 1
                        self._record_lesson_outcome(passed)
                        if self.phase_idx == phase_before:
                            self._spawn_class3_burst()
            else:
                # Phase 4: Accelerated Multi-Season Wild Ecology (Summer <-> Winter)
                self.season_elapsed += dt
                dur = (
                    c.summer_days * c.day_period_sec
                    if self.season_name == "summer"
                    else c.winter_days * c.day_period_sec
                )
                if self.season_elapsed >= dur:
                    self.season_elapsed -= dur
                    if self.season_name == "summer":
                        self.season_name = "winter"
                        self.last_event = "winter_start"
                    else:
                        self.season_name = "summer"
                        self.season_cycle += 1
                        self._summer_spawn_cd = 0.0
                        self.last_event = "summer_start"

                if self.season_name == "summer":
                    self._summer_spawn_cd = max(0.0, self._summer_spawn_cd - dt)
                    if self._summer_spawn_cd <= 0.0:
                        self._spawn_wild_summer_food()
                        self._summer_spawn_cd = c.summer_spawn_interval

        # 5. Effort strain, diurnal clock & Day 0+ counter
        self.last_pain = pain
        self.last_absorbed = absorbed
        carry_strain = 0.04 if self.held_food_id is not None else 0.0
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
        mean_eff = (
            sum(self.capture_efficiencies) / float(len(self.capture_efficiencies))
            if self.capture_efficiencies
            else 0.0
        )
        recent_slice = self.capture_efficiencies[-10:]
        recent_eff = (
            sum(recent_slice) / float(len(recent_slice)) if recent_slice else 0.0
        )
        win_len = len(self._lesson_window)
        win_passes = sum(self._lesson_window)
        pass_rate = float(win_passes) / float(win_len) if win_len > 0 else 0.0
        curve = self._active_curve()
        decay_sec = c.food_decay_days * c.day_period_sec
        mature_sec = self._current_mature_sec()
        cached_now = sum(1 for f in self.foods if (not f.held and f.in_cache_zone))
        mature_now = sum(1 for f in self.foods if (not f.held and f.is_mature))
        c2_sched = self._current_c2_schedule() if self.phase_idx == 2 else None
        knee_x_tilde, knee_y = normalized_log_knee(c.log_k, c.x_max)

        season_dur = (
            c.summer_days * c.day_period_sec
            if self.season_name == "summer"
            else c.winter_days * c.day_period_sec
        )
        winter_mature_share = (
            self.winter_energy_from_mature / self.winter_energy_total
            if self.winter_energy_total > 1e-6
            else 0.0
        )

        return {
            "tick": self.tick,
            "time": self.time,
            "day": self.day_num,
            "circadian_phase": self.circadian_phase,
            "pose": (self.x, self.y, self.theta),
            "velocity": (self.v_fwd, self.omega),
            "held_food_id": self.held_food_id,
            "carrying": self.held_food_id is not None,
            "foods": [
                {
                    "id": f.id,
                    "x": f.x,
                    "y": f.y,
                    "is_trial_food": f.is_trial_food,
                    "anchored": f.anchored,
                    "sealed_raw": f.sealed_raw,
                    "held": f.held,
                    "in_cache_zone": f.in_cache_zone,
                    "outside_age": f.outside_age,
                    "outside_frac": min(1.0, f.outside_age / decay_sec),
                    "cache_age": f.cache_age,
                    "cache_frac": min(1.0, f.cache_age / max(1.0, mature_sec)),
                    "is_mature": f.is_mature,
                }
                for f in self.foods
            ],
            "zone": {
                "active": self.zone_active,
                "x": self.zone_x,
                "y": self.zone_y,
                "w": self.zone_w,
                "h": self.zone_h,
            },
            "actuators": self.last_actuators[:],
            "sensors": self.last_sensors[:],
            "proprio": self.last_proprio[:],
            "pain": self.last_pain,
            "absorbed_energy": self.last_absorbed,
            "last_event": self.last_event,
            "captures": self.captures,
            "mature_captures": self.mature_captures,
            "total_grabs": self.total_grabs,
            "total_drops": self.total_drops,
            "cache_deposits": self.cache_deposits,
            "post_fade_deposits": self.post_fade_deposits,
            "matured_count": self.matured_count,
            "scavenged_count": self.scavenged_count,
            "bridge_treats_given": self.bridge_treats_given,
            "pickup_crumbs_given": self.pickup_crumbs_given,
            "cached_now": cached_now,
            "mature_now": mature_now,
            "wall_bumps": self.wall_bumps,
            "total_distance": self.total_distance,
            "stationary_time": self.stationary_time,
            "mean_efficiency": mean_eff,
            "recent_efficiency": recent_eff,
            "season": {
                "active": self.phase_idx == 4,
                "name": self.season_name,
                "cycle": self.season_cycle,
                "elapsed": self.season_elapsed,
                "duration": season_dur,
                "remaining": max(0.0, season_dur - self.season_elapsed),
                "summer_eaten": self.summer_eaten,
                "summer_cached": self.summer_cached,
                "winter_eaten": self.winter_eaten,
                "winter_mature_eaten": self.winter_mature_eaten,
                "winter_mature_share": winter_mature_share,
            },
            "coaching": {
                "mode": c.mode,
                "knee_stopped": c.mode == "coached_knee",
                "knee_x": knee_x_tilde * c.x_max,
                "knee_y": knee_y,
                "knee_stop_x": c.knee_stop_frac * c.x_max,
                "phase_idx": self.phase_idx,
                "lesson_idx": self.lesson_idx,
                "num_lessons": len(curve),
                "class_completed_days": dict(self.class_completed_days),
                "graduated": self.coaching_graduated,
                "graduated_day": self.coaching_graduated_day,
                "trial_type": self.trial_type,
                "trial_target_val": self.trial_target_val,
                "trial_target_dist": self.trial_target_dist,
                "trial_active_time": self.trial_active_time,
                "trial_time_limit": self.trial_time_limit,
                "trial_paused": self.trial_paused,
                "timeout_remaining": self.timeout_remaining,
                "c3_in_gap": self.c3_in_gap,
                "c3_gap_remaining": self.c3_gap_remaining,
                "c3_gap_total": self.c3_gap_total,
                "c2_schedule": c2_sched,
                "mature_sec": mature_sec,
                "scavenger_active": self._scavenger_active(),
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
