# CorelliaLab · Full-Organism Continual Learning Architecture (`dexterity`)

> **Project Scope:** Originally started as an embodied manipulation and maze-navigation sandbox (`dexterity`), this repository has evolved into an open research workspace investigating **operational autopoiesis and continually plastic embodied agency**—the gap between *allopoietic* AI task machines (factory automation, frozen policies) and *autopoietic*, self-sustaining organisms that calibrate, defend, learn, and grow online across nine orders of magnitude in time (`1 ms → lifetime`).

### Quick Links (Live on GitHub Pages)
- **Interactive System Diagram (`MVP-Full`):** https://corellialab.github.io/dexterity/architecture/
- **Research Table of Contents & Monograph Reader (7 Papers):** https://corellialab.github.io/dexterity/research/
- **Agent-Readable Architecture Spec (XML):** [`./architecture/full_organism_architecture.xml`](./architecture/full_organism_architecture.xml) (Live: https://corellialab.github.io/dexterity/architecture/full_organism_architecture.xml)
- **Architecture Design Note (Operational Autopoiesis):** [`./architecture/README.md`](./architecture/README.md)
- **Earlier Mouse-in-a-Maze Browser Prototype:** https://corellialab.github.io/dexterity/

---

## Core Architecture: General `MVP-Full`

[`MVP-Full`](./architecture/README.md) is an embodiment-agnostic, zero-oracle blueprint for a continually plastic living organism (**7 core blocks + 1 optional asynchronous cortex**, wired into **8 color-coded functional circuits**). Blocks `0–5` form a complete, standalone survival and continual-learning chassis; Block `6` (frozen VLM / JEPA / LBM semantic advisor) is strictly optional and removable.

| Circuit | Blocks | Timescale | Core Function |
| :--- | :--- | :--- | :--- |
| **1. Fast Sensorimotor & Efference-Copy** | `WORLD`, `B1_ACT`, `B1_SENS` | `100–500 Hz` (ms) | Co-attached `1..M` effectors & `1..K` sensors run autonomous CPG rhythms, subtract ambient baselines (`CheR/CheB`), learn local kinematics online via RLS efference copy, and track latent sensory setpoints `g_i` |
| **2. Action Selection & 3-Factor Habit Loop** | `B1`, `THAL`, `B4`, `B2` | `5–15 Hz` (0.1–2 s) | Sparse expansion into unlabeled skill slots (`#01..#N`), `D1/D2/STN` disinhibitory selection, `AC5` anti-drift 3-factor eligibility traces, and value bootstrapping `V(z_t)` |
| **3. Homeostatic Drive, Pain & Anti-Reward** | `WORLD`, `B1`, `B2`, `B3` | Continuous (s–min) | Endogenous survival stakes `D(h)`, dynamic drive arbitration, instant `CBF` recoil reflexes, and signed homeostatic TD error (`VTA` vs. `LHb → RMTg`) |
| **4. 4-Rail Neuromodulatory Bus (Emotion)** | `B3` → all blocks | Continuous + slow meta-plasticity | Slowly plastic `S`, `Inv-U`, `U`, and `W` gain curves broadcasting global `DA`, `NE`, `ACh`, and `5-HT` scalars to align independent subsystems |
| **5. Long-Horizon Credit & Awake Replay** | `B4 ↔ B5` | s–10 min tags + `50 ms` bursts | Cheap silent trajectory tagging decoupled from permanent writes; `50 ms` awake reverse `SWR` burst replay upon verified `DA` breakthroughs |
| **6. Endocrine, Digestive & Gland-Mass Memory** | `WORLD`, `B0A`, `B2`, `B3`, `B4`, `B1_ACT` | ms (Neuropods) → weeks → lifetime | Two-tier energy vault (`E_f`, `E_s`), anti-reward-hack physical absorption verification, non-synaptic gland masses (`M_stress`, `M_scarcity`), ultradian carriers, and rheostatic setpoints `h*` |
| **7. Immune Faults, Cardiac Strain & Sleep** | `WORLD`, `B0B_IMM`, `B0B_SLEEP`, `B2`, `B4`, `B5` | Beat-to-beat → hours (NREM/REM) | Self-vs.-non-self fault safe-mode, effort-strain interoception, `Process S` plasticity debt, NREM `SHY` weight renormalization, microglial `C1q/C3` dead-slot recycling, and zero-`NE` REM recombination |
| **8. Optional Async Cortex (Removable)** | `B6 ↔ THAL`, `B4`, `B5` | `0.2–2 Hz` async + sleep | Wake-on-surprise semantic advisor and covert counterfactual simulator (compatible with JEPA / VLM / LBM priors) |

> **Current Status & Open Frontiers:** `MVP-Full` provides an autopoietic *survival chassis* (endogenous normativity, online self-calibration, slow ecological memory, and cognitive self-repair via sleep). Paper 07 honestly audits the four remaining bridges needed for open-ended self-growth: **(1)** Learning Progress clue-vs.-noise filtering, **(2)** factorized relational cognitive maps in `B5`, **(3)** bidirectional forward+reverse replay, and **(4)** future-need decoupling across the Bischof-Köhler barrier.

---

## Research Corpus (7 Monographs · ~53,000 Words)

All monographs are readable in-browser with KaTeX math and interactive Mermaid diagrams on the **[Research Table of Contents](https://corellialab.github.io/dexterity/research/)**:

| # | Monograph | Focus |
| :---: | :--- | :--- |
| **01** | [`Beyond_Frozen_World_Models.md`](./paper/Beyond_Frozen_World_Models.md) | Diagnoses 5 structural gaps in frozen foundation models; proposes impedance-bounded memory and the 4-timescale nested homeostatic predictive graph |
| **02** | [`Systems_Biology_Active_Learning_Atlas.md`](./paper/Systems_Biology_Active_Learning_Atlas.md) | 72-technique cross-disciplinary pool, active-learner primitives vs. emergent emotions, 10-tier living ladder (Virus → Mammal), and 4-stage credit synthesis |
| **03** | [`Brain_Nuclei_System_Architecture_MVP.md`](./paper/Brain_Nuclei_System_Architecture_MVP.md) | 72 mammalian brain nuclei, 5 canonical circuits, grand-synthesis cross-reference, technique overlay, and the 6-block neural MVP ("Lamprey + Hippocampal-Lite") |
| **04** | [`Endocrine_Digestive_System_Architecture_MVP.md`](./paper/Endocrine_Digestive_System_Architecture_MVP.md) | 54 endocrine/digestive/metabolic organs & signals across 9 orders of magnitude in time, gland-mass memory, rheostatic setpoints, and Block `0A` (`MVP-E`) |
| **05** | [`Immune_Autonomic_Sleep_Architecture_MVP.md`](./paper/Immune_Autonomic_Sleep_Architecture_MVP.md) | 42 immune fault-detection, vagal cardiac-risk, microglial `C1q/C3` pruning, and NREM/REM sleep-consolidation mechanisms completing `MVP-Full` |
| **06** | [`Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md`](./paper/Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md) | Non-mutating audit of credit windows & event segmentation, behavioral accumulation/forgetting/vigor/composition, emergent Global Workspaces, 10 historical maps, and cross-disciplinary homologies |
| **07** | [`Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md`](./paper/Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md) | Audit of dissipative curiosity, clue isolation, model scaffolding, and long-horizon planning across the Artificial Life vs. Artificial Intelligence divide (Prigogine → EFE, `mapping_curiosity`, and 4 open bridges) |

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
├── architecture/
│   ├── index.html                        # Interactive 8-circuit MVP-Full diagram + design note
│   ├── full_organism_architecture.xml    # Canonical machine-readable XML spec for AI agents
│   └── README.md                         # Standalone Operational Autopoiesis design note
├── research/
│   ├── index.html                        # GitHub Pages Research Table of Contents
│   ├── reader.html                       # In-browser Markdown + KaTeX + Mermaid monograph reader
│   ├── papers.js                         # 7-paper metadata & section-slug manifest
│   └── site.css                          # Shared editorial dark/light theme stylesheet
├── paper/                                # All 7 source Markdown monographs
├── index.html, sim.js, verify.js         # Earlier Mouse-in-a-Maze zero-oracle prototype & benchmark
└── pinch_tpush/                          # Archived 2-finger pinch-and-carry prototype
```
