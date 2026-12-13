/**
 * Demo 05 — Primitive Precision & Motor Fluency Lab (ES Module JS Mirror).
 * Exact 1-to-1 port of worlds/precision_lab/python/world.py.
 *
 * Zero-cheat Black-Box contract (`PortConfig(M=2, K=4, P=2)`):
 * - Interacts with the organism ONLY via `BlackBoxAgent.step(obs) -> { actuators }`.
 * - ZERO access to organism internals, weights, neuromodulators, or sleep flags.
 */

import { Mulberry32 } from '../../../organism/js/prng.js';
import { createPortConfig } from '../../../organism/js/interface.js';

function clamp(v, lo, hi) {
  if (v < lo) return lo;
  if (v > hi) return hi;
  return v;
}

function wrapAngle(a) {
  const twoPi = 2.0 * Math.PI;
  return ((((a + Math.PI) % twoPi) + twoPi) % twoPi) - Math.PI;
}

export const FEEDBACK_MODES = Object.freeze(['montessori', 'open', 'pain_p_plus', 'limited_hold']);

export const CLASS_META = Object.freeze({
  c1: Object.freeze({
    id: 'c1',
    short: 'C1 · Tightrope',
    name: 'Class 1: Tightrope Straight-Line Corridor',
    summary: '210 px straight-line fluency across randomized headings (L0-L3 coached -> L4 open transfer)',
    color: '#38bdf8',
  }),
  c2: Object.freeze({
    id: 'c2',
    short: 'C2 · Circle Orbit',
    name: 'Class 2: Radius-R Circular Orbit (R=115 px)',
    summary: 'Sustained smooth circular tracking (8 checkpoints/lap, fading Montessori groove -> open transfer)',
    color: '#10b981',
  }),
  c3: Object.freeze({
    id: 'c3',
    short: 'C3 · Figure-8',
    name: 'Class 3: Figure-8 Curvature Reversal (2× R=85 px)',
    summary: 'Smooth CCW <-> CW inflection switch across two tangent lobes (12 checkpoints/loop)',
    color: '#a855f7',
  }),
});

export const DEFAULT_SCHEDULE = Object.freeze([
  Object.freeze({ id: 'c1', enabled: true, delay_sec: 0.0 }),
  Object.freeze({ id: 'c2', enabled: true, delay_sec: 0.0 }),
  Object.freeze({ id: 'c3', enabled: true, delay_sec: 0.0 }),
]);

export const C1_LADDER = Object.freeze([
  Object.freeze({ rail_w: 44.0, min_eff: 0.52, max_stray: 0.30, time_limit: 16.0, stage: 'Tight Rails (±44px)' }),
  Object.freeze({ rail_w: 56.0, min_eff: 0.56, max_stray: 0.28, time_limit: 15.0, stage: 'Wide Rails (±56px)' }),
  Object.freeze({ rail_w: 74.0, min_eff: 0.60, max_stray: 0.26, time_limit: 14.0, stage: 'Fading (±74px)' }),
  Object.freeze({ rail_w: 96.0, min_eff: 0.62, max_stray: 0.25, time_limit: 14.0, stage: 'Outer Guard (±96px)' }),
  Object.freeze({ rail_w: 0.0,  min_eff: 0.64, max_stray: 0.25, time_limit: 14.0, stage: 'Open Transfer' }),
]);

export const C2_LADDER = Object.freeze([
  Object.freeze({ rail_w: 28.0, max_err: 42.0, time_limit: 24.0, stage: 'Groove (±28px)' }),
  Object.freeze({ rail_w: 42.0, max_err: 40.0, time_limit: 24.0, stage: 'Wide Groove (±42px)' }),
  Object.freeze({ rail_w: 60.0, max_err: 38.0, time_limit: 22.0, stage: 'Fading (±60px)' }),
  Object.freeze({ rail_w: 82.0, max_err: 36.0, time_limit: 22.0, stage: 'Soft Rim (±82px)' }),
  Object.freeze({ rail_w: 0.0,  max_err: 35.0, time_limit: 22.0, stage: 'Open Transfer' }),
]);

