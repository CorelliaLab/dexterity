# Hierarchical Skill Chunking in Continual Embodied Organisms: A Pre-Implementation Design, Biological & Cognitive Literature Audit, and Adversarial Red-Team

**Author:** V. Simmons with Gemini / CorelliaLab  
**Date:** December 13, 2026

> **Scope & Epistemic Stance:** This sixteenth companion monograph is a **pre-implementation architectural audit and adversarial feasibility study** following [`MVP-Full v2.0` & Demo 06 (Paper 15)](./Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md) and [Design Note 01](../architecture/FUTURE_MEMORY_NOTES.md). **Zero changes to `organism/` or `worlds/` are executed here.** Prompted by the question of whether recruiting composite multi-step skill chunks (e.g., compiling *"grip → twist → release → unwind"* into a single callable `B4` macro-slot) explains and resolves late-curriculum bottlenecks such as Demo 06 `D4 L2` and Demo 04.3 `G5R`, we: **(1)** specify a concrete, embodiment-agnostic `B5 → B4` Graybiel task-bracketing blueprint strictly on paper; **(2)** survey primary animal neuroscience, motor control, cognitive psychology, and clinical neurology on how chunking emerges, whether compiled sequences purify or corrupt with use, and whether expert mastery obliterates simple skills; **(3)** red-team our own blueprint against seven empirically documented failure modes from hierarchical reinforcement learning (HRL) and neurobiology; and **(4)** establish falsifiable Go / No-Go gates distinguishing **post-discovery habit compression** from **pre-discovery compositional planning**.

---

## Abstract

In [`MVP-Full v2.0`](./Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md), introducing per-mode `60 Hz` continuous `B1` MOSAIC reflex gain fields, multi-scale `THAL` working-memory traces, event-segmented `B4` option latching with two-tier inhibition-of-return (IOR), and a `192`-episode `B5_LTM` episodic store unlocked genuine 7-DoF cyclical finger gaiting (`64.2` verified gait cycles and `37.7` multi-stroke screw completions in Demo 06 `Solo D5`). Yet `v2.0` still operates over a fixed-depth bank of elementary motor modes (`12 / 18 / 24 / 38` pre-seeded proprioceptive directions) and stalls `0/6` on unrewarded within-trial phase reversals (`Demo 06 D4 L2`). A natural hypothesis is that the missing ingredient is **hierarchical skill chunking**: offline `B5 → B4` compilation of winning multi-step sequences into new composite macro-skills. Before committing engineering effort, we design a best-case embodiment-agnostic chunking architecture on paper and subject it to an adversarial cross-disciplinary audit. Primary neuroscience confirms striatal **task-bracketing** (Graybiel lab), concomitant `D1/D2` boundary parsing (Jin & Costa lab), and open-loop hierarchical habits (Dezfouli & Balleine), yet surfaces four sobering caveats: primary motor cortex (`M1`) represents *only* single elementary movements rather than chunks (Yokoi & Diedrichsen, 2019); classic striatal start/stop bursts are heavily confounded by external sensory cues (Vandaele et al., 2019); practicing flexible tasks alongside automatic sequences **actively prevents** subcortical chunk consolidation (Mizes, Lindsey, Escola & Ölveczky, 2023, 2024); and smooth co-articulation often emerges from finite-horizon optimal feedback control without open-loop macro playback. On sequence stability, compiled skills **purify** (collapse task-relevant variance and co-articulate) under active closed-loop feedback, but reliably **corrupt** under three regimes: feedback deprivation (deafened adult songbirds), extreme repetitive maladaptation (**focal task-specific dystonia**, where `S1/M1` finger maps stay intact while the skill chunk itself degrades), and continually plastic shifting-substrate drift (HIRO / HAC non-stationarity). On expertise and simple skills, healthy mastery does **not** erase elementary substrates—instead, **knowledge encapsulation** (physicians vs. med-school exams), **expertise-induced amnesia / reinvestment choking** (musicians and athletes), and the **Einstellung effect** (chess masters losing ~3 SD to familiar chunks) occlude simple behaviors; however, in `MVP-Full`, chunks *would* literally obliterate simple skills via `C1q/C3` microglial pruning unless constituent `recent_use` credit is explicitly preserved. Most decisively, our seven-point HRL and biological red-team exposes a fatal **Bootstrap / Zero-Hit Paradox**: chunk miners can only compile sequences that have *already succeeded*, so chunking cannot solve zero-hit turnarounds like `D4 L2`, and—as Jong, Hester & Stone (2008) demonstrated—adding options frequently *hurts* learning and is matched by flat Experience Replay unless initiation sets are tightly restricted. We conclude that hierarchical skill chunking is a **post-discovery habit-compression engine**, not a **multi-step problem solver**, and recommend evaluating **world-side fading sub-goal bridges** and **bidirectional Successor-Feature sub-goal chaining** before implementing `B5 → B4` macro compilation.

---

## Part 1 — The Premise & Diagnostic Context: What `MVP-Full v2.0` Actually Builds (and Does Not)

Inspection of Demo 05 and Demo 06 live telemetry highlights an important architectural distinction that is easy to overlook at first glance: in [`organism/python/mvp_full.py`](../organism/python/mvp_full.py) (`MVP-Full v2.0`), the `12` (2-wheel), `24` (mouse+jaw), or `38` (3-finger + wrist) motor mode slots exist from tick `0`, seeded by `_init_slot_prototypes()` with anonymous geometric proprioceptive bias vectors spanning `2P` cardinal axes plus balanced stride-interleaved 2-axis synergies. All behavioral intelligence—`W_mot` inverse kinematics, `W_d1 / W_d2` striatal policies, `G_m` `60 Hz` continuous MOSAIC gain fields, `w_val` sensory potential, and `B5_LTM` episodic memories—starts strictly at zero and is learned online.

What `v2.0`'s four memory systems actually do—and what they do **not** do—is summarized below:

| Memory System in `MVP-Full v2.0` | Biological Homolog | Timescale | What It Stores & Drives Today | Does It Compile Composite Multi-Step Macro-Skills? |
| :--- | :--- | :---: | :--- | :---: |
| **`THAL` Multi-Scale Traces** (`s_mem_med`, `s_mem_slow`, $\Delta_{\text{mem}}$, `mode_recency`) | Prefrontal / Thalamic persistent activity | `2 s – 10 s` | Breaks perceptual aliasing so `B4` knows *"just dropped"* vs. *"just arrived"* or *"just twisted"* vs. *"just unwound"* | **No** — short fading state context only |
| **`B5` Awake SWR Buffer** (`120` steps) | Hippocampal sharp-wave ripples | `~24 s` | Replays recent winning sensory-to-mode tails backward into `w_val`, `W_d1`, and `G_m` upon verified caloric credit | **No** — updates flat elementary mode weights |
| **`B5_LTM` Episodic Key–Value Store** (`192` entries) | Hippocampal episodic lookup + reconsolidation | Minutes → lifetime | Stores winning $(\hat{k}_e, m_e^{\text{prev}} \to m_e)$ waypoints, biases `B4` via cosine recall (`1.25×` sequence bonus), extinguishes on mismatch, and replays `12` episodes during NREM | **No** — nudges *one elementary mode at a time*; never creates a callable multi-step subroutine |
| **`B0A` Gland Masses & Rheostasis** (`M_stress`, `M_scarcity`, `h*`) | HPA / Adipose endocrine hypertrophy | Hours → weeks | Encodes slow ecological history (chronic famine, stress) into baseline drive and metabolic ceilings | **No** — scalar homeostatic state only |
| **Missing Layer A: Macro-Chunk Compiler** *(Candidate `B5 → B4` Task-Bracketing)* | Dorsolateral Striatum (`DLS`) + Premotor chunks | Days → lifetime | Would compile repeatedly winning `[m_a → m_b]` sequences into a single callable `B4` macro-slot | **Audited in this paper** (post-discovery compression) |
| **Missing Layer B: Compositional Sub-Goal Planner** *(Paper 07 / Design Note 01)* | Hippocampal forward+reverse replay / Prefrontal–DMS Successor Maps | Seconds → days | Composes separately mastered primitives (`Unwind` + `Grip`) into an *unseen* two-step plan before end-to-end reward arrives | **Alternative evaluated in Part 7** (pre-discovery problem solving) |

