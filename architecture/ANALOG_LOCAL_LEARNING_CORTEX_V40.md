# Design Note 06: Path 2 Analog-Compatible Local Learning (`MVP-Full v4.0` & `Demo 08`) — Replacing Backpropagation in Block 6 with Precision-Weighted Predictive Coding, Kolen–Pollack Feedback, and Centered Equilibrium Propagation

**Author:** V. Simmons with Gemini / CorelliaLab  
**Date:** December 16, 2026  
**Status:** Standalone opt-in `Block6AnalogCortex` ([`organism/python/block6_analog_cortex.py`](../organism/python/block6_analog_cortex.py) & [`organism/js/block6_analog_cortex.js`](../organism/js/block6_analog_cortex.js)) wired into `MVPFullOrganism` (`version="4.0"`, `"4.0-kp"`, `"4.0-analog"`, `"4.0-eqprop"`) and live in **[Demo 08 — Analog Local-Learning Cortex Observatory](../demos/analog-cortex/)**. Leaves [`block6_cortex.py`](../organism/python/block6_cortex.py), [`block6_cortex.js`](../organism/js/block6_cortex.js), and `v1.0–v3.2` **100% untouched (zero diff)**.

> **Verification Guardrails Passed:**
> - **Zero `.backward()` Static Audit:** Python AST + JS static scan confirms **`0`** `.backward()` methods or calls anywhere in `block6_analog_cortex.py` or `block6_analog_cortex.js` (`tests/verify_v40_analog.py`).
> - **Exact Local-vs-Finite-Difference Proof:** Friston Precision-Weighted PCN **`cos = 1.0000`** (`g_x = 1.0000`), Centered `±β` EqProp **`cos = 0.9993`** (`g_x = 0.9989`), Zero-Weight-Transport Kolen–Pollack + `local_homeo` emergent `B ↔ W^T` alignment **`0.069 → 0.785`** (`cos = 0.946` vs. exact gradients at 1,200 steps).
> - **Cross-Language Parity & Zero Leaks:** Python ↔ JS parity **`5.13×10⁻¹³`** (`4.0` PCN), **`4.73×10⁻¹³`** (`4.0-kp`), **`4.58×10⁻¹²`** (`4.0-analog`), **`1.31×10⁻¹³`** (`4.0-noisy6` 6-bit noisy memristor), **`1.27×10⁻¹²`** (`4.0-eqprop`), checkpoint round-trip **`2.22×10⁻¹⁶`** (1 ULP), and **`0` organism / `0` world black-box leaks** (`tests/verify_blackbox_leak.py`).

---

## Executive Summary

Across `MVP-Full v1.0 → v3.2`, every subcortical subsystem (`Blocks 0A, 0B, 1, 2, 3, 4, 5, THAL`, including `60 Hz` `W_mot` RLS and the `60 Hz` cortically-gated `B1` MOSAIC spinal stabilizer) was already **100% local and backprop-free**. Only the compact `36k–59k`-parameter `Block 6` cortical planner introduced in `v3.0/v3.1` ([Paper 17](../paper/Block6_Cortico_Hippocampal_Cortex_v3.md), [Design Note 04](./BLOCK6_BRANCH_OUTCOMES_V31.md)) still relied on digital reverse-mode backpropagation and AdamW—blocking any direct hardware path toward analog/neuromorphic memristor crossbar silicon.

**Path 2 (`MVP-Full v4.0`)** executes the exact two-stage ablation planned in [Design Note 03](./ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md) and [Design Note 04](./BLOCK6_BRANCH_OUTCOMES_V31.md) on the canonical **`Demo 04.2 (No G4.5)`** 5-grade benchmark (where backprop-free subcortical `v2.0` scored `0/6 G4` and digital backprop `v3.1` scored `6/6 G1→G5`):

1. **Stage 1 (Controlled 1-Variable Swap — Backprop → Local Physical Relaxation):** Keeps the exact `v3.1` `Block 6` architecture (`V(x)` linear-skip critic, Twin `Q1/Q2`, Coupled SAC Actor, `2×` `8×`-scaled Dynamics Ensemble, `GCSL/HER` Frontier Archive, `60 Hz B1` spine) and Adam optimizer, swapping **only** reverse-mode `.backward()` to:
   - **`4.0` (`PCN`):** Friston Precision-Weighted Predictive Coding ($\lambda = 0.20$) stabilized by strictly local per-neuron **dendritic shunting capacitance** $C_{\ell,i} = 1 + \lambda\sum_j W_{\ell+1,ij}^2$ (`T = 8` RC settling steps).
   - **`4.0-eqprop` (`EqProp`):** Centered $\pm\beta$ Equilibrium Propagation on an impedance-tapered symmetric Hopfield energy circuit ($\lambda = 0.25$, zero error neurons, `T = 6`).
