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
        self._is_v41: bool = version in ("4.1", "4.1-analog", "4.1-rls", "4.1-sym")
        self._use_nlms_b1: bool = version in ("4.1", "4.1-analog", "4.1-sym")
        self._use_rc_actuation: bool = self._is_v41
        self._is_v40: bool = version in ("4.0", "4.0-pcn", "4.0-kp", "4.0-eqprop", "4.0-analog")
        self._is_v32: bool = version == "3.2"
        self._is_v31: bool = version in ("3.1", "3.2") or self._is_v40 or self._is_v41
        self._is_v30: bool = version in ("3.0", "3.1", "3.2") or self._is_v40 or self._is_v41
        self._is_v20: bool = version in ("2.0", "3.0", "3.1", "3.2") or self._is_v40 or self._is_v41
        self._is_v12: bool = version in ("1.2", "2.0", "3.0", "3.1", "3.2") or self._is_v40 or self._is_v41
        self._is_v11: bool = version in ("1.1", "1.2", "2.0", "3.0", "3.1", "3.2") or self._is_v40 or self._is_v41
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

        # v2.0 multi-scale working-memory traces (strictly anonymous)
        self._s_mem_med: List[float] = [0.0] * self._k
        self._s_mem_slow: List[float] = [0.0] * self._k
        self._s_delta_mem: List[float] = [0.0] * self._k

        # Pairwise channel contrast indices (v2.0 uses stride-interleaved coverage up to 18)
        self._pairs: List[Tuple[int, int]] = []
        if self._is_v20:
            for stride in range(1, self._k):
                for i in range(0, self._k - stride):
                    if len(self._pairs) < 18:
                        self._pairs.append((i, i + stride))
        else:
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
        self._u_rc: List[float] = [0.0] * self._m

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
        if self._is_v20:
            if self._p == 1:
                self._n_slots = 4
            elif self._p == 2:
                self._n_slots = 12
            elif self._p == 3:
                self._n_slots = 18
            else:
                self._n_slots = min(38, 2 * self._p + 4 * max(self._p - 1, 4))
        elif self._is_v11 and self._p > 2:
            self._n_slots = min(32, 2 * self._p + 4 * (self._p * (self._p - 1) // 2))
        else:
            self._n_slots = max(12, 4 * self._p)

        self._d_z: int = (
            2 * self._k
            + len(self._pairs)
            + self._p
            + 1
            + (3 if self._is_v11 else 0)
            + ((3 * self._k + self._n_slots) if self._is_v20 else 0)
        )
        self._d_sparse: int = 48
        self._top_k: int = 10
        self._d_phi: int = self._d_z + self._d_sparse

        scale = 1.0 / math.sqrt(float(self._d_z + 1))
        self._r_proj: List[List[float]] = [
            [self._rng.gaussian() * scale for _ in range(self._d_z + 1)]
            for _ in range(self._d_sparse)
        ]
        self._phi_now: List[float] = [0.0] * self._d_phi
        self._phi_prev: List[float] = [0.0] * self._d_phi
        self._phi_sel_prev: List[float] = [0.0] * self._d_phi

        # Pure sensory-level potential critic V(psi_val)
        self._val_pairs: List[Tuple[int, int]] = []
        if self._is_v20:
            for stride in range(1, self._k):
                for i in range(0, self._k - stride):
                    if len(self._val_pairs) < 36:
                        self._val_pairs.append((i, i + stride))
        elif self._is_v11:
            for i in range(self._k):
                for j in range(i + 1, self._k):
                    if len(self._val_pairs) < 24:
                        self._val_pairs.append((i, j))
        self._d_val: int = self._k + len(self._val_pairs)
        self._psi_val_now: List[float] = [0.0] * self._d_val
        self._psi_val_sel_prev: List[float] = [0.0] * self._d_val
        self._w_val: List[float] = [0.0] * self._d_val
        self._e_val: List[float] = [0.0] * self._d_val

        # Unlabeled active motor-chord / mode bias seeds spanning [-0.95, 0.95]^P
        self._slot_targets: List[List[float]] = self._init_slot_prototypes()
        self._slot_init_targets: List[List[float]] = [g[:] for g in self._slot_targets]
        self._wtm_target: List[float] = self._slot_targets[0][:]
        self._b_blend: List[float] = self._slot_targets[0][:]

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

        # v2.0 Pillar 1 (B1 per-mode G_m continuous reflex gain fields + OU tremor),
        # Pillar 2 (mode recency), Pillar 3 (option latch + IOR retry), Pillar 4 (B5_LTM episodic memory)
        self._d_ref: int = 2 * self._k + len(self._pairs)
        self._psi_ref_now: List[float] = [0.0] * self._d_ref
        self._g_ref: List[List[List[float]]] = (
            [
                [[0.0] * self._d_ref for _ in range(self._p)]
                for _ in range(self._n_slots)
            ]
            if self._is_v20
            else []
        )
        self._e_ref_g: List[List[float]] = (
            [[0.0] * self._d_ref for _ in range(self._p)] if self._is_v20 else []
        )
        self._e_ref_b: List[float] = [0.0] * self._p
        self._ou_xi: List[float] = [0.0] * self._p
        self._ou_xi_acc: List[float] = [0.0] * self._p
        self._ou_psi_acc: List[float] = [0.0] * self._d_ref
        self._ou_acc_n: int = 0
        self._last_ou_sigma: float = 0.08
        self._mode_recency: List[float] = [0.0] * self._n_slots
        self._mode_ior: List[float] = [0.0] * self._n_slots
        self._prev_slot: int = 0
        self._neg_streak: int = 0
        self._event_cooldown: float = 0.0
        self._ior_retries: int = 0
        self._event_switches: int = 0
        self._ltm_capacity: int = 192
        self._b5_ltm: List[Dict[str, Any]] = []
        self._ltm_recall_hits: int = 0
        self._last_ltm_bonus: float = 0.0
        self._last_ltm_matched_eps: List[Dict[str, Any]] = []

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
        # Entries: (phi_copy, psi_val_copy, slot_idx, tag_strength, hard_boundary[, v20_extra])
        self._b5_buffer: List[Any] = []
        self._b5_archive: List[List[Tuple[List[float], List[float], int, float]]] = []
        self._swr_bursts: int = 0
        self._last_swr_time: float = -999.0

        # ------------------------------------------------------------------
        # BLOCK 6 (Optional Removable Cortex — INV-06, active strictly in v3.0)
        # ------------------------------------------------------------------
        self._b6: Any = None
        self._b6_active: bool = False
        self._b6_accum: float = 0.0
        self._b6_target: Optional[List[float]] = None
        self._b6_prev_target: Optional[List[float]] = None
        self._b6_ref_weights: List[Tuple[int, float]] = [(0, 1.0)]
        self._b6_g_eff: List[List[float]] = []
        self._b6_e_g: List[List[float]] = []
        self._last_stored_gain: float = 0.0
        if self._is_v41:
            from .block6_streaming_cortex import Block6StreamingAnalogCortex

            fb_mode = "symmetric" if version == "4.1-sym" else "kolen_pollack"
            self._b6 = Block6StreamingAnalogCortex(
                num_sensors=self._k,
                num_proprio=self._p,
                n_modes=self._n_slots,
                pairs=self._pairs,
                seed=config.seed,
                feedback_mode=fb_mode,
                optimizer_mode="local_homeo",
                relax_steps=8,
            )
            self._b6_g_eff = [[0.0] * self._d_ref for _ in range(self._p)]
            self._b6_e_g = [[0.0] * self._d_ref for _ in range(self._p)]
        elif self._is_v40:
            from .block6_analog_cortex import Block6AnalogCortex

            engine = "eqprop" if version == "4.0-eqprop" else "pcn"
            fb_mode = "kolen_pollack" if version in ("4.0-kp", "4.0-analog") else "symmetric"
            opt_mode = "local_homeo" if version == "4.0-analog" else "adam"
            self._b6 = Block6AnalogCortex(
                num_sensors=self._k,
                num_proprio=self._p,
                n_modes=self._n_slots,
                pairs=self._pairs,
                seed=config.seed,
                engine=engine,
                feedback_mode=fb_mode,
                optimizer_mode=opt_mode,
                relax_steps=6 if engine == "eqprop" else 8,
            )
            self._b6_g_eff = [[0.0] * self._d_ref for _ in range(self._p)]
            self._b6_e_g = [[0.0] * self._d_ref for _ in range(self._p)]
        elif self._is_v30:
            from .block6_cortex import Block6Cortex

            self._b6 = Block6Cortex(
                num_sensors=self._k,
                num_proprio=self._p,
                n_modes=self._n_slots,
                pairs=self._pairs,
                seed=config.seed,
                smooth_alliesthesia=self._is_v31,
                anticipation_v32=self._is_v32,
            )
            self._b6_g_eff = [[0.0] * self._d_ref for _ in range(self._p)]
            self._b6_e_g = [[0.0] * self._d_ref for _ in range(self._p)]
        self._plasticity_frozen: bool = False

    def set_analog_config(self, **kwargs: Any) -> None:
        """Update live analog-cortex physics parameters (v4.0 only; no-op on v1.0-v3.2)."""
        if self._b6 is not None and hasattr(self._b6, "set_analog_config"):
            self._b6.set_analog_config(**kwargs)

    def set_plasticity_frozen(self, frozen: bool) -> None:
        """Freeze or unfreeze all online synaptic/RLS plasticity for controlled A/B ablations."""
        flag = bool(frozen)
        self._plasticity_frozen = flag
        if self._b6 is not None:
            self._b6.plasticity_frozen = flag

    def _build_psi_val(self) -> List[float]:
        """Zero-phase-lag sensory potential basis (v1.0 linear; v1.1+ pairwise conjunctions)."""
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
        v2.0 uses a strictly linear O(P) mode bank with full-4-quadrant 2-axis synergies.
        """
        if self._is_v20:
            targets_v2: List[List[float]] = []
            for d in range(self._p):
                pos = [0.0] * self._p
                neg = [0.0] * self._p
                pos[d] = 0.80
                neg[d] = -0.80
                targets_v2.append(pos)
                targets_v2.append(neg)
            if self._p == 1:
                while len(targets_v2) < self._n_slots:
                    targets_v2.append([0.35 if len(targets_v2) % 2 == 0 else -0.35])
                return targets_v2[: self._n_slots]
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
                    if len(targets_v2) >= self._n_slots:
                        break
                    targets_v2.append([0.80 * math.cos(ang), 0.80 * math.sin(ang)])
                return targets_v2[: self._n_slots]
            # Pair-outer full-4-quadrant stride-interleaved 2-axis synergies (strictly linear O(P)!)
            s2 = 0.58
            pair_list: List[Tuple[int, int]] = []
            for stride in range(1, self._p):
                for i in range(0, self._p - stride):
                    pair_list.append((i, i + stride))
            for i, j in pair_list:
                if len(targets_v2) >= self._n_slots:
                    break
                for si, sj in ((1.0, 1.0), (-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0)):
                    if len(targets_v2) >= self._n_slots:
                        break
                    vec = [0.0] * self._p
                    vec[i] = si * s2
                    vec[j] = sj * s2
                    targets_v2.append(vec)
            return targets_v2[: self._n_slots]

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
            vec = []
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
                if self._is_v20:
                    self._s_mem_med = sensors[:]
                    self._s_mem_slow = sensors[:]
                self._s_initialized = True
            else:
                a_fast = 1.0 - math.exp(-dt / 0.07)
                for k in range(self._k):
                    self._s_fast[k] += (sensors[k] - self._s_fast[k]) * a_fast
                if self._is_v20:
                    a_med = 1.0 - math.exp(-dt / 2.0)
                    a_slow = 1.0 - math.exp(-dt / 10.0)
                    for k in range(self._k):
                        self._s_mem_med[k] += (self._s_fast[k] - self._s_mem_med[k]) * a_med
                        self._s_mem_slow[k] += (self._s_fast[k] - self._s_mem_slow[k]) * a_slow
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
        if self._is_v20:
            rec_dec = math.exp(-dt / 3.5)
            for j in range(self._n_slots):
                self._mode_recency[j] *= rec_dec
            self._mode_recency[self._active_slot] += (
                1.0 - math.exp(-dt / 1.0)
            ) * (1.0 - self._mode_recency[self._active_slot])
            ior_dec = math.exp(-dt / 1.8)
            for j in range(self._n_slots):
                self._mode_ior[j] *= ior_dec
            if self._event_cooldown > 0.0:
                self._event_cooldown = max(0.0, self._event_cooldown - dt)
            self._psi_ref_now = self._build_reflex_features(proprio)

        if self._is_v30 and self._b6_active:
            # Skip redundant B4 feature expansion when continuous Block 6 is leading
            pass
        elif self._is_v30:
            if (self._selection_accum + dt) >= self._selection_dt or self._tick == 1:
                z_t = self._build_thalamic_state(proprio)
                self._phi_prev = self._phi_now
                self._phi_now = self._build_b4_features(z_t)
        else:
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

        # 8. Block 4/5 (subcortical) + Optional Block 6 (5.5 Hz cortex atop 60 Hz B1 spinal reflex)
        if self._b6 is not None:
            self._b6.accumulate_tick(
                dt=dt,
                credit=neuropod_credit,
                stored_gain=self._last_stored_gain,
                drive_drop=max(0.0, self._drive_prev - self._drive_now),
                pain=pain,
            )
            self._b6_accum += dt
            if not self._b6_active:
                self._step_b4_b5_learning_and_selection(
                    dt, proprio, neuropod_credit, pain, hard_boundary
                )
                self._step_v20_b1_continuous_reflex(dt)
            if (
                self._b6_accum >= 0.18
                or neuropod_credit > 0.02
            ):
                self._b6_accum = 0.0
                exec_sp = (
                    self._b6_target
                    if (self._is_v31 and self._b6_active and self._b6_target is not None)
                    else self._wtm_target
                )
                g_ctx, is_active = self._b6.step_control(
                    now_time=self._time,
                    s_fast=self._s_fast,
                    s_mem_med=self._s_mem_med,
                    s_mem_slow=self._s_mem_slow,
                    s_delta_mem=self._s_delta_mem,
                    proprio=proprio,
                    e_fast=self._e_fast,
                    e_slow=self._e_slow,
                    h_star=self._h_star,
                    executed_setpoint=exec_sp,
                    serotonin=self._serotonin,
                )
                if (
                    (not self._plasticity_frozen)
                    and self._is_v31
                    and self._b6_active
                    and abs(self._b6.last_td_error) > 0.015
                ):
                    self._update_b6_spinal_reflex_weights(
                        self._b6.last_td_error, lr_base=0.030
                    )
                self._b6_active = is_active
                if is_active and g_ctx is not None:
                    self._b6_target = g_ctx
                    if self._is_v31:
                        self._refresh_b6_spinal_reflex_blend(g_ctx)
                    else:
                        self._wtm_target = g_ctx[:]
                    self._policy_conf = min(
                        0.95, max(self._policy_conf, self._b6.total_updates / 300.0)
                    )
                    self._v_now = max(
                        self._v_now, _clamp(0.15 * self._b6.last_v_est, 0.0, 1.0)
                    )
                    if (not self._plasticity_frozen) and neuropod_credit > 0.02:
                        v_err = _clamp(neuropod_credit - self._predict_value(self._psi_val_now), -0.5, 1.5)
                        for k in range(self._d_val):
                            self._w_val[k] += 0.08 * v_err * self._psi_val_now[k]
                    if not self._plasticity_frozen:
                        self._plasticity_burn_step += 0.008
            if self._b6_active and self._b6_target is not None:
                if self._is_v31:
                    self._step_b6_spinal_reflex_60hz(dt, pain)
                else:
                    self._wtm_target = self._b6_target[:]
                self._v_now = max(
                    self._v_now, _clamp(0.15 * self._b6.last_v_est, 0.0, 1.0)
                )
        else:
            self._step_b4_b5_learning_and_selection(
                dt, proprio, neuropod_credit, pain, hard_boundary
            )
            # 8b. v2.0 60 Hz Continuous B1 Reflex Gain-Field Execution + Smooth OU Exploration
            if self._is_v20:
                self._step_v20_b1_continuous_reflex(dt)

        # 9. Block 1a Actuation Synthesis: Realize B4/B1/B6 Latent Setpoint via W_mot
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
        mean_g_norm = 0.0
        active_g_norm = 0.0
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
            if self._is_v20:
                gsq = 0.0
                gm = self._g_ref[j]
                for p in range(self._p):
                    for d in range(self._d_ref):
                        gsq += gm[p][d] * gm[p][d]
                gn = math.sqrt(gsq)
                mean_g_norm += gn
                if j == self._active_slot:
                    active_g_norm = gn
        mean_w1 /= float(self._n_slots)
        mean_w2 /= float(self._n_slots)
        if self._is_v20:
            mean_g_norm /= float(self._n_slots)
        return {
            "version": self.version,
            "plasticity_frozen": self._plasticity_frozen,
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
                "mean_g_norm": mean_g_norm,
                "active_g_norm": active_g_norm,
                "ou_sigma": self._last_ou_sigma,
                "actuation_solver": "analog_rc_loop" if self._use_rc_actuation else "tikhonov_solve",
                "forward_model_rule": "local_nlms" if self._use_nlms_b1 else "rls_cov",
                "hil_io": {
                    "in_analog": self._k + self._p + 4,
                    "out_analog": self._m,
                    "rate_hz": int(round(1.0 / max(1e-4, self.config.dt))),
                },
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
                "latch_dwell": self._dwell_duration,
                "ior_retries": self._ior_retries,
                "event_switches": self._event_switches,
            },
            "b5": {
                "buffer_len": len(self._b5_buffer),
                "archive_len": len(self._b5_archive),
                "swr_bursts": self._swr_bursts,
                "ltm_len": len(self._b5_ltm),
                "ltm_recall_hits": self._ltm_recall_hits,
                "last_ltm_bonus": self._last_ltm_bonus,
            },
            **(
                {"b6": self._b6.inspect()}
                if self._b6 is not None
                else {}
            ),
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
        self._last_stored_gain = 0.0
        if absorbed > 0.0:
            self._total_absorbed += absorbed
            self._neuropod_events += 1
            neuropod_credit = absorbed
            self._consume_refract = 0.42
            room_fast = 1.0 - self._e_fast
            to_fast = min(room_fast, absorbed)
            self._e_fast += to_fast
            overflow = absorbed - to_fast
            stored_slow = 0.0
            if overflow > 0.0:
                prev_slow = self._e_slow
                self._e_slow = _clamp(self._e_slow + 0.25 * overflow, 0.0, 1.0)
                stored_slow = self._e_slow - prev_slow
            self._last_stored_gain = to_fast + stored_slow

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
        if self._plasticity_frozen:
            if self._b6 is not None:
                self._b6.on_nrem_sleep()
            return
        if self._b6 is not None:
            self._b6.on_nrem_sleep()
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

        if self._is_v20 and self._b5_ltm:
            # Interleaved NREM consolidation across persistent B5_LTM (anti-catastrophic forgetting)
            n_ltm = len(self._b5_ltm)
            step_k = max(1, n_ltm // 12)
            replayed = 0
            for idx in range(0, n_ltm, step_k):
                if replayed >= 12:
                    break
                ep = self._b5_ltm[idx]
                phi_e = ep["phi"]
                psi_e = ep["psi_val"]
                mode_e = ep["mode"]
                w_e = ep["val_gain"]
                v_est = self._predict_value(psi_e)
                v_err = _clamp(w_e - v_est, -0.4, 1.0)
                if v_err > 0.0:
                    for k in range(self._d_val):
                        self._w_val[k] += 0.025 * v_err * psi_e[k]
                    lr_l = 0.032 * v_err
                    for d in range(self._d_phi):
                        if phi_e[d] != 0.0:
                            self._w_d1[mode_e][d] += lr_l * phi_e[d]
                self._slot_utility[mode_e] = min(
                    1.5, self._slot_utility[mode_e] + 0.02 * w_e
                )
                replayed += 1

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
            if self._is_v20:
                shy_g = 1.0 - 0.012 * shy_frac
                for j in range(self._n_slots):
                    gm = self._g_ref[j]
                    for p in range(self._p):
                        for d in range(self._d_ref):
                            gm[p][d] *= shy_g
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
                if self._is_v20:
                    self._g_ref[weakest] = [[0.0] * self._d_ref for _ in range(self._p)]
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
        if self._plasticity_frozen:
            return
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
                        if self._is_v20:
                            ga = self._g_ref[a]
                            gb = self._g_ref[b]
                            self._g_ref[weak] = [
                                [0.45 * (ga[p][d] + gb[p][d]) for d in range(self._d_ref)]
                                for p in range(self._p)
                            ]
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

    def _nlms_update(
        self,
        w_mat: List[List[float]],
        x_in: List[float],
        y_obs: List[float],
        lr: float,
        eps: float = 0.25,
    ) -> float:
        """Strictly local Normalized LMS (Widrow-Hoff) forward-model update (zero covariance matrix P)."""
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

        x_pow = eps
        for i in range(m):
            x_pow += x_in[i] * x_in[i]
        step = lr / x_pow
        for i in range(m):
            gx = step * x_in[i]
            for o in range(out_dim):
                w_mat[i][o] = _clamp(w_mat[i][o] + gx * err[o], -4.0, 4.0)
        return math.sqrt(err_sq / float(out_dim))

    def _step_b1_sensorimotor_update(
        self, dt: float, sensors: List[float], proprio: List[float], pain: float = 0.0
    ) -> None:
        if not self._s_initialized:
            self._s_fast = sensors[:]
            self._s_prev = sensors[:]
            self._s_base = sensors[:]
            if self._is_v20:
                self._s_mem_med = sensors[:]
                self._s_mem_slow = sensors[:]
                self._s_delta_mem = [0.0] * self._k
            self._s_initialized = True

        a_fast = 1.0 - math.exp(-dt / 0.07)
        a_base = 1.0 - math.exp(-dt / 2.20)
        a_med = (1.0 - math.exp(-dt / 2.0)) if self._is_v20 else 0.0
        a_slow = (1.0 - math.exp(-dt / 10.0)) if self._is_v20 else 0.0
        delta_s = [0.0] * self._k
        for k in range(self._k):
            prev = self._s_fast[k]
            self._s_fast[k] = prev + (sensors[k] - prev) * a_fast
            self._s_base[k] += (self._s_fast[k] - self._s_base[k]) * a_base
            self._ds[k] = math.tanh(8.0 * (self._s_fast[k] - self._s_base[k]))
            delta_s[k] = _clamp((self._s_fast[k] - prev) / max(dt, 1e-3), -3.0, 3.0)
            if self._is_v20:
                self._s_mem_med[k] += (self._s_fast[k] - self._s_mem_med[k]) * a_med
                self._s_mem_slow[k] += (self._s_fast[k] - self._s_mem_slow[k]) * a_slow
                self._s_delta_mem[k] = math.tanh(
                    4.0 * (self._s_fast[k] - self._s_mem_med[k])
                )
        self._s_prev = sensors[:]

        u_norm2 = sum(u * u for u in self._u_prev)
        recoil_block = self._is_v11 and self._recoil_timer > 0.0
        if u_norm2 > 1e-4 and pain < 0.05 and not recoil_block:
            if self._plasticity_frozen:
                err_m = 0.0
                for o in range(self._p):
                    pred = 0.0
                    for i in range(self._m):
                        pred += self._w_mot[i][o] * self._u_prev[i]
                    e = proprio[o] - pred
                    err_m += e * e
                self._e_m = math.sqrt(err_m / float(self._p))
                err_s = 0.0
                for o in range(self._k):
                    pred = 0.0
                    for i in range(self._m):
                        pred += self._w_sens[i][o] * self._u_prev[i]
                    e = delta_s[o] - pred
                    err_s += e * e
                self._e_s = math.sqrt(err_s / float(self._k))
            elif self._use_nlms_b1:
                # Local 2-tick sustained-surprise-gated analog NLMS (zero M x M covariance matrix P!)
                err_sq = 0.0
                for o in range(self._p):
                    pred = 0.0
                    for i in range(self._m):
                        pred += self._w_mot[i][o] * self._u_prev[i]
                    e = proprio[o] - pred
                    err_sq += e * e
                e_m_pre = math.sqrt(err_sq / float(self._p))
                sustained_err = (e_m_pre >= 0.40) and (self._e_m >= 0.36)
                if self._mot_conf <= 0.95:
                    lr_mot = 0.028
                elif sustained_err:
                    lr_mot = 0.018
                else:
                    lr_mot = 0.002
                self._e_m = self._nlms_update(self._w_mot, self._u_prev, proprio, lr=lr_mot)
                self._e_s = self._nlms_update(self._w_sens, self._u_prev, delta_s, lr=0.025)
            elif self._is_v11 and self._mot_conf > 0.95:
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
                self._e_s = self._rls_update(
                    self._w_sens, self._p_sens, self._u_prev, delta_s, lam=0.992
                )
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

    def _build_reflex_features(self, proprio: List[float]) -> List[float]:
        """v2.0 zero-mean continuous B1 sensory-error feature vector psi_t (strictly embodiment-agnostic)."""
        psi: List[float] = []
        for k in range(self._k):
            psi.append(self._ds[k])
        for i, j in self._pairs:
            ai = abs(self._s_fast[i])
            aj = abs(self._s_fast[j])
            denom = ai + aj + 0.012
            contrast = math.tanh(18.0 * (self._s_fast[i] - self._s_fast[j]) / denom)
            gate_d = ai + aj + 0.02
            coact = (4.0 * ai * aj) / (gate_d * gate_d)
            psi.append(contrast * coact)
        for k in range(self._k):
            psi.append(self._s_delta_mem[k])
        n2 = sum(v * v for v in psi)
        if n2 > 4.0:
            sc = 2.0 / math.sqrt(n2)
            psi = [v * sc for v in psi]
        return psi

    def _eval_v20_mode_base(
        self, mode_idx: int, psi_ref: List[float], b_override: Optional[List[float]] = None
    ) -> List[float]:
        """Evaluate bounded residual B1 reflex g_m(psi) = 0.95*tanh(1.25*b + 0.65*tanh(G_m*psi))."""
        bm = b_override if b_override is not None else self._slot_targets[mode_idx]
        gm = self._g_ref[mode_idx]
        out = [0.0] * self._p
        for p in range(self._p):
            ref_raw = 0.0
            row_m = gm[p]
            for d in range(self._d_ref):
                ref_raw += row_m[d] * psi_ref[d]
            out[p] = 0.95 * math.tanh(1.25 * bm[p] + 0.65 * math.tanh(ref_raw))
        return out

    def _cap_g_ref(self, mode_idx: int) -> None:
        """Turrigiano Frobenius norm cap on per-mode B1 gain matrix G_m (||G_m||_F <= 1.15)."""
        gm = self._g_ref[mode_idx]
        sq = 0.0
        for p in range(self._p):
            row = gm[p]
            for d in range(self._d_ref):
                sq += row[d] * row[d]
        fn = math.sqrt(sq)
        if fn > 1.15:
            sc = 1.15 / fn
            for p in range(self._p):
                row = gm[p]
                for d in range(self._d_ref):
                    row[d] *= sc

    def _v20_reflex_maturity(self, mode_idx: int) -> float:
        """Return [0, 1] maturity of active mode's continuous B1 reflex G_m for latch gating."""
        msq = 0.0
        gm = self._g_ref[mode_idx]
        for p in range(self._p):
            rm = gm[p]
            for d in range(self._d_ref):
                msq += rm[d] * rm[d]
        return _clamp(math.sqrt(msq) / 0.85, 0.0, 1.0)

    def _step_v20_b1_continuous_reflex(self, dt: float) -> None:
        """v2.0 60 Hz continuous B1 reflex execution + smooth Ornstein-Uhlenbeck tremor."""
        sigma_xi = _clamp(
            0.025 + 0.18 * self._ne * (1.0 - 0.60 * self._policy_conf), 0.025, 0.22
        )
        self._last_ou_sigma = sigma_xi
        a_ou = math.exp(-dt / 0.20)
        s_ou = sigma_xi * math.sqrt(max(0.0, 1.0 - a_ou * a_ou))
        for p in range(self._p):
            self._ou_xi[p] = a_ou * self._ou_xi[p] + s_ou * self._rng.gaussian()

        g_base = self._eval_v20_mode_base(
            self._active_slot, self._psi_ref_now, self._b_blend
        )
        self._wtm_target = [
            _clamp(g_base[p] + self._ou_xi[p], -0.95, 0.95) for p in range(self._p)
        ]

        if self._recoil_timer <= 0.0:
            for p in range(self._p):
                self._ou_xi_acc[p] += self._ou_xi[p]
            for d in range(self._d_ref):
                self._ou_psi_acc[d] += self._psi_ref_now[d]
            self._ou_acc_n += 1

    def _reblend_b6_g_eff(self) -> None:
        """Recompute pre-blended P x D_ref spinal feedback matrix G_eff from active top-3 weights."""
        g_eff = self._b6_g_eff
        d_ref = self._d_ref
        for p in range(self._p):
            row = g_eff[p]
            for d in range(d_ref):
                row[d] = 0.0
        for idx, w in self._b6_ref_weights:
            gm = self._g_ref[idx]
            for p in range(self._p):
                row = g_eff[p]
                src = gm[p]
                for d in range(d_ref):
                    row[d] += w * src[d]

    def _refresh_b6_spinal_reflex_blend(self, g_ctx: List[float]) -> None:
        """Gate B1 per-mode MOSAIC gain matrices softly by Block 6's continuous intention vector."""
        if self._b6_prev_target is not None:
            jump_sq = 0.0
            for p in range(self._p):
                df = g_ctx[p] - self._b6_prev_target[p]
                jump_sq += df * df
            if jump_sq > 0.42:
                for p in range(self._p):
                    eg_row = self._b6_e_g[p]
                    for d in range(self._d_ref):
                        eg_row[d] *= 0.30
        self._b6_prev_target = g_ctx[:]

        g_norm = math.sqrt(sum(v * v for v in g_ctx))
        if g_norm < 1e-4:
            self._b6_ref_weights = [(0, 1.0)]
            self._reblend_b6_g_eff()
            return

        scored: List[Tuple[float, int]] = []
        for j in range(self._n_slots):
            bj = self._slot_targets[j]
            dot = 0.0
            bn2 = 0.0
            for p in range(self._p):
                dot += g_ctx[p] * bj[p]
                bn2 += bj[p] * bj[p]
            cos_sim = dot / (g_norm * math.sqrt(max(bn2, 1e-8)))
            scored.append((cos_sim, j))
        scored.sort(key=lambda pair: (-pair[0], pair[1]))
        top3 = scored[:3]
        m_sc = top3[0][0]
        ws = [math.exp(_clamp(5.0 * (sc - m_sc), -10.0, 0.0)) for sc, _ in top3]
        w_sum = max(sum(ws), 1e-8)
        self._b6_ref_weights = [(j, w / w_sum) for w, (_, j) in zip(ws, top3)]
        self._reblend_b6_g_eff()

    def _update_b6_spinal_reflex_weights(
        self, da_signal: float, lr_base: float = 0.030
    ) -> None:
        """Local 3-factor update to cortically-gated B1 MOSAIC gain matrices (zero backprop)."""
        s_sign = 1.0 if da_signal > 0.0 else 0.55
        lr_eff = lr_base * self._ach * s_sign * da_signal
        d_ref = self._d_ref
        for idx, w in self._b6_ref_weights:
            lr_j = lr_eff * w
            gm = self._g_ref[idx]
            for p in range(self._p):
                row = gm[p]
                eg_row = self._b6_e_g[p]
                for d in range(d_ref):
                    row[d] = _clamp(0.9997 * row[d] + lr_j * eg_row[d], -1.5, 1.5)
            self._cap_g_ref(idx)
        self._reblend_b6_g_eff()

    def _step_b6_spinal_reflex_60hz(self, dt: float, pain: float) -> None:
        """Execute 60 Hz zero-mean B1 residual stabilizer underneath 5.5 Hz Block 6 setpoint."""
        assert self._b6_target is not None
        if self._plasticity_frozen:
            sigma_f = 0.0
            self._last_ou_sigma = 0.0
            for p in range(self._p):
                self._ou_xi[p] = 0.0
        else:
            sigma_f = _clamp(
                0.020 + 0.055 * self._ne * (1.0 - 0.65 * self._policy_conf), 0.020, 0.075
            )
            self._last_ou_sigma = sigma_f
            a_ou = math.exp(-dt / 0.10)
            s_ou = sigma_f * math.sqrt(max(0.0, 1.0 - a_ou * a_ou))
            for p in range(self._p):
                self._ou_xi[p] = a_ou * self._ou_xi[p] + s_ou * self._rng.gaussian()

        psi = self._psi_ref_now
        g_eff = self._b6_g_eff
        d_ref = self._d_ref
        ref_gate = 1.0
        if self._is_v32:
            g_norm = math.sqrt(sum(v * v for v in self._b6_target))
            ref_gate = min(1.0, g_norm / 0.20)
        g_cmd = [0.0] * self._p
        for p in range(self._p):
            row = g_eff[p]
            raw = 0.0
            for d in range(d_ref):
                raw += row[d] * psi[d]
            delta_ref = 0.42 * ref_gate * math.tanh(raw)
            g_cmd[p] = _clamp(self._b6_target[p] + delta_ref + self._ou_xi[p] * (0.45 + 0.55 * ref_gate), -0.95, 0.95)
        self._wtm_target = g_cmd

        if (not self._plasticity_frozen) and self._recoil_timer <= 0.0:
            lam_f = math.exp(-dt / 0.14)
            inv_sig = 1.0 / max(0.03, sigma_f)
            for p in range(self._p):
                z_p = _clamp(self._ou_xi[p] * inv_sig, -2.5, 2.5)
                eg_row = self._b6_e_g[p]
                for d in range(d_ref):
                    eg_row[d] = lam_f * eg_row[d] + z_p * psi[d]

        # Golgi tendon organ Ib 60 Hz autogenic pain-limiting reflex
        if (not self._plasticity_frozen) and pain > 0.01:
            self._update_b6_spinal_reflex_weights(-0.22 * pain, lr_base=0.045)

    def _build_ltm_key(self, proprio: List[float]) -> List[float]:
        """Compact L2-normalized key [s_fast, s_mem_med, proprio] for B5_LTM episodic lookup."""
        vec: List[float] = []
        for k in range(self._k):
            vec.append(math.tanh(2.4 * self._s_fast[k]))
        for k in range(self._k):
            vec.append(0.75 * math.tanh(2.4 * self._s_mem_med[k]))
        for p in range(self._p):
            vec.append(0.45 * math.tanh(1.2 * proprio[p]))
        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 1e-6:
            inv = 1.0 / norm
            vec = [v * inv for v in vec]
        return vec

    def _query_b5_ltm(self, key: List[float], prev_mode: int) -> List[float]:
        """High-precision cosine recall (>0.82) from persistent B5_LTM into B4 mode scores."""
        bonus = [0.0] * self._n_slots
        self._last_ltm_matched_eps = []
        if not self._b5_ltm:
            self._last_ltm_bonus = 0.0
            return bonus
        n_key = len(key)
        max_b = 0.0
        matched_eps: List[Dict[str, Any]] = []
        for ep in self._b5_ltm:
            ek = ep["key"]
            dot = 0.0
            for i in range(n_key):
                dot += key[i] * ek[i]
            if dot > 0.84:
                sim = (dot - 0.84) / 0.16
                seq_mult = 1.25 if ep["prev_mode"] == prev_mode else 1.0
                contrib = 0.30 * sim * sim * ep["val_gain"] * ep["strength"] * seq_mult
                m_id = ep["mode"]
                if contrib > bonus[m_id]:
                    bonus[m_id] = contrib
                if bonus[m_id] > max_b:
                    max_b = bonus[m_id]
                if contrib > 0.05:
                    matched_eps.append(ep)
        for j in range(self._n_slots):
            if bonus[j] > 0.32:
                bonus[j] = 0.32
        if matched_eps and max_b > 0.05:
            self._ltm_recall_hits += 1
            self._last_ltm_matched_eps = matched_eps
        self._last_ltm_bonus = min(0.32, max_b)
        return bonus

    def _destabilize_recalled_ltm(self, failed_mode: int) -> None:
        """Reconsolidation extinction: weaken recalled B5_LTM episodes that triggered active failure."""
        if not self._last_ltm_matched_eps:
            return
        changed = False
        for ep in self._last_ltm_matched_eps:
            if ep["mode"] == failed_mode:
                ep["strength"] *= 0.75
                changed = True
        if changed:
            self._b5_ltm = [ep for ep in self._b5_ltm if ep["strength"] >= 0.12]
        self._last_ltm_matched_eps = []

    def _reconsolidate_active_ltm(
        self,
        active_mode: int,
        had_credit: bool,
        step_pain: float,
        da_act: float,
        dv_potential: float,
    ) -> None:
        """Nader-Pedreira labile reconsolidation: reinforce productive recalls, extinguish stagnant/stale ones."""
        if not self._last_ltm_matched_eps:
            return
        changed = False
        if had_credit or da_act > 0.14:
            for ep in self._last_ltm_matched_eps:
                if ep["mode"] == active_mode:
                    ep["strength"] = min(1.5, ep["strength"] + 0.03)
            if had_credit:
                self._last_ltm_matched_eps = []
            return
        stagnated = self._stagnation_time > 1.5 and dv_potential <= 0.001
        if step_pain > 0.08 or da_act < -0.14 or stagnated:
            for ep in self._last_ltm_matched_eps:
                if ep["mode"] == active_mode:
                    ep["strength"] *= 0.84
                    changed = True
            if changed:
                self._b5_ltm = [ep for ep in self._b5_ltm if ep["strength"] >= 0.12]
                self._last_ltm_matched_eps = [
                    ep for ep in self._last_ltm_matched_eps if ep["strength"] >= 0.12
                ]

    def _store_b5_ltm_episode(
        self,
        key: List[float],
        mode: int,
        prev_mode: int,
        val_gain: float,
        phi: List[float],
        psi_val: List[float],
    ) -> None:
        """Merge or insert a consolidated episodic waypoint into persistent B5_LTM."""
        n_key = len(key)
        for ep in self._b5_ltm:
            if ep["mode"] == mode:
                ek = ep["key"]
                dot = 0.0
                for i in range(n_key):
                    dot += key[i] * ek[i]
                if dot > 0.96:
                    ep["val_gain"] = max(ep["val_gain"], 0.85 * ep["val_gain"] + 0.15 * val_gain)
                    ep["strength"] = min(1.5, ep["strength"] + 0.12)
                    ep["prev_mode"] = prev_mode
                    return
        if len(self._b5_ltm) >= self._ltm_capacity:
            weak_idx = 0
            weak_sc = 1e9
            for idx, ep in enumerate(self._b5_ltm):
                sc = ep["strength"] * ep["val_gain"]
                if sc < weak_sc:
                    weak_sc = sc
                    weak_idx = idx
            self._b5_ltm.pop(weak_idx)
        self._b5_ltm.append(
            {
                "key": key[:],
                "mode": mode,
                "prev_mode": prev_mode,
                "val_gain": _clamp(val_gain, 0.1, 1.5),
                "strength": 1.0,
                "phi": phi[:],
                "psi_val": psi_val[:],
            }
        )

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
                gate_d = ai + aj + 0.02
                coact = (4.0 * ai * aj) / (gate_d * gate_d)
                contrast *= coact
            z.append(1.25 * contrast * trn_gain)
        for p in range(self._p):
            z.append(0.18 * math.tanh(1.2 * proprio[p]))
        z.append(math.tanh(3.0 * self._pain_ema))
        if self._is_v11:
            z.append(0.55 * math.tanh(3.0 * (self._h_star - self._e_fast)))
            z.append(0.35 * math.tanh(2.0 * (self._e_slow - 0.5)))
            z.append(0.35 * math.tanh(1.5 * (self._m_scarcity - 1.0)))
        if self._is_v20:
            rec_scale = 0.22 / math.sqrt(max(1.0, float(self._n_slots) / 8.0))
            for k in range(self._k):
                z.append(0.30 * math.tanh(2.2 * self._s_mem_med[k]) * trn_gain)
            for k in range(self._k):
                z.append(0.18 * math.tanh(2.2 * self._s_mem_slow[k]) * trn_gain)
            for k in range(self._k):
                z.append(0.38 * self._s_delta_mem[k] * trn_gain)
            for j in range(self._n_slots):
                z.append(rec_scale * self._mode_recency[j])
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
            kept: List[Any] = []
            if self._is_v20:
                for entry in self._b5_buffer:
                    nt = entry[3] * tag_decay
                    if nt > 0.03:
                        kept.append(
                            (
                                entry[0],
                                entry[1],
                                entry[2],
                                nt,
                                entry[4],
                                entry[5],
                                entry[6],
                                entry[7],
                                entry[8],
                            )
                        )
            else:
                for phi_e, psi_e, slot_e, tag_e, bnd_e in self._b5_buffer:
                    nt = tag_e * tag_decay
                    if nt > 0.03:
                        kept.append((phi_e, psi_e, slot_e, nt, bnd_e))
            self._b5_buffer = kept

        # Trigger immediate awake reverse-order SWR replay on verified breakthrough (e17 -> e23)
        if neuropod_credit > 0.02 and (self._time - self._last_swr_time) > 0.20:
            if len(self._b5_buffer) >= self._b5_capacity:
                self._b5_buffer.pop(0)
            if self._is_v20:
                self._b5_buffer.append(
                    (
                        self._phi_sel_prev[:],
                        self._psi_val_sel_prev[:],
                        self._active_slot,
                        1.0,
                        False,
                        self._psi_ref_now[:],
                        self._wtm_target[:],
                        self._build_ltm_key(proprio),
                        self._prev_slot,
                    )
                )
            else:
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
            if self._is_v20:
                for p in range(self._p):
                    self._e_ref_b[p] = 0.0
                    for d in range(self._d_ref):
                        self._e_ref_g[p][d] = 0.0
            self._b5_buffer = []
            self._dv_bar = 0.0

        self._selection_accum += dt
        if self._selection_accum < self._selection_dt and not (
            hard_boundary and not self._is_v20
        ):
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

        if self._is_v20 and self._last_ltm_matched_eps:
            self._reconsolidate_active_ltm(
                self._active_slot, had_credit, step_pain, da_act, dv_potential
            )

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

        # v2.0 Pillar 1: score-normalized OU-perturbation eligibility trace (per-mode G_m)
        if self._is_v20:
            lam_ref = math.exp(-step_dt / 0.20)
            if self._ou_acc_n > 0 and not in_refract:
                inv_n = 1.0 / float(self._ou_acc_n)
                inv_sig = 1.0 / max(0.06, self._last_ou_sigma)
                z_xi = [
                    _clamp(self._ou_xi_acc[p] * inv_n * inv_sig, -2.5, 2.5)
                    for p in range(self._p)
                ]
                psi_bar = [self._ou_psi_acc[d] * inv_n for d in range(self._d_ref)]
                for p in range(self._p):
                    xp = z_xi[p]
                    self._e_ref_b[p] = lam_ref * self._e_ref_b[p] + xp
                    row_em = self._e_ref_g[p]
                    for d in range(self._d_ref):
                        row_em[d] = lam_ref * row_em[d] + xp * psi_bar[d]
            else:
                for p in range(self._p):
                    self._e_ref_b[p] *= 0.25
                    row_em = self._e_ref_g[p]
                    for d in range(self._d_ref):
                        row_em[d] *= 0.25
            for p in range(self._p):
                self._ou_xi_acc[p] = 0.0
            for d in range(self._d_ref):
                self._ou_psi_acc[d] = 0.0
            self._ou_acc_n = 0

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

            # v2.0 Pillar 1 online 3-factor continuous per-mode B1 reflex gain-field update (G_m)
            if self._is_v20 and abs(da_act) > 0.02:
                sign_sc = 1.0 if da_act > 0.0 else 0.35
                lr_g = 0.045 * self._ach * sign_sc
                lr_b = 0.010 * consolidation * self._ach * sign_sc
                act_m = self._active_slot
                gm = self._g_ref[act_m]
                bm = self._slot_targets[act_m]
                for p in range(self._p):
                    row_gm = gm[p]
                    row_em = self._e_ref_g[p]
                    for d in range(self._d_ref):
                        dgm = lr_g * da_act * row_em[d]
                        row_gm[d] = _clamp(row_gm[d] * 0.9997 + dgm, -1.5, 1.5)
                        burn += 0.12 * abs(dgm)
                cand_b = [
                    _clamp(bm[p] + lr_b * da_act * self._e_ref_b[p], -0.92, 0.92)
                    for p in range(self._p)
                ]
                if act_m < 2 * self._p:
                    b0 = self._slot_init_targets[act_m]
                    dr = math.sqrt(sum((cand_b[p] - b0[p]) ** 2 for p in range(self._p)))
                    if dr > 0.30:
                        sc_a = 0.30 / dr
                        cand_b = [
                            _clamp(b0[p] + (cand_b[p] - b0[p]) * sc_a, -0.92, 0.92)
                            for p in range(self._p)
                        ]
                for p in range(self._p):
                    bm[p] = cand_b[p]
                self._cap_g_ref(act_m)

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
                if da_act > 0.18 and not self._is_v20:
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
            if self._is_v20:
                self._b5_buffer.append(
                    (
                        self._phi_now[:],
                        self._psi_val_now[:],
                        self._active_slot,
                        1.0,
                        hard_boundary or step_pain > 0.08,
                        self._psi_ref_now[:],
                        self._wtm_target[:],
                        self._build_ltm_key(proprio),
                        self._prev_slot,
                    )
                )
            else:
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

        q_spread = max(0.0, q_max - q_min)
        self._policy_conf = _clamp(q_spread / 0.85, 0.0, 1.0)
        exploit_gate = self._policy_conf * (1.0 - 0.65 * self._ne)

        if self._is_v20:
            # v2.0 Pillar 3: U-shaped dwell — long Levy exploration when lost (0.88s), crisp tracking latched by mature B1 reflex (0.50s)!
            g_mat = self._v20_reflex_maturity(self._active_slot)
            target_dwell = (1.0 - exploit_gate) * 0.88 + exploit_gate * (0.16 + 0.34 * g_mat)
            self._dwell_duration = _clamp(target_dwell, 0.16, 0.92)
            self._dwell_timer += step_dt

            # Two-tier Pillar 3 interrupt:
            # 1) Mild suboptimal drift -> clean course re-evaluation (no IOR ban!)
            # 2) Pain (post-recoil) or 3-tick persistent deterioration -> IOR meta-skill retry + LTM extinction
            active_loss = (
                not in_refract
                and dv_potential < -0.008
                and da_act < -0.35
            )
            if active_loss:
                self._neg_streak += 1
            else:
                self._neg_streak = 0

            max_ev = 0.0
            for k in range(self._k):
                av = abs(self._s_delta_mem[k])
                if av > max_ev:
                    max_ev = av
            pain_interrupt = (hard_boundary or step_pain > 0.08) and self._dwell_timer >= 0.14
            course_correct = (
                not in_refract
                and da_act < -0.10
                and self._dwell_timer >= 0.14
            )
            sensory_event = (
                max_ev > 0.50
                and self._dwell_timer >= 0.20
                and self._event_cooldown <= 0.0
            )
            stn_sustained = not in_refract and self._neg_streak >= 6
            need_select = (
                pain_interrupt
                or course_correct
                or sensory_event
                or stn_sustained
                or self._dwell_timer >= self._dwell_duration
            )
            if need_select:
                pain_ior = pain_interrupt and self._mode_ior[self._active_slot] < 0.25
                if pain_ior or stn_sustained:
                    self._mode_ior[self._active_slot] = min(
                        1.0,
                        self._mode_ior[self._active_slot]
                        + (0.30 if pain_ior else 0.20),
                    )
                    self._ior_retries += 1
                    self._destabilize_recalled_ltm(self._active_slot)
                if sensory_event:
                    self._event_cooldown = 0.45
                    self._event_switches += 1
                self._dwell_timer = 0.0
                if pain_interrupt or stn_sustained:
                    self._neg_streak = 0

                ltm_key = self._build_ltm_key(proprio)
                ltm_bonus = self._query_b5_ltm(ltm_key, self._prev_slot)
                progress_hyst = (
                    0.18 * (1.0 - self._slot_fatigue[self._active_slot])
                    if (
                        dv_potential > 0.001
                        and not pain_interrupt
                        and not course_correct
                        and not stn_sustained
                    )
                    else 0.0
                )
                q_norm = [
                    (q_raw[j] - q_mean) / q_scale
                    + ltm_bonus[j]
                    - 0.72 * self._slot_fatigue[j]
                    - 0.60 * self._mode_ior[j]
                    + (progress_hyst if j == self._active_slot else 0.0)
                    for j in range(self._n_slots)
                ]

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

                dim_scale = math.sqrt(
                    math.log(12.0) / math.log(max(4.0, float(self._n_slots)))
                )
                noise_std = (
                    0.02 + (0.85 - 0.74 * exploit_gate) * self._ne
                ) * dim_scale
                best_slot = 0
                best_score = -1e9
                scored_v2: List[Tuple[float, int]] = []
                for j in range(self._n_slots):
                    sc = q_norm[j] + self._rng.gaussian() * noise_std
                    scored_v2.append((sc, j))
                    if sc > best_score:
                        best_score = sc
                        best_slot = j

                if best_slot != self._active_slot:
                    self._prev_slot = self._active_slot
                    self._slot_switches += 1
                    for p in range(self._p):
                        self._e_ref_b[p] *= 0.20
                        for d in range(self._d_ref):
                            self._e_ref_g[p][d] *= 0.20
                self._active_slot = best_slot
                self._slot_uses[best_slot] += 1
                self._slot_recent_use[best_slot] = min(
                    2.0, self._slot_recent_use[best_slot] + 0.04
                )
                self._last_noise_std = noise_std
                self._last_q_margin = max(0.0, top1_q - top2_q)
                self._last_noise_flipped = best_slot != det_best

                # MOSAIC soft responsibility blending of top-3 mode biases when confident
                if self._policy_conf > 0.18 and self._ne < 0.62:
                    scored_v2.sort(key=lambda pair: pair[0], reverse=True)
                    top3 = scored_v2[:3]
                    beta = 4.0 + 5.0 * self._policy_conf
                    m_sc = top3[0][0]
                    ws = [
                        math.exp(_clamp(beta * (sc - m_sc), -10.0, 0.0))
                        for sc, _ in top3
                    ]
                    w_sum = sum(ws)
                    blended = [0.0] * self._p
                    for weight, (_, slot_j) in zip(ws, top3):
                        wn = weight / max(w_sum, 1e-8)
                        gj = self._slot_targets[slot_j]
                        for p in range(self._p):
                            blended[p] += wn * gj[p]
                    self._b_blend = [_clamp(v, -0.92, 0.92) for v in blended]
                else:
                    self._b_blend = self._slot_targets[best_slot][:]
            return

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
        ltm_candidates: List[Tuple[List[float], int, int, float, List[float], List[float]]] = []
        burn = 0.0

        for idx in range(n - 1, start - 1, -1):
            entry = self._b5_buffer[idx]
            phi_e, psi_e, slot_e, tag_e, bnd_e = entry[0], entry[1], entry[2], entry[3], entry[4]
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

                # v2.0: gentle SWR consolidation of winning continuous per-mode B1 reflex trajectory G_m
                if self._is_v20:
                    psi_ref_e = entry[5]
                    g_exec_e = entry[6]
                    g_pred = self._eval_v20_mode_base(slot_e, psi_ref_e)
                    lr_rg = 0.040 * pos_rpe
                    lr_rb = 0.010 * pos_rpe
                    gm = self._g_ref[slot_e]
                    bm = self._slot_targets[slot_e]
                    for p in range(self._p):
                        ep_g = g_exec_e[p] - g_pred[p]
                        row_gm = gm[p]
                        for d in range(self._d_ref):
                            row_gm[d] = _clamp(row_gm[d] + lr_rg * ep_g * psi_ref_e[d], -1.5, 1.5)
                        bm[p] = _clamp(bm[p] + lr_rb * ep_g, -0.92, 0.92)
                    if slot_e < 2 * self._p:
                        b0 = self._slot_init_targets[slot_e]
                        dr = math.sqrt(sum((bm[p] - b0[p]) ** 2 for p in range(self._p)))
                        if dr > 0.30:
                            sc_a = 0.30 / dr
                            for p in range(self._p):
                                bm[p] = _clamp(b0[p] + (bm[p] - b0[p]) * sc_a, -0.92, 0.92)
                    self._cap_g_ref(slot_e)

            self._slot_utility[slot_e] = min(
                1.5, self._slot_utility[slot_e] + 0.08 * eff
            )
            if len(archived_ep) < 16:
                archived_ep.append((phi_e[:], psi_e[:], slot_e, min(1.0, eff)))
            if self._is_v20 and eff > 0.18:
                ltm_candidates.append(
                    (entry[7], slot_e, entry[8], min(1.5, eff), phi_e, psi_e)
                )

            target_val *= gamma_swr
            if bnd_e:
                target_val *= 0.25

        if archived_ep:
            if len(self._b5_archive) >= 8:
                self._b5_archive.pop(0)
            self._b5_archive.append(archived_ep)

        if self._is_v20 and ltm_candidates:
            nc = len(ltm_candidates)
            picks = sorted(set([0, nc // 3, (2 * nc) // 3, nc - 1]))
            for pidx in picks:
                key_c, mode_c, prev_c, val_c, phi_c, psi_c = ltm_candidates[pidx]
                self._store_b5_ltm_episode(key_c, mode_c, prev_c, val_c, phi_c, psi_c)

        self._plasticity_burn_step += min(burn, 2.0)
        self._apply_homeostatic_scaling()

    def _apply_homeostatic_scaling(self) -> None:
        """Turrigiano homeostatic synaptic scaling capping weight norms smoothly."""
        v_norm = math.sqrt(sum(v * v for v in self._w_val))
        if v_norm > 2.2:
            s = 2.2 / v_norm
            for k in range(self._d_val):
                self._w_val[k] *= s

        max_n1 = 2.8 if self._is_v20 else 2.4
        max_n2 = 1.90 if self._is_v12 else 2.4
        max_nnet = 3.0 if self._is_v20 else 2.6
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
            if n1 > max_n1:
                s = max_n1 / n1
                for d in range(self._d_phi):
                    self._w_d1[j][d] *= s
                n1 = max_n1
            n2 = math.sqrt(s2)
            if n2 > max_n2:
                s = max_n2 / n2
                for d in range(self._d_phi):
                    self._w_d2[j][d] *= s
            n_net = math.sqrt(s_net)
            if n_net > max_nnet:
                s = max_nnet / n_net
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
        if self._use_rc_actuation:
            # Analog negative-feedback RC relaxation loop solving (W_mot W_mot^T + rho I) u = W_mot g_target
            # Strictly local per-actuator shunting conductance c_i = rho + ||W_mot[i,:]||^2 (ZERO matrix inversion!)
            u_rc = self._u_rc
            g_hat = [0.0] * self._p
            for i in range(self._m):
                ui = u_rc[i]
                row = self._w_mot[i]
                for p in range(self._p):
                    g_hat[p] += row[p] * ui
            for _ in range(8):
                for i in range(self._m):
                    row = self._w_mot[i]
                    c_i = rho
                    curr = -rho * u_rc[i]
                    for p in range(self._p):
                        w_ip = row[p]
                        c_i += w_ip * w_ip
                        curr += w_ip * (g_target[p] - g_hat[p])
                    du = 0.72 * curr / c_i
                    u_rc[i] += du
                    for p in range(self._p):
                        g_hat[p] += row[p] * du
            u_goal = u_rc[:]
        else:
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
        cpg_amp = (
            0.0
            if self._plasticity_frozen
            else (
                (1.0 - 0.96 * self._mot_conf) * 0.85
                + (0.20 - 0.17 * self._policy_conf) * self._ne
            )
        )
        u_out = [0.0] * self._m
        for i in range(self._m):
            raw = self._mot_conf * u_goal[i] + cpg_amp * u_cpg[i]
            u_out[i] = _clamp(raw * self._power_ceiling, -1.0, 1.0)
        return u_out

    def export_checkpoint(
        self,
        max_replay: int = 512,
        precision: str = "f64",
        include_opt: bool = True,
    ) -> Dict[str, Any]:
        """Export full embodiment-agnostic organism weights & internal state to a JSON-safe dict."""
        ckpt: Dict[str, Any] = {
            "format": "mvp_full_ckpt_v1",
            "version": self.version,
            "port_config": {
                "num_actuators": self._m,
                "num_sensors": self._k,
                "num_proprio": self._p,
                "dt": float(self.config.dt),
                "seed": int(self.config.seed),
            },
            "rng_state": int(self._rng._state),
            "tick": int(self._tick),
            "time": float(self._time),
            "b0a": {
                "e_fast": float(self._e_fast),
                "e_slow": float(self._e_slow),
                "h_star": float(self._h_star),
                "m_stress": float(self._m_stress),
                "m_scarcity": float(self._m_scarcity),
                "ultradian_phase": float(self._ultradian_phase),
                "power_ceiling": float(self._power_ceiling),
                "total_absorbed": float(self._total_absorbed),
                "neuropod_events": int(self._neuropod_events),
            },
            "b0b": {
                "damage_ema": float(self._damage_ema),
                "strain_ema": float(self._strain_ema),
                "strain_base": float(self._strain_base),
                "sickness": float(self._sickness),
                "sickness_safe_mode": bool(self._sickness_safe_mode),
                "process_s": float(self._process_s),
                "process_c": float(self._process_c),
                "internal_circadian": float(self._internal_circadian),
                "sleep_state": str(self._sleep_state),
                "sleep_timer": float(self._sleep_timer),
                "wake_arousal_timer": float(self._wake_arousal_timer),
                "sleep_cycles": int(self._sleep_cycles),
                "shy_events": int(self._shy_events),
                "pruned_slots_total": int(self._pruned_slots_total),
            },
            "b1": {
                "s_fast": [float(v) for v in self._s_fast],
                "s_prev": [float(v) for v in self._s_prev],
                "s_base": [float(v) for v in self._s_base],
                "ds": [float(v) for v in self._ds],
                "s_initialized": bool(self._s_initialized),
                "s_mem_med": [float(v) for v in self._s_mem_med],
                "s_mem_slow": [float(v) for v in self._s_mem_slow],
                "s_delta_mem": [float(v) for v in self._s_delta_mem],
                "cpg_phase": [float(v) for v in self._cpg_phase],
                "u_prev": [float(v) for v in self._u_prev],
                "u_ema": [float(v) for v in self._u_ema],
                "u_rc": [float(v) for v in self._u_rc],
                "w_mot": [[float(v) for v in row] for row in self._w_mot],
                "p_mot": [[float(v) for v in row] for row in self._p_mot],
                "e_m": float(self._e_m),
                "mot_conf": float(self._mot_conf),
                "w_sens": [[float(v) for v in row] for row in self._w_sens],
                "p_sens": [[float(v) for v in row] for row in self._p_sens],
                "e_s": float(self._e_s),
            },
            "b2_b3": {
                "drive_prev": float(self._drive_prev),
                "drive_now": float(self._drive_now),
                "pain_ema": float(self._pain_ema),
                "v_prev": float(self._v_prev),
                "v_now": float(self._v_now),
                "da": float(self._da),
                "ne": float(self._ne),
                "ach": float(self._ach),
                "serotonin": float(self._serotonin),
                "surprise_ema": float(self._surprise_ema),
                "curve_s_gain": float(self._curve_s_gain),
                "curve_w_dip": float(self._curve_w_dip),
            },
            "b4": {
                "w_val": [float(v) for v in self._w_val],
                "slot_targets": [[float(v) for v in row] for row in self._slot_targets],
                "slot_init_targets": [[float(v) for v in row] for row in self._slot_init_targets],
                "wtm_target": [float(v) for v in self._wtm_target],
                "b_blend": [float(v) for v in self._b_blend],
                "w_d1": [[float(v) for v in row] for row in self._w_d1],
                "w_d2": [[float(v) for v in row] for row in self._w_d2],
                "slot_utility": [float(v) for v in self._slot_utility],
                "slot_uses": [int(v) for v in self._slot_uses],
                "slot_recent_use": [float(v) for v in self._slot_recent_use],
                "g_ref": [
                    [[float(v) for v in row] for row in mat] for mat in self._g_ref
                ],
                "b6_g_eff": [[float(v) for v in row] for row in self._b6_g_eff],
                "b6_ref_weights": [[int(idx), float(w)] for idx, w in self._b6_ref_weights],
                "b6_active": bool(self._b6_active),
                "b6_accum": float(self._b6_accum),
                "b6_target": [float(v) for v in self._b6_target] if self._b6_target is not None else None,
                "active_slot": int(self._active_slot),
                "policy_conf": float(self._policy_conf),
                "slot_switches": int(self._slot_switches),
            },
            "b6": (
                self._b6.export_state(
                    max_replay=max_replay, precision=precision, include_opt=include_opt
                )
                if self._b6 is not None
                else None
            ),
        }
        return ckpt

    def load_checkpoint(self, ckpt: Dict[str, Any], reset_episode_clock: bool = False) -> None:
        """Restore organism weights & internal state from export_checkpoint()."""
        if ckpt.get("format") != "mvp_full_ckpt_v1":
            raise ValueError(f"Unsupported checkpoint format: {ckpt.get('format')!r}")
        pc = ckpt["port_config"]
        if (
            int(pc["num_actuators"]) != self._m
            or int(pc["num_sensors"]) != self._k
            or int(pc["num_proprio"]) != self._p
        ):
            raise ValueError("Checkpoint port_config dimensions do not match organism PortConfig")

        self._rng._state = int(ckpt["rng_state"]) & 0xFFFFFFFF
        if not reset_episode_clock:
            self._tick = int(ckpt["tick"])
            self._time = float(ckpt["time"])
        else:
            self._tick = 0
            self._time = 0.0

        b0a = ckpt["b0a"]
        self._e_fast = float(b0a["e_fast"])
        self._e_slow = float(b0a["e_slow"])
        self._h_star = float(b0a["h_star"])
        self._m_stress = float(b0a["m_stress"])
        self._m_scarcity = float(b0a["m_scarcity"])
        self._ultradian_phase = float(b0a["ultradian_phase"])
        self._power_ceiling = float(b0a["power_ceiling"])
        self._total_absorbed = float(b0a["total_absorbed"])
        self._neuropod_events = int(b0a["neuropod_events"])

        b0b = ckpt["b0b"]
        self._damage_ema = float(b0b["damage_ema"])
        self._strain_ema = float(b0b["strain_ema"])
        self._strain_base = float(b0b["strain_base"])
        self._sickness = float(b0b["sickness"])
        self._sickness_safe_mode = bool(b0b["sickness_safe_mode"])
        self._process_s = float(b0b["process_s"])
        self._process_c = float(b0b["process_c"])
        self._internal_circadian = float(b0b["internal_circadian"])
        self._sleep_state = "WAKE" if reset_episode_clock else str(b0b["sleep_state"])
        self._sleep_timer = 0.0 if reset_episode_clock else float(b0b["sleep_timer"])
        self._wake_arousal_timer = float(b0b["wake_arousal_timer"])
        self._sleep_cycles = int(b0b["sleep_cycles"])
        self._shy_events = int(b0b["shy_events"])
        self._pruned_slots_total = int(b0b["pruned_slots_total"])

        b1 = ckpt["b1"]
        self._s_fast = [float(v) for v in b1["s_fast"]]
        self._s_prev = [float(v) for v in b1["s_prev"]]
        self._s_base = [float(v) for v in b1["s_base"]]
        self._ds = [float(v) for v in b1["ds"]]
        self._s_initialized = False if reset_episode_clock else bool(b1["s_initialized"])
        self._s_mem_med = [float(v) for v in b1["s_mem_med"]]
        self._s_mem_slow = [float(v) for v in b1["s_mem_slow"]]
        self._s_delta_mem = [float(v) for v in b1["s_delta_mem"]]
        self._cpg_phase = [float(v) for v in b1["cpg_phase"]]
        self._u_prev = [0.0] * self._m if reset_episode_clock else [float(v) for v in b1["u_prev"]]
        self._u_ema = [0.0] * self._m if reset_episode_clock else [float(v) for v in b1["u_ema"]]
        self._u_rc = (
            [0.0] * self._m
            if (reset_episode_clock or "u_rc" not in b1)
            else [float(v) for v in b1["u_rc"]]
        )
        self._w_mot = [[float(v) for v in row] for row in b1["w_mot"]]
        self._p_mot = [[float(v) for v in row] for row in b1["p_mot"]]
        self._e_m = float(b1["e_m"])
        self._mot_conf = float(b1["mot_conf"])
        self._w_sens = [[float(v) for v in row] for row in b1["w_sens"]]
        self._p_sens = [[float(v) for v in row] for row in b1["p_sens"]]
        self._e_s = float(b1["e_s"])

        b23 = ckpt["b2_b3"]
        self._drive_prev = float(b23["drive_prev"])
        self._drive_now = float(b23["drive_now"])
        self._pain_ema = 0.0 if reset_episode_clock else float(b23["pain_ema"])
        self._recoil_timer = 0.0
        self._v_prev = float(b23["v_prev"])
        self._v_now = float(b23["v_now"])
        self._da = float(b23["da"])
        self._ne = float(b23["ne"])
        self._ach = float(b23["ach"])
        self._serotonin = float(b23["serotonin"])
        self._surprise_ema = float(b23["surprise_ema"])
        self._curve_s_gain = float(b23["curve_s_gain"])
        self._curve_w_dip = float(b23["curve_w_dip"])

        b4 = ckpt["b4"]
        self._w_val = [float(v) for v in b4["w_val"]]
        self._slot_targets = [[float(v) for v in row] for row in b4["slot_targets"]]
        self._slot_init_targets = [[float(v) for v in row] for row in b4["slot_init_targets"]]
        self._wtm_target = [float(v) for v in b4["wtm_target"]]
        self._b_blend = [float(v) for v in b4["b_blend"]]
        self._w_d1 = [[float(v) for v in row] for row in b4["w_d1"]]
        self._w_d2 = [[float(v) for v in row] for row in b4["w_d2"]]
        self._slot_utility = [float(v) for v in b4["slot_utility"]]
        self._slot_uses = [int(v) for v in b4["slot_uses"]]
        self._slot_recent_use = [float(v) for v in b4["slot_recent_use"]]
        if b4.get("g_ref"):
            self._g_ref = [[[float(v) for v in row] for row in mat] for mat in b4["g_ref"]]
        if b4.get("b6_g_eff"):
            self._b6_g_eff = [[float(v) for v in row] for row in b4["b6_g_eff"]]
        self._b6_ref_weights = [(int(pair[0]), float(pair[1])) for pair in b4.get("b6_ref_weights", [(0, 1.0)])]
        self._b6_active = bool(b4["b6_active"])
        self._b6_accum = 0.0 if reset_episode_clock else float(b4["b6_accum"])
        self._b6_target = [float(v) for v in b4["b6_target"]] if b4.get("b6_target") is not None else None
        self._b6_prev_target = self._b6_target[:] if self._b6_target is not None else None
        self._active_slot = int(b4["active_slot"])
        self._policy_conf = float(b4["policy_conf"])
        self._slot_switches = int(b4["slot_switches"])

        if self._b6 is not None and ckpt.get("b6") is not None:
            self._b6.load_state(ckpt["b6"])
            self._b6.plasticity_frozen = self._plasticity_frozen
            if reset_episode_clock:
                self._e_fast = max(0.72, self._e_fast)
                self._e_slow = max(0.78, self._e_slow)
                self._process_s = 0.05

