/**
 * Demo 06 — 2D/2.5D 3-Finger Manipulator & Screw-Turning Lab (ES Module JS Mirror).
 * Exact 1-to-1 mirror of worlds/tri_finger_rig/python/world.py (< 1e-9 parity).
 *
 * Strictly adheres to the zero-cheat `BlackBoxAgent` boundary (`PortConfig(M=7, K=14, P=7)`):
 * - Interacts with the organism ONLY via `agent.step(obs) -> { actuators }`.
 * - ZERO access to organism internals, weights, neuromodulators, or sleep flags.
 */

import { Mulberry32 } from '../../../organism/js/prng.js';
import { createPortConfig } from '../../../organism/js/interface.js';

function clamp(v, lo, hi) {
  if (v < lo) return lo;
  if (v > hi) return hi;
  return v;
}

const DEG2RAD = Math.PI / 180.0;
const RAD2DEG = 180.0 / Math.PI;

export const BASE_ANGLES = Object.freeze([
  Math.PI * 0.5,          // F0: Bottom Thumb (+90 deg in screen +Y-down frame)
  (-5.0 * Math.PI) / 6.0, // F1: Upper-Left Index (-150 deg)
  -Math.PI / 6.0,         // F2: Upper-Right Middle (-30 deg)
]);

export const CLASS_META = Object.freeze({
  d1: Object.freeze({
    id: 'd1',
    short: 'D1 · Tripod Contact',
    name: 'Grade D1: Contact & Tripod Opposition',
    summary: 'Close fingers onto spindle-guided rod and maintain balanced, gentle opposing contact without over-crushing',
    color: '#38bdf8',
  }),
  d2: Object.freeze({
    id: 'd2',
    short: 'D2 · Floating Hold',
    name: 'Grade D2: Centered Floating Hold (Spindle Fading)',
    summary: 'Hold rod centered as mechanical spindle stiffness fades from 75% to 0% free-floating transfer',
    color: '#06b6d4',
  }),
  d3: Object.freeze({
    id: 'd3',
    short: 'D3 · Single Twist',
    name: 'Grade D3: Single-Stroke CW Twist',
    summary: 'Coordinate tripod opposition with smooth wrist/finger torque to rotate the rod +18° → +52° CW',
    color: '#10b981',
  }),
  d4: Object.freeze({
    id: 'd4',
    short: 'D4 · Regrip Reset',
    name: 'Grade D4: Regrip & Wrist Reset (Disengagement Bridge)',
    summary: 'Start at CW wrist limit, release grip cleanly, unwind wrist CCW without unscrewing, and re-grip',
    color: '#f59e0b',
  }),
  d5: Object.freeze({
    id: 'd5',
    short: 'D5 · Cyclical Screw',
    name: 'Grade D5: Cyclical Multi-Stroke Screwing (90° → 360°)',
    summary: 'Drive threaded screw 90° → 360° (depth 1.0) past the ±55° wrist stop via repeated grip-twist-release-reset gaiting',
    color: '#f97316',
  }),
  d6: Object.freeze({
    id: 'd6',
    short: 'D6 · Seat & Recover',
    name: 'Grade D6: Pick-Up, Seat & Screw + Slip Recovery',
    summary: 'Gather offset rod into threaded socket, screw 120° → 270°, and recover from random friction slips',
    color: '#a855f7',
  }),
});

export const DEFAULT_SCHEDULE = Object.freeze([
  Object.freeze({ id: 'd1', enabled: true, delay_sec: 0.0 }),
  Object.freeze({ id: 'd2', enabled: true, delay_sec: 0.0 }),
  Object.freeze({ id: 'd3', enabled: true, delay_sec: 0.0 }),
  Object.freeze({ id: 'd4', enabled: true, delay_sec: 0.0 }),
  Object.freeze({ id: 'd5', enabled: true, delay_sec: 0.0 }),
  Object.freeze({ id: 'd6', enabled: true, delay_sec: 0.0 }),
]);

export const D1_LADDER = Object.freeze([
  Object.freeze({ min_fingers: 2, hold_sec: 0.40, spindle_k: 1.0,  time_limit: 12.0, stage: '2-Finger Touch (0.40s)' }),
  Object.freeze({ min_fingers: 2, hold_sec: 0.65, spindle_k: 1.0,  time_limit: 12.0, stage: '2-Finger Oppose (0.65s)' }),
  Object.freeze({ min_fingers: 2, hold_sec: 0.90, spindle_k: 0.95, time_limit: 13.0, stage: 'Steady Pinch (0.90s)' }),
  Object.freeze({ min_fingers: 3, hold_sec: 0.75, spindle_k: 0.9,  time_limit: 13.0, stage: '3-Finger Tripod (0.75s)' }),
  Object.freeze({ min_fingers: 3, hold_sec: 1.15, spindle_k: 0.85, time_limit: 14.0, stage: 'Balanced Tripod (1.15s)' }),
]);

export const D2_LADDER = Object.freeze([
  Object.freeze({ spindle_k: 0.75, drift_amp: 2.0, hold_sec: 0.80, max_r: 24.0, time_limit: 13.0, stage: '75% Spindle (0.80s)' }),
  Object.freeze({ spindle_k: 0.45, drift_amp: 3.5, hold_sec: 1.00, max_r: 24.0, time_limit: 13.0, stage: '45% Spindle (1.00s)' }),
  Object.freeze({ spindle_k: 0.22, drift_amp: 5.0, hold_sec: 1.25, max_r: 23.0, time_limit: 14.0, stage: '22% Spindle (1.25s)' }),
  Object.freeze({ spindle_k: 0.08, drift_amp: 6.5, hold_sec: 1.50, max_r: 22.0, time_limit: 14.0, stage: '8% Spindle (1.50s)' }),
  Object.freeze({ spindle_k: 0.00, drift_amp: 7.5, hold_sec: 1.75, max_r: 22.0, time_limit: 15.0, stage: 'Free-Float Hold (0%)' }),
]);

