# Full-Organism Continual Learning Architecture (`MVP-Full`)

- **Interactive Color-Coded Diagram:** https://corellialab.github.io/dexterity/architecture/ ([Math Diagram](./math.html))
- **Machine-Readable Architecture Spec (XML for AI Agents):** [`./full_organism_architecture.xml`](./full_organism_architecture.xml)
- **Research Corpus & Monograph Reader (17 Papers):** https://corellialab.github.io/dexterity/research/

---

## Design Note: Toward Operational Autopoiesis — A Self-Sustaining Chassis That Learns and Grows

Most frontier AI and robotics stacks—from factory arms to autonomous vehicles and frozen foundation-model policies—are *allopoietic* machines: engineered processes whose purpose, power, repair, and reward functions live outside the system. Biological animals sit on the opposite side of that divide. They are *autopoietic* systems (Maturana & Varela, 1980)—self-sustaining organizations whose primary mandate is maintaining their own viability far from equilibrium, with intelligence emerging in service of staying alive.

Building toward that gap in machines does not require wet chemistry or biological self-replication—even in biology, a sterile worker bee or non-reproducing adult animal is still fully autopoietic. What it requires is **operational autonomy** (Di Paolo, 2005; Froese & Ziemke, 2009): an embodied system whose control, energy, repair, and learning form a closed loop that defines its own stakes and expands its own capabilities without a human handler resetting tasks or assigning external rewards.

### What `MVP-Full` Already Achieves (The Survival Chassis)

1. **Endogenous Normativity (`B0A` + `B2`):** Value is not hand-labeled by an operator. "Good" and "bad" arise directly from keeping internal viability variables (fast fuel `E_f`, slow reserves `E_s`, pain, and physical integrity) inside survival bounds.
2. **Active Self-Calibration & Self-Defense (`B1` + `B0B_IMM`):** When the body wears down, shifts load, or takes damage, `B1` recalibrates motor-to-sensory kinematics online without an oracle while `B0B_IMM` enforces protective safe-mode before hardware fails catastrophically.
3. **Cognitive Self-Maintenance (`B0B_SLEEP`):** Standard neural networks saturate or freeze under continuous updates (Loss of Plasticity). By tracking synaptic update debt (`Process S`), sleeping, renormalizing weights (`SHY`), and recycling unused slots (`C1q/C3`), the system actively repairs and regenerates its own plastic learning substrate.
4. **Continuous Reflexes, Mode Latching & Episodic Memory (`MVP-Full v2.0`, Paper 15):** Extends the frozen `v1.0–v1.2` survival chassis with per-mode `60 Hz` continuous `B1` reflex gain fields (`G_m`), multi-scale `THAL` working-memory traces (`2 s / 10 s / mode recency`), event-segmented `B4` option latching + IOR retry, and a `192`-episode `B5_LTM` associative store with labile reconsolidation extinction and interleaved NREM consolidation—scaling linearly (`O(P)`) to a 7-DoF 3-finger manipulator rig.
5. **Optional Cortico-Hippocampal Cortex (`Block 6`, `MVP-Full v3.0 / v3.1`, Paper 17 & Design Note 04):** Adds a removable (`INV-06`), compact (`36k–59k` params) pure-NumPy world model and continuous planner atop the survival chassis, breaking the uncoached `2+`-step wall (`Demo 04.2 No G4.5`)—and in `v3.1`, layering `60 Hz` cortically-gated `B1` spinal reflexes underneath `5.5 Hz` `Block 6` achieves `6/6` full `G1→G5` graduation on Demo 04.2 AND `6/6` `D4` / `5/6` `D5 (360°)` / `2/6` full `D1→D6` graduation on the 7-DoF 3-Finger Rig (`Demo 06`).
6. **Serotonin-Gated Differential Anticipation (`MVP-Full v3.2`, Design Note 05):** Extends `v3.1` (`50k–79k` `Block 6` params) with a long-horizon differential critic (`H_slow = 108` steps = `19.4 s`) grounded on unsaturated caloric rate minus average rate (`r̄`), trained via `19.4 s` post-outcome matured SWR replay alongside a 3-scale striatal dwell clock (`τ ∈ {1.5, 5.0, 16.0} s`), additive serotonin-gated augmentation (`Q_eff = Q_fast + β_5HT · Q_slow`), and cortical-stillness spinal attenuation—solving un-cheatable unseen-reward delayed gratification (`Demo 04.4 G6`, `0%` chemotaxis falsification gate) with endogenous sated-vs.-hungry switching.
7. **Path 2 Analog-Compatible Local-Learning Cortex (`MVP-Full v4.0`, Design Note 06 & Demo 08):** Standalone zero-backprop `Block6AnalogCortex` (`block6_analog_cortex.py/.js`, leaving `v3.0–v3.2` untouched) replacing 100% of digital backpropagation across the entire organism (`Blocks 0–6`) via **Friston Precision-Weighted Predictive Coding (PCN)** with strictly local dendritic shunting capacitance, **Kolen–Pollack** zero-weight-transport local feedback, **per-synapse local homeostasis** (zero Adam), **Centered `±β` Equilibrium Propagation (EqProp)**, and a coupled local Actor–Critic input-pin junction—with live memristor write noise and `4–8` bit quantization controls.

