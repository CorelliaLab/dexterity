/**
 * Blind Coached Caching & Accelerated Seasonal Ecology World (Demo 03 — Exact 1-to-1 JS Mirror).
 *
 * Implements the Paper 13 world-side coaching curriculum strictly behind the
 * zero-cheat `BlackBoxAgent` interface (`PortConfig(M=4, K=7, P=4)`) without
 * modifying the organism:
 * - Hierarchy: Coaching -> Curriculum -> Classes (1..3) -> Lessons (0..N-1) -> Phase 4 Wild Seasons
 * - Modes (Paper 13 §5.1 Ablation Arms):
 *     * `coached_knee` (Arm B — default): Knee-stopped logarithmic coaching (x_stop = 0.48, y_stop = 0.719)
 *     * `coached_asymptote` (Arm C — control): Full flat-asymptote curve (y = 1.0)
 *     * `wild_baseline` (Arm A — baseline): Immediate Phase 4 seasonal wild ecology (zero coaching)
 * - LIMA Humane Hierarchy: `Observation.pain` reserved exclusively for physical wall collisions.
 */

import { createPortConfig } from '../../../organism/js/interface.js';
import { Mulberry32 } from '../../../organism/js/prng.js';

export function normalizedLogKnee(logK = 0.08, xMax = 100.0) {
  const alpha = Math.max(1e-6, logK * xMax);
  const lnTerm = Math.log(1.0 + alpha);
  const xTilde = (1.0 / lnTerm) - (1.0 / alpha);
  const yStar = Math.log(1.0 + alpha * xTilde) / lnTerm;
  return [xTilde, yStar];
}

export function createCoachedCachingConfig(overrides = {}) {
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
    zone_scent_lambda: 195.0,
    cheese_energy: 0.36,
    mature_multiplier: 2.0,
    day_period_sec: 150.0,
    food_decay_days: 0.5,
    cache_mature_days: 1.0,
    grab_threshold: 0.35,
    drop_threshold: -0.35,
    eat_threshold: 0.35,

    // Full 2x2 ecological cache region (top-right cols 8..10, rows 0..2)
    full_zone_x: 480.0,
    full_zone_y: 0.0,
    full_zone_w: 120.0,
    full_zone_h: 120.0,
    max_foods: 16,
    dt: 1.0 / 60.0,
    seed: 505,

    // Paper 13 Curriculum Mode: "coached_knee" | "coached_asymptote" | "wild_baseline"
    mode: 'coached_knee',
    start_phase: 1,

    // Knee-Stopped Logarithmic Geometry (Paper 13 §1.3)
    x_max: 100.0,
    log_k: 0.08,
    spacing_power: 1.85,
    knee_stop_frac: 0.48,

    // Class Lesson Counts & Wilson 85%-Rule Mastery Gate (75% floor)
    c1_lessons: 6,
    c2_lessons: 6,
    c3_lessons: 5,
    pass_threshold: 0.75,
    window_size: 8,
    min_trials_promote: 4,
    variance_frac: 0.08,
    curveball_prob: 0.15,
    zinger_prob: 0.10,

    // Class 1: Anchored Feed Tube Distance Span (px)
    c1_d_min: 30.0,
    c1_d_max: 430.0,

    // Class 2: Caching Mechanics (Burrow-edge distance, bridging treats -> fade)
    c2_pad_d_min: 20.0,
    c2_pad_d_max: 220.0,
    c2_pickup_crumb: 0.06,
    c2_deposit_treat: 0.22,
    c2_sealed_early_lessons: 5,
    c2_drop_timeout_sec: 2.5,

    // Class 3: Pure-Ecology Abundance Burst + Mild Gap Span (seconds)
    c3_gap_min: 12.0,
    c3_gap_max: 110.0,

    // Phase 4: Accelerated Multi-Season Wild Ecology (Summer <-> Winter)
    summer_days: 2.5,
    winter_days: 2.5,
    summer_spawn_interval: 22.0,
    summer_max_wild: 3,
    ...overrides,
  });
}

export function buildLessonCurve(c, numLessons, vMin, vMax, kneeStopped) {
  const denom = Math.log(1.0 + c.log_k * c.x_max);
  const xEnd = kneeStopped ? c.x_max * c.knee_stop_frac : c.x_max;
  const n = Math.max(2, numLessons);
  const pts = [];
  for (let idx = 0; idx < n; idx++) {
    const frac = idx / (n - 1);
    const xVal = xEnd * Math.pow(frac, c.spacing_power);
    const yFrac = Math.log(1.0 + c.log_k * xVal) / denom;
    const val = vMin + (vMax - vMin) * yFrac;
    pts.push({
      lesson_idx: idx,
      x: xVal,
      y_frac: yFrac,
      value: val,
    });
  }
  return pts;
}

export class CoachedCachingWorld {
  static PORT_SPEC = createPortConfig({ num_actuators: 4, num_sensors: 7, num_proprio: 4 });

  constructor(config = null) {
    this.config = config || createCoachedCachingConfig();
    this._rng = new Mulberry32(this.config.seed);
    this._buildCurves();
    this.reset();
  }

