# World 04: Manipulation & Delayed-Gratification Lab (`Demo 04.3`)

A modular, reorderable coaching workbench built strictly behind the zero-cheat [`BlackBoxAgent`](../../organism/INTERFACE.md) interface (`PortConfig(M=4, K=7, P=4)`) without modifying the `MVP-Full v1.1` organism core.

> **Curriculum Reference Guides:** For the master engineering specification (including `Demo 04.3` `G4.5` & `G5R` ladders and Experiments A–F), see **[`CURRICULUM.md`](../../CURRICULUM.md)**. For the original `04.2` design notes, see **[`CURRICULUM_04_2.md`](./CURRICULUM_04_2.md)**; for the external behavioral consultation that motivated `04.3`, see **[Consultation 01 (GPT-6.3 Astra)](../../paper/Consultation_01_GPT63_Astra_Caching_Curriculum.md)**.

---

## Versioning & Revision Log (`Demo 04.Y`)

Major Demo numbers (`01, 02, 03, 04...`) mark distinct experimental worlds/paradigms; minor revisions (`04.0, 04.1, 04.2, 04.3...`) live in-place behind a selectable `lab_version` parameter (`"4.3"` default; `"4.2"`, `"4.1"`, and `"4.0"` preserved bit-for-bit) so every iteration can be A/B-compared cleanly without duplicating demo folders.

- **`v4.3` (Current Default — Return Journey `G4.5` & Multi-Axis Relaxed `2×` Relay `G5R`, Astra Consultation):**
  - **Root-Cause Diagnosis (Experiments A–F on frozen `v4.2`-trained `MVP-Full v1.1` agents):** Controlled probes revealed that `v4.2`'s `0/6` relay stall was **not** a working-memory deficit (control `Experiment F`, starting empty inside the burrow *without* a prior delivery, lingered *longer* at `4.6–5.7 s` than natural post-delivery exits). Instead, `G3` + `G4` Start-Line Reset depressed `w_val[item(0,1)]` (`0.01–0.04`) below `w_val[burrow(2,3)]` (`0.10–0.14`), and jumping directly to `+96 px` compounded `0.75²` failures. Relaxing outside distance to `+24 px` (`Exp D`) jumped delivery throughput **`2.9×`** (`1.90 deliv/d`, `9.2` relays); paying the drop reward outside (`Exp B`) restored `w_val[item]` **`2.5×`** (`0.05`) and cut empty burrow occupancy from `26.7% → 19.1%`.
  - **7 Isolated Grades (`g1, g2, g3, g4, g45, g5r, g6`):**
    - **`g1` Eat vs. Grab (`6` lessons):** Item stereo (`s[0..1]`) + Food touch (`s[4] → u_eat`) vs. Object touch (`s[5] → u_grip`).
    - **`g2` Hold Still (`5` lessons):** Pure grip endurance (`0.35 s → 4.00 s`) with **Trainer Take-Away** (`+0.36`, zero hot-potato cooling).
    - **`g3` Carry to Waypoint (`4` lessons + `1×1` zingers):** Stereo Waypoint carrying (`s[2..3]`) knee-stopped at `2×2` (`120×120`) with **Trainer Take-Away** + **Clean Start-Line Reset**.
    - **`g4` Drop at Burrow (`5` single-trip lessons):** Splits out multi-trip relays so `G4` cleanly isolates contextual release (`500×400` inside → `360×320` → `240×220` → `160×160` → `120×120` `2×2` @ `+84 px`, clean reset ON, zero hold snacks).
    - **`g45` Return Journey (`6` lessons on `2×2` burrow):** Directly teaches post-drop disengagement and rebalances `w_val[item] ≈ w_val[burrow]` via `B5`'s `24 s` reverse SWR:
      - `4.5A` (`L0–L1`, Leave Nest): Start empty-handed inside `2×2` burrow; anchored edible food (`+0.36`) at `+26 px / +62 px` outside.
      - `4.5B` (`L2–L3`, Drop → Outside Food): Carry object into `2×2` burrow; **dropping pays `0.0` inside** and spawns `+0.36` anchored food outside (`+26 / +38 px`) with zero mouse reset — chaining *carry → drop → exit → eat*.
      - `4.5C` (`L4–L5`, Fading Bridge Relay): 1st drop inside `2×2` pays `0.0` and spawns the **2nd carry object outside** plus a fading bridge snack (`100% @ +0.20 → 50% @ +0.16`); delivering & dropping the 2nd object pays `+0.36`.
    - **`g5r` Relaxed 2-Object Relay (`5` lessons, zero reset, zero outside food):** Multi-axis relaxation prevents `0.75²` compounding — `L0` `160×160 @ +24 px` → `L1` `2×2 @ +28 px` → `L2` `2×2 @ +56 px` → `L3` `2×2 @ +88 px` → `L4` `1×1 @ +108 px` (`+0.16` on drop 1, 2nd carry object spawns outside with zero mouse reset, `+0.36` on drop 2).
    - **`g6` The Marshmallow Gate (`6` lessons):** Forced-choice delayed gratification (`1×` now vs. `2×/3×` behind a `0 → 16 s` transparent non-painful gate).
- **`v4.2` (Preserved):** 5-Grade Primary-School Decomposition (`g1..g5`, Option B Stereo Burrow port) where `G4 L4–L6` jumped directly from Start-Line Reset OFF to `+96 px` relays without `G4.5`.
- **`v4.1` (Preserved):** 3-class lab (`c1..c3`) with Class 2 4-phase errorless backward chaining (`100%` full-world burrow → inner rim → outside large → `1×1`).
- **`v4.0` (Preserved):** Original 3-class lab (`c1..c3`) starting Class 2 outside an `85%` (`510×420`) burrow with cooling hot-potato milestones.

