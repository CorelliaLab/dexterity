# Beyond Frozen World Models: A Multi-Timescale Homeostatic Architecture for Continually Plastic Embodied Agency

> **Position & Architecture Paper — Working Draft v1.0**  
> **Keywords:** Embodied Agency, Continual Online Plasticity, Nested Homeostatic Control, Impedance-Bounded Memory, Phase Response Dynamics, Active Inference, Behavior-First Cognition, Beyond Frozen VLMs/VLAs/LBMs/JEPA

---

## Abstract

Contemporary embodied AI is dominated by massive foundation models trained offline and deployed with frozen parameters—spanning real-time Vision-Language Models (VLMs), Vision-Language-Action policies (VLAs), Large Behavior Models (LBMs), and latent world models (JEPA / PMAX). While these systems excel at semantic narration and interpolating static demonstration manifolds, they remain fundamentally distinct from biological organisms: they cannot adapt synaptically during interaction, cannot run continuous sub-10 ms closed-loop sensorimotor control, lack active causal grounding through efference copy, possess no intrinsic homeostatic stakes, and rely on global offline backpropagation rather than local low-power plasticity.

We argue that closing this gap does not require a larger passive world simulator, because real ecological niches are far too high-dimensional and chaotic to predict exhaustively. Instead, survival in uncertain environments is **behavior-first** and **viability-driven** rather than globally optimal: sensors act as ecological polarizers, behaviors emerge at the intersection of body and niche, and deliberation itself is best understood as covert, internalized action that top-down actuates sensory cortex. Central to this synthesis is a dynamical reinterpretation of memory: rather than discrete storage boxes (sensory, working, short-term, long-term), multi-timescale memory emerges from **flexible timescale allocation** across coupled dynamical substrates—analogous to dynamically spawned execution threads—whose effective capacity and persistence arise from **impedance mismatches** at the boundaries between interacting regions.

Building on these principles, we propose a **4-Timescale Nested Homeostatic Predictive Architecture** uniting: (0) 100–500 Hz co-attached peripheral predictive loops with local efference copy, (1) a continuous homeostatic neuromodulator core governed by slowly plastic nonlinear gain curves (S, Inverted-U, U, W), (2) a 5–15 Hz continual unlabeled skill memory driven by local three-factor eligibility traces and complementary consolidation, and (3) an optional, asynchronous 0.5–2 Hz frozen multimodal cortex for slow semantic biasing and offline consolidation. Finally, we situate this architecture against contemporary counter-mainstream programs (OaK, Monty, Active Inference, Affordance Competition, e-prop, LTCs), identify three genuinely unsolved stability bottlenecks, and specify a zero-wrapper, perturbation-focused falsification protocol.

---

## 1. Introduction: The Frozen-Weight Mirage in Embodied AI

Live multimodal models (such as Project Astra, Gemini Live, and GPT-4o Realtime) alongside robotic foundation policies—Vision-Language-Action models (RT-2, OpenVLA, $\pi_0$) and Large Behavior Models (LBMs) built on scaled Diffusion Policy—have created a compelling illusion of real-time embodied intelligence. A camera streams video; a model describes a cluttered desk, responds to verbal interruptions, or commands a humanoid torso through multi-step manipulation sequences.

Yet anyone who watches these systems leave their training manifold notices an unmistakable chasm separating them from even a mouse, a jumping spider (*Portia*), or a honeybee. When lighting shifts subtly, an actuator loses torque, an obstacle blocks a habitual path, or a tempting local cue leads into a deceptive dead end, biological organisms do not freeze or replay the nearest training demonstration. They hesitate, feel frustration, shift sensory bandwidth, abandon failing habits, recalibrate their own body dynamics online, and persist until viability is restored.

We contend that the field's dominant scaling trajectory suffers from two compounding blind spots:

1. **The Static-Deployment Assumption:** Almost all frontier architectures draw a hard boundary between *design-time offline training* (billions of GPU-hours over static datasets) and *runtime inference* (completely frozen weights). Whatever adapts during interaction lives inside a fleeting attention window that evaporates rather than reshaping the substrate.
2. **The Simulation / Optimization Illusion:** Both offline imitation policies (VLAs/LBMs) and world-model planners (JEPA/MPC) implicitly equate intelligence with *optimizing* trajectories inside an accurate global representation of the world. In laboratory benchmarks—and in toy simulations where engineers inadvertently smuggle human physics priors into behavioral wrapper code—optimization looks triumphant. In chaotic, unmodeled physical niches, sharp optima are notoriously brittle; biological intelligence is forged for **robustness (viability under uncertainty)**, not mathematical optimality.

### Contributions of This Paper
1. **A Five-Gap Diagnosis (Section 2):** We formalize five structural mismatches between live multimodal/robotic foundation models (VLM, VLA, LBM, JEPA/PMAX) and biological sensorimotor agency.
2. **Behavior-First Survival & Covert Action (Section 3):** We argue against omniscient predictive world models, recasting sensors as ecological polarizers, robustness over optimality, and planning as covert action that top-down actuates sensory cortex.
3. **Impedance-Bounded Emergent Memory & Dynamic Timescale Threading (Section 4):** Drawing from Phase Response Curves (PRCs) and continuous-time physical substrates, we propose a dynamical account of memory capacity and multi-timescale retention governed by boundary impedance mismatches rather than static RAM-like modules.
4. **The 4-Timescale Nested Homeostatic Predictive Architecture (Section 5):** We specify a concrete, falsifiable multi-rate system graph that integrates co-attached local learning, slowly plastic nonlinear emotion curves, unlabeled organic skills, and optional asynchronous foundation models.
5. **Counter-Mainstream Synthesis & Anti-Cheat Falsification Protocol (Sections 6–7):** We map our framework onto active non-mainstream programs, confront three genuine open bottlenecks, and define strict zero-wrapper benchmarks centered on survival under perturbation.

---

## 2. Five Structural Gaps Between Live Foundation Models and Living Agency

Even when wrapped in low-latency streaming pipelines or high-frequency diffusion action heads, contemporary foundation architectures diverge from living organisms along five structural axes:

