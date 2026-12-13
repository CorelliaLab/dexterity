"""Demo 05 — Primitive Precision & Motor Fluency Lab (Python Canonical Implementation).

Strictly adheres to the zero-cheat `BlackBoxAgent` boundary (`PortConfig(M=2, K=4, P=2)`):
- Interacts with the organism ONLY via `agent.step(Observation) -> Action`.
- ZERO access to organism internals, weights, neuromodulators, or sleep flags.

Embodiment (`M=2, K=4, P=2`):
- Actuators (`M=2`): `[wheel_L, wheel_R]` in `[-1, 1]`.
- Sensors (`K=4`):
    s[0] : Left-nose stereo beacon scent toward active physical lure
    s[1] : Right-nose stereo beacon scent toward active physical lure
    s[2] : Left-side whisker proximity (smoothly senses left channel rail or arena wall)
    s[3] : Right-side whisker proximity (smoothly senses right channel rail or arena wall)
- Proprioceptors (`P=2`): `[v_fwd / max_speed, omega / max_turn]`.

Three Progressive Motor Fluency Classes (L0..L4; L4 = 100% Open-Arena Transfer):
- `c1` (Tightrope Straight-Line Corridor): 210 px direct corridor across random headings.
- `c2` (Radius-R Circular Orbit): Smooth R=115 px circular track (8 checkpoints/lap).
- `c3` (Figure-8 Curvature Reversal): Two tangent R=85 px lobes reversing CCW <-> CW (12 checkpoints/loop).

Four Toggleable World-Side Feedback Regimes (Zero Organism Changes):
- `montessori`   : Zero-pain smooth physical guide rails fading L0->L3 -> open at L4.
- `open`         : Open arena R+ baseline (0 rails, 0 pain).
- `pain_p_plus`  : Electrified rails delivering pain=0.35 on off-track stray during L0->L3.
- `limited_hold` : Open arena, 0 pain, Galbicka P65 quiet omission reset on slow/stray trials (L0->L3).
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


def _wrap_angle(a: float) -> float:
    return (a + math.pi) % (2.0 * math.pi) - math.pi


FEEDBACK_MODES: Tuple[str, ...] = ("montessori", "open", "pain_p_plus", "limited_hold")

CLASS_META: Dict[str, Dict[str, Any]] = {
    "c1": {
        "id": "c1",
        "short": "C1 · Tightrope",
        "name": "Class 1: Tightrope Straight-Line Corridor",
        "summary": "210 px straight-line fluency across randomized headings (L0-L3 coached -> L4 open transfer)",
        "color": "#38bdf8",
    },
    "c2": {
        "id": "c2",
        "short": "C2 · Circle Orbit",
        "name": "Class 2: Radius-R Circular Orbit (R=115 px)",
        "summary": "Sustained smooth circular tracking (8 checkpoints/lap, fading Montessori groove -> open transfer)",
        "color": "#10b981",
    },
    "c3": {
        "id": "c3",
        "short": "C3 · Figure-8",
        "name": "Class 3: Figure-8 Curvature Reversal (2× R=85 px)",
        "summary": "Smooth CCW <-> CW inflection switch across two tangent lobes (12 checkpoints/loop)",
        "color": "#a855f7",
    },
}

DEFAULT_SCHEDULE: Tuple[Dict[str, Any], ...] = (
    {"id": "c1", "enabled": True, "delay_sec": 0.0},
    {"id": "c2", "enabled": True, "delay_sec": 0.0},
    {"id": "c3", "enabled": True, "delay_sec": 0.0},
)

# 5-step fading ladders: rail_w = half-width of channel (None / 0.0 = Open-Arena Transfer)
C1_LADDER: Tuple[Dict[str, Any], ...] = (
    {"rail_w": 44.0, "min_eff": 0.52, "max_stray": 0.30, "time_limit": 16.0, "stage": "Tight Rails (±44px)"},
    {"rail_w": 56.0, "min_eff": 0.56, "max_stray": 0.28, "time_limit": 15.0, "stage": "Wide Rails (±56px)"},
    {"rail_w": 74.0, "min_eff": 0.60, "max_stray": 0.26, "time_limit": 14.0, "stage": "Fading (±74px)"},
    {"rail_w": 96.0, "min_eff": 0.62, "max_stray": 0.25, "time_limit": 14.0, "stage": "Outer Guard (±96px)"},
    {"rail_w": 0.0,  "min_eff": 0.64, "max_stray": 0.25, "time_limit": 14.0, "stage": "Open Transfer"},
)

C2_LADDER: Tuple[Dict[str, Any], ...] = (
    {"rail_w": 28.0, "max_err": 42.0, "time_limit": 24.0, "stage": "Groove (±28px)"},
    {"rail_w": 42.0, "max_err": 40.0, "time_limit": 24.0, "stage": "Wide Groove (±42px)"},
    {"rail_w": 60.0, "max_err": 38.0, "time_limit": 22.0, "stage": "Fading (±60px)"},
    {"rail_w": 82.0, "max_err": 36.0, "time_limit": 22.0, "stage": "Soft Rim (±82px)"},
    {"rail_w": 0.0,  "max_err": 35.0, "time_limit": 22.0, "stage": "Open Transfer"},
)

C3_LADDER: Tuple[Dict[str, Any], ...] = (
    {"rail_w": 28.0, "max_err": 42.0, "time_limit": 34.0, "stage": "Figure-8 Groove (±28px)"},
    {"rail_w": 42.0, "max_err": 40.0, "time_limit": 34.0, "stage": "Wide Groove (±42px)"},
    {"rail_w": 60.0, "max_err": 38.0, "time_limit": 32.0, "stage": "Fading (±60px)"},
    {"rail_w": 82.0, "max_err": 36.0, "time_limit": 32.0, "stage": "Soft Rim (±82px)"},
    {"rail_w": 0.0,  "max_err": 35.0, "time_limit": 32.0, "stage": "Open Transfer"},
)


@dataclass(frozen=True)
class PrecisionLabConfig:
    width: float = 600.0
    height: float = 420.0
    body_radius: float = 14.0
    nose_offset: float = 20.0
    nose_angle: float = 0.48
    max_speed: float = 125.0
    max_turn: float = 3.2
    scent_lambda: float = 195.0
    eat_radius: float = 28.0
    checkpoint_radius: float = 32.0
    c1_dist: float = 210.0
    c1_stray_band: float = 46.0
    c2_radius: float = 115.0
    c2_checkpoints: int = 8
    c3_radius: float = 85.0
    c3_checkpoints: int = 12
    c1_energy: float = 0.36
    cp_energy: float = 0.18
    pain_rail_level: float = 0.35
    day_period_sec: float = 150.0
    dt: float = 1.0 / 60.0
    seed: int = 101
    feedback_mode: str = "montessori"
    pass_threshold: float = 0.75
    window_size: int = 8
    min_trials_promote: int = 6
    schedule: Tuple[Dict[str, Any], ...] = field(default_factory=lambda: DEFAULT_SCHEDULE)


def _ladder_for(cid: str) -> Tuple[Dict[str, Any], ...]:
    if cid == "c1":
        return C1_LADDER
    if cid == "c2":
        return C2_LADDER
    return C3_LADDER


class PrecisionLabWorld:
    """Zero-cheat Primitive Precision & Motor Fluency Test-Bench World (Demo 05)."""

    PORT_SPEC = PortConfig(num_actuators=2, num_sensors=4, num_proprio=2)

    def __init__(self, config: Optional[PrecisionLabConfig] = None) -> None:
        self.config = config or PrecisionLabConfig()
        self.reset(self.config.seed)

    def reset(
        self,
        seed: Optional[int] = None,
        schedule: Optional[List[Dict[str, Any]]] = None,
        feedback_mode: Optional[str] = None,
    ) -> None:
        c = self.config
        self._seed = int(seed if seed is not None else c.seed)
        self._rng = Mulberry32(self._seed)
        self.feedback_mode = (
            feedback_mode
            if feedback_mode in FEEDBACK_MODES
            else (c.feedback_mode if c.feedback_mode in FEEDBACK_MODES else "montessori")
        )

        raw_sched = schedule if schedule is not None else list(c.schedule)
        self.schedule: List[Dict[str, Any]] = [
            {
                "id": str(item["id"]),
                "enabled": bool(item.get("enabled", True)),
                "delay_sec": float(item.get("delay_sec", 0.0)),
            }
            for item in raw_sched
            if str(item.get("id", "")) in CLASS_META
        ]
        if not any(s["enabled"] for s in self.schedule):
            self.schedule = [dict(item) for item in DEFAULT_SCHEDULE]

        self.tick: int = 0
        self.time: float = 0.0
        self._initial_phase: float = 0.15
        self.day_num: int = 0
        self.circadian_phase: float = self._initial_phase

        self.x: float = c.width * 0.5
        self.y: float = c.height * 0.5
        self.theta: float = 0.0
        self.v_fwd: float = 0.0
        self.omega: float = 0.0

        self.last_actuators: List[float] = [0.0, 0.0]
        self.last_sensors: List[float] = [0.0, 0.0, 0.0, 0.0]
        self.last_proprio: List[float] = [0.0, 0.0]
        self.last_pain: float = 0.0
        self.last_absorbed: float = 0.0
        self.last_strain: float = 0.0
        self.last_event: str = ""

        # Curriculum progression
        self.seq_idx: int = 0
        while self.seq_idx < len(self.schedule) and not self.schedule[self.seq_idx]["enabled"]:
            self.seq_idx += 1
        self.current_class: str = self.schedule[self.seq_idx]["id"]
        self.lesson_idx: int = 0
        self.graduated: bool = False
        self.in_delay: bool = False
        self.delay_remaining: float = 0.0
        self.class_window: List[int] = []
        self.completed_classes: List[str] = []
        self.promotion_events: List[Dict[str, Any]] = []

        # Active geometry state
        self.start_x: float = 195.0
        self.start_y: float = 210.0
        self.target_x: float = 405.0
        self.target_y: float = 210.0
        self.rail_half_w: float = 44.0
        self.c2_dir: float = 1.0  # +1 CCW, -1 CW
        self.cp_idx: int = 0
        self.cp_total: int = 1
        self.cp_done: int = 0
        self.trial_time: float = 0.0
        self.trial_active_time: float = 0.0
        self.trial_time_limit: float = 16.0
        self.trial_dist: float = 0.0
        self.trial_err_sum: float = 0.0
        self.trial_ticks: int = 0
        self.trial_stray_ticks: int = 0
        self._still_streak: float = 0.0
        self._was_bumping: bool = False
        self._recent_lats: List[float] = []

        # Cumulative metrics
        self.c1_captures: int = 0
        self.c2_laps: int = 0
        self.c3_loops: int = 0
        self.checkpoints_hit: int = 0
        self.total_passes: int = 0
        self.total_fails: int = 0
        self.wall_bumps: int = 0
        self.rail_pain_ticks: int = 0
        self.omission_resets: int = 0
        self.total_distance: float = 0.0

        # Rolling fluency telemetry (world-side kinematics only!)
        self.recent_effs: List[float] = []
        self.recent_strays: List[float] = []
        self.recent_track_errs: List[float] = []
        self.recent_straightness: List[float] = []
        self._win_sx: float = self.x
        self._win_sy: float = self.y
        self._win_arc: float = 0.0
        self._win_ticks: int = 0
        self._spin_ema: float = 0.0
        self._rough_ema: float = 0.0
        self.trail: List[List[float]] = []

        self._enter_class_setup()

    # ------------------------------------------------------------------
    # Geometry Helpers (Tightrope C1, Circle C2, Figure-8 C3)
    # ------------------------------------------------------------------
    def _c2_point(self, idx: int) -> Tuple[float, float]:
        c = self.config
        ang = self.c2_dir * (2.0 * math.pi * (idx % c.c2_checkpoints) / float(c.c2_checkpoints))
        return (
            c.width * 0.5 + c.c2_radius * math.cos(ang),
            c.height * 0.5 + c.c2_radius * math.sin(ang),
        )

    def _c3_point(self, idx: int) -> Tuple[float, float]:
        """Parametric figure-8: 6 steps around left lobe (CCW) then 6 around right lobe (CW)."""
        c = self.config
        n = c.c3_checkpoints  # 12
        half = n // 2
        k = idx % n
        r = c.c3_radius
        cy = c.height * 0.5
        if k < half:
            # Left lobe centered at (width/2 - r, cy), starting at center (angle 0) going CCW
            ang = 2.0 * math.pi * (k / float(half))
            cx = c.width * 0.5 - r
            return (cx + r * math.cos(ang), cy + r * math.sin(ang))
        # Right lobe centered at (width/2 + r, cy), starting at center (angle pi) going CW
        ang = math.pi - 2.0 * math.pi * ((k - half) / float(half))
        cx = c.width * 0.5 + r
        return (cx + r * math.cos(ang), cy + r * math.sin(ang))

    def _track_signed_error_and_proj(self, px: float, py: float) -> Tuple[float, float, float, float, float]:
        """Return (signed_err, abs_err, proj_x, proj_y, tangent_angle) for active geometry."""
        c = self.config
        if self.current_class == "c1":
            dx = self.target_x - self.start_x
            dy = self.target_y - self.start_y
            length = max(1e-6, math.hypot(dx, dy))
            ux, uy = dx / length, dy / length
            along = (px - self.start_x) * ux + (py - self.start_y) * uy
            # Signed perp: positive to the LEFT of start->target vector
            perp = (px - self.start_x) * (-uy) + (py - self.start_y) * ux
            proj_x = self.start_x + along * ux
            proj_y = self.start_y + along * uy
            return (perp, abs(perp), proj_x, proj_y, math.atan2(uy, ux))

        if self.current_class == "c2":
            cx, cy = c.width * 0.5, c.height * 0.5
            dx, dy = px - cx, py - cy
            rad = max(1e-6, math.hypot(dx, dy))
            ang = math.atan2(dy, dx)
            # Signed error: positive outside circle (right of CCW motion)
            err = (rad - c.c2_radius) * (-self.c2_dir)
            proj_x = cx + c.c2_radius * (dx / rad)
            proj_y = cy + c.c2_radius * (dy / rad)
            tang = ang + self.c2_dir * (math.pi * 0.5)
            return (err, abs(rad - c.c2_radius), proj_x, proj_y, tang)

        # c3: Figure-8 — pick active lobe based on checkpoint half
        half = c.c3_checkpoints // 2
        in_left = (self.cp_idx % c.c3_checkpoints) < half
        r = c.c3_radius
        cy = c.height * 0.5
        cx = (c.width * 0.5 - r) if in_left else (c.width * 0.5 + r)
        lobe_dir = 1.0 if in_left else -1.0
        dx, dy = px - cx, py - cy
        rad = max(1e-6, math.hypot(dx, dy))
        ang = math.atan2(dy, dx)
        err = (rad - r) * (-lobe_dir)
        proj_x = cx + r * (dx / rad)
        proj_y = cy + r * (dy / rad)
        tang = ang + lobe_dir * (math.pi * 0.5)
        return (err, abs(rad - r), proj_x, proj_y, tang)

    def _enter_class_setup(self) -> None:
        self.lesson_idx = 0
        self.class_window = []
        self._recent_lats = []
        self._spawn_trial()

    def _spawn_trial(self) -> None:
        c = self.config
        ladder = _ladder_for(self.current_class)
        step = ladder[min(self.lesson_idx, len(ladder) - 1)]
        self.rail_half_w = float(step["rail_w"])
        self.trial_time_limit = float(step["time_limit"])
        self.trial_time = 0.0
        self.trial_active_time = 0.0
        self.trial_dist = 0.0
        self.trial_err_sum = 0.0
        self.trial_ticks = 0
        self.trial_stray_ticks = 0
        self._still_streak = 0.0

        if self.current_class == "c1":
            ang = self._rng.uniform(-math.pi, math.pi)
            mid_x = c.width * 0.5 + self._rng.uniform(-42.0, 42.0)
            mid_y = c.height * 0.5 + self._rng.uniform(-34.0, 34.0)
            half_d = 0.5 * c.c1_dist
            self.start_x = _clamp(mid_x - half_d * math.cos(ang), 58.0, c.width - 58.0)
            self.start_y = _clamp(mid_y - half_d * math.sin(ang), 58.0, c.height - 58.0)
            self.target_x = _clamp(mid_x + half_d * math.cos(ang), 58.0, c.width - 58.0)
            self.target_y = _clamp(mid_y + half_d * math.sin(ang), 58.0, c.height - 58.0)
            self.x, self.y = self.start_x, self.start_y
            self.theta = _wrap_angle(
                math.atan2(self.target_y - self.start_y, self.target_x - self.start_x)
                + self._rng.uniform(-0.32, 0.32)
            )
            self.cp_idx = 0
            self.cp_total = 1
            self.cp_done = 0
        elif self.current_class == "c2":
            self.c2_dir = 1.0 if ((self.c2_laps + self.total_fails) % 2 == 0) else -1.0
            sx, sy = self._c2_point(0)
            self.start_x, self.start_y = sx, sy
            self.x, self.y = sx, sy
            self.theta = _wrap_angle(self.c2_dir * (math.pi * 0.5) + self._rng.uniform(-0.22, 0.22))
            self.cp_idx = 1
            self.cp_total = c.c2_checkpoints
            self.cp_done = 0
            self.target_x, self.target_y = self._c2_point(self.cp_idx)
        else:
            sx, sy = self._c3_point(0)
            self.start_x, self.start_y = sx, sy
            self.x, self.y = sx, sy
            self.theta = _wrap_angle(math.pi * 0.5 + self._rng.uniform(-0.20, 0.20))
            self.cp_idx = 1
            self.cp_total = c.c3_checkpoints
            self.cp_done = 0
            self.target_x, self.target_y = self._c3_point(self.cp_idx)

        self.v_fwd = 0.0
        self.omega = 0.0
        self._win_sx, self._win_sy = self.x, self.y
        self._win_arc = 0.0
        self._win_ticks = 0
        self.trail = [[self.x, self.y, 0.0]]

    def _record_outcome(self, passed: bool) -> None:
        c = self.config
        if passed:
            self.total_passes += 1
        else:
            self.total_fails += 1

        if self.graduated:
            return

        self.class_window.append(1 if passed else 0)
        if len(self.class_window) > c.window_size:
            self.class_window.pop(0)

        if len(self.class_window) >= c.min_trials_promote:
            rate = sum(self.class_window) / float(len(self.class_window))
            if rate >= c.pass_threshold:
                ladder = _ladder_for(self.current_class)
                if self.lesson_idx < len(ladder) - 1:
                    self.lesson_idx += 1
                    self.class_window = []
                    self.promotion_events.append(
                        {
                            "day": self.day_num,
                            "time": self.time,
                            "class": self.current_class,
                            "lesson": self.lesson_idx,
                            "event": "lesson_up",
                        }
                    )
                else:
                    self.completed_classes.append(self.current_class)
                    self.promotion_events.append(
                        {
                            "day": self.day_num,
                            "time": self.time,
                            "class": self.current_class,
                            "lesson": self.lesson_idx,
                            "event": "class_graduated",
                        }
                    )
                    delay = float(self.schedule[self.seq_idx].get("delay_sec", 0.0))
                    nxt = self.seq_idx + 1
                    while nxt < len(self.schedule) and not self.schedule[nxt]["enabled"]:
                        nxt += 1
                    if nxt < len(self.schedule):
                        self.seq_idx = nxt
                        self.current_class = self.schedule[self.seq_idx]["id"]
                        if delay > 0.0:
                            self.in_delay = True
                            self.delay_remaining = delay
                        else:
                            self._enter_class_setup()
                    else:
                        self.graduated = True
                        self.lesson_idx = len(ladder) - 1

    # ------------------------------------------------------------------
    # Sensors (K=4: stereo beacon + stereo whisker proximity)
    # ------------------------------------------------------------------
    def _compute_sensors(self) -> List[float]:
        c = self.config
        nlx = self.x + math.cos(self.theta + c.nose_angle) * c.nose_offset
        nly = self.y + math.sin(self.theta + c.nose_angle) * c.nose_offset
        nrx = self.x + math.cos(self.theta - c.nose_angle) * c.nose_offset
        nry = self.y + math.sin(self.theta - c.nose_angle) * c.nose_offset
        s0 = math.exp(-math.hypot(nlx - self.target_x, nly - self.target_y) / c.scent_lambda)
        s1 = math.exp(-math.hypot(nrx - self.target_x, nry - self.target_y) / c.scent_lambda)

        # Stereo side whiskers: sense outer arena walls identically across all 4 feedback modes
        # (no rail-whisker injection, preventing rail-hugging CPP and L4 fade distribution shift)
        w_reach = 36.0
        wlx = self.x + math.cos(self.theta + 1.15) * (c.body_radius + 14.0)
        wly = self.y + math.sin(self.theta + 1.15) * (c.body_radius + 14.0)
        wrx = self.x + math.cos(self.theta - 1.15) * (c.body_radius + 14.0)
        wry = self.y + math.sin(self.theta - 1.15) * (c.body_radius + 14.0)

        def wall_prox(px: float, py: float) -> float:
            d_wall = min(px, c.width - px, py, c.height - py)
            return _clamp(1.0 - d_wall / w_reach, 0.0, 1.0)

        s2 = wall_prox(wlx, wly)
        s3 = wall_prox(wrx, wry)

        return [s0, s1, s2, s3]

    # ------------------------------------------------------------------
    # Main Simulation Step
    # ------------------------------------------------------------------
    def step(
        self,
        agent: BlackBoxAgent,
        include_telemetry: bool = True,
        dt: Optional[float] = None,
    ) -> Optional[Dict[str, Any]]:
        c = self.config
        h = float(dt if dt is not None and dt > 0.0 else c.dt)
        self.tick += 1
        self.time += h
        total_days = self._initial_phase + self.time / c.day_period_sec
        self.day_num = int(math.floor(total_days))
        self.circadian_phase = total_days % 1.0

        sensors = self._compute_sensors()
        proprio = [self.v_fwd / c.max_speed, self.omega / c.max_turn]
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
        self.last_sensors = sensors[:]
        self.last_proprio = proprio[:]

        action = agent.step(obs)
        u0 = _clamp(float(action.actuators[0]), -1.0, 1.0)
        u1 = _clamp(float(action.actuators[1]), -1.0, 1.0)
        u_rough = 0.5 * (abs(u0 - self.last_actuators[0]) + abs(u1 - self.last_actuators[1])) / h
        self._rough_ema += (u_rough - self._rough_ema) * min(1.0, h / 1.5)
        self.last_actuators = [u0, u1]

        # Kinematics
        v_cmd = 0.5 * (u0 + u1) * c.max_speed
        omega_cmd = 0.5 * (u1 - u0) * c.max_turn
        alpha_v = 1.0 - math.exp(-h / 0.07)
        self.v_fwd += (v_cmd - self.v_fwd) * alpha_v
        self.omega += (omega_cmd - self.omega) * alpha_v
        self.theta = _wrap_angle(self.theta + self.omega * h)

        prev_x, prev_y = self.x, self.y
        nx = self.x + math.cos(self.theta) * self.v_fwd * h
        ny = self.y + math.sin(self.theta) * self.v_fwd * h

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

        pain = 0.0
        if bumped:
            pain = max(0.30, min(1.0, 0.30 + 0.55 * abs(self.v_fwd) / c.max_speed))
            self.v_fwd *= -0.15
            if not self._was_bumping:
                self.wall_bumps += 1
        self._was_bumping = bumped

        self.x, self.y = nx, ny
        moved = math.hypot(self.x - prev_x, self.y - prev_y)
        self.total_distance += moved
        if moved < 0.08:
            self._still_streak += h
        else:
            self._still_streak = 0.0

        is_spin = 1.0 if (abs(self.omega) > 1.8 and abs(self.v_fwd) < 0.45 * c.max_speed) else 0.0
        self._spin_ema += (is_spin - self._spin_ema) * min(1.0, h / 2.0)

        absorbed = 0.0
        self.last_event = ""

        if self.in_delay:
            self.delay_remaining = max(0.0, self.delay_remaining - h)
            if self.delay_remaining <= 0.0:
                self.in_delay = False
                self._enter_class_setup()
            return self._finish_step(h, pain, absorbed, u0, u1, include_telemetry)

        self.trial_time += h
        if self._still_streak <= 0.5:
            self.trial_active_time += h
        self.trial_dist += moved

        signed_err, abs_err, proj_x, proj_y, _ = self._track_signed_error_and_proj(self.x, self.y)
        self.trial_err_sum += abs_err
        self.trial_ticks += 1
        stray_band = c.c1_stray_band if self.current_class == "c1" else 42.0
        if abs_err > stray_band:
            self.trial_stray_ticks += 1

        # World-side Feedback Regimes (ACTIVE only when rail_half_w > 0.0; L4 is Open Transfer for ALL!)
        did_reset = False
        if self.rail_half_w > 0.0:
            if self.feedback_mode == "montessori" and abs_err > self.rail_half_w:
                # Zero-pain smooth physical guide rail: slide gently onto rail edge (pain = 0.0!)
                dx = self.x - proj_x
                dy = self.y - proj_y
                d_norm = max(1e-6, math.hypot(dx, dy))
                self.x = _clamp(proj_x + (dx / d_norm) * self.rail_half_w, r, c.width - r)
                self.y = _clamp(proj_y + (dy / d_norm) * self.rail_half_w, r, c.height - r)
            elif self.feedback_mode == "pain_p_plus" and abs_err > self.rail_half_w:
                # Electrified tightrope rails (P+ positive punishment)
                pain = max(pain, c.pain_rail_level)
                self.rail_pain_ticks += 1
            elif self.feedback_mode == "limited_hold":
                # Galbicka P65 quiet omission reset (ZERO pain!)
                lim = self.trial_time_limit
                if len(self._recent_lats) >= 6:
                    sl = sorted(self._recent_lats)
                    p65 = sl[int(len(sl) * 0.65)]
                    lim = _clamp(max(4.5, p65 * 1.18), 4.5, self.trial_time_limit)
                if self.trial_active_time > lim or abs_err > 92.0:
                    self.omission_resets += 1
                    self.last_event = "omission_reset"
                    self._record_outcome(False)
                    self._spawn_trial()
                    did_reset = True

        # Rolling 3s straightness window
        if not did_reset:
            self._win_arc += moved
            self._win_ticks += 1
            if self._win_ticks >= 180:
                if self._win_arc >= 15.0:
                    st = min(1.0, math.hypot(self.x - self._win_sx, self.y - self._win_sy) / self._win_arc)
                    self.recent_straightness.append(st)
                    if len(self.recent_straightness) > 30:
                        self.recent_straightness.pop(0)
                self._win_sx, self._win_sy = self.x, self.y
                self._win_arc = 0.0
                self._win_ticks = 0

        # Check target / checkpoint arrival
        if not did_reset:
            dist_t = math.hypot(self.x - self.target_x, self.y - self.target_y)
            hit_r = c.eat_radius if self.current_class == "c1" else c.checkpoint_radius
            if dist_t <= hit_r:
                self.checkpoints_hit += 1
                if self.current_class == "c1":
                    absorbed = c.c1_energy
                    self.c1_captures += 1
                    needed = max(1.0, math.hypot(self.target_x - self.start_x, self.target_y - self.start_y) - c.eat_radius)
                    eff = min(1.0, needed / max(self.trial_dist, needed))
                    stray_frac = self.trial_stray_ticks / float(max(1, self.trial_ticks))
                    mean_err = self.trial_err_sum / float(max(1, self.trial_ticks))
                    self.recent_effs.append(eff)
                    self.recent_strays.append(stray_frac)
                    self.recent_track_errs.append(mean_err)
                    if len(self.recent_effs) > 25:
                        self.recent_effs.pop(0)
                    if len(self.recent_strays) > 25:
                        self.recent_strays.pop(0)
                    if len(self.recent_track_errs) > 25:
                        self.recent_track_errs.pop(0)
                    self._recent_lats.append(self.trial_active_time)
                    if len(self._recent_lats) > 20:
                        self._recent_lats.pop(0)

                    step_cfg = C1_LADDER[min(self.lesson_idx, len(C1_LADDER) - 1)]
                    passed = (
                        self.trial_active_time <= self.trial_time_limit
                        and eff >= step_cfg["min_eff"]
                        and stray_frac <= step_cfg["max_stray"]
                    )
                    self.last_event = "c1_pass" if passed else "c1_messy"
                    cls_before = self.current_class
                    self._record_outcome(passed)
                    if not self.in_delay and self.current_class == cls_before:
                        self._spawn_trial()
                else:
                    absorbed = c.cp_energy
                    self.cp_done += 1
                    self.last_event = "checkpoint"
                    if self.cp_done >= self.cp_total:
                        mean_err = self.trial_err_sum / float(max(1, self.trial_ticks))
                        stray_frac = self.trial_stray_ticks / float(max(1, self.trial_ticks))
                        self.recent_track_errs.append(mean_err)
                        self.recent_strays.append(stray_frac)
                        if len(self.recent_track_errs) > 25:
                            self.recent_track_errs.pop(0)
                        if len(self.recent_strays) > 25:
                            self.recent_strays.pop(0)
                        self._recent_lats.append(self.trial_active_time)
                        if len(self._recent_lats) > 20:
                            self._recent_lats.pop(0)

                        ladder = _ladder_for(self.current_class)
                        step_cfg = ladder[min(self.lesson_idx, len(ladder) - 1)]
                        passed = (
                            self.trial_active_time <= self.trial_time_limit
                            and mean_err <= step_cfg["max_err"]
                        )
                        if self.current_class == "c2":
                            self.c2_laps += 1
                            self.last_event = "c2_lap"
                        else:
                            self.c3_loops += 1
                            self.last_event = "c3_loop"
                        cls_before = self.current_class
                        self._record_outcome(passed)
                        if not self.in_delay and self.current_class == cls_before:
                            self._spawn_trial()
                    else:
                        self.cp_idx = (self.cp_idx + 1) % self.cp_total
                        if self.current_class == "c2":
                            self.target_x, self.target_y = self._c2_point(self.cp_idx)
                        else:
                            self.target_x, self.target_y = self._c3_point(self.cp_idx)
            elif self.trial_active_time > self.trial_time_limit:
                self.last_event = "timeout"
                cls_before = self.current_class
                self._record_outcome(False)
                if not self.in_delay and self.current_class == cls_before:
                    self._spawn_trial()

        if self.tick % 3 == 0:
            self.trail.append([self.x, self.y, abs_err])
            if len(self.trail) > 360:
                self.trail.pop(0)

        return self._finish_step(h, pain, absorbed, u0, u1, include_telemetry)

    def _finish_step(
        self,
        h: float,
        pain: float,
        absorbed: float,
        u0: float,
        u1: float,
        include_telemetry: bool,
    ) -> Optional[Dict[str, Any]]:
        self.last_pain = pain
        self.last_absorbed = absorbed
        self.last_strain = 0.25 * (u0 * u0 + u1 * u1) / 2.0
        if not include_telemetry:
            return None
        return self.telemetry()

    def telemetry(self) -> Dict[str, Any]:
        c = self.config
        ladder = _ladder_for(self.current_class)
        step = ladder[min(self.lesson_idx, len(ladder) - 1)]
        win_len = len(self.class_window)
        win_rate = (sum(self.class_window) / float(win_len)) if win_len > 0 else 0.0
        mean_eff = sum(self.recent_effs) / float(len(self.recent_effs)) if self.recent_effs else 0.0
        mean_stray = sum(self.recent_strays) / float(len(self.recent_strays)) if self.recent_strays else 0.0
        mean_err = sum(self.recent_track_errs) / float(len(self.recent_track_errs)) if self.recent_track_errs else 0.0
        mean_str = sum(self.recent_straightness) / float(len(self.recent_straightness)) if self.recent_straightness else 0.0
        return {
            "tick": self.tick,
            "time": self.time,
            "day": self.day_num,
            "circadian_phase": self.circadian_phase,
            "feedback_mode": self.feedback_mode,
            "pose": {"x": self.x, "y": self.y, "theta": self.theta},
            "velocity": {"v_fwd": self.v_fwd, "omega": self.omega},
            "actuators": self.last_actuators[:],
            "sensors": self.last_sensors[:],
            "proprio": self.last_proprio[:],
            "pain": self.last_pain,
            "absorbed_energy": self.last_absorbed,
            "last_event": self.last_event,
            "geometry": {
                "start_x": self.start_x,
                "start_y": self.start_y,
                "target_x": self.target_x,
                "target_y": self.target_y,
                "rail_half_w": self.rail_half_w,
                "c2_radius": c.c2_radius,
                "c2_dir": self.c2_dir,
                "c3_radius": c.c3_radius,
                "cp_done": self.cp_done,
                "cp_total": self.cp_total,
            },
            "metrics": {
                "c1_captures": self.c1_captures,
                "c2_laps": self.c2_laps,
                "c3_loops": self.c3_loops,
                "checkpoints_hit": self.checkpoints_hit,
                "total_passes": self.total_passes,
                "total_fails": self.total_fails,
                "wall_bumps": self.wall_bumps,
                "rail_pain_ticks": self.rail_pain_ticks,
                "omission_resets": self.omission_resets,
                "mean_eff": mean_eff,
                "mean_stray": mean_stray,
                "mean_track_err": mean_err,
                "mean_straightness": mean_str,
                "spin_ema": self._spin_ema,
                "rough_ema": self._rough_ema,
            },
            "curriculum": {
                "current_class": self.current_class,
                "class_meta": CLASS_META[self.current_class],
                "lesson_idx": self.lesson_idx,
                "num_lessons": len(ladder),
                "stage": step["stage"],
                "window_rate": win_rate,
                "window_len": win_len,
                "pass_threshold": c.pass_threshold,
                "graduated": self.graduated,
                "in_delay": self.in_delay,
                "delay_remaining": self.delay_remaining,
                "completed_classes": self.completed_classes[:],
                "trial_time": self.trial_active_time,
                "trial_time_limit": self.trial_time_limit,
                "schedule": [dict(s) for s in self.schedule],
            },
            "trail": [pt[:] for pt in self.trail],
        }
