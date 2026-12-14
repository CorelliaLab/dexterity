"""Optional Continually Plastic Cortico-Hippocampal World Model & Continuous Planner (Block 6).

Implements `INV-06` (Optional Removable Cortex) via a direct corticospinal continuous
proprioceptive setpoint projection (`B6 -> B1_ACT W_mot`) atop the `Blocks 0-5`
autopoietic survival, calibration, homeostatic, and sleep chassis:

- INV-01 Zero-Oracle Boundary: receives ONLY anonymous sensor vectors (`s_fast`,
  `s_mem_med`, `s_mem_slow`, `s_delta_mem`), proprioception, internal metabolic energy
  reserves (`e_fast`, `e_slow`, `h_star`), physical pain, and verified `absorbed_energy`.
- INV-02 Embodiment Agnosticism: parameterizes dynamically from arbitrary `(K, P)`.
- INV-03 Latent Setpoints Over Raw Commands: outputs continuous target proprioceptive
  setpoints `g_ctx in [-0.92, 0.92]^P`; `B1_ACT` (`W_mot` RLS) translates setpoints into
  actuators at `60 Hz`, and `B2` `CBF` emergency recoil always overrides on pain.
- INV-05 Ground Verification: extrinsic value learns strictly from physical caloric
  absorption (`absorbed_energy`) modulated by `B0A` homeostatic alliesthesia.
- INV-07 Lifelong Plasticity Renewal: `B0B_SLEEP` NREM runs consolidated replay, `SHY`
  weight shrinkage, and Dohare-Sutton dormant-neuron recycling across all `Block 6` MLPs.

Core algorithms (Design Note 03, Path 1 — lightweight NumPy prototype):
1. Decoupled Linear-Skip State Critic `V(x) = w_lin . s_fast + MLP(x)` trained via
   fresh vectorized `H = 8`-step unbiased `TD(lambda)` (`lambda = 0.85, gamma = 0.95`),
   paired with exact `1`-step Twin Critics `Q_1, Q_2(x, a) -> r + gamma * V_tgt(x')`
   (zero entropy pedestal, zero `n`-step action blur) and a reparameterized
   squashed-Gaussian continuous actor `pi(a | x)`.
2. 2-Member Ensemble Predictive Dynamics & Reward Model (`f_1, f_2(x, a) -> [8*ds, dp, r_hat]`)
   powering both `TD-MPC2` `H = 2` imagined value lookahead (`r_1 + gamma*r_2 + gamma^2*V(x_2)`)
   AND homeostatically gated `Plan2Explore` epistemic curiosity.
3. Temporally Correlated Ornstein-Uhlenbeck (`OU`) continuous exploration arcs so
   trajectories glide smoothly instead of vibrating in place under i.i.d. white noise.
4. Goal-Conditioned Supervised Hindsight Learning (`GCSL / HER`) paired with a `64`-slot
   anonymous Frontier Goal Archive (`Go-Explore`-lite) as a planner candidate and strict
   static-deadlock escape.
5. Multi-Minute Salient Macro-Event Log (`512` state-swap release events spanning up to
   `600 s` = `4.0` sim days) linking verified above-baseline (`> 1.50x`) caloric windfalls
   back to prior release actions performed in matching background contexts.
"""

from __future__ import annotations

import base64
import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np


def _pack_arr(arr: np.ndarray, precision: str = "f64") -> Dict[str, Any]:
    """Serialize an ndarray into a compact little-endian base64 payload."""
    if arr.dtype == np.bool_:
        raw = np.ascontiguousarray(arr, dtype=np.uint8).tobytes()
        dt = "u8"
    elif precision == "f32":
        raw = np.ascontiguousarray(arr, dtype="<f4").tobytes()
        dt = "f32"
    else:
        raw = np.ascontiguousarray(arr, dtype="<f8").tobytes()
        dt = "f64"
    return {
        "dt": dt,
        "sh": [int(d) for d in arr.shape],
        "b64": base64.b64encode(raw).decode("ascii"),
    }


def _unpack_arr(payload: Dict[str, Any], as_bool: bool = False) -> np.ndarray:
    """Deserialize a base64 payload back into a Float64 (or bool) ndarray."""
    raw = base64.b64decode(payload["b64"])
    dt = payload["dt"]
    sh = tuple(int(d) for d in payload["sh"])
    if as_bool or dt == "u8":
        return np.frombuffer(raw, dtype=np.uint8).reshape(sh).astype(np.bool_, copy=True)
    if dt == "f32":
        return np.frombuffer(raw, dtype="<f4").reshape(sh).astype(np.float64, copy=True)
    return np.frombuffer(raw, dtype="<f8").reshape(sh).copy()