### Gap 1: Frozen Synapses vs. Continuous Runtime Plasticity
During live interaction, a deployed VLM, VLA, or LBM changes **zero synaptic weights**. Apparent in-context adaptation resides solely inside transient activation buffers (KV-caches) with finite horizon and quadratic cost. Biological nervous systems have no separation between training and deployment: synaptic efficacy, intrinsic excitability, and circuit gain remodel continuously across nested timescales—from hundreds of milliseconds of short-term facilitation, through minutes of neuromodulator-gated reinforcement, to offline structural consolidation during sleep.

### Gap 2: 1 Hz Discrete Tokens vs. 100–1000 Hz Nested Closed-Loop Control
Live multimodal models sample perceptual frames at 1–5 Hz with 200–500 ms round-trip latency and emit discrete language or discretized action tokens. Biological embodiment is a nested hierarchy of continuous-time feedback loops: spinal stretch and contact reflexes at **200–1000 Hz** (10–30 ms), vestibular-cerebellar balance and gaze stabilization at **50–100 Hz**, rhythmic cortical-striatal action selection at **5–15 Hz** (rodent theta / primate alpha), and deliberative goal modulation over seconds to hours. Attempting agile physical control through an autoregressive token stream is structurally akin to riding a bicycle by texting instructions to one's legs.

### Gap 3: Passive Observation vs. Active Causal Grounding (*Efference Copy*)
Foundation VLMs and video world models are trained overwhelmingly on *passive* internet corpora—observing scenes without ever intervening in them. They excel at semantic classification ("a ceramic mug") yet lack intrinsic causal coupling between self-generated torque and sensory consequence. Biological perception is forged from birth by **active sensorimotor contingency** (Held & Hein, 1963; Bach-y-Rita, 1972): every motor discharge broadcasts an *efference copy* to sensory circuits to predict the self-caused sensory shift. A wall is not first a semantic category; it is the visual/tactile manifold that predicts an abrupt deceleration jolt if forward torque continues.

### Gap 4: Reactive Prompting vs. Autopoietic Homeostasis and Intrinsic Stakes
Without an external prompt or task specification, a live multimodal model sits inert. It experiences no metabolic drift, no physical damage, no boredom, and no frustration. Living organisms are **autopoietic and homeostatic**: essential internal physiological variables drift continuously out of viable bounds, generating intrinsic motivational pressure that forces exploration, abandonment of dead ends, and self-preservation without external instruction.

### Gap 5: Global Offline Backpropagation vs. Local Milliwatt Computation
A mouse executes vision, olfaction, whisking, differential locomotion, spatial navigation, and lifelong continual learning on roughly **0.1 watts** (~70 million neurons) using strictly *local* synaptic plasticity rules gated by low-dimensional broadcast neuromodulators. Frontier models require orders of magnitude more power per inference step and rely on non-local backpropagation through time across static mini-batches.

### Positioning Existing Paradigms: VLM, VLA, LBM, and JEPA / PMAX

