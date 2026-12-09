# From Ingredients to Living Recipes: A Systems Biology Atlas of Active Learning, Plasticity, and Credit Assignment

> **Companion Reference Atlas to [`Beyond_Frozen_World_Models.md`](./Beyond_Frozen_World_Models.md)**  
> **Epistemic Hygiene Note:** Consistent with the framing in [`Beyond_Frozen_World_Models.md`](./Beyond_Frozen_World_Models.md), this atlas separates:
> 1. **Established literature** (verifiable algorithms, control laws, and empirical biological mechanisms);
> 2. **Proposed biological-to-architectural mappings** (translating living organisms into concrete compositions of engineering techniques); and
> 3. **Architectural hypotheses** (candidate mechanisms for solving long-horizon credit assignment and coupled-loop stability in the 4-layer homeostatic architecture).

---

## Part 1 — The Ingredient Pool (72 Techniques Across 7 Domains)

The premise is that almost every mathematical and physical building block of autonomous agency already exists—scattered across seven fields that rarely share vocabulary. Below is a unified catalog of major techniques, who originated them, what they do, and what role they can play in a continual learner.

### 1.1 Cybernetics & Dynamical Systems

| Technique | Creator(s) & Era | What It Does | Candidate Role in Agency |
| :--- | :--- | :--- | :--- |
| **Negative Feedback & Servomechanisms** | Norbert Wiener (1948); earlier Watt / Maxwell | Continuously compares measured output against a setpoint and drives actuators to cancel the discrepancy. Forms the foundational closed-loop regulator for stability in noisy worlds. | Fast reflexive stabilization (Layer 0) |
| **Homeostat & Ultrastability** | W. Ross Ashby (1948, 1952) | Couples a fast primary feedback loop to a slower secondary loop that randomly reconfigures system parameters whenever essential viability variables breach safe bounds. Lets a system escape fatal local traps through self-reorganization. | Homeostatic regime-switching & exploration (Layer 1) |
| **Law of Requisite Variety** | W. Ross Ashby (1956) | Proves mathematically that a controller must possess at least as many distinct regulatory states as the disturbances it must cancel. Explains why sensory polarization and morphological filtering are mandatory in high-dimensional worlds. | Complexity budgeting & sensor polarization |
| **Good Regulator Theorem** | Roger C. Conant & W. Ross Ashby (1970) | Shows that every effective regulator of a system must structurally embody a model of that system's relevant dynamics. Does not require an explicit symbolic simulator—the model can be implicit in physical coupling or feedback gains. | Implicit vs. explicit forward models |
| **Perceptual Control Theory (PCT)** | William T. Powers (1973) | Frames behavior as the *control of perception* rather than the direct command of motor outputs: higher levels specify desired sensory reference signals, and lower levels vary muscle torques to keep perceived signals at those setpoints. | Setpoint hierarchy (`Layer 2 → Layer 0`) |
| **Second-Order Cybernetics** | Heinz von Foerster (1974) | Studies self-referential, circularly organized systems where the observer/controller is coupled inside the loop it regulates. Highlights how internal state and external dynamics co-evolve rather than separating cleanly into input/output. | Self-referential closed-loop framing |
| **Braitenberg Vehicles** | Valentino Braitenberg (1984) | Demonstrates that extraordinarily minimal direct sensor-to-motor cross-wirings produce seemingly intentional behaviors like fear, aggression, love, and exploration. Proves that complex behavioral taxonomy can arise from simple continuous dynamics. | Minimal reflex & taxis primitives |
| **Central Pattern Generators (CPGs)** | Thomas Graham Brown (1911); Sten Grillner; Eve Marder; Auke Ijspeert (2008) | Coupled biological or neural oscillators that autonomously produce rhythmic motor patterns (walking, swimming, chewing) without requiring rhythmic sensory input. Sensory and descending signals merely modulate frequency, phase, and amplitude. | Endogenous basal motor generation |
| **Practopoiesis** | Danko Nikolić (2015) | Proposes a nested hierarchy of adaptive loops (evolution → development/learning → rapid neural dynamics) where slower levels adjust the *rules* by which faster levels adapt (*anapoiesis*). Connects cybernetic feedback across multiple biological timescales. | Multi-timescale meta-plasticity |
| **Viability Theory** | Jean-Pierre Aubin (1991) | Mathematical framework for dynamical systems constrained to remain inside a survivable "viability kernel" rather than optimizing a scalar objective function. Directly formalizes robustness-over-optimality survival. | Viability-driven control analysis |

### 1.2 Enactivism, Ecological Psychology & Embodied AI

| Technique | Creator(s) & Era | What It Does | Candidate Role in Agency |
| :--- | :--- | :--- | :--- |
| **Autopoiesis & Operational Closure** | Humberto Maturana & Francisco Varela (1972, 1974, 1980) | Defines a living system as a self-producing network of processes that continuously regenerates its own physical boundary and components. Establishes physical individuation and precariousness as the root of intrinsic goals. | Self-individuation & intrinsic stakes |
| **Enactive Sense-Making & Adaptivity** | Varela, Thompson & Rosch (1991); Ezequiel Di Paolo (2005); Randall Beer (1995) | Extends autopoiesis with *adaptivity*: the capacity to monitor internal trajectories *before* viability boundaries are fatally crossed and steer interactions accordingly. Treats cognition as continuous relational coupling rather than passive world reconstruction. | Pre-failure homeostatic steering |
| **Affordances & Ecological Polarization** | James J. Gibson (1979) | Defines perception directly in terms of action possibilities (*affordances*) offered by an environment to a specific body morphology. Sense organs act as physical filters that strip away ecologically irrelevant dimensions. | Task-relevant sensory compression |
| **Subsumption Architecture** | Rodney Brooks (1986, 1991) | Builds embodied robots out of parallel, asynchronously running sensorimotor behavior layers where higher layers selectively suppress or bias lower reflexes without replacing them. Pioneered behavior-first robotics without centralized world models. | Layered fail-safe autonomy |
| **Sensorimotor Contingency Theory** | J. Kevin O'Regan & Alva Noë (2001) | Proposes that perception is mastery of the lawful ways sensory streams transform as a function of self-generated bodily movement. Grounds perception in active action-consequence regularities rather than static feature maps. | Active causal sensory grounding |
| **Morphological Computation** | Rolf Pfeifer & Josh Bongard (2006); Helmut Hauser et al. (2011) | Exploits passive body mechanics—tendon elasticity, soft skin compliance, hydrostatic skeletons—to perform fast stabilization and computation physically rather than in software. Reduces control bandwidth required from central controllers. | Zero-latency mechanical stabilization |
| **Affordance Competition Hypothesis** | Paul Cisek (2007) | Proposes that brains simultaneously specify multiple parallel candidate motor actions from current sensory affordances and resolve competition between them continuously via internal motivational and homeostatic bias. | Parallel action selection (Layer 2) |
| **Inside-Out / Covert Action Framework** | György Buzsáki (2019) | Argues brains begin with self-generated internal dynamics that test the world via action, and that imagination and planning evolve by running those same sensorimotor loops offline while gating off physical muscles. | Covert planning & top-down sensory probing |
| **Multiscale Competency Architecture (TAME)** | Michael Levin (2022) | Models living bodies as nested collectives of semi-autonomous, problem-solving agents (molecular pathways, cells, tissues, organs) bound together by bioelectric and mechanical signaling into larger cognitive selves. | Co-attached multi-subsystem agency |

### 1.3 Active Inference, Predictive Processing & Interoception

| Technique | Creator(s) & Era | What It Does | Candidate Role in Agency |
| :--- | :--- | :--- | :--- |
| **Predictive Coding** | Srinivasan, Laughlin & Dubs (1982); Rajesh Rao & Dana Ballard (1999) | Hierarchical architecture where higher layers transmit top-down sensory predictions and lower layers pass forward only unexplained *prediction errors*. Minimizes redundant signaling and focuses computation strictly on surprise. | Hierarchical sensory compression |
| **Free Energy Principle & Active Inference** | Karl Friston (2005, 2006, 2010) | Unifies perception and action as minimizing variational free energy (an upper bound on sensory surprise): agents either update beliefs to match observations or *act* on the world to make sensory inputs match preferred setpoints. | Unified inference + setpoint control |
| **Expected Free Energy (Epistemic + Pragmatic Value)** | Karl Friston et al. (2015); Thomas Parr & Karl Friston (2017) | Decomposes policy selection into *pragmatic value* (reaching preferred homeostatic states) plus *epistemic value* (reducing model uncertainty). Naturally balances exploitation and curiosity within one mathematical objective. | Curiosity vs. exploitation balance |
| **Precision Weighting** | Karl Friston & Stefan Kiebel (2009); Harriet Feldman & Karl Friston (2010) | Scales the gain applied to prediction errors based on their estimated inverse variance (reliability), implemented biologically by neuromodulators like ACh and DA. Determines whether the system trusts bottom-up sensory surprise or top-down priors. | Attention & neuromodulatory gain gating |
| **Allostasis (Predictive Homeostasis)** | Peter Sterling & Joseph Eyer (1988); Peter Sterling (2012) | Replaces reactive fixed-setpoint defense with *predictive regulation*: anticipating future metabolic demands from context and memory and adjusting physiological setpoints *before* deficits arise. | Predictive physiological regulation |
| **Interoceptive Inference & Constructed Emotion** | Anil Seth (2013); Lisa Feldman Barrett & W. Kyle Simmons (2015, 2017); Giovanni Pezzulo et al. (2015) | Applies predictive processing to internal bodily signals (energy, heart rate, visceral state), modeling emotions as low-dimensional predictive summaries of allostatic status and action readiness across timescales. | Mechanistic theory of emergent emotion |
| **Somatic Marker Hypothesis** | Antonio Damasio (1994, 1996) | Proposes that bodily and affective states associated with past outcomes rapidly bias complex decision-making before deliberate reasoning finishes. Acts as a low-dimensional heuristic pruning huge behavioral search trees. | Fast affective policy biasing |
| **Efference Copy & Reafference Principle** | Erich von Holst & Horst Mittelstaedt (1950); Roger Sperry (1950) | Broadcasts an internal copy of outgoing motor commands to sensory forward models so the agent distinguishes self-caused sensory shifts (*reafference*) from external world events (*exafference*). Essential for causal self-calibration. | Local online body calibration (Layer 0) |

### 1.4 Control Theory (Relevant to Online Learning & Physical Interaction)

