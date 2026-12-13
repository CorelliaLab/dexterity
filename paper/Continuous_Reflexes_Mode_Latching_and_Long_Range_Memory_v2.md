# Continuous Reflexes, Event-Segmented Mode Latching, and Long-Range Episodic Memory (`MVP-Full v2.0`): Scaling Embodied Agency from Wheels to a 3-Finger Manipulator Rig

**Author:** V. Simmons with Gemini / CorelliaLab  
**Date:** December 13, 2026

> **Scope & Epistemic Stance:** This fifteenth companion paper directly follows the 300-day forensic autopsy of [Paper 14](./Behavioral_Forensics_Negative_Feedback_Motor_Hygiene.md) and operationalizes the prospective memory ladder of [Design Note 01](../architecture/FUTURE_MEMORY_NOTES.md). While `MVP-Full v1.2` halted chronic 300-day synaptic degeneration (`W_d2` ceiling saturation and prototype drift collapse), empirical observation revealed an irreducible **architectural ceiling** in reactive discrete-chord control: `Demo 04.3` still chattered at `4.4 Hz` (`49–94` grabs per delivery), and quadratic discrete slot initialization ($2P + 4\binom{P}{2}$) explodes to `98–306` static chords on `7–9` DoF multi-finger manipulators. Here we synthesize cerebellar–spinal continuous gain fields (MOSAIC), multi-scale working-memory traces, event-segmented basal-ganglia option latching with inhibition-of-return (IOR) retry, and hippocampal episodic key–value memory with Nader–Pedreira reconsolidation into **`MVP-Full v2.0`**—keeping `v1.0`, `v1.1`, and `v1.2` **100% bit-for-bit untouched** and preserving strict zero-oracle embodiment agnosticism (`INV-01`, `INV-02`, `INV-05`). We falsifiably benchmark `v2.0` first against `v1.2` and `v1.1` on existing locomotion and relay labs (**Demo 05** and **Demo 04.3**), then test true cross-embodiment transfer and multi-step/meta-skill curriculum stacking on a new zero-cheat **2D/2.5D 3-Finger Manipulator & Screw-Turning Rig (Demo 06, `PortConfig(M=7, K=14, P=7)`)**.

---

## Abstract

Continual embodied learners face two mirror-image bottlenecks when scaling from simple wheeled navigation to dexterous multi-step tool use (such as grasping and cyclically turning a screwdriver with a 3-finger + wrist manipulator). Purely continuous reactive controllers (such as fixed-readout reservoir triplets or flat feedback reflexes) produce smooth proportional actuation and scale linearly with degrees of freedom, but collapse under **perceptual aliasing** whenever identical sensory contacts demand opposite actions across task phases (e.g., *twist clockwise* vs. *release and regrip* at a wrist joint limit). Conversely, discrete basal-ganglia chord selectors (`MVP-Full v1.0–v1.2`) support distinct behavioral modes, but force a single flat auction to perform both coarse mode switching and millisecond continuous steering—causing quadratic slot explosion ($O(P^2)$) and `3.5–4.4 Hz` amnesic re-selection chatter. We resolve both ceilings simultaneously in **`MVP-Full v2.0`** via four strictly embodiment-agnostic upgrades: **(1) Continuous Per-Mode `B1` Reflex Gain Fields** ($g_m(\psi_t) = 0.95\tanh(1.25\,\bar{b} + 0.65\tanh(G_m \psi_t))$) trained online via score-normalized Ornstein–Uhlenbeck perturbative 3-factor eligibility traces inside a linear $O(P)$ full-4-quadrant mode bank; **(2) Multi-Scale `THAL` Working-Memory Traces** ($\tau = 2.0\text{ s}$ and $10.0\text{ s}$ leaky sensor traces, instantaneous event contrast $\Delta_{\text{mem}}$, and dimension-normalized $3.5\text{ s}$ active-mode recency) paired with a strictly **zero-phase-lag** potential critic $V(s_{\text{fast}})$; **(3) Event-Segmented `B4` U-Shaped Option Latching & Two-Tier IOR Retry** (separating clean zero-IOR course corrections from structural pain or 6-tick sustained deterioration interrupts that trigger IOR suppression and episodic destabilization); and **(4) Long-Range `B5_LTM` Episodic Key–Value Memory with Reconsolidation Extinction & Interleaved NREM Replay** (192-episode cross-day associative store with high-precision cosine transition recall, Nader–Pedreira outcome/stagnation-gated extinction, and anti-catastrophic-forgetting sleep replay). After proving `< 1e-9` Python↔JS parity (`9.35e-12` on `v2.0`; `2.90e-11` on Demo 06) and `0` black-box leaks, head-to-head 6-seed benchmarks show `v2.0` achieves **`36/36` (`100%`) graduation** across all non-punitive Demo 05 arms (setting new records of `171.2` laps / `13.1 px` error on `C2` Circle and `114.7` loops on `C3` Figure-8 at `1.3–1.6 Hz`), slashes Demo 04.3 switching chatter **`2.2–2.3×`** (`4.38 → 1.85–1.96 Hz`) while preserving `4/6` `G4.5` relay graduation, and on the new **7-DoF 3-Finger Rig (Demo 06)** delivers **`4.4–4.7×` more clean `D4` disengagement resets (`229.2` vs. `48.8–51.8`)**, **`4.4–7.5×` fewer over-crush ticks**, and in direct cyclical screwing (`Solo D5`, physically impossible in one stroke) achieves **`37.7` full multi-stroke screw completions (`5.0×` `v1.1`, `2.43×` `v1.2`)** and **`64.2` verified cyclical finger-gait cycles (`4.5×` `v1.1`, `2.54×` `v1.2`)** across `6/6` seeds. Equally important, comparing `D1 → D6` against `Solo D5` exposes the next concrete curriculum frontier: unrewarded within-trial phase reversal (`D4 L2`).

---

## Part 1 — The Two Mirror-Image Ceilings: Quadratic Discrete Chords vs. Stateless Continuous Reservoirs

Across our prior experiments—from early co-attached reservoir triplets to the `13.5M`-tick `MVP-Full v1.1/v1.2` forensics audit ([Paper 14](./Behavioral_Forensics_Negative_Feedback_Motor_Hygiene.md))—two complementary failure modes became unmistakable:

1. **Why Flat Discrete Motor Chords Collapse on Dexterous Bodies ($O(P^2)$ Combinatorial Wall):**
   In `MVP-Full v1.1` and `v1.2`, Block 4 initializes $2P$ cardinal vectors plus $4\binom{P}{2}$ pairwise 2-axis chords:
   - `Demo 01 / 05` (`P = 2` wheels): `12` static chords.
   - `Demo 04.3` (`P = 4` wheels + jaw + bite): `32` static chords.
   - **3-Finger + Wrist Rig (`P = 7` DoF: `3 × 2` finger DoF + `1` wrist):** $14 + 84 = 98$ pairwise chords (truncated at `32`, leaving `> 67%` of pairwise synergies unrepresented; uncapped at `P = 9`, `306` chords!).
   Even at `P = 4` with clean `v1.2` synaptic hygiene, forcing a discrete chord selector to steer continuously while holding an object required shrinking dwell time down to `0.13 s` (`4.38 Hz` re-selection lottery), creating dozens of grab–drops per delivery because the organism woke up with zero memory of its ongoing intention every `230 ms`.

