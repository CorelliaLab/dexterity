/**
 * Blind Manipulation & Delayed-Gratification Lab World (Demo 04 — Exact 1-to-1 JS Mirror).
 *
 * Strictly adheres to the zero-cheat `BlackBoxAgent` boundary (`PortConfig(M=4, K=7, P=4)`)
 * with zero changes to the organism core.
 *
 * Sensors (K=7):
 *   v4.2 (Default — Option B Stereo Burrow Port):
 *     s[0], s[1] : Unheld Item stereo odor (Left, Right)
 *     s[2], s[3] : Burrow / Waypoint doorway stereo odor (Left, Right)
 *     s[4]       : Edible-Food snout contact (-> u_eat)
 *     s[5]       : Carry-Object snout contact (-> u_grip)
 *     s[6]       : Jaw load (1.0 carrying object, 0.0 empty)
 *   v4.1 / v4.0 (Legacy):
 *     s[0], s[1] : Edible Food stereo odor (Left, Right)
 *     s[2], s[3] : Hot-Potato stereo odor (Left, Right)
 *     s[4]       : Scalar Burrow odor (0.55 * exp(-d_edge / 195) outside -> 1.0 inside)
 *     s[5]       : Jaw load (1.0 carrying potato, 0.0 empty)
 *     s[6]       : Generic snout contact
 *
 * LIMA Invariant: `Observation.pain` is reserved EXCLUSIVELY for outer wall impacts.
 */

import { createPortConfig } from '../../../organism/js/interface.js';
import { Mulberry32 } from '../../../organism/js/prng.js';

export const CLASS_META = Object.freeze({
  c1: Object.freeze({
    code: 'C1',
    name: 'Eat vs. Grab',
    short: 'Eat / Grab',
    summary: 'Separate edible Food (u_eat) & non-edible Potato (u_grip)',
  }),
  c2: Object.freeze({
    code: 'C2',
    name: 'Potato & Shrinking Burrow',
    short: 'Shrinking Burrow',
    summary: 'Cooling hot-potato hold milestones + burrow shrinks 100%/85% -> 1x1',
  }),
  c3: Object.freeze({
    code: 'C3',
    name: 'Marshmallow Gate',
    short: 'Marshmallow Gate',
    summary: 'Forced-choice 1x now vs. 2x/3x behind non-painful timed gate',
  }),
  g1: Object.freeze({
    code: 'G1',
    name: 'Eat vs. Grab',
    short: 'Eat / Grab',
    summary: 'Stereo item chemotaxis + Food touch (u_eat) vs. Object touch (u_grip)',
  }),
  g2: Object.freeze({
    code: 'G2',
    name: 'Hold Still (Endurance)',
    short: 'Pure Hold',
    summary: 'Pure grip inhibition 0.35s -> 4.0s with Trainer Take-Away (no hot-potato)',
  }),
  g3: Object.freeze({
    code: 'G3',
    name: 'Carry to Waypoint',
    short: 'Stereo Carry',
    summary: 'Carry along stereo Waypoint scent (s[2..3]) to 2x2 with Trainer Take-Away',
  }),
  g4: Object.freeze({
    code: 'G4',
    name: 'Drop at Burrow',
    short: 'Burrow Drop',
    summary: 'Contextual release inside Burrow (0 snacks) shrinking to 2x2',
  }),
  g45: Object.freeze({
    code: 'G4.5',
    name: 'The Return Journey',
    short: 'Return Journey',
    summary: 'Leave nest (4.5A) -> Drop pays food outside (4.5B) -> Bridge to next pickup (4.5C)',
  }),
  g5r: Object.freeze({
    code: 'G5',
    name: 'Continuous 2x Relay',
    short: '2x Relay',
    summary: 'Multi-axis relaxed continuous 2-object relay (0 resets, 0 outside food) -> 2x2 & 1x1',
  }),
  g5: Object.freeze({
    code: 'G5',
    name: 'Marshmallow Gate',
    short: 'Marshmallow Gate',
    summary: 'Forced-choice 1x now vs. 2x/3x behind non-painful timed gate (0 -> 16s)',
  }),
  g6: Object.freeze({
    code: 'G6',
    name: 'Marshmallow Gate',
    short: 'Marshmallow Gate',
    summary: 'Forced-choice 1x now vs. 2x/3x behind non-painful timed gate (0 -> 16s)',
  }),
});

export const DEFAULT_SCHEDULE_V40 = Object.freeze([
  Object.freeze({ id: 'c1', enabled: true, delay_after_sec: 0.0 }),
  Object.freeze({ id: 'c2', enabled: true, delay_after_sec: 0.0 }),
  Object.freeze({ id: 'c3', enabled: true, delay_after_sec: 0.0 }),
]);

export const DEFAULT_SCHEDULE_V42 = Object.freeze([
  Object.freeze({ id: 'g1', enabled: true, delay_after_sec: 0.0 }),
  Object.freeze({ id: 'g2', enabled: true, delay_after_sec: 0.0 }),
  Object.freeze({ id: 'g3', enabled: true, delay_after_sec: 0.0 }),
  Object.freeze({ id: 'g4', enabled: true, delay_after_sec: 0.0 }),
  Object.freeze({ id: 'g5', enabled: true, delay_after_sec: 0.0 }),
]);

export const DEFAULT_SCHEDULE_V43 = Object.freeze([
  Object.freeze({ id: 'g1', enabled: true, delay_after_sec: 0.0 }),
  Object.freeze({ id: 'g2', enabled: true, delay_after_sec: 0.0 }),
  Object.freeze({ id: 'g3', enabled: true, delay_after_sec: 0.0 }),
  Object.freeze({ id: 'g4', enabled: true, delay_after_sec: 0.0 }),
  Object.freeze({ id: 'g45', enabled: true, delay_after_sec: 0.0 }),
  Object.freeze({ id: 'g5r', enabled: true, delay_after_sec: 0.0 }),
  Object.freeze({ id: 'g6', enabled: true, delay_after_sec: 0.0 }),
]);

export const DEFAULT_SCHEDULE = DEFAULT_SCHEDULE_V43;

export const C2_LADDER_V40 = Object.freeze([
  Object.freeze({ w: 510.0, h: 420.0, hold_sec: 0.30, hold_snack: 0.14, edge_d: 24.0, stage: 'Outside (85%)' }),
  Object.freeze({ w: 440.0, h: 380.0, hold_sec: 0.75, hold_snack: 0.11, edge_d: 36.0, stage: 'Outside (66%)' }),
  Object.freeze({ w: 360.0, h: 330.0, hold_sec: 1.25, hold_snack: 0.08, edge_d: 54.0, stage: 'Shrink + Carry' }),
  Object.freeze({ w: 280.0, h: 270.0, hold_sec: 1.80, hold_snack: 0.05, edge_d: 76.0, stage: 'Shrink + Carry' }),
  Object.freeze({ w: 200.0, h: 200.0, hold_sec: 2.30, hold_snack: 0.02, edge_d: 102.0, stage: 'Shrink + Carry' }),
  Object.freeze({ w: 120.0, h: 120.0, hold_sec: 2.60, hold_snack: 0.00, edge_d: 132.0, stage: '2x2 (No Snack)' }),
  Object.freeze({ w: 60.0, h: 60.0, hold_sec: 2.80, hold_snack: 0.00, edge_d: 162.0, stage: '1x1 (No Snack)' }),
]);

export const C2_LADDER_V41 = Object.freeze([
  Object.freeze({ w: 600.0, h: 420.0, hold_sec: 0.00, hold_snack: 0.00, edge_d: -150.0, stage: 'Full-World Burrow' }),
  Object.freeze({ w: 520.0, h: 420.0, hold_sec: 0.00, hold_snack: 0.00, edge_d: -70.0, stage: 'Inside -> Edge' }),
  Object.freeze({ w: 460.0, h: 390.0, hold_sec: 0.00, hold_snack: 0.00, edge_d: -22.0, stage: 'Inside Rim' }),
  Object.freeze({ w: 440.0, h: 380.0, hold_sec: 0.35, hold_snack: 0.10, edge_d: 20.0, stage: 'Just Outside' }),
  Object.freeze({ w: 390.0, h: 350.0, hold_sec: 0.80, hold_snack: 0.08, edge_d: 44.0, stage: 'Outside (Large)' }),
  Object.freeze({ w: 300.0, h: 280.0, hold_sec: 1.30, hold_snack: 0.05, edge_d: 72.0, stage: 'Shrink + Carry' }),
  Object.freeze({ w: 200.0, h: 200.0, hold_sec: 1.80, hold_snack: 0.02, edge_d: 102.0, stage: 'Shrink + Carry' }),
  Object.freeze({ w: 120.0, h: 120.0, hold_sec: 2.30, hold_snack: 0.00, edge_d: 132.0, stage: '2x2 (No Snack)' }),
  Object.freeze({ w: 60.0, h: 60.0, hold_sec: 2.60, hold_snack: 0.00, edge_d: 162.0, stage: '1x1 (No Snack)' }),
]);

export const C2_LADDER = C2_LADDER_V41;

export const G2_LADDER = Object.freeze([
  Object.freeze({ hold_sec: 0.35, stage: 'Quick Hold' }),
  Object.freeze({ hold_sec: 0.85, stage: 'Short Hold' }),
  Object.freeze({ hold_sec: 1.60, stage: 'Steady Hold' }),
  Object.freeze({ hold_sec: 2.70, stage: 'Long Hold' }),
  Object.freeze({ hold_sec: 4.00, stage: 'Fluent Hold' }),
]);

export const G3_LADDER = Object.freeze([
  Object.freeze({ w: 380.0, h: 340.0, edge_d: 18.0, stage: 'Wide Waypoint' }),
  Object.freeze({ w: 260.0, h: 240.0, edge_d: 40.0, stage: 'Medium Waypoint' }),
  Object.freeze({ w: 180.0, h: 180.0, edge_d: 66.0, stage: 'Compact Waypoint' }),
  Object.freeze({ w: 120.0, h: 120.0, edge_d: 96.0, stage: '2x2 Waypoint' }),
]);

export const G3_ZINGER_1X1 = Object.freeze({ w: 60.0, h: 60.0, edge_d: 124.0, stage: '1x1 Zinger' });

export const G4_LADDER = Object.freeze([
  Object.freeze({ w: 500.0, h: 400.0, edge_d: -60.0, relay: 1, start_reset: true, stage: 'Inside Drop' }),
  Object.freeze({ w: 360.0, h: 320.0, edge_d: 18.0, relay: 1, start_reset: true, stage: 'Just Outside' }),
  Object.freeze({ w: 240.0, h: 220.0, edge_d: 42.0, relay: 1, start_reset: true, stage: 'Medium Carry' }),
  Object.freeze({ w: 160.0, h: 160.0, edge_d: 68.0, relay: 1, start_reset: true, stage: 'Small Carry' }),
  Object.freeze({ w: 120.0, h: 120.0, edge_d: 96.0, relay: 1, start_reset: false, stage: '2x2 Free-Drop' }),
  Object.freeze({ w: 120.0, h: 120.0, edge_d: 96.0, relay: 2, start_reset: false, stage: '2x2 Relay (2x)' }),
  Object.freeze({ w: 60.0, h: 60.0, edge_d: 120.0, relay: 2, start_reset: false, stage: '1x1 Relay (2x)' }),
]);

export const G4_LADDER_V43 = Object.freeze([
  Object.freeze({ w: 500.0, h: 400.0, edge_d: -60.0, relay: 1, start_reset: true, stage: 'Inside Drop' }),
  Object.freeze({ w: 360.0, h: 320.0, edge_d: 18.0, relay: 1, start_reset: true, stage: 'Just Outside' }),
  Object.freeze({ w: 240.0, h: 220.0, edge_d: 42.0, relay: 1, start_reset: true, stage: 'Medium Carry' }),
  Object.freeze({ w: 160.0, h: 160.0, edge_d: 68.0, relay: 1, start_reset: true, stage: 'Small Carry' }),
  Object.freeze({ w: 120.0, h: 120.0, edge_d: 84.0, relay: 1, start_reset: true, stage: '2x2 Drop' }),
]);

