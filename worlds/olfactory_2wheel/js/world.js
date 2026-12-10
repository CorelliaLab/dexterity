/**
 * Blind Olfactory + 2-Wheel Test-Bench World (ES Module JS Mirror).
 * Exact 1-to-1 port of worlds/olfactory_2wheel/python/world.py.
 *
 * Zero-cheat design:
 * - Interacts with the agent ONLY via `BlackBoxAgent.step(obs) -> { actuators }`.
 * - Never accesses organism internals, weights, neuromodulators, or sleep flags.
 * - Optional 2-Program Parental Logarithmic Curriculum shapes ONLY physical cheese spawns
 *   and inter-food wait timing without leaking curriculum metadata into the organism:
 *     * Program 1 (Spatial Distance): 30 px -> 430 px logarithmically across C0..C9.
 *     * Program 2 (Temporal Scarcity): begins automatically after Program 1 completion;
 *       inter-food wait delay grows logarithmically from 0 s -> 450 s (3.0 simulated days).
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

    // Parental Logarithmic Curriculum settings (world-side coaching ONLY!)
    curriculum: true,
    start_program: 1,
    num_classes: 10,
    x_max: 100.0,
    log_k: 0.08,
    spacing_power: 2.0,
    // Program 1: Distance difficulty (px)
    d_min: 30.0,
    d_max: 430.0,
    // Program 2: Temporal Scarcity wait difficulty (seconds; 450s = 3.0 simulated days)
    p2_delay_min: 0.0,
    p2_delay_max: 450.0,
    p2_log_k: 0.08,
    p2_spacing_power: 2.0,
    p2_min_dist: 165.0,
    p2_max_dist: 430.0,
    // Shared C-grade mastery & anti-overfitting trial mix
    pass_threshold: 0.70,
    window_size: 10,
    min_trials_promote: 7,
    variance_frac: 0.08,
    curveball_prob: 0.15,
    zinger_prob: 0.07,
    ...overrides,
  });
}

export function buildCurriculumCurve(c) {
  const denom = Math.log(1.0 + c.log_k * c.x_max);
  const pts = [];
  const n = Math.max(2, c.num_classes);
  for (let idx = 0; idx < n; idx++) {
    const frac = idx / (n - 1);
    const xVal = c.x_max * Math.pow(frac, c.spacing_power);
    const yFrac = Math.log(1.0 + c.log_k * xVal) / denom;
    const dist = c.d_min + (c.d_max - c.d_min) * yFrac;
    pts.push({ class_idx: idx, x: xVal, dist, value: dist });
  }
  return pts;
}

export function buildProgram2Curve(c) {
  const denom = Math.log(1.0 + c.p2_log_k * c.x_max);
  const pts = [];
  const n = Math.max(2, c.num_classes);
  for (let idx = 0; idx < n; idx++) {
    const frac = idx / (n - 1);
    const xVal = c.x_max * Math.pow(frac, c.p2_spacing_power);
    const yFrac = Math.log(1.0 + c.p2_log_k * xVal) / denom;
    const delay = c.p2_delay_min + (c.p2_delay_max - c.p2_delay_min) * yFrac;
    pts.push({
      class_idx: idx,
      x: xVal,
      delay,
      days: delay / c.day_period_sec,
      value: delay,
    });
  }
  return pts;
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
    this._p1_curve = buildCurriculumCurve(this.config);
    this._p2_curve = buildProgram2Curve(this.config);
    this.reset();
  }

  reset(seed = null) {
    this._rng = new Mulberry32(seed !== null ? seed : this.config.seed);
    const c = this.config;
    this._p1_curve = buildCurriculumCurve(c);
    this._p2_curve = buildProgram2Curve(c);
    this.tick = 0;
    this.time = 0.0;
    this._initial_phase = 0.15; // Start mid-morning of Day 0
    this.day_num = 0;
    this.circadian_phase = this._initial_phase;

    // Body state (strictly private to world physics)
    this.x = c.width * 0.5;
    this.y = c.height * 0.5;
    this.theta = this._rng.uniform(-Math.PI, Math.PI);
    this.v_fwd = 0.0;
    this.omega = 0.0;

    // Parental Curriculum state (strictly world-only)
    this.program_idx = c.start_program === 2 ? 2 : 1;
    this.program1_completed = this.program_idx > 1;
    this.program1_completed_time = null;
    this.program1_completed_day = null;
    this.class_idx = 0;
    this.graduated = false;
    this._class_window = [];
    this.promotion_history = [];
    this.trial_type = 'standard';
    this.trial_target_dist = c.d_min;
    this.trial_target_delay = 0.0;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 6.0;
    this.trial_paused = false;
    this._still_streak = 0.0;
    this.total_passes = 0;
    this.total_fails = 0;
    this.recent_trials = [];

    // Active edible target & Program 2 inter-food waiting timer
    this.cheese_present = true;
    this.wait_remaining = 0.0;
    this.wait_total = 0.0;
    this.cheese_x = 0.0;
    this.cheese_y = 0.0;
    this._spawn_dist = 0.0;
    this._spawnNextCheese();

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
    this._was_bumping = false;
    this.trail = [[this.x, this.y]];
  }

  _activeCurve() {
    return this.program_idx === 1 ? this._p1_curve : this._p2_curve;
  }

  _distToCheese() {
    if (!this.cheese_present) return 0.0;
    return Math.hypot(this.cheese_x - this.x, this.cheese_y - this.y);
  }

  _clampInsideMargin(px, py, margin) {
    const c = this.config;
    const cx = Math.max(margin, Math.min(c.width - margin, px));
    const cy = Math.max(margin, Math.min(c.height - margin, py));
    return [cx, cy];
  }

  _spawnAtDistance(targetDist) {
    const c = this.config;
    const margin = 38.0;
    let bestX = margin;
    let bestY = margin;
    let bestErr = 1e9;

    for (let k = 0; k < 42; k++) {
      const ang = this._rng.uniform(-Math.PI, Math.PI);
      const px = this.x + Math.cos(ang) * targetDist;
      const py = this.y + Math.sin(ang) * targetDist;
      if (px >= margin && px <= c.width - margin && py >= margin && py <= c.height - margin) {
        return [px, py];
      }
      const [cx, cy] = this._clampInsideMargin(px, py, margin);
      const err = Math.abs(Math.hypot(cx - this.x, cy - this.y) - targetDist);
      if (err < bestErr) {
        bestErr = err;
        bestX = cx;
        bestY = cy;
      }
    }

    const corners = [
      [margin, margin],
      [c.width - margin, margin],
      [margin, c.height - margin],
      [c.width - margin, c.height - margin],
    ];
    for (const [cx, cy] of corners) {
      const err = Math.abs(Math.hypot(cx - this.x, cy - this.y) - targetDist);
      if (err < bestErr) {
        bestErr = err;
        bestX = cx;
        bestY = cy;
      }
    }
    return [bestX, bestY];
  }

  _sampleProgram1Distance() {
    const c = this.config;
    const cur = this._p1_curve[this.class_idx];
    const mu = cur.dist;
    const sigma = Math.max(6.0, c.variance_frac * mu);

    const u = this._rng.nextFloat();
    if (this.class_idx > 0 && u < c.curveball_prob) {
      const hi = Math.max(c.d_min + 8.0, 0.55 * mu);
      const d = this._rng.uniform(c.d_min, hi);
      return [d, 'curveball'];
    }
    if (this.class_idx < this._p1_curve.length - 1 && u < c.curveball_prob + c.zinger_prob) {
      const lo = Math.min(c.d_max, mu + 65.0);
      const hi = Math.min(c.d_max, mu + 150.0);
      const d = this._rng.uniform(lo, Math.max(lo, hi));
      return [d, 'zinger'];
    }

    let d = mu + this._rng.gaussian() * sigma;
    d = Math.max(c.d_min, Math.min(c.d_max, d));
    return [d, 'standard'];
  }

  _sampleProgram2Delay() {
    const c = this.config;
    const cur = this._p2_curve[this.class_idx];
    const mu = cur.delay;
    const sigma = Math.max(2.0, c.variance_frac * mu);

    const u = this._rng.nextFloat();
    if (this.class_idx > 0 && u < c.curveball_prob) {
      const hi = Math.max(1.0, 0.55 * mu);
      const delay = this._rng.uniform(c.p2_delay_min, hi);
      return [delay, 'curveball'];
    }
    if (this.class_idx < this._p2_curve.length - 1 && u < c.curveball_prob + c.zinger_prob) {
      const lo = Math.min(c.p2_delay_max, mu + 45.0);
      const hi = Math.min(c.p2_delay_max, mu + 120.0);
      const delay = this._rng.uniform(lo, Math.max(lo, hi));
      return [delay, 'zinger'];
    }

    if (this.class_idx === 0 && c.p2_delay_min <= 0.0) {
      return [0.0, 'standard'];
    }
    let delay = mu + this._rng.gaussian() * sigma;
    delay = Math.max(c.p2_delay_min, Math.min(c.p2_delay_max, delay));
    return [delay, 'standard'];
  }

  _materializeProgram2Cheese() {
    const c = this.config;
    const targetD = this._rng.uniform(c.p2_min_dist, c.p2_max_dist);
    const [cx, cy] = this._spawnAtDistance(targetD);
    this.cheese_x = cx;
    this.cheese_y = cy;
    this.cheese_present = true;
    this.wait_remaining = 0.0;
    this._spawn_dist = this._distToCheese();
    this.trial_target_dist = this._spawn_dist;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 4.5 + this._spawn_dist / 26.0;
    this._since_last_capture = 0.0;
    this._dist_since_capture = 0.0;
  }

  _spawnNextCheese() {
    const c = this.config;
    if (!c.curriculum) {
      const margin = 52.0;
      let bestX = margin;
      let bestY = margin;
      for (let k = 0; k < 30; k++) {
        const cx = this._rng.uniform(margin, c.width - margin);
        const cy = this._rng.uniform(margin, c.height - margin);
        bestX = cx;
        bestY = cy;
        if (Math.hypot(cx - this.x, cy - this.y) >= 165.0) break;
      }
      this.cheese_x = bestX;
      this.cheese_y = bestY;
      this.cheese_present = true;
      this.wait_remaining = 0.0;
      this.wait_total = 0.0;
      this.trial_type = 'random';
      this._spawn_dist = this._distToCheese();
      this.trial_target_dist = this._spawn_dist;
      this.trial_target_delay = 0.0;
      this.trial_active_time = 0.0;
      this.trial_time_limit = 9999.0;
      return;
    }

    if (this.program_idx === 1) {
      const [targetD, tType] = this._sampleProgram1Distance();
      const [cx, cy] = this._spawnAtDistance(targetD);
      this.cheese_x = cx;
      this.cheese_y = cy;
      this.cheese_present = true;
      this.wait_remaining = 0.0;
      this.wait_total = 0.0;
      this.trial_type = tType;
      this._spawn_dist = this._distToCheese();
      this.trial_target_dist = this._spawn_dist;
      this.trial_target_delay = 0.0;
      this.trial_active_time = 0.0;
      this.trial_time_limit = 4.5 + this._spawn_dist / 26.0;
      return;
    }

    // Program 2: Temporal Scarcity curriculum (wait delay before cheese appears!)
    const [targetDelay, tType] = this._sampleProgram2Delay();
    this.trial_type = tType;
    this.trial_target_delay = targetDelay;
    this.wait_total = targetDelay;
    this.wait_remaining = targetDelay;
    if (targetDelay <= 1e-6) {
      this._materializeProgram2Cheese();
    } else {
      this.cheese_present = false;
      this.trial_active_time = 0.0;
      this.trial_time_limit = 0.0;
      this.trial_target_dist = 0.0;
    }
  }

  _recordTrialOutcome(passed) {
    const c = this.config;
    if (!c.curriculum) return;
    if (passed) this.total_passes += 1;
    else this.total_fails += 1;

    const curve = this._activeCurve();
    const cur = curve[this.class_idx];
    this.recent_trials.push({
      program_idx: this.program_idx,
      class_idx: this.class_idx,
      x: cur.x,
      dist: this.trial_target_dist,
      delay: this.trial_target_delay,
      value: this.program_idx === 1 ? this.trial_target_dist : this.trial_target_delay,
      trial_type: this.trial_type,
      passed: Boolean(passed),
    });
    if (this.recent_trials.length > 36) this.recent_trials.shift();

    this._class_window.push(passed ? 1 : 0);
    if (this._class_window.length > c.window_size) this._class_window.shift();

    if (this._class_window.length >= c.min_trials_promote) {
      const passes = this._class_window.reduce((a, b) => a + b, 0);
      const rate = passes / this._class_window.length;
      if (rate >= c.pass_threshold) {
        if (this.class_idx < curve.length - 1) {
          this.class_idx += 1;
          this._class_window = [];
          this.promotion_history.push({
            program_idx: this.program_idx,
            class_idx: this.class_idx,
            time: this.time,
            day: this.day_num,
          });
        } else if (this.program_idx === 1) {
          // Program 1 mastered -> seamlessly advance into Program 2 (Temporal Scarcity)!
          this.program1_completed = true;
          this.program1_completed_time = this.time;
          this.program1_completed_day = this.day_num;
          this.program_idx = 2;
          this.class_idx = 0;
          this._class_window = [];
          this.recent_trials = [];
          this.promotion_history.push({
            program_idx: 2,
            class_idx: 0,
            time: this.time,
            day: this.day_num,
          });
        } else if (!this.graduated) {
          this.graduated = true;
          this.promotion_history.push({
            program_idx: 2,
            class_idx: curve.length,
            time: this.time,
            day: this.day_num,
          });
        }
      }
    }
  }

  scentAt(px, py) {
    if (!this.cheese_present) return 0.0;
    const d = Math.hypot(px - this.cheese_x, py - this.cheese_y);
    return Math.exp(-d / this.config.scent_lambda);
  }

  _sampleBilateralOlfaction() {
    if (!this.cheese_present) return [0.0, 0.0];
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
    const totalDays = this._initial_phase + this.time / c.day_period_sec;
    this.day_num = Math.floor(totalDays);
    this.circadian_phase = totalDays % 1.0;

    if (this.cheese_present) {
      this._since_last_capture += h;
    }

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
    if (this.cheese_present) {
      this._dist_since_capture += stepDist;
    }

    const isStill = Math.abs(this.v_fwd) < 2.0 && Math.abs(this.omega) < 0.05;
    if (isStill) {
      this.stationary_time += h;
      this._still_streak += h;
    } else {
      this._still_streak = 0.0;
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

    // 5. Program 2 waiting countdown OR active cheese capture / timeout grading
    if (!this.cheese_present) {
      this.last_absorbed = 0.0;
      this.trial_paused = false;
      this.wait_remaining = Math.max(0.0, this.wait_remaining - h);
      if (this.wait_remaining <= 0.0) {
        this._materializeProgram2Cheese();
      }
    } else {
      this.trial_paused = this._still_streak > 0.5;
      if (!this.trial_paused) {
        this.trial_active_time += h;
      }

      if (this._distToCheese() <= c.eat_radius) {
        this.last_absorbed = c.cheese_energy;
        this.captures += 1;
        this.capture_times.push(this.time);
        this.capture_durations.push(this._since_last_capture);
        const neededDist = Math.max(1.0, this._spawn_dist - c.eat_radius);
        const eff = Math.min(1.0, neededDist / Math.max(this._dist_since_capture, neededDist));
        this.capture_efficiencies.push(eff);
        this._recordTrialOutcome(true);
        this._since_last_capture = 0.0;
        this._dist_since_capture = 0.0;
        this._spawnNextCheese();
      } else if (c.curriculum && this.trial_active_time > this.trial_time_limit) {
        this.last_absorbed = 0.0;
        this._recordTrialOutcome(false);
        this._since_last_capture = 0.0;
        this._dist_since_capture = 0.0;
        this._spawnNextCheese();
      } else {
        this.last_absorbed = 0.0;
      }
    }

    if (this.tick % 4 === 0) {
      this.trail.push([this.x, this.y]);
      if (this.trail.length > 360) this.trail.shift();
    }

    return this.telemetry();
  }

  telemetry() {
    const nCap = this.capture_durations.length;
    const recentEffs = this.capture_efficiencies.slice(-10);
    const winLen = this._class_window.length;
    const winPasses = this._class_window.reduce((a, b) => a + b, 0);
    const curve = this._activeCurve();
    const cur = curve[this.class_idx];
    return {
      tick: this.tick,
      time: this.time,
      day: this.day_num,
      circadian_phase: this.circadian_phase,
      pose: { x: this.x, y: this.y, theta: this.theta },
      velocity: { v_fwd: this.v_fwd, omega: this.omega },
      cheese: { x: this.cheese_x, y: this.cheese_y, present: this.cheese_present },
      cheese_present: this.cheese_present,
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
      recent_efficiency: recentEffs.length > 0
        ? recentEffs.reduce((a, b) => a + b, 0) / recentEffs.length
        : null,
      curriculum: {
        enabled: this.config.curriculum,
        program_idx: this.program_idx,
        program1_completed: this.program1_completed,
        program1_completed_time: this.program1_completed_time,
        program1_completed_day: this.program1_completed_day,
        class_idx: this.class_idx,
        num_classes: curve.length,
        graduated: this.graduated,
        class_x: cur.x,
        class_mean_dist: this.program_idx === 1 ? cur.dist : this.trial_target_dist,
        class_mean_delay: this.program_idx === 2 ? cur.delay : 0.0,
        class_mean_value: cur.value,
        y_unit: this.program_idx === 1 ? 'px' : 's',
        cheese_present: this.cheese_present,
        wait_remaining: this.wait_remaining,
        wait_total: this.wait_total,
        pass_threshold: this.config.pass_threshold,
        pass_rate: winLen > 0 ? winPasses / winLen : 0.0,
        window_len: winLen,
        window_size: this.config.window_size,
        window_passes: winPasses,
        trial_type: this.trial_type,
        trial_target_dist: this.trial_target_dist,
        trial_target_delay: this.trial_target_delay,
        trial_time: this.trial_active_time,
        trial_limit: this.trial_time_limit,
        trial_paused: this.trial_paused,
        total_passes: this.total_passes,
        total_fails: this.total_fails,
        curve_points: curve.map((pt) => ({ ...pt })),
        p1_curve_points: this._p1_curve.map((pt) => ({ ...pt })),
        p2_curve_points: this._p2_curve.map((pt) => ({ ...pt })),
        promotion_history: this.promotion_history.map((p) => ({ ...p })),
        recent_trials: this.recent_trials.map((t) => ({ ...t })),
      },
    };
  }
}
