# World 02: Foraging, Carrying & 2× Cache Maturation Test Bench

An iteration of [World 01](../olfactory_2wheel/README.md) built strictly behind [`organism/INTERFACE.md`](../../organism/INTERFACE.md) using the **exact same unmodified `MVP-Full` organism core**. Rather than feeding automatically on contact, the organism must learn explicit **grab / drop / eat** control from a blank slate inside an ecology featuring a **0.5-day unseen scavenger decay** and a **2×2 protected maturation cache** that doubles food energy after 1.0 simulated day.

---

## Black-Box Contract

- **Handshake:** `PortConfig(num_actuators=4, num_sensors=7, num_proprio=4)`
- **Organism → World (`Action`):**
  - `actuators[0..1]`: left & right differential-drive wheel torques in `[-1, 1]`.
  - `actuators[2]` (`jaw_grip`): `> +0.35` grabs closest reachable unheld food (`<= 28 px`); `< -0.35` drops carried food at the snout. **Grabbing and dropping deliver zero reward (`absorbed_energy = 0.0`).**
  - `actuators[3]` (`bite_eat`): `> +0.35` eats held food (or closest reachable ground food `<= 28 px`). **Only eating feeds the organism.**
- **World → Organism (`Observation`):**
  - `sensors[0..1]`: bilateral olfactory food odor (`1 - prod(1 - c_i)` across unheld ground foods; matured `2×` foods emit a `1.25×` richer scent).
  - `sensors[2..3]`: bilateral ambient substrate odor from the `2×2` maturation region (`0.65 * exp(-d / 100)`).
  - `sensors[4]`: snout tactile food contact (`1.0` when an unheld food item is within `28 px`, else `0.0`).
  - `sensors[5]`: oral jaw-load contact (`1.0` while carrying food, else `0.0`).
  - `sensors[6]`: local floor texture (`1.0` inside the `2×2` maturation zone, else `0.0`).
  - `proprio[0..3]`: `[v_fwd / max_speed, omega / max_turn, jaw_grip_pos, bite_jaw_pos]` — strictly egocentric (zero global coordinates or heading).
  - `absorbed_energy`: real caloric impulse delivered strictly upon eating (`0.36` normal, **`0.72` matured `2×`**).
  - `pain`, `strain`, `circadian_phase`: wall impact nociception, effort + carry strain, and `Day 0+` diurnal cycle (`150 s / day`).

---

## Ecological Rules (100% World-Side Physics)

1. **Carrying Speed Penalty (`0.70×`):** While holding food in its jaws, the organism's linear velocity command is multiplied by `0.70` strictly inside world physics (never inside the model).
2. **`2×2` Protected Maturation Region (`120 × 120 px`, grid cols `8..10`, rows `0..2`):**
   - Wild food **never** spawns inside (or within `20 px` of) this region.
   - Unheld food deposited inside this region is **protected from scavengers** and ages continuously; after **`1.0 simulated day` (`150 s`)** resting unheld in the zone, it matures permanently into **`2×` energy (`0.72`)**.
   - New wild food continues spawning on the curriculum schedule so multiple cached items can mature concurrently.
3. **Scavenger Disappearance (`0.5 simulated days` = `75 s`):**
   - Unheld food outside the `2×2` region keeps its full `1×` caloric value for `0.5 days`, then **disappears** (narratively eaten by an unseen rival animal).
   - Carrying pauses outside decay; dropping food back outside resumes its remaining decay timer.
4. **Two-Program Parental Logarithmic Curriculum (`P1 → P2`):**
   - **Program 1 (Spatial Distance, `C0..C9`, `30 → 430 px`)** automatically unlocks **Program 2 (Temporal Scarcity, `C0..C9`, `0 s → 3.0 simulated days`)**, with `70%` C-grade mastery, `78%` standard / `15%` curveball / `7%` zinger mix, and an Unstructured random-spawn baseline toggle.
