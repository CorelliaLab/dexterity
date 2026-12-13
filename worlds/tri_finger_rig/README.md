# World 06 — 2D/2.5D 3-Finger Manipulator & Screw-Turning Lab

> **Zero-Cheat Embodiment Contract (`PortConfig(M=7, K=14, P=7, dt=1/60 s)`):**
> `TriFingerRigWorld` interacts with any organism strictly through `BlackBoxAgent.step(Observation) -> Action`. The world never inspects weights, neuromodulators, sleep state, or version strings, and the organism receives zero task IDs, zero oracle coordinates, and zero reward labels.

---

## 1. Mechanical Embodiment (`M=7, K=14, P=7`)

### Actuators (`M = 7`, clamped to `[-1, +1]`)
| Index | Channel | Action Semantics |
|---|---|---|
| `u[0]` | Finger 0 (`F0`, Thumb `270°`) Radial | `+1` close inward toward rod · `-1` open outward |
| `u[1]` | Finger 0 (`F0`) Tangential Roll | `+1` CW sweep · `-1` CCW sweep (`±24°`) |
| `u[2]` | Finger 1 (`F1`, Index `150°`) Radial | `+1` close inward · `-1` open outward |
| `u[3]` | Finger 1 (`F1`) Tangential Roll | `+1` CW sweep · `-1` CCW sweep (`±24°`) |
| `u[4]` | Finger 2 (`F2`, Middle `30°`) Radial | `+1` close inward · `-1` open outward |
| `u[5]` | Finger 2 (`F2`) Tangential Roll | `+1` CW sweep · `-1` CCW sweep (`±24°`) |
| `u[6]` | Rotating Wrist Ring | `+1` CW · `-1` CCW — **mechanically bounded at `±55°`** |

### Sensors (`K = 14`, all in `[0, 1]`, identical across `D1–D6` — zero CPP)
| Indices | Physical Quantity |
|---|---|
| `s[0..2]` | Hookean normal contact forces `F_n` on fingertips `F0, F1, F2` |
| `s[3..5]` | Coulomb tangential traction / shear load `F_t` on fingertips `F0, F1, F2` |
| `s[6..8]` | Near-field capacitive/whisker proximity to rod surface `exp(-gap / 28)` |
| `s[9]` | Wrist CW hard-stop proximity `clamp(+θ_w / 55°, 0, 1)` |
| `s[10]` | Wrist CCW unwind posture `clamp(-θ_w / 55°, 0, 1)` |
| `s[11]` | Tripod wrench force-closure & socket centering stability |
| `s[12]` | Tactile CW thread-click impulse (decays over `0.24 s` on active positive rotation) |
| `s[13]` | Axial thread depth & socket seating progress (`0.30·seat_prox + 0.70·depth`) |

### Proprioceptors (`P = 7`, all in `[-1, +1]`, sign-matched to `u[0..6]`)
Achieved joint velocities plus isometric finger closing tension (`p[2i] = clamp(-dr_i/(v_rad·dt) + 0.45·F_n[i], -1, 1)`, `p[2i+1] = dt_i/(v_tan·dt)`, `p[6] = dw/(v_wrist·dt)`), giving Block 1's RLS body model a well-conditioned diagonal 7×7 Jacobian while generating authentic mechanical-stop prediction error `e_m` at joint limits.

---

## 2. Physical Impossibility of Single-Stroke Screwing & LIMA Ethics

- **Why Cyclical Finger Gaiting Is Physically Mandatory:** The wrist hits a hard mechanical stop at `±55°` (`0.9599 rad`) and each finger's tangential roll saturates at `±24°` (`0.42 rad`). Reaching `D5`'s `140° → 360°` threaded insertion depth is mechanically impossible in a single stroke: the organism must execute **grip → CW twist → open release → CCW wrist unwind → re-grip → repeat**, while static thread friction holds the screw in place during the open reset phase.
- **LIMA Zero-Pain Coaching:** Coaching failures (slow trials, drops, backward turns) NEVER deliver pain (`pain = 0.0`). Nociceptive `pain > 0` fires strictly on genuine physical overload:
  1. **Finger over-crush:** `max_i F_n[i] > 0.92`
  2. **Hard wrist stop slam:** `|θ_w| ≥ 0.96·55°` while actively driving into the mechanical stop (`|u[6]| > 0.35`).

---

## 3. Stacked 6-Grade Primitive-to-Meta-Skill Curriculum (`D1 → D6`)

Each grade runs a 5-lesson logarithmic ladder (`L0..L4`), advancing on `≥ 75%` (`6/8`) rolling mastery. Grades can be reordered, toggled, or separated by rest delays in the live Sequencer.

1. **`D1` — Contact & Tripod Opposition:** Spindle-guided rod; close 2→3 fingers onto balanced opposing contact without crushing (`0.45 s → 1.40 s`).
2. **`D2` — Centered Floating Hold:** Spindle stiffness fades `75% → 45% → 22% → 8% → 0%` free-floating under gentle drift.
3. **`D3` — Single-Stroke CW Twist:** Coordinate tripod opposition + wrist/finger torque to advance the rod `+18° → +52°` CW.
4. **`D4` — Regrip & Wrist Reset (Disengagement Meta-Skill Bridge):** Starts gripping at the CW wrist limit (`+44°..+50°`); explicitly rewards releasing fingers, unwinding the wrist CCW (`+12° → -24°`) without unscrewing the rod, and re-establishing opposing grip.
5. **`D5` — Cyclical Multi-Stroke Screwing:** Drives the threaded screw `90° → 140° → 200° → 280° → 360°` (`depth = 1.0`), requiring `1 → 5+` cyclical gait strokes.
6. **`D6` — Pick-Up, Seat & Screw + Slip Recovery:** Spawns the rod offset (`16 → 36 px`) and unseated; requires gathering/seating into the socket, cyclical screwing (`100° → 270°`), and recovering from random low-friction slip perturbations (`L2–L4`).

---

## 4. Verification

```bash
python3 tests/verify_demo06.py
```

Verifies physical gaiting impossibility without wrist release, LIMA zero-pain invariants, curriculum graduation mechanics, and `< 1e-9` Python ↔ JS parity across `v2.0`, `v1.2`, and `v1.1`.
