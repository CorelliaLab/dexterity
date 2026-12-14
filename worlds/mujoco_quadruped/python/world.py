"""World 07 (Python): 3D MuJoCo 4.1.0 8-Joint Bio-Quadruped Continual Locomotion Bench.

Strictly enforces the zero-cheat black-box contract:
- Communicates ONLY via BlackBoxAgent.step(Observation) -> Action.
- Zero access to internal organism weights, state, or inspect().
- Shares the exact canonical `quadruped.xml` MJCF model and deterministic Mulberry32
  beacon generator with `worlds/mujoco_quadruped/js/world.js`.
"""

from __future__ import annotations

import math
import pathlib
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import mujoco
import numpy as np

from organism.python.interface import BlackBoxAgent, Observation, PortConfig

XML_PATH = pathlib.Path(__file__).resolve().parents[1] / "quadruped.xml"

# Progressive distance & bearing curriculum: (distance_m, half_bearing_spread_rad, timeout_s)
LESSONS: List[Tuple[float, float, float]] = [
    (0.85, 0.45, 14.0),      # L0: close forward
    (1.25, 0.85, 15.0),      # L1: multi-stride arc
    (1.75, 1.35, 16.0),      # L2: wide steering
    (2.35, 2.00, 18.0),      # L3: broad turn + run
    (2.95, math.pi, 20.0),   # L4: 360 deg medium
    (3.55, math.pi, 22.0),   # L5: 360 deg full arena
]

LEG_NAMES: Tuple[str, ...] = ("FL", "FR", "BL", "BR")
LEG_PHASES: Tuple[float, ...] = (0.0, math.pi, math.pi, 0.0)
CPG_FREQ_HZ: float = 2.0
CPG_OMEGA: float = 2.0 * math.pi * CPG_FREQ_HZ
SERVO_LAG_RAD: float = 0.615
AMP_NORM: float = 0.492
DAY_DURATION_S: float = 150.0
BASE_TORSO_MASS_KG: float = 3.2
NOMINAL_FRICTION: float = 1.05


class _WorldRNG:
    """Bit-exact Mulberry32 PRNG matching worlds/mujoco_quadruped/js/world.js."""

    def __init__(self, seed: int) -> None:
        self._state = seed & 0xFFFFFFFF

    def next_float(self) -> float:
        self._state = (self._state + 0x6D2B79F5) & 0xFFFFFFFF
        t = self._state
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t = (t ^ (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF))) & 0xFFFFFFFF
        return float((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    def uniform(self, lo: float, hi: float) -> float:
        return lo + (hi - lo) * self.next_float()


def _quat_to_yaw_roll_pitch(q: Any) -> Tuple[float, float, float]:
    w, x, y, z = float(q[0]), float(q[1]), float(q[2]), float(q[3])
    roll = math.atan2(2.0 * (w * x + y * z), 1.0 - 2.0 * (x * x + y * y))
    pitch = math.asin(max(-1.0, min(1.0, 2.0 * (w * y - z * x))))
    yaw = math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))
    return yaw, roll, pitch


def scripted_trot_actuators(bearing_rad: float) -> List[float]:
    """Open-loop proportional diagonal trot baseline (knows exact forward signs, zero adaptation)."""
    turn = max(-0.85, min(0.85, 0.9 * bearing_rad))
    left = max(-1.0, min(1.0, 0.85 - turn))
    right = max(-1.0, min(1.0, 0.85 + turn))
    return [-left, right, -left, right]


@dataclass
class MujocoQuadrupedConfig:
    seed: int = 101
    dt: float = 1.0 / 60.0
    substeps: int = 3
    start_lesson: int = 0
    lock_lesson: bool = False
    arena_half_extent: float = 4.8
    capture_radius: float = 0.48
    leg_gains: List[float] = field(default_factory=lambda: [1.0, 1.0, 1.0, 1.0])
    floor_friction: float = NOMINAL_FRICTION
    payload_kg: float = 0.0


