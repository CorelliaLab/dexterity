// ============================================================================
// CorelliaLab / Dexterity — Shared Research Corpus Manifest & Site Utilities
// ============================================================================
window.DexteritySite = (function () {
  'use strict';

  const REPO_BLOB_BASE = 'https://github.com/CorelliaLab/dexterity/blob/main/paper/';
  const REPO_ROOT_BLOB = 'https://github.com/CorelliaLab/dexterity/blob/main/';

  function slugify(text) {
    return String(text || '')
      .replace(/[*_`]/g, '')
      .toLowerCase()
      .replace(/[^\w\s-]/g, '')
      .replace(/[\s_-]+/g, '-')
      .replace(/^-+|-+$/g, '');
  }

  const PAPERS = [
    {
      num: '01',
      slug: 'beyond-frozen-world-models',
      file: 'Beyond_Frozen_World_Models.md',
      shortTitle: '01 · Frozen World Models',
      pillar: 'Foundational Position & 4-Timescale Graph',
      title: 'Beyond Frozen World Models: Physical Substrates, Impedance-Bounded Memory, and Multi-Timescale Homeostatic Agency',
      summary: 'Diagnoses five structural gaps separating frozen-weight foundation models from living embodied agency, and proposes a 4-timescale nested homeostatic predictive graph grounded in physical reservoir computing, impedance-bounded memory, and falsifiable evaluation.',
      words: 5826,
      readMin: 26,
      tables: 2,
      diagrams: 3,
      highlights: ['5 Structural Gaps', 'Impedance-Bounded Memory', '4-Timescale Graph'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: '1. Introduction: The Frozen-Weight Mirage in Embodied AI', slug: '1-introduction-the-frozen-weight-mirage-in-embodied-ai' },
        { title: '2. Five Structural Gaps Between Live Foundation Models and Living Agency', slug: '2-five-structural-gaps-between-live-foundation-models-and-living-agency' },
        { title: '3. Behavior-First Survival in Chaotic Niches', slug: '3-behavior-first-survival-in-chaotic-niches' },
        { title: '4. PRC-Grounded Impedance-Bounded Memory & Dynamic Timescale Allocation', slug: '4-prc-grounded-impedance-bounded-memory-dynamic-timescale-allocation' },
        { title: '5. Architecture: The 4-Timescale Nested Homeostatic Predictive Graph', slug: '5-architecture-the-4-timescale-nested-homeostatic-predictive-graph' },
        { title: '6. Positioning Within the Counter-Mainstream Research Landscape', slug: '6-positioning-within-the-counter-mainstream-research-landscape' },
        { title: '7. Open Bottlenecks & Falsifiable Evaluation Protocol', slug: '7-open-bottlenecks-falsifiable-evaluation-protocol' },
        { title: '8. Conclusion', slug: '8-conclusion' },
        { title: 'References (Verifiable Primary Sources)', slug: 'references-verifiable-primary-sources' }
      ]
    },
    {
      num: '02',
      slug: 'systems-biology-atlas',
      file: 'Systems_Biology_Active_Learning_Atlas.md',
      shortTitle: '02 · Systems Biology Atlas',
      pillar: '72-Technique Pool & 10-Tier Living Ladder',
      title: 'From Ingredients to Living Recipes: A Systems Biology Atlas of Active Learning, Plasticity, and Credit Assignment',
      summary: 'Catalogs 72 techniques across cybernetics, enactivism, active inference, control theory, ML, modern AI, and robotics; distinguishes active-learner primitives from emergent emotions; maps a 10-tier biological ladder from Virus to Mammal; and synthesizes the 4-stage credit-assignment loop.',
      words: 11212,
      readMin: 51,
      tables: 11,
      diagrams: 5,
      highlights: ['72 Techniques', '10 Biological Tiers', '4-Stage Credit Loop'],
      sections: [
        { title: 'Part 1 — The Ingredient Pool (72 Techniques Across 7 Domains)', slug: 'part-1-the-ingredient-pool-72-techniques-across-7-domains' },
        { title: 'Part 2 — What an Active Learner Must Have (Primitives vs. Emergent Properties)', slug: 'part-2-what-an-active-learner-must-have-primitives-vs-emergent-properties' },
        { title: 'Part 3 — Systems Biology Platform: 10 Tiers of Living Agency', slug: 'part-3-systems-biology-platform-10-tiers-of-living-agency' },
        { title: 'Part 4 — Cross-Scale Trends, Fundamental Invariants & How Plasticity Assigns Credit', slug: 'part-4-cross-scale-trends-fundamental-invariants-how-plasticity-assigns-credit' },
        { title: 'Primary References (Verifiable Sources)', slug: 'primary-references-verifiable-sources' }
      ]
    },
    {
      num: '03',
      slug: 'brain-nuclei-mvp',
      file: 'Brain_Nuclei_System_Architecture_MVP.md',
      shortTitle: '03 · Brain Nuclei & Neural MVP',
      pillar: '72 Mammalian Nuclei & 6-Block Neural MVP',
      title: 'Brain Architecture as a Control & Learning System: Complete Nuclei Atlas, Macro Information-Flow Maps, Evolutionary Cross-Reference, and the Irreducible Active-Learning MVP',
      summary: 'Maps 72 major mammalian brain nuclei into 5 canonical closed-loop circuits, cross-references neuroanatomy against evolutionary grand syntheses and the 72 engineering techniques, and distills the 6-block neural active-learning MVP ("Lamprey + Hippocampal-Lite").',
      words: 9062,
      readMin: 41,
      tables: 13,
      diagrams: 8,
      highlights: ['72 Brain Nuclei', '5 Canonical Circuits', 'Blocks 1–6 Neural MVP'],
      sections: [
        { title: 'Why Neuroanatomy Feels Overwhelming—And the Key That Unlocks It', slug: 'why-neuroanatomy-feels-overwhelmingand-the-key-that-unlocks-it' },
        { title: 'Part 1 — Master Catalog of Major Brain Nuclei & Functional Hubs (72 Structures)', slug: 'part-1-master-catalog-of-major-brain-nuclei-functional-hubs-72-structures' },
        { title: 'Part 2 — Macro-Scale System Maps of the Brain (Information Flow)', slug: 'part-2-macro-scale-system-maps-of-the-brain-information-flow' },
        { title: 'Part 3 — Cross-Referencing with Systems Biology & Existing Grand-Synthesis Research', slug: 'part-3-cross-referencing-with-systems-biology-existing-grand-synthesis-research' },
        { title: 'Part 4 — Overlaying the 72 Engineering Techniques onto the Brain Graph', slug: 'part-4-overlaying-the-72-engineering-techniques-onto-the-brain-graph' },
        { title: 'Part 5 — The Irreducible Active-Learning MVP (The "Lamprey + Hippocampal-Lite" Recipe)', slug: 'part-5-the-irreducible-active-learning-mvp-the-lamprey-hippocampal-lite-recipe' },
        { title: 'Primary References (Verifiable Sources)', slug: 'primary-references-verifiable-sources' }
      ]
    },
    {
      num: '04',
      slug: 'endocrine-digestive-mvp',
      file: 'Endocrine_Digestive_System_Architecture_MVP.md',
      shortTitle: '04 · Endocrine & Metabolic Body',
      pillar: '54 Organs/Hormones & Block 0A Slow Memory',
      title: 'The Slow-Timescale Body Computer: Endocrine, Digestive, and Metabolic Architecture, Hormonal Memory & Setpoint Dynamics, and the Unified Neuro-Endocrine-Metabolic MVP',
      summary: 'Catalogs 54 endocrine, digestive, and metabolic structures spanning 9 orders of magnitude in time; tests four hypotheses on gland-mass memory, ultradian waves, starvation urgency, and rheostatic setpoint priors; and formalizes Block 0A.',
      words: 6254,
      readMin: 28,
      tables: 9,
      diagrams: 6,
      highlights: ['54 Organs & Hormones', 'Gland-Mass Memory', 'Rheostatic Setpoints'],
      sections: [
        { title: 'Why a Brain Alone Is Incomplete: The Missing 6 Orders of Magnitude of Time', slug: 'why-a-brain-alone-is-incomplete-the-missing-6-orders-of-magnitude-of-time' },
        { title: 'Part 1 — Master Catalog of Endocrine, Digestive & Metabolic Components (54 Core Structures & Signals)', slug: 'part-1-master-catalog-of-endocrine-digestive-metabolic-components-54-core-structures-signals' },
        { title: 'Part 2 — Macro-Scale System Maps of the Endocrine–Digestive–Brain Architecture', slug: 'part-2-macro-scale-system-maps-of-the-endocrinedigestivebrain-architecture' },
        { title: 'Part 3 — Testing Four Core Hypotheses Against Systems Endocrinology', slug: 'part-3-testing-four-core-hypotheses-against-systems-endocrinology' },
        { title: 'Part 4 — Evolutionary Cross-Reference & Engineering Technique Overlay', slug: 'part-4-evolutionary-cross-reference-engineering-technique-overlay' },
        { title: 'Part 5 — Upgrading the Irreducible Active-Learning MVP: The Complete Neuro-Endocrine-Metabolic Architecture (MVP-E)', slug: 'part-5-upgrading-the-irreducible-active-learning-mvp-the-complete-neuro-endocrine-metabolic-architecture-mvp-e' },
        { title: 'Primary References (Verifiable Sources)', slug: 'primary-references-verifiable-sources' }
      ]
    },
    {
      num: '05',
      slug: 'immune-autonomic-sleep-mvp',
      file: 'Immune_Autonomic_Sleep_Architecture_MVP.md',
      shortTitle: '05 · Immune, Autonomic & Sleep',
      pillar: '42 Maintenance Mechanisms & Full-Organism MVP',
      title: 'Self-Maintenance, Risk Sensing, and Offline Renewal: The Immune, Autonomic, and Circadian–Sleep Architecture — Completing the Full-Organism Active-Learning MVP',
      summary: 'Maps 42 immune fault-detection, microglial C1q/C3 pruning, vagal cardiac-risk interoception, and NREM/REM sleep-consolidation mechanisms to defeat lifelong Loss of Plasticity and complete the unified 7+1 Block Full-Organism Architecture (MVP-Full).',
      words: 5590,
      readMin: 25,
      tables: 7,
      diagrams: 6,
      highlights: ['42 Mechanisms', 'SHY & C1q Pruning', 'Complete MVP-Full'],
      sections: [
        { title: 'Why Plasticity Needs Garbage Collection, Integrity Defense, and Risk Telemetry', slug: 'why-plasticity-needs-garbage-collection-integrity-defense-and-risk-telemetry' },
        { title: 'Part 1 — Master Catalog of Immune, Autonomic & Sleep-Consolidation Components (42 Core Structures & Signals)', slug: 'part-1-master-catalog-of-immune-autonomic-sleep-consolidation-components-42-core-structures-signals' },
        { title: 'Part 2 — Macro-Scale System Maps & Canonical Maintenance Loops', slug: 'part-2-macro-scale-system-maps-canonical-maintenance-loops' },
        { title: 'Part 3 — Evolutionary Cross-Reference & Engineering Technique Overlay', slug: 'part-3-evolutionary-cross-reference-engineering-technique-overlay' },
        { title: 'Part 4 — Completing the Full Organism: The Master Unified Architecture (MVP-Full)', slug: 'part-4-completing-the-full-organism-the-master-unified-architecture-mvp-full' },
        { title: 'Part 5 — Where We Stand Now: The Complete 4-Paper Map & Implementation Roadmap', slug: 'part-5-where-we-stand-now-the-complete-4-paper-map-implementation-roadmap' },
        { title: 'Primary References (Verifiable Sources)', slug: 'primary-references-verifiable-sources' }
      ]
    },
    {
      num: '06',
      slug: 'architectural-interrogation',
      file: 'Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md',
      shortTitle: '06 · Architectural Audit & Precedents',
      pillar: 'Credit Windows, Composition, Workspace & Precedents',
      title: 'Interrogating the Full-Organism Architecture: Credit Assignment Windows, Behavioral Composition, Emergent Workspaces, Historical Precedents, and Cross-Disciplinary Homologies',
      summary: 'Non-mutating architectural audit of MVP-Full answering five foundational questions: 4-tier credit assignment & event-boundary recording windows, behavioral chunking/vigor/forgetting & resequencing vs. overlaying, emergent Global Workspaces & mid-sequence action cancellation, 10 historical whole-system maps, and homologies across systems biology, Beer\'s VSM, control theory, and OS engineering.',
      words: 7715,
      readMin: 35,
      tables: 6,
      diagrams: 4,
      highlights: ['Event Segmentation', 'Vigor & Superposition', 'Workspace & STN Cancel', '10 Historical Maps'],
      sections: [
        { title: 'Part 1 — Credit Assignment, Selective Memory, and Event Segmentation', slug: 'part-1-credit-assignment-selective-memory-and-event-segmentation' },
        { title: 'Part 2 — Behavioral Accumulation, Forgetting Horizons, Vigor, and Compositionality', slug: 'part-2-behavioral-accumulation-forgetting-horizons-vigor-and-compositionality' },
        { title: 'Part 3 — Could a Workspace Appear? Self-Monitoring and Mid-Sequence Cancellation', slug: 'part-3-could-a-workspace-appear-self-monitoring-and-mid-sequence-cancellation' },
        { title: 'Part 4 — Has Anyone Produced a System Map Like This Before?', slug: 'part-4-has-anyone-produced-a-system-map-like-this-before' },
        { title: 'Part 5 — Deep Homologies in Systems Biology and Other Disciplines', slug: 'part-5-deep-homologies-in-systems-biology-and-other-disciplines' },
        { title: 'Part 6 — Architectural Audit Summary: What Works Natively vs. Open Design Choices', slug: 'part-6-architectural-audit-summary-what-works-natively-vs-open-design-choices' },
        { title: 'Primary References (Verifiable Sources)', slug: 'primary-references-verifiable-sources' }
      ]
    },
    {
      num: '07',
      slug: 'curiosity-planning-alife-vs-ai',
      file: 'Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md',
      shortTitle: '07 · Curiosity, Planning & ALife vs. AI',
      pillar: 'Dissipative Curiosity, Clue Scaffolding & Planning Audit',
      title: 'Dissipative Curiosity, Clue Scaffolding, and Long-Horizon Planning: Auditing MVP-Full Across the Artificial Life vs. Artificial Intelligence Divide',
      summary: 'Candid audit of MVP-Full across the jagged divide between Artificial Life (autopoietic self-sustaining organisms) and Artificial Intelligence (allopoietic task machines). Grounded in Prigogine dissipative structures, Expected Free Energy, and CorelliaLab/mapping_curiosity, it traces native exploration and B0A rationing while surfacing four concrete gaps: Learning Progress clue-vs-noise filtering, TEM-style relational cognitive maps, bidirectional Mattar–Daw replay, and Bischof-Köhler future-need decoupling.',
      words: 7496,
      readMin: 34,
      tables: 5,
      diagrams: 4,
      highlights: ['ALife vs. AI Divide', 'Prigogine → EFE', 'mapping_curiosity', '4 Planning & Clue Gaps'],
      sections: [
        { title: 'Part 1 — The Jagged Divide: Artificial Life (Autopoietic Organisms) vs. Artificial Intelligence (Allopoietic Machines)', slug: 'part-1-the-jagged-divide-artificial-life-autopoietic-organisms-vs-artificial-intelligence-allopoietic-machines' },
        { title: "Part 2 — Thermodynamics of Curiosity: From Prigogine's Dissipative Structures to Expected Free Energy", slug: 'part-2-thermodynamics-of-curiosity-from-prigogines-dissipative-structures-to-expected-free-energy' },
        { title: 'Part 3 — The mapping_curiosity Benchmark: Isolating Clues from Noise and the gradient → map Chasm', slug: 'part-3-the-mappingcuriosity-benchmark-isolating-clues-from-noise-and-the-gradient-map-chasm' },
        { title: 'Part 4 — Planning as Long-Horizon Energy Optimization: From Foraging to Rationing, Caching, and "Farming"', slug: 'part-4-planning-as-long-horizon-energy-optimization-from-foraging-to-rationing-caching-and-farming' },
        { title: 'Part 5 — Cross-Field Comparison: MVP-Full vs. Frontier AI Labs, Active Inference, Developmental Robotics, and Neuroscience', slug: 'part-5-cross-field-comparison-mvp-full-vs-frontier-ai-labs-active-inference-developmental-robotics-and-neuroscience' },
        { title: 'Part 6 — Architectural Audit Synthesis: Four Minimal Bridges (Non-Mutating Diagnosis)', slug: 'part-6-architectural-audit-synthesis-four-minimal-bridges-non-mutating-diagnosis' },
        { title: 'Primary References (Verifiable Sources)', slug: 'primary-references-verifiable-sources' }
      ]
    },
    {
      num: '08',
      slug: 'metabolism-homeostasis-novelty-seeking',
      file: 'Metabolism_Homeostasis_and_Novelty_Seeking.md',
      shortTitle: '08 · Metabolism & Novelty',
      pillar: 'Pace-of-Life, Coping Styles & 4-Subsystem Agency',
      title: 'Metabolism, Homeostasis, and the Architecture of Novelty Seeking: A Literature Survey from Animal Science',
      summary: 'Surveys behavioral ecology, comparative ethology, and neuroethology to test whether high metabolic rate drives curiosity. Reconciles Pace-of-Life meta-analyses via Careau Performance vs. Allocation energy-budget models, distinguishes proactive/reactive tempo from neophilia/neophobia direction, and synthesizes a four-subsystem biological architecture of agency gated by a three-regime scarcity switch.',
      words: 1881,
      readMin: 9,
      tables: 2,
      diagrams: 0,
      highlights: ['Pace-of-Life (POLS)', 'Performance vs. Allocation', 'SEEKING & Scarcity Gate', '4-Subsystem Agency'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: '1. Introduction', slug: '1-introduction' },
        { title: '2. Metabolic Rate and Exploration: The Pace-of-Life Debate', slug: '2-metabolic-rate-and-exploration-the-pace-of-life-debate' },
        { title: '3. Tempo Versus Direction: Coping Styles and the Neophilia–Neophobia Axis', slug: '3-tempo-versus-direction-coping-styles-and-the-neophilianeophobia-axis' },
        { title: '4. Homeostasis, Neurobiology, and the Scarcity Gate', slug: '4-homeostasis-neurobiology-and-the-scarcity-gate' },
        { title: '5. Synthesis: A Four-Subsystem Biological Architecture of Agency', slug: '5-synthesis-a-four-subsystem-biological-architecture-of-agency' },
        { title: '6. Conclusion', slug: '6-conclusion' },
        { title: 'References', slug: 'references' }
      ]
    },
    {
      num: '09',
      slug: 'cultivating-curiosity',
      file: 'Cultivating_Curiosity.md',
      shortTitle: '09 · Cultivating Curiosity',
      pillar: 'Free Shaping, 85% Rule & Curiosity Diagnostics',
      title: 'Cultivating Curiosity: A Cross-Disciplinary Framework from Animal Training, Education Science, and Neuroethology',
      summary: 'Synthesizes operant animal training (free shaping and behavioral variability reinforcement), developmental psychology (Goldilocks Effect, ZPD, Information-Gap Theory), and Self-Determination Theory into a four-stage curiosity curriculum, an observable diagnostic matrix, and optimal challenge bounds around the 85% Rule—guarding against learned helplessness and compulsive impulsivity.',
      words: 1562,
      readMin: 7,
      tables: 1,
      diagrams: 0,
      highlights: ['Free Shaping', 'Goldilocks & ZPD', '85% Rule', 'Curiosity Diagnostics'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: '1. Introduction', slug: '1-introduction' },
        { title: '2. Cross-Disciplinary Convergence', slug: '2-cross-disciplinary-convergence' },
        { title: '3. Crafting a Curiosity-Building Program', slug: '3-crafting-a-curiosity-building-program' },
        { title: '4. Diagnostics: Tracking Curiosity vs. Overextension', slug: '4-diagnostics-tracking-curiosity-vs-overextension' },
        { title: '5. Calibration and Failure Modes: How Far to Push?', slug: '5-calibration-and-failure-modes-how-far-to-push' },
        { title: '6. Conclusion', slug: '6-conclusion' },
        { title: 'References', slug: 'references' }
      ]
    },
    {
      num: '10',
      slug: 'engineered-vs-grown-curiosity',
      file: 'Engineered_vs_Grown_Curiosity.md',
      shortTitle: '10 · Engineered vs. Grown',
      pillar: 'RL, Dual Control, Noisy TVs & Supernormal Stimuli',
      title: 'Engineered vs. Grown Curiosity: Local Minima, Destabilization, and the Limits of Universal Exploration Across Machine Learning, Control Theory, and Animal Science',
      summary: 'Cross-disciplinary survey comparing exploration across RL (Noisy TV traps, detachment/derailment, Learning Progress), adaptive control theory (Feldbaum Dual Control, Rohrs\' counterexample, CBF safe invariant sets), and animal science (No Free Lunch and supernormal stimuli)—dissolving the engineered-vs.-grown binary in favor of engineered safety and learning-progress scaffolds.',
      words: 1683,
      readMin: 8,
      tables: 1,
      diagrams: 0,
      highlights: ['Noisy TV & Learning Progress', 'Dual Control & Rohrs', 'CBF Safety Sets', 'Supernormal Stimuli'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: '1. Introduction', slug: '1-introduction' },
        { title: '2. Machine Learning: Intrinsic Motivation, Local Traps, and Learning Progress', slug: '2-machine-learning-intrinsic-motivation-local-traps-and-learning-progress' },
        { title: '3. Control Theory: Dual Control and the Stability–Excitation Paradox', slug: '3-control-theory-dual-control-and-the-stabilityexcitation-paradox' },
        { title: '4. Cross-Field Comparative Synthesis', slug: '4-cross-field-comparative-synthesis' },
        { title: '5. Scientific Pushback: Why "Growing Curiosity" Is Not a Free Pass', slug: '5-scientific-pushback-why-growing-curiosity-is-not-a-free-pass' },
        { title: '6. Conclusion', slug: '6-conclusion' },
        { title: 'References', slug: 'references' }
      ]
    },
    {
      num: '11',
      slug: 'architectures-of-adaptation',
      file: 'Architectures_of_Adaptation.md',
      shortTitle: '11 · Architectures of Adaptation',
      pillar: 'Curiosity Workflows, 2×2 Epistemic Matrix & Co-Maturation',
      title: 'Architectures of Adaptation: Designing Curiosity Policies, Epistemic Regimes, and Morphological Co-Maturation in Artificial and Biological Agents',
      summary: 'Contrasts hardcoded and data-trained curiosity workflows (including active data flywheels and contrastive noise coverage), evaluates deployment regimes where constructed agents and animals cross over, maps adaptive mechanisms onto the 2×2 epistemic matrix highlighting morphological intelligence in unknown knowns, and examines biological co-maturation as a built-in developmental curriculum.',
      words: 2557,
      readMin: 12,
      tables: 3,
      diagrams: 0,
      highlights: ['Hardcoded vs. Data-Trained', 'Active Data Flywheel', '2×2 Epistemic Matrix', 'Morphological Co-Maturation'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: '1. Introduction', slug: '1-introduction' },
        { title: '2. Engineering Curiosity: Hardcoded vs. Data-Trained Policies', slug: '2-engineering-curiosity-hardcoded-vs-data-trained-policies' },
        { title: '3. Deployment Regimes and the Biological–Artificial Crossover', slug: '3-deployment-regimes-and-the-biologicalartificial-crossover' },
        { title: '4. The 2×2 Epistemic Matrix and Morphological Intelligence', slug: '4-the-22-epistemic-matrix-and-morphological-intelligence' },
        { title: '5. Co-Maturation: Morphology as a Built-In Curriculum', slug: '5-co-maturation-morphology-as-a-built-in-curriculum' },
        { title: '6. Conclusion', slug: '6-conclusion' },
        { title: 'References', slug: 'references' }
      ]
    },
    {
      num: '12',
      slug: 'triad-system-architecture-prompt',
      file: 'Triad_System_Architecture_Prompt.md',
      shortTitle: '12 · Triadic Architecture Prompt',
      pillar: 'Triadic Synthetic Organism Specification Prompt',
      title: 'System Architecture Prompt: Designing a Triadic Synthetic Organism for Extreme Open-World Autonomy',
      summary: 'Actionable frontier-agent architecture prompt synthesizing the curiosity and adaptation series into a seven-section technical specification uniting three co-equal pillars: Neocortex & Cerebellum (world modeling & motor fluency), Brainstem & Limbic Core (interoceptive homeostasis, three-regime scarcity gate, and learning-progress curiosity), and Adaptive Morphology (embodied computation & staged childhood maturation).',
      words: 899,
      readMin: 4,
      tables: 0,
      diagrams: 0,
      highlights: ['Triadic Architecture', 'Extreme Open-World Autonomy', 'Self-Preservation Paradox', 'Validation Roadmap'],
      sections: [
        { title: 'Role & Objective', slug: 'role-objective' },
        { title: '1. High-Level System Topology & Data Flow', slug: '1-high-level-system-topology-data-flow' },
        { title: '2. The Brainstem & Limbic Core (Interoception, Homeostasis, and Curiosity)', slug: '2-the-brainstem-limbic-core-interoception-homeostasis-and-curiosity' },
        { title: '3. The Neocortex & Cerebellum (World Modeling & Motor Execution)', slug: '3-the-neocortex-cerebellum-world-modeling-motor-execution' },
        { title: '4. Adaptive Morphology & Staged Maturation ("Childhood")', slug: '4-adaptive-morphology-staged-maturation-childhood' },
        { title: '5. Addressing the Self-Preservation Paradox (Alignment & Safety)', slug: '5-addressing-the-self-preservation-paradox-alignment-safety' },
        { title: '6. Failure Mode Analysis & Stress Testing', slug: '6-failure-mode-analysis-stress-testing' },
        { title: '7. Validation Roadmap (Simulation to Deployment)', slug: '7-validation-roadmap-simulation-to-deployment' },
        { title: 'Output Constraints', slug: 'output-constraints' }
      ]
    },
    {
      num: '13',
      slug: 'coaching-curricula-autopoietic-constructs',
      file: 'Coaching_Curricula_for_Autopoietic_Constructs.md',
      shortTitle: '13 · Coaching Curricula',
      pillar: 'Knee-Stopped Curricula, LIMA Ethics & Seasonal Caching',
      title: 'Coaching Curricula for Autopoietic Constructs: Knee-Stopped Logarithmic Progression, Appendage Scaffolding, Humane Aversive Boundaries, and Seasonal Caching Transfer',
      summary: 'Translates Papers 08–12 into a zero-cheat, world-side coaching curriculum (Curriculum → Classes → Lessons) for embodiment-agnostic MVP-Full organisms. Derives the normalized knee of logarithmic difficulty schedules to keep coaching inside Careau\'s Abundance regime and the 85% Rule; resolves Demo 02 multi-effector dilution via an anchored feed tube (Bernstein / meerkat teaching); audits MVP-Full\'s five nociceptive and pain-free anti-reward circuits under Friedman\'s Humane Hierarchy (LIMA); specifies bridging-treat caching with schedule fading into accelerated seasonal cycles; and lays out a 4-arm falsifiable benchmark.',
      words: 6142,
      readMin: 28,
      tables: 5,
      diagrams: 3,
      highlights: ['Knee-Stopped Log Curve', 'Anchored Feed Tube', 'LIMA & Pain Audit', 'Bridging Treats & Seasons'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: 'Part 1 — From Training to Coaching: Taxonomy and the Mathematics of the Knee-Stopped Logarithmic Curve', slug: 'part-1-from-training-to-coaching-taxonomy-and-the-mathematics-of-the-knee-stopped-logarithmic-curve' },
        { title: 'Part 2 — Appendage Scaffolding and Antecedent Arrangement: Diagnosing the Demo 02 Bottleneck', slug: 'part-2-appendage-scaffolding-and-antecedent-arrangement-diagnosing-the-demo-02-bottleneck' },
        { title: 'Part 3 — Pain, Anti-Reward, and Ethical Boundaries: Auditing MVP-Full Under the Humane Hierarchy', slug: 'part-3-pain-anti-reward-and-ethical-boundaries-auditing-mvp-full-under-the-humane-hierarchy' },
        { title: 'Part 4 — Coaching Multi-Step Storage and Caching: Operant Shaping, Bridging Treats, Fading, and Seasonal Ecology', slug: 'part-4-coaching-multi-step-storage-and-caching-operant-shaping-bridging-treats-fading-and-seasonal-ecology' },
        { title: 'Part 5 — Preserving the Embodiment-Agnostic Fixed Point: Candid Audit of MVP-Full v1.0 vs. v1.1 Hypotheses', slug: 'part-5-preserving-the-embodiment-agnostic-fixed-point-candid-audit-of-mvp-full-v10-vs-v11-hypotheses' },
        { title: 'Part 6 — Conclusion: Raising Resilient Autopoietic Agents', slug: 'part-6-conclusion-raising-resilient-autopoietic-agents' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    },
    {
      num: '14',
      slug: 'behavioral-forensics-negative-feedback-motor-hygiene',
      file: 'Behavioral_Forensics_Negative_Feedback_Motor_Hygiene.md',
      shortTitle: 'Paper 14 · Forensics & v1.2',
      pillar: '300-Day Autopsy · Negative Feedback Ethics · Demo 05 · MVP-Full v1.2 Motor Hygiene',
      title: 'Behavioral Forensics, Negative Feedback, and Motor Hygiene in MVP-Full: A 300-Day Autopsy of Skill Collapse, Ethical Behavior Reduction, and MVP-Full v1.2',
      summary: 'Tick-level forensic autopsy across 5 × 300-day untouched MVP-Full v1.1 runs (13.5M ticks) uncovering W_d2 ceiling saturation, unconstrained prototype drift collapse, dead lifelong pruning, chronic NE noise overrides, and STN chatter; falsifies aversive P+ punishment in a 4-arm Tightrope Corridor test (Montessori zero-pain fading rails win cleanly); introduces Demo 05 (C1 Tightrope, C2 Circle Orbit, C3 Figure-8) and embodiment-agnostic MVP-Full v1.2 motor & plasticity hygiene verified across Demo 05, Demo 04.3, and 300-day longitudinal runs.',
      words: 6410,
      readMin: 29,
      tables: 7,
      diagrams: 2,
      highlights: ['13.5M-Tick Autopsy', '4-Arm Corridor Test', 'Montessori vs. P+ Pain', 'Demo 05 Precision Lab', 'MVP-Full v1.2 Hygiene'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: 'Part 1 — Executive Answers to the Four Diagnostic Questions', slug: 'part-1-executive-answers-to-the-four-diagnostic-questions' },
        { title: 'Part 2 — Empirical 300-Day Forensic Autopsy of Untouched MVP-Full v1.1 (13.5M Ticks)', slug: 'part-2-empirical-300-day-forensic-autopsy-of-untouched-mvp-full-v11-135m-ticks' },
        { title: 'Part 3 — Dynamical Systems Audit: Focused Inhibition & Damping vs. Pain', slug: 'part-3-dynamical-systems-audit-focused-inhibition-damping-vs-pain' },
        { title: 'Part 4 — Behavioral Science, Animal Training, and Ethical Pedagogy', slug: 'part-4-behavioral-science-animal-training-and-ethical-pedagogy' },
        { title: 'Part 5 — Controlled Empirical Test: 4-Arm Tightrope Corridor Experiment (6 Seeds × 25 Days)', slug: 'part-5-controlled-empirical-test-4-arm-tightrope-corridor-experiment-6-seeds-25-days' },
        { title: 'Part 6 — Engineering Track C: Demo 05 (PrecisionLabWorld) and MVP-Full v1.2 Motor & Plasticity Hygiene', slug: 'part-6-engineering-track-c-demo-05-precisionlabworld-and-mvp-full-v12-motor-plasticity-hygiene' },
        { title: 'Part 7 — Head-to-Head Verification: MVP-Full v1.1 vs. v1.2 Across Demo 05, Demo 04.3, and Demo 01', slug: 'part-7-head-to-head-verification-mvp-full-v11-vs-v12-across-demo-05-demo-043-and-demo-01' },
        { title: 'Part 8 — Conclusion & Next Research Horizon', slug: 'part-8-conclusion-next-research-horizon' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    },
    {
      num: '15',
      slug: 'continuous-reflexes-mode-latching-long-range-memory-v2',
      file: 'Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md',
      shortTitle: 'Paper 15 · MVP-Full v2.0 & Demo 06',
      pillar: 'Continuous B1 MOSAIC · THAL Traces · B4 Latch/IOR · B5_LTM Reconsolidation · 7-DoF 3-Finger Rig',
      title: 'Continuous Reflexes, Event-Segmented Mode Latching, and Long-Range Episodic Memory (MVP-Full v2.0): Scaling Embodied Agency from Wheels to a 3-Finger Manipulator Rig',
      summary: 'Breaks the twin ceilings of O(P²) discrete chord explosion and stateless perceptual aliasing via strictly embodiment-agnostic MVP-Full v2.0: per-mode 60 Hz B1 MOSAIC gain fields with score-normalized OU 3-factor learning, multi-scale THAL traces with zero-phase-lag V(s_fast), U-shaped B4 option latching with two-tier IOR retry, and 192-episode B5_LTM cosine recall with Nader–Pedreira reconsolidation extinction and interleaved NREM replay. Benchmarks v2.0 against v1.2 and v1.1 across Demo 05 (36/36 non-punitive grads, record 171.2 Circle laps & 114.7 Figure-8 loops), Demo 04.3 (2.2–2.3× calmer at 1.85–1.96 Hz), and a new zero-cheat 7-DoF 3-Finger Manipulator & Screw-Turning Rig (Demo 06: 4.7× more D4 resets, 7.5× gentler contact, and 5.0× more multi-stroke screwings / 64.2 cyclical finger gaits in Solo D5).',
      words: 7076,
      readMin: 32,
      tables: 9,
      diagrams: 2,
      highlights: ['60 Hz B1 MOSAIC', 'U-Shaped Latch + IOR', 'B5_LTM Reconsolidation', '7-DoF 3-Finger Rig', '64.2 Cyclical Gaits'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: 'Part 1 — The Two Mirror-Image Ceilings: Quadratic Discrete Chords vs. Stateless Continuous Reservoirs', slug: 'part-1-the-two-mirror-image-ceilings-quadratic-discrete-chords-vs-stateless-continuous-reservoirs' },
        { title: 'Part 2 — Biological & Control-Theoretic Foundations of the Three-Loop Motor Hierarchy', slug: 'part-2-biological-control-theoretic-foundations-of-the-three-loop-motor-hierarchy' },
        { title: 'Part 3 — Exact Mathematical Specification of MVP-Full v2.0', slug: 'part-3-exact-mathematical-specification-of-mvp-full-v20' },
        { title: 'Part 4 — Stage 3 Benchmark Design: Demo 06 (2D/2.5D 3-Finger Manipulator & Screw-Turning Lab)', slug: 'part-4-stage-3-benchmark-design-demo-06-2d25d-3-finger-manipulator-screw-turning-lab' },
        { title: 'Part 5 — Curriculum Theory for Stacking Multi-Step & Meta-Skills (D1 → D6)', slug: 'part-5-curriculum-theory-for-stacking-multi-step-meta-skills-d1-d6' },
        { title: 'Part 6 — Implementation & Verification Guardrails', slug: 'part-6-implementation-verification-guardrails' },
        { title: 'Part 7 — Empirical Benchmarks: Stage 2 (Demo 05 & Demo 04.3) and Stage 3 (Demo 06 3-Finger Rig)', slug: 'part-7-empirical-benchmarks-stage-2-demo-05-demo-043-and-stage-3-demo-06-3-finger-rig' },
        { title: 'Part 8 — Conclusion & Synthesis: What It Takes to Teach Complex Embodied Skills', slug: 'part-8-conclusion-synthesis-what-it-takes-to-teach-complex-embodied-skills' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    }
  ];

  const COMPANION_DOCS = [
    {
      num: 'C01',
      kind: 'consultation',
      badge: 'Consultation 01',
      attribution: 'External Consultation · GPT-6.3 Astra (Verbatim Response)',
      slug: 'consultation-01-astra-caching-curriculum',
      file: 'Consultation_01_GPT63_Astra_Caching_Curriculum.md',
      repoPath: 'paper/Consultation_01_GPT63_Astra_Caching_Curriculum.md',
      shortTitle: 'Consult 01 · GPT-6.3 Astra',
      pillar: 'External Consultation · Disengagement (Grade 4.5), Burrow Mechanics & Memory Diagnostics',
      title: 'External Consultation 01 (GPT-6.3 Astra): Caching Curricula, Grade 4.5 Disengagement, Burrow Mechanics, and Memory Diagnostics',
      summary: 'Verbatim external behavioral consultation from GPT-6.3 Astra reviewing our Demo 04.2 five-grade caching curriculum and post-delivery burrow linger. Identifies Start-Line Reset as a prosthetic skill, proposes Grade 4.5 (Disengagement & moving drop rewards outside the burrow), multi-axis relaxation against 0.75² mastery compounding, controlled Experiments A–F, Grades 6–9 (food preservation, retrieval before famine, Scrub-Jay two-burrow test), and generic leaky sensory traces if memory is eventually added.',
      words: 4311,
      readMin: 20,
      tables: 15,
      diagrams: 4,
      highlights: ['External Consultation', 'Grade 4.5 Return Journey', 'Experiments A–F', '0.75² Compounding', 'Leaky Sensory Traces'],
      sections: [
        { title: "1. You've accidentally skipped a primitive skill", slug: '1-youve-accidentally-skipped-a-primitive-skill' },
        { title: '2. Grade 4.5 — The Return Journey', slug: '2-grade-45-the-return-journey' },
        { title: '3. I would change how the burrow works physically', slug: '3-i-would-change-how-the-burrow-works-physically' },
        { title: '4. Determine whether working memory is actually necessary', slug: '4-determine-whether-working-memory-is-actually-necessary' },
        { title: '5. Separate object caching from food caching', slug: '5-separate-object-caching-from-food-caching' },
        { title: '6. Teach retrieval before teaching famine', slug: '6-teach-retrieval-before-teaching-famine' },
        { title: '7. Teach delayed gratification through ecology', slug: '7-teach-delayed-gratification-through-ecology' },
        { title: '8. Introduce artificial seasons', slug: '8-introduce-artificial-seasons' },
        { title: '9. Your logarithmic curriculum could be extended', slug: '9-your-logarithmic-curriculum-could-be-extended' },
        { title: '10. If you eventually introduce memory, start with something biologically modest', slug: '10-if-you-eventually-introduce-memory-start-with-something-biologically-modest' },
        { title: '11. A note about your no-punishment philosophy', slug: '11-a-note-about-your-no-punishment-philosophy' },
        { title: 'My proposed complete curriculum', slug: 'my-proposed-complete-curriculum' }
      ]
    },
    {
      num: 'N01',
      kind: 'note',
      badge: 'Design Note 01',
      attribution: 'Architecture Working Note · Ladder Operationalized in MVP-Full v2.0 (Paper 15)',
      slug: 'design-note-01-future-memory-horizons',
      file: 'FUTURE_MEMORY_NOTES.md',
      repoPath: 'architecture/FUTURE_MEMORY_NOTES.md',
      shortTitle: 'Note 01 · Future Memory',
      pillar: 'Memory Ladder · Implemented in MVP-Full v2.0 (Traces + Latch + B5_LTM) → Future SR Maps',
      title: 'Design Note 01: Future Memory & Temporal Credit Horizons for MVP-Full',
      summary: 'Engineering playbook mapping what memory MVP-Full v1.1 contained, falsifiable decision gates (Step 0 PASSED on untouched v1.1 in Demo 04.3), and the staged embodiment-agnostic memory ladder—now operationalized in MVP-Full v2.0 (Paper 15: THAL multi-scale traces, B4 U-shaped option latch + IOR retry, and 192-episode B5_LTM with Nader–Pedreira reconsolidation) while charting bidirectional Successor Maps for v2.1/v3.0.',
      words: 2924,
      readMin: 13,
      tables: 3,
      diagrams: 1,
      highlights: ['Implemented in v2.0', 'THAL Multi-Scale Traces', 'B4 Latch + IOR', 'B5_LTM Reconsolidation', 'Future SR Maps'],
      sections: [
        { title: '1. Decision Gate: When to Open This Playbook', slug: '1-decision-gate-when-to-open-this-playbook' },
        { title: '2. Baseline Audit: What Memory MVP-Full v1.1 Already Has (and Where the Gaps Live)', slug: '2-baseline-audit-what-memory-mvp-full-v11-already-has-and-where-the-gaps-live' },
        { title: '3. Separating Three Distinct Memory Problems', slug: '3-separating-three-distinct-memory-problems' },
        { title: '4. Staged Candidate Architecture Ladder (v1.2a → v2.0)', slug: '4-staged-candidate-architecture-ladder-v12a-v20' },
        { title: '5. Summary Roadmap & Non-Negotiable Verification Guardrails', slug: '5-summary-roadmap-non-negotiable-verification-guardrails' }
      ]
    },
    {
      num: 'N02',
      kind: 'note',
      badge: 'Design Note 02',
      attribution: 'Empirical Discovery & Architecture Note · Observed Live in Demo 05 on MVP-Full v2.0',
      slug: 'design-note-02-emergent-motor-handedness',
      file: 'EMERGENT_HANDEDNESS_NOTES.md',
      repoPath: 'architecture/EMERGENT_HANDEDNESS_NOTES.md',
      shortTitle: 'Note 02 · Handedness',
      pillar: 'Emergent Handedness · Concave Rail Subsidy · B4 Symmetry Breaking · Per-Actuator W_mot Hygiene',
      title: 'Design Note 02: Emergent Motor Handedness, Rail-Subsidized Symmetry Breaking, and Bilateral Plasticity in MVP-Full v2.0',
      summary: 'Investigates spontaneous bilateral symmetry breaking ("handedness") observed live in Demo 05 C3 Figure-8 on strictly mirror-symmetric MVP-Full v2.0 agents. Uncovers the concave outer-rail bobsled vs. convex inner-rail K-turn geometric inversion, proves 45–52% L0 handedness across both hands with 75% L0→L4 open-transfer persistence (r=0.55), isolates B4 asymmetric 2-slot crystallization + Montessori rail subsidization (52% vs. 9% in Open R+) + scalar W_mot RLS freezing (halving lobe-time asymmetry when symmetrized) via controlled ablations, contrasts v2.0\'s calm lateralized specialization (0.88 Hz) against v1.2\'s handedness stall, and derives world-side and future v2.1 per-actuator W_mot hygiene levers.',
      words: 4277,
      readMin: 19,
      tables: 6,
      diagrams: 2,
      highlights: ['Spontaneous Handedness', 'Concave vs. Convex Rails', 'Controlled Ablations', 'v2.0 Lateralization (0.88 Hz)', 'Per-Actuator W_mot'],
      sections: [
        { title: '1. The Observation & Geometric Plot Twist', slug: '1-the-observation-geometric-plot-twist' },
        { title: '2. Reproducible Case Studies & Multi-Seed Statistical Evidence', slug: '2-reproducible-case-studies-multi-seed-statistical-evidence' },
        { title: "3. Causal Ablation Autopsy: What Drives Handedness (and What Doesn't)", slug: '3-causal-ablation-autopsy-what-drives-handedness-and-what-doesnt' },
        { title: '4. Bug or Feature? The Lateralization Trade-Off Across v1.1, v1.2, and v2.0', slug: '4-bug-or-feature-the-lateralization-trade-off-across-v11-v12-and-v20' },
        { title: '5. Design Implications & Candidate Levers (Curriculum vs. Architecture)', slug: '5-design-implications-candidate-levers-curriculum-vs-architecture' },
        { title: '6. Reproducing & Observing Handedness Live in Demo 05', slug: '6-reproducing-observing-handedness-live-in-demo-05' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    },
    {
      num: 'S01',
      kind: 'spec',
      badge: 'Curriculum Spec',
      attribution: 'Engineering Specification · Active World-Side Coaching Protocol (Demos 01 → 04.3)',
      slug: 'coaching-curriculum-spec',
      file: 'CURRICULUM.md',
      repoPath: 'CURRICULUM.md',
      shortTitle: 'Spec · Curriculum',
      pillar: 'Implementation-Exact Coaching Spec · Demo 04.3 G4.5 Return Journey, G5R 2× Relay & Exp A–F',
      title: 'CorelliaLab Coaching Curriculum Specification (Demos 01 → 04.3)',
      summary: 'Complete implementation-exact reference for the world-side coaching curriculum: normalized knee-stopped logarithmic curves, anti-overfitting trial mix, full Demo 04.3 7-grade tables (G1–G4, G4.5 Return Journey, G5R Multi-Axis Relaxed 2× Relay, G6 Marshmallow Gate), Option B stereo burrow port, Experiments A–F diagnostics, 75-day benchmark results, Demos 01–04.2 lineage, and runnable Python schedules.',
      words: 5448,
      readMin: 25,
      tables: 13,
      diagrams: 0,
      highlights: ['Demo 04.3 G4.5 & G5R', 'Experiments A–F', '75-Day 2× Relay Proof', 'Option B Stereo Port', 'Knee-Stopped Math'],
      sections: [
        { title: '1. Shared Curriculum Engine (Exact Mathematics)', slug: '1-shared-curriculum-engine-exact-mathematics' },
        { title: '2. Active Flagship Curriculum: Demo 04.3 (Return Journey & Multi-Axis 2× Relay Lab)', slug: '2-active-flagship-curriculum-demo-043-return-journey-multi-axis-2-relay-lab' },
        { title: '3. Prior Curricula in the Evolution Lineage (Demos 01 → 04.2)', slug: '3-prior-curricula-in-the-evolution-lineage-demos-01-042' },
        { title: '4. Empirical Status & Design Lessons (Do Not Repeat)', slug: '4-empirical-status-design-lessons-do-not-repeat' },
        { title: '5. Quick Reference: Running & Customizing Curricula', slug: '5-quick-reference-running-customizing-curricula' }
      ]
    }
  ];

  const ALL_DOCS = [...PAPERS, ...COMPANION_DOCS];

  function getDocPath(doc) {
    return doc.repoPath || `paper/${doc.file}`;
  }

  function getDocUrl(doc) {
    return `../${getDocPath(doc)}`;
  }

  function getGithubUrl(doc) {
    return `${REPO_ROOT_BLOB}${getDocPath(doc)}`;
  }

  function getPaperBySlug(slug) {
    return ALL_DOCS.find(p => p.slug === slug) || PAPERS[0];
  }

  function getPaperByFile(filename) {
    const clean = String(filename || '').split('/').pop().split('#')[0];
    return ALL_DOCS.find(p => p.file === clean) || null;
  }

  function getTheme() {
    try {
      const saved = localStorage.getItem('dexterity-theme');
      if (saved === 'light' || saved === 'dark') return saved;
    } catch (_) {}
    return 'dark';
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    try { localStorage.setItem('dexterity-theme', theme); } catch (_) {}
    const btn = document.getElementById('theme-toggle');
    if (btn) btn.textContent = theme === 'dark' ? 'Light Mode' : 'Dark Mode';
  }

  function initTheme(onChange) {
    const initial = getTheme();
    applyTheme(initial);
    const btn = document.getElementById('theme-toggle');
    if (btn) {
      btn.addEventListener('click', () => {
        const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        applyTheme(next);
        if (typeof onChange === 'function') onChange(next);
      });
    }
    return initial;
  }

  return {
    REPO_BLOB_BASE,
    REPO_ROOT_BLOB,
    PAPERS,
    COMPANION_DOCS,
    ALL_DOCS,
    slugify,
    getDocPath,
    getDocUrl,
    getGithubUrl,
    getPaperBySlug,
    getPaperByFile,
    getTheme,
    applyTheme,
    initTheme
  };
})();
