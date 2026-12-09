/**
 * Strict zero-cheat Black-Box Organism <-> World interface helpers & proxy (ES Module).
 * Mirrors organism/python/interface.py identically.
 */

export function createPortConfig({
  num_actuators,
  num_sensors,
  num_proprio,
  dt = 1.0 / 60.0,
  seed = 42,
}) {
  if (!Number.isInteger(num_actuators) || num_actuators < 1) {
    throw new Error('num_actuators must be an integer >= 1');
  }
  if (!Number.isInteger(num_sensors) || num_sensors < 1) {
    throw new Error('num_sensors must be an integer >= 1');
  }
  if (!Number.isInteger(num_proprio) || num_proprio < 1) {
    throw new Error('num_proprio must be an integer >= 1');
  }
  if (!Number.isFinite(dt) || dt <= 0) {
    throw new Error('dt must be a finite positive float');
  }
  return Object.freeze({
    num_actuators,
    num_sensors,
    num_proprio,
    dt,
    seed: (seed >>> 0),
  });
}

/**
 * Opaque wrapper passed to test-bench worlds.
 * Enforces the zero-cheat boundary: exposes ONLY `portConfig` and `step(obs) -> { actuators }`.
 * Internal organism attributes and `inspect()` are strictly hidden via ES private fields.
 */
export class BlackBoxAgent {
  #inner;
  #portConfig;

  constructor(organism) {
    this.#inner = organism;
    this.#portConfig = organism.config;
  }

  get portConfig() {
    return this.#portConfig;
  }

  step(obs) {
    if (!obs || !Array.isArray(obs.sensors) || obs.sensors.length !== this.#portConfig.num_sensors) {
      throw new Error(
        `Expected ${this.#portConfig.num_sensors} sensors, got ${obs && obs.sensors ? obs.sensors.length : 'invalid'}`
      );
    }
    if (!Array.isArray(obs.proprio) || obs.proprio.length !== this.#portConfig.num_proprio) {
      throw new Error(
        `Expected ${this.#portConfig.num_proprio} proprio channels, got ${obs && obs.proprio ? obs.proprio.length : 'invalid'}`
      );
    }
    const action = this.#inner.step(obs);
    const clamped = action.actuators.map((v) => {
      const f = Number(v);
      return f < -1.0 ? -1.0 : (f > 1.0 ? 1.0 : f);
    });
    return { actuators: clamped };
  }
}
