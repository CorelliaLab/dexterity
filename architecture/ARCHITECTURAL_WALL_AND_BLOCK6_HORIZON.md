# Design Note 03: Progress Audit, the Decorticate Wall, RL's Multi-Step Breakthroughs, and the `Block 6` Grounding Bridge

> **Status:** Strategic Progress Audit & Architecture Horizon Note — **Written Following [`MVP-Full v2.0` / Demo 06 (Paper 15)](../paper/Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md) and [Paper 16 (Skill Chunking Red-Team)](../paper/Hierarchical_Skill_Chunking_Literature_Audit_and_Red_Team.md)**  
> **Date:** December 13, 2026 · **Authors:** V. Simmons with Gemini / CorelliaLab  
> **Key Diagnosis:** Across 16 papers, 6 blind test-bench worlds, and 4 organism generations (`v1.0 → v2.0`), we have built a genuinely working, continually plastic **subcortical survival, calibration, reflex, and habit chassis (`Blocks 0–5`)** — the computational equivalent of a **decerebrate mammal** (a decerebrate cat walking smoothly on a treadmill seated in the physical present). Yet every demo hits the exact same irreducible wall at **2+ unrewarded causal steps** (`Demo 03 > 75 px`, `Demo 04.2` without `G4.5`, `Demo 06 D4 L2` `0/6`, `Demo 06 D6`, and spontaneous wild caching). Incremental tweaks to `v2.0`'s `~26.5k` flat linear weights cannot break this wall. Breaking through requires finally activating **Block 6** — a compact, continually plastic **predictive latent world model + hindsight goal learning (HER) + short-horizon covert planning (`TD-MPC2`-lite)** — creating the real-time **grounding glue** that seats higher spatial intelligence inside physical reality, while preserving a clean future path to **analog / neuromorphic local-learning hardware** (Predictive Coding / Equilibrium Propagation).

---

## 1. Honest Progress Scorecard (`Demos 01 → 06`, `v1.0 → v2.0`)

Stepping back across the entire codebase, the empirical record splits cleanly into **three tiers that genuinely work** and **one recurring brick wall**:

| Behavioral Tier | Demos & Benchmarks | Status | Verified Empirical Evidence |
| :--- | :--- | :---: | :--- |
| **Tier 1 · Zero-Oracle Body Calibration & Survival** | Demo 01 (`P=2`), Demo 04 (`P=4`), Demo 06 (`P=7`) | **Solved** | Identical blind `MVPFullOrganism` binary calibrates `2`, `4`, and `7` DoF bodies online via `B1_ACT` RLS (`W_mot`), survives `3.0`-day droughts (`B0A`), and maintains non-collapsing plasticity across `300` simulated days (`v1.2`, Paper 14). |
| **Tier 2 · Single-Phase Continuous Tracking & Dexterity** | Demo 05 (`C1/C2/C3`), Demo 06 (`D1–D3`) | **Solved** | `36/36` (`100%`) non-punitive Demo 05 graduation (`171.2` Circle laps @ `13.1 px` error, `114.7` Figure-8 loops at `1.3–1.6 Hz`); `6/6` 7-DoF tripod contact (`D1`), `0%` free-floating centered balance (`D2`), and single-stroke CW twisting (`D3`, `7.5×` gentler contact force). |
| **Tier 3 · Cue-Bridged Cyclical Multi-Step Behavior** | Demo 06 `Solo D5`, Demo 04.3 `G2→G5R` | **Partially Solved** | `6/6` `v2.0` seeds self-organize `64.2` verified cyclical finger gaits (`37.7` multi-stroke screw completions) whenever continuous thread detents (`s[12]`) and depth (`s[13]`) bridge the loop; `4/6` execute pure zero-reset `2×` relays in `G2→G5R` *only after* extensive human curriculum scaffolding (`G4.5A/B/C`). |
| **Tier 4 · Unbridged 2+ Step Causal Turnarounds & Spontaneous Planning** | Demo 03 (`>75 px`), Demo 04.2 (no `G4.5`), Demo 06 `D4 L2` & `D6`, wild seasonal caching | **HARD WALL** | **`0/6`** on Demo 06 `D4 L2` (*open & unwind wrist past `-8°`, then immediately reverse into re-grip within a single unrewarded trial*); **`0/6`** spontaneous wild caching in Demo 03; `D6` (*pick up offset rod → seat → multi-stroke screw → recover `30%` slip*) never reached from `D1 → D6`. |