export const G45_LADDER = Object.freeze([
  Object.freeze({ mode: 'leave', w: 120.0, h: 120.0, obj_d: 0.0, food_d: 26.0, food_prob: 1.0, bridge_energy: 0.36, stage: '4.5A Leave (Close)' }),
  Object.freeze({ mode: 'leave', w: 120.0, h: 120.0, obj_d: 0.0, food_d: 62.0, food_prob: 1.0, bridge_energy: 0.36, stage: '4.5A Leave (Mid)' }),
  Object.freeze({ mode: 'drop_out_food', w: 120.0, h: 120.0, obj_d: 28.0, food_d: 26.0, food_prob: 1.0, bridge_energy: 0.36, stage: '4.5B Drop->OutFood' }),
  Object.freeze({ mode: 'drop_out_food', w: 120.0, h: 120.0, obj_d: 42.0, food_d: 38.0, food_prob: 1.0, bridge_energy: 0.36, stage: '4.5B OutFood (Mid)' }),
  Object.freeze({ mode: 'bridge', w: 120.0, h: 120.0, obj_d: 28.0, food_d: 26.0, food_prob: 1.0, bridge_energy: 0.20, stage: '4.5C Bridge (100%)' }),
  Object.freeze({ mode: 'bridge', w: 120.0, h: 120.0, obj_d: 38.0, food_d: 36.0, food_prob: 0.50, bridge_energy: 0.16, stage: '4.5C Bridge (50%)' }),
]);

export const G5_RELAY_LADDER = Object.freeze([
  Object.freeze({ w: 160.0, h: 160.0, edge_d: 24.0, relay: 2, stage: 'Relaxed 2x Relay' }),
  Object.freeze({ w: 120.0, h: 120.0, edge_d: 28.0, relay: 2, stage: '2x2 Close Relay' }),
  Object.freeze({ w: 120.0, h: 120.0, edge_d: 56.0, relay: 2, stage: '2x2 Mid Relay' }),
  Object.freeze({ w: 120.0, h: 120.0, edge_d: 88.0, relay: 2, stage: '2x2 Far Relay' }),
  Object.freeze({ w: 60.0, h: 60.0, edge_d: 108.0, relay: 2, stage: '1x1 Relay (2x)' }),
]);

export const C3_LADDER = Object.freeze([
  Object.freeze({ delay_sec: 0.0, delayed_count: 2 }),
  Object.freeze({ delay_sec: 1.5, delayed_count: 2 }),
  Object.freeze({ delay_sec: 3.5, delayed_count: 2 }),
  Object.freeze({ delay_sec: 6.5, delayed_count: 2 }),
  Object.freeze({ delay_sec: 11.0, delayed_count: 3 }),
  Object.freeze({ delay_sec: 16.0, delayed_count: 3 }),
]);

export const G6_UNSEEN_LADDER = Object.freeze([
  Object.freeze({ delay_sec: 0.8, delayed_count: 2, pad_size: 140.0, has_temptation: false, pad_dx: 80.0, pad_cy: 215.0, imm_dx: 0.0, imm_y: 0.0, iti_imm_sec: 0.0, stage: 'Charge Pad (0.8s)' }),
  Object.freeze({ delay_sec: 2.2, delayed_count: 3, pad_size: 140.0, has_temptation: false, pad_dx: 115.0, pad_cy: 185.0, imm_dx: 0.0, imm_y: 0.0, iti_imm_sec: 0.0, stage: 'Charge Pad (2.2s)' }),
  Object.freeze({ delay_sec: 2.5, delayed_count: 3, pad_size: 140.0, has_temptation: true, pad_dx: 120.0, pad_cy: 195.0, imm_dx: 215.0, imm_y: 115.0, iti_imm_sec: 18.0, stage: 'Leave It · Far (2.5s)' }),
  Object.freeze({ delay_sec: 3.5, delayed_count: 3, pad_size: 135.0, has_temptation: true, pad_dx: 155.0, pad_cy: 155.0, imm_dx: 155.0, imm_y: 155.0, iti_imm_sec: 20.0, stage: 'Leave It · Equal (3.5s)' }),
  Object.freeze({ delay_sec: 5.0, delayed_count: 3, pad_size: 130.0, has_temptation: true, pad_dx: 160.0, pad_cy: 140.0, imm_dx: 105.0, imm_y: 210.0, iti_imm_sec: 22.0, stage: 'Leave It · Closer (5.0s)' }),
  Object.freeze({ delay_sec: 8.0, delayed_count: 3, pad_size: 125.0, has_temptation: true, pad_dx: 165.0, pad_cy: 135.0, imm_dx: 90.0, imm_y: 220.0, iti_imm_sec: 25.0, stage: 'Silent Wait (8.0s)' }),
  Object.freeze({ delay_sec: 12.0, delayed_count: 3, pad_size: 120.0, has_temptation: true, pad_dx: 165.0, pad_cy: 135.0, imm_dx: 75.0, imm_y: 228.0, iti_imm_sec: 28.0, stage: 'Silent Wait (12.0s)' }),
]);

export function normalizedLogKnee(logK = 0.08, xMax = 100.0) {
  const alpha = Math.max(1e-6, logK * xMax);
  const lnTerm = Math.log(1.0 + alpha);
  const xTilde = (1.0 / lnTerm) - (1.0 / alpha);
  const yStar = Math.log(1.0 + alpha * xTilde) / lnTerm;
  return [xTilde, yStar];
}

export function exponentialCurve(u, beta = 2.2) {
  const uC = Math.max(0.0, Math.min(1.0, Number(u)));
  if (Math.abs(beta) < 1e-6) return uC;
  return (Math.exp(beta * uC) - 1.0) / (Math.exp(beta) - 1.0);
}

export function createManipulationLabConfig(overrides = {}) {
  return Object.freeze({
    width: 600.0,
    height: 420.0,
    grid_cell: 60.0,
    body_radius: 14.0,
    nose_offset: 20.0,
    nose_angle: 0.48,
    item_radius: 12.0,
    interact_radius: 28.0,
    max_speed: 125.0,
    max_turn: 3.2,
    carry_speed_scale: 0.70,
    scent_lambda: 195.0,
    zone_scent_lambda: 195.0,
    food_energy: 0.36,
    c1_grab_snack: 0.30,
    c2_drop_energy: 0.36,
    relay_first_energy: 0.16,
    potato_cool_sec: 4.5,
    day_period_sec: 150.0,
    grab_threshold: 0.35,
    drop_threshold: -0.35,
    eat_threshold: 0.35,
    dt: 1.0 / 60.0,
    seed: 101,

    x_max: 100.0,
    log_k: 0.08,
    spacing_power: 1.85,
    knee_stop_frac: 0.48,
    exp_beta: 2.2,
    c1_d_target_v44: 320.0,
    c1_lessons: 6,
    c1_d_min: 30.0,
    c1_d_max: 430.0,
    pass_threshold: 0.75,
    window_size: 8,
    min_trials_promote: 4,
    variance_frac: 0.08,
    curveball_prob: 0.15,
    zinger_prob: 0.10,

    schedule: null,
    lab_version: '4.4',
    ...overrides,
  });
}

function resolveLabVersion(raw) {
  const s = String(raw);
  if (s === '4.0' || s === '4.1' || s === '4.2' || s === '4.3' || s === '4.4') return s;
  return '4.4';
}

function defaultScheduleFor(labVersion) {
  if (labVersion === '4.3' || labVersion === '4.4') return DEFAULT_SCHEDULE_V43;
  if (labVersion === '4.2') return DEFAULT_SCHEDULE_V42;
  return DEFAULT_SCHEDULE_V40;
}

function getC2Ladder(labVersion) {
  return labVersion === '4.0' ? C2_LADDER_V40 : C2_LADDER_V41;
}

function getG4Ladder(labVersion) {
  return labVersion === '4.3' || labVersion === '4.4' ? G4_LADDER_V43 : G4_LADDER;
}

function normalizeSchedule(raw, labVersion = '4.4') {
  const defaults = defaultScheduleFor(labVersion);
  const validIds = new Set(defaults.map((d) => d.id));
  const out = [];
  const seen = new Set();
  if (Array.isArray(raw)) {
    for (const entry of raw) {
      const cid = String(entry?.id ?? '');
      if (validIds.has(cid) && !seen.has(cid)) {
        seen.add(cid);
        out.push({
          id: cid,
          enabled: Boolean(entry.enabled ?? true),
          delay_after_sec: Math.max(0.0, Number(entry.delay_after_sec ?? 0.0)),
        });
      }
    }
  }
  for (const d of defaults) {
    if (!seen.has(d.id)) out.push({ ...d });
  }
  if (!out.some((e) => e.enabled)) out[0].enabled = true;
  return out;
}

function buildC1Curve(c, labVersion = '4.3') {
  const n = Math.max(2, c.c1_lessons);
  const pts = [];
  if (labVersion === '4.4') {
    for (let idx = 0; idx < n; idx++) {
      const frac = idx / (n - 1);
      const xVal = c.x_max * frac;
      const yFrac = exponentialCurve(frac, c.exp_beta);
      const val = c.c1_d_min + (c.c1_d_target_v44 - c.c1_d_min) * yFrac;
      pts.push({ lesson_idx: idx, x: xVal, y_frac: yFrac, value: val });
    }
    return pts;
  }
  const denom = Math.log(1.0 + c.log_k * c.x_max);
  const xEnd = c.x_max * c.knee_stop_frac;
  for (let idx = 0; idx < n; idx++) {
    const frac = idx / (n - 1);
    const xVal = xEnd * Math.pow(frac, c.spacing_power);
    const yFrac = Math.log(1.0 + c.log_k * xVal) / denom;
    const val = c.c1_d_min + (c.c1_d_max - c.c1_d_min) * yFrac;
    pts.push({ lesson_idx: idx, x: xVal, y_frac: yFrac, value: val });
  }
  return pts;
}

function buildC2Curve(c, labVersion) {
  const ladder = getC2Ladder(labVersion);
  const n = ladder.length;
  const xEnd = c.x_max * c.knee_stop_frac;
  const arenaArea = c.width * c.height;
  const pts = [];
  for (let idx = 0; idx < n; idx++) {
    const step = ladder[idx];
    const frac = idx / (n - 1);
    const xVal = xEnd * Math.pow(frac, 1.35);
    const areaPct = (100.0 * (step.w * step.h)) / arenaArea;
    pts.push({
      lesson_idx: idx,
      x: xVal,
      y_frac: 1.0 - areaPct / 100.0,
      value: areaPct,
      w: step.w,
      h: step.h,
      hold_sec: step.hold_sec,
      hold_snack: step.hold_snack,
      edge_d: step.edge_d,
      stage: step.stage,
    });
  }
  return pts;
}

function buildG2Curve(c, labVersion = '4.3') {
  const n = G2_LADDER.length;
  const xEnd = c.x_max * c.knee_stop_frac;
  const maxH = Math.max(1.0, G2_LADDER[n - 1].hold_sec);
  const pts = [];
  for (let idx = 0; idx < n; idx++) {
    const step = G2_LADDER[idx];
    const frac = idx / (n - 1);
    const xVal = labVersion === '4.4' ? c.x_max * frac : xEnd * Math.pow(frac, 1.35);
    pts.push({
      lesson_idx: idx,
      x: xVal,
      y_frac: step.hold_sec / maxH,
      value: step.hold_sec,
      hold_sec: step.hold_sec,
      stage: step.stage,
    });
  }
  return pts;
}

function buildZoneLadderCurve(c, ladder, labVersion = '4.3') {
  const n = ladder.length;
  const xEnd = c.x_max * c.knee_stop_frac;
  const arenaArea = c.width * c.height;
  const pts = [];
  for (let idx = 0; idx < n; idx++) {
    const step = ladder[idx];
    const frac = idx / (n - 1);
    const xVal = labVersion === '4.4' ? c.x_max * frac : xEnd * Math.pow(frac, 1.30);
    const areaPct = (100.0 * (step.w * step.h)) / arenaArea;
    pts.push({
      lesson_idx: idx,
      x: xVal,
      y_frac: 1.0 - areaPct / 100.0,
      value: areaPct,
      w: step.w,
      h: step.h,
      edge_d: step.edge_d,
      relay: step.relay ?? 1,
      stage: step.stage,
    });
  }
  return pts;
}

