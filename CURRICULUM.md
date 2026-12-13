# CorelliaLab Coaching Curriculum Specification

A complete, implementation-exact engineering reference for the **world-side coaching curriculum** used across the `CorelliaLab/dexterity` `MVP-Full` test-bench worlds — centered on our active flagship **Demo 04.2 (5-Grade Primary-School Decomposition)** and documenting the shared mathematical engine and evolution from **Demo 01 → Demo 04.2**.

> **Zero-Cheat Black-Box Invariant:** Every rule in this document lives **100% inside the blind world** behind [`BlackBoxAgent`](./organism/INTERFACE.md). The organism receives only anonymous sensor/proprioceptor vectors and physical survival scalars (`absorbed_energy`, `pain`, `damage`, `strain`, `circadian_phase`). Zero grade IDs, lesson indices, deadlines, curveballs, or difficulty values ever cross into `organism/`.
>
> **LIMA Ethical Invariant (Least Intrusive, Minimally Aversive):** `Observation.pain` is reserved **exclusively** for physical outer-arena wall collisions. Timeouts, premature drops, closed Marshmallow Gates, and wrong effector actions strictly emit `pain = 0.0`.

---

## 1. Shared Curriculum Engine (Exact Mathematics)

All `MVP-Full` worlds share a common world-side progression engine (`Curriculum → Grades / Classes → Lessons → Trials`) grounded in [Paper 13](./paper/Coaching_Curricula_for_Autopoietic_Constructs.md).

### 1.1 Normalized Knee-Stopped Logarithmic Progression

Continuous difficulty curves (such as spawn distance or inter-food gap) map a normalized training index $\tilde{x} = x / x_{\max} \in [0, 1]$ onto a concave logarithmic ramp with steepness $\alpha = k \cdot x_{\max}$ (default $k = 0.08$, $x_{\max} = 100.0 \implies \alpha = 8.0$):

$$y(\tilde{x}) = \frac{\ln(1 + \alpha\,\tilde{x})}{\ln(1 + \alpha)}, \qquad v(\tilde{x}) = v_{\min} + (v_{\max} - v_{\min})\,y(\tilde{x})$$

- **Exact Kneedle Maximum-Curvature Knee:** Maximizing $y(\tilde{x}) - \tilde{x}$ gives the analytical knee point:
  $$\tilde{x}^* = \frac{1}{\ln(1 + \alpha)} - \frac{1}{\alpha} = \frac{1}{\ln 9} - \frac{1}{8} \approx 0.3301 \quad (x^* \approx 33.01,\; y^* \approx 0.5881)$$
- **Knee-Stop Exit (`knee_stop_frac = 0.48`):** Demos `03` and `04.2` exit each grade slightly past the knee at $x_{\text{end}} = 48.0$ ($y_{\text{stop}} \approx 0.7177$) rather than grinding along the flat asymptote ($x \in [50, 100]$), preserving metabolic surplus (*Careau Abundance regime*) and handing the remaining upper tail to stretch zingers and the next grade.
- **Power-Spaced Discrete Lessons:** For $N$ lessons indexed $\ell \in \{0, \dots, N-1\}$, lessons are tightly clustered near $x = 0$ to ground foundational habits and spread progressively wider toward $x_{\text{end}}$:
  $$x_\ell = x_{\text{end}} \left(\frac{\ell}{N - 1}\right)^p$$
  - Demo `01 / 02` (`P1`, `P2`): $x_{\text{end}} = 100.0$, $p = 2.0$, $N = 10$
  - Demo `03` (`C1`, `C2`, `C3`): $x_{\text{end}} = 48.0$ (knee-stopped) or $100.0$ (asymptote), $p = 1.85$
  - Demo `04.2`: $x_{\text{end}} = 48.0$, with $p = 1.85$ (`G1`), $1.35$ (`G2`), $1.30$ (`G3`, `G4`), $1.45$ (`G5`)

### 1.2 Anti-Overfitting Trial Mix (Desirable Difficulties)

On every trial for lesson $\ell > 0$, the world draws a uniform random value $u \sim \mathcal{U}[0, 1)$ to select one of three trial types (at $\ell = 0$, $100\%$ are standard):

