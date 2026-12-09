/* Dexterity — Mouse-in-a-Maze: 3 Co-Attached Independent Subsystems + Plastic Nonlinear Emotion Curves
 *
 * Zero-Oracle Architecture:
 *  - Simulator owns maze wall geometry, cheese coordinates, dual-component scent field (corridor diffusion
 *    + through-wall bleed), rigid-body differential drive kinematics, and narrow-FOV raycasting.
 *  - Mouse brain (between AGENT CODE START / END) NEVER accesses cheese coordinates, wall geometry,
 *    or hardcoded skill names / differential-drive equations.
 *  - 3 independent mini-learners (Left Wheel, Right Wheel, Eye Turret) learn from scratch via shared
 *    body proprioception, narrow-FOV vision, directional bumps, local scalar scent, fading path-integrated
 *    spatial habituation, and 4 nonlinear emotion curves (S, Inv-U, U, W).
 *  - Co-activated joint chords slowly consolidate across practice problems into a nameless organic
 *    skill bank (#01 .. #24) with IDs only.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.MouseMazeSim = factory();
  }
}(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  // ==================== Physical & World Constants ====================
  const DT = 1 / 60;
  const WORLD_W = 6.0;
  const WORLD_H = 4.5;
  const WALL_T = 0.14;
  const R_MOUSE = 0.16;
  const R_CHEESE = 0.17;
  const FOV_HALF = (24 * Math.PI) / 180; // Narrow +/-24 deg eye field of view (48 deg total)
  const MAX_GAZE = 1.18;                 // +/-68 deg independent eye turret sweep
  const VIS_RANGE = 3.2;
  const NUM_RAYS = 5;

  // Scent field grid (48 x 36 = 0.125 m/cell)
  const SG_W = 48;
  const SG_H = 36;
  const SG_CELL = WORLD_W / SG_W;

  // Path-integrated ego habituation grid (32 x 24 over 12m x 9m ego space -> never clips!)
  const HAB_W = 32;
  const HAB_H = 24;
  const HAB_CELL = 0.375;
  const HAB_SPAN_W = HAB_W * HAB_CELL;
  const HAB_SPAN_H = HAB_H * HAB_CELL;

  function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }
  function wrapAngle(a) {
    while (a > Math.PI) a -= 2 * Math.PI;
    while (a < -Math.PI) a += 2 * Math.PI;
    return a;
  }

  function mulberry32(seed) {
    let a = (seed >>> 0) || 1;
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // ==================== 5-Stage Practice-Problem Textbook ====================
  const STAGES = [
    {
      id: 1,
      name: 'Stage 1: Close Scent Yard',
      shortName: 'St.1 Close',
      solvesToGrad: 2,
      bleedWeight: 0.20,
      desc: 'Cheese 0.8–1.3m roughly ahead. Fast close-range scent association & initial forward + gaze skills.',
    },
    {
      id: 2,
      name: 'Stage 2: Compass Yard',
      shortName: 'St.2 Compass',
      solvesToGrad: 2,
      bleedWeight: 0.22,
      desc: 'Cheese 1.5–2.6m at wide/rear angles. Builds turning, reversal, and coarse/fine eye-scan skills.',
    },
    {
      id: 3,
      name: 'Stage 3: Wall Baffle',
      shortName: 'St.3 Baffle',
      solvesToGrad: 3,
      bleedWeight: 0.22,
      desc: 'Central wall divider with side passage. Teaches bump-to-wall visual association & eyes-lead-wheels.',
    },
    {
      id: 4,
      name: 'Stage 4: Junction Maze',
      shortName: 'St.4 Maze',
      solvesToGrad: 3,
      bleedWeight: 0.24,
      desc: 'T-junctions & dead ends. Demands active narrow-FOV scanning at turns & backing out of pockets.',
    },
    {
      id: 5,
      name: 'Stage 5: Delayed-Gratification Wall Trap',
      shortName: 'St.5 Wall Trap',
      solvesToGrad: 999,
      bleedWeight: 0.58,
      desc: 'Cheese sits right behind a thin wall (intense through-wall scent!). Mouse must walk FAR AWAY from the scent to loop around.',
    },
  ];

  // ==================== Maze Builders ====================
  function outerWalls() {
    return [
      { x0: 0, y0: 0, x1: WORLD_W, y1: WALL_T },
      { x0: 0, y0: WORLD_H - WALL_T, x1: WORLD_W, y1: WORLD_H },
      { x0: 0, y0: 0, x1: WALL_T, y1: WORLD_H },
      { x0: WORLD_W - WALL_T, y0: 0, x1: WORLD_W, y1: WORLD_H },
    ];
  }

  function buildStageLayout(stageId, variant, rng) {
    const walls = outerWalls();
    let mx = 3.0, my = 2.25, mth = 0;
    let cx = 4.0, cy = 2.25;
    let isWallTrap = false;

    if (stageId === 1) {
      mx = 2.1 + (rng() - 0.5) * 0.8;
      my = 2.25 + (rng() - 0.5) * 1.2;
      mth = (rng() - 0.5) * Math.PI * 2;
      const dist = 0.80 + rng() * 0.52;
      const off = (rng() - 0.5) * 0.65;
      cx = clamp(mx + Math.cos(mth + off) * dist, 0.55, WORLD_W - 0.55);
      cy = clamp(my + Math.sin(mth + off) * dist, 0.55, WORLD_H - 0.55);
      // Point roughly toward cheese if clamped
      mth = wrapAngle(Math.atan2(cy - my, cx - mx) + (rng() - 0.5) * 0.55);
    } else if (stageId === 2) {
      mx = 3.0 + (rng() - 0.5) * 1.2;
      my = 2.25 + (rng() - 0.5) * 1.0;
      mth = (rng() - 0.5) * Math.PI * 2;
      for (let tries = 0; tries < 20; tries++) {
        const ang = mth + (rng() < 0.5 ? 1 : -1) * (1.15 + rng() * 1.95);
        const dist = 1.45 + rng() * 1.15;
        const tx = mx + Math.cos(ang) * dist;
        const ty = my + Math.sin(ang) * dist;
        if (tx > 0.55 && tx < WORLD_W - 0.55 && ty > 0.55 && ty < WORLD_H - 0.55) {
          cx = tx; cy = ty; break;
        }
      }
    } else if (stageId === 3) {
      // Single baffle wall with opening on top or bottom
      const gapTop = (variant % 2) === 0;
      if (gapTop) {
        walls.push({ x0: 2.92, y0: WALL_T, x1: 3.08, y1: 3.25 });
      } else {
        walls.push({ x0: 2.92, y0: 1.25, x1: 3.08, y1: WORLD_H - WALL_T });
      }
      const leftStart = ((variant >> 1) % 2) === 0;
      mx = leftStart ? (1.45 + (rng() - 0.5) * 0.4) : (4.55 + (rng() - 0.5) * 0.4);
      my = gapTop ? (1.35 + rng() * 1.1) : (2.05 + rng() * 1.1);
      mth = leftStart ? ((rng() - 0.5) * 1.0) : (Math.PI + (rng() - 0.5) * 1.0);
      cx = leftStart ? (4.55 + (rng() - 0.5) * 0.5) : (1.45 + (rng() - 0.5) * 0.5);
      cy = gapTop ? (1.4 + rng() * 1.8) : (1.3 + rng() * 1.8);
    } else if (stageId === 4) {
      // T-Junction & dead-end corridor maze
      const flip = (variant % 2) === 1;
      walls.push({ x0: 1.85, y0: WALL_T, x1: 2.00, y1: 2.90 });
      walls.push({ x0: 3.85, y0: 1.55, x1: 4.00, y1: WORLD_H - WALL_T });
      // Short dead-end spur
      walls.push({ x0: 2.00, y0: 1.35, x1: 3.10, y1: 1.50 });
      if (!flip) {
        mx = 0.95; my = 0.95 + rng() * 1.2; mth = Math.PI * 0.45 + (rng() - 0.5) * 0.6;
        cx = 5.05; cy = 2.8 + (rng() - 0.5) * 1.6;
      } else {
        mx = 5.05; my = 3.55 - rng() * 1.2; mth = -Math.PI * 0.55 + (rng() - 0.5) * 0.6;
        cx = 0.95; cy = 1.1 + rng() * 1.4;
      }
    } else {
      // Stage 5: THE DELAYED-GRATIFICATION WALL TRAP!
      // Thin horizontal barrier splits lower and upper corridors; opening ONLY at the far end!
      // Mouse starts right across the thin wall from the cheese -> intense through-wall scent (~0.68),
      // forcing the mouse to walk ~4m AWAY from the cheese (scent drops to ~0.18) to loop around!
      isWallTrap = true;
      const openRight = (variant % 2) === 0;
      const startBottom = ((variant >> 1) % 2) === 0;
      if (openRight) {
        walls.push({ x0: WALL_T, y0: 2.19, x1: 4.75, y1: 2.31 });
        mx = 1.25 + (rng() - 0.5) * 0.30;
        cx = 1.25 + (rng() - 0.5) * 0.30;
      } else {
        walls.push({ x0: 1.25, y0: 2.19, x1: WORLD_W - WALL_T, y1: 2.31 });
        mx = 4.75 + (rng() - 0.5) * 0.30;
        cx = 4.75 + (rng() - 0.5) * 0.30;
      }
      if (startBottom) {
        my = 1.84 + (rng() - 0.5) * 0.14;
        cy = 2.68 + (rng() - 0.5) * 0.14;
        mth = Math.PI * 0.5 + (rng() - 0.5) * 0.35; // Facing directly toward the deceptive wall!
      } else {
        my = 2.68 + (rng() - 0.5) * 0.14;
        cy = 1.84 + (rng() - 0.5) * 0.14;
        mth = -Math.PI * 0.5 + (rng() - 0.5) * 0.35;
      }
    }

    return { walls, mx, my, mth, cx, cy, isWallTrap };
  }

  // ==================== Dual-Component Scent Field (Corridor BFS + Through-Wall Bleed) ====================
  function pointInWall(walls, x, y, pad) {
    for (let i = 0; i < walls.length; i++) {
      const w = walls[i];
      if (x >= w.x0 - pad && x <= w.x1 + pad && y >= w.y0 - pad && y <= w.y1 + pad) return true;
    }
    return false;
  }

  function buildScentGrid(world) {
    const total = SG_W * SG_H;
    const blocked = new Uint8Array(total);
    const bfsDist = new Float32Array(total);
    const scent = new Float32Array(total);
    const pathScent = new Float32Array(total);

    for (let gy = 0; gy < SG_H; gy++) {
      const y = (gy + 0.5) * SG_CELL;
      for (let gx = 0; gx < SG_W; gx++) {
        const x = (gx + 0.5) * SG_CELL;
        const idx = gy * SG_W + gx;
        blocked[idx] = pointInWall(world.walls, x, y, 0.04) ? 1 : 0;
        bfsDist[idx] = 1e6;
      }
    }

    const cgx = clamp(Math.floor(world.cx / SG_CELL), 1, SG_W - 2);
    const cgy = clamp(Math.floor(world.cy / SG_CELL), 1, SG_H - 2);
    const startIdx = cgy * SG_W + cgx;
    blocked[startIdx] = 0;
    bfsDist[startIdx] = 0;

    // Fast Dijkstra / 8-neighbor geodesic distance through open corridors
    const queue = [startIdx];
    const dirs = [
      [1, 0, SG_CELL], [-1, 0, SG_CELL], [0, 1, SG_CELL], [0, -1, SG_CELL],
      [1, 1, SG_CELL * 1.414], [1, -1, SG_CELL * 1.414], [-1, 1, SG_CELL * 1.414], [-1, -1, SG_CELL * 1.414],
    ];
    let head = 0;
    while (head < queue.length) {
      const u = queue[head++];
      const ux = u % SG_W, uy = (u - ux) / SG_W;
      const du = bfsDist[u];
      for (let d = 0; d < 8; d++) {
        const vx = ux + dirs[d][0], vy = uy + dirs[d][1];
        if (vx < 0 || vx >= SG_W || vy < 0 || vy >= SG_H) continue;
        const v = vy * SG_W + vx;
        if (blocked[v]) continue;
        const nd = du + dirs[d][2];
        if (nd < bfsDist[v] - 1e-5) {
          bfsDist[v] = nd;
          queue.push(v);
        }
      }
    }

    const stDef = STAGES[clamp(world.stage - 1, 0, STAGES.length - 1)];
    const wBleed = world.isWallTrap ? 0.72 : stDef.bleedWeight;
    const wPath = 1.0 - wBleed;
    const lambdaPath = world.isWallTrap ? 3.8 : 2.8;
    const lambdaBleed = world.isWallTrap ? 2.45 : 1.75;

    for (let gy = 0; gy < SG_H; gy++) {
      const y = (gy + 0.5) * SG_CELL;
      for (let gx = 0; gx < SG_W; gx++) {
        const x = (gx + 0.5) * SG_CELL;
        const idx = gy * SG_W + gx;
        const dEuc = Math.hypot(x - world.cx, y - world.cy);
        const sBleed = Math.exp(-dEuc / lambdaBleed);
        const sPath = bfsDist[idx] < 1e5 ? Math.exp(-bfsDist[idx] / lambdaPath) : 0;
        pathScent[idx] = sPath;
        scent[idx] = clamp(wPath * sPath + wBleed * sBleed, 0, 1);
      }
    }

    world.scentGrid = scent;
    world.scentBlocked = blocked;
    world.bfsDistGrid = bfsDist;
    // Measure start geodesic distance for delayed-gratification telemetry
    const mgx = clamp(Math.floor(world.mouse.x / SG_CELL), 0, SG_W - 1);
    const mgy = clamp(Math.floor(world.mouse.y / SG_CELL), 0, SG_H - 1);
    world.trialStartGeodesic = bfsDist[mgy * SG_W + mgx];
    world.trialStartEuclid = Math.hypot(world.mouse.x - world.cx, world.mouse.y - world.cy);
    world.trialMinScentSeen = sampleScent(world, world.mouse.x, world.mouse.y);
    world.trialStartScent = world.trialMinScentSeen;
  }

  function sampleScent(world, x, y) {
    const fx = clamp(x / SG_CELL - 0.5, 0, SG_W - 1.001);
    const fy = clamp(y / SG_CELL - 0.5, 0, SG_H - 1.001);
    const x0 = Math.floor(fx), y0 = Math.floor(fy);
    const x1 = Math.min(SG_W - 1, x0 + 1), y1 = Math.min(SG_H - 1, y0 + 1);
    const wx = fx - x0, wy = fy - y0;
    const g = world.scentGrid;
    const v00 = g[y0 * SG_W + x0], v10 = g[y0 * SG_W + x1];
    const v01 = g[y1 * SG_W + x0], v11 = g[y1 * SG_W + x1];
    return (v00 * (1 - wx) + v10 * wx) * (1 - wy) + (v01 * (1 - wx) + v11 * wx) * wy;
  }

  // ==================== Raycasting for Narrow-FOV Eyes ====================
  function rayRectDist(ox, oy, dx, dy, r, maxD) {
    let tmin = 0, tmax = maxD;
    if (Math.abs(dx) < 1e-8) {
      if (ox < r.x0 || ox > r.x1) return maxD;
    } else {
      let t1 = (r.x0 - ox) / dx, t2 = (r.x1 - ox) / dx;
      if (t1 > t2) { const tmp = t1; t1 = t2; t2 = tmp; }
      if (t1 > tmin) tmin = t1;
      if (t2 < tmax) tmax = t2;
      if (tmin > tmax) return maxD;
    }
    if (Math.abs(dy) < 1e-8) {
      if (oy < r.y0 || oy > r.y1) return maxD;
    } else {
      let t1 = (r.y0 - oy) / dy, t2 = (r.y1 - oy) / dy;
      if (t1 > t2) { const tmp = t1; t1 = t2; t2 = tmp; }
      if (t1 > tmin) tmin = t1;
      if (t2 < tmax) tmax = t2;
      if (tmin > tmax) return maxD;
    }
    return tmin >= 0 ? tmin : maxD;
  }

  function rayCircleDist(ox, oy, dx, dy, cx, cy, rad, maxD) {
    const fx = ox - cx, fy = oy - cy;
    const b = 2 * (fx * dx + fy * dy);
    const c = fx * fx + fy * fy - rad * rad;
    const disc = b * b - 4 * c;
    if (disc < 0) return maxD;
    const sq = Math.sqrt(disc);
    const t1 = (-b - sq) * 0.5;
    if (t1 >= 0 && t1 < maxD) return t1;
    const t2 = (-b + sq) * 0.5;
    if (t2 >= 0 && t2 < maxD) return t2;
    return maxD;
  }

  function castEyeRays(world) {
    const m = world.mouse;
    const baseAng = m.theta + m.gaze;
    const rays = new Array(NUM_RAYS);
    let sumD = 0, minD = VIS_RANGE, sumL = 0, sumR = 0;
    let cheeseBest = 0, cheeseOffSum = 0, cheeseW = 0;

    for (let i = 0; i < NUM_RAYS; i++) {
      const frac = NUM_RAYS === 1 ? 0 : (i / (NUM_RAYS - 1)) * 2 - 1; // -1 .. +1
      const ang = baseAng + frac * FOV_HALF;
      const dx = Math.cos(ang), dy = Math.sin(ang);
      let wDist = VIS_RANGE;
      for (let w = 0; w < world.walls.length; w++) {
        const d = rayRectDist(m.x, m.y, dx, dy, world.walls[w], wDist);
        if (d < wDist) wDist = d;
      }
      const cDist = rayCircleDist(m.x, m.y, dx, dy, world.cx, world.cy, R_CHEESE + 0.05, wDist);
      const hitCheese = cDist < wDist - 0.01;
      const effDist = hitCheese ? cDist : wDist;

      rays[i] = {
        ang, frac,
        dist: effDist,
        normDist: clamp(effDist / VIS_RANGE, 0, 1),
        wallDist: wDist,
        hitCheese,
      };
      const nd = clamp(wDist / VIS_RANGE, 0, 1);
      sumD += nd;
      if (wDist < minD) minD = wDist;
      if (frac < 0) sumL += nd;
      else if (frac > 0) sumR += nd;
      if (hitCheese) {
        const str = clamp(1.0 - cDist / VIS_RANGE, 0.15, 1.0);
        if (str > cheeseBest) cheeseBest = str;
        cheeseOffSum += frac * str;
        cheeseW += str;
      }
    }

    const vis = {
      rays,
      visOpen: sumD / NUM_RAYS,
      visOpenL: sumL / Math.max(1, Math.floor(NUM_RAYS / 2)),
      visOpenR: sumR / Math.max(1, Math.floor(NUM_RAYS / 2)),
      visMin: clamp(minD / VIS_RANGE, 0, 1),
      visCheese: cheeseBest,
      visCheeseOff: cheeseW > 0 ? clamp(cheeseOffSum / cheeseW, -1, 1) : 0,
    };
    world.lastVis = vis;
    return vis;
  }

  // ==================== World Creation & Physics Step ====================
  function createWorld(seed, opts) {
    opts = opts || {};
    const rng = mulberry32(seed || 101);
    const startStage = clamp(opts.startStage || 1, 1, STAGES.length);
    const world = {
      seed: seed || 101,
      rng,
      time: 0,
      curriculumEnabled: opts.curriculumEnabled !== false,
      stage: startStage,
      stageSolves: 0,
      trialVariant: 0,
      trialTime: 0,
      trialTimeout: opts.trialTimeout || 48.0,
      walls: [],
      cx: 4.0, cy: 2.25,
      isWallTrap: false,
      scentGrid: null,
      scentBlocked: null,
      bfsDistGrid: null,
      trialStartGeodesic: 0,
      trialStartEuclid: 0,
      trialStartScent: 0,
      trialMinScentSeen: 1,
      mouse: {
        x: 2.0, y: 2.25, theta: 0,
        vx: 0, vy: 0, omega: 0,
        gaze: 0, gazeVel: 0,
        uL: 0, uR: 0, uEye: 0,
        bumpMag: 0, bumpFront: 0, bumpLeft: 0, bumpRight: 0, bumpRear: 0,
        prevScent: 0, curScent: 0, dScent: 0,
        trail: [],
      },
      lastVis: null,
      cheeseFlash: 0,
      cheeseCount: 0,
      wallTrapSolves: 0,
      wallTrapAttempts: 0,
      delayedDetourSolves: 0,
      totalBumps: 0,
      bumpTime: 0,
      stageHistory: [],
      events: [],
    };
    spawnTrial(world, false);
    return world;
  }

  function pushEvent(world, kind, text) {
    world.events.push({ t: world.time, kind, text });
    if (world.events.length > 48) world.events.shift();
  }

  function spawnTrial(world, countAttempt) {
    if (countAttempt && world.isWallTrap) world.wallTrapAttempts++;
    const layout = buildStageLayout(world.stage, world.trialVariant++, world.rng);
    world.walls = layout.walls;
    world.cx = layout.cx;
    world.cy = layout.cy;
    world.isWallTrap = layout.isWallTrap;
    world.trialTime = 0;

    const m = world.mouse;
    m.x = layout.mx; m.y = layout.my; m.theta = layout.mth;
    m.vx = 0; m.vy = 0; m.omega = 0;
    m.gaze = 0; m.gazeVel = 0;
    m.uL = 0; m.uR = 0; m.uEye = 0;
    m.bumpMag = 0; m.bumpFront = 0; m.bumpLeft = 0; m.bumpRight = 0; m.bumpRear = 0;
    m.trail = [[m.x, m.y]];

    buildScentGrid(world);
    const s0 = sampleScent(world, m.x, m.y);
    m.curScent = s0;
    m.prevScent = s0;
    m.dScent = 0;
    castEyeRays(world);
  }

  function setStage(world, stageId) {
    world.stage = clamp(stageId, 1, STAGES.length);
    world.stageSolves = 0;
    spawnTrial(world, false);
    pushEvent(world, 'stage', 'Switched to ' + STAGES[world.stage - 1].name);
  }

  function dropCheeseAt(world, x, y) {
    const nx = clamp(x, WALL_T + R_CHEESE + 0.05, WORLD_W - WALL_T - R_CHEESE - 0.05);
    const ny = clamp(y, WALL_T + R_CHEESE + 0.05, WORLD_H - WALL_T - R_CHEESE - 0.05);
    if (pointInWall(world.walls, nx, ny, R_CHEESE * 0.7)) return false;
    world.cx = nx; world.cy = ny;
    buildScentGrid(world);
    const s0 = sampleScent(world, world.mouse.x, world.mouse.y);
    world.mouse.curScent = s0; world.mouse.prevScent = s0; world.mouse.dScent = 0;
    castEyeRays(world);
    pushEvent(world, 'cheese', 'Cheese moved manually to (' + nx.toFixed(1) + ', ' + ny.toFixed(1) + ')');
    return true;
  }

  function stepWorld(world, cmd, dt) {
    dt = dt || DT;
    world.time += dt;
    world.trialTime += dt;
    if (world.cheeseFlash > 0) world.cheeseFlash = Math.max(0, world.cheeseFlash - dt * 1.8);

    const m = world.mouse;
    m.uL = clamp(cmd.uL || 0, -1, 1);
    m.uR = clamp(cmd.uR || 0, -1, 1);
    m.uEye = clamp(cmd.uEye || 0, -1, 1);

    // 1. Co-attached rigid-body differential-drive chassis physics (simulator-only!)
    const ct = Math.cos(m.theta), st = Math.sin(m.theta);
    let vFwd = m.vx * ct + m.vy * st;
    let vLat = -m.vx * st + m.vy * ct;

    const fwdAccel = 3.45 * (m.uL + m.uR);
    const yawAccel = 10.5 * (m.uR - m.uL);
    vFwd = (vFwd + fwdAccel * dt) * Math.exp(-4.6 * dt);
    vLat = vLat * Math.exp(-14.0 * dt); // Non-holonomic tire grip
    m.omega = clamp((m.omega + yawAccel * dt) * Math.exp(-5.0 * dt), -4.5, 4.5);

    m.theta = wrapAngle(m.theta + m.omega * dt);
    const ct2 = Math.cos(m.theta), st2 = Math.sin(m.theta);
    m.vx = vFwd * ct2 - vLat * st2;
    m.vy = vFwd * st2 + vLat * ct2;
    m.x += m.vx * dt;
    m.y += m.vy * dt;

    // 2. Independent Eye Turret physics (fast, bump-free narrow-FOV scanning)
    const prevGaze = m.gaze;
    m.gaze = clamp(m.gaze + m.uEye * 3.1 * dt, -MAX_GAZE, MAX_GAZE);
    m.gazeVel = (m.gaze - prevGaze) / dt;

    // 3. Circle-vs-AABB Wall Collision + Directional Bump Sensor
    let bMag = 0, bFront = 0, bLeft = 0, bRight = 0, bRear = 0;
    for (let iter = 0; iter < 2; iter++) {
      for (let i = 0; i < world.walls.length; i++) {
        const w = world.walls[i];
        const qx = clamp(m.x, w.x0, w.x1);
        const qy = clamp(m.y, w.y0, w.y1);
        let dx = m.x - qx, dy = m.y - qy;
        const d2 = dx * dx + dy * dy;
        if (d2 < R_MOUSE * R_MOUSE) {
          let d = Math.sqrt(d2);
          let nx, ny;
          if (d > 1e-6) {
            nx = dx / d; ny = dy / d;
          } else {
            // Inside box fallback: push out nearest edge
            const dl = Math.abs(m.x - w.x0), dr = Math.abs(w.x1 - m.x);
            const db = Math.abs(m.y - w.y0), dtE = Math.abs(w.y1 - m.y);
            const mn = Math.min(dl, dr, db, dtE);
            if (mn === dl) { nx = -1; ny = 0; }
            else if (mn === dr) { nx = 1; ny = 0; }
            else if (mn === db) { nx = 0; ny = -1; }
            else { nx = 0; ny = 1; }
            d = 0;
          }
          const pen = R_MOUSE - d;
          m.x += nx * pen;
          m.y += ny * pen;
          const vn = m.vx * nx + m.vy * ny;
          if (vn < 0) {
            m.vx -= nx * vn * 1.12;
            m.vy -= ny * vn * 1.12;
          }
          // Contact direction FROM mouse TO wall = (-nx, -ny), transformed into mouse body frame!
          const wDirX = -nx, wDirY = -ny;
          const locFwd = wDirX * ct2 + wDirY * st2;
          const locLeft = -wDirX * st2 + wDirY * ct2;
          const impact = clamp(pen * 18.0 + Math.max(0, -vn) * 0.85, 0.25, 1.0);
          if (impact > bMag) bMag = impact;
          if (locFwd > 0.35) bFront = Math.max(bFront, impact * locFwd);
          if (locFwd < -0.35) bRear = Math.max(bRear, impact * (-locFwd));
          if (locLeft > 0.30) bLeft = Math.max(bLeft, impact * locLeft);
          if (locLeft < -0.30) bRight = Math.max(bRight, impact * (-locLeft));
        }
      }
    }
    const wasBumping = m.bumpMag > 0.22;
    m.bumpMag = bMag;
    m.bumpFront = bFront;
    m.bumpLeft = bLeft;
    m.bumpRight = bRight;
    m.bumpRear = bRear;
    if (bMag > 0.22) {
      world.bumpTime += dt;
      if (!wasBumping) world.totalBumps++;
    }

    // 4. Olfactory Sampling & Narrow-FOV Vision
    m.prevScent = m.curScent;
    const rawScent = sampleScent(world, m.x, m.y);
    const noise = (world.rng() - 0.5) * 0.008;
    m.curScent = clamp(rawScent + noise, 0, 1);
    m.dScent = m.curScent - m.prevScent;
    if (rawScent < world.trialMinScentSeen) world.trialMinScentSeen = rawScent;

    const vis = castEyeRays(world);

    if (Math.floor(world.time * 12) !== Math.floor((world.time - dt) * 12)) {
      m.trail.push([m.x, m.y]);
      if (m.trail.length > 90) m.trail.shift();
    }

    // 5. Cheese Reward & Practice Stage Progression
    const dCheese = Math.hypot(m.x - world.cx, m.y - world.cy);
    let ateCheese = false, timedOut = false, newTrial = false;
    if (dCheese < R_MOUSE + R_CHEESE + 0.03) {
      ateCheese = true;
      world.cheeseCount++;
      world.stageSolves++;
      world.cheeseFlash = 1.0;

      const detourDrop = world.trialStartScent - world.trialMinScentSeen;
      const wasDetour = world.isWallTrap && detourDrop > 0.14;
      if (world.isWallTrap) {
        world.wallTrapSolves++;
        world.wallTrapAttempts++;
        if (wasDetour) world.delayedDetourSolves++;
      }

      world.stageHistory.push({
        t: world.time, stage: world.stage, dur: world.trialTime,
        detour: wasDetour, scentDrop: detourDrop,
      });
      pushEvent(
        world, 'cheese',
        (wasDetour ? 'DELAYED GRATIFICATION! ' : 'Ate cheese! ') +
        'St.' + world.stage + ' in ' + world.trialTime.toFixed(1) + 's' +
        (wasDetour ? ' (scent dipped -' + Math.round(detourDrop * 100) + '%)' : '')
      );

      const stDef = STAGES[world.stage - 1];
      if (world.curriculumEnabled && world.stage < STAGES.length && world.stageSolves >= stDef.solvesToGrad) {
        world.stage++;
        world.stageSolves = 0;
        pushEvent(world, 'stage', 'Graduated → ' + STAGES[world.stage - 1].name + '!');
      }
      spawnTrial(world, false);
      newTrial = true;
    } else if (world.trialTime >= world.trialTimeout) {
      timedOut = true;
      pushEvent(world, 'timeout', 'Trial timeout on St.' + world.stage + ' (' + world.trialTimeout.toFixed(0) + 's) — respawning');
      spawnTrial(world, true);
      newTrial = true;
    }

    return { ateCheese, timedOut, newTrial, vis };
  }

  // Build strict zero-oracle egocentric sensory view for the Mouse Brain
  function makeSensoryView(world, stepRes) {
    const m = world.mouse;
    const vis = world.lastVis || castEyeRays(world);
    const ct = Math.cos(m.theta), st = Math.sin(m.theta);
    const bodyFwd = m.vx * ct + m.vy * st;
    return {
      time: world.time,
      scent: m.curScent,
      dScent: m.dScent,
      bumpMag: m.bumpMag,
      bumpFront: m.bumpFront,
      bumpLeft: m.bumpLeft,
      bumpRight: m.bumpRight,
      bumpRear: m.bumpRear,
      visOpen: vis.visOpen,
      visOpenL: vis.visOpenL,
      visOpenR: vis.visOpenR,
      visMin: vis.visMin,
      visCheese: vis.visCheese,
      visCheeseOff: vis.visCheeseOff,
      gaze: m.gaze,
      gazeVel: m.gazeVel,
      bodyFwd,
      bodyYaw: m.omega,
      ateCheese: stepRes ? stepRes.ateCheese : false,
      timedOut: stepRes ? stepRes.timedOut : false,
      newTrial: stepRes ? stepRes.newTrial : false,
    };
  }

  // === AGENT CODE START (audited by Zero-Oracle Static Leak Guard) ===

  // ==================== Nonlinear Emotion Curves (S, Inv-U, U, W) ====================
  function createDefaultCurves() {
    return {
      // S-curve (Sigmoid): Motor urgency & persistence vs Hunger
      urgencyS: { x0: 0.46, k: 6.8, floor: 0.34 },
      // Inverted-U (Yerkes-Dodson): Fine tracking / precision vs Arousal
      focusInvU: { mu: 0.46, sigma: 0.24, floor: 0.16 },
      // U-curve: Wide eye scan & exploration at BOTH extremes (lost low signal OR trapped high stress)
      scanU: { mu: 0.44, sigma: 0.24, base: 0.16 },
      // W-curve: Non-monotonic scent-approach valence (explore -> trail follow -> TRAP DIP -> visual terminal lock!)
      // Both Plastic A and Fixed B start with this exact same gentle innate dip:
      // enough to hesitate and attempt brief detours, while Plastic A slowly deepens it through Wall-Trap experience!
      approachW: {
        leftH: 0.34,
        midPeakX: 0.38, midPeakH: 0.86, midPeakW: 0.14,
        dipX: 0.78, dipDepth: 0.22, dipW: 0.12,
        rightX: 0.96, rightH: 1.05, rightW: 0.10,
      },
    };
  }

  function cloneCurves(c) {
    return {
      urgencyS: Object.assign({}, c.urgencyS),
      focusInvU: Object.assign({}, c.focusInvU),
      scanU: Object.assign({}, c.scanU),
      approachW: Object.assign({}, c.approachW),
    };
  }

  function evalUrgencyS(p, x) {
    return clamp(p.floor + (1 - p.floor) / (1 + Math.exp(-p.k * (x - p.x0))), 0, 1);
  }

  function evalFocusInvU(p, x) {
    const z = (x - p.mu) / Math.max(0.06, p.sigma);
    return clamp(p.floor + (1 - p.floor) * Math.exp(-0.5 * z * z), 0, 1);
  }

  function evalScanU(p, x) {
    const z = (x - p.mu) / Math.max(0.06, p.sigma);
    return clamp(1.0 - (1.0 - p.base) * Math.exp(-0.5 * z * z), 0, 1);
  }

  function evalApproachW(p, x) {
    const zL = (x - 0.0) / 0.13;
    const zM = (x - p.midPeakX) / Math.max(0.06, p.midPeakW);
    const zD = (x - p.dipX) / Math.max(0.06, p.dipW);
    const zR = (x - p.rightX) / Math.max(0.05, p.rightW);
    const y = 0.05
      + p.leftH * Math.exp(-0.5 * zL * zL)
      + p.midPeakH * Math.exp(-0.5 * zM * zM)
      - p.dipDepth * Math.exp(-0.5 * zD * zD)
      + p.rightH * Math.exp(-0.5 * zR * zR);
    return clamp(y, -0.95, 1.0);
  }

  // ==================== Independent Co-Attached Mini-Learners (Left Wheel, Right Wheel, Eye Gaze) ====================
  const ACTIONS = [-1.0, -0.45, 0.0, 0.45, 1.0];
  const N_ACT = ACTIONS.length;
  const N_FEAT = 18;

  function createMiniLearner(name, kind, rng) {
    const W = [];
    for (let a = 0; a < N_ACT; a++) {
      const row = new Float32Array(N_FEAT);
      for (let f = 0; f < N_FEAT; f++) row[f] = (rng() - 0.5) * 0.02;
      W.push(row);
    }
    return {
      name,
      kind, // 'wheel' | 'eye' — purely distinguishes own local sensorimotor channel, ZERO pre-wired signs!
      W,
      // Online learned local actuator -> shared-chassis kinematics (starts at 0.0: zero pre-wired differential drive!)
      gFwd: 0.0,
      gYaw: 0.0,
      gGaze: 0.0,
      bodyConf: 0.0, // Slowly rises 0 -> 1 as this subsystem learns how its motor moves the shared chassis!
      lastActIdx: 2,
      lastVal: 0,
      lastProbs: [0.2, 0.2, 0.2, 0.2, 0.2],
      qSpread: 0,
      updates: 0,
    };
  }

  function extractContextFeatures(brain, view) {
    const f = new Float32Array(N_FEAT);
    const det = brain.detourActive ? 1.0 : 0.0;
    const visClear = clamp((view.visOpen - 0.20) / 0.52, 0, 1);
    const wallClose = clamp((0.34 - view.visMin) / 0.28, 0, 1);
    const gazePos = clamp(view.gaze / MAX_GAZE, 0, 1);
    const gazeNeg = clamp(-view.gaze / MAX_GAZE, 0, 1);
    const dS = clamp((brain.dScentSmooth || view.dScent) * 140.0, -1, 1);
    const chVis = clamp(view.visCheese * 1.45, 0, 1);
    const novSign = clamp((brain.visNoveltyAhead - brain.localNovelty) * 1.8, -1, 1);

    f[0] = 0.55;
    f[1] = view.bumpFront;
    f[2] = view.bumpLeft;
    f[3] = view.bumpRight;
    f[4] = wallClose * (0.25 + 0.75 * brain.wWallBump);
    f[5] = visClear * (1.0 - wallClose);
    f[6] = clamp((view.visOpenR - view.visOpenL) * 2.4, -1, 1);
    f[7] = gazePos * (0.4 + 0.8 * visClear + 1.2 * chVis);
    f[8] = gazeNeg * (0.4 + 0.8 * visClear + 1.2 * chVis);
    f[9] = chVis * (1.0 - Math.abs(view.visCheeseOff));
    f[10] = chVis * clamp(view.visCheeseOff * 1.4, -1, 1);
    f[11] = dS * (det ? -0.75 : 1.0);
    f[12] = det;
    f[13] = clamp(brain.visNoveltyAhead, 0, 1) * visClear * (0.35 + 0.85 * det);
    f[14] = clamp(novSign, 0, 1);
    f[15] = clamp(brain.gazeOpenBias, -1, 1);
    f[16] = clamp(view.bodyYaw / 2.2, -1, 1);
    f[17] = clamp(view.scent, 0, 1);
    return f;
  }

  function dotFeat(w, f) {
    let s = 0;
    for (let i = 0; i < N_FEAT; i++) s += w[i] * f[i];
    return s;
  }

  // Each independent mini-learner learns ONLY its own actuator's effect on shared body proprioception!
  // Zero hardcoded signs: Left Wheel discovers (gFwd > 0, gYaw < 0), Right Wheel discovers (gFwd > 0, gYaw > 0),
  // Eye Gaze discovers (gGaze > 0) purely by moving and feeling shared chassis kinematics!
  function updateLocalBodyModel(learner, uApplied, obsFwd, obsYaw, obsGazeVel, bumpMag, lr) {
    if (Math.abs(uApplied) < 0.15) return;
    if (learner.kind === 'wheel' && bumpMag < 0.15) {
      // Orthogonal local vestibular gating:
      // Otolith updates gFwd during translational motion; semicircular canal updates gYaw during rotational motion.
      // Zero partner-wheel knowledge — prevents turning-in-place from erasing gFwd and straight-driving from erasing gYaw!
      if (Math.abs(obsFwd) > 0.18 && Math.abs(obsYaw) < 0.75) {
        const errFwd = clamp(obsFwd - learner.gFwd * uApplied, -1.5, 1.5);
        learner.gFwd = clamp(learner.gFwd + lr * 0.65 * errFwd * uApplied, -1.6, 1.6);
      }
      if (Math.abs(obsYaw) > 0.45 && Math.abs(obsFwd) < 0.55) {
        const errYaw = clamp(obsYaw - learner.gYaw * uApplied, -3.5, 3.5);
        learner.gYaw = clamp(learner.gYaw + lr * 0.75 * errYaw * uApplied, -3.5, 3.5);
      }
      const mag = Math.hypot(learner.gFwd, learner.gYaw * 0.45);
      learner.bodyConf = clamp(learner.bodyConf + lr * 0.11 * clamp(mag, 0, 1), 0, 1);
    } else if (learner.kind === 'eye') {
      const errG = clamp(obsGazeVel - learner.gGaze * uApplied, -3.5, 3.5);
      learner.gGaze = clamp(learner.gGaze + lr * 0.65 * errG * uApplied, -4.0, 4.0);
      learner.bodyConf = clamp(learner.bodyConf + lr * 0.14 * clamp(Math.abs(learner.gGaze) * 0.4, 0, 1), 0, 1);
    }
  }

  // Independent egocentric action scoring for each co-attached subsystem using its OWN learned body model + local Q-values!
  function selectMiniAction(learner, brain, view, feat, desFwd, desYaw, desGazeVel, temp, rng) {
    const qs = new Float32Array(N_ACT);
    let maxQ = -1e9, minQ = 1e9;
    const conf = learner.bodyConf;

    for (let a = 0; a < N_ACT; a++) {
      const u = ACTIONS[a];
      const qHabit = dotFeat(learner.W[a], feat);
      let qModel = 0;
      if (conf > 0.08) {
        if (learner.kind === 'wheel') {
          // Score how well THIS wheel's own learned (gFwd, gYaw) advances the current neuromodulated body drive!
          // Dimensionally normalized by own learned gain magnitude so crisp yaw learning never stalls forward arcs.
          const nFwd = (learner.gFwd / Math.max(0.45, Math.abs(learner.gFwd))) * u;
          const nYaw = (learner.gYaw / Math.max(0.85, Math.abs(learner.gYaw))) * u;
          qModel = 1.20 * nFwd * desFwd + 0.72 * nYaw * (desYaw * 0.52) - 0.12 * u * u;
        } else {
          // Score how well Eye Gaze's own learned gGaze moves toward the desired perceptual scan/fixation velocity!
          const predG = learner.gGaze * u;
          const gErr = predG - desGazeVel;
          qModel = -0.35 * gErr * gErr + 0.25 * predG * desGazeVel;
        }
      }
      const q = (1.0 - 0.72 * conf) * qHabit + (0.72 * conf) * qModel + 0.35 * qHabit;
      qs[a] = q;
      if (q > maxQ) maxQ = q;
      if (q < minQ) minQ = q;
    }
    learner.qSpread = 0.92 * learner.qSpread + 0.08 * (maxQ - minQ);

    const invT = 1.0 / Math.max(0.05, temp);
    let sumE = 0;
    const exps = new Float32Array(N_ACT);
    for (let a = 0; a < N_ACT; a++) {
      const e = Math.exp(clamp((qs[a] - maxQ) * invT, -12, 0));
      exps[a] = e;
      sumE += e;
    }
    for (let a = 0; a < N_ACT; a++) learner.lastProbs[a] = exps[a] / sumE;

    let r = rng() * sumE;
    let chosen = N_ACT - 1;
    for (let a = 0; a < N_ACT; a++) {
      r -= exps[a];
      if (r <= 0) { chosen = a; break; }
    }
    learner.lastActIdx = chosen;
    learner.lastVal = qs[chosen];
    return chosen;
  }

  function updateMiniLearner(learner, prevFeat, actIdx, target, lr) {
    const w = learner.W[actIdx];
    const pred = dotFeat(w, prevFeat);
    const err = clamp(target - pred, -2.5, 2.5);
    let norm2 = 0.8;
    for (let i = 0; i < N_FEAT; i++) norm2 += prevFeat[i] * prevFeat[i];
    const step = (lr * err) / norm2;
    for (let i = 0; i < N_FEAT; i++) {
      w[i] = clamp(w[i] * 0.9999 + step * prevFeat[i], -4.0, 4.0);
    }
    learner.updates++;
  }

  // ==================== Egocentric Path-Integrated Spatial Habituation ====================
  function resetHabituation(brain) {
    brain.habGrid.fill(0);
    brain.egoX = HAB_SPAN_W * 0.5;
    brain.egoY = HAB_SPAN_H * 0.5;
    brain.egoTheta = 0;
    brain.localNovelty = 1.0;
    brain.visNoveltyAhead = 1.0;
  }

  function sampleHabGrid(grid, ex, ey) {
    const gx = clamp(Math.floor(ex / HAB_CELL), 0, HAB_W - 1);
    const gy = clamp(Math.floor(ey / HAB_CELL), 0, HAB_H - 1);
    return grid[gy * HAB_W + gx];
  }

  function updatePathHabituation(brain, view, dt) {
    // Pure vestibular path integration in 12m x 9m ego frame (zero GPS oracle, never clips!)
    brain.egoTheta = wrapAngle(brain.egoTheta + view.bodyYaw * dt);
    brain.egoX = clamp(brain.egoX + Math.cos(brain.egoTheta) * view.bodyFwd * dt, 0.2, HAB_SPAN_W - 0.2);
    brain.egoY = clamp(brain.egoY + Math.sin(brain.egoTheta) * view.bodyFwd * dt, 0.2, HAB_SPAN_H - 0.2);

    const decay = Math.exp(-dt / 42.0);
    const g = brain.habGrid;
    for (let i = 0; i < g.length; i++) g[i] *= decay;

    const gx = clamp(Math.floor(brain.egoX / HAB_CELL), 0, HAB_W - 1);
    const gy = clamp(Math.floor(brain.egoY / HAB_CELL), 0, HAB_H - 1);
    const idxCur = gy * HAB_W + gx;
    brain.localNovelty = 1.0 - g[idxCur];

    // Stamp ONLY current cell so unvisited corridor ahead genuinely reads high novelty (~1.0)!
    const stampRate = (0.38 + 0.80 * brain.frustration + 0.65 * view.bumpMag) * dt;
    g[idxCur] = clamp(g[idxCur] + stampRate, 0, 1);

    // Project novelty along narrow-FOV gaze ray (only as far as unobstructed wall!)
    const lookDist = Math.min(1.20, view.visOpen * VIS_RANGE * 0.72);
    const lookAng = brain.egoTheta + view.gaze;
    const lx = clamp(brain.egoX + Math.cos(lookAng) * lookDist, 0.2, HAB_SPAN_W - 0.2);
    const ly = clamp(brain.egoY + Math.sin(lookAng) * lookDist, 0.2, HAB_SPAN_H - 0.2);
    const aheadFam = sampleHabGrid(g, lx, ly);
    brain.visNoveltyAhead = (lookDist > 0.30) ? (1.0 - aheadFam) : 0.0;
  }

  // ==================== Organic Nameless Skill Bank (#01 .. #24) ====================
  function featCosine(a, b) {
    let dot = 0, na = 0, nb = 0;
    for (let i = 1; i < N_FEAT; i++) { dot += a[i] * b[i]; na += a[i] * a[i]; nb += b[i] * b[i]; }
    return (na > 1e-5 && nb > 1e-5) ? dot / Math.sqrt(na * nb) : 0;
  }

  function consolidateSkillChunk(brain, chunk) {
    const skills = brain.skills;

    if (brain.activeSkillId != null) {
      for (let i = 0; i < skills.length; i++) {
        if (skills[i].id === brain.activeSkillId) {
          const s = skills[i];
          s.avgReward = 0.84 * s.avgReward + 0.16 * chunk.reward;
          s.lastUsed = brain.age;
          if (chunk.reward < -0.10) {
            s.strength = Math.max(0.08, s.strength - 0.040);
            if (s.strength < 0.45) s.ltm = false;
          } else if (chunk.reward > 0.14 || chunk.ateCheese) {
            const gain = chunk.ateCheese ? 0.065 : clamp(0.015 + chunk.reward * 0.020, 0.01, 0.038);
            s.strength = clamp(s.strength + gain, 0, 1);
            if (s.strength >= 0.62) s.ltm = true;
            s.uses++;
          }
          break;
        }
      }
    }

    if (chunk.reward < 0.14 && !chunk.ateCheese) {
      let ltmCount = 0;
      for (let i = 0; i < skills.length; i++) if (skills[i].ltm) ltmCount++;
      brain.ltmCount = ltmCount;
      return;
    }

    const uL = chunk.uL, uR = chunk.uR, uEye = chunk.uEye;
    let bestIdx = -1, bestDist = 1e9;
    for (let i = 0; i < skills.length; i++) {
      const s = skills[i];
      const uDist = Math.hypot(s.uL - uL, s.uR - uR, (s.uEye - uEye) * 0.85);
      const cSim = featCosine(s.ctxProto, chunk.ctx);
      if (Math.abs(s.ctxProto[12] - chunk.ctx[12]) > 0.45) continue;
      if (uDist < 0.45 && cSim > 0.62 && uDist < bestDist) {
        bestDist = uDist;
        bestIdx = i;
      }
    }

    if (bestIdx >= 0) {
      const s = skills[bestIdx];
      const lr = s.ltm ? 0.035 : 0.08;
      s.uL = clamp((1 - lr) * s.uL + lr * uL, -1, 1);
      s.uR = clamp((1 - lr) * s.uR + lr * uR, -1, 1);
      s.uEye = clamp((1 - lr) * s.uEye + lr * uEye, -1, 1);
      for (let i = 0; i < N_FEAT; i++) s.ctxProto[i] = (1 - lr) * s.ctxProto[i] + lr * chunk.ctx[i];
      s.avgFwd = 0.88 * s.avgFwd + 0.12 * chunk.avgFwd;
      s.avgYaw = 0.88 * s.avgYaw + 0.12 * chunk.avgYaw;
      s.avgGaze = 0.88 * s.avgGaze + 0.12 * chunk.avgGaze;
      s.avgReward = 0.85 * s.avgReward + 0.15 * chunk.reward;
      s.uses++;
      s.lastUsed = brain.age;
      // Slow consolidation: takes ~18-25 clean repetitions across practice problems to cross LTM 0.62!
      const gain = chunk.ateCheese ? 0.065 : clamp(0.015 + chunk.reward * 0.020, 0.01, 0.038);
      s.strength = clamp(s.strength + gain, 0, 1);
      if (s.strength >= 0.62) s.ltm = true;
    } else if (skills.length < brain.maxSkills) {
      skills.push({
        id: brain.nextSkillId++, // IDs ONLY — zero hardcoded skill names!
        uL, uR, uEye,
        ctxProto: chunk.ctx.slice(),
        avgFwd: chunk.avgFwd,
        avgYaw: chunk.avgYaw,
        avgGaze: chunk.avgGaze,
        avgReward: chunk.reward,
        strength: chunk.ateCheese ? 0.22 : 0.14,
        uses: 1,
        ltm: false,
        createdAt: brain.age,
        lastUsed: brain.age,
      });
    } else {
      let weakIdx = -1, weakStr = 0.55;
      for (let i = 0; i < skills.length; i++) {
        if (!skills[i].ltm && skills[i].strength < weakStr) {
          weakStr = skills[i].strength; weakIdx = i;
        }
      }
      if (weakIdx >= 0) {
        skills[weakIdx] = {
          id: brain.nextSkillId++,
          uL, uR, uEye,
          ctxProto: chunk.ctx.slice(),
          avgFwd: chunk.avgFwd,
          avgYaw: chunk.avgYaw,
          avgGaze: chunk.avgGaze,
          avgReward: chunk.reward,
          strength: 0.14,
          uses: 1,
          ltm: false,
          createdAt: brain.age,
          lastUsed: brain.age,
        };
      }
    }

    let ltmCount = 0;
    for (let i = skills.length - 1; i >= 0; i--) {
      const s = skills[i];
      if (!s.ltm && (brain.age - s.lastUsed > 28.0 || s.avgReward < -0.15)) {
        s.strength -= 0.02;
        if (s.strength < 0.06) { skills.splice(i, 1); continue; }
      }
      if (s.ltm) ltmCount++;
    }
    brain.ltmCount = ltmCount;
  }

  function matchSkillForRecall(brain, feat) {
    let bestIdx = -1, bestScore = 0.18;
    for (let i = 0; i < brain.skills.length; i++) {
      const s = brain.skills[i];
      if (s.strength < 0.45 || s.avgReward < 0.12) continue;
      if (Math.abs(s.ctxProto[12] - feat[12]) > 0.45) continue;
      const sim = featCosine(s.ctxProto, feat);
      if (sim < 0.78) continue;
      const sc = sim * (0.45 + 0.55 * s.strength) * clamp(s.avgReward, 0.12, 1.5);
      if (sc > bestScore) { bestScore = sc; bestIdx = i; }
    }
    return bestIdx;
  }

  // ==================== Mouse Brain Creation ====================
  function createMouseBrain(opts) {
    opts = opts || {};
    const rng = mulberry32(opts.seed || 777);
    const baseCurves = createDefaultCurves();
    return {
      rng,
      plasticCurves: opts.plasticCurves !== false,
      linearDrive: !!opts.linearDrive,
      enableHabituation: opts.enableHabituation !== false && !opts.linearDrive,
      age: 0,

      // 3 Independent Co-Attached Mini-Learners (blank-slate forward models + local Q-values!)
      learners: [
        createMiniLearner('Left Wheel', 'wheel', rng),
        createMiniLearner('Right Wheel', 'wheel', rng),
        createMiniLearner('Eye Gaze', 'eye', rng),
      ],

      // Slowly learned sensory associations (start near blank slate!)
      wScentNear: 0.16,
      wScentGrad: 0.04,
      wWallBump: 0.06,

      // Internal Emotional / Motivational Drives
      hunger: 0.32,
      frustration: 0.0,
      novelty: 0.35,
      arousal: 0.25,
      detourActive: false,
      detourTimer: 0,
      trapExposureTimer: 0,
      trapAdaptedThisTrial: false,

      // Nonlinear S / Inv-U / U / W Emotion Curves (initial snapshot + live plastic curves)
      initialCurves: cloneCurves(baseCurves),
      curves: cloneCurves(baseCurves),
      curveOps: {
        sIn: 0.3, sOut: 0.5,
        invUIn: 0.3, invUOut: 0.5,
        uIn: 0.3, uOut: 0.5,
        wIn: 0.3, wOut: 0.5,
      },
      curvePlasticitySteps: 0,
      curveShiftMag: 0,

      // Path-integrated spatial habituation memory (12m x 9m ego space)
      habGrid: new Float32Array(HAB_W * HAB_H),
      egoX: HAB_SPAN_W * 0.5,
      egoY: HAB_SPAN_H * 0.5,
      egoTheta: 0,
      localNovelty: 1.0,
      visNoveltyAhead: 1.0,
      gazeOpenBias: 0,
      eyeSweepDir: rng() < 0.5 ? 1 : -1,
      searchTurnDir: rng() < 0.5 ? 1 : -1,
      dScentSmooth: 0,
      scentFallTimer: 0,
      bumpEscapeTimer: 0,
      bumpEscapeYaw: 0,

      // Organic Nameless Skill Bank (#01 .. #24)
      skills: [],
      nextSkillId: 1,
      maxSkills: 24,
      ltmCount: 0,
      activeSkillId: null,
      skillRecalls: 0,
      totalDecisions: 0,

      // Multi-timescale execution state + 1-step eligibility trace
      chunkStep: 0,
      chunkLen: 6,
      curCmd: { uL: 0, uR: 0, uEye: 0 },
      curActs: [2, 2, 2],
      prevFeat: null,
      prevPrevFeat: null,
      prevPrevActs: null,
      chunkRewardSum: 0,
      chunkEyeRewardSum: 0,
      chunkFwdSum: 0,
      chunkYawSum: 0,
      chunkGazeSum: 0,
      chunkCheese: false,
      prevVisOpen: 0.5,
      prevVisMin: 0.5,
      prevVisCheese: 0,
      prevCheeseCent: 0,
      prevLocalNov: 1.0,
      prevAbsGaze: 0,
      collabScore: 0,
      statusText: 'Exploring chassis & senses...',
    };
  }

  // ==================== Slow Meta-Plasticity of S / Inv-U / U / W Emotion Curves ====================
  function adaptEmotionCurves(brain, eventType, magnitude) {
    if (!brain.plasticCurves || brain.linearDrive) return;
    const c = brain.curves;
    const lr = 0.025 * (magnitude || 1.0);

    if (eventType === 'trap_frust') {
      // Struggling in a deceptive wall-trap -> deepen W-valley & bring dip smoothly into [0.66, 0.78], widen U escape scan!
      c.approachW.dipDepth = clamp(c.approachW.dipDepth + lr * 1.45, 0.25, 1.20);
      c.approachW.dipX = clamp(c.approachW.dipX - lr * 0.16, 0.66, 0.80);
      c.approachW.dipW = clamp(c.approachW.dipW + lr * 0.08, 0.11, 0.17);
      c.scanU.base = clamp(c.scanU.base + lr * 0.08, 0.12, 0.34);
      c.urgencyS.x0 = clamp(c.urgencyS.x0 - lr * 0.08, 0.24, 0.56);
    } else if (eventType === 'detour_success') {
      // Succeeded via delayed-gratification detour -> consolidate productive W-valley & Inv-U focus!
      c.approachW.dipDepth = clamp(c.approachW.dipDepth + lr * 1.40, 0.25, 1.20);
      c.approachW.dipX = clamp(c.approachW.dipX - lr * 0.08, 0.66, 0.80);
      c.focusInvU.sigma = clamp(c.focusInvU.sigma + lr * 0.06, 0.18, 0.32);
    } else if (eventType === 'clean_solve') {
      c.focusInvU.mu = clamp(c.focusInvU.mu + lr * 0.14 * (brain.arousal - c.focusInvU.mu), 0.30, 0.66);
      c.approachW.midPeakH = clamp(c.approachW.midPeakH + lr * 0.14, 0.65, 1.05);
      c.approachW.dipX = clamp(c.approachW.dipX + lr * 0.02 * (0.70 - c.approachW.dipX), 0.66, 0.80);
      c.scanU.base = clamp(c.scanU.base - lr * 0.03, 0.12, 0.34);
    } else if (eventType === 'bump_heavy') {
      c.scanU.base = clamp(c.scanU.base + lr * 0.04, 0.12, 0.34);
      c.focusInvU.floor = clamp(c.focusInvU.floor + lr * 0.03, 0.10, 0.32);
    }

    brain.curvePlasticitySteps++;
    const ic = brain.initialCurves;
    brain.curveShiftMag =
      Math.abs(c.approachW.dipDepth - ic.approachW.dipDepth) +
      Math.abs(c.approachW.dipX - ic.approachW.dipX) * 2.5 +
      Math.abs(c.scanU.base - ic.scanU.base) * 2.0 +
      Math.abs(c.urgencyS.x0 - ic.urgencyS.x0) * 1.5 +
      Math.abs(c.focusInvU.mu - ic.focusInvU.mu) * 1.5;
  }

  // ==================== Egocentric Neuromodulated Body/Gaze Drives (Purely Local Senses + Curves!) ====================
  function computeNeuromodulatedDrives(brain, view, sOut, invUOut, uOut, wOut) {
    // 1. Eye Gaze target velocity:
    //    - If cheese is in the narrow cone -> fine-track & center it (`visCheeseOff` > 0 means CCW/+gaze)
    //    - Otherwise sweep left/right with speed & amplitude sculpted by U-curve (wide when lost OR trapped, steady center when cruising!)
    let desGazeVel = 0;
    if (view.visCheese > 0.15) {
      desGazeVel = clamp(view.visCheeseOff * 2.4 * (0.65 + 0.55 * invUOut), -2.5, 2.5);
    } else {
      const scanAmp = MAX_GAZE * clamp(0.28 + 0.70 * uOut + (brain.detourActive ? 0.25 : 0), 0.25, 0.96);
      if (view.gaze >= scanAmp) brain.eyeSweepDir = -1;
      else if (view.gaze <= -scanAmp) brain.eyeSweepDir = 1;
      const sweepSpd = 0.85 + 2.15 * uOut + (view.visMin < 0.28 ? 0.8 : 0);
      desGazeVel = brain.eyeSweepDir * sweepSpd;
    }

    // 2. Shared Body-Level Motivational Drive (desFwd, desYaw) — ZERO wheel commands!
    //    Left Wheel and Right Wheel must EACH independently figure out how to produce (desFwd, desYaw)
    //    using their own separately learned (gFwd, gYaw) forward models!
    let desFwd = 0.85 * sOut;
    let desYaw = 0;

    if (brain.bumpEscapeTimer > 0) {
      // Just bumped a wall -> back off briefly and turn away from the bumped side!
      desFwd = -0.55;
      desYaw = brain.bumpEscapeYaw * 1.8;
    } else if (view.visCheese > 0.18 && brain.wScentNear > 0.30) {
      // Right arm of W-curve: cheese spotted unobstructed in narrow eye cone (after learning cheese = food!)
      const targetAng = view.gaze + view.visCheeseOff * FOV_HALF;
      desYaw = clamp(targetAng * 2.4, -2.2, 2.2);
      desFwd = clamp(1.15 - Math.abs(targetAng) * 0.55, 0.35, 1.15) * (0.72 + 0.28 * sOut);
    } else if (view.visMin < 0.26 && brain.wWallBump > 0.22) {
      // Learned visual wall danger ahead -> slow down & turn toward whichever side the narrow-FOV eyes saw more open/novel!
      const openDir = (Math.abs(brain.gazeOpenBias) > 0.12)
        ? (brain.gazeOpenBias > 0 ? 1 : -1)
        : (view.visOpenR > view.visOpenL ? 1 : -1);
      desFwd = view.visMin < 0.15 ? -0.35 : 0.20;
      desYaw = openDir * 2.0 * (0.55 + 0.45 * brain.wWallBump);
    } else if (brain.detourActive) {
      // W-CURVE DETOUR (Delayed Gratification!):
      // Walk AWAY from familiar wall-trap & deceptive scent peak into unvisited open corridors!
      const dipPower = clamp(brain.curves.approachW.dipDepth / 0.78, 0.50, 1.50);
      const gazeNovPull = (Math.abs(view.gaze) > 0.15 && view.visOpen > 0.34 && brain.visNoveltyAhead > 0.50)
        ? Math.sign(view.gaze) * (0.70 + 0.85 * brain.visNoveltyAhead) : 0;
      const memPull = clamp(brain.gazeOpenBias * 1.75, -1.4, 1.4);
      // If heading back UP the deceptive scent gradient into familiar territory, swing decisively away!
      const antiScentTurn = (brain.dScentSmooth > 0.00035 && brain.localNovelty < 0.75)
        ? brain.searchTurnDir * 1.55 * dipPower : 0;
      desYaw = clamp(gazeNovPull + memPull + antiScentTurn, -2.1, 2.1);
      desFwd = clamp(1.02 * sOut * (0.58 + 0.42 * view.visOpen), 0.42, 1.15);
    } else {
      // Normal scent-gradient surfing + eyes-lead-wheels exploration!
      const distGate = view.scent > 0.36 ? brain.wScentNear : (0.20 * brain.wScentNear + 0.80 * brain.wScentGrad);
      const scentRising = brain.dScentSmooth > 0.00045;
      const scentFalling = brain.dScentSmooth < -0.00038;
      if (scentRising && distGate > 0.18) {
        // Climbing the scent trail smoothly!
        desFwd = (0.85 + 0.35 * wOut) * sOut;
        desYaw = clamp(brain.gazeOpenBias * 0.35, -0.5, 0.5);
        brain.scentFallTimer = Math.max(0, brain.scentFallTimer - 0.1);
      } else if (scentFalling && distGate > 0.22) {
        // Scent is dropping -> pull back toward stronger scent (makes Stage 5 a genuine trap without W-detour!)
        brain.scentFallTimer += 0.12;
        if (brain.scentFallTimer > 1.8) {
          brain.searchTurnDir *= -1;
          brain.scentFallTimer = 0;
        }
        const turnDir = Math.abs(brain.gazeOpenBias) > 0.25 ? Math.sign(brain.gazeOpenBias) : brain.searchTurnDir;
        desFwd = 0.18;
        desYaw = turnDir * 2.05 * clamp(distGate + 0.35, 0.4, 1.2);
      } else {
        // Weak/flat scent -> follow open/novel passages spotted by narrow-FOV eyes!
        const gazePull = (view.visOpen > 0.40 && brain.visNoveltyAhead > 0.55)
          ? clamp(view.gaze * 1.1, -1.2, 1.2) : 0;
        desFwd = (0.78 + 0.25 * uOut) * sOut;
        desYaw = clamp(gazePull + brain.gazeOpenBias * 1.1, -1.6, 1.6);
      }
    }

    return { desFwd, desYaw, desGazeVel };
  }

  // ==================== Mouse Brain Step (Sense -> Curves -> 3 Mini-Learners -> Learn) ====================
  function stepMouseBrain(brain, view, dt) {
    dt = dt || DT;
    brain.age += dt;

    if (view.newTrial) {
      if (view.timedOut && brain.trapExposureTimer > 3.5) {
        adaptEmotionCurves(brain, 'trap_frust', 2.4);
      }
      resetHabituation(brain);
      brain.frustration *= 0.20;
      brain.detourActive = false;
      brain.detourTimer = 0;
      brain.trapExposureTimer = 0;
      brain.trapAdaptedThisTrial = false;
      brain.gazeOpenBias = 0;
      brain.dScentSmooth = 0;
      brain.scentFallTimer = 0;
      brain.bumpEscapeTimer = 0;
      brain.prevFeat = null;
      brain.prevPrevFeat = null;
      brain.prevPrevActs = null;
      brain.chunkStep = 0;
      if (view.ateCheese) {
        brain.hunger = Math.max(0.12, brain.hunger - 0.52);
      }
    }

    // 1. Update Path-Integrated Spatial Habituation
    if (brain.enableHabituation) {
      updatePathHabituation(brain, view, dt);
    } else {
      brain.localNovelty = 0.5;
      brain.visNoveltyAhead = 0.5;
    }

    // Track directional bump escape reflex timer (purely egocentric directional bump!)
    if (view.bumpMag > 0.24) {
      brain.bumpEscapeTimer = 0.32;
      if (view.bumpLeft > view.bumpRight + 0.08) brain.bumpEscapeYaw = -1;      // Hit left -> turn CW (-yaw)
      else if (view.bumpRight > view.bumpLeft + 0.08) brain.bumpEscapeYaw = 1; // Hit right -> turn CCW (+yaw)
      else brain.bumpEscapeYaw = Math.abs(brain.gazeOpenBias) > 0.15 ? Math.sign(brain.gazeOpenBias) : brain.searchTurnDir;
    } else if (brain.bumpEscapeTimer > 0) {
      brain.bumpEscapeTimer = Math.max(0, brain.bumpEscapeTimer - dt);
    }

    // Visual working memory of whether CCW (+gaze) or CW (-gaze) side looked more open + novel during recent eye sweeps!
    const gazeSign = view.gaze > 0.14 ? 1 : view.gaze < -0.14 ? -1 : 0;
    const novW = brain.detourActive ? 0.85 : 0.65;
    const lookVal = view.visOpen * ((1.0 - novW) + novW * brain.visNoveltyAhead) + view.visCheese * 2.0;
    if (gazeSign !== 0) {
      brain.gazeOpenBias = clamp(brain.gazeOpenBias * (1 - dt * 1.2) + gazeSign * lookVal * dt * 3.4, -1, 1);
    } else {
      brain.gazeOpenBias *= Math.exp(-dt * 0.65);
    }

    // 2. Slowly Learned Sensory Associations (Scent Near -> Scent Grad; Wall-Bump)
    if (view.ateCheese) {
      brain.wScentNear = clamp(brain.wScentNear + 0.26 * (1.0 - brain.wScentNear), 0, 1);
      brain.wScentGrad = clamp(brain.wScentGrad + 0.13 * (1.0 - brain.wScentGrad), 0, 1);
      if (brain.detourActive || brain.trapExposureTimer > 2.0) {
        adaptEmotionCurves(brain, 'detour_success', 1.8);
      } else {
        adaptEmotionCurves(brain, 'clean_solve', 1.0);
      }
    } else if (view.dScent > 0.0012 && view.scent > 0.22 && view.bumpMag < 0.15) {
      brain.wScentGrad = clamp(brain.wScentGrad + dt * 0.042 * brain.wScentNear * view.scent, 0, 1);
    }
    if (view.bumpMag > 0.22 && view.visMin < 0.34) {
      brain.wWallBump = clamp(brain.wWallBump + dt * 0.32 * (1.0 - brain.wWallBump), 0, 1);
    }

    // 3. Internal Emotional Drives (Hunger, Frustration with Hysteresis, Novelty)
    brain.hunger = clamp(brain.hunger + dt * 0.025, 0.08, 1.0);
    const lowSpeed = Math.abs(view.bodyFwd) < 0.24;
    const familiarLoop = brain.enableHabituation && brain.localNovelty < 0.52 && view.scent > 0.26 && view.visCheese < 0.15;
    const trapSignal = (view.scent > 0.38 && view.visCheese < 0.18 && (view.bumpMag > 0.14 || view.visMin < 0.30 || lowSpeed)) || familiarLoop;
    if (trapSignal) {
      brain.trapExposureTimer += dt;
      const famBoost = familiarLoop ? 0.36 * (1.0 - brain.localNovelty) : 0;
      brain.frustration = clamp(brain.frustration + dt * (0.30 + 0.55 * view.bumpMag + 0.36 * view.scent + famBoost), 0, 1);
      if (brain.trapExposureTimer > 3.5 && !brain.trapAdaptedThisTrial) {
        brain.trapAdaptedThisTrial = true;
        adaptEmotionCurves(brain, 'trap_frust', 2.0);
      }
    } else if (view.bumpMag > 0.20) {
      brain.frustration = clamp(brain.frustration + dt * 0.28, 0, 1);
      if (Math.floor(brain.age) !== Math.floor(brain.age - dt)) {
        adaptEmotionCurves(brain, 'bump_heavy', 0.35);
      }
    } else {
      // Decay frustration only when making progress into fresh unvisited space or seeing cheese!
      const exploringFresh = (brain.localNovelty > 0.65 || view.visCheese > 0.18);
      const decayRate = brain.detourActive ? (exploringFresh ? 0.06 : 0.02) : (exploringFresh ? 0.14 : 0.04);
      brain.frustration = Math.max(0, brain.frustration - dt * decayRate);
    }

    brain.novelty = clamp(0.25 + 0.55 * (1.0 - brain.localNovelty) + 0.45 * brain.frustration, 0, 1);
    brain.arousal = clamp(0.42 * view.scent + 0.38 * brain.hunger + 0.35 * view.visCheese + 0.20 * brain.frustration, 0, 1);

    // 4. Evaluate Nonlinear S / Inv-U / U / W Emotion Curves
    const sIn = brain.hunger;
    const invUIn = clamp(0.55 * view.scent + 0.45 * brain.frustration, 0, 1);
    const uIn = clamp(0.50 * (1.0 - view.scent) + 0.55 * brain.frustration - 0.35 * view.visCheese, 0, 1);
    let wIn;
    if (view.visCheese > 0.18) {
      wIn = clamp(0.90 + 0.10 * view.visCheese, 0.90, 1.0);
    } else {
      wIn = clamp(0.36 * view.scent + 0.62 * brain.frustration, 0.0, 0.85);
    }

    let sOut, invUOut, uOut, wOut;
    if (brain.linearDrive) {
      sOut = clamp(0.35 + 0.65 * sIn, 0, 1);
      invUOut = 0.5;
      uOut = 0.25;
      wOut = clamp(0.15 + 0.85 * Math.max(view.scent, view.visCheese), 0, 1);
    } else {
      sOut = evalUrgencyS(brain.curves.urgencyS, sIn);
      invUOut = evalFocusInvU(brain.curves.focusInvU, invUIn);
      uOut = evalScanU(brain.curves.scanU, uIn);
      wOut = evalApproachW(brain.curves.approachW, wIn);
    }
    brain.curveOps = { sIn, sOut, invUIn, invUOut, uIn, uOut, wIn, wOut };

    // Hysteretic Detour Switch driven directly by W-curve dipping negative!
    // Commitment horizon grows directly with W-valley depth (shallow innate dip -> brief hesitation;
    // experience-deepened plastic valley -> sustained delayed gratification all the way down the corridor!).
    if (!brain.linearDrive) {
      const valleyDepth = Math.max(0, brain.curves.approachW.dipDepth);
      if (view.visCheese > 0.20) {
        brain.detourActive = false;
        brain.detourTimer = 0;
      } else if (wOut < -0.045 && !brain.detourActive) {
        brain.detourActive = true;
        brain.detourTimer = clamp(3.0 + 13.5 * clamp(valleyDepth - 0.15, 0, 1.0), 3.6, 17.0);
        brain.detourElapsed = 0;
        brain.searchTurnDir = Math.abs(brain.gazeOpenBias) > 0.10 ? Math.sign(brain.gazeOpenBias) : (brain.rng() < 0.5 ? 1 : -1);
      } else if (brain.detourActive) {
        brain.detourTimer -= dt;
        brain.detourElapsed = (brain.detourElapsed || 0) + dt;
        const holdFloor = clamp(1.2 + 5.0 * clamp(valleyDepth - 0.15, 0, 1.0), 1.2, 6.5);
        if (brain.frustration > 0.48 && brain.detourTimer < holdFloor) brain.detourTimer = holdFloor;
        // Zero-oracle corridor-round release: if we are now in FRESH unvisited territory AND scent is rising
        // again with open space ahead, we have rounded the wall -> resume normal scent tracking to the cheese!
        const roundedIntoFresh = (brain.detourElapsed > 2.8 && brain.localNovelty > 0.72 && brain.dScentSmooth > 0.0005 && view.visMin > 0.30);
        if (roundedIntoFresh || (brain.detourTimer <= 0 && wOut > 0.15)) {
          brain.detourActive = false;
          brain.detourTimer = 0;
        }
      }
    } else {
      brain.detourActive = false;
    }

    // 5. Strictly Potential-Based Rewards + Online Forward Body-Kinematics Learning for All 3 Mini-Learners!
    brain.dScentSmooth = 0.82 * (brain.dScentSmooth || 0) + 0.18 * view.dScent;
    const distGate = view.scent > 0.36 ? brain.wScentNear : (0.25 * brain.wScentNear + 0.75 * brain.wScentGrad);
    const dipPower = clamp(brain.curves.approachW.dipDepth / 0.85, 0.45, 1.45);
    const scentValence = brain.detourActive ? Math.min(-0.30 * dipPower, wOut * 0.70) : Math.max(0.22, wOut);

    const rScent = view.dScent * 95.0 * distGate * scentValence;
    const rCheese = view.ateCheese ? 6.0 : 0;
    const cheeseCentNow = view.visCheese * (1.0 - 0.65 * Math.abs(view.visCheeseOff));
    const rVisCheese = (cheeseCentNow - (brain.prevCheeseCent || 0)) * 4.2;
    const rBump = -view.bumpMag * 1.35;
    const rWallWarn = (view.visMin < 0.22 && view.bodyFwd > 0.20)
      ? (-0.32 * brain.wWallBump * (0.22 - view.visMin) * 4.5) : 0;
    const rWallRelief = (brain.prevVisMin < 0.28 && view.visMin > brain.prevVisMin)
      ? ((view.visMin - brain.prevVisMin) * 2.2 * (0.30 + 0.70 * brain.wWallBump)) : 0;

    const absGaze = Math.abs(view.gaze);
    const freshCell = brain.localNovelty > 0.76 ? (brain.localNovelty - 0.76) * 4.2 : 0;
    const novRise = Math.max(0, brain.localNovelty - brain.prevLocalNov) * 2.4;
    const wantExplore = brain.detourActive ? (2.2 * dipPower * sOut) : (view.scent < 0.30 ? (0.45 + 0.65 * uOut) : 0.08 * uOut);
    const rNovelty = brain.enableHabituation ? ((freshCell * Math.max(0, view.bodyFwd) * 0.55 + novRise) * wantExplore) : 0;
    const rHungerCost = -0.020 * sOut;

    const rEyeInfo = (view.visOpen - brain.prevVisOpen) * 0.90
      + (cheeseCentNow - (brain.prevCheeseCent || 0)) * 3.8
      + (brain.detourActive && brain.visNoveltyAhead > 0.70 && view.visOpen > 0.42 ? 0.10 : 0)
      + (view.visOpen < 0.24 && Math.abs(view.gazeVel) > 0.45 ? 0.12 * uOut : 0)
      - (absGaze > MAX_GAZE - 0.04 ? 0.10 : 0);

    const stepRWheel = rCheese + rScent + rVisCheese + rBump + rWallWarn + rWallRelief + rNovelty + rHungerCost;
    const stepREye = rCheese * 0.5 + rEyeInfo + rScent * 0.25 + rNovelty * 0.20 + rHungerCost * 0.5;

    brain.chunkRewardSum += stepRWheel;
    brain.chunkEyeRewardSum += stepREye;
    brain.chunkFwdSum += view.bodyFwd;
    brain.chunkYawSum += view.bodyYaw;
    brain.chunkGazeSum += view.gazeVel;
    if (view.ateCheese) brain.chunkCheese = true;

    // Continuous slow cerebellar body-kinematics learning per subsystem (zero pre-wired differential drive!)
    updateLocalBodyModel(brain.learners[0], brain.curCmd.uL, view.bodyFwd, view.bodyYaw, view.gazeVel, view.bumpMag, dt * 1.4);
    updateLocalBodyModel(brain.learners[1], brain.curCmd.uR, view.bodyFwd, view.bodyYaw, view.gazeVel, view.bumpMag, dt * 1.4);
    updateLocalBodyModel(brain.learners[2], brain.curCmd.uEye, view.bodyFwd, view.bodyYaw, view.gazeVel, view.bumpMag, dt * 1.6);

    brain.prevVisOpen = view.visOpen;
    brain.prevVisMin = view.visMin;
    brain.prevVisCheese = view.visCheese;
    brain.prevCheeseCent = cheeseCentNow;
    brain.prevLocalNov = brain.localNovelty;
    brain.prevAbsGaze = absGaze;

    // 6. Multi-Timescale Decision & Learning Boundary (10 Hz Eyes, ~7.5 Hz Wheels!)
    const sightJustChanged = (view.visCheese > 0.18 && brain.prevVisCheese <= 0.10);
    const wheelBoutLen = (view.visCheese > 0.18 || view.visMin < 0.28 || brain.bumpEscapeTimer > 0) ? 5 : 8;
    const urgentInterrupt = (view.bumpMag > 0.28 && brain.chunkStep >= 3) || sightJustChanged || view.ateCheese || view.newTrial;
    brain.chunkStep++;

    if (brain.chunkStep >= wheelBoutLen || urgentInterrupt || !brain.prevFeat) {
      const feat = extractContextFeatures(brain, view);

      if (brain.prevFeat && brain.chunkStep > 1) {
        const invSteps = 1.0 / brain.chunkStep;
        const wheelTarget = clamp(brain.chunkRewardSum * 1.4, -3.0, 5.5);
        const eyeTarget = clamp(brain.chunkEyeRewardSum * 1.4, -2.5, 4.5);
        const lrW = 0.08 * (0.75 + 0.50 * sOut);
        const lrE = 0.085;

        updateMiniLearner(brain.learners[0], brain.prevFeat, brain.curActs[0], wheelTarget, lrW);
        updateMiniLearner(brain.learners[1], brain.prevFeat, brain.curActs[1], wheelTarget, lrW);
        updateMiniLearner(brain.learners[2], brain.prevFeat, brain.curActs[2], eyeTarget, lrE);

        if (brain.prevPrevFeat && brain.prevPrevActs && (Math.abs(wheelTarget) > 0.30 || brain.chunkCheese)) {
          updateMiniLearner(brain.learners[0], brain.prevPrevFeat, brain.prevPrevActs[0], wheelTarget * 0.50, lrW * 0.65);
          updateMiniLearner(brain.learners[1], brain.prevPrevFeat, brain.prevPrevActs[1], wheelTarget * 0.50, lrW * 0.65);
          updateMiniLearner(brain.learners[2], brain.prevPrevFeat, brain.prevPrevActs[2], eyeTarget * 0.45, lrE * 0.65);
        }

        // Consolidate successful joint 3-subsystem chords slowly into the nameless Organic Skill Bank!
        consolidateSkillChunk(brain, {
          uL: brain.curCmd.uL,
          uR: brain.curCmd.uR,
          uEye: brain.curCmd.uEye,
          ctx: brain.prevFeat,
          avgFwd: brain.chunkFwdSum * invSteps,
          avgYaw: brain.chunkYawSum * invSteps,
          avgGaze: brain.chunkGazeSum * invSteps,
          reward: wheelTarget * 0.72 + eyeTarget * 0.28,
          ateCheese: brain.chunkCheese,
        });

        const syncHit = (wheelTarget > 0.12 && eyeTarget > 0.06) ? 1 : 0;
        brain.collabScore = 0.96 * brain.collabScore + 0.04 * syncHit;

        brain.prevPrevFeat = brain.prevFeat;
        brain.prevPrevActs = brain.curActs.slice();
      }

      brain.chunkStep = 0;
      brain.chunkRewardSum = 0;
      brain.chunkEyeRewardSum = 0;
      brain.chunkFwdSum = 0;
      brain.chunkYawSum = 0;
      brain.chunkGazeSum = 0;
      brain.chunkCheese = false;
      brain.prevFeat = feat;
      brain.totalDecisions++;

      const drives = computeNeuromodulatedDrives(brain, view, sOut, invUOut, uOut, wOut);
      const sightCool = view.visCheese > 0.18 ? 0.45 : 1.0;
      const bodyMature = 0.5 * (brain.learners[0].bodyConf + brain.learners[1].bodyConf);
      const tempWheel = clamp((0.12 + 0.34 * uOut - 0.10 * invUOut + 0.30 * (1 - bodyMature)) * sightCool, 0.05, 0.65);
      const tempEye = clamp((0.12 + 0.36 * uOut - 0.10 * invUOut + 0.25 * (1 - brain.learners[2].bodyConf)) * sightCool, 0.05, 0.65);

      const matchedIdx = matchSkillForRecall(brain, feat);
      const recallProb = matchedIdx >= 0
        ? clamp(brain.skills[matchedIdx].strength * (0.38 + 0.38 * invUOut) * (1.0 - 0.35 * uOut) * (view.bumpMag > 0.2 ? 0.2 : 1.0), 0, 0.62)
        : 0;

      if (matchedIdx >= 0 && brain.rng() < recallProb) {
        const sk = brain.skills[matchedIdx];
        brain.activeSkillId = sk.id;
        brain.skillRecalls++;
        const jitter = 0.05 + 0.08 * uOut;
        const speedScale = 0.78 + 0.22 * sOut;
        brain.curCmd = {
          uL: clamp((sk.uL + (brain.rng() - 0.5) * jitter) * speedScale, -1, 1),
          uR: clamp((sk.uR + (brain.rng() - 0.5) * jitter) * speedScale, -1, 1),
          uEye: clamp(sk.uEye + (brain.rng() - 0.5) * jitter, -1, 1),
        };
        brain.curActs = [
          nearestActionIdx(brain.curCmd.uL),
          nearestActionIdx(brain.curCmd.uR),
          nearestActionIdx(brain.curCmd.uEye),
        ];
      } else {
        brain.activeSkillId = null;
        const aL = selectMiniAction(brain.learners[0], brain, view, feat, drives.desFwd, drives.desYaw, 0, tempWheel, brain.rng);
        const aR = selectMiniAction(brain.learners[1], brain, view, feat, drives.desFwd, drives.desYaw, 0, tempWheel, brain.rng);
        const aE = selectMiniAction(brain.learners[2], brain, view, feat, 0, 0, drives.desGazeVel, tempEye, brain.rng);
        brain.curActs = [aL, aR, aE];
        const speedScale = 0.80 + 0.20 * sOut;
        brain.curCmd = {
          uL: clamp(ACTIONS[aL] * speedScale, -1, 1),
          uR: clamp(ACTIONS[aR] * speedScale, -1, 1),
          uEye: clamp(ACTIONS[aE] * (0.75 + 0.25 * uOut), -1, 1),
        };
      }

      if (brain.detourActive) {
        brain.statusText = (brain.activeSkillId ? 'Skill #' + brain.activeSkillId + ' · ' : '') +
          'W-DETOUR (Frust ' + Math.round(brain.frustration * 100) + '%, Nov ' + Math.round(brain.visNoveltyAhead * 100) + '%)';
      } else if (view.visCheese > 0.20) {
        brain.statusText = (brain.activeSkillId ? 'Skill #' + brain.activeSkillId + ' · ' : '') +
          'Target in gaze cone (' + Math.round(view.visCheese * 100) + '%)';
      } else if (brain.activeSkillId) {
        brain.statusText = 'Recalling Skill #' + brain.activeSkillId + ' (LTM ' + brain.ltmCount + ')';
      } else {
        brain.statusText = '3 learners coordinating (Body ' + Math.round(bodyMature * 100) + '%, LTM ' + brain.ltmCount + ')';
      }
    }

    return brain.curCmd;
  }

  function nearestActionIdx(u) {
    let best = 2, bestD = 1e9;
    for (let i = 0; i < N_ACT; i++) {
      const d = Math.abs(ACTIONS[i] - u);
      if (d < bestD) { bestD = d; best = i; }
    }
    return best;
  }

  // === AGENT CODE END ===

  function stepEpisode(world, brain, dt) {
    dt = dt || DT;
    const viewBefore = makeSensoryView(world, null);
    const cmd = stepMouseBrain(brain, viewBefore, dt);
    const res = stepWorld(world, cmd, dt);
    if (res.ateCheese || res.timedOut) {
      // Deliver terminal reward & trial reset immediately to the brain!
      const viewAfter = makeSensoryView(world, res);
      stepMouseBrain(brain, viewAfter, dt * 0.01);
    }
    return res;
  }

  return {
    DT, WORLD_W, WORLD_H, WALL_T, R_MOUSE, R_CHEESE, FOV_HALF, MAX_GAZE, VIS_RANGE,
    SG_W, SG_H, SG_CELL, HAB_W, HAB_H, HAB_CELL, STAGES, ACTIONS,
    clamp, wrapAngle,
    createWorld, spawnTrial, setStage, dropCheeseAt, stepWorld, makeSensoryView,
    createMouseBrain, stepMouseBrain, stepEpisode,
    evalUrgencyS, evalFocusInvU, evalScanU, evalApproachW,
  };
}));
