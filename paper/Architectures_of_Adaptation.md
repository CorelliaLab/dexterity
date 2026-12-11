# Architectures of Adaptation: Designing Curiosity Policies, Epistemic Regimes, and Morphological Co-Maturation in Artificial and Biological Agents

**Date:** December 10, 2026

## Abstract

An agent's required degree of autonomy is inversely proportional to its designer's certainty about the deployment environment. This paper examines how exploratory behavior and curiosity are engineered, trained, or grown across escalating levels of environmental uncertainty. First, we contrast the practical engineering workflows of **hardcoded curiosity policies** and **data-trained curiosity policies**, detailing the specific architectures and data-collection strategies required to prevent blind spots and noise traps. Second, we evaluate when hardcoded, data-trained, and grown developmental approaches should be deployed—comparing the performance of constructed agents against biological organisms (including humans) across low-dimensional, high-dimensional, and open-world long-tail environments. Third, we map these paradigms onto a **2×2 epistemic matrix** (*known knowns*, *known unknowns*, *unknown knowns*, and *unknown unknowns*), highlighting the critical role of *morphological intelligence* in the *unknown knowns* quadrant. Finally, we examine how biological maturation co-sculpts brain and body—using physical immaturity as a built-in curriculum—and argue that resilient open-world AI requires stacking hardcoded safety bounds, learned perception, and sheltered developmental growth.

---

## 1. Introduction

Every behavioral policy is a compressed model of the world. When a designer possesses complete, deterministic knowledge of a deployment environment, that model can be written explicitly by hand. When the designer knows the *statistical distribution* of an environment but not its exact analytical equations, the model is better learned from data. When the environment is open-ended, non-stationary, and populated by "unknown unknowns," the agent must be capable of building and updating its own causal model on the fly.

Translating this principle into practice raises three foundational questions for robotics, artificial intelligence, and cognitive science:
1. What are the concrete engineering workflows for hand-writing versus data-training a curiosity policy—and how does one determine what data to collect?
2. Across different environmental regimes, when should hardcoded, data-trained, or grown developmental approaches be used, and why do constructed agents outperform or underperform animals in each?
3. How do biological organisms survive the transition into extreme-dimensional worlds without succumbing to catastrophic trial-and-error?

---

## 2. Engineering Curiosity: Hardcoded vs. Data-Trained Policies

Whether hand-written or learned from interaction data, any engineered curiosity mechanism must solve three core problems: **representing the world**, **scoring what is worth investigating**, and **arbitrating between curiosity and survival**.

### 2.1 The Hardcoded (Handwritten) Curiosity Workflow
When curiosity is hand-written, the engineer explicitly defines what constitutes "novelty" and writes deterministic control logic to pursue it:
1. **State Representation (What Counts as "New"):** Define whether two situations are the same or different via discretized occupancy grids, spatial hashes of coordinates, or low-dimensional sensor feature vectors (e.g., `(odor_gradient, wall_distance, carrying_food)`). Overly fine granularity makes every millimeter appear brand new; overly coarse granularity hides meaningful environmental changes.
2. **Explicit Novelty Metrics:** Assign deterministic "interest scores" to states or actions, such as:
   * *Count-Based Bonuses:* Tracking visitation count $N(s)$ and assigning a decaying bonus such as $\frac{1}{\sqrt{N(s)}}$, so unvisited areas glow brightly while familiar areas fade to zero.
   * *Frontier-Based Exploration:* Standard in SLAM robotics, drawing a boundary between "known space" and "unknown space" and routing toward the nearest reachable frontier.
   * *Optimism Under Uncertainty (UCB):* Tracking the average payoff of each action plus an uncertainty margin that shrinks with repeated trials, always selecting the action with the highest upper bound.
3. **Arbitration and Gating Logic:** Because unchecked curiosity leads to starvation or damage, the novelty drive is embedded inside a **behavior tree**, **finite state machine (FSM)**, or **weighted utility function** governed by internal state (e.g., if energy $> 70\%$, run Frontier Exploration; if energy $< 30\%$, override with Greedy Foraging; if a hazard sensor triggers, override with Retreat).
4. **Anti-Trap Guardrails:** Manually patch known failure modes using **habituation/boredom timers** (capping how long an agent can linger at a stimulus even if its novelty score stays high, acting as a manual anti-"Noisy TV" patch), **refractory periods** (adding switching costs or momentum to prevent oscillation between two moderately novel spots), and **hard safety envelopes** (forbidden zones or maximum metabolic burn rates per exploration bout).

