# Navigating Learned Humanoid Skill Manifolds: Semi-MDP Control, Variable-Duration Feedback Loops, and Intra-Option Safety Interruption over RL & LBM Movement Primitives

**Author:** V. Simmons with Gemini / CorelliaLab  
**Date:** December 21, 2026

> **Scope & Research Arc:** This eighteenth monograph opens our three-part **Android & Skill-Manifold Trilogy** (Papers 18–20), immediately following the completion of our zero-RAM, pure-analog, HIL-ready continual-learning core [`MVP-Full v4.1` (Design Note 07)](../architecture/STREAMING_ANALOG_CA3_HIL_V41.md). Having closed every remaining digital proxy on raw sensorimotor control—demonstrating blank-slate 3D MuJoCo quadruped locomotion and live limb-injury recovery on pure local learning—we now confront the next architectural leap: **replacing low-level exploratory motor chords with pretrained RL whole-body movement primitives (e.g., Unitree G1 skill spaces) and Large Behavior Model (LBM) action chunks**, lifting `MVP-Full` from raw joint-level actuation to **abstract navigation over a continuous task-and-skill manifold $\mathcal{M}_{\text{skill}}$**. Paper 18 formalizes the control-theoretic, mathematical, and safety mechanics of this **longer, variable-duration feedback loop**; [Paper 19](./The_Missing_Autopoietic_Middle_Humanoid_Control.md) proves why current two-tier humanoid stacks lack an autopoietic continually plastic middle; and [Paper 20](./Asynchronous_LLM_Neocortex_Android_Architecture.md) designs the complete three-tier android stack adding an asynchronous frontier LLM/VLM neocortex on top.

---

## Abstract

Across `MVP-Full v1.0 → v4.1`, our embodied continual-learning architecture mastered blind olfactory foraging, multi-step caching, 7-DoF cyclical screw turning, and 3D MuJoCo quadruped locomotion starting strictly from blank-slate motor primitives (`12–38` elementary proprioceptive chords and raw `60 Hz` spinal drives). Yet on a 29-DoF bipedal humanoid such as the **Unitree G1**, exploring raw joint torques from scratch under real physical gravity is both sample-prohibitive and catastrophically unsafe: a single uncoordinated torque chord triggers an immediate fall before any task-level credit can arrive. Meanwhile, between 2024 and 2026, two converging bodies of robotics research—**RL-trained humanoid whole-body skill manifolds** (`ASE`, `CALM`, `MaskedMimic`, `HOVER`, `ASAP`, `BeyondMimic`, `BFM-Zero`, `ULTRA`, `FAST`, `SONIC`/`GRAIL`, `LeVERB`) and **visuomotor Large Behavior Models / flow-matching VLA action chunkers** (`TRI LBM 1.0`, `π0`/`π0.5`/`π0.7`)—have demonstrated agile, dynamically balanced, human-like movement primitives deployed directly on real hardware. This monograph asks a concrete architectural question: **what happens when `MVP-Full` stops emitting raw actuator setpoints and instead navigates a pretrained continuous latent skill manifold $z \in \mathcal{M}_{\text{skill}}$ as its action space?** We identify and mathematically resolve the central difficulty of this lift: **the feedback loop lengthens and becomes stochastically variable in duration** ($\tau \in [0.15\text{ s}, 4.0\text{ s}]$ instead of fixed $16.7\text{ ms}$ ticks), breaking single-step Markov assumptions, smearing temporal credit assignment, and creating a dangerous **committed-primitive safety window** if a skill cannot be cleanly interrupted mid-execution. Drawing on the Semi-Markov Decision Process (`SMDP`) options framework (Sutton, Precup & Singh, 1999), Skill-Prior RL (`SPiRL`), Successor-Feature SMDP homomorphisms ($\psi$-SMDPs), Real-Time Action Chunking (`RTC`), and hierarchical active inference, we derive: (1) a unified taxonomy of 2024–2026 RL and LBM primitive substrates; (2) exact variable-duration SMDP credit assignment and continuous-time eligibility traces; (3) continuous latent-manifold steering $z_t \in \mathcal{M}_{\text{skill}}$ vs. discrete option selection vs. residual delta blending; (4) a three-tier **intra-option safety and pain-interruption protocol** preserving dynamic balance across mid-primitive aborts; (5) an exact, zero-cheat (`INV-01`/`INV-02`) structural mapping onto `MVP-Full v4.1`'s `B1_ACT`, `THAL`, `B4`, `B5/CA3`, and `B6` blocks; and (6) a six-point adversarial red-team exposing off-manifold collapse, balance-tube violations, credit smearing, LBM open-loop blindness, substrate drift, and the **Frozen Primitive Ceiling** that motivates Paper 19.

---

## Part 1 — From Raw Motor Chords to Learned Skill Manifolds: Survey of 2024–2026 Humanoid & LBM Primitives

When researchers envision lifting an adaptive brain onto "the agile behaviors coming out of labs running Unitree G1 humanoids" or onto LBM manipulation policies, the literature reveals **four distinct mathematical families** of premade movement primitives—each exposing a fundamentally different control interface, feedback horizon, and failure signature.

### 1.1 Comparative Taxonomy of Pretrained Primitive Substrates

