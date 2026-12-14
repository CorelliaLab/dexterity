# CorelliaLab · Full-Organism Continual Learning Architecture (`dexterity`)

> **Project Scope:** Originally started as an embodied manipulation and maze-navigation sandbox (`dexterity`), this repository has evolved into an open research workspace investigating **operational autopoiesis and continually plastic embodied agency**—the gap between *allopoietic* AI task machines (factory automation, frozen policies) and *autopoietic*, self-sustaining organisms that calibrate, defend, learn, and grow online across nine orders of magnitude in time (`1 ms → lifetime`).

### Quick Links (Live on GitHub Pages)
- **Overview & Narrated Walkthrough Videos (`2m 40s` Short Overview + `10m 30s` Full Deep Dive):** https://corellialab.github.io/dexterity/overview/ ([Short MP4](./media/dexterity_short.mp4) · [Full MP4](./media/dexterity_overview.mp4) · [Full Deep Dive Page](https://corellialab.github.io/dexterity/overview/?cut=full))
- **Interactive Demos (`MVP-Full` + Legacy):** https://corellialab.github.io/dexterity/demos/
- **Demo 01 — Blind Olfactory + 2-Wheel (`MVP-Full`):** https://corellialab.github.io/dexterity/demos/olfactory-2wheel/
- **Demo 02 — Foraging, Carrying & 2× Cache Maturation (`MVP-Full`):** https://corellialab.github.io/dexterity/demos/foraging-cache/
- **Demo 03 — Coached Caching & Accelerated Seasonal Ecology (`MVP-Full v3.1 / v3.0 / v2.0` + Paper 13 Arms):** https://corellialab.github.io/dexterity/demos/coached-caching/
- **Demo 04.4 — Convex Exponential Coaching & Unseen-Reward Patience Lab (`MVP-Full v3.2 / v3.1 / v3.0 / v2.0 / v1.2 / v1.1`, 7-Grade `G1–G6` + `0%` Chemotaxis Gate + `v4.3 / v4.2 No G4.5`):** https://corellialab.github.io/dexterity/demos/manipulation-lab/ ([CURRICULUM.md](./CURRICULUM.md))
- **Demo 05 — Primitive Precision & Motor Fluency Lab (`MVP-Full v3.2 / v3.1 / v3.0 / v2.0 / v1.2 / v1.1`, C1 Tightrope · C2 Circle · C3 Figure-8 · 4 Feedback Regimes):** https://corellialab.github.io/dexterity/demos/precision-lab/
- **Demo 06 — 2D/2.5D 3-Finger Manipulator & Screw-Turning Lab (`MVP-Full v3.2 / v3.1 / v3.0 / v2.0 / v1.2 / v1.1`, 7-DoF Hand + `±55°` Wrist Stop · `D1–D6`):** https://corellialab.github.io/dexterity/demos/tri-finger-rig/
- **Interactive 300-Day Behavioral & Skill Forensics Observatory (6 Tabs, `v1.1` Autopsy vs. `v1.2` Hygiene):** https://corellialab.github.io/dexterity/demos/forensics-observatory/
- **Interactive System Diagram (`MVP-Full v1.0 → v3.2`):** https://corellialab.github.io/dexterity/architecture/ ([Mathematical Implementation Diagram](./architecture/math.html) · https://corellialab.github.io/dexterity/architecture/math.html)
- **Research Table of Contents & Monograph Reader (17 Papers + 5 Design Notes):** https://corellialab.github.io/dexterity/research/
- **Black-Box Organism ↔ World Interface Spec:** [`./organism/INTERFACE.md`](./organism/INTERFACE.md) ([JSON Schema](./organism/interface_schema.json))
- **Coaching Curriculum Specification (Demos 01 → 04.4):** [`./CURRICULUM.md`](./CURRICULUM.md)
- **External Consultation 01 (GPT-6.3 Astra — Caching Curriculum & Memory):** [`./paper/Consultation_01_GPT63_Astra_Caching_Curriculum.md`](./paper/Consultation_01_GPT63_Astra_Caching_Curriculum.md)
- **Design Note 01 (Future Memory & Temporal Credit Horizons):** [`./architecture/FUTURE_MEMORY_NOTES.md`](./architecture/FUTURE_MEMORY_NOTES.md)
- **Design Note 02 (Emergent Motor Handedness & Bilateral Plasticity):** [`./architecture/EMERGENT_HANDEDNESS_NOTES.md`](./architecture/EMERGENT_HANDEDNESS_NOTES.md)
- **Design Note 03 (Progress Audit, the Decorticate Wall & Block 6 Horizon):** [`./architecture/ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md`](./architecture/ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md)
- **Design Note 04 (`v3.1` Sibling Branches — `60 Hz` `B1` Reflex Under `Block 6` vs. Caching Autopsy):** [`./architecture/BLOCK6_BRANCH_OUTCOMES_V31.md`](./architecture/BLOCK6_BRANCH_OUTCOMES_V31.md)
- **Design Note 05 (`Demo 04.4` Convex Exponential Curve + Unseen-Reward Wait Pad & `MVP-Full v3.2` `5-HT` Anticipation):** [`./architecture/DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md`](./architecture/DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md)
- **Agent-Readable Architecture Spec (XML):** [`./architecture/full_organism_architecture.xml`](./architecture/full_organism_architecture.xml)
- **Architecture Design Note (Operational Autopoiesis):** [`./architecture/README.md`](./architecture/README.md)

---

## Core Architecture: General `MVP-Full`

[`MVP-Full`](./architecture/README.md) is an embodiment-agnostic, zero-oracle blueprint for a continually plastic living organism (**7 core blocks + 1 optional asynchronous cortex**, wired into **8 color-coded functional circuits**). Blocks `0–5` form a complete, standalone survival and continual-learning chassis; Block `6` (compact cortico-hippocampal world model & continuous planner in `v3.0–v3.2`, or external semantic advisor) is strictly optional and removable (`INV-06`).

