# World 01: Olfactory + 2-Wheel Mouse & Cheese Test Bench

A strictly blind test-bench world built against [`organism/INTERFACE.md`](../../organism/INTERFACE.md) to coach and evaluate an embodiment-agnostic **`MVP-Full`** organism from a completely blank slate.

## Black-Box Contract

- **Handshake:** `PortConfig(num_actuators=2, num_sensors=2, num_proprio=2)`
- **World → Organism (`Observation`):**
  - `sensors[2]`: two anonymous olfactory flux readings sampled from slightly offset bilateral receptors on the body's front edge (continuous exponential gradient `exp(-d / 195)` around real edible cheese).
  - `proprio[2]`: two anonymous egocentric body-motion scalars (`[v_fwd / max_speed, omega / max_turn]`). Zero global coordinates or heading.
  - `absorbed_energy`: real caloric impulse (`0.36`) delivered strictly upon physical contact with cheese (`INV-05`).
  - `pain`: wall impact nociception scalar (`[0.3, 1.0]` on collision, `0.0` otherwise).
  - `strain`: actuator effort and wall-pushing load.
  - `circadian_phase`: continuous diurnal phase in `[0, 1)` (`150 s` cycle).
- **Organism → World (`Action`):**
  - `actuators[2]`: two anonymous continuous drives in `[-1, 1]`, mapped privately inside world physics to differential-drive wheel torques.

## Parental Logarithmic Curriculum (World-Side Coaching Only)

Just like a parent coaching a young animal, the curriculum lives **100% inside the world**—shaping where food appears and grading trials externally without ever leaking class numbers, syllabus stage, or difficulty scalars into the organism:

- **Logarithmic Difficulty Curve:** Distance `y(x)` from mouse to cheese rises logarithmically from right under the snout (`d_min = 30 px`) to across the arena (`d_max = 430 px`):
  $$y(x) = d_{\min} + (d_{\max} - d_{\min}) \frac{\ln(1 + 0.08\,x)}{\ln(1 + 0.08\,x_{\max})}, \qquad x_c = x_{\max} \left(\frac{c}{C - 1}\right)^{2}$$
- **Non-Uniform Class Spacing (`C = 10` discrete classes `C0..C9`):** Classes cluster tightly near `x = 0` (`C0 = 30 px`, `C1 = 47 px`, `C2 = 90 px`, `C3 = 146 px`, ...) to build essential foundational skills cleanly, then spread progressively wider toward `x = 100` (`... C7 = 352 px`, `C8 = 393 px`, `C9 = 430 px`) to encourage generalization and creative foraging.
- **C-Grade Mastery Gate (`70%`):** Each trial has a distance-scaled active-time limit (`4.5 + d / 26 s`, automatically paused if the agent is externally motionless during sleep atonia). Reaching `>= 70%` solves over a rolling window (`min 7`, up to `10` trials) promotes the agent to the next class.
- **Anti-Overfitting Trial Mix:**
  - **78% Standard Lesson:** Gaussian around class mean `μ_c` with small variance (`σ_c = max(6 px, 0.08 μ_c)`).
  - **15% Curveball (Easier Review):** Drawn from `[d_min, 0.55 μ_c]` to test retention of close-range control.
  - **7% Zinger (Rare Creative Stretch):** Drawn from `[μ_c + 65, μ_c + 150]` (clamped to `d_max`) to probe out-of-distribution generalization.
- **A/B Comparison Mode:** Set `curriculum=False` to run an unstructured full-arena random-spawn baseline with identical organism code.
