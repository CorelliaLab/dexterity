# Demo 04.2 Curriculum Reference (`Manipulation & Delayed-Gratification Lab`)

A practical engineering & training reference describing how **Demo 04.2** decomposes **foraging, sustained holding, stereo carrying, contextual burrow dropping, 2-object relaying, and delayed gratification** into five isolated grades on the **completely untouched `MVP-Full v1.1` organism** (`PortConfig(M=4, K=7, P=4)`).

> **Zero-Cheat Rule:** Zero lines of `organism/` were changed for `04.2`. Everything below lives strictly inside the blind world (`worlds/manipulation_lab/`) behind `BlackBoxAgent`.
> **Master Specification:** For the complete mathematical engine, exact lesson tables, and evolution across Demos `01 → 04.2`, see [`CURRICULUM.md`](../../CURRICULUM.md).

---

## 1. Why `04.2` Exists (What `04.1` Revealed)

`Demo 04.1` introduced errorless backward chaining (`100%` full-world burrow → `1×1`) and got `4/6` Solo C2 seeds to `15.9%` burrows plus our first `2×2` zero-snack drops—but `0/6` seeds graduated `1×1`. Diagnostics isolated three root causes:

1. **Bundled skills in one grade (`C2`):** Asking the organism to simultaneously learn *sustained holding*, *navigating toward a shrinking burrow*, *crossing into the burrow*, and *dropping only inside* created conflicting credit signals.
2. **Monaural burrow sensing (`s[4]`):** `v4.0`/`v4.1` gave Food (`s[0..1]`) and Potato (`s[2..3]`) stereo left/right nostrils, leaving the Burrow (`s[4]`) as a single scalar—so the organism could not steer left/right toward a small `2×2` or `1×1` burrow while carrying.
3. **Conditioned Place Preference (CPP) camping:** Rewarding drops inside the burrow caused the organism to linger empty-handed inside the burrow (`~57%` of ticks in early probes) instead of leaving to retrieve the next object.

**`Demo 04.2` fixes all three** using primary-school skill isolation + an Option B stereo burrow port—without adding a single line to the brain.

---

## 2. Core Training Principles

| Principle | Source Tradition | How `04.2` Implements It |
| :--- | :--- | :--- |
| **Isolation of Difficulty** | Montessori Primary School | Each grade isolates **one** new primitive (`G1` effectors → `G2` grip endurance → `G3` stereo carry → `G4` contextual drop + relay → `G5` waiting). |
| **Hold-Conditioning + Trainer Take-Away** | Force-Free Retrieve Training | In `G2` and `G3`, the trainer removes the object and pays `+0.36` the instant the criterion is met—removing the "hot potato" cooling trick and preventing premature drop habits. |
| **Errorless Backward Chaining** | Operant Shaping | `G4` introduces dropping inside a huge `500×400` burrow first (`L0`), then steps outside (`L1–L3`), then removes training wheels (`L4–L6`). |
| **Precision Teaching & Knee-Stop** | Ogden Lindsley / Paper 13 | Every lesson requires `≥ 75%` rolling mastery (`window = 8`, `min = 4`) with `15%` easy curveballs and `10%` stretch zingers. `G3` knee-stops at `2×2` (using `1×1` as zingers) to prevent over-grinding before `G4`. |
| **LIMA 0-Pain Invariant** | Least Intrusive, Minimally Aversive | `Observation.pain` is strictly `0.0` for premature drops, timeouts, and closed Marshmallow Gates—reserved exclusively for outer arena walls. |

---

## 3. Option B Sensory Port (`K = 7`, Unmodified `MVP-Full v1.1`)

Untouched `MVP-Full v1.1` computes bilateral stereo contrasts on the **first 12 lexicographic `(i < j)` sensor pairs**. At `K = 7`, pair `(0, 1)` is pair `#1` and pair `(2, 3)` is pair `#12` (whereas at `K = 8`, `(2, 3)` would fall outside the 12-pair cap). All 21 pairwise value-critic conjunctions (`s_i · s_j`) fit inside the 24-pair critic cap (`21 ≤ 24`).

