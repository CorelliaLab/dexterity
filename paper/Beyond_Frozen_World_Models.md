# Beyond Frozen World Models: Physical Substrates, Impedance-Bounded Memory, and Multi-Timescale Homeostatic Agency

> **Position & Architecture Paper — Working Draft v2.0**  
> **Note on Epistemic Hygiene:** This draft explicitly separates **(i) established literature** (cited with verifiable venues/DOIs/arXiv IDs), **(ii) architectural proposals** (concrete design choices for the 4-timescale system graph), and **(iii) open physical hypotheses** (conjectures requiring direct empirical or hardware falsification).

---

## Abstract

Contemporary embodied AI is dominated by foundation models trained offline and deployed with frozen parameters—spanning live Vision-Language Models (VLMs), Vision-Language-Action policies (VLAs), Large Behavior Models (LBMs), and latent world models (JEPA / PMAX). While these systems excel at semantic narration and interpolating static demonstration manifolds, they remain structurally distinct from biological organisms along five axes: they lack continuous runtime plasticity, cannot execute nested sub-10 ms closed-loop physical control, rely on passive observation rather than active efference copy, possess no intrinsic homeostatic stakes, and depend on global offline backpropagation rather than local low-power learning.

We argue that bridging this divide does not require building an omniscient predictive world simulator, because real ecological niches are vastly higher-dimensional and more chaotic than any bounded agent can predict. Survival is instead **behavior-first** and **viability-driven** rather than globally optimal: sensors act as ecological polarizers, behaviors emerge at the intersection of body morphology and niche dynamics, and planning itself is best understood as a covert, internalized behavior that can top-down actuate sensory circuits without committing external motor torque.

Drawing on **Physical Reservoir Computing (PRC)**, continuous-time neural dynamics (such as Liquid Time-Constant networks), and cybernetic homeostasis, we propose a physical reinterpretation of memory: rather than discrete storage vaults (sensory, working, short-term, long-term), multi-timescale memory emerges across a coupled physical substrate through **flexible timescale allocation**—transient dynamical modes recruited like dynamically spawned compute threads and released when no longer needed—whose effective retention and capacity are shaped by **impedance mismatches** at the boundaries bookending each dynamical region. We unify these ideas in a **4-Timescale Nested Homeostatic Predictive Architecture** that places co-attached PRC/continuous-time peripheral loops, slowly plastic nonlinear emotion curves (S, Inverted-U, U, W), and local three-factor unlabeled skill memory beneath an optional, asynchronous foundation cortex. Finally, we map the surrounding counter-mainstream literature, highlight three genuine unsolved bottlenecks, and define a strict zero-wrapper falsification protocol focused on perturbation survival rather than static optimality.

---

## 1. Introduction: The Frozen-Weight Mirage in Embodied AI

Live multimodal models (such as Project Astra, Gemini Live, and GPT-4o Realtime) alongside robotic foundation policies—Vision-Language-Action models (VLAs such as RT-2, OpenVLA, and $\pi_0$) and Large Behavior Models (LBMs, scaling Diffusion Policy to whole-body humanoid demonstrations)—have made real-time embodied intelligence appear imminent. Yet when these systems leave their offline training manifold, a stark gap separates them from even a mouse, a jumping spider, or a honeybee.

When friction changes, an actuator degrades, an obstacle blocks a habitual route, or a strong local scent pulls toward an impassable wall, animals do not freeze or replay their nearest recorded demonstration. They hesitate, accumulate frustration, shift sensory attention, abandon failing habits, recalibrate their own body dynamics online, and persist until physiological viability is restored.

Two assumptions in mainstream embodied AI drive this divergence:

1. **The Static-Deployment Assumption:** Almost all frontier systems draw a hard boundary between *offline training* (massive datasets, global backpropagation) and *online deployment* (frozen weights). Whatever adapts during interaction resides in a transient context window rather than remodeling the underlying substrate.
2. **The Optimization & Simulation Illusion:** Both imitation policies (VLAs/LBMs) and world-model planners (JEPA/MPC) equate competence with *optimizing* trajectories inside an accurate global model. In stationary benchmarks—and in simulations where engineers inadvertently smuggle human physics priors into control wrappers—optimization appears decisive. In chaotic physical worlds, sharp optima are brittle; biological intelligence is built for **robustness (viability under uncertainty)**, not mathematical optimality.

### Paper Contributions
1. **Five Structural Gaps (Section 2):** A concrete breakdown of why live VLMs, VLAs, LBMs, and JEPA/PMAX still differ fundamentally from living agency.
2. **Behavior-First Survival & Covert Action (Section 3):** Why sensors act as ecological polarizers, why robustness beats brittle optimization, and how planning can be framed as covert blind behavior actuating sensory representations.
3. **PRC-Grounded Impedance-Bounded Memory (Section 4):** A physical-substrate hypothesis replacing discrete "memory boxes" with flexible timescale allocation and impedance-mismatch boundaries informed by Physical Reservoir Computing (PRC).
4. **The 4-Timescale Nested Homeostatic Architecture (Section 5):** A concrete multi-rate system graph integrating co-attached local forward models, slowly plastic nonlinear homeostatic curves, local three-factor unlabeled skills, and an optional asynchronous foundation cortex.
5. **Literature Map, Open Bottlenecks & Falsification Protocol (Sections 6–7):** Positioning against active non-mainstream programs, an honest accounting of three unsolved failure modes, and a zero-wrapper perturbation benchmark protocol.

