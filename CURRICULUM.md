# CorelliaLab Coaching Curriculum Specification

A complete, implementation-exact engineering reference for the **world-side coaching curriculum** used across the `CorelliaLab/dexterity` `MVP-Full` test-bench worlds — centered on our active flagship **Demo 04.4 (Convex Exponential Coaching & Unseen-Reward Delayed Gratification Lab)** and documenting the shared mathematical engine and evolution from **Demo 01 → Demo 04.4**.

> **Zero-Cheat Black-Box Invariant:** Every rule in this document lives **100% inside the blind world** behind [`BlackBoxAgent`](./organism/INTERFACE.md). The organism receives only anonymous sensor/proprioceptor vectors and physical survival scalars (`absorbed_energy`, `pain`, `damage`, `strain`, `circadian_phase`). Zero grade IDs, lesson indices, deadlines, curveballs, or difficulty values ever cross into `organism/`.
>
> **LIMA Ethical Invariant (Least Intrusive, Minimally Aversive):** `Observation.pain` is reserved **exclusively** for physical outer-arena wall collisions. Timeouts, premature drops, empty Wait Pads, post-`1×` empty ITIs, and wrong effector actions strictly emit `pain = 0.0`.

---

## 1. Shared Curriculum Engine (Exact Mathematics)

All `MVP-Full` worlds share a common world-side progression engine (`Curriculum → Grades / Classes → Lessons → Trials`) grounded in [Paper 13](./paper/Coaching_Curricula_for_Autopoietic_Constructs.md), refined via [Consultation 01 (GPT-6.3 Astra)](./paper/Consultation_01_GPT63_Astra_Caching_Curriculum.md), and corrected in **Demo 04.4** ([Design Note 05](./architecture/DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md)).

### 1.1 Convex Exponential Progression (`Demo 04.4+`) vs. Legacy Concave Logarithmic Ramp (`Demos 01–04.3`)

In **`Demo 04.4`**, continuous difficulty curves (starting with `G1` spawn distance) replace the inverted concave logarithmic ramp with a **strictly accelerating convex exponential curve** ($\beta = 2.2$) over normalized lesson progress $u = \ell / (N - 1) \in [0, 1]$:

$$y_{\exp}(u) = \frac{e^{\beta u} - 1}{e^\beta - 1}, \qquad v(u) = v_{\min} + (v_{\max} - v_{\min})\,y_{\exp}(u)$$

- **Why Convex Exponential Replaced Concave Logarithmic:** In `v4.0–v4.3`, the logarithmic ramp $y_{\log}(\tilde{x}) = \ln(1 + 8\tilde{x})/\ln 9$ had a *decreasing* derivative (jumping steeply early and flattening out at the end — the exact inverse of progressive skill shaping). With `exponential_curve(u, beta=2.2)`, the earliest steps are gentle (`+20.0 px`, `+31.0 px`) so foundational reflexes consolidate with high success, and each subsequent lesson ramps progressively steeper (`+48.1 px`, `+74.8 px`, `+116.1 px`, strictly increasing second differences $\Delta^2 v > 0$).
- **Legacy Concave Logarithmic Ramp (preserved bit-for-bit in `Demos 01–04.3`):**
  $$y_{\log}(\tilde{x}) = \frac{\ln(1 + \alpha\,\tilde{x})}{\ln(1 + \alpha)} \quad (\alpha = 8.0), \qquad x_\ell = x_{\text{end}}\left(\frac{\ell}{N-1}\right)^p$$
  with analytical Kneedle knee $\tilde{x}^* = 1/\ln(1+\alpha) - 1/\alpha \approx 0.3301$ and knee-stop $x_{\text{end}} = 48.0$ in Demos `03`, `04.2`, and `04.3` ($p = 1.85$ in `G1`/`C1–C3`, $1.35$ in `G2`, $1.30$ in `G3`/`G4`, $1.25$ in `G4.5`/`G5R`, $1.45$ in legacy `v4.3 G6`).

### 1.2 Anti-Overfitting Trial Mix (Desirable Difficulties)

On every trial for lesson $\ell > 0$, the world draws a uniform random value $u \sim \mathcal{U}[0, 1)$ to select one of three trial types (at $\ell = 0$, $100\%$ are standard):

| Trial Type | Demo `03` / `04.2–04.4` | Demo `01` / `02` | Continuous Curves (`G1`, `P1`, `P2`, `C1–C3`) | Discrete Ladders (`G2`, `G3`, `G4`, `G4.5`, `G5R`, `G6`) |
| :--- | :---: | :---: | :--- | :--- |
| **Easy Curveball** | `15%` | `15%` | Uniform in $[v_{\min},\, 0.58\,\mu_\ell]$ (`0.55` in `01/02`) | Previous lesson rung $\ell - 1$ (`0.25–0.55×` delay in `v4.3 G6`; `0.55–0.75×` dwell on `v4.4 G6 L3+`) |
| **Stretch Zinger** | `10%` | `7%` | Uniform above mean: $[\mu_\ell + 0.16\,\Delta v,\; \mu_\ell + 0.32\,\Delta v]$ (`G1`) / `+0.34` (`03`) / `+65..150 px` (`P1`) / `+45..120 s` (`P2`) | Next lesson rung $\ell + 1$ (capstone stretch: `+0.80 s` in `G2 L4`, `1×1` burrow in `G3 L3`, `+1.5..3.5 s` dwell in `v4.4 G6`) |
| **Standard Lesson** | `75%` | `78%` | Clamped Gaussian $\mathcal{N}(\mu_\ell, \sigma_\ell^2)$ with $\sigma_\ell = \max(\sigma_{\min}, 0.08\,\mu_\ell)$ | Current lesson rung $\ell$ (`G6` adds $\pm 10\%$ Gaussian jitter on non-zero waits) |