`v4.2` packs **two stereo compasses + two distinct snout touches + jaw load** into `K = 7`:

| Channel | Index | Physical Meaning (World-Side Only) | Key `MVP-Full v1.1` Pairs Used |
| :--- | :---: | :--- | :--- |
| **Item Stereo (L, R)** | `s[0], s[1]` | Unified unheld-item odor (amber food OR violet carry object); drops to `0.0` once held | Stereo pair `(0, 1)` → bilateral chemotaxis |
| **Zone Stereo (L, R)** | `s[2], s[3]` | Nearest-interior-point **Burrow / Waypoint doorway** stereo odor; `(1.0, 1.0)` when inside | Stereo pair `(2, 3)` → bilateral steering while carrying |
| **Food Touch** | `s[4]` | `1.0` within `interact_radius` (`28 px`) of unheld edible Food, else `0.0` | Drives `u_eat > +0.35` |
| **Object Touch** | `s[5]` | `1.0` within `interact_radius` (`28 px`) of unheld Carry Object, else `0.0` | Drives `u_grip > +0.35` |
| **Jaw Load** | `s[6]` | `1.0` while carrying an object (`0.70×` speed scalar in world physics), else `0.0` | Conjunctive critic pairs `(2, 6)`, `(3, 6)` encode *"inside burrow while carrying"* |

### Nearest-Interior-Point Doorway Stereo Formula (`s[2..3]`)
When `zone_active` is true and the organism is **outside** the zone `[zone_x, zone_x + zone_w] × [zone_y, zone_y + zone_h]`:
```text
inset_x = min(24.0, zone_w * 0.5)
inset_y = min(24.0, zone_h * 0.5)
tx      = clamp(agent.x, zone_x + inset_x, zone_x + zone_w - inset_x)
ty      = clamp(agent.y, zone_y + inset_y, zone_y + zone_h - inset_y)
zone_L  = min(0.92, exp(-hypot(nose_L.x - tx, nose_L.y - ty) / 195.0))
zone_R  = min(0.92, exp(-hypot(nose_R.x - tx, nose_R.y - ty) / 195.0))
```
When the organism crosses **inside** the zone: `zone_L = 1.0`, `zone_R = 1.0`.
- For **large zones**, `(tx, ty)` tracks `24 px` inside the nearest wall—creating a sharp stereo doorway vector rather than a flat washed-out edge.
- For **`1×1` zones (`60×60`)**, `(tx, ty)` collapses smoothly to the burrow center.
- The `0.92 → 1.00` step gives a clean, unmistakable *crossed-the-threshold* cue for `G4` contextual release.

---

## 4. The Five Grades (`G1 → G5`)

All five grades are reorderable, toggleable, and support configurable post-grade rest delays (`0 s → 2.0 d`) in the Sequencer UI or via `ManipulationLabConfig(schedule=...)`.

### Grade 1 (`g1`) — Eat vs. Grab (`6` Lessons, `L0..L5`)
- **Primitive isolated:** Bilateral item chemotaxis (`s[0..1]`) + effector routing (`s[4] → u_eat` vs. `s[5] → u_grip`).
- **Mechanics:** Knee-stopped distance ramp (`30 → 318 px`). `L0–L1` present anchored edible Food (`+0.36`, cannot be lifted); `L2–L5` alternate Food and Carry Object (`+0.30` grab snack + immediate Trainer Take-Away; `u_eat` does nothing on Carry Objects).

