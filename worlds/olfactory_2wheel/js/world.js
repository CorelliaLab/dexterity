/**
 * Blind Olfactory + 2-Wheel Test-Bench World (ES Module JS Mirror).
 * Exact 1-to-1 port of worlds/olfactory_2wheel/python/world.py.
 *
 * Zero-cheat design:
 * - Interacts with the agent ONLY via `BlackBoxAgent.step(obs) -> { actuators }`.
 * - Never accesses organism internals, weights, neuromodulators, or sleep flags.
 */

import { Mulberry32 } from '../../../organism/js/prng.js';
import { createPortConfig } from '../../../organism/js/interface.js';

export function createWorldConfig(overrides = {}) {
  return Object.freeze({
    width: 600.0,
    height: 420.0,
    body_radius: 14.0,
    nose_offset: 20.0,
    nose_angle: 0.48,
    cheese_radius: 12.0,
    eat_radius: 28.0,
    max_speed: 125.0,
    max_turn: 3.2,
    scent_lambda: 195.0,
    cheese_energy: 0.36,
    day_period_sec: 150.0,
    dt: 1.0 / 60.0,
    seed: 101,
    ...overrides,
  });
}

export class Olfactory2WheelWorld {
  static PORT_SPEC = createPortConfig({
    num_actuators: 2,
    num_sensors: 2,
    num_proprio: 2,
  });

  constructor(config = null) {
    this.config = config ? createWorldConfig(config) : createWorldConfig();
    this._rng = new Mulberry32(this.config.seed);
    this.reset();
  }

  reset(seed = null) {
    this._rng = new Mulberry32(seed !== null ? seed : this.config.seed);
    const c = this.config;
    this.tick = 0;
    this.time = 0.0;
    this.circadian_phase = 0.15;

    // Body state (strictly private to world physics)
    this.x = c.width * 0.5;
    this.y = c.height * 0.5;
    this.theta = this._rng.uniform(-Math.PI, Math.PI);
    this.v_fwd = 0.0;
    this.omega = 0.0;

    this.cheese_x = 0.0;
    this.cheese_y = 0.0;
    this._spawnCheese();

    this.last_actuators = [0.0, 0.0];
    this.last_sensors = [0.0, 0.0];
    this.last_proprio = [0.0, 0.0];
    this.last_pain = 0.0;
    this.last_absorbed = 0.0;
    this.last_strain = 0.0;

    // External world-only telemetry
    this.captures = 0;
    this.capture_times = [];
    this.capture_durations = [];
    this.capture_efficiencies = [];
    this.wall_bumps = 0;
    this.total_distance = 0.0;
    this.stationary_time = 0.0;
    this._since_last_capture = 0.0;
    this._dist_since_capture = 0.0;
    this._spawn_dist = this._distToCheese();
    this._was_bumping = false;
    this.trail = [[this.x, this.y]];
  }

  _distToCheese() {
    return Math.hypot(this.cheese_x - this.x, this.cheese_y - this.y);
  }

  _spawnCheese() {
    const c = this.config;
    const margin = 52.0;
    let bestX = margin;
    let bestY = margin;
    for (let i = 0; i < 30; i++) {
      const cx = this._rng.uniform(margin, c.width - margin);
      const cy = this._rng.uniform(margin, c.height - margin);
      bestX = cx;
      bestY = cy;
      if (Math.hypot(cx - this.x, cy - this.y) >= 165.0) break;
    }
    this.cheese_x = bestX;
    this.cheese_y = bestY;
  }

  scentAt(px, py) {
    const d = Math.hypot(px - this.cheese_x, py - this.cheese_y);
    return Math.exp(-d / this.config.scent_lambda);
  }

  _sampleBilateralOlfaction() {
    const c = this.config;
    const lx = this.x + Math.cos(this.theta - c.nose_angle) * c.nose_offset;
    const ly = this.y + Math.sin(this.theta - c.nose_angle) * c.nose_offset;
    const rx = this.x + Math.cos(this.theta + c.nose_angle) * c.nose_offset;
    const ry = this.y + Math.sin(this.theta + c.nose_angle) * c.nose_offset;
    return [this.scentAt(lx, ly), this.scentAt(rx, ry)];
  }