export const C3_LADDER = Object.freeze([
  Object.freeze({ rail_w: 28.0, max_err: 42.0, time_limit: 34.0, stage: 'Figure-8 Groove (±28px)' }),
  Object.freeze({ rail_w: 42.0, max_err: 40.0, time_limit: 34.0, stage: 'Wide Groove (±42px)' }),
  Object.freeze({ rail_w: 60.0, max_err: 38.0, time_limit: 32.0, stage: 'Fading (±60px)' }),
  Object.freeze({ rail_w: 82.0, max_err: 36.0, time_limit: 32.0, stage: 'Soft Rim (±82px)' }),
  Object.freeze({ rail_w: 0.0,  max_err: 35.0, time_limit: 32.0, stage: 'Open Transfer' }),
]);

export function createPrecisionLabConfig(overrides = {}) {
  return Object.freeze({
    width: 600.0,
    height: 420.0,
    body_radius: 14.0,
    nose_offset: 20.0,
    nose_angle: 0.48,
    max_speed: 125.0,
    max_turn: 3.2,
    scent_lambda: 195.0,
    eat_radius: 28.0,
    checkpoint_radius: 32.0,
    c1_dist: 210.0,
    c1_stray_band: 46.0,
    c2_radius: 115.0,
    c2_checkpoints: 8,
    c3_radius: 85.0,
    c3_checkpoints: 12,
    c1_energy: 0.36,
    cp_energy: 0.18,
    pain_rail_level: 0.35,
    day_period_sec: 150.0,
    dt: 1.0 / 60.0,
    seed: 101,
    feedback_mode: 'montessori',
    pass_threshold: 0.75,
    window_size: 8,
    min_trials_promote: 6,
    schedule: DEFAULT_SCHEDULE,
    ...overrides,
  });
}

function ladderFor(cid) {
  if (cid === 'c1') return C1_LADDER;
  if (cid === 'c2') return C2_LADDER;
  return C3_LADDER;
}

export class PrecisionLabWorld {
  static PORT_SPEC = createPortConfig({
    num_actuators: 2,
    num_sensors: 4,
    num_proprio: 2,
  });

  constructor(config = null) {
    this.config = config ? createPrecisionLabConfig(config) : createPrecisionLabConfig();
    this.reset(this.config.seed);
  }

