"""Demo 06 — 2D/2.5D 3-Finger Manipulator & Screw-Turning Lab (Python Canonical).

Strictly adheres to the zero-cheat `BlackBoxAgent` boundary (`PortConfig(M=7, K=14, P=7)`):
- Interacts with the organism ONLY via `agent.step(Observation) -> Action`.
- ZERO access to organism internals, weights, neuromodulators, or sleep flags.

Embodiment (`M=7, K=14, P=7`, dt=1/60 s):
- Actuators (`M=7` in `[-1, 1]`):
    u[0], u[1] : Finger 0 (Bottom Thumb, 270 deg) radial close (+1) / open (-1), tangential CW (+1) / CCW (-1)
    u[2], u[3] : Finger 1 (Upper-Left Index, 150 deg) radial, tangential
    u[4], u[5] : Finger 2 (Upper-Right Middle, 30 deg) radial, tangential
    u[6]       : Mechanically bounded rotating wrist drive CW (+1) / CCW (-1), hard stop at +/-55 deg
- Sensors (`K=14` in `[0, 1]`, physically grounded & identical across D1-D6 -> zero CPP):
    s[0..2] : Finger 0..2 Hookean normal contact force F_n
    s[3..5] : Finger 0..2 Coulomb tangential traction/shear load F_t
    s[6..8] : Finger 0..2 near-field capacitive/whisker proximity to rod surface exp(-gap / 28)
    s[9]    : Wrist CW stop proximity clamp(+theta_w / W_MAX, 0, 1)
    s[10]   : Wrist CCW unwind posture clamp(-theta_w / W_MAX, 0, 1)
    s[11]   : Tripod wrench force-closure & socket centering stability
    s[12]   : Tactile CW thread-click / active positive rotation impulse
    s[13]   : Axial thread depth / seating progress (0.3*seated_prox + 0.7*depth)
- Proprioceptors (`P=7` in `[-1, 1]`):
    p[0..5] : Normalized finger radial closures & tangential angles (sign-matched to u[0..5])
    p[6]    : Normalized wrist angle theta_w / W_MAX (sign-matched to u[6])

LIMA Zero-Pain Coaching Ethics:
- Coaching NEVER injects pain for slow trials, drops, or missed goals.
- pain > 0 occurs strictly on real physical structural overload:
    1) Finger over-crush (max F_n > 0.92)
    2) Hard wrist mechanical stop slam (|theta_w| >= 0.96*W_MAX with drive into stop)

6-Grade Stacked Primitive-to-Meta-Skill Curriculum (Reorderable Sequencer + Delays):
- `d1` : Contact & Tripod Opposition (spindle-guided rod -> balanced gentle 2-3 finger contact)
- `d2` : Centered Floating Hold (fading spindle stiffness -> free-floating 3-finger balance at L4)
- `d3` : Single-Stroke CW Twist (+18 -> +52 deg continuous torque turn)
- `d4` : Regrip & Wrist Reset (disengagement meta-skill bridge: open fingers -> unwind wrist -> re-grip)
- `d5` : Cyclical Multi-Stroke Screwing (90 -> 360 deg cumulative depth, physically impossible without gaiting)
- `d6` : Pick-Up, Seat & Screw + Slip Recovery (offset rod -> gather/seat -> cyclical screw + slip recovery)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from organism.python.interface import BlackBoxAgent, Observation, PortConfig
from organism.python.prng import Mulberry32


def _clamp(v: float, lo: float, hi: float) -> float:
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


BASE_ANGLES: Tuple[float, float, float] = (
    math.pi * 0.5,         # F0: Bottom Thumb (+90 deg in screen +Y-down frame)
    -5.0 * math.pi / 6.0,  # F1: Upper-Left Index (-150 deg)
    -math.pi / 6.0,        # F2: Upper-Right Middle (-30 deg)
)

CLASS_META: Dict[str, Dict[str, Any]] = {
    "d1": {
        "id": "d1",
        "short": "D1 · Tripod Contact",
        "name": "Grade D1: Contact & Tripod Opposition",
        "summary": "Close fingers onto spindle-guided rod and maintain balanced, gentle opposing contact without over-crushing",
        "color": "#38bdf8",
    },
    "d2": {
        "id": "d2",
        "short": "D2 · Floating Hold",
        "name": "Grade D2: Centered Floating Hold (Spindle Fading)",
        "summary": "Hold rod centered as mechanical spindle stiffness fades from 75% to 0% free-floating transfer",
        "color": "#06b6d4",
    },
    "d3": {
        "id": "d3",
        "short": "D3 · Single Twist",
        "name": "Grade D3: Single-Stroke CW Twist",
        "summary": "Coordinate tripod opposition with smooth wrist/finger torque to rotate the rod +18° → +52° CW",
        "color": "#10b981",
    },
    "d4": {
        "id": "d4",
        "short": "D4 · Regrip Reset",
        "name": "Grade D4: Regrip & Wrist Reset (Disengagement Bridge)",
        "summary": "Start at CW wrist limit, release grip cleanly, unwind wrist CCW without unscrewing, and re-grip",
        "color": "#f59e0b",
    },
    "d5": {
        "id": "d5",
        "short": "D5 · Cyclical Screw",
        "name": "Grade D5: Cyclical Multi-Stroke Screwing (90° → 360°)",
        "summary": "Drive threaded screw 90° → 360° (depth 1.0) past the ±55° wrist stop via repeated grip-twist-release-reset gaiting",
        "color": "#f97316",
    },
    "d6": {
        "id": "d6",
        "short": "D6 · Seat & Recover",
        "name": "Grade D6: Pick-Up, Seat & Screw + Slip Recovery",
        "summary": "Gather offset rod into threaded socket, screw 120° → 270°, and recover from random friction slips",
        "color": "#a855f7",
    },
}

DEFAULT_SCHEDULE: Tuple[Dict[str, Any], ...] = (
    {"id": "d1", "enabled": True, "delay_sec": 0.0},
    {"id": "d2", "enabled": True, "delay_sec": 0.0},
    {"id": "d3", "enabled": True, "delay_sec": 0.0},
    {"id": "d4", "enabled": True, "delay_sec": 0.0},
    {"id": "d5", "enabled": True, "delay_sec": 0.0},
    {"id": "d6", "enabled": True, "delay_sec": 0.0},
)

D1_LADDER: Tuple[Dict[str, Any], ...] = (
    {"min_fingers": 2, "hold_sec": 0.40, "spindle_k": 1.0, "time_limit": 12.0, "stage": "2-Finger Touch (0.40s)"},
    {"min_fingers": 2, "hold_sec": 0.65, "spindle_k": 1.0, "time_limit": 12.0, "stage": "2-Finger Oppose (0.65s)"},
    {"min_fingers": 2, "hold_sec": 0.90, "spindle_k": 0.95, "time_limit": 13.0, "stage": "Steady Pinch (0.90s)"},
    {"min_fingers": 3, "hold_sec": 0.75, "spindle_k": 0.9, "time_limit": 13.0, "stage": "3-Finger Tripod (0.75s)"},
    {"min_fingers": 3, "hold_sec": 1.15, "spindle_k": 0.85, "time_limit": 14.0, "stage": "Balanced Tripod (1.15s)"},
)

D2_LADDER: Tuple[Dict[str, Any], ...] = (
    {"spindle_k": 0.75, "drift_amp": 2.0, "hold_sec": 0.80, "max_r": 24.0, "time_limit": 13.0, "stage": "75% Spindle (0.80s)"},
    {"spindle_k": 0.45, "drift_amp": 3.5, "hold_sec": 1.00, "max_r": 24.0, "time_limit": 13.0, "stage": "45% Spindle (1.00s)"},
    {"spindle_k": 0.22, "drift_amp": 5.0, "hold_sec": 1.25, "max_r": 23.0, "time_limit": 14.0, "stage": "22% Spindle (1.25s)"},
    {"spindle_k": 0.08, "drift_amp": 6.5, "hold_sec": 1.50, "max_r": 22.0, "time_limit": 14.0, "stage": "8% Spindle (1.50s)"},
    {"spindle_k": 0.00, "drift_amp": 7.5, "hold_sec": 1.75, "max_r": 22.0, "time_limit": 15.0, "stage": "Free-Float Hold (0%)"},
)

D3_LADDER: Tuple[Dict[str, Any], ...] = (
    {"start_w_deg": -32.0, "target_deg": 18.0, "spindle_k": 0.9, "time_limit": 14.0, "stage": "Micro-Twist (+18°)"},
    {"start_w_deg": -28.0, "target_deg": 28.0, "spindle_k": 0.85, "time_limit": 14.0, "stage": "Quarter Stroke (+28°)"},
    {"start_w_deg": -20.0, "target_deg": 38.0, "spindle_k": 0.80, "time_limit": 15.0, "stage": "Mid Stroke (+38°)"},
    {"start_w_deg": -12.0, "target_deg": 46.0, "spindle_k": 0.75, "time_limit": 15.0, "stage": "Full Stroke (+46°)"},
    {"start_w_deg": 0.0,   "target_deg": 52.0, "spindle_k": 0.70, "time_limit": 16.0, "stage": "Center-Start (+52°)"},
)

D4_LADDER: Tuple[Dict[str, Any], ...] = (
    {"start_w_deg": 44.0, "unwind_deg": 18.0,  "need_regrip": False, "max_back_deg": 16.0, "rel_fn": 0.22, "time_limit": 14.0, "stage": "Loosen & Unwind (+18°)"},
    {"start_w_deg": 46.0, "unwind_deg": 4.0,   "need_regrip": False, "max_back_deg": 15.0, "rel_fn": 0.16, "time_limit": 14.0, "stage": "Open & Center (+4°)"},
    {"start_w_deg": 46.0, "unwind_deg": -8.0,  "need_regrip": True,  "max_back_deg": 14.0, "rel_fn": 0.14, "time_limit": 16.0, "stage": "Reset + Re-Grip (-8°)"},
    {"start_w_deg": 48.0, "unwind_deg": -16.0, "need_regrip": True,  "max_back_deg": 12.0, "rel_fn": 0.12, "time_limit": 16.0, "stage": "Deep Reset + Grip (-16°)"},
    {"start_w_deg": 50.0, "unwind_deg": -24.0, "need_regrip": True,  "max_back_deg": 10.0, "rel_fn": 0.10, "time_limit": 17.0, "stage": "Full Gait Reset (-24°)"},
)

D5_LADDER: Tuple[Dict[str, Any], ...] = (
    {"target_deg": 90.0,  "spindle_k": 0.85, "time_limit": 24.0, "stage": "90° (≥1 Regrip)"},
    {"target_deg": 140.0, "spindle_k": 0.80, "time_limit": 30.0, "stage": "140° (≥2 Gaits)"},
    {"target_deg": 200.0, "spindle_k": 0.75, "time_limit": 38.0, "stage": "200° (≥3 Gaits)"},
    {"target_deg": 280.0, "spindle_k": 0.70, "time_limit": 46.0, "stage": "280° (≥4 Gaits)"},
    {"target_deg": 360.0, "spindle_k": 0.65, "time_limit": 56.0, "stage": "360° Full Thread (Depth 1.0)"},
)

D6_LADDER: Tuple[Dict[str, Any], ...] = (
    {"offset_px": 16.0, "target_deg": 100.0, "slip_prob": 0.00, "time_limit": 28.0, "stage": "Near Seat + 100°"},
    {"offset_px": 22.0, "target_deg": 145.0, "slip_prob": 0.00, "time_limit": 34.0, "stage": "Mid Gather + 145°"},
    {"offset_px": 26.0, "target_deg": 185.0, "slip_prob": 0.14, "time_limit": 42.0, "stage": "Gather + 185° + Mild Slip"},
    {"offset_px": 31.0, "target_deg": 225.0, "slip_prob": 0.22, "time_limit": 48.0, "stage": "Far Gather + 225° + Slip"},
    {"offset_px": 36.0, "target_deg": 270.0, "slip_prob": 0.30, "time_limit": 56.0, "stage": "Full Seat, Screw & Recover"},
)

LADDERS: Dict[str, Tuple[Dict[str, Any], ...]] = {
    "d1": D1_LADDER,
    "d2": D2_LADDER,
    "d3": D3_LADDER,
    "d4": D4_LADDER,
    "d5": D5_LADDER,
    "d6": D6_LADDER,
}


@dataclass
class TriFingerRigConfig:
    dt: float = 1.0 / 60.0
    day_length: float = 150.0
    seed: int = 101
    rod_radius: float = 30.0
    tip_radius: float = 11.0
    r_min: float = 28.0
    r_max: float = 92.0
    t_max: float = 0.42              # +/-24 deg per-finger tangential roll
    w_max: float = math.radians(55.0)  # +/-55 deg mechanical wrist hard stop
    v_rad: float = 105.0             # px/s radial finger speed
    v_tan: float = 1.85              # rad/s tangential finger speed
    v_wrist: float = 2.15            # rad/s wrist rotation speed
    mu_friction: float = 0.88
    seat_radius: float = 20.0
    drop_radius: float = 68.0
    window_size: int = 8
    pass_threshold: float = 0.75
    schedule: Optional[List[Dict[str, Any]]] = None


class TriFingerRigWorld:
    """Zero-cheat 7-DoF 2D/2.5D 3-finger manipulator & screw-turning test bench."""

    PORT_SPEC = PortConfig(num_actuators=7, num_sensors=14, num_proprio=7, dt=1.0 / 60.0)

    def __init__(self, config: Optional[TriFingerRigConfig] = None) -> None:
        self.config = config or TriFingerRigConfig()
        self.rng = Mulberry32(self.config.seed)
        self.time: float = 0.0
        self.tick: int = 0

        # Schedule normalization
        raw_sched = self.config.schedule
        if not raw_sched:
            raw_sched = [dict(item) for item in DEFAULT_SCHEDULE]
        self.schedule: List[Dict[str, Any]] = []
        for entry in raw_sched:
            cid = str(entry.get("id", "d1"))
            if cid not in LADDERS:
                continue
            self.schedule.append(
                {
                    "id": cid,
                    "enabled": bool(entry.get("enabled", True)),
                    "delay_sec": max(0.0, float(entry.get("delay_sec", entry.get("delay_after_sec", 0.0)))),
                }
            )
        if not any(e["enabled"] for e in self.schedule):
            self.schedule[0]["enabled"] = True

        # Curriculum state
        self.sched_idx: int = self._first_enabled_idx(0)
        self.lesson_idx: int = 0
        self.graduated: bool = False
        self.in_delay: bool = False
        self.delay_remaining: float = 0.0
        self.delay_total: float = 0.0
        self.trial_time: float = 0.0
        self.trial_count: int = 0
        self.total_passes: int = 0
        self.total_fails: int = 0
        self.window: List[int] = []
        self.class_completed_days: Dict[str, Optional[float]] = {
            cid: None for cid in CLASS_META.keys()
        }

        # Manipulator joint states
        self.finger_r: List[float] = [66.0, 66.0, 66.0]
        self.finger_t: List[float] = [0.0, 0.0, 0.0]
        self.wrist_angle: float = 0.0
        self.tip_x: List[float] = [0.0, 0.0, 0.0]
        self.tip_y: List[float] = [0.0, 0.0, 0.0]
        self.fn: List[float] = [0.0, 0.0, 0.0]
        self.ft: List[float] = [0.0, 0.0, 0.0]
        self.prox: List[float] = [0.0, 0.0, 0.0]
        self.slip_flags: List[bool] = [False, False, False]

        # Rod / threaded screw state
        self.rod_x: float = 0.0
        self.rod_y: float = 0.0
        self.rod_vx: float = 0.0
        self.rod_vy: float = 0.0
        self.rod_phi: float = 0.0
        self.rod_omega: float = 0.0
        self.rod_seated: bool = True
        self.thread_depth: float = 0.0
        self.target_turn_rad: float = math.radians(360.0)
        self.max_phi_trial: float = 0.0
        self.next_click_rad: float = math.radians(15.0)
        self.rot_click_pulse: float = 0.0
        self.opposition_cue: float = 0.0

        # Trial milestone & gait state machine
        self.hold_accum: float = 0.0
        self.trial_contact_bonus_given: bool = False
        self.trial_seat_bonus_given: bool = False
        self.d4_released: bool = False
        self.d4_unwound: bool = False
        self.d4_unwind_bonus_given: bool = False
        self.d4_min_phi: float = 0.0

        # Gait detector (world telemetry only — never fed to organism)
        # States: 0=idle/open, 1=gripping_turning, 2=released_after_turn, 3=unwound_ready
        self._gait_stage: int = 0
        self._gait_turn_start_phi: float = 0.0
        self._gait_release_wrist: float = 0.0
        self.slip_timer: float = 0.0
        self.slip_cooldown: float = 2.0
        self.last_slip_active: bool = False

        # Cumulative benchmark metrics
        self.total_gait_cycles: int = 0
        self.trial_gait_cycles: int = 0
        self.total_screw_completions: int = 0
        self.total_d4_resets: int = 0
        self.total_seats: int = 0
        self.total_slip_recoveries: int = 0
        self.total_drops: int = 0
        self.total_crush_ticks: int = 0
        self.total_slam_ticks: int = 0
        self.cum_cw_rad: float = 0.0
        self.max_depth_ever: float = 0.0
        self.pending_slip_recovery: bool = False

        # Last wire values
        self.last_actuators: List[float] = [0.0] * 7
        self.last_sensors: List[float] = [0.0] * 14
        self.last_proprio: List[float] = [0.0] * 7
        self.last_pain: float = 0.0
        self.last_energy: float = 0.0
        self._pending_energy: float = 0.0

        self._update_tip_positions()
        self._start_trial()

    def _first_enabled_idx(self, start: int) -> int:
        for i in range(start, len(self.schedule)):
            if self.schedule[i]["enabled"]:
                return i
        return len(self.schedule) - 1

    def _next_enabled_idx(self, after: int) -> int:
        for i in range(after + 1, len(self.schedule)):
            if self.schedule[i]["enabled"]:
                return i
        return -1

    def _current_class_id(self) -> str:
        return self.schedule[self.sched_idx]["id"]

    def _current_lesson(self) -> Dict[str, Any]:
        cid = self._current_class_id()
        ladder = LADDERS[cid]
        idx = min(self.lesson_idx, len(ladder) - 1)
        return ladder[idx]

    def _update_tip_positions(self) -> None:
        for i in range(3):
            a = BASE_ANGLES[i] + self.wrist_angle + self.finger_t[i]
            self.tip_x[i] = self.finger_r[i] * math.cos(a)
            self.tip_y[i] = self.finger_r[i] * math.sin(a)

    def _start_trial(self) -> None:
        cid = self._current_class_id()
        lsn = self._current_lesson()
        self.trial_time = 0.0
        self.trial_count += 1
        self.hold_accum = 0.0
        self.trial_contact_bonus_given = False
        self.trial_seat_bonus_given = False
        self.d4_released = False
        self.d4_unwound = False
        self.d4_unwind_bonus_given = False
        self.trial_gait_cycles = 0
        self._gait_stage = 0
        self._gait_turn_start_phi = 0.0
        self._gait_release_wrist = 0.0
        self.slip_timer = 0.0
        self.slip_cooldown = 3.0 + 2.0 * self.rng.next_float()
        self.pending_slip_recovery = False
        self.last_slip_active = False

        self.rod_vx = 0.0
        self.rod_vy = 0.0
        self.rod_omega = 0.0
        self.rod_phi = 0.0
        self.max_phi_trial = 0.0
        self.thread_depth = 0.0
        self.rot_click_pulse = 0.0
        self.d4_min_phi = 0.0

        if cid == "d1":
            self.rod_x = 0.0
            self.rod_y = 0.0
            self.rod_seated = True
            self.target_turn_rad = math.radians(180.0)
            self.wrist_angle = self.rng.uniform(-0.22, 0.22)
            for i in range(3):
                self.finger_r[i] = self.rng.uniform(58.0, 74.0)
                self.finger_t[i] = self.rng.uniform(-0.10, 0.10)
        elif cid == "d2":
            ang = self.rng.uniform(0.0, 2.0 * math.pi)
            r0 = self.rng.uniform(2.0, 8.0)
            self.rod_x = r0 * math.cos(ang)
            self.rod_y = r0 * math.sin(ang)
            self.rod_seated = True
            self.target_turn_rad = math.radians(180.0)
            self.wrist_angle = self.rng.uniform(-0.18, 0.18)
            for i in range(3):
                self.finger_r[i] = self.rng.uniform(44.0, 54.0)
                self.finger_t[i] = self.rng.uniform(-0.06, 0.06)
        elif cid == "d3":
            self.rod_x = 0.0
            self.rod_y = 0.0
            self.rod_seated = True
            self.target_turn_rad = math.radians(lsn["target_deg"])
            self.next_click_rad = math.radians(12.0)
            self.wrist_angle = math.radians(lsn["start_w_deg"]) + self.rng.uniform(-0.05, 0.05)
            for i in range(3):
                self.finger_r[i] = self.rng.uniform(43.0, 52.0)
                self.finger_t[i] = self.rng.uniform(-0.05, 0.05)
        elif cid == "d4":
            self.rod_x = 0.0
            self.rod_y = 0.0
            self.rod_seated = True
            self.target_turn_rad = math.radians(180.0)
            self.wrist_angle = math.radians(lsn["start_w_deg"])
            # Start firmly gripping the rod at the CW wrist limit!
            for i in range(3):
                self.finger_r[i] = 36.5
                self.finger_t[i] = 0.12
        elif cid == "d5":
            self.rod_x = 0.0
            self.rod_y = 0.0
            self.rod_seated = True
            self.target_turn_rad = math.radians(lsn["target_deg"])
            self.next_click_rad = math.radians(28.0)
            self.wrist_angle = self.rng.uniform(-0.20, 0.10)
            for i in range(3):
                self.finger_r[i] = self.rng.uniform(46.0, 58.0)
                self.finger_t[i] = self.rng.uniform(-0.06, 0.06)
        else:  # d6
            ang = self.rng.uniform(0.0, 2.0 * math.pi)
            off = lsn["offset_px"]
            self.rod_x = off * math.cos(ang)
            self.rod_y = off * math.sin(ang)
            self.rod_seated = False
            self.target_turn_rad = math.radians(lsn["target_deg"])
            self.next_click_rad = math.radians(28.0)
            self.wrist_angle = self.rng.uniform(-0.22, 0.10)
            for i in range(3):
                self.finger_r[i] = self.rng.uniform(74.0, 84.0)
                self.finger_t[i] = self.rng.uniform(-0.08, 0.08)

        self._update_tip_positions()
        self._compute_contact_and_sensors(0.0, [0.0] * 7, update_rod=False)

    def _record_trial_outcome(self, passed: bool) -> None:
        if passed:
            self.total_passes += 1
        else:
            self.total_fails += 1

        self.window.append(1 if passed else 0)
        if len(self.window) > self.config.window_size:
            self.window.pop(0)

        cid = self._current_class_id()
        ladder = LADDERS[cid]
        if (
            not self.graduated
            and len(self.window) >= self.config.window_size
            and (sum(self.window) / float(len(self.window))) >= self.config.pass_threshold
        ):
            self.window = []
            if self.lesson_idx + 1 < len(ladder):
                self.lesson_idx += 1
            else:
                if self.class_completed_days[cid] is None:
                    self.class_completed_days[cid] = self.time / self.config.day_length
                nxt = self._next_enabled_idx(self.sched_idx)
                delay_s = self.schedule[self.sched_idx]["delay_sec"]
                if nxt >= 0:
                    self.sched_idx = nxt
                    self.lesson_idx = 0
                    if delay_s > 0.0:
                        self.in_delay = True
                        self.delay_total = delay_s
                        self.delay_remaining = delay_s
                else:
                    self.graduated = True

        self._start_trial()

    def _compute_contact_and_sensors(
        self, dt: float, u: List[float], update_rod: bool
    ) -> float:
        cfg = self.config
        cid = self._current_class_id()
        lsn = self._current_lesson()
        prev_tx = self.tip_x[:]
        prev_ty = self.tip_y[:]
        prev_r = self.finger_r[:]
        prev_t = self.finger_t[:]
        prev_w = self.wrist_angle

        pain = 0.0
        if update_rod and dt > 0.0:
            # Move 6 finger DoFs (with series-elastic fingertip pad compliance on contact) + 1 bounded wrist DoF
            for i in range(3):
                ur = u[2 * i]
                ut = u[2 * i + 1]
                # Positive u_rad closes inward (cushioned smoothly by elastic pad force); negative opens at 100% speed
                comp = max(0.05, 1.0 - 1.15 * self.fn[i]) if (ur > 0.0 and self.fn[i] > 0.0) else 1.0
                self.finger_r[i] = _clamp(
                    self.finger_r[i] - ur * comp * cfg.v_rad * dt, cfg.r_min, cfg.r_max
                )
                self.finger_t[i] = _clamp(
                    self.finger_t[i] + ut * cfg.v_tan * dt, -cfg.t_max, cfg.t_max
                )

            uw = u[6]
            new_w = self.wrist_angle + uw * cfg.v_wrist * dt
            # Mechanical wrist hard stop at +/-55 deg: real physical stop slam pain only if pushing hard into limit
            if new_w >= cfg.w_max:
                new_w = cfg.w_max
                if uw > 0.35:
                    pain = max(pain, 0.25)
                    self.total_slam_ticks += 1
            elif new_w <= -cfg.w_max:
                new_w = -cfg.w_max
                if uw < -0.35:
                    pain = max(pain, 0.25)
                    self.total_slam_ticks += 1
            self.wrist_angle = new_w
            self._update_tip_positions()

        # Slip perturbation timer (D6 L2-L4 only)
        mu_eff = cfg.mu_friction
        if update_rod and cid == "d6" and lsn["slip_prob"] > 0.0 and self.rod_seated:
            if self.slip_timer > 0.0:
                self.slip_timer = max(0.0, self.slip_timer - dt)
                mu_eff = 0.22
                self.last_slip_active = True
            else:
                self.last_slip_active = False
                self.slip_cooldown -= dt
                if self.slip_cooldown <= 0.0:
                    self.slip_cooldown = 4.2 + 2.5 * self.rng.next_float()
                    if self.rng.next_float() < lsn["slip_prob"] and abs(self.rod_omega) > 0.15:
                        self.slip_timer = 0.42
                        self.rod_vx += self.rng.uniform(-16.0, 16.0)
                        self.rod_vy += self.rng.uniform(-16.0, 16.0)
                        self.rod_omega *= 0.25
                        self.pending_slip_recovery = True
                        self.last_slip_active = True

        # Contact forces between 3 fingertips and rod
        rod_fx = 0.0
        rod_fy = 0.0
        rod_tau = 0.0
        sum_fn = 0.0
        sum_nx = 0.0
        sum_ny = 0.0
        n_contact = 0
        max_fn = 0.0
        contact_r = cfg.rod_radius + cfg.tip_radius

        for i in range(3):
            dx = self.tip_x[i] - self.rod_x
            dy = self.tip_y[i] - self.rod_y
            dist = math.hypot(dx, dy)
            gap = dist - contact_r
            self.prox[i] = math.exp(-max(0.0, gap) / 28.0)

            if gap < 0.0:
                pen = -gap
                # Compliant hard core prevents interpenetration beyond 16 px
                if update_rod and pen > 15.5:
                    push_out = (pen - 15.5) * 0.65
                    self.finger_r[i] = _clamp(self.finger_r[i] + push_out, cfg.r_min, cfg.r_max)
                    a = BASE_ANGLES[i] + self.wrist_angle + self.finger_t[i]
                    self.tip_x[i] = self.finger_r[i] * math.cos(a)
                    self.tip_y[i] = self.finger_r[i] * math.sin(a)
                    dx = self.tip_x[i] - self.rod_x
                    dy = self.tip_y[i] - self.rod_y
                    dist = math.hypot(dx, dy)
                    pen = max(0.0, contact_r - dist)

                inv_d = 1.0 / max(dist, 1e-6)
                nx = dx * inv_d
                ny = dy * inv_d
                tx = -ny
                ty = nx

                fn_raw = _clamp(pen / 14.0, 0.0, 1.25)
                fn_i = min(1.0, fn_raw)
                self.fn[i] = fn_i
                if fn_raw > max_fn:
                    max_fn = fn_raw
                if fn_i >= 0.08:
                    n_contact += 1
                    sum_fn += fn_i
                    sum_nx += fn_i * nx
                    sum_ny += fn_i * ny

                # Fingertip world velocity vs rod surface velocity at contact point
                if update_rod and dt > 0.0:
                    vfx = (self.tip_x[i] - prev_tx[i]) / dt
                    vfy = (self.tip_y[i] - prev_ty[i]) / dt
                else:
                    vfx = 0.0
                    vfy = 0.0
                v_surf_x = self.rod_vx + self.rod_omega * cfg.rod_radius * tx
                v_surf_y = self.rod_vy + self.rod_omega * cfg.rod_radius * ty
                v_rel_t = (vfx - v_surf_x) * tx + (vfy - v_surf_y) * ty

                f_max = mu_eff * fn_i
                ft_signed = _clamp(v_rel_t * 0.022 * (0.25 + fn_i), -f_max, f_max)
                self.ft[i] = _clamp(abs(ft_signed) / 0.85, 0.0, 1.0)
                self.slip_flags[i] = abs(ft_signed) >= 0.90 * f_max and f_max > 0.08

                rod_fx += (-nx * fn_i + tx * ft_signed) * 210.0
                rod_fy += (-ny * fn_i + ty * ft_signed) * 210.0
                rod_tau += ft_signed * 9.2
            else:
                self.fn[i] = 0.0
                self.ft[i] = 0.0
                self.slip_flags[i] = False

        # LIMA physical over-crush pain (strictly structural overload F_n > 0.92)
        if update_rod and max_fn > 0.92:
            crush_p = _clamp((max_fn - 0.92) * 4.5, 0.0, 0.55)
            pain = max(pain, crush_p)
            self.total_crush_ticks += 1

        # Integrate rod translation & rotation
        dphi = 0.0
        if update_rod and dt > 0.0:
            # Determine spindle/socket centering stiffness
            if cid == "d6":
                spindle_k = 0.65 if self.rod_seated else 0.0
            else:
                spindle_k = float(lsn.get("spindle_k", 0.85))

            if cid == "d2" and lsn["drift_amp"] > 0.0:
                drift_ang = 0.55 * self.time + 1.7 * self.trial_count
                rod_fx += lsn["drift_amp"] * math.cos(drift_ang)
                rod_fy += lsn["drift_amp"] * math.sin(drift_ang)

            rod_fx += -spindle_k * 36.0 * self.rod_x - (7.0 + 4.0 * spindle_k) * self.rod_vx
            rod_fy += -spindle_k * 36.0 * self.rod_y - (7.0 + 4.0 * spindle_k) * self.rod_vy

            self.rod_vx = _clamp(self.rod_vx + rod_fx * dt, -140.0, 140.0)
            self.rod_vy = _clamp(self.rod_vy + rod_fy * dt, -140.0, 140.0)
            self.rod_x = _clamp(self.rod_x + self.rod_vx * dt, -85.0, 85.0)
            self.rod_y = _clamp(self.rod_y + self.rod_vy * dt, -85.0, 85.0)

            # Check seating in D6
            rod_dist = math.hypot(self.rod_x, self.rod_y)
            if cid == "d6" and not self.rod_seated and rod_dist <= cfg.seat_radius and n_contact >= 2:
                self.rod_seated = True
                self.total_seats += 1
                if not self.trial_seat_bonus_given:
                    self.trial_seat_bonus_given = True
                    self._pending_energy += 0.20

            # Threaded screw static friction + viscous damping (leaves screw stationary when released!)
            tau_static = 0.14 if self.rod_seated else 0.05
            if abs(self.rod_omega) < 0.04 and abs(rod_tau) <= tau_static:
                self.rod_omega = 0.0
            else:
                drag = 3.8 * self.rod_omega + (tau_static if self.rod_omega > 0.0 else (-tau_static if self.rod_omega < 0.0 else 0.0))
                self.rod_omega = _clamp(self.rod_omega + (rod_tau - drag) * dt, -4.5, 4.5)

            dphi = self.rod_omega * dt
            self.rod_phi += dphi
            if dphi > 0.0:
                self.cum_cw_rad += dphi
            if self.rod_phi > self.max_phi_trial:
                self.max_phi_trial = self.rod_phi
            if self.rod_phi < self.d4_min_phi:
                self.d4_min_phi = self.rod_phi

            if self.rod_seated and self.target_turn_rad > 1e-4:
                self.thread_depth = _clamp(self.rod_phi / self.target_turn_rad, 0.0, 1.0)
                if self.thread_depth > self.max_depth_ever:
                    self.max_depth_ever = self.thread_depth

            # Tactile CW thread-click impulse on s[12]
            self.rot_click_pulse = self.rot_click_pulse * math.exp(-dt / 0.24)
            if dphi > 0.0 and self.rod_seated:
                self.rot_click_pulse = _clamp(self.rot_click_pulse + dphi * 22.0, 0.0, 1.0)

        # Tripod opposition & centering stability cue (s[11])
        rod_dist = math.hypot(self.rod_x, self.rod_y)
        bal = 1.0 - min(1.0, math.hypot(sum_nx, sum_ny) / max(sum_fn, 1e-4))
        ctr = math.exp(-rod_dist / 36.0)
        crush_pen = 0.45 if max_fn > 0.92 else 1.0
        n_fac = 1.0 if n_contact >= 3 else (0.72 if n_contact == 2 else 0.18)
        self.opposition_cue = _clamp(
            bal * min(1.0, sum_fn / 0.50) * ctr * n_fac * crush_pen, 0.0, 1.0
        )

        # Build 14 physically grounded sensors (identical across D1-D6 -> zero CPP!)
        w_cw = _clamp(self.wrist_angle / cfg.w_max, 0.0, 1.0)
        w_ccw = _clamp(-self.wrist_angle / cfg.w_max, 0.0, 1.0)
        seat_prox = math.exp(-rod_dist / 32.0)
        depth_cue = _clamp(0.30 * seat_prox + 0.70 * self.thread_depth, 0.0, 1.0)
        self.last_sensors = [
            self.fn[0],
            self.fn[1],
            self.fn[2],
            self.ft[0],
            self.ft[1],
            self.ft[2],
            self.prox[0],
            self.prox[1],
            self.prox[2],
            w_cw,
            w_ccw,
            self.opposition_cue,
            self.rot_click_pulse,
            depth_cue,
        ]

        # Build 7 velocity + isometric-tension proprioceptors in [-1, 1] (well-conditioned 7x7 body Jacobian)
        if update_rod and dt > 0.0:
            inv_vr = 1.0 / (cfg.v_rad * dt)
            inv_vt = 1.0 / (cfg.v_tan * dt)
            inv_vw = 1.0 / (cfg.v_wrist * dt)
            prop: List[float] = []
            for i in range(3):
                dr = self.finger_r[i] - prev_r[i]
                vr = -dr * inv_vr
                iso = 0.45 * self.fn[i] if dr <= 0.0 else 0.0
                prop.append(_clamp(vr + iso, -1.0, 1.0))
                prop.append(_clamp((self.finger_t[i] - prev_t[i]) * inv_vt, -1.0, 1.0))
            prop.append(_clamp((self.wrist_angle - prev_w) * inv_vw, -1.0, 1.0))
            self.last_proprio = prop
        else:
            self.last_proprio = [0.0] * 7

        # Track real cyclical finger-gaiting state machine (telemetry only)
        if update_rod:
            self._update_gait_tracker(n_contact, max_fn)

        return pain

    def _update_gait_tracker(self, n_contact: int, max_fn: float) -> None:
        if self._gait_stage == 0:
            if n_contact >= 2:
                self._gait_stage = 1
                self._gait_turn_start_phi = self.rod_phi
        elif self._gait_stage == 1:
            if (self.rod_phi - self._gait_turn_start_phi) >= math.radians(12.0):
                if max_fn < 0.08:
                    self._gait_stage = 2
                    self._gait_release_wrist = self.wrist_angle
            elif max_fn < 0.05:
                self._gait_stage = 0
        elif self._gait_stage == 2:
            if (self._gait_release_wrist - self.wrist_angle) >= math.radians(12.0) and max_fn < 0.12:
                self._gait_stage = 3
            elif n_contact >= 2 and (self._gait_release_wrist - self.wrist_angle) < math.radians(8.0):
                # Re-gripped without unwinding -> back to stage 1
                self._gait_stage = 1
                self._gait_turn_start_phi = self.rod_phi
        elif self._gait_stage == 3:
            if n_contact >= 2:
                self.total_gait_cycles += 1
                self.trial_gait_cycles += 1
                self._gait_stage = 1
                self._gait_turn_start_phi = self.rod_phi

    def _evaluate_curriculum(self, dt: float) -> None:
        if self.in_delay:
            self.delay_remaining = max(0.0, self.delay_remaining - dt)
            if self.delay_remaining <= 0.0:
                self.in_delay = False
                self._start_trial()
            return

        cid = self._current_class_id()
        lsn = self._current_lesson()
        self.trial_time += dt

        n_gentle = sum(1 for v in self.fn if 0.10 <= v <= 0.90)
        max_fn = max(self.fn)
        rod_dist = math.hypot(self.rod_x, self.rod_y)

        # Drop check (only in free/offset classes D2 & D6)
        if cid in ("d2", "d6") and rod_dist > self.config.drop_radius:
            self.total_drops += 1
            self._record_trial_outcome(False)
            return

        if cid == "d1":
            need_f = int(lsn["min_fingers"])
            if n_gentle >= need_f and self.opposition_cue >= 0.32 and max_fn <= 0.90:
                if not self.trial_contact_bonus_given:
                    self.trial_contact_bonus_given = True
                    self._pending_energy += 0.10
                self.hold_accum += dt
                if self.hold_accum >= lsn["hold_sec"]:
                    self._pending_energy += 0.55
                    self._record_trial_outcome(True)
                    return
            else:
                self.hold_accum = max(0.0, self.hold_accum - 0.5 * dt)

        elif cid == "d2":
            if n_gentle >= 2 and rod_dist <= lsn["max_r"] and self.opposition_cue >= 0.30 and max_fn <= 0.90:
                if not self.trial_contact_bonus_given and self.hold_accum >= 0.35:
                    self.trial_contact_bonus_given = True
                    self._pending_energy += 0.12
                self.hold_accum += dt
                if self.hold_accum >= lsn["hold_sec"]:
                    self._pending_energy += 0.60
                    self._record_trial_outcome(True)
                    return
            else:
                self.hold_accum = max(0.0, self.hold_accum - 0.5 * dt)

        elif cid == "d3":
            if self.max_phi_trial >= self.next_click_rad and self.next_click_rad < self.target_turn_rad - 0.05:
                self._pending_energy += 0.10
                self.next_click_rad += math.radians(14.0)
            if self.rod_phi >= self.target_turn_rad:
                self._pending_energy += 0.62
                self._record_trial_outcome(True)
                return

        elif cid == "d4":
            unscrewed_too_much = (-self.d4_min_phi) > math.radians(lsn["max_back_deg"])
            if unscrewed_too_much:
                # Quiet LIMA omission reset — zero pain!
                self._record_trial_outcome(False)
                return
            mean_fn = (self.fn[0] + self.fn[1] + self.fn[2]) / 3.0
            rel_thresh = float(lsn.get("rel_fn", 0.14))
            if mean_fn <= rel_thresh and max_fn <= rel_thresh + 0.12:
                if not self.d4_released:
                    self.d4_released = True
                    if not self.trial_contact_bonus_given:
                        self.trial_contact_bonus_given = True
                        self._pending_energy += 0.14
            if (
                self.d4_released
                and mean_fn <= rel_thresh + 0.04
                and self.wrist_angle <= math.radians(lsn["unwind_deg"])
            ):
                self.d4_unwound = True
                if not self.d4_unwind_bonus_given:
                    self.d4_unwind_bonus_given = True
                    self._pending_energy += 0.24 if lsn["need_regrip"] else 0.62
                if not lsn["need_regrip"]:
                    self.total_d4_resets += 1
                    self._record_trial_outcome(True)
                    return
            if lsn["need_regrip"] and self.d4_unwound and n_gentle >= 2 and self.opposition_cue >= 0.28:
                self.total_d4_resets += 1
                self._pending_energy += 0.55
                self._record_trial_outcome(True)
                return

        elif cid == "d5":
            # Strictly monotonic thread-click progress credits (wiggling back-and-forth earns 0!)
            if self.max_phi_trial >= self.next_click_rad and self.next_click_rad < self.target_turn_rad - 0.05:
                self._pending_energy += 0.14
                self.next_click_rad += math.radians(32.0)
            if self.rod_phi >= self.target_turn_rad:
                self.total_screw_completions += 1
                self._pending_energy += 0.75
                self._record_trial_outcome(True)
                return

        else:  # d6
            if self.rod_seated:
                if self.pending_slip_recovery and self.slip_timer <= 0.0 and n_gentle >= 2 and self.rod_omega > 0.12:
                    self.pending_slip_recovery = False
                    self.total_slip_recoveries += 1
                    self._pending_energy += 0.14
                if self.max_phi_trial >= self.next_click_rad and self.next_click_rad < self.target_turn_rad - 0.05:
                    self._pending_energy += 0.14
                    self.next_click_rad += math.radians(32.0)
                if self.rod_phi >= self.target_turn_rad:
                    self.total_screw_completions += 1
                    self._pending_energy += 0.80
                    self._record_trial_outcome(True)
                    return

        if self.trial_time >= lsn["time_limit"]:
            self._record_trial_outcome(False)

    def step(self, agent: BlackBoxAgent, emit_telemetry: bool = True) -> Optional[Dict[str, Any]]:
        dt = self.config.dt
        circadian = (self.time / self.config.day_length) % 1.0
        obs = Observation(
            sensors=self.last_sensors[:],
            proprio=self.last_proprio[:],
            pain=self.last_pain,
            absorbed_energy=self._pending_energy,
            circadian_phase=circadian,
            dt=dt,
        )
        self.last_energy = self._pending_energy
        self._pending_energy = 0.0

        act = agent.step(obs)
        u = [_clamp(float(v), -1.0, 1.0) for v in act.actuators[:7]]
        while len(u) < 7:
            u.append(0.0)
        self.last_actuators = u

        self.time += dt
        self.tick += 1
        self.last_pain = self._compute_contact_and_sensors(dt, u, update_rod=True)
        self._evaluate_curriculum(dt)

        if emit_telemetry:
            return self.telemetry()
        return None

    def telemetry(self) -> Dict[str, Any]:
        cid = self._current_class_id()
        lsn = self._current_lesson()
        win_rate = (sum(self.window) / float(len(self.window))) if self.window else 0.0
        return {
            "time": self.time,
            "day": self.time / self.config.day_length,
            "circadian_phase": (self.time / self.config.day_length) % 1.0,
            "actuators": self.last_actuators[:],
            "sensors": self.last_sensors[:],
            "proprio": self.last_proprio[:],
            "pain": self.last_pain,
            "energy": self.last_energy,
            "rig": {
                "wrist_angle": self.wrist_angle,
                "wrist_deg": math.degrees(self.wrist_angle),
                "w_max": self.config.w_max,
                "finger_r": self.finger_r[:],
                "finger_t": self.finger_t[:],
                "tip_x": self.tip_x[:],
                "tip_y": self.tip_y[:],
                "fn": self.fn[:],
                "ft": self.ft[:],
                "prox": self.prox[:],
                "slip": self.slip_flags[:],
                "slip_active": self.last_slip_active,
            },
            "rod": {
                "x": self.rod_x,
                "y": self.rod_y,
                "phi": self.rod_phi,
                "phi_deg": math.degrees(self.rod_phi),
                "target_deg": math.degrees(self.target_turn_rad),
                "omega": self.rod_omega,
                "seated": self.rod_seated,
                "depth": self.thread_depth,
                "opposition": self.opposition_cue,
                "radius": self.config.rod_radius,
            },
            "curriculum": {
                "current_class": cid,
                "class_name": CLASS_META[cid]["name"],
                "class_short": CLASS_META[cid]["short"],
                "lesson_idx": self.lesson_idx,
                "lesson_count": len(LADDERS[cid]),
                "stage": lsn["stage"],
                "graduated": self.graduated,
                "in_delay": self.in_delay,
                "delay_remaining": self.delay_remaining,
                "delay_total": self.delay_total,
                "trial_time": self.trial_time,
                "trial_time_limit": lsn["time_limit"],
                "window_passes": sum(self.window),
                "window_len": len(self.window),
                "window_rate": win_rate,
                "pass_threshold": self.config.pass_threshold,
                "total_passes": self.total_passes,
                "total_fails": self.total_fails,
                "hold_accum": self.hold_accum,
                "d4_released": self.d4_released,
                "d4_unwound": self.d4_unwound,
                "class_completed_days": dict(self.class_completed_days),
                "schedule": [dict(e) for e in self.schedule],
            },
            "metrics": {
                "gait_cycles": self.total_gait_cycles,
                "trial_gait_cycles": self.trial_gait_cycles,
                "screw_completions": self.total_screw_completions,
                "d4_resets": self.total_d4_resets,
                "seats": self.total_seats,
                "slip_recoveries": self.total_slip_recoveries,
                "drops": self.total_drops,
                "crush_ticks": self.total_crush_ticks,
                "slam_ticks": self.total_slam_ticks,
                "cum_cw_deg": math.degrees(self.cum_cw_rad),
                "max_depth_ever": self.max_depth_ever,
            },
        }