  step(agent, dt = null) {
    const c = this.config;
    const h = dt === null ? c.dt : Number(dt);
    this.tick += 1;
    this.time += h;
    this._since_last_capture += h;
    this.circadian_phase = (this.circadian_phase + h / c.day_period_sec) % 1.0;

    // 1. Sample anonymous observations
    const sensors = this._sampleBilateralOlfaction();
    const proprio = [this.v_fwd / c.max_speed, this.omega / c.max_turn];
    const obs = {
      dt: h,
      sensors,
      proprio,
      absorbed_energy: this.last_absorbed,
      pain: this.last_pain,
      damage: 0.0,
      strain: this.last_strain,
      circadian_phase: this.circadian_phase,
    };

    // 2. Query opaque black-box agent -> anonymous locomotive vector [u0, u1]
    const action = agent.step(obs);
    const u0 = action.actuators[0];
    const u1 = action.actuators[1];
    this.last_actuators = [u0, u1];
    this.last_sensors = sensors;
    this.last_proprio = proprio;

    // 3. Differential-drive rigid-body dynamics
    const targetV = c.max_speed * 0.5 * (u0 + u1);
    const targetOmega = c.max_turn * 0.5 * (u1 - u0);
    const alphaDyn = 1.0 - Math.exp(-h / 0.06);
    this.v_fwd += (targetV - this.v_fwd) * alphaDyn;
    this.omega += (targetOmega - this.omega) * alphaDyn;

    this.theta = Math.atan2(
      Math.sin(this.theta + this.omega * h),
      Math.cos(this.theta + this.omega * h)
    );
    const prevX = this.x;
    const prevY = this.y;
    let nx = this.x + Math.cos(this.theta) * this.v_fwd * h;
    let ny = this.y + Math.sin(this.theta) * this.v_fwd * h;

    // 4. Wall collision & pain
    let bumping = false;
    const r = c.body_radius;
    if (nx < r) {
      nx = r;
      bumping = true;
    } else if (nx > c.width - r) {
      nx = c.width - r;
      bumping = true;
    }
    if (ny < r) {
      ny = r;
      bumping = true;
    } else if (ny > c.height - r) {
      ny = c.height - r;
      bumping = true;
    }

    this.x = nx;
    this.y = ny;
    const stepDist = Math.hypot(this.x - prevX, this.y - prevY);
    this.total_distance += stepDist;
    this._dist_since_capture += stepDist;

    if (Math.abs(this.v_fwd) < 2.0 && Math.abs(this.omega) < 0.05) {
      this.stationary_time += h;
    }

    if (bumping) {
      const impact = Math.min(1.0, Math.max(0.30, Math.abs(this.v_fwd) / c.max_speed));
      this.last_pain = impact;
      this.v_fwd *= 0.25;
      if (!this._was_bumping) this.wall_bumps += 1;
    } else {
      this.last_pain = 0.0;
    }
    this._was_bumping = bumping;

    const effort = 0.5 * (u0 * u0 + u1 * u1);
    this.last_strain = 0.06 * effort + (bumping ? 0.28 * effort : 0.0);

    // 5. Physical energy absorption on real cheese contact
    if (this._distToCheese() <= c.eat_radius) {
      this.last_absorbed = c.cheese_energy;
      this.captures += 1;
      this.capture_times.push(this.time);
      this.capture_durations.push(this._since_last_capture);
      const eff = Math.min(1.0, this._spawn_dist / Math.max(this._dist_since_capture, 1.0));
      this.capture_efficiencies.push(eff);
      this._since_last_capture = 0.0;
      this._dist_since_capture = 0.0;
      this._spawnCheese();
      this._spawn_dist = this._distToCheese();
    } else {
      this.last_absorbed = 0.0;
    }

    if (this.tick % 4 === 0) {
      this.trail.push([this.x, this.y]);
      if (this.trail.length > 360) this.trail.shift();
    }

    return this.telemetry();
  }

  telemetry() {
    const nCap = this.capture_durations.length;
    return {
      tick: this.tick,
      time: this.time,
      circadian_phase: this.circadian_phase,
      pose: { x: this.x, y: this.y, theta: this.theta },
      velocity: { v_fwd: this.v_fwd, omega: this.omega },
      cheese: { x: this.cheese_x, y: this.cheese_y },
      dist_to_cheese: this._distToCheese(),
      actuators: this.last_actuators.slice(),
      sensors: this.last_sensors.slice(),
      proprio: this.last_proprio.slice(),
      pain: this.last_pain,
      absorbed_energy: this.last_absorbed,
      captures: this.captures,
      wall_bumps: this.wall_bumps,
      total_distance: this.total_distance,
      stationary_time: this.stationary_time,
      mean_capture_sec: nCap > 0
        ? this.capture_durations.reduce((a, b) => a + b, 0) / nCap
        : null,
      mean_efficiency: nCap > 0
        ? this.capture_efficiencies.reduce((a, b) => a + b, 0) / nCap
        : null,
    };
  }
}