### Grade 2 (`g2`) — Hold Still / Pure Grip Endurance (`5` Lessons, `L0..L4`)
- **Primitive isolated:** Continuous grip inhibition (suppressing accidental `u_grip < -0.35` drops across multi-second windows).
- **Mechanics:** No burrow, no hot-potato heat cooling. One carry object spawns `38–105 px` away. Once grabbed, a continuous hold timer counts up; premature dropping emits `0.0` pain and resets `hold_time = 0.0`. Reaching the target hold triggers **Trainer Take-Away (`+0.36`)**.

| Lesson | Target Hold | Stage Label | Zinger Stretch |
| :---: | :---: | :--- | :--- |
| `L0` | `0.35 s` | Quick Hold | — |
| `L1` | `0.85 s` | Short Hold | `1.60 s` |
| `L2` | `1.60 s` | Steady Hold | `2.70 s` |
| `L3` | `2.70 s` | Long Hold | `4.00 s` |
| `L4` | `4.00 s` | Fluent Hold | `4.80 s` |

### Grade 3 (`g3`) — Carry to Waypoint (`4` Lessons, `L0..L3` + `1×1` Zingers)
- **Primitive isolated:** Steering along stereo Waypoint scent (`s[2..3]`) while maintaining grip (`s[6] = 1.0`).
- **Mechanics:** Waypoint anchored in top-right corner; carry object spawns outside at `edge_d`. Every `G3` trial applies a **Clean Start-Line Reset** placing the organism `30–50 px` from the object outside the waypoint (preventing empty-burrow CPP camping). Crossing into the waypoint while carrying triggers **Trainer Take-Away (`+0.36`)**—no drop required yet.

| Lesson | Waypoint Size | Arena % | Outside `edge_d` | Stage Label |
| :---: | :---: | :---: | :---: | :--- |
| `L0` | `380 × 340` | `51.3%` | `+18 px` | Wide Waypoint |
| `L1` | `260 × 240` | `24.8%` | `+40 px` | Medium Waypoint |
| `L2` | `180 × 180` | `12.9%` | `+66 px` | Compact Waypoint |
| `L3` | `120 × 120` (`2×2`) | `5.7%` | `+96 px` | 2×2 Waypoint *(10% zingers test `60×60` `1×1` at `+124 px`)* |

### Grade 4 (`g4`) — Drop at Burrow & 2-Object Relay (`7` Lessons, `L0..L6`)
- **Primitive isolated:** Contextual release (`s[2..3] = (1, 1) ∧ s[6] = 1 → u_grip < -0.35`), fading out Start-Line Reset, and autonomous multi-trip caching relays.
- **Mechanics:** **ZERO hold snacks** and **no Trainer Take-Away**—only an intentional drop (`u_grip < -0.35`) inside the burrow pays calories. Dropping outside gives `0.0` reward and `0.0` pain. On `L5–L6` (**2-Object Relay**), the 1st burrow drop pays a bridge meal (`+0.16`) and immediately spawns a 2nd object outside **without moving the organism**, requiring autonomous burrow exit, retrieval, and a 2nd drop (`+0.36`) to pass the trial!

| Lesson | Burrow Size | Arena % | `edge_d` | Start-Line Reset | Relay Count | Stage Label |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `L0` | `500 × 400` | `79.4%` | `-60 px` *(inside)* | ON *(inside)* | `1` | Inside Drop |
| `L1` | `360 × 320` | `45.7%` | `+18 px` | ON *(outside)* | `1` | Just Outside |
| `L2` | `240 × 220` | `21.0%` | `+42 px` | ON *(outside)* | `1` | Medium Carry |
| `L3` | `160 × 160` | `10.2%` | `+68 px` | ON *(outside)* | `1` | Small Carry |
| `L4` | `120 × 120` (`2×2`) | `5.7%` | `+96 px` | **OFF** | `1` | 2×2 Free-Drop |
| `L5` | `120 × 120` (`2×2`) | `5.7%` | `+96 px` | **OFF** | **`2`** | 2×2 Relay (2×) |
| `L6` | `60 × 60` (`1×1`) | `1.4%` | `+120 px` | **OFF** | **`2`** | 1×1 Relay (2×) |