### 1.3 Rolling Mastery Gate, Sleep-Atonia Pause & Soft Timeout

| Mechanism | Demo `04.4` / `04.3` / `04.2` / `03` | Demo `01` & Demo `02` | Exact Behavior |
| :--- | :---: | :---: | :--- |
| **Mastery Threshold** | **`≥ 75%`** *(Wilson 85% floor)* | **`≥ 70%`** *(C-grade)* | Computed over rolling binary trial window `[1 = pass, 0 = fail]` |
| **Rolling Window** | `window_size = 8`, `min = 4` | `window_size = 10`, `min = 7` | Promotion triggers immediately once `len ≥ min` and `mean ≥ threshold`; window resets to `[]` |
| **Sleep-Atonia Pause** | Motionless `< 0.08 px/tick` for `≥ 0.45 s` | Same | Freezes `trial_active_time` while organism sleeps in motionless atonia (**disabled in `G6`/`G5`/`C3`**, where stillness is deliberate waiting) |
| **Soft Timeout (0 Pain)** | `active_time > limit × timeout_mult` | `active_time > limit × 2.5` | `timeout_mult = 2.2` in `G1/C1`, `1.6` in `G2–G6`; logs `fail` (`pain = 0.0`) and cleanly respawns next trial |

### 1.4 Flexible Sequencer, Consolidation Delays & Mixed Review (`Demo 04.3 / 04.4`)

In Demos `04.3` and `04.4`, the curriculum is driven by an ordered `schedule` list of entries `{"id": str, "enabled": bool, "delay_after_sec": float}`:

- **Default `v4.4` / `v4.3` Sequence:** `g1 → g2 → g3 → g4 → g45 → g5r → g6` with `delay_after_sec = 0.0` (immediate promotion).
- **Reordering & Isolation:** Any subset of grades can be enabled, disabled, or reordered (e.g., `G1 → G6 (Unseen Patience)` for fast delayed-gratification testing, Manipulation & Relay `g2 → g3 → g4 → g45 → g5r`, Return & Relay `g45 → g5r`, or Solo `g6`).
- **Inter-Grade Consolidation Delay (`delay_after_sec > 0`):** Upon graduating a grade, the arena clears all items/zones/gates for the specified rest duration (`0 s → 2.0 days`), letting the organism run endogenous NREM/REM sleep consolidation before entering the next grade.
- **Post-Graduation Mixed Mastery Review:** After completing the final enabled grade, `graduated = True` and the world cycles round-robin through the **capstone lesson** of every enabled grade to test long-term retention without catastrophic forgetting.

---

## 2. Active Flagship Curriculum: Demo 04.4 (`Convex Exponential & Unseen-Reward Patience Lab`)

- **Canonical Code:** [`worlds/manipulation_lab/python/world.py`](./worlds/manipulation_lab/python/world.py) & [`worlds/manipulation_lab/js/world.js`](./worlds/manipulation_lab/js/world.js) (`lab_version="4.4"` default; `"4.3"`, `"4.2"`, `"4.1"`, `"4.0"` preserved bit-for-bit)
- **Diagnostic Motivation:** [Design Note 05](./architecture/DEMO044_EXPONENTIAL_UNSEEN_DELAYED_GRATIFICATION_V32.md) (scientific audit of `v4.3` concave curriculum inversion + `G6` scent-stacking confound) + [Consultation 01 (GPT-6.3 Astra)](./paper/Consultation_01_GPT63_Astra_Caching_Curriculum.md)
- **Default Organism:** Unmodified [`MVP-Full v3.2`](./organism/python/mvp_full.py) (`PortConfig(M=4, K=7, P=4)`)

### 2.1 Core Pedagogical Strategy (7-Grade Decomposition + Un-Cheatable `G6`)

