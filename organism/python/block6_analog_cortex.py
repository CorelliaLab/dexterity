"""Analog-Compatible Local-Learning Cortico-Hippocampal Cortex (Block 6 v4.0 — Path 2).

Brand-new cortex module leaving `block6_cortex.py` (v3.0-v3.2) 100% untouched.
Replaces ALL backpropagation (zero `.backward()` calls anywhere in this module) with
physically realizable, strictly local analog learning rules:

1. Predictive Coding Network (`engine="pcn"`, Whittington & Bogacz 2017; Millidge et al. 2022):
   - Fast 1-pass feedforward equilibrium at inference (`60 Hz` / `5.5 Hz` browser-smooth).
   - During learning, output layer is gently nudged (`z_3 = mu_3 - beta * g_out`) and hidden
     value nodes `(z_1, z_2)` relax via local RC-like ODE steps minimizing variational
     Free Energy `F = 0.5 * sum_l ||e_l||^2`.
   - Every synapse updates strictly from its own pre-synaptic activity `r_{l-1}` and
     post-synaptic error neuron `e_l`: `dW_l = -(1/beta) * r_{l-1}^T @ e_l`.
   - Supports both bidirectional crossbar feedback (`feedback_mode="symmetric"`, `B_l = W_l^T`)
     and zero-weight-transport local Kolen-Pollack feedback (`feedback_mode="kolen_pollack"`,
     independent feedback matrix `B_l` aligned solely via local Hebbian updates + decay).

2. Centered Equilibrium Propagation (`engine="eqprop"`, Scellier & Bengio 2017; Laborieux et al. 2021):
   - Passive impedance-tapered symmetric Hopfield energy network (`alpha_l = lambda^(l-1)`):
     zero error neurons — only physical node voltages `(s_1, s_2, s_3)`.
   - Runs true free equilibrium `s^0`, positive nudge `s^{+beta}`, and negative nudge `s^{-beta}`
     relaxation phases; updates every synapse strictly via Centered Contrastive Hebbian
     plasticity: `dW_l = (alpha_l / (2*beta)) * (s_{l-1}^+^T s_l^+ - s_{l-1}^-^T s_l^-)`.

3. Coupled Local Actor-Critic Junction (Zero Backprop Through Q):
   - During actor updates, the critic relaxes locally with fixed weights under an output
     upward nudge and injects its exact physical input-pin current directly into the
     actor's output terminal — zero global chain rule across networks.

4. Stage-2 Analog Purism & Silicon Non-Idealities (Live-Configurable):
   - `optimizer_mode`: `"adam"` (Stage-1 controlled ablation vs. v3.1),
     `"local_homeo"` (strictly per-synapse trace + local RMS homeostasis, zero global clip),
     or `"local_sgd"` (pure local Hebbian momentum + decay).
   - `conductance_noise`: stochastic memristor write variability `sigma_w`.
   - `bit_precision`: finite conductance state quantization (`0` = float64, `4..8` bits)
     with stochastic rounding.
   - `relax_steps`: physical RC settling iteration budget `T`.

Preserves all INV-01..INV-07 invariants (zero oracle leaks, arbitrary `(K, P)`).
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from .block6_cortex import Block6RNG, _huber_grad, _pack_arr, _unpack_arr


def _tanh_prime_from_act(r: np.ndarray) -> np.ndarray:
    return np.float64(1.0) - r * r


class _AnalogSynapse:
    """Local-plasticity synaptic crossbar with optional Kolen-Pollack feedback & silicon noise."""

    def __init__(
        self,
        in_dim: int,
        out_dim: int,
        rng: Any,
        scale: Optional[float] = None,
        wd: float = 1e-4,
    ) -> None:
        self.in_dim = in_dim
        self.out_dim = out_dim
        self.wd = wd
        s = scale if scale is not None else (1.0 / math.sqrt(float(max(1, in_dim))))
        self.w = (rng.standard_normal((in_dim, out_dim)) * s).astype(np.float64)
        self.b = np.zeros((out_dim,), dtype=np.float64)
        # Independent small-random feedback matrix B (out_dim x in_dim) for zero-weight-transport Kolen-Pollack
        s_fb = 0.25 / math.sqrt(float(max(1, out_dim)))
        self.b_fb = (rng.standard_normal((out_dim, in_dim)) * s_fb).astype(np.float64)

        # Optimizer state (used by Adam in Stage 1 or per-synapse local homeostasis in Stage 2)
        self.mw = np.zeros_like(self.w)
        self.vw = np.full_like(self.w, 1e-8)
        self.mb = np.zeros_like(self.b)
        self.vb = np.full_like(self.b, 1e-8)
        self.adam_vw = np.zeros_like(self.w)
        self.adam_vb = np.zeros_like(self.b)
        self.step_count = 0

    def feedback_matrix(self, feedback_mode: str) -> np.ndarray:
        if feedback_mode == "kolen_pollack":
            return self.b_fb
        return self.w.T

    def feedback_alignment_cos(self) -> float:
        wt = self.w.T
        num = float(np.sum(self.b_fb * wt))
        den = math.sqrt(float(np.sum(self.b_fb * self.b_fb)) * float(np.sum(wt * wt)) + 1e-12)
        return num / den

    def apply_local_update(
        self,
        gw: np.ndarray,
        gb: np.ndarray,
        lr: float,
        optimizer_mode: str,
        feedback_mode: str,
        rng: Any,
        conductance_noise: float = 0.0,
        bit_precision: int = 0,
        clip_norm: float = 3.0,
    ) -> None:
        """Apply local synaptic weight update and optional Kolen-Pollack + analog non-idealities."""
        self.step_count += 1
        w_before = self.w.copy() if feedback_mode == "kolen_pollack" else None
        lr_f = np.float64(lr)

        if optimizer_mode == "adam":
            gnorm = float(np.sqrt(np.sum(gw * gw) + np.sum(gb * gb) + 1e-12))
            if gnorm > clip_norm:
                sc = np.float64(clip_norm / gnorm)
                gw = gw * sc
                gb = gb * sc
            b1 = np.float64(0.9)
            b2 = np.float64(0.999)
            eps = np.float64(1e-7)
            self.mw = b1 * self.mw + (1.0 - b1) * gw
            self.adam_vw = b2 * self.adam_vw + (1.0 - b2) * (gw * gw)
            self.mb = b1 * self.mb + (1.0 - b1) * gb
            self.adam_vb = b2 * self.adam_vb + (1.0 - b2) * (gb * gb)
            bc1 = np.float64(1.0 - 0.9 ** self.step_count)
            bc2 = np.float64(1.0 - 0.999 ** self.step_count)
            if self.wd > 0.0:
                self.w *= np.float64(1.0 - lr * self.wd)
            self.w -= lr_f * (self.mw / bc1) / (np.sqrt(self.adam_vw / bc2) + eps)
            self.b -= lr_f * (self.mb / bc1) / (np.sqrt(self.adam_vb / bc2) + eps)
        elif optimizer_mode == "local_homeo":
            # Strictly local per-synapse eligibility momentum + homeostatic RMS normalizer
            # Zero global layer-norm clipping, zero global bias-correction step counters!
            rho_m = np.float64(0.85)
            rho_v = np.float64(0.992)
            self.mw = rho_m * self.mw + (np.float64(1.0) - rho_m) * gw
            self.vw = rho_v * self.vw + (np.float64(1.0) - rho_v) * (gw * gw)
            self.mb = rho_m * self.mb + (np.float64(1.0) - rho_m) * gb
            self.vb = rho_v * self.vb + (np.float64(1.0) - rho_v) * (gb * gb)
            dw_loc = np.clip(self.mw / (np.sqrt(self.vw) + np.float64(1e-6)), np.float64(-3.0), np.float64(3.0))
            db_loc = np.clip(self.mb / (np.sqrt(self.vb) + np.float64(1e-6)), np.float64(-3.0), np.float64(3.0))
            if self.wd > 0.0:
                self.w *= np.float64(1.0 - lr * self.wd)
            self.w -= lr_f * dw_loc
            self.b -= lr_f * db_loc
        else:
            # Pure local SGD with per-synapse momentum & local per-synapse saturation
            rho_m = np.float64(0.80)
            self.mw = rho_m * self.mw + (np.float64(1.0) - rho_m) * gw
            self.mb = rho_m * self.mb + (np.float64(1.0) - rho_m) * gb
            if self.wd > 0.0:
                self.w *= np.float64(1.0 - lr * self.wd)
            # Scale slightly to compensate for lack of RMS normalization
            step_gain = np.float64(lr * 8.0)
            self.w -= step_gain * np.clip(self.mw, np.float64(-1.5), np.float64(1.5))
            self.b -= step_gain * np.clip(self.mb, np.float64(-1.5), np.float64(1.5))

        # Analog silicon non-idealities (memristor write noise + finite conductance levels)
        if conductance_noise > 0.0:
            sig = np.float64(conductance_noise * max(0.002, math.sqrt(lr) * 0.25))
            self.w += rng.standard_normal(self.w.shape).astype(np.float64) * sig
            self.b += rng.standard_normal(self.b.shape).astype(np.float64) * sig

        if bit_precision > 0:
            levels = float((1 << int(bit_precision)) - 1)
            w_max = 1.6
            step_q = (2.0 * w_max) / levels
            w_cl = np.clip(self.w, np.float64(-w_max), np.float64(w_max))
            scaled = (w_cl + np.float64(w_max)) / np.float64(step_q)
            fl = np.floor(scaled)
            prob = scaled - fl
            u_q = rng.uniform(0.0, 1.0, size=self.w.shape).astype(np.float64)
            q_idx = fl + (u_q < prob).astype(np.float64)
            self.w = np.clip(q_idx * np.float64(step_q) - np.float64(w_max), np.float64(-w_max), np.float64(w_max))

        # Kolen-Pollack zero-weight-transport local feedback alignment:
        # Both W and B decay by the exact same mild factor (3e-4) while receiving the
        # identical local Hebbian step -> B -> W^T without starving RL weight capacity!
        if feedback_mode == "kolen_pollack" and w_before is not None:
            kp_decay = np.float64(3e-4)
            dw_actual = self.w - w_before
            self.w *= np.float64(1.0) - kp_decay
            self.b_fb = (np.float64(1.0) - kp_decay) * self.b_fb + dw_actual.T

    def copy_from(self, other: "_AnalogSynapse", tau: float = 1.0) -> None:
        if tau >= 1.0:
            self.w[:] = other.w
            self.b[:] = other.b
            self.b_fb[:] = other.b_fb
        else:
            t = np.float64(tau)
            omt = np.float64(1.0 - tau)
            self.w = omt * self.w + t * other.w
            self.b = omt * self.b + t * other.b
            self.b_fb = omt * self.b_fb + t * other.b_fb

    def shrink(self, factor: float) -> None:
        f = np.float64(factor)
        self.w *= f
        self.b_fb *= f

    def export_state(self, precision: str = "f64", include_opt: bool = True) -> Dict[str, Any]:
        out: Dict[str, Any] = {
            "w": _pack_arr(self.w, precision),
            "b": _pack_arr(self.b, precision),
            "b_fb": _pack_arr(self.b_fb, precision),
            "step_count": int(self.step_count),
        }
        if include_opt:
            out["mw"] = _pack_arr(self.mw, precision)
            out["vw"] = _pack_arr(self.vw, precision)
            out["mb"] = _pack_arr(self.mb, precision)
            out["vb"] = _pack_arr(self.vb, precision)
            out["adam_vw"] = _pack_arr(self.adam_vw, precision)
            out["adam_vb"] = _pack_arr(self.adam_vb, precision)
        return out

    def load_state(self, st: Dict[str, Any]) -> None:
        self.w = _unpack_arr(st["w"])
        self.b = _unpack_arr(st["b"])
        self.b_fb = _unpack_arr(st["b_fb"]) if "b_fb" in st else self.w.T.copy()
        self.step_count = int(st.get("step_count", 0))
        if "mw" in st:
            self.mw = _unpack_arr(st["mw"])
            self.vw = _unpack_arr(st["vw"])
            self.mb = _unpack_arr(st["mb"])
            self.vb = _unpack_arr(st["vb"])
            self.adam_vw = _unpack_arr(st["adam_vw"])
            self.adam_vb = _unpack_arr(st["adam_vb"])
        else:
            self.mw = np.zeros_like(self.w)
            self.vw = np.full_like(self.w, 1e-8)
            self.mb = np.zeros_like(self.b)
            self.vb = np.full_like(self.b, 1e-8)
            self.adam_vw = np.zeros_like(self.w)
            self.adam_vb = np.zeros_like(self.b)
            self.step_count = 0


class _AnalogLayerNet:
    """2-hidden-layer analog local-learning module supporting PCN and Centered EqProp.

    ZERO `.backward()` methods exist in this class. All credit assignment happens
    strictly through local voltage relaxation (PCN prediction-error ODE or EqProp
    free/nudged passive energy equilibrium) followed by local Hebbian products.
    """

    EQPROP_LAMBDA = np.float64(0.25)  # Impedance taper ratio alpha_{l+1} / alpha_l
    PCN_LAMBDA = np.float64(0.20)     # Friston hierarchical precision ratio pi_{l+1} / pi_l

    def __init__(
        self,
        in_dim: int,
        h1_dim: int,
        h2_dim: int,
        out_dim: int,
        rng: Any,
        out_scale: Optional[float] = None,
        wd: float = 1e-4,
    ) -> None:
        self.in_dim = in_dim
        self.h1_dim = h1_dim
        self.h2_dim = h2_dim
        self.out_dim = out_dim
        self.l1 = _AnalogSynapse(in_dim, h1_dim, rng, wd=wd)
        self.l2 = _AnalogSynapse(h1_dim, h2_dim, rng, wd=wd)
        self.l3 = _AnalogSynapse(
            h2_dim,
            out_dim,
            rng,
            scale=out_scale if out_scale is not None else (0.35 / math.sqrt(float(max(1, h2_dim)))),
            wd=wd,
        )
        self.h1_ema = np.full((h1_dim,), 0.25, dtype=np.float64)
        self.h2_ema = np.full((h2_dim,), 0.25, dtype=np.float64)

    # ------------------------------------------------------------------
    # Forward Equilibrium Inference (PCN 1-pass vs. EqProp Free Phase)
    # ------------------------------------------------------------------
    def _eqprop_relax(
        self,
        x: np.ndarray,
        s1_init: np.ndarray,
        s2_init: np.ndarray,
        s3_init: np.ndarray,
        nudge_out: Optional[np.ndarray],
        steps: int,
        eta: float = 0.65,
        record_trace: bool = False,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, List[float]]:
        """Damped Gauss-Seidel relaxation of impedance-tapered symmetric Hopfield energy."""
        lam = self.EQPROP_LAMBDA
        eta_f = np.float64(eta)
        ome = np.float64(1.0 - eta)
        xw1_b1 = x @ self.l1.w + self.l1.b
        w2 = self.l2.w
        b2 = self.l2.b
        w3 = self.l3.w
        b3 = self.l3.b
        w2_t = w2.T
        w3_t = w3.T

        s1 = s1_init.copy()
        s2 = s2_init.copy()
        s3 = s3_init.copy()
        trace: List[float] = []
        for _ in range(steps):
            s1_tgt = np.tanh(xw1_b1 + lam * (s2 @ w2_t))
            s1_new = ome * s1 + eta_f * s1_tgt
            s2_tgt = np.tanh(s1_new @ w2 + b2 + lam * (s3 @ w3_t))
            s2_new = ome * s2 + eta_f * s2_tgt
            s3_tgt = s2_new @ w3 + b3
            if nudge_out is not None:
                s3_tgt = s3_tgt + nudge_out
            s3_new = ome * s3 + eta_f * s3_tgt
            if record_trace:
                # Relaxation residual energy ||s_new - s||^2 (converges toward 0 at steady state)
                res = (
                    float(np.mean((s1_new - s1) ** 2))
                    + float(np.mean((s2_new - s2) ** 2))
                    + float(np.mean((s3_new - s3) ** 2))
                )
                trace.append(res)
            s1, s2, s3 = s1_new, s2_new, s3_new
        return s1, s2, s3, trace

    def forward_states(
        self,
        x: np.ndarray,
        engine: str = "pcn",
        eqprop_free_steps: int = 5,
        track_ema: bool = False,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Compute forward equilibrium state `(z1, r1, z2, r2, out)`."""
        z1 = x @ self.l1.w + self.l1.b
        r1 = np.tanh(z1)
        z2 = r1 @ self.l2.w + self.l2.b
        r2 = np.tanh(z2)
        out = r2 @ self.l3.w + self.l3.b

        if engine == "eqprop":
            s1, s2, s3, _ = self._eqprop_relax(
                x, r1, r2, out, nudge_out=None, steps=eqprop_free_steps, eta=0.65, record_trace=False
            )
            r1, r2, out = s1, s2, s3

        if track_ema:
            self.h1_ema = np.float64(0.985) * self.h1_ema + np.float64(0.015) * np.mean(np.abs(r1), axis=0)
            self.h2_ema = np.float64(0.985) * self.h2_ema + np.float64(0.015) * np.mean(np.abs(r2), axis=0)
        return z1, r1, z2, r2, out

    def forward(
        self,
        x: np.ndarray,
        engine: str = "pcn",
        eqprop_free_steps: int = 5,
        track_ema: bool = False,
    ) -> np.ndarray:
        _, _, _, _, out = self.forward_states(
            x, engine=engine, eqprop_free_steps=eqprop_free_steps, track_ema=track_ema
        )
        return out

    # ------------------------------------------------------------------
    # Local Credit Computation (PCN Relaxation vs. Centered EqProp)
    # ------------------------------------------------------------------
    def compute_local_updates(
        self,
        x: np.ndarray,
        g_out: np.ndarray,
        engine: str = "pcn",
        feedback_mode: str = "symmetric",
        relax_steps: int = 10,
        pcn_beta: float = 0.08,
        pcn_eta: float = 0.55,
        eqprop_beta_eff: float = 0.05,
        record_diag: bool = False,
    ) -> Tuple[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray], np.ndarray, Dict[str, Any]]:
        """Compute strictly local synaptic updates `(gw1, gb1, gw2, gb2, gw3, gb3)` and input-pin current `g_x`.

        Returns `(grads_tuple, g_x_local, diag_dict)` where `grads_tuple` is oriented
        for descent (`w -= lr * gw`) and computed 100% via local voltage relaxation + Hebbian products.
        """
        if engine == "eqprop":
            return self._compute_eqprop_updates(
                x=x,
                g_out=g_out,
                feedback_mode=feedback_mode,
                relax_steps=relax_steps,
                beta_eff=eqprop_beta_eff,
                record_diag=record_diag,
            )
        return self._compute_pcn_updates(
            x=x,
            g_out=g_out,
            feedback_mode=feedback_mode,
            relax_steps=relax_steps,
            beta=pcn_beta,
            eta=pcn_eta,
            record_diag=record_diag,
        )

    def _compute_pcn_updates(
        self,
        x: np.ndarray,
        g_out: np.ndarray,
        feedback_mode: str,
        relax_steps: int,
        beta: float,
        eta: float,
        record_diag: bool,
    ) -> Tuple[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray], np.ndarray, Dict[str, Any]]:
        """Precision-Weighted Predictive Coding relaxation + local Hebbian synaptic products.

        Minimizes Friston's hierarchical Free Energy F = 0.5 * (||e1||^2 + lam*||e2||^2 + lam^2*||e3||^2)
        using strictly local dendritic shunting capacitance C_i = 1 + lam * sum_j W_{next,ij}^2 so
        discrete relaxation remains unconditionally stable for arbitrarily large trained weights.
        """
        lam = self.PCN_LAMBDA
        inv_lam = np.float64(1.0 / float(lam))
        inv_lam2 = inv_lam * inv_lam

        # Start at exact feedforward equilibrium (zero initial internal error)
        mu1 = x @ self.l1.w + self.l1.b
        z1 = mu1.copy()
        r1 = np.tanh(z1)
        mu2_0 = r1 @ self.l2.w + self.l2.b
        z2 = mu2_0.copy()
        r2 = np.tanh(z2)
        mu3_0 = r2 @ self.l3.w + self.l3.b

        # Nudged output voltage clamped at z3 = mu3_0 - beta * g_out
        beta_f = np.float64(beta)
        inv_beta = np.float64(1.0 / beta)
        eta_f = np.float64(eta)
        z3 = mu3_0 - beta_f * g_out

        b2_fb = self.l2.feedback_matrix(feedback_mode)
        b3_fb = self.l3.feedback_matrix(feedback_mode)
        b1_fb = self.l1.feedback_matrix(feedback_mode)

        # Strictly local per-neuron dendritic shunting capacitance: C_{l,i} = 1 + lam * ||W_{l+1,i,:}||_2^2
        # (Each neuron normalizes its own voltage step solely by its own outgoing synaptic conductances)
        c2_inv = np.float64(1.0) / (np.float64(1.0) + lam * np.sum(self.l3.w * self.l3.w, axis=1))
        c1_inv = np.float64(1.0) / (np.float64(1.0) + lam * np.sum(self.l2.w * self.l2.w, axis=1))

        fe_trace: List[float] = []
        e1 = np.zeros_like(z1)
        e2 = np.zeros_like(z2)
        e3 = z3 - mu3_0  # = -beta * g_out

        if record_diag:
            fe_trace.append(0.5 * float(lam * lam) * float(np.mean(e3 * e3)) * (inv_beta * inv_beta))

        # Local RC-like value-neuron voltage relaxation (strictly neighboring layer errors!)
        w2, b2 = self.l2.w, self.l2.b
        w3, b3 = self.l3.w, self.l3.b
        mu2 = mu2_0
        for _ in range(relax_steps):
            r2 = np.tanh(z2)
            e3 = z3 - (r2 @ w3 + b3)
            e2 = z2 - mu2
            dz2 = (-e2 + lam * _tanh_prime_from_act(r2) * (e3 @ b3_fb)) * c2_inv
            z2 = z2 + eta_f * dz2

            e2 = z2 - mu2
            e1 = z1 - mu1
            dz1 = (-e1 + lam * _tanh_prime_from_act(r1) * (e2 @ b2_fb)) * c1_inv
            z1 = z1 + eta_f * dz1
            r1 = np.tanh(z1)
            mu2 = r1 @ w2 + b2

            if record_diag:
                f_step = 0.5 * (
                    float(np.mean(e1 * e1))
                    + float(lam) * float(np.mean(e2 * e2))
                    + float(lam * lam) * float(np.mean(e3 * e3))
                ) * (inv_beta * inv_beta)
                fe_trace.append(f_step)

        # Final post-relaxation equilibrium prediction errors
        r2 = np.tanh(z2)
        e1 = z1 - mu1
        e2 = z2 - mu2
        e3 = z3 - (r2 @ w3 + b3)

        # Strictly local two-factor Hebbian weight updates (precision-rescaled by 1/lam^(3-l)):
        gw3 = -(r2.T @ e3) * inv_beta
        gb3 = -np.sum(e3, axis=0) * inv_beta
        gw2 = -(r1.T @ e2) * (inv_beta * inv_lam)
        gb2 = -np.sum(e2, axis=0) * (inv_beta * inv_lam)
        gw1 = -(x.T @ e1) * (inv_beta * inv_lam2)
        gb1 = -np.sum(e1, axis=0) * (inv_beta * inv_lam2)

        # Local input-junction prediction-error current flowing out of Layer 1 pins
        g_x = -(e1 @ b1_fb) * (inv_beta * inv_lam2)

        diag: Dict[str, Any] = {}
        if record_diag:
            diag["fe_trace"] = fe_trace
            diag["layer_energies"] = [
                0.5 * float(np.mean(e1 * e1)) * (inv_beta * inv_beta * inv_lam2 * inv_lam2),
                0.5 * float(np.mean(e2 * e2)) * (inv_beta * inv_beta * inv_lam2),
                0.5 * float(np.mean(e3 * e3)) * (inv_beta * inv_beta),
            ]
        return (gw1, gb1, gw2, gb2, gw3, gb3), g_x, diag

    def _compute_eqprop_updates(
        self,
        x: np.ndarray,
        g_out: np.ndarray,
        feedback_mode: str,
        relax_steps: int,
        beta_eff: float,
        record_diag: bool,
    ) -> Tuple[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray], np.ndarray, Dict[str, Any]]:
        """Centered +-beta Equilibrium Propagation on the impedance-tapered symmetric energy circuit."""
        lam = float(self.EQPROP_LAMBDA)
        alpha1 = 1.0
        alpha2 = lam
        alpha3 = lam * lam
        # Output terminal nudge current = +- beta_eff * g_out -> corresponds to beta = alpha3 * beta_eff
        beta = alpha3 * beta_eff
        nudge_vec = np.float64(beta_eff) * g_out

        # Phase 1: Free equilibrium s^0 (beta = 0)
        s1_0 = np.tanh(x @ self.l1.w + self.l1.b)
        s2_0 = np.tanh(s1_0 @ self.l2.w + self.l2.b)
        s3_0 = s2_0 @ self.l3.w + self.l3.b
        t_free = max(5, min(8, relax_steps))
        s1_f, s2_f, s3_f, _ = self._eqprop_relax(
            x, s1_0, s2_0, s3_0, nudge_out=None, steps=t_free, eta=0.65, record_trace=False
        )

        # Phase 2: Positive nudge (+beta -> output nudged by -beta_eff * g_out)
        t_nudge = max(6, relax_steps)
        s1_p, s2_p, s3_p, tr_p = self._eqprop_relax(
            x, s1_f, s2_f, s3_f, nudge_out=-nudge_vec, steps=t_nudge, eta=0.65, record_trace=record_diag
        )

        # Phase 3: Negative nudge (-beta -> output nudged by +beta_eff * g_out)
        s1_m, s2_m, s3_m, _ = self._eqprop_relax(
            x, s1_f, s2_f, s3_f, nudge_out=nudge_vec, steps=t_nudge, eta=0.65, record_trace=False
        )

        # Exact Centered Contrastive Hebbian updates (zero error neurons!):
        # -dL/dW_l = (alpha_l / (2*beta)) * (s_{l-1}^+^T s_l^+ - s_{l-1}^-^T s_l^-)
        # Oriented for descent (w -= lr * gw): gw_l = -(-dL/dW_l) = (alpha_l / (2*beta)) * (s^- - s^+)
        inv_2b = 1.0 / (2.0 * beta)
        c1 = np.float64(alpha1 * inv_2b)
        c2 = np.float64(alpha2 * inv_2b)
        c3 = np.float64(alpha3 * inv_2b)

        gw1 = -c1 * (x.T @ (s1_p - s1_m))
        gb1 = -c1 * np.sum(s1_p - s1_m, axis=0)
        gw2 = -c2 * (s1_p.T @ s2_p - s1_m.T @ s2_m)
        gb2 = -c2 * np.sum(s2_p - s2_m, axis=0)
        gw3 = -c3 * (s2_p.T @ s3_p - s2_m.T @ s3_m)
        gb3 = -c3 * np.sum(s3_p - s3_m, axis=0)

        # Exact physical input-pin current differential flowing out of Layer 1
        b1_fb = self.l1.feedback_matrix(feedback_mode)
        g_x = -c1 * ((s1_p - s1_m) @ b1_fb)

        diag: Dict[str, Any] = {}
        if record_diag:
            diag["fe_trace"] = [v / max(1e-12, beta_eff * beta_eff) for v in tr_p]
            ds1 = (s1_p - s1_m) * (0.5 / beta_eff)
            ds2 = (s2_p - s2_m) * (0.5 / beta_eff)
            ds3 = (s3_p - s3_m) * (0.5 / beta_eff)
            diag["layer_energies"] = [
                0.5 * float(np.mean(ds1 * ds1)),
                0.5 * float(np.mean(ds2 * ds2)),
                0.5 * float(np.mean(ds3 * ds3)),
            ]
        return (gw1, gb1, gw2, gb2, gw3, gb3), g_x, diag

    def learn_step(
        self,
        x: np.ndarray,
        g_out: np.ndarray,
        lr: float,
        engine: str,
        feedback_mode: str,
        optimizer_mode: str,
        relax_steps: int,
        rng: Any,
        conductance_noise: float = 0.0,
        bit_precision: int = 0,
        record_diag: bool = False,
    ) -> Tuple[np.ndarray, Tuple[np.ndarray, ...], Dict[str, Any]]:
        grads, g_x, diag = self.compute_local_updates(
            x=x,
            g_out=g_out,
            engine=engine,
            feedback_mode=feedback_mode,
            relax_steps=relax_steps,
            record_diag=record_diag,
        )
        gw1, gb1, gw2, gb2, gw3, gb3 = grads
        self.l3.apply_local_update(
            gw3, gb3, lr, optimizer_mode, feedback_mode, rng, conductance_noise, bit_precision
        )
        self.l2.apply_local_update(
            gw2, gb2, lr, optimizer_mode, feedback_mode, rng, conductance_noise, bit_precision
        )
        self.l1.apply_local_update(
            gw1, gb1, lr, optimizer_mode, feedback_mode, rng, conductance_noise, bit_precision
        )
        return g_x, grads, diag

    def copy_from(self, other: "_AnalogLayerNet", tau: float = 1.0) -> None:
        self.l1.copy_from(other.l1, tau)
        self.l2.copy_from(other.l2, tau)
        self.l3.copy_from(other.l3, tau)

    def sleep_hygiene(self, rng: Any, shrink_factor: float = 0.9985) -> int:
        self.l1.shrink(shrink_factor)
        self.l2.shrink(shrink_factor)
        self.l3.shrink(shrink_factor)
        recycled = 0
        for ema, prev_l, next_l in ((self.h1_ema, self.l1, self.l2), (self.h2_ema, self.l2, self.l3)):
            dormant = np.where(ema < 0.015)[0]
            if dormant.size > 0:
                s_in = 1.0 / math.sqrt(float(max(1, prev_l.in_dim)))
                for idx in dormant[:2]:
                    prev_l.w[:, idx] = (rng.standard_normal((prev_l.in_dim,)) * s_in).astype(np.float64)
                    prev_l.b[idx] = 0.0
                    prev_l.b_fb[idx, :] = (rng.standard_normal((prev_l.in_dim,)) * (0.25 * s_in)).astype(np.float64)
                    prev_l.mw[:, idx] = 0.0
                    prev_l.vw[:, idx] = 1e-8
                    prev_l.adam_vw[:, idx] = 0.0
                    prev_l.mb[idx] = 0.0
                    prev_l.vb[idx] = 1e-8
                    prev_l.adam_vb[idx] = 0.0
                    next_l.w[idx, :] = 0.0
                    next_l.b_fb[:, idx] = 0.0
                    next_l.mw[idx, :] = 0.0
                    next_l.vw[idx, :] = 1e-8
                    next_l.adam_vw[idx, :] = 0.0
                    ema[idx] = 0.25
                    recycled += 1
        return recycled

    def mean_kp_alignment(self) -> float:
        return (
            self.l1.feedback_alignment_cos()
            + self.l2.feedback_alignment_cos()
            + self.l3.feedback_alignment_cos()
        ) / 3.0

    def export_state(self, precision: str = "f64", include_opt: bool = True) -> Dict[str, Any]:
        return {
            "l1": self.l1.export_state(precision, include_opt),
            "l2": self.l2.export_state(precision, include_opt),
            "l3": self.l3.export_state(precision, include_opt),
            "h1_ema": _pack_arr(self.h1_ema, precision),
            "h2_ema": _pack_arr(self.h2_ema, precision),
        }

    def load_state(self, st: Dict[str, Any]) -> None:
        self.l1.load_state(st["l1"])
        self.l2.load_state(st["l2"])
        self.l3.load_state(st["l3"])
        self.h1_ema = _unpack_arr(st["h1_ema"])
        self.h2_ema = _unpack_arr(st["h2_ema"])