| Trial Type | Demo `03` / `04.2` | Demo `01` / `02` | Continuous Curves (`G1`, `P1`, `P2`, `C1–C3`) | Discrete Ladders (`G2`, `G3`, `G4`) |
| :--- | :---: | :---: | :--- | :--- |
| **Easy Curveball** | `15%` | `15%` | Uniform in $[v_{\min},\, 0.58\,\mu_\ell]$ (`0.55` in `01/02`) | Previous lesson rung $\ell - 1$ |
| **Stretch Zinger** | `10%` | `7%` | Uniform above mean: $[\mu_\ell + 0.16\,\Delta v,\; \mu_\ell + 0.32\,\Delta v]$ (`G1`) / `+0.34` (`03`) / `+65..150 px` (`P1`) / `+45..120 s` (`P2`) | Next lesson rung $\ell + 1$ (or capstone stretch: `+0.80 s` in `G2 L4`, `1×1` burrow in `G3 L3`) |
| **Standard Lesson** | `75%` | `78%` | Clamped Gaussian $\mathcal{N}(\mu_\ell, \sigma_\ell^2)$ with $\sigma_\ell = \max(\sigma_{\min}, 0.08\,\mu_\ell)$ | Current lesson rung $\ell$ (`G5` adds $\pm 10\%$ Gaussian jitter on non-zero delays) |

### 1.3 Rolling Mastery Gate, Sleep-Atonia Pause & Soft Timeout

| Mechanism | Demo `04.2` & Demo `03` | Demo `01` & Demo `02` | Exact Behavior |
| :--- | :---: | :---: | :--- |
| **Mastery Threshold** | **`≥ 75%`** *(Wilson 85% floor)* | **`≥ 70%`** *(C-grade)* | Computed over rolling binary trial window `[1 = pass, 0 = fail]` |
| **Rolling Window** | `window_size = 8`, `min = 4` | `window_size = 10`, `min = 7` | Promotion triggers immediately once `len ≥ min` and `mean ≥ threshold`; window resets to `[]` |
| **Sleep-Atonia Pause** | Motionless `< 0.08 px/tick` for `≥ 0.45 s` | Same | Freezes `trial_active_time` while organism sleeps in motionless atonia (**disabled in `G5` Marshmallow Gate**, where waiting is deliberate) |
| **Soft Timeout (0 Pain)** | `active_time > limit × timeout_mult` | `active_time > limit × 2.5` | `timeout_mult = 2.2` in `G1/C1`, `1.6` in `G2–G5`; logs `fail` (`pain = 0.0`) and cleanly respawns next trial |

### 1.4 Flexible Sequencer, Consolidation Delays & Mixed Review (`Demo 04.2`)

In Demo `04.2`, the curriculum is driven by an ordered `schedule` list of entries `{"id": str, "enabled": bool, "delay_after_sec": float}`:

- **Default Sequence:** `g1 → g2 → g3 → g4 → g5` with `delay_after_sec = 0.0` (immediate promotion).
- **Reordering & Isolation:** Any subset of grades can be enabled, disabled, or reordered (e.g., Manipulation Track `g2 → g3 → g4`, or Solo `g5`).
- **Inter-Grade Consolidation Delay (`delay_after_sec > 0`):** Upon graduating a grade, the arena clears all items/zones/gates for the specified rest duration (`0 s → 2.0 days`), letting the organism run endogenous NREM/REM sleep consolidation before entering the next grade.
- **Post-Graduation Mixed Mastery Review:** After completing the final enabled grade, `graduated = True` and the world cycles round-robin through the **capstone lesson** of every enabled grade to test long-term retention without catastrophic forgetting.

---

## 2. Active Flagship Curriculum: Demo 04.2 (`Manipulation & Delayed-Gratification Lab`)

- **Canonical Code:** [`worlds/manipulation_lab/python/world.py`](./worlds/manipulation_lab/python/world.py) & [`worlds/manipulation_lab/js/world.js`](./worlds/manipulation_lab/js/world.js) (`lab_version="4.2"`)
- **Detailed Empirical & Anti-CPP Notes:** [`worlds/manipulation_lab/CURRICULUM_04_2.md`](./worlds/manipulation_lab/CURRICULUM_04_2.md)
- **Organism:** Completely unmodified `MVP-Full v1.1` (`PortConfig(M=4, K=7, P=4)`)

### 2.1 Core Pedagogical Strategy (Primary-School Skill Decomposition)

Instead of asking a reactive `8.3 Hz` organism to learn grabbing, sustained holding, stereo navigation while carrying, contextual dropping inside a small burrow, and multi-trip relaying all inside one grade, **Demo 04.2** isolates one primitive per grade:

1. **Isolation of Difficulty (Montessori):** Each grade introduces exactly one new sensorimotor dependency while keeping prior habits intact.
2. **Hold-Conditioning + Trainer Take-Away (Force-Free Retrieve):** In `G2` and `G3`, the trainer removes the carried object and delivers `+0.36` the moment the criterion is met — eliminating the cooling "hot-potato" workaround and preventing accidental drop habits from forming before carrying is fluent.
3. **Clean Start-Line Reset (Anti-CPP):** During early carry acquisition (`G3` and `G4 L0–L3`), placing the organism `30–50 px` from the spawned object outside the burrow eliminates empty-handed Conditioned Place Preference (CPP) camping inside the burrow, then turns **OFF** at `G4 L4–L6` once dropping is established.
4. **Errorless Backward Chaining (Operant Shaping):** `G4` introduces contextual release inside a huge `500×400` burrow (`L0`), then steps outside (`L1–L3`), then removes Start-Line Reset (`L4`), then demands 2-object autonomous relays (`L5–L6`).

### 2.2 Option B Sensory & Actuator Port (`M=4, K=7, P=4`)

Untouched `MVP-Full v1.1` builds bilateral stereo contrasts on the **first 12 lexicographic sensor pairs `(i < j)`** and conjunctive critic features on up to **24 pairwise products `s_i · s_j`**. At `K = 7`, `(0, 1)` is pair `#1`, `(2, 3)` is pair `#12`, and all $\binom{7}{2} = 21 \le 24$ pairwise products fit inside the value critic.

| Port | Index | World-Side Physics Mapping (Never Leaked to Organism) | Role in `MVP-Full v1.1` |
| :--- | :---: | :--- | :--- |
| **`actuators`** | `0, 1` | Left & right wheel drives in `[-1, 1]` (`0.70×` linear speed scalar while carrying) | Differential locomotion (`v_fwd`, `omega`) |
| **`actuators`** | `2` | Oral grip (`u_grip > +0.35` grabs unheld object `≤ 28 px`; `u_grip < -0.35` drops held object; `0.50 s` re-grab cooldown) | Manipulation (`G1`, `G2`, `G3`, `G4`) |
| **`actuators`** | `3` | Oral eat (`u_eat > +0.35` consumes unheld edible food `≤ 28 px`; inert on carry objects) | Feeding (`G1`, `G5`) |
| **`sensors`** | `0, 1` | **Unheld Item Stereo Odor (L, R):** $1 - \prod_{i}(1 - \min(0.995, e^{-d_i / 195}))$ over unheld items (drops to `0.0` once held) | Stereo pair `(0, 1)` → bilateral item chemotaxis |
| **`sensors`** | `2, 3` | **Zone / Burrow Doorway Stereo Odor (L, R):** nearest-interior-point vector (`inset = min(24, w/2)`), $\min(0.92, e^{-d / 195})$ outside → **`(1.0, 1.0)`** inside | Stereo pair `(2, 3)` → bilateral steering while carrying + unmistakable `0.92 → 1.00` entry threshold |
| **`sensors`** | `4` | **Edible-Food Touch:** `1.0` within `28 px` of unheld edible Food, else `0.0` | Drives `u_eat > +0.35` |
| **`sensors`** | `5` | **Carry-Object Touch:** `1.0` within `28 px` of unheld Carry Object, else `0.0` | Drives `u_grip > +0.35` |
| **`sensors`** | `6` | **Jaw Load:** `1.0` while carrying an object, else `0.0` | Critic pairs `(2, 6)`, `(3, 6)` encode *"inside burrow while carrying"* |
| **`proprio`** | `0..3` | `[v_fwd / 125.0, omega / 3.2, jaw_grip_pos, bite_jaw_pos]` (low-pass $\tau_v = 0.07\text{ s}$, $\tau_{\text{jaw}} = 0.08\text{ s}$) | Strictly egocentric kinematic feedback |

**Arena & Physical Constants:** `600 × 420 px` (`10 × 7` grid of `60 px` cells), `body_radius = 14 px`, bilateral nostrils at `nose_offset = 20 px`, `±0.48 rad`, `interact_radius = 28 px`, `max_speed = 125 px/s`, `max_turn = 3.2 rad/s`, `dt = 1/60 s`, `1 simulated day = 150 s` (`9,000` ticks, starting at circadian phase `0.15`).

