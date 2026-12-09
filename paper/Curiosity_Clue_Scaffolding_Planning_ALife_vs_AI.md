# Dissipative Curiosity, Clue Scaffolding, and Long-Horizon Planning: Auditing MVP-Full Across the Artificial Life vs. Artificial Intelligence Divide

> **Scope & Epistemic Stance:** This seventh companion monograph performs a candid, non-mutating audit of how our general **Full-Organism Continual Learning Architecture (`MVP-Full`)** ([`architecture/full_organism_architecture.xml`](../architecture/full_organism_architecture.xml)) handles **novelty-seeking, clue isolation, model scaffolding, and long-horizon planning**—and compares those mechanisms directly against frontier AI labs, Active Inference, developmental robotics, and behavioral neuroscience. Crucially, this paper embraces healthy skepticism rather than architectural cheerleading. Grounded in our prior spatial-auditory exploration benchmark ([`CorelliaLab/mapping_curiosity`](https://github.com/CorelliaLab/mapping_curiosity)) and Ilya Prigogine's physics of dissipative structures, we draw a sharp boundary between **Artificial Intelligence (allopoietic task machines)** and **Artificial Life (autopoietic self-sustaining organisms)**, explicitly identifying both where `MVP-Full` solves foundational problems frontier AI ignores and **four concrete mechanisms where `MVP-Full` currently falls short**.

---

## Part 1 — The Jagged Divide: Artificial Life (Autopoietic Organisms) vs. Artificial Intelligence (Allopoietic Machines)

When comparing our biological architecture against frontier AI systems (such as DreamerV3, MuZero, JEPA, VLA robotics stacks, and test-time reasoning models), progress looks unmistakably **jagged**. In some domains—high-dimensional perception compression, multi-step latent rollouts, board games, and complex industrial manipulation—frontier models are far ahead of `MVP-Full`. Yet in other domains—endogenous survival stakes, zero-oracle online bodily learning, reward-hack resistance, slow ecological memory, and indefinite lifelong plasticity—frontier systems barely participate at all.

That jaggedness is not an accident of engineering maturity. It reflects two fundamentally different kinds of systems, originally distinguished in theoretical biology by **Humberto Maturana and Francisco Varela (1980)** and elaborated across philosophy of biology and enactive cognitive science by **Hans Jonas (1966)**, **Robert Rosen (1991)**, **Ezequiel Di Paolo (2005)**, and **Tom Froese & Tom Ziemke (2009)**:

1. **Allopoietic Machines (Artificial Intelligence as Industrial Process):**
   An *allopoietic* system ("producing something other than itself") is built, powered, repaired, and tasked by an external designer to transform inputs into an externally specified output. An automotive welding arm, a warehouse picker, a chess engine, or a fully autonomous vehicle—no matter how vast its neural network or how impressive its behavior—can ultimately be reduced to an engineered **task process**. Its objective function lives *outside* its own material continuation. If a factory robot runs out of electricity or shreds a gearbox, nothing inside its loss function intrinsically *cares* unless a human engineer manually coded a battery penalty term into a reward scalar. Even then, the robot does not exist to sustain itself; it exists to execute an externally prescribed service.
2. **Autopoietic Organisms (Artificial Life as Self-Sustaining Agency):**
   An *autopoietic* system ("producing itself") is a far-from-equilibrium material organization whose primary, unending job is **continuously rebuilding and defending the boundary conditions of its own survival** through active exchange with an uncertain world. As **Hans Jonas (1966)** argued in *The Phenomenon of Life*, metabolism creates what he termed **needful freedom**: an organism is free to act, yet perpetually bound by thermodynamic necessity—stop importing structured free energy or stop repairing internal organization, and the organism ceases to exist. **Ezequiel Di Paolo (2005)** refined this further with **adaptivity**: mere survival isn't enough; a living agent must sense when it is *approaching* viability boundaries and actively steer away from death *before* crossing the cliff.

This is the exact gap separating industrial automation (factory robotics, self-driving stacks, frozen VLA policies) from biological animals—and from any genuinely autonomous future humanoid or android. You cannot simply scale a factory-grade task executor until it becomes an animal, because **solving externally specified tasks and sustaining an autonomous living boundary are orthogonal axes**:

| Structural Axis | Allopoietic Task Machines (Frontier AI / Industrial Robotics) | Autopoietic Self-Sustaining Organisms (ALife / `MVP-Full`) |
| :--- | :--- | :--- |
| **Primary Mandate** | Maximize an externally engineered task reward, benchmark score, or manufacturing KPI | Maintain internal thermodynamic & structural viability far from equilibrium indefinitely |
| **Origin of Value & Meaning** | Extrinsic: human-authored reward functions, preference labels, or prompt instructions | Endogenous: metabolic deficit (`B0A`), viability drift (`B2`), tissue/hardware integrity (`B0B_IMM`), and epistemic risk |
| **Relation to World** | Input data stream to be parsed for task-relevant features (can ignore world once task ends) | Existential coupling (*needful freedom*): environment is simultaneously the sole source of free energy and physical hazard |
| **Failure Mode** | Task degradation, distribution shift, reward hacking, or catastrophic forgetting under continual updates | Genuine physiological/structural collapse unless online recalibration (`B1`), anti-reward verification (`B0A`), and sleep renewal (`B0B_SLEEP`) intervene |
| **Engineering Analogy** | Sophisticated industrial machine / software pipeline (Rosen's *mechanism*) | Closed metabolic–adaptive loop (Rosen's *organism* / Maturana & Varela's *autopoiesis*) |
| **Current Strengths** | Superhuman perceptual abstraction, latent imagination rollouts, deep MCTS / search, language/code semantics | Zero-oracle physical calibration, endogenous urgency/affect, anti-reward-hack verification, non-synaptic ecological memory, lifelong plasticity renewal |
| **Current Blind Spots** | Frozen weights, brittle embodiment, zero intrinsic survival stakes, no self-maintenance, reward spoofing | Weak high-dimensional representation abstraction, missing explicit Learning Progress filter, flat episodic replay vs. relational cognitive maps, no future-need planning |

```mermaid
flowchart LR
  subgraph AI["Allopoietic Axis · Frontier AI (Task Machines)"]
    direction TB
    A1["High-Dim Representation & Latent World Models (JEPA / DreamerV3)"]
    A2["Epistemic Uncertainty Ensembles (Plan2Explore)"]
    A3["Deep Lookahead Search & Test-Time Planning (MuZero / MPC)"]
    A4["External Task Reward · Frozen Weights · No Survival Stakes"]
  end

  subgraph GAP["The Unbridged Intersection (Animal / Android Autonomy)"]
    direction TB
    G1["1. Learning Progress & Clue-vs-Noise Filter"]
    G2["2. Factorized Relational Cognitive Map (Clue Scaffolding)"]
    G3["3. Bidirectional Replay (Forward VTE + Reverse Credit)"]
    G4["4. Future-Need Decoupling (Bischof-Köhler Planning)"]
  end

  subgraph ALIFE["Autopoietic Axis · MVP-Full (Self-Sustaining Organism)"]
    direction TB
    L1["Dissipative Energy Vault & Neuropod Verification (B0A)"]
    L2["Zero-Oracle Co-Attached Online Kinematics (B1_ACT / B1_SENS)"]
    L3["Endogenous Homeostatic Stakes & 4-Rail Affect (B2 / B3)"]
    L4["Lifelong Sleep Renewal, SHY & Microglial Pruning (B0B_SLEEP)"]
  end

  AI -->|"Strong on World Models & Search"| GAP
  ALIFE -->|"Strong on Survival & Continual Plasticity"| GAP
```

Framing the problem this way clarifies why both instincts we surfaced earlier are simultaneously true:
- **Why `MVP-Full` matters:** Frontier AI labs largely treat organisms as *task machines*—starting with intelligence and trying to bolt autonomy on afterward. `MVP-Full` starts from the opposite end: building an *autopoietic survival engine* (`Blocks 0–5`) first, so that curiosity, exploration, and planning emerge *out of* the problem of staying alive.
- **Why skepticism is essential:** Building a self-sustaining subcortical engine does **not** automatically grant animal-grade clue isolation, abductive world-modeling, or multi-day planning. Those capabilities sit squarely in the unbridged intersection above, and auditing `MVP-Full` honestly requires measuring how far it actually reaches into that gap.

---

## Part 2 — Thermodynamics of Curiosity: From Prigogine's Dissipative Structures to Expected Free Energy

A central theoretical hypothesis motivating this investigation is that **curiosity / novelty-seeking is not an arbitrary ad-hoc bonus bolted onto reinforcement learning, but a thermodynamic sibling of homeostasis** grounded in **Ilya Prigogine's theory of dissipative structures**.

### 2.1 The Physical Chain: Prigogine → England → Friston

1. **Dissipative Structures (Nicolis & Prigogine, 1977):**
   In classical closed thermodynamics, systems drift irreversibly toward maximum entropy (heat death). Open systems driven far from thermodynamic equilibrium—Bénard convection cells, Belousov–Zhabotinsky chemical oscillators, and living organisms—can spontaneously form and sustain highly ordered internal structure **only by continuously dissipating energy and exporting entropy to their surroundings**. For an embodied organism, *inaction is not neutral*; internal order decays continuously (`B0A` metabolic burn, `e24`) unless free energy is actively harvested from the environment.
2. **Dissipative Adaptation (England, 2015):**
   Physicist Jeremy England formalized how nonequilibrium driven matter preferentially transitions toward structural configurations that are exceptionally good at absorbing work from structured external energy sources and dissipating heat. At the level of mobile organisms, absorbing energy from sparse, hidden, or moving environmental stores requires **detecting and exploiting statistical regularities** (gradients, cues, periodicities, landmarks) in sensory fields that point toward energy before reserves run dry.
3. **Active Inference & Expected Free Energy (Friston et al., 2017):**
   Karl Friston and colleagues closed the mathematical loop between Prigogine's nonequilibrium thermodynamics and cognitive curiosity. Any self-organizing system that persists far from equilibrium must resist dispersing into surprising (lethal) physiological states—formalized as minimizing variational free energy over time. When an organism evaluates candidate future action sequences (policies $\pi$), minimizing **Expected Free Energy** $G(\pi)$ decomposes algebraically into two inseparable sibling terms:

$$G(\pi) = \underbrace{-\mathbb{E}_{Q(o, s \mid \pi)}\!\left[D_{\text{KL}}\!\left(Q(s \mid o, \pi) \,\|\, Q(s \mid \pi)\right)\right]}_{\text{Epistemic Value (Information Gain / Curiosity / Clue-Seeking)}} \;+\; \underbrace{\mathbb{E}_{Q(o \mid \pi)}\!\left[-\ln P(o)\right]}_{\text{Pragmatic Value (Homeostatic Survival / Energy Capture)}}$$

Look closely at what that identity says:
- **Pragmatic Value** drives the agent toward biologically preferred sensory/interoceptive outcomes $P(o)$ (adequate fuel, intact body, safe temperature)—classic **homeostasis**.
- **Epistemic Value** drives the agent toward actions expected to maximally update its beliefs about hidden environmental causes $s$—classic **curiosity and clue-seeking**.
- Crucially, **both terms emerge from the single nonequilibrium imperative to stay viable**. When energy is plentiful and immediate survival is secure (pragmatic gradient flat), minimizing $G(\pi)$ is *dominated by epistemic value*: the organism automatically explores, probes ambiguities, and resolves hidden environmental structure *now* so that when energy later runs low, it already knows where external stores hide. When starvation becomes acute (pragmatic pressure steep), homeostatic exploitation overrides exploration.

### 2.2 Convergent Biological Evidence: Common Currency for Food and Clues

Biology did not wait for variational mathematics to discover this unity; evolution wired it directly into ancient subcortical circuits:
- **Dopaminergic Information Value (Bromberg-Martin & Hikosaka, 2009, *Neuron*):** Recording from midbrain dopamine (`VTA/SNc`) and lateral habenula (`LHb`) neurons in macaques, Bromberg-Martin and Hikosaka demonstrated that the *exact same* dopaminergic and anti-reward neurons that signal primary food/water prediction errors also signal **preference for advance information ("clues")**—even when the clue merely resolves uncertainty about an upcoming outcome without changing the reward probability. Clues and calories trade in a **shared neural currency**.
- **The Subcortical SEEKING System (Panksepp, 1998):** Jaak Panksepp mapped a phylogenetically ancient, conserved mammalian network spanning the lateral hypothalamus (`LH`), `VTA`, nucleus accumbens, and `PAG`—the **SEEKING** system—which generates sustained, energized exploratory foraging *prior* to finding any specific food cue, directly coupling metabolic arousal to environmental curiosity.

### 2.3 How `MVP-Full` Implements Half of This Bridge Today

Tracing [`architecture/full_organism_architecture.xml`](../architecture/full_organism_architecture.xml) reveals how closely `MVP-Full` already aligns with the Prigogine–Friston–Panksepp thermodynamic loop—and where the wiring currently stops:

```mermaid
flowchart LR
  WORLD["WORLD · Continuous Physics & Sparse Energy"] -->|"e24: Metabolic Burn & Absorption"| B0A["B0A · Energy Vault (E_f, E_s) & Neuropods"]
  B0A -->|"e25: Verified Fuel/Leptin Deficit"| B2["B2 · Viability & Drive Core"]
  WORLD -->|"e11: Acute Pain / Drift"| B2
  B1A["B1_ACT · CPGs & Motor Models"] -->|"e12: Motor Surprise e_m"| B2
  B1S["B1_SENS · Habituation & Active Probing"] -->|"e13: Sensory Surprise e_s"| B2
  B2 -->|"e15: Shared Currency (Signed RPE & Urgency)"| B3["B3 · 4-Rail Affect Bus (S / Inv-U / U / W)"]
  B3 -->|"e18, e19: U-Curve NE Explore / Probe"| B1A
  B3 -->|"e18, e19: U-Curve NE Active Sensing"| B1S
  B3 -->|"e16: DA / NE / ACh / 5-HT Gates"| B4["B4 · Action Selection & Habits"]
  B4 -->|"e08, e09: Latent Sensory Setpoints g_i"| B1A
  B4 -->|"e08, e09: Active-Sensing Setpoints g_i"| B1S
  B1A -->|"e01: Actuation"| WORLD
  B1S -->|"e02: Active Probing"| WORLD
```

- **What is already unified:** Continuous dissipative burn (`e24`) guarantees the agent *cannot* achieve viability by sitting still. Both physical/sensory prediction errors (`e12`, `e13`) and verified metabolic deficits (`e25`) converge on the **exact same `B2 → B3` core**, sharing `DA`, `NE`, `ACh`, and `5-HT` rails—just like Bromberg-Martin & Hikosaka's common currency.
- **What is still missing:** In Friston's EFE equation, epistemic value specifically rewards **expected information gain** (reducible uncertainty about latent causes $s$), *not* raw instantaneous prediction error $\|e_m\|, \|e_s\|$. That subtle difference is precisely where naive novelty-seeking breaks down—as our own prior experiment in `mapping_curiosity` vividly illustrates.

---

## Part 3 — The `mapping_curiosity` Benchmark: Isolating Clues from Noise and the `gradient → map` Chasm

To stress-test curiosity beyond vague abstractions, we examine our own earlier testbed: [**`CorelliaLab/mapping_curiosity`**](https://github.com/CorelliaLab/mapping_curiosity) (`field.py`, `models.py`, `paper/mapping_curiosity.tex`).

### 3.1 Anatomy of the Puzzle: Coherent Fragments Hidden in a Field

`mapping_curiosity` strips away explicit verbal instructions and drops an explorer onto a **150-cell cube-sphere** (`6` faces × `5×5` grid) containing hidden structure:
- **Visual Decoys / Spatial Anchors:** The surface is painted with ~9 decorative color patches statistically *unrelated* to sound—useful only as landmarks for spatial orientation, never as direct reward pointers.
- **Hidden Sound Landmarks (`keys` and `signposts`):** Specific hidden cells emit structured 2–4 note musical motifs (`rise`, `fall`, `arch`, `valley`, `call`, `echo`, etc.). Target **keys** must be found (unordered in Tiers 1–3; in strict clue order in Tiers 4–5); **signposts** are non-target musical distractors; 2–4 **quiet cells** emit only a dead low tone, serving as negative spatial anchors.
- **Distance-Attenuated Clue Fragments:** Visiting a cell $h$ hops from its nearest landmark plays a partial, quieter, duller fragment of that landmark's motif:
  $$n(h) = \max\!\left(1,\; \text{round}\!\left(L\left(1 - \frac{h}{R+1}\right)\right)\right)$$
  where $L$ is the full motif length and $R$ is the landmark's audible radius. At the periphery, you hear only a single faint note—a **strange coherent clue** barely distinguishable from background—while closer hops reveal longer fragments.
- **The 5-Level Nested Choice Ladder (`models.py`):** To quantify *how* an intelligent agent solves this hidden world, `mapping_curiosity` defines five strictly nested behavioral models:
  1. **`random`:** Uniform chance movement.
  2. **`local` (`dist`):** Spatially coherent random walk (stay near current cell).
  3. **`explore` (`dist`, `novel`):** Active novelty-seeking—prefer unvisited cells.
  4. **`gradient` (`dist`, `novel`, `progress`):** Follow the local hop-distance gradient of the sound fragment just heard.
  5. **`map` (`dist`, `novel`, `progress`, `belief`):** Maintain a latent spatial hypothesis across *all* previously visited cells—**intersecting hop-distance rings** implied by disconnected partial motif fragments while excluding zones ruled out by quiet cells or far tones—to deduce where the hidden landmark *must* be before stepping on it.

This 5-level ladder exposes **three completely distinct problems** that people routinely lump together under the single word "curiosity":
1. **Novelty-seeking** (`Levels 1–3`: move around and avoid repeating visited spots).
2. **Clue isolation** (distinguishing structured, learnable clues like motif fragments from irreducible ambient noise).
3. **Abductive clue-scaffolding** (`Level 4 → Level 5`: combining multiple spatially separated partial clues to reconstruct an unseen hidden phenomenon).

### 3.2 Auditing `MVP-Full` Against All Three Problems

#### Stage 1: Novelty-Seeking & Exploration (`mapping_curiosity` Levels 1–3) — **Natively Supported**
Without adding a single edge to [`full_organism_architecture.xml`](../architecture/full_organism_architecture.xml), `MVP-Full` already exhibits robust, metabolically modulated exploration:
- **Integral Habituation (`B1_SENS`, `e02 → e04`):** `CheR/CheB`-style running baseline subtraction automatically cancels unchanging ambient backgrounds (such as flat color patches or steady silence), amplifying spatial and temporal *changes* into `z_t`.
- **Endogenous Oscillatory Probing (`B1_ACT`, `e01`):** Autonomous CPG phase oscillators keep effectors moving even from a blank slate with zero learned habits.
- **Bimodal U-Curve Exploration (`B3 NE`, `e18`, `e19`, `e16`):** `B3`'s U-shaped noradrenergic gain fires exploratory motor/sensing sweeps at *both* ends of the surprise spectrum—the **left arm** breaks boredom/flat-gradient stagnation when sensory surprise drops to zero, while the **right arm** interrupts stuck habits when unexpected prediction error spikes.
- **Detour Tolerance (`B3 5-HT` W-Curve) & Metabolic Urgency (`B0A → B3` S-Curve):** When a local sound peak turns out to be a non-target *signpost* (analogous to our Stage 5 delayed-gratification wall trap), `LHb → RMTg` disappointment (`B2 → B3`) deepens `D2 No-Go` inhibition and engages `5-HT` detour patience so the agent walks *away* from the false peak to keep searching.

#### Stage 2: Isolating Coherent "Clues" from Noise — **GAP #1 (The "Noisy TV" Trap)**
Suppose we drop an agent into an environment containing both **coherent clues** (distance-attenuated repeating motifs that actually encode spatial distance to a landmark) and **irreducible stochastic noise** (a "noisy TV" flashing random white noise or playing random non-repeating pitches every tick; **Burda et al., 2019, *ICLR***).

- **What `MVP-Full` does today (Partial Shield Only):** `B1_ACT` and `B1_SENS` pipe *raw* prediction errors (`e_m`, `e_s`) into `B2` (`e12`, `e13`). `B3`'s **Inverted-U cholinergic curve (`ACh`)** offers a partial biological defense: attention and encoding peak at *intermediate* complexity/surprise and fall off at both extreme monotony and extreme chaos—mirroring human infants' **Goldilocks Effect** (**Kidd, Piantadosi & Aslin, 2012, *PLOS ONE***), where babies systematically look away from visual sequences that are either too predictable *or* too unpredictable.
- **Why this is NOT enough (Honest Gap #1):** An Inverted-U over instantaneous error magnitude still confuses *moderately loud random noise* with a *genuinely learnable clue*. If an irreducible random process happens to sit near the middle of the Inverted-U amplitude band, `MVP-Full` has no explicit mechanism to notice that **its prediction error is never decreasing despite repeated observation**.
- **The Formal Solution in Intrinsic Motivation & ML:**
  - **Learning Progress (Oudeyer, Kaplan & Hafner, 2007, *IEEE Trans. Evol. Comput.*)** & **Compression Progress (Schmidhuber, 2010, *IEEE TAMD*):** Rather than rewarding raw prediction error $\|e(t)\|$, an intelligent clue-detector rewards the **first derivative of predictability**—how fast the agent's internal predictor is *improving* on a given region or pattern over a sliding window $\Delta t$:
    $$\text{LP}(t) = \mathbb{E}\!\left[\|e(t - \Delta t)\|\right] - \mathbb{E}\!\left[\|e(t)\|\right]$$
    Check all three regimes under $\text{LP}(t)$:
    1. *Static / already-mastered background:* $\|e(t - \Delta t)\| \approx 0$ and $\|e(t)\| \approx 0 \implies \text{LP} \approx 0$ (**boring, move on**).
    2. *Irreducible white noise ("Noisy TV"):* $\|e(t - \Delta t)\| \approx \sigma_{\text{noise}}$ and $\|e(t)\| \approx \sigma_{\text{noise}} \implies \text{LP} \approx 0$ (**unlearnable, ignore**).
    3. *Coherent hidden clue (a musical motif fragment or structured affordance):* initially surprising ($\|e(t - \Delta t)\|$ high), then rapidly compressed/predicted ($\|e(t)\|$ drops) $\implies \text{LP} > 0$ (**lock attention, isolate clue, explore its neighborhood!**).
  - **Epistemic vs. Aleatoric Ensemble Disagreement (Sekar et al., 2020, *Plan2Explore*):** An alternative formulation maintains a small ensemble of forward predictors $\{f_1, \dots, f_K\}$ in latent space. Where the predictors **disagree** ($\text{Var}_k[f_k(z, a)]$ high), uncertainty is **epistemic** (the agent hasn't learned this structured phenomenon yet—a clue!). Where all predictors agree that outcomes are unpredictable noise, disagreement collapses to zero (**aleatoric**—ignore!).
- **Audit Verdict:** `MVP-Full` does **not** currently compute $\text{LP}(t)$ or ensemble disagreement on `e12–e13` before routing surprise into `B2`/`B3`. Adding a lightweight Learning Progress tracker (comparing fast vs. slow exponential moving averages of $\|e_m\|, \|e_s\|$ per sparse `B4` context key) is the single highest-leverage fix for true clue isolation.

#### Stage 3: Scaffolding Multiple Clues into a Latent Model (`gradient → map`) — **GAP #2**
Even if an agent isolates individual coherent clues and avoids white noise, solving `mapping_curiosity`'s Tier 4–5 puzzles—or discovering an unannounced environmental rule in the wild—requires **synthesizing multiple spatially and temporally disconnected clues into one coherent model of an unseen cause**.

- **Where `MVP-Full` (Blocks 0–5) genuinely stops:** Look at [`B4`](../architecture/full_organism_architecture.xml) and [`B5`](../architecture/full_organism_architecture.xml) as currently specified:
  - `B4` expands current sensory state `z_t` into sparse keys and selects motor-chord setpoints via `D1/D2` habit weights.
  - `B5` stores compact serial trajectory tuples $(z_t, a_t)$ with silent tags and runs reverse-order `SWR` burst replay (`e23`) upon a `DA` breakthrough.
  - Together, `B4 + B5` easily climb local sound gradients (`Level 4: gradient`) and remember the winning path *after* stumbling onto a key. **They cannot perform `Level 5: map` abductive intersection.** Hearing a 1-note `arch` fragment on Face 2, walking to Face 3 and hearing a quiet dead tone, and hearing a 2-note `arch` fragment 3 hops north does *not* automatically intersect two distance rings minus a quiet-zone exclusion to pinpoint an unvisited landmark in `B5`!
- **Why serial trajectory buffers fail clue scaffolding:** A trajectory buffer links events along *time* ($t_1 \to t_2 \to t_3$). Clue scaffolding links observations across *invariant relational structure* (e.g., 2D/3D spatial topology, graph adjacency, or causal graphs) regardless of the order in which the agent wandered past them.
- **How Brains & Modern Architectures Solve It:**
  - **Cognitive Maps (Tolman, 1948) & The Tolman–Eichenbaum Machine (Whittington et al., 2020, *Cell*):** Whittington, Behrens, and colleagues demonstrated mathematically how the Entorhinal Cortex (`EC` grid cells) and Hippocampus (`CA3/CA1` place & conjunctive cells) solve `Level 5: map`. Instead of storing raw sensory snapshots in a flat tape, the circuit **factorizes** experience into:
    1. A reusable **structural transition scaffold** $g_t$ (path integration over abstract relational/spatial graphs—like grid cells on a cube-sphere), and
    2. **Sensory clue bindings** $x_t$ anchored onto that scaffold via fast Hebbian/Hopfield conjunctive memory (`CA3`).
    When multiple partial clues attach to locations on the same relational scaffold, **structural inference immediately predicts unseen relationships and landmarks** before the agent ever visits them!
  - **Sleep REM Recombination (`B0B_SLEEP → B5`, `e35`) & Optional `B6` (`e36–e38`):** In `MVP-Full`, `B5` *already* cites Entorhinal–Hippocampal homologs and REM dream recombination, and `B6` explicitly reserves the slot for slow latent world-model compression (JEPA / predictive coding). However, until `B5` upgrades from a flat trajectory list to a **factorized structural-relational graph** (or `B6` is instantiated to perform latent constraint updating), `MVP-Full` remains a reactive/episodic gradient-follower rather than an abductive clue-scaffolder.

| `mapping_curiosity` Choice Model | Behavioral Capability | Handled Natively by `MVP-Full` (Blocks 0–5)? | Active Blocks / Missing Mechanism |
| :--- | :--- | :---: | :--- |
| **1. `random`** | Unbiased random walks | **Yes** | `B1_ACT` endogenous CPG noise (`e01`) |
| **2. `local`** | Spatially contiguous movement | **Yes** | `WORLD` physical continuity + `B1_ACT` smooth setpoint tracking (`e01`, `e08`) |
| **3. `explore`** | Prefer novel/unvisited regions; resist monotonous repetition | **Yes** | `B1_SENS` integral habituation (`e02`) + `B3` U-curve `NE` boredom left-arm (`e18–e19`) |
| **4. `gradient`** | Climb local clue gradients; abandon false signposts via detours | **Yes (Partial on Noisy TV)** | `B4` 3-factor habits + `B3` W-curve `5-HT` + `B5` reverse replay; **needs Gap #1 ($\text{LP}(t)$ filter)** to ignore stochastic distractors |
| **5. `map`** | Combine disconnected partial clues + negative quiet-cell exclusions to infer unvisited hidden landmarks | **No (GAP #2)** | Requires **factorized relational cognitive map in `B5`** (TEM-style `EC` scaffold + `CA3` clue binding) and/or instantiated **`B6` abductive world model** (`e36–e38`) |

```mermaid
flowchart LR
  S["Raw Multi-Modal Flux (WORLD)"] --> H["B1_SENS Integral Habituation (Drop Static DC)"]
  H --> LP["GAP #1 · Learning Progress / Epistemic Filter (LP = E[e_prev] - E[e_now])"]
  LP -->|"LP ≈ 0 (Static Boring)"| IGN1["Ignore / Trigger U-Curve NE Boredom"]
  LP -->|"LP ≈ 0 (Noisy TV Chaos)"| IGN2["Suppress Aleatoric Distractor"]
  LP -->|"LP > 0 (Coherent Learnable Clue!)"| BIND["GAP #2 · B5 Factorized Relational Map (TEM: Grid Scaffold × Clue Binding)"]
  BIND -->|"Intersect Clues + Quiet Exclusions"| HYP["Latent Phenomenon Hypothesis (Unvisited Target / Hidden Task)"]
  HYP -->|"GAP #3 · Forward VTE Rollout (Mattar-Daw Need)"| ACT["B4 Goal-Biased Exploration & Verification"]
```

---

## Part 4 — Planning as Long-Horizon Energy Optimization: From Foraging to Rationing, Caching, and "Farming"

The second deep theoretical hypothesis in our inquiry treats **planning not as an abstract symbolic game-tree search, but as the evolutionary and developmental consequence of optimizing energy capture across sparse, depleting environments over long horizons**. As local energy stores grow scarce and patchily distributed, an autopoietic organism is pushed up a four-rung thermodynamic ladder:

$$\text{Reactive Foraging} \;\longrightarrow\; \text{Metabolic Rationing} \;\longrightarrow\; \text{External Caching} \;\longrightarrow\; \text{Meta-Activities ("Farming")}$$

Crucially, **not all four rungs are equally achievable within a single organism's lifespan**—and testing `MVP-Full` against each rung reveals one genuine triumph of our slow-body architecture alongside two sharp planning gaps.

### 4.1 Rung 1 — Foraging & Detour Planning (Seconds to Minutes) — **GAP #3 (One-Way Replay)**

- **What `MVP-Full` already does:** `B3` W-curve `5-HT` sustains motor persistence across temporary negative gradients, and `B5` awake reverse-order `SWR` replay (`e23`) assigns delayed credit backward once a detour reaches food.
- **What is missing (`GAP #3`):** Look closely at [`B5` in `full_organism_architecture.xml`](../architecture/full_organism_architecture.xml#L401-L428): `B5` is currently wired solely for **retrospective reverse replay** (credit assignment *after* a breakthrough). In living mammals, however, the *exact same* hippocampal `CA3–CA1` circuit also runs **prospective forward sweeps** at decision points—a phenomenon Edward Tolman originally noticed as rats paused and looked back and forth at maze junctions (**Vicarious Trial and Error, VTE**; reviewed in **Redish, 2016, *Nature Reviews Neuroscience***).
- **The Unifying Equation (Mattar & Daw, 2018, *Nature Neuroscience*):** Marcelo Mattar and Nathaniel Daw proved that retrospective credit assignment and prospective online planning are governed by a single memory-access utility formula—**Expected Value of Backup (`EVB`)**:
  $$\text{EVB}(e_k) = \underbrace{\text{Gain}(e_k)}_{\text{How much policy improves if updated}} \times \underbrace{\text{Need}(e_k)}_{\text{Expected future occupancy from current state}}$$
  - Right after a major surprise/breakthrough, **Gain** dominates → `B5` fires **reverse replay** (propagating credit backward along the winning trajectory—*what `MVP-Full` already has*).
  - Before departing on a novel choice or uncertain route, **Need** dominates → `B5` fires **forward VTE replay** (mentally simulating candidate paths ahead of the current state and scoring them via `B4` value expectations $V(z)$ before physically moving—*what `MVP-Full` currently lacks unless `B6` is attached*).

### 4.2 Rung 2 — Metabolic Rationing & Hoarding Bias (Hours to Weeks) — **Native Triumph of `B0A`**

Before an organism ever builds a granary, it must **ration its own internal energy expenditure and reserve targets** when the environment turns lean. Here, `MVP-Full` achieves single-lifetime emergent rationing **natively without any symbolic planner**:
1. **Chronic Scarcity Integration (`B2 → B0A`, `e26`):** Prolonged caloric deficit drives slow multiplicative integral feedback (Karin & Alon's gland-mass dynamics) inside `B0A`, expanding virtual gland mass `M_scarcity`.
2. **Rheostatic Setpoint Defense (`B0A → B3`, `e27`):** Elevated `M_scarcity` shifts rheostatic reserve targets $h^*$ upward (analogous to post-famine leptin sensitivity and adipose defense), so the organism *continues foraging and prioritizing high-calorie capture even after acute circulating fuel $E_f$ rebounds*.
3. **Power-Budget Throttling (`B0A → B1_ACT`, `e28`):** Falling slow reserves $E_s$ tighten the physical actuation power ceiling (`B1_ACT`), automatically trading peak sprint speed for lower continuous burn rate—literally **energy rationing enacted through physiology**.

Notice the ALife beauty here: a single organism that lives through a dry season emerges from it *permanently more thrifty and reserve-seeking* than a genetically identical twin raised in abundance—purely via slow scalar body memory in `B0A`, completely immune to synaptic forgetting in `B4`.

### 4.3 Rung 3 — Deliberate External Caching ("Planning for Breakfast", Hours to Days) — **GAP #4 (The Bischof-Köhler Barrier)**

Moving from *internal fat storage* to *external food caching* introduces a classic cognitive cliff known in comparative psychology as the **Bischof-Köhler Hypothesis** (reviewed in **Suddendorf & Corballis, 2007, *Behavioral and Brain Sciences***): *can an organism take a costly action right now to satisfy a future motivational state it does not currently feel?*

- **Empirical Proof Within One Lifespan (Raby, Alexis, Dickinson & Clayton, 2007, *Nature*):** For decades, psychologists assumed only humans could cross the Bischof-Köhler barrier. Then Nicola Clayton's group ran the landmark **"Planning for Breakfast"** experiment on western scrub-jays (*Aphelocoma californica*). Jays spent six mornings alternating between two compartments: Room A always had breakfast; Room B was always barren. One evening—**while completely full and fed**—the jays were unexpectedly given pine nuts with access to both rooms. Spontaneously, with no prior training on caching in those rooms, they cached **over 3× more food in tomorrow's barren Room B** than in Room A. In a second experiment where Room A served peanuts and Room B served kibble for breakfast, sated jays cached *kibble in the peanut room* and *peanuts in the kibble room* to ensure variety the next morning!
- **Why Standard Homeostatic RL (`B2`) Fails Here (`GAP #4`):** Look at `B2`'s viability error equation in [`full_organism_architecture.xml`](../architecture/full_organism_architecture.xml#L207):
  $$\delta_t = \Delta D(h_t) + \gamma V(z') - V(z)$$
  When the organism is currently full, its internal fuel state $h_t$ sits at setpoint $h^*$, so current homeostatic drive is **$D(h_t) \approx 0$**. Even if the agent has a perfect spatial map of Room B, standard state-value RL struggles to value *leaving food behind untouched in Room B today* because:
  1. Dropping food into a cache *reduces* immediate possession without reducing *present* $D(h_t)$, and
  2. Standard `TD` discounting ($\gamma^T$ over 16+ hours / tens of thousands of ticks) drives the discounted credit of tomorrow's meal to numerical zero!
- **What Minimal Mechanism Crosses the Barrier:** To replicate scrub-jay caching in a single lifetime, `B5`/`B6` must be able to run **interoceptive counterfactual simulation**—projecting not just future *external* states $\hat{z}_{t+T}$ ("tomorrow morning I wake up in Room B"), but also **future *internal* physiological states $\hat{h}_{t+T}$** ("tomorrow morning $E_f$ will be depleted and Room B has zero calories")—and temporarily injecting that **simulated future drive** $D(\hat{h}_{t+T})$ into `B2`/`B3` value evaluation *decoupled from current blood glucose $h_t$*:
  $$U_{\text{total}}(a_t) = -\Delta D(h_t) \;-\; \lambda_{\text{prosp}} \cdot \mathbb{E}\!\left[D\!\left(\hat{h}_{t+T} \mid z_t, a_t\right)\right]$$
  where $\lambda_{\text{prosp}}$ is modulated by `B0A` scarcity memory (`M_scarcity`) and `B3` `5-HT` horizon. Without this `B5/B6 → B2` **interoceptive foresight channel**, `MVP-Full` stays locked behind the Bischof-Köhler barrier: it will hoard only while *currently feeling* scarcity or elevated setpoint pressure, never via deliberate future-need decoupling while sated.

```mermaid
flowchart LR
  subgraph NOW["Present Physiological Loop (Already in MVP-Full)"]
    B0A["B0A Current Reserves (E_f full → D(h_t) ≈ 0)"] -->|"e25"| B2["B2 Drive Comparator"]
    B0A_R["B0A Gland Mass M_scarcity & Rheostatic h* (Implicit Rationing)"] -->|"e27"| B3["B3 Affect & Value Gain"]
  end

  subgraph FUTURE["GAP #4 · Bischof-Köhler Future-Need Decoupling (Missing)"]
    B5["B5 Relational Map + B6 Causal Model"] -->|"Predict Context z(t+T): Tomorrow in Barren Room B"| SIM["Interoceptive Rollout: Predicted Deficit D(h_hat(t+T)) >> 0"]
    SIM -.->|"Inject Simulated Future Need (Decoupled from Current Glucose)"| B2
  end

  B2 -->|"e15: Combined Present + Prospective Drive"| B3
  B3 -->|"e16: Motivates Caching Even While Sated"| B4["B4 Select External Caching Skill"]
```

### 4.4 Rung 4 — Meta-Activities, Niche Construction, and "Farming" (Weeks to Seasons)

Your intuition that **sophisticated planning like farming probably cannot emerge purely from scratch in one isolated generation—while smaller-scale rationing and caching can**—matches evolutionary ecology almost to the letter:

1. **Three Compounding Walls Facing Single-Lifetime "Farming":**
   - *Interventional Causal Depth:* Planting a seed, watering soil, weeding competitors, and harvesting 90 days later requires discovering a multi-step **interventional causal chain** where every intermediate action *costs* immediate metabolic energy while producing **zero Neuropod caloric confirmation** for weeks.
   - *Credit-Assignment Horizon Collapse:* Neither `B4` 3-factor traces (seconds) nor `B5` silent tags (minutes) nor even overnight NREM replay bridges a 90-day causal gap without hierarchical subgoals and explicit causal memory.
   - *Opportunity Cost Under Mortality:* An unguided single organism trying random multi-week environmental manipulations burns scarce energy (`e24`) and starves long before discovering agriculture by trial and error.
2. **How Nature Actually Pulls Off "Farming" (Two Distinct Routes):**
   - **Route A — Evolutionary Niche Construction (Hardwired Priors; Odling-Smee, Laland & Feldman, 2003):** Leafcutter ants cultivate fungal gardens, ambrosia beetles farm wood-boring fungi, damselfish weed territorial algal turf, and beavers engineer hydrological ponds that stabilize food and safety across seasons. None of these species *invented* farming from a blank slate within one lifetime; **natural selection amortized the multi-century search across millions of generations**, baking macro-priors into instinctual `B4`-like circuits while leaving local tuning plastic.
   - **Route B — Cumulative Cultural Scaffolding + `B6` Causal Models (Humans):** Flexible, *learned* agriculture emerged only when `B6`-grade causal world models and symbolic language allowed discoveries made over thousands of human lifetimes to be compressed, transmitted socially, and executed via multi-month hierarchical planning (Sutton, Precup & Singh's *Options* stacked across seasons).

| Energy-Capture Rung | Timescale | Achievable in One Blank-Slate Lifespan? | Biological Exemplars | Status in `MVP-Full` Today | Required Upgrade / Boundary |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **1. Active Foraging & Detours** | Seconds–minutes | **Yes** | Rodents, insects, octopuses | **Mostly Native** (reverse credit works; missing online lookahead) | Add **Gap #3**: `B5` forward VTE replay (`Need × Gain`, Mattar & Daw, 2018) |
| **2. Rationing & Hoarding Bias** | Hours–weeks | **Yes** | Virtually all vertebrates & many invertebrates | **Natively Emergent (`B0A`)** | Already emerges via `M_scarcity`, rheostatic `h*`, and `e28` power budget |
| **3. Deliberate External Caching** | Hours–days | **Yes (with episodic foresight)** | Western scrub-jays (Raby et al., 2007), squirrels, great apes | **Missing (`GAP #4`)** | Add **Gap #4**: `B5/B6 → B2` simulated future deficit $D(\hat{h}_{t+T})$ |
| **4. Meta-Activities ("Farming")** | Weeks–seasons | **No** *(requires evolutionary niche priors or multi-generational culture)* | Hardwired: leafcutter ants, beavers. Learned: human agriculture | **Out of Scope for Blocks 0–5** | Requires `B6` interventional causal world models + hierarchical options + multi-agent/generational transfer |

---

## Part 5 — Cross-Field Comparison: `MVP-Full` vs. Frontier AI Labs, Active Inference, Developmental Robotics, and Neuroscience

To calibrate our position honestly without either under- or over-claiming, Table 4 compares `MVP-Full` side by side with six major research traditions that tackle curiosity, exploration, or planning.

| Paradigm / Key Works | Autopoietic vs. Allopoietic | Clue vs. Noise Filter ("Noisy TV") | Curiosity / Exploration Drive | Multi-Clue Model Scaffolding | Long-Horizon Planning | Lifelong Online Plasticity | Primary Blind Spot |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`MVP-Full` (Ours — Blocks 0–5 + opt. `B6`)** | **Autopoietic** (dissipative survival first) | Partial (`B1` habituation + `B3` Inv-U `ACh`); **missing explicit $\text{LP}$ / epistemic split** | Endogenous metabolic burn (`B0A`) + U-curve `NE` + shared `B2` error currency | **Weak without `B6`** (flat `B5` trajectory index; missing relational map) | Native rationing (`B0A`); **missing forward `B5` VTE & future-need decoupling** | **Strongest:** 4 decoupled timescales, `AC5` anti-drift, `B0B_SLEEP` SHY & pruning | High-dim latent abstraction, clue-vs-noise separation, and deep prospective lookahead |
| **Intrinsic RL: `ICM` & `RND`** (Pathak et al., 2017; Burda et al., 2019 — UC Berkeley / OpenAI) | Allopoietic (extrinsic task / Atari / Mario) | `ICM` drops uncontrollable distractors via inverse dynamics; `RND` sidesteps stochastic dynamics via deterministic random target | Raw prediction error bonus added to RL reward | None (model-free policy optimization) | Weak (short-horizon policy gradients) | None (frozen after training; episodic resets; no renewal) | No survival stakes, no world model, fragile under continual non-stationary shifts |
| **Latent World-Model RL: `Plan2Explore`, `DreamerV3`, `MuZero`** (Sekar et al., 2020; Schrittwieser et al., 2020; Hafner et al., 2025 — Berkeley / DeepMind) | Allopoietic (benchmark / game / robotics tasks) | **Strong (`Plan2Explore`):** ensemble disagreement cleanly separates epistemic vs. aleatoric noise | Plans *ahead in latent imagination* to visit high-disagreement states before task rewards appear | **Strong:** RSSM / latent dynamics compress pixels into predictive rollouts (e.g., Minecraft diamonds) | **Strong:** multi-step latent imagination & MCTS search | Weak: fixed external reward scalar, batch replay buffers, no metabolic/endocrine body or sleep renewal | Zero endogenous survival stakes; reward-hackable; engineered task pipelines rather than living organisms |
| **Joint-Embedding Predictive Architectures: `JEPA` / `V-JEPA` + MPC** (LeCun, 2022 — Meta AI) | Allopoietic (general world modeling & control) | **Strong:** predicts in abstract latent space, discarding unpredictable pixel-level stochasticity | Not intrinsic by default (energy minimization + external cost modules) | **Strong** hierarchical latent abstraction (fits cleanly into our optional `B6` slot!) | Medium–Strong via latent-space MPC / hierarchical planners | Weak: pre-trained/frozen encoders & predictors; no autopoietic survival loop | Lacks biological drive arbitration, metabolic grounding, and online body-level recalibration |
| **Active Inference / `EFE`** (Friston et al., 2017) | **Autopoietic in theory** (nonequilibrium survival priors $P(o)$) | **Mathematically exact:** maximizes expected information gain $D_{\text{KL}}$ (ignores uninformative noise) | Curiosity (epistemic value) & homeostasis (pragmatic value) unified in one functional $G(\pi)$ | Strong in discrete structured generative models & Bayesian model reduction | Strong in compact state spaces; intractable tree-search explosion at scale | Weak in practice (most implementations use fixed discrete matrices / offline inference) | Severe scaling bottleneck in continuous, unmodeled high-dimensional physical niches |
| **Developmental Robotics: `IAC` & Compression Progress** (Oudeyer et al., 2007; Schmidhuber, 2010) | Proto-autopoietic (open-ended developmental robots) | **Gold standard:** Learning Progress ($\text{LP}$) & Compression Progress cleanly isolate learnable clues | Intrinsic self-curriculum (Goldilocks complexity ramp from simple to complex skills) | Medium (region-partitioned predictors / online compressors) | Weak–Medium (mostly goal-babbling & local horizon) | **Strong** online continual development on real physical robots | Usually lacks metabolic/endocrine survival stakes (`B0A`), anti-reward verification, and sleep-pruning renewal |
| **Computational Neuroscience Models** (Whittington `TEM`, 2020; Mattar & Daw, 2018; Raby & Clayton, 2007) | **Biological Ground Truth** | Infant Goldilocks (`ACh`) + midbrain `DA`/`LHb` advance-information valuation | Panksepp `SEEKING` + `DA/NE` common epistemic-metabolic currency | **`TEM`** factorizes relational geometry from sensory clues (solves `mapping_curiosity` Level 5!) | Unified forward/reverse hippocampal replay (`EVB = Gain × Need`) + corvid future-need caching | True living biology (sleep consolidation, neurogenesis, endocrine allostasis) | Fragmented across isolated organ models rather than assembled into one runnable engineering spec |

### 5.1 What the Comparison Actually Proves About the "Jagged Frontier"

Table 4 resolves the nagging intuition behind *"we seem closer to frontier labs, yet I still have my doubts"*:

1. **Frontier labs are solving the *cognitive/allopoietic* top-down half**—compressing rich sensory streams into predictive latent spaces (`DreamerV3`, `JEPA`), quantifying epistemic uncertainty across ensembles (`Plan2Explore`), and searching deeply over future trajectories (`MuZero`, reasoning models). Those capabilities are genuinely formidable, and `MVP-Full` does **not** possess them out of the box.
2. **Yet frontier labs almost universally skip the *organismal/autopoietic* bottom-up half**—creating a physically grounded, dissipative system whose own survival generates its goals, whose body calibrates online without oracles, whose energy credit cannot be spoofed, whose slow chemical memory retains multi-week scarcity priors without weight interference, and whose plasticity renews across a lifetime.
3. **Why both halves matter for real autonomous animals/androids:** A `DreamerV3` or `JEPA` planner without `Blocks 0–5` is a brilliant disembodied task machine—an industrial process waiting for a human to assign its reward function and plug it into the wall. Conversely, `Blocks 0–5` without the four epistemic/relational bridges identified in this audit is a resilient, continually plastic **basal vertebrate (lamprey/lizard/rodent-lite)**—capable of survival, exploration, detour learning, and physiological rationing, yet unable to perform scrub-jay caching or `mapping_curiosity`-style abductive clue-scaffolding.

---

## Part 6 — Architectural Audit Synthesis: Four Minimal Bridges (Non-Mutating Diagnosis)

Consistent with Paper 06's non-mutating stance, we do **not** alter [`architecture/full_organism_architecture.xml`](../architecture/full_organism_architecture.xml) here. Instead, we distill our audit into a clean engineering scorecard distinguishing **what `MVP-Full` already gives us for free** from **the four exact, minimal bridges** that would take a self-sustaining organism across the chasm from reactive novelty-seeking into clue-scaffolding and future-need planning:

| Audit Dimension | Native in `MVP-Full` Today? | Exact Architectural Location | Minimal Bridge Needed (Future Design Option — Not Yet Mutated) |
| :--- | :---: | :--- | :--- |
| **Dissipative Thermodynamic Stakes** | **Yes** | `WORLD → B0A → B2 → B3` (`e24`, `e25`, `e15`) | Already intact; continuous burn enforces Prigogine far-from-equilibrium necessity |
| **Zero-Reward Novelty & Exploration** | **Yes** | `B1_ACT` CPGs + `B1_SENS` habituation + `B3` U-curve `NE` (`e18–e19`) | Already intact for `mapping_curiosity` Levels 1–3 (`local → explore`) |
| **Local Gradient Following & Detours** | **Yes** | `B4` 3-factor habits + `B3` W-curve `5-HT` + `B5` reverse `SWR` (`e23`) | Already intact for `mapping_curiosity` Level 4 (`gradient`) under clean signals |
| **Single-Lifetime Metabolic Rationing** | **Yes** | `B0A` gland mass `M_scarcity`, rheostatic `h*`, `e28` power budget | Already emerges natively without symbolic planning |
| **Gap #1: Isolating Coherent Clues from Noise (Anti-Noisy-TV)** | **No (Partial only)** | `B1 → B2 → B3` (`e12–e13`, `e15`) | Compute **Learning Progress** $\text{LP}(t) = \text{EMA}_{\text{slow}}(\|e\|) - \text{EMA}_{\text{fast}}(\|e\|)$ (or lightweight 2-head epistemic disagreement) per `B4` context key before gating `B2/B3` epistemic `DA`/`NE` |
| **Gap #2: Multi-Clue Abductive Scaffolding (`gradient → map`)** | **No** | `B5` episodic buffer (`e22–e23`) & optional `B6` (`e36–e38`) | Upgrade `B5` from a flat trajectory tape to a **TEM-style factorized relational map** (path-integrated structural coordinates × Hebbian sensory clue bindings) so disjoint clues intersect on one latent manifold |
| **Gap #3: Online Lookahead / VTE Planning** | **No** *(without `B6`)* | `B5 → B4` (`e23`) | Extend `B5` `SWR` replay from reverse-only (`Gain`) to **bidirectional Mattar–Daw replay** (`EVB = Gain × Need`), adding forward VTE sweeps at high-uncertainty decision points |
| **Gap #4: External Caching While Sated (Bischof-Köhler)** | **No** | Missing `B5/B6 → B2` interoceptive foresight path | Allow `B5`/`B6` prospective rollouts to predict future physiological deficit $D(\hat{h}_{t+T})$ and inject a `M_scarcity`/`5-HT`-weighted prospective drive into `B2` decoupled from present glucose $h_t$ |

### Closing Perspective: Mapping the Gap Between Machines and Living Beings

Engineering a robot that welds car frames or navigates city lanes is an **allopoietic** achievement—a triumph of control processes, perception, and task optimization. Creating a self-sustaining physical being—an artificial animal or truly autonomous android that maintains its own existence in an unmodeled world, notices strange coherent clues amidst noise, scaffolds them into models of hidden realities, and rations or caches resources against an uncertain tomorrow—is an **autopoietic** problem.

Our audit shows why neither camp currently holds the whole puzzle. Frontier AI holds astonishing tools for world modeling, compression, and search (`DreamerV3`, `Plan2Explore`, `JEPA`, `MuZero`), yet remains tethered to externally authored tasks and frozen weights. Our `MVP-Full` holds the living metabolic, neuromodulatory, immune, and sleep-renewal chassis (`Blocks 0–5`), yet still needs **Learning Progress clue filtering, factorized relational mapping, bidirectional replay, and future-need decoupling** to turn mere survival into investigative intelligence. Precisely mapping that four-part gap—rather than pretending we have already crossed it—gives us a concrete, falsifiable blueprint for what comes next.

---

## Primary References (Verifiable Sources)

1. **Bromberg-Martin, E. S., & Hikosaka, O. (2009).** Midbrain dopamine neurons signal preference for advance information about upcoming rewards. *Neuron*, 63(1), 119–126.
2. **Burda, Y., Edwards, H., Pathak, D., Storkey, A., Darrell, T., & Efros, A. A. (2019).** Large-scale study of curiosity-driven learning. *International Conference on Learning Representations (ICLR 2019)*. (Formalizes the "Noisy TV" stochastic-distractor failure mode.)
3. **Burda, Y., Edwards, H., Storkey, A., & Klimov, O. (2019).** Exploration by random network distillation. *International Conference on Learning Representations (ICLR 2019)*.
4. **CorelliaLab (2025/2026).** `mapping_curiosity`: Spatial-auditory cube-sphere exploration benchmark and nested choice-model ladder (`random → local → explore → gradient → map`). GitHub repository: `https://github.com/CorelliaLab/mapping_curiosity`.
5. **Di Paolo, E. A. (2005).** Autopoiesis, adaptivity, teleology, agency. *Phenomenology and the Cognitive Sciences*, 4(4), 429–452.
6. **England, J. L. (2015).** Dissipative adaptation in driven self-assembly. *Nature Nanotechnology*, 10(11), 919–923.
7. **Friston, K. J., Lin, M., Frith, C. D., Pezzulo, G., Hobson, J. A., & Ondobaka, S. (2017).** Active inference, curiosity and insight. *Neural Computation*, 29(10), 2633–2683.
8. **Froese, T., & Ziemke, T. (2009).** Enactive artificial intelligence: Investigating the systemic organization of life and mind. *Artificial Intelligence*, 173(3–4), 466–500.
9. **Hafner, D., Pasukonis, J., Ba, J., & Lillicrap, T. (2025).** Mastering diverse control tasks through world models (`DreamerV3`). *Nature*, 640, 647–653.
10. **Jonas, H. (1966).** *The Phenomenon of Life: Toward a Philosophical Biology*. Harper & Row / Northwestern University Press.
11. **Karin, O., & Alon, U. (2017).** Biphasic response as a mechanism against mutant takeover in tissue homeostasis circuits. *Molecular Systems Biology*, 13(6), 933.
12. **Keramati, M., & Gutkin, B. (2014).** Homeostatic reinforcement learning for integrating reward collection and physiological stability. *eLife*, 3, e04811.
13. **Kidd, C., Piantadosi, S. T., & Aslin, R. N. (2012).** The Goldilocks Effect: Human infants allocate attention to visual sequences that are neither too simple nor too complex. *PLOS ONE*, 7(5), e36399.
14. **LeCun, Y. (2022).** A path towards autonomous machine intelligence (Version 0.9.2). *OpenReview* (JEPA architecture proposal).
15. **Mattar, M. G., & Daw, N. D. (2018).** Prioritized memory access explains planning and hippocampal replay. *Nature Neuroscience*, 21(11), 1609–1617.
16. **Maturana, H. R., & Varela, F. J. (1980).** *Autopoiesis and Cognition: The Realization of the Living*. Boston Studies in the Philosophy of Science, Vol. 42, D. Reidel / Springer.
17. **Nicolis, G., & Prigogine, I. (1977).** *Self-Organization in Nonequilibrium Systems: From Dissipative Structures to Order through Fluctuations*. John Wiley & Sons.
18. **Odling-Smee, F. J., Laland, K. N., & Feldman, M. W. (2003).** *Niche Construction: The Neglected Process in Evolution*. Monographs in Population Biology, Vol. 37, Princeton University Press.
19. **Oudeyer, P.-Y., Kaplan, F., & Hafner, V. V. (2007).** Intrinsic motivation systems for autonomous mental development. *IEEE Transactions on Evolutionary Computation*, 11(2), 265–286.
20. **Panksepp, J. (1998).** *Affective Neuroscience: The Foundations of Human and Animal Emotions*. Oxford University Press.
21. **Pathak, D., Agrawal, P., Efros, A. A., & Darrell, T. (2017).** Curiosity-driven exploration by self-supervised prediction (`ICM`). *Proceedings of the 34th International Conference on Machine Learning (ICML 2017)*, PMLR 70, 2778–2787.
22. **Raby, C. R., Alexis, D. M., Dickinson, A., & Clayton, N. S. (2007).** Planning for the future by western scrub-jays. *Nature*, 445(7130), 919–921.
23. **Redish, A. D. (2016).** Vicarious trial and error. *Nature Reviews Neuroscience*, 17(3), 147–159.
24. **Rosen, R. (1991).** *Life Itself: A Comprehensive Inquiry into the Nature, Origin, and Fabrication of Life*. Columbia University Press.
25. **Schmidhuber, J. (2010).** Formal theory of creativity, fun, and intrinsic motivation (1990–2010). *IEEE Transactions on Autonomous Mental Development*, 2(3), 230–247.
26. **Schrittwieser, J., Antonoglou, I., Hubert, T., Simonyan, K., Sifre, L., Schmitt, S., Guez, A., Lockhart, E., Hassabis, D., Graepel, T., Lillicrap, T., & Silver, D. (2020).** Mastering Atari, Go, chess and shogi by planning with a learned model (`MuZero`). *Nature*, 588(7839), 604–609.
27. **Sekar, R., Rybkin, O., Daniilidis, K., Abbeel, P., Hafner, D., & Pathak, D. (2020).** Planning to explore via self-supervised world models (`Plan2Explore`). *Proceedings of the 37th International Conference on Machine Learning (ICML 2020)*, PMLR 119, 8583–8592.
28. **Suddendorf, T., & Corballis, M. C. (2007).** The evolution of foresight: What is mental time travel, and is it unique to humans? *Behavioral and Brain Sciences*, 30(3), 299–313.
29. **Sutton, R. S., Precup, D., & Singh, S. (1999).** Between MDPs and semi-MDPs: A framework for temporal abstraction in reinforcement learning. *Artificial Intelligence*, 112(1–2), 181–211.
30. **Tolman, E. C. (1948).** Cognitive maps in rats and men. *Psychological Review*, 55(4), 189–208.
31. **Whittington, J. C. R., Muller, T. H., Mark, S., Chen, G., Barry, C., Burgess, N., & Behrens, T. E. J. (2020).** The Tolman-Eichenbaum Machine: Unifying space and relational memory through generalization in the hippocampal formation. *Cell*, 183(5), 1249–1263.