| Primitive Family | Canonical Systems (2022–2026) | Control Input Exposed to Upper Brain | Internal Closed-Loop Rate | Effective Upper-Level Feedback Loop ($\tau$) | Continuity & Compositionality | Primary Limitation When Standalone |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| **Family A: Unsupervised & Adversarial Latent Skill Manifolds** | `ASE` (Peng et al., 2022), `CALM` (Tessler et al., 2023), `Meta Motivo` (Tirinzoni et al., 2025), **`BFM-Zero`** (Li et al., 2025/2026, Unitree G1), `S-BFM` / `I-BFM` (2026) | Continuous latent skill vector $z \in \mathbb{S}^{d-1}$ (`d = 16..256`) embedding motions, goals, and Forward–Backward (`FB`) reward encodings | `50–200 Hz` PD joint targets | `0.2–2.0 s` (smoothly steerable every `50–200 ms`, task unfolds over `1–3 s`) | **High:** Smooth hyperspherical geometry; moving $z_t \to z_{t+1}$ smoothly morphs gait, crouch, turn, and recovery | Frozen post-training; zero endogenous homeostasis, no continual adaptation to permanent joint wear or novel physical damage |
| **Family B: Universal Whole-Body Motion Trackers & Guided Diffusion** | `HOVER` (He et al., 2024), `ASAP` (He et al., 2025), `MaskedMimic` (Tessler et al., 2024), **`BeyondMimic`** (Liao et al., 2025, G1), **`FAST`** (Shi & Lu et al., 2026, G1), **`ULTRA`** (2026, G1), **`SONIC`/`GRAIL`** (2025–2026, G1) | Masked keyframes, dense/sparse kinematic targets, compact latent motion tokens (`ULTRA`/`SONIC` at `10 Hz`), or differentiable test-time guidance costs (`BeyondMimic`) | `50–200 Hz` whole-body RL tracker (`2 ms` MuJoCo physics) | `0.1–3.0 s` (latent tokens at `10 Hz`; full agile maneuvers such as spin-kick, stair climb, or pick-up span `1–3 s`) | **High:** CoM-aware MoE + Parseval residual adaptation (`FAST`) or state-action co-diffusion (`BeyondMimic`) | Requires external reference trajectories, cost functions, or task-specific visual distillation; lacks autonomous task selection or survival stakes |
| **Family C: Latent-Verb Vision-Language WBC Interfaces** | **`LeVERB`** (Xue, Huang, Sastry et al., 2025, `arXiv:2506.13751`) | Learned continuous **latent verbs** $z_{\text{verb}}$ produced by a VLM and decoded by an RL whole-body dynamics controller | `50–200 Hz` dynamics WBC | `0.3–2.5 s` (semantic verb span across agile whole-body behaviors) | **Medium–High:** Outperforms hand-crafted root-velocity/EE-pose interfaces by `7.8×` on agile WBC benchmarks | Open-loop to physical degradation; top-level VLM has zero online reinforcement or interoceptive pain/fatigue grounding |
| **Family D: Large Behavior Models (LBMs) & Flow-Matching Action Chunkers** | **`TRI LBM 1.0`** (TRI LBM Team, 2025, `arXiv:2507.05331`), **`π0` / `π0.5` / `π0.7` (`RTC`)** (Physical Intelligence, 2024–2026), **`GR00T N1`** (`arXiv:2503.14734`), **`Helix`** (Figure AI, 2025) | Language/goal prompt + conditioning tokens outputting continuous **action chunks** $A_{t:t+H}$ ($H = 16\text{–}50$ steps at `50–200 Hz`) | `50–200 Hz` (`120 Hz` GR00T N1; `200 Hz` Helix S1) | `0.25–1.5 s` chunk execution (`π0.7` `RTC` tolerates up to `240 ms` latency on `50 Hz` robots; `FAST` tokenization `~750 ms`) | **Medium:** High bimanual dexterity (cutting apples, bike rotors, laundry), but rigid chunk execution unless paired with `RTC` inpainting | Imitation-bound (`LBM 1.0` blinded study proves finetuned gain of `3–5×` data efficiency, but no consistent zero-shot leap); blind to unmodeled physical faults |

### 1.2 Why `BFM-Zero`, `ULTRA`, `SONIC`, and `BeyondMimic` Directly Validate the "Task Manifold" Intuition

The user's architectural hypothesis—*"the brain we've made would function on a more abstract level, basically navigating a task manifold, where points on it are somehow related to the primitive behaviors"*—is no longer speculative fiction. In late 2025 and 2026, whole-body humanoid control converged sharply onto **compact, continuous, dynamically feasible latent skill manifolds** deployed zero-shot on the real **29-DoF Unitree G1**:

- **`BFM-Zero` (Li et al., 2025/2026, `arXiv:2511.04131`):** Built on unsupervised Forward–Backward (`FB-CPR`) representations (Touati & Ollivier, 2021; `Meta Motivo`), `BFM-Zero` embeds whole-body human motions, spatial goals, and arbitrary reward functions into a **single smooth shared latent space** $z \in \mathcal{M}_{\text{BFM}}$. A single `50 Hz` Unitree G1 policy can be steered zero-shot by simply pointing to different coordinates $z$ on this manifold—executing walking, squatting, reaching, perturbation recovery, and few-shot task optimization without retraining low-level joint controllers.
- **`ULTRA` (`arXiv:2603.03279`) & `SONIC` / `GRAIL` (`arXiv:2511.07820`, `arXiv:2606.05160`):** Compress universal motion tracking into compact **latent motor tokens** driven at `10 Hz` on a real Unitree G1 (`84%` real-world pick-up across diverse objects, `90%` stair climbing), proving that an upper controller operating at `5–10 Hz`—nearly identical to `MVP-Full`'s `5.5 Hz` `Block 6` cortical tick!—can orchestrate full-body loco-manipulation purely by emitting low-dimensional latent coordinates.
- **`BeyondMimic` (Liao et al., 2025, `arXiv:2508.08241`) & `FAST` (Shi & Lu et al., 2026, `arXiv:2602.11929`):** Demonstrate that agile dynamic skills (sprinting, single-leg squats, side-kicks, cartwheels, obstacle avoidance) can be composed smoothly at inference time either via state–action co-diffusion guidance (`BeyondMimic`) or via a Center-of-Mass-aware Mixture-of-Experts backbone paired with Parseval-regularized residual adaptation (`FAST`).
- **`TRI LBM 1.0` (`arXiv:2507.05331`) & `π0.7` (`arXiv:2604.15483`):** Complement RL whole-body skill manifolds on the **dexterous manipulation** axis: diffusion / flow-matching visuomotor policies trained on `1,700+` hours of bimanual data compress contact-rich manipulation into `16–50`-step action chunks (`0.25–1.0 s`), with `Real-Time Action Chunking` (`RTC`) smoothly conditioning each new chunk on the already-committed prefix to absorb up to `240 ms` of upper-level latency.

The crucial realization is that **RL whole-body skill spaces (Unitree G1) and LBM action chunkers solve the *exact* blank-slate exploration wall that prevents raw-torque continual learning on humanoids**, while simultaneously introducing a profound control-theoretic shift for our brain: **longer, asynchronous, variable-duration feedback loops**.

---

## Part 2 — The Longer-Feedback-Loop Problem: Formalizing Skill-Manifold Navigation as a Continuous-Latent Semi-MDP (`SMDP`)