| Technique | Creator(s) & Era | What It Does | Candidate Role in Agency |
| :--- | :--- | :--- | :--- |
| **Integral Feedback & Internal Model Principle** | Bruce Francis & W. Murray Wonham (1976); applied to biology by Yi et al. (2000) | Proves that achieving robust zero-steady-state error under constant external disturbance requires an integrator (or internal disturbance model) inside the feedback loop. Explains perfect sensory adaptation from *E. coli* to mammalian reflexes. | Baseline subtraction & disturbance rejection |
| **Adaptive Control (MRAC & Self-Tuning Regulators)** | H. P. Whitaker et al. (1958); Karl Johan Åström & Björn Wittenmark (1973) | Continuously updates controller gains online so a plant with unknown or drifting parameters tracks a desired reference dynamics model. Uses Lyapunov-inspired stability bounds to prevent parameter divergence during online adaptation. | Stable online parameter recalibration |
| **Recursive Least Squares (RLS) & Online System ID** | C. F. Gauss; R. L. Plackett (1950); Lennart Ljung (1987) | Incrementally updates linear or basis-function forward/inverse dynamics models at every timestep in constant memory without storing full trajectory histories. Exponential forgetting factors allow tracking non-stationary body or world changes. | Fast local forward-model learning |
| **Kalman / Extended / Unscented Filters (KF/EKF/UKF)** | Rudolf Kalman (1960); Simon Julier & Jeffrey Uhlmann (1997) | Optimal recursive Bayesian state estimators that fuse noisy sensory measurements with forward-model predictions weighted by relative uncertainty. Continuously track hidden physical states online. | Local state estimation & surprise detection |
| **Extremum Seeking Control (ESC)** | Maurice Leblanc (1922); Miroslav Krstić & Hua-Hua Wang (2000) | Model-free online optimization that injects small periodic or stochastic perturbations into actuators and correlates them with objective changes to climb unknown gradients in real time. Closely parallels bacterial and amoeboid chemotaxis. | Model-free online gradient climbing |
| **Model Predictive Control (MPC) / MPPI** | Jacques Richalet et al. (1978); Williams et al. (2017, MPPI) | Repeatedly simulates candidate action trajectories over a short receding horizon using a dynamics model, executes only the first control step, and re-plans from fresh observations. Powerful when dynamics are smooth, brittle when models err. | Short-horizon covert trajectory rollout |
| **Impedance & Admittance Control** | Neville Hogan (1985) | Regulates the *dynamic relationship* (stiffness, damping, inertia) between force and displacement rather than rigid position or torque alone. Enables safe, compliant physical contact with unmodeled objects and walls. | Safe physical interaction & compliance |
| **Operational Space Control** | Oussama Khatib (1987) | Projects control directly into task-relevant end-effector coordinates while resolving redundant joint degrees of freedom dynamically in the null space. Allows independent task objectives to coexist on one coupled kinematic body. | Co-attached multi-objective coordination |
| **Equilibrium Point Hypothesis ($\lambda$-Model)** | Anatol G. Feldman (1966, 1986) | Models motor control as shifting the threshold stretch-reflex equilibrium point of opposing muscles rather than computing inverse dynamics torques. Naturally yields spring-like perturbation recovery at spinal timescales. | High-rate biological setpoint execution |
| **Dynamic Movement Primitives (DMPs)** | Stefan Schaal (2002); Auke Ijspeert et al. (2013) | Encodes reusable point-to-point or rhythmic motor skills as stable nonlinear differential-equation attractors that generalize cleanly across target shifts and speed scaling. Guarantees convergence while remaining online-adaptable. | Parameterized continuous skill slots |
| **Control Barrier Functions (CBFs)** | Aaron Ames et al. (2014, 2017) | Enforces forward invariance of safe operating sets via minimal real-time quadratic-program corrections to nominal control commands. Acts as a mathematical safety shield keeping continuous controllers inside viability bounds. | Reflexive safety / viability guardrails |

### 1.5 Machine Learning, Continual Learning & Biologically Plausible Plasticity

| Technique | Creator(s) & Era | What It Does | Candidate Role in Agency |
| :--- | :--- | :--- | :--- |
| **Hebbian, Oja & BCM Plasticity** | Donald Hebb (1949); Erkki Oja (1982); Bienenstock, Cooper & Munro (1982) | Local correlation-based synaptic updates stabilized by weight normalization (Oja) or a sliding modification threshold (BCM) that prevents unbounded runaway growth. Extracts principal statistical features strictly locally. | Unsupervised local feature learning |
| **Spike-Timing-Dependent Plasticity (STDP)** | Wulfram Gerstner et al. (1996); Guo-qiang Bi & Mu-ming Poo (1998) | Strengthens synapses when presynaptic spikes precede postsynaptic spikes within tens of milliseconds and weakens them when order reverses. Encodes local causal temporal precedence at millisecond precision. | Fast causal coincidence detection |
| **Three-Factor Plasticity & R-STDP** | Eugene Izhikevich (2007); Nicolas Frémaux & Wulfram Gerstner (2016) | Multiplies a local pre/post synaptic *eligibility trace* by a delayed third neuromodulatory broadcast factor (e.g., dopamine reward prediction error). Solves online distal reward credit assignment using strictly local hardware. | Core online behavioral plasticity (Layer 2) |
| **Eligibility Propagation (`e-prop`)** | Guillaume Bellec, Wolfgang Maass et al. (2020) | Mathematically factors backpropagation through time (BPTT) in recurrent spiking/adaptive networks into forward-propagating local eligibility traces combined with real-time broadcast learning signals. Achieves $O(1)$ per-synapse online recurrent credit assignment. | Recurrent online temporal learning |
| **Synaptic Tagging & Capture (STC)** | Uwe Frey & Richard Morris (1997) | Weak local synaptic activity sets a transient biochemical "tag" lasting ~1–2 hours; if a separate strong neuromodulatory/salient event triggers plasticity-related protein synthesis, only tagged synapses capture those proteins and consolidate into long-term memory. | Minutes-to-hours credit horizon bridge |
| **Behavioral Timescale Synaptic Plasticity (BTSP)** | Katie Bittner, Jeffrey Magee et al. (2017); Aaron Milstein et al. (2021) | Non-Hebbian, bidirectional plasticity triggered by dendritic plateau potentials that links presynaptic inputs across *seconds* (rather than milliseconds) in one shot. Decouples somatic readout spikes from top-down instructive write-in plateaus. | One-shot behavioral-scale episodic binding |
| **Homeostatic Synaptic Scaling & Metaplasticity** | Gina Turrigiano et al. (1998, 2008); Wickliffe Abraham & Mark Bear (1996) | Slowly rescales all excitatory synapses onto a neuron multiplicatively to preserve target firing rates while keeping relative weight ratios intact. Prevents runaway excitation or silent collapse in coupled plastic networks. | Coupled-loop plasticity stabilization |
| **Cascade / Complex Synaptic Consolidation** | Stefano Fusi, Patrick Drew & L. F. Abbott (2005); Marcus Benna & Stefano Fusi (2016) | Models each synapse as a coupled chain of biochemical variables spanning fast labile states to slow persistent states. Dramatically extends memory lifetime and resists catastrophic forgetting without offline batch replay. | Multi-timescale synaptic memory storage |
| **Equilibrium Propagation (EqProp)** | Benjamin Scellier & Yoshua Bengio (2017) | Trains energy-based physical or analog networks using only local differences between free-phase and weakly nudged-phase equilibrium states. Avoids separate backward passes and maps directly onto physical resistive/analog substrates. | Local analog/physical credit assignment |
| **Feedback Alignment & Forward-Forward** | Timothy Lillicrap et al. (2016); Geoffrey Hinton (2022) | Replaces biologically implausible symmetric weight transport with fixed random feedback projections (Feedback Alignment) or two local contrastive forward passes (Forward-Forward). Enables deep local learning without exact global backprop. | Local multi-layer feature learning |
| **TD($\lambda$) & Eligibility Traces** | Richard S. Sutton (1988); Sutton & Barto (1998) | Bootstraps value predictions from successive temporal-difference errors while decaying eligibility traces assign credit backward across recent states and actions online. Backbone of incremental reinforcement learning and dopamine modeling. | Temporal bootstrapping & TD broadcast |
| **Options, GVFs, Horde & OaK (Alberta Plan)** | Sutton, Precup & Singh (1999); Sutton et al. (2011); Sutton, Bowling & Pilarski (2022) | Continual RL architecture built from temporally extended unlabeled skills (*Options*), massive parallel predictive questions (*General Value Functions*), and lifelong feature/subtask discovery under the *Big World Hypothesis*. | Lifelong unlabeled skill & prediction architecture |
| **Homeostatic Reinforcement Learning (HRL)** | Mehdi Keramati & Boris Gutkin (2014) | Derives reward endogenously as the *reduction in distance* from a physiological viability setpoint in homeostatic space. Explains hunger-dependent incentive shifts, satiety, and risk sensitivity without hand-engineered task rewards. | Intrinsic viability-grounded TD signal |
| **Artificial Curiosity & Learning Progress** | Jürgen Schmidhuber (1991); Pierre-Yves Oudeyer et al. (2007); Deepak Pathak et al. (2017) | Rewards agents for reducing prediction error (*compression/learning progress*) rather than raw unpredictable noise. Drives autonomous exploration while defending against stochastic "noisy-TV" traps. | Epistemic drive & anti-stagnation |
| **Reservoir Computing (ESN, LSM & PRC)** | Herbert Jaeger (2001); Wolfgang Maass et al. (2002); Kohei Nakajima & Gouhei Tanaka (2015, 2019) | Projects temporal inputs into fixed nonlinear recurrent neural or *physical* dynamical substrates (soft arms, fluid basins, analog circuits) and trains only lightweight readouts. Provides rich fading-memory temporal dynamics at ultra-low power. | Physical fast temporal substrate (Layer 0) |
| **Liquid Time-Constant Networks (LTC / CfC)** | Ramin Hasani, Mathias Lechner, Daniela Rus et al. (2021, 2022) | Continuous-time ODE neural networks whose effective time constants $\tau_{\text{eff}}(t)$ vary dynamically as nonlinear functions of current inputs and states. Enables flexible on-demand timescale allocation with very few units. | Dynamic timescale threading |
| **Continual Backprop, EWC, Modern Hopfield & CLS** | McClelland et al. (1995); Kirkpatrick et al. (2017); Ramsauer et al. (2020); Dohare, Sutton et al. (2024) | Toolkit fighting catastrophic forgetting and *loss of plasticity*: complementary fast episodic + slow semantic systems (CLS), importance-weighted weight protection (EWC), high-capacity continuous associative recall (Modern Hopfield), and selective re-initialization of dead units (Continual Backprop). | Plasticity preservation & associative skill slots |

### 1.6 Modern Foundation AI & Self-Supervised World Models