### 1.1 The Empirical Puzzle From Paper 15

Comparing the two Demo 06 benchmarks in [Paper 15 §7.3](./Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md) sharpens the exact hypothesis under test:

- **Where `v2.0` Already Succeeds Without Chunking (`Solo D5`):** Placed directly in multi-stroke cyclical screwing (`90°–360°`, mechanically impossible in one stroke due to `±55°` wrist stops), `6/6` `v2.0` seeds self-organize **`37.7` full multi-stroke screw completions (`5.0×` `v1.1`, `2.43×` `v1.2`)** and **`64.2` verified cyclical finger-gait cycles (`4.5×` `v1.1`, `2.54×` `v1.2`)** purely from elementary latched modes + `B1` MOSAIC reflexes + `THAL` recency traces + `B5_LTM` transition biases.
- **Where `v2.0` Stalls (`D1 → D6`, `D4 L2`):** In the stacked curriculum, `6/6` `v2.0` seeds master `D1` (tripod contact), `D2` (`0%` floating balance), `D3` (single-stroke CW twist), and `D4 L0–L1` (`229.2` clean release-and-unwind resets, `4.7×` `v1.1`), then stall **`0/6` at `D4 L2`** (*release & unwind past `-8°`, then immediately reverse into re-gripping within one unrewarded trial*). Similarly, in Demo 04.3, `4/6` seeds graduate `G4.5` into `G5R` zero-reset `2×` relays on `G2→G5R` (and `2/6` on `G1→G6`), with remaining seeds still splitting behavior across competing grade habits.

The central question of this monograph is therefore concrete and falsifiable: **Would adding `B5 → B4` hierarchical skill chunking solve late-curriculum multi-step stacking (`D4 L2`, `D6`, `G5R`), or does the biological and RL literature predict that chunking will fail—or even actively degrade performance—on this exact problem class?**

---

## Part 2 — Concrete Pre-Implementation Blueprint: Embodiment-Agnostic `B5 → B4` Task-Bracketing (On Paper Only)

To red-team skill chunking honestly rather than attacking a strawman, we first define the **strongest, cleanest, most biologically faithful implementation** compatible with `MVP-Full`'s strict invariants (`INV-01` zero-oracle boundary, `INV-02` arbitrary `(M, K, P)` embodiment agnosticism, `INV-03` latent proprioceptive setpoints, and `INV-05` caloric ground verification).

### 2.1 Anatomical Two-Tier Separation (`M1` Primitives vs. Premotor/Striatal Macro Bank)

Following primate cortical–striatal hierarchy (Part 3), we keep the elementary layer strictly separate from recruited composite chunks:

1. **Elementary Layer (Preserved Intact):** Slots `m ∈ {0, ..., N_modes - 1}` remain the linear $O(P)$ proprioceptive mode bank (`12 / 18 / 24 / 38`), each owning its `60 Hz` continuous `B1` MOSAIC reflex matrix $G_m \in \mathbb{R}^{P \times D_{\text{ref}}}$ and bias $b_m \in [-0.92, 0.92]^P$.
2. **Recruited Composite Chunk Bank (Empty at Birth):** A strictly capped bank of at most $N_{\text{chunks}} \le 8$ (`6–8`) dynamic macro-slots (`0` active at tick `0`). Crucially, a compiled chunk is **never** a blind raw torque tape—it is a short **state-gated pointer script** over existing elementary modes:

$$c = \Big(\,\hat{k}_{\text{init}},\;\; \big[(m_1,\, \hat{k}_{\text{exit},1},\, \tau_{\max,1}),\; \dots,\; (m_L,\, \hat{k}_{\text{exit},L},\, \tau_{\max,L})\big],\;\; \text{strength}_c\,\Big), \qquad L \in \{2, 3\}$$

where $\hat{k}_{\text{init}}$ and $\hat{k}_{\text{exit},r}$ are $L_2$-normalized anonymous context keys identical in format to `B5_LTM`'s key $\hat{k}_e = \text{norm}([\tanh(2.4 s_{\text{fast}}),\; 0.75\tanh(2.4 s_{\text{mem,med}}),\; 0.45\tanh(1.2 p_t)])$. While step $r$ of chunk $c$ is active, `B1` executes $m_r$'s **full `60 Hz` closed-loop MOSAIC feedback law** $g_{m_r}(\psi_{\text{ref}})$—preserving millisecond slip/contact compliance inside every phase while the chunk manages only *between-phase handoff*.

### 2.2 Offline Motif Mining During NREM Sleep (`B5 → B4` Compilation)

Rather than greedily compiling noisy single-trial accidents online, compilation runs strictly offline during `B0B_SLEEP` NREM consolidation (`_run_nrem_maintenance()`):

1. **Verified Caloric Source Only (`INV-05`):** Mine only mode-transition pairs `(m_a → m_b)` extracted from verified positive-credit trajectories in `_b5_archive` and `_b5_ltm` ($m_a \neq m_b$).
2. **Statistical Tightness Gate:** Promote `(m_a → m_b)` into a candidate length-2 chunk only when:
   - It appears in at least $n_{\min} \ge 5$ independent winning trajectories;
   - Its entry states form a tight initiation cluster ($\text{mean}(\hat{k}_i \cdot \hat{k}_{\text{init}}) > 0.85$);
   - Its transition boundary states cluster tightly ($\text{mean}(\hat{k}_{\text{trans},i} \cdot \hat{k}_{\text{exit},1}) > 0.80$) with bounded step-duration variance ($\text{CV}(\tau_1) < 0.45$).
3. **Strict Bottom-Up Depth Cap:** Begin exclusively with **length-2 pairs** ($L = 2$). Length-3 triples are permitted only by recursively pairing a mature, high-strength length-2 chunk with a third elementary mode—preventing combinatorial explosion in high-DoF spaces.

### 2.3 Initiation-Scoped `B4` Entry, Dual Handoff Triggers, and Hard Abort Hierarchy

```mermaid
flowchart TD
  B5["B5 Offline NREM Motif Miner — Verified Caloric Wins (>= 5 Clustered Transitions)"] -->|"Recruit Pair Chunk c = (k_init, m_1 -> m_2)"| BANK["Recruited Chunk Bank (Capped <= 6-8 Slots · Empty at Birth)"]
  THAL["THAL Context Key k_t & Event Contrast Delta_mem"] --> GATE{"Initiation Gate: k_t · k_init > 0.82?"}
  BANK --> GATE
  GATE -->|"No (Masked Out)"| ELEM["Elementary B4 Auction Only (N_modes Primitives)"]
  GATE -->|"Yes (Eligible)"| AUC["Joint B4 Divisive Auction (Primitives + Matching Chunks)"]
  AUC -->|"Chunk c Wins"| EXEC["Chunk Step r: Dispatch Elementary Mode m_r to 60 Hz B1 MOSAIC G_m"]
  EXEC --> CREDIT["Credit Recent Use & Utility to Elementary Mode m_r (C1q Protection)"]
  EXEC --> EXIT{"Step Exit? k_t · k_exit > 0.80 or |Delta_mem| > 0.50 or t > tau_max"}
  EXEC --> ABORT{"Hard Abort? CBF Recoil / Pain IOR / 6-Tick STN / High NE"}
  EXIT -->|"Yes, r < L"| NEXT["Advance to Step r + 1"]
  NEXT --> EXEC
  EXIT -->|"Yes, r = L"| DONE["Chunk Complete -> Return Control to Elementary B4"]
  ABORT -->|"Yes"| DISSOLVE["Abort Immediately -> Apply Chunk IOR & Nader-Pedreira Decay (strength *= 0.80)"]
  DISSOLVE --> ELEM

  style B5 fill:#1e293b,stroke:#38bdf8,color:#f8fafc
  style BANK fill:#1e1b4b,stroke:#a78bfa,color:#f8fafc
  style EXEC fill:#064e3b,stroke:#10b981,color:#f8fafc
  style ABORT fill:#7f1d1d,stroke:#ef4444,color:#fff
  style DISSOLVE fill:#7c2d12,stroke:#f59e0b,color:#fff
```

