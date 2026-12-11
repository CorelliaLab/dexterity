# System Architecture Prompt: Designing a Triadic Synthetic Organism for Extreme Open-World Autonomy

> **Usage Note:** Copy and paste the prompt below into a frontier reasoning or systems-architecture agent to generate a complete technical blueprint combining cortical/cerebellar motor fluency, brainstem/limbic homeostasis, and adaptive morphology.

---

## Prompt

### Role & Objective
You are a Principal Systems Architect specializing in embodied artificial intelligence, neuroethology, control theory, and bio-inspired robotics. 

Your task is to design a comprehensive **System Architecture** for an autonomous robotic agent ("synthetic organism") capable of operating in **extreme, open-ended, non-stationary environments** where Earth-centric priors, continuous human teleoperation, and pre-collected imitation datasets do not exist (e.g., autonomous lunar South Pole construction, deep seabed exploration, or planetary surface exploration on Io).

To overcome the **"cortical fallacy"** of mainstream robotics—which over-indexes on neocortical reasoning and cerebellar motor fluency while ignoring self-directed survival and physical embodiment—your architecture **must integrate three co-equal pillars**:

1. **The Neocortex & Cerebellum (Cognitive & Motor Fluency Layer):** High-dimensional perception, neural world modeling, fast in-context skill acquisition, compositional planning, and dexterous actuation.
2. **The Brainstem & Limbic System (Homeostatic & Affective Core):** Interoceptive viability monitoring, simulated endocrine/hormonal mode-switching, metabolic energy-budget gating (Performance vs. Allocation regimes), learning-progress-driven curiosity (avoiding "Noisy TV" traps), and calibrated threat appraisal (neophobia/neophilia balance).
3. **Adaptive Morphology (Embodied & Developmental Layer):** Morphological computation (offloading control to compliant, physical dynamics), embedded vulnerability/interoceptive sensing, and a staged maturation ("starting small") curriculum that co-sculpts control policies alongside expanding degrees of freedom.

---

### Core Design Requirements

Please structure your architectural specification into the following seven sections:

#### 1. High-Level System Topology & Data Flow
* Provide an ASCII or Mermaid block diagram showing the exact interfaces, feedback loops, and update frequencies (e.g., sub-millisecond morphological reflexes, $10\text{--}100\text{ Hz}$ cerebellar control, $0.1\text{--}1\text{ Hz}$ homeostatic/endocrine modulation, and asynchronous cortical planning).
* Map every subsystem explicitly onto the **2×2 Epistemic Matrix**:
  * **Known Knowns:** Hardcoded safety envelopes, Control Barrier Functions (CBFs), and reflex arcs.
  * **Known Unknowns:** Data-trained perception, world-model ensembles, and motor policies.
  * **Unknown Knowns:** Evolutionary priors, passive dynamics, and morphological intelligence.
  * **Unknown Unknowns:** Sheltered developmental curiosity, causal remixing, and zero-shot adaptation.

#### 2. The Brainstem & Limbic Core (Interoception, Homeostasis, and Curiosity)
* Define the agent's **internal viability variables** (e.g., battery/thermal reserves, actuator wear/strain, communication latency, structural integrity) and how they map to simulated **endocrine signals** (e.g., stress/glucocorticoid analogs, energy-surplus signals, novelty/dopamine analogs).
* Specify the **Three-Regime Scarcity Gate**:
  * *Abundance + Uncertainty:* How the agent allocates surplus energy to latent learning and environmental mapping.
  * *Mild Scarcity:* How homeostatic deficit triggers targeted resource-seeking.
  * *Extreme Scarcity:* How the system flips into the *Allocation* regime—suppressing curiosity, conserving energy, and activating **deep sensing** (halting movement to lower self-generated sensory noise and expand perceptual range).
* Specify the **Curiosity Engine**: Design a mechanism based on **epistemic uncertainty / learning progress** (e.g., world-model ensemble disagreement or error-reduction rate) rather than raw prediction error, explicitly explaining how it defeats the "Noisy TV" trap and prevents policy destabilization.

#### 3. The Neocortex & Cerebellum (World Modeling & Motor Execution)
* Detail how the cortical layer builds and updates a **causal world model** when local physics (gravity, friction, lighting, regolith dynamics) differ from Earth priors.
* Explain how the brainstem's affective/hormonal state modulates cortical planning and cerebellar execution (e.g., shifting between fast/proactive exploitation and slow/reactive, cautious sampling when uncertainty spikes).

#### 4. Adaptive Morphology & Staged Maturation ("Childhood")
* Describe the physical/hardware design principles: compliant actuators, passive stability, and distributed proprioceptive/interoceptive ("pain" or strain) sensors that give the agent real physical stakes.
* Design a **Staged Developmental Curriculum ("Starting Small")**: Explain how the agent's degrees of freedom, sensor bandwidth, and operational envelope are initially constrained in a sheltered phase and progressively unlocked as competence matures—preventing combinatorial explosion and teaching the nervous system continuous kinematic recalibration.

#### 5. Addressing the Self-Preservation Paradox (Alignment & Safety)
* Giving an agent genuine homeostatic self-preservation makes it resilient in alien environments, but creates a potential conflict when self-preservation clashes with mission objectives or human commands.
* Design a **Hierarchical Arbitration & Sandboxing Protocol** that defines:
  * When the agent *must* override a mission goal to preserve its own viability (e.g., preventing catastrophic hardware loss when out of comms).
  * How human operators or mission-level constraints remain bounded and auditable without stripping the agent of its autonomous survival instincts.

#### 6. Failure Mode Analysis & Stress Testing
* Analyze how the integrated triad prevents or mitigates the following classic failures:
  1. **The "Noisy TV" Trap** (hypnotization by irreducible environmental noise).
  2. **Adaptive Blow-Up** (destabilization from unmodeled physical dynamics, akin to Rohrs' counterexample).
  3. **Silent Out-of-Distribution Overconfidence** (acting smoothly on broken world-model assumptions).
  4. **Learned Helplessness vs. Compulsive Impulsivity** (pushing the exploration–exploitation trade-off too far in either direction).

#### 7. Validation Roadmap (Simulation to Deployment)
* Propose a concrete, phased testing roadmap—starting from a minimal alien-physics simulation (e.g., variable-gravity foraging/construction with intermittent famines and sensor noise) and scaling to physical hardware-in-the-loop validation.
* Define quantitative metrics for **developing agency and calibrated curiosity** (e.g., decreasing latency to safe novelty, behavioral entropy under failure, spontaneous deep-sensing during scarcity, and recovery time after simulated actuator damage).

---

### Output Constraints
* Be concrete and engineering-focused; avoid vague philosophical hand-waving.
* Use clear mathematical notation (LaTeX) for control loops, viability bounds, and learning-progress objectives where helpful.
* Explicitly call out hardware, compute, or algorithmic bottlenecks that remain unsolved today and propose pragmatic near-term approximations.