export const D3_LADDER = Object.freeze([
  Object.freeze({ start_w_deg: -32.0, target_deg: 18.0, spindle_k: 0.9,  time_limit: 14.0, stage: 'Micro-Twist (+18°)' }),
  Object.freeze({ start_w_deg: -28.0, target_deg: 28.0, spindle_k: 0.85, time_limit: 14.0, stage: 'Quarter Stroke (+28°)' }),
  Object.freeze({ start_w_deg: -20.0, target_deg: 38.0, spindle_k: 0.80, time_limit: 15.0, stage: 'Mid Stroke (+38°)' }),
  Object.freeze({ start_w_deg: -12.0, target_deg: 46.0, spindle_k: 0.75, time_limit: 15.0, stage: 'Full Stroke (+46°)' }),
  Object.freeze({ start_w_deg: 0.0,   target_deg: 52.0, spindle_k: 0.70, time_limit: 16.0, stage: 'Center-Start (+52°)' }),
]);

export const D4_LADDER = Object.freeze([
  Object.freeze({ start_w_deg: 44.0, unwind_deg: 18.0,  need_regrip: false, max_back_deg: 16.0, rel_fn: 0.22, time_limit: 14.0, stage: 'Loosen & Unwind (+18°)' }),
  Object.freeze({ start_w_deg: 46.0, unwind_deg: 4.0,   need_regrip: false, max_back_deg: 15.0, rel_fn: 0.16, time_limit: 14.0, stage: 'Open & Center (+4°)' }),
  Object.freeze({ start_w_deg: 46.0, unwind_deg: -8.0,  need_regrip: true,  max_back_deg: 14.0, rel_fn: 0.14, time_limit: 16.0, stage: 'Reset + Re-Grip (-8°)' }),
  Object.freeze({ start_w_deg: 48.0, unwind_deg: -16.0, need_regrip: true,  max_back_deg: 12.0, rel_fn: 0.12, time_limit: 16.0, stage: 'Deep Reset + Grip (-16°)' }),
  Object.freeze({ start_w_deg: 50.0, unwind_deg: -24.0, need_regrip: true,  max_back_deg: 10.0, rel_fn: 0.10, time_limit: 17.0, stage: 'Full Gait Reset (-24°)' }),
]);

export const D5_LADDER = Object.freeze([
  Object.freeze({ target_deg: 90.0,  spindle_k: 0.85, time_limit: 24.0, stage: '90° (≥1 Regrip)' }),
  Object.freeze({ target_deg: 140.0, spindle_k: 0.80, time_limit: 30.0, stage: '140° (≥2 Gaits)' }),
  Object.freeze({ target_deg: 200.0, spindle_k: 0.75, time_limit: 38.0, stage: '200° (≥3 Gaits)' }),
  Object.freeze({ target_deg: 280.0, spindle_k: 0.70, time_limit: 46.0, stage: '280° (≥4 Gaits)' }),
  Object.freeze({ target_deg: 360.0, spindle_k: 0.65, time_limit: 56.0, stage: '360° Full Thread (Depth 1.0)' }),
]);

export const D6_LADDER = Object.freeze([
  Object.freeze({ offset_px: 16.0, target_deg: 100.0, slip_prob: 0.00, time_limit: 28.0, stage: 'Near Seat + 100°' }),
  Object.freeze({ offset_px: 22.0, target_deg: 145.0, slip_prob: 0.00, time_limit: 34.0, stage: 'Mid Gather + 145°' }),
  Object.freeze({ offset_px: 26.0, target_deg: 185.0, slip_prob: 0.14, time_limit: 42.0, stage: 'Gather + 185° + Mild Slip' }),
  Object.freeze({ offset_px: 31.0, target_deg: 225.0, slip_prob: 0.22, time_limit: 48.0, stage: 'Far Gather + 225° + Slip' }),
  Object.freeze({ offset_px: 36.0, target_deg: 270.0, slip_prob: 0.30, time_limit: 56.0, stage: 'Full Seat, Screw & Recover' }),
]);

export const LADDERS = Object.freeze({
  d1: D1_LADDER,
  d2: D2_LADDER,
  d3: D3_LADDER,
  d4: D4_LADDER,
  d5: D5_LADDER,
  d6: D6_LADDER,
});

export function createTriFingerRigConfig(overrides = {}) {
  return Object.freeze({
    dt: 1.0 / 60.0,
    day_length: 150.0,
    seed: 101,
    rod_radius: 30.0,
    tip_radius: 11.0,
    r_min: 28.0,
    r_max: 92.0,
    t_max: 0.42,
    w_max: 55.0 * DEG2RAD,
    v_rad: 105.0,
    v_tan: 1.85,
    v_wrist: 2.15,
    mu_friction: 0.88,
    seat_radius: 20.0,
    drop_radius: 68.0,
    window_size: 8,
    pass_threshold: 0.75,
    schedule: null,
    ...overrides,
  });
}

export class TriFingerRigWorld {
  static PORT_SPEC = createPortConfig({
    num_actuators: 7,
    num_sensors: 14,
    num_proprio: 7,
    dt: 1.0 / 60.0,
  });

