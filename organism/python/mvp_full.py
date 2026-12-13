"""Canonical self-contained MVP-Full continual-learning organism (Blocks 0A, 0B, 1, 2, 3, 4, 5, THAL).

Strict invariants (from architecture/full_organism_architecture.xml):
- INV-01 Zero-Oracle Boundary: zero knowledge of world coordinates, food locations,
  wall geometry, kinematics, or semantic sensor/actuator meanings.
- INV-02 Embodiment-Agnostic Co-Attachment: supports arbitrary M >= 1 actuators,
  K >= 1 exteroceptors, and P >= 1 body-frame proprioceptors.
- INV-03 Latent Setpoints Over Raw Commands: B4 outputs continuous winner-take-most
  target proprioceptive setpoints g; B1_ACT realizes them online via learned RLS W_mot.
- INV-04 Decoupled Multi-Timescale Learning: B1 (ms RLS), B4 (0.1-2 s 3-factor + AC5),
  B5 (s-min silent tags + reverse SWR bursts), B0A (slow gland masses & rheostasis).
- INV-05 Anti-Reward-Hack Ground Verification: positive caloric viability credit is
  gated strictly on physically absorbed_energy (Neuropod ground truth).
- INV-06 Optional Removable Cortex: Blocks 0-5 + THAL run 100% standalone (B6 = None).
- INV-07 Lifelong Plasticity Renewal: Process S adenosine drives B0B_SLEEP NREM/REM
  cycles with motor atonia, SWR consolidation, SHY downscaling, and C1q/C3 slot pruning.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from .interface import Action, Observation, PortConfig
from .prng import Mulberry32


def _clamp(x: float, lo: float, hi: float) -> float:
    if not math.isfinite(x):
        return 0.0
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x


def _solve_linear(mat: List[List[float]], rhs: List[float]) -> List[float]:
    """Small dense linear solver (Gaussian elimination with partial pivoting)."""
    n = len(rhs)
    a = [row[:] for row in mat]
    b = rhs[:]

    for col in range(n):
        pivot_row = col
        pivot_val = abs(a[col][col])
        for r in range(col + 1, n):
            v = abs(a[r][col])
            if v > pivot_val:
                pivot_val = v
                pivot_row = r
        if pivot_val < 1e-10:
            continue
        if pivot_row != col:
            a[col], a[pivot_row] = a[pivot_row], a[col]
            b[col], b[pivot_row] = b[pivot_row], b[col]
        diag = a[col][col]
        for r in range(col + 1, n):
            factor = a[r][col] / diag
            for c in range(col, n):
                a[r][c] -= factor * a[col][c]
            b[r] -= factor * b[col]

    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        diag = a[r][r]
        if abs(diag) < 1e-10:
            x[r] = 0.0
            continue
        s = b[r]
        for c in range(r + 1, n):
            s -= a[r][c] * x[c]
        x[r] = s / diag
    return x


class MVPFullOrganism:
    """Canonical Python implementation of General MVP-Full (Blocks 0-5 + THAL)."""

    def __init__(self, config: PortConfig, version: str = "1.0") -> None:
        self.config = config
        self.version: str = version
        self._is_v12: bool = version == "1.2"
        self._is_v11: bool = version in ("1.1", "1.2")
        self._rng = Mulberry32(config.seed)

        self._m = config.num_actuators
        self._k = config.num_sensors
        self._p = config.num_proprio

        self._tick: int = 0
        self._time: float = 0.0

        # ------------------------------------------------------------------
        # BLOCK 0A: Endocrine, Two-Tier Energy Vault, Gland Mass & Rheostasis
        # ------------------------------------------------------------------
        self._e_fast: float = 0.72
        self._e_slow: float = 0.78
        self._h_star: float = 0.78
        self._m_stress: float = 1.0
        self._m_scarcity: float = 1.0
        self._ultradian_phase: float = 0.0
        self._power_ceiling: float = 1.0
        self._total_absorbed: float = 0.0
        self._neuropod_events: int = 0

        # ------------------------------------------------------------------
        # BLOCK 0B-1: Immune Integrity Monitor & Autonomic Effort Risk
        # ------------------------------------------------------------------
        self._damage_ema: float = 0.0
        self._strain_ema: float = 0.0
        self._strain_base: float = 0.08
        self._sickness: float = 0.0
        self._sickness_safe_mode: bool = False

        # ------------------------------------------------------------------
        # BLOCK 0B-2: Circadian-Sleep Flip-Flop, Process S, SHY & Pruning
        # ------------------------------------------------------------------
        self._process_s: float = 0.05
        self._process_c: float = 0.0
        self._internal_circadian: float = 0.20
        self._sleep_state: str = "WAKE"  # WAKE | NREM | REM
        self._sleep_timer: float = 0.0
        self._wake_arousal_timer: float = 0.0
        self._sleep_cycles: int = 0
        self._shy_events: int = 0
        self._pruned_slots_total: int = 0

        # ------------------------------------------------------------------
        # BLOCK 1a & 1b: Fast Sensorimotor Calibration & Integral Adaptation
        # ------------------------------------------------------------------
        self._s_fast: List[float] = [0.0] * self._k
        self._s_prev: List[float] = [0.0] * self._k
        self._s_base: List[float] = [0.0] * self._k
        self._ds: List[float] = [0.0] * self._k
        self._s_initialized: bool = False

        # Pairwise channel contrast indices (up to 12 pairs for arbitrary K)
        self._pairs: List[Tuple[int, int]] = []
        for i in range(self._k):
            for j in range(i + 1, self._k):
                if len(self._pairs) < 12:
                    self._pairs.append((i, j))

        # Endogenous CPG oscillators (slow incommensurate sweeping rhythms)
        self._cpg_phase: List[float] = [
            self._rng.uniform(0.0, 2.0 * math.pi) for _ in range(self._m)
        ]
        self._cpg_freq: List[float] = [
            0.52 + 0.31 * idx for idx in range(self._m)
        ]
        self._u_prev: List[float] = [0.0] * self._m
        self._u_ema: List[float] = [0.0] * self._m

        # B1_ACT online RLS forward model: proprio ≈ W_mot^T * u_prev (M x P)
        self._w_mot: List[List[float]] = [
            [0.0] * self._p for _ in range(self._m)
        ]
        self._p_mot: List[List[float]] = [
            [8.0 if i == j else 0.0 for j in range(self._m)]
            for i in range(self._m)
        ]
        self._e_m: float = 0.0
        self._mot_conf: float = 0.0

        # B1_SENS online RLS sensory forward model: delta_s ≈ W_sens^T * u_prev (M x K)
        self._w_sens: List[List[float]] = [
            [0.0] * self._k for _ in range(self._m)
        ]
        self._p_sens: List[List[float]] = [
            [8.0 if i == j else 0.0 for j in range(self._m)]
            for i in range(self._m)
        ]
        self._e_s: float = 0.0

        # ------------------------------------------------------------------
        # BLOCK 2: Homeostatic Drive, CBF Emergency Recoil & Signed TD Error
        # ------------------------------------------------------------------
        self._drive_prev: float = 0.0
        self._drive_now: float = 0.0
        self._pain_ema: float = 0.0
        self._recoil_timer: float = 0.0
        self._recoil_u: List[float] = [0.0] * self._m
        self._delta_td: float = 0.0
        self._v_prev: float = 0.0
        self._v_now: float = 0.0
        self._v_sel_prev: float = 0.0
        self._r_sel_accum: float = 0.0
        self._pain_sel_accum: float = 0.0
        self._credit_sel_accum: float = 0.0
        self._consume_refract: float = 0.0

        # ------------------------------------------------------------------
        # BLOCK 3: 4-Rail Neuromodulatory Bus (Plastic S / Inv-U / U / W)
        # ------------------------------------------------------------------
        self._da: float = 0.0
        self._ne: float = 0.35
        self._ach: float = 0.55
        self._serotonin: float = 0.60
        self._surprise_ema: float = 0.0
        self._dv_ema: float = 0.0
        self._dv_bar: float = 0.0
        self._stagnation_time: float = 0.0
        self._curve_s_gain: float = 1.0
        self._curve_invu_center: float = 0.30
        self._curve_u_floor: float = 0.12
        self._curve_w_dip: float = 0.25

        # ------------------------------------------------------------------
        # THALAMUS + BLOCK 4: Direct e04 + Sparse e07 Expansion, Unlabeled Skills
        # ------------------------------------------------------------------
        self._d_z: int = (
            2 * self._k + len(self._pairs) + self._p + 1 + (3 if self._is_v11 else 0)
        )
        self._d_sparse: int = 48
        self._top_k: int = 10
        self._d_phi: int = self._d_z + self._d_sparse
        if self._is_v11 and self._p > 2:
            self._n_slots = min(32, 2 * self._p + 4 * (self._p * (self._p - 1) // 2))
        else:
            self._n_slots = max(12, 4 * self._p)

        scale = 1.0 / math.sqrt(float(self._d_z + 1))
        self._r_proj: List[List[float]] = [
            [self._rng.gaussian() * scale for _ in range(self._d_z + 1)]
            for _ in range(self._d_sparse)
        ]
        self._phi_now: List[float] = [0.0] * self._d_phi
        self._phi_prev: List[float] = [0.0] * self._d_phi
        self._phi_sel_prev: List[float] = [0.0] * self._d_phi

        # Pure sensory-level potential critic V(psi_val) (v1.1 adds general pairwise conjunctions s_i*s_j)
        self._val_pairs: List[Tuple[int, int]] = []
        if self._is_v11:
            for i in range(self._k):
                for j in range(i + 1, self._k):
                    if len(self._val_pairs) < 24:
                        self._val_pairs.append((i, j))
        self._d_val: int = self._k + len(self._val_pairs)
        self._psi_val_now: List[float] = [0.0] * self._d_val
        self._psi_val_sel_prev: List[float] = [0.0] * self._d_val
        self._w_val: List[float] = [0.0] * self._d_val
        self._e_val: List[float] = [0.0] * self._d_val

        # Unlabeled active motor-chord prototypes spanning [-0.95, 0.95]^P
        self._slot_targets: List[List[float]] = self._init_slot_prototypes()
        self._slot_init_targets: List[List[float]] = [g[:] for g in self._slot_targets]
        self._wtm_target: List[float] = self._slot_targets[0][:]

        # D1 Go / D2 No-Go weights + dual-channel AC5 eligibility traces + slot utility
        self._w_d1: List[List[float]] = [
            [0.0] * self._d_phi for _ in range(self._n_slots)
        ]
        self._w_d2: List[List[float]] = [
            [0.0] * self._d_phi for _ in range(self._n_slots)
        ]
        self._e_trace: List[List[float]] = [
            [0.0] * self._d_phi for _ in range(self._n_slots)
        ]
        self._slot_utility: List[float] = [0.15] * self._n_slots
        self._slot_uses: List[int] = [0] * self._n_slots
        self._slot_recent_use: List[float] = [1.0] * self._n_slots
        self._slot_fatigue: List[float] = [0.0] * self._n_slots

        self._active_slot: int = 0
        self._selection_accum: float = 0.0
        self._selection_dt: float = 0.12  # ~8.3 Hz (within 5-15 Hz B4 spec)
        self._dwell_timer: float = 0.0
        self._dwell_duration: float = 0.55
        self._policy_conf: float = 0.0
        self._plasticity_burn_step: float = 0.0
        self._wake_plasticity_accum: float = 0.0
        self._slot_switches: int = 0
        self._last_noise_std: float = 0.0
        self._last_q_margin: float = 0.0
        self._last_noise_flipped: bool = False

        # ------------------------------------------------------------------
        # BLOCK 5: Silent-Tag Episodic Buffer & Awake Reverse SWR Replay
        # ------------------------------------------------------------------
        self._b5_capacity: int = 120
        # Entries: (phi_copy, psi_val_copy, slot_idx, tag_strength, hard_boundary)
        self._b5_buffer: List[Tuple[List[float], List[float], int, float, bool]] = []
        self._b5_archive: List[List[Tuple[List[float], List[float], int, float]]] = []
        self._swr_bursts: int = 0
        self._last_swr_time: float = -999.0

    def _build_psi_val(self) -> List[float]:
        """Sensory-level potential basis (v1.0 linear; v1.1 adds general pairwise conjunctions)."""
        base = [math.tanh(2.4 * self._s_fast[k]) for k in range(self._k)]
        if not self._is_v11:
            return base
        out = base[:]
        for i, j in self._val_pairs:
            out.append(base[i] * base[j])
        return out

    def _init_slot_prototypes(self) -> List[List[float]]:
        """Embodiment-agnostic balanced motor chord bank in R^P:
        2*P cardinal axes (+0.85/-0.85) plus balanced diagonal/antipodal chords.
        """
        targets: List[List[float]] = []
        for d in range(self._p):
            pos = [0.0] * self._p
            neg = [0.0] * self._p
            pos[d] = 0.85
            neg[d] = -0.85
            targets.append(pos)
            targets.append(neg)

        if self._is_v11 and self._p > 2:
            s2 = 0.85 / math.sqrt(2.0)
            for i in range(self._p):
                for j in range(i + 1, self._p):
                    for si in (1.0, -1.0):
                        for sj in (1.0, -1.0):
                            if len(targets) >= self._n_slots:
                                break
                            vec = [0.0] * self._p
                            vec[i] = si * s2
                            vec[j] = sj * s2
                            targets.append(vec)
            return targets[: self._n_slots]

        if self._p == 2:
            extra_angles = [
                math.pi / 6.0,
                math.pi / 3.0,
                2.0 * math.pi / 3.0,
                5.0 * math.pi / 6.0,
                -math.pi / 6.0,
                -math.pi / 3.0,
                -2.0 * math.pi / 3.0,
                -5.0 * math.pi / 6.0,
            ]
            for ang in extra_angles:
                if len(targets) >= self._n_slots:
                    break
                v0 = _clamp(
                    0.85 * math.cos(ang) + self._rng.uniform(-0.03, 0.03), -0.95, 0.95
                )
                v1 = _clamp(
                    0.85 * math.sin(ang) + self._rng.uniform(-0.03, 0.03), -0.95, 0.95
                )
                targets.append([v0, v1])

        primes = [2, 3, 5, 7, 11, 13, 17, 19]
        idx = 1
        while len(targets) < self._n_slots:
            vec: List[float] = []
            for d in range(self._p):
                base = primes[d % len(primes)]
                f = 1.0
                r = 0.0
                n = idx
                while n > 0:
                    f /= float(base)
                    r += f * float(n % base)
                    n //= base
                vec.append(2.0 * r - 1.0)
            norm = math.sqrt(max(sum(v * v for v in vec), 1e-6))
            vec = [_clamp((0.85 * v) / norm, -0.95, 0.95) for v in vec]
            targets.append(vec)
            if len(targets) < self._n_slots:
                targets.append([-v for v in vec])
            idx += 1
        return targets[: self._n_slots]

    # ----------------------------------------------------------------------
    # Public API
    # ----------------------------------------------------------------------
    def step(self, obs: Observation) -> Action:
        dt = float(obs.dt) if obs.dt > 0.0 else self.config.dt
        self._tick += 1
        self._time += dt
        self._plasticity_burn_step = 0.0

        sensors = [float(v) for v in obs.sensors]
        proprio = [float(v) for v in obs.proprio]
        absorbed = max(0.0, float(obs.absorbed_energy))
        pain = max(0.0, float(obs.pain))
        damage = max(0.0, float(obs.damage))
        strain = max(0.0, float(obs.strain))

        # 1. Block 0B-1: Immune Fault & Autonomic Effort Strain Interoception
        self._step_b0b_immune(dt, damage, strain)

        # 2. Block 0A: Endocrine Reserves, Neuropod Ground Truth & Metabolic Burn
        neuropod_credit = self._step_b0a_endocrine(dt, absorbed)

        # 3. Block 0B-2: Sleep Flip-Flop (Process S x Process C + Cytokine Fatigue)
        self._step_b0b_sleep(dt, obs.circadian_phase)

        # Offline NREM/REM sleep enforces motor atonia ([0, ..., 0]), with passive sensory sentry
        if self._sleep_state != "WAKE":
            if not self._s_initialized:
                self._s_fast = sensors[:]
                self._s_base = sensors[:]
                self._s_initialized = True
            else:
                a_fast = 1.0 - math.exp(-dt / 0.07)
                for k in range(self._k):
                    self._s_fast[k] += (sensors[k] - self._s_fast[k]) * a_fast
            self._psi_val_now = self._build_psi_val()
            self._v_now = self._predict_value(self._psi_val_now)
            if (self._v_now > 0.10 and self._e_fast < 0.72) or pain > 0.10:
                self._sleep_state = "WAKE"
                self._sleep_timer = 0.0
                self._wake_arousal_timer = 15.0
                self._v_sel_prev = self._v_now
            else:
                self._u_prev = [0.0] * self._m
                self._u_ema = [v * 0.9 for v in self._u_ema]
                self._s_prev = sensors[:]
                return Action(actuators=[0.0] * self._m)

        # 4. Block 1: Fast Co-Attached Sensing, Integral Adaptation & RLS Forward Models
        self._step_b1_sensorimotor_update(dt, sensors, proprio, pain)

        # 5. Thalamus + Block 4 Feature Expansion & Sensory-Level Potential Critic
        self._pain_ema += (pain - self._pain_ema) * min(1.0, dt / 0.25)
        z_t = self._build_thalamic_state(proprio)
        self._phi_prev = self._phi_now
        self._phi_now = self._build_b4_features(z_t)
        self._psi_val_now = self._build_psi_val()
        self._v_prev = self._v_now
        self._v_now = self._predict_value(self._psi_val_now)

        # 6. Block 2: Homeostatic Drive, Emergency CBF Recoil & Caloric Accumulation
        hard_boundary = self._step_b2_homeostasis(dt, neuropod_credit, pain)

        # 7. Block 3: 4-Rail Neuromodulatory Broadcast (Plastic S / Inv-U / U / W)
        self._step_b3_neuromodulators(dt, pain)

        # 8. Block 4 (5-15 Hz) & Block 5 (Silent Tagging + Awake Reverse SWR Replay)
        self._step_b4_b5_learning_and_selection(
            dt, proprio, neuropod_credit, pain, hard_boundary
        )

        # 9. Block 1a Actuation Synthesis: Realize B4 WTM Latent Setpoint via W_mot
        u_out = self._synthesize_actuation(dt)

        self._wake_plasticity_accum += self._plasticity_burn_step
        self._u_prev = u_out[:]
        ema_a = min(1.0, dt / 0.18)
        for i in range(self._m):
            self._u_ema[i] += (u_out[i] - self._u_ema[i]) * ema_a

        return Action(actuators=u_out)

    def inspect(self) -> Dict[str, Any]:
        """Read-only deep diagnostic snapshot for external UI / scientific logging.

        NEVER passed to test-bench world physics (hidden by BlackBoxAgent).
        """
        active_ltm = sum(1 for u in self._slot_utility if u > 0.30)
        mean_w1 = 0.0
        mean_w2 = 0.0
        max_drift = 0.0
        for j in range(self._n_slots):
            w1_sq = sum(v * v for v in self._w_d1[j])
            w2_sq = sum(v * v for v in self._w_d2[j])
            mean_w1 += math.sqrt(w1_sq)
            mean_w2 += math.sqrt(w2_sq)
            dr_sq = 0.0
            for p in range(self._p):
                df = self._slot_targets[j][p] - self._slot_init_targets[j][p]
                dr_sq += df * df
            dr = math.sqrt(dr_sq)
            if dr > max_drift:
                max_drift = dr
        mean_w1 /= float(self._n_slots)
        mean_w2 /= float(self._n_slots)
        return {
            "version": self.version,
            "tick": self._tick,
            "time": self._time,
            "b0a": {
                "e_fast": self._e_fast,
                "e_slow": self._e_slow,
                "h_star": self._h_star,
                "m_stress": self._m_stress,
                "m_scarcity": self._m_scarcity,
                "power_ceiling": self._power_ceiling,
                "total_absorbed": self._total_absorbed,
                "neuropod_events": self._neuropod_events,
            },
            "b0b": {
                "sleep_state": self._sleep_state,
                "process_s": self._process_s,
                "process_c": self._process_c,
                "sleep_cycles": self._sleep_cycles,
                "shy_events": self._shy_events,
                "pruned_slots_total": self._pruned_slots_total,
                "sickness": self._sickness,
                "sickness_safe_mode": self._sickness_safe_mode,
                "strain_ema": self._strain_ema,
            },
            "b1": {
                "e_m": self._e_m,
                "e_s": self._e_s,
                "mot_conf": self._mot_conf,
                "w_mot": [row[:] for row in self._w_mot],
                "s_fast": self._s_fast[:],
                "ds": self._ds[:],
            },
            "b2": {
                "drive": self._drive_now,
                "delta_td": self._delta_td,
                "v_now": self._v_now,
                "recoil_active": self._recoil_timer > 0.0,
            },
            "b3": {
                "da": self._da,
                "ne": self._ne,
                "ach": self._ach,
                "serotonin": self._serotonin,
                "curve_s_gain": self._curve_s_gain,
                "curve_w_dip": self._curve_w_dip,
            },
            "b4": {
                "active_slot": self._active_slot,
                "active_target": self._wtm_target[:],
                "active_ltm_slots": active_ltm,
                "policy_conf": self._policy_conf,
                "slot_targets": [g[:] for g in self._slot_targets],
                "slot_utility": self._slot_utility[:],
                "slot_uses": self._slot_uses[:],
                "mean_w1_norm": mean_w1,
                "mean_w2_norm": mean_w2,
                "max_slot_drift": max_drift,
                "slot_switches": self._slot_switches,
                "last_noise_std": self._last_noise_std,
                "last_q_margin": self._last_q_margin,
                "last_noise_flipped": self._last_noise_flipped,
            },
            "b5": {
                "buffer_len": len(self._b5_buffer),
                "archive_len": len(self._b5_archive),
                "swr_bursts": self._swr_bursts,
            },
        }

    # ----------------------------------------------------------------------
    # Internal Block Implementations
    # ----------------------------------------------------------------------
    def _step_b0b_immune(self, dt: float, damage: float, strain: float) -> None:
        self._damage_ema += (damage - self._damage_ema) * min(1.0, dt / 0.8)
        self._strain_ema += (strain - self._strain_ema) * min(1.0, dt / 0.5)
        self._strain_base += (self._strain_ema - self._strain_base) * min(
            1.0, dt / 25.0
        )
        strain_excess = max(0.0, self._strain_ema - self._strain_base - 0.18)
        target_sick = _clamp(2.2 * self._damage_ema + 1.5 * strain_excess, 0.0, 1.0)
        self._sickness += (target_sick - self._sickness) * min(1.0, dt / 1.5)
        if self._sickness > 0.45:
            self._sickness_safe_mode = True
        elif self._sickness < 0.20:
            self._sickness_safe_mode = False

    def _step_b0a_endocrine(self, dt: float, absorbed: float) -> float:
        mean_u2 = sum(u * u for u in self._u_prev) / float(self._m)
        # Thyroid T3 fasting metabolic downregulation slows waking burn when E_f is low
        thyroid_scale = 0.50 + 0.50 * self._e_fast
        if self._sleep_state == "WAKE":
            burn = (0.0018 + 0.0028 * mean_u2) * thyroid_scale * dt
        else:
            burn = 0.0004 * dt

        self._e_fast = _clamp(self._e_fast - burn, 0.0, 1.0)

        neuropod_credit = 0.0
        if absorbed > 0.0:
            self._total_absorbed += absorbed
            self._neuropod_events += 1
            neuropod_credit = absorbed
            self._consume_refract = 0.42
            room_fast = 1.0 - self._e_fast
            to_fast = min(room_fast, absorbed)
            self._e_fast += to_fast
            overflow = absorbed - to_fast
            if overflow > 0.0:
                self._e_slow = _clamp(self._e_slow + 0.25 * overflow, 0.0, 1.0)

        # 6x slow adipose vault capacity (E_s buffers multi-day droughts into blood glucose E_f)
        if self._e_fast < 0.52 and self._e_slow > 0.02:
            transfer = min(0.014 * dt, self._e_slow * 0.90 * dt, 0.52 - self._e_fast)
            self._e_slow = _clamp(self._e_slow - transfer / 6.0, 0.0, 1.0)
            self._e_fast += transfer
        elif self._e_fast > 0.78 and self._e_slow < 0.98:
            store = min(
                0.012 * dt, self._e_fast - 0.78, (0.98 - self._e_slow) * 4.0
            )
            self._e_fast -= store
            self._e_slow = _clamp(self._e_slow + store / 4.0, 0.0, 1.0)

        scarcity_load = max(0.0, self._h_star - self._e_fast) + 0.6 * max(
            0.0, self._h_star - self._e_slow
        )
        stress_load = self._pain_ema + self._sickness + 0.4 * scarcity_load
        self._m_scarcity = _clamp(
            self._m_scarcity * (1.0 + 0.004 * (scarcity_load - 0.20) * dt),
            0.65,
            2.20,
        )
        self._m_stress = _clamp(
            self._m_stress * (1.0 + 0.005 * (stress_load - 0.18) * dt),
            0.65,
            2.20,
        )

        target_h = _clamp(0.74 + 0.09 * (self._m_scarcity - 1.0), 0.70, 0.90)
        self._h_star += (target_h - self._h_star) * min(1.0, dt / 60.0)
        self._ultradian_phase = (self._ultradian_phase + dt * 0.05) % 1.0

        mean_s = sum(abs(v) for v in self._s_fast) / float(self._k)
        barren_quiet = (
            self._neuropod_events > 0 and self._v_now < 0.05 and mean_s < 0.025
        )

        combined_energy = self._e_fast + 0.45 * self._e_slow
        base_ceil = 0.46 + 0.54 * _clamp(combined_energy / 0.85, 0.0, 1.0)
        if barren_quiet:
            base_ceil = min(base_ceil, 0.36 + 0.28 * self._e_fast)
        elif self._v_now > 0.07:
            base_ceil = max(base_ceil, 0.88)
        if self._sickness_safe_mode:
            base_ceil *= 0.62
        self._power_ceiling = _clamp(base_ceil, 0.32, 1.0)

        return neuropod_credit

    def _step_b0b_sleep(self, dt: float, ext_circadian: Optional[float]) -> None:
        if ext_circadian is not None:
            phase = float(ext_circadian) % 1.0
            self._internal_circadian = phase
        else:
            self._internal_circadian = (self._internal_circadian + dt / 150.0) % 1.0
            phase = self._internal_circadian

        self._process_c = 0.5 * (1.0 - math.sin(2.0 * math.pi * phase))

        if self._wake_arousal_timer > 0.0:
            self._wake_arousal_timer = max(0.0, self._wake_arousal_timer - dt)

        if self._sleep_state == "WAKE":
            wake_accrual = (
                0.0052 + 0.012 * self._sickness
            ) * dt + 0.020 * self._plasticity_burn_step
            self._process_s = _clamp(self._process_s + wake_accrual, 0.0, 1.0)

            sleep_pressure = self._process_s + 0.24 * self._process_c
            active_hungry_cue = self._v_now > 0.10 and self._e_fast < 0.72
            if (
                sleep_pressure >= 0.95
                and self._e_fast > 0.06
                and self._pain_ema < 0.15
                and not active_hungry_cue
                and self._wake_arousal_timer <= 0.0
            ):
                self._sleep_state = "NREM"
                self._sleep_timer = 0.0
                self._sleep_cycles += 1
                self._run_nrem_maintenance()
        elif self._sleep_state == "NREM":
            self._sleep_timer += dt
            self._process_s = _clamp(self._process_s - 0.15 * dt, 0.04, 1.0)
            if self._sleep_timer >= 5.0 or self._e_fast < 0.04:
                self._sleep_state = "REM"
                self._sleep_timer = 0.0
                self._run_rem_recombination()
        else:  # REM
            self._sleep_timer += dt
            self._process_s = _clamp(self._process_s - 0.05 * dt, 0.04, 1.0)
            if self._sleep_timer >= 2.0 or self._e_fast < 0.04:
                self._sleep_state = "WAKE"
                self._sleep_timer = 0.0

    def _run_nrem_maintenance(self) -> None:
        """Offline NREM maintenance (e34, e35): SWR archive replay, activity-dependent SHY, C1q pruning."""
        for ep in self._b5_archive:
            for phi, psi_v, slot_idx, weight in ep:
                v_est = self._predict_value(psi_v)
                v_err = _clamp(weight - v_est, -0.5, 1.2)
                if v_err > 0.0:
                    for k in range(self._d_val):
                        self._w_val[k] += 0.04 * v_err * psi_v[k]
                lr = 0.035 * max(0.0, v_err)
                if lr > 0.0:
                    for d in range(self._d_phi):
                        if phi[d] != 0.0:
                            self._w_d1[slot_idx][d] += lr * phi[d]
                self._slot_utility[slot_idx] = min(
                    1.5, self._slot_utility[slot_idx] + 0.04 * weight
                )

        # Activity-dependent SHY multiplicative synaptic renormalization (e34)
        shy_frac = _clamp(self._wake_plasticity_accum / 12.0, 0.0, 1.0)
        self._wake_plasticity_accum = 0.0
        if self._is_v12:
            shy_d1 = 1.0 - 0.025 * shy_frac
            shy_d2 = 1.0 - 0.085 * shy_frac
            util_decay = 1.0 - 0.10 * shy_frac
            for k in range(self._d_val):
                self._w_val[k] *= shy_d1
            for j in range(self._n_slots):
                for d in range(self._d_phi):
                    self._w_d1[j][d] *= shy_d1
                    self._w_d2[j][d] *= shy_d2
                self._slot_utility[j] *= util_decay
                self._slot_recent_use[j] *= 0.84
        else:
            shy_alpha = 1.0 - 0.035 * shy_frac
            util_decay = 1.0 - 0.08 * shy_frac

            for k in range(self._d_val):
                self._w_val[k] *= shy_alpha
            for j in range(self._n_slots):
                for d in range(self._d_phi):
                    self._w_d1[j][d] *= shy_alpha
                    self._w_d2[j][d] *= shy_alpha
                self._slot_utility[j] *= util_decay
        self._shy_events += 1

        # Microglial C1q/C3 pruning: recycle weakest unused low-utility slot
        weakest = -1
        if self._is_v12:
            anchor_end = min(self._n_slots, 2 * self._p)
            weak_val = 0.22
            for j in range(anchor_end, self._n_slots):
                if self._slot_utility[j] < weak_val and self._slot_recent_use[j] < 0.12:
                    weak_val = self._slot_utility[j]
                    weakest = j
            if weakest >= 0:
                self._w_d1[weakest] = [0.0] * self._d_phi
                self._w_d2[weakest] = [0.0] * self._d_phi
                self._e_trace[weakest] = [0.0] * self._d_phi
                best_vec = [0.0] * self._p
                best_min_d = -1.0
                for _ in range(12):
                    cand = [self._rng.uniform(-0.92, 0.92) for _ in range(self._p)]
                    norm = math.sqrt(sum(v * v for v in cand))
                    if norm < 0.65:
                        sc = 0.72 / max(norm, 1e-4)
                        cand = [_clamp(v * sc, -0.95, 0.95) for v in cand]
                    min_d = 1e9
                    for k in range(self._n_slots):
                        if k == weakest:
                            continue
                        d2 = 0.0
                        gk = self._slot_targets[k]
                        for p in range(self._p):
                            df = cand[p] - gk[p]
                            d2 += df * df
                        dk = math.sqrt(d2)
                        if dk < min_d:
                            min_d = dk
                    if min_d > best_min_d:
                        best_min_d = min_d
                        best_vec = cand
                self._slot_targets[weakest] = best_vec
                self._slot_init_targets[weakest] = best_vec[:]
                self._slot_utility[weakest] = 0.25
                self._slot_recent_use[weakest] = 0.60
                self._slot_uses[weakest] = 0
                self._pruned_slots_total += 1
        else:
            weak_val = 0.13
            for j in range(self._n_slots):
                if self._slot_utility[j] < weak_val and self._slot_uses[j] < 20:
                    weak_val = self._slot_utility[j]
                    weakest = j
            if weakest >= 0:
                self._w_d1[weakest] = [0.0] * self._d_phi
                self._w_d2[weakest] = [0.0] * self._d_phi
                self._e_trace[weakest] = [0.0] * self._d_phi
                vec = [self._rng.uniform(-0.92, 0.92) for _ in range(self._p)]
                norm = math.sqrt(sum(v * v for v in vec))
                if norm < 0.65:
                    sc = 0.72 / max(norm, 1e-4)
                    vec = [_clamp(v * sc, -0.95, 0.95) for v in vec]
                self._slot_targets[weakest] = vec
                self._slot_utility[weakest] = 0.16
                self._slot_uses[weakest] = 0
                self._pruned_slots_total += 1

    def _run_rem_recombination(self) -> None:
        """Zero-NE high-ACh REM dream recombination (e35)."""
        self._ne = 0.0
        self._ach = 0.85
        order = sorted(
            range(self._n_slots),
            key=lambda j: self._slot_utility[j],
            reverse=True,
        )
        if len(order) >= 3 and self._slot_utility[order[0]] > 0.28:
            a, b = order[0], order[1]
            if self._is_v12:
                anchor_end = min(self._n_slots, 2 * self._p)
                weak = -1
                for idx in range(len(order) - 1, -1, -1):
                    if order[idx] >= anchor_end:
                        weak = order[idx]
                        break
                if weak >= 0 and self._slot_utility[weak] < 0.18:
                    vec = []
                    for p in range(self._p):
                        mid = 0.5 * (self._slot_targets[a][p] + self._slot_targets[b][p])
                        jitter = self._rng.uniform(-0.18, 0.18)
                        vec.append(_clamp(mid + jitter, -0.95, 0.95))
                    norm = math.sqrt(sum(v * v for v in vec))
                    if norm < 0.65:
                        sc = 0.72 / max(norm, 1e-4)
                        vec = [_clamp(v * sc, -0.95, 0.95) for v in vec]
                    d_sep = 0.40 if self._p > 2 else 0.28
                    min_d = 1e9
                    for k in range(self._n_slots):
                        if k == weak:
                            continue
                        d2 = 0.0
                        gk = self._slot_targets[k]
                        for p in range(self._p):
                            df = vec[p] - gk[p]
                            d2 += df * df
                        dk = math.sqrt(d2)
                        if dk < min_d:
                            min_d = dk
                    if min_d >= d_sep:
                        self._slot_targets[weak] = vec
                        self._slot_init_targets[weak] = vec[:]
                        self._slot_utility[weak] = 0.22
                        self._slot_recent_use[weak] = 0.60
            else:
                weak = order[-1]
                if self._slot_utility[weak] < 0.16:
                    vec = []
                    for p in range(self._p):
                        mid = 0.5 * (self._slot_targets[a][p] + self._slot_targets[b][p])
                        jitter = self._rng.uniform(-0.18, 0.18)
                        vec.append(_clamp(mid + jitter, -0.95, 0.95))
                    norm = math.sqrt(sum(v * v for v in vec))
                    if norm < 0.65:
                        sc = 0.72 / max(norm, 1e-4)
                        vec = [_clamp(v * sc, -0.95, 0.95) for v in vec]
                    self._slot_targets[weak] = vec
                    self._slot_utility[weak] = 0.18

    def _rls_update(
        self,
        w_mat: List[List[float]],
        p_mat: List[List[float]],
        x_in: List[float],
        y_obs: List[float],
        lam: float,
    ) -> float:
        """PSD-preserving regularized Recursive Least Squares returning error L2 norm."""
        m = len(x_in)
        out_dim = len(y_obs)

        err_sq = 0.0
        err = [0.0] * out_dim
        for o in range(out_dim):
            pred = 0.0
            for i in range(m):
                pred += w_mat[i][o] * x_in[i]
            e = y_obs[o] - pred
            err[o] = e
            err_sq += e * e

        px = [0.0] * m
        quad = 0.0
        for i in range(m):
            s = 0.0
            for j in range(m):
                s += p_mat[i][j] * x_in[j]
            px[i] = s
            quad += x_in[i] * s

        denom = lam + max(0.0, quad)
        inv_d = 1.0 / denom
        gain = [px[i] * inv_d for i in range(m)]

        for i in range(m):
            g = gain[i]
            for o in range(out_dim):
                w_mat[i][o] = _clamp(w_mat[i][o] + g * err[o], -4.0, 4.0)

        inv_lam = 1.0 / lam
        new_p = [[0.0] * m for _ in range(m)]
        for i in range(m):
            gi = gain[i]
            for j in range(m):
                new_p[i][j] = (p_mat[i][j] - gi * px[j]) * inv_lam

        trace = 0.0
        for i in range(m):
            for j in range(i, m):
                sym = 0.5 * (new_p[i][j] + new_p[j][i])
                if i == j:
                    sym = max(sym, 1e-3) + 1e-4
                    trace += sym
                p_mat[i][j] = sym
                p_mat[j][i] = sym

        max_trace = 24.0 * float(m)
        if trace > max_trace:
            scale = max_trace / trace
            for i in range(m):
                for j in range(m):
                    p_mat[i][j] *= scale

        return math.sqrt(err_sq / float(out_dim))

    def _step_b1_sensorimotor_update(
        self, dt: float, sensors: List[float], proprio: List[float], pain: float = 0.0
    ) -> None:
        if not self._s_initialized:
            self._s_fast = sensors[:]
            self._s_prev = sensors[:]
            self._s_base = sensors[:]
            self._s_initialized = True

        a_fast = 1.0 - math.exp(-dt / 0.07)
        a_base = 1.0 - math.exp(-dt / 2.20)
        delta_s = [0.0] * self._k
        for k in range(self._k):
            prev = self._s_fast[k]
            self._s_fast[k] = prev + (sensors[k] - prev) * a_fast
            self._s_base[k] += (self._s_fast[k] - self._s_base[k]) * a_base
            self._ds[k] = math.tanh(8.0 * (self._s_fast[k] - self._s_base[k]))
            delta_s[k] = _clamp((self._s_fast[k] - prev) / max(dt, 1e-3), -3.0, 3.0)
        self._s_prev = sensors[:]

        u_norm2 = sum(u * u for u in self._u_prev)
        recoil_block = self._is_v11 and self._recoil_timer > 0.0
        if u_norm2 > 1e-4 and pain < 0.05 and not recoil_block:
            if self._is_v11 and self._mot_conf > 0.95:
                saved_w = [row[:] for row in self._w_mot]
                saved_p = [row[:] for row in self._p_mot]
                self._e_m = self._rls_update(
                    self._w_mot, self._p_mot, self._u_prev, proprio, lam=0.988
                )
                if self._e_m < 0.22:
                    for i in range(self._m):
                        for j in range(self._p):
                            self._w_mot[i][j] = 0.98 * saved_w[i][j] + 0.02 * self._w_mot[i][j]
                        for j in range(self._m):
                            self._p_mot[i][j] = 0.98 * saved_p[i][j] + 0.02 * self._p_mot[i][j]
            else:
                self._e_m = self._rls_update(
                    self._w_mot, self._p_mot, self._u_prev, proprio, lam=0.988
                )
            self._e_s = self._rls_update(
                self._w_sens, self._p_sens, self._u_prev, delta_s, lam=0.992
            )
        else:
            self._e_m *= 0.95
            self._e_s *= 0.95

        frob = 0.0
        for i in range(self._m):
            for j in range(self._p):
                frob += self._w_mot[i][j] * self._w_mot[i][j]
        self._mot_conf = _clamp(math.sqrt(frob) / 0.55, 0.0, 1.0)

    def _build_thalamic_state(self, proprio: List[float]) -> List[float]:
        """THAL (e04-e07, e20): precision-gated differentiated state vector z_t."""
        trn_gain = 0.78 + 0.32 * self._ach
        z: List[float] = []
        for k in range(self._k):
            z.append(0.32 * math.tanh(2.2 * self._s_fast[k]) * trn_gain)
        for k in range(self._k):
            z.append(0.85 * self._ds[k] * trn_gain)
        # High-sensitivity normalized cross-channel contrast for arbitrary K >= 2
        for i, j in self._pairs:
            ai = abs(self._s_fast[i])
            aj = abs(self._s_fast[j])
            denom = ai + aj + 0.012
            contrast = math.tanh(18.0 * (self._s_fast[i] - self._s_fast[j]) / denom)
            if self._is_v11:
                # Co-activity gate prevents inactive channels from flooding bilateral contrast
                gate_d = ai + aj + 0.02
                coact = (4.0 * ai * aj) / (gate_d * gate_d)
                contrast *= coact
            z.append(1.25 * contrast * trn_gain)
        for p in range(self._p):
            z.append(0.18 * math.tanh(1.2 * proprio[p]))
        z.append(math.tanh(3.0 * self._pain_ema))
        if self._is_v11:
            # Paper 13 §5.1 embodiment-agnostic interoceptive projection into THAL
            z.append(0.55 * math.tanh(3.0 * (self._h_star - self._e_fast)))
            z.append(0.35 * math.tanh(2.0 * (self._e_slow - 0.5)))
            z.append(0.35 * math.tanh(1.5 * (self._m_scarcity - 1.0)))
        return z

    def _build_b4_features(self, z_t: List[float]) -> List[float]:
        """B4 dual pathway: direct magnitude-preserving z_t (e04) + sparse top-k expansion (e07)."""
        phi_direct = [0.55 * v for v in z_t]

        raw = [0.0] * self._d_sparse
        z_ext = z_t + [0.20]
        for i in range(self._d_sparse):
            row = self._r_proj[i]
            s = 0.0
            for j in range(len(z_ext)):
                s += row[j] * z_ext[j]
            raw[i] = s if s > 0.0 else 0.0

        indices = sorted(range(self._d_sparse), key=lambda idx: raw[idx], reverse=True)
        phi_sparse = [0.0] * self._d_sparse
        norm2 = 0.0
        for idx in indices[: self._top_k]:
            v = raw[idx]
            phi_sparse[idx] = v
            norm2 += v * v

        if norm2 > 1e-12:
            z_mag = math.tanh(math.sqrt(sum(v * v for v in z_t)))
            inv = (0.62 * z_mag) / math.sqrt(norm2)
            for idx in indices[: self._top_k]:
                phi_sparse[idx] *= inv

        return phi_direct + phi_sparse

    def _predict_value(self, psi_val: List[float]) -> float:
        """Pure sensory-level potential function V(s_fast) -> B2 (e10)."""
        s = 0.0
        for k in range(self._d_val):
            s += self._w_val[k] * psi_val[k]
        return _clamp(s, -2.5, 2.5)

    def _step_b2_homeostasis(
        self, dt: float, neuropod_credit: float, pain: float
    ) -> bool:
        """B2: Homeostatic drive D(h), dynamic arbitration, CBF recoil & verified caloric input."""
        self._drive_prev = self._drive_now

        d_fast = max(0.0, self._h_star - self._e_fast)
        d_slow = max(0.0, self._h_star - self._e_slow)
        d_meta = d_fast * d_fast + 0.5 * d_slow * d_slow
        d_imm = 0.35 * self._sickness
        if self._e_fast < 0.22:
            d_imm *= 0.3
        self._drive_now = d_meta + d_imm + 0.6 * self._pain_ema

        hard_boundary = False
        if pain > 0.08:
            hard_boundary = True
            if self._recoil_timer <= 0.06:
                self._recoil_timer = 0.36
                self._recoil_u = []
                for i in range(self._m):
                    kick = 0.55 * math.sin(self._cpg_phase[i] + 1.45 * i)
                    self._recoil_u.append(
                        _clamp(-0.80 * self._u_ema[i] + kick, -1.0, 1.0)
                    )
        if self._recoil_timer > 0.0:
            self._recoil_timer = max(0.0, self._recoil_timer - dt)

        # INV-05: Caloric credit strictly from verified physical Neuropod absorption
        self._r_sel_accum += 4.8 * neuropod_credit
        self._pain_sel_accum = max(self._pain_sel_accum, pain)
        self._credit_sel_accum += neuropod_credit
        return hard_boundary

    def _step_b3_neuromodulators(self, dt: float, pain: float) -> None:
        """B3: Plastic S / Inv-U / U / W nonlinear response curves -> 4 global rails."""
        surprise = _clamp(0.55 * self._e_m + 0.45 * self._e_s + 0.8 * pain, 0.0, 2.0)
        self._surprise_ema += (surprise - self._surprise_ema) * min(1.0, dt / 0.45)

        hunger = max(0.0, self._h_star - self._e_fast)
        urgency = 0.45 + 0.55 / (
            1.0
            + math.exp(
                -6.0 * (hunger * self._m_scarcity * self._curve_s_gain - 0.18)
            )
        )
        ultradian = 0.90 + 0.10 * math.sin(2.0 * math.pi * self._ultradian_phase)

        self._da = _clamp(
            self._delta_td * (0.85 + 0.45 * urgency) * ultradian, -2.5, 2.5
        )

        # Rail 2: NE (U-curve: boredom + stagnation frustration + volatility)
        if self._dv_ema > 0.004:
            self._stagnation_time *= math.exp(-dt / 0.45)
        elif self._consume_refract <= 0.0:
            self._stagnation_time = min(8.0, self._stagnation_time + dt)
        if self._is_v12:
            frustration = _clamp((self._stagnation_time - 1.4) / 4.0, 0.0, 0.64)
        else:
            frustration = _clamp((self._stagnation_time - 1.4) / 4.0, 0.0, 0.68)

        signal_level = sum(abs(v) for v in self._ds) / float(self._k)
        boredom = max(0.0, 0.10 - signal_level) * 1.5
        high_err = max(0.0, self._surprise_ema - 0.28) * 1.15
        u_val = self._curve_u_floor + boredom + frustration + high_err + 0.25 * pain
        if self._sickness_safe_mode:
            u_val *= 0.55
        if self._is_v12:
            stress_mult = 0.85 + 0.20 * min(1.35, self._m_stress)
            self._ne = _clamp(u_val * stress_mult, 0.05, 0.94)
        else:
            self._ne = _clamp(u_val * (0.85 + 0.20 * self._m_stress), 0.05, 1.0)

        # Rail 3: ACh (Inverted-U precision/encoding gate)
        diff = self._surprise_ema - self._curve_invu_center
        inv_u = math.exp(-(diff * diff) / 0.16)
        self._ach = _clamp((0.32 + 0.68 * inv_u) * ultradian, 0.20, 1.0)

        # Rail 4: 5-HT (W-curve detour patience / discount horizon)
        w_val = (
            0.62
            - self._curve_w_dip * math.exp(-((hunger - 0.35) ** 2) / 0.04)
            + 0.20 * (1.0 - self._sickness)
        )
        self._serotonin = _clamp(w_val, 0.20, 0.95)

        if self._da > 0.30:
            self._curve_w_dip = _clamp(self._curve_w_dip + 0.006, 0.15, 0.55)
            self._curve_s_gain = _clamp(self._curve_s_gain + 0.002, 0.80, 1.40)

    def _slot_similarity(self, a: int, b: int) -> float:
        """Internal B4 latent-setpoint population coding kernel (zero world semantics)."""
        if a == b:
            return 1.0
        ga = self._slot_targets[a]
        gb = self._slot_targets[b]
        d2 = 0.0
        for p in range(self._p):
            diff = ga[p] - gb[p]
            d2 += diff * diff
        sim = math.exp(-d2 / 0.34)
        return sim if sim > 0.25 else 0.0

    def _step_b4_b5_learning_and_selection(
        self,
        dt: float,
        proprio: List[float],
        neuropod_credit: float,
        pain: float,
        hard_boundary: bool,
    ) -> None:
        if self._consume_refract > 0.0:
            self._consume_refract = max(0.0, self._consume_refract - dt)

        # Decay B5 silent tags continuously (tau_tag ~ 24 s)
        if self._b5_buffer:
            tag_decay = math.exp(-dt / 24.0)
            kept: List[Tuple[List[float], List[float], int, float, bool]] = []
            for phi_e, psi_e, slot_e, tag_e, bnd_e in self._b5_buffer:
                nt = tag_e * tag_decay
                if nt > 0.03:
                    kept.append((phi_e, psi_e, slot_e, nt, bnd_e))
            self._b5_buffer = kept

        # Trigger immediate awake reverse-order SWR replay on verified breakthrough (e17 -> e23)
        if neuropod_credit > 0.02 and (self._time - self._last_swr_time) > 0.20:
            if len(self._b5_buffer) >= self._b5_capacity:
                self._b5_buffer.pop(0)
            self._b5_buffer.append(
                (
                    self._phi_sel_prev[:],
                    self._psi_val_sel_prev[:],
                    self._active_slot,
                    1.0,
                    False,
                )
            )
            self._fire_awake_reverse_swr(neuropod_credit)
            self._last_swr_time = self._time
            # Clean hippocampal event boundary: clear short traces, old buffer & tonic slope
            for j in range(self._n_slots):
                self._e_trace[j] = [0.0] * self._d_phi
            self._e_val = [0.0] * self._d_val
            self._b5_buffer = []
            self._dv_bar = 0.0

        self._selection_accum += dt
        if self._selection_accum < self._selection_dt and not hard_boundary:
            return

        step_dt = self._selection_accum
        self._selection_accum = 0.0

        step_pain = self._pain_sel_accum
        had_credit = self._credit_sel_accum > 0.02
        in_refract = self._consume_refract > 0.0 or had_credit
        dv_potential = 0.0 if in_refract else (self._v_now - self._v_sel_prev)

        # Tobler/Niv adaptive-gain advantage against local tonic expectation _dv_bar
        adv_signal = 0.0
        if not in_refract and self._neuropod_events > 0:
            dv_pos = max(0.0, dv_potential)
            self._dv_bar += (0.40 * dv_pos - self._dv_bar) * min(1.0, step_dt / 1.6)
            scale_dv = max(0.025, 1.8 * self._dv_bar)
            adv_signal = _clamp((dv_potential - self._dv_bar) / scale_dv, -2.0, 2.0)

        # Sign-agnostic LC -> VTA novelty investigation (strictly anti-spin fatigued)
        anomaly_mag = sum(abs(v) for v in self._ds) / float(self._k)
        caloric_maturity = _clamp(self._neuropod_events / 4.0, 0.0, 1.0)
        anti_spin = max(0.0, 1.0 - 2.0 * self._slot_fatigue[self._active_slot])
        lc_curiosity = (
            0.0
            if in_refract
            else (1.0 - 0.85 * caloric_maturity)
            * anti_spin
            * 0.14
            * max(0.0, anomaly_mag - 0.08)
        )

        pain_penalty = (0.55 if self._pain_ema > 0.16 else 0.10) * step_pain
        td_act = (
            _clamp(self._r_sel_accum - pain_penalty, -2.5, 2.5)
            if in_refract
            else _clamp(0.85 * adv_signal + lc_curiosity - pain_penalty, -2.5, 2.5)
        )
        self._delta_td = td_act

        hunger = max(0.0, self._h_star - self._e_fast)
        urgency = 0.45 + 0.55 / (
            1.0
            + math.exp(
                -6.0 * (hunger * self._m_scarcity * self._curve_s_gain - 0.18)
            )
        )
        da_act = _clamp(td_act * (0.85 + 0.45 * urgency), -2.5, 2.5)
        self._da = da_act

        self._r_sel_accum = 0.0
        self._pain_sel_accum = 0.0
        self._credit_sel_accum = 0.0
        self._v_sel_prev = self._v_now

        if had_credit:
            self._stagnation_time = 0.0
            self._dv_ema = max(self._dv_ema, 0.02)
        elif not in_refract:
            self._dv_ema += (dv_potential - self._dv_ema) * min(1.0, step_dt / 0.55)

        # 1. Sharp fast eligibility trace (0.14 s) for immediate sensorimotor gradient credit;
        # multi-second episodic credit is handled by B5 SWR.
        decay_e = math.exp(-step_dt / 0.14)
        for j in range(self._n_slots):
            tr = self._e_trace[j]
            if not in_refract:
                sim = self._slot_similarity(j, self._active_slot)
                if sim > 0.0:
                    for d in range(self._d_phi):
                        tr[d] = tr[d] * decay_e + sim * self._phi_sel_prev[d]
                else:
                    for d in range(self._d_phi):
                        tr[d] *= decay_e
            else:
                for d in range(self._d_phi):
                    tr[d] *= 0.25

        # 2. Caloric incentive critic w_val: calibrated by verified B5 SWR caloric events,
        # with Rescorla-Wagner cue-gated extinction (zero forgetting during barren voids!).
        burn = 0.0
        for k in range(self._d_val):
            tau_ext = 240.0 if self._is_v11 else 900.0
            self._w_val[k] *= math.exp(
                (-step_dt * abs(self._psi_val_now[k])) / tau_ext
            )

        # 3. Basal Ganglia D1/D2 Opponency with Benna-Fusi metaplastic consolidation
        if not in_refract and abs(da_act) > 0.015:
            consolidation = 1.0 - 0.58 * _clamp(self._swr_bursts / 65.0, 0.0, 1.0)
            lr_act = 0.16 * consolidation * self._ach
            if da_act > 0.0:
                for j in range(self._n_slots):
                    tr = self._e_trace[j]
                    w_d1 = self._w_d1[j]
                    w_d2 = self._w_d2[j]
                    slot_dw = 0.0
                    for d in range(self._d_phi):
                        if abs(tr[d]) > 1e-6:
                            dw = lr_act * da_act * tr[d]
                            w_d1[d] += dw
                            w_d2[d] *= 0.992
                            slot_dw += abs(dw)
                    if slot_dw > 0.0:
                        burn += slot_dw
                        if self._is_v12:
                            if j == self._active_slot or self._slot_similarity(j, self._active_slot) > 0.60:
                                self._slot_utility[j] = min(
                                    1.5, self._slot_utility[j] + 0.018 * da_act
                                )
                        else:
                            self._slot_utility[j] = min(
                                1.5, self._slot_utility[j] + 0.025 * da_act
                            )
                if da_act > 0.18:
                    act_j = self._active_slot
                    g = self._slot_targets[act_j]
                    if self._is_v12:
                        is_anchor = act_j < 2 * self._p
                        eta_g = 0.005 if is_anchor else 0.012
                        cand = [
                            _clamp(g[p] + eta_g * consolidation * (proprio[p] - g[p]), -0.95, 0.95)
                            for p in range(self._p)
                        ]
                        if is_anchor:
                            g0 = self._slot_init_targets[act_j]
                            dr = math.sqrt(sum((cand[p] - g0[p]) ** 2 for p in range(self._p)))
                            if dr > 0.26:
                                sc_a = 0.26 / dr
                                cand = [
                                    _clamp(g0[p] + (cand[p] - g0[p]) * sc_a, -0.95, 0.95)
                                    for p in range(self._p)
                                ]
                        g_norm = math.sqrt(sum(v * v for v in cand))
                        if g_norm > 1e-4 and g_norm < 0.82:
                            sc = 0.84 / g_norm
                            cand = [_clamp(v * sc, -0.95, 0.95) for v in cand]
                        d_sep = 0.46 if self._p > 2 else 0.28
                        prev_min_d = 1e9
                        cand_min_d = 1e9
                        for k in range(self._n_slots):
                            if k == act_j:
                                continue
                            gk = self._slot_targets[k]
                            dp = math.sqrt(sum((g[p] - gk[p]) ** 2 for p in range(self._p)))
                            dc = math.sqrt(sum((cand[p] - gk[p]) ** 2 for p in range(self._p)))
                            if dp < prev_min_d:
                                prev_min_d = dp
                            if dc < cand_min_d:
                                cand_min_d = dc
                        if cand_min_d >= d_sep or cand_min_d >= prev_min_d:
                            for p in range(self._p):
                                g[p] = cand[p]
                    else:
                        g_norm2 = 0.0
                        for p in range(self._p):
                            g[p] = _clamp(
                                g[p] + 0.012 * consolidation * (proprio[p] - g[p]),
                                -0.95,
                                0.95,
                            )
                            g_norm2 += g[p] * g[p]
                        g_norm = math.sqrt(g_norm2)
                        if g_norm > 1e-4 and g_norm < 0.82:
                            sc = 0.84 / g_norm
                            for p in range(self._p):
                                g[p] = _clamp(g[p] * sc, -0.95, 0.95)
            else:
                neg_mag = -da_act
                d2_scale = 0.85
                w1_keep = (
                    (0.994 if step_pain > 0.08 else 0.996)
                    if self._is_v12
                    else 0.994
                )
                for j in range(self._n_slots):
                    tr = self._e_trace[j]
                    w_d1 = self._w_d1[j]
                    w_d2 = self._w_d2[j]
                    for d in range(self._d_phi):
                        if abs(tr[d]) > 1e-6:
                            dw = lr_act * d2_scale * neg_mag * tr[d]
                            w_d2[d] += dw
                            w_d1[d] *= w1_keep
                            burn += abs(dw)

        if burn > 0.0:
            self._plasticity_burn_step += min(burn, 1.5)
            self._apply_homeostatic_scaling()

        self._phi_sel_prev = self._phi_now[:]
        self._psi_val_sel_prev = self._psi_val_now[:]

        # Motor-slot habituation (prevents unrewarded spinning; clears immediately on rising V!)
        fat_decay = math.exp(-step_dt / 4.0)
        for j in range(self._n_slots):
            self._slot_fatigue[j] *= fat_decay
        if self._is_v12:
            if dv_potential > 0.004 or had_credit:
                self._slot_fatigue[self._active_slot] *= 0.14
            elif not in_refract:
                self._slot_fatigue[self._active_slot] = min(
                    1.0, self._slot_fatigue[self._active_slot] + 0.42 * step_dt
                )
        else:
            if dv_potential > 0.006 or had_credit:
                self._slot_fatigue[self._active_slot] *= 0.15
            elif not in_refract:
                self._slot_fatigue[self._active_slot] = min(
                    1.0, self._slot_fatigue[self._active_slot] + 0.42 * step_dt
                )

        # 4. Record silent tag into B5 episodic buffer (e22)
        if not in_refract:
            if len(self._b5_buffer) >= self._b5_capacity:
                self._b5_buffer.pop(0)
            self._b5_buffer.append(
                (
                    self._phi_now[:],
                    self._psi_val_now[:],
                    self._active_slot,
                    1.0,
                    hard_boundary or step_pain > 0.08,
                )
            )

        # 5. Divisive normalization across motor channels (striatal FSI lateral inhibition)
        q_raw = [0.0] * self._n_slots
        q_sum = 0.0
        q_max = -1e9
        q_min = 1e9
        for j in range(self._n_slots):
            w1 = self._w_d1[j]
            w2 = self._w_d2[j]
            q = 0.0
            for d in range(self._d_phi):
                if self._phi_now[d] != 0.0:
                    q += (w1[d] - w2[d]) * self._phi_now[d]
            q_raw[j] = q
            q_sum += q
            if q > q_max:
                q_max = q
            if q < q_min:
                q_min = q
        q_mean = q_sum / float(self._n_slots)
        q_var = 0.0
        for j in range(self._n_slots):
            diff = q_raw[j] - q_mean
            q_var += diff * diff
        q_scale = math.sqrt(q_var / float(self._n_slots) + 0.09)
        if self._is_v12:
            # Todorov-Jordan progress-gated minimal intervention: continuity only when V is actively rising
            progress_hyst = (
                0.12 * (1.0 - self._slot_fatigue[self._active_slot])
                if dv_potential > 0.002
                else 0.0
            )
            q_norm = [
                (q_raw[j] - q_mean) / q_scale
                - 0.85 * self._slot_fatigue[j]
                + (progress_hyst if j == self._active_slot else 0.0)
                for j in range(self._n_slots)
            ]
        else:
            q_norm = [
                (q_raw[j] - q_mean) / q_scale - 0.85 * self._slot_fatigue[j]
                for j in range(self._n_slots)
            ]

        q_spread = max(0.0, q_max - q_min)
        self._policy_conf = _clamp(q_spread / 0.85, 0.0, 1.0)
        exploit_gate = self._policy_conf * (1.0 - 0.65 * self._ne)
        if self._is_v12:
            target_dwell = 1.12 - 0.98 * exploit_gate
            self._dwell_duration = _clamp(target_dwell, 0.13, 1.12)
        else:
            target_dwell = 1.15 - 1.03 * exploit_gate
            self._dwell_duration = _clamp(target_dwell, 0.12, 1.20)

        self._dwell_timer += step_dt
        if self._is_v12:
            stn_interrupt = hard_boundary or (
                not in_refract and da_act < -0.06 and self._dwell_timer >= 0.12
            )
        else:
            stn_interrupt = hard_boundary or (
                not in_refract and da_act < -0.05 and self._dwell_timer >= 0.12
            )
        if self._dwell_timer >= self._dwell_duration or stn_interrupt:
            self._dwell_timer = 0.0
            det_best = 0
            top1_q = -1e9
            top2_q = -1e9
            for j in range(self._n_slots):
                qj = q_norm[j]
                if qj > top1_q:
                    top2_q = top1_q
                    top1_q = qj
                    det_best = j
                elif qj > top2_q:
                    top2_q = qj

            best_slot = 0
            best_score = -1e9
            if self._is_v12:
                dim_scale = math.sqrt(math.log(12.0) / math.log(max(4.0, float(self._n_slots))))
                exploit_calm = self._policy_conf * (1.0 - 0.65 * self._ne)
                noise_std = (0.025 + (0.95 - 0.78 * exploit_calm) * self._ne) * dim_scale
            else:
                noise_std = (
                    0.03
                    + (1.05 - 0.85 * self._policy_conf * (1.0 - 0.80 * self._ne)) * self._ne
                )
            scored: List[Tuple[float, int]] = []
            for j in range(self._n_slots):
                sc = q_norm[j] + self._rng.gaussian() * noise_std
                scored.append((sc, j))
                if sc > best_score:
                    best_score = sc
                    best_slot = j
            if best_slot != self._active_slot:
                self._slot_switches += 1
            self._active_slot = best_slot
            self._slot_uses[best_slot] += 1
            self._slot_recent_use[best_slot] = min(2.0, self._slot_recent_use[best_slot] + 0.02)
            self._last_noise_std = noise_std
            self._last_q_margin = max(0.0, top1_q - top2_q)
            self._last_noise_flipped = best_slot != det_best

            # Winner-Take-Most continuous population readout (top-3 soft blend when confident!)
            wtm_ok = (
                (self._policy_conf > 0.18 and self._ne < 0.62)
                if self._is_v12
                else (self._policy_conf > 0.20 and self._ne < 0.55)
            )
            if wtm_ok:
                scored.sort(key=lambda pair: pair[0], reverse=True)
                top3 = scored[:3]
                beta = 3.2 + 4.8 * self._policy_conf
                m_sc = top3[0][0]
                ws = [
                    math.exp(_clamp(beta * (sc - m_sc), -10.0, 0.0)) for sc, _ in top3
                ]
                w_sum = sum(ws)
                blended = [0.0] * self._p
                for weight, (_, slot_j) in zip(ws, top3):
                    wn = weight / max(w_sum, 1e-8)
                    gj = self._slot_targets[slot_j]
                    for p in range(self._p):
                        blended[p] += wn * gj[p]
                self._wtm_target = [_clamp(v, -0.95, 0.95) for v in blended]
            else:
                self._wtm_target = self._slot_targets[best_slot][:]

    def _fire_awake_reverse_swr(self, neuropod_credit: float) -> None:
        """B5 -> B4 (e23): Schultz-RPE reverse-order SWR replay across silent-tagged path."""
        if not self._b5_buffer:
            return
        self._swr_bursts += 1
        gamma_swr = 0.91 + 0.05 * self._serotonin
        target_val = _clamp(4.2 * neuropod_credit, 0.65, 2.0)

        n = len(self._b5_buffer)
        start = max(0, n - 56)
        archived_ep: List[Tuple[List[float], List[float], int, float]] = []
        burn = 0.0

        for idx in range(n - 1, start - 1, -1):
            phi_e, psi_e, slot_e, tag_e, bnd_e = self._b5_buffer[idx]
            eff = target_val * tag_e
            if eff < 0.03:
                break

            v_est = self._predict_value(psi_e)
            v_err = _clamp(eff - v_est, -1.0, 1.6)

            if eff > 0.35 or v_err > 0.0:
                lr_v = 0.14 * min(1.0, eff)
                for k in range(self._d_val):
                    dv = lr_v * v_err * psi_e[k]
                    self._w_val[k] += dv
                    burn += abs(dv)

            pos_rpe = max(0.0, v_err)
            if pos_rpe > 0.02:
                lr_a = 0.07 * pos_rpe
                for j in range(self._n_slots):
                    sim = self._slot_similarity(j, slot_e)
                    if sim > 0.0:
                        w_d1 = self._w_d1[j]
                        w_d2 = self._w_d2[j]
                        k_lr = lr_a * sim
                        for d in range(self._d_phi):
                            if phi_e[d] != 0.0:
                                da = k_lr * phi_e[d]
                                w_d1[d] += da
                                w_d2[d] *= 0.97
                                burn += abs(da)

            self._slot_utility[slot_e] = min(
                1.5, self._slot_utility[slot_e] + 0.08 * eff
            )
            if len(archived_ep) < 16:
                archived_ep.append((phi_e[:], psi_e[:], slot_e, min(1.0, eff)))

            target_val *= gamma_swr
            if bnd_e:
                target_val *= 0.25

        if archived_ep:
            if len(self._b5_archive) >= 8:
                self._b5_archive.pop(0)
            self._b5_archive.append(archived_ep)

        self._plasticity_burn_step += min(burn, 2.0)
        self._apply_homeostatic_scaling()

    def _apply_homeostatic_scaling(self) -> None:
        """Turrigiano homeostatic synaptic scaling capping weight norms smoothly."""
        v_norm = math.sqrt(sum(v * v for v in self._w_val))
        if v_norm > 2.2:
            s = 2.2 / v_norm
            for k in range(self._d_val):
                self._w_val[k] *= s

        for j in range(self._n_slots):
            s1 = 0.0
            s2 = 0.0
            s_net = 0.0
            for d in range(self._d_phi):
                w1 = self._w_d1[j][d]
                w2 = self._w_d2[j][d]
                s1 += w1 * w1
                s2 += w2 * w2
                wn = w1 - w2
                s_net += wn * wn
            n1 = math.sqrt(s1)
            if n1 > 2.4:
                s = 2.4 / n1
                for d in range(self._d_phi):
                    self._w_d1[j][d] *= s
                n1 = 2.4
            n2 = math.sqrt(s2)
            max_n2 = 1.90 if self._is_v12 else 2.4
            if n2 > max_n2:
                s = max_n2 / n2
                for d in range(self._d_phi):
                    self._w_d2[j][d] *= s
            n_net = math.sqrt(s_net)
            if n_net > 2.6:
                s = 2.6 / n_net
                for d in range(self._d_phi):
                    self._w_d1[j][d] *= s
                    self._w_d2[j][d] *= s

    def _synthesize_actuation(self, dt: float) -> List[float]:
        """B1_ACT: Step CPGs, realize B4 WTM latent setpoint via learned W_mot, apply CBF & power cap."""
        u_cpg = [0.0] * self._m
        for i in range(self._m):
            self._cpg_phase[i] = (
                self._cpg_phase[i] + self._cpg_freq[i] * dt
            ) % (2.0 * math.pi)
            u_cpg[i] = math.sin(self._cpg_phase[i])

        if self._recoil_timer > 0.0:
            return [
                _clamp(self._recoil_u[i] * self._power_ceiling, -1.0, 1.0)
                for i in range(self._m)
            ]

        g_target = self._wtm_target
        rho = 0.07
        a_mat = [[0.0] * self._m for _ in range(self._m)]
        rhs = [0.0] * self._m
        for i in range(self._m):
            for j in range(self._m):
                s = rho if i == j else 0.0
                for p in range(self._p):
                    s += self._w_mot[i][p] * self._w_mot[j][p]
                a_mat[i][j] = s
            r = 0.0
            for p in range(self._p):
                r += self._w_mot[i][p] * g_target[p]
            rhs[i] = r

        u_goal = _solve_linear(a_mat, rhs)

        # CPG exploration quiets smoothly as both motor model and policy confidence mature
        cpg_amp = (1.0 - 0.96 * self._mot_conf) * 0.85 + (
            0.20 - 0.17 * self._policy_conf
        ) * self._ne
        u_out = [0.0] * self._m
        for i in range(self._m):
            raw = self._mot_conf * u_goal[i] + cpg_amp * u_cpg[i]
            u_out[i] = _clamp(raw * self._power_ceiling, -1.0, 1.0)
        return u_out