When `MVP-Full` controls a 2-wheel robot (`Demo 01–04`), a 3-finger rig (`Demo 06`), or a quadruped (`Demo 07`), every `16.7 ms` (`60 Hz`) tick executes a direct actuator vector $u_t \in [-1, 1]^M$ and observes the resulting proprioceptive velocity $p_{t+1}$ one tick later; `Block 6` operates on a fixed `180 ms` (`5.5 Hz`) macro-tick. When we place pretrained RL or LBM primitives underneath `MVP-Full`, **things play out very differently**:

1. **Temporal Extension ($\tau \gg \Delta t$):** Selecting a latent skill coordinate $z_k \in \mathcal{M}_{\text{skill}}$ (or triggering an LBM action chunk $A_k$) initiates a closed-loop physical maneuver—taking a step, shifting weight onto the stance foot, squatting to grasp an object, or executing a `50`-step bimanual pour—that unfolds over $\tau_k \in [0.18\text{ s}, 4.0\text{ s}]$ (`10` to `240` low-level physics ticks).
2. **Stochastic Variable Duration:** Unlike a fixed `180 ms` macro-step, a primitive's true completion time $\tau_k$ is a **random variable** determined by physical interaction: walking to a table takes `1.8 s` on dry carpet, `2.9 s` on slippery tile, and terminates early at `0.35 s` if a foot catches a threshold.
3. **Hidden Mid-Primitive Dynamics:** During the interval $[t_k, t_k + \tau_k)$, the lower-level RL/LBM primitive closes its own `50–200 Hz` balance and contact loops. From the upper brain's perspective, a single choice $z_k$ produces a **temporally aggregated state jump** $s_{t_k} \to s_{t_k + \tau_k}$ accompanied by an integrated caloric/metabolic/pain trajectory.

### 2.1 Exact Continuous-Latent SMDP Formulation

In reinforcement learning and optimal control, decision-making over temporally extended, variable-duration behaviors is rigorously formalized as a **Semi-Markov Decision Process (SMDP)** over Options (Sutton, Precup & Singh, 1999; Bacon, Harb & Precup, 2017; Harb et al., 2018), generalized here from a finite discrete set $\mathcal{O}$ to a **continuous compact skill manifold** $\mathcal{M}_{\text{skill}} \subset \mathbb{R}^{d_z}$ (as in `SPiRL`, Pertsch et al., 2020; `ASE`; `BFM-Zero`; `ULTRA`):

Each point $z \in \mathcal{M}_{\text{skill}}$ parameterizes a closed-loop lower-level **skill option** $\omega(z) = \langle \mathcal{I}_z,\, \pi_{\text{low}}(\cdot \mid x_{\text{low}}, z),\, \beta_z(\cdot) \rangle$, where:
- $\mathcal{I}_z \subseteq \mathcal{X}$ is the **physically admissible initiation region** (e.g., a sprinting or kicking latent $z$ is dynamically admissible only when the center of mass and support polygon lie inside its capture basin);
- $\pi_{\text{low}}(u_t \mid x_{\text{low},t}, z)$ is the frozen or slowly residual-adapted `50–200 Hz` RL or LBM policy executing raw joint PD setpoints or torques $u_t$;
- $\beta_z(x_t, \Delta t_{\text{exec}}) \in [0, 1]$ is the **termination probability** (combining natural skill completion, timeout $\tau_{\max}$, and emergency intra-option interruption derived in Part 4).

Given an upper-level continual-learning brain (`MVP-Full`) selecting latent coordinates $z_k \in \mathcal{M}_{\text{skill}}$ at decision epochs $t_0 < t_1 < \dots < t_k < \dots$ with variable physical dwell $\tau_k = t_{k+1} - t_k$, the **SMDP discounted cumulative reward** and **multi-step Bellman optimality equation** are strictly duration-dependent:

$$R(x_{t_k}, z_k, \tau_k) = \int_{0}^{\tau_k} e^{-\rho s}\, r_{\text{endo}}(x_{t_k + s}, u_{t_k + s})\, ds \;\approx\; \sum_{j=0}^{N_k - 1} \gamma^{j}\, r_{\text{endo}, t_k + j}$$

$$Q^{\text{SMDP}}(x_t, z) = \mathbb{E}_{\tau, x_{t+\tau}}\!\left[\, R(x_t, z, \tau) + \gamma^{\tau / \Delta t_0} \max_{z' \in \mathcal{M}_{\text{skill}}(x_{t+\tau})} Q^{\text{SMDP}}(x_{t+\tau}, z') \,\right]$$

where $\Delta t_0$ is the nominal cortical base clock (`180 ms` in `MVP-Full v4.1`) and **$\gamma^{\tau / \Delta t_0}$** is the exact exponential duration discount!

### 2.2 Three Subtle Pathologies of Naive Fixed-Step RL Over Longer Primitives

If one naively drops `MVP-Full` (or any standard MDP learner) onto variable-duration RL/LBM primitives **without** upgrading its temporal equations to SMDP form, three immediate pathologies break learning:

1. **Discount-Factor Distortion (The "Free Time" Bug):** Using a constant $\gamma = 0.95$ per decision epoch regardless of whether primitive $z_k$ ran for `0.2 s` or `3.5 s` makes a slow `3.5 s` primitive appear just as temporally cheap as a crisp `0.2 s` primitive—causing the brain to prefer sluggish, calorie-wasting primitives whenever their endpoint value matches a fast primitive. Replacing $\gamma$ with exact physical-time decay $\gamma_{\text{eff}}(\tau_k) = e^{-\rho \tau_k}$ (equivalently $\gamma^{\tau_k / \Delta t_0}$, natively computable in analog hardware via a single RC discharge capacitor reset at each epoch boundary!) eliminates this distortion completely.
2. **Intra-Option Blindness & Credit Smearing:** If a `2.0 s` walking primitive earns a collision pain spike at `t = 0.4 s` and recovers by `t = 2.0 s`, waiting until $\tau = 2.0\text{ s}$ to emit a single scalar TD error smears that pain across the entire `2.0 s` arc—teaching the brain that the *entire* walking coordinate $z$ is bad rather than triggering an immediate mid-stride steering shift at `0.4 s`. The exact remedy is **Intra-Option TD Learning** (Sutton, Precup & Singh, 1999) coupled with **continuous-time eligibility traces** (Part 5): every `180 ms` cortical tick during execution checks whether the running primitive is still optimal *and* safe, updating both the active coordinate $z_k$ and any alternative coordinate $z'$ that would have matched the observed trajectory.
3. **World-Model Horizon Mismatch:** In `MVP-Full v4.1`, `dyn_1 / dyn_2` predicts a fixed `180 ms` delta $(\Delta s, \Delta p, r)$. Over variable-duration primitives, predicting raw next-state without conditioning on execution duration $\tau$ produces blurry, multimodal averages (the mean of "still walking" and "arrived at table"). The cortical dynamics model must therefore be **duration-conditioned** (or **event-conditioned**):
   $$\hat{x}_{t+\tau}, \hat{\tau}, \hat{r} = f_{\text{dyn}}(x_t, z_k, \Delta t_{\text{query}})$$
   closely echoing **$\psi$-SMDP Successor-Feature abstractions** (Arora, Tschiatschek et al., IJCAI 2022, `arXiv:2110.09196`) and **Hierarchical Active Inference with Successor Representations** (`arXiv:2604.15679`), where each macro-option is characterized by its *discounted expected future feature occupancy* $\psi(x, z)$ and expected duration $\mathbb{E}[\tau \mid x, z]$ rather than frame-by-frame joint kinematics.