---

### 2.3 Grade-by-Grade Specification (`G1 → G5`)

#### Grade 1 (`g1`) — Eat vs. Grab (`6` Lessons, `L0..L5`)
- **Primitive Isolated:** Bilateral item chemotaxis (`s[0..1]`) + effector routing (`s[4] → u_eat` on edible food vs. `s[5] → u_grip` on carry objects).
- **Rules:** Burrow and gate inactive (`s[2..3] = 0`). `L0–L1` present anchored edible food only (`+0.36`, cannot be lifted); `L2–L5` strictly alternate Food (`+0.36`) and Carry Object (`+0.30` grab snack + immediate Trainer Take-Away; `u_eat` is inert on carry objects).
- **Pass Deadline:** `11.0 + d / 20.0 s` (soft timeout at `2.2×`).

| Lesson | $x_\ell$ | $y_{\text{frac}}$ | Mean Spawn Distance $\mu_\ell$ | Trial Subtypes | Reward on Solve |
| :---: | :---: | :---: | :---: | :--- | :--- |
| **`L0`** | `0.00` | `0.000` | `30.0 px` | Food only (anchored) | `+0.36` on `u_eat` |
| **`L1`** | `2.44` | `0.081` | `62.5 px` | Food only (anchored) | `+0.36` on `u_eat` |
| **`L2`** | `8.81` | `0.243` | `127.1 px` | Alternating Food / Object | `+0.36` (`u_eat`) / `+0.30` (`u_grip`) |
| **`L3`** | `18.66` | `0.416` | `196.3 px` | Alternating Food / Object | `+0.36` (`u_eat`) / `+0.30` (`u_grip`) |
| **`L4`** | `31.77` | `0.575` | `260.2 px` | Alternating Food / Object | `+0.36` (`u_eat`) / `+0.30` (`u_grip`) |
| **`L5`** | `48.00` | `0.718` | `317.1 px` | Alternating Food / Object | `+0.36` (`u_eat`) / `+0.30` (`u_grip`) |

---

#### Grade 2 (`g2`) — Hold Still / Pure Grip Endurance (`5` Lessons, `L0..L4`)
- **Primitive Isolated:** Sustained grip inhibition (suppressing accidental `u_grip < -0.35` release across multi-second windows while moving freely).
- **Rules:** No burrow (`s[2..3] = 0`), no hot-potato cooling. One carry object spawns `38–105 px` from the organism. Once grabbed, continuous `hold_time` accumulates; dropping prematurely gives `0.0` pain and resets `hold_time = 0.0` (with `0.50 s` re-grab cooldown). Reaching `target_hold` triggers **Trainer Take-Away (`+0.36`)**.
- **Pass Deadline:** `22.0 + 2.5 × target_hold s` (soft timeout at `1.6×`).

| Lesson | $x_\ell$ | Stage Label | Target Hold | Curveball (`15%`) | Zinger (`10%`) |
| :---: | :---: | :--- | :---: | :---: | :---: |
| **`L0`** | `0.00` | Quick Hold | **`0.35 s`** | — | — |
| **`L1`** | `7.39` | Short Hold | **`0.85 s`** | `0.35 s` | `1.60 s` |
| **`L2`** | `18.83` | Steady Hold | **`1.60 s`** | `0.85 s` | `2.70 s` |
| **`L3`** | `32.55` | Long Hold | **`2.70 s`** | `1.60 s` | `4.00 s` |
| **`L4`** | `48.00` | Fluent Hold | **`4.00 s`** | `2.70 s` | **`4.80 s`** |

---

#### Grade 3 (`g3`) — Carry to Waypoint (`4` Lessons, `L0..L3` + `1×1` Zingers)
- **Primitive Isolated:** Steering along bilateral Waypoint doorway scent (`s[2..3]`) while keeping jaw load active (`s[6] = 1.0`, `0.70×` speed).
- **Rules:** Waypoint is anchored at the top-right corner (`x = 600 - w`, `y = 0`). One carry object spawns outside at distance `edge_d` from the waypoint border. **Clean Start-Line Reset** places the organism `30–50 px` from the object outside the waypoint (facing roughly toward it, $\pm 0.45\text{ rad}$), preventing empty-burrow CPP camping. Crossing inside the waypoint while holding triggers **Trainer Take-Away (`+0.36`)** — no drop is required yet.
- **Knee-Stop Design:** `G3` stops at `2×2` (`120×120`) and tests `1×1` (`60×60` @ `+124 px`) via `10%` zingers on `L3` so training moves smoothly into `G4` instead of over-grinding before release is introduced.
- **Pass Deadline:** `42.0 + edge_d / 4.0 s` (soft timeout at `1.6×`).