  reset(seed = null, schedule = null, feedbackMode = null) {
    const c = this.config;
    this._seed = Math.trunc(seed !== null && seed !== undefined ? seed : c.seed);
    this._rng = new Mulberry32(this._seed);
    this.feedback_mode = FEEDBACK_MODES.includes(feedbackMode)
      ? feedbackMode
      : (FEEDBACK_MODES.includes(c.feedback_mode) ? c.feedback_mode : 'montessori');

    const rawSched = schedule !== null && schedule !== undefined ? schedule : c.schedule;
    this.schedule = rawSched
      .filter((item) => item && String(item.id || '') in CLASS_META)
      .map((item) => ({
        id: String(item.id),
        enabled: item.enabled !== undefined ? Boolean(item.enabled) : true,
        delay_sec: Number(item.delay_sec || 0.0),
      }));
    if (!this.schedule.some((s) => s.enabled)) {
      this.schedule = DEFAULT_SCHEDULE.map((s) => ({ ...s }));
    }

    this.tick = 0;
    this.time = 0.0;
    this._initialPhase = 0.15;
    this.day_num = 0;
    this.circadian_phase = this._initialPhase;

    this.x = c.width * 0.5;
    this.y = c.height * 0.5;
    this.theta = 0.0;
    this.v_fwd = 0.0;
    this.omega = 0.0;

    this.last_actuators = [0.0, 0.0];
    this.last_sensors = [0.0, 0.0, 0.0, 0.0];
    this.last_proprio = [0.0, 0.0];
    this.last_pain = 0.0;
    this.last_absorbed = 0.0;
    this.last_strain = 0.0;
    this.last_event = '';

    this.seq_idx = 0;
    while (this.seq_idx < this.schedule.length && !this.schedule[this.seq_idx].enabled) {
      this.seq_idx += 1;
    }
    this.current_class = this.schedule[this.seq_idx].id;
    this.lesson_idx = 0;
    this.graduated = false;
    this.in_delay = false;
    this.delay_remaining = 0.0;
    this.class_window = [];
    this.completed_classes = [];
    this.promotion_events = [];

    this.start_x = 195.0;
    this.start_y = 210.0;
    this.target_x = 405.0;
    this.target_y = 210.0;
    this.rail_half_w = 44.0;
    this.c2_dir = 1.0;
    this.cp_idx = 0;
    this.cp_total = 1;
    this.cp_done = 0;
    this.trial_time = 0.0;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 16.0;
    this.trial_dist = 0.0;
    this.trial_err_sum = 0.0;
    this.trial_ticks = 0;
    this.trial_stray_ticks = 0;
    this._stillStreak = 0.0;
    this._wasBumping = false;
    this._recentLats = [];

    this.c1_captures = 0;
    this.c2_laps = 0;
    this.c3_loops = 0;
    this.checkpoints_hit = 0;
    this.total_passes = 0;
    this.total_fails = 0;
    this.wall_bumps = 0;
    this.rail_pain_ticks = 0;
    this.omission_resets = 0;
    this.total_distance = 0.0;

    this.recent_effs = [];
    this.recent_strays = [];
    this.recent_track_errs = [];
    this.recent_straightness = [];
    this._winSx = this.x;
    this._winSy = this.y;
    this._winArc = 0.0;
    this._winTicks = 0;
    this._spinEma = 0.0;
    this._roughEma = 0.0;
    this.trail = [];

    this._enterClassSetup();
  }

  _c2Point(idx) {
    const c = this.config;
    const ang = this.c2_dir * (2.0 * Math.PI * (idx % c.c2_checkpoints) / c.c2_checkpoints);
    return [
      c.width * 0.5 + c.c2_radius * Math.cos(ang),
      c.height * 0.5 + c.c2_radius * Math.sin(ang),
    ];
  }

  _c3Point(idx) {
    const c = this.config;
    const n = c.c3_checkpoints;
    const half = Math.floor(n / 2);
    const k = idx % n;
    const r = c.c3_radius;
    const cy = c.height * 0.5;
    if (k < half) {
      const ang = 2.0 * Math.PI * (k / half);
      const cx = c.width * 0.5 - r;
      return [cx + r * Math.cos(ang), cy + r * Math.sin(ang)];
    }
    const ang = Math.PI - 2.0 * Math.PI * ((k - half) / half);
    const cx = c.width * 0.5 + r;
    return [cx + r * Math.cos(ang), cy + r * Math.sin(ang)];
  }

  _trackSignedErrorAndProj(px, py) {
    const c = this.config;
    if (this.current_class === 'c1') {
      const dx = this.target_x - this.start_x;
      const dy = this.target_y - this.start_y;
      const len = Math.max(1e-6, Math.hypot(dx, dy));
      const ux = dx / len;
      const uy = dy / len;
      const along = (px - this.start_x) * ux + (py - this.start_y) * uy;
      const perp = (px - this.start_x) * (-uy) + (py - this.start_y) * ux;
      return [perp, Math.abs(perp), this.start_x + along * ux, this.start_y + along * uy, Math.atan2(uy, ux)];
    }
    if (this.current_class === 'c2') {
      const cx = c.width * 0.5;
      const cy = c.height * 0.5;
      const dx = px - cx;
      const dy = py - cy;
      const rad = Math.max(1e-6, Math.hypot(dx, dy));
      const ang = Math.atan2(dy, dx);
      const err = (rad - c.c2_radius) * (-this.c2_dir);
      const projX = cx + c.c2_radius * (dx / rad);
      const projY = cy + c.c2_radius * (dy / rad);
      const tang = ang + this.c2_dir * (Math.PI * 0.5);
      return [err, Math.abs(rad - c.c2_radius), projX, projY, tang];
    }
    const half = Math.floor(c.c3_checkpoints / 2);
    const inLeft = (this.cp_idx % c.c3_checkpoints) < half;
    const r = c.c3_radius;
    const cy = c.height * 0.5;
    const cx = inLeft ? (c.width * 0.5 - r) : (c.width * 0.5 + r);
    const lobeDir = inLeft ? 1.0 : -1.0;
    const dx = px - cx;
    const dy = py - cy;
    const rad = Math.max(1e-6, Math.hypot(dx, dy));
    const ang = Math.atan2(dy, dx);
    const err = (rad - r) * (-lobeDir);
    const projX = cx + r * (dx / rad);
    const projY = cy + r * (dy / rad);
    const tang = ang + lobeDir * (Math.PI * 0.5);
    return [err, Math.abs(rad - r), projX, projY, tang];
  }

