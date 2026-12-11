# World 04: Manipulation & Delayed-Gratification Lab (`Demo 04.1`)

A modular, reorderable 3-class coaching workbench built strictly behind the zero-cheat [`BlackBoxAgent`](../../organism/INTERFACE.md) interface (`PortConfig(M=4, K=7, P=4)`) without modifying the `MVP-Full` organism core.

Designed to isolate and master **locomotion + two distinct manipulation tasks** and **delayed gratification** as clean building blocks before combining them into full seasonal famine hoarding.

---

## Versioning & Revision Log (`Demo 04.Y`)

Major Demo numbers (`01, 02, 03, 04...`) mark distinct experimental worlds/paradigms; minor revisions (`04.0, 04.1, 04.2...`) live in-place behind a selectable `lab_version` parameter (`"4.1"` default, `"4.0"` preserved) so every iteration can be A/B-compared cleanly without duplicating demo folders.

- **`v4.1` (Current Default):**
  - **Class 2 Errorless Backward-Chaining Ladder (9 lessons, `L0..L8`):** Starts with a **`100%` full-world burrow (`600×420`)** so the organism cannot miss and builds a pure `(Burrow ∧ JawLoad) → Drop (+0.36)` binding (`0.00` hold snack on `L0–L2`), shrinks the burrow while shifting the potato to the inner edge (`L1–L2`), moves the potato just outside while keeping the burrow large (`L3–L4`, `66% → 54%`), and finally shrinks the burrow toward `1×1` (`60×60`) while increasing outside carry distance and fading hold snacks to `0.00` (`L5–L8`).
  - **Zero-Jitter Fixed 2-Line Headers:** Permanently locks `.panel-bar` and `.curr-head` to fixed 2-row layouts with `visibility`-toggled pills so rapid grabbing/dropping at `60×` speed never shifts canvas position.
- **`v4.0` (Preserved A/B Control):** Original 7-lesson Class 2 ladder starting outside an `85%` (`510×420`) burrow (`hold_snack = 0.14 → 0.00`).

---

## Invariant Anonymous Sensory Port (`M=4, K=7, P=4`)

Every channel keeps a single consistent physical meaning across all three classes in **any** user-configured class order:

| Vector | Index | Physical Meaning (World-Side Only — Never Labeled for Organism) |
| :--- | :---: | :--- |
| **`actuators` (`M=4`)** | `0, 1` | Left & right differential wheel drives (`0.70×` speed scalar while carrying) |
| | `2` | Oral grip (`> +0.35` grab potato, `< -0.35` drop potato) |
| | `3` | Oral eat (`> +0.35` eat edible food) |
| **`sensors` (`K=7`)** | `0, 1` | **Edible Food** stereo odor (Left, Right — amber modality) |
| | `2, 3` | **Hot Potato** stereo odor (Left, Right — distinct violet modality, non-edible) |
| | `4` | **Burrow** earth/nest odor (`0.55 · exp(-d_edge / 195)` outside → `1.0` inside) |
| | `5` | **Jaw load** (`1.0` carrying potato, `0.0` empty) |
| | `6` | **Snout contact** (`1.0` within interact radius of any unheld food or potato) |
| **`proprio` (`P=4`)** | `0..3` | `[v_fwd / max_speed, omega / max_turn, jaw_grip_pos, bite_jaw_pos]` |

---

## Three Modular, Reorderable & Toggleable Classes

The world accepts any ordered schedule `[{"id": "c1"|"c2"|"c3", "enabled": bool, "delay_after_sec": float}, ...]` (default: ascending `C1 → C2 → C3` with `0 s` inter-class delay).