| Lesson | $x_\ell$ | Stage Label | Waypoint Size | Arena % | Outside `edge_d` | Start-Line Reset | Solve Condition |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **`L0`** | `0.00` | Wide Waypoint | `380 × 340` | `51.3%` | `+18 px` | **ON** (outside) | Enter zone carrying → `+0.36` |
| **`L1`** | `11.51` | Medium Waypoint | `260 × 240` | `24.8%` | `+40 px` | **ON** (outside) | Enter zone carrying → `+0.36` |
| **`L2`** | `28.33` | Compact Waypoint | `180 × 180` | `12.9%` | `+66 px` | **ON** (outside) | Enter zone carrying → `+0.36` |
| **`L3`** | `48.00` | 2×2 Waypoint | `120 × 120` (`2×2`) | `5.7%` | `+96 px` | **ON** (outside) | Enter zone carrying → `+0.36` |
| *Zinger* | — | *1×1 Zinger (`10%` at `L3`)* | `60 × 60` (`1×1`) | `1.4%` | `+124 px` | **ON** (outside) | Enter zone carrying → `+0.36` |

---

#### Grade 4 (`g4`) — Drop at Burrow & 2-Object Relay (`7` Lessons, `L0..L6`)
- **Primitive Isolated:** Contextual release (`s[2..3] = (1, 1) ∧ s[6] = 1 → u_grip < -0.35`), fading out Start-Line Reset, and autonomous multi-trip caching relays.
- **Rules:** **Zero hold snacks** and **no Trainer Take-Away** — calories are paid *only* on an explicit drop (`u_grip < -0.35`) whose snout drop point lands inside the burrow (with `6 px` edge tolerance). Dropping outside gives `0.0` energy and `0.0` pain.
  - On **`L5–L6` (2-Object Relay)**, the 1st burrow drop pays a `+0.16` bridge meal and immediately spawns a 2nd carry object outside at `edge_d` **without repositioning the organism** — demanding voluntary burrow exit, retrieval, and a 2nd burrow drop (`+0.36`) to pass the trial.
- **Pass Deadline:** `(50.0 + max(0, edge_d) / 4.0) × relay s` (soft timeout at `1.6×`).

| Lesson | $x_\ell$ | Stage Label | Burrow Size | Arena % | `edge_d` | Start-Line Reset | Relay Count | Reward Schedule |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`L0`** | `0.00` | Inside Drop | `500 × 400` | `79.4%` | `-60 px` *(inside)* | **ON** (inside) | `1` | `+0.36` on burrow drop |
| **`L1`** | `4.67` | Just Outside | `360 × 320` | `45.7%` | `+18 px` | **ON** (outside) | `1` | `+0.36` on burrow drop |
| **`L2`** | `11.51` | Medium Carry | `240 × 220` | `21.0%` | `+42 px` | **ON** (outside) | `1` | `+0.36` on burrow drop |
| **`L3`** | `19.49` | Small Carry | `160 × 160` | `10.2%` | `+68 px` | **ON** (outside) | `1` | `+0.36` on burrow drop |
| **`L4`** | `28.33` | 2×2 Free-Drop | `120 × 120` (`2×2`) | `5.7%` | `+96 px` | **OFF** | `1` | `+0.36` on burrow drop |
| **`L5`** | `37.87` | 2×2 Relay (2×) | `120 × 120` (`2×2`) | `5.7%` | `+96 px` | **OFF** | **`2`** | `+0.16` (1st) → `+0.36` (2nd) |
| **`L6`** | `48.00` | 1×1 Relay (2×) | `60 × 60` (`1×1`) | `1.4%` | `+120 px` | **OFF** | **`2`** | `+0.16` (1st) → `+0.36` (2nd) |

---

