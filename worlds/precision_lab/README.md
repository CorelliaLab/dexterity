# World 05 — Primitive Precision & Motor Fluency Lab (`precision_lab`)

> **Zero-Cheat Black-Box Diagnostic Benchmark (`PortConfig(M=2, K=4, P=2)`)**  
> Tests smooth continuous motor control, geometric trajectory tracking, curvature reversal, and ethical world-side feedback regimes on embodiment-agnostic `MVP-Full` organisms (`v1.1` baseline vs. `v1.2` motor & plasticity hygiene).

---

## 1. Motivation

Our 300-day behavioral forensics autopsy (Paper 14) revealed that before tackling long-horizon multi-step caching, we need a fast, clean diagnostic arena that isolates **primitive motor fluency** (`M=2` locomotion) under controlled geometric demands and directly compares **ethical world-side feedback architectures** without changing the organism's black-box boundary.

`PrecisionLabWorld` strips away manipulation overhead (`M=4 -> M=2`, `K=7 -> K=4`, `P=4 -> P=2`) so every single tick measures:
- **Path efficiency** (`d_direct / d_traveled`)
- **Off-track stray fraction** (`%` of trial time outside the tolerance band)
- **Mean absolute track / radial error** (`px`)
- **3-second sliding straightness** (`|disp(3s)| / arc(3s)`)
- **Action-selection switching rate (`Hz`)** and **noise-flip rate (`%`)** (via read-only observer)
- **Synaptic hygiene** (`‖W_d1‖` vs. `‖W_d2‖`, max prototype drift, and chronic-slot pruning)

---

## 2. Strictly Blind Black-Box Interface (`PortConfig(M=2, K=4, P=2)`)

`PrecisionLabWorld` interacts with the organism **exclusively** through `BlackBoxAgent.step(Observation) -> Action`. It NEVER imports `MVPFullOrganism`, NEVER calls `inspect()`, and NEVER exposes geometry or coordinates to the agent.

| Wire | Dim | Index | Physical Meaning (World-Side Only — Unlabeled to Organism) |
| :--- | :---: | :---: | :--- |
| **`actuators`** | `M = 2` | `u[0], u[1]` | Left & Right differential wheel drives `[-1, 1]` |
| **`sensors`** | `K = 4` | `s[0], s[1]` | Left & Right stereo target odor (`exp(-d / 195)`) |
| | | `s[2], s[3]` | Left & Right stereo **outer arena wall proximity whiskers** (identical across all 4 feedback modes so Montessori rails cause zero rail-hugging CPP or `L4` distribution shift) |
| **`proprio`** | `P = 2` | `p[0]` | Normalized forward speed `v_fwd / max_speed` |
| | | `p[1]` | Normalized angular velocity `omega / max_turn` |
| **`absorbed_energy`** | scalar | — | Real caloric payout (`0.36` on C1 capture; `0.18` per C2/C3 checkpoint) |
| **`pain`** | scalar | — | Outer arena wall impact (`0.35`). **Strictly `0.0` on corridor rails** in `montessori`, `open`, and `limited_hold`; set to `0.35` on rail contact ONLY in the `pain_p_plus` control arm |

---

## 3. Three Progressive Geometric Classes (`C1 → C2 → C3`)

Each class uses a 5-lesson fading ladder (`L0 → L3` coached, **`L4` Open Transfer** with zero rails!) with a rolling 8-trial window (`≥ 75%` pass rate, minimum `6` trials to promote).

| Class | Geometry | Goal & Payout | L0 → L4 Fading Ladder | Mastery Criteria |
| :---: | :--- | :--- | :--- | :--- |
| **`C1`** | **Tightrope Straight-Line Corridor** (`210 px`, randomized heading) | Reach target at far end (`+0.36` energy) | Rail half-width `±44 → ±56 → ±74 → ±96 px → Open (0)` | `eff ≥ 0.52..0.64` AND `stray ≤ 0.30..0.25` within `16 → 14 s` |
| **`C2`** | **Radius-`R` Circular Orbit** (`R = 115 px`, randomized CW/CCW) | Track 8 sequential orbital checkpoints (`+0.18` each) | Groove half-width `±28 → ±42 → ±60 → ±82 px → Open (0)` | Complete 1 full lap (`8` checkpoints) with `mean radial err ≤ 42 → 35 px` within `24 → 22 s` |
| **`C3`** | **Figure-8 Curvature Reversal** (`2×` tangent circles, `R = 85 px`) | Track 12 checkpoints crossing the center inflection (`CCW ↔ CW`) | Groove half-width `±28 → ±42 → ±60 → ±82 px → Open (0)` | Complete full figure-8 loop (`12` checkpoints) with `mean track err ≤ 42 → 35 px` within `34 → 32 s` |

---

## 4. Four World-Side Feedback Regimes (Ethical Comparison)

Toggleable directly in the UI or via `PrecisionLabConfig(feedback_mode=...)` to compare **humane antecedent engineering** against classical aversive or omission schedules on the **exact same organism**:

1. **`montessori` (Default — Zero-Pain Fading Guide Rails):** Smooth frictionless physical containment rails keep the organism inside the corridor on `L0–L3` with **`pain = 0.0`** (without injecting rail artifacts onto `s[2..3]`), then fade wide (`±44 → ±96 px` on `C1`; `±28 → ±82 px` on `C2/C3`) and vanish completely on `L4` (Open Transfer). Models Montessori self-correcting materials & Terrace errorless learning.
2. **`open` (Pure `R+` Baseline):** Zero corridor rails and zero rail pain; only target scent (`s[0..1]`) and outer arena walls.
3. **`pain_p_plus` (Electrified Rails — Classical `P+` Control):** Electrified rails inject `pain = 0.35` on contact during `L0–L3`, demonstrating the stress/NoGo-ratchet cost (`M_stress`, `W_d2` climb, lower fluency) of aversive correction.
4. **`limited_hold` (Galbicka `P65` Quiet Omission — `P-` Control):** Zero rails and zero pain, but if the organism strays past the band or exceeds the adaptive 65th-percentile latency window, the trial quietly resets with no reward (testing non-painful omission & extinction bursts).

---

## 5. Verification & Parity

```bash
python3 tests/verify_blackbox_leak.py
python3 tests/verify_demo05.py
```

Both Python (`worlds/precision_lab/python/world.py`) and ES Module JS (`worlds/precision_lab/js/world.js`) implementations share deterministic `Mulberry32` PRNG stepping and are parity-tested across `C1/C2/C3`, all 4 feedback modes, and both `MVP-Full v1.1` and `v1.2`.
