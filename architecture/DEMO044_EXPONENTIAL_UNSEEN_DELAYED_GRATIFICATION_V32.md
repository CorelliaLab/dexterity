# Design Note 05: Fixing Curriculum Curvature & Scent-Stacking Confounds (`Demo 04.4`) and Serotonin-Gated Differential Anticipation (`MVP-Full v3.2`)

> **Status:** Merged into `main` as default `lab_version="4.4"` in [`worlds/manipulation_lab/`](../worlds/manipulation_lab/) and opt-in `version="3.2"` in [`organism/python/mvp_full.py`](../organism/python/mvp_full.py) + [`block6_cortex.py`](../organism/python/block6_cortex.py) (with bit-exact Float64 JS mirrors, Python ↔ JS parity **`6.97×10⁻¹⁴`** across active 7-DoF + Matured SWR + NREM, and **`0` organism / `0` world black-box leaks**). All legacy revisions (`v4.3..v4.0`, `v3.1..v1.0`) are preserved bit-for-bit.

---

## Executive Summary

During visual review of the `Demo 04.3` narrated walkthrough videos, a critical scientific audit exposed **two genuine methodological flaws** in the `v4.3` benchmark:

1. **Inverted Curriculum Curvature (`v4.0–v4.3`):** The continuous difficulty ramp $y_{\log}(\tilde{x}) = \ln(1 + 8\tilde{x})/\ln 9$ is **concave**—taking large jumps early (`+32.5 px`, `+64.6 px`, `+69.2 px`) and flattening out late. Effective progressive shaping should be **convex exponential**: slow, gentle progression at the beginning so foundational reflexes consolidate cleanly, accelerating steeply as fluency builds.
2. **Scent-Stacking Confound in `v4.3 G6` Marshmallow Gate:** Placing `2×`/`3×` already-spawned edible food behind a transparent painless barrier emitted **`2.30×` stronger food odor (`s[0..1]`)** than the `1×` side via $1 - \prod(1 - e^{-d_i/195})$. A stateless chemotaxis heuristic (`DumbChemotaxisAgent`) scored **`100%`** simply by following the stronger smell straight into the barrier until it opened—no prediction, no inhibition, and no genuine delayed gratification were required.

This design note documents the two-part scientific resolution:
- **World Upgrade — `Demo 04.4` (`lab_version="4.4"`):** Replaces `G1`'s concave log ramp with a strictly accelerating **convex exponential curve** ($\beta = 2.2$: `30.0 → 50.0 → 81.0 → 129.1 → 203.9 → 320.0 px`, $\Delta^2 v > 0$), and replaces the confounded `G6` gate with an **Unseen-Reward Wait Pad (`G6_UNSEEN_LADDER`, `L0–L6`)** where **zero food exists inside the pad** until sustained dwell (`0.8 → 12.0 s`) completes, the accessible `1×` snack becomes physically *closer* than the pad on `L4–L6`, impulsive `1×` grabs incur standard animal-psychology compensatory empty inter-trial intervals (`18–28 s`, `pain = 0.0`), and an automated **`DumbChemotaxisAgent == 0.0%` (`0/120` across all 6 seeds)** falsification gate is enforced in `tests/verify_demo04.py`.
- **Organism Upgrade — `MVP-Full v3.2` (`version="3.2"`):** Keeps `v1.0–v3.1` bit-for-bit untouched and preserves strict `INV-01..07` zero-cheat isolation while extending `Block 6` (`50k–79k` Float64 params) with **Serotonin-Gated Differential Anticipation**: a long-horizon differential critic (`H_slow = 108` steps = `19.4 s`) grounded on unsaturated caloric rate minus average rate ($\bar{r}$), trained strictly after `19.4 s` post-outcome maturation (**Post-Outcome Matured SWR**), paired with a 3-scale striatal dwell clock ($\tau \in \{1.5, 5.0, 16.0\}\text{ s}$), an explicit zero-effort stillness planning proposal ($a = 0$), **additive serotonin-gated value augmentation** ($Q_{\text{eff}} = Q_{\text{fast}} + \beta_{5\text{HT}} Q_{\text{slow}}$), and smooth cortical-stillness attenuation on `B1`'s `60 Hz` spinal stabilizer.