  _enterClassSetup() {
    this.lesson_idx = 0;
    this.class_window = [];
    this._recentLats = [];
    this._spawnTrial();
  }

  _spawnTrial() {
    const c = this.config;
    const ladder = ladderFor(this.current_class);
    const step = ladder[Math.min(this.lesson_idx, ladder.length - 1)];
    this.rail_half_w = step.rail_w;
    this.trial_time_limit = step.time_limit;
    this.trial_time = 0.0;
    this.trial_active_time = 0.0;
    this.trial_dist = 0.0;
    this.trial_err_sum = 0.0;
    this.trial_ticks = 0;
    this.trial_stray_ticks = 0;
    this._stillStreak = 0.0;

    if (this.current_class === 'c1') {
      const ang = this._rng.uniform(-Math.PI, Math.PI);
      const midX = c.width * 0.5 + this._rng.uniform(-42.0, 42.0);
      const midY = c.height * 0.5 + this._rng.uniform(-34.0, 34.0);
      const halfD = 0.5 * c.c1_dist;
      this.start_x = clamp(midX - halfD * Math.cos(ang), 58.0, c.width - 58.0);
      this.start_y = clamp(midY - halfD * Math.sin(ang), 58.0, c.height - 58.0);
      this.target_x = clamp(midX + halfD * Math.cos(ang), 58.0, c.width - 58.0);
      this.target_y = clamp(midY + halfD * Math.sin(ang), 58.0, c.height - 58.0);
      this.x = this.start_x;
      this.y = this.start_y;
      this.theta = wrapAngle(
        Math.atan2(this.target_y - this.start_y, this.target_x - this.start_x) +
          this._rng.uniform(-0.32, 0.32)
      );
      this.cp_idx = 0;
      this.cp_total = 1;
      this.cp_done = 0;
    } else if (this.current_class === 'c2') {
      this.c2_dir = (this.c2_laps + this.total_fails) % 2 === 0 ? 1.0 : -1.0;
      const [sx, sy] = this._c2Point(0);
      this.start_x = sx;
      this.start_y = sy;
      this.x = sx;
      this.y = sy;
      this.theta = wrapAngle(this.c2_dir * (Math.PI * 0.5) + this._rng.uniform(-0.22, 0.22));
      this.cp_idx = 1;
      this.cp_total = c.c2_checkpoints;
      this.cp_done = 0;
      const [tx, ty] = this._c2Point(this.cp_idx);
      this.target_x = tx;
      this.target_y = ty;
    } else {
      const [sx, sy] = this._c3Point(0);
      this.start_x = sx;
      this.start_y = sy;
      this.x = sx;
      this.y = sy;
      this.theta = wrapAngle(Math.PI * 0.5 + this._rng.uniform(-0.20, 0.20));
      this.cp_idx = 1;
      this.cp_total = c.c3_checkpoints;
      this.cp_done = 0;
      const [tx, ty] = this._c3Point(this.cp_idx);
      this.target_x = tx;
      this.target_y = ty;
    }

    this.v_fwd = 0.0;
    this.omega = 0.0;
    this._winSx = this.x;
    this._winSy = this.y;
    this._winArc = 0.0;
    this._winTicks = 0;
    this.trail = [[this.x, this.y, 0.0]];
  }

