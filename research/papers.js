// ============================================================================
// CorelliaLab / Dexterity — Shared Research Corpus Manifest, Lineage Graph &
// Global ⌘K Full-Text Command Palette (Zero Dependencies · Static GitHub Pages)
// ============================================================================
window.DexteritySite = (function () {
  'use strict';

  const REPO_BLOB_BASE = 'https://github.com/CorelliaLab/dexterity/blob/main/paper/';
  const REPO_ROOT_BLOB = 'https://github.com/CorelliaLab/dexterity/blob/main/';

  // Resolve repository site root dynamically from this script's own URL (.../research/papers.js -> .../)
  const SITE_ROOT = (function () {
    try {
      const cur = document.currentScript;
      if (cur && cur.src) {
        return new URL('../', cur.src).href;
      }
    } catch (_) {}
    return '../';
  })();

  function resolveSiteUrl(repoRelPath) {
    const clean = String(repoRelPath || '').replace(/^\.?\//, '');
    try {
      return new URL(clean, SITE_ROOT).href;
    } catch (_) {
      return '../' + clean;
    }
  }

  function slugify(text) {
    return String(text || '')
      .replace(/[*_`]/g, '')
      .toLowerCase()
      .replace(/[^\w\s-]/g, '')
      .replace(/[\s_-]+/g, '-')
      .replace(/^-+|-+$/g, '');
  }

  function escapeHtml(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  // Thematic corpus arcs (ordered reading architecture)
  const ARCS = [
    {
      id: 'blueprint',
      num: 'I',
      label: 'Biological Blueprint',
      shortLabel: 'Blueprint (01–05)',
      range: 'Papers 01–05',
      color: '#38bdf8',
      desc: 'From frozen world models to the complete 7+1 block neuro-endocrine-immune-sleep survival chassis (MVP-Full).'
    },
    {
      id: 'audits',
      num: 'II',
      label: 'Audits & Boundaries',
      shortLabel: 'Audits (06–07)',
      range: 'Papers 06–07',
      color: '#0ea5e9',
      desc: 'Non-mutating interrogations of credit windows, workspaces, historical precedents, and the ALife vs. AI divide.'
    },
    {
      id: 'curiosity',
      num: 'III',
      label: 'Curiosity & Adaptation',
      shortLabel: 'Curiosity (08–12)',
      range: 'Papers 08–12',
      color: '#f59e0b',
      desc: 'Five-part cross-disciplinary synthesis spanning Pace-of-Life, free shaping, Dual Control, morphology, and triadic design.'
    },
    {
      id: 'empirical',
      num: 'IV',
      label: 'Empirical, Analog & Android Roadmap (v1.1–v4.1)',
      shortLabel: 'Empirical & Android (13–20)',
      range: 'Papers 13–20',
      color: '#10b981',
      desc: 'World-side LIMA coaching (v1.1), 300-day motor hygiene (v1.2), continuous MOSAIC + LTM (v2.0), chunking audit, Block 6 cortex (v3.0), and the Android & Skill-Manifold Trilogy (Papers 18–20).'
    },
    {
      id: 'symbiotic',
      num: 'V',
      label: 'Symbiotic Two-Robot Teleoperation (Paper 21+)',
      shortLabel: 'Symbiotic Teleop (21)',
      range: 'Paper 21',
      color: '#a855f7',
      desc: 'Operator-agnostic (Human ≅ LLM) narrow-waist teleoperation, co-adaptive middleware, and pure sensory-port structural coupling over an autopoietic MVP-Full v4.1 chassis (Testbed A Quadruped → Stage 2 Dexterity).'
    },
    {
      id: 'companions',
      num: 'VI',
      label: 'Design Notes, Consultations & Specs',
      shortLabel: 'Notes & Specs (10)',
      range: 'C01 · N01–N08 · S01',
      color: '#14b8a6',
      desc: 'External reviews, prospective architecture playbooks, emergent phenomenon forensics, v3.1–v4.1 analog & HIL design notes, symbiotic empirical audits, and implementation-exact specs.'
    }
  ];

  // Curated one-click guided reading paths
  const READING_TRACKS = [
    {
      id: 'symbiotic-teleop',
      title: 'Symbiotic Two-Robot Teleoperation Branch (Paper 21+, Design Note 08 & Demo 09)',
      desc: 'Follow the separate operator-agnostic (Human ≅ LLM) narrow-waist teleoperation branch: bow-tie architectural protection, Architecture A sensory-port reins over unmodified MVP-Full v4.1, 126-run coupled-oscillator & synchronized-sleep results, and the branch gate into Architecture B & fine manipulation.',
      slugs: [
        'design-note-07-streaming-analog-ca3-hil-v41',
        'asynchronous-llm-neocortex-android-architecture',
        'symbiotic-two-robot-teleop-narrow-waist-coadaptation',
        'design-note-08-symbiotic-teleop-empirical-arch-a'
      ]
    },
    {
      id: 'analog-android',
      title: 'Zero-RAM Pure-Analog (v4.1) & The Android Trilogy (Papers 18–20)',
      desc: 'Follow the full leap from the Decorticate Wall through zero-backprop PCN/EqProp (v4.0) and zero-RAM CA3 streaming & PCB/HIL readiness (v4.1) to SMDP humanoid skill manifolds, the autopoietic middle, and an asynchronous LLM neocortex.',
      slugs: [
        'design-note-03-architectural-wall-block6-horizon',
        'block6-cortico-hippocampal-cortex-v3',
        'design-note-06-analog-local-learning-cortex-v40',
        'design-note-07-streaming-analog-ca3-hil-v41',
        'navigating-learned-skill-manifolds-smdp-primitives',
        'the-missing-autopoietic-middle-humanoid-control',
        'asynchronous-llm-neocortex-android-architecture'
      ]
    },
    {
      id: 'fast-v2',
      title: 'Fast Track to MVP-Full v3.0–v3.2 (Block 6 & 5-HT Patience)',
      desc: 'Skip straight from the survival chassis through motor hygiene, v2.0 MOSAIC/LTM, the Decorticate Wall audit, Block 6 cortex (v3.0/v3.1), and v3.2 serotonin-gated unseen-reward anticipation.',
      slugs: [
        'immune-autonomic-sleep-mvp',
        'behavioral-forensics-negative-feedback-motor-hygiene',
        'design-note-01-future-memory-horizons',
        'continuous-reflexes-mode-latching-long-range-memory-v2',
        'design-note-02-emergent-motor-handedness',
        'hierarchical-skill-chunking-audit-red-team',
        'design-note-03-architectural-wall-block6-horizon',
        'block6-cortico-hippocampal-cortex-v3',
        'design-note-04-block6-branch-outcomes-v31',
        'design-note-05-demo044-exponential-unseen-g6-v32'
      ]
    },
    {
      id: 'blueprint',
      title: 'Complete Biological Blueprint',
      desc: 'Foundational five-paper architecture plus the two structural and ALife-vs.-AI audits.',
      slugs: [
        'beyond-frozen-world-models',
        'systems-biology-atlas',
        'brain-nuclei-mvp',
        'endocrine-digestive-mvp',
        'immune-autonomic-sleep-mvp',
        'architectural-interrogation',
        'curiosity-planning-alife-vs-ai'
      ]
    },
    {
      id: 'curiosity-coaching',
      title: 'Curiosity & Coaching Curricula',
      desc: 'Animal science, active learning, LIMA ethics, Astra consultation, and the Demo 04.4 convex exponential coaching & unseen-reward patience protocol.',
      slugs: [
        'metabolism-homeostasis-novelty-seeking',
        'cultivating-curiosity',
        'engineered-vs-grown-curiosity',
        'architectures-of-adaptation',
        'triad-system-architecture-prompt',
        'coaching-curricula-autopoietic-constructs',
        'consultation-01-astra-caching-curriculum',
        'coaching-curriculum-spec',
        'design-note-05-demo044-exponential-unseen-g6-v32'
      ]
    },
    {
      id: 'forensics-emergence',
      title: 'Empirical Forensics & Emergent Behavior',
      desc: '13.5M-tick diagnostics, Montessori vs. Pain P+, cyclical 7-DoF finger gaiting, and spontaneous motor handedness.',
      slugs: [
        'consultation-01-astra-caching-curriculum',
        'behavioral-forensics-negative-feedback-motor-hygiene',
        'continuous-reflexes-mode-latching-long-range-memory-v2',
        'design-note-02-emergent-motor-handedness'
      ]
    }
  ];

  // Live interactive demos & architecture diagrams (cross-linked with papers & Evolution Map)
  // Ordered left-to-right for the Evolution Map's Lane 3; new entries auto-layout with fallback labels.
  const INTERACTIVE_RESOURCES = [
    {
      id: 'demo-01',
      kind: 'demo',
      badge: 'Demo 01',
      mapCode: 'D01',
      mapLabel: 'Olfactory',
      shortTitle: 'Demo 01 · Olfactory',
      title: 'Demo 01 — Blind Olfactory + 2-Wheel Survival Arena',
      repoPath: 'demos/olfactory-2wheel/index.html',
      version: 'v1.0',
      ports: 'M=2, K=2, P=2',
      summary: 'Foundational blind survival world testing online B1_ACT calibration, olfactory taxis, 3-day fasting reserves (E_s), and sleep SHY renewal.',
      tags: ['Demo', 'v1.0', 'B1', 'B0A', 'Sleep'],
      dependsOn: ['immune-autonomic-sleep-mvp']
    },
    {
      id: 'demo-02',
      kind: 'demo',
      badge: 'Demo 02',
      mapCode: 'D02',
      mapLabel: 'Foraging 2×',
      shortTitle: 'Demo 02 · Foraging',
      title: 'Demo 02 — Foraging, Carrying & 2× Cache Maturation',
      repoPath: 'demos/foraging-cache/index.html',
      version: 'v1.0',
      ports: 'M=4, K=7, P=4',
      summary: 'Adds jaw grip, eating, and a protected 2× maturation pad behind the same blind interface, exposing multi-effector exploration dilution.',
      tags: ['Demo', 'v1.0', 'Caching', 'Manipulation'],
      dependsOn: ['immune-autonomic-sleep-mvp']
    },
    {
      id: 'diagram-conceptual',
      kind: 'diagram',
      badge: 'System Map',
      mapCode: 'MAP',
      mapLabel: 'System Map',
      shortTitle: 'Conceptual Diagram',
      title: 'Full-Organism Conceptual System Diagram (8 Circuits · v1.0–v4.1)',
      repoPath: 'architecture/index.html',
      version: 'v4.1',
      summary: 'Interactive color-coded 8-circuit architectural map with version switcher (v1.0–v4.1), including Zero-RAM Pure-Analog Streaming v4.1 (232-state CA3, batch=1 1D PCN + Tag-and-Capture, local NLMS, 8-substep RC actuation & 18-in/4-out HIL wire), v4.0 PCN/EqProp, v3.2 5-HT anticipation, 60 Hz B1 spine, biological homolog inspector, and SVG export.',
      tags: ['Architecture', 'v1.0', 'v1.1', 'v1.2', 'v2.0', 'v3.0', 'v3.1', 'v3.2', 'v4.0', 'v4.1', 'Block 6', 'Analog', 'HIL', 'Diagram'],
      dependsOn: ['immune-autonomic-sleep-mvp', 'continuous-reflexes-mode-latching-long-range-memory-v2', 'block6-cortico-hippocampal-cortex-v3', 'design-note-04-block6-branch-outcomes-v31', 'design-note-05-demo044-exponential-unseen-g6-v32', 'design-note-06-analog-local-learning-cortex-v40', 'design-note-07-streaming-analog-ca3-hil-v41']
    },
    {
      id: 'diagram-math',
      kind: 'diagram',
      badge: 'Math Σ',
      mapCode: 'Σ',
      mapLabel: 'Math Diagram',
      shortTitle: 'Mathematical Diagram',
      title: 'Interactive Mathematical System Diagram (Exact mvp_full.py + block6_cortex.py + block6_analog_cortex.py + block6_streaming_cortex.py)',
      repoPath: 'architecture/math.html',
      version: 'v4.1',
      summary: 'Implementation-exact KaTeX equations across v1.0–v4.1 (B0A–B5, THAL, digital Block 6 v3.0–v3.2, Path 2 v4.0 PCN/EqProp, and Zero-RAM Pure-Analog Streaming v4.1: batch=1 1D PCN, Frey–Morris Synaptic Tag-and-Capture, 232-state CA3, serial WTA, 8-substep RC actuation, and calibrated local NLMS) synced with the conceptual diagram.',
      tags: ['Architecture', 'Math', 'v1.0', 'v1.1', 'v1.2', 'v2.0', 'v3.0', 'v3.1', 'v3.2', 'v4.0', 'v4.1', 'Block 6', 'Analog', 'HIL', 'Diagram'],
      dependsOn: ['immune-autonomic-sleep-mvp', 'continuous-reflexes-mode-latching-long-range-memory-v2', 'block6-cortico-hippocampal-cortex-v3', 'design-note-04-block6-branch-outcomes-v31', 'design-note-05-demo044-exponential-unseen-g6-v32', 'design-note-06-analog-local-learning-cortex-v40', 'design-note-07-streaming-analog-ca3-hil-v41']
    },
    {
      id: 'demo-03',
      kind: 'demo',
      badge: 'Demo 03',
      mapCode: 'D03',
      mapLabel: 'Seasons v3.1',
      shortTitle: 'Demo 03 · Coached Cache',
      title: 'Demo 03 — Coached Caching & Accelerated Seasonal Ecology',
      repoPath: 'demos/coached-caching/index.html',
      version: 'v3.1',
      ports: 'M=4, K=7, P=4',
      summary: 'Paper 13 world-side coaching curriculum (Anchored Feed Tube, knee-stopped log curve, LIMA zero-pain, Summer/Winter seasons) now runnable live on v3.1/v3.0 Block 6 + v2.0 alongside Paper 13 v1.1/v1.0 ablation arms.',
      tags: ['Demo', 'v1.1', 'v2.0', 'v3.0', 'v3.1', 'Block 6', 'Curriculum', 'LIMA', 'Seasons'],
      dependsOn: ['coaching-curricula-autopoietic-constructs', 'block6-cortico-hippocampal-cortex-v3']
    },
    {
      id: 'demo-04',
      kind: 'demo',
      badge: 'Demo 04.4',
      mapCode: 'D04.4',
      mapLabel: 'Unseen G6 Lab',
      shortTitle: 'Demo 04.4 · Unseen G6',
      title: 'Demo 04.4 — Convex Exponential Coaching & Unseen-Reward Patience Lab',
      repoPath: 'demos/manipulation-lab/index.html',
      version: 'v3.2',
      ports: 'M=4, K=7, P=4',
      summary: '7-grade manipulation & delayed-gratification lab (v4.4 convex exponential G1 + un-cheatable Unseen-Reward Wait Pad G6 with 0% chemotaxis falsification gate, plus v4.3/v4.2 legacy) with live Block 6 v3.2 5-HT observer and v3.2–v1.1 switcher.',
      tags: ['Demo', 'v1.1', 'v1.2', 'v2.0', 'v3.0', 'v3.1', 'v3.2', 'Block 6', 'Curriculum', 'Relay', 'Unseen G6'],
      dependsOn: ['consultation-01-astra-caching-curriculum', 'coaching-curriculum-spec', 'block6-cortico-hippocampal-cortex-v3', 'design-note-04-block6-branch-outcomes-v31', 'design-note-05-demo044-exponential-unseen-g6-v32']
    },
    {
      id: 'demo-forensics',
      kind: 'demo',
      badge: 'Observatory',
      mapCode: 'OBS',
      mapLabel: '300d Forensics',
      shortTitle: '300-Day Observatory',
      title: '300-Day Behavioral & Skill Forensics Observatory (13.5M Ticks)',
      repoPath: 'demos/forensics-observatory/index.html',
      version: 'v1.2',
      summary: 'Interactive 6-tab diagnostic workbench inspecting 300-day W_d2 saturation, prototype drift collapse, switching entropy, and v1.1 vs. v1.2 hygiene.',
      tags: ['Demo', 'Forensics', 'v1.1', 'v1.2', 'Motor Hygiene'],
      dependsOn: ['behavioral-forensics-negative-feedback-motor-hygiene']
    },
    {
      id: 'demo-05',
      kind: 'demo',
      badge: 'Demo 05',
      mapCode: 'D05',
      mapLabel: 'Precision Lab',
      shortTitle: 'Demo 05 · Precision Lab',
      title: 'Demo 05 — Primitive Precision & Motor Fluency Lab (C1/C2/C3)',
      repoPath: 'demos/precision-lab/index.html',
      version: 'v3.1',
      ports: 'M=2, K=4, P=2',
      summary: 'Diagnostic arena testing C1 Tightrope, C2 Circle Orbit, and C3 Figure-8 across 4 feedback regimes (Montessori, Open R+, Pain P+, Limited Hold) with live Block 6 Cortex & 2D chord observer across v3.1–v1.1.',
      tags: ['Demo', 'v1.1', 'v1.2', 'v2.0', 'v3.0', 'v3.1', 'Block 6', 'Montessori', 'Handedness', 'Precision'],
      dependsOn: ['behavioral-forensics-negative-feedback-motor-hygiene', 'continuous-reflexes-mode-latching-long-range-memory-v2', 'block6-cortico-hippocampal-cortex-v3']
    },
    {
      id: 'demo-06',
      kind: 'demo',
      badge: 'Demo 06',
      mapCode: 'D06',
      mapLabel: '3-Finger 7-DoF',
      shortTitle: 'Demo 06 · 3-Finger Rig',
      title: 'Demo 06 — 2D/2.5D 3-Finger Manipulator & Screw-Turning Lab',
      repoPath: 'demos/tri-finger-rig/index.html',
      version: 'v3.1',
      ports: 'M=7, K=14, P=7',
      summary: 'Zero-cheat 7-DoF 3-finger + ±55° wrist rig with series-elastic contact pads and 6 stacked grades (D1–D6) — live on v3.1 Block 6 + 60 Hz B1 spinal reflex (6/6 D4 · 5/6 D5 360° · 2/6 full D6) alongside v3.0–v1.1.',
      tags: ['Demo', 'v2.0', 'v3.0', 'v3.1', 'Block 6', '7-DoF', 'Manipulation', 'Finger Gaiting', 'MOSAIC'],
      dependsOn: ['continuous-reflexes-mode-latching-long-range-memory-v2', 'design-note-04-block6-branch-outcomes-v31']
    },
    {
      id: 'demo-07',
      kind: 'demo',
      badge: 'Demo 07',
      mapCode: 'D07',
      mapLabel: '3D MuJoCo Quad',
      shortTitle: 'Demo 07 · 3D MuJoCo Quadruped',
      title: 'Demo 07 — 3D MuJoCo Quadruped Continual Locomotion & Zero-RAM Analog HIL Lab',
      repoPath: 'demos/mujoco-quadruped/index.html',
      version: 'v4.1',
      ports: 'M=4, K=10, P=4',
      summary: 'Real 3D MuJoCo 4.1.0 WASM + Three.js 8-joint quadruped defaulting to MVP-Full v4.1 Zero-RAM Pure-Analog Streaming Brain (blank-slate L0→L5 Day 6, 91% peak, 0 falls; 6-bit noisy memristor L5 Day 16 80%; Sever FL 34.0%/36.0% late vs. 4.4%/0.0% Frozen collapse; Ice +12.9%; 5.41e-14 Py↔JS parity; live 18-in/4-out @ 60 Hz HIL wire & CA3 inspector) alongside v3.1 digital reference.',
      tags: ['Demo', 'v4.1', 'v3.1', 'v3.2', 'v2.0', 'Block 6', 'Analog', 'Zero-RAM', 'HIL', 'MuJoCo', '3D', 'Quadruped', 'WASM', 'Continual Adaptation', 'Injury Recovery'],
      dependsOn: ['block6-cortico-hippocampal-cortex-v3', 'design-note-04-block6-branch-outcomes-v31', 'design-note-07-streaming-analog-ca3-hil-v41']
    },
    {
      id: 'demo-08',
      kind: 'demo',
      badge: 'Demo 08',
      mapCode: 'D08',
      mapLabel: 'Analog Cortex',
      shortTitle: 'Demo 08 · Analog Cortex',
      title: 'Demo 08 — Path 2 Analog Local-Learning & Zero-RAM Streaming Cortex Observatory (v4.1 & v4.0)',
      repoPath: 'demos/analog-cortex/index.html',
      version: 'v4.1',
      ports: 'M=4, K=7, P=4',
      summary: 'Live zero-backprop Observatory on canonical Demo 04.2 (No G4.5) uniting MVP-Full v4.1 Zero-RAM Pure-Analog Streaming (batch=1 1D PCN, Frey–Morris Synaptic Tag-and-Capture, 232-state CA3 engram/place memory, serial WTA, local NLMS, 8-substep RC loop & HIL wire telemetry) with v4.0 Path 2 PCN / Kolen–Pollack 0-WT / Pure Analog (4/6 G5, 120 1×1 relays) / 6-Bit Noisy Memristor / Centered ±β EqProp and v3.1 digital backprop reference.',
      tags: ['Demo', 'v4.1', 'v4.0', 'Block 6', 'Analog', 'Zero-RAM', 'CA3', 'HIL', 'Predictive Coding', 'PCN', 'EqProp', 'Kolen-Pollack', 'Zero Backprop', 'Memristor'],
      dependsOn: ['design-note-03-architectural-wall-block6-horizon', 'design-note-04-block6-branch-outcomes-v31', 'design-note-06-analog-local-learning-cortex-v40', 'design-note-07-streaming-analog-ca3-hil-v41']
    },
    {
      id: 'demo-09',
      kind: 'demo',
      badge: 'Demo 09',
      mapCode: 'D09',
      mapLabel: 'Symb Teleop',
      shortTitle: 'Demo 09 · Symbiotic Teleop',
      title: 'Demo 09 — Symbiotic Two-Robot Teleoperation & Coupled-Oscillator Lab (Paper 21 · Arch A)',
      repoPath: 'demos/symbiotic-teleop/index.html',
      version: 'v4.1',
      ports: 'Waist: 2-Knob Gamepad ↔ Goggles · Chassis: M=4, K=14, P=4',
      summary: 'Standalone 3D MuJoCo 4.1.0 WASM + Three.js implementation of Paper 21 Architecture A (Pure Sensory-Port Structural Coupling — Reins as Touch Sensors) over unmodified MVP-Full v4.1. Features identical-scent Active vs. Decoy beacons (0.000 target-identity leak), live hot-swap between Human WASD/Stick, Adaptive Coupled Pilot-Sim, 1 Hz Async Pilot-LLM (L0/L1/L2 Playbook), and No-Rider INV-06 Unplug, FPV Goggles camera, and mid-life physical trauma.',
      tags: ['Demo', 'Paper 21', 'Symbiotic Teleop', 'Narrow Waist', 'Architecture A', 'v4.1', 'MuJoCo', '3D', 'Coupled Oscillators', 'Human-LLM Equivalence', 'FPV Goggles'],
      dependsOn: ['symbiotic-two-robot-teleop-narrow-waist-coadaptation', 'design-note-07-streaming-analog-ca3-hil-v41']
    }
  ];

  const PAPERS = [
    {
      num: '01',
      slug: 'beyond-frozen-world-models',
      file: 'Beyond_Frozen_World_Models.md',
      shortTitle: '01 · Frozen World Models',
      pillar: 'Foundational Position & 4-Timescale Graph',
      arc: 'blueprint',
      versions: ['v1.0'],
      topics: ['Architecture', 'Memory & Replay'],
      demos: ['diagram-conceptual'],
      dependsOn: [],
      orderLatest: 1,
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
      arc: 'blueprint',
      versions: ['v1.0'],
      topics: ['Architecture'],
      demos: ['diagram-conceptual'],
      dependsOn: ['beyond-frozen-world-models'],
      orderLatest: 2,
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
      arc: 'blueprint',
      versions: ['v1.0'],
      topics: ['Architecture', 'Motor Control', 'Memory & Replay'],
      demos: ['diagram-conceptual', 'diagram-math'],
      dependsOn: ['systems-biology-atlas'],
      orderLatest: 3,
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
      arc: 'blueprint',
      versions: ['v1.0'],
      topics: ['Architecture', 'Memory & Replay'],
      demos: ['diagram-conceptual', 'demo-01'],
      dependsOn: ['brain-nuclei-mvp'],
      orderLatest: 4,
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
      arc: 'blueprint',
      versions: ['v1.0'],
      topics: ['Architecture', 'Memory & Replay'],
      demos: ['diagram-conceptual', 'diagram-math', 'demo-01', 'demo-02'],
      dependsOn: ['endocrine-digestive-mvp'],
      orderLatest: 5,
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
      arc: 'audits',
      versions: ['v1.0'],
      topics: ['Architecture', 'Memory & Replay', 'Motor Control'],
      demos: ['diagram-conceptual'],
      dependsOn: ['immune-autonomic-sleep-mvp'],
      orderLatest: 6,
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
      arc: 'audits',
      versions: ['v1.0', 'v2.0'],
      topics: ['Curiosity', 'Memory & Replay', 'Architecture'],
      demos: ['demo-02'],
      dependsOn: ['immune-autonomic-sleep-mvp', 'architectural-interrogation'],
      orderLatest: 7,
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
      arc: 'curiosity',
      versions: ['v1.1'],
      topics: ['Curiosity'],
      demos: ['demo-03'],
      dependsOn: ['curiosity-planning-alife-vs-ai'],
      orderLatest: 8,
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
      arc: 'curiosity',
      versions: ['v1.1'],
      topics: ['Curiosity', 'Curriculum & LIMA'],
      demos: ['demo-03'],
      dependsOn: ['metabolism-homeostasis-novelty-seeking'],
      orderLatest: 9,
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
      arc: 'curiosity',
      versions: ['v1.1'],
      topics: ['Curiosity'],
      demos: [],
      dependsOn: ['cultivating-curiosity'],
      orderLatest: 10,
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
      arc: 'curiosity',
      versions: ['v1.1', 'v2.0'],
      topics: ['Curiosity', 'Architecture'],
      demos: ['demo-06'],
      dependsOn: ['engineered-vs-grown-curiosity'],
      orderLatest: 11,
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
      arc: 'curiosity',
      versions: ['v1.1'],
      topics: ['Architecture', 'Curiosity'],
      demos: [],
      dependsOn: ['architectures-of-adaptation'],
      orderLatest: 12,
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
      arc: 'empirical',
      versions: ['v1.1'],
      topics: ['Curriculum & LIMA', 'Manipulation'],
      demos: ['demo-03', 'demo-04'],
      dependsOn: ['immune-autonomic-sleep-mvp', 'cultivating-curiosity', 'triad-system-architecture-prompt'],
      orderLatest: 13,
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
      shortTitle: '14 · Forensics & v1.2',
      pillar: '300-Day Autopsy · Negative Feedback Ethics · Demo 05 · MVP-Full v1.2 Motor Hygiene',
      arc: 'empirical',
      versions: ['v1.1', 'v1.2'],
      topics: ['Forensics', 'Motor Control', 'Curriculum & LIMA'],
      demos: ['demo-forensics', 'demo-05', 'diagram-math'],
      dependsOn: ['coaching-curricula-autopoietic-constructs', 'design-note-01-future-memory-horizons'],
      orderLatest: 17,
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
      shortTitle: '15 · MVP-Full v2.0 & Demo 06',
      pillar: 'Continuous B1 MOSAIC · THAL Traces · B4 Latch/IOR · B5_LTM Reconsolidation · 7-DoF 3-Finger Rig',
      arc: 'empirical',
      versions: ['v2.0'],
      topics: ['Architecture', 'Motor Control', 'Memory & Replay', 'Manipulation'],
      demos: ['demo-06', 'demo-05', 'demo-04', 'diagram-conceptual', 'diagram-math'],
      dependsOn: ['behavioral-forensics-negative-feedback-motor-hygiene', 'design-note-01-future-memory-horizons'],
      orderLatest: 18,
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
    },
    {
      num: '16',
      slug: 'hierarchical-skill-chunking-audit-red-team',
      file: 'Hierarchical_Skill_Chunking_Literature_Audit_and_Red_Team.md',
      shortTitle: '16 · Skill Chunking Audit',
      pillar: 'B5 → B4 Task-Bracketing Blueprint · Noise & Expertise Audit · 7-Point HRL Red-Team · Go/No-Go',
      arc: 'empirical',
      versions: ['v2.0'],
      topics: ['Architecture', 'Motor Control', 'Memory & Replay', 'Manipulation'],
      demos: ['demo-06', 'demo-04', 'demo-05'],
      dependsOn: ['continuous-reflexes-mode-latching-long-range-memory-v2', 'design-note-01-future-memory-horizons'],
      orderLatest: 20,
      mapLabel: 'Chunking Audit',
      title: 'Hierarchical Skill Chunking in Continual Embodied Organisms: A Pre-Implementation Design, Biological & Cognitive Literature Audit, and Adversarial Red-Team',
      summary: 'Pre-implementation feasibility audit and adversarial red-team of hierarchical B5 → B4 composite skill chunking atop MVP-Full v2.0 (zero organism code mutations). Specifies an embodiment-agnostic Graybiel task-bracketing blueprint strictly on paper; surveys animal striatal neuroscience (task-bracketing, D1/D2 boundary parsing, M1 primitive isolation, cue confounds, and Mizes & Ölveczky 2024 flexibility interference); contrasts sequence purification against three corruption regimes (deafened drift, focal task-specific dystonia, HIRO/HAC substrate rot); distinguishes cognitive occlusion (knowledge encapsulation, reinvestment choking, Einstellung) from microglial primitive erasure; and exposes seven HRL failure modes—led by the D4 L2 Bootstrap Paradox and Jong et al. (2008)—concluding that chunking is post-discovery habit compression rather than pre-discovery compositional planning.',
      words: 8286,
      readMin: 37,
      tables: 6,
      diagrams: 3,
      highlights: ['B5 → B4 Blueprint', 'Animal Chunking & Caveats', 'Purify vs. Corrupt', 'Doctors & Musicians Audit', '7-Point HRL Red-Team', 'Go / No-Go Verdict'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: 'Part 1 — The Premise & Diagnostic Context: What MVP-Full v2.0 Actually Builds (and Does Not)', slug: 'part-1-the-premise-diagnostic-context-what-mvp-full-v20-actually-builds-and-does-not' },
        { title: 'Part 2 — Concrete Pre-Implementation Blueprint: Embodiment-Agnostic B5 → B4 Task-Bracketing (On Paper Only)', slug: 'part-2-concrete-pre-implementation-blueprint-embodiment-agnostic-b5-b4-task-bracketing-on-paper-only' },
        { title: 'Part 3 — How Skill Chunking Appears in Animals: Neuroscience Evidence and Four Crucial Surprises', slug: 'part-3-how-skill-chunking-appears-in-animals-neuroscience-evidence-and-four-crucial-surprises' },
        { title: 'Part 4 — Noise Dynamics: Do Compiled Sequences Purify or Corrupt Over Repeated Use?', slug: 'part-4-noise-dynamics-do-compiled-sequences-purify-or-corrupt-over-repeated-use' },
        { title: 'Part 5 — Does Mastering Sophisticated Skills Obliterate Simple Skills? (Doctors, Musicians, Chess Masters & Microglia)', slug: 'part-5-does-mastering-sophisticated-skills-obliterate-simple-skills-doctors-musicians-chess-masters-microglia' },
        { title: 'Part 6 — Adversarial Red-Team: Seven Hard Reasons Why Skill Chunking Will Fail Here', slug: 'part-6-adversarial-red-team-seven-hard-reasons-why-skill-chunking-will-fail-here' },
        { title: 'Part 7 — Decision Matrix, Architectural Alternatives & Go / No-Go Verdict', slug: 'part-7-decision-matrix-architectural-alternatives-go-no-go-verdict' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    },
    {
      num: '17',
      slug: 'block6-cortico-hippocampal-cortex-v3',
      file: 'Block6_Cortico_Hippocampal_Cortex_v3.md',
      shortTitle: '17 · Block 6 Cortex (v3.0)',
      pillar: 'Block 6 Cortico-Hippocampal World Model · Linear-Skip TD(λ) · TD-MPC2 · GCSL/HER · Benchmark B',
      arc: 'empirical',
      versions: ['v3.0'],
      topics: ['Architecture', 'Motor Control', 'Memory & Replay', 'Manipulation'],
      demos: ['demo-04', 'demo-03', 'demo-06', 'diagram-conceptual', 'diagram-math'],
      dependsOn: ['design-note-03-architectural-wall-block6-horizon', 'continuous-reflexes-mode-latching-long-range-memory-v2'],
      orderLatest: 22,
      mapLabel: 'Block 6 v3.0',
      title: 'Crossing the Decorticate Wall (MVP-Full v3.0): A Compact Cortico-Hippocampal World Model & Continuous Planner (Block 6) Atop the Autopoietic Survival Chassis',
      summary: 'Implements opt-in removable Block 6 (INV-06, 36k–59k pure-NumPy params) atop the bit-exact frozen Blocks 0–5 chassis: THAL Weber–Fechner lateral contrast, linear-skip V(x) trained on fresh unbiased H=8 TD(λ), exact 1-step twin Q1/Q2 with zero entropy pedestal, 8×-scaled dynamics ensemble + TD-MPC2 H=2 lookahead + Plan2Explore, correlated OU sweep arcs, GCSL/HER over a 64-slot Frontier Archive, 600 s state-swap windfall linker, and NREM SHY + Dohare–Sutton dormant-neuron recycling. On 6-seed Benchmark B (60 d), v3.0 breaks Demo 04.2 (No G4.5) from 0/6 to 4/6 G4 graduations (1/6 full G5 graduation Day 27, 4.93× 2×2 deliveries, 89× 1×1 relays, 3.36× cleaner grasp hygiene), pushes Demo 03 coached_knee from 0/6 to 5/6 P2L5, and achieves 0/6 collapse (Es=0.952) in Demo 03 wild_baseline—while cleanly isolating two follow-up branches: 60 Hz B1 reflex stabilization under Block 6 for 7-DoF Demo 06, and the 150 s P2L5/wild-caching horizon.',
      words: 5263,
      readMin: 23,
      tables: 7,
      diagrams: 1,
      highlights: ['47k-Param Block 6', 'Demo 04.2 No G4.5: 4/6 G4 (89× 1×1)', 'Zero Entropy Pedestal', 'TD-MPC2 + GCSL/HER', 'Demo 03: 5/6 P2L5 & 0/6 Wild Collapse'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: 'Part 1 — Motivation & Design Constraints (Operationalizing `INV-06`)', slug: 'part-1-motivation-design-constraints-operationalizing-inv-06' },
        { title: 'Part 2 — Architecture & Exact Mathematical Specification of `Block 6`', slug: 'part-2-architecture-exact-mathematical-specification-of-block-6' },
        { title: 'Part 3 — Engineering Forensics: Six Pathologies Diagnosed & Solved En Route to `v3.0`', slug: 'part-3-engineering-forensics-six-pathologies-diagnosed-solved-en-route-to-v30' },
        { title: 'Part 4 — Verification & Benchmark B Head-to-Head Results (6 Seeds × 60 Days)', slug: 'part-4-verification-benchmark-b-head-to-head-results-6-seeds-60-days' },
        { title: 'Part 5 — Synthesis & Two Parallel Research Branches Ahead', slug: 'part-5-synthesis-two-parallel-research-branches-ahead' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    },
    {
      num: '18',
      slug: 'navigating-learned-skill-manifolds-smdp-primitives',
      file: 'Navigating_Learned_Skill_Manifolds_SMDP_Primitives.md',
      shortTitle: '18 · Skill Manifolds (SMDP)',
      pillar: 'RL/LBM Movement Primitives · Unitree G1 Skill Manifolds · Variable-Duration SMDP · Intra-Option Safety Interruption',
      arc: 'empirical',
      versions: ['v4.1'],
      topics: ['Architecture', 'Motor Control', 'Memory & Replay', 'Manipulation'],
      demos: ['demo-07', 'diagram-conceptual'],
      dependsOn: ['design-note-07-streaming-analog-ca3-hil-v41', 'hierarchical-skill-chunking-audit-red-team'],
      orderLatest: 27,
      mapLabel: 'Skill Manifolds',
      title: 'Navigating Learned Humanoid Skill Manifolds: Semi-MDP Control, Variable-Duration Feedback Loops, and Intra-Option Safety Interruption over RL & LBM Movement Primitives',
      summary: 'Opens the Android & Skill-Manifold Trilogy (Papers 18–20) by asking what happens when MVP-Full v4.1 stops emitting raw actuator torques and instead navigates pretrained RL whole-body humanoid skill manifolds (BFM-Zero, ULTRA, SONIC/GRAIL, FAST, BeyondMimic, LeVERB on Unitree G1) and visuomotor LBM/VLA action chunkers (TRI LBM 1.0, π0.7 RTC). Formalizes the resulting longer, stochastically variable feedback loop (τ ∈ [0.15, 4.0] s) as a continuous-latent Semi-MDP (SMDP) with variable-duration γ^τ discounting and continuous-time eligibility traces; compares hyperspherical steering vs. discrete options vs. residual delta blending; derives a three-tier intra-option safety and balance-preserving pain interruption protocol; maps the lift onto MVP-Full v4.1 while preserving INV-01..07; and red-teams six failure modes including the Frozen Primitive Ceiling.',
      words: 6594,
      readMin: 29,
      tables: 3,
      diagrams: 1,
      highlights: ['Unitree G1 RL & LBM Taxonomy', 'Continuous-Latent SMDP (γ^τ)', '3-Tier Intra-Option Balance Abort', 'MVP-Full v4.1 INV-01..07 Mapping', '6-Point Adversarial Red-Team'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: 'Part 1 — From Raw Motor Chords to Learned Skill Manifolds: Survey of 2024–2026 Humanoid & LBM Primitives', slug: 'part-1-from-raw-motor-chords-to-learned-skill-manifolds-survey-of-20242026-humanoid-lbm-primitives' },
        { title: 'Part 2 — The Longer-Feedback-Loop Problem: Formalizing Skill-Manifold Navigation as a Continuous-Latent Semi-MDP (`SMDP`)', slug: 'part-2-the-longer-feedback-loop-problem-formalizing-skill-manifold-navigation-as-a-continuous-latent-semi-mdp-smdp' },
        { title: 'Part 3 — Geometry of the Skill Manifold $\\mathcal{M}_{\\text{skill}}$: Steering Coordinates $z_t$ vs. Discrete Options vs. Residual Blending', slug: 'part-3-geometry-of-the-skill-manifold-mathcalmtextskill-steering-coordinates-zt-vs-discrete-options-vs-residual-blending' },
        { title: 'Part 4 — Intra-Option Safety, Nociception & Early Interruption: Solving the "Committed Primitive" Trap', slug: 'part-4-intra-option-safety-nociception-early-interruption-solving-the-committed-primitive-trap' },
        { title: 'Part 5 — Exact Structural Mapping onto `MVP-Full v4.1` (Preserving `INV-01..07`)', slug: 'part-5-exact-structural-mapping-onto-mvp-full-v41-preserving-inv-0107' },
        { title: 'Part 6 — Adversarial Red-Team: Six Failure Modes of Skill-Manifold SMDP Navigation', slug: 'part-6-adversarial-red-team-six-failure-modes-of-skill-manifold-smdp-navigation' },
        { title: 'Part 7 — Synthesis & Bridge to Paper 19', slug: 'part-7-synthesis-bridge-to-paper-19' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    },
    {
      num: '19',
      slug: 'the-missing-autopoietic-middle-humanoid-control',
      file: 'The_Missing_Autopoietic_Middle_Humanoid_Control.md',
      shortTitle: '19 · Autopoietic Middle',
      pillar: 'Two-Tier S2/S1 Humanoid Audit · 7-Criterion Autopoiesis Matrix · MVP-Full v4.1 HIL Proof · Midbrain Homology',
      arc: 'empirical',
      versions: ['v4.1'],
      topics: ['Architecture', 'Motor Control', 'Forensics', 'Memory & Replay'],
      demos: ['demo-07', 'demo-08', 'diagram-conceptual'],
      dependsOn: ['navigating-learned-skill-manifolds-smdp-primitives', 'curiosity-planning-alife-vs-ai', 'design-note-07-streaming-analog-ca3-hil-v41'],
      orderLatest: 28,
      mapLabel: 'Autopoietic Mid',
      title: 'The Missing Autopoietic Middle: Why Two-Tier System 1 / System 2 Humanoid Stacks Fail Continual Embodied Adaptation — and How `MVP-Full v4.1` Fills the Gap',
      summary: 'Audits seven leading 2025–2026 two-tier System 2 / System 1 humanoid stacks (Helix, GR00T N1/N1.7, Hi Robot / π0.5–π0.7, TRI LBM 1.0, LeVERB, FAST / BFM-Zero) across seven operational criteria of autopoietic continual agency—scoring 0/7 to 1/7 vs. 7/7 for MVP-Full v4.1. Diagnoses five recurring field failure modes of allopoietic two-tier stacks (silent actuator wear, the retry loop of death, blind thermal/battery self-destruction, same-day anterograde amnesia, and compute-coupled fragility); explains why biological evolution seated a continually plastic subcortical–limbic–hippocampal middle between neocortex and spine; cites verified MVP-Full v4.1 empirical proof (~366 KB, Day-6 L5 quadruped, 6-bit noisy memristor L5, live Sever FL & Ice recovery); and specifies the exact wiring of MVP-Full v4.1 as the Autopoietic Middle of a humanoid robot.',
      words: 3715,
      readMin: 17,
      tables: 1,
      diagrams: 1,
      highlights: ['7-Stack Autopoietic Audit (0/7 vs 7/7)', '5 Allopoietic Field Failure Modes', 'Evolutionary Midbrain Homology', 'MVP-Full v4.1 (~366 KB) HIL Proof', 'Humanoid Autopoietic Middle Wiring'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: 'Part 1 — Auditing the 2025–2026 Two-Tier Humanoid Consensus', slug: 'part-1-auditing-the-20252026-two-tier-humanoid-consensus' },
        { title: 'Part 2 — Five Structural Failure Modes of Allopoietic Two-Tier Humanoids', slug: 'part-2-five-structural-failure-modes-of-allopoietic-two-tier-humanoids' },
        { title: 'Part 3 — Biological Homology: Why Evolution Never Bolted a Neocortex Directly onto Spinal Reflexes', slug: 'part-3-biological-homology-why-evolution-never-bolted-a-neocortex-directly-onto-spinal-reflexes' },
        { title: 'Part 4 — Empirical Proof from `MVP-Full v4.1`: A Zero-RAM, Pure-Analog, HIL-Ready Autopoietic Middle', slug: 'part-4-empirical-proof-from-mvp-full-v41-a-zero-ram-pure-analog-hil-ready-autopoietic-middle' },
        { title: 'Part 5 — Wiring `MVP-Full v4.1` as the Autopoietic Middle of a Humanoid Robot', slug: 'part-5-wiring-mvp-full-v41-as-the-autopoietic-middle-of-a-humanoid-robot' },
        { title: 'Part 6 — Candid Scope Limits & Bridge to Paper 20', slug: 'part-6-candid-scope-limits-bridge-to-paper-20' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    },
    {
      num: '20',
      slug: 'asynchronous-llm-neocortex-android-architecture',
      file: 'Asynchronous_LLM_Neocortex_Android_Architecture.md',
      shortTitle: '20 · LLM Neocortex Android',
      pillar: 'Three-Tier Android Topology · Bounded Advisory Channels · INV-06 Graceful Degradation · 4-Band Corrigibility · Unitree G1 Roadmap',
      arc: 'empirical',
      versions: ['v4.1'],
      topics: ['Architecture', 'Motor Control', 'Memory & Replay', 'Curriculum & LIMA'],
      demos: ['demo-07', 'diagram-conceptual', 'diagram-math'],
      dependsOn: ['the-missing-autopoietic-middle-humanoid-control', 'triad-system-architecture-prompt', 'design-note-07-streaming-analog-ca3-hil-v41'],
      orderLatest: 29,
      mapLabel: 'Android Tier 3',
      title: 'The Asynchronous LLM Neocortex: A Three-Tier Android Architecture Uniting Frontier Semantics, the `MVP-Full v4.1` Autopoietic Middle, and Pretrained Humanoid Skill Manifolds',
      summary: 'Completes the Android & Skill-Manifold Trilogy by designing a complete three-tier android architecture uniting a strictly removable (INV-06) 0.1–2 Hz frontier LLM/VLM Neocortex, the 5.5–60 Hz MVP-Full v4.1 Zero-RAM Pure-Analog Autopoietic Middle (~366 KB PCB/HIL-ready), and 50–200 Hz pretrained RL/LBM humanoid skill manifolds. Specifies four bounded downward advisory channels (goal embedding, Ng–Harada–Russell capped potential shaping, soft skill-manifold prior bias α_neo ≤ 0.45, and 5-HT tempo modulation) plus upward interoceptive/fault telemetry; proves INV-06 graceful degradation under 0.5–5 s lag, cloud severance, and unsafe hallucinations; resolves Paper 12\'s Self-Preservation Paradox via a Four-Band Viability & Corrigibility Arbiter; explains emergent "android" physical and social smoothness; and defines a falsifiable 4-stage Unitree G1 MuJoCo validation roadmap (G1-Bench 01→04).',
      words: 4338,
      readMin: 19,
      tables: 4,
      diagrams: 1,
      highlights: ['3-Tier Android Topology (0.1–200 Hz)', '4 Bounded Advisory Channels', 'INV-06 Graceful Degradation', '4-Band Viability & Corrigibility Lattice', 'Unitree G1 MuJoCo Roadmap (G1-Bench 01→04)'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: 'Part 1 — The Complete Three-Tier Android Topology (`0.1–2 Hz` ↔ `5.5–60 Hz` ↔ `50–200 Hz`)', slug: 'part-1-the-complete-three-tier-android-topology-012-hz-5560-hz-50200-hz' },
        { title: 'Part 2 — Bounded Semantic-to-Skill-Manifold Grounding: How the Neocortex Guides Without Micromanaging', slug: 'part-2-bounded-semantic-to-skill-manifold-grounding-how-the-neocortex-guides-without-micromanaging' },
        { title: 'Part 3 — Operationalizing `INV-06`: Strict Removability & Graceful Degradation', slug: 'part-3-operationalizing-inv-06-strict-removability-graceful-degradation' },
        { title: 'Part 4 — Solving Paper 12\'s Self-Preservation Paradox: The Four-Band Arbitration & Corrigibility Lattice', slug: 'part-4-solving-paper-12s-self-preservation-paradox-the-four-band-arbitration-corrigibility-lattice' },
        { title: 'Part 5 — Why Three Tiers Suddenly Produce "Android" Smoothness', slug: 'part-5-why-three-tiers-suddenly-produce-android-smoothness' },
        { title: 'Part 6 — Falsifiable Unitree G1 MuJoCo Validation Roadmap (`G1-Bench 01 → 04`)', slug: 'part-6-falsifiable-unitree-g1-mujoco-validation-roadmap-g1-bench-01-04' },
        { title: 'Part 7 — Conclusion: From Blind Survival Chassis to Embodied Android', slug: 'part-7-conclusion-from-blind-survival-chassis-to-embodied-android' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    },
    {
      num: '21',
      slug: 'symbiotic-two-robot-teleop-narrow-waist-coadaptation',
      file: 'Symbiotic_Two_Robot_Teleop_Narrow_Waist_CoAdaptation.md',
      shortTitle: '21 · Symbiotic Teleop',
      pillar: 'Two-Robot Symbiosis · Narrow-Waist Bow-Tie Protection · Sensory-Port Reins (Arch A) · Coupled-Oscillator Co-Adaptation · Demo 09 → Dexterity',
      arc: 'symbiotic',
      versions: ['v4.1'],
      topics: ['Symbiotic Teleop', 'Architecture', 'Motor Control', 'Curriculum & LIMA', 'Manipulation'],
      demos: ['demo-09', 'demo-07', 'demo-06', 'diagram-conceptual'],
      dependsOn: ['asynchronous-llm-neocortex-android-architecture', 'design-note-07-streaming-analog-ca3-hil-v41', 'continuous-reflexes-mode-latching-long-range-memory-v2'],
      orderLatest: 30,
      mapLabel: 'Symbiotic Teleop',
      title: 'Symbiotic Two-Robot Teleoperation: Narrow-Waist Structural Coupling, Co-Adaptive Middleware, and Operator-Agnostic Control Over an Autopoietic Chassis',
      summary: 'Reframes LLM robotics from native motor control to operator-agnostic teleoperation: treats humans and frozen LLMs/VLMs as interchangeable pilots wearing the same heavily constrained "FPV goggles + gamepad" narrow waist over an autopoietic continual-learning chassis (MVP-Full v4.1). Synthesizes five literatures (Doyle–Csete bow-tie constraints that deconstrain, Goyal–Bengio Shared Global Workspace, Maturana–Varela structural coupling, Flemisch H-Metaphor & Hu et al. 2026 L2C fading coaching, Kelso HDC & Madduri et al. 2026 NMI two-learner co-adaptation, and Guo et al. 2026 RoboDawn closed-loop VLM teleop); specifies Architecture A (Primary: pure sensory-port structural coupling extending Demo 07 K=10→14 with zero edits to MVP-Full v4.1) while formally notating Architecture B (Follow-Up Variant: H-Metaphor action/manifold blending) behind an empirical gate; defines the five-stage Symb-Bench 01→05 protocol on Testbed A (Demo 07 3D MuJoCo Quadruped) plus a 6-point red-team; and charts Stage 2 transfer back to fine manipulation (Demo 06 7-DoF 3-Finger Rig — returning to the project namesake dexterity).',
      words: 8001,
      readMin: 36,
      tables: 5,
      diagrams: 1,
      highlights: ['Human ≅ LLM Teleop Equivalence', 'Bow-Tie Narrow-Waist Protection', 'Arch A: Reins as Touch Sensors (0 Core Edits)', 'Arch B Notated: H-Metaphor Blending', 'Symb-Bench 01→05 (Demo 07 → Demo 06)'],
      sections: [
        { title: 'Abstract', slug: 'abstract' },
        { title: 'Part 1 — The Core Reframing: From Native Control to Two-Robot Symbiotic Teleoperation', slug: 'part-1-the-core-reframing-from-native-control-to-two-robot-symbiotic-teleoperation' },
        { title: 'Part 2 — Cross-Disciplinary Literature Survey & Exact Research Gap', slug: 'part-2-cross-disciplinary-literature-survey-exact-research-gap' },
        { title: 'Part 3 — Formal System Architecture: The Narrow-Waist Symbiotic Stack', slug: 'part-3-formal-system-architecture-the-narrow-waist-symbiotic-stack' },
        { title: 'Part 4 — Middleware Architectures: Architecture A (Primary) & Architecture B (Notated Follow-Up Branch)', slug: 'part-4-middleware-architectures-architecture-a-primary-architecture-b-notated-follow-up-branch' },
        { title: 'Part 5 — Primary Experimental Testbed (`Testbed A`): `Demo 07` 3D MuJoCo 4.1.0 Bio-Quadruped', slug: 'part-5-primary-experimental-testbed-testbed-a-demo-07-3d-mujoco-410-bio-quadruped' },
        { title: 'Part 6 — Adversarial Red-Team: Six Failure Modes to Watch For Experimentally', slug: 'part-6-adversarial-red-team-six-failure-modes-to-watch-for-experimentally' },
        { title: 'Part 7 — Stage 2 Horizon: Returning to `dexterity` (Fine Manipulation)', slug: 'part-7-stage-2-horizon-returning-to-dexterity-fine-manipulation' },
        { title: 'Part 8 — Summary & Implementation Readiness Checklist', slug: 'part-8-summary-implementation-readiness-checklist' },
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
      arc: 'companions',
      versions: ['v1.1'],
      topics: ['Curriculum & LIMA', 'Memory & Replay', 'Manipulation'],
      demos: ['demo-04'],
      dependsOn: ['coaching-curricula-autopoietic-constructs'],
      orderLatest: 15,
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
      arc: 'companions',
      versions: ['v1.2', 'v2.0'],
      topics: ['Memory & Replay', 'Architecture'],
      demos: ['demo-04', 'diagram-math'],
      dependsOn: ['curiosity-planning-alife-vs-ai', 'consultation-01-astra-caching-curriculum'],
      orderLatest: 16,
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
      arc: 'companions',
      versions: ['v2.0'],
      topics: ['Forensics', 'Motor Control', 'Curriculum & LIMA'],
      demos: ['demo-05', 'demo-06'],
      sourceDemos: ['demo-05'],
      dependsOn: ['continuous-reflexes-mode-latching-long-range-memory-v2', 'behavioral-forensics-negative-feedback-motor-hygiene'],
      orderLatest: 19,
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
      num: 'N03',
      kind: 'note',
      badge: 'Design Note 03',
      attribution: 'Strategic Progress Audit & Architecture Horizon Note · Decorticate Wall & Block 6 Bridge',
      slug: 'design-note-03-architectural-wall-block6-horizon',
      file: 'ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md',
      repoPath: 'architecture/ARCHITECTURAL_WALL_AND_BLOCK6_HORIZON.md',
      shortTitle: 'Note 03 · Block 6 Horizon',
      pillar: 'Progress Scorecard · Decerebrate Cat Wall · RL Breakthroughs vs. Crutches · Analog Local Learning · Block 6 Glue',
      arc: 'companions',
      versions: ['v2.0'],
      topics: ['Architecture', 'Memory & Replay', 'Motor Control', 'Manipulation'],
      demos: ['demo-06', 'demo-04', 'diagram-conceptual', 'diagram-math'],
      dependsOn: ['hierarchical-skill-chunking-audit-red-team', 'continuous-reflexes-mode-latching-long-range-memory-v2'],
      orderLatest: 21,
      mapLabel: 'Block 6 Horizon',
      title: 'Design Note 03: Progress Audit, the Decorticate Wall, RL\'s Multi-Step Breakthroughs, and the Block 6 Grounding Bridge',
      summary: 'Candid progress report across Demos 01–06 and MVP-Full v1.0–v2.0 diagnosing the recurring 2+ unrewarded-step wall (Demo 03 >75 px, Demo 04.2 without G4.5, Demo 06 D4 L2 0/6, D6, wild caching) as the exact ceiling of a ~26.5k-parameter linear subcortical chassis ("decerebrate cat"). Contrasts four genuine RL multi-step breakthroughs (HER hindsight learning, DreamerV3/TD-MPC2 latent world models, Successor/FB reachability maps, Go-Explore/Plan2Explore) against four quiet RL crutches (parallel GPU clones, oracle reward shaping, human demos, static plasticity-loss evaluation); maps Predictive Coding & Equilibrium Propagation as local-learning paths to future analog/neuromorphic hardware; and frames the Blocks 0–5 ↔ Block 6 interface as the real-time "grounding glue" seating spatial intelligence in the physical present.',
      words: 3051,
      readMin: 14,
      tables: 4,
      diagrams: 1,
      highlights: ['Decerebrate Cat Ceiling', 'HER + Latent World Models', 'RL Crutches vs. Breakthroughs', 'Analog Local Learning (PC/EqProp)', 'Block 6 Grounding Glue'],
      sections: [
        { title: '1. Honest Progress Scorecard (Demos 01 → 06, v1.0 → v2.0)', slug: '1-honest-progress-scorecard-demos-01-06-v10-v20' },
        { title: '2. Architectural Autopsy: Why Tweaking v2.0 Won\'t Budge the Wall (The "Decerebrate Cat" Ceiling)', slug: '2-architectural-autopsy-why-tweaking-v20-wont-budge-the-wall-the-decerebrate-cat-ceiling' },
        { title: '3. How Modern RL Broke Through This Exact Wall (4 Genuine Weapons vs. 4 Quiet Crutches)', slug: '3-how-modern-rl-broke-through-this-exact-wall-4-genuine-weapons-vs-4-quiet-crutches' },
        { title: '4. Distance Estimate, Hardware Realities, and the "Grounding Glue" Thesis', slug: '4-distance-estimate-hardware-realities-and-the-grounding-glue-thesis' },
        { title: '5. Three Strategic Forks & Next Research Direction', slug: '5-three-strategic-forks-next-research-direction' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    },
    {
      num: 'N04',
      kind: 'note',
      badge: 'Design Note 04',
      attribution: 'Empirical Branch Outcomes Audit · Sibling Branches v3.1-b1 (#2) & v3.1-b2 (#3) off MVP-Full v3.0',
      slug: 'design-note-04-block6-branch-outcomes-v31',
      file: 'BLOCK6_BRANCH_OUTCOMES_V31.md',
      repoPath: 'architecture/BLOCK6_BRANCH_OUTCOMES_V31.md',
      shortTitle: 'Note 04 · v3.1 Branches',
      pillar: '60 Hz Cortically-Gated B1 Spinal Reflex · Golgi Ib · 7-DoF D1→D6 · Delayed-Payoff Schema Bank · Demo 03 Ecology Autopsy',
      arc: 'companions',
      versions: ['v3.0', 'v3.1'],
      topics: ['Architecture', 'Motor Control', 'Memory & Replay', 'Manipulation', 'Forensics'],
      demos: ['demo-06', 'demo-04', 'demo-03', 'diagram-conceptual', 'diagram-math'],
      dependsOn: ['block6-cortico-hippocampal-cortex-v3'],
      orderLatest: 23,
      mapLabel: 'v3.1 Branches',
      title: 'Design Note 04: Sibling Research Branch Outcomes Beyond MVP-Full v3.0 — Hierarchical 60 Hz Spinal Reflexes (#2) vs. Long-Horizon Caching & Ecological Diagnostics (#3)',
      summary: 'Candid multi-seed empirical audit of two sibling research branches off MVP-Full v3.0 (1029226). Branch 1 (#2, research/v3.1-b1-reflex-under-b6, d18f079) layers a 60 Hz cortically-gated B1 MOSAIC spinal-cerebellar stabilizer + Golgi Ib pain reflex and smooth alliesthesic floor underneath 5.5 Hz Block 6, achieving a total cross-embodiment breakthrough: 6/6 (100%) full G1→G5 graduation on Demo 04.2 No G4.5 (394 1×1 continuous relays, Es=1.00) AND 6/6 D4 (100%, was 0/6), 5/6 D5 360°, 2/6 full D1→D6 graduation on the 7-DoF 3-Finger Rig (Demo 06, 357.2 gaits, 84.2 screw completions). Branch 2 (#3, research/v3.1-long-horizon-caching, c3fcf83) validates a wireheading-proof Hippocampal Delayed-Payoff Schema Bank with a K×K Net-Transport Conservation Law (Arm B3: 2/2 vs 0/2 P2L5, 71–86% windfall recall) while isolating four interacting world-ecology defects in Demo 03 (instant unseal, 1.0× unmatured odor, mid-carry swallowing, and B0A hibernation surviving 5.5-day Winters).',
      words: 3402,
      readMin: 15,
      tables: 5,
      diagrams: 1,
      highlights: ['Demo 06: 6/6 D4 · 5/6 D5 · 2/6 D6', 'Demo 04.2: 6/6 Full G1→G5 (394 1×1)', '60 Hz B1 + Golgi Ib Under B6', 'Wireheading-Proof K×K Schema Bank', '4-Part Demo 03 Ecology Autopsy'],
      sections: [
        { title: 'Executive Summary: Two Starkly Different Outcomes', slug: 'executive-summary-two-starkly-different-outcomes' },
        { title: 'Part 1 — Branch 1 (#2): 60 Hz Cortically-Gated B1 Spinal Reflex Underneath 5.5 Hz Block 6', slug: 'part-1-branch-1-2-60-hz-cortically-gated-b1-spinal-reflex-underneath-55-hz-block-6' },
        { title: 'Part 2 — Branch 2 (#3): Long-Horizon Caching (150 s P2L5 & Wild Seasons)', slug: 'part-2-branch-2-3-long-horizon-caching-150-s-p2l5-wild-seasons' },
        { title: 'Part 3 — Comparative Synthesis & Decision Frame Before #4 (Path 2 Analog Local Learning)', slug: 'part-3-comparative-synthesis-decision-frame-before-4-path-2-analog-local-learning' }
      ]
    },
    {
      num: 'N05',
      kind: 'note',
      badge: 'Design Note 05',
      attribution: 'Scientific Audit & Architecture Upgrade · Demo 04.4 & MVP-Full v3.2',
      slug: 'design-note-05-demo044-exponential-unseen-g6-v32',
      file: 'DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md',
      repoPath: 'architecture/DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md',
      shortTitle: 'Note 05 · Demo 04.4 & v3.2',
      pillar: 'Convex Exponential Curve · Unseen-Reward Wait Pad · 0% Chemotaxis Gate · 5-HT Differential Anticipation (H_slow)',
      arc: 'companions',
      versions: ['v3.2'],
      topics: ['Architecture', 'Curriculum & LIMA', 'Memory & Replay', 'Motor Control', 'Forensics'],
      demos: ['demo-04', 'diagram-conceptual', 'diagram-math'],
      dependsOn: ['design-note-04-block6-branch-outcomes-v31', 'coaching-curriculum-spec'],
      orderLatest: 24,
      mapLabel: 'Demo 04.4 v3.2',
      title: 'Design Note 05: Fixing Curriculum Curvature & Scent-Stacking Confounds (Demo 04.4) and Serotonin-Gated Differential Anticipation (MVP-Full v3.2)',
      summary: 'Fixes two genuine methodological flaws exposed during review of Demo 04.3: (1) replaces the inverted concave logarithmic ramp with a strictly accelerating convex exponential curve (β=2.2: 30→50→81→129→204→320 px), and (2) replaces the scent-confounded Marshmallow Gate (where stacked 3× food let stateless chemotaxis cheat at 100%) with an un-cheatable Unseen-Reward Wait Pad (0 food inside before dwell, closer 1× temptation on L4–L6, 18–28 s compensatory empty ITIs, DumbChemotaxisAgent == 0/120 = 0.0%). Upgrades MVP-Full to v3.2 with an additive serotonin-gated differential anticipatory critic (H_slow=108=19.4 s, Q_fast + β_5HT·Q_slow, 19.4 s Post-Outcome Matured SWR, 3-scale striatal dwell clock, cortical-stillness spinal attenuation; Py↔JS parity 6.97e-14). Across 6 seeds (32 d), v3.2 achieves 52.2% mean delayed choice (134/271 = 49.4%, 5/6 L3+, 4/6 L4+, s101 L5 8.0 s, zero-shot L6 12 s SATED 4/20 vs HUNGRY 0/11) versus 10.1% for v3.1 (collapsing to 1/209 = 0.5% on Days 27–32), 12.5% for v2.0, and 0.0% for DumbChemotaxisAgent.',
      words: 3058,
      readMin: 14,
      tables: 3,
      diagrams: 1,
      highlights: ['Convex Exponential β=2.2', 'Unseen-Reward Wait Pad (0% Chemo)', 'v3.2 5-HT H_slow (52.2% vs 10.0%)', '19.4 s Post-Outcome Matured SWR', 'Frozen Sated vs. Hungry Switch'],
      sections: [
        { title: 'Executive Summary', slug: 'executive-summary' },
        { title: '1. Scientific Audit & World Upgrade (Demo 04.4)', slug: '1-scientific-audit-world-upgrade-demo-044' },
        { title: '2. Architecture of MVP-Full v3.2: Serotonin-Gated Differential Anticipation', slug: '2-architecture-of-mvp-full-v32-serotonin-gated-differential-anticipation' },
        { title: '3. Engineering Forensics: Six Pathologies Diagnosed & Solved', slug: '3-engineering-forensics-six-pathologies-diagnosed-solved' },
        { title: '4. Six-Seed Apples-to-Apples Benchmark Ledger (Demo 04.4 G1 → G6, 32 Days)', slug: '4-six-seed-apples-to-apples-benchmark-ledger-demo-044-g1-g6-32-days' },
        { title: '5. Non-Regression, Parity Verification & Candid Open Frontiers', slug: '5-non-regression-parity-verification-candid-open-frontiers' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    },
    {
      num: 'N06',
      kind: 'note',
      badge: 'Design Note 06',
      attribution: 'Path 2 Analog-Compatible Local Learning · MVP-Full v4.0 & Demo 08',
      slug: 'design-note-06-analog-local-learning-cortex-v40',
      file: 'ANALOG_LOCAL_LEARNING_CORTEX_V40.md',
      repoPath: 'architecture/ANALOG_LOCAL_LEARNING_CORTEX_V40.md',
      shortTitle: 'Note 06 · Analog v4.0',
      pillar: 'Zero-Backprop Block 6 · Precision-Weighted PCN · Dendritic Shunting · Kolen–Pollack 0-WT · Local Homeostasis · Centered ±β EqProp',
      arc: 'companions',
      versions: ['v4.0'],
      topics: ['Architecture', 'Motor Control', 'Memory & Replay', 'Manipulation', 'Forensics'],
      demos: ['demo-08', 'demo-04', 'diagram-conceptual', 'diagram-math'],
      dependsOn: ['design-note-03-architectural-wall-block6-horizon', 'design-note-04-block6-branch-outcomes-v31'],
      orderLatest: 25,
      mapLabel: 'Analog v4.0',
      title: 'Design Note 06: Path 2 Analog-Compatible Local Learning (MVP-Full v4.0 & Demo 08) — Precision-Weighted Predictive Coding, Kolen–Pollack Feedback, and Centered Equilibrium Propagation',
      summary: 'Replaces 100% of digital backpropagation inside Block 6 with a standalone analog-compatible local-learning cortex (block6_analog_cortex.py/.js, 0 .backward() calls, leaving v3.0–v3.2 bit-identical). Documents three real-time RL stability discoveries (Friston precision-weighted PCN + dendritic shunting C_i; impedance-tapered Centered ±β EqProp; Kolen–Pollack decay-vs-capacity & local_homeo floor calibration) and full 60-day benchmarks on canonical Demo 04.2 (No G4.5): 6-seed Pure Analog (4.0-analog — zero backprop, zero weight transport, zero Adam) scores 6/6 G3 & G4 L6+, 4/6 FULL G1→G5 graduation (d36–41), 120 1×1 relays (1.35× digital v3.0, 120× subcortical v2.0), kp=1.000 (6/6), and cos=0.967, alongside 5-rung ablations including 6-bit noisy memristors (G4 L6, 9 1×1 relays) and zero-error-cell EqProp (2/2 G3, G4 L4–L5).',
      words: 4065,
      readMin: 18,
      tables: 3,
      diagrams: 1,
      highlights: ['Pure Analog (0 BP/WT/Adam): 4/6 G5 · 6/6 G4 L6+ · 120 1×1', 'KP B ↔ W^T = 1.000 (6/6) · cos = 0.967', 'PCN s101 GRAD(G5) d29 (90 1×1)', '6-Bit Noisy Memristor: 2/2 G3 · G4 L6 (9 1×1)', 'Zero-Error-Cell Centered ±β EqProp (2/2 G3)'],
      sections: [
        { title: 'Executive Summary', slug: 'executive-summary' },
        { title: '1. System Architecture: Zero-Backprop Local Credit Assignment Across Blocks 0–6', slug: '1-system-architecture-zero-backprop-local-credit-assignment-across-blocks-0-6' },
        { title: '2. Exact Mathematical Specification of Block6AnalogCortex (v4.0)', slug: '2-exact-mathematical-specification-of-block6analogcortex-v40' },
        { title: '3. Engineering Forensics: Three Real-Time Stability Discoveries', slug: '3-engineering-forensics-three-real-time-stability-discoveries' },
        { title: '4. Empirical Benchmarks on Canonical Demo 04.2 (No G4.5)', slug: '4-empirical-benchmarks-on-canonical-demo-042-no-g45' },
        { title: '5. Candid Remaining Silicon Gaps (What Is Analog vs. Still Digital Proxy)', slug: '5-candid-remaining-silicon-gaps-what-is-analog-vs-still-digital-proxy' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    },
    {
      num: 'N07',
      kind: 'note',
      badge: 'Design Note 07',
      attribution: 'Zero-RAM Pure-Analog Streaming Brain & HIL Wire Contract · MVP-Full v4.1 (Demos 07 & 08)',
      slug: 'design-note-07-streaming-analog-ca3-hil-v41',
      file: 'STREAMING_ANALOG_CA3_HIL_V41.md',
      repoPath: 'architecture/STREAMING_ANALOG_CA3_HIL_V41.md',
      shortTitle: 'Note 07 · Zero-RAM v4.1',
      pillar: 'Zero-RAM Streaming CA3 (232 States · 130 KB) · batch=1 1D PCN + Tag-and-Capture · Serial WTA · Local NLMS · 8-Substep RC Actuation · 18-in/4-out HIL',
      arc: 'companions',
      versions: ['v4.1'],
      topics: ['Architecture', 'Motor Control', 'Memory & Replay', 'Manipulation', 'Forensics'],
      demos: ['demo-07', 'demo-08', 'diagram-conceptual', 'diagram-math'],
      dependsOn: ['design-note-06-analog-local-learning-cortex-v40'],
      orderLatest: 26,
      mapLabel: 'Zero-RAM v4.1',
      title: 'Design Note 07: Closing Every Remaining Digital Proxy (`MVP-Full v4.1`) — Zero-RAM-Replay Pure-Analog Streaming Cortex, Hippocampal CA3 Engrams, Local NLMS, Analog RC Actuation, and the PC ↔ PCB HIL Wire Contract',
      summary: 'Closes 100% of Design Note 06 §5\'s remaining digital proxies in standalone Block6StreamingAnalogCortex (block6_streaming_cortex.py/.js, leaving v1.0–v4.0 bit-identical): zero 24k RAM replay (232-state CA3 circuit = 130.2 KB), strictly batch=1 1D PCN (cos=0.99999) + Frey–Morris Synaptic Tag-and-Capture, NREM-only epistemic CA3 dreaming, serial WTA lookahead, 8-substep Gauss–Seidel analog RC actuation (2.79e-12 vs exact inverse), calibrated local NLMS (0 M×M P matrix), and a frozen 18-in/4-out @ 60 Hz PC ↔ PCB HIL wire contract. Documents seven streaming-analog engineering discoveries and full verified benchmarks: on 3D MuJoCo 4.1.0 Quadruped (Demo 07), zero-RAM 4.1 ties digital v3.1\'s Day-6 L5 (3.55 m, 360°) graduation (91% peak, 0 falls), 6-bit noisy memristor 4.1-noisy6 graduates to L5 (Day 16, 80%, 118 caps, 0 falls), and 6-fault mid-life A/B survives Severed FL at 34.0%/36.0% late vs. 4.4%/0.0% Frozen collapse (7.7×, W_mot[FL] 0.81→0.02) and beats Frozen +12.9% on Ice (μ=0.16); Py↔JS parity 3.29e-14 (Demo 07 5.41e-14), 0 leaks.',
      words: 5450,
      readMin: 24,
      tables: 6,
      diagrams: 1,
      highlights: ['0 RAM Replay · 232 CA3 States (130 KB)', 'Demo 07 L5 Day 6 (91% · 0 Falls)', '6-Bit Noisy Memristor: L5 Day 16 (80%)', 'Sever FL: 34%/36% vs 4.4%/0% Frozen', '18-in / 4-out @ 60 Hz HIL Wire Contract'],
      sections: [
        { title: 'Executive Summary', slug: 'executive-summary' },
        { title: '1. Closing Every Remaining Digital Proxy from Design Note 06 §5', slug: '1-closing-every-remaining-digital-proxy-from-design-note-06-5' },
        { title: '2. Exact Mathematical & Circuit Specification (`MVP-Full v4.1`)', slug: '2-exact-mathematical-circuit-specification-mvp-full-v41' },
        { title: '3. Engineering Forensics: Seven Real-Time Streaming & Analog Discoveries', slug: '3-engineering-forensics-seven-real-time-streaming-analog-discoveries' },
        { title: '4. Complete Verified Empirical Benchmarks', slug: '4-complete-verified-empirical-benchmarks' },
        { title: '5. PC ↔ PCB Hardware-in-the-Loop (HIL) Wire Contract & Memory Budget', slug: '5-pc-pcb-hardware-in-the-loop-hil-wire-contract-memory-budget' },
        { title: 'Primary References', slug: 'primary-references' }
      ]
    },
    {
      num: 'N08',
      kind: 'note',
      badge: 'Design Note 08',
      attribution: 'Empirical Evaluation & Branch-Gate Forensics · Paper 21 Architecture A (126 MuJoCo 3D Runs · Demo 09)',
      slug: 'design-note-08-symbiotic-teleop-empirical-arch-a',
      file: 'SYMBIOTIC_TELEOP_EMPIRICAL_ARCH_A.md',
      repoPath: 'architecture/SYMBIOTIC_TELEOP_EMPIRICAL_ARCH_A.md',
      shortTitle: 'Note 08 · Arch A (126 Runs)',
      pillar: '126-Run Arch-A Proof · Inverted Reins (90% Disc) · Coupled-Oscillator Phase Diagram · Sleep-Synced LLM (3.2×) · Arch B Gate',
      arc: 'companions',
      versions: ['v4.1'],
      topics: ['Symbiotic Teleop', 'Architecture', 'Motor Control', 'Forensics'],
      demos: ['demo-09', 'demo-07'],
      sourceDemos: ['demo-09'],
      dependsOn: ['symbiotic-two-robot-teleop-narrow-waist-coadaptation'],
      orderLatest: 31,
      mapLabel: 'Arch A 126-Run',
      title: 'Design Note 08: Symbiotic Two-Robot Teleoperation (Architecture A) — 126-Run Empirical Evaluation, Coupled-Oscillator Forensics & Architecture B Branch Gate',
      summary: 'Complete 126-run MuJoCo 4.1.0 multi-seed evaluation of Paper 21 Architecture A ("Reins as Touch Sensors" over unmodified MVP-Full v4.1, 0 falls across all 126 runs, 0 leaks, 4.66e-15 checkpoint Py↔JS parity). Proves blank-slate structural coupling (82.5% ambiguous & 90.0% inverted-rein discrimination vs 52.4% no-rider chance, 0.000e+00 swap proof); maps the coupled-oscillator η_P × L inverted-U boundary (η_P=0.12: 0/12 collapses; nonlinear middleware beats raw monotonically +2.8 → +7.1 → +24.9 pp at L=1.50 s); uncovers why awake LLM_L2_continuous collapsed (11.5%, false polarity flips) while dock-time LLM_L2_sleep_sync won (36.5% late_wr = 3.2×, 66.1% disc, 0/3 collapses, 0/3 INV-06 unplug falls); and documents mid-life trauma forensics (S1_coadapt 40.4% best embodiment-agnostic arm vs S3 3/9 total collapses, alongside symmetric-load drift-chasing and S4_flat_trot yaw-jerk ceiling triggering Paper 21 §8.2 escalation into Architecture B).',
      words: 4033,
      readMin: 18,
      tables: 6,
      diagrams: 1,
      highlights: ['82.5% / 90.0% Inverted-Rein Disc', 'Nonlinear +24.9 pp at L=1.50 s', 'Sleep-Synced LLM: 3.2× & 66.1% Disc', '0/126 Falls & 0/3 INV-06 Unplug', 'Triggers Arch B Branch Gate'],
      sections: [
        { title: '1. Executive Summary & Scientific Verdict', slug: '1-executive-summary-scientific-verdict' },
        { title: '2. Verification & Invariant Audit Ledger', slug: '2-verification-invariant-audit-ledger' },
        { title: '3. Symb-Bench 01: Pure Structural Coupling ("Can a Blind Horse Learn the Reins?")', slug: '3-symb-bench-01-pure-structural-coupling-can-a-blind-horse-learn-the-reins' },
        { title: '4. Symb-Bench 02: Coupled-Oscillator Rate ($\\eta_P$) × Latency ($L$) Phase Diagram', slug: '4-symb-bench-02-coupled-oscillator-rate-etap-latency-l-phase-diagram' },
        { title: '5. Symb-Bench 03: Mid-Life Physical Trauma Under Active Symbiotic Teleop', slug: '5-symb-bench-03-mid-life-physical-trauma-under-active-symbiotic-teleop' },
        { title: '6. Symb-Bench 04: Asynchronous `Pilot-LLM` (`1.0 Hz / 0.85 s`), Synchronized Sleep & `INV-06`', slug: '6-symb-bench-04-asynchronous-pilot-llm-10-hz-085-s-synchronized-sleep-inv-06' },
        { title: '7. `Symb-Bench 05` Branch-Gate Verdict: Architecture A vs Architecture B (`H-Metaphor`)', slug: '7-symb-bench-05-branch-gate-verdict-architecture-a-vs-architecture-b-h-metaphor' },
        { title: '8. Reproduction Commands', slug: '8-reproduction-commands' }
      ]
    },
    {
      num: 'S01',
      kind: 'spec',
      badge: 'Curriculum Spec',
      attribution: 'Engineering Specification · Active World-Side Coaching Protocol (Demos 01 → 04.4)',
      slug: 'coaching-curriculum-spec',
      file: 'CURRICULUM.md',
      repoPath: 'CURRICULUM.md',
      shortTitle: 'Spec · Curriculum',
      pillar: 'Implementation-Exact Coaching Spec · Demo 04.4 Convex Exponential Curve, Unseen Wait Pad G6 & G4.5/G5R',
      arc: 'companions',
      versions: ['v1.1', 'v3.2'],
      topics: ['Curriculum & LIMA', 'Manipulation'],
      demos: ['demo-03', 'demo-04'],
      dependsOn: ['coaching-curricula-autopoietic-constructs', 'consultation-01-astra-caching-curriculum'],
      orderLatest: 14,
      title: 'CorelliaLab Coaching Curriculum Specification (Demos 01 → 04.4)',
      summary: 'Complete implementation-exact reference for the world-side coaching curriculum: Demo 04.4 convex exponential curve (β=2.2), un-cheatable Unseen-Reward Wait Pad G6 (0% chemotaxis falsification gate, compensatory empty ITIs), full 7-grade tables (G1–G4, G4.5 Return Journey, G5R Multi-Axis Relaxed 2× Relay, G6 Unseen Wait Pad), Option B stereo port, Experiments A–F diagnostics, and Demos 01–04.3 legacy history.',
      words: 5779,
      readMin: 26,
      tables: 13,
      diagrams: 0,
      highlights: ['Demo 04.4 Convex Exponential', 'Unseen Wait Pad (0% Chemo)', 'G4.5 & G5R 2× Relay', 'Option B Stereo Port', 'Experiments A–F'],
      sections: [
        { title: '1. Shared Curriculum Engine (Exact Mathematics)', slug: '1-shared-curriculum-engine-exact-mathematics' },
        { title: '2. Active Flagship Curriculum: Demo 04.4 (Convex Exponential & Unseen-Reward Patience Lab)', slug: '2-active-flagship-curriculum-demo-044-convex-exponential-unseen-reward-patience-lab' },
        { title: '3. Prior Curricula in the Evolution Lineage (Demos 01 → 04.2)', slug: '3-prior-curricula-in-the-evolution-lineage-demos-01-042' },
        { title: '4. Empirical Status & Design Lessons (Do Not Repeat)', slug: '4-empirical-status-design-lessons-do-not-repeat' },
        { title: '5. Quick Reference: Running & Customizing Curricula', slug: '5-quick-reference-running-customizing-curricula' }
      ]
    }
  ];

  // Compact Evolution Map node labels for existing docs (new docs auto-derive cleanly from shortTitle)
  const CURATED_MAP_LABELS = {
    'beyond-frozen-world-models': 'Frozen Models',
    'systems-biology-atlas': 'Bio Atlas',
    'brain-nuclei-mvp': '72 Nuclei',
    'endocrine-digestive-mvp': 'Endocrine',
    'immune-autonomic-sleep-mvp': 'MVP-Full',
    'architectural-interrogation': 'Arch Audit',
    'curiosity-planning-alife-vs-ai': 'ALife vs AI',
    'metabolism-homeostasis-novelty-seeking': 'POLS',
    'cultivating-curiosity': 'Shaping',
    'engineered-vs-grown-curiosity': 'Dual Ctrl',
    'architectures-of-adaptation': 'Adapt',
    'triad-system-architecture-prompt': 'Triad',
    'coaching-curricula-autopoietic-constructs': 'Coaching',
    'behavioral-forensics-negative-feedback-motor-hygiene': 'Forensics v1.2',
    'continuous-reflexes-mode-latching-long-range-memory-v2': 'MVP-Full v2.0',
    'hierarchical-skill-chunking-audit-red-team': 'Chunking Audit',
    'consultation-01-astra-caching-curriculum': 'Astra Review',
    'coaching-curriculum-spec': 'Curriculum Spec',
    'design-note-01-future-memory-horizons': 'Future Memory',
    'design-note-02-emergent-motor-handedness': 'Handedness',
    'design-note-03-architectural-wall-block6-horizon': 'Block 6 Horizon'
  };

  function deriveMapLabel(item) {
    if (item.mapLabel) return item.mapLabel;
    if (item.slug && CURATED_MAP_LABELS[item.slug]) return CURATED_MAP_LABELS[item.slug];
    const raw = String(item.shortTitle || item.title || item.id || '').trim();
    // Strip prefixes like "16 · ", "Note 03 · ", "Demo 07 · ", "Spec · "
    const stripped = raw.replace(/^(?:\d+|(?:Note|Consult|Consultation|Demo|Spec)\s*\d*(?:\.\d+)?)\s*[·:\-—]\s*/i, '').trim() || raw;
    return stripped.length > 16 ? stripped.slice(0, 15).trimEnd() + '…' : stripped;
  }

  function deriveMapCode(item) {
    if (item.mapCode) return item.mapCode;
    if (item.num) return String(item.num);
    const badge = String(item.badge || item.id || '').trim();
    const dm = badge.match(/^Demo\s+([\d.]+)/i);
    if (dm) return 'D' + dm[1];
    return badge.length <= 5 ? badge.toUpperCase() : badge.slice(0, 4).toUpperCase();
  }

  // Normalize all manifest entries so even minimal entries added by future contributors/agents
  // automatically appear cleanly in the Workbench, Reader sidebar, ⌘K search, and Evolution Map.
  const validArcIds = new Set(ARCS.map(a => a.id));
  let maxOrderLatest = 0;
  for (const d of [...PAPERS, ...COMPANION_DOCS]) {
    if (typeof d.orderLatest === 'number' && d.orderLatest > maxOrderLatest) {
      maxOrderLatest = d.orderLatest;
    }
  }

  PAPERS.forEach((doc, idx) => {
    if (!doc.num) doc.num = String(idx + 1).padStart(2, '0');
    if (!doc.slug) doc.slug = slugify(doc.shortTitle || doc.title || doc.file);
    if (!doc.shortTitle) doc.shortTitle = `${doc.num} · ${doc.title}`;
    if (!doc.pillar) doc.pillar = doc.shortTitle;
    if (!doc.summary) doc.summary = doc.title;
    if (!doc.arc || !validArcIds.has(doc.arc)) doc.arc = 'empirical';
    if (!Array.isArray(doc.versions)) doc.versions = [];
    if (!Array.isArray(doc.topics)) doc.topics = [];
    if (!Array.isArray(doc.demos)) doc.demos = [];
    if (!Array.isArray(doc.sourceDemos)) doc.sourceDemos = [];
    if (!Array.isArray(doc.highlights)) doc.highlights = [];
    if (!Array.isArray(doc.sections)) doc.sections = [];
    if (!Array.isArray(doc.dependsOn)) {
      doc.dependsOn = idx > 0 ? [PAPERS[idx - 1].slug] : [];
    }
    if (typeof doc.words !== 'number') doc.words = 0;
    if (typeof doc.readMin !== 'number') doc.readMin = Math.max(1, Math.round(doc.words / 225) || 5);
    if (typeof doc.tables !== 'number') doc.tables = 0;
    if (typeof doc.diagrams !== 'number') doc.diagrams = 0;
    if (typeof doc.orderLatest !== 'number') doc.orderLatest = ++maxOrderLatest;
    if (!doc.mapLabel) doc.mapLabel = deriveMapLabel(doc);
  });

  COMPANION_DOCS.forEach((doc, idx) => {
    if (!doc.kind) doc.kind = 'note';
    if (!doc.num) doc.num = `N${String(idx + 1).padStart(2, '0')}`;
    if (!doc.slug) doc.slug = slugify(doc.shortTitle || doc.title || doc.file);
    if (!doc.shortTitle) doc.shortTitle = `${doc.num} · ${doc.title}`;
    if (!doc.pillar) doc.pillar = doc.shortTitle;
    if (!doc.summary) doc.summary = doc.title;
    if (!doc.arc || !validArcIds.has(doc.arc)) doc.arc = 'companions';
    if (!Array.isArray(doc.versions)) doc.versions = [];
    if (!Array.isArray(doc.topics)) doc.topics = [];
    if (!Array.isArray(doc.demos)) doc.demos = [];
    if (!Array.isArray(doc.sourceDemos)) doc.sourceDemos = [];
    if (!Array.isArray(doc.highlights)) doc.highlights = [];
    if (!Array.isArray(doc.sections)) doc.sections = [];
    if (!Array.isArray(doc.dependsOn)) {
      doc.dependsOn = PAPERS.length ? [PAPERS[PAPERS.length - 1].slug] : [];
    }
    if (typeof doc.words !== 'number') doc.words = 0;
    if (typeof doc.readMin !== 'number') doc.readMin = Math.max(1, Math.round(doc.words / 225) || 5);
    if (typeof doc.tables !== 'number') doc.tables = 0;
    if (typeof doc.diagrams !== 'number') doc.diagrams = 0;
    if (typeof doc.orderLatest !== 'number') doc.orderLatest = ++maxOrderLatest;
    if (!doc.mapLabel) doc.mapLabel = deriveMapLabel(doc);
  });

  INTERACTIVE_RESOURCES.forEach((res) => {
    if (!Array.isArray(res.tags)) res.tags = [];
    if (!Array.isArray(res.dependsOn)) res.dependsOn = [];
    if (!res.mapCode) res.mapCode = deriveMapCode(res);
    if (!res.mapLabel) res.mapLabel = deriveMapLabel(res);
  });

  // Sync dynamic Arc labels so counts & paper ranges stay accurate as Papers 16+ / Notes 03+ are added
  (function syncArcRanges() {
    const empiricalDocs = PAPERS.filter(p => p.arc === 'empirical');
    const empArc = ARCS.find(a => a.id === 'empirical');
    if (empArc && empiricalDocs.length) {
      const firstNum = empiricalDocs[0].num;
      const lastNum = empiricalDocs[empiricalDocs.length - 1].num;
      empArc.shortLabel = `Empirical & Android (${firstNum}–${lastNum})`;
      empArc.range = `Papers ${firstNum}–${lastNum}`;
    }
    const symbDocs = PAPERS.filter(p => p.arc === 'symbiotic');
    const symbArc = ARCS.find(a => a.id === 'symbiotic');
    if (symbArc && symbDocs.length) {
      const firstNum = symbDocs[0].num;
      const lastNum = symbDocs[symbDocs.length - 1].num;
      symbArc.shortLabel = firstNum === lastNum ? `Symbiotic Teleop (${firstNum})` : `Symbiotic Teleop (${firstNum}–${lastNum})`;
      symbArc.range = firstNum === lastNum ? `Paper ${firstNum}` : `Papers ${firstNum}–${lastNum}`;
    }
    const compArc = ARCS.find(a => a.id === 'companions');
    if (compArc) {
      compArc.shortLabel = `Notes & Specs (${COMPANION_DOCS.length})`;
      compArc.range = COMPANION_DOCS.map(c => c.num).join(' · ');
    }
  })();

  const ALL_DOCS = [...PAPERS, ...COMPANION_DOCS];

  function getDocPath(doc) {
    return doc.repoPath || `paper/${doc.file}`;
  }

  function getDocUrl(doc) {
    return resolveSiteUrl(getDocPath(doc));
  }

  function getReaderUrl(docOrSlug, hash) {
    const slug = typeof docOrSlug === 'string' ? docOrSlug : docOrSlug.slug;
    const base = resolveSiteUrl(`research/reader.html?paper=${encodeURIComponent(slug)}`);
    return hash ? `${base}#${hash.replace(/^#/, '')}` : base;
  }

  function getGithubUrl(doc) {
    return `${REPO_ROOT_BLOB}${getDocPath(doc)}`;
  }

  function getPaperBySlugStrict(slug) {
    return ALL_DOCS.find(p => p.slug === slug) || null;
  }

  function getPaperBySlug(slug) {
    return getPaperBySlugStrict(slug) || PAPERS[0];
  }

  function getLatestDoc() {
    return [...ALL_DOCS].sort((a, b) => (b.orderLatest || 0) - (a.orderLatest || 0))[0] || PAPERS[PAPERS.length - 1];
  }

  function getLatestPaper() {
    return PAPERS[PAPERS.length - 1] || ALL_DOCS[0];
  }

  function getPaperByFile(filename) {
    const clean = String(filename || '').split('/').pop().split('#')[0];
    return ALL_DOCS.find(p => p.file === clean) || null;
  }

  function getArcById(arcId) {
    return ARCS.find(a => a.id === arcId) || ARCS[0];
  }

  function getResourceById(resId) {
    return INTERACTIVE_RESOURCES.find(r => r.id === resId) || null;
  }

  function getDownstreamDocs(slug) {
    return ALL_DOCS.filter(d => Array.isArray(d.dependsOn) && d.dependsOn.includes(slug));
  }

  function getMapLabel(item) {
    return deriveMapLabel(item);
  }

  function getMapCode(item) {
    return deriveMapCode(item);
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

  // ==========================================================================
  // Global ⌘K / '/' Full-Text Search & Quick-Jump Command Palette
  // Auto-initializes across all 12 site pages loading research/papers.js
  // ==========================================================================
  let cmdIndexData = null;
  let cmdIndexPromise = null;
  let cmdModalEl = null;
  let cmdInputEl = null;
  let cmdListEl = null;
  let cmdStatusEl = null;
  let cmdScope = 'all';
  let cmdActiveIdx = 0;
  let cmdRenderedItems = [];
  let cmdInitialized = false;

  function loadSearchIndex() {
    if (cmdIndexData) return Promise.resolve(cmdIndexData);
    if (cmdIndexPromise) return cmdIndexPromise;
    const url = resolveSiteUrl('research/search-index.json?v=20261213-1');
    cmdIndexPromise = fetch(url)
      .then(res => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then(data => {
        cmdIndexData = data;
        return data;
      })
      .catch(() => null);
    return cmdIndexPromise;
  }

  function highlightTerms(text, terms) {
    let out = escapeHtml(text);
    for (const term of terms) {
      if (term.length < 2) continue;
      const esc = term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      out = out.replace(new RegExp(`(${esc})`, 'gi'), '<mark>$1</mark>');
    }
    return out;
  }

  function extractSnippet(body, terms) {
    if (!body) return '';
    const lower = body.toLowerCase();
    let bestPos = -1;
    for (const t of terms) {
      const idx = lower.indexOf(t);
      if (idx !== -1 && (bestPos === -1 || idx < bestPos)) bestPos = idx;
    }
    if (bestPos === -1) return body.slice(0, 145) + (body.length > 145 ? '…' : '');
    const start = Math.max(0, bestPos - 48);
    const end = Math.min(body.length, bestPos + 115);
    let snip = body.slice(start, end).trim();
    if (start > 0) snip = '…' + snip;
    if (end < body.length) snip = snip + '…';
    return snip;
  }

  function buildQuickJumpDefaults() {
    const latestDocs = [...ALL_DOCS]
      .sort((a, b) => (b.orderLatest || 0) - (a.orderLatest || 0))
      .slice(0, 4)
      .map(d => ({
        group: 'Latest & Flagship',
        badge: d.badge || `Paper ${d.num}`,
        badgeCls: d.kind === 'consultation' ? 'badge-consultation'
          : d.kind === 'note' ? 'badge-note'
            : d.kind === 'spec' ? 'badge-spec' : '',
        title: d.title,
        sub: d.pillar,
        href: getReaderUrl(d.slug)
      }));

    const latestDemos = [...INTERACTIVE_RESOURCES]
      .filter(r => r.kind === 'demo')
      .slice(-2)
      .reverse()
      .map(r => ({
        group: 'Interactive Maps & Labs',
        badge: r.badge,
        badgeCls: 'badge-demo',
        title: r.title,
        sub: r.ports ? `${r.ports} · ${r.version || 'Interactive'}` : (r.version || 'Interactive'),
        href: resolveSiteUrl(r.repoPath)
      }));

    const lastPaperNum = PAPERS.length ? PAPERS[PAPERS.length - 1].num : '15';
    return [
      ...latestDocs,
      {
        group: 'Interactive Maps & Labs',
        badge: 'Corpus Map',
        badgeCls: 'badge-spec',
        title: 'Visual Corpus Evolution & Dependency Map',
        sub: `Interactive 3-lane subway map linking Papers 01–${lastPaperNum}, Notes & ${INTERACTIVE_RESOURCES.length} Live Labs`,
        href: resolveSiteUrl('research/?view=map')
      },
      ...latestDemos,
      {
        group: 'Interactive Maps & Labs',
        badge: 'System Map',
        badgeCls: 'badge-demo',
        title: 'Conceptual & Mathematical Full-Organism Diagrams (v1.0–v4.1)',
        sub: '8 color-coded circuits + exact mvp_full, analog & zero-RAM streaming equations',
        href: resolveSiteUrl('architecture/index.html')
      }
    ];
  }

  function runCommandSearch(rawQuery) {
    const q = String(rawQuery || '').trim().toLowerCase();
    if (!q) {
      return { items: buildQuickJumpDefaults(), fullTextCount: 0, totalMatches: 0 };
    }

    const terms = q.split(/\s+/).filter(Boolean);
    const results = [];

    const allowDoc = (d) => {
      if (cmdScope === 'all') return true;
      if (cmdScope === 'papers') return !d.kind;
      if (cmdScope === 'notes') return d.kind === 'note' || d.kind === 'consultation' || d.kind === 'spec';
      return false;
    };

    // 1. Score Documents & Section Headings (instant, zero latency)
    if (cmdScope !== 'demos' && cmdScope !== 'fulltext') {
      for (const d of ALL_DOCS) {
        if (!allowDoc(d)) continue;
        const badgeLabel = d.badge || `Paper ${d.num}`;
        const badgeCls = d.kind === 'consultation' ? 'badge-consultation'
          : d.kind === 'note' ? 'badge-note'
            : d.kind === 'spec' ? 'badge-spec' : '';

        const titleL = d.title.toLowerCase();
        const metaL = [badgeLabel, d.shortTitle, d.pillar, d.summary, ...(d.highlights || []), ...(d.versions || []), ...(d.topics || [])].join(' ').toLowerCase();

        let docScore = 0;
        let allInDoc = true;
        for (const t of terms) {
          let hit = 0;
          if (titleL.includes(t)) hit += 16;
          if (badgeLabel.toLowerCase().includes(t) || d.shortTitle.toLowerCase().includes(t)) hit += 14;
          if ((d.highlights || []).some(h => h.toLowerCase().includes(t))) hit += 10;
          if ((d.versions || []).some(v => v.toLowerCase() === t)) hit += 12;
          if (metaL.includes(t)) hit += 5;
          if (hit === 0) allInDoc = false;
          docScore += hit;
        }
        if (allInDoc && docScore > 0) {
          if (titleL.includes(q)) docScore += 18;
          results.push({
            score: docScore + 20,
            group: d.kind ? 'Design Notes, Consultations & Specs' : 'Monographs & Papers',
            badge: badgeLabel,
            badgeCls,
            title: d.title,
            sub: d.pillar,
            href: getReaderUrl(d.slug),
            terms
          });
        }

        // Section heading hits
        let secHits = 0;
        for (const sec of d.sections) {
          const secL = sec.title.toLowerCase();
          if (terms.every(t => secL.includes(t) || titleL.includes(t)) && terms.some(t => secL.includes(t))) {
            let sScore = secL.includes(q) ? 26 : 14;
            if (secHits < 3) {
              results.push({
                score: sScore,
                group: 'Matching Sections',
                badge: badgeLabel,
                badgeCls,
                title: sec.title,
                sub: d.shortTitle,
                href: getReaderUrl(d.slug, sec.slug),
                terms
              });
              secHits++;
            }
          }
        }
      }
    }

    // 2. Score Interactive Demos & Diagrams
    if (cmdScope === 'all' || cmdScope === 'demos') {
      const mapEntry = {
        id: 'corpus-map',
        badge: 'Corpus Map',
        title: 'Visual Corpus Evolution & Dependency Map',
        summary: `Interactive 3-lane lineage subway map connecting Papers 01–${PAPERS[PAPERS.length - 1].num}, Design Notes 01–08, Consultation 01, and Demos 01–09.`,
        tags: ['map', 'lineage', 'graph', 'evolution', 'subway', 'timeline', 'navigation'],
        repoPath: 'research/?view=map'
      };
      for (const r of [mapEntry, ...INTERACTIVE_RESOURCES]) {
        const hay = [r.badge, r.shortTitle || '', r.title, r.summary, r.ports || '', ...(r.tags || [])].join(' ').toLowerCase();
        if (terms.every(t => hay.includes(t))) {
          let sc = 22;
          if (r.title.toLowerCase().includes(q) || r.badge.toLowerCase().includes(q)) sc += 18;
          results.push({
            score: sc,
            group: 'Interactive Maps & Live Demos',
            badge: r.badge,
            badgeCls: r.id === 'corpus-map' ? 'badge-spec' : 'badge-demo',
            title: r.title,
            sub: r.ports ? `${r.ports} · ${r.summary}` : r.summary,
            href: resolveSiteUrl(r.repoPath),
            terms
          });
        }
      }
    }

    // 3. Full-Text Body Search over research/search-index.json
    let fullTextCount = 0;
    if (cmdIndexData && (cmdScope === 'all' || cmdScope === 'fulltext' || cmdScope === 'papers' || cmdScope === 'notes')) {
      const ftHits = [];
      for (const docRec of cmdIndexData.docs) {
        const metaDoc = getPaperBySlug(docRec.slug);
        if (cmdScope === 'papers' && metaDoc.kind) continue;
        if (cmdScope === 'notes' && !metaDoc.kind) continue;
        const badgeCls = docRec.kind === 'consultation' ? 'badge-consultation'
          : docRec.kind === 'note' ? 'badge-note'
            : docRec.kind === 'spec' ? 'badge-spec' : '';

        let perDoc = 0;
        for (const ch of docRec.chunks) {
          const hL = ch.h.toLowerCase();
          const tL = ch.t.toLowerCase();
          if (terms.every(t => tL.includes(t) || hL.includes(t))) {
            let sc = 0;
            if (tL.includes(q)) sc += 14;
            if (hL.includes(q)) sc += 16;
            for (const t of terms) {
              if (hL.includes(t)) sc += 6;
              // Count occurrences lightly for relevance
              const idx = tL.indexOf(t);
              if (idx !== -1) sc += 4;
            }
            fullTextCount++;
            if (perDoc < (cmdScope === 'fulltext' ? 4 : 2)) {
              ftHits.push({
                score: sc,
                group: 'Full-Text Excerpts',
                badge: docRec.badge,
                badgeCls,
                title: `${docRec.short} — ${ch.h}`,
                sub: extractSnippet(ch.t, terms),
                href: getReaderUrl(docRec.slug, ch.id),
                terms
              });
              perDoc++;
            }
          }
        }
      }
      ftHits.sort((a, b) => b.score - a.score);
      results.push(...ftHits.slice(0, cmdScope === 'fulltext' ? 28 : 10));
    }

    // Deduplicate by href while preserving highest score
    const seen = new Set();
    const dedup = [];
    results.sort((a, b) => b.score - a.score);
    for (const item of results) {
      if (seen.has(item.href)) continue;
      seen.add(item.href);
      dedup.push(item);
      if (dedup.length >= 30) break;
    }

    return { items: dedup, fullTextCount, totalMatches: dedup.length };
  }

  function renderCommandResults() {
    if (!cmdListEl || !cmdInputEl) return;
    const rawQ = cmdInputEl.value;
    const { items, fullTextCount } = runCommandSearch(rawQ);
    cmdRenderedItems = items;
    if (cmdActiveIdx >= items.length) cmdActiveIdx = 0;

    if (!items.length) {
      cmdListEl.innerHTML = `
        <div class="cmdk-empty">
          No matches for "<strong>${escapeHtml(rawQ)}</strong>"${!cmdIndexData ? ' (still loading full-text index…)' : ''}.
          <div style="margin-top:6px;font-size:0.78rem;color:var(--muted);">Try terms like <code>handedness</code>, <code>W_mot</code>, <code>B5_LTM</code>, <code>G4.5</code>, <code>MOSAIC</code>, <code>SHY</code>, or <code>Demo 06</code>.</div>
        </div>
      `;
    } else {
      // Preserve logical group order
      const groups = new Map();
      items.forEach((it, idx) => {
        if (!groups.has(it.group)) groups.set(it.group, []);
        groups.get(it.group).push({ it, idx });
      });

      let html = '';
      for (const [grpName, entries] of groups.entries()) {
        html += `<div class="cmdk-group-label">${escapeHtml(grpName)}</div>`;
        for (const { it, idx } of entries) {
          const titleHtml = it.terms ? highlightTerms(it.title, it.terms) : escapeHtml(it.title);
          const subHtml = it.terms ? highlightTerms(it.sub, it.terms) : escapeHtml(it.sub);
          html += `
            <a class="cmdk-item ${idx === cmdActiveIdx ? 'active' : ''}" data-idx="${idx}" href="${it.href}">
              <span class="paper-num ${it.badgeCls || ''}">${escapeHtml(it.badge)}</span>
              <span class="cmdk-item-body">
                <span class="cmdk-item-title">${titleHtml}</span>
                <span class="cmdk-item-sub">${subHtml}</span>
              </span>
              <span class="cmdk-enter-hint">↵</span>
            </a>
          `;
        }
      }
      cmdListEl.innerHTML = html;

      cmdListEl.querySelectorAll('.cmdk-item').forEach(el => {
        el.addEventListener('mouseenter', () => {
          const i = Number(el.getAttribute('data-idx'));
          if (!Number.isNaN(i)) {
            cmdActiveIdx = i;
            updateCommandActive();
          }
        });
        el.addEventListener('click', () => closeCommandPalette());
      });
    }

    if (cmdStatusEl) {
      const indexedChunks = cmdIndexData && Array.isArray(cmdIndexData.docs)
        ? cmdIndexData.docs.reduce((sum, d) => sum + ((d.chunks && d.chunks.length) || 0), 0)
        : 0;
      const idxBadge = cmdIndexData
        ? `Full-text index ready (${cmdIndexData.docs.length} docs · ${indexedChunks} sections)`
        : 'Loading full-text index…';
      cmdStatusEl.textContent = rawQ.trim()
        ? `${items.length} shown${fullTextCount > 0 ? ` · ${fullTextCount} full-text section hits` : ''} · ${idxBadge}`
        : `↑↓ navigate · ↵ open · Esc close · ${idxBadge}`;
    }
  }

  function updateCommandActive() {
    if (!cmdListEl) return;
    cmdListEl.querySelectorAll('.cmdk-item').forEach(el => {
      const active = Number(el.getAttribute('data-idx')) === cmdActiveIdx;
      el.classList.toggle('active', active);
      if (active) el.scrollIntoView({ block: 'nearest' });
    });
  }

  function openCommandPalette(initialQuery) {
    ensureCommandPalette();
    if (!cmdModalEl) return;
    cmdModalEl.classList.add('open');
    document.body.style.overflow = 'hidden';
    if (typeof initialQuery === 'string') cmdInputEl.value = initialQuery;
    cmdActiveIdx = 0;
    renderCommandResults();
    setTimeout(() => {
      if (cmdInputEl) {
        cmdInputEl.focus();
        cmdInputEl.select();
      }
    }, 10);
    loadSearchIndex().then(() => {
      if (cmdModalEl && cmdModalEl.classList.contains('open')) {
        renderCommandResults();
      }
    });
  }

  function closeCommandPalette() {
    if (!cmdModalEl) return;
    cmdModalEl.classList.remove('open');
    document.body.style.overflow = '';
  }

  function ensureCommandPalette() {
    if (cmdModalEl || typeof document === 'undefined' || !document.body) return;
    const wrap = document.createElement('div');
    wrap.id = 'cmdk-overlay';
    wrap.className = 'cmdk-overlay';
    wrap.setAttribute('role', 'dialog');
    wrap.setAttribute('aria-modal', 'true');
    wrap.setAttribute('aria-label', 'Search CorelliaLab corpus, sections, and live demos');
    wrap.innerHTML = `
      <div class="cmdk-dialog">
        <div class="cmdk-input-row">
          <span class="cmdk-search-ico" aria-hidden="true">⌘</span>
          <input
            id="cmdk-input"
            class="cmdk-input"
            type="search"
            autocomplete="off"
            spellcheck="false"
            placeholder="Search ${ALL_DOCS.length} docs, full-text sections, symbols (W_mot, B5_LTM), or Live Labs…"
          />
          <button type="button" class="cmdk-esc" id="cmdk-close">Esc</button>
        </div>
        <div class="cmdk-scope-bar" role="tablist" aria-label="Search scope">
          <button type="button" class="cmdk-scope active" data-scope="all">All</button>
          <button type="button" class="cmdk-scope" data-scope="papers">Monographs (${PAPERS.length})</button>
          <button type="button" class="cmdk-scope" data-scope="notes">Notes &amp; Specs (${COMPANION_DOCS.length})</button>
          <button type="button" class="cmdk-scope" data-scope="demos">Demos &amp; Maps (${INTERACTIVE_RESOURCES.length + 1})</button>
          <button type="button" class="cmdk-scope" data-scope="fulltext">Full-Text Excerpts</button>
        </div>
        <div id="cmdk-list" class="cmdk-list"></div>
        <div id="cmdk-status" class="cmdk-footer"></div>
      </div>
    `;
    document.body.appendChild(wrap);
    cmdModalEl = wrap;
    cmdInputEl = wrap.querySelector('#cmdk-input');
    cmdListEl = wrap.querySelector('#cmdk-list');
    cmdStatusEl = wrap.querySelector('#cmdk-status');

    wrap.addEventListener('click', (e) => {
      if (e.target === wrap) closeCommandPalette();
    });
    wrap.querySelector('#cmdk-close').addEventListener('click', closeCommandPalette);

    wrap.querySelectorAll('.cmdk-scope').forEach(btn => {
      btn.addEventListener('click', () => {
        cmdScope = btn.getAttribute('data-scope') || 'all';
        wrap.querySelectorAll('.cmdk-scope').forEach(b => b.classList.toggle('active', b === btn));
        cmdActiveIdx = 0;
        renderCommandResults();
        cmdInputEl.focus();
      });
    });

    cmdInputEl.addEventListener('input', () => {
      cmdActiveIdx = 0;
      renderCommandResults();
    });

    cmdInputEl.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        if (cmdRenderedItems.length) {
          cmdActiveIdx = (cmdActiveIdx + 1) % cmdRenderedItems.length;
          updateCommandActive();
        }
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        if (cmdRenderedItems.length) {
          cmdActiveIdx = (cmdActiveIdx - 1 + cmdRenderedItems.length) % cmdRenderedItems.length;
          updateCommandActive();
        }
      } else if (e.key === 'Enter') {
        if (cmdRenderedItems[cmdActiveIdx]) {
          e.preventDefault();
          const href = cmdRenderedItems[cmdActiveIdx].href;
          closeCommandPalette();
          window.location.href = href;
        }
      } else if (e.key === 'Escape') {
        e.preventDefault();
        closeCommandPalette();
      }
    });
  }

  function initGlobalSearch() {
    if (cmdInitialized || typeof document === 'undefined') return;
    cmdInitialized = true;

    // Auto-inject compact Search ⌘K button into the top nav bar on every site page
    const navLinks = document.querySelector('.site-nav .nav-links');
    if (navLinks && !document.getElementById('nav-cmdk-btn')) {
      const btn = document.createElement('button');
      btn.id = 'nav-cmdk-btn';
      btn.type = 'button';
      btn.className = 'nav-btn nav-search-btn';
      btn.title = 'Search corpus, sections, symbols, and demos (⌘K or /)';
      btn.innerHTML = `<span class="nav-search-lbl">Search</span><kbd class="nav-kbd">⌘K</kbd>`;
      btn.addEventListener('click', () => openCommandPalette());
      const themeBtn = document.getElementById('theme-toggle');
      if (themeBtn && themeBtn.parentNode === navLinks) {
        navLinks.insertBefore(btn, themeBtn);
      } else {
        navLinks.appendChild(btn);
      }
    }

    // Bind global ⌘K / Ctrl+K / '/' shortcut
    document.addEventListener('keydown', (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        if (cmdModalEl && cmdModalEl.classList.contains('open')) closeCommandPalette();
        else openCommandPalette();
        return;
      }
      if (e.key === 'Escape' && cmdModalEl && cmdModalEl.classList.contains('open')) {
        e.preventDefault();
        closeCommandPalette();
        return;
      }
      if (e.key === '/' && !e.metaKey && !e.ctrlKey && !e.altKey) {
        const tag = (e.target && e.target.tagName) ? e.target.tagName.toLowerCase() : '';
        const isEditable = tag === 'input' || tag === 'textarea' || tag === 'select' || (e.target && e.target.isContentEditable);
        if (!isEditable) {
          e.preventDefault();
          openCommandPalette();
        }
      }
    });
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
    initGlobalSearch();
    return initial;
  }

  return {
    REPO_BLOB_BASE,
    REPO_ROOT_BLOB,
    SITE_ROOT,
    ARCS,
    READING_TRACKS,
    INTERACTIVE_RESOURCES,
    PAPERS,
    COMPANION_DOCS,
    ALL_DOCS,
    slugify,
    escapeHtml,
    resolveSiteUrl,
    getDocPath,
    getDocUrl,
    getReaderUrl,
    getGithubUrl,
    getPaperBySlug,
    getPaperBySlugStrict,
    getLatestDoc,
    getLatestPaper,
    getPaperByFile,
    getArcById,
    getResourceById,
    getDownstreamDocs,
    getMapLabel,
    getMapCode,
    openCommandPalette,
    closeCommandPalette,
    loadSearchIndex,
    getTheme,
    applyTheme,
    initTheme
  };
})();
