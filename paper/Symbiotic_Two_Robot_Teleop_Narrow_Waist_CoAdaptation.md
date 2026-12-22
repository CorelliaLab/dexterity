# Symbiotic Two-Robot Teleoperation: Narrow-Waist Structural Coupling, Co-Adaptive Middleware, and Operator-Agnostic Control Over an Autopoietic Chassis

**Author:** V. Simmons with Gemini / CorelliaLab  
**Date:** December 22, 2026

> **Scope & Research Arc:** This twenty-first monograph opens a new empirical and architectural branch immediately downstream of our **Android & Skill-Manifold Trilogy** ([Paper 18](./Navigating_Learned_Skill_Manifolds_SMDP_Primitives.md), [Paper 19](./The_Missing_Autopoietic_Middle_Humanoid_Control.md), [Paper 20](./Asynchronous_LLM_Neocortex_Android_Architecture.md)) and our verified zero-RAM pure-analog brain [`MVP-Full v4.1` (Design Note 07)](../architecture/STREAMING_ANALOG_CA3_HIL_V41.md). Whereas [Paper 20](./Asynchronous_LLM_Neocortex_Android_Architecture.md) framed the connection between a frontier LLM Neocortex and `MVP-Full v4.1` primarily as a one-sided bounded advisory API, this paper reframes the problem around a deeper cybernetic equivalence: **treat the LLM and a human operator as interchangeable teleoperators driving an autopoietic chassis through the same heavily constrained "FPV goggles + gamepad" narrow waist, mediated by a co-adaptive symbiotic middleware.** We synthesize five cross-disciplinary literatures (bow-tie/hourglass architecture, shared autonomy & fading AI coaching, coupled-oscillator & two-learner co-adaptation, enactive structural coupling, and closed-loop VLM primitive teleoperation), define **Architecture A (Primary: Pure Sensory-Port Structural Coupling — "Reins as Touch Sensors," requiring zero modifications to `MVP-Full v4.1`)** while explicitly notating **Architecture B (Follow-Up Variant: `H-Metaphor` Action/Manifold Blending)** as a post-experiment branch, lay out a five-stage falsifiable experimental protocol (**`Symb-Bench 01 → 05`**) on **Testbed A (`Demo 07` 3D MuJoCo 4.1.0 Bio-Quadruped)**, and chart the **Stage 2 transfer back to fine manipulation (`Demo 06` 7-DoF 3-Finger Rig & dexterous hands)**—returning directly to the founding motivation behind the project name `dexterity`.

---

## Abstract

A persistent complaint in LLM-driven robotics is that foundation models can reason competently about *what* a robot should do, yet their physical execution feels choppy, lagged, and brittle compared to human motor control. The prevailing diagnosis blames inference latency or model scale and attempts to force sequential language/vision models into ever-tighter, higher-dimensional *native* motor loops. We propose the inverse thesis: **sequential semantic models fail at native control for the exact same reason a human operator fails when trying to teleoperate a high-DoF robot directly—low input bandwidth, sequential deliberation latency, and absence of local spinal feedback.** Rather than fighting that asymmetry, we exploit it by elevating **teleoperation** into a first-class architectural principle. We treat a human pilot and an LLM/VLM pilot as **strictly interchangeable operators** communicating across an identical, heavily constrained **narrow-waist interface** (*FPV goggles* as low-dimensional sensors; *gamepad knobs* as low-dimensional intent inputs). Grounded in Doyle & Csete's (2011) bow-tie *"constraints that deconstrain"* principle, Goyal & Bengio's (2022) bandwidth-limited Shared Global Workspace, and Maturana & Varela's (1980) *structural coupling*, we argue that this narrow waist is not an unfortunate bottleneck to be widened away—it is an **architectural protection** that keeps semantic cognition on cortical tasks and physical survival/fluency on brainstem tasks, normalizes heterogeneous pilots, and carves out an **orthogonal middleware workspace** between them. Seated in that workspace, a **Symbiotic Teleop Middleware** borrows from Flemisch's *H-Metaphor* (horse-and-rider shared control) and adaptive AI coaching (`L2C`, `Z-COACH`) to mediate authority transfer $\lambda(t)$, cushion clumsy upstream commands, and coach the pilot—while the downstream half is no longer a static "flat-output" drone or frozen motion planner, but our continually plastic **autopoietic chassis (`MVP-Full v4.1`)**. The result is **symbiosis between two distinct artificial learners** ("rider and horse") operating at asymmetric timescales like nonlinearly coupled oscillators. To test the phenomenon empirically before over-theorizing, we specify **Architecture A (Pure Sensory-Port Structural Coupling)**—feeding low-dimensional gamepad knobs into `MVP-Full v4.1` exclusively as anonymous exteroceptive sensory channels with zero changes to the organism core—while formally notating **Architecture B (`H-Metaphor` Action/Latent-Manifold Blending)** as a planned post-result branch. We define a complete, zero-cheat experimental suite (**`Symb-Bench 01 → 05`**) on **Testbed A (`Demo 07` 3D MuJoCo 4.1.0 Quadruped)** spanning synthetic coupled-rate sweeps, human pilots, and frozen LLMs with upstream playbook adaptation, followed by a six-point adversarial red-team and a Stage 2 roadmap transferring the validated loop into **fine dexterous manipulation (`Demo 06` 7-DoF 3-Finger Rig)**.

---

## Part 1 — The Core Reframing: From Native Control to Two-Robot Symbiotic Teleoperation

### 1.1 Why "LLM Robotics Feels Stiff" Is a Category Error

Mainstream embodied AI currently pursues two dominant patterns:
1. **End-to-End Monolithic VLAs** (`RT-2`, `π0`, `GR00T N1`, `Helix`), which compress vision, language, and high-frequency joint or action-chunk generation into a tightly coupled pretrained stack; or
2. **Agentic Stop-and-Go Planners** (`SayCan`, `VoxPoser`, `ReKep`, `RoboDawn`), where a frozen LLM/VLM emits discrete semantic motion commands and waits for a static trajectory planner to reach a stationary pose before perceiving the next frame.

Both approaches implicitly chase **native control**—asking a slow, sequential, symbolic processor (or a frozen imitation head bolted beneath it) to act as a unified brain-and-body. As audited in [Paper 19](./The_Missing_Autopoietic_Middle_Humanoid_Control.md), frozen stacks collapse under unmodeled physical drift, limb wear, slip, and novel contact dynamics; meanwhile, stop-and-go VLM planners inherit an unmistakable mechanical stiffness because every adjustment stalls on sequential token generation.

Yet consider an everyday counterexample: **a human teleoperating a racing drone, an excavator, or a Da Vinci surgical robot.** A human pilot has a sluggish `200–350 ms` visual-motor reaction loop, sequential conscious attention, and only two thumbs on a low-dimensional gamepad—far slower and far narrower than the `100–500 Hz` spinal-cerebellar loop running inside their own biological limbs. Nevertheless, a human teleoperator can produce extraordinarily smooth, graceful motion **whenever an intelligent mediating layer translates low-dimensional pilot intent into locally stabilized physical behavior.**

### 1.2 The Equivalence Postulate: Human $\cong$ LLM as Teleoperators

This yields our founding architectural shift beyond [Paper 20](./Asynchronous_LLM_Neocortex_Android_Architecture.md):

> **Teleoperator Equivalence Postulate:** Treat a human operator and an LLM/VLM operator as **structurally identical teleoperators** interfacing with an embodied robot through the **exact same low-dimensional narrow waist** (*goggles* = constrained observation channel; *gamepad* = constrained actuation-intent channel). Neither operator performs native joint control; both "ride" an autonomous, continually plastic physical organism.

In biological terms, this frames the relationship not as a monolithic mind commanding dead servos, but as **the neocortex remotely teleoperating the brainstem and cerebellum**—or, more vividly, **a rider and a horse**.

In earlier symbiotic human-computer interaction (HCI) designs—such as a shared-autonomy drone that augments a novice pilot ("grandma flying a drone") and gradually transfers control back as the pilot learns—the machine half of the dyad is a **flat output** (a fixed flight controller executing static attitude setpoints). When we perform **two simultaneous substitutions**:
1. Replace the human novice ("grandma") with an **interchangeable Pilot** (human *or* LLM/VLM) that can be assisted and coached upstream; and
2. Replace the flat-output drone with an **Autopoietic Chassis** (`MVP-Full v4.1` + behavioral primitives) that learns in real time from *both* the physical world and the pilot's inputs;