  _recordOutcome(passed) {
    const c = this.config;
    if (passed) this.total_passes += 1;
    else this.total_fails += 1;

    if (this.graduated) return;

    this.class_window.push(passed ? 1 : 0);
    if (this.class_window.length > c.window_size) this.class_window.shift();

    if (this.class_window.length >= c.min_trials_promote) {
      const rate = this.class_window.reduce((a, b) => a + b, 0) / this.class_window.length;
      if (rate >= c.pass_threshold) {
        const ladder = ladderFor(this.current_class);
        if (this.lesson_idx < ladder.length - 1) {
          this.lesson_idx += 1;
          this.class_window = [];
          this.promotion_events.push({
            day: this.day_num,
            time: this.time,
            class: this.current_class,
            lesson: this.lesson_idx,
            event: 'lesson_up',
          });
        } else {
          this.completed_classes.push(this.current_class);
          this.promotion_events.push({
            day: this.day_num,
            time: this.time,
            class: this.current_class,
            lesson: this.lesson_idx,
            event: 'class_graduated',
          });
          const delay = Number(this.schedule[this.seq_idx].delay_sec || 0.0);
          let nxt = this.seq_idx + 1;
          while (nxt < this.schedule.length && !this.schedule[nxt].enabled) nxt += 1;
          if (nxt < this.schedule.length) {
            this.seq_idx = nxt;
            this.current_class = this.schedule[this.seq_idx].id;
            if (delay > 0.0) {
              this.in_delay = true;
              this.delay_remaining = delay;
            } else {
              this._enterClassSetup();
            }
          } else {
            this.graduated = true;
            this.lesson_idx = ladder.length - 1;
          }
        }
      }
    }
  }

  _computeSensors() {
    const c = this.config;
    const nlx = this.x + Math.cos(this.theta + c.nose_angle) * c.nose_offset;
    const nly = this.y + Math.sin(this.theta + c.nose_angle) * c.nose_offset;
    const nrx = this.x + Math.cos(this.theta - c.nose_angle) * c.nose_offset;
    const nry = this.y + Math.sin(this.theta - c.nose_angle) * c.nose_offset;
    const s0 = Math.exp(-Math.hypot(nlx - this.target_x, nly - this.target_y) / c.scent_lambda);
    const s1 = Math.exp(-Math.hypot(nrx - this.target_x, nry - this.target_y) / c.scent_lambda);

    const wReach = 36.0;
    const wlx = this.x + Math.cos(this.theta + 1.15) * (c.body_radius + 14.0);
    const wly = this.y + Math.sin(this.theta + 1.15) * (c.body_radius + 14.0);
    const wrx = this.x + Math.cos(this.theta - 1.15) * (c.body_radius + 14.0);
    const wry = this.y + Math.sin(this.theta - 1.15) * (c.body_radius + 14.0);

    const wallProx = (px, py) => {
      const dWall = Math.min(px, c.width - px, py, c.height - py);
      return clamp(1.0 - dWall / wReach, 0.0, 1.0);
    };

    const s2 = wallProx(wlx, wly);
    const s3 = wallProx(wrx, wry);

    return [s0, s1, s2, s3];
  }

