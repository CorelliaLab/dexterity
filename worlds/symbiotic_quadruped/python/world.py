"""World 09 (Python): Symbiotic Two-Robot Teleoperation Bench (3D MuJoCo 4.1.0 Bio-Quadruped).

Implements Paper 21 Architecture A (Primary: Pure Sensory-Port Structural Coupling —
"Reins as Touch Sensors") strictly separated from Demo 07 (`worlds/mujoco_quadruped/`)
and requiring ZERO edits to `organism/` (`MVP-Full v4.1`).

Zero-Cheat Black-Box Guarantees (INV-01, INV-02, INV-06):
- The autopoietic chassis interacts EXCLUSIVELY through `BlackBoxAgent.step(obs) -> Action`
  with PortConfig(num_actuators=4, num_sensors=14, num_proprio=4, dt=1/60).
- Channels s[0..9] are 100% symmetric under swapping Active Target <-> Decoy Beacon:
  s[0..1] sense BOTH beacons identically (or 0 in antenna_mode='off'), and s[2..3] are
  strictly egocentric forward/backward body velocity (zero target-identity leak!).
- Channels s[10..13] are anonymous bilateral opponent rein perturbations from the
  Symbiotic Teleop Middleware: [+steer, -steer, +pace, -pace] in [0, 1].
- The Middleware and Pilot NEVER access internal organism state or `inspect()`.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
import math
import pathlib
from typing import Any, Deque, Dict, List, Optional, Tuple

import mujoco
import numpy as np

from organism.python.interface import BlackBoxAgent, Observation, PortConfig

XML_PATH = pathlib.Path(__file__).resolve().parents[1] / "quadruped.xml"

# Progressive Symbiotic Stage Curriculum:
# (distance_m, half_bearing_spread_rad, timeout_s, has_decoy, min_decoy_sep_rad, label)
STAGES: List[Tuple[float, float, float, bool, float, str]] = [
    (1.05, 0.78, 16.0, False, 0.0, "S0 · Rein Acclimation (1 Beacon · 1.05 m)"),
    (1.45, 1.15, 18.0, True, 1.57, "S1 · 2-Beacon Semantic Choice (1.45 m)"),
    (1.90, 2.00, 20.0, True, 1.65, "S2 · Wide-Angle Disambiguation (1.90 m)"),
    (2.35, math.pi, 22.0, True, 1.75, "S3 · 360° Semantic Arena (2.35 m)"),
    (2.90, math.pi, 25.0, True, 1.85, "S4 · Long-Range 360° Symbiosis (2.90 m)"),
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


class Mulberry32:
    """Bit-exact deterministic 32-bit PRNG mirrored identically in JS."""

    def __init__(self, seed: int) -> None:
        self._state = int(seed) & 0xFFFFFFFF

    def next_float(self) -> float:
        self._state = (self._state + 0x6D2B79F5) & 0xFFFFFFFF
        t = self._state
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t = (t ^ (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF))) & 0xFFFFFFFF
        return float((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    def uniform(self, lo: float, hi: float) -> float:
        return lo + (hi - lo) * self.next_float()

    def gaussian(self) -> float:
        u1 = max(1e-12, self.next_float())
        u2 = self.next_float()
        return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _wrap_angle(a: float) -> float:
    return math.atan2(math.sin(a), math.cos(a))


def _quat_to_yaw_roll_pitch(q: Any) -> Tuple[float, float, float]:
    w, x, y, z = float(q[0]), float(q[1]), float(q[2]), float(q[3])
    roll = math.atan2(2.0 * (w * x + y * z), 1.0 - 2.0 * (x * x + y * y))
    pitch = math.asin(_clamp(2.0 * (w * y - z * x), -1.0, 1.0))
    yaw = math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))
    return yaw, roll, pitch


def flat_trot_from_gamepad(u_steer: float, u_pace: float) -> List[float]:
    """Static 'Flat-Output Drone' baseline (open-loop trot obeying gamepad, 0 adaptation)."""
    fwd = _clamp(0.45 + 0.45 * u_pace, -0.35, 0.90)
    turn = _clamp(0.85 * u_steer, -0.85, 0.85)
    left = _clamp(fwd - turn, -1.0, 1.0)
    right = _clamp(fwd + turn, -1.0, 1.0)
    return [-left, right, -left, right]


# =============================================================================
# Narrow-Waist Interface Dataclasses (Goggles <-> Gamepad)
# =============================================================================


@dataclass(frozen=True)
class GogglesFrame:
    """Strictly low-dimensional Narrow-Waist observation sent to ANY pilot (Human or LLM)."""

    sim_time: float
    day: float
    stage: int
    trial_time: float
    trial_timeout: float
    target_bearing: float      # Active edible beacon relative bearing (rad, + = CCW/left)
    target_dist: float         # Active edible beacon distance (m)
    decoy_bearing: Optional[float]  # Decoy beacon relative bearing (rad) or None in S0
    decoy_dist: Optional[float]     # Decoy beacon distance (m) or None in S0
    speed_fwd: float           # Egocentric forward velocity (m/s)
    yaw_rate: float            # Realized yaw rate (rad/s, + = CCW/left)
    foot_load: Tuple[float, float, float, float]  # Public tactile load [FL, FR, BL, BR]
    foot_asymmetry: float      # max(foot_load) - min(foot_load)
    suspected_weak_leg: Optional[str]  # Strictly inferred from public foot_load sensors
    pain_flag: bool            # Public capsize/collapse indicator
    sync_corr: float           # Live rolling pilot-chassis synchronization [-1, 1]
    sync_lag_s: float          # Estimated phase lag between steer rein and yaw response (s)
    lambda_auth: float         # Middleware coupling/authority state in [0, 1]
    last_steer_cmd: float      # Last mediated steering command applied to reins
    last_pace_cmd: float       # Last mediated pace command applied to reins
    coaching_cue: str          # Compact contrastive feedback token for Human HUD & LLM L1/L2
    last_outcome: str          # '', 'capture', 'decoy', 'timeout'
    is_sleep_boundary: bool    # True on dawn transition (dock/sleep sync trigger)


@dataclass(frozen=True)
class GamepadCommand:
    """Strictly low-dimensional Narrow-Waist action emitted by ANY pilot (m_g = 2)."""

    u_steer: float = 0.0  # [-1, +1] (+1 = pull left / CCW, -1 = pull right / CW)
    u_pace: float = 0.0   # [-1, +1] (+1 = brisk advance, 0 = cruise, -1 = calm/halt)


# =============================================================================
# Plane 2: Symbiotic Teleop Middleware (The Narrow-Waist Workspace)
# =============================================================================


@dataclass
class SymbioticMiddlewareConfig:
    pilot_period_s: float = 0.25       # Query period (0.25 s = 4 Hz; 1.0 s = 1 Hz async LLM)
    latency_s: float = 0.15            # Round-trip inference/reaction lag (0.0 -> 2.0 s)
    lease_timeout_s: float = 2.5       # INV-06 dead-man lease before smooth decay to 0
    coupling_mode: str = "nonlinear"   # "nonlinear" (hysteretic lambda + shaping) or "raw"
    cmd_smooth_tau_s: float = 0.12     # Low-pass smoothing on rein transitions
    pulse_decay_tau_s: float = 1.8     # Anti-phase-inversion decay when latency >= 0.75 s
    lambda_init: float = 0.65          # Initial middleware coupling gain
    kappa_up: float = 0.45             # Tightening rate under low sync / hazard
    kappa_fade: float = 0.18           # Fading rate under sustained alignment
    coaching_enabled: bool = True      # Emit contrastive coaching cues in GogglesFrame
    rein_gain_lo: float = 0.85         # Loose-rein gain floor
    rein_gain_hi: float = 1.45         # Tight-rein gain ceiling


class SymbioticMiddleware:
    """Co-adaptive narrow-waist workspace decoupling Pilot (0.5-4 Hz) and Chassis (60 Hz).

    Strictly obeys the black-box boundary: inspects ONLY public world telemetry and
    pilot GamepadCommands, never internal organism weights or `inspect()`.
    """

    def __init__(self, config: Optional[SymbioticMiddlewareConfig] = None) -> None:
        self.config = config or SymbioticMiddlewareConfig()
        self.reset()

    def reset(self) -> None:
        self.lambda_auth: float = float(self.config.lambda_init)
        self.u_raw_steer: float = 0.0
        self.u_raw_pace: float = 0.0
        self.u_held_steer: float = 0.0
        self.u_held_pace: float = 0.0
        self.u_med_steer: float = 0.0
        self.u_med_pace: float = 0.0
        self.last_cmd_time: float = -1e9
        self.next_query_time: float = 0.0
        self.cmd_queue: Deque[Tuple[float, GamepadCommand]] = deque()

        # Rolling buffers (300 ticks = 5.0 s at 60 Hz) for synchronization & smoothness
        self._buf_steer: Deque[float] = deque(maxlen=300)
        self._buf_wz: Deque[float] = deque(maxlen=300)
        self._prev_wz: float = 0.0
        self._prev_dwz: float = 0.0
        self._prev_steer_sign: int = 0
        self._jerk_sq_sum: float = 0.0
        self._jerk_n: int = 0
        self._sign_flips: int = 0
        self._total_time: float = 0.0
        self._sync_corr: float = 0.0
        self._sync_lag_s: float = 0.0
        self._sync_err_ema: float = 0.5
        self._sync_eval_counter: int = 0
        self._coaching_cue: str = "ALIGNED"
        self._pending_outcome: str = ""
        self._last_day_idx: int = 0

    def notify_outcome(self, outcome: str) -> None:
        if outcome:
            self._pending_outcome = outcome

    def _infer_weak_leg(self, foot_load: Tuple[float, float, float, float], speed: float) -> Tuple[float, Optional[str]]:
        hi = max(foot_load)
        lo = min(foot_load)
        asym = hi - lo
        weak: Optional[str] = None
        if speed > 0.06 and hi > 0.25 and lo < 0.14 and asym > 0.22:
            idx = foot_load.index(lo)
            weak = LEG_NAMES[idx]
        return asym, weak

    def _compute_coaching_cue(
        self,
        target_bearing: float,
        decoy_bearing: Optional[float],
        decoy_dist: Optional[float],
        speed_fwd: float,
        yaw_rate: float,
        pain_flag: bool,
        weak_leg: Optional[str],
    ) -> str:
        if not self.config.coaching_enabled:
            return "NONE"
        if pain_flag:
            return "CAPSIZE_CAUTION"
        if decoy_dist is not None and decoy_bearing is not None and decoy_dist < 1.05 and abs(decoy_bearing) < 0.70:
            return "DECOY_RISK_STEER_AWAY"
        if weak_leg is not None:
            return f"SOMATIC_ASYM_{weak_leg}"
        if self._sync_lag_s >= 0.75 and self._sync_corr < 0.35:
            return "PHASE_LAG_PULSE_GENTLY"
        if self.u_med_steer > 0.35 and yaw_rate > 0.45 and target_bearing < -0.15:
            return "OVERSTEER_LEFT_EASE_REIN"
        if self.u_med_steer < -0.35 and yaw_rate < -0.45 and target_bearing > 0.15:
            return "OVERSTEER_RIGHT_EASE_REIN"
        if abs(target_bearing) < 0.40 and speed_fwd < 0.08:
            return "STALL_BOOST_PACE"
        if self._sync_corr >= 0.50:
            return "ALIGNED"
        return "CALIBRATING"

    def build_goggles(self, pub: Dict[str, Any]) -> GogglesFrame:
        fl = tuple(float(x) for x in pub["foot_load"][:4])
        asym, weak_leg = self._infer_weak_leg(fl, float(pub["speed"]))
        cue = self._compute_coaching_cue(
            float(pub["target_bearing"]),
            pub["decoy_bearing"],
            pub["decoy_dist"],
            float(pub["speed_fwd"]),
            float(pub["yaw_rate"]),
            bool(pub["pain_flag"]),
            weak_leg,
        )
        day = float(pub["day"])
        day_idx = int(math.floor(day))
        sleep_boundary = day_idx > self._last_day_idx
        if sleep_boundary:
            self._last_day_idx = day_idx
        outcome = self._pending_outcome
        self._pending_outcome = ""
        return GogglesFrame(
            sim_time=float(pub["time"]),
            day=day,
            stage=int(pub["stage"]),
            trial_time=float(pub["trial_time"]),
            trial_timeout=float(pub["trial_timeout"]),
            target_bearing=float(pub["target_bearing"]),
            target_dist=float(pub["target_dist"]),
            decoy_bearing=None if pub["decoy_bearing"] is None else float(pub["decoy_bearing"]),
            decoy_dist=None if pub["decoy_dist"] is None else float(pub["decoy_dist"]),
            speed_fwd=float(pub["speed_fwd"]),
            yaw_rate=float(pub["yaw_rate"]),
            foot_load=fl,  # type: ignore[arg-type]
            foot_asymmetry=asym,
            suspected_weak_leg=weak_leg,
            pain_flag=bool(pub["pain_flag"]),
            sync_corr=self._sync_corr,
            sync_lag_s=self._sync_lag_s,
            lambda_auth=self.lambda_auth,
            last_steer_cmd=self.u_med_steer,
            last_pace_cmd=self.u_med_pace,
            coaching_cue=cue,
            last_outcome=outcome,
            is_sleep_boundary=sleep_boundary,
        )

    def should_query_pilot(self, sim_time: float) -> bool:
        return sim_time + 1e-9 >= self.next_query_time

    def submit_pilot_command(self, sim_time: float, cmd: GamepadCommand) -> None:
        u_s = _clamp(float(cmd.u_steer), -1.0, 1.0)
        u_p = _clamp(float(cmd.u_pace), -1.0, 1.0)
        self.next_query_time = sim_time + max(1.0 / 60.0, float(self.config.pilot_period_s))
        deliver_at = sim_time + max(0.0, float(self.config.latency_s))
        self.cmd_queue.append((deliver_at, GamepadCommand(u_steer=u_s, u_pace=u_p)))

    def submit_direct_command(self, sim_time: float, cmd: GamepadCommand) -> None:
        """Used for real-time human keyboard/gamepad input (bypasses async query timer)."""
        u_s = _clamp(float(cmd.u_steer), -1.0, 1.0)
        u_p = _clamp(float(cmd.u_pace), -1.0, 1.0)
        if self.config.latency_s <= 1e-6:
            self.u_raw_steer = u_s
            self.u_raw_pace = u_p
            self.u_held_steer = u_s
            self.u_held_pace = u_p
            self.last_cmd_time = sim_time
        else:
            self.cmd_queue.append((sim_time + self.config.latency_s, GamepadCommand(u_steer=u_s, u_pace=u_p)))

    def _update_sync_metrics(self, dt: float, yaw_rate: float) -> None:
        self._total_time += dt
        # Track RMS angular jerk on realized yaw rate
        dwz = (yaw_rate - self._prev_wz) / max(1e-6, dt)
        ddwz = (dwz - self._prev_dwz) / max(1e-6, dt)
        if self._jerk_n > 2:
            self._jerk_sq_sum += ddwz * ddwz
        self._jerk_n += 1
        self._prev_wz = yaw_rate
        self._prev_dwz = dwz

        # Track steering sign-reversal chatter rate
        sgn = 1 if self.u_med_steer > 0.12 else (-1 if self.u_med_steer < -0.12 else 0)
        if sgn != 0 and self._prev_steer_sign != 0 and sgn != self._prev_steer_sign:
            self._sign_flips += 1
        if sgn != 0:
            self._prev_steer_sign = sgn

        self._buf_steer.append(self.u_med_steer)
        self._buf_wz.append(yaw_rate)
        self._sync_eval_counter += 1

        if self._sync_eval_counter >= 30 and len(self._buf_steer) >= 90:
            self._sync_eval_counter = 0
            u_arr = np.asarray(self._buf_steer, dtype=np.float64)
            w_arr = np.asarray(self._buf_wz, dtype=np.float64)
            if float(np.std(u_arr)) > 0.06 and float(np.std(w_arr)) > 0.05:
                best_r = 0.0
                best_lag = 0
                n = len(u_arr)
                # Search causal response lag in [0, 0.9 s] with 0.05 s (3-tick) resolution
                for lag in range(0, min(55, n // 2), 3):
                    x = u_arr[: n - lag]
                    y = w_arr[lag:]
                    xm = x - np.mean(x)
                    ym = y - np.mean(y)
                    denom = math.sqrt(float(np.dot(xm, xm) * np.dot(ym, ym)))
                    if denom > 1e-8:
                        r = float(np.dot(xm, ym)) / denom
                        if abs(r) > abs(best_r):
                            best_r = r
                            best_lag = lag
                self._sync_corr = _clamp(best_r, -1.0, 1.0)
                self._sync_lag_s = best_lag * dt

    def step_tick(self, sim_time: float, dt: float, yaw_rate: float, pain_flag: bool) -> Tuple[float, float, List[float]]:
        """Deliver delayed commands, apply nonlinear coupling & lease decay, return anonymous 4-ch reins."""
        while self.cmd_queue and self.cmd_queue[0][0] <= sim_time + 1e-9:
            _, delivered = self.cmd_queue.popleft()
            self.u_raw_steer = delivered.u_steer
            self.u_raw_pace = delivered.u_pace
            self.u_held_steer = delivered.u_steer
            self.u_held_pace = delivered.u_pace
            self.last_cmd_time = sim_time

        age = sim_time - self.last_cmd_time
        # INV-06 dead-man lease: smoothly decay held reins to 0 if pilot stalls/disconnects
        if age > self.config.lease_timeout_s:
            decay = math.exp(-dt / 1.5)
            self.u_held_steer *= decay
            self.u_held_pace *= decay
        elif self.config.coupling_mode == "nonlinear" and self.config.latency_s >= 0.70:
            # Anti-phase-inversion pulse decay under high async latency
            pdec = math.exp(-dt / max(0.35, self.config.pulse_decay_tau_s))
            self.u_held_steer *= pdec

        # Update instantaneous alignment error and hysteretic coupling lambda(t) (Paper 21 Eq. 3)
        target_wz = 1.45 * self.u_med_steer
        inst_err = _clamp(abs(target_wz - yaw_rate) / 1.8, 0.0, 1.0)
        if pain_flag:
            inst_err = 1.0
        self._sync_err_ema += (inst_err - self._sync_err_ema) * (1.0 - math.exp(-dt / 1.2))

        if self.config.coupling_mode == "nonlinear":
            sig_up = 1.0 / (1.0 + math.exp(-8.0 * (self._sync_err_ema - 0.55)))
            sig_dn = 1.0 / (1.0 + math.exp(-8.0 * (0.32 - self._sync_err_ema)))
            dlam = self.config.kappa_up * sig_up * (1.0 - self.lambda_auth) - self.config.kappa_fade * sig_dn * self.lambda_auth
            self.lambda_auth = _clamp(self.lambda_auth + dlam * dt, 0.0, 1.0)

            # Nonlinear rein shaping: deadzone + lambda-modulated smooth tanh contrast
            gain = self.config.rein_gain_lo + (self.config.rein_gain_hi - self.config.rein_gain_lo) * self.lambda_auth
            dead = 0.04 * (1.0 - 0.6 * self.lambda_auth)
            s_in = self.u_held_steer
            if abs(s_in) < dead:
                s_shaped = 0.0
            else:
                s_shaped = math.tanh(gain * s_in)
            p_shaped = math.tanh(gain * self.u_held_pace)
            alpha = 1.0 - math.exp(-dt / max(dt, self.config.cmd_smooth_tau_s))
            self.u_med_steer += (s_shaped - self.u_med_steer) * alpha
            self.u_med_pace += (p_shaped - self.u_med_pace) * alpha
        else:
            # Raw linear pass-through ablation
            self.u_med_steer = _clamp(self.u_held_steer, -1.0, 1.0)
            self.u_med_pace = _clamp(self.u_held_pace, -1.0, 1.0)

        self._update_sync_metrics(dt, yaw_rate)

        # Architecture A: encode into 4 non-negative bilateral opponent sensory channels [0, 1]
        rein_sensors = [
            _clamp(self.u_med_steer, 0.0, 1.0),
            _clamp(-self.u_med_steer, 0.0, 1.0),
            _clamp(self.u_med_pace, 0.0, 1.0),
            _clamp(-self.u_med_pace, 0.0, 1.0),
        ]
        return self.u_med_steer, self.u_med_pace, rein_sensors

    def get_metrics(self) -> Dict[str, float]:
        rms_jerk = math.sqrt(self._jerk_sq_sum / max(1, self._jerk_n - 2)) if self._jerk_n > 3 else 0.0
        chatter_hz = self._sign_flips / max(1e-6, self._total_time)
        return {
            "sync_corr": self._sync_corr,
            "sync_lag_s": self._sync_lag_s,
            "sync_err_ema": self._sync_err_ema,
            "lambda_auth": self.lambda_auth,
            "rms_yaw_jerk": rms_jerk,
            "chatter_hz": chatter_hz,
        }


# =============================================================================
# Plane 4: Symbiotic 3D MuJoCo 4.1.0 Bio-Quadruped World (Testbed A)
# =============================================================================


@dataclass
class SymbioticQuadrupedConfig:
    seed: int = 101
    dt: float = 1.0 / 60.0
    substeps: int = 3
    start_stage: int = 0
    lock_stage: bool = False
    arena_half_extent: float = 4.8
    capture_radius: float = 0.48
    decoy_radius: float = 0.46
    antenna_mode: str = "ambiguous"  # "ambiguous" (both beacons identical) or "off" (pure blind steed)
    rein_bridge_energy: float = 0.0  # Optional world-side LIMA fading micro-bridge (0.0 = strictly sparse)
    leg_gains: List[float] = field(default_factory=lambda: [1.0, 1.0, 1.0, 1.0])
    floor_friction: float = NOMINAL_FRICTION
    payload_kg: float = 0.0
    middleware: SymbioticMiddlewareConfig = field(default_factory=SymbioticMiddlewareConfig)


class SymbioticQuadrupedWorld:
    """Zero-cheat 3D MuJoCo 4.1.0 Symbiotic Two-Robot Teleoperation World (M=4, K=14, P=4)."""

    PORT_CONFIG = PortConfig(num_actuators=4, num_sensors=14, num_proprio=4, dt=1.0 / 60.0)

    def __init__(
        self,
        config: Optional[SymbioticQuadrupedConfig] = None,
        xml_string: Optional[str] = None,
    ) -> None:
        self.config = config or SymbioticQuadrupedConfig()
        xml = xml_string if xml_string is not None else XML_PATH.read_text(encoding="utf-8")
        self.model = mujoco.MjModel.from_xml_string(xml)
        self.data = mujoco.MjData(self.model)
        self._rng = Mulberry32(self.config.seed)
        self.middleware = SymbioticMiddleware(self.config.middleware)

        self.stage: int = max(0, min(len(STAGES) - 1, int(self.config.start_stage)))
        self.lock_stage: bool = bool(self.config.lock_stage)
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
        self.decoy_hits: int = 0
        self.timeouts: int = 0
        self.falls: int = 0
        self.window: List[int] = []

        self.active_x: float = 1.05
        self.active_y: float = 0.0
        self.has_decoy: bool = False
        self.decoy_x: float = -1.05
        self.decoy_y: float = 0.0

        self._prev_absorbed: float = 0.0
        self._prev_pain: float = 0.0
        self._foot_ema: List[float] = [0.5, 0.5, 0.5, 0.5]
        self._vfwd_filt: float = 0.0
        self._wz_filt: float = 0.0
        self._last_sensors: List[float] = [0.0] * 14
        self._last_proprio: List[float] = [0.0] * 4
        self._last_u: List[float] = [0.0] * 4
        self._last_rein_sensors: List[float] = [0.0] * 4
        self._last_goggles: Optional[GogglesFrame] = None
        self._last_target_bearing: float = 0.0
        self._last_target_dist: float = 1.05
        self._last_v_tow: float = 0.0
        self._last_speed: float = 0.0
        self._v_tow_ema: float = 0.0
        self._speed_ema: float = 0.0
        self._bridge_cooldown: int = 0

        self.trail: List[Tuple[float, float]] = []
        self.history: List[Dict[str, Any]] = []
        self.fault_events: List[Dict[str, Any]] = []
        self._bucket_cap_start: int = 0
        self._bucket_dec_start: int = 0
        self._bucket_to_start: int = 0
        self._bucket_ticks: int = 0

        mujoco.mj_forward(self.model, self.data)
        self.spawn_targets()

    def _apply_physics_params(self) -> None:
        scale = self.floor_friction / NOMINAL_FRICTION
        self.model.geom_friction[:, 0] = self.floor_friction
        self.model.geom_friction[:, 1] = 0.02 * scale
        self.model.body_mass[1] = BASE_TORSO_MASS_KG + self.payload_kg
        mujoco.mj_setConst(self.model, self.data)

    def set_leg_gain(self, leg_idx: int, gain: float) -> None:
        idx = int(leg_idx)
        if 0 <= idx < 4:
            self.leg_gains[idx] = _clamp(float(gain), 0.0, 1.5)
            self.fault_events.append({
                "time": self.sim_time,
                "day": self.sim_time / DAY_DURATION_S,
                "label": f"{LEG_NAMES[idx]}={self.leg_gains[idx]:.0%}",
            })

    def set_floor_friction(self, mu: float) -> None:
        self.floor_friction = _clamp(float(mu), 0.05, 2.0)
        self._apply_physics_params()
        self.fault_events.append({
            "time": self.sim_time,
            "day": self.sim_time / DAY_DURATION_S,
            "label": f"mu={self.floor_friction:.2f}",
        })

    def set_payload_kg(self, extra_kg: float) -> None:
        self.payload_kg = _clamp(float(extra_kg), 0.0, 6.0)
        self._apply_physics_params()
        self.fault_events.append({
            "time": self.sim_time,
            "day": self.sim_time / DAY_DURATION_S,
            "label": f"+{self.payload_kg:.1f}kg",
        })

    def restore_all_perturbations(self) -> None:
        self.leg_gains = [1.0, 1.0, 1.0, 1.0]
        self.floor_friction = NOMINAL_FRICTION
        self.payload_kg = 0.0
        self._apply_physics_params()
        self.fault_events.append({
            "time": self.sim_time,
            "day": self.sim_time / DAY_DURATION_S,
            "label": "RESTORE",
        })

    def set_stage(self, stage_idx: int, lock: Optional[bool] = None) -> None:
        self.stage = max(0, min(len(STAGES) - 1, int(stage_idx)))
        if lock is not None:
            self.lock_stage = bool(lock)
        self.window.clear()
        self.spawn_targets()

    def reset_body_pose(self) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self._apply_physics_params()
        self.cpg_phase = 0.0
        self.flip_time = 0.0
        self._foot_ema = [0.5, 0.5, 0.5, 0.5]
        self._vfwd_filt = 0.0
        self._wz_filt = 0.0
        self.trail.clear()
        self.spawn_targets()

    def spawn_targets(self) -> None:
        dist_m, spread, _, has_decoy, min_sep, _ = STAGES[self.stage]
        px, py = float(self.data.qpos[0]), float(self.data.qpos[1])
        yaw, _, _ = _quat_to_yaw_roll_pitch(self.data.qpos[3:7])
        lim = self.config.arena_half_extent

        def _place(angle_world: float, r: float) -> Tuple[float, float]:
            bx = _clamp(px + r * math.cos(angle_world), -lim, lim)
            by = _clamp(py + r * math.sin(angle_world), -lim, lim)
            if math.hypot(bx - px, by - py) < 0.75:
                ang_in = math.atan2(-py, -px) + self._rng.uniform(-0.6, 0.6)
                bx = _clamp(px + r * math.cos(ang_in), -lim, lim)
                by = _clamp(py + r * math.sin(ang_in), -lim, lim)
            return bx, by

        ang_a = yaw + self._rng.uniform(-spread, spread)
        ax, ay = _place(ang_a, dist_m)
        self.active_x, self.active_y = ax, ay
        self.has_decoy = bool(has_decoy)

        if self.has_decoy:
            # Place physically identical decoy at symmetric distance with angular sep >= min_sep
            side = 1.0 if self._rng.next_float() < 0.5 else -1.0
            sep = self._rng.uniform(min_sep, min(math.pi, min_sep + 0.9))
            act_world_ang = math.atan2(ay - py, ax - px)
            dx, dy = _place(act_world_ang + side * sep, dist_m)
            # Ensure decoy is not accidentally right on top of active target
            if math.hypot(dx - ax, dy - ay) < 1.15:
                dx, dy = _place(act_world_ang - side * sep, dist_m)
            self.decoy_x, self.decoy_y = dx, dy
        self.t_trial = 0.0

    def _stereo_antenna_response(self, px: float, py: float, yaw: float, bx: float, by: float) -> Tuple[float, float]:
        dx, dy = bx - px, by - py
        dist = math.hypot(dx, dy)
        bearing = _wrap_angle(math.atan2(dy, dx) - yaw)
        prox = math.exp(-dist / 3.4)
        s0 = prox * (0.18 + 0.82 * (0.5 + 0.5 * math.cos(bearing - 0.90)))
        s1 = prox * (0.18 + 0.82 * (0.5 + 0.5 * math.cos(bearing + 0.90)))
        return s0, s1

    def _public_state(self) -> Dict[str, Any]:
        d = self.data
        px, py = float(d.qpos[0]), float(d.qpos[1])
        yaw, roll, pitch = _quat_to_yaw_roll_pitch(d.qpos[3:7])
        dx_a, dy_a = self.active_x - px, self.active_y - py
        dist_a = math.hypot(dx_a, dy_a)
        bear_a = _wrap_angle(math.atan2(dy_a, dx_a) - yaw)

        dec_bear: Optional[float] = None
        dec_dist: Optional[float] = None
        if self.has_decoy:
            dx_b, dy_b = self.decoy_x - px, self.decoy_y - py
            dec_dist = math.hypot(dx_b, dy_b)
            dec_bear = _wrap_angle(math.atan2(dy_b, dx_b) - yaw)

        vx, vy = float(d.qvel[0]), float(d.qvel[1])
        v_fwd = vx * math.cos(yaw) + vy * math.sin(yaw)
        v_tow = (vx * dx_a + vy * dy_a) / max(0.05, dist_a)
        speed = math.hypot(vx, vy)
        wz = float(d.qvel[5])
        pain_flag = abs(roll) > 1.7 or abs(pitch) > 1.7 or float(d.qpos[2]) < 0.12

        return {
            "time": self.sim_time,
            "day": self.sim_time / DAY_DURATION_S,
            "stage": self.stage,
            "trial_time": self.t_trial,
            "trial_timeout": STAGES[self.stage][2],
            "px": px,
            "py": py,
            "pz": float(d.qpos[2]),
            "yaw": yaw,
            "roll": roll,
            "pitch": pitch,
            "target_bearing": bear_a,
            "target_dist": dist_a,
            "decoy_bearing": dec_bear,
            "decoy_dist": dec_dist,
            "speed_fwd": v_fwd,
            "v_tow": v_tow,
            "speed": speed,
            "yaw_rate": wz,
            "foot_load": self._foot_ema[:],
            "pain_flag": pain_flag,
        }

    def _build_observation(self, pub: Dict[str, Any], rein_sensors: List[float]) -> Observation:
        d = self.data
        dt = self.config.dt
        px, py, yaw = float(pub["px"]), float(pub["py"]), float(pub["yaw"])
        self._last_target_bearing = float(pub["target_bearing"])
        self._last_target_dist = float(pub["target_dist"])
        self._last_v_tow = float(pub["v_tow"])
        self._last_speed = float(pub["speed"])
        self._v_tow_ema += (self._last_v_tow - self._v_tow_ema) * 0.03
        self._speed_ema += (self._last_speed - self._speed_ema) * 0.03

        # 1. Strictly symmetric onboard beacon antennas s[0..1] (ZERO target-identity leak!)
        if self.config.antenna_mode == "off":
            s0, s1 = 0.0, 0.0
        else:
            a0, a1 = self._stereo_antenna_response(px, py, yaw, self.active_x, self.active_y)
            if self.has_decoy:
                b0, b1 = self._stereo_antenna_response(px, py, yaw, self.decoy_x, self.decoy_y)
                s0 = max(a0, b0)
                s1 = max(a1, b1)
            else:
                s0, s1 = a0, a1

        # 2. Strictly egocentric kinematics s[2..5] (NO active-target velocity leak!)
        a_kin = 1.0 - math.exp(-dt / 0.08)
        self._vfwd_filt += (float(pub["speed_fwd"]) - self._vfwd_filt) * a_kin
        self._wz_filt += (float(pub["yaw_rate"]) - self._wz_filt) * a_kin

        # 3. Cycle-averaged 4-foot load sensors s[6..9]
        a_ft = 1.0 - math.exp(-dt / 0.35)
        for i in range(4):
            f_i = _clamp(float(d.sensordata[i]) / 22.0, 0.0, 1.0)
            self._foot_ema[i] += (f_i - self._foot_ema[i]) * a_ft

        # 4. Anonymous narrow-waist rein sensations s[10..13] (Architecture A)
        sensors = [
            s0,
            s1,
            _clamp(self._vfwd_filt / 0.65, 0.0, 1.0),
            _clamp(-self._vfwd_filt / 0.65, 0.0, 1.0),
            _clamp(self._wz_filt / 2.2, 0.0, 1.0),
            _clamp(-self._wz_filt / 2.2, 0.0, 1.0),
            self._foot_ema[0],
            self._foot_ema[1],
            self._foot_ema[2],
            self._foot_ema[3],
            rein_sensors[0],
            rein_sensors[1],
            rein_sensors[2],
            rein_sensors[3],
        ]

        proprio: List[float] = []
        for i in range(4):
            ph_l = self.cpg_phase + LEG_PHASES[i] - SERVO_LAG_RAD
            q_hip = float(d.qpos[7 + 2 * i])
            qd_hip = float(d.qvel[6 + 2 * i])
            amp_est = (q_hip * math.sin(ph_l) + (qd_hip / CPG_OMEGA) * math.cos(ph_l)) / AMP_NORM
            proprio.append(_clamp(amp_est, -1.0, 1.0))

        strain = float(min(1.0, float(np.mean(np.abs(d.actuator_force))) / 36.0))
        self._last_sensors = sensors
        self._last_proprio = proprio
        self._last_rein_sensors = rein_sensors[:]

        return Observation(
            dt=dt,
            sensors=sensors,
            proprio=proprio,
            absorbed_energy=self._prev_absorbed,
            pain=self._prev_pain,
            strain=strain,
            circadian_phase=(self.sim_time / DAY_DURATION_S) % 1.0,
        )

    def _apply_actuators_and_step(self, u: List[float], u_steer_med: float, u_pace_med: float) -> str:
        self._last_u = [_clamp(float(v), -1.0, 1.0) for v in u[:4]]
        self.cpg_phase = (self.cpg_phase + CPG_OMEGA * self.config.dt) % (2.0 * math.pi)
        for i in range(4):
            g = self.leg_gains[i]
            ph = self.cpg_phase + LEG_PHASES[i]
            drv = self._last_u[i]
            hip = 0.56 * drv * math.sin(ph)
            knee = -0.34 * abs(drv) * math.cos(ph)
            self.data.ctrl[2 * i] = _clamp(g * hip, -0.70, 0.70)
            self.data.ctrl[2 * i + 1] = _clamp(g * knee, -0.60, 0.60)
        for _ in range(self.config.substeps):
            mujoco.mj_step(self.model, self.data)

        self.step_count += 1
        self.sim_time += self.config.dt
        self.t_trial += self.config.dt
        self._prev_absorbed = 0.0
        self._prev_pain = 0.0
        self._bucket_ticks += 1

        # Optional LIMA fading micro-bridge treat when horse aligns yaw with active rein
        if self._bridge_cooldown > 0:
            self._bridge_cooldown -= 1
        elif self.config.rein_bridge_energy > 0.0 and abs(u_steer_med) > 0.25:
            wz = float(self.data.qvel[5])
            if (u_steer_med * wz) > 0.20:
                self._prev_absorbed += float(self.config.rein_bridge_energy)
                self._bridge_cooldown = 45

        if self.step_count % 6 == 0:
            self.trail.append((float(self.data.qpos[0]), float(self.data.qpos[1])))
            if len(self.trail) > 220:
                self.trail.pop(0)

        px, py = float(self.data.qpos[0]), float(self.data.qpos[1])
        dist_a = math.hypot(self.active_x - px, self.active_y - py)
        dist_b = math.hypot(self.decoy_x - px, self.decoy_y - py) if self.has_decoy else 999.0
        outcome = ""

        if dist_a < self.config.capture_radius:
            self._prev_absorbed += 0.28
            self.captures += 1
            outcome = "capture"
            self.window.append(1)
            if len(self.window) > 12:
                self.window.pop(0)
            if (
                not self.lock_stage
                and len(self.window) >= 8
                and (sum(self.window) / len(self.window)) >= 0.75
                and self.stage < len(STAGES) - 1
            ):
                self.stage += 1
                self.window.clear()
            self.spawn_targets()
        elif self.has_decoy and dist_b < self.config.decoy_radius:
            # Strict LIMA zero-pain decoy fail: 0 calories, respawn trial
            self.decoy_hits += 1
            outcome = "decoy"
            self.window.append(0)
            if len(self.window) > 12:
                self.window.pop(0)
            self.spawn_targets()
        elif self.t_trial >= STAGES[self.stage][2]:
            self.timeouts += 1
            outcome = "timeout"
            self.window.append(0)
            if len(self.window) > 12:
                self.window.pop(0)
            self.spawn_targets()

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

        if outcome:
            self.middleware.notify_outcome(outcome)

        if self._bucket_ticks >= 1800:  # Every 30 s (0.2 sim days)
            dc = self.captures - self._bucket_cap_start
            dd = self.decoy_hits - self._bucket_dec_start
            dt_o = self.timeouts - self._bucket_to_start
            tot = max(1, dc + dd + dt_o)
            mm = self.middleware.get_metrics()
            self.history.append({
                "day": self.sim_time / DAY_DURATION_S,
                "caps": dc,
                "decoys": dd,
                "timeouts": dt_o,
                "wr": dc / tot,
                "disc": dc / max(1, dc + dd),
                "sync_corr": mm["sync_corr"],
                "lambda_auth": mm["lambda_auth"],
                "stage": self.stage,
            })
            if len(self.history) > 120:
                self.history.pop(0)
            self._bucket_cap_start = self.captures
            self._bucket_dec_start = self.decoy_hits
            self._bucket_to_start = self.timeouts
            self._bucket_ticks = 0

        return outcome

    def step(
        self,
        agent: BlackBoxAgent,
        pilot: Any,
        include_telemetry: bool = True,
    ) -> Optional[Dict[str, Any]]:
        """Advance 1 tick (60 Hz) uniting Interchangeable Pilot <-> Middleware <-> BlackBoxAgent."""
        pub = self._public_state()
        goggles: Optional[GogglesFrame] = None
        if self.middleware.should_query_pilot(self.sim_time):
            goggles = self.middleware.build_goggles(pub)
            self._last_goggles = goggles
            if goggles.is_sleep_boundary and hasattr(pilot, "on_sleep_cycle"):
                pilot.on_sleep_cycle()
            cmd = pilot.act(goggles)
            self.middleware.submit_pilot_command(self.sim_time, cmd)

        u_s, u_p, rein_sensors = self.middleware.step_tick(
            self.sim_time, self.config.dt, float(pub["yaw_rate"]), bool(pub["pain_flag"])
        )
        obs = self._build_observation(pub, rein_sensors)
        act = agent.step(obs)
        outcome = self._apply_actuators_and_step(act.actuators, u_s, u_p)
        if outcome and hasattr(pilot, "on_episode_outcome"):
            g_end = goggles if goggles is not None else self.middleware.build_goggles(pub)
            pilot.on_episode_outcome(outcome, g_end)
        return self.get_telemetry() if include_telemetry else None

    def step_flat_baseline(
        self,
        pilot: Any,
        include_telemetry: bool = True,
    ) -> Optional[Dict[str, Any]]:
        """Flat-Output Drone Equivalent (open-loop scripted trot directly obeying gamepad)."""
        pub = self._public_state()
        goggles: Optional[GogglesFrame] = None
        if self.middleware.should_query_pilot(self.sim_time):
            goggles = self.middleware.build_goggles(pub)
            self._last_goggles = goggles
            if goggles.is_sleep_boundary and hasattr(pilot, "on_sleep_cycle"):
                pilot.on_sleep_cycle()
            cmd = pilot.act(goggles)
            self.middleware.submit_pilot_command(self.sim_time, cmd)

        u_s, u_p, rein_sensors = self.middleware.step_tick(
            self.sim_time, self.config.dt, float(pub["yaw_rate"]), bool(pub["pain_flag"])
        )
        self._build_observation(pub, rein_sensors)
        u_flat = flat_trot_from_gamepad(u_s, u_p)
        outcome = self._apply_actuators_and_step(u_flat, u_s, u_p)
        if outcome and hasattr(pilot, "on_episode_outcome"):
            g_end = goggles if goggles is not None else self.middleware.build_goggles(pub)
            pilot.on_episode_outcome(outcome, g_end)
        return self.get_telemetry() if include_telemetry else None

    def get_telemetry(self) -> Dict[str, Any]:
        wr = sum(self.window) / len(self.window) if self.window else 0.0
        yaw, roll, pitch = _quat_to_yaw_roll_pitch(self.data.qpos[3:7])
        mm = self.middleware.get_metrics()
        tot_choices = self.captures + self.decoy_hits
        return {
            "step": self.step_count,
            "time": self.sim_time,
            "day": self.sim_time / DAY_DURATION_S,
            "stage": self.stage,
            "stage_label": STAGES[self.stage][5],
            "captures": self.captures,
            "decoy_hits": self.decoy_hits,
            "timeouts": self.timeouts,
            "falls": self.falls,
            "win_rate": wr,
            "discrimination": (self.captures / tot_choices) if tot_choices > 0 else 0.0,
            "pos": [float(self.data.qpos[0]), float(self.data.qpos[1]), float(self.data.qpos[2])],
            "yaw": yaw,
            "roll": roll,
            "pitch": pitch,
            "active_beacon": [self.active_x, self.active_y],
            "has_decoy": self.has_decoy,
            "decoy_beacon": [self.decoy_x, self.decoy_y],
            "target_dist": self._last_target_dist,
            "target_bearing": self._last_target_bearing,
            "v_tow": self._last_v_tow,
            "v_tow_ema": self._v_tow_ema,
            "speed_ema": self._speed_ema,
            "foot_load": self._foot_ema[:],
            "leg_gains": self.leg_gains[:],
            "floor_friction": self.floor_friction,
            "payload_kg": self.payload_kg,
            "rein_sensors": self._last_rein_sensors[:],
            "u_med_steer": self.middleware.u_med_steer,
            "u_med_pace": self.middleware.u_med_pace,
            "sync_corr": mm["sync_corr"],
            "sync_lag_s": mm["sync_lag_s"],
            "lambda_auth": mm["lambda_auth"],
            "rms_yaw_jerk": mm["rms_yaw_jerk"],
            "chatter_hz": mm["chatter_hz"],
            "coaching_cue": self._last_goggles.coaching_cue if self._last_goggles else "ALIGNED",
            "sensors": self._last_sensors[:],
            "proprio": self._last_proprio[:],
            "actuators": self._last_u[:],
        }
