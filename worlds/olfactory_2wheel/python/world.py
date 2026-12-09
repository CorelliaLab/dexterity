"""Blind Olfactory + 2-Wheel Test-Bench World (Canonical Python Implementation).

Zero-cheat design:
- Interacts with the agent ONLY via `BlackBoxAgent.step(Observation) -> Action`.
- Never accesses organism internals, weights, neuromodulators, or sleep flags.
- Emits only anonymous float vectors (`sensors[2]`, `proprio[2]`) and survival
  scalars (`absorbed_energy`, `pain`, `damage`, `strain`, `circadian_phase`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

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


class Olfactory2WheelWorld:
    """Enclosed 2D arena with continuous olfactory scent field, edible cheese, and diurnal cycle."""

    PORT_SPEC = PortConfig(num_actuators=2, num_sensors=2, num_proprio=2)

    def __init__(self, config: WorldConfig | None = None) -> None:
        self.config = config or WorldConfig()
        self._rng = Mulberry32(self.config.seed)
        self.reset()

    def reset(self, seed: int | None = None) -> None:
        if seed is not None:
            self._rng = Mulberry32(seed)
        else:
            self._rng = Mulberry32(self.config.seed)

        c = self.config
        self.tick: int = 0
        self.time: float = 0.0
        self.circadian_phase: float = 0.15  # Start mid-morning

        # Body state (private to world physics — NEVER exposed to organism!)
        self.x: float = c.width * 0.5
        self.y: float = c.height * 0.5
        self.theta: float = self._rng.uniform(-math.pi, math.pi)
        self.v_fwd: float = 0.0
        self.omega: float = 0.0

        # Active edible target (real caloric energy)
        self.cheese_x: float = 0.0
        self.cheese_y: float = 0.0
        self._spawn_cheese()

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
        self._spawn_dist: float = self._dist_to_cheese()
        self._was_bumping: bool = False
        self.trail: List[Tuple[float, float]] = [(self.x, self.y)]

    def _dist_to_cheese(self) -> float:
        return math.hypot(self.cheese_x - self.x, self.cheese_y - self.y)

    def _spawn_cheese(self) -> None:
        c = self.config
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

        if abs(self.v_fwd) < 2.0 and abs(self.omega) < 0.05:
            self.stationary_time += h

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
            eff = min(1.0, self._spawn_dist / max(self._dist_since_capture, 1.0))
            self.capture_efficiencies.append(eff)
            self._since_last_capture = 0.0
            self._dist_since_capture = 0.0
            self._spawn_cheese()
            self._spawn_dist = self._dist_to_cheese()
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
        }
