# CorelliaLab · Full-Organism Continual Learning Architecture (`dexterity`)

> **Project Scope:** Originally started as an embodied manipulation and maze-navigation sandbox (`dexterity`), this repository has evolved into an open research workspace investigating **operational autopoiesis and continually plastic embodied agency**—the gap between *allopoietic* AI task machines (factory automation, frozen policies) and *autopoietic*, self-sustaining organisms that calibrate, defend, learn, and grow online across nine orders of magnitude in time (`1 ms → lifetime`).

### Quick Links (Live on GitHub Pages)
- **Interactive Demos (`MVP-Full` + Legacy):** https://corellialab.github.io/dexterity/demos/
- **Demo 01 — Blind Olfactory + 2-Wheel (`MVP-Full`):** https://corellialab.github.io/dexterity/demos/olfactory-2wheel/
- **Demo 02 — Foraging, Carrying & 2× Cache Maturation (`MVP-Full`):** https://corellialab.github.io/dexterity/demos/foraging-cache/
- **Interactive System Diagram (`MVP-Full`):** https://corellialab.github.io/dexterity/architecture/
- **Research Table of Contents & Monograph Reader (13 Papers):** https://corellialab.github.io/dexterity/research/
- **Black-Box Organism ↔ World Interface Spec:** [`./organism/INTERFACE.md`](./organism/INTERFACE.md) ([JSON Schema](./organism/interface_schema.json))
- **Agent-Readable Architecture Spec (XML):** [`./architecture/full_organism_architecture.xml`](./architecture/full_organism_architecture.xml)
- **Architecture Design Note (Operational Autopoiesis):** [`./architecture/README.md`](./architecture/README.md)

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

## Research Corpus (13 Monographs & Papers · ~68,000 Words)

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

---

## Zero-Cheat Black-Box Simulation Stack (`MVP-Full` Demos)

To prevent accidental oracle leaks in either direction—and allow independent blind agents to author new test-bench worlds purely from a specification—our simulation stack enforces a hard three-layer separation:

