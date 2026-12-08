#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');
const Sim = require('./sim.js');

// ==================== 1. Strict Zero-Oracle & Decentralization Static Leak Guard ====================
function runStaticLeakGuard() {
  const src = fs.readFileSync(path.join(__dirname, 'sim.js'), 'utf8');
  const startIdx = src.indexOf('// === AGENT CODE START');
  const endIdx = src.indexOf('// === AGENT CODE END ===');
  if (startIdx < 0 || endIdx <= startIdx) {
    console.error('LEAK GUARD ERROR: missing AGENT CODE START/END markers in sim.js');
    process.exit(1);
  }
  const agentBlock = src.slice(startIdx, endIdx);

  const forbidden = [
    // Shape geometry oracles
    'SHAPE_DEFS', 'T_BOXES', 'T_KEYPOINTS', 'computeShapeIoU', 'computeTIoU', 'iouPoints', 'closestPointBox',
    // Simulator ground-truth contact / wrench / pinch / gust oracles
    'world.inContact', 'world.contactFx', 'world.contactFy', 'world.pinchActive', 'world.pinchQuality',
    'world.pinchSqueeze', 'world.gustActive', 'world.agentCollision', 'world.iou', 'world.bodies',
    'b.inContact', 'b.contactFx', 'b.contactFn',
    // Agent-to-agent telepathy
    'otherAgent', 'partnerAgent', 'agent0', 'agent1',
  ];

  const violations = [];
  for (const tok of forbidden) {
    if (agentBlock.includes(tok)) violations.push(tok);
  }
  if (violations.length > 0) {
    console.error('STATIC LEAK GUARD FAILED! Forbidden tokens in agent code:', violations.join(', '));
    process.exit(1);
  }
  console.log('[PASS] Static Zero-Oracle & Decentralization Leak Guard: 0 violations across ' + forbidden.length + ' forbidden tokens.');
}

// ==================== 2. Multi-Seed Scenario Runner ====================
function runScenario(label, seeds, durationSec, worldOpts, agentOpts, midRunHook) {
  const rows = [];
  const totalSteps = Math.round(durationSec * 60);

  for (const seed of seeds) {
    const world = Sim.createWorld(seed, worldOpts);
    const a0 = Sim.createAgent(Object.assign({ id: 0, seed: seed * 17 + 1 }, agentOpts));
    const a1 = Sim.createAgent(Object.assign({ id: 1, seed: seed * 31 + 7 }, agentOpts));

    let preShiftErr = 0, preShiftN = 0, postShiftErrPeak = 0, postShiftErrEnd = 0, postEndN = 0;

    for (let s = 0; s < totalSteps; s++) {
      if (midRunHook) midRunHook(s, world, a0, a1);
      Sim.stepEpisode(world, a0, a1);
      if (midRunHook) {
        if (s > totalSteps * 0.35 && s < totalSteps * 0.50) {
          preShiftErr += a0.partnerModel.predErrSmooth; preShiftN++;
        } else if (s > totalSteps * 0.50 && s < totalSteps * 0.62) {
          if (a0.partnerModel.partnerSurprise > postShiftErrPeak) postShiftErrPeak = a0.partnerModel.partnerSurprise;
        } else if (s > totalSteps * 0.85) {
          postShiftErrEnd += a0.partnerModel.predErrSmooth; postEndN++;
        }
      }
    }

    const m = world.metrics;
    rows.push({
      goals: world.goalsScored,
      fullGoals: world.fullGoalsScored,
      pinchSolves: world.pinchSolves,
      pinchPct: world.goalsScored > 0 ? (100 * world.pinchSolves / world.goalsScored) : 0,
      pinchTime: m.pinchTime,
      pinchCarryDist: m.pinchCarryDist,
      deadlocks: m.deadlockCount,
      deadlockTime: m.deadlockTime,
      trips: m.tripCount,
      blockingTime: m.blockingTime,
      overshoots: m.landingOvershoots,
      shoves: m.partnerGoalShoves,
      chapter: world.chapter,
      liftEst: 0.5 * (a0.partnerModel.pinchLiftEst + a1.partnerModel.pinchLiftEst),
      predErr: 0.5 * (a0.partnerModel.predErrSmooth + a1.partnerModel.predErrSmooth),
      cells: 0.5 * (a0.mappedSolidCells + a1.mappedSolidCells),
      preShiftErr: preShiftN ? preShiftErr / preShiftN : 0,
      postShiftPeak: postShiftErrPeak,
      postShiftEnd: postEndN ? postShiftErrEnd / postEndN : 0,
    });
  }

  const avg = (k) => rows.reduce((s, r) => s + r[k], 0) / rows.length;
  const summary = {
    label,
    seeds: seeds.length,
    goals: +avg('goals').toFixed(2),
    fullGoals: +avg('fullGoals').toFixed(2),
    pinchSolves: +avg('pinchSolves').toFixed(2),
    pinchPct: +avg('pinchPct').toFixed(1),
    pinchTime: +avg('pinchTime').toFixed(1),
    pinchCarryDist: +avg('pinchCarryDist').toFixed(2),
    deadlocks: +avg('deadlocks').toFixed(2),
    deadlockTime: +avg('deadlockTime').toFixed(1),
    trips: +avg('trips').toFixed(1),
    blockingTime: +avg('blockingTime').toFixed(1),
    overshoots: +avg('overshoots').toFixed(1),
    shoves: +avg('shoves').toFixed(2),
    chapter: +avg('chapter').toFixed(2),
    liftEst: +avg('liftEst').toFixed(2),
    predErr: +avg('predErr').toFixed(3),
    cells: +avg('cells').toFixed(1),
  };

  console.log(
    `\n${label} (${seeds.length} seeds, ${durationSec}s):\n` +
    `  Goals: ${summary.goals} (Full >=78%: ${summary.fullGoals}, Ch.${summary.chapter}) | Pinch Solves: ${summary.pinchSolves} (${summary.pinchPct}%)\n` +
    `  Pinch Time: ${summary.pinchTime}s | Pinch Carry: ${summary.pinchCarryDist}m | Learned LiftEst: ${summary.liftEst}x | Cells: ${summary.cells}\n` +
    `  Pathologies -> Deadlocks: ${summary.deadlocks} (${summary.deadlockTime}s) | Trips: ${summary.trips} | Block: ${summary.blockingTime}s | Overshoots: ${summary.overshoots} | Goal-Shoves: ${summary.shoves}`
  );
  if (midRunHook) {
    console.log(
      `  Partner-Shift Adaptation -> Pre-Shift PredErr: ${avg('preShiftErr').toFixed(3)} | Post-Shift Partner Surprise Peak: ${(avg('postShiftPeak')*100).toFixed(0)}% | End PredErr: ${avg('postShiftEnd').toFixed(3)}`
    );
  }
  return summary;
}

