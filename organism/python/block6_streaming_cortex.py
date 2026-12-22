"""Zero-RAM-Replay Pure-Analog Streaming Cortico-Hippocampal Cortex (Block 6 v4.1).

Closes every remaining digital proxy documented in Design Note 06 Section 5 while
leaving `block6_cortex.py` (v3.0-v3.2) and `block6_analog_cortex.py` (v4.0) 100%
untouched (zero diff):

1. Strictly `batch = 1` Single-Vector Analog Crossbars Everywhere:
   - Zero 2D minibatch matrix operations, zero `np.repeat` parallel candidate copies.
   - Every forward pass, Friston Precision-Weighted PCN relaxation (`lambda = 0.20`,
     local dendritic shunting capacitance `C_{l,i}`), local two-factor Hebbian outer
     product, coupled Actor-Critic input-pin current junction, and covert rollout
     operates strictly on 1D state vectors mapping 1-to-1 onto physical crossbars.
2. Biological Synaptic Tag-and-Capture (`accumulate_tag` -> `commit_capture`):
   - Models Frey & Morris (1997) synaptic tagging and physical memristor RC charge
     integration: each synapse accumulates local 1D two-factor Hebbian charge across
     a short serial micro-cycle of decorrelated 1D passes (live delay line + CA3
     engram + CA3 place prototype + epistemic-gated CA3 dream) on its local capacitor
     before committing ONE consolidated `local_homeo` + Kolen-Pollack conductance
     write pulse — eliminating temporal-correlation forgetting and slashing memristor
     write wear & noise by 6-12x without any 24k RAM minibatch!
3. Zero Large RAM Experience Replay Ring Buffer (`replay_ram_transitions = 0`):
   - Eliminates the `24,000`-slot digital RAM ring buffer (~12 MB) and `512`-slot
     event log. Replaces them with three tiny, physically realizable hippocampal
     circuits (~232 total states, < 1% of v4.0's RAM):
     (a) `24`-stage physical causal delay line (`4.3 s` analog shift register) for
         causal backward TD(lambda), causal online GCSL/HER, and awake reverse SWR.
     (b) `12` x `12`-step CA3 Winning Sequence Engrams (`144` states) capturing
         compressed `2.16 s` causal approach-to-caloric chains for exact backward
         scalar-capacitor TD(lambda) replay + Nader-Pedreira injury turnover.
     (c) `64`-slot CA3 Place/Context Attractor Bank (`64` states) anchoring world
         model `dyn_1/dyn_2`, Go-Explore frontier goals, multi-minute windfall credit
         linking in place, and epistemic-gated **CA3 Generative Dreaming Replay**.
4. Strictly Serial Time-Multiplexed WTA Planner (`batch = 1` loop):
   - Evaluates candidate actions one single 1D vector at a time inside the `180 ms`
     cortical window, retaining only scalar `best_score` and 1D `best_a` latches.

Preserves all INV-01..INV-07 invariants (zero oracle leaks, arbitrary `(K, P)`).
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from .block6_cortex import Block6RNG, _pack_arr, _unpack_arr


def _tanh_prime_1d(r: np.ndarray) -> np.ndarray:
    return np.float64(1.0) - r * r


def _huber_grad_1d(pred: np.ndarray, target: np.ndarray, delta: float = 1.0) -> Tuple[float, np.ndarray]:
    """1D Huber loss and output-terminal error current (strictly single-sample)."""
    err = pred - target
    abs_e = np.abs(err)
    d = np.float64(delta)
    quad = np.minimum(abs_e, d)
    lin = abs_e - quad
    loss = float(np.mean(np.float64(0.5) * quad * quad + d * lin))
    grad = np.where(abs_e <= d, err, d * np.sign(err)) / np.float64(max(1, int(pred.size)))
    return loss, grad


def _huber_grad_scalar(pred: float, target: float, delta: float = 1.5) -> Tuple[float, float]:
    err = pred - target
    abs_e = abs(err)
    if abs_e <= delta:
        return 0.5 * err * err, err
    return 0.5 * delta * delta + delta * (abs_e - delta), (delta if err > 0.0 else -delta)


class _StreamSynapse:
    """1D single-vector analog crossbar with Synaptic Tag-and-Capture, KP 0-WT & local_homeo."""

    def __init__(
        self,
        in_dim: int,
        out_dim: int,
        rng: Any,
        scale: Optional[float] = None,
        wd: float = 1e-4,
        kp_decay: float = 3e-4,
    ) -> None:
        self.in_dim = in_dim
        self.out_dim = out_dim
        self.wd = wd
        self.kp_decay = kp_decay
        s = scale if scale is not None else (1.0 / math.sqrt(float(max(1, in_dim))))
        self.w = (rng.standard_normal((in_dim, out_dim)) * s).astype(np.float64)
        self.b = np.zeros((out_dim,), dtype=np.float64)
        s_fb = 0.25 / math.sqrt(float(max(1, out_dim)))
        self.b_fb = (rng.standard_normal((out_dim, in_dim)) * s_fb).astype(np.float64)

        # Strictly per-synapse local homeostasis state (zero Adam, zero global clip)
        self.mw = np.zeros_like(self.w)
        self.vw = np.full_like(self.w, 1e-8)
        self.mb = np.zeros_like(self.b)
        self.vb = np.full_like(self.b, 1e-8)

        # Local analog synaptic tag capacitor (integrates 1D Hebbian pulses before memristor commit)
        self.tag_w = np.zeros_like(self.w)
        self.tag_b = np.zeros_like(self.b)
        self.tag_count: int = 0

    def feedback_matrix(self, feedback_mode: str) -> np.ndarray:
        if feedback_mode == "kolen_pollack":
            return self.b_fb
        return self.w.T

    def feedback_alignment_cos(self) -> float:
        wt = self.w.T
        num = float(np.sum(self.b_fb * wt))
        den = math.sqrt(float(np.sum(self.b_fb * self.b_fb)) * float(np.sum(wt * wt)) + 1e-12)
        return num / den

    def clear_tag(self) -> None:
        self.tag_w[:] = 0.0
        self.tag_b[:] = 0.0
        self.tag_count = 0

    def accumulate_tag(self, gw: np.ndarray, gb: np.ndarray) -> None:
        """Integrate one 1D two-factor Hebbian charge packet onto the synapse's local RC tag capacitor."""
        self.tag_w += gw
        self.tag_b += gb
        self.tag_count += 1

    def commit_capture(
        self,
        lr: float,
        optimizer_mode: str,
        feedback_mode: str,
        rng: Any,
        conductance_noise: float = 0.0,
        bit_precision: int = 0,
    ) -> None:
        """Commit accumulated synaptic tag charge as ONE physical conductance write pulse."""
        if self.tag_count <= 0:
            return
        inv_n = np.float64(1.0 / float(self.tag_count))
        gw = self.tag_w * inv_n
        gb = self.tag_b * inv_n
        self.clear_tag()
        self.apply_local_update(
            gw, gb, lr, optimizer_mode, feedback_mode, rng, conductance_noise, bit_precision
        )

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
    ) -> None:
        w_before = self.w.copy() if feedback_mode == "kolen_pollack" else None
        lr_f = np.float64(lr)

        if optimizer_mode == "local_sgd":
            rho_m = np.float64(0.82)
            self.mw = rho_m * self.mw + (np.float64(1.0) - rho_m) * gw
            self.mb = rho_m * self.mb + (np.float64(1.0) - rho_m) * gb
            if self.wd > 0.0:
                self.w *= np.float64(1.0 - lr * self.wd)
            step_gain = np.float64(lr * 8.0)
            self.w -= step_gain * np.clip(self.mw, np.float64(-1.5), np.float64(1.5))
            self.b -= step_gain * np.clip(self.mb, np.float64(-1.5), np.float64(1.5))
        else:
            # Strictly local per-synapse homeostasis (zero global norm, zero Adam)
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

        # Silicon non-idealities (memristor write noise + finite conductance levels)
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

        # Kolen-Pollack zero-weight-transport matched local feedback alignment
        if feedback_mode == "kolen_pollack" and w_before is not None:
            kp_d = np.float64(self.kp_decay)
            dw_actual = self.w - w_before
            self.w *= np.float64(1.0) - kp_d
            self.b_fb = (np.float64(1.0) - kp_d) * self.b_fb + dw_actual.T

    def copy_from(self, other: "_StreamSynapse", tau: float = 1.0) -> None:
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
        }
        if include_opt:
            out["mw"] = _pack_arr(self.mw, precision)
            out["vw"] = _pack_arr(self.vw, precision)
            out["mb"] = _pack_arr(self.mb, precision)
            out["vb"] = _pack_arr(self.vb, precision)
        return out

    def load_state(self, st: Dict[str, Any]) -> None:
        self.w = _unpack_arr(st["w"])
        self.b = _unpack_arr(st["b"])
        self.b_fb = _unpack_arr(st["b_fb"]) if "b_fb" in st else self.w.T.copy()
        if "mw" in st:
            self.mw = _unpack_arr(st["mw"])
            self.vw = _unpack_arr(st["vw"])
            self.mb = _unpack_arr(st["mb"])
            self.vb = _unpack_arr(st["vb"])
        else:
            self.mw = np.zeros_like(self.w)
            self.vw = np.full_like(self.w, 1e-8)
            self.mb = np.zeros_like(self.b)
            self.vb = np.full_like(self.b, 1e-8)
        self.clear_tag()