- **Initiation Masking:** To mitigate action-space bloat, chunk $c$ enters `B4`'s divisive auction **only** when $\hat{k}_t \cdot \hat{k}_{\text{init}} > 0.82$. In all other states, $c$ is masked out completely.
- **Dual Phase Handoff:** Step $r$ advances to $r+1$ upon matching the learned exit boundary ($\hat{k}_t \cdot \hat{k}_{\text{exit},r} > 0.80$ or sensory step-change $\|\Delta_{\text{mem}}\|_\infty > 0.50$ after minimum dwell `0.18 s`), or hitting safety timeout $\tau_{\max,r}$.
- **Interruptibility & Abort Safety:** Any `CBF` emergency recoil, `pain_ior` trigger, 6-tick `stn_sustained` deterioration, or `NE > 0.78` novelty surge **immediately aborts** the running chunk, applies temporary `IOR` to the chunk, and drops control cleanly to elementary `B4`.

### 2.4 Anti-Obliteration & Reconsolidation Guardrails

1. **Constituent `recent_use` Propagation:** Every tick spent executing step $m_r$ inside chunk $c$ increments `_slot_recent_use[m_r]` and `_slot_utility[m_r]` identically to direct elementary selection—ensuring `B0B_SLEEP`'s `C1q/C3` microglial pruner (`_slot_utility < 0.22 && _slot_recent_use < 0.12`) can never recycle a primitive actively used inside a macro.
2. **Nader–Pedreira Chunk Dissolution:** Mirroring `v2.0`'s `B5_LTM` reconsolidation extinction ([Paper 15 §3.5](./Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md)), every chunk execution renders `strength_c` labile: successful completion followed by positive RPE / caloric credit reinforces `strength_c = min(1.5, strength_c + 0.05)`, whereas pain aborts, sustained negative RPE, or stagnation decay `strength_c *= 0.80`, dissolving the chunk back into its constituent primitives once `strength_c < 0.20`.

This is as tight, conservative, and biologically grounded a chunking design as we can formulate. Now we confront it with the empirical literature.

---

## Part 3 — How Skill Chunking Appears in Animals: Neuroscience Evidence and Four Crucial Surprises

The biological literature strongly confirms that vertebrate brains compile repeated sequences into temporally extended units—**yet it simultaneously contradicts four naive assumptions common in robotics and hierarchical RL.**

### 3.1 Classical Neurobiological Foundations

1. **Striatal "Task-Bracketing" (Graybiel Lab):** Recording chronically from the **dorsolateral striatum (DLS)** of rats learning a T-maze habit, Jog et al. (1999 *Science*) discovered a dramatic restructuring of neural firing: early in training, DLS neurons fired continuously throughout the run, whereas after overtraining, mid-sequence firing subsided and prominent phasic bursts emerged specifically at the **start** and **stop** boundaries of the run—literally *bracketing* the entire behavioral sequence as a single executable script. Subsequent work across rodents and primates (Barnes et al., 2005 *Nature*; Smith & Graybiel, 2013 *J. Neurosci.*; Graybiel & Grafton, 2015 *Cold Spring Harb. Perspect. Biol.*; Martiros et al., 2018 *Curr. Biol.*) confirmed that task-bracketing tracks habit crystallization, degrades during extinction, and snaps back immediately upon re-acquisition, with advance sensory cueing augmenting bracketing by lowering mid-sequence deliberation load.
2. **Concomitant `D1`/`D2` Striatal Sequence Parsing (Jin & Costa Lab):** Moving beyond the textbook view of `D1` ("Go") and `D2` ("No-Go") pathways as simple opposite levers, Jin & Costa (2010 *Nature*), Jin, Tecuapetla & Costa (2014 *Nat. Neurosci.*), and Geddes, Li & Jin (2018 *Cell*) recorded and optogenetically perturbed mice executing learned multi-lever-press action sequences. Both `D1` and `D2` medium spiny neurons fire **concomitantly** at chunk start and stop boundaries; distinct subpopulations within `D1` and `D2` selectively govern **initiating** a sequence, **sustaining** ongoing execution, **switching** between sub-elements inside a heterogeneous sequence, and **aborting** execution.
3. **Habits *Are* Open-Loop Action Chunks Under Goal-Directed Control (Dezfouli & Balleine):** Dezfouli & Balleine (2012 *Eur. J. Neurosci.*; 2013 *PLoS Comput. Biol.*) unified habit theory with hierarchical RL by showing that habitual behavior is well-modeled as a **goal-directed controller selecting open-loop macro-action chunks**. Once a two-step chunk `[A1 → A2]` is compiled, selecting `A1` automatically dispatches `A2` with sharply reduced inter-action latency—and cleanly reproduces the classic **outcome-devaluation slip**: even when `A2`'s reward is freshly devalued, initiating the chunk carries the animal blindly through `A2`.
4. **Cortical Tutoring of Subcortical Habit Circuits (Ölveczky Lab, 2015):** Kawai et al. (2015 *Neuron*) trained rats on a temporally precise two-tap lever-press sequence (`700 ms` interval) and proved that **motor cortex (`M1`) is essential for *learning* the stereotyped sequence, but becomes completely dispensable once consolidated into DLS**—lesioning `M1` *after* mastery left the rapid, precise sequence wholly intact, whereas lesioning `M1` *before* training prevented learning entirely.

### 3.2 Four Major Biological Surprises That Undercut Naive HRL

If we stopped at §3.1, skill chunking would look like an unambiguous green light. Four newer findings from the same leading laboratories radically qualify that picture:

| Surprise & Primary Source | Empirical Discovery in Animals / Humans | Direct Consequence for `MVP-Full` |
| :--- | :--- | :--- |
| **Surprise A · Strict Anatomical Split** *(Yokoi & Diedrichsen, 2019 Neuron; Wong & Krakauer, 2019 Neuron)* | High-field human fMRI during weeks of sequential finger-press training proved that **premotor, parietal, and striatal regions encode chunks and whole sequences**, whereas **primary motor cortex (`M1`) represents *only* single elementary movements**, never composite chunks. | Confirms our Part 2.1 two-tier split is mandatory: `B1` (`G_m`) and elementary `B4` modes must remain clean primitives; merging chunks directly into `B1` violates biology and risks destroying elementary repertoire. |
| **Surprise B · Sensory Cue Confound in Task-Bracketing** *(Vandaele et al., 2019 eLife)* | Close inspection of rat striatal recordings across free-operant vs. discrete-trial (`DT5`) schedules revealed that many classic DLS "start/stop" boundary bursts are actually responses to **external physical cues** (lever insertion/retraction), not purely self-generated internal motor boundaries. Furthermore, both DMS and DLS encode sequences, and DLS suppressed DMS *only* under highly stereotyped cue-driven schedules. | **Warning for Demo 06 / Demo 04.3:** Clean biological chunk handoffs depend heavily on crisp external sensory boundaries. Without distinct physical detents or doorway cues (e.g., mid-air unwind apex in `D4 L2`), internal chunk triggers alias badly. |
| **Surprise C · Flexible Tasks *Block* Automatic Consolidation** *(Mizes, Lindsey, Escola & Ölveczky, 2023 Nat. Neurosci.; 2024 Nature)* | Extending Kawai et al. (2015), Ölveczky's lab proved `M1` remains **strictly indispensable for flexible, cue-guided sequences**—and stunningly, **rats trained on an automatic stereotyped sequence *alongside* a flexible cue-guided task failed to consolidate the automatic sequence into DLS!** | **Massive warning for stacked curricula (`D1→D6`, `G1→G6`):** Because our curricula continually shift contingencies across grades and demand flexible slip recovery (`D6`), biological-style DLS chunk consolidation directly conflicts with flexible control! |
| **Surprise D · Co-Articulation Without Open-Loop Chunks** *(Popp et al., 2020; eLife 96854; J. Neurosci. 2025 "Horizon 4")* | Humans forced onto suboptimal externally imposed chunks eventually **abandon** them to discover idiosyncratic chunk boundaries (Popp et al., 2020). Moreover, sequence speedups split into **"what"** (anticipating `3–4` targets ahead) vs. **"how"** (effector-specific continuous trajectory blending), and optimal feedback control models (*eLife* 96854) show smooth co-articulation emerges naturally from **multi-goal continuous feedback** without needing frozen open-loop chunks at all. | Suggests much of the smoothness we associate with "chunking" can come from **lookahead sub-goal planning + `60 Hz` `B1` continuous feedback** rather than rigid open-loop macro scripts! |