On the exact same 6-seed (`101..606`, `32` simulated days) `Demo 04.4 (G1 → G6)` protocol:
- **`DumbChemotaxisAgent`:** **`0 / 120 (0.0%)`** delayed choices across all 6 seeds (`0/20` per seed).
- **`MVP-Full v2.0` (subcortical only):** **`59 / 473 (12.5%)`** pooled (`14.0%` per-seed mean), **`0/6`** reaching `L4+` (closer temptation), `5/6` trapped permanently on `L2`.
- **`MVP-Full v3.1` (`H=8` fast cortex, no `5-HT H_slow`):** **`67 / 664 (10.1%)`** pooled (`10.0%` per-seed mean), collapsing to **`1 / 209 (0.5%)`** over the final 6 days (`d27–d32`) once the `1×` snack becomes equidistant (`L3`) or closer (`L4`).
- **`MVP-Full v3.2` (`+ 5-HT` Differential `H_slow`):** **`134 / 271 (49.4%)`** pooled (**`52.2%`** per-seed mean, **`5.2×` `v3.1`**), with **`6/6` (`100%`)** clearing convex `G1`, **`5/6`** reaching `L3+ (3.5–8.0 s)`, **`4/6`** crossing into `L4+ (5.0–8.0 s)` where the `1×` snack is physically closer than the empty pad, and **`1/6` (`s101`)** reaching `L5 (8.0 s)`—plus zero-shot frozen-weight `L6 (12.0 s)` homeostatic switching on `s101`/`s202` (**`SATED 4/20 = 20%` at `p_5HT = 0.79` vs. `HUNGRY 0/11 = 0%` at `p_5HT = 0.01`**).

---

## 1. Scientific Audit & World Upgrade (`Demo 04.4`)

### 1.1 Convex Exponential Progression ($\beta = 2.2$) vs. Legacy Concave Logarithmic Ramp

In `Demo 04.4`, `G1` distance scaling replaces $y_{\log}(\tilde{x}) = \ln(1 + 8\tilde{x}) / \ln 9$ with:

$$y_{\exp}(u) = \frac{e^{\beta u} - 1}{e^\beta - 1}, \qquad \beta = 2.2, \qquad u_\ell = \frac{\ell}{N - 1} \in [0, 1]$$

| Lesson | $u_\ell$ | `v4.4` $y_{\exp}$ | **`v4.4` Distance $\mu_\ell$** | `v4.4` Step $\Delta_\ell$ | Legacy `v4.3` Log $\mu_\ell$ | `v4.3` Step $\Delta_\ell$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`L0`** | `0.00` | `0.0000` | **`30.0 px`** | — | `30.0 px` | — |
| **`L1`** | `0.20` | `0.0689` | **`50.0 px`** | **`+20.0 px`** | `62.5 px` | `+32.5 px` |
| **`L2`** | `0.40` | `0.1758` | **`81.0 px`** | **`+31.0 px`** | `127.1 px` | `+64.6 px` |
| **`L3`** | `0.60` | `0.3419` | **`129.1 px`** | **`+48.1 px`** | `196.3 px` | `+69.2 px` |
| **`L4`** | `0.80` | `0.5997` | **`203.9 px`** | **`+74.8 px`** | `260.2 px` | `+63.9 px` |
| **`L5`** | `1.00` | `1.0000` | **`320.0 px`** | **`+116.1 px`** | `317.1 px` | `+56.9 px` |

Notice the sign of the second difference: `v4.3` peaked at `L3` and decelerated (`69.2 → 63.9 → 56.9 px`), whereas `v4.4` strictly accelerates (`20.0 < 31.0 < 48.1 < 74.8 < 116.1 px`, verified automatically in `tests/verify_demo04.py`).

### 1.2 Un-Cheatable Unseen-Reward Wait Pad (`G6_UNSEEN_LADDER`)

To test **genuine delayed gratification**—foregoing an accessible, visible, scented `1×` snack for *nothing in immediate return except the learned anticipation of a larger unseen payout*—`Demo 04.4 G6` enforces five hard invariants:

