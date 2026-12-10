"""Blind Foraging, Carrying & 2x Cache Maturation Test-Bench World (Canonical Python).

Zero-cheat design (iteration of World 01):
- Interacts with the agent ONLY via `BlackBoxAgent.step(Observation) -> Action`.
- Never accesses organism internals, weights, neuromodulators, or sleep flags.
- Port contract: `PortConfig(num_actuators=4, num_sensors=7, num_proprio=4)`:
    * actuators[4]: [wheel_L, wheel_R, jaw_grip, bite_eat] in [-1, 1]
    * sensors[7]:   [food_odor_L, food_odor_R, zone_odor_L, zone_odor_R,
                     snout_food_touch, jaw_load_contact, inside_zone_floor]
    * proprio[4]:   [v_fwd/max_speed, omega/max_turn, jaw_grip_pos, bite_jaw_pos]
- World-side mechanics (100% hidden from organism semantics):
    1. Explicit oral actions:
       - Grab (`u_grip > +0.35`) picks up touched food (zero reward); while carrying,
         movement speed is scaled by `carry_speed_scale` (0.70) inside world physics.
       - Drop (`u_grip < -0.35`) releases carried food at the snout (zero reward).
       - Eat (`u_eat > +0.35`) consumes held or touched food and delivers real
         `absorbed_energy` (ONLY eating feeds the organism).
    2. 2x2 grid-cell (120x120 px) Maturation / Cache Zone:
       - Wild food NEVER spawns inside this region.
       - Unheld food resting inside this region is safe from scavengers and
         matures after 1.0 simulated day (150 s) to provide 2x energy (0.72).
    3. Scavenger Decay (0.5 simulated days = 75 s):
       - Unheld food outside the 2x2 zone maintains full value for 0.5 days,
         then disappears (narratively eaten by an unseen scavenger).
    4. Two-Program Parental Logarithmic Curriculum (P1 Distance -> P2 Wait Scarcity)
       carried over directly from World 01, plus Unstructured baseline mode.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from organism.python.interface import BlackBoxAgent, Observation, PortConfig
from organism.python.prng import Mulberry32


@dataclass
class FoodItem:
    id: int
    x: float
    y: float
    is_wild_trial: bool = False
    held: bool = False
    in_cache_zone: bool = False
    outside_age: float = 0.0
    cache_age: float = 0.0
    is_mature: bool = False


@dataclass(frozen=True)
class ForagingCacheConfig:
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
    zone_scent_lambda: float = 100.0
    cheese_energy: float = 0.36
    mature_multiplier: float = 2.0
    day_period_sec: float = 150.0
    food_decay_days: float = 0.5
    cache_mature_days: float = 1.0
    grab_threshold: float = 0.35
    drop_threshold: float = -0.35
    eat_threshold: float = 0.35
    # 2x2 grid-cell maturation zone (120x120 px at top-right cols 8..10, rows 0..2)
    zone_x: float = 480.0
    zone_y: float = 0.0
    zone_w: float = 120.0
    zone_h: float = 120.0
    max_foods: int = 16
    dt: float = 1.0 / 60.0
    seed: int = 505

    # Two-Program Parental Logarithmic Curriculum (world-side coaching ONLY!)
    curriculum: bool = True
    start_program: int = 1
    num_classes: int = 10
    x_max: float = 100.0
    log_k: float = 0.08
    spacing_power: float = 2.0
    # Program 1: Distance difficulty (px)
    d_min: float = 30.0
    d_max: float = 430.0
    # Program 2: Temporal Scarcity wait difficulty (seconds; 450s = 3.0 simulated days)
    p2_delay_min: float = 0.0
    p2_delay_max: float = 450.0
    p2_log_k: float = 0.08
    p2_spacing_power: float = 2.0
    p2_min_dist: float = 165.0
    p2_max_dist: float = 430.0
    # Shared C-grade mastery & anti-overfitting trial mix
    pass_threshold: float = 0.70
    window_size: int = 10
    min_trials_promote: int = 7
    variance_frac: float = 0.08
    curveball_prob: float = 0.15
    zinger_prob: float = 0.07


def build_curriculum_curve(c: ForagingCacheConfig) -> List[Dict[str, float]]:
    """Program 1 curve: logarithmic distance y(x) from d_min to d_max, densely clustered near x=0."""
    denom = math.log(1.0 + c.log_k * c.x_max)
    pts: List[Dict[str, float]] = []
    n = max(2, c.num_classes)
    for idx in range(n):
        frac = float(idx) / float(n - 1)
        x_val = c.x_max * (frac ** c.spacing_power)
        y_frac = math.log(1.0 + c.log_k * x_val) / denom
        dist = c.d_min + (c.d_max - c.d_min) * y_frac
        pts.append({"class_idx": idx, "x": x_val, "dist": dist, "value": dist})
    return pts


def build_program2_curve(c: ForagingCacheConfig) -> List[Dict[str, float]]:
    """Program 2 curve: logarithmic wait delay y(x) from 0s (immediate) to p2_delay_max (multi-day)."""
    denom = math.log(1.0 + c.p2_log_k * c.x_max)
    pts: List[Dict[str, float]] = []
    n = max(2, c.num_classes)
    for idx in range(n):
        frac = float(idx) / float(n - 1)
        x_val = c.x_max * (frac ** c.p2_spacing_power)
        y_frac = math.log(1.0 + c.p2_log_k * x_val) / denom
        delay = c.p2_delay_min + (c.p2_delay_max - c.p2_delay_min) * y_frac
        pts.append(
            {
                "class_idx": idx,
                "x": x_val,
                "delay": delay,
                "days": delay / c.day_period_sec,
                "value": delay,
            }
        )
    return pts


class ForagingCacheWorld:
    """Enclosed 2D foraging arena with explicit grab/drop/eat effectors, 0.7x carry
    speed penalty, 2x2 maturation cache zone (1.0d -> 2x energy), and 0.5d
    scavenger disappearance outside the cache."""

    PORT_SPEC = PortConfig(num_actuators=4, num_sensors=7, num_proprio=4)

    def __init__(self, config: ForagingCacheConfig | None = None) -> None:
        self.config = config or ForagingCacheConfig()
        self._rng = Mulberry32(self.config.seed)
        self._p1_curve: List[Dict[str, float]] = build_curriculum_curve(self.config)
        self._p2_curve: List[Dict[str, float]] = build_program2_curve(self.config)
        self.reset()

    def reset(self, seed: int | None = None) -> None:
        if seed is not None:
            self._rng = Mulberry32(seed)
        else:
            self._rng = Mulberry32(self.config.seed)

        c = self.config
        self._p1_curve = build_curriculum_curve(c)
        self._p2_curve = build_program2_curve(c)
        self.tick: int = 0
        self.time: float = 0.0
        self._initial_phase: float = 0.15  # Start mid-morning of Day 0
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

        # Food & carrying state
        self._next_food_id: int = 1
        self.foods: List[FoodItem] = []
        self.held_food_id: Optional[int] = None
        self.last_event: str = ""
        self.last_scavenged_pos: Optional[Tuple[float, float, float]] = None

        # Parental Curriculum State (world-only — NEVER exposed to organism!)
        self.program_idx: int = 2 if c.start_program == 2 else 1
        self.program1_completed: bool = self.program_idx > 1
        self.program1_completed_time: Optional[float] = None
        self.program1_completed_day: Optional[int] = None
        self.class_idx: int = 0
        self.graduated: bool = False
        self._class_window: List[int] = []
        self.promotion_history: List[Dict[str, Any]] = []
        self.trial_type: str = "standard"
        self.trial_target_dist: float = c.d_min
        self.trial_target_delay: float = 0.0
        self.trial_active_time: float = 0.0
        self.trial_time_limit: float = 9.0
        self.trial_paused: bool = False
        self._still_streak: float = 0.0
        self.total_passes: int = 0
        self.total_fails: int = 0
        self.recent_trials: List[Dict[str, Any]] = []

        # Wild spawn / Program 2 wait timer
        self.cheese_present: bool = False
        self.wait_remaining: float = 0.0
        self.wait_total: float = 0.0
        self._spawn_dist: float = 0.0
        self._spawn_next_wild_food()

        # Latest external world-observable signals
        self.last_actuators: List[float] = [0.0, 0.0, 0.0, 0.0]
        self.last_sensors: List[float] = [0.0] * 7
        self.last_proprio: List[float] = [0.0] * 4
        self.last_pain: float = 0.0
        self.last_absorbed: float = 0.0
        self.last_strain: float = 0.0

        # World-only external telemetry
        self.captures: int = 0
        self.mature_captures: int = 0
        self.total_grabs: int = 0
        self.total_drops: int = 0
        self.cache_deposits: int = 0
        self.matured_count: int = 0
        self.scavenged_count: int = 0
        self.capture_times: List[float] = []
        self.capture_durations: List[float] = []
        self.capture_efficiencies: List[float] = []
        self.wall_bumps: int = 0
        self.total_distance: float = 0.0
        self.stationary_time: float = 0.0
        self._since_last_capture: float = 0.0
        self._dist_since_capture: float = 0.0
        self._was_bumping: bool = False
        self.trail: List[Tuple[float, float]] = [(self.x, self.y)]

    # ------------------------------------------------------------------
    # Spatial & Zone Geometry Helpers
    # ------------------------------------------------------------------
    def _is_in_zone(self, px: float, py: float, pad: float = 0.0) -> bool:
        c = self.config
        return (
            (c.zone_x - pad) <= px <= (c.zone_x + c.zone_w + pad)
            and (c.zone_y - pad) <= py <= (c.zone_y + c.zone_h + pad)
        )

    def _dist_to_zone_rect(self, px: float, py: float) -> float:
        c = self.config
        dx = max(c.zone_x - px, 0.0, px - (c.zone_x + c.zone_w))
        dy = max(c.zone_y - py, 0.0, py - (c.zone_y + c.zone_h))
        return math.hypot(dx, dy)

    def _get_food_by_id(self, food_id: Optional[int]) -> Optional[FoodItem]:
        if food_id is None:
            return None
        for f in self.foods:
            if f.id == food_id:
                return f
        return None

    def _get_wild_trial_food(self) -> Optional[FoodItem]:
        for f in self.foods:
            if f.is_wild_trial:
                return f
        return None

    def _active_curve(self) -> List[Dict[str, float]]:
        return self._p1_curve if self.program_idx == 1 else self._p2_curve

    def _clamp_inside_margin(self, px: float, py: float, margin: float) -> Tuple[float, float]:
        c = self.config
        cx = max(margin, min(c.width - margin, px))
        cy = max(margin, min(c.height - margin, py))
        return cx, cy

    def _spawn_at_distance(self, target_dist: float) -> Tuple[float, float]:
        """Place wild food near Euclidean distance `target_dist` strictly OUTSIDE the 2x2 zone."""
        c = self.config
        margin = 38.0
        zone_pad = c.cheese_radius + 8.0
        best_x, best_y = margin, c.height - margin
        best_err = 1e9

        for _ in range(64):
            ang = self._rng.uniform(-math.pi, math.pi)
            px = self.x + math.cos(ang) * target_dist
            py = self.y + math.sin(ang) * target_dist
            if (
                margin <= px <= c.width - margin
                and margin <= py <= c.height - margin
                and not self._is_in_zone(px, py, pad=zone_pad)
            ):
                return px, py
            cx, cy = self._clamp_inside_margin(px, py, margin)
            if not self._is_in_zone(cx, cy, pad=zone_pad):
                err = abs(math.hypot(cx - self.x, cy - self.y) - target_dist)
                if err < best_err:
                    best_err = err
                    best_x, best_y = cx, cy

        for cx, cy in (
            (margin, margin),
            (margin, c.height - margin),
            (c.width - margin, c.height - margin),
            (c.width * 0.5, c.height - margin),
        ):
            if not self._is_in_zone(cx, cy, pad=zone_pad):
                err = abs(math.hypot(cx - self.x, cy - self.y) - target_dist)
                if err < best_err:
                    best_err = err
                    best_x, best_y = cx, cy

        return best_x, best_y

    # ------------------------------------------------------------------
    # Two-Program Parental Logarithmic Curriculum
    # ------------------------------------------------------------------
    def _sample_program1_distance(self) -> Tuple[float, str]:
        c = self.config
        cur = self._p1_curve[self.class_idx]
        mu = cur["dist"]
        sigma = max(6.0, c.variance_frac * mu)

        u = self._rng.next_float()
        if self.class_idx > 0 and u < c.curveball_prob:
            hi = max(c.d_min + 8.0, 0.55 * mu)
            d = self._rng.uniform(c.d_min, hi)
            return d, "curveball"
        if self.class_idx < len(self._p1_curve) - 1 and u < c.curveball_prob + c.zinger_prob:
            lo = min(c.d_max, mu + 65.0)
            hi = min(c.d_max, mu + 150.0)
            d = self._rng.uniform(lo, max(lo, hi))
            return d, "zinger"

        d = mu + self._rng.gaussian() * sigma
        d = max(c.d_min, min(c.d_max, d))
        return d, "standard"

    def _sample_program2_delay(self) -> Tuple[float, str]:
        c = self.config
        cur = self._p2_curve[self.class_idx]
        mu = cur["delay"]
        sigma = max(2.0, c.variance_frac * mu) if mu > 0.0 else 0.0

        u = self._rng.next_float()
        if self.class_idx > 0 and u < c.curveball_prob:
            hi = max(c.p2_delay_min + 5.0, 0.55 * mu)
            delay = self._rng.uniform(c.p2_delay_min, hi)
            return delay, "curveball"
        if self.class_idx < len(self._p2_curve) - 1 and u < c.curveball_prob + c.zinger_prob:
            lo = min(c.p2_delay_max, mu + 45.0)
            hi = min(c.p2_delay_max, mu + 120.0)
            delay = self._rng.uniform(lo, max(lo, hi))
            return delay, "zinger"

        if mu <= 0.0:
            return 0.0, "standard"
        delay = mu + self._rng.gaussian() * sigma
        delay = max(c.p2_delay_min, min(c.p2_delay_max, delay))
        return delay, "standard"

    def _place_wild_food_now(self, target_dist: float) -> None:
        c = self.config
        fx, fy = self._spawn_at_distance(target_dist)
        if len(self.foods) >= c.max_foods:
            # Remove oldest unheld cached item only if arena hits absolute cap
            for idx, f in enumerate(self.foods):
                if not f.held and not f.is_wild_trial:
                    self.foods.pop(idx)
                    break

        item = FoodItem(
            id=self._next_food_id,
            x=fx,
            y=fy,
            is_wild_trial=True,
            held=False,
            in_cache_zone=False,
            outside_age=0.0,
            cache_age=0.0,
            is_mature=False,
        )
        self._next_food_id += 1
        self.foods.append(item)

        self.cheese_present = True
        self.wait_remaining = 0.0
        self.wait_total = 0.0
        actual_d = math.hypot(fx - self.x, fy - self.y)
        self._spawn_dist = max(actual_d, 1.0)
        self.trial_target_dist = actual_d
        self.trial_active_time = 0.0
        # Generous C-grade speed window (accounts for explicit bite/eat action);
        # wild food physically remains up to 0.5 days (75 s) until eaten, cached, or scavenged.
        self.trial_time_limit = 10.0 + actual_d / 20.0
        self.trial_paused = False
        self._still_streak = 0.0
        self._dist_since_capture = 0.0
        self._since_last_capture = 0.0

    def _spawn_next_wild_food(self) -> None:
        c = self.config
        if not c.curriculum:
            self.trial_type = "random"
            self.trial_target_delay = 0.0
            d = self._rng.uniform(165.0, 430.0)
            self._place_wild_food_now(d)
            return

        if self.program_idx == 1:
            target_d, ttype = self._sample_program1_distance()
            self.trial_type = ttype
            self.trial_target_delay = 0.0
            self._place_wild_food_now(target_d)
        else:
            delay, ttype = self._sample_program2_delay()
            self.trial_type = ttype
            self.trial_target_delay = delay
            if delay <= 0.05:
                d = self._rng.uniform(c.p2_min_dist, c.p2_max_dist)
                self._place_wild_food_now(d)
            else:
                self.cheese_present = False
                self.wait_remaining = delay
                self.wait_total = delay
                self.trial_active_time = 0.0
                self.trial_paused = False
                self._still_streak = 0.0

    def _record_trial_outcome(self, passed: bool) -> None:
        c = self.config
        if not c.curriculum:
            return

        if passed:
            self.total_passes += 1
        else:
            self.total_fails += 1

        curve = self._active_curve()
        trial_val = self.trial_target_delay if self.program_idx == 2 else self.trial_target_dist
        self.recent_trials.append(
            {
                "program_idx": self.program_idx,
                "class_idx": self.class_idx,
                "x": curve[self.class_idx]["x"],
                "dist": self.trial_target_dist,
                "delay": self.trial_target_delay,
                "value": trial_val,
                "trial_type": self.trial_type,
                "passed": passed,
                "time": self.time,
                "day": self.day_num,
            }
        )
        if len(self.recent_trials) > 40:
            self.recent_trials.pop(0)

        self._class_window.append(1 if passed else 0)
        if len(self._class_window) > c.window_size:
            self._class_window.pop(0)

        if len(self._class_window) >= c.min_trials_promote:
            rate = sum(self._class_window) / float(len(self._class_window))
            if rate >= c.pass_threshold:
                if self.class_idx < len(curve) - 1:
                    self.promotion_history.append(
                        {
                            "program_idx": self.program_idx,
                            "from_class": self.class_idx,
                            "to_class": self.class_idx + 1,
                            "time": self.time,
                            "day": self.day_num,
                            "pass_rate": rate,
                        }
                    )
                    self.class_idx += 1
                    self._class_window = []
                elif self.program_idx == 1:
                    self.program1_completed = True
                    self.program1_completed_time = self.time
                    self.program1_completed_day = self.day_num
                    self.promotion_history.append(
                        {
                            "program_idx": 1,
                            "from_class": self.class_idx,
                            "to_class": 0,
                            "to_program": 2,
                            "time": self.time,
                            "day": self.day_num,
                            "pass_rate": rate,
                        }
                    )
                    self.program_idx = 2
                    self.class_idx = 0
                    self._class_window = []
                    self.recent_trials = []
                elif not self.graduated:
                    self.graduated = True
                    self.promotion_history.append(
                        {
                            "program_idx": 2,
                            "from_class": self.class_idx,
                            "to_class": self.class_idx,
                            "time": self.time,
                            "day": self.day_num,
                            "pass_rate": rate,
                            "graduated": True,
                        }
                    )

    # ------------------------------------------------------------------
    # Anonymous Sensory Observation (Zero Coordinates / Zero Labels)
    # ------------------------------------------------------------------
    def _nose_positions(self) -> Tuple[Tuple[float, float], Tuple[float, float]]:
        c = self.config
        la = self.theta - c.nose_angle
        ra = self.theta + c.nose_angle
        lx = self.x + math.cos(la) * c.nose_offset
        ly = self.y + math.sin(la) * c.nose_offset
        rx = self.x + math.cos(ra) * c.nose_offset
        ry = self.y + math.sin(ra) * c.nose_offset
        return (lx, ly), (rx, ry)

    def _compute_sensors(self) -> List[float]:
        c = self.config
        (lx, ly), (rx, ry) = self._nose_positions()

        # Probabilistic sum across all UNHELD ground foods: 1 - prod(1 - c_i)
        # Matured 2x foods emit a 1.25x richer scent (clamped to 1.0).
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

        # Bilateral ambient substrate odor from the 2x2 maturation region
        zdl = self._dist_to_zone_rect(lx, ly)
        zdr = self._dist_to_zone_rect(rx, ry)
        zone_odor_l = 0.65 * math.exp(-zdl / c.zone_scent_lambda)
        zone_odor_r = 0.65 * math.exp(-zdr / c.zone_scent_lambda)

        jaw_load = 1.0 if self.held_food_id is not None else 0.0
        inside_zone = 1.0 if self._is_in_zone(self.x, self.y) else 0.0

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
        """Advance physics by one tick, interacting with `agent` ONLY via `BlackBoxAgent.step`."""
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

        # 1. Locomotion dynamics (world-side 0.7x carry speed scalar when holding food!)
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

        # Wall collision & nociceptive pain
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

        # Update carried food coordinates right in front of snout
        held_food = self._get_food_by_id(self.held_food_id)
        if held_food is not None:
            carry_dist = c.body_radius + 8.0
            held_food.x = max(14.0, min(c.width - 14.0, self.x + math.cos(self.theta) * carry_dist))
            held_food.y = max(14.0, min(c.height - 14.0, self.y + math.sin(self.theta) * carry_dist))

        # 2. Explicit Oral Effectors: EAT (> +0.35), GRAB (> +0.35), DROP (< -0.35)
        absorbed = 0.0
        need_next_wild = False
        self.last_event = ""

        # 2a. EAT takes priority over grab if both are active
        if u_eat > c.eat_threshold:
            target_eat: Optional[FoodItem] = held_food
            if target_eat is None:
                # Find closest reachable ground food (preferring mature 2x if overlapping)
                best_score = 1e9
                for f in self.foods:
                    if f.held:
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
                was_wild = target_eat.is_wild_trial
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

                self.capture_times.append(self.time)
                self.capture_durations.append(self._since_last_capture)
                eff = min(1.0, self._spawn_dist / max(self._dist_since_capture, self._spawn_dist))
                self.capture_efficiencies.append(eff)

                if was_wild:
                    self.cheese_present = False
                    if c.curriculum:
                        passed = self.trial_active_time <= self.trial_time_limit
                        self._record_trial_outcome(passed=passed)
                    need_next_wild = True
                else:
                    self._dist_since_capture = 0.0
                    self._since_last_capture = 0.0

        # 2b. GRAB / DROP (strictly ZERO reward!)
        if absorbed == 0.0:
            if held_food is None and u_grip > c.grab_threshold:
                best_d = 1e9
                target_grab: Optional[FoodItem] = None
                for f in self.foods:
                    if f.held:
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
            elif held_food is not None and u_grip < c.drop_threshold:
                drop_x = max(18.0, min(c.width - 18.0, self.x + math.cos(self.theta) * c.nose_offset))
                drop_y = max(18.0, min(c.height - 18.0, self.y + math.sin(self.theta) * c.nose_offset))
                held_food.x = drop_x
                held_food.y = drop_y
                held_food.held = False
                in_z = self._is_in_zone(drop_x, drop_y)
                held_food.in_cache_zone = in_z
                self.held_food_id = None
                self.total_drops += 1
                self.last_event = "cached" if in_z else "dropped"

                if in_z:
                    self.cache_deposits += 1
                    if held_food.is_wild_trial:
                        # Securing wild food inside the 2x2 cache completes the wild trial
                        # and frees the wild spawner while the cached item matures for 1 day!
                        held_food.is_wild_trial = False
                        self.cheese_present = False
                        if c.curriculum:
                            passed = self.trial_active_time <= self.trial_time_limit
                            self._record_trial_outcome(passed=passed)
                        need_next_wild = True

        # 3. Food Decay (0.5d outside zone) & Maturation (1.0d inside 2x2 zone)
        decay_limit = c.food_decay_days * c.day_period_sec
        mature_limit = c.cache_mature_days * c.day_period_sec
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
                f.outside_age += dt
                if f.outside_age >= decay_limit:
                    # Unseen scavenger ate the unprotected food!
                    self.scavenged_count += 1
                    self.last_scavenged_pos = (f.x, f.y, self.time)
                    if not self.last_event:
                        self.last_event = "scavenged"
                    if f.is_wild_trial:
                        self.cheese_present = False
                        if c.curriculum:
                            self._record_trial_outcome(passed=False)
                        need_next_wild = True
                else:
                    surviving.append(f)
        self.foods = surviving

        # 4. Wild Spawn / Program 2 Scarcity Countdown & Active Trial Clock
        if need_next_wild:
            self._spawn_next_wild_food()
        elif not self.cheese_present:
            self.wait_remaining = max(0.0, self.wait_remaining - dt)
            if self.wait_remaining <= 0.0:
                d = self._rng.uniform(c.p2_min_dist, c.p2_max_dist)
                self._place_wild_food_now(d)
        else:
            # Wild food exists (either on ground or currently held)
            if self._still_streak >= 0.40:
                self.trial_paused = True
            else:
                self.trial_paused = False
                self.trial_active_time += dt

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
        mean_dur = (
            sum(self.capture_durations) / float(len(self.capture_durations))
            if self.capture_durations
            else 0.0
        )
        win_len = len(self._class_window)
        win_passes = sum(self._class_window)
        pass_rate = float(win_passes) / float(win_len) if win_len > 0 else 0.0
        curve = self._active_curve()
        decay_sec = c.food_decay_days * c.day_period_sec
        mature_sec = c.cache_mature_days * c.day_period_sec
        cached_now = sum(1 for f in self.foods if (not f.held and f.in_cache_zone))
        mature_now = sum(1 for f in self.foods if (not f.held and f.is_mature))
        wild_food = self._get_wild_trial_food()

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
                    "is_wild_trial": f.is_wild_trial,
                    "held": f.held,
                    "in_cache_zone": f.in_cache_zone,
                    "outside_age": f.outside_age,
                    "outside_frac": min(1.0, f.outside_age / decay_sec),
                    "cache_age": f.cache_age,
                    "cache_frac": min(1.0, f.cache_age / mature_sec),
                    "is_mature": f.is_mature,
                }
                for f in self.foods
            ],
            "zone": {
                "x": c.zone_x,
                "y": c.zone_y,
                "w": c.zone_w,
                "h": c.zone_h,
            },
            "cheese_present": self.cheese_present,
            "cheese": (wild_food.x, wild_food.y) if wild_food is not None else None,
            "wait_remaining": self.wait_remaining,
            "wait_total": self.wait_total,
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
            "matured_count": self.matured_count,
            "scavenged_count": self.scavenged_count,
            "cached_now": cached_now,
            "mature_now": mature_now,
            "wall_bumps": self.wall_bumps,
            "total_distance": self.total_distance,
            "stationary_time": self.stationary_time,
            "mean_efficiency": mean_eff,
            "recent_efficiency": recent_eff,
            "mean_capture_time": mean_dur,
            "curriculum": {
                "enabled": c.curriculum,
                "program_idx": self.program_idx,
                "program1_completed": self.program1_completed,
                "program1_completed_time": self.program1_completed_time,
                "program1_completed_day": self.program1_completed_day,
                "class_idx": self.class_idx,
                "num_classes": len(curve),
                "class_x": curve[self.class_idx]["x"],
                "class_mean_dist": self._p1_curve[self.class_idx]["dist"] if self.program_idx == 1 else 0.0,
                "class_mean_delay": self._p2_curve[self.class_idx]["delay"] if self.program_idx == 2 else 0.0,
                "class_mean_value": curve[self.class_idx]["value"],
                "graduated": self.graduated,
                "waiting": not self.cheese_present,
                "wait_remaining": self.wait_remaining,
                "wait_total": self.wait_total,
                "trial_type": self.trial_type,
                "trial_target_dist": self.trial_target_dist,
                "trial_target_delay": self.trial_target_delay,
                "trial_active_time": self.trial_active_time,
                "trial_time_limit": self.trial_time_limit,
                "trial_paused": self.trial_paused,
                "window_passes": win_passes,
                "window_len": win_len,
                "window_size": c.window_size,
                "min_trials_promote": c.min_trials_promote,
                "pass_rate": pass_rate,
                "pass_threshold": c.pass_threshold,
                "total_passes": self.total_passes,
                "total_fails": self.total_fails,
                "curve_points": curve,
                "p1_curve": self._p1_curve,
                "p2_curve": self._p2_curve,
                "recent_trials": self.recent_trials[:],
                "promotions": self.promotion_history[:],
            },
        }
