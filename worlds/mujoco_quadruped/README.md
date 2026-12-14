# World 07 — 3D MuJoCo Bio-Quadruped (`mujoco_quadruped`)

Strict zero-cheat 3D rigid-body locomotion and continual injury-adaptation test bench powered by **MuJoCo 4.1.0** in both Python (`mujoco==4.1.0`) and static browser WebAssembly (`@mujoco/mujoco@4.1.0` + Three.js), built on the exact shared [`quadruped.xml`](quadruped.xml) MJCF model.

## 1. Strict Black-Box Contract (`INV-01` & `INV-02`)

`MujocoQuadrupedWorld` interacts **exclusively** with an opaque `BlackBoxAgent` (`step(Observation) -> Action`). It has zero access to internal brain weights, `MVPFullOrganism`, or `inspect()`. Conversely, the organism receives zero world coordinates, beacon positions, leg names, hip polarities, or fault notifications.

| Port | Dim | Physical Meaning Inside World (Opaque to Organism) |
|---|---:|---|
| **Actuators (`M`)** | `4` | Per-leg spinal motor-pool drives `u[0..3] ∈ [-1, 1]` for `[FL, FR, BL, BR]`. Each leg drives a 2-DoF hip + knee PD servo (`kp=72`) modulated by a 2.0 Hz mammalian diagonal half-center spinal oscillator (PMTG — Iscen et al. 2018; Shik, Severin & Orlovsky 1966). **Raw MuJoCo hip signs are not pre-aligned**: the organism must discover forward polarity (`[-FL, +FR, -BL, +BR]`), differential turning, and 3-legged gait compensation from blank slate. |
| **Exteroceptors (`K`)** | `10` | 5 onboard sensory groups: `s[0..1]` full-360° bilateral stereo beacon antennas (`exp(-d/3.4)` × directional lobes with `0.18` floor so Weber–Fechner contrast never vanishes behind the body), `s[2..3]` smoothed signed approach/retreat velocity (`±v_tow`), `s[4..5]` smoothed vestibular yaw rate (`±ω_z`), `s[6..9]` cycle-averaged 4-foot weight-bearing load sensors (`FL, FR, BL, BR`, `τ = 0.35 s` eliminating 2 Hz step aliasing while cleanly flagging leg loss). |
| **Proprioceptors (`P`)** | `4` | Per-leg phase-lag-aligned (`0.615 rad`) quadrature muscle-spindle afferents (`p[0..3] ∈ [-1, 1]`) measuring each leg's actual realized hip oscillation amplitude in MuJoCo. When a leg is weakened or severed (`gain < 1`), its afferent immediately drops, causing an instantaneous `B1_ACT` motor prediction error (`e_m`) spike without any oracle fault flag. |
| **Metabolic / Physiological** | `4` | `absorbed_energy` strictly on physical beacon touch (`dist < 0.48 m`, zero dense shaping!), `pain` strictly on roll/pitch capsize or belly collapse (`|roll| > 1.7`, `|pitch| > 1.7`, or `z < 0.12 m`), `strain` from mean normalized actuator force, and `circadian_phase` (`150 s = 1 sim day`). |

## 2. Progressive Distance & Bearing Curriculum (`L0 → L5`)

| Grade | Spawn Distance | Bearing Spread | Trial Budget | Promotion Gate |
|---:|---:|---:|---:|---|
| `L0` | `0.85 m` | `±0.45 rad` (`±26°`) | `14 s` | `≥ 75%` over last 8–12 trials |
| `L1` | `1.25 m` | `±0.85 rad` (`±49°`) | `15 s` | `≥ 75%` over last 8–12 trials |
| `L2` | `1.75 m` | `±1.35 rad` (`±77°`) | `16 s` | `≥ 75%` over last 8–12 trials |
| `L3` | `2.35 m` | `±2.00 rad` (`±115°`) | `18 s` | `≥ 75%` over last 8–12 trials |
| `L4` | `2.95 m` | `±π rad` (`360°`) | `20 s` | `≥ 75%` over last 8–12 trials |
| `L5` | `3.55 m` | `±π rad` (`360°`) | `22 s` | Free-living 360° mastery |

## 3. Live Mid-Life Physical Perturbations (Continual Adaptation Stress Test)

Any fault can be injected or reversed **mid-life** without resetting weights or notifying the organism:

- **Severed Leg (`gain = 0.0` on FL, FR, BL, or BR):** Disables both hip and knee servos on the selected limb. An uncompensated 4-legged gait veers `~87°` off course in 5 seconds; online continual plasticity adapts `W_mot`, the 60 Hz `B1` reflex, and `Block 6` to re-coordinate an asymmetric 3-legged gait.
- **Weakened Actuator (`gain = 0.15`):** Simulates partial motor failure; `B1_ACT` online RLS lowers `W_mot[i][i]` and automatically boosts command gain on the weakened limb.
- **Ice Floor (`μ = 0.16` vs. nominal `1.05`):** Mutates MuJoCo floor sliding friction live.
- **Heavy Payload (`+2.5 kg` torso load, `+78%` torso mass):** Mutates `model.body_mass[1]` live.

## 4. Files

- `quadruped.xml` — Canonical MJCF physics model shared identically by Python and Browser WASM.
- `python/world.py` — `MujocoQuadrupedWorld`, `MujocoQuadrupedConfig`, and `scripted_trot_actuators` baseline.
- `js/world.js` — Exact ES Module mirror wrapping `@mujoco/mujoco@4.1.0` WASM.
- `checkpoints/` — Genuine blank-slate trained `MVP-Full` checkpoints exported directly from Python MuJoCo 4.1.0.