---

## Part 3 — Geometry of the Skill Manifold $\mathcal{M}_{\text{skill}}$: Steering Coordinates $z_t$ vs. Discrete Options vs. Residual Blending

How exactly should the brain interface with the pretrained RL/LBM primitive layer? Three distinct interface geometries exist in the literature, with sharply different trade-offs for continual learning and analog/HIL realization.

| Interface Geometry | Mathematical Representation | Examples in Literature | Strengths for `MVP-Full` | Vulnerabilities |
| :--- | :--- | :--- | :--- | :--- |
| **1. Finite Discrete Option Library** | $z \in \{1, \dots, N_{\text{skills}}\}$ (discrete selector over `8–32` frozen policies) | Classic Options (Sutton et al., 1999); `B4` discrete slots (`v1.0–v1.2`); modular locomotion switchers | Trivially maps to `B4`'s `D1/D2` competitive auction; zero off-manifold coordinates | Hard phase jumps at switch boundaries; combinatorial explosion when combining speed × heading × posture × grasp; cannot blend skills smoothly |
| **2. Continuous Latent Skill Manifold (`Recommended Primary`)** | $z_t \in \mathcal{M}_{\text{skill}} \subset \mathbb{S}^{d_z - 1}$ or $[-1, 1]^{d_z}$ (`d_z = 8..16` compact PCA/VQ-free continuous bottleneck) | `ASE` (Peng et al., 2022); `CALM`; `SPiRL` (Pertsch et al., 2020); **`BFM-Zero`** (`arXiv:2511.04131`); **`ULTRA`** (`arXiv:2603.03279`); **`LeVERB`** (`arXiv:2506.13751`) | **Maps 1-to-1 onto `MVP-Full`'s continuous `M`-dim actuator port (`PortConfig(M = d_z, K, P)`)!** Smooth interpolation across speed, turn curvature, crouch height, and reach without discrete switching jolts | Off-manifold queries can trigger bizarre motions unless constrained by a learned skill prior $p(z \mid s)$ (`SPiRL`) or hyperspherical projection $z / \|z\|_2$ (`ASE`/`BFM-Zero`) |
| **3. Manifold Coordinate + Low-Level Residual Delta (`Hybrid Safety & Adaptation`)** | $u_t = \pi_{\text{low}}(x_{\text{low}}, z_t) + \alpha_{\text{res}}\, \Delta u_{\text{spine}}(x_{\text{low}})$ | **`ASAP`** (He et al., 2025, `arXiv:2502.01143`); **`FAST`** (Shi & Lu et al., 2026, `arXiv:2602.11929` Parseval-guided residual); `v3.1/v4.1` `60 Hz B1` residual under `5.5 Hz B6` | Preserves agile pretrained whole-body balance while allowing `MVP-Full`'s `60 Hz B1` local NLMS/MOSAIC spine to compensate **online** for sudden leg weakening, payload shifts, or sim-to-real friction mismatch! | Unconstrained $\Delta u_{\text{spine}}$ can fight the pretrained balance controller unless bounded ($\|\Delta u\| \le \alpha_{\text{res}}$) and orthogonalized / KL-anchored (`FAST`) |

### 3.1 Why Continuous Skill-Manifold Steering (`Geometry 2 + 3`) Solves Paper 16's Chunking Paradox

In [Paper 16](./Hierarchical_Skill_Chunking_Literature_Audit_and_Red_Team.md), our adversarial red-team uncovered the **Bootstrap / Zero-Hit Paradox** of discrete bottom-up skill chunking (`B5 → B4` macro-slots): compiling discrete chunks only compresses behaviors the organism has *already* discovered, and adding discrete options to a flat action auction frequently slows learning (Jong, Hester & Stone, 2008).

**Navigating a pretrained continuous skill manifold $\mathcal{M}_{\text{skill}}$ flips that paradox on its head:**
- Instead of waiting for random joint-torque exploration to stumble upon bipedal walking, crouching, reaching, and grasping before chunking them, the manifold $\mathcal{M}_{\text{skill}}$ **starts pre-populated with physically valid, gravity-defying whole-body behaviors** distilled from massive offline RL (`BFM-Zero`, `ULTRA`, `BeyondMimic`) or teleoperation/video (`LBM 1.0`, `GRAIL`).
- Crucially, **moving smoothly along $\mathcal{M}_{\text{skill}}$ acts as a dimensional reduction of physics**: on a `29`-DoF Unitree G1, raw joint space has $29$ strongly coupled nonlinear actuators where `>99.9%` of random actions immediately fall; inside a `d_z = 8..16` compact hyperspherical latent manifold (`BFM-Zero` / `ULTRA`), almost **every** point on the sphere produces a dynamically balanced, coherent whole-body motion!
- Yet—as `SPiRL` (Pertsch et al., 2020) and `Internal RL` (`arXiv:2512.20605`) demonstrate—even a smooth latent space contains state-dependent **uninhabited pockets** (e.g., requesting a high-speed forward sprint latent $z_{\text{sprint}}$ while sitting on a chair). Therefore, `MVP-Full`'s exploration noise and cortical planner must be **prior-anchored** to the manifold's valid state-conditioned support $p_{\text{prior}}(z \mid s_t)$ (via KL regularization or projecting cortical proposals $z_{\text{cand}}$ onto the local tangent cone of $\mathcal{M}_{\text{skill}}$).

---