1. **Zero Food Inside Wait Pad Before Dwell Completes:** Until `wait_dwell >= delay_sec`, zero edible items exist on the Wait Pad side. The pad emits *only* the neutral Zone/Pad stereo cue `s[2..3]`, which carries zero innate caloric value.
2. **Exclusive Food Odor on the `1×` Temptation:** On `L2–L6`, the `1×` accessible snack (`+0.36`) emits the arena's **only** edible food odor `s[0..1]` and sits progressively *closer* to the organism's starting pose `(300, 300)` than the Wait Pad on `L4–L6`.
3. **Continuous Dwell with Anti-Graze Decay:** Leaving the Wait Pad early decays `wait_dwell` at `2.0×` rate (`max(0, wait_dwell - 2·dt)`), preventing boundary-bouncing exploits.
4. **Pavlovian Cue-Charging (`L0–L1`) → Leave-It Progression (`L2–L6`):**
   - `L0 (0.8 s, 2×)` and `L1 (2.2 s, 3×)` present the empty Wait Pad *alone* (zero competing snack) so the organism can first discover that holding still on the neutral `s[2..3]` cue causes unseen food to materialize.
   - `L2–L6` introduce the randomized Left/Right `1×` temptation (`far → equal → closer → closest`) while dwell ramps exponentially (`2.5 → 3.5 → 5.0 → 8.0 → 12.0 s`).
5. **Compensatory Post-`1×` Empty ITI (`18–28 s`, Rachlin / Mazur / Hayden Protocol):** Eating the `1×` snack removes the Wait Pad and pauses the next spawn for `18–28 s` (`pain = 0.0`, LIMA compliant). This guarantees that long-run caloric rate strictly favors patient waiting:

$$\frac{3 \times 0.36}{t_{\text{travel}} + t_{\text{dwell}}} \;>\; \frac{1 \times 0.36}{t_{\text{travel}} + t_{\text{ITI}}} \qquad \forall\,\ell \in \{2, \dots, 6\}$$

---

## 2. Architecture of `MVP-Full v3.2`: Serotonin-Gated Differential Anticipation

Without breaking `INV-01..07` (zero task labels, zero world cues, zero cheat clocks—everything uses anonymous `(s_t, p_t, a_t, pain_t, 5-HT)`), `MVP-Full v3.2` adds a biologically grounded **dorsal-raphe serotonin (`5-HT`) → corticostriatal long-horizon anticipation loop** inside `Block 6` (`49,907` / `63,385` / `79,044` Float64 params on `Demo 05` / `04` / `06`):

```mermaid
flowchart LR
    B0A["Block 0A · Energy Vault (E_f, E_s)"] --> SAT["Endogenous Satiety (sat)"]
    B3["Block 3 · Dorsal Raphe (5-HT Rail)"] --> P5["Patience Gate p_5HT = clip(1.15(5HT-0.2)) · sat"]
    SAT --> P5
    THAL["THAL · Sensors + Weber + Proprio"] --> XT["Compact State x_t (+ 3x Dwell Clock, p_5HT)"]
    CLK["Striatal Dwell Clock τ ∈ {1.5, 5.0, 16.0} s"] --> XT
    P5 --> XT
    XT --> VF["Fast Critic V_fast / Q_fast (H=8 = 1.44 s · Alliesthesic r_ext)"]
    XT --> VS["Slow Differential Critic V_slow / Q_slow (H=108 = 19.4 s · 2.5c - eff - r̄)"]
    SWR["19.4 s Post-Outcome Matured SWR"] --> VS
    VF --> ADD["Additive Augmentation: Q_eff = Q_fast + β_5HT · Q_slow"]
    VS --> ADD
    P5 -->|"β_5HT = mat_s · min(2.40, 3.00 · p_5HT)"| ADD
    ADD --> PLAN["TD-MPC2 H=2 + Zero-Effort Stillness Proposal (a = 0)"]
    PLAN -->|"g_ctx (5.5 Hz)"| SPINE["60 Hz B1 MOSAIC Spine + α_still = min(1, ‖g_ctx‖/0.20) + Golgi Ib"]
```

