# Dexterity — Mouse in a Maze (Co-Attached Mini-Learners & Nonlinear Emotion Curves)

**Live Demo:** https://corellialab.github.io/dexterity/  
**Research Table of Contents & Paper Reader:** https://corellialab.github.io/dexterity/research/  
**Interactive Full-Organism System Diagram (General MVP-Full):** https://corellialab.github.io/dexterity/architecture/  
**Agent-Readable Architecture Graph Spec (XML):** [`./architecture/full_organism_architecture.xml`](./architecture/full_organism_architecture.xml) (Live: https://corellialab.github.io/dexterity/architecture/full_organism_architecture.xml)  
**Archived 2-Finger Pinch-and-Carry Demo:** [`./pinch_tpush/`](./pinch_tpush/) (Live: https://corellialab.github.io/dexterity/pinch_tpush/)  
**Position & Architecture Paper (Draft v2.0):** [`./paper/Beyond_Frozen_World_Models.md`](./paper/Beyond_Frozen_World_Models.md)  
**Systems Biology & Active Learning Atlas:** [`./paper/Systems_Biology_Active_Learning_Atlas.md`](./paper/Systems_Biology_Active_Learning_Atlas.md)  
**Brain Nuclei System Architecture & MVP:** [`./paper/Brain_Nuclei_System_Architecture_MVP.md`](./paper/Brain_Nuclei_System_Architecture_MVP.md)  
**Endocrine & Digestive System Architecture & MVP:** [`./paper/Endocrine_Digestive_System_Architecture_MVP.md`](./paper/Endocrine_Digestive_System_Architecture_MVP.md)  
**Immune, Autonomic & Sleep Architecture & Full-Organism MVP:** [`./paper/Immune_Autonomic_Sleep_Architecture_MVP.md`](./paper/Immune_Autonomic_Sleep_Architecture_MVP.md)  
**Architectural Interrogation (Credit, Composition, Workspace & Precedents):** [`./paper/Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md`](./paper/Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md)  
**Dissipative Curiosity, Clue Scaffolding & Planning (ALife vs. AI Audit):** [`./paper/Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md`](./paper/Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md)

---

## Core Idea: Co-Attached Decentralized Control (The Starfish Principle)

Unlike an unconstrained multi-agent swarm, an embodied animal has **independent sensorimotor subsystems physically bound to one shared chassis** — left leg, right leg, and eyes can disagree, yet they share one body's motion, scent, and wall bumps.

In this 60 FPS zero-oracle browser simulation (`sim.js` + `index.html`), a mouse navigates progressively harder mazes using **3 independent co-attached mini-learners**:

1. **Left Wheel** (`uL ∈ [-1, +1]`) — starts with zero knowledge of differential drive (`gFwd = 0, gYaw = 0`) and learns online how its own torque moves and turns the shared chassis (`gFwd ≈ +1.30, gYaw ≈ -1.58`).
2. **Right Wheel** (`uR ∈ [-1, +1]`) — independently discovers the opposite turning sign (`gFwd ≈ +1.31, gYaw ≈ +1.58`).
3. **Narrow-FOV Eye Gaze** (`uEye ∈ [-1, +1]`, `±24°` 5-ray vision cone) — learns its own turret dynamics (`gGaze ≈ +2.76`) to scan corridors, spot openings, and fixate on cheese.

### Key Architectural Pillars
- **Zero-Oracle & Nameless-Skill Leak Guard (`verify.js`):** Audited automatically across 20 static checks — agent code has zero access to cheese coordinates, wall geometry, stage metadata, pre-wired differential drive signs, or hardcoded skill labels.
- **Slow Associative Learning (Non-0-Shot):** Rapidly learns `ScentNear` when close to cheese in Stage 1, then gradually acquires `ScentGrad` over increasing distances (Stages 2–4) and `WallBump` visual avoidance from directional bump feedback (`front / left / right / rear`).
- **Nameless Organic Skill Bank (`#01 .. #24`):** Successful 3-subsystem motor chords slowly consolidate across repetitions into Long-Term Memory (`LTM`), identified **solely by integer IDs** and rendered via visual motor glyphs (`uL`, `uR`, `uEye`).
- **Nonlinear S / Inv-U / U / W Emotion Curves + Live Plastic vs. Fixed A/B Test:**
  - **S-Curve (Urgency):** Hunger → cruise speed & persistence.
  - **Inverted-U (Focus):** Yerkes-Dodson precision vs. arousal.
  - **U-Curve (Eye Scan):** Wide gaze sweeps at *both* extremes (lost low scent *or* trapped high frustration).
  - **W-Curve (Approach / Delayed-Gratification Detour):** Starts with a gentle innate hesitation dip (`W-dip = 0.22 @ 0.78`) shared identically by **Arena A (Plastic)** and **Arena B (Fixed)**. In Stage 5 (**Delayed-Gratification Wall Trap** — cheese sits right across a thin wall with intense through-wall scent bleed), Plastic Arena A slowly deepens its W-valley through trap frustration and detour breakthroughs (`0.22 → 0.83 @ 0.71`), unlocking sustained detours *away* from the deceptive scent down the long corridor to loop around the wall.

---

## 6-Seed A/B Verification Benchmark (`node verify.js`)

Run locally with zero dependencies:
```bash
node verify.js
```

| Scenario (6 seeds: `101..606`, 260s textbook + 160s Stage 5 Wall-Trap Exam) | Pre-Exam Cheese (St.1–4) | Post-Textbook Wall-Trap Solves (160s) | LTM Skills (of 24) | Skill Recall | Learned `W-dip` | Learned Body Model (`L`, `R`, `Eye` from `0.0`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **A. Plastic S/U/W + 5-Stage Textbook** | `8.50` | **`1.67`** *(2.0× vs B)* | **`17.2`** | `21.1%` | `0.83 @ 0.71` *(Δ0.92)* | `L(+1.30,-1.58)` `R(+1.31,+1.58)` `E(+2.76)` |
| **B. Fixed S/U/W + 5-Stage Textbook** *(A/B Control)* | `8.50` | `0.83` | `14.2` | `17.8%` | `0.22 @ 0.78` *(Frozen)* | `L(+0.90,-1.66)` `R(+0.96,+1.66)` `E(+3.06)` |
| **C. Plastic S/U/W — Unstructured Straight to Wall Trap** *(No Textbook)* | `2.50` *(St.5)* | `2.00` *(after 260s St.5)* | `12.0` | `26.2%` | `1.19 @ 0.66` *(Δ1.50)* | `L(+1.22,-1.68)` `R(+1.20,+1.78)` `E(+2.92)` |
| **D. Linear Drive Ablation + 5-Stage Textbook** *(No W-Curve / No Habituation)* | `8.17` | `0.33` | `4.7` | `4.9%` | Linear | `L(+0.96,-2.34)` `R(+0.96,+2.14)` `E(+3.10)` |

### Key Takeaways from the A/B Test
1. **Plastic vs. Fixed S/U/W Curves (A vs. B):** Starting from the exact same initial curves and scoring identically on Stages 1–4 (`8.50` vs. `8.50` cheeses), Plastic Arena A carves its W-curve valley deeper through Stage 5 experience and achieves **2.0× more Delayed-Gratification Wall-Trap solves** (`1.67` vs. `0.83`) with more consolidated LTM skills (`17.2` vs. `14.2`).
2. **Practice-Problem Textbook vs. Unstructured (A vs. C):** Dropping a blank-slate mouse straight into the Stage 5 Wall Trap yields 3.4× fewer early cheeses (`2.50` vs. `8.50`), weaker `ScentNear` (`75%` vs. `96%`), fewer LTM skills (`12.0` vs. `17.2`), and 1.4× more wall bumps (`134.2` vs. `94.3`).
3. **Nonlinear W-Curve + Habituation vs. Linear Drive (A vs. D):** Linear Arena D masters Stages 1–4 cleanly (`8.17` cheeses) but collapses on the Delayed-Gratification Wall Trap (`0.33` solves, `4.7` LTM skills), confirming that non-monotonic valence + spatial habituation are essential for walking away from a deceptive local scent maximum.

---

## Repository Layout
- [`index.html`](./index.html) — Live 60 FPS interactive Mouse-in-a-Maze 2×2 / A-vs-B sandbox, live S/Inv-U/U/W curve canvases, 3-learner kinematics inspector, and nameless motor-glyph skill bank.
- [`sim.js`](./sim.js) — Physics, raycasting, dual-component scent field, 5-stage curriculum, and zero-oracle 3-subsystem mouse brain.
- [`verify.js`](./verify.js) — Zero-Oracle & Nameless-Skill Static Leak Guard + 6-seed 4-scenario A/B benchmark.
- [`research/`](./research/) — GitHub Pages Research Table of Contents (`research/index.html`) and interactive Markdown/KaTeX/Mermaid Monograph Reader (`research/reader.html`) indexing all 7 papers with deep section links.
- [`architecture/`](./architecture/) — GitHub Pages interactive, color-coded **Full-Organism Continual Learning Architecture (General MVP-Full)** system diagram (`architecture/index.html`) plus the canonical, machine-parseable XML specification for AI agents ([`architecture/full_organism_architecture.xml`](./architecture/full_organism_architecture.xml)).
- [`pinch_tpush/`](./pinch_tpush/) — Archived 2-agent pinch-and-carry T-push simulation (with Hand Bus, Trust Gate, and live fight telemetry).
- [`paper/Beyond_Frozen_World_Models.md`](./paper/Beyond_Frozen_World_Models.md) — Position & Architecture Paper (*Beyond Frozen World Models: A Multi-Timescale Homeostatic Architecture for Continually Plastic Embodied Agency*).
- [`paper/Systems_Biology_Active_Learning_Atlas.md`](./paper/Systems_Biology_Active_Learning_Atlas.md) — Companion Systems Biology & Active Learning Atlas (72-technique cross-disciplinary pool, 10-tier biological ladder from Virus to Mammal, and unified credit-assignment synthesis).
- [`paper/Brain_Nuclei_System_Architecture_MVP.md`](./paper/Brain_Nuclei_System_Architecture_MVP.md) — Companion Neuroscience System Atlas (72 brain nuclei, macro & canonical loop maps, evolutionary/technique overlays, and the distilled 6-Block Irreducible Active-Learning MVP).
- [`paper/Endocrine_Digestive_System_Architecture_MVP.md`](./paper/Endocrine_Digestive_System_Architecture_MVP.md) — Companion Endocrine, Digestive & Metabolic Architecture Monograph (54 organs/hormones across 9 orders of magnitude in time, gland-mass & rheostatic setpoint memory, and the unified Neuro-Endocrine-Metabolic MVP).
- [`paper/Immune_Autonomic_Sleep_Architecture_MVP.md`](./paper/Immune_Autonomic_Sleep_Architecture_MVP.md) — Capstone Immune, Autonomic & Circadian–Sleep Architecture Monograph (42 immune, glial, cardiac-respiratory & sleep mechanisms, `SHY`/microglial pruning, and the complete 7+1 Block Full-Organism MVP & build roadmap).
- [`paper/Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md`](./paper/Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md) — Architectural Interrogation & Audit of `MVP-Full` (4-tier credit assignment & event segmentation, behavioral accumulation/forgetting/vigor & resequencing vs. overlaying, emergent Global Workspaces & mid-sequence cancellation, 10 historical whole-system maps, and cross-disciplinary homologies).
- [`paper/Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md`](./paper/Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md) — Dissipative Curiosity, Clue Scaffolding & Long-Horizon Planning Audit across the Artificial Life (autopoietic organisms) vs. Artificial Intelligence (allopoietic task machines) divide, grounded in Prigogine, Expected Free Energy, `CorelliaLab/mapping_curiosity`, and four concrete architectural gaps.