  constructor(config = null) {
    this.config = config || createTriFingerRigConfig();
    this.rng = new Mulberry32(this.config.seed);
    this.time = 0.0;
    this.tick = 0;

    const rawSched =
      this.config.schedule && this.config.schedule.length > 0
        ? this.config.schedule
        : DEFAULT_SCHEDULE;
    this.schedule = [];
    for (const entry of rawSched) {
      const cid = String(entry.id || 'd1');
      if (!LADDERS[cid]) continue;
      const dVal =
        entry.delay_sec !== undefined
          ? entry.delay_sec
          : entry.delay_after_sec !== undefined
            ? entry.delay_after_sec
            : 0.0;
      this.schedule.push({
        id: cid,
        enabled: entry.enabled !== undefined ? Boolean(entry.enabled) : true,
        delay_sec: Math.max(0.0, Number(dVal)),
      });
    }
    if (!this.schedule.some((e) => e.enabled)) {
      this.schedule[0].enabled = true;
    }

    this.sched_idx = this._firstEnabledIdx(0);
    this.lesson_idx = 0;
    this.graduated = false;
    this.in_delay = false;
    this.delay_remaining = 0.0;
    this.delay_total = 0.0;
    this.trial_time = 0.0;
    this.trial_count = 0;
    this.total_passes = 0;
    this.total_fails = 0;
    this.window = [];
    this.class_completed_days = {};
    for (const cid of Object.keys(CLASS_META)) this.class_completed_days[cid] = null;

    this.finger_r = [66.0, 66.0, 66.0];
    this.finger_t = [0.0, 0.0, 0.0];
    this.wrist_angle = 0.0;
    this.tip_x = [0.0, 0.0, 0.0];
    this.tip_y = [0.0, 0.0, 0.0];
    this.fn = [0.0, 0.0, 0.0];
    this.ft = [0.0, 0.0, 0.0];
    this.prox = [0.0, 0.0, 0.0];
    this.slip_flags = [false, false, false];

    this.rod_x = 0.0;
    this.rod_y = 0.0;
    this.rod_vx = 0.0;
    this.rod_vy = 0.0;
    this.rod_phi = 0.0;
    this.rod_omega = 0.0;
    this.rod_seated = true;
    this.thread_depth = 0.0;
    this.target_turn_rad = 360.0 * DEG2RAD;
    this.max_phi_trial = 0.0;
    this.next_click_rad = 15.0 * DEG2RAD;
    this.rot_click_pulse = 0.0;
    this.opposition_cue = 0.0;

    this.hold_accum = 0.0;
    this.trial_contact_bonus_given = false;
    this.trial_seat_bonus_given = false;
    this.d4_released = false;
    this.d4_unwound = false;
    this.d4_unwind_bonus_given = false;
    this.d4_min_phi = 0.0;

    this._gait_stage = 0;
    this._gait_turn_start_phi = 0.0;
    this._gait_release_wrist = 0.0;
    this.slip_timer = 0.0;
    this.slip_cooldown = 2.0;
    this.last_slip_active = false;

    this.total_gait_cycles = 0;
    this.trial_gait_cycles = 0;
    this.total_screw_completions = 0;
    this.total_d4_resets = 0;
    this.total_seats = 0;
    this.total_slip_recoveries = 0;
    this.total_drops = 0;
    this.total_crush_ticks = 0;
    this.total_slam_ticks = 0;
    this.cum_cw_rad = 0.0;
    this.max_depth_ever = 0.0;
    this.pending_slip_recovery = false;

    this.last_actuators = new Array(7).fill(0.0);
    this.last_sensors = new Array(14).fill(0.0);
    this.last_proprio = new Array(7).fill(0.0);
    this.last_pain = 0.0;
    this.last_energy = 0.0;
    this._pending_energy = 0.0;

    this._updateTipPositions();
    this._startTrial();
  }

  _firstEnabledIdx(start) {
    for (let i = start; i < this.schedule.length; i++) {
      if (this.schedule[i].enabled) return i;
    }
    return this.schedule.length - 1;
  }

  _nextEnabledIdx(after) {
    for (let i = after + 1; i < this.schedule.length; i++) {
      if (this.schedule[i].enabled) return i;
    }
    return -1;
  }

  _currentClassId() {
    return this.schedule[this.sched_idx].id;
  }

  _currentLesson() {
    const cid = this._currentClassId();
    const ladder = LADDERS[cid];
    const idx = Math.min(this.lesson_idx, ladder.length - 1);
    return ladder[idx];
  }

  _updateTipPositions() {
    for (let i = 0; i < 3; i++) {
      const a = BASE_ANGLES[i] + this.wrist_angle + this.finger_t[i];
      this.tip_x[i] = this.finger_r[i] * Math.cos(a);
      this.tip_y[i] = this.finger_r[i] * Math.sin(a);
    }
  }

