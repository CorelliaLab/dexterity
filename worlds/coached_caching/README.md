# World 03: Coached Caching & Accelerated Seasonal Ecology (Paper 13)

An iteration of [World 02](../foraging_cache/README.md) implementing the world-side coaching curriculum derived in [Paper 13 (`Coaching_Curricula_for_Autopoietic_Constructs.md`)](../../paper/Coaching_Curricula_for_Autopoietic_Constructs.md) strictly behind the zero-cheat [`BlackBoxAgent`](../../organism/INTERFACE.md) contract (`PortConfig(M=4, K=7, P=4)`).

---

## Core Design Principles (Paper 13)

1. **Taxonomy:** `Coaching → Curriculum → Classes (1–3) → Lessons (L0..L_{N-1}) → Phase 4 Free-Living Seasons`.
2. **Knee-Stopped Logarithmic Progression (`coached_knee`, default):**
   - Exact Kneedle maximum-curvature knee of $y(\tilde{x}) = \frac{\ln(1 + 8\tilde{x})}{\ln 9}$ sits at $\tilde{x}^* = \frac{1}{\ln 9} - \frac{1}{8} \approx 0.330$ ($y^* \approx 0.589$).
   - Each Class exits slightly past the knee at $\tilde{x}_{\text{stop}} = 0.48$ ($y_{\text{stop}} \approx 0.719$) inside Careau's *Abundance/Performance* energy regime and Wilson's *85% Rule* (`75%` calibrated mastery gate), retaining `15%` easy curveballs and `10%` stretch zingers (Bjork's desirable difficulties).
   - Selectable **Paper 13 §5.1 Ablation Arms** built directly into the world config, CLI benchmark, and browser UI:
     - **Arm D (`v1.1` + `coached_knee`, default):** Embodiment-agnostic `MVP-Full v1.1` opt-in (`version="1.1"`) + knee-stopped 3-Class coaching.
     - **Arm C (`v1.1` + `coached_asymptote`):** Same 3 Classes pushed all the way to the flat asymptote ($y = 1.0$).
     - **Arm A (`v1.1` + `wild_baseline`):** Immediate Phase 4 accelerated seasons with zero coaching.
     - **Arm B (`v1.0` frozen + `coached_knee`):** Frozen `MVP-Full v1.0` default core + knee-stopped coaching (tests Paper 13 §5.1's `v1.0` architectural ceiling).
3. **Humane Hierarchy (LIMA):**
   - `Observation.pain` is reserved **exclusively** for authentic physical wall collisions (LIMA Level 6 is never used as a coaching signal).
   - Class 1 relies on Level 2 *Antecedent Arrangement* (Anchored Feed Tube) + Level 5 *Extinction* (premature grabbing is harmlessly inert).
   - Class 2 relies on Level 3–4 *Positive & Differential Reinforcement* (physical caloric bridging treats) + gentle Level 5 brief `2.5 s` non-painful spawn time-out on open-floor drops.

---

## Four-Phase Progression

| Phase | Competency | World Physics & Antecedents | Bridging / Reinforcement |
| :--- | :--- | :--- | :--- |
| **Class 1: Feeding** (`L0..L5`) | Olfactory navigation + explicit `u_eat` | **Anchored Feed Tube** (cannot be lifted or scent-masked; cache pad closed so zone sensors stay `0.0`) | Natural `0.36` eating energy only; knee-stopped distance curve `30 → 318 px` (`430 px` asymptote) |
| **Class 2: Caching Mechanics** (`L0..L5`) | `Grab → Carry (0.7×) → Drop in Cache → 2× Harvest` | Movable food; permanent burrow expands in place `1×1 (L0–L1) → 2×2 (L2–L5)`; smooth burrow-edge distance `20 → 164 px` (`220 px` asymptote); maturation ramps `15 s → 150 s (1.0 d)`; `L0–L4` sealed-pod antecedent unlocked to raw cheese + `0.5 d` scavenger by `L5` | Pickup crumb (`0.06 → 0.03 → 0.00`) + deposit bridge treat (`0.22`, schedule-thinned `100% → 100% → 75% → 50% → 25% → 0%`) |
| **Class 3: Eat vs. Store** (`L0..L4`) | Abundance-burst surplus caching + mild gaps | Full `2×2` cache, `0.5 d` unseen-scavenger decay, `1.0 d` maturation, alternating 2–3 food bursts + mild gaps (`12 → 82 s`) | **Strictly zero coaching treats** (`100%` natural `0.36` raw vs. `0.72` matured `2×`) |
| **Phase 4: Accelerated Wild Seasons** | Multi-cycle transfer across repeating Summer & Winter | Alternating **`2.5 d` Summer** (frequent wild spawns, `0.5 d` scavenger) ↔ **`2.5 d` Winter** (zero wild spawns; matured `2×` cache + `E_s` reserves sustain survival) | **Strictly zero coach** — pure free-living evaluation |

---

## Verification & Benchmarking

```bash
python3 tests/verify_demo03.py         # Paper 13 invariants + Python <-> JS parity (< 1e-9, all 4 arms)
python3 tests/verify_blackbox_leak.py  # Static + runtime anti-cheat audit (0 leaks)
python3 tests/bench_coached_caching.py # 6-seed Paper 13 §5.1 4-arm ablation benchmark
```

### Empirical 4-Arm Benchmark (`60 sim days`, seeds `101..606`)

| Paper 13 §5.1 Arm | Class 1 Grad | Max Lesson Reached | Mean Honest Deposits | Mean Matured (`2×`) | Mean `2×` Eaten | Mean Final `E_s` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Arm D · `v1.1` + Coached Knee-Stop** | **`6/6`** *(D2–D7)* | **`P2L3`** *(5/6 ≥ L2)* | **`30.0`** *(37.5× Wild)* | `0.8` | `0.5` | `0.57` |
| **Arm C · `v1.1` + Coached Full Asymptote** | **`6/6`** *(D2–D4)* | `P2L2` *(4/6 at L1)* | **`29.3`** | **`3.7`** | **`2.5`** *(6/6 seeds)* | `0.70` |
| **Arm A · `v1.1` + Wild Seasons Only** | `N/A` *(Wild)* | `P4` *(2/6 starve)* | `0.8` *(4/6 = 0)* | `0.0` | `0.0` | `0.57` |
| **Arm B · `v1.0` Frozen + Coached Knee-Stop** | `0/6` | `P1L3` *(ceiling)* | `0.0` | `0.0` | `0.0` | `0.60` |

> **Candid Audit:** The 4-arm ablation empirically confirms **(1)** `v1.0`'s multi-effector ceiling (`Arm B: 0/6` Class 1 graduation), **(2)** the failure of uncoached wild seasons to spark caching (`Arm A: 0.8` accidental deposits, `0.0` matured), and **(3)** a `37.5×` caching surge under Paper 13 coaching (`Arm D/C: ~30` honest deposits, `6/6` Class 1 graduation in Days 2–7). Carrying past `~75 px` (`P2L2–L3`) without premature release across multiple `B4` dwell steps remains the next open architectural frontier (**persistent sub-goal / option latches**).

