# Design Note 01: Future Memory & Temporal Credit Horizons for `MVP-Full`

> **Status:** Prospective Architecture Design Note — **Tiers 1–3 Realized in `MVP-Full v2.0` ([Paper 15](../paper/Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md))!**  
> **Step 0 Outcome (Verified on Untouched `MVP-Full v1.1`):** Controlled **Experiments A–F** and the **Demo 04.3** 75-day benchmark confirmed GPT-6.3 Astra's hypothesis: post-delivery burrow linger was a **curriculum / `w_val` imbalance artifact** (`w_val[burrow] >> w_val[item]` + unrelaxed `+96 px` jump), **not** a working-memory deficit (in control `Exp F`, empty agents placed inside the burrow *without* a prior delivery lingered *longer*, `4.6–5.7 s`, than post-delivery exits). Adding **Grade 4.5 (Return Journey)** + **Grade 5R (Relaxed `2×` Relay)** unlocked **`56` pure zero-reset `2×` relays across `4/6` seeds** (`G2→G5R`) and **`18` across `2/6` seeds** (`G1→G6`) with **zero changes to `organism/`**.  
> **Step 0.5 Prerequisite (Paper 14 — `MVP-Full v1.2` Motor & Plasticity Hygiene):** A 300-day forensic autopsy (`5 × 300 d = 13.5M` ticks) revealed that long-horizon chaos in `v1.1` stemmed from `W_d2` ceiling saturation (`2.40` on `32/32` slots), unconstrained prototype drift collapse, dead microglial pruning, and unscaled `32`-slot selection noise — **not** missing episodic memory. Accordingly, **`version="1.2"`** was dedicated strictly to **embodiment-agnostic motor & plasticity hygiene** (keeping `"1.0"` and `"1.1"` bit-identical and adding zero working-memory dimensions), validated via **Demo 05 (Primitive Precision & Motor Fluency Lab)**.  
> **Step 1 Realization (Paper 15 — `MVP-Full v2.0` Continuous Reflexes + Memory):** Synthesizing **Tier 1** (`2 s / 10 s / mode recency` `THAL` working memory), **Tier 2** (U-shaped event-segmented `B4` option latching + IOR retry), and **Tier 3** (`192`-episode `B5_LTM` cosine recall + Nader–Pedreira reconsolidation extinction + interleaved NREM replay) alongside **per-mode `60 Hz` continuous `B1` MOSAIC reflex gain fields** (`G_m`) inside a linear $O(P)$ mode bank delivered **`2.2×` calmer motor switching**, **nearly halved noise flips** on Demo 04.3 (`6/6 G3`, `6/6 G4`, `4/6 G4.5`), **`36/36` (`100%`) graduation** across non-punitive Demo 05 arms, and scaled cleanly to the 7-DoF 3-Finger Manipulator & Screw-Turning Rig (**Demo 06**). **Tier 4 (Factorized Relational Cognitive Map / Successor Representation)** remains the open future frontier.
> **Scope:** Exact inventory of what memory `MVP-Full v1.1/v1.2` already possessed, the three temporal gaps, the staged ladder of embodiment-agnostic upgrades (`Tiers 1–4`), and the falsifiable trigger tests for each tier.

---

## 1. Decision Gate: When to Open This Playbook

Before touching a single line of [`organism/python/mvp_full.py`](../organism/python/mvp_full.py), we must confirm whether a behavioral stall is a **curriculum bottleneck** or a **true architectural ceiling**.