1. **Convex Exponential Skill Ramping (`G1` in `v4.4`):** Starts gently (`30 → 50 → 81 px`) so motor grounding and effector discrimination consolidate without overload, then accelerates steeply (`129 → 204 → 320 px`) once the core reflex is fluent.
2. **Isolation of Difficulty (`G1–G5R`, Montessori + Force-Free Retrieve):** Each grade isolates **one** sensorimotor dependency (`G1` effectors → `G2` grip endurance → `G3` stereo carry → `G4` single-trip contextual drop → `G4.5` post-drop burrow exit & `w_val` rebalancing → `G5R` multi-axis relaxed `2×` relay → `G6` unseen-reward delayed gratification).
3. **Un-Cheatable Unseen-Reward Wait Pad (`G6` in `v4.4`):** In `v4.3`, stacking `3×` food behind a painless transparent gate emitted `2.30×` stronger food odor (`s[0..1]`) than the `1×` side — letting a stateless chemotaxis heuristic score **`100%`** by simply following the stronger smell into the barrier until it opened! **`Demo 04.4` eliminates that confound completely:**
   - **ZERO food exists inside the Wait Pad** before the full dwell completes. The Wait Pad emits *only* the neutral Zone/Pad cue (`s[2..3]`, which carries `0` innate caloric value).
   - The accessible `1×` temptation snack sits on the opposite side (progressively *closer* than the Wait Pad on `L4–L6`), emitting the **only** edible food odor (`s[0..1]`) in the arena.
   - To earn the unseen `3×` payout (`+1.08`), the organism must **actively ignore the closer, visible, scented `1×` food**, navigate onto the completely empty neutral Wait Pad, and **hold sustained dwell (`0.8 s → 12.0 s`)** while receiving zero immediate food reward. Leaving early decays dwell progress (`2.0×` decay rate, preventing edge-grazing).
   - **Compensatory Post-`1×` Empty ITI (`18–28 s`, Rachlin / Mazur / Hayden protocol):** Grabbing the immediate `1×` snack removes the Wait Pad and enforces an empty inter-trial interval (`18–28 s`) before the next trial spawns, so total caloric rate over time is strictly higher for patient waiting (`3× / (travel + dwell)`) than impulsive grabbing (`1× / (travel + ITI)`).
   - **Automated Falsification Gate (`tests/verify_demo04.py`):** A stateless `DumbChemotaxisAgent` that greedily follows `s[0..1]` scores **`0/20 = 0.0%`** on `v4.4 G6` (`L2–L6`), proving genuine learned anticipation is required.

### 2.2 Option B Sensory & Actuator Port (`M=4, K=7, P=4`)

Untouched `MVP-Full` builds bilateral stereo contrasts on the **first 12–18 sensor pairs `(i < j)`** and conjunctive critic features across all $\binom{7}{2} = 21$ pairwise products.

| Port | Index | World-Side Physics Mapping (Never Leaked to Organism) | Role in `MVP-Full` |
| :--- | :---: | :--- | :--- |
| **`actuators`** | `0, 1` | Left & right wheel drives in `[-1, 1]` (`0.70×` linear speed scalar while carrying) | Differential locomotion (`v_fwd`, `omega`) |
| **`actuators`** | `2` | Oral grip (`u_grip > +0.35` grabs unheld object `≤ 28 px`; `u_grip < -0.35` drops held object; `0.50 s` re-grab cooldown) | Manipulation (`G1`, `G2`, `G3`, `G4`, `G4.5`, `G5R`) |
| **`actuators`** | `3` | Oral eat (`u_eat > +0.35` consumes unheld edible food `≤ 28 px`; inert on carry objects) | Feeding (`G1`, `G4.5`, `G6`) |
| **`sensors`** | `0, 1` | **Unheld Item Stereo Odor (L, R):** $1 - \prod_{i}(1 - \min(0.995, e^{-d_i / 195}))$ over unheld items (drops to `0.0` once held; in `v4.4 G6`, ONLY the `1×` temptation emits this before dwell completes!) | Stereo pair `(0, 1)` → bilateral item chemotaxis |
| **`sensors`** | `2, 3` | **Zone / Burrow / Wait Pad Stereo Cue (L, R):** nearest-interior-point vector (`inset = min(24, w/2)`), $\min(0.92, e^{-d / 195})$ outside → **`(1.0, 1.0)`** inside | Stereo pair `(2, 3)` → burrow carry cue (`G3–G5R`) and empty neutral Wait Pad cue (`v4.4 G6`) |
| **`sensors`** | `4` | **Edible-Food Touch:** `1.0` within `28 px` of unheld edible Food, else `0.0` | Drives `u_eat > +0.35` |
| **`sensors`** | `5` | **Carry-Object Touch:** `1.0` within `28 px` of unheld Carry Object, else `0.0` | Drives `u_grip > +0.35` |
| **`sensors`** | `6` | **Jaw Load:** `1.0` while carrying an object, else `0.0` | Encodes *"inside burrow while carrying"* |
| **`proprio`** | `0..3` | `[v_fwd / 125.0, omega / 3.2, jaw_grip_pos, bite_jaw_pos]` (low-pass $\tau_v = 0.07\text{ s}$, $\tau_{\text{jaw}} = 0.08\text{ s}$) | Strictly egocentric kinematic feedback |

**Arena & Physical Constants:** `600 × 420 px` (`10 × 7` grid of `60 px` cells), `body_radius = 14 px`, bilateral nostrils at `nose_offset = 20 px`, `±0.48 rad`, `interact_radius = 28 px`, `max_speed = 125 px/s`, `max_turn = 3.2 rad/s`, `dt = 1/60 s`, `1 simulated day = 150 s` (`9,000` ticks, starting at circadian phase `0.15`).

---