---

## Anonymous Sensory Port (`M=4, K=7, P=4`)

| Vector | Index | `v4.3 / v4.2` (Option B Stereo Burrow — Default) | `v4.1 / v4.0` (Legacy 3-Scent Port) |
| :--- | :---: | :--- | :--- |
| **`actuators` (`M=4`)** | `0, 1` | Left & right differential wheels (`0.70×` carry speed scalar) | Identical |
| | `2` | Oral grip (`> +0.35` grab, `< -0.35` drop) | Identical |
| | `3` | Oral eat (`> +0.35` eat edible food) | Identical |
| **`sensors` (`K=7`)** | `0, 1` | **Unheld Item** stereo odor (Left, Right) — pair `(0,1)` | **Edible Food** stereo odor (Left, Right) |
| | `2, 3` | **Burrow / Waypoint doorway** stereo odor (`≤ 0.92` → `1.0, 1.0`) — pair `(2,3)` | **Hot Potato** stereo odor (Left, Right) |
| | `4` | **Edible-Food** snout contact (`1.0` within `28 px`) | **Burrow** scalar odor (`0.55 · exp(-d/195)` → `1.0`) |
| | `5` | **Carry-Object** snout contact (`1.0` within `28 px`) | **Jaw load** (`1.0` carrying, `0.0` empty) |
| | `6` | **Jaw load** (`1.0` carrying, `0.0` empty) — pairs `(2,6),(3,6)` | **Generic** snout contact (`1.0` near any item) |
| **`proprio` (`P=4`)** | `0..3` | `[v_fwd / max_speed, omega / max_turn, jaw_grip_pos, bite_jaw_pos]` | Identical |

**LIMA Ethical Invariant:** `Observation.pain` is strictly `0.0` for all coaching timeouts, premature drops, and Marshmallow Gate contact — reserved solely for outer arena walls.

---

## Verification & Multi-Seed Benchmark

```bash
python3 tests/verify_demo04.py                         # v4.3/v4.2/v4.1/v4.0 invariants & Python <-> JS parity (< 1e-9)
python3 tests/verify_blackbox_leak.py                  # Zero-cheat static + runtime audit (0 organism/world leaks)
python3 tests/bench_manipulation_lab.py --days 75 --presets 1 2 4  # 6-seed v4.3 vs v4.2 75-day A/B benchmark
```

### Empirical Results (`75.0` sim days, seeds `101..606`, Unmodified `MVP-Full v1.1`)

| Configuration (`75.0 d` unless noted) | `G4` Grad | `G4.5` Grad | Mean `2×2` Drops | `G4.5C` Bridge Relays | `G5R` Pure `2×` Relays *(0 Reset, 0 Out-Food)* | Mean Final `E_s` *(Starved)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. `v4.3` Full 7-Grade (`G1 → G6`)** | **`4/6`** *(+1 `G4L4`)* | **`2/6`** *(D60, D71)* | **`42.5`** *(max `84`)* | **`56`** *(`4/6` seeds)* | **`18`** *(`10` at `2×2`, up to `G5R L3` @ `+88 px`)* | **`0.84`** *(`0/6`)* |
| **2. `v4.3` Manipulation & Relay (`G2 → G5R`)** | **`6/6` (100%)** | **`4/6`** *(D48–D62)* | **`58.2`** *(max `78`)* | **`75`** *(`5/6` seeds)* | **`56`** *(`38` at `2×2`, `4/6` seeds, up to `G5R L3`)* | **`0.86`** *(`0/6`)* |
| **3. `v4.3` Solo `G6` Marshmallow *(45 d)*** | — | — | — | — | **`6/6` `G6` grad** *(D10–32, **`67.6%`** delayed: `67.9%` sat / `59.3%` hun)* | **`1.00`** *(`0/6`)* |
| **4. `v4.2` Full 5-Grade Control *(No `G4.5`)*** | `0/6` *(4 `G4L4`, 1 `G4L5`)* | — | `16.8` *(max `33`)* | — | `0` *(no seed graduated `G4L5`)* | `0.43` *(**`2/6` starved**)* |
| **5–6. `v4.1 / v4.0` Solo `C2` *(45 d Control)*** | `C2`: `0/6` | — | `0.2` / `0.0` | — | `0` | — |

**Summary:** Adding **Grade 4.5 (Return Journey)** and **Grade 5R (Relaxed `2×` Relay)** — with **zero edits to `organism/`** — increased `2×2` zero-snack burrow deliveries **`2.5×–3.5×`** over the identical 75-day `v4.2` control (`42.5` and `58.2` vs. `16.8`), eliminated late-stage `G4` starvation (`0/6` vs. `2/6`), and unlocked **genuine zero-reset, zero-outside-food continuous 2-object relays** (`56` pure `2×` relays across `4/6` Manipulation & Relay seeds, `18` across `2/6` Full 7-Grade seeds, climbing up to `G5R L3` `2×2 @ +88 px`). The next frontier (`G5R L3 → L4` `1×1` at `+108 px` and long-range ecological caching without trainer snacks) is tracked in [`CURRICULUM.md`](../../CURRICULUM.md) and [`FUTURE_MEMORY_NOTES.md`](../../architecture/FUTURE_MEMORY_NOTES.md).