we arrive back at **symbiotic systems**—except the symbiosis is now **between two robots**:
- **Robot 1 (The Semantic Rider — LLM / VLM, or interchangeable Human):** Possesses broad world knowledge, abstract goals, and visual/semantic discrimination, but is slow, sequential, low-bandwidth, and somatically ungrounded.
- **Robot 2 (The Autopoietic Horse — `MVP-Full v4.1` Chassis):** Possesses zero language or abstract semantics, but lives continuously at `60 Hz` with endogenous survival stakes (`B0A/B2`), local real-time motor-kinematic learning (`B1` NLMS & MOSAIC reflexes), stall recovery (`B4` STN/IOR), episodic spatial memory (`B6` CA3), and offline sleep consolidation (`NREM`).

Consider a concrete manipulation example: the LLM issues a single coarse low-dimensional command—`"grasp"`. On Trial 1, the grasp is clumsy. Over repeated interactions, **the chassis itself learns the live physical coupling between the pilot's `"grasp"` perturbation and the tactile/proprioceptive response of the object** (slip, compliance, finger load sharing), while **the middleware coaches the pilot upstream** (*"do not press `grasp` while approaching fast; slow down first, or release earlier"*). Smooth, complex behavior emerges from low-dimensional inputs not because the LLM learned `200 Hz` joint physics, but because **two specialized adaptive systems synchronized across a narrow shared workspace.**

---

## Part 2 — Cross-Disciplinary Literature Survey & Exact Research Gap

Before writing a single line of experimental code, we survey the five adjacent scientific literatures that illuminate pieces of this architecture—and isolate the exact empty intersection our work occupies.

### 2.1 Pillar 1 — The Narrow Waist as Architectural Protection ("Constraints That Deconstrain")

An immediate objection to forcing a powerful LLM (or a dexterous human) through heavily constrained "goggles and a gamepad" is: *why intentionally discard information and degrees of freedom?* Three independent theoretical traditions prove that **dimensional constriction between layers is not a handicap—it is the prerequisite for scalable specialization, interoperability, and continual learning:**

