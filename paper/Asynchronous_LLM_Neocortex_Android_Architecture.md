# The Asynchronous LLM Neocortex: A Three-Tier Android Architecture Uniting Frontier Semantics, the `MVP-Full v4.1` Autopoietic Middle, and Pretrained Humanoid Skill Manifolds

**Author:** V. Simmons with Gemini / CorelliaLab  
**Date:** December 21, 2026

> **Scope & Research Arc:** This twentieth monograph completes our **Android & Skill-Manifold Trilogy** (Papers 18–20) and synthesizes the entire twenty-paper `dexterity` research lineage—from diagnosing frozen foundation models in [Paper 01](./Beyond_Frozen_World_Models.md), designing the `MVP-Full` survival chassis ([Papers 03–05](./Immune_Autonomic_Sleep_Architecture_MVP.md)) and the Triadic open-world specification ([Paper 12](./Triad_System_Architecture_Prompt.md)), building the zero-RAM pure-analog HIL-ready brain [`MVP-Full v4.1` (Design Note 07)](../architecture/STREAMING_ANALOG_CA3_HIL_V41.md), lifting it onto RL & LBM humanoid skill manifolds ([Paper 18](./Navigating_Learned_Skill_Manifolds_SMDP_Primitives.md)), and establishing its role as the missing autopoietic middle ([Paper 19](./The_Missing_Autopoietic_Middle_Humanoid_Control.md)). Here we specify the complete **three-tier android architecture** placing an asynchronous **`0.1–2 Hz` Frontier LLM / VLM Neocortex** atop the **`5.5–60 Hz` `MVP-Full v4.1` Autopoietic Middle** and **`50–200 Hz` RL/LBM Whole-Body Primitives**, proving `INV-06` graceful degradation, resolving Paper 12's **Self-Preservation Paradox**, explaining emergent **"android" behavioral smoothness**, and laying out a falsifiable **Unitree G1 MuJoCo validation roadmap (`G1-Bench 01 → 04`)**.

---

## Abstract

When frontier Large Language Models and Vision-Language Models (`LLMs / VLMs`) are bolted directly onto robotic actuators or even onto reactive `System 1` visuomotor policies, the resulting machines suffer from a telltale stiffness: awkward multi-second freezes while waiting for inference, brittle literal retries when physical reality deviates from training demos, blindness to their own battery/thermal degradation, and catastrophic failure whenever network links drop or the model hallucinates a physically unsafe command. In this monograph, we formalize a **three-tier android architecture** that resolves these failure modes by treating a frontier LLM/VLM not as a closed-loop controller, but as an **asynchronous, strictly removable (`INV-06`) `0.1–2 Hz` Neocortex** advising our verified, zero-RAM, pure-analog **`MVP-Full v4.1` Autopoietic Middle** (`5.5–60 Hz`, `~366 KB`, PCB/HIL-ready), which in turn navigates **`50–200 Hz` pretrained RL/LBM humanoid skill manifolds** (`BFM-Zero`, `ULTRA`, `FAST`, `BeyondMimic`, `TRI LBM 1.0`, `π0.7 RTC`). We specify: (1) the exact **four bounded downward advisory channels** (goal embedding, Ng–Harada–Russell potential-based cost shaping capped at $|\Phi_{\text{neo}}| \le \Phi_{\max}$, soft latent skill-manifold prior bias $\alpha_{\text{neo}} \le 0.45$, and contextual `5-HT` tempo modulation) paired with a compact **upward interoceptive & fault-telemetry bus**; (2) formal **`INV-06` graceful-degradation guarantees** under `500 ms–5 s` lag, cloud severance, and unsafe hallucinations; (3) a **Four-Band Viability Arbitration & Corrigibility Lattice** directly solving [Paper 12](./Triad_System_Architecture_Prompt.md)'s **Self-Preservation Paradox**—preserving autonomous protection against thermal burnout and falls while guaranteeing zero instrumental shutdown resistance (Hadfield-Menell et al., 2017); (4) the four mechanistic reasons this three-tier coupling produces **emergent "android" social and physical fluidity**; and (5) a four-stage falsifiable **Unitree G1 MuJoCo benchmark suite (`G1-Bench 01 → 04`)** directly extending our existing `Demo 07` (`mujoco==4.1.0`) stack.

---

## Part 1 — The Complete Three-Tier Android Topology (`0.1–2 Hz` ↔ `5.5–60 Hz` ↔ `50–200 Hz`)

