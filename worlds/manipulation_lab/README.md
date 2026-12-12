# World 04: Manipulation & Delayed-Gratification Lab (`Demo 04.2`)

A modular, reorderable coaching workbench built strictly behind the zero-cheat [`BlackBoxAgent`](../../organism/INTERFACE.md) interface (`PortConfig(M=4, K=7, P=4)`) without modifying the `MVP-Full v1.1` organism core.

> **Curriculum Reference Guide:** For the full grade-by-grade specification, Option B stereo sensor math, and anti-CPP design notes for `Demo 04.2`, see **[`CURRICULUM_04_2.md`](./CURRICULUM_04_2.md)**.

---

## Versioning & Revision Log (`Demo 04.Y`)

Major Demo numbers (`01, 02, 03, 04...`) mark distinct experimental worlds/paradigms; minor revisions (`04.0, 04.1, 04.2...`) live in-place behind a selectable `lab_version` parameter (`"4.2"` default; `"4.1"` and `"4.0"` preserved) so every iteration can be A/B-compared cleanly without duplicating demo folders.

- **`v4.2` (Current Default — 5-Grade Primary-School Decomposition + Option B Stereo Burrow):**
  - **5 Isolated Grades (`g1..g5`):** Decomposes manipulation into Montessori/Precision-Teaching/Force-Free Retrieve primitives:
    - **`g1` Eat vs. Grab (`6` lessons):** Item stereo chemotaxis (`s[0..1]`) + Food touch (`s[4] → u_eat`) vs. Object touch (`s[5] → u_grip`).
    - **`g2` Hold Still (`5` lessons):** Pure grip endurance (`0.35 s → 4.00 s`) with **Trainer Take-Away** (`+0.36`, zero hot-potato cooling).
    - **`g3` Carry to Waypoint (`4` lessons + `1×1` zingers):** Stereo Waypoint carrying (`s[2..3]`) knee-stopped at `2×2` (`120×120`) with **Trainer Take-Away** + **Clean Start-Line Reset** (eliminating empty-burrow CPP camping).
    - **`g4` Drop at Burrow & 2-Object Relay (`7` lessons):** Contextual burrow drop with **zero hold snacks** — `L0` Inside Drop (`500×400`) → `L1–L3` Outside + Start-Line Reset → `L4` `2×2` Free-Drop (reset OFF) → `L5–L6` `2×2` & `1×1` **2-Object Relay** (`+0.16` bridge on 1st drop, 2nd object spawns outside without resetting mouse, `+0.36` on 2nd drop).
    - **`g5` The Marshmallow Gate (`6` lessons):** Forced-choice delayed gratification (`1×` now vs. `2×/3×` behind a `0 → 16 s` transparent non-painful gate).
  - **Option B Stereo Burrow Port (`K = 7`):** Aligns with untouched `MVP-Full v1.1`'s 12-pair bilateral cap — `s[0..1]` unified unheld Item stereo, `s[2..3]` nearest-interior-point Burrow/Waypoint doorway stereo (`≤ 0.92` outside → `1.0, 1.0` inside), `s[4]` Food touch, `s[5]` Object touch, `s[6]` Jaw load.
- **`v4.1` (Preserved):** 3-class lab (`c1..c3`) with Class 2 4-phase errorless backward chaining (`100%` full-world burrow → inner rim → outside large → `1×1`) and fixed 2-line zero-jitter headers.
- **`v4.0` (Preserved):** Original 3-class lab (`c1..c3`) starting Class 2 outside an `85%` (`510×420`) burrow with cooling hot-potato milestones.

---

## Anonymous Sensory Port (`M=4, K=7, P=4`)

| Vector | Index | `v4.2` (Option B Stereo Burrow — Default) | `v4.1 / v4.0` (Legacy 3-Scent Port) |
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
python3 tests/verify_demo04.py           # v4.2 + v4.1 + v4.0 invariants & Python <-> JS parity (< 1e-9)
python3 tests/verify_blackbox_leak.py    # Zero-cheat static + runtime audit (0 organism/world leaks)
python3 tests/bench_manipulation_lab.py  # 6-seed v4.2 vs v4.1/v4.0 benchmark (45 sim days)
```

### Empirical Results (`45.0` sim days, seeds `101..606`, Unmodified `MVP-Full v1.1`)

| Configuration | `G1` / `G2` / `G3` Grad | Mean Max Hold | Waypoint Carries | Zero-Snack Outside Drops | `2×2` Free-Drops | `G5` Marshmallow |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. `v4.2` Full 5-Grade (`G1 → G5`)** | **`6/6` · `6/6` · `5/6`** | **`20.3 s`** | **`36.3`** | **`17.3`** *(5/6 reach `G4L3–L4`)* | **`5.3`** *(up to `16`)* | queued behind `G4` |
| **2. `v4.2` Manipulation (`G2 → G3 → G4`)** | — · **`6/6`** · **`5/6`** | **`19.8 s`** | **`31.5`** | **`20.2`** *(**`5/6`** reach `G4L4`)* | **`5.2`** *(up to `14`)* | — |
| **3. `v4.2` Solo `G5` (Marshmallow Gate)** | — | — | — | — | — | **`6/6`** *(D10–32, **`67.6%`**)* |
| **4. `v4.1` Solo `C2` (Legacy Scalar Burrow)** | `C2`: `0/6` | — | — | `0.2` *(total `50.5`)* | `0.2` *(max `1`)* | — |
| **5. `v4.0` Solo `C2` (Legacy 85% Outside)** | `C2`: `0/6` | — | — | `0.0` *(total `47.2`)* | `0.0` | — |

**Summary:** Isolating Pure Hold (`G2`: **`6/6`** graduate, **`~20 s`** continuous holds) + Option B Stereo Waypoint Carry (`G3`: **`5/6`** graduate `2×2`, **`6/6`** reach `2×2`) + Anti-CPP Start-Line Reset increased zero-snack outside burrow drops by **`~100×`** over `v4.1` (`20.2` vs `0.2`, vs `0.0` in `v4.0`), propelling **`5/6`** Manipulation Track seeds into **`G4L4` (`2×2` Free-Drop, reset OFF, zero hold snacks)** and lifting `Solo G5` Marshmallow graduation to **`6/6`** (Days `10–32`, `67.6%` delayed). Full 2-object relay graduation (`G4L4 → L5/L6`) remains open due to post-delivery burrow linger once Start-Line Reset fades off. See **[`CURRICULUM_04_2.md`](./CURRICULUM_04_2.md)** for full details.