| Technique | Creator(s) & Era | What It Does | Candidate Role in Agency |
| :--- | :--- | :--- | :--- |
| **Transformers & In-Context Learning** | Ashish Vaswani et al. (2017); Brown et al. (2020) | Uses multi-head self-attention to dynamically route information across token sequences, performing rapid gradient-free adaptation inside ephemeral activation memory (KV-cache) while weights remain frozen. | Slow semantic cortex & episodic context (Layer 3) |
| **Selective State-Space Models (S4 / Mamba)** | Albert Gu, Tri Dao et al. (2021, 2023) | Continuous-time-inspired structured recurrences with input-dependent selection gates that compress arbitrarily long sequences into fixed-size hidden states in linear time. Bridges classical linear control state spaces with modern deep scaling. | Linear-time streaming sequence backbone |
| **Test-Time Training (TTT) & Titans** | Yu Sun et al. (2020, 2024); Ali Behrouz, Peilin Zhong & Vahab Mirrokni (2024/2025) | Replaces static hidden-state vectors with a *neural long-term memory module* whose weights update via gradient descent *at test time*, gated by surprise (prediction-error gradient) and adaptive weight decay. Directly introduces surprise-gated online plasticity into sequence models. | Surprise-gated online long-term neural memory |
| **PMAX (Predictability Maximization)** | Jürgen Schmidhuber & Daniel Prelinger (1993) | Unsupervised objective that discovers internal feature representations whose future or cross-part values are mutually predictable while preventing trivial collapse. Historical ancestor of modern non-generative latent predictive architectures. | Noise-filtering latent representation learning |
| **JEPA / I-JEPA / V-JEPA 2** | Yann LeCun (2022); Mahmoud Assran, Adrien Bardes et al. / Meta FAIR (2023–2025) | Predicts masked or future representations strictly inside an abstract *latent embedding space* rather than generating pixels, discarding unpredictable visual noise. `V-JEPA 2-AC` adds an action-conditioned predictor for zero-shot MPC robot planning, though deployed weights stay frozen. | Sensory noise-filtering front-end & covert rollout |
| **Latent World Models (World Models / Dreamer / TD-MPC2)** | Schmidhuber (1990); Ha & Schmidhuber (2018); Danijar Hafner et al. (2019–2023); Nicklas Hansen et al. (2024) | Learns compact recurrent latent dynamics and reward predictors from experience, then trains policies or plans via imagination rollouts inside latent space. Greatly improves sample efficiency but struggles under abrupt physical non-stationarity. | Offline replay & imagination / sleep consolidation |
| **Live Multimodal VLMs** | Alayrac et al. (Flamingo, 2022); Driess et al. (PaLM-E, 2023); Gemini Live / GPT-4o Realtime (2024–2026) | Autoregressive vision-language models processing continuous video/audio streams at ~1–5 Hz to narrate scenes, reason semantically, and propose high-level plans. High latency, passive grounding, and zero runtime weight plasticity. | Asynchronous semantic advisor (Layer 3) |
| **Thousand Brains / Monty Architecture** | Jeff Hawkins, Marcus Lewis, Niels Leadholm & Viviane Clay (2019, 2025/2026) | Networks of independent cortical-column-like learning modules that actively move narrow sensors over reference frames, learn local 3D object models via local updates, and reach consensus through lateral voting. | Distributed active-sensing perception & voting |

### 1.7 Modern Robotics & Embodied Foundation Control

| Technique | Creator(s) & Era | What It Does | Candidate Role in Agency |
| :--- | :--- | :--- | :--- |
| **LLM-Based Robotic Control (SayCan / Code as Policies / VoxPoser)** | Michael Ahn et al. (2022); Jacky Liang et al. (2023); Wenlong Huang et al. (2023) | Uses frozen LLMs/VLMs to compose pre-built low-level robotic skill primitives, synthesize executable control code, or project 3D value/affordance maps for motion planners. Separates semantic reasoning from real-time physics, but cannot learn new low-level physics online. | Asynchronous goal biasing & skill composition |
| **Action Chunking with Transformers (ACT)** | Tony Z. Zhao, Chelsea Finn et al. (2023) | Predicts short open-loop sequences (*chunks*) of future continuous robot actions from camera observations using a CVAE-Transformer, reducing compounding imitation error. Still relies on offline teleoperation demonstrations and frozen weights. | Short-horizon motor chord representation |
| **Diffusion Policy** | Cheng Chi, Shuran Song et al. (2023) | Formulates visuomotor control as conditional denoising diffusion over continuous action sequences, cleanly capturing multimodal demonstration distributions (e.g., going left *or* right around an obstacle). Frozen at deployment and computationally heavy for kHz reflexes. | Multimodal skill prior / generative motor bank |
| **Vision-Language-Action Models (VLA: RT-2 / OpenVLA / $\pi_0$)** | Anthony Brohan et al. (2023); Moo Jin Kim et al. (2024); Kevin Black et al. / Physical Intelligence (2024/2025) | Fine-tunes web-pretrained VLMs to emit robot actions directly—either as discretized action tokens (RT-2, OpenVLA) or via a high-rate continuous flow-matching action expert ($\pi_0$, ~50 Hz). Transfers web semantics cleanly, but remains frozen off-manifold with zero intrinsic homeostasis. | Pretrained semantic-to-motor initializer |
| **Large Behavior Models (LBMs)** | Toyota Research Institute (TRI) & Boston Dynamics (TRI LBM Team, 2025/2026) | Scales multi-task, cross-embodiment diffusion/flow imitation policies across massive dexterous manipulation datasets to yield generalist visuomotor foundation controllers. Strong interpolation inside the demo manifold, brittle when physics shifts outside it. | Bootstrapped motor prior above plastic loops |
| **Sim-to-Real Domain Randomization & RMA** | Josh Tobin et al. (2017); Ashish Kumar, Jitendra Malik & Deepak Pathak (2021) | Trains policies across randomized physics parameters plus an online adaptation module (*Rapid Motor Adaptation*) that infers latent terrain/friction extrinsics in real time from recent proprioceptive history. Delivers fast zero-gradient online adaptation for known perturbation axes. | Fast proprioceptive regime inference |
| **Visuomotor & Tactile Closed-Loop Servoing** | François Chaumette & Seth Hutchinson (2006); modern optical tactile sensors (GelSight / Digit) | Tightly couples visual or high-resolution tactile feedback directly into continuous velocity/force error minimization without global 3D scene reconstruction. Provides grounded local contact responsiveness. | Polarized sensory closed-loop control |
| **Whole-Body Hierarchical QP Control** | Sentis & Khatib (2005); Kuindersma et al. (Atlas); Modern Humanoid WBC | Solves prioritized torque/acceleration optimization at 200–1000 Hz balancing contact friction cones, balance, and task objectives simultaneously. Requires an accurate rigid-body physics model. | High-rate physical chassis coordination |
| **Neuromorphic & Mixed-Signal Analog Control** | Carver Mead (1990); Giacomo Indiveri; SpiNNaker / Loihi | Implements continuous-time neurons, event-based vision (DVS), and local three-factor synaptic updates directly in subthreshold CMOS or memristive hardware. Enforces real physical dynamics, sub-watt power, and hardware-native timescales. | Ultimate anti-cheat physical substrate |

---

## Part 2 — What an Active Learner Must Have (Primitives vs. Emergent Properties)

Before mapping living organisms, we need a strict functional checklist distinguishing **structural primitives** (mechanisms that must actually exist in the substrate) from **emergent composite properties** (phenomena that arise automatically when primitives interact across timescales).

### 2.1 The 8 Non-Negotiable Primitives of Living Active Agency

1. **Individuation & Semi-Permeable Boundary (Autopoiesis / Markov Blanket):** A physical or topological separation between internal states and external world, with selective gated channels—high enough boundary impedance to prevent internal state from dissolving into environmental noise, yet open enough to exchange energy and information.
2. **Metabolism & Precariousness (Intrinsic Stakes):** Internal viability variables $h(t)$ (energy, osmotic pressure, thermal integrity, damage) that *continuously decay* toward fatal failure unless the system acts. Without thermodynamic drift, an agent has no reason to initiate behavior when unprompted.
3. **Homeostasis & Predictive Allostasis (Viability Regulation):** Coupled negative-feedback loops defending viable bounds reactively (homeostasis) and, once slow memory exists, shifting setpoints or behaviors *in advance* of predicted depletion or danger (allostasis).
4. **Endogenous Action Generation & Active Sensing (Efference Copy):** A continuously running self-actuated motor/exploratory baseline whose commands inform local forward predictors so the organism distinguishes self-caused sensory change from external perturbations.
5. **Multi-Timescale Memory Spectrum:** Coupled dynamical degrees of freedom spanning at least three nested relaxation regimes—**fast reactive transients** (ms–s, immediate sensorimotor state), **intermediate working/eligibility persistence** (s–min, active context and credit tags), and **slow structural persistence** (hr–lifetime, remodeled weights, morphology, or gene expression)—separated by gated impedance or consolidation barriers so fast noise does not overwrite slow competence.
6. **Local Plasticity & Event-Driven Credit Assignment:** A physical mechanism that tags *which* internal pathways participated in recent sensing/acting and converts those tags into lasting parameter updates *only* when gated by a viability-relevant external or internal consequence.
7. **Independent Yet Physically Coupled Internal Subsystems (The Starfish Principle):** Semi-autonomous local loops (metabolic pathways, pseudopod patches, tentacles, limbs, sensory turrets, habit circuits) that run asynchronously on local information while bound together by a shared body chassis and low-dimensional global broadcast signals.
8. **Plasticity Preservation & Homeostatic Stability:** Regulatory mechanisms (synaptic scaling, saturation bounds, decay/forgetting, unit recycling) preventing coupled plastic loops from drifting into chaotic oscillations, frozen saturation, or catastrophic forgetting.

### 2.2 Emergent Composite Phenomena: Why Emotions Are Not a Module

A core mistake in classical AI is treating **emotions, attention, curiosity, habits, and planning** as isolated software modules. When you build the 8 primitives above into a coupled multi-timescale system, these phenomena emerge as **macroscopic coordination regimes**:

```mermaid
flowchart TD
    MET["Metabolism & Precariousness (Drifting h_t)"] --> ALLO["Allostatic Prediction Error (Expected vs Actual Viability)"]
    LTM["Slow Long-Term Memory (Prior Niche Statistics & Trauma/Success)"] --> ALLO
    SUB["Competing Independent Subsystems (Fast Limb / Sensor / Habit Loops)"] --> CONF["Cross-Timescale Conflict & Uncertainty"]
    ALLO --> BROAD["Low-Dimensional Broadcast Modulators (Gain / Precision / Horizon / Exploration)"]
    CONF --> BROAD
    BROAD --> EMO["EMERGENT EMOTION / AFFECT (Macroscopic Policy & Plasticity Regime)"]
    EMO -- "Modulates thresholds & curves (S / Inv-U / U / W)" --> SUB
    EMO -- "Gates consolidation & tagging" --> LTM
```