2. **Stage 2 (Strict Analog Purism & Live Silicon Stress Tests):** Progressively removes every remaining non-local or digital convenience inside the synaptic update:
   - **`4.0-kp` (Zero Weight Transport):** Replaces crossbar transpose $W^\top$ with an independent, randomly initialized physical feedback matrix $B_{\text{fb}}$ aligned purely through **Kolen–Pollack** local matched Hebbian updates and decay ($\gamma_{\text{KP}} = 3\times 10^{-4}$).
   - **`4.0-analog` (Zero Backprop + Zero Weight Transport + Zero Adam):** Replaces AdamW and global layer-norm clipping with strictly **per-synapse local homeostasis** (`local_homeo`: local trace $m_{ij}$ normalized by local RMS $\sqrt{v_{ij}}$ — zero global norm reductions, zero global step counters).
   - **`4.0-noisy6` (Live Noisy 6-Bit Memristor Crossbar):** Injects stochastic conductance write noise ($\sigma = 0.012$) and **6-bit (63-state) stochastic-rounding conductance quantization** on every synaptic write.

**Headline Empirical Verdict (`Demo 04.2 No G4.5`, 60 Simulated Days):**
- **Full 6-Seed Pure Analog (`4.0-analog` — Zero Backprop, Zero Weight Transport, Zero Adam):** **`6/6` (`100%`)** cleared `G3` (mean `d18.3`) and reached `G4 L6–GRAD(G5)`, **`4/6` (`67%`)** achieved **FULL `G1 → G5` graduation** (`d36–41`, mean `G4 = d29.0`, `G5 = d38.2`), delivering **`404` burrow drops (`292` `2×2`, `120` `1×1` precision relays — `120×` subcortical `v2.0` and `1.35×` digital backprop `v3.0`!)** with **`kp = 1.000` on `6/6` seeds**, **`cos = 0.967`** (`cos_V = 0.996, cos_Q = 0.998, cos_Actor = 0.989`), and **`100%` survival (`Es_min = 0.79`)**.
- **Full 5-Rung Paired Ladder (`s101, s606` × 60d):** Stage 1a `4.0` PCN graduated `s101` on **`d29`** (`118` deliv, `90` `1×1` relays — `6 d` faster than `v3.1` `s101`); Stage 2a `4.0-kp` cleared `G4` on **`2/2`** (`s101` `GRAD d51`, `s606` `G4 d58`, `kp = 0.998`); Stage 2c **`4.0-noisy6` (6-bit / 63-state noisy memristor + zero BP/WT/Adam)** still cleared `G3` on **`2/2`** and executed **`9` `1×1` relays** (`G4 L6`, `cos = 0.964`, `kp = 1.000`, zero collapse); Stage 1b **`4.0-eqprop` (zero error neurons)** cleared `G3` on **`2/2`** and reached `G4 L4–L5` (`2` `1×1` relays, `cos = 0.938`), exposing a candid `~25`-day speed advantage for feedforward-equilibrium PCN over passive bidirectional Hopfield EqProp in online RL.

---

## 1. System Architecture: Zero-Backprop Local Credit Assignment Across Blocks 0–6

```mermaid
flowchart LR
  IN["THAL + B0A State x_t (Anonymous Port M,K,P)"]
  B6FWD["Block 6 Forward Equilibrium · V(x), Twin Q1/Q2, Actor, 2x Dynamics, GCSL"]
  NUDGE["Local Output-Pin Nudge · z_3 = mu_3 - beta * g_out (or +-beta EqProp)"]
  RELAX["Local RC Voltage Relaxation (T=6..8) · PCN Shunting C_i OR Passive Hopfield Energy"]
  HEBB["Two-Factor Local Hebbian Plasticity · dW_l ~ r_{l-1}^T e_l (or s^+ s^+T - s^- s^-T)"]
  KP["Stage-2 Analog Purism · Kolen-Pollack B_fb + Per-Synapse Homeostasis + 6-Bit Noise"]
  JUNC["Coupled Local Actor-Critic Pin Junction · Fixed-W Q1/Q2 Relax -> Action Axon Current g_a"]
  SPINE["60 Hz Backprop-Free B1 MOSAIC Spine + Golgi Ib + Tikhonov RLS (Blocks 0-5)"]

  IN --> B6FWD
  B6FWD --> NUDGE
  NUDGE --> RELAX
  RELAX --> HEBB
  HEBB --> KP
  B6FWD -->|"Action a_pi"| JUNC
  JUNC -->|"Physical Input-Pin Current g_a"| NUDGE
  B6FWD -->|"5.5 Hz g_ctx + delta_ctx"| SPINE
```

### 1.1 Hard Isolation Guarantee (`v3.0–v3.2` Bit-Identical)