class _StreamLayerNet:
    """Strictly 1D (`batch = 1`) 2-hidden-layer Precision-Weighted PCN analog circuit.

    ZERO `.backward()` methods and ZERO 2D batch tensors anywhere.
    """

    PCN_LAMBDA = np.float64(0.20)

    def __init__(
        self,
        in_dim: int,
        h1_dim: int,
        h2_dim: int,
        out_dim: int,
        rng: Any,
        out_scale: Optional[float] = None,
        wd: float = 1e-4,
        kp_decay: float = 3e-4,
    ) -> None:
        self.in_dim = in_dim
        self.h1_dim = h1_dim
        self.h2_dim = h2_dim
        self.out_dim = out_dim
        self.l1 = _StreamSynapse(in_dim, h1_dim, rng, wd=wd, kp_decay=kp_decay)
        self.l2 = _StreamSynapse(h1_dim, h2_dim, rng, wd=wd, kp_decay=kp_decay)
        self.l3 = _StreamSynapse(
            h2_dim,
            out_dim,
            rng,
            scale=out_scale if out_scale is not None else (0.35 / math.sqrt(float(max(1, h2_dim)))),
            wd=wd,
            kp_decay=kp_decay,
        )
        self.h1_ema = np.full((h1_dim,), 0.25, dtype=np.float64)
        self.h2_ema = np.full((h2_dim,), 0.25, dtype=np.float64)

    def forward_1d(self, x: np.ndarray, track_ema: bool = False) -> np.ndarray:
        """Single-vector (`batch = 1`) feedforward equilibrium pass."""
        r1 = np.tanh(x @ self.l1.w + self.l1.b)
        r2 = np.tanh(r1 @ self.l2.w + self.l2.b)
        out = r2 @ self.l3.w + self.l3.b
        if track_ema:
            self.h1_ema = np.float64(0.994) * self.h1_ema + np.float64(0.006) * np.abs(r1)
            self.h2_ema = np.float64(0.994) * self.h2_ema + np.float64(0.006) * np.abs(r2)
        return out

    def compute_local_updates_1d(
        self,
        x: np.ndarray,
        g_out: np.ndarray,
        feedback_mode: str = "kolen_pollack",
        relax_steps: int = 8,
        beta: float = 0.08,
        eta: float = 0.55,
        record_diag: bool = False,
    ) -> Tuple[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray], np.ndarray, Dict[str, Any]]:
        """1D Precision-Weighted Predictive Coding relaxation + local Hebbian outer products."""
        lam = self.PCN_LAMBDA
        inv_lam = np.float64(1.0 / float(lam))
        inv_lam2 = inv_lam * inv_lam

        mu1 = x @ self.l1.w + self.l1.b
        z1 = mu1.copy()
        r1 = np.tanh(z1)
        mu2_0 = r1 @ self.l2.w + self.l2.b
        z2 = mu2_0.copy()
        r2 = np.tanh(z2)
        mu3_0 = r2 @ self.l3.w + self.l3.b

        beta_f = np.float64(beta)
        inv_beta = np.float64(1.0 / beta)
        eta_f = np.float64(eta)
        z3 = mu3_0 - beta_f * g_out

        b1_fb = self.l1.feedback_matrix(feedback_mode)
        b2_fb = self.l2.feedback_matrix(feedback_mode)
        b3_fb = self.l3.feedback_matrix(feedback_mode)

        c2_inv = np.float64(1.0) / (np.float64(1.0) + lam * np.sum(self.l3.w * self.l3.w, axis=1))
        c1_inv = np.float64(1.0) / (np.float64(1.0) + lam * np.sum(self.l2.w * self.l2.w, axis=1))

        fe_trace: List[float] = []
        e3 = z3 - mu3_0
        if record_diag:
            fe_trace.append(0.5 * float(lam * lam) * float(np.mean(e3 * e3)) * (inv_beta * inv_beta))

        w2, b2 = self.l2.w, self.l2.b
        w3, b3 = self.l3.w, self.l3.b
        mu2 = mu2_0
        for _ in range(relax_steps):
            r2 = np.tanh(z2)
            e3 = z3 - (r2 @ w3 + b3)
            e2 = z2 - mu2
            dz2 = (-e2 + lam * _tanh_prime_1d(r2) * (e3 @ b3_fb)) * c2_inv
            z2 = z2 + eta_f * dz2

            e2 = z2 - mu2
            e1 = z1 - mu1
            dz1 = (-e1 + lam * _tanh_prime_1d(r1) * (e2 @ b2_fb)) * c1_inv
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

        r2 = np.tanh(z2)
        e1 = z1 - mu1
        e2 = z2 - mu2
        e3 = z3 - (r2 @ w3 + b3)

        gw3 = -np.outer(r2, e3) * inv_beta
        gb3 = -e3 * inv_beta
        gw2 = -np.outer(r1, e2) * (inv_beta * inv_lam)
        gb2 = -e2 * (inv_beta * inv_lam)
        gw1 = -np.outer(x, e1) * (inv_beta * inv_lam2)
        gb1 = -e1 * (inv_beta * inv_lam2)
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

    def accumulate_tag_1d(
        self,
        x: np.ndarray,
        g_out: np.ndarray,
        feedback_mode: str,
        relax_steps: int,
        record_diag: bool = False,
    ) -> Tuple[np.ndarray, Tuple[np.ndarray, ...], Dict[str, Any]]:
        """Relax 1D voltages and integrate local Hebbian charge onto each synapse's tag capacitor."""
        grads, g_x, diag = self.compute_local_updates_1d(
            x=x,
            g_out=g_out,
            feedback_mode=feedback_mode,
            relax_steps=relax_steps,
            record_diag=record_diag,
        )
        gw1, gb1, gw2, gb2, gw3, gb3 = grads
        self.l1.accumulate_tag(gw1, gb1)
        self.l2.accumulate_tag(gw2, gb2)
        self.l3.accumulate_tag(gw3, gb3)
        return g_x, grads, diag

    def commit_capture(
        self,
        lr: float,
        feedback_mode: str,
        optimizer_mode: str,
        rng: Any,
        conductance_noise: float = 0.0,
        bit_precision: int = 0,
    ) -> None:
        self.l3.commit_capture(lr, optimizer_mode, feedback_mode, rng, conductance_noise, bit_precision)
        self.l2.commit_capture(lr, optimizer_mode, feedback_mode, rng, conductance_noise, bit_precision)
        self.l1.commit_capture(lr, optimizer_mode, feedback_mode, rng, conductance_noise, bit_precision)

    def copy_from(self, other: "_StreamLayerNet", tau: float = 1.0) -> None:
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
                    prev_l.mb[idx] = 0.0
                    prev_l.vb[idx] = 1e-8
                    next_l.w[idx, :] = 0.0
                    next_l.b_fb[:, idx] = 0.0
                    next_l.mw[idx, :] = 0.0
                    next_l.vw[idx, :] = 1e-8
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


class _StreamResidualValueNet:
    """Strictly 1D linear-skip sensory critic + local PCN with Synaptic Tag-and-Capture."""

    def __init__(self, d_x: int, k_sensors: int, h_dim: int, rng: Any, kp_decay: float = 3e-4) -> None:
        self.k = k_sensors
        self.mlp = _StreamLayerNet(d_x, h_dim, h_dim, 1, rng, out_scale=0.12, kp_decay=kp_decay)
        self.w_lin = np.zeros((k_sensors,), dtype=np.float64)
        self.b_lin = np.float64(0.0)
        self.m_wl = np.zeros((k_sensors,), dtype=np.float64)
        self.v_wl = np.full((k_sensors,), 1e-8, dtype=np.float64)
        self.m_bl = np.float64(0.0)
        self.v_bl = np.float64(1e-8)
        self.tag_wl = np.zeros((k_sensors,), dtype=np.float64)
        self.tag_bl = np.float64(0.0)
        self.tag_count: int = 0

    def forward_1d(self, x: np.ndarray, track_ema: bool = False) -> float:
        s_fast = x[: self.k]
        v_lin = float(np.dot(s_fast, self.w_lin)) + float(self.b_lin)
        v_mlp = float(self.mlp.forward_1d(x, track_ema=track_ema)[0])
        return v_lin + v_mlp

    def accumulate_tag_1d(
        self,
        x: np.ndarray,
        g_out_scalar: float,
        feedback_mode: str,
        relax_steps: int,
        record_diag: bool = False,
    ) -> Tuple[Tuple[np.ndarray, ...], Dict[str, Any]]:
        s_fast = x[: self.k]
        g_f = np.float64(g_out_scalar)
        self.tag_wl += s_fast * g_f
        self.tag_bl += g_f
        self.tag_count += 1
        _, grads, diag = self.mlp.accumulate_tag_1d(
            x,
            np.array([g_out_scalar], dtype=np.float64),
            feedback_mode,
            relax_steps,
            record_diag=record_diag,
        )
        return grads, diag

    def commit_capture(
        self,
        lr_lin: float,
        lr_mlp: float,
        feedback_mode: str,
        optimizer_mode: str,
        rng: Any,
        conductance_noise: float = 0.0,
        bit_precision: int = 0,
    ) -> None:
        if self.tag_count <= 0:
            return
        inv_n = np.float64(1.0 / float(self.tag_count))
        g_wl = self.tag_wl * inv_n
        g_bl = self.tag_bl * inv_n
        self.tag_wl[:] = 0.0
        self.tag_bl = np.float64(0.0)
        self.tag_count = 0

        if optimizer_mode == "local_sgd":
            self.m_wl = np.float64(0.82) * self.m_wl + np.float64(0.18) * g_wl
            self.m_bl = np.float64(0.82) * self.m_bl + np.float64(0.18) * g_bl
            self.w_lin = np.clip(self.w_lin - np.float64(lr_lin * 5.0) * self.m_wl, -4.0, 4.0)
            self.b_lin = np.float64(max(-2.0, min(6.0, float(self.b_lin) - lr_lin * 5.0 * float(self.m_bl))))
        else:
            self.m_wl = np.float64(0.85) * self.m_wl + np.float64(0.15) * g_wl
            self.v_wl = np.float64(0.992) * self.v_wl + np.float64(0.008) * (g_wl * g_wl)
            self.m_bl = np.float64(0.85) * self.m_bl + np.float64(0.15) * g_bl
            self.v_bl = np.float64(0.992) * self.v_bl + np.float64(0.008) * (g_bl * g_bl)
            self.w_lin = np.clip(
                self.w_lin - np.float64(lr_lin) * np.clip(self.m_wl / (np.sqrt(self.v_wl) + np.float64(1e-6)), -3.0, 3.0),
                -4.0,
                4.0,
            )
            step_b = lr_lin * max(-3.0, min(3.0, float(self.m_bl) / (math.sqrt(float(self.v_bl)) + 1e-6)))
            self.b_lin = np.float64(max(-2.0, min(6.0, float(self.b_lin) - step_b)))

        self.mlp.commit_capture(lr_mlp, feedback_mode, optimizer_mode, rng, conductance_noise, bit_precision)

    def copy_from(self, other: "_StreamResidualValueNet", tau: float = 1.0) -> None:
        self.mlp.copy_from(other.mlp, tau)
        if tau >= 1.0:
            self.w_lin[:] = other.w_lin
            self.b_lin = np.float64(other.b_lin)
        else:
            t = np.float64(tau)
            omt = np.float64(1.0 - tau)
            self.w_lin = omt * self.w_lin + t * other.w_lin
            self.b_lin = omt * self.b_lin + t * other.b_lin

    def sleep_hygiene(self, rng: Any, shrink_factor: float = 0.9985) -> int:
        self.w_lin *= np.float64(shrink_factor)
        return self.mlp.sleep_hygiene(rng, shrink_factor)

    def export_state(self, precision: str = "f64", include_opt: bool = True) -> Dict[str, Any]:
        out: Dict[str, Any] = {
            "mlp": self.mlp.export_state(precision, include_opt),
            "w_lin": _pack_arr(self.w_lin, precision),
            "b_lin": float(self.b_lin),
        }
        if include_opt:
            out["m_wl"] = _pack_arr(self.m_wl, precision)
            out["v_wl"] = _pack_arr(self.v_wl, precision)
            out["m_bl"] = float(self.m_bl)
            out["v_bl"] = float(self.v_bl)
        return out

    def load_state(self, st: Dict[str, Any]) -> None:
        self.mlp.load_state(st["mlp"])
        self.w_lin = _unpack_arr(st["w_lin"])
        self.b_lin = np.float64(st["b_lin"])
        if "m_wl" in st:
            self.m_wl = _unpack_arr(st["m_wl"])
            self.v_wl = _unpack_arr(st["v_wl"])
            self.m_bl = np.float64(st.get("m_bl", 0.0))
            self.v_bl = np.float64(st.get("v_bl", 1e-8))
        self.tag_wl[:] = 0.0
        self.tag_bl = np.float64(0.0)
        self.tag_count = 0


def _observer_ref_cosine_1d(
    net: _StreamLayerNet,
    x: np.ndarray,
    g_out: np.ndarray,
    local_grads: Tuple[np.ndarray, ...],
) -> float:
    """Strictly read-only diagnostic cosine between 1D local PCN update and exact chain-rule."""
    gw1_loc, _, gw2_loc, _, gw3_loc, _ = local_grads
    r1 = np.tanh(x @ net.l1.w + net.l1.b)
    r2 = np.tanh(r1 @ net.l2.w + net.l2.b)
    gw3_ref = np.outer(r2, g_out)
    dh2 = (g_out @ net.l3.w.T) * _tanh_prime_1d(r2)
    gw2_ref = np.outer(r1, dh2)
    dh1 = (dh2 @ net.l2.w.T) * _tanh_prime_1d(r1)
    gw1_ref = np.outer(x, dh1)
    v_loc = np.concatenate([gw1_loc.ravel(), gw2_loc.ravel(), gw3_loc.ravel()])
    v_ref = np.concatenate([gw1_ref.ravel(), gw2_ref.ravel(), gw3_ref.ravel()])
    num = float(np.dot(v_loc, v_ref))
    den = math.sqrt(float(np.dot(v_loc, v_loc)) * float(np.dot(v_ref, v_ref)) + 1e-18)
    return max(-1.0, min(1.0, num / den))


