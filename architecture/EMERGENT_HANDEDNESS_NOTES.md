# Design Note 02: Emergent Motor Handedness, Rail-Subsidized Symmetry Breaking, and Bilateral Plasticity in `MVP-Full v2.0`

> **Status:** Empirical Discovery & Architecture Design Note — **Observed Live in Demo 05 (`C3` Figure-8 & `C2` Circle Orbit) on Untouched [`MVP-Full v2.0`](../paper/Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md)**  
> **Date:** December 13, 2026 · **Authors:** V. Simmons with Gemini / CorelliaLab  
> **Key Finding:** Behind a strictly left–right mirror-symmetric black-box boundary (`PortConfig(M=2, K=4, P=2)`), **45–52% of `MVP-Full v2.0` Montessori runs** spontaneously break bilateral symmetry into persistent **left-turn-dominant** or **right-turn-dominant** motor habits ("handedness"), splitting evenly across both hands (`4 vs. 4` on mirrored controls) and persisting into zero-rail `L4 Open Transfer` (`75%` same-sign retention, `r = 0.55` across `N = 40` seeds). Controlled ablations isolate the mechanism: **asymmetric 2-slot `B4` habit crystallization** subsidized by **concave outer Montessori rails** (`52%` strong handedness in `L0` Montessori vs. `9%` in `Open R+`), amplified `2×` in lobe-time asymmetry by early **`B1_ACT` `W_mot` RLS damping** (`25.5% → 12.9%` under exact symmetric `W_mot`). Crucially, whereas handedness cripples graduation in `v1.2` (`8%` vs. `83%` for symmetric seeds), `v2.0`'s option latching and `B5_LTM` turn handedness into a **calm, viable specialization (`0.88 Hz` switching vs. `1.13 Hz`, `42%` vs. `18%` early graduation)**—mirroring biological behavioral lateralization.  
> **Scope:** Exact geometric forensics of the observed Demo 05 Figure-8 trace, multi-seed statistical evidence across `v2.0 / v1.2 / v1.1`, causal ablations, biological lateralization parallels, and falsifiable world-side & organism-side design implications. **Zero changes to `organism/` are proposed without a downstream failure gate.**

---

## 1. The Observation & Geometric Plot Twist

During live observation of **Demo 05 (`PrecisionLabWorld`, `C3` Figure-8 Groove `±28 px`, Montessori mode)** running **`MVP-Full v2.0`**, an unexpected macroscopic asymmetry appeared on a strictly symmetric 2-wheel agent:

- On the **left circle** of the Figure-8, the trajectory glided cleanly around the **outer** rail with almost zero corrective maneuvers.
- On the **right circle**, the exact same organism hugged the **inner** rail tightly and executed **five rhythmic, triangular outward 3-point K-turns** right at every checkpoint (`cp 6 → 10`).