| Class | Skill Isolated | World Mechanics & Shaping Ladder |
| :--- | :--- | :--- |
| **`c1` · Eat vs. Grab** (`L0..L5`) | Locomotion + 2 distinct oral effectors | `L0–L1`: Anchored Feed-Tube **Food** (`u_eat` feeds `0.36`, cannot be lifted). `L2–L5`: Interleaves Food (`s[0..1] → u_eat`) and non-edible **Hot Potato** (`s[2..3] → u_grip`, `+0.30` grab snack) across a knee-stopped distance curve (`30 → 318 px`). |
| **`c2` · Cooling Hot Potato & Shrinking Burrow** (`v4.1: L0..L8`) | Burrow-drop binding + sustained carry + targeted drop | **4-Phase Errorless Backward Chaining (`v4.1`):** `L0` = **`100%` full-world burrow** (`600×420`, drop anywhere = `+0.36`, `0` hold snack); `L1–L2` = shrink (`87% → 71%`) & shift potato to inner rim (`-70 → -22 px`, `0` hold snack); `L3–L4` = cross outside (`+20 → +44 px`) while burrow stays large (`66% → 54%`, cooling hold snack `0.10 → 0.08`); `L5–L8` = shrink toward `2×2` (`5.7%`) and `1×1` (`1.4%`) while carry grows (`+72 → +162 px`) and hold snack fades to `0.00`. |
| **`c3` · The Marshmallow Gate** (`L0..L5`) | Voluntary delayed gratification | Forced-choice Y-arena (Left/Right randomized 50/50): **`1×` ungated immediate food** vs. **`2×` (`L0–L3`) / `3×` (`L4–L5`) clustered foods** behind a transparent **non-painful (`pain = 0`) timed gate** (`0.0 s → 16.0 s`). Eating one side immediately removes the other. |

**LIMA Ethical Invariant:** `Observation.pain` is strictly `0.0` for all coaching timeouts, open-floor drops, and Marshmallow Gate contact — reserved solely for outer arena walls.

---

## Verification & Multi-Seed A/B Benchmark

```bash
python3 tests/verify_demo04.py           # v4.1 & v4.0 invariants + Python <-> JS parity (< 1e-9)
python3 tests/verify_blackbox_leak.py    # Zero-cheat static + runtime audit
python3 tests/bench_manipulation_lab.py  # 6-seed v4.1 vs v4.0 modular curriculum benchmark (45 sim days)
```

### Empirical Results (`45.0` sim days, seeds `101..606`, Unmodified `MVP-Full v1.1`)

| Configuration | `C1` Grad | End `C2` Area | Mean `C2` Deliveries (`in` / `out` / `0-snk`) | `C3` Grad & Delayed Choice |
| :--- | :---: | :---: | :---: | :---: |
| **1. `v4.1` Default Ascending (`C1 → C2 → C3`, `0 s`)** | **`6 / 6`** *(D1–10)* | `30.4%` *(1/6 at `15.9%`)* | **`47.8`** (`14.0` in / `33.8` out / `0.0` 0-snk) | blocked on `C2` |
| **2. `v4.1` Solo Class 2 (`100%` Full-World → `1×1`)** | — | **`21.7%`** *(4/6 at `15.9%`)* | **`50.5`** (`16.3` in / `34.2` out / `0.2` 0-snk) | — |
| **3. `v4.0` Solo Class 2 (Legacy `85%` Outside Control)** | — | `25.3%` *(2/6 at `15.9%`)* | `47.2` (`0.0` in / `47.2` out / `0.0` 0-snk) | — |
| **4. `v4.1` Solo Class 3 (Marshmallow Gate)** | — | — | — | **`5 / 6`** *(D20–42; **`66.7%`** · `67.0%` sat / `54.5%` hun)* |
| **5. `v4.1` Rest-Delayed (`C1 → 1.0d → C2 → 1.0d → C3`)** | **`6 / 6`** *(D1–10)* | **`22.9%`** *(Seed `101` hits **`5.7%` `2×2`!**)* | **`43.8`** (`12.8` in / `31.0` out / **`1.2` 0-snk**, up to **`7`**) | blocked on `C2` |

**Candid Diagnostic Summary (`v4.1` vs `v4.0`):**
1. **Backward-Chaining Breakthrough:** Starting Class 2 inside a **`100%` full-world burrow (`v4.1`)** doubled the fraction of Solo C2 seeds reaching the `15.9%` (`200×200`) corner burrow (**`4/6` vs `2/6`** in `v4.0`), raised Default `C1→C2` deliveries by **`+34%`** (`35.7 → 47.8`, lifting Seed `404` from near-starvation `E_s = 0.02` to `70` deliveries & `E_s = 0.89`), and—paired with a `1.0 d` consolidation rest—broke into **`2×2` (`5.7%`) zero-snack outside burrow deliveries for the first time (`7` on Seed `101`, `1` on Solo C2 Seed `606`, vs `0` across all `v4.0` runs)**.
2. **Remaining Precision Ceiling (`2×2 → 1×1`):** `0/6` seeds fully graduate `L8` (`1×1`) within 45 days because the Burrow channel (`s[4]`) remains monaural under untouched `MVP-Full`'s 12-pair bilateral cap and `B4` slot switching still causes occasional single-tick open-floor drops over `> 100 px` carries.