### Grade 5 (`g5`) — The Marshmallow Gate (`6` Lessons, `L0..L5`)
- **Primitive isolated:** Voluntary delayed gratification under physiological hunger/satiety modulation.
- **Mechanics:** Randomized 50/50 Left/Right forced-choice Y-arena: `1×` immediate ungated food vs. `2×` (`L0–L3`) or `3×` (`L4–L5`) clustered food behind a transparent **non-painful (`pain = 0.0`) timed gate** (`0.0 s → 1.5 s → 3.5 s → 6.5 s → 11.0 s → 16.0 s`). Eating one side immediately vanishes the other.

---

## 5. What Failed During Design (Anti-CPP & Shaping Gotchas)

Record of empirical failures discovered while probing `04.2`, kept here so future curricula do not repeat them:

1. **DO NOT add an empty-handed "Walk to Waypoint" warmup:** Rewarding the organism for entering a waypoint *without* holding an object graduated in `< 1` day, then caused catastrophic **Conditioned Place Preference (CPP)** starvation in `G3 L0`—the organism immediately sprinted empty-handed into the waypoint and camped there forever.
2. **DO NOT leave the organism inside the burrow during early carry acquisition:** Without Start-Line Reset in `G3`, `57.2%` of all ticks were spent camping empty-handed inside the burrow after delivery. Clean Start-Line Reset during `G3` and `G4 L0–L3` eliminated empty-burrow camping completely, while fading reset OFF at `G4 L4–L6` forces real autonomous exit once carrying and dropping are fluent.
3. **DO NOT use weak `0.55×` edge-distance stereo for big rectangles:** Along straight walls of a large burrow, edge distance produces almost zero left/right nostril contrast (`|s[2] - s[3]| ≈ 0.03`). Full-strength nearest-interior-point doorway stereo (`min(0.92, exp(-d/195))` → `1.0, 1.0`) gives crisp stereo steering at every burrow scale from `500×400` down to `60×60`.
4. **Knee-stop `G3` at `2×2` (use `1×1` as zingers):** Forcing `G3` to grind `1×1` before introducing release (`G4`) burned days without teaching drop; knee-stopping `G3` at `2×2` lets organisms transfer rapidly into `G4` contextual drop and `2×2`/`1×1` free-drop.

---

## 6. Empirical Results (`45` Simulated Days, 6 Seeds, Unmodified `MVP-Full v1.1`)

Evaluated across seeds `101..606` (`45.0` simulated days = `405,000` ticks/seed) via `python3 tests/bench_manipulation_lab.py --days 45`:

| Configuration | `G1` / `G2` / `G3` Grad | Mean Max Hold | Waypoint Carries | Zero-Snack Outside Drops | `2×2` Unassisted Drops | `G5` Marshmallow |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. `v4.2` Full 5-Grade (`G1 → G5`)** | **`6/6` · `6/6` · `5/6`** | **`20.3 s`** *(up to `26.9 s`)* | **`36.3`** | **`17.3`** *(5/6 reach `G4L3–L4`)* | **`5.3`** *(up to `16`)* | queued behind `G4` |
| **2. `v4.2` Manipulation (`G2 → G3 → G4`)** | — · **`6/6`** · **`5/6`** | **`19.8 s`** *(up to `26.0 s`)* | **`31.5`** | **`20.2`** *(**`5/6`** reach `G4L4`!)* | **`5.2`** *(up to `14`)* | — |
| **3. `v4.2` Solo `G5` (Marshmallow Gate)** | — | — | — | — | — | **`6/6`** *(D10–32, **`67.6%`**)* |
| **4. `v4.1` Solo `C2` (Legacy Scalar Burrow)** | `C2`: `0/6` | — | — | `0.2` *(in/out total `50.5`)* | `0.2` *(max `1`)* | — |
| **5. `v4.0` Solo `C2` (Legacy 85% Outside)** | `C2`: `0/6` | — | — | `0.0` *(out total `47.2`)* | `0.0` | — |