### 2.3 Grade-by-Grade Specification (`G1 → G6`)

#### Grade 1 (`g1`) — Eat vs. Grab (`6` Lessons, `L0..L5`, Convex Exponential $\beta = 2.2$ in `v4.4`)
- **Primitive Isolated:** Bilateral item chemotaxis (`s[0..1]`) + effector routing (`s[4] → u_eat` on edible food vs. `s[5] → u_grip` on carry objects).
- **Rules:** Burrow and Wait Pad inactive (`s[2..3] = 0`). `L0–L1` present anchored edible food only (`+0.36`, cannot be lifted); `L2–L5` strictly alternate Food (`+0.36`) and Carry Object (`+0.30` grab snack + immediate Trainer Take-Away; `u_eat` is inert on carry objects).
- **Pass Deadline:** `11.0 + d / 20.0 s` (soft timeout at `2.2×`).

| Lesson | $u_\ell$ | `v4.4` $y_{\exp}$ ($\beta=2.2$) | **`v4.4` Distance $\mu_\ell$** *(Step $\Delta$)* | Legacy `v4.3` Log $\mu_\ell$ | Trial Subtypes | Reward on Solve |
| :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **`L0`** | `0.00` | `0.0000` | **`30.0 px`** *(—)* | `30.0 px` | Food only (anchored) | `+0.36` on `u_eat` |
| **`L1`** | `0.20` | `0.0689` | **`50.0 px`** *(+20.0)* | `62.5 px` | Food only (anchored) | `+0.36` on `u_eat` |
| **`L2`** | `0.40` | `0.1758` | **`81.0 px`** *(+31.0)* | `127.1 px` | Alternating Food / Object | `+0.36` (`u_eat`) / `+0.30` (`u_grip`) |
| **`L3`** | `0.60` | `0.3419` | **`129.1 px`** *(+48.1)* | `196.3 px` | Alternating Food / Object | `+0.36` (`u_eat`) / `+0.30` (`u_grip`) |
| **`L4`** | `0.80` | `0.5997` | **`203.9 px`** *(+74.8)* | `260.2 px` | Alternating Food / Object | `+0.36` (`u_eat`) / `+0.30` (`u_grip`) |
| **`L5`** | `1.00` | `1.0000` | **`320.0 px`** *(+116.1)* | `317.1 px` | Alternating Food / Object | `+0.36` (`u_eat`) / `+0.30` (`u_grip`) |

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
- **Pass Deadline:** `42.0 + edge_d / 4.0 s` (soft timeout at `1.6×`).

| Lesson | $x_\ell$ | Stage Label | Waypoint Size | Arena % | Outside `edge_d` | Start-Line Reset | Solve Condition |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **`L0`** | `0.00` | Wide Waypoint | `380 × 340` | `51.3%` | `+18 px` | **ON** (outside) | Enter zone carrying → `+0.36` |
| **`L1`** | `11.51` | Medium Waypoint | `260 × 240` | `24.8%` | `+40 px` | **ON** (outside) | Enter zone carrying → `+0.36` |
| **`L2`** | `28.33` | Compact Waypoint | `180 × 180` | `12.9%` | `+66 px` | **ON** (outside) | Enter zone carrying → `+0.36` |
| **`L3`** | `48.00` | 2×2 Waypoint | `120 × 120` (`2×2`) | `5.7%` | `+96 px` | **ON** (outside) | Enter zone carrying → `+0.36` |
| *Zinger* | — | *1×1 Zinger (`10%` at `L3`)* | `60 × 60` (`1×1`) | `1.4%` | `+124 px` | **ON** (outside) | Enter zone carrying → `+0.36` |

---

#### Grade 4 (`g4`) — Drop at Burrow · Single-Trip (`5` Lessons, `L0..L4`)
- **Primitive Isolated:** Contextual release (`s[2..3] = (1, 1) ∧ s[6] = 1 → u_grip < -0.35`) with **zero hold snacks** and **no Trainer Take-Away**.
- **Rules:** Calories (`+0.36`) are paid *only* on an explicit drop (`u_grip < -0.35`) inside the burrow (`6 px` border tolerance). Dropping outside gives `0.0` energy and `0.0` pain. Clean Start-Line Reset remains ON throughout `G4` so single-trip drop mastery reaches `2×2` cleanly before `G4.5` explicitly trains voluntary exit.
- **Pass Deadline:** `50.0 + max(0, edge_d) / 4.0 s` (soft timeout at `1.6×`).

| Lesson | $x_\ell$ | Stage Label | Burrow Size | Arena % | `edge_d` | Start-Line Reset | Reward Schedule |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **`L0`** | `0.00` | Inside Drop | `500 × 400` | `79.4%` | `-60 px` *(inside)* | **ON** (inside) | `+0.36` on burrow drop |
| **`L1`** | `7.92` | Just Outside | `360 × 320` | `45.7%` | `+18 px` | **ON** (outside) | `+0.36` on burrow drop |
| **`L2`** | `19.49` | Medium Carry | `240 × 220` | `21.0%` | `+42 px` | **ON** (outside) | `+0.36` on burrow drop |
| **`L3`** | `33.03` | Small Carry | `160 × 160` | `10.2%` | `+68 px` | **ON** (outside) | `+0.36` on burrow drop |
| **`L4`** | `48.00` | 2×2 Drop | `120 × 120` (`2×2`) | `5.7%` | `+84 px` | **ON** (outside) | `+0.36` on burrow drop |