  _startTrial() {
    const cid = this._currentClassId();
    const lsn = this._currentLesson();
    this.trial_time = 0.0;
    this.trial_count += 1;
    this.hold_accum = 0.0;
    this.trial_contact_bonus_given = false;
    this.trial_seat_bonus_given = false;
    this.d4_released = false;
    this.d4_unwound = false;
    this.d4_unwind_bonus_given = false;
    this.trial_gait_cycles = 0;
    this._gait_stage = 0;
    this._gait_turn_start_phi = 0.0;
    this._gait_release_wrist = 0.0;
    this.slip_timer = 0.0;
    this.slip_cooldown = 3.0 + 2.0 * this.rng.nextFloat();
    this.pending_slip_recovery = false;
    this.last_slip_active = false;

    this.rod_vx = 0.0;
    this.rod_vy = 0.0;
    this.rod_omega = 0.0;
    this.rod_phi = 0.0;
    this.max_phi_trial = 0.0;
    this.thread_depth = 0.0;
    this.rot_click_pulse = 0.0;
    this.d4_min_phi = 0.0;

    if (cid === 'd1') {
      this.rod_x = 0.0;
      this.rod_y = 0.0;
      this.rod_seated = true;
      this.target_turn_rad = 180.0 * DEG2RAD;
      this.wrist_angle = this.rng.uniform(-0.22, 0.22);
      for (let i = 0; i < 3; i++) {
        this.finger_r[i] = this.rng.uniform(58.0, 74.0);
        this.finger_t[i] = this.rng.uniform(-0.10, 0.10);
      }
    } else if (cid === 'd2') {
      const ang = this.rng.uniform(0.0, 2.0 * Math.PI);
      const r0 = this.rng.uniform(2.0, 8.0);
      this.rod_x = r0 * Math.cos(ang);
      this.rod_y = r0 * Math.sin(ang);
      this.rod_seated = true;
      this.target_turn_rad = 180.0 * DEG2RAD;
      this.wrist_angle = this.rng.uniform(-0.18, 0.18);
      for (let i = 0; i < 3; i++) {
        this.finger_r[i] = this.rng.uniform(44.0, 54.0);
        this.finger_t[i] = this.rng.uniform(-0.06, 0.06);
      }
    } else if (cid === 'd3') {
      this.rod_x = 0.0;
      this.rod_y = 0.0;
      this.rod_seated = true;
      this.target_turn_rad = lsn.target_deg * DEG2RAD;
      this.next_click_rad = 12.0 * DEG2RAD;
      this.wrist_angle = lsn.start_w_deg * DEG2RAD + this.rng.uniform(-0.05, 0.05);
      for (let i = 0; i < 3; i++) {
        this.finger_r[i] = this.rng.uniform(43.0, 52.0);
        this.finger_t[i] = this.rng.uniform(-0.05, 0.05);
      }
    } else if (cid === 'd4') {
      this.rod_x = 0.0;
      this.rod_y = 0.0;
      this.rod_seated = true;
      this.target_turn_rad = 180.0 * DEG2RAD;
      this.wrist_angle = lsn.start_w_deg * DEG2RAD;
      for (let i = 0; i < 3; i++) {
        this.finger_r[i] = 36.5;
        this.finger_t[i] = 0.12;
      }
    } else if (cid === 'd5') {
      this.rod_x = 0.0;
      this.rod_y = 0.0;
      this.rod_seated = true;
      this.target_turn_rad = lsn.target_deg * DEG2RAD;
      this.next_click_rad = 28.0 * DEG2RAD;
      this.wrist_angle = this.rng.uniform(-0.20, 0.10);
      for (let i = 0; i < 3; i++) {
        this.finger_r[i] = this.rng.uniform(46.0, 58.0);
        this.finger_t[i] = this.rng.uniform(-0.06, 0.06);
      }
    } else {
      const ang = this.rng.uniform(0.0, 2.0 * Math.PI);
      const off = lsn.offset_px;
      this.rod_x = off * Math.cos(ang);
      this.rod_y = off * Math.sin(ang);
      this.rod_seated = false;
      this.target_turn_rad = lsn.target_deg * DEG2RAD;
      this.next_click_rad = 28.0 * DEG2RAD;
      this.wrist_angle = this.rng.uniform(-0.22, 0.10);
      for (let i = 0; i < 3; i++) {
        this.finger_r[i] = this.rng.uniform(74.0, 84.0);
        this.finger_t[i] = this.rng.uniform(-0.08, 0.08);
      }
    }

    this._updateTipPositions();
    this._computeContactAndSensors(0.0, [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], false);
  }

  _recordTrialOutcome(passed) {
    if (passed) this.total_passes += 1;
    else this.total_fails += 1;

    this.window.push(passed ? 1 : 0);
    if (this.window.length > this.config.window_size) this.window.shift();

    const cid = this._currentClassId();
    const ladder = LADDERS[cid];
    let winSum = 0;
    for (let i = 0; i < this.window.length; i++) winSum += this.window[i];
    if (
      !this.graduated &&
      this.window.length >= this.config.window_size &&
      winSum / this.window.length >= this.config.pass_threshold
    ) {
      this.window = [];
      if (this.lesson_idx + 1 < ladder.length) {
        this.lesson_idx += 1;
      } else {
        if (this.class_completed_days[cid] === null) {
          this.class_completed_days[cid] = this.time / this.config.day_length;
        }
        const nxt = this._nextEnabledIdx(this.sched_idx);
        const delayS = this.schedule[this.sched_idx].delay_sec;
        if (nxt >= 0) {
          this.sched_idx = nxt;
          this.lesson_idx = 0;
          if (delayS > 0.0) {
            this.in_delay = true;
            this.delay_total = delayS;
            this.delay_remaining = delayS;
          }
        } else {
          this.graduated = true;
        }
      }
    }

    this._startTrial();
  }

