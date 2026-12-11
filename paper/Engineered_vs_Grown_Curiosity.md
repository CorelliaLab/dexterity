# Engineered vs. Grown Curiosity: Local Minima, Destabilization, and the Limits of Universal Exploration Across Machine Learning, Control Theory, and Animal Science

**Date:** December 10, 2026

## Abstract

A recurring intuition in embodied intelligence is that adaptive behaviors like curiosity cannot be hardcoded through strict rules, but must instead be *grown* through developmental interaction. To test this hypothesis rigorously, this paper conducts a cross-disciplinary comparative survey spanning reinforcement learning (RL), control theory, and animal science. We confirm that naive rule-based curiosity mechanisms in engineering routinely fail—succumbing to local minima traps such as the "Noisy TV" problem in RL and catastrophic destabilization such as Rohrs' counterexample in adaptive control. However, we also demonstrate that biological and evolved curiosity are not immune to these same mathematical constraints, facing the No Free Lunch theorem and ecological traps known as supernormal stimuli. Synthesizing findings across all three fields, we argue that the dichotomy between "grown" and "engineered" curiosity is false: robust agency requires a hybrid architecture in which engineered homeostatic and safety priors scaffold an open-ended, learning-progress-driven developmental process.

---

## 1. Introduction

In prior surveys of animal science, operant training, and educational psychology, we observed that curiosity emerges when an organism's homeostatic, threat-appraisal, and information-seeking subsystems are carefully calibrated through environmental scaffolding rather than rigid instruction. This observation naturally invites a strong hypothesis: **engineering disciplines that attempt to specify curiosity through strict mathematical rules will fail to generalize across environments, falling into local minima traps or destabilizing under real-world complexity.**

Good science requires testing this hypothesis against the engineering literature itself—and subjecting the alternative ("growing" curiosity) to the same level of scrutiny. This paper evaluates how **machine learning (RL)** and **control theory** formalize exploration, catalogs their classic failure modes and modern countermeasures, compares them directly against biological mechanisms, and examines why neither pure engineering nor pure evolution offers a universal free pass.

---

## 2. Machine Learning: Intrinsic Motivation, Local Traps, and Learning Progress

In reinforcement learning, engineers have long attempted to induce curiosity by adding an **intrinsic reward bonus** ($r_t^{\text{int}}$) to an agent's extrinsic task reward, paying the agent whenever it encounters novel states or high prediction error (e.g., Pathak et al., 2017; Burda et al., 2018). Empirical evaluations confirm that naive prediction-error bonuses routinely collapse into predictable failure modes:

### 2.1 Classic Failure Modes
* **The "Noisy TV" Problem (Burda et al., 2018):** When an agent is rewarded for raw prediction error, placing a source of irreducible stochasticity—such as a television displaying random static—into the environment creates an infinite reward trap. Because static is fundamentally unpredictable (high *aleatoric* uncertainty), the agent becomes permanently hypnotized by the noise and abandons its primary task.
* **Detachment and Derailment (Ecoffet et al., 2019):** Because novelty bonuses decay as states are visited, curious RL agents frequently suffer from **detachment**—wandering away from a promising frontier and losing the policy required to return once local novelty evaporates. When attempting to revisit a frontier, stochastic exploration noise often knocks the agent off narrow trajectories (**derailment**).
* **Non-Stationarity Destabilization:** Standard RL optimizers assume a stationary reward landscape. Because an engineered curiosity bonus continually evaporates as the agent learns, the optimization target shifts beneath the value function, frequently inducing policy oscillation or value collapse.

### 2.2 The Engineering Countermeasure: Learning Progress
Machine learning researchers did not remain trapped by raw prediction error. **Learning Progress** architectures—pioneered by Schmidhuber (1991, 2010) and formalized in developmental robotics by Oudeyer, Kaplan, and Hafner (2007) as *Intelligent Adaptive Curiosity*—replace raw error with the *derivative of error*: rewarding the agent for the rate at which its predictions are improving. Under a learning-progress objective, a Noisy TV yields high prediction error but **zero learning progress**, causing the agent to lose interest and move on. Notably, this mathematical refinement independently rediscovered the exact "Goldilocks Zone" observed in developmental psychology.