  step(agent, includeTelemetry = true, dt = null) {
    const c = this.config;
    const h = dt !== null && dt > 0.0 ? dt : c.dt;
    this.tick += 1;
    this.time += h;
    const totalDays = this._initialPhase + this.time / c.day_period_sec;
    this.day_num = Math.floor(totalDays);
    this.circadian_phase = totalDays % 1.0;

    const sensors = this._computeSensors();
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
    this.last_sensors = sensors.slice();
    this.last_proprio = proprio.slice();

    const action = agent.step(obs);
    const u0 = clamp(Number(action.actuators[0]), -1.0, 1.0);
    const u1 = clamp(Number(action.actuators[1]), -1.0, 1.0);
    const uRough =
      (0.5 * (Math.abs(u0 - this.last_actuators[0]) + Math.abs(u1 - this.last_actuators[1]))) / h;
    this._roughEma += (uRough - this._roughEma) * Math.min(1.0, h / 1.5);
    this.last_actuators = [u0, u1];

    const vCmd = 0.5 * (u0 + u1) * c.max_speed;
    const omegaCmd = 0.5 * (u1 - u0) * c.max_turn;
    const alphaV = 1.0 - Math.exp(-h / 0.07);
    this.v_fwd += (vCmd - this.v_fwd) * alphaV;
    this.omega += (omegaCmd - this.omega) * alphaV;
    this.theta = wrapAngle(this.theta + this.omega * h);

    const prevX = this.x;
    const prevY = this.y;
    let nx = this.x + Math.cos(this.theta) * this.v_fwd * h;
    let ny = this.y + Math.sin(this.theta) * this.v_fwd * h;

    const r = c.body_radius;
    let bumped = false;
    if (nx < r) { nx = r; bumped = true; }
    else if (nx > c.width - r) { nx = c.width - r; bumped = true; }
    if (ny < r) { ny = r; bumped = true; }
    else if (ny > c.height - r) { ny = c.height - r; bumped = true; }

    let pain = 0.0;
    if (bumped) {
      pain = Math.max(0.30, Math.min(1.0, 0.30 + (0.55 * Math.abs(this.v_fwd)) / c.max_speed));
      this.v_fwd *= -0.15;
      if (!this._wasBumping) this.wall_bumps += 1;
    }
    this._wasBumping = bumped;

    this.x = nx;
    this.y = ny;
    const moved = Math.hypot(this.x - prevX, this.y - prevY);
    this.total_distance += moved;
    if (moved < 0.08) this._stillStreak += h;
    else this._stillStreak = 0.0;

    const isSpin = Math.abs(this.omega) > 1.8 && Math.abs(this.v_fwd) < 0.45 * c.max_speed ? 1.0 : 0.0;
    this._spinEma += (isSpin - this._spinEma) * Math.min(1.0, h / 2.0);

    let absorbed = 0.0;
    this.last_event = '';

    if (this.in_delay) {
      this.delay_remaining = Math.max(0.0, this.delay_remaining - h);
      if (this.delay_remaining <= 0.0) {
        this.in_delay = false;
        this._enterClassSetup();
      }
      return this._finishStep(h, pain, absorbed, u0, u1, includeTelemetry);
    }

    this.trial_time += h;
    if (this._stillStreak <= 0.5) this.trial_active_time += h;
    this.trial_dist += moved;

    const [, absErr, projX, projY] = this._trackSignedErrorAndProj(this.x, this.y);
    this.trial_err_sum += absErr;
    this.trial_ticks += 1;
    const strayBand = this.current_class === 'c1' ? c.c1_stray_band : 42.0;
    if (absErr > strayBand) this.trial_stray_ticks += 1;

    let didReset = false;
    if (this.rail_half_w > 0.0) {
      if (this.feedback_mode === 'montessori' && absErr > this.rail_half_w) {
        const dx = this.x - projX;
        const dy = this.y - projY;
        const dNorm = Math.max(1e-6, Math.hypot(dx, dy));
        this.x = clamp(projX + (dx / dNorm) * this.rail_half_w, r, c.width - r);
        this.y = clamp(projY + (dy / dNorm) * this.rail_half_w, r, c.height - r);
      } else if (this.feedback_mode === 'pain_p_plus' && absErr > this.rail_half_w) {
        pain = Math.max(pain, c.pain_rail_level);
        this.rail_pain_ticks += 1;
      } else if (this.feedback_mode === 'limited_hold') {
        let lim = this.trial_time_limit;
        if (this._recentLats.length >= 6) {
          const sl = this._recentLats.slice().sort((a, b) => a - b);
          const p65 = sl[Math.floor(sl.length * 0.65)];
          lim = clamp(Math.max(4.5, p65 * 1.18), 4.5, this.trial_time_limit);
        }
        if (this.trial_active_time > lim || absErr > 92.0) {
          this.omission_resets += 1;
          this.last_event = 'omission_reset';
          this._recordOutcome(false);
          this._spawnTrial();
          didReset = true;
        }
      }
    }

    if (!didReset) {
      this._winArc += moved;
      this._winTicks += 1;
      if (this._winTicks >= 180) {
        if (this._winArc >= 15.0) {
          const st = Math.min(1.0, Math.hypot(this.x - this._winSx, this.y - this._winSy) / this._winArc);
          this.recent_straightness.push(st);
          if (this.recent_straightness.length > 30) this.recent_straightness.shift();
        }
        this._winSx = this.x;
        this._winSy = this.y;
        this._winArc = 0.0;
        this._winTicks = 0;
      }
    }

    if (!didReset) {
      const distT = Math.hypot(this.x - this.target_x, this.y - this.target_y);
      const hitR = this.current_class === 'c1' ? c.eat_radius : c.checkpoint_radius;
      if (distT <= hitR) {
        this.checkpoints_hit += 1;
        if (this.current_class === 'c1') {
          absorbed = c.c1_energy;
          this.c1_captures += 1;
          const needed = Math.max(
            1.0,
            Math.hypot(this.target_x - this.start_x, this.target_y - this.start_y) - c.eat_radius
          );
          const eff = Math.min(1.0, needed / Math.max(this.trial_dist, needed));
          const strayFrac = this.trial_stray_ticks / Math.max(1, this.trial_ticks);
          const meanErr = this.trial_err_sum / Math.max(1, this.trial_ticks);
          this.recent_effs.push(eff);
          this.recent_strays.push(strayFrac);
          this.recent_track_errs.push(meanErr);
          if (this.recent_effs.length > 25) this.recent_effs.shift();
          if (this.recent_strays.length > 25) this.recent_strays.shift();
          if (this.recent_track_errs.length > 25) this.recent_track_errs.shift();
          this._recentLats.push(this.trial_active_time);
          if (this._recentLats.length > 20) this._recentLats.shift();

          const stepCfg = C1_LADDER[Math.min(this.lesson_idx, C1_LADDER.length - 1)];
          const passed =
            this.trial_active_time <= this.trial_time_limit &&
            eff >= stepCfg.min_eff &&
            strayFrac <= stepCfg.max_stray;
          this.last_event = passed ? 'c1_pass' : 'c1_messy';
          const clsBefore = this.current_class;
          this._recordOutcome(passed);
          if (!this.in_delay && this.current_class === clsBefore) this._spawnTrial();
        } else {
          absorbed = c.cp_energy;
          this.cp_done += 1;
          this.last_event = 'checkpoint';
          if (this.cp_done >= this.cp_total) {
            const meanErr = this.trial_err_sum / Math.max(1, this.trial_ticks);
            const strayFrac = this.trial_stray_ticks / Math.max(1, this.trial_ticks);
            this.recent_track_errs.push(meanErr);
            this.recent_strays.push(strayFrac);
            if (this.recent_track_errs.length > 25) this.recent_track_errs.shift();
            if (this.recent_strays.length > 25) this.recent_strays.shift();
            this._recentLats.push(this.trial_active_time);
            if (this._recentLats.length > 20) this._recentLats.shift();

            const ladder = ladderFor(this.current_class);
            const stepCfg = ladder[Math.min(this.lesson_idx, ladder.length - 1)];
            const passed =
              this.trial_active_time <= this.trial_time_limit && meanErr <= stepCfg.max_err;
            if (this.current_class === 'c2') {
              this.c2_laps += 1;
              this.last_event = 'c2_lap';
            } else {
              this.c3_loops += 1;
              this.last_event = 'c3_loop';
            }
            const clsBefore = this.current_class;
            this._recordOutcome(passed);
            if (!this.in_delay && this.current_class === clsBefore) this._spawnTrial();
          } else {
            this.cp_idx = (this.cp_idx + 1) % this.cp_total;
            const [tx, ty] = this.current_class === 'c2'
              ? this._c2Point(this.cp_idx)
              : this._c3Point(this.cp_idx);
            this.target_x = tx;
            this.target_y = ty;
          }
        }
      } else if (this.trial_active_time > this.trial_time_limit) {
        this.last_event = 'timeout';
        const clsBefore = this.current_class;
        this._recordOutcome(false);
        if (!this.in_delay && this.current_class === clsBefore) this._spawnTrial();
      }
    }

    if (this.tick % 3 === 0) {
      this.trail.push([this.x, this.y, absErr]);
      if (this.trail.length > 360) this.trail.shift();
    }

    return this._finishStep(h, pain, absorbed, u0, u1, includeTelemetry);
  }