| Emergent Property | Underlying Primitive Combination | Functional Job in Survival | Concrete Expression in the 4-Layer Architecture |
| :--- | :--- | :--- | :--- |
| **Emotion / Core Affect** | **Metabolism ($h_t$)** + **Slow Long-Term Memory (allostatic priors)** + **Competing Multi-Timescale Subsystems** | Compresses high-dimensional bodily state, niche history, and subsystem disagreement into a *few global broadcast scalars* (arousal, valence, patience, urgency) that instantaneously re-tune every autonomous subsystem into a coherent whole-body strategy (e.g., *fear* = narrow precision + high motor gain + fast threat consolidation; *frustration* = suppress failing habit + widen exploratory U/W-curve sweep). | Layer 1's plastic `S / Inv-U / U / W` curves converting internal drives + Layer 0 surprise into `DA, NE, ACh, 5-HT`. |
| **Curiosity / Epistemic Drive** | **Active Efference Copy** + **Learning-Progress Detection** + **Homeostatic Margin** | When metabolic danger is low (safe margin) or direct exploitation is blocked (frustration), weights epistemic uncertainty positively so the agent probes affordances *before* needing them in a crisis. | U-curve eye scan + W-curve detour valley overriding local deceptive scent. |
| **Attention** | **Sensory Polarization** + **Precision Weighting** + **Active Sensing** | Dynamically reallocates limited sensorimotor bandwidth and plasticity gates toward the single highest-value or highest-surprise channel among parallel competitors. | Active eye turret (Layer 0c) + ACh Inverted-U precision gain. |
| **Habits & Skills** | **Affordance Competition** + **Three-Factor Plasticity** + **Slow Consolidation** | Compresses repeatedly successful multi-appendage coordination chords into low-energy, fast-recall attractors that run without slow top-down deliberation. | Layer 2's unlabeled prototype/Hopfield skill slots (`#01..#N`). |
| **Planning (Covert Behavior)** | **Efference Copy Forward Models** + **Top-Down Sensory Actuation** + **Motor Output Gating** | Runs sensorimotor skill chains internally while gating off overt torque, letting simulated sensory outcomes trigger Layer 1's somatic/affective evaluation before risking the physical body. | Layer 3 / Layer 2 covert probing + offline sleep replay. |

> [!TIP]
> **Mechanistic hypothesis on emotion:** Combining *slow long-term memory + metabolism + multi-timescale interacting internal systems* naturally yields affective control regimes, matching modern interoceptive neuroscience (Barrett & Simmons, 2015; Seth & Friston, 2016; Pezzulo et al., 2015). Emotion is not "decorating an agent with feelings"; it is **nature's low-bandwidth broadcasting protocol for aligning independent co-attached subsystems around long-horizon metabolic survival.**

---

## Part 3 — Systems Biology Platform: 10 Tiers of Living Agency

Now let's use systems biology as an evolutionary ladder—from **Viruses** (boundary control) to **Mammals**—dissecting real biological mechanisms and proposing an **explicit equivalent architecture assembled from Part 1's technique pool** at each tier.

### 3.1 Master Cross-Scale Matrix

| Tier & Model Organism | Metabolism & Stakes | Memory Timescales | Co-Attached Subsystems | Emergent Affect / Regime | Primary Credit Assignment & Plasticity Mechanism | Closest Techniques from Part 1 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **0. Virus** (*Phage $\lambda$*) | None (host hijacked) | Genetic bistable switch only | None | None | **Evolutionary selection only** (zero lifetime learning) | Frozen policy + 1-bit finite state toggle |
| **1. Minimal Cell** (*Mycoplasma* / Protocell) | Yes (ATP / osmotic) | Fast metabolic + slow GRN / epigenetic | Coupled metabolic pathways | None (pure homeostasis) | **Homeostatic feedback + slow gene-regulatory hysteresis** (transcriptional memory) | Autopoiesis + Negative Feedback + Bistable Toggle |
| **2. Bacterium** (*E. coli*) | Yes (energy taxis) | ~0.1 s phosphorylation + ~1–10 s receptor methylation | Multiple independent flagellar motors sharing one body | None (proto-valence: attractant vs. repellent) | **Integral feedback adaptation (`CheR/CheB`)** — remembers baseline concentration to compute $dC/dt$ (no associative credit yet) | Integral Feedback + Extremum Seeking Control (Run-and-Tumble) |
| **3. Hunting Amoeba** (*Amoeba proteus*, *Dictyostelium*, *Stentor*) | Yes (phagocytosis / ATP / TORC) | ~1 s Ras/actin + ~10–60 s cell polarity + ~44 min conditioned migration | Local membrane/cytoskeleton patches competing around one cell | Proto-urgency & escalation (*Stentor* avoidance hierarchy; starvation aggregation flip) | **LEGI directional bias + intracellular molecular/metabolic associative conditioning** (De la Fuente et al., 2019; Fernando et al., 2009) | Excitable CPG/PRC + LEGI + Bistable Working Memory + Intracellular 3-Factor GRN/Kinase |
| **4. Slime Mold** (*Physarum polycephalum*) | Yes (distributed cytoplasmic nutrient transport) | ~1–2 min shuttle oscillations + hours morphological tubes + months dormant chemical uptake | Thousands of coupled contractile vein oscillators | Hunger-modulated exploration vs. exploitation | **Morphological flow-shear credit assignment** (Kramar & Alim, 2021) + **circulating internalized chemical memory** (Boussard et al., 2019) | Physical Reservoir Computing + Adaptive Conductance Graph + Circulating State |
| **5. Nematode** (*C. elegans*, 302 neurons) | Yes (gut metabolic signals / insulin) | Seconds (sensory adaptation) + hours (starvation-paired chemotaxis reversal) | Sensory neurons, ventral/dorsal motor CPGs, pharynx | Starvation vs. satiation behavioral valence inversion | **Single-neuron intracellular coincidence (`INS-1/PI3K` vs. `Gq/DAG/PKC-1` in ASER)** flips synaptic output sign from attraction to avoidance | Neuromodulated Braitenberg/CPG + Homeostatic Sign-Flipping Plasticity |
| **6. Sea Slug** (*Aplysia*, ~20k neurons) | Yes (nociception + feeding drive) | Min (STF: PKA phosphorylation) + days/weeks (LTF: CREB + CPEB structural growth) | Gill/siphon reflex circuits + feeding CPG | Sensitization (proto-arousal / defensive alertness) | **Canonical molecular coincidence detector:** presynaptic $\text{Ca}^{2+}/\text{CaM}$ trace $\times$ `5-HT` broadcast on adenylyl cyclase (`AC-AplA`) + anti-drift `AC-AplC` | Explicit 3-Factor Plasticity + Cascade Synaptic Consolidation |
| **7. Insect** (*Drosophila*, ~100k neurons) | Yes (octopamine, dopamine, insulin, NPF hunger peptides) | Sec (short-term $\gamma$-lobe) + hr (mid-term) + days (long-term $\alpha/\beta$-lobe) | Innate Lateral Horn vs. learned Mushroom Body + thoracic leg CPGs | Hunger-gated risk tolerance, persistent aggression/escape states | **Sparse Expansion (Kenyon Cells) + Compartmentalized 3-Factor `KC→MBON` Plasticity gated by `DANs`** + `MBON→DAN` feedback (second-order TD!) | Subsumption + Random Sparse Expansion + Compartmentalized e-prop / TD Chaining |
| **8. Cephalopod** (*Octopus*, ~500M neurons) | Yes (predatory drive, camouflage/threat arousal) | Arm local adaptation + Vertical Lobe LTP (short-to-long-term consolidation) | **8 semi-autonomous arms** (3/5 of all neurons!) + optic lobes + central brain | Fear/camouflage bursts, exploratory play, frustrative tactic switching | **Hierarchical Starfish Control:** Local arm PRC/brachial ganglia execute reflexes; central Vertical Lobe uses sparse expansion + LTP to gate *learning rate* and strategy | Soft Morphological PRC + Co-Attached Decentralized Loops + Expansion-Layer Associative LTP |
| **9. Mammal** (Mouse / Human, $10^8$–$10^{11}$ neurons) | Yes (hypothalamic homeostatic + endocrine allostasis) | ms (spinal) + s (working/BTSP) + min–hr (silent traces / STC) + lifetime (neocortical structural) | Spinal CPGs + Cerebellum + Basal Ganglia + Hippocampus + Neocortex | Full constructed emotions & allostatic moods (fear, frustration, curiosity, patience) | **Multi-Stage Credit Cascade:** Efference-copy cerebellar error + Striatal 3-factor DA + Hippocampal BTSP & silent-trace burst replay + Sleep consolidation | Full 4-Layer Nested Stack + CLS + BTSP/STC + Active Interoceptive Allostasis |

---

### 3.2 Tier-by-Tier Architectural Dissection

#### Tier 0 — Virus (Bacteriophage $\lambda$): *The Frozen-Policy Control Baseline*
- **Biological Reality:** A bacteriophage has no metabolism, no active sensing, and no runtime plasticity. Once its DNA enters a host *E. coli* cell, a tiny two-gene mutually inhibitory circuit (`cI` vs. `Cro`) reads host stress signals and snaps into one of two irreversible states: *lysis* (replicate and burst) or *lysogeny* (integrate silently).
- **Proposed Architecture:** **Frozen Threshold Classifier + 1-Bit Bistable Latch.**
- **Lesson for AI:** Today's deployed frozen VLMs/VLAs with hard-coded conditional wrappers live structurally close to Tier 0–1 (vastly richer static mapping, but *zero intrinsic metabolic stakes* and *zero weight plasticity* during their lifetime—adaptation only happens offline on an evolutionary/retraining timescale).

#### Tier 1 — Minimal Metabolic Cell (Protocell / *Mycoplasma*): *Where Agency Begins*
- **Biological Reality:** A lipid membrane encloses an autopoietic chemical network that imports nutrients, pumps ions, repairs proteins, and maintains osmotic/pH viability. Slow gene-regulatory circuits (like the *lac* operon) keep recent metabolic states active across minutes-to-hours via protein-concentration hysteresis (*epigenetic/transcriptional memory*).
- **Proposed Architecture:** **Autopoietic Boundary (High-Z Membrane) + Negative Feedback Homeostasis + Slow Hysteretic Parameter Bank (GRN Toggle Switches).**
- **Lesson for AI:** The moment a system has **precariousness** (it dies if internal variables drift too far) and **boundary impedance** (retaining internal chemical concentrations against external dilution), external molecules automatically acquire *meaning* (valence = nutrient vs. toxin).