runStaticLeakGuard();

const SEEDS = [101, 202, 303, 404, 505, 606];
const DUR = 200;

runScenario(
  'A. Partner-Dynamics + Textbook (Sparse, Coop Mat)',
  SEEDS, DUR,
  { regimeIdx: 0, shapeId: 'T', curriculumEnabled: true, startChapter: 1 },
  { oracleGoal: false, enablePartnerDynamics: true, enablePartnerAvoidance: true }
);

runScenario(
  'B. Partner-Dynamics + 15s Physical Coach -> Solo (Sparse, Coop Mat)',
  SEEDS, DUR,
  { regimeIdx: 0, shapeId: 'T', curriculumEnabled: false, initialCoachSec: 15 },
  { oracleGoal: false, enablePartnerDynamics: true, enablePartnerAvoidance: true }
);

runScenario(
  'C. Naive Independent 2-Agent (Blind to Partner, Oracle Goal, Coop Mat)',
  SEEDS, DUR,
  { regimeIdx: 0, shapeId: 'T', curriculumEnabled: false },
  { oracleGoal: true, enablePartnerDynamics: false, enablePartnerAvoidance: false }
);

runScenario(
  'D. Unstructured Partner-Dynamics (Oracle Goal, Coop Mat)',
  SEEDS, DUR,
  { regimeIdx: 0, shapeId: 'T', curriculumEnabled: false },
  { oracleGoal: true, enablePartnerDynamics: true, enablePartnerAvoidance: true }
);

runScenario(
  'E. Pure Planar Tabletop (No Micro-Lift, Partner-Dynamics, Oracle Goal)',
  SEEDS, DUR,
  { regimeIdx: 1, shapeId: 'T', curriculumEnabled: false },
  { oracleGoal: true, enablePartnerDynamics: true, enablePartnerAvoidance: true }
);

runScenario(
  'F. Partner B Reversed Mid-Run (t=100s) — Online Partner-Dynamics Shift',
  SEEDS, DUR,
  { regimeIdx: 0, shapeId: 'T', curriculumEnabled: false },
  { oracleGoal: true, enablePartnerDynamics: true, enablePartnerAvoidance: true },
  (s, world) => {
    if (s === 100 * 60) Sim.setPartnerBSabotage(world, 'reversed');
  }
);