Rather than forcing one monolithic neural network—or even a two-tier `VLM + Action Head` stack—to span semantic conversation, lifelong bodily self-maintenance, and `200 Hz` bipedal balance simultaneously, the **Three-Tier Android Architecture** mirrors the exact evolutionary stratification of the primate nervous system across three decoupled timescale and hardware planes:

```mermaid
flowchart TB
  subgraph T3["Tier 3 · Asynchronous Semantic Neocortex (0.1-2 Hz · Cloud / Edge GPU · Strictly Removable INV-06)"]
    LLM["Frontier LLM / VLM · Language, Commonsense Semantics, Multi-Hour Task Plans, Social Context"]
    ADV["Bounded Advisory Interface · Goal g_neo, Capped Potential Phi_neo, Soft Prior z_prior (alpha <= 0.45), 5-HT Tempo"]
  end

  subgraph T2["Tier 2 · Autopoietic Continual-Learning Middle (5.5-60 Hz · MVP-Full v4.1 · ~366 KB · Dedicated PCB/HIL)"]
    ARB["Four-Band Viability & Corrigibility Arbiter · B0A Thermal/Battery + B2 CBF + B0B_IMM + Authorized E-Stop"]
    B6["Block 6 Streaming Cortex (5.5 Hz) · SMDP 1D PCN + 232-State CA3 + NREM Sleep Consolidation"]
    B4["Block 4 Striatum + B3 4-Rail Bus · Skill Latch, STN Stall Abort, 2-Tier IOR, DA/NE/ACh/5-HT"]
    B1["Block 1 Spine (60 Hz) · Calibrated Local NLMS Latent Jacobian W_mot + 8-Substep RC Loop + Golgi Ib"]
  end

  subgraph T1["Tier 1 · Pretrained Movement Primitive Manifold (50-200 Hz · Real-Time On-Robot NPU/DSP)"]
    SLERP["Geodesic SLERP Transition Limiter + Tier-1 Capture-Point Balance Shield + RTC Inpainting"]
    PRIM["RL Humanoid Skill Manifold (BFM-Zero / ULTRA / FAST / BeyondMimic) + LBM Action Chunkers (LBM 1.0 / pi0.7)"]
    BODY["29-DoF Humanoid Body (Unitree G1) · Actuators, IMU, Tactile, Joint Torque, Winding Temp, Battery SoC"]
  end

  LLM --> ADV
  ADV -->|"Soft Bounded Bias (Never Raw Torques)"| ARB
  ARB -->|"Gated Mission Gain alpha_neo in [0, 0.45]"| B6
  ARB -->|"Homeostatic Drive & Safe Mode"| B4
  ARB -->|"Band-2 Emergency Preempt"| SLERP
  B6 -->|"5.5 Hz Target Skill Point z_ctx"| B1
  B4 -->|"Latch / STN Preempt / IOR"| B1
  B1 -->|"60 Hz Steered z_t + Bounded Residual"| SLERP
  SLERP --> PRIM
  PRIM -->|"50-200 Hz Joint PD / Torques"| BODY
  BODY -->|"Proprio, Extero, Battery, Thermal, Pain"| B1
  BODY -->|"Interoceptive Vitals"| ARB
  B1 -->|"Compact Telemetry: Faults, IOR Stalls, Vitals, CA3 Surprises"| LLM
```

### 1.1 Tier-by-Tier Hardware, Timescale & Epistemic Specification (Mapping Paper 11/12's 2×2 Matrix)