---

#### Grade 4.5 (`g45`) — Return Journey / Burrow Disengagement (`6` Lessons, `L0..L5`)
- **Primitive Isolated:** Voluntary post-delivery burrow exit (disengagement) + restoring `w_val[item(0,1)] ≈ w_val[burrow(2,3)]` so empty-handed agents immediately leave the burrow for outside items instead of lingering inside.
- **Rules (`120 × 120` `2×2` burrow throughout, ZERO mouse teleport after drop):**
  - **`4.5A` (`L0–L1`, Leave Nest):** Organism starts empty-handed inside the `2×2` burrow; anchored edible food (`+0.36`) sits outside at `food_d`. Exiting and eating passes the trial.
  - **`4.5B` (`L2–L3`, Drop → Outside Food):** Carry object spawns outside at `obj_d`. Dropping it inside the `2×2` burrow pays **`0.0` energy inside** and immediately spawns anchored edible food (`+0.36`) outside at `food_d` (no mouse reset). Exiting and eating passes the trial.
  - **`4.5C` (`L4–L5`, Fading Bridge Relay):** Dropping the 1st object inside the `2×2` burrow pays `0.0` inside and spawns the **2nd carry object** outside at `obj_d` *plus* a fading anchored bridge snack (`±22 px` beside it, `100% @ +0.20` on `L4`, `50% @ +0.16` on `L5`). Delivering & dropping the 2nd object inside the `2×2` burrow pays `+0.36` and passes the trial!

| Lesson | $x_\ell$ | Sub-Stage | Mode | Carry `obj_d` | Outside `food_d` | Bridge Food Prob / Energy | Pass Deadline |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| **`L0`** | `0.00` | `4.5A` Leave Close | `leave` | — | `+26 px` | `100%` / `+0.36` *(main)* | `36.5 s` |
| **`L1`** | `6.42` | `4.5A` Leave Mid | `leave` | — | `+62 px` | `100%` / `+0.36` *(main)* | `45.5 s` |
| **`L2`** | `15.27` | `4.5B` Drop→OutFood Close | `drop_out_food` | `+28 px` | `+26 px` | `100%` / `+0.36` *(main)* | `78.5 s` |
| **`L3`** | `25.33` | `4.5B` Drop→OutFood Mid | `drop_out_food` | `+42 px` | `+38 px` | `100%` / `+0.36` *(main)* | `85.0 s` |
| **`L4`** | `36.32` | `4.5C` Bridge Relay 100% | `bridge` (`2×`) | `+28 px` | beside `#2` | `100%` / `+0.20` *(+`0.36` drop 2)* | `124.0 s` |
| **`L5`** | `48.00` | `4.5C` Bridge Relay 50% | `bridge` (`2×`) | `+38 px` | beside `#2` | `50%` / `+0.16` *(+`0.36` drop 2)* | `129.0 s` |

---

#### Grade 5 (`g5r`) — Relaxed 2-Object Relay (`5` Lessons, `L0..L4`)
- **Primitive Isolated:** Pure continuous multi-object caching with **ZERO Start-Line Reset** and **ZERO outside food lures** — multi-axis relaxed to defeat $0.75^2$ compounding.
- **Rules:** Every trial requires **2 consecutive outside carry objects** delivered and dropped inside the burrow. Drop 1 pays `relay_first_energy = +0.16` and spawns the 2nd carry object outside at `edge_d` while leaving the organism inside the burrow; exiting voluntarily, grabbing object `#2`, carrying back, and dropping inside pays `+0.36` and passes the trial (tracked in `pure_relays_completed`, `pure_relays_2x2`, `pure_relays_1x1`).
- **Pass Deadline:** `(65.0 + edge_d / 3.5) × 2 s` (soft timeout at `1.6×`).

| Lesson | $x_\ell$ | Stage Label | Burrow Size | Arena % | Outside `edge_d` | Start Reset | Outside Food | Relay Count |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`L0`** | `0.00` | `160×160` Close Relay | `160 × 160` | `10.2%` | `+24 px` | **OFF** | **None** | **`2×`** |
| **`L1`** | `8.49` | `2×2` Close Relay | `120 × 120` (`2×2`) | `5.7%` | `+28 px` | **OFF** | **None** | **`2×`** |
| **`L2`** | `20.18` | `2×2` Mid Relay | `120 × 120` (`2×2`) | `5.7%` | `+56 px` | **OFF** | **None** | **`2×`** |
| **`L3`** | `33.48` | `2×2` Far Relay | `120 × 120` (`2×2`) | `5.7%` | `+88 px` | **OFF** | **None** | **`2×`** |
| **`L4`** | `48.00` | `1×1` Precision Relay | `60 × 60` (`1×1`) | `1.4%` | `+108 px` | **OFF** | **None** | **`2×`** |

