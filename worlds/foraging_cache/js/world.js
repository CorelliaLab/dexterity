/**
 * Blind Foraging, Carrying & 2x Cache Maturation Test-Bench World (Exact 1-to-1 JS Mirror).
 *
 * Zero-cheat design (iteration of World 01):
 * - Interacts with the agent ONLY via `BlackBoxAgent.step(obs) -> Action`.
 * - Never accesses organism internals, weights, neuromodulators, or sleep flags.
 * - Port contract: `PortConfig(num_actuators=4, num_sensors=7, num_proprio=4)`:
 *     * actuators[4]: [wheel_L, wheel_R, jaw_grip, bite_eat] in [-1, 1]
 *     * sensors[7]:   [food_odor_L, food_odor_R, zone_odor_L, zone_odor_R,
 *                      snout_food_touch, jaw_load_contact, inside_zone_floor]
 *     * proprio[4]:   [v_fwd/max_speed, omega/max_turn, jaw_grip_pos, bite_jaw_pos]
 * - World-side mechanics:
 *     1. Explicit grab (> +0.35), drop (< -0.35), and eat (> +0.35); ONLY eating
 *        delivers absorbed_energy. Carrying applies a 0.70 speed scalar inside world physics.
 *     2. 2x2 grid-cell (120x120 px) maturation zone where wild food never spawns;
 *        unheld food resting there is protected from scavengers and matures to 2x
 *        energy after 1.0 simulated day (150 s).
 *     3. Scavenger decay: unheld food outside the 2x2 zone maintains full value for
 *        0.5 simulated days (75 s) before disappearing (eaten by an unseen animal).
 *     4. Two-Program Parental Logarithmic Curriculum (P1 Distance -> P2 Wait Scarcity).
 */

import { createPortConfig } from '../../../organism/js/interface.js';
import { Mulberry32 } from '../../../organism/js/prng.js';