### Key Takeaways & Honest Open Frontier
1. **Pure Hold Solved (`6/6`, 100%):** Removing the hot-potato trick and isolating continuous grip inhibition (`G2` + Trainer Take-Away) yielded **`100%` graduation across all 12 `v4.2` manipulation runs** in `2–17` days, with unassisted holds averaging **`~20 s`** (up to `26.9 s`).
2. **Stereo Waypoint Carrying Solved (`5/6` graduate `2×2`, `6/6` reach `2×2`):** Option B doorway stereo (`s[2..3]`) + Clean Start-Line Reset eliminated empty-burrow CPP camping and produced **`31–36` mean stereo carries** through `2×2` (`120×120`).
3. **100× Jump in Zero-Snack Contextual Burrow Dropping:** Transferring from `G2→G3` into `G4` boosted zero-snack outside burrow deliveries from **`0.0` (`v4.0`) / `0.2` (`v4.1`)** to **`17.3` (Full Track) and `20.2` (Manipulation Track)** — with **`5/6` Manipulation Track seeds** and **`3/6` Full Track seeds** reaching **`G4L4` (`2×2` Free-Drop with Start-Line Reset OFF and ZERO hold snacks)**, performing up to **`16` unassisted `2×2` burrow drops** while staying metabolically healthy (`E_s = 0.73–1.00` across all Full-Track seeds).
4. **Marshmallow Gate Improved (`6/6` in Days `10–32`):** Under Option B sensors, `Solo G5` rose from `5/6` (Days `20–42` in `v4.1`) to **`6/6` (100%)** choosing the delayed `2×/3×` side **`67.6%`** (`67.9%` sated vs. `59.3%` hungry).
5. **Remaining Open Frontier (`G4L4 → L5/L6` Autonomous Multi-Trip Relay):** While organisms now reliably execute unassisted `2×2` drops with zero snacks and no reset (`G4L4`), `0/6` graduate `G4L4 → L5/L6` (2-object relay) within 45 days. Once Start-Line Reset turns OFF, mild post-reward burrow linger after `+0.36` slows voluntary exit to fetch the next `96 px`-distant object within the trial timer—cleanly isolating **post-delivery exit / round-trip task switching** as the next open training challenge (still without touching `organism/`).

---

## 7. Quick Reference: Running, Testing & Custom Schedules

```bash
# Verify v4.2 + v4.1 + v4.0 invariants & Python <-> JS parity (< 1e-9)
python3 tests/verify_demo04.py

# Static + runtime zero-cheat black-box audit (0 organism / world leaks)
python3 tests/verify_blackbox_leak.py

# 6-seed 45-day benchmark comparing v4.2 vs legacy v4.1 / v4.0
python3 tests/bench_manipulation_lab.py --days 45
```

Custom Python schedule example (e.g., running Manipulation Track `G2 → G3 → G4` with a `0.5 d` consolidation rest between `G3` and `G4`):
```python
from worlds.manipulation_lab.python import ManipulationLabConfig, ManipulationLabWorld

world = ManipulationLabWorld(
    ManipulationLabConfig(
        seed=101,
        lab_version="4.2",
        schedule=(
            {"id": "g1", "enabled": False, "delay_after_sec": 0.0},
            {"id": "g2", "enabled": True,  "delay_after_sec": 0.0},
            {"id": "g3", "enabled": True,  "delay_after_sec": 75.0},
            {"id": "g4", "enabled": True,  "delay_after_sec": 0.0},
            {"id": "g5", "enabled": False, "delay_after_sec": 0.0},
        ),
    )
)
```

Legacy revisions (`lab_version="4.1"` and `"4.0"`) remain preserved in-place for direct A/B comparisons in both Python/JS and the live browser UI (`demos/manipulation-lab/`).
