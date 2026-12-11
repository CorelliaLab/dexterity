# World 04: Manipulation & Delayed-Gratification Lab (`Demo 04`)

A modular, reorderable 3-class coaching workbench built strictly behind the zero-cheat [`BlackBoxAgent`](../../organism/INTERFACE.md) interface (`PortConfig(M=4, K=7, P=4)`) without modifying the `MVP-Full` organism core.

Designed to isolate and master **locomotion + two distinct manipulation tasks** and **delayed gratification** as clean building blocks before combining them into full seasonal famine hoarding.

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
| **`c2` · Cooling Hot Potato & Shrinking Burrow** (`L0..L6`) | Sustained carry + targeted drop | **Spatial Prompt Fading (Errorless Shaping):** Burrow starts covering **`~85%`** of the arena (`510×420`) and shrinks monotonically across 7 lessons down to **`1×1` (`60×60`)**. Holding the hot potato pays one crisp hold-duration milestone (`0.3 s → 2.3 s`, fading from `0.14 → 0.00` by `2×2`) before cooling (`4.5 s`); dropping inside the burrow pays a full **`0.36` meal**. |
| **`c3` · The Marshmallow Gate** (`L0..L5`) | Voluntary delayed gratification | Forced-choice Y-arena (Left/Right randomized 50/50): **`1×` ungated immediate food** vs. **`2×` (`L0–L3`) / `3×` (`L4–L5`) clustered foods** behind a transparent **non-painful (`pain = 0`) timed gate** (`0.0 s → 1.5 s → 3.5 s → 6.5 s → 11.0 s → 16.0 s`). Eating one side immediately removes the other. |

**LIMA Ethical Invariant:** `Observation.pain` is strictly `0.0` for all coaching timeouts, open-floor drops, and Marshmallow Gate contact — reserved solely for outer arena walls.

---

## Verification & Multi-Seed Benchmark

```bash
python3 tests/verify_demo04.py           # All Demo 04 invariants + Python <-> JS parity (< 1e-9)
python3 tests/verify_blackbox_leak.py    # Zero-cheat static + runtime audit
python3 tests/bench_manipulation_lab.py  # 6-seed 4-preset modular curriculum benchmark (45 sim days)
```

### Empirical Results (`45.0` sim days, seeds `101..606`, Unmodified `MVP-Full v1.1`)

| Sequencer Preset | `C1` Grad | `C2` Grad | `C3` Grad | Mean `C2` Burrow Deliveries | `C3` Delayed Choice (`2×/3×` vs. `1×`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Default Ascending (`C1 → C2 → C3`, `0 s`)** | **`6 / 6`** *(Days 1–10)* | `0 / 6` *(reaches `L2–L4`)* | `0 / 6` *(blocked on `C2`)* | `35.7` *(0 no-snack)* | `n/a` |
| **2. Solo Class 2 (Shrinking Burrow only)** | `—` | `0 / 6` *(reaches `L3–L4`)* | `—` | **`47.2`** *(0 no-snack)* | `—` |
| **3. Solo Class 3 (Marshmallow Gate only)** | `—` | `—` | **`5 / 6`** *(Days 20–42; 6/6 at `L5`)* | `—` | **`66.7%`** *(810 trials · `67.0%` sated / `54.5%` hungry)* |
| **4. Rest-Delayed (`C1 → 1.0d → C2 → 1.0d → C3`)** | **`6 / 6`** *(Days 1–10)* | `0 / 6` *(reaches `L2–L3`)* | `0 / 6` | **`40.3`** *(+13% vs. 0s rest)* | `n/a` |

**Candid Diagnostic Summary:**
1. **Locomotion + 2 Manipulation Tasks (`C1`) Solved:** Separating edible Food (`s[0..1] → u_eat`) and non-edible Hot Potato (`s[2..3] → u_grip`) onto distinct scent channels yields **`6/6` (100%) graduation in `1–10` simulated days**.
2. **Delayed Gratification (`C3 · Marshmallow Gate`) Passed:** **`5/6` seeds graduate all 6 lessons through the `16.0 s` timed gate** (`6/6` reach `L5`), choosing the gated `2×/3×` cluster **`66.7%`** of the time (up to `74.5%` on Seed `202`). Because the transparent gate emits zero pain (`LIMA`), the stronger composite odor of `2×/3×` clustered foods pulls the organism to wait patiently rather than recoiling.
3. **Shrinking Burrow (`C2`) Ceiling Isolated at `L3–L4` (`30% → 16%` area):** Every seed cleanly learns pickup, hold-duration milestones, and burrow drop down to `200×200` (`47.2` mean Solo C2 deliveries), and adding a `1.0 d` consolidation rest after `C1` improves `C2` deliveries from `35.7 → 40.3`. Passing `L4 → L6` (`2×2 → 1×1`, zero hold snack) stalls cleanly on two isolated bottlenecks: (a) under untouched `MVP-Full`'s 12-pair bilateral cap with `K=7`, Burrow `s[4]` is monaural (no left/right burrow steering once small), and (b) `B4` slot switching every `0.4–0.8 s` triggers single-tick open-floor drops over carry distances `> 80 px`.