### Key Equations (`organism/python/block6_cortex.py` & `organism/js/block6_cortex.js`)

1. **Endogenous Patience Gate (`p_5HT`) & Additive Weight (`β_5HT`):**
   $$p_{5\text{HT}} = \text{clip}\!\big(1.15\,(5\text{-HT} - 0.20),\; 0,\; 1\big)\cdot \text{sat}, \qquad \beta_{5\text{HT}} = \text{mat}_s \cdot \min(2.40,\; 3.00\,p_{5\text{HT}})$$
   where $\text{mat}_s = \text{clip}(n_{\text{slow\_upd}} / 280,\; 0,\; 1)$ smoothly gates the slow critic in only after matured training updates accumulate.
2. **Unsaturated Differential Slow Target (`H_slow = 108` steps = `19.4 s`):**
   $$r_{\text{slow},t} = 2.5\,c_t - 0.0025\,\frac{\|a_t\|_2^2}{P} - \bar{r}, \qquad y_{V_{\text{slow}}} = \text{TD}_{\text{diff}}(\gamma_s = 0.992,\; \lambda_s = 0.95,\; H_{\text{slow}} = 108)$$
   where $c_t$ is raw verified physical caloric absorption (`INV-05`) and $\bar{r}$ is the slow EMA caloric rate (`α_r = 0.0015`). Transitions enter `V_slow`/`Q_slow` training **strictly after `age >= 108` steps (`19.4 s`)** so every `1×` grab's full empty ITI and every Wait Pad dwell's full `3×` burst are already realized in the replay ring!
3. **Additive Serotonin-Gated Augmentation (SAC Actor & TD-MPC2 Planner):**
   $$Q_{\text{eff}}(x, a) = Q_{\text{fast}}(x, a) + \beta_{5\text{HT}}\,Q_{\text{slow}}(x, a)$$
   With **exact 2-step Differential Bellman** lookahead for the slow world-model branch ($w_{\text{mb},s} = 0.55\,c_{\text{wm}}$, $\hat{r}_{\text{cal}} = \min(0.90, 0.55\max(0, \hat{r}))$):
   $$Q_{\text{MB}}^{\text{slow}} = (\hat{r}_{\text{cal},1} - e_1 - \bar{r}) + \gamma_s(\hat{r}_{\text{cal},2} - e_2 - \bar{r}) + \gamma_s^2 V_{\text{slow}}(\hat{x}_2)$$
4. **3-Scale Striatal Dwell Clock & Explicit Stillness Proposal:** Three leaky motor-stillness traces ($\tau \in \{1.5, 5.0, 16.0\}\text{ s}$, driven by $\mathbb{I}_{\|a\| < 0.22}$) append to $x_t$ so $V_{\text{slow}}$ can distinguish *"just arrived on empty pad"* from *"already held still for 6 s — payout imminent!"*, while the TD-MPC2 candidate set always evaluates a pure stillness trajectory ($a_1 = 0,\; a_2 = 0$).
5. **Cortical-Stillness Spinal Attenuation (`mvp_full.py` / `mvp_full.js`):** When `Block 6` commands intentional stillness ($\|g_{\text{ctx}}\|_2 < 0.20$), `B1`'s `60 Hz` spinal residual and fast OU tremor smoothly scale by $\alpha_{\text{still}} = \min(1.0,\; \|g_{\text{ctx}}\|_2 / 0.20)$, preventing involuntary micro-drift off the Wait Pad while leaving active locomotion and 7-DoF manipulation at `100%` spinal gain.

---

## 3. Engineering Forensics: Six Pathologies Diagnosed & Solved

Every design choice in `Demo 04.4` and `v3.2` came from a falsified hypothesis during development:

1. **Weber–Fechner Inversion & Scent-Stacking Falsification (`v4.3` → `v4.4`):** Auditing `v4.3` showed concave logarithmic steps rushed difficulty early and stacked `3×` food behind a transparent barrier gave `DumbChemotaxisAgent` `100%` without waiting. Moving to convex exponential ($\beta=2.2$) + empty neutral Wait Pad drove `DumbChemotaxisAgent` to **`0/120 = 0.0%`**.
2. **Homeostatic Vault-Cap Paradox:** Grounding `H_slow` on saturated alliesthesic $r_{\text{ext}}$ caused a `3×` payout to yield nearly the same reward as `1×` once blood glucose $E_f$ neared `1.0`, making `1×` beat `3×`! Grounding `H_slow` on unsaturated physical caloric absorption (`2.5·credit`) restored true `3× > 1×` magnitude sensitivity.
3. **Premature-Horizon SWR Poisoning:** Firing immediate SWR at the instant of eating `1×` updated `V_slow` *before* the `18–28 s` empty ITI had entered the replay buffer, causing `V_slow` to over-value `1×` snacks! Splitting immediate fast SWR (`update_slow=False`) from **Post-Outcome Matured SWR** (`108` steps = `19.4 s` later) cleanly separated `Empty ITI (-1.43)` vs. `Near 1× (+0.11)` vs. `On Wait Pad (+1.22..+1.55)`.
4. **Fast-Cycle `1×` Loophole (`12 s` vs. `18–28 s` Compensatory ITI):** An initial `12 s` post-`1×` ITI allowed two `1×` snacks to fit inside one `19.4 s` lookahead window! Raising ITIs to standard animal-psychology compensatory durations (`18–28 s` on `L2–L6`) closed the fast-cycle loophole cleanly.
5. **Convex Blend Crushing `Q_fast` & Missing `r_cal` Edging in `Q_mb_slow`:** Convex blending $(1 - w_s)Q_{\text{fast}} + w_s Q_{\text{slow}}$ created a Catch-22: `w_s = 0.65` trapped `s101` on `G6 L2`, while `w_s = 0.84` crushed `Q_fast` by `6×` and stalled `G1 L5`—compounded by omitting `r_cal` in `Q_mb_slow` (which penalized biting food on `G1`!). Switching to **additive augmentation** ($Q_{\text{fast}} + \beta_{5\text{HT}} Q_{\text{slow}}$) plus exact 2-step Bellman `Q_mb_slow` kept `Q_fast` at **100% full strength** everywhere while unlocking long-horizon anticipation.
6. **Impulsive Attractor Escape Threshold (`β_s = 1.65` vs. `2.40`):** When a seed first hit `1×` on `L2`, $\bar{r}$ settled near the `1×` baseline (`0.0081/step`), making $Q_{\text{slow}}(1\times) \approx 0$ (neutral rather than negative). Overcoming $Q_{\text{fast}}(1\times) \approx 1.50$ required $\beta_{5\text{HT}} > 1.40 / 1.15 \approx 1.22$; at `β_s = min(1.35, 1.65·p_5HT)` (`0.96`), `s101` stayed stuck at `3/55 (5.5%)`, whereas raising to `β_s = min(2.40, 3.00·p_5HT)` immediately flipped `s101` from `3/55 (5.5%)` → **`25/50 (50.0%)` reaching `G6 L5 (8.0 s)`** while clearing `G1` in `5.64` days!

---

## 4. Six-Seed Apples-to-Apples Benchmark Ledger (`Demo 04.4 G1 → G6`, `32` Days)

All four systems ran on the exact same `Demo 04.4` world (`lab_version="4.4"`, schedule `g1 → g6`, `32` simulated days = `288,000` ticks/seed, seeds `101..606`) strictly behind `BlackBoxAgent`.

### 4.1 Aggregate Comparison (6 Seeds, `101..606`)