### 1.1 The Invariant Pattern of Resistance

Notice that Tier 4's failures are **not** five unrelated bugs—they are **one single structural boundary**:

- Whenever the physical world supplies a monotonically advancing observable gradient toward reward (olfactory plume, corridor centerline, continuous clockwise screw depth `s[13]`, or a human-placed `G4.5B` bridging snack outside the burrow), `MVP-Full v2.0` learns calmly and reliably.
- The moment a task requires **Phase A** (deliberately giving up contact, leaving a rewarding burrow, or moving *away* from immediate reward with **`0` caloric feedback**) purely to unlock **Phase B** seconds later, the organism stalls completely.

---

## 2. Architectural Autopsy: Why Tweaking `v2.0` Won't Budge the Wall (The "Decerebrate Cat" Ceiling)

Inspecting what [`organism/python/mvp_full.py`](../organism/python/mvp_full.py) actually computes on our most complex body (`Demo 06`, `PortConfig(M=7, K=14, P=7)`) makes the ceiling mathematically obvious:

| Component in `MVP-Full v2.0` (`Demo 06`) | Parameter Count | Functional Form | Structural Limitation |
| :--- | :---: | :--- | :--- |
| **`B1_ACT` / `B1_SENS` (`W_mot`, `W_sens`)** | `49 + 98 = 147` | Online 1-step linear RLS Jacobian | Predicts instantaneous $\Delta p, \Delta s$ over `16.7 ms` only; never rolled forward across seconds or phase transitions |
| **`B2` Value Critic (`w_val`)** | `50` (`14 + 36` pairs) | Single-layer linear sensory potential $V(s_{\text{fast}})$ | Zero hidden layers; cannot represent nonlinear latent phase conjunctions or multi-step future state values |
| **`THAL` Feature Expansion (`_r_proj`)** | `48` *frozen* ReLUs | Static random linear projection | Zero representation learning; feature geometry never adapts to the physics of tools, burrows, or object permanence |
| **`B1` Per-Mode MOSAIC (`G_m`)** | `38 × 7 × 46 = 12,236` | Per-mode linear zero-mean feedback gains | Outstanding `60 Hz` proportional reflex inside a single phase, but strictly reactive |
| **`B4` Striatal Policy (`W_d1`, `W_d2`)** | `2 × 38 × 185 = 14,060` | Linear 3-factor eligibility traces over `38` modes | Flat bandit auction; credit spreads only backward from *realized* caloric hits |
| **`B5` / `B5_LTM` Episodic Memory** | `120` SWR + `192` LTM | Retrospective winning-trajectory lookup | **Discards `0`-calorie trials completely**—cannot learn cause-and-effect from failed or exploratory episodes |
| **Total Learned Parameters** | **~`26,500` flat linear scalars** | **Zero hidden layers · Zero forward rollout** | **Purely subcortical / reactive—zero predictive world model** |

### 2.1 Biological Equivalence: We Built the Decerebrate Cat

In neurophysiology, a **decerebrate cat**—whose brainstem, cerebellum, basal ganglia, and spinal central pattern generators remain intact while the cerebral cortex is disconnected—can still stand, balance, adapt its gait to changing treadmill speeds, and walk smoothly in the physical present (Shik, Severin & Orlovskii, 1966; Grillner, 2006). It is deeply grounded in physical reality, yet it cannot solve an unrewarded two-step detour or plan how to retrieve a hidden object.

In [`full_organism_architecture.xml`](./full_organism_architecture.xml), we intentionally kept **`Block 6` (`B6_CORTEX` = `None`)** disabled throughout `v1.0 → v2.0` to discover how far the standalone `Blocks 0–5` survival chassis could carry an embodied organism. We now have a rigorous empirical answer:

> **`Blocks 0–5` successfully reproduce the decerebrate subcortical mammal**—smooth `60 Hz` continuous reflexes, online body self-calibration, endogenous metabolic stakes, sleep self-repair, and cue-bridged cyclical habits. Pushing harder on flat linear `B4` tweaks or post-hoc `B5 → B4` habit chunking ([Paper 16](../paper/Hierarchical_Skill_Chunking_Literature_Audit_and_Red_Team.md)) cannot cross the boundary into unbridged multi-step planning, because real animals crossed that boundary by adding **cortico-hippocampal predictive world models (`Block 6`)** atop the subcortical chassis.

---

## 3. How Modern RL Broke Through This Exact Wall (4 Genuine Weapons vs. 4 Quiet Crutches)

Reinforcement learning spent three decades (`1990s–2020s`) hitting this exact sparse-reward, multi-step credit wall. Separating the **genuine algorithmic discoveries** from the **hidden crutches standard RL relies on** shows precisely what we are missing—and what we must *not* copy.

### 3.1 Four Genuine Algorithmic Breakthroughs

| RL Breakthrough | Landmark Literature | Core Mechanism | Why It Directly Breaks Our Wall (`D4 L2`, `D6`, Wild Caching) |
| :--- | :--- | :--- | :--- |
| **1. Hindsight Experience Replay (HER)** | Andrychowicz et al. (2017 *NeurIPS*) | Stop throwing away `0`-reward trials! Retroactively relabel every reached terminal state $s_{\text{final}}$ as *"if my intended sub-goal had been $s_{\text{final}}$, this trajectory succeeded."* | Turns `0%`-reward sparse tasks (`D4 L2` unwind → regrip) into `100%`-dense self-supervised skill acquisition with **zero oracle reward shaping** and **zero `INV-05` reward hacking**. |
| **2. Latent Predictive World Models + Short-Horizon Imagination** | `DreamerV3` (Hafner et al., 2025 *Nature*); `TD-MPC2` (Hansen et al., 2024 *ICLR*) | Learn a compact nonlinear dynamics model $z_{t+1} = f_\theta(z_t, a_t)$ from **every raw interaction tick** (rewarded or not), then optimize `3–5` steps ahead in latent imagination (`TD-MPC2`) or dreamed rollouts (`DreamerV3`). | Learns physical cause-and-effect during `0`-calorie exploration (*"releasing fingers frees the wrist without turning the screw"*) and mentally discovers the `unwind → regrip` turnaround *before* seeing an external end-to-end reward. |
| **3. Reward-Free Reachability & Compositional Maps** | Successor Features (Barreto et al., 2017); Forward-Backward (`FB`) Representations (Touati & Ollivier, 2021, 2023 *ICLR*) | Separate learning *"how states connect under my body"* (self-supervised occupancy/reachability) from *"what currently yields calories."* | Enables zero-shot composition of separately mastered skills (`D4 L1` unwind + `D1` tripod grip) the instant contingencies shift—directly operationalizing Tolman's hippocampal cognitive map ([Paper 07](../paper/Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md)). |
| **4. Frontier-Anchored & Disagreement Exploration** | `Go-Explore` (Ecoffet et al., 2021 *Nature*); `Plan2Explore` (Sekar et al., 2020 *ICML*) | Archive rare boundary states, deliberately return to the frontier before exploring outward (`Go-Explore`), or maximize world-model ensemble disagreement (`Plan2Explore`) to seek unmodeled physics. | Solves detachment and exponential exploration collapse on multi-step sequences where local OU tremor or softmax noise keeps resetting back to familiar habits. |

### 3.2 Four Quiet Crutches Standard RL Uses (That We Refused to Cheat With)

Evaluating our own progress fairly requires remembering what most headline RL dexterous-manipulation demos quietly rely on:

1. **Massive Parallel Clones (`4,096+` GPU Environments):** Centuries of simulated lifetimes compressed into hours, versus our **single mortal organism** living continuously in one world.
2. **Dense Oracle Reward Shaping:** Hand-crafted per-tick formulas peeking directly inside physics state (`-dist(finger, rod) + 5 * delta_angle - 0.1 * slip`)—strictly forbidden under `INV-01` and `INV-05`.
3. **Human Teleoperation / Imitation Pretraining:** Bypassing multi-step discovery by cloning human demonstrations.
4. **Static Tasks & Frozen Deployment:** Standard deep RL actually **breaks** under lifelong non-stationary learning due to **Loss of Plasticity** (Dohare, Sutton et al., 2024 *Nature*)—precisely the failure mode our `B0B_SLEEP` `SHY` downscaling and `C1q/C3` microglial renewal ([Paper 14](../paper/Behavioral_Forensics_Negative_Feedback_Motor_Hygiene.md)) were built to solve!

---

## 4. Distance Estimate, Hardware Realities, and the "Grounding Glue" Thesis

### 4.1 Small Adjustment or Big Leap?

- **Small adjustment to `v2.0`? No.** Tuning dwell curves, IOR penalties, linear `V`, or adding open-loop `B5 → B4` chunks will yield incremental gains, not general multi-step manipulation or autonomous caching.
- **Frontier-scale compute needed? Also no.** Unlike megapixel video control (`200M`-parameter `DreamerV3`), our embodied worlds operate over compact `7–14`-dimensional sensor streams and `4–7` actuators. A compact **`32–64`-unit** continually plastic latent world model + hindsight goal policy + `3–5`-step covert planner (`Block 6`) is an **architectural leap**, not a datacenter-compute leap.
- **Naming the Quiet Browser-JS Constraint:** Requiring bit-exact, zero-dependency, `60 FPS` pure-JavaScript parity across `v1.0 → v2.0` kept our interactive demos transparent and reproducible, but silently steered every design choice toward flat linear tables. Decoupling **headless Python prototyping of `Block 6`** (proving first that it genuinely shatters `D4 L2`, `D6`, and wild caching) from later browser visualization removes an artificial architectural brake.

### 4.2 Analog / Neuromorphic Hardware & Local-Learning Alternatives to Classical Backprop

A long-term goal of this project is eventually translating a minimal continual-learning architecture onto **physical analog / neuromorphic hardware**—offloading as much fast dynamics as possible into **compliant body morphology** (`Paper 11`) while keeping the neural controller compact and physically realizable.

Skepticism about classical **backpropagation** in analog silicon is physically well-founded: standard backprop requires symmetric backward weights (*weight transport*) and global non-local error routing that map awkwardly onto analog circuits. Crucially, however, modern theoretical neuroscience and neuromorphic physics provide a direct bridge:

1. **Predictive Coding** (Rao & Ballard, 1999 *Nat. Neurosci.*; Whittington & Bogacz, 2017 *Neural Comput.*; Millidge et al., 2022): Hierarchical recurrent circuits minimize local prediction errors via continuous analog RC-like voltage relaxation and **strictly local Hebbian weight updates**, mathematically approximating backpropagation across deep nonlinear hierarchies without global error transport!
2. **Equilibrium Propagation** (`EqProp` — Scellier & Bengio, 2017 *Front. Comput. Neurosci.*): Any physical dissipative/energy-based analog circuit (resistor/memristor/oscillator network) nudged gently toward a target boundary computes exact multi-layer gradients purely from the **local difference between free and nudged steady states**—already demonstrated experimentally in physical analog electrical networks.

**Strategic implication:** We do **not** have to stay locked inside flat linear models out of fear of backprop, nor abandon analog hardware. Prototyping **Block 6** cleanly in simulation first (even with lightweight local autodiff or Predictive Coding layers to falsify the *algorithmic* jump quickly) validates the exact information flow and `Blocks 0–5 ↔ Block 6` interface—after which Predictive Coding or Equilibrium Propagation provides a principled path onto analog neuromorphic silicon.

### 4.3 The "Grounding Glue" Thesis: Seating Spatial Intelligence in the Present

This clarifies why our project sits in a genuinely distinct niche from mainstream robotics:

- **Mainstream Robotics & Foundation AI (Top-Down, Disembodied):** Builds powerful high-level semantic/spatial models (LLMs, VLMs, VLAs, LBMs) operating at `2–10 Hz` with **no decerebrate cat underneath**—no endogenous survival stakes, no continuous `60 Hz` self-calibrating body schema, no autonomic strain/immune protection, and no lifelong plasticity renewal. When physical reality drifts or slips, disembodied models detach from the present.
- **Classical ALife & Subcortical Control (`MVP-Full Blocks 0–5`, Bottom-Up):** Builds the **decerebrate cat**—real-time multimodal grounding, compliant reflexes, homeostatic urgency, and online body calibration seated firmly in the physical present—but lacks multi-step counterfactual spatial modeling.
- **The Missing "Grounding Glue" (`Blocks 0–5 ↔ Block 6` Bidirectional Interface):** True real-world spatial intelligence is neither the top-down model alone nor the bottom-up reflex chassis alone—it is the **real-time bidirectional coupling** that seats predictive spatial models (`Block 6`) inside a continuously self-calibrating, metabolically staked physical body (`Blocks 0–5`).

```mermaid
flowchart TD
  B6["BLOCK 6 · Compact Continually Plastic Cortico-Hippocampal World Model (z_t+1 = f(z_t, a_t) · Hindsight Goal Policy · 3-5 Step Covert Planning · Wake-on-Surprise)"]
  GLUE["THE GROUNDING GLUE · Bidirectional Real-Time Interface (THAL Latent State + Sub-Goal Setpoints + NE Surprise Wake-Up + Sleep Replay Consolidation)"]
  SUB["BLOCKS 0-5 · The 'Decerebrate Cat' Survival & Reflex Chassis (60 Hz B1 MOSAIC + W_mot + B4 Option Latch + B0A Metabolism + B0B Immune/Sleep Hygiene)"]
  BODY["Compliant Physical Morphology (Series-Elastic Tendons, Sensors & Actuators Seated in the Present)"]

  B6 -->|"Latent Sub-Goals & Counterfactual Mode Biases (2-10 Hz)"| GLUE
  GLUE -->|"Target Modes & Goal-Conditioned Biases"| SUB
  SUB -->|"Continuous 60 Hz Compliant Actuation u_t"| BODY
  BODY -->|"Raw Multimodal Proprioception, Contact, Energy & Pain"| SUB
  SUB -->|"Grounded State Summaries, NE Surprise, Verified Credit & Sleep Replay"| GLUE
  GLUE -->|"Every-Tick Transitions (Including 0-Calorie Hindsight Episodes)"| B6

  style B6 fill:#1e1b4b,stroke:#a78bfa,color:#f8fafc
  style GLUE fill:#064e3b,stroke:#10b981,color:#f8fafc
  style SUB fill:#1e293b,stroke:#38bdf8,color:#f8fafc
  style BODY fill:#334155,stroke:#94a3b8,color:#f8fafc
```

---

## 5. Three Strategic Forks & Next Research Direction

With our current standing mapped cleanly, three explicit paths open from here:

