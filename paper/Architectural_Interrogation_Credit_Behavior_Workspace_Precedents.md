# Interrogating the Full-Organism Architecture: Credit Assignment Windows, Behavioral Composition, Emergent Workspaces, Historical Precedents, and Cross-Disciplinary Homologies

> **Scope & Epistemic Stance:** This companion monograph performs a non-mutating architectural audit of our general, embodiment-agnostic **Full-Organism Continual Learning Architecture (`MVP-Full`)** defined in [`architecture/full_organism_architecture.xml`](../architecture/full_organism_architecture.xml) and synthesized across Papers 01–05. Rather than proposing architectural changes, it interrogates five foundational questions about how the existing 12-block, 8-circuit graph actually behaves: **(1)** how credit assignment and episodic recording windows operate, **(2)** how behaviors accumulate, scale in vigor, decay, and compose via resequencing or overlaying, **(3)** whether a Global Workspace and self-monitoring (including mid-sequence action cancellation) can emerge, **(4)** who has attempted similar whole-system maps before, and **(5)** how the architecture maps onto major concepts in systems biology and outside biology. Where a property emerges natively from the current graph, we trace the exact blocks and edges; where an explicit implementation choice or open boundary remains, we state it plainly.

---

## Part 1 — Credit Assignment, Selective Memory, and Event Segmentation

### 1.1 How the Architecture Assigns Credit Across Four Decoupled Regimes

Standard deep reinforcement learning tries to push a single scalar reward gradient through one monolithic parameter matrix using global backpropagation through time (BPTT). `MVP-Full` deliberately refuses that design. Instead, credit assignment is split into **four structurally decoupled, locally computed mechanisms** operating across four distinct timescales (`INV-04`), so that fast physical recalibration never corrupts slow procedural habits, and slow ecological adaptation never relies on fragile synaptic weights:

| Credit Tier | Blocks & Edges | Timescale / Window | Teaching Signal (Error / Gate) | What Gets Updated | Biological Mechanism |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Fast Body Kinematics** | `B1_ACT`, `B1_SENS` (`e01–e03`) | 100–500 Hz (~10–100 ms RLS forgetting window) | Self-generated efference-copy error $e_m, e_s$ (zero reward needed) | Local forward kinematics / sensor-cancellation weights | Cerebellar climbing-fiber error & spinal adaptation |
| **2. Short-Horizon Procedural Habits** | `B4` gated by `B2 → B3` (`e04–e10`, `e15–e16`) | 5–15 Hz (~0.5–3 s eligibility trace) | Signed homeostatic TD error $\delta_t = \Delta D(h_t) + \gamma V(z') - V(z)$ (`DA`) + `AC5` anti-drift | `B4` D1 Go / D2 No-Go skill-slot weights & value predictor $V(z_t)$ | Striatal 3-factor `e-prop` / Mushroom Body `KC→MBON` + `MBON→DAN` |
| **3. Long-Horizon Delayed Credit** | `B4 ↔ B5` gated by `B3` (`e17`, `e22–e23`) | Seconds to ~10 min silent tags + 50 ms bursts | Verified viability breakthrough (`B0A → B2 → B3` phasic `DA`) or acute novelty (`NE/LC`) | Selectively writes winning silent-tagged trajectory from `B5` into `B4` LTM | Hippocampal `CA1` BTSP + Synaptic Tagging & Capture (`STC`) + Awake `SWR` replay |
| **4. Ultra-Slow Ecological Priors** | `B0A → B3` (`e24–e27`) | Hours → Weeks → Lifetime | Integrated chronic allostatic stress/scarcity load (`e26`) & cumulative intake/burn (`e24`) | Non-synaptic gland masses ($M_{\text{stress}}, M_{\text{scarcity}}$) & rheostatic setpoints $h^*$ | Endocrine gland-mass dynamical compensation (Karin & Alon, 2017) & epigenetic GR tuning |

```mermaid
flowchart LR
  subgraph T1["Tier 1: ms (Self-Supervised)"]
    B1["B1_ACT / B1_SENS — Local RLS Forward Models"] -->|"e_m, e_s"| B1
  end

  subgraph T2["Tier 2: 0.1–3 s (3-Factor Local Trace)"]
    B4["B4 Skill Slots — D1 Go / D2 No-Go + AC5"]
    B2B3["B2 Viability + B3 DA/NE/ACh/5-HT — Signed TD Error δ_t"]
    B2B3 -->|"e16: Immediate δ_t × trace"| B4
    B4 -->|"e10: Value V(z_t)"| B2B3
  end

  subgraph T3["Tier 3: s–10 min (Tag & Capture)"]
    B5["B5 Modern-Hopfield Buffer — Decaying Silent Tags"]
    B4 -->|"e22: Cheap silent tag"| B5
    B2B3 -->|"e17: Major DA / LC-NE Burst"| B5
    B5 -->|"e23: 50 ms Reverse SWR Replay"| B4
  end

  subgraph T4["Tier 4: Days–Lifetime (Non-Synaptic)"]
    B0A["B0A Gland Mass & Setpoints h*"]
    B2B3 -->|"e26: Chronic Stress Load"| B0A
    B0A -->|"e27: Gain Curves & h*"| B2B3
  end
```

Mathematically, credit flows backward through time **without backpropagating gradients through a neural graph**:

1. **In `B4` (short horizon, $\tau_e \approx 0.5\text{–}3\text{ s}$):** Each synapse maintains a local eligibility trace $e_{ij}(t)$ that decays exponentially, updated only when both presynaptic sparse state $x_i$ and postsynaptic winning slot $y_j$ co-activate. Permanent weight change occurs strictly via the three-factor product gated by signed `DA` ($\delta_t$) and `AC5` anti-drift gating (zero update when $|\delta_t| < \epsilon$):
   $$\dot{e}_{ij} = -\frac{e_{ij}}{\tau_e} + f(x_i, y_j), \qquad \Delta w_{ij} = \eta(\text{ACh}) \cdot \mathbb{I}(|\delta_t| > \epsilon) \cdot \delta_t \cdot e_{ij}$$
2. **In `B5` (long horizon, $\tau_{\text{tag}} \approx 10\text{ s–}10\text{ min}$):** `B4` streams compact state–skill tuples $(z_t, a_t)$ over `e22` into `B5`, which stamps them with a cheap, non-destructive **silent tag** $\tau_k(t)$ inside a bounded Modern-Hopfield episodic index. These tags **do not alter `B4`'s motor habits**. Only when `B2/B3` emits a major verified breakthrough ($\delta_t > \theta_{\text{SWR}}$, backed by `B0A` Neuropod ground truth via `e25`)—or when `B0B_SLEEP` enters NREM (`e35`)—does `B5` fire a compressed 50 ms **reverse-order burst replay** (`e23`) that walks backward from the breakthrough state $(z_T, a_T) \to (z_{T-1}, a_{T-1}) \to \dots \to (z_0, a_0)$, discounting credit backward across the exact sequence that actually succeeded.

### 1.2 Does the Agent *Predict* What Actions and Events Should Be Remembered?

This is one of the sharpest conceptual questions one can ask about any continual learner. The answer in `MVP-Full` is **no prophetic oracle is required—instead, the architecture pairs *retrospective capture* with *prospective salience gating***:

- **Retrospective Capture (Primary Mechanism — Frey & Morris, 1997; Bittner et al., 2017):** An agent operating in an unmodeled world *cannot* reliably predict at $t = 0$ that turning away from a wall at a random corner will lead to food 25 seconds later. Therefore, `B5` does **not** try to predict future importance before acting. Instead, it uses **Synaptic Tagging and Capture (STC)** and **Behavioral Timescale Synaptic Plasticity (BTSP)**: routine active state-skill transitions receive cheap, transient silent tags that expire harmlessly unless a *later* biologically meaningful event (`DA` breakthrough, acute pain, or `LC` novelty burst) arrives within the tag decay window to "capture" and consolidate them.
- **Prospective Salience & Novelty Biasing (`NE` + `ACh` — Takeuchi et al., 2016; Hasselmo, 2006):** While it does not predict future reward directly, the agent *does* modulate **encoding strength in real time** based on present surprise and novelty:
  - High **cholinergic tone (`ACh` via `e17`)** biases `B5` toward **encoding mode** (suppressing internal recurrent retrieval interference so novel external transitions write cleanly; Hasselmo, 2006).
  - High **noradrenergic / Locus Coeruleus bursts (`NE`, driven by `e_m`/`e_s` prediction errors via `e12–e13` → `B2` → `B3`)** act as an environmental novelty detector. As Takeuchi et al. (2016, *Nature*) demonstrated, `LC` neurons projecting to hippocampal `CA1` co-release dopamine/norepinephrine during unexpected novelty, creating a **"penumbra" of enhanced consolidation** around surprising events—even when no immediate food reward is present.
- **Anti-Reward-Hack Filter (`B0A` Neuropods, `INV-05`):** Even if an external cue strongly triggers anticipatory excitement, `B0A` (`e24 → e25`) gates permanent positive viability capture on true physical absorption rather than deceptive proxy signals.

### 1.3 What Is the Recording Window—and How Does It Choose to Start and End Recording?

A common engineering mistake is to implement episodic memory as a fixed-length batch buffer ("record 100 steps, stop, train"). Biological organisms—and `MVP-Full`—do **not** use a fixed clock. Recording operates via **continuous overlapping decay windows segmented by emergent event boundaries**:

1. **Continuous Rolling Windows (No Fixed Batch Clock):**
   - `B1` integrates over ~10–100 ms (exponential RLS forgetting factor).
   - `B4` holds fast eligibility traces over ~0.5–3 s.
   - `B5` maintains decaying silent tags over seconds to ~10 minutes (bounded capacity via Modern-Hopfield slot competition and decay).
   - `B0A` integrates over hours (glycogen/insulin), days–weeks (gland mass), and lifetime (rheostatic setpoints $h^*$).
2. **How the Architecture Starts and Ends an "Episode" (Event Segmentation):**
   In cognitive neuroscience, **Event Segmentation Theory** (Zacks et al., 2007, *Psychological Bulletin*) established that brains carve continuous experience into discrete memories whenever **ongoing perceptual/action predictions fail**. Direct human single-neuron recordings in the medial temporal lobe (Zheng et al., 2022, *Nature Neuroscience*) confirmed two specialized populations: **boundary cells** (firing at both soft within-context shifts and hard context shifts) and **event cells** (firing exclusively at hard context shifts, phase-locked to theta oscillations to stitch temporal order across episodes).

   In `MVP-Full`, **three signals already present on our graph act as natural start/stop recording triggers**:
   - **Soft Boundary — Action/Skill Switch (`B4 → B5`, `e22`):** Whenever winner-take-most competition in `B4` switches from winning skill slot `#i` to `#j`, the transition cleanly writes a compressed tuple $(z_{\text{start}}, \text{skill}_i, \Delta t, z_{\text{end}})$ rather than logging redundant millisecond frames while a single steady skill runs.
   - **Hard Boundary — Surprise / Prediction-Error Spike (`e11–e13 → B2 → B3 NE → B4/B5`):** When `||e_m||` or `||e_s||` spikes abruptly (collision, terrain transition, unexpected failure), `B3` emits a phasic `NE` burst (`STN` interrupt + context reset). This closes the previous segment and opens a new high-precision encoding segment—directly matching Zacks et al. (2007).
   - **Consummatory Closure — Breakthrough + `ACh` Drop (`B0A → B2 → B3 → B5`, `e17`):** When a viability breakthrough occurs (e.g., absorbed fuel reduces drive $D(h)$), `DA` spikes and `ACh` drops momentarily, flipping `B5` from *encode* mode into *reverse-SWR replay* mode (`e23`). This naturally terminates the open trajectory, consolidates credit backward to the prior boundary, and resets the active tag trace.

> **Honest Architectural Gap to Note for Implementation:** While `NE` spikes, `B4` skill transitions, and `ACh` dips *implicitly* generate event boundaries in `full_organism_architecture.xml`, `B5` does **not** currently specify an explicit discrete **hard-boundary marker bit** (analogous to Zheng et al.'s *event cells*) that prevents reverse-SWR replay (`e23`) from leaking credit *across* unrelated hard boundaries (e.g., crediting an action taken before a sudden teleport/context reset). Downstream implementations should add a simple boundary-attenuation rule in `B5` (attenuating tag back-propagation across hard `NE` surprise resets).

---

## Part 2 — Behavioral Accumulation, Forgetting Horizons, Vigor, and Compositionality

### 2.1 How New Behaviors Accumulate—and Whether They Grow in Complexity Over Time

Behaviors in `MVP-Full` are **not** hand-coded scripts; they accumulate organically from unlabeled motor-sensory chords and increase in temporal complexity through three stacked mechanisms:

1. **Bottom-Up Discovery (`B1` CPG + `B3` `NE` → `B4` Free Slots):**
   Initially, `B1_ACT` generates autonomous rhythmic exploration (endogenous CPGs) modulated by `B3` `NE` noise (`e18–e19`). Because all `1..M` effectors and `1..K` sensors are physically co-attached on `WORLD` (`e01–e03`), exploratory motor patterns produce structured proprioceptive and exteroceptive deltas. Whenever a particular co-activated motor-chord setpoint pattern $g_i$ coincides with reduced homeostatic drive ($\delta_t > 0$), `B4` captures that unlabeled chord into an available skill slot (`#01..#N`).
2. **Temporal Concatenation & "Task Bracketing" (`B5` Replay → `B4` — Graybiel, 1998; Jin & Costa, 2010):**
   Single chords last only 0.1–2 s. How do multi-step behaviors emerge? First, `B5` reverse-SWR replay (`e23`) links consecutive state-skill transitions $(z_0 \to \#A \to z_1 \to \#B \to z_2 \to \#C)$ so that achieving $z_1$ acquires bootstrapped value $V(z_1)$ (`e10`). Second, as Jin & Costa (2010, *Nature*) showed in nigrostriatal circuits, repeated execution of a rewarded sequence causes striatal neurons to develop **start/stop bracketing signals**—compressing the sequence `#A → #B → #C` into a unified **macro-action / Option** (Sutton, Precup & Singh, 1999) initiated as a single unit in `B4`.
3. **Hierarchical Abstraction (`B6 ↔ THAL ↔ B4`, Optional):**
   When `B6` is attached, slow semantic goals (`e37`, 0.2–2 Hz) can bias entire chains of `B4` macros without micromanaging transitions—allowing behavioral hierarchies spanning minutes or hours. Even *without* `B6`, `B4 + B5` builds multi-stage behavioral chains (analogous to rodent grooming sequences, birdsong phrases, or detour navigation).

**Does complexity grow unboundedly?** In our architecture, **structural capacity is intentionally bounded**, not infinite. Rather than endlessly appending new neural layers or unbounded replay buffers, `B4` holds a fixed-budget sparse slot pool replenished continuously by `B0B_SLEEP` microglial utility recycling (`e34`, analogous to Continual Backpropagation; Dohare et al., 2024). Behavioral complexity therefore increases through **combinatorial reuse, chunking, and hierarchical chaining** inside bounded capacity—mirroring biological brains whose cranial volume is fixed while behavioral repertoire expands across a lifetime.

### 2.2 Deletion, Modification, and Multi-Tier Forgetting Horizons

`MVP-Full` deliberately avoids a single uniform forgetting rate (which causes either catastrophic forgetting of vital skills or permanent rigidity). Instead, behaviors undergo **five distinct modification and deletion dynamics** across timescales:

| Horizon / Tier | Mechanism & Blocks | Timescale | Reversible? | Functional Role |
| :--- | :--- | :--- | :--- | :--- |
| **1. Fast Active Suppression** | `B2` (`LHb → RMTg`) $\delta_t < 0$ strengthens `B4` **D2 No-Go** weights (`e15 → e16`) | Seconds–Minutes | **Yes (fast)** | Immediately inhibits a failing habit *without* erasing its underlying D1 trace—explaining biological extinction & rapid re-acquisition if the environment reverts |
| **2. Waking Anti-Drift Shield** | `B4` dual-channel `AC5` gate (`INV-04`) | Continuous while awake | N/A (protective) | Prevents neutral/unrewarded noise ($\delta_t \approx 0$) from eroding consolidated habits during routine exploration |
| **3. Offline Multiplicative Downscaling** | `B0B_SLEEP` NREM **SHY** (`e34`: $w \leftarrow \alpha w,\; \alpha < 1$) | Hours–Days (per sleep cycle) | Gradual | Renormalizes total synaptic energy, boosts signal-to-noise ratio, and lets un-replayed low-value skills drift slowly toward zero |
| **4. Permanent Deletion & Slot Recycling** | `B0B_SLEEP` Microglial `C1q/C3` pruning (`e34`) | Days–Weeks (multi-sleep) | **No (deleted)** | Hard-prunes slots whose long-term utility/activity remains below threshold and re-initializes them as fresh plastic slots to defeat Loss of Plasticity |
| **5. Non-Synaptic Lifetime Floor** | `B0A` Gland Mass ($M_{\text{stress}}, M_{\text{scarcity}}$) & Rheostatic Setpoints $h^*$ (`e26–e27`) | Weeks–Lifetime | Very slow | Persists even when `B4` synaptic habits are completely overwritten—storing long-term niche scarcity, stress sensitivity, and metabolic temperament |

**Key takeaway:** There is **no fixed chronological forgetting horizon** ("forget after $N$ hours"). A vital skill practiced or replayed during NREM (`e35 → e23`) survives **indefinitely** because SWR consolidation offsets SHY downscaling; an obsolete skill is suppressed within seconds via `D2 No-Go`, gradually shrunk across NREM cycles via `SHY`, and permanently reclaimed into the plastic pool via `C1q/C3` pruning only after sustained disuse.

### 2.3 Do Behavioral Effects (Action Strength / Vigor) Change Over Time?

**Yes—along two independent axes.** Modern basal ganglia neuroscience (Niv et al., 2007; Dudman & Krakauer, 2016, *Current Opinion in Neurobiology*) established that the basal ganglia do not merely select *which* action to perform; they continuously control **movement vigor** (the speed, amplitude, force, and persistence with which that action is executed). Both axes are explicitly represented in `MVP-Full`:

1. **Structural Consolidation Gain (Slow, Skill-Specific):**
   - In `B4`, as repeated positive `DA` deepens the net selection margin $(w_{\text{D1}} - w_{\text{D2}})$, disinhibition of the winning skill slot becomes sharper and faster (lower latency, lower hesitation).
   - Simultaneously in `B1_ACT`, as local RLS forward models converge (driving $e_m \to 0$), the effector reaches target setpoints $g_i$ with tighter closed-loop stiffness/precision and less exploratory jitter.
2. **Real-Time Dynamic Vigor Modulation (Fast, Whole-Body):**
   - The **exact same** skill slot `#07` changes execution strength on the fly according to bodily state:
     - **Amplified** when `B3` urgency (`S-curve`) and tonic `DA` rise (e.g., acute hunger or high expected opportunity rate),
     - **Throttled** when `B0A` `Energy Budget` (`e28`) drops toward depletion,
     - **Damped / Cautious** when `B0B_IMM` triggers **Sickness Safe-Mode** or elevated **Cardiac/Effort Risk** (`e31 → B2 → B3`),
     - **Broadened / Noisy** when `B3` `NE` rises (`e18–e19`) to break out of a stuck local minimum.

### 2.4 Mixing Sensorimotor Memories: Resequencing vs. Overlaying

Can an agent built on `MVP-Full` mix previously learned sensorimotor memories either **serially (resequencing)** or **in parallel (overlaying)**?

```mermaid
flowchart TB
  subgraph SEQ["A. Resequencing (Temporal Composition)"]
    S1["Skill #A — g^(A)"] -->|"B1 smooth equilibrium transition"| S2["Skill #C — g^(C)"] -->|"B5 / REM / B6 recombined order"| S3["Skill #B — g^(B)"]
  end

  subgraph OVL["B. Overlaying (Parallel Superposition)"]
    P1["Skill #A (weight w_1) — Setpoints g^(A)"] --> SUM["Weighted Equilibrium Blend — g_total = w_1·g^(A) + w_2·g^(B) — or Orthogonal Effector Subsets"]
    P2["Skill #B (weight w_2) — Setpoints g^(B)"] --> SUM
    SUM --> B1M["B1_ACT (1..M Effectors) — Bizzi Force-Field Superposition"]
  end
```

1. **Resequencing (Temporal Recombination) — Natively Supported:**
   Because `B4` outputs **latent sensory setpoints $g_i$** (`e08–e09`, `INV-03`) rather than brittle open-loop torque tapes, skills are naturally **composable across arbitrary starting postures**. If `B4` has learned `#A` (orient), `#B` (approach), and `#C` (retreat/reposition), invoking them in a novel order (`#C → #A → #B`) works cleanly because `B1_ACT`'s equilibrium-point controllers smoothly drive the morphology from the terminal state of one skill into the basin of the next. Both **zero-NE REM dream recombination (`B0B_SLEEP → B5`, `e35`)** and **optional `B6` covert rollouts (`e37`)** explicitly exploit this property to test resequenced combinations without risking the physical body.
2. **Overlaying / Superposition (Parallel Blending) — Supported with an Important Structural Condition:**
   In spinal motor neuroscience, Bizzi, Mussa-Ivaldi & Giszter (1991, *Science*; Mussa-Ivaldi, Giszter & Bizzi, 1994) proved that co-activating two spinal motor primitives produces the **linear vector superposition** of their equilibrium force fields—meaning an organism that learns $N$ equilibrium primitives automatically gains access to their entire convex/linear span without re-learning low-level mechanics! Because `B1_ACT` uses **Feldman $\lambda$-equilibrium setpoint tracking** (`INV-03`), superimposing two compatible setpoint commands:
   $$g_{\text{total}} = \sum_{k} \alpha_k \, g^{(k)}$$
   automatically produces smooth, stable blended behaviors (e.g., locomotion + head/sensor stabilization, or simultaneous reaching + posture compensation).

> **Honest Architectural Nuance on Overlaying:** Strict single-winner competition (Winner-Take-All) in `B4` would allow *resequencing* but block *simultaneous overlaying*. Our architecture specifies **"winner-take-most" disinhibition** in `B4` (`full_organism_architecture.xml`), which allows soft graded blending of nearby/compatible chords. However, for truly independent **orthogonal simultaneous overlaying** across multi-limb bodies (e.g., walking with legs `1..4` while manipulating an object with arms `5..6` while scanning with sensors `1..K`), downstream implementations should instantiate `B4` as **factored parallel striatal channels** (mirroring Alexander, DeLong & Strick's 1986 parallel basal-ganglia-thalamocortical loops): strict mutual inhibition *within* a single effector-conflict group, and free parallel co-activation *across* orthogonal effector/sensor groups!

---

## Part 3 — Could a Workspace Appear? Self-Monitoring and Mid-Sequence Cancellation

### 3.1 Separating Global Availability (`C1`) and Self-Monitoring (`C2`) from Subjective Qualia

To answer Question 3 with scientific rigor, we adopt the clean computational taxonomy of Dehaene, Lau & Kouider (2017, *Science* 358:486–492), which separates three functional regimes without making untestable philosophical claims about phenomenal consciousness (*qualia*):

- **`C0` (Unconscious Specialized Processing):** Fast, local, parallel sensorimotor loops (`B1_ACT`, `B1_SENS`, `B0A` metabolic ODEs, `B0B_IMM` local fault filters) running autonomously without global broadcast.
- **`C1` (Global Information Availability / Global Workspace):** A capacity-limited central bottleneck that selects a subset of active representations, sustains them through recurrent amplification ("ignition"), and broadcasts them globally to all specialized modules (Baars, 1988; Dehaene & Changeux, 2011).
- **`C2` (Self-Monitoring / Metacognition):** The system's ability to model, predict, evaluate, and veto **its own internal states and ongoing actions** before or during execution.

### 3.2 Two Workspace Regimes Directly Supported by `MVP-Full`

Inspecting `full_organism_architecture.xml` reveals that **two distinct levels of Global Workspace (`C1`)** emerge naturally depending on whether optional `B6` is attached:

```mermaid
flowchart TB
  subgraph W1["Regime A: Core Organism (Blocks 0–5 + THAL, No B6) — Subcortical Proto-Workspace (Merker, 2007)"]
    TH1["THAL + TRN/ZI — Sensory Impedance Gate"]
    B41["B4 Disinhibitory Bottleneck — Single Dominant Behavior"]
    B31["B3 4-Rail Global Bus — DA / NE / ACh / 5-HT"]
    B51["B5 Episodic Context"]
    TH1 <-->|"e07"| B41
    B31 -->|"e16, e17, e20"| B41
    B31 --> TH1
    B41 <-->|"e22, e23"| B51
  end

  subgraph W2["Regime B: Full Organism (+ Optional B6) — Global Neuronal Workspace Ignition (Dehaene / Aru-Larkum)"]
    B62["B6 Async Cortex — Recurrent Semantic Workspace"]
    TH2["Higher-Order THAL — Transthalamic L5/L6 Hub"]
    B32["B3 NE Wake-on-Surprise"]
    B52["B5 Episodic Memory"]
    B42["B4 Action Selection"]
    B32 -.->|"e21: Ignition Trigger"| B62
    B62 <-->|"e36: Sustained Resonance"| TH2
    B62 <-->|"e38: Episodic Retrieval"| B52
    B62 -.->|"e37: Top-Down Goal Broadcast"| B42
    TH2 <-->|"e07"| B42
  end
```

1. **Regime A — Core Organism Without `B6` (Subcortical "Proto-Workspace"):**
   Even with `B6` completely unplugged (`INV-06`), the triad of **`THAL/TRN` (impedance routing gate) + `B4` (disinhibitory selection bottleneck) + `B3` (4-rail global broadcast)** satisfies a minimal subcortical workspace! It maps closely onto **Björn Merker's (2007, *Behavioral and Brain Sciences*) Midbrain/Subcortical Reality Space**—explaining how animals with little or no neocortex (lampreys, fish, amphibians, decorticate mammals) maintain unified, coherent situational awareness, arbitrate competing needs into one whole-body action, and broadcast affective salience globally. Its limitation is **low representational bandwidth**: it operates on immediate sensorimotor state $z_t$ and short episodic trajectories in `B5`, not abstract symbolic counterfactuals.
2. **Regime B — Full Organism With `B6` (True Global Neuronal Workspace Ignition):**
   When optional `B6` is connected, our graph already contains the exact anatomical signature of **Global Neuronal Workspace Theory** (Dehaene & Changeux, 2011) and **Dendritic Integration Theory** (Aru, Suzuki & Larkum, 2020, *Trends in Cognitive Sciences*):
   - Routine habits execute silently in `C0`/`B4` while `B6` stays dormant.
   - When `B1/B2` surprise drives sustained `NE` in `B3`, edge `e21` (**`Wake-on-Surprise (NE)`**) ignites `B6`.
   - `B6` enters sustained recurrent resonance with Higher-Order `THAL` (`e36: Transthalamic L5/L6`, matching Sherman & Guillery's higher-order relay and Aru et al.'s thalamocortical cellular gate!), pulls episodic context from `B5` (`e38`), and broadcasts coherent top-down goal bias across `B4` (`e37`) and `THAL`.

### 3.3 Can the Agent "View Its Own Actions"? Three Nested Mechanisms of Self-Monitoring & Mid-Sequence Cancellation

The user asks a beautifully concrete behavioral test: *"is it possible for the agent to begin to view its own actions, evidenced either by predictions or cancellation of actions mid-sequence?"*

In `MVP-Full`, **both self-prediction and mid-sequence action cancellation are already wired into the architecture at three progressively deeper levels**:

| Level | Active Circuit & Edges | What the Agent "Views" About Its Own Actions | Observable Evidence | Neuroscience Grounding |
| :--- | :--- | :--- | :--- | :--- |
| **Level 1: Sensorimotor Self-Prediction** | `B1_ACT ↔ B1_SENS` (`e03`, 100–500 Hz) | Predicts the exact proprioceptive & exteroceptive delta caused by its *own* motor commands before physical feedback returns | Cancels self-generated sensory motion; spikes $e_m, e_s$ **only** when the world resists or contradicts its own command (distinguishing self-caused vs. externally caused events!) | Efference copy / corollary discharge (von Holst & Mittelstaedt, 1950; Wolpert & Miall, 1996) |
| **Level 2: Mid-Sequence Action Cancellation** | `B2 → B1_ACT` (`e14: CBF Recoil`) & `B3 NE → B4 STN` (`e16`) | Detects mid-flight that an already-launched skill sequence is violating safety or dropping predicted value $V(z_t)$—and **aborts it mid-execution** | Two-stage **Pause-then-Cancel** stop-signal curve: fast `STN` hyperdirect pause via `NE` (`e16`) racing against `D1 Go` disinhibition, followed by `D2 No-Go` cancellation or `CBF Recoil` (`e14`) | Basal ganglia Go/Stop race & Pause-then-Cancel model (Schmidt et al., 2013, *Nat. Neurosci.*; Schmidt & Berke, 2017) |
| **Level 3: Pre-Execution Covert Veto** | `B5` VTE sweeps + `B6 ↔ THAL ↔ B4` (`e36–e38`) | Simulates a candidate action sequence **internally while holding effectors inhibited**, predicts an adverse outcome in `B2`, and **cancels the action before effectors ever move** | Hesitation / orientation vacillation at novel choice points (**Vicarious Trial and Error, VTE**), covert rollout rejection, and post-error regret shifting without physical collision | Hippocampal VTE forward sweeps (Redish, 2016, *Nat. Rev. Neurosci.*) & Buzsáki (2019) inside-out covert action |

Notice how cleanly **Schmidt et al.'s (2013, *Nature Neuroscience*) basal ganglia race mechanism** operates inside `B4`: when `B4` has already disinhibited skill `#A` (`D1 Go` suppressing `GPi/SNr`), an unexpected sensory prediction error (`e12–e13` → `B2` → `B3` phasic `NE`) fires the **STN Hyperdirect Stop** (`e16`), rapidly re-exciting `GPi/SNr` to slam the inhibitory gate shut mid-sequence—creating a genuine **point-of-no-return stop-signal reaction time (SSRT)**!

### 3.4 Honest Boundary: Where True Self-Observation Ends in the Current Graph

To stay strictly honest about what `full_organism_architecture.xml` does *not* yet include explicitly:
- **Level 1 (efference copy)** and **Level 2 (mid-sequence STN/CBF cancellation)** work out-of-the-box in Blocks `0–5`.
- **Level 3 (pre-execution covert cancellation of multi-step plans)** requires either:
  1. **Hippocampal VTE forward sweeps** in `B5` querying `B2`'s value estimator *before* `B4` releases `GPi/SNr` (our current `B5` XML emphasizes *retrospective* reverse replay `e23`; forward VTE sweeps at decision points are a natural extension of the same `B4 ↔ B5` Hopfield graph!), and/or
  2. **Optional `B6` covert motor-gated rollouts** (`e36–e37`) evaluating imagined sensory trajectories before committing physical setpoints.
- **Explicit Metacognitive Confidence (`C2`):** While `B2` computes prediction error magnitude (`||e_m||`, `||e_s||`) and `B3` turns uncertainty into `NE`/`ACh`, a dedicated **second-order metacognitive monitor** (modeling *the reliability of the agent's own internal models* over time, e.g., anterior prefrontal/ACC metacognition) only fully materializes when `B6` receives `B3`'s precision state alongside `B5`'s error history.

---

## Part 4 — Has Anyone Produced a System Map Like This Before?

**Yes—several landmark researchers across cybernetics, neuroanatomy, cognitive science, and AI have tried to map the entire behaving organism or brain.** Understanding what their maps look like—and where they succeeded or stopped short—clarifies exactly where `MVP-Full` stands on the shoulders of giants and where its synthesis is genuinely distinct.

### 4.1 Ten Landmark Whole-System Maps Compared Against `MVP-Full`

| Precedent & Authors | What Their Map Looks Like | Closest Overlap with `MVP-Full` | What Their Map Leaves Out (Relative to `MVP-Full`) | Where Their Work Goes Deeper Than Ours |
| :--- | :--- | :--- | :--- | :--- |
| **1. Design for a Brain / Homeostat** (Ashby, 1952) | Clean cybernetic **double-feedback loop**: fast sensorimotor loop coupled to a slow "essential-variable" step-function loop that rewires parameters when viability leaves bounds (*Ultrastability*) | Direct ancestor of `WORLD ↔ B1 ↔ B2 ↔ B3` | No sparse procedural skill selection (`B4`), no hippocampal episodic replay (`B5`), no gland-mass/hormonal memory (`B0A`), no sleep/pruning (`B0B`) | Foundational formal mathematics of ultrastability & Law of Requisite Variety |
| **2. Subsumption Architecture** (Brooks, 1986, 1991) | Vertical stack of parallel, embodied finite-state sensorimotor layers interacting directly through the physical world, where higher layers suppress/subsume lower reflexes | `WORLD ↔ B1_ACT/B1_SENS` + `B2` hardwired `CBF Recoil` (`e14`) + removable `B6` (`INV-06`) | Layers were mostly hand-wired; no continual online body calibration, no 3-factor habit learning, no neuromodulatory emotion bus, no endocrine/sleep renewal | Pioneered physical-world-as-its-own-model robotics engineering |
| **3. Four-System Network Model of Brain Architecture** (Swanson, 2000, 2012; Swanson et al., 2024, *PNAS*) | Rigorous anatomical macro-connectome flatmap dividing the entire mammalian CNS into **4 interconnected megamodules**: Sensory, Motor (Skeletomotor + Autonomic + Neuroendocrine), Cognitive, and Behavioral State | Directly mirrors our 4-pillar macro division (`B1`, `B2/B0A`, `B3`, `B4/B5/B6`) and explicitly includes hypothalamus & neuroendocrine outflows! | Primarily a **structural/anatomical wiring atlas**—does not specify online learning equations, credit assignment rules, RLS kinematics, or continual-plasticity algorithms | Exhaustive empirical rat/mammalian macro-connectome spanning **242 nested anatomical subnetworks** & rich-club graph theory |
| **4. Psi Theory & MicroPsi** (Dörner, 1999; Bach, 2009) | Executable cognitive architecture uniting **homeostatic urges** (energy, water, pain avoidance, affiliation, certainty, competence), **4 global affective modulators** (arousal, resolution level, selection threshold, securing rate), episodic/protocol memory, and motivated action selection | **Remarkably close historical cousin** to our `B2 (homeostasis) + B3 (4-rail emergent emotion) + B4 (action selection) + B5 (protocol memory)`! | Operates mostly on discrete/symbolic node-nets rather than zero-oracle continuous physical motor calibration (`B1`), lacks Neuropod anti-reward-hack & gland-mass/rheostatic memory (`B0A`), lacks immune/cardiac/sleep-SHY plasticity renewal (`B0B`) | Richer modeling of **social/epistemic urges** (affiliation, competence, legitimacy) and symbolic scene schemas |
| **5. Spaun** (Eliasmith et al., 2012, *Science*) | **2.5-million spiking-neuron** functional brain model wired via the Neural Engineering Framework: Vision → Working Memory (PFC) → Basal Ganglia Action Selection → Thalamus → Physically Modeled Arm | Matches `B1 + THAL + B4 + B6` in spiking neurons with a real Basal Ganglia disinhibitory selection switch | Mostly frozen/pre-compiled weights (limited continual online RL), no endogenous homeostatic survival stakes (`B2`), no 4-rail emotion curves (`B3`), no endocrine body (`B0A`), no sleep/pruning (`B0B`) | Full biophysical spiking-neuron implementation executing 8 distinct cognitive/motor benchmarks |
| **6. LIDA** (Franklin et al., 2014, *IEEE TAMD*) | Detailed cognitive-cycle flowchart implementing **Global Workspace Theory**: Sensory Memory → Perceptual Associative Memory → Workspace → Attention Codelets → Global Broadcast → Procedural/Action Selection | Mirrors our `B6 ↔ THAL ↔ B5 ↔ B4` workspace broadcast & attention gating | Software-agent cognitive cycle lacking low-level physical co-attached kinematics (`B1`), continuous viability ODEs (`B0A`/`B2`), and biological synaptic renormalization/pruning (`B0B`) | Deep operationalization of Global Workspace cognitive cycles & attentional codelets |
| **7. Common Model of Cognition** (Laird, Lebiere & Rosenbloom, 2017, *AI Magazine*) | Community consensus diagram across **ACT-R, SOAR, Sigma, and LIDA**: Perception → Working Memory ↔ Declarative LTM / Procedural LTM → Motor | Roughly maps onto `B1 → THAL/B6 ↔ B5 / B4 → B1` | Explicitly notes that **emotion, motivation, metacognition, and physiological body/sleep** were omitted from the v1 consensus diagram! | Decades of validated human reaction-time, symbolic reasoning, and cognitive psychology benchmarks |
| **8. Phylogenetic Refinement** (Cisek, 2019, *Atten. Percept. Psychophys.*; 2022) | Evolutionary circuit diagram reconstructing vertebrate brain architecture step-by-step from unicellular taxis → early Bilateria → Lamprey → Mammal around **Affordance Competition** and nested feedback loops | Closest **neuro-evolutionary blueprint** to our Papers 02–03 (`B1 + B2 + B4 + THAL + B6` layered evolutionarily so subcortical survival works without cortex!) | Focuses primarily on neural/behavioral control loops; does not integrate slow endocrine gland-mass memory (`B0A`), immune fault safe-mode, or `SHY`/microglial sleep plasticity maintenance (`B0B`) | Deepest cladistic/paleoneurological derivation of *why* specific vertebrate nuclei split from shared ancestral circuits |
| **9. Active Inference & Allostatic Interoception** (Friston, 2010; Pezzulo et al., 2015; Seth & Friston, 2016) | Hierarchical generative factor-graph minimizing Expected Free Energy across exteroception, proprioception, and **interoceptive homeostasis/allostasis** | Shares our core unification of perception, action, homeostasis/allostasis, and precision-weighting (`ACh`/`NE`) | Typically expressed as abstract variational message passing rather than concrete decoupled circuits (no explicit `AC5` anti-drift, `C1q` slot recycling, `SHY`, or gland-mass dynamical compensation) | Rigorous unified mathematical formalism (variational free energy, precision-weighted predictive coding, Markov blankets) |
| **10. Autonomous Machine Intelligence / JEPA Blueprint** (LeCun, 2022) | 6-module AI architecture diagram: **Perception → World Model (H-JEPA) + Short-Term Memory + Intrinsic/Trainable Cost Module + Actor + Configurator** | Striking structural correspondence: Intrinsic Cost ↔ `B2`, Configurator ↔ `B3`, Actor ↔ `B4`, Short-Term Memory ↔ `B5`, H-JEPA World Model ↔ `B6` | **Missing four biological pillars:** (1) zero-oracle co-attached fast sensorimotor calibration (`B1`), (2) nonlinear 4-rail neuromodulation (`B3`), (3) 9-order-of-magnitude metabolic/gland-mass body (`B0A`), and (4) immune/cardiac risk + offline sleep/pruning renewal (`B0B`) | Detailed self-supervised latent representation learning (JEPA / energy-based models) scaling to high-dimensional video/vision |

### 4.2 What Is Actually Distinctive About `MVP-Full`?

Comparing these 10 landmarks makes something immediately clear: **no single component of `MVP-Full` was invented in a vacuum—and that was our explicit premise from Day 1 ("the ingredients already exist; we need the recipe").** What makes this map genuinely rare in the literature is **where it draws the system boundary**:

- **Neuroscience atlases** (Swanson, Cisek, Eliasmith) map the brain rigorously but usually stop at the brainstem/hypothalamus boundary—leaving out endocrine gland-mass memory, gut Neuropod verification, immune sickness/pruning, and ML continual-plasticity algorithms.
- **Cognitive & AI architectures** (LIDA, ACT-R/SOAR, MicroPsi, LeCun's JEPA) map high-level decision, memory, or world-model loops cleanly—but typically treat the physical body as a pre-calibrated API, ignore energy/metabolic ground truth, and omit lifelong plasticity maintenance (`SHY` + slot recycling).
- **`MVP-Full` fuses all four biological timescales—physical co-attachment (`B1`), subcortical/hippocampal neural credit (`B2–B5`), slow chemical/gland-mass body (`B0A`), and immune/autonomic/sleep self-renewal (`B0B`)—into a single 12-block, 38-edge control graph where `B6` (frozen foundation models / cortex) sits cleanly as an optional plug-in rather than a single point of failure.**

---

## Part 5 — Deep Homologies in Systems Biology and Other Disciplines

Even beyond explicit brain diagrams, `MVP-Full` converges onto deep, mathematically proven invariants discovered independently across **systems biology**, **control theory**, **cybernetics**, and **computer systems engineering**.

### 5.1 Major Systems Biology Concepts Mirrored by `MVP-Full`

| Systems Biology Concept | Key Researchers | Core Biological Principle | Exact Structural Manifestation in `MVP-Full` |
| :--- | :--- | :--- | :--- |
| **Network Motifs & Dynamical Compensation** | Uri Alon (2007, 2019); Karin et al. (2016, *Mol. Syst. Biol.*) | Biology reuses a tiny set of dynamical circuit motifs: **Integral Feedback** (exact adaptation), **Incoherent Feed-Forward Loops (I1-FFL)** (fold-change/pulse detection), **Hysteretic Toggle Switches** (noise-proof state latching), and **Multiplicative Integral Feedback** (organ-mass dynamical compensation) | `B1_SENS` = Integral feedback (`CheR/CheB` baseline subtraction); `B4 → B0A` cephalic wave & `B1` surprise = I1-FFL; `B0B_SLEEP` & `B4` D1/D2 = Hysteretic toggle switches; `B0A` gland masses ($M_{\text{stress}}, M_{\text{scarcity}}$) = Alon dynamical compensation |
| **Autopoiesis & Adaptivity** | Maturana & Varela (1972); Di Paolo (2005) | Living systems are not merely input-output functions; they exhibit **operational closure**—continuously regenerating and defending the physical and informational boundary that constitutes their own viability | Closed viability loop `WORLD ↔ B1 ↔ B0A/B2/B0B`: the system actively defends its own hardware (`B2` CBF, `B0B_IMM` safe-mode), fuels its own compute (`B0A`), and repairs its own synaptic plasticity (`B0B_SLEEP`) |
| **Allostasis & Predictive Regulation** | Peter Sterling & Joseph Eyer (1988); Sterling (2012, *Physiol. Behav.*) | Efficiency requires anticipating physiological needs *before* deficits become fatal—adjusting setpoints dynamically rather than waiting for error like a static thermostat | `B4 → B0A` cephalic anticipation (`e29`), `B0A` slowly shifting rheostatic setpoints $h^*$ (`e27`), and `B5/B6` predictive detours away from local traps |
| **Epigenetic Landscape & Canalization** | Conrad Waddington (1957) | Slow developmental/epigenetic parameters warp the underlying attractor terrain ("valleys and ridges"), biasing how fast phenotypes react without micromanaging every moment | `B0A` gland masses + rheostatic setpoints $h^*$ slowly deform `B3`'s `S / Inv-U / U / W` response curves (`e27`), creating durable ecological temperaments across weeks/lifetimes |
| **Multiscale Competency Architecture (`TAME`)** | Michael Levin (2022, *Front. Syst. Neurosci.*) | Biological intelligence is a **nested stack of autonomous homeostatic agents** (cells → tissues → organs → organism), where higher scales steer lower scales by **modifying target setpoints / morphogenetic goals** rather than issuing micromanaged commands | Exact match to `INV-02` & `INV-03`: `B4` never writes raw actuator commands—it sends **latent sensory setpoints $g_i$** (`e08–e09`) to competent, self-calibrating `B1` effector modules! |
| **Clonal Selection, Danger Theory & Neural Darwinism** | Burnet (1959); Matzinger (1994); Edelman (1987) | Adaptive repertoires grow via **variation + selective amplification + pruning**, and defense triggers on *tissue danger/damage* rather than merely static foreign templates | `B4` exploratory chords + `DA` selective capture + `B0B_SLEEP` `C1q/C3` pruning = Darwinian repertoire selection; `B0B_IMM` residual/strain detection (`e30`) = Matzinger Danger Theory |

### 5.2 Striking Homologies Outside Biology

Remarkably, the exact same 12-block topology reappears in three completely non-biological engineering disciplines—confirming that these couplings reflect **fundamental constraints of any bounded, continually adapting physical system**, not biological accidents:

```mermaid
flowchart LR
  subgraph BIO["MVP-Full Organism Blocks"]
    direction TB
    M1["B1_ACT / B1_SENS (100–500 Hz)"]
    M2["THAL / TRN Impedance Gate"]
    M3["B4 Skill Slots + B2 Viability"]
    M4["B3 4-Rail Broadcast Bus"]
    M5["B5 Silent-Tag Buffer + SWR"]
    M6["B0A Energy Vault + Gland Mass"]
    M7["B0B_IMM Fault + B0B_SLEEP Renewal"]
    M8["B6 Optional Async Cortex"]
  end

  subgraph VSM["Stafford Beer's Viable System Model (1972)"]
    direction TB
    V1["System 1: Autonomous Operations"]
    V2["System 2: Anti-Oscillation Coordination"]
    V3["System 3 / 3*: Resource Control & Audit"]
    V4["System 4: Future/Outside Intelligence"]
    V5["System 5: Identity & Policy Setpoints"]
  end

  subgraph OS["Fault-Tolerant Operating System / Database"]
    direction TB
    O1["Self-Calibrating Device Drivers / ISRs"]
    O2["Bus Arbiter / Memory Protection Unit"]
    O3["L1 Procedural Cache + Kernel Scheduler"]
    O4["4-Scalar QoS / Congestion Control Plane"]
    O5["Write-Ahead Log (WAL) + Commit Replay"]
    O6["PMU / Battery Capacitance + NVRAM Priors"]
    O7["Watchdog Safe-Mode + Offline GC / Compaction"]
    O8["Async Cloud / Heavy Planner Co-Processor"]
  end

  M1 --- V1 & O1
  M2 --- V2 & O2
  M3 --- V3 & O3
  M4 --- O4
  M5 --- V4 & O5
  M6 --- V5 & O6
  M7 --- V3 & O7
  M8 --- V4 & O8
```

1. **Stafford Beer's Viable System Model (`VSM`, *Brain of the Firm*, 1972):**
   Cybernetician Stafford Beer derived the minimal 5-system structure required for *any* autonomous organization or organism to remain viable in a turbulent environment. Without aiming for VSM, `MVP-Full` converged almost 1-to-1 onto all five VSM systems:
   - **System 1 (Autonomous Operational Units):** `B1_ACT` / `B1_SENS` — semi-autonomous physical effectors/sensors handling local disturbances locally.
   - **System 2 (Anti-Oscillation Coordination):** Mechanical co-attachment (`e03`) + `THAL/TRN` impedance gating (`e05–e07`), preventing local units from tearing each other apart.
   - **System 3 & 3\* (Internal Homeostasis, Resource Bargaining & Sporadic Audit):** `B4` (allocation), `B2` (viability), `B3` (global control plane), and `B0B_IMM` (System 3\* independent integrity audit bypassing normal reporting channels!).
   - **System 4 (Outside-and-Future Intelligence):** `B5` (episodic replay/VTE) + optional `B6` (covert simulation & semantic modeling).
   - **System 5 (Identity & Ultimate Policy):** `B0A` rheostatic setpoints $h^*$ & gland-mass temperament anchoring long-horizon viability policy.
2. **Control Theory (Cascade Control, Dual Control & Safety Filters):**
   - **Cascade / Hierarchical Control:** High-bandwidth inner loop (`B1`, 100–500 Hz) linearizes and stabilizes unmodeled body dynamics so the slower outer loop (`B4`, 5–15 Hz) only commands clean equilibrium setpoints (`g_i`).
   - **Feldbaum's Dual Control (1960):** Every action simultaneously *controls* the plant and *probes* unknown dynamics—implemented via `B3` `NE` (`e18–e19`) dynamically trading exploitation against active exploration/probing.
   - **Control Barrier Functions (`CBF` — Ames et al., 2019):** `B2 → B1_ACT` (`e14`) acts as a provably fast safety filter overriding arbitrary learned actions whenever viability nears an irreversible boundary.
3. **Fault-Tolerant Operating Systems & Database Internals:**
   - Perhaps the sharpest engineering intuition for `B5` is a **Database Write-Ahead Log (`WAL`)**: silent tags (`e22`) are cheap, uncommitted WAL records appended sequentially during operation; a verified `DA` breakthrough (`e17`) executes a **`COMMIT`** (`e23` reverse replay) into durable LTM (`B4`), whereas unrewarded tags simply roll off the log with zero corruption!
   - Likewise, `B0B_SLEEP` (`e34–e35`) is literally **offline Garbage Collection (`C1q/C3` dead-slot reclamation) + Heap/Log Compaction (`SHY` downscaling + `SWR` distillation)**—explaining from pure computer science why a continually learning agent *cannot* run indefinitely without periodic maintenance windows!

---

## Part 6 — Architectural Audit Summary: What Works Natively vs. Open Design Choices

| Interrogation Question | Verdict on Current `MVP-Full` Graph | Key Blocks & Edges | Open Design Choice for Downstream Implementation |
| :--- | :--- | :--- | :--- |
| **1. Credit Assignment, Prediction & Recording Windows** | **Natively supported:** 4-tier decoupled credit (RLS → 3-factor `e-prop`/AC5 → BTSP/STC reverse-SWR → Gland-mass integration); retrospective capture + prospective `NE`/`ACh` salience gating; continuous decay windows segmented implicitly by `NE` spikes, `B4` switches, & `ACh` dips | `B1`, `B4`, `B5`, `B2`, `B3`, `B0A` (`e10`, `e15–e17`, `e22–e27`) | Add an explicit **hard-boundary attenuation flag** (Zheng et al. *event cell*) in `B5` so reverse-SWR replay never leaks credit across sudden context resets |
| **2. Accumulation, Complexity, Forgetting, Vigor & Mixing** | **Natively supported:** Organic slot capture + chunking into Options; 5-tier utility-gated forgetting (no naive FIFO horizon); dual-axis vigor control (`D1-D2`/RLS + `S-curve`/`Energy Budget`/Sickness); resequencing via latent setpoints $g_i$ & overlaying via equilibrium superposition | `B4`, `B1_ACT`, `B5`, `B3`, `B0A`, `B0B_SLEEP` (`e08–e09`, `e16`, `e23`, `e28`, `e34–e35`) | For multi-limb embodiments requiring simultaneous independent tasks, instantiate `B4` as **factored parallel striatal channels** (WTA within conflict groups, parallel overlay across orthogonal groups) |
| **3. Emergent Workspace, Self-Prediction & Mid-Sequence Cancellation** | **Supported in two tiers:** Subcortical proto-workspace without `B6` (Merker); full Global Neuronal Workspace ignition with `B6 ↔ THAL` (`e21`, `e36–e38`); Level 1 efference-copy self-prediction (`e03`) & Level 2 mid-sequence cancellation (`e14` CBF + `e16` `STN` race) native today | `B1_ACT ↔ B1_SENS`, `B2`, `B3`, `B4`, `THAL`, `B5`, `B6` (`e03`, `e14`, `e16`, `e21`, `e36–e38`) | Add **forward VTE sweeps** in `B5` (complementing reverse SWR replay) to enable pre-execution covert cancellation even when `B6` is unplugged |
| **4. Historical Whole-System Maps** | **Strong lineage, distinct scope:** Converges directly with Ashby, Brooks, Swanson, Dörner/Bach (`MicroPsi`), Eliasmith (`Spaun`), Franklin (`LIDA`), Cisek, Friston, and LeCun (`JEPA`), uniquely uniting all 4 neural + metabolic + immune/sleep + physical-body pillars | Full 12-block graph | Use benchmark protocols from cognitive architectures (`LIDA`/`Spaun`) + continual-RL plasticity benchmarks (Dohare et al., 2024) |
| **5. Systems Biology & Cross-Disciplinary Homologies** | **Deep structural isomorphism:** Directly realizes Alon's network motifs, autopoiesis, allostasis, Waddington landscapes, Levin's `TAME`, Beer's `VSM`, cascade/dual control, and OS `WAL`/GC architecture | All 8 circuits (`c1–c8`) | Treat the OS/VSM homologies as concrete **software engineering patterns** (e.g., `B5` as bounded WAL, `B0B_SLEEP` as scheduled GC/compaction) when writing code |

---

## Primary References *(Verifiable Sources)*

1. **Alexander, G. E., DeLong, M. R., & Strick, P. L. (1986).** Parallel organization of functionally segregated circuits linking basal ganglia and cortex. *Annual Review of Neuroscience*, 9, 357–381.
2. **Alon, U. (2007).** Network motifs: theory and experimental approaches. *Nature Reviews Genetics*, 8(6), 450–461. (And *An Introduction to Systems Biology*, 2nd ed., CRC Press, 2019.)
3. **Ames, A. D., Coogan, S., Egerstedt, M., Notomista, G., Sreenath, K., & Tabuada, P. (2019).** Control barrier functions: Theory and applications. *European Control Conference (ECC)*, 3420–3431.
4. **Aru, J., Suzuki, M., & Larkum, M. E. (2020).** Cellular mechanisms of conscious processing. *Trends in Cognitive Sciences*, 24(10), 814–825.
5. **Ashby, W. R. (1952).** *Design for a Brain*. Chapman & Hall.
6. **Baars, B. J. (1988).** *A Cognitive Theory of Consciousness*. Cambridge University Press.
7. **Bach, J. (2009).** *Principles of Synthetic Intelligence: Psi: An Architecture of Motivated Cognition*. Oxford University Press.
8. **Beer, S. (1972).** *Brain of the Firm*. Allen Lane / Penguin Press.
9. **Bittner, K. C., Milstein, A. D., Grienberger, C., Romani, S., & Magee, J. C. (2017).** Behavioral time scale synaptic plasticity underlies CA1 place fields. *Science*, 357(6355), 1033–1036.
10. **Bizzi, E., Mussa-Ivaldi, F. A., & Giszter, S. (1991).** Computations underlying the execution of movement: a biological perspective. *Science*, 253(5017), 287–291.
11. **Brooks, R. A. (1986).** A robust layered control system for a mobile robot. *IEEE Journal on Robotics and Automation*, 2(1), 14–23. (And *Intelligence without representation*, *Artificial Intelligence*, 47, 139–159, 1991.)
12. **Burnet, F. M. (1959).** *The Clonal Selection Theory of Acquired Immunity*. Vanderbilt University Press.
13. **Buzsáki, G. (2019).** *The Brain from Inside Out*. Oxford University Press.
14. **Cisek, P. (2019).** Resynthesizing behavior through phylogenetic refinement. *Attention, Perception, & Psychophysics*, 81(7), 2265–2287.
15. **Dehaene, S., & Changeux, J.-P. (2011).** Experimental and theoretical approaches to conscious processing. *Neuron*, 70(2), 200–227.
16. **Dehaene, S., Lau, H., & Kouider, S. (2017).** What is consciousness, and could machines have it? *Science*, 358(6362), 486–492.
17. **Di Paolo, E. A. (2005).** Autopoiesis, adaptivity, teleology, agency. *Phenomenology and the Cognitive Sciences*, 4(4), 429–452.
18. **Dohare, S., Hernandez-Garcia, J. F., Lan, Q., Rahman, P., Mahmood, A. R., & Sutton, R. S. (2024).** Loss of plasticity in deep continual learning. *Nature*, 632, 768–774.
19. **Dudman, J. T., & Krakauer, J. W. (2016).** The basal ganglia: from motor commands to the control of vigor. *Current Opinion in Neurobiology*, 37, 158–166.
20. **Edelman, G. M. (1987).** *Neural Darwinism: The Theory of Neuronal Group Selection*. Basic Books.
21. **Eliasmith, C., Stewart, T. C., Choo, X., Bekolay, T., DeWolf, T., Tang, Y., & Rasmussen, D. (2012).** A large-scale model of the functioning brain. *Science*, 338(6111), 1202–1205.
22. **Feldbaum, A. A. (1960).** Dual control theory I–IV. *Automation and Remote Control*, 21–22.
23. **Franklin, S., Madl, T., D'Mello, S., & Snaider, J. (2014).** LIDA: A systems-level architecture for cognition, emotion, and learning. *IEEE Transactions on Autonomous Mental Development*, 6(1), 19–41.
24. **Frey, U., & Morris, R. G. M. (1997).** Synaptic tagging and long-term potentiation. *Nature*, 385, 533–536.
25. **Friston, K. (2010).** The free-energy principle: a unified brain theory? *Nature Reviews Neuroscience*, 11(2), 127–138.
26. **Graybiel, A. M. (1998).** The basal ganglia and chunking of action repertoires. *Neurobiology of Learning and Memory*, 70(1–2), 119–136.
27. **Hasselmo, M. E. (2006).** The role of acetylcholine in learning and memory. *Current Opinion in Neurobiology*, 16(6), 710–715.
28. **Jin, X., & Costa, R. M. (2010).** Start/stop signals emerge in nigrostriatal circuits during sequence learning. *Nature*, 466(7305), 457–462.
29. **Karin, O., Swisa, A., Glaser, B., Dor, Y., & Alon, U. (2016).** Dynamical compensation in physiological circuits. *Molecular Systems Biology*, 12(11), 886.
30. **Laird, J. E., Lebiere, C., & Rosenbloom, P. S. (2017).** A Standard Model of the Mind: Toward a common computational framework across artificial intelligence, cognitive science, neuroscience, and robotics. *AI Magazine*, 38(4), 13–26.
31. **LeCun, Y. (2022).** A Path Towards Autonomous Machine Intelligence (Version 0.9.2). *OpenReview Preprint*.
32. **Levin, M. (2022).** Technological Approach to Mind Everywhere (TAME): An experimentally-grounded framework for understanding diverse bodies and minds. *Frontiers in Systems Neuroscience*, 16, 768201.
33. **Maturana, H. R., & Varela, F. J. (1972/1980).** *Autopoiesis and Cognition: The Realization of the Living*. D. Reidel.
34. **Matzinger, P. (1994).** Tolerance, danger, and the extended family. *Annual Review of Immunology*, 12, 991–1045.
35. **Merker, B. (2007).** Consciousness without a cerebral cortex: A challenge for neuroscience and medicine. *Behavioral and Brain Sciences*, 30(1), 63–81.
36. **Mussa-Ivaldi, F. A., Giszter, S. F., & Bizzi, E. (1994).** Linear combinations of primitives in vertebrate motor control. *Proceedings of the National Academy of Sciences*, 91(16), 7534–7538.
37. **Niv, Y., Daw, N. D., Joel, D., & Dayan, P. (2007).** Tonic dopamine: opportunity costs and the control of response vigor. *Psychopharmacology*, 191(3), 507–520.
38. **Pezzulo, G., Rigoli, F., & Friston, K. (2015).** Active Inference, homeostatic regulation and adaptive behavioural control. *Progress in Neurobiology*, 134, 17–35.
39. **Redish, A. D. (2016).** Vicarious trial and error. *Nature Reviews Neuroscience*, 17(3), 147–159.
40. **Schmidt, R., Leventhal, D. K., Mallet, N., Chen, F., & Berke, J. D. (2013).** Canceling actions involves a race between basal ganglia pathways. *Nature Neuroscience*, 16(8), 1118–1124. (And Schmidt, R., & Berke, J. D., 2017, *Phil. Trans. R. Soc. B*, 372:20160202.)
41. **Seth, A. K., & Friston, K. J. (2016).** Active interoceptive inference and the emotional brain. *Philosophical Transactions of the Royal Society B*, 371(1708), 20160007.
42. **Sterling, P. (2012).** Allostasis: a model of predictive regulation. *Physiology & Behavior*, 106(1), 5–15.
43. **Sutton, R. S., Precup, D., & Singh, S. (1999).** Between MDPs and semi-MDPs: A framework for temporal abstraction in reinforcement learning. *Artificial Intelligence*, 112(1–2), 181–211.
44. **Swanson, L. W. (2012).** *Brain Architecture: Understanding the Basic Plan* (2nd ed.). Oxford University Press. (And Swanson et al., 2024, *PNAS*, 121:e2413422121.)
45. **Takeuchi, T., Duszkiewicz, A. J., Sonneborn, A., Spooner, P. A., Yamasaki, M., Watanabe, M., Smith, C. C., Fernández, G., Deisseroth, K., Greene, R. W., & Morris, R. G. M. (2016).** Locus coeruleus and dopaminergic consolidation of everyday memory. *Nature*, 537(7620), 357–362.
46. **von Holst, E., & Mittelstaedt, H. (1950).** Das Reafferenzprinzip. *Naturwissenschaften*, 37(20), 464–476.
47. **Waddington, C. H. (1957).** *The Strategy of the Genes*. George Allen & Unwin.
48. **Wolpert, D. M., & Miall, R. C. (1996).** Forward models for physiological motor control. *Neural Networks*, 9(8), 1265–1279.
49. **Zacks, J. M., Speer, N. K., Swallow, K. M., Braver, T. S., & Reynolds, J. R. (2007).** Event perception: A mind-brain perspective. *Psychological Bulletin*, 133(2), 273–293.
50. **Zheng, J., Schjetnan, A. G. P., Yebra, M., Gomes, B. A., Mosher, C. P., Kalia, S. K., Valiante, T. A., Mamelak, A. N., Kreiman, G., & Rutishauser, U. (2022).** Neurons detect cognitive boundaries to structure episodic memories in humans. *Nature Neuroscience*, 25(3), 358–368.