| Circuit | Blocks | Timescale | Core Function |
| :--- | :--- | :--- | :--- |
| **1. Fast Sensorimotor & Efference-Copy** | `WORLD`, `B1_ACT`, `B1_SENS` | `60–500 Hz` (ms) | Co-attached `1..M` effectors & `1..K` sensors run autonomous CPG rhythms, subtract ambient baselines (`CheR/CheB`), learn local kinematics online via RLS efference copy, and (`v2.0` / `v3.1–v3.2`) execute `60 Hz` continuous MOSAIC gain fields $G_{\text{eff}}(\psi_{\text{ref}})$ + Golgi Ib pain-recoil stabilization (+ cortical stillness gating in `v3.2`) |
| **2. Action Selection & 3-Factor Habit Loop** | `B1`, `THAL`, `B4`, `B2` | `1–15 Hz` (0.1–2 s) | Multi-scale working-memory traces (`v2.0`), sparse expansion into unlabeled skill modes (`#01..#N`), `D1/D2/STN` disinhibitory selection, U-shaped option latching + two-tier IOR retry (`v2.0`), `AC5` 3-factor eligibility traces, and zero-phase-lag $V(s_{\text{fast}})$ |
| **3. Homeostatic Drive, Pain & Anti-Reward** | `WORLD`, `B1`, `B2`, `B3` | Continuous (s–min) | Endogenous survival stakes `D(h)`, dynamic drive arbitration, instant `CBF` recoil reflexes, and signed homeostatic TD error (`VTA` vs. `LHb → RMTg`) |
| **4. 4-Rail Neuromodulatory Bus (Emotion)** | `B3` → all blocks | Continuous + slow meta-plasticity | Slowly plastic `S`, `Inv-U`, `U`, and `W` gain curves broadcasting global `DA`, `NE`, `ACh`, and `5-HT` scalars (`5-HT` directly gates `v3.2` `Block 6`'s long-horizon anticipation weight `β_5HT`) |
| **5. Long-Horizon Credit & Awake Replay** | `B4 ↔ B5` | s–days (`B5_LTM`) + `50 ms` bursts | Cheap silent trajectory tagging decoupled from permanent writes; `50 ms` awake reverse `SWR` bursts; (`v2.0`) 192-episode cross-day `B5_LTM` cosine recall with Nader–Pedreira reconsolidation extinction |
| **6. Endocrine, Digestive & Gland-Mass Memory** | `WORLD`, `B0A`, `B2`, `B3`, `B4`, `B1_ACT` | ms (Neuropods) → weeks → lifetime | Two-tier energy vault (`E_f`, `E_s`), anti-reward-hack physical absorption verification, non-synaptic gland masses (`M_stress`, `M_scarcity`), ultradian carriers, and rheostatic setpoints `h*` |
| **7. Immune Faults, Cardiac Strain & Sleep** | `WORLD`, `B0B_IMM`, `B0B_SLEEP`, `B2`, `B4`, `B5` | Beat-to-beat → hours (NREM/REM) | Self-vs.-non-self fault safe-mode, effort-strain interoception, `Process S` plasticity debt, NREM `SHY` + interleaved `B5_LTM` consolidation (`v2.0`), microglial `C1q/C3` pruning, and (`v3.0–v3.2`) `24×` `Block 6` replay + Dohare–Sutton dormant-neuron recycling |
| **8. Optional Async Cortex (Removable)** | `B6 ↔ THAL`, `B1_ACT`, `B0B` | `5.5 Hz` (`v3.0–v3.2`) + sleep | Opt-in `MVP-Full v3.0–v3.2` (`block6_cortex.py` & `block6_cortex.js`, `50k–79k` params in `v3.2`): linear-skip `TD(λ)` $V(x)$, 1-step twin $Q$, `8×` dynamics ensemble + `TD-MPC2` `H=2` lookahead, `Plan2Explore`, `GCSL/HER`, `600 s` windfall linker, (`v3.1`) smooth alliesthesia + `δ_ctx → B1`, and (`v3.2`) additive `5-HT` differential anticipation (`H_slow=108=19.4 s`, `Q_fast + β_5HT·Q_slow`, `19.4 s` matured SWR, striatal dwell clock) |

> **Current Status (`MVP-Full v3.2` & `Demo 04.4` Live on `main` & GitHub Pages — [Design Note 05](./architecture/DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md)):** Fixes two scientific flaws caught in `Demo 04.3`—replacing the inverted concave log curve with a **convex exponential curve** ($\beta = 2.2$) and replacing the scent-confounded Marshmallow Gate with an **un-cheatable Unseen-Reward Wait Pad** (`0` food inside before dwell, `18–28 s` compensatory empty ITIs, **`DumbChemotaxisAgent == 0/120 = 0.0%`**). **`MVP-Full v3.2`** (`version="3.2"`, Python ↔ JS parity **`6.97e-14`**, `0` leaks) extends `v3.1` with additive serotonin-gated differential anticipation (`Q_fast + β_5HT·Q_slow`, `19.4 s` Post-Outcome Matured SWR, 3-scale striatal dwell clock, cortical-stillness spinal gating), lifting 6-seed delayed gratification from **`10.0%` (`v3.1`, collapsing to `1/209 = 0.5%` on Days 27–32)** and **`12.5%` (`v2.0`)** to **`52.2%` per-seed mean (`134/271 = 49.4%`, `5/6 L3+`, `4/6 L4+` closer temptation, `s101 L5 8.0 s`, zero-shot `L6 12 s` Sated `4/20` vs. Hungry `0/11`)** while preserving `v3.1` (`6/6` `G1→G5` Demo 04.2 & `6/6 D4 · 5/6 D5 · 2/6 D6` Demo 06) bit-for-bit.

---

## Research Corpus (17 Monographs & Papers · ~95,000 Words)

All papers are readable in-browser with KaTeX math and interactive Mermaid diagrams on the **[Research Table of Contents](https://corellialab.github.io/dexterity/research/)**:

| # | Monograph / Paper | Focus |
| :---: | :--- | :--- |
| **01** | [`Beyond_Frozen_World_Models.md`](./paper/Beyond_Frozen_World_Models.md) | Diagnoses 5 structural gaps in frozen foundation models; proposes impedance-bounded memory and the 4-timescale nested homeostatic predictive graph |
| **02** | [`Systems_Biology_Active_Learning_Atlas.md`](./paper/Systems_Biology_Active_Learning_Atlas.md) | 72-technique cross-disciplinary pool, active-learner primitives vs. emergent emotions, 10-tier living ladder (Virus → Mammal), and 4-stage credit synthesis |
| **03** | [`Brain_Nuclei_System_Architecture_MVP.md`](./paper/Brain_Nuclei_System_Architecture_MVP.md) | 72 mammalian brain nuclei, 5 canonical circuits, grand-synthesis cross-reference, technique overlay, and the 6-block neural MVP ("Lamprey + Hippocampal-Lite") |
| **04** | [`Endocrine_Digestive_System_Architecture_MVP.md`](./paper/Endocrine_Digestive_System_Architecture_MVP.md) | 54 endocrine/digestive/metabolic organs & signals across 9 orders of magnitude in time, gland-mass memory, rheostatic setpoints, and Block `0A` (`MVP-E`) |
| **05** | [`Immune_Autonomic_Sleep_Architecture_MVP.md`](./paper/Immune_Autonomic_Sleep_Architecture_MVP.md) | 42 immune fault-detection, vagal cardiac-risk, microglial `C1q/C3` pruning, and NREM/REM sleep-consolidation mechanisms completing `MVP-Full` |
| **06** | [`Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md`](./paper/Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md) | Non-mutating audit of credit windows & event segmentation, behavioral accumulation/forgetting/vigor/composition, emergent Global Workspaces, 10 historical maps, and cross-disciplinary homologies |
| **07** | [`Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md`](./paper/Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md) | Audit of dissipative curiosity, clue isolation, model scaffolding, and long-horizon planning across the Artificial Life vs. Artificial Intelligence divide (Prigogine → EFE, `mapping_curiosity`, and 4 open bridges) |
| **08** | [`Metabolism_Homeostasis_and_Novelty_Seeking.md`](./paper/Metabolism_Homeostasis_and_Novelty_Seeking.md) | Animal-science survey of Pace-of-Life (POLS), Performance vs. Allocation energy-budget models, proactive/reactive coping styles, neophilia/neophobia, and the 4-subsystem biological architecture of agency |
| **09** | [`Cultivating_Curiosity.md`](./paper/Cultivating_Curiosity.md) | Cross-disciplinary framework from animal training (free shaping), education science (Goldilocks Effect, ZPD, Information-Gap), and neuroethology: 4-stage curriculum, diagnostic matrix, and the 85% Rule |
| **10** | [`Engineered_vs_Grown_Curiosity.md`](./paper/Engineered_vs_Grown_Curiosity.md) | Comparative survey across RL (Noisy TV, detachment/derailment, Learning Progress), control theory (Dual Control, Rohrs' counterexample, CBFs), and animal science (No Free Lunch, supernormal stimuli) |
| **11** | [`Architectures_of_Adaptation.md`](./paper/Architectures_of_Adaptation.md) | Hardcoded vs. data-trained curiosity workflows & active data flywheels, deployment regime crossover, the 2×2 epistemic matrix (morphological intelligence in unknown knowns), and biological co-maturation |
| **12** | [`Triad_System_Architecture_Prompt.md`](./paper/Triad_System_Architecture_Prompt.md) | Actionable 7-section system architecture prompt uniting Neocortex/Cerebellum, Brainstem/Limbic homeostasis, and Adaptive Morphology for extreme open-world autonomy |
| **13** | [`Coaching_Curricula_for_Autopoietic_Constructs.md`](./paper/Coaching_Curricula_for_Autopoietic_Constructs.md) | World-side coaching curriculum (Curriculum → Classes → Lessons): knee-stopped logarithmic schedules, anchored feed-tube scaffolding, nociception & LIMA ethics audit, bridging-treat caching with fading into accelerated seasons, and a 4-arm falsifiable benchmark |
| **14** | [`Behavioral_Forensics_Negative_Feedback_Motor_Hygiene.md`](./paper/Behavioral_Forensics_Negative_Feedback_Motor_Hygiene.md) | 300-day tick-level behavioral forensics autopsy (`13.5M` ticks), 4-arm Tightrope Corridor test (Montessori zero-pain vs. $P^+$ pain), Demo 05 Precision Lab, and `MVP-Full v1.2` motor & plasticity hygiene |
| **15** | [`Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md`](./paper/Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md) | `MVP-Full v2.0` (per-mode `60 Hz` `B1` MOSAIC reflexes, `THAL` multi-scale working memory + zero-phase-lag `V`, U-shaped `B4` option latching + two-tier IOR, and `B5_LTM` with Nader–Pedreira reconsolidation), Stage 2 benchmarks (`Demo 05` & `Demo 04.3`), and Stage 3 **7-DoF 3-Finger Manipulator & Screw-Turning Rig (`Demo 06`)** |
| **16** | [`Hierarchical_Skill_Chunking_Literature_Audit_and_Red_Team.md`](./paper/Hierarchical_Skill_Chunking_Literature_Audit_and_Red_Team.md) | Pre-implementation blueprint, animal/cognitive/clinical literature audit, and 7-point HRL red-team of `B5 → B4` hierarchical skill chunking (purification vs. 3 corruption regimes, doctors/musicians/chess expertise vs. microglial erasure, `D4 L2` Bootstrap Paradox, Jong et al. 2008, Mizes et al. 2024, and Go/No-Go gates) |
| **17** | [`Block6_Cortico_Hippocampal_Cortex_v3.md`](./paper/Block6_Cortico_Hippocampal_Cortex_v3.md) | **`MVP-Full v3.0` (`Block 6`, `36k–59k` params):** compact pure-NumPy cortico-hippocampal world model & continuous planner (`THAL` Weber–Fechner contrast, linear-skip `TD(λ)` $V$, 1-step twin $Q$, `TD-MPC2` `H=2` + `Plan2Explore`, `GCSL/HER`, `600 s` windfall linker, NREM Dohare–Sutton recycling) + 6-seed **Benchmark B** (`Demo 04.2 No G4.5`: `0/6 → 4/6` `G4`, `89×` `1×1` relays; `Demo 03`: `5/6` `P2L5`, `0/6` wild collapse) & 7-DoF `Demo 06` transfer audit |

### External Consultations & Architecture Design Notes
| Type | Document | Focus |
| :---: | :--- | :--- |
| **Consultation 01** | [`Consultation_01_GPT63_Astra_Caching_Curriculum.md`](./paper/Consultation_01_GPT63_Astra_Caching_Curriculum.md) | Verbatim external behavioral consultation by **GPT-6.3 Astra**: Grade 4.5 disengagement & moving drop rewards outside the burrow, multi-axis relaxation against `0.75²` compounding, controlled Experiments A–F, Grades 6–9, and leaky sensory traces |
| **Design Note 01** | [`FUTURE_MEMORY_NOTES.md`](./architecture/FUTURE_MEMORY_NOTES.md) | Memory & temporal credit-horizon roadmap (**operationalized in `MVP-Full v2.0` / Paper 15**): `THAL` traces + `B4` option latch + `B5_LTM` reconsolidation → future bidirectional Successor Maps (`v2.1/v3.0`) |
| **Design Note 02** | [`EMERGENT_HANDEDNESS_NOTES.md`](./architecture/EMERGENT_HANDEDNESS_NOTES.md) | Emergent spontaneous motor handedness in Demo 05 (`MVP-Full v2.0`): concave outer-rail bobsled vs. convex inner-rail K-turns, controlled ablations (`B4` 2-slot lock-in, Montessori subsidy, scalar `W_mot` freeze), biological lateralization (`0.88 Hz`), and future `v2.1` per-actuator `W_mot` hygiene |
| **Design Note 03** | [`ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md`](./architecture/ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md) | Progress audit (`Demos 01–06`), the "decerebrate cat" linear subcortical wall (`2+` unrewarded causal steps), RL's 4 genuine breakthroughs (`HER`, `DreamerV3`/`TD-MPC2`, `FB/SR`, `Go-Explore`) vs. 4 crutches, analog local learning (`Predictive Coding`/`EqProp`), and the `Block 6` grounding-glue horizon |
| **Design Note 04** | [`BLOCK6_BRANCH_OUTCOMES_V31.md`](./architecture/BLOCK6_BRANCH_OUTCOMES_V31.md) | Sibling `v3.1` branch outcomes off `MVP-Full v3.0`: Branch 1 (`60 Hz` `B1` spinal reflex + Golgi Ib under `5.5 Hz` `Block 6` — **`6/6` `G1→G5` on Demo 04.2** & **`6/6` `D4`, `5/6` `D5 (360°)`, `2/6` `D1→D6` on 7-DoF Demo 06**) vs. Branch 2 (wireheading-proof `K×K` Delayed-Payoff Schema Bank & 4-part Demo 03 caching ecology autopsy) |
| **Design Note 05** | [`DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md`](./architecture/DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md) | Fixes `v4.3`'s concave curriculum inversion & `G6` scent-stacking confound (`Demo 04.4` convex exponential `β=2.2` + un-cheatable Unseen-Reward Wait Pad, `DumbChemotaxisAgent == 0/120 = 0.0%`) + `MVP-Full v3.2` additive `5-HT` differential anticipation (`H_slow = 19.4 s`, matured SWR, striatal dwell clock, 6-seed `52.2%` vs. `10.0%` `v3.1` & frozen-weight Sated-vs.-Hungry probe) |
| **Curriculum Spec** | [`CURRICULUM.md`](./CURRICULUM.md) | Implementation-exact world-side coaching specification across Demos `01 → 04.4` (convex exponential curve, Unseen Wait Pad `G6`, Option B stereo port, Experiments A–F, anti-CPP lessons) |

---

## Zero-Cheat Black-Box Simulation Stack (`MVP-Full` Demos)

To prevent accidental oracle leaks in either direction—and allow independent blind agents to author new test-bench worlds purely from a specification—our simulation stack enforces a hard three-layer separation:

1. **Self-Contained Organism Core ([`organism/python/mvp_full.py`](./organism/python/mvp_full.py) + [`block6_cortex.py`](./organism/python/block6_cortex.py) & [`organism/js/mvp_full.js`](./organism/js/mvp_full.js) + [`block6_cortex.js`](./organism/js/block6_cortex.js)):** Canonical zero-dependency Python implementation of `MVP-Full` (`Blocks 0A–5 + THAL + opt-in Block 6`, `v1.0 → v3.2`) plus a bit-exact `Float64Array` ES Module JS port for GitHub Pages (`6.97e-14` parity on active 7-DoF `v3.2` `Block 6`). Supports arbitrary `(M actuators, K sensors, P proprioceptors)` with zero world semantics.
2. **Black-Box World Interface ([`organism/INTERFACE.md`](./organism/INTERFACE.md) · [`interface_schema.json`](./organism/interface_schema.json)):** Worlds receive ONLY an opaque `BlackBoxAgent` proxy exposing `step(obs) -> { actuators }` (hiding `inspect()`). External visualizers may read vitals via a separate read-only `organism.inspect()` snapshot.
3. **Blind Test-Bench World 01 — Olfactory + 2-Wheel ([Live Demo](https://corellialab.github.io/dexterity/demos/olfactory-2wheel/) · [`worlds/olfactory_2wheel/`](./worlds/olfactory_2wheel/)):** Enclosed survival arena with bilateral olfactory gradients, real edible cheese, metabolic burn, wall pain, a `Day 0+` diurnal cycle (`150 s / day`), and a strictly world-side **2-Program Parental Logarithmic Curriculum** (completely hidden from the organism):
   - **Program 1 (Spatial Distance, `C0..C9`):** Logarithmic spawn distance (`30 → 430 px`) with `70%` C-grade mastery, Gaussian variance, `15%` easy curveballs, and `7%` stretch zingers.
   - **Program 2 (Temporal Scarcity, `C0..C9`, unlocks automatically after Program 1):** Logarithmic inter-food wait delay from `0 s` (immediate) up to **`3.0 simulated days` (`450 s`)** of empty-arena fasting, stress-testing `B0A` adipose reserves (`E_s`), gland-mass scarcity adaptation (`M_scarcity`), fasting conservation, `B0B` activity-dependent sleep maintenance, and Rescorla-Wagner cue-gated memory retention.
4. **Blind Test-Bench World 02 — Foraging, Carrying & 2× Cache Maturation ([Live Demo](https://corellialab.github.io/dexterity/demos/foraging-cache/) · [`worlds/foraging_cache/`](./worlds/foraging_cache/)):** Ecological iteration of World 01 running the **exact same unmodified `MVP-Full` organism** with `PortConfig(M=4, K=7, P=4)`:
   - **Explicit Grab / Drop / Eat (`M = 4`):** Only eating (`u_eat > +0.35`) delivers calories; grabbing (`u_grip > +0.35`) carries food with zero reward and a **`0.70×` movement speed scalar** strictly inside world physics; dropping (`u_grip < -0.35`) releases food at the snout with zero reward.
   - **`2×2` Protected Maturation Cache (`120 × 120 px`):** Wild food never spawns here; unheld food deposited here is shielded from scavengers and matures after **`1.0 simulated day` (`150 s`)** into **`2×` energy (`0.72`)**.
   - **Scavenger Disappearance (`0.5 simulated days` = `75 s`):** Unheld food outside the `2×2` zone holds full value for `0.5 days` before disappearing (narratively eaten by an unseen animal).

5. **Blind Test-Bench World 03 — Coached Caching & Accelerated Seasonal Ecology ([Live Demo](https://corellialab.github.io/dexterity/demos/coached-caching/) · [`worlds/coached_caching/`](./worlds/coached_caching/)):** Implements the world-side coaching curriculum from [Paper 13 (`Coaching_Curricula_for_Autopoietic_Constructs.md`)](./paper/Coaching_Curricula_for_Autopoietic_Constructs.md) strictly behind `BlackBoxAgent(PortConfig(M=4, K=7, P=4))` with **LIMA zero-pain ethics** (`Observation.pain` reserved exclusively for physical wall collisions):
   - **Class 1 (Feeding & Olfactory Foraging):** **Anchored Feed Tube** antecedent (food cannot be lifted or scent-masked; cache pad closed) on a knee-stopped logarithmic distance curve (`30 → 318 px`, stopping slightly past the exact Kneedle knee $\tilde{x}^* = 0.330$ at $\tilde{x}_{\text{stop}} = 0.48$).
   - **Class 2 (Caching Mechanics):** Movable food (`0.70×` carry speed), in-place `1×1 → 2×2` burrow expansion, smooth burrow-edge carry distance (`20 → 164 px`), early fast maturation (`15 s → 150 s`), pickup crumbs (`0.06 → 0.00`), and deposit bridging treats (`0.22`) schedule-thinned **`100% → 100% → 75% → 50% → 25% → 0%`** (unlocking raw cheese + `0.5 d` scavenger by `L5`).
   - **Class 3 (Eat vs. Store) → Phase 4 (Accelerated Wild Seasons):** Strictly **`0` coaching treats** — Class 3 alternates multi-food bursts with mild gaps (`12 → 82 s`), graduating into repeating **`2.5 d` Summer** (abundant wild spawns + `0.5 d` scavenger) ↔ **`2.5 d` Winter** (zero wild spawns; self-cached `2×` food + `E_s` reserves sustain survival).
   - **Opt-In `MVP-Full v1.1` (Paper 13 §5.1):** Embodiment-agnostic `version="1.1"` opt-in (default strictly `"1.0"` so Demos 01 & 02 remain bit-identical) adds interoceptive `THAL` channels, co-activity-gated bilateral contrast, pairwise `P > 2` motor synergies + `B1_ACT` RLS windup guard, and a general pairwise conjunctive critic `V(s, s ⊗ s)`. Both `v1.1` and frozen `v1.0` are selectable live across all four Paper 13 ablation arms (`Arm D / C / A / B`).
6. **Blind Test-Bench World 04 — Convex Exponential Coaching & Unseen-Reward Patience Lab (`Demo 04.4`, [Live Demo](https://corellialab.github.io/dexterity/demos/manipulation-lab/) · [`worlds/manipulation_lab/`](./worlds/manipulation_lab/) · [`CURRICULUM.md`](./CURRICULUM.md)):** Extends `v4.3`'s 7-Grade Return Journey & `2×` Relay Lab with a strictly accelerating **convex exponential curve** (`β=2.2`: `30 → 50 → 81 → 129 → 204 → 320 px`) and an un-cheatable **Unseen-Reward Wait Pad (`G6`)** (`0` food inside before dwell, closer `1×` snack on `L4–L6`, `18–28 s` compensatory empty ITIs, **`DumbChemotaxisAgent == 0.0%`**), plus reorderable Sequencer and live **`v4.4 / v4.3 / v4.2 / v4.1 / v4.0`** + **`v3.2–v1.1`** switchers behind `BlackBoxAgent(PortConfig(M=4, K=7, P=4))`.
7. **Blind Test-Bench World 05 — Primitive Precision & Motor Fluency Lab (`Demo 05`, [Live Demo](https://corellialab.github.io/dexterity/demos/precision-lab/) · [`worlds/precision_lab/`](./worlds/precision_lab/)) & `MVP-Full v1.2` ([Paper 14](./paper/Behavioral_Forensics_Negative_Feedback_Motor_Hygiene.md) · [300-Day Forensics Observatory](https://corellialab.github.io/dexterity/demos/forensics-observatory/)):**
   - **Primitive Precision Arena (`PortConfig(M=2, K=4, P=2)`):** Fast zero-cheat diagnostic arena testing **C1 Tightrope Corridor** (`210 px`), **C2 Radius-$R$ Circle Orbit** (`R=115 px`), and **C3 Figure-8 Curvature Reversal** (`CCW ↔ CW`, `2× R=85 px`) across four toggleable world-side feedback regimes (`montessori` zero-pain fading rails, `open` $R^+$, `pain_p_plus` electrified rails, `limited_hold` Galbicka `P65` omission) with a live 2D anchor-drift & `v2.0` observer.
   - **Opt-In `MVP-Full v1.2` (Motor & Plasticity Hygiene, Paper 14 §6.2):** Keeping `v1.0` and `v1.1` 100% bit-for-bit untouched, `version="1.2"` adds four strictly embodiment-agnostic fixes: **(A)** cardinal anchor protection (`0.26`) + pairwise non-collapse diversity guard (`d_sep`), **(B)** `W_d2 <= 1.90` ceiling + `3.4×` faster overnight NREM `SHY` on `W_d2` vs. `W_d1`, **(C)** Todorov–Jordan progress-gated continuity (`dv > 0.002`), chronic stress-runaway cap, and $\sqrt{\ln 12 / \ln N}$ noise scaling, and **(D)** exponentially decayed recent-use chronic microglial pruning.
8. **Blind Test-Bench World 06 — 2D/2.5D 3-Finger Manipulator & Screw-Turning Lab (`Demo 06`, [Live Demo](https://corellialab.github.io/dexterity/demos/tri-finger-rig/) · [`worlds/tri_finger_rig/`](./worlds/tri_finger_rig/)) & `MVP-Full v2.0` ([Paper 15](./paper/Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md)):**
   - **7-DoF Dexterous Workcell (`PortConfig(M=7, K=14, P=7)`):** Three articulated 2-DoF series-elastic fingers (`F0` Thumb, `F1` Index, `F2` Middle) on a mechanically bounded rotating wrist (`±55°` hard stop), Hookean normal contact + Coulomb tangential torque, 2.5D threaded screw depth (`0 → 1`), achieved velocity + isometric-tension proprioceptors (well-conditioned `7×7` Jacobian), LIMA zero-pain coaching (`pain > 0` strictly on `F_n > 0.92` over-crush or hard wrist-stop slam), and a reorderable 6-grade curriculum (**`D1`** Tripod Contact → **`D2`** Floating Hold `75%→0%` → **`D3`** Single-Stroke CW Twist → **`D4`** Regrip & Wrist Reset → **`D5`** Cyclical Multi-Stroke Screwing `90°→360°` → **`D6`** Pick-Up, Seat & Slip Recovery).
   - **Opt-In `MVP-Full v2.0` (Continuous Reflexes + Option Latching + Long-Range Episodic Memory, Paper 15):** Keeping `v1.0`, `v1.1`, and `v1.2` 100% bit-for-bit untouched, `version="2.0"` adds four strictly embodiment-agnostic pillars: **(1)** `60 Hz` per-mode `B1` MOSAIC reflex gain fields $G_m(\psi_{\text{ref}})$ with score-normalized OU 3-factor learning inside a linear $O(P)$ mode bank (`12 / 18 / 24 / 38` modes); **(2)** multi-scale `THAL` working-memory traces (`2 s`, `10 s`, $\Delta_{\text{mem}}$, `3.5 s` mode recency) paired with a strictly zero-phase-lag critic $V(s_{\text{fast}})$; **(3)** maturity-gated U-shaped `B4` option latching + two-tier interrupt / IOR retry; and **(4)** 192-episode `B5_LTM` cosine recall with Nader–Pedreira labile reconsolidation extinction and 12-episode interleaved NREM sleep consolidation.

### Automated Verification Suites
```bash
python3 tests/verify_parity.py            # Demo 01 Python <-> JS parity (< 1e-9 across P1 + SWR + P2 wait)
python3 tests/verify_demo02.py            # Demo 02: all 6 ecological invariants + Python <-> JS parity (< 1e-9)
python3 tests/verify_demo03.py            # Demo 03: Paper 13 LIMA/coaching/season invariants + v1.1/v1.0 parity (< 1e-9)
python3 tests/verify_demo04.py            # Demo 04.4..04.0: Convex G1, Unseen Wait Pad G6 (0% Chemo), G4.5/G5R & parity (< 1e-9)
python3 tests/verify_demo05.py            # Demo 05: C1/C2/C3, all 4 feedback regimes, v1.1 & v1.2 parity (< 1e-9)
python3 tests/verify_v20.py               # MVP-Full v2.0: 4-pillar activity + Demo 05/04.3/7-DoF parity (< 1e-9)
python3 tests/verify_v30_block6.py        # MVP-Full v3.0 / v3.1 / v3.2 (Block 6): gradients, INV-02/06/07 & Py<->JS parity (< 1e-13)
python3 tests/verify_demo06.py            # Demo 06: gait impossibility, LIMA zero-pain, D1/D4/D5/D6 parity (< 1e-9)
python3 tests/verify_blackbox_leak.py     # Static + runtime anti-cheat audit (0 leaks across Worlds 01-06 & v1.0-v3.2)
python3 tests/bench_olfactory_2wheel.py   # 6-seed Demo 01 Parental Curriculum vs. Unstructured vs. Random A/B Exam
python3 tests/bench_coached_caching.py    # 6-seed Paper 13 §5.1 4-arm ablation benchmark (Arms D, C, A, B)
python3 tests/bench_manipulation_lab.py   # 6-seed Demo 04.3 vs 04.2/04.1/04.0 Return Journey & 2x Relay benchmark
```

- **Cross-Language Parity & Invariants:** Demo 01 (`verify_parity.py`) `2.27e-13`; Demo 02 (`verify_demo02.py`) `1.26e-10`; Demo 03 (`verify_demo03.py`) `1.56e-11`; Demo 04.4–04.0 (`verify_demo04.py`) `2.73e-12`; Demo 05 (`verify_demo05.py`) `1.32e-14`; `MVP-Full v2.0` (`verify_v20.py`) **`9.35e-12`**; Demo 06 7-DoF Rig (`verify_demo06.py`) **`2.90e-11`**; **`MVP-Full v3.0 / v3.1 / v3.2` (`verify_v30_block6.py`)** float64 gradients `1.70e-10` / `1.99e-11` + active 7-DoF Python ↔ JS parity **`2.99e-14` (`v3.0`) / `3.55e-15` (`v3.1`) / `6.97e-14` (`v3.2`)**.
- **Anti-Cheat Audit (`tests/verify_blackbox_leak.py`):** `0` world references in `organism/`, `0` organism internal references across Worlds `01–06`, arbitrary `(M, K, P)` including `(7, 14, 7)` verified across `v1.0`, `v1.1`, `v1.2`, `v2.0`, `v3.0`, `v3.1`, and `v3.2`.
- **6-Seed Blind A/B Benchmark (`300 s` training → `120 s` unseen Full-Arena Exam, seeds `101..606`) & Multi-Day P1→P2 Graduation:**
  - **MVP-Full + Parental Logarithmic Curriculum:** **`6/6`** seeds climb to `C5–C7` in `300 s` (`56.7%` recent training path efficiency), scoring **`10.50`** mean Full-Arena Exam captures @ **`60.0%`** efficiency (up to `83.1%`, **62×** unlearned Random control `0.17` @ `3.8%`). In continuous multi-day runs, organisms seamlessly transition from Program 1 into Program 2 and **graduate all 10 temporal scarcity classes through 3.0-day droughts** (e.g., Seed `202` graduates Day `108` @ `60%` recent eff, `103` sleep cycles; Seed `505` graduates Day `147` @ `56%` recent eff, `124` sleep cycles).
  - **MVP-Full + Unstructured Blank-Slate:** `25.8%` recent training efficiency, `8.33` mean Exam captures @ `41.0%` efficiency (`2/6` seeds fail completely at `0%` exam captures).
- **Demo 03 · Paper 13 §5.1 4-Arm Ablation Benchmark (`60 sim days`, seeds `101..606`, `tests/bench_coached_caching.py`):**
  - **Arm D (`v1.1` + Coached Knee-Stop):** **`6/6`** graduate Class 1 (Days `2–7`), **`5/6`** advance to `P2L2–L3` (`2×2` burrow, `75%→50%` thinned treats), averaging **`30.0`** deduplicated cache deposits (**`37.5×`** Wild Baseline; up to `36` deposits & `2` matured `2×` harvests on Seed `101`).
  - **Arm C (`v1.1` + Coached Full Asymptote):** **`6/6`** graduate Class 1 (Days `2–4`), averaging **`29.3`** deposits and **`3.7`** matured / **`2.5`** `2×` meals eaten (`6/6` seeds harvest `2×` meals), while lagging knee-stop on lesson advancement (`4/6` held at `P2L1`).
  - **Arm A (`v1.1` + Wild Seasons Only, 0 Coaching):** **`0.8`** mean deposits (`4/6` seeds `= 0`), **`0.0`** matured, **`0.0`** `2×` meals eaten (`2/6` starve in Winter) — confirming spontaneous uncoached caching does not emerge across the `1.0-day` maturation horizon.
  - **Arm B (`v1.0` Frozen + Coached Knee-Stop):** **`0/6`** graduate Class 1 (`P1L0–L3`, **`0.0`** deposits) — confirming Paper 13 §5.1's `v1.0` architectural ceiling under `K=7, M=4`.
  - **Candid Open Frontier (`P2L2–L3` Chaining Horizon):** While coaching unlocks reliable short-to-mid-range caching (`20–75 px`, `30×` over wild), `0/6` seeds fully graduate `P2L5 → Class 3 → Phase 4` within 60 days because carrying beyond `~75 px` requires `3–5` sequential `B4` dwell intervals without sampling a release chord mid-transit — empirically isolating **persistent working-memory / hierarchical option latches** as the next biological bridge beyond reactive `MVP-Full v1.1`.
- **Demo 04.3 vs. 04.2 / 04.1 / 04.0 · Return Journey & Multi-Axis `2×` Relay (`75 sim days`, seeds `101..606`, unmodified `MVP-Full v1.1`, `tests/bench_manipulation_lab.py`):**
  - **Experiments A–F Root-Cause Diagnostic:** Cloning `v4.2`-trained brains across controlled probes proved burrow linger was a **curriculum / `w_val` imbalance** (`w_val[burrow] >> w_val[item]`) + unrelaxed `+96 px` jump, **not** a working-memory ceiling (empty control `Exp F` lingered *longer* at `4.6–5.7 s` than post-delivery exits; relaxing distance to `+24 px` jumped deliveries `2.9×`, and paying outside restored `w_val[item]` `2.5×`).
  - **`v4.3` Manipulation & Relay Track (`G2 → G3 → G4 → G4.5 → G5R`, 75 d):** **`6/6` (100%)** graduate `G2`, `G3`, and `G4`; **`5/6`** complete **`75`** `G4.5C` bridge relays; **`4/6` (`Seeds 101, 202, 505, 606`) graduate `G4.5` (Days `48–62`) into `G5R`**, completing **`56` pure zero-reset, zero-outside-food `2×` relays (`38` at `2×2`, up to `G5R L3` @ `+88 px`)**, averaging **`58.2` `2×2` drops** (`3.5×` `v4.2`), with **`0/6` starved (`E_s = 0.70–1.00`, mean `0.86`)**.
  - **`v4.3` Full 7-Grade Track (`G1 → G6`, 75 d):** **`6/6`** graduate `G1–G2`, **`5/6`** graduate `G3`, **`4/6`** graduate `G4`, **`4/6`** complete **`56`** `G4.5C` bridge relays, and **`2/6` (`Seeds 202, 404`) graduate `G4.5` into `G5R`** (`18` pure `2×` relays, `10` at `2×2`, up to `G5R L3` @ `+88 px`, mean **`42.5` `2×2` drops** = `2.5×` `v4.2`, **`0/6` starved**, mean `E_s = 0.84`).
  - **`v4.2` Full 5-Grade Control (`No G4.5`, 75 d):** **`0/6`** graduate `G4` (`0` pure relays, mean `16.8` `2×2` drops), and **`2/6` seeds starve (`E_s = 0.02`)** stuck at `G4L4–L5`.
  - **`v4.3` Solo `G6` Marshmallow Gate (45 d):** Preserves **`6/6` (100%)** graduation in **Days `10–32`** (`67.6%` delayed: `67.9%` sated vs. `59.3%` hungry, `E_s = 1.00` on all 6 seeds).
- **Paper 14 · 300-Day Forensics & `MVP-Full v1.2` Motor Hygiene Head-to-Head (`Demo 05`, `Demo 04.3`, `Demo 01`):**
  - **4-Arm Corridor Test (`6` seeds × `25`d, untouched `v1.1`):** Electrified rails (`PAIN_P+`) degraded every metric (`59.0%` eff, `25.8%` stray); **Montessori zero-pain fading rails** cut straying in half (`10.9%`, `72.9%` eff, lowest `2.75 Hz` chatter, `‖W1‖ 1.32 > ‖W2‖ 0.85`).
  - **Demo 05 (`C1–C3` × `4` regimes, `6` seeds × `25`d):** `v1.2` cuts max prototype drift **`-55%` to `-92%`** and `NoiseFlip %` in all **`8/8`** pairs, activates genuine microglial pruning (`0.7–4.8` vs. `0.0`), and peaks at **`81.3%` eff / `8.3%` stray** (`C1 Open`), **`156.8` laps** (`C2 Montessori`), and **`0.3%` stray** (`C2 Open`).
  - **300-Day Longitudinal Proof (`Seed 202`, `2.7M` ticks/run):** On `Demo 04.3 Full`, `v1.2` reaches **`G5R L4 (1×1)`** with **`280` deliveries (`+45%`)**, **`83` pure relays (`+84%`, `23` at `1×1` = `5.8×`!)**, **`20.9` grabs/deliv (`-55%`)**, **`‖W1‖/‖W2‖ = 0.997 / 1.614`** (`0/32` at `2.40` cap vs. `32/32` in `v1.1`), pristine `Slot 9` (`drift = 0.044` vs. `1.038`), `+69%` straighter Day 300 carrying (`0.491` vs. `0.291`), and `7` organic REM synergy jumps. On `Demo 01`, `v1.2` lifts famine captures **`215` vs. `175` (`+23%`)**, `65.0%` eff, and `+19%` straighter Day 300 foraging (`0.856` vs. `0.720`) with zero spin-clone collapse.
- **Paper 15 · `MVP-Full v2.0` Head-to-Head Across Stage 2 (`Demo 05` & `Demo 04.3`) and Stage 3 (`Demo 06` 3-Finger Rig):**
  - **Demo 05 (`6` seeds × `25`d):** `v2.0` graduates **`36/36` (`100%`)** across all 6 non-punitive arms (`1.28–1.65 Hz`, `8.6–13.0%` NoiseFlip), setting new records of **`171.2` laps / `13.1 px` error** (`C2 Montessori`, `+25%` over `v1.1`) and **`114.7` loops** (`C3 Montessori`, `0` IOR). Under aversive `C1 Pain P+`, `pain_ior` (`5,072` retries) amplifies LIMA punishment suppression (`1/6` grads at `2.12 Hz` vs. `10.33 Hz` in `v1.2`).
  - **Demo 04.3 (`6` seeds × `75`d):** `v2.0` slashes switching **`2.2–2.3×`** (`1.96 Hz` on `G2–G5R`, `1.85 Hz` on `G1–G6` vs. `4.34–4.39 Hz` in `v1.1/v1.2`), cuts `NoiseFlip %` to `37.4–38.2%` (vs. `57–68%`), matches `4/6` `G4.5` graduation on `G2–G5R` (`s505`: `G5R L4`, `20` relays @ `35.9` g/d), and halves median grabs/deliv vs. `v1.2` on delivering `G1–G6` seeds (`45.6` vs. `93.4`).
  - **Demo 06 7-DoF 3-Finger Rig (`D1 → D6`, `6` seeds × `45`d):** `v2.0` graduates **`6/6` `D1`, `6/6` `D2` (`0%` free-floating hold!), `6/6` `D3` (CW twist)** and reaches **`6/6` `D4 L2`**, delivering **`349.5` passes (`+104%` vs. `v1.1`)**, **`229.2` clean `D4` disengagement resets (`4.7×` `v1.1`, `4.4×` `v1.2`)**, **`1,091` crush ticks (`7.5×` gentler than `v1.1`)**, and **`7.9%` NoiseFlip (`3.7×` lower)**.
  - **Demo 06 Direct Cyclical Screwing Proof (`Solo D5`, `6` seeds × `25`d, `90°→360°` past `±55°` wrist limit):** **`5/6` `v2.0` seeds** advance to `D5 L1 (140° / ≥2 gaits)` (`6/6` score `34–42` completions!), averaging **`37.7` full multi-stroke screw completions (`5.0×` `v1.1` `7.5`, `2.43×` `v1.2` `15.5`)**, **`64.2` verified cyclical finger-gait cycles (`4.5×` `v1.1` `14.3`, `2.54×` `v1.2` `25.3`)**, and **`31,523°` CW turn (`100%` max depth)** at `2.31 Hz`.
- **Paper 17 · `MVP-Full v3.0` (`Block 6`) Head-to-Head on Benchmark B (`6` seeds × `60`d, `v3.0` vs. `v2.0`):**
  - **Demo 04.2 (`No G4.5`, zero human bridge scaffolding):** `v3.0` breaks the `0/6` `G4` wall with **`6/6` `G3` (`27.2 d`)**, **`4/6` (`67%`) full `G4` graduation** (`s202` graduates full `G5` Marshmallow Gate on Day `27`), **`4.93×` more `2×2` deliveries (`197` vs. `40`)**, **`89×` more `1×1` continuous relays (`89` vs. `1`)**, and **`3.36×` cleaner grasp hygiene (`13.7` vs. `46.0` g/d)**.
  - **Demo 03 `coached_knee`:** `v3.0` breaks the `> 75 px` carry wall (`5/6` reach `P2L5` vs. `0/6` for `v2.0`, `100%` `P2L4+`, `2.04×` cleaner `15.9` g/d, `Es = 0.997`), while isolating the `150 s` `P2L5` instant-eat / discount horizon (`0/6` `C2`, `mat = 0`).
  - **Demo 03 `wild_baseline`:** **`0/6` energy collapse** across `12` Summer/Winter cycles (`+47%` captures `164.8` vs. `112.3`, `Es = 0.952` vs. `0.797`).

---

## Earlier Interactive Prototypes

Before expanding to the general embodiment-agnostic full-organism architecture, we built two concrete zero-oracle browser prototypes testing early principles (co-attached decentralized learning, nameless organic skill banks, and plastic nonlinear emotion curves):

### 1. Mouse-in-a-Maze Sandbox ([Live](https://corellialab.github.io/dexterity/) · [`index.html`](./index.html) · [`sim.js`](./sim.js) · [`verify.js`](./verify.js))
A 60 FPS zero-oracle simulation where three physically co-attached mini-learners (**Left Wheel**, **Right Wheel**, **Narrow-FOV Eye Gaze**) start with zero knowledge of differential drive or wall geometry, learn their own kinematics online, consolidate nameless motor-chord skills (`#01..#24`), and adapt plastic `S / Inv-U / U / W` neuromodulatory curves to solve a **Delayed-Gratification Wall Trap** (Stage 5).

Verify locally with zero dependencies (`node verify.js` runs 20 static zero-oracle leak checks + a 6-seed 4-scenario A/B benchmark):

| Scenario (`seeds 101..606`, 260s textbook + 160s Stage 5 Exam) | Pre-Exam Cheese (St.1–4) | Wall-Trap Solves (160s) | LTM Skills (of 24) | Learned `W-dip` |
| :--- | :---: | :---: | :---: | :---: |
| **A. Plastic `S/U/W` + 5-Stage Textbook** | `8.50` | **`1.67`** *(2.0× vs B)* | **`17.2`** | `0.83 @ 0.71` |
| **B. Fixed `S/U/W` + 5-Stage Textbook** *(A/B Control)* | `8.50` | `0.83` | `14.2` | `0.22 @ 0.78` *(Frozen)* |
| **C. Plastic `S/U/W` — Straight to Wall Trap** *(No Textbook)* | `2.50` *(St.5)* | `2.00` *(after 260s)* | `12.0` | `1.19 @ 0.66` |
| **D. Linear Drive Ablation + 5-Stage Textbook** | `8.17` | `0.33` | `4.7` | Linear |

### 2. 2-Finger Pinch-and-Carry Demo ([Live](https://corellialab.github.io/dexterity/pinch_tpush/) · [`./pinch_tpush/`](./pinch_tpush/))
Archived earlier 2-agent cooperative manipulation prototype featuring a shared Hand Bus, Trust Gate, and live conflict telemetry.

---

## Repository Layout

```text
├── CURRICULUM.md                         # Master Coaching Curriculum Specification (exact math + Demos 01 -> 04.3)
├── organism/                             # Self-contained Black-Box MVP-Full Model (v1.0–v3.0, ZERO world code)
│   ├── INTERFACE.md                      # Black-Box World <-> Organism Contract for blind agents
│   ├── interface_schema.json             # Machine-readable JSON Schema (PortConfig, Observation, Action)
│   ├── python/                           # Canonical Python core (mvp_full.py, block6_cortex.py, interface.py, prng.py)
│   └── js/                               # Exact 1-to-1 ES Module JS port for v1.0–v2.0 (parity < 1e-9)
├── worlds/
│   ├── olfactory_2wheel/                 # Blind Test-Bench World 01 (Python + JS mirror + README)
│   ├── foraging_cache/                   # Blind Test-Bench World 02: Grab/Drop/Eat + 2x2 Cache + 0.5d Decay
│   ├── coached_caching/                  # Blind Test-Bench World 03: Paper 13 3-Class Coaching -> Summer/Winter Seasons
│   ├── manipulation_lab/                 # Blind Test-Bench World 04: Demo 04.3 Return Journey & 2x Relay (+ v4.2/4.1/4.0)
│   ├── precision_lab/                    # Blind Test-Bench World 05: Demo 05 C1 Tightrope, C2 Circle, C3 Figure-8 (4 Regimes)
│   └── tri_finger_rig/                   # Blind Test-Bench World 06: Demo 06 7-DoF 3-Finger Manipulator & Screw-Turning Rig (D1-D6)
├── demos/
│   ├── index.html                        # Demos Hub tab (6 MVP-Full Architecture Demos + Forensics Observatory + Legacy)
│   ├── olfactory-2wheel/index.html       # Live 60 FPS Demo 01 UI + toggleable Read-Only Observer
│   ├── foraging-cache/index.html         # Live 60 FPS Demo 02 UI (Grab/Drop/Eat, 2x2 Cache, 0.5d Decay)
│   ├── coached-caching/index.html        # Live 60 FPS Demo 03 UI (Paper 13 Coaching, 4-Arm Ablation, Seasons)
│   ├── manipulation-lab/index.html       # Live 60 FPS Demo 04.3 UI (7-Grade Sequencer, v4.3-v4.0, v2.0/v1.2/v1.1 switcher)
│   ├── precision-lab/index.html          # Live 60 FPS Demo 05 UI (C1/C2/C3, 4 Ethical Regimes, v2.0/v1.2/v1.1, 2D Drift Map)
│   ├── tri-finger-rig/index.html         # Live 60 FPS Demo 06 UI (2D/2.5D 3-Finger Rig + Cutaway Screw, D1-D6, v2.0/v1.2/v1.1)
│   └── forensics-observatory/index.html  # Interactive 6-Tab 300-Day Behavioral & Skill Forensics Observatory (Paper 14)
├── tests/                                # verify_parity.py, verify_demo02..06.py, verify_v20.py, verify_v30_block6.py, verify_blackbox_leak.py, bench_*
├── architecture/
│   ├── index.html                        # Interactive 8-circuit MVP-Full diagram (v3.2..v1.0 + Conceptual/Math toggle)
│   ├── math.html                         # Interactive Mathematical System Diagram (exact mvp_full.py equations, v3.2..v1.0)
│   ├── FUTURE_MEMORY_NOTES.md            # Design Note 01: Memory & credit-horizon roadmap (v2.0 operationalized -> SR Maps)
│   ├── EMERGENT_HANDEDNESS_NOTES.md      # Design Note 02: Emergent motor handedness, rail subsidy & bilateral plasticity (v2.0)
│   ├── ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md # Design Note 03: Progress audit, decorticate wall, RL survey & Block 6 glue
│   ├── BLOCK6_BRANCH_OUTCOMES_V31.md     # Design Note 04: Sibling v3.1 branch outcomes (60 Hz B1 under B6 vs. caching autopsy)
│   ├── DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md # Design Note 05: Convex exponential curve, unseen Wait Pad & v3.2 5-HT anticipation
│   ├── full_organism_architecture.xml    # Canonical machine-readable XML spec for AI agents
│   └── README.md                         # Standalone Operational Autopoiesis design note
├── research/                             # GitHub Pages Research Workbench, Evolution Map & Reader (17 papers, consultations & 5 notes)
├── paper/                                # 17 source Markdown monographs + external consultations (Consultation 01)
├── overview/                             # Dedicated watch page with Short Overview (2m 40s) <-> Full Deep Dive (10m 30s) switcher
├── media/                                # Narrated walkthrough videos (dexterity_short.mp4, dexterity_overview.mp4, .vtt, posters)
├── tools/video/                          # Reproducible video capture, narration & PyAV render pipeline
├── index.html, sim.js, verify.js         # Legacy Mouse-in-a-Maze prototype & benchmark
└── pinch_tpush/                          # Archived 2-finger pinch-and-carry prototype
```