class Block6RNG:
    """Bit-exact vectorized Mulberry32 PRNG stream matching organism/js/prng.js bit-for-bit."""

    def __init__(self, seed: int) -> None:
        self._state: int = seed & 0xFFFFFFFF

    def random(self) -> float:
        self._state = (self._state + 0x6D2B79F5) & 0xFFFFFFFF
        t = self._state
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t = (t ^ (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF))) & 0xFFFFFFFF
        return float((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

    def next_floats(self, n: int) -> np.ndarray:
        if n <= 0:
            return np.empty((0,), dtype=np.float64)
        with np.errstate(over="ignore"):
            steps = np.arange(1, n + 1, dtype=np.uint32)
            t = np.uint32(self._state) + steps * np.uint32(0x6D2B79F5)
            self._state = int(t[-1])
            t = (t ^ (t >> np.uint32(15))) * (t | np.uint32(1))
            t = t ^ (t + ((t ^ (t >> np.uint32(7))) * (t | np.uint32(61))))
            out = (t ^ (t >> np.uint32(14))).astype(np.float64) / 4294967296.0
        return out

    def standard_normal(self, shape: Tuple[int, ...]) -> np.ndarray:
        n = 1
        for d in shape:
            n *= int(d)
        raw = self.next_floats(2 * n)
        u1 = np.maximum(1e-12, raw[0::2])
        u2 = raw[1::2]
        vals = np.sqrt(-2.0 * np.log(u1)) * np.cos((2.0 * math.pi) * u2)
        return vals.reshape(shape)

    def uniform(
        self, low: float = 0.0, high: float = 1.0, size: Optional[Tuple[int, ...]] = None
    ) -> Any:
        if size is None:
            return low + (high - low) * self.random()
        n = 1
        for d in size:
            n *= int(d)
        vals = low + (high - low) * self.next_floats(n)
        return vals.reshape(size)

    def integers(
        self,
        low: int,
        high: int,
        size: Optional[Tuple[int, ...]] = None,
        dtype: Any = np.int32,
    ) -> Any:
        span = int(high - low)
        if size is None:
            r = int(math.floor(self.random() * span))
            if r >= span:
                r = span - 1
            return low + r
        n = 1
        for d in size:
            n *= int(d)
        r = np.floor(self.next_floats(n) * float(span)).astype(dtype)
        r = np.minimum(r, span - 1)
        return (low + r).reshape(size)


def _tanh_grad(y: np.ndarray) -> np.ndarray:
    return 1.0 - y * y


def _huber_grad(pred: np.ndarray, target: np.ndarray, delta: float = 1.0) -> Tuple[float, np.ndarray]:
    err = pred - target
    abs_e = np.abs(err)
    quad = np.minimum(abs_e, delta)
    loss = float(np.mean(0.5 * quad * quad + delta * (abs_e - quad)))
    grad = np.clip(err, -delta, delta) / float(pred.size)
    return loss, grad


class _AdamLinear:
    """Compact dense layer with AdamW, gradient clipping, and continual-plasticity shrinkage."""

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
        self.mw = np.zeros_like(self.w)
        self.vw = np.zeros_like(self.w)
        self.mb = np.zeros_like(self.b)
        self.vb = np.zeros_like(self.b)
        self.step_count = 0
        self._last_x: Optional[np.ndarray] = None

    def forward(self, x: np.ndarray, cache: bool = False) -> np.ndarray:
        if cache:
            self._last_x = x
        return x @ self.w + self.b

    def backward(self, grad_out: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        assert self._last_x is not None
        gw = self._last_x.T @ grad_out
        gb = np.sum(grad_out, axis=0)
        gx = grad_out @ self.w.T
        return gx, gw, gb

    def apply_adam(
        self,
        gw: np.ndarray,
        gb: np.ndarray,
        lr: float,
        clip_norm: float = 3.0,
    ) -> None:
        self.step_count += 1
        gnorm = float(np.sqrt(np.sum(gw * gw) + np.sum(gb * gb) + 1e-12))
        if gnorm > clip_norm:
            sc = np.float64(clip_norm / gnorm)
            gw = gw * sc
            gb = gb * sc

        b1 = np.float64(0.9)
        b2 = np.float64(0.999)
        eps = np.float64(1e-7)
        self.mw = b1 * self.mw + (1.0 - b1) * gw
        self.vw = b2 * self.vw + (1.0 - b2) * (gw * gw)
        self.mb = b1 * self.mb + (1.0 - b1) * gb
        self.vb = b2 * self.vb + (1.0 - b2) * (gb * gb)

        bc1 = np.float64(1.0 - 0.9 ** self.step_count)
        bc2 = np.float64(1.0 - 0.999 ** self.step_count)
        lr_eff = np.float64(lr)
        if self.wd > 0.0:
            self.w *= np.float64(1.0 - lr * self.wd)
        self.w -= lr_eff * (self.mw / bc1) / (np.sqrt(self.vw / bc2) + eps)
        self.b -= lr_eff * (self.mb / bc1) / (np.sqrt(self.vb / bc2) + eps)

    def copy_from(self, other: "_AdamLinear", tau: float = 1.0) -> None:
        if tau >= 1.0:
            self.w[:] = other.w
            self.b[:] = other.b
        else:
            t = np.float64(tau)
            omt = np.float64(1.0 - tau)
            self.w = omt * self.w + t * other.w
            self.b = omt * self.b + t * other.b

    def shrink(self, factor: float) -> None:
        self.w *= np.float64(factor)

    def export_state(self, precision: str = "f64", include_opt: bool = True) -> Dict[str, Any]:
        out: Dict[str, Any] = {
            "w": _pack_arr(self.w, precision),
            "b": _pack_arr(self.b, precision),
            "step_count": int(self.step_count),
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
        self.step_count = int(st.get("step_count", 0))
        if "mw" in st:
            self.mw = _unpack_arr(st["mw"])
            self.vw = _unpack_arr(st["vw"])
            self.mb = _unpack_arr(st["mb"])
            self.vb = _unpack_arr(st["vb"])
        else:
            self.mw = np.zeros_like(self.w)
            self.vw = np.zeros_like(self.w)
            self.mb = np.zeros_like(self.b)
            self.vb = np.zeros_like(self.b)
            self.step_count = 0


class _MLP:
    """Compact 2-hidden-layer tanh MLP with Dohare-Sutton dormant-neuron recycling."""

    def __init__(
        self,
        in_dim: int,
        h1_dim: int,
        h2_dim: int,
        out_dim: int,
        rng: np.random.Generator,
        out_scale: Optional[float] = None,
        wd: float = 1e-4,
    ) -> None:
        self.l1 = _AdamLinear(in_dim, h1_dim, rng, wd=wd)
        self.l2 = _AdamLinear(h1_dim, h2_dim, rng, wd=wd)
        self.l3 = _AdamLinear(
            h2_dim,
            out_dim,
            rng,
            scale=out_scale if out_scale is not None else (0.35 / math.sqrt(float(max(1, h2_dim)))),
            wd=wd,
        )
        self.h1_ema = np.full((h1_dim,), 0.25, dtype=np.float64)
        self.h2_ema = np.full((h2_dim,), 0.25, dtype=np.float64)
        self._last_h1: Optional[np.ndarray] = None
        self._last_h2: Optional[np.ndarray] = None

    def forward(self, x: np.ndarray, cache: bool = False) -> np.ndarray:
        h1 = np.tanh(self.l1.forward(x, cache=cache))
        h2 = np.tanh(self.l2.forward(h1, cache=cache))
        if cache:
            self._last_h1 = h1
            self._last_h2 = h2
            self.h1_ema = np.float64(0.985) * self.h1_ema + np.float64(0.015) * np.mean(np.abs(h1), axis=0).astype(np.float64)
            self.h2_ema = np.float64(0.985) * self.h2_ema + np.float64(0.015) * np.mean(np.abs(h2), axis=0).astype(np.float64)
        return self.l3.forward(h2, cache=cache)

    def backward(self, grad_out: np.ndarray) -> Tuple[np.ndarray, Tuple[Any, ...]]:
        assert self._last_h1 is not None and self._last_h2 is not None
        gh2, gw3, gb3 = self.l3.backward(grad_out)
        gz2 = gh2 * _tanh_grad(self._last_h2)
        gh1, gw2, gb2 = self.l2.backward(gz2)
        gz1 = gh1 * _tanh_grad(self._last_h1)
        gx, gw1, gb1 = self.l1.backward(gz1)
        return gx, (gw1, gb1, gw2, gb2, gw3, gb3)

    def step_grads(self, grads: Tuple[Any, ...], lr: float) -> None:
        gw1, gb1, gw2, gb2, gw3, gb3 = grads
        self.l3.apply_adam(gw3, gb3, lr)
        self.l2.apply_adam(gw2, gb2, lr)
        self.l1.apply_adam(gw1, gb1, lr)

    def backward_and_step(self, grad_out: np.ndarray, lr: float) -> np.ndarray:
        gx, grads = self.backward(grad_out)
        self.step_grads(grads, lr)
        return gx

    def copy_from(self, other: "_MLP", tau: float = 1.0) -> None:
        self.l1.copy_from(other.l1, tau)
        self.l2.copy_from(other.l2, tau)
        self.l3.copy_from(other.l3, tau)

    def sleep_hygiene(self, rng: np.random.Generator, shrink_factor: float = 0.9985) -> int:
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
                    prev_l.mw[:, idx] = 0.0
                    prev_l.vw[:, idx] = 0.0
                    prev_l.mb[idx] = 0.0
                    prev_l.vb[idx] = 0.0
                    next_l.w[idx, :] = 0.0
                    next_l.mw[idx, :] = 0.0
                    next_l.vw[idx, :] = 0.0
                    ema[idx] = 0.25
                    recycled += 1
        return recycled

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


class _ResidualValueNet:
    """Fast linear-skip sensory critic + nonlinear contextual MLP: V(x) = w_lin . s_fast + MLP(x)."""

    def __init__(self, d_x: int, k_sensors: int, h_dim: int, rng: np.random.Generator) -> None:
        self.k = k_sensors
        self.lin = _AdamLinear(k_sensors, 1, rng, scale=0.05, wd=2e-4)
        self.mlp = _MLP(d_x, h_dim, h_dim, 1, rng, out_scale=0.08, wd=2e-4)

    def forward(self, x: np.ndarray, cache: bool = False) -> np.ndarray:
        return self.lin.forward(x[:, : self.k], cache=cache) + self.mlp.forward(x, cache=cache)

    def backward_and_step(self, grad_out: np.ndarray, lr_lin: float, lr_mlp: float) -> None:
        _, gw_l, gb_l = self.lin.backward(grad_out)
        self.lin.apply_adam(gw_l, gb_l, lr_lin)
        self.mlp.backward_and_step(grad_out, lr_mlp)

    def copy_from(self, other: "_ResidualValueNet", tau: float = 1.0) -> None:
        self.lin.copy_from(other.lin, tau)
        self.mlp.copy_from(other.mlp, tau)

    def sleep_hygiene(self, rng: np.random.Generator, shrink_factor: float = 0.9985) -> int:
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


class Block6Cortex:
    """Continual Linear-Skip TD(lambda) V(x) + 1-Step SAC Q(x,a) + TD-MPC2 + GCSL/HER Cortex."""

    ACT_SCALE = np.float64(0.92)
    LOG_STD_MIN = np.float64(-2.6)
    LOG_STD_MAX = np.float64(0.0)
    DS_SCALE = np.float64(8.0)
    GAMMA = np.float64(0.95)
    GAMMA_SLOW = np.float64(0.994)
    TD_LAMBDA = np.float64(0.85)
    DWELL_TAUS = (1.5, 5.0, 16.0)

    def __init__(
        self,
        num_sensors: int,
        num_proprio: int,
        n_modes: int = 24,
        pairs: Optional[List[Tuple[int, int]]] = None,
        seed: int = 101,
        hidden_dim: int = 64,
        replay_capacity: int = 24000,
        smooth_alliesthesia: bool = True,
        anticipation_v32: bool = False,
    ) -> None:
        self.k = num_sensors
        self.p = num_proprio
        self.n_modes = n_modes
        self.smooth_alliesthesia = smooth_alliesthesia
        self.anticipation_v32 = anticipation_v32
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

        # Compact Thalamic-grounded state:
        # v3.0/v3.1: [s_fast(K), s_delta_mem(K), s_dot(K), thal_contrast(n_pairs), proprio(P), h*-Ef, h*-Es]
        # v3.2 (+4): [..., tau_dwell_1.5s, tau_dwell_5s, tau_dwell_16s, p_5ht]
        self.d_x = 3 * num_sensors + self.n_pairs + num_proprio + 2 + (4 if anticipation_v32 else 0)
        self.h_dim = hidden_dim
        self.rng = Block6RNG(seed + 6001)

        # 1. Stochastic Squashed-Gaussian Continuous Actor pi(a | x) -> [-0.92, 0.92]^P
        self.actor = _MLP(self.d_x, hidden_dim, hidden_dim, 2 * self.p, self.rng, out_scale=0.10)
        self.log_alpha = float(math.log(0.025))
        self.m_alpha = 0.0
        self.v_alpha = 0.0
        self.alpha_step = 0
        self.base_target_entropy = -0.55 * float(self.p)

        # 2. Dedicated Linear-Skip State Value V(x) + Polyak Target (converges in ~3-5 captures!)
        self.v_net = _ResidualValueNet(self.d_x, self.k, hidden_dim, self.rng)
        self.v_tgt = _ResidualValueNet(self.d_x, self.k, hidden_dim, self.rng)
        self.v_tgt.copy_from(self.v_net, 1.0)

        # 3. Twin Exact 1-Step Continuous Critics Q_1(x, a), Q_2(x, a) bootstrapping from V_tgt(x')
        q_in = self.d_x + self.p
        self.q1 = _MLP(q_in, hidden_dim, hidden_dim, 1, self.rng, out_scale=0.12)
        self.q2 = _MLP(q_in, hidden_dim, hidden_dim, 1, self.rng, out_scale=0.12)

        # 4. 2-Member Ensemble Predictive Dynamics + Reward World Model:
        #    f_1, f_2(x, a) -> [DS_SCALE * ds (K), dp (P), r_hat (1)] (TD-MPC2 + Plan2Explore)
        dyn_out = self.k + self.p + 1
        self.dyn_1 = _MLP(q_in, 56, 56, dyn_out, self.rng, out_scale=0.18)
        self.dyn_2 = _MLP(q_in, 56, 56, dyn_out, self.rng, out_scale=0.18)

        # 5. Goal-Conditioned Supervised Hindsight Policy (GCSL / HER): [s, p, g, g - s] -> a
        gcsl_in = 3 * self.k + self.p
        self.gcsl = _MLP(gcsl_in, 48, 48, self.p, self.rng, out_scale=0.15)

        # 5b. v3.2 5-HT Serotonin-Modulated Differential Anticipatory Critic (H_slow + Q_slow, r - r_bar)
        # Subtracts running tonic reward rate r_bar (Niv-Daw opportunity cost / Sutton-Barto §10.3) so
        # impulsive low-yield traps + empty ITIs become strictly negative while waiting for unseen windfalls rises positive!
        self.v_slow: Optional[_ResidualValueNet] = None
        self.v_slow_tgt: Optional[_ResidualValueNet] = None
        self.q_slow: Optional[_MLP] = None
        self.r_bar: float = 0.0
        if anticipation_v32:
            self.v_slow = _ResidualValueNet(self.d_x, self.k, hidden_dim, self.rng)
            self.v_slow.mlp.l1.w[-4:, :] *= np.float64(0.05)
            self.v_slow_tgt = _ResidualValueNet(self.d_x, self.k, hidden_dim, self.rng)
            self.v_slow_tgt.copy_from(self.v_slow, 1.0)
            self.q_slow = _MLP(q_in, hidden_dim, hidden_dim, 1, self.rng, out_scale=0.12)

        # 6. Preallocated Continuous Episodic Ring Replay Buffer (~24k steps at 5.5 Hz ~= 29 sim days)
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
        self.buf_credit = np.zeros((self.cap,), dtype=np.float64)
        self.buf_eff = np.zeros((self.cap,), dtype=np.float64)
        self.buf_done = np.zeros((self.cap,), dtype=np.bool_)
        self.buf_time = np.zeros((self.cap,), dtype=np.float64)
        self.buf_ptr = 0
        self.buf_size = 0
        self.total_macro_steps = 0
        self.pos_indices: List[int] = []

        # 7. Embodied Frontier Goal Archive (64 distinct anonymous sensory signatures)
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

        # 8. Multi-Minute Salient Macro-Event Log (512 state-flip events spanning up to 600 s = 4 sim days)
        self.event_log: List[Dict[str, Any]] = []
        self.event_log_cap = 512
        self.mean_meal_credit: float = 0.0
        self.meal_count: int = 0
        self.last_meal_time: float = -999.0
        self.delayed_credit_links: int = 0

        # 9. Correlated OU Exploration Processes (smooth arcs, zero Brownian tremor)
        self._ou_noise = np.zeros((self.p,), dtype=np.float64)
        self._ou_sweep = np.zeros((self.p,), dtype=np.float64)
        self._sweep_timer: float = 0.0

        # Step tracking & sensory stasis detector
        self._has_prev = False
        self._prev_x: Optional[np.ndarray] = None
        self._prev_s: Optional[np.ndarray] = None
        self._prev_p: Optional[np.ndarray] = None
        self._prev_a: Optional[np.ndarray] = None
        self._dwell_anchor_s: Optional[np.ndarray] = None
        self._dwell_time: float = 0.0
        # v3.2 anonymous striatal state-dwell tracker (L_inf <= 0.18 allows micro-motion inside context)
        self._state_anchor_s: Optional[np.ndarray] = None
        self._state_dwell_sec: float = 0.0
        self._no_credit_time: float = 0.0
        self._macro_elapsed: float = 0.0
        self._macro_credit_acc: float = 0.0
        self._macro_stored_acc: float = 0.0
        self._macro_drive_drop_acc: float = 0.0
        self._macro_pain_acc: float = 0.0

        # Diagnostics
        self.last_action = np.zeros((self.p,), dtype=np.float64)
        self.last_v_est: float = 0.0
        self.last_v_slow_est: float = 0.0
        self.last_p_5ht: float = 0.0
        self.last_anticipating: bool = False
        self.last_td_error: float = 0.0
        self.last_td_slow: float = 0.0
        self.last_epistemic: float = 0.0
        self.last_wm_loss: float = 0.5
        self.last_q_loss: float = 0.0
        self.last_v_loss: float = 0.0
        self.last_actor_loss: float = 0.0
        self.last_gcsl_loss: float = 0.0
        self.total_updates: int = 0
        self.recycled_units_total: int = 0
        self.plasticity_frozen: bool = False

    @property
    def alpha(self) -> float:
        return float(math.exp(self.log_alpha))

    def is_ready(self) -> bool:
        # Let B0-B5 subcortical brainstem warm-start W_mot & collect ~5 initial grounded wins (~45-80 s)
        return (
            self.total_updates >= 40
            and (
                (self.buf_size >= 220 and len(self.pos_indices) >= 5)
                or self.buf_size >= 450
                or self.total_macro_steps >= 450
            )
        )

    def _compute_patience_gate(self, serotonin: float, e_fast: float, e_slow: float) -> float:
        """Endogenous 5-HT x metabolic-safety patience gate in [0, 1] (zero world semantics)."""
        safe_f = max(0.0, min(1.0, (e_fast - 0.25) / 0.30))
        safe_s = max(0.0, min(1.0, (e_slow - 0.18) / 0.28))
        return max(0.0, min(1.0, float(serotonin) * safe_f * safe_s))

    def _compute_contrast_batch(self, s: np.ndarray) -> np.ndarray:
        """Thalamic Weber-Fechner lateral contrast over arbitrary anonymous sensor pairs."""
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
        if self.anticipation_v32:
            dw = self._state_dwell_sec
            arr[off + p + 2] = 1.0 - math.exp(-dw / self.DWELL_TAUS[0])
            arr[off + p + 3] = 1.0 - math.exp(-dw / self.DWELL_TAUS[1])
            arr[off + p + 4] = 1.0 - math.exp(-dw / self.DWELL_TAUS[2])
            arr[off + p + 5] = p_5ht
        return arr

    def _actor_sample(
        self, x: np.ndarray, cache: bool = False, deterministic: bool = False
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Sample squashed Gaussian action a = 0.92 * tanh(mu + sigma * eps) with exact log_prob."""
        raw = self.actor.forward(x, cache=cache)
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
        raw = self.actor.forward(x, cache=False)
        return self.ACT_SCALE * np.tanh(raw[:, : self.p])

    def _imagine_step(
        self, x: np.ndarray, a: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Roll forward 1 imagined cortical step (~0.18 s) using the 2-member ensemble."""
        xa = np.concatenate([x, a], axis=-1)
        p1 = self.dyn_1.forward(xa, cache=False)
        p2 = self.dyn_2.forward(xa, cache=False)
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
        x_next[:, k : 2 * k] = np.tanh(
            np.float64(0.92) * x[:, k : 2 * k] + np.float64(3.6) * ds_hat
        )
        x_next[:, 2 * k : 3 * k] = np.tanh(np.float64(5.0) * ds_hat)
        if np_c > 0:
            x_next[:, 3 * k : 3 * k + np_c] = self._compute_contrast_batch(s_next)
        off = 3 * k + np_c
        x_next[:, off : off + p] = np.clip(
            x[:, off : off + p] + dp_hat, np.float64(-1.0), np.float64(1.0)
        )
        if self.anticipation_v32:
            max_ds = np.max(np.abs(ds_hat), axis=1)
            stay_frac = np.clip(np.float64(1.0) - max_ds / np.float64(0.14), np.float64(0.0), np.float64(1.0))
            for ti, tau in enumerate(self.DWELL_TAUS):
                col = off + p + 2 + ti
                dec = np.float64(math.exp(-0.18 / tau))
                adv = np.float64(1.0) - (np.float64(1.0) - x[:, col]) * dec
                x_next[:, col] = stay_frac * adv + (np.float64(1.0) - stay_frac) * (x[:, col] * np.float64(0.25))
        return x_next, r_hat, u_epi

    def _predict_epistemic(self, x: np.ndarray, a: np.ndarray) -> np.ndarray:
        xa = np.concatenate([x, a], axis=-1)
        p1 = self.dyn_1.forward(xa, cache=False)
        p2 = self.dyn_2.forward(xa, cache=False)
        kp = self.k + self.p
        dis = np.sqrt(np.mean((p1[:, :kp] - p2[:, :kp]) ** 2, axis=-1) + np.float64(1e-8))
        return np.minimum(np.float64(0.45), dis * np.float64(0.85))

    def accumulate_tick(
        self,
        dt: float,
        credit: float,
        stored_gain: float,
        drive_drop: float,
        pain: float,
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
        self._state_anchor_s = None
        self._state_dwell_sec = 0.0
        self._macro_elapsed = 0.0
        self._macro_credit_acc = 0.0
        self._macro_stored_acc = 0.0
        self._macro_drive_drop_acc = 0.0
        self._macro_pain_acc = 0.0
        self.active_goal_idx = -1
        self.active_goal_timer = 0.0
        self._ou_noise[:] = 0.0

    def _compute_fresh_td_lambda(
        self, indices: np.ndarray, horizon: int = 8
    ) -> np.ndarray:
        """Compute exact unbiased truncated TD(lambda) targets FRESH from ring buffer + v_tgt."""
        bs = int(indices.shape[0])
        # Collect forward trajectories up to `horizon` steps without crossing buf_ptr or done
        step_r = np.zeros((horizon, bs), dtype=np.float64)
        step_vnext = np.zeros((horizon, bs), dtype=np.float64)
        step_done = np.zeros((horizon, bs), dtype=np.bool_)
        step_valid = np.zeros((horizon, bs), dtype=np.bool_)

        alive = np.ones((bs,), dtype=np.bool_)
        write_head = self.buf_ptr % self.cap
        for h in range(horizon):
            cur = (indices + h) % self.cap
            if h > 0:
                alive &= cur != write_head
            if not np.any(alive):
                break
            step_valid[h] = alive
            step_r[h] = self.buf_r[cur] + self.buf_delayed[cur]
            step_done[h] = self.buf_done[cur]
            step_vnext[h] = self.v_tgt.forward(self.buf_xn[cur], cache=False)[:, 0]
            alive = alive & (~step_done[h])

        gam = self.GAMMA
        lam = self.TD_LAMBDA
        one_m_lam = np.float64(1.0) - lam

        # Backward recursion from h = horizon-1 down to 0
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

    def _compute_slow_td_target(self, indices: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Exact differential multi-horizon return mixture (r_cal - eff - r_bar, n in {4,16,40,72,108} = 0.72..19.4 s).

        Returns `(y_v_slow, y_q_slow)` where `y_q_slow` is the 4-step (0.72 s) differential return
        bootstrapping into `V_slow_tgt`, skipping past the 0.07 s sensory filter decay lag right after eating.
        """
        assert self.v_slow_tgt is not None
        bs = int(indices.shape[0])
        checkpoints = (4, 16, 40, 72, 108)
        weights = (0.08, 0.14, 0.22, 0.28, 0.28)
        gam = float(self.GAMMA_SLOW)
        r_bar = float(self.r_bar)
        write_head = self.buf_ptr % self.cap

        # Vectorized (108, bs) horizon index table — bit-identical to step-by-step accumulation
        hs = np.arange(108, dtype=np.int32)
        all_cur = (indices[None, :] + hs[:, None]) % self.cap
        hit_wh = all_cur == write_head
        hit_wh[0, :] = False
        done_mat = self.buf_done[all_cur]
        # Transition at step h is alive iff no prior step hit write_head or done
        dead_after = hit_wh.copy()
        dead_after[1:, :] |= done_mat[:-1, :]
        alive_mat = ~np.logical_or.accumulate(dead_after, axis=0)

        r_mat = np.float64(2.5) * self.buf_credit[all_cur] + self.buf_delayed[all_cur] - self.buf_eff[all_cur] - np.float64(r_bar)
        pow_g = np.power(np.float64(gam), hs.astype(np.float64))[:, None]
        disc_cum = np.cumsum(np.where(alive_mat, pow_g * r_mat, np.float64(0.0)), axis=0)

        g_mix = np.zeros((bs,), dtype=np.float64)
        g_q4 = np.zeros((bs,), dtype=np.float64)
        for cp_pos, cp in enumerate(checkpoints):
            # Last alive step index in [0 .. cp-1] for each sample
            alive_count = np.sum(alive_mat[:cp, :], axis=0)  # >= 1 since h=0 is always alive
            last_idx = np.maximum(0, alive_count - 1)
            cols = np.arange(bs, dtype=np.int32)
            l_cur = all_cur[last_idx, cols]
            l_done = done_mat[last_idx, cols]
            vn = self.v_slow_tgt.forward(self.buf_xn[l_cur], cache=False)[:, 0]
            gam_pow = np.power(np.float64(gam), alive_count.astype(np.float64))
            g_cp = disc_cum[cp - 1] + np.where(l_done, np.float64(0.0), gam_pow * vn)
            if cp_pos == 0:
                g_q4 = g_cp
            g_mix += np.float64(weights[cp_pos]) * g_cp

        return (
            np.clip(g_mix, np.float64(-6.0), np.float64(14.0)),
            np.clip(g_q4, np.float64(-6.0), np.float64(14.0)),
        )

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
                evict_score = (
                    self.frontier_visits
                    - 8.0 * self.frontier_yield
                    - 4.0 * self.frontier_rare
                )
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
        """Track discrete state flips; return linked replay_idx if a 2x windfall links."""
        ds = s_now - s_prev
        max_abs = float(np.max(np.abs(ds)))
        min_ds = float(np.min(ds))
        linked_idx: Optional[int] = None

        max_ds = float(np.max(ds))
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
            if self.anticipation_v32:
                half_p = n_pos // 2
                back = np.concatenate(
                    [
                        self.rng.integers(0, 24, size=(half_p,)),
                        self.rng.integers(0, 108, size=(n_pos - half_p,)),
                    ]
                )
            else:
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
        update_slow: bool = True,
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

        # 1. Fresh, strictly UNBIASED H=8 TD(lambda) target for V_fast(x)
        y_v = self._compute_fresh_td_lambda(q_idx, horizon=8)
        v_pred = self.v_net.forward(x_b, cache=True)[:, 0]
        lv, gv = _huber_grad(v_pred, y_v, delta=1.5)
        self.v_net.backward_and_step(gv[:, None], lr_lin=4.5e-3, lr_mlp=2.6e-3)
        self.last_v_loss = lv

        # 2. Exact 1-step Bellman target for Twin Fast Critics Q_1(x, a), Q_2(x, a)
        v_next = self.v_tgt.forward(xn_b, cache=False)[:, 0]
        y_1 = np.clip(
            r_1 + np.where(done_b, np.float64(0.0), self.GAMMA * v_next),
            np.float64(-0.2),
            np.float64(12.0),
        )
        xa_b = np.concatenate([x_b, a_b], axis=-1)
        q1_pred = self.q1.forward(xa_b, cache=True)[:, 0]
        q2_pred = self.q2.forward(xa_b, cache=True)[:, 0]
        lq1, gq1 = _huber_grad(q1_pred, y_1, delta=1.5)
        lq2, gq2 = _huber_grad(q2_pred, y_1, delta=1.5)
        self.q1.backward_and_step(gq1[:, None], lr=2.6e-3)
        self.q2.backward_and_step(gq2[:, None], lr=2.6e-3)
        self.last_q_loss = 0.5 * (lq1 + lq2)

        # 2b. v3.2 Matured Differential Long-Horizon Anticipatory Critic H_slow(x) & 4-Step Q_slow(x, a)
        # Strictly trained on matured transitions (age >= 108 steps = 19.4 s) so full post-meal aftermath
        # (empty ITI after impulsive snacks OR full multi-bite feast after waiting) is present in replay!
        if (
            update_slow
            and self.anticipation_v32
            and self.v_slow is not None
            and self.v_slow_tgt is not None
            and self.q_slow is not None
            and self.buf_size >= 140
        ):
            ages = (self.buf_ptr - 1 - q_idx) % self.cap
            mat_mask = ages >= 108
            if int(np.sum(mat_mask)) >= 8:
                s_idx = q_idx[mat_mask]
                xs_b = self.buf_x[s_idx]
                xas_b = np.concatenate([xs_b, self.buf_a[s_idx]], axis=-1)
                y_vs, y_qs = self._compute_slow_td_target(s_idx)
                vs_pred = self.v_slow.forward(xs_b, cache=True)[:, 0]
                _, gvs = _huber_grad(vs_pred, y_vs, delta=1.5)
                self.v_slow.backward_and_step(gvs[:, None], lr_lin=2.0e-3, lr_mlp=3.2e-3)

                qs_pred = self.q_slow.forward(xas_b, cache=True)[:, 0]
                _, gqs = _huber_grad(qs_pred, y_qs, delta=1.5)
                self.q_slow.backward_and_step(gqs[:, None], lr=2.8e-3)

        # 3. Reparameterized SAC Continuous Actor maximizing Q_eff - alpha * log_prob
        if update_actor:
            act_pi, logp_pi, mu, std, eps, th, t_ls = self._actor_sample(x_b, cache=True, deterministic=False)
            xapi = np.concatenate([x_b, act_pi], axis=-1)
            q1_pi = self.q1.forward(xapi, cache=True)[:, 0]
            q2_pi = self.q2.forward(xapi, cache=True)[:, 0]
            use_q1 = q1_pi <= q2_pi
            q_min = np.where(use_q1, q1_pi, q2_pi)

            inv_bs = np.float64(1.0 / float(bs))
            alpha_f = np.float64(self.alpha)

            if self.anticipation_v32 and self.q_slow is not None:
                qs_pi = self.q_slow.forward(xapi, cache=True)[:, 0]
                mat_s = np.float64(min(1.0, float(self.total_updates) / 250.0))
                beta_s = mat_s * np.clip(np.float64(3.00) * x_b[:, -1], np.float64(0.0), np.float64(2.40))
                q_eff = q_min + beta_s * qs_pi
                self.last_actor_loss = float(np.mean(alpha_f * logp_pi - q_eff))

                g_q1_out = np.where(use_q1, -inv_bs, np.float64(0.0))[:, None]
                g_q2_out = np.where(~use_q1, -inv_bs, np.float64(0.0))[:, None]
                g_qs_out = (-inv_bs * beta_s)[:, None]
                gxa1, _ = self.q1.backward(g_q1_out)
                gxa2, _ = self.q2.backward(g_q2_out)
                gxas, _ = self.q_slow.backward(g_qs_out)
                g_act = gxa1[:, self.d_x :] + gxa2[:, self.d_x :] + gxas[:, self.d_x :]
            else:
                self.last_actor_loss = float(np.mean(alpha_f * logp_pi - q_min))
                g_q1_out = np.where(use_q1, -inv_bs, np.float64(0.0))[:, None]
                g_q2_out = np.where(~use_q1, -inv_bs, np.float64(0.0))[:, None]
                gxa1, _ = self.q1.backward(g_q1_out)
                gxa2, _ = self.q2.backward(g_q2_out)
                g_act = gxa1[:, self.d_x :] + gxa2[:, self.d_x :]

            sech2 = np.float64(1.0) - th * th
            d_squash_du = (np.float64(2.0) * th * sech2) / (sech2 + np.float64(1e-6))
            g_u_from_q = g_act * self.ACT_SCALE * sech2
            g_mu = g_u_from_q + (alpha_f * inv_bs) * d_squash_du
            g_log_std = g_u_from_q * (std * eps) + (alpha_f * inv_bs) * (-np.float64(1.0) + d_squash_du * (std * eps))

            half_span = np.float64(0.5) * (self.LOG_STD_MAX - self.LOG_STD_MIN)
            g_log_std_raw = g_log_std * half_span * (np.float64(1.0) - t_ls * t_ls)
            g_actor_raw = np.concatenate([g_mu, g_log_std_raw], axis=-1)
            self.actor.backward_and_step(g_actor_raw, lr=2.0e-3)

            h_tgt = target_entropy_override if target_entropy_override is not None else self.base_target_entropy
            g_alpha = float(np.mean(-(logp_pi + np.float64(h_tgt))))
            self.alpha_step += 1
            self.m_alpha = 0.9 * self.m_alpha + 0.1 * g_alpha
            self.v_alpha = 0.999 * self.v_alpha + 0.001 * (g_alpha * g_alpha)
            m_hat = self.m_alpha / (1.0 - 0.9 ** self.alpha_step)
            v_hat = self.v_alpha / (1.0 - 0.999 ** self.alpha_step)
            self.log_alpha = float(
                max(math.log(0.004), min(math.log(0.045), self.log_alpha - 5.0e-4 * m_hat / (math.sqrt(v_hat) + 1e-7)))
            )

        self.v_tgt.copy_from(self.v_net, tau_v)
        if update_slow and self.anticipation_v32 and self.v_slow is not None and self.v_slow_tgt is not None:
            self.v_slow_tgt.copy_from(self.v_slow, min(0.08, tau_v * 1.4))

    def _on_caloric_swr(self, end_idx: int, curiosity_scale: float = 0.01) -> None:
        """Immediate fast-horizon SWR burst on caloric win (leaves v3.2 slow critic untouched until outcome matures)."""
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
        # In v3.2, once mature (>250 updates), immediate SWR trains fast critics only; matured SWR handles slow + actor!
        allow_actor = (not self.anticipation_v32) or (self.total_updates < 250)
        for k_pass in range(3):
            anchors = self.rng.integers(0, self.buf_size, size=(24,), dtype=np.int32)
            q_idx = np.concatenate([seq_arr, anchors])
            self.total_updates += 1
            self._train_v_q_actor_on_indices(
                q_idx,
                curiosity_scale=curiosity_scale,
                update_actor=(k_pass == 2 and allow_actor),
                tau_v=0.06,
                update_slow=False,
            )

    def _on_matured_slow_swr(self, matured_idx: int, curiosity_scale: float = 0.01) -> None:
        """v3.2 Post-Outcome Matured SWR: fires 108 steps (19.4 s) after caloric absorption once full aftermath is known."""
        if not self.anticipation_v32 or self.buf_size < 140:
            return
        avail_back = self.buf_size - 110
        if avail_back < 12:
            return
        max_near = min(24, avail_back)
        seq = []
        hit_done = False
        for b in range(max_near):
            c = (matured_idx - b) % self.cap
            if b > 0 and self.buf_done[c]:
                hit_done = True
                break
            seq.append(c)
        if not hit_done:
            max_long = min(96, avail_back)
            for b in range(28, max_long, 4):
                c = (matured_idx - b) % self.cap
                if self.buf_done[c]:
                    break
                seq.append(c)
        if not seq:
            return
        seq_arr = np.asarray(seq, dtype=np.int32)
        for k_pass in range(2):
            offs = self.rng.integers(109, self.buf_size + 1, size=(24,), dtype=np.int32)
            anchors = (self.buf_ptr - offs) % self.cap
            q_idx = np.concatenate([seq_arr, anchors])
            self.total_updates += 1
            self._train_v_q_actor_on_indices(
                q_idx,
                curiosity_scale=curiosity_scale,
                update_actor=(k_pass == 1),
                tau_v=0.045,
                update_slow=True,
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

        # Auxiliary Predictive Dynamics + Reward Ensemble & GCSL/HER Policy
        if train_aux:
            if self.anticipation_v32:
                n_rec_w = int(batch_size * 0.70)
                rec_w = min(self.buf_size, 1500)
                wm_rec = (self.buf_ptr - self.rng.integers(1, rec_w + 1, size=(n_rec_w,))) % self.cap
                wm_uni = self.rng.integers(0, self.buf_size, size=(batch_size - n_rec_w,))
                wm_idx = np.concatenate([wm_rec, wm_uni])
            else:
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
                p1 = self.dyn_1.forward(xaw, cache=True)
                p2 = self.dyn_2.forward(xaw, cache=True)
                l1, gd1 = _huber_grad(p1, y_dyn, delta=0.5)
                l2, gd2 = _huber_grad(p2, y_dyn, delta=0.5)
                self.dyn_1.backward_and_step(gd1, lr=3.2e-3)
                self.dyn_2.backward_and_step(gd2, lr=3.2e-3)
                self.last_wm_loss = 0.5 * (l1 + l2)

            # GCSL / Hindsight Experience Replay supervised goal-reaching policy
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
            raw_g = self.gcsl.forward(g_in, cache=True)
            th_g = np.tanh(raw_g)
            a_g_pred = self.ACT_SCALE * th_g
            l_gcsl, g_ag = _huber_grad(a_g_pred, a_h, delta=0.5)
            self.gcsl.backward_and_step(g_ag * self.ACT_SCALE * _tanh_grad(th_g), lr=2.5e-3)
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
        """Step Block 6 at ~5.5 Hz (0.18 s): record transition, learn online, plan via TD-MPC2 + V(x)."""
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

        # Track genuine sensory stasis (strict radius 0.07) to detect post-drop linger cleanly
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

        # v3.2 anonymous striatal state-dwell tracker (L_inf <= 0.18) & 5-HT patience gate
        p_5ht = 0.0
        if self.anticipation_v32:
            if credit > 0.02:
                self._state_anchor_s = s_now.copy()
                self._state_dwell_sec = 0.0
            elif self._state_anchor_s is None or float(np.max(np.abs(s_now - self._state_anchor_s))) > 0.18:
                self._state_anchor_s = s_now.copy()
                self._state_dwell_sec = 0.0
            else:
                self._state_dwell_sec += elapsed
            p_5ht = self._compute_patience_gate(serotonin, e_fast, e_slow)
            self.last_p_5ht = p_5ht

        x_now = self.build_input(
            s_fast, s_mem_med, s_mem_slow, s_delta_mem, proprio, e_fast, e_slow, h_star, p_5ht=p_5ht
        )

        delta_s_max = float(np.max(np.abs(s_now - self._prev_s))) if self._prev_s is not None else 0.0
        prev_frontier = self.recent_frontiers[-1][1] if self.recent_frontiers else -1
        if not self.plasticity_frozen:
            self._update_frontier_archive(s_now, delta_s_max, now_time, credit)

        # Store transition from the PREVIOUS step using the ACTUAL executed setpoint
        self.last_td_error = 0.0
        if self._has_prev and self._prev_x is not None and self._prev_s is not None and self._prev_p is not None and self._prev_a is not None:
            if credit > 0.0:
                hunger = max(0.0, h_star - e_fast) + 0.45 * max(0.0, h_star - e_slow)
                satiety_sat = min(
                    1.0,
                    max(0.0, (e_fast - 0.90) / 0.06) * max(0.0, (e_slow - 0.90) / 0.06),
                )
                if self.smooth_alliesthesia:
                    taste_gain = 0.65 + 2.15 * (1.0 - satiety_sat)
                else:
                    taste_gain = 2.8 * (1.0 - satiety_sat)
                r_ext = (
                    taste_gain * credit
                    + 5.2 * stored_gain
                    + 2.2 * credit * min(1.0, hunger / 0.35)
                    + 2.0 * drive_drop
                )
                if (not self.smooth_alliesthesia) and satiety_sat >= 0.95 and stored_gain < 0.025:
                    r_ext = 0.0
            else:
                r_ext = 0.0
            r_ext -= (0.12 if self.smooth_alliesthesia else 0.005) * pain

            # Cortical TD error broadcast for 60 Hz B1 spinal-cerebellar reflex plasticity
            v_prev_t = float(self.v_tgt.forward(self._prev_x[None, :], cache=False)[0, 0])
            v_now_t = float(self.v_tgt.forward(x_now[None, :], cache=False)[0, 0])
            td_fast = r_ext + float(self.GAMMA) * v_now_t - v_prev_t
            if self.anticipation_v32 and self.v_slow_tgt is not None:
                r_cal_ext = 2.5 * credit
                if not self.plasticity_frozen:
                    alpha_r = (1.0 / float(self.total_macro_steps + 1)) if self.total_macro_steps < 200 else 0.0005
                    self.r_bar = max(0.0, self.r_bar + alpha_r * (r_cal_ext - self.r_bar))
                vs_prev_t = float(self.v_slow_tgt.forward(self._prev_x[None, :], cache=False)[0, 0])
                vs_now_t = float(self.v_slow_tgt.forward(x_now[None, :], cache=False)[0, 0])
                td_slow = (r_cal_ext - self.r_bar) + float(self.GAMMA_SLOW) * vs_now_t - vs_prev_t
                self.last_td_slow = td_slow
                mat_s_now = min(1.0, float(self.total_updates) / 250.0)
                w_s_now = mat_s_now * min(0.60, 0.80 * p_5ht)
                self.last_td_error = max(-0.6, min(1.4, (1.0 - w_s_now) * td_fast + w_s_now * td_slow))
            else:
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
                self.buf_credit[idx] = np.float64(credit)
                self.buf_eff[idx] = np.float64(0.0025 * float(np.mean(self._prev_a * self._prev_a)))
                self.buf_done[idx] = False
                self.buf_time[idx] = np.float64(now_time)

                salient_win = r_ext > (0.14 if self.smooth_alliesthesia else 0.16)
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

                sated = (e_fast >= 0.90 and e_slow >= 0.90)
                stalled = (self._dwell_time >= 4.5 and self._no_credit_time >= 8.0) or (self._no_credit_time >= 16.0)
                cur_scale = (0.04 if self.smooth_alliesthesia else 0.08) if (sated or stalled) else 0.008
                h_tgt = (-0.25 * float(self.p)) if (stalled or sated) else self.base_target_entropy

                matured_hit = False
                if self.anticipation_v32 and self.buf_size >= 140:
                    m_idx = (idx - 108) % self.cap
                    if float(self.buf_credit[m_idx]) > 0.02:
                        self._on_matured_slow_swr(m_idx, curiosity_scale=cur_scale)
                        matured_hit = True
                if salient_win:
                    self._on_caloric_swr(idx, curiosity_scale=cur_scale)
                if linked_idx is not None:
                    self._on_caloric_swr(linked_idx, curiosity_scale=cur_scale)
                if (not salient_win) and (not matured_hit) and linked_idx is None and self.total_macro_steps % 2 == 0:
                    self._train_step(
                        batch_size=48,
                        curiosity_scale=cur_scale,
                        target_entropy_override=h_tgt,
                        train_aux=(self.total_macro_steps % 4 == 0),
                    )

        # Update temporally correlated OU exploration processes (smooth continuous arcs)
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

        # v3.2 Anticipatory Expectation Probe: check if staying 4 s longer in a salient sensory context raises H_slow!
        anticipating = False
        if self.anticipation_v32 and self.v_slow is not None:
            x_probe = x_now.copy()
            off_dw = 3 * self.k + self.n_pairs + self.p + 2
            dw_fut = self._state_dwell_sec + 4.0
            x_probe[off_dw] = 1.0 - math.exp(-dw_fut / self.DWELL_TAUS[0])
            x_probe[off_dw + 1] = 1.0 - math.exp(-dw_fut / self.DWELL_TAUS[1])
            x_probe[off_dw + 2] = 1.0 - math.exp(-dw_fut / self.DWELL_TAUS[2])
            vs_pair = self.v_slow.forward(np.stack([x_now, x_probe], axis=0), cache=False)[:, 0]
            vs_now_val = float(vs_pair[0])
            vs_fut_val = float(vs_pair[1])
            self.last_v_slow_est = vs_now_val
            anticipating = (
                len(self.pos_indices) >= 12
                and self.total_updates >= 350
                and p_5ht >= 0.35
                and float(np.max(s_now)) >= 0.65
                and 0.35 <= self._state_dwell_sec < 22.0
                and vs_now_val > 0.30
                and vs_fut_val > vs_now_val + 0.08
            )
            self.last_anticipating = anticipating

        # Frontier Goal pursuit ONLY on true static stasis deadlock (suppressed during deliberate anticipation!)
        true_deadlock = (self._dwell_time >= 4.5 and self._no_credit_time >= 9.0) and (not anticipating)
        deeply_sated = (e_fast >= 0.94 and e_slow >= 0.94)
        urgent_hungry = (e_fast < 0.50 or e_slow < 0.35)

        if self.active_goal_idx >= 0:
            self.active_goal_timer += elapsed
            if self.active_goal_timer >= 2.2 or urgent_hungry or anticipating or (credit > 0.02 and not deeply_sated):
                self.active_goal_idx = -1
                self.active_goal_timer = 0.0
                if true_deadlock:
                    self._dwell_time = 0.0
                    self._dwell_anchor_s = s_now.copy()

        frontier_p = 0.04 if self.smooth_alliesthesia else 0.06
        if self.active_goal_idx < 0 and (not anticipating) and (true_deadlock or (deeply_sated and not urgent_hungry and self.rng.random() < frontier_p)) and self.frontier_count >= 3:
            self.active_goal_idx = self._select_frontier_goal(
                s_now, require_rare=(deeply_sated and not true_deadlock)
            )
            self.active_goal_timer = 0.0

        # Choose continuous target setpoint g_ctx once warm-started
        g_out: Optional[List[float]] = None
        active = self.is_ready()
        if active:
            if true_deadlock and 0 <= self.active_goal_idx < self.frontier_count:
                g_vec = self.frontier_g[self.active_goal_idx]
                g_in = np.concatenate([s_now, p_now, g_vec, g_vec - s_now], axis=-1)[None, :]
                a_gcsl = self.ACT_SCALE * np.tanh(self.gcsl.forward(g_in, cache=False)[0])
                a_chosen = np.clip(a_gcsl + np.float64(0.18) * self._ou_noise, -self.ACT_SCALE, self.ACT_SCALE)
            else:
                # TD-MPC2 H=2 Imagined Rollout Planning + Model-Free Q over (9 + 2*P [+1 hold in v3.2]) proposals
                base_k = 9
                k_cand = base_k + 2 * self.p + (1 if self.anticipation_v32 else 0)
                x_rep = np.repeat(x_now[None, :], k_cand, axis=0)
                a_cands, _, mu0, std0, _, _, _ = self._actor_sample(x_rep, cache=False, deterministic=False)
                a_mu = self.ACT_SCALE * np.tanh(mu0[0])
                a_cands[0] = a_mu
                a_cands[1] = np.clip(a_mu + np.float64(0.45) * std0[0] * self._ou_noise, -self.ACT_SCALE, self.ACT_SCALE)
                a_cands[2] = self._prev_a if self._prev_a is not None else a_mu
                a_cands[3] = self._ou_sweep
                a_cands[7] = -self._ou_sweep
                if 0 <= self.active_goal_idx < self.frontier_count:
                    g_vec = self.frontier_g[self.active_goal_idx]
                    g_in = np.concatenate([s_now, p_now, g_vec, g_vec - s_now], axis=-1)[None, :]
                    a_cands[8] = self.ACT_SCALE * np.tanh(self.gcsl.forward(g_in, cache=False)[0])
                else:
                    a_cands[8] = np.clip(a_mu + np.float64(0.75) * self._ou_sweep, -self.ACT_SCALE, self.ACT_SCALE)
                for j in range(self.p):
                    ap = a_mu.copy()
                    am = a_mu.copy()
                    ap[j] = np.float64(0.90)
                    am[j] = np.float64(-0.90)
                    a_cands[base_k + 2 * j] = ap
                    a_cands[base_k + 2 * j + 1] = am
                if self.anticipation_v32:
                    # Explicit zero-effort stillness proposal so TD-MPC2 always evaluates calm waiting
                    a_cands[base_k + 2 * self.p] = np.zeros((self.p,), dtype=np.float64)

                # 1) Model-free critic evaluation (fast + additive 5-HT differential slow horizon in v3.2)
                xa_c = np.concatenate([x_rep, a_cands], axis=-1)
                q_mf_fast = np.minimum(
                    self.q1.forward(xa_c, cache=False)[:, 0],
                    self.q2.forward(xa_c, cache=False)[:, 0],
                )
                beta_s = np.float64(0.0)
                q_mf_slow: Optional[np.ndarray] = None
                if self.anticipation_v32 and self.q_slow is not None and self.v_slow is not None:
                    mat_s_plan = min(1.0, float(self.total_updates) / 250.0)
                    beta_s = np.float64(mat_s_plan * min(2.40, 3.00 * p_5ht))
                    q_mf_slow = self.q_slow.forward(xa_c, cache=False)[:, 0]

                # 2) TD-MPC2 H=2 imagined lookahead directly into V_fast (and Differential H_slow in v3.2)
                x_1, r_1, epi_1 = self._imagine_step(x_rep, a_cands)
                if self.anticipation_v32:
                    a_1 = np.float64(0.80) * a_cands + np.float64(0.20) * self._actor_mean(x_1)
                    a_1[base_k + 2 * self.p] = np.float64(0.0)
                else:
                    a_1 = np.float64(0.55) * a_cands + np.float64(0.45) * self._actor_mean(x_1)
                x_2, r_2, epi_2 = self._imagine_step(x_1, a_1)
                v_2_fast = self.v_net.forward(x_2, cache=False)[:, 0]
                q_mb_fast = r_1 + self.GAMMA * r_2 + (self.GAMMA * self.GAMMA) * v_2_fast

                u_epi = np.float64(0.5) * (epi_1 + epi_2)
                self.last_epistemic = float(np.mean(u_epi))

                wm_conf = max(0.0, min(1.0, 1.0 - self.last_wm_loss / 0.16))
                w_mb = np.float64(0.65 * wm_conf)
                q_fast_plan = (np.float64(1.0) - w_mb) * q_mf_fast + w_mb * q_mb_fast
                if self.anticipation_v32 and q_mf_slow is not None and self.v_slow is not None:
                    rb = np.float64(self.r_bar)
                    v_2_slow = self.v_slow.forward(x_2, cache=False)[:, 0]
                    eff_1 = np.float64(0.0025) * np.mean(a_cands * a_cands, axis=1)
                    eff_2 = np.float64(0.0025) * np.mean(a_1 * a_1, axis=1)
                    r_cal_1 = np.minimum(np.float64(0.90), np.float64(0.55) * np.maximum(np.float64(0.0), r_1))
                    r_cal_2 = np.minimum(np.float64(0.90), np.float64(0.55) * np.maximum(np.float64(0.0), r_2))
                    w_mb_s = np.float64(0.55 * wm_conf)
                    q_mb_slow = (
                        (r_cal_1 - eff_1 - rb)
                        + self.GAMMA_SLOW * (r_cal_2 - eff_2 - rb)
                        + (self.GAMMA_SLOW * self.GAMMA_SLOW) * v_2_slow
                    )
                    q_slow_plan = (np.float64(1.0) - w_mb_s) * q_mf_slow + w_mb_s * q_mb_slow
                    q_plan = q_fast_plan + beta_s * q_slow_plan
                else:
                    q_plan = q_fast_plan
                self.last_v_est = float(np.max(q_plan))

                sated_beta = 0.12 if self.smooth_alliesthesia else 0.40
                beta_e = 0.010 if anticipating else (sated_beta if deeply_sated else (0.02 if urgent_hungry else 0.05))
                sc_c = q_plan + np.float64(beta_e) * u_epi

                q_spread = float(np.max(q_plan) - np.min(q_plan))
                if (not self.plasticity_frozen) and q_spread < 0.04 and self._no_credit_time > 2.2 and (not anticipating):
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
                    elif anticipating:
                        noise_scale = 0.025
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
        """Offline NREM consolidation + SHY shrinkage + Dohare-Sutton dormant-unit renewal."""
        self.on_sleep_boundary()
        if self.plasticity_frozen or self.buf_size < 128:
            return
        for i in range(24):
            self._train_step(batch_size=48, curiosity_scale=0.015, train_aux=(i % 2 == 0))

        rec = 0
        nets: List[Any] = [self.actor, self.v_net, self.q1, self.q2, self.dyn_1, self.dyn_2, self.gcsl]
        if self.anticipation_v32 and self.v_slow is not None and self.q_slow is not None:
            nets.extend([self.v_slow, self.q_slow])
        for net in nets:
            rec += net.sleep_hygiene(self.rng, 0.9985)
        self.recycled_units_total += rec

    def export_state(
        self, max_replay: int = 512, precision: str = "f64", include_opt: bool = True
    ) -> Dict[str, Any]:
        """Export Block 6 weights, optimizer moments, frontier archive, and recent replay tail."""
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
                "credit": _pack_arr(self.buf_credit[order], precision),
                "eff": _pack_arr(self.buf_eff[order], precision),
                "done": _pack_arr(self.buf_done[order], precision),
                "time": _pack_arr(self.buf_time[order], precision),
                "pos_indices": pos_mapped,
            }

        out: Dict[str, Any] = {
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
            "r_bar": float(self.r_bar),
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
        if self.anticipation_v32 and self.v_slow is not None and self.v_slow_tgt is not None and self.q_slow is not None:
            out["v_slow"] = self.v_slow.export_state(precision, include_opt)
            out["v_slow_tgt"] = self.v_slow_tgt.export_state(precision, include_opt)
            out["q_slow"] = self.q_slow.export_state(precision, include_opt)
        return out

    def load_state(self, st: Dict[str, Any]) -> None:
        """Restore Block 6 weights, optimizer moments, frontier archive, and replay tail."""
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
        self.r_bar = float(st.get("r_bar", 0.0))

        self.actor.load_state(st["actor"])
        self.v_net.load_state(st["v_net"])
        self.v_tgt.load_state(st["v_tgt"])
        self.q1.load_state(st["q1"])
        self.q2.load_state(st["q2"])
        self.dyn_1.load_state(st["dyn_1"])
        self.dyn_2.load_state(st["dyn_2"])
        self.gcsl.load_state(st["gcsl"])
        if self.anticipation_v32 and "v_slow" in st and self.v_slow is not None and self.v_slow_tgt is not None and self.q_slow is not None:
            self.v_slow.load_state(st["v_slow"])
            self.v_slow_tgt.load_state(st["v_slow_tgt"])
            self.q_slow.load_state(st["q_slow"])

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
            self.buf_credit[:n] = _unpack_arr(rp["credit"])[:n]
            self.buf_eff[:n] = _unpack_arr(rp["eff"])[:n]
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
        self._state_anchor_s = None
        self._state_dwell_sec = 0.0
        self._no_credit_time = 0.0
        self._macro_elapsed = 0.0
        self._macro_credit_acc = 0.0
        self._macro_stored_acc = 0.0
        self._macro_drive_drop_acc = 0.0
        self._macro_pain_acc = 0.0

    def param_count(self) -> int:
        total = 0
        mlps: List[_MLP] = [self.actor, self.v_net.mlp, self.q1, self.q2, self.dyn_1, self.dyn_2, self.gcsl]
        if self.anticipation_v32 and self.v_slow is not None and self.q_slow is not None:
            mlps.extend([self.v_slow.mlp, self.q_slow])
        for mlp in mlps:
            for lay in (mlp.l1, mlp.l2, mlp.l3):
                total += int(lay.w.size + lay.b.size)
        total += int(self.v_net.lin.w.size + self.v_net.lin.b.size)
        if self.anticipation_v32 and self.v_slow is not None:
            total += int(self.v_slow.lin.w.size + self.v_slow.lin.b.size)
        return total

    def inspect(self) -> Dict[str, Any]:
        out: Dict[str, Any] = {
            "active": self.is_ready(),
            "plasticity_frozen": self.plasticity_frozen,
            "param_count": self.param_count(),
            "smooth_alliesthesia": self.smooth_alliesthesia,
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
        }
        if self.anticipation_v32:
            out["anticipation_v32"] = True
            out["last_v_slow_est"] = self.last_v_slow_est
            out["r_bar"] = self.r_bar
            out["last_p_5ht"] = self.last_p_5ht
            out["state_dwell_sec"] = self._state_dwell_sec
            out["anticipating"] = self.last_anticipating
        return out