#### Grade 5 (`g5`) — The Marshmallow Gate (`6` Lessons, `L0..L5`)
- **Primitive Isolated:** Voluntary delayed gratification (waiting for a larger clustered reward instead of taking an immediate single reward, modulated endogenously by hunger/satiety).
- **Rules:** Organism starts at bottom-center `(300, 300)` facing upward (`-π/2 ± 0.18 rad`). A 50/50 randomized Left/Right alcove (`200 × 170 px`) holds `2×` or `3×` clustered edible foods (naturally producing a stronger combined odor gradient via $1 - \prod(1 - c_i)$) behind a transparent **non-painful (`pain = 0.0`) timed barrier**. The opposite side holds `1×` immediate ungated food (`+0.36`).
  - Eating the immediate food immediately vanishes the delayed alcove and logs a **`fail`**.
  - Waiting until the gate opens and eating all `2×`/`3×` delayed foods (`+0.72` / `+1.08` total) immediately vanishes the immediate side on first bite and logs a **`pass`**.
- **Pass Deadline:** `34.0 + 1.5 × delay_sec s` (soft timeout at `1.6×`; sleep-atonia pause disabled).

| Lesson | $x_\ell$ | Mean Gate Delay | Delayed Cluster | Total Delayed Energy | Curveball (`15%`) | Zinger (`10%`) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`L0`** | `0.00` | **`0.0 s`** *(open)* | `2×` food | `+0.72` | — | — |
| **`L1`** | `4.65` | **`1.5 s`** | `2×` food | `+0.72` | `0.25–0.55×` delay | `+3..7 s` (cap `26 s`) |
| **`L2`** | `12.71` | **`3.5 s`** | `2×` food | `+0.72` | `0.25–0.55×` delay | `+3..7 s` (cap `26 s`) |
| **`L3`** | `22.89` | **`6.5 s`** | `2×` food | `+0.72` | `0.25–0.55×` delay | `+3..7 s` (cap `26 s`) |
| **`L4`** | `34.73` | **`11.0 s`** | **`3×` food** | **`+1.08`** | `0.25–0.55×` delay | `+3..7 s` (cap `26 s`) |
| **`L5`** | `48.00` | **`16.0 s`** | **`3×` food** | **`+1.08`** | `0.25–0.55×` delay | `+3..7 s` (cap `26 s`) |

---

## 3. Prior Curricula in the Evolution Lineage (`Demos 01 → 04.1`)

All earlier curricula remain live and runnable for A/B comparison across the test-bench worlds:

### 3.1 Demo 01 & Demo 02 — Two-Program Parental Logarithmic Curriculum
- **Code:** [`worlds/olfactory_2wheel/python/world.py`](./worlds/olfactory_2wheel/python/world.py) (`M=2, K=2, P=2`) & [`worlds/foraging_cache/python/world.py`](./worlds/foraging_cache/python/world.py) (`M=4, K=7, P=4`)
- **Structure:** `10` classes (`C0..C9`, `p = 2.0`, `x_end = 100.0`), `70%` C-grade mastery (`window = 10`, `min = 7`), `78%` standard / `15%` curveball / `7%` zinger. Mastering `P1 C9` automatically unlocks `P2`.

| Class | $x_c$ | Program 1: Distance (`30 → 430 px`) | Program 2: Inter-Food Wait (`0 s → 3.0 d`) |
| :---: | :---: | :---: | :---: |
| **`C0`** | `0.00` | `30.0 px` | `0.0 s` (`0.00 d`) |
| **`C1`** | `1.23` | `47.1 px` | `19.3 s` (`0.13 d`) |
| **`C2`** | `4.94` | `90.6 px` | `68.2 s` (`0.45 d`) |
| **`C3`** | `11.11` | `145.8 px` | `130.3 s` (`0.87 d`) |
| **`C4`** | `19.75` | `202.6 px` | `194.1 s` (`1.29 d`) |
| **`C5`** | `30.86` | `256.5 px` | `254.8 s` (`1.70 d`) |
| **`C6`** | `44.44` | `306.0 px` | `310.6 s` (`2.07 d`) |
| **`C7`** | `60.49` | `351.3 px` | `361.4 s` (`2.41 d`) |
| **`C8`** | `79.01` | `392.4 px` | `407.7 s` (`2.72 d`) |
| **`C9`** | `100.00` | `430.0 px` | `450.0 s` (`3.00 d`) |