  _buildCurves() {
    const c = this.config;
    const kneeStopped = c.mode === 'coached_knee';
    this._c1Curve = buildLessonCurve(c, c.c1_lessons, c.c1_d_min, c.c1_d_max, kneeStopped);
    this._c2Curve = buildLessonCurve(c, c.c2_lessons, c.c2_pad_d_min, c.c2_pad_d_max, kneeStopped);
    this._c3Curve = buildLessonCurve(c, c.c3_lessons, c.c3_gap_min, c.c3_gap_max, kneeStopped);
  }

  reset(seed = null) {
    if (seed !== null && seed !== undefined) {
      this._rng = new Mulberry32(seed);
    } else {
      this._rng = new Mulberry32(this.config.seed);
    }

    const c = this.config;
    this._buildCurves();

    this.tick = 0;
    this.time = 0.0;
    this._initialPhase = 0.15;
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

    // Active dynamic cache zone
    this.zone_active = false;
    this.zone_x = c.full_zone_x;
    this.zone_y = c.full_zone_y;
    this.zone_w = c.full_zone_w;
    this.zone_h = c.full_zone_h;

    // Food & carrying state
    this._nextFoodId = 1;
    this.foods = [];
    this.held_food_id = null;
    this.last_event = '';
    this.last_scavenged_pos = null;
    this.last_treat_pos = null;

    // Coaching Curriculum State (world-only — NEVER exposed to organism!)
    if (c.mode === 'wild_baseline') {
      this.phase_idx = 4;
    } else {
      this.phase_idx = Math.max(1, Math.min(4, Math.trunc(c.start_phase)));
    }

    this.lesson_idx = 0;
    this.class_completed_days = { 1: null, 2: null, 3: null };
    this.coaching_graduated = this.phase_idx === 4;
    this.coaching_graduated_day = this.phase_idx === 4 ? 0 : null;
    this._lessonWindow = [];
    this.promotion_history = [];
    this.trial_type = 'standard';
    this.trial_target_val = c.c1_d_min;
    this.trial_target_dist = c.c1_d_min;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 12.0;
    this.trial_paused = false;
    this._stillStreak = 0.0;
    this.total_passes = 0;
    this.total_fails = 0;
    this.recent_trials = [];

    // LIMA Level 5 brief non-painful spawn time-out
    this.timeout_remaining = 0.0;
    this.c3_gap_remaining = 0.0;
    this.c3_gap_total = 0.0;
    this.c3_in_gap = false;
    this.c3_burst_deposited = 0;
    this.c3_burst_eaten = 0;

    // Phase 4 Accelerated Seasonal Ecology State
    this.season_name = 'summer';
    this.season_cycle = 1;
    this.season_elapsed = 0.0;
    this._summerSpawnCd = 0.0;
    this.wild_start_time = this.phase_idx === 4 ? 0.0 : null;
    this.wild_start_day = this.phase_idx === 4 ? 0 : null;

    // Latest external world-observable signals
    this.last_actuators = [0.0, 0.0, 0.0, 0.0];
    this.last_sensors = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0];
    this.last_proprio = [0.0, 0.0, 0.0, 0.0];
    this.last_pain = 0.0;
    this.last_absorbed = 0.0;
    this.last_strain = 0.0;

    // External Telemetry
    this.captures = 0;
    this.mature_captures = 0;
    this.total_grabs = 0;
    this.total_drops = 0;
    this.cache_deposits = 0;
    this.post_fade_deposits = 0;
    this.matured_count = 0;
    this.scavenged_count = 0;
    this.bridge_treats_given = 0;
    this.pickup_crumbs_given = 0;
    this.summer_eaten = 0;
    this.summer_cached = 0;
    this.winter_eaten = 0;
    this.winter_mature_eaten = 0;
    this.winter_energy_total = 0.0;
    this.winter_energy_from_mature = 0.0;
    this.capture_times = [];
    this.capture_durations = [];
    this.capture_efficiencies = [];
    this.wall_bumps = 0;
    this.total_distance = 0.0;
    this.stationary_time = 0.0;
    this._spawnDist = 30.0;
    this._sinceLastCapture = 0.0;
    this._distSinceCapture = 0.0;
    this._wasBumping = false;
    this.trail = [[this.x, this.y]];