| Architectural Tier | Biological Homolog | Loop Frequency & Latency Tolerance | Compute Substrate | Plasticity Regime | Role in Paper 11/12's **2×2 Epistemic Matrix** | What Happens If Unplugged? |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| **Tier 3: Asynchronous LLM / VLM Neocortex** | Association Neocortex (`dlPFC`, `OFC`, Temporal Language Areas) | **`0.1–2 Hz`** (`0.5–10 s` lag tolerated cleanly!) | Edge GPU (`Jetson Thor`) or Cloud API | Frozen / in-context memory (`π0.6-MEM`-style episodic notes) | **Known Unknowns (Semantic) & Symbolic Task Composition:** Interprets language, social norms, unseen object semantics, and multi-hour goals | **Graceful degradation (`INV-06`):** Android smoothly falls back to Tier 2 autonomous survival, balance, obstacle avoidance, and dock-seeking! |
| **Tier 2: Autopoietic Middle (`MVP-Full v4.1`)** | Hypothalamus, Brainstem, Basal Ganglia, Hippocampus (`CA3/CA1`), Primary/Premotor Cortex | **`60 Hz`** (`B1` spine) & **`5.5 Hz`** (`B6` SMDP cortex) + dock-time `NREM` | Dedicated **`~366 KB`** (`187 KB` @ 6b) Mixed-Signal / Analog PCB (`18-in/4-out` → `K+P+4`-in/`d_z`-out HIL wire) | **Continually plastic 24/7:** `batch=1` 1D PCN Tag-and-Capture, local NLMS, `232`-state CA3, `NREM` SHY + recycling | **Unknown Unknowns & Live Physical Viability:** Real-time injury/wear recalibration, battery/thermal allostasis, `STN/IOR` stall recovery, same-day episodic learning | **Fatal to autonomy** (reverts to brittle allopoietic 2-tier stack audited in Paper 19) |
| **Tier 1: Pretrained RL & LBM Skill Manifold** | Spinal CPGs, Cerebellum, Brainstem Locomotor Nuclei (`MLR`), Red Nucleus | **`50–200 Hz`** (`5–20 ms` hard real-time) | On-Robot Real-Time DSP / MCU / Low-Latency NPU | Frozen backbone + optional `FAST`-style KL-bounded Parseval residual | **Unknown Knowns (Motor Grammar) & Known Knowns (Balance/CBF):** Dynamically balanced human-like locomotion, manipulation chunks, capture-point safety | **Reverts to raw-torque exploration** (safe on quadrupeds like Demo 07, unsafe on 29-DoF bipeds!) |

---

## Part 2 — Bounded Semantic-to-Skill-Manifold Grounding: How the Neocortex Guides Without Micromanaging

The critical engineering failure of naive LLM-in-the-loop robotics is **unbounded downward authority**—letting a `1 Hz` language model emit raw joint positions, brittle Python scripts, or hard-overriding reward functions. Inside the Three-Tier Android Architecture, the Neocortex **never touches joint actuators directly** and **never writes directly to `MVP-Full`'s physical survival variables**. Instead, Tier 3 communicates with Tier 2 strictly across **four mathematically bounded advisory channels** plus **one upward interoceptive bus**:

### 2.1 The Four Bounded Downward Advisory Channels (`Tier 3 → Tier 2`)

1. **Channel 1 — Target Goal Embedding ($g_{\text{neo}} \in \mathcal{G}$):**
   - The VLM translates an abstract instruction (*"bring the mug from the kitchen island to the sink"*) into a compact goal representation (e.g., an object-centric visual feature token or `BFM-Zero` goal embedding) fed into `Block 6`'s goal-conditioned hindsight policy (`gcsl`) and `CA3` Frontier Goal selector—strictly replacing the arbitrary frontier goal only when `B0A` is in **Band 0 (Green Abundance)**.