| Fork | Description | Scope | Expected Ceiling |
| :--- | :--- | :---: | :--- |
| **Fork A · Activate `Block 6` (Recommended Leap)** | Keep `Blocks 0–5` untouched as the grounded subcortical chassis; design and headlessly benchmark a compact, embodiment-agnostic, continually plastic **`Block 6`** combining **(1)** nonlinear latent dynamics $z_{t+1}=f_\theta(z_t, u_t)$, **(2)** **Hindsight Experience Replay (HER)** so `0`-calorie trials train goal-reaching skills, and **(3)** **`TD-MPC2`-lite 3–5 step covert planning** triggered on surprise/stagnation—paired with `B0B_SLEEP` plasticity renewal (and an explicit future Predictive Coding / EqProp analog migration path). | Major architectural upgrade | Directly targets `Demo 06 D4 L2 → D6` and uncoached wild seasonal caching (`Demo 03 / 04.3`) |
| **Fork B · Pedagogy Control Diagnostic** | Run one fast headless experiment testing a fading sub-goal bridge on `Demo 06 D4 L2` with untouched `v2.0` (mirroring Astra's `G4.5B` in Demo 04.3) to measure cleanly how much of `D4 L2` is teaching vs. subcortical limit. | Small diagnostic (~1 script) | Isolates baseline before evaluating `Block 6`; does not solve spontaneous unbridged planning |
| **Fork C · Pragmatic Continual-Agent North Star** | Formally treat **`MVP-Full` (`Blocks 0–5` + `Block 6`)** as a non-dogmatic continual embodied agent framework: keep what works biologically (`INV-01/02/05`, endogenous stakes, `60 Hz` compliant `B1`, sleep hygiene, morphological offload), drop techniques that stall (pure linear reservoirs / ungrounded flat bandits), and build the minimal real-time **grounding glue** linking predictive spatial models to live bodies. | Strategic framing *(aligns directly with Fork A)* | Unifies biological grounding with genuine multi-step real-world competence |

**Bottom line:** Our work in `v1.0 → v2.0` was *not* a dead end—it solved the exact **half of real-world intelligence mainstream robotics ignores** (the grounded, self-calibrating, metabolically alive decerebrate chassis). Activating **`Block 6`** atop it is the clean, principled step to cross the multi-step wall.

---

## Primary References

- **Andrychowicz, M., Wolski, F., Ray, A., Schneider, J., Fong, R., Welinder, P., McGrew, B., Tobin, J., Abbeel, P., & Zaremba, W. (2017).** Hindsight experience replay. *Advances in Neural Information Processing Systems (NeurIPS)*, 30.
- **Barreto, A., Dabney, W., Munos, R., Hunt, J. J., Schaul, T., van Hasselt, H. P., & Silver, D. (2017).** Successor features for transfer in reinforcement learning. *Advances in Neural Information Processing Systems (NeurIPS)*, 30.
- **Dohare, S., Hernandez-Garcia, J. F., Lan, Q., Rahman, P., Mahmood, A. R., & Sutton, R. S. (2024).** Loss of plasticity in deep continual learning. *Nature*, 632(8026), 768–774.
- **Ecoffet, A., Huizinga, J., Lehman, J., Stanley, K. O., & Clune, J. (2021).** First return, then explore. *Nature*, 590(7847), 580–586.
- **Grillner, S. (2006).** Biological pattern generation: The cellular and computational logic of networks in motion. *Neuron*, 52(5), 751–766.
- **Hafner, D., Pasukonis, J., Ba, J., & Lillicrap, T. (2025).** Mastering diverse control tasks through world models (*DreamerV3*). *Nature*, 640, 647–653.
- **Hansen, N., Su, H., & Wang, X. (2024).** TD-MPC2: Scalable, robust world models for continuous control. *International Conference on Learning Representations (ICLR)*.
- **Millidge, B., Tschantz, A., & Buckley, C. L. (2022).** Predictive coding approximates backprop along arbitrary computation graphs. *Neural Computation*, 34(6), 1329–1368.
- **Rao, R. P. N., & Ballard, D. H. (1999).** Predictive coding in the visual cortex: A functional interpretation of some extra-classical receptive-field effects. *Nature Neuroscience*, 2(1), 79–87.
- **Scellier, B., & Bengio, Y. (2017).** Equilibrium propagation: Bridging the gap between energy-based models and backpropagation. *Frontiers in Computational Neuroscience*, 11, 24.
- **Sekar, R., Rybkin, O., Daniilidis, K., Abbeel, P., Hafner, D., & Pathak, D. (2020).** Planning to explore via self-supervised world models (*Plan2Explore*). *International Conference on Machine Learning (ICML)*.
- **Shik, M. L., Severin, F. V., & Orlovskii, G. N. (1966).** Control of walking and running by means of electrical stimulation of the mid-brain. *Biophysics*, 11(4), 756–765.
- **Touati, A., & Ollivier, Y. (2021).** Learning one representation to optimize all rewards. *Advances in Neural Information Processing Systems (NeurIPS)*, 34. *(See also Touati, Rapin & Ollivier, 2023 ICLR: Does zero-shot reinforcement learning exist?)*
- **Whittington, J. C. R., & Bogacz, R. (2017).** An approximation of the error backpropagation algorithm in a predictive coding network with local Hebbian synaptic plasticity. *Neural Computation*, 29(5), 1229–1262.