### 2.2 The Process for Training Curiosity on Collected Data
When an engineer does not want to hand-define what counts as "interesting"—especially in messy, high-dimensional environments—the curiosity machinery is trained directly from interaction data. This workflow relies on two primary architectures and a strict validation protocol:

1. **Train a World Model + Uncertainty Estimator (Model-Based Curiosity):**
   Instead of hardcoding a visitation counter, engineers collect trajectories of `(state, action, next_state)` and train a neural **world model** to predict what happens next.
   * To avoid the "Noisy TV" trap, engineers rarely rely on single-model prediction error. Instead, they train an **ensemble of 3–5 world models** on the same dataset.
   * Where all models agree, the agent understands the environment. Where the models *disagree* strongly, the agent detects genuine **epistemic uncertainty** (missing knowledge rather than irreducible random static). The policy is then trained or planned to seek out high-disagreement states.
2. **Train an Exploration Policy Directly (Imitation or Meta-RL):**
   * *Behavioral Cloning / Offline RL:* Engineers collect demonstrations of a curious agent—such as real animal movement traces, human teleoperation, or a slow search algorithm—and train a neural network to imitate its information-gathering habits (e.g., checking corners, testing objects, or scanning the perimeter).
   * *Meta-RL ("Learning to Explore"):* Rather than supplying an explicit curiosity reward at all, engineers train a recurrent policy across **hundreds of procedurally generated environments** where the goal (e.g., cheese location or spawning rule) changes every episode. Because the only way to survive across unseen maps is to systematically gather information first and exploit second, **curiosity emerges implicitly inside the network's weights** as an optimal strategy.
3. **Evaluate on Held-Out, Unseen Environments:**
   The most common failure mode in data-driven curiosity is memorizing the training maps. Trained policies must be validated strictly on **zero-shot novel environments**—measuring how rapidly the agent maps an unfamiliar space, how quickly it adapts when rules change mid-episode, and whether it successfully ignores injected distractors.

### 2.3 How to Determine What Data to Collect
Data collection is the primary bottleneck of the data-driven approach. Collecting the wrong data produces blind spots or timid, overly narrow habits. Four concrete principles govern effective data collection:

* **Prioritize Coverage and Failure Over "Expert" Paths:** If a dataset contains only successful, optimal trajectories (e.g., the mouse running straight to the cheese), the world model never learns what happens when the agent hits a wall, explores an empty corner, or runs out of energy. Engineers deliberately collect **suboptimal, boundary, and recovery data** by mixing random walks, noisy heuristics, and intentional edge-case runs.
* **Include Both Learnable Structure and Unlearnable Noise:** If a dataset contains only clean, deterministic physics, a trained curiosity model will fail upon encountering real-world randomness. Datasets must include **contrastive examples**—environments with hidden discoverable rules *alongside* environments with meaningless random distractors—so the model learns what is worth investigating versus what is noise.
* **Vary the Environment Distribution (Domain Randomization):** Identify the axes across which the agent must generalize—such as lighting, maze layouts, food scarcity, and sensor noise—and systematically vary them during collection. If every training run features abundant food, the learned policy will never know how to throttle curiosity during a famine.
* **Use an Active Data Flywheel (Let the Model Reveal Its Blind Spots):** Rather than guessing all required data upfront, engineers collect an initial small batch (using random or simple hardcoded exploration), train an initial world model, and **inspect where its prediction error or ensemble disagreement is highest**. Subsequent data-collection runs are sent specifically into those blind spots, and the model is retrained iteratively until error plateaus.

| Dimension | Hardcoded Curiosity Policy | Data-Trained Curiosity Policy |
| :--- | :--- | :--- |
| **Core Mechanism** | Explicit rules (counts, frontiers, FSM gates) | Learned world models, ensembles, or Meta-RL policies |
| **Engineering Bottleneck** | Hand-designing state spaces & patching edge cases | Designing diverse environments & data coverage |
| **Interpretability & Safety** | High—easy to audit, tune, and mathematically bound | Lower—can exhibit unexpected biases from data gaps |
| **Generalization** | Strong in well-defined spaces; brittle in high-D/messy worlds | Scales to complex sensors (vision, continuous physics) |
| **Best Starting Point** | Early prototypes, simple sims, safety-critical brakes | Complex environments where "novelty" is hard to define by hand |