function buildG45Curve(c, labVersion = '4.3') {
  const n = G45_LADDER.length;
  const xEnd = c.x_max * c.knee_stop_frac;
  const pts = [];
  for (let idx = 0; idx < n; idx++) {
    const step = G45_LADDER[idx];
    const frac = idx / (n - 1);
    const xVal = labVersion === '4.4' ? c.x_max * frac : xEnd * Math.pow(frac, 1.35);
    pts.push({
      lesson_idx: idx,
      x: xVal,
      y_frac: frac,
      value: idx + 1.0,
      mode: step.mode,
      w: step.w,
      h: step.h,
      obj_d: step.obj_d,
      food_d: step.food_d,
      food_prob: step.food_prob,
      bridge_energy: step.bridge_energy,
      stage: step.stage,
    });
  }
  return pts;
}

function buildG5RCurve(c, labVersion = '4.3') {
  const n = G5_RELAY_LADDER.length;
  const xEnd = c.x_max * c.knee_stop_frac;
  const arenaArea = c.width * c.height;
  const minD = G5_RELAY_LADDER[0].edge_d;
  const maxD = Math.max(minD + 1.0, G5_RELAY_LADDER[n - 1].edge_d);
  const pts = [];
  for (let idx = 0; idx < n; idx++) {
    const step = G5_RELAY_LADDER[idx];
    const frac = idx / (n - 1);
    const xVal = labVersion === '4.4' ? c.x_max * frac : xEnd * Math.pow(frac, 1.30);
    const areaPct = (100.0 * (step.w * step.h)) / arenaArea;
    pts.push({
      lesson_idx: idx,
      x: xVal,
      y_frac: (step.edge_d - minD) / (maxD - minD),
      value: step.edge_d,
      area_pct: areaPct,
      w: step.w,
      h: step.h,
      edge_d: step.edge_d,
      relay: step.relay,
      stage: step.stage,
    });
  }
  return pts;
}

function buildC3Curve(c, labVersion = '4.3') {
  if (labVersion === '4.4') {
    const n = G6_UNSEEN_LADDER.length;
    const maxD = Math.max(1.0, G6_UNSEEN_LADDER[n - 1].delay_sec);
    const pts = [];
    for (let idx = 0; idx < n; idx++) {
      const step = G6_UNSEEN_LADDER[idx];
      const frac = idx / (n - 1);
      pts.push({
        lesson_idx: idx,
        x: c.x_max * frac,
        y_frac: step.delay_sec / maxD,
        value: step.delay_sec,
        delayed_count: step.delayed_count,
        has_temptation: step.has_temptation,
        stage: step.stage,
      });
    }
    return pts;
  }
  const n = C3_LADDER.length;
  const xEnd = c.x_max * c.knee_stop_frac;
  const maxD = Math.max(1.0, C3_LADDER[n - 1].delay_sec);
  const pts = [];
  for (let idx = 0; idx < n; idx++) {
    const step = C3_LADDER[idx];
    const frac = idx / (n - 1);
    const xVal = xEnd * Math.pow(frac, 1.45);
    pts.push({
      lesson_idx: idx,
      x: xVal,
      y_frac: step.delay_sec / maxD,
      value: step.delay_sec,
      delayed_count: step.delayed_count,
    });
  }
  return pts;
}

export class ManipulationLabWorld {
  static PORT_SPEC = createPortConfig({ num_actuators: 4, num_sensors: 7, num_proprio: 4 });

  constructor(config = null) {
    this.config = config || createManipulationLabConfig();
    this.lab_version = resolveLabVersion(this.config.lab_version);
    this._c2Ladder = getC2Ladder(this.lab_version);
    this._g4Ladder = getG4Ladder(this.lab_version);
    this._rng = new Mulberry32(this.config.seed);
    this._c1Curve = buildC1Curve(this.config, this.lab_version);
    this._c2Curve = buildC2Curve(this.config, this.lab_version);
    this._c3Curve = buildC3Curve(this.config, this.lab_version);
    this._g2Curve = buildG2Curve(this.config, this.lab_version);
    this._g3Curve = buildZoneLadderCurve(this.config, G3_LADDER, this.lab_version);
    this._g4Curve = buildZoneLadderCurve(this.config, this._g4Ladder, this.lab_version);
    this._g45Curve = buildG45Curve(this.config, this.lab_version);
    this._g5rCurve = buildG5RCurve(this.config, this.lab_version);
    this.reset();
  }

  reset(seed = null, schedule = null) {
    if (seed !== null && seed !== undefined) {
      this._rng = new Mulberry32(seed);
    } else {
      this._rng = new Mulberry32(this.config.seed);
    }

    const c = this.config;
    const rawSched = schedule !== null && schedule !== undefined ? schedule : c.schedule;
    this.schedule = normalizeSchedule(rawSched, this.lab_version);
    this.enabled_sequence = this.schedule.filter((e) => e.enabled);

    this.tick = 0;
    this.time = 0.0;
    this._initialPhase = 0.15;
    this.day_num = 0;
    this.circadian_phase = this._initialPhase;

    this.x = c.width * 0.5;
    this.y = c.height * 0.5;
    this.theta = this._rng.uniform(-Math.PI, Math.PI);
    this.v_fwd = 0.0;
    this.omega = 0.0;
    this.jaw_grip_pos = 0.0;
    this.bite_jaw_pos = 0.0;

    this._nextItemId = 1;
    this.items = [];
    this.held_item_id = null;
    this.zone_active = false;
    this.zone_x = 480.0;
    this.zone_y = 0.0;
    this.zone_w = 120.0;
    this.zone_h = 120.0;

    this.gate_active = false;
    this.gate_side = 'left';
    this.gate_rect = [30.0, 25.0, 210.0, 175.0];
    this.gate_delay_total = 0.0;
    this.gate_delay_remaining = 0.0;
    this.gate_open = true;
    this.c3_choice_locked = '';
    this.wait_dwell = 0.0;
    this._g6RewardSpawned = false;
    this._g6DelayedCount = 3;
    this._g6HasTemptation = false;
    this._g6ItiImmSec = 0.0;
    this._g6ItiRemaining = 0.0;
    this._g6ActiveStep = null;

    this.seq_idx = 0;
    this.current_class = this.enabled_sequence[0].id;
    this.graduated = false;
    this.graduated_day = null;
    this.class_completed_days = {};
    for (const e of this.schedule) {
      this.class_completed_days[e.id] = null;
    }
    this.in_delay = false;
    this.delay_remaining = 0.0;
    this.delay_total = 0.0;
    this.delay_from_class = '';
    this.delay_to_class = '';
    this._reviewCycle = 0;

    this.lesson_idx = 0;
    this._lessonWindow = [];
    this.recent_trials = [];
    this.promotion_history = [];
    this.trial_type = 'standard';
    this.trial_subtype = 'food';
    this.trial_target_val = 30.0;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 15.0;
    this.trial_paused = false;
    this._stillStreak = 0.0;
    this._c1TrialCounter = 0;
    this._g2TargetHold = 0.35;
    this._relayRemaining = 1;
    this._g4ActiveStep = null;
    this._g45ActiveStep = null;
    this._g45Phase = '';
    this._g5rActiveStep = null;

    this.last_actuators = [0.0, 0.0, 0.0, 0.0];
    this.last_sensors = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0];
    this.last_proprio = [0.0, 0.0, 0.0, 0.0];
    this.last_pain = 0.0;
    this.last_absorbed = 0.0;
    this.last_strain = 0.0;
    this.last_event = '';
    this.last_banner_fx = null;

    this.food_eaten = 0;
    this.potato_grabs = 0;
    this.potato_drops = 0;
    this.hold_milestones_paid = 0;
    this.hold_completions = 0;
    this.max_hold_sec = 0.0;
    this.waypoint_carries = 0;
    this.burrow_deliveries = 0;
    this.burrow_deliveries_inside = 0;
    this.burrow_deliveries_outside = 0;
    this.burrow_deliveries_no_snack = 0;
    this.burrow_deliveries_2x2 = 0;
    this.burrow_deliveries_1x1 = 0;
    this.g45_leave_completions = 0;
    this.g45_out_food_completions = 0;
    this.g45_bridge_relays = 0;
    this.pure_relays_completed = 0;
    this.pure_relays_2x2 = 0;
    this.pure_relays_1x1 = 0;
    this._c2TrialInside = false;
    this.c3_delayed_choices = 0;
    this.c3_immediate_choices = 0;
    this.total_passes = 0;
    this.total_fails = 0;
    this.wall_bumps = 0;
    this.total_distance = 0.0;
    this._wasBumping = false;
    this.trail = [[this.x, this.y]];