---

## 2. Five Structural Gaps Between Live Foundation Models and Living Agency

Even when paired with streaming video encoders or high-frequency action heads, contemporary foundation architectures diverge from living organisms across five structural dimensions:

1. **Frozen Synapses vs. Continuous Runtime Plasticity:**  
   During live interaction, a deployed VLM, VLA, or LBM alters zero weights. In-context memory lives solely in ephemeral activation state (KV-caches) that degrades and vanishes. Living nervous systems have no separation between training and inference: plasticity operates continuously across timescales while acting.
2. **1 Hz Discrete Tokens vs. 100–1000 Hz Nested Closed-Loop Control:**  
   Live multimodal models operate at ~1–5 Hz with hundreds of milliseconds of latency, emitting discrete language or discretized action tokens. Biological bodies run nested continuous feedback loops spanning spinal contact reflexes (hundreds of Hz), vestibular/cerebellar stabilization (~50–100 Hz), rhythmic action selection (~5–15 Hz), and slower goal modulation. Driving physical dynamics through an autoregressive token stream is structurally akin to riding a bicycle by texting instructions to one's legs.
3. **Passive Observation vs. Active Causal Grounding (*Efference Copy*):**  
   Foundation VLMs and video models learn overwhelmingly from *passive* observation. They recognize semantic categories cleanly without learning how self-generated forces transform sensory streams. Classic sensorimotor experiments (Held & Hein, 1963; Bach-y-Rita, 1972) demonstrate that active motor-sensory coupling is essential for grounded perception: motor commands broadcast an *efference copy* predicting the resulting sensory shift, grounding objects in the physical consequences of interacting with them.
4. **Reactive Prompting vs. Autopoietic Homeostasis:**  
   Without an external prompt or task command, a foundation model sits inert. Animals are *homeostatic and self-actuating*: internal physiological variables drift continuously out of viable bounds, creating intrinsic drives (hunger, pain, boredom, frustration) that force exploration and persistence without external instruction.
5. **Global Offline Backpropagation vs. Local Low-Power Learning:**  
   Small mammals run vision, olfaction, active touch, navigation, and lifelong adaptation on sub-watt power budgets using local synaptic updates gated by low-dimensional broadcast neuromodulators, rather than global backpropagation over static cloud datasets.

### Positioning VLM, VLA, LBM, and JEPA / PMAX