| Trigger Condition | Diagnostic Test | If Test Passes on `v1.1` | If Test Fails on `v1.1` → Candidate Tier | Current Status |
| :--- | :--- | :--- | :--- | :--- |
| **Post-delivery burrow linger** | **Experiment F** (empty inside burrow *without* prior delivery) vs. post-delivery + **Grade 4.5** (reward outside burrow) | Pure curriculum / CPP artifact — keep `v1.1` untouched! | **Tier 1** — Leaky sensory & mode-recency traces in `B1_SENS → THAL` | **Curriculum solved on `v1.1`; `2s/10s/recency` traces shipped in `v2.0` (Paper 15)** |
| **Mid-transit carry chatter & high-DoF scaling** | `Demo 04.3` `4.4 Hz` chatter + `Demo 06` 7-DoF cyclical finger gaiting | Pure stereo steering / distance ramp issue | **Tier 2** — Event-segmented `B4` option latch + continuous `B1` reflex (`G_m`) + IOR retry | **Shipped in `MVP-Full v2.0` (Paper 15) — `2.2×` calmer `SwHz`, linear `O(P)` scaling** |
| **Cross-day / stacked-curriculum retention** | Multi-grade retention (`D1→D6`, `G2→G5R`) across `150 s` sleep cycles without overwriting primitives | Secondary `w_val` cue is sufficient | **Tier 3** — Persistent `192`-episode `B5_LTM` associative store + labile reconsolidation + interleaved NREM | **Shipped in `MVP-Full v2.0` (Paper 15); ecological seasonal `G7F–G7G` remains queued** |
| **Future-need decoupling & rapid reversal** | **Clayton–Raby Scrub-Jay Two-Burrow Test** (Burrow A always has breakfast after sleep, Burrow B doesn't → cache in B, then reverse) | — | **Tier 4 (`v3.0`)** — Factorized relational cognitive map / Successor Representation in `B5` (or optional `B6`) | **Open Future Frontier** |

---

## 2. Baseline Audit: What Memory `MVP-Full v1.1` Already Has (and Where the Gaps Live)

Cross-referencing [`organism/python/mvp_full.py`](../organism/python/mvp_full.py) and the [Mathematical System Diagram](./math.html), `MVP-Full v1.1` already spans multiple physical timescales—**with a sharp blind spot between `0.35 s` and `~45 s` in sensory working state, and a hard `24 s` / meal-boundary ceiling in episodic credit:**

| Mechanism in `MVP-Full v1.1` | Block | Effective Timescale | What It Stores | Key Limitation |
| :--- | :---: | :---: | :--- | :--- |
| Fast receptor filter `s_fast` | `B1_SENS` | `0.05 s` | Instantaneous sensory magnitude | Memoryless beyond `~0.1 s` |
| Fast synaptic eligibility `e_trace` | `B4` | `0.14 s` | Immediate `(φ, slot)` credit for `dV` climbing | Decays `99%` within `0.65 s` |
| CheR/CheB adaptation `s_slow`, `ds` | `B1_SENS` | `0.35 s` | Local temporal derivative `s_fast - s_slow` | Vanishes in `< 1 s`; cannot distinguish *"just dropped 3 s ago"* from *"always empty"* |
| `B4` slot selection & fatigue | `B4` | `0.12 s` (`8.3 Hz`) | Instantaneous softmax over `z_t` + anti-spin fatigue | **No option latch**: re-samples from scratch every `120 ms` |
| `B5` silent-tag episodic buffer | `B5` | `τ_tag = 24 s` *(cap 160 steps, cut `< 0.03` at `~84 s`)* | Recent `(φ, ψ_val, slot, tag)` trajectory for reverse SWR | **Wiped to `[]` on every meal (`neuropod_credit > 0.02`)**; reverse-only; cannot bridge across intermediate meals or `150 s` sleep cycles |
| Cue-gated critic `w_val` extinction | `B4 / B2` | `τ_ext = 240 s` (`v1.1`) | Long-term sensory caloric value `V(ψ_t)` | Passive; learns only during SWR bursts |
| Blood glucose `E_f` & adipose `E_s` | `B0A` | `~45 s` (`E_f`) → multi-day (`E_s`) | Acute hunger & energy vault (projected into `THAL` in `v1.1`) | Global scalar state; distinguishes *hungry vs. sated*, not *recent object history* |
| Gland masses `M_scarcity`, `M_stress`, `h*` | `B0A` | Hours → lifetime | Ecological regime memory & rheostatic setpoints | Ultra-slow adaptation; cannot encode trial-level transitions |
| NREM/REM sleep `SHY` & `C1q` | `B0B` | Diurnal (`150 s / day`) | Archive consolidation, weight renormalization, dead-slot pruning | Replays only archived SWR episodes; no prospective rollouts |

```mermaid
flowchart LR
    T1["Fast Implemented (0.05-0.35 s): s_fast, e_trace, ds"]
    G1["GAP A & B (0.5-30 s): Zero THAL sensory traces & memoryless 8.3 Hz B4"]
    G2["GAP C (> 24 s): B5 decays at tau=24 s & clears on every meal"]
    T3["Slow Implemented (45 s - Multi-Day): E_f, E_s, M_scarcity, Sleep"]
    T1 --> G1 --> T3
    G1 -.-> G2
    style T1 fill:#1e293b,stroke:#38bdf8,color:#f8fafc
    style T3 fill:#1e293b,stroke:#14b8a6,color:#f8fafc
    style G1 fill:#7c2d12,stroke:#f97316,color:#fff
    style G2 fill:#581c87,stroke:#a855f7,color:#fff
```

---

## 3. Separating Three Distinct Memory Problems

A classic mistake in agent architecture is treating "memory" as one monolith. For embodied continual learners, there are **three independent temporal problems**—and solving the wrong one won't help:

1. **Problem A — Short-Term Perceptual Disambiguation (Working Memory, `0.5 s – 30 s`):**  
   *Question:* Can the organism use what happened a few seconds ago to distinguish two states that look identical right now (*perceptual aliasing*)?  
   *Example:* Empty mouth inside the burrow **3 seconds after releasing an object** (→ *exit and forage*) vs. empty mouth inside the burrow **during famine** (→ *retrieve stored food*).
2. **Problem B — Motor / Option Persistence (`0.5 s – 10 s`):**  
   *Question:* Once the organism commits to a coherent multi-second course (e.g., carrying across `150 px` toward the burrow), can it avoid randomly sampling a release chord mid-transit across 20–50 consecutive `8.3 Hz` selection ticks?
3. **Problem C — Long-Horizon Temporal Credit Assignment & Prospective Valuation (`30 s – multi-day`):**  
   *Question:* When a cached item is eaten minutes later (or after sleep during Winter), how does the *earlier* act of carrying and depositing it gain or maintain value without relying on trainer snacks?

---

## 4. Staged Candidate Architecture Ladder (`v1.2a → v2.0`)

Every tier below strictly preserves **`INV-01` (100% embodiment-agnostic, zero world semantics, zero symbolic task goals)**, **`INV-06` (`B6` optional/removable)**, and **deterministic Python ↔ JS parity (`< 1e-9`)**. All earlier versions (`"1.0"`, `"1.1"`) remain frozen and bit-identical behind the `version` constructor flag.

---

### Tier 1 (`v1.2a`) — Multi-Timescale Leaky Sensory & Caloric-Recency Traces (`B1_SENS → THAL`)
*Addresses: **Problem A (Short-Term Disambiguation)** · Smallest, cleanest, highest-priority brain experiment if Grade 4.5 / Experiment F proves a true working-memory need.*

Inspired by biological synaptic facilitation/afterimages and GPT-6.3 Astra §10, add a generic exponential trace bank inside `B1_SENS` on the existing anonymous sensors $s_k(t)$ (plus one generic trace on verified caloric absorption `neuropod_credit`):

$$m_{k,r}(t) = e^{-\Delta t / \tau_r}\, m_{k,r}(t - \Delta t) + \left(1 - e^{-\Delta t / \tau_r}\right) s_k(t)$$

$$m_{\text{cal}}(t) = e^{-\Delta t / \tau_{\text{cal}}}\, m_{\text{cal}}(t - \Delta t) + \text{clip}\!\left(\text{neuropod\_credit}(t),\, 0,\, 1\right)$$

And feed the **trace contrast** $\Delta m_{k,r}(t) = \tanh\!\big(2.0\,(m_{k,r}(t) - s_{\text{fast},k}(t))\big)$ (plus $\tanh(2.0\,m_{\text{cal}}(t))$) into `THAL` alongside the existing features:

- **Why Contrast (`m_τ - s_fast`) Is Better Than Raw `m_τ` Alone:**
  - When a channel stays steadily `0` or steadily `1`, $\Delta m_{k,r} \approx 0$ (no feature clutter!).
  - The instant a channel **drops off** (e.g., releasing an object: `s[6]: 1 → 0`, or exiting the burrow: `s[2..3]: 1 → 0`, or an item disappearing), $\Delta m_{k,r}$ spikes **strictly positive** and smoothly decays over $\tau_r$ seconds!
  - The organism can discover *"channel `k` was active 2 seconds ago and just stopped"* or *"I just absorbed calories 4 seconds ago (`m_cal > 0`)"* with **zero hardcoded names or symbolic rules**.
- **Recommended Minimal Footprint (Avoids Dimensionality Bloat):**
  - Instead of adding 5 timescales (`5K = 35` extra dims, which would dilute `B4`'s `||w|| ≤ 2.2` norm budget and slow online learning), start with **just 1 or 2 timescales**:
    - **Minimal `v1.2a` (`+K + 1 = +8` dims at `K=7`):** One medium sensory trace $\tau_1 = 3.0\text{ s}$ (`Δm_{k,3s}`) + one caloric-recency trace $\tau_{\text{cal}} = 6.0\text{ s}$ (`m_cal`). `d_z` grows modestly from `34 → 42`, `d_φ` from `82 → 90`.
    - **Extended `v1.2a+` (`+2K + 1 = +15` dims at `K=7`):** Two sensory traces ($\tau_1 = 1.5\text{ s}$, $\tau_2 = 8.0\text{ s}$) + caloric-recency trace ($\tau_{\text{cal}} = 6.0\text{ s}$).
- **Watch-Outs & Failure Modes:**
  - *Norm & sample-efficiency dilution:* Adding too many correlated trace dimensions slows `B4` `D1/D2` convergence in `G1`/`Demo 01`. Keep trace projections modestly scaled (`0.30–0.40 * trn_gain`) and benchmark against `v1.1` on Demo 01 first.
  - *No help for Problem C:* Leaky traces in `THAL` do **not** extend `B5`'s `24 s` credit window; they only let `B4` condition its *current* action on the last few seconds of experience.

---

### Tier 2 (`v1.2b`) — `NE`-Gated Striatal Option Latch / Hysteresis (`B4`)
*Addresses: **Problem B (Motor / Option Persistence)** · Targets the Demo 03 `~75 px` carry-drop ceiling without introducing full recurrent neural networks.*

Currently in [`mvp_full.py`](../organism/python/mvp_full.py#L1215-L1294), `B4` computes fresh slot logits `q_j = (w_d1[j] - w_d2[j]) · φ_t` every `0.12 s` and samples via softmax—meaning even a well-learned carry slot has a non-zero chance of switching to a drop slot on *every single 120 ms tick*.

- **Mechanism 1 — Surprise-Gated Self-Hysteresis (`β_stay`, Minimal `0` Extra Parameters):**
  Add a modest persistence bonus to the currently active slot `j*` that **automatically collapses** when sensory boundaries occur, value falls, or slot fatigue builds:
  $$q_{j^*} \leftarrow q_{j^*} + \beta_{\text{stay}} \cdot \underbrace{\max(0,\, 1 - 1.5\,\text{NE}_{\text{phasic}})}_{\text{unlatch on sensory surprise}} \cdot \underbrace{\max(0,\, 1 - 2.0\,\text{fatigue}_{j^*})}_{\text{anti-compulsion guard}} \cdot \mathbb{I}[\Delta V \ge -\epsilon]$$
  - While steering smoothly up the burrow stereo gradient (`ΔV ≥ 0`, low surprise), the active carry-and-steer chord stays latched across multiple ticks.
  - The moment the organism crosses the `0.92 → 1.00` burrow doorway threshold (sharp `|ds|` → `NE` spike) or veers off-course (`ΔV < 0`), the latch releases instantaneously so the contextual drop slot can fire!
- **Mechanism 2 — Unlabeled Two-Tier Striatal Chunking (If Simple Hysteresis Isn't Enough):**
  Add `G = 6–8` slow unlabeled "meta-slots" updated only at `NE`/`ACh` event boundaries (matching [Paper 06 §2](../paper/Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md)), adding a low-dimensional context bias vector to the `N = 32` fast motor slots.
- **Watch-Outs & Failure Modes:**
  - *Perseveration / Wall-Stuck Loops:* Must always unlatch immediately on `pain > 0`, `CBF` recoil, `stagnation_time`, or `slot_fatigue`, otherwise sticky slots amplify camping or wall-grinding.

---

### Tier 3 (`v1.3`) — Dual-Speed `B5` Landmark Credit & Secondary Larder Valuation (`B5 / B0B`)
*Addresses: **Problem C (Long-Horizon Credit Across Minutes, Intermediate Meals, and Sleep)** · Needed when graduating from trainer-rewarded manipulation (`Demo 04.2`) to true uncoached ecological caching (`Grade 7F–9` / `Demo 03 Phase 4`).*

Right now, two design choices in [`mvp_full.py:1018–1048`](../organism/python/mvp_full.py#L1018-L1048) prevent direct credit from flowing across a `150 s` day or sleep cycle:
1. `B5` silent tags decay with $\tau_{\text{tag}} = 24\text{ s}$ (effectively gone by `~84 s`).
2. Every caloric breakthrough (`neuropod_credit > 0.02`) hard-clears `_b5_buffer = []`.

Three complementary, biologically grounded bridges close this gap:

1. **World + Critic Synergy — Secondary Value on a Detectable "Stocked Larder" Cue (Zero Brain Changes!):**
   - Notice an important subtlety between Consultation 01 §3 (concealing deposited items so the creature doesn't re-grab them) and §6 (`Grade 7` ecological retrieval): if stored items emit **zero** sensory signal, depositing produces `ΔV = 0` once trainer snacks fade!
   - If stored items instead settle into a **non-grabbable recessed/ripening state** with a *distinct* slow-rising "larder stock" channel (or ambient maturation scent), then eating from a stocked burrow during `Grade 7` teaches `w_val("stocked larder") > 0`—which immediately supplies local **secondary `dV > 0` reinforcement** at the moment of future deposits, bridging arbitrarily long delays!
2. **Two-Speed `B5` Episodic Memory (Fast Buffer + Sparse High-Salience Landmark Ring):**
   - Keep the existing fast `B5` ring (`τ = 24 s`, cleared on meals) for crisp immediate motor credit.
   - Add a **sparse `~32`-entry Slow Landmark Ring** (`τ_slow = 300 s`, **NOT cleared on small snacks**, surviving into NREM sleep) that *only* captures high-salience event boundaries (peaks in `|ds|`, `NE`, or jaw-load transitions — e.g., picking up, releasing, entering/exiting zones).
   - During **famine breakthrough** (eating when `E_s` is low or after a long fast) or **NREM sleep consolidation**, offline SWR replays landmarks that share sensory context with the retrieval site (e.g., burrow doorway cues `s[2..3]`), gently strengthening the earlier landmark-associated `D1` actions across multi-minute gaps.
3. **Bidirectional Replay (Mattar–Daw Forward + Reverse SWR, [Paper 07 Bridge #3](../paper/Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md)):**
   - Currently `B5` only replays backward (`reverse SWR`) for credit assignment. Adding lightweight forward replay during rest (`ACh` low, `NE` low) lets the organism rehearse transitions *out* of recently rewarded states (like exiting the burrow).

---

### Tier 4 (`v2.0`) — Factorized Relational Map / Successor Representation (`B5` Upgrade or Optional `B6`)
*Addresses: **Prospective Caching, Bischof-Köhler Future-Need Decoupling & Rapid Reversal (Scrub-Jay Test)** · Full [Paper 07 Bridges #2 & #4](../paper/Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md).*

Even Tiers 1–3 remain fundamentally *retrospective* (model-free credit + short traces). True flexible hoarding — such as **preferentially caching in Burrow B because Burrow A always has morning food, and immediately reversing when the world flips** — requires decoupling *transition structure* from *current caloric reward*:

- **Successor Representation (`SR`) over Discretized/Sparse `THAL` Features (`B5`):**
  - Instead of learning only scalar value $V(\psi) = w_{\text{val}} \cdot \psi$, maintain a compact linear Successor Matrix $M \in \mathbb{R}^{d_\psi \times d_\psi}$ updated online via TD error on sensory features:
    $$M(\psi_t) \leftarrow M(\psi_t) + \eta_{\text{SR}}\Big(\psi_t + \gamma\, M(\psi_{t+1}) - M(\psi_t)\Big)$$
  - Then value under *any* drive-modulated reward vector $r(h)$ is evaluated instantaneously as $V(\psi_t; h) = M(\psi_t) \cdot r(h)$ — so when `E_f` drops or seasonal cues shift, the organism immediately re-evaluates which location leads to future reserves **without needing to relearn the map from scratch**.
- **Optional Async Cortex (`B6`, Strictly Removable per `INV-06`):**
  - Remains `None` in standalone `MVP-Full`, and if ever attached, runs covert counterfactual rollouts over the `B5` transition graph during pause/sleep cycles and injects only low-bandwidth advisory biases into `THAL`/`B4`.

---

## 5. Summary Roadmap & Non-Negotiable Verification Guardrails

| Step | Layer | Change | Primary Question Answered |
| :---: | :--- | :--- | :--- |
| **0 (DONE)** | **World Only** (`0` brain edits) | Implemented **Demo 04.3** (`G4.5` Return Journey + `G5R` Relaxed `2×` Relay) & ran **Experiments A–F** on frozen `v1.1` agents | **PASSED on `v1.1`:** Linger was `w_val` imbalance + `+96 px` jump, NOT working memory; `56` pure `2×` relays across `4/6` seeds (`G2→G5R`), `0/6` starved! |
| **1** | **`v1.2a`** (`B1_SENS → THAL`) | Minimal leaky trace contrast (`τ = 3.0 s` on `s` + `τ = 6.0 s` caloric-recency trace; `+K+1` dims) | Does short-term perceptual disambiguation unlock multi-trip transitions where `v1.1` still aliases? |
| **2** | **`v1.2b`** (`B4`) | `NE`/fatigue-gated active-slot self-hysteresis (`β_stay`) | Does option persistence double max carry distance without worsening camping? |
| **3** | **`v1.3`** (`B5 / B0B`) | Sparse `300 s` landmark ring + sleep SWR + world-side detectable larder state | Can ecological caching become self-sustaining across `150 s` sleep cycles & seasons without trainer treats? |
| **4** | **`v2.0`** (`B5` SR / optional `B6`) | Online Successor Matrix `M(ψ)` decoupling transitions from homeostatic reward `r(h)` | Can the organism pass the **Clayton–Raby Scrub-Jay two-burrow reversal test**? |

### Guardrails Required Before Merging Any Memory Tier
1. **Strict Version Isolation:** Keep `version="1.0"` and `version="1.1"` bit-identical so Demos `01–04.2` remain permanently reproducible.
2. **Zero-Cheat & Parity Gates:** Must pass `python3 tests/verify_blackbox_leak.py` (`0` world leaks across arbitrary `(M, K, P)`) and exact Python ↔ JS parity (`max_rel_diff < 1e-9`).
3. **Zero-Regression Gate:** Must match or beat `v1.1` across `6` seeds (`101..606`) on Demo `01` (`P1→P2`), Demo `03` (`Arm D`), and Demo `04.2` (`G1–G5`).
4. **Falsifiable Ablation Win:** Every added mechanism must demonstrably beat an ablated `v1.1` control on the exact diagnostic benchmark that triggered it — if it doesn't, leave it out.