1. **Bow-Tie / Hourglass Architecture (Csete & Doyle, 2004; Doyle & Csete, 2011, *PNAS*):** In their landmark systems-engineering and neuroscience synthesis *"Architecture, constraints, and behavior,"* Doyle & Csete formalize **"Architecture as Constraints That Deconstrain."** Both living organisms (cellular metabolism funneling thousands of nutrients through a handful of universal carriers like ATP/NADH; vertebrate brains funneling cortical plans through the narrow corticospinal tract into dense spinal interneuron pools) and engineered networks (TCP/IP's narrow waist between arbitrary applications and arbitrary physical link layers) organize into **bow-ties**. Constraining the waist *deconstrains* both ends:
   - **Protects specialization:** The cortex stays on cortical tasks; the brainstem stays on brainstem tasks. Neither system is pressured to over-generalize into the other's domain or entangle its internal representations with the other's implementation details.
   - **Normalizes heterogeneous partners:** Any pilot conforming to the waist protocol (human, synthetic controller, or LLM) can seamlessly drive any chassis conforming to the bottom of the waist.
   - **Creates an orthogonal protocol workspace:** The narrow waist itself becomes a clean, low-dimensional design space with its own independent toolkit of filtering, arbitration, coaching, and translation techniques—orthogonal to both LLM architecture and brainstem plasticity.
2. **Bandwidth-Limited Shared Global Workspace (Bengio, 2017; Goyal et al., 2022, ICLR):** Extending Global Workspace Theory (Baars, 1997; Dehaene et al., 2017) to neural architectures, Goyal & Bengio show that forcing specialized modules to coordinate exclusively through a **low-bandwidth shared workspace** actively induces functional specialization, prevents catastrophic interference, and enables plug-and-play recombination under distribution shift.
3. **Operational Closure & Structural Coupling (Maturana & Varela, 1980; De Jaegher & Di Paolo, 2007):** Directly anchoring our repository's autopoietic lineage ([Papers 01–07](./Beyond_Frozen_World_Models.md)), Maturana & Varela draw a strict boundary between an organism's *constitutive domain* (internal self-maintenance and operational closure) and its *relational domain* (**structural coupling**). Two operationally closed systems never reach inside and overwrite each other's internal state; instead, recurrent low-dimensional perturbations across their shared boundary gradually interlock their internal trajectories into a shared phenomenal domain. Our existing [`BlackBoxAgent`](../organism/INTERFACE.md) (`INV-01 / INV-02`) enforces structural coupling between *Organism ↔ World*; the narrow-waist teleop port mirrors that exact invariant upward between *Pilot ↔ Organism*.

### 2.2 Pillar 2 — The Horse-and-Rider Middleware, Latent Gamepads & Fading-Assistance Coaching

The middleware sitting inside the narrow waist inherits from three rich lines of shared-autonomy and symbiotic HCI research:

- **The `H-Metaphor` (Horse & Rider) & Cooperative Control (Flemisch et al., 2003, 2012, 2019; Altendorf et al., 2015):** Flemisch and colleagues pioneered the explicit **horse-and-rider metaphor** for cooperative vehicle and robot control, formalizing a continuous spectrum between **"tight reins"** (high operator authority, low automation intervention) and **"loose reins"** (high vehicle autonomy, gentle supervisory nudges from the rider) mediated across a low-dimensional bidirectional stick/haptic interface. Recent 2026 shared-control work (*Dream to Assist*, `arXiv:2610.34650`, Oct 2026) continues to cite the H-Metaphor as the canonical mental model for intelligible shared authority.
- **Low-Dimensional Gamepads & Belief-Conditioned Latent Actions (Reddy, Dragan & Levine, 2018; Losey, Jeon, Karamcheti & Sadigh, 2020–2022; `BAGEL`, Dec 2026):**
  - *Shared Autonomy via Deep RL* (Reddy et al., RSS 2018) specifically tackled noisy pilots operating a low-D gamepad over unknown dynamics, training a copilot middleware to infer user intent and minimally correct hazardous commands without requiring a hand-coded world model.
  - *Learned Latent Actions* (Losey et al., RSS 2020) and *LILA: Language-Informed Latent Actions* (Karamcheti et al., CoRL 2021 / PMLR 2022, `arXiv:2111.03205`) compress 7-DoF robotic manipulators onto 1–2 DoF joysticks **whose axis semantics shift dynamically with context and goal belief** (e.g., gross approach when far from an object; fine grasp alignment upon contact).
  - *BAGEL: Belief-Based Geometric Policy Composition* (`arXiv:2612.07790`, Dec 2026) treats operator joystick input simultaneously as Bayesian intent evidence and as a direct geometric control policy, smoothly shifting authority $\lambda(t)$ while proving passivity bounds.
- **Mutual Adaptation & Adaptive Fading AI Coaching (Nikolaidis et al., 2017; Srivastava et al., 2025; Hu et al., 2026 `L2C`):**
  - *Human-Robot Mutual Adaptation in Shared Autonomy* (Nikolaidis, Zhu, Hsu & Srinivasa, HRI 2017) formalized how a robot should adapt differently depending on partner plasticity—guiding an adaptable pilot toward a superior joint strategy while yielding to a rigid pilot to preserve trust.
  - *Shared Autonomy for Proximal Teaching (`Z-COACH`)* (Srivastava, Sadigh et al., HRI 2025) uses shared autonomy to locate sub-skills within a novice's Zone of Proximal Development.
  - *Learning to Coach (`L2C`)* (Hu et al., `arXiv:2606.25337` / IROS 2026)—built directly on **FPV drone racing**—exposes the central flaw of pure "guardian angel" shared control: persistent rescue induces over-reliance and skill atrophy ("gradual disempowerment"). `L2C` formalizes the middleware as a two-player non-cooperative **Coaching Game** optimizing **Value of Independence (`VoI`)** (*"how well does the pilot fly if I step back right now?"*), using per-axis observation-dependent authority blending $\lambda(s, u)$ combined with structured productive failures and visual/verbal coaching cues.

### 2.3 Pillar 3 — Coupled Oscillators & Two-Learner Co-Adaptation Dynamics

When *both* ends of a narrow waist adapt simultaneously at different rates, the system behaves as a **bidirectionally coupled nonlinear dynamical system**:

- **The Human Dynamic Clamp (`HDC`) (Dumas, de Guzman, Tognoli & Kelso, 2014, *PNAS*):** Grounded in coordination dynamics (Haken–Kelso–Bunz / Van der Pol / Rayleigh oscillators), Kelso and colleagues built a real-time bidirectional partner with tunable intrinsic frequency $\omega$ and nonlinear coupling parameters $(A, B)$. Rather than pre-scripting trajectories, they showed empirically that two dynamical agents with distinct timescales **spontaneously phase-lock and synchronize** across a narrow sensorimotor channel—and that asymmetric coupling turns the artificial partner into a dynamical motor teacher.
- **Two-Learner Co-Adaptive Interfaces (Perdikis & Millán, 2020; Madduri, Burden & Orsborn, 2021, 2023; Madduri et al., March 2026, *Nature Machine Intelligence* 8:372–387):** Studying closed-loop co-adaptive brain-machine and myoelectric interfaces, Madduri et al. (2026) introduced an experimentally validated control- and game-theoretic framework modeling the joint evolution of an adapting pilot (*Encoder* $E$) and an adapting machine (*Decoder* $D$). Three empirical theorems from this body of work directly inform our experiments:
  1. **True co-adaptation consistently outperforms one-sided adaptation** (and fixed decoders degrade over multi-day drift).
  2. **Stable convergence does not require freezing either learner:** Under gradient-like updates on one side and smoothed best-response / local adaptation on the other, the dyad converges to a dynamic Nash/Stackelberg equilibrium where both sides remain plastic.
  3. **Timescale separation and update laws govern synchronization vs. oscillation:** When both learners adapt aggressively on the exact same timescale without damping, they chase each other's errors ("two-learner non-stationarity"); asymmetric adaptation rates and nonlinear coupling stabilize convergence.
- **Scoping Evidence of the Gap (Kumar, Chen & Wang, 2025, `arXiv:2506.06324`; Microsoft Research, 2026):** Recent scoping reviews of human-agent co-learning note that the overwhelming majority of systems labeled "co-adaptive" still adapt only one partner; genuine two-sided co-adaptation across heterogeneous substrates remains largely unexplored.

### 2.4 Pillar 4 — Closed-Loop VLM Teleoperation & Weight-Free Upstream LLM Adaptation (2024–2026)

How does a frozen or slowly updated LLM/VLM pilot "adapt upstream" without expensive real-time backpropagation? A wave of 2025–2026 embodied-agent results establishes a clean, modular ladder:

- **Closed-Loop VLM Teleop Over Low-D Primitives (`RoboDawn`, Guo et al., Sept 2026, `arXiv:2609.22966`):** `RoboDawn` places a *frozen* frontier VLM behind a human-intuitive low-dimensional motion-primitive interface with grounded execution feedback, short-term memory, and 1-shot in-context demonstrations. On RoboTwin 2.0 C2R, zero-shot closed-loop control reaches `53.2%` and a single in-context demonstration jumps performance to `73.6%`—surpassing robot-trained VLAs like $\pi_{0.5}$ (`46.0%`) with **zero robot parameter updates**. Crucially, however, `RoboDawn`'s bottom layer is completely **static and stop-and-go** (*"executed until the robot reaches a stationary state"*): zero continuous motion, zero physical fault recovery, and zero autopoietic adaptation.
- **Weight-Free Adaptation Mechanisms for LLM Pilots (`Reflexion`, Shinn et al., 2023; `RoboReflect`, `arXiv:2501.09307`, 2025; `RA-VLA`, `arXiv:2608.25585`, 2026; Architecture Survey, `preprints.org/202610.2483`, Oct 2026):** Rather than conflating all LLM adaptation under vague "reflection," the literature cleanly separates four timescales:
  1. **Immediate Contrastive HUD Feedback (seconds):** The middleware annotates observations with concrete operational deltas (*"commanded hard left during high slip; actual yaw lagged 0.6 s"*).
  2. **Within-Task Repair (tens of seconds):** Short rolling history of `(goggles_summary, gamepad_cmd, outcome_delta)` inside the active prompt window.
  3. **Cross-Episode Playbook Memory (minutes–sessions):** Compact, curated body-specific heuristics (*"when FL load drops to zero, pulse left rein at 0.4 instead of 0.9"*) stored and retrieved without altering model weights—matching the rider intuition that an experienced horseman carries broad transfer priors and only needs lightweight session memory to learn *this specific horse*.
  4. **Offline Sleep Distillation / Optional LoRA (days–weeks):** Compressing noisy session logs into a tighter pilot manual (or slow parameter adapter) only after extended interaction—naturally aligning with `MVP-Full`'s dock-time `NREM` consolidation.

### 2.5 Comparative Gap Matrix: Where CorelliaLab Enters Uncharted Territory

| System / Research Lineage | Narrow-Waist Low-D Interface | Pilot Adapts Upstream | Chassis Adapts Continually Online (Autopoietic) | Co-Adaptive Middleware ($\lambda$ Transfer & Coaching) | Human $\cong$ LLM Interchangeable |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Monolithic / 2-Tier VLAs** (`Helix`, `GR00T N1`, `π0.5–π0.7`) | No (entangled) | Frozen | Frozen (`0–1/7` in [Paper 19](./The_Missing_Autopoietic_Middle_Humanoid_Control.md)) | No | No |
| **Agentic VLM Teleop** (`RoboDawn`, `RoboReflect`, `SELF-VLA`) | **Yes** | **Yes** (ICL / memory) | **No** (static stop-and-go planner) | No | Partial |
| **Shared Autonomy & AI Coaching** (`H-Metaphor`, `LILA`, `BAGEL`, `Z-COACH`, `L2C`) | **Yes** | **Yes** (human only) | **No** (static expert $\pi^*$) | **Yes** | No (human only) |
| **Co-Adaptive Neural Interfaces** (`Madduri et al. 2026 NMI`, `HDC`) | **Yes** | **Yes** (human only) | Partial (linear/EMG decoder, cursor task) | **Yes** | No |
| **CorelliaLab [Paper 20](./Asynchronous_LLM_Neocortex_Android_Architecture.md)** (3-Tier Android) | Partial (4 fixed API channels) | Frozen advisor | **Yes** (`MVP-Full v4.1`) | Static safety clamp only | No |
| **Paper 21: Symbiotic Two-Robot Teleop** | **Yes (Bow-Tie Waist)** | **Yes (HUD + Playbook)** | **Yes (`MVP-Full v4.1`)** | **Yes (Nonlinear $\lambda$ + Structural Coupling)** | **Yes (Identical Port)** |

**The Gap:** No existing system couples an **operator-agnostic (Human $\cong$ LLM) narrow-waist teleop interface** and a **co-adaptive coaching/control-transfer middleware** onto a **genuinely autopoietic continual-learning physical chassis**.

---

## Part 3 — Formal System Architecture: The Narrow-Waist Symbiotic Stack

To ensure clean empirical attribution and preserve 100% backward compatibility with `MVP-Full v4.1` and `tests/verify_blackbox_leak.py`, we organize the stack into **four strictly modular planes** separated by two zero-cheat boundaries:

```mermaid
flowchart TB
  subgraph P1["Plane 1 · Interchangeable Pilot (0.5-2 Hz Async · Human, Synthetic Learner, or Frozen LLM/VLM)"]
    PILOT["Operator Agent · Sees ONLY Goggles HUD g_t · Emits ONLY Gamepad Knobs u_g"]
    MEM["Optional Upstream Adaptation · Human Skill Learning OR Episodic Pilot Playbook"]
  end

  subgraph P2["Plane 2 · Symbiotic Teleop Middleware (The Narrow-Waist Workspace)"]
    HUD["Goggles Encoder · Compresses World/Somatic Telemetry + Contrastive Coaching Cues"]
    GATE["Coupling & Authority Kernel · Rate Decoupling, Nonlinear Coupling, Fading Assistance lambda(t)"]
    COACH["Upstream Coach · Tracks Pilot-Chassis Synchronization & Mediates Productive Failure"]
  end

  subgraph P3["Plane 3 · Autopoietic Chassis (60 Hz / 5.5 Hz · Unmodified MVP-Full v4.1 behind BlackBoxAgent)"]
    ORG["MVP-Full v4.1 · B0A/B0B Survival + B1 Local NLMS + B4 Latches/IOR + B6 1D PCN & 232-State CA3 + NREM"]
  end

  subgraph P4["Plane 4 · Blind Physical Test-Bench World (Testbed A: Demo 07 MuJoCo 4.1.0 Quadruped)"]
    WORLD["3D Rigid-Body Physics · 2.0 Hz Spinal PMTG · Mid-Life Faults (Sever Leg / Ice / Payload) · Semantic Targets"]
  end

  PILOT <--> MEM
  HUD -->|"Low-D Goggles g_t"| PILOT
  PILOT -->|"Low-D Gamepad u_g (m_g = 2)"| GATE
  GATE -->|"Arch A: Anonymous Rein Sensors s_rein (Zero Organism Edits)"| ORG
  GATE -.->|"Arch B (Notated Variant): H-Metaphor Action/Manifold Blending"| WORLD
  ORG -->|"M = 4 Anonymous Actuators u_t"| WORLD
  WORLD -->|"K = 10 Onboard Sensors + P = 4 Spindles + Pain/Energy"| ORG
  WORLD -->|"Public Camera / Target View + Somatic Vitals"| HUD
  GATE -->|"Synchronization & Intervention Telemetry"| COACH
  COACH -->|"Contrastive Cues & Fading Schedule"| HUD
```

### 3.1 The Narrow-Waist Contract: Goggles $\mathcal{G}$ and Gamepad $\mathcal{U}_g$

Every pilot—whether a human viewing a browser canvas, a synthetic parametric learner running 100-seed sweeps, or a frontier LLM/VLM queried asynchronously—connects through the **exact same narrow-waist contract**:

1. **Goggles Channel (`Middleware → Pilot`, sampled at `0.5–2.0 Hz`):**
   - **External Task Cue (What ONLY the Rider Knows):** Low-dimensional egocentric view or structured target/hazard vector (e.g., active semantic beacon bearing $\Delta \theta_{\text{target}}$, range $d_{\text{target}}$, hazard corridor flag, or low-res FPV frame for VLM evaluation). Crucially, the horse (`MVP-Full`) does *not* receive semantic target identity—establishing genuine ecological interdependence.
   - **Compact Somatic & Rein HUD (What the Horse Feels):** Distilled physical status derived strictly from public world/sensor telemetry (never private organism weights!): forward speed, yaw rate, 4-foot load balance / asymmetry alert, capsize/pain warning, current middleware authority $\lambda(t)$, and—when upstream coaching is enabled—one brief **contrastive mediation cue** (e.g., *"left rein saturating while chassis veers right — pulse gently or pause"*).
2. **Gamepad Channel (`Pilot → Middleware`, held/decayed asynchronously):**
   - A strictly bounded low-dimensional continuous vector $u_g \in [-1, +1]^{m_g}$ with **$m_g = 2$** on Testbed A:
     - **`u_steer ∈ [-1, +1]`:** Left/right rein pull (desired turning bias).
     - **`u_pace ∈ [-1, +1]`:** Urge / brake knob (`+1` = brisk advance, `0` = cruise/neutral, `-1` = halt/calm).
   - **Implicit `INV-06` Dead-Man Release:** If the pilot stalls, lags past its lease timeout ($\tau_{\text{lease}} \to 0$), or disconnects completely, the middleware decays $u_g \to 0$ smoothly over `1.5–2.0 s`; the autopoietic horse remains upright, balanced, and alive under its own local survival circuits.

### 3.2 Two-Timescale Coupled-Dynamics Formulation

Following Kelso's *Human Dynamic Clamp* (2014) and Madduri et al.'s (2026) two-learner framework, let $\theta_P(t)$ denote the pilot's slow adaptive state (human motor map, synthetic policy parameters, or LLM episodic playbook), $\theta_C(t)$ denote the autopoietic chassis's fast continual-learning state (`MVP-Full v4.1` `W_mot`, `B1` MOSAIC, `B4` `D1/D2`, `B6` 1D PCN & `CA3`), and $\lambda(t) \in [0, 1]$ denote the middleware's nonlinear coupling / authority state:

$$\dot{\theta}_C = \eta_C \, \mathcal{F}_{\text{auto}}\big(\theta_C,\; x_{\text{world}},\; \mathcal{M}_{\lambda}(u_g)\big) \qquad (\text{fast: } 60\text{ Hz} / 5.5\text{ Hz} + \text{NREM})$$

$$\Delta \theta_P = \eta_P \, \mathcal{F}_{\text{pilot}}\big(\theta_P,\; g_t,\; c_{\text{coach}}(t)\big) \qquad (\text{slow: } 0.5\text{–}2\text{ Hz / episodic})$$

$$\dot{\lambda} = \kappa_{\text{up}}\,\sigma\!\big(e_{\text{sync}}(t) - \epsilon_{\text{hi}}\big)\,(1 - \lambda) \;-\; \kappa_{\text{fade}}\,\sigma\!\big(\epsilon_{\text{lo}} - e_{\text{sync}}(t)\big)\,\lambda$$

where $\mathcal{M}_\lambda(u_g)$ is the middleware's mediated rein signal, $e_{\text{sync}}(t)$ measures **pilot-chassis behavioral alignment** (the discrepancy between the pilot's commanded heading/pace intent and the chassis's realized physical motion over a sliding window), and $\sigma(\cdot)$ is a smooth saturating sigmoid producing **nonlinear hysteretic coupling**: assistance tightens rapidly when the dyad loses synchronization or enters hazard, and fades smoothly (`L2C` / Grandma-Drone style) once sustained alignment is achieved. Rather than claiming analytical convergence a priori over real MuJoCo 3D contact physics and nonlinear `MVP-Full` plasticity, we treat the coupled learning-rate ratio $\eta_P / \eta_C$ and coupling gain as **empirical phase-diagram axes to be mapped directly in `Symb-Bench 02`**.

---

## Part 4 — Middleware Architectures: Architecture A (Primary) & Architecture B (Notated Follow-Up Branch)

A central engineering discipline of this monograph is **not** conflating two fundamentally different ways a middleware can couple a pilot to an autopoietic chassis. We designate **Architecture A** as our strict first implementation and explicitly document **Architecture B** as a clean post-experiment architectural branch.

### 4.1 Architecture A (Primary / Experiment 1): Pure Sensory-Port Structural Coupling ("Reins as Touch Sensors")

**Core Principle:** **Zero lines of code modified inside `organism/` (`MVP-Full v4.1`).** The autopoietic organism remains 100% unmodified behind [`BlackBoxAgent`](../organism/INTERFACE.md) (`INV-01`, `INV-02`, `INV-06` intact).

How does a human rider communicate with a real horse? A rider does **not** plug wires into the horse's spinal motor neurons. The rider applies **low-dimensional tactile perturbations** (left rein tension, right rein tension, leg squeeze, seat shift) onto the horse's *sensory surface*. The horse feels those tactile signals as ordinary sensory inputs, discovers through physical experience and reinforcement that turning away from rein pressure or moving with a leg cue yields comfort/reward, and integrates those cues seamlessly with its own balance, stride, and terrain adaptation.

**Exact Wiring on `Demo 07` (`MujocoQuadrupedWorld`):**
1. **Anonymous Rein Channels on `Observation.sensors`:** Extend the world's anonymous sensor vector from `K = 10` to **`K = 14`** (preserving strict channel anonymity—the organism never knows which indices are "reins"):
   - `s[0..9]`: Unchanged `Demo 07` onboard sensors (note: in semantic-target tasks, `s[0..1]` stereo antennas sense *all* beacons identically, or are masked/ambiguous across candidate beacons, so the horse cannot disambiguate the active target without the rider!).
   - `s[10] = max(0, +u_steer_med)` (left/CCW rein pressure $\in [0, 1]$).
   - `s[11] = max(0, -u_steer_med)` (right/CW rein pressure $\in [0, 1]$).
   - `s[12] = max(0, +u_pace_med)` (forward urge / leg-squeeze cue $\in [0, 1]$).
   - `s[13] = max(0, -u_pace_med)` (halt / calm-down cue $\in [0, 1]$).
   Splitting each signed gamepad knob into a **non-negative bilateral opponent pair** mirrors `MVP-Full`'s existing bilateral olfactory (`s[0..1]`), velocity (`s[2..3]`), and yaw (`s[4..5]`) representations, ensuring clean Weber–Fechner contrast inside `THAL` and symmetric local learning in `B1` and `B6`.
2. **Ecological & Coaching Coupling (Zero-Pain LIMA Compliance):**
   - **Primary Ecological Stake:** Only the **rider-visible active target** delivers real caloric `absorbed_energy` upon physical touch (`dist < 0.48 m`). When multiple visually distinct (but olfactorily identical) beacons exist, or when a hidden waypoint is visible only in the rider's goggles, **obeying the anonymous rein sensors `s[10..13]` becomes the sole causal path to caloric survival**—forcing genuine structural coupling without injecting artificial pain or oracle labels!
   - **Optional Fading Rein-Compliance Bridge (Early Horse Training, Paper 13 LIMA Style):** Just as [Paper 13](./Coaching_Curricula_for_Autopoietic_Constructs.md) used schedule-thinned bridging treats (`100% → 0%`) to bootstrap carrying, the middleware/world can optionally supply a small, rapidly fading caloric micro-treat (`→ 0%`) when the horse aligns its yaw/speed with an active rein cue during early acclimation, strictly fading to `0%` before evaluation.
3. **Middleware Mediation Inside Architecture A:**
   Even without touching motor outputs directly, the middleware still has a rich orthogonal workspace on the **input/output sides of the narrow waist**:
   - **Temporal smoothing & rate-limiting** of `u_g → u_med` (preventing jerky 1 Hz LLM step changes from startling `B1_SENS` habituation or spiking `NE`).
   - **Adaptive deadzone, nonlinear gain shaping, and rein-contrast boost** governed by $\lambda(t)$ (amplifying clear directional cues early, relaxing to nuanced low-amplitude reins once horse and rider synchronize).
   - **Upstream coaching & HUD curation** (feeding alignment errors, latency warnings, and somatic fault alerts back to the human or LLM pilot, and managing the LLM's Episodic Pilot Playbook).

**Why Architecture A Must Be Tested First:**
- It is the **purest scientific test of autopoietic structural coupling**: if an *unmodified* `MVP-Full v4.1` quadruped learns to translate anonymous 2-knob rein sensations into smooth 3D steering—and preserves that steering live across a severed leg or icy floor—we obtain an airtight, zero-cheat demonstration that requires zero changes to our verified `~366 KB` PCB/HIL brain!
- Equally important, **where Architecture A struggles** (e.g., slow initial rein acquisition, high lag on abrupt emergency halts, or inability to hold fine force setpoints) will empirically tell us *exactly* what additional mechanism is warranted—rather than guessing in advance.

---

### 4.2 Architecture B (Notated Follow-Up Variant / Experiment 2): `H-Metaphor` Action & Skill-Manifold Blending

> **Status:** **Explicitly Notated Branch — Deferred Until After Architecture A Empirical Results.** Do **not** implement Architecture B until `Symb-Bench 01–04` completes on Architecture A and exposes concrete performance or responsiveness limits.

**Motivation & Structural Difference:** In Architecture A, the rider can only *persuade* the horse through sensory channels; the middleware cannot physically cushion a catastrophic novice command (as in the Grandma-Drone shared-control loop) or execute immediate tight-rein trajectory overrides. Architecture B introduces **direct bidirectional control blending** inspired by Flemisch's *H-Metaphor*, `L2C` (`arXiv:2606.25337`), `BAGEL` (`arXiv:2612.07790`), and [Paper 20](./Asynchronous_LLM_Neocortex_Android_Architecture.md)'s bounded advisory channels:

1. **Dual-Path Coupling (Sensory Context + Bounded Motor/Latent Blend):**
   - The pilot's gamepad command $u_g$ enters **both** as an anonymous context sensation (`s_rein`) **and** as a low-dimensional motor/latent prior $u_{\text{prior}} = \mathcal{D}(u_g)$ decoded through a compact learned or minimal kinematic adapter (e.g., differential steer bias on `Demo 07`, or latent manifold coordinate $z_{\text{prior}} \in \mathcal{M}_{\text{skill}}$ on Unitree G1 / `Demo 06`).
   - Final actuation blends chassis autonomy $u_{\text{org}}$ and pilot-guided control via per-axis dynamic authority $\lambda(t) \in [0, \lambda_{\max}]$ strictly gated by `B0A/B2` physical safety (identical to Paper 20's Four-Band Viability Arbiter):
     $$u_{\text{exec}}(t) = \big(1 - \lambda_{\text{safe}}(t)\big)\, u_{\text{org}}(t) \;+\; \lambda_{\text{safe}}(t)\, \mathcal{D}\big(u_g(t)\big), \qquad \lambda_{\text{safe}}(t) = \lambda(t)\cdot g_{\text{viability}}(\text{pain}, \text{capsize}, E_s)$$
2. **Bidirectional Fading (True Grandma-Drone + Autopoietic Habituation):**
   - **When the Pilot is a Clumsy Novice:** High chassis autonomy ($\lambda$ low near hazards, higher on open straightaways—matching `L2C`'s track-adaptive $\lambda$ map!) cushions rookie mistakes while logging the exact **mediation residual** $e_{\text{med}}(t) = u_{\text{exec}}(t) - \mathcal{D}(u_g(t))$ as contrastive upstream coaching for the pilot.
   - **As the Pilot Improves:** $\lambda(t)$ smoothly opens up finer authority ("loose-rein beginner mode $\to$ tight-rein pro mode") *or*, conversely, as `MVP-Full` compiles recurring pilot routes into `CA3` / `B4` habits, the pilot naturally relaxes its inputs ("downward habituation").
3. **Why Keep Architecture B as a Clean Branch:**
   - Architecture B requires a decoder $\mathcal{D}(u_g)$ that maps low-D gamepad knobs into actuator or skill-manifold coordinates (breaking strict actuator-sign blindness on raw-joint worlds unless $\mathcal{D}$ itself is learned online via `W_mot` or lives on a pretrained skill manifold $\mathcal{M}_{\text{skill}}$ as in [Paper 18](./Navigating_Learned_Skill_Manifolds_SMDP_Primitives.md)).
   - Testing Architecture A *first* gives us a clean, zero-decoder baseline; if Architecture A already achieves high synchronization on `Demo 07`, we avoid unnecessary complexity, and if it reveals a specific responsiveness or novice-safety ceiling, Architecture B enters cleanly as a falsifiable A-vs.-B ablation (`Symb-Bench 05`).

---

## Part 5 — Primary Experimental Testbed (`Testbed A`): `Demo 07` 3D MuJoCo 4.1.0 Bio-Quadruped

We select **`Demo 07` (`worlds/mujoco_quadruped/`)** as **Testbed A** for four decisive engineering reasons:
1. **Literal Horse-and-Rider Homology:** `Demo 07` is an 8-joint, 4-legged 3D rigid-body quadruped running real `mujoco==4.1.0` physics in both Python and browser WASM (`@mujoco/mujoco@4.1.0` + Three.js), with `2.0 Hz` mammalian diagonal half-center spinal oscillators (PMTG), unaligned raw hip polarities (`[-FL, +FR, -BL, +BR]`), `0.615 rad` quadrature muscle spindles, and cycle-averaged 4-foot weight-bearing load sensors.
2. **Verified Zero-RAM Pure-Analog Baseline Already Exists:** Unmodified `MVP-Full v4.1` already graduates `L0 (0.85 m) → L5 (3.55 m, 360°)` in **6 simulated days (`91%` peak, `0` falls)**, graduates on **6-bit noisy memristors (`80%`, `0` falls)**, and survives mid-life **Severed `FL` leg (`34.0% / 36.0%` late vs. `4.4% / 0.0%` Frozen collapse, `W_mot[FL] 0.81 → 0.02`)** and **Ice (`μ = 0.16`, `+12.9%` over Frozen)** ([Design Note 07](../architecture/STREAMING_ANALOG_CA3_HIL_V41.md)).
3. **Instant Semantic Disambiguation Without Breaking Black-Box Isolation:** In baseline `Demo 07`, the quadruped tracks a single odorous beacon via its bilateral antennas `s[0..1]`. To create a **strictly non-cheatable symbiotic task** where *neither* robot can succeed alone, we construct **`SymbioticQuadrupedWorld`** (a clean extension/wrapper around `MujocoQuadrupedWorld`) featuring **Multi-Beacon / Semantic-Target Arenas**:
   - **Scenario T1 (2-Beacon Semantic Choice):** Two physically identical beacons spawn at separated bearings (`≥ 90°` apart). Both emit the *exact same* olfactory gradient on `s[0..1]` (or antennas are disabled in a pure-blind-steed ablation). **Only the Rider's Goggles indicate which beacon (e.g., Green vs. Red, or Waypoint A vs. Decoy B) is currently edible.** Touching the decoy yields `0.0` energy; touching the active beacon yields `0.28` real `absorbed_energy`.
   - **Scenario T2 (Multi-Waypoint Path / Visual Hazard Corridor):** A sequence of semantic waypoints or a visually marked hazard zone visible *only* to the Rider's Goggles, requiring continuous steering corrections over `10–25 s` rather than a single ballistic heading.
   - **Scenario T3 (Mid-Life Physical Trauma Under Active Teleop):** Identical to `T1/T2`, with unannounced mid-session injection of `Demo 07`'s real MuJoCo faults (**Severed `FL` leg**, **Weak Motor `15%`**, **Ice Floor `μ = 0.16`**, or **Heavy Payload `+2.5 kg`**). The Rider is *not* told the MuJoCo physics parameters—only sees the resulting drift and foot-load asymmetry on the Goggles HUD!
4. **Dual Python + Browser Portability:** Fast headless Python sweeps for coupled-oscillator rate experiments (`Pilot-Sim` and `Pilot-LLM`) plus instant interactive browser playtesting (`Pilot-Human` on WASD/gamepad in Three.js) sharing the exact same MuJoCo 4.1.0 physics.

### 5.1 Three Interchangeable Pilot Implementations Behind the Identical Port

| Pilot Class | Observation Input (`Goggles`) | Action Output (`Gamepad`) | Adaptation Mechanism (Upstream) | Scientific Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **`Pilot-Sim` (Parametric Synthetic Learner)** | Exact structured HUD dict (target bearing, range, yaw rate, foot-load symmetry, mediation cue) | `[u_steer, u_pace] ∈ [-1, 1]²` with configurable latency $L \in [0.1, 2.0]\text{ s}$, noise $\sigma$, and initial steering bias/inversion | Lightweight online policy gradient / RLS gain-and-bias learner with tunable rate $\eta_P \in [0, \eta_{\max}]$ | Fast 6-seed sweeps mapping the $(\eta_P, \eta_C, L, \lambda)$ **synchronization phase diagram**—directly testing our coupled-oscillator hypothesis |
| **`Pilot-Human` (Interactive Operator)** | Browser Three.js FPV / chase goggles + identical HUD gauges & contrastive cues | Keyboard / physical USB gamepad mapped identically to `[u_steer, u_pace]` | Native human sensorimotor learning across trials | Gold-standard biological reference proving Human $\cong$ LLM port interchangeability and generating human baseline telemetry |
| **`Pilot-LLM` (Asynchronous Frontier LLM / VLM)** | Exact same compact HUD text/JSON (+ optional FPV snapshot frame) at `0.5–1.5 Hz` | Structured tool/JSON emit `[u_steer, u_pace]` held by middleware until next async reply | **3 Ablated Tiers:** **(L0)** Frozen static system prompt; **(L1)** Live contrastive HUD coaching from middleware; **(L2)** Persistent **Episodic Pilot Playbook** (distilled between episodes or during synchronized dock-time sleep, zero weight updates) | Direct empirical test of **two-robot symbiosis**—measuring whether a slow frozen LLM + autopoietic `MVP-Full v4.1` horse achieves smooth, fault-resilient 3D control |

### 5.2 Quantitative Synchronization & Smoothness Metrics (Measuring Before Theorizing)

Honoring the discipline *"test first, analyze what actually happened rather than over-predicting,"* every run logs five objective, dimensionless dyad metrics alongside task success:

1. **Pilot–Chassis Cross-Correlation & Phase Lag ($\rho_{\text{sync}}, \Delta\phi$):** Normalized cross-correlation and optimal time lag between commanded `u_steer(t)` and realized quadruped yaw rate $\omega_z(t + \Delta\phi)$—directly measuring coupled-oscillator phase locking (Kelso / `HDC`).
2. **Dyadic Task Capture Rate & Caloric Survival (`Cap%`, `Decoy%`, `Falls`, `E_s`):** Fraction of active semantic beacons captured vs. decoys touched, capsize count, and endogenous `B0A` reserve health (`E_s`).
3. **Motion Smoothness & Control Jerk ($J_{\text{yaw}}, \text{Chatter Hz}$):** RMS angular jerk $\sqrt{\langle \ddot{\omega}_z^2 \rangle}$ and steering sign-reversal rate (directly comparable to [Paper 14](./Behavioral_Forensics_Negative_Feedback_Motor_Hygiene.md)'s fluency metrics and [Paper 20](./Asynchronous_LLM_Neocortex_Android_Architecture.md)'s smoothness claim).
4. **Two-Learner Non-Stationarity Index ($\text{Drift}_{\text{chase}}$):** Oscillation amplitude of $(\theta_P(t), W_{\text{mot}}(t))$ across consecutive epochs—explicitly detecting whether the two learners settle into a calm equilibrium or enter an unstable chasing cycle.
5. **Value of Independence (`VoI`) & `INV-06` Severance Score:** Following `L2C` (`arXiv:2606.25337`), periodically probe (a) **Middleware Fade Probe** ($\lambda \to 0$ / coaching off) to verify genuine pilot improvement rather than middleware dependency, and (b) **Pilot Unplug Probe** ($u_g \to 0$) to verify `0` falls and continued autonomous stability (`INV-06`).

### 5.3 Falsifiable Five-Stage Experimental Protocol (`Symb-Bench 01 → 05`)

| Benchmark Stage | Experimental Question | Conditions / Arms Compared | Primary Falsifiable Metrics & Decision Gates |
| :--- | :--- | :--- | :--- |
| **`Symb-Bench 01` — Pure Structural Coupling ("Can a Blind Horse Learn the Reins?")** | Under **Architecture A** (unmodified `MVP-Full v4.1`, `K = 14`, zero decoder), can a quadruped learn to follow an external rider's 2-knob reins to solve the 2-Beacon Semantic Choice task (`T1`)? | **(A1)** Plastic `v4.1` + Ideal `Pilot-Sim` (Arch A); **(A2)** Plastic `v4.1` + *No-Rider* (`u_g ≡ 0`, chance ceiling ~50% on 2 beacons); **(A3)** Plastic `v4.1` + *Inverted-Rein* `Pilot-Sim` (tests whether horse learns arbitrary anonymous rein polarity online!); **(A4)** Frozen `v4.1` + Ideal `Pilot-Sim` | **Pass Gate:** `(A1)` and `(A3)` both surpass `≥ 80%` active-beacon discrimination (`≤ 15%` decoy rate, `0` falls) vs. `~50%` chance on `(A2)` and `(A4)`; cross-correlation $\rho_{\text{sync}} \ge 0.65$ |
| **`Symb-Bench 02` — Coupled-Oscillator Rate & Latency Phase Diagram** | When *both* rider (`Pilot-Sim` with bias/gain error) and horse (`v4.1`) adapt simultaneously under realistic latency (`0.2 s → 2.0 s`), what coupling rates $(\eta_P, \eta_C)$ synchronize vs. oscillate? | `4 × 4` sweep over pilot adaptation rate $\eta_P \in \{0, \text{slow}, \text{med}, \text{fast}\}$ × latency $L \in \{0.1, 0.5, 1.0, 2.0\}\text{ s}$, plus linear vs. nonlinear hysteretic middleware coupling | **Deliverable (Empirical Map):** Phase diagram of $(\rho_{\text{sync}}, \text{Cap\%}, \text{Drift}_{\text{chase}}, J_{\text{yaw}})$ isolating the exact stable synchronization band and documenting any beating/oscillation failure modes |
| **`Symb-Bench 03` — Mid-Life Physical Faults Under Symbiotic Teleop** | When `FL` leg is severed (`gain = 0.0`), floor turns to Ice (`μ = 0.16`), or `+2.5 kg` payload is added mid-run (`T3`), does **two-sided symbiosis** beat one-sided adaptation? | **(S1)** Co-Adaptive (`v4.1` Plastic ON + Adaptive `Pilot-Sim`); **(S2)** Horse-Only (`v4.1` Plastic ON + Frozen Pilot); **(S3)** Rider-Only (Frozen `v4.1` + Adaptive Pilot); **(S4)** Flat-Output Drone Equivalent (`scripted_trot` + Adaptive Pilot) | **Pass Gate:** `(S1)` achieves the highest post-fault recovery (`≥ 2×` late capture rate over `(S3)` & `(S4)` on Severed `FL`), lowest yaw jerk $J_{\text{yaw}}$, and recovers with `0` weight resets |
| **`Symb-Bench 04` — Interchangeable Riders: Human vs. LLM on the Same Horse** | Plug **`Pilot-Human`** and **`Pilot-LLM`** (`L0` static, `L1` HUD-coached, `L2` Episodic Playbook + optional dock-time sleep distillation) onto the *same* `MVP-Full v4.1` quadruped port (`T1/T2/T3`) | **(H)** Human pilot; **(LLM-L0)** Frozen prompt; **(LLM-L1)** Live contrastive middleware HUD; **(LLM-L2)** Middleware HUD + Episodic Pilot Playbook (comparing continuous update vs. dock-time synchronized sleep consolidation); plus **`INV-06` mid-run rider hot-swap & unplug** | **Pass Gate:** `(LLM-L2)` significantly reduces steering chatter & improves `T1/T2` capture rate over `(LLM-L0)` across sessions without weight updates; hot-swap `Human ↔ LLM` and full unplug cause **`0` falls**; empirical comparison of continuous vs. sleep-synchronized playbook updates |
| **`Symb-Bench 05` — Architectural Branch Gate (Arch A vs. Arch B)** | After inspecting `Symb-Bench 01–04` empirical forensics, where does pure sensory-port coupling (Arch A) saturate—and does branching into **Architecture B** (`H-Metaphor` action/manifold blending) resolve it? | Head-to-head comparison on the hardest identified failure mode from `Symb-Bench 01–04` (e.g., `1.5–2.0 s` high-latency sharp obstacle turns or rookie-LLM safety rescue) | **Branch Rule:** Only adopt Architecture B if Arch A fails a concrete responsiveness, novice-safety, or task-throughput gate by `≥ 15%`—preserving Arch A as the clean zero-modification reference |

---

## Part 6 — Adversarial Red-Team: Six Failure Modes to Watch For Experimentally

Consistent with [Paper 16](./Hierarchical_Skill_Chunking_Literature_Audit_and_Red_Team.md) and [Paper 18](./Navigating_Learned_Skill_Manifolds_SMDP_Primitives.md), we document the six sharpest failure modes *before* running Experiment 1 so our telemetry instruments can catch them immediately if they occur:

| # | Failure Mode | Mechanism | How Our Instrumentation Detects It | Planned Mitigation / Test Lever |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **The Two-Learner Chase (Limit-Cycle Divergence)** | Pilot compensates for chassis drift at the exact rate the chassis fixes its own drift (e.g., pilot pulls harder left while `B1` NLMS simultaneously cures a rightward limp), causing sustained overshoot oscillations (Madduri et al., 2026) | Elevated `Drift_chase` index + bimodal phase lag $\Delta\phi$ in `Symb-Bench 02` | Asymmetric timescales ($\eta_P \ll \eta_C$), nonlinear deadzone/hysteresis in middleware, and explicit HUD notice when chassis `W_mot` or foot-load recovers |
| **2** | **Rein Ignorance (Sensory-Channel Suppression in Arch A)** | Because `s[10..13]` are completely anonymous, `MVP-Full` may ignore them if its own nose `s[0..1]` already yields easy calories | `Symb-Bench 01`: `(A1)` scores near `(A2)` (`~50%`) and `B1/B6` weights on `s[10..13]` remain near zero | Enforce genuine ecological interdependence (`T1` identical-scent multi-beacon disambiguation) + optional rapidly fading LIMA bridging treat (`100% → 0%`) during initial horse-breaking |
| **3** | **Latency-Induced Phase Inversion** | If async LLM inference takes `1.0–1.5 s` while the quadruped turns `90°` in `1.2 s`, a corrective left-rein command arrives after the robot already turned past target—converting negative feedback into violent spin oscillation | High `Chatter Hz` + negative $\rho_{\text{sync}}$ at $L \ge 1.0\text{ s}$ in `Symb-Bench 02/04` | Middleware command decay / hold-shaping (`u_med` decays smoothly toward `0` instead of holding stale bangs), predictive yaw-rate damping in HUD, and teaching the LLM pulsed/anticipation commands via `L1/L2` coaching |
| **4** | **Middleware Coddling / Gradual Disempowerment** | Especially relevant if branching to Architecture B (`L2C`, Hu et al., 2026): if the middleware silently rescues 100% of poor pilot commands, the pilot sees smooth success and never updates its playbook or skill | High assisted `Cap%` paired with collapse on the `VoI` Fade Probe ($\lambda \to 0$) | Explicitly separate **catastrophic safety floor** (always on: `B2` capsize/pain) from **task-guidance assistance** (faded adaptively to allow safe, informative productive failures) |
| **5** | **Stale Playbook Fossilization Across Horse Sleep** | In `LLM-L2`, the LLM writes a rule *"chassis pulls right after injury; always bias left +0.3"*—then overnight `NREM` sleep or `W_mot` adaptation heals the pull, and the outdated verbal rule actively degrades next-day performance | Sudden Day-$(d+1)$ accuracy drop immediately after `NREM` sleep or fault reversal | Timestamped / validity-conditioned playbook entries + automatic middleware flag (`"somatic_regime_changed"`) triggering lightweight playbook re-verification |
| **6** | **Narrow-Waist Starvation (Dimensionality Too Small)** | $m_g = 2$ knobs (`steer, pace`) is natural for a quadruped, but may under-specify contact-rich 7-DoF manipulation where object orientation, grip force, and regrip timing couple tightly | Plateau in `Cap%` even under an expert human pilot using the exact same `m_g = 2` gamepad | Directly diagnosed by **Operator Equivalence**: if `Pilot-Human` also hits a ceiling on the same gamepad, the bottleneck is the *waist geometry*, not the LLM—justifying a measured expansion ($m_g: 2 \to 3\text{–}4$) or context-dependent latent axes (`LILA`) |

---

## Part 7 — Stage 2 Horizon: Returning to `dexterity` (Fine Manipulation)

The founding namesake of this repository is **`dexterity`**—fine, contact-rich manipulation where traditional frozen policies snap fragile objects, jam against mechanical stops, or fail catastrophically on subtle friction shifts. Testing symbiotic two-robot teleoperation on **Testbed A (`Demo 07` 3D Quadruped)** first is a deliberate stepping stone: locomotion provides an intuitive, physically rich, 2-knob horse-and-rider proving ground to discover the laws of narrow-waist co-adaptation empirically.

Once `Symb-Bench 01 → 05` establishes reliable two-robot synchronization on the quadruped, **Stage 2 transfers the exact same middleware and narrow-waist philosophy directly onto fine manipulation**, beginning with our existing **`Demo 06` (`worlds/tri_finger_rig/`, 7-DoF 3-Finger Manipulator & Screw-Turning Lab)**:

| Dimension | Testbed A (`Demo 07` · 3D MuJoCo Quadruped) | Stage 2 Target (`Demo 06` · 7-DoF 3-Finger Screw Rig → Dexterous Hand) |
| :--- | :--- | :--- |
| **Raw Chassis Ports** | `M = 4` legs, `K = 10` sensors, `P = 4` spindles (`2.0 Hz` PMTG) | `M = 7` DoFs (`3 × 2`-DoF series-elastic fingers + `±55°` bounded wrist), `K = 14` tactile/object sensors, `P = 7` proprioceptors ([Paper 15](./Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md)) |
| **Narrow-Waist Gamepad ($m_g$)** | `m_g = 2`: `[u_steer, u_pace]` | **`m_g = 3`**: `[u_grasp_squeeze, u_twist_torque, u_regrip_release]` (compressing 7 strongly coupled contact DoFs into 3 human/LLM-legible intent knobs!) |
| **Narrow-Waist Goggles** | Target bearing/range, visual hazard, 4-foot load balance | Object pose/thread progress (`0 → 1`), slip/over-crush margin (`F_n` vs. `0.92` pain stop), wrist-angle proximity to `±55°` hard stop |
| **What the Rider Owns (Cortex)** | Which semantic target to pursue, route planning, pace/caution strategy | High-level manipulation phase: when to grasp, which direction/turns to screw, when to release/regrip, fragile vs. firm object semantics |
| **What the Chassis Owns (Autopoietic Hand)** | 3D balance, leg polarity discovery, gait rhythm, live severed-leg & ice compensation | `60 Hz` `B1` Golgi Ib anti-crush compliance, tripod contact force balancing, micro-slip arrest, wrist-stop recoil, and cyclic finger-gaiting fluency |
| **Concrete Symbiosis Payoff** | Smooth, injury-resilient 3D navigation from a `0.5–1 Hz` pilot | **The `"grasp"` thesis realized:** an LLM issues low-D `"grasp"` and `"turn CW"`; initially clumsy contact matures online inside `MVP-Full` into silky, compliant, multi-stroke `360°` dexterous manipulation (`D1 → D6`)—and later scales onto bimanual LBM/Unitree G1 hands ([Paper 18](./Navigating_Learned_Skill_Manifolds_SMDP_Primitives.md)) |

---

## Part 8 — Summary & Implementation Readiness Checklist

Before moving from this formal specification into code, our architectural decisions are locked cleanly and version-branched:

1. **Theoretical Grounding Locked:** Narrow-waist bow-tie protection (Doyle & Csete, 2011) + Shared Global Workspace (Goyal & Bengio, 2022) + Structural Coupling (Maturana & Varela, 1980) + `H-Metaphor` & `L2C` coaching middleware (Flemisch et al.; Hu et al., 2026) + Two-Learner Co-Adaptation & `HDC` coupled dynamics (Madduri et al., 2026; Dumas & Kelso, 2014) + weight-free closed-loop VLM teleop (`RoboDawn`, 2026).
2. **Primary Architecture Locked (`Architecture A`):** Pure sensory-port structural coupling (`K = 10 → 14` anonymous bilateral rein channels on `Demo 07`), **zero modifications to `organism/` (`MVP-Full v4.1`)**, 100% compliant with `tests/verify_blackbox_leak.py` (`INV-01 / INV-02 / INV-06`).
3. **Follow-Up Branch Notated (`Architecture B`):** `H-Metaphor` bidirectional action/skill-manifold blending with dynamic authority $\lambda_{\text{safe}}(t)$, explicitly held behind the `Symb-Bench 05` empirical decision gate.
4. **Testbed Sequence Locked:** **Testbed A (`Demo 07` 3D MuJoCo Quadruped, `Symb-Bench 01 → 05`)** first to empirically map coupled-rate synchronization, fault resilience, and Human $\cong$ LLM rider interchangeability $\longrightarrow$ **Stage 2 (`Demo 06` 7-DoF 3-Finger Rig & Fine Manipulation)** to deliver the project's namesake `dexterity`.

---

## Primary References

1. Doyle, J. C., & Csete, M. (2011). *Architecture, constraints, and behavior*. Proceedings of the National Academy of Sciences (PNAS), 108(Suppl 3), 15624–15630.
2. Csete, M., & Doyle, J. (2004). *Bow ties, metabolism and disease*. Trends in Biotechnology, 22(9), 446–450.
3. Maturana, H. R., & Varela, F. J. (1980). *Autopoiesis and Cognition: The Realization of the Living*. D. Reidel Publishing.
4. De Jaegher, H., & Di Paolo, E. (2007). *Participatory sense-making: An enactive approach to social cognition*. Phenomenology and the Cognitive Sciences, 6(4), 485–507.
5. Bengio, Y. (2017). *The Consciousness Prior*. (`arXiv:1709.08568`).
6. Goyal, A., Didolkar, A., Lamb, A., Badola, K., Ke, N. R., Rahaman, N., Binas, J., Blundell, C., Mozer, M., & Bengio, Y. (2022). *Coordination Among Neural Modules Through a Shared Global Workspace*. ICLR 2022 (`arXiv:2103.01197`).
7. Flemisch, F., Adams, C. A., Conway, S. R., Goodrich, K. H., Palmer, M. T., & Schutte, P. C. (2003). *The H-Metaphor as a Guideline for Vehicle Automation and Interaction*. NASA/TM-2003-212672.
8. Flemisch, F., Abbink, D. A., Itoh, M., Pacaux-Lemoine, M.-P., & Weßel, G. (2019). *Joining the blunt and the pointy end of the spear: towards a common framework of joint action, human–machine cooperation, cooperative guidance and control, shared, traded and supervisory control*. Cognition, Technology & Work, 21, 555–568.
9. Reddy, S., Dragan, A. D., & Levine, S. (2018). *Shared Autonomy via Deep Reinforcement Learning*. Proceedings of Robotics: Science and Systems (RSS 2018).
10. Jeon, H. J., Losey, D. P., & Sadigh, D. (2020). *Shared Autonomy with Learned Latent Actions*. Proceedings of Robotics: Science and Systems (RSS 2020).
11. Karamcheti, S., Srivastava, M., Liang, P., & Sadigh, D. (2022). *LILA: Language-Informed Latent Actions*. Conference on Robot Learning (CoRL 2021 / PMLR 164, `arXiv:2111.03205`).
12. Nikolaidis, S., Zhu, Y. X., Hsu, D., & Srinivasa, S. (2017). *Human-Robot Mutual Adaptation in Shared Autonomy*. Proceedings of the 2017 ACM/IEEE International Conference on Human-Robot Interaction (HRI 2017), 294–302 (`arXiv:1701.07851`).
13. Srivastava, M., Iranmanesh, R., Cui, Y., Gopinath, D., Sumner, E. S., Silva, A., Dees, L., Rosman, G., & Sadigh, D. (2025). *Shared Autonomy for Proximal Teaching (`Z-COACH`)*. 20th ACM/IEEE International Conference on Human-Robot Interaction (HRI 2025), 232–241.
14. Hu, H., et al. (2026). *AI Coaching for Accelerating Human Skill Development with Reinforcement Learning (`Learning to Coach` / `L2C`)*. (`arXiv:2606.25337`; IROS 2026 Workshop oral).
15. BAGEL Authors (2026). *Belief-Based Geometric Policy Composition for Shared Autonomy*. (`arXiv:2612.07790`).
16. Dumas, G., de Guzman, G. C., Tognoli, E., & Kelso, J. A. S. (2014). *The human dynamic clamp as a paradigm for social interaction*. Proceedings of the National Academy of Sciences (PNAS), 111(35), E3726–E3734.
17. Madduri, M. M., Yamagami, M., Li, S. J., Burckhardt, S., Burden, S. A., & Orsborn, A. L. (2026). *Computational framework to predict and shape human–machine interactions in closed-loop, co-adaptive neural interfaces*. Nature Machine Intelligence, 8, 372–387 (`doi:10.1038/s42256-026-01194-z`).
18. Perdikis, S., & Millán, J. d. R. (2020). *Brain-Machine Interfaces: A Tale of Two Learners*. IEEE Systems, Man, and Cybernetics Magazine, 6(3), 12–19.
19. Kumar, S., Chen, X.-Y., & Wang, X.-M. (2025). *Mapping Human-Agent Co-Learning and Co-Adaptation: A Scoping Review*. (`arXiv:2506.06324`).
20. Guo, M.-H., Mo, Z.-H., et al. (2026). *Transferring the Intelligence of VLMs to Robotic Control (`RoboDawn`)*. (`arXiv:2609.22966`).
21. Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K., & Yao, S. (2023). *Reflexion: Language Agents with Verbal Reinforcement Learning*. NeurIPS 2023 (`arXiv:2303.11366`).
22. RoboReflect Authors (2025). *RoboReflect: A Robotic Reflective Reasoning Framework for Grasping Ambiguous Objects*. (`arXiv:2501.09307`).
23. RA-VLA Authors (2026). *RA-VLA: Retrieval-Augmented VLA for Test-Time Adaptation*. (`arXiv:2608.25585`).
24. CorelliaLab (2026). *Paper 15: Continuous Reflexes, Mode Latching & Long-Range Memory (`MVP-Full v2.0` & 7-DoF Demo 06)* ([`Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md`](./Continuous_Reflexes_Mode_Latching_and_Long_Range_Memory_v2.md)), *Design Note 07 (`MVP-Full v4.1` Zero-RAM Streaming & Demo 07)* ([`STREAMING_ANALOG_CA3_HIL_V41.md`](../architecture/STREAMING_ANALOG_CA3_HIL_V41.md)), and *Android Trilogy Papers 18–20* ([`Asynchronous_LLM_Neocortex_Android_Architecture.md`](./Asynchronous_LLM_Neocortex_Android_Architecture.md)).