### Three Ceilings Between Surviving and Growing

1. **The Comfortable Equilibrium Trap:** Surviving indefinitely is not yet growing. Once a purely homeostatic organism discovers a trivial, reliable energy loop, drive drops to zero and learning stalls. Breaking out requires pairing homeostasis with an explicit **Learning Progress** drive so boredom pushes the agent toward novel, learnable structure once safe—while filtering out irreducible white noise.
2. **Horizontal Churn vs. Vertical Scaffolding:** Bounded `B4` slot recycling prevents saturation, allowing old habits to be replaced indefinitely—but replacing skills is churn, not cumulative growth. Compounding capability over months or years requires turning mastered skills into reusable hierarchical building blocks and binding clues onto a **relational cognitive map** (`B5` / `B6`).
3. **Real vs. Simulated Stakes:** In software it is easy to roleplay autopoiesis with an arbitrary reward variable named `energy`. On a real self-sustaining machine, `B0A` power/thermal budgets and `B0B_IMM` actuator strain must remain hard-coupled to actual physical vulnerability—where failing to maintain itself genuinely degrades or shuts down the body.

### Summary

`MVP-Full` is an early autopoietic *chassis*—covering survival, online body calibration, slow ecological memory, sleep self-repair, continuous reflexes plus episodic memory (`v2.0`), an optional compact cortico-hippocampal cortex over a `60 Hz` spine (`v3.0/v3.1`), serotonin-modulated differential anticipation of unseen delayed rewards (`v3.2`), and now a 100% backprop-free analog-compatible local-learning cortex (`v4.0`). Turning a self-sustaining survivor into a self-sustaining grower on physical silicon is what our open epistemic, replay-free analog, and ecological bridges target next.

---

## Files in This Directory