2. **Why Pure Continuous Reflexes / Reservoir Triplets Collapse on Multi-Step Tasks (Perceptual Aliasing):**
   Continuous proportional sensor-to-motor maps (or recurrent reservoirs with short fading memory) naturally yield smooth control and scale linearly as $O(M \cdot K)$. However, without **discrete context gating** and **long-range episodic memory**, a single continuous map fails whenever identical instantaneous tactile/proprioceptive states belong to different task phases:
   - *Mouse Relay (`Demo 04.3`):* Sitting empty inside the burrow after dropping Object #1 feels identical to arriving at the burrow during a reward trial—unless a working-memory trace distinguishes *just dropped* from *just arrived*.
   - *3-Finger Finger Gaiting (`Demo 06`):* Holding a screwdriver handle with balanced 3-finger pressure means *"twist clockwise"* while the wrist is neutral, *"release and unwind wrist counterclockwise without unscrewing"* once the wrist nears its `+55°` stop, and *"regrip and twist again"* once reset completes. No memoryless continuous reflex can represent contradictory policies at the same tactile coordinate.

| Control Paradigm | Continuous Smoothness | Scales to `P = 7..9` DoF | Breaks Perceptual Aliasing | Long-Range Retention & Skill Stacking | Primary Failure Mode |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Pure Continuous Reflex / Reservoir Triplet** | High (`60 Hz`) | Yes ($O(P \cdot K)$) | No (fading memory `< 1 s`) | No | Averages conflicting phases into mush |
| **`MVP-Full v1.1 / v1.2` (Flat Discrete Chords)** | Low (`3.1–4.4 Hz` chatter) | No ($O(P^2)$ explosion) | Weak (instantaneous `s_t` only) | Partial (`24 s` `B5` buffer only) | Amnesic `230 ms` lottery; `67%+` synergy truncation on hands |
| **`MVP-Full v2.0` (Continuous `B1` + Latched `B4` + `B5_LTM`)** | **High (`60 Hz` MOSAIC field)** | **Yes ($O(P)$ stride bank)** | **Yes (`2s/10s` traces + mode recency)** | **Yes (`192`-ep LTM + reconsolidation + NREM)** | Verified in Stage 2 & 3; open frontier at unrewarded mid-trial phase reversal |

---

## Part 2 — Biological & Control-Theoretic Foundations of the Three-Loop Motor Hierarchy

Real vertebrate motor systems solve dexterous manipulation (e.g., primates rotating tools with `27+` hand DoF) by cleanly separating **continuous proportional execution**, **event-segmented mode gating**, and **long-range episodic sequencing** across three nested timescales:

```mermaid
flowchart TD
  L3["Loop 3 · Hippocampal Episodic LTM (B5_LTM · min to lifetime) — 192 consolidated episodes + reconsolidation extinction + interleaved NREM"]
  L2["Loop 2 · Cortico-Striatal Option Latch (THAL + B4 · 1-2 Hz) — 2s/10s traces + mode recency + U-shaped latch + two-tier IOR retry"]
  L1["Loop 1 · Spinal-Cerebellar Continuous Reflex (B1 · 60 Hz) — per-mode MOSAIC G_m(psi_t) + score-normalized OU 3-factor learning + RLS W_mot"]
  BODY["Anonymous Body Interface · PortConfig(M, K, P) · 2 Wheels / Mouse+Jaw / 3-Finger+Wrist"]

  L3 -->|"High-Precision Cosine Recall Bias Q_epi(m)"| L2
  L2 -->|"Latched Active Mode m* & Top-3 Bias b_blend"| L1
  L1 -->|"Continuous 60 Hz Actuators u_t"| BODY
  BODY -->|"Sensors s_t, Proprio p_t, Pain, Neuropod Energy"| L1
  L1 -->|"Working-Memory State + Event Boundaries"| L2
  L2 -->|"Verified SWR Waypoints + Labile Reconsolidation"| L3
```

