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

## Two-Program Parental Logarithmic Curriculum (World-Side Coaching Only)

Just like a parent coaching a young organism through progressive life stages, both programs live **100% inside the world**—shaping where and when food appears and grading trials externally without ever leaking program numbers, class indices, wait timers, or difficulty scalars into the organism:

### Program 1 — Spatial Distance (`C0..C9`, `30 px → 430 px`)
- **Logarithmic Distance Curve:** Distance `y(x)` from mouse to cheese rises logarithmically from right under the snout (`d_min = 30 px`) to across the arena (`d_max = 430 px`):
  $$y_1(x) = 30 + 400 \frac{\ln(1 + 0.08\,x)}{\ln(1 + 0.08 \cdot 100)}, \qquad x_c = 100 \left(\frac{c}{9}\right)^{2}$$
- **Non-Uniform Class Spacing (`C = 10` discrete classes):** Tightly clustered near `x = 0` (`C0 = 30 px`, `C1 = 47 px`, `C2 = 90 px`, `C3 = 146 px`) to ground essential chemotaxis cleanly, then spreading progressively wider toward `x = 100` (`... C7 = 352 px`, `C8 = 393 px`, `C9 = 430 px`).
- **C-Grade Mastery Gate (`70%`):** Distance-scaled active capture deadline (`4.5 + d / 26 s`, automatically paused during motionless sleep atonia). Reaching `>= 70%` solves over a rolling window (`min 7`, up to `10` trials) promotes to the next class; mastering `C9` automatically launches **Program 2**.

### Program 2 — Temporal Scarcity / Inter-Food Wait (`C0..C9`, `0 s → 3.0 Simulated Days`)
- **Starts Automatically After Completing Program 1:** Simulates realistic ecological scarcity across multi-day diurnal cycles (`Day 0, Day 1, Day 2, ...`, `150 s / day`).
- **Logarithmic Wait-Delay Curve:** After each trial, the arena waits `y_2(x)` seconds with **no cheese present** (`sensors = [0.0, 0.0]`) before spawning the next full-arena cheese (`165–430 px`):
  $$y_2(x) = 450 \frac{\ln(1 + 0.08\,x)}{\ln(1 + 0.08 \cdot 100)}\text{ s}, \qquad x_c = 100 \left(\frac{c}{9}\right)^{2}$$
  - `C0 (x = 0)`: **`0 s`** (cheese appears immediately upon eating the last cheese)
  - `C1..C3`: `19 s → 68 s → 130 s (~0.87 days)`
  - `C4..C6`: `1.29 d → 1.69 d → 2.07 d`
  - `C7..C9`: `2.41 d → 2.73 d → 3.00 simulated days (450 s)`
- **Anti-Overfitting Trial Mix (Both Programs):**
  - **78% Standard Lesson:** Gaussian around class mean `μ_c` with small spread (`σ_c = max(floor, 0.08 μ_c)`).
  - **15% Curveball (Easier Review):** Closer distance in Program 1 or shorter surprise wait in Program 2 (`[min, 0.55 μ_c]`).
  - **7% Zinger (Rare Creative Stretch):** Much farther distance in Program 1 (`+65..150 px`) or unexpected extended drought in Program 2 (`+45..120 s`).
- **A/B Comparison Mode:** Set `curriculum=False` to run an unstructured full-arena random-spawn baseline with identical organism code.