class _AnalogResidualValueNet:
    """Linear-skip sensory critic + analog local-learning nonlinear net: V(x) = w_lin . s + Net(x)."""

    def __init__(self, d_x: int, k_sensors: int, h_dim: int, rng: Any) -> None:
        self.k = k_sensors
        self.lin = _AnalogSynapse(k_sensors, 1, rng, scale=0.05, wd=2e-4)
        self.mlp = _AnalogLayerNet(d_x, h_dim, h_dim, 1, rng, out_scale=0.08, wd=2e-4)

    def forward(
        self,
        x: np.ndarray,
        engine: str = "pcn",
        eqprop_free_steps: int = 8,
        track_ema: bool = False,
    ) -> np.ndarray:
        return (x[:, : self.k] @ self.lin.w + self.lin.b) + self.mlp.forward(
            x, engine=engine, eqprop_free_steps=eqprop_free_steps, track_ema=track_ema
        )

    def learn_step(
        self,
        x: np.ndarray,
        g_out: np.ndarray,
        lr_lin: float,
        lr_mlp: float,
        engine: str,
        feedback_mode: str,
        optimizer_mode: str,
        relax_steps: int,
        rng: Any,
        conductance_noise: float = 0.0,
        bit_precision: int = 0,
        record_diag: bool = False,
    ) -> Tuple[Tuple[np.ndarray, ...], Dict[str, Any]]:
        # 1-layer Widrow-Hoff local delta rule on linear skip
        s_in = x[:, : self.k]
        gw_l = s_in.T @ g_out
        gb_l = np.sum(g_out, axis=0)
        self.lin.apply_local_update(
            gw_l, gb_l, lr_lin, optimizer_mode, feedback_mode, rng, conductance_noise, bit_precision
        )
        _, grads, diag = self.mlp.learn_step(
            x=x,
            g_out=g_out,
            lr=lr_mlp,
            engine=engine,
            feedback_mode=feedback_mode,
            optimizer_mode=optimizer_mode,
            relax_steps=relax_steps,
            rng=rng,
            conductance_noise=conductance_noise,
            bit_precision=bit_precision,
            record_diag=record_diag,
        )
        return grads, diag

    def copy_from(self, other: "_AnalogResidualValueNet", tau: float = 1.0) -> None:
        self.lin.copy_from(other.lin, tau)
        self.mlp.copy_from(other.mlp, tau)

    def sleep_hygiene(self, rng: Any, shrink_factor: float = 0.9985) -> int:
        self.lin.shrink(shrink_factor)
        return self.mlp.sleep_hygiene(rng, shrink_factor)

    def export_state(self, precision: str = "f64", include_opt: bool = True) -> Dict[str, Any]:
        return {
            "lin": self.lin.export_state(precision, include_opt),
            "mlp": self.mlp.export_state(precision, include_opt),
        }

    def load_state(self, st: Dict[str, Any]) -> None:
        self.lin.load_state(st["lin"])
        self.mlp.load_state(st["mlp"])