class MujocoQuadrupedWorld:
    """Blind 3D MuJoCo 4.1.0 Bio-Quadruped test bench (M=4, K=10, P=4)."""

    PORT_CONFIG = PortConfig(num_actuators=4, num_sensors=10, num_proprio=4, dt=1.0 / 60.0)

    def __init__(
        self,
        config: Optional[MujocoQuadrupedConfig] = None,
        xml_string: Optional[str] = None,
    ) -> None:
        self.config = config or MujocoQuadrupedConfig()
        xml = xml_string if xml_string is not None else XML_PATH.read_text(encoding="utf-8")
        self.model = mujoco.MjModel.from_xml_string(xml)
        self.data = mujoco.MjData(self.model)
        self._rng = _WorldRNG(self.config.seed)

        self.lesson: int = max(0, min(len(LESSONS) - 1, int(self.config.start_lesson)))
        self.lock_lesson: bool = bool(self.config.lock_lesson)
        self.leg_gains: List[float] = [float(g) for g in self.config.leg_gains]
        self.floor_friction: float = float(self.config.floor_friction)
        self.payload_kg: float = float(self.config.payload_kg)
        self._apply_physics_params()

        self.step_count: int = 0
        self.sim_time: float = 0.0
        self.cpg_phase: float = 0.0
        self.t_trial: float = 0.0
        self.flip_time: float = 0.0

        self.captures: int = 0
        self.fails: int = 0
        self.falls: int = 0
        self.window: List[int] = []
        self.beacon_x: float = 0.85
        self.beacon_y: float = 0.0

        self._prev_absorbed: float = 0.0
        self._prev_pain: float = 0.0
        self._foot_ema: List[float] = [0.5, 0.5, 0.5, 0.5]
        self._vtow_filt: float = 0.0
        self._wz_filt: float = 0.0
        self._last_sensors: List[float] = [0.0] * 10
        self._last_proprio: List[float] = [0.0] * 4
        self._last_u: List[float] = [0.0] * 4
        self._last_bearing: float = 0.0
        self._last_v_tow: float = 0.0
        self._last_speed: float = 0.0
        self._v_tow_ema: float = 0.0
        self._speed_ema: float = 0.0

        self.trail: List[Tuple[float, float]] = []
        self.history: List[Dict[str, Any]] = []
        self._day_cap_start: int = 0
        self._day_fail_start: int = 0
        self._day_vtow_sum: float = 0.0
        self._day_ticks: int = 0
        self._fault_events: List[Dict[str, Any]] = []

        self.spawn_beacon()

    def _apply_physics_params(self) -> None:
        # MuJoCo combines geom friction via elementwise max() when priorities tie;
        # update sliding + torsional friction across all contact geoms so Ice Floor genuinely slips.
        scale = self.floor_friction / NOMINAL_FRICTION
        self.model.geom_friction[:, 0] = self.floor_friction
        self.model.geom_friction[:, 1] = 0.02 * scale
        self.model.body_mass[1] = BASE_TORSO_MASS_KG + self.payload_kg
        mujoco.mj_setConst(self.model, self.data)

    def set_leg_gain(self, leg_idx: int, gain: float) -> None:
        idx = int(leg_idx)
        if 0 <= idx < 4:
            self.leg_gains[idx] = max(0.0, min(1.5, float(gain)))
            self._fault_events.append(
                {
                    "time": self.sim_time,
                    "day": self.sim_time / DAY_DURATION_S,
                    "label": f"{LEG_NAMES[idx]}={self.leg_gains[idx]:.0%}",
                }
            )

    def set_leg_gains(self, gains: List[float]) -> None:
        self.leg_gains = [max(0.0, min(1.5, float(g))) for g in gains[:4]]

    def set_floor_friction(self, mu: float) -> None:
        self.floor_friction = max(0.05, min(2.0, float(mu)))
        self._apply_physics_params()
        self._fault_events.append(
            {
                "time": self.sim_time,
                "day": self.sim_time / DAY_DURATION_S,
                "label": f"mu={self.floor_friction:.2f}",
            }
        )

    def set_payload_kg(self, extra_kg: float) -> None:
        self.payload_kg = max(0.0, min(6.0, float(extra_kg)))
        self._apply_physics_params()
        self._fault_events.append(
            {
                "time": self.sim_time,
                "day": self.sim_time / DAY_DURATION_S,
                "label": f"+{self.payload_kg:.1f}kg",
            }
        )

    def restore_all_perturbations(self) -> None:
        self.leg_gains = [1.0, 1.0, 1.0, 1.0]
        self.floor_friction = NOMINAL_FRICTION
        self.payload_kg = 0.0
        self._apply_physics_params()
        self._fault_events.append(
            {
                "time": self.sim_time,
                "day": self.sim_time / DAY_DURATION_S,
                "label": "RESTORE",
            }
        )

    def set_lesson(self, lesson_idx: int, lock: Optional[bool] = None) -> None:
        self.lesson = max(0, min(len(LESSONS) - 1, int(lesson_idx)))
        if lock is not None:
            self.lock_lesson = bool(lock)
        self.window.clear()
        self.spawn_beacon()

    def reset_body_pose(self) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self._apply_physics_params()
        self.cpg_phase = 0.0
        self.flip_time = 0.0
        self._foot_ema = [0.5, 0.5, 0.5, 0.5]
        self._vtow_filt = 0.0
        self._wz_filt = 0.0
        self.trail.clear()
        self.spawn_beacon()

    def spawn_beacon(self) -> None:
        dist_m, spread, _ = LESSONS[self.lesson]
        px, py = float(self.data.qpos[0]), float(self.data.qpos[1])
        yaw, _, _ = _quat_to_yaw_roll_pitch(self.data.qpos[3:7])
        ang = yaw + self._rng.uniform(-spread, spread)
        lim = self.config.arena_half_extent
        bx = max(-lim, min(lim, px + dist_m * math.cos(ang)))
        by = max(-lim, min(lim, py + dist_m * math.sin(ang)))
        if math.hypot(bx - px, by - py) < 0.65:
            ang = math.atan2(-py, -px)
            bx = max(-lim, min(lim, px + dist_m * math.cos(ang)))
            by = max(-lim, min(lim, py + dist_m * math.sin(ang)))
        self.beacon_x = bx
        self.beacon_y = by
        self.t_trial = 0.0

    def _build_observation(self) -> Observation:
        d = self.data
        dt = self.config.dt
        px, py = float(d.qpos[0]), float(d.qpos[1])
        yaw, _, _ = _quat_to_yaw_roll_pitch(d.qpos[3:7])
        dx, dy = self.beacon_x - px, self.beacon_y - py
        dist = math.hypot(dx, dy)
        bearing = math.atan2(dy, dx) - yaw
        bearing = math.atan2(math.sin(bearing), math.cos(bearing))
        self._last_bearing = bearing

        # Non-vanishing full-360 bilateral stereo beacon antennas (0.18 floor)
        prox = math.exp(-dist / 3.4)
        s0 = prox * (0.18 + 0.82 * (0.5 + 0.5 * math.cos(bearing - 0.90)))
        s1 = prox * (0.18 + 0.82 * (0.5 + 0.5 * math.cos(bearing + 0.90)))

        vx, vy = float(d.qvel[0]), float(d.qvel[1])
        v_tow = (vx * dx + vy * dy) / max(0.05, dist)
        speed = math.hypot(vx, vy)
        self._last_v_tow = v_tow
        self._last_speed = speed
        self._v_tow_ema += (v_tow - self._v_tow_ema) * 0.03
        self._speed_ema += (speed - self._speed_ema) * 0.03

        a_kin = 1.0 - math.exp(-dt / 0.08)
        self._vtow_filt += (v_tow - self._vtow_filt) * a_kin
        self._wz_filt += (float(d.qvel[5]) - self._wz_filt) * a_kin

        a_ft = 1.0 - math.exp(-dt / 0.35)
        for i in range(4):
            f_i = min(1.0, max(0.0, float(d.sensordata[i]) / 22.0))
            self._foot_ema[i] += (f_i - self._foot_ema[i]) * a_ft

        sensors = [
            s0,
            s1,
            min(1.0, max(0.0, self._vtow_filt / 0.65)),
            min(1.0, max(0.0, -self._vtow_filt / 0.65)),
            min(1.0, max(0.0, self._wz_filt / 2.2)),
            min(1.0, max(0.0, -self._wz_filt / 2.2)),
            self._foot_ema[0],
            self._foot_ema[1],
            self._foot_ema[2],
            self._foot_ema[3],
        ]

        proprio: List[float] = []
        for i in range(4):
            ph_l = self.cpg_phase + LEG_PHASES[i] - SERVO_LAG_RAD
            q_hip = float(d.qpos[7 + 2 * i])
            qd_hip = float(d.qvel[6 + 2 * i])
            amp_est = (q_hip * math.sin(ph_l) + (qd_hip / CPG_OMEGA) * math.cos(ph_l)) / AMP_NORM
            proprio.append(max(-1.0, min(1.0, amp_est)))

        strain = float(min(1.0, float(np.mean(np.abs(d.actuator_force))) / 36.0))
        self._last_sensors = sensors
        self._last_proprio = proprio
        return Observation(
            dt=dt,
            sensors=sensors,
            proprio=proprio,
            absorbed_energy=self._prev_absorbed,
            pain=self._prev_pain,
            strain=strain,
            circadian_phase=(self.sim_time / DAY_DURATION_S) % 1.0,
        )

    def _apply_actuators_and_step(self, u: List[float]) -> None:
        self._last_u = [max(-1.0, min(1.0, float(v))) for v in u[:4]]
        self.cpg_phase = (self.cpg_phase + CPG_OMEGA * self.config.dt) % (2.0 * math.pi)
        for i in range(4):
            g = self.leg_gains[i]
            ph = self.cpg_phase + LEG_PHASES[i]
            drv = self._last_u[i]
            hip = 0.56 * drv * math.sin(ph)
            knee = -0.34 * abs(drv) * math.cos(ph)
            self.data.ctrl[2 * i] = max(-0.70, min(0.70, g * hip))
            self.data.ctrl[2 * i + 1] = max(-0.60, min(0.60, g * knee))
        for _ in range(self.config.substeps):
            mujoco.mj_step(self.model, self.data)

        self.step_count += 1
        self.sim_time += self.config.dt
        self.t_trial += self.config.dt
        self._day_vtow_sum += self._last_v_tow
        self._day_ticks += 1
        self._prev_absorbed = 0.0
        self._prev_pain = 0.0

        if self.step_count % 6 == 0:
            self.trail.append((float(self.data.qpos[0]), float(self.data.qpos[1])))
            if len(self.trail) > 220:
                self.trail.pop(0)

        ndist = math.hypot(self.beacon_x - float(self.data.qpos[0]), self.beacon_y - float(self.data.qpos[1]))
        if ndist < self.config.capture_radius:
            self._prev_absorbed = 0.28
            self.captures += 1
            self.window.append(1)
            if len(self.window) > 12:
                self.window.pop(0)
            if (
                not self.lock_lesson
                and len(self.window) >= 8
                and (sum(self.window) / len(self.window)) >= 0.75
                and self.lesson < len(LESSONS) - 1
            ):
                self.lesson += 1
                self.window.clear()
            self.spawn_beacon()
        elif self.t_trial >= LESSONS[self.lesson][2]:
            self.fails += 1
            self.window.append(0)
            if len(self.window) > 12:
                self.window.pop(0)
            self.spawn_beacon()

        _, r2, p2 = _quat_to_yaw_roll_pitch(self.data.qpos[3:7])
        if abs(r2) > 1.7 or abs(p2) > 1.7 or float(self.data.qpos[2]) < 0.12:
            self._prev_pain = 0.25
            self.flip_time += self.config.dt
            if self.flip_time > 1.5:
                self.falls += 1
                self.data.qpos[2] = 0.32
                self.data.qpos[3:7] = [1.0, 0.0, 0.0, 0.0]
                self.data.qvel[:] = 0.0
                self.flip_time = 0.0
        else:
            self.flip_time = 0.0

        if self._day_ticks >= 1800:  # Log history bucket every 30 s (0.2 sim days)
            dc = self.captures - self._day_cap_start
            df = self.fails - self._day_fail_start
            self.history.append(
                {
                    "day": self.sim_time / DAY_DURATION_S,
                    "caps": dc,
                    "fails": df,
                    "wr": (dc / max(1, dc + df)) if (dc + df) > 0 else 0.0,
                    "v_tow": self._day_vtow_sum / max(1, self._day_ticks),
                    "lesson": self.lesson,
                }
            )
            if len(self.history) > 120:
                self.history.pop(0)
            self._day_cap_start = self.captures
            self._day_fail_start = self.fails
            self._day_vtow_sum = 0.0
            self._day_ticks = 0

    def step(self, agent: BlackBoxAgent) -> Dict[str, Any]:
        """Advance 1 tick strictly through the opaque BlackBoxAgent boundary."""
        obs = self._build_observation()
        act = agent.step(obs)
        self._apply_actuators_and_step(act.actuators)
        return self.get_telemetry()

    def step_scripted(self) -> Dict[str, Any]:
        """Advance 1 tick using the open-loop diagonal trot baseline (no learning)."""
        self._build_observation()
        u = scripted_trot_actuators(self._last_bearing)
        self._apply_actuators_and_step(u)
        return self.get_telemetry()

    def get_telemetry(self) -> Dict[str, Any]:
        wr = sum(self.window) / len(self.window) if self.window else 0.0
        yaw, roll, pitch = _quat_to_yaw_roll_pitch(self.data.qpos[3:7])
        return {
            "step": self.step_count,
            "time": self.sim_time,
            "day": self.sim_time / DAY_DURATION_S,
            "lesson": self.lesson,
            "lesson_dist": LESSONS[self.lesson][0],
            "captures": self.captures,
            "fails": self.fails,
            "falls": self.falls,
            "win_rate": wr,
            "pos": [float(self.data.qpos[0]), float(self.data.qpos[1]), float(self.data.qpos[2])],
            "yaw": yaw,
            "roll": roll,
            "pitch": pitch,
            "beacon": [self.beacon_x, self.beacon_y],
            "dist": math.hypot(self.beacon_x - float(self.data.qpos[0]), self.beacon_y - float(self.data.qpos[1])),
            "v_tow": self._last_v_tow,
            "v_tow_ema": self._v_tow_ema,
            "speed_ema": self._speed_ema,
            "touch": [float(self.data.sensordata[i]) for i in range(4)],
            "foot_load": self._foot_ema[:],
            "leg_gains": self.leg_gains[:],
            "floor_friction": self.floor_friction,
            "payload_kg": self.payload_kg,
            "sensors": self._last_sensors[:],
            "proprio": self._last_proprio[:],
            "actuators": self._last_u[:],
        }