  _finishStep(h, pain, absorbed, u0, u1, includeTelemetry) {
    this.last_pain = pain;
    this.last_absorbed = absorbed;
    this.last_strain = (0.25 * (u0 * u0 + u1 * u1)) / 2.0;
    if (!includeTelemetry) return null;
    return this.telemetry();
  }

  telemetry() {
    const c = this.config;
    const ladder = ladderFor(this.current_class);
    const step = ladder[Math.min(this.lesson_idx, ladder.length - 1)];
    const winLen = this.class_window.length;
    const winRate = winLen > 0 ? this.class_window.reduce((a, b) => a + b, 0) / winLen : 0.0;
    const avg = (arr) => (arr.length > 0 ? arr.reduce((a, b) => a + b, 0) / arr.length : 0.0);
    return {
      tick: this.tick,
      time: this.time,
      day: this.day_num,
      circadian_phase: this.circadian_phase,
      feedback_mode: this.feedback_mode,
      pose: { x: this.x, y: this.y, theta: this.theta },
      velocity: { v_fwd: this.v_fwd, omega: this.omega },
      actuators: this.last_actuators.slice(),
      sensors: this.last_sensors.slice(),
      proprio: this.last_proprio.slice(),
      pain: this.last_pain,
      absorbed_energy: this.last_absorbed,
      last_event: this.last_event,
      geometry: {
        start_x: this.start_x,
        start_y: this.start_y,
        target_x: this.target_x,
        target_y: this.target_y,
        rail_half_w: this.rail_half_w,
        c2_radius: c.c2_radius,
        c2_dir: this.c2_dir,
        c3_radius: c.c3_radius,
        cp_done: this.cp_done,
        cp_total: this.cp_total,
      },
      metrics: {
        c1_captures: this.c1_captures,
        c2_laps: this.c2_laps,
        c3_loops: this.c3_loops,
        checkpoints_hit: this.checkpoints_hit,
        total_passes: this.total_passes,
        total_fails: this.total_fails,
        wall_bumps: this.wall_bumps,
        rail_pain_ticks: this.rail_pain_ticks,
        omission_resets: this.omission_resets,
        mean_eff: avg(this.recent_effs),
        mean_stray: avg(this.recent_strays),
        mean_track_err: avg(this.recent_track_errs),
        mean_straightness: avg(this.recent_straightness),
        spin_ema: this._spinEma,
        rough_ema: this._roughEma,
      },
      curriculum: {
        current_class: this.current_class,
        class_meta: CLASS_META[this.current_class],
        lesson_idx: this.lesson_idx,
        num_lessons: ladder.length,
        stage: step.stage,
        window_rate: winRate,
        window_len: winLen,
        pass_threshold: c.pass_threshold,
        graduated: this.graduated,
        in_delay: this.in_delay,
        delay_remaining: this.delay_remaining,
        completed_classes: this.completed_classes.slice(),
        trial_time: this.trial_active_time,
        trial_time_limit: this.trial_time_limit,
        schedule: this.schedule.map((s) => ({ ...s })),
      },
      trail: this.trail.map((pt) => pt.slice()),
    };
  }
}
