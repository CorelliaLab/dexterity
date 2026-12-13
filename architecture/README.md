# Full-Organism Continual Learning Architecture (`MVP-Full`)

- **Interactive Color-Coded Diagram:** https://corellialab.github.io/dexterity/architecture/ ([Math Diagram](./math.html))
- **Machine-Readable Architecture Spec (XML for AI Agents):** [`./full_organism_architecture.xml`](./full_organism_architecture.xml)
- **Research Corpus & Monograph Reader (16 Papers):** https://corellialab.github.io/dexterity/research/

---

## Design Note: Toward Operational Autopoiesis — A Self-Sustaining Chassis That Learns and Grows

Most frontier AI and robotics stacks—from factory arms to autonomous vehicles and frozen foundation-model policies—are *allopoietic* machines: engineered processes whose purpose, power, repair, and reward functions live outside the system. Biological animals sit on the opposite side of that divide. They are *autopoietic* systems (Maturana & Varela, 1980)—self-sustaining organizations whose primary mandate is maintaining their own viability far from equilibrium, with intelligence emerging in service of staying alive.

Building toward that gap in machines does not require wet chemistry or biological self-replication—even in biology, a sterile worker bee or non-reproducing adult animal is still fully autopoietic. What it requires is **operational autonomy** (Di Paolo, 2005; Froese & Ziemke, 2009): an embodied system whose control, energy, repair, and learning form a closed loop that defines its own stakes and expands its own capabilities without a human handler resetting tasks or assigning external rewards.

### What `MVP-Full` Already Achieves (The Survival Chassis)

1. **Endogenous Normativity (`B0A` + `B2`):** Value is not hand-labeled by an operator. "Good" and "bad" arise directly from keeping internal viability variables (fast fuel `E_f`, slow reserves `E_s`, pain, and physical integrity) inside survival bounds.
2. **Active Self-Calibration & Self-Defense (`B1` + `B0B_IMM`):** When the body wears down, shifts load, or takes damage, `B1` recalibrates motor-to-sensory kinematics online without an oracle while `B0B_IMM` enforces protective safe-mode before hardware fails catastrophically.
3. **Cognitive Self-Maintenance (`B0B_SLEEP`):** Standard neural networks saturate or freeze under continuous updates (Loss of Plasticity). By tracking synaptic update debt (`Process S`), sleeping, renormalizing weights (`SHY`), and recycling unused slots (`C1q/C3`), the system actively repairs and regenerates its own plastic learning substrate.
4. **Continuous Reflexes, Mode Latching & Episodic Memory (`MVP-Full v2.0`, Paper 15):** Extends the frozen `v1.0–v1.2` survival chassis with per-mode `60 Hz` continuous `B1` reflex gain fields (`G_m`), multi-scale `THAL` working-memory traces (`2 s / 10 s / mode recency`), event-segmented `B4` option latching + IOR retry, and a `192`-episode `B5_LTM` associative store with labile reconsolidation extinction and interleaved NREM consolidation—scaling linearly (`O(P)`) to a 7-DoF 3-finger manipulator rig.

### Three Ceilings Between Surviving and Growing

1. **The Comfortable Equilibrium Trap:** Surviving indefinitely is not yet growing. Once a purely homeostatic organism discovers a trivial, reliable energy loop, drive drops to zero and learning stalls. Breaking out requires pairing homeostasis with an explicit **Learning Progress** drive so boredom pushes the agent toward novel, learnable structure once safe—while filtering out irreducible white noise.
2. **Horizontal Churn vs. Vertical Scaffolding:** Bounded `B4` slot recycling prevents saturation, allowing old habits to be replaced indefinitely—but replacing skills is churn, not cumulative growth. Compounding capability over months or years requires turning mastered skills into reusable hierarchical building blocks and binding clues onto a **relational cognitive map** (`B5` / `B6`).
3. **Real vs. Simulated Stakes:** In software it is easy to roleplay autopoiesis with an arbitrary reward variable named `energy`. On a real self-sustaining machine, `B0A` power/thermal budgets and `B0B_IMM` actuator strain must remain hard-coupled to actual physical vulnerability—where failing to maintain itself genuinely degrades or shuts down the body.

### Summary

`MVP-Full` is an early autopoietic *chassis*—covering survival, online body calibration, slow ecological memory, sleep self-repair, and (in `v2.0`) continuous reflexes plus episodic memory. Turning a self-sustaining survivor into a self-sustaining grower is what the open epistemic, relational, and planning bridges target next.

---

## Files in This Directory

- [`index.html`](./index.html) — Interactive, embodiment-agnostic SVG diagram across **8 color-coded circuits**, **7 core blocks + 1 optional asynchronous cortex**, **4-version selector (`v2.0` Current / `v1.2` / `v1.1` / `v1.0`)**, synced **Conceptual ↔ Mathematics (Σ)** toggle, live block/circuit inspector, flow animation, zoom, and standalone SVG export.
- [`math.html`](./math.html) — Interactive Mathematical System Diagram showing the exact implemented `mvp_full.py` / `mvp_full.js` equations across **`v2.0` (Current), `v1.2`, `v1.1`, and `v1.0`**, with synced **Conceptual ↔ Mathematics (Σ)** toggle and verified tensor dimensions.
- [`full_organism_architecture.xml`](./full_organism_architecture.xml) — Canonical agent-readable XML specification encoding all 7 architectural invariants, 5 timescale layers, 12 blocks, 8 circuits, 38 typed edges, 6 execution phases, and companion paper links.
- [`FUTURE_MEMORY_NOTES.md`](./FUTURE_MEMORY_NOTES.md) — Design Note 01: Prospective memory & temporal credit-horizon roadmap (`v1.2` hygiene → **`v2.0` implemented in Paper 15** → future Successor / Relational cognitive maps).
- [`EMERGENT_HANDEDNESS_NOTES.md`](./EMERGENT_HANDEDNESS_NOTES.md) — Design Note 02: Emergent motor handedness, concave-rail symmetry breaking, causal ablations (`B4` 2-slot lock-in, Montessori subsidy, scalar `W_mot` freeze), and biological lateralization in `MVP-Full v2.0`.
- [`ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md`](./ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md) — Design Note 03: Progress audit across `Demos 01–06`, the "decerebrate cat" subcortical wall, RL multi-step breakthroughs vs. crutches, analog local learning (`Predictive Coding` / `EqProp`), and the `Block 6` grounding-glue horizon.
- [`README.md`](./README.md) — This agent- and human-readable design note.

### Deep-Dive Reading

- **Paper 06:** [Architectural Interrogation — Credit Windows, Composition, Workspace & Precedents](../paper/Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md)
- **Paper 07:** [Dissipative Curiosity, Clue Scaffolding & Long-Horizon Planning (ALife vs. AI Audit)](../paper/Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md)
- **Paper 14:** [Behavioral Forensics, Negative Feedback & Motor Hygiene (`MVP-Full v1.2`)](../paper/Behavioral_Forensics_Negative_Feedback_Motor_Hygiene.md)
- **Paper 15:** [Continuous Reflexes, Event-Segmented Mode Latching & Long-Range Episodic Memory (`MVP-Full v2.0`)](../paper/Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md)
- **Paper 16:** [Hierarchical Skill Chunking — Pre-Implementation Blueprint, Literature Audit & Adversarial Red-Team](../paper/Hierarchical_Skill_Chunking_Literature_Audit_and_Red_Team.md)
- **Full Research Table of Contents (16 Papers):** [`../research/`](../research/)