## Part 4 — Intra-Option Safety, Nociception & Early Interruption: Solving the "Committed Primitive" Trap

The single greatest practical hazard of using premade RL or LBM primitives on physical hardware is **open-loop commitment during a long feedback window**. Suppose a `1.0 s` LBM action chunk (`50` steps at `50 Hz`) commands the humanoid's right arm to reach across a counter, and at `t = 0.22 s` a human hand enters the workspace, a joint torque spikes toward thermal stall, or the stance foot slips on spilled liquid. If the upper brain cannot interrupt the primitive until `t = 1.0 s`, the robot either injures a bystander, snaps an actuator, or falls.

Conversely, **naive hard aborts are equally fatal on bipedal humanoids**: abruptly zeroing joint velocities or snapping from $z_{\text{walk}}$ to $z_{\text{crouch}}$ mid-swing places the Center of Mass (CoM) outside the Zero-Moment Point (ZMP) / capture-point stability region, causing an immediate dynamic fall.

### 4.1 Three-Tier Interruptibility Hierarchy (Preserving Dynamic Stability)

To resolve this tension cleanly, every RL or LBM primitive wrapped beneath `MVP-Full` must obey a **three-tier intra-option interruption contract** driven by `MVP-Full`'s existing biological arbitration circuits (`B2` CBF, `B0B_IMM` immune strain, `B4` STN, `B3` NE):

1. **Tier 1 — Sub-16 ms Spinal Safety Envelope (`B2` CBF + `B1` Golgi Ib Pain Recoil, `50–200 Hz`):**
   - Never zeroes all torques on a biped! Instead, triggers an immediate **Zero-Velocity / Balance-Safe Capture-Point Projection** inside the lower-level controller (`z → z_recover(x_low)` — e.g., `BFM-Zero`'s natural perturbation-recovery basin or `FAST`'s CoM-aware stabilizer) while simultaneously clamping end-effector contact force via `B1` Golgi Ib recoil (`-0.22 · pain`).
   - Hard-overrides any running LBM manipulation chunk on contact over-force, joint-limit approach, or tipping risk without waiting for the `5.5 Hz` cortex or `1 Hz` LLM.