#### Tier 2 — Bacterium (*Escherichia coli*): *Integral Feedback & Extremum Seeking*
- **Biological Reality:** *E. coli* is too small (~2 $\mu$m) to measure spatial chemical gradients across its body length; instead, it compares concentration *over time*. Multiple independent flagella either spin counter-clockwise (bundling to swim straight: **run**) or clockwise (flying apart to reorient randomly: **tumble**).
  - **Fast Path (~0.1 s):** Ligand binding inhibits kinase `CheA`, lowering `CheY-P` and suppressing tumbles (extend run when chemical rises).
  - **Slow Memory Path (~1–10 s):** Enzyme `CheR` slowly methylates inactive receptors at a constant rate while `CheB-P` demethylates *only active* receptors. As Barkai & Leibler (1997) and Yi et al. (2000) proved, this implements exact **robust integral feedback control**: receptor methylation integrates the error between current activity and a fixed internal setpoint, subtracting out background concentration across **5 orders of magnitude**!
- **Proposed Architecture:** **Extremum Seeking Control (Biased Random Walk) + Fast Proportional-Derivative Sensor Loop + Slow Integral-Feedback Baseline Subtractor.**
- **Lesson for AI:** *E. coli* reveals **Invariant #1 & #2**: never wait for a command to move (always run an endogenous stochastic motor generator), and always couple a **fast sensory sensor** to a **slower opposing integrator** so behavior responds to *relative temporal change / surprise*, not absolute input magnitude.

---

#### Tier 3 — Hunting Amoeba (*Amoeba proteus*, *Dictyostelium discoideum*, & Ciliate *Stentor roeseli*): *Deep Dive*

Examining an **amoeba's hunting lifecycle**—alongside empirical studies of unicellular plasticity and associative conditioning—reveals a remarkably clean architectural blueprint for embodied continual learning without a single neuron.

##### A. The Hunting Amoeba Lifecycle (Step-by-Step Control Loop)
Watch an *Amoeba proteus* or *Dictyostelium* hunting bacteria or ciliates in a chaotic pond:

1. **Endogenous Exploration Without a Prompt (Coupled Excitable Oscillator):** Even in completely uniform buffer with *zero* prey cues, the cell's cortical membrane spontaneously generates ~6–9 localized patches of activated `Ras-GTP` and branched `F-actin` (`Arp2/3`) per minute (van Haastert et al., 2017). These mutually exciting biochemical patches drive rhythmic, alternating **pseudopod splitting** (a persistent zig-zag search walk)—the cell's built-in **CPG / Physical Reservoir**.
2. **Directional Gradient Biasing via LEGI (Local Excitation, Global Inhibition):** Prey leak chemotactic peptides that bind uniformly distributed GPCRs across the amoeba's membrane. Rather than computing a geometric vector, the cell runs **LEGI** (Devreotes / Levchenko / Meinhardt):
   - **Fast, membrane-bound Local Excitation (`Ras-GTP` → `PI3K` → `PIP3`):** Amplifies excitability *strictly on the side facing higher prey concentration*.
   - **Slower, fast-diffusing Global Inhibition (cytosolic inhibitor + membrane tension):** Broadcasts the spatial average across the whole cell, suppressing competing pseudopods on the flanks and rear.
   - *Crucial insight:* The chemical cue does **not** construct locomotion from scratch; it simply *tilts the firing probability* of the already-running endogenous Ras/F-actin excitable system!
3. **Working Memory via Cytoskeletal Polarity (Front–Back Mutual Antagonism):** Once a leading edge forms (`PIP3` + `F-actin` front vs. `PTEN` + contractile `Myosin-II` rear), slow-relaxing structural polarity holds the chase heading for tens of seconds even if the prey's scent plume breaks up or goes transiently flat—**working memory encoded directly in spatial phase separation and cortical impedance**.
4. **Active Contact & Phagocytic Engulfment (Mechanical Bifurcation):** When the leading pseudopod physically touches prey, local mechanosensory/receptor binding triggers a phase transition from *single-tip locomotion* to a **twin-pseudopod phagocytic cup** (`sol-gel` cytoplasmic streaming + actin collar closure) that wraps around the prey, pinches off a food vacuole, fuses with lysosomes, and releases metabolic ATP.
5. **Metabolic Regime Switching:** Internal energy state (`ATP`, `TORC`, `cAMP`) acts as a slow global gain rail. When well-fed, excitability drops and locomotion slows; when moderately hungry, pseudopod frequency and sensory gain rise; in *Dictyostelium*, prolonged starvation flips a global genetic/biochemical regime switch—turning solitary hunters into a collective `cAMP`-pulsing multicellular slug!

```mermaid
flowchart TD
    ENV["Pond Niche: Turbulent Prey Peptides + Mechanical Contact"] --> GPCR["Uniform Surface GPCRs (Polarized Chemical/Tactile Sensors)"]
    GPCR --> LEGI_E["Fast Local Excitation: Ras-GTP / PI3K / PIP3 (Local Patch)"]
    GPCR --> LEGI_I["Diffusible Global Inhibition: Cytosolic Inhibitor + Membrane Tension"]
    LEGI_E --> OSC["Coupled Excitable Ras / F-Actin Oscillator (Spontaneous Pseudopod Generator)"]
    LEGI_I -- "Suppresses competing sides" --> OSC
    OSC <--> POL["Front-Back Polarity Memory: PIP3 Front vs PTEN/Myosin-II Rear (10-60s Hysteresis)"]
    OSC --> ACT["Sol-Gel Cytoplasmic Flow & Phagocytic Cup Engulfment"]
    ACT --> MET["Food Vacuole -> Digestion -> ATP / TORC Metabolic Core"]
    MET -- "Slow Global Gain & Regime Switch (Hunger / Satiety / Starvation)" --> OSC
    MET -- "Outcome Signal (Metabolic / Peptide Valence)" --> PLAST["Intracellular Associative Plasticity (Kinase / Metabolic / Cytoskeletal Trace)"]
    GPCR -- "Recent Stimulus Trace (CS / Electric Field / Cue)" --> PLAST
    PLAST -- "Persistent Directional Bias (~44 min)" --> POL
```

##### B. Landmark Studies on Amoeba Plasticity & Single-Cell Credit Assignment
Four empirical and theoretical findings illuminate how unicellular organisms update behavior from external events without synapses:

1. **Associative Conditioning in *Amoeba proteus* (De la Fuente et al., 2019, *Nature Communications*; Carrasco-Pujante et al., 2021, *Frontiers in Microbiology*):**
   - *Experiment:* Normally, *Amoeba proteus* migrates strongly toward the cathode (negative pole) in a mild DC electric field. Researchers paired the **anodal (positive) electric field** (conditioned stimulus, CS) with a food-associated **chemotactic peptide `nFMLP`** (unconditioned stimulus, US).
   - *Result:* After conditioning, **78%+ of individual amoebae reversed their migratory behavior** and persistently crawled toward the anode even when the peptide was removed—retaining this newly acquired associative preference for **44 minutes on average** (and replicated in *Metamoeba leningradensis* and *Amoeba borokensis*).
   - *Epistemic Status:* The behavioral effect has been replicated across three species by this group and is widely cited as strong evidence for unicellular associative memory, though the exact intracellular engram remains an open research question (hypothesized to involve persistent metabolic/metabolic-network attractors, post-translational kinase states, and cytoskeletal reorganization).
2. **Molecular Circuits for Single-Cell Associative Learning (Fernando et al., 2009, *J. R. Soc. Interface*; Gershman et al., 2021, *eLife*; Gershman, 2022; Biswas, Manicka & Levin, 2023):**
   - Shows mathematically and biochemically *how* a single cell without synapses assigns credit between two external events: an **intracellular signaling cascade** (phosphorylation cycle or gene-regulatory network) acts as an exact **biochemical Hebbian / 3-factor AND-gate**.
   - Event $A$ (CS) leaves a decaying phosphorylated protein or $\text{Ca}^{2+}$/transcription-factor trace; if Event $B$ (US / metabolic consequence) arrives before that trace decays, their coincidence activates a slow enzyme or bistable transcriptional toggle switch that persistently upregulates the receptor/effector link from $A$ to the motor response!
3. **Single-Cell Hierarchical Decision Escalation (*Stentor roeseli* — Jennings, 1906; replicated by Dexter, Prabakaran & Gunawardena, 2019, *Current Biology*):**
   - When repeatedly poked with irritating carmine beads, the single-celled sessile ciliate *Stentor roeseli* does not merely habituate or execute one fixed reflex. It escalates through a **four-tier behavioral hierarchy**: **(1) bend away $\to$ (2) reverse ciliary beating $\to$ (3) contract whole body $\to$ (4) detach and swim away** (with contraction vs. detachment behaving like an internal stochastic coin flip!).
   - *Architectural Meaning:* Even a single cell maintains a **slowly integrating internal frustration/irritation variable** that drives **Ashby-style ultrastable regime switching** when cheap local policies fail—conceptually identical to Layer 1's frustration-driven W-curve escape!

- **Proposed Architecture for Tier 3 (Hunting Amoeba):** **Coupled Excitable Spatial Oscillators (Local PRC/CPG Patches) + LEGI (Local Positive Feedback + Global Mean-Field Inhibition) + Front-Back Bistable Working Memory + Metabolic Gain Rail + Intracellular Biochemical Coincidence Gate.**

---

#### Tier 4 — Giant Amoebozoan / Slime Mold (*Physarum polycephalum*): *The Body IS the Credit-Assignment Memory*
- **Biological Reality:** *Physarum polycephalum* is a macroscopic single multinucleate cell forming a living hydraulic network of contractile actomyosin veins that shuttle cytoplasm back and forth every ~1–2 minutes. It solves mazes, approximates Steiner/Tokyo-rail graphs (Tero et al., 2010), and exhibits stimulus-specific **habituation** (Boisseau, Vogel & Dussutour, 2016) that transfers to naive individuals upon cytoplasmic fusion (Vogel & Dussutour, 2016) and survives month-long dormancy via **circulating internalized repellent** (Boussard et al., 2019).
- **How It Assigns Credit Without Neurons (Kramar & Alim, 2021, *PNAS*):**
  - When the network encounters a food source, nutrient absorption locally releases a **softening signaling chemical** carried along the veins by internal shuttle-streaming flows.
  - Veins carrying high fluid flow toward the nutrient receive concentrated softening agent + high wall shear stress, causing them to **dilate permanently** (lower hydraulic resistance), while unused veins stiffen and shrink.
  - Because future migration is driven by cytoplasmic flow through this tube hierarchy, **the physical diameter of every vein simultaneously stores spatial memory AND executes the updated foraging policy!**