def _observer_read_only_ref_cosine(
    net: _AnalogLayerNet,
    x: np.ndarray,
    g_out: np.ndarray,
    local_grads: Tuple[np.ndarray, ...],
    engine: str,
) -> float:
    """Strictly READ-ONLY observer diagnostic comparing local updates vs. exact mathematical gradient.

    NEVER called by training or used to update any parameter — purely feeds the live
    Demo 08 Cosine-Alignment telemetry gauge.
    """
    gw1_loc, _, gw2_loc, _, gw3_loc, _ = local_grads
    if engine == "eqprop":
        # For EqProp, exact gradient of the recurrent energy network is the weak-nudge limit (beta -> 1e-5)
        ref_grads, _, _ = net._compute_eqprop_updates(
            x=x, g_out=g_out, feedback_mode="symmetric", relax_steps=20, beta_eff=1e-4, record_diag=False
        )
        gw1_ref, _, gw2_ref, _, gw3_ref, _ = ref_grads
    else:
        # Exact feedforward analytical reference for PCN
        r1 = np.tanh(x @ net.l1.w + net.l1.b)
        r2 = np.tanh(r1 @ net.l2.w + net.l2.b)
        gw3_ref = r2.T @ g_out
        dz2 = (g_out @ net.l3.w.T) * _tanh_prime_from_act(r2)
        gw2_ref = r1.T @ dz2
        dz1 = (dz2 @ net.l2.w.T) * _tanh_prime_from_act(r1)
        gw1_ref = x.T @ dz1

    v_loc = np.concatenate([gw1_loc.ravel(), gw2_loc.ravel(), gw3_loc.ravel()])
    v_ref = np.concatenate([gw1_ref.ravel(), gw2_ref.ravel(), gw3_ref.ravel()])
    num = float(np.dot(v_loc, v_ref))
    den = math.sqrt(float(np.dot(v_loc, v_loc)) * float(np.dot(v_ref, v_ref)) + 1e-18)
    return max(-1.0, min(1.0, num / den))