### 3.2 Demo 03 — Paper 13 Coached Caching → Accelerated Seasons
- **Code:** [`worlds/coached_caching/python/world.py`](./worlds/coached_caching/python/world.py) (`M=4, K=7, P=4`, `75%` mastery, `window = 8`, `min = 4`, knee-stop `x_end = 48.0`, `p = 1.85`)
- **4-Phase Progression (with 4-Arm Ablation: `Arm D` knee-stop, `Arm C` full asymptote, `Arm A` wild baseline, `Arm B` frozen `v1.0`):**
  1. **Class 1 — Anchored Feed Tube (`L0..L5`):** Anchored food (cannot be lifted), cache pad closed; distance `30.0 → 62.5 → 127.1 → 196.3 → 260.2 → 317.1 px` (`430 px` asymptote).
  2. **Class 2 — Caching Mechanics (`L0..L5`):** Movable food (`0.70×` carry), burrow-edge distance `20.0 → 36.3 → 68.6 → 103.1 → 135.1 → 163.5 px` (`220 px` asymptote), nested sub-ramp:
     - Burrow expands in place `1×1 (L0–L1) → 2×2 (L2–L5)`.
     - Pickup crumb fades `0.06 → 0.06 → 0.03 → 0.00 → 0.00 → 0.00`.
     - Deposit bridging treat (`+0.22`) schedule-thins **`100% → 100% → 75% → 50% → 25% → 0%`**.
     - Cache maturation ramps `15 s → 150 s (1.0 d)`; sealed-pod antecedent (`L0–L4`) unlocks to raw food at `L5`; `0.5 d` scavenger activates on `L4–L5`; open-floor drops pause next spawn for `2.5 s` (`0.0` pain).
  3. **Class 3 — Eat vs. Store (`L0..L4`):** Strictly **`0` coaching treats**; `2–3` food abundance bursts separated by mild gaps `12.0 → 23.5 → 44.3 → 64.6 → 82.3 s` (`110 s` asymptote), full `1.0 d` maturation & `0.5 d` scavenger.
  4. **Phase 4 — Free-Living Seasons:** Repeating **`2.5 d` Summer** (`375 s`, wild spawn every `22 s` up to `3` wild items) ↔ **`2.5 d` Winter** (`375 s`, zero wild spawns; survival depends on cached `2×` food + `E_s` reserves).

### 3.3 Demo 04.0 & 04.1 — Legacy 3-Class Shrinking Burrow (`lab_version="4.0" / "4.1"`)
Preserved in-place inside [`worlds/manipulation_lab/`](./worlds/manipulation_lab/) for direct A/B comparison against `v4.2`:
- Used the legacy 3-scent port (`s[0..1]` food stereo, `s[2..3]` potato stereo, `s[4]` **scalar** burrow odor, `s[5]` jaw load, `s[6]` generic touch) and 3 classes (`c1` Eat vs. Grab, `c2` Cooling Hot Potato + Shrinking Burrow, `c3` Marshmallow Gate).
- `v4.0` started `C2` outside an `85%` (`510×420`) burrow with cooling hold snacks (`0.14 → 0.00`); `v4.1` added 4-phase backward chaining starting from a `100%` (`600×420`) Full-World Burrow (`L0–L2` inside → `L3–L8` outside down to `1×1`).

---

## 4. Empirical Status & Design Lessons (Do Not Repeat)

### 4.1 Current Benchmark Summary (`45` Simulated Days, Seeds `101..606`, Unmodified `MVP-Full v1.1`)

| Curriculum Configuration | `G1` / `G2` / `G3` Grad | Mean Max Hold | Waypoint Carries | Zero-Snack Outside Drops | `2×2` Free-Drops | `G5` Marshmallow |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`v4.2` Full 5-Grade (`G1 → G5`)** | **`6/6` · `6/6` · `5/6`** | **`20.3 s`** *(max `26.9 s`)* | **`36.3`** | **`17.3`** *(5/6 reach `G4L3–L4`)* | **`5.3`** *(max `16`)* | queued behind `G4` |
| **`v4.2` Manipulation (`G2 → G3 → G4`)** | — · **`6/6`** · **`5/6`** | **`19.8 s`** *(max `26.0 s`)* | **`31.5`** | **`20.2`** *(**`5/6`** reach `G4L4`)* | **`5.2`** *(max `14`)* | — |
| **`v4.2` Solo `G5` (Marshmallow Gate)** | — | — | — | — | — | **`6/6`** *(D10–32, **`67.6%`**)* |
| **`v4.1` Legacy `Solo C2` (Scalar Burrow)** | `C2`: `0/6` | — | — | `0.2` | `0.2` *(max `1`)* | — |
| **`v4.0` Legacy `Solo C2` (85% Outside)** | `C2`: `0/6` | — | — | `0.0` | `0.0` | — |