  _computeContactAndSensors(dt, u, updateRod) {
    const cfg = this.config;
    const cid = this._currentClassId();
    const lsn = this._currentLesson();
    const prevTx = this.tip_x.slice();
    const prevTy = this.tip_y.slice();
    const prevR = this.finger_r.slice();
    const prevT = this.finger_t.slice();
    const prevW = this.wrist_angle;

    let pain = 0.0;
    if (updateRod && dt > 0.0) {
      for (let i = 0; i < 3; i++) {
        const ur = u[2 * i];
        const ut = u[2 * i + 1];
        const comp = ur > 0.0 && this.fn[i] > 0.0 ? Math.max(0.05, 1.0 - 1.15 * this.fn[i]) : 1.0;
        this.finger_r[i] = clamp(
          this.finger_r[i] - ur * comp * cfg.v_rad * dt,
          cfg.r_min,
          cfg.r_max
        );
        this.finger_t[i] = clamp(this.finger_t[i] + ut * cfg.v_tan * dt, -cfg.t_max, cfg.t_max);
      }

      const uw = u[6];
      let newW = this.wrist_angle + uw * cfg.v_wrist * dt;
      if (newW >= cfg.w_max) {
        newW = cfg.w_max;
        if (uw > 0.35) {
          pain = Math.max(pain, 0.25);
          this.total_slam_ticks += 1;
        }
      } else if (newW <= -cfg.w_max) {
        newW = -cfg.w_max;
        if (uw < -0.35) {
          pain = Math.max(pain, 0.25);
          this.total_slam_ticks += 1;
        }
      }
      this.wrist_angle = newW;
      this._updateTipPositions();
    }

    let muEff = cfg.mu_friction;
    if (updateRod && cid === 'd6' && lsn.slip_prob > 0.0 && this.rod_seated) {
      if (this.slip_timer > 0.0) {
        this.slip_timer = Math.max(0.0, this.slip_timer - dt);
        muEff = 0.22;
        this.last_slip_active = true;
      } else {
        this.last_slip_active = false;
        this.slip_cooldown -= dt;
        if (this.slip_cooldown <= 0.0) {
          this.slip_cooldown = 4.2 + 2.5 * this.rng.nextFloat();
          if (this.rng.nextFloat() < lsn.slip_prob && Math.abs(this.rod_omega) > 0.15) {
            this.slip_timer = 0.42;
            this.rod_vx += this.rng.uniform(-16.0, 16.0);
            this.rod_vy += this.rng.uniform(-16.0, 16.0);
            this.rod_omega *= 0.25;
            this.pending_slip_recovery = true;
            this.last_slip_active = true;
          }
        }
      }
    }

    let rodFx = 0.0;
    let rodFy = 0.0;
    let rodTau = 0.0;
    let sumFn = 0.0;
    let sumNx = 0.0;
    let sumNy = 0.0;
    let nContact = 0;
    let maxFn = 0.0;
    const contactR = cfg.rod_radius + cfg.tip_radius;

    for (let i = 0; i < 3; i++) {
      let dx = this.tip_x[i] - this.rod_x;
      let dy = this.tip_y[i] - this.rod_y;
      let dist = Math.hypot(dx, dy);
      const gap = dist - contactR;
      this.prox[i] = Math.exp(-Math.max(0.0, gap) / 28.0);

      if (gap < 0.0) {
        let pen = -gap;
        if (updateRod && pen > 15.5) {
          const pushOut = (pen - 15.5) * 0.65;
          this.finger_r[i] = clamp(this.finger_r[i] + pushOut, cfg.r_min, cfg.r_max);
          const a = BASE_ANGLES[i] + this.wrist_angle + this.finger_t[i];
          this.tip_x[i] = this.finger_r[i] * Math.cos(a);
          this.tip_y[i] = this.finger_r[i] * Math.sin(a);
          dx = this.tip_x[i] - this.rod_x;
          dy = this.tip_y[i] - this.rod_y;
          dist = Math.hypot(dx, dy);
          pen = Math.max(0.0, contactR - dist);
        }

        const invD = 1.0 / Math.max(dist, 1e-6);
        const nx = dx * invD;
        const ny = dy * invD;
        const tx = -ny;
        const ty = nx;

        const fnRaw = clamp(pen / 14.0, 0.0, 1.25);
        const fnI = Math.min(1.0, fnRaw);
        this.fn[i] = fnI;
        if (fnRaw > maxFn) maxFn = fnRaw;
        if (fnI >= 0.08) {
          nContact += 1;
          sumFn += fnI;
          sumNx += fnI * nx;
          sumNy += fnI * ny;
        }

        const vfx = updateRod && dt > 0.0 ? (this.tip_x[i] - prevTx[i]) / dt : 0.0;
        const vfy = updateRod && dt > 0.0 ? (this.tip_y[i] - prevTy[i]) / dt : 0.0;
        const vSurfX = this.rod_vx + this.rod_omega * cfg.rod_radius * tx;
        const vSurfY = this.rod_vy + this.rod_omega * cfg.rod_radius * ty;
        const vRelT = (vfx - vSurfX) * tx + (vfy - vSurfY) * ty;

        const fMax = muEff * fnI;
        const ftSigned = clamp(vRelT * 0.022 * (0.25 + fnI), -fMax, fMax);
        this.ft[i] = clamp(Math.abs(ftSigned) / 0.85, 0.0, 1.0);
        this.slip_flags[i] = Math.abs(ftSigned) >= 0.90 * fMax && fMax > 0.08;

        rodFx += (-nx * fnI + tx * ftSigned) * 210.0;
        rodFy += (-ny * fnI + ty * ftSigned) * 210.0;
        rodTau += ftSigned * 9.2;
      } else {
        this.fn[i] = 0.0;
        this.ft[i] = 0.0;
        this.slip_flags[i] = false;
      }
    }

    if (updateRod && maxFn > 0.92) {
      const crushP = clamp((maxFn - 0.92) * 4.5, 0.0, 0.55);
      pain = Math.max(pain, crushP);
      this.total_crush_ticks += 1;
    }

    let dphi = 0.0;
    if (updateRod && dt > 0.0) {
      const spindleK =
        cid === 'd6'
          ? this.rod_seated
            ? 0.65
            : 0.0
          : lsn.spindle_k !== undefined
            ? Number(lsn.spindle_k)
            : 0.85;

      if (cid === 'd2' && lsn.drift_amp > 0.0) {
        const driftAng = 0.55 * this.time + 1.7 * this.trial_count;
        rodFx += lsn.drift_amp * Math.cos(driftAng);
        rodFy += lsn.drift_amp * Math.sin(driftAng);
      }

      rodFx += -spindleK * 36.0 * this.rod_x - (7.0 + 4.0 * spindleK) * this.rod_vx;
      rodFy += -spindleK * 36.0 * this.rod_y - (7.0 + 4.0 * spindleK) * this.rod_vy;

      this.rod_vx = clamp(this.rod_vx + rodFx * dt, -140.0, 140.0);
      this.rod_vy = clamp(this.rod_vy + rodFy * dt, -140.0, 140.0);
      this.rod_x = clamp(this.rod_x + this.rod_vx * dt, -85.0, 85.0);
      this.rod_y = clamp(this.rod_y + this.rod_vy * dt, -85.0, 85.0);

      const rodDist = Math.hypot(this.rod_x, this.rod_y);
      if (cid === 'd6' && !this.rod_seated && rodDist <= cfg.seat_radius && nContact >= 2) {
        this.rod_seated = true;
        this.total_seats += 1;
        if (!this.trial_seat_bonus_given) {
          this.trial_seat_bonus_given = true;
          this._pending_energy += 0.20;
        }
      }

      const tauStatic = this.rod_seated ? 0.14 : 0.05;
      if (Math.abs(this.rod_omega) < 0.04 && Math.abs(rodTau) <= tauStatic) {
        this.rod_omega = 0.0;
      } else {
        const signO = this.rod_omega > 0.0 ? tauStatic : this.rod_omega < 0.0 ? -tauStatic : 0.0;
        const drag = 3.8 * this.rod_omega + signO;
        this.rod_omega = clamp(this.rod_omega + (rodTau - drag) * dt, -4.5, 4.5);
      }

      dphi = this.rod_omega * dt;
      this.rod_phi += dphi;
      if (dphi > 0.0) this.cum_cw_rad += dphi;
      if (this.rod_phi > this.max_phi_trial) this.max_phi_trial = this.rod_phi;
      if (this.rod_phi < this.d4_min_phi) this.d4_min_phi = this.rod_phi;

      if (this.rod_seated && this.target_turn_rad > 1e-4) {
        this.thread_depth = clamp(this.rod_phi / this.target_turn_rad, 0.0, 1.0);
        if (this.thread_depth > this.max_depth_ever) this.max_depth_ever = this.thread_depth;
      }

      this.rot_click_pulse = this.rot_click_pulse * Math.exp(-dt / 0.24);
      if (dphi > 0.0 && this.rod_seated) {
        this.rot_click_pulse = clamp(this.rot_click_pulse + dphi * 22.0, 0.0, 1.0);
      }
    }

    const rodDist = Math.hypot(this.rod_x, this.rod_y);
    const bal = 1.0 - Math.min(1.0, Math.hypot(sumNx, sumNy) / Math.max(sumFn, 1e-4));
    const ctr = Math.exp(-rodDist / 36.0);
    const crushPen = maxFn > 0.92 ? 0.45 : 1.0;
    const nFac = nContact >= 3 ? 1.0 : nContact === 2 ? 0.72 : 0.18;
    this.opposition_cue = clamp(
      bal * Math.min(1.0, sumFn / 0.50) * ctr * nFac * crushPen,
      0.0,
      1.0
    );

    const wCw = clamp(this.wrist_angle / cfg.w_max, 0.0, 1.0);
    const wCcw = clamp(-this.wrist_angle / cfg.w_max, 0.0, 1.0);
    const seatProx = Math.exp(-rodDist / 32.0);
    const depthCue = clamp(0.30 * seatProx + 0.70 * this.thread_depth, 0.0, 1.0);
    this.last_sensors = [
      this.fn[0],
      this.fn[1],
      this.fn[2],
      this.ft[0],
      this.ft[1],
      this.ft[2],
      this.prox[0],
      this.prox[1],
      this.prox[2],
      wCw,
      wCcw,
      this.opposition_cue,
      this.rot_click_pulse,
      depthCue,
    ];

    if (updateRod && dt > 0.0) {
      const invVr = 1.0 / (cfg.v_rad * dt);
      const invVt = 1.0 / (cfg.v_tan * dt);
      const invVw = 1.0 / (cfg.v_wrist * dt);
      const prop = [];
      for (let i = 0; i < 3; i++) {
        const dr = this.finger_r[i] - prevR[i];
        const vr = -dr * invVr;
        const iso = dr <= 0.0 ? 0.45 * this.fn[i] : 0.0;
        prop.push(clamp(vr + iso, -1.0, 1.0));
        prop.push(clamp((this.finger_t[i] - prevT[i]) * invVt, -1.0, 1.0));
      }
      prop.push(clamp((this.wrist_angle - prevW) * invVw, -1.0, 1.0));
      this.last_proprio = prop;
    } else {
      this.last_proprio = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0];
    }