- [`index.html`](./index.html) — Interactive, embodiment-agnostic SVG diagram across **8 color-coded circuits**, **7 core blocks + 1 optional asynchronous cortex**, **version selector (`v4.0` Path 2 Analog / `v3.2` / `v3.1` / `v3.0` / `v2.0` / `v1.2` / `v1.1` / `v1.0`)**, synced **Conceptual ↔ Mathematics (Σ)** toggle, live block/circuit inspector, flow animation, zoom, and standalone SVG export.
- [`math.html`](./math.html) — Interactive Mathematical System Diagram showing the exact implemented `mvp_full.py` + `block6_cortex.py` + `block6_analog_cortex.py` equations across **`v4.0` down to `v1.0`**, with synced **Conceptual ↔ Mathematics (Σ)** toggle and verified tensor dimensions.
- [`full_organism_architecture.xml`](./full_organism_architecture.xml) — Canonical agent-readable XML specification encoding all 7 architectural invariants, 5 timescale layers, 12 blocks, 8 circuits, 38 typed edges, 6 execution phases, and companion paper links.
- [`FUTURE_MEMORY_NOTES.md`](./FUTURE_MEMORY_NOTES.md) — Design Note 01: Prospective memory & temporal credit-horizon roadmap (`v1.2` hygiene → **`v2.0` implemented in Paper 15** → future Successor / Relational cognitive maps).
- [`EMERGENT_HANDEDNESS_NOTES.md`](./EMERGENT_HANDEDNESS_NOTES.md) — Design Note 02: Emergent motor handedness, concave-rail symmetry breaking, causal ablations (`B4` 2-slot lock-in, Montessori subsidy, scalar `W_mot` freeze), and biological lateralization in `MVP-Full v2.0`.
- [`ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md`](./ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md) — Design Note 03: Progress audit across `Demos 01–06`, the "decerebrate cat" subcortical wall, RL multi-step breakthroughs vs. crutches, analog local learning (`Predictive Coding` / `EqProp`), and the `Block 6` grounding-glue horizon.
- [`BLOCK6_BRANCH_OUTCOMES_V31.md`](./BLOCK6_BRANCH_OUTCOMES_V31.md) — Design Note 04: Sibling `v3.1` branch outcomes comparing Branch 1 (`60 Hz` cortically-gated `B1` spinal reflex under `5.5 Hz` `Block 6` — `6/6` Demo 04.2 `G1→G5` & `6/6` `D4` / `5/6` `D5` / `2/6` `D6` on 7-DoF Demo 06) vs. Branch 2 (wireheading-proof Hippocampal Delayed-Payoff Schema Bank & 4-part Demo 03 caching ecology autopsy).
- [`DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md`](./DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md) — Design Note 05: Scientific audit & fix of `v4.3`'s concave curriculum inversion and `G6` scent-stacking confound (`Demo 04.4` convex exponential curve `β=2.2` + un-cheatable Unseen-Reward Wait Pad with `0%` chemotaxis falsification gate) + `MVP-Full v3.2` additive serotonin-gated differential anticipation (`H_slow`, `19.4 s` matured SWR, striatal dwell clock, 6-seed head-to-head ledger & frozen-weight sated-vs.-hungry probe).
- [`ANALOG_LOCAL_LEARNING_CORTEX_V40.md`](./ANALOG_LOCAL_LEARNING_CORTEX_V40.md) — Design Note 06: Path 2 Analog-Compatible Local Learning (`MVP-Full v4.0` & `Demo 08`) — Friston Precision-Weighted PCN with dendritic shunting capacitance, Kolen–Pollack zero weight transport, per-synapse homeostasis (zero Adam), Centered `±β` EqProp, Stage 1 vs. Stage 2 benchmarks on `Demo 04.2 (No G4.5)`, and live silicon noise/quantization resilience.
- [`README.md`](./README.md) — This agent- and human-readable design note.

### Deep-Dive Reading

- **Paper 06:** [Architectural Interrogation — Credit Windows, Composition, Workspace & Precedents](../paper/Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md)
- **Paper 07:** [Dissipative Curiosity, Clue Scaffolding & Long-Horizon Planning (ALife vs. AI Audit)](../paper/Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md)
- **Paper 14:** [Behavioral Forensics, Negative Feedback & Motor Hygiene (`MVP-Full v1.2`)](../paper/Behavioral_Forensics_Negative_Feedback_Motor_Hygiene.md)
- **Paper 15:** [Continuous Reflexes, Event-Segmented Mode Latching & Long-Range Episodic Memory (`MVP-Full v2.0`)](../paper/Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md)
- **Paper 16:** [Hierarchical Skill Chunking — Pre-Implementation Blueprint, Literature Audit & Adversarial Red-Team](../paper/Hierarchical_Skill_Chunking_Literature_Audit_and_Red_Team.md)
- **Paper 17:** [Crossing the Decorticate Wall (`MVP-Full v3.0`) — Compact Cortico-Hippocampal World Model & Continuous Planner (`Block 6`)](../paper/Block6_Cortico_Hippocampal_Cortex_v3.md)
- **Full Research Table of Contents (17 Papers):** [`../research/`](../research/)
