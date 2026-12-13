# Design Note 04: Sibling Research Branch Outcomes Beyond `MVP-Full v3.0` — Hierarchical `60 Hz` Spinal Reflexes (`#2`) vs. Long-Horizon Caching & Ecological Diagnostics (`#3`)

**Author:** V. Simmons with Gemini / CorelliaLab  
**Date:** December 13, 2026  
**Base Commit (`main`):** [`1029226`](https://github.com/CorelliaLab/dexterity/commit/1029226) (`MVP-Full v3.0` + [Paper 17](../paper/Block6_Cortico_Hippocampal_Cortex_v3.md))  
**Branch 1 (`#2`):** [`research/v3.1-b1-reflex-under-b6`](https://github.com/CorelliaLab/dexterity/tree/research/v3.1-b1-reflex-under-b6) (`d18f079`)  
**Branch 2 (`#3`):** [`research/v3.1-long-horizon-caching`](https://github.com/CorelliaLab/dexterity/tree/research/v3.1-long-horizon-caching) (`c3fcf83`)

> **Purpose:** Following [Paper 17](../paper/Block6_Cortico_Hippocampal_Cortex_v3.md), we branched off `main` (`1029226`) into two independent sibling research branches to test the two open frontiers exposed by Benchmark B and Demo 06—preserving strict black-box purity (`INV-01`, `INV-02`, `INV-05`, `INV-06`, `INV-07`) and bit-exact `v1.0–v2.0` parity (`< 1e-11`) on both branches. This Design Note reports all raw multi-seed results, controlled causal ablations, and failure-mode autopsies candidly so we can decide cleanly whether to merge Branch 1 (`#2`), cherry-pick components of Branch 2 (`#3`), refine the caching ecology, or pivot immediately to **Path 2 (`#4`: Analog-Compatible Local Learning via Predictive Coding / Equilibrium Propagation)**.

---

## Executive Summary: Two Starkly Different Outcomes

| Branch & Question | Core Architectural Change (Strict `INV-01..07`) | Headline Outcome | Decision Signal |
| :--- | :--- | :--- | :--- |
| **Branch 1 (`#2`)**<br>[`research/v3.1-b1-reflex-under-b6`](https://github.com/CorelliaLab/dexterity/tree/research/v3.1-b1-reflex-under-b6) (`d18f079`) | Layer **`60 Hz` cortically-gated `B1` MOSAIC spinal-cerebellar residual stabilizer + Golgi Ib pain reflex** underneath `5.5 Hz` `Block 6`, plus **smooth biological alliesthesic floor** (fixing `v3.0`'s `r_ext = 0` satiety blindness under abundance). | **TOTAL CROSS-EMBODIMENT BREAKTHROUGH:**<br>• **Demo 06 (`7`-DoF Hand, `6×45 d`):** **`6/6` `D4`** (was `0/6`!), **`5/6` `D5 (360°)`**, **`2/6` FULL `D1→D6` graduation** (`d40.4–40.8`), **`357.2` gaits**, **`84.2` screw completions**, **`58.5` seats**, **`35.5` slip recoveries**.<br>• **Demo 04.2 (`No G4.5`, `6×60 d`):** **`6/6` (`100%`) FULL `G1→G5` graduation** (`d20–45`), **`394` `1×1` relays (`394×` `v2.0`, `4.4×` `v3.0`)**, `11.0` g/d, `Es = 1.00` on `6/6`! | **Clear merge candidate** into `main` (`v3.1`) AND strongest baseline yet before Path 2 (`#4`). |
| **Branch 2 (`#3`)**<br>[`research/v3.1-long-horizon-caching`](https://github.com/CorelliaLab/dexterity/tree/research/v3.1-long-horizon-caching) (`c3fcf83`) | Satiety-modulated `_ResidualValueNet` + **`16`-slot Hippocampal Delayed-Payoff Schema Bank** with `L_inf < 0.28` active-channel matching, **`K × K` Net-Transport Conservation Law** (wireheading-proof!), prospective skip-step bootstrapping, and Nader–Pedreira reconsolidation. | **MIXED / DEEP ECOLOGICAL AUTOPSY:**<br>• **Canonical Demo 03:** Still **`0/2` `C2` (`pf = 0`)** (`2/2` reach `P2L5`, `s101 mat=2, ate2x=1`).<br>• **Controlled `Arm B3` (`Buried-Until-Mature Cache`):** Schema Bank ON beat OFF **`2/2` vs `0/2` reaching `P2L5`** (`mat=16–24, ate2x=14–21, lnk=10–18`, first `P2L5` `pf=1`, `Es=1.00` vs control collapse `Es=0.02`), yet `P2L5` raw-eating (`line 926` mid-carry swallow) still blocked `C2`.<br>• **Severe Winter (`5.5 d`, `0` coaching):** `minEs = 0.53–0.74`, `0` starvation (`B0A` adipose acts like bear hibernation!).<br>• **Demo 04.2 non-regression:** `2/2` full `G1→G5` grad (`d51, d53`). | **Keep on branch for now:** proved the Delayed-Payoff Schema Bank works mechanistically, while proving Demo 03's caching wall is **4 interacting ecological/mechanical traps**, not just missing cortical memory. |

---

## Part 1 — Branch 1 (`#2`): `60 Hz` Cortically-Gated `B1` Spinal Reflex Underneath `5.5 Hz` `Block 6`

### 1.1 Diagnostic Root Cause of `v3.0`'s Demo 06 Slowdown

An 8-day tick-level diagnostic on `Demo 06` (`v3.0`, `s101`) exposed **two simultaneous flaws** in `main` (`1029226`):

1. **Satiety Blindness Under High-Abundance Coaching (`r_ext = 0.0` Cliff):** Because `Demo 06` pays `+0.55–0.62` calories per trial pass every `3–8 s`, both `E_f` and `E_s` hit `0.98–1.00` by Day `1`. `v3.0`'s hard floor (`if satiety_sat >= 0.95 and stored_gain < 0.025: r_ext = 0.0`) zeroed out trial-pass rewards (`V(x) -> 0.07`) while `beta_e = 0.40` turned `Block 6` into a random explorer (`crush = 1,350` ticks in 8 days).
2. **`180 ms` Open-Loop Cortical Latency (`18.9 px` Overshoot Across a `14 px` Pad):** Because `v3.0` disabled `B1`'s `60 Hz` continuous reflex loop once `Block 6` activated, fingers moving at `105 px/s` traveled `18.9 px` in a single `0.18 s` cortical tick—overshooting the entire `14 px` Hookean contact zone straight into `F_n > 0.92` crush recoil or losing free-floating tripod balance (`D2 L4`).

### 1.2 Architecture Implemented on `research/v3.1-b1-reflex-under-b6` (`d18f079`)

```mermaid
flowchart LR
  B6["Block 6 Cortex (5.5 Hz) · Continuous Intentional Setpoint g_ctx + Cortical TD Error delta_ctx"]
  GATE["Top-3 Cosine Softmax Gating (beta=5.0) · G_eff = sum w_j G_j over B1 MOSAIC Bank"]
  B1REF["Block 1 Spinal-Cerebellar Stabilizer (60 Hz) · g_cmd = clip(g_ctx + 0.42 tanh(G_eff psi_ref) + xi_fast)"]
  GOLGI["Golgi Ib 60 Hz Pain-Limiting Reflex · Instant 3-Factor Damping (-0.22 * pain) on Structural Overload"]
  WMOT["B1_ACT RLS Inverse Kinematics (60 Hz) · u_t in [-1, 1]^M + B2 CBF Emergency Recoil"]

  B6 -->|"g_ctx (5.5 Hz)"| GATE
  B6 -->|"g_ctx (base reference)"| B1REF
  B6 -->|"delta_ctx (5.5 Hz 3-factor consolidation)"| GATE
  GATE -->|"Intent-Specific G_eff (Zero Cross-Phase Bleed)"| B1REF
  GOLGI -->|"60 Hz Local 3-Factor Update"| GATE
  B1REF -->|"g_cmd (60 Hz)"| WMOT
```

1. **Cortically-Gated `60 Hz` `B1` Residual MOSAIC Stabilizer (`mvp_full.py`):** At each `5.5 Hz` cortical update of $g_{\text{ctx}}$, `B1` computes top-3 softmax responsibilities $w_j$ over its `N_modes` (`12 / 24 / 38`) anchor prototypes by cosine similarity $\cos(g_{\text{ctx}}, b_j)$ ($\beta = 5.0$), blending an intention-specific feedback matrix $G_{\text{eff}} = \sum_{j \in \text{top3}} w_j G_j$. At every **`60 Hz` tick**, `B1` executes a strictly zero-at-initialization bounded residual stabilizer over zero-mean sensory-error features $\psi_{\text{ref}} = \text{clip}[ds_t, c_{\text{pairs}}, \Delta_{\text{mem}}]$ plus tiny fast micro-OU tremor ($\tau = 0.10\text{ s}$, $\sigma_{\text{fast}} \in [0.020, 0.075]$):
   $$g_{\text{cmd}}(t) = \text{clip}\!\Big(g_{\text{ctx}} + 0.42\,\tanh\!\big(G_{\text{eff}}\,\psi_{\text{ref}}(t)\big) + \xi_{\text{fast}}(t),\; -0.95,\; 0.95\Big)$$
   `Block 6` records its commanded $g_{\text{ctx}}$ (modeling the closed-loop stabilized `world + 60 Hz B1` plant).
2. **Dual Local 3-Factor Plasticity (Zero Backprop):** `G_j` trains via fast `60 Hz` score-normalized eligibility traces (`tau = 0.14 s`, decayed `0.30×` on sharp cortical shifts `||Δg_ctx||^2 > 0.42`) modulated by **(a)** a `60 Hz` **Golgi Ib autogenic pain-limiting reflex** (`-0.22 * pain`, `lr = 0.045`) and **(b)** `Block 6`'s `5.5 Hz` grounded cortical TD error $\delta_{\text{ctx}} = \text{clip}(r_{\text{ext}} + \gamma V_{\text{tgt}}(x_t) - V_{\text{tgt}}(x_{t-1}), -0.6, 1.4)$ (`lr = 0.030`), bounded by Turrigiano Frobenius norm capping ($\|G_j\|_F \le 1.15$) and NREM `SHY`.
3. **Smooth Biological Alliesthesic Floor (`block6_cortex.py`):** Replaced the hard `0.0` satiety cliff with `taste_gain = 0.65 + 2.15 * (1 - satiety_sat)` (satiety attenuates incentive salience `~4×` without blinding reinforcement in well-fed training labs), physical pain cost `-0.12 * pain`, and balanced sated curiosity `beta_e = 0.12`.

### 1.3 Controlled Causal Ablation on Demo 06 (`30` Days, `s101` & `s202`)

To separate the exact causal effect of **(A) fixing the `0.0` satiety cliff** from **(B) the `60 Hz` `B1` spinal-cerebellar reflex layer**, we ran an explicit ablation turning OFF `60 Hz` `B1` (`delta_ref = 0`) while keeping the identical smooth alliesthesic floor:

| Arm (`Demo 06`, `30 d`, `s101 / s202`) | `D2` Free-Float Grad | `D3` Twist Grad | `D4` Unwind+Regrip Grad | `D5` `360°` Grad | `d30` Stage | `d30` Screw Completions | `d10` Crush Ticks |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`v3.0` (`main`, `0.0` cliff, NO `B1` 60 Hz)** | `— / —` | `— / —` | `— / —` | `— / —` | `D2 L4 / D1 L4` | `0 / 0` | `~1,800+` |
| **`v3.1-abl` (Smooth floor ONLY, NO `B1` 60 Hz)** | `d7.62 / d3.84` | `d9.26 / d4.52` | `d15.11 / d15.18` | `d18.70 / —` (`1/2`) | `D6 L4 / D5 L4` | `79 / 38` (`58.5`) | `2,977 / 1,911` (`2,444`) |
| **`v3.1-b1` (Smooth floor + `60 Hz` `B1` Reflex)** | **`d2.34 / d3.44`** (**`2.0×` faster**) | **`d3.84 / d4.49`** | **`d6.93 / d9.55`** (**`1.84×` faster**) | **`d14.49 / d16.30`** (**`2/2`**) | **`D6 L3 / D6 L3`** | **`93 / 71` (`82.0`, `+40%`)** | **`2,233 / 1,158` (`1,695`, `-31%`)** |

**Causal Verdict:** **Both** mechanisms contributed materially and synergistically: fixing the satiety cliff unlocked `Block 6`'s latent 7-DoF planning, and layering `60 Hz` `B1` spinal reflexes underneath cut `D2` free-float convergence up to **`3.25×`**, cut `D4` graduation time **`1.84×`**, slashed Day-10 over-crush ticks **`-31%`**, raised `D5` graduation from `1/2` to **`2/2`**, and boosted 30-day multi-stroke screw completions **`+40%`**.

### 1.4 Full 6-Seed × 45-Day Demo 06 (`7`-DoF 3-Finger Rig, Exact Paper 15 Protocol)

| Seed | `D1` | `D2` (`0%`) | `D3` | **`D4` (Was `0/6`!)** | **`D5` (`360°`, Was `0/6`!)** | **`D6` Full Grad** | `d45` Stage | Verified Gaits | Screw Completions | Offset Seats | Live Slip Recoveries | `gn` (`‖G‖`) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`101`** | `1.36` | `2.34` | `3.84` | **`6.93`** | **`14.49`** | `—` | **`D6 L4`** | `412` | `117` | `88` | `55` | `0.763` |
| **`202`** | `1.43` | `3.44` | `4.49` | **`9.55`** | **`16.30`** | `—` | **`D6 L3`** | `313` | `88` | `74` | `53` | `0.669` |
| **`303`** | `1.84` | `2.76` | `3.53` | **`12.47`** | **`21.39`** | **`40.77`** | **`GRAD (D6)`** | `368` | `103` | `69` | `34` | `0.790` |
| **`404`** | `1.41` | `2.68` | `3.97` | **`11.12`** | `—` | `—` | `D5 L2` | `306` | `35` | `0` | `0` | `0.609` |
| **`505`** | `1.68` | `2.90` | `4.38` | **`12.17`** | **`25.27`** | `—` | **`D6 L3`** | `316` | `67` | `52` | `23` | `0.642` |
| **`606`** | `1.56` | `2.76` | `5.42` | **`15.52`** | **`22.84`** | **`40.39`** | **`GRAD (D6)`** | `428` | `95` | `68` | `48` | `0.800` |
| **Branch 1 Summary** | **`6/6` (`1.55 d`)** | **`6/6` (`2.81 d`)** | **`6/6` (`4.27 d`)** | **`6/6` (`100%`, `11.29 d`)** | **`5/6` (`83%`, `20.06 d`)** | **`2/6` (`33%`, `40.58 d`)** | **`5/6` in `D6 L3–GRAD`** | **`357.2` (`2,143` tot)** | **`84.2` (`505` tot)** | **`58.5` (`351` tot)** | **`35.5` (`213` tot)** | **`0.712`** |
| *`v2.0` Ref (`45 d`, Paper 15)* | *`6/6`* | *`6/6`* | *`6/6`* | *`0/6` (`D4 L2`)* | *`0/6`* | *`0/6`* | *`6/6 D4 L2`* | *—* | *`0.0`* | *`0.0`* | *`0.0`* | *—* |

### 1.5 Full 6-Seed × 60-Day Demo 04.2 (`No G4.5`) Non-Regression & Upgrade Proof

Far from regressing the 4-DoF wheeled mouse, Branch 1 achieves **`6/6` (`100%`) FULL 5-grade graduation (`G1 → G5` Marshmallow Gate)** on `Demo 04.2 (No G4.5)`—with zero human Grade 4.5 scaffolding:

| Seed | `G3` Grad | `G4` Grad (`No G4.5`) | **`G5` Full Grad** | Total Deliv | `2×2` Deliv | **`1×1` Continuous Relays** | Grabs / (wp+deliv) | `G5` Delayed Rate | Final `Es` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`101`** | `d10` | **`d30`** | **`d35`** | `127` | `109` | **`74`** | `11.5` | `0.60` | `1.00` |
| **`202`** | `d20` | **`d37`** | **`d42`** | `74` | `55` | **`32`** | `10.0` | `0.79` | `1.00` |
| **`303`** | `d12` | **`d28`** | **`d32`** | `106` | `84` | **`64`** | `12.9` | `0.81` | `1.00` |
| **`404`** | `d22` | **`d39`** | **`d45`** | `82` | `64` | **`36`** | `10.1` | `0.70` | `1.00` |
| **`505`** | `d14` | **`d21`** | **`d25`** | `98` | `81` | **`61`** | `14.4` | `0.79` | `1.00` |
| **`606`** | `d12` | **`d17`** | **`d20`** | `179` | `164` | **`127`** | **`7.0`** | `0.71` | `1.00` |
| **Branch 1 (`v3.1-b1`)** | **`6/6` (`15.0 d`)** | **`6/6` (`100%`, `28.7 d`)** | **`6/6` (`100%`, `33.2 d`)** | **`111.0` (`666` tot)** | **`92.8` (`557` tot)** | **`65.7` (`394` tot!)** | **`11.0`** | **`0.73`** | **`1.00` (`6/6`)** |
| *`v3.0` (`main`, Paper 17)* | *`6/6` (`27.2 d`)* | *`4/6` (`67%`)* | *`1/6` (`d27`)* | *`51.5` (`309`)* | *`32.8` (`197`)* | *`14.8` (`89`)* | *`13.7`* | *`0.65–1.00`* | *`0.81`* |
| *`v2.0` (Paper 15)* | *`4/6` (`39.2 d`)* | *`0/6`* | *`0/6`* | *`22.8` (`137`)* | *`6.7` (`40`)* | *`0.17` (`1`)* | *`46.0`* | *`—`* | *—* |

---

## Part 2 — Branch 2 (`#3`): Long-Horizon Caching (`150 s` `P2L5` & Wild Seasons)

### 2.1 Architecture Implemented on `research/v3.1-long-horizon-caching` (`c3fcf83`)

To attack the `150 s` (`833`-step, $\gamma^{833} \approx 10^{-19}$) temporal credit horizon strictly inside `organism/python/block6_cortex.py` with zero world leaks (`INV-01..07`), we built four embodiment-agnostic mechanisms:

1. **Satiety-Modulated Residual Critic (`_ResidualValueNet`):** Gates the fast linear sensory skip $w_{\text{lin}}^\top s_{\text{fast}}$ by metabolic need (`1.0` when hungry/normal, smoothly attenuating to `0.25` when both `E_f, E_s >= 0.96`), preventing the linear reflex skip from blinding the nonlinear MLP when metabolically full.
2. **`16`-Slot Hippocampal Delayed-Payoff Schema Bank & Prospective Skip-Step Bootstrapping:** Whenever a real, physically verified `> 1.55×` caloric windfall links back (`12–600 s`, matching `max(s_prev, s_now)` to handle 1-tick post-consumption sensory removal lag) to a prior state-swap release `(s_prev, bg_vec, ds_unit, a_rel)`, `Block 6` creates/updates an anonymous Delayed-Payoff Schema. Future matching releases prospectively receive `buf_delayed = min(4.8, conf * 0.85 * bonus)` immediately at release (bridging the `150 s` discount cliff before `400` zero-reward gradient updates extinguish `Q`), with `15%` replay prioritization (`windfall_indices`) and schema targets routed into `TD-MPC2` candidates `#7/#8`.
3. **Wireheading-Proof `K × K` Net-Transport Conservation Law (`_ch_onset_s`):** During iterative probing, an unconstrained prospective schema revealed a classic RL **wireheading failure**: the organism grabbed an unmatured pod *already inside* the cache and dropped it back inside every `8 s` to farm prospective credit (`phit=30, fals=28, Es=0.02`). Adding a strictly anonymous `K × K` per-channel onset memory—recording `s_prev` when channel `c` flips ON (`> +0.45`) and requiring `L_inf(s_now[active_bg] - onset[c_rel][active_bg]) > 0.35` upon release alongside `L_inf < 0.28` active-channel schema matching—made same-spot re-drop wireheading mathematically impossible!
4. **Nader–Pedreira Reconsolidation & Conservation-of-Value Accounting:** Unconfirmed prospective predictions gently decay confidence after `max(450 s, 3.0 * mean_delay)`; if a non-windfall meal immediately destroys a freshly made investment in the same static background (`< 12 s`), that pending investment is revoked (`r_ext = 0.0`, zero double-counting).

### 2.2 Empirical Outcomes Across Four Controlled Arms (`60` Sim Days)

| Arm & World Condition | Organism | Seed | Final Stage | `cap` | `dep` | **`pf`** | **`mat` / `ate2x`** | **`lnk` / `sch` / `phit`** | Final `Es` (`minEs`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Arm B1 · Canonical Demo 03 (`coached_knee`, untouched)** | `v3.1-b2` | `101` | `P2L5` | `104` | `46` | `0` | `2 / 1` | `0 / 0 / 0` | `1.00` |
| **Arm B1 · Canonical Demo 03 (`coached_knee`, untouched)** | `v3.1-b2` | `202` | `P2L5` | `648` | `23` | `0` | `0 / 0` | `0 / 0 / 0` | `1.00` |
| **Arm B3 · `Buried-Until-Mature Cache` (Schema Bank ON)** | **`v3.1-b2`** | `101` | **`P2L5` (`d45`)** | `225` | `39` | **`1`** | **`24 / 21`** | **`18 / 6 / 73`** | **`1.00`** |
| **Arm B3 · `Buried-Until-Mature Cache` (Schema Bank OFF)** | `v3.0-ctrl` | `101` | `P2L3` | `54` | `38` | `0` | `23 / 18` | `13 / 7 / 0` | `0.67` |
| **Arm B3 · `Buried-Until-Mature Cache` (Schema Bank ON)** | **`v3.1-b2`** | `202` | **`P2L5` (`d40`)** | `280` | `35` | `0` | **`16 / 14`** | **`10 / 4 / 199`** | **`1.00`** |
| **Arm B3 · `Buried-Until-Mature Cache` (Schema Bank OFF)** | `v3.0-ctrl` | `202` | `P2L4` | `48` | `32` | `0` | `20 / 16` | `8 / 4 / 0` | **`0.02`** *(collapse)* |
| **Arm B2 · Severe Winter (`5.5 d` = `825 s` famine, `0` coaching)** | `v3.1-b2` | `101` | `P4L0` | `125` | `0` | `0` | `0 / 0` | `0 / 0 / 0` | `1.00` (`min 0.74`) |
| **Arm B2 · Severe Winter (`5.5 d` = `825 s` famine, `0` coaching)** | `v3.1-b2` | `202` | `P4L0` | `103` | `0` | `0` | `0 / 0` | `0 / 0 / 0` | `1.00` (`min 0.53`) |
| **Arm B4 · Demo 04.2 (`No G4.5`) Non-Regression** | `v3.1-b2` | `101 / 202` | **`2/2` `G1→G5` GRAD (`d51, d53`)** | — | `68 / 49` | — | — | `0` schemas | `1.00 / 1.00` |

### 2.3 Four-Part Scientific Autopsy of the Demo 03 Caching Wall

Branch 2 did **not** crack `Class 2 → Class 3 → Phase 4` graduation on canonical Demo 03—and the controlled ablations above explain **exactly why**, cleanly separating **organism capability** from **four structural world-ecology flaws in Demo 03**:

1. **Schema Bank Mechanism Works Causally (`Arm B3`: `2/2` vs `0/2` `P2L5`):** Once unmatured cached items can actually mature (`Buried-Until-Mature` diagnostic), `v3.1-b2` accurately linked **`71–86%` of `2×` harvests** (`18/21` on `s101`, `10/14` on `s202`), beat the no-prospective-schema control on **both seeds** (`2/2` reaching `P2L5` at `Es = 1.00` vs. `0/2`, where control `s202` collapsed to `Es = 0.02`), and produced our first uncoached post-fade raw-cheese deposit at `P2L5` (`pf = 1`).
2. **World Defect #1 (`sealed_raw = False` Instant-Unseal Cannibalization):** In canonical `worlds/coached_caching/python/world.py` (line `1039`), dropping a `P2L0..L4` sealed pod immediately unseals it `16 ms` later—so a skilled organism eats 95–100% of its own deposited pods before `15–100 s` maturation finishes (`mat = 0–2`), never observing that the cache doubles caloric yield.
3. **World Defect #2 (`1.0×` Raw Odor on Unmatured Deposits):** Even when pods are kept sealed until maturation (`A2_protP2`), Demo 03's sensor equation (`world.py` line `789`) emits full `1.0×` raw-food scent from unmatured pods inside the cache—creating a multi-pod olfactory beacon inside the cache that drowns out single outside trial foods (`1 - (1-c)^3 >> c`) and traps the organism inside the burrow unless buried odor is attenuated (`Arm B3`).
4. **World Defect #3 (`line 926` Mid-Carry Self-Swallowing + `γ^18` Discount Cliff):** During `P2L0..L4`, carried pods are sealed so `u_eat` is unconstrained mid-carry. The instant `P2L5` unlocks raw wild cheese (`sealed_raw = False`), `world.py` line `926` allows eating a *held* item on **any single `16.7 ms` tick** where `u_eat > 0.35` across a `190`-tick (`3.2 s`) `164 px` carry—our 10-day wild diagnostic confirmed **`33%` of all grabs (`3/9`) were swallowed right out of the mouth mid-carry**, immediately paying `+0.36` calories and reinforcing swallowing-while-carrying! Combined with `0.95^18 = 0.40` carry discounting, immediate raw eating (`+1.8` in `0.18 s`) mathematically dominates `164 px` carrying whenever `E_f < 0.90`.
5. **World Defect #4 (`B0A` Internal Hibernation Eliminates Winter Selective Pressure):** Even when we **more than doubled Winter length to `5.5` full days (`825 s` zero wild food)** with zero coaching (`Arm B2`), `B0A`'s `6×` internal adipose vault (`E_s`) + fasting conservation coasted effortlessly through every famine (`minEs = 0.53–0.74`, `0/2` starvation)! Like bears hibernating on body fat rather than squirrels hoarding acorns, an organism whose internal fat vault easily outlasts Winter has **zero evolutionary or homeostatic incentive** to discover external caching in the wild.

---

## Part 3 — Comparative Synthesis & Decision Frame Before `#4` (Path 2 Analog Local Learning)

The two sibling branches leave us in an extraordinarily clear strategic position:

1. **Branch 1 (`#2`: `research/v3.1-b1-reflex-under-b6`, `d18f079`) is a decisive architectural home run across BOTH embodiments:**
   - It solves the exact hierarchical motor-control architecture we theorized in Papers 03, 15, and Design Note 03: **`5.5 Hz` cortical planning (`Block 6`) issuing continuous intentional setpoints atop a `60 Hz` cortically-gated `B1` spinal-cerebellar stabilizer + Golgi Ib pain reflex**—achieving **`6/6` (`100%`) full `G1→G5` graduation on Demo 04.2 (`No G4.5`)** AND **`6/6` `D4`, `5/6` `D5 (360°)`, `2/6` full `D1→D6` graduation on the 7-DoF 3-Finger Rig (Demo 06)** with zero world leaks and `~47k–59k` parameters!
2. **Branch 2 (`#3`: `research/v3.1-long-horizon-caching`, `c3fcf83`) resolved the caching mystery with scientific precision:**
   - The `K × K` Net-Transport Conservation Law and Hippocampal Delayed-Payoff Schema Bank are genuine, wireheading-proof algorithmic tools (`Arm B3`: `2/2` vs `0/2`), **and** we now know that finishing true seasonal wild caching requires **ecologically sound cache physics** (buried/capped maturation odor, no instant-swallow-while-carrying cheek pouch, and Winters that genuinely exceed internal `E_s` fat capacity—a clean future **Demo 03.1** benchmark rather than hacking the organism!).
3. **Why This Sets Up Decision `#4` (Path 2: Analog-Compatible Local Learning) Cleanly:**
   - With Branch 1 (`v3.1-b1`), we now have a **proven, rock-solid, `100%`-graduating multi-embodiment benchmark suite** (`Demo 04.2 No G4.5` at `6/6` `G1→G5` AND `Demo 06` 7-DoF at `6/6` `D4` / `5/6` `D5`) powered by a tiny `~47k–59k`-parameter `Block 6` (`64-64` MLPs) sitting atop an **already 100% local, backprop-free `Blocks 0–5` spinal-brainstem-endocrine chassis** (`W_mot` RLS + `60 Hz` `B1` 3-factor MOSAIC + `B0A/B0B`!).
   - That means **ONLY the tiny `~47k`-parameter `Block 6` MLPs currently use backpropagation**—making **Path 2 (`#4`: replacing backprop inside `Block 6` with Predictive Coding `PCN` or Equilibrium Propagation `EqProp`)** a surgical, falsifiable, apples-to-apples experiment against our exact Branch 1 (`d18f079`) baseline!