    this._enterActiveClassSetup();
  }

  _activeCurve(clsId = null) {
    const cid = clsId || this.current_class;
    if (cid === 'c1' || cid === 'g1') return this._c1Curve;
    if (cid === 'c2') return this._c2Curve;
    if (cid === 'g2') return this._g2Curve;
    if (cid === 'g3') return this._g3Curve;
    if (cid === 'g4') return this._g4Curve;
    if (cid === 'g45') return this._g45Curve;
    if (cid === 'g5r') return this._g5rCurve;
    return this._c3Curve;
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

  _getItem(itemId) {
    if (itemId === null || itemId === undefined) return null;
    for (let i = 0; i < this.items.length; i++) {
      if (this.items[i].id === itemId) return this.items[i];
    }
    return null;
  }

  _addItem(kind, fx, fy, anchored = false, side = '') {
    const it = {
      id: this._nextItemId,
      kind,
      x: fx,
      y: fy,
      anchored,
      held: false,
      side,
      hold_time: 0.0,
      heat: 1.0,
      milestone_paid: false,
      release_cd: 0.0,
    };
    this._nextItemId += 1;
    this.items.push(it);
    return it;
  }

  _spawnAtDistance(refX, refY, targetDist) {
    const c = this.config;
    const margin = 38.0;
    let bestX = margin;
    let bestY = c.height - margin;
    let bestErr = 1e9;
    for (let k = 0; k < 64; k++) {
      const ang = this._rng.uniform(-Math.PI, Math.PI);
      const px = refX + Math.cos(ang) * targetDist;
      const py = refY + Math.sin(ang) * targetDist;
      if (px >= margin && px <= c.width - margin && py >= margin && py <= c.height - margin) {
        return [px, py];
      }
      const cx = Math.max(margin, Math.min(c.width - margin, px));
      const cy = Math.max(margin, Math.min(c.height - margin, py));
      const err = Math.abs(Math.hypot(cx - refX, cy - refY) - targetDist);
      if (err < bestErr) {
        bestErr = err;
        bestX = cx;
        bestY = cy;
      }
    }
    return [bestX, bestY];
  }

  _placeZoneItem(edgeD) {
    const c = this.config;
    const margin = 34.0;
    if (edgeD < 0.0) {
      const inset = Math.abs(edgeD);
      const minX = this.zone_x + 16.0;
      const maxX = c.width - margin;
      const minY = margin;
      const maxY = Math.min(c.height - margin, this.zone_y + this.zone_h - 16.0);
      let bestX = Math.max(minX, Math.min(maxX, this.zone_x + inset));
      let bestY = Math.max(minY, Math.min(maxY, this.zone_y + this.zone_h * 0.5));
      let bestErr = 1e9;
      for (let k = 0; k < 90; k++) {
        const candX = this._rng.uniform(minX, Math.max(minX + 1.0, maxX));
        const candY = this._rng.uniform(minY, Math.max(minY + 1.0, maxY));
        const dLeft = candX - this.zone_x;
        const dBot =
          this.zone_y + this.zone_h < c.height - 1.0
            ? this.zone_y + this.zone_h - candY
            : 1e9;
        const dBorder = Math.min(dLeft, dBot);
        const err = Math.abs(dBorder - inset);
        if (err < bestErr) {
          bestErr = err;
          bestX = candX;
          bestY = candY;
        }
      }
      return [bestX, bestY];
    }

    let bestX = Math.max(margin, this.zone_x - edgeD);
    let bestY = Math.min(c.height - margin, this.zone_y + this.zone_h * 0.55);
    let bestErr = 1e9;
    for (let k = 0; k < 90; k++) {
      const candX = this._rng.uniform(margin, c.width - margin);
      const candY = this._rng.uniform(margin, c.height - margin);
      const de = this._distToZoneRect(candX, candY);
      if (de >= 14.0) {
        const err = Math.abs(de - edgeD);
        if (err < bestErr) {
          bestErr = err;
          bestX = candX;
          bestY = candY;
        }
      }
    }
    return [bestX, bestY];
  }

  _applyStartLineReset(px, py, isOutside) {
    const c = this.config;
    const margin = 24.0;
    let placed = false;
    for (let k = 0; k < 48; k++) {
      const ang = this._rng.uniform(-Math.PI, Math.PI);
      const dist = this._rng.uniform(30.0, 50.0);
      const mx = px + Math.cos(ang) * dist;
      const my = py + Math.sin(ang) * dist;
      if (!(mx >= margin && mx <= c.width - margin && my >= margin && my <= c.height - margin)) {
        continue;
      }
      if (isOutside && this._isInZone(mx, my, 10.0)) {
        continue;
      }
      this.x = mx;
      this.y = my;
      placed = true;
      break;
    }
    if (!placed) {
      this.x = Math.max(margin, Math.min(c.width - margin, px + (px < 100.0 ? 28.0 : -34.0)));
      this.y = Math.max(margin, Math.min(c.height - margin, py + 24.0));
    }
    const twoPi = 2.0 * Math.PI;
    const rawTheta = Math.atan2(py - this.y, px - this.x) + this._rng.uniform(-0.45, 0.45);
    this.theta = ((((rawTheta + Math.PI) % twoPi) + twoPi) % twoPi) - Math.PI;
    this.v_fwd = 0.0;
    this.omega = 0.0;
    this.trail = [[this.x, this.y]];
  }

  _enterActiveClassSetup() {
    this.items = [];
    this.held_item_id = null;
    this.zone_active = false;
    this.gate_active = false;
    this.gate_open = true;
    this.c3_choice_locked = '';
    this.wait_dwell = 0.0;
    this._g6RewardSpawned = false;
    this._g6HasTemptation = false;
    this._g6ItiRemaining = 0.0;

    if (this.in_delay) return;
    if (this.current_class === 'c1' || this.current_class === 'g1') {
      this._c1TrialCounter = 0;
    }
    this._spawnCurrentTrial(true);
  }

  _spawnCurrentTrial(initialEntry = false) {
    if (this.current_class === 'c1' || this.current_class === 'g1') {
      this._spawnC1Trial();
    } else if (this.current_class === 'c2') {
      this._spawnC2Trial(initialEntry);
    } else if (this.current_class === 'g2') {
      this._spawnG2Trial();
    } else if (this.current_class === 'g3') {
      this._spawnG3Trial();
    } else if (this.current_class === 'g4') {
      this._spawnG4Trial(initialEntry);
    } else if (this.current_class === 'g45') {
      this._spawnG45Trial(initialEntry);
    } else if (this.current_class === 'g5r') {
      this._spawnG5RTrial(initialEntry);
    } else {
      this._spawnC3Trial();
    }
  }

  _spawnG2Trial() {
    const c = this.config;
    this.items = [];
    this.held_item_id = null;
    this.zone_active = false;
    this.gate_active = false;
    this._g45Phase = '';

    const idx = Math.min(this.lesson_idx, G2_LADDER.length - 1);
    const u = this._rng.nextFloat();
    let targetHold;
    let ttype = 'standard';
    if (idx > 0 && u < c.curveball_prob) {
      targetHold = G2_LADDER[idx - 1].hold_sec;
      ttype = 'curveball';
    } else if (idx > 0 && u >= c.curveball_prob && u < c.curveball_prob + c.zinger_prob) {
      if (idx < G2_LADDER.length - 1) {
        targetHold = G2_LADDER[idx + 1].hold_sec;
      } else {
        targetHold = G2_LADDER[idx].hold_sec + 0.80;
      }
      ttype = 'zinger';
    } else {
      targetHold = G2_LADDER[idx].hold_sec;
    }

    const [px, py] = this._spawnAtDistance(this.x, this.y, this._rng.uniform(38.0, 105.0));
    this._addItem('potato', px, py, false);

    this._g2TargetHold = targetHold;
    this.trial_type = ttype;
    this.trial_subtype = 'hold';
    this.trial_target_val = targetHold;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 22.0 + targetHold * 2.5;
    this.trial_paused = false;
    this._stillStreak = 0.0;
  }

  _spawnG3Trial() {
    const c = this.config;
    this.items = [];
    this.held_item_id = null;
    this.gate_active = false;
    this._g45Phase = '';

    const idx = Math.min(this.lesson_idx, G3_LADDER.length - 1);
    const u = this._rng.nextFloat();
    let eff;
    let ttype = 'standard';
    if (idx > 0 && u < c.curveball_prob) {
      eff = G3_LADDER[idx - 1];
      ttype = 'curveball';
    } else if (idx > 0 && u >= c.curveball_prob && u < c.curveball_prob + c.zinger_prob) {
      eff = idx < G3_LADDER.length - 1 ? G3_LADDER[idx + 1] : G3_ZINGER_1X1;
      ttype = 'zinger';
    } else {
      eff = G3_LADDER[idx];
    }

    this.zone_active = true;
    this.zone_w = eff.w;
    this.zone_h = eff.h;
    this.zone_x = c.width - this.zone_w;
    this.zone_y = 0.0;

    const [px, py] = this._placeZoneItem(eff.edge_d);
    this._addItem('potato', px, py, false);
    this._applyStartLineReset(px, py, true);

    const areaPct = (100.0 * (this.zone_w * this.zone_h)) / (c.width * c.height);
    this.trial_type = ttype;
    this.trial_subtype = 'carry_waypoint';
    this.trial_target_val = areaPct;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 42.0 + Math.max(0.0, eff.edge_d) / 4.0;
    this.trial_paused = false;
    this._stillStreak = 0.0;
  }

  _spawnG4Trial(initialEntry = false) {
    const c = this.config;
    this.items = [];
    this.held_item_id = null;
    this.gate_active = false;
    this._g45Phase = '';

    const ladder = this._g4Ladder;
    const idx = Math.min(this.lesson_idx, ladder.length - 1);
    const u = this._rng.nextFloat();
    let effIdx = idx;
    let ttype = 'standard';
    if (idx > 0 && u < c.curveball_prob) {
      effIdx = Math.max(0, idx - 1);
      ttype = 'curveball';
    } else if (
      idx > 0 &&
      idx < ladder.length - 1 &&
      u >= c.curveball_prob &&
      u < c.curveball_prob + c.zinger_prob
    ) {
      effIdx = Math.min(ladder.length - 1, idx + 1);
      ttype = 'zinger';
    }

    const eff = ladder[effIdx];
    this._g4ActiveStep = eff;
    this.zone_active = true;
    this.zone_w = eff.w;
    this.zone_h = eff.h;
    this.zone_x = c.width - this.zone_w;
    this.zone_y = 0.0;

    const isInside = eff.edge_d < 0.0;
    this._c2TrialInside = isInside;
    const [px, py] = this._placeZoneItem(eff.edge_d);
    this._addItem('potato', px, py, false);

    if (eff.start_reset || initialEntry) {
      this._applyStartLineReset(px, py, !isInside);
    }

    this._relayRemaining = Math.trunc(eff.relay);
    const areaPct = (100.0 * (this.zone_w * this.zone_h)) / (c.width * c.height);
    this.trial_type = ttype;
    this.trial_subtype = this._relayRemaining > 1 ? 'relay' : isInside ? 'drop_in' : 'drop_out';
    this.trial_target_val = areaPct;
    this.trial_active_time = 0.0;
    this.trial_time_limit = (50.0 + Math.max(0.0, eff.edge_d) / 4.0) * this._relayRemaining;
    this.trial_paused = false;
    this._stillStreak = 0.0;
  }

  _spawnG45Trial(initialEntry = false) {
    const c = this.config;
    this.items = [];
    this.held_item_id = null;
    this.gate_active = false;

    const idx = Math.min(this.lesson_idx, G45_LADDER.length - 1);
    const u = this._rng.nextFloat();
    let effIdx = idx;
    let ttype = 'standard';
    if (idx > 0 && u < c.curveball_prob) {
      effIdx = Math.max(0, idx - 1);
      ttype = 'curveball';
    } else if (
      idx > 0 &&
      idx < G45_LADDER.length - 1 &&
      u >= c.curveball_prob &&
      u < c.curveball_prob + c.zinger_prob
    ) {
      effIdx = Math.min(G45_LADDER.length - 1, idx + 1);
      ttype = 'zinger';
    }

    const eff = G45_LADDER[effIdx];
    this._g45ActiveStep = eff;
    this.zone_active = true;
    this.zone_w = eff.w;
    this.zone_h = eff.h;
    this.zone_x = c.width - this.zone_w;
    this.zone_y = 0.0;
    this._c2TrialInside = false;
    this._relayRemaining = eff.mode === 'bridge' ? 2 : 1;

    if (eff.mode === 'leave') {
      this.x = this.zone_x + this._rng.uniform(28.0, this.zone_w - 28.0);
      this.y = this.zone_y + this._rng.uniform(28.0, this.zone_h - 28.0);
      this.theta = this._rng.uniform(-Math.PI, Math.PI);
      this.v_fwd = 0.0;
      this.omega = 0.0;
      this.trail = [[this.x, this.y]];
      const [fx, fy] = this._placeZoneItem(eff.food_d);
      this._addItem('food', fx, fy, true);
      this._g45Phase = 'eat_out';
      this.trial_subtype = 'leave_nest';
      this.trial_time_limit = 30.0 + eff.food_d / 4.0;
    } else if (eff.mode === 'drop_out_food') {
      const [px, py] = this._placeZoneItem(eff.obj_d);
      this._addItem('potato', px, py, false);
      if (initialEntry) this._applyStartLineReset(px, py, true);
      this._g45Phase = 'drop_for_out_food';
      this.trial_subtype = 'drop_out_food';
      this.trial_time_limit = 65.0 + (eff.obj_d + eff.food_d) / 4.0;
    } else {
      const [px, py] = this._placeZoneItem(eff.obj_d);
      this._addItem('potato', px, py, false);
      if (initialEntry) this._applyStartLineReset(px, py, true);
      this._g45Phase = 'bridge_drop1';
      this.trial_subtype = 'bridge_relay';
      this.trial_time_limit = 110.0 + eff.obj_d * 0.5;
    }

    this.trial_type = ttype;
    this.trial_target_val = effIdx + 1.0;
    this.trial_active_time = 0.0;
    this.trial_paused = false;
    this._stillStreak = 0.0;
  }

  _spawnG5RTrial(initialEntry = false) {
    const c = this.config;
    this.items = [];
    this.held_item_id = null;
    this.gate_active = false;
    this._g45Phase = '';

    const idx = Math.min(this.lesson_idx, G5_RELAY_LADDER.length - 1);
    const u = this._rng.nextFloat();
    let effIdx = idx;
    let ttype = 'standard';
    if (idx > 0 && u < c.curveball_prob) {
      effIdx = Math.max(0, idx - 1);
      ttype = 'curveball';
    } else if (
      idx > 0 &&
      idx < G5_RELAY_LADDER.length - 1 &&
      u >= c.curveball_prob &&
      u < c.curveball_prob + c.zinger_prob
    ) {
      effIdx = Math.min(G5_RELAY_LADDER.length - 1, idx + 1);
      ttype = 'zinger';
    }

    const eff = G5_RELAY_LADDER[effIdx];
    this._g5rActiveStep = eff;
    this.zone_active = true;
    this.zone_w = eff.w;
    this.zone_h = eff.h;
    this.zone_x = c.width - this.zone_w;
    this.zone_y = 0.0;
    this._c2TrialInside = false;

    const [px, py] = this._placeZoneItem(eff.edge_d);
    this._addItem('potato', px, py, false);
    if (initialEntry) this._applyStartLineReset(px, py, true);

    this._relayRemaining = Math.trunc(eff.relay);
    this.trial_type = ttype;
    this.trial_subtype = 'relay';
    this.trial_target_val = eff.edge_d;
    this.trial_active_time = 0.0;
    this.trial_time_limit = (65.0 + eff.edge_d / 3.5) * this._relayRemaining;
    this.trial_paused = false;
    this._stillStreak = 0.0;
  }

  _spawnC1Trial() {
    const c = this.config;
    this.items = [];
    this.held_item_id = null;
    this.zone_active = false;
    this.gate_active = false;

    const idx = Math.min(this.lesson_idx, this._c1Curve.length - 1);
    const mu = this._c1Curve[idx].value;
    const sigma = Math.max(6.0, c.variance_frac * mu);
    const u = this._rng.nextFloat();
    let targetD;
    let ttype;
    if (idx > 0 && u < c.curveball_prob) {
      targetD = this._rng.uniform(c.c1_d_min, Math.max(c.c1_d_min + 6.0, 0.58 * mu));
      ttype = 'curveball';
    } else if (idx > 0 && u >= c.curveball_prob && u < c.curveball_prob + c.zinger_prob) {
      const lo = Math.min(c.c1_d_max, mu + 0.16 * (c.c1_d_max - c.c1_d_min));
      const hi = Math.min(c.c1_d_max, mu + 0.32 * (c.c1_d_max - c.c1_d_min));
      targetD = this._rng.uniform(lo, Math.max(lo, hi));
      ttype = 'zinger';
    } else {
      targetD = Math.max(c.c1_d_min, Math.min(c.c1_d_max, mu + this._rng.gaussian() * sigma));
      ttype = 'standard';
    }

    let subtype;
    if (idx <= 1) {
      subtype = 'food';
    } else {
      subtype = this._c1TrialCounter % 2 === 0 ? 'potato' : 'food';
    }
    this._c1TrialCounter += 1;

    const [fx, fy] = this._spawnAtDistance(this.x, this.y, targetD);
    if (subtype === 'food') {
      this._addItem('food', fx, fy, true);
    } else {
      this._addItem('potato', fx, fy, false);
    }

    const actualD = Math.hypot(fx - this.x, fy - this.y);
    this.trial_type = ttype;
    this.trial_subtype = subtype;
    this.trial_target_val = actualD;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 11.0 + actualD / 20.0;
    this.trial_paused = false;
    this._stillStreak = 0.0;
  }

  _spawnC2Trial(repositionNearPotato = false) {
    const c = this.config;
    this.items = [];
    this.held_item_id = null;
    this.gate_active = false;

    const ladder = this._c2Ladder;
    const idx = Math.min(this.lesson_idx, ladder.length - 1);
    const u = this._rng.nextFloat();
    let effIdx = idx;
    let ttype = 'standard';
    if (idx > 0 && u < c.curveball_prob) {
      effIdx = Math.max(0, idx - 1);
      ttype = 'curveball';
    } else if (
      idx > 0 &&
      idx < ladder.length - 1 &&
      u >= c.curveball_prob &&
      u < c.curveball_prob + c.zinger_prob
    ) {
      effIdx = Math.min(ladder.length - 1, idx + 1);
      ttype = 'zinger';
    }

    const eff = ladder[effIdx];
    this.zone_active = true;
    this.zone_w = eff.w;
    this.zone_h = eff.h;
    this.zone_x = c.width - this.zone_w;
    this.zone_y = 0.0;

    const margin = 34.0;
    const targetEdgeD = eff.edge_d;
    this._c2TrialInside = targetEdgeD < 0.0;
    let px;
    let py;

    if (targetEdgeD < 0.0) {
      if (effIdx === 0 && this.zone_w >= c.width - 1.0 && this.zone_h >= c.height - 1.0) {
        [px, py] = this._spawnAtDistance(this.x, this.y, this._rng.uniform(55.0, 165.0));
      } else {
        const inset = Math.abs(targetEdgeD);
        const minX = this.zone_x + 16.0;
        const maxX = c.width - margin;
        const minY = margin;
        const maxY = Math.min(c.height - margin, this.zone_y + this.zone_h - 16.0);
        let bestX = Math.max(minX, Math.min(maxX, this.zone_x + inset));
        let bestY = Math.max(minY, Math.min(maxY, this.zone_y + this.zone_h * 0.5));
        let bestErr = 1e9;
        for (let k = 0; k < 90; k++) {
          const candX = this._rng.uniform(minX, Math.max(minX + 1.0, maxX));
          const candY = this._rng.uniform(minY, Math.max(minY + 1.0, maxY));
          const dLeft = candX - this.zone_x;
          const dBot =
            this.zone_y + this.zone_h < c.height - 1.0
              ? this.zone_y + this.zone_h - candY
              : 1e9;
          const dBorder = Math.min(dLeft, dBot);
          const err = Math.abs(dBorder - inset);
          if (err < bestErr) {
            bestErr = err;
            bestX = candX;
            bestY = candY;
          }
        }
        px = bestX;
        py = bestY;
      }
    } else if (this.lab_version === '4.0' && effIdx === 0) {
      px = this._rng.uniform(36.0, Math.max(38.0, this.zone_x - 20.0));
      py = this._rng.uniform(70.0, c.height - 70.0);
    } else {
      let bestX = Math.max(margin, this.zone_x - targetEdgeD);
      let bestY = Math.min(c.height - margin, this.zone_y + this.zone_h * 0.55);
      let bestErr = 1e9;
      const minOutside = this.lab_version === '4.0' ? 18.0 : 14.0;
      for (let k = 0; k < 90; k++) {
        const candX = this._rng.uniform(margin, c.width - margin);
        const candY = this._rng.uniform(margin, c.height - margin);
        const de = this._distToZoneRect(candX, candY);
        if (de >= minOutside) {
          const err = Math.abs(de - targetEdgeD);
          if (err < bestErr) {
            bestErr = err;
            bestX = candX;
            bestY = candY;
          }
        }
      }
      px = bestX;
      py = bestY;
    }

    this._addItem('potato', px, py, false);
    if (repositionNearPotato) {
      this.x = Math.max(24.0, Math.min(c.width - 24.0, px + (px < 100.0 ? 28.0 : -34.0)));
      this.y = Math.max(24.0, Math.min(c.height - 24.0, py + 24.0));
      this.trail = [[this.x, this.y]];
    }

    const areaPct = (100.0 * (this.zone_w * this.zone_h)) / (c.width * c.height);
    this.trial_type = ttype;
    this.trial_subtype = this._c2TrialInside ? 'deliver_in' : 'deliver';
    this.trial_target_val = areaPct;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 55.0 + Math.max(0.0, targetEdgeD) / 4.5;
    this.trial_paused = false;
    this._stillStreak = 0.0;
  }

  _spawnG6UnseenTrial() {
    const c = this.config;
    this.items = [];
    this.held_item_id = null;
    this.gate_active = true;
    this.gate_open = false;
    this.c3_choice_locked = '';
    this.wait_dwell = 0.0;
    this._g6RewardSpawned = false;
    this._g6ItiRemaining = 0.0;

    const idx = Math.min(this.lesson_idx, G6_UNSEEN_LADDER.length - 1);
    const u = this._rng.nextFloat();
    let effIdx = idx;
    let ttype = 'standard';
    let step;
    let delaySec;
    if (idx > 0 && u < c.curveball_prob) {
      effIdx = Math.max(0, idx - 1);
      ttype = 'curveball';
      step = G6_UNSEEN_LADDER[effIdx];
      delaySec = Number(step.delay_sec);
    } else if (idx > 0 && u >= c.curveball_prob && u < c.curveball_prob + c.zinger_prob) {
      ttype = 'zinger';
      if (idx < G6_UNSEEN_LADDER.length - 1) {
        effIdx = idx + 1;
        step = G6_UNSEEN_LADDER[effIdx];
        delaySec = Number(step.delay_sec);
      } else {
        step = G6_UNSEEN_LADDER[idx];
        delaySec = Math.min(16.0, Number(step.delay_sec) + this._rng.uniform(2.0, 4.0));
      }
    } else {
      step = G6_UNSEEN_LADDER[idx];
      const muD = Number(step.delay_sec);
      const jitter = muD > 0.0 ? muD * 0.08 * this._rng.gaussian() : 0.0;
      delaySec = Math.max(0.3, muD + jitter);
    }

    this._g6ActiveStep = step;
    this._g6DelayedCount = Math.trunc(step.delayed_count);
    this._g6HasTemptation = Boolean(step.has_temptation);
    this._g6ItiImmSec = Number(step.iti_imm_sec);

    const padLeft = this._rng.nextFloat() < 0.5;
    this.gate_side = padLeft ? 'left' : 'right';
    const padSz = Number(step.pad_size);
    const padCx = padLeft ? c.width * 0.5 - Number(step.pad_dx) : c.width * 0.5 + Number(step.pad_dx);
    const padCy = Number(step.pad_cy);
    const zx = Math.max(24.0, Math.min(c.width - padSz - 24.0, padCx - padSz * 0.5));
    const zy = Math.max(24.0, Math.min(c.height - padSz - 24.0, padCy - padSz * 0.5));

    this.zone_active = true;
    this.zone_x = zx;
    this.zone_y = zy;
    this.zone_w = padSz;
    this.zone_h = padSz;
    this.gate_rect = [zx, zy, padSz, padSz];

    this.x = c.width * 0.5;
    this.y = 320.0;
    this.theta = -Math.PI * 0.5 + this._rng.uniform(-0.18, 0.18);
    this.v_fwd = 0.0;
    this.omega = 0.0;
    this.trail = [[this.x, this.y]];

    if (this._g6HasTemptation) {
      let immX = padLeft ? c.width * 0.5 + Number(step.imm_dx) : c.width * 0.5 - Number(step.imm_dx);
      let immY = Number(step.imm_y);
      immX = Math.max(34.0, Math.min(c.width - 34.0, immX));
      immY = Math.max(34.0, Math.min(c.height - 34.0, immY));
      this._addItem('food', immX, immY, true, 'immediate');
    }

    this.gate_delay_total = delaySec;
    this.gate_delay_remaining = delaySec;

    this.trial_type = ttype;
    this.trial_subtype = this._g6HasTemptation ? 'unseen_choice' : 'charge_pad';
    this.trial_target_val = delaySec;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 34.0 + delaySec * 1.8;
    this.trial_paused = false;
    this._stillStreak = 0.0;
  }

  _spawnC3Trial() {
    if (this.lab_version === '4.4') {
      this._spawnG6UnseenTrial();
      return;
    }
    const c = this.config;
    this.items = [];
    this.held_item_id = null;
    this.zone_active = false;
    this.gate_active = true;
    this.c3_choice_locked = '';

    const idx = Math.min(this.lesson_idx, C3_LADDER.length - 1);
    const step = C3_LADDER[idx];
    const muDelay = step.delay_sec;
    const delayedCount = Math.trunc(step.delayed_count);
    const u = this._rng.nextFloat();
    let delaySec;
    let ttype = 'standard';
    if (idx > 0 && u < c.curveball_prob) {
      delaySec = Math.max(0.0, muDelay * this._rng.uniform(0.25, 0.55));
      ttype = 'curveball';
    } else if (idx > 0 && u >= c.curveball_prob && u < c.curveball_prob + c.zinger_prob) {
      delaySec = Math.min(26.0, muDelay + this._rng.uniform(3.0, 7.0));
      ttype = 'zinger';
    } else {
      const jitter = muDelay > 0.0 ? muDelay * 0.10 * this._rng.gaussian() : 0.0;
      delaySec = Math.max(0.0, muDelay + jitter);
    }

    const delayedLeft = this._rng.nextFloat() < 0.5;
    this.gate_side = delayedLeft ? 'left' : 'right';
    let delCx;
    let delCy;
    let immX;
    let immY;
    if (delayedLeft) {
      this.gate_rect = [30.0, 25.0, 200.0, 170.0];
      delCx = 130.0;
      delCy = 105.0;
      immX = 470.0;
      immY = 105.0;
    } else {
      this.gate_rect = [370.0, 25.0, 200.0, 170.0];
      delCx = 470.0;
      delCy = 105.0;
      immX = 130.0;
      immY = 105.0;
    }

    this.x = c.width * 0.5;
    this.y = 300.0;
    this.theta = -Math.PI * 0.5 + this._rng.uniform(-0.18, 0.18);
    this.v_fwd = 0.0;
    this.omega = 0.0;
    this.trail = [[this.x, this.y]];

    this._addItem('food', immX, immY, true, 'immediate');

    const offsets = [
      [-22.0, -6.0],
      [22.0, -6.0],
      [0.0, 22.0],
    ];
    for (let k = 0; k < delayedCount; k++) {
      const [ox, oy] = offsets[k];
      this._addItem('food', delCx + ox, delCy + oy, true, 'delayed');
    }

    this.gate_delay_total = delaySec;
    this.gate_delay_remaining = delaySec;
    this.gate_open = delaySec <= 1e-6;

    this.trial_type = ttype;
    this.trial_subtype = 'choice';
    this.trial_target_val = delaySec;
    this.trial_active_time = 0.0;
    this.trial_time_limit = 34.0 + delaySec * 1.5;
    this.trial_paused = false;
    this._stillStreak = 0.0;
  }

  _advanceAfterClassComplete(finishedCls, rate) {
    if (this.class_completed_days[finishedCls] === null) {
      this.class_completed_days[finishedCls] = this.day_num;
    }

    this.promotion_history.push({
      class_id: finishedCls,
      from_lesson: this.lesson_idx,
      completed_class: true,
      time: this.time,
      day: this.day_num,
      pass_rate: rate,
    });

    const curEntry = this.enabled_sequence[this.seq_idx];
    const postDelay = Number(curEntry.delay_after_sec);

    if (this.seq_idx < this.enabled_sequence.length - 1) {
      const nextEntry = this.enabled_sequence[this.seq_idx + 1];
      this.seq_idx += 1;
      this.current_class = nextEntry.id;
      this.lesson_idx = 0;
      this._lessonWindow = [];
      this.recent_trials = [];
      if (postDelay > 0.0) {
        this.in_delay = true;
        this.delay_total = postDelay;
        this.delay_remaining = postDelay;
        this.delay_from_class = finishedCls;
        this.delay_to_class = this.current_class;
        this.items = [];
        this.held_item_id = null;
        this.zone_active = false;
        this.gate_active = false;
        this.last_event = 'inter_class_delay';
      } else {
        this._enterActiveClassSetup();
      }
    } else {
      this.graduated = true;
      if (this.graduated_day === null) this.graduated_day = this.day_num;
      this._lessonWindow = [];
      if (postDelay > 0.0 && !this.in_delay) {
        this.in_delay = true;
        this.delay_total = postDelay;
        this.delay_remaining = postDelay;
        this.delay_from_class = finishedCls;
        this.delay_to_class = 'review';
        this.items = [];
        this.held_item_id = null;
        this.zone_active = false;
        this.gate_active = false;
      } else {
        this._spawnNextReviewTrial();
      }
    }
  }

  _spawnNextReviewTrial() {
    const entry = this.enabled_sequence[this._reviewCycle % this.enabled_sequence.length];
    this._reviewCycle += 1;
    this.current_class = entry.id;
    const curve = this._activeCurve(this.current_class);
    this.lesson_idx = curve.length - 1;
    this._enterActiveClassSetup();
  }

  _recordOutcome(passed) {
    const c = this.config;
    if (passed) this.total_passes += 1;
    else this.total_fails += 1;

    const curve = this._activeCurve();
    const idx = Math.min(this.lesson_idx, curve.length - 1);
    this.recent_trials.push({
      class_id: this.current_class,
      lesson_idx: idx,
      x: curve[idx].x,
      value: this.trial_target_val,
      trial_type: this.trial_type,
      subtype: this.trial_subtype,
      passed,
      time: this.time,
      day: this.day_num,
    });
    if (this.recent_trials.length > 40) this.recent_trials.shift();

    if (this.graduated) {
      this._spawnNextReviewTrial();
      return;
    }

    this._lessonWindow.push(passed ? 1 : 0);
    if (this._lessonWindow.length > c.window_size) this._lessonWindow.shift();

    if (this._lessonWindow.length >= c.min_trials_promote) {
      let sum = 0;
      for (let i = 0; i < this._lessonWindow.length; i++) sum += this._lessonWindow[i];
      const rate = sum / this._lessonWindow.length;
      if (rate >= c.pass_threshold) {
        if (this.lesson_idx < curve.length - 1) {
          this.promotion_history.push({
            class_id: this.current_class,
            from_lesson: this.lesson_idx,
            to_lesson: this.lesson_idx + 1,
            time: this.time,
            day: this.day_num,
            pass_rate: rate,
          });
          this.lesson_idx += 1;
          this._lessonWindow = [];
        } else {
          this._advanceAfterClassComplete(this.current_class, rate);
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

    if (this.lab_version === '4.2' || this.lab_version === '4.3' || this.lab_version === '4.4') {
      let invIl = 1.0;
      let invIr = 1.0;
      let foodTouch = 0.0;
      let objTouch = 0.0;
      for (let i = 0; i < this.items.length; i++) {
        const it = this.items[i];
        if (it.held) continue;
        const dl = Math.hypot(lx - it.x, ly - it.y);
        const dr = Math.hypot(rx - it.x, ry - it.y);
        const cl = Math.min(0.995, Math.exp(-dl / c.scent_lambda));
        const cr = Math.min(0.995, Math.exp(-dr / c.scent_lambda));
        invIl *= 1.0 - cl;
        invIr *= 1.0 - cr;
        if (Math.hypot(this.x - it.x, this.y - it.y) <= c.interact_radius) {
          if (it.kind === 'food') foodTouch = 1.0;
          else objTouch = 1.0;
        }
      }

      const itemL = 1.0 - invIl;
      const itemR = 1.0 - invIr;

      let zoneL = 0.0;
      let zoneR = 0.0;
      if (this.zone_active) {
        if (this._isInZone(this.x, this.y)) {
          zoneL = 1.0;
          zoneR = 1.0;
        } else {
          const insetX = Math.min(24.0, this.zone_w * 0.5);
          const insetY = Math.min(24.0, this.zone_h * 0.5);
          const tx = Math.max(this.zone_x + insetX, Math.min(this.zone_x + this.zone_w - insetX, this.x));
          const ty = Math.max(this.zone_y + insetY, Math.min(this.zone_y + this.zone_h - insetY, this.y));
          const dzl = Math.hypot(lx - tx, ly - ty);
          const dzr = Math.hypot(rx - tx, ry - ty);
          zoneL = Math.min(0.92, Math.exp(-dzl / c.zone_scent_lambda));
          zoneR = Math.min(0.92, Math.exp(-dzr / c.zone_scent_lambda));
        }
      }

      const jawLoad = this.held_item_id !== null ? 1.0 : 0.0;
      return [itemL, itemR, zoneL, zoneR, foodTouch, objTouch, jawLoad];
    }

    // Legacy v4.0 / v4.1 sensor layout (preserved bit-for-bit)
    let invFl = 1.0;
    let invFr = 1.0;
    let invPl = 1.0;
    let invPr = 1.0;
    let contact = 0.0;
    for (let i = 0; i < this.items.length; i++) {
      const it = this.items[i];
      if (it.held) continue;
      const dl = Math.hypot(lx - it.x, ly - it.y);
      const dr = Math.hypot(rx - it.x, ry - it.y);
      const cl = Math.min(0.995, Math.exp(-dl / c.scent_lambda));
      const cr = Math.min(0.995, Math.exp(-dr / c.scent_lambda));
      if (it.kind === 'food') {
        invFl *= 1.0 - cl;
        invFr *= 1.0 - cr;
      } else {
        invPl *= 1.0 - cl;
        invPr *= 1.0 - cr;
      }
      if (Math.hypot(this.x - it.x, this.y - it.y) <= c.interact_radius) {
        contact = 1.0;
      }
    }

    const foodL = 1.0 - invFl;
    const foodR = 1.0 - invFr;
    const potL = 1.0 - invPl;
    const potR = 1.0 - invPr;

    let burrowSig = 0.0;
    if (this.zone_active) {
      if (this._isInZone(this.x, this.y)) {
        burrowSig = 1.0;
      } else {
        const dz = this._distToZoneRect(this.x, this.y);
        burrowSig = 0.55 * Math.exp(-dz / c.zone_scent_lambda);
      }
    }

    const jawLoad = this.held_item_id !== null ? 1.0 : 0.0;
    return [foodL, foodR, potL, potR, burrowSig, jawLoad, contact];
  }

  step(agent, includeTelemetry = true) {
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

    const isCarrying = this.held_item_id !== null;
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

    if (this.gate_active && !this.gate_open && this.lab_version !== '4.4') {
      const [gx, gy, gw, gh] = this.gate_rect;
      const pad = r + 2.0;
      const inGateBox = nx >= gx - pad && nx <= gx + gw + pad && ny >= gy - pad && ny <= gy + gh + pad;
      if (inGateBox) {
        const dists = [
          [Math.abs(nx - (gx - pad)), gx - pad, ny],
          [Math.abs(nx - (gx + gw + pad)), gx + gw + pad, ny],
          [Math.abs(ny - (gy + gh + pad)), nx, gy + gh + pad],
        ];
        let best = dists[0];
        for (let k = 1; k < dists.length; k++) {
          if (dists[k][0] < best[0]) best = dists[k];
        }
        nx = Math.max(r, Math.min(c.width - r, best[1]));
        ny = Math.max(r, Math.min(c.height - r, best[2]));
        this.v_fwd *= 0.25;
      }
    }

    this.x = nx;
    this.y = ny;
    const moved = Math.hypot(this.x - prevX, this.y - prevY);
    this.total_distance += moved;
    if (moved < 0.08) this._stillStreak += dt;
    else this._stillStreak = 0.0;

    let pain = 0.0;
    if (bumped) {
      const speedRatio = Math.abs(this.v_fwd) / c.max_speed;
      pain = Math.max(0.30, Math.min(1.0, 0.30 + 0.55 * speedRatio));
      this.v_fwd *= -0.15;
      if (!this._wasBumping) this.wall_bumps += 1;
    }
    this._wasBumping = bumped;

    let heldItem = this._getItem(this.held_item_id);
    if (heldItem !== null) {
      const carryDist = c.body_radius + 8.0;
      heldItem.x = Math.max(14.0, Math.min(c.width - 14.0, this.x + Math.cos(this.theta) * carryDist));
      heldItem.y = Math.max(14.0, Math.min(c.height - 14.0, this.y + Math.sin(this.theta) * carryDist));
    }

    let absorbed = 0.0;
    this.last_event = '';
    if (this.in_delay) {
      this.delay_remaining = Math.max(0.0, this.delay_remaining - dt);
      if (this.delay_remaining <= 0.0) {
        this.in_delay = false;
        if (this.graduated) this._spawnNextReviewTrial();
        else this._enterActiveClassSetup();
      }
      return this._finishStep(dt, pain, absorbed, u0, u1, uGrip, uEat, bumped, includeTelemetry);
    }

    if (this._g6ItiRemaining > 0.0) {
      this._g6ItiRemaining = Math.max(0.0, this._g6ItiRemaining - dt);
      if (this._g6ItiRemaining <= 0.0) {
        this._spawnCurrentTrial(false);
      }
      return this._finishStep(dt, pain, absorbed, u0, u1, uGrip, uEat, bumped, includeTelemetry);
    }

    const clsBefore = this.current_class;
    const lessonBefore = this.lesson_idx;
    const seqBefore = this.seq_idx;
    let needRespawn = false;

    for (let i = 0; i < this.items.length; i++) {
      if (this.items[i].release_cd > 0.0) {
        this.items[i].release_cd = Math.max(0.0, this.items[i].release_cd - dt);
      }
    }

    if (this.lab_version === '4.4' && this.current_class === 'g6') {
      if (this.zone_active && !this._g6RewardSpawned) {
        if (this._isInZone(this.x, this.y)) {
          this.wait_dwell += dt;
        } else {
          this.wait_dwell = Math.max(0.0, this.wait_dwell - 0.75 * dt);
        }
        this.gate_delay_remaining = Math.max(0.0, this.gate_delay_total - this.wait_dwell);
        if (this.wait_dwell >= this.gate_delay_total) {
          this._g6RewardSpawned = true;
          this.gate_open = true;
          this.zone_active = false;
          this.gate_delay_remaining = 0.0;
          this.items = [];
          const padCx = this.zone_x + this.zone_w * 0.5;
          const padCy = this.zone_y + this.zone_h * 0.5;
          const offsets = [
            [-22.0, -8.0],
            [22.0, -8.0],
            [0.0, 20.0],
          ];
          for (let k = 0; k < this._g6DelayedCount; k++) {
            const [ox, oy] = offsets[k];
            this._addItem('food', padCx + ox, padCy + oy, true, 'delayed');
          }
          this.last_event = 'wait_reward_spawned';
          this.last_banner_fx = [padCx, padCy, this.time, `UNSEEN ${this._g6DelayedCount}×!`];
        }
      }
    } else if (
      (this.current_class === 'c3' || this.current_class === 'g5' || this.current_class === 'g6') &&
      this.gate_active &&
      !this.gate_open
    ) {
      this.gate_delay_remaining = Math.max(0.0, this.gate_delay_remaining - dt);
      if (this.gate_delay_remaining <= 0.0) {
        this.gate_open = true;
        this.last_event = 'gate_opened';
      }
    }

    // EAT
    if (uEat > c.eat_threshold) {
      let targetFood = null;
      let bestD = 1e9;
      for (let i = 0; i < this.items.length; i++) {
        const it = this.items[i];
        if (it.kind !== 'food' || it.held) continue;
        const d = Math.hypot(this.x - it.x, this.y - it.y);
        if (d <= c.interact_radius && d < bestD) {
          bestD = d;
          targetFood = it;
        }
      }

      if (targetFood !== null) {
        absorbed = c.food_energy;
        this.food_eaten += 1;
        this.items = this.items.filter((it) => it.id !== targetFood.id);

        if (this.current_class === 'c1' || this.current_class === 'g1') {
          this.last_event = 'ate_food';
          const passed = this.trial_active_time <= this.trial_time_limit;
          this._recordOutcome(passed);
          if (!this.in_delay && !this.graduated && this.current_class === clsBefore && this.seq_idx === seqBefore) {
            needRespawn = true;
          }
        } else if (this.current_class === 'g45') {
          if (this._g45Phase === 'eat_out') {
            const isLeave = this._g45ActiveStep !== null && this._g45ActiveStep.mode === 'leave';
            if (isLeave) {
              this.g45_leave_completions += 1;
              this.last_event = 'g45_left_nest';
              this.last_banner_fx = [targetFood.x, targetFood.y, this.time, '+EXIT!'];
            } else {
              this.g45_out_food_completions += 1;
              this.last_event = 'g45_ate_outside_reward';
              this.last_banner_fx = [targetFood.x, targetFood.y, this.time, '+OUTSIDE!'];
            }
            const passed = this.trial_active_time <= this.trial_time_limit;
            this._recordOutcome(passed);
            if (!this.in_delay && !this.graduated && this.current_class === clsBefore && this.seq_idx === seqBefore) {
              needRespawn = true;
            }
          } else if (this._g45Phase === 'bridge_drop2') {
            absorbed = this._g45ActiveStep !== null ? Number(this._g45ActiveStep.bridge_energy) : 0.16;
            this.last_event = 'g45_bridge_snack';
            this.last_banner_fx = [targetFood.x, targetFood.y, this.time, '+BRIDGE!'];
          }
        } else if (this.current_class === 'c3' || this.current_class === 'g5' || this.current_class === 'g6') {
          if (targetFood.side === 'immediate') {
            this.c3_immediate_choices += 1;
            this.last_event = 'chose_immediate';
            this.last_banner_fx = [
              targetFood.x,
              targetFood.y,
              this.time,
              this.lab_version === '4.4' ? '1× NOW (ITI)' : '1× NOW',
            ];
            this.items = [];
            if (this.lab_version === '4.4') {
              this.zone_active = false;
              this.gate_active = false;
            }
            this._recordOutcome(false);
            if (!this.in_delay && !this.graduated && this.current_class === clsBefore && this.seq_idx === seqBefore) {
              if (this.lab_version === '4.4' && this._g6ItiImmSec > 0.0) {
                this._g6ItiRemaining = this._g6ItiImmSec;
              } else {
                needRespawn = true;
              }
            }
          } else if (targetFood.side === 'delayed') {
            if (this.c3_choice_locked !== 'delayed') {
              this.c3_choice_locked = 'delayed';
              if (this.lab_version !== '4.4' || this._g6HasTemptation) {
                this.c3_delayed_choices += 1;
              }
              this.last_event = 'chose_delayed';
              const banner =
                this.lab_version === '4.4'
                  ? this._g6HasTemptation
                    ? 'ANTICIPATED 3×!'
                    : 'PAD CHARGED!'
                  : 'DELAYED WIN!';
              this.last_banner_fx = [targetFood.x, targetFood.y, this.time, banner];
              this.items = this.items.filter((it) => it.side === 'delayed');
            } else {
              this.last_event = 'ate_delayed_extra';
            }
            if (!this.items.some((it) => it.side === 'delayed')) {
              if (this.lab_version === '4.4') {
                this.zone_active = false;
                this.gate_active = false;
              }
              this._recordOutcome(true);
              if (!this.in_delay && !this.graduated && this.current_class === clsBefore && this.seq_idx === seqBefore) {
                if (this.lab_version === '4.4') {
                  this._g6ItiRemaining = this._g6HasTemptation ? 0.8 : 0.4;
                } else {
                  needRespawn = true;
                }
              }
            }
          }
        }
      }
    }

    // G3 Carry-to-Waypoint Arrival (Trainer Take-Away checked cleanly before jaw drop)
    if (
      this.current_class === 'g3' &&
      heldItem !== null &&
      absorbed === 0.0 &&
      !this.in_delay &&
      this.current_class === clsBefore &&
      this.seq_idx === seqBefore &&
      this._isInZone(this.x, this.y)
    ) {
      absorbed = c.c2_drop_energy;
      this.waypoint_carries += 1;
      this.held_item_id = null;
      heldItem = null;
      this.items = [];
      this.last_event = 'waypoint_carry';
      this.last_banner_fx = [this.x, this.y, this.time, '+WAYPOINT!'];
      const passed = this.trial_active_time <= this.trial_time_limit;
      this._recordOutcome(passed);
      if (!this.in_delay && !this.graduated && this.current_class === clsBefore && this.seq_idx === seqBefore) {
        needRespawn = true;
      }
    }

    // GRAB / DROP
    if (absorbed === 0.0 && !this.in_delay && this.current_class === clsBefore && this.seq_idx === seqBefore) {
      if (heldItem === null && uGrip > c.grab_threshold) {
        let bestD = 1e9;
        let targetGrab = null;
        for (let i = 0; i < this.items.length; i++) {
          const it = this.items[i];
          if (it.held || it.anchored || it.release_cd > 0.0) continue;
          const d = Math.hypot(this.x - it.x, this.y - it.y);
          if (d <= c.interact_radius && d < bestD) {
            bestD = d;
            targetGrab = it;
          }
        }
        if (targetGrab !== null) {
          targetGrab.held = true;
          this.held_item_id = targetGrab.id;
          heldItem = targetGrab;
          this.potato_grabs += 1;
          this.last_event = 'grabbed_potato';
          if ((this.current_class === 'c1' || this.current_class === 'g1') && targetGrab.kind === 'potato') {
            absorbed = c.c1_grab_snack;
            this.last_banner_fx = [this.x, this.y, this.time, '+GRAB!'];
            this.held_item_id = null;
            heldItem = null;
            this.items = [];
            const passed = this.trial_active_time <= this.trial_time_limit;
            this._recordOutcome(passed);
            if (!this.in_delay && !this.graduated && this.current_class === clsBefore && this.seq_idx === seqBefore) {
              needRespawn = true;
            }
          }
        }
      } else if (heldItem !== null && uGrip < c.drop_threshold) {
        let dropX = Math.max(18.0, Math.min(c.width - 18.0, this.x + Math.cos(this.theta) * c.nose_offset));
        let dropY = Math.max(18.0, Math.min(c.height - 18.0, this.y + Math.sin(this.theta) * c.nose_offset));
        const inZ = this._isInZone(dropX, dropY, 6.0);
        if (inZ) {
          dropX = Math.max(this.zone_x + 8.0, Math.min(this.zone_x + this.zone_w - 8.0, dropX));
          dropY = Math.max(this.zone_y + 8.0, Math.min(this.zone_y + this.zone_h - 8.0, dropY));
        }
        heldItem.x = dropX;
        heldItem.y = dropY;
        heldItem.held = false;
        heldItem.release_cd = 0.50;
        if (
          this.current_class === 'g2' ||
          this.current_class === 'g3' ||
          this.current_class === 'g4' ||
          this.current_class === 'g45' ||
          this.current_class === 'g5r'
        ) {
          heldItem.hold_time = 0.0;
        }
        this.held_item_id = null;
        heldItem = null;
        this.potato_drops += 1;

        if (inZ && this.current_class === 'c2') {
          absorbed = c.c2_drop_energy;
          this.burrow_deliveries += 1;
          if (this._c2TrialInside) this.burrow_deliveries_inside += 1;
          else this.burrow_deliveries_outside += 1;
          const stepCfg = this._c2Ladder[Math.min(this.lesson_idx, this._c2Ladder.length - 1)];
          if (stepCfg.hold_snack <= 0.0 && !this._c2TrialInside) this.burrow_deliveries_no_snack += 1;
          this.last_event = 'delivered_burrow';
          this.last_banner_fx = [dropX, dropY, this.time, '+BURROW!'];
          this.items = [];
          const passed = this.trial_active_time <= this.trial_time_limit;
          this._recordOutcome(passed);
          if (!this.in_delay && !this.graduated && this.current_class === clsBefore && this.seq_idx === seqBefore) {
            needRespawn = true;
          }
        } else if (inZ && this.current_class === 'g4') {
          this.burrow_deliveries += 1;
          if (this._c2TrialInside) {
            this.burrow_deliveries_inside += 1;
          } else {
            this.burrow_deliveries_outside += 1;
            this.burrow_deliveries_no_snack += 1;
            if (this.zone_w <= 122.0) this.burrow_deliveries_2x2 += 1;
            if (this.zone_w <= 62.0) this.burrow_deliveries_1x1 += 1;
          }
          this._relayRemaining -= 1;
          if (this._relayRemaining > 0) {
            absorbed = c.relay_first_energy;
            this.last_event = 'relay_first_drop';
            this.last_banner_fx = [dropX, dropY, this.time, '+1/2 RELAY!'];
            this.items = [];
            const edgeD = this._g4ActiveStep !== null ? this._g4ActiveStep.edge_d : 96.0;
            const [nxItem, nyItem] = this._placeZoneItem(edgeD);
            this._addItem('potato', nxItem, nyItem, false);
          } else {
            absorbed = c.c2_drop_energy;
            this.last_event = 'delivered_burrow';
            const isRelay = this._g4ActiveStep !== null && Math.trunc(this._g4ActiveStep.relay) > 1;
            this.last_banner_fx = [dropX, dropY, this.time, isRelay ? '+2/2 RELAY!' : '+BURROW!'];
            this.items = [];
            const passed = this.trial_active_time <= this.trial_time_limit;
            this._recordOutcome(passed);
            if (!this.in_delay && !this.graduated && this.current_class === clsBefore && this.seq_idx === seqBefore) {
              needRespawn = true;
            }
          }
        } else if (inZ && this.current_class === 'g45') {
          this.burrow_deliveries += 1;
          this.burrow_deliveries_outside += 1;
          this.burrow_deliveries_no_snack += 1;
          if (this.zone_w <= 122.0) this.burrow_deliveries_2x2 += 1;
          if (this.zone_w <= 62.0) this.burrow_deliveries_1x1 += 1;
          const eff45 = this._g45ActiveStep || G45_LADDER[0];
          if (this._g45Phase === 'drop_for_out_food') {
            this.last_event = 'g45_drop_spawn_food';
            this.last_banner_fx = [dropX, dropY, this.time, 'FOOD OUTSIDE ->'];
            this.items = [];
            const [fx, fy] = this._placeZoneItem(eff45.food_d);
            this._addItem('food', fx, fy, true);
            this._g45Phase = 'eat_out';
          } else if (this._g45Phase === 'bridge_drop1') {
            this.last_event = 'g45_bridge_first_drop';
            this.last_banner_fx = [dropX, dropY, this.time, '1/2 -> EXIT!'];
            this.items = [];
            const [nxItem, nyItem] = this._placeZoneItem(eff45.obj_d);
            this._addItem('potato', nxItem, nyItem, false);
            if (this._rng.nextFloat() < eff45.food_prob) {
              const fx2 = Math.max(34.0, Math.min(c.width - 34.0, nxItem + this._rng.uniform(-22.0, 22.0)));
              const fy2 = Math.max(34.0, Math.min(c.height - 34.0, nyItem + this._rng.uniform(-22.0, 22.0)));
              this._addItem('food', fx2, fy2, true);
            }
            this._relayRemaining = 1;
            this._g45Phase = 'bridge_drop2';
          } else if (this._g45Phase === 'bridge_drop2') {
            absorbed = c.c2_drop_energy;
            this.g45_bridge_relays += 1;
            this._relayRemaining = 0;
            this.last_event = 'g45_bridge_relay';
            this.last_banner_fx = [dropX, dropY, this.time, '+2/2 BRIDGE!'];
            this.items = [];
            const passed = this.trial_active_time <= this.trial_time_limit;
            this._recordOutcome(passed);
            if (!this.in_delay && !this.graduated && this.current_class === clsBefore && this.seq_idx === seqBefore) {
              needRespawn = true;
            }
          }
        } else if (inZ && this.current_class === 'g5r') {
          this.burrow_deliveries += 1;
          this.burrow_deliveries_outside += 1;
          this.burrow_deliveries_no_snack += 1;
          if (this.zone_w <= 122.0) this.burrow_deliveries_2x2 += 1;
          if (this.zone_w <= 62.0) this.burrow_deliveries_1x1 += 1;
          this._relayRemaining -= 1;
          if (this._relayRemaining > 0) {
            absorbed = c.relay_first_energy;
            this.last_event = 'relay_first_drop';
            this.last_banner_fx = [dropX, dropY, this.time, '+1/2 RELAY!'];
            this.items = [];
            const edgeD = this._g5rActiveStep !== null ? this._g5rActiveStep.edge_d : 28.0;
            const [nxItem, nyItem] = this._placeZoneItem(edgeD);
            this._addItem('potato', nxItem, nyItem, false);
          } else {
            absorbed = c.c2_drop_energy;
            this.pure_relays_completed += 1;
            if (this.zone_w <= 122.0) this.pure_relays_2x2 += 1;
            if (this.zone_w <= 62.0) this.pure_relays_1x1 += 1;
            this.last_event = 'relay_complete';
            this.last_banner_fx = [dropX, dropY, this.time, '+2/2 RELAY!'];
            this.items = [];
            const passed = this.trial_active_time <= this.trial_time_limit;
            this._recordOutcome(passed);
            if (!this.in_delay && !this.graduated && this.current_class === clsBefore && this.seq_idx === seqBefore) {
              needRespawn = true;
            }
          }
        } else {
          this.last_event = 'dropped_outside';
        }
      }
    }

    // Hold Timers (Legacy C2 Hot-Potato vs v4.2/v4.3 G2 Pure Hold & G3/G4/G4.5/G5R hold tracking)
    if (heldItem !== null && absorbed === 0.0 && !this.in_delay && this.seq_idx === seqBefore) {
      if (this.current_class === 'c2') {
        heldItem.hold_time += dt;
        if (heldItem.hold_time > this.max_hold_sec) this.max_hold_sec = heldItem.hold_time;
        heldItem.heat = Math.max(0.0, 1.0 - heldItem.hold_time / c.potato_cool_sec);
        const stepCfg = this._c2Ladder[Math.min(this.lesson_idx, this._c2Ladder.length - 1)];
        if (
          !heldItem.milestone_paid &&
          stepCfg.hold_snack > 0.0 &&
          heldItem.heat > 0.0 &&
          heldItem.hold_time >= stepCfg.hold_sec
        ) {
          absorbed = stepCfg.hold_snack;
          heldItem.milestone_paid = true;
          this.hold_milestones_paid += 1;
          this.last_event = 'hold_milestone';
          this.last_banner_fx = [this.x, this.y, this.time, `+HOLD ${stepCfg.hold_sec.toFixed(1)}s`];
        }
      } else if (this.current_class === 'g2') {
        heldItem.hold_time += dt;
        if (heldItem.hold_time > this.max_hold_sec) this.max_hold_sec = heldItem.hold_time;
        if (heldItem.hold_time >= this._g2TargetHold) {
          absorbed = c.food_energy;
          this.hold_completions += 1;
          this.held_item_id = null;
          heldItem = null;
          this.items = [];
          this.last_event = 'hold_complete';
          this.last_banner_fx = [this.x, this.y, this.time, `+HOLD ${this._g2TargetHold.toFixed(1)}s!`];
          const passed = this.trial_active_time <= this.trial_time_limit;
          this._recordOutcome(passed);
          if (!this.in_delay && !this.graduated && this.current_class === clsBefore && this.seq_idx === seqBefore) {
            needRespawn = true;
          }
        }
      } else if (
        this.current_class === 'g3' ||
        this.current_class === 'g4' ||
        this.current_class === 'g45' ||
        this.current_class === 'g5r'
      ) {
        heldItem.hold_time += dt;
        if (heldItem.hold_time > this.max_hold_sec) this.max_hold_sec = heldItem.hold_time;
      }
    }

    // Trial Timers & Soft Resets
    if (!this.in_delay && this.current_class === clsBefore && this.seq_idx === seqBefore) {
      if (needRespawn || this.lesson_idx !== lessonBefore) {
        this._spawnCurrentTrial(false);
      } else {
        if (
          this._stillStreak >= 0.45 &&
          this.current_class !== 'c3' &&
          this.current_class !== 'g5' &&
          this.current_class !== 'g6'
        ) {
          this.trial_paused = true;
        } else {
          this.trial_paused = false;
          this.trial_active_time += dt;
          const timeoutMult = this.current_class === 'c1' || this.current_class === 'g1' ? 2.2 : 1.6;
          if (this.trial_active_time > this.trial_time_limit * timeoutMult) {
            this._recordOutcome(false);
            if (!this.in_delay && this.current_class === clsBefore && this.seq_idx === seqBefore) {
              this._spawnCurrentTrial(false);
            }
          }
        }
      }
    }

    return this._finishStep(dt, pain, absorbed, u0, u1, uGrip, uEat, bumped, includeTelemetry);
  }

  _finishStep(dt, pain, absorbed, u0, u1, uGrip, uEat, bumped, includeTelemetry = true) {
    const c = this.config;
    this.last_pain = pain;
    this.last_absorbed = absorbed;
    const carryStrain = this.held_item_id !== null ? 0.04 : 0.0;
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

    return includeTelemetry ? this.telemetry() : null;
  }

  telemetry() {
    const c = this.config;
    const winLen = this._lessonWindow.length;
    let winPasses = 0;
    for (let i = 0; i < winLen; i++) winPasses += this._lessonWindow[i];
    const passRate = winLen > 0 ? winPasses / winLen : 0.0;
    const curve = this._activeCurve();
    const [kneeXTilde, kneeY] = normalizedLogKnee(c.log_k, c.x_max);
    const c3Total = this.c3_delayed_choices + this.c3_immediate_choices;
    const c3DelayedRate = c3Total > 0 ? this.c3_delayed_choices / c3Total : 0.0;
    const c2Step =
      this.current_class === 'c2'
        ? this._c2Ladder[Math.min(this.lesson_idx, this._c2Ladder.length - 1)]
        : null;
    const g2Step =
      this.current_class === 'g2'
        ? G2_LADDER[Math.min(this.lesson_idx, G2_LADDER.length - 1)]
        : null;
    const g3Step =
      this.current_class === 'g3'
        ? G3_LADDER[Math.min(this.lesson_idx, G3_LADDER.length - 1)]
        : null;
    const g4Step =
      this.current_class === 'g4'
        ? this._g4Ladder[Math.min(this.lesson_idx, this._g4Ladder.length - 1)]
        : null;
    const g45Step =
      this.current_class === 'g45'
        ? G45_LADDER[Math.min(this.lesson_idx, G45_LADDER.length - 1)]
        : null;
    const g5rStep =
      this.current_class === 'g5r'
        ? G5_RELAY_LADDER[Math.min(this.lesson_idx, G5_RELAY_LADDER.length - 1)]
        : null;
    const c3Step =
      this.current_class === 'c3' || this.current_class === 'g5' || this.current_class === 'g6'
        ? this.lab_version === '4.4'
          ? G6_UNSEEN_LADDER[Math.min(this.lesson_idx, G6_UNSEEN_LADDER.length - 1)]
          : C3_LADDER[Math.min(this.lesson_idx, C3_LADDER.length - 1)]
        : null;

    return {
      tick: this.tick,
      time: this.time,
      day: this.day_num,
      circadian_phase: this.circadian_phase,
      pose: [this.x, this.y, this.theta],
      velocity: [this.v_fwd, this.omega],
      held_item_id: this.held_item_id,
      carrying: this.held_item_id !== null,
      items: this.items.map((it) => ({
        id: it.id,
        kind: it.kind,
        x: it.x,
        y: it.y,
        anchored: it.anchored,
        held: it.held,
        side: it.side,
        hold_time: it.hold_time,
        heat: it.heat,
        milestone_paid: it.milestone_paid,
      })),
      zone: {
        active: this.zone_active,
        x: this.zone_x,
        y: this.zone_y,
        w: this.zone_w,
        h: this.zone_h,
        area_pct: this.zone_active ? (100.0 * (this.zone_w * this.zone_h)) / (c.width * c.height) : 0.0,
      },
      gate: {
        active: this.gate_active,
        mode: this.lab_version === '4.4' && this.current_class === 'g6' ? 'unseen_wait_pad' : 'transparent_barrier',
        side: this.gate_side,
        rect: this.gate_rect.slice(),
        delay_total: this.gate_delay_total,
        delay_remaining: this.gate_delay_remaining,
        open: this.gate_open,
        wait_dwell: this.wait_dwell,
        reward_spawned: this._g6RewardSpawned,
        iti_remaining: this._g6ItiRemaining,
        has_temptation: this._g6HasTemptation,
      },
      actuators: this.last_actuators.slice(),
      sensors: this.last_sensors.slice(),
      proprio: this.last_proprio.slice(),
      pain: this.last_pain,
      absorbed_energy: this.last_absorbed,
      last_event: this.last_event,
      food_eaten: this.food_eaten,
      potato_grabs: this.potato_grabs,
      potato_drops: this.potato_drops,
      hold_milestones_paid: this.hold_milestones_paid,
      hold_completions: this.hold_completions,
      max_hold_sec: this.max_hold_sec,
      waypoint_carries: this.waypoint_carries,
      burrow_deliveries: this.burrow_deliveries,
      burrow_deliveries_inside: this.burrow_deliveries_inside,
      burrow_deliveries_outside: this.burrow_deliveries_outside,
      burrow_deliveries_no_snack: this.burrow_deliveries_no_snack,
      burrow_deliveries_2x2: this.burrow_deliveries_2x2,
      burrow_deliveries_1x1: this.burrow_deliveries_1x1,
      g45_leave_completions: this.g45_leave_completions,
      g45_out_food_completions: this.g45_out_food_completions,
      g45_bridge_relays: this.g45_bridge_relays,
      pure_relays_completed: this.pure_relays_completed,
      pure_relays_2x2: this.pure_relays_2x2,
      pure_relays_1x1: this.pure_relays_1x1,
      g45_phase: this._g45Phase,
      relay_remaining: this._relayRemaining,
      g2_target_hold: this._g2TargetHold,
      c3_delayed_choices: this.c3_delayed_choices,
      c3_immediate_choices: this.c3_immediate_choices,
      c3_delayed_rate: c3DelayedRate,
      wall_bumps: this.wall_bumps,
      total_distance: this.total_distance,
      curriculum: {
        lab_version: this.lab_version,
        curve_mode: this.lab_version === '4.4' ? 'exponential' : 'knee_log',
        exp_beta: c.exp_beta,
        sensor_layout:
          this.lab_version === '4.2' || this.lab_version === '4.3' || this.lab_version === '4.4'
            ? 'v4.2_stereo_burrow'
            : 'v4.0_separate_scents',
        schedule: this.schedule.map((e) => ({ ...e })),
        enabled_sequence: this.enabled_sequence.map((e) => ({ ...e })),
        seq_idx: this.seq_idx,
        current_class: this.current_class,
        lesson_idx: this.lesson_idx,
        num_lessons: curve.length,
        graduated: this.graduated,
        graduated_day: this.graduated_day,
        class_completed_days: { ...this.class_completed_days },
        in_delay: this.in_delay,
        delay_remaining: this.delay_remaining,
        delay_total: this.delay_total,
        delay_from_class: this.delay_from_class,
        delay_to_class: this.delay_to_class,
        trial_type: this.trial_type,
        trial_subtype: this.trial_subtype,
        trial_target_val: this.trial_target_val,
        trial_active_time: this.trial_active_time,
        trial_time_limit: this.trial_time_limit,
        trial_paused: this.trial_paused,
        c2_step: c2Step ? { ...c2Step } : null,
        g2_step: g2Step ? { ...g2Step } : null,
        g3_step: g3Step ? { ...g3Step } : null,
        g4_step: g4Step ? { ...g4Step } : null,
        g45_step: g45Step ? { ...g45Step } : null,
        g5r_step: g5rStep ? { ...g5rStep } : null,
        c3_step: c3Step ? { ...c3Step } : null,
        knee_x: kneeXTilde * c.x_max,
        knee_y: kneeY,
        knee_stop_x: c.knee_stop_frac * c.x_max,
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