Recent robotics work has expanded beyond VLMs to **VLAs** (RT-2, OpenVLA, $\pi_0$), **LBMs** (Large Behavior Models pioneered by Toyota Research Institute and Boston Dynamics via scaled Diffusion Policy; TRI LBM Team, 2025), and non-generative latent world models (**JEPA**, LeCun, 2022—whose core latent predictability principle traces back to Schmidhuber & Prelinger's 1992/1993 **Predictability Maximization, PMAX**). Table 1 maps what each solves and what remains missing:

| Paradigm | Core Mechanism | Runtime Weight Plasticity | Control Cadence | Active Causal Grounding | Intrinsic Homeostasis | Key Limitation in Chaotic Worlds |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Live VLM** (Astra, Gemini Live) | Autoregressive multimodal attention | None (KV-cache only) | ~1–5 Hz | Passive video/text | None (prompted) | High latency; ungrounded semantics; no lasting learning |
| **VLA / LBM** ($\pi_0$, TRI LBM) | Pretrained vision/language + diffusion/flow action chunks | Frozen at deployment | ~10–50 Hz | Offline teleop demos | None (task prompt) | Brittle off-manifold; replays nearest training behavior when stuck |
| **JEPA / PMAX** (Schmidhuber '92; LeCun '22) | Latent-to-latent predictability maximization + MPC | Frozen encoder/predictor | Planning-limited | Mostly passive video | External cost only | Long-horizon rollout error in chaotic environments |
| **Biological Organism** | Nested plastic sensorimotor loops + homeostasis | Continuous, multi-scale | Nested 10–1000 Hz | Efference copy from birth | Autopoietic drives | Bounded rationality; no formal safety guarantees |
| **Proposed 4-Layer Architecture** | Co-attached PRC/fast loops + plastic S/U/W core + 3-factor skills + async cortex | Online in Layers 0–2 | 100–500 Hz / 5–15 Hz / 0.5–2 Hz | Local efference copy per appendage | Homeostatic disequilibrium & curiosity | Open gaps: long credit horizon, coupled-loop stability, high-D online vision |

> [!NOTE]
> **Repositioning rather than discarding foundation models:** In Section 5.4, we show how an LBM can act as an *initial motor prior* (if fast local plasticity remains active underneath) and how a JEPA/PMAX encoder can act as a *noise-filtering sensory front-end*—without asking either to serve as a real-time closed-loop controller or omniscient planner.

---

## 3. Behavior-First Survival in Chaotic Niches

### 3.1 Against Omniscient World Prediction
World-model planning architectures assume an agent can roll out abstract future states accurately enough to optimize long-horizon action plans. In real ecosystems, this runs directly into what Sutton and Javed call the **Big World Hypothesis** (Javed & Sutton, 2024): any bounded agent inhabits a world vastly more complex and chaotic than its internal model can represent.

Under contact uncertainty, turbulent odor plumes, mechanical wear, and non-stationary obstacles, forward prediction degrades rapidly. In our view, a mouse does not survive because it maintains a complete internal simulation locating hidden cheese; it survives because **its closed-loop behavioral repertoire reliably leads it to the cheese**. Intelligence resides in flexible, feedback-stabilized behaviors that exploit ongoing physical interaction rather than trying to forecast every trajectory in advance.

### 3.2 Sensors as Ecological Polarizers and Niche-Carved Behaviors
A frequent objection to low-power local learning is that raw high-dimensional vision (e.g., dense RGB video) overwhelms local plasticity rules. Yet animals are themselves severely sensor-limited relative to their ecosystems:

- **Sensors act as polarizers:** Biological sense organs—narrow visual fields, directional whiskers, chemical gradients, vestibular canals—physically project an overwhelmingly high-dimensional environment onto a narrow, task-relevant subspace. Everything outside that bandpass is simply missed, and missing irrelevant dimensions makes closed-loop survival tractable.
- **Behaviors are part of the niche:** Following Gibson's *affordances* (1979), Brooks' subsumption critique (1991), Varela et al.'s *enactivism* (1991), and Cisek's *Affordance Competition Hypothesis* (2007), behaviors are not isolated software plans executed *on* an external world. They are carved at the intersection of body morphology and ecological dynamics: multiple candidate sensorimotor actions are excited in parallel by current sensory affordances and compete continuously under homeostatic bias.

### 3.3 Robustness (Viability) Over Brittle Optimality
Mainstream AI benchmarks almost exclusively measure **optimality** on static objectives (lowest prediction error, shortest path, highest fixed-task score). Optimization over static datasets systematically discovers narrow, brittle solutions that collapse under unmodeled perturbation.

Biological organisms prioritize **viability (robustness under uncertainty)**—keeping essential internal variables inside survivable bounds when the environment shifts unexpectedly (Ashby, 1952; Varela et al., 1991). Two practical consequences follow:
1. **Static optimality benchmarks penalize continual online learners**, whose defining strength is not Day-1 efficiency on a fixed task, but Day-30 resilience when sensors drift, limbs weaken, or familiar cues turn deceptive.
2. **Formal safety guarantees may not exist in genuinely adaptive agency.** Living organisms have no mathematical proof against fatal error; they rely instead on layered pain reflexes, homeostatic ceilings, and rapid online recovery.

### 3.4 Planning as Covert Blind Behavior and Actuated Sensory Cortex
If behavior-first closed loops handle immediate interaction, what is **planning**? Rather than introducing a separate symbolic theorem prover, we adopt the inside-out perspective developed in systems neuroscience (Buzsáki, 2019): planning is an **internalized ("covert") behavior**—the same sensorimotor and navigational sequence machinery running offline while overt external motor execution is gated off.

In this framing, planning remains a sophisticated *blind behavior* whose outputs are internal state perturbations rather than muscle torques. This raises a compelling architectural principle: **sensory cortex itself can be actuated top-down.** Rather than treating perception as a strictly one-way feedforward encoder (pixels $\to$ latent), higher action circuits can inject covert motor commands back into sensory representations—using the sensory substrate as an internal testbed to probe candidate affordances before committing the physical body.

---

## 4. PRC-Grounded Impedance-Bounded Memory & Dynamic Timescale Allocation

*(Status: **Working Physical Hypothesis** motivated by Physical Reservoir Computing, black-box system identification, and continuous-time substrates.)*

Classical cognitive science and AI divide memory into four discrete engineering vaults: *sensory buffers*, *working memory*, *short-term episodic memory*, and *long-term memory*. We hypothesize instead that these four categories—along with numerous intermediate memories spanning subcortical nuclei and peripheral loops that standard behavioral tests rarely isolate—are **emergent regimes of a continuous multi-timescale physical substrate**.

### 4.1 Lessons from Physical Reservoir Computing (PRC)
In **Physical Reservoir Computing (PRC)**, the intrinsic nonlinear dynamics of a physical body or material—a compliant silicone arm, a fluidic basin, a photonic delay loop, or an analog electronic network—act directly as a high-dimensional temporal computing medium without training internal recurrent weights (Nakajima et al., 2015; Tanaka et al., 2019).

Work on **black-box system identification of PRCs** highlights two foundational realities that directly motivate our architecture:
1. **Rich Multi-Timescale Transients Come for Free—Up to a Limit:** Any spatially extended or heterogeneous physical substrate naturally possesses a spectrum of relaxation modes $\{\tau_1, \tau_2, \dots, \tau_M\}$ arising from local compliance, capacitance, thermal diffusion, or mechanical inertia. However, a passive, homogeneous PRC obeys the **fading memory property**: perturbations decay monotonically, leaving no persistent slow substrate on which to anchor long-horizon memory or autonomous regime switching.
2. **Memory Requires a Very Slow-Moving Substrate Coupled to Fast Dynamics:** Building durable memory in physical media requires coupling fast sensorimotor PRCs to genuinely slow physical degrees of freedom (slow capacitive/ionic states, structural excitability, or slowly adapting readouts) rather than expecting a single fast fading-memory reservoir to hold state indefinitely.

### 4.2 Dynamic Timescale Allocation as Spawned Compute Threads
*(Architectural Conjecture)*  
In continuous-time adaptive substrates—such as Liquid Time-Constant (LTC) networks (Hasani et al., 2021), where each unit's effective time constant $\tau_{\text{eff}}(t)$ varies dynamically with input drive:

$$\dot{x}_i(t) = -\left[\frac{1}{\tau_{0,i}} + f_i\big(\mathbf{x}(t), \mathbf{u}(t), \mathbf{m}(t)\big)\right] x_i(t) + f_i\big(\mathbf{x}(t), \mathbf{u}(t), \mathbf{m}(t)\big)\, A_i$$

—timescale is no longer a hardcoded constant. Under neuromodulatory gain $\mathbf{m}(t)$ and input-driven coupling, a continuous physical substrate can **flexibly allocate timescales on demand**:
- When an ecological event demands holding transient state (e.g., keeping a hidden passage active for 3 seconds or sustaining an exploratory detour for 15 seconds), local coupling recruits a subset of dynamical modes into a slower coherent trajectory—functioning like a **dynamically spawned execution thread in a CPU** sized specifically to the temporal needs of the computation.
- Once the interaction resolves, those slow modes relax and **dissolve**, immediately freeing the physical substrate to reallocate its dynamical degrees of freedom to new fast sensorimotor demands.

### 4.3 Memory Capacity from Physical Boundary Impedance Mismatch
*(Architectural Conjecture)*  
If a physical reservoir is embedded inside a larger embodied system, what prevents transient information from immediately leaking away into neighboring regions?

Consider a physical memory region $\mathcal{M}$ (electronic, mechanical, fluidic, or neural) with characteristic dynamical impedance $Z_{\mathcal{M}}$, bookended by upstream and downstream interface regions with impedances $Z_{\text{in}}$ and $Z_{\text{out}}$. From standard wave and transmission-line physics, the reflection amplitude at an interface between media of impedance $Z_0$ and $Z_L$ is governed by the mismatch:

$$\Gamma = \frac{Z_L - Z_0}{Z_L + Z_0}$$

We hypothesize that **boundary impedance mismatch is a primary physical determinant of emergent memory capacity** in coupled PRCs and biological nervous systems:
1. **Trapping Energy & State Without Digital Flip-Flops:** When a region $\mathcal{M}$ is bookended by high-impedance boundaries ($|\Gamma| \to 1$) with neuromodulator-gated low-impedance I/O ports ($|\Gamma| \to 0$ when open)—analogous to a biophysical RC cell membrane—dynamical transients reflect and reverberate inside $\mathcal{M}$ rather than dissipating instantly into adjacent subsystems.
2. **Capacity Shaped by the Bookending Regions:** The effective retention horizon and usable memory capacity of a subsystem are therefore **not purely internal properties** of $\mathcal{M}$ alone; they depend specifically on the impedance contrast between $\mathcal{M}$ and the regions that bookend it.
3. **Hidden Inter-Region Memories:** Because *every* anatomical interface between distinct physical or neural substrates (e.g., limb mechanics $\leftrightarrow$ spinal cord, thalamus $\leftrightarrow$ cortex, striatum $\leftrightarrow$ pallidum) presents a different impedance mismatch, emergent memories arise continuously *between* coupled regions—not merely inside four named cognitive boxes.
4. **Macroscopic Discreteness from Continuous Physics:** Sharp impedance discontinuities steepen continuous waveforms at boundaries, offering a physical hypothesis for why continuous subsymbolic reservoir states can appear externally as discrete "chunks," "skills," or "symbols."

```mermaid
flowchart LR
    subgraph RIN["Upstream Physical Region (Impedance Z_in)"]
        S["Fast Polarized Sensory Stream"]
    end

    subgraph GATE1["Boundary 1 (High-Z Wall / Gated Low-Z Port)"]
        G1["Impedance Mismatch Gamma_in"]
    end

    subgraph MEM["Physical Reservoir Substrate M (Impedance Z_M)"]
        T1["Fast PRC Mode (tau ~ 50-200ms)"]
        T2["Recruited Working Thread (tau ~ 1-5s)"]
        T3["Sustained Detour Thread (tau ~ 10-30s)"]
        T4["Very Slow Substrate (tau >> min, Long-Term)"]
        T1 <--> T2
        T2 <--> T3
        T3 <--> T4
    end

    subgraph GATE2["Boundary 2 (High-Z Wall / Gated Low-Z Port)"]
        G2["Impedance Mismatch Gamma_out"]
    end

    subgraph ROUT["Downstream Region (Impedance Z_out)"]
        M["Motor / Covert Action Output"]
    end

    S --> G1
    G1 --> T1
    T1 -. "Boundary Reflection (State Trapping)" .-> G1
    T3 --> G2
    G2 -. "Impedance-Bounded Retention" .-> T3
    G2 --> M
```

*Figure 1: Conceptual diagram of PRC-grounded, impedance-bounded emergent memory. Physical impedance mismatches at bookending boundaries trap transient modes inside a coupled dynamical substrate, while input/neuromodulator-dependent time constants dynamically recruit and release computational timescales.*

---

## 5. Architecture: The 4-Timescale Nested Homeostatic Predictive Graph

To assemble these principles into a concrete system graph—one that addresses all five gaps of Section 2 without smuggling behavioral `if/else` rules into a digital wrapper—we propose a **4-Timescale Nested Homeostatic Predictive Architecture**.

Layers **0, 1, and 2** form a self-contained, continually plastic, self-actuating core capable of surviving and adapting completely offline. **Layer 3** (an optional frozen VLM, JEPA/PMAX encoder, or LBM prior) runs asynchronously above it: if Layer 3 lags by seconds or disconnects entirely, Layers 0–2 continue operating uninterrupted.

```mermaid
flowchart TD
    L3["Layer 3: Frozen VLM Cortex (0.5-2 Hz, Async) — Semantic goals and offline sleep consolidation"]
    L1["Layer 1: Homeostatic Neuromodulator Core (Continuous) — Internal drives h(t) to Plastic S / Inv-U / U / W curves to DA, NE, ACh, 5-HT"]
    L2["Layer 2: Online Skill and Habit Memory (5-15 Hz) — 3-Factor Eligibility Traces + Unlabeled Hopfield/Prototype Skill Slots (#01..#N)"]
    L0A["Layer 0a: Left Wheel / Appendage 1 (100+ Hz) — Local Efference-Copy Forward Model"]
    L0B["Layer 0b: Right Wheel / Appendage 2 (100+ Hz) — Local Efference-Copy Forward Model"]
    L0C["Layer 0c: Eye Turret / Active Sensor (100+ Hz) — Local Efference-Copy Forward Model"]
    BODY["Shared Embodied Chassis + Chaotic World Physics"]

    L3 -- "Slow top-down goal bias / wake-on-surprise" --> L2
    L3 -. "Offline replay / sleep priors" .-> L2
    L1 -- "Global neuromodulators (DA, NE, ACh, 5-HT)" --> L2
    L1 -- "Gain / exploration / patience" --> L0A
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

*Figure 2: The 4-Timescale Nested Homeostatic Predictive Architecture. Independent co-attached peripheral loops (Layer 0) learn local efference-copy dynamics at 100+ Hz; Layer 1 maps internal homeostatic drift through slowly plastic nonlinear curves into global neuromodulators; Layer 2 builds unlabeled sensorimotor skills online via three-factor local plasticity; and Layer 3 asynchronously supplies slow semantic biasing and offline consolidation.*

---

### 5.1 Layer 0 — Co-Attached Fast Peripheral Loops (100–500 Hz, Continuous)

**Physical Co-Attachment vs. Unconstrained Swarms (The Starfish Principle):**  
An embodied agent with independent appendages (e.g., left wheel, right wheel, narrow-FOV eye turret; or multi-fingered grippers) is neither a centralized planner nor an unconstrained swarm. Each subsystem $i$ acts semi-autonomously, yet physical attachment to a shared chassis constrains their disagreement and forces their mechanical consequences onto one coupled body—turning the compliant chassis itself into a physical reservoir (Nakajima et al., 2015).

**Local Efference-Copy Forward Model (Self-Supervised, Zero External Reward):**  
Each appendage $i$ runs a compact continuous-time predictive loop (e.g., a small PRC readout, LTC cell, or local linear-nonlinear model) predicting its own next local sensory/proprioceptive state from its own motor command $u_i(t)$:

$$\hat{s}_i(t+\Delta t) = f_{\theta_i}\!\big(s_i(t),\, u_i(t)\big), \qquad e_i(t) = s_i(t+\Delta t) - \hat{s}_i(t+\Delta t)$$

Parameters $\theta_i$ adapt online from raw local prediction error $e_i$ alone—requiring neither external reward nor knowledge of partner appendages' commands. This yields two foundational capabilities:
1. **Online body self-calibration:** Starting from blank-slate kinematics, each appendage discovers how its own actuation moves or rotates the shared chassis purely through active movement.
2. **Real-time physical surprise:** Unmodeled contact, wall collision, actuator damage, or conflict with another appendage immediately spikes $\|e_i\|$, feeding directly into Layer 1.

**Setpoint Equilibrium Control (Active Inference):**  
Rather than dictating raw torques from above, Layer 2 transmits lower-frequency desired *sensory setpoints* $g_i$, and Layer 0 continuously adjusts $u_i$ at 100+ Hz to minimize predicted sensory error $\|f_{\theta_i}(s_i, u_i) - g_i\|^2$ (Friston, 2010). Compliance and reflexive yield emerge directly from closed-loop error minimization rather than scripted collision handlers.

---

### 5.2 Layer 1 — Homeostatic Neuromodulator Core (Continuous + Slow Meta-Plasticity)

Layer 1 maintains a low-dimensional vector of essential internal variables $h(t)$ (e.g., energy deficit/hunger, structural impact/pain, local epistemic boredom, sustained Layer 0 prediction error/frustration) that drift autonomously over time.

**Homeostatic Drive Reduction:**  
Following Homeostatic Reinforcement Learning (Keramati & Gutkin, 2014), let $D(h_t)$ measure distance from physiological viability. Intrinsic reward is the reduction in homeostatic disequilibrium, driving a broadcast temporal-difference neuromodulator (DA):

$$\delta_t = \big(D(h_t) - D(h_{t+1})\big) + \gamma\, V(z_{t+1}) - V(z_t)$$

**Nonlinear Emotion Curves as Low-Dimensional Gain Controllers:**  
*(Architectural Proposal)*  
Across animal behavior, motor and sensory activations rarely scale linearly with drive strength; they exhibit characteristic non-monotonic **S**, **Inverted-U**, **U**, and **W** response curves. Layer 1 passes internal states $h(t)$ through low-dimensional parametric curves $\phi_\psi(h)$ to broadcast four global neuromodulators:

- **S-Curve (Urgency):** Ramps motor persistence as metabolic deficit crosses a viable threshold.
- **Inverted-U (Yerkes–Dodson Precision / ACh):** Peaks fine tracking and habit precision at moderate arousal, relaxing rigidity when under- or over-aroused (Yerkes & Dodson, 1908).
- **U-Curve (Exploration & Active Scan / NE):** Elevates stochastic exploration and wide active-sensor sweeps at *both* extremes—when sensory cues vanish (lost) *and* when frustration saturates (trapped).
- **W-Curve (Approach vs. Delayed-Gratification Shift / 5-HT & Epistemic Weight):** Modulates the balance between exploiting immediate extrinsic cues and seeking epistemic novelty (unvisited regions with high forward-model uncertainty). When strong proximal cues coincide with sustained frustration (e.g., food odor bleeding across an impassable wall), a negative dip in the W-curve suppresses immediate gradient-following and amplifies epistemic exploration—allowing delayed gratification to emerge *without* hardcoding a task-specific "detour state machine."

**Slow Meta-Plasticity of $\psi$:**  
While Layers 0 and 2 adapt over seconds to minutes, the curve shape parameters $\psi$ adapt on a much slower episodic timescale ($\tau_\psi \gg \tau_{\text{skill}}$), allowing an organism to slowly tune its temperament (e.g., deepening its W-valley after repeated trap frustration) while preventing runaway instability. Whether plastic curves outperform fixed evolutionary curves is directly testable via controlled A/B ablations (Section 7.2).

---

### 5.3 Layer 2 — Online Continual Unlabeled Skill & Habit Memory (5–15 Hz)

Layer 2 operates at behavioral rhythm (~5–15 Hz) over compact latent sensorimotor states $z_t$ (polarized sensory readings + Layer 0 predictions—never natural-language tokens).

**Three-Factor Local Eligibility-Trace Plasticity:**  
To enable continuous online weight adaptation without global backpropagation through time, each co-attached subsystem updates via local three-factor eligibility traces gated by the broadcast neuromodulator $\delta_t$ (Bellec et al., 2020):

$$e_{jk}(t+\Delta t) = \gamma\lambda\, e_{jk}(t) + \text{pre}_j(t)\,\text{post}_k(t), \qquad \Delta W_{jk}(t) = \eta\,\delta_t\, e_{jk}(t)$$

Because every synapse tracks its own decaying eligibility $e_{jk}$, temporal credit assignment runs online in $O(1)$ compute per synapse.

**Unlabeled Organic Skill Bank & Slow Consolidation:**  
To mitigate catastrophic forgetting without offline batch retraining, Layer 2 pairs fast associative learning with slow consolidation on a slower substrate:
- **IDs Only (No Linguistic Names):** Emergent multi-appendage behavioral chords are stored as unlabeled latent prototypes (`#01, #02, ..., #N`) recalled by sensorimotor similarity rather than English labels.
- **Finite Learning Rate (Anti-0-Shot Consolidation):** New chords enter a fast, easily overwritten short-term regime and only stiffen into durable long-term memory after repeated successful use across practice problems (conceptually aligned with multi-timescale synaptic consolidation models such as Benna & Fusi, 2016, and the slow-substrate hypothesis of Section 4).

---

### 5.4 Layer 3 — Asynchronous Frozen Multimodal Cortex (0.5–2 Hz, Optional)

In this stack, frontier foundation models are placed in the only slot compatible with their latency and frozen weights:
- **Wake-on-Surprise Advisory Loop:** Layer 3 stays dormant during routine control, waking asynchronously (~0.5–2 Hz) when Layer 1 broadcasts sustained NE surprise.
- **Top-Down Goal Biasing & Covert Probing:** Layer 3 never outputs raw motor commands. It supplies slow latent goal biases, nudges Layer 1's homeostatic setpoints, or top-down actuates Layer 2's sensory latent space for covert planning.
- **Offline Sleep Consolidation:** During recharge/idle intervals, Layer 3 can compress salient episodic trajectories from Layer 2 into cleaner latent priors, while optional pretrained **JEPA/PMAX** encoders or **LBM** priors can bootstrap initial sensory/motor manifolds without freezing the plastic layers beneath them.

---

## 6. Positioning Within the Counter-Mainstream Research Landscape

Our critique of frozen scaled models aligns with a small but rigorous body of contemporary research across continual RL, computational neuroscience, cybernetics, and physical computing. Table 2 maps these overlaps and distinctions:

| Program / Researchers | Core Contribution | Shared Principle | Distinct Focus of Our Architecture |
| :--- | :--- | :--- | :--- |
| **Richard Sutton & Khurram Javed** (*Alberta Plan / OaK*, 2022–2024) | Continual runtime learning under the *Big World Hypothesis*; unnamed *Options* + General Value Functions | Rejects frozen deployment; emphasizes lifelong online skill discovery | Adds co-attached physical appendages (Layer 0), PRC impedance-bounded memory, and nonlinear S/U/W homeostatic gain curves |
| **Jeff Hawkins & Thousand Brains Project** (*Monty*, 2025/2026) | Modular sensorimotor learning units moving narrow sensors over reference frames; local Hebbian binding & voting | Independent co-attached sensorimotor learners; active sensing; local continual updates | Extends from 3D object/pose inference into metabolic homeostasis, delayed-gratification regime shifts, and dynamic timescale threading |
| **Paul Cisek** (2007) & **György Buzsáki** (2019) | *Affordance Competition Hypothesis*; *The Brain from Inside Out* (cognition/planning as internalized action) | Behavior-first survival; covert-action planning & top-down sensory actuation | Translates neurobiological framing into an explicit 4-timescale control & plasticity graph |
| **Karl Friston** (*Active Inference*, 2010) | Unified variational free-energy minimization for perception, control, and epistemic curiosity | Setpoint equilibrium control & epistemic exploration under uncertainty | Replaces heavy generative-model inference with local efference copy + low-dim plastic S/U/W gain curves |
| **Wolfgang Maass** (*e-prop*, 2020) | Biologically plausible three-factor eligibility-trace learning without global BPTT | Local $O(1)$ online synaptic credit assignment (Layer 2) | Embeds three-factor plasticity inside a multi-timescale homeostatic and impedance-bounded physical loop |
| **Kohei Nakajima, Rolf Pfeifer & Gouhei Tanaka** (*PRC*, 2015, 2019) & **Ramin Hasani / Daniela Rus** (*LTCs*, 2021) | Physical bodies/materials as reservoirs; input-dependent adaptive time constants | Physical substrate computation, dynamic timescale allocation, analog realizability | Proposes boundary impedance mismatch as the capacity mechanism + homeostatic meta-plasticity for autonomous agency |
| **Michael Levin** (2022) | Multiscale competency of co-attached semi-autonomous biological subsystems | Physically bound decentralized control (starfish principle) | Operationalizes co-attached competency in sensorimotor learning & robotic perturbation tests |
| **Jürgen Schmidhuber** (*PMAX* 1992/93; World Models 1990) & **Yann LeCun** (*JEPA*, 2022) | Non-generative latent predictability maximization; curiosity via learning progress | Noise-discarding latent representations & intrinsic curiosity signals | Rejects passive world-model MPC as primary control in favor of behavior-first closed-loop viability |

---

## 7. Open Bottlenecks & Falsifiable Evaluation Protocol

Even when every component of Section 5 is assembled cleanly with zero behavioral `if/else` shortcuts, **three genuinely unsolved engineering bottlenecks** remain:

### 7.1 Three Honest Unsolved Bottlenecks
1. **Multi-Timescale Credit Horizon & the Noisy-TV Trap:**  
   Local three-factor eligibility traces bridge ~2–5 seconds reliably. Sustaining a 15–20 second delayed-gratification detour relies on epistemic curiosity carrying the agent across a negative-reward valley—yet raw prediction-error curiosity easily gets trapped by irreducibly stochastic stimuli ("noisy TVs"). Combining learning progress (Schmidhuber, 1991) with spatial habituation and W-curve gating is promising, but remains fragile without hand-tuning.
2. **Stability Theory for Coupled Continually Plastic Loops:**  
   PRCs, LTCs, and e-prop modules are well characterized individually. Wiring Layers 0, 1, and 2 to adapt *simultaneously* in closed loop with physics introduces severe non-stationarity: loop gains drift across bifurcations into degenerate limit cycles (e.g., endless spinning), collapse, or runaway emotional drift. A practical control theory for *coupled plastic dynamical graphs*—analogous to biological homeostatic synaptic scaling (Turrigiano, 2008)—remains largely missing.
3. **High-Dimensional Online Visual Learning Without Drift:**  
   Layers 0–2 work cleanly on polarized, low-to-medium-dimensional sensor streams. Learning deep visual features *strictly online* from a single correlated video stream without catastrophic representational drift remains open, justifying hybrid pretrained sensory front-ends (Layer 3) as a pragmatic bridge while keeping sensorimotor control plastic.

### 7.2 Anti-Cheat Guardrails & Perturbation-Viability Benchmarks
Because it is remarkably easy in simulation to mask an unintelligent substrate behind clever wrapper code, any empirical evaluation of this architecture must enforce four strict gates:

```mermaid
flowchart LR
    A["Candidate System Graph (Layers 0-2)"] --> B["Gate 1: Static Zero-Oracle and Nameless-Skill Leak Guard"]
    B --> C["Gate 2: Zero-Behavioral-Wrapper Audit (No hardcoded chemotaxis or detour rules)"]
    C --> D["Gate 3: Perturbation-Viability Suite (Wall Trap, Polarity Flip, Sensor Dropout)"]
    D --> E["Gate 4: Controlled A/B Ablations (Plastic vs Fixed Curves, Linear vs S/U/W, Curriculum vs Unstructured)"]
    E --> F["Publishable Result: Honest Survival Curves + Failure Audit"]
```

*Figure 3: Anti-cheat falsification pipeline. Candidate architectures must clear static oracle and wrapper audits before being evaluated on perturbation survival and controlled ablations.*

1. **Gate 1 — Zero-Oracle & Nameless-Skill Static Guard:** Automated static checks confirming agent code has zero access to target coordinates, map geometry, pre-wired differential-drive signs, or hardcoded skill names.
2. **Gate 2 — Zero-Behavioral-Wrapper Audit:** Strict separation between general learning/homeostatic dynamics and hand-coded behavioral heuristics (e.g., scripted bump-recoil or detour rules). Any innate reflex scaffold must be explicitly ablated down to 0% to measure genuine bottom-up emergence.
3. **Gate 3 — Perturbation-Viability Suite (Robustness Over Optimality):**
   - *Deceptive Local-Maximum Trap (Delayed Gratification):* Intense proximal cue bleeding across a thin physical barrier requiring sustained motion *away* from the gradient to loop around.
   - *Mid-Episode Actuator Polarity Reversal / Gain Loss:* Inverting or attenuating one appendage mid-run to test whether Layer 0 detects the efference-copy surprise spike and recalibrates online.
   - *Cyclic Resource Depletion & Sensor Dropout:* Shifting viability targets and blinding partial channels to test retention and recovery without offline retraining.
4. **Gate 4 — Controlled Plasticity A/B Tests:** Multi-seed comparisons of **Plastic vs. Frozen** nonlinear emotion curves initialized identically, **Nonlinear (S/Inv-U/U/W) vs. Linear** drives, and **Progressive Ecological Curricula vs. Unstructured Immersion**.

### 7.3 Physical Realization Path: Analog Circuitry as the Ultimate Anti-Cheat Test
Eliminating global backpropagation and offline batch replay opens a direct bridge to **analog and mixed-signal hardware**. Layer 0's fast continuous loops map naturally onto subthreshold CMOS or op-amp integrators and physical soft-body PRCs; Layer 1's scalar homeostatic curves map onto nonlinear transconductance rails modulating global bias gains; and Section 4's impedance-bounded memory maps directly onto physical RC boundaries with transistor-gated low-impedance I/O ports and slow capacitive or memristive state elements. Implementing a minimal construct in real analog circuitry enforces real thermal noise, component mismatch, and mechanical friction—eliminating the simulation illusion once and for all.

---

## 8. Conclusion

The conversational fluency of live multimodal models and the demonstration polish of offline-trained robotic policies obscure a central scientific fact: **scaling frozen inference does not converge to living agency.** Animals survive chaotic, unmodeled niches because physically co-attached subsystems continuously calibrate themselves through active efference copy, negotiate competing affordances under slowly plastic nonlinear homeostatic drives, and recruit multi-timescale memory across impedance-bounded physical substrates.

Most of the individual building blocks already exist across Physical Reservoir Computing, continual reinforcement learning, cybernetics, and neuroscience. The decisive challenge—and the path toward truly robust embodied machines—is assembling, stabilizing, and honestly falsifying the **coupled plastic system graph** without hiding intelligence inside a digital wrapper.

---

## References *(Verifiable Primary Sources)*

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
- Nakajima, K., Hauser, H., Li, T., & Pfeifer, R. (2015). Information processing via physical soft body. *Scientific Reports*, 5, 10487.
- Schmidhuber, J. (1990). An on-line algorithm for dynamic reinforcement learning and planning in reactive environments. *Proc. IJCNN*, Vol. 2, 253–258.
- Schmidhuber, J. (1991). Curious model-building control systems. *Proc. IJCNN*, Vol. 2, 1458–1463.
- Schmidhuber, J., & Prelinger, D. (1993). Discovering predictable classifications (*PMAX*). *Neural Computation*, 5(4), 625–635.
- Sutton, R. S., Bowling, M., & Pilarski, P. M. (2022). The Alberta Plan for AI Research (*OaK*). *arXiv:2208.11173*.
- Tanaka, G., Yamane, T., Héroux, J. B., Nakane, R., Kanazawa, N., Takeda, S., Numata, H., Nakano, D., & Hirose, A. (2019). Recent advances in physical reservoir computing: A review. *Neural Networks*, 115, 100–123 (`arXiv:1808.04962`).
- Toyota Research Institute (TRI) LBM Team (2025). A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation. *arXiv:2507.05331*.
- Turrigiano, G. G. (2008). The self-tuning neuron: synaptic scaling of excitatory synapses. *Cell*, 135(3), 422–435.
- Varela, F. J., Thompson, E., & Rosch, E. (1991). *The Embodied Mind: Cognitive Science and Human Experience*. MIT Press.
- Yerkes, R. M., & Dodson, J. D. (1908). The relation of strength of stimulus to rapidity of habit-formation. *Journal of Comparative Neurology and Psychology*, 18(5), 459–482.