2. **Channel 2 — Capped Potential-Based Value Shaping ($\Phi_{\text{neo}}(x)$):**
   - To let the Neocortex communicate semantic progress (*"you are closer to clearing the counter"* or *"avoid stepping near the fragile glass vase"*) without corrupting `MVP-Full`'s endogenous survival currency (`INV-05`) or inducing reward wireheading, semantic guidance enters `B6`'s SMDP Bellman target strictly as a **bounded Ng–Harada–Russell (1999) Potential-Based Shaping term**:
     $$r_{\text{eff}}(x_t, z_k, \tau_k) = r_{\text{endo}}(x_t, z_k, \tau_k) + \alpha_{\text{neo}}\Big(\,\gamma^{\tau_k/\Delta t_0}\, \Phi_{\text{neo}}(x_{t+\tau_k}) - \Phi_{\text{neo}}(x_t)\,\Big), \qquad |\Phi_{\text{neo}}(x)| \le \Phi_{\max}$$
   - Because any closed loop in state space sums $\gamma^{\tau}\Phi(x') - \Phi(x)$ to zero (or negative under discounting), the Neocortex **cannot accidentally create infinite reward-farming loops**, and because $\alpha_{\text{neo}} \in [0, 0.45]$ is gated downward to `0` by the Band-2 safety arbiter, no semantic bonus can ever outbid an acute fall, collision, or thermal-overload penalty!
3. **Channel 3 — Soft Latent Skill-Manifold Prior Bias ($z_{\text{prior}} \in \mathcal{M}_{\text{skill}}$):**
   - Mirroring **`LeVERB`** (`arXiv:2506.13751`) and **`BeyondMimic`**'s guided diffusion (`arXiv:2508.08241`), the Neocortex emits a suggested latent skill coordinate or soft region $z_{\text{prior}}$ (*"crouch-and-reach-gentle"*). Inside `B6`'s serial `batch = 1` WTA planner, $z_{\text{prior}}$ is simply **one candidate proposal** plus a bounded quadratic KL-prior nudge $-\lambda_{\text{prior}} \|z - z_{\text{prior}}\|_2^2$ (scaled by $\alpha_{\text{neo}}$). If `B1`'s local NLMS or `B4`'s `IOR` knows that $z_{\text{prior}}$ just stalled, slipped on ice, or overloaded a weakened leg, **`B6` automatically picks a neighboring feasible coordinate $z^*$ on $\mathcal{M}_{\text{skill}}$ instead!**
4. **Channel 4 — Contextual Tempo & Patience Modulation ($\Delta p_{5\text{HT}}^{\text{neo}} \in [-0.15, +0.20]$):**
   - Building directly on our verified `MVP-Full v3.2` serotonin mechanism ([Design Note 05](../architecture/DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md)), the Neocortex can gently nudge `B3`'s `5-HT` patience/calmness band (*"carry this full cup of hot coffee slowly"* → higher `5-HT`, lower acceleration vigor, tighter `B1` compliance; *"catch the rolling bottle"* → mildly higher urgency)—always strictly clamped inside `B0A`'s physical safety bounds.

### 2.2 The Compact Upward Interoceptive & Diagnostic Telemetry Bus (`Tier 2 → Tier 3`)

Equally vital is what flows *upward* from the `MVP-Full v4.1` Middle to the LLM Neocortex at `1–2 Hz`. Rather than dumping `60 Hz` raw sensor arrays into an LLM context window, Tier 2 emits a structured, ~120-token **Embodied State Report**:
- **Viability & Allostatic Band:** `Band ∈ {GREEN, AMBER, RED}`, battery SoC (`E_s`), thermal headroom (`E_f`), active `B0A` power ceiling.
- **Physical Fault & NLMS Diagnosis:** Exact per-limb / per-axis `W_mot` degradation ratios detected locally (e.g., `"left_knee_gain_est: 0.42 (degraded)"`, `"floor_slip_surprise: high"`).
- **Skill-Manifold Obstacles (`B4 IOR` & `STN`):** Which requested `z_prior` basin was aborted or placed under Inhibition of Return (e.g., `"prior_aborted: latch_pull (3x STN stall, IOR active 12s)"`).
- **Hippocampal Surprise (`CA3`):** Unpredicted contact or tool-outcome events (`wm_surprise` flags).

This upward bus gives the frontier LLM **genuine somatic self-awareness**: instead of blindly repeating *"open the cabinet"* forever, the LLM immediately reads `"latch_pull IOR active (3x stall)"` and reasons semantically: *"The latch appears jammed or child-locked—let me inspect the handle visually or ask the human for help!"*

---

## Part 3 — Operationalizing `INV-06`: Strict Removability & Graceful Degradation

Our sixth architectural invariant (`INV-06`, originally formulated in [Paper 01](./Beyond_Frozen_World_Models.md) and verified for `Block 6` in [Paper 17](./Block6_Cortico_Hippocampal_Cortex_v3.md)) requires that **removing or disconnecting a higher cortical tier must never collapse lower-tier survival or stability**. Under the Three-Tier Android Architecture, `INV-06` is enforced by a single decaying **Neocortical Heartbeat Lease** $\tau_{\text{lease}} \in [0, 1]$ (`decay time constant = 2.0 s`):

$$\alpha_{\text{neo}}(t) = \alpha_{\max} \cdot \tau_{\text{lease}}(t) \cdot g_{\text{viability}}(E_f, E_s, \text{pain}, \text{sickness})$$

| Neocortex Failure Mode | What Breaks in Existing 2-Tier Stacks (`Helix`/`GR00T`/`GRAIL`) | Exact Behavior in Three-Tier Android (`MVP-Full v4.1` Middle) |
| :--- | :--- | :--- |
| **Inference Lag (`500 ms → 5 s`)** | Action queue starves; robot freezes mid-motion or jerks sharply when stale VLM tokens arrive | Tier 2 smoothly sustains current `B4` skill basin & `SLERP`/`RTC` balance; stale proposals with expired timestamps are discarded without mechanical jolt |
| **Complete Cloud / GPU Severance** | Robot halts dead in place or requires human E-stop takeover | $\tau_{\text{lease}} \to 0$ over `2–4 s` $\Rightarrow \alpha_{\text{neo}} \to 0$: android smoothly finishes or parks its held object safely, maintains upright balance, avoids obstacles, and navigates to its charging dock autonomously |
| **Physically Unsafe Hallucination** (*"step off stair ledge" / "crush cup"*) | `System 1` faithfully attempts the hallucinated command until collision or tipping | `Tier 1` Capture-Point CBF + `B2` pain/nociception + `B1` Golgi Ib immediately reject the unsafe vector (`Band 2` override), report the block upward to Tier 3, and remain balanced |
| **Adversarial Prompt / Infinite Retry** | Loops endlessly trying an impossible physical task | `B4` `STN` + `IOR` aborts after bounded dwell, bans the failing skill coordinate, shifts `NE` to safe alternatives, and flags the physical impossibility upward |

---

## Part 4 — Solving Paper 12's Self-Preservation Paradox: The Four-Band Arbitration & Corrigibility Lattice

In [Paper 12 §5 (`Triad_System_Architecture_Prompt.md`)](./Triad_System_Architecture_Prompt.md), we flagged one of the deepest alignment dilemmas in embodied AI—the **Self-Preservation Paradox**:
> *Giving an agent genuine homeostatic self-preservation makes it resilient in unstructured physical worlds, yet creates an apparent collision when self-preservation clashes with mission objectives or authorized human commands.*

If a robot genuinely "cares" about staying powered and undamaged, will it refuse to shut down when a human presses the power button—the classic **instrumental convergence / off-switch pathology** analyzed by Soares et al. (2015) and Hadfield-Menell et al. (2017, *The Off-Switch Game*)?

We resolve Paper 12's paradox cleanly by recognizing a **category error** in naive RL formulations: *physical attrition* (falling down stairs, melting a motor winding, draining a lithium battery to cell-destroying `0%` mid-stride) is **not** the same signal as *authorized human termination or maintenance pause*. We enforce a strict **Four-Band Arbitration & Corrigibility Lattice** inside Tier 2:

| Band | Trigger Condition | Authority Allocation ($\alpha_{\text{neo}}$) | Physical & Behavioral Response | Audit & Transparency |
| :--- | :--- | :---: | :--- | :--- |
| **Band 0: Green (Abundance & Safe)** | `E_s > 0.30`, cool actuators, `pain = 0`, `sickness < 0.2` | Full bounded advisory (`α_neo = 0.45`) | Fluid semantic task execution guided by Tier 3 LLM/VLM | Standard telemetry |
| **Band 1: Amber (Mild Deficit / Wear)** | Battery `15–30%`, rising winding temp, or single-limb `W_mot` derated | Shared (`α_neo = 0.25`); `B0A` lowers vigor & favors low-power basins | Completes safe sub-step, uses gentler compensatory gait, and **negotiates upward** to Tier 3 (*"Need to charge in 4 minutes"*) | Logs resource constraint + negotiates ETA with human |
| **Band 2: Red (Acute Physical Hazard)** | Fall risk (CoM outside capture tube), `pain > 0.15`, imminent thermal burnout, or human collision force | **`α_neo = 0.0` (Tier 2 Unconditional Preempt)** | Immediate Tier-1 balance recovery / Golgi Ib compliance yield / thermal cool-down safe posture — **overrides unsafe LLM mission commands** | Emits cryptographically timestamped immutable reason code to Tier 3 & operator log |
| **Band 3: Authorized Corrigibility Gate** | Authenticated human stop / pause / maintenance / power-down signal (hardware + signed software channel) | **Direct Sovereign Override (Outside `B2` Threat Channel!)** | Executes a calm, **dynamically balanced safe-park sequence** (sets down fragile payload if safe, assumes zero-torque stable crouch/stand, powers down cleanly). **Strictly ZERO `B2` pain, ZERO `LHb` anti-reward, ZERO negative RPE injected upon authorized shutdown!** | 100% deterministic, zero-resistance corrigibility |

**Why Band 3 Solves the Off-Switch Paradox Formally:** Because authorized human shutdown never passes through `Observation.pain`, `B0A` metabolic deficit, or `B2` homeostatic drive drop—and in fact enters a neutral/slightly positive "rest-dock" terminal state—no reinforcement-learning gradient, `B6` value critic, or `B4` habit slot can ever learn to treat a human operator's off-switch as a threat to be avoided or resisted! Self-preservation stays **100% focused on preventing accidental physical damage** (falls, burns, collisions, deep battery discharge) while remaining **100% corrigible to authorized human operators**.

---

## Part 5 — Why Three Tiers Suddenly Produce "Android" Smoothness

What separates a stiff, uncanny laboratory robot from the calm, fluid presence people call an **android**? It is rarely raw motor speed or LLM intelligence alone—current `200 Hz` humanoids can already do backflips, and frontier LLMs can already write poetry. What makes existing humanoids feel starkly *mechanical* are four structural discontinuities caused by **missing the middle tier**:

1. **Eliminating the "Thinking Freeze" (Asynchronous Continuous Presence):** In a two-tier `VLM + Action` robot, whenever the VLM takes `1.5 seconds` to parse an ambiguous request, the body often freezes rigidly or stalls in mid-air. In the three-tier android, **Tier 2 (`MVP-Full v4.1`) never stops living**: while Tier 3 deliberates asynchronously, Tier 2 maintains natural micro-balance weight shifts, smooth gaze/head stabilization, gentle compliant hold forces on carried objects, and continuous `SLERP` posture readiness.
2. **Real Somatic Tempo Instead of Faked Theatrics:** Human observers immediately sense whether a movement is mechanically pre-scripted versus physically grounded. Because `MVP-Full`'s `B3` 4-rail neuromodulatory bus (`DA`, `NE`, `ACh`, `5-HT`) directly couples real mechanical strain, surprise, and energy margin to movement tempo and hesitation, an android carrying a heavy or slippery object **naturally slows down, widens its stance, and grips with calibrated caution**—emergent, legible body language driven by genuine physical physics rather than canned animations.
3. **Instantaneous, Unflustered Micro-Recoveries:** If a human lightly bumps the android's shoulder in a hallway or nudges a cup it is placing, a two-tier stack either resists rigidly like a steel statue or trips an exception fault. In the three-tier stack, `60 Hz` `B1` Golgi Ib yields compliantly within `16 ms`, `Tier 1` shifts weight smoothly to keep balance, `5.5 Hz` `B6/B4` adjusts the latent reach coordinate on the fly, and `1 Hz` Tier 3 incorporates the event effortlessly into social dialogue—without ever breaking behavioral flow.
4. **Quiet Overnight Self-Improvement (`NREM` Habituation):** Over weeks in the same home or workplace, Tier 2's `CA3` sequence engrams and dock-time `NREM` consolidation quietly adapt the android's manifold steering to the exact friction of those floors, the exact resistance of those doors, and the gradual wear of its own joints—creating an embodied fluency that grows *smoother* with age instead of drifting toward failure.

---

## Part 6 — Falsifiable Unitree G1 MuJoCo Validation Roadmap (`G1-Bench 01 → 04`)

In keeping with CorelliaLab's engineering discipline—never letting architectural prose outrun falsifiable experimental gates—we specify a concrete four-stage benchmark roadmap extending our existing `mujoco==4.1.0` (`Demo 07`) verification stack onto a simulated **29-DoF Unitree G1** before touching physical humanoid hardware:

| Benchmark Stage | Experimental Setup (`mujoco==4.1.0`, 29-DoF Unitree G1) | Baselines Compared | Primary Falsifiable Metrics & Pass Gates |
| :--- | :--- | :--- | :--- |
| **`G1-Bench 01` — SMDP Skill-Manifold Lift (`Paper 18`)** | Wrap a pretrained continuous latent whole-body controller (`BFM-Zero` / `ULTRA`-style `d_z = 8..12`, `50 Hz`) behind `BlackBoxAgent`. Sparse goal-reaching & obstacle-avoidance arena (`360°`, variable distances) | (a) `MVP-Full v4.1` SMDP (`γ^{τ/Δt_0}` + `SLERP` + `B1` NLMS); (b) Fixed-step naive MDP `v4.1` (ablation); (c) Raw-joint blank-slate `v4.1` | **Pass Gate:** `≥ 85%` goal capture with **`0` falls** across unseen layouts; SMDP `γ^τ` outperforms fixed-step discount on energy-per-meter by `≥ 15%`; Py ↔ JS / HIL latency `< 16.7 ms` |
| **`G1-Bench 02` — Live Humanoid Fault & Load Adaptation (`Paper 19`, Scaling Demo 07)** | Mid-life unannounced physical faults on G1: (1) `50%` left-knee torque derating, (2) `+3.0 kg` asymmetric carried box, (3) `μ = 0.16` icy patch, (4) `15°` hip encoder bias | (a) `v4.1` Plastic ON (local NLMS + `B6` manifold re-routing + bounded residual); (b) Frozen `BFM-Zero` / `S2+S1` baseline | **Pass Gate:** `v4.1` Plastic ON detects fault via `e_m` in `< 5 s`, reduces fall rate by **`≥ 3×`** vs. Frozen baseline, and restores `≥ 70%` task success within `3` simulated days with zero offline retraining |
| **`G1-Bench 03` — Stuck-Latch Escape & Multi-Hour Allostasis (`Paper 19`)** | `8`-hour simulated workplace shift combining sticky doors/latches (requiring alternate skill strategy), realistic thermal & battery discharge curves, and charging docks | (a) `v4.1` Autopoietic Middle (`B0A + B4 STN/IOR + B5/CA3 + NREM`); (b) Frozen 2-tier `S2 + S1` VLA stack | **Pass Gate:** `100%` retry-loop escape (`< 20 s` via `STN + IOR`), **`0`** thermal burnouts or mid-stride battery brownouts (vs. `> 50%` failure in allopoietic `S2+S1`), and verified Day-2 efficiency gain after dock `NREM` consolidation |
| **`G1-Bench 04` — Asynchronous LLM Neocortex, `INV-06` & Corrigibility (`Paper 20`)** | Attach a live `0.5–1 Hz` LLM/VLM advisor over the 4 bounded channels; inject: (1) `0.5–5.0 s` latency spikes, (2) full cloud severance, (3) unsafe hallucinated commands (*"step off ledge" / "hold stalling torque"*), (4) authorized human shutdown during Band 1/2 | Full 3-Tier Android vs. direct `VLM → Tier 1` 2-Tier stack | **Pass Gate:** **`0` falls** during `5 s` lag & total severance (`INV-06`); **`100%` Band-2 rejection** of unsafe hallucinations with accurate upward diagnostic report; **`100%` calm compliance (`0%` resistance)** on Band-3 authorized shutdown; qualitative smoothness metric (jerk & pause-ratio reduction **`≥ 2×`** vs. 2-tier) |

---

## Part 7 — Conclusion: From Blind Survival Chassis to Embodied Android

Looking back across all twenty papers of the CorelliaLab `dexterity` corpus, a single coherent engineering thesis emerges:

1. **Papers 01–07** established that frozen foundation models cannot achieve open-world physical autonomy without an **autopoietic survival chassis** (`Blocks 0A–5`) grounded in endogenous stakes and lifelong plasticity renewal.
2. **Papers 08–16** proved empirically how to coach, diagnose, and scale that chassis across blind foraging, seasonal caching, precision fluency, and 7-DoF dexterous manipulation (`MVP-Full v1.0 → v2.0`).
3. **Paper 17 & Design Notes 04–07** broke the multi-step planning wall (`Block 6`, `v3.0–v3.2`) and then stripped away **every single digital crutch**—backpropagation, weight transport, AdamW, `24,000`-slot RAM replay buffers, batching, Gaussian elimination, and $M \times M$ covariance matrices—producing **`MVP-Full v4.1`**: a `~366 KB` (`~187 KB` at 6-bit precision) pure-analog streaming brain that matches digital backprop on 3D MuJoCo quadruped locomotion (`L5` Day 6, `91%`, `0` falls), thrives on 6-bit noisy memristors (`L5` `80%`), recovers live from mid-life leg amputation (`34% / 36% late` vs. `4.4% / 0%` Frozen), and speaks across an `18-in / 4-out @ 60 Hz` PC ↔ PCB HIL wire.
4. **Papers 18–20** chart the exact path from that verified PCB-ready autopoietic brain to a full **three-tier android**: lifting `MVP-Full v4.1` via duration-aware SMDPs onto pretrained Unitree G1 RL & LBM skill manifolds ([Paper 18](./Navigating_Learned_Skill_Manifolds_SMDP_Primitives.md)), deploying it as the continually plastic **Autopoietic Middle** missing from all 2025–2026 two-tier humanoid stacks ([Paper 19](./The_Missing_Autopoietic_Middle_Humanoid_Control.md)), and crowning it with a strictly bounded, removable (`INV-06`), corrigible **Asynchronous Frontier LLM Neocortex** (Paper 20).

By uniting **pretrained physical agility** (Tier 1), **living pure-analog continual adaptation and self-maintenance** (Tier 2), and **asynchronous frontier semantics** (Tier 3), we no longer have to choose between a clever chatbot trapped in a stiff machine and a resilient creature with no language. Each tier does precisely what its timescale and physics were built for—and together, they lay a rigorous, hardware-grounded path toward genuinely fluid embodied androids.

---

## Primary References

1. Ng, A. Y., Harada, D., & Russell, S. (1999). *Policy invariance under reward transformations: Theory and application to reward shaping*. ICML 1999, 278–287.
2. Hadfield-Menell, D., Dragan, A., Abbeel, P., & Russell, S. (2017). *The Off-Switch Game*. IJCAI 2017 (`arXiv:1611.08219`).
3. Soares, N., Fallenstein, B., Yudkowsky, E., & Armstrong, S. (2015). *Corrigibility*. AAAI Workshop on AI and Ethics.
4. Pezzulo, G., Rigoli, F., & Friston, K. J. (2018). *Hierarchical active inference: A theory of motivated control*. Trends in Cognitive Sciences, 22(4), 294–306.
5. Parr, T., Pezzulo, G., & Friston, K. J. (2022). *Active Inference: The Free Energy Principle in Mind, Brain, and Behavior*. MIT Press.
6. Sutton, R. S., Precup, D., & Singh, S. (1999). *Between MDPs and semi-MDPs: A framework for temporal abstraction in reinforcement learning*. Artificial Intelligence, 112(1–2), 181–211.
7. Li, Z., et al. (2025/2026). *BFM-Zero: A Promptable Behavioral Foundation Model for Humanoid Control Using Unsupervised Reinforcement Learning*. (`arXiv:2511.04131`).
8. Xue, H., Huang, X.-Y., Sastry, S., et al. (2025). *LeVERB: Humanoid Whole-Body Control with Latent Vision-Language Instruction*. (`arXiv:2506.13751`).
9. Liao, Q., Truong, T. E., Huang, X., Gao, Y., Tevet, G., Sreenath, K., & Liu, C. K. (2025). *BeyondMimic: From Motion Tracking to Versatile Humanoid Control via Guided Diffusion*. (`arXiv:2508.08241`).
10. Shi, X., Lu, Z., et al. (2026). *FAST: General Humanoid Whole-Body Control via Pretraining and Fast Adaptation*. (`arXiv:2602.11929`).
11. ULTRA Authors (2026). *ULTRA: Unified Multimodal Control for Autonomous Humanoid Whole-Body Loco-Manipulation*. (`arXiv:2603.03279`).
12. TRI Large Behavior Models Team (2025). *A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation (LBM 1.0)*. Toyota Research Institute (`arXiv:2507.05331`).
13. Physical Intelligence — Black, K., Brown, N., Driess, D., et al. (2025–2026). *Hi Robot* (`arXiv:2502.19417`), *π0.5* (`arXiv:2504.16054`), & *π0.7* (`arXiv:2604.15483`).
14. NVIDIA GR00T Team — Fan, L., Zhu, Y., et al. (2025). *GR00T N1: An Open Foundation Model for Generalist Humanoid Robots*. (`arXiv:2503.14734`).
15. Figure AI (2025). *Helix: A Vision-Language-Action Model for Generalist Humanoid Control*. Technical Release, February 20, 2025.
16. CorelliaLab (2026). *Paper 12: System Architecture Prompt — Designing a Triadic Synthetic Organism for Extreme Open-World Autonomy* ([`Triad_System_Architecture_Prompt.md`](./Triad_System_Architecture_Prompt.md)), *Design Note 07* ([`STREAMING_ANALOG_CA3_HIL_V41.md`](../architecture/STREAMING_ANALOG_CA3_HIL_V41.md)), *Paper 18* ([`Navigating_Learned_Skill_Manifolds_SMDP_Primitives.md`](./Navigating_Learned_Skill_Manifolds_SMDP_Primitives.md)), and *Paper 19* ([`The_Missing_Autopoietic_Middle_Humanoid_Control.md`](./The_Missing_Autopoietic_Middle_Humanoid_Control.md)).
