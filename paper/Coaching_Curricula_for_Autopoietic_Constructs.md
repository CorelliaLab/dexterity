# Coaching Curricula for Autopoietic Constructs: Knee-Stopped Logarithmic Progression, Appendage Scaffolding, Humane Aversive Boundaries, and Seasonal Caching Transfer

**Date:** December 11, 2026

> **Scope & Epistemic Stance:** This thirteenth companion paper translates the theoretical findings of Papers 08–12 ([Metabolism & Novelty Seeking](./Metabolism_Homeostasis_and_Novelty_Seeking.md), [Cultivating Curiosity](./Cultivating_Curiosity.md), [Engineered vs. Grown Curiosity](./Engineered_vs_Grown_Curiosity.md), [Architectures of Adaptation](./Architectures_of_Adaptation.md), and the [Triadic Architecture Prompt](./Triad_System_Architecture_Prompt.md)) into a concrete, scientifically grounded **world-side coaching curriculum** for embodied, embodiment-agnostic autopoietic agents (`MVP-Full`). Keeping the organism core strictly fixed and zero-cheat ([`organism/INTERFACE.md`](../organism/INTERFACE.md)), we examine five interlocking design questions: **(1)** replacing flat-asymptote training with **knee-stopped logarithmic coaching** organized as *Curriculum → Classes → Lessons*; **(2)** solving multi-effector action dilution (observed between Demo 01 and Demo 02) through **antecedent arrangement** and physical scaffolding; **(3)** auditing `MVP-Full`'s existing nociceptive receptor pathways and grounding negative feedback in **LIMA / Humane Hierarchy** ethics; **(4)** coaching multi-step food caching via **backward chaining, bridging treats, and schedule fading** into accelerated seasonal cycles; and **(5)** distinguishing what pure coaching can unlock in frozen `MVP-Full` v1.0 from three falsifiable, embodiment-agnostic architectural hypotheses.

---

## Abstract

When an embodiment-agnostic autopoietic organism moves from simple locomotion (`M = 2` wheels) to multi-effector manipulation (`M = 4`: wheels, jaw grip, explicit eating), naive immersion in a complex ecology causes severe behavioral degradation: the agent struggles even to acquire basic foraging fluency because unguided motor exploration diffuses across competing appendages. Drawing on motor control theory, psychophysics, wild animal teaching, operant conditioning, hoarding endocrinology, and precautionary sentience ethics, this paper formulates a **world-side coaching curriculum** that pre-seeds multi-appendage competence and resource-storage habits without modifying or hardcoding task semantics into the organism. First, we derive the curvature geometry of logarithmic difficulty schedules and justify **stopping each Class slightly past the knee** so coaching remains inside the homeostatic *Abundance/Performance* regime and the *85% Rule* optimal challenge zone. Second, we apply biological *antecedent arrangement*—mirroring how adult meerkats provision young pups with disabled prey—by anchoring food in an immovable "feed tube" during Class 1 before unlocking carrying and caching in Class 2. Third, we audit `MVP-Full`'s five built-in nociceptive and non-painful anti-reward pathways (`Observation.pain`, `LHb → D2` omission, stagnation frustration, and slot fatigue) and adopt the six-level **Humane Hierarchy (LIMA)**, reserving nociceptive pain strictly for authentic physical hazards while using antecedent design, extinction, and brief negative-punishment time-outs during coaching. Fourth, we design an operant **bridging-treat and schedule-fading protocol** for Class 2–3 caching, followed by an **accelerated multi-season ecology** (alternating Abundance and Famine cycles) to evaluate genuine behavioral transfer. Finally, we specify a falsifiable benchmark protocol distinguishing coaching gains on the frozen `MVP-Full` v1.0 baseline from minimal embodiment-agnostic upgrades such as interoceptive thalamic projection.

---

## Part 1 — From Training to Coaching: Taxonomy and the Mathematics of the Knee-Stopped Logarithmic Curve

### 1.1 Terminology: Coaching, Curriculum, Classes, and Lessons

In [Paper 09](./Cultivating_Curiosity.md), we argued that exploratory agency cannot be coerced through rigid compliance drills; instead, a teacher engineers environmental contingencies under which self-initiated action is safe, legible, and progressively richer. To keep terminology consistent across code, benchmarks, and literature, we adopt a four-level hierarchy replacing earlier "Program / Class" labels:

1. **Coaching:** The overarching world-side educational stance. Rather than altering weights or injecting semantic labels, the coach shapes physical affordances, spatial geometry, and temporal cadence while treating the organism strictly as an opaque `BlackBoxAgent`.
2. **Curriculum:** The complete multi-competency developmental sequence experienced before free-living ecological deployment.
3. **Class:** A thematic unit targeting one functional competency (e.g., *Class 1: Feeding & Olfactory Foraging*, *Class 2: Caching Mechanics*, *Class 3: Abundance–Scarcity Arbitration*).
4. **Lesson:** An individual difficulty rung $i \in \{0, 1, \dots, N-1\}$ inside a Class, governed by a calibrated progression curve and mastery gate.

### 1.2 Why Logarithmic Progression Aligns with Psychophysics and Motor Learning

In Demos 01 and 02 ([`worlds/foraging_cache/python/world.py`](../worlds/foraging_cache/python/world.py)), difficulty progresses via a normalized logarithmic schedule evaluated at power-spaced lesson coordinates:

$$
x_i = x_{\max}\left(\frac{i}{N-1}\right)^p, \qquad y(x) = \frac{\ln(1 + k x)}{\ln(1 + k x_{\max})}, \qquad d_i = d_{\min} + (d_{\max} - d_{\min})\, y(x_i)
$$

where $k > 0$ sets curvature (previously $k = 0.08$, $x_{\max} = 100$, $p = 2.0$). This functional form aligns with three foundational empirical laws across psychophysics, cognitive science, and machine learning:

* **Weber–Fechner Perceptual Scaling (Fechner, 1860):** Sensory discrimination obeys proportional rather than linear increments ($\Delta S / S \approx \text{const}$). In an olfactory arena where scent decays exponentially with distance ($c(r) = e^{-r/\lambda}$), small spatial perturbations near the snout produce large changes in sensory gradient and kinematics, whereas far-field increments produce tiny relative changes in signal-to-noise. Dense clustering near $x = 0$ allocates resolution where perceptual and motor sensitivity are highest.
* **Power Law of Practice (Newell & Rosenbloom, 1981):** Across biological and artificial skill acquisition, performance error drops steeply during early repetitions and then flattens onto an exponentially slow plateau. Packing early lessons tightly accelerates initial motor chunking; stretching later lessons prevents redundant over-drilling on easy configurations.
* **Curriculum & Automatic Curriculum Learning (Bengio et al., 2009; Portelas et al., 2020):** Presenting structured, low-variance exemplars early steers plastic synapses into viable basins of attraction before exposing the learner to high-variance, sparse-credit regimes.

### 1.3 Mathematical Derivation of the Knee—and Why Coaching Should Stop Just Past It

A critical design mistake in our earlier Demo 01/02 schedules was running each curriculum all the way out to the flat asymptotic tail ($y(x) \to 1.0$, such as `430 px` across the full arena or `3.0`-day empty-arena droughts in Program 2). Computing the exact curvature of $f(x) = \ln(1 + k x)$ clarifies where marginal pedagogical value peaks.

Let $u = 1 + k x \ge 1$. For the unnormalized log curve $f(x) = \ln(1 + k x)$, the first two derivatives are $f'(x) = k / u$ and $f''(x) = -k^2 / u^2$, yielding signed curvature magnitude:

$$
\kappa(x) = \frac{|f''(x)|}{\left(1 + [f'(x)]^2\right)^{3/2}} = \frac{k^2 u}{\left(u^2 + k^2\right)^{3/2}}
$$

Differentiating $\kappa(x)$ with respect to $u$ yields a unique maximum (the geometric **knee**) at $u^* = k / \sqrt{2}$ in unnormalized coordinates—or, more meaningfully in **unit-square normalized coordinates** $\tilde{x} = x / x_{\max} \in [0, 1]$ and $y(\tilde{x}) = \frac{\ln(1 + \alpha \tilde{x})}{\ln(1 + \alpha)}$ with $\alpha = k x_{\max}$, the maximum perpendicular distance from the chord $y = \tilde{x}$ (the standard Kneedle criterion) occurs precisely where $y'(\tilde{x}^*) = 1$:

$$
\frac{\alpha}{(1 + \alpha \tilde{x}^*)\ln(1 + \alpha)} = 1 \quad \Longrightarrow \quad \tilde{x}^* = \frac{1}{\ln(1 + \alpha)} - \frac{1}{\alpha}
$$

For our existing parameters ($\alpha = 0.08 \times 100 = 8.0$, $\ln 9 \approx 2.197$):
* **Exact normalized knee:** $\tilde{x}^* \approx 0.330$, where $y(\tilde{x}^*) \approx 0.589$ (roughly `59%` of the full span).
* **Recommended post-knee exit ("slightly past the knee"):** Stopping coaching at $\tilde{x}_{\text{stop}} \approx 0.45\text{--}0.55$, corresponding to $y_{\text{stop}} \in [0.69, 0.77]$ (e.g., $\sim 220\text{--}260\text{ px}$ for spatial foraging rather than `430 px`, and mild scarcity gaps rather than `3.0`-day famines).

Stopping slightly past the knee is supported by three converging lines of evidence:

1. **Preserving the Abundance/Performance Energy Regime (Careau et al., 2008; Paper 08):** Pushing a coaching class into extreme scarcity or marathon distances flips the organism from Careau's *Performance* regime (surplus-funded exploration and latent mapping) into the *Allocation* regime (glucocorticoid/stress lock-in and behavioral conservation). Coaching must build flexible skills under **abundance with bounded uncertainty**, saving severe droughts for post-coaching ecological evaluation.
2. **Staying Inside the 85% Rule (Wilson et al., 2019; Paper 09):** Learning velocity peaks when success sits near $75\text{--}85\%$ ($15\text{--}25\%$ productive failure). Raising the lesson mastery band from `70%` toward `75–80%` while capping lesson difficulty just past the knee keeps prediction error inside Vygotsky's (1978) Zone of Proximal Development rather than triggering extinction bursts or learned helplessness.
3. **Desirable Difficulties Without Asymptotic Overfitting (Bjork, 1994):** Retaining interleaved easy "curveballs" (`15%`) and occasional stretch "zingers" (`7–10%`) introduces Bjork's *desirable difficulties*—spacing, variability, and retrieval challenge—that promote transfer to unseen full-arena tests without wasting hundreds of ticks grinding on the flat tail of the curve.

| Curriculum Dimension | Flat-Asymptote Training (Demos 01–02) | Knee-Stopped Coaching (Proposed Standard) | Scientific Basis |
| :--- | :--- | :--- | :--- |
| **Difficulty Span** | $y \in [0.0, 1.0]$ (full arena / 3-day drought) | $y \in [0.0, y_{\text{stop}}]$, $y_{\text{stop}} \approx 0.70$ (just past knee) | Kneedle max curvature ($\tilde{x}^* \approx 0.33$); diminishing returns (Newell & Rosenbloom, 1981) |
| **Energy Regime During Lessons** | Shifts from Performance into Allocation/famine | Stays in **Abundance / Performance** throughout Classes 1–2 | Careau et al. (2008); curiosity requires metabolic surplus (Paper 08) |
| **Mastery Criterion** | `70%` C-grade pass rate | `75–85%` calibrated mastery band | The 85% Rule (Wilson et al., 2019; Paper 09) |
| **Transfer Mechanism** | Exhaustive rehearsal across entire parameter range | Dense foundation + knee mastery + interleaved zingers (`~10%`) | Desirable Difficulties (Bjork, 1994); ZPD (Vygotsky, 1978) |
| **Extreme Ecology Exposure** | Embedded inside training Program 2 | Separated into **Post-Coaching Seasonal Ecology** | Clean distinction between sheltered childhood & wild deployment (Paper 11) |

```mermaid
flowchart LR
  subgraph CUR["Coaching Curriculum (Sheltered · Abundance + Bounded Uncertainty)"]
    direction LR
    C1["Class 1: Feeding · (Anchored Feed Tube) · Lessons 0..K -> Knee Exit"]
    C2["Class 2: Caching Mechanics · (1x1 Pad + Bridging Treats -> Fade) · Lessons 0..K -> Knee Exit"]
    C3["Class 3: Eat vs. Store · (Abundance Bursts + Mild Gaps) · Lessons 0..K -> Knee Exit"]
    C1 --> C2 --> C3
  end

  subgraph ECO["Post-Coaching Free-Living Ecology (Evaluation)"]
    direction TB
    S1["Accelerated Summer · (Abundance · 2-3 Days)"]
    S2["Accelerated Winter · (Famine · 2-3 Days)"]
    S1 <-->|"Repeating Seasonal Cycles · (2x2 Cache · 1.0d Mature · 0.5d Scavenger)"| S2
  end

  CUR -->|"Pre-Seeded Competence · (Zero Coaching Treats)"| ECO
```

---

## Part 2 — Appendage Scaffolding and Antecedent Arrangement: Diagnosing the Demo 02 Bottleneck

### 2.1 Empirical & Code-Level Diagnosis of Demo 02 vs. Demo 01

Empirical observation across our first two blind test-bench worlds revealed a striking divergence: in **Demo 01** (`PortConfig(M=2, K=2, P=2)`), `MVP-Full` rapidly acquired high-efficiency olfactory chemotaxis (`60%` mean unseen exam efficiency across seeds). In **Demo 02** (`PortConfig(M=4, K=7, P=4)`), adding explicit `jaw_grip` (grab/drop) and `bite_eat` effectors severely weakened food-seeking fluency.

Inspecting [`organism/python/mvp_full.py`](../organism/python/mvp_full.py) and [`worlds/foraging_cache/python/world.py`](../worlds/foraging_cache/python/world.py) identifies three compounding causes—none of which represent a failure of autopoietic learning itself, but rather an unscaffolded combinatorial jump:

1. **Motor-Slot Hypersphere Dilution (`P = 2 → P = 4`):** In [`_init_slot_prototypes`](../organism/python/mvp_full.py), `B4` initializes 16 motor chord slots on a sphere of radius `0.85` in $\mathbb{R}^P$. At `P = 2`, every slot maps cleanly to forward/turn locomotion. At `P = 4`, the same 16 slots span `[v_fwd, omega, jaw_grip, bite_eat]`, coupling steering to arbitrary jaw commands and shrinking per-axis amplitude so many chords fail to cleanly exceed `eat_threshold = 0.35`.
2. **Pairwise Sensory Contrast Flooding (`K = 2 → K = 7`):** In [`_build_thalamic_state`](../organism/python/mvp_full.py), `THAL` computes normalized contrasts across all $\binom{K}{2}$ sensor pairs. Scaling from `K = 2` (1 bilateral food-odor pair) to `K = 7` generates 21 pairs—20 of which contrast heterogeneous channels (e.g., `food_odor_L` against `inside_zone_floor`), diluting the clean olfactory steering gradient inside the fixed sparse projection.
3. **Accidental Grab Masks Food Scent:** In [`ForagingCacheWorld._compute_sensors`](../worlds/foraging_cache/python/world.py), held food is excluded from ground olfactory summation (`if f.held: continue`). If an uncoached mouse accidentally triggers `u_grip > 0.35` while touching food before discovering `u_eat > 0.35`, the food odor drops instantaneously to zero, `V(s)` collapses, and the agent loses its gradient before absorbing calories.

### 2.2 Biological Precedents: Freezing Degrees of Freedom and Wild Animal Teaching

How does biology prevent newly developing animals from drowning in multi-effector combinatorial explosion? Three classic literatures converge on the exact same principle:

* **Bernstein's Degrees-of-Freedom Problem (Bernstein, 1967):** Nikolai Bernstein observed that novice biological learners solve motor redundancy by initially **freezing** peripheral degrees of freedom—reducing an intractable high-dimensional control problem to a manageable low-dimensional synergy—and only **releasing** additional effectors once core coordination stabilizes.
* **Starting Small in Neural Development (Elman, 1993):** Restricting early input/action complexity prevents fragile early weights from locking into noisy local minima; competence grows reliably when effective dimensionality expands alongside mastery.
* **Active Teaching in Wild Meerkats (Thornton & McAuliffe, 2006):** In one of the clearest documented demonstrations of teaching in wild non-human mammals, adult Kalahari meerkat helpers do not lecture pups or punish clumsy handling of venomous scorpions. Instead, they **modify the physical task**: very young pups receive dead scorpions; older pups receive live scorpions whose stingers have been bitten off; mature pups receive intact live scorpions. The helper alters the *world's physical affordances* in lockstep with the pupil's competence, without ever touching the pupil's nervous system.

### 2.3 The Anchored Feed Tube: World-Side Antecedent Arrangement

Translating Thornton & McAuliffe (2006) and Level 2 of Friedman's (2009) Humane Hierarchy (*Antecedent Arrangement*) directly into our zero-cheat arena resolves the Demo 02 foraging breakdown cleanly:

* **In Class 1 (Feeding & Olfactory Foraging), food is physically anchored ("Feed Tube" physics).** The organism still possesses its full anonymous `M = 4` effector vector (preserving the fixed embodiment-agnostic benchmark contract!), and may freely fire `u_grip` at any time. However, because the food item is mechanically anchored to the floor/dispenser, grabbing neither lifts it nor masks its olfactory plume. Only activating `u_eat > 0.35` while in contact extracts verified calories (`absorbed_energy`).
* **Why this beats punishing `u_grip`:** If a coach delivered negative reinforcement or pain whenever the mouse grabbed food during Class 1, classical and operant conditioning would rapidly pair **food proximity + snout contact** with aversive `D2` inhibition—inducing conditioned food avoidance and starvation. Anchoring the food renders grabbing *harmlessly inert* (pure extinction), keeping food contact 100% safe and rewarding while cleanly sculpting the `Navigate → Contact → Bite/Eat` synergy.

| Biological / Behavioral Precedent | Mechanism in Nature / Pedagogy | World-Side Realization in `Dexterity` Coaching | Preserves Black-Box Isolation? |
| :--- | :--- | :--- | :---: |
| **Meerkat Scorpion Disabling** (Thornton & McAuliffe, 2006) | Adults remove venom stingers for young pups, restoring intact prey as skill matures | **Class 1 Anchored Feed Tube:** Food cannot be displaced or scent-masked by premature grabbing; unlocked as movable food in Class 2 | Yes (100% world physics) |
| **Freezing Degrees of Freedom** (Bernstein, 1967) | Constrain redundant effectors early; release sequentially | Sequential competency isolation: Class 1 (`wheels + bite`), Class 2 (`wheels + grip + drop`), Class 3 (`full arbitration`) | Yes (organism still exposes all $M$ ports) |
| **Antecedent Arrangement** (Friedman, 2009) | Engineer spatial proximity so target action has high spontaneous probability | Early Class 2 places a `1×1` cache pad one grid cell adjacent to food before expanding distances | Yes (arena geometry only) |

---

## Part 3 — Pain, Anti-Reward, and Ethical Boundaries: Auditing `MVP-Full` Under the Humane Hierarchy

### 3.1 Architectural Audit: Does `MVP-Full` Have Pain Receptors?

Before deciding whether negative feedback or pain belongs in a coaching curriculum, we must audit what the current organism core actually implements. **Yes: `MVP-Full` already includes an explicit nociceptive receptor port (`Observation.pain` in [`organism/INTERFACE.md`](../organism/INTERFACE.md)), alongside separate `damage` and `strain` interoceptive channels.** While the physical transducers that *generate* pain reside in the world/body (currently wall-collision impact impulse in Demos 01 and 02), the organism routes `Observation.pain` through **five distinct neural and endocrine circuits** inside [`organism/python/mvp_full.py`](../organism/python/mvp_full.py):

1. **Immediate Protective Recoil Reflex (`B2` Control Barrier Function):** When `pain > 0.08`, the organism executes a `0.36 s` involuntary motor recoil (`-0.80 * u_ema` plus CPG kick), pulling the body off the physical hazard immediately.
2. **Homeostatic Drive & Chronic Stress Gland (`B2` + `B0A`):** Exponentially smoothed pain (`_pain_ema`) elevates acute homeostatic drive $D(h)$ (`+0.6 * _pain_ema`) and feeds chronic stress load into the slow non-synaptic cortisol gland mass `M_stress` (which alters baseline arousal over multi-minute horizons).
3. **Thalamic Representation, `NE` Arousal & Sleep Wake-Up (`THAL` + `B3` + `B0B_SLEEP`):** Pain elevates sensory surprise (`+0.8 * pain`) and norepinephrine (`+0.25 * pain`), immediately wakes the organism from NREM/REM sleep atonia if `pain > 0.10`, and enters the thalamic feature vector `z_t` (`tanh(3.0 * _pain_ema)`) so `B4` can recognize painful contexts.
4. **Anti-Reward `D2` No-Go Learning & Mid-Sequence Cancellation (`B4` `LHb → RMTg` & `STN`):** A `pain_penalty` term is subtracted from `td_act`, producing negative dopamine (`da_act < 0`) that writes directly into Basal Ganglia **`D2` (No-Go) inhibitory weights** (suppressing the action that preceded pain) and fires a subthalamic (`STN`) interrupt to abort the active motor chord.
5. **Hippocampal Event Segmentation (`B5`):** Pain flags a `hard_boundary` in the episodic buffer, attenuating reverse sharp-wave ripple (`SWR`) credit propagation by `0.25×` across the impact boundary so subsequent rewards do not accidentally reinforce a painful collision.

Crucially, `MVP-Full` **also possesses three built-in non-painful negative feedback mechanisms**:
* **Omission / Disappointment (`da_act < 0` with `pain = 0`):** Whenever sensory value progress falls below local tonic expectation (`dv_potential < _dv_bar`), `adv_signal < 0` drives negative `DA`, writing directly to **`D2` No-Go** and triggering `STN` switching *without any nociceptive input*.
* **Stagnation Frustration & Boredom (`B3` `NE` U-Curve):** Prolonged lack of value progress (`_stagnation_time`) or sensory flatness elevates `NE`, automatically widening exploratory variance to escape unproductive loops.
* **Motor-Slot Habituation (`_slot_fatigue`):** Unrewarded motor chords accumulate fatigue that directly discounts their selection score until an alternative action is sampled.

```mermaid
flowchart TB
  subgraph WORLD["World / Body Transducers"]
    W1["Physical Boundary Hazard · (Wall Collision / Structural Overload)"]
    W2["Coaching Contingencies · (Antecedent Setup · Extinction · Brief P- Time-Out)"]
  end

  subgraph ORG["MVP-Full Organism (Embodiment-Agnostic Core)"]
    P["Observation.pain · (Nociceptive Receptor Port)"]
    S["Observation.sensors & absorbed_energy · (Value Progress & Omission)"]

    P --> R1["1. B2 CBF Recoil Reflex (0.36 s)"]
    P --> R2["2. B0A M_stress Gland & Drive D(h)"]
    P --> R3["3. THAL State & B3 NE Arousal / Wake"]
    P --> R4["4. B4 LHb -> D2 No-Go & STN Interrupt"]
    P --> R5["5. B5 Event Boundary (0.25x SWR Gate)"]

    S --> N1["Omission (adv_signal < 0) · -> B4 D2 No-Go (Pain-Free)"]
    S --> N2["Stagnation / Boredom · -> B3 NE U-Curve Switching"]
    S --> N3["Unrewarded Repetition · -> B4 Slot Fatigue"]
  end

  W1 -->|"Authentic Physical Stakes ONLY"| P
  W2 -->|"LIMA Levels 1-5 (Zero Pain)"| S
```

### 3.2 Nociception vs. Suffering and the Precautionary Principle for Emerging Workspaces

Using artificial pain as a teaching shortcut raises both scientific and ethical concerns. Comparative neurobiology draws a sharp distinction between **nociception**—peripheral detection of noxious stimuli driving protective reflexes—and **pain / suffering**, which involves integrated affective valuation, motivational trade-offs, and sustained distress (Sneddon et al., 2014). Meanwhile, consciousness science increasingly evaluates artificial systems through theory-derived architectural indicators such as recurrent global broadcast workspaces, self-world boundary monitoring, and homeostatic agency (Baars, 1988; Dehaene & Changeux, 2011; Butlin et al., 2023).

Even where consensus on machine sentience remains unsettled, Jonathan Birch's **Precautionary Principle** (Birch, 2017, 2024) offers a clear operational rule: *when an engineered system begins to instantiate plausible indicators of integrated self-world monitoring and affective valence—such as an emergent workspace coupled to endogenous viability stakes—we should err on the side of minimizing avoidable aversive states whenever effective, non-painful alternatives exist.*

Fortunately, ethics and learning efficacy point in the **exact same direction**. Positive punishment ($P^+$, adding shock or pain for errors) produces well-documented behavioral pathologies: elevated `M_stress`, generalized neophobia, suppression of free exploration, conditioned aversion to nearby cues (such as food), and learned helplessness (Seligman & Maier, 1967; Friedman, 2009).

### 3.3 Adopting Friedman's Humane Hierarchy (LIMA) for Autopoietic Coaching

Susan Friedman's (2009) **Humane Hierarchy**—codified across professional animal training as **LIMA (*Least Intrusive, Minimally Aversive*)**—ranks behavior-shaping interventions from least to most intrusive, requiring coaches to exhaust earlier levels before escalating:

| LIMA Level | Intervention Class | Behavioral Principle | Concrete Role in `MVP-Full` Coaching | Neural Pathway Engaged |
| :---: | :--- | :--- | :--- | :--- |
| **Level 1** | **Health, Nutrition & Environment** | Ensure baseline physiological viability before teaching | Keep organism in *Abundance/Performance* energy regime (`E_f`, `E_s` healthy) with normal sleep cycling | `B0A` surplus, low `M_stress`, `B0B_SLEEP` renewal |
| **Level 2** | **Antecedent Arrangement** | Restructure physical affordances so desired actions are easy and errors are inert | Class 1 Anchored Feed Tube; Class 2 adjacent `1×1` cache cell | Clean `B1` RLS & `THAL` gradients (zero aversive load) |
| **Level 3** | **Positive Reinforcement ($R^+$)** | Strengthen desired behaviors with verified primary or bridged payoff | Verified caloric absorption on eating; small shaping crumb + cache deposit treat (Class 2) | `B0A` Neuropod → `DA > 0` → `B4` `D1` Go + `B5` SWR |
| **Level 4** | **Differential Reinforcement (DRA/DRI)** | Reinforce a functional alternative incompatible with an undesired habit | Rewarding `Drop in Cache` outcompetes aimless carrying or dropping in open space | `D1` competitive dominance via divisive normalization |
| **Level 5** | **Extinction & Negative Punishment ($P^-$)** | Withhold reward or apply brief, calm *time-out* from reinforcement access | Unrewarded grab on feed tube self-extinguishes; optional brief `2–4 s` spawn/access pause for wasteful drop outside cache (low frequency, short duration) | `adv_signal < 0` → `D2` No-Go, `NE` switching, slot fatigue |
| **Level 6** | **Positive Punishment ($P^+$)** | Apply acute nociceptive / noxious stimulus | **Prohibited as a coaching device.** `Observation.pain` reserved *exclusively* for authentic physical survival boundaries (wall collision, thermal/structural hazard) | `B2` CBF recoil, `M_stress`, `LHb → D2`, `B5` boundary |

Notice how cleanly Level 5 (**Extinction + optional brief $P^-$ Time-Out**) addresses the practical need for negative feedback without crossing into punitive suffering: a brief `2–4 s` neutral pause in resource availability uses `MVP-Full`'s native **omission (`D2` No-Go) and boredom/frustration (`NE`)** circuits to gently steer the agent away from unproductive habits while keeping `M_stress` low and curiosity intact.

---

## Part 4 — Coaching Multi-Step Storage and Caching: Operant Shaping, Bridging Treats, Fading, and Seasonal Ecology

### 4.1 What Behavioral Ecology Reveals About Food Caching

Teaching an autopoietic agent from scratch to *forage, carry, cache, and ration* raises a profound biological question: how do real animals come to store food for future scarcity rather than consuming everything immediately? Comparative neuroscience and ethology show that biological food storage spans two distinct tiers:

1. **Hormonally Gated Appetitive Hoarding (Rodents — Bartness et al., 2011):** In Syrian and Siberian hamsters, rats, and squirrels, food hoarding is not discovered purely through trial-and-error delayed reward across multi-month winters. Instead, appetitive carrying and hoarding are strongly gated by **internal metabolic and fasting-history hormones**—specifically rising ghrelin, NPY, and AgRP following food restriction (which stimulate hoarding even without overeating), opposed by satiety signals such as leptin and CCK. Crucially, prior bouts of food deprivation induce prolonged post-fast increases in hoarding once food returns, coupling ecological scarcity history to storage behavior.
2. **Episodic Future-Need Provisioning (Corvids — Clayton & Dickinson, 1998; Raby et al., 2007):** Western scrub-jays go further, tracking *what* was cached, *where*, and *when*, and provisioning compartments where they anticipate *future* morning hunger even while currently sated—crossing the **Bischof–Köhler barrier** (audited in [Paper 07](./Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md)).

### 4.2 Why Multi-Step Caching Cannot Emerge Without Scaffolding in `MVP-Full`

Consider the physical credit-assignment horizon in Demo 02 ([`worlds/foraging_cache/python/world.py`](../worlds/foraging_cache/python/world.py)):
* The full storage sequence is a six-link chain: `Find Wild Food → Grab (u_grip > 0.35) → Carry (0.7× speed) → Navigate to Cache → Drop (u_grip < -0.35) → Wait 1.0 Day (150 s) → Return & Eat 2× Food`.
* In [`MVPFullOrganism`](../organism/python/mvp_full.py), `B5`'s silent-tag episodic buffer decays exponentially with $\tau_{\text{tag}} = 24\text{ s}$ and replays up to `56` selection steps ($\approx 6.7\text{ s}$ at `8.3 Hz`).
* Consequently, an uncoached organism attempting a `150 s` maturation wait from tick zero experiences **complete credit-assignment blindness**: zero reverse `SWR` signal can reach `Grab` or `Drop` across a 150-second gap.

### 4.3 The Option B Coaching Protocol: Backward Chaining, Bridging Treats, and Schedule Fading

To align with both natural parental provisioning and operant animal training (Skinner, 1953; Pryor, 1999; [Paper 09](./Cultivating_Curiosity.md)), we adopt **bridging-treat operant shaping with systematic schedule fading** across three Classes before entering free-living seasonal ecology:

* **Why Bridging Treats + Fading (Option B) Matches Nature & Operant Science:**
  In real animal coaching, trainers establish each link of a behavioral chain using small, immediate primary/bridging reinforcers (**shaping**), anchor the terminal action closest to reward (**backward chaining**), and then progressively thin the reinforcement schedule until the behavior is sustained purely by natural environmental contingencies (**fading**). Fading is essential: retaining permanent extrinsic treats triggers the **overjustification effect** (Lepper et al., 1973; Deci & Ryan, 2000), locking the agent into chasing coaching crumbs instead of exploiting natural `2×` cache maturation and famine survival.
* **Preserving Zero-Cheat Validity:** Every coaching treat is delivered strictly as **real, physical caloric absorption** (`absorbed_energy` through a small physical crumb/pellet dispensed by the world—zero secret reward channels, zero brain inspection), and **all coaching treats drop to `0.0` before Post-Coaching Seasonal Evaluation begins**.

| Phase | Target Competency | World Antecedents & Geometry | Reinforcement / Bridging Schedule | Knee-Stopped Lesson Progression |
| :--- | :--- | :--- | :--- | :--- |
| **Class 1: Feeding & Foraging** | Navigate olfactory gradient; inhibit premature grab via extinction; execute `u_eat` | **Anchored Feed Tube** (food cannot be lifted or scent-masked); abundant replenishment | Natural eating energy (`0.36`) only; zero punishment for grabbing | Log distance curve from `30 px` to post-knee exit `~240 px` (`75–80%` mastery + curveballs/zingers) |
| **Class 2: Caching Mechanics** | `Grab → Carry → Drop` into cache zone; discover `2×` maturation payoff | Movable food; **`1×1` cache cell** initially 1 grid cell adjacent to food; faster maturation early (`10–25 s` → scaling up) | **Small pickup crumb** (`0.06`, faded to `0` by mid-class) + **deposit bridge treat** (`0.22`, schedule-thinned `100% → 50% → 25% → 0%` across late lessons) | 3 nested sub-ramps to knee exit: (a) move cache farther from food, (b) move wild food farther from agent, (c) expand cache to `2×2` & fade bridge treats to `0` |
| **Class 3: Eat vs. Store Arbitration** | Eat immediately when hungry (`E_f` low); store surplus when well-fed or scarcity looms | Full `2×2` cache (`120×120 px`), `0.5 d` wild scavenger loss; mixed bursts of abundant multi-food spawns and mild gaps (`15–60 s`) | **Zero coaching treats** (100% natural ecology: `0.36` raw vs. `0.72` matured cache); optional LIMA Level 5 brief `2–3 s` spawn pause only if wasteful open-floor dropping persists | Log progression of abundance/gap contrast ratio to knee exit (`~80%` survival & positive cache-utilization rate) |
| **Phase 4: Accelerated Seasonal Wild** | Generalize pre-seeded skills across repeating Abundance ("Summer") & Famine ("Winter") cycles | **Free-living evaluation (no coach):** alternating `2–3 day` Summer (frequent spawns, `0.5 d` scavenger decay) and `2–3 day` Winter (near-zero wild spawns); `1.0 d` cache maturation | **Strictly zero coaching intervention**—pure ecological survival & longevity across `5–10+` rapid seasonal cycles | No curriculum gating; measures emergent survival days, cached-food share eaten in Winter, `M_scarcity` dynamics, and recovery speed |

```mermaid
flowchart TD
  L0["Class 1: Anchored Feed Tube · (Wheels + Bite · Log Dist -> Knee)"]
  L1["Class 2a: 1x1 Adjacent Cache · (Grab Crumb 0.06 + Deposit Treat 0.22)"]
  L2["Class 2b: Distance Expansion · (Move Cache -> Move Food · Fade Crumb -> 0)"]
  L3["Class 2c: Schedule Thinning · (Deposit Treat 100% -> 50% -> 25% -> 0% · 2x2 Cache)"]
  L4["Class 3: Abundance vs. Gap Arbitration · (Pure Ecological Payoffs · Mild Gaps -> Knee)"]
  L5["Phase 4: Accelerated Seasonal Ecology · (2-3d Summer <-> 2-3d Winter · Multi-Cycle Transfer)"]

  L0 -->|"75-80% Mastery · (Abundance Gate Open)"| L1
  L1 -->|"Consistent Pickup & Deposit"| L2
  L2 -->|"Knee Exit"| L3
  L3 -->|"Zero Extrinsic Treats"| L4
  L4 -->|"Pre-Seeded Behavioral Repertoire"| L5
```

### 4.4 Why Accelerated Seasons Are Necessary for Scientific Observation

A crucial practical insight from behavioral ecology is that **seasonal storage adaptation requires experiencing multiple cycles of abundance and dearth**. At realistic ecological durations (months per season), observing multi-cycle transfer in real-time or desktop benchmarks is prohibitively slow. Setting an accelerated seasonal period of **`2–3 simulated days` per season** (`300–450 s` per phase at `150 s / day`, or just seconds in headless fast-forward) keeps two critical timescales aligned:
1. It stays long enough relative to `1.0 d` cache maturation (`150 s`) and `0.5 d` scavenger decay (`75 s`) that food cached during late Summer genuinely matures and remains protected into Winter.
2. It stays short enough that an organism experiences **6–10 complete Summer–Winter cycles** within a single benchmark run—allowing us to observe empirically whether pre-seeded coaching habits persist, adapt via `B0A` gland-mass memory (`M_scarcity`), or extinguish across cycles.

---

## Part 5 — Preserving the Embodiment-Agnostic Fixed Point: Candid Audit of `MVP-Full` v1.0 vs. v1.1 Hypotheses

A core engineering commitment of the `Dexterity` workspace is keeping [`MVPFullOrganism`](../organism/python/mvp_full.py) **strictly embodiment-agnostic**: a fixed, portable benchmark core accepting arbitrary anonymous `PortConfig(M, K, P)` with **zero hardcoded concepts of wheels, jaws, cheese, caches, or seasons**. That fixed point allows independent researchers to drop the exact same organism into manipulation, navigation, or foraging worlds without modifying internal code.

Applying our scientific candor standard from [Paper 06](./Architectural_Interrogation_Credit_Behavior_Workspace_Precedents.md) and [Paper 07](./Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md), we must explicitly separate **what world-side coaching can unlock in frozen `MVP-Full` v1.0** from **three strictly embodiment-agnostic architectural bottlenecks** that our seasonal caching benchmark will rigorously test:

1. **Missing Interoceptive Projection into `THAL` (`z_t`) — The Hunger/Satiety Blind Spot:**
   Inspecting [`_build_thalamic_state`](../organism/python/mvp_full.py) shows that `B4` currently receives exteroceptive sensors, proprioception, and `pain_ema`, **but does not receive the organism's own internal metabolic state (`E_fast`, `E_slow`, or `M_scarcity`)**. In biological brains, the insular cortex and hypothalamus project internal hunger, satiety, and stress signals directly into the thalamus and striatum so action selection can condition on bodily state. Without interoceptive channels in `z_t`, frozen `MVP-Full` v1.0 *cannot easily learn a state-split policy* such as *"eat when `E_fast` is low; carry surplus to cache when `E_fast` is high or `M_scarcity` is elevated."* Notably, appending `(h* - E_fast, E_slow, M_scarcity - 1.0)` to `z_t` is **100% embodiment-agnostic**—every living agent has internal energy and scarcity telemetry regardless of body plan.
2. **Fixed Action-Slot and Pairwise-Contrast Scaling (`M, K, P` Invariance):**
   Hardcoding `16` motor slots and all $\binom{K}{2}$ pairwise sensory contrasts works well at `(M=2, K=2, P=2)` but scales poorly as appendages and sensors grow (`P = 4, K = 7`). An embodiment-agnostic `v1.1` scaling rule—such as scaling `B4` slot count with `P` (or using decoupled per-effector sub-channels) and normalizing/pruning low-correlation sensory pairs online—would remain 100% blind to world semantics while eliminating high-dimensional dilution.
3. **Reactive Hormonal Hoarding vs. Prospective Future-Need Planning:**
   Even with interoceptive `THAL` channels (`v1.1`), `MVP-Full` operates in the **Bartness rodent regime**: caching is triggered reactively by current satiety plus slow scarcity history (`M_scarcity`), NOT by explicit mental simulation of next week's famine. Testing whether reactive hormonal gating + coaching suffices to survive repeating accelerated winters—versus where true episodic *what–where–when* planning ([Paper 07](./Curiosity_Clue_Scaffolding_Planning_ALife_vs_AI.md) Bridges #2 and #4, the scrub-jay regime) becomes strictly necessary—yields a sharp, falsifiable scientific boundary.

### 5.1 Falsifiable Experimental Protocol (Benchmark Matrix)

Before modifying any organism code, we propose running a controlled four-arm ablation across 6 fixed seeds (`101..606`) entering identical **Phase 4 Accelerated Multi-Season Evaluation** (zero coaching treats):

| Experimental Arm | Organism Core | Coaching Regimen | Primary Hypothesis Tested |
| :--- | :--- | :--- | :--- |
| **Arm A (Baseline)** | Frozen `MVP-Full` v1.0 | Unstructured Demo 02 (no feed tube, no coaching) | Establishes baseline multi-effector failure & winter survival floor |
| **Arm B (Pure Coaching)** | Frozen `MVP-Full` v1.0 | Full 3-Class Knee-Stopped Curriculum (Feed Tube + Bridging Treats → Fade) | Tests how much multi-appendage & caching competence world-side coaching alone unlocks on the unchanged fixed core |
| **Arm C (Asymptote Control)** | Frozen `MVP-Full` v1.0 | Same 3 Classes pushed to full flat asymptote ($y = 1.0$) instead of knee-stop | Falsifies or validates the **Knee-Stop Hypothesis** (faster graduation, lower `M_stress`, equal or superior wild transfer) |
| **Arm D (Embodiment-Agnostic v1.1)** | `MVP-Full` v1.1 (+ `THAL` interoception & `P`-scaled slots; still zero world semantics) | Full 3-Class Knee-Stopped Curriculum | Tests whether internal metabolic state in `z_t` unlocks genuine state-dependent *eat-when-hungry / cache-when-sated* seasonal arbitration |

**Primary Quantitative Metrics (Measured Strictly in Free-Living Phase 4):**
1. **Class 1 → 3 Graduation Efficiency:** Simulated days to pass each Class knee-stop and peak chronic stress (`M_stress`) accrued during coaching.
2. **Post-Fade Retention:** Cache-deposit rate across the first 3 simulated days after all coaching treats reach `0.0`.
3. **State-Dependent Split Ratio:** Conditional probability $P(\text{Eat} \mid E_f < 0.45)$ versus $P(\text{Cache} \mid E_f > 0.70)$, directly measuring flexible behavioral arbitration rather than rigid habit lock-in.
4. **Multi-Season Survival & Winter Harvest:** Mean survival duration across alternating Summer/Winter cycles and fraction of Winter calories derived from matured (`2×`) self-cached food.

---

## Part 6 — Conclusion: Raising Resilient Autopoietic Agents

Scaling continual embodied agency from a two-wheel chemotaxis organism to a multi-appendage, resource-caching agent exposes a foundational lesson shared by motor physiology, animal pedagogy, behavioral ecology, and machine learning: **harder bodies cannot simply be thrown into wild ecologies, nor drilled to exhaustion along flat difficulty asymptotes.**

By structuring world-side **Coaching** into **Curriculum → Classes → Lessons**, stopping each Class **slightly past the mathematical knee** of the logarithmic progression curve, using **world-side antecedent arrangement** (an anchored feed tube in Class 1) to prevent multi-effector interference, upholding **Friedman's Humane Hierarchy (LIMA)** so nociceptive pain remains reserved for authentic physical viability hazards rather than punitive teaching, and using **bridging treats with strict schedule fading** to pre-seed caching mechanics before exposing the organism to **accelerated multi-season cycles**, we achieve two goals simultaneously:

1. **Ethical and Scientific Rigor:** Every mechanism aligns with peer-reviewed findings across psychophysics, motor control, wild animal teaching, operant conditioning, hoarding endocrinology, and precautionary welfare ethics.
2. **A Clean Benchmark Fixed Point:** Keeping `MVP-Full` strictly embodiment-agnostic ensures that every future test—first on frozen v1.0, then against minimal embodiment-agnostic upgrades such as interoceptive thalamic projection—produces portable, falsifiable evidence rather than hidden task engineering.

---

## Primary References

* Baars, B. J. (1988). *A Cognitive Theory of Consciousness*. Cambridge University Press.
* Bartness, T. J., Keen-Rhinehart, E., Dailey, M. J., & Teubner, B. J. (2011). Neural and hormonal control of food hoarding. *American Journal of Physiology — Regulatory, Integrative and Comparative Physiology*, 301(3), R641–R655.
* Bengio, Y., Louradour, J., Collobert, R., & Weston, J. (2009). Curriculum learning. *Proceedings of the 26th International Conference on Machine Learning (ICML)*, 41–48.
* Bernstein, N. A. (1967). *The Co-ordination and Regulation of Movements*. Pergamon Press.
* Birch, J. (2017). Animal sentience and the precautionary principle. *Animal Sentience*, 2(16), 1.
* Birch, J. (2024). *The Edge of Sentience: Risk and Precaution in Humans, Other Animals, and AI*. Oxford University Press.
* Bjork, R. A. (1994). Memory and metamemory considerations in the training of human beings. In J. Metcalfe & A. P. Shimamura (Eds.), *Metacognition: Knowing About Knowing* (pp. 185–205). MIT Press.
* Butlin, P., Long, R., Elmoznino, E., Bengio, Y., Birch, J., et al. (2023). Consciousness in Artificial Intelligence: Insights from the Science of Consciousness. *arXiv:2308.08708*.
* Careau, V., Thomas, D., Humphries, M. M., & Réale, D. (2008). Energy metabolism and animal personality. *Oikos*, 117(5), 641–653.
* Clayton, N. S., & Dickinson, A. (1998). Episodic-like memory during cache recovery by scrub jays. *Nature*, 395(6699), 272–274.
* Deci, E. L., & Ryan, R. M. (2000). The "what" and "why" of goal pursuits: Human needs and the self-determination of behavior. *Psychological Inquiry*, 11(4), 227–268.
* Dehaene, S., & Changeux, J.-P. (2011). Experimental and theoretical approaches to conscious processing. *Neuron*, 70(2), 200–227.
* Elman, J. L. (1993). Learning and development in neural networks: The importance of starting small. *Cognition*, 48(1), 71–99.
* Fechner, G. T. (1860). *Elemente der Psychophysik*. Breitkopf und Härtel.
* Friedman, S. G. (2009). What's wrong with this picture? Effectiveness is not enough. *Journal of Applied Companion Animal Behavior*, 3(1), 41–45.
* Lepper, M. R., Greene, D., & Nisbett, R. E. (1973). Undermining children's intrinsic interest with extrinsic reward: A test of the "overjustification" hypothesis. *Journal of Personality and Social Psychology*, 28(1), 129–137.
* Newell, A., & Rosenbloom, P. S. (1981). Mechanisms of skill acquisition and the law of practice. In J. R. Anderson (Ed.), *Cognitive Skills and Their Acquisition* (pp. 1–55). Erlbaum.
* Portelas, R., Colas, C., Weng, L., Hofmann, K., & Oudeyer, P.-Y. (2020). Automatic curriculum learning for deep RL: A short survey. *Proceedings of IJCAI 2020*, 4819–4825.
* Pryor, K. (1999). *Don't Shoot the Dog! The New Art of Teaching and Training* (Rev. ed.). Bantam Books.
* Raby, C. R., Alexis, D. M., Dickinson, A., & Clayton, N. S. (2007). Planning for the future by western scrub-jays. *Nature*, 445(7130), 919–921.
* Seligman, M. E. P., & Maier, S. F. (1967). Failure to escape traumatic shock. *Journal of Experimental Psychology*, 74(1), 1–9.
* Skinner, B. F. (1953). *Science and Human Behavior*. Macmillan.
* Sneddon, L. U., Elwood, R. W., Adamo, S. A., & Leach, M. C. (2014). Defining and assessing animal pain. *Animal Behaviour*, 97, 201–212.
* Thornton, A., & McAuliffe, K. (2006). Teaching in wild meerkats. *Science*, 313(5784), 227–229.
* Vygotsky, L. S. (1978). *Mind in Society: The Development of Higher Psychological Processes*. Harvard University Press.
* Wilson, R. C., Shenhav, A., Straccia, M., & Cohen, J. D. (2019). The Eighty Five Percent Rule for optimal learning. *Nature Communications*, 10(1), 4646.
