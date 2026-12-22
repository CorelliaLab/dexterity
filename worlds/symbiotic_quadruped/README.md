# World 09 — Symbiotic Two-Robot Teleoperation Lab (`symbiotic_quadruped`)

Standalone implementation of **[Paper 21](../../paper/Symbiotic_Two_Robot_Teleop_Narrow_Waist_CoAdaptation.md)** — **Architecture A (Pure Sensory-Port Structural Coupling: "Reins as Touch Sensors")** on **Testbed A** (3D MuJoCo 4.1.0 Bio-Quadruped), kept strictly separate from `Demo 07` (`worlds/mujoco_quadruped/`) and requiring **zero modifications** to `organism/` (`MVP-Full v4.1`).

## 1. Strict Double Black-Box Contract (`INV-01`, `INV-02`, `INV-06`)

| Boundary | Interface | Guarantee |
| :--- | :--- | :--- |
| **Pilot ↔ Middleware (Narrow Waist)** | `GogglesFrame` (`0.5–4 Hz`) ↔ `GamepadCommand(u_steer, u_pace)` (`m_g = 2`) | Strictly operator-agnostic: Human, `ParametricSimPilot`, `AsyncPlaybookLLMPilot`, and `NoRiderPilot` plug into the exact same port |
| **Middleware + World ↔ Chassis** | `BlackBoxAgent.step(Observation) -> Action` (`PortConfig(M=4, K=14, P=4)`) | Zero access to organism internals or `inspect()`; zero target-identity leak in `s[0..9]` |

### Anonymous Sensor Port Layout (`K = 14`, Zero Target-Identity Leak)
- `s[0..1]`: **Symmetric** bilateral stereo beacon antennas (`max(s(Active), s(Decoy))`, mathematically invariant under swapping Active ↔ Decoy; or `0` in `antenna_mode="off"`).
- `s[2..3]`: Strictly egocentric forward/backward body velocity (`±v_fwd / 0.65`, zero target direction leak).
- `s[4..5]`: Egocentric vestibular yaw rate (`±ω_z / 2.2`).
- `s[6..9]`: Cycle-averaged 4-foot weight-bearing load sensors (`FL, FR, BL, BR`, `τ = 0.35 s`).
- `s[10..13]`: **Anonymous bilateral opponent rein sensations** `[max(0, +u_steer), max(0, -u_steer), max(0, +u_pace), max(0, -u_pace)]` from `SymbioticMiddleware`.

## 2. Progressive Symbiotic Stages (`S0 → S4`)

| Stage | Target Dist | Bearing Spread | Decoy Beacon | Min Decoy Separation | Trial Budget |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`S0`** | `1.05 m` | `±45°` | None (acclimation) | — | `16 s` |
| **`S1`** | `1.45 m` | `±66°` | **Yes** (identical scent, `0` cal) | `≥ 90°` | `18 s` |
| **`S2`** | `1.90 m` | `±115°` | **Yes** | `≥ 95°` | `20 s` |
| **`S3`** | `2.35 m` | `±180°` (`360°`) | **Yes** | `≥ 100°` | `22 s` |
| **`S4`** | `2.90 m` | `±180°` (`360°`) | **Yes** | `≥ 106°` | `25 s` |

## 3. Files
- `quadruped.xml` — Self-contained MJCF model mirrored cleanly for Python & Browser WASM.
- `python/world.py` — `SymbioticQuadrupedWorld`, `SymbioticMiddleware`, `GogglesFrame`, `GamepadCommand`.
- `python/pilots.py` — `NoRiderPilot`, `ParametricSimPilot`, `AsyncPlaybookLLMPilot` (`L0/L1/L2` + optional live OpenAI/Gemini-compatible HTTP backend).
- `js/world.js` — Exact ES Module mirror running on `@mujoco/mujoco@4.1.0` WASM for Demo 09.
- `checkpoints/` — Genuine Python-trained `MVP-Full v4.1` (`M=4, K=14, P=4`) Architecture A checkpoints.
