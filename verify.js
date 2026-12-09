#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');
const Sim = require('./sim.js');

// ==================== 1. Strict Zero-Oracle & Nameless-Skill Static Leak Guard ====================
function runStaticLeakGuard() {
  const src = fs.readFileSync(path.join(__dirname, 'sim.js'), 'utf8');
  const startIdx = src.indexOf('// === AGENT CODE START');
  const endIdx = src.indexOf('// === AGENT CODE END ===');
  if (startIdx < 0 || endIdx <= startIdx) {
    console.error('LEAK GUARD ERROR: missing AGENT CODE START/END markers in sim.js');
    process.exit(1);
  }
  const agentBlock = src.slice(startIdx, endIdx);
  const lowerBlock = agentBlock.toLowerCase();

  const forbiddenCode = [
    // Cheese / wall / world geometry oracles
    'world.cx', 'world.cy', 'world.walls', 'world.mouse', 'world.scentGrid', 'world.bfsDistGrid',
    'world.isWallTrap', 'rayRectDist', 'rayCircleDist', 'pointInWall', 'buildStageLayout', 'STAGES',
    'sampleScent',
  ];
  const forbiddenNames = [
    'u-turn', 'coarse scan', 'fine scan', 'turn left', 'turn right', 'go forward', 'go backward',
  ];

  const violations = [];
  for (const tok of forbiddenCode) {
    if (agentBlock.includes(tok)) violations.push(tok);
  }
  for (const nm of forbiddenNames) {
    if (lowerBlock.includes(nm)) violations.push('skill-name:"' + nm + '"');
  }
  if (violations.length > 0) {
    console.error('STATIC LEAK GUARD FAILED! Violations in agent code:', violations.join(', '));
    process.exit(1);
  }
  console.log('[PASS] Static Zero-Oracle & Nameless-Skill Leak Guard: 0 violations across ' + (forbiddenCode.length + forbiddenNames.length) + ' checks.');
}

// ==================== 2. Multi-Seed A/B Runner ====================
function runScenario(label, seeds, durationSec, worldOpts, brainOpts, afterWarmupWallTrapSec) {
  const rows = [];
  const mainSteps = Math.round(durationSec * 60);
  const trapSteps = Math.round((afterWarmupWallTrapSec || 0) * 60);

  for (const seed of seeds) {
    const world = Sim.createWorld(seed, worldOpts);
    const brain = Sim.createMouseBrain(Object.assign({ seed: seed * 37 + 13 }, brainOpts));

    for (let s = 0; s < mainSteps; s++) {
      Sim.stepEpisode(world, brain);
    }
    const preExamStage = world.stage;
    const preExamCheese = world.cheeseCount;

    let trapSolvesPost = 0, trapDetoursPost = 0, trapAttemptsPost = 0, trapBumpsPost = 0;
    if (trapSteps > 0) {
      const prevSolves = world.wallTrapSolves;
      const prevDetours = world.delayedDetourSolves;
      const prevAtt = world.wallTrapAttempts;
      const prevBumps = world.totalBumps;
      world.curriculumEnabled = false;
      Sim.setStage(world, 5);
      for (let s = 0; s < trapSteps; s++) {
        Sim.stepEpisode(world, brain);
      }
      trapSolvesPost = world.wallTrapSolves - prevSolves;
      trapDetoursPost = world.delayedDetourSolves - prevDetours;
      trapAttemptsPost = Math.max(1, world.wallTrapAttempts - prevAtt);
      trapBumpsPost = world.totalBumps - prevBumps;
    }

    rows.push({
      cheese: world.cheeseCount,
      preExamCheese,
      stage: preExamStage,
      wallTrapSolves: world.wallTrapSolves,
      detourSolves: world.delayedDetourSolves,
      bumps: world.totalBumps,
      bumpTime: world.bumpTime,
      ltm: brain.ltmCount,
      skillsTotal: brain.skills.length,
      recalls: brain.totalDecisions > 0 ? (100 * brain.skillRecalls / brain.totalDecisions) : 0,
      wScentNear: brain.wScentNear,
      wScentGrad: brain.wScentGrad,
      wWallBump: brain.wWallBump,
      curveShift: brain.curveShiftMag,
      dipDepth: brain.curves.approachW.dipDepth,
      dipX: brain.curves.approachW.dipX,
      gL_fwd: brain.learners[0].gFwd,
      gL_yaw: brain.learners[0].gYaw,
      gR_fwd: brain.learners[1].gFwd,
      gR_yaw: brain.learners[1].gYaw,
      gE: brain.learners[2].gGaze,
      trapSolvesPost,
      trapDetoursPost,
      trapBumpsPost,
    });
  }

  const avg = (k) => rows.reduce((s, r) => s + r[k], 0) / rows.length;
  const line1 =
    `\n${label} (${seeds.length} seeds, ${durationSec}s` + (trapSteps ? ` + ${afterWarmupWallTrapSec}s Wall-Trap Exam` : '') + `):\n` +
    `  Cheese: ${avg('cheese').toFixed(2)} (Pre-Exam: ${avg('preExamCheese').toFixed(2)}) | Organic Stage Reached: ${avg('stage').toFixed(2)} | Wall-Trap Solves: ${avg('wallTrapSolves').toFixed(2)} (Delayed Detours: ${avg('detourSolves').toFixed(2)})\n` +
    `  Skills -> LTM: ${avg('ltm').toFixed(1)} / ${avg('skillsTotal').toFixed(1)} | Skill Recall: ${avg('recalls').toFixed(1)}% | Bumps: ${avg('bumps').toFixed(1)} (${avg('bumpTime').toFixed(1)}s)\n` +
    `  Learned Assocs -> ScentNear: ${(avg('wScentNear') * 100).toFixed(0)}% | ScentGrad: ${(avg('wScentGrad') * 100).toFixed(0)}% | WallBump: ${(avg('wWallBump') * 100).toFixed(0)}% | CurveShift: ${avg('curveShift').toFixed(2)} (W-dip=${avg('dipDepth').toFixed(2)} @ ${avg('dipX').toFixed(2)})\n` +
    `  Learned Body Model (from 0.0) -> L:(fwd=${avg('gL_fwd').toFixed(2)}, yaw=${avg('gL_yaw').toFixed(2)}) | R:(fwd=${avg('gR_fwd').toFixed(2)}, yaw=${avg('gR_yaw').toFixed(2)}) | Eye:(gaze=${avg('gE').toFixed(2)})`;
  console.log(line1);
  if (trapSteps > 0) {
    console.log(
      `  Post-Textbook Wall-Trap Exam (${afterWarmupWallTrapSec}s) -> Solves: ${avg('trapSolvesPost').toFixed(2)} (Delayed Detours: ${avg('trapDetoursPost').toFixed(2)}) | Bumps: ${avg('trapBumpsPost').toFixed(1)}`
    );
  }
}

runStaticLeakGuard();

const SEEDS = [101, 202, 303, 404, 505, 606];

runScenario(
  'A. Plastic S/U/W Curves + 5-Stage Textbook (3 Independent Mini-Learners)',
  SEEDS, 260,
  { curriculumEnabled: true, startStage: 1 },
  { plasticCurves: true, linearDrive: false },
  160
);

runScenario(
  'B. Fixed S/U/W Curves + 5-Stage Textbook (A/B Control — Frozen Curves)',
  SEEDS, 260,
  { curriculumEnabled: true, startStage: 1 },
  { plasticCurves: false, linearDrive: false },
  160
);

runScenario(
  'C. Plastic S/U/W Curves — Unstructured Straight to Wall Trap (No Textbook)',
  SEEDS, 260,
  { curriculumEnabled: false, startStage: 5 },
  { plasticCurves: true, linearDrive: false },
  160
);

runScenario(
  'D. Linear Drive Ablation + 5-Stage Textbook (No W-Curve / No Habituation)',
  SEEDS, 260,
  { curriculumEnabled: true, startStage: 1 },
  { plasticCurves: false, linearDrive: true },
  160
);