In practice, most production systems are **hybrids**: engineers hardcode the homeostatic safety gates and basic data-collection heuristics, and then use that scaffold to collect the data that trains the smarter world model or exploration policy.

---

## 3. Deployment Regimes and the Biological–Artificial Crossover

Extending the spectrum to include **grown, developmental curiosity** reveals a clear division of labor across environmental complexity—along with a critical safety caveat: while wilderness survival and autonomous driving are both extreme-dimensional, long-tail environments, **raw trial-and-error curiosity cannot be deployed directly in safety-critical open worlds.** Grown curiosity belongs in a protected *developmental phase* (analogous to childhood), whereas *deployment* requires causal generalization and conservative uncertainty handling.

| Approach | Best Deployment Regime | Core Advantage | Core Drawback |
| :--- | :--- | :--- | :--- |
| **Handwritten / Hardcoded** | **Low-dimensional, closed, stationary** (factories, assembly lines, CNC machines) | Deterministic, verifiable, auditable, and provably safe. | Brittle outside designer assumptions; breaks on unmodeled edge cases. |
| **Data-Trained / Learned** | **High-dimensional, complex dynamics, bounded distribution** (Go/StarCraft, structured perception, warehouse picking) | Captures subtle nonlinear patterns; scales across rich sensory inputs. | Data-hungry, opaque, and vulnerable to out-of-distribution shift. |
| **Grown / Developmental** | **Extreme-dimensional, open-ended, non-stationary** (wilderness survival, general domestic robotics, long-horizon adaptation) | Continuously expands competence into unforeseen niches; remixes skills for novel rules. | Slow and costly to "raise"; requires sheltered scaffolding to avoid catastrophic exploration. |

### 3.1 Constructed Agents vs. Animals Across Scenarios
Comparing constructed agents against biological organisms (including humans) reveals a striking crossover:

* **Scenario A: Tightly Controlled, Low-Dimensional Environments (Factories).** *Constructed agents win decisively.* Hardcoded machines offer sub-millisecond timing, exact repeatability, and zero fatigue. Biological brains are poorly suited to zero-uncertainty loops: when starved of novelty, the dopaminergic SEEKING system induces boredom, attentional drift, and error.
* **Scenario B: High-Dimensional, Bounded Complex Dynamics.** *Constructed agents dominate digital domains; biology retains an edge in messy physical manipulation.* Learned AI compresses thousands of lifetimes of experience to spot statistical correlations beyond human perception, yet remains an **interpolator**—fragile to subtle lighting, weight, or sensor shifts outside its training convex hull.
* **Scenario C: Extreme-Dimensional, Open-World Environments (Wilderness, Society, Driving).** *Animals and humans dominate.* Biological agents handle the combinatorially infinite long tail through four advantages:
  1. **Layered Priors:** Evolution hardcodes survival priors, and sheltered developmental play builds a causal world model before lethal stakes are encountered.
  2. **Compositional Zero-Shot Generalization:** Humans and animals compose primitive concepts (e.g., object weight, aerodynamics, social warning gestures) to handle unprecedented combinations on the first try.
  3. **Calibrated, Embodied Uncertainty:** When encountering alien stimuli, neophobia and stress hormones trigger immediate, graded caution—contrasting sharply with the *silent overconfidence* of deep neural networks facing out-of-distribution inputs.
  4. **Metabolic and Data Efficiency:** Biological brains achieve open-world competence on roughly $20\text{ W}$ of power and limited practice, whereas current AI requires megawatts of compute and massive edge-case logging.

---

## 4. The 2×2 Epistemic Matrix and Morphological Intelligence

The four foundational mechanisms of adaptive behavior map cleanly onto the classic 2×2 epistemic matrix—illuminating an often-overlooked quadrant, **unknown knowns**, where biology holds a profound structural advantage.