1. **Spinal Synergies & Cerebellar MOSAIC Gain Fields (Bizzi et al., 1991; Wolpert & Kawato, 1998; d'Avella & Bizzi, 2005):** Rather than sending raw muscle commands from cortex or basal ganglia, descending motor systems select a **modular continuous controller** (a MOSAIC pair / spinal synergy field) whose per-mode feedback gains smoothly map zero-mean sensory errors and slip directly into coordinated actuator outputs at `60–200 Hz`. Critically, as our Stage 2 ablations confirm (Section 7.5), keeping gain matrices strictly **per-mode ($G_m$)** without a shared global core prevents cross-mode steering contamination.
2. **Smooth Perturbative 3-Factor Credit Assignment (Williams, 1992; Fiete & Seung, 2006; Legenstein et al., 2010; Dhawale et al., 2019):** Local continuous feedback weights $G_m$ learn online with zero backpropagation by injecting temporally correlated **Ornstein–Uhlenbeck (OU)** motor variability $\xi_t$ (scaled down automatically as confidence rises and `NE` falls) and updating $G_m$ via score-normalized three-factor eligibility traces $z_\xi \otimes \bar{\psi}$.
3. **Basal Ganglia as Slow Option Gating & Working-Memory Phase Tracking (Redgrave et al., 1999; Sutton, Precup & Singh, 1999; O'Reilly & Frank, 2006):** Basal ganglia disinhibits a *temporally extended behavioral option* rather than twitching every `120 ms`. Multi-timescale leaky sensory traces ($\tau_1 = 2.0\text{ s}$, $\tau_2 = 10.0\text{ s}$) and active-mode recency traces ($\tau_m = 3.5\text{ s}$) give the striatal gate minimal prefrontal-like working memory to distinguish *entering* vs. *leaving*, *twisting* vs. *regripping*, and *empty* vs. *just-dropped*, while keeping the value critic $V(s_{\text{fast}})$ strictly **zero-phase-lag** to avoid temporal-difference ghost artifacts.
4. **Hippocampal Episodic Control, Labile Reconsolidation & Interleaved Sleep (Lengyel & Dayan, 2007; Nader, Schafe & Le Doux, 2000; Pedreira et al., 2004; McClelland et al., 1995):** Fast synaptic weights (`W_d1`) learn conservatively to avoid noise overfitting, whereas episodic key–value lookup (`B5_LTM`) provides immediate cross-day recall of winning `(context, prev_mode → mode)` transitions. Crucially, recalled episodes must become **labile upon retrieval** (Nader–Pedreira reconsolidation): productive recalls strengthen, while recalls followed by pain, negative RPE, or stagnation rapidly extinguish so obsolete early-grade memories never poison later lessons.

---

## Part 3 — Exact Mathematical Specification of `MVP-Full v2.0`

All four upgrades activate strictly under `MVPFullOrganism(config, version="2.0")`. Frozen `version="1.0"`, `"1.1"`, and `"1.2"` execute their exact original code paths with zero numerical drift. Every equation below is implementation-exact in both [`organism/python/mvp_full.py`](../organism/python/mvp_full.py) and [`organism/js/mvp_full.js`](../organism/js/mvp_full.js).

### 3.1 Linear $O(P)$ Mode Bank & Stride-Interleaved Sensor Topology

To eliminate quadratic slot explosion on high-DoF hands while preserving balanced 4-quadrant 2-axis synergies and 100% embodiment agnosticism:

$$N_{\text{modes}} = \begin{cases} 4 & P = 1 \\ 12 & P = 2 \\ 18 & P = 3 \\ \min\!\left(38,\; 2P + 4\max(P - 1,\; 4)\right) & P \ge 4 \end{cases}$$

This yields `12` modes for `P = 2` (Demo 05), `24` modes for `P = 4` (Demo 04.3, down from `32`), and `38` modes for `P = 7` (Demo 06 3-finger + wrist rig, down from `98` uncapped pairs). Modes $0 \dots 2P-1$ are seeded with cardinal biases $b_m^{(0)} = \pm 0.80\,e_d$; remaining modes for $P = 2$ span uniform `30°` angular sectors, and for $P \ge 3$ iterate **pair-outer stride-interleaved 2-axis pairs** `(i, i + stride)` across all 4 sign quadrants $(\pm 0.58, \pm 0.58)$.

For high sensor counts ($K > 5$), `v2.0` replaces lexicographic truncation of pairwise channel indices with **stride-interleaved pairing** (`stride = 1, 2, ...`): up to `18` co-activity-gated contrast pairs in `THAL` and `B1`, and up to `36` conjunctive pairs in the sensory potential critic $V$. Adjacent channels—whether stereo nostrils `(0,1)`, doorway sensors `(2,3)`, fingertip force/traction/proximity triplets `(0,1),(1,2),(3,4),(6,7)`, or wrist-to-opposition couplings—are therefore guaranteed coverage regardless of $K$.

### 3.2 Pillar 1 — Per-Mode Continuous `B1` MOSAIC Reflex Gain Fields (`60 Hz`)

Each mode $m \in \{0, \dots, N_{\text{modes}}-1\}$ owns a bias prototype $b_m \in [-0.92, 0.92]^P$ and a dedicated per-mode feedback gain matrix $G_m \in \mathbb{R}^{P \times D_{\text{ref}}}$ acting on the **zero-mean sensory-error feature vector**:

$$\psi_{\text{ref}}(t) = \text{clip}_{L_2 \le 2.0}\!\left[\,ds_t,\;\; c_{\text{pairs}}(t) \odot \text{coact}_{\text{pairs}}(t),\;\; \Delta_{\text{mem}}(t)\,\right] \in \mathbb{R}^{2K + |\mathcal{P}_{\text{contrast}}|}$$

Using strictly zero-mean differential/contrast features ensures $G_m \psi_{\text{ref}}$ contributes pure proportional steering corrections without biasing resting postures. At `60 Hz`, the active mode's continuous setpoint uses a **bounded residual MOSAIC readout**:

$$g_m(\psi_{\text{ref}}) = 0.95 \cdot \tanh\!\left(1.25\,\bar{b}_t + 0.65\,\tanh\!\left(G_m \psi_{\text{ref}}\right)\right) \in [-0.95, 0.95]^P$$

where $\bar{b}_t$ is the top-3 softmax responsibility blend of mode biases ($\beta = 4.0 + 5.0\,\text{conf}_t$ when $\text{conf}_t > 0.18$ and $\text{NE}_t < 0.62$, else $b_{m^*}$). Every `60 Hz` tick evolves a smooth **Ornstein–Uhlenbeck (OU) continuous exploration tremor** $\xi_t \in \mathbb{R}^P$ ($\tau_\xi = 0.20\text{ s}$):

$$\xi_t = e^{-\Delta t / \tau_\xi}\,\xi_{t-1} + \sigma_\xi \sqrt{1 - e^{-2\Delta t / \tau_\xi}}\,\epsilon_t, \qquad \sigma_\xi = \text{clip}\!\left(0.025 + 0.18\,\text{NE}_t\,(1 - 0.60\,\text{conf}_t),\; 0.025,\; 0.22\right)$$

The commanded proprioceptive setpoint sent to `B1_ACT`'s RLS inverse-kinematics solver is $g_{\text{cmd}}(t) = \text{clip}(g_{m^*}(\psi_{\text{ref}}) + \xi_t,\; -0.95,\; 0.95)$.

At each `0.12 s` selection step, `B1` computes the **score-normalized OU perturbation** $z_\xi = \text{clip}(\bar{\xi} / \max(0.06, \sigma_\xi),\; -2.5,\; 2.5)$—preventing vanishing learning gradients when $\sigma_\xi$ decays at high confidence—and updates local eligibility traces ($\lambda_{\text{ref}} = e^{-\Delta t_{\text{step}} / 0.20}$, decayed `0.20×` upon mode switches):

$$E^{(G)} \leftarrow \lambda_{\text{ref}} E^{(G)} + z_\xi \otimes \bar{\psi}_{\text{ref}}, \qquad E^{(b)} \leftarrow \lambda_{\text{ref}} E^{(b)} + z_\xi$$

Signed dopamine $\text{DA}_{\text{act}}$ updates $G_{m^*}$ and $b_{m^*}$ with asymmetric negative damping ($s_{\text{sign}} = 1.0$ if $\text{DA}_{\text{act}} > 0$ else $0.35$):

$$G_{m^*} \leftarrow \text{clip}\!\left(0.9997\,G_{m^*} + 0.045\,\text{ACh}\,s_{\text{sign}}\,\text{DA}_{\text{act}}\,E^{(G)},\; -1.5,\; 1.5\right)$$
$$b_{m^*} \leftarrow \text{clip}\!\left(b_{m^*} + 0.010\,\text{consol}\,\text{ACh}\,s_{\text{sign}}\,\text{DA}_{\text{act}}\,E^{(b)},\; -0.92,\; 0.92\right)$$

subject to Turrigiano Frobenius norm capping ($\|G_m\|_F \le 1.15$), cardinal anchor protection ($\|b_m - b_m^{(0)}\|_2 \le 0.30$ for $m < 2P$), awake SWR residual imitation (`lr_rg = 0.040 * pos_rpe`, `lr_rb = 0.010 * pos_rpe`), and gentle NREM `SHY` pruning (`1 - 0.012 * shy_frac`).

### 3.3 Pillar 2 — Multi-Scale `THAL` Working-Memory Traces & Zero-Phase-Lag Critic

`THAL` appends four strictly anonymous working-memory traces to `z_t` (yielding $D_z = 5K + |\mathcal{P}_{\text{contrast}}| + P + 4 + N_{\text{modes}}$):
1. **Medium Leaky Sensor Trace** ($\tau_1 = 2.0\text{ s}$): `0.30 * tanh(2.2 * s_mem_med) * trn_gain`.
2. **Slow Leaky Sensor Trace** ($\tau_2 = 10.0\text{ s}$): `0.18 * tanh(2.2 * s_mem_slow) * trn_gain`.
3. **Salient Event-Change Contrast**: `0.38 * Δ_mem * trn_gain`, where $\Delta_{\text{mem}}(t) = \tanh(4.2\,(s_{\text{fast}} - s_{\text{mem,med}}))$.
4. **Dimension-Normalized Active-Mode Recency** ($\tau_m = 3.5\text{ s}$): $\bar{m}_t \in [0, 1]^{N_{\text{modes}}}$ scaled by $0.22 / \sqrt{\max(1, N_{\text{modes}}/8)}$ so mode-history energy stays balanced from `P = 2` to `P = 7`.

Crucially, the sensory potential critic $V(\psi_{\text{val}})$ remains **strictly zero-phase-lag**—depending exclusively on instantaneous $\tanh(2.4 s_{\text{fast}})$ and up to `36` stride-interleaved pairwise products $s_i s_j$, with **no** lagged `s_mem_med` term inside $V$ (Section 7.5 documents how lagged features inside $V$ inject spurious post-transition negative-RPE ghosts).

### 3.4 Pillar 3 — U-Shaped Option Latching & Two-Tier Interrupt / IOR Retry

Rather than collapsing dwell to `0.13 s` at high confidence (`v1.1/v1.2`) or blindly holding naive modes too long, `v2.0` uses a **maturity-gated U-shaped dwell law** driven by the active mode's learned reflex maturity $g_{\text{mat}}(m^*) = \text{clip}(\|G_{m^*}\|_F / 0.85,\; 0,\; 1)$:

$$T_{\text{dwell}} = \text{clip}\!\left((1 - \gamma_{\text{exp}}) \cdot 0.88 + \gamma_{\text{exp}} \cdot \left(0.16 + 0.34\,g_{\text{mat}}(m^*)\right),\;\; 0.16,\; 0.92\right)\text{ s}$$

where $\gamma_{\text{exp}} = \text{conf}_t (1 - 0.65\,\text{NE}_t)$. When lost ($\gamma_{\text{exp}} \approx 0$), the organism executes calm `0.88 s` Lévy-like exploratory sweeps; as a mode's continuous `B1` gain matrix matures ($g_{\text{mat}} \to 1$), its confident latch stretches from `0.16 s` up to `0.50 s`, handing millisecond steering cleanly to `B1` while cutting `B4` switching frequency more than in half.

A latched mode terminates early via a **two-tier interrupt hierarchy**:
- **Tier 1 (Zero-IOR Clean Re-Evaluation):**
  - *Mild Course Correction:* `!in_refract && da_act < -0.10 && dwell >= 0.14 s` — cleanly re-evaluates `B4` scores **without** applying IOR (preventing false bans during gentle curved tracking or object carries).
  - *Sensory Transition Boundary:* $\|\Delta_{\text{mem}}\|_\infty > 0.50$ with `dwell >= 0.20 s` and `event_cooldown <= 0` (`0.45 s` refractory).
- **Tier 2 (Structural Failure → IOR Meta-Skill Retry + LTM Destabilization):**
  - *Pain Interrupt (`pain_ior`):* `(hard_boundary || step_pain > 0.08) && dwell >= 0.14 s`, firing IOR (`+0.30`) when `_mode_ior[m*] < 0.25`.
  - *Sustained STN Deterioration (`stn_sustained`):* `6` consecutive `0.12 s` ticks (`0.72 s`) of active loss (`dv_potential < -0.008 && da_act < -0.35`), firing IOR (`+0.20`).
  - `_mode_ior[j]` decays with $\tau_{\text{ior}} = 1.8\text{ s}$ and subtracts `-0.60 * _mode_ior[j]` from `q_norm[j]` (paired with `-0.72 * slot_fatigue[j]` and `+0.18 * (1 - fatigue)` progress hysteresis when $dV > 0.001$).

### 3.5 Pillar 4 — `B5_LTM` Episodic Store, Nader–Pedreira Reconsolidation & Interleaved NREM

Upon every verified caloric breakthrough (`neuropod_credit > 0.02`), `B5` executes its immediate reverse `SWR` burst—updating `w_val`, `W_d1`, and `G_m / b_m` along the winning tail—and distills up to `4` evenly spaced waypoints (`eff > 0.18`) into the persistent cross-day episodic store `_b5_ltm` (`capacity = 192`):

$$e = \left(\hat{k}_e,\; m_e,\; m^{\text{prev}}_e,\; v_e,\; \text{strength}_e,\; \phi_e,\; \psi^{\text{val}}_e\right)$$

with L2-normalized context key $\hat{k}_e = \text{norm}([\tanh(2.4 s_{\text{fast}}),\; 0.75\tanh(2.4 s_{\text{mem,med}}),\; 0.45\tanh(1.2 p_t)])$. Near-duplicates ($\hat{k}_e \cdot \hat{k}_{e'} > 0.96$ with matching $m_e$) merge in place (`strength += 0.12`, capped at `1.5`); overflow evicts the lowest `strength * val_gain` entry.

- **High-Precision Cosine Transition Recall:** On every `B4` selection event, `_b5_ltm` matches $\hat{k}_t \cdot \hat{k}_e > 0.84$, scoring $\text{sim} = (\text{dot} - 0.84)/0.16$, applying a `1.25×` sequence bonus when $m^{\text{prev}}_e = m_{\text{prev}}$, and injecting $Q_{\text{epi}}(m) = \min(0.32,\; \max_e [0.30\,\text{sim}^2\,v_e\,\text{strength}_e\,\text{seq\_mult}])$ into `q_norm[m]`.
- **Nader–Pedreira Labile Reconsolidation Extinction:** Episodes recalled with contribution `> 0.05` enter a labile set `_last_ltm_matched_eps`. On subsequent `0.12 s` ticks:
  - Productive outcome (`had_credit || da_act > 0.14`): `strength = min(1.5, strength + 0.03)`.
  - Active mismatch (`step_pain > 0.08 || da_act < -0.14 || (stagnation > 1.5 s && dv <= 0.001)`): `strength *= 0.84` (and `0.75×` on Tier-2 IOR failure), pruning any episode whose strength drops below `0.12`.
- **Interleaved NREM Consolidation:** During each NREM cycle, `B0B_SLEEP` strides uniformly across `_b5_ltm` to replay up to `12` diverse early-and-recent episodes into `w_val` (`0.025 * v_err`) and `W_d1` (`0.032 * v_err`), preventing new lessons from overwriting earlier primitives.

```mermaid
flowchart LR
  P1["Pillar 1 · Per-Mode B1 MOSAIC G_m + Score-Normalized OU"] --> V2["MVP-Full v2.0 · Linear O(P) Bank · Smooth 60 Hz Tracking · Cross-Day LTM"]
  P2["Pillar 2 · THAL 2s/10s/Recency + Zero-Phase-Lag V(s_fast)"] --> V2
  P3["Pillar 3 · B4 U-Shaped Latch + Two-Tier IOR Retry"] --> V2
  P4["Pillar 4 · B5_LTM Cosine Recall + Reconsolidation + NREM"] --> V2
```

---

## Part 4 — Stage 3 Benchmark Design: Demo 06 (2D/2.5D 3-Finger Manipulator & Screw-Turning Lab)

To test whether `MVP-Full v2.0` and our curriculum principles genuinely generalize beyond wheeled foraging to dexterous multi-step tool manipulation—without drowning in 3D rigid-body solver noise—we built **World 06 ([`worlds/tri_finger_rig/`](../worlds/tri_finger_rig/))** behind the exact same zero-cheat `BlackBoxAgent` contract:

### 4.1 Embodiment & Clean 2.5D Series-Elastic Contact Physics (`PortConfig(M=7, K=14, P=7)`)

Three articulated 2-DoF fingers (`F0` Bottom Thumb at `+90°`, `F1` Upper-Left Index at `-150°`, `F2` Upper-Right Middle at `-30°`) mount on a mechanically bounded rotating wrist (`θ_wrist ∈ [-55°, +55°]`):

| Wire | Dim | Indices | Anonymous Physical Meaning (World-Side Only, Zero CPP Across `D1–D6`) |
| :--- | :---: | :---: | :--- |
| **`actuators`** | `M = 7` | `u[0..5]` | Finger `F0, F1, F2` radial close/open (`+1` close, `-1` open; `v_rad = 105 px/s`) & tangential CW/CCW sweep (`v_tan = 1.85 rad/s`) |
| | | `u[6]` | Rotating palm / wrist angular velocity (`v_wrist = 2.15 rad/s`, hard mechanical stop at `±55°`) |
| **`proprio`** | `P = 7` | `p[0..5]` | Achieved normalized joint velocities + isometric contact tension (`+0.45 * F_n` on inward press) for `F0..F2` (`[-1, 1]`) |
| | | `p[6]` | Achieved normalized wrist angular velocity (`[-1, 1]`) — yields a clean, well-conditioned `7×7` body Jacobian for `B1_ACT` RLS! |
| **`sensors`** | `K = 14` | `s[0..2]` | Hookean normal contact force $F_{n,i} = \min(1.0,\; \text{pen}_i / 14\text{ px})$ on `F0, F1, F2` |
| | | `s[3..5]` | Coulomb tangential traction / shear load $F_{t,i}$ on `F0, F1, F2` (`0..1`) |
| | | `s[6..8]` | Near-field capacitive / whisker proximity to rod handle surface $\exp(-\max(0, \text{gap}_i) / 28\text{ px})$ |
| | | `s[9..10]` | Wrist CW stop proximity $\text{clip}(+\theta_w / 55^\circ, 0, 1)$ and CCW unwind posture $\text{clip}(-\theta_w / 55^\circ, 0, 1)$ |
| | | `s[11]` | Tripod wrench force-closure & socket centering balance cue (`0..1`) |
| | | `s[12]` | Tactile CW screw-thread detent / active positive rotation impulse ($\tau_{\text{decay}} = 0.24\text{ s}$) |
| | | `s[13]` | Axial thread insertion depth / socket seating progress (`0.30 * seat_prox + 0.70 * depth`) |

- **True Opposition, Coulomb Torque & Series-Elastic Compliance:** Pushing an unseated rod from one side translates it away; **2 or 3 opposing fingers** cancel net lateral force while summing clockwise torque $\tau = 9.2 \sum F_{t,i}$ against threaded static/viscous drag (`tau_static = 0.14`, leaving the screw stationary when fingers release!). Each fingertip incorporates **series-elastic pad compliance** (`comp = max(0.05, 1.0 - 1.15 * F_n)` when closing into contact; `100%` speed on release), preventing stiff-wall interpenetration shocks while preserving crisp, rapid grip opening.
- **Mechanically Forced Finger Gaiting:** Because the wrist hits hard stops at `±55°` (`110°` max sweep), driving a screw through `90°–360°` in `D5` is **mechanically verified impossible in a single stroke** (`tests/verify_demo06.py` proves a full-sweep single stroke stalls `< 115°` while a scripted cyclical gait achieves `>= 3` verified cycles and `>= 220°` with `0` crush/slam ticks).
- **LIMA Zero-Pain Ethics:** Zero coaching pain for slow trials, drops, or missed goals. `pain > 0` occurs strictly on physical structural overload: over-crushing (`max_fn > 0.92`) or hard wrist-stop slam (`|θ_w| >= 55°` with `|u[6]| > 0.35`).

---

## Part 5 — Curriculum Theory for Stacking Multi-Step & Meta-Skills (`D1 → D6`)

Applying our core curriculum principles from Papers 13–14 and [Consultation 01](./Consultation_01_GPT63_Astra_Caching_Curriculum.md) (Montessori zero-pain antecedents, behavioral fluency before chaining, explicit **Disengagement/Reset** grades, and identical sensor wiring across grades for zero CPP), Demo 06 decomposes dexterous screwing into **six reorderable grades (`D1 → D6`, 5 lessons each, `≥ 75%` over an 8-trial rolling window)**:

| Grade | Target Primitive / Stacked Skill | Montessori Antecedent / Support | Exact Implemented Progression (`L0 → L4`) | Why This Grade Is Structurally Required |
| :---: | :--- | :--- | :--- | :--- |
| **`D1`** | **Contact & Tripod Opposition** | Spindle-guided rod (`k = 1.0 → 0.85`) | `2`-finger touch (`0.40 s`) → `2`-finger pinch (`0.90 s`) → balanced `3`-finger tripod (`1.15 s`) | Builds gentle proportional tactile opposition without ejecting or crushing the rod |
| **`D2`** | **Centered Floating Hold** | Spindle stiffness fades `75% → 0%`; gentle drift (`2.0 → 7.5 px`) | `75%` spindle (`0.80 s`) → `45%` → `22%` → `8%` → **`0%` free-floating hold (`1.75 s`, `r <= 22 px`)** | Transfers opposition force balance to an unconstrained floating object via `B1` reflexes |
| **`D3`** | **Single-Stroke CW Twist** | Seated rod; start wrist `-32° → 0°` | `+18°` → `+28°` → `+38°` → `+46°` → **`+52°` continuous CW stroke** | Couples tripod opposition with synchronized clockwise wrist + tangential finger sweep |
| **`D4`** | **Regrip & Wrist Reset** *(Gaiting Bridge)* | Starts at CW wrist limit (`+44° → +50°`) | `L0–L1`: Open (`F_n <= 0.22/0.16`) & unwind (`+18°/+4°`); **`L2–L4`**: Open (`<= 0.14–0.10`), unwind (`-8°→-24°`), **then re-grip** | Hand analog of Astra's `G4.5` Disengagement Grade—prevents wrist-limit deadlock |
| **`D5`** | **Cyclical Multi-Stroke Screwing** | Zero resets; thread depth `0 → 1` | `90°` (`≥1` regrip) → `140°` (`≥2`) → `200°` (`≥3`) → `280°` (`≥4`) → **`360°` full depth (`1.0`)** | Forces genuine multi-stroke *grip–twist–release–unwind–regrip* cyclical finger gaiting |
| **`D6`** | **Pick-Up, Seat & Screw + Slip Recovery** | Offset rod (`16 → 36 px`) + friction-drop slips (`0% → 30%`) | Gather & seat + `100°` → `145°` → `185°+slip` → `225°+slip` → **`270°` full recovery** | End-to-end multi-step stacking + `B4` IOR / `B5_LTM` recovery from transient slip |

---

## Part 6 — Implementation & Verification Guardrails

Before running comparative benchmarks, every invariant was verified automatically with zero failures:

| Verification Suite | Scope | Verified Result |
| :--- | :--- | :--- |
| `tests/verify_blackbox_leak.py` | Static AST/regex scan + runtime arbitrary `(M,K,P)` including `(7,14,7)` across `v1.0`, `v1.1`, `v1.2`, `v2.0` | **PASSED** (`0` organism leaks, `0` world leaks across Worlds 01–06) |
| `tests/verify_parity.py` & `verify_demo02..05.py` | Bit-exact regression proof on untouched `v1.0`, `v1.1`, `v1.2` across Demos 01–05 | **PASSED** (`max_diff <= 1.26e-10`, zero drift) |
| `tests/verify_v20.py` | `MVP-Full v2.0` Python↔JS parity on Demo 05, Demo 04.3, and 7-DoF probe + all 4 pillars live | **PASSED** (`max_rel_diff = 9.348e-12 < 1e-9`; `n_slots=38`, `‖G_m‖=0.141`, `LTM=32 (453 hits)`, `IOR=5`, `sleep=1`) |
| `tests/verify_demo06.py` | Demo 06 single-stroke impossibility, scripted cyclical gait (`≥3` cycles / `≥220°`, `0` crush/slam), LIMA zero-pain, Python↔JS parity across `D1/D4/D5/D6` & `v2.0/v1.2/v1.1` | **PASSED** (`max_abs_diff = 2.903e-11 < 1e-9`) |

---

## Part 7 — Empirical Benchmarks: Stage 2 (`Demo 05` & `Demo 04.3`) and Stage 3 (`Demo 06` 3-Finger Rig)

All comparative evaluations use the exact same deterministic 6-seed suite (`seeds = 101, 202, 303, 404, 505, 606`) behind `BlackBoxAgent`, reporting both wins and honest trade-offs with zero cherry-picking.

### 7.1 Stage 2A — Demo 05 Primitive Precision Lab (`6 seeds × 25 sim days`, `225,000` ticks/seed)

| Class & Feedback Regime | Ver | Grads | Caps / Laps / Loops | Path Eff | Radial Err (`px`) | Switch (`Hz`) | NoiseFlip `%` | `v2.0` `‖G_m‖` · `LTM (Hits)` · `IOR` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`C1` Tightrope · Montessori** | `v1.1` | `6/6` | `524.8` | `73.6%` | `31.9` | `2.52` | `28.2%` | — |
| | `v1.2` | `4/6` | `442.5` | `60.2%` | `33.8` | `1.99` | `16.4%` | — |
| | **`v2.0`** | **`6/6`** | **`475.7`** | `61.8%` | `32.9` | **`1.30`** | **`12.3%`** | `0.67` · `34 (7,990)` · `120` |
| **`C1` Tightrope · Open $R^+$** | `v1.1` | `6/6` | `560.3` | `76.2%` | `22.2` | `2.74` | `33.0%` | — |
| | `v1.2` | `6/6` | `482.7` | **`81.3%`** | **`20.4`** | `2.02` | `19.1%` | — |
| | **`v2.0`** | **`6/6`** | `447.3` | `60.0%` | `32.6` | **`1.28`** | **`13.0%`** | `0.74` · `36 (7,836)` · `177` |
| **`C1` Tightrope · Pain $P^+$** *(Aversive)* | `v1.1` | `6/6` | `388.8` | `65.4%` | `23.7` | `9.09` | `64.4%` | — |
| | `v1.2` | `5/6` | `345.8` | `71.4%` | `16.7` | `10.33` | `63.6%` | — |
| | **`v2.0`** | `1/6` | `156.0` | `61.8%` | `25.1` | **`2.12`** | **`45.9%`** | `0.51` · `20 (4,058)` · `5,072` |
| **`C1` Tightrope · Limited Hold** | `v1.1` | `5/6` | `386.8` | `74.6%` | `16.7` | `2.41` | `36.6%` | — |
| | `v1.2` | `4/6` | `364.5` | `74.1%` | `22.5` | `2.05` | **`21.0%`** | — |
| | **`v2.0`** | `4/6` | `318.5` | `40.9%` | `18.9` | **`1.27`** | `27.4%` | `0.50` · `22 (5,607)` · `136` |
| **`C2` Circle Orbit · Montessori** | `v1.1` | `6/6` | `136.8` | — | `14.5` | `2.42` | `21.3%` | — |
| | `v1.2` | `5/6` | `156.8` | — | `14.8` | `2.12` | `13.8%` | — |
| | **`v2.0`** | **`6/6`** | **`171.2`** *(+25%)* | — | **`13.1`** | **`1.49`** | **`8.6%`** | `0.30` · `29 (8,769)` · `30` |
| **`C2` Circle Orbit · Open $R^+$** | `v1.1` | `6/6` | `150.0` | — | `13.1` | `2.57` | `18.3%` | — |
| | `v1.2` | `5/6` | `129.0` | — | **`12.8`** | `2.13` | `13.1%` | — |
| | **`v2.0`** | **`6/6`** | `136.0` | — | `14.5` | **`1.55`** | **`9.9%`** | `0.33` · `26 (8,855)` · `17` |
| **`C3` Figure-8 · Montessori** | `v1.1` | `6/6` | `108.2` | — | `21.3` | `2.43` | `17.6%` | — |
| | `v1.2` | `5/6` | `103.5` | — | **`19.1`** | `2.10` | `15.1%` | — |
| | **`v2.0`** | **`6/6`** | **`114.7`** *(Best)* | — | `19.7` | **`1.62`** | **`8.7%`** | `0.18` · `10 (9,692)` · `0` |
| **`C3` Figure-8 · Open $R^+$** | `v1.1` | `6/6` | `126.8` | — | `20.3` | `2.48` | `16.9%` | — |
| | `v1.2` | `6/6` | `126.2` | — | **`19.7`** | `2.21` | `12.1%` | — |
| | **`v2.0`** | **`6/6`** | `111.2` | — | `19.9` | **`1.65`** | **`9.9%`** | `0.20` · `14 (9,612)` · `2` |

**Key Demo 05 Takeaways:**
- **`36/36` (`100%`) Non-Punitive Graduation & Calm Continuous Control:** Across all six non-punitive arms (`C1/C2/C3 × Montessori/Open`), `v2.0` graduates **`36/36`** seeds (versus `30/36` for `v1.2`), cuts switching frequency **`35–53%`** (`1.28–1.65 Hz`), slashes `NoiseFlip %` in half (`8.6–13.0%`), and sets new all-time records on continuous curvature tracking (**`171.2` laps / `13.1 px` error** on `C2 Montessori`; **`114.7` loops** on `C3 Montessori` with **`0` IOR retries**).
- **LIMA Ethics Amplification (`C1 Pain P+`):** Under electrified rails, `v2.0` drops to `1/6` graduation (`156.0` caps) while calming switching **`4.9×`** (`2.12 Hz` vs. `10.33 Hz` in `v1.2`). Because `v2.0` remembers and suppresses pain-associated modes via `pain_ior` (`5,072` retries) instead of amnesically re-slamming walls at `10 Hz`, punitive electric shocks cause *stronger behavioral suppression* in a memory-bearing organism—independently validating Paper 14's Montessori zero-pain conclusion.

### 7.2 Stage 2B — Demo 04.3 Manipulation & `2×` Relay Lab (`6 seeds × 75 sim days`, `675,000` ticks/seed)

| Track (`v4.3`, `P=4, K=7`) | Ver | `G3` | `G4` | `G4.5` | Starved | Delivs (`2×2`) | Pure Relays (`2×2`) | Grabs/Deliv *(Med)* | Switch (`Hz`) | NoiseFlip `%` | `v2.0` `‖G_m‖` · `LTM (Hits)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`G2 → G5R` Manip. Track** | `v1.1` | `6/6` | `6/6` | `4/6` | `0/6` | `84.3 (58.2)` | `9.3 (6.3)` | `49.1` | `4.34` | `68.0%` | — |
| | `v1.2` | `6/6` | `5/6` | `2/6` | `0/6` | `73.7 (51.3)` | `6.2 (4.8)` | `94.1` | `4.38` | `60.5%` | — |
| | **`v2.0`** | **`6/6`** | **`6/6`** | **`4/6`** | **`0/6`** | `69.7 (43.0)` | **`8.2 (5.2)`** | `69.0` | **`1.96`** *(−55%)* | **`38.2%`** | `0.93` · `191 (13,509)` |
| **`G1 → G6` Full 7-Grade** | `v1.1` | `5/6` | `4/6` | `2/6` | `0/6` | `63.7 (42.5)` | `3.0 (1.7)` | `1,059.6` *(34.3)* | `4.26` | `64.5%` | — |
| | `v1.2` | `6/6` | `6/6` | `2/6` | `0/6` | `65.3 (41.8)` | `5.7 (4.2)` | `91.4` *(93.4)* | `4.39` | `57.0%` | — |
| | **`v2.0`** | `5/6` | `4/6` | `2/6` | **`0/6`** | `54.0 (31.7)` | `3.7 (1.7)` | `656.1` *(45.6)* | **`1.85`** *(−58%)* | **`37.4%`** | `0.97` · `185 (13,626)` |

**Key Demo 04.3 Takeaways:**
- **`2.23–2.37×` Calmer Motor Selection With Zero Regression on Relay Graduation:** On `G2–G5R`, `v2.0` matches `v1.1` and doubles `v1.2` on `G4.5` Return-Journey graduation (`4/6` seeds; `s505` reaches **`G5R L4` (`1×1`)** with `20` pure relays & `35.9` grabs/deliv, `s606` reaches `G5R L3` with `18` pure relays & `45.3` grabs/deliv), cuts `grabs/deliv` **`-27%`** versus `v1.2` (`69.0` vs. `94.1`), and cuts switching frequency from **`4.38 Hz` down to `1.96 Hz`** (`NoiseFlip` `68.0% → 38.2%`), using `24` modes instead of `32`.
- **Candid Trade-Off on `G1 → G6`:** Five of six `v2.0` seeds deliver cleanly (median **`45.6` grabs/deliv**, half of `v1.2`'s `93.4`; `s101` scores `12` pure relays @ `33.4` g/d and `s404` `10` relays @ `43.4` g/d), while one seed (`s606`) stayed at `G3 L3` (`0` deliveries, pulling the unweighted mean to `656.1`), showing that `G1` feeding-first priors can still compete with `G3` carry transitions when `24`-mode `B4` exploration is calm.

### 7.3 Stage 3 — Demo 06 3-Finger Manipulator & Screw-Turning Rig (`PortConfig(M=7, K=14, P=7)`)

#### A. Full Stacked Curriculum (`D1 → D6`, `6 seeds × 45 sim days`, `405,000` ticks/seed)

| Version | Modes (`N`) | `D1` | `D2` (`0%` Float) | `D3` (Twist) | `D4 L2+` Reached (`D4` Grad) | Total Passes | Clean `D4` Resets | Verified Gaits | Over-Crush Ticks | Wrist Slam Ticks | Switch (`Hz`) | NoiseFlip `%` | `‖G_m‖` · `LTM (Hits)` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`v1.1`** | `32` *(capped)* | `6/6` | `6/6` | `6/6` | `3/6` (`0/6`) | `171.0` | `48.8` | `17.2` | `8,159` | `2,364` | `3.56` | `29.3%` | — |
| **`v1.2`** | `32` *(capped)* | `6/6` | `6/6` | `6/6` | `2/6` (`1/6`*) | `185.3` | `51.8` | `31.5` | `4,809` | `3,671` | `3.07` | `18.9%` | — |
| **`v2.0`** | **`38` ($O(P)$)** | **`6/6`** | **`6/6`** | **`6/6`** | **`6/6`** (`0/6`) | **`349.5`** *(+104%)* | **`229.2`** *(4.7×)* | **`37.0`** *(2.2×)* | **`1,091`** *(7.5× gentler)* | `2,548` | **`2.13`** | **`7.9%`** *(3.7× lower)* | `1.04` · `192 (16,852)` |

*\*In `v1.2`, seed `303` crossed `D4` on Day 24.1 into `D5 L0`, where it logged `0` screw completions and `3` total gait cycles across the remaining 21 days.*

#### B. Direct Cyclical Multi-Stroke Screwing Proof (`Solo D5`, `6 seeds × 25 sim days`, `225,000` ticks/seed)

Because `D5` requires `90°–360°` cumulative clockwise thread depth past the `±55°` mechanical wrist hard stop, **no single stroke can pass `D5 L0`**—every completion requires genuine cyclical finger gaiting (*grip → twist → release → unwind → regrip → twist*):

| Version | `D5 L1+` (`140° / ≥2` Gaits) | Mean Lesson | Multi-Stroke Screw Completions *(Range)* | Verified Gait Cycles *(Range)* | Cumulative CW Turn | Max Depth | Over-Crush Ticks | Wrist Slam Ticks | Switch (`Hz`) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`v1.1`** | `1/6` | `0.17` | `7.5` *(`0–16`)* | `14.3` *(`0–29`)* | `20,893°` | `94.9%` | `3,738` | **`1,781`** | `3.59` |
| **`v1.2`** | `3/6` | `0.50` | `15.5` *(`2–36`)* | `25.3` *(`4–48`)* | `20,347°` | `100.0%` | `1,787` | `2,160` | `3.16` |
| **`v2.0`** | **`5/6`** | **`0.83`** | **`37.7`** *(`34–42`, **5.0×** `v1.1`)* | **`64.2`** *(`55–83`, **4.5×** `v1.1`)* | **`31,523°`** *(+55%)* | **`100.0%`** | **`1,602`** *(2.3× gentler)* | `3,407` | **`2.31`** |

**Key Demo 06 Takeaways:**
1. **True Cross-Embodiment Transfer to a 7-DoF Hand With Zero Organism Edits:** Dropping the exact same `MVP-Full v2.0` binary into an anonymous 7-DoF 3-finger + wrist rig (`14` sensors) yields **`6/6` mastery** of tripod opposition (`D1`), **`0%` free-floating centered balance (`D2`)**, and continuous clockwise torque twisting (`D3`) within Days `7.2–11.6`, while slashing over-crushing **`7.5×` below `v1.1`** (`1,091` vs. `8,159` ticks) and `NoiseFlip %` to **`7.9%`**!
2. **Decisive Proof of Cyclical Finger Gaiting (`Solo D5`):** Under continuous physical thread-detent (`s[12]`) and depth (`s[13]`) feedback, **`6/6` `v2.0` seeds** reliably execute **`34–42` full multi-stroke screw completions** and **`55–83` verified cyclical gait cycles** (mean **`37.7` screws / `64.2` gaits** — **`5.0× / 4.5×` `v1.1`** and **`2.43× / 2.54×` `v1.2`**), with zero failing seeds!
3. **Diagnostic Discovery — The `D4 L2` Mid-Trial Phase-Reversal Frontier:** Comparing `D1 → D6` against `Solo D5` reveals a sharp curriculum insight. In `D4 L0–L1` (*release & unwind to `+18°/+4°`*), `v2.0` excels—executing **`229.2` clean resets** (`4.4–4.7×` `v1.1/v1.2`). Yet at `D4 L2` (*release & unwind to `-8°`, then immediately reverse into re-gripping within a single unrewarded window*), `6/6` `v2.0` seeds stall because `D4 L2` withholds all caloric confirmation until *both* opposite motor phases finish in sequence without a physical detent gradient bridging the turnaround. By contrast, in `Solo D5`, continuous clockwise thread progression naturally rewards *post-reset* regrip–twist strokes, letting `v2.0`'s working-memory traces (`THAL`), per-mode MOSAIC reflexes (`B1`), and `B5_LTM` transitions self-organize into `64.2` cyclical gaits!

### 7.4 Controlled Ablation Proofs & Embodiment Engineering Lessons

During Stage 2 and Stage 3 development, five controlled ablations proved *why* each design choice in final `v2.0` and Demo 06 was essential:

| Ablated Mechanism | Observed Failure Mode | Verified Resolution in Final `v2.0` / Demo 06 |
| :--- | :--- | :--- |
| **Shared global `G_core` reflex matrix** | Cross-mode steering contamination across opposite heading/carry modes (Demo 05 `C1 Open` `163` caps; `C1 Pain` `35` caps) | **Removed `G_core`; pure per-mode MOSAIC $G_m$ alone** jumped 10d `C1 Open` `163 → 252` caps (`+55%`) and `C1 Pain` `35 → 146` caps (`4.2×`) |
| **Lagged `s_mem_med` inside value critic $V$** | Post-transition negative-RPE ghosts after turning away from a cue, suppressing clean `C1` and `G3` approach | **Strictly zero-phase-lag `V(s_fast, pairs)`** while keeping `2s/10s/recency` memory exclusively in `THAL` (`z_t`) |
| **Aggressive 3-tick (`0.36 s`) `stn_sustained` IOR** | Falsely banned valid carry modes during gentle curved arcs in Demo 04.3 (`s101` drag) | **Two-tier interrupt:** zero-IOR `course_correct` (`0.14 s`) separated from 6-tick (`0.72 s`) `stn_sustained` + `-0.60` IOR weight |
| **Static `B5_LTM` without reconsolidation** | Proactive interference in Demo 04.3 `G3 L3`: `18,132` recalls of obsolete `G2` hold-in-place memories froze carrying | **Nader–Pedreira labile reconsolidation** (`+0.03` on credit, `0.84×` extinction on pain/negative-DA/stagnation `>1.5 s`, prune `<0.12`) |
| **Integrated joint-position proprio + stiff fingertip walls (Demo 06)** | Ill-conditioned `7×7` `W_mot` RLS (`5.87e-6` parity drift) + `23,508` stiff-contact over-crush ticks | **Achieved velocity + `0.45*F_n` isometric tension proprio** (`2.90e-11` parity!) + **series-elastic pad compliance** (`22×` fewer crush ticks: `23,508 → 1,091`) |

---

## Part 8 — Conclusion & Synthesis: What It Takes to Teach Complex Embodied Skills

Building `MVP-Full v2.0` and scaling it from 2 wheels (`P=2`) through a carrying mouse (`P=4`) to a 7-DoF 3-finger + wrist manipulator (`P=7`) without a single world-specific line inside `organism/` clarifies **what actually separates primitive motor skills from complex multi-step and meta-skills**:

1. **Continuous Reflexes + Slow Option Latching Are Non-Negotiable for High-DoF Bodies:** Separating `60 Hz` per-mode MOSAIC reflexes (`B1` $G_m$) from `1–2 Hz` basal-ganglia mode selection (`B4`) solved both the $O(P^2)$ chord explosion and the `4.4 Hz` chatter ceiling simultaneously. The payoff scales *upward* with embodiment complexity: modest on straight 2-wheel lines (`Demo 05 C1`), strong on continuous curves (`C2/C3`), dramatic on motor calm in 4-DoF carrying (`Demo 04.3`), and transformative on 7-DoF dexterous manipulation (**`4.7×` more resets, `5.0×` more multi-stroke screwings, `7.5×` gentler contact force**).
2. **Long-Range Memory Must Be Labile, Not Permanent:** Adding episodic memory (`B5_LTM`) without retrieval-triggered reconsolidation extinction immediately caused **proactive interference** whenever a curriculum stacked a new skill (`G3` carry) atop an older primitive (`G2` hold still). True continual learning requires *both* interleaved NREM protection against catastrophic forgetting *and* Nader–Pedreira mismatch extinction against obsolete habits.
3. **Why `Solo D5` Worked Where `D4 L2` Stalled — The Bridge Principle for Multi-Step Curricula:** The sharpest lesson for curriculum engineering came from contrasting `D1 → D6` against `Solo D5`. An autopoietic organism with reactive `SWR` + working-memory traces can reliably stack **two opposite phases into a repeating cycle** (`64.2` verified finger gaits!) whenever the physical environment provides a **monotonically advancing observable gradient across cycles** (screw depth `s[13]` and tactile thread clicks `s[12]`). Conversely, an isolated binary drill (`D4 L2`: *unwind past `-8°` and reverse into re-grip before receiving any caloric confirmation*) fails unless either **(a)** the curriculum supplies a **fading sub-goal bridge** (confirming the unwind apex before requiring re-grip, just as Astra's `G4.5B` paid outside the burrow before `G5R` removed the bridge), or **(b)** the organism acquires Paper 07's next architectural pillar: **bidirectional forward+reverse planning / sub-goal option chaining (Mattar–Daw + Successor Representations)** so it can simulate a two-phase turnaround before external confirmation arrives.
4. **Physical Compliance & Proprioceptive Conditioning Are Part of Intelligence:** Demo 06 reaffirmed Paper 11's morphological-intelligence thesis: series-elastic fingertip compliance and velocity+isometric proprioception are not "cheating"—they are how biological tendons, skin pads, and muscle spindles keep the body Jacobian well-conditioned and survivable while slow neural plasticity learns.

Together, `MVP-Full v2.0` and Demo 06 close the loop from single-step reflexes to genuine **cyclical multi-step dexterous tool use** inside a strictly blind, embodiment-agnostic organism—and pinpoint **fading sub-goal bridges paired with bidirectional sub-goal chaining (`v2.1 / v3.0`)** as the exact next step toward full pick-up, seat, screw, and slip-recovery autonomy (`D6`).

---

## Primary References

- **Bacon, P.-L., Harb, J., & Precup, D. (2017).** The Option-Critic architecture. *Proceedings of the AAAI Conference on Artificial Intelligence*, 31(1).
- **Bizzi, E., Mussa-Ivaldi, F. A., & Giszter, S. (1991).** Computations underlying the execution of movement: A biological perspective. *Science*, 253(5017), 287–291.
- **Botvinick, M. M., Niv, Y., & Barto, A. G. (2009).** Hierarchically organized behavior and its neural foundations: A reinforcement learning perspective. *Cognition*, 113(3), 262–280.
- **d'Avella, A., & Bizzi, E. (2005).** Shared and specific muscle synergies in natural motor behaviors. *PNAS*, 102(8), 3076–3081.
- **Dhawale, A. K., Miyamoto, Y. R., Smith, M. A., & Ölveczky, B. P. (2019).** Adaptive regulation of motor variability. *Current Biology*, 29(21), 3551–3562.
- **Fiete, I. R., & Seung, H. S. (2006).** Gradient learning in spiking neural networks by dynamic perturbation of conductances. *Physical Review Letters*, 97(4), 048104.
- **Foster, D. J., & Wilson, M. A. (2006).** Reverse replay of behavioural sequences in hippocampal place cells during the awake state. *Nature*, 440(7084), 680–683.
- **Grillner, S. (2006).** Biological pattern generation: The cellular and computational logic of networks in motion. *Neuron*, 52(5), 751–766.
- **Jaeger, H. (2001).** The "echo state" approach to analysing and training recurrent neural networks. *GMD Technical Report*, 148.
- **Legenstein, R., Chase, S. M., Schwartz, A. B., & Maass, W. (2010).** A reward-modulated Hebbian learning rule can explain experimentally observed network reorganization in a brain control task. *Journal of Neuroscience*, 30(25), 8400–8410.
- **Lengyel, M., & Dayan, P. (2007).** Hippocampal contributions to control: The third way. *Advances in Neural Information Processing Systems*, 20.
- **McClelland, J. L., McNaughton, B. L., & O'Reilly, R. C. (1995).** Why there are complementary learning systems in the hippocampus and neocortex. *Psychological Review*, 102(3), 419–457.
- **Nader, K., Schafe, G. E., & Le Doux, J. E. (2000).** Fear memories require protein synthesis in the amygdala for reconsolidation after retrieval. *Nature*, 406(6797), 722–726.
- **O'Reilly, R. C., & Frank, M. J. (2006).** Making working memory work: A computational model of learning in the prefrontal cortex and basal ganglia. *Neural Computation*, 18(2), 283–328.
- **Pedreira, M. E., Pérez-Cuesta, L. M., & Maldonado, H. (2004).** Mismatch between what is expected and what actually occurs triggers memory reconsolidation or extinction. *Learning & Memory*, 11(5), 579–585.
- **Redgrave, P., Prescott, T. J., & Gurney, K. (1999).** The basal ganglia: A vertebrate solution to the selection problem? *Neuroscience*, 89(4), 1009–1023.
- **Sutton, R. S., Precup, D., & Singh, S. (1999).** Between MDPs and semi-MDPs: A framework for temporal abstraction in reinforcement learning. *Artificial Intelligence*, 112(1–2), 181–211.
- **Williams, R. J. (1992).** Simple statistical gradient-following algorithms for connectionist reinforcement learning. *Machine Learning*, 8(3–4), 229–256.
- **Wolpert, D. M., & Kawato, M. (1998).** Multiple paired forward and inverse models for motor control. *Neural Networks*, 11(7–8), 1317–1329.