| Agent / Version | `G1` Clear | Reach `L3+` *(Equal / Closer)* | Reach `L4+` *(Closer `1×`!)* | Reach `L5` *(`8.0 s`)* | Pooled Delayed / Total | Mean Seed Delayed % | Final 6 Days (`d27–d32`) | Zero-Shot `L6 (12 s)` Sated vs. Hungry |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`DumbChemotaxisAgent`** *(stateless)* | — | `0/6` | `0/6` | `0/6` | **`0 / 120 (0.0%)`** | **`0.0%`** | `0.0%` | `0%` vs. `0%` |
| **`MVP-Full v2.0`** *(subcortical)* | `6/6` | `1/6` | **`0/6`** | `0/6` | `59 / 473 (12.5%)` | `14.0%` | ~`10%` | — |
| **`MVP-Full v3.1`** *(fast `H=8` cortex)* | `6/6` | `4/6` | `1/6` | **`0/6`** | **`67 / 664 (10.1%)`** | **`10.0%`** | **`1 / 209 (0.5%)`** | `0/12 (0%)` vs. `0/3 (0%)` |
| **`MVP-Full v3.2`** *(`+ 5-HT H_slow`)* | **`6/6`** | **`5/6`** | **`4/6`** | **`1/6`** | **`134 / 271 (49.4%)`** | **`52.2%`** | **Active climbing** | **`4/20 (20%)` vs. `0/11 (0%)`** *(on `s101/s202`)* |

### 4.2 Per-Seed Breakdown (`MVP-Full v3.2` vs. `MVP-Full v3.1` vs. `MVP-Full v2.0`)

| Seed | `v3.2` `G1` Day | `v3.2` Max `G6` | **`v3.2` Delayed** | `v3.2` Zero-Shot `L6 (12 s)` (`SATED` / `HUNGRY`) | `v3.1` Max `G6` | `v3.1` Delayed *(Final 6 d)* | `v2.0` Max `G6` | `v2.0` Delayed |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`101`** | `5.64` | **`L5 (8.0 s)`** | **`25 / 50 (50.0%)`** | **`2/10 (20%, 0.79)`** / **`0/4 (0%, 0.01)`** | `L2 (2.5 s)` | `4 / 140 (2.9%)` *(`0/37`)* | `L2 (2.5 s)` | `18 / 58 (31.0%)` |
| **`202`** | `15.65` | **`L4 (5.0 s)`** | **`18 / 22 (81.8%)`** | **`2/10 (20%, 0.79)`** / **`0/7 (0%, 0.01)`** | `L3 (3.5 s)` | `12 / 110 (10.9%)` *(`0/36`)* | `L2 (2.5 s)` | `9 / 52 (17.3%)` |
| **`303`** | `17.76` | `L2 (2.5 s)` | **`5 / 13 (38.5%)`** | *(hit `L2` d24; `3/3` d30–32)* | `L3 (3.5 s)` | `22 / 120 (18.3%)` *(`0/36`)* | `L2 (2.5 s)` | `10 / 88 (11.4%)` |
| **`404`** | `8.74` | **`L4 (5.0 s)`** | **`20 / 63 (31.7%)`** | `0/12 (0%)` / `0/3 (0%)` *(`17/21` L2–3)* | `L4 (5.0 s)` | `17 / 103 (16.5%)` *(`1/35`)* | `L2 (2.5 s)` | `7 / 89 (7.9%)` |
| **`505`** | `5.47` | **`L3 (3.5 s)`** | **`23 / 38 (60.5%)`** | *(hit `L3` d26; `3/3` d32)* | `L2 (2.5 s)` | `1 / 84 (1.2%)` *(`0/30`)* | `L2 (2.5 s)` | `8 / 86 (9.3%)` |
| **`606`** | `6.50` | **`L4 (5.0 s)`** | **`43 / 85 (50.6%)`** | `0/12 (0%)` / `0/1 (0%)` | `L3 (3.5 s)` | `11 / 107 (10.3%)` *(`0/35`)* | `L3 (3.5 s)` | `7 / 100 (7.0%)` |

**Why `v3.1` Collapses to `0.5%` (`1/209`) While `v3.2` Climbs to `52.2%`:** `v3.1` only earns brief accidental delayed choices on `L2` because the Wait Pad happens to start closer than the `1×` snack (`120 px` vs. `215 px`). The moment `1×` becomes equidistant (`L3`) or closer (`L4`), `v3.1`'s fast `1.44 s` critic (`H=8`) cannot credit across a `3.5–12.0 s` empty dwell or penalize an `18–28 s` empty ITI, collapsing cleanly to impulsive `1×` grabbing (`0/37`, `0/36`, `0/36`, `1/35`, `0/30`, `0/35` on Days 27–32). `v3.2`'s matured `19.4 s` differential critic + `5-HT` patience gate directly resolves that horizon wall.