export function createForagingCacheConfig(overrides = {}) {
  return Object.freeze({
    width: 600.0,
    height: 420.0,
    grid_cell: 60.0,
    body_radius: 14.0,
    nose_offset: 20.0,
    nose_angle: 0.48,
    cheese_radius: 12.0,
    interact_radius: 28.0,
    max_speed: 125.0,
    max_turn: 3.2,
    carry_speed_scale: 0.70,
    scent_lambda: 195.0,
    zone_scent_lambda: 100.0,
    cheese_energy: 0.36,
    mature_multiplier: 2.0,
    day_period_sec: 150.0,
    food_decay_days: 0.5,
    cache_mature_days: 1.0,
    grab_threshold: 0.35,
    drop_threshold: -0.35,
    eat_threshold: 0.35,
    // 2x2 grid-cell maturation zone (120x120 px at top-right cols 8..10, rows 0..2)
    zone_x: 480.0,
    zone_y: 0.0,
    zone_w: 120.0,
    zone_h: 120.0,
    max_foods: 16,
    dt: 1.0 / 60.0,
    seed: 505,

    // Two-Program Parental Logarithmic Curriculum (world-side coaching ONLY!)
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

export class ForagingCacheWorld {
  static PORT_SPEC = createPortConfig({ num_actuators: 4, num_sensors: 7, num_proprio: 4 });

  constructor(config = null) {
    this.config = config || createForagingCacheConfig();
    this._rng = new Mulberry32(this.config.seed);
    this._p1Curve = buildCurriculumCurve(this.config);
    this._p2Curve = buildProgram2Curve(this.config);
    this.reset();
  }

  reset(seed = null) {
    if (seed !== null && seed !== undefined) {
      this._rng = new Mulberry32(seed);
    } else {
      this._rng = new Mulberry32(this.config.seed);
    }

    const c = this.config;
    this._p1Curve = buildCurriculumCurve(c);
    this._p2Curve = buildProgram2Curve(c);
    this.tick = 0;
    this.time = 0.0;
    this._initialPhase = 0.15; // Start mid-morning of Day 0
    this.day_num = 0;
    this.circadian_phase = this._initialPhase;

    // Body state (private to world physics — NEVER exposed to organism!)
    this.x = c.width * 0.5;
    this.y = c.height * 0.5;
    this.theta = this._rng.uniform(-Math.PI, Math.PI);
    this.v_fwd = 0.0;
    this.omega = 0.0;
    this.jaw_grip_pos = 0.0;
    this.bite_jaw_pos = 0.0;

    // Food & carrying state
    this._nextFoodId = 1;
    this.foods = [];
    this.held_food_id = null;
    this.last_event = '';
    this.last_scavenged_pos = null;

    // Parental Curriculum State (world-only — NEVER exposed to organism!)
    this.program_idx = c.start_program === 2 ? 2 : 1;
    this.program1_completed = this.program_idx > 1;
    this.program1_completed_time = null;
    this.program1_completed_day = null;
    this.class_idx = 0;
    this.graduated = false;
    this._classWindow = [];
    this.promotion_history = [];
    this.trial_type = 'standard';
    this.trial_target_dist = c.d_min;
    this.trial_target_delay = 0.0;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 9.0;
    this.trial_paused = false;
    this._stillStreak = 0.0;
    this.total_passes = 0;
    this.total_fails = 0;
    this.recent_trials = [];

    // Wild spawn / Program 2 wait timer
    this.cheese_present = false;
    this.wait_remaining = 0.0;
    this.wait_total = 0.0;
    this._spawnDist = 0.0;
    this._spawnNextWildFood();

    // Latest external world-observable signals
    this.last_actuators = [0.0, 0.0, 0.0, 0.0];
    this.last_sensors = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0];
    this.last_proprio = [0.0, 0.0, 0.0, 0.0];
    this.last_pain = 0.0;
    this.last_absorbed = 0.0;
    this.last_strain = 0.0;

    // World-only external telemetry
    this.captures = 0;
    this.mature_captures = 0;
    this.total_grabs = 0;
    this.total_drops = 0;
    this.cache_deposits = 0;
    this.matured_count = 0;
    this.scavenged_count = 0;
    this.capture_times = [];
    this.capture_durations = [];
    this.capture_efficiencies = [];
    this.wall_bumps = 0;
    this.total_distance = 0.0;
    this.stationary_time = 0.0;
    this._sinceLastCapture = 0.0;
    this._distSinceCapture = 0.0;
    this._wasBumping = false;
    this.trail = [[this.x, this.y]];
  }

  _isInZone(px, py, pad = 0.0) {
    const c = this.config;
    return (
      px >= c.zone_x - pad &&
      px <= c.zone_x + c.zone_w + pad &&
      py >= c.zone_y - pad &&
      py <= c.zone_y + c.zone_h + pad
    );
  }

  _distToZoneRect(px, py) {
    const c = this.config;
    const dx = Math.max(c.zone_x - px, 0.0, px - (c.zone_x + c.zone_w));
    const dy = Math.max(c.zone_y - py, 0.0, py - (c.zone_y + c.zone_h));
    return Math.hypot(dx, dy);
  }

  _getFoodById(foodId) {
    if (foodId === null || foodId === undefined) return null;
    for (let i = 0; i < this.foods.length; i++) {
      if (this.foods[i].id === foodId) return this.foods[i];
    }
    return null;
  }

  _getWildTrialFood() {
    for (let i = 0; i < this.foods.length; i++) {
      if (this.foods[i].is_wild_trial) return this.foods[i];
    }
    return null;
  }

  _activeCurve() {
    return this.program_idx === 1 ? this._p1Curve : this._p2Curve;
  }

  _clampInsideMargin(px, py, margin) {
    const c = this.config;
    return [
      Math.max(margin, Math.min(c.width - margin, px)),
      Math.max(margin, Math.min(c.height - margin, py)),
    ];
  }

  _spawnAtDistance(targetDist) {
    const c = this.config;
    const margin = 38.0;
    const zonePad = c.cheese_radius + 8.0;
    let bestX = margin;
    let bestY = c.height - margin;
    let bestErr = 1e9;

    for (let attempt = 0; attempt < 64; attempt++) {
      const ang = this._rng.uniform(-Math.PI, Math.PI);
      const px = this.x + Math.cos(ang) * targetDist;
      const py = this.y + Math.sin(ang) * targetDist;
      if (
        px >= margin &&
        px <= c.width - margin &&
        py >= margin &&
        py <= c.height - margin &&
        !this._isInZone(px, py, zonePad)
      ) {
        return [px, py];
      }
      const [cx, cy] = this._clampInsideMargin(px, py, margin);
      if (!this._isInZone(cx, cy, zonePad)) {
        const err = Math.abs(Math.hypot(cx - this.x, cy - this.y) - targetDist);
        if (err < bestErr) {
          bestErr = err;
          bestX = cx;
          bestY = cy;
        }
      }
    }

    const corners = [
      [margin, margin],
      [margin, c.height - margin],
      [c.width - margin, c.height - margin],
      [c.width * 0.5, c.height - margin],
    ];
    for (const [cx, cy] of corners) {
      if (!this._isInZone(cx, cy, zonePad)) {
        const err = Math.abs(Math.hypot(cx - this.x, cy - this.y) - targetDist);
        if (err < bestErr) {
          bestErr = err;
          bestX = cx;
          bestY = cy;
        }
      }
    }
    return [bestX, bestY];
  }

  _sampleProgram1Distance() {
    const c = this.config;
    const cur = this._p1Curve[this.class_idx];
    const mu = cur.dist;
    const sigma = Math.max(6.0, c.variance_frac * mu);

    const u = this._rng.nextFloat();
    if (this.class_idx > 0 && u < c.curveball_prob) {
      const hi = Math.max(c.d_min + 8.0, 0.55 * mu);
      const d = this._rng.uniform(c.d_min, hi);
      return [d, 'curveball'];
    }
    if (this.class_idx < this._p1Curve.length - 1 && u < c.curveball_prob + c.zinger_prob) {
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
    const cur = this._p2Curve[this.class_idx];
    const mu = cur.delay;
    const sigma = mu > 0.0 ? Math.max(2.0, c.variance_frac * mu) : 0.0;

    const u = this._rng.nextFloat();
    if (this.class_idx > 0 && u < c.curveball_prob) {
      const hi = Math.max(c.p2_delay_min + 5.0, 0.55 * mu);
      const delay = this._rng.uniform(c.p2_delay_min, hi);
      return [delay, 'curveball'];
    }
    if (this.class_idx < this._p2Curve.length - 1 && u < c.curveball_prob + c.zinger_prob) {
      const lo = Math.min(c.p2_delay_max, mu + 45.0);
      const hi = Math.min(c.p2_delay_max, mu + 120.0);
      const delay = this._rng.uniform(lo, Math.max(lo, hi));
      return [delay, 'zinger'];
    }

    if (mu <= 0.0) return [0.0, 'standard'];
    let delay = mu + this._rng.gaussian() * sigma;
    delay = Math.max(c.p2_delay_min, Math.min(c.p2_delay_max, delay));
    return [delay, 'standard'];
  }

  _placeWildFoodNow(targetDist) {
    const c = this.config;
    const [fx, fy] = this._spawnAtDistance(targetDist);
    if (this.foods.length >= c.max_foods) {
      for (let i = 0; i < this.foods.length; i++) {
        if (!this.foods[i].held && !this.foods[i].is_wild_trial) {
          this.foods.splice(i, 1);
          break;
        }
      }
    }

    const item = {
      id: this._nextFoodId,
      x: fx,
      y: fy,
      is_wild_trial: true,
      held: false,
      in_cache_zone: false,
      outside_age: 0.0,
      cache_age: 0.0,
      is_mature: false,
    };
    this._nextFoodId += 1;
    this.foods.push(item);

    this.cheese_present = true;
    this.wait_remaining = 0.0;
    this.wait_total = 0.0;
    const actualD = Math.hypot(fx - this.x, fy - this.y);
    this._spawnDist = Math.max(actualD, 1.0);
    this.trial_target_dist = actualD;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 10.0 + actualD / 20.0;
    this.trial_paused = false;
    this._stillStreak = 0.0;
    this._distSinceCapture = 0.0;
    this._sinceLastCapture = 0.0;
  }

  _spawnNextWildFood() {
    const c = this.config;
    if (!c.curriculum) {
      this.trial_type = 'random';
      this.trial_target_delay = 0.0;
      const d = this._rng.uniform(165.0, 430.0);
      this._placeWildFoodNow(d);
      return;
    }

    if (this.program_idx === 1) {
      const [targetD, ttype] = this._sampleProgram1Distance();
      this.trial_type = ttype;
      this.trial_target_delay = 0.0;
      this._placeWildFoodNow(targetD);
    } else {
      const [delay, ttype] = this._sampleProgram2Delay();
      this.trial_type = ttype;
      this.trial_target_delay = delay;
      if (delay <= 0.05) {
        const d = this._rng.uniform(c.p2_min_dist, c.p2_max_dist);
        this._placeWildFoodNow(d);
      } else {
        this.cheese_present = false;
        this.wait_remaining = delay;
        this.wait_total = delay;
        this.trial_active_time = 0.0;
        this.trial_paused = false;
        this._stillStreak = 0.0;
      }
    }
  }

  _recordTrialOutcome(passed) {
    const c = this.config;
    if (!c.curriculum) return;

    if (passed) this.total_passes += 1;
    else this.total_fails += 1;

    const curve = this._activeCurve();
    const trialVal = this.program_idx === 2 ? this.trial_target_delay : this.trial_target_dist;
    this.recent_trials.push({
      program_idx: this.program_idx,
      class_idx: this.class_idx,
      x: curve[this.class_idx].x,
      dist: this.trial_target_dist,
      delay: this.trial_target_delay,
      value: trialVal,
      trial_type: this.trial_type,
      passed,
      time: this.time,
      day: this.day_num,
    });
    if (this.recent_trials.length > 40) this.recent_trials.shift();

    this._classWindow.push(passed ? 1 : 0);
    if (this._classWindow.length > c.window_size) this._classWindow.shift();

    if (this._classWindow.length >= c.min_trials_promote) {
      let sum = 0;
      for (let i = 0; i < this._classWindow.length; i++) sum += this._classWindow[i];
      const rate = sum / this._classWindow.length;
      if (rate >= c.pass_threshold) {
        if (this.class_idx < curve.length - 1) {
          this.promotion_history.push({
            program_idx: this.program_idx,
            from_class: this.class_idx,
            to_class: this.class_idx + 1,
            time: this.time,
            day: this.day_num,
            pass_rate: rate,
          });
          this.class_idx += 1;
          this._classWindow = [];
        } else if (this.program_idx === 1) {
          this.program1_completed = true;
          this.program1_completed_time = this.time;
          this.program1_completed_day = this.day_num;
          this.promotion_history.push({
            program_idx: 1,
            from_class: this.class_idx,
            to_class: 0,
            to_program: 2,
            time: this.time,
            day: this.day_num,
            pass_rate: rate,
          });
          this.program_idx = 2;
          this.class_idx = 0;
          this._classWindow = [];
          this.recent_trials = [];
        } else if (!this.graduated) {
          this.graduated = true;
          this.promotion_history.push({
            program_idx: 2,
            from_class: this.class_idx,
            to_class: this.class_idx,
            time: this.time,
            day: this.day_num,
            pass_rate: rate,
            graduated: true,
          });
        }
      }
    }
  }

  _nosePositions() {
    const c = this.config;
    const la = this.theta - c.nose_angle;
    const ra = this.theta + c.nose_angle;
    return [
      [this.x + Math.cos(la) * c.nose_offset, this.y + Math.sin(la) * c.nose_offset],
      [this.x + Math.cos(ra) * c.nose_offset, this.y + Math.sin(ra) * c.nose_offset],
    ];
  }

  _computeSensors() {
    const c = this.config;
    const [[lx, ly], [rx, ry]] = this._nosePositions();

    let invL = 1.0;
    let invR = 1.0;
    let touchFood = 0.0;
    for (let i = 0; i < this.foods.length; i++) {
      const f = this.foods[i];
      if (f.held) continue;
      const dl = Math.hypot(lx - f.x, ly - f.y);
      const dr = Math.hypot(rx - f.x, ry - f.y);
      const boost = f.is_mature ? 1.25 : 1.0;
      const cl = Math.min(0.995, boost * Math.exp(-dl / c.scent_lambda));
      const cr = Math.min(0.995, boost * Math.exp(-dr / c.scent_lambda));
      invL *= 1.0 - cl;
      invR *= 1.0 - cr;
      if (Math.hypot(this.x - f.x, this.y - f.y) <= c.interact_radius) {
        touchFood = 1.0;
      }
    }

    const foodOdorL = 1.0 - invL;
    const foodOdorR = 1.0 - invR;

    const zdl = this._distToZoneRect(lx, ly);
    const zdr = this._distToZoneRect(rx, ry);
    const zoneOdorL = 0.65 * Math.exp(-zdl / c.zone_scent_lambda);
    const zoneOdorR = 0.65 * Math.exp(-zdr / c.zone_scent_lambda);

    const jawLoad = this.held_food_id !== null ? 1.0 : 0.0;
    const insideZone = this._isInZone(this.x, this.y) ? 1.0 : 0.0;

    return [
      foodOdorL,
      foodOdorR,
      zoneOdorL,
      zoneOdorR,
      touchFood,
      jawLoad,
      insideZone,
    ];
  }

  step(agent) {
    const c = this.config;
    const dt = c.dt;

    const obs = {
      dt,
      sensors: this._computeSensors(),
      proprio: [
        this.v_fwd / c.max_speed,
        this.omega / c.max_turn,
        this.jaw_grip_pos,
        this.bite_jaw_pos,
      ],
      absorbed_energy: this.last_absorbed,
      pain: this.last_pain,
      damage: 0.0,
      strain: this.last_strain,
      circadian_phase: this.circadian_phase,
    };
    this.last_sensors = obs.sensors.slice();
    this.last_proprio = obs.proprio.slice();

    const action = agent.step(obs);
    const u0 = Math.max(-1.0, Math.min(1.0, Number(action.actuators[0])));
    const u1 = Math.max(-1.0, Math.min(1.0, Number(action.actuators[1])));
    const uGrip = Math.max(-1.0, Math.min(1.0, Number(action.actuators[2])));
    const uEat = Math.max(-1.0, Math.min(1.0, Number(action.actuators[3])));
    this.last_actuators = [u0, u1, uGrip, uEat];

    // 1. Locomotion dynamics (world-side 0.7x carry speed scalar when holding food!)
    const isCarrying = this.held_food_id !== null;
    const speedMult = isCarrying ? c.carry_speed_scale : 1.0;
    const vCmd = 0.5 * (u0 + u1) * c.max_speed * speedMult;
    const omegaCmd = 0.5 * (u1 - u0) * c.max_turn;

    const alphaV = 1.0 - Math.exp(-dt / 0.07);
    this.v_fwd += (vCmd - this.v_fwd) * alphaV;
    this.omega += (omegaCmd - this.omega) * alphaV;
    const alphaJaw = 1.0 - Math.exp(-dt / 0.08);
    this.jaw_grip_pos += (uGrip - this.jaw_grip_pos) * alphaJaw;
    this.bite_jaw_pos += (uEat - this.bite_jaw_pos) * alphaJaw;

    const twoPi = 2.0 * Math.PI;
    this.theta = ((((this.theta + this.omega * dt + Math.PI) % twoPi) + twoPi) % twoPi) - Math.PI;
    const prevX = this.x;
    const prevY = this.y;
    let nx = this.x + Math.cos(this.theta) * this.v_fwd * dt;
    let ny = this.y + Math.sin(this.theta) * this.v_fwd * dt;

    // Wall collision & nociceptive pain
    const r = c.body_radius;
    let bumped = false;
    if (nx < r) {
      nx = r;
      bumped = true;
    } else if (nx > c.width - r) {
      nx = c.width - r;
      bumped = true;
    }
    if (ny < r) {
      ny = r;
      bumped = true;
    } else if (ny > c.height - r) {
      ny = c.height - r;
      bumped = true;
    }

    this.x = nx;
    this.y = ny;
    const moved = Math.hypot(this.x - prevX, this.y - prevY);
    this.total_distance += moved;
    this._distSinceCapture += moved;
    this._sinceLastCapture += dt;

    if (moved < 0.08) {
      this.stationary_time += dt;
      this._stillStreak += dt;
    } else {
      this._stillStreak = 0.0;
    }

    let pain = 0.0;
    if (bumped) {
      const speedRatio = Math.abs(this.v_fwd) / c.max_speed;
      pain = Math.max(0.30, Math.min(1.0, 0.30 + 0.55 * speedRatio));
      this.v_fwd *= -0.15;
      if (!this._wasBumping) this.wall_bumps += 1;
    }
    this._wasBumping = bumped;

    // Update carried food coordinates right in front of snout
    let heldFood = this._getFoodById(this.held_food_id);
    if (heldFood !== null) {
      const carryDist = c.body_radius + 8.0;
      heldFood.x = Math.max(14.0, Math.min(c.width - 14.0, this.x + Math.cos(this.theta) * carryDist));
      heldFood.y = Math.max(14.0, Math.min(c.height - 14.0, this.y + Math.sin(this.theta) * carryDist));
    }

    // 2. Explicit Oral Effectors: EAT (> +0.35), GRAB (> +0.35), DROP (< -0.35)
    let absorbed = 0.0;
    let needNextWild = false;
    this.last_event = '';

    // 2a. EAT takes priority over grab if both are active
    if (uEat > c.eat_threshold) {
      let targetEat = heldFood;
      if (targetEat === null) {
        let bestScore = 1e9;
        for (let i = 0; i < this.foods.length; i++) {
          const f = this.foods[i];
          if (f.held) continue;
          const dF = Math.hypot(this.x - f.x, this.y - f.y);
          if (dF <= c.interact_radius) {
            const score = dF - (f.is_mature ? 1000.0 : 0.0);
            if (score < bestScore) {
              bestScore = score;
              targetEat = f;
            }
          }
        }
      }

      if (targetEat !== null) {
        const energy = c.cheese_energy * (targetEat.is_mature ? c.mature_multiplier : 1.0);
        absorbed = energy;
        const wasWild = targetEat.is_wild_trial;
        const wasMature = targetEat.is_mature;
        if (targetEat.id === this.held_food_id) {
          this.held_food_id = null;
          heldFood = null;
        }
        this.foods = this.foods.filter((f) => f.id !== targetEat.id);

        this.captures += 1;
        if (wasMature) {
          this.mature_captures += 1;
          this.last_event = 'ate_2x';
        } else {
          this.last_event = 'ate_1x';
        }

        this.capture_times.push(this.time);
        this.capture_durations.push(this._sinceLastCapture);
        const eff = Math.min(1.0, this._spawnDist / Math.max(this._distSinceCapture, this._spawnDist));
        this.capture_efficiencies.push(eff);

        if (wasWild) {
          this.cheese_present = false;
          if (c.curriculum) {
            const passed = this.trial_active_time <= this.trial_time_limit;
            this._recordTrialOutcome(passed);
          }
          needNextWild = true;
        } else {
          this._distSinceCapture = 0.0;
          this._sinceLastCapture = 0.0;
        }
      }
    }

    // 2b. GRAB / DROP (strictly ZERO reward!)
    if (absorbed === 0.0) {
      if (heldFood === null && uGrip > c.grab_threshold) {
        let bestD = 1e9;
        let targetGrab = null;
        for (let i = 0; i < this.foods.length; i++) {
          const f = this.foods[i];
          if (f.held) continue;
          const dF = Math.hypot(this.x - f.x, this.y - f.y);
          if (dF <= c.interact_radius && dF < bestD) {
            bestD = dF;
            targetGrab = f;
          }
        }
        if (targetGrab !== null) {
          targetGrab.held = true;
          targetGrab.in_cache_zone = false;
          if (!targetGrab.is_mature) targetGrab.cache_age = 0.0;
          this.held_food_id = targetGrab.id;
          heldFood = targetGrab;
          this.total_grabs += 1;
          this.last_event = 'grabbed';
        }
      } else if (heldFood !== null && uGrip < c.drop_threshold) {
        const dropX = Math.max(18.0, Math.min(c.width - 18.0, this.x + Math.cos(this.theta) * c.nose_offset));
        const dropY = Math.max(18.0, Math.min(c.height - 18.0, this.y + Math.sin(this.theta) * c.nose_offset));
        heldFood.x = dropX;
        heldFood.y = dropY;
        heldFood.held = false;
        const inZ = this._isInZone(dropX, dropY);
        heldFood.in_cache_zone = inZ;
        this.held_food_id = null;
        this.total_drops += 1;
        this.last_event = inZ ? 'cached' : 'dropped';

        if (inZ) {
          this.cache_deposits += 1;
          if (heldFood.is_wild_trial) {
            heldFood.is_wild_trial = false;
            this.cheese_present = false;
            if (c.curriculum) {
              const passed = this.trial_active_time <= this.trial_time_limit;
              this._recordTrialOutcome(passed);
            }
            needNextWild = true;
          }
        }
      }
    }

    // 3. Food Decay (0.5d outside zone) & Maturation (1.0d inside 2x2 zone)
    const decayLimit = c.food_decay_days * c.day_period_sec;
    const matureLimit = c.cache_mature_days * c.day_period_sec;
    const surviving = [];
    for (let i = 0; i < this.foods.length; i++) {
      const f = this.foods[i];
      if (f.held) {
        surviving.push(f);
        continue;
      }
      f.in_cache_zone = this._isInZone(f.x, f.y);
      if (f.in_cache_zone) {
        if (!f.is_mature) {
          f.cache_age += dt;
          if (f.cache_age >= matureLimit) {
            f.is_mature = true;
            this.matured_count += 1;
            if (!this.last_event) this.last_event = 'matured_2x';
          }
        }
        surviving.push(f);
      } else {
        f.outside_age += dt;
        if (f.outside_age >= decayLimit) {
          this.scavenged_count += 1;
          this.last_scavenged_pos = [f.x, f.y, this.time];
          if (!this.last_event) this.last_event = 'scavenged';
          if (f.is_wild_trial) {
            this.cheese_present = false;
            if (c.curriculum) this._recordTrialOutcome(false);
            needNextWild = true;
          }
        } else {
          surviving.push(f);
        }
      }
    }
    this.foods = surviving;

    // 4. Wild Spawn / Program 2 Scarcity Countdown & Active Trial Clock
    if (needNextWild) {
      this._spawnNextWildFood();
    } else if (!this.cheese_present) {
      this.wait_remaining = Math.max(0.0, this.wait_remaining - dt);
      if (this.wait_remaining <= 0.0) {
        const d = this._rng.uniform(c.p2_min_dist, c.p2_max_dist);
        this._placeWildFoodNow(d);
      }
    } else {
      if (this._stillStreak >= 0.40) {
        this.trial_paused = true;
      } else {
        this.trial_paused = false;
        this.trial_active_time += dt;
      }
    }

    // 5. Effort strain, diurnal clock & Day 0+ counter
    this.last_pain = pain;
    this.last_absorbed = absorbed;
    const carryStrain = this.held_food_id !== null ? 0.04 : 0.0;
    this.last_strain = Math.min(
      1.0,
      0.08 * (u0 * u0 + u1 * u1) +
        0.03 * (uGrip * uGrip + uEat * uEat) +
        carryStrain +
        (bumped ? 0.25 : 0.0),
    );

    this.tick += 1;
    this.time += dt;
    const totalDays = this._initialPhase + this.time / c.day_period_sec;
    this.day_num = Math.floor(totalDays);
    this.circadian_phase = totalDays - this.day_num;

    if (this.tick % 4 === 0) {
      this.trail.push([this.x, this.y]);
      if (this.trail.length > 220) this.trail.shift();
    }

    return this.telemetry();
  }

  telemetry() {
    const c = this.config;
    const nCap = this.capture_efficiencies.length;
    let sumEff = 0.0;
    let sumDur = 0.0;
    for (let i = 0; i < nCap; i++) {
      sumEff += this.capture_efficiencies[i];
      sumDur += this.capture_durations[i];
    }
    const recentSlice = this.capture_efficiencies.slice(-10);
    let recentSum = 0.0;
    for (let i = 0; i < recentSlice.length; i++) recentSum += recentSlice[i];
    const recentEff = recentSlice.length > 0 ? recentSum / recentSlice.length : 0.0;

    const winLen = this._classWindow.length;
    let winPasses = 0;
    for (let i = 0; i < winLen; i++) winPasses += this._classWindow[i];
    const passRate = winLen > 0 ? winPasses / winLen : 0.0;
    const curve = this._activeCurve();
    const decaySec = c.food_decay_days * c.day_period_sec;
    const matureSec = c.cache_mature_days * c.day_period_sec;
    let cachedNow = 0;
    let matureNow = 0;
    for (let i = 0; i < this.foods.length; i++) {
      const f = this.foods[i];
      if (!f.held && f.in_cache_zone) cachedNow += 1;
      if (!f.held && f.is_mature) matureNow += 1;
    }
    const wildFood = this._getWildTrialFood();

    return {
      tick: this.tick,
      time: this.time,
      day: this.day_num,
      circadian_phase: this.circadian_phase,
      pose: [this.x, this.y, this.theta],
      velocity: [this.v_fwd, this.omega],
      held_food_id: this.held_food_id,
      carrying: this.held_food_id !== null,
      foods: this.foods.map((f) => ({
        id: f.id,
        x: f.x,
        y: f.y,
        is_wild_trial: f.is_wild_trial,
        held: f.held,
        in_cache_zone: f.in_cache_zone,
        outside_age: f.outside_age,
        outside_frac: Math.min(1.0, f.outside_age / decaySec),
        cache_age: f.cache_age,
        cache_frac: Math.min(1.0, f.cache_age / matureSec),
        is_mature: f.is_mature,
      })),
      zone: {
        x: c.zone_x,
        y: c.zone_y,
        w: c.zone_w,
        h: c.zone_h,
      },
      cheese_present: this.cheese_present,
      cheese: wildFood !== null ? [wildFood.x, wildFood.y] : null,
      wait_remaining: this.wait_remaining,
      wait_total: this.wait_total,
      actuators: this.last_actuators.slice(),
      sensors: this.last_sensors.slice(),
      proprio: this.last_proprio.slice(),
      pain: this.last_pain,
      absorbed_energy: this.last_absorbed,
      last_event: this.last_event,
      captures: this.captures,
      mature_captures: this.mature_captures,
      total_grabs: this.total_grabs,
      total_drops: this.total_drops,
      cache_deposits: this.cache_deposits,
      matured_count: this.matured_count,
      scavenged_count: this.scavenged_count,
      cached_now: cachedNow,
      mature_now: matureNow,
      wall_bumps: this.wall_bumps,
      total_distance: this.total_distance,
      stationary_time: this.stationary_time,
      mean_efficiency: nCap > 0 ? sumEff / nCap : 0.0,
      recent_efficiency: recentEff,
      mean_capture_time: nCap > 0 ? sumDur / nCap : 0.0,
      curriculum: {
        enabled: c.curriculum,
        program_idx: this.program_idx,
        program1_completed: this.program1_completed,
        program1_completed_time: this.program1_completed_time,
        program1_completed_day: this.program1_completed_day,
        class_idx: this.class_idx,
        num_classes: curve.length,
        class_x: curve[this.class_idx].x,
        class_mean_dist: this.program_idx === 1 ? this._p1Curve[this.class_idx].dist : 0.0,
        class_mean_delay: this.program_idx === 2 ? this._p2Curve[this.class_idx].delay : 0.0,
        class_mean_value: curve[this.class_idx].value,
        graduated: this.graduated,
        waiting: !this.cheese_present,
        wait_remaining: this.wait_remaining,
        wait_total: this.wait_total,
        trial_type: this.trial_type,
        trial_target_dist: this.trial_target_dist,
        trial_target_delay: this.trial_target_delay,
        trial_active_time: this.trial_active_time,
        trial_time_limit: this.trial_time_limit,
        trial_paused: this.trial_paused,
        window_passes: winPasses,
        window_len: winLen,
        window_size: c.window_size,
        min_trials_promote: c.min_trials_promote,
        pass_rate: passRate,
        pass_threshold: c.pass_threshold,
        total_passes: this.total_passes,
        total_fails: this.total_fails,
        curve_points: curve,
        p1_curve: this._p1Curve,
        p2_curve: this._p2Curve,
        recent_trials: this.recent_trials.slice(),
        promotions: this.promotion_history.slice(),
      },
    };
  }
}
