# Crossing the Decorticate Wall (`MVP-Full v3.0`): A Compact Cortico-Hippocampal World Model & Continuous Planner (`Block 6`) Atop the Autopoietic Survival Chassis

**Author:** V. Simmons with Gemini / CorelliaLab  
**Date:** December 13, 2026

> **Scope & Epistemic Stance:** This seventeenth monograph executes **Path 1 + Benchmark B** from [Design Note 03](../architecture/ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md): implementing the optional, removable cortico-hippocampal **`Block 6`** (`INV-06`) in pure Python/NumPy (`version="3.0"`) atop the frozen `Blocks 0–5` survival, calibration, homeostatic, and sleep chassis, while preserving **100% bit-exact backwards compatibility** on `v1.0`, `v1.1`, `v1.2`, and `v2.0` (`< 1e-11` Python↔JS parity) and **strict zero-cheat embodiment agnosticism** (`INV-01`, `INV-02`, `INV-05`, `INV-07`). Rather than claiming victory on cherry-picked trajectories, we report full 6-seed (`101..606`, `60` simulated days) head-to-head results on **Benchmark B** (`Demo 04.2 No G4.5`, `Demo 03 coached_knee`, `Demo 03 wild_baseline`), plus a zero-modification cross-embodiment transfer check on the 7-DoF **Demo 06 3-Finger Manipulator Rig**, documenting both the decisive breakthroughs and the two sharp new frontiers exposed by the data.

---

## Abstract

