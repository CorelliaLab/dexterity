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

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np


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
        rng: np.random.Generator,
        scale: Optional[float] = None,
        wd: float = 1e-4,
    ) -> None:
        self.in_dim = in_dim
        self.out_dim = out_dim
        self.wd = wd
        s = scale if scale is not None else (1.0 / math.sqrt(float(max(1, in_dim))))
        self.w = (rng.standard_normal((in_dim, out_dim)) * s).astype(np.float32)
        self.b = np.zeros((out_dim,), dtype=np.float32)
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
            sc = np.float32(clip_norm / gnorm)
            gw = gw * sc
            gb = gb * sc

        b1 = np.float32(0.9)
        b2 = np.float32(0.999)
        eps = np.float32(1e-7)
        self.mw = b1 * self.mw + (1.0 - b1) * gw
        self.vw = b2 * self.vw + (1.0 - b2) * (gw * gw)
        self.mb = b1 * self.mb + (1.0 - b1) * gb
        self.vb = b2 * self.vb + (1.0 - b2) * (gb * gb)

        bc1 = np.float32(1.0 - 0.9 ** self.step_count)
        bc2 = np.float32(1.0 - 0.999 ** self.step_count)
        lr_eff = np.float32(lr)
        if self.wd > 0.0:
            self.w *= np.float32(1.0 - lr * self.wd)
        self.w -= lr_eff * (self.mw / bc1) / (np.sqrt(self.vw / bc2) + eps)
        self.b -= lr_eff * (self.mb / bc1) / (np.sqrt(self.vb / bc2) + eps)

    def copy_from(self, other: "_AdamLinear", tau: float = 1.0) -> None:
        if tau >= 1.0:
            self.w[:] = other.w
            self.b[:] = other.b
        else:
            t = np.float32(tau)
            omt = np.float32(1.0 - tau)
            self.w = omt * self.w + t * other.w
            self.b = omt * self.b + t * other.b

    def shrink(self, factor: float) -> None:
        self.w *= np.float32(factor)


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
        self.h1_ema = np.full((h1_dim,), 0.25, dtype=np.float32)
        self.h2_ema = np.full((h2_dim,), 0.25, dtype=np.float32)
        self._last_h1: Optional[np.ndarray] = None
        self._last_h2: Optional[np.ndarray] = None

    def forward(self, x: np.ndarray, cache: bool = False) -> np.ndarray:
        h1 = np.tanh(self.l1.forward(x, cache=cache))
        h2 = np.tanh(self.l2.forward(h1, cache=cache))
        if cache:
            self._last_h1 = h1
            self._last_h2 = h2
            self.h1_ema = np.float32(0.985) * self.h1_ema + np.float32(0.015) * np.mean(np.abs(h1), axis=0).astype(np.float32)
            self.h2_ema = np.float32(0.985) * self.h2_ema + np.float32(0.015) * np.mean(np.abs(h2), axis=0).astype(np.float32)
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
                    prev_l.w[:, idx] = (rng.standard_normal((prev_l.in_dim,)) * s_in).astype(np.float32)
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


class _ResidualValueNet:
    """Satiety-modulated linear-skip sensory critic + nonlinear MLP: V(x) = g_need(E_f,E_s)*(w_lin . s_fast) + MLP(x)."""

    def __init__(self, d_x: int, k_sensors: int, h_dim: int, rng: np.random.Generator) -> None:
        self.k = k_sensors
        self.lin = _AdamLinear(k_sensors, 1, rng, scale=0.05, wd=2e-4)
        self.mlp = _MLP(d_x, h_dim, h_dim, 1, rng, out_scale=0.08, wd=2e-4)
        self._last_need_gate: Optional[np.ndarray] = None

    def _compute_need_gate(self, x: np.ndarray) -> np.ndarray:
        # Last two features of x are (h* - E_f) and (h* - E_s); negative values indicate fullness
        sat_f = np.clip((-x[:, -2] - np.float32(0.11)) / np.float32(0.07), np.float32(0.0), np.float32(1.0))
        sat_s = np.clip((-x[:, -1] - np.float32(0.11)) / np.float32(0.07), np.float32(0.0), np.float32(1.0))
        return (np.float32(1.0) - np.float32(0.75) * sat_f * sat_s)[:, None]

    def forward(self, x: np.ndarray, cache: bool = False) -> np.ndarray:
        ng = self._compute_need_gate(x)
        if cache:
            self._last_need_gate = ng
        return ng * self.lin.forward(x[:, : self.k], cache=cache) + self.mlp.forward(x, cache=cache)

    def backward_and_step(self, grad_out: np.ndarray, lr_lin: float, lr_mlp: float) -> None:
        assert self._last_need_gate is not None
        _, gw_l, gb_l = self.lin.backward(grad_out * self._last_need_gate)
        self.lin.apply_adam(gw_l, gb_l, lr_lin)
        self.mlp.backward_and_step(grad_out, lr_mlp)

    def copy_from(self, other: "_ResidualValueNet", tau: float = 1.0) -> None:
        self.lin.copy_from(other.lin, tau)
        self.mlp.copy_from(other.mlp, tau)

    def sleep_hygiene(self, rng: np.random.Generator, shrink_factor: float = 0.9985) -> int:
        self.lin.shrink(shrink_factor)
        return self.mlp.sleep_hygiene(rng, shrink_factor)


class Block6Cortex:
    """Continual Linear-Skip TD(lambda) V(x) + 1-Step SAC Q(x,a) + TD-MPC2 + GCSL/HER Cortex."""

    ACT_SCALE = np.float32(0.92)
    LOG_STD_MIN = np.float32(-2.6)
    LOG_STD_MAX = np.float32(0.0)
    DS_SCALE = np.float32(8.0)
    GAMMA = np.float32(0.95)
    TD_LAMBDA = np.float32(0.85)

    def __init__(
        self,
        num_sensors: int,
        num_proprio: int,
        n_modes: int = 24,
        pairs: Optional[List[Tuple[int, int]]] = None,
        seed: int = 101,
        hidden_dim: int = 64,
        replay_capacity: int = 24000,
    ) -> None:
        self.k = num_sensors
        self.p = num_proprio
        self.n_modes = n_modes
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
        # [s_fast(K), s_delta_mem(K), s_dot(K), thal_contrast(n_pairs), proprio(P), h*-Ef, h*-Es]
        self.d_x = 3 * num_sensors + self.n_pairs + num_proprio + 2
        self.h_dim = hidden_dim
        self.rng = np.random.default_rng(seed + 6001)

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

        # 6. Preallocated Continuous Episodic Ring Replay Buffer (~24k steps at 5.5 Hz ~= 29 sim days)
        self.cap = replay_capacity
        self.buf_x = np.zeros((self.cap, self.d_x), dtype=np.float32)
        self.buf_s = np.zeros((self.cap, self.k), dtype=np.float32)
        self.buf_p = np.zeros((self.cap, self.p), dtype=np.float32)
        self.buf_xn = np.zeros((self.cap, self.d_x), dtype=np.float32)
        self.buf_sn = np.zeros((self.cap, self.k), dtype=np.float32)
        self.buf_pn = np.zeros((self.cap, self.p), dtype=np.float32)
        self.buf_a = np.zeros((self.cap, self.p), dtype=np.float32)
        self.buf_r = np.zeros((self.cap,), dtype=np.float32)
        self.buf_delayed = np.zeros((self.cap,), dtype=np.float32)
        self.buf_credit = np.zeros((self.cap,), dtype=np.float32)
        self.buf_done = np.zeros((self.cap,), dtype=np.bool_)
        self.buf_time = np.zeros((self.cap,), dtype=np.float32)
        self.buf_ptr = 0
        self.buf_size = 0
        self.total_macro_steps = 0
        self.pos_indices: List[int] = []

        # 7. Embodied Frontier Goal Archive (64 distinct anonymous sensory signatures)
        self.frontier_cap = 64
        self.frontier_g = np.zeros((self.frontier_cap, self.k), dtype=np.float32)
        self.frontier_visits = np.zeros((self.frontier_cap,), dtype=np.float32)
        self.frontier_rare = np.zeros((self.frontier_cap,), dtype=np.float32)
        self.frontier_yield = np.zeros((self.frontier_cap,), dtype=np.float32)
        self.frontier_count = 0
        self.recent_frontiers: List[Tuple[float, int]] = []
        self.active_goal_idx: int = -1
        self.active_goal_timer: float = 0.0
        self.frontier_goals_reached: int = 0

        # 8. Multi-Minute Salient Macro-Event Log & Hippocampal Delayed-Payoff Schema Bank (Branch 2)
        self.event_log: List[Dict[str, Any]] = []
        self.event_log_cap = 512
        self.mean_meal_credit: float = 0.0
        self.meal_count: int = 0
        self.last_meal_time: float = -999.0
        self.delayed_credit_links: int = 0
        self.delayed_schemas: List[Dict[str, Any]] = []
        self.delayed_schema_cap: int = 16
        self.pending_verifications: List[Dict[str, Any]] = []
        self.windfall_indices: List[int] = []
        self.prospective_schema_hits: int = 0
        self.schema_falsifications: int = 0
        self._last_prosp_time: float = -999.0
        self._ch_onset_s = np.zeros((self.k, self.k), dtype=np.float32)
        self._ch_onset_valid = np.zeros((self.k,), dtype=np.bool_)

        # 9. Correlated OU Exploration Processes (smooth arcs, zero Brownian tremor)
        self._ou_noise = np.zeros((self.p,), dtype=np.float32)
        self._ou_sweep = np.zeros((self.p,), dtype=np.float32)
        self._sweep_timer: float = 0.0

        # Step tracking & sensory stasis detector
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

        # Diagnostics
        self.last_action = np.zeros((self.p,), dtype=np.float32)
        self.last_v_est: float = 0.0
        self.last_epistemic: float = 0.0
        self.last_wm_loss: float = 0.5
        self.last_q_loss: float = 0.0
        self.last_v_loss: float = 0.0
        self.last_actor_loss: float = 0.0
        self.last_gcsl_loss: float = 0.0
        self.total_updates: int = 0
        self.recycled_units_total: int = 0

    @property
    def alpha(self) -> float:
        return float(math.exp(self.log_alpha))

    def is_ready(self) -> bool:
        # Let B0-B5 subcortical brainstem warm-start W_mot & collect ~5 initial grounded wins (~45-80 s)
        return (
            self.total_updates >= 40
            and ((self.buf_size >= 220 and len(self.pos_indices) >= 5) or self.buf_size >= 450)
        )

    def _compute_contrast_batch(self, s: np.ndarray) -> np.ndarray:
        """Thalamic Weber-Fechner lateral contrast over arbitrary anonymous sensor pairs."""
        if self.n_pairs == 0:
            return np.empty((s.shape[0], 0), dtype=np.float32)
        si = s[:, self._pair_i]
        sj = s[:, self._pair_j]
        ai = np.abs(si)
        aj = np.abs(sj)
        denom = ai + aj + np.float32(0.012)
        contrast = np.tanh(np.float32(18.0) * (si - sj) / denom)
        gate_d = ai + aj + np.float32(0.02)
        coact = (np.float32(4.0) * ai * aj) / (gate_d * gate_d)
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
        arr = np.empty((self.d_x,), dtype=np.float32)
        k = self.k
        np_c = self.n_pairs
        p = self.p
        s_arr = np.asarray(s_fast, dtype=np.float32)
        arr[0:k] = s_arr
        arr[k : 2 * k] = s_delta_mem
        if self._prev_s is not None:
            arr[2 * k : 3 * k] = np.tanh(np.float32(5.0) * (s_arr - self._prev_s))
        else:
            arr[2 * k : 3 * k] = np.float32(0.0)
        if np_c > 0:
            arr[3 * k : 3 * k + np_c] = self._compute_contrast_batch(s_arr[None, :])[0]
        off = 3 * k + np_c
        arr[off : off + p] = proprio
        arr[off + p] = max(-0.5, min(1.0, h_star - e_fast))
        arr[off + p + 1] = max(-0.5, min(1.0, h_star - e_slow))
        return arr

    def _actor_sample(
        self, x: np.ndarray, cache: bool = False, deterministic: bool = False
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Sample squashed Gaussian action a = 0.92 * tanh(mu + sigma * eps) with exact log_prob."""
        raw = self.actor.forward(x, cache=cache)
        mu = raw[:, : self.p]
        log_std_raw = raw[:, self.p :]
        half_span = np.float32(0.5) * (self.LOG_STD_MAX - self.LOG_STD_MIN)
        mid = np.float32(0.5) * (self.LOG_STD_MAX + self.LOG_STD_MIN)
        t_ls = np.tanh(log_std_raw)
        log_std = mid + half_span * t_ls
        std = np.exp(log_std)

        if deterministic:
            eps = np.zeros_like(mu)
        else:
            eps = self.rng.standard_normal(mu.shape).astype(np.float32)
        u = mu + std * eps
        th = np.tanh(u)
        act = self.ACT_SCALE * th

        log_2pi = np.float32(math.log(2.0 * math.pi))
        log_prob = np.sum(
            -np.float32(0.5) * (eps * eps + np.float32(2.0) * log_std + log_2pi)
            - np.log(np.float32(1.0) - th * th + np.float32(1e-6)),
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
        pm = np.float32(0.5) * (p1 + p2)

        k = self.k
        np_c = self.n_pairs
        p = self.p
        ds_hat = np.clip(pm[:, :k] / self.DS_SCALE, np.float32(-0.8), np.float32(0.8))
        dp_hat = np.clip(pm[:, k : k + p], np.float32(-1.2), np.float32(1.2))
        r_hat = np.clip(pm[:, k + p], np.float32(-0.2), np.float32(6.0))

        dis = np.sqrt(np.mean((p1[:, : k + p] - p2[:, : k + p]) ** 2, axis=-1) + np.float32(1e-8))
        u_epi = np.minimum(np.float32(0.45), dis * np.float32(0.85))

        x_next = x.copy()
        s_next = np.clip(x[:, 0:k] + ds_hat, np.float32(0.0), np.float32(1.2))
        x_next[:, 0:k] = s_next
        x_next[:, k : 2 * k] = np.tanh(
            np.float32(0.92) * x[:, k : 2 * k] + np.float32(3.6) * ds_hat
        )
        x_next[:, 2 * k : 3 * k] = np.tanh(np.float32(5.0) * ds_hat)
        if np_c > 0:
            x_next[:, 3 * k : 3 * k + np_c] = self._compute_contrast_batch(s_next)
        off = 3 * k + np_c
        x_next[:, off : off + p] = np.clip(
            x[:, off : off + p] + dp_hat, np.float32(-1.0), np.float32(1.0)
        )
        return x_next, r_hat, u_epi

    def _predict_epistemic(self, x: np.ndarray, a: np.ndarray) -> np.ndarray:
        xa = np.concatenate([x, a], axis=-1)
        p1 = self.dyn_1.forward(xa, cache=False)
        p2 = self.dyn_2.forward(xa, cache=False)
        kp = self.k + self.p
        dis = np.sqrt(np.mean((p1[:, :kp] - p2[:, :kp]) ** 2, axis=-1) + np.float32(1e-8))
        return np.minimum(np.float32(0.45), dis * np.float32(0.85))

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
        step_r = np.zeros((horizon, bs), dtype=np.float32)
        step_vnext = np.zeros((horizon, bs), dtype=np.float32)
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
        one_m_lam = np.float32(1.0) - lam

        # Backward recursion from h = horizon-1 down to 0
        g = np.zeros((bs,), dtype=np.float32)
        has_next = np.zeros((bs,), dtype=np.bool_)
        for h in range(horizon - 1, -1, -1):
            v_h = step_valid[h]
            if not np.any(v_h):
                continue
            r_h = step_r[h]
            d_h = step_done[h]
            vn_h = step_vnext[h]
            boot = np.where(has_next, one_m_lam * vn_h + lam * g, vn_h)
            g_new = r_h + np.where(d_h, np.float32(0.0), gam * boot)
            g = np.where(v_h, g_new, g)
            has_next = has_next | v_h
        return np.clip(g, np.float32(-0.2), np.float32(12.0))

    def _update_frontier_archive(
        self, s_now: np.ndarray, delta_s_max: float, now_time: float, credit: float
    ) -> int:
        if self.frontier_count > 0:
            self.frontier_visits[: self.frontier_count] *= np.float32(0.9985)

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
            self.frontier_g[idx] = np.float32(0.95) * self.frontier_g[idx] + np.float32(0.05) * s_now

        self.frontier_visits[idx] += np.float32(1.0)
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

    def _upsert_delayed_schema(
        self,
        s_prev: np.ndarray,
        s_now: np.ndarray,
        ds: np.ndarray,
        a_rel: np.ndarray,
        bonus: float,
        delay: float,
    ) -> Dict[str, Any]:
        bg_mask = np.abs(ds) < 0.25
        bg_vec = np.where(bg_mask, s_now, np.float32(0.0))
        ds_norm = float(np.linalg.norm(ds)) + 1e-8
        ds_unit = (ds / np.float32(ds_norm)).astype(np.float32)
        bg_norm = float(np.linalg.norm(bg_vec)) + 1e-8

        for sch in self.delayed_schemas:
            s_bg = sch["bg_vec"]
            bg_sim = float(np.dot(bg_vec, s_bg) / (bg_norm * (float(np.linalg.norm(s_bg)) + 1e-8)))
            ds_sim = float(np.dot(ds_unit, sch["ds_unit"]))
            if bg_sim > 0.85 and ds_sim > 0.72:
                sch["s_prev"] = np.float32(0.80) * sch["s_prev"] + np.float32(0.20) * s_prev
                sch["bg_vec"] = np.float32(0.80) * sch["bg_vec"] + np.float32(0.20) * bg_vec
                sch["a_rel"] = np.float32(0.80) * sch["a_rel"] + np.float32(0.20) * a_rel
                sch["bonus"] = 0.75 * sch["bonus"] + 0.25 * bonus
                sch["mean_delay"] = 0.75 * sch["mean_delay"] + 0.25 * delay
                sch["count"] += 1
                sch["confidence"] = min(1.0, sch["confidence"] + 0.20)
                return sch

        sch = {
            "s_prev": s_prev.copy(),
            "bg_mask": bg_mask.copy(),
            "bg_vec": bg_vec.copy(),
            "ds_unit": ds_unit.copy(),
            "a_rel": a_rel.copy(),
            "bonus": float(bonus),
            "mean_delay": float(delay),
            "count": 1,
            "confidence": 0.68,
        }
        if len(self.delayed_schemas) >= self.delayed_schema_cap:
            worst = min(range(len(self.delayed_schemas)), key=lambda i: self.delayed_schemas[i]["confidence"])
            self.delayed_schemas.pop(worst)
        self.delayed_schemas.append(sch)
        return sch

    def _match_delayed_schema(
        self, s_prev: np.ndarray, s_now: np.ndarray, ds: np.ndarray
    ) -> Optional[Dict[str, Any]]:
        if not self.delayed_schemas:
            return None
        ds_norm = float(np.linalg.norm(ds)) + 1e-8
        ds_unit = ds / np.float32(ds_norm)
        sp_norm = float(np.linalg.norm(s_prev)) + 1e-8
        best_sch = None
        best_score = 0.0
        for sch in self.delayed_schemas:
            if sch["confidence"] < 0.30:
                continue
            bg_mask = sch["bg_mask"]
            bg_now = np.where(bg_mask, s_now, np.float32(0.0))
            bn_now = float(np.linalg.norm(bg_now))
            bn_sch = float(np.linalg.norm(sch["bg_vec"]))
            if bn_now < 0.40 or bn_sch < 0.40:
                continue
            # Strict L_inf gate on every active background channel (> 0.35):
            # prevents open-floor releases from matching when a key context channel is 0.0!
            active_bg = bg_mask & (sch["bg_vec"] > 0.35)
            if int(np.sum(active_bg)) >= 1:
                if float(np.max(np.abs(s_now[active_bg] - sch["bg_vec"][active_bg]))) > 0.28:
                    continue
            active_sp = sch["s_prev"] > 0.45
            if int(np.sum(active_sp)) >= 1:
                if float(np.max(np.abs(s_prev[active_sp] - sch["s_prev"][active_sp]))) > 0.30:
                    continue
            bg_sim = float(np.dot(bg_now, sch["bg_vec"]) / (bn_now * bn_sch + 1e-8))
            if bg_sim < 0.84:
                continue
            sp_sim = float(np.dot(s_prev, sch["s_prev"]) / (sp_norm * (float(np.linalg.norm(sch["s_prev"])) + 1e-8)))
            if sp_sim < 0.80:
                continue
            ds_sim = float(np.dot(ds_unit, sch["ds_unit"]))
            if ds_sim < 0.72:
                continue
            sc = sch["confidence"] * (0.5 * bg_sim + 0.3 * sp_sim + 0.2 * ds_sim)
            if sc > best_score:
                best_score = sc
                best_sch = sch
        return best_sch

    def _sweep_pending_verifications(self, now_time: float) -> None:
        """Nader-Pedreira reconsolidation falsification: gently decay schemas if predicted windfalls expire."""
        if not self.pending_verifications:
            return
        keep: List[Dict[str, Any]] = []
        for pv in self.pending_verifications:
            if pv["confirmed"]:
                continue
            if now_time > pv["deadline"]:
                sch = pv["schema"]
                floor_c = 0.55 if sch["count"] >= 3 else (0.35 if sch["count"] >= 2 else 0.12)
                decay_c = 0.92 if sch["count"] >= 2 else 0.72
                sch["confidence"] = max(floor_c, sch["confidence"] * decay_c)
                r_idx = pv["replay_idx"]
                if abs(float(self.buf_time[r_idx]) - pv["time"]) < 1.0:
                    self.buf_delayed[r_idx] = np.float32(0.0)
                self.schema_falsifications += 1
            else:
                keep.append(pv)
        self.pending_verifications = keep

    def _record_and_link_macro_events(
        self,
        now_time: float,
        replay_idx: int,
        s_prev: np.ndarray,
        s_now: np.ndarray,
        a_prev: np.ndarray,
        credit: float,
        frontier_prev_idx: int,
    ) -> Optional[int]:
        """Track net-transport releases; link >1.55x windfalls; prospectively bootstrap verified schemas."""
        self._sweep_pending_verifications(now_time)
        ds = s_now - s_prev
        min_ds = float(np.min(ds))
        max_ds = float(np.max(ds))
        linked_idx: Optional[int] = None

        # Per-channel onset memory: record exact anonymous background state whenever channel c flips ON (> +0.45)
        for ch_i in range(self.k):
            if float(ds[ch_i]) > 0.45:
                self._ch_onset_s[ch_i] = s_prev
                self._ch_onset_valid[ch_i] = True

        if min_ds < -0.45 and (credit <= 0.02 or max_ds > 0.35):
            c_rel = int(np.argmin(ds))
            # Net-Transport Conservation check: did channel c_rel originate in a DIFFERENT
            # static background context than its release context? (Blocks same-spot re-drop wireheading!)
            bg_mask_cur = np.abs(ds) < 0.25
            active_bg_cur = bg_mask_cur & (s_now > 0.35)
            is_net_transport = True
            if bool(self._ch_onset_valid[c_rel]) and int(np.sum(active_bg_cur)) >= 1:
                bg_diff = float(np.max(np.abs(s_now[active_bg_cur] - self._ch_onset_s[c_rel][active_bg_cur])))
                is_net_transport = bg_diff > 0.35
            self._ch_onset_valid[c_rel] = False

            ev = {
                "time": now_time,
                "replay_idx": replay_idx,
                "s_prev": s_prev.copy(),
                "s_now": s_now.copy(),
                "ds": ds.copy(),
                "a_rel": a_prev.copy(),
                "min_ds": min_ds,
                "frontier_prev": frontier_prev_idx,
                "credited": False,
                "prosp_schema": None,
                "net_transport": is_net_transport,
            }
            # Prospective skip-step episodic bootstrapping strictly for genuine net-transport
            # releases matching a verified delayed-payoff schema (wireheading-proof!)
            if is_net_transport:
                sch = self._match_delayed_schema(s_prev, s_now, ds)
                if sch is not None and credit <= 0.24 and (now_time - self._last_prosp_time) >= 8.0:
                    p_bonus = float(min(4.8, sch["confidence"] * 0.85 * sch["bonus"]))
                    self.buf_delayed[replay_idx] = max(float(self.buf_delayed[replay_idx]), p_bonus)
                    if replay_idx not in self.pos_indices:
                        self.pos_indices.append(replay_idx)
                    if replay_idx not in self.windfall_indices:
                        self.windfall_indices.append(replay_idx)
                        if len(self.windfall_indices) > 128:
                            self.windfall_indices.pop(0)
                    ev["prosp_schema"] = sch
                    self._last_prosp_time = now_time
                    self.pending_verifications.append(
                        {
                            "schema": sch,
                            "replay_idx": replay_idx,
                            "time": now_time,
                            "deadline": now_time + max(450.0, 3.0 * sch["mean_delay"]),
                            "confirmed": False,
                        }
                    )
                    if len(self.pending_verifications) > 32:
                        self.pending_verifications.pop(0)
                    self.prospective_schema_hits += 1
                    linked_idx = replay_idx

                self.event_log.append(ev)
                if len(self.event_log) > self.event_log_cap:
                    self.event_log.pop(0)

        if credit >= 0.25:
            baseline_ref = max(0.30, self.mean_meal_credit)
            is_windfall = self.meal_count >= 3 and credit > 1.55 * baseline_ref
            if is_windfall and self.event_log:
                best_ev = None
                best_sim = 0.72
                for ev in reversed(self.event_log):
                    age = now_time - ev["time"]
                    if age < 12.0:
                        continue
                    if age > 600.0:
                        break
                    if ev["credited"] or ev["min_ds"] >= -0.45:
                        continue
                    mask = np.abs(ev["ds"]) < 0.25
                    c_ev = ev["s_now"][mask]
                    if int(np.sum(c_ev > 0.30)) < 2:
                        continue
                    n_ev = float(np.linalg.norm(c_ev))
                    if n_ev < 0.45:
                        continue
                    # Check both s_prev (item still present at bite tick) and s_now (post-absorption tick)
                    best_local = 0.0
                    for cand_s in (s_prev, s_now):
                        c_cur = cand_s[mask]
                        n_cur = float(np.linalg.norm(c_cur))
                        if n_cur >= 0.45:
                            s_val = float(np.dot(c_ev, c_cur) / (n_ev * n_cur + 1e-8))
                            if s_val > best_local:
                                best_local = s_val
                    if best_local > best_sim:
                        best_sim = best_local
                        best_ev = ev
                if best_ev is not None:
                    best_ev["credited"] = True
                    delay = now_time - best_ev["time"]
                    r_idx = best_ev["replay_idx"]
                    bonus = float(min(5.8, 7.2 * credit))
                    sch = self._upsert_delayed_schema(
                        best_ev["s_prev"],
                        best_ev["s_now"],
                        best_ev["ds"],
                        best_ev["a_rel"],
                        bonus,
                        delay,
                    )
                    for pv in self.pending_verifications:
                        if not pv["confirmed"] and (pv["replay_idx"] == r_idx or pv["schema"] is sch):
                            pv["confirmed"] = True
                            break
                    if abs(float(self.buf_time[r_idx]) - best_ev["time"]) < 1.0:
                        self.buf_delayed[r_idx] = max(float(self.buf_delayed[r_idx]), bonus)
                        if r_idx not in self.pos_indices:
                            self.pos_indices.append(r_idx)
                        if r_idx not in self.windfall_indices:
                            self.windfall_indices.append(r_idx)
                            if len(self.windfall_indices) > 128:
                                self.windfall_indices.pop(0)
                        fp = best_ev["frontier_prev"]
                        if 0 <= fp < self.frontier_count:
                            self.frontier_yield[fp] = min(3.5, float(self.frontier_yield[fp]) + 1.8 * credit)
                        self.delayed_credit_links += 1
                        linked_idx = r_idx

            # Track non-windfall baseline meal magnitude so bridge treats never dilute baseline
            if not is_windfall:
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
            + 0.25 * self.rng.uniform(0.0, 1.0, size=(self.frontier_count,)).astype(np.float32)
        )
        scores = np.where(eligible, scores, -1e9)
        return int(np.argmax(scores))

    def _sample_critic_batch(self, batch_size: int) -> np.ndarray:
        n = self.buf_size
        idx = np.empty((batch_size,), dtype=np.int32)
        n_wf = int(batch_size * 0.15) if len(self.windfall_indices) >= 1 else 0
        n_rec = int(batch_size * 0.40)
        n_pos = int(batch_size * 0.25) if len(self.pos_indices) >= 2 else 0
        n_uni = batch_size - n_wf - n_rec - n_pos

        pos_off = 0
        if n_wf > 0:
            wf_arr = np.asarray(self.windfall_indices, dtype=np.int32)
            chosen_w = wf_arr[self.rng.integers(0, len(wf_arr), size=(n_wf,))]
            back_w = self.rng.integers(0, 28, size=(n_wf,))
            cand_w = (chosen_w - back_w) % self.cap
            if n < self.cap:
                cand_w = np.clip(cand_w, 0, n - 1)
            idx[0:n_wf] = cand_w
            pos_off = n_wf

        rec_win = min(n, 2400)
        offs = self.rng.integers(1, rec_win + 1, size=(n_rec,))
        idx[pos_off : pos_off + n_rec] = (self.buf_ptr - offs) % self.cap
        pos_off += n_rec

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
            idx[pos_off : pos_off + n_pos] = cand
            pos_off += n_pos

        if n_uni > 0:
            idx[pos_off:] = self.rng.integers(0, n, size=(n_uni,))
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
            r_1 = r_1 + np.float32(curiosity_scale) * u_epi

        # 1. Fresh, strictly UNBIASED H=8 TD(lambda) target for V(x) (zero inflation, zero staleness!)
        y_v = self._compute_fresh_td_lambda(q_idx, horizon=8)
        v_pred = self.v_net.forward(x_b, cache=True)[:, 0]
        lv, gv = _huber_grad(v_pred, y_v, delta=1.5)
        self.v_net.backward_and_step(gv[:, None], lr_lin=4.5e-3, lr_mlp=2.6e-3)
        self.last_v_loss = lv

        # 2. Exact 1-step Bellman target for Twin Critics Q_1(x, a), Q_2(x, a) using V_tgt(x')
        v_next = self.v_tgt.forward(xn_b, cache=False)[:, 0]
        y_1 = np.clip(
            r_1 + np.where(done_b, np.float32(0.0), self.GAMMA * v_next),
            np.float32(-0.2),
            np.float32(12.0),
        )
        xa_b = np.concatenate([x_b, a_b], axis=-1)
        q1_pred = self.q1.forward(xa_b, cache=True)[:, 0]
        q2_pred = self.q2.forward(xa_b, cache=True)[:, 0]
        lq1, gq1 = _huber_grad(q1_pred, y_1, delta=1.5)
        lq2, gq2 = _huber_grad(q2_pred, y_1, delta=1.5)
        self.q1.backward_and_step(gq1[:, None], lr=2.6e-3)
        self.q2.backward_and_step(gq2[:, None], lr=2.6e-3)
        self.last_q_loss = 0.5 * (lq1 + lq2)

        # 3. Reparameterized SAC Continuous Actor maximizing min(Q_1, Q_2) - alpha * log_prob
        if update_actor:
            act_pi, logp_pi, mu, std, eps, th, t_ls = self._actor_sample(x_b, cache=True, deterministic=False)
            xapi = np.concatenate([x_b, act_pi], axis=-1)
            q1_pi = self.q1.forward(xapi, cache=True)[:, 0]
            q2_pi = self.q2.forward(xapi, cache=True)[:, 0]
            use_q1 = q1_pi <= q2_pi
            q_min = np.where(use_q1, q1_pi, q2_pi)

            inv_bs = np.float32(1.0 / float(bs))
            alpha_f = np.float32(self.alpha)
            self.last_actor_loss = float(np.mean(alpha_f * logp_pi - q_min))

            g_q1_out = np.where(use_q1, -inv_bs, np.float32(0.0))[:, None]
            g_q2_out = np.where(~use_q1, -inv_bs, np.float32(0.0))[:, None]
            gxa1, _ = self.q1.backward(g_q1_out)
            gxa2, _ = self.q2.backward(g_q2_out)
            g_act = gxa1[:, self.d_x :] + gxa2[:, self.d_x :]

            sech2 = np.float32(1.0) - th * th
            d_squash_du = (np.float32(2.0) * th * sech2) / (sech2 + np.float32(1e-6))
            g_u_from_q = g_act * self.ACT_SCALE * sech2
            g_mu = g_u_from_q + (alpha_f * inv_bs) * d_squash_du
            g_log_std = g_u_from_q * (std * eps) + (alpha_f * inv_bs) * (-np.float32(1.0) + d_squash_du * (std * eps))

            half_span = np.float32(0.5) * (self.LOG_STD_MAX - self.LOG_STD_MIN)
            g_log_std_raw = g_log_std * half_span * (np.float32(1.0) - t_ls * t_ls)
            g_actor_raw = np.concatenate([g_mu, g_log_std_raw], axis=-1)
            self.actor.backward_and_step(g_actor_raw, lr=2.0e-3)

            h_tgt = target_entropy_override if target_entropy_override is not None else self.base_target_entropy
            g_alpha = float(np.mean(-(logp_pi + np.float32(h_tgt))))
            self.alpha_step += 1
            self.m_alpha = 0.9 * self.m_alpha + 0.1 * g_alpha
            self.v_alpha = 0.999 * self.v_alpha + 0.001 * (g_alpha * g_alpha)
            m_hat = self.m_alpha / (1.0 - 0.9 ** self.alpha_step)
            v_hat = self.v_alpha / (1.0 - 0.999 ** self.alpha_step)
            self.log_alpha = float(
                max(math.log(0.004), min(math.log(0.045), self.log_alpha - 5.0e-4 * m_hat / (math.sqrt(v_hat) + 1e-7)))
            )

        self.v_tgt.copy_from(self.v_net, tau_v)

    def _on_caloric_swr(self, end_idx: int, curiosity_scale: float = 0.01) -> None:
        """Consolidated SWR burst over the 24 steps (~4.3 s) leading into a verified caloric win."""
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
                q_idx,
                curiosity_scale=curiosity_scale,
                update_actor=(k_pass == 2),
                tau_v=0.06,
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
            g_her = np.empty((batch_size, self.k), dtype=np.float32)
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
    ) -> Tuple[Optional[List[float]], bool]:
        """Step Block 6 at ~5.5 Hz (0.18 s): record transition, learn online, plan via TD-MPC2 + V(x)."""
        x_now = self.build_input(
            s_fast, s_mem_med, s_mem_slow, s_delta_mem, proprio, e_fast, e_slow, h_star
        )
        s_now = np.asarray(s_fast, dtype=np.float32)
        p_now = np.asarray(proprio, dtype=np.float32)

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

        delta_s_max = float(np.max(np.abs(s_now - self._prev_s))) if self._prev_s is not None else 0.0
        prev_frontier = self.recent_frontiers[-1][1] if self.recent_frontiers else -1
        self._update_frontier_archive(s_now, delta_s_max, now_time, credit)

        # Store transition from the PREVIOUS step using the ACTUAL executed setpoint
        if self._has_prev and self._prev_x is not None and self._prev_s is not None and self._prev_p is not None and self._prev_a is not None:
            if credit > 0.0:
                hunger = max(0.0, h_star - e_fast) + 0.45 * max(0.0, h_star - e_slow)
                baseline_ref = max(0.30, self.mean_meal_credit)
                is_windfall_now = self.meal_count >= 3 and credit > 1.55 * baseline_ref
                # Homeostatic surplus alliesthesia aligned to B0A setpoint h*:
                # Below h* -> full hungry drive; above h* + 0.12 with full E_s -> surplus regime
                # where immediate baseline intake attenuates while >1.55x windfalls stay prized.
                satiety_sat = min(
                    1.0,
                    max(0.0, (e_fast - 0.90) / 0.06) * max(0.0, (e_slow - 0.90) / 0.06),
                )
                taste_gain = 2.8 * (1.0 - satiety_sat)
                r_ext = (
                    taste_gain * credit
                    + 5.2 * stored_gain
                    + 2.2 * credit * min(1.0, hunger / 0.35)
                    + 2.0 * drive_drop
                )
                # Conservation-of-value accounting: if a non-windfall intake immediately destroys a
                # pending verified delayed-payoff investment in the same static background (< 12 s),
                # revoke that investment (zero net gain rather than double-counting!).
                cannibalized_investment = False
                if (not is_windfall_now) and credit >= 0.25 and self.pending_verifications:
                    for pv in reversed(self.pending_verifications):
                        if pv["confirmed"]:
                            continue
                        age_pv = now_time - pv["time"]
                        if 0.0 < age_pv < 12.0:
                            sch_pv = pv["schema"]
                            act_bg = sch_pv["bg_mask"] & (sch_pv["bg_vec"] > 0.35)
                            if int(np.sum(act_bg)) >= 1 and float(np.max(np.abs(s_now[act_bg] - sch_pv["bg_vec"][act_bg]))) < 0.28:
                                pv["confirmed"] = True  # revoked by self-consumption, not schema falsification
                                r_idx_pv = pv["replay_idx"]
                                if abs(float(self.buf_time[r_idx_pv]) - pv["time"]) < 1.0:
                                    self.buf_delayed[r_idx_pv] = np.float32(0.0)
                                cannibalized_investment = True
                                break

                if is_windfall_now:
                    r_ext = max(r_ext, 5.0 * credit)
                elif cannibalized_investment:
                    r_ext = 0.0
                elif satiety_sat >= 0.95 and stored_gain < 0.025:
                    r_ext = 0.0
            else:
                r_ext = 0.0
            r_ext -= 0.005 * pain

            idx = self.buf_ptr
            self.buf_x[idx] = self._prev_x
            self.buf_s[idx] = self._prev_s
            self.buf_p[idx] = self._prev_p
            self.buf_xn[idx] = x_now
            self.buf_sn[idx] = s_now
            self.buf_pn[idx] = p_now
            self.buf_a[idx] = self._prev_a
            self.buf_r[idx] = np.float32(r_ext)
            self.buf_delayed[idx] = np.float32(0.0)
            self.buf_credit[idx] = np.float32(credit)
            self.buf_done[idx] = False
            self.buf_time[idx] = np.float32(now_time)

            salient_win = r_ext > 0.16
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
                a_prev=self._prev_a,
                credit=credit,
                frontier_prev_idx=prev_frontier,
            )

            self.buf_ptr = (self.buf_ptr + 1) % self.cap
            self.buf_size = min(self.cap, self.buf_size + 1)
            self.total_macro_steps += 1

            sated = (e_fast >= 0.90 and e_slow >= 0.90)
            stalled = (self._dwell_time >= 4.5 and self._no_credit_time >= 8.0) or (self._no_credit_time >= 16.0)
            cur_scale = 0.08 if (sated or stalled) else 0.008
            h_tgt = (-0.25 * float(self.p)) if (stalled or sated) else self.base_target_entropy

            if salient_win:
                self._on_caloric_swr(idx, curiosity_scale=cur_scale)
            if linked_idx is not None:
                self._on_caloric_swr(linked_idx, curiosity_scale=cur_scale)
            if not salient_win and linked_idx is None and self.total_macro_steps % 2 == 0:
                self._train_step(
                    batch_size=48,
                    curiosity_scale=cur_scale,
                    target_entropy_override=h_tgt,
                    train_aux=(self.total_macro_steps % 4 == 0),
                )

        # Update temporally correlated OU exploration processes (smooth continuous arcs)
        ou_rho = np.float32(0.76)
        ou_sig = np.float32(math.sqrt(1.0 - 0.76 * 0.76))
        self._ou_noise = ou_rho * self._ou_noise + ou_sig * self.rng.standard_normal((self.p,)).astype(np.float32)

        self._sweep_timer -= elapsed
        if self._sweep_timer <= 0.0 or pain > 0.08 or credit > 0.02:
            vec = self.rng.uniform(-0.92, 0.92, size=(self.p,)).astype(np.float32)
            vnorm = float(np.linalg.norm(vec))
            if vnorm < 0.80:
                vec = np.clip(vec * np.float32(0.88 / max(vnorm, 1e-4)), -self.ACT_SCALE, self.ACT_SCALE)
            self._ou_sweep = vec
            self._sweep_timer = float(self.rng.uniform(0.85, 1.85))

        # Frontier Goal pursuit ONLY on true static stasis deadlock or deep abundance
        true_deadlock = (self._dwell_time >= 4.5 and self._no_credit_time >= 9.0)
        deeply_sated = (e_fast >= 0.94 and e_slow >= 0.94)
        urgent_hungry = (e_fast < 0.50 or e_slow < 0.35)

        if self.active_goal_idx >= 0:
            self.active_goal_timer += elapsed
            if self.active_goal_timer >= 2.2 or urgent_hungry or (credit > 0.02 and not deeply_sated):
                self.active_goal_idx = -1
                self.active_goal_timer = 0.0
                if true_deadlock:
                    self._dwell_time = 0.0
                    self._dwell_anchor_s = s_now.copy()

        if self.active_goal_idx < 0 and (true_deadlock or (deeply_sated and not urgent_hungry and self.rng.random() < 0.06)) and self.frontier_count >= 3:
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
                a_chosen = np.clip(a_gcsl + np.float32(0.18) * self._ou_noise, -self.ACT_SCALE, self.ACT_SCALE)
            else:
                # TD-MPC2 H=2 Imagined Rollout Planning + Model-Free Q over (9 + 2*P) proposals
                base_k = 9
                k_cand = base_k + 2 * self.p
                x_rep = np.repeat(x_now[None, :], k_cand, axis=0)
                a_cands, _, mu0, std0, _, _, _ = self._actor_sample(x_rep, cache=False, deterministic=False)
                a_mu = self.ACT_SCALE * np.tanh(mu0[0])
                a_cands[0] = a_mu
                a_cands[1] = np.clip(a_mu + np.float32(0.45) * std0[0] * self._ou_noise, -self.ACT_SCALE, self.ACT_SCALE)
                a_cands[2] = self._prev_a if self._prev_a is not None else a_mu
                a_cands[3] = self._ou_sweep
                a_cands[7] = -self._ou_sweep
                top_sch = (
                    max(self.delayed_schemas, key=lambda s: s["confidence"] * s["bonus"])
                    if self.delayed_schemas
                    else None
                )
                if top_sch is not None and top_sch["confidence"] >= 0.40:
                    a_cands[7] = top_sch["a_rel"]
                    g_vec = top_sch["s_prev"]
                    g_in = np.concatenate([s_now, p_now, g_vec, g_vec - s_now], axis=-1)[None, :]
                    a_cands[8] = self.ACT_SCALE * np.tanh(self.gcsl.forward(g_in, cache=False)[0])
                elif 0 <= self.active_goal_idx < self.frontier_count:
                    g_vec = self.frontier_g[self.active_goal_idx]
                    g_in = np.concatenate([s_now, p_now, g_vec, g_vec - s_now], axis=-1)[None, :]
                    a_cands[8] = self.ACT_SCALE * np.tanh(self.gcsl.forward(g_in, cache=False)[0])
                else:
                    a_cands[8] = np.clip(a_mu + np.float32(0.75) * self._ou_sweep, -self.ACT_SCALE, self.ACT_SCALE)
                for j in range(self.p):
                    ap = a_mu.copy()
                    am = a_mu.copy()
                    ap[j] = np.float32(0.90)
                    am[j] = np.float32(-0.90)
                    a_cands[base_k + 2 * j] = ap
                    a_cands[base_k + 2 * j + 1] = am

                # 1) Model-free twin critic evaluation
                xa_c = np.concatenate([x_rep, a_cands], axis=-1)
                q_mf = np.minimum(
                    self.q1.forward(xa_c, cache=False)[:, 0],
                    self.q2.forward(xa_c, cache=False)[:, 0],
                )

                # 2) TD-MPC2 H=2 imagined lookahead directly into fast linear-skip V(x_2)
                x_1, r_1, epi_1 = self._imagine_step(x_rep, a_cands)
                a_1 = np.float32(0.55) * a_cands + np.float32(0.45) * self._actor_mean(x_1)
                x_2, r_2, epi_2 = self._imagine_step(x_1, a_1)
                v_2 = self.v_net.forward(x_2, cache=False)[:, 0]
                q_mb = r_1 + self.GAMMA * r_2 + (self.GAMMA * self.GAMMA) * v_2
                u_epi = np.float32(0.5) * (epi_1 + epi_2)
                self.last_epistemic = float(np.mean(u_epi))

                wm_conf = max(0.0, min(1.0, 1.0 - self.last_wm_loss / 0.16))
                w_mb = np.float32(0.65 * wm_conf)
                q_plan = (np.float32(1.0) - w_mb) * q_mf + w_mb * q_mb
                self.last_v_est = float(np.max(q_plan))

                beta_e = 0.40 if deeply_sated else (0.02 if urgent_hungry else 0.05)
                sc_c = q_plan + np.float32(beta_e) * u_epi

                q_spread = float(np.max(q_plan) - np.min(q_plan))
                if q_spread < 0.04 and self._no_credit_time > 2.2:
                    a_chosen = np.clip(
                        np.float32(0.25) * a_cands[int(np.argmax(sc_c))] + np.float32(0.75) * self._ou_sweep,
                        -self.ACT_SCALE,
                        self.ACT_SCALE,
                    )
                else:
                    best_i = int(np.argmax(sc_c))
                    a_best = a_cands[best_i]
                    noise_scale = 0.07 if (len(self.pos_indices) > 20 and self._no_credit_time < 6.0) else 0.16
                    a_chosen = np.clip(
                        a_best + np.float32(noise_scale) * self._ou_noise,
                        -self.ACT_SCALE,
                        self.ACT_SCALE,
                    )

            self.last_action = a_chosen
            g_out = [float(v) for v in a_chosen]
            next_prev_a = a_chosen.copy()
        else:
            next_prev_a = np.asarray(executed_setpoint, dtype=np.float32)

        self._has_prev = True
        self._prev_x = x_now
        self._prev_s = s_now
        self._prev_p = p_now
        self._prev_a = next_prev_a
        return g_out, active

    def on_nrem_sleep(self) -> None:
        """Offline NREM consolidation + SHY shrinkage + Dohare-Sutton dormant-unit renewal."""
        self.on_sleep_boundary()
        if self.buf_size < 128:
            return
        for i in range(24):
            self._train_step(batch_size=48, curiosity_scale=0.015, train_aux=(i % 2 == 0))

        rec = 0
        for net in (self.actor, self.v_net, self.q1, self.q2, self.dyn_1, self.dyn_2, self.gcsl):
            rec += net.sleep_hygiene(self.rng, 0.9985)
        self.recycled_units_total += rec

    def inspect(self) -> Dict[str, Any]:
        return {
            "buf_size": self.buf_size,
            "total_macro_steps": self.total_macro_steps,
            "total_updates": self.total_updates,
            "alpha": self.alpha,
            "frontier_count": self.frontier_count,
            "frontier_goals_reached": self.frontier_goals_reached,
            "active_goal_idx": self.active_goal_idx,
            "event_log_len": len(self.event_log),
            "delayed_credit_links": self.delayed_credit_links,
            "delayed_schemas_count": len(self.delayed_schemas),
            "prospective_schema_hits": self.prospective_schema_hits,
            "schema_falsifications": self.schema_falsifications,
            "recycled_units": self.recycled_units_total,
            "last_epistemic": self.last_epistemic,
            "last_wm_loss": self.last_wm_loss,
            "last_q_loss": self.last_q_loss,
            "last_v_loss": self.last_v_loss,
            "last_actor_loss": self.last_actor_loss,
            "last_gcsl_loss": self.last_gcsl_loss,
        }