- **Proposed Architecture:** **Physical Reservoir Computing (Coupled Peristaltic Flow Oscillators) + Local Shear-Gated Adaptive Conductance Plasticity ($\dot{D}_{ij} \propto f(|Q_{ij}|, c_{\text{soft}}) - \gamma D_{ij}$) + Circulating Global Chemical State.**
- **Lesson for AI:** Credit assignment does not even require separate "weights" and "activations"! Any physical substrate where **activity (flow $Q_{ij}$) $\times$ outcome broadcast (softening factor $c_{\text{soft}}$) remodels slow structural impedance (tube diameter $D_{ij}$)** automatically performs local continual learning!

---

#### Tier 5 — Nematode (*Caenorhabditis elegans*): *Metabolic Sign-Flipping Inside a Single Sensory Neuron*
- **Biological Reality:** With exactly 302 neurons and a mapped connectome, *C. elegans* crawls via sinusoidal CPG waves and performs both *klinokinesis* (biased pirouette turns, like *E. coli*) and *klinotaxis* (steering head sweeps directly up gradients).
- **How Plasticity Assigns Credit to Hunger/Food (Tomioka et al., 2006; Kunitomo et al., 2013):**
  - *C. elegans* is attracted to the salt (`NaCl`) concentration where it was fed, and *avoids* salt concentrations paired with **starvation**.
  - Shockingly, this valence reversal happens largely inside a **single taste sensory neuron (`ASER`)**:
    - External salt activates receptor `GCY-22` inside `ASER`.
    - Simultaneously, internal nutritional state broadcasts **insulin-like peptide (`INS-1`)** from interneurons/gut onto `ASER`.
    - Inside `ASER`, the balance between **`Gq / DAG / PKC-1`** (attractive drive) and **`Insulin / PI3K`** (starvation aversive drive) modulates presynaptic glutamate release polarity onto downstream interneurons—literally **flipping the behavioral sign of the same external cue based on metabolic outcome!**
- **Proposed Architecture:** **Spinal-Like Sinusoidal CPG + Active Head-Sweep Gradient Servo + Homeostatic Neuromodulatory Sign-Gating (`INS-1/PI3K` vs. `DAG/PKC-1`) inside Polarized Sensory-to-Motor Synapses.**
- **Lesson for AI:** Early nervous systems didn't bolt on a giant cognitive planner; they wired **global metabolic state directly into the synaptic gain and sign of peripheral sensory neurons** so the same physical stimulus drives approach when rewarded and avoidance when starved.

---

#### Tier 6 — Sea Slug (*Aplysia californica*): *The Molecular Coincidence Detector & Timescale Ratchet*
- **Biological Reality:** Eric Kandel's Nobel-winning dissection of the gill-withdrawal reflex (~20,000 large neurons) exposed the exact molecular engine of associative credit assignment:
  - **Local Activity Trace:** Touching the siphon triggers action potentials in the sensory neuron, flooding its presynaptic terminal with $\text{Ca}^{2+}$ / calmodulin (decays over seconds).
  - **Global/Nociceptive Broadcast:** Tail shock activates facilitatory interneurons releasing **serotonin (`5-HT`)**.
  - **Physical Coincidence AND-Gate (`AC-AplA` + `AC-AplC`, Lin, Cohen, Abrams et al., 2010, *PNAS*):** Presynaptic adenylyl cyclase isoform `AC-AplA` is *synergistically* activated only when $\text{Ca}^{2+}/\text{CaM}$ (activity trace) coincides with `5-HT` (outcome broadcast), spiking `cAMP → PKA`! Crucially, a companion isoform **`AC-AplC`** is *inhibited* by $\text{Ca}^{2+}$ alone—actively canceling non-associative drift when sensory spikes occur *without* `5-HT`!
  - **The Consolidation Ratchet:** A single pairing produces minutes-long Short-Term Facilitation (covalent PKA phosphorylation). Repeated pairings send `PKA/MAPK` to the nucleus to activate **`CREB-1`** transcription (building new physical synaptic boutons) and activate self-sustaining prion-like **`CPEB`** at tagged synapses for weeks-long Long-Term Memory!
- **Proposed Architecture:** **3-Factor Synaptic Plasticity ($\Delta w \propto e_{\text{Ca}^{2+}} \cdot m_{\text{5-HT}}$) + Dual-Channel Anti-Drift Gate (`AC-AplA` minus `AC-AplC`) + 2-Stage Fast-Labile / Slow-Structural Consolidation Ratchet (Benna-Fusi Cascade).**

---

#### Tier 7 — Insect (*Drosophila melanogaster* / Honeybee): *Sparse Expansion + Compartmentalized 3-Factor TD*
- **Biological Reality:** Insects run two parallel pathways from the Antennal Lobe (`AL`) onto descending premotor circuits:
  1. **Innate Subsumption Path (`AL → Lateral Horn`):** Hardwired fast approach/avoidance reflexes.
  2. **Plastic Associative Path (`AL → Mushroom Body`):** ~50 olfactory projection channels randomly expand into ~2,000 ultra-sparse **Kenyon Cells (`KCs`)** (high-dimensional pattern separation). KC axons run parallel across **15 discrete anatomical compartments**, synapsing onto **Mushroom Body Output Neurons (`MBONs`)** that vote for approach vs. avoidance.
  - **Compartmentalized 3-Factor Credit Assignment:** Each compartment is innervated by a specific **Dopaminergic Neuron (`DAN`)** carrying distinct valence/timescale teaching signals (e.g., fast short-term sugar reward vs. slow long-term aversive shock). Coincident `KC` $\text{Ca}^{2+}$ trace + `DAN` dopamine activates *Rutabaga* adenylyl cyclase, depressing or potentiating only that compartment's `KC→MBON` synapses!
  - **Second-Order Credit (Bootstrapping!):** Learned `MBONs` send **recurrent feedback directly back to `DANs`**! Once Odor A predicts sugar, Odor A's MBON drives DAN firing by itself—enabling **second-order conditioning** (Odor B → Odor A → sugar) and temporal-difference prediction error ($\delta_t$)! Meanwhile, hunger neuropeptides (`NPF` / insulin) gate which DANs and MBONs express behavior.

```mermaid
flowchart LR
    SENS["Olfactory / Visual Polarized Input (Antennal Lobe)"] --> LH["Lateral Horn (Fast Innate Reflexes)"]
    SENS --> KC["Mushroom Body Kenyon Cells (Sparse Random Expansion, ~2000 units)"]
    KC -- "Plastic KC-to-MBON Synapses (Rutabaga Ca2+ x DA Gate)" --> MBON["MBONs (Parallel Approach vs Avoidance Valence Votes)"]
    MET["Homeostatic State (Hunger / Sugar / Shock / NPF)"] --> DAN["Compartmentalized DANs (Fast STM vs Slow LTM Dopamine Broadcasts)"]
    DAN -- "3-Factor Compartmental Plasticity Gate" --> MBON
    MBON -. "Recurrent Feedback (TD Bootstrapping & 2nd-Order Credit)" .-> DAN
    LH --> PRE["Premotor / Thoracic CPG Control"]
    MBON -- "Learned Valence Bias" --> PRE
```