---

## 3. Control Theory: Dual Control and the Stability–Excitation Paradox

Decades before modern deep reinforcement learning, control theory formalized the exact same exploration–exploitation dilemma under the framework of **Dual Control** (Feldbaum, 1960). When a controller operates a physical system with unknown parameters, every control input must simultaneously serve two conflicting objectives:
1. **Control (Exploitation):** Steer the system safely toward its reference state.
2. **Probing (Exploration):** Inject perturbations into the system to observe its response and identify its underlying dynamics.

### 3.1 Intractability and Destabilization
Control theory provides rigorous mathematical confirmation that naive exploration destabilizes physical systems:
* **Intractability of Optimal Dual Control:** Feldbaum (1960) demonstrated that computing the mathematically optimal balance between probing and controlling requires solving a nested stochastic dynamic programming problem over all future belief states—a computation that scales intractably for almost all nonlinear systems.
* **Persistent Excitation vs. Catastrophic Blow-Up:** To converge on accurate system parameters, adaptive controllers require **Persistent Excitation (PE)**—sufficiently rich, continuous probing signals. However, physical environments invariably contain unmodeled high-frequency dynamics and sensor delays. In the landmark **Rohrs' Counterexample**, Rohrs et al. (1982) proved that standard adaptive controllers—mathematically guaranteed to be stable in idealized models—can **destabilize and diverge to infinity** when subjected to small, realistic unmodeled dynamics or measurement noise.

### 3.2 The Control-Theoretic Countermeasure: Safe Invariant Sets
Modern safe control addresses destabilization not by abandoning engineered exploration, but by bounding it mathematically. Frameworks utilizing **Control Barrier Functions (CBFs)** and **Lyapunov stability** allow an adaptive controller to probe freely *only within a provably safe invariant set*. Structurally, this mathematical safety fence performs the exact same functional role as **neophobia** and the **endocrine survival gate** in biological organisms.

---

## 4. Cross-Field Comparative Synthesis

Aligning animal science, machine learning, and control theory reveals that all three disciplines are wrestling with the same fundamental trade-off between information gain, local traps, and systemic stability:

| Dimension | Animal Science / Neuroethology | Machine Learning / RL | Control Theory |
| :--- | :--- | :--- | :--- |
| **Curiosity Engine** | Dopaminergic SEEKING & prediction error | Intrinsic reward / Learning Progress | Probing / Persistent Excitation (PE) |
| **Classic Local Trap** | Supernormal stimuli (addiction, endless foraging loops) | The "Noisy TV" (aleatoric noise trap) | Poor parameter identification (insufficient excitation) |
| **Destabilization Mode** | Predation, poisoning, metabolic exhaustion | Non-stationary value collapse / derailment | Adaptive blow-up (Rohrs' counterexample) |
| **Built-In Safety Brake** | Neophobia & glucocorticoid scarcity gate | Epistemic vs. aleatoric uncertainty separation | Control Barrier Functions & Lyapunov bounds |

---

## 5. Scientific Pushback: Why "Growing Curiosity" Is Not a Free Pass

While the engineering literature strongly validates the fragility of naive rule-based curiosity, rigorous scientific inquiry must also challenge the counter-claim that "grown" or evolved curiosity universally escapes these traps. Three major caveats emerge:

1. **The No Free Lunch Theorem Applies to Biology (Wolpert & Macready, 1997):** No search, optimization, or exploration strategy—whether hardcoded in software or grown over millions of years of evolution—can be optimal across *all* possible environments. Biological curiosity succeeds because it is heavily biased toward the statistical regularities of Earth's ecosystems. Placed in an adversarial or alien environment where those priors fail, grown biological curiosity fails just as severely as an engineered algorithm.
2. **Biology Suffers From Its Own "Noisy TV" Traps:** Evolved curiosity is not immune to local minima. Ethologists term biological Noisy TVs **supernormal stimuli**—artificial or parasitic triggers that hijack evolved curiosity and reward circuits without delivering adaptive value. Slot machines, algorithmic media feeds, and brood parasites (such as cuckoo chicks exploiting host birds' feeding instincts) trap biological agents through the exact same mechanism by which static traps an RL agent.
3. **Evolution Hardcodes the Scaffold; Development Grows the Behavior:** Even in AI subfields dedicated to "growing" open-ended behavior—such as **Novelty Search** (Lehman & Stanley, 2011), which evolves agents purely for behavioral diversity to escape deceptive local optima, or **POET** (Wang et al., 2019), which co-evolves environments alongside agents—engineers must still specify the underlying rules of the substrate. Biology operates identically: genetics **hardcodes the architectural priors** (the SEEKING circuit, the metabolic-stress switch, the learning-progress bias), while **development and coaching** grow specific adaptive behaviors inside that scaffold.

---

## 6. Conclusion

Cross-comparing machine learning, control theory, and animal science dissolves the binary between "engineered" and "grown" curiosity. Engineers cannot hardcode *what* an agent should be curious about across every possible environment, because open-ended worlds inevitably break static rules through Noisy TVs and unmodeled dynamics. Yet growing curiosity without engineered constraints is equally vulnerable to supernormal stimuli and destabilization. The unifying lesson across all three fields is that resilient agency requires **well-engineered homeostatic, safety, and learning-progress rules** that act as a stable scaffold within which open-ended, self-directed behavior can safely grow.

---

## References

* Burda, Y., Edwards, H., Pathak, D., Storkey, A., Darrell, T., & Efros, A. A. (2018). Large-scale study of curiosity-driven learning. *arXiv preprint arXiv:1808.04355*.
* Ecoffet, A., Huizinga, J., Lehman, J., Stanley, K. O., & Clune, J. (2019). Go-Explore: A new approach for hard-exploration problems. *arXiv preprint arXiv:1901.10995*.
* Feldbaum, A. A. (1960). Dual control theory. I–IV. *Automation and Remote Control*, 21(9), 874–880.
* Lehman, J., & Stanley, K. O. (2011). Abandoning objectives: Evolution through the search for novelty alone. *Evolutionary Computation*, 19(2), 189–223.
* Oudeyer, P. Y., Kaplan, F., & Hafner, V. V. (2007). Intrinsic motivation systems for autonomous mental development. *IEEE Transactions on Evolutionary Computation*, 11(2), 265–286.
* Pathak, D., Agrawal, P., Efros, A. A., & Darrell, T. (2017). Curiosity-driven exploration by self-supervised prediction. *Proceedings of the 34th International Conference on Machine Learning (ICML)*, 2778–2787.
* Rohrs, C. E., Valavani, L., Athans, M., & Stein, G. (1982). Robustness of adaptive control algorithms in the presence of unmodeled dynamics. *IEEE Transactions on Automatic Control*, 30(9), 881–889.
* Schmidhuber, J. (1991). Curious model-building control systems. *Proceedings of the International Joint Conference on Neural Networks*, 1458–1463.
* Schmidhuber, J. (2010). Formal theory of creativity, fun, and intrinsic motivation (1990–2010). *IEEE Transactions on Autonomous Mental Development*, 2(3), 230–247.
* Wang, R., Lehman, J., Clune, J., & Stanley, K. O. (2019). Paired Open-Ended Trailblazer (POET): Endlessly generating increasingly complex and diverse learning environments and their solutions. *arXiv preprint arXiv:1901.01753*.
* Wolpert, D. H., & Macready, W. G. (1997). No free lunch theorems for optimization. *IEEE Transactions on Evolutionary Computation*, 1(1), 67–82.