In [Design Note 03](../architecture/ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md), we diagnosed why `MVP-Full v1.0–v2.0` hit a recurring wall whenever an uncoached task demanded chaining two or more unrewarded causal steps in sequence: a ~`26.5k`-parameter linear subcortical chassis (`Blocks 0–5`) excels at survival, `60 Hz` reflex stabilization, and reactive single-step skills, but lacks a nonlinear forward world model, multi-step credit propagation, and goal-conditioned hindsight learning—behaving like a *decerebrate cat* whose brainstem and spinal cord can walk smoothly on a treadmill without cortical planning. Here we implement **`MVP-Full v3.0`** ([`organism/python/block6_cortex.py`](../organism/python/block6_cortex.py), `36k–59k` parameters depending on body dimensionality) as an opt-in, strictly embodiment-agnostic **`Block 6`** coupled via a direct corticospinal proprioceptive setpoint projection (`5.5 Hz`) into `B1_ACT`'s online RLS inverse-kinematics solver (`W_mot`). Five algorithmic choices proved critical during iterative ablations: **(1)** forwarding `THAL`'s anonymous Weber–Fechner lateral contrast over arbitrary sensor pairs into `Block 6` and recomputing it analytically inside imagined rollouts; **(2)** decoupling a linear-skip state value critic $V(x) = w_{\text{lin}}^\top s_{\text{fast}} + \text{MLP}(x)$ trained on fresh unbiased `H = 8` $\text{TD}(\lambda)$ returns from exact `1`-step twin action critics $Q_1, Q_2(x, a) \to r + \gamma V_{\text{tgt}}(x')$ with **zero entropy pedestal** in Bellman targets; **(3)** an `8×`-scaled 2-member predictive dynamics and reward ensemble ($0.73\text{–}0.74$ sensory $\Delta s$ correlation) driving `TD-MPC2` `H = 2` imagined lookahead and homeostatically gated `Plan2Explore` curiosity; **(4)** temporally correlated Ornstein–Uhlenbeck (`OU`) continuous sweep arcs plus `GCSL / HER` over a `64`-slot anonymous Frontier Goal Archive; and **(5)** a `512`-slot (`600 s` = `4.0` sim-day) state-swap macro-event log linking verified `> 1.50×` caloric windfalls back to prior release actions, paired with `B0B_SLEEP` NREM consolidation, `SHY` shrinkage, and Dohare–Sutton dormant-neuron recycling (`INV-07`).

Across 6 seeds (`101..606`, `60` days) on **Benchmark B**, **`v3.0` decisively breaks the `Demo 04.2 (No G4.5)` multi-step wall**: with zero human Grade 4.5 disengagement scaffolding, `v3.0` climbs from `v2.0`'s **`0/6` `G4` graduations** to **`6/6` `G3` (`100%`)**, **`4/6` full `G4` graduations (`67%`)** (passing all 7 lessons including `2×2` and `1×1` continuous 2-object relays), **`4/6` reaching the `G5` Marshmallow Gate (`1/6` full `G5` graduation on Day `27`)**, **`4.93×` more `2×2` deliveries (`197` vs. `40`)**, **`89×` more `1×1` continuous relays (`89` vs. `1`)**, and **`3.36×` cleaner grasp hygiene** (`13.7` vs. `46.0` grabs per delivery). On **Demo 03 `coached_knee`**, `v3.0` breaks the `> 75 px` carry ceiling (`5/6` reach `P2L5` vs. `0/6` for `v2.0`, `100%` reach `P2L4+`, `2.04×` fewer grabs/deposit, `Es = 0.997`), and on **Demo 03 `wild_baseline`** achieves **`0/6` starvation (`Es = 0.952`, `+47%` captures)** across `12` Summer/Winter cycles. Crucially, the data also isolates two clean remaining walls—motivating two targeted follow-up research branches: **(A)** bypassing `B1`'s `60 Hz` continuous reflex gain-field when `Block 6` leads slows high-DoF spring-damper stabilization on **Demo 06 (`3-Finger Rig`)** (`D1–D2 L4` in `30 d` vs. `v2.0`'s `D4 L2`), and **(B)** Demo 03's `150 s` (`833`-step) unsealing + maturation horizon and painless `2.5 d` Winters prevent `P2L5` (`0/6` `C2`) and wild caching (`0` deposits) because immediate raw eating (`+0.36` in `0.18 s`) and self-cannibalization of freshly dropped pods outcompete an `833`-step delayed `2×` payoff.

---

## Part 1 — Motivation & Design Constraints (Operationalizing `INV-06`)

[Design Note 03](../architecture/ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md) established that `MVP-Full v2.0` (`Blocks 0A–5 + THAL`) had reached the natural limit of a linear, non-generative subcortical architecture:

- **What `Blocks 0–5` already mastered:** online body calibration (`W_mot` RLS from random weights), `60 Hz` continuous spinal-cerebellar tracking (`Demo 05` `36/36` non-punitive graduations), multi-day fasting survival (`Demo 01` `3.0`-day droughts), and reactive 7-DoF cyclical finger gaiting (`Demo 06 Solo D5`: `64.2` gait cycles).
- **Where `Blocks 0–5` systematically stalled (`0/6`):** any uncoached sequence requiring **`2+` unrewarded intermediate causal transitions**—specifically **`Demo 04.2 (No G4.5)`** (`G4 = 0/6`, `1` total `1×1` relay across 6 seeds), **`Demo 03 coached_knee`** (`P2L5 = 0/6`, `C2 = 0/6` past `~75 px`), **`Demo 03 wild_baseline`** (`0` wild caching), and **`Demo 06 D4 L2`** (`0/6` unrewarded release-then-unwind phase reversal).

To test whether bolting a compact cortico-hippocampal world model and continuous planner (**`Block 6`**) onto `Blocks 0–5` genuinely crosses this wall—without betraying our autopoietic principles—we enforced **six non-negotiable guardrails**:

| Invariant | Engineering Contract in `MVP-Full v3.0` | Verification Mechanism |
| :--- | :--- | :--- |
| **`INV-01` Zero-Oracle Boundary** | `Block 6` receives ONLY anonymous vectors (`s_fast`, `s_delta_mem`, `proprio`), internal `B0A` reserves (`e_fast`, `e_slow`, `h_star`), `pain`, and physical `absorbed_energy`. Zero coordinates, world flags, or task IDs. | `tests/verify_blackbox_leak.py` (`0` leaks) |
| **`INV-02` Embodiment Agnosticism** | All network input/output dimensions derive dynamically from `(K, P)` and `THAL`'s generic sensor-pair list (`<= 18` pairs). Verified from `(1,1,1)` to `(7,14,7)`. | `tests/verify_v30_block6.py` + `verify_blackbox_leak.py` |
| **`INV-03` Latent Setpoints** | `Block 6` outputs continuous proprioceptive target setpoints $g_{\text{ctx}} \in [-0.92, 0.92]^P$; `B1_ACT`'s online `W_mot` translates setpoints to `M` actuators at `60 Hz`; `B2 CBF` recoil always overrides on pain. | Direct `B6 -> W_mot` corticospinal path |
| **`INV-05` Ground Verification** | Extrinsic reward derives strictly from verified caloric `absorbed_energy` modulated by `B0A` homeostatic alliesthesia (zero external shaping or oracle bonuses). | `block6_cortex.py` lines `1016–1035` |
| **`INV-06` Optional Removable Cortex** | Activated strictly via opt-in `version="3.0"`. Removing `Block 6` (`v1.0–v2.0`) leaves `Blocks 0–5` **bit-for-bit identical**. | `verify_v20.py` (`9.35e-12`), `verify_parity.py` (`2.27e-13`) |
| **`INV-07` Lifelong Plasticity Renewal** | `B0B_SLEEP` NREM calls `on_nrem_sleep()`: `24` consolidated batches + `0.9985` `SHY` weight shrinkage + Dohare–Sutton dormant-neuron recycling (`EMA < 0.015`). | `tests/verify_v30_block6.py` Check `[4/5]` |

---

## Part 2 — Architecture & Exact Mathematical Specification of `Block 6`

```mermaid
flowchart TD
  WORLD["Blind World Interface · PortConfig(M, K, P) — Zero World Semantics"]
  B0["Blocks 0A / 0B · Energy Vaults (E_f, E_s, h*), Alliesthesia & NREM Sleep"]
  B1["Block 1 · B1_SENS (60 Hz) + B1_ACT Online RLS W_mot (60 Hz) + B2 CBF Pain Recoil"]
  THAL["THAL · s_fast, s_delta_mem, s_dot & Weber-Fechner Lateral Contrast (<= 18 pairs)"]
  B45["Blocks 4 / 5 · Subcortical Warm-Start Chassis (First ~45-80 s -> W_mot Calibration)"]
  B6_VAL["Block 6 Critic · Linear-Skip V(x) via Fresh H=8 TD(lambda) + 1-Step Twin Q1/Q2(x, a)"]
  B6_WM["Block 6 World Model · 2-Member Ensemble f1, f2(x, a) -> (8*ds, dp, r_hat) + Plan2Explore"]
  B6_PLAN["Block 6 Planner (5.5 Hz) · SAC Actor + TD-MPC2 H=2 Rollout + OU Sweep + GCSL/HER Frontier"]
  B6_EVT["Block 6 Macro-Event Log · 512 State-Swap Release Events (600 s) -> >1.50x Windfall Linker"]

  WORLD -->|"Sensors, Proprio, Pain, Energy"| B1
  WORLD -->|"Absorbed Calories"| B0
  B1 -->|"Anonymous Signals"| THAL
  B0 -->|"Deficits (h*-Ef, h*-Es) & Credit"| B6_VAL
  B0 -->|"NREM Sleep -> SHY + Dormant Recycling"| B6_PLAN
  THAL -->|"x_t (d_x = 3K + n_pairs + P + 2)"| B6_VAL
  THAL -->|"x_t"| B6_WM
  THAL -->|"x_t"| B6_PLAN
  B45 -.->|"Warm-Start Setpoint g_sub (First ~45-80 s)"| B1
  B6_VAL -->|"Q_mf(x, a) & V(x_2)"| B6_PLAN
  B6_WM -->|"Imagined Rollout r1 + gamma*r2 + gamma^2*V(x2) + u_epi"| B6_PLAN
  B6_EVT -->|"Delayed Credit Bonus -> SWR Replay"| B6_VAL
  B6_PLAN -->|"Continuous Setpoint g_ctx in [-0.92, 0.92]^P"| B1
  B1 -->|"60 Hz Actuators u_t"| WORLD
```

### 2.1 Thalamic State Projection & Parameter Footprint

At each cortical step ($\Delta t_{\text{ctx}} = 0.18\text{ s}$, i.e., `5.55 Hz`, or immediately upon a single-tick verified caloric pulse `neuropod_credit > 0.02`), `THAL` assembles an anonymous state vector $x_t \in \mathbb{R}^{d_x}$ of dimension $d_x = 3K + |\mathcal{P}| + P + 2$:

$$x_t = \Big[\, s_{\text{fast}}(t),\;\; \Delta_{\text{mem}}(t),\;\; \tanh\!\big(5\,(s_{\text{fast}}(t) - s_{\text{fast}}(t-1))\big),\;\; c_{\text{thal}}(s_{\text{fast}}(t)),\;\; p_t,\;\; \text{clip}(h^* - E_f),\;\; \text{clip}(h^* - E_s) \,\Big]$$

where $c_{\text{thal}}(s)$ computes `MVP-Full`'s embodiment-agnostic **Weber–Fechner co-activity-gated lateral contrast** over `self._pairs` ($|\mathcal{P}| \le 18$ stride-interleaved sensor pairs):

$$c_{ij}(s) = \tanh\!\left(\frac{18\,(s_i - s_j)}{|s_i| + |s_j| + 0.012}\right) \cdot \frac{4\,|s_i|\,|s_j|}{\big(|s_i| + |s_j| + 0.02\big)^2}$$

This single representation choice is strictly embodiment-agnostic—operating identically over stereo nostrils, doorway gradients, or fingertip force pairs—yet lifts weak long-range differential gradients (`~0.014` at `200+ px`) into clean distance-invariant `±0.45` signals that a compact `64`-unit MLP can read on Day 1. Crucially, `_imagine_step()` recomputes $c_{\text{thal}}(\hat{s}_{t+1})$ **analytically** from predicted sensory deltas so imagined rollouts inherit exact lateral contrast without wasting dynamics capacity.

All seven networks in `Block6Cortex` are compact 2-hidden-layer `tanh` MLPs (`64-64` for actor/critics, `56-56` for the dynamics ensemble, `48-48` for `GCSL`) trained with AdamW (`wd = 1e-4`, global `L2` gradient clip `3.0`). Total cortical parameter counts remain tiny—running at `~5.5 s` per simulated day on 1 CPU core in pure NumPy:

| Embodiment (`PortConfig`) | State $d_x$ (`n_pairs`) | Actor $\pi$ | $V(x)$ (Linear + MLP) | Twin $Q_1, Q_2$ | Ensemble $f_1, f_2$ | `GCSL / HER` | **Total `Block 6` Params** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2-Wheel** `(M=2, K=4, P=2)` | `22` (`6`) | `5,892` | `5,702` | `11,650` | `9,982` | `3,170` | **`36,396`** |
| **Mouse + Jaw** `(M=4, K=7, P=4)` | `45` (`18`) | `7,624` | `7,177` | `14,850` | `13,352` | `3,796` | **`46,799`** |
| **3-Finger Rig** `(M=7, K=14, P=7)` | `69` (`18`) | `9,550` | `8,720` | `18,306` | `17,516` | `5,095` | **`59,187`** |

### 2.2 Subcortical Warm-Start & Corticospinal Handover

During the first ~`45–80 s` of life, `Blocks 0–5` run untouched so `B1_ACT` calibrates its unknown body Jacobian (`W_mot` RLS) while `Block 6` passively records actual executed setpoints into its `24,000`-step (~`29` sim-day) episodic ring buffer and trains offline. Once `total_updates >= 40` and either (`buf_size >= 220` and `len(pos_indices) >= 5`) or `buf_size >= 450`, `Block 6` activates (`is_ready() == True`) and writes its continuous setpoint $g_{\text{ctx}} \in [-0.92, 0.92]^P$ directly to `self._wtm_target`, smoothly ramping `self._policy_conf` to quiet `B1`'s exploratory CPG tremor and syncing `self._v_now` / `self._w_val` so `B0B_SLEEP` sensory sentry and famine power ceilings stay grounded.

### 2.3 Grounded Alliesthesic Reward & Decoupled Critics (Zero Entropy Pedestal)

Extrinsic cortical reward $r_{\text{ext}}$ derives strictly from physical caloric absorption `credit` ($\Delta E_{\text{abs}}$), physical vault storage `stored_gain`, homeostatic drive reduction `drive_drop`, and a tiny physical pain cost (`-0.005 * pain`), modulated by `B0A` satiety saturation:

$$s_{\text{sat}} = \text{clip}_{[0,1]}\!\left(\frac{E_f - 0.90}{0.06}\cdot\frac{E_s - 0.90}{0.06}\right)$$

$$r_{\text{ext}} = \begin{cases} 0 & \text{if } s_{\text{sat}} \ge 0.95 \;\wedge\; \Delta E_{\text{stored}} < 0.025 \\ 2.8(1 - s_{\text{sat}})\,\text{credit} + 5.2\,\Delta E_{\text{stored}} + 2.2\,\text{credit}\,\min\!\big(1, \tfrac{\text{hunger}}{0.35}\big) + 2.0\,\Delta D_{\downarrow} & \text{if } \text{credit} > 0 \end{cases}$$

To achieve **both** rapid Day-1 value propagation across multi-second carries **and** sharp per-axis action gradients $\nabla_a Q(x, a)$ without sparse-reward divergence, `Block 6` decouples state value from action value (IQL / DreamerV3 style):

1. **Linear-Skip State Value Critic $V(x)$:**
   $$V(x) = w_{\text{lin}}^\top s_{\text{fast}} + \text{MLP}_V(x)$$
   trained via Huber loss ($\delta = 1.5$, $\eta_{\text{lin}} = 4.5\times 10^{-3}$, $\eta_{\text{mlp}} = 2.6\times 10^{-3}$) against **fresh, strictly unbiased vectorized `H = 8`-step truncated $\text{TD}(\lambda)$ targets** ($\gamma = 0.95$, $\lambda = 0.85$) computed directly from consecutive ring-buffer transitions and Polyak target $V_{\text{tgt}}$ ($\tau = 0.025$):
   $$G_t^{(h)} = r_t + r_t^{\text{delayed}} + (1 - d_t)\,\gamma\Big[(1-\lambda)\,V_{\text{tgt}}(x_{t+1}) + \lambda\,G_{t+1}^{(h-1)}\Big]$$
   Computing $G_t^{(8)}$ fresh on every batch avoids stale cached targets, while the linear sensory skip allows $V(x)$ to form a monotonic approach gradient after just `3–5` captures.

2. **Exact `1`-Step Twin Critics $Q_1, Q_2(x, a)$ (Zero Entropy Pedestal):**
   $$y_t^{(1)} = r_t + r_t^{\text{delayed}} + \beta_{\text{cur}}\,u_{\text{epi}}(x_t, a_t) + (1 - d_t)\,\gamma\,V_{\text{tgt}}(x_{t+1})$$
   Crucially, there is **no** $-\alpha \log \pi(a'|x')$ term inside $y_t^{(1)}$ (see Part 3.1 for why standard SAC's entropy bonus inside Bellman targets catastrophically swamps sparse rewards) and **no** multi-step off-policy action blurring: $Q(x, a)$ attributes the exact `1`-step consequence of action $a$ directly into the multi-step landscape $V_{\text{tgt}}(x')$.

3. **Reparameterized Squashed-Gaussian SAC Actor $\pi(a \mid x)$:**
   $$a = 0.92\,\tanh(\mu_\theta(x) + \sigma_\theta(x)\odot \epsilon), \qquad \mathcal{L}_\pi = \mathbb{E}\!\left[\alpha \log \pi_\theta(a \mid x) - \min\!\big(Q_1(x, a), Q_2(x, a)\big)\right]$$
   with entropy regularization restricted strictly to the actor objective ($\alpha \in [0.004, 0.045]$, target entropy $H_{\text{tgt}} = -0.55 P$, widened to $-0.25 P$ during stasis or full satiety). Verified analytically against float64 central finite differences to **`2.43e-11`**.

### 2.4 `8×`-Scaled Predictive World Model, `TD-MPC2` `H = 2` Planning & `OU` Arcs

Two independently initialized dynamics networks $f_1, f_2(x, a) \to [8\,\Delta s,\; \Delta p,\; \hat{r}]$ predict `0.18 s` sensory/proprioceptive changes and immediate reward (`8×` scaling on $\Delta s$ matches typical `~0.04–0.12` sensory changes to `~0.5–1.0` proprioceptive deltas, boosting sensory $\Delta s$ correlation from `0.15` to `0.73–0.74`). Ensemble disagreement yields homeostatically gated `Plan2Explore` epistemic uncertainty:

$$u_{\text{epi}}(x, a) = \min\!\Big(0.45,\; 0.85\,\sqrt{\tfrac{1}{K+P}\|f_1^{s,p}(x,a) - f_2^{s,p}(x,a)\|_2^2 + 10^{-8}}\Big)$$

At every `5.5 Hz` control step, `Block 6` evaluates **`(9 + 2P)` strictly embodiment-agnostic continuous proposals** (actor mean $a_\mu$, OU-perturbed mean, action persistence $a_{t-1}$, $\pm$ smooth `0.85–1.85 s` OU sweep arcs, random actor samples, active `GCSL/HER` frontier goal proposal, and `2P` per-axis `±0.90` coordinate probes around $a_\mu$) using a confidence-weighted blend of model-free $Q_{\text{mf}}$ and `H = 2` imagined `TD-MPC2` rollout value:

$$Q_{\text{mb}}(x, a_0) = \hat{r}_1 + \gamma \hat{r}_2 + \gamma^2 V(\hat{x}_2), \qquad a_1 = 0.55\,a_0 + 0.45\,\mu_\theta(\hat{x}_1)$$

$$Q_{\text{plan}} = (1 - w_{\text{mb}})\,Q_{\text{mf}} + w_{\text{mb}}\,Q_{\text{mb}}, \qquad w_{\text{mb}} = 0.65\,\text{clip}_{[0,1]}\!\left(1 - \frac{\mathcal{L}_{\text{wm}}}{0.16}\right)$$

$$\text{score}(a_0) = Q_{\text{plan}}(x, a_0) + \beta_e\,u_{\text{epi}}(x, a_0)$$

where $\beta_e = 0.40$ when deeply sated (`Ef, Es >= 0.94`), `0.02` when urgently hungry, and `0.05` otherwise. Execution noise is strictly temporally correlated **Ornstein–Uhlenbeck (`OU`, $\rho = 0.76$)** so exploration sweeps smoothly across the arena instead of vibrating in place.

### 2.5 `GCSL / HER` Frontier Archive, Macro-Event Windfall Linker & NREM Renewal

- **Hindsight Goal Reaching (`GCSL / HER`) & `64`-Slot Frontier Archive:** `gcsl([s, p, g, g - s]) -> a` trains by supervised hindsight on random `1..15`-step future states $g = s_{t+\Delta}$ from the ring buffer. Distinct anonymous sensory signatures ($L_2 > 0.28$) populate a `64`-slot Frontier Archive scored by inverse visit count, abrupt-change rarity ($\max |\Delta s| > 0.40$), and historical caloric yield. Its goal proposal enters the `TD-MPC2` planner as Candidate #8 and triggers direct deadlock escape only under strict static stasis ($\|s - s_{\text{anchor}}\|_2 < 0.07$ for `>= 4.5 s` with `>= 9.0 s` without credit).
- **Multi-Minute State-Swap Macro-Event Linker (`512` slots, `600 s` = `4.0` sim days):** Whenever an abrupt drop occurs on any anonymous sensor channel ($\min_k \Delta s_k < -0.45$, allowing simultaneous state-swaps where another channel jumps $> +0.35$), `Block 6` logs `(time, replay_idx, s_prev, s_now, ds)`. When a verified caloric windfall arrives `14–600 s` later exceeding `1.50×` the running baseline meal size (`meal_count >= 3`), `Block 6` matches static background context channels ($|\Delta s_k| < 0.25$, cosine similarity `> 0.72`) and writes a delayed bonus (`min(5.5, 6.5 * credit)`) onto `buf_delayed[r_idx]` plus an immediate `3`-pass awake SWR consolidation burst over the `24` steps leading into `r_idx`.
- **NREM Sleep Renewal (`INV-07`):** Each `B0B_SLEEP` NREM bout triggers `on_nrem_sleep()`: episode-boundary marking (`buf_done = True`), `24` mixed replay batches, `0.9985` `SHY` weight shrinkage across all 7 networks, and Dohare–Sutton recycling of up to `2` dormant units per layer (`EMA(|h|) < 0.015`, re-initializing incoming weights and zeroing outgoing weights).

---

## Part 3 — Engineering Forensics: Six Pathologies Diagnosed & Solved En Route to `v3.0`

Getting a tiny `47k`-parameter online cortical learner to work from scratch in a single continuous lifetime—with zero parallel environments, zero resets, and zero dense shaping—exposed **six concrete failure modes** that general textbooks rarely highlight. Recording them verbatim prevents repeating them in future branches:

| # | Pathology Observed | Root Cause | Fix Applied in `v3.0` |
| :---: | :--- | :--- | :--- |
| **1** | **Sparse-Reward Fake Entropy Pedestal** (`Q ≈ +3.35` everywhere, drowning `+0.012/step` real calories) | Standard SAC's $-\alpha \log \pi$ (`+0.25/step`) inside $y_Q$ divides by $1 - \gamma$ to form a `+16` synthetic entropy plateau. | Removed $-\alpha \log \pi$ from critic Bellman targets; kept entropy strictly inside the actor loss (`TD-MPC2 / DreamerV3` style). |
| **2** | **Expectile / Cached $\text{TD}(\lambda)$ Inflation** (`V -> +3.01` flat across all states) | Upward expectile ($\tau = 0.68$) + $\max(y_1, G_\lambda)$ on stale cached returns monotonically bootstrapped noise upward. | Replaced with fresh vectorized **unbiased** `H = 8` $\text{TD}(\lambda)$ + linear-skip `_ResidualValueNet` (`V = [0.24, 0.62, 1.51]` on Day 1). |
| **3** | **White-Noise Micro-Vibration & `n`-Step Action Blur** (`28 px/s` drift, `Q(+/-) = 2.11 vs. 2.09`) | i.i.d. `8.3 Hz` noise cancelled displacement; `n = 8` off-policy action targets smeared $\nabla_a Q$. | `0.18 s` cortical stride, correlated `OU` ($\rho = 0.76$) + smooth sweep arcs, exact `1`-step twin $Q(x,a) \to r + \gamma V_{\text{tgt}}(x')$, and `8×`-scaled $\Delta s$ ensemble (`0.15 → 0.74` corr). |
| **4** | **One-Sided Circling on Distant Gradients** (both left/right targets turned the same direction) | Raw stereo difference `|s0 - s1| ≈ 0.014` at `200+ px` was drowned by `tanh` saturation in the MLP. | Wired `THAL`'s embodiment-agnostic Weber–Fechner lateral contrast (`self._pairs`) into `x_t` and recomputed it analytically inside `_imagine_step()`. |
| **5** | **Stuck `B1` Tremor & `95%` `GCSL` Hijack** | Skipping `B4` froze `_policy_conf ≈ 0` (leaving `~0.15` CPG jitter on `u_grip/u_eat`) and wide stasis radius (`0.34`) handed `95%` of ticks to `GCSL`. | Synced `_policy_conf` and `_v_now` from `Block 6`; tightened static-deadlock radius to `0.07` (`>= 4.5 s` + `>= 9 s` no credit) and moved `GCSL` into the `Q`-scored planner. |
| **6** | **Negative CCK Satiety & Post-Release Disengagement Backfire** *(Tested & Reverted!)* | Adding `-0.12` negative fullness reward + `2.4 s` post-release disengagement fixed Demo 03 self-cannibalization (`mat=2, ate2x=2, lnk=2` with `100%` precision!), **but** drove the mouse away from accidentally dropped objects in `G2/G3`, regressing `Demo 04.2` (`G2: d6 → d34`, `G3` stalled at `g3L1`) and `Demo 03 C1` (`d2 → d15`). | **Cleanly reverted** both hacks; kept only the zero-regression `0.0` overflow floor when `Ef, Es >= 0.96` (`stored < 0.025`) and the state-swap `event_log` bugfix (`512` slots / `600 s`). |

> **Critical Lesson from Pathology #6:** Any heuristic that forces repulsion after an anonymous sensor drop (`min_ds < -0.45`) will inevitably break manipulation tasks whenever an object slips during early motor learning. Solving self-cannibalization in Demo 03 requires **learned inhibitory control / option memory**, not hardcoded post-release retreat—which we isolate cleanly in Branch 2 (`#3`).

---

## Part 4 — Verification & Benchmark B Head-to-Head Results (6 Seeds × 60 Days)

Before benchmarking, all automated guardrail and gradient-accuracy suites were executed on the exact committed `v3.0` codebase:

- **Black-Box Leak Audit (`python3 tests/verify_blackbox_leak.py`):** **PASSED** — `0` organism leaks, `0` world leaks, arbitrary `(M, K, P)` verified across `v1.0`, `v1.1`, `v1.2`, `v2.0`, and `v3.0`.
- **Block 6 Unit & Gradient Suite (`python3 tests/verify_v30_block6.py`):** **PASSED** — float64 analytical vs. finite-difference max abs error **`1.439e-10`** (`_MLP`) and **`2.432e-11`** (full reparameterized SAC actor); arbitrary `(1,1,1)..(7,14,7)` full activation; verified state-swap `2×` windfall link (`links = 1`); verified NREM Dohare–Sutton dormant-neuron recycling (`recycled = 1`); strict `INV-06` `v2.0` isolation.
- **Bit-Exact Freeze Verification (`verify_v20.py`, `verify_parity.py`):** **PASSED** — `v2.0` Python↔JS `max_rel_diff = 9.348e-12 < 1e-9`; `v1.0` `max_abs_diff = 2.274e-13`.

### 4.1 Arm 1 — `Demo 04.2 (No G4.5)` (60 Sim Days, Seeds `101..606`) — Decisive Multi-Step Breakthrough

`Demo 04.2` removes Astra's Grade 4.5 Return Journey bridge completely, forcing the organism to master `G1` (Eat vs. Grab), `G2` (Hold Still), `G3` (Stereo Carry to Waypoint), `G4` (all 7 lessons including `G4 L5` `2×2` and `G4 L6` `1×1` **continuous 2-object relays with zero reset**), and `G5` (the Marshmallow Gate delayed-gratification test) purely on its own.

| Seed | `v2.0` Stage (`d60`) | `v2.0` `G3 / G4 / G5` | `v2.0` `2×2` / `1×1` | `v2.0` Grabs / Deliv | `v3.0` Stage (`d60`) | `v3.0` `G3 / G4 / G5` | `v3.0` `2×2` / `1×1` | `v3.0` Grabs / Deliv | `v3.0` `G5` Delayed Rate |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`101`** | `g4L4` | `d49 / — / —` | `10 / 0` | `19.8` | **`g5L0`** | **`d15 / d58 / —`** | **`60 / 22`** | **`11.1`** | `1.00` |
| **`202`** | `g4L5` | `d46 / — / —` | `7 / 1` | `42.6` | **`g5L5 (GRAD)`** | **`d13 / d19 / d27`** | **`70 / 52`** | **`9.5`** | `0.78` |
| **`303`** | `g3L3` | `— / — / —` | `0 / 0` | `86.4` | `g4L4` *(Es=0.02)* | `d23 / — / —` | `5 / 0` | `24.4` | `—` |
| **`404`** | `g4L4` | `d41 / — / —` | `6 / 0` | `43.2` | **`g5L1`** | **`d34 / d50 / —`** | **`27 / 6`** | **`11.8`** | `0.65` |
| **`505`** | `g4L4` | `d21 / — / —` | `17 / 0` | `45.6` | **`g5L1`** | **`d33 / d53 / —`** | **`27 / 9`** | **`13.2`** | `0.67` |
| **`606`** | `g3L3` | `— / — / —` | `0 / 0` | `38.0` | `g4L4` *(Es=0.85)* | `d45 / — / —` | `8 / 0` | `11.9` | `—` |
| **Summary** | **`G4: 0/6`** | **`G3: 4/6` (39.2 d)** | **`6.7 / 0.17` (`40 / 1`)** | **`46.0`** | **`G4: 4/6 (67%)`** | **`G3: 6/6` (27.2 d) · `G5: 4/6` (`1/6` grad)** | **`32.8 / 14.83` (`197 / 89`)** | **`13.7` (`3.36×` cleaner)** | **`0.65–1.00`** |

**Interpretation:** This is the cleanest empirical confirmation of Design Note 03's core hypothesis. Without a single line of Grade 4.5 curriculum scaffolding, `Block 6` breaks the unrewarded disengagement-and-return wall that held `v1.1`, `v1.2`, and `v2.0` at **`0/6` `G4` graduations**:
- **`4/6` seeds** graduate all 7 lessons of `G4` (including `1×1` continuous 2-object relays, **`89×` total `1×1` relays** vs. `v2.0`'s `1`), and **`s202` graduates the entire 5-grade curriculum through `G5` Marshmallow Gate on Day `27`**!
- Grasp hygiene improves **`3.36×`** (`46.0 → 13.7` grabs per waypoint/delivery), and even the two seeds that did not finish `G4` within 60 days (`s303`, `s606`) both passed `G3` (`100%` `G3` graduation vs. `67%`) and reached `g4L4`.

### 4.2 Arm 2 — `Demo 03 coached_knee` (60 Sim Days, Seeds `101..606`) — Carry Wall Broken, `150 s` `P2L5` Wall Isolated

| Seed | `v2.0` Stage (`d60`) | `v2.0` `C1` | `v2.0` `dep` (`g/d`) | `v2.0` `mat / ate2x` | `v2.0` `Es` | `v3.0` Stage (`d60`) | `v3.0` `C1` | `v3.0` `cap` | `v3.0` `dep` (`g/d`) | `v3.0` `mat / ate2x` | `v3.0` `Es` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`101`** | `P2L2` | `d1` | `33` (`41.7`) | `5 / 4` | `0.95` | **`P2L5`** | `d2` | `606` | `32` (`17.1`) | `0 / 0` | `1.00` |
| **`202`** | `P2L2` | `d2` | `39` (`39.0`) | `1 / 0` | `1.00` | **`P2L5`** | `d6` | `625` | `26` (`22.0`) | `0 / 0` | `1.00` |
| **`303`** | `P2L4` | `d2` | `36` (`15.6`) | `1 / 1` | `0.66` | **`P2L5`** | `d5` | `361` | `36` (`17.2`) | `0 / 0` | `1.00` |
| **`404`** | `P2L2` | `d2` | `46` (`28.9`) | `2 / 1` | `0.91` | **`P2L5`** | `d11` | `143` | `48` (`11.1`) | `0 / 0` | `1.00` |
| **`505`** | `P2L2` | `d1` | `35` (`30.3`) | `5 / 5` | `0.33` | **`P2L4`** | `d8` | `119` | `61` (`9.7`) | `0 / 0` | `0.98` |
| **`606`** | `P2L4` | `d2` | `32` (`39.1`) | `0 / 0` | `0.09` | **`P2L5`** | `d6` | `462` | `29` (`18.4`) | `0 / 0` | `1.00` |
| **Summary** | **`P2L5: 0/6`** | **`1.7 d`** | **`36.8` (`32.4`)** | **`2.33 / 1.83`** | **`0.657`** | **`P2L5: 5/6 (83%)`** | **`6.3 d`** | **`386.0`** | **`38.7` (`15.9`)** | **`0.00 / 0.00`** | **`0.997`** |

**Interpretation:** `v3.0` completely shatters the `> 75 px` carry ceiling that pinned `v1.1/v2.0` at `P2L2–L4`: **`6/6` (`100%`) reach `P2L4+` and `5/6` (`83%`) reach `P2L5`** (`164 px` long-range carry, `2.04×` cleaner `15.9` grabs/deposit, `Es = 0.997`). **Yet `0/6` graduate `P2L5 → Class 3`, with `pf = 0`, `mat = 0`, `ate2x = 0`.** Forensics pinpoint **two exact causes**:
1. **The `sealed_raw = False` Self-Cannibalization Trap:** In [`worlds/coached_caching/python/world.py`](../worlds/coached_caching/python/world.py), dropping a sealed pod immediately unseals it (`sealed_raw = False`) so it becomes edible on the very next tick (`s[4] = 1.0`). Because `v2.0` chattered noisily and drifted off the burrow after dropping, a few of its dropped pods survived `15–75 s` to mature (`mat = 2.33`). `Block 6`'s crisp learned bite reflex (`s[4] = 1 -> u_eat`) instead eats **100%** of its own dropped pods `0.60 s` later—zero pods ever survive long enough to mature!
2. **The `150 s` (`833`-Step) Temporal Discount Cliff at `P2L5`:** At `P2L5`, coaching bridge treats fade to **`0%`**, raw wild cheese unlocks (`+0.36` calories in `0.18 s`), and cache maturation stretches to **`150 s` (`833` cortical steps)** where $\gamma^{833} = 0.95^{833} \approx 2.7 \times 10^{-19}$. Rational immediate raw eating (`cap = 386.0`, `Es = 1.00`) strictly dominates carrying `164 px` for `0.00` immediate reward and an `833`-step wait.

### 4.3 Arm 3 — `Demo 03 wild_baseline` (60 Sim Days, 12 Summer/Winter Cycles, `0` Coaching)

| Seed | `v2.0` `cap` | `v2.0` `dep / pf / mat` | `v2.0` `Ef / Es` | `v3.0` `cap` | `v3.0` `dep / pf / mat` | `v3.0` `Ef / Es` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`101`** | `24` | `0 / 0 / 0` | `0.00 / 0.02` *(collapsed)* | **`192`** | `0 / 0 / 0` | `0.52 / 0.93` |
| **`202`** | `132` | `2 / 2 / 0` | `0.52 / 0.95` | **`150`** | `0 / 0 / 0` | `0.52 / 0.97` |
| **`303`** | `165` | `0 / 0 / 0` | `0.52 / 0.95` | **`189`** | `0 / 0 / 0` | `0.52 / 0.95` |
| **`404`** | `63` | `1 / 1 / 0` | `0.52 / 0.95` | **`141`** | `0 / 0 / 0` | `0.52 / 0.96` |
| **`505`** | `174` | `0 / 0 / 0` | `0.52 / 0.96` | **`176`** | `0 / 0 / 0` | `0.52 / 0.94` |
| **`606`** | `116` | `0 / 0 / 0` | `0.52 / 0.95` | **`141`** | `0 / 0 / 0` | `0.52 / 0.96` |
| **Mean** | **`112.3`** | **`0.5 / 0.5 / 0.0`** | **`0.43 / 0.797`** | **`164.8` (`+47%`)** | **`0.0 / 0.0 / 0.0`** | **`0.52 / 0.952` (`0/6` collapse)** |

**Interpretation:** `v3.0` is an apex wild forager (`+47%` captures, **`0/6` energy collapses**, ending Day 60 at `Es = 0.952` across 12 Summer/Winter cycles), **and that ecological ease itself explains why wild caching never emerges**: `B0A`'s `6×` internal adipose vault (`Es = 0.95`) effortlessly bridges Demo 03's `2.5`-day Winters without ever experiencing true starvation pressure that would make external hoarding necessary for survival!

### 4.4 Bonus Cross-Embodiment Check — `Demo 06 3-Finger Manipulator Rig` (`M=7, K=14, P=7`, `30` Days)

Running the exact same untouched `v3.0` (`59,187` params) on the 7-DoF spring-damper 3-finger + wrist rig (`seeds 101, 202`, `30 d`):

| Run (`30 d`) | Final Stage | `D1` Grad | Passes / Fails | Verified Gaits | Max Screw Depth | Drops | Final `wm_loss` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`v3.0` `s101`** | `D2 L4 (0% Free-Float)` | **`d3.9`** | `120 / 258` | `110` | `0.61` | `5` | `0.0757` |
| **`v3.0` `s202`** | `D1 L4 (1.15 s Tripod)` | `—` | `109 / 271` | `120` | `0.72` | `0` | `0.0858` |
| *`v2.0` Ref (`45 d`, Paper 15)* | *`D4 L2` (`6/6`)* | *`d1–2`* | *`349.5` pass* | *—* | *`1.00`* | *low* | *N/A (`60 Hz` `G_m`)* |

**Interpretation (Crucial Architectural Finding):** Untouched `v3.0` transfers cleanly to 7-DoF (`0` crashes, `110–120` gaits, `0–5` drops), **but progresses more slowly than `v2.0` on spring-damper tripod balance (`D1–D2`)**. The cause is glaring in [`mvp_full.py`](../organism/python/mvp_full.py): once `self._b6_active` turns `True`, `v3.0` **turns off `B1`'s `60 Hz` continuous MOSAIC reflex loop** (`_step_v20_b1_continuous_reflex`) and holds a piecewise-constant `g_ctx` open-loop for `0.18 s` (`11` physics ticks)! That works beautifully on a `4`-DoF wheeled mouse, but on a slippery `7`-DoF series-elastic tripod, `180 ms` open-loop latency lets micro-slips diverge before cortex responds—validating biology's exact division of labor (**`5.5 Hz` cortex commanding base setpoints atop a `60 Hz` spinal-cerebellar residual stabilizer**).

---

## Part 5 — Synthesis & Two Parallel Research Branches Ahead

`MVP-Full v3.0` proves that adding a compact `~47k`-parameter cortico-hippocampal `Block 6` directly breaks the `2+`-step uncoached wall (`Demo 04.2 No G4.5`: `0/6 → 4/6` `G4`, `89×` `1×1` relays) while staying `100%` blind, embodiment-agnostic, and continually plastic (`INV-01..07`). Just as importantly, Benchmark B + Demo 06 cleanly separate the remaining open problems into **two orthogonal research branches** to evaluate before deciding on Path 2 (analog-compatible local learning via Predictive Coding / Equilibrium Propagation):

1. **Branch 1 (`research/v3.1-b1-reflex-under-b6`) — Hierarchical `60 Hz` Spinal Reflex Stabilization Underneath `5.5 Hz` `Block 6`:**
   Keep `Block 6` commanding the slow (`5.5 Hz`) intentional setpoint $g_{\text{ctx}}$, while running a fast **`60 Hz` `B1` residual reflex stabilizer** ($\Delta g_{\text{ref}} = \alpha_{\text{ref}} \tanh(G_{\text{ref}} \psi_{\text{ref}})$ trained online by 3-factor OU / sensory-slip eligibility) underneath it—testing whether the combined cortex + spinal reflex beats *both* `v2.0` and `v3.0` on **Demo 06 (`D1–D6`, including the `D4 L2` wall)** without regressing **Demo 04.2 (`No G4.5`)**.
2. **Branch 2 (`research/v3.1-long-horizon-caching`) — Breaking the `150 s` `P2L5` & Wild-Caching Horizon:**
   Separate **organism-side temporal credit & satiety-gated inhibitory control** (satiety-modulated bite inhibition, long-horizon episodic option/subgoal value linking across `150 s` delays without breaking `G2/G3` carry) from **world-side ecological pressure** (explicitly diagnosing Demo 03's `sealed_raw = False` instant-eat trap and `Es = 0.95` painless `2.5 d` Winters via labeled ablation arms alongside canonical untouched Demo 03).

---

## Primary References

- **Dohare, S., Hernandez-Garcia, J. F., Lan, Q., Rahman, P., Mahmood, A. R., & Sutton, R. S. (2024).** Loss of plasticity in deep continual learning. *Nature*, 632, 768–774.
- **Ecoffet, A., Huizinga, J., Lehman, J., Stanley, K. O., & Clune, J. (2021).** First return, then explore (*Go-Explore*). *Nature*, 590, 580–586.
- **Ghosh, D., Gupta, A., Reddy, A., Fu, J., Devin, C., Eysenbach, B., & Levine, S. (2021).** Learning to reach goals via iterated supervised learning (*GCSL*). *International Conference on Learning Representations (ICLR)*.
- **Haarnoja, T., Zhou, A., Abbeel, P., & Levine, S. (2018).** Soft Actor-Critic: Off-policy maximum entropy deep reinforcement learning with a stochastic actor. *International Conference on Machine Learning (ICML)*.
- **Hafner, D., Pasukonis, J., Ba, J., & Lillicrap, T. (2025).** Mastering diverse control tasks through world models (*DreamerV3*). *Nature*, 640, 647–653.
- **Hansen, N., Su, H., & Wang, X. (2024).** TD-MPC2: Scalable, robust world models for continuous control. *International Conference on Learning Representations (ICLR)*.
- **Kostrikov, I., Nair, A., & Levine, S. (2022).** Offline reinforcement learning with implicit Q-learning (*IQL*). *International Conference on Learning Representations (ICLR)*.
- **Sekar, R., Rybkin, O., Daniilidis, K., Abbeel, P., Hafner, D., & Pathak, D. (2020).** Planning to explore via self-supervised world models (*Plan2Explore*). *International Conference on Machine Learning (ICML)*.
- **Tononi, G., & Cirelli, C. (2014).** Sleep and the price of plasticity: From synaptic and cellular homeostasis to memory consolidation and integration. *Neuron*, 81(1), 12–34.