At first glance, smooth traversal of the left lobe paired with awkward spiky corrections on the right lobe looks like *"right-handedness"* (fluency on clockwise right turns, difficulty on counter-clockwise left turns). Inspecting the exact coordinate conventions of [`worlds/precision_lab/js/world.js`](../worlds/precision_lab/js/world.js#L239-L254) and [`worlds/precision_lab/python/world.py`](../worlds/precision_lab/python/world.py#L276-L292) reveals a **striking geometric inversion**:

### 1.1 Exact Screen-Frame vs. Ego-Frame Chirality

Because HTML5 Canvas has $+x$ pointing right and $+y$ pointing **downward**, increasing heading angle $\theta$ ($\omega > 0$) rotates **clockwise** on screen, which is an **ego-right turn** from the agent's own heading:

| Figure-8 Lobe | Checkpoints (`_c3Point`) | Screen Rotation | Required Ego Turn | Agent's Left-Hand Wall | Agent's Right-Hand Wall |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Left Lobe** (`cx = 215`) | `cp 0 → 5` | **Clockwise (CW)** | **Right turn** ($\omega > 0$) | **Outer rail** (`R + 28 = 113 px`, *concave*) | Inner rail (`R - 28 = 57 px`, *convex*) |
| **Right Lobe** (`cx = 385`) | `cp 6 → 11` | **Counter-clockwise (CCW)** | **Left turn** ($\omega < 0$) | **Inner rail** (`R - 28 = 57 px`, *convex*) | Outer rail (`R + 28 = 113 px`, *concave*) |

Look at *which rail* the observed agent was pressed against on both halves of the Figure-8:
- **Left (CW) lobe:** pressed against the **outer** rail (`+28 px`) → to the agent's **LEFT**.
- **Right (CCW) lobe:** pressed against the **inner** rail (`-28 px`) → **ALSO** to the agent's **LEFT**.

In other words, the agent's dominant forward motor habit actually pulled **ego-LEFT ($\omega < 0$, CCW)**—not right! The visual asymmetry between the two lobes is an emergent interaction between a **one-handed steering habit** and **rail curvature sign**:

1. **The Concave Outer-Rail "Bobsled Effect" (Off-Hand Lobe Looks Effortless):** On the CW (right-turn) lobe, a left-pulling or straight-biased forward chord drifts outward into the **concave outer rail** (`R = 113 px`). Because the Montessori guide rail in [`world.js:548–553`](../worlds/precision_lab/js/world.js#L548-L553) smoothly projects $(x, y)$ radially back onto the corridor edge with `pain = 0.0`, the concave outer rail physically deflects the chassis clockwise around the entire lobe for free—no sharp right turn required, no wedging, no K-turns.
2. **Convex Inner-Rail Nose Wedging & 3-Point K-Turns (Dominant-Hand Lobe Looks Spiky):** On the CCW (left-turn) lobe, that *exact same* left-turn dominance over-steers the agent inward into the **convex inner rail** (`R = 57 px`). Because radial position projection does **not** rotate heading $\theta$, continued $\omega < 0$ rotates the agent's nose **inward toward the circle center** (`46–48%` of right-lobe ticks on matching seeds `606` and `445` have $\hat{h} \cdot \hat{r}_{\text{out}} < -0.5$). Near each checkpoint (`rad = 85 px`), scent progress stalls (`dV ≤ 0`), prompting `B4` to fire its secondary pivot/reverse chord (`#2` or a reverse-turn slot), swinging the body outward into the green centerline band (`|err| < 18 px`) to clip the `32 px` checkpoint radius and re-align—leaving a crisp triangular cusp at every checkpoint.

```mermaid
flowchart TD
  HABIT["Asymmetric B4 Habit — e.g. Slot #8 Fwd+Left (+0.69, -0.40) + Slot #2 Spin-Right (0.00, +0.80)"]
  HABIT --> LEFT["Left Lobe · CW / Ego-Right Turn Needed"]
  HABIT --> RIGHT["Right Lobe · CCW / Ego-Left Turn Needed"]

  LEFT --> CONCAVE["Left drift presses chassis into CONCAVE Outer Rail (R = 113 px)"]
  CONCAVE --> BOBSLED["Zero-pain radial slide bends path CW automatically — looks silky smooth"]

  RIGHT --> CONVEX["Left turn over-steers chassis into CONVEX Inner Rail (R = 57 px)"]
  CONVEX --> WEDGE["Radial projection leaves theta unrotated -> nose wedges inward (46-48% of ticks)"]
  WEDGE --> KTURN["Checkpoint stall fires secondary pivot/reverse chord -> rhythmic outward 3-point K-turns"]

  style HABIT fill:#1e293b,stroke:#10b981,color:#f8fafc
  style BOBSLED fill:#064e3b,stroke:#10b981,color:#f8fafc
  style KTURN fill:#7c2d12,stroke:#f59e0b,color:#fff
```

> **Coordinate Transparency Note (Purely Cosmetic UI Detail):** In [`world.js:431–434`](../worlds/precision_lab/js/world.js#L431-L434), olfactory sensor `s[0]` is sampled at $\theta + 0.48\text{ rad}$ and `s[1]` at $\theta - 0.48\text{ rad}$, whereas the canvas renderer in [`demos/precision-lab/index.html:1529`](../demos/precision-lab/index.html#L1529) draws the two decorative yellow antenna dots at `[-0.48, s[0]]` and `[+0.48, s[1]]`. Because the organism receives strictly anonymous sensor indices (`INV-01`) and world physics is 100% mirror-symmetric across `±0.48 rad`, this visual-only dot swap has zero causal effect on steering or handedness.

---

## 2. Reproducible Case Studies & Multi-Seed Statistical Evidence

### 2.1 Handedness Metric Definitions

On `C3` Figure-8 (`R = 85 px`), let $e_r(t) = r(t) - R$ be the signed radial offset from the active lobe's centerline (`+` outside, `-` inside), with $\bar{e}_L$ on the CW (left) lobe and $\bar{e}_R$ on the CCW (right) lobe, and $T_L, T_R$ the active ticks spent on each lobe:

$$A_{\text{rad}} = \frac{\bar{e}_L - \bar{e}_R}{2} \text{ (px)}, \qquad A_{\text{time}} = \frac{T_L - T_R}{T_L + T_R} \in [-1, 1]$$

- **$A_{\text{rad}} > +5\text{ px}$ (CCW / ego-left-turn dominant):** rides outside on the CW lobe ($\bar{e}_L > 0$) and inside on the CCW lobe ($\bar{e}_R < 0$).
- **$A_{\text{rad}} < -5\text{ px}$ (CW / ego-right-turn dominant):** exact mirror image — rides inside on the CW lobe ($\bar{e}_L < 0$) and outside on the CCW lobe ($\bar{e}_R > 0$).
- **Strong handedness threshold:** $|A_{\text{rad}}| > 6\text{ px}$ or $|A_{\text{time}}| > 20\%$.

### 2.2 Five Reproducible `MVP-Full v2.0` Case Studies (`Solo C3 L0`: Montessori vs. Open $R^+$)

Running the exact same seeds under **Montessori** (`±28 px` rails) versus **Open Arena (Pure $R^+$, zero rails)** demonstrates both mirror-image handed pairs and immediate bilateral recovery when rails are removed:

| Seed | Regime | $\bar{e}_L$ (CW) | $\bar{e}_R$ (CCW) | $A_{\text{rad}}$ | $A_{\text{time}}$ | Inward Nose (`L / R`) | Dominant Top-2 `B4` Chords `[b_fwd, b_ω]` (% of ticks) | Behavioral Phenotype |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **`606`** | Montessori | `+8.0 px` | `-16.9 px` | **`+12.4 px`** | `+29%` | `24% / 46%` | `#8 [+0.72, -0.40]` (`61%`) + `#2 [0.00, +0.78]` (`33%`) | **Left-turn dominant** (matches live screenshot) |
| **`606`** | Open $R^+$ | `+4.3 px` | `+6.1 px` | `-0.9 px` | `-11%` | `35% / 31%` | `#4 [+0.68, +0.42]` (`57%`) + `#9 [+0.40, -0.65]` (`42%`) | **Bilateral recovery** (recruits both forward turns) |
| **`445`** | Montessori | `+11.2 px` | `-17.2 px` | **`+14.2 px`** | `+43%` | `24% / 48%` | `#8 [+0.65, -0.38]` (`67%`) + `#2 [+0.02, +0.79]` (`30%`) | **Left-turn dominant** (`#8 + #2` lock-in) |
| **`445`** | Open $R^+$ | `-0.4 px` | `-2.1 px` | `+0.9 px` | `-19%` | `20% / 34%` | `#4 [+0.70, +0.36]` (`58%`) + `#9 [+0.43, -0.72]` (`36%`) | **Bilateral recovery** |
| **`428`** | Montessori | `-19.1 px` | `+14.1 px` | **`-16.6 px`** | `-60%` | **`51% / 20%`** | `#4 [+0.71, +0.39]` (`69%`) + `#3 [-0.01, -0.81]` (`27%`) | **Exact mirror image — Right-turn dominant!** |
| **`428`** | Open $R^+$ | `-1.9 px` | `+8.3 px` | `-5.1 px` | `-6%` | `31% / 44%` | `#9 [+0.42, -0.68]` (`55%`) + `#5 [+0.38, +0.69]` (`34%`) | **Bilateral recovery** |
| **`202`** | Montessori | `+23.1 px` | `-4.8 px` | **`+14.0 px`** | `+2%` | `9% / 23%` | `#0 [+0.85, +0.04]` (`60%`) + `#9 [+0.41, -0.69]` (`23%`) | **Straight + Left rail-rider** (`56%` outer-rail bobsled) |
| **`202`** | Open $R^+$ | `-1.4 px` | `0.0 px` | `-0.7 px` | — | `28% / 0%` | `#5 [+0.43, +0.69]` (`54%`) + `#8 [+0.71, -0.41]` (`46%`) | **Bilateral recovery** |
| **`404`** | Montessori | `-14.4 px` | `-13.8 px` | `-0.3 px` | `-2%` | `29% / 29%` | `#5 [+0.47, +0.68]` (`50%`) + `#9 [+0.41, -0.69]` (`50%`) | **Naturally ambidextrous control** |
| **`404`** | Open $R^+$ | `-1.9 px` | `+1.9 px` | `-1.9 px` | `-4%` | `35% / 32%` | `#5 [+0.45, +0.69]` (`50%`) + `#9 [+0.41, -0.65]` (`50%`) | **Naturally ambidextrous control** |

### 2.3 Controlled 4-Arm Benchmark (`N = 24` Identical Seeds, `Solo C3 L0 → L4`, 45,000 Ticks) & Cross-Task Verification

All four arms share the identical deterministic seed grid (`seed = 100 + 37·i`, `i = 0..23`), supplemented by a 40-seed long-horizon `L0 → L4` persistence sweep (`120,000` ticks = `13.3` sim days), a 12-seed `Full C1 → C2 → C3` transfer check, and a 12-seed `C2` Circle Orbit (alternating CW/CCW laps) check:

| Benchmark Arm | Horizon / Scope | `L0` Split (`CCW / CW`) | `L0` Strong Handedness | `L0` Mean `\|A_rad\|` / `\|A_time\|` | `L0` Asym. Top-2 Pair | `L4` Open Strong Handedness (`CCW / CW`) | `L4` Mean `\|A_rad\|` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`v2.0` Montessori (`Solo C3`)** | `N = 24`, `45k` ticks | `7 / 4` (`n=23`) | **52%** (`12/23`) | `5.38 px` / `15.7%` | `15/23` (`65%`) | `33%` (`5/15`; `1 / 5`) | `5.87 px` |
| **`v2.0` Open $R^+$ (`Solo C3`)** | `N = 24`, `45k` ticks | `0 / 3` (`n=23`) | **9%** (`2/23`, **5.8× lower**) | `2.77 px` / `5.5%` | `10/23` (`43%`) | `38%` (`6/16`; `4 / 3`) | `6.03 px` |
| **`v1.2` Montessori (`Solo C3`)** | `N = 24`, `45k` ticks | `6 / 4` (`n=24`) | **50%** (`12/24`) | `5.37 px` / `17.0%` | `23/24` (`96%`) | `25%` (`3/12`; `3 / 0`) | `3.99 px` |
| **`v1.1` Montessori (`Solo C3`)** | `N = 24`, `45k` ticks | `9 / 5` (`n=24`) | **58%** (`14/24`) | `6.22 px` / `20.2%` | `22/24` (`92%`) | `50%` (`6/12`; `4 / 3`) | `7.34 px` |
| **`v2.0` Montessori (Longitudinal)** | **`N = 40`, `120k` ticks** | `13 / 8` (`n=40`) | **45%** (`18/40`) | `6.23 px` / `17.0%` | — | **40%** (`14/35`; `11 / 7`) · **`75%` same-sign (`r = 0.55`)** | **`7.69 px`** |
| **`v2.0` Montessori (`Full C1→C2→C3`)** | `N = 12`, `225k` ticks | **`3 / 4`** (`n=11`) | — | — | — | `3 / 2` (`n=8`) | — |
| **`v2.0` Montessori (`C2` Circle)** | `N = 12`, CW↔CCW laps | `2 / 4` (`n=12`) | **50%** (`6/12`) | — | — | — | — |

Three statistical facts stand out immediately:
1. **Spontaneous, Not Hard-Coded:** Handedness appears in *both* directions across `C3`, `Full C1 → C2 → C3` (`3 vs. 4`), and alternating-direction `C2` Circle Orbit (`2 vs. 4`), with `50%` strong handedness even on `C2` (`seed=285` locks into `#8 + #2`, `A_rad = +13.3 px`, `A_time = +32%`; `seed=322` breaks the opposite way at `A_rad = -19.6 px`).
2. **Montessori Accelerates Early Symmetry Breaking `5.8×`:** Under identical seeds in `L0`, Montessori raises strong handedness from `9%` (`Open R+`) to `52%`. Yet even in **pure zero-rail `Open R+`**, **`38%` (`6/16`)** of `v2.0` agents still drift into strong handedness by `L4` (`|A_rad| = 6.03 px`, splitting `4 CCW / 3 CW`), proving that the rails *subsidize* an intrinsic symmetry-breaking attractor already present in `B4` habit consolidation.
3. **Longitudinal Persistence Beyond the Scaffold:** In the 40-seed 13.3-day sweep (`35/40` reaching `L4`), **75% (`12/16`)** of `L0`-handed agents retain the exact same handedness sign once rails vanish at `L4` (`r = 0.549`), and mean radial asymmetry widens slightly from `6.23 px → 7.69 px` once physical containment is removed.

---

## 3. Causal Ablation Autopsy: What Drives Handedness (and What Doesn't)

To avoid attributing handedness to the wrong subsystem, we ran four targeted causal ablations on `N = 20` seeds (`Solo C3 L0`, `12,000` ticks, `v2.0`):

| Ablation Condition (`N = 20`, `Solo C3 L0`) | Seeds ≥ 1 Loop | `CCW / CW` | Strong Handedness | Asym. Top-2 Pair | Mean `\|A_rad\|` | Mean `\|A_time\|` | Causal Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`v2.0` Montessori (Baseline)** | `17/20` | `3 / 5` | **65%** (`11/17`) | `12/17` (`71%`) | `5.79 px` | `25.5%` | Reference baseline |
| **Ablation A — Disable `B5_LTM` Recall** (`Q_epi = 0`) | `12/20` | `3 / 3` | **67%** (`8/12`) | `8/12` (`67%`) | `6.73 px` | `26.2%` | **Falsified as origin:** `B5_LTM` accelerates loop acquisition (`17` vs. `12`) and locks in transitions, but does *not* create `L0` handedness |
| **Ablation B — Exact Symmetric `W_mot`** (`[[0.5,-0.5],[0.5,0.5]]`) | `12/20` | `2 / 2` | **58%** (`7/12`) | `7/12` (`58%`) | `4.65 px` | **`12.9%` (`-49%`)** | **Confirmed secondary amplifier:** `B4` still breaks symmetry (`58%`), but removing early `W_mot` skew cuts lobe-time asymmetry **in half**! |
| **Ablation C — Mirrored `CCW`-First `C3`** (Right lobe first) | `17/20` | **`4 / 4`** | **47%** (`8/17`) | — | — | — | **Confirmed zero intrinsic chirality:** exact `4 vs. 4` (`50/50`) split |
| **Ablation D — Remove Montessori Rails** (`Open R+`) | `17/20` | `0 / 2` | **18%** (`3/17`, **3.6× lower**) | `6/17` (`35%`) | `3.12 px` | `8.9%` | **Confirmed primary environmental subsidy:** removing concave outer rails slashes early handedness `3.6–5.8×` |

### Mechanistic Synthesis (Four-Layer Causal Loop)

```mermaid
flowchart LR
  C1["Layer 1 · Primary Driver<br/>B4 Asymmetric 2-Slot Crystallization — Trial-0 SWR stamps first viable pair (#8+#2, #4+#3, or #0+#9)"] --> HAND["Emergent Motor Handedness<br/>(45-52% L0 -> 40% L4 Persistence)"]
  C2["Layer 2 · Environmental Subsidy<br/>Concave Outer Montessori Rail — zero-pain radial slide bends off-hand lobe free (5.8x L0 boost)"] --> HAND
  C3["Layer 3 · Secondary Amplifier<br/>B1_ACT Scalar mot_conf > 0.95 Freeze — 98% RLS damping preserves early CPG wheel-gain skew (2x lobe-time asym)"] --> HAND
  C4["Layer 4 · v2.0 Stabilizer<br/>Low NoiseFlip (8.7%) + 0.50s Latch + B5_LTM — turns 1-handed pair into calm 0.88 Hz gait (vs. v1.2 stall)"] --> HAND

  style HAND fill:#1e293b,stroke:#a855f7,color:#f8fafc
```

1. **Primary Cause — `B4` Asymmetric 2-Slot "Good Enough" Crystallization:** In `P = 2`, [`_init_slot_prototypes`](../organism/python/mvp_full.py#L365-L398) seeds `12` balanced motor chords: `4` cardinals (`#0` straight, `#1` reverse, `#2` spin-right, `#3` spin-left) and `8` diagonals (`#4/#5` fwd+right, `#8/#9` fwd+left, plus `4` reverse diagonals). A 2D track does *not* require a symmetric mirror pair (`#4 + #8` or `#5 + #9`)—any spanning 2-chord pair like `#8` (fwd+left) + `#2` (spin-right) can reach every checkpoint. Whichever viable pair happens to collect the first `neuropod_credit = 0.18` payouts on Trial 0 gets stamped into `W_d1` by `B5` awake reverse SWR. Even with exact ground-truth symmetric `W_mot` and zero `B5_LTM`, **`58–67%` of seeds still break symmetry** through this mechanism alone.
2. **Primary Environmental Subsidy — Concave Outer Montessori Rails:** In `Open R+`, an asymmetric pair like `#8 + #2` drifts wide off the CW lobe and misses checkpoints unless the agent recruits a second forward-turning chord (`#4` or `#5`). Under Montessori `±28 px` rails, however, the concave outer rail silently guides the off-hand lobe with `pain = 0.0` and `rad_err = 28 px ≤ max_err (42 px)`—directly rewarding one-handed rail riding.
3. **Secondary Amplifier — Early Scalar `W_mot` RLS Damping (`mot_conf > 0.95`):** In [`_step_b1_sensorimotor_update`](../organism/python/mvp_full.py#L1157-L1169), once the *scalar* Frobenius norm $\sqrt{\sum W_{\text{mot}}^2} / 0.55$ exceeds `0.95`, RLS updates are damped `98%` (`0.98 * saved + 0.02 * updated`). Because endogenous CPG oscillators use incommensurate frequencies (`cpg_freq = [0.52, 0.83]`) and early exploration excites left and right wheels unevenly, `W_mot` can freeze slightly skewed (e.g., `[[0.33, -0.24], [0.47, 0.51]]` on `Seed 606` vs. true `[[0.50, -0.50], [0.50, 0.50]]`). When `B1_ACT` solves $(W_{\text{mot}} W_{\text{mot}}^\top + 0.07 I)\,u = W_{\text{mot}} g$, that calibration skew injects a steady turning offset even on a straight command—accounting for **half** of the observed lobe-time asymmetry (`25.5% → 12.9%` in Ablation B).
4. **Why `v2.0`'s Handedness Looks So Clean (and Low `G_m` Norm on `C3`):** On `C3` Montessori, per-mode `B1` continuous reflex norms stay small (`‖G_m‖ ≈ 0.18` in Paper 15 §7.1, versus `0.74` on `C1 Open` and `1.04` on `Demo 06`) because `B4` chord switching already produces steady `dV > 0`. Meanwhile, `v2.0`'s halved `NoiseFlip` (`8.7%` vs. `15.1%` in `v1.2`), `0.50 s` U-shaped option latch, `+0.18` progress hysteresis, and `B5_LTM` `1.25×` sequence recall stabilize the chosen asymmetric pair into a crisp, repeatable gait instead of letting random noise continually re-roll into unused chords.

---

## 4. Bug or Feature? The Lateralization Trade-Off Across `v1.1`, `v1.2`, and `v2.0`

Splitting our `N = 24` controlled Montessori runs by whether each seed broke symmetry in `L0` uncovers a striking architectural inversion between discrete-chatter controllers (`v1.1 / v1.2`) and `v2.0`:

| Version (`Solo C3` Montessori, `N = 24`, 5-Day / `45k`-Tick Window) | Subgroup (`L0`) | Early Graduation (`≤ 45k` ticks) | `L0` Mean `\|err\|` | `L0` Switching Freq (`SwHz`) | Interpretation |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`MVP-Full v1.1`** | Handed (`n=14`) | `3/14` (`21%`) | `19.9 px` | `1.39 Hz` | Mild drag; symmetric seeds graduate `2.8×` more often |
| | Symmetric (`n=10`) | **`6/10` (`60%`)** | `14.2 px` | `1.43 Hz` | |
| **`MVP-Full v1.2`** | Handed (`n=12`) | **`1/12` (`8%`)** | `19.3 px` | `1.32 Hz` | **Handedness stalls graduation (`10×` worse than symmetric!)** |
| | Symmetric (`n=12`) | **`10/12` (`83%`)** | `13.4 px` | `1.25 Hz` | |
| **`MVP-Full v2.0`** | **Handed (`n=12`)** | **`5/12` (`42%`)** | `18.8 px` | **`0.88 Hz` (`-22%`)** | **Calm, viable lateralized specialization!** |
| | Symmetric (`n=11`) | `2/11` (`18%`) | `13.7 px` | `1.13 Hz` | Tighter centerline, higher zig-zag switching cost |

**Why the inversion happens:**
- A **symmetric** agent (`#5 + #9` or `#4 + #8`) stays closer to the dashed centerline (`13.4–13.7 px` error) by alternating continuously between left-curving and right-curving chords (`1.13–1.43 Hz`).
- In **`v1.2`**, an asymmetric handed pair suffers under high-frequency discrete re-selection (`1.32 → 2.16 Hz` by `L4`) with no continuous reflex or episodic transition support, stalling `11/12` handed seeds before `45k` ticks.
- In **`v2.0`**, option latching and `B5_LTM` let a handed agent commit to its dominant chord for long stretches (`61–69%` single-slot dominance), slashing switching frequency **`-22%` (`0.88 Hz` vs. `1.13 Hz`)**—the calmest control regime measured—and graduating *faster* inside the 5-day window (`42%` vs. `18%`), trading `+5.1 px` of radial precision for reduced bilateral decision competition.

### Biological Parallel: Behavioral Lateralization Without Genetic Chirality

In comparative neuroethology, individual-level handedness and paw preference frequently emerge on anatomically symmetric limbs and nervous systems—classic mouse paw-preference studies (Collins, 1968, 1985) and vertebrate lateralization syntheses (Vallortigara & Rogers, 2005; Rogers, Vallortigara & Andrew, 2013) show that committing early to one dominant motor synergy **reduces bilateral neural competition, lowers switching latency, and stabilizes execution** even when both limbs are equally capable. In an autopoietic organism whose objective is energetic viability rather than aesthetic geometric symmetry, spontaneous handedness is a natural **satisficing attractor**, not an implementation bug.

---

## 5. Design Implications & Candidate Levers (Curriculum vs. Architecture)

Whether emergent handedness should be **celebrated** or **corrected** depends on the downstream task. On wheeled foraging, handedness is harmless or mildly beneficial (`0.88 Hz` calm tracking; `6/6` graduation in Paper 15's 25-day Demo 05 benchmark). On precision bilateral robotics or dexterous multi-finger manipulation (e.g., symmetrical tool alignment or alternating CW/CCW twisting in future extensions of Demo 06), persistent off-hand awkwardness or skewed `W_mot` calibration could become a real bottleneck.

Following [Design Note 01](./FUTURE_MEMORY_NOTES.md)'s **curriculum-first, non-mutating decision gate**, candidate interventions cleanly separate into world-side and organism-side levers:

| Layer | Candidate Intervention | Preserves `INV-01` & LIMA Ethics? | Expected Effect (Falsifiable Prediction) | Priority / Gate |
| :--- | :--- | :---: | :--- | :--- |
| **World-Side (Curriculum)** | **Interleaved Open-Arena Curveballs (`20–30%` zero-rail trials in `L0–L1`)** + randomized CW-first / CCW-first `C3` starts | Yes (0 brain edits, 0 pain) | Removes the early concave-rail bobsled subsidy while preserving Montessori safety; cuts `L0` handedness from `~52%` toward `< 25%` | **First lever** if bilateral precision is desired in Demo 05 |
| **World-Side (Physics)** | **Gentle Tangential Rail Drag on Montessori Contact** (e.g., `v_fwd *= 0.85` while pressed on rail, still `pain = 0.0`) or tighter `L0–L1` `max_err` (`≤ 20 px`) | Yes (0 pain; matches physical friction against a real wooden groove!) | Makes rail-riding strictly slower than centerline steering so the organism naturally recruits bilateral forward turns instead of bobsledding | **Clean physics upgrade** if realistic groove friction is wanted |
| **Organism-Side (`B1_ACT`, Future `v2.1`)** | **Per-Actuator / Covariance-Gated `W_mot` RLS Damping** (gate the `98%` freeze on `max_i P_mot[i][i] < thresh` instead of scalar `‖W_mot‖_F > 0.52`) | Yes (100% embodiment-agnostic, scales to any $M, P$) | Prevents one strongly excited actuator from freezing RLS before the mirror actuator calibrates; Ablation B predicts **`~50%` cut in lobe-time asymmetry (`25.5% → 12.9%`)** with zero regression on Demos `01–06` | **High-value hygiene fix** for `v2.1` (benefits high-DoF hands in Demo 06 too!) |
| **Organism-Side (`B1` MOSAIC, Future `v2.1`)** | **Continuous `G_m` Steering Maturity** (diagnose why `‖G_m‖` stays `0.18` on `C3` vs. `0.74` on `C1` & `1.04` on `Demo 06`) | Yes (embodiment-agnostic) | Stronger proportional steering inside `G_m` lets even a single forward mode (`#0`) track *both* CW and CCW curves smoothly, reducing reliance on discrete left/right chord pairs | **Research probe** for `v2.1` continuous control |
| **Explicit Non-Intervention** | **Do NOT inject artificial bilateral symmetry regularizers into `B4`** | — | Preserves authentic autopoietic symmetry breaking and avoids encoding bipedal/wheeled left–right assumptions that violate `INV-02` on asymmetric or odd-DoF bodies (like 3-finger hands!) | **Hard guardrail** |

> **Why Per-Actuator `W_mot` Gating Matters Beyond Demo 05:** In **Demo 06 (`M = 7, P = 7`)**, the same scalar `‖W_mot‖_F / 0.55 > 0.95` check can trip as soon as *any* 2–3 fingers move vigorously, damping RLS calibration on slower-moving effectors (such as the wrist or thumb tangential axis) by `98%` before they finish exploring! Thus, investigating emergent handedness on a simple 2-wheel figure-8 unexpectedly surfaced a **general, embodiment-agnostic `B1_ACT` calibration improvement** relevant to arbitrary $M$-actuator bodies.

---

## 6. Reproducing & Observing Handedness Live in Demo 05

Anyone can verify spontaneous handedness, mirror-image symmetry breaking, and the Montessori-vs.-Open contrast directly in **[Demo 05 (`demos/precision-lab/`)](../demos/precision-lab/)**:

1. Select **`Organism: MVP-Full v2.0 (Continuous + LTM)`**, **`Preset: Solo C3 Figure-8`**, **`Feedback: Montessori (0-Pain Rails)`**, and speed `10×` or `20×`.
2. Open the **Read-Only Organism Observer** panel and watch the **Block 4 · 12 Motor Chords & 2D Drift Map** (`X = Turn ω`, `Y = Fwd Speed`):
   - **`Seed 606`** *(Left-turn dominant)*: Watch `#8` (upper-left quadrant, Fwd+Left) and `#2` (far-right cardinal, Spin-Right) light up to utility `1.50` while the left (CW) lobe rides the outer rail and the right (CCW) lobe hugs the inner rail with periodic pivots.
   - **`Seed 202`** *(Straight + Left rail-rider)*: Watch `#0` (top cardinal `+Fwd`) bobsled around the left lobe's outer rail (`+23 px`) while `#9` (Sharp-Left) drives the right lobe.
   - **`Seed 404`** *(Naturally ambidextrous)*: Watch the mirror-symmetric `#5` + `#9` pair flash evenly across both lobes (`50% / 50%`, `|A_rad| = 0.3 px`).
3. Keep **`Seed 606`** selected and switch **`Feedback: Open Arena (Pure R+)`**: within the first two loops, the `#8 + #2` one-handed lock-in vanishes and the 2D chord map lights up a bilateral `#4 + #9` forward-turning pair across the vertical `+Fwd` axis.

---

## Primary References

- **Collins, R. L. (1968).** On the inheritance of handedness: I. Laterality in inbred mice. *Journal of Heredity*, 59(1), 9–12.
- **Collins, R. L. (1985).** On the inheritance of direction and degree of asymmetry. In S. D. Glick (Ed.), *Cerebral Lateralization in Nonhuman Species* (pp. 41–71). Academic Press.
- **Rogers, L. J., Vallortigara, G., & Andrew, R. J. (2013).** *Divided Brains: The Biology and Behaviour of Brain Asymmetries*. Cambridge University Press.
- **Vallortigara, G., & Rogers, L. J. (2005).** Survival with an asymmetrical brain: Advantages and disadvantages of cerebral lateralization. *Behavioral and Brain Sciences*, 28(4), 575–589.
- **Wolpert, D. M., & Kawato, M. (1998).** Multiple paired forward and inverse models for motor control. *Neural Networks*, 11(7–8), 1317–1329.
- **CorelliaLab Companion Documents:** [Paper 14 (`Behavioral_Forensics_Negative_Feedback_Motor_Hygiene.md`)](../paper/Behavioral_Forensics_Negative_Feedback_Motor_Hygiene.md) · [Paper 15 (`Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md`)](../paper/Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md) · [Design Note 01 (`FUTURE_MEMORY_NOTES.md`)](./FUTURE_MEMORY_NOTES.md)