2. **Tier 2 — Cortical / Striatal Intra-Option Preemption (`B4` STN + `B3` NE + `B6` Value Drop, `5.5–10 Hz`):**
   - While option $z_k$ is running, `MVP-Full` continuously evaluates an **intra-option continuation margin** every `180 ms` (`5.5 Hz`):
     $$\mathcal{M}_{\text{cont}}(x_t, z_k) = Q^{\text{SMDP}}(x_t, z_k) - \max_{z' \in \mathcal{N}_{\text{adm}}(x_t)} Q^{\text{SMDP}}(x_t, z') + \underbrace{c_{\text{delib}}}_{\text{Harb deliberation cost}}$$
   - Following **Harb et al. (2018)** (*When Waiting is not an Option*), the deliberation cost $c_{\text{delib}} > 0$ (implemented directly by `MVP-Full`'s `B4` U-shaped option latch!) prevents high-frequency chattering between neighboring skills while guaranteeing immediate preemption whenever:
     - $\mathcal{M}_{\text{cont}} < 0$ (a markedly better admissible skill $z'$ becomes available),
     - `B4` `STN` records `6` consecutive ticks of homeostatic/value deterioration (`stn_sustained`), or
     - `B3` Locus Coeruleus `NE` spikes above `0.78` due to an unexpected world-model prediction error (`wm_surprise`, signaling a slip, obstacle, or dropped object).
3. **Tier 3 — Smooth Transition-Tube Blending & Real-Time Action Chunking (`RTC`):**
   - **On RL Skill Manifolds (`BFM-Zero`, `ULTRA`, `BeyondMimic`):** Never teleport $z_k \to z_{k+1}$ instantaneously across the hypersphere. Apply a **geodesic slew-rate limiter** (spherical linear interpolation `SLERP` over `150–300 ms`) gated by stance-phase admissibility (`double-support` or bounded angular-momentum window), guaranteeing continuous CoM trajectories across every skill switch.
   - **On LBM Flow-Matching Action Chunkers (`TRI LBM 1.0`, `π0.7 RTC`):** Employ **Real-Time Action Chunking (`RTC`, `arXiv:2604.15483`)**—generating each replacement chunk conditioned as an inpainting continuation of the already-queued `d` execution steps (`0–12` steps, absorbing up to `240 ms` latency), eliminating mechanical jerk and contact chatter whenever `MVP-Full` redirects a manipulation chunk mid-flight.

---

## Part 5 — Exact Structural Mapping onto `MVP-Full v4.1` (Preserving `INV-01..07`)

A remarkable architectural payoff of `MVP-Full`'s strict **embodiment-agnostic black-box contract (`INV-01` & `INV-02`)** is that **the entire zero-RAM pure-analog `v4.1` organism (`Blocks 0A–6`) requires zero world semantics to control a humanoid skill manifold!**

Instead of wiring `PortConfig(M=29, K=..., P=29)` directly to 29 raw Unitree G1 motors (where blank-slate exploration would topple instantly), we insert a clean **Skill-Manifold Adapter Boundary** strictly on the *world/embodiment side* of the black-box interface:

```mermaid
flowchart TB
  subgraph BRAIN["MVP-Full v4.1 Autopoietic Brain (Zero-RAM Pure Analog · 5.5 Hz B6 / 60 Hz B1)"]
    B0["Blocks 0A / 0B · Interoceptive Homeostasis (Battery, Thermal, Torque Strain, Sleep SHY)"]
    B6["Block 6 Streaming Cortex (5.5 Hz) · Duration-Aware SMDP V/Q + 232-State CA3 + Serial WTA"]
    B4["Block 4 Striatum · U-Shaped Skill Latch + STN Abort + Two-Tier IOR Over Manifold Basins"]
    B1["Block 1 Spine (60 Hz) · Local NLMS Latent-to-Outcome Jacobian W_mot + 8-Substep RC Loop"]
  end

  subgraph WIRE["Anonymous Black-Box / HIL Port Boundary (INV-01 / INV-02 · PortConfig(M=d_z, K, P=d_p))"]
    OUT["Outputs u[0..d_z-1] · Continuous Latent Skill Coordinates z_t (or Skill + Residual)"]
    IN["Inputs s[0..K-1], p[0..d_p-1], E, Pain, Strain · Anonymous Exteroception, Realized Motion & Interoception"]
  end

  subgraph PRIM["Pretrained RL / LBM Movement Primitive Layer (50-200 Hz · Embodiment Side)"]
    SLEW["Geodesic SLERP Transition Limiter + Tier-1 CBF / Capture-Point Safety Filter"]
    WBC["RL Whole-Body Skill Manifold (BFM-Zero / ULTRA / FAST / BeyondMimic) + LBM Action Chunker (RTC)"]
    BODY["Physical / MuJoCo Unitree G1 Humanoid (29 DoF · Torque, IMU, Foot Force, Thermal, Battery)"]
  end

  B6 -->|"5.5 Hz Desired Skill Point g_ctx"| B1
  B4 -->|"Skill Latch / STN Preempt"| B1
  B0 -->|"Drive D(h), Pain, Strain, 5-HT, Sleep"| B6
  B0 -->|"Endocrine / Safe-Mode Gain"| B1
  B1 --> OUT
  OUT --> SLEW
  SLEW --> WBC
  WBC -->|"50-200 Hz Joint Torques / PD Targets"| BODY
  BODY -->|"Telemetry + Realized Skill Progress"| IN
  IN --> B1
  IN --> B0
  B1 -->|"THAL RC Traces + Smooth 6x Contrast"| B6
```

### 5.1 Block-by-Block Functional Transformation Under Skill-Manifold Lifting

| `MVP-Full v4.1` Subsystem | Role on Raw Quadruped (`Demo 07`) | Transformed Role on RL/LBM Skill Manifold (Unitree G1) | Minimal Upgrade Required for SMDP Stability |
| :--- | :--- | :--- | :--- |
| **Port Contract (`INV-02`)** | `M = 4` hip oscillator drives, `K = 10` sensors, `P = 4` hip spindles | `M = d_z` (`8–16`) continuous latent skill coordinates $z_t \in [-1, 1]^{d_z}$ (projected onto $\mathbb{S}^{d_z-1}$ on the embodiment side); `P = d_p` realized macro-kinematic proprioception (CoM velocity, heading rate, stance height, hand pose velocity, primitive completion phase $\phi_t$) | **Zero change to `BlackBoxAgent` API!** Embodiment-side adapter maps $u \mapsto z$ and exposes primitive phase/completion as anonymous proprioceptive channels |
| **`B1_ACT` (`60 Hz` Local NLMS + RC Loop)** | Learns `4×4` hip-command → spindle-amplitude matrix $W_{\text{mot}}$ online; adapts to leg amputation | Learns the **local latent-to-body-outcome Jacobian** $W_{\text{mot}}: \Delta z_t \mapsto \Delta p_{\text{body}}$ online! When floor friction drops, a knee actuator weakens, or a payload changes CoM dynamics, `e_m` spikes immediately and NLMS recalibrates which latent direction $z$ actually yields the desired motion | Add **phase-gated update window** (only update $W_{\text{mot}}$ when the primitive is actively executing, not during Tier-1 emergency balance recovery) |
| **`B4` Striatum (Modes + U-Latch + IOR)** | Latches elementary motor chords (`0.18–1.5 s`) | **Natural SMDP Option Selector:** `B4` slots crystallize into **task-manifold attractor basins** (e.g., *"approach-low"*, *"pivot-left"*, *"bimanual-stabilize"*); U-shaped latch provides Harb's deliberation cost $c_{\text{delib}}$; `STN` + `IOR` immediately abort and ban a stalled skill coordinate | Extend max latch horizon (`1.5 s → 4.0 s`) scaled smoothly by realized primitive phase $\phi_t$ |
| **`B5 / CA3` (`232`-State Hippocampus)** | Stores `24`-step (`4.3 s`) delay line + `12×12` winning raw-motor sequences | **Task-Manifold Trajectory Memory:** At `0.5–1.0 s` per skill transition, a `12`-step CA3 Winning Sequence Engram suddenly spans **`6–12 seconds`** of coherent multi-skill humanoid behavior (*walk → crouch → grasp → lift → turn → place*) inside the **exact same `130 KB` hardware footprint**! | Record per-step elapsed duration $\tau_j$ in the `24`-stage delay line & `12×12` engrams so backward TD uses exact $\gamma^{\tau_j / \Delta t_0}$ |
| **`B6` Streaming Analog Cortex (`1D PCN`)** | Plans `H = 2` (`360 ms`) ahead over raw motor drives | **Abstract Task-Manifold Planner:** `H = 2` serial WTA lookahead over `0.8–1.5 s` skills now plans **`1.6–3.0 seconds` ahead** in abstract behavioral space, seamlessly composing `BFM-Zero` / `LBM` skills to satisfy `B0A` homeostatic and mission goals | Condition `dyn_1 / dyn_2` on macro-duration $\tau$ (or fixed-progress event boundaries); discount SMDP TD targets by $\gamma^{\tau/\Delta t_0}$; enforce `SPiRL`-style prior penalty against off-manifold $z$ proposals |
| **`B0A / B0B` Homeostasis, Pain & Sleep** | Caloric fuel `E_f / E_s`, capsize pain, actuator strain, NREM sleep | Real physical humanoid **battery SoC, motor-winding temperature, joint torque saturation, foot-slip strain, and structural collision nociception**—directly modulating skill vigor, triggering `Tier-1/2` interrupts, and consolidating successful skill-manifold transitions during overnight charging (`NREM`) | Hard-couple `B0A` metabolic burn to actual real-time mechanical power $\sum_i |\tau_i \dot{q}_i|$ and thermal rise (see Paper 19!) |

---

## Part 6 — Adversarial Red-Team: Six Failure Modes of Skill-Manifold SMDP Navigation

Before writing a single line of humanoid integration code, we apply the same adversarial rigor established in [Paper 16](./Hierarchical_Skill_Chunking_Literature_Audit_and_Red_Team.md) and surface **six concrete failure modes** that will break a naive skill-manifold lift:

### Failure Mode 1 — Off-Manifold Hallucination & Uninhabited Latent Pockets
- **Mechanism:** `MVP-Full`'s `B6` OU sweep explorer and `WTA` perturbation candidates sample points uniformly in $[-0.92, 0.92]^{d_z}$. If $\mathcal{M}_{\text{skill}}$ is a nonlinear submanifold (e.g., a VAE or diffusion latent space where valid human motions occupy thin shells), raw Euclidean exploration queries out-of-distribution coordinates $z_{\text{OOD}}$ where the frozen decoder $\pi_{\text{low}}(\cdot \mid x, z_{\text{OOD}})$ outputs erratic, unsafe joint spasms.
- **Required Guardrail:** Use **hyperspherically normalized, densely populated manifolds** (`ASE` / `BFM-Zero` where $z \in \mathbb{S}^{d_z-1}$ is uniformly trained across the sphere) AND/OR anchor `B6` exploration via a lightweight state-conditioned **skill prior** $p(z \mid x)$ (`SPiRL`, Pertsch et al., 2020) so out-of-support samples are projected back onto the valid manifold before execution.

### Failure Mode 2 — Mid-Primitive Dynamic Fall on Abrupt Skill Switching
- **Mechanism:** Unlike a 2-wheel rover or statically stable quadruped, a 29-DoF humanoid is dynamically unstable: interrupting a fast forward stride to execute a sudden backward crouch shifts target CoM velocity faster than foot placement can arrest linear momentum, causing a fall even though *both* primitives are individually safe.
- **Required Guardrail:** Enforce **Capture-Point / CoM-Aware Transition Tubes** (`FAST` CoM-aware control, `arXiv:2602.11929`; `SLERP` slew limits on $z_t$ coupled to double-support stance phase) and route all `Tier-1` emergency aborts into a dedicated active **perturbation-recovery basin** ($z_{\text{recover}}$) rather than dead-stick motor zeroing.

### Failure Mode 3 — Variable-Duration Credit Smearing & Attribution Ambiguity
- **Mechanism:** When a `2.5 s` skill encounters an obstacle at `0.5 s`, recovers at `1.2 s`, and reaches a goal at `2.5 s`, a coarse SMDP update at `t = 2.5 s` conflates three distinct physical events, slowing `B6` value convergence and corrupting `CA3` sequence engrams.
- **Required Guardrail:** Combine **event-segmented epoch boundaries** (automatically splitting an SMDP epoch whenever `|s_delta_mem|_∞ > 0.50`, `pain > 0.05`, or contact topology changes—identical to `MVP-Full v2.0`'s event segmentation!) with **exact $\gamma^{\tau / \Delta t_0}$ discounting** and **intra-option `180 ms` critic monitoring**.

### Failure Mode 4 — LBM Action-Chunk Open-Loop Blindness & Contact Chatter
- **Mechanism:** Diffusion / flow-matching LBMs (`TRI LBM 1.0`, `π0`) predict `16–50`-step action chunks (`0.25–1.0 s`). Executing a full chunk open-loop ignores tactile slip mid-grasp, whereas replanning every single `20 ms` tick destroys temporal coherence between multimodal diffusion modes (causing the arm to oscillate between grasping left vs. right of a handle!).
- **Required Guardrail:** Adopt **Real-Time Action Chunking (`RTC`, Physical Intelligence `π0.7`, `arXiv:2604.15483`)** for smooth receding-horizon inpainting across chunk boundaries, paired with `60 Hz` `B1` Golgi Ib force-compliance damping underneath the chunk's kinematic target pose.

### Failure Mode 5 — Substrate Non-Stationarity Under Sim-to-Real & Hardware Wear
- **Mechanism:** A pretrained `BFM-Zero` or `LBM 1.0` manifold assumes nominal motor strength, link inertia, and joint friction. Over months of physical service—backlash wear, overheating knee motors, bent fingers, or a heavy carried load—the actual physical outcome of latent point $z$ drifts away from its training behavior, reproducing the exact **HIRO / HAC substrate rot** diagnosed in Paper 16 §4.3.
- **Required Guardrail:** This is precisely where `MVP-Full v4.1`'s **continual online plasticity** shines: `B1_ACT`'s local NLMS immediately updates $W_{\text{mot}}$ to remap latent directions $z$ toward shifted physical outcomes, while `B6`'s continual Tag-and-Capture updates steer away from degraded regions of $\mathcal{M}_{\text{skill}}$ toward healthy compensatory skills (just as `v4.1` shifted to a 3-legged compensatory gait on Severed `FL` in Demo 07!).

### Failure Mode 6 — The "Frozen Primitive Ceiling" (When No Point on $\mathcal{M}_{\text{skill}}$ Suffices)
- **Mechanism:** Suppose a humanoid permanently loses 85% torque in its left ankle or must operate an unencountered industrial valve whose contact strategy lies completely outside the pretrained `BFM-Zero` / `LBM 1.0` manifold. Navigating *within* a strictly frozen manifold can select the best surviving gait or grasp, but cannot invent a brand-new low-level synergy absent from $\mathcal{M}_{\text{skill}}$'s span.
- **Required Guardrail:** Pair manifold navigation with **Parseval-bounded low-level residual plasticity** (`FAST` / `ASAP` delta-action adapters + `MVP-Full`'s `60 Hz` `B1` MOSAIC gain fields $G_{\text{eff}}$), allowing slow, KL-anchored online deformation of the primitive layer itself whenever `B0B_IMM` detects chronic unresolved motor error (`e_m` persistently elevated despite manifold re-routing).

---

## Part 7 — Synthesis & Bridge to Paper 19

This monograph establishes that lifting `MVP-Full v4.1` onto pretrained RL humanoid skill manifolds (`BFM-Zero`, `ULTRA`, `BeyondMimic`, `FAST`, `LeVERB`) and LBM action chunkers (`TRI LBM 1.0`, `π0.7 RTC`) is **mathematically well-posed, compatible with our zero-oracle black-box contract (`INV-01`/`INV-02`), and directly supported by 2024–2026 SMDP and whole-body control literature**—provided four structural rules are honored:
1. Replace fixed-step discounting with **exact physical-duration SMDP discounting** ($\gamma^{\tau / \Delta t_0}$) and event-segmented epoch splitting.
2. Operate over **continuous, prior-anchored hyperspherical latent manifolds** $z \in \mathcal{M}_{\text{skill}}$ rather than unblended discrete switchers.
3. Enforce a **three-tier intra-option interruption hierarchy** (`Capture-Point CBF` → `STN/NE` preemption → `SLERP / RTC` smooth blending) so longer feedback loops never become unsafe open-loop traps.
4. Keep **`B1` local NLMS + bounded residual plasticity** live beneath the manifold to absorb real-world wear, payload shifts, and actuator faults.

Yet this raises an urgent architectural question: **If frontier labs already stack a `7–10 Hz` VLM ("System 2") on top of a `50–200 Hz` RL/LBM motor layer ("System 1")—as in Figure's `Helix`, NVIDIA's `GR00T N1`, Physical Intelligence's `Hi Robot`, and `LeVERB`—why do we even need `MVP-Full v4.1` in between?** Answering that exact question—exposing the fatal structural void in every 2025–2026 two-tier humanoid stack—is the task of **[Paper 19: The Missing Autopoietic Middle](./The_Missing_Autopoietic_Middle_Humanoid_Control.md)**.

---

## Primary References

1. Sutton, R. S., Precup, D., & Singh, S. (1999). *Between MDPs and semi-MDPs: A framework for temporal abstraction in reinforcement learning*. Artificial Intelligence, 112(1–2), 181–211.
2. Bacon, P.-L., Harb, J., & Precup, D. (2017). *The Option-Critic Architecture*. AAAI 2017.
3. Harb, J., Bacon, P.-L., Klissarov, M., & Precup, D. (2018). *When Waiting is not an Option: Learning Options with a Deliberation Cost*. AAAI 2018.
4. Pertsch, K., Lee, Y., & Lim, J. J. (2020). *Accelerating Reinforcement Learning with Learned Skill Priors (SPiRL)*. CoRL 2020 (`arXiv:2010.11944`).
5. Arora, S., Tschiatschek, S., et al. (2022). *Option Transfer and SMDP Abstraction with Successor Features*. IJCAI 2022 (`arXiv:2110.09196`).
6. Peng, X. B., Guo, Y., Halper, L., Levine, S., & Fidler, S. (2022). *ASE: Large-Scale Reusable Adversarial Skill Embeddings for Physically Simulated Characters*. ACM TOG (SIGGRAPH 2022).
7. Tessler, C., Kasten, Y., Guo, Y., Mannor, S., Chechik, G., & Peng, X. B. (2023). *CALM: Conditional Adversarial Latent Models for Directable Virtual Characters*. SIGGRAPH 2023.
8. Tessler, C., Guo, Y., Nabati, O., Chechik, G., & Peng, X. B. (2024). *MaskedMimic: Unified Physics-Based Character Control Through Masked Motion Inpainting*. ACM TOG (`arXiv:2409.14393`).
9. He, T., Xiao, W., Lin, T., Luo, Z., Xu, Z., Jiang, Z., Kautz, J., Liu, C., Shi, G., Wang, X., Fan, L., & Zhu, Y. (2024). *HOVER: Versatile Neural Whole-Body Controller for Humanoid Robots*. (`arXiv:2410.21229`).
10. He, T., Gao, J., Xiao, W., Zhang, Y., Wang, Z., Wang, J., Luo, Z., He, G., Sobanbabu, N., Pan, C., Yi, Z., Qu, G., Kitani, K., Hodgins, J., Fan, L., Zhu, Y., Liu, C., & Shi, G. (2025). *ASAP: Aligning Simulation and Real-World Physics for Learning Agile Humanoid Whole-Body Skills*. (`arXiv:2502.01143`).
11. Liao, Q., Truong, T. E., Huang, X., Gao, Y., Tevet, G., Sreenath, K., & Liu, C. K. (2025). *BeyondMimic: From Motion Tracking to Versatile Humanoid Control via Guided Diffusion*. (`arXiv:2508.08241`).
12. Xue, H., Huang, X.-Y., Sastry, S., et al. (2025). *LeVERB: Humanoid Whole-Body Control with Latent Vision-Language Instruction*. (`arXiv:2506.13751`).
13. Li, Z., et al. (2025/2026). *BFM-Zero: A Promptable Behavioral Foundation Model for Humanoid Control Using Unsupervised Reinforcement Learning*. (`arXiv:2511.04131`).
14. Tirinzoni, A., Touati, A., Farebrother, J., Guzek, M., Kanervisto, A., Xu, Y., Lazaric, A., & Pirotta, M. (2025). *Zero-Shot Whole-Body Humanoid Control via Behavioral Foundation Models (Meta Motivo)*. ICLR 2025.
15. Shi, X., Lu, Z., et al. (2026). *FAST: General Humanoid Whole-Body Control via Pretraining and Fast Adaptation*. (`arXiv:2602.11929`).
16. ULTRA Authors (2026). *ULTRA: Unified Multimodal Control for Autonomous Humanoid Whole-Body Loco-Manipulation*. (`arXiv:2603.03279`).
17. SONIC / GRAIL Authors (2025–2026). *SONIC: Supersizing Motion Tracking for Natural Humanoid Whole-Body Control* (`arXiv:2511.07820`) & *GRAIL: Generating Humanoid Loco-Manipulation from 3D Assets and Video Priors* (`arXiv:2606.05160`).
18. TRI Large Behavior Models Team (2025). *A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation (LBM 1.0)*. Toyota Research Institute (`arXiv:2507.05331`).
19. Black, K., Brown, N., Driess, D., Esmail, A., Equi, M., Finn, C., Fusai, N., Groom, L., Hausman, K., Ichter, B., Jakubczak, S., Jones, T., Ke, L., Levine, S., Li-Bell, A., Mothukuri, M., Nair, S., Pertsch, K., Shi, L. X., Tanner, J., Vuong, Q., Walling, A., Wang, H., & Zhilinsky, U. (2024–2026). *π0*, *π0.5* (`arXiv:2504.16054`), & *π0.7: A Steerable Generalist Robotic Foundation Model with Emergent Capabilities* (Real-Time Action Chunking `RTC`, `arXiv:2604.15483`).
20. NVIDIA GR00T Team — Fan, L., Zhu, Y., et al. (2025). *GR00T N1: An Open Foundation Model for Generalist Humanoid Robots*. (`arXiv:2503.14734`).
21. Figure AI (2025). *Helix: A Vision-Language-Action Model for Generalist Humanoid Control*. Technical Release, February 20, 2025.
22. Internal RL Authors (2025). *Emergent Temporal Abstractions in Autoregressive Models Enable Hierarchical Reinforcement Learning*. (`arXiv:2512.20605`).
23. Hierarchical Active Inference Authors (2026). *Hierarchical Active Inference using Successor Representations*. (`arXiv:2604.15679`).
24. Jong, N. K., Hester, T., & Stone, P. (2008). *The Utility of Temporal Abstraction in Reinforcement Learning*. AAMAS 2008.