A common rebuttal is that robotics has already moved past pure VLMs toward **VLAs** ($\pi_0$, OpenVLA), **LBMs** (Boston Dynamics / Toyota Research Institute whole-body diffusion policies), and non-generative latent world models (**JEPA**, tracing directly to Jürgen Schmidhuber & Daniel Prelinger's 1992 **Predictability Maximization, PMAX**). Table 1 summarizes why each captures an important piece yet still leaves the core agency gap open:

| Architectural Paradigm | Primary Mechanism | Runtime Synaptic Plasticity | Closed-Loop Rate | Active Causal Grounding | Intrinsic Homeostasis | Primary Failure Mode in Chaotic Niches |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Live VLM** (e.g., Astra, Gemini Live) | Tokenized multimodal attention | None (KV-cache only) | ~1–5 Hz | Passive video/text | None (prompt-driven) | Latency collapse; ungrounded semantics; forgets on reset |
| **VLA / LBM** (e.g., $\pi_0$, TRI Atlas LBM) | VLM + scaled Diffusion / Flow action chunks | Frozen at deployment | ~10–50 Hz | Offline teleop imitation | None (task-conditioned) | Off-manifold brittleness; replays nearest demo when trapped |
| **JEPA / PMAX** (Schmidhuber '92; V-JEPA 2 / LeJEPA) | Latent-to-latent predictability maximization + MPC | Frozen encoder/predictor | Planning-limited | Mostly passive video | External cost function | Rollout error explosion in chaotic environments; observer-centric |
| **Biological Organism** (e.g., Mouse, *Portia*) | Nested plastic sensorimotor loops + homeostasis | Continuous, multi-scale | 10–1000 Hz nested | Efference copy from birth | Autopoietic survival drives | Bounded rationality; no formal safety guarantees |
| **Proposed 4-Layer Architecture** | Fast predictive loops + plastic S/U/W core + 3-factor skills + async cortex | Continuous online (Layers 0–2) | 100–500 Hz / 5–15 Hz / 0.5–2 Hz | Local efference copy per appendage | Homeostatic disequilibrium & curiosity | Open bottlenecks: 15 s+ credit horizon, coupled-loop stability, high-D online vision |

> [!NOTE]
> **Where VLAs, LBMs, and JEPA/PMAX *do* belong:** Rather than rejecting them outright, our framework repositions them cleanly. An LBM or diffusion policy can serve as a *pretrained motor prior* initializing Layer 2's unlabeled skill manifold (provided fast local plasticity remains unlocked underneath). Likewise, a JEPA/PMAX encoder can serve as a *compressed latent sensory front-end* that discards pixel noise—so long as it is stripped of the burden of omniscient long-horizon rollout planning.

---

## 3. Behavior-First Survival in Chaotic Niches

### 3.1 Against Omniscient World Models: The Chaos Horizon
Advocates of world-model planning (including recent JEPA-based control proposals) envision an agent predicting future abstract states over long horizons and optimizing action sequences via Model Predictive Control (MPC). This runs squarely into what Richard Sutton terms the **Big World Hypothesis** (Javed & Sutton, 2024): any bounded agent inhabits a physical ecosystem whose true state dimensionality vastly exceeds the agent's representational capacity.

In chaotic contact-rich environments—deformable terrain, turbulent odor plumes, unpredictable conspecifics, mechanical wear—forward rollout uncertainty compounds exponentially. A mouse navigating a cluttered barn does **not** predict the trajectory of every air eddy or maintain a metric 3D map locating hidden cheese. Rather, **its closed-loop behaviors lead it to the cheese**. Survival depends on possessing a compact repertoire of flexible, self-stabilizing behavioral dispositions whose feedback coupling with the environment reliably guides the organism into viable regions.

### 3.2 Sensors as Ecological Polarizers and Behaviors as Part of the Niche
Critics of local biological learning frequently point out that raw 4K RGB video overwhelms low-power online algorithms. That objection implicitly assumes an agent *ought* to ingest an unconstrained, task-neutral mirror of reality. Biological organisms do the opposite:

- **Sensors act as physical polarizers:** Eyes with narrow foveae, directional whiskers, chemotactic antennae, and vestibular canals physically filter a high-dimensional ecosystem down to the exact equivalence classes of variation relevant to survival. Anything outside that ecological bandpass is *simply missed*—and missing irrelevant dimensions is a feature, not a bug.
- **Behaviors are carved by the niche:** Echoing J.J. Gibson's *affordances* (1979), Varela et al.'s *structural coupling* (1991), and Paul Cisek's *Affordance Competition Hypothesis* (2007), behaviors are not isolated software routines executed *upon* a passive world; they exist strictly at the intersection of body morphology and ecological dynamics. Multiple sensorimotor affordances are prepared in parallel and compete continuously for execution, biased by internal homeostatic state.

### 3.3 Robustness (Viability) Over Brittle Optimality
Mainstream ML benchmarks almost universally measure **optimality** on a fixed objective: lowest MSE, highest episode score, shortest path on a static suite. Yet optimization in high-dimensional parameter spaces systematically discovers razor-thin solutions that exploit stationary correlations and shatter under minor distribution shift.

Living systems optimize for **viability (robustness under uncertainty)**—keeping essential internal variables inside survivable bounds across unforeseen perturbations (Ashby, 1952; Varela et al., 1991). Two uncomfortable engineering corollaries follow directly:
1. **Online continual learners often lose static Day-1 benchmarks** while winning Day-30 survival under unmodeled wear, polarity reversals, or deceptive traps. Evaluating them solely on stationary speed or sample efficiency misses their core evolutionary advantage.
2. **Formal safety guarantees may be fundamentally incompatible with open-ended adaptive agency.** In biology, there is no mathematical proof that an animal will never make a fatal mistake; there are only nested homeostatic guardrails, pain reflexes, and rapid online recovery. Designing for graceful, self-correcting viability is more realistic than chasing provable optimality in chaotic worlds.

### 3.4 Planning as Covert Blind Behavior & Actuated Sensory Cortex
If behavior-first closed loops handle immediate survival, where does **planning** come from? One tempting fallacy is to treat planning as a totally separate symbolic engine bolted atop reflexes.

Neuroscience points to a far more parsimonious answer. In György Buzsáki's *The Brain from Inside Out* (2019), cognition and planning are **internalized ("covert") action**: the exact same hippocampal-cortical sequence circuits evolved for physical navigation run offline while overt spinal motor output is inhibited. Planning is therefore still a *sophisticated blind behavior*—a trajectory through internal state space whose outputs are not external muscle torques.

Crucially, this reframes the role of sensory cortex itself: **visual and sensory cortices can be top-down actuated.** In mammalian neocortex, top-down feedback projections descending from prefrontal, parietal, and premotor regions into primary and secondary visual cortex outnumber bottom-up retinal-thalamic projections, and even V1 contains Layer 5 motor-like output neurons. Mental imagery, visual attention, and covert detour simulation occur when higher action circuits *drive* sensory cortex like an internal actuator—injecting candidate covert actions to see what sensory-affordance resonances return before committing muscles to the world.

---

## 4. Impedance-Bounded Emergent Memory & Dynamic Timescale Allocation

Standard cognitive science and AI architectures routinely partition memory into four fixed engineering boxes: *sensory buffers*, *working memory* (KV-cache / RNN hidden state), *short-term episodic memory*, and *long-term weight memory*. We propose a fundamentally different physical hypothesis grounded in dynamical systems, Phase Response Curves (PRCs), and coupled oscillatory substrates:

> **Hypothesis (Emergent Timescale-Threaded Memory):** *The canonical "four memory systems" of human cognition—along with numerous unnamed intermediate memories spanning subcortical nuclei and peripheral loops—are not distinct architectural vaults. They are emergent dynamical regimes of a single multi-timescale physical substrate that dynamically allocates processing timescales like transient compute threads, and whose storage capacity and retention horizons are determined by **impedance mismatches** at the boundaries bookending each dynamical region.*

### 4.1 Flexible Timescale Allocation as Dynamically Spawned Threads
In phase-coupled nonlinear oscillators and continuous-time neural substrates (such as Liquid Time-Constant networks and biological cortical assemblies), the effective relaxation time constant $\tau_i$ of a sub-population is not fixed—it is dynamically modulated by input drive, neuromodulatory gain, and phase-locking relationships characterized by the circuit's **Phase Response Curve (PRC)** $Z(\phi)$:

$$\dot{\phi}_i = \omega_i + \sum_{j} K_{ij}(m)\, Z_i(\phi_i)\, g(\phi_j - \phi_i), \qquad \tau_{\text{eff}, i}(t) = \frac{\tau_{0,i}}{1 + \tau_{0,i}\, \alpha_i(t)}$$

where $m(t)$ is the homeostatic neuromodulator vector and $\alpha_i(t)$ is the instantaneous input-dependent conductance/damping term.

When an ecological interaction demands holding a transient context for 800 ms (tracking a disappearing target behind a baffle) or 15 s (sustaining a delayed-gratification detour), phase entrainment and conductance modulation temporarily carve out a coherent slow manifold across a subset of units—**spawning a dynamical "thread" matched precisely to the timescale required by the computation**. Once the homeostatic tension resolves, the coupling relaxes, the slow manifold dissolves, and those exact physical units immediately return to fast sensorimotor duty. Processing bandwidth is thus fluidly reallocated without pre-allocating static memory slots for every possible timescale.

### 4.2 Memory Capacity from Boundary Impedance Mismatches
A purely open, homogeneous dynamical medium suffers from the classic *fading memory* / Echo State collapse: incoming perturbations wash straight through and dissipate. How does a continuous physical substrate trap and hold state without digital flip-flops?

Borrowing directly from transmission-line physics and biophysical RC cell membranes, consider a local memory region $\mathcal{M}$ with intrinsic dynamical impedance $Z_{\mathcal{M}}$ (capturing its internal conductance, recurrent damping, and leakage rate) bookended by upstream and downstream boundary regions $\mathcal{R}_{\text{in}}, \mathcal{R}_{\text{out}}$ with interface impedances $Z_{\text{in}}, Z_{\text{out}}$:

$$\Gamma_{\text{in}} = \frac{Z_{\text{in}} - Z_{\mathcal{M}}}{Z_{\text{in}} + Z_{\mathcal{M}}}, \qquad \Gamma_{\text{out}} = \frac{Z_{\text{out}} - Z_{\mathcal{M}}}{Z_{\text{out}} + Z_{\mathcal{M}}}$$

- **High-impedance walls with gated low-impedance I/O ports ($|\Gamma| \to 1$ when closed, $|\Gamma| \to 0$ when gated open):** When the bookending boundaries exhibit high impedance relative to $\mathcal{M}$, travelling dynamical waves reflect internally rather than leaking out—extending the effective retention time constant $\tau_{\text{mem}}$ well beyond the intrinsic decay time $\tau_0$ of any individual unit:

$$\tau_{\text{mem}} \approx \frac{\tau_0}{1 - \rho_{\mathcal{M}}\,|\Gamma_{\text{in}}\Gamma_{\text{out}}|^{1/2}}$$

- **Capacity as Spectral Standing Modes:** The usable memory capacity $C_{\mathcal{M}}$ of the region is bounded by the number of distinguishable, non-interfering standing dynamical modes supported between its impedance boundaries—determined by the *impedance contrast* $|\Gamma|$ and the substrate's effective bandwidth-delay product, rather than a literal count of addressable registers.
- **Impedance Discontinuities Explain Apparent "Symbols":** Sharp impedance transitions steepen continuous rise times into near-step-function phase transitions. Viewed macroscopically from outside, continuous subsymbolic attractor switches bounded by high-impedance walls *appear* to be discrete symbols or memory items—even though the underlying physics remains wholly continuous.
- **Inter-Nucleus Hidden Memories:** Because *any* pair of coupled brain regions (thalamus–cortex, striatum–pallidum, cerebellum–brainstem, spinal cord–limb mechanics) exhibits a distinct impedance mismatch at its anatomical interface, memory spontaneously arises *between* every coupled pair of nuclei, creating a continuum of overlapping retention horizons rather than four isolated boxes.

```mermaid
flowchart LR
    subgraph RIN["Upstream Region (Z_in)"]
        S["Fast Sensory / Peripheral Flow"]
    end

    subgraph GATE1["Gated I/O Port 1 (High-Z Wall / Low-Z Gate)"]
        G1["Reflection Coeff Gamma_in"]
    end

    subgraph MEM["Coupled Dynamical Substrate M (Z_M)"]
        T1["Spawned Thread A (tau ~ 150ms, Sensory)"]
        T2["Spawned Thread B (tau ~ 3s, Working)"]
        T3["Spawned Thread C (tau ~ 30s, Detour Context)"]
        T4["Slow Structural Substrate (tau >> min, Long-Term)"]
        T1 <--> T2
        T2 <--> T3
        T3 <--> T4
    end

    subgraph GATE2["Gated I/O Port 2 (High-Z Wall / Low-Z Gate)"]
        G2["Reflection Coeff Gamma_out"]
    end

    subgraph ROUT["Downstream Region (Z_out)"]
        M["Motor / Covert Action Output"]
    end

    S --> G1
    G1 --> T1
    T1 -. "Internal Wave Reflection (|Gamma| -> 1)" .-> G1
    T3 --> G2
    G2 -. "Impedance-Trapped Retention" .-> T3
    G2 --> M
```

*Figure 1: Impedance-bounded emergent memory. High-impedance boundaries with neuromodulator-gated low-impedance I/O ports trap dynamical activity inside a coupled substrate, allowing flexible PRC-modulated timescale threads to spawn, interact across timescales, and dissolve without fixed memory vaults.*

---

## 5. Architecture: The 4-Timescale Nested Homeostatic Predictive Graph

To translate these principles into an actionable engineering blueprint—one that resolves all five gaps of Section 2 while placing foundation models in their only physically coherent role—we propose a **4-Timescale Nested Homeostatic Predictive Architecture**.

Crucially, the lower three layers (**Layers 0, 1, and 2**) form a complete, self-actuating, continually plastic animal-like core. **Layer 3** (an optional frozen VLM/LBM/JEPA cortex) operates asynchronously on top: if Layer 3 lags by seconds or disconnects completely, the embodied system continues balancing, sensing, avoiding damage, and learning uninterrupted.

```mermaid
flowchart TD
    L3["Layer 3: Frozen VLM / Foundation Cortex (0.5-2 Hz, Async) — Semantic goals and offline sleep consolidation"]
    L1["Layer 1: Homeostatic Neuromodulator Core (Continuous) — Internal drives h(t) to Plastic S / Inv-U / U / W curves to DA, NE, ACh, 5-HT"]
    L2["Layer 2: Online Skill and Habit Memory (5-15 Hz) — 3-Factor Eligibility Traces + Unlabeled Hopfield/Prototype Skill Slots (#01..#N)"]
    L0A["Layer 0a: Appendage 1 / Left Wheel (100+ Hz) — Local Efference-Copy Forward Model"]
    L0B["Layer 0b: Appendage 2 / Right Wheel (100+ Hz) — Local Efference-Copy Forward Model"]
    L0C["Layer 0c: Active Sensor / Eye Turret (100+ Hz) — Local Efference-Copy Forward Model"]
    BODY["Shared Embodied Chassis + Chaotic World Physics"]

    L3 -- "Slow top-down goal bias / wake-on-surprise" --> L2
    L3 -. "Offline replay / sleep priors" .-> L2
    L1 -- "Global neuromodulators (DA, NE, ACh, 5-HT)" --> L2
    L1 -- "Gain / exploration / patience / impedance gating" --> L0A
    L1 --> L0B
    L1 --> L0C
    L2 -- "Latent sensory setpoints g_i (not raw torques)" --> L0A
    L2 --> L0B
    L2 --> L0C
    L0A <--> BODY
    L0B <--> BODY
    L0C <--> BODY
    BODY -- "Prediction error / pain / hunger / novelty" --> L1
```

*Figure 2: The 4-Timescale Nested Homeostatic Predictive System Graph. Co-attached peripheral subsystems (Layer 0) interact directly with physics via local efference-copy forward models; Layer 1 broadcasts nonlinear homeostatic neuromodulators; Layer 2 consolidates unlabeled sensorimotor skills online via three-factor local plasticity; and Layer 3 asynchronously supplies slow semantic biasing and sleep replay.*

---

### 5.1 Layer 0 — Co-Attached Fast Peripheral Loops (100–500 Hz, Continuous)

**The Starfish Principle (Physical Co-Attachment vs. Unconstrained Swarms):**  
A multi-appendage organism is neither a centralized rigid planner nor an unconstrained swarm. Left leg, right leg, eye turret, or opposing fingers operate as semi-autonomous peripheral loops whose degrees of freedom are *physically coupled through a single shared chassis*. They can temporarily disagree, yet mechanical attachment forces their consequences onto one body—providing a free physical communication channel without heavy centralized serialization.

**Self-Supervised Local Efference-Copy Forward Model:**  
Each subsystem $i \in \{1, \dots, K\}$ maintains a compact, continuous-time predictive model (e.g., an LTC cell, small reservoir, or local basis network) predicting its *own* next local sensory/proprioceptive state $s_i$ given its own motor command $u_i$:

$$\hat{s}_i(t + \Delta t) = f_{\theta_i}\!\big(s_i(t),\, u_i(t)\big), \qquad e_i(t) = s_i(t + \Delta t) - \hat{s}_i(t + \Delta t)$$

Parameters $\theta_i$ update continuously online via strictly local prediction-error minimization (zero external reward, zero partner-command oracle):

$$\dot{\theta}_i = \eta_0\, \nabla_{\theta_i} f_{\theta_i}^\top\, \Pi_i\, e_i(t)$$

where $\Pi_i$ is a local precision gate (e.g., orthogonal vestibular gating separating translational from rotational observability). This yields two immediate emergent properties:
1. **Zero-prior body calibration:** Starting from $\theta_i = 0$, each appendage discovers its own kinematic effect on the shared body purely by wiggling and observing proprioceptive shifts.
2. **Instant physical surprise detection:** Unexpected contact, wall collision, mechanical wear, or adversarial conflict with a co-attached appendage immediately spikes $\|e_i(t)\|$, alerting Layer 1 without semantic object detection.

**Setpoint Equilibrium Control (Active Inference):**  
Layer 2 never micromanages raw wheel currents or joint torques. Instead, it transmits a lower-frequency desired *sensory setpoint* $g_i$ across the Layer 2–Layer 0 impedance boundary, and Layer 0 continuously adjusts $u_i$ at 100–500 Hz to drive predicted sensation toward $g_i$:

$$\tau_u \dot{u}_i = -\nabla_{u_i} \Big(\tfrac{1}{2}\,\|f_{\theta_i}(s_i, u_i) - g_i\|_{\Pi_i}^2 + \tfrac{\lambda_u}{2}\|u_i\|^2\Big)$$

Physical compliance, reflexive yield on impact, and disturbance rejection emerge directly from continuous prediction-error equilibrium.

---

### 5.2 Layer 1 — Homeostatic Neuromodulator Core (Continuous + Slow Meta-Plasticity)

Layer 1 tracks a compact vector of essential physiological variables $h(t) \in [0, 1]^D$—such as metabolic deficit (hunger), structural integrity (bump/pain), local epistemic familiarity (boredom), and sustained Layer 0 prediction error (frustration)—evolving autonomously via intrinsic drift and environmental intake.

**Homeostatic Drive-Reduction Reinforcement (Zero Hand-Engineered Shaping):**  
Following Homeostatic Reinforcement Learning (Keramati & Gutkin, 2014), define the organism's instantaneous disequilibrium as a convex distance $D(h_t) = \|h_t - h^*\|_p$ from the viable homeostatic setpoint $h^*$. Intrinsic reward is literally the *reduction* in disequilibrium, $r_{\text{int}}(t) = D(h_t) - D(h_{t+1})$, driving a global broadcast temporal-difference neuromodulator (Dopamine):

$$\delta_t = \big(D(h_t) - D(h_{t+1})\big) + \gamma(m_t)\, V(z_{t+1}) - V(z_t)$$

**Nonlinear Emotion Curves as Low-Dimensional Gain Controllers:**  
Biological motor and sensory activations rarely respond linearly to drive strength; empirical ethology reveals characteristic **S-shaped**, **Inverted-U**, **U-shaped**, and **W-shaped** non-monotonic response surfaces. Layer 1 maps internal states through low-dimensional parametric curves $\phi_\psi(h)$ into four broadcast neuromodulators:

1. **S-Curve (Sigmoid) $\to$ Motor Urgency / Vigor:** Monotonically ramps kinetic persistence as metabolic hunger crosses a viable threshold.
2. **Inverted-U (Yerkes–Dodson) $\to$ ACh (Sensory vs. Habit Precision):** Peaks tracking precision and clean skill recall at moderate arousal, relaxing rigid lock-in when bored or overwhelmed.
3. **U-Curve $\to$ NE (Exploration Temperature & Active Sensor Sweep):** Spikes at *both* extremes—when sensory signal is absent (lost) *and* when frustration/prediction error saturates (trapped)—driving wide active-sensor scans and unlocking rigid behavioral basins.
4. **W-Curve $\to$ 5-HT / Extrinsic-vs.-Epistemic Valence Shift:** Enables **delayed gratification without hardcoded detour rules**. At moderate rising cues, extrinsic approach dominates; when high cue intensity coincides with sustained frustration/habituation (a deceptive local maximum, such as intense food odor bleeding through an impassable wall), the W-curve dips negative—suppressing immediate extrinsic pull while amplifying epistemic curiosity (seeking high forward-model uncertainty in unvisited space) and gating open the Layer 2 impedance boundary to hold a longer-horizon exploration thread—before spiking positively again upon unobstructed terminal acquisition.

**Slow Meta-Plasticity of $\psi$ (Plastic vs. Fixed Curves):**  
Unlike fast Layer 0/2 weights, the curve shape parameters $\psi$ adapt on a **much slower timescale** ($\tau_\psi \gg \tau_{\text{skill}} \gg \tau_{\text{fast}}$) driven by episodic survival and sustained trap stress. Fixed innate curves encode evolutionary priors, but slow plasticity of $\psi$ allows an organism to calibrate *how deep* its W-valley or *how wide* its U-scan must be for the specific deceptive structure of its niche—preventing both premature abandonment (anxiety) and permanent fixation (learned helplessness).

---

### 5.3 Layer 2 — Online Continual Unlabeled Skill & Habit Memory (5–15 Hz)

Layer 2 runs at rhythmic behavioral cadence (~5–15 Hz) over a compact **latent sensorimotor state** $z_t$ (constructed strictly from Layer 0 predictions, active sensor rays/polarizers, and proprioceptive history—never natural-language tokens).

**Three-Factor Local Eligibility-Trace Plasticity:**  
Every co-attached subsystem updates its policy and value parameters online at $O(1)$ compute per synapse with zero global backpropagation through time (Bellec et al., 2020; Maass, 2019):

$$e_{jk}(t + \Delta t) = \gamma\lambda\, e_{jk}(t) + \text{pre}_j(t)\,\text{post}_k(t), \qquad \Delta W_{jk}(t) = \eta(\text{ACh}_t)\,\delta_t\, e_{jk}(t)$$

Local synaptic eligibility traces $e_{jk}$ bridge multi-second temporal delays automatically at every connection until the broadcast neuromodulator $\delta_t$ arrives to confirm or suppress recent sensorimotor activity.

**Unlabeled Organic Skill Bank & Slow Consolidation:**  
To overcome catastrophic forgetting without an offline replay cluster, Layer 2 implements a Complementary Learning System pairing fast associative plasticity with slow synaptic stiffening:
- **Zero Semantic Names:** Skills are **unlabeled** sensorimotor prototypes indexed strictly by integer IDs (`#01, #02, ..., #N`) and keyed by latent sensory similarity $\cos(z_t, \hat{z}_k)$. Each slot stores a coordinated multi-appendage setpoint chord and its expected homeostatic utility.
- **Non-0-Shot Consolidation:** A newly discovered behavioral chord enters Short-Term Memory with low synaptic stiffness and decays if unrewarded. Only across **repeated practice encounters** yielding consistent positive $\delta_t$ does its consolidation strength cross the Long-Term Memory threshold—progressively lowering its local learning rate (analogous to Benna–Fusi cascade synapses) while increasing the impedance barrier protecting it from fast interference.

---

### 5.4 Layer 3 — Asynchronous Frozen Foundation Cortex (0.5–2 Hz, Optional)

In this architecture, frontier foundation models (VLMs, pretrained JEPA/PMAX encoders, or LBM motor priors) are **demoted from real-time controller to asynchronous executive advisor**:
- **Wake-on-Surprise Execution:** Layer 3 can remain dormant during routine navigation, waking at 0.5–2 Hz only when Layer 1 broadcasts a sustained Norepinephrine (NE) surprise spike indicating that habitual Layer 2 skills are failing.
- **Top-Down Covert Biasing (Not Torque Control):** Layer 3 emits slow latent goal biases or shifts Layer 1's homeostatic weights (e.g., elevating epistemic curiosity toward doorway-like visual affordances) and can top-down actuate Layer 2's sensory representation to test covert action plans offline.
- **Offline "Sleep" Consolidation:** During idle/recharge intervals, Layer 3 can replay salient high-surprise episodes harvested from Layer 2's fast buffer to compress recurring sensorimotor manifolds into cleaner latent features—mirroring hippocampal-neocortical sharp-wave ripple consolidation (Buzsáki, 2019).

---

## 6. Positioning Within the Counter-Mainstream Research Landscape

The thesis that frozen offline scaling is insufficient for embodied agency is shared by a growing coalition of neuroscientists, cyberneticists, and reinforcement-learning pioneers. Table 2 maps how our 4-layer impedance-bounded framework builds on—and distinguishes itself from—eight key programs:

| Research Program / Thinkers | Core Contribution | Primary Overlap With Our Architecture | Distinct Gap Addressed Here |
| :--- | :--- | :--- | :--- |
| **Richard Sutton & Khurram Javed** (*The Alberta Plan* / OaK Lab, 2022–2026) | Continual runtime learning in a "Big World"; unnamed *Options* + General Value Functions (GVFs) | Rejects frozen models; emphasizes unnamed skills & lifelong online learning | Adds physical co-attachment (Layer 0), impedance-bounded continuous-time memory, and nonlinear homeostatic S/U/W gain control |
| **Jeff Hawkins & Thousand Brains Project** (*Monty*, 2025–2026) | Modular sensorimotor learning units moving narrow sensors over 3D reference frames; local Hebbian binding & voting | Independent co-attached sensorimotor learners; active sensing; continual local updates | Extends beyond object/pose inference into metabolic homeostasis, delayed-gratification regime switching, and dynamic timescale threading |
| **Paul Cisek** (*Affordance Competition*, 2007) & **György Buzsáki** (*Brain from Inside Out*, 2019) | Parallel competing sensorimotor affordances; cognition/planning as covert internalized action | Provides the biological backbone for behavior-first survival and actuated sensory cortex | Translates neurophysiological principles into an explicit 4-timescale engineering system graph |
| **Karl Friston / VERSES** (*Active Inference*) | Unifies perception, action, and curiosity via variational free-energy minimization | Layer 0 setpoint equilibrium control & epistemic curiosity under uncertainty | Replaces heavy generative-model inference with lightweight local efference copy + explicit plastic nonlinear S/U/W curves |
| **Wolfgang Maass** (*e-prop*, 2020) & Neuromorphic Hardware | Local three-factor eligibility-trace learning without global BPTT | Direct mathematical engine for Layer 2 online continual plasticity | Embeds three-factor learning inside a multi-timescale homeostatic and impedance-bounded loop |
| **Ramin Hasani & Daniela Rus** (*LTCs / Liquid AI*) & **Reservoir Computing** (Jaeger, Nakajima) | Continuous-time adaptive time constants ($\tau(x)$) & physical dynamical substrates | Grounds dynamic timescale threading and physical substrate computation | Couples adaptive-$\tau$ loops with boundary impedance memory theory and homeostatic meta-plasticity |
| **Michael Levin** (*Multiscale Competency*) | Co-attached semi-autonomous cellular/anatomical agents bound into shared homeostatic goals | Directly informs the starfish principle of physically constrained multi-subsystem control | Instantiates multiscale competency in concrete sensorimotor robotics & continual skill consolidation |
| **Yann LeCun** (*JEPA*) & **Jürgen Schmidhuber** (*PMAX* 1992 / Artificial Curiosity) | Non-generative latent predictability maximization; compression-progress curiosity | Useful as a noise-discarding sensory encoder (Layer 3/front-end) and curiosity signal | Rejects passive world-model MPC as primary control in favor of behavior-first homeostatic loops |

---

## 7. Open Engineering Bottlenecks & Falsifiable Evaluation Protocol

Intellectual honesty requires stating clearly where this architecture remains **unsolved**—even after assembling every component above without behavioral `if/else` cheats:

### 7.1 Three Genuine Open Bottlenecks
1. **The Multi-Timescale Credit Horizon & the "Noisy-TV" Curiosity Trap:**  
   Local eligibility traces ($\gamma\lambda$) bridge 2–5 seconds reliably. Escaping a 15–20 second deceptive trap (such as walking far away from intense scent across an impassable divider wall) demands that epistemic curiosity carry the organism through the negative-reward valley. Yet raw forward-model prediction error is vulnerable to the classic *noisy-TV problem*: getting addicted to irreducibly stochastic stimuli rather than learnable structure. Combining Schmidhuber's *learning progress* (rate of error *reduction*) with spatial/state habituation and W-curve gating is a promising route, but tuning it without fragile hyperparameters remains open.
2. **Stability Theory for Coupled Continually Plastic Loops:**  
   Individual reservoirs, LTCs, and e-prop modules are well understood in isolation. When Layers 0, 1, and 2 adapt *simultaneously* in closed loop with physics, loop gains can drift across bifurcations into limit cycles ("donut spinning"), dead fixed points, or runaway curve drift ("learned helplessness"). Developing Lyapunov-like viability bounds and homeostatic synaptic scaling laws for *coupled plastic graphs*—essentially control theory for learning dynamical systems—is the central mathematical frontier.
3. **Continual Online High-Dimensional Vision Without Collapse:**  
   Layers 0–2 operate cleanly on polarized, low-to-medium-dimensional sensor streams (rays, tactile arrays, whiskers, olfactory gradients, proprioception, or frozen pretrained visual encoders). Learning deep pixel-to-latent representations *purely online* from a single correlated sensory stream without representational drift remains an open challenge, strongly motivating our hybrid Layer 3 design in the near term.

### 7.2 Falsifiable Benchmarks & Anti-Cheat Guardrails
To prevent the "Clever Hans" simulation trap—where clever wrapper code masks an unintelligent substrate—any empirical test of this architecture must obey **four strict guardrails** and prioritize **perturbation viability** over static optimality:

```mermaid
flowchart LR
    A["Candidate System Graph (Layers 0-2)"] --> B["Gate 1: Static Zero-Oracle and Nameless-Skill Leak Guard"]
    B --> C["Gate 2: Zero-Behavioral-Wrapper Audit (No hardcoded chemotaxis/detour rules)"]
    C --> D["Gate 3: Perturbation-Viability Suite (Wall Trap, Polarity Flip, Sensor Dropout)"]
    D --> E["Gate 4: Controlled A/B Ablations (Plastic vs Fixed Curves, Linear vs S/U/W, Textbook vs Unstructured)"]
    E --> F["Publishable Result: Honest Survival Curves + Failure Mode Audit"]
```

*Figure 3: Anti-cheat falsification pipeline. Every candidate system graph must clear static oracle/wrapper audits before being evaluated on perturbation survival and controlled A/B ablations.*

1. **Gate 1 — Zero-Oracle & Nameless-Skill Static Guard:** Automated static analysis of all agent code verifying zero access to ground-truth target coordinates, wall geometry, stage metadata, pre-wired differential-drive signs, or hardcoded linguistic skill labels.
2. **Gate 2 — Zero-Behavioral-Wrapper Audit:** Explicit separation between *homeostatic/architectural equations* (Layers 0–2) and *hand-coded behavioral policies* (e.g., scripted bump-back-off or detour state machines). Any residual innate reflex scaffold must be explicitly ablated down to 0% to measure what genuinely emerges from local plasticity alone.
3. **Gate 3 — Perturbation-Viability Benchmarks (Robustness Over Optimality):**
   - *Deceptive Local-Maximum Trap (Delayed Gratification):* Intense proximal cue bleeding across a thin physical barrier, requiring sustained motion *away* from the gradient to loop around.
   - *Mid-Episode Actuator Polarity Reversal / Limb Damage:* Suddenly inverting or attenuating one appendage's motor gain mid-run to test whether Layer 0's local efference-copy model detects the surprise spike and recalibrates online without retraining offline.
   - *Cyclic Resource Depletion:* Repeatedly exhausting and shifting energy sources to verify whether Layer 2 + impedance-bounded memory retains prior viable basins instead of overwriting them.
4. **Gate 4 — Controlled Plasticity A/B Tests:** Comparing **Plastic vs. Frozen** nonlinear emotion curves initialized from identical baselines, **Nonlinear (S/Inv-U/U/W) vs. Linear** drives, and **Progressive Ecological Curricula vs. Unstructured Immersion** across multi-seed runs.

### 7.3 Physical Realization Path: Continuous-Time Analog & Neuromorphic Substrates
A decisive practical advantage of eliminating global backpropagation and $O(N^2)$ offline weight updates is direct translatability to **physical analog and mixed-signal circuitry**. Layer 0's fast differential loops map naturally onto continuous-time subthreshold CMOS / op-amp integrator stages; Layer 1's scalar homeostatic curves map onto low-power nonlinear transconductance rails modulating global circuit bias currents; and Section 4's impedance-bounded memory hierarchy maps directly onto **high-impedance dielectric/RC boundaries with MOSFET-gated low-impedance I/O ports** and $O(N)$ slow capacitive or floating-gate bias integrators. Moving from digital ODE simulation to a physical benchtop analog construct provides the ultimate anti-cheat test: nature enforces real friction, thermal noise, component mismatch, and zero hidden digital wrappers.

---

## 8. Conclusion

The remarkable fluency of live multimodal models and offline-trained robotic behavior models has obscured a deeper truth: **scaling frozen inference does not converge to living agency.** Animals survive in chaotic, unmodeled niches not because they simulate every pixel of reality, but because their physically co-attached subsystems learn their own bodies online through active efference copy, negotiate competing affordances through slowly plastic nonlinear homeostatic drives, and dynamically allocate multi-timescale memory across impedance-bounded dynamical substrates.

Most of the individual conceptual building blocks already exist across cybernetics, neuroscience, continual RL, and dynamical systems. What remains—and what defines the most urgent frontier in embodied AI—is assembling, stabilizing, and honestly falsifying the **coupled plastic system graph** that lets robustness emerge from physics rather than from hidden engineering wrappers.

---

## References

- Ashby, W. R. (1952). *Design for a Brain: The Origin of Adaptive Behaviour*. Chapman & Hall.
- Bach-y-Rita, P. (1972). *Brain Mechanisms in Sensory Substitution*. Academic Press.
- Bellec, G., Scherr, F., Subramoney, A., Hajek, E., Salaj, D., Legenstein, R., & Maass, W. (2020). A solution to the learning dilemma for recurrent networks of spiking neurons (*e-prop*). *Nature Communications*, 11, 3625.
- Benna, M. K., & Fusi, S. (2016). Computational principles of synaptic memory consolidation. *Nature Neuroscience*, 19(12), 1697–1706.
- Brooks, R. A. (1991). Intelligence without representation. *Artificial Intelligence*, 47(1–3), 139–159.
- Buzsáki, G. (2019). *The Brain from Inside Out*. Oxford University Press.
- Cisek, P. (2007). Cortical mechanisms of action selection: the affordance competition hypothesis. *Philosophical Transactions of the Royal Society B*, 362(1485), 1585–1599.
- Friston, K. (2010). The free-energy principle: a unified brain theory? *Nature Reviews Neuroscience*, 11(2), 127–138.
- Gibson, J. J. (1979). *The Ecological Approach to Visual Perception*. Houghton Mifflin.
- Hasani, R., Lechner, M., Amini, A., Rus, D., & Grosu, R. (2021). Liquid Time-Constant Networks. *Proceedings of the AAAI Conference on Artificial Intelligence*, 35(9), 7657–7666.
- Hawkins, J., Leadholm, N., & Clay, V. (2025/2026). Sensorimotor Intelligence for Rapid, Robust Learning and Inference (*Monty* / Thousand-Brains Systems). *arXiv:2507.04494* / *Neural Computation*, 38(6), 845.
- Held, R., & Hein, A. (1963). Movement-produced stimulation in the development of visually guided behavior. *Journal of Comparative and Physiological Psychology*, 56(5), 872–876.
- Javed, K., & Sutton, R. S. (2024). The Big World Hypothesis and its Ramifications for Artificial Intelligence. *Finding the Frame Workshop (RLC)*.
- Keramati, M., & Gutkin, B. (2014). Homeostatic reinforcement learning for integrating reward collection and physiological stability. *eLife*, 3, e04811.
- LeCun, Y. (2022). A Path Towards Autonomous Machine Intelligence. *OpenReview*.
- Levin, M. (2022). Technological Approach to Mind Everywhere: An Experimentally-Grounded Framework for Understanding Diverse Bodies and Minds. *Frontiers in Systems Neuroscience*, 16, 768201.
- Schmidhuber, J. (1990). An on-line algorithm for dynamic reinforcement learning and planning in reactive environments. *IJCNN*.
- Schmidhuber, J., & Prelinger, D. (1993/1992). Discovering predictable classifications (*PMAX*). *Neural Computation*, 5(4), 625–635.
- Sutton, R. S., Bowling, M., & Pilarski, P. M. (2022). The Alberta Plan for AI Research (*OaK*). *arXiv:2208.11173*.
- Toyota Research Institute (TRI) LBM Team (2025). A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation. *arXiv:2507.05331*.
- Turrigiano, G. G. (2008). The self-tuning neuron: synaptic scaling of excitatory synapses. *Cell*, 135(3), 422–435.
- Varela, F. J., Thompson, E., & Rosch, E. (1991). *The Embodied Mind: Cognitive Science and Human Experience*. MIT Press.
- Yerkes, R. M., & Dodson, J. D. (1908). The relation of strength of stimulus to rapidity of habit-formation. *Journal of Comparative Neurology and Psychology*, 18(5), 459–482.
