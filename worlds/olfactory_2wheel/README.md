# World 01: Olfactory + 2-Wheel Mouse & Cheese Test Bench

A minimal, strictly blind test-bench world built against [`organism/INTERFACE.md`](../../organism/INTERFACE.md) to benchmark an embodiment-agnostic **`MVP-Full`** organism from a completely blank slate.

## Black-Box Contract

- **Handshake:** `PortConfig(num_actuators=2, num_sensors=2, num_proprio=2)`
- **World → Organism (`Observation`):**
  - `sensors[2]`: two anonymous olfactory flux readings sampled from slightly offset bilateral receptors on the body's front edge (continuous exponential gradient `exp(-d / 195)` around real edible cheese).
  - `proprio[2]`: two anonymous egocentric body-motion scalars (`[v_fwd / max_speed, omega / max_turn]`). Zero global coordinates or heading.
  - `absorbed_energy`: real caloric impulse (`0.36`) delivered strictly upon physical contact with cheese (`INV-05`).
  - `pain`: wall impact nociception scalar (`[0.3, 1.0]` on collision, `0.0` otherwise).
  - `strain`: actuator effort and wall-pushing load.
  - `circadian_phase`: continuous diurnal phase in `[0, 1)` (`150 s` cycle).
- **Organism → World (`Action`):**
  - `actuators[2]`: two anonymous continuous drives in `[-1, 1]`, mapped privately inside world physics to differential-drive wheel torques.

## What Makes This Test Bench Honest

1. **The world is blind to the organism:** Receives only `BlackBoxAgent` (`step(obs) -> Action`), never `inspect()`. It tracks pose, trails, cheese captures, path efficiency, wall bumps, and motionless time purely from external physics.
2. **The organism is blind to the world:** Starts with `W_mot = 0`, `W_D1 = 0`, `W_D2 = 0`, `w_V = 0`. It does not know that `actuators[0..1]` are left/right wheels, does not know which direction turns left vs. right, and does not know initially that higher `sensors[]` values predict edible energy.