### 4.2 Verified Anti-Patterns ("Gotchas")
1. **Do NOT reward empty-handed burrow visits ("Walk to Waypoint" warmup):** Rewarding entry without holding an object creates severe **Conditioned Place Preference (CPP)** — once carrying begins, the organism sprints empty-handed into the waypoint and camps there until starvation.
2. **Do NOT leave the organism inside the burrow during early carry acquisition:** Without Clean Start-Line Reset in `G3`, organisms spent `57.2%` of all ticks lingering empty-handed inside the burrow after delivery. Resetting cleanly outside during `G3` and `G4 L0–L3`, then turning reset OFF at `G4 L4`, prevents early CPP while still testing autonomous exit later.
3. **Do NOT use monaural scalar burrow sensing or weak wall-edge gradients:** Along flat borders of a large rectangular burrow, edge distance produces almost zero left/right contrast (`|Δs| ≈ 0.03`). Full-strength nearest-interior-point doorway stereo (`≤ 0.92` outside → `(1.0, 1.0)` inside) provides clean steering from `500×400` down to `60×60`.
4. **Do NOT grind `1×1` before introducing contextual release:** Knee-stopping `G3` at `2×2` (with `1×1` zingers) transfers smoothly into `G4` contextual burrow dropping.

### 4.3 Open Frontier for the Next Iteration
- **Autonomous Post-Delivery Exit & Multi-Trip Relay (`G4 L4 → L5/L6`):** Organisms now reliably execute zero-snack `2×2` burrow drops with Start-Line Reset OFF (`G4 L4`), yet `0/6` graduate the 2-object relay (`G4 L5/L6`) within 45 days. After collecting `+0.36` inside the burrow, mild post-reward burrow linger slows voluntary exit toward the newly spawned `96 px`-distant object within the trial timer.
- **Architectural Connection ([Mathematical System Diagram](./architecture/math.html)):** In `MVP-Full v1.1`, `B4` selects a new skill slot every `0.12 s` (`8.3 Hz`) from instantaneous `THAL` state without a persistent sub-goal/option latch (`B6 = None`). Solving fluent multi-trip caching cleanly separates what can be taught purely by **world-side curriculum shaping** (anti-linger exit transitions, foraging-vs.-caching alternation) vs. what requires a **persistent working-memory / option-latch bridge** in the organism architecture.

---

## 5. Quick Reference: Running & Customizing Curricula

```bash
# Verify Demo 04.2 / 04.1 / 04.0 invariants & Python <-> JS parity (< 1e-9)
python3 tests/verify_demo04.py

# Verify Demo 01 / 02 / 03 invariants & zero-cheat black-box audit
python3 tests/verify_parity.py
python3 tests/verify_demo02.py
python3 tests/verify_demo03.py
python3 tests/verify_blackbox_leak.py

# Run 6-seed multi-day benchmarks
python3 tests/bench_manipulation_lab.py --days 45
python3 tests/bench_coached_caching.py
python3 tests/bench_olfactory_2wheel.py
```

Custom Python schedule example (Demo `04.2`, Manipulation Track with a `0.5 d` consolidation rest between `G3` and `G4`):

```python
from organism.python import MVPFullOrganism, wrap_black_box
from worlds.manipulation_lab.python import ManipulationLabConfig, ManipulationLabWorld

world = ManipulationLabWorld(
    ManipulationLabConfig(
        seed=101,
        lab_version="4.2",
        schedule=(
            {"id": "g1", "enabled": False, "delay_after_sec": 0.0},
            {"id": "g2", "enabled": True,  "delay_after_sec": 0.0},
            {"id": "g3", "enabled": True,  "delay_after_sec": 75.0},  # 0.5 simulated day rest
            {"id": "g4", "enabled": True,  "delay_after_sec": 0.0},
            {"id": "g5", "enabled": False, "delay_after_sec": 0.0},
        ),
    )
)
organism = MVPFullOrganism(world.PORT_SPEC, seed=101, version="1.1")
agent = wrap_black_box(organism)

for _ in range(9000):  # 1 simulated day (150 s at 60 Hz)
    world.step(agent)
```
