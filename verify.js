#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');
const Sim = require('./sim.js');

// ==================== 1. Strict Zero-Oracle Static Leak Guard ====================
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
    // Direct private agent-mind access (coupling MUST go strictly through public view.partnerSignal!)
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
  console.log('[PASS] Static Zero-Oracle Leak Guard: 0 violations across ' + forbidden.length + ' forbidden tokens.');
}

// ==================== 2. Multi-Seed Coupling Comparison Runner ====================
function runScenario(label, seeds, durationSec, worldOpts, agentOpts, midRunHook) {
  const rows = [];
  const totalSteps = Math.round(durationSec * 60);

  for (const seed of seeds) {
    const world = Sim.createWorld(seed, worldOpts);
    const a0 = Sim.createAgent(Object.assign({ id: 0, seed: seed * 17 + 1 }, agentOpts));
    const a1 = Sim.createAgent(Object.assign({ id: 1, seed: seed * 31 + 7 }, agentOpts));

    let preShiftTrust = 0, preN = 0, minPostTrust = 1.0, postPeakSurp = 0;

    for (let s = 0; s < totalSteps; s++) {
      if (midRunHook) midRunHook(s, world, a0, a1);
      Sim.stepEpisode(world, a0, a1);
      if (midRunHook) {
        if (s > totalSteps * 0.35 && s < totalSteps * 0.50) {
          preShiftTrust += a0.couplingTrust; preN++;
        } else if (s > totalSteps * 0.50) {
          if (a0.couplingTrust < minPostTrust) minPostTrust = a0.couplingTrust;
          if (a0.partnerModel.partnerSurprise > postPeakSurp) postPeakSurp = a0.partnerModel.partnerSurprise;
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
      fights: m.fightCount,
      fightTime: m.fightTime,
      deadlocks: m.deadlockCount,
      deadlockTime: m.deadlockTime,
      trips: m.tripCount,
      blockingTime: m.blockingTime,
      overshoots: m.landingOvershoots,
      shoves: m.partnerGoalShoves,
      chapter: world.chapter,
      liftEst: 0.5 * (a0.partnerModel.pinchLiftEst + a1.partnerModel.pinchLiftEst),
      cells: 0.5 * (a0.mappedSolidCells + a1.mappedSolidCells),
      preShiftTrust: preN ? preShiftTrust / preN : 0,
      minPostTrust,
      postPeakSurp,
    });
  }

  const avg = (k) => rows.reduce((s, r) => s + r[k], 0) / rows.length;
  const summary = {
    label,
    goals: +avg('goals').toFixed(2),
    fullGoals: +avg('fullGoals').toFixed(2),
    pinchSolves: +avg('pinchSolves').toFixed(2),
    pinchPct: +avg('pinchPct').toFixed(1),
    pinchTime: +avg('pinchTime').toFixed(1),
    pinchCarryDist: +avg('pinchCarryDist').toFixed(2),
    fights: +avg('fights').toFixed(2),
    fightTime: +avg('fightTime').toFixed(1),
    deadlocks: +avg('deadlocks').toFixed(2),
    deadlockTime: +avg('deadlockTime').toFixed(1),
    trips: +avg('trips').toFixed(1),
    blockingTime: +avg('blockingTime').toFixed(1),
    overshoots: +avg('overshoots').toFixed(1),
    shoves: +avg('shoves').toFixed(2),
    chapter: +avg('chapter').toFixed(2),
    liftEst: +avg('liftEst').toFixed(2),
    cells: +avg('cells').toFixed(1),
  };

  console.log(
    `\n${label} (${seeds.length} seeds, ${durationSec}s):\n` +
    `  Goals: ${summary.goals} (Full >=78%: ${summary.fullGoals}, Ch.${summary.chapter}) | Pinch Solves: ${summary.pinchSolves} (${summary.pinchPct}%)\n` +
    `  Pinch Time: ${summary.pinchTime}s | Pinch Carry: ${summary.pinchCarryDist}m | LiftEst: ${summary.liftEst}x | Cells: ${summary.cells}\n` +
    `  Pathologies -> Fights: ${summary.fights} (${summary.fightTime}s) | Deadlocks: ${summary.deadlocks} (${summary.deadlockTime}s) | Trips: ${summary.trips} | Block: ${summary.blockingTime}s | Overshoots: ${summary.overshoots} | Shoves: ${summary.shoves}`
  );
  if (midRunHook) {
    console.log(
      `  Coupling Trust Shift -> Pre-Shift Trust: ${(avg('preShiftTrust')*100).toFixed(0)}% | Min Post-Shift Trust: ${(avg('minPostTrust')*100).toFixed(0)}% | Peak Partner Surprise: ${(avg('postPeakSurp')*100).toFixed(0)}%`
    );
  }
  return summary;
}

runStaticLeakGuard();

const SEEDS = [101, 202, 303, 404, 505, 606];
const DUR = 200;

runScenario(
  'A. Coupled Hand Bus + Textbook (Sparse, Coop Mat)',
  SEEDS, DUR,
  { regimeIdx: 0, shapeId: 'T', curriculumEnabled: true, startChapter: 1 },
  { oracleGoal: false, enablePartnerDynamics: true, enablePartnerAvoidance: true, enableCoupling: true }
);

runScenario(
  'B. Coupled Hand Bus — Unstructured (Oracle Goal, Coop Mat)',
  SEEDS, DUR,
  { regimeIdx: 0, shapeId: 'T', curriculumEnabled: false },
  { oracleGoal: true, enablePartnerDynamics: true, enablePartnerAvoidance: true, enableCoupling: true }
);

runScenario(
  'C. Uncoupled Visual-Only (Partner-as-World-Dynamics, Oracle Goal, Coop Mat)',
  SEEDS, DUR,
  { regimeIdx: 0, shapeId: 'T', curriculumEnabled: false },
  { oracleGoal: true, enablePartnerDynamics: true, enablePartnerAvoidance: true, enableCoupling: false }
);

runScenario(
  'D. Naive Independent (Blind to Partner, Oracle Goal, Coop Mat)',
  SEEDS, DUR,
  { regimeIdx: 0, shapeId: 'T', curriculumEnabled: false },
  { oracleGoal: true, enablePartnerDynamics: false, enablePartnerAvoidance: false, enableCoupling: false }
);

runScenario(
  'E. Coupled Hand Bus + 15s Physical Coach -> Solo (Sparse, Coop Mat)',
  SEEDS, DUR,
  { regimeIdx: 0, shapeId: 'T', curriculumEnabled: false, initialCoachSec: 15 },
  { oracleGoal: false, enablePartnerDynamics: true, enablePartnerAvoidance: true, enableCoupling: true }
);

runScenario(
  'F. Coupled Hand Bus on Pure Planar Tabletop (No Micro-Lift, Oracle Goal)',
  SEEDS, DUR,
  { regimeIdx: 1, shapeId: 'T', curriculumEnabled: false },
  { oracleGoal: true, enablePartnerDynamics: true, enablePartnerAvoidance: true, enableCoupling: true }
);

runScenario(
  'G. Coupled Hand Bus + Partner B Reversed at t=100s (Auto-Decouple Trust Gate)',
  SEEDS, DUR,
  { regimeIdx: 0, shapeId: 'T', curriculumEnabled: false },
  { oracleGoal: true, enablePartnerDynamics: true, enablePartnerAvoidance: true, enableCoupling: true },
  (s, world) => {
    if (s === 100 * 60) Sim.setPartnerBSabotage(world, 'reversed');
  }
);