- **Proposed Architecture:** **Subsumption Parallelism (Innate + Plastic) + Sparse Random Feature Expansion (Cover's Theorem / Reservoir) + Multi-Timescale Compartmentalized 3-Factor `e-prop` + Recurrent Valence Bootstrapping (`MBON → DAN` TD Chaining).**

---

#### Tier 8 — Cephalopod (*Octopus vulgaris*): *Co-Attached Soft PRC + Dedicated Associative LTP Core*
- **Biological Reality:** An octopus has ~500 million neurons, **yet ~3/5 (~300M) live outside the central brain inside its 8 soft hydrostatic arms!**
  - **Peripheral Co-Attached Autonomy (Layer 0):** Each arm contains a linear chain of brachial and sucker ganglia (~40M neurons/arm) plus an inter-arm nerve ring plexus. An arm can locally execute reaching waves (using simplified stiffening-wave kinematic primitives), grasp, taste, retract from pain, and coordinate neighboring suckers *without waiting on the central brain*—a living realization of **Morphological Computation + Physical Reservoir Computing** (Hochner, 2012; Sumbre et al., 2001).
  - **Central Strategy & Vertical Lobe LTP (Layers 1–2):** The central supraesophageal brain does **not** micromanage joint angles (an arm has virtually infinite DOFs!). Instead, it sends high-level *target/strategy biases* and global modulatory signals (`5-HT`, `ACh`, `DA`) down the cerebro-brachial tract. Its **Vertical Lobe**—convergently evolved to look astonishingly like the insect Mushroom Body and mammalian Hippocampus!—expands sensory inputs across millions of tiny amacrine interneurons using **LTP** to rapidly adjust short-term learning rates and consolidate visual/tactile long-term memories (Shomrat, Zarrella, Fiorito & Hochner, 2008).

```mermaid
flowchart TD
    VL["Central Vertical Lobe (25M Amacrine Expansion + LTP Consolidation)"] <--> OPT["Optic Lobes & Basal Motor Strategy (Goal Biasing)"]
    OPT -- "Low-Dim Setpoint / Target Bias (Not Muscle Torques)" --> RING["Inter-Arm Commissural Ring Plexus"]
    MOD["Central Neuromodulators (5-HT / DA / ACh)"] --> RING
    RING <--> ARM1["Arm 1 Brachial + Sucker Ganglia (Local Soft PRC & Tactile Reflex)"]
    RING <--> ARM2["Arm 2 Brachial + Sucker Ganglia (Local Soft PRC & Tactile Reflex)"]
    RING <--> ARM8["Arms 3..8 (Semi-Autonomous Hydrostatic Loops)"]
    ARM1 <--> WORLD["Shared Soft Body + Reef World Physics"]
    ARM2 <--> WORLD
    ARM8 <--> WORLD
```

- **Proposed Architecture:** **Co-Attached Soft Physical Reservoirs (8 Independent Local Controllers) + Lateral Peer Coupling (Arm Ring) + Low-Dimensional Top-Down Setpoint Biasing + Sparse Expansion Associative LTP Memory Core.**
- **Lesson for AI:** This is nature's ultimate proof of the **Starfish Principle** (see [`README.md`](../README.md)): scaling up to high-DOF soft bodies works *only* when central memory stops micromanaging torques and delegates local kinematics to semi-autonomous co-attached peripheral loops.

---

#### Tier 9 — Mammal (Mouse / Primate): *The Full Nested Multi-Timescale Allostatic Stack*
- **Biological Reality:** Mammals retain *every single evolutionary layer beneath them* and add three decisive architectural upgrades:
  1. **Cerebellar Efference-Copy Forward Models (~50–200 Hz):** Dedicated expansion-layer supervised error-correcting predictors (Granule cells → Purkinje cells gated by Climbing-Fiber sensory prediction errors) that continuously calibrate body kinematics online.
  2. **Basal Ganglia Action-Selection & 3-Factor Habit Loops (~5–15 Hz):** Striatal medium spiny neurons run competing affordance channels gated by VTA dopamine TD-error ($\delta_t$), consolidating successful sensorimotor chords from flexible goal-directed loops (dorsomedial striatum) into fast habits (dorsolateral striatum).
  3. **Hippocampal–Neocortical Complementary Learning Systems + Long-Horizon Credit Bridges:**
     - **One-Shot Behavioral Binding (`BTSP`, Bittner et al., 2017):** Dendritic plateau potentials bind sequential experience across *seconds* in a single trial.
     - **10-Minute Silent Eligibility Traces + Awake Burst Replay (Brzosko, Paulsen et al., 2022, *eLife*; Frey & Morris, 1997):** Active CA1 ensembles set *silent NMDA-dependent eligibility tags* during exploration; minutes later, when reward arrives at the goal, **dopamine + sharp-wave ripple burst reactivation** of those recently active trajectories converts the silent tags into protein-synthesis-dependent LTP!
     - **Offline Sleep Consolidation & Prefrontal Covert Simulation (Buzsáki, 2019):** During sleep/rest, compressed hippocampal replay transfers structured regularities into slow neocortical weights; during wakefulness, prefrontal/allostatic circuits top-down actuate sensory/hippocampal representations to *simulate candidate trajectories covertly* before committing motor torque.

---

## Part 4 — Cross-Scale Trends, Fundamental Invariants & How Plasticity Assigns Credit

Stepping back across all 10 biological tiers—from *E. coli* to hunting amoebas to octopuses and mammals—**five fundamental architectural invariants** emerge. These are not optional heuristics; evolution independently converged on them across bacteria, protists, mollusks, insects, and vertebrates.

### 4.1 The 5 Universal Invariants of Living Agency

1. **Invariant 1 — Bias an Endogenous Oscillator (Action First, Perception Second):**
   *Every* motile organism runs an autonomous, metabolically powered exploratory motor generator (*E. coli* run-and-tumble $\to$ *Amoeba* spontaneous Ras/F-actin pseudopod splitting $\to$ *Physarum* shuttle streaming $\to$ *C. elegans* / *Drosophila* / mammalian spinal CPGs). External sensory streams never "compute actions from pixels"; they **tilt, inhibit, or steer** an already-running bodily dynamical system.
2. **Invariant 2 — Opposing-Timescale Adaptation (Differentiate the World):**
   From `CheR/CheB` methylation integral feedback in *E. coli*, to LEGI global inhibition in *Amoeba*, to Predictive Coding in mammalian cortex, living systems always pair a **fast excitatory sensory channel** with a **slower inhibitory baseline integrator**. This guarantees that internal signals represent *change and surprise* rather than raw static magnitude.
3. **Invariant 3 — Evolution Wraps, Never Replaces (Subsumption + Co-Attached Delegation):**
   *Drosophila* keeps the innate Lateral Horn underneath the plastic Mushroom Body; *Octopus* keeps 300M neurons in its arms underneath the Vertical Lobe; mammals keep spinal CPGs and brainstem drives underneath the cortex. Higher layers pass **low-dimensional setpoints, biases, and neuromodulatory gains**—never high-frequency raw torques.
4. **Invariant 4 — Sparse Expansion Before Associative Plasticity (Convergent Geometry!):**
   Once organisms need to bind *arbitrary* external cues to *specific* behavioral valences without crosstalk, evolution converged **three independent times** on the exact same circuit motif: **Sparse High-Dimensional Expansion $\to$ Plastic Readout Gated by Teaching Broadcast** — in Insect Mushroom Bodies (`Kenyon Cells`), Cephalopod Vertical Lobes (`Amacrine Cells`), and Vertebrate Cerebellum (`Granule Cells`) + Hippocampus (`Dentate Gyrus`)!
5. **Invariant 5 — Broadcast Valence as Multi-Subsystem Conflict Resolution (Origin of Emotion):**
   Whenever multiple semi-autonomous subsystems share one metabolically precarious body across multiple timescales, centralized micromanagement hits an information bottleneck. Low-dimensional broadcast modulators (`ATP/TORC`, `INS-1`, `5-HT`, `DA/NE/ACh`) solve this by shifting *all* local loops simultaneously into unified strategic regimes (forage, freeze, escalate, detour, consolidate).

---

### 4.2 The Universal 4-Stage Physical Credit Assignment Engine

This is the central question of continual embodied learning: **how living organisms update their own internal systems from specific external events, without global backpropagation through time.**

Across every single learning tier—molecular, morphological, invertebrate, and mammalian—credit assignment follows the **exact same 4-stage physical cascade**:

```mermaid
flowchart LR
    S1["Stage 1: Local Causal Tag / Eligibility Trace e_i(t) (Fast -> Medium Decay)"] --> S3["Stage 3: Physical Coincidence AND-Gate (Delta Theta ~ Tag x Broadcast - Anti-Drift)"]
    S2["Stage 2: Outcome / Viability Broadcast delta(t) (Metabolic, Nociceptive, TD, or Surprise)"] --> S3
    S3 --> S4["Stage 4: Multi-Timescale Consolidation Ratchet (Labile -> Tagged -> Slow Structural Impedance)"]
    S4 -. "Recurrent Predictor Feedback (Bootstrapping / 2nd-Order Credit)" .-> S2
    S4 -. "Awake Burst / Offline Replay Reactivation" .-> S1
```

#### How Each Stage Realizes Physically Across the Ladder of Life

| Credit Stage | *Physarum* (Morphological) | *Amoeba* / Single Cell (Biochemical) | *Aplysia* / *Drosophila* (Simple Neural) | Mammal (Full Multi-Timescale) |
| :--- | :--- | :--- | :--- | :--- |
| **1. Local Activity Tag (`e_i`)** | Local wall shear stress along active flow veins | Phosphorylated kinase / local `Ras` / $\text{Ca}^{2+}$ trace | Presynaptic $\text{Ca}^{2+}/\text{CaM}$ trace at active synapse (s) | Millisecond STDP + **Seconds-scale BTSP** + **10-min silent NMDA synaptic tag** |
| **2. Outcome Broadcast (`δ`)** | Nutrient-released softening factor carried by cytoplasmic stream | Metabolic `ATP/TORC` shift or peptide US signal | `5-HT` (tail shock) or compartmentalized `DAN` dopamine (sugar/shock/TD) | VTA `DA` (TD error), LC `NE` (surprise), `ACh` (precision), `5-HT` (horizon) |
| **3. Physical Coincidence Gate** | Shear stress $\times$ softening agent widens vessel wall | Coincident CS kinase + US signal flips GRN/enzyme switch | **`AC-AplA` / *Rutabaga*** ($\text{Ca}^{2+}/\text{CaM} \times \text{5-HT/DA}$) balanced by anti-drift `AC-AplC` | `NMDA` + `VGCC` dendritic plateau + `DA/cAMP-PKA` (balanced by striatal `AC5`) |
| **4. Consolidation Ratchet** | Persistent tube-diameter hierarchy remodels future flow | Persistent ~44 min migratory polarity / gene expression | `PKA` (min) $\to$ `CREB-1` transcription + `CPEB` new synapses (weeks) | Synaptic Tagging & Capture + **Awake SWR Burst Replay** + **Sleep Neocortical Transfer** |

#### The Three Biological Secrets That Solve Long-Horizon Credit Assignment
Standard three-factor eligibility traces (`e-prop` / `R-STDP`) decay in ~1–5 seconds—which is why [`Beyond_Frozen_World_Models.md`](./Beyond_Frozen_World_Models.md#71-three-honest-unsolved-bottlenecks) flags **multi-timescale credit horizon** as Bottleneck #1. Biology evolved **three concrete mechanisms** to stretch local credit assignment from 2 seconds to 20 minutes and beyond:

1. **Secret #1 — Recurrent Valence Bootstrapping (`MBON → DAN` / TD Chaining):**
   Even a tiny fruit fly overcomes multi-step delays because learned output neurons (`MBONs`) project *back* to the teaching broadcast neurons (`DANs`). Once intermediate landmark $B$ predicts reward $C$, $B$ itself triggers a surrogate broadcast $\delta_t$—allowing earlier cue $A$ to receive immediate local credit without needing a 30-second trace!
2. **Secret #2 — Two-Phase Silent Tagging + Awake Burst Replay (Decoupling *Marking* from *Writing*):**
   Hippocampal experiments (Frey & Morris, 1997; Brzosko, Paulsen et al., 2022) show that during a 10-minute exploration or detour, active synapses do **not** immediately write permanent weight changes—they cheaply drop a **silent biochemical eligibility tag** lasting minutes to hours. When the animal *finally* reaches food (e.g., after completing the Stage 5 Wall-Trap detour!), reward-triggered dopamine + **awake burst reactivation** of the trajectory's active cells retroactively converts *only* the tagged synapses on that winning path into lasting LTM!
3. **Secret #3 — Dual-Channel Anti-Drift Coincidence (`AC-AplA` + `AC-AplC` / Striatal `AC5`):**
   Pure Hebbian or leaky three-factor updates slowly drift during long uneventful exploration, destabilizing coupled plastic loops (Bottleneck #2 in [`Beyond_Frozen_World_Models.md`](./Beyond_Frozen_World_Models.md#71-three-honest-unsolved-bottlenecks)). Biology solves this by co-expressing a **$\text{Ca}^{2+}$-inhibited channel (`AC-AplC` / `AC5`)** right next to the coincidence detector (`AC-AplA`): activity *without* neuromodulatory broadcast produces net-zero plasticity, holding weights rock-steady until a genuine viability-relevant event unlocks writing!

---

### 4.3 Diagnostic Bridge Back to the 4-Layer Homeostatic Architecture

Mapping the 4-Timescale Nested Homeostatic Predictive Graph ([Figure 2 of `Beyond_Frozen_World_Models.md`](./Beyond_Frozen_World_Models.md#5-architecture-the-4-timescale-nested-homeostatic-predictive-graph)) against the 10-tier biological ladder reveals both **why the existing design already captures an extraordinarily high fraction of living agency** and **four surgical biological upgrades** targeting its open bottlenecks:

| Component in the 4-Layer Architecture | Biological Tier Equivalent | What Is Already Right | Surgical Upgrade Suggested by Systems Biology |
| :--- | :--- | :--- | :--- |
| **Layer 0a/0b/0c** (`Left Wheel`, `Right Wheel`, `Eye Turret` — 100+ Hz Local Efference-Copy Forward Models) | **Tier 2–3 + Tier 8–9** (*E. coli* / *Amoeba* local dynamics + *Octopus* arms + Mammalian Cerebellum) | Co-attached physical independence, zero-oracle self-calibration from local prediction error, and setpoint tracking (`g_i`). | Add **endogenous basal oscillation / stochastic exploration** at Layer 0 (Invariant #1) modulated by NE, plus **integral baseline subtraction** (`CheR/CheB` / LEGI style) on raw sensory channels so Layer 2 sees pure change/surprise across scales. |
| **Layer 1** (`Homeostatic Neuromodulator Core` — `h(t) → Plastic S / Inv-U / U / W → DA, NE, ACh, 5-HT`) | **Tier 5 + Tier 9** (*C. elegans* metabolic gating + Mammalian Hypothalamic/Brainstem Interoceptive Allostasis) | Low-dimensional nonlinear broadcast curves resolving subsystem conflict without central micromanagement; slow meta-plasticity of curve shape. | Feed **Layer 2's learned predictive value/expectation back into Layer 1's `DA` broadcast** (the *Drosophila* `MBON → DAN` bootstrapping loop!) so intermediate detour progress triggers surrogate credit before reaching cheese. |
| **Layer 2** (`Online Skill & Habit Memory` — 5–15 Hz, 3-Factor Eligibility Traces + Unlabeled Hopfield/Prototype Slots) | **Tier 6–7 + Tier 9** (*Aplysia* coincidence + *Drosophila* Mushroom Body + Basal Ganglia) | Unlabeled organic skill prototypes, local $O(1)$ three-factor eligibility traces, and finite-rate slow consolidation. | 1. Add a **Sparse Expansion Layer** (Mushroom Body / Vertical Lobe motif) before skill prototypes to prevent spatial/sensory interference.<br>2. Upgrade single-timescale eligibility to **Two-Phase Silent Tags + Awake Micro-Replay on Reward** (Brzosko/Paulsen 2022; Frey & Morris 1997) so a 15–20s detour cleanly receives credit.<br>3. Add **Dual-Channel Anti-Drift Gating** (`AC-AplA` minus `AC-AplC`) + **Turrigiano Homeostatic Scaling** to stabilize coupled plastic loops. |
| **Layer 3** (`Frozen VLM Cortex` — 0.5–2 Hz Async, Semantic Goals & Offline Sleep Consolidation) | **Tier 9** (Neocortical Semantic Priors & Sleep Consolidation) | Correctly demoted to asynchronous wake-on-surprise advisor + offline sleep replay rather than real-time motor controller. | Enable **covert top-down sensory actuation** (Buzsáki inside-out principle): allow Layer 3/Layer 2 to inject candidate goal/action probes into Layer 0/2 forward models while motor torque is gated off, letting Layer 1's somatic/affective curves score the imagined outcome! |

---

## Primary References (Verifiable Sources)

- **Ashby, W. R.** (1952, 1956). *Design for a Brain*; *An Introduction to Cybernetics*. Chapman & Hall.
- **Assran, M., Bardes, A., Fan, D., et al. (Meta FAIR)** (2025). V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning. *arXiv:2506.09985*.
- **Barkai, N., & Leibler, S.** (1997). Robustness in simple biochemical networks. *Nature*, 387, 913–917.
- **Barrett, L. F., & Simmons, W. K.** (2015). Interoceptive predictions in the brain. *Nature Reviews Neuroscience*, 16(7), 419–429.
- **Behrouz, A., Zhong, P., & Mirrokni, V.** (2024/2025). Titans: Learning to Memorize at Test Time. *arXiv:2501.00663* / *NeurIPS 2025*.
- **Bellec, G., Scherr, F., Subramoney, A., et al. / Maass, W.** (2020). A solution to the learning dilemma for recurrent networks of spiking neurons (*e-prop*). *Nature Communications*, 11, 3625.
- **Benna, M. K., & Fusi, S.** (2016). Computational principles of synaptic memory consolidation. *Nature Neuroscience*, 19(12), 1697–1706.
- **Bittner, K. C., Milstein, A. D., Grienberger, C., Romani, S., & Magee, J. C.** (2017). Behavioral time scale synaptic plasticity underlies CA1 place fields. *Science*, 357(6355), 1033–1036.
- **Black, K., Brown, N., Driess, D., et al.** (2024/2025). $\pi_0$: A Vision-Language-Action Flow Model for General Robot Control. *RSS 2025*.
- **Boisseau, R. P., Vogel, D., & Dussutour, A.** (2016). Habituation in non-neural organisms: evidence from slime moulds. *Proc. R. Soc. B*, 283, 20160446.
- **Boussard, A., Delescluse, J., Pérez-Escudero, A., & Dussutour, A.** (2019). Memory inception and preservation in slime moulds: the quest for a common mechanism. *Phil. Trans. R. Soc. B*, 374, 20180368.
- **Brohan, A., et al.** (2023). RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control. *arXiv:2307.15818*.
- **Brooks, R. A.** (1991). Intelligence without representation. *Artificial Intelligence*, 47(1–3), 139–159.
- **Brzosko, Z., Zannone, S., Schultz, W., Clopath, C., & Paulsen, O.** (2022). Postsynaptic burst reactivation of hippocampal neurons enables associative plasticity of temporally discontiguous inputs. *eLife*, 11, e81071.
- **Buzsáki, G.** (2019). *The Brain from Inside Out*. Oxford University Press.
- **Chi, C., Feng, S., Du, Y., et al. / Song, S.** (2023). Diffusion Policy: Visuomotor Policy Learning via Action Diffusion. *RSS 2023*.
- **Cisek, P.** (2007). Cortical mechanisms of action selection: the affordance competition hypothesis. *Phil. Trans. R. Soc. B*, 362, 1585–1599.
- **Conant, R. C., & Ashby, W. R.** (1970). Every good regulator of a system must be a model of that system. *Int. J. Systems Science*, 1(2), 89–97.
- **De la Fuente, I. M., Bringas, C., Malaina, I., et al.** (2019). Evidence of conditioned behavior in amoebae. *Nature Communications*, 10, 3690.
- **Dexter, J. P., Prabakaran, S., & Gunawardena, J.** (2019). A complex hierarchy of avoidance behaviors in a single-cell eukaryote (*Stentor roeseli*). *Current Biology*, 29(24), 4323–4329.
- **Dohare, S., Hernandez-Garcia, J. F., Lan, Q., Rahman, P., Mahmood, A. R., & Sutton, R. S.** (2024). Loss of plasticity in deep continual learning. *Nature*, 632, 768–774.
- **Fernando, C. T., Liekens, A. M. L., Bingle, L. E. H., et al.** (2009). Molecular circuits for associative learning in single-celled organisms. *J. R. Soc. Interface*, 6(34), 463–469.
- **Frey, U., & Morris, R. G. M.** (1997). Synaptic tagging and long-term potentiation. *Nature*, 385, 533–536.
- **Friston, K.** (2010). The free-energy principle: a unified brain theory? *Nature Reviews Neuroscience*, 11(2), 127–138.
- **Gershman, S. J., Balbi, P. E. M., Gallistel, C. R., & Gunawardena, J.** (2021). Reconsidering the evidence for learning in single cells. *eLife*, 10, e61907.
- **Hasani, R., Lechner, M., Amini, A., Rus, D., & Grosu, R.** (2021). Liquid Time-Constant Networks. *AAAI 2021*.
- **Hawkins, J., Leadholm, N., & Clay, V.** (2025/2026). Sensorimotor Intelligence for Rapid, Robust Learning and Inference (*Monty*). *arXiv:2507.04494* / *Neural Computation*.
- **Keramati, M., & Gutkin, B.** (2014). Homeostatic reinforcement learning for integrating reward collection and physiological stability. *eLife*, 3, e04811.
- **Kim, M. J., Pertsch, K., Karamcheti, S., et al.** (2024). OpenVLA: An Open-Source Vision-Language-Action Model. *CoRL 2024*.
- **Kramar, M., & Alim, K.** (2021). Encoding memory in tube diameter hierarchy of living flow network. *PNAS*, 118(10), e2007815118.
- **Kunitomo, H., Sato, H., Iwata, R., et al.** (2013). Concentration memory-dependent synaptic plasticity of a taste circuit regulates salt concentration chemotaxis in *C. elegans*. *Nature Communications*, 4, 2210.
- **LeCun, Y.** (2022). A Path Towards Autonomous Machine Intelligence. *OpenReview*.
- **Levin, M.** (2022). Technological Approach to Mind Everywhere (TAME). *Frontiers in Systems Neuroscience*, 16, 768201.
- **Lin, A. H., Cohen, J. E., Wan, Q., et al. / Abrams, T. W.** (2010). Serotonin stimulation of cAMP-dependent plasticity in *Aplysia* sensory neurons is mediated by calmodulin-sensitive adenylyl cyclase. *PNAS*, 107(35), 15607–15612.
- **Maturana, H. R., & Varela, F. J.** (1980). *Autopoiesis and Cognition*. Reidel.
- **Nakajima, K., Hauser, H., Li, T., & Pfeifer, R.** (2015). Information processing via physical soft body. *Scientific Reports*, 5, 10487.
- **Powers, W. T.** (1973). *Behavior: The Control of Perception*. Aldine.
- **Schmidhuber, J., & Prelinger, D.** (1993). Discovering predictable classifications (*PMAX*). *Neural Computation*, 5(4), 625–635.
- **Seth, A. K., & Friston, K. J.** (2016). Active interoceptive inference and the emotional brain. *Phil. Trans. R. Soc. B*, 371, 20160007.
- **Shomrat, T., Zarrella, I., Fiorito, G., & Hochner, B.** (2008). The octopus vertical lobe modulates short-term learning rate and uses LTP to acquire long-term memory. *Current Biology*, 18(5), 337–342.
- **Sutton, R. S., Bowling, M., & Pilarski, P. M.** (2022). The Alberta Plan for AI Research (*OaK*). *arXiv:2208.11173*.
- **Tomioka, M., Adachi, T., Suzuki, H., et al.** (2006). The insulin/PI 3-kinase pathway regulates salt chemotaxis learning in *Caenorhabditis elegans*. *Neuron*, 51(5), 613–625.
- **Toyota Research Institute (TRI) LBM Team** (2025). A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation. *arXiv:2507.05331*.
- **Turrigiano, G. G.** (2008). The self-tuning neuron: synaptic scaling of excitatory synapses. *Cell*, 135(3), 422–435.
- **van Haastert, P. J. M., Keizer-Gunnink, I., & Kortholt, A.** (2017). Coupled excitable Ras and F-actin activation mediates spontaneous pseudopod formation and directed cell movement. *Molecular Biology of the Cell*, 28(7), 922–934.
- **Varela, F. J., Thompson, E., & Rosch, E.** (1991). *The Embodied Mind*. MIT Press.
- **Yi, T.-M., Huang, Y., Simon, M. I., & Doyle, J.** (2000). Robust perfect adaptation in bacterial chemotaxis through integral feedback control. *PNAS*, 97(9), 4649–4653.