---

#### Grade 6 (`g6`) — Unseen-Reward Wait Pad (`7` Lessons, `L0..L6` in `v4.4`)
- **Primitive Isolated:** Genuine **unseen-reward delayed gratification** — foregoing a closer, directly scented, immediately edible `1×` snack (`s[0..1]`) to enter and dwell calmly on an **empty neutral Wait Pad** (`s[2..3]`, zero food inside!) until an unseen `3×` payout (`+1.08`) materializes.
- **Coaching Progression (Pavlovian Cue Charging → Leave-It Temptation → Extended Silent Wait):**
  - **Phase A — Charge the Neutral Cue (`L0–L1`, no temptation):** The empty Wait Pad (`s[2..3]`) spawns with no competing `1×` food. Dwelling continuously for `0.8 s` (`L0`) or `2.2 s` (`L1`) materializes `2×` / `3×` edible food right on the pad, teaching the organism that the neutral cue predicts a large unseen payout after stillness.
  - **Phase B — Leave-It Temptation + Compensatory ITI (`L2–L6`):** A `1×` immediate edible snack (`+0.36`, emitting the arena's **only** food odor `s[0..1]`) spawns on the opposite side (50/50 randomized Left/Right each trial), starting farther (`L2`), then equal (`L3`), then **progressively closer than the Wait Pad (`L4–L6`)** while required dwell scales exponentially (`2.5 → 3.5 → 5.0 → 8.0 → 12.0 s`).
  - Eating the `1×` snack vanishes the Wait Pad, triggers a **compensatory empty ITI (`18–28 s`, `pain = 0.0`)**, and logs a **`fail`** (immediate choice).
  - Dwelling continuously on the empty Wait Pad until `dwell_time ≥ delay_sec` vanishes the `1×` snack, materializes `3×` edible foods (`+1.08` total) inside the pad, and eating them logs a **`pass`** (delayed choice). Stepping off the pad early decays `dwell_time` at `2.0×` rate.
- **Pass Deadline:** `38.0 + 2.0 × delay_sec s` (soft timeout at `1.6×`; sleep-atonia pause disabled).

| Lesson | Stage Label | Required Dwell | Unseen Payout | Pad Size | Pad Offset `(dx, cy)` | `1×` Temptation `(dx, y)` | Post-`1×` Empty ITI |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`L0`** | Charge Pad (`0.8 s`) | **`0.8 s`** | `2×` (`+0.72`) | `140 px` | `(±80, 215)` | None *(cue charge)* | `0 s` |
| **`L1`** | Charge Pad (`2.2 s`) | **`2.2 s`** | `3×` (`+1.08`) | `140 px` | `(±115, 185)` | None *(cue charge)* | `0 s` |
| **`L2`** | Leave It · Far (`2.5 s`) | **`2.5 s`** | `3×` (`+1.08`) | `140 px` | `(±120, 195)` | `(∓215, 115)` *(far)* | **`18.0 s`** |
| **`L3`** | Leave It · Equal (`3.5 s`) | **`3.5 s`** | `3×` (`+1.08`) | `135 px` | `(±155, 155)` | `(∓155, 155)` *(equal)* | **`20.0 s`** |
| **`L4`** | Leave It · Closer (`5.0 s`) | **`5.0 s`** | `3×` (`+1.08`) | `130 px` | `(±160, 140)` | `(∓105, 210)` *(closer!)* | **`22.0 s`** |
| **`L5`** | Silent Wait (`8.0 s`) | **`8.0 s`** | `3×` (`+1.08`) | `125 px` | `(±165, 135)` | `(∓90, 220)` *(closer!)* | **`25.0 s`** |
| **`L6`** | Silent Wait (`12.0 s`) | **`12.0 s`** | `3×` (`+1.08`) | `120 px` | `(±165, 135)` | `(∓75, 228)` *(closest!)* | **`28.0 s`** |

> **Legacy `v4.3` G6 Marshmallow Gate (preserved under `lab_version="4.3"`):** Placed `2×`/`3×` already-spawned foods behind a transparent barrier (`0.0 → 16.0 s`). Because stacked food emitted `2.30×` stronger odor through the barrier, a stateless chemotaxis heuristic scored `100%` without waiting or prediction — the exact confound `Demo 04.4` removes (`DumbChemotaxisAgent == 0.0%`).

---

## 3. Prior Curricula in the Evolution Lineage (`Demos 01 → 04.2`)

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

### 3.3 Demo 04.0, 04.1 & 04.2 — Earlier Manipulation Lab Revisions (`lab_version="4.0" / "4.1" / "4.2"`)
Preserved bit-for-bit inside [`worlds/manipulation_lab/`](./worlds/manipulation_lab/) for direct A/B comparison against `v4.3`:
- **`v4.2` ([`CURRICULUM_04_2.md`](./worlds/manipulation_lab/CURRICULUM_04_2.md)):** Introduced Option B stereo burrow sensing and 5-grade decomposition (`g1..g5`), lifting zero-snack drops `~100×` over `v4.1`. Bundled `G4 L4` (reset OFF) and `G4 L5–L6` (`2×` relay at `+96 px` / `+120 px`) without `G4.5` disengagement or multi-axis relaxation, resulting in `0/6` `G4` graduations even at 75 days (`2/6` seeds starved at `E_s = 0.02`).
- **`v4.1` & `v4.0`:** Used the legacy 3-scent port (`s[0..1]` food stereo, `s[2..3]` potato stereo, `s[4]` **scalar** burrow odor, `s[5]` jaw load, `s[6]` generic touch) and 3 classes (`c1` Eat vs. Grab, `c2` Cooling Hot Potato + Shrinking Burrow, `c3` Marshmallow Gate). `v4.0` started `C2` outside an `85%` (`510×420`) burrow; `v4.1` added 4-phase backward chaining from a `100%` (`600×420`) Full-World Burrow.

---

## 4. Empirical Status & Design Lessons (Do Not Repeat)

### 4.1 Controlled Experiments A–F Diagnostic (`10` Sim Days on Frozen `v4.2`-Trained `MVP-Full v1.1`, `5` Seeds)

Before building `Demo 04.3`, we cloned 5 already-trained `v4.2` `G4`-stage brains (untouched `MVP-Full v1.1`) across the controlled diagnostic conditions proposed in [Consultation 01 (GPT-6.3 Astra)](./paper/Consultation_01_GPT63_Astra_Caching_Curriculum.md) with **zero mouse resets**:

| Condition | Setup (`10` sim days, `0` resets) | Deliv / Day | `2×` Relays | Exit `≤ 15 s` *(Med)* | Empty in Burrow | Final `wItem` vs. `wBurr` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`A` Baseline** | `2×2`, obj `@ +96 px`, `+0.36` in-burrow | `0.66` | `3.0` | `97.8%` (`1.1 s`) | `26.7%` | `0.02` vs. `0.06` |
| **`B` Outside Reward** | `2×2`, obj `@ +96 px`, **`+0.36` food `@ +24 px` outside** | `0.54` | `2.4` | `96.0%` (`0.2 s`) | **`19.1%`** | **`0.05`** *(2.5×!)* vs. `0.06` |
| **`D` Close Object** | `2×2`, obj **`@ +24 px`**, `+0.36` in-burrow | **`1.90`** *(2.9×!)* | **`9.2`** | `98.6%` (`0.0 s`) | `27.3%` | `0.03` vs. `0.06` |
| **`D2` Oversized Burrow** | `240×220`, obj `@ +24 px`, `+0.36` in-burrow | `1.62` | `7.8` | `96.5%` (`0.8 s`) | `31.6%` | `0.03` vs. `0.07` |
| **`E` Combined B + D** | `2×2`, obj `@ +28 px` + outside food `@ +24 px` | **`1.56`** | **`7.6`** | **`99.1%`** (`0.4 s`) | `22.9%` | **`0.04`** vs. `0.05` |
| **`F / F2` Control** | Start empty inside burrow **with NO prior delivery** | — | — | `83.9–87.1%` (**`4.6–5.7 s`**) | **`40.7–63.9%`** | — |

**Key Diagnostic Proof:** Control `F / F2` lingered *longer* (`4.6–5.7 s`) than natural post-delivery exits (`0.0–1.1 s`), falsifying the hypothesis that `v4.2`'s `0/6` relay stall was caused by missing working memory or post-delivery refractory! Instead, `G3` + `G4` Start-Line Reset depressed `w_val[item]` far below `w_val[burrow]`, and jumping straight to `+96 px` compounded `0.75²` failures. Also note `D` (`120×120`) outperformed `D2` (`240×220`) because oversized burrows increase empty interior wandering.

### 4.2 Full 75-Day Benchmark Summary (`75.0` Simulated Days, Seeds `101..606`, Unmodified `MVP-Full v1.1`)

| Configuration (`75.0 d` unless noted) | `G4` Grad | `G4.5` Grad | Mean `2×2` Drops | `G4.5C` Bridge Relays | `G5R` Pure `2×` Relays *(0 Reset, 0 Out-Food)* | Mean Final `E_s` *(Starved `<0.10`)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`v4.3` Full 7-Grade (`G1 → G6`)** | **`4/6`** *(+1 `G4L4`)* | **`2/6`** *(D60, D71)* | **`42.5`** *(max `84`)* | **`56`** *(`4/6` seeds)* | **`18`** *(`10` at `2×2`, up to `G5R L3` @ `+88 px`)* | **`0.84`** *(`0/6`)* |
| **`v4.3` Manipulation & Relay (`G2 → G5R`)** | **`6/6` (100%)** | **`4/6`** *(D48–D62)* | **`58.2`** *(max `78`)* | **`75`** *(`5/6` seeds)* | **`56`** *(`38` at `2×2`, `4/6` seeds, up to `G5R L3`)* | **`0.86`** *(`0/6`)* |
| **`v4.3` Solo `G6` Marshmallow *(45 d)*** | — | — | — | — | **`6/6` `G6` grad** *(D10–32, **`67.6%`** delayed: `67.9%` sat / `59.3%` hun)* | **`1.00`** *(`0/6`)* |
| **`v4.2` Full 5-Grade Control *(No `G4.5`)*** | `0/6` *(4 `G4L4`, 1 `G4L5`)* | — | `16.8` *(max `33`)* | — | `0` *(no seed graduated `G4L5`)* | `0.43` *(**`2/6` starved**)* |
| **`v4.1` / `v4.0` Legacy `Solo C2` *(45 d)*** | `C2`: `0/6` | — | `0.2` / `0.0` | — | `0` | — |

### 4.3 Verified Anti-Patterns ("Gotchas")
1. **Do NOT reward empty-handed burrow visits ("Walk to Waypoint" warmup):** Rewarding entry without holding an object creates severe **Conditioned Place Preference (CPP)** — once carrying begins, the organism sprints empty-handed into the waypoint and camps there until starvation.
2. **Do NOT treat Start-Line Reset as a free pass to skip disengagement:** Resetting cleanly outside during `G3` and `G4` prevents early CPP, **but** quietly trains zero exit behavior while depressing `w_val[item]`. Always insert **Grade 4.5 (Return Journey)** — moving the drop reward outside the burrow — before demanding autonomous multi-trip relays!
3. **Do NOT compound `0.75²` difficulty across multiple axes at once:** Never simultaneously disable Start-Line Reset, shrink to `2×2` / `1×1`, jump to `+96 px`, and double trips from `1 → 2`. Relax distance (`+24 px`) and size (`160×160`) when introducing `2×` relays (`G5R L0`), then tighten one axis at a time.
4. **Do NOT use monaural scalar burrow sensing or oversized `240×220` relay burrows:** Full-strength nearest-interior-point doorway stereo (`≤ 0.92` outside → `(1.0, 1.0)` inside) provides clean steering, while compact `160×160 → 120×120` burrows minimize empty interior wandering.

### 4.4 Open Frontier for the Next Iteration
- **Precision `1×1` Relays (`G5R L3 → L4`) & True Ecological Food Caching (`Grades 6–9`):** `Demo 04.3` proves that untouched `MVP-Full v1.1` can learn **continuous zero-reset, zero-outside-food `2×` object relays** up to `2×2 @ +88 px` purely via world-side coaching. The next natural frontiers are:
  1. Pushing `G5R` across `L4` (`1×1 @ +108 px`) and verifying whether `v1.1` sustains long-range carrying (`> 100 px`) without Tier 2 (`v1.2b` `NE`-gated option hysteresis).
  2. Implementing **Consultation 01's ecological food grades (`Grades 6–9`)**: real edible food preservation inside the burrow, **retrieval before famine** (detectable stocked-larder state), artificial seasons, and the **Clayton–Raby Scrub-Jay two-burrow reversal test** — which will falsifiably test Tiers 3–4 (`v1.3` / `v2.0`) in [`architecture/FUTURE_MEMORY_NOTES.md`](./architecture/FUTURE_MEMORY_NOTES.md).

---

## 5. Quick Reference: Running & Customizing Curricula

```bash
# Verify Demo 04.3 / 04.2 / 04.1 / 04.0 invariants & Python <-> JS parity (< 1e-9)
python3 tests/verify_demo04.py

# Verify Demo 01 / 02 / 03 invariants & zero-cheat black-box audit
python3 tests/verify_parity.py
python3 tests/verify_demo02.py
python3 tests/verify_demo03.py
python3 tests/verify_blackbox_leak.py

# Run 6-seed multi-day benchmarks (use --presets on 2-core machines to batch 75-day runs cleanly)
python3 tests/bench_manipulation_lab.py --days 75 --presets 1
python3 tests/bench_manipulation_lab.py --days 75 --presets 2
python3 tests/bench_manipulation_lab.py --days 75 --presets 4
python3 tests/bench_coached_caching.py
python3 tests/bench_olfactory_2wheel.py
```

Custom Python schedule example (Demo `04.3`, Manipulation & Relay Track with a `0.5 d` consolidation rest between `G4` and `G4.5`):

```python
from organism.python import MVPFullOrganism, wrap_black_box
from worlds.manipulation_lab.python import ManipulationLabConfig, ManipulationLabWorld

world = ManipulationLabWorld(
    ManipulationLabConfig(
        seed=101,
        lab_version="4.3",
        schedule=(
            {"id": "g1",  "enabled": False, "delay_after_sec": 0.0},
            {"id": "g2",  "enabled": True,  "delay_after_sec": 0.0},
            {"id": "g3",  "enabled": True,  "delay_after_sec": 0.0},
            {"id": "g4",  "enabled": True,  "delay_after_sec": 75.0},  # 0.5 simulated day rest
            {"id": "g45", "enabled": True,  "delay_after_sec": 0.0},
            {"id": "g5r", "enabled": True,  "delay_after_sec": 0.0},
            {"id": "g6",  "enabled": False, "delay_after_sec": 0.0},
        ),
    )
)
organism = MVPFullOrganism(world.PORT_SPEC, seed=101, version="1.1")
agent = wrap_black_box(organism)

for _ in range(9000):  # 1 simulated day (150 s at 60 Hz)
    world.step(agent)
```