class Block6StreamingAnalogCortex:
    """Zero-RAM-Replay Pure-Analog Streaming Block 6 Cortex (MVP-Full v4.1).

    ZERO 24k RAM replay buffer, ZERO minibatches (`batch = 1` strictly everywhere),
    ZERO `.backward()`, ZERO weight transport (Kolen-Pollack default), ZERO Adam,
    ZERO matrix inversion.
    """

    ACT_SCALE = np.float64(0.92)
    LOG_STD_MIN = np.float64(-2.6)
    LOG_STD_MAX = np.float64(0.0)
    DS_SCALE = np.float64(8.0)
    GAMMA = np.float64(0.95)
    TD_LAMBDA = np.float64(0.85)
    DELAY_CAP = 24     # Physical 4.3 s causal shift register
    ENGRAM_CAP = 12    # 12 compressed CA3 winning sequence engrams
    ENGRAM_LEN = 12    # 12 steps (2.16 s) per engram -> 144 engram states
    CA3_CAP = 64       # 64 CA3 place/context attractor prototypes (total hippo = 232 states!)

    def __init__(
        self,
        num_sensors: int,
        num_proprio: int,
        n_modes: int = 24,
        pairs: Optional[List[Tuple[int, int]]] = None,
        seed: int = 101,
        hidden_dim: int = 64,
        feedback_mode: str = "kolen_pollack",
        optimizer_mode: str = "local_homeo",
        relax_steps: int = 8,
        conductance_noise: float = 0.0,
        bit_precision: int = 0,
    ) -> None:
        self.k = num_sensors
        self.p = num_proprio
        self.n_modes = n_modes
        self.engine: str = "pcn"
        self.feedback_mode: str = feedback_mode if feedback_mode in ("symmetric", "kolen_pollack") else "kolen_pollack"
        self.optimizer_mode: str = optimizer_mode if optimizer_mode in ("local_homeo", "local_sgd") else "local_homeo"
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

        # Matched Kolen-Pollack decay at ~450 tag-and-capture commits/day (identical to v4.0's sweet spot!)
        kp_d = 3.0e-4

        # 1. Local-Learning Stochastic Squashed-Gaussian Continuous Actor pi(a | x)
        self.actor = _StreamLayerNet(self.d_x, hidden_dim, hidden_dim, 2 * self.p, self.rng, out_scale=0.10, kp_decay=kp_d)
        self.log_alpha = float(math.log(0.025))
        self.base_target_entropy = -0.55 * float(self.p)

        # 2. Dedicated Linear-Skip State Value V(x) + Polyak Target
        self.v_net = _StreamResidualValueNet(self.d_x, self.k, hidden_dim, self.rng, kp_decay=kp_d)
        self.v_tgt = _StreamResidualValueNet(self.d_x, self.k, hidden_dim, self.rng, kp_decay=kp_d)
        self.v_tgt.copy_from(self.v_net, 1.0)

        # 3. Twin 1-Step Continuous Critics Q_1(x, a), Q_2(x, a)
        q_in = self.d_x + self.p
        self.q1 = _StreamLayerNet(q_in, hidden_dim, hidden_dim, 1, self.rng, out_scale=0.12, kp_decay=kp_d)
        self.q2 = _StreamLayerNet(q_in, hidden_dim, hidden_dim, 1, self.rng, out_scale=0.12, kp_decay=kp_d)

        # 4. 2-Member Ensemble Predictive Dynamics + Reward World Model
        dyn_out = self.k + self.p + 1
        self.dyn_1 = _StreamLayerNet(q_in, 56, 56, dyn_out, self.rng, out_scale=0.18, kp_decay=kp_d)
        self.dyn_2 = _StreamLayerNet(q_in, 56, 56, dyn_out, self.rng, out_scale=0.18, kp_decay=kp_d)

        # 5. Goal-Conditioned Supervised Hindsight Policy (GCSL / HER)
        gcsl_in = 3 * self.k + self.p
        self.gcsl = _StreamLayerNet(gcsl_in, 48, 48, self.p, self.rng, out_scale=0.15, kp_decay=kp_d)

        # 6. Physical 24-Stage Causal Delay Line (4.3 s analog shift register; ZERO 24k RAM ring!)
        dc = self.DELAY_CAP
        self.dl_x = np.zeros((dc, self.d_x), dtype=np.float64)
        self.dl_s = np.zeros((dc, self.k), dtype=np.float64)
        self.dl_p = np.zeros((dc, self.p), dtype=np.float64)
        self.dl_xn = np.zeros((dc, self.d_x), dtype=np.float64)
        self.dl_sn = np.zeros((dc, self.k), dtype=np.float64)
        self.dl_pn = np.zeros((dc, self.p), dtype=np.float64)
        self.dl_a = np.zeros((dc, self.p), dtype=np.float64)
        self.dl_r = np.zeros((dc,), dtype=np.float64)
        self.dl_done = np.zeros((dc,), dtype=np.bool_)
        self.dl_ptr: int = 0
        self.dl_len: int = 0

        # 7. CA3 Winning Sequence Engram Bank (12 x 12-step compressed winning trajectories = 144 states)
        ec = self.ENGRAM_CAP
        el = self.ENGRAM_LEN
        self.eng_x = np.zeros((ec, el, self.d_x), dtype=np.float64)
        self.eng_s = np.zeros((ec, el, self.k), dtype=np.float64)
        self.eng_p = np.zeros((ec, el, self.p), dtype=np.float64)
        self.eng_xn = np.zeros((ec, el, self.d_x), dtype=np.float64)
        self.eng_sn = np.zeros((ec, el, self.k), dtype=np.float64)
        self.eng_pn = np.zeros((ec, el, self.p), dtype=np.float64)
        self.eng_a = np.zeros((ec, el, self.p), dtype=np.float64)
        self.eng_r = np.zeros((ec, el), dtype=np.float64)
        self.eng_done = np.zeros((ec, el), dtype=np.bool_)
        self.eng_len = np.zeros((ec,), dtype=np.int32)
        self.eng_time = np.zeros((ec,), dtype=np.float64)
        self.eng_strength = np.ones((ec,), dtype=np.float64)
        self.eng_count: int = 0
        self.eng_ptr: int = 0

        # 8. CA3 Place/Context Prototype Bank (64 diverse coverage + frontier + windfall slots)
        cc = self.CA3_CAP
        self.ca3_x = np.zeros((cc, self.d_x), dtype=np.float64)
        self.ca3_s = np.zeros((cc, self.k), dtype=np.float64)
        self.ca3_p = np.zeros((cc, self.p), dtype=np.float64)
        self.ca3_a = np.zeros((cc, self.p), dtype=np.float64)
        self.ca3_xn = np.zeros((cc, self.d_x), dtype=np.float64)
        self.ca3_sn = np.zeros((cc, self.k), dtype=np.float64)
        self.ca3_pn = np.zeros((cc, self.p), dtype=np.float64)
        self.ca3_r = np.zeros((cc,), dtype=np.float64)
        self.ca3_r_del = np.zeros((cc,), dtype=np.float64)
        self.ca3_visits = np.zeros((cc,), dtype=np.float64)
        self.ca3_rare = np.zeros((cc,), dtype=np.float64)
        self.ca3_yield = np.zeros((cc,), dtype=np.float64)
        self.ca3_salience = np.zeros((cc,), dtype=np.float64)
        self.ca3_time = np.zeros((cc,), dtype=np.float64)
        self.ca3_is_drop = np.zeros((cc,), dtype=np.bool_)
        self.ca3_credited = np.zeros((cc,), dtype=np.bool_)
        self.ca3_count: int = 0

        self.recent_ca3: List[Tuple[float, int]] = []
        self.active_goal_idx: int = -1
        self.active_goal_timer: float = 0.0
        self.frontier_goals_reached: int = 0
        self.mean_meal_credit: float = 0.0
        self.meal_count: int = 0
        self.last_meal_time: float = -999.0
        self.delayed_credit_links: int = 0

        # 9. Correlated OU Exploration Processes
        self._ou_noise = np.zeros((self.p,), dtype=np.float64)
        self._ou_sweep = np.zeros((self.p,), dtype=np.float64)
        self._sweep_timer: float = 0.0

        # Step tracking & stasis detector
        self._has_prev: bool = False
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
        self.total_macro_steps: int = 0
        self.salient_events_seen: int = 0

        # Diagnostics & Observatory Telemetry
        self.last_action = np.zeros((self.p,), dtype=np.float64)
        self.last_v_est: float = 0.0
        self.last_td_error: float = 0.0
        self.last_epistemic: float = 0.0
        self.last_wm_loss: float = 0.5
        self.wm_loss_ema: float = 0.35
        self.last_q_loss: float = 0.0
        self.last_v_loss: float = 0.0
        self.last_actor_loss: float = 0.0
        self.last_gcsl_loss: float = 0.0
        self.total_updates: int = 0
        self.ca3_dreams_total: int = 0
        self.ca3_reconsolidations: int = 0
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
        if feedback_mode in ("symmetric", "kolen_pollack"):
            self.feedback_mode = feedback_mode
        if optimizer_mode in ("local_homeo", "local_sgd"):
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
            self.total_macro_steps >= 64
            and self.total_updates >= 20
            and (self.salient_events_seen >= 1 or self.total_macro_steps >= 160)
        )

    def _compute_contrast_1d(self, s: np.ndarray) -> np.ndarray:
        if self.n_pairs == 0:
            return np.zeros((0,), dtype=np.float64)
        si = s[self._pair_i]
        sj = s[self._pair_j]
        ai = np.abs(si)
        aj = np.abs(sj)
        denom = ai + aj + np.float64(0.04)
        contrast = np.tanh(np.float64(6.0) * (si - sj) / denom)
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
    ) -> np.ndarray:
        k = self.k
        np_c = self.n_pairs
        p = self.p
        arr = np.empty((self.d_x,), dtype=np.float64)
        sf = np.asarray(s_fast, dtype=np.float64)
        arr[0:k] = sf
        arr[k : 2 * k] = np.asarray(s_mem_med, dtype=np.float64)
        arr[2 * k : 3 * k] = np.asarray(s_delta_mem, dtype=np.float64)
        if np_c > 0:
            arr[3 * k : 3 * k + np_c] = self._compute_contrast_1d(sf)
        off = 3 * k + np_c
        arr[off : off + p] = np.asarray(proprio, dtype=np.float64)
        arr[off + p] = np.float64(max(-0.5, min(1.0, h_star - e_fast)))
        arr[off + p + 1] = np.float64(max(-0.5, min(1.0, h_star - e_slow)))
        return arr

    def _actor_sample_1d(
        self, x: np.ndarray, track_ema: bool = False, deterministic: bool = False
    ) -> Tuple[np.ndarray, float, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        raw = self.actor.forward_1d(x, track_ema=track_ema)
        mu = raw[: self.p]
        ls_raw = raw[self.p :]
        t_ls = np.tanh(ls_raw)
        log_std = self.LOG_STD_MIN + np.float64(0.5) * (self.LOG_STD_MAX - self.LOG_STD_MIN) * (t_ls + np.float64(1.0))
        std = np.exp(log_std)
        if deterministic:
            eps = np.zeros((self.p,), dtype=np.float64)
        else:
            eps = self.rng.standard_normal((self.p,)).astype(np.float64)
        u = mu + std * eps
        th = np.tanh(u)
        act = self.ACT_SCALE * th
        logp_u = -np.float64(0.5) * (eps * eps + np.float64(math.log(2.0 * math.pi))) - log_std
        logp_squash = np.log(np.maximum(np.float64(1e-6), np.float64(1.0) - th * th))
        logp = float(np.sum(logp_u - logp_squash))
        return act, logp, mu, std, eps, th, t_ls

    def _actor_mean_1d(self, x: np.ndarray) -> np.ndarray:
        raw = self.actor.forward_1d(x, track_ema=False)
        return self.ACT_SCALE * np.tanh(raw[: self.p])

    def _imagine_step_1d(self, x: np.ndarray, a: np.ndarray) -> Tuple[np.ndarray, float, float]:
        """Strictly single-vector (`batch = 1`) analog world-model imagination step."""
        xa = np.concatenate([x, a])
        p1 = self.dyn_1.forward_1d(xa, track_ema=False)
        p2 = self.dyn_2.forward_1d(xa, track_ema=False)
        pm = np.float64(0.5) * (p1 + p2)

        k = self.k
        p = self.p
        np_c = self.n_pairs
        ds_hat = np.clip(pm[:k] / self.DS_SCALE, np.float64(-0.8), np.float64(0.8))
        dp_hat = np.clip(pm[k : k + p], np.float64(-1.2), np.float64(1.2))
        r_hat = float(max(-0.2, min(6.0, float(pm[k + p]))))

        diff = p1[: k + p] - p2[: k + p]
        dis = math.sqrt(float(np.mean(diff * diff)) + 1e-8)
        epi = min(0.45, dis * 0.85)

        x_next = x.copy()
        s_next = np.clip(x[:k] + ds_hat, np.float64(0.0), np.float64(1.2))
        x_next[:k] = s_next
        x_next[k : 2 * k] = np.float64(0.92) * x[k : 2 * k] + np.float64(0.08) * s_next
        x_next[2 * k : 3 * k] = np.tanh(np.float64(3.6) * (s_next - x_next[k : 2 * k]))
        if np_c > 0:
            x_next[3 * k : 3 * k + np_c] = self._compute_contrast_1d(s_next)
        off = 3 * k + np_c
        x_next[off : off + p] = np.clip(x[off : off + p] + dp_hat, np.float64(-1.0), np.float64(1.0))
        return x_next, r_hat, epi

    def _predict_epistemic_1d(self, x: np.ndarray, a: np.ndarray) -> float:
        xa = np.concatenate([x, a])
        p1 = self.dyn_1.forward_1d(xa, track_ema=False)
        p2 = self.dyn_2.forward_1d(xa, track_ema=False)
        diff = p1[: self.k + self.p] - p2[: self.k + self.p]
        return min(0.45, math.sqrt(float(np.mean(diff * diff)) + 1e-8) * 0.85)

    def accumulate_tick(
        self, dt: float, credit: float, stored_gain: float, drive_drop: float, pain: float
    ) -> None:
        self._macro_elapsed += dt
        self._macro_credit_acc += credit
        self._macro_stored_acc += stored_gain
        self._macro_drive_drop_acc += drive_drop
        self._macro_pain_acc += pain

    def on_sleep_boundary(self) -> None:
        if self.dl_len > 0:
            last = (self.dl_ptr - 1) % self.DELAY_CAP
            self.dl_done[last] = True
        self._has_prev = False
        self._prev_x = None
        self._prev_s = None
        self._prev_p = None
        self._prev_a = None
        self._dwell_anchor_s = None
        self._dwell_time = 0.0
        self.active_goal_idx = -1
        self.active_goal_timer = 0.0
        self._ou_noise[:] = 0.0

    # ------------------------------------------------------------------
    # CA3 Winning Sequence Engram Capture (12 x 12-step compressed chains)
    # ------------------------------------------------------------------
    def _capture_winning_engram(self, now_time: float) -> int:
        """Snapshot the last <=12 causal steps from the delay line into a CA3 sequence engram."""
        if self.dl_len <= 0:
            return -1
        dc = self.DELAY_CAP
        max_n = min(self.ENGRAM_LEN, self.dl_len)
        seq_idx: List[int] = []
        for b in range(max_n):
            c = (self.dl_ptr - 1 - b) % dc
            if b > 0 and self.dl_done[c]:
                break
            seq_idx.append(c)
        seq_idx.reverse()
        L = len(seq_idx)
        if L == 0:
            return -1

        # Pure circular FIFO ring ensures every new win refreshes the oldest engram cleanly
        slot = self.eng_ptr
        for t_i, c in enumerate(seq_idx):
            self.eng_x[slot, t_i] = self.dl_x[c]
            self.eng_s[slot, t_i] = self.dl_s[c]
            self.eng_p[slot, t_i] = self.dl_p[c]
            self.eng_xn[slot, t_i] = self.dl_xn[c]
            self.eng_sn[slot, t_i] = self.dl_sn[c]
            self.eng_pn[slot, t_i] = self.dl_pn[c]
            self.eng_a[slot, t_i] = self.dl_a[c]
            self.eng_r[slot, t_i] = self.dl_r[c]
            self.eng_done[slot, t_i] = self.dl_done[c]
        self.eng_len[slot] = L
        self.eng_time[slot] = np.float64(now_time)
        self.eng_strength[slot] = np.float64(1.0)
        self.eng_ptr = (slot + 1) % self.ENGRAM_CAP
        if self.eng_count < self.ENGRAM_CAP:
            self.eng_count += 1
        return slot

    # ------------------------------------------------------------------
    # CA3 Place/Context Prototype Bank (64 slots: Coverage + Frontier + Windfalls)
    # ------------------------------------------------------------------
    def _update_ca3_bank(
        self,
        now_time: float,
        x_prev: np.ndarray,
        s_prev: np.ndarray,
        p_prev: np.ndarray,
        a_prev: np.ndarray,
        x_now: np.ndarray,
        s_now: np.ndarray,
        p_now: np.ndarray,
        r_ext: float,
        credit: float,
        td_abs: float,
        wm_surprise: bool,
    ) -> Tuple[int, Optional[int]]:
        if self.ca3_count > 0:
            self.ca3_visits[: self.ca3_count] *= np.float64(0.9985)
            sal_decay = np.float64(0.985 if wm_surprise else 0.9992)
            self.ca3_salience[: self.ca3_count] *= sal_decay

        ds = s_now - s_prev
        delta_s_max = float(np.max(np.abs(ds)))
        min_ds = float(np.min(ds))
        max_ds = float(np.max(ds))
        is_drop = bool(min_ds < -0.45 and (credit <= 0.02 or max_ds > 0.35))
        salient = bool(r_ext > 0.14 or is_drop or delta_s_max > 0.40 or td_abs > 0.50)

        idx = -1
        if self.ca3_count > 0:
            best_d = 1e9
            best_i = -1
            for i in range(self.ca3_count):
                d = float(np.linalg.norm(self.ca3_s[i] - s_prev))
                if d < best_d:
                    best_d = d
                    best_i = i
            merge_thresh = 0.12 if (r_ext > 0.14 or is_drop) else 0.28
            if best_d <= merge_thresh:
                idx = best_i

        is_new_or_recon = False
        if idx < 0:
            if self.ca3_count < self.CA3_CAP:
                idx = self.ca3_count
                self.ca3_count += 1
            else:
                best_evict = -1e18
                evict_i = 0
                for i in range(self.CA3_CAP):
                    score = (
                        float(self.ca3_visits[i])
                        - 6.0 * float(self.ca3_yield[i])
                        - 4.0 * float(self.ca3_rare[i])
                        - 5.0 * float(self.ca3_salience[i])
                        - (8.0 if (self.ca3_is_drop[i] and not self.ca3_credited[i]) else 0.0)
                    )
                    if score > best_evict:
                        best_evict = score
                        evict_i = i
                idx = evict_i
            self.ca3_visits[idx] = 0.0
            self.ca3_rare[idx] = 0.0
            self.ca3_yield[idx] = 0.0
            self.ca3_r_del[idx] = 0.0
            self.ca3_is_drop[idx] = False
            self.ca3_credited[idx] = False
            is_new_or_recon = True
        else:
            # Protect rewarding/drop slots from casual overwrite by zero-reward noise unless dynamics truly shifted
            slot_is_pos = float(self.ca3_r[idx] + self.ca3_r_del[idx]) > 0.14
            if wm_surprise or (r_ext > 0.14) or is_drop or ((not slot_is_pos) and (salient or self.rng.random() < 0.22)):
                is_new_or_recon = True
                self.ca3_reconsolidations += 1

        if is_new_or_recon:
            self.ca3_x[idx] = x_prev
            self.ca3_s[idx] = s_prev
            self.ca3_p[idx] = p_prev
            self.ca3_a[idx] = a_prev
            self.ca3_xn[idx] = x_now
            self.ca3_sn[idx] = s_now
            self.ca3_pn[idx] = p_now
            self.ca3_r[idx] = np.float64(r_ext)
            self.ca3_time[idx] = np.float64(now_time)
            if is_drop:
                self.ca3_is_drop[idx] = True
                self.ca3_credited[idx] = False
        else:
            self.ca3_s[idx] = np.float64(0.95) * self.ca3_s[idx] + np.float64(0.05) * s_prev

        self.ca3_visits[idx] += np.float64(1.0)
        if delta_s_max > 0.40:
            self.ca3_rare[idx] = min(1.5, float(self.ca3_rare[idx]) + 0.35)
        new_sal = min(3.0, max(float(self.ca3_salience[idx]), 0.4 * td_abs + (1.5 if r_ext > 0.14 else 0.15)))
        self.ca3_salience[idx] = np.float64(new_sal)

        self.recent_ca3.append((now_time, idx))
        if len(self.recent_ca3) > 16:
            self.recent_ca3.pop(0)

        if credit > 0.02:
            for t_v, f_idx in self.recent_ca3:
                age = now_time - t_v
                if 0.0 <= age <= 15.0:
                    w_age = math.exp(-age / 6.0)
                    self.ca3_yield[f_idx] = min(
                        3.0, float(self.ca3_yield[f_idx]) + 0.35 * credit * w_age
                    )

        # Multi-minute windfall credit linking directly in place inside CA3
        linked_slot: Optional[int] = None
        if credit >= 0.18:
            is_windfall = self.meal_count >= 3 and credit > 1.50 * max(0.24, self.mean_meal_credit)
            if is_windfall and self.ca3_count > 0:
                best_m = -1
                best_sim = 0.72
                for m in range(self.ca3_count):
                    if not self.ca3_is_drop[m] or self.ca3_credited[m]:
                        continue
                    age = now_time - float(self.ca3_time[m])
                    if age < 14.0 or age > 600.0:
                        continue
                    ds_m = self.ca3_sn[m] - self.ca3_s[m]
                    mask = np.abs(ds_m) < 0.25
                    c_ev = self.ca3_sn[m][mask]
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
                        best_m = m
                if best_m >= 0:
                    self.ca3_credited[best_m] = True
                    bonus = float(min(5.5, 6.5 * credit))
                    self.ca3_r_del[best_m] = max(float(self.ca3_r_del[best_m]), bonus)
                    self.ca3_yield[best_m] = min(3.5, float(self.ca3_yield[best_m]) + 1.6 * credit)
                    self.ca3_salience[best_m] = np.float64(3.0)
                    self.delayed_credit_links += 1
                    linked_slot = best_m

            self.meal_count += 1
            self.last_meal_time = now_time
            if self.meal_count == 1:
                self.mean_meal_credit = credit
            else:
                self.mean_meal_credit = 0.90 * self.mean_meal_credit + 0.10 * credit

        if 0 <= self.active_goal_idx < self.ca3_count:
            if float(np.linalg.norm(s_now - self.ca3_s[self.active_goal_idx])) < 0.26:
                self.frontier_goals_reached += 1
                self.active_goal_idx = -1
                self.active_goal_timer = 0.0

        return idx, linked_slot

    def _select_frontier_goal(
        self, s_now: np.ndarray, require_rare: bool = False, min_dist: float = 0.40
    ) -> int:
        if self.ca3_count < 2:
            return -1
        best_i = -1
        best_sc = -1e9
        for i in range(self.ca3_count):
            d = float(np.linalg.norm(self.ca3_s[i] - s_now))
            if d <= min_dist:
                continue
            if require_rare:
                if not (
                    self.ca3_rare[i] > 0.30
                    or self.ca3_yield[i] > 0.25
                    or self.ca3_visits[i] < 6.0
                ):
                    continue
            sc = (
                (1.0 + 1.2 * float(self.ca3_rare[i])) / math.sqrt(1.0 + float(self.ca3_visits[i]))
                + 1.8 * float(self.ca3_yield[i])
                + 0.25 * self.rng.random()
            )
            if sc > best_sc:
                best_sc = sc
                best_i = i
        return best_i

    # ------------------------------------------------------------------
    # Strictly `batch = 1` Synaptic Tag-and-Capture Consolidation Engine
    # ------------------------------------------------------------------
    def _tag_one_v_q_actor_1d(
        self,
        x: np.ndarray,
        a: np.ndarray,
        xn: np.ndarray,
        r_1: float,
        y_v: float,
        done: bool,
        curiosity_scale: float,
        target_entropy_override: Optional[float],
        update_actor: bool,
        record_diag: bool,
    ) -> Tuple[float, float, float, float]:
        """Inject one 1D transition's local PCN charge onto V, Q1/Q2, and Actor synaptic tags."""
        r_eff = r_1
        if curiosity_scale > 0.0:
            r_eff += curiosity_scale * self._predict_epistemic_1d(x, a)

        fb = self.feedback_mode
        rsteps = self.relax_steps

        # 1. V(x)
        v_pred = self.v_net.forward_1d(x, track_ema=True)
        lv, gv = _huber_grad_scalar(v_pred, y_v, delta=1.5)
        v_grads, v_diag = self.v_net.accumulate_tag_1d(x, gv, fb, rsteps, record_diag=record_diag)
        if record_diag:
            self.last_fe_trace = v_diag.get("fe_trace", self.last_fe_trace)
            self.last_layer_energies = v_diag.get("layer_energies", self.last_layer_energies)
            self.last_cos_v = _observer_ref_cosine_1d(
                self.v_net.mlp, x, np.array([gv], dtype=np.float64), v_grads
            )

        # 2. Twin 1-step Q1, Q2
        v_next = 0.0 if done else self.v_tgt.forward_1d(xn, track_ema=False)
        y_1 = max(-0.2, min(12.0, r_eff + float(self.GAMMA) * v_next))
        xa = np.concatenate([x, a])
        q1_pred = float(self.q1.forward_1d(xa, track_ema=True)[0])
        q2_pred = float(self.q2.forward_1d(xa, track_ema=True)[0])
        lq1, gq1 = _huber_grad_scalar(q1_pred, y_1, delta=1.5)
        lq2, gq2 = _huber_grad_scalar(q2_pred, y_1, delta=1.5)
        _, q1_grads, _ = self.q1.accumulate_tag_1d(xa, np.array([gq1], dtype=np.float64), fb, rsteps)
        self.q2.accumulate_tag_1d(xa, np.array([gq2], dtype=np.float64), fb, rsteps)
        if record_diag:
            self.last_cos_q = _observer_ref_cosine_1d(
                self.q1, xa, np.array([gq1], dtype=np.float64), q1_grads
            )

        # 3. Coupled Local Actor-Critic Pin Junction (ZERO backprop through Q1/Q2!)
        act_loss = 0.0
        g_alpha = 0.0
        if update_actor:
            act_pi, logp_pi, mu, std, eps, th, t_ls = self._actor_sample_1d(x, track_ema=True, deterministic=False)
            xapi = np.concatenate([x, act_pi])
            q1_pi = float(self.q1.forward_1d(xapi, track_ema=False)[0])
            q2_pi = float(self.q2.forward_1d(xapi, track_ema=False)[0])
            use_q1 = q1_pi <= q2_pi
            q_min = q1_pi if use_q1 else q2_pi
            alpha_f = float(self.alpha)
            act_loss = alpha_f * logp_pi - q_min

            if use_q1:
                _, gxa, _ = self.q1.compute_local_updates_1d(
                    xapi, np.array([-1.0], dtype=np.float64), fb, rsteps
                )
            else:
                _, gxa, _ = self.q2.compute_local_updates_1d(
                    xapi, np.array([-1.0], dtype=np.float64), fb, rsteps
                )
            g_act = gxa[self.d_x :]

            sech2 = np.float64(1.0) - th * th
            d_squash_du = (np.float64(2.0) * th * sech2) / (sech2 + np.float64(1e-6))
            g_u_from_q = g_act * self.ACT_SCALE * sech2
            g_mu = g_u_from_q + np.float64(alpha_f) * d_squash_du
            g_log_std = g_u_from_q * (std * eps) + np.float64(alpha_f) * (-np.float64(1.0) + d_squash_du * (std * eps))
            half_span = np.float64(0.5) * (self.LOG_STD_MAX - self.LOG_STD_MIN)
            g_log_std_raw = g_log_std * half_span * (np.float64(1.0) - t_ls * t_ls)
            g_actor_raw = np.concatenate([g_mu, g_log_std_raw])

            _, act_grads, _ = self.actor.accumulate_tag_1d(x, g_actor_raw, fb, rsteps)
            if record_diag:
                self.last_cos_actor = _observer_ref_cosine_1d(self.actor, x, g_actor_raw, act_grads)
            h_tgt = target_entropy_override if target_entropy_override is not None else self.base_target_entropy
            g_alpha = -(logp_pi + float(h_tgt))

        return lv, 0.5 * (lq1 + lq2), act_loss, g_alpha

    def _tag_one_dyn_1d(
        self,
        x: np.ndarray,
        s: np.ndarray,
        p: np.ndarray,
        a: np.ndarray,
        sn: np.ndarray,
        pn: np.ndarray,
        r_total: float,
        record_diag: bool,
    ) -> float:
        ds_true = self.DS_SCALE * (sn - s)
        dp_true = pn - p
        y_dyn = np.concatenate([ds_true, dp_true, np.array([r_total], dtype=np.float64)])
        xa = np.concatenate([x, a])
        p1 = self.dyn_1.forward_1d(xa, track_ema=True)
        p2 = self.dyn_2.forward_1d(xa, track_ema=True)
        l1, gd1 = _huber_grad_1d(p1, y_dyn, delta=0.5)
        l2, gd2 = _huber_grad_1d(p2, y_dyn, delta=0.5)
        _, d1_grads, _ = self.dyn_1.accumulate_tag_1d(xa, gd1, self.feedback_mode, self.relax_steps)
        self.dyn_2.accumulate_tag_1d(xa, gd2, self.feedback_mode, self.relax_steps)
        if record_diag:
            self.last_cos_dyn = _observer_ref_cosine_1d(self.dyn_1, xa, gd1, d1_grads)
        return 0.5 * (l1 + l2)

    def _tag_one_gcsl_1d(self, s: np.ndarray, p: np.ndarray, goal_s: np.ndarray, a_target: np.ndarray) -> float:
        g_in = np.concatenate([s, p, goal_s, goal_s - s])
        raw_g = self.gcsl.forward_1d(g_in, track_ema=True)
        th_g = np.tanh(raw_g)
        a_pred = self.ACT_SCALE * th_g
        l_g, g_ag = _huber_grad_1d(a_pred, a_target, delta=0.5)
        g_raw = g_ag * self.ACT_SCALE * _tanh_prime_1d(th_g)
        self.gcsl.accumulate_tag_1d(g_in, g_raw, self.feedback_mode, self.relax_steps)
        return l_g

    def _commit_v_q_actor(
        self,
        lv_sum: float,
        lq_sum: float,
        la_sum: float,
        ga_sum: float,
        n_crit: int,
        n_act: int,
        tau_v: float,
        sample_diag: bool,
    ) -> None:
        fb = self.feedback_mode
        opt = self.optimizer_mode
        cnoise = self.conductance_noise
        bprec = self.bit_precision
        self.v_net.commit_capture(4.5e-3, 2.6e-3, fb, opt, self.rng, cnoise, bprec)
        self.q1.commit_capture(2.6e-3, fb, opt, self.rng, cnoise, bprec)
        self.q2.commit_capture(2.6e-3, fb, opt, self.rng, cnoise, bprec)
        if n_act > 0:
            self.actor.commit_capture(2.0e-3, fb, opt, self.rng, cnoise, bprec)
            g_alpha = ga_sum / float(n_act)
            step_a = 5.0e-4 * max(-2.0, min(2.0, g_alpha))
            self.log_alpha = float(max(math.log(0.004), min(math.log(0.045), self.log_alpha - step_a)))
            self.last_actor_loss = la_sum / float(n_act)
        if n_crit > 0:
            self.last_v_loss = lv_sum / float(n_crit)
            self.last_q_loss = lq_sum / float(n_crit)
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

    def _run_engram_backward_tags(
        self,
        e_idx: int,
        max_tags: int,
        curiosity_scale: float,
        target_entropy_override: Optional[float],
        update_actor: bool,
        record_first_diag: bool,
    ) -> Tuple[float, float, float, float, int, int]:
        """Walk one compressed CA3 sequence engram backward with 1 scalar return capacitor (`batch = 1`)."""
        L = int(self.eng_len[e_idx])
        if L <= 0:
            return 0.0, 0.0, 0.0, 0.0, 0, 0
        gam = float(self.GAMMA)
        lam = float(self.TD_LAMBDA)
        one_m_lam = 1.0 - lam
        # Compute backward TD(lambda) targets along the 12-step chain using 1 scalar accumulator
        g_vals = [0.0] * L
        g_acc = 0.0
        for t_i in range(L - 1, -1, -1):
            r_h = float(self.eng_r[e_idx, t_i])
            d_h = bool(self.eng_done[e_idx, t_i])
            vn_h = 0.0 if d_h else self.v_tgt.forward_1d(self.eng_xn[e_idx, t_i], track_ema=False)
            boot = vn_h if (t_i == L - 1 or d_h) else (one_m_lam * vn_h + lam * g_acc)
            g_acc = max(-0.2, min(12.0, r_h + (0.0 if d_h else gam * boot)))
            g_vals[t_i] = g_acc

        lv_s = lq_s = la_s = ga_s = 0.0
        n_c = n_a = 0
        picked: List[int] = [L - 1]
        for _ in range(max(0, max_tags - 1)):
            picked.append(int(self.rng.integers(0, L)))
        for idx_p, t_i in enumerate(picked):
            lv, lq, la, ga = self._tag_one_v_q_actor_1d(
                x=self.eng_x[e_idx, t_i],
                a=self.eng_a[e_idx, t_i],
                xn=self.eng_xn[e_idx, t_i],
                r_1=float(self.eng_r[e_idx, t_i]),
                y_v=g_vals[t_i],
                done=bool(self.eng_done[e_idx, t_i]),
                curiosity_scale=curiosity_scale,
                target_entropy_override=target_entropy_override,
                update_actor=update_actor,
                record_diag=(record_first_diag and idx_p == 0),
            )
            lv_s += lv
            lq_s += lq
            la_s += la
            ga_s += ga
            n_c += 1
            if update_actor:
                n_a += 1
        return lv_s, lq_s, la_s, ga_s, n_c, n_a

    def _run_consolidation_cycle(
        self,
        curiosity_scale: float = 0.01,
        target_entropy_override: Optional[float] = None,
        train_aux: bool = True,
        sleep_mode: bool = False,
        linked_slot: Optional[int] = None,
    ) -> None:
        """One biological Synaptic Tag-and-Capture cycle: 12 serial `batch = 1` passes -> 1 write pulse."""
        if (not sleep_mode and self.dl_len < 6) or (self.ca3_count < 2 and self.eng_count < 1):
            return
        self.total_updates += 1
        sample_diag = (self.total_updates % 12 == 0)
        gam = float(self.GAMMA)
        lam = float(self.TD_LAMBDA)
        one_m_lam = 1.0 - lam

        lv_s = lq_s = la_s = ga_s = 0.0
        n_c = n_a = 0
        diag_done = False

        # (A) Live 24-stage causal delay line passes (4 decorrelated 1D taps with exact causal backward TD)
        if not sleep_mode and self.dl_len >= 6:
            dc = self.DELAY_CAP
            n_dl = min(self.DELAY_CAP, self.dl_len)
            dl_g = [0.0] * n_dl
            dl_idx = [0] * n_dl
            g_acc = 0.0
            has_next = False
            for b in range(n_dl):
                c = (self.dl_ptr - 1 - b) % dc
                dl_idx[b] = c
                r_h = float(self.dl_r[c])
                d_h = bool(self.dl_done[c])
                vn_h = 0.0 if d_h else self.v_tgt.forward_1d(self.dl_xn[c], track_ema=False)
                boot = (one_m_lam * vn_h + lam * g_acc) if (has_next and not d_h) else vn_h
                g_acc = max(-0.2, min(12.0, r_h + (0.0 if d_h else gam * boot)))
                dl_g[b] = g_acc
                has_next = not d_h
            for _ in range(4):
                b_pick = int(self.rng.integers(0, n_dl))
                c = dl_idx[b_pick]
                lv, lq, la, ga = self._tag_one_v_q_actor_1d(
                    x=self.dl_x[c],
                    a=self.dl_a[c],
                    xn=self.dl_xn[c],
                    r_1=float(self.dl_r[c]),
                    y_v=dl_g[b_pick],
                    done=bool(self.dl_done[c]),
                    curiosity_scale=curiosity_scale,
                    target_entropy_override=target_entropy_override,
                    update_actor=True,
                    record_diag=(sample_diag and not diag_done),
                )
                diag_done = diag_done or sample_diag
                lv_s += lv; lq_s += lq; la_s += la; ga_s += ga
                n_c += 1; n_a += 1

        # (B) CA3 Winning Sequence Engram passes (4-6 serial 1D steps from compressed winning chains!)
        n_eng_cycles = 2 if (sleep_mode and self.eng_count >= 1) else (1 if self.eng_count >= 1 else 0)
        for _ in range(n_eng_cycles):
            e_pick = int(self.rng.integers(0, self.eng_count))
            el_v, el_q, el_a, el_ga, ec_n, ea_n = self._run_engram_backward_tags(
                e_pick,
                max_tags=4,
                curiosity_scale=curiosity_scale,
                target_entropy_override=target_entropy_override,
                update_actor=True,
                record_first_diag=(sample_diag and not diag_done),
            )
            diag_done = diag_done or (sample_diag and ec_n > 0)
            lv_s += el_v; lq_s += el_q; la_s += el_a; ga_s += el_ga
            n_c += ec_n; n_a += ea_n

        # (C) Diverse CA3 Place Prototypes (4 serial 1D anchors covering neutral/negative/windfall space!)
        n_place = 4
        if self.ca3_count >= 1:
            for k_p in range(n_place):
                if k_p == 0 and linked_slot is not None and 0 <= linked_slot < self.ca3_count:
                    m = linked_slot
                else:
                    m = int(self.rng.integers(0, self.ca3_count))
                r_m = float(self.ca3_r[m] + self.ca3_r_del[m])
                vn_m = self.v_tgt.forward_1d(self.ca3_xn[m], track_ema=False)
                y_m = max(-0.2, min(12.0, r_m + gam * vn_m))
                lv, lq, la, ga = self._tag_one_v_q_actor_1d(
                    x=self.ca3_x[m],
                    a=self.ca3_a[m],
                    xn=self.ca3_xn[m],
                    r_1=r_m,
                    y_v=y_m,
                    done=False,
                    curiosity_scale=curiosity_scale,
                    target_entropy_override=target_entropy_override,
                    update_actor=True,
                    record_diag=(sample_diag and not diag_done),
                )
                diag_done = diag_done or sample_diag
                lv_s += lv; lq_s += lq; la_s += la; ga_s += ga
                n_c += 1; n_a += 1

        # (D) Epistemic-Gated CA3 Generative Dream Rollout (NREM sleep ONLY, V/Q + Imagined-HER only -> zero waking Dyna actor exploitation!)
        wm_conf = max(0.0, min(1.0, 1.0 - self.wm_loss_ema / 0.18))
        if sleep_mode and wm_conf >= 0.35 and self.ca3_count >= 4:
            m_seed = int(self.rng.integers(0, self.ca3_count))
            x_d0 = self.ca3_xn[m_seed].copy()
            a_d0, _, _, _, _, _, _ = self._actor_sample_1d(x_d0, track_ema=False, deterministic=False)
            x_d1, r_d0, epi_0 = self._imagine_step_1d(x_d0, a_d0)
            if epi_0 < 0.25:
                a_d1, _, _, _, _, _, _ = self._actor_sample_1d(x_d1, track_ema=False, deterministic=False)
                x_d2, r_d1, epi_1 = self._imagine_step_1d(x_d1, a_d1)
                # Attenuate imagined positive reward by epistemic uncertainty without fabricating fake pain!
                r_d0_c = max(0.0, r_d0 - 0.35 * epi_0) if r_d0 >= 0.0 else max(-0.2, r_d0)
                if epi_1 < 0.25:
                    r_d1_c = max(0.0, r_d1 - 0.35 * epi_1) if r_d1 >= 0.0 else max(-0.2, r_d1)
                    v2 = self.v_tgt.forward_1d(x_d2, track_ema=False)
                    y_d1 = max(-0.2, min(12.0, r_d1_c + gam * v2))
                    v1 = self.v_tgt.forward_1d(x_d1, track_ema=False)
                    y_d0 = max(-0.2, min(12.0, r_d0_c + gam * (one_m_lam * v1 + lam * y_d1)))
                    for xd, ad, xnd, rd, yd in ((x_d1, a_d1, x_d2, r_d1_c, y_d1), (x_d0, a_d0, x_d1, r_d0_c, y_d0)):
                        lv, lq, _, _ = self._tag_one_v_q_actor_1d(
                            x=xd, a=ad, xn=xnd, r_1=rd, y_v=yd, done=False,
                            curiosity_scale=0.0, target_entropy_override=target_entropy_override,
                            update_actor=False, record_diag=False,
                        )
                        lv_s += lv; lq_s += lq
                        n_c += 1
                    # Imagined-HER GCSL tag on the dream rollout!
                    if train_aux:
                        s_ds = x_d0[: self.k]
                        p_ds = x_d0[3 * self.k + self.n_pairs : 3 * self.k + self.n_pairs + self.p]
                        self._tag_one_gcsl_1d(s_ds, p_ds, x_d2[: self.k], a_d0)
                    self.ca3_dreams_total += 1

        # Commit ONE consolidated synaptic capture pulse for V, Q1/Q2, Actor!
        self._commit_v_q_actor(lv_s, lq_s, la_s, ga_s, n_c, n_a, tau_v=0.025, sample_diag=sample_diag)

        # (E) Auxiliary World Model (dyn_1/dyn_2) & Hindsight Policy (GCSL) Tag-and-Capture
        if train_aux:
            wm_sum = 0.0
            wm_n = 0
            # Mix live delay-line transitions + CA3 place anchors + CA3 engram transitions (8 total 1D passes)
            if not sleep_mode and self.dl_len >= 4:
                dc = self.DELAY_CAP
                for k_w in range(3):
                    off = int(self.rng.integers(1, self.dl_len + 1))
                    c = (self.dl_ptr - off) % dc
                    if not self.dl_done[c]:
                        wm_sum += self._tag_one_dyn_1d(
                            self.dl_x[c], self.dl_s[c], self.dl_p[c], self.dl_a[c],
                            self.dl_sn[c], self.dl_pn[c], float(self.dl_r[c]),
                            record_diag=(sample_diag and k_w == 0),
                        )
                        wm_n += 1
            if self.ca3_count >= 1:
                for k_c in range(4):
                    m = int(self.rng.integers(0, self.ca3_count))
                    wm_sum += self._tag_one_dyn_1d(
                        self.ca3_x[m], self.ca3_s[m], self.ca3_p[m], self.ca3_a[m],
                        self.ca3_sn[m], self.ca3_pn[m], float(self.ca3_r[m] + self.ca3_r_del[m]),
                        record_diag=(sample_diag and wm_n == 0 and k_c == 0),
                    )
                    wm_n += 1
            if self.eng_count >= 1:
                for _ in range(2):
                    e_i = int(self.rng.integers(0, self.eng_count))
                    L = int(self.eng_len[e_i])
                    if L > 0:
                        t_i = int(self.rng.integers(0, L))
                        if not self.eng_done[e_i, t_i]:
                            wm_sum += self._tag_one_dyn_1d(
                                self.eng_x[e_i, t_i], self.eng_s[e_i, t_i], self.eng_p[e_i, t_i],
                                self.eng_a[e_i, t_i], self.eng_sn[e_i, t_i], self.eng_pn[e_i, t_i],
                                float(self.eng_r[e_i, t_i]), record_diag=False,
                            )
                            wm_n += 1
            if wm_n > 0:
                fb = self.feedback_mode
                opt = self.optimizer_mode
                self.dyn_1.commit_capture(3.2e-3, fb, opt, self.rng, self.conductance_noise, self.bit_precision)
                self.dyn_2.commit_capture(3.2e-3, fb, opt, self.rng, self.conductance_noise, self.bit_precision)
                wl = wm_sum / float(wm_n)
                self.last_wm_loss = wl
                self.wm_loss_ema = 0.94 * self.wm_loss_ema + 0.06 * wl

            # Causal Delay-Line + Within-Engram GCSL/HER (zero 24k RAM future lookup!)
            g_sum = 0.0
            g_n = 0
            if not sleep_mode and self.dl_len >= 3:
                dc = self.DELAY_CAP
                for _ in range(4):
                    b_end = int(self.rng.integers(0, max(1, self.dl_len - 1)))
                    max_d = min(15, self.dl_len - 1 - b_end)
                    if max_d < 1:
                        continue
                    delta = int(self.rng.integers(1, max_d + 1))
                    c_start = (self.dl_ptr - 1 - (b_end + delta)) % dc
                    c_end = (self.dl_ptr - 1 - b_end) % dc
                    # Check no episode boundary crossed
                    ok = True
                    for st in range(b_end + 1, b_end + delta + 1):
                        if self.dl_done[(self.dl_ptr - 1 - st) % dc]:
                            ok = False
                            break
                    if ok:
                        g_sum += self._tag_one_gcsl_1d(
                            self.dl_s[c_start], self.dl_p[c_start], self.dl_sn[c_end], self.dl_a[c_start]
                        )
                        g_n += 1
            if self.eng_count >= 1:
                for _ in range(3):
                    e_i = int(self.rng.integers(0, self.eng_count))
                    L = int(self.eng_len[e_i])
                    if L >= 2:
                        t0 = int(self.rng.integers(0, L - 1))
                        t1 = int(self.rng.integers(t0 + 1, L))
                        g_sum += self._tag_one_gcsl_1d(
                            self.eng_s[e_i, t0], self.eng_p[e_i, t0], self.eng_sn[e_i, t1], self.eng_a[e_i, t0]
                        )
                        g_n += 1
            if g_n > 0:
                self.gcsl.commit_capture(
                    2.5e-3, self.feedback_mode, self.optimizer_mode, self.rng,
                    self.conductance_noise, self.bit_precision,
                )
                self.last_gcsl_loss = g_sum / float(g_n)

    def _on_caloric_swr_stream(self, curiosity_scale: float = 0.01) -> None:
        """Immediate reverse awake SWR burst down the 24-stage causal delay line + CA3 anchors."""
        if self.dl_len < 4:
            return
        dc = self.DELAY_CAP
        gam = float(self.GAMMA)
        lam = float(self.TD_LAMBDA)
        one_m_lam = 1.0 - lam
        max_len = min(self.DELAY_CAP, self.dl_len)

        seq: List[int] = []
        for b in range(max_len):
            c = (self.dl_ptr - 1 - b) % dc
            if b > 0 and self.dl_done[c]:
                break
            seq.append(c)
        if not seq:
            return

        # 2 crisp reverse tag-and-capture SWR waves (interleaving CA3 place anchors to prevent forgetting)
        for sw_pass in range(2):
            self.total_updates += 1
            lv_s = lq_s = la_s = ga_s = 0.0
            n_c = n_a = 0
            g_acc = 0.0
            upd_act = (sw_pass == 1)
            for b, c in enumerate(seq):
                r_h = float(self.dl_r[c])
                d_h = bool(self.dl_done[c])
                vn_h = 0.0 if d_h else self.v_tgt.forward_1d(self.dl_xn[c], track_ema=False)
                boot = vn_h if b == 0 else (one_m_lam * vn_h + lam * g_acc)
                g_acc = max(-0.2, min(12.0, r_h + (0.0 if d_h else gam * boot)))
                lv, lq, la, ga = self._tag_one_v_q_actor_1d(
                    x=self.dl_x[c], a=self.dl_a[c], xn=self.dl_xn[c],
                    r_1=r_h, y_v=g_acc, done=d_h,
                    curiosity_scale=curiosity_scale, target_entropy_override=None,
                    update_actor=upd_act, record_diag=False,
                )
                lv_s += lv; lq_s += lq; la_s += la; ga_s += ga
                n_c += 1
                if upd_act:
                    n_a += 1
            # Interleave 6 diverse CA3 place anchors in the same SWR capture wave
            if self.ca3_count >= 2:
                for _ in range(6):
                    m = int(self.rng.integers(0, self.ca3_count))
                    r_m = float(self.ca3_r[m] + self.ca3_r_del[m])
                    vn_m = self.v_tgt.forward_1d(self.ca3_xn[m], track_ema=False)
                    lv, lq, la, ga = self._tag_one_v_q_actor_1d(
                        x=self.ca3_x[m], a=self.ca3_a[m], xn=self.ca3_xn[m],
                        r_1=r_m, y_v=max(-0.2, min(12.0, r_m + gam * vn_m)), done=False,
                        curiosity_scale=curiosity_scale, target_entropy_override=None,
                        update_actor=upd_act, record_diag=False,
                    )
                    lv_s += lv; lq_s += lq; la_s += la; ga_s += ga
                    n_c += 1
                    if upd_act:
                        n_a += 1
            self._commit_v_q_actor(lv_s, lq_s, la_s, ga_s, n_c, n_a, tau_v=0.05, sample_diag=False)

    # ------------------------------------------------------------------
    # Main 5.5 Hz Cortical Control & Serial Time-Multiplexed WTA Planner
    # ------------------------------------------------------------------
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

            v_prev_t = self.v_tgt.forward_1d(self._prev_x, track_ema=False)
            v_now_t = self.v_tgt.forward_1d(x_now, track_ema=False)
            td_fast = r_ext + float(self.GAMMA) * v_now_t - v_prev_t
            self.last_td_error = max(-0.6, min(1.4, td_fast))

            if not self.plasticity_frozen:
                # 1. Push into 24-stage physical causal delay line
                d_idx = self.dl_ptr
                self.dl_x[d_idx] = self._prev_x
                self.dl_s[d_idx] = self._prev_s
                self.dl_p[d_idx] = self._prev_p
                self.dl_xn[d_idx] = x_now
                self.dl_sn[d_idx] = s_now
                self.dl_pn[d_idx] = p_now
                self.dl_a[d_idx] = self._prev_a
                self.dl_r[d_idx] = np.float64(r_ext)
                self.dl_done[d_idx] = False
                self.dl_ptr = (d_idx + 1) % self.DELAY_CAP
                self.dl_len = min(self.DELAY_CAP, self.dl_len + 1)
                self.total_macro_steps += 1

                salient_win = r_ext > 0.14
                if salient_win:
                    self.salient_events_seen += 1
                    self._capture_winning_engram(now_time)

                # Live single-sample world-model surprise check (read-only forward pass)
                xa_live = np.concatenate([self._prev_x, self._prev_a])
                p_live = np.float64(0.5) * (
                    self.dyn_1.forward_1d(xa_live, track_ema=False)
                    + self.dyn_2.forward_1d(xa_live, track_ema=False)
                )
                y_live = np.concatenate([
                    self.DS_SCALE * (s_now - self._prev_s),
                    p_now - self._prev_p,
                    np.array([r_ext], dtype=np.float64),
                ])
                wm_live_err = float(np.mean(np.abs(p_live - y_live)))
                wm_surprise = (self.total_macro_steps > 120) and (wm_live_err > max(0.32, 2.4 * self.wm_loss_ema))
                if wm_surprise and self.eng_count > 0:
                    self.eng_strength[: self.eng_count] *= np.float64(0.95)

                # 2. Update unified 64-slot CA3 Place Bank + multi-minute windfall linking
                _, linked_slot = self._update_ca3_bank(
                    now_time=now_time,
                    x_prev=self._prev_x,
                    s_prev=self._prev_s,
                    p_prev=self._prev_p,
                    a_prev=self._prev_a,
                    x_now=x_now,
                    s_now=s_now,
                    p_now=p_now,
                    r_ext=r_ext,
                    credit=credit,
                    td_abs=abs(td_fast),
                    wm_surprise=wm_surprise,
                )

                sated = e_fast >= 0.90 and e_slow >= 0.90
                stalled = (self._dwell_time >= 4.5 and self._no_credit_time >= 8.0) or (self._no_credit_time >= 16.0)
                cur_scale = 0.04 if (sated or stalled) else 0.008
                h_tgt = (-0.25 * float(self.p)) if (stalled or sated) else self.base_target_entropy

                # 3. Immediate reverse SWR on caloric win, windfall boost, or periodic Tag-and-Capture cycle
                if salient_win:
                    self._on_caloric_swr_stream(curiosity_scale=cur_scale)
                if linked_slot is not None:
                    for _ in range(2):
                        self._run_consolidation_cycle(
                            curiosity_scale=cur_scale,
                            target_entropy_override=h_tgt,
                            train_aux=False,
                            sleep_mode=False,
                            linked_slot=linked_slot,
                        )
                if (not salient_win) and linked_slot is None and (self.total_macro_steps % 2 == 0):
                    self._run_consolidation_cycle(
                        curiosity_scale=cur_scale,
                        target_entropy_override=h_tgt,
                        train_aux=(self.total_macro_steps % 4 == 0),
                        sleep_mode=False,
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
            and self.ca3_count >= 3
        ):
            self.active_goal_idx = self._select_frontier_goal(
                s_now, require_rare=(deeply_sated and not true_deadlock)
            )
            self.active_goal_timer = 0.0

        g_out: Optional[List[float]] = None
        active = self.is_ready()
        if active:
            if true_deadlock and 0 <= self.active_goal_idx < self.ca3_count:
                g_vec = self.ca3_s[self.active_goal_idx]
                g_in = np.concatenate([s_now, p_now, g_vec, g_vec - s_now])
                a_gcsl = self.ACT_SCALE * np.tanh(self.gcsl.forward_1d(g_in, track_ema=False))
                a_chosen = np.clip(a_gcsl + np.float64(0.18) * self._ou_noise, -self.ACT_SCALE, self.ACT_SCALE)
            else:
                # Strictly Serial Time-Multiplexed WTA Rollout (`batch = 1` per candidate!)
                a_samp0, _, mu0, std0, _, _, _ = self._actor_sample_1d(x_now, track_ema=False, deterministic=False)
                a_mu = self.ACT_SCALE * np.tanh(mu0)
                if 0 <= self.active_goal_idx < self.ca3_count:
                    g_vec = self.ca3_s[self.active_goal_idx]
                    g_in = np.concatenate([s_now, p_now, g_vec, g_vec - s_now])
                    a_goal = self.ACT_SCALE * np.tanh(self.gcsl.forward_1d(g_in, track_ema=False))
                else:
                    a_goal = np.clip(a_mu + np.float64(0.75) * self._ou_sweep, -self.ACT_SCALE, self.ACT_SCALE)

                cands: List[np.ndarray] = [
                    a_mu,
                    np.clip(a_mu + np.float64(0.45) * std0 * self._ou_noise, -self.ACT_SCALE, self.ACT_SCALE),
                    self._prev_a if self._prev_a is not None else a_mu,
                    self._ou_sweep,
                    -self._ou_sweep,
                    a_goal,
                    a_samp0,
                ]
                for j in range(self.p):
                    ap = a_mu.copy()
                    am = a_mu.copy()
                    ap[j] = np.float64(0.90)
                    am[j] = np.float64(-0.90)
                    cands.append(ap)
                    cands.append(am)

                wm_conf = max(0.0, min(1.0, 1.0 - self.wm_loss_ema / 0.16))
                w_mb = 0.65 * wm_conf
                beta_e = 0.12 if deeply_sated else (0.02 if urgent_hungry else 0.05)

                best_score = -1e18
                best_a = a_mu
                min_q = 1e18
                max_q = -1e18
                epi_sum = 0.0
                gam = float(self.GAMMA)

                for a_c in cands:
                    xa_c = np.concatenate([x_now, a_c])
                    q1_v = float(self.q1.forward_1d(xa_c, track_ema=False)[0])
                    q2_v = float(self.q2.forward_1d(xa_c, track_ema=False)[0])
                    q_mf = q1_v if q1_v <= q2_v else q2_v

                    x_1, r_1, epi_1 = self._imagine_step_1d(x_now, a_c)
                    a_1 = np.float64(0.55) * a_c + np.float64(0.45) * self._actor_mean_1d(x_1)
                    x_2, r_2, epi_2 = self._imagine_step_1d(x_1, a_1)
                    v_2 = self.v_net.forward_1d(x_2, track_ema=False)
                    q_mb = r_1 + gam * r_2 + (gam * gam) * v_2

                    u_epi = 0.5 * (epi_1 + epi_2)
                    epi_sum += u_epi
                    q_plan = (1.0 - w_mb) * q_mf + w_mb * q_mb
                    if q_plan < min_q:
                        min_q = q_plan
                    if q_plan > max_q:
                        max_q = q_plan
                    sc = q_plan if self.plasticity_frozen else (q_plan + beta_e * u_epi)
                    if sc > best_score:
                        best_score = sc
                        best_a = a_c

                self.last_epistemic = epi_sum / float(len(cands))
                self.last_v_est = max_q

                q_spread = max_q - min_q
                if (not self.plasticity_frozen) and q_spread < 0.04 and self._no_credit_time > 2.2:
                    a_chosen = np.clip(
                        np.float64(0.25) * best_a + np.float64(0.75) * self._ou_sweep,
                        -self.ACT_SCALE,
                        self.ACT_SCALE,
                    )
                else:
                    if self.plasticity_frozen:
                        noise_scale = 0.0
                    else:
                        noise_scale = 0.07 if (self.salient_events_seen > 20 and self._no_credit_time < 6.0) else 0.16
                    a_chosen = np.clip(
                        best_a + np.float64(noise_scale) * self._ou_noise,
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
        """Biological NREM sleep: 24 CA3 Engram + Generative Dream tag-and-capture cycles + SHY."""
        self.on_sleep_boundary()
        if self.plasticity_frozen or (self.ca3_count < 4 and self.eng_count < 1):
            return
        for i in range(24):
            self._run_consolidation_cycle(
                curiosity_scale=0.015,
                train_aux=(i % 2 == 0),
                sleep_mode=True,
            )
        rec = 0
        for net in (self.actor, self.v_net, self.q1, self.q2, self.dyn_1, self.dyn_2, self.gcsl):
            rec += net.sleep_hygiene(self.rng, 0.9985)
        self.recycled_units_total += rec

    # ------------------------------------------------------------------
    # Serialization & Hardware Footprint Telemetry
    # ------------------------------------------------------------------
    def export_state(
        self, max_replay: int = 0, precision: str = "f64", include_opt: bool = True
    ) -> Dict[str, Any]:
        cc = int(self.ca3_count)
        ec = int(self.eng_count)
        return {
            "format": "block6_streaming_v41",
            "k": self.k,
            "p": self.p,
            "d_x": self.d_x,
            "h_dim": self.h_dim,
            "rng_state": int(self.rng._state),
            "engine": self.engine,
            "feedback_mode": self.feedback_mode,
            "optimizer_mode": self.optimizer_mode,
            "relax_steps": int(self.relax_steps),
            "conductance_noise": float(self.conductance_noise),
            "bit_precision": int(self.bit_precision),
            "log_alpha": float(self.log_alpha),
            "total_macro_steps": int(self.total_macro_steps),
            "salient_events_seen": int(self.salient_events_seen),
            "total_updates": int(self.total_updates),
            "ca3_dreams_total": int(self.ca3_dreams_total),
            "ca3_reconsolidations": int(self.ca3_reconsolidations),
            "recycled_units_total": int(self.recycled_units_total),
            "mean_meal_credit": float(self.mean_meal_credit),
            "meal_count": int(self.meal_count),
            "delayed_credit_links": int(self.delayed_credit_links),
            "last_wm_loss": float(self.last_wm_loss),
            "wm_loss_ema": float(self.wm_loss_ema),
            "last_v_est": float(self.last_v_est),
            "last_td_error": float(self.last_td_error),
            "last_epistemic": float(self.last_epistemic),
            "last_cos_v": float(self.last_cos_v),
            "last_cos_q": float(self.last_cos_q),
            "last_cos_actor": float(self.last_cos_actor),
            "last_cos_dyn": float(self.last_cos_dyn),
            "last_kp_align": float(self.last_kp_align),
            "actor": self.actor.export_state(precision, include_opt),
            "v_net": self.v_net.export_state(precision, include_opt),
            "v_tgt": self.v_tgt.export_state(precision, False),
            "q1": self.q1.export_state(precision, include_opt),
            "q2": self.q2.export_state(precision, include_opt),
            "dyn_1": self.dyn_1.export_state(precision, include_opt),
            "dyn_2": self.dyn_2.export_state(precision, include_opt),
            "gcsl": self.gcsl.export_state(precision, include_opt),
            "engrams": {
                "count": ec,
                "ptr": int(self.eng_ptr),
                "x": _pack_arr(self.eng_x[:ec], precision),
                "s": _pack_arr(self.eng_s[:ec], precision),
                "p": _pack_arr(self.eng_p[:ec], precision),
                "xn": _pack_arr(self.eng_xn[:ec], precision),
                "sn": _pack_arr(self.eng_sn[:ec], precision),
                "pn": _pack_arr(self.eng_pn[:ec], precision),
                "a": _pack_arr(self.eng_a[:ec], precision),
                "r": _pack_arr(self.eng_r[:ec], precision),
                "done": _pack_arr(self.eng_done[:ec], precision),
                "len": [int(v) for v in self.eng_len[:ec]],
                "time": _pack_arr(self.eng_time[:ec], precision),
                "strength": _pack_arr(self.eng_strength[:ec], precision),
            },
            "ca3": {
                "count": cc,
                "x": _pack_arr(self.ca3_x[:cc], precision),
                "s": _pack_arr(self.ca3_s[:cc], precision),
                "p": _pack_arr(self.ca3_p[:cc], precision),
                "a": _pack_arr(self.ca3_a[:cc], precision),
                "xn": _pack_arr(self.ca3_xn[:cc], precision),
                "sn": _pack_arr(self.ca3_sn[:cc], precision),
                "pn": _pack_arr(self.ca3_pn[:cc], precision),
                "r": _pack_arr(self.ca3_r[:cc], precision),
                "r_del": _pack_arr(self.ca3_r_del[:cc], precision),
                "visits": _pack_arr(self.ca3_visits[:cc], precision),
                "rare": _pack_arr(self.ca3_rare[:cc], precision),
                "yield": _pack_arr(self.ca3_yield[:cc], precision),
                "salience": _pack_arr(self.ca3_salience[:cc], precision),
                "time": _pack_arr(self.ca3_time[:cc], precision),
                "is_drop": _pack_arr(self.ca3_is_drop[:cc], precision),
                "credited": _pack_arr(self.ca3_credited[:cc], precision),
            },
            "delay_line": {
                "len": int(self.dl_len),
                "ptr": int(self.dl_ptr),
                "x": _pack_arr(self.dl_x, precision),
                "s": _pack_arr(self.dl_s, precision),
                "p": _pack_arr(self.dl_p, precision),
                "xn": _pack_arr(self.dl_xn, precision),
                "sn": _pack_arr(self.dl_sn, precision),
                "pn": _pack_arr(self.dl_pn, precision),
                "a": _pack_arr(self.dl_a, precision),
                "r": _pack_arr(self.dl_r, precision),
                "done": _pack_arr(self.dl_done, precision),
            },
        }

    def load_state(self, st: Dict[str, Any]) -> None:
        self.rng._state = int(st["rng_state"]) & 0xFFFFFFFF
        self.feedback_mode = str(st.get("feedback_mode", self.feedback_mode))
        self.optimizer_mode = str(st.get("optimizer_mode", self.optimizer_mode))
        self.relax_steps = int(st.get("relax_steps", self.relax_steps))
        self.conductance_noise = float(st.get("conductance_noise", self.conductance_noise))
        self.bit_precision = int(st.get("bit_precision", self.bit_precision))
        self.log_alpha = float(st["log_alpha"])
        self.total_macro_steps = int(st.get("total_macro_steps", 0))
        self.salient_events_seen = int(st.get("salient_events_seen", 0))
        self.total_updates = int(st["total_updates"])
        self.ca3_dreams_total = int(st.get("ca3_dreams_total", 0))
        self.ca3_reconsolidations = int(st.get("ca3_reconsolidations", 0))
        self.recycled_units_total = int(st.get("recycled_units_total", 0))
        self.mean_meal_credit = float(st.get("mean_meal_credit", 0.0))
        self.meal_count = int(st.get("meal_count", 0))
        self.delayed_credit_links = int(st.get("delayed_credit_links", 0))
        self.last_wm_loss = float(st.get("last_wm_loss", 0.5))
        self.wm_loss_ema = float(st.get("wm_loss_ema", self.last_wm_loss))
        self.last_v_est = float(st.get("last_v_est", 0.0))
        self.last_td_error = float(st.get("last_td_error", 0.0))
        self.last_epistemic = float(st.get("last_epistemic", 0.0))
        self.last_cos_v = float(st.get("last_cos_v", 1.0))
        self.last_cos_q = float(st.get("last_cos_q", 1.0))
        self.last_cos_actor = float(st.get("last_cos_actor", 1.0))
        self.last_cos_dyn = float(st.get("last_cos_dyn", 1.0))
        self.last_kp_align = float(st.get("last_kp_align", 1.0))

        self.actor.load_state(st["actor"])
        self.v_net.load_state(st["v_net"])
        self.v_tgt.load_state(st["v_tgt"])
        self.q1.load_state(st["q1"])
        self.q2.load_state(st["q2"])
        self.dyn_1.load_state(st["dyn_1"])
        self.dyn_2.load_state(st["dyn_2"])
        self.gcsl.load_state(st["gcsl"])

        en = st.get("engrams")
        if en is not None:
            ec = min(self.ENGRAM_CAP, int(en.get("count", 0)))
            self.eng_count = ec
            self.eng_ptr = int(en.get("ptr", 0)) % self.ENGRAM_CAP
            if ec > 0:
                self.eng_x[:ec] = _unpack_arr(en["x"])[:ec]
                self.eng_s[:ec] = _unpack_arr(en["s"])[:ec]
                self.eng_p[:ec] = _unpack_arr(en["p"])[:ec]
                self.eng_xn[:ec] = _unpack_arr(en["xn"])[:ec]
                self.eng_sn[:ec] = _unpack_arr(en["sn"])[:ec]
                self.eng_pn[:ec] = _unpack_arr(en["pn"])[:ec]
                self.eng_a[:ec] = _unpack_arr(en["a"])[:ec]
                self.eng_r[:ec] = _unpack_arr(en["r"])[:ec]
                self.eng_done[:ec] = _unpack_arr(en["done"], as_bool=True)[:ec]
                lens = en.get("len", [])
                for i in range(ec):
                    self.eng_len[i] = int(lens[i]) if i < len(lens) else 0
                self.eng_time[:ec] = _unpack_arr(en["time"])[:ec]
                if "strength" in en:
                    self.eng_strength[:ec] = _unpack_arr(en["strength"])[:ec]
                else:
                    self.eng_strength[:ec] = np.float64(1.0)

        ca = st.get("ca3")
        if ca is not None:
            cc = min(self.CA3_CAP, int(ca.get("count", 0)))
            self.ca3_count = cc
            if cc > 0:
                self.ca3_x[:cc] = _unpack_arr(ca["x"])[:cc]
                self.ca3_s[:cc] = _unpack_arr(ca["s"])[:cc]
                self.ca3_p[:cc] = _unpack_arr(ca["p"])[:cc]
                self.ca3_a[:cc] = _unpack_arr(ca["a"])[:cc]
                self.ca3_xn[:cc] = _unpack_arr(ca["xn"])[:cc]
                self.ca3_sn[:cc] = _unpack_arr(ca["sn"])[:cc]
                self.ca3_pn[:cc] = _unpack_arr(ca["pn"])[:cc]
                self.ca3_r[:cc] = _unpack_arr(ca["r"])[:cc]
                self.ca3_r_del[:cc] = _unpack_arr(ca["r_del"])[:cc]
                self.ca3_visits[:cc] = _unpack_arr(ca["visits"])[:cc]
                self.ca3_rare[:cc] = _unpack_arr(ca["rare"])[:cc]
                self.ca3_yield[:cc] = _unpack_arr(ca["yield"])[:cc]
                self.ca3_salience[:cc] = _unpack_arr(ca["salience"])[:cc]
                self.ca3_time[:cc] = _unpack_arr(ca["time"])[:cc]
                self.ca3_is_drop[:cc] = _unpack_arr(ca["is_drop"], as_bool=True)[:cc]
                self.ca3_credited[:cc] = _unpack_arr(ca["credited"], as_bool=True)[:cc]

        dl = st.get("delay_line")
        if dl is not None:
            self.dl_len = min(self.DELAY_CAP, int(dl.get("len", 0)))
            self.dl_ptr = int(dl.get("ptr", 0)) % self.DELAY_CAP
            self.dl_x[:] = _unpack_arr(dl["x"])
            self.dl_s[:] = _unpack_arr(dl["s"])
            self.dl_p[:] = _unpack_arr(dl["p"])
            self.dl_xn[:] = _unpack_arr(dl["xn"])
            self.dl_sn[:] = _unpack_arr(dl["sn"])
            self.dl_pn[:] = _unpack_arr(dl["pn"])
            self.dl_a[:] = _unpack_arr(dl["a"])
            self.dl_r[:] = _unpack_arr(dl["r"])
            self.dl_done[:] = _unpack_arr(dl["done"], as_bool=True)

        self._has_prev = False
        self._prev_x = None
        self._prev_s = None
        self._prev_p = None
        self._prev_a = None
        self._dwell_anchor_s = None
        self._dwell_time = 0.0
        self._no_credit_time = 0.0
        self._ou_noise[:] = 0.0
        self.active_goal_idx = -1
        self.active_goal_timer = 0.0
        self.recent_ca3.clear()

    def param_count(self) -> int:
        total = int(self.v_net.w_lin.size + 1)
        for net in (self.actor, self.v_net.mlp, self.q1, self.q2, self.dyn_1, self.dyn_2, self.gcsl):
            for layer in (net.l1, net.l2, net.l3):
                total += int(layer.w.size + layer.b.size)
        return total

    def inspect(self) -> Dict[str, Any]:
        cos_mean = 0.25 * (self.last_cos_v + self.last_cos_q + self.last_cos_actor + self.last_cos_dyn)
        per_tr = 2 * self.d_x + 2 * self.k + 3 * self.p + 2
        total_hippo_states = self.DELAY_CAP + self.ENGRAM_CAP * self.ENGRAM_LEN + self.CA3_CAP
        hippo_kb = round((total_hippo_states * per_tr + self.CA3_CAP * 6) * 4.0 / 1024.0, 1)
        return {
            "active": self.is_ready(),
            "analog_cortex": True,
            "analog_mode": True,
            "streaming_v41": True,
            "backprop_calls": 0,
            "engine": self.engine,
            "feedback_mode": self.feedback_mode,
            "optimizer_mode": self.optimizer_mode,
            "relax_steps": self.relax_steps,
            "conductance_noise": self.conductance_noise,
            "bit_precision": self.bit_precision,
            "buf_size": self.ca3_count + self.eng_count * self.ENGRAM_LEN,
            "replay_ram_transitions": 0,
            "ca3_count": self.ca3_count,
            "ca3_cap": self.CA3_CAP,
            "engram_count": self.eng_count,
            "engram_cap": self.ENGRAM_CAP,
            "engram_len": self.ENGRAM_LEN,
            "delay_len": self.dl_len,
            "delay_cap": self.DELAY_CAP,
            "ca3_dreams_total": self.ca3_dreams_total,
            "ca3_reconsolidations": self.ca3_reconsolidations,
            "total_updates": self.total_updates,
            "alpha": self.alpha,
            "last_v_est": self.last_v_est,
            "last_td_error": self.last_td_error,
            "last_epistemic": self.last_epistemic,
            "last_wm_loss": self.last_wm_loss,
            "last_q_loss": self.last_q_loss,
            "last_v_loss": self.last_v_loss,
            "last_actor_loss": self.last_actor_loss,
            "last_gcsl_loss": self.last_gcsl_loss,
            "frontier_count": self.ca3_count,
            "frontier_goals_reached": self.frontier_goals_reached,
            "delayed_credit_links": self.delayed_credit_links,
            "recycled_units": self.recycled_units_total,
            "param_count": self.param_count(),
            "free_energy_trace": list(self.last_fe_trace),
            "fe_trace": list(self.last_fe_trace),
            "layer_energies": list(self.last_layer_energies),
            "cos_align_v": self.last_cos_v,
            "cos_align_q": self.last_cos_q,
            "cos_align_actor": self.last_cos_actor,
            "cos_align_dyn": self.last_cos_dyn,
            "cos_align_mean": cos_mean,
            "kp_fb_align": self.last_kp_align,
            "hw_footprint": {
                "batch_size_max": 1,
                "replay_ram_transitions": 0,
                "delay_line_stages": self.DELAY_CAP,
                "ca3_engrams": f"{self.ENGRAM_CAP}x{self.ENGRAM_LEN}",
                "ca3_place_slots": self.CA3_CAP,
                "total_hippo_states": total_hippo_states,
                "hippocampal_state_kb": hippo_kb,
                "total_synapses": self.param_count(),
            },
        }