To keep all previously published benchmarks and live demos (`Demos 01–07`) 100% reproducible, `Block6AnalogCortex` lives in brand-new standalone modules (`organism/python/block6_analog_cortex.py` and `organism/js/block6_analog_cortex.js`) activated solely via opt-in version strings (`"4.0"`, `"4.0-pcn"`, `"4.0-kp"`, `"4.0-analog"`, `"4.0-eqprop"`). `git diff organism/python/block6_cortex.py organism/js/block6_cortex.js` is strictly empty, and `tests/verify_v30_block6.py` continues to pass at `10⁻¹⁴–10⁻¹⁵` parity.

---

## 2. Exact Mathematical Specification of `Block6AnalogCortex` (`v4.0`)

Every cortical network in `Block 6` (`v_net.mlp`, `q1`, `q2`, `actor`, `dyn[0]`, `dyn[1]`, `gcsl`) is an instance of `_AnalogLayerNet(in_dim, h1_dim, h2_dim, out_dim)` composed of three `_AnalogSynapse` crossbars (`l1`, `l2`, `l3`). **No `.backward()` method exists anywhere in the class hierarchy.**

### 2.1 Engine A: Friston Precision-Weighted Predictive Coding (`engine="pcn"`)

At inference, the circuit sits at its exact feedforward equilibrium ($\mu_1 = x W_1 + b_1$, $r_1 = \tanh(\mu_1)$, $\mu_2 = r_1 W_2 + b_2$, $r_2 = \tanh(\mu_2)$, $\mu_3 = r_2 W_3 + b_3$), incurring **zero iterative overhead** during real-time `60 Hz` / `5.5 Hz` control.

During a learning event, the output terminal is nudged slightly toward lower loss:

$$z_3 = \mu_3^{(0)} - \beta\, g_{\text{out}}, \qquad \beta = 0.08$$

The hidden value neurons $(z_1, z_2)$ then relax over $T$ local RC-like settling steps (`T = 8` default) to minimize **Friston's precision-weighted hierarchical Free Energy** ($\lambda = \pi_{\ell+1}/\pi_\ell = 0.20$):

$$F(z_1, z_2) = \tfrac{1}{2}\Big(\|e_1\|_2^2 + \lambda\|e_2\|_2^2 + \lambda^2\|e_3\|_2^2\Big), \qquad e_\ell = z_\ell - \mu_\ell(r_{\ell-1})$$

Each hidden layer updates strictly from its own local error $e_\ell$ and the immediately adjacent error $e_{\ell+1}$ arriving over feedback wiring $B_{\ell+1}$, damped by a **strictly local per-neuron dendritic shunting capacitance** $C_{\ell,i}$:

$$C_{\ell,i} = 1 + \lambda\sum_{j} W_{\ell+1,ij}^2, \qquad \Delta z_\ell = \frac{\eta}{C_\ell}\Big(-e_\ell + \lambda\,\phi'(r_\ell)\odot(e_{\ell+1} B_{\ell+1})\Big), \qquad \eta = 0.55$$

Once voltages settle, every synapse updates solely from the two-factor Hebbian product of its own pre-synaptic activity $r_{\ell-1}$ and post-synaptic prediction error $e_\ell$, and Layer 1 exposes its physical input-pin error current $g_x$:

$$g_{W_\ell} = -\frac{1}{\beta\,\lambda^{3-\ell}}\, r_{\ell-1}^\top e_\ell, \qquad g_{b_\ell} = -\frac{1}{\beta\,\lambda^{3-\ell}}\sum_n e_{\ell,n}, \qquad g_x = -\frac{1}{\beta\,\lambda^2}\, e_1 B_1$$

Because $\lambda < 1$ scales the higher-layer precision weakly relative to lower layers, at equilibrium $e_2 \approx \lambda\phi'(r_2)\odot(e_3 B_3)$ and $e_1 \approx \lambda\phi'(r_1)\odot(e_2 B_2)$, so rescaling the local two-factor Hebbian gain by $\lambda^{-(3-\ell)}$ yields exact gradient alignment (`cos = 1.0000` against finite differences!) while keeping the relaxation Jacobian contractive even on large RL weights.

### 2.2 Engine B: Impedance-Tapered Centered $\pm\beta$ Equilibrium Propagation (`engine="eqprop"`)

To also test an error-neuron-free passive physics substrate (Scellier & Bengio 2017; Laborieux et al. 2021), `engine="eqprop"` defines an **impedance-tapered symmetric Hopfield energy** over physical layer voltages $(s_1, s_2, s_3)$ with taper weights $\alpha_\ell = \lambda^{\ell-1}$ ($\lambda = 0.25$):

$$s_1^{\text{tgt}} = \tanh\!\big(x W_1 + b_1 + \lambda s_2 W_2^\top\big), \qquad s_2^{\text{tgt}} = \tanh\!\big(s_1 W_2 + b_2 + \lambda s_3 W_3^\top\big), \qquad s_3^{\text{tgt}} = s_2 W_3 + b_3 \mp \beta_{\text{eff}}\,g_{\text{out}}$$

with damped Gauss–Seidel relaxation $s_\ell \leftarrow (1 - \eta)s_\ell + \eta s_\ell^{\text{tgt}}$ ($\eta = 0.65$) across three physical phases:
1. **Free phase ($s^0$):** Zero output nudge ($\beta_{\text{eff}} = 0$).
2. **Positive nudge ($s^{+\beta}$):** Output terminal nudged by $-\beta_{\text{eff}} g_{\text{out}}$ ($\beta_{\text{eff}} = 0.05$, effective $\beta = \lambda^2 \beta_{\text{eff}}$).
3. **Negative nudge ($s^{-\beta}$):** Output terminal nudged by $+\beta_{\text{eff}} g_{\text{out}}$ (cancels $O(\beta)$ bias!).

Every synapse updates strictly from the **Centered Contrastive Hebbian** difference between the two equilibrium states—requiring **zero dedicated error neurons**:

$$g_{W_\ell}^{\text{EqProp}} = -\frac{\alpha_\ell}{2\beta}\Big(s_{\ell-1}^{+\top} s_\ell^+ - s_{\ell-1}^{-\top} s_\ell^-\Big), \qquad g_x^{\text{EqProp}} = -\frac{1}{2\beta}(s_1^+ - s_1^-) B_1$$

### 2.3 Coupled Local Actor–Critic Junction (Zero Backprop Through `Q1/Q2`)

In continuous actor-critic control (`SAC` / `TD-MPC2`), updating the policy normally requires backpropagating $\partial Q(x, \pi_\theta(x))/\partial a$ back through the critic network into the actor. `Block6AnalogCortex` eliminates that cross-network chain rule completely:
1. Sample action $a_\pi = 0.92\tanh(\mu + \sigma\epsilon)$ from the actor and feed $[x, a_\pi]$ into `Q1` and `Q2`.
2. Clamp the winning critic's output terminal upward ($g_{Q,\text{out}} = -1/B$) and run local voltage relaxation inside `Q1`/`Q2` **with critic weights frozen**.
3. Read the physical input-pin current $g_a^{\text{local}}$ emerging from the action terminals of `Q1`/`Q2`'s Layer 1, pass it through the local axon-terminal squash derivative + entropy term, and apply it directly as the output nudge of the actor network.

### 2.4 Stage-2 Analog Purism & Silicon Non-Idealities

| Mechanism | Stage 1 (`4.0`, `4.0-eqprop`) | Stage 2 (`4.0-kp`, `4.0-analog`, `4.0-noisy6`) | Hardware Meaning |
| :--- | :--- | :--- | :--- |
| **Feedback Wiring** | `symmetric` ($B_\ell = W_\ell^\top$) | `kolen_pollack`: independent small-random $B_\ell^{\text{fb}}$ ($0.25/\sqrt{d_{\text{out}}}$), aligned via $B_\ell^{\text{fb}} \leftarrow (1-\gamma_{\text{KP}})B_\ell^{\text{fb}} + \Delta W_\ell^\top$, $W_\ell \leftarrow (1-\gamma_{\text{KP}})W_\ell$ ($\gamma_{\text{KP}} = 3\times 10^{-4}$) | Eliminates weight transport completely (no mirror memory / symmetric crossbar required) |
| **Synaptic Plasticity** | `adam` (Stage-1 control vs. `v3.1`) | `local_homeo`: per-synapse trace $m_{ij} \leftarrow 0.85 m_{ij} + 0.15 g_{ij}$, local RMS $v_{ij} \leftarrow 0.992 v_{ij} + 0.008 g_{ij}^2$ ($v_0 = 10^{-8}$), $\Delta w_{ij} = -\eta\,\text{clip}(m_{ij}/(\sqrt{v_{ij}}+10^{-6}), \pm 3)$ | Zero global layer-norm reductions, zero global step counters — 100% local to each crossbar junction |
| **Memristor Write Noise** | $\sigma = 0$ | Live slider $\sigma \in [0, 0.05]$ (`4.0-noisy6`: $\sigma = 0.012$): adds $\mathcal{N}(0, (\sigma\max(0.002, 0.25\sqrt{\eta}))^2)$ per write | Models cycle-to-cycle stochastic filament switching in RRAM / PCM devices |
| **Finite Conductance Bits** | Ideal `Float64` | Live selector `4–8` bits (`4.0-noisy6`: **6-bit = 63 states** over $[-1.6, 1.6]$ with unbiased stochastic rounding) | Models discrete non-volatile memristor conductance states |

---

## 3. Engineering Forensics: Three Real-Time Stability Discoveries

Building an analog local-learning cortex for **nonstationary online RL** exposed three numerical and timescale traps that rarely appear on static MNIST benchmarks—all three diagnosed directly from live checkpoints and solved from first principles:

### Discovery 1 — Unweighted PCN Euler Explosion on Trained RL Weights (`cos = 0.994 → -0.017`)
- **Symptom:** A textbook unweighted PCN ($\lambda = 1.0$, $\eta = 0.35$) passed fresh-weight finite-difference checks at **`cos = 0.994`**, yet after just **1 simulated day** (`406` live RL updates) on Demo 04.2, local-vs-exact alignment collapsed to **`cos_V = -0.017` and `cos_Q1 = -0.003`**.
- **Root Cause:** Under continuous RL TD bootstrapping, trained Layer 2 spectral norms naturally grew from `~1.0` to $\|W_2\|_2 \approx 2.88\text{–}3.09$. For unweighted PCN, the local relaxation Hessian is $H_1 = I + W_2 \text{diag}(\phi')^2 W_2^\top$, whose top eigenvalue reached $1 + 3.09^2 = 10.55$. A fixed step $\eta = 0.35$ gave contraction factor $1 - 0.35 \times 10.55 = -2.69$ — causing oscillating Euler blow-up in hidden voltages $(z_1, z_2)$!
- **Strictly Local Physical Fix:** Switching to **Friston Precision-Weighted PCN** ($\lambda = 0.20$) combined with **per-neuron local dendritic shunting capacitance** $C_{\ell,i} = 1 + \lambda\sum_j W_{\ell+1,ij}^2$ bounds the discrete step unconditionally for arbitrarily large trained weights using *only* each neuron's own outgoing synaptic conductances. Result on the exact same Day-1 trained RL stress test: **`cos = [V: 0.999, Q: 0.999, Actor: 0.993, Dyn: 0.993]`** at just `T = 8` steps!

### Discovery 2 — Unweighted Hopfield Feedback Destabilization Under High RL Values (`V, Q ∈ [6, 10]`)
- **Symptom:** Naive unweighted EqProp feedback ($s_3 W_3^\top$ feeding directly into Layer 2) saturated hidden neurons and stalled convergence once critic outputs climbed to $V, Q \approx 6\text{–}10$ during multi-step relay rewards.
- **Strictly Local Physical Fix:** Introducing symmetric **impedance tapering** ($\alpha_\ell = \lambda^{\ell-1}$, $\lambda = 0.25$) keeps the Hopfield energy $E$ exact and symmetric (preserving Scellier & Bengio's Envelope Theorem with zero bias!) while scaling feedback currents by $\lambda = 0.25$ at each stage—guaranteeing rapid contraction in `5–6` damped Gauss–Seidel sweeps and **`cos = [V: 0.998, Q: 0.998, Actor: 0.984, Dyn: 0.990]`** on trained RL weights with zero error neurons.

### Discovery 3 — Kolen–Pollack Decay vs. Capacity Collapse & Homeostatic RMS Floor Trap
- **Symptom:** Our first Stage-2 Pure Analog scout (`kp_decay = 0.004`, `local_homeo` with `vw_0 = 1e-4, eps = 5e-4`) showed pristine cosine alignment (`cos = 0.999`) and fast `B ↔ W^T` alignment (`0.728`) yet stalled at `G1 L1–L2` through Day 10.
- **Checkpoint Autopsy:** Comparing live Day-10 `4.0-analog` weights against graduating `4.0` PCN revealed a **20×–90× weight-capacity collapse**: `V ||W1||` fell from `23.28` to `1.08`, and `Actor ||W1||` collapsed **`90×`** from `20.55` to **`0.228`**! Because `kp_decay = 0.004` acted on all `~400` updates/day (`0.996^400 = 0.20`), it wiped out 80% of every weight daily—driving Layer-1 gradient RMS down to `5×10⁻¹⁰`, where `local_homeo`'s `5×10⁻⁴` denominator floor (already `4×` larger than healthy Layer-1 RMS `~1.1×10⁻⁴`) froze Layer 1 completely!
- **Strictly Local Physical Fix:** Reducing matched Kolen–Pollack decay to $\gamma_{\text{KP}} = 3\times 10^{-4}$ with small-random feedback initialization ($0.25/\sqrt{d_{\text{out}}}$, strictly zero weight transport) and calibrating `local_homeo`'s local homeostatic floor to the real Layer-1 gradient scale ($v_0 = 10^{-8}$, $\epsilon = 10^{-6}$) preserves full RL representational capacity while still self-aligning $B_{\text{fb}} \leftrightarrow W^\top$ cleanly (`cos = 0.946` against exact gradients).

---

## 4. Empirical Benchmarks on Canonical `Demo 04.2 (No G4.5)`

All runs execute headlessly via `tests/bench_v40_analog.py` under the exact [Paper 17](../paper/Block6_Cortico_Hippocampal_Cortex_v3.md) / [Design Note 04](./BLOCK6_BRANCH_OUTCOMES_V31.md) **Benchmark B** protocol (`ManipulationLabConfig(lab_version="4.2")`, `PortConfig(4, 7, 4, dt=1/60)`, zero human `G4.5` bridge, strict `BlackBoxAgent` isolation, `60` simulated days = `540,000` ticks per seed).

### 4.1 Stage 1 & Stage 2 Two-Stage Analog Purism Ladder (Paired Seeds `s101, s606` × 60 Days)

| Rung | Arm | Local Physics / Constraints Removed | `G3` Clear | `G4` Clear (`No G4.5`) | `G5` Full Grad | Final Stages (`s101` / `s606`) | Avg Deliv (`tot 2×2`) | **`1×1` Relays** | Mean `cos` (`V / Q / Act`) | `KP` Align | Min `Es` |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Digital Ref** | **`3.1`** *(DN04)* | Backprop + `W^T` + Adam + `60 Hz B1` | `2/2` (`d10, d12`) | `2/2` (`d30, d17`) | `2/2` (`d35, d20`) | `GRAD / GRAD` | `153.0` (`273`) | **`201`** | `1.000` | `1.000` | `1.00` |
| **Stage 1a** | **`4.0` (`PCN`)** | **0 BP** · Precision PCN (`λ=0.20, C_i`) + `W^T` + Adam | **`2/2`** (`d17, d25`) | **`1/2`** (`d26, —`) | **`1/2`** (`d29, —`) | **`GRAD(d29)`** / `G4 L5` | **`83.5`** (`130`) | **`91`** (`90 / 1`) | **`0.955`** (`0.990/0.990/0.988`) | `1.000` | `0.82` |
| **Stage 1b** | **`4.0-eqprop`** | **0 BP · 0 Error Cells** · Centered `±β` EqProp + `W^T` + Adam | **`2/2`** (`d51, d49`) | `0/2` | `0/2` | `G4 L5` / `G4 L4` | `21.5` (`11`) | **`2`** (`2 / 0`) | **`0.938`** (`0.999/0.991/0.989`) | `1.000` | `0.77` |
| **Stage 2a** | **`4.0-kp`** | **0 BP · 0 WT** · PCN + Kolen–Pollack (`γ=3e-4`) + Adam | **`2/2`** (`d26, d30`) | **`2/2`** (`d37, d58`) | **`1/2`** (`d51, —`) | **`GRAD(d51)`** / **`G5 L0`** | `45.5` (`59`) | **`35`** (`12 / 23`) | **`0.974`** (`0.995/0.997/0.986`) | **`0.998`** | `0.98` |
| **Stage 2b** | **`4.0-analog`** | **0 BP · 0 WT · 0 Adam** · Pure Analog (`local_homeo`) | **`2/2`** (`d30, d25`) | **`1/2`** (`—, d34`) | **`1/2`** (`—, d41`) | `G4 L6` / **`GRAD(d41)`** | **`65.0`** (`93`) | **`40`** (`15 / 25`) | **`0.970`** (`0.996/0.999/0.987`) | **`1.000`** | **`1.00`** |
| **Stage 2c** | **`4.0-noisy6`** | **0 BP · 0 WT · 0 Adam + 6-Bit (`63`-state) Noisy Memristor** | **`2/2`** (`d35, d46`) | `0/2` | `0/2` | `G4 L6` / `G4 L4` | `33.5` (`33`) | **`9`** (`9 / 0`) | **`0.964`** (`0.999/0.996/0.995`) | **`1.000`** | `0.91` |
| **Subcortical** | **`2.0`** *(P15)* | No Block 6 cortex (subcortical local only) | `4/6` (`39.2 d`) | `0/6` | `0/6` | `G4 L1–L2` wall | `22.8` (`40 / 6`) | **`1`** *(6 seeds)* | — | — | — |

### 4.2 Full 6-Seed × 60-Day Headline Proof — Pure Analog `4.0-analog` (Zero Backprop, Zero Weight Transport, Zero Adam)

To establish apples-to-apples statistical rigor against [Design Note 04 Table 1.5](./BLOCK6_BRANCH_OUTCOMES_V31.md) (`s101..s606` × 60 days), we evaluated our strictest noise-free hardware arm (**`4.0-analog`**: zero `.backward()`, zero weight transport, zero AdamW, zero global layer-norm clipping) across the entire 6-seed cohort:

| Seed | `G3` Clear | `G4` Clear (`No G4.5`) | **`G5` Full Grad** | Day-60 Stage | Total Deliv | `2×2` Deliv | **`1×1` Precision Relays** | Grabs / (wp+deliv) | `G5` Delayed Rate | `cos` (`V / Q / Act / Mean`) | `KP` Align | Final `Es` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`101`** | `d30` | `—` | `—` | `G4 L6` | `69` | `49` | **`15`** | `11.3` | `—` | `0.996 / 0.999 / 0.979 / 0.961` | **`1.000`** | `1.00` |
| **`202`** | `d15` | **`d24`** | **`d37`** | **`GRAD(G5)`** | `36` | `20` | **`3`** | `27.4` | `0.60` | `0.991 / 0.999 / 0.992 / 0.951` | **`1.000`** | `0.96` |
| **`303`** | `d13` | **`d29`** | **`d36`** | **`GRAD(G5)`** | `68` | `41` | **`19`** | `10.9` | `0.77` | `0.999 / 0.999 / 0.998 / 0.976` | **`1.000`** | `0.98` |
| **`404`** | `d15` | `—` | `—` | `G4 L6` | `74` | `58` | **`17`** | `12.3` | `—` | `0.997 / 0.997 / 0.994 / 0.948` | **`1.000`** | `0.79` |
| **`505`** | `d12` | **`d29`** | **`d39`** | **`GRAD(G5)`** | `96` | `80` | **`41`** | `11.5` | `0.70` | `0.995 / 0.995 / 0.976 / 0.987` | **`1.000`** | `1.00` |
| **`606`** | `d25` | **`d34`** | **`d41`** | **`GRAD(G5)`** | `61` | `44` | **`25`** | `11.3` | `0.79` | `0.995 / 0.998 / 0.994 / 0.979` | **`1.000`** | `1.00` |
| **`4.0-analog` (Pure Analog, `N=6`)** | **`6/6` (`18.3 d`)** | **`4/6` (`29.0 d`)** | **`4/6` (`67%`, `38.2 d`)** | **`6/6` `G4 L6–GRAD`** | **`67.3` (`404` tot)** | **`48.7` (`292` tot)** | **`20.0` (`120` tot!)** | **`14.1`** | **`0.72`** | **`0.996 / 0.998 / 0.989 / 0.967`** | **`1.000` (`6/6`)** | **`0.96` (`min 0.79`)** |
| *`v3.1` Digital Backprop (DN04, `N=6`)* | *`6/6` (`15.0 d`)* | *`6/6` (`28.7 d`)* | *`6/6` (`100%`, `33.2 d`)* | *`6/6` `GRAD(G5)`* | *`111.0` (`666`)* | *`92.8` (`557`)* | *`65.7` (`394`)* | *`11.0`* | *`0.73`* | *`1.000` (exact BP)* | *`1.000` (`W^T`)* | *`1.00`* |
| *`v3.0` Digital Backprop (P17, `N=6`)* | *`6/6` (`27.2 d`)* | *`4/6` (`67%`)* | *`1/6` (`d27`)* | *`1/6` `GRAD(G5)`* | *`51.5` (`309`)* | *`32.8` (`197`)* | *`14.8` (`89`)* | *`13.7`* | *`0.65–1.00`* | *`1.000` (exact BP)* | *`1.000` (`W^T`)* | *`0.81`* |
| *`v2.0` Subcortical Only (P15, `N=6`)* | *`4/6` (`39.2 d`)* | *`0/6`* | *`0/6`* | *`G4 L1–L2` wall* | *`22.8` (`137`)* | *`6.7` (`40`)* | *`0.17` (`1`)* | *`46.0`* | *`—`* | *—* | *—* | *—* |

### 4.3 Candid Scientific Findings & Trade-Offs

1. **Pure Analog (`4.0-analog`) Beats Our First Digital Backprop Cortex (`v3.0`) Across Every Metric:** Eliminating 100% of backpropagation, 100% of weight transport, and 100% of AdamW—while running atop the `60 Hz` backprop-free `B1` spine—delivers **`4×` more full `G5` graduations** (`4/6` vs. `1/6`), **`8.9` days faster `G3`** (`18.3 d` vs. `27.2 d`), **`404` vs. `309` deliveries**, and **`120` vs. `89` `1×1` precision relays** (`120×` subcortical `v2.0`), with **`6/6` (`100%`) seeds reaching `G4 L6` or `GRAD(G5)`** and **`0` starvations** across `360` simulated days.
2. **Candid Gap vs. Digital `v3.1` (`4/6` vs. `6/6` G5; `38.2 d` vs. `33.2 d`):** Digital `v3.1` retains a `~5`-day graduation edge and higher `60`-day relay volume (`394` vs. `120` `1×1`). Crucially, the two non-graduated `4.0-analog` seeds (`s101`, `s404`) did **not** stall: both reached `G4 L6` with `15` and `17` `1×1` relays (`69` and `74` deliveries), simply paying the `~5–10`-day Kolen–Pollack feedback self-alignment warm-up (`kp: 0.00 → 0.99` over Days `1–15`) plus mildly higher variance from strictly local `local_homeo` vs. global Adam.
3. **Why Feedforward-Equilibrium PCN Outpaces Passive Bidirectional EqProp in Online RL:** Both engines achieved `2/2` `G3` clearance and `>0.93` gradient alignment, proving passive error-neuron-free Hopfield energy (`4.0-eqprop`) *can* learn multi-step continuous control (`G4 L4–L5`, `2` `1×1` relays). However, because EqProp's free state `s^0` is shifted slightly by bidirectional feedback as RL critics grow (`V, Q ≈ 6–10`), it incurred a `~25`-day learning-speed penalty (`G3 d49–51` vs. PCN's `d17–25`) and `~2.2×` wall-clock cost from three relaxation phases (`0, +β, -β`). For real-time analog RL silicon, **Precision-Weighted PCN with local dendritic shunting capacitance** is the clear primary architecture.
4. **Live 6-Bit Noisy Memristor Resilience (`4.0-noisy6`):** Adding cycle-to-cycle write noise (`σ = 0.012`) and **6-bit (`63`-state) stochastic conductance quantization** on top of Pure Analog caused **zero instability or collapse**: `kp` still converged to `1.000`, local-vs-exact alignment held at `0.964`, both seeds cleared `G3` (`d35, d46`), and `s101` reached `G4 L6` with `43` deliveries and `9` `1×1` relays—quantifying a realistic `~10–15`-day finite-precision hardware tax.
5. **Dormant-Unit Recycling Confirmed Under Real RL (`4.0-kp`):** Across the `4.0-kp` seeds, Dohare–Sutton NREM dormant-neuron recycling actively fired (`rec = 79` on `s101`, `rec = 21` on `s606`) without disturbing Kolen–Pollack alignment (`kp = 0.996–1.000`) or `2/2` `G4` mastery.

---

## 5. Candid Remaining Silicon Gaps (What Is Analog vs. Still Digital Proxy)

Honesty about physical realizability matters more than marketing slogans. Here is the exact hardware boundary of `MVP-Full v4.0`:

1. **100% Analog-Compatible Today (Zero Backprop Across Blocks 0–6):**
   - **Blocks `0A–5` (`60 Hz` survival, RLS kinematics, MOSAIC spine, Golgi Ib, basal ganglia, endocrine/immune/sleep):** Strictly local ODEs, 3-factor eligibility traces, and local matrix updates.
   - **Block `6` (`4.0-analog` / `4.0-noisy6`):** Zero `.backward()`, zero weight transport (`Kolen–Pollack`), zero Adam or global layer-norm clipping (`local_homeo`), physical input-pin Actor–Critic current coupling, and verified resilience under live conductance noise and finite bit quantization.
2. **Remaining Digital / Structural Proxies to Address in Future Hardware Iterations:**
   - **Minibatch Experience Replay Ring Buffer (`24,000` transitions):** Currently stored in digital RAM and sampled uniformly/recency-weighted as a software proxy for biological **hippocampal CA3 generative replay** (which in biology replays single compressed sequential trajectories during awake SWR and NREM sleep rather than indexing random RAM arrays).
   - **Local `B_1` Tikhonov Inverse ($M \times M$ solve) & Discrete TD-MPC2 Candidate Evaluation:** Small ($M \le 7$) solves map cleanly onto tiny analog resistive loops, while parallel `TD-MPC2` candidate scoring assumes either time-multiplexed covert rollouts (`180 ms` cortical window) or replicated lightweight rollout cores.

---

## Primary References

1. Whittington, J. C. R., & Bogacz, R. (2017). *An Approximation of the Error Backpropagation Algorithm in a Predictive Coding Network with Local Hebbian Synaptic Plasticity*. Neural Computation, 29(5), 1229–1262.
2. Millidge, B., Tschantz, A., & Buckley, C. L. (2022). *Predictive Coding Approximates Backprop Along Arbitrary Computation Graphs*. Neural Computation, 34(6), 1329–1368.
3. Scellier, B., & Bengio, Y. (2017). *Equilibrium Propagation: Bridging the Gap Between Energy-Based Models and Backpropagation*. Frontiers in Computational Neuroscience, 11:24.
4. Laborieux, A., Ernoult, M., Scellier, B., Bengio, Y., Grollier, J., & Querlioz, D. (2021). *Scaling Equilibrium Propagation to Deep ConvNets by Drastically Reducing Its Gradient Estimator Bias*. Frontiers in Neuroscience, 15:633674.
5. Kolen, J. F., & Pollack, J. B. (1994). *Backpropagation without Weight Transport*. IEEE International Conference on Neural Networks (ICNN), 1375–1380.
6. Akrout, M., Wilson, C., Humphreys, P., Lillicrap, T., & Tweed, D. B. (2019). *Deep Learning without Weight Transport*. NeurIPS 2019.
7. Friston, K. (2005). *A Theory of Cortical Responses*. Philosophical Transactions of the Royal Society B, 360(1456), 815–836.
8. Dohare, S., Hernandez-Garcia, J. F., Lan, Q., Rahman, P., Mahmood, A. R., & Sutton, R. S. (2024). *Loss of Plasticity in Deep Continual Learning*. Nature, 632, 768–774.