| Quadrant | Epistemic Definition | Optimal Mechanism | Concrete Manifestation |
| :--- | :--- | :--- | :--- |
| **Known Knowns** | Explicit rules, deterministic physics, closed boundaries | **Handwritten / Hardcoded Policy** | Factory robotics, PID controllers, hard safety envelopes |
| **Known Unknowns** | Bounded variables with complex, hidden statistical structure | **Data-Trained / Learned Policy** | Deep RL, neural world models, perception networks |
| **Unknown Knowns** | Implicit, tacit knowledge baked into body and priors—solutions the agent embodies without calculating them | **Evolutionary Priors & Morphological Intelligence** | Reflex arcs, passive dynamics, tendon elasticity, instinctual biases |
| **Unknown Unknowns** | Open-ended, non-stationary, out-of-distribution long tail | **Grown / Developmental Curiosity** | Sheltered play, active causal modeling, metacognitive remixing |

In the **unknown knowns** quadrant, a mountain goat does not solve differential equations to traverse a cliff face; its hoof geometry, center of mass, and spinal reflexes *embody* the physical solution (Pfeifer & Bongard, 2006). The central nervous system merely nudges a morphology that already "knows" the physics of gravity and friction.

---

## 5. Co-Maturation: Morphology as a Built-In Curriculum

In both humans and non-human animals, open-world competence is not achieved by installing software onto finished hardware. Instead, a lengthy, protected education process unfolds in lockstep with **physical growth and maturation**, allowing brain and body to co-sculpt one another through three mechanisms:

1. **Immaturity as a Built-In Curriculum ("Starting Small"):** A newborn enters the world with blurry vision, weak musculature, and restricted motor control. Computationally, this immaturity is a critical advantage (Elman, 1993): by restricting degrees of freedom and sensory bandwidth early in life, immature morphology prevents combinatorial explosion. As the nervous system masters a low-dimensional slice of the world, physical maturation progressively sharpens vision and unlocks finer actuators, automatically scaling task difficulty in lockstep with competence.
2. **Activity-Driven Hardware Remodeling:** Under **Wolff’s Law** (bone remodeling) and **Davis’s Law** (soft tissue adaptation), mechanical forces generated during early play, climbing, and foraging physically reshape an animal's skeleton, joint geometry, and tendon stiffness to match the exact physics of its local terrain.
3. **Continuous Recalibration Builds Robustness:** Because a growing animal's limb lengths and body mass change continuously over months or years, its nervous system must constantly re-solve its own kinematics. This ongoing recalibration teaches the brain *how to adapt to a changing body*—explaining why an injured animal can compensate and limp within seconds, whereas a rigid robot with a damaged actuator often fails catastrophically.

Modern robotics typically inverts this biological principle: engineers manufacture a rigid, full-featured "adult" body on day one, freeze its physical parameters, and attempt to train a control policy across all degrees of freedom simultaneously—discarding the morphological curriculum entirely.

---

## 6. Conclusion

Designing agents capable of navigating real-world uncertainty is not a choice between hand-coding, data-training, or growing curiosity. Rather, it requires recognizing which epistemic quadrant a problem occupies—and stacking all four layers the way biology does:
* **Hardcoded envelopes** provide provable safety bounds and reflexes (*known knowns*).
* **Data-trained models** handle fast, high-dimensional perception and motor interpolation (*known unknowns*).
* **Morphological priors and staged maturation** offload physical computation and prevent early combinatorial explosion (*unknown knowns*).
* **Sheltered, grown developmental curiosity** builds the compositional causal models required to survive the open-ended long tail (*unknown unknowns*).

---

## References

* Burda, Y., Edwards, H., Pathak, D., Storkey, A., Darrell, T., & Efros, A. A. (2018). Large-scale study of curiosity-driven learning. *arXiv preprint arXiv:1808.04355*.
* Elman, J. L. (1993). Learning and development in neural networks: The importance of starting small. *Cognition*, 48(1), 71–99.
* Pathak, D., Agrawal, P., Efros, A. A., & Darrell, T. (2017). Curiosity-driven exploration by self-supervised prediction. *Proceedings of the 34th International Conference on Machine Learning (ICML)*, 2778–2787.
* Pfeifer, R., & Bongard, J. (2006). *How the Body Shapes the Way We Think: A New View of Intelligence*. MIT Press.
* Wolff, J. (1892). *Das Gesetz der Transformation der Knochen* [The Law of Bone Remodeling]. August Hirschwald.