---

## 5. Non-Regression, Parity Verification & Candid Open Frontiers

### 5.1 Automated Verification & Non-Regression
- **`tests/verify_v30_block6.py`:** PASSED — Float64 gradients `_MLP=1.703e-10`, `SAC_actor=1.991e-11`, `INV-02` `(1,1,1)..(7,14,7)`, `INV-06` isolation, NREM Dohare–Sutton recycling, and active 7-DoF + Matured SWR + NREM Python ↔ JS parity **`v3.0 = 2.986e-14`**, **`v3.1 = 3.553e-15`**, **`v3.2 = 6.967e-14`** (`< 1e-9`).
- **`tests/verify_demo04.py`:** PASSED — Convex exponential `G1` accelerating-step invariant, `G6` Wait Pad zero-food-before-dwell + edge-graze decay + compensatory ITI + `DumbChemotaxisAgent == 0.0%` falsification gate, and Python ↔ JS parity **`2.731e-12 < 1e-9`** across `v4.4..v4.0`.
- **`tests/verify_blackbox_leak.py`:** PASSED — **`0` organism leaks, `0` world leaks**, arbitrary `(M, K, P)` verified across `v1.0–v3.2`.
- **Demo 04.2 (`No G4.5`) Non-Regression (`MVP-Full v3.2`, `seed=606`, `30` days):** PASSED — Cleared `G1` (`d6`), `G2` (`d8`), `G3` (`d17`), and climbed all the way to **`G4 L5`** (pure zero-bridge multi-step `2×2` / `1×1` burrow relay without any `G4.5` bridge!) by Day `30`, confirming zero regression on multi-step caching (`v2.0` remains trapped at the `2`-step wall).

### 5.2 Candid Open Frontiers
1. **Full `L6 (12.0 s)` Graduation Inside 32 Days:** While `v3.2` achieves `6/6` unseen-reward delayed gratification (`52.2%` per-seed mean, `4/6` reaching closer-temptation `L4+`, `s101` reaching `L5 8.0 s`, and zero-shot `L6 12.0 s` Sated-vs.-Hungry switching on `s101`/`s202`), **`0/6` seeds graduated full `L6 (12.0 s)` within 32 days** (and `s404`/`s606` scored `0/12` on the zero-shot `12 s` probe after only training through `L4 5.0 s`). Sustaining pure calm stillness for `12 s` right beside a `75 px` scented snack requires either longer training horizons (`45–60` days) or slightly lower cortical exploration tremor once `V_slow` confidence peaks.
2. **Analog-Compatible Local Learning (`#4` Path 2):** Blocks `0–5` and `B1`'s `60 Hz` spinal stabilizer remain 100% local and backprop-free; replacing backpropagation inside the `50k–79k`-parameter `Block 6` MLPs with Predictive Coding (`PCN`) or Equilibrium Propagation (`EqProp`) directly against this `v3.2` baseline remains the next major frontier.

---

## Primary References

- Rachlin, H. & Green, L. (1972). *Commitment, choice and self-control.* Journal of the Experimental Analysis of Behavior, 17(1), 15–22.
- Mazur, J. E. (1987). *An adjusting procedure for studying delayed reinforcement.* In Quantitative Analyses of Behavior, Vol. 5.
- Hayden, B. Y. (2016). *Time discounting and time preference in animals: A critical review.* Psychonomic Bulletin & Review, 23(1), 39–53.
- Miyazaki, K., Miyazaki, K. W., & Doya, K. (2012–2018). *Activation of dorsal raphe serotonin neurons is necessary for waiting for delayed rewards.* Journal of Neuroscience / Nature Communications.
- Sutton, R. S. & Barto, A. G. (2018). *Reinforcement Learning: An Introduction* (Differential TD / Average-Reward Formulation, §10.3–10.4).
- Dohare, S. et al. (2024). *Loss of plasticity in deep continual learning.* Nature, 632, 768–774.