1. **Self-Contained Organism Core ([`organism/python/mvp_full.py`](./organism/python/mvp_full.py) + [`organism/js/mvp_full.js`](./organism/js/mvp_full.js)):** Canonical zero-dependency Python implementation of `MVP-Full` (`Blocks 0A–5 + THAL`) plus an exact 1-to-1 ES Module JS port for GitHub Pages. Supports arbitrary `(M actuators, K sensors, P proprioceptors)` with zero world semantics.
2. **Black-Box World Interface ([`organism/INTERFACE.md`](./organism/INTERFACE.md) · [`interface_schema.json`](./organism/interface_schema.json)):** Worlds receive ONLY an opaque `BlackBoxAgent` proxy exposing `step(obs) -> { actuators }` (hiding `inspect()`). External visualizers may read vitals via a separate read-only `organism.inspect()` snapshot.
3. **Blind Test-Bench World 01 — Olfactory + 2-Wheel ([Live Demo](https://corellialab.github.io/dexterity/demos/olfactory-2wheel/) · [`worlds/olfactory_2wheel/`](./worlds/olfactory_2wheel/)):** Enclosed survival arena with bilateral olfactory gradients, real edible cheese, metabolic burn, wall pain, a `Day 0+` diurnal cycle (`150 s / day`), and a strictly world-side **2-Program Parental Logarithmic Curriculum** (completely hidden from the organism):
   - **Program 1 (Spatial Distance, `C0..C9`):** Logarithmic spawn distance (`30 → 430 px`) with `70%` C-grade mastery, Gaussian variance, `15%` easy curveballs, and `7%` stretch zingers.
   - **Program 2 (Temporal Scarcity, `C0..C9`, unlocks automatically after Program 1):** Logarithmic inter-food wait delay from `0 s` (immediate) up to **`3.0 simulated days` (`450 s`)** of empty-arena fasting, stress-testing `B0A` adipose reserves (`E_s`), gland-mass scarcity adaptation (`M_scarcity`), fasting conservation, `B0B` activity-dependent sleep maintenance, and Rescorla-Wagner cue-gated memory retention.
4. **Blind Test-Bench World 02 — Foraging, Carrying & 2× Cache Maturation ([Live Demo](https://corellialab.github.io/dexterity/demos/foraging-cache/) · [`worlds/foraging_cache/`](./worlds/foraging_cache/)):** Ecological iteration of World 01 running the **exact same unmodified `MVP-Full` organism** with `PortConfig(M=4, K=7, P=4)`:
   - **Explicit Grab / Drop / Eat (`M = 4`):** Only eating (`u_eat > +0.35`) delivers calories; grabbing (`u_grip > +0.35`) carries food with zero reward and a **`0.70×` movement speed scalar** strictly inside world physics; dropping (`u_grip < -0.35`) releases food at the snout with zero reward.
   - **`2×2` Protected Maturation Cache (`120 × 120 px`):** Wild food never spawns here; unheld food deposited here is shielded from scavengers and matures after **`1.0 simulated day` (`150 s`)** into **`2×` energy (`0.72`)**.
   - **Scavenger Disappearance (`0.5 simulated days` = `75 s`):** Unheld food outside the `2×2` zone holds full value for `0.5 days` before disappearing (narratively eaten by an unseen animal).

### Automated Verification Suites
```bash
python3 tests/verify_parity.py          # Demo 01 Python <-> JS parity (< 1e-9 across P1 + SWR + P2 wait)
python3 tests/verify_demo02.py          # Demo 02: all 6 ecological invariants + Python <-> JS parity (< 1e-9)
python3 tests/verify_blackbox_leak.py   # Static + runtime anti-cheat audit (0 organism/world leaks)
python3 tests/bench_olfactory_2wheel.py # 6-seed Parental Curriculum vs. Unstructured vs. Random A/B Exam
```

- **Cross-Language Parity & Invariants:** Demo 01 (`tests/verify_parity.py`) verified `max_abs_diff = 2.27e-13`; Demo 02 (`tests/verify_demo02.py`) verified all 6 ecological invariants (`0.70×` carry speed, zero-reward grab/drop, eat-only feeding, zero wild spawns in `2×2` zone, `0.5d` scavenger disappearance, `1.0d → 2×` unheld maturation) + `max_abs_diff = 1.26e-10`.
- **Anti-Cheat Audit (`tests/verify_blackbox_leak.py`):** `0` world references in `organism/`, `0` organism internal references in `worlds/`, arbitrary `(M, K, P)` verified.
- **6-Seed Blind A/B Benchmark (`300 s` training → `120 s` unseen Full-Arena Exam, seeds `101..606`) & Multi-Day P1→P2 Graduation:**
  - **MVP-Full + Parental Logarithmic Curriculum:** **`6/6`** seeds climb to `C5–C7` in `300 s` (`56.7%` recent training path efficiency), scoring **`10.50`** mean Full-Arena Exam captures @ **`60.0%`** efficiency (up to `83.1%`, **62×** unlearned Random control `0.17` @ `3.8%`). In continuous multi-day runs, organisms seamlessly transition from Program 1 into Program 2 and **graduate all 10 temporal scarcity classes through 3.0-day droughts** (e.g., Seed `202` graduates Day `108` @ `60%` recent eff, `103` sleep cycles; Seed `505` graduates Day `147` @ `56%` recent eff, `124` sleep cycles).
  - **MVP-Full + Unstructured Blank-Slate:** `25.8%` recent training efficiency, `8.33` mean Exam captures @ `41.0%` efficiency (`2/6` seeds fail completely at `0%` exam captures).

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
├── organism/                             # Self-contained Black-Box MVP-Full Model (ZERO world code)
│   ├── INTERFACE.md                      # Black-Box World <-> Organism Contract for blind agents
│   ├── interface_schema.json             # Machine-readable JSON Schema (PortConfig, Observation, Action)
│   ├── python/                           # Canonical Python core (mvp_full.py, interface.py, prng.py)
│   └── js/                               # Exact 1-to-1 ES Module JS port (parity < 1e-9)
├── worlds/
│   ├── olfactory_2wheel/                 # Blind Test-Bench World 01 (Python + JS mirror + README)
│   └── foraging_cache/                   # Blind Test-Bench World 02: Grab/Drop/Eat + 2x2 Cache + 0.5d Decay
├── demos/
│   ├── index.html                        # Demos Hub tab (MVP-Full Architecture Demos + Legacy Prototypes)
│   ├── olfactory-2wheel/index.html       # Live 60 FPS Demo 01 UI + toggleable Read-Only Observer
│   └── foraging-cache/index.html         # Live 60 FPS Demo 02 UI (Grab/Drop/Eat, 2x2 Cache, 0.5d Decay)
├── tests/                                # verify_parity.py, verify_demo02.py, verify_blackbox_leak.py, bench_olfactory_2wheel.py
├── architecture/
│   ├── index.html                        # Interactive 8-circuit MVP-Full diagram + design note
│   ├── full_organism_architecture.xml    # Canonical machine-readable XML spec for AI agents
│   └── README.md                         # Standalone Operational Autopoiesis design note
├── research/                             # GitHub Pages Research TOC & interactive 13-paper reader
├── paper/                                # All 13 source Markdown monographs & papers
├── index.html, sim.js, verify.js         # Legacy Mouse-in-a-Maze prototype & benchmark
└── pinch_tpush/                          # Archived 2-finger pinch-and-carry prototype
```