    if (updateRod) this._updateGaitTracker(nContact, maxFn);
    return pain;
  }

  _updateGaitTracker(nContact, maxFn) {
    if (this._gait_stage === 0) {
      if (nContact >= 2) {
        this._gait_stage = 1;
        this._gait_turn_start_phi = this.rod_phi;
      }
    } else if (this._gait_stage === 1) {
      if (this.rod_phi - this._gait_turn_start_phi >= 12.0 * DEG2RAD) {
        if (maxFn < 0.08) {
          this._gait_stage = 2;
          this._gait_release_wrist = this.wrist_angle;
        }
      } else if (maxFn < 0.05) {
        this._gait_stage = 0;
      }
    } else if (this._gait_stage === 2) {
      if (this._gait_release_wrist - this.wrist_angle >= 12.0 * DEG2RAD && maxFn < 0.12) {
        this._gait_stage = 3;
      } else if (nContact >= 2 && this._gait_release_wrist - this.wrist_angle < 8.0 * DEG2RAD) {
        this._gait_stage = 1;
        this._gait_turn_start_phi = this.rod_phi;
      }
    } else if (this._gait_stage === 3) {
      if (nContact >= 2) {
        this.total_gait_cycles += 1;
        this.trial_gait_cycles += 1;
        this._gait_stage = 1;
        this._gait_turn_start_phi = this.rod_phi;
      }
    }
  }

  _evaluateCurriculum(dt) {
    if (this.in_delay) {
      this.delay_remaining = Math.max(0.0, this.delay_remaining - dt);
      if (this.delay_remaining <= 0.0) {
        this.in_delay = false;
        this._startTrial();
      }
      return;
    }

    const cid = this._currentClassId();
    const lsn = this._currentLesson();
    this.trial_time += dt;

    let nGentle = 0;
    let maxFn = 0.0;
    for (let i = 0; i < 3; i++) {
      if (this.fn[i] >= 0.10 && this.fn[i] <= 0.90) nGentle += 1;
      if (this.fn[i] > maxFn) maxFn = this.fn[i];
    }
    const rodDist = Math.hypot(this.rod_x, this.rod_y);

    if ((cid === 'd2' || cid === 'd6') && rodDist > this.config.drop_radius) {
      this.total_drops += 1;
      this._recordTrialOutcome(false);
      return;
    }

    if (cid === 'd1') {
      const needF = lsn.min_fingers;
      if (nGentle >= needF && this.opposition_cue >= 0.32 && maxFn <= 0.90) {
        if (!this.trial_contact_bonus_given) {
          this.trial_contact_bonus_given = true;
          this._pending_energy += 0.10;
        }
        this.hold_accum += dt;
        if (this.hold_accum >= lsn.hold_sec) {
          this._pending_energy += 0.55;
          this._recordTrialOutcome(true);
          return;
        }
      } else {
        this.hold_accum = Math.max(0.0, this.hold_accum - 0.5 * dt);
      }
    } else if (cid === 'd2') {
      if (nGentle >= 2 && rodDist <= lsn.max_r && this.opposition_cue >= 0.30 && maxFn <= 0.90) {
        if (!this.trial_contact_bonus_given && this.hold_accum >= 0.35) {
          this.trial_contact_bonus_given = true;
          this._pending_energy += 0.12;
        }
        this.hold_accum += dt;
        if (this.hold_accum >= lsn.hold_sec) {
          this._pending_energy += 0.60;
          this._recordTrialOutcome(true);
          return;
        }
      } else {
        this.hold_accum = Math.max(0.0, this.hold_accum - 0.5 * dt);
      }
    } else if (cid === 'd3') {
      if (this.max_phi_trial >= this.next_click_rad && this.next_click_rad < this.target_turn_rad - 0.05) {
        this._pending_energy += 0.10;
        this.next_click_rad += 14.0 * DEG2RAD;
      }
      if (this.rod_phi >= this.target_turn_rad) {
        this._pending_energy += 0.62;
        this._recordTrialOutcome(true);
        return;
      }
    } else if (cid === 'd4') {
      const unscrewedTooMuch = -this.d4_min_phi > lsn.max_back_deg * DEG2RAD;
      if (unscrewedTooMuch) {
        this._recordTrialOutcome(false);
        return;
      }
      const meanFn = (this.fn[0] + this.fn[1] + this.fn[2]) / 3.0;
      const relThresh = lsn.rel_fn !== undefined ? Number(lsn.rel_fn) : 0.14;
      if (meanFn <= relThresh && maxFn <= relThresh + 0.12) {
        if (!this.d4_released) {
          this.d4_released = true;
          if (!this.trial_contact_bonus_given) {
            this.trial_contact_bonus_given = true;
            this._pending_energy += 0.14;
          }
        }
      }
      if (
        this.d4_released &&
        meanFn <= relThresh + 0.04 &&
        this.wrist_angle <= lsn.unwind_deg * DEG2RAD
      ) {
        this.d4_unwound = true;
        if (!this.d4_unwind_bonus_given) {
          this.d4_unwind_bonus_given = true;
          this._pending_energy += lsn.need_regrip ? 0.24 : 0.62;
        }
        if (!lsn.need_regrip) {
          this.total_d4_resets += 1;
          this._recordTrialOutcome(true);
          return;
        }
      }
      if (lsn.need_regrip && this.d4_unwound && nGentle >= 2 && this.opposition_cue >= 0.28) {
        this.total_d4_resets += 1;
        this._pending_energy += 0.55;
        this._recordTrialOutcome(true);
        return;
      }
    } else if (cid === 'd5') {
      if (this.max_phi_trial >= this.next_click_rad && this.next_click_rad < this.target_turn_rad - 0.05) {
        this._pending_energy += 0.14;
        this.next_click_rad += 32.0 * DEG2RAD;
      }
      if (this.rod_phi >= this.target_turn_rad) {
        this.total_screw_completions += 1;
        this._pending_energy += 0.75;
        this._recordTrialOutcome(true);
        return;
      }
    } else {
      if (this.rod_seated) {
        if (this.pending_slip_recovery && this.slip_timer <= 0.0 && nGentle >= 2 && this.rod_omega > 0.12) {
          this.pending_slip_recovery = false;
          this.total_slip_recoveries += 1;
          this._pending_energy += 0.14;
        }
        if (this.max_phi_trial >= this.next_click_rad && this.next_click_rad < this.target_turn_rad - 0.05) {
          this._pending_energy += 0.14;
          this.next_click_rad += 32.0 * DEG2RAD;
        }
        if (this.rod_phi >= this.target_turn_rad) {
          this.total_screw_completions += 1;
          this._pending_energy += 0.80;
          this._recordTrialOutcome(true);
          return;
        }
      }
    }

    if (this.trial_time >= lsn.time_limit) {
      this._recordTrialOutcome(false);
    }
  }

  step(agent, emitTelemetry = true) {
    const dt = this.config.dt;
    const circadian = (this.time / this.config.day_length) % 1.0;
    const obs = {
      sensors: this.last_sensors.slice(),
      proprio: this.last_proprio.slice(),
      pain: this.last_pain,
      absorbed_energy: this._pending_energy,
      circadian_phase: circadian,
      dt,
    };
    this.last_energy = this._pending_energy;
    this._pending_energy = 0.0;

    const act = agent.step(obs);
    const rawU = act && act.actuators ? act.actuators : [];
    const u = new Array(7);
    for (let i = 0; i < 7; i++) {
      u[i] = i < rawU.length ? clamp(Number(rawU[i]), -1.0, 1.0) : 0.0;
    }
    this.last_actuators = u;

    this.time += dt;
    this.tick += 1;
    this.last_pain = this._computeContactAndSensors(dt, u, true);
    this._evaluateCurriculum(dt);

    return emitTelemetry ? this.telemetry() : null;
  }

  telemetry() {
    const cid = this._currentClassId();
    const lsn = this._currentLesson();
    let winPasses = 0;
    for (let i = 0; i < this.window.length; i++) winPasses += this.window[i];
    const winRate = this.window.length > 0 ? winPasses / this.window.length : 0.0;
    return {
      time: this.time,
      day: this.time / this.config.day_length,
      circadian_phase: (this.time / this.config.day_length) % 1.0,
      actuators: this.last_actuators.slice(),
      sensors: this.last_sensors.slice(),
      proprio: this.last_proprio.slice(),
      pain: this.last_pain,
      energy: this.last_energy,
      rig: {
        wrist_angle: this.wrist_angle,
        wrist_deg: this.wrist_angle * RAD2DEG,
        w_max: this.config.w_max,
        finger_r: this.finger_r.slice(),
        finger_t: this.finger_t.slice(),
        tip_x: this.tip_x.slice(),
        tip_y: this.tip_y.slice(),
        fn: this.fn.slice(),
        ft: this.ft.slice(),
        prox: this.prox.slice(),
        slip: this.slip_flags.slice(),
        slip_active: this.last_slip_active,
      },
      rod: {
        x: this.rod_x,
        y: this.rod_y,
        phi: this.rod_phi,
        phi_deg: this.rod_phi * RAD2DEG,
        target_deg: this.target_turn_rad * RAD2DEG,
        omega: this.rod_omega,
        seated: this.rod_seated,
        depth: this.thread_depth,
        opposition: this.opposition_cue,
        radius: this.config.rod_radius,
      },
      curriculum: {
        current_class: cid,
        class_name: CLASS_META[cid].name,
        class_short: CLASS_META[cid].short,
        lesson_idx: this.lesson_idx,
        lesson_count: LADDERS[cid].length,
        stage: lsn.stage,
        graduated: this.graduated,
        in_delay: this.in_delay,
        delay_remaining: this.delay_remaining,
        delay_total: this.delay_total,
        trial_time: this.trial_time,
        trial_time_limit: lsn.time_limit,
        window_passes: winPasses,
        window_len: this.window.length,
        window_rate: winRate,
        pass_threshold: this.config.pass_threshold,
        total_passes: this.total_passes,
        total_fails: this.total_fails,
        hold_accum: this.hold_accum,
        d4_released: this.d4_released,
        d4_unwound: this.d4_unwound,
        class_completed_days: { ...this.class_completed_days },
        schedule: this.schedule.map((e) => ({ ...e })),
      },
      metrics: {
        gait_cycles: this.total_gait_cycles,
        trial_gait_cycles: this.trial_gait_cycles,
        screw_completions: this.total_screw_completions,
        d4_resets: this.total_d4_resets,
        seats: this.total_seats,
        slip_recoveries: this.total_slip_recoveries,
        drops: this.total_drops,
        crush_ticks: this.total_crush_ticks,
        slam_ticks: this.total_slam_ticks,
        cum_cw_deg: this.cum_cw_rad * RAD2DEG,
        max_depth_ever: this.max_depth_ever,
      },
    };
  }
}