---

## Part 4 — Noise Dynamics: Do Compiled Sequences Purify or Corrupt Over Repeated Use?

A core engineering concern for any continually plastic organism is trajectory stability: **once a multi-step skill is compiled and executed thousands of times, does it smooth out into a "purer," lower-noise form, or does accumulated synaptic noise corrupt it?**

Animal and clinical motor neuroscience yields an unambiguous two-regime answer: **both happen—and the boundary between purification and corruption is governed by closed-loop feedback, adaptive variability gating, and substrate stationarity.**

### 4.1 The Purification Regime: Why Well-Maintained Skills Smooth Out

When an organism executes a skill inside an intact closed-loop sensory environment with performance feedback, repeated execution reliably **purifies** the movement along four measurable axes:

1. **Trial-to-Trial Variability Collapse & Smoothness:** Shmuelof, Krakauer & Mazzoni (2012 *J. Neurophysiol.*) studied multi-day arc-pointing mastery in humans and proved that motor skill learning shifts the speed–accuracy tradeoff primarily by **reducing execution variability and maximizing trajectory smoothness (minimum jerk)**—while leaving underlying elementary submovement kinematics invariant.
2. **Co-Articulation & Temporal Tightening:** Across reaching (Sosnik et al., 2004 *Exp. Brain Res.*) and discrete key-press sequences (Verwey, 2001 *Acta Psychol.*; Sakai et al., 2003 *Exp. Brain Res.*; *J. Neurosci.*, 2025), repeated execution fuses adjacent sub-elements into smooth, **co-articulated** continuous paths while sharply compressing within-chunk inter-response timing variance (leaving longer pauses strictly at chunk entry boundaries).
3. **Selective Crystallization Without Killing Exploration:** How does an organism purify mastered elements without freezing its ability to adapt? Songbird and rodent studies solved this mechanism:
   - In juvenile zebra finches, premotor-to-motor synapses (`HVC → RA`) strengthen **selectively on syllables that have already converged to the tutor target**, gradually drowning out the noisy exploratory drive injected by the basal-ganglia-forebrain loop (`LMAN`), while unmastered syllables remain noisily exploratory (Ravbar et al., 2012 *J. Neurosci.*; Garst-Orozco et al., 2015 *eLife*).
   - In rats performing timed motor tasks, Dhawale, Smith & Ölveczky (2017 *Annu. Rev. Neurosci.*; 2019 *Curr. Biol.*) showed that motor variability is **actively regulated by recent reward rate**: variability purifies during sustained success, then deliberately **ramps back up** the moment reward drops so the animal can rediscover lost contingencies. *(Notice how `MVP-Full v2.0`'s `NE`- and confidence-gated OU tremor $\sigma_\xi = \text{clip}(0.025 + 0.18\,\text{NE}(1 - 0.60\,\text{conf}),\; 0.025,\; 0.22)$ already implements this exact principle at the continuous `B1` layer!)*
4. **Selective Purity (Minimum Intervention / Uncontrolled Manifold):** Critically, biological purification is *not* global stiffness. Todorov & Jordan (2002 *Nat. Neurosci.*) demonstrated that skilled feedback controllers suppress noise **exclusively along task-relevant error dimensions**, while deliberately leaving variance high across task-irrelevant null-space dimensions ("uncontrolled manifold") so perturbations can be absorbed effortlessly.

### 4.2 Three Proven Corruption Regimes: How Compiled Skills Rot With Use

Purification is **not** permanent or self-sustaining. Compiled sequences actively **corrupt** under three distinct, experimentally verified regimes:

1. **Corruption Regime 1 — Feedback-Deprived Synaptic Drift (Deafened Adult Songbirds):** Even a fully "crystallized" adult zebra finch song—rehearsed hundreds of thousands of times—is not a lossless read-only ROM. When adult finches are surgically deafened (removing closed-loop auditory error feedback while keeping singing intact), their crystallized song suffers **severe acoustic and syntactic corruption** within weeks (Nordeen & Nordeen, 1992 *J. Neurosci.*). Lombardino & Nottebohm (2000 *J. Neurosci.*) showed a striking age effect: older birds with years of singing resisted degradation significantly longer (up to `51–100` weeks), demonstrating cumulative slow "motor engrainment"—**yet even the oldest birds eventually corrupted without closed-loop sensory error correction.** *Engineering lesson:* Pure open-loop macro execution always drifts under synaptic noise and `SHY` downscaling unless actively anchored by sensory feedback.
2. **Corruption Regime 2 — Extreme Over-Repetition Maladaptation (Focal Task-Specific Dystonia / "Musician's Cramp"):** The most dramatic biological proof that *use itself* can corrupt a compiled skill is **focal task-specific dystonia** (musician's dystonia, writer's cramp, golfer's yips; Altenmüller et al., 2015 *Prog. Brain Res.*; Sadnicka, Kornysheva, Rothwell & Edwards, 2018 *Nat. Rev. Neurol.*). After tens of thousands of hours of hyper-repetitive practice under tight spatiotemporal precision demands, elite violinists or pianists can suffer painless, catastrophic motor breakdown—involuntary co-contraction, finger curling, and loss of timing—**strictly while executing that specific instrument skill**, while everyday grasping and typing stay completely normal. Crucially, modern high-field imaging (Sadnicka et al., 2018; 2023 *Brain* / PMC10115231) overturned the older "blurred finger map" hypothesis, showing that **primary `S1/M1` single-finger representations frequently remain intact**—proving the corruption resides specifically inside the **high-level task-specific chunk/synergy representation**!
3. **Corruption Regime 3 — Shifting-Substrate Non-Stationarity Rot (Continual-Learning HRL):** In a continually plastic agent like `MVP-Full`, elementary motor modes (`G_m`, `b_m`) and inverse-kinematics maps (`W_mot`) continue adapting throughout life. As formalized in **HIRO** (Nachum et al., 2018 *NeurIPS*) and **HAC** (Levy et al., 2019 *ICLR*), any higher-level macro or option calling lower-level policies that keep learning experiences **continuous transition non-stationarity**: the exact sensory state reached at the end of step 1 (`m_a`) drifts away from step 2's (`m_b`) learned entry basin, silently corrupting the macro from underneath.

```mermaid
flowchart LR
  CHUNK["Compiled Multi-Step Skill Chunk (Repeated Execution)"] --> R1["Regime A · Closed-Loop Feedback + Stable Primitives"]
  CHUNK --> R2["Regime B · Feedback Deprivation / Open-Loop Drift"]
  CHUNK --> R3["Regime C · Hyper-Repetitive Narrow Over-Optimization"]
  CHUNK --> R4["Regime D · Continual Plasticity Under Shifting Primitives"]

  R1 --> P1["PURIFICATION: Variance Collapse in Task Space + Co-Articulation (Shmuelof 2012 · Dhawale 2019 · Todorov 2002)"]
  R2 --> C1["DRIFT CORRUPTION: Syllable & Sequence Rot Without Error Signal (Nordeen 1992 · Lombardino & Nottebohm 2000)"]
  R3 --> C2["CHUNK DYSTONIA: Task-Specific Synergy Collapse With Intact S1/M1 Maps (Sadnicka et al. 2018 Nat. Rev. Neurol.)"]
  R4 --> C3["SUBSTRATE ROT: Broken Semi-MDP Handoffs as G_m / b_m Shift Online (HIRO 2018 · HAC 2019)"]

  style P1 fill:#064e3b,stroke:#10b981,color:#f8fafc
  style C1 fill:#7c2d12,stroke:#f59e0b,color:#fff
  style C2 fill:#7f1d1d,stroke:#ef4444,color:#fff
  style C3 fill:#7f1d1d,stroke:#ef4444,color:#fff
```

| Stability Regime | Driving Mechanism | Observed Behavioral Outcome | Primary Evidence | `MVP-Full` Analogue |
| :--- | :--- | :--- | :--- | :--- |
| **Purification** | Closed-loop error feedback + reward-gated variability (`NE/LMAN`) | Lower task-space jitter, smooth co-articulation, loose null-space adaptability | Shmuelof et al. (2012); Dhawale et al. (2019); Todorov & Jordan (2002) | `B1` `60 Hz` $G_m$ + confidence-scaled OU tremor $\sigma_\xi$ |
| **Feedback-Deprived Drift** | Open-loop execution without sensory mismatch correction | Progressive sequence rot (weeks in young adults; `51–100` wk in older birds) | Nordeen & Nordeen (1992); Lombardino & Nottebohm (2000) | Blind timed macro handoffs + unanchored NREM `SHY` decay |
| **Over-Practice Corruption** | Extreme repetitive narrowing & abnormal gain amplification | Task-specific synergy breakdown ("musician's cramp") despite intact finger maps | Altenmüller et al. (2015); Sadnicka et al. (2018 *Nat. Rev. Neurol.*) | Chronic `W_d2` / habit lock-in or lateralized rail over-fitting ([Design Note 02](../architecture/EMERGENT_HANDEDNESS_NOTES.md)) |
| **Shifting-Substrate Rot** | Lower-level policies keep adapting beneath static high-level pointers | Step-1 exit misses Step-2 initiation; macro silently loses reliability | Nachum et al. (2018 HIRO); Levy et al. (2019 HAC) | Online `W_mot`, $G_m$, $b_m$ adaptation underneath compiled `B4` chunk pointers |

---

## Part 5 — Does Mastering Sophisticated Skills Obliterate Simple Skills? (Doctors, Musicians, Chess Masters & Microglia)

A deeply practical question for lifelong curriculum stacking is whether building sophisticated macro-skills degrades or **obliterates** elementary primitives—the intuitive puzzle of whether experienced physicians would fail medical-school basic-science exams even while reliably curing patients, or whether concert musicians struggle to play simple scales compared to teenagers.

Cognitive psychology and motor neuroscience give a remarkably precise answer: **in healthy biological brains, mastery does *not* literally obliterate simple skills—instead, chunking produces three distinct "expert deficits" that mimic obliteration from the outside. In an artificial architecture without hardware isolation, however, literal obliteration *will* happen unless explicitly engineered out.**

### 5.1 Physicians vs. Medical-School Exams: *Knowledge Encapsulation* & the *Intermediate Effect*

Schmidt, Boshuizen & Hobus (1988), Schmidt & Boshuizen (1993 *Cogn. Sci.*), and Rikers, Schmidt & Boshuizen (2000 *Contemp. Educ. Psychol.*) empirically documented the exact clinical paradox: when asked to read a patient case and write down all relevant pathophysiological explanations, **intermediate medical students recall *significantly more* explicit basic biomedical details than experienced attending physicians**, even though the experienced physicians arrive at faster, more accurate diagnoses and cures!

Why does this **"Intermediate Effect"** occur? Not because seasoned clinicians deleted physiology from memory, but through **Knowledge Encapsulation**:
- Novices reason step-by-step through long, explicit chains of basic biomedical causality (`pathogen → inflammatory cascade → capillary leak → edema`).
- Through repeated clinical practice, those multi-step causal chains get **encapsulated** under compact, high-level clinical labels and **"illness scripts"** (cognitive chunks) that map symptom clusters directly to treatment actions.
- Crucially, Schmidt & Boshuizen (1993) and Rikers et al. (2000) proved that basic biomedical knowledge is **still intact and unpackable** whenever a rare or atypical case breaks the clinical script—and Schmidt et al. (1998) added the honest methodological caveat that the raw recall-count drop largely disappears under strict time limits, confirming the effect reflects **compressed script access and exam-format mismatch**, not literal erasure.

### 5.2 Concert Musicians & Athletes vs. Simple Scales: *Expertise-Induced Amnesia* & *Reinvestment Choking*

Do master pianists or violinists play scales worse than teenagers? Empirically, **no**—their scale execution is faster, smoother, and more rhythmically uniform. What *does* break down is **declarative, step-by-step conscious inspection of elementary mechanics**:
- **Expertise-Induced Amnesia (Beilock & Carr, 2001 *JEP:G*; Beilock, Carr, MacMahon & Starkes, 2002 *JEP:G*):** Once a multi-step motor sequence (a golf putt, soccer dribble, or musical passage) is compiled into a procedural chunk, experts lose explicit episodic memory of *which* elementary sub-steps they just executed—often reporting far less mechanical detail about a putt they just sank than novices do.
- **Reinvestment / Explicit-Monitoring Choking (Masters, 1992 *Br. J. Psychol.*; Beilock et al., 2002; Høffding & Montero, 2019):** If an experimental protocol forces an expert golfer, musician, or surgeon to consciously monitor and execute individual elementary sub-movements step-by-step ("reinvestment"), **their performance actively degrades back toward novice accuracy**, whereas novices actually *benefit* from step-by-step monitoring! Chunk compilation does not erase the low-level motor primitives; rather, forcing high-level executive control to micromanage an automated chunk injects timing desynchronization and interference.

### 5.3 Attention Hijacking: The *Einstellung* (Mental Set) Effect

The third cognitive cost of sophisticated chunks is the most dangerous for continually trained AI agents. Bilalić, McLeod & Gobet (2008 *Cogn. Psychol.* & *Cognition*) presented expert and master chess players with board positions containing **both** a familiar 5-move tactical chunk ("smothered mate") **and** a shorter, simpler 3-move checkmate. Even when explicitly instructed to look for the shortest solution—and even while verbally reporting that they were searching for a better move—eye-tracking proved that the familiar 5-move chunk **hijacked visual attention back to its own squares**, slashing masters' performance by **~3 standard deviations (~600 Elo rating points!)**—reducing masters to the functional level of club amateurs on that position.

**Direct lesson:** Sophisticated chunks do not have to *erase* simple skills to defeat them; by winning selection faster and biasing perceptual attention toward familiar cues, **chunks dynamically occlude simpler elementary solutions** when task structure shifts.

### 5.4 When Simple Skills *Are* Literally Obliterated — Architectural Warning for `MVP-Full`

Why do biological brains escape literal obliteration? Because **(a)** primary `M1` elementary movements and premotor/striatal chunks occupy **physically separate neural populations** (Yokoi & Diedrichsen, 2019), and **(b)** goal-directed `DMS` remains wired in parallel alongside habitual `DLS`.

In [`organism/python/mvp_full.py`](../organism/python/mvp_full.py#L924-L967), however, `MVP-Full` runs active **microglial `C1q/C3` slot recycling** during every NREM cycle (`_run_nrem_maintenance()`): any non-cardinal slot satisfying `_slot_utility[j] < 0.22` and `_slot_recent_use[j] < 0.12` is wiped clean (`W_d1 = 0`, `W_d2 = 0`, `G_m = 0`) and reassigned to a fresh random vector! Consequently:
- **Failure Path 1 (Microglial Starvation):** If a recruited chunk `[m_a → m_b]` captures all `B4` selections for that phase without passing `_slot_recent_use` and `_slot_utility` credit downward to `m_a` and `m_b`, microglial pruning will literally **delete the elementary synergy modes the chunk points to**!
- **Failure Path 2 (Flat Weight Sharing / Lateralization Lock-In):** If chunk learning directly mutates shared `B1` gain matrices or `W_mot` inverse kinematics without per-channel protection, new macro-habits overwrite elementary symmetry—a milder version of which we already observed empirically as **spontaneous motor handedness** in [Design Note 02](../architecture/EMERGENT_HANDEDNESS_NOTES.md) (where `B4` 2-slot crystallization + scalar `W_mot` RLS freezing crippled bilateral turning in `v1.2` while becoming a calm lateralized specialization in `v2.0`).

| Domain / System | Are Simple Skills Literally Erased? | Actual Mechanism | Behavioral Symptom Observed |
| :--- | :---: | :--- | :--- |
| **Doctors vs. Med-School Exams** *(Schmidt & Boshuizen, 1993; Rikers et al., 2000)* | **No** *(unpackable on atypical cases)* | **Knowledge Encapsulation** into clinical illness scripts | Experts cure patients faster while recalling fewer explicit textbook physiology steps (*Intermediate Effect*) |
| **Musicians / Athletes vs. Simple Mechanics** *(Masters, 1992; Beilock & Carr, 2001, 2002)* | **No** *(scales stay faster & cleaner)* | **Expertise-Induced Amnesia & Reinvestment** | Conscious step-by-step monitoring disrupts proceduralized timing and induces choking |
| **Chess Masters vs. Shorter Simple Mates** *(Bilalić, McLeod & Gobet, 2008)* | **No** *(dynamically occluded)* | ***Einstellung* (Mental Set) Hijacking** | Familiar 5-move chunk hijacks attention, dropping performance **~3 SD (~600 Elo)** on a simpler 3-move win |
| **Naive `MVP-Full` Chunking** *(without Part 2.4 guardrails)* | **YES — Literal Erasure!** | **Microglial `C1q/C3` Starvation & Weight Overwrite** | Chunks starve constituent elementary modes of `recent_use`, causing NREM pruning to delete them |

---

## Part 6 — Adversarial Red-Team: Seven Hard Reasons Why Skill Chunking Will Fail Here

Setting aside optimism, what does the combined HRL and neuroscience evidence say about **why adding `B5 → B4` skill chunking to `MVP-Full v2.0` will fail**—or fail to solve the exact problem we want solved? There are **seven concrete failure modes**, and the first two alone challenge the entire premise.

### Failure Mode 1 — The Bootstrap / Zero-Hit Paradox *(Showstopper for Demo 06 `D4 L2`)*

Any offline motif miner (`B5 → B4`) can **only compile sequences that have already succeeded and earned verified caloric confirmation (`INV-05`)**. Look directly at our empirical data in [Paper 15 §7.3](./Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md):
- In `D1 → D6`, `MVP-Full v2.0` graduates `D1`, `D2`, `D3`, and `D4 L0–L1` (`229.2` clean resets), then logs **`0/6` graduations at `D4 L2`** (*open & unwind wrist past `-8°`, then immediately reverse into re-gripping within a single unrewarded trial*).
- Because `B5` receives **zero winning `D4 L2` trajectories**, a `B5 → B4` chunk compiler has **nothing to mine**. It literally cannot invent an unbridged two-phase turnaround!
- Conversely, in `Solo D5` (where continuous screw depth `s[13]` and tactile thread detents `s[12]` reward post-reset regrip–twist strokes), `v2.0` *already* self-organizes **`64.2` cyclical finger gaits and `37.7` full multi-stroke screw completions** without any macro-chunking layer at all!

**Bottom line:** Chunking cannot bridge a zero-hit multi-step discovery wall; it only compresses paths the agent has already discovered.

### Failure Mode 2 — Options Actively *Hurt* Learning & Are Subsumed by Flat Replay *(Jong, Hester & Stone, 2008)*

In one of the most important empirical stress-tests in hierarchical RL—*"The Utility of Temporal Abstraction in Reinforcement Learning"* (**Jong, Hester & Stone, 2008 *AAMAS***)—the authors tested whether adding temporal options ("skill chunks") actually speeds up RL agents in practice. Their results were sobering:
1. Even when the agent was **handed exact oracle subgoal options**, adding those options **substantially *degraded* learning performance** relative to flat elementary actions, because extra macro-actions inflated the decision space and caused pathological early commitments during exploration!
2. When options were instead discovered from trajectory replay, **flat Experience Replay alone matched or outperformed the learned options**, unless the options' **initiation sets were aggressively restricted** to narrow bottleneck states.

Look at `MVP-Full v2.0`: we *already* run `B5` awake reverse `SWR` bursts, `192`-episode `B5_LTM` transition recall with a `1.25×` sequential multiplier, and `12`-episode interleaved NREM sleep replay! Adding macro-chunks without ultra-tight initiation scoping risks paying Jong et al.'s action-space exploration penalty while merely duplicating credit assignment that flat `B5` replay already provides.

### Failure Mode 3 — Option Degeneration & Brittle Deliberation Penalties *(Bacon, Harb & Precup, 2017; Harb et al., 2018)*

End-to-end hierarchical skill frameworks such as **Option-Critic** (Bacon, Harb & Precup, 2017 *AAAI*) notoriously suffer **option degeneration**:
- Without regularization, termination probabilities $\beta \to 1$ (**1-step collapse**: every chunk aborts after one tick, reducing to noisy flat primitives with extra parameters) OR $\beta \to 0$ (**permanent lock-in**: a single chunk refuses to terminate and hijacks control).
- Adding a fixed **deliberation cost** $\eta$ (Harb, Bacon, Klissarov & Precup, 2018 *AAAI*) stabilizes option length on a single stationary MDP—but in continually staged curricula (`D1 → D6`, `G1 → G6`) where reward magnitude, pacing, and trial horizon shift sharply across grades, a fixed $\eta$ is fundamentally brittle (recent work on *opportunity-cost* termination confirms fixed $\eta$ breaks whenever reward scale changes).

### Failure Mode 4 — Shifting-Substrate Non-Stationarity Rot *(Nachum et al., 2018 HIRO; Levy et al., 2019 HAC)*

Unlike frozen factory motion primitives, `MVP-Full` is continually plastic by design (`INV-04`, `INV-07`): `W_mot`, per-mode `G_m`, and mode biases `b_m` adapt continuously across days. As proven in **HIRO** (Nachum et al., 2018 *NeurIPS*) and **HAC** (Levy et al., 2019 *ICLR*), hierarchical learning over continually adapting lower-level policies violates the semi-MDP stationarity assumption: a chunk `[m_a → m_b]` compiled during `D3` or `G3` experiences silent transition drift whenever `G_{m_a}` adapts during `D4` or `G4`, causing Step 1's exit state to miss Step 2's entry basin unless we either freeze primitives (violating continual plasticity) or implement complex off-policy subgoal relabeling.

### Failure Mode 5 — `B4` Action-Space Dilution on High-DoF Bodies (`38 → 46+` Modes)

On Demo 06 (`P = 7`), `B4` already arbitrates a `38`-slot divisive auction (trimmed aggressively from `98` quadratic pairs in `v2.0` specifically to stop selection dilution!). Even adding `6–8` recruited chunks expands the auction to `44–46` slots whenever multiple initiation cones overlap, shrinking `Q`-margins and threatening to push `NoiseFlip %` back up from `v2.0`'s clean `7.9%` ([Paper 15 §7.3](./Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md)).

### Failure Mode 6 — Open-Loop Slip Fragility & Boundary-Trigger Aliasing *(Dezfouli & Balleine, 2013; Vandaele et al., 2019)*

Chunk handoffs face a classic Catch-22:
- **Time-triggered handoffs** break immediately on physical perturbations—for example, a `30%` friction-drop slip in Demo 06 `D6` or an obstacle bump in Demo 04.3 causes the chunk to advance from *twist* to *release* (or *carry* to *drop*) at the wrong physical phase.
- **Sensory-boundary handoffs** ($\hat{k}_t \cdot \hat{k}_{\text{exit},r} > 0.80$) suffer from **perceptual aliasing and cue dependence** (Vandaele et al., 2019 *eLife*): noisy tactile transients trigger premature mid-stroke cutoffs, while missing an expected sensory peak leaves the chunk hanging until $\tau_{\max,r}$ expires (risking a hard wrist-stop slam).

### Failure Mode 7 — The Mizes & Ölveczky (2024) Flexibility Conflict & *Einstellung* Carryover

Finally, our core mission is **stacked multi-grade continual learning** (`G1 → G2 → G3 → G4 → G4.5 → G5R → G6` and `D1 → D2 → D3 → D4 → D5 → D6`), where the organism must rapidly invert or recompose earlier habits (`G2` hold-still → `G3` carry → `G4.5` drop & leave; `D3` twist → `D4` release & unwind).
- In [Paper 15 §7.4](./Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md), static `B5_LTM` *without* reconsolidation caused severe proactive interference (`18,132` recalls of obsolete `G2` hold-in-place memories froze `G3` carrying!).
- Compiled motor chunks are *even stickier* than episodic recall biases (Dezfouli & Balleine, 2013; Bilalić et al., 2008). If chunk strength decays slowly, chunks forged in `D3` or `G2` become severe ***Einstellung* traps** fighting `D4`/`G3`; if chunk strength decays aggressively on every contingency shift, we reproduce **Mizes et al. (2024 *Nature*)**: flexible interleaved curricula structurally prevent subcortical chunks from ever stabilizing!

### 6.1 Red-Team Risk & Severity Matrix

| # | Failure Mode | Primary Evidence | Impact on `MVP-Full` | Mitigable Inside Part 2 Blueprint? |
| :---: | :--- | :--- | :---: | :--- |
| **1** | **Bootstrap / Zero-Hit Paradox** | Demo 06 `D4 L2` (`0/6` wins in Paper 15) | **Fatal for discovery** | **No** — structural limit of any post-hoc chunk miner |
| **2** | **Options Hurt Learning / Matched by Replay** | Jong, Hester & Stone (2008 *AAMAS*) | **High** | **Partially** — strict cosine initiation masking (`> 0.82`) helps, but ceiling remains |
| **3** | **Option Degeneration & Brittle $\eta$** | Bacon et al. (2017); Harb et al. (2018) | **Medium–High** | **Partially** — offline motif mining avoids online $\beta$-collapse, but exit thresholds stay sensitive |
| **4** | **Shifting-Substrate Non-Stationarity** | Nachum et al. (2018 HIRO); Levy et al. (2019 HAC) | **High** (long horizon) | **Partially** — requires slow primitive drift + reconsolidation decay |
| **5** | **`B4` Action-Space Dilution** | `38 → 46` slots on 7-DoF Demo 06 | **Medium** | **Yes** — strict cap (`<= 6`) + initiation mask |
| **6** | **Slip Fragility & Boundary Aliasing** | Dezfouli & Balleine (2013); Vandaele et al. (2019) | **High** (`D6` slips) | **Partially** — closed-loop `B1` inside steps + hard abort mitigates damage, not misfires |
| **7** | **Flexibility Conflict & *Einstellung*** | Mizes et al. (2024 *Nature*); Bilalić et al. (2008) | **High** (stacked grades) | **Tension irreducible** — fast dissolution blocks consolidation; slow dissolution causes *Einstellung* |

---

## Part 7 — Decision Matrix, Architectural Alternatives & Go / No-Go Verdict

Synthesizing Parts 2–6 resolves the seeming contradiction between *"animals clearly chunk skills"* and *"HRL options routinely fail"*: **chunking and compositional planning are two different biological organs solving two opposite phases of learning.**

```mermaid
flowchart LR
  P0["Separately Mastered Primitives (e.g. D1 Grip + D3 Twist + D4 L1 Unwind)"] --> DISC["Phase 1 · DISCOVERY & FLEXIBLE RECOMPOSITION — Hippocampal Forward/Reverse Replay + Prefrontal/DMS Successor Sub-Goal Chaining (Solves D4 L2 & D6 Slips)"]
  DISC -->|"First Verified End-to-End Multi-Step Wins"| AUTO["Phase 2 · POST-DISCOVERY AUTOMATION — Graybiel DLS Task-Bracketing Chunking (Compresses Variance & Deliberation Cost on Mature Repeating Cycles like Solo D5)"]
  AUTO -->|"Rule Change / Slip / Mismatch (NE + LHb)"| DISC

  style P0 fill:#1e293b,stroke:#38bdf8,color:#f8fafc
  style DISC fill:#064e3b,stroke:#10b981,color:#f8fafc
  style AUTO fill:#1e1b4b,stroke:#a78bfa,color:#f8fafc
```

### 7.1 Head-to-Head Comparison: Where Chunking Fits vs. What Actually Solves Our Frontier

| Target Capability | Will `B5 → B4` Skill Chunking Solve It? | What Actually Solves It |
| :--- | :---: | :--- |
| **Solving unrewarded within-trial phase reversals (`Demo 06 D4 L2`, cold-start `D6`)** | **No** *(Bootstrap Paradox: `0` winning trajectories to mine)* | **(A) World-Side Fading Sub-Goal Bridge** (confirm unwind apex before requiring re-grip, mirroring Astra's `G4.5B`), OR **(B) Bidirectional Forward+Reverse Replay / Successor-Feature Sub-Goal Chaining** so `MVP-Full` can link separately mastered `D4 L1` + `D1` before end-to-end reward arrives |
| **Flexible slip recovery & delayed ecological replanning (`D6` slips, Scrub-Jay caching)** | **No** *(actively fights flexibility: Mizes et al., 2024; Bilalić et al., 2008)* | **Goal-conditioned sub-goal selection (`DMS` / Prefrontal-like)** + `60 Hz` `B1` continuous reflexes + `B4` two-tier IOR |
| **Cutting decision chatter, speeding up & purifying *already-discovered* repeating loops (`Solo D5` screwing, mature `G5R` relays)** | **Yes — *if* strictly gated** *(Part 2 blueprint)* | Post-mastery, initiation-scoped `B5 → B4` task-bracketing with closed-loop `B1` inside steps, `recent_use` primitive protection, and Nader–Pedreira chunk dissolution |

### 7.2 Falsifiable Go / No-Go Gates Before Committing Code

We recommend **deferring `B5 → B4` skill chunking (`NO-GO` as the immediate `v2.1` priority)** until we first separate **curriculum bridging** from **compositional planning**, governed by three falsifiable decision gates:

1. **Gate 1 — Isolate Teaching vs. Brain on `D4 L2` (World-Side Diagnostic First):** Before modifying `organism/`, test whether a minimal **fading sub-goal bridge** on `D4 L2` (micro-confirming the `-8°` unwind apex while fading to `0%` over `L2 → L4`, mirroring Astra's `G4.5B → G5R` discovery in Demo 04.3) lets **untouched `MVP-Full v2.0`** graduate `D4` and flow seamlessly into `D5` and `D6`.
   - *If `v2.0` passes with a fading bridge:* `D4 L2` was a pedagogy bridge gap, not a chunking failure.
   - *If `v2.0` still stalls after the bridge fades:* we have clean empirical justification to open the next organism architecture tier.
2. **Gate 2 — Prioritize Compositional Planning Over Habit Compression (`Design Note 01` Next Tier):** If an organism-side upgrade is warranted for zero-hit multi-step composition (`D4 L2`, `D6` pick-up→seat→screw, Scrub-Jay caching), design and red-team **Bidirectional Sub-Goal Chaining / Successor Representations** ([Paper 07](./Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md); [Design Note 01](../architecture/FUTURE_MEMORY_NOTES.md)) *first*—because composition solves **pre-discovery stitching** (`A` + `B` → `A→B`) where chunking is structurally blind.
3. **Gate 3 — Strict Criteria If/When Chunking Is Eventually Tested (`Solo D5` & `G5R`):** Only implement the Part 2 `B5 → B4` Task-Bracketing module when testing **post-discovery efficiency** on tasks `v2.0` *already* solves (`Solo D5`, mature `G5R`), and require it to beat untouched `v2.0` simultaneously on:
   - Higher multi-stroke completions / relays per simulated day;
   - Lower `B4` switching frequency and `NoiseFlip %`;
   - **Zero** regression on `D1–D3` / `G1–G4.5` graduation or `D6` slip recovery (ruling out *Einstellung* carryover and Jong et al., 2008 option drag);
   - **Zero** microglial loss of constituent elementary modes.

---

## Primary References

### Animal Neuroscience, Striatal Chunking & Motor Control
- **Barnes, T. D., Kubota, Y., Hu, D., Jin, D. Z., & Graybiel, A. M. (2005).** Activity of striatal neurons reflects dynamic encoding and recoding of procedural memories. *Nature*, 437(7062), 1158–1161.
- **Dezfouli, A., & Balleine, B. W. (2012).** Habits, action sequences and reinforcement learning. *European Journal of Neuroscience*, 35(7), 1036–1051.
- **Dezfouli, A., & Balleine, B. W. (2013).** Actions, action sequences and habits: Evidence that goal-directed and habitual action control are hierarchically organized. *PLoS Computational Biology*, 9(12), e1003364.
- **Dhawale, A. K., Smith, M. A., & Ölveczky, B. P. (2017).** The role of variability in motor learning. *Annual Review of Neuroscience*, 40, 479–498.
- **Dhawale, A. K., Miyamoto, Y. R., Smith, M. A., & Ölveczky, B. P. (2019).** Adaptive regulation of motor variability. *Current Biology*, 29(21), 3551–3562.
- **Garst-Orozco, J., Babadi, B., & Ölveczky, B. P. (2015).** A neural circuit mechanism for regulating vocal variability during song learning in zebra finches. *eLife*, 3, e03697.
- **Geddes, C. E., Li, H., & Jin, X. (2018).** Optogenetic editing reveals the hierarchical organization of learned action sequences. *Cell*, 174(1), 32–43.
- **Graybiel, A. M., & Grafton, S. T. (2015).** The striatum: Where skills and habits meet. *Cold Spring Harbor Perspectives in Biology*, 7(8), a021691.
- **Jin, X., & Costa, R. M. (2010).** Start/stop signals emerge in nigrostriatal circuits during sequence learning. *Nature*, 466(7305), 457–462.
- **Jin, X., Tecuapetla, F., & Costa, R. M. (2014).** Basal ganglia subcircuits distinctively encode the parsing and concatenation of action sequences. *Nature Neuroscience*, 17(3), 423–430.
- **Jog, M. S., Kubota, Y., Connolly, C. I., Hillegaart, V., & Graybiel, A. M. (1999).** Building neural representations of habits. *Science*, 286(5445), 1745–1749.
- **Kawai, R., Markman, T., Poddar, R., Ko, R., Fantana, A. L., Dhawale, A. K., Kampff, A. R., & Ölveczky, B. P. (2015).** Motor cortex is required for learning but not for executing a motor skill. *Neuron*, 86(3), 800–812.
- **Lombardino, A. J., & Nottebohm, F. (2000).** Age at deafening affects the stability of learned song in adult male zebra finches. *Journal of Neuroscience*, 20(13), 5054–5064.
- **Martiros, N., Burgess, A. A., & Graybiel, A. M. (2018).** Inversely active striatal projection neurons and interneurons selectively delimit useful behavioral sequences. *Current Biology*, 28(4), 560–573.
- **Mizes, K. G. C., Lindsey, J., Escola, G. S., & Ölveczky, B. P. (2023).** Dissociating the contributions of sensorimotor striatum to automatic and visually guided motor sequences. *Nature Neuroscience*, 26, 1791–1804.
- **Mizes, K. G. C., Lindsey, J., Escola, G. S., & Ölveczky, B. P. (2024).** Motor cortex guides the execution of flexible motor sequences and prevents subcortical consolidation. *Nature*, 633, 149–157.
- **Nordeen, K. W., & Nordeen, E. J. (1992).** Auditory feedback is necessary for the maintenance of stereotyped song in adult zebra finches. *Behavioral and Neural Biology*, 57(1), 58–66.
- **Popp, N. J., Yokoi, A., Gribble, P. L., & Diedrichsen, J. (2020).** The effect of instruction on motor skill learning. *Journal of Neurophysiology*, 124(5), 1449–1457.
- **Ravbar, P., Lipkind, D., Parra, L. C., & Tchernichovski, O. (2012).** Vocal exploration is locally regulated during song learning. *Journal of Neuroscience*, 32(10), 3422–3432.
- **Sakai, K., Kitaguchi, K., & Hikosaka, O. (2003).** Chunking during human visuomotor sequence learning. *Experimental Brain Research*, 152(2), 229–242.
- **Shmuelof, L., Krakauer, J. W., & Mazzoni, P. (2012).** How is a motor skill learned? Change and invariance at the levels of task success and trajectory control. *Journal of Neurophysiology*, 108(2), 578–594.
- **Smith, K. S., & Graybiel, A. M. (2013).** A dual operator view of habitual behavior reflecting cortical and striatal dynamics. *Neuron*, 79(2), 361–374.
- **Sosnik, R., Hauptmann, B., Karni, A., & Flash, T. (2004).** When practice leads to co-articulation: The evolution of geometrically defined movement primitives. *Experimental Brain Research*, 156(4), 422–438.
- **Todorov, E., & Jordan, M. I. (2002).** Optimal feedback control as a theory of motor coordination. *Nature Neuroscience*, 5(11), 1226–1235.
- **Vandaele, Y., Mahajan, N. R., Ottenheimer, D. J., Richard, J. M., Mysore, S. P., & Janak, P. H. (2019).** Distinct recruitment of dorsomedial and dorsolateral striatum erodes with extended training. *eLife*, 8, e49536.
- **Verwey, W. B. (2001).** Concatenating familiar movement sequences: The versatile cognitive processor. *Acta Psychologica*, 106(1–2), 69–95.
- **Wong, A. L., & Krakauer, J. W. (2019).** Why are sequence representations in primary motor cortex so elusive? *Neuron*, 103(6), 956–958.
- **Yokoi, A., & Diedrichsen, J. (2019).** Neural organization of hierarchical motor sequence representations in the human neocortex. *Neuron*, 103(6), 1178–1190.

### Clinical Neurology & Cognitive Science of Expertise
- **Altenmüller, E., Ioannou, C. I., & Lee, A. (2015).** Apollo's curse: Neurological causes of motor impairments in musicians. *Progress in Brain Research*, 217, 89–106.
- **Beilock, S. L., & Carr, T. H. (2001).** On the fragility of skilled performance: What governs choking under pressure? *Journal of Experimental Psychology: General*, 130(4), 701–725.
- **Beilock, S. L., Carr, T. H., MacMahon, C., & Starkes, J. L. (2002).** When paying attention becomes counterproductive: Impact of divided versus skill-focused attention on novice and experienced performance of sensorimotor skills. *Journal of Experimental Psychology: Applied*, 8(1), 6–16.
- **Bilalić, M., McLeod, P., & Gobet, F. (2008).** Why good thoughts block better ones: The mechanism of the pernicious Einstellung (set) effect. *Cognition*, 108(3), 652–661. *(See also Cognitive Psychology, 56(4), 253–274.)*
- **Høffding, S., & Montero, B. G. (2019).** Not being there: An analysis of expertise-induced amnesia. *Mind & Language*, 35(5), 609–629.
- **Masters, R. S. W. (1992).** Knowledge, knerves and know-how: The role of explicit versus implicit knowledge in the breakdown of a complex motor skill under pressure. *British Journal of Psychology*, 83(3), 343–358.
- **Rikers, R. M. J. P., Schmidt, H. G., & Boshuizen, H. P. A. (2000).** Knowledge encapsulation and the intermediate effect. *Contemporary Educational Psychology*, 25(2), 150–166.
- **Sadnicka, A., Kornysheva, K., Rothwell, J. C., & Edwards, M. J. (2018).** A unifying motor control framework for task-specific dystonia. *Nature Reviews Neurology*, 14(2), 116–124.
- **Schmidt, H. G., & Boshuizen, H. P. A. (1993).** On the origin of intermediate effects in clinical case recall. *Memory & Cognition*, 21(3), 338–351. *(See also Cognitive Science, 17(3), 439–466.)*
- **Schmidt, H. G., Boshuizen, H. P. A., & Hobus, P. P. M. (1988).** Transitory stages in the development of medical expertise: The "intermediate effect" in clinical case representation studies. *Proceedings of the 10th Annual Conference of the Cognitive Science Society*, 139–145.

### Hierarchical Reinforcement Learning & Temporal Abstraction Failure Modes
- **Bacon, P.-L., Harb, J., & Precup, D. (2017).** The Option-Critic architecture. *Proceedings of the AAAI Conference on Artificial Intelligence*, 31(1).
- **Harb, J., Bacon, P.-L., Klissarov, M., & Precup, D. (2018).** When waiting is not an option: Learning options with a deliberation cost. *Proceedings of the AAAI Conference on Artificial Intelligence*, 32(1).
- **Jong, N. K., Hester, T., & Stone, P. (2008).** The utility of temporal abstraction in reinforcement learning. *Proceedings of the 7th International Joint Conference on Autonomous Agents and Multiagent Systems (AAMAS)*, 299–306.
- **Levy, A., Konidaris, G., Platt, R., & Saenko, K. (2019).** Learning multi-level hierarchies with hindsight (HAC). *International Conference on Learning Representations (ICLR)*.
- **Nachum, O., Gu, S., Lee, H., & Levine, S. (2018).** Data-efficient hierarchical reinforcement learning (HIRO). *Advances in Neural Information Processing Systems (NeurIPS)*, 31.
