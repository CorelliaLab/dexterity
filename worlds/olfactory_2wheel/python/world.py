"""Blind Olfactory + 2-Wheel Test-Bench World (Canonical Python Implementation).

Zero-cheat design:
- Interacts with the agent ONLY via `BlackBoxAgent.step(Observation) -> Action`.
- Never accesses organism internals, weights, neuromodulators, or sleep flags.
- Emits only anonymous float vectors (`sensors[2]`, `proprio[2]`) and survival
  scalars (`absorbed_energy`, `pain`, `damage`, `strain`, `circadian_phase`).
- Optional Parental Logarithmic Curriculum shapes ONLY the physical world
  (cheese placement distances and trial timing) without leaking class metadata
  into the organism.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from organism.python.interface import BlackBoxAgent, Observation, PortConfig
from organism.python.prng import Mulberry32


@dataclass(frozen=True)
class WorldConfig:
    width: float = 600.0
    height: float = 420.0
    body_radius: float = 14.0
    nose_offset: float = 20.0
    nose_angle: float = 0.48
    cheese_radius: float = 12.0
    eat_radius: float = 28.0
    max_speed: float = 125.0
    max_turn: float = 3.2
    scent_lambda: float = 195.0
    cheese_energy: float = 0.36
    day_period_sec: float = 150.0
    dt: float = 1.0 / 60.0
    seed: int = 101

    # Parental Logarithmic Curriculum settings (world-side coaching ONLY!)
    curriculum: bool = True
    num_classes: int = 10
    x_max: float = 100.0
    log_k: float = 0.08
    spacing_power: float = 2.0
    d_min: float = 30.0
    d_max: float = 430.0
    pass_threshold: float = 0.70
    window_size: int = 10
    min_trials_promote: int = 7
    variance_frac: float = 0.08
    curveball_prob: float = 0.15
    zinger_prob: float = 0.07


def build_curriculum_curve(c: WorldConfig) -> List[Dict[str, float]]:
    """Compute discrete class positions along y(x) = d_min + (d_max - d_min) * ln(1 + k*x) / ln(1 + k*x_max).

    Classes are densely clustered near x = 0 and spread progressively wider toward x = x_max.
    """
    denom = math.log(1.0 + c.log_k * c.x_max)
    pts: List[Dict[str, float]] = []
    n = max(2, c.num_classes)
    for idx in range(n):
        frac = float(idx) / float(n - 1)
        x_val = c.x_max * (frac ** c.spacing_power)
        y_frac = math.log(1.0 + c.log_k * x_val) / denom
        dist = c.d_min + (c.d_max - c.d_min) * y_frac
        pts.append({"class_idx": idx, "x": x_val, "dist": dist})
    return pts


class Olfactory2WheelWorld:
    """Enclosed 2D arena with continuous olfactory scent field, edible cheese,
    diurnal light cycle, and optional parental logarithmic curriculum."""

    PORT_SPEC = PortConfig(num_actuators=2, num_sensors=2, num_proprio=2)

    def __init__(self, config: WorldConfig | None = None) -> None:
        self.config = config or WorldConfig()
        self._rng = Mulberry32(self.config.seed)
        self._curve: List[Dict[str, float]] = build_curriculum_curve(self.config)
        self.reset()

    def reset(self, seed: int | None = None) -> None:
        if seed is not None:
            self._rng = Mulberry32(seed)
        else:
            self._rng = Mulberry32(self.config.seed)

        c = self.config
        self._curve = build_curriculum_curve(c)
        self.tick: int = 0
        self.time: float = 0.0
        self.circadian_phase: float = 0.15  # Start mid-morning

        # Body state (private to world physics — NEVER exposed to organism!)
        self.x: float = c.width * 0.5
        self.y: float = c.height * 0.5
        self.theta: float = self._rng.uniform(-math.pi, math.pi)
        self.v_fwd: float = 0.0
        self.omega: float = 0.0

        # Parental Curriculum State (world-only — NEVER exposed to organism!)
        self.class_idx: int = 0
        self.graduated: bool = False
        self._class_window: List[int] = []  # 1 = pass, 0 = fail
        self.promotion_history: List[Dict[str, float]] = []
        self.trial_type: str = "standard"  # standard | curveball | zinger | random
        self.trial_target_dist: float = c.d_min
        self.trial_active_time: float = 0.0
        self.trial_time_limit: float = 6.0
        self.trial_paused: bool = False
        self._still_streak: float = 0.0
        self.total_passes: int = 0
        self.total_fails: int = 0
        self.recent_trials: List[Dict[str, Any]] = []

        # Active edible target (real caloric energy)
        self.cheese_x: float = 0.0
        self.cheese_y: float = 0.0
        self._spawn_dist: float = 0.0
        self._spawn_next_cheese()

        # Latest external world-observable signals
        self.last_actuators: List[float] = [0.0, 0.0]
        self.last_sensors: List[float] = [0.0, 0.0]
        self.last_proprio: List[float] = [0.0, 0.0]
        self.last_pain: float = 0.0
        self.last_absorbed: float = 0.0
        self.last_strain: float = 0.0

        # World-only external telemetry
        self.captures: int = 0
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

    def _dist_to_cheese(self) -> float:
        return math.hypot(self.cheese_x - self.x, self.cheese_y - self.y)

    def _clamp_inside_margin(self, px: float, py: float, margin: float) -> Tuple[float, float]:
        c = self.config
        cx = max(margin, min(c.width - margin, px))
        cy = max(margin, min(c.height - margin, py))
        return cx, cy

    def _spawn_at_distance(self, target_dist: float) -> Tuple[float, float]:
        """Place cheese near exact Euclidean distance `target_dist` from current body pose."""
        c = self.config
        margin = 38.0
        best_x, best_y = margin, margin
        best_err = 1e9

        # Sample random angles around the body and pick an in-bounds point matching target_dist
        for _ in range(42):
            ang = self._rng.uniform(-math.pi, math.pi)
            px = self.x + math.cos(ang) * target_dist
            py = self.y + math.sin(ang) * target_dist
            if margin <= px <= c.width - margin and margin <= py <= c.height - margin:
                return px, py
            cx, cy = self._clamp_inside_margin(px, py, margin)
            err = abs(math.hypot(cx - self.x, cy - self.y) - target_dist)
            if err < best_err:
                best_err = err
                best_x, best_y = cx, cy

        # Fallback: check the 4 arena corners if target_dist exceeds local radius
        for cx, cy in (
            (margin, margin),
            (c.width - margin, margin),
            (margin, c.height - margin),
            (c.width - margin, c.height - margin),
        ):
            err = abs(math.hypot(cx - self.x, cy - self.y) - target_dist)
            if err < best_err:
                best_err = err
                best_x, best_y = cx, cy

        return best_x, best_y

    def _sample_curriculum_distance(self) -> Tuple[float, str]:
        """Draw trial distance from active class: mean + small variance, curveballs, rare zingers."""
        c = self.config
        cur = self._curve[self.class_idx]
        mu = cur["dist"]
        sigma = max(6.0, c.variance_frac * mu)

        u = self._rng.next_float()
        if self.class_idx > 0 and u < c.curveball_prob:
            # Curveball: much easier review trial from earlier difficulty band
            hi = max(c.d_min + 8.0, 0.55 * mu)
            d = self._rng.uniform(c.d_min, hi)
            return d, "curveball"
        if self.class_idx < len(self._curve) - 1 and u < (c.curveball_prob + c.zinger_prob):
            # Zinger: rare much harder stretch challenge beyond current class
            lo = min(c.d_max, mu + 65.0)
            hi = min(c.d_max, mu + 150.0)
            d = self._rng.uniform(lo, max(lo, hi))
            return d, "zinger"

        # Standard lesson trial: Gaussian around class mean with small variance
        d = mu + self._rng.gaussian() * sigma
        d = max(c.d_min, min(c.d_max, d))
        return d, "standard"

    def _spawn_next_cheese(self) -> None:
        c = self.config
        if not c.curriculum:
            # Unstructured baseline mode: uniform arena spawn >= 165 px away
            margin = 52.0
            best_x, best_y = margin, margin
            for _ in range(30):
                cx = self._rng.uniform(margin, c.width - margin)
                cy = self._rng.uniform(margin, c.height - margin)
                best_x, best_y = cx, cy
                if math.hypot(cx - self.x, cy - self.y) >= 165.0:
                    break
            self.cheese_x = best_x
            self.cheese_y = best_y
            self.trial_type = "random"
            self._spawn_dist = self._dist_to_cheese()
            self.trial_target_dist = self._spawn_dist
            self.trial_active_time = 0.0
            self.trial_time_limit = 9999.0
            return

        # Parental Curriculum mode
        target_d, t_type = self._sample_curriculum_distance()
        self.cheese_x, self.cheese_y = self._spawn_at_distance(target_d)
        self.trial_type = t_type
        self._spawn_dist = self._dist_to_cheese()
        self.trial_target_dist = self._spawn_dist
        self.trial_active_time = 0.0
        # Generous distance-scaled deadline: passable well above ~25% path efficiency, fails blind drift
        self.trial_time_limit = 4.5 + self._spawn_dist / 26.0

    def _record_trial_outcome(self, passed: bool) -> None:
        c = self.config
        if not c.curriculum:
            return
        if passed:
            self.total_passes += 1
        else:
            self.total_fails += 1

        cur = self._curve[self.class_idx]
        self.recent_trials.append(
            {
                "class_idx": self.class_idx,
                "x": cur["x"],
                "dist": self.trial_target_dist,
                "trial_type": self.trial_type,
                "passed": passed,
            }
        )
        if len(self.recent_trials) > 36:
            self.recent_trials.pop(0)

        self._class_window.append(1 if passed else 0)
        if len(self._class_window) > c.window_size:
            self._class_window.pop(0)

        # C-grade promotion check (70% solve rate over rolling class window)
        if len(self._class_window) >= c.min_trials_promote:
            rate = sum(self._class_window) / float(len(self._class_window))
            if rate >= c.pass_threshold:
                if self.class_idx < len(self._curve) - 1:
                    self.class_idx += 1
                    self._class_window = []
                    self.promotion_history.append(
                        {"class_idx": self.class_idx, "time": self.time}
                    )
                elif not self.graduated:
                    self.graduated = True
                    self.promotion_history.append(
                        {"class_idx": len(self._curve), "time": self.time}
                    )

    def scent_at(self, px: float, py: float) -> float:
        d = math.hypot(px - self.cheese_x, py - self.cheese_y)
        return math.exp(-d / self.config.scent_lambda)

    def _sample_bilateral_olfaction(self) -> List[float]:
        c = self.config
        lx = self.x + math.cos(self.theta - c.nose_angle) * c.nose_offset
        ly = self.y + math.sin(self.theta - c.nose_angle) * c.nose_offset
        rx = self.x + math.cos(self.theta + c.nose_angle) * c.nose_offset
        ry = self.y + math.sin(self.theta + c.nose_angle) * c.nose_offset
        return [self.scent_at(lx, ly), self.scent_at(rx, ry)]

    def step(self, agent: BlackBoxAgent, dt: float | None = None) -> Dict[str, Any]:
        """Advance physical world one tick using ONLY the black-box agent step()."""
        c = self.config
        h = c.dt if dt is None else float(dt)
        self.tick += 1
        self.time += h
        self._since_last_capture += h
        self.circadian_phase = (self.circadian_phase + h / c.day_period_sec) % 1.0

        # 1. Sample anonymous world observations for the black-box organism
        sensors = self._sample_bilateral_olfaction()
        proprio = [
            self.v_fwd / c.max_speed,
            self.omega / c.max_turn,
        ]
        obs = Observation(
            dt=h,
            sensors=sensors,
            proprio=proprio,
            absorbed_energy=self.last_absorbed,
            pain=self.last_pain,
            damage=0.0,
            strain=self.last_strain,
            circadian_phase=self.circadian_phase,
        )

        # 2. Query opaque black-box agent -> anonymous locomotive vector [u0, u1]
        action = agent.step(obs)
        u0, u1 = action.actuators[0], action.actuators[1]
        self.last_actuators = [u0, u1]
        self.last_sensors = sensors
        self.last_proprio = proprio

        # 3. Differential-drive rigid-body integration (unknown to the organism)
        target_v = c.max_speed * 0.5 * (u0 + u1)
        target_omega = c.max_turn * 0.5 * (u1 - u0)
        alpha_dyn = 1.0 - math.exp(-h / 0.06)
        self.v_fwd += (target_v - self.v_fwd) * alpha_dyn
        self.omega += (target_omega - self.omega) * alpha_dyn

        self.theta = math.atan2(
            math.sin(self.theta + self.omega * h),
            math.cos(self.theta + self.omega * h),
        )
        prev_x, prev_y = self.x, self.y
        nx = self.x + math.cos(self.theta) * self.v_fwd * h
        ny = self.y + math.sin(self.theta) * self.v_fwd * h

        # 4. Wall collision & nociception (pain)
        bumping = False
        r = c.body_radius
        if nx < r:
            nx = r
            bumping = True
        elif nx > c.width - r:
            nx = c.width - r
            bumping = True
        if ny < r:
            ny = r
            bumping = True
        elif ny > c.height - r:
            ny = c.height - r
            bumping = True

        self.x = nx
        self.y = ny
        step_dist = math.hypot(self.x - prev_x, self.y - prev_y)
        self.total_distance += step_dist
        self._dist_since_capture += step_dist

        # Pause trial clock if organism is motionless (e.g. offline sleep atonia — purely external!)
        is_still = abs(self.v_fwd) < 2.0 and abs(self.omega) < 0.05
        if is_still:
            self.stationary_time += h
            self._still_streak += h
        else:
            self._still_streak = 0.0

        self.trial_paused = self._still_streak > 0.5
        if not self.trial_paused:
            self.trial_active_time += h

        if bumping:
            impact = min(1.0, max(0.30, abs(self.v_fwd) / c.max_speed))
            self.last_pain = impact
            self.v_fwd *= 0.25
            if not self._was_bumping:
                self.wall_bumps += 1
        else:
            self.last_pain = 0.0
        self._was_bumping = bumping

        effort = 0.5 * (u0 * u0 + u1 * u1)
        self.last_strain = 0.06 * effort + (0.28 * effort if bumping else 0.0)

        # 5. Physical energy absorption on real cheese contact (ground truth)
        if self._dist_to_cheese() <= c.eat_radius:
            self.last_absorbed = c.cheese_energy
            self.captures += 1
            self.capture_times.append(self.time)
            self.capture_durations.append(self._since_last_capture)
            # Effective travel needed is distance outside eat_radius
            needed_dist = max(1.0, self._spawn_dist - c.eat_radius)
            eff = min(1.0, needed_dist / max(self._dist_since_capture, needed_dist))
            self.capture_efficiencies.append(eff)
            self._record_trial_outcome(passed=True)
            self._since_last_capture = 0.0
            self._dist_since_capture = 0.0
            self._spawn_next_cheese()
        elif c.curriculum and self.trial_active_time > self.trial_time_limit:
            # Trial timed out: record fail in rolling C-grade window & present a fresh lesson
            self.last_absorbed = 0.0
            self._record_trial_outcome(passed=False)
            self._since_last_capture = 0.0
            self._dist_since_capture = 0.0
            self._spawn_next_cheese()
        else:
            self.last_absorbed = 0.0

        # Record sparse trajectory trail for external telemetry rendering
        if self.tick % 4 == 0:
            self.trail.append((self.x, self.y))
            if len(self.trail) > 360:
                self.trail.pop(0)

        return self.telemetry()

    def telemetry(self) -> Dict[str, Any]:
        """External world-only telemetry (zero knowledge of organism internals)."""
        recent_effs = self.capture_efficiencies[-10:]
        win_len = len(self._class_window)
        win_passes = sum(self._class_window)
        cur = self._curve[self.class_idx]
        return {
            "tick": self.tick,
            "time": self.time,
            "circadian_phase": self.circadian_phase,
            "pose": {"x": self.x, "y": self.y, "theta": self.theta},
            "velocity": {"v_fwd": self.v_fwd, "omega": self.omega},
            "cheese": {"x": self.cheese_x, "y": self.cheese_y},
            "dist_to_cheese": self._dist_to_cheese(),
            "actuators": self.last_actuators[:],
            "sensors": self.last_sensors[:],
            "proprio": self.last_proprio[:],
            "pain": self.last_pain,
            "absorbed_energy": self.last_absorbed,
            "captures": self.captures,
            "wall_bumps": self.wall_bumps,
            "total_distance": self.total_distance,
            "stationary_time": self.stationary_time,
            "mean_capture_sec": (
                sum(self.capture_durations) / len(self.capture_durations)
                if self.capture_durations
                else None
            ),
            "mean_efficiency": (
                sum(self.capture_efficiencies) / len(self.capture_efficiencies)
                if self.capture_efficiencies
                else None
            ),
            "recent_efficiency": (
                sum(recent_effs) / len(recent_effs) if recent_effs else None
            ),
            "curriculum": {
                "enabled": self.config.curriculum,
                "class_idx": self.class_idx,
                "num_classes": len(self._curve),
                "graduated": self.graduated,
                "class_x": cur["x"],
                "class_mean_dist": cur["dist"],
                "pass_threshold": self.config.pass_threshold,
                "pass_rate": (win_passes / float(win_len)) if win_len > 0 else 0.0,
                "window_len": win_len,
                "window_size": self.config.window_size,
                "window_passes": win_passes,
                "trial_type": self.trial_type,
                "trial_target_dist": self.trial_target_dist,
                "trial_time": self.trial_active_time,
                "trial_limit": self.trial_time_limit,
                "trial_paused": self.trial_paused,
                "total_passes": self.total_passes,
                "total_fails": self.total_fails,
                "curve_points": [dict(pt) for pt in self._curve],
                "promotion_history": [dict(p) for p in self.promotion_history],
                "recent_trials": [dict(t) for t in self.recent_trials],
            },
        }
