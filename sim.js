/**
 * Dexterity: Decentralized 2-Agent Cooperative Pinch-and-Carry Simulation
 *
 * A bimanual multi-agent variant of CorelliaLab/curious_tpush where TWO independent,
 * zero-oracle curious agents share a single 2D workspace with a rigid T-block (or unseen
 * L/C/U/I shapes) and learn to:
 *   1. Map the object by touch alone (zero shape geometry oracle),
 *   2. Discover the hidden goal + pinch affordances from sparse rewards,
 *   3. Model the OTHER agent's behavior online via RLS as part of world dynamics
 *      (zero telepathy, zero centralized planner),
 *   4. Establish an opposing friction-cone pinch and cooperatively translate, rotate,
 *      and compliantly dock the object into the goal zone.
 *
 * Also instruments emergent multi-agent pathologies:
 *   - Deadlocks (symmetric opposing squeeze with zero net motion)
 *   - Tripping / agent-agent collisions
 *   - Blocking (one agent wedged between partner and object)
 *   - Landing overshoots (coupled near-goal oscillation)
 *   - Partner-toward-goal shoves (accidentally pushing partner into the goal zone!)
 */

(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.DexterityPinchSim = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  // ==================== World Constants ====================
  const DT = 1 / 60;
  const ARENA_X = 1.65;
  const ARENA_Y = 1.25;
  const R_PUSH = 0.105;
  const OBJ_LIM_X = ARENA_X - 0.56;
  const OBJ_LIM_Y = ARENA_Y - 0.54;

  // Physics-engine & evaluator-only object geometry bank (NEVER read by agents!)
  function buildShapeIoUPoints(boxes) {
    const pts = [];
    for (let bi = 0; bi < boxes.length; bi++) {
      const b = boxes[bi];
      const nx = Math.max(3, Math.round((2 * b.hx) / 0.056));
      const ny = Math.max(3, Math.round((2 * b.hy) / 0.056));
      for (let ix = 0; ix < nx; ix++) {
        const x = (b.cx - b.hx) + (ix + 0.5) * ((2 * b.hx) / nx);
        for (let iy = 0; iy < ny; iy++) {
          const y = (b.cy - b.hy) + (iy + 0.5) * ((2 * b.hy) / ny);
          pts.push({ x, y });
        }
      }
    }
    return pts;
  }

  const SHAPE_DEFS = {
    T: {
      id: 'T', name: 'T-Block', shortName: 'T',
      boxes: [
        { name: 'crossbar', cx: 0.0, cy: 0.120, hx: 0.28, hy: 0.085 },
        { name: 'stem',     cx: 0.0, cy: -0.160, hx: 0.085, hy: 0.195 },
      ],
      coachPinchPairs: [
        { a: { rx: -0.085, ry: -0.10, nx: -1, ny: 0 }, b: { rx: 0.085, ry: -0.10, nx: 1, ny: 0 } },
        { a: { rx: -0.28,  ry: 0.12,  nx: -1, ny: 0 }, b: { rx: 0.28,  ry: 0.12,  nx: 1, ny: 0 } },
      ],
    },
    L: {
      id: 'L', name: 'L-Block', shortName: 'L',
      boxes: [
        { name: 'vert', cx: -0.155, cy: 0.000, hx: 0.085, hy: 0.275 },
        { name: 'foot', cx:  0.075, cy: -0.190, hx: 0.205, hy: 0.085 },
      ],
      coachPinchPairs: [
        { a: { rx: -0.24, ry: 0.05, nx: -1, ny: 0 }, b: { rx: -0.07, ry: 0.05, nx: 1, ny: 0 } },
        { a: { rx: 0.08, ry: -0.275, nx: 0, ny: -1 }, b: { rx: 0.08, ry: -0.105, nx: 0, ny: 1 } },
      ],
    },
    C: {
      id: 'C', name: 'C-Bracket', shortName: 'C',
      boxes: [
        { name: 'spine',   cx: -0.175, cy:  0.000, hx: 0.080, hy: 0.270 },
        { name: 'top_arm', cx:  0.030, cy:  0.195, hx: 0.195, hy: 0.075 },
        { name: 'bot_arm', cx:  0.030, cy: -0.195, hx: 0.195, hy: 0.075 },
      ],
      coachPinchPairs: [
        { a: { rx: 0.02, ry: 0.27, nx: 0, ny: 1 }, b: { rx: 0.02, ry: -0.27, nx: 0, ny: -1 } },
      ],
    },
    U: {
      id: 'U', name: 'U-Fork', shortName: 'U',
      boxes: [
        { name: 'base',        cx:  0.000, cy: -0.185, hx: 0.265, hy: 0.080 },
        { name: 'left_prong',  cx: -0.190, cy:  0.045, hx: 0.075, hy: 0.215 },
        { name: 'right_prong', cx:  0.190, cy:  0.045, hx: 0.075, hy: 0.215 },
      ],
      coachPinchPairs: [
        { a: { rx: -0.265, ry: 0.04, nx: -1, ny: 0 }, b: { rx: 0.265, ry: 0.04, nx: 1, ny: 0 } },
      ],
    },
    I: {
      id: 'I', name: 'I-Beam', shortName: 'I',
      boxes: [
        { name: 'top_flange', cx: 0.0, cy:  0.215, hx: 0.245, hy: 0.070 },
        { name: 'web',        cx: 0.0, cy:  0.000, hx: 0.075, hy: 0.165 },
        { name: 'bot_flange', cx: 0.0, cy: -0.215, hx: 0.245, hy: 0.070 },
      ],
      coachPinchPairs: [
        { a: { rx: -0.075, ry: 0.0, nx: -1, ny: 0 }, b: { rx: 0.075, ry: 0.0, nx: 1, ny: 0 } },
      ],
    },
  };
  const SHAPE_IDS = ['T', 'L', 'C', 'U', 'I'];
  for (let si = 0; si < SHAPE_IDS.length; si++) {
    const sh = SHAPE_DEFS[SHAPE_IDS[si]];
    sh.iouPoints = buildShapeIoUPoints(sh.boxes);
  }
  const T_BOXES = SHAPE_DEFS.T.boxes;
  const T_KEYPOINTS = [
    { x: -0.24, y: 0.120 },
    { x:  0.24, y: 0.120 },
    { x:  0.00, y: -0.30 },
  ];

  const GRID_N = 19;
  const GRID_HALF = 0.66;
  const GRID_CELL = (2 * GRID_HALF) / GRID_N;

  const MU_PUSH = 7.5;
  const U_MAX = 16.0;
  const K_CONTACT = 125.0;
  const C_CONTACT = 7.5;
  const MU_SLIDE = 0.88;     // Rubberized fingertips for friction-cone pinching
  const K_TANG = 20.0;
  const K_AGENT_AGENT = 190.0;
  const C_AGENT_AGENT = 11.0;
  const GOAL_IOU_THRESH = 0.78;
  const GOAL_HOLD_TIME = 0.22;

  const CHAPTERS = [
    { id: 1, shortName: 'Ch.1 Pinch Assoc', name: 'Ch. 1: Pinch & Goal Association', iouThresh: 0.44, holdTime: 0.12, reqSolves: 4,
      desc: 'Both agents start flanking the object near the glowing pad so they discover pinching + target alignment from sparse rewards.' },
    { id: 2, shortName: 'Ch.2 Pinch & Carry', name: 'Ch. 2: Cooperative Transport & Rotation', iouThresh: 0.50, holdTime: 0.15, reqSolves: 5,
      desc: 'Wide forgiving pad — lateral pinch-carries, 90° torque-couple rotations, and 180° flips teach opposing grip & partner dynamics.' },
    { id: 3, shortName: 'Ch.3 Fine Landing', name: 'Ch. 3: Compliant Bimanual Docking', iouThresh: 0.64, holdTime: 0.19, reqSolves: 5,
      desc: 'Tolerance tightens (56% → 78% IoU), forcing both agents to coordinate Focus & soft-touch admittance without bouncing.' },
    { id: 4, shortName: 'Ch.4 Full Mastery', name: 'Ch. 4: Full Pinch-Carry + Same-Side Starts', iouThresh: 0.78, holdTime: 0.22, reqSolves: 8,
      desc: 'Full 78% IoU precision including awkward same-side starts where agents must split around the block without tripping or deadlocking.' },
    { id: 5, shortName: 'Ch.5 Partner+Phys Exam', name: 'Ch. 5: Dynamics & Partner-Shift Exam', iouThresh: 0.78, holdTime: 0.22, reqSolves: 999,
      desc: 'Rotates Coop Heavy Mat, Heavy Stem, Heavy Bar, Casters + Ice, and Asymmetric/Reversed Partner B + wind gusts.' },
  ];

  const REGIMES = [
    {
      id: 'coop_heavy', name: 'Coop Heavy Mat (Pinch-Lift)', shortName: 'Coop Mat', color: '#10b981',
      desc: 'Heavy floor drag solo; opposing pinch micro-lifts the block for crisp bilateral carry & rotation.',
      B0: [1, 0, 0, 1], B1: [1, 0, 0, 1], M_lin: [1.08, 0, 0, 1.08], m_w: 20.0, pivot: [0.0, 0.0],
      mu_lin: 5.0, mu_w: 5.0, coopLift: true, soloDragMult: 1.90, soloMobMult: 0.48, pinchMobMult: 1.16, pinchDragMult: 0.74,
    },
    {
      id: 'pure_planar', name: 'Pure Planar Tabletop', shortName: 'Pure Planar', color: '#3b82f6',
      desc: 'Zero micro-lift — pure 2D Coulomb friction-cone pinching on a standard Push-T table.',
      B0: [1, 0, 0, 1], B1: [1, 0, 0, 1], M_lin: [1.02, 0, 0, 1.02], m_w: 19.5, pivot: [0.0, 0.0],
      mu_lin: 5.0, mu_w: 5.0, coopLift: false, soloDragMult: 1.0, soloMobMult: 1.0, pinchMobMult: 1.0, pinchDragMult: 1.0,
    },
    {
      id: 'heavy_stem', name: 'Weighted Base (Coop)', shortName: 'Heavy Stem', color: '#14b8a6',
      desc: 'Heavy grip pad on base — pivots around lower stem; opposing pinch stabilizes rotation.',
      B0: [1, 0, 0, 1], B1: [1, 0, 0, 1], M_lin: [0.84, 0, 0, 0.84], m_w: 23.0, pivot: [0.0, -0.25],
      mu_lin: 5.2, mu_w: 4.5, coopLift: true, soloDragMult: 1.75, soloMobMult: 0.54, pinchMobMult: 1.14, pinchDragMult: 0.78,
    },
    {
      id: 'heavy_bar', name: 'Weighted Top (Coop)', shortName: 'Heavy Bar', color: '#f59e0b',
      desc: 'Heavy grip pad on top — pivots around upper bar.',
      B0: [1, 0, 0, 1], B1: [1, 0, 0, 1], M_lin: [0.84, 0, 0, 0.84], m_w: 23.0, pivot: [0.0, 0.165],
      mu_lin: 5.2, mu_w: 4.5, coopLift: true, soloDragMult: 1.75, soloMobMult: 0.54, pinchMobMult: 1.14, pinchDragMult: 0.78,
    },
    {
      id: 'caster_ice', name: 'Crooked Casters + Ice', shortName: 'Casters + Ice', color: '#06b6d4',
      desc: 'Skewed +48° casters & slippery ice — bilateral pinch-braking prevents runaway overshoots!',
      B0: [1, 0, 0, 1], B1: [1, 0, 0, 1], M_lin: scaleMat2(rot2Mat(48), 1.12), m_w: 17.5, pivot: [0.12, 0.08],
      mu_lin: 2.4, mu_w: 2.8, coopLift: false, soloDragMult: 1.0, soloMobMult: 1.0, pinchMobMult: 1.0, pinchDragMult: 1.0,
    },
    {
      id: 'asym_partner', name: 'Asymmetric / Reversed Partner B', shortName: 'Rev Partner B', color: '#ec4899',
      desc: 'Agent B motors inverted & rotated 25° + sluggish! Tests live re-learning of partner dynamics.',
      B0: [1, 0, 0, 1], B1: scaleMat2(rot2Mat(25), -0.82), M_lin: [1.0, 0, 0, 1.0], m_w: 19.0, pivot: [0.0, 0.0],
      mu_lin: 5.0, mu_w: 5.0, coopLift: true, soloDragMult: 1.65, soloMobMult: 0.58, pinchMobMult: 1.14, pinchDragMult: 0.78,
    },
  ];

  // ==================== Math Utilities ====================
  function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }

  function wrapAngle(a) {
    while (a > Math.PI) a -= 2 * Math.PI;
    while (a < -Math.PI) a += 2 * Math.PI;
    return a;
  }

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function rot2Mat(deg) {
    const r = (deg * Math.PI) / 180;
    const c = Math.cos(r), s = Math.sin(r);
    return [c, -s, s, c];
  }

  function scaleMat2(m, s) { return [m[0] * s, m[1] * s, m[2] * s, m[3] * s]; }

  function pointInBoxesLocal(boxes, lx, ly) {
    for (let i = 0; i < boxes.length; i++) {
      const b = boxes[i];
      if (lx >= b.cx - b.hx && lx <= b.cx + b.hx && ly >= b.cy - b.hy && ly <= b.cy + b.hy) return true;
    }
    return false;
  }

  function computeShapeIoU(shape, x1, y1, th1, x2, y2, th2) {
    const c1 = Math.cos(th1), s1 = Math.sin(th1);
    const c2 = Math.cos(th2), s2 = Math.sin(th2);
    const dx0 = x1 - x2, dy0 = y1 - y2;
    let hits = 0;
    const pts = shape.iouPoints;
    const boxes = shape.boxes;
    const n = pts.length;
    for (let i = 0; i < n; i++) {
      const p = pts[i];
      const wx = dx0 + c1 * p.x - s1 * p.y;
      const wy = dy0 + s1 * p.x + c1 * p.y;
      if (pointInBoxesLocal(boxes, c2 * wx + s2 * wy, -s2 * wx + c2 * wy)) hits++;
    }
    return hits / (2 * n - hits);
  }

  function computeTIoU(x1, y1, th1, x2, y2, th2) {
    return computeShapeIoU(SHAPE_DEFS.T, x1, y1, th1, x2, y2, th2);
  }

  function computeRelGoal(tx, ty, th, gx, gy, gth) {
    const ct = Math.cos(th), st = Math.sin(th);
    const dxW = gx - tx, dyW = gy - ty;
    return {
      rx: ct * dxW + st * dyW,
      ry: -st * dxW + ct * dyW,
      dth: wrapAngle(gth - th),
    };
  }

  // ==================== World & Bimanual Curriculum ====================
  function createBody(id) {
    return {
      id,
      px: id === 0 ? -0.65 : 0.65,
      py: -0.45,
      pvx: 0, pvy: 0,
      // Simulator ground-truth contact fields (NEVER exposed to agents!)
      inContact: false,
      contactFx: 0, contactFy: 0, contactTau0: 0,
      contactRx: 0, contactRy: 0,
      contactNx: 0, contactNy: 0, contactFn: 0,
      trail: [],
    };
  }

  function pushWorldEvent(world, kind, text) {
    world.events.push({ t: world.time, kind, text });
    if (world.events.length > 24) world.events.shift();
  }

  function createHandSignal() {
    return {
      active: false,
      phase: 'explore',
      isAnchor: false,
      commitScore: 0,
      hasSpot: false,
      rx: 0, ry: 0, nx: 0, ny: 0,
      ready: false,
      inContact: false,
      twistLx: 0, twistLy: 0, twistW: 0,
      goalConf: 0,
      estIoU: 0,
      stalled: false,
    };
  }

  function createWorld(seed, opts) {
    opts = opts || {};
    const rng = mulberry32(seed || 42);
    const rIdx = opts.regimeIdx != null ? opts.regimeIdx : 0;
    const shapeId = (opts.shapeId && SHAPE_DEFS[opts.shapeId]) ? opts.shapeId : 'T';
    const curriculumEnabled = !!opts.curriculumEnabled;
    const startChapter = curriculumEnabled ? (opts.startChapter || 1) : 4;
    const pinchGripPhysics = opts.pinchGripPhysics !== false;
    const sharedTouchMap = !!opts.sharedTouchMap;

    const world = {
      seed: seed || 42, rng, time: 0, regimeIdx: rIdx, regime: REGIMES[rIdx],
      shapeId, shape: SHAPE_DEFS[shapeId],
      pinchGripPhysics,
      sharedTouchMap,
      partnerBSabotage: 'none', // 'none' | 'reversed' | 'frozen' | 'sluggish'

      bodies: [createBody(0), createBody(1)],
      handBus: [createHandSignal(), createHandSignal()],
      tx: -0.25, ty: 0.0, theta: 0.4, tvx: 0, tvy: 0, omega: 0,

      greenPad: { x: 0.35, y: 0.05, th: 0.0 },
      bluePad:  { x: -0.55, y: 0.42, th: 1.4 },
      rewardPad: opts.rewardPad || 'green',
      gx: 0.35, gy: 0.05, gtheta: 0.0,

      curriculumEnabled,
      chapter: startChapter,
      chapterSolves: 0,
      chapterStartTime: 0,
      drillIdx: 0,
      drillLabel: curriculumEnabled ? 'Ch.1 Pinch Assoc' : 'Full Pinch-Carry',
      iouThresh: curriculumEnabled ? CHAPTERS[startChapter - 1].iouThresh : GOAL_IOU_THRESH,
      holdTime: curriculumEnabled ? CHAPTERS[startChapter - 1].holdTime : GOAL_HOLD_TIME,
      bucketStats: {
        lateral:  { sum: 24, cnt: 1 },
        pivot90:  { sum: 28, cnt: 1 },
        sameside: { sum: 32, cnt: 1 },
        dock:     { sum: 22, cnt: 1 },
      },
      curBucket: 'lateral',
      examMode: false,

      // Physical Coach state (external teacher — guides bumpers, never edits weights!)
      coachTimer: opts.initialCoachSec || 0,
      coachTotalTime: 0,

      // Simulator ground-truth bimanual state (NEVER read by agents!)
      pinchQuality: 0,
      pinchActive: false,
      pinchSqueeze: 0,
      pinchOccurredInTrial: false,
      pinchTimeInTrial: 0,
      agentCollision: false,
      agentCollisionForce: 0,

      iou: 0, blueIou: 0, goalHoldTimer: 0,
      goalsScored: 0, fullGoalsScored: 0, pinchSolves: 0,
      goalHistory: [], goalSpawnTime: 0,
      rewardFlash: 0,
      gustTimer: 0, gustFx: 0, gustFy: 0, gustTau: 0, gustActive: false, gustCount: 0,
      tTrail: [],

      // Emergent multi-agent telemetry (deadlocks, fighting, trips, blocking, overshoots, partner shoves!)
      metrics: {
        pinchTime: 0,
        pinchCarryDist: 0,
        deadlockTime: 0,
        deadlockCount: 0,
        inDeadlock: false,
        deadlockTimer: 0,
        fightTime: 0,
        fightCount: 0,
        inFight: false,
        fightDebounce: 0,
        tripCount: 0,
        tripDebounce: 0,
        blockingTime: 0,
        landingOvershoots: 0,
        wasInLandingZone: false,
        partnerGoalShoves: 0,
        shoveDebounce: 0,
      },
      events: [],
    };
    spawnCurriculumTrial(world, true);
    return world;
  }

  function setShape(world, shapeId) {
    if (!SHAPE_DEFS[shapeId]) return;
    world.shapeId = shapeId;
    world.shape = SHAPE_DEFS[shapeId];
    world.iou = computeShapeIoU(world.shape, world.tx, world.ty, world.theta, world.gx, world.gy, world.gtheta);
    const dPad = getDistractorPad(world);
    world.blueIou = computeShapeIoU(world.shape, world.tx, world.ty, world.theta, dPad.x, dPad.y, dPad.th);
  }

  function getActivePad(world) {
    return world.rewardPad === 'blue' ? world.bluePad : world.greenPad;
  }

  function getDistractorPad(world) {
    return world.rewardPad === 'blue' ? world.greenPad : world.bluePad;
  }

  function syncActiveGoalAliases(world) {
    const p = getActivePad(world);
    world.gx = p.x; world.gy = p.y; world.gtheta = p.th;
  }

  function scrambleDistractor(world) {
    const act = getActivePad(world);
    const dist = getDistractorPad(world);
    for (let tries = 0; tries < 20; tries++) {
      const bx = (world.rng() * 2 - 1) * (OBJ_LIM_X - 0.22);
      const by = (world.rng() * 2 - 1) * (OBJ_LIM_Y - 0.18);
      const bth = (world.rng() * 2 - 1) * Math.PI;
      dist.x = bx; dist.y = by; dist.th = bth;
      if (Math.hypot(bx - act.x, by - act.y) > 0.65 && Math.hypot(bx - world.tx, by - world.ty) > 0.55) break;
    }
  }

  function placeBodies(world, mode) {
    const ct = Math.cos(world.theta), st = Math.sin(world.theta);
    const p0 = world.bodies[0], p1 = world.bodies[1];
    if (mode === 'flank') {
      // Flanking opposite sides of the object (clean pinch setup for Ch.1!)
      const jitter = (world.rng() - 0.5) * 0.18;
      const dist = 0.42 + world.rng() * 0.08;
      const ang0 = Math.PI + jitter;
      const ang1 = 0.0 + jitter;
      const lx0 = Math.cos(ang0) * dist, ly0 = Math.sin(ang0) * dist - 0.08;
      const lx1 = Math.cos(ang1) * dist, ly1 = Math.sin(ang1) * dist - 0.08;
      p0.px = clamp(world.tx + ct * lx0 - st * ly0, -ARENA_X + 0.18, ARENA_X - 0.18);
      p0.py = clamp(world.ty + st * lx0 + ct * ly0, -ARENA_Y + 0.18, ARENA_Y - 0.18);
      p1.px = clamp(world.tx + ct * lx1 - st * ly1, -ARENA_X + 0.18, ARENA_X - 0.18);
      p1.py = clamp(world.ty + st * lx1 + ct * ly1, -ARENA_Y + 0.18, ARENA_Y - 0.18);
    } else if (mode === 'sameside') {
      // Deliberately start BOTH agents on the SAME side — forces splitting without tripping!
      const baseAng = world.rng() * Math.PI * 2;
      const a0 = baseAng - 0.32, a1 = baseAng + 0.32;
      p0.px = clamp(world.tx + Math.cos(a0) * 0.64, -ARENA_X + 0.18, ARENA_X - 0.18);
      p0.py = clamp(world.ty + Math.sin(a0) * 0.64, -ARENA_Y + 0.18, ARENA_Y - 0.18);
      p1.px = clamp(world.tx + Math.cos(a1) * 0.64, -ARENA_X + 0.18, ARENA_X - 0.18);
      p1.py = clamp(world.ty + Math.sin(a1) * 0.64, -ARENA_Y + 0.18, ARENA_Y - 0.18);
    } else {
      // General spread around the object (at least 0.45 m apart so they don't spawn overlapping)
      const a0 = world.rng() * Math.PI * 2;
      const a1 = wrapAngle(a0 + (0.65 + world.rng() * 1.9) * (world.rng() < 0.5 ? 1 : -1));
      p0.px = clamp(world.tx + Math.cos(a0) * 0.64, -ARENA_X + 0.18, ARENA_X - 0.18);
      p0.py = clamp(world.ty + Math.sin(a0) * 0.64, -ARENA_Y + 0.18, ARENA_Y - 0.18);
      p1.px = clamp(world.tx + Math.cos(a1) * 0.64, -ARENA_X + 0.18, ARENA_X - 0.18);
      p1.py = clamp(world.ty + Math.sin(a1) * 0.64, -ARENA_Y + 0.18, ARENA_Y - 0.18);
    }
    // Enforce separation
    const dx = p1.px - p0.px, dy = p1.py - p0.py, d = Math.hypot(dx, dy);
    if (d < 0.34) {
      const nx = d > 1e-4 ? dx / d : 1, ny = d > 1e-4 ? dy / d : 0;
      p0.px = clamp(p0.px - nx * 0.18, -ARENA_X + 0.18, ARENA_X - 0.18);
      p0.py = clamp(p0.py - ny * 0.18, -ARENA_Y + 0.18, ARENA_Y - 0.18);
      p1.px = clamp(p1.px + nx * 0.18, -ARENA_X + 0.18, ARENA_X - 0.18);
      p1.py = clamp(p1.py + ny * 0.18, -ARENA_Y + 0.18, ARENA_Y - 0.18);
    }
    p0.pvx = 0; p0.pvy = 0; p0.trail = [];
    p1.pvx = 0; p1.pvy = 0; p1.trail = [];
  }

  function classifyPoseBucket(tx, ty, th, gx, gy, gth, sameSide) {
    if (sameSide) return 'sameside';
    const d = Math.hypot(gx - tx, gy - ty);
    const ang = Math.abs(wrapAngle(gth - th));
    if (d < 0.34 && ang < 0.45) return 'dock';
    if (ang >= 0.85) return 'pivot90';
    return 'lateral';
  }

  function spawnFullRandomGoal(world, resetT, bodyMode) {
    if (resetT) {
      world.tx = (world.rng() * 2 - 1) * 0.42;
      world.ty = (world.rng() * 2 - 1) * 0.28;
      world.theta = (world.rng() * 2 - 1) * Math.PI;
      world.tvx = 0; world.tvy = 0; world.omega = 0;
      placeBodies(world, bodyMode || 'spread');
    }
    const act = getActivePad(world);
    let bestGx = 0.25, bestGy = 0.0, bestGth = 0.0;
    for (let tries = 0; tries < 25; tries++) {
      const gx = (world.rng() * 2 - 1) * (OBJ_LIM_X - 0.24);
      const gy = (world.rng() * 2 - 1) * (OBJ_LIM_Y - 0.20);
      const gth = (world.rng() * 2 - 1) * Math.PI;
      const dist = Math.hypot(gx - world.tx, gy - world.ty);
      const dth = Math.abs(wrapAngle(gth - world.theta));
      bestGx = gx; bestGy = gy; bestGth = gth;
      if (dist > 0.40 && dist < 1.30 && dth > 0.55) break;
    }
    act.x = bestGx; act.y = bestGy; act.th = bestGth;
    syncActiveGoalAliases(world);
    scrambleDistractor(world);
    world.curBucket = classifyPoseBucket(world.tx, world.ty, world.theta, act.x, act.y, act.th, bodyMode === 'sameside');
    world.goalHoldTimer = 0;
    world.goalSpawnTime = world.time;
    world.pinchOccurredInTrial = false;
    world.pinchTimeInTrial = 0;
    world.metrics.wasInLandingZone = false;
    world.metrics.deadlockTimer = 0;
    world.metrics.inDeadlock = false;
    world.iou = computeShapeIoU(world.shape, world.tx, world.ty, world.theta, world.gx, world.gy, world.gtheta);
    const dPad = getDistractorPad(world);
    world.blueIou = computeShapeIoU(world.shape, world.tx, world.ty, world.theta, dPad.x, dPad.y, dPad.th);
  }

  function placeDrillPose(world, distRange, angRange, bodyMode) {
    const act = getActivePad(world);
    const d = distRange[0] + world.rng() * (distRange[1] - distRange[0]);
    const dir = world.rng() * Math.PI * 2;
    const sign = world.rng() < 0.5 ? -1 : 1;
    const dth = sign * (angRange[0] + world.rng() * (angRange[1] - angRange[0]));

    world.tx = clamp((world.rng() * 2 - 1) * 0.42, -OBJ_LIM_X + 0.25, OBJ_LIM_X - 0.25);
    world.ty = clamp((world.rng() * 2 - 1) * 0.26, -OBJ_LIM_Y + 0.22, OBJ_LIM_Y - 0.22);
    world.theta = (world.rng() * 2 - 1) * Math.PI;
    world.tvx = 0; world.tvy = 0; world.omega = 0;

    act.x = clamp(world.tx + Math.cos(dir) * d, -OBJ_LIM_X + 0.24, OBJ_LIM_X - 0.24);
    act.y = clamp(world.ty + Math.sin(dir) * d, -OBJ_LIM_Y + 0.20, OBJ_LIM_Y - 0.20);
    act.th = wrapAngle(world.theta + dth);

    placeBodies(world, bodyMode || 'spread');
    syncActiveGoalAliases(world);
    scrambleDistractor(world);
    world.curBucket = classifyPoseBucket(world.tx, world.ty, world.theta, act.x, act.y, act.th, bodyMode === 'sameside');
    world.goalHoldTimer = 0;
    world.goalSpawnTime = world.time;
    world.pinchOccurredInTrial = false;
    world.pinchTimeInTrial = 0;
    world.metrics.wasInLandingZone = false;
    world.metrics.deadlockTimer = 0;
    world.metrics.inDeadlock = false;
    world.iou = computeShapeIoU(world.shape, world.tx, world.ty, world.theta, world.gx, world.gy, world.gtheta);
    const dPad = getDistractorPad(world);
    world.blueIou = computeShapeIoU(world.shape, world.tx, world.ty, world.theta, dPad.x, dPad.y, dPad.th);
    world.tTrail = [];
  }

  function spawnCurriculumTrial(world, isInitial) {
    if (!world.curriculumEnabled || world.examMode) {
      world.iouThresh = GOAL_IOU_THRESH;
      world.holdTime = GOAL_HOLD_TIME;
      world.drillLabel = world.examMode ? 'FINAL EXAM (Bimanual Push-T)' : 'Unstructured Bimanual Push-T';
      spawnFullRandomGoal(world, isInitial, 'spread');
      return;
    }

    const ch = world.chapter;
    const chDef = CHAPTERS[ch - 1];
    world.drillIdx++;

    if (ch === 1) {
      world.iouThresh = chDef.iouThresh;
      world.holdTime = chDef.holdTime;
      world.drillLabel = 'Ch.1 Drill: Flanking Pinch & Goal Assoc (' + (world.chapterSolves + 1) + '/' + chDef.reqSolves + ')';
      placeDrillPose(world, [0.13, 0.24], [0.02, 0.28], 'flank');
    } else if (ch === 2) {
      world.iouThresh = chDef.iouThresh;
      world.holdTime = chDef.holdTime;
      const mode = world.drillIdx % 4;
      if (mode === 1) {
        world.drillLabel = 'Ch.2 Drill: Lateral Pinch-Carry (wide pad)';
        placeDrillPose(world, [0.35, 0.65], [0.05, 0.30], 'flank');
      } else if (mode === 2) {
        world.drillLabel = 'Ch.2 Drill: 90° Torque-Couple Rotation';
        placeDrillPose(world, [0.24, 0.52], [0.95, 1.65], 'flank');
      } else if (mode === 3) {
        world.drillLabel = 'Ch.2 Drill: 180° Cooperative Flip';
        placeDrillPose(world, [0.28, 0.60], [2.05, 3.00], 'spread');
      } else {
        world.drillLabel = 'Ch.2 Drill: Cross-Table Carry';
        placeDrillPose(world, [0.62, 1.00], [0.30, 1.05], 'spread');
      }
    } else if (ch === 3) {
      const prog = clamp(world.chapterSolves / Math.max(1, chDef.reqSolves - 1), 0, 1);
      world.iouThresh = 0.56 + prog * (0.78 - 0.56);
      world.holdTime = 0.16 + prog * (0.22 - 0.16);
      const pct = Math.round(world.iouThresh * 100);
      const mode = world.drillIdx % 3;
      if (mode === 1) {
        world.drillLabel = 'Ch.3 Drill: Compliant Pinch Dock (' + pct + '% IoU)';
        placeDrillPose(world, [0.18, 0.36], [0.04, 0.22], 'flank');
      } else if (mode === 2) {
        world.drillLabel = 'Ch.3 Drill: Tilt & Catch (' + pct + '% IoU)';
        placeDrillPose(world, [0.18, 0.36], [0.38, 0.88], 'spread');
      } else {
        world.drillLabel = 'Ch.3 Drill: Approach & Stick Landing (' + pct + '% IoU)';
        placeDrillPose(world, [0.42, 0.76], [0.45, 1.40], 'spread');
      }
    } else if (ch === 4) {
      world.iouThresh = GOAL_IOU_THRESH;
      world.holdTime = GOAL_HOLD_TIME;
      if (world.drillIdx % 3 === 0) {
        let worstKey = 'sameside', worstAvg = -1;
        const keys = Object.keys(world.bucketStats);
        for (let i = 0; i < keys.length; i++) {
          const st = world.bucketStats[keys[i]];
          const a = st.sum / st.cnt;
          if (a > worstAvg) { worstAvg = a; worstKey = keys[i]; }
        }
        if (worstKey === 'sameside') {
          world.drillLabel = 'Ch.4 Adaptive Drill: Same-Side Split & Pinch';
          placeDrillPose(world, [0.45, 0.85], [0.30, 1.45], 'sameside');
        } else if (worstKey === 'pivot90') {
          world.drillLabel = 'Ch.4 Adaptive Drill: Torque-Couple Pivot';
          placeDrillPose(world, [0.35, 0.68], [1.00, 1.85], 'spread');
        } else if (worstKey === 'dock') {
          world.drillLabel = 'Ch.4 Adaptive Drill: Precision Landing';
          placeDrillPose(world, [0.18, 0.34], [0.05, 0.32], 'flank');
        } else {
          world.drillLabel = 'Ch.4 Adaptive Drill: Long Cooperative Carry';
          placeDrillPose(world, [0.65, 1.05], [0.20, 0.80], 'spread');
        }
      } else {
        world.drillLabel = 'Ch.4 Full Pinch-Carry Mastery (78% IoU)';
        spawnFullRandomGoal(world, isInitial, world.drillIdx % 4 === 1 ? 'sameside' : 'spread');
      }
    } else {
      world.iouThresh = GOAL_IOU_THRESH;
      world.holdTime = GOAL_HOLD_TIME;
      const rotRegimes = [0, 2, 3, 4, 5];
      const nextReg = rotRegimes[Math.floor(world.chapterSolves / 2) % rotRegimes.length];
      if (world.regimeIdx !== nextReg) setRegime(world, nextReg);
      world.drillLabel = 'Ch.5 Exam (' + world.regime.shortName + ')';
      spawnFullRandomGoal(world, isInitial, 'spread');
    }
  }

  function setChapter(world, chNum) {
    world.chapter = clamp(chNum, 1, 5);
    world.chapterSolves = 0;
    world.chapterStartTime = world.time;
    world.curriculumEnabled = true;
    world.examMode = false;
    if (world.chapter < 5 && world.regimeIdx === 5) setRegime(world, 0);
    spawnCurriculumTrial(world, true);
  }

  function setRegime(world, regimeIdx) {
    world.regimeIdx = regimeIdx;
    world.regime = REGIMES[regimeIdx];
    pushWorldEvent(world, 'shift', 'Physics → ' + world.regime.shortName);
  }

  function setPartnerBSabotage(world, mode) {
    world.partnerBSabotage = mode || 'none';
    pushWorldEvent(world, 'shift', 'Partner B mode → ' + world.partnerBSabotage.toUpperCase());
  }

  function startCoaching(world, seconds) {
    world.coachTimer = Math.max(world.coachTimer, seconds || 15.0);
    pushWorldEvent(world, 'coach', 'Physical Pinch-Carry Coach active (' + Math.round(world.coachTimer) + 's)');
  }

  function flipRewardPad(world) {
    world.rewardPad = world.rewardPad === 'green' ? 'blue' : 'green';
    syncActiveGoalAliases(world);
    world.goalHoldTimer = 0;
    world.iou = computeShapeIoU(world.shape, world.tx, world.ty, world.theta, world.gx, world.gy, world.gtheta);
    pushWorldEvent(world, 'shift', 'Active pad flipped → ' + world.rewardPad.toUpperCase());
  }

  function triggerGust(world) {
    const ang = world.rng() * Math.PI * 2;
    const mag = 5.5 + world.rng() * 3.0;
    world.gustFx = Math.cos(ang) * mag;
    world.gustFy = Math.sin(ang) * mag;
    world.gustTau = (world.rng() * 2 - 1) * 14.0;
    world.gustTimer = 0.35;
    world.gustActive = true;
    world.gustCount++;
    pushWorldEvent(world, 'shift', 'Wind gust #' + world.gustCount);
  }

  // ==================== External Physical Bimanual Coach (Simulator-side) ====================
  // Physically guides the two bumpers onto opposing sides of the object, establishes a pinch,
  // and carries/rotates the object smoothly onto the active goal pad — NEVER edits agent weights!
  function computeCoachActions(world) {
    const pairs = world.shape.coachPinchPairs || SHAPE_DEFS.T.coachPinchPairs;
    const pair = pairs[0]; // Long stem / spine pinch pair — huge 39cm contact span!
    const ct = Math.cos(world.theta), st = Math.sin(world.theta);

    const aWx = world.tx + ct * pair.a.rx - st * pair.a.ry;
    const aWy = world.ty + st * pair.a.rx + ct * pair.a.ry;
    const bWx = world.tx + ct * pair.b.rx - st * pair.b.ry;
    const bWy = world.ty + st * pair.b.rx + ct * pair.b.ry;
    const p0 = world.bodies[0], p1 = world.bodies[1];
    const dKeep = Math.hypot(p0.px - aWx, p0.py - aWy) + Math.hypot(p1.px - bWx, p1.py - bWy);
    const dSwap = Math.hypot(p0.px - bWx, p0.py - bWy) + Math.hypot(p1.px - aWx, p1.py - aWy);
    const targets = dKeep <= dSwap ? [pair.a, pair.b] : [pair.b, pair.a];

    const dxG = world.gx - world.tx, dyG = world.gy - world.ty;
    const dG = Math.hypot(dxG, dyG);
    const dTh = wrapAngle(world.gtheta - world.theta);
    const vCarrySpd = clamp(dG * 2.8, 0, 0.85);
    const vCarryWx = dG > 0.008 ? (dxG / dG) * vCarrySpd : 0;
    const vCarryWy = dG > 0.008 ? (dyG / dG) * vCarrySpd : 0;
    const wCarry = clamp(dTh * 3.8, -2.4, 2.4);

    const ready = [0, 1].map((k) => {
      const t = targets[k], b = world.bodies[k];
      const plx = ct * (b.px - world.tx) + st * (b.py - world.ty);
      const ply = -st * (b.px - world.tx) + ct * (b.py - world.ty);
      const dNorm = (plx - t.rx) * t.nx + (ply - t.ry) * t.ny;
      const tangX = -t.ny, tangY = t.nx;
      const dTang = Math.abs((plx - t.rx) * tangX + (ply - t.ry) * tangY);
      return dNorm > R_PUSH - 0.065 && dNorm < R_PUSH + 0.18 && dTang < 0.24;
    });
    const bothReady = ready[0] && ready[1];

    const acts = [];
    for (let k = 0; k < 2; k++) {
      const t = targets[k], b = world.bodies[k];
      const plx = ct * (b.px - world.tx) + st * (b.py - world.ty);
      const ply = -st * (b.px - world.tx) + ct * (b.py - world.ty);
      const tangX = -t.ny, tangY = t.nx;

      let vDesLx = 0, vDesLy = 0;
      let useLocalVel = false;
      let glx = 0, gly = 0, maxSpd = 1.65;
      if (ready[k]) {
        const rWx = ct * t.rx - st * t.ry, rWy = st * t.rx + ct * t.ry;
        if (bothReady) {
          useLocalVel = true;
          const pDesWx = vCarryWx - wCarry * rWy;
          const pDesWy = vCarryWy + wCarry * rWx;
          const pDesLx = ct * pDesWx + st * pDesWy;
          const pDesLy = -st * pDesWx + ct * pDesWy;
          const vNormDes = pDesLx * t.nx + pDesLy * t.ny;
          const vTangDes = pDesLx * tangX + pDesLy * tangY;

          // Hybrid Normal-Squeeze / Friction-Cone Tangential Pinch Control!
          const pen = clamp(0.036 - vNormDes * 0.030, 0.018, 0.048);
          const dNorm = (plx - t.rx) * t.nx + (ply - t.ry) * t.ny;
          const dTangSigned = (plx - t.rx) * tangX + (ply - t.ry) * tangY;
          const eNorm = (R_PUSH - pen) - dNorm;
          const surfVx = (ct * world.tvx + st * world.tvy) - world.omega * t.ry;
          const surfVy = (-st * world.tvx + ct * world.tvy) + world.omega * t.rx;
          const surfVN = surfVx * t.nx + surfVy * t.ny;
          const surfVT = surfVx * tangX + surfVy * tangY;
          const vN = surfVN + clamp(eNorm * 12.0, -0.9, 0.9) + clamp(vNormDes * 0.50, -0.40, 0.40);
          // Stay right at Coulomb friction-cone peak (+/-0.26 m/s slip) -> 100% max grip, zero slide-off!
          const slipCmd = clamp(vTangDes * 0.85, -0.26, 0.26);
          const recCmd = Math.abs(dTangSigned) > 0.12 ? clamp(-dTangSigned * 1.2, -0.18, 0.18) : 0;
          const vT = clamp(surfVT + slipCmd + recCmd, -1.2, 1.2);
          vDesLx = t.nx * vN + tangX * vT;
          vDesLy = t.ny * vN + tangY * vT;
        } else {
          glx = t.rx + t.nx * (R_PUSH + 0.015);
          gly = t.ry + t.ny * (R_PUSH + 0.015);
          maxSpd = 1.40;
        }
      } else {
        const standX = t.rx + t.nx * (R_PUSH + 0.12);
        const standY = t.ry + t.ny * (R_PUSH + 0.12);
        const curAng = Math.atan2(ply, plx);
        const tgtAng = Math.atan2(standY, standX);
        const angDiff = Math.abs(wrapAngle(tgtAng - curAng));
        if (angDiff < 0.48) {
          glx = standX; gly = standY;
        } else {
          const stepAng = curAng + clamp(wrapAngle(tgtAng - curAng), -0.65, 0.65);
          glx = Math.cos(stepAng) * 0.58;
          gly = Math.sin(stepAng) * 0.58;
        }
        maxSpd = 1.90;
      }

      let vDesX, vDesY;
      if (useLocalVel) {
        vDesX = ct * vDesLx - st * vDesLy;
        vDesY = st * vDesLx + ct * vDesLy;
      } else {
        const gwx = world.tx + ct * glx - st * gly;
        const gwy = world.ty + st * glx + ct * gly;
        const ex = gwx - b.px, ey = gwy - b.py, ed = Math.hypot(ex, ey);
        const desSpd = Math.min(maxSpd, ed * 11.0);
        const rWx = ct * t.rx - st * t.ry, rWy = st * t.rx + ct * t.ry;
        const surfX = ready[k] ? (world.tvx - world.omega * rWy) : 0;
        const surfY = ready[k] ? (world.tvy + world.omega * rWx) : 0;
        vDesX = (ed > 1e-4 ? (ex / ed) * desSpd : 0) + surfX;
        vDesY = (ed > 1e-4 ? (ey / ed) * desSpd : 0) + surfY;
      }
      const axDes = (vDesX - b.pvx) * 12.0 + MU_PUSH * b.pvx;
      const ayDes = (vDesY - b.pvy) * 12.0 + MU_PUSH * b.pvy;

      const B = getBodyMotorMatrix(world, k);
      const det = B[0] * B[3] - B[1] * B[2];
      let ux = axDes, uy = ayDes;
      if (Math.abs(det) > 0.05) {
        ux = (B[3] * axDes - B[1] * ayDes) / det;
        uy = (-B[2] * axDes + B[0] * ayDes) / det;
      }
      const uMag = Math.hypot(ux, uy);
      if (uMag > U_MAX) { ux = (ux / uMag) * U_MAX; uy = (uy / uMag) * U_MAX; }
      acts.push({ ux, uy });
    }
    return acts;
  }

  function getBodyMotorMatrix(world, idx) {
    const reg = world.regime;
    if (idx === 0) return reg.B0;
    if (world.partnerBSabotage === 'reversed') return scaleMat2(rot2Mat(25), -0.90);
    if (world.partnerBSabotage === 'sluggish') return [0.42, 0, 0, 0.42];
    if (world.partnerBSabotage === 'frozen')   return [0.02, 0, 0, 0.02];
    return reg.B1;
  }

  // ==================== World Physics Step (2 Agents + Object + Pinch + Collisions) ====================
  function closestPointBox(px, py, box) {
    const dx = px - box.cx, dy = py - box.cy;
    const cx = clamp(dx, -box.hx, box.hx), cy = clamp(dy, -box.hy, box.hy);
    const qx = box.cx + cx, qy = box.cy + cy;
    const ox = px - qx, oy = py - qy;
    const distSq = ox * ox + oy * oy;
    if (distSq > 1e-12) {
      const dist = Math.sqrt(distSq);
      return { qx, qy, nx: ox / dist, ny: oy / dist, dist, inside: false };
    }
    const penX = box.hx - Math.abs(dx), penY = box.hy - Math.abs(dy);
    if (penX < penY) {
      const s = dx >= 0 ? 1 : -1;
      return { qx: box.cx + s * box.hx, qy: py, nx: s, ny: 0, dist: -penX, inside: true };
    }
    const s = dy >= 0 ? 1 : -1;
    return { qx: px, qy: box.cy + s * box.hy, nx: 0, ny: s, dist: -penY, inside: true };
  }

  function stepWorld(world, act0, act1, dt) {
    dt = dt || DT;
    const reg = world.regime;
    const rawActs = [act0 || { ux: 0, uy: 0 }, act1 || { ux: 0, uy: 0 }];
    const cmds = [null, null];
    for (let k = 0; k < 2; k++) {
      const uMag = Math.hypot(rawActs[k].ux, rawActs[k].uy);
      const sc = uMag > U_MAX ? U_MAX / uMag : 1.0;
      cmds[k] = { ux: rawActs[k].ux * sc, uy: rawActs[k].uy * sc };
    }

    const prevBodies = world.bodies.map(b => ({ px: b.px, py: b.py, pvx: b.pvx, pvy: b.pvy }));
    const prevTx = world.tx, prevTy = world.ty;
    const prevTvx = world.tvx, prevTvy = world.tvy, prevOmega = world.omega, prevTheta = world.theta;
    const prevGreen = { x: world.greenPad.x, y: world.greenPad.y, th: world.greenPad.th };
    const prevBlue  = { x: world.bluePad.x,  y: world.bluePad.y,  th: world.bluePad.th };
    const prevGx = world.gx, prevGy = world.gy, prevGth = world.gtheta;

    if (world.rewardFlash > 0) world.rewardFlash = Math.max(0, world.rewardFlash - dt * 1.8);
    if (world.coachTimer > 0) {
      world.coachTimer = Math.max(0, world.coachTimer - dt);
      world.coachTotalTime += dt;
    }

    let gfx = 0, gfy = 0, gtau = 0;
    if (world.gustTimer > 0) {
      world.gustTimer = Math.max(0, world.gustTimer - dt);
      world.gustActive = world.gustTimer > 0;
      gfx = world.gustFx; gfy = world.gustFy; gtau = world.gustTau;
    } else { world.gustActive = false; }

    const ct = Math.cos(world.theta), st = Math.sin(world.theta);
    const tvLx = ct * world.tvx + st * world.tvy;
    const tvLy = -st * world.tvx + ct * world.tvy;
    const boxes = world.shape.boxes;

    // 1. Per-agent contact forces with object
    const contacts = [];
    for (let k = 0; k < 2; k++) {
      const b = world.bodies[k];
      const dxw = b.px - world.tx, dyw = b.py - world.ty;
      const plx = ct * dxw + st * dyw, ply = -st * dxw + ct * dyw;
      const pvLx = ct * b.pvx + st * b.pvy, pvLy = -st * b.pvx + ct * b.pvy;

      let fxLoc = 0, fyLoc = 0, tau0 = 0, totalFn = 0;
      let avgRx = 0, avgRy = 0, avgNx = 0, avgNy = 0;
      let inContact = false, maxPen = 0, pushOutLx = 0, pushOutLy = 0;
      let bestSurfVx = tvLx, bestSurfVy = tvLy;

      for (let bi = 0; bi < boxes.length; bi++) {
        const c = closestPointBox(plx, ply, boxes[bi]);
        const pen = R_PUSH - c.dist;
        if (pen > 0) {
          inContact = true;
          const surfVx = tvLx - world.omega * c.qy, surfVy = tvLy + world.omega * c.qx;
          const rvx = pvLx - surfVx, rvy = pvLy - surfVy;
          const vApp = -(rvx * c.nx + rvy * c.ny);
          const fn = Math.max(0, K_CONTACT * pen + C_CONTACT * Math.max(-0.5, vApp));
          const txDir = -c.ny, tyDir = c.nx;
          const ft = clamp((rvx * txDir + rvy * tyDir) * K_TANG, -MU_SLIDE * fn, MU_SLIDE * fn);
          const fx = -c.nx * fn + txDir * ft, fy = -c.ny * fn + tyDir * ft;
          const t0 = c.qx * fy - c.qy * fx;

          fxLoc += fx; fyLoc += fy; tau0 += t0;
          avgRx += c.qx * fn; avgRy += c.qy * fn;
          avgNx += c.nx * fn; avgNy += c.ny * fn;
          totalFn += fn;
          if (pen > maxPen) {
            maxPen = pen;
            pushOutLx = c.nx * Math.max(0, pen - 0.048);
            pushOutLy = c.ny * Math.max(0, pen - 0.048);
            bestSurfVx = surfVx; bestSurfVy = surfVy;
          }
        }
      }
      if (totalFn > 1e-6) {
        avgRx /= totalFn; avgRy /= totalFn;
        const nl = Math.hypot(avgNx, avgNy) || 1;
        avgNx /= nl; avgNy /= nl;
      }
      const fNorm = Math.hypot(fxLoc, fyLoc);
      if (fNorm > 20.0) {
        const sc = 20.0 / fNorm;
        fxLoc *= sc; fyLoc *= sc; tau0 *= sc;
      }
      contacts.push({
        plx, ply, pvLx, pvLy, fxLoc, fyLoc, tau0, totalFn,
        avgRx, avgRy, avgNx, avgNy, inContact, maxPen, pushOutLx, pushOutLy,
        bestSurfVx, bestSurfVy,
      });
    }

    // 2. Evaluate Physical Pinch (Opposing Normal Force-Closure Grasp!)
    let pinchQuality = 0, pinchSqueeze = 0;
    if (contacts[0].inContact && contacts[1].inContact && contacts[0].totalFn > 0.35 && contacts[1].totalFn > 0.35) {
      const oppose = -(contacts[0].avgNx * contacts[1].avgNx + contacts[0].avgNy * contacts[1].avgNy);
      const sep = Math.hypot(contacts[0].avgRx - contacts[1].avgRx, contacts[0].avgRy - contacts[1].avgRy);
      if (oppose > 0.25 && sep > 0.11) {
        pinchSqueeze = Math.min(contacts[0].totalFn, contacts[1].totalFn);
        pinchQuality = clamp((oppose - 0.25) / 0.55, 0, 1) * clamp(pinchSqueeze / 1.5, 0, 1);
      }
    }
    world.pinchQuality = pinchQuality;
    world.pinchSqueeze = pinchSqueeze;
    world.pinchActive = pinchQuality >= 0.35;

    // 3. Soft-Finger Elastic-Rubber Pinch Coupling (tangential friction + pad torsional grip!)
    let softPinchTau = 0;
    if (world.pinchGripPhysics && pinchQuality > 0.05) {
      for (let k = 0; k < 2; k++) {
        const c = contacts[k];
        const txDir = -c.avgNy, tyDir = c.avgNx;
        const surfVx = tvLx - world.omega * c.avgRy;
        const surfVy = tvLy + world.omega * c.avgRx;
        const rvt = (c.pvLx - surfVx) * txDir + (c.pvLy - surfVy) * tyDir;
        const ftExtra = clamp(rvt * 18.0 * pinchQuality, -0.68 * pinchSqueeze, 0.68 * pinchSqueeze);
        const efx = txDir * ftExtra, efy = tyDir * ftExtra;
        c.fxLoc += efx;
        c.fyLoc += efy;
        c.tau0 += c.avgRx * efy - c.avgRy * efx;
      }
      // Soft-finger contact pad torsional friction: couples T rotation to the two-finger grip axis!
      const p0 = world.bodies[0], p1 = world.bodies[1];
      const gdx = p1.px - p0.px, gdy = p1.py - p0.py;
      const gd2 = gdx * gdx + gdy * gdy;
      if (gd2 > 0.025) {
        const omegaGrip = (gdx * (p1.pvy - p0.pvy) - gdy * (p1.pvx - p0.pvx)) / gd2;
        const maxSoftTau = 0.28 * pinchSqueeze * pinchQuality;
        softPinchTau = clamp((omegaGrip - world.omega) * 1.8 * pinchQuality, -maxSoftTau, maxSoftTau);
      }
    }

    const totalFxLoc = contacts[0].fxLoc + contacts[1].fxLoc;
    const totalFyLoc = contacts[0].fyLoc + contacts[1].fyLoc;
    const totalTau0  = contacts[0].tau0  + contacts[1].tau0 + softPinchTau;

    // 4. Integrate Rigid-Body Object (with Cooperative Micro-Lift when pinched in coopLift regimes!)
    const useLift = world.pinchGripPhysics && reg.coopLift;
    const liftT = useLift ? pinchQuality : 0;
    const mobMult  = useLift ? (reg.soloMobMult  + liftT * (reg.pinchMobMult  - reg.soloMobMult))  : 1.0;
    const dragMult = useLift ? (reg.soloDragMult + liftT * (reg.pinchDragMult - reg.soloDragMult)) : 1.0;

    const cx = reg.pivot[0], cy = reg.pivot[1];
    const rcxW = ct * cx - st * cy, rcyW = st * cx + ct * cy;
    let xcw = world.tx + rcxW, ycw = world.ty + rcyW;
    let vcwX = world.tvx - world.omega * rcyW, vcwY = world.tvy + world.omega * rcxW;

    const tauEff = totalTau0 - cx * totalFyLoc + cy * totalFxLoc;
    const M = reg.M_lin;
    const aPivotLocX = (M[0] * totalFxLoc + M[1] * totalFyLoc) * mobMult;
    const aPivotLocY = (M[2] * totalFxLoc + M[3] * totalFyLoc) * mobMult;
    const effMuLin = reg.mu_lin * dragMult;
    const effMuW   = reg.mu_w   * dragMult;
    const aPivotWx = ct * aPivotLocX - st * aPivotLocY - effMuLin * vcwX + gfx;
    const aPivotWy = st * aPivotLocX + ct * aPivotLocY - effMuLin * vcwY + gfy;
    const alpha = reg.m_w * mobMult * tauEff - effMuW * world.omega + gtau;

    vcwX += aPivotWx * dt; vcwY += aPivotWy * dt;
    world.omega = clamp(world.omega + alpha * dt, -8.0, 8.0);
    xcw += vcwX * dt; ycw += vcwY * dt;
    world.theta = wrapAngle(world.theta + world.omega * dt);

    const ct2 = Math.cos(world.theta), st2 = Math.sin(world.theta);
    const rcxW2 = ct2 * cx - st2 * cy, rcyW2 = st2 * cx + ct2 * cy;
    world.tx = xcw - rcxW2; world.ty = ycw - rcyW2;
    world.tvx = vcwX + world.omega * rcyW2; world.tvy = vcwY - world.omega * rcxW2;

    let hitWall = false;
    if (world.tx < -OBJ_LIM_X) { world.tx = -OBJ_LIM_X; if (world.tvx < 0) world.tvx *= -0.15; hitWall = true; }
    if (world.tx >  OBJ_LIM_X) { world.tx =  OBJ_LIM_X; if (world.tvx > 0) world.tvx *= -0.15; hitWall = true; }
    if (world.ty < -OBJ_LIM_Y) { world.ty = -OBJ_LIM_Y; if (world.tvy < 0) world.tvy *= -0.15; hitWall = true; }
    if (world.ty >  OBJ_LIM_Y) { world.ty =  OBJ_LIM_Y; if (world.tvy > 0) world.tvy *= -0.15; hitWall = true; }

    // 5. Agent-Agent Physical Collision (P0 <-> P1)
    const b0 = world.bodies[0], b1 = world.bodies[1];
    const adx = b1.px - b0.px, ady = b1.py - b0.py;
    const adist = Math.hypot(adx, ady);
    const minSep = 2 * R_PUSH;
    let aaFx0 = 0, aaFy0 = 0, aaFx1 = 0, aaFy1 = 0;
    world.agentCollision = false;
    world.agentCollisionForce = 0;
    if (adist < minSep) {
      world.agentCollision = true;
      const nx = adist > 1e-5 ? adx / adist : 1.0;
      const ny = adist > 1e-5 ? ady / adist : 0.0;
      const pen = minSep - adist;
      const vRelN = (b1.pvx - b0.pvx) * nx + (b1.pvy - b0.pvy) * ny;
      const fAA = Math.max(0, K_AGENT_AGENT * pen - C_AGENT_AGENT * Math.min(0.6, vRelN));
      const fClamped = Math.min(26.0, fAA);
      world.agentCollisionForce = fClamped;
      aaFx0 = -nx * fClamped; aaFy0 = -ny * fClamped;
      aaFx1 =  nx * fClamped; aaFy1 =  ny * fClamped;
      if (pen > 0.025) {
        const corr = (pen - 0.025) * 0.45;
        b0.px -= nx * corr; b0.py -= ny * corr;
        b1.px += nx * corr; b1.py += ny * corr;
      }
    }

    // 6. Integrate Both Agents
    const pusherWalls = [false, false];
    const pLimX = ARENA_X - R_PUSH, pLimY = ARENA_Y - R_PUSH;
    for (let k = 0; k < 2; k++) {
      const b = world.bodies[k], c = contacts[k];
      const B = getBodyMotorMatrix(world, k);
      const ux = cmds[k].ux, uy = cmds[k].uy;
      const paxFree = B[0] * ux + B[1] * uy - MU_PUSH * b.pvx;
      const payFree = B[2] * ux + B[3] * uy - MU_PUSH * b.pvy;
      const reactWx = -(ct * c.fxLoc - st * c.fyLoc) * 0.28;
      const reactWy = -(st * c.fxLoc + ct * c.fyLoc) * 0.28;
      const aaFx = k === 0 ? aaFx0 : aaFx1;
      const aaFy = k === 0 ? aaFy0 : aaFy1;

      b.pvx += (paxFree + reactWx + aaFx * 0.45) * dt;
      b.pvy += (payFree + reactWy + aaFy * 0.45) * dt;
      b.px += b.pvx * dt;
      b.py += b.pvy * dt;

      if (c.maxPen > 0.048) {
        b.px += (ct * c.pushOutLx - st * c.pushOutLy) * 0.7;
        b.py += (st * c.pushOutLx + ct * c.pushOutLy) * 0.7;
      }

      if (b.px < -pLimX) { b.px = -pLimX; b.pvx = Math.max(0, b.pvx); pusherWalls[k] = true; }
      if (b.px >  pLimX) { b.px =  pLimX; b.pvx = Math.min(0, b.pvx); pusherWalls[k] = true; }
      if (b.py < -pLimY) { b.py = -pLimY; b.pvy = Math.max(0, b.pvy); pusherWalls[k] = true; }
      if (b.py >  pLimY) { b.py =  pLimY; b.pvy = Math.min(0, b.pvy); pusherWalls[k] = true; }

      b.inContact = c.inContact;
      b.contactFx = c.fxLoc; b.contactFy = c.fyLoc; b.contactTau0 = c.tau0;
      b.contactRx = c.avgRx; b.contactRy = c.avgRy;
      b.contactNx = c.avgNx; b.contactNy = c.avgNy; b.contactFn = c.totalFn;
    }

    world.time += dt;

    // 7. Compute Observable Kinematics for Each Agent (zero oracle!)
    const obsTaWx = (world.tvx - prevTvx) / dt;
    const obsTaWy = (world.tvy - prevTvy) / dt;
    const obsTaLocX = ct * obsTaWx + st * obsTaWy;
    const obsTaLocY = -st * obsTaWx + ct * obsTaWy;
    const obsAlpha = (world.omega - prevOmega) / dt;

    syncActiveGoalAliases(world);
    world.iou = computeShapeIoU(world.shape, world.tx, world.ty, world.theta, world.gx, world.gy, world.gtheta);
    const dPad = getDistractorPad(world);
    world.blueIou = computeShapeIoU(world.shape, world.tx, world.ty, world.theta, dPad.x, dPad.y, dPad.th);

    // 8. Emergent Pathology & Cooperative Telemetry Instrumentation (Evaluator-only!)
    const m = world.metrics;
    const tStepDist = Math.hypot(world.tx - prevTx, world.ty - prevTy);
    const tSpd = Math.hypot(world.tvx, world.tvy) + 0.25 * Math.abs(world.omega);
    if (world.pinchActive) {
      m.pinchTime += dt;
      world.pinchTimeInTrial += dt;
      if (world.pinchTimeInTrial > 0.18) world.pinchOccurredInTrial = true;
      m.pinchCarryDist += tStepDist;
    }

    // Deadlock: both agents pressing hard on the T (or on each other near T) while T barely moves & isn't on goal
    const bothPressing = contacts[0].totalFn > 0.65 && contacts[1].totalFn > 0.65;
    const mutuallyPushing = world.agentCollision && world.agentCollisionForce > 2.0 &&
      Math.hypot(b0.px - world.tx, b0.py - world.ty) < 0.72;
    if ((bothPressing || mutuallyPushing) && tSpd < 0.045 && world.iou < world.iouThresh) {
      m.deadlockTimer += dt;
      if (m.deadlockTimer >= 1.2) {
        m.deadlockTime += dt;
        if (!m.inDeadlock) {
          m.inDeadlock = true;
          m.deadlockCount++;
          pushWorldEvent(world, 'deadlock', 'Deadlock #' + m.deadlockCount + ' (symmetric squeeze / stall)');
        }
      }
    } else {
      m.deadlockTimer = Math.max(0, m.deadlockTimer - dt * 2.5);
      if (m.deadlockTimer < 0.15) m.inDeadlock = false;
    }

    // Adversarial Fighting: true tug-of-war, stalled opposing torque fights, or hard near-block collisions!
    // (Carefully excludes harmonious antipodal stem-pinch squeeze moments that cancel to zero while carrying the T!)
    if (m.fightDebounce > 0) m.fightDebounce = Math.max(0, m.fightDebounce - dt);
    let fightingNow = false;
    if (contacts[0].inContact && contacts[1].inContact && contacts[0].totalFn > 0.55 && contacts[1].totalFn > 0.55 && world.iou < world.iouThresh) {
      const gxL = ct * (world.gx - world.tx) + st * (world.gy - world.ty);
      const gyL = -st * (world.gx - world.tx) + ct * (world.gy - world.ty);
      const gD = Math.hypot(gxL, gyL);
      const dTh = wrapAngle(world.gtheta - world.theta);
      const gHatX = gD > 0.03 ? gxL / gD : 0, gHatY = gD > 0.03 ? gyL / gD : 0;
      const p0 = contacts[0].fxLoc * gHatX + contacts[0].fyLoc * gHatY;
      const p1 = contacts[1].fxLoc * gHatX + contacts[1].fyLoc * gHatY;
      const vTowardGoal = tvLx * gHatX + tvLy * gHatY;
      // Tug-of-war: one drives hard toward goal while the other pushes hard BACKWARD against it, stalling progress!
      const tugOfWar = gD > 0.14 && vTowardGoal < 0.12 &&
        ((p0 > 1.4 && p1 < -1.8) || (p1 > 1.4 && p0 < -1.8));
      // Opposing torque fight: non-collinear / misaligned torques fighting each other while failing to rotate toward goal
      const rotProgress = world.omega * (dTh >= 0 ? 1 : -1);
      const pinchCollinear = world.pinchActive && world.pinchQuality > 0.45;
      const torqueCancel = contacts[0].tau0 * contacts[1].tau0 < -0.14;
      const torqueFight = torqueCancel && Math.abs(dTh) > 0.24 && rotProgress < 0.15 &&
        (!pinchCollinear || (tSpd < 0.09 && Math.abs(contacts[0].tau0 + contacts[1].tau0) < 0.14));
      if (tugOfWar || torqueFight) fightingNow = true;
    } else if (world.agentCollision && world.agentCollisionForce > 2.8 && Math.hypot(b0.px - world.tx, b0.py - world.ty) < 0.72) {
      fightingNow = true;
    }
    m.inFight = fightingNow;
    if (fightingNow) {
      m.fightTime += dt;
      if (m.fightDebounce <= 0) {
        m.fightCount++;
        m.fightDebounce = 1.4;
        pushWorldEvent(world, 'fight', 'Adversarial fight #' + m.fightCount + ' (tug-of-war / opposing torque)');
      }
    }

    // Tripping (agent-agent collisions)
    if (m.tripDebounce > 0) m.tripDebounce = Math.max(0, m.tripDebounce - dt);
    if (world.agentCollision && world.agentCollisionForce > 1.2 && m.tripDebounce <= 0) {
      m.tripCount++;
      m.tripDebounce = 0.65;
      pushWorldEvent(world, 'trip', 'Tripped! Agent A ↔ B collision #' + m.tripCount);
    }

    // Blocking: one agent directly between the other agent and the T-block
    for (let k = 0; k < 2; k++) {
      const me = world.bodies[k], ot = world.bodies[1 - k];
      const toTx = world.tx - me.px, toTy = world.ty - me.py, dMeT = Math.hypot(toTx, toTy);
      const toOx = ot.px - me.px, toOy = ot.py - me.py, dMeO = Math.hypot(toOx, toOy);
      if (dMeT > 0.25 && dMeO > 0.05 && dMeO < dMeT - 0.08 && dMeO < 0.36) {
        const align = (toTx * toOx + toTy * toOy) / (dMeT * dMeO);
        if (align > 0.86 && Math.hypot(me.pvx, me.pvy) < 0.35) {
          m.blockingTime += dt * 0.5;
        }
      }
    }

    // Partner-toward-goal shove: an agent collides with partner and drives partner toward the active goal pad!
    if (m.shoveDebounce > 0) m.shoveDebounce = Math.max(0, m.shoveDebounce - dt);
    if (world.agentCollision && world.agentCollisionForce > 1.5 && m.shoveDebounce <= 0) {
      for (let k = 0; k < 2; k++) {
        const pusher = world.bodies[k], victim = world.bodies[1 - k];
        const dgX = world.gx - victim.px, dgY = world.gy - victim.py, dVg = Math.hypot(dgX, dgY);
        const dPg = Math.hypot(world.gx - pusher.px, world.gy - pusher.py);
        if (dVg < 0.62 && dPg > dVg + 0.08) {
          const pushDirX = victim.px - pusher.px, pushDirY = victim.py - pusher.py;
          const pL = Math.hypot(pushDirX, pushDirY) || 1;
          const towardGoal = (pushDirX * dgX + pushDirY * dgY) / (pL * (dVg || 1));
          if (towardGoal > 0.65 && !victim.inContact) {
            m.partnerGoalShoves++;
            m.shoveDebounce = 1.6;
            pushWorldEvent(world, 'shove', 'Weird! Agent ' + (k === 0 ? 'A' : 'B') + ' shoved partner toward goal zone! (#' + m.partnerGoalShoves + ')');
            break;
          }
        }
      }
    }

    // Landing overshoots: entering near-goal (>55% IoU) and bouncing back out (<40% IoU)
    if (world.iou >= 0.56) {
      m.wasInLandingZone = true;
    } else if (m.wasInLandingZone && world.iou < 0.40) {
      m.wasInLandingZone = false;
      m.landingOvershoots++;
      pushWorldEvent(world, 'landing', 'Landing overshoot #' + m.landingOvershoots + ' (bounced off pad)');
    }

    // 9. Sparse Environmental Reward Pulse
    let reward = 0, scored = false, scoredIoU = 0, solveDuration = 0, pinchSolved = false;
    const rewardSnapTx = world.tx, rewardSnapTy = world.ty, rewardSnapTh = world.theta;
    const rewardSnapBodies = [
      { px: b0.px, py: b0.py },
      { px: b1.px, py: b1.py },
    ];
    const rewardSnapPinch = world.pinchQuality;

    if (world.iou >= world.iouThresh) {
      world.goalHoldTimer += dt;
      if (world.goalHoldTimer >= world.holdTime) {
        reward = 1;
        scored = true;
        scoredIoU = world.iou;
        solveDuration = world.time - world.goalSpawnTime;
        pinchSolved = world.pinchOccurredInTrial || world.pinchActive;
        world.goalsScored++;
        if (world.iouThresh >= 0.76) world.fullGoalsScored++;
        if (pinchSolved) world.pinchSolves++;
        world.chapterSolves++;
        world.rewardFlash = 1.0;

        const b = world.bucketStats[world.curBucket];
        if (b) { b.sum = b.sum * 0.72 + solveDuration; b.cnt = b.cnt * 0.72 + 1; }

        world.goalHistory.push({
          t: world.time, chapter: world.chapter, regime: world.regime.id,
          shape: world.shapeId, iou: scoredIoU, dur: solveDuration,
          full: world.iouThresh >= 0.76, pinched: pinchSolved,
        });
        pushWorldEvent(world, 'goal', (pinchSolved ? 'Pinch-Carried Goal!' : 'Solo-Pushed Goal') + ' (' + Math.round(scoredIoU * 100) + '% in ' + solveDuration.toFixed(1) + 's)');
      }
    } else {
      world.goalHoldTimer = Math.max(0, world.goalHoldTimer - dt * 2.0);
    }

    if (Math.floor(world.time * 20) !== Math.floor((world.time - dt) * 20)) {
      b0.trail.push([b0.px, b0.py]);
      b1.trail.push([b1.px, b1.py]);
      world.tTrail.push([world.tx, world.ty]);
      if (b0.trail.length > 50) b0.trail.shift();
      if (b1.trail.length > 50) b1.trail.shift();
      if (world.tTrail.length > 50) world.tTrail.shift();
    }

    // Build clean per-agent observation bundles (ZERO oracle contact/pinch/shape/gust fields!)
    const agentObs = [0, 1].map((k) => {
      const me = world.bodies[k], ot = world.bodies[1 - k];
      const prevMe = prevBodies[k], prevOt = prevBodies[1 - k];
      const dxw = prevMe.px - prevTx, dyw = prevMe.py - prevTy;
      const odxw = prevOt.px - prevTx, odyw = prevOt.py - prevTy;
      return {
        agentId: k,
        ux: cmds[k].ux, uy: cmds[k].uy,
        prevPvx: prevMe.pvx, prevPvy: prevMe.pvy,
        prevOvx: prevOt.pvx, prevOvy: prevOt.pvy,
        prevTvLocX: tvLx, prevTvLocY: tvLy, prevOmega, prevTheta,
        prevGreen, prevBlue, prevGx, prevGy, prevGth,
        rewardSnapTx, rewardSnapTy, rewardSnapTh,
        rewardSnapPx: rewardSnapBodies[k].px, rewardSnapPy: rewardSnapBodies[k].py,
        rewardSnapOx: rewardSnapBodies[1 - k].px, rewardSnapOy: rewardSnapBodies[1 - k].py,
        plx: ct * dxw + st * dyw,
        ply: -st * dxw + ct * dyw,
        olx: ct * odxw + st * odyw,
        oly: -st * odxw + ct * odyw,
        obsPax: (me.pvx - prevMe.pvx) / dt,
        obsPay: (me.pvy - prevMe.pvy) / dt,
        obsOax: (ot.pvx - prevOt.pvx) / dt,
        obsOay: (ot.pvy - prevOt.pvy) / dt,
        obsTaLocX, obsTaLocY, obsAlpha,
        hitWall, pusherWall: pusherWalls[k],
        reward, scored, scoredIoU, solveDuration, pinchSolved,
        coachedStep: world.coachTimer > 0,
      };
    });

    return {
      agentObs,
      reward, scored, scoredIoU, solveDuration, pinchSolved, rewardSnapPinch,
    };
  }

  // Build strict zero-oracle public observation view for agent `idx`
  function makeAgentView(world, idx, oracleGoal, enableCoupling) {
    const me = world.bodies[idx], ot = world.bodies[1 - idx];
    const pBus = enableCoupling ? world.handBus[1 - idx] : null;
    const partnerSignal = (pBus && pBus.active) ? {
      active: true,
      phase: pBus.phase,
      isAnchor: pBus.isAnchor,
      commitScore: pBus.commitScore,
      hasSpot: pBus.hasSpot,
      rx: pBus.rx, ry: pBus.ry, nx: pBus.nx, ny: pBus.ny,
      ready: pBus.ready,
      inContact: pBus.inContact,
      twistLx: pBus.twistLx, twistLy: pBus.twistLy, twistW: pBus.twistW,
      goalConf: pBus.goalConf,
      estIoU: pBus.estIoU,
      stalled: pBus.stalled,
    } : null;
    return {
      id: idx,
      time: world.time,
      tx: world.tx, ty: world.ty, theta: world.theta,
      tvx: world.tvx, tvy: world.tvy, omega: world.omega,
      px: me.px, py: me.py, pvx: me.pvx, pvy: me.pvy,
      ox: ot.px, oy: ot.py, ovx: ot.pvx, ovy: ot.pvy,
      greenPad: { x: world.greenPad.x, y: world.greenPad.y, th: world.greenPad.th },
      bluePad:  { x: world.bluePad.x,  y: world.bluePad.y,  th: world.bluePad.th },
      oracleGoalPose: oracleGoal ? { x: world.gx, y: world.gy, th: world.gtheta, pad: world.rewardPad } : null,
      partnerSignal,
    };
  }

  // === AGENT CODE START (audited by Zero-Oracle & Decentralization Static Leak Guard) ===

  // ==================== Learned Occupancy Grid + Partner-Aware Dijkstra ====================
  function locToCell(lx, ly) {
    const gx = clamp(Math.floor((lx + GRID_HALF) / GRID_CELL), 0, GRID_N - 1);
    const gy = clamp(Math.floor((ly + GRID_HALF) / GRID_CELL), 0, GRID_N - 1);
    return { gx, gy, idx: gy * GRID_N + gx };
  }
  function cellToLoc(gx, gy) {
    return { lx: -GRID_HALF + (gx + 0.5) * GRID_CELL, ly: -GRID_HALF + (gy + 0.5) * GRID_CELL };
  }

  function estimatePoseAlignment(tx, ty, th, gx, gy, gth) {
    const dx = tx - gx, dy = ty - gy;
    const dth = wrapAngle(th - gth);
    return Math.exp(-(dx * dx + dy * dy) / (2 * 0.14 * 0.14) - (dth * dth) / (2 * 0.55 * 0.55));
  }

  function sampleBumpGridBilinear(grid, lx, ly) {
    const fx = (lx + GRID_HALF) / GRID_CELL - 0.5;
    const fy = (ly + GRID_HALF) / GRID_CELL - 0.5;
    if (fx < -0.5 || fx > GRID_N - 0.5 || fy < -0.5 || fy > GRID_N - 0.5) return 0;
    const x0 = clamp(Math.floor(fx), 0, GRID_N - 1);
    const y0 = clamp(Math.floor(fy), 0, GRID_N - 1);
    const x1 = clamp(x0 + 1, 0, GRID_N - 1);
    const y1 = clamp(y0 + 1, 0, GRID_N - 1);
    const wx = clamp(fx - x0, 0, 1);
    const wy = clamp(fy - y0, 0, 1);
    const v00 = grid[y0 * GRID_N + x0], v10 = grid[y0 * GRID_N + x1];
    const v01 = grid[y1 * GRID_N + x0], v11 = grid[y1 * GRID_N + x1];
    return (v00 * (1 - wx) + v10 * wx) * (1 - wy) + (v01 * (1 - wx) + v11 * wx) * wy;
  }

  function estimateLearnedGridOverlap(agent, tx, ty, th, gx, gy, gth) {
    const poseEst = estimatePoseAlignment(tx, ty, th, gx, gy, gth);
    const grid = agent.bumpGrid;
    const c1 = Math.cos(th), s1 = Math.sin(th);
    const c2 = Math.cos(gth), s2 = Math.sin(gth);
    let nOcc = 0, mass = 0, inter = 0;
    for (let cy = 0; cy < GRID_N; cy++) {
      const ly = -GRID_HALF + (cy + 0.5) * GRID_CELL;
      const row = cy * GRID_N;
      for (let cx = 0; cx < GRID_N; cx++) {
        const w = grid[row + cx];
        if (w < 0.25) continue;
        nOcc++;
        const lx = -GRID_HALF + (cx + 0.5) * GRID_CELL;
        const wx = tx + c1 * lx - s1 * ly - gx;
        const wy = ty + s1 * lx + c1 * ly - gy;
        const lx2 = c2 * wx + s2 * wy;
        const ly2 = -s2 * wx + c2 * wy;
        const w2 = sampleBumpGridBilinear(grid, lx2, ly2);
        mass += w;
        inter += (w < w2 ? w : w2);
      }
    }
    if (nOcc < 3 || mass <= 1e-6) return poseEst;
    const gridIoU = inter / Math.max(1e-6, 2 * mass - inter);
    const blend = clamp((nOcc - 2) / 6, 0, 1);
    return (1 - blend) * poseEst + blend * gridIoU;
  }

  // Zero-oracle proprioceptive contact & partner-bump disambiguator!
  function estimateKinematicContact(agent, obs) {
    const m = agent.blendedModel;
    const ct = Math.cos(obs.prevTheta), st = Math.sin(obs.prevTheta);

    // 1. Predicted free-space pusher acceleration vs observed
    const predPax = m.Bx[0] * obs.ux + m.Bx[1] * obs.uy - MU_PUSH * obs.prevPvx;
    const predPay = m.By[0] * obs.ux + m.By[1] * obs.uy - MU_PUSH * obs.prevPvy;
    const defWx = predPax - obs.obsPax;
    const defWy = predPay - obs.obsPay;
    const daLocX = ct * defWx + st * defWy;
    const daLocY = -st * defWx + ct * defWy;
    const daMag = Math.hypot(daLocX, daLocY);

    // 2. Check if bumper deflection came from hitting the OTHER agent disc!
    const dPartner = Math.hypot(obs.plx - obs.olx, obs.ply - obs.oly);
    const nearPartner = dPartner < 2 * R_PUSH + 0.032;
    let partnerBump = false;
    if (nearPartner && daMag > 0.14) {
      const toPartnerX = (obs.olx - obs.plx) / Math.max(1e-4, dPartner);
      const toPartnerY = (obs.oly - obs.ply) / Math.max(1e-4, dPartner);
      const alignP = (daLocX * toPartnerX + daLocY * toPartnerY) / daMag;
      if (alignP > 0.45) partnerBump = true;
    }

    // 3. Predicted free-space object acceleration vs observed
    const freeAx = -m.muX * obs.prevTvLocX + m.dXw * obs.prevOmega;
    const freeAy = -m.muY * obs.prevTvLocY + m.dYw * obs.prevOmega;
    const freeAl = -m.muW * obs.prevOmega;
    const objAccErr = Math.hypot(obs.obsTaLocX - freeAx, obs.obsTaLocY - freeAy) + 0.14 * Math.abs(obs.obsAlpha - freeAl);

    const nearObj = Math.hypot(obs.plx, obs.ply) < 0.62;
    const trustEff = agent.effSurprise < 0.52;
    const filterPartner = agent.enablePartnerDynamics && partnerBump;
    const kinContact = !obs.pusherWall && nearObj && !filterPartner && (
      (!obs.hitWall && objAccErr > 0.14 && daMag > 0.055) ||
      (trustEff && daMag > 0.22 && Math.hypot(obs.plx, obs.ply) < 0.46) ||
      (obs.hitWall && trustEff && daMag > 0.14)
    );

    // 4. Kinematic inference of whether PARTNER is near/touching the object!
    const partnerDistObj = Math.hypot(obs.olx, obs.oly);
    const partnerNearObj = partnerDistObj < 0.50;
    const pRadX = partnerDistObj > 1e-4 ? -obs.olx / partnerDistObj : 0;
    const pRadY = partnerDistObj > 1e-4 ? -obs.oly / partnerDistObj : 0;
    const myDistObj = Math.hypot(obs.plx, obs.ply);
    const myRadX = myDistObj > 1e-4 ? -obs.plx / myDistObj : 0;
    const myRadY = myDistObj > 1e-4 ? -obs.ply / myDistObj : 0;
    const opposingSide = (pRadX * myRadX + pRadY * myRadY) < -0.25;

    if (!kinContact || !trustEff) {
      return {
        active: false, fx: 0, fy: 0, tau0: 0, fMag: 0, trustForce: trustEff,
        partnerBump, partnerNearObj, opposingSide, objAccErr,
      };
    }

    const fx = clamp(daLocX / 0.28, -20.0, 20.0);
    const fy = clamp(daLocY / 0.28, -20.0, 20.0);
    const fMag = Math.hypot(fx, fy);
    let tau0 = 0;
    if (fMag > 0.20) {
      const rx = obs.plx + (fx / fMag) * R_PUSH;
      const ry = obs.ply + (fy / fMag) * R_PUSH;
      tau0 = rx * fy - ry * fx;
    }
    return {
      active: true, fx, fy, tau0, fMag, trustForce: true,
      partnerBump, partnerNearObj, opposingSide, objAccErr,
    };
  }

  function updateLearnedBumpGrid(agent, obs, kin) {
    const grid = agent.bumpGrid, plx = obs.plx, ply = obs.ply;
    if (kin.active) {
      const fMag = kin.fMag;
      if (fMag > 0.40) {
        const dirX = kin.fx / fMag, dirY = kin.fy / fMag;
        const pts = [
          [plx + dirX * R_PUSH, ply + dirY * R_PUSH, 0.50],
          [plx + dirX * (R_PUSH + 0.065), ply + dirY * (R_PUSH + 0.065), 0.42],
          [plx + dirX * (R_PUSH + 0.125), ply + dirY * (R_PUSH + 0.125), 0.30],
        ];
        for (let p = 0; p < pts.length; p++) {
          const [px, py, add] = pts[p];
          if (Math.abs(px) < GRID_HALF && Math.abs(py) < GRID_HALF) {
            const c = locToCell(px, py);
            const prev = grid[c.idx];
            grid[c.idx] = Math.min(1.0, prev + add);
            if (prev < 0.25 && grid[c.idx] >= 0.25) agent.mappedSolidCells++;
          }
        }
        agent.totalBumps++;
      }
    } else if (!kin.partnerBump && Math.abs(plx) < GRID_HALF && Math.abs(ply) < GRID_HALF) {
      const c = locToCell(plx, ply);
      grid[c.idx] = Math.max(0, grid[c.idx] - 0.03);
    }
  }

  const _dist = new Float32Array(GRID_N * GRID_N);
  const _prev = new Int16Array(GRID_N * GRID_N);
  const _vis = new Uint8Array(GRID_N * GRID_N);
  const _infCost = new Float32Array(GRID_N * GRID_N);

  function planPathOnLearnedGrid(agent, view, startLx, startLy, goalLx, goalLy) {
    const N = GRID_N, total = N * N, grid = agent.bumpGrid;
    const sc = locToCell(startLx, startLy), gc = locToCell(goalLx, goalLy);
    if (sc.idx === gc.idx) return [[goalLx, goalLy]];

    const ct = Math.cos(view.theta), st = Math.sin(view.theta);
    // Partner position in object-local frame (predicted 0.12s ahead!)
    const odx = view.ox - view.tx, ody = view.oy - view.ty;
    const olx = ct * odx + st * ody + (ct * view.ovx + st * view.ovy) * 0.10;
    const oly = -st * odx + ct * ody + (-st * view.ovx + ct * view.ovy) * 0.10;
    const avoidPartner = agent.enablePartnerAvoidance;

    for (let gy = 0; gy < N; gy++) {
      for (let gx = 0; gx < N; gx++) {
        const idx = gy * N + gx;
        let maxVal = grid[idx];
        for (let dy = -2; dy <= 2; dy++) {
          const ny = gy + dy; if (ny < 0 || ny >= N) continue;
          for (let dx = -2; dx <= 2; dx++) {
            const nx = gx + dx; if (nx < 0 || nx >= N) continue;
            const d2 = dx * dx + dy * dy; if (d2 > 5) continue;
            const v = grid[ny * N + nx] * (d2 === 0 ? 1.0 : d2 <= 2 ? 0.92 : 0.72);
            if (v > maxVal) maxVal = v;
          }
        }
        const loc = cellToLoc(gx, gy);
        const wx = view.tx + ct * loc.lx - st * loc.ly;
        const wy = view.ty + st * loc.lx + ct * loc.ly;
        const wallPen = (Math.abs(wx) > ARENA_X - R_PUSH - 0.02 || Math.abs(wy) > ARENA_Y - R_PUSH - 0.02) ? 48.0 : 0;
        let partnerPen = 0;
        if (avoidPartner) {
          const dp = Math.hypot(loc.lx - olx, loc.ly - oly);
          if (dp < 2.4 * R_PUSH) {
            partnerPen = 42.0 * (1.0 - dp / (2.4 * R_PUSH));
          }
        }
        _infCost[idx] = maxVal * 58.0 + wallPen + partnerPen;
        _dist[idx] = 1e9; _prev[idx] = -1; _vis[idx] = 0;
      }
    }
    _infCost[sc.idx] *= 0.15; _infCost[gc.idx] *= 0.15;
    _dist[sc.idx] = 0;
    const dirs = [[1,0,1],[-1,0,1],[0,1,1],[0,-1,1],[1,1,1.414],[1,-1,1.414],[-1,1,1.414],[-1,-1,1.414]];

    for (let iter = 0; iter < total; iter++) {
      let u = -1, bestD = 1e8;
      for (let i = 0; i < total; i++) if (!_vis[i] && _dist[i] < bestD) { bestD = _dist[i]; u = i; }
      if (u === -1 || u === gc.idx) break;
      _vis[u] = 1;
      const ux = u % N, uy = (u - ux) / N;
      for (let d = 0; d < 8; d++) {
        const vx = ux + dirs[d][0], vy = uy + dirs[d][1];
        if (vx < 0 || vx >= N || vy < 0 || vy >= N) continue;
        const v = vy * N + vx; if (_vis[v]) continue;
        const nd = bestD + dirs[d][2] * (1.0 + _infCost[v]);
        if (nd < _dist[v]) { _dist[v] = nd; _prev[v] = u; }
      }
    }

    const rev = [];
    let cur = gc.idx, guard = 0;
    while (cur !== -1 && cur !== sc.idx && guard++ < 80) {
      const cx = cur % N, cy = (cur - cx) / N;
      const loc = cellToLoc(cx, cy);
      rev.push([loc.lx, loc.ly]);
      cur = _prev[cur];
    }
    rev.reverse();
    if (rev.length > 0) rev[rev.length - 1] = [goalLx, goalLy];
    else rev.push([goalLx, goalLy]);
    return rev;
  }

  // ==================== RLS Dynamics Helpers ====================
  function rlsUpdate2(w, P, x0, x1, y, lambda, huberDelta, lrScale) {
    const rawErr = y - (w[0] * x0 + w[1] * x1);
    const effErr = Math.abs(rawErr) > huberDelta ? (rawErr > 0 ? huberDelta : -huberDelta) : rawErr;
    const Px0 = P[0] * x0 + P[1] * x1, Px1 = P[2] * x0 + P[3] * x1;
    const denom = lambda + x0 * Px0 + x1 * Px1;
    const k0 = Px0 / denom, k1 = Px1 / denom;
    w[0] += lrScale * k0 * effErr; w[1] += lrScale * k1 * effErr;
    const invL = 1.0 / (1.0 - lrScale * (1.0 - lambda));
    P[0] = clamp((P[0] - lrScale * k0 * Px0) * invL, 1e-4, 25.0);
    P[1] = clamp((P[1] - lrScale * k0 * Px1) * invL, -15.0, 15.0);
    P[2] = clamp((P[2] - lrScale * k1 * Px0) * invL, -15.0, 15.0);
    P[3] = clamp((P[3] - lrScale * k1 * Px1) * invL, 1e-4, 25.0);
    return rawErr;
  }

  function rlsUpdate3(w, P, x0, x1, x2, y, lambda, huberDelta, lrScale) {
    const rawErr = y - (w[0] * x0 + w[1] * x1 + w[2] * x2);
    const effErr = Math.abs(rawErr) > huberDelta ? (rawErr > 0 ? huberDelta : -huberDelta) : rawErr;
    const Px0 = P[0] * x0 + P[1] * x1 + P[2] * x2;
    const Px1 = P[3] * x0 + P[4] * x1 + P[5] * x2;
    const Px2 = P[6] * x0 + P[7] * x1 + P[8] * x2;
    const denom = lambda + x0 * Px0 + x1 * Px1 + x2 * Px2;
    const k0 = Px0 / denom, k1 = Px1 / denom, k2 = Px2 / denom;
    w[0] += lrScale * k0 * effErr; w[1] += lrScale * k1 * effErr; w[2] += lrScale * k2 * effErr;
    const invL = 1.0 / (1.0 - lrScale * (1.0 - lambda));
    P[0] = clamp((P[0] - lrScale * k0 * Px0) * invL, 1e-4, 40.0);
    P[1] = clamp((P[1] - lrScale * k0 * Px1) * invL, -20.0, 20.0);
    P[2] = clamp((P[2] - lrScale * k0 * Px2) * invL, -20.0, 20.0);
    P[3] = clamp((P[3] - lrScale * k1 * Px0) * invL, -20.0, 20.0);
    P[4] = clamp((P[4] - lrScale * k1 * Px1) * invL, 1e-4, 40.0);
    P[5] = clamp((P[5] - lrScale * k1 * Px2) * invL, -20.0, 20.0);
    P[6] = clamp((P[6] - lrScale * k2 * Px0) * invL, -20.0, 20.0);
    P[7] = clamp((P[7] - lrScale * k2 * Px1) * invL, -20.0, 20.0);
    P[8] = clamp((P[8] - lrScale * k2 * Px2) * invL, 1e-4, 40.0);
    return rawErr;
  }

  function quadForm3(P, x0, x1, x2) {
    return Math.max(0, x0 * (P[0]*x0+P[1]*x1+P[2]*x2) + x1 * (P[3]*x0+P[4]*x1+P[5]*x2) + x2 * (P[6]*x0+P[7]*x1+P[8]*x2));
  }

  // ==================== Partner-as-World-Dynamics Online RLS Model ====================
  // Learns the other agent's behavior purely from its externally observed kinematics & residual
  // object motion — zero telepathy!
  function createPartnerModel() {
    return {
      // 3-feature RLS predicting partner's T-local velocity components:
      // phi = [inwardRadialToT, goalDirLocal, selfVelLocal] -> learns [pinchTendency, carryTendency, persistence]
      wVel: [0.25, 0.25, 0.72],
      PVel: [2.0, 0, 0, 0, 2.0, 0, 0, 0, 1.5],
      // Inferred partner contact force on the T-block (T-local)
      estFx: 0, estFy: 0, estTau0: 0, estFMag: 0,
      estPartnerTouching: false,
      estPinchScore: 0, // Agent's own kinematic inference of whether we are currently pinching!
      // Learned cooperative mobility gain when pinching (discovered purely from object acceleration!)
      pinchLiftEst: 1.0,
      soloMobEst: 1.0,
      // Online partner surprise & prediction error (spikes if partner is sabotaged / changes strategy!)
      predErrSmooth: 0.25,
      partnerSurprise: 0.0,
      coopScore: 0.5,
      obsCount: 0,
      partnerBumpsSeen: 0,
      roleText: 'Observing partner...',
    };
  }

  function updatePartnerModel(agent, view, obs, kin, estTarget) {
    const pm = agent.partnerModel;
    if (!agent.enablePartnerDynamics) {
      pm.estFx = 0; pm.estFy = 0; pm.estTau0 = 0; pm.estFMag = 0;
      pm.estPartnerTouching = false;
      pm.estPinchScore = 0;
      pm.partnerSurprise = 0;
      pm.roleText = 'Blind to partner (Naive)';
      return;
    }

    const ct = Math.cos(obs.prevTheta), st = Math.sin(obs.prevTheta);
    const olx = obs.olx, oly = obs.oly;
    const oDist = Math.hypot(olx, oly);
    const inX = oDist > 1e-4 ? -olx / oDist : 0;
    const inY = oDist > 1e-4 ? -oly / oDist : 0;

    // Observed partner velocity in T-local frame (previous & current)
    const prevOvLx = ct * obs.prevOvx + st * obs.prevOvy;
    const prevOvLy = -st * obs.prevOvx + ct * obs.prevOvy;
    const ct2 = Math.cos(view.theta), st2 = Math.sin(view.theta);
    const curOvLx = ct2 * view.ovx + st2 * view.ovy;
    const curOvLy = -st2 * view.ovx + ct2 * view.ovy;

    // Goal direction in T-local frame
    let gLx = 0, gLy = 0;
    if (estTarget) {
      const gxW = estTarget.x - view.tx, gyW = estTarget.y - view.ty;
      const gD = Math.hypot(gxW, gyW);
      if (gD > 0.03) {
        gLx = (ct * gxW + st * gyW) / gD;
        gLy = (-st * gxW + ct * gyW) / gD;
      }
    }

    // 1. Predict partner's next T-local velocity via learned RLS behavior weights & measure surprise!
    const predVx = pm.wVel[0] * inX + pm.wVel[1] * gLx + pm.wVel[2] * prevOvLx;
    const predVy = pm.wVel[0] * inY + pm.wVel[1] * gLy + pm.wVel[2] * prevOvLy;
    const errVx = curOvLx - predVx;
    const errVy = curOvLy - predVy;
    const vErr = Math.hypot(errVx, errVy);

    pm.predErrSmooth = 0.90 * pm.predErrSmooth + 0.10 * Math.min(2.5, vErr);
    pm.partnerSurprise = clamp((pm.predErrSmooth - 0.18) / 0.85, 0, 1);

    // Update scalar-coupled RLS weights (shared isotropic behavioral response in x & y)
    const Pcopy = pm.PVel.slice();
    rlsUpdate3(pm.wVel, pm.PVel, inX, gLx, prevOvLx, curOvLx, 0.985, 1.5, 0.35);
    rlsUpdate3(pm.wVel, Pcopy,   inY, gLy, prevOvLy, curOvLy, 0.985, 1.5, 0.35);
    pm.wVel[0] = clamp(pm.wVel[0], -0.6, 1.2);  // Inward pinch/approach gain
    pm.wVel[1] = clamp(pm.wVel[1], -0.8, 1.2);  // Goal-carry alignment gain
    pm.wVel[2] = clamp(pm.wVel[2],  0.1, 0.98); // Velocity persistence
    pm.obsCount++;

    if (kin.partnerBump) pm.partnerBumpsSeen++;

    // 2. Infer partner's contact wrench on the T-block from RESIDUAL object acceleration + partner proximity!
    const m = agent.blendedModel;
    const freeAx = -m.muX * obs.prevTvLocX + m.dXw * obs.prevOmega;
    const freeAy = -m.muY * obs.prevTvLocY + m.dYw * obs.prevOmega;
    const myAx = kin.active ? (m.Gx[0] * kin.fx + m.Gx[1] * kin.fy + m.Gx[2] * kin.tau0) : 0;
    const myAy = kin.active ? (m.Gy[0] * kin.fx + m.Gy[1] * kin.fy + m.Gy[2] * kin.tau0) : 0;
    const resAx = obs.obsTaLocX - (freeAx + myAx);
    const resAy = obs.obsTaLocY - (freeAy + myAy);

    // Also check if partner is near our touch-mapped surface (or close to T center)
    const surfSample = sampleBumpGridBilinear(agent.bumpGrid, olx + inX * R_PUSH, oly + inY * R_PUSH);
    const partnerCloseToSurf = oDist < 0.44 || (oDist < 0.56 && surfSample > 0.22);
    const partnerSpd = Math.hypot(curOvLx, curOvLy);
    const partnerDecelInward = -(ct * obs.obsOax + st * obs.obsOay) * inX - (-st * obs.obsOax + ct * obs.obsOay) * inY;

    const pTouching = partnerCloseToSurf && (
      Math.hypot(resAx, resAy) > 0.22 ||
      partnerDecelInward > 0.35 ||
      (oDist < 0.38 && partnerSpd < 0.8)
    );
    pm.estPartnerTouching = pTouching;

    if (pTouching && !obs.hitWall) {
      // Estimate partner force combining residual acceleration & partner's learned inward+carry drive
      const gScale = Math.max(0.45, Math.hypot(m.Gx[0], m.Gy[0]));
      const rawFx = clamp(resAx / gScale, -12, 12);
      const rawFy = clamp(resAy / gScale, -12, 12);
      // Blend with predicted kinematic intent so steady opposing squeeze (where net acc ~ 0!) is STILL perceived!
      const squeezeEst = clamp(1.2 + Math.max(0, pm.wVel[0]) * 3.8 + Math.max(0, partnerDecelInward) * 0.4, 0.8, 5.0);
      const blendFx = 0.55 * rawFx + 0.45 * (inX * squeezeEst + gLx * Math.max(0, pm.wVel[1]) * 3.0);
      const blendFy = 0.55 * rawFy + 0.45 * (inY * squeezeEst + gLy * Math.max(0, pm.wVel[1]) * 3.0);
      pm.estFx = 0.70 * pm.estFx + 0.30 * blendFx;
      pm.estFy = 0.70 * pm.estFy + 0.30 * blendFy;
      const prx = olx + inX * R_PUSH, pry = oly + inY * R_PUSH;
      pm.estTau0 = prx * pm.estFy - pry * pm.estFx;
      pm.estFMag = Math.hypot(pm.estFx, pm.estFy);
    } else {
      pm.estFx *= 0.65; pm.estFy *= 0.65; pm.estTau0 *= 0.65; pm.estFMag *= 0.65;
    }

    // 3. Zero-oracle Pinch Inference: Am I touching AND partner touching from the opposing side?
    if (kin.active && pTouching && kin.opposingSide) {
      pm.estPinchScore = clamp(pm.estPinchScore + DT * 3.5, 0, 1);
    } else if (kin.active && partnerCloseToSurf && kin.opposingSide) {
      pm.estPinchScore = clamp(pm.estPinchScore + DT * 1.4, 0, 0.85);
    } else {
      pm.estPinchScore = Math.max(0, pm.estPinchScore - DT * 2.8);
    }

    // 4. Online Discovery of Cooperative Mobility Gain (Pinch Lift!)
    if (!obs.hitWall && kin.active && kin.fMag > 0.7) {
      const obsAccMag = Math.hypot(obs.obsTaLocX - freeAx, obs.obsTaLocY - freeAy);
      const ratio = clamp(obsAccMag / Math.max(0.5, kin.fMag), 0.25, 2.2);
      if (pm.estPinchScore > 0.45) {
        pm.pinchLiftEst = 0.96 * pm.pinchLiftEst + 0.04 * Math.max(0.85, ratio / Math.max(0.35, pm.soloMobEst));
      } else if (!pTouching) {
        pm.soloMobEst = 0.97 * pm.soloMobEst + 0.03 * ratio;
      }
      pm.pinchLiftEst = clamp(pm.pinchLiftEst, 0.85, 2.4);
    }

    // 5. Partner Cooperativeness & Human-Readable Role Diagnosis
    const carryAlign = (gLx !== 0 || gLy !== 0) ? (curOvLx * gLx + curOvLy * gLy) : 0;
    const coopInst = clamp(0.45 + 0.35 * pm.wVel[0] + 0.40 * pm.wVel[1] + (kin.opposingSide && pTouching ? 0.25 : 0) - 0.35 * pm.partnerSurprise, 0, 1);
    pm.coopScore = 0.94 * pm.coopScore + 0.06 * coopInst;

    if (pm.partnerSurprise > 0.45) {
      pm.roleText = 'Partner erratic/shifted! Re-learning...';
    } else if (partnerSpd < 0.04 && !pTouching && oDist > 0.45) {
      pm.roleText = 'Partner stalled / idle';
    } else if (pm.estPinchScore > 0.45 && carryAlign > 0.06) {
      pm.roleText = 'Pinch-carrying together!';
    } else if (pm.estPinchScore > 0.45) {
      pm.roleText = 'Opposing pinch locked';
    } else if (pTouching && !kin.opposingSide) {
      pm.roleText = 'Partner on same side — flanking opposite';
    } else if (pTouching) {
      pm.roleText = 'Partner gripping far side';
    } else {
      pm.roleText = 'Partner approaching (pinch=' + pm.wVel[0].toFixed(2) + ', carry=' + pm.wVel[1].toFixed(2) + ')';
    }
  }

  // Predict partner's likely contact wrench during a candidate mental rollout!
  function predictPartnerWrenchForRollout(agent, view, estTarget) {
    const pm = agent.partnerModel;
    if (!agent.enablePartnerDynamics || !estTarget) return null;
    const ct = Math.cos(view.theta), st = Math.sin(view.theta);
    const olx = ct * (view.ox - view.tx) + st * (view.oy - view.ty);
    const oly = -st * (view.ox - view.tx) + ct * (view.oy - view.ty);
    const oDist = Math.hypot(olx, oly);
    if (oDist > 0.62) return null;

    const inX = oDist > 1e-4 ? -olx / oDist : 0;
    const inY = oDist > 1e-4 ? -oly / oDist : 0;
    const gxW = estTarget.x - view.tx, gyW = estTarget.y - view.ty;
    const gD = Math.hypot(gxW, gyW);
    const gLx = gD > 0.02 ? (ct * gxW + st * gyW) / gD : 0;
    const gLy = gD > 0.02 ? (-st * gxW + ct * gyW) / gD : 0;

    // Combine currently inferred partner force with learned behavioral dynamics model
    const pinchDrive = clamp(pm.wVel[0], 0, 1.0) * 2.6;
    const carryDrive = clamp(pm.wVel[1], -0.4, 1.0) * Math.min(2.8, gD * 4.5);
    const pFx = pm.estPartnerTouching ? (0.5 * pm.estFx + 0.5 * (inX * pinchDrive + gLx * carryDrive))
                                      : (inX * pinchDrive * 0.55 + gLx * carryDrive * 0.45);
    const pFy = pm.estPartnerTouching ? (0.5 * pm.estFy + 0.5 * (inY * pinchDrive + gLy * carryDrive))
                                      : (inY * pinchDrive * 0.55 + gLy * carryDrive * 0.45);
    const prx = olx + inX * R_PUSH, pry = oly + inY * R_PUSH;
    return {
      olx, oly, inX, inY,
      fx: pFx, fy: pFy, tau0: prx * pFy - pry * pFx,
      touching: pm.estPartnerTouching || oDist < 0.44,
    };
  }

  // ==================== Dynamics Memory Slots (Soft-MOSAIC) ====================
  function createSlot(id, createdAt) {
    return {
      id, createdAt: createdAt || 0,
      Bx: [1,0], By: [0,1], PB: [1.5,0,0,1.5],
      muX: 4.8, muY: 4.8, muW: 4.8, dXw: 0, dYw: 0,
      Gx: [1,0,0], Gy: [0,1,0], Gw: [0,0,18], PG: [2.5,0,0,0,2.5,0,0,0,18],
      effObs: 0, contactObs: 0, freeObs: 0, maturity: 0, resp: 1.0,
      errSmooth: 0.3, effErrSmooth: 0.2, contactErrSmooth: 0.3, reconsolidationCount: 0,
      precisionBias: 0.0,
    };
  }

  function describeModel(m) {
    const mw = Math.max(2.0, m.Gw[2]);
    const cyHat = clamp(m.Gw[0] / mw, -0.35, 0.35);
    const cxHat = clamp(-m.Gw[1] / mw, -0.35, 0.35);
    const mLin = Math.hypot(m.Gx[0], m.Gy[0]);
    const skewDeg = Math.round((Math.atan2(m.Gy[0], m.Gx[0]) * 180) / Math.PI);
    const bTrace = m.Bx[0] + m.By[1];
    const tags = [];
    if (bTrace < -0.4) tags.push('Rev B');
    else if (Math.abs(m.Bx[1]) > 0.35 || Math.abs(m.By[0]) > 0.35) tags.push('Rot B');
    if (cyHat > 0.08) tags.push('Bar +' + Math.round(cyHat * 100) + 'cm');
    else if (cyHat < -0.10) tags.push('Stem ' + Math.round(cyHat * 100) + 'cm');
    else if (Math.abs(cxHat) > 0.07) tags.push('Side ' + (cxHat > 0 ? '+' : '') + Math.round(cxHat * 100) + 'cm');
    else tags.push('Center');
    if (Math.abs(skewDeg) > 18 && mLin > 0.25) tags.push('Skew ' + skewDeg + '°');
    if (m.muX < 3.3) tags.push('Ice');
    else if (m.muX > 6.8) tags.push('HeavyMat');
    return { cxHat, cyHat, skewDeg, mw, summary: tags.join(' · ') };
  }

  function slotModelDistance(a, b) {
    return Math.hypot(a.Bx[0]-b.Bx[0], a.Bx[1]-b.Bx[1], a.By[0]-b.By[0], a.By[1]-b.By[1]) * 1.4
      + Math.hypot(a.Gx[0]-b.Gx[0], a.Gx[1]-b.Gx[1], a.Gy[0]-b.Gy[0], a.Gy[1]-b.Gy[1]) * 1.2
      + Math.hypot(a.Gw[0]-b.Gw[0], a.Gw[1]-b.Gw[1]) * 0.22
      + Math.abs(a.Gw[2]-b.Gw[2]) * 0.06 + Math.abs(a.muX-b.muX) * 0.15;
  }

  function predictSlotErrors(slot, obs, kin, partnerModel) {
    let errEff = null;
    if (!kin.active && !kin.partnerBump && !obs.pusherWall) {
      errEff = Math.hypot(
        obs.obsPax - (slot.Bx[0]*obs.ux + slot.Bx[1]*obs.uy - MU_PUSH*obs.prevPvx),
        obs.obsPay - (slot.By[0]*obs.ux + slot.By[1]*obs.uy - MU_PUSH*obs.prevPvy)
      );
    }
    let errFree = null, errContact = null;
    if (!obs.hitWall) {
      const freeAx = -slot.muX*obs.prevTvLocX + slot.dXw*obs.prevOmega;
      const freeAy = -slot.muY*obs.prevTvLocY + slot.dYw*obs.prevOmega;
      const freeAl = -slot.muW*obs.prevOmega;
      // When partner model is active and partner is also touching, include partner's inferred wrench
      // so the object physics model isn't falsely surprised by partner pushes!
      const pFx = (partnerModel && partnerModel.estPartnerTouching) ? partnerModel.estFx * 0.75 : 0;
      const pFy = (partnerModel && partnerModel.estPartnerTouching) ? partnerModel.estFy * 0.75 : 0;
      const pT0 = (partnerModel && partnerModel.estPartnerTouching) ? partnerModel.estTau0 * 0.75 : 0;

      if (kin.active && kin.fMag > 0.35) {
        const fx = kin.fx + pFx, fy = kin.fy + pFy, t0 = kin.tau0 + pT0;
        const ex = obs.obsTaLocX - (freeAx + slot.Gx[0]*fx + slot.Gx[1]*fy + slot.Gx[2]*t0);
        const ey = obs.obsTaLocY - (freeAy + slot.Gy[0]*fx + slot.Gy[1]*fy + slot.Gy[2]*t0);
        const ew = (obs.obsAlpha - (freeAl + slot.Gw[0]*fx + slot.Gw[1]*fy + slot.Gw[2]*t0)) * 0.26;
        errContact = Math.sqrt(ex*ex + ey*ey + ew*ew);
      } else if (!kin.active && (!partnerModel || !partnerModel.estPartnerTouching)) {
        if (Math.hypot(obs.prevTvLocX, obs.prevTvLocY) + 0.25*Math.abs(obs.prevOmega) > 0.08) {
          const ex = obs.obsTaLocX - freeAx, ey = obs.obsTaLocY - freeAy, ew = (obs.obsAlpha - freeAl) * 0.26;
          errFree = Math.sqrt(ex*ex + ey*ey + ew*ew);
        }
      }
    }
    return { errEff, errFree, errContact };
  }

  function updateSlot(slot, obs, kin, weight, reconsolidating, fastSingleSlot, partnerModel) {
    if (weight < 0.02) return;
    const plasticity = fastSingleSlot
      ? 0.55
      : (reconsolidating ? Math.max(0.68, 1.0 - 0.30*slot.maturity) : Math.max(0.015, 1.0 - 0.985*slot.maturity));
    const lr = weight * plasticity;
    const lambdaEff = fastSingleSlot ? 0.965 : (0.955 + 0.043 * slot.maturity);
    const lambdaCon = fastSingleSlot ? 0.960 : (0.945 + 0.053 * slot.maturity);

    if (!kin.active && !kin.partnerBump && !obs.pusherWall && Math.hypot(obs.ux, obs.uy) > 0.6) {
      const PBcopy = slot.PB.slice();
      rlsUpdate2(slot.Bx, slot.PB, obs.ux, obs.uy, obs.obsPax + MU_PUSH*obs.prevPvx, lambdaEff, 4.5, lr);
      rlsUpdate2(slot.By, PBcopy, obs.ux, obs.uy, obs.obsPay + MU_PUSH*obs.prevPvy, lambdaEff, 4.5, lr);
      slot.Bx[0] = clamp(slot.Bx[0], -2.2, 2.2); slot.Bx[1] = clamp(slot.Bx[1], -2.2, 2.2);
      slot.By[0] = clamp(slot.By[0], -2.2, 2.2); slot.By[1] = clamp(slot.By[1], -2.2, 2.2);
      slot.effObs += weight;
    }
    if (obs.hitWall) return;
    if (!kin.active) {
      if (partnerModel && partnerModel.estPartnerTouching) return; // Don't corrupt free damping while partner pushes!
      const vx = obs.prevTvLocX, vy = obs.prevTvLocY, om = obs.prevOmega;
      if (Math.hypot(vx, vy) + 0.25*Math.abs(om) > 0.10) {
        const freeLr = 0.08 * lr;
        if (Math.abs(vx) > 0.08) {
          const err = clamp(obs.obsTaLocX - (-slot.muX*vx + slot.dXw*om), -4, 4);
          slot.muX = clamp(slot.muX - freeLr*err*vx/(vx*vx+0.15), 1.4, 10.5);
          slot.dXw = clamp(slot.dXw + 0.35*freeLr*err*om/(om*om+0.5) - 0.005*slot.dXw, -1.5, 1.5);
        }
        if (Math.abs(vy) > 0.08) {
          const err = clamp(obs.obsTaLocY - (-slot.muY*vy + slot.dYw*om), -4, 4);
          slot.muY = clamp(slot.muY - freeLr*err*vy/(vy*vy+0.15), 1.4, 10.5);
          slot.dYw = clamp(slot.dYw + 0.35*freeLr*err*om/(om*om+0.5) - 0.005*slot.dYw, -1.5, 1.5);
        }
        if (Math.abs(om) > 0.12) {
          const err = clamp(obs.obsAlpha - (-slot.muW*om), -8, 8);
          slot.muW = clamp(slot.muW - freeLr*err*om/(om*om+0.25), 1.6, 10.5);
        }
        slot.freeObs += weight;
      }
      return;
    }
    // Down-weight raw single-body G updates when partner is heavily pushing simultaneously unless clean solo
    const partnerCoupleScale = (partnerModel && partnerModel.estPartnerTouching) ? 0.32 : 1.0;
    const fx = kin.fx, fy = kin.fy, t0 = kin.tau0;
    if (kin.fMag > 0.45) {
      const freeAx = -slot.muX*obs.prevTvLocX + slot.dXw*obs.prevOmega;
      const freeAy = -slot.muY*obs.prevTvLocY + slot.dYw*obs.prevOmega;
      const freeAl = -slot.muW*obs.prevOmega;
      const PGx = slot.PG, PGy = slot.PG.slice(), PGw = slot.PG.slice();
      const lrC = lr * partnerCoupleScale;
      rlsUpdate3(slot.Gx, PGx, fx, fy, t0, obs.obsTaLocX - freeAx, lambdaCon, 6.0, lrC);
      rlsUpdate3(slot.Gy, PGy, fx, fy, t0, obs.obsTaLocY - freeAy, lambdaCon, 6.0, lrC);
      rlsUpdate3(slot.Gw, PGw, fx, fy, t0, obs.obsAlpha - freeAl, lambdaCon, 18.0, lrC);
      for (let i = 0; i < 2; i++) {
        slot.Gx[i] = clamp(slot.Gx[i], -2.8, 2.8); slot.Gy[i] = clamp(slot.Gy[i], -2.8, 2.8); slot.Gw[i] = clamp(slot.Gw[i], -12, 12);
      }
      slot.Gx[2] = clamp(slot.Gx[2], -12, 12); slot.Gy[2] = clamp(slot.Gy[2], -12, 12); slot.Gw[2] = clamp(slot.Gw[2], 3.5, 42);
      slot.contactObs += weight;
    }
  }

  // ==================== Contrastive Sparse-Reward Goal Hypothesis Learner ====================
  const GOAL_CHANNELS = [
    { key: 'tGreenPos',    label: 'T ↔ Green Pos',  scale: 0.24, bgInit: 0.85 },
    { key: 'tGreenAng',    label: 'T ↔ Green Ang',  scale: 0.78, bgInit: 1.65 },
    { key: 'tBluePos',     label: 'T ↔ Blue Pos',   scale: 0.24, bgInit: 0.90 },
    { key: 'tBlueAng',     label: 'T ↔ Blue Ang',   scale: 0.78, bgInit: 1.65 },
    { key: 'pinchDeficit', label: 'Pinch Grip',     scale: 0.35, bgInit: 0.92 },
    { key: 'otherGreen',   label: 'Partner ↔ Grn',  scale: 0.22, bgInit: 0.90 },
  ];

  function createGoalModel(oracleGoal) {
    const channels = {};
    for (let i = 0; i < GOAL_CHANNELS.length; i++) {
      const c = GOAL_CHANNELS[i];
      channels[c.key] = {
        bgMean: c.bgInit, rewMean: c.bgInit, rewVar: 0.5,
        weight: 0.0, negEvidence: 0.0, angNeedBoost: 0.0,
      };
    }
    return {
      oracleGoal: !!oracleGoal,
      channels,
      rewardCount: 0,
      confidence: oracleGoal ? 1.0 : 0.0,
      inferredLandmark: oracleGoal ? 'oracle' : 'unknown',
      learnedPosW: oracleGoal ? 1.0 : 0.0,
      learnedAngW: oracleGoal ? 1.0 : 0.0,
      learnedPinchW: oracleGoal ? 0.65 : 0.0,
      holdNoRewardTimer: 0,
      rewardSurprises: 0,
    };
  }

  function extractSensoryFeatures(tx, ty, th, ox, oy, greenPad, bluePad, estPinchScore) {
    return {
      tGreenPos:    Math.hypot(tx - greenPad.x, ty - greenPad.y),
      tGreenAng:    Math.abs(wrapAngle(th - greenPad.th)),
      tBluePos:     Math.hypot(tx - bluePad.x, ty - bluePad.y),
      tBlueAng:     Math.abs(wrapAngle(th - bluePad.th)),
      pinchDeficit: 1.0 - clamp(estPinchScore || 0, 0, 1),
      otherGreen:   Math.hypot(ox - greenPad.x, oy - greenPad.y),
    };
  }

  function recomputeGoalWeights(gm) {
    const sampleRamp = clamp(gm.rewardCount / 2.2, 0, 1);
    for (let i = 0; i < GOAL_CHANNELS.length; i++) {
      const def = GOAL_CHANNELS[i];
      const ch = gm.channels[def.key];
      const bg = Math.max(def.scale * 1.4, ch.bgMean);
      const closeness = Math.exp(-(ch.rewMean * ch.rewMean) / (2 * def.scale * def.scale * 1.65));
      const contrast = clamp((bg - ch.rewMean) / Math.max(0.20, bg), 0, 1);
      const tightness = 1.0 / (1.0 + ch.rewVar / (def.scale * def.scale * 1.4));
      const negFactor = 1.0 - 0.85 * ch.negEvidence;
      ch.weight = clamp((closeness * (0.38 + 0.62 * contrast) * tightness * sampleRamp + (ch.angNeedBoost || 0)) * negFactor, 0, 1);
    }

    const wG = gm.channels.tGreenPos.weight;
    const wB = gm.channels.tBluePos.weight;
    gm.learnedPinchW = gm.channels.pinchDeficit.weight;

    if (wG >= wB && wG >= 0.22) {
      gm.inferredLandmark = 'green';
      gm.learnedPosW = wG;
      gm.learnedAngW = gm.channels.tGreenAng.weight;
      gm.confidence = clamp(0.68 * wG + 0.32 * gm.channels.tGreenAng.weight, 0, 1);
    } else if (wB > wG && wB >= 0.22) {
      gm.inferredLandmark = 'blue';
      gm.learnedPosW = wB;
      gm.learnedAngW = gm.channels.tBlueAng.weight;
      gm.confidence = clamp(0.68 * wB + 0.32 * gm.channels.tBlueAng.weight, 0, 1);
    } else {
      gm.inferredLandmark = 'unknown';
      gm.learnedPosW = Math.max(wG, wB);
      gm.learnedAngW = 0;
      gm.confidence = gm.learnedPosW * 0.5;
    }
  }

  function updateGoalModel(agent, view, obs) {
    const gm = agent.goalModel;
    if (gm.oracleGoal) {
      gm.confidence = 1.0;
      gm.inferredLandmark = view.oracleGoalPose ? view.oracleGoalPose.pad : 'green';
      gm.learnedPosW = 1.0;
      gm.learnedAngW = 1.0;
      gm.learnedPinchW = agent.enablePartnerDynamics ? 0.72 : 0.0;
      return;
    }

    const pinchEst = agent.partnerModel.estPinchScore;
    if (obs.reward > 0) {
      const feat = extractSensoryFeatures(
        obs.rewardSnapTx, obs.rewardSnapTy, obs.rewardSnapTh,
        obs.rewardSnapOx, obs.rewardSnapOy,
        obs.prevGreen, obs.prevBlue,
        Math.max(pinchEst, agent.recentPinchPeak)
      );
      gm.rewardCount++;
      gm.holdNoRewardTimer = 0;

      const alpha = gm.rewardCount === 1 ? 1.0 : Math.max(0.28, 1.0 / gm.rewardCount);
      for (let i = 0; i < GOAL_CHANNELS.length; i++) {
        const def = GOAL_CHANNELS[i];
        const ch = gm.channels[def.key];
        const v = feat[def.key];
        if (gm.rewardCount === 1) {
          ch.rewMean = v;
          ch.rewVar = (def.scale * 0.55) * (def.scale * 0.55);
        } else {
          const diff = v - ch.rewMean;
          ch.rewMean = (1 - alpha) * ch.rewMean + alpha * v;
          ch.rewVar = (1 - alpha) * ch.rewVar + alpha * diff * diff;
        }
        if (v < def.scale * 1.15) ch.negEvidence = Math.max(0, ch.negEvidence - 0.45);
      }
      recomputeGoalWeights(gm);
    } else {
      const feat = extractSensoryFeatures(view.tx, view.ty, view.theta, view.ox, view.oy, view.greenPad, view.bluePad, pinchEst);
      for (let i = 0; i < GOAL_CHANNELS.length; i++) {
        const def = GOAL_CHANNELS[i];
        const ch = gm.channels[def.key];
        ch.bgMean = 0.996 * ch.bgMean + 0.004 * feat[def.key];
      }
      if (feat.otherGreen < 0.16 && feat.tGreenPos > 0.25) {
        gm.channels.otherGreen.negEvidence = Math.min(1.0, gm.channels.otherGreen.negEvidence + DT * 0.5);
      }
      if (gm.inferredLandmark === 'green' && feat.tGreenPos < 0.12 && feat.tGreenAng > 0.24) {
        gm.channels.tGreenAng.angNeedBoost = Math.min(0.45, gm.channels.tGreenAng.angNeedBoost + DT * 0.18);
        recomputeGoalWeights(gm);
      } else if (gm.inferredLandmark === 'blue' && feat.tBluePos < 0.12 && feat.tBlueAng > 0.24) {
        gm.channels.tBlueAng.angNeedBoost = Math.min(0.45, gm.channels.tBlueAng.angNeedBoost + DT * 0.18);
        recomputeGoalWeights(gm);
      }

      const est = getEstimatedTargetPose(agent, view);
      if (est && gm.confidence > 0.45) {
        const dEst = Math.hypot(view.tx - est.x, view.ty - est.y);
        const aEst = Math.abs(wrapAngle(view.theta - est.th));
        if (dEst < 0.075 && aEst < 0.20) {
          gm.holdNoRewardTimer += DT;
          if (gm.holdNoRewardTimer > 3.0) {
            gm.rewardSurprises++;
            gm.holdNoRewardTimer = 0;
            if (gm.inferredLandmark === 'green') {
              gm.channels.tGreenPos.negEvidence = Math.min(1.0, gm.channels.tGreenPos.negEvidence + 0.72);
              gm.channels.tGreenAng.negEvidence = Math.min(1.0, gm.channels.tGreenAng.negEvidence + 0.72);
            } else if (gm.inferredLandmark === 'blue') {
              gm.channels.tBluePos.negEvidence = Math.min(1.0, gm.channels.tBluePos.negEvidence + 0.72);
              gm.channels.tBlueAng.negEvidence = Math.min(1.0, gm.channels.tBlueAng.negEvidence + 0.72);
            }
            recomputeGoalWeights(gm);
            agent.boredom = clamp(agent.boredom + 0.50, 0, 1);
          }
        } else {
          gm.holdNoRewardTimer = Math.max(0, gm.holdNoRewardTimer - DT * 0.5);
        }
      }
    }
  }

  function getEstimatedTargetPose(agent, view) {
    const gm = agent.goalModel;
    if (gm.oracleGoal && view.oracleGoalPose) {
      return { x: view.oracleGoalPose.x, y: view.oracleGoalPose.y, th: view.oracleGoalPose.th, posW: 1.0, angW: 1.0 };
    }
    if (gm.inferredLandmark === 'green' && gm.learnedPosW >= 0.22) {
      return { x: view.greenPad.x, y: view.greenPad.y, th: view.greenPad.th, posW: gm.learnedPosW, angW: gm.learnedAngW };
    }
    if (gm.inferredLandmark === 'blue' && gm.learnedPosW >= 0.22) {
      return { x: view.bluePad.x, y: view.bluePad.y, th: view.bluePad.th, posW: gm.learnedPosW, angW: gm.learnedAngW };
    }
    return null;
  }

  function computeAgentInternalCost(agent, view, tx, ty, th) {
    const gm = agent.goalModel;
    if (gm.oracleGoal && view.oracleGoalPose) {
      const dx = tx - view.oracleGoalPose.x, dy = ty - view.oracleGoalPose.y;
      const dth = wrapAngle(th - view.oracleGoalPose.th);
      return dx * dx + dy * dy + 0.18 * dth * dth;
    }
    const wGp = gm.channels.tGreenPos.weight, wGa = gm.channels.tGreenAng.weight;
    const wBp = gm.channels.tBluePos.weight,  wBa = gm.channels.tBlueAng.weight;
    const wSum = wGp + wBp;
    if (wSum < 0.18) return 1.0;

    let cost = 0;
    if (wGp > 0.08) {
      const dx = tx - view.greenPad.x, dy = ty - view.greenPad.y;
      const dth = wrapAngle(th - view.greenPad.th);
      cost += wGp * (dx * dx + dy * dy + (0.04 + 0.14 * wGa) * dth * dth);
    }
    if (wBp > 0.08) {
      const dx = tx - view.bluePad.x, dy = ty - view.bluePad.y;
      const dth = wrapAngle(th - view.bluePad.th);
      cost += wBp * (dx * dx + dy * dy + (0.04 + 0.14 * wBa) * dth * dth);
    }
    return cost / wSum;
  }

  // ==================== Agent Creation ====================
  function createAgent(opts) {
    opts = opts || {};
    const id = opts.id || 0;
    const rng = mulberry32(opts.seed || (id === 0 ? 777 : 1337));
    const enableMultiSlot = opts.enableMultiSlot !== false;
    const enablePartnerDynamics = opts.enablePartnerDynamics !== false;
    const enablePartnerAvoidance = opts.enablePartnerAvoidance !== false && enablePartnerDynamics;
    const enableCoupling = !!opts.enableCoupling && enablePartnerDynamics;

    const agent = {
      id,
      name: id === 0 ? 'Agent A' : 'Agent B',
      color: id === 0 ? '#06b6d4' : '#f43f5e',
      rng,
      enableFocus: opts.enableFocus !== false,
      enableBoredom: opts.enableBoredom !== false,
      enableFrustration: opts.enableFrustration !== false,
      enableReconsolidation: opts.enableReconsolidation !== false,
      enableMultiSlot,
      fastSingleSlot: !enableMultiSlot,
      enablePartnerDynamics,
      enablePartnerAvoidance,
      enableCoupling,
      couplingTrust: enableCoupling ? 1.0 : 0.0,
      couplingRole: enableCoupling ? 'seeking' : 'none',
      waitTimer: 0,
      regripTimer: 0,
      partnerStallTimer: 0,
      handSignal: createHandSignal(),
      goalModel: createGoalModel(!!opts.oracleGoal),
      partnerModel: createPartnerModel(),

      maxSlots: enableMultiSlot ? (opts.maxSlots || 6) : 1,
      slots: [createSlot(1, 0)],
      nextSlotId: 2,
      activeSlotIdx: 0,
      lastSettledSlotId: 1,

      estInContact: false,
      estFx: 0, estFy: 0, estFMag: 0,
      recentPinchPeak: 0,

      bumpGrid: new Float32Array(GRID_N * GRID_N),
      mappedSolidCells: 0,
      totalBumps: 0,
      affordances: [],
      nextAffId: 1,
      maxAffordances: 14,
      ltmCount: 0,

      // Modulator Quartet
      surprise: 0, effSurprise: 0, contactSurprise: 0,
      boredom: 0, focus: 0, frustration: 0, frustTimer: 0,
      episodeBestCost: Infinity, episodeBestIoU: 0,
      joltEscape: null, joltEscapes: 0, frustRecons: 0,

      prevAngErr: 0, prevPosErrX: 0, prevPosErrY: 0,
      minGoalCostSeen: Infinity, overshootCooldown: 0, overshootCount: 0,
      nearGoalContacts: 0, wasInContact: false,
      boredomInhibitingFocus: false, motorGainScale: 1.0,

      reconsolidating: false, reconsolidations: 0, spawns: 0, recalls: 0,
      bestPoseCostWindow: Infinity, prevPoseCost: Infinity, progressTimer: 0,
      lastTtx: 0, lastTty: 0, lastTth: 0, lastGoalKey: '',

      behaviorMode: 'poke',
      pokeAngle: rng() * Math.PI * 2,
      pokePhase: 'outer',
      pokeTimer: 0,
      pokeOffset: 0,
      pokeHistory: [],

      chosenAffIdx: -1,
      chosenAngle: 0,
      chosenStrength: 0,
      chosenTangCarry: 0, // Tangential carry velocity/force during bimanual pinch!
      pinchPlanActive: false,
      plannedPath: [],
      planCounter: id * 2, // Natural slight phase stagger so both don't replan on identical tick
      probePhase: id * 1.7,

      modeText: 'Exploring workspace & partner...',
      predictedEndPose: null,
      blendedModel: null,
    };
    agent.blendedModel = blendModel(agent);
    return agent;
  }

  function blendModel(agent) {
    if (agent.slots.length === 1) {
      const s = agent.slots[0];
      return {
        Bx: s.Bx.slice(), By: s.By.slice(), muX: s.muX, muY: s.muY, muW: s.muW, dXw: s.dXw, dYw: s.dYw,
        Gx: s.Gx.slice(), Gy: s.Gy.slice(), Gw: s.Gw.slice(), PG: s.PG.slice(),
        precisionBias: s.precisionBias,
      };
    }
    const out = { Bx:[0,0], By:[0,0], muX:0, muY:0, muW:0, dXw:0, dYw:0, Gx:[0,0,0], Gy:[0,0,0], Gw:[0,0,0], PG:[0,0,0,0,0,0,0,0,0], precisionBias:0 };
    let wSum = 0;
    for (let i = 0; i < agent.slots.length; i++) {
      const s = agent.slots[i], w = s.resp; wSum += w;
      out.Bx[0]+=w*s.Bx[0]; out.Bx[1]+=w*s.Bx[1]; out.By[0]+=w*s.By[0]; out.By[1]+=w*s.By[1];
      out.muX+=w*s.muX; out.muY+=w*s.muY; out.muW+=w*s.muW; out.dXw+=w*s.dXw; out.dYw+=w*s.dYw;
      out.precisionBias += w * s.precisionBias;
      for (let k=0;k<3;k++){ out.Gx[k]+=w*s.Gx[k]; out.Gy[k]+=w*s.Gy[k]; out.Gw[k]+=w*s.Gw[k]; }
      for (let k=0;k<9;k++) out.PG[k]+=w*s.PG[k];
    }
    if (wSum > 1e-6) {
      const inv = 1/wSum;
      out.Bx[0]*=inv; out.Bx[1]*=inv; out.By[0]*=inv; out.By[1]*=inv;
      out.muX*=inv; out.muY*=inv; out.muW*=inv; out.dXw*=inv; out.dYw*=inv;
      out.precisionBias *= inv;
      for (let k=0;k<3;k++){ out.Gx[k]*=inv; out.Gy[k]*=inv; out.Gw[k]*=inv; }
      for (let k=0;k<9;k++) out.PG[k]*=inv;
    }
    return out;
  }

  // ==================== Affordance Discovery (STM -> LTM) ====================
  function updateAffordances(agent, view, obs, kin, prevCost, curCost) {
    const affs = agent.affordances;
    if (kin.active && !obs.hitWall) {
      const fMag = kin.fMag;
      const tAccel = Math.hypot(obs.obsTaLocX, obs.obsTaLocY) + 0.25 * Math.abs(obs.obsAlpha);
      // Accept contact spots when T accelerates, when cleanly opposing partner in a pinch, or when partner holds block steady!
      const partnerHolding = !!(agent.enableCoupling && view.partnerSignal && view.partnerSignal.inContact);
      if (fMag > 0.55 && (tAccel > 0.25 || agent.partnerModel.estPinchScore > 0.30 || partnerHolding || obs.coachedStep)) {
        const nx = -kin.fx / fMag, ny = -kin.fy / fMag;
        const rx = clamp(obs.plx - nx * (R_PUSH + 0.004), -0.48, 0.48);
        const ry = clamp(obs.ply - ny * (R_PUSH + 0.004), -0.48, 0.48);

        let matchIdx = -1, bestMatchDist = 1e9;
        for (let i = 0; i < affs.length; i++) {
          const a = affs[i];
          const d = Math.hypot(a.rx - rx, a.ry - ry);
          if (d < 0.145 && (a.nx * nx + a.ny * ny) > 0.70 && d < bestMatchDist) {
            bestMatchDist = d; matchIdx = i;
          }
        }
        const helpedGoal = (agent.goalModel.confidence >= 0.25) && (curCost < prevCost - 0.0005);
        const pinchedHere = agent.partnerModel.estPinchScore > 0.35;
        if (matchIdx >= 0) {
          const a = affs[matchIdx];
          const alpha = a.strength >= 0.65 ? 0.015 : 0.08;
          a.rx = (1 - alpha) * a.rx + alpha * rx; a.ry = (1 - alpha) * a.ry + alpha * ry;
          const nnx = (1 - alpha) * a.nx + alpha * nx, nny = (1 - alpha) * a.ny + alpha * ny;
          const nl = Math.hypot(nnx, nny) || 1;
          a.nx = nnx / nl; a.ny = nny / nl;
          a.sx = a.rx + a.nx * (R_PUSH + 0.085); a.sy = a.ry + a.ny * (R_PUSH + 0.085);
          a.lastUsedAt = view.time; a.uses++;
          if (helpedGoal || obs.reward > 0 || pinchedHere) {
            a.helpfulUses++;
            a.strength = Math.min(1.0, a.strength + (pinchedHere ? 0.030 : 0.024));
            if (pinchedHere) a.pinchUses = (a.pinchUses || 0) + 1;
          } else if (a.strength < 0.60) {
            a.strength = Math.min(0.60, a.strength + 0.004);
          }
        } else if (affs.length < agent.maxAffordances) {
          affs.push({
            id: agent.nextAffId++, rx, ry, nx, ny,
            sx: rx + nx * (R_PUSH + 0.085), sy: ry + ny * (R_PUSH + 0.085),
            strength: obs.coachedStep ? 0.52 : 0.34,
            uses: 1, helpfulUses: helpedGoal ? 1 : 0, pinchUses: pinchedHere ? 1 : 0,
            recentVisits: 0, createdAt: view.time, lastUsedAt: view.time,
          });
        }
      }
    }
    let ltm = 0;
    for (let i = affs.length - 1; i >= 0; i--) {
      const a = affs[i];
      a.recentVisits *= 0.992;
      if (a.strength >= 0.65) ltm++;
      else if (view.time - a.lastUsedAt > 14.0) {
        a.strength -= DT * 0.010;
        if (a.strength < 0.08 && affs.length > 3) {
          affs.splice(i, 1);
          if (agent.chosenAffIdx === i) agent.chosenAffIdx = -1;
          else if (agent.chosenAffIdx > i) agent.chosenAffIdx--;
        }
      }
    }
    agent.ltmCount = ltm;
  }

  // ==================== Focus / Fine-Motor Homeostasis ====================
  function updateFocusModulator(agent, view, obs, kin, curCost, tMove, estTarget) {
    if (!estTarget || !agent.enableFocus) {
      agent.focus = 0; agent.motorGainScale = 1.0; agent.boredomInhibitingFocus = false;
      return;
    }

    const dist = Math.hypot(view.tx - estTarget.x, view.ty - estTarget.y);
    const angErr = wrapAngle(view.theta - estTarget.th);
    const posErrX = view.tx - estTarget.x, posErrY = view.ty - estTarget.y;
    const estIoU = estimateLearnedGridOverlap(agent, view.tx, view.ty, view.theta, estTarget.x, estTarget.y, estTarget.th);
    const inOvershootZone = (dist < 0.28 && Math.abs(angErr) < 0.72) || estIoU >= 0.36;
    const stayFocusedZone = (dist < 0.34 && Math.abs(angErr) < 0.85) || estIoU >= 0.30;
    const activeSlot = agent.slots[agent.activeSlotIdx];

    if (agent.overshootCooldown > 0) agent.overshootCooldown = Math.max(0, agent.overshootCooldown - DT);
    if (inOvershootZone && kin.active && !agent.wasInContact) agent.nearGoalContacts++;
    agent.wasInContact = kin.active;

    let overshotNow = false;
    if (inOvershootZone && agent.overshootCooldown <= 0) {
      const angFlipped = (agent.prevAngErr * angErr < 0) && Math.abs(agent.prevAngErr) > 0.035 && Math.abs(angErr) > 0.030;
      const posDot = posErrX * agent.prevPosErrX + posErrY * agent.prevPosErrY;
      const posFlipped = posDot < -0.0005 && Math.hypot(agent.prevPosErrX, agent.prevPosErrY) > 0.025;
      const closeBounce = estIoU >= 0.42 && agent.minGoalCostSeen < 0.025 && (curCost > agent.minGoalCostSeen + 0.006);
      if (angFlipped || posFlipped || closeBounce) {
        overshotNow = true; agent.overshootCount++; agent.overshootCooldown = 0.45;
        if (closeBounce) agent.minGoalCostSeen = curCost;
      }
    }

    if (curCost < agent.minGoalCostSeen) agent.minGoalCostSeen = curCost;
    agent.prevAngErr = angErr; agent.prevPosErrX = posErrX; agent.prevPosErrY = posErrY;
    agent.boredomInhibitingFocus = false;

    if (obs.scored) {
      if (activeSlot) activeSlot.precisionBias = clamp(0.75 * activeSlot.precisionBias + 0.25 * Math.min(0.50, agent.focus), 0, 0.50);
      agent.focus = 0;
    } else if (!stayFocusedZone) {
      agent.focus = Math.max(0, agent.focus - DT * 1.6);
    } else {
      const inCloseZone = (dist < 0.18 && Math.abs(angErr) < 0.48) || estIoU >= 0.42;
      const learnedFloor = (inCloseZone && activeSlot) ? activeSlot.precisionBias : 0;
      if (agent.focus < learnedFloor && agent.boredom < 0.28) agent.focus = Math.min(learnedFloor, agent.focus + DT * 0.65);
      if (overshotNow) {
        agent.focus = clamp(agent.focus + 0.34, 0, 1);
        if (activeSlot) activeSlot.precisionBias = clamp(activeSlot.precisionBias + 0.03, 0, 0.50);
      }
      if (estIoU >= 0.48 && (agent.nearGoalContacts >= 2 || agent.partnerModel.estPinchScore > 0.40) && agent.boredom < 0.28) {
        agent.focus = clamp(agent.focus + DT * 0.22, 0, 0.85);
      }
      if (agent.enableBoredom && agent.boredom > 0.22 && agent.focus > 0.05) {
        agent.boredomInhibitingFocus = true;
        agent.focus = Math.max(0, agent.focus - DT * 1.25 * agent.boredom);
      }
    }
    agent.motorGainScale = 1.0 / (1.0 + 1.5 * agent.focus);
  }

  // ==================== Agent Learning Step ====================
  function learnAgent(agent, view, obs) {
    const kin = estimateKinematicContact(agent, obs);
    agent.estInContact = kin.active;
    agent.estFx = kin.fx; agent.estFy = kin.fy; agent.estFMag = kin.fMag;

    const estTargetPre = getEstimatedTargetPose(agent, view);
    updatePartnerModel(agent, view, obs, kin, estTargetPre);
    agent.recentPinchPeak = Math.max(agent.recentPinchPeak * 0.985, agent.partnerModel.estPinchScore);

    updateGoalModel(agent, view, obs);
    updateLearnedBumpGrid(agent, obs, kin);

    const estTarget = getEstimatedTargetPose(agent, view);
    const curCost = computeAgentInternalCost(agent, view, view.tx, view.ty, view.theta);
    const prevCost = Number.isFinite(agent.prevPoseCost) ? agent.prevPoseCost : curCost;
    updateAffordances(agent, view, obs, kin, prevCost, curCost);
    agent.prevPoseCost = curCost;

    // Soft-MOSAIC SE(2) Dynamics
    const slots = agent.slots;
    let minErr = Infinity;
    const pmForSlots = agent.enablePartnerDynamics ? agent.partnerModel : null;
    for (let i = 0; i < slots.length; i++) {
      const s = slots[i], e = predictSlotErrors(s, obs, kin, pmForSlots);
      let stepErr = null;
      if (e.errEff != null) { const c = Math.min(e.errEff, 5); s.effErrSmooth = 0.86*s.effErrSmooth + 0.14*c; stepErr = c*0.45; }
      if (e.errContact != null) { const c = Math.min(e.errContact, 6); s.contactErrSmooth = 0.85*s.contactErrSmooth + 0.15*c; stepErr = stepErr != null ? Math.max(stepErr, c) : c; }
      else if (e.errFree != null) { const c = Math.min(e.errFree, 3.5); s.contactErrSmooth = 0.94*s.contactErrSmooth + 0.06*c; if (stepErr == null) stepErr = c*0.5; }
      if (stepErr != null) s.errSmooth = 0.85*s.errSmooth + 0.15*stepErr;
      const sc = 0.55*s.effErrSmooth + s.contactErrSmooth;
      if (sc < minErr) minErr = sc;
    }

    if (slots.length === 1) { slots[0].resp = 1.0; agent.activeSlotIdx = 0; }
    else {
      let sumExp = 0; const exps = new Array(slots.length);
      for (let i = 0; i < slots.length; i++) {
        exps[i] = Math.exp(-(0.55*slots[i].effErrSmooth + slots[i].contactErrSmooth - minErr) / 0.36);
        sumExp += exps[i];
      }
      let topIdx = 0, topResp = -1, rSum = 0;
      for (let i = 0; i < slots.length; i++) {
        slots[i].resp = 0.80*slots[i].resp + 0.20*(exps[i]/sumExp);
        rSum += slots[i].resp;
        if (slots[i].resp > topResp) { topResp = slots[i].resp; topIdx = i; }
      }
      for (let i = 0; i < slots.length; i++) slots[i].resp /= rSum;
      agent.activeSlotIdx = topIdx;
      const settled = slots[topIdx];
      if (settled.resp > 0.65 && settled.id !== agent.lastSettledSlotId) {
        if (settled.maturity > 0.55 && view.time - settled.createdAt > 4.0) agent.recalls++;
        agent.lastSettledSlotId = settled.id;
      }
    }

    const active = slots[agent.activeSlotIdx];
    agent.effSurprise = 0.88*agent.effSurprise + 0.12*clamp((active.effErrSmooth - 0.35)/2.2, 0, 1);
    agent.contactSurprise = 0.85*agent.contactSurprise + 0.15*clamp((active.contactErrSmooth - 0.45)/2.3, 0, 1);
    agent.surprise = 0.88*agent.surprise + 0.12*Math.max(agent.effSurprise, agent.contactSurprise);

    const tMove = Math.hypot(view.tx - agent.lastTtx, view.ty - agent.lastTty) + 0.25*Math.abs(wrapAngle(view.theta - agent.lastTth));
    agent.lastTtx = view.tx; agent.lastTty = view.ty; agent.lastTth = view.theta;

    if (!agent.enableBoredom) {
      agent.boredom = 0; agent.progressTimer = 0;
    } else {
      if (curCost > agent.bestPoseCostWindow) agent.bestPoseCostWindow += (curCost - agent.bestPoseCostWindow) * DT * 0.22;
      if (curCost < agent.bestPoseCostWindow - 0.008) {
        agent.bestPoseCostWindow = curCost; agent.progressTimer = 0; agent.boredom = Math.max(0, agent.boredom - DT*0.75);
      } else if (agent.behaviorMode === 'poke') { agent.progressTimer = 0; }
      else {
        agent.progressTimer += DT;
        if (agent.progressTimer > 1.7) agent.boredom = clamp(agent.boredom + DT*(tMove < 0.0020 ? 0.42 : 0.22), 0, 1);
        else agent.boredom = Math.max(0, agent.boredom - DT*0.08);
      }
    }

    updateFocusModulator(agent, view, obs, kin, curCost, tMove, estTarget);

    // Non-foolable Frustration (also breaks symmetric deadlocks with staggered threshold per agent!)
    if (agent.enableFrustration) {
      if (!estTarget || obs.scored) {
        agent.frustration = 0; agent.frustTimer = 0; agent.joltEscape = null;
      } else {
        const estIoU = estimateLearnedGridOverlap(agent, view.tx, view.ty, view.theta, estTarget.x, estTarget.y, estTarget.th);
        if (!Number.isFinite(agent.episodeBestCost)) {
          agent.episodeBestCost = curCost; agent.episodeBestIoU = estIoU;
        }
        const trueBreakthrough = (curCost < agent.episodeBestCost - 0.015) || (estIoU > agent.episodeBestIoU + 0.065);
        if (trueBreakthrough) {
          agent.episodeBestCost = Math.min(agent.episodeBestCost, curCost);
          agent.episodeBestIoU = Math.max(agent.episodeBestIoU, estIoU);
          agent.frustTimer = 0;
          agent.frustration = Math.max(0, agent.frustration - DT * 0.90);
        } else if (agent.joltEscape) {
          const je = agent.joltEscape;
          je.timer -= DT;
          if (kin.active && kin.fMag > 0.55) je.contactTime += DT;
          if (je.contactTime >= je.joltDur || je.timer <= 0 || estIoU >= 0.78) {
            agent.joltEscape = null;
            agent.frustration = 0.12; agent.frustTimer = 0;
            agent.episodeBestCost = curCost; agent.episodeBestIoU = estIoU;
            agent.bestPoseCostWindow = curCost; agent.progressTimer = 0;
            agent.boredom = Math.max(0, agent.boredom - 0.30);
          }
        } else if (agent.behaviorMode !== 'poke') {
          // Slight natural individuality in deadlock patience so agents break ties cleanly!
          const deadlockBoost = (kin.active && tMove < 0.0012) ? 1.55 : 1.0;
          agent.frustTimer += DT * deadlockBoost;
          const waitLim = agent.id === 0 ? 11.5 : 14.5;
          if (agent.frustTimer > waitLim) {
            agent.frustration = clamp(agent.frustration + DT * 0.18, 0, 1);
          } else {
            agent.frustration = Math.max(0, agent.frustration - DT * 0.04);
          }
        }
      }
    }

    // Reconsolidation & Slot Spawning
    const wasRecon = agent.reconsolidating;
    agent.reconsolidating = false;
    if (agent.enableReconsolidation && !agent.fastSingleSlot) {
      if ((active.maturity > 0.35 && agent.boredom > 0.42 && agent.surprise > 0.28) ||
          (active.maturity > 0.55 && agent.frustration > 0.55 && agent.surprise > 0.36)) {
        agent.reconsolidating = true;
        if (!wasRecon && active.maturity > 0.55) { active.reconsolidationCount++; agent.reconsolidations++; }
        active.maturity = Math.max(0.22, active.maturity - DT*0.9);
        active.PG[0] = Math.max(active.PG[0], 2.2); active.PG[4] = Math.max(active.PG[4], 2.2); active.PG[8] = Math.max(active.PG[8], 14.0);
      }
    }

    if (agent.enableMultiSlot && slots.length < agent.maxSlots) {
      let allConfusedAndMature = true, anyImmature = false;
      for (let i = 0; i < slots.length; i++) {
        if (slots[i].maturity < 0.62 || slots[i].contactObs < 45) anyImmature = true;
        if (Math.max(slots[i].effErrSmooth*0.85, slots[i].contactErrSmooth) < 1.15) allConfusedAndMature = false;
      }
      if (!anyImmature && allConfusedAndMature && agent.surprise > 0.48) {
        const fresh = createSlot(agent.nextSlotId++, view.time);
        fresh.resp = 0.85; fresh.errSmooth = 0.35; fresh.effErrSmooth = 0.30; fresh.contactErrSmooth = 0.35;
        for (let i = 0; i < slots.length; i++) slots[i].resp *= 0.15;
        slots.push(fresh); agent.activeSlotIdx = slots.length - 1; agent.lastSettledSlotId = fresh.id; agent.spawns++;
      }
    }

    for (let i = 0; i < slots.length; i++) {
      const s = slots[i], isRec = agent.reconsolidating && i === agent.activeSlotIdx;
      updateSlot(s, obs, kin, s.resp, isRec, agent.fastSingleSlot, pmForSlots);
      if (!agent.fastSingleSlot && !isRec && s.resp > 0.55 && s.effErrSmooth < 0.88 && s.contactErrSmooth < 1.05 && s.effObs > 24 && s.contactObs > 28) {
        s.maturity = Math.min(1.0, s.maturity + DT*0.24);
      }
    }
    if (slots.length > 2) {
      for (let i = 0; i < slots.length; i++) {
        if (slots[i].maturity < 0.7) continue;
        for (let j = i + 1; j < slots.length; j++) {
          if (slots[j].maturity < 0.7) continue;
          if (slotModelDistance(slots[i], slots[j]) < 0.42) {
            slots[i].resp = Math.min(1, slots[i].resp + slots[j].resp);
            slots.splice(j, 1);
            if (agent.activeSlotIdx >= slots.length) agent.activeSlotIdx = i;
            break;
          }
        }
      }
    }
    agent.blendedModel = blendModel(agent);

    // Online Coupling Trust Gate: verify partner's physical behavior matches its broadcast intent!
    if (agent.enableCoupling) {
      const pSig = view.partnerSignal;
      const pm = agent.partnerModel;
      const pSpd = Math.hypot(view.ovx, view.ovy);
      const pDistT = Math.hypot(obs.olx, obs.oly);
      let pMismatch = pm.partnerSurprise > 0.44;
      if (pSig && pSig.hasSpot) {
        const dClaim = Math.hypot(obs.olx - pSig.rx, obs.oly - pSig.ry);
        if (dClaim > 0.34 && pSpd < 0.045) agent.partnerStallTimer += DT;
        else agent.partnerStallTimer = Math.max(0, agent.partnerStallTimer - DT * 2.0);
        if (agent.partnerStallTimer > 2.4) pMismatch = true;
      } else if (pSpd < 0.03 && pDistT > 0.56) {
        agent.partnerStallTimer += DT;
        if (agent.partnerStallTimer > 2.8) pMismatch = true;
      } else {
        agent.partnerStallTimer = Math.max(0, agent.partnerStallTimer - DT * 2.0);
      }

      if (pMismatch) {
        agent.couplingTrust = Math.max(0.0, agent.couplingTrust - DT * 0.55);
      } else {
        agent.couplingTrust = Math.min(1.0, agent.couplingTrust + DT * 0.28);
      }
      if (agent.regripTimer > 0) agent.regripTimer = Math.max(0, agent.regripTimer - DT);
    }

    // Detect new trial / pad move
    const goalKey = view.greenPad.x.toFixed(2) + ',' + view.greenPad.y.toFixed(2) + ',' + view.bluePad.x.toFixed(2);
    if (obs.scored || goalKey !== agent.lastGoalKey) {
      resetAgentForNewTrial(agent, view);
    }
  }

  function resetAgentForNewTrial(agent, view) {
    const curCost = computeAgentInternalCost(agent, view, view.tx, view.ty, view.theta);
    agent.lastGoalKey = view.greenPad.x.toFixed(2) + ',' + view.greenPad.y.toFixed(2) + ',' + view.bluePad.x.toFixed(2);
    agent.bestPoseCostWindow = curCost;
    agent.minGoalCostSeen = curCost;
    agent.episodeBestCost = curCost;
    agent.episodeBestIoU = 0;
    agent.nearGoalContacts = 0;
    agent.progressTimer = 0;
    agent.recentPinchPeak = 0;
    agent.boredom = Math.max(0, agent.boredom - 0.5);
    agent.focus = Math.max(0, agent.focus * 0.25);
    agent.frustration = 0;
    agent.frustTimer = 0;
    agent.joltEscape = null;
    agent.waitTimer = 0;
    agent.regripTimer = 0;
    for (let i = 0; i < agent.affordances.length; i++) agent.affordances[i].recentVisits = 0;
    agent.prevPoseCost = curCost;
  }

  // ==================== Coupled Bimanual Forward Rollout & Planner ====================
  function simulateBimanualPush(view, model, aff, angOff, fMag, partnerPred, pinchLiftEst, horizonSteps) {
    const pushAng = Math.atan2(-aff.ny, -aff.nx) + angOff;
    const myFx = Math.cos(pushAng) * fMag, myFy = Math.sin(pushAng) * fMag;
    const myTau0 = aff.rx * myFy - aff.ry * myFx;

    let fx = myFx, fy = myFy, tau0 = myTau0;
    let isPinchSim = false;
    let mobBoost = 1.0;

    if (partnerPred) {
      // Check if our chosen affordance opposes the partner's side -> force-closure pinch!
      const pNormalDot = aff.nx * (-partnerPred.inX) + aff.ny * (-partnerPred.inY);
      if (pNormalDot < -0.30) {
        isPinchSim = true;
        // Include partner's predicted wrench + learned pinch mobility gain!
        fx += partnerPred.fx * 0.85;
        fy += partnerPred.fy * 0.85;
        tau0 += partnerPred.tau0 * 0.85;
        mobBoost = clamp(pinchLiftEst, 1.0, 2.0);
      } else if (partnerPred.touching) {
        fx += partnerPred.fx * 0.55;
        fy += partnerPred.fy * 0.55;
        tau0 += partnerPred.tau0 * 0.55;
      }
    }

    let tx = view.tx, ty = view.ty, th = view.theta;
    let vxL = Math.cos(th) * view.tvx + Math.sin(th) * view.tvy;
    let vyL = -Math.sin(th) * view.tvx + Math.cos(th) * view.tvy;
    let om = view.omega;
    const subDt = 0.065, Gx = model.Gx, Gy = model.Gy, Gw = model.Gw;
    const cAx = (Gx[0]*fx + Gx[1]*fy + Gx[2]*tau0) * mobBoost;
    const cAy = (Gy[0]*fx + Gy[1]*fy + Gy[2]*tau0) * mobBoost;
    const cAl = (Gw[0]*fx + Gw[1]*fy + Gw[2]*tau0) * mobBoost;
    const activeSteps = Math.ceil(horizonSteps * 0.75);
    const dragScale = isPinchSim ? 0.85 : 1.0;

    for (let s = 0; s < horizonSteps; s++) {
      const ap = s < activeSteps ? 1 : 0;
      vxL += (ap*cAx - model.muX*dragScale*vxL + model.dXw*om)*subDt;
      vyL += (ap*cAy - model.muY*dragScale*vyL + model.dYw*om)*subDt;
      om = clamp(om + (ap*cAl - model.muW*dragScale*om)*subDt, -7, 7);
      const ct = Math.cos(th), st = Math.sin(th);
      tx += (ct*vxL - st*vyL)*subDt;
      ty += (st*vxL + ct*vyL)*subDt;
      th = wrapAngle(th + om*subDt);
    }
    const ctF = Math.cos(th), stF = Math.sin(th);
    return { tx, ty, th, tvx: ctF*vxL - stF*vyL, tvy: stF*vxL + ctF*vyL, omega: om, fx: myFx, fy: myFy, tau0: myTau0, isPinchSim };
  }

  function startCuriousPoke(agent, view, towardNearSide) {
    agent.behaviorMode = 'poke'; agent.pokePhase = 'outer'; agent.pokeTimer = 2.0;
    agent.boredom = Math.max(0.15, agent.boredom * 0.35);
    const affs = agent.affordances;
    const ct = Math.cos(view.theta), st = Math.sin(view.theta);
    const olx = ct * (view.ox - view.tx) + st * (view.oy - view.ty);
    const oly = -st * (view.ox - view.tx) + ct * (view.oy - view.ty);
    const partnerAng = Math.atan2(oly, olx);

    if (towardNearSide) {
      const plx = ct * (view.px - view.tx) + st * (view.py - view.ty);
      const ply = -st * (view.px - view.tx) + ct * (view.py - view.ty);
      let curSideAng = Math.atan2(ply, plx);
      // If partner-aware and too close to partner's side, prefer opposite side for pinch discovery!
      if (agent.enablePartnerDynamics && Math.abs(wrapAngle(curSideAng - partnerAng)) < 0.75) {
        curSideAng = wrapAngle(partnerAng + Math.PI + (agent.rng() - 0.5) * 0.5);
      }
      agent.pokeAngle = wrapAngle(curSideAng + (agent.rng() - 0.5) * 0.45);
      agent.pokeOffset = (agent.rng() * 2 - 1) * 0.14;
      agent.pokePhase = Math.hypot(plx, ply) < 0.62 ? 'inward' : 'outer';
      return;
    }

    let bestAng = agent.rng()*Math.PI*2, bestOff = (agent.rng()*2-1)*0.16, bestNov = -Infinity;
    for (let k = 0; k < 16; k++) {
      const ang = (k/16)*Math.PI*2 + (agent.rng()-0.5)*0.25, off = (agent.rng()*2-1)*0.18;
      let minD = Math.PI;
      for (let i = 0; i < affs.length; i++) { const d = Math.abs(wrapAngle(ang - Math.atan2(affs[i].sy, affs[i].sx))); if (d < minD) minD = d; }
      let recentPen = 0;
      for (let i = 0; i < agent.pokeHistory.length; i++) { const d = Math.abs(wrapAngle(ang - agent.pokeHistory[i])); if (d < 0.55) recentPen += (0.55 - d); }
      const ox = Math.cos(ang)*0.52, oy = Math.sin(ang)*0.52;
      const wx = view.tx + ct*ox - st*oy, wy = view.ty + st*ox + ct*oy;
      const wallPen = (Math.abs(wx) > ARENA_X-R_PUSH-0.04 || Math.abs(wy) > ARENA_Y-R_PUSH-0.04) ? -3 : 0;
      const partnerBonus = agent.enablePartnerDynamics ? (Math.abs(wrapAngle(ang - partnerAng)) * 0.35) : 0;
      const nov = minD - 0.7*recentPen + wallPen + partnerBonus + agent.rng()*0.15;
      if (nov > bestNov) { bestNov = nov; bestAng = ang; bestOff = off; }
    }
    agent.pokeAngle = bestAng; agent.pokeOffset = bestOff;
    agent.pokeHistory.push(bestAng); if (agent.pokeHistory.length > 8) agent.pokeHistory.shift();
  }

  function startTargetedAntipodalPoke(agent, view, targetNx, targetNy, anchorRx, anchorRy) {
    agent.behaviorMode = 'poke';
    agent.pokePhase = 'outer';
    agent.pokeTimer = 2.0;
    agent.boredom = Math.max(0.15, agent.boredom * 0.35);
    const ang = Math.atan2(targetNy, targetNx);
    const tangX = -targetNy, tangY = targetNx;
    const off = clamp(anchorRx * tangX + anchorRy * tangY, -0.18, 0.18);
    agent.pokeAngle = ang;
    agent.pokeOffset = off;
    const ct = Math.cos(view.theta), st = Math.sin(view.theta);
    const plx = ct * (view.px - view.tx) + st * (view.py - view.ty);
    const ply = -st * (view.px - view.tx) + ct * (view.py - view.ty);
    const curAng = Math.atan2(ply, plx);
    if (Math.abs(wrapAngle(curAng - ang)) < 0.45 && Math.hypot(plx, ply) < 0.65) {
      agent.pokePhase = 'inward';
    }
  }

  function updateHandSignal(agent, view, phase, isAnchor, commitScore, aff, ready, twist, estIoU) {
    const hs = agent.handSignal;
    hs.active = agent.enableCoupling && agent.couplingTrust > 0.35;
    hs.phase = phase;
    hs.isAnchor = !!isAnchor;
    hs.commitScore = commitScore || 0;
    hs.hasSpot = !!aff;
    if (aff) {
      hs.rx = aff.rx; hs.ry = aff.ry; hs.nx = aff.nx; hs.ny = aff.ny;
    }
    hs.ready = !!ready;
    hs.inContact = !!agent.estInContact;
    hs.twistLx = twist ? twist.vx : 0;
    hs.twistLy = twist ? twist.vy : 0;
    hs.twistW  = twist ? twist.w  : 0;
    hs.goalConf = agent.goalModel.confidence;
    hs.estIoU = estIoU || 0;
    hs.stalled = agent.regripTimer > 0 || agent.boredom > 0.72 || agent.frustration > 0.75;
  }

  function computeDesiredTwistLocal(agent, view, estTarget) {
    if (!estTarget) return { vx: 0, vy: 0, w: 0 };
    const ct = Math.cos(view.theta), st = Math.sin(view.theta);
    const gxL = ct * (estTarget.x - view.tx) + st * (estTarget.y - view.ty);
    const gyL = -st * (estTarget.x - view.tx) + ct * (estTarget.y - view.ty);
    const dTh = wrapAngle(estTarget.th - view.theta);
    const tvLx = ct * view.tvx + st * view.tvy;
    const tvLy = -st * view.tvx + ct * view.tvy;
    const dist = Math.hypot(gxL, gyL);
    const fFocus = agent.enableFocus ? agent.focus : 0;
    const inLanding = dist < 0.16 && Math.abs(dTh) < 0.36;
    const fineDamp = dist < 0.22 ? clamp(0.95 - 0.32 * fFocus, 0.50, 0.95) : 1.0;
    const kp = inLanding ? 2.65 * fineDamp : 3.15 * fineDamp;
    const kd = inLanding ? 0.58 : 0.26;
    const kw = inLanding ? 3.50 * fineDamp : 4.20 * fineDamp;
    const kdw = inLanding ? 0.54 : 0.28;
    const maxV = inLanding ? 0.48 : 0.88;
    const maxW = inLanding ? 1.55 : 2.50;
    const vx = clamp(gxL * kp - tvLx * kd, -maxV, maxV);
    const vy = clamp(gyL * kp - tvLy * kd, -maxV, maxV);
    const w  = clamp(dTh * kw - view.omega * kdw, -maxW, maxW);
    return { vx, vy, w };
  }

  // Minimal Shared-Bus Collaborative Antipodal Grasp Planner (0 shape/contact/pinch oracles!)
  function planCoupledGrasp(agent, view, estTarget, estIoU) {
    const affs = agent.affordances;
    const pSig = view.partnerSignal;
    const ct = Math.cos(view.theta), st = Math.sin(view.theta);
    const plx = ct * (view.px - view.tx) + st * (view.py - view.ty);
    const ply = -st * (view.px - view.tx) + ct * (view.py - view.ty);
    const olx = ct * (view.ox - view.tx) + st * (view.oy - view.ty);
    const oly = -st * (view.ox - view.tx) + ct * (view.oy - view.ty);
    const pAng = Math.atan2(ply, plx);
    const dMeT = Math.hypot(plx, ply);
    const twist = computeDesiredTwistLocal(agent, view, estTarget);

    // Goal direction in T-local frame (used to pick grasp axes that carry cleanly!)
    const gxL = ct * (estTarget.x - view.tx) + st * (estTarget.y - view.ty);
    const gyL = -st * (estTarget.x - view.tx) + ct * (estTarget.y - view.ty);
    const gD = Math.hypot(gxL, gyL);
    const gHatX = gD > 0.04 ? gxL / gD : 0;
    const gHatY = gD > 0.04 ? gyL / gD : 0;

    // Coordinated Re-Grip if stalled in a bad grasp (never fire adversarial solo jolt!)
    if (agent.regripTimer > 0) {
      agent.behaviorMode = 'regrip';
      agent.couplingRole = 'regrip';
      agent.chosenStrength = 0;
      updateHandSignal(agent, view, 'regrip', false, 0, null, false, { vx: 0, vy: 0, w: 0 }, estIoU);
      agent.modeText = 'COUPLED RE-GRIP: rotating to fresh antipodal pinch';
      return true;
    }
    const partnerNeedsRegrip = !!(pSig && (pSig.phase === 'regrip' || pSig.stalled));
    // Count how good our best discovered antipodal pair is (shape-agnostic!)
    let maxPairQual = 0;
    for (let i = 0; i < affs.length; i++) {
      const a = affs[i];
      for (let j = i + 1; j < affs.length; j++) {
        const b = affs[j];
        const opp = -(a.nx * b.nx + a.ny * b.ny);
        const sep = Math.hypot(b.rx - a.rx, b.ry - a.ry);
        const sh = Math.abs((b.rx - a.rx) * (-a.ny) + (b.ry - a.ry) * a.nx);
        if (opp > 0.55 && sep >= 0.08 && sep <= 0.36 && sh < 0.14) {
          const narrow = clamp(1.0 - Math.abs(sep - 0.17) / 0.22, 0.2, 1.0);
          const q = opp * narrow * clamp(1.0 - sh / 0.14, 0.2, 1.0);
          if (q > maxPairQual) maxPairQual = q;
        }
      }
    }

    if ((agent.boredom > 0.58 || agent.frustration > 0.64) && (affs.length < 7 || (maxPairQual < 0.55 && affs.length < 11)) && estIoU < 0.45) {
      startCuriousPoke(agent, view, false);
      updateHandSignal(agent, view, 'explore', false, 0.15, null, false, twist, estIoU);
      agent.modeText = 'COUPLED EXPLORE: mapping cleaner antipodal faces';
      return true;
    }

    if ((agent.boredom > 0.66 || agent.frustration > 0.68) && affs.length >= 3) {
      if (agent.chosenAffIdx >= 0 && agent.chosenAffIdx < affs.length) {
        affs[agent.chosenAffIdx].recentVisits += 2.6;
      }
      agent.regripTimer = 0.55;
      agent.boredom = 0.18;
      agent.frustration = 0.12;
      agent.frustTimer = 0;
      agent.waitTimer = 0;
      agent.behaviorMode = 'regrip';
      agent.couplingRole = 'regrip';
      agent.chosenStrength = 0;
      updateHandSignal(agent, view, 'regrip', false, 0, null, false, { vx: 0, vy: 0, w: 0 }, estIoU);
      agent.modeText = 'COUPLED RE-GRIP: easing off to rotate grip';
      return true;
    }
    // If partner is regripping/stalled while we were Anchor on a non-working spot, mark our spot stale too!
    if (partnerNeedsRegrip && agent.couplingRole === 'anchor' && agent.chosenAffIdx >= 0 && agent.chosenAffIdx < affs.length) {
      affs[agent.chosenAffIdx].recentVisits += 0.35;
    }

    // 1. Role Negotiation (Anchor vs Antipodal Complement)
    const myCommitScore = (1.0 - clamp(dMeT / 0.9, 0, 1))
      + (agent.estInContact ? 0.50 : 0)
      + (agent.couplingRole === 'anchor' && agent.estInContact ? 0.24 : 0)
      + (affs.length >= 4 ? 0.25 : 0)
      + (agent.id === 0 ? 0.08 : 0);

    const partnerAnchored = !!(pSig && pSig.active && pSig.isAnchor && pSig.hasSpot && !pSig.stalled && pSig.phase !== 'regrip');
    const yieldToPartner = partnerAnchored && (pSig.commitScore >= myCommitScore - 0.12 || (agent.couplingRole === 'complement' && pSig.inContact));
    const isAnchor = !yieldToPartner;
    agent.couplingRole = isAnchor ? 'anchor' : 'complement';

    let chosenIdx = -1;
    if (isAnchor) {
      // Anchor picks a wall-clear, core-centered, goal-aligned face that ALSO supports a clean antipodal partner!
      let bestSc = Infinity;
      for (let i = 0; i < affs.length; i++) {
        const a = affs[i];
        const swx = view.tx + ct * a.sx - st * a.sy, swy = view.ty + st * a.sx + ct * a.sy;
        if (Math.abs(swx) > ARENA_X - R_PUSH - 0.03 || Math.abs(swy) > ARENA_Y - R_PUSH - 0.03) continue;
        // Check that antipodal side around the object is also clear of arena walls
        const oppLx = a.rx - a.nx * 0.28, oppLy = a.ry - a.ny * 0.28;
        const owx = view.tx + ct * oppLx - st * oppLy, owy = view.ty + st * oppLx + ct * oppLy;
        const oppWallPen = (Math.abs(owx) > ARENA_X - R_PUSH - 0.02 || Math.abs(owy) > ARENA_Y - R_PUSH - 0.02) ? 1.4 : 0;

        // Core distance: low lever arm = stable pinch with minimal parasitic torque!
        const coreDist = Math.hypot(a.rx, a.ry);
        // Goal drive alignment: reward faces pushing into the goal OR perpendicular stem-carry faces!
        const pushIntoGoal = -(a.nx * gHatX + a.ny * gHatY); // +1 = face directly behind T pushing toward goal!
        const goalBonus = gD > 0.08 ? (-0.28 * Math.max(0, pushIntoGoal) - 0.12 * (1.0 - Math.abs(pushIntoGoal))) : 0;

        // Score the best collinear, narrow antipodal pair in our own touch map (naturally discovers clean stem/neck pinches on ANY shape!)
        let pairBonus = 0;
        for (let j = 0; j < affs.length; j++) {
          if (j === i) continue;
          const b = affs[j];
          const opp = -(a.nx * b.nx + a.ny * b.ny);
          const sep = Math.hypot(b.rx - a.rx, b.ry - a.ry);
          const sh = Math.abs((b.rx - a.rx) * (-a.ny) + (b.ry - a.ry) * a.nx);
          if (opp > 0.55 && sep >= 0.08 && sep <= 0.42 && sh < 0.14) {
            const narrowScore = clamp(1.0 - Math.abs(sep - 0.17) / 0.25, 0.2, 1.0);
            const qual = opp * narrowScore * clamp(1.0 - sh / 0.14, 0.2, 1.0);
            const cand = -0.35 * qual;
            if (cand < pairBonus) pairBonus = cand;
          }
        }

        const arcDist = Math.abs(wrapAngle(Math.atan2(a.sy, a.sx) - pAng));
        const pOutDot = (a.nx * olx + a.ny * oly) / Math.max(0.05, Math.hypot(olx, oly));
        const partnerSideCost = pOutDot > 0.30 ? 0.38 * pOutDot : -0.14 * (-pOutDot);
        // Only hold strong hysteresis when actually in contact and not stalled!
        const hyst = (i === agent.chosenAffIdx && !partnerNeedsRegrip) ? (agent.estInContact ? -0.24 : -0.09) : 0;
        const ltmBonus = a.strength >= 0.65 ? -0.10 : 0;
        const sc = coreDist * 0.90 + arcDist * 0.14 + partnerSideCost + oppWallPen + goalBonus + pairBonus + hyst + ltmBonus + a.recentVisits * 0.22;
        if (sc < bestSc) { bestSc = sc; chosenIdx = i; }
      }
      if (chosenIdx < 0) return false;
    } else {
      // Complement selects the best COLLINEAR ANTIPODAL affordance directly opposing Anchor's committed spot!
      const arx = pSig.rx, ary = pSig.ry, anx = pSig.nx, any = pSig.ny;
      let bestSc = Infinity;
      for (let i = 0; i < affs.length; i++) {
        const a = affs[i];
        const swx = view.tx + ct * a.sx - st * a.sy, swy = view.ty + st * a.sx + ct * a.sy;
        if (Math.abs(swx) > ARENA_X - R_PUSH - 0.03 || Math.abs(swy) > ARENA_Y - R_PUSH - 0.03) continue;
        const opp = -(a.nx * anx + a.ny * any); // +1 = exact 180-deg antipodal normal!
        const dx = a.rx - arx, dy = a.ry - ary;
        const sep = Math.hypot(dx, dy);
        if (opp < 0.35 || sep < 0.08 || sep > 0.52) continue;
        // Perpendicular offset (shear moment arm between the two squeeze lines -> 0 = zero torque fight!)
        const shear = Math.abs(dx * (-any) + dy * anx);
        const dPartner = Math.hypot(a.sx - olx, a.sy - oly);
        const crowdPen = dPartner < 2.2 * R_PUSH ? 1.2 : 0;
        const hyst = (i === agent.chosenAffIdx) ? (agent.estInContact ? -0.20 : -0.08) : 0;
        const ltmBonus = a.strength >= 0.65 ? -0.08 : 0;
        const sc = (1.0 - opp) * 2.2 + shear * 2.4 + Math.abs(sep - 0.20) * 0.45 + crowdPen + hyst + ltmBonus + a.recentVisits * 0.14;
        if (sc < bestSc) { bestSc = sc; chosenIdx = i; }
      }
      if (chosenIdx < 0) {
        // Complement hasn't discovered an opposing handle yet -> targeted antipodal poke right across from Anchor!
        startTargetedAntipodalPoke(agent, view, -anx, -any, arx, ary);
        updateHandSignal(agent, view, 'explore', false, myCommitScore, null, false, twist, estIoU);
        agent.modeText = 'COMPLEMENT: probing antipodal face opposite Anchor';
        return true;
      }
    }

    const aff = affs[chosenIdx];
    const tangX = -aff.ny, tangY = aff.nx;
    const dNorm = (plx - aff.rx) * aff.nx + (ply - aff.ry) * aff.ny;
    const dTang = Math.abs((plx - aff.rx) * tangX + (ply - aff.ry) * tangY);
    // Strict tangential window (0.14m) so a finger off a corner never claims "ready"!
    const readyNow = dNorm > R_PUSH - 0.075 && dNorm < R_PUSH + 0.16 && dTang < 0.14;
    const partnerReady = !!(pSig && (pSig.ready || pSig.inContact || pSig.phase === 'pinch'));

    agent.behaviorMode = 'pinch';
    agent.pinchPlanActive = true;
    agent.chosenAffIdx = chosenIdx;
    agent.chosenAngle = 0;
    agent.chosenStrength = 3.0;
    agent.predictedEndPose = { tx: view.tx + ct * twist.vx * 0.25 - st * twist.vy * 0.25, ty: view.ty + st * twist.vx * 0.25 + ct * twist.vy * 0.25, th: wrapAngle(view.theta + twist.w * 0.25) };

    const phase = (readyNow && partnerReady) ? 'pinch' : readyNow ? 'wait' : 'approach';
    updateHandSignal(agent, view, phase, isAnchor, myCommitScore, aff, readyNow, twist, estIoU);

    const roleTag = isAnchor ? 'ANCHOR' : 'COMP';
    if (phase === 'pinch') {
      agent.modeText = roleTag + ' SYNC-PINCH #' + aff.id + ' (trust ' + Math.round(agent.couplingTrust * 100) + '%)';
    } else if (phase === 'wait') {
      agent.modeText = roleTag + ' WAITING softly on #' + aff.id + ' for partner...';
    } else {
      agent.modeText = roleTag + ' approaching antipodal #' + aff.id;
    }
    return true;
  }

  function planBehavior(agent, view) {
    const affs = agent.affordances, model = agent.blendedModel, pm = agent.partnerModel;
    const estTarget = getEstimatedTargetPose(agent, view);
    const curCost = computeAgentInternalCost(agent, view, view.tx, view.ty, view.theta);
    const effectiveCoupling = agent.enableCoupling && agent.couplingTrust > 0.35;
    agent.pinchPlanActive = false;
    agent.chosenTangCarry = 0;

    if (!estTarget) {
      if (agent.behaviorMode === 'poke' && agent.pokeTimer > 0) return;
      const pSig = view.partnerSignal;
      if (effectiveCoupling && pSig && pSig.hasSpot && pSig.isAnchor) {
        startTargetedAntipodalPoke(agent, view, -pSig.nx, -pSig.ny, pSig.rx, pSig.ry);
        updateHandSignal(agent, view, 'explore', false, 0.2, null, false, null, 0);
        agent.modeText = 'Phase 0 (Coupled): poking opposite partner to discover pinch!';
        return;
      }
      startCuriousPoke(agent, view, true);
      const ca = Math.cos(agent.pokeAngle), sa = Math.sin(agent.pokeAngle);
      updateHandSignal(agent, view, 'explore', agent.id === 0, 0.5, { rx: ca * 0.12, ry: sa * 0.12, nx: ca, ny: sa }, false, null, 0);
      agent.modeText = 'Phase 0: Discovering goal & pinch spots (' + agent.goalModel.rewardCount + ' rew)';
      return;
    }

    const estIoU = estimateLearnedGridOverlap(agent, view.tx, view.ty, view.theta, estTarget.x, estTarget.y, estTarget.th);
    const holdThresh = 0.88;
    const dHold = Math.hypot(view.tx - estTarget.x, view.ty - estTarget.y);
    const aHold = Math.abs(wrapAngle(view.theta - estTarget.th));
    if (estIoU >= holdThresh && dHold < 0.038 && aHold < 0.12 && agent.goalModel.holdNoRewardTimer < 1.8) {
      agent.behaviorMode = 'hold';
      agent.chosenStrength = 0;
      agent.chosenTangCarry = 0;
      agent.predictedEndPose = { tx: view.tx, ty: view.ty, th: view.theta };
      const curAff = (agent.chosenAffIdx >= 0 && agent.chosenAffIdx < affs.length) ? affs[agent.chosenAffIdx] : null;
      updateHandSignal(agent, view, 'hold', agent.couplingRole === 'anchor', 1.2, curAff, true, { vx: 0, vy: 0, w: 0 }, estIoU);
      agent.modeText = 'Holding steady on target (' + Math.round(estIoU * 100) + '%)';
      return;
    }

    if (agent.behaviorMode === 'poke' && agent.pokeTimer > 0) return;
    if (affs.length === 0) {
      const pSig = view.partnerSignal;
      if (effectiveCoupling && pSig && pSig.hasSpot && pSig.isAnchor) {
        startTargetedAntipodalPoke(agent, view, -pSig.nx, -pSig.ny, pSig.rx, pSig.ry);
        updateHandSignal(agent, view, 'explore', false, 0.2, null, false, null, estIoU);
      } else {
        startCuriousPoke(agent, view, true);
        const ca = Math.cos(agent.pokeAngle), sa = Math.sin(agent.pokeAngle);
        updateHandSignal(agent, view, 'explore', agent.id === 0, 0.5, { rx: ca * 0.12, ry: sa * 0.12, nx: ca, ny: sa }, false, null, estIoU);
      }
      agent.modeText = 'Poking object to map touch spots...';
      return;
    }

    // Use Coupled Antipodal Grasp Planner when minimal hand coupling is enabled & trusted!
    if (effectiveCoupling && planCoupledGrasp(agent, view, estTarget, estIoU)) {
      return;
    }
    agent.couplingRole = agent.enableCoupling ? 'decoupled' : 'none';
    updateHandSignal(agent, view, 'solo', false, 0, null, false, null, estIoU);

    const ct = Math.cos(view.theta), st = Math.sin(view.theta);
    const plx = ct*(view.px - view.tx) + st*(view.py - view.ty);
    const ply = -st*(view.px - view.tx) + ct*(view.py - view.ty);
    const olx = ct*(view.ox - view.tx) + st*(view.oy - view.ty);
    const oly = -st*(view.ox - view.tx) + ct*(view.oy - view.ty);
    const pAng = Math.atan2(ply, plx);
    const oAng = Math.atan2(oly, olx);
    const distToGoal = Math.hypot(view.tx - estTarget.x, view.ty - estTarget.y);
    const angToGoal = Math.abs(wrapAngle(view.theta - estTarget.th));
    const veryClose = distToGoal < 0.14 && angToGoal < 0.34;
    const closeFine = distToGoal < 0.32 && angToGoal < 0.65;

    // Frustration / Deadlock Cycle Breaker
    if (agent.enableFrustration) {
      if (!agent.joltEscape && agent.frustration >= 0.78 && affs.length >= 3) {
        let bestAlt = -1, bestAng = 0, bestAltScore = -Infinity;
        for (let i = 0; i < affs.length; i++) {
          if (i === agent.chosenAffIdx) continue;
          const a = affs[i];
          const swx = view.tx + ct * a.sx - st * a.sy, swy = view.ty + st * a.sx + ct * a.sy;
          if (Math.abs(swx) > ARENA_X - R_PUSH - 0.03 || Math.abs(swy) > ARENA_Y - R_PUSH - 0.03) continue;
          const dPartner = Math.hypot(a.sx - olx, a.sy - oly);
          if (agent.enablePartnerAvoidance && dPartner < 2.1 * R_PUSH) continue;
          const oppBonus = agent.enablePartnerDynamics ? (Math.abs(wrapAngle(Math.atan2(a.sy, a.sx) - oAng)) * 0.45) : 0;
          const sc = oppBonus - a.recentVisits * 0.8 + a.strength * 0.3 + agent.rng() * 0.35;
          if (sc > bestAltScore) { bestAltScore = sc; bestAlt = i; bestAng = (agent.rng() < 0.5 ? -0.35 : 0.35); }
        }
        if (bestAlt >= 0) {
          agent.joltEscape = {
            affIdx: bestAlt, timer: 2.3, contactTime: 0, joltDur: closeFine ? 0.28 : 0.40,
            strength: closeFine ? 2.4 : 4.0, angle: bestAng,
          };
          agent.focus = 0;
          agent.joltEscapes++;
          for (let k = 0; k < affs.length; k++) affs[k].recentVisits *= 0.35;
          affs[bestAlt].recentVisits += 0.6;
        }
      }
      if (agent.joltEscape) {
        const je = agent.joltEscape;
        if (je.affIdx < 0 || je.affIdx >= affs.length) {
          agent.joltEscape = null;
        } else {
          const aff = affs[je.affIdx];
          agent.behaviorMode = 'jolt';
          agent.chosenAffIdx = je.affIdx;
          agent.chosenAngle = je.angle;
          agent.chosenStrength = je.strength;
          agent.predictedEndPose = simulateBimanualPush(view, model, aff, je.angle, je.strength, null, 1.0, 5);
          agent.modeText = 'FRUSTRATED (' + Math.round(agent.frustration * 100) + '%): breaking deadlock on #' + aff.id;
          return;
        }
      }
    }

    const gScale = agent.enableFocus ? (1.0 / (1.0 + 1.3 * agent.focus)) : 1.0;
    const inFineRange = veryClose || estIoU >= 0.42 || (closeFine && agent.focus > 0.25);

    let strengths;
    if (agent.enableFocus && agent.focus > 0.15 && inFineRange) {
      strengths = [0.35 * gScale, 0.85 * gScale, 1.8 * gScale, 3.0 * gScale];
    } else {
      strengths = veryClose ? [0.6, 1.4, 2.6] : closeFine ? [1.4, 2.8, 4.4] : [2.8, 5.2];
    }

    // Crucial bimanual pinch capability: wider tangential carry angles when partner can oppose!
    const partnerPred = predictPartnerWrenchForRollout(agent, view, estTarget);
    const angles = agent.enablePartnerDynamics
      ? [-0.78, -0.38, 0.0, 0.38, 0.78]
      : [-0.26, 0.0, 0.26];
    const horizonSteps = veryClose ? 4 : closeFine ? 5 : 7;

    const infoWeight = 0.006 * agent.contactSurprise + 0.008 * agent.boredom;
    const curAngErr = wrapAngle(view.theta - estTarget.th);
    const curPosErrX = view.tx - estTarget.x, curPosErrY = view.ty - estTarget.y;
    const pinchPref = agent.enablePartnerDynamics
      ? clamp(0.018 + 0.045 * Math.max(agent.goalModel.learnedPinchW, pm.pinchLiftEst - 1.0), 0.015, 0.085)
      : 0.0;
    const partnerFrozen = pm.partnerSurprise < 0.35 && Math.hypot(view.ovx, view.ovy) < 0.03 && Math.hypot(olx, oly) > 0.56;

    let bestScore = Infinity, bestPredCost = Infinity, bestIdx = -1, bestAngle = 0, bestStrength = strengths[0], bestSim = null;
    let bestIsPinch = false;

    for (let i = 0; i < affs.length; i++) {
      const a = affs[i];
      const swx = view.tx + ct*a.sx - st*a.sy, swy = view.ty + st*a.sx + ct*a.sy;
      if (Math.abs(swx) > ARENA_X-R_PUSH-0.02 || Math.abs(swy) > ARENA_Y-R_PUSH-0.02) continue;

      const arcDist = Math.abs(wrapAngle(Math.atan2(a.sy, a.sx) - pAng));
      const ltmBonus = a.strength >= 0.65 ? -0.006 : 0;

      // Partner spatial crowding & opposing-pinch geometry (purely from observable partner position!)
      let crowdingPen = 0, pinchGeomBonus = 0, isOpposingSpot = false;
      if (agent.enablePartnerDynamics) {
        const dPartnerStandoff = Math.hypot(a.sx - olx, a.sy - oly);
        const dPartnerContact = Math.hypot(a.rx - olx, a.ry - oly);
        const minDP = Math.min(dPartnerStandoff, dPartnerContact);
        if (minDP < 2.6 * R_PUSH) {
          crowdingPen = 0.28 * (1.0 - minDP / (2.6 * R_PUSH));
        }
        const oppDot = a.nx * (- (olx / Math.max(0.05, Math.hypot(olx, oly))))
                     + a.ny * (- (oly / Math.max(0.05, Math.hypot(olx, oly))));
        // Note: a.n points OUTWARD from T, and (olx, oly) points OUTWARD toward partner.
        // So opposing sides have a.n · (ol/|ol|) < -0.35!
        const outDot = (a.nx * olx + a.ny * oly) / Math.max(0.05, Math.hypot(olx, oly));
        if (outDot < -0.35 && !partnerFrozen) {
          isOpposingSpot = true;
          const oppStrength = clamp((-outDot - 0.35) / 0.65, 0, 1);
          const partnerCloseFactor = clamp(1.15 - Math.hypot(olx, oly) / 0.85, 0.25, 1.0);
          pinchGeomBonus = -pinchPref * oppStrength * partnerCloseFactor;
        }
      }

      for (let ai = 0; ai < angles.length; ai++) {
        // Large tangential angles only valid when pinching / opposing partner!
        if (Math.abs(angles[ai]) > 0.45 && !isOpposingSpot) continue;
        for (let si = 0; si < strengths.length; si++) {
          const sim = simulateBimanualPush(view, model, a, angles[ai], strengths[si], partnerPred, pm.pinchLiftEst, horizonSteps);
          const predCost = computeAgentInternalCost(agent, view, sim.tx, sim.ty, sim.th);
          let wallCost = 0;
          const ox = Math.abs(sim.tx)-(OBJ_LIM_X-0.06), oy = Math.abs(sim.ty)-(OBJ_LIM_Y-0.06);
          if (ox > 0) wallCost += 1.6*ox*ox + 0.25*ox;
          if (oy > 0) wallCost += 1.6*oy*oy + 0.25*oy;

          let overPen = 0;
          if (agent.enableFocus && agent.focus > 0.15 && inFineRange) {
            const pAngErr = wrapAngle(sim.th - estTarget.th);
            if (curAngErr * pAngErr < 0 && Math.abs(pAngErr) > 0.025) overPen += 0.020 * agent.focus * Math.abs(pAngErr);
            const pDot = (sim.tx - estTarget.x) * curPosErrX + (sim.ty - estTarget.y) * curPosErrY;
            if (pDot < -0.0004) overPen += 0.012 * agent.focus;
          }

          const infoBonus = infoWeight > 1e-4 ? -infoWeight*Math.min(2.5, Math.sqrt(quadForm3(model.PG, sim.fx*0.2, sim.fy*0.2, sim.tau0*0.5))) : 0;
          const holdBonus = (i === agent.chosenAffIdx) ? ((pm.estPinchScore > 0.25 && isOpposingSpot) ? -0.028 : -0.008) : 0;
          const sc = predCost + wallCost + overPen + crowdingPen + pinchGeomBonus
            + 0.009 * arcDist + holdBonus
            + ltmBonus + infoBonus + (agent.boredom > 0.22 ? 0.030 * agent.boredom * a.recentVisits : 0);

          if (sc < bestScore) {
            bestScore = sc; bestPredCost = predCost; bestIdx = i;
            bestAngle = angles[ai]; bestStrength = strengths[si];
            bestSim = sim; bestIsPinch = isOpposingSpot;
          }
        }
      }
    }

    const cantImprove = bestIdx === -1 || (estIoU < 0.35 && bestPredCost > curCost * 0.994 && affs.length < 10);
    const boredForNewSpot = agent.boredom > 0.70 && affs.length < 10 && estIoU < 0.35;
    if (cantImprove || boredForNewSpot) {
      startCuriousPoke(agent, view, false);
      agent.bestPoseCostWindow = curCost; agent.progressTimer = 0;
      agent.modeText = cantImprove ? 'Exploring new side of object...' : 'Boredom! Mapping fresh pinch spots';
      return;
    }

    if (agent.boredom > 0.74 && affs.length >= 6) {
      let bestAlt = bestIdx, bestAltScore = -Infinity;
      for (let i = 0; i < affs.length; i++) {
        const a = affs[i], swx = view.tx+ct*a.sx-st*a.sy, swy = view.ty+st*a.sx+ct*a.sy;
        if (Math.abs(swx) > ARENA_X-R_PUSH-0.02 || Math.abs(swy) > ARENA_Y-R_PUSH-0.02) continue;
        const dP = Math.hypot(a.sx - olx, a.sy - oly);
        if (agent.enablePartnerAvoidance && dP < 2.1 * R_PUSH) continue;
        const sc = -a.recentVisits*1.5 + (i===agent.chosenAffIdx?-2:0) + a.strength*0.5;
        if (sc > bestAltScore) { bestAltScore = sc; bestAlt = i; }
      }
      bestIdx = bestAlt; bestStrength = closeFine ? 1.8 : 3.6;
      agent.boredom = 0.22; agent.bestPoseCostWindow = curCost; agent.progressTimer = 0;
      affs[bestIdx].recentVisits += 1.2;
    }

    agent.behaviorMode = bestIsPinch ? 'pinch' : 'skill';
    agent.pinchPlanActive = bestIsPinch;
    agent.chosenAffIdx = bestIdx;
    agent.chosenAngle = bestAngle;
    agent.chosenStrength = bestStrength;
    agent.predictedEndPose = bestSim;

    // Compute bilateral pinch-carry velocity (normal + tangential + torque-couple rotation) in T-local frame!
    const chosen = affs[bestIdx];
    if (bestIsPinch && agent.enablePartnerDynamics && !partnerFrozen) {
      const tangX = -chosen.ny, tangY = chosen.nx;
      const gxL = ct * (estTarget.x - view.tx) + st * (estTarget.y - view.ty);
      const gyL = -st * (estTarget.x - view.tx) + ct * (estTarget.y - view.ty);
      const dTh = wrapAngle(estTarget.th - view.theta);
      const fineDamp = (agent.enableFocus && inFineRange) ? clamp(0.95 - 0.45 * agent.focus, 0.35, 0.95) : 1.0;
      const vTransLx = clamp(gxL * 2.2 * fineDamp, -0.68, 0.68);
      const vTransLy = clamp(gyL * 2.2 * fineDamp, -0.68, 0.68);
      const wDes = clamp(dTh * 2.3 * fineDamp, -1.85, 1.85);
      const vCarryLx = vTransLx - wDes * chosen.ry;
      const vCarryLy = vTransLy + wDes * chosen.rx;
      agent.chosenNormCarry = -(vCarryLx * chosen.nx + vCarryLy * chosen.ny);
      agent.chosenTangCarry = clamp(vCarryLx * tangX + vCarryLy * tangY, -0.72, 0.72);
      agent.chosenCarryLx = vCarryLx;
      agent.chosenCarryLy = vCarryLy;
    } else {
      agent.chosenNormCarry = 0;
      agent.chosenTangCarry = 0;
      agent.chosenCarryLx = 0;
      agent.chosenCarryLy = 0;
    }

    if (agent.estInContact) chosen.recentVisits += 0.08;
    const tier = chosen.strength >= 0.65 ? 'LTM' : 'STM';
    if (agent.effSurprise > 0.38) agent.modeText = 'Motor surprise! Probing effectors';
    else if (pm.partnerSurprise > 0.45 && agent.enablePartnerDynamics) agent.modeText = 'Partner shifted! Adapting grip on #' + chosen.id;
    else if (bestIsPinch && pm.estPinchScore > 0.35) agent.modeText = 'PINCH-CARRY on ' + tier + ' #' + chosen.id + ' (lift ' + pm.pinchLiftEst.toFixed(2) + 'x)';
    else if (bestIsPinch) agent.modeText = 'Closing opposite pinch on ' + tier + ' #' + chosen.id;
    else if (agent.enableFocus && agent.focus > 0.22 && inFineRange) agent.modeText = 'FOCUSED (' + Math.round(agent.focus*100) + '%): soft-touch #' + chosen.id;
    else agent.modeText = 'Pushing ' + tier + ' #' + chosen.id + ' (' + describeModel(model).summary + ')';
  }

  // ==================== Motor Execution ====================
  function computeAction(agent, view) {
    agent.planCounter++;
    if (agent.pokeTimer > 0) agent.pokeTimer = Math.max(0, agent.pokeTimer - DT);

    if (agent.planCounter % 5 === 1 || agent.predictedEndPose == null) {
      planBehavior(agent, view);
    }

    const ct = Math.cos(view.theta), st = Math.sin(view.theta);
    const plx = ct*(view.px - view.tx) + st*(view.py - view.ty);
    const ply = -st*(view.px - view.tx) + ct*(view.py - view.ty);
    const model = agent.blendedModel;
    let goalLocX = plx, goalLocY = ply, maxSpd = 1.4, pushingNow = false;
    let carryWx = 0, carryWy = 0;

    const effectiveCoupling = agent.enableCoupling && agent.couplingTrust > 0.35 && !!view.partnerSignal;
    const pSig = effectiveCoupling ? view.partnerSignal : null;

    if (agent.behaviorMode === 'regrip') {
      // Smoothly pull back 10 cm radially away from the block so both fingers re-index cleanly!
      const rD = Math.hypot(plx, ply) || 1;
      goalLocX = (plx / rD) * Math.max(0.50, rD + 0.08);
      goalLocY = (ply / rD) * Math.max(0.50, rD + 0.08);
      maxSpd = 1.35;
      agent.plannedPath = [[goalLocX, goalLocY]];
    } else if (agent.behaviorMode === 'poke') {
      const ca = Math.cos(agent.pokeAngle), sa = Math.sin(agent.pokeAngle), tx = -sa, ty = ca;
      const outerX = ca*0.54 + tx*agent.pokeOffset, outerY = sa*0.54 + ty*agent.pokeOffset;
      const innerX = tx*agent.pokeOffset, innerY = ty*agent.pokeOffset;
      if (agent.pokePhase === 'outer') {
        if (agent.planCounter % 5 === 1 || agent.plannedPath.length === 0) {
          agent.plannedPath = planPathOnLearnedGrid(agent, view, plx, ply, outerX, outerY);
        }
        const wp = agent.plannedPath[Math.min(1, agent.plannedPath.length - 1)] || [outerX, outerY];
        goalLocX = wp[0]; goalLocY = wp[1]; maxSpd = 1.50;
        if (Math.hypot(plx - outerX, ply - outerY) < 0.13) agent.pokePhase = 'inward';
      } else {
        goalLocX = innerX; goalLocY = innerY; maxSpd = 0.95; pushingNow = true; agent.plannedPath = [[innerX, innerY]];
        if (agent.estInContact && agent.estFMag > 0.8) agent.pokeTimer = Math.min(agent.pokeTimer, 0.25);
        if (!agent.estInContact && Math.hypot(plx - innerX, ply - innerY) < 0.10) agent.pokeTimer = 0;
      }
    } else if (agent.chosenAffIdx >= 0 && agent.chosenAffIdx < agent.affordances.length && agent.chosenStrength > 0.01) {
      const aff = agent.affordances[agent.chosenAffIdx], tangX = -aff.ny, tangY = aff.nx;
      const dNorm = (plx - aff.rx)*aff.nx + (ply - aff.ry)*aff.ny;
      const dTang = Math.abs((plx - aff.rx)*tangX + (ply - aff.ry)*tangY);
      const readyWin = agent.pinchPlanActive ? (effectiveCoupling ? 0.17 : 0.20) : 0.15;
      const readyTang = agent.pinchPlanActive ? (effectiveCoupling ? 0.15 : 0.22) : 0.16;
      const readyToPush = dNorm > R_PUSH - 0.08 && dNorm < R_PUSH + readyWin && dTang < readyTang;
      let usingHybridPinch = false;
      let hybridVDesWx = 0, hybridVDesWy = 0;

      // Update 60 Hz readiness on handSignal for crisp handshake!
      if (agent.enableCoupling) {
        agent.handSignal.ready = readyToPush;
        agent.handSignal.inContact = agent.estInContact;
      }

      if (readyToPush) {
        const pushAng = Math.atan2(-aff.ny, -aff.nx) + agent.chosenAngle;
        const tangComp = Math.cos(pushAng)*tangX + Math.sin(pushAng)*tangY;
        const fFocus = agent.enableFocus ? agent.focus : 0;
        const isFineTouch = agent.enableFocus && fFocus > 0.12 && agent.chosenStrength < 1.55;
        const pm = agent.partnerModel;

        // Synchronized Coupled Bimanual Handshake & Shared Consensus Twist!
        const coupledPartnerReady = !!(pSig && (pSig.ready || pSig.inContact || pSig.phase === 'pinch' || pSig.phase === 'hold'));
        const maxWait = (pSig && pSig.phase === 'approach') ? 1.5 : 0.75;
        const coupledWaitForPartner = !!(effectiveCoupling && agent.pinchPlanActive && !coupledPartnerReady && pSig && pSig.phase !== 'regrip' && agent.waitTimer < maxWait);
        const activeCoupledPinch = !!(effectiveCoupling && agent.pinchPlanActive && (coupledPartnerReady || pm.estPinchScore > 0.18 || agent.waitTimer >= maxWait));
        const activeVisualPinch = !effectiveCoupling && agent.pinchPlanActive && agent.enablePartnerDynamics && pm.estPinchScore > 0.18 && pm.partnerSurprise < 0.55;

        if (coupledWaitForPartner) {
          // Soft light-touch wait right at the surface so we NEVER kick the T away before partner closes!
          agent.waitTimer += DT;
          goalLocX = aff.rx + aff.nx * (R_PUSH + 0.010);
          goalLocY = aff.ry + aff.ny * (R_PUSH + 0.010);
          maxSpd = 1.25;
        } else if (activeCoupledPinch) {
          if (coupledPartnerReady) agent.waitTimer = 0;
          usingHybridPinch = true;
          const estT = getEstimatedTargetPose(agent, view);
          const myTw = computeDesiredTwistLocal(agent, view, estT);
          // Publish our fresh 60 Hz twist proposal to the hand bus
          agent.handSignal.twistLx = myTw.vx;
          agent.handSignal.twistLy = myTw.vy;
          agent.handSignal.twistW  = myTw.w;

          // Shared Consensus Twist: both fingers agree on the exact same (vx, vy, w) -> ZERO adversarial tug-of-war!
          let coopVx = myTw.vx, coopVy = myTw.vy, coopW = myTw.w;
          if (pSig && pSig.goalConf > 0.25 && (pSig.phase === 'pinch' || pSig.phase === 'wait' || pSig.ready)) {
            const wP = clamp(pSig.goalConf / Math.max(0.25, pSig.goalConf + agent.goalModel.confidence), 0.25, 0.50);
            coopVx = (1 - wP) * myTw.vx + wP * pSig.twistLx;
            coopVy = (1 - wP) * myTw.vy + wP * pSig.twistLy;
            coopW  = (1 - wP) * myTw.w  + wP * pSig.twistW;
          }

          const cLx = coopVx - coopW * aff.ry;
          const cLy = coopVy + coopW * aff.rx;
          const vNormDes = cLx * aff.nx + cLy * aff.ny;
          const vTangDes = cLx * tangX + cLy * tangY;

          // Compliant Bilateral Squeeze:
          // - Trailing finger (vNormDes < 0): firmer drive into the block (up to 4.2cm)
          // - Leading finger (vNormDes > 0): compliant light guide (down to 1.0cm) so it stays in touch without fighting!
          // - Lateral carry (|vNormDes| small): balanced firm pinch (~2.5cm) for strong tangential friction!
          const soloDrive = !coupledPartnerReady && pm.estPinchScore <= 0.18;
          const inSurfBand = agent.estInContact || dNorm <= R_PUSH + 0.014;
          const inLandNow = estT && Math.hypot(estT.x - view.tx, estT.y - view.ty) < 0.15 && Math.abs(wrapAngle(estT.th - view.theta)) < 0.34;
          let basePen;
          if (soloDrive) {
            basePen = vNormDes < -0.05 ? clamp(0.024 - vNormDes * 0.022, 0.018, 0.042) : 0.009;
          } else if (vNormDes > 0.04) {
            basePen = clamp(0.020 * (1 - 0.18 * fFocus) - vNormDes * 0.028, 0.007, 0.022);
          } else {
            basePen = clamp(0.025 * (1 - 0.18 * fFocus) - vNormDes * 0.024, 0.015, 0.040);
          }

          // Anti-torque-fight compliance: if pure inward squeeze on this spot opposes desired coopW, ease squeeze slightly!
          const squeezeTau = aff.rx * (-aff.ny) - aff.ry * (-aff.nx);
          if (!soloDrive && Math.abs(coopW) > 0.35 && squeezeTau * coopW < -0.025) {
            basePen = Math.max(0.008, basePen * 0.60);
          }

          const eNorm = (R_PUSH - basePen) - dNorm;
          const dTangSigned = (plx - aff.rx) * tangX + (ply - aff.ry) * tangY;
          // Crisp normal tracking on indentation-corrected surface + upper proprioceptive force-relief valve (zero crushing deadlocks!)
          const fNormSensed = agent.estInContact ? Math.max(0, -(agent.estFx * aff.nx + agent.estFy * aff.ny)) : 0;
          const fNormCap = vNormDes > 0.04 ? 2.4 : 5.4;
          const forceRelief = fNormSensed > fNormCap ? clamp((fNormSensed - fNormCap) * 0.20, 0, 0.75) : 0;
          const ffNorm = vNormDes > 0 ? (inSurfBand ? vNormDes : 0) : vNormDes;
          const vN = clamp(eNorm * 13.5, -1.25, 1.25) + ffNorm + forceRelief;

          // Anti-edge-slip gating: never drive tangentially off a corner when off-center or not yet touching!
          const gripGate = agent.estInContact ? 1.0 : clamp(1.0 - Math.max(0, dNorm - R_PUSH) / 0.045, 0.18, 1.0);
          const tangTrack = clamp(1.0 - Math.abs(dTangSigned) / 0.11, 0.0, 1.0);
          const recGain = Math.abs(dTangSigned) > 0.060 ? 6.5 : 1.6;
          const tMult = inLandNow ? 1.45 : 2.10;
          const tangDrive = soloDrive ? (vTangDes * 0.65) : (vTangDes * tMult * gripGate * tangTrack);
          const vT = clamp(tangDrive - dTangSigned * recGain, -1.35, 1.35);

          const vDesLx = aff.nx * vN + tangX * vT;
          const vDesLy = aff.ny * vN + tangY * vT;
          hybridVDesWx = ct * vDesLx - st * vDesLy;
          hybridVDesWy = st * vDesLx + ct * vDesLy;
          goalLocX = aff.rx + aff.nx * (R_PUSH - basePen);
          goalLocY = aff.ry + aff.ny * (R_PUSH - basePen);
        } else if (activeVisualPinch) {
          usingHybridPinch = true;
          const estT = getEstimatedTargetPose(agent, view);
          let cLx = agent.chosenCarryLx || 0, cLy = agent.chosenCarryLy || 0;
          if (estT) {
            const gxL = ct * (estT.x - view.tx) + st * (estT.y - view.ty);
            const gyL = -st * (estT.x - view.tx) + ct * (estT.y - view.ty);
            const dTh = wrapAngle(estT.th - view.theta);
            const distNow = Math.hypot(gxL, gyL);
            const fineDamp = (agent.enableFocus && distNow < 0.20) ? clamp(0.95 - 0.25 * fFocus, 0.58, 0.95) : 1.0;
            const vTx = clamp(gxL * 2.8 * fineDamp, -0.82, 0.82);
            const vTy = clamp(gyL * 2.8 * fineDamp, -0.82, 0.82);
            const wD  = clamp(dTh * 4.0 * fineDamp, -2.4, 2.4);
            cLx = vTx - wD * aff.ry;
            cLy = vTy + wD * aff.rx;
          }
          const coopGain = clamp(0.75 + 0.25 * pm.coopScore, 0.65, 1.0);
          cLx *= coopGain; cLy *= coopGain;

          const vNormDes = cLx * aff.nx + cLy * aff.ny;
          const vTangDes = cLx * tangX + cLy * tangY;
          const basePen = clamp(0.025 * (1 - 0.15 * fFocus) - vNormDes * 0.032, 0.014, 0.044);
          const eNorm = (R_PUSH - basePen) - dNorm;
          const dTangSigned = (plx - aff.rx) * tangX + (ply - aff.ry) * tangY;
          const vN = clamp(eNorm * 12.0, -1.1, 1.1) + vNormDes;
          const recGain = Math.abs(dTangSigned) > 0.08 ? 6.0 : 1.4;
          const vT = clamp(vTangDes * 2.0 - dTangSigned * recGain, -1.35, 1.35);
          const vDesLx = aff.nx * vN + tangX * vT;
          const vDesLy = aff.ny * vN + tangY * vT;
          hybridVDesWx = ct * vDesLx - st * vDesLy;
          hybridVDesWy = st * vDesLx + ct * vDesLy;
          goalLocX = aff.rx + aff.nx * (R_PUSH - basePen);
          goalLocY = aff.ry + aff.ny * (R_PUSH - basePen);
        } else if (agent.pinchPlanActive && agent.enablePartnerDynamics) {
          const closePen = clamp(0.022 + (agent.chosenNormCarry || 0) * 0.018, 0.014, 0.036);
          goalLocX = aff.rx + aff.nx * (R_PUSH - closePen);
          goalLocY = aff.ry + aff.ny * (R_PUSH - closePen);
          maxSpd = agent.estInContact ? 0.70 : 1.15;
        } else {
          const minPen = isFineTouch ? clamp(0.008 - 0.004 * fFocus, 0.003, 0.008) : 0.008;
          const basePen = clamp(agent.chosenStrength / K_CONTACT, minPen, 0.048);
          const extraReach = isFineTouch ? (0.010 - 0.005 * fFocus) : 0.012;
          const penTarget = agent.estInContact ? basePen : clamp(basePen + extraReach, minPen + 0.004, 0.048);

          goalLocX = aff.rx + aff.nx*(R_PUSH - penTarget) + tangX * tangComp * 0.035;
          goalLocY = aff.ry + aff.ny*(R_PUSH - penTarget) + tangY * tangComp * 0.035;

          if (isFineTouch && agent.estInContact) {
            const fExcess = agent.estFMag - agent.chosenStrength;
            if (fExcess > 0.15) {
              const yieldDist = clamp(fExcess / K_CONTACT, 0, 0.022);
              goalLocX = plx + aff.nx * yieldDist + tangX * tangComp * 0.015;
              goalLocY = ply + aff.ny * yieldDist + tangY * tangComp * 0.015;
            }
          }

          const rawPushSpd = clamp(0.22 + 0.16 * agent.chosenStrength, 0.22, 1.35);
          if (isFineTouch) {
            const gap = Math.max(0, dNorm - R_PUSH);
            const touchSpd = 0.26 - 0.13 * fFocus;
            maxSpd = !agent.estInContact ? Math.min(Math.max(rawPushSpd, 0.48), touchSpd + gap * 5.0) : Math.min(rawPushSpd, touchSpd * 1.55);
          } else {
            maxSpd = rawPushSpd;
          }
        }
        pushingNow = true;
        agent.plannedPath = [[goalLocX, goalLocY]];
      } else {
        agent.waitTimer = Math.max(0, agent.waitTimer - DT * 2.0);
        if (agent.planCounter % 5 === 1 || agent.plannedPath.length === 0) {
          agent.plannedPath = planPathOnLearnedGrid(agent, view, plx, ply, aff.sx, aff.sy);
        }
        const wp = agent.plannedPath[Math.min(1, agent.plannedPath.length - 1)] || [aff.sx, aff.sy];
        goalLocX = wp[0]; goalLocY = wp[1]; maxSpd = 1.65;
      }

      let vDesX, vDesY;
      if (usingHybridPinch) {
        vDesX = hybridVDesWx;
        vDesY = hybridVDesWy;
      } else {
        const gwx = view.tx + ct*goalLocX - st*goalLocY;
        const gwy = view.ty + st*goalLocX + ct*goalLocY;
        const surfVwx = view.tvx - view.omega*(st*goalLocX + ct*goalLocY);
        const surfVwy = view.tvy + view.omega*(ct*goalLocX - st*goalLocY);
        const ex = gwx - view.px, ey = gwy - view.py, ed = Math.hypot(ex, ey);
        const desSpd = (!pushingNow && agent.plannedPath.length > 2) ? maxSpd : Math.min(maxSpd, ed*(pushingNow ? 11.5 : 8.5));
        vDesX = (ed > 1e-4 ? (ex/ed)*desSpd : 0) + (pushingNow ? surfVwx * 0.90 : 0);
        vDesY = (ed > 1e-4 ? (ey/ed)*desSpd : 0) + (pushingNow ? surfVwy * 0.90 : 0);
      }

      if (agent.enablePartnerAvoidance && !pushingNow) {
        const pdx = view.px - view.ox, pdy = view.py - view.oy;
        const pd = Math.hypot(pdx, pdy);
        if (pd < 2.5 * R_PUSH && pd > 1e-4) {
          const rep = (1.0 - pd / (2.5 * R_PUSH)) * 1.15;
          vDesX += (pdx / pd) * rep;
          vDesY += (pdy / pd) * rep;
        }
      }

      const axDes = (vDesX - view.pvx)*11.0 + MU_PUSH*view.pvx;
      const ayDes = (vDesY - view.pvy)*11.0 + MU_PUSH*view.pvy;

      const b00 = model.Bx[0], b01 = model.Bx[1], b10 = model.By[0], b11 = model.By[1], reg = 0.08;
      const h00 = b00*b00+b10*b10+reg, h01 = b00*b01+b10*b11, h11 = b01*b01+b11*b11+reg;
      const det = h00*h11 - h01*h01;
      let ux = (h11*(b00*axDes+b10*ayDes) - h01*(b01*axDes+b11*ayDes)) / det;
      let uy = (-h01*(b00*axDes+b10*ayDes) + h00*(b01*axDes+b11*ayDes)) / det;

      if (agent.effSurprise > 0.30 && !agent.estInContact) {
        agent.probePhase += 0.45;
        ux += Math.cos(agent.probePhase)*4.2*agent.effSurprise;
        uy += Math.sin(agent.probePhase*1.47)*4.2*agent.effSurprise;
      }
      const uMag = Math.hypot(ux, uy);
      if (uMag > U_MAX) { ux = (ux/uMag)*U_MAX; uy = (uy/uMag)*U_MAX; }
      return { ux, uy };
    } else {
      agent.plannedPath = [];
      return { ux: clamp(-view.pvx * 2.5, -U_MAX, U_MAX), uy: clamp(-view.pvy * 2.5, -U_MAX, U_MAX) };
    }

    const gwx = view.tx + ct*goalLocX - st*goalLocY;
    const gwy = view.ty + st*goalLocX + ct*goalLocY;
    const surfVwx = view.tvx - view.omega*(st*goalLocX + ct*goalLocY);
    const surfVwy = view.tvy + view.omega*(ct*goalLocX - st*goalLocY);
    const ex = gwx - view.px, ey = gwy - view.py, ed = Math.hypot(ex, ey);
    const desSpd = (!pushingNow && agent.plannedPath.length > 2) ? maxSpd : Math.min(maxSpd, ed*(pushingNow ? 12 : 8.5));
    let vDesX = (ed > 1e-4 ? (ex/ed)*desSpd : 0) + (pushingNow ? surfVwx*0.90 : 0);
    let vDesY = (ed > 1e-4 ? (ey/ed)*desSpd : 0) + (pushingNow ? surfVwy*0.90 : 0);

    if (agent.enablePartnerAvoidance && !pushingNow) {
      const pdx = view.px - view.ox, pdy = view.py - view.oy;
      const pd = Math.hypot(pdx, pdy);
      if (pd < 2.5 * R_PUSH && pd > 1e-4) {
        const rep = (1.0 - pd / (2.5 * R_PUSH)) * 1.15;
        vDesX += (pdx / pd) * rep;
        vDesY += (pdy / pd) * rep;
      }
    }

    const axDes = (vDesX - view.pvx)*10.5 + MU_PUSH*view.pvx;
    const ayDes = (vDesY - view.pvy)*10.5 + MU_PUSH*view.pvy;

    const b00 = model.Bx[0], b01 = model.Bx[1], b10 = model.By[0], b11 = model.By[1], reg = 0.08;
    const h00 = b00*b00+b10*b10+reg, h01 = b00*b01+b10*b11, h11 = b01*b01+b11*b11+reg;
    const det = h00*h11 - h01*h01;
    let ux = (h11*(b00*axDes+b10*ayDes) - h01*(b01*axDes+b11*ayDes)) / det;
    let uy = (-h01*(b00*axDes+b10*ayDes) + h00*(b01*axDes+b11*ayDes)) / det;

    if (agent.effSurprise > 0.30 && !agent.estInContact) {
      agent.probePhase += 0.45;
      ux += Math.cos(agent.probePhase)*4.2*agent.effSurprise;
      uy += Math.sin(agent.probePhase*1.47)*4.2*agent.effSurprise;
    }
    const uMag = Math.hypot(ux, uy);
    if (uMag > U_MAX) { ux = (ux/uMag)*U_MAX; uy = (uy/uMag)*U_MAX; }
    return { ux, uy };
  }

  // === AGENT CODE END ===

  function syncHandBusFromAgents(world, agent0, agent1) {
    const pair = [agent0, agent1];
    for (let k = 0; k < 2; k++) {
      const src = pair[k].handSignal, dst = world.handBus[k];
      dst.active = src.active; dst.phase = src.phase; dst.isAnchor = src.isAnchor;
      dst.commitScore = src.commitScore; dst.hasSpot = src.hasSpot;
      dst.rx = src.rx; dst.ry = src.ry; dst.nx = src.nx; dst.ny = src.ny;
      dst.ready = src.ready; dst.inContact = src.inContact;
      dst.twistLx = src.twistLx; dst.twistLy = src.twistLy; dst.twistW = src.twistW;
      dst.goalConf = src.goalConf; dst.estIoU = src.estIoU; dst.stalled = src.stalled;
    }
  }

  function fuseSharedTouchMaps(agent0, agent1) {
    const g0 = agent0.bumpGrid, g1 = agent1.bumpGrid;
    let c0 = 0, c1 = 0;
    for (let i = 0; i < g0.length; i++) {
      const m = g0[i] > g1[i] ? g0[i] : g1[i];
      if (m > 0.01) {
        g0[i] = 0.85 * g0[i] + 0.15 * m;
        g1[i] = 0.85 * g1[i] + 0.15 * m;
      }
      if (g0[i] >= 0.25) c0++;
      if (g1[i] >= 0.25) c1++;
    }
    agent0.mappedSolidCells = c0;
    agent1.mappedSolidCells = c1;
  }

  // ==================== Coordinator Step (Strictly Zero-Oracle Invocation!) ====================
  function stepEpisode(world, agent0, agent1, dt) {
    const view0Before = makeAgentView(world, 0, agent0.goalModel.oracleGoal, agent0.enableCoupling);
    const view1Before = makeAgentView(world, 1, agent1.goalModel.oracleGoal, agent1.enableCoupling);

    let act0, act1;
    if (world.coachTimer > 0) {
      const coachActs = computeCoachActions(world);
      act0 = coachActs[0];
      act1 = coachActs[1];
      agent0.modeText = 'COACHED: experiencing opposing pinch-carry (' + Math.ceil(world.coachTimer) + 's)';
      agent1.modeText = 'COACHED: experiencing opposing pinch-carry (' + Math.ceil(world.coachTimer) + 's)';
    } else {
      act0 = computeAction(agent0, view0Before);
      act1 = computeAction(agent1, view1Before);
      syncHandBusFromAgents(world, agent0, agent1);
    }

    const res = stepWorld(world, act0, act1, dt || DT);

    const view0After = makeAgentView(world, 0, agent0.goalModel.oracleGoal, agent0.enableCoupling);
    const view1After = makeAgentView(world, 1, agent1.goalModel.oracleGoal, agent1.enableCoupling);
    learnAgent(agent0, view0After, res.agentObs[0]);
    learnAgent(agent1, view1After, res.agentObs[1]);

    if (world.sharedTouchMap && agent0.enableCoupling && agent1.enableCoupling) {
      fuseSharedTouchMaps(agent0, agent1);
    }

    // Advance curriculum / respawn next trial if scored or Ch.1 timeout
    if (res.scored) {
      if (world.curriculumEnabled && !world.examMode) {
        const chDef = CHAPTERS[world.chapter - 1];
        const minConf = Math.min(agent0.goalModel.confidence, agent1.goalModel.confidence);
        const minLtm = Math.min(agent0.ltmCount, agent1.ltmCount);
        const canGraduate =
          (world.chapter === 1 && world.chapterSolves >= chDef.reqSolves && (minConf >= 0.58 || world.chapterSolves >= chDef.reqSolves + 3)) ||
          (world.chapter === 2 && world.chapterSolves >= chDef.reqSolves && (minLtm >= 4 || world.chapterSolves >= chDef.reqSolves + 4)) ||
          (world.chapter === 3 && world.chapterSolves >= chDef.reqSolves) ||
          (world.chapter === 4 && world.chapterSolves >= chDef.reqSolves && !world.stayInCh4);
        if (canGraduate && world.chapter < 5) {
          world.chapter++;
          world.chapterSolves = 0;
          world.chapterStartTime = world.time;
          pushWorldEvent(world, 'goal', 'Graduated → ' + CHAPTERS[world.chapter - 1].shortName);
        }
      }
      spawnCurriculumTrial(world, false);
      world.handBus[0] = createHandSignal();
      world.handBus[1] = createHandSignal();
      resetAgentForNewTrial(agent0, makeAgentView(world, 0, agent0.goalModel.oracleGoal, agent0.enableCoupling));
      resetAgentForNewTrial(agent1, makeAgentView(world, 1, agent1.goalModel.oracleGoal, agent1.enableCoupling));
    } else if (world.curriculumEnabled && !world.examMode && world.chapter === 1 &&
               (world.time - world.goalSpawnTime > 12.0 || Math.hypot(world.tx - world.gx, world.ty - world.gy) > 0.62)) {
      spawnCurriculumTrial(world, false);
      world.handBus[0] = createHandSignal();
      world.handBus[1] = createHandSignal();
      resetAgentForNewTrial(agent0, makeAgentView(world, 0, agent0.goalModel.oracleGoal, agent0.enableCoupling));
      resetAgentForNewTrial(agent1, makeAgentView(world, 1, agent1.goalModel.oracleGoal, agent1.enableCoupling));
    }

    return res;
  }

  return {
    DT, ARENA_X, ARENA_Y, OBJ_LIM_X, OBJ_LIM_Y, R_PUSH,
    T_BOXES, T_KEYPOINTS, SHAPE_DEFS, SHAPE_IDS, GRID_N, GRID_HALF, GRID_CELL, GOAL_IOU_THRESH,
    CHAPTERS, REGIMES, GOAL_CHANNELS,
    clamp, wrapAngle, computeTIoU, computeShapeIoU, computeRelGoal,
    estimatePoseAlignment, estimateLearnedGridOverlap,
    describeModel, getEstimatedTargetPose, cellToLoc, locToCell,
    createWorld, setShape, spawnCurriculumTrial, spawnFullRandomGoal,
    setChapter, setRegime, setPartnerBSabotage, startCoaching, flipRewardPad, triggerGust,
    stepWorld, makeAgentView, createAgent, computeAction, learnAgent, stepEpisode,
  };
});