    this._enterCurrentPhaseSetup();
  }

  _activeCurve() {
    if (this.phase_idx === 1) return this._c1Curve;
    if (this.phase_idx === 2) return this._c2Curve;
    return this._c3Curve;
  }

  _currentC2Schedule() {
    const c = this.config;
    const idx = this.lesson_idx;
    const n = Math.max(2, c.c2_lessons);
    const frac = idx / (n - 1);

    let crumb = 0.0;
    if (idx <= 1) crumb = c.c2_pickup_crumb;
    else if (idx === 2) crumb = c.c2_pickup_crumb * 0.5;

    let treatProb = 1.0;
    if (idx >= n - 1) treatProb = 0.0;
    else if (idx === n - 2) treatProb = 0.25;
    else if (idx === n - 3) treatProb = 0.50;
    else if (idx === n - 4) treatProb = 0.75;
    else treatProb = 1.0;

    const useFull2x2 = idx >= 2;
    const matDays = Math.min(1.0, 0.10 + 0.90 * Math.pow(frac, 1.35));
    const sealedRaw = idx < c.c2_sealed_early_lessons;
    const scavengerOn = idx >= Math.max(2, n - 2);
    const foodD = 42.0 + 135.0 * frac;

    return {
      pickup_crumb: crumb,
      deposit_treat: treatProb > 0.0 ? c.c2_deposit_treat : 0.0,
      deposit_treat_prob: treatProb,
      use_full_2x2: useFull2x2,
      mature_sec: matDays * c.day_period_sec,
      sealed_raw: sealedRaw,
      scavenger_on: scavengerOn,
      food_dist: foodD,
    };
  }

  _currentMatureSec() {
    const c = this.config;
    if (this.phase_idx === 2) return this._currentC2Schedule().mature_sec;
    return c.cache_mature_days * c.day_period_sec;
  }

  _scavengerActive() {
    if (this.phase_idx === 1) return false;
    if (this.phase_idx === 2) return this._currentC2Schedule().scavenger_on;
    return true;
  }

  _treatsFaded() {
    if (this.phase_idx >= 3) return true;
    if (this.phase_idx === 2) return this._currentC2Schedule().deposit_treat_prob <= 0.0;
    return false;
  }

  _isInZone(px, py, pad = 0.0) {
    if (!this.zone_active) return false;
    return (
      px >= this.zone_x - pad &&
      px <= this.zone_x + this.zone_w + pad &&
      py >= this.zone_y - pad &&
      py <= this.zone_y + this.zone_h + pad
    );
  }

  _distToZoneRect(px, py) {
    if (!this.zone_active) return 1e9;
    const dx = Math.max(this.zone_x - px, 0.0, px - (this.zone_x + this.zone_w));
    const dy = Math.max(this.zone_y - py, 0.0, py - (this.zone_y + this.zone_h));
    return Math.hypot(dx, dy);
  }

  _getFoodById(foodId) {
    if (foodId === null || foodId === undefined) return null;
    for (let i = 0; i < this.foods.length; i++) {
      if (this.foods[i].id === foodId) return this.foods[i];
    }
    return null;
  }

  _getTrialFood() {
    for (let i = 0; i < this.foods.length; i++) {
      if (this.foods[i].is_trial_food) return this.foods[i];
    }
    return null;
  }

  _clampInsideMargin(px, py, margin) {
    const c = this.config;
    return [
      Math.max(margin, Math.min(c.width - margin, px)),
      Math.max(margin, Math.min(c.height - margin, py)),
    ];
  }

  _spawnAtDistance(refX, refY, targetDist, avoidZone = true) {
    const c = this.config;
    const margin = 38.0;
    const zonePad = c.cheese_radius + 10.0;
    let bestX = margin;
    let bestY = c.height - margin;
    let bestErr = 1e9;

    for (let attempt = 0; attempt < 64; attempt++) {
      const ang = this._rng.uniform(-Math.PI, Math.PI);
      const px = refX + Math.cos(ang) * targetDist;
      const py = refY + Math.sin(ang) * targetDist;
      const inBounds = px >= margin && px <= c.width - margin && py >= margin && py <= c.height - margin;
      const zoneOk = !avoidZone || !this._isInZone(px, py, zonePad);
      if (inBounds && zoneOk) return [px, py];
      const [cx, cy] = this._clampInsideMargin(px, py, margin);
      if (!avoidZone || !this._isInZone(cx, cy, zonePad)) {
        const err = Math.abs(Math.hypot(cx - refX, cy - refY) - targetDist);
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
      if (!avoidZone || !this._isInZone(cx, cy, zonePad)) {
        const err = Math.abs(Math.hypot(cx - refX, cy - refY) - targetDist);
        if (err < bestErr) {
          bestErr = err;
          bestX = cx;
          bestY = cy;
        }
      }
    }
    return [bestX, bestY];
  }

  _sampleLessonValue(vMin, vMax, floorSigma) {
    const c = this.config;
    const curve = this._activeCurve();
    const cur = curve[this.lesson_idx];
    const mu = cur.value;
    const sigma = Math.max(floorSigma, c.variance_frac * mu);

    const u = this._rng.nextFloat();
    if (this.lesson_idx > 0 && u < c.curveball_prob) {
      const hi = Math.max(vMin + floorSigma, 0.58 * mu);
      return [this._rng.uniform(vMin, hi), 'curveball'];
    }
    if (this.lesson_idx > 0 && u >= c.curveball_prob && u < c.curveball_prob + c.zinger_prob) {
      const lo = Math.min(vMax, mu + 0.16 * (vMax - vMin));
      const hi = Math.min(vMax, mu + 0.34 * (vMax - vMin));
      return [this._rng.uniform(lo, Math.max(lo, hi)), 'zinger'];
    }

    const val = mu + this._rng.gaussian() * sigma;
    return [Math.max(vMin, Math.min(vMax, val)), 'standard'];
  }

  _addFood(fx, fy, isTrialFood = false, anchored = false, sealedRaw = false) {
    const c = this.config;
    if (this.foods.length >= c.max_foods) {
      for (let i = 0; i < this.foods.length; i++) {
        if (!this.foods[i].held && !this.foods[i].is_trial_food) {
          this.foods.splice(i, 1);
          break;
        }
      }
    }
    const item = {
      id: this._nextFoodId,
      x: fx,
      y: fy,
      is_trial_food: isTrialFood,
      anchored,
      sealed_raw: sealedRaw,
      held: false,
      in_cache_zone: false,
      outside_age: 0.0,
      cache_age: 0.0,
      is_mature: false,
      crumb_claimed: false,
      release_cd: 0.0,
      was_cached: false,
    };
    this._nextFoodId += 1;
    this.foods.push(item);
    return item;
  }

  _enterCurrentPhaseSetup() {
    const c = this.config;
    this.held_food_id = null;
    this.foods = [];
    this.timeout_remaining = 0.0;
    this.c3_in_gap = false;
    this.c3_gap_remaining = 0.0;
    this.c3_gap_total = 0.0;

    if (this.phase_idx === 1) {
      this.zone_active = false;
      this._spawnClass1Trial();
    } else if (this.phase_idx === 2) {
      this.x = c.full_zone_x - 45.0;
      this.y = c.full_zone_y + c.grid_cell * 2.1;
      this.trail = [[this.x, this.y]];
      this._spawnClass2Trial();
    } else if (this.phase_idx === 3) {
      this.zone_active = true;
      this.zone_x = c.full_zone_x;
      this.zone_y = c.full_zone_y;
      this.zone_w = c.full_zone_w;
      this.zone_h = c.full_zone_h;
      this._spawnClass3Burst();
    } else {
      this.zone_active = true;
      this.zone_x = c.full_zone_x;
      this.zone_y = c.full_zone_y;
      this.zone_w = c.full_zone_w;
      this.zone_h = c.full_zone_h;
      this.season_name = 'summer';
      this.season_cycle = 1;
      this.season_elapsed = 0.0;
      this._summerSpawnCd = 0.0;
      if (this.wild_start_time === null) {
        this.wild_start_time = this.time;
        this.wild_start_day = this.day_num;
      }
      this._spawnWildSummerFood();
      this._spawnWildSummerFood();
    }
  }

  _spawnClass1Trial() {
    const c = this.config;
    this.zone_active = false;
    this.foods = this.foods.filter((f) => !f.is_trial_food);
    const [targetD, ttype] = this._sampleLessonValue(c.c1_d_min, c.c1_d_max, 6.0);
    const [fx, fy] = this._spawnAtDistance(this.x, this.y, targetD, false);
    this._addFood(fx, fy, true, true, false);
    const actualD = Math.hypot(fx - this.x, fy - this.y);
    this.trial_type = ttype;
    this.trial_target_val = actualD;
    this.trial_target_dist = actualD;
    this._spawnDist = Math.max(actualD, 1.0);
    this.trial_active_time = 0.0;
    this.trial_time_limit = 9.5 + actualD / 22.0;
    this.trial_paused = false;
    this._stillStreak = 0.0;
    this._distSinceCapture = 0.0;
    this._sinceLastCapture = 0.0;
  }

  _spawnClass2Trial() {
    const c = this.config;
    const sched = this._currentC2Schedule();
    this.foods = this.foods.filter((f) => !f.is_trial_food && f.in_cache_zone);
    if (this.foods.length > 1) this.foods = this.foods.slice(-1);
    this.held_food_id = null;

    const [edgeD, ttype] = this._sampleLessonValue(c.c2_pad_d_min, c.c2_pad_d_max, 6.0);

    this.zone_active = true;
    if (sched.use_full_2x2) {
      this.zone_x = c.full_zone_x;
      this.zone_y = c.full_zone_y;
      this.zone_w = c.full_zone_w;
      this.zone_h = c.full_zone_h;
    } else {
      this.zone_x = c.full_zone_x;
      this.zone_y = c.full_zone_y + c.grid_cell;
      this.zone_w = c.grid_cell;
      this.zone_h = c.grid_cell;
    }

    const zcx = this.zone_x + this.zone_w * 0.5;
    const zcy = this.zone_y + this.zone_h * 0.5;
    const margin = 38.0;
    let bestX = Math.max(margin, this.zone_x - edgeD);
    let bestY = zcy;
    let bestErr = 1e9;
    for (let k = 0; k < 80; k++) {
      const ang = this._rng.uniform(Math.PI * 0.48, Math.PI * 1.18);
      const rad = Math.max(this.zone_w, this.zone_h) * 0.5 + edgeD;
      const px = zcx + Math.cos(ang) * rad;
      const py = zcy + Math.sin(ang) * rad;
      if (px >= margin && px <= c.width - margin && py >= margin && py <= c.height - margin) {
        const de = this._distToZoneRect(px, py);
        if (de >= 14.0) {
          const err = Math.abs(de - edgeD);
          if (err < bestErr) {
            bestErr = err;
            bestX = px;
            bestY = py;
          }
        }
      }
    }
    const fx = bestX;
    const fy = bestY;

    this._addFood(fx, fy, true, false, sched.sealed_raw);
    const actualEdgeD = this._distToZoneRect(fx, fy);
    const actualMouseD = Math.hypot(fx - this.x, fy - this.y);
    this.trial_type = ttype;
    this.trial_target_val = actualEdgeD;
    this.trial_target_dist = actualMouseD;
    this._spawnDist = Math.max(actualMouseD, 1.0);
    this.trial_active_time = 0.0;
    this.trial_time_limit = sched.scavenger_on ? c.food_decay_days * c.day_period_sec : 95.0;
    this.trial_paused = false;
    this._stillStreak = 0.0;
    this._distSinceCapture = 0.0;
    this._sinceLastCapture = 0.0;
  }

  _spawnClass3Burst() {
    const c = this.config;
    const [gapSec, ttype] = this._sampleLessonValue(c.c3_gap_min, c.c3_gap_max, 3.0);
    this.trial_type = ttype;
    this.trial_target_val = gapSec;
    this.c3_gap_total = gapSec;
    this.c3_gap_remaining = 0.0;
    this.c3_in_gap = false;
    this.c3_burst_deposited = 0;
    this.c3_burst_eaten = 0;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 26.0 + gapSec;
    this.trial_paused = false;
    this._stillStreak = 0.0;

    const nSpawn = this.lesson_idx < 2 ? 2 : 3;
    for (let idx = 0; idx < nSpawn; idx++) {
      const d = this._rng.uniform(75.0, 260.0);
      const [fx, fy] = this._spawnAtDistance(this.x, this.y, d, true);
      this._addFood(fx, fy, idx === 0, false, false);
      if (idx === 0) {
        this.trial_target_dist = Math.hypot(fx - this.x, fy - this.y);
        this._spawnDist = Math.max(this.trial_target_dist, 1.0);
      }
    }
  }

  _spawnWildSummerFood() {
    const c = this.config;
    let wildCount = 0;
    for (let i = 0; i < this.foods.length; i++) {
      if (!this.foods[i].held && !this.foods[i].in_cache_zone) wildCount += 1;
    }
    if (wildCount >= c.summer_max_wild) return;
    const d = this._rng.uniform(110.0, 390.0);
    const [fx, fy] = this._spawnAtDistance(this.x, this.y, d, true);
    this._addFood(fx, fy, false, false, false);
    this._spawnDist = Math.max(Math.hypot(fx - this.x, fy - this.y), 1.0);
    this._distSinceCapture = 0.0;
    this._sinceLastCapture = 0.0;
  }

  _recordLessonOutcome(passed) {
    const c = this.config;
    if (this.phase_idx >= 4) return;

    if (passed) this.total_passes += 1;
    else this.total_fails += 1;

    const curve = this._activeCurve();
    this.recent_trials.push({
      phase_idx: this.phase_idx,
      lesson_idx: this.lesson_idx,
      x: curve[this.lesson_idx].x,
      value: this.trial_target_val,
      trial_type: this.trial_type,
      passed,
      time: this.time,
      day: this.day_num,
    });
    if (this.recent_trials.length > 40) this.recent_trials.shift();

    this._lessonWindow.push(passed ? 1 : 0);
    if (this._lessonWindow.length > c.window_size) this._lessonWindow.shift();

    if (this._lessonWindow.length >= c.min_trials_promote) {
      let sum = 0;
      for (let i = 0; i < this._lessonWindow.length; i++) sum += this._lessonWindow[i];
      const rate = sum / this._lessonWindow.length;
      if (rate >= c.pass_threshold) {
        if (this.lesson_idx < curve.length - 1) {
          this.promotion_history.push({
            phase_idx: this.phase_idx,
            from_lesson: this.lesson_idx,
            to_lesson: this.lesson_idx + 1,
            time: this.time,
            day: this.day_num,
            pass_rate: rate,
          });
          this.lesson_idx += 1;
          this._lessonWindow = [];
        } else {
          const finishedCls = this.phase_idx;
          this.class_completed_days[finishedCls] = this.day_num;
          this.promotion_history.push({
            phase_idx: finishedCls,
            from_lesson: this.lesson_idx,
            to_phase: finishedCls + 1,
            time: this.time,
            day: this.day_num,
            pass_rate: rate,
          });
          this.phase_idx += 1;
          this.lesson_idx = 0;
          this._lessonWindow = [];
          this.recent_trials = [];
          if (this.phase_idx === 4) {
            this.coaching_graduated = true;
            this.coaching_graduated_day = this.day_num;
          }
          this._enterCurrentPhaseSetup();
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

    let zoneOdorL = 0.0;
    let zoneOdorR = 0.0;
    let insideZone = 0.0;
    if (this.zone_active) {
      const zdl = this._distToZoneRect(lx, ly);
      const zdr = this._distToZoneRect(rx, ry);
      zoneOdorL = 0.45 * Math.exp(-zdl / c.zone_scent_lambda);
      zoneOdorR = 0.45 * Math.exp(-zdr / c.zone_scent_lambda);
      insideZone = this._isInZone(this.x, this.y) ? 1.0 : 0.0;
    }

    const jawLoad = this.held_food_id !== null ? 1.0 : 0.0;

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

    // 1. Locomotion dynamics (world-side 0.70x carry speed scalar)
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

    // Wall collision & authentic physical nociception ONLY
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

    let heldFood = this._getFoodById(this.held_food_id);
    if (heldFood !== null) {
      const carryDist = c.body_radius + 8.0;
      heldFood.x = Math.max(14.0, Math.min(c.width - 14.0, this.x + Math.cos(this.theta) * carryDist));
      heldFood.y = Math.max(14.0, Math.min(c.height - 14.0, this.y + Math.sin(this.theta) * carryDist));
    }

    // 2. Oral Actions: EAT (> +0.35), GRAB (> +0.35), DROP (< -0.35)
    let absorbed = 0.0;
    this.last_event = '';
    const phaseBefore = this.phase_idx;
    let needC1Respawn = false;
    let needC2Respawn = false;

    // 2a. EAT
    if (uEat > c.eat_threshold) {
      let targetEat = null;
      if (heldFood !== null && !heldFood.sealed_raw) {
        targetEat = heldFood;
      } else if (heldFood === null) {
        let bestScore = 1e9;
        for (let i = 0; i < this.foods.length; i++) {
          const f = this.foods[i];
          if (f.held || f.sealed_raw) continue;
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
        const wasTrial = targetEat.is_trial_food;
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

        if (this.phase_idx === 3) {
          this.c3_burst_eaten += 1;
        } else if (this.phase_idx === 4) {
          if (this.season_name === 'summer') {
            this.summer_eaten += 1;
          } else {
            this.winter_eaten += 1;
            this.winter_energy_total += energy;
            if (wasMature) {
              this.winter_mature_eaten += 1;
              this.winter_energy_from_mature += energy;
            }
          }
        }

        this.capture_times.push(this.time);
        this.capture_durations.push(this._sinceLastCapture);
        const eff = Math.min(1.0, this._spawnDist / Math.max(this._distSinceCapture, this._spawnDist));
        this.capture_efficiencies.push(eff);
        this._distSinceCapture = 0.0;
        this._sinceLastCapture = 0.0;

        if (this.phase_idx === 1 && wasTrial) {
          const passed = this.trial_active_time <= this.trial_time_limit;
          this._recordLessonOutcome(passed);
          if (this.phase_idx === phaseBefore) needC1Respawn = true;
        } else if (this.phase_idx === 2 && wasTrial) {
          this._recordLessonOutcome(false);
          if (this.phase_idx === phaseBefore) needC2Respawn = true;
        }
      }
    }

    // 2b. GRAB / DROP
    for (let i = 0; i < this.foods.length; i++) {
      if (this.foods[i].release_cd > 0.0) {
        this.foods[i].release_cd = Math.max(0.0, this.foods[i].release_cd - dt);
      }
    }

    if (absorbed === 0.0 && this.phase_idx === phaseBefore) {
      if (heldFood === null && uGrip > c.grab_threshold) {
        let bestD = 1e9;
        let targetGrab = null;
        for (let i = 0; i < this.foods.length; i++) {
          const f = this.foods[i];
          if (f.held || f.anchored || f.release_cd > 0.0) continue;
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
          if (this.phase_idx === 2 && !targetGrab.crumb_claimed) {
            const sched = this._currentC2Schedule();
            if (sched.pickup_crumb > 0.0) {
              absorbed = sched.pickup_crumb;
              targetGrab.crumb_claimed = true;
              this.pickup_crumbs_given += 1;
              this.last_treat_pos = [this.x, this.y, this.time, '+CRUMB'];
            }
          }
        }
      } else if (heldFood !== null && uGrip < c.drop_threshold) {
        let dropX = Math.max(18.0, Math.min(c.width - 18.0, this.x + Math.cos(this.theta) * c.nose_offset));
        let dropY = Math.max(18.0, Math.min(c.height - 18.0, this.y + Math.sin(this.theta) * c.nose_offset));
        const inZ = this._isInZone(dropX, dropY, 6.0);
        if (inZ) {
          dropX = Math.max(this.zone_x + 8.0, Math.min(this.zone_x + this.zone_w - 8.0, dropX));
          dropY = Math.max(this.zone_y + 8.0, Math.min(this.zone_y + this.zone_h - 8.0, dropY));
        }
        heldFood.x = dropX;
        heldFood.y = dropY;
        heldFood.held = false;
        heldFood.release_cd = 0.60;
        heldFood.in_cache_zone = inZ;
        this.held_food_id = null;
        this.total_drops += 1;
        this.last_event = inZ ? 'cached' : 'dropped';

        if (inZ) {
          heldFood.sealed_raw = false;
          if (!heldFood.was_cached) {
            heldFood.was_cached = true;
            this.cache_deposits += 1;
            if (this._treatsFaded()) this.post_fade_deposits += 1;
            if (this.phase_idx === 3) {
              this.c3_burst_deposited += 1;
            } else if (this.phase_idx === 4 && this.season_name === 'summer') {
              this.summer_cached += 1;
            }
          }

          if (this.phase_idx === 2 && heldFood.is_trial_food) {
            heldFood.is_trial_food = false;
            const sched = this._currentC2Schedule();
            if (sched.deposit_treat > 0.0) {
              if (this._rng.nextFloat() < sched.deposit_treat_prob) {
                absorbed = sched.deposit_treat;
                this.bridge_treats_given += 1;
                this.last_treat_pos = [dropX, dropY, this.time, '+BRIDGE'];
              }
            }
            const passed = this.trial_active_time <= this.trial_time_limit;
            this._recordLessonOutcome(passed);
            if (this.phase_idx === phaseBefore) needC2Respawn = true;
          }
        } else if (this.phase_idx === 2 && heldFood.is_trial_food) {
          this.timeout_remaining = Math.max(this.timeout_remaining, c.c2_drop_timeout_sec);
        }
      }
    }

    // 3. Food Decay & Maturation
    if (this.phase_idx === phaseBefore) {
      const decayLimit = c.food_decay_days * c.day_period_sec;
      const matureLimit = this._currentMatureSec();
      const scavOn = this._scavengerActive();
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
          if (scavOn && !f.anchored) {
            f.outside_age += dt;
            if (f.outside_age >= decayLimit) {
              this.scavenged_count += 1;
              this.last_scavenged_pos = [f.x, f.y, this.time];
              if (!this.last_event) this.last_event = 'scavenged';
              if (f.is_trial_food && this.phase_idx === 2) {
                this._recordLessonOutcome(false);
                if (this.phase_idx === phaseBefore) needC2Respawn = true;
              }
              continue;
            }
          }
          surviving.push(f);
        }
      }
      this.foods = surviving;
    }

    // 4. Phase-Specific Lesson Timers, Respawns & Seasonal Clock
    if (this.phase_idx === phaseBefore) {
      if (this.phase_idx === 1) {
        if (needC1Respawn) {
          this._spawnClass1Trial();
        } else {
          if (this._stillStreak >= 0.40) {
            this.trial_paused = true;
          } else {
            this.trial_paused = false;
            this.trial_active_time += dt;
            if (this.trial_active_time > this.trial_time_limit * 2.5) {
              this._recordLessonOutcome(false);
              if (this.phase_idx === phaseBefore) this._spawnClass1Trial();
            }
          }
        }
      } else if (this.phase_idx === 2) {
        if (this.timeout_remaining > 0.0) {
          this.timeout_remaining = Math.max(0.0, this.timeout_remaining - dt);
        }
        if (needC2Respawn && this.timeout_remaining <= 0.0) {
          this._spawnClass2Trial();
        } else if (!needC2Respawn) {
          if (this._getTrialFood() === null && this.timeout_remaining <= 0.0) {
            this._spawnClass2Trial();
          } else if (this._stillStreak >= 0.40) {
            this.trial_paused = true;
          } else {
            this.trial_paused = false;
            this.trial_active_time += dt;
            if (this.trial_active_time > this.trial_time_limit * 1.8) {
              this._recordLessonOutcome(false);
              if (this.phase_idx === phaseBefore) this._spawnClass2Trial();
            }
          }
        }
      } else if (this.phase_idx === 3) {
        let wildLeft = 0;
        for (let i = 0; i < this.foods.length; i++) {
          if (!this.foods[i].in_cache_zone) wildLeft += 1;
        }
        if (!this.c3_in_gap) {
          if (this._stillStreak >= 0.40) {
            this.trial_paused = true;
          } else {
            this.trial_paused = false;
            this.trial_active_time += dt;
          }
          if (wildLeft === 0 || this.trial_active_time >= 26.0) {
            this.c3_in_gap = true;
            this.c3_gap_remaining = this.c3_gap_total;
          }
        } else {
          this.trial_paused = false;
          this.c3_gap_remaining = Math.max(0.0, this.c3_gap_remaining - dt);
          if (this.c3_gap_remaining <= 0.0) {
            const passed = this.c3_burst_eaten + this.c3_burst_deposited >= 1;
            this._recordLessonOutcome(passed);
            if (this.phase_idx === phaseBefore) this._spawnClass3Burst();
          }
        }
      } else {
        this.season_elapsed += dt;
        const dur =
          this.season_name === 'summer'
            ? c.summer_days * c.day_period_sec
            : c.winter_days * c.day_period_sec;
        if (this.season_elapsed >= dur) {
          this.season_elapsed -= dur;
          if (this.season_name === 'summer') {
            this.season_name = 'winter';
            this.last_event = 'winter_start';
          } else {
            this.season_name = 'summer';
            this.season_cycle += 1;
            this._summerSpawnCd = 0.0;
            this.last_event = 'summer_start';
          }
        }

        if (this.season_name === 'summer') {
          this._summerSpawnCd = Math.max(0.0, this._summerSpawnCd - dt);
          if (this._summerSpawnCd <= 0.0) {
            this._spawnWildSummerFood();
            this._summerSpawnCd = c.summer_spawn_interval;
          }
        }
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
    for (let i = 0; i < nCap; i++) sumEff += this.capture_efficiencies[i];
    const recentSlice = this.capture_efficiencies.slice(-10);
    let recentSum = 0.0;
    for (let i = 0; i < recentSlice.length; i++) recentSum += recentSlice[i];
    const recentEff = recentSlice.length > 0 ? recentSum / recentSlice.length : 0.0;

    const winLen = this._lessonWindow.length;
    let winPasses = 0;
    for (let i = 0; i < winLen; i++) winPasses += this._lessonWindow[i];
    const passRate = winLen > 0 ? winPasses / winLen : 0.0;
    const curve = this._activeCurve();
    const decaySec = c.food_decay_days * c.day_period_sec;
    const matureSec = this._currentMatureSec();
    let cachedNow = 0;
    let matureNow = 0;
    for (let i = 0; i < this.foods.length; i++) {
      const f = this.foods[i];
      if (!f.held && f.in_cache_zone) cachedNow += 1;
      if (!f.held && f.is_mature) matureNow += 1;
    }
    const c2Sched = this.phase_idx === 2 ? this._currentC2Schedule() : null;
    const [kneeXTilde, kneeY] = normalizedLogKnee(c.log_k, c.x_max);
    const seasonDur =
      this.season_name === 'summer'
        ? c.summer_days * c.day_period_sec
        : c.winter_days * c.day_period_sec;
    const winterMatureShare =
      this.winter_energy_total > 1e-6
        ? this.winter_energy_from_mature / this.winter_energy_total
        : 0.0;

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
        is_trial_food: f.is_trial_food,
        anchored: f.anchored,
        sealed_raw: f.sealed_raw,
        held: f.held,
        in_cache_zone: f.in_cache_zone,
        outside_age: f.outside_age,
        outside_frac: Math.min(1.0, f.outside_age / decaySec),
        cache_age: f.cache_age,
        cache_frac: Math.min(1.0, f.cache_age / Math.max(1.0, matureSec)),
        is_mature: f.is_mature,
      })),
      zone: {
        active: this.zone_active,
        x: this.zone_x,
        y: this.zone_y,
        w: this.zone_w,
        h: this.zone_h,
      },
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
      post_fade_deposits: this.post_fade_deposits,
      matured_count: this.matured_count,
      scavenged_count: this.scavenged_count,
      bridge_treats_given: this.bridge_treats_given,
      pickup_crumbs_given: this.pickup_crumbs_given,
      cached_now: cachedNow,
      mature_now: matureNow,
      wall_bumps: this.wall_bumps,
      total_distance: this.total_distance,
      stationary_time: this.stationary_time,
      mean_efficiency: nCap > 0 ? sumEff / nCap : 0.0,
      recent_efficiency: recentEff,
      season: {
        active: this.phase_idx === 4,
        name: this.season_name,
        cycle: this.season_cycle,
        elapsed: this.season_elapsed,
        duration: seasonDur,
        remaining: Math.max(0.0, seasonDur - this.season_elapsed),
        summer_eaten: this.summer_eaten,
        summer_cached: this.summer_cached,
        winter_eaten: this.winter_eaten,
        winter_mature_eaten: this.winter_mature_eaten,
        winter_mature_share: winterMatureShare,
      },
      coaching: {
        mode: c.mode,
        knee_stopped: c.mode === 'coached_knee',
        knee_x: kneeXTilde * c.x_max,
        knee_y: kneeY,
        knee_stop_x: c.knee_stop_frac * c.x_max,
        phase_idx: this.phase_idx,
        lesson_idx: this.lesson_idx,
        num_lessons: curve.length,
        class_completed_days: { ...this.class_completed_days },
        graduated: this.coaching_graduated,
        graduated_day: this.coaching_graduated_day,
        trial_type: this.trial_type,
        trial_target_val: this.trial_target_val,
        trial_target_dist: this.trial_target_dist,
        trial_active_time: this.trial_active_time,
        trial_time_limit: this.trial_time_limit,
        trial_paused: this.trial_paused,
        timeout_remaining: this.timeout_remaining,
        c3_in_gap: this.c3_in_gap,
        c3_gap_remaining: this.c3_gap_remaining,
        c3_gap_total: this.c3_gap_total,
        c2_schedule: c2Sched,
        mature_sec: matureSec,
        scavenger_active: this._scavengerActive(),
        window_passes: winPasses,
        window_len: winLen,
        window_size: c.window_size,
        min_trials_promote: c.min_trials_promote,
        pass_rate: passRate,
        pass_threshold: c.pass_threshold,
        total_passes: this.total_passes,
        total_fails: this.total_fails,
        curve_points: curve,
        recent_trials: this.recent_trials.slice(),
        promotions: this.promotion_history.slice(),
      },
    };
  }
}