class Block6AnalogCortex:
    """Analog-Compatible Local-Learning Block 6 Cortex (MVP-Full v4.0 — PCN & Centered EqProp)."""

    ACT_SCALE = np.float64(0.92)
    LOG_STD_MIN = np.float64(-2.6)
    LOG_STD_MAX = np.float64(0.0)
    DS_SCALE = np.float64(8.0)
    GAMMA = np.float64(0.95)
    TD_LAMBDA = np.float64(0.85)

    def __init__(
        self,
        num_sensors: int,
        num_proprio: int,
        n_modes: int = 24,
        pairs: Optional[List[Tuple[int, int]]] = None,
        seed: int = 101,
        hidden_dim: int = 64,
        replay_capacity: int = 24000,
        engine: str = "pcn",
        feedback_mode: str = "symmetric",
        optimizer_mode: str = "adam",
        relax_steps: int = 8,
        conductance_noise: float = 0.0,
        bit_precision: int = 0,
    ) -> None:
        self.k = num_sensors
        self.p = num_proprio
        self.n_modes = n_modes

        # Live-configurable analog physics parameters
        self.engine: str = engine if engine in ("pcn", "eqprop") else "pcn"
        self.feedback_mode: str = feedback_mode if feedback_mode in ("symmetric", "kolen_pollack") else "symmetric"
        self.optimizer_mode: str = (
            optimizer_mode if optimizer_mode in ("adam", "local_homeo", "local_sgd") else "adam"
        )
        self.relax_steps: int = max(3, min(30, int(relax_steps)))
        self.conductance_noise: float = max(0.0, min(0.25, float(conductance_noise)))
        self.bit_precision: int = max(0, min(16, int(bit_precision)))

        if pairs is None:
            pairs = []
            for stride in range(1, num_sensors):
                for i in range(0, num_sensors - stride):
                    if len(pairs) < 18:
                        pairs.append((i, i + stride))
        self._pairs = list(pairs)
        self.n_pairs = len(self._pairs)
        self._pair_i = np.asarray([pr[0] for pr in self._pairs], dtype=np.int32)
        self._pair_j = np.asarray([pr[1] for pr in self._pairs], dtype=np.int32)

        self.d_x = 3 * num_sensors + self.n_pairs + num_proprio + 2
        self.h_dim = hidden_dim
        self.rng = Block6RNG(seed + 6001)

        # 1. Local-Learning Stochastic Squashed-Gaussian Continuous Actor pi(a | x)
        self.actor = _AnalogLayerNet(self.d_x, hidden_dim, hidden_dim, 2 * self.p, self.rng, out_scale=0.10)
        self.log_alpha = float(math.log(0.025))
        self.m_alpha = 0.0
        self.v_alpha = 0.0
        self.alpha_step = 0
        self.base_target_entropy = -0.55 * float(self.p)

        # 2. Dedicated Linear-Skip State Value V(x) + Polyak Target
        self.v_net = _AnalogResidualValueNet(self.d_x, self.k, hidden_dim, self.rng)
        self.v_tgt = _AnalogResidualValueNet(self.d_x, self.k, hidden_dim, self.rng)
        self.v_tgt.copy_from(self.v_net, 1.0)

        # 3. Twin 1-Step Continuous Critics Q_1(x, a), Q_2(x, a)
        q_in = self.d_x + self.p
        self.q1 = _AnalogLayerNet(q_in, hidden_dim, hidden_dim, 1, self.rng, out_scale=0.12)
        self.q2 = _AnalogLayerNet(q_in, hidden_dim, hidden_dim, 1, self.rng, out_scale=0.12)

        # 4. 2-Member Ensemble Predictive Dynamics + Reward World Model
        dyn_out = self.k + self.p + 1
        self.dyn_1 = _AnalogLayerNet(q_in, 56, 56, dyn_out, self.rng, out_scale=0.18)
        self.dyn_2 = _AnalogLayerNet(q_in, 56, 56, dyn_out, self.rng, out_scale=0.18)

        # 5. Goal-Conditioned Supervised Hindsight Policy (GCSL / HER)
        gcsl_in = 3 * self.k + self.p
        self.gcsl = _AnalogLayerNet(gcsl_in, 48, 48, self.p, self.rng, out_scale=0.15)

        # 6. Preallocated Continuous Episodic Ring Replay Buffer
        self.cap = replay_capacity
        self.buf_x = np.zeros((self.cap, self.d_x), dtype=np.float64)
        self.buf_s = np.zeros((self.cap, self.k), dtype=np.float64)
        self.buf_p = np.zeros((self.cap, self.p), dtype=np.float64)
        self.buf_xn = np.zeros((self.cap, self.d_x), dtype=np.float64)
        self.buf_sn = np.zeros((self.cap, self.k), dtype=np.float64)
        self.buf_pn = np.zeros((self.cap, self.p), dtype=np.float64)
        self.buf_a = np.zeros((self.cap, self.p), dtype=np.float64)
        self.buf_r = np.zeros((self.cap,), dtype=np.float64)
        self.buf_delayed = np.zeros((self.cap,), dtype=np.float64)
        self.buf_done = np.zeros((self.cap,), dtype=np.bool_)
        self.buf_time = np.zeros((self.cap,), dtype=np.float64)
        self.buf_ptr = 0
        self.buf_size = 0
        self.total_macro_steps = 0
        self.pos_indices: List[int] = []

        # 7. Embodied Frontier Goal Archive
        self.frontier_cap = 64
        self.frontier_g = np.zeros((self.frontier_cap, self.k), dtype=np.float64)
        self.frontier_visits = np.zeros((self.frontier_cap,), dtype=np.float64)
        self.frontier_rare = np.zeros((self.frontier_cap,), dtype=np.float64)
        self.frontier_yield = np.zeros((self.frontier_cap,), dtype=np.float64)
        self.frontier_count = 0
        self.recent_frontiers: List[Tuple[float, int]] = []
        self.active_goal_idx: int = -1
        self.active_goal_timer: float = 0.0
        self.frontier_goals_reached: int = 0

        # 8. Multi-Minute Salient Macro-Event Log
        self.event_log: List[Dict[str, Any]] = []
        self.event_log_cap = 512
        self.mean_meal_credit: float = 0.0
        self.meal_count: int = 0
        self.last_meal_time: float = -999.0
        self.delayed_credit_links: int = 0

        # 9. Correlated OU Exploration Processes
        self._ou_noise = np.zeros((self.p,), dtype=np.float64)
        self._ou_sweep = np.zeros((self.p,), dtype=np.float64)
        self._sweep_timer: float = 0.0

        # Step tracking & stasis detector
        self._has_prev = False
        self._prev_x: Optional[np.ndarray] = None
        self._prev_s: Optional[np.ndarray] = None
        self._prev_p: Optional[np.ndarray] = None
        self._prev_a: Optional[np.ndarray] = None
        self._dwell_anchor_s: Optional[np.ndarray] = None
        self._dwell_time: float = 0.0
        self._no_credit_time: float = 0.0
        self._macro_elapsed: float = 0.0
        self._macro_credit_acc: float = 0.0
        self._macro_stored_acc: float = 0.0
        self._macro_drive_drop_acc: float = 0.0
        self._macro_pain_acc: float = 0.0

        # Diagnostics & Analog Observatory Telemetry
        self.last_action = np.zeros((self.p,), dtype=np.float64)
        self.last_v_est: float = 0.0
        self.last_td_error: float = 0.0
        self.last_epistemic: float = 0.0
        self.last_wm_loss: float = 0.5
        self.last_q_loss: float = 0.0
        self.last_v_loss: float = 0.0
        self.last_actor_loss: float = 0.0
        self.last_gcsl_loss: float = 0.0
        self.total_updates: int = 0
        self.recycled_units_total: int = 0
        self.plasticity_frozen: bool = False
        self.last_fe_trace: List[float] = []
        self.last_layer_energies: List[float] = [0.0, 0.0, 0.0]
        self.last_cos_v: float = 1.0
        self.last_cos_q: float = 1.0
        self.last_cos_actor: float = 1.0
        self.last_cos_dyn: float = 1.0
        self.last_kp_align: float = 1.0

    def set_analog_config(
        self,
        engine: Optional[str] = None,
        feedback_mode: Optional[str] = None,
        optimizer_mode: Optional[str] = None,
        relax_steps: Optional[int] = None,
        conductance_noise: Optional[float] = None,
        bit_precision: Optional[int] = None,
    ) -> None:
        if engine in ("pcn", "eqprop"):
            self.engine = engine
        if feedback_mode in ("symmetric", "kolen_pollack"):
            self.feedback_mode = feedback_mode
        if optimizer_mode in ("adam", "local_homeo", "local_sgd"):
            self.optimizer_mode = optimizer_mode
        if relax_steps is not None:
            self.relax_steps = max(3, min(30, int(relax_steps)))
        if conductance_noise is not None:
            self.conductance_noise = max(0.0, min(0.25, float(conductance_noise)))
        if bit_precision is not None:
            self.bit_precision = max(0, min(16, int(bit_precision)))

    @property
    def alpha(self) -> float:
        return float(math.exp(self.log_alpha))

    def is_ready(self) -> bool:
        return (
            self.total_updates >= 40
            and (
                (self.buf_size >= 220 and len(self.pos_indices) >= 5)
                or self.buf_size >= 450
                or self.total_macro_steps >= 450
            )
        )

    def _eq_free_steps(self) -> int:
        return max(5, min(7, self.relax_steps))

    def _compute_contrast_batch(self, s: np.ndarray) -> np.ndarray:
        if self.n_pairs == 0:
            return np.empty((s.shape[0], 0), dtype=np.float64)
        si = s[:, self._pair_i]
        sj = s[:, self._pair_j]
        ai = np.abs(si)
        aj = np.abs(sj)
        denom = ai + aj + np.float64(0.012)
        contrast = np.tanh(np.float64(18.0) * (si - sj) / denom)
        gate_d = ai + aj + np.float64(0.02)
        coact = (np.float64(4.0) * ai * aj) / (gate_d * gate_d)
        return contrast * coact

    def build_input(
        self,
        s_fast: List[float],
        s_mem_med: List[float],
        s_mem_slow: List[float],
        s_delta_mem: List[float],
        proprio: List[float],
        e_fast: float,
        e_slow: float,
        h_star: float,
        p_5ht: float = 0.0,
    ) -> np.ndarray:
        arr = np.empty((self.d_x,), dtype=np.float64)
        k = self.k
        np_c = self.n_pairs
        p = self.p
        s_arr = np.asarray(s_fast, dtype=np.float64)
        arr[0:k] = s_arr
        arr[k : 2 * k] = s_delta_mem
        if self._prev_s is not None:
            arr[2 * k : 3 * k] = np.tanh(np.float64(5.0) * (s_arr - self._prev_s))
        else:
            arr[2 * k : 3 * k] = np.float64(0.0)
        if np_c > 0:
            arr[3 * k : 3 * k + np_c] = self._compute_contrast_batch(s_arr[None, :])[0]
        off = 3 * k + np_c
        arr[off : off + p] = proprio
        arr[off + p] = max(-0.5, min(1.0, h_star - e_fast))
        arr[off + p + 1] = max(-0.5, min(1.0, h_star - e_slow))
        return arr

    def _actor_sample(
        self, x: np.ndarray, track_ema: bool = False, deterministic: bool = False
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        raw = self.actor.forward(x, engine=self.engine, eqprop_free_steps=self._eq_free_steps(), track_ema=track_ema)
        mu = raw[:, : self.p]
        log_std_raw = raw[:, self.p :]
        half_span = np.float64(0.5) * (self.LOG_STD_MAX - self.LOG_STD_MIN)
        mid = np.float64(0.5) * (self.LOG_STD_MAX + self.LOG_STD_MIN)
        t_ls = np.tanh(log_std_raw)
        log_std = mid + half_span * t_ls
        std = np.exp(log_std)

        if deterministic:
            eps = np.zeros_like(mu)
        else:
            eps = self.rng.standard_normal(mu.shape).astype(np.float64)
        u = mu + std * eps
        th = np.tanh(u)
        act = self.ACT_SCALE * th

        log_2pi = np.float64(math.log(2.0 * math.pi))
        log_prob = np.sum(
            -np.float64(0.5) * (eps * eps + np.float64(2.0) * log_std + log_2pi)
            - np.log(np.float64(1.0) - th * th + np.float64(1e-6)),
            axis=1,
        )
        return act, log_prob, mu, std, eps, th, t_ls

    def _actor_mean(self, x: np.ndarray) -> np.ndarray:
        raw = self.actor.forward(x, engine=self.engine, eqprop_free_steps=self._eq_free_steps(), track_ema=False)
        return self.ACT_SCALE * np.tanh(raw[:, : self.p])

    def _imagine_step(self, x: np.ndarray, a: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        xa = np.concatenate([x, a], axis=-1)
        ef = self._eq_free_steps()
        p1 = self.dyn_1.forward(xa, engine=self.engine, eqprop_free_steps=ef, track_ema=False)
        p2 = self.dyn_2.forward(xa, engine=self.engine, eqprop_free_steps=ef, track_ema=False)
        pm = np.float64(0.5) * (p1 + p2)

        k = self.k
        np_c = self.n_pairs
        p = self.p
        ds_hat = np.clip(pm[:, :k] / self.DS_SCALE, np.float64(-0.8), np.float64(0.8))
        dp_hat = np.clip(pm[:, k : k + p], np.float64(-1.2), np.float64(1.2))
        r_hat = np.clip(pm[:, k + p], np.float64(-0.2), np.float64(6.0))

        dis = np.sqrt(np.mean((p1[:, : k + p] - p2[:, : k + p]) ** 2, axis=-1) + np.float64(1e-8))
        u_epi = np.minimum(np.float64(0.45), dis * np.float64(0.85))

        x_next = x.copy()
        s_next = np.clip(x[:, 0:k] + ds_hat, np.float64(0.0), np.float64(1.2))
        x_next[:, 0:k] = s_next
        x_next[:, k : 2 * k] = np.tanh(np.float64(0.92) * x[:, k : 2 * k] + np.float64(3.6) * ds_hat)
        x_next[:, 2 * k : 3 * k] = np.tanh(np.float64(5.0) * ds_hat)
        if np_c > 0:
            x_next[:, 3 * k : 3 * k + np_c] = self._compute_contrast_batch(s_next)
        off = 3 * k + np_c
        x_next[:, off : off + p] = np.clip(x[:, off : off + p] + dp_hat, np.float64(-1.0), np.float64(1.0))
        return x_next, r_hat, u_epi

    def _predict_epistemic(self, x: np.ndarray, a: np.ndarray) -> np.ndarray:
        xa = np.concatenate([x, a], axis=-1)
        ef = self._eq_free_steps()
        p1 = self.dyn_1.forward(xa, engine=self.engine, eqprop_free_steps=ef, track_ema=False)
        p2 = self.dyn_2.forward(xa, engine=self.engine, eqprop_free_steps=ef, track_ema=False)
        kp = self.k + self.p
        dis = np.sqrt(np.mean((p1[:, :kp] - p2[:, :kp]) ** 2, axis=-1) + np.float64(1e-8))
        return np.minimum(np.float64(0.45), dis * np.float64(0.85))

    def accumulate_tick(
        self, dt: float, credit: float, stored_gain: float, drive_drop: float, pain: float
    ) -> None:
        self._macro_elapsed += dt
        if credit > 0.0:
            self._macro_credit_acc += credit
            self._macro_stored_acc += stored_gain
        if drive_drop > 0.0:
            self._macro_drive_drop_acc += drive_drop
        if pain > self._macro_pain_acc:
            self._macro_pain_acc = pain

    def on_sleep_boundary(self) -> None:
        if self.buf_size > 0:
            last_idx = (self.buf_ptr - 1) % self.cap
            self.buf_done[last_idx] = True
        self._has_prev = False
        self._dwell_anchor_s = None
        self._dwell_time = 0.0
        self._macro_elapsed = 0.0
        self._macro_credit_acc = 0.0
        self._macro_stored_acc = 0.0
        self._macro_drive_drop_acc = 0.0
        self._macro_pain_acc = 0.0
        self.active_goal_idx = -1
        self.active_goal_timer = 0.0
        self._ou_noise[:] = 0.0

    def _compute_fresh_td_lambda(self, indices: np.ndarray, horizon: int = 8) -> np.ndarray:
        bs = int(indices.shape[0])
        step_r = np.zeros((horizon, bs), dtype=np.float64)
        step_vnext = np.zeros((horizon, bs), dtype=np.float64)
        step_done = np.zeros((horizon, bs), dtype=np.bool_)
        step_valid = np.zeros((horizon, bs), dtype=np.bool_)

        alive = np.ones((bs,), dtype=np.bool_)
        write_head = self.buf_ptr % self.cap
        ef = self._eq_free_steps()
        for h in range(horizon):
            cur = (indices + h) % self.cap
            if h > 0:
                alive &= cur != write_head
            if not np.any(alive):
                break
            step_valid[h] = alive
            step_r[h] = self.buf_r[cur] + self.buf_delayed[cur]
            step_done[h] = self.buf_done[cur]
            step_vnext[h] = self.v_tgt.forward(self.buf_xn[cur], engine=self.engine, eqprop_free_steps=ef)[:, 0]
            alive = alive & (~step_done[h])

        gam = self.GAMMA
        lam = self.TD_LAMBDA
        one_m_lam = np.float64(1.0) - lam
        g = np.zeros((bs,), dtype=np.float64)
        has_next = np.zeros((bs,), dtype=np.bool_)
        for h in range(horizon - 1, -1, -1):
            v_h = step_valid[h]
            if not np.any(v_h):
                continue
            r_h = step_r[h]
            d_h = step_done[h]
            vn_h = step_vnext[h]
            boot = np.where(has_next, one_m_lam * vn_h + lam * g, vn_h)
            g_new = r_h + np.where(d_h, np.float64(0.0), gam * boot)
            g = np.where(v_h, g_new, g)
            has_next = has_next | v_h
        return np.clip(g, np.float64(-0.2), np.float64(12.0))

    def _update_frontier_archive(
        self, s_now: np.ndarray, delta_s_max: float, now_time: float, credit: float
    ) -> int:
        if self.frontier_count > 0:
            self.frontier_visits[: self.frontier_count] *= np.float64(0.9985)
        idx = -1
        if self.frontier_count > 0:
            dists = np.linalg.norm(self.frontier_g[: self.frontier_count] - s_now[None, :], axis=1)
            nearest = int(np.argmin(dists))
            if float(dists[nearest]) <= 0.28:
                idx = nearest
        if idx < 0:
            if self.frontier_count < self.frontier_cap:
                idx = self.frontier_count
                self.frontier_count += 1
            else:
                evict_score = self.frontier_visits - 8.0 * self.frontier_yield - 4.0 * self.frontier_rare
                idx = int(np.argmax(evict_score))
            self.frontier_g[idx] = s_now
            self.frontier_visits[idx] = 0.0
            self.frontier_rare[idx] = 0.0
            self.frontier_yield[idx] = 0.0
        else:
            self.frontier_g[idx] = np.float64(0.95) * self.frontier_g[idx] + np.float64(0.05) * s_now

        self.frontier_visits[idx] += np.float64(1.0)
        if delta_s_max > 0.40:
            self.frontier_rare[idx] = min(1.5, float(self.frontier_rare[idx]) + 0.35)
        self.recent_frontiers.append((now_time, idx))
        if len(self.recent_frontiers) > 64:
            self.recent_frontiers.pop(0)

        if credit > 0.02:
            for t_v, f_idx in self.recent_frontiers:
                age = now_time - t_v
                if 0.0 <= age <= 15.0:
                    w_age = math.exp(-age / 6.0)
                    self.frontier_yield[f_idx] = min(
                        3.0, float(self.frontier_yield[f_idx]) + 0.35 * credit * w_age
                    )
        if 0 <= self.active_goal_idx < self.frontier_count:
            if float(np.linalg.norm(s_now - self.frontier_g[self.active_goal_idx])) < 0.26:
                self.frontier_goals_reached += 1
                self.active_goal_idx = -1
                self.active_goal_timer = 0.0
        return idx

    def _record_and_link_macro_events(
        self,
        now_time: float,
        replay_idx: int,
        s_prev: np.ndarray,
        s_now: np.ndarray,
        credit: float,
        frontier_prev_idx: int,
    ) -> Optional[int]:
        ds = s_now - s_prev
        min_ds = float(np.min(ds))
        max_ds = float(np.max(ds))
        linked_idx: Optional[int] = None

        if min_ds < -0.45 and (credit <= 0.02 or max_ds > 0.35):
            self.event_log.append(
                {
                    "time": now_time,
                    "replay_idx": replay_idx,
                    "s_prev": s_prev.copy(),
                    "s_now": s_now.copy(),
                    "ds": ds.copy(),
                    "min_ds": min_ds,
                    "frontier_prev": frontier_prev_idx,
                    "credited": False,
                }
            )
            if len(self.event_log) > self.event_log_cap:
                self.event_log.pop(0)

        if credit >= 0.18:
            is_windfall = self.meal_count >= 3 and credit > 1.50 * max(0.24, self.mean_meal_credit)
            if is_windfall and self.event_log:
                best_ev = None
                best_sim = 0.72
                for ev in reversed(self.event_log):
                    age = now_time - ev["time"]
                    if age < 14.0:
                        continue
                    if age > 600.0:
                        break
                    if ev["credited"] or ev["min_ds"] >= -0.45:
                        continue
                    mask = np.abs(ev["ds"]) < 0.25
                    c_ev = ev["s_now"][mask]
                    c_now = s_now[mask]
                    if int(np.sum(c_ev > 0.30)) < 2:
                        continue
                    n_ev = float(np.linalg.norm(c_ev))
                    n_now = float(np.linalg.norm(c_now))
                    if n_ev < 0.45 or n_now < 0.45:
                        continue
                    sim = float(np.dot(c_ev, c_now) / (n_ev * n_now + 1e-8))
                    if sim > best_sim:
                        best_sim = sim
                        best_ev = ev
                if best_ev is not None:
                    best_ev["credited"] = True
                    r_idx = best_ev["replay_idx"]
                    if abs(float(self.buf_time[r_idx]) - best_ev["time"]) < 1.0:
                        bonus = float(min(5.5, 6.5 * credit))
                        self.buf_delayed[r_idx] = max(float(self.buf_delayed[r_idx]), bonus)
                        if r_idx not in self.pos_indices:
                            self.pos_indices.append(r_idx)
                        fp = best_ev["frontier_prev"]
                        if 0 <= fp < self.frontier_count:
                            self.frontier_yield[fp] = min(3.5, float(self.frontier_yield[fp]) + 1.6 * credit)
                        self.delayed_credit_links += 1
                        linked_idx = r_idx

            self.meal_count += 1
            self.last_meal_time = now_time
            if self.meal_count == 1:
                self.mean_meal_credit = credit
            else:
                self.mean_meal_credit = 0.90 * self.mean_meal_credit + 0.10 * credit
        return linked_idx

    def _select_frontier_goal(
        self, s_now: np.ndarray, require_rare: bool = False, min_dist: float = 0.40
    ) -> int:
        if self.frontier_count < 2:
            return -1
        dists = np.linalg.norm(self.frontier_g[: self.frontier_count] - s_now[None, :], axis=1)
        eligible = dists > min_dist
        if require_rare:
            interesting = (
                (self.frontier_rare[: self.frontier_count] > 0.30)
                | (self.frontier_yield[: self.frontier_count] > 0.25)
                | (self.frontier_visits[: self.frontier_count] < 6.0)
            )
            eligible &= interesting
        if not np.any(eligible):
            return -1
        scores = (
            (1.0 + 1.2 * self.frontier_rare[: self.frontier_count])
            / np.sqrt(1.0 + self.frontier_visits[: self.frontier_count])
            + 1.8 * self.frontier_yield[: self.frontier_count]
            + 0.25 * self.rng.uniform(0.0, 1.0, size=(self.frontier_count,)).astype(np.float64)
        )
        scores = np.where(eligible, scores, -1e9)
        return int(np.argmax(scores))

    def _sample_critic_batch(self, batch_size: int) -> np.ndarray:
        n = self.buf_size
        idx = np.empty((batch_size,), dtype=np.int32)
        n_rec = int(batch_size * 0.45)
        n_pos = int(batch_size * 0.25) if len(self.pos_indices) >= 2 else 0
        n_uni = batch_size - n_rec - n_pos

        rec_win = min(n, 2400)
        offs = self.rng.integers(1, rec_win + 1, size=(n_rec,))
        idx[:n_rec] = (self.buf_ptr - offs) % self.cap

        if n_pos > 0:
            p_arr = np.asarray(self.pos_indices, dtype=np.int32)
            if len(p_arr) > 40:
                n_rp = int(n_pos * 0.65)
                chosen = np.concatenate(
                    [
                        p_arr[-40:][self.rng.integers(0, 40, size=(n_rp,))],
                        p_arr[self.rng.integers(0, len(p_arr), size=(n_pos - n_rp,))],
                    ]
                )
            else:
                chosen = p_arr[self.rng.integers(0, len(p_arr), size=(n_pos,))]
            back = self.rng.integers(0, 24, size=(n_pos,))
            cand = (chosen - back) % self.cap
            if n < self.cap:
                cand = np.clip(cand, 0, n - 1)
            idx[n_rec : n_rec + n_pos] = cand

        if n_uni > 0:
            idx[n_rec + n_pos :] = self.rng.integers(0, n, size=(n_uni,))
        return idx

    def _train_v_q_actor_on_indices(
        self,
        q_idx: np.ndarray,
        curiosity_scale: float = 0.01,
        target_entropy_override: Optional[float] = None,
        update_actor: bool = True,
        tau_v: float = 0.025,
    ) -> None:
        bs = int(q_idx.shape[0])
        x_b = self.buf_x[q_idx]
        a_b = self.buf_a[q_idx]
        xn_b = self.buf_xn[q_idx]
        done_b = self.buf_done[q_idx]
        r_1 = self.buf_r[q_idx] + self.buf_delayed[q_idx]

        if curiosity_scale > 0.0:
            u_epi = self._predict_epistemic(x_b, a_b)
            r_1 = r_1 + np.float64(curiosity_scale) * u_epi

        eng = self.engine
        fb = self.feedback_mode
        opt = self.optimizer_mode
        rsteps = self.relax_steps
        cnoise = self.conductance_noise
        bprec = self.bit_precision
        ef = self._eq_free_steps()
        sample_diag = (self.total_updates % 12 == 0)

        # 1. Local-Learning Linear-Skip State Critic V(x)
        y_v = self._compute_fresh_td_lambda(q_idx, horizon=8)
        v_pred = self.v_net.forward(x_b, engine=eng, eqprop_free_steps=ef, track_ema=True)[:, 0]
        lv, gv = _huber_grad(v_pred, y_v, delta=1.5)
        gv_col = gv[:, None]
        if sample_diag:
            # Read-only reference alignment BEFORE weights mutate (strictly diagnostic!)
            v_grads_loc, v_diag = self.v_net.learn_step(
                x_b, gv_col, 4.5e-3, 2.6e-3, eng, fb, opt, rsteps, self.rng, cnoise, bprec, record_diag=True
            )
            self.last_fe_trace = v_diag.get("fe_trace", self.last_fe_trace)
            self.last_layer_energies = v_diag.get("layer_energies", self.last_layer_energies)
            self.last_cos_v = _observer_read_only_ref_cosine(self.v_net.mlp, x_b, gv_col, v_grads_loc, eng)
        else:
            self.v_net.learn_step(
                x_b, gv_col, 4.5e-3, 2.6e-3, eng, fb, opt, rsteps, self.rng, cnoise, bprec, record_diag=False
            )
        self.last_v_loss = lv

        # 2. Local-Learning Twin 1-Step Critics Q1(x, a), Q2(x, a)
        v_next = self.v_tgt.forward(xn_b, engine=eng, eqprop_free_steps=ef)[:, 0]
        y_1 = np.clip(
            r_1 + np.where(done_b, np.float64(0.0), self.GAMMA * v_next),
            np.float64(-0.2),
            np.float64(12.0),
        )
        xa_b = np.concatenate([x_b, a_b], axis=-1)
        q1_pred = self.q1.forward(xa_b, engine=eng, eqprop_free_steps=ef, track_ema=True)[:, 0]
        q2_pred = self.q2.forward(xa_b, engine=eng, eqprop_free_steps=ef, track_ema=True)[:, 0]
        lq1, gq1 = _huber_grad(q1_pred, y_1, delta=1.5)
        lq2, gq2 = _huber_grad(q2_pred, y_1, delta=1.5)
        _, q1_grads, _ = self.q1.learn_step(
            xa_b, gq1[:, None], 2.6e-3, eng, fb, opt, rsteps, self.rng, cnoise, bprec
        )
        self.q2.learn_step(xa_b, gq2[:, None], 2.6e-3, eng, fb, opt, rsteps, self.rng, cnoise, bprec)
        if sample_diag:
            self.last_cos_q = _observer_read_only_ref_cosine(self.q1, xa_b, gq1[:, None], q1_grads, eng)
        self.last_q_loss = 0.5 * (lq1 + lq2)

        # 3. Coupled Local Actor-Critic Junction (ZERO backprop through Q1/Q2!)
        if update_actor:
            act_pi, logp_pi, mu, std, eps, th, t_ls = self._actor_sample(x_b, track_ema=True, deterministic=False)
            xapi = np.concatenate([x_b, act_pi], axis=-1)
            q1_pi = self.q1.forward(xapi, engine=eng, eqprop_free_steps=ef, track_ema=False)[:, 0]
            q2_pi = self.q2.forward(xapi, engine=eng, eqprop_free_steps=ef, track_ema=False)[:, 0]
            use_q1 = q1_pi <= q2_pi
            q_min = np.where(use_q1, q1_pi, q2_pi)

            inv_bs = np.float64(1.0 / float(bs))
            alpha_f = np.float64(self.alpha)
            self.last_actor_loss = float(np.mean(alpha_f * logp_pi - q_min))

            # Local voltage relaxation inside Q1 & Q2 (weights frozen) delivers physical
            # input-junction current directly to the action axons!
            g_q1_out = np.where(use_q1, -inv_bs, np.float64(0.0))[:, None]
            g_q2_out = np.where(~use_q1, -inv_bs, np.float64(0.0))[:, None]
            _, gxa1, _ = self.q1.compute_local_updates(xapi, g_q1_out, eng, fb, rsteps)
            _, gxa2, _ = self.q2.compute_local_updates(xapi, g_q2_out, eng, fb, rsteps)
            g_act = gxa1[:, self.d_x :] + gxa2[:, self.d_x :]

            # Local axon-terminal squash & homeostatic entropy current into Actor output pins
            sech2 = np.float64(1.0) - th * th
            d_squash_du = (np.float64(2.0) * th * sech2) / (sech2 + np.float64(1e-6))
            g_u_from_q = g_act * self.ACT_SCALE * sech2
            g_mu = g_u_from_q + (alpha_f * inv_bs) * d_squash_du
            g_log_std = g_u_from_q * (std * eps) + (alpha_f * inv_bs) * (-np.float64(1.0) + d_squash_du * (std * eps))
            half_span = np.float64(0.5) * (self.LOG_STD_MAX - self.LOG_STD_MIN)
            g_log_std_raw = g_log_std * half_span * (np.float64(1.0) - t_ls * t_ls)
            g_actor_raw = np.concatenate([g_mu, g_log_std_raw], axis=-1)

            _, act_grads, _ = self.actor.learn_step(
                x_b, g_actor_raw, 2.0e-3, eng, fb, opt, rsteps, self.rng, cnoise, bprec
            )
            if sample_diag:
                self.last_cos_actor = _observer_read_only_ref_cosine(self.actor, x_b, g_actor_raw, act_grads, eng)

            h_tgt = target_entropy_override if target_entropy_override is not None else self.base_target_entropy
            g_alpha = float(np.mean(-(logp_pi + np.float64(h_tgt))))
            self.alpha_step += 1
            if opt == "adam":
                self.m_alpha = 0.9 * self.m_alpha + 0.1 * g_alpha
                self.v_alpha = 0.999 * self.v_alpha + 0.001 * (g_alpha * g_alpha)
                m_hat = self.m_alpha / (1.0 - 0.9 ** self.alpha_step)
                v_hat = self.v_alpha / (1.0 - 0.999 ** self.alpha_step)
                step_a = 5.0e-4 * m_hat / (math.sqrt(v_hat) + 1e-7)
            else:
                step_a = 5.0e-4 * max(-2.0, min(2.0, g_alpha))
            self.log_alpha = float(max(math.log(0.004), min(math.log(0.045), self.log_alpha - step_a)))

        self.v_tgt.copy_from(self.v_net, tau_v)

        if sample_diag:
            if fb == "kolen_pollack":
                self.last_kp_align = (
                    self.v_net.mlp.mean_kp_alignment()
                    + self.q1.mean_kp_alignment()
                    + self.actor.mean_kp_alignment()
                    + self.dyn_1.mean_kp_alignment()
                ) / 4.0
            else:
                self.last_kp_align = 1.0

    def _on_caloric_swr(self, end_idx: int, curiosity_scale: float = 0.01) -> None:
        if self.buf_size < 48:
            return
        max_len = min(24, self.buf_size - 2)
        seq = []
        for b in range(max_len):
            c = (end_idx - b) % self.cap
            if b > 0 and self.buf_done[c]:
                break
            seq.append(c)
        if not seq:
            return
        seq_arr = np.asarray(seq, dtype=np.int32)
        for k_pass in range(3):
            anchors = self.rng.integers(0, self.buf_size, size=(24,), dtype=np.int32)
            q_idx = np.concatenate([seq_arr, anchors])
            self.total_updates += 1
            self._train_v_q_actor_on_indices(
                q_idx, curiosity_scale=curiosity_scale, update_actor=(k_pass == 2), tau_v=0.06
            )

    def _train_step(
        self,
        batch_size: int = 48,
        curiosity_scale: float = 0.01,
        target_entropy_override: Optional[float] = None,
        train_aux: bool = True,
    ) -> None:
        if self.buf_size < max(batch_size + 12, 64):
            return
        self.total_updates += 1
        q_idx = self._sample_critic_batch(batch_size)
        self._train_v_q_actor_on_indices(
            q_idx,
            curiosity_scale=curiosity_scale,
            target_entropy_override=target_entropy_override,
            update_actor=True,
            tau_v=0.025,
        )

        if train_aux:
            eng = self.engine
            fb = self.feedback_mode
            opt = self.optimizer_mode
            rsteps = self.relax_steps
            cnoise = self.conductance_noise
            bprec = self.bit_precision
            ef = self._eq_free_steps()

            wm_idx = self._sample_critic_batch(batch_size)
            valid_wm = ~self.buf_done[wm_idx]
            if int(np.sum(valid_wm)) >= 8:
                wm_idx = wm_idx[valid_wm]
                x_w = self.buf_x[wm_idx]
                a_w = self.buf_a[wm_idx]
                ds_true = self.DS_SCALE * (self.buf_sn[wm_idx] - self.buf_s[wm_idx])
                dp_true = self.buf_pn[wm_idx] - self.buf_p[wm_idx]
                r_true = (self.buf_r[wm_idx] + self.buf_delayed[wm_idx])[:, None]
                y_dyn = np.concatenate([ds_true, dp_true, r_true], axis=-1)
                xaw = np.concatenate([x_w, a_w], axis=-1)
                p1 = self.dyn_1.forward(xaw, engine=eng, eqprop_free_steps=ef, track_ema=True)
                p2 = self.dyn_2.forward(xaw, engine=eng, eqprop_free_steps=ef, track_ema=True)
                l1, gd1 = _huber_grad(p1, y_dyn, delta=0.5)
                l2, gd2 = _huber_grad(p2, y_dyn, delta=0.5)
                _, d1_grads, _ = self.dyn_1.learn_step(
                    xaw, gd1, 3.2e-3, eng, fb, opt, rsteps, self.rng, cnoise, bprec
                )
                self.dyn_2.learn_step(xaw, gd2, 3.2e-3, eng, fb, opt, rsteps, self.rng, cnoise, bprec)
                if self.total_updates % 12 == 0:
                    self.last_cos_dyn = _observer_read_only_ref_cosine(self.dyn_1, xaw, gd1, d1_grads, eng)
                self.last_wm_loss = 0.5 * (l1 + l2)

            # GCSL / Hindsight Experience Replay supervised local learning
            h_idx = self.rng.integers(0, self.buf_size, size=(batch_size,))
            g_her = np.empty((batch_size, self.k), dtype=np.float64)
            for bi in range(batch_size):
                cur = int(h_idx[bi])
                delta = int(self.rng.integers(1, 16))
                for _ in range(delta):
                    if self.buf_done[cur]:
                        break
                    nxt = (cur + 1) % self.cap
                    if nxt == (self.buf_ptr % self.cap):
                        break
                    cur = nxt
                g_her[bi] = self.buf_sn[cur]
            s_h = self.buf_s[h_idx]
            p_h = self.buf_p[h_idx]
            a_h = self.buf_a[h_idx]
            g_in = np.concatenate([s_h, p_h, g_her, g_her - s_h], axis=-1)
            raw_g = self.gcsl.forward(g_in, engine=eng, eqprop_free_steps=ef, track_ema=True)
            th_g = np.tanh(raw_g)
            a_g_pred = self.ACT_SCALE * th_g
            l_gcsl, g_ag = _huber_grad(a_g_pred, a_h, delta=0.5)
            g_raw = g_ag * self.ACT_SCALE * _tanh_prime_from_act(th_g)
            self.gcsl.learn_step(g_in, g_raw, 2.5e-3, eng, fb, opt, rsteps, self.rng, cnoise, bprec)
            self.last_gcsl_loss = l_gcsl

    def step_control(
        self,
        now_time: float,
        s_fast: List[float],
        s_mem_med: List[float],
        s_mem_slow: List[float],
        s_delta_mem: List[float],
        proprio: List[float],
        e_fast: float,
        e_slow: float,
        h_star: float,
        executed_setpoint: List[float],
        serotonin: float = 0.60,
    ) -> Tuple[Optional[List[float]], bool]:
        s_now = np.asarray(s_fast, dtype=np.float64)
        p_now = np.asarray(proprio, dtype=np.float64)

        credit = self._macro_credit_acc
        stored_gain = self._macro_stored_acc
        drive_drop = self._macro_drive_drop_acc
        pain = self._macro_pain_acc
        elapsed = self._macro_elapsed
        self._macro_elapsed = 0.0
        self._macro_credit_acc = 0.0
        self._macro_stored_acc = 0.0
        self._macro_drive_drop_acc = 0.0
        self._macro_pain_acc = 0.0

        if credit > 0.02:
            self._no_credit_time = 0.0
            self._dwell_anchor_s = s_now.copy()
            self._dwell_time = 0.0
        else:
            self._no_credit_time += elapsed
            if self._dwell_anchor_s is None or float(np.linalg.norm(s_now - self._dwell_anchor_s)) > 0.07:
                self._dwell_anchor_s = s_now.copy()
                self._dwell_time = 0.0
            else:
                self._dwell_time += elapsed

        x_now = self.build_input(
            s_fast, s_mem_med, s_mem_slow, s_delta_mem, proprio, e_fast, e_slow, h_star
        )
        delta_s_max = float(np.max(np.abs(s_now - self._prev_s))) if self._prev_s is not None else 0.0
        prev_frontier = self.recent_frontiers[-1][1] if self.recent_frontiers else -1
        if not self.plasticity_frozen:
            self._update_frontier_archive(s_now, delta_s_max, now_time, credit)

        ef = self._eq_free_steps()
        self.last_td_error = 0.0
        if (
            self._has_prev
            and self._prev_x is not None
            and self._prev_s is not None
            and self._prev_p is not None
            and self._prev_a is not None
        ):
            if credit > 0.0:
                hunger = max(0.0, h_star - e_fast) + 0.45 * max(0.0, h_star - e_slow)
                satiety_sat = min(
                    1.0,
                    max(0.0, (e_fast - 0.90) / 0.06) * max(0.0, (e_slow - 0.90) / 0.06),
                )
                taste_gain = 0.65 + 2.15 * (1.0 - satiety_sat)
                r_ext = (
                    taste_gain * credit
                    + 5.2 * stored_gain
                    + 2.2 * credit * min(1.0, hunger / 0.35)
                    + 2.0 * drive_drop
                )
            else:
                r_ext = 0.0
            r_ext -= 0.12 * pain

            v_prev_t = float(self.v_tgt.forward(self._prev_x[None, :], engine=self.engine, eqprop_free_steps=ef)[0, 0])
            v_now_t = float(self.v_tgt.forward(x_now[None, :], engine=self.engine, eqprop_free_steps=ef)[0, 0])
            td_fast = r_ext + float(self.GAMMA) * v_now_t - v_prev_t
            self.last_td_error = max(-0.6, min(1.4, td_fast))

            if not self.plasticity_frozen:
                idx = self.buf_ptr
                self.buf_x[idx] = self._prev_x
                self.buf_s[idx] = self._prev_s
                self.buf_p[idx] = self._prev_p
                self.buf_xn[idx] = x_now
                self.buf_sn[idx] = s_now
                self.buf_pn[idx] = p_now
                self.buf_a[idx] = self._prev_a
                self.buf_r[idx] = np.float64(r_ext)
                self.buf_delayed[idx] = np.float64(0.0)
                self.buf_done[idx] = False
                self.buf_time[idx] = np.float64(now_time)

                salient_win = r_ext > 0.14
                if salient_win:
                    if idx not in self.pos_indices:
                        self.pos_indices.append(idx)
                    if len(self.pos_indices) > 1000:
                        self.pos_indices.pop(0)
                elif idx in self.pos_indices:
                    self.pos_indices.remove(idx)

                linked_idx = self._record_and_link_macro_events(
                    now_time=now_time,
                    replay_idx=idx,
                    s_prev=self._prev_s,
                    s_now=s_now,
                    credit=credit,
                    frontier_prev_idx=prev_frontier,
                )

                self.buf_ptr = (self.buf_ptr + 1) % self.cap
                self.buf_size = min(self.cap, self.buf_size + 1)
                self.total_macro_steps += 1

                sated = e_fast >= 0.90 and e_slow >= 0.90
                stalled = (self._dwell_time >= 4.5 and self._no_credit_time >= 8.0) or (self._no_credit_time >= 16.0)
                cur_scale = 0.04 if (sated or stalled) else 0.008
                h_tgt = (-0.25 * float(self.p)) if (stalled or sated) else self.base_target_entropy

                if salient_win:
                    self._on_caloric_swr(idx, curiosity_scale=cur_scale)
                if linked_idx is not None:
                    self._on_caloric_swr(linked_idx, curiosity_scale=cur_scale)
                if (not salient_win) and linked_idx is None and self.total_macro_steps % 2 == 0:
                    self._train_step(
                        batch_size=48,
                        curiosity_scale=cur_scale,
                        target_entropy_override=h_tgt,
                        train_aux=(self.total_macro_steps % 4 == 0),
                    )

        # Correlated OU exploration
        ou_rho = np.float64(0.76)
        ou_sig = np.float64(math.sqrt(1.0 - 0.76 * 0.76))
        self._ou_noise = ou_rho * self._ou_noise + ou_sig * self.rng.standard_normal((self.p,)).astype(np.float64)

        self._sweep_timer -= elapsed
        if self._sweep_timer <= 0.0 or pain > 0.08 or credit > 0.02:
            vec = self.rng.uniform(-0.92, 0.92, size=(self.p,)).astype(np.float64)
            vnorm = float(np.linalg.norm(vec))
            if vnorm < 0.80:
                vec = np.clip(vec * np.float64(0.88 / max(vnorm, 1e-4)), -self.ACT_SCALE, self.ACT_SCALE)
            self._ou_sweep = vec
            self._sweep_timer = float(self.rng.uniform(0.85, 1.85))

        true_deadlock = self._dwell_time >= 4.5 and self._no_credit_time >= 9.0
        deeply_sated = e_fast >= 0.94 and e_slow >= 0.94
        urgent_hungry = e_fast < 0.50 or e_slow < 0.35

        if self.active_goal_idx >= 0:
            self.active_goal_timer += elapsed
            if self.active_goal_timer >= 2.2 or urgent_hungry or (credit > 0.02 and not deeply_sated):
                self.active_goal_idx = -1
                self.active_goal_timer = 0.0
                if true_deadlock:
                    self._dwell_time = 0.0
                    self._dwell_anchor_s = s_now.copy()

        if (
            self.active_goal_idx < 0
            and (true_deadlock or (deeply_sated and not urgent_hungry and self.rng.random() < 0.04))
            and self.frontier_count >= 3
        ):
            self.active_goal_idx = self._select_frontier_goal(
                s_now, require_rare=(deeply_sated and not true_deadlock)
            )
            self.active_goal_timer = 0.0

        g_out: Optional[List[float]] = None
        active = self.is_ready()
        if active:
            if true_deadlock and 0 <= self.active_goal_idx < self.frontier_count:
                g_vec = self.frontier_g[self.active_goal_idx]
                g_in = np.concatenate([s_now, p_now, g_vec, g_vec - s_now], axis=-1)[None, :]
                a_gcsl = self.ACT_SCALE * np.tanh(
                    self.gcsl.forward(g_in, engine=self.engine, eqprop_free_steps=ef)[0]
                )
                a_chosen = np.clip(a_gcsl + np.float64(0.18) * self._ou_noise, -self.ACT_SCALE, self.ACT_SCALE)
            else:
                base_k = 9
                k_cand = base_k + 2 * self.p
                x_rep = np.repeat(x_now[None, :], k_cand, axis=0)
                a_cands, _, mu0, std0, _, _, _ = self._actor_sample(x_rep, track_ema=False, deterministic=False)
                a_mu = self.ACT_SCALE * np.tanh(mu0[0])
                a_cands[0] = a_mu
                a_cands[1] = np.clip(a_mu + np.float64(0.45) * std0[0] * self._ou_noise, -self.ACT_SCALE, self.ACT_SCALE)
                a_cands[2] = self._prev_a if self._prev_a is not None else a_mu
                a_cands[3] = self._ou_sweep
                a_cands[7] = -self._ou_sweep
                if 0 <= self.active_goal_idx < self.frontier_count:
                    g_vec = self.frontier_g[self.active_goal_idx]
                    g_in = np.concatenate([s_now, p_now, g_vec, g_vec - s_now], axis=-1)[None, :]
                    a_cands[8] = self.ACT_SCALE * np.tanh(
                        self.gcsl.forward(g_in, engine=self.engine, eqprop_free_steps=ef)[0]
                    )
                else:
                    a_cands[8] = np.clip(a_mu + np.float64(0.75) * self._ou_sweep, -self.ACT_SCALE, self.ACT_SCALE)
                for j in range(self.p):
                    ap = a_mu.copy()
                    am = a_mu.copy()
                    ap[j] = np.float64(0.90)
                    am[j] = np.float64(-0.90)
                    a_cands[base_k + 2 * j] = ap
                    a_cands[base_k + 2 * j + 1] = am

                xa_c = np.concatenate([x_rep, a_cands], axis=-1)
                q_mf = np.minimum(
                    self.q1.forward(xa_c, engine=self.engine, eqprop_free_steps=ef)[:, 0],
                    self.q2.forward(xa_c, engine=self.engine, eqprop_free_steps=ef)[:, 0],
                )
                x_1, r_1, epi_1 = self._imagine_step(x_rep, a_cands)
                a_1 = np.float64(0.55) * a_cands + np.float64(0.45) * self._actor_mean(x_1)
                x_2, r_2, epi_2 = self._imagine_step(x_1, a_1)
                v_2 = self.v_net.forward(x_2, engine=self.engine, eqprop_free_steps=ef)[:, 0]
                q_mb = r_1 + self.GAMMA * r_2 + (self.GAMMA * self.GAMMA) * v_2

                u_epi = np.float64(0.5) * (epi_1 + epi_2)
                self.last_epistemic = float(np.mean(u_epi))

                wm_conf = max(0.0, min(1.0, 1.0 - self.last_wm_loss / 0.16))
                w_mb = np.float64(0.65 * wm_conf)
                q_plan = (np.float64(1.0) - w_mb) * q_mf + w_mb * q_mb
                self.last_v_est = float(np.max(q_plan))

                beta_e = 0.12 if deeply_sated else (0.02 if urgent_hungry else 0.05)
                sc_c = q_plan + np.float64(beta_e) * u_epi

                q_spread = float(np.max(q_plan) - np.min(q_plan))
                if (not self.plasticity_frozen) and q_spread < 0.04 and self._no_credit_time > 2.2:
                    a_chosen = np.clip(
                        np.float64(0.25) * a_cands[int(np.argmax(sc_c))] + np.float64(0.75) * self._ou_sweep,
                        -self.ACT_SCALE,
                        self.ACT_SCALE,
                    )
                else:
                    best_i = int(np.argmax(q_plan if self.plasticity_frozen else sc_c))
                    a_best = a_cands[best_i]
                    if self.plasticity_frozen:
                        noise_scale = 0.0
                    else:
                        noise_scale = 0.07 if (len(self.pos_indices) > 20 and self._no_credit_time < 6.0) else 0.16
                    a_chosen = np.clip(
                        a_best + np.float64(noise_scale) * self._ou_noise,
                        -self.ACT_SCALE,
                        self.ACT_SCALE,
                    )

            self.last_action = a_chosen
            g_out = [float(v) for v in a_chosen]
            next_prev_a = a_chosen.copy()
        else:
            next_prev_a = np.asarray(executed_setpoint, dtype=np.float64)

        self._has_prev = True
        self._prev_x = x_now
        self._prev_s = s_now
        self._prev_p = p_now
        self._prev_a = next_prev_a
        return g_out, active

    def on_nrem_sleep(self) -> None:
        self.on_sleep_boundary()
        if self.plasticity_frozen or self.buf_size < 128:
            return
        for i in range(24):
            self._train_step(batch_size=48, curiosity_scale=0.015, train_aux=(i % 2 == 0))

        rec = 0
        for net in (self.actor, self.v_net, self.q1, self.q2, self.dyn_1, self.dyn_2, self.gcsl):
            rec += net.sleep_hygiene(self.rng, 0.9985)
        self.recycled_units_total += rec

    def export_state(
        self, max_replay: int = 512, precision: str = "f64", include_opt: bool = True
    ) -> Dict[str, Any]:
        fc = int(self.frontier_count)
        n_keep = min(int(self.buf_size), max(0, int(max_replay)))
        replay_pack: Optional[Dict[str, Any]] = None
        if n_keep > 0:
            if self.buf_size < self.cap:
                start_i = self.buf_size - n_keep
                order = np.arange(start_i, self.buf_size, dtype=np.int32)
            else:
                order = (self.buf_ptr - n_keep + np.arange(n_keep, dtype=np.int32)) % self.cap
            old_to_new = {int(old_idx): new_i for new_i, old_idx in enumerate(order)}
            pos_mapped = [old_to_new[p] for p in self.pos_indices if int(p) in old_to_new]
            replay_pack = {
                "n": n_keep,
                "x": _pack_arr(self.buf_x[order], precision),
                "s": _pack_arr(self.buf_s[order], precision),
                "p": _pack_arr(self.buf_p[order], precision),
                "xn": _pack_arr(self.buf_xn[order], precision),
                "sn": _pack_arr(self.buf_sn[order], precision),
                "pn": _pack_arr(self.buf_pn[order], precision),
                "a": _pack_arr(self.buf_a[order], precision),
                "r": _pack_arr(self.buf_r[order], precision),
                "delayed": _pack_arr(self.buf_delayed[order], precision),
                "done": _pack_arr(self.buf_done[order], precision),
                "time": _pack_arr(self.buf_time[order], precision),
                "pos_indices": pos_mapped,
            }
        return {
            "analog_cortex": True,
            "engine": self.engine,
            "feedback_mode": self.feedback_mode,
            "optimizer_mode": self.optimizer_mode,
            "relax_steps": int(self.relax_steps),
            "conductance_noise": float(self.conductance_noise),
            "bit_precision": int(self.bit_precision),
            "rng_state": int(self.rng._state),
            "log_alpha": float(self.log_alpha),
            "m_alpha": float(self.m_alpha),
            "v_alpha": float(self.v_alpha),
            "alpha_step": int(self.alpha_step),
            "total_macro_steps": int(self.total_macro_steps),
            "total_updates": int(self.total_updates),
            "recycled_units_total": int(self.recycled_units_total),
            "mean_meal_credit": float(self.mean_meal_credit),
            "meal_count": int(self.meal_count),
            "last_meal_time": float(self.last_meal_time),
            "delayed_credit_links": int(self.delayed_credit_links),
            "last_wm_loss": float(self.last_wm_loss),
            "frontier_count": fc,
            "frontier_goals_reached": int(self.frontier_goals_reached),
            "frontier_g": _pack_arr(self.frontier_g[:fc], precision),
            "frontier_visits": _pack_arr(self.frontier_visits[:fc], precision),
            "frontier_rare": _pack_arr(self.frontier_rare[:fc], precision),
            "frontier_yield": _pack_arr(self.frontier_yield[:fc], precision),
            "actor": self.actor.export_state(precision, include_opt),
            "v_net": self.v_net.export_state(precision, include_opt),
            "v_tgt": self.v_tgt.export_state(precision, include_opt),
            "q1": self.q1.export_state(precision, include_opt),
            "q2": self.q2.export_state(precision, include_opt),
            "dyn_1": self.dyn_1.export_state(precision, include_opt),
            "dyn_2": self.dyn_2.export_state(precision, include_opt),
            "gcsl": self.gcsl.export_state(precision, include_opt),
            "replay": replay_pack,
        }

    def load_state(self, st: Dict[str, Any]) -> None:
        self.set_analog_config(
            engine=st.get("engine"),
            feedback_mode=st.get("feedback_mode"),
            optimizer_mode=st.get("optimizer_mode"),
            relax_steps=st.get("relax_steps"),
            conductance_noise=st.get("conductance_noise"),
            bit_precision=st.get("bit_precision"),
        )
        self.rng._state = int(st["rng_state"]) & 0xFFFFFFFF
        self.log_alpha = float(st["log_alpha"])
        self.m_alpha = float(st["m_alpha"])
        self.v_alpha = float(st["v_alpha"])
        self.alpha_step = int(st["alpha_step"])
        self.total_macro_steps = int(st["total_macro_steps"])
        self.total_updates = int(st["total_updates"])
        self.recycled_units_total = int(st.get("recycled_units_total", 0))
        self.mean_meal_credit = float(st.get("mean_meal_credit", 0.0))
        self.meal_count = int(st.get("meal_count", 0))
        self.last_meal_time = float(st.get("last_meal_time", -999.0))
        self.delayed_credit_links = int(st.get("delayed_credit_links", 0))
        self.last_wm_loss = float(st.get("last_wm_loss", 0.08))

        self.actor.load_state(st["actor"])
        self.v_net.load_state(st["v_net"])
        self.v_tgt.load_state(st["v_tgt"])
        self.q1.load_state(st["q1"])
        self.q2.load_state(st["q2"])
        self.dyn_1.load_state(st["dyn_1"])
        self.dyn_2.load_state(st["dyn_2"])
        self.gcsl.load_state(st["gcsl"])

        fc = int(st.get("frontier_count", 0))
        self.frontier_count = fc
        self.frontier_goals_reached = int(st.get("frontier_goals_reached", 0))
        if fc > 0:
            self.frontier_g[:fc] = _unpack_arr(st["frontier_g"])
            self.frontier_visits[:fc] = _unpack_arr(st["frontier_visits"])
            self.frontier_rare[:fc] = _unpack_arr(st["frontier_rare"])
            self.frontier_yield[:fc] = _unpack_arr(st["frontier_yield"])

        rp = st.get("replay")
        self.buf_ptr = 0
        self.buf_size = 0
        self.pos_indices = []
        if rp is not None and int(rp.get("n", 0)) > 0:
            n = min(self.cap, int(rp["n"]))
            self.buf_x[:n] = _unpack_arr(rp["x"])[:n]
            self.buf_s[:n] = _unpack_arr(rp["s"])[:n]
            self.buf_p[:n] = _unpack_arr(rp["p"])[:n]
            self.buf_xn[:n] = _unpack_arr(rp["xn"])[:n]
            self.buf_sn[:n] = _unpack_arr(rp["sn"])[:n]
            self.buf_pn[:n] = _unpack_arr(rp["pn"])[:n]
            self.buf_a[:n] = _unpack_arr(rp["a"])[:n]
            self.buf_r[:n] = _unpack_arr(rp["r"])[:n]
            self.buf_delayed[:n] = _unpack_arr(rp["delayed"])[:n]
            self.buf_done[:n] = _unpack_arr(rp["done"], as_bool=True)[:n]
            self.buf_time[:n] = _unpack_arr(rp["time"])[:n]
            self.buf_size = n
            self.buf_ptr = n % self.cap
            self.pos_indices = [int(i) for i in rp.get("pos_indices", []) if 0 <= int(i) < n]

        self._has_prev = False
        self._prev_x = None
        self._prev_s = None
        self._prev_p = None
        self._prev_a = None
        self._ou_noise[:] = 0.0
        self._ou_sweep[:] = 0.0
        self._sweep_timer = 0.0
        self._dwell_anchor_s = None
        self._dwell_time = 0.0
        self._no_credit_time = 0.0
        self._macro_elapsed = 0.0
        self._macro_credit_acc = 0.0
        self._macro_stored_acc = 0.0
        self._macro_drive_drop_acc = 0.0
        self._macro_pain_acc = 0.0

    def param_count(self) -> int:
        total = 0
        for mlp in (self.actor, self.v_net.mlp, self.q1, self.q2, self.dyn_1, self.dyn_2, self.gcsl):
            for lay in (mlp.l1, mlp.l2, mlp.l3):
                total += int(lay.w.size + lay.b.size)
        total += int(self.v_net.lin.w.size + self.v_net.lin.b.size)
        return total

    def inspect(self) -> Dict[str, Any]:
        cos_mean = (self.last_cos_v + self.last_cos_q + self.last_cos_actor + self.last_cos_dyn) / 4.0
        return {
            "active": self.is_ready(),
            "analog_cortex": True,
            "engine": self.engine,
            "feedback_mode": self.feedback_mode,
            "optimizer_mode": self.optimizer_mode,
            "relax_steps": self.relax_steps,
            "conductance_noise": self.conductance_noise,
            "bit_precision": self.bit_precision,
            "plasticity_frozen": self.plasticity_frozen,
            "param_count": self.param_count(),
            "buf_size": self.buf_size,
            "total_macro_steps": self.total_macro_steps,
            "total_updates": self.total_updates,
            "alpha": self.alpha,
            "last_v_est": self.last_v_est,
            "last_td_error": self.last_td_error,
            "frontier_count": self.frontier_count,
            "frontier_goals_reached": self.frontier_goals_reached,
            "active_goal_idx": self.active_goal_idx,
            "event_log_len": len(self.event_log),
            "delayed_credit_links": self.delayed_credit_links,
            "recycled_units": self.recycled_units_total,
            "last_epistemic": self.last_epistemic,
            "last_wm_loss": self.last_wm_loss,
            "last_q_loss": self.last_q_loss,
            "last_v_loss": self.last_v_loss,
            "last_actor_loss": self.last_actor_loss,
            "last_gcsl_loss": self.last_gcsl_loss,
            "free_energy_trace": list(self.last_fe_trace),
            "layer_energies": list(self.last_layer_energies),
            "cos_align_v": self.last_cos_v,
            "cos_align_q": self.last_cos_q,
            "cos_align_actor": self.last_cos_actor,
            "cos_align_dyn": self.last_cos_dyn,
            "cos_align_mean": cos_mean,
            "kp_fb_align": self.last_kp_align,
        }
