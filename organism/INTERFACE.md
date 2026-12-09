# Black-Box Organism ↔ World Interface Specification (`v1.0`)

> **Purpose:** Define a strict, embodiment-agnostic, zero-cheat boundary between a self-contained continual-learning organism (`MVP-Full`) and any blind test-bench world. Neither side may inspect the internal implementation of the other.

---

## 1. Zero-Cheat Isolation Rules (Hard Invariants)

1. **World Is Blind to Organism Internals:**
   - The world interacts with the agent **exclusively** through `BlackBoxAgent.step(observation) -> action`.
   - The world MUST NOT inspect internal weights, neuromodulators, reserves, sleep latches, or skill banks, and MUST NOT alter physics based on internal brain state.
   - The world does not declare semantic names for sensors or appendages—only anonymous channel counts (`num_sensors`, `num_proprio`, `num_actuators`).
2. **Organism Is Blind to World Internals:**
   - The organism receives **only** the `Observation` struct each tick.
   - The organism MUST NEVER receive global coordinates `(x, y, z)`, heading `theta`, target/food locations, wall geometry, stage metadata, kinematic Jacobians, or semantic skill labels.
   - All sensor-to-motor semantics (e.g., which actuator index turns left vs. right, or which sensory channel points toward a chemical gradient) MUST be learned online from raw motor-to-sensory correlation and verified physical energy intake.
3. **Optional Read-Only Observer (UI / Telemetry Only):**
   - Outside the world physics loop, an external visualizer or scientific logger may query `organism.inspect() -> InspectSnapshot` (a read-only deep copy) to plot internal vitals (`E_f`, `E_s`, `DA/NE/ACh/5-HT`, sleep phase, skill slots).
   - **Rule:** Test-bench world code MUST receive a `BlackBoxAgent` wrapper that **does not expose `inspect()`**.

---

## 2. Initialization Handshake (`PortConfig`)

When instantiating an organism for a world, the caller passes only anonymous port dimensions and timing:

| Field | Type | Required | Constraints | Meaning |
| :--- | :--- | :---: | :--- | :--- |
| `num_actuators` (`M`) | `int` | Yes | `M >= 1` | Length of anonymous output motor drive vector `actuators[0..M-1]` |
| `num_sensors` (`K`) | `int` | Yes | `K >= 1` | Length of anonymous exteroceptive sensory vector `sensors[0..K-1]` |
| `num_proprio` (`P`) | `int` | Yes | `P >= 1` | Length of anonymous body-frame proprioceptive feedback vector `proprio[0..P-1]` |
| `dt` | `float` | No | `> 0` (default `1/60`) | Nominal simulation tick duration in seconds |
| `seed` | `int` | No | uint32 (default `42`) | Deterministic PRNG seed for reproducible benchmarks & Python/JS parity |

> **Why separate `sensors` (`K`) and `proprio` (`P`)?** In `MVP-Full` (`Block 1`), `B1_ACT` calibrates local body dynamics from actuation → proprioception (`e_m`), while `B1_SENS` applies baseline habituation and active sensing to exteroceptive environmental flux (`e_s`). Both vectors remain completely anonymous floats—neither side knows what physical transducers or limbs they correspond to.

---

## 3. Per-Tick Input Contract: `World → Organism` (`Observation`)

Every physics tick, the world constructs and passes an `Observation` object:

| Field | Type | Range / Units | Description |
| :--- | :--- | :--- | :--- |
| `dt` | `float` | `> 0` (seconds) | Elapsed physical time for this tick |
| `sensors` | `float[K]` | Finite floats (recommended `[0, 1]` or `[-1, 1]`) | Anonymous exteroceptive flux channels (e.g., raw olfactory concentrations, contact whiskers, acoustic energy). World-defined; never labeled for the agent |
| `proprio` | `float[P]` | Finite floats (recommended `[-1, 1]`) | Anonymous egocentric body-motion / joint / vestibular feedback (e.g., local forward speed & yaw rate, or joint velocities). Strictly body-frame—NEVER global coordinates |
| `absorbed_energy` | `float` | `>= 0` | Verified physical energy actually absorbed into the organism this tick (e.g., real food ingested, real battery charge transferred). Zero on deceptive/non-caloric cues (`INV-05`) |
| `pain` | `float` | `>= 0` (`[0, 1]` typical) | Acute nociceptive / physical impact shock (e.g., wall collision impulse) |
| `damage` | `float` | `>= 0` (`[0, 1]` typical) | Hardware/tissue anomaly or fault residual (for `B0B_IMM` self-vs.-non-self detection; `0.0` when intact) |
| `strain` | `float` | `>= 0` (`[0, 1]` typical) | Beat-to-beat physical effort / actuator current overload strain (for `B0B_IMM` autonomic risk; `0.0` when idle) |
| `circadian_phase` | `float` or `null` | `[0, 1)` | Optional external diurnal light cycle (`0.0 = dawn`, `0.25 = noon`, `0.5 = dusk`, `0.75 = midnight`). If omitted/`null`, `B0B_SLEEP` runs on its internal free-running pacemaker |

---

## 4. Per-Tick Output Contract: `Organism → World` (`Action`)

The organism executes one nested update step and returns a single anonymous `Action` object:

| Field | Type | Range | Description |
| :--- | :--- | :--- | :--- |
| `actuators` | `float[M]` | Clamped to `[-1.0, +1.0]` | Anonymous continuous effector drives applied by the world's physical body dynamics. During offline sleep atonia (`B0B_SLEEP` NREM/REM), the organism naturally emits `[0.0, ..., 0.0]`—the world requires zero special-case sleep handling |

---

## 5. Standard Execution Pattern (Blind Test Bench)

### Python (Canonical Core)
```python
from organism.python.interface import PortConfig, Observation, BlackBoxAgent
from organism.python.mvp_full import MVPFullOrganism

# 1. Instantiate organism behind strict BlackBoxAgent proxy
org = MVPFullOrganism(PortConfig(num_actuators=2, num_sensors=2, num_proprio=2, dt=1/60, seed=101))
blackbox = BlackBoxAgent(org)  # Exposes ONLY step(obs) -> Action; hides inspect()

# 2. World receives ONLY `blackbox`, never `org`
action = blackbox.step(Observation(
    dt=1/60,
    sensors=[0.14, 0.19],
    proprio=[0.22, -0.05],
    absorbed_energy=0.0,
    pain=0.0,
    damage=0.0,
    strain=0.04,
    circadian_phase=0.25,
))
# action.actuators -> [u0, u1] in [-1, 1]

# 3. External logger / UI (separate from world) may read vitals:
snapshot = org.inspect()
```

### JavaScript (ES Module Port for Browser / Node)
```js
import { createPortConfig, BlackBoxAgent } from '../organism/js/interface.js';
import { MVPFullOrganism } from '../organism/js/mvp_full.js';

const org = new MVPFullOrganism(createPortConfig({ num_actuators: 2, num_sensors: 2, num_proprio: 2, dt: 1 / 60, seed: 101 }));
const blackbox = new BlackBoxAgent(org);

const action = blackbox.step({
  dt: 1 / 60,
  sensors: [0.14, 0.19],
  proprio: [0.22, -0.05],
  absorbed_energy: 0.0,
  pain: 0.0,
  damage: 0.0,
  strain: 0.04,
  circadian_phase: 0.25,
});
// action.actuators -> [u0, u1] in [-1, 1]
```

---

## 6. Cross-Language Parity & Audit Guarantees

- **Bit-Deterministic PRNG:** Both Python (`organism/python/prng.py`) and JS (`organism/js/prng.js`) use an identical 32-bit `Mulberry32` PRNG so identical seeds produce identical exploration trajectories.
- **Automated Parity Test (`tests/verify_parity.py`):** Runs both runtimes side-by-side over hundreds of ticks in the blind world and asserts `max_abs_diff < 1e-9` across all actuator outputs and internal state variables.
- **Anti-Cheat Audit (`tests/verify_blackbox_leak.py`):** Statically verifies zero world imports/coordinate references in `organism/` and zero organism internal-attribute accesses in `worlds/`.
