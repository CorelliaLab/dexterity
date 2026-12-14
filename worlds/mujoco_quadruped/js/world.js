/**
 * World 07 (JavaScript / MuJoCo 4.1.0 WASM): 3D 8-Joint Bio-Quadruped Continual Locomotion Bench.
 *
 * Exact 1-to-1 mirror of worlds/mujoco_quadruped/python/world.py running the same
 * C++ MuJoCo 4.1.0 engine via `@mujoco/mujoco@4.1.0` single-threaded WebAssembly
 * and the exact shared `quadruped.xml` MJCF model.
 *
 * Enforces the zero-cheat black-box contract: interacts ONLY via agent.step(obs) -> { actuators }.
 */

export const LESSONS = [
  { dist: 0.85, spread: 0.45, timeout: 14.0, label: 'L0 · Close Forward (0.85 m)' },
  { dist: 1.25, spread: 0.85, timeout: 15.0, label: 'L1 · Multi-Stride Arc (1.25 m)' },
  { dist: 1.75, spread: 1.35, timeout: 16.0, label: 'L2 · Wide Steering (1.75 m)' },
  { dist: 2.35, spread: 2.00, timeout: 18.0, label: 'L3 · Broad Turn + Run (2.35 m)' },
  { dist: 2.95, spread: Math.PI, timeout: 20.0, label: 'L4 · 360° Arena Chase (2.95 m)' },
  { dist: 3.55, spread: Math.PI, timeout: 22.0, label: 'L5 · Full-Arena 360° (3.55 m)' },
];

export const LEG_NAMES = ['FL', 'FR', 'BL', 'BR'];
export const LEG_PHASES = [0.0, Math.PI, Math.PI, 0.0];
export const CPG_FREQ_HZ = 2.0;
export const CPG_OMEGA = 2.0 * Math.PI * CPG_FREQ_HZ;
export const SERVO_LAG_RAD = 0.615;
export const AMP_NORM = 0.492;
export const DAY_DURATION_S = 150.0;
export const BASE_TORSO_MASS_KG = 3.2;
export const NOMINAL_FRICTION = 1.05;

class WorldRNG {
  constructor(seed) {
    this._state = seed >>> 0;
  }

  nextFloat() {
    this._state = (this._state + 0x6d2b79f5) >>> 0;
    let t = this._state;
    t = Math.imul(t ^ (t >>> 15), t | 1) >>> 0;
    t = (t ^ (t + Math.imul(t ^ (t >>> 7), t | 61))) >>> 0;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296.0;
  }

  uniform(lo, hi) {
    return lo + (hi - lo) * this.nextFloat();
  }
}

function clamp(v, lo, hi) {
  return v < lo ? lo : v > hi ? hi : v;
}

export function quatToYawRollPitch(qpos, offset = 3) {
  const w = qpos[offset];
  const x = qpos[offset + 1];
  const y = qpos[offset + 2];
  const z = qpos[offset + 3];
  const roll = Math.atan2(2.0 * (w * x + y * z), 1.0 - 2.0 * (x * x + y * y));
  const pitch = Math.asin(clamp(2.0 * (w * y - z * x), -1.0, 1.0));
  const yaw = Math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z));
  return { yaw, roll, pitch };
}

export function scriptedTrotActuators(bearingRad) {
  const turn = clamp(0.9 * bearingRad, -0.85, 0.85);
  const left = clamp(0.85 - turn, -1.0, 1.0);
  const right = clamp(0.85 + turn, -1.0, 1.0);
  return [-left, right, -left, right];
}

export class MujocoQuadrupedWorld {
  constructor(mujoco, xmlString, config = {}) {
    this.mujoco = mujoco;
    this.config = {
      seed: config.seed !== undefined ? config.seed : 101,
      dt: config.dt !== undefined ? config.dt : 1.0 / 60.0,
      substeps: config.substeps !== undefined ? config.substeps : 3,
      startLesson: config.startLesson !== undefined ? config.startLesson : 0,
      lockLesson: Boolean(config.lockLesson),
      arenaHalfExtent: config.arenaHalfExtent !== undefined ? config.arenaHalfExtent : 4.8,
      captureRadius: config.captureRadius !== undefined ? config.captureRadius : 0.48,
      legGains: config.legGains ? config.legGains.slice(0, 4) : [1.0, 1.0, 1.0, 1.0],
      floorFriction: config.floorFriction !== undefined ? config.floorFriction : NOMINAL_FRICTION,
      payloadKg: config.payloadKg !== undefined ? config.payloadKg : 0.0,
    };

    this.model = mujoco.MjModel.from_xml_string(xmlString);
    this.data = new mujoco.MjData(this.model);
    this._rng = new WorldRNG(this.config.seed);

    this.lesson = Math.max(0, Math.min(LESSONS.length - 1, this.config.startLesson | 0));
    this.lockLesson = this.config.lockLesson;
    this.legGains = this.config.legGains.map(Number);
    this.floorFriction = Number(this.config.floorFriction);
    this.payloadKg = Number(this.config.payloadKg);
    this._applyPhysicsParams();

    this.stepCount = 0;
    this.simTime = 0.0;
    this.cpgPhase = 0.0;
    this.tTrial = 0.0;
    this.flipTime = 0.0;

    this.captures = 0;
    this.fails = 0;
    this.falls = 0;
    this.window = [];
    this.beaconX = 0.85;
    this.beaconY = 0.0;
    this.lastCapturePulse = 0.0;

    this._prevAbsorbed = 0.0;
    this._prevPain = 0.0;
    this._footEma = [0.5, 0.5, 0.5, 0.5];
    this._vtowFilt = 0.0;
    this._wzFilt = 0.0;
    this._lastSensors = new Array(10).fill(0.0);
    this._lastProprio = new Array(4).fill(0.0);
    this._lastU = new Array(4).fill(0.0);
    this._lastBearing = 0.0;
    this._lastVTow = 0.0;
    this._lastSpeed = 0.0;
    this._vTowEma = 0.0;
    this._speedEma = 0.0;

    this.trail = [];
    this.history = [];
    this.faultEvents = [];
    this._bucketCapStart = 0;
    this._bucketFailStart = 0;
    this._bucketVTowSum = 0.0;
    this._bucketTicks = 0;

    this.mujoco.mj_forward(this.model, this.data);
    this.spawnBeacon();
  }

  dispose() {
    try {
      if (this.data && typeof this.data.delete === 'function') this.data.delete();
      if (this.model && typeof this.model.delete === 'function') this.model.delete();
    } catch (_) {}
  }

  _applyPhysicsParams() {
    // MuJoCo combines geom friction via elementwise max() when priorities tie;
    // update sliding + torsional friction across all contact geoms so Ice Floor genuinely slips.
    const scale = this.floorFriction / NOMINAL_FRICTION;
    const ngeom = this.model.ngeom;
    for (let g = 0; g < ngeom; g++) {
      this.model.geom_friction[3 * g] = this.floorFriction;
      this.model.geom_friction[3 * g + 1] = 0.02 * scale;
    }
    this.model.body_mass[1] = BASE_TORSO_MASS_KG + this.payloadKg;
    if (typeof this.mujoco.mj_setConst === 'function') {
      this.mujoco.mj_setConst(this.model, this.data);
    }
  }

  setLegGain(legIdx, gain) {
    if (legIdx >= 0 && legIdx < 4) {
      this.legGains[legIdx] = clamp(Number(gain), 0.0, 1.5);
      this.faultEvents.push({
        time: this.simTime,
        day: this.simTime / DAY_DURATION_S,
        label: `${LEG_NAMES[legIdx]}=${Math.round(this.legGains[legIdx] * 100)}%`,
      });
      if (this.faultEvents.length > 32) this.faultEvents.shift();
    }
  }

  setLegGains(gains) {
    this.legGains = gains.slice(0, 4).map((g) => clamp(Number(g), 0.0, 1.5));
  }

  setFloorFriction(mu) {
    this.floorFriction = clamp(Number(mu), 0.05, 2.0);
    this._applyPhysicsParams();
    this.faultEvents.push({
      time: this.simTime,
      day: this.simTime / DAY_DURATION_S,
      label: `μ=${this.floorFriction.toFixed(2)}`,
    });
    if (this.faultEvents.length > 32) this.faultEvents.shift();
  }

  setPayloadKg(extraKg) {
    this.payloadKg = clamp(Number(extraKg), 0.0, 6.0);
    this._applyPhysicsParams();
    this.faultEvents.push({
      time: this.simTime,
      day: this.simTime / DAY_DURATION_S,
      label: `+${this.payloadKg.toFixed(1)}kg`,
    });
    if (this.faultEvents.length > 32) this.faultEvents.shift();
  }

  restoreAllPerturbations() {
    this.legGains = [1.0, 1.0, 1.0, 1.0];
    this.floorFriction = NOMINAL_FRICTION;
    this.payloadKg = 0.0;
    this._applyPhysicsParams();
    this.faultEvents.push({
      time: this.simTime,
      day: this.simTime / DAY_DURATION_S,
      label: 'RESTORE',
    });
    if (this.faultEvents.length > 32) this.faultEvents.shift();
  }

  setLesson(lessonIdx, lock = null) {
    this.lesson = Math.max(0, Math.min(LESSONS.length - 1, lessonIdx | 0));
    if (lock !== null) this.lockLesson = Boolean(lock);
    this.window = [];
    this.spawnBeacon();
  }

  spawnBeacon() {
    const les = LESSONS[this.lesson];
    const px = this.data.qpos[0];
    const py = this.data.qpos[1];
    const { yaw } = quatToYawRollPitch(this.data.qpos, 3);
    let ang = yaw + this._rng.uniform(-les.spread, les.spread);
    const lim = this.config.arenaHalfExtent;
    let bx = clamp(px + les.dist * Math.cos(ang), -lim, lim);
    let by = clamp(py + les.dist * Math.sin(ang), -lim, lim);
    if (Math.hypot(bx - px, by - py) < 0.65) {
      ang = Math.atan2(-py, -px);
      bx = clamp(px + les.dist * Math.cos(ang), -lim, lim);
      by = clamp(py + les.dist * Math.sin(ang), -lim, lim);
    }
    this.beaconX = bx;
    this.beaconY = by;
    this.tTrial = 0.0;
  }

  _buildObservation() {
    const dt = this.config.dt;
    const qpos = this.data.qpos;
    const qvel = this.data.qvel;
    const sensordata = this.data.sensordata;
    const actForce = this.data.actuator_force;

    const px = qpos[0];
    const py = qpos[1];
    const { yaw } = quatToYawRollPitch(qpos, 3);
    const dx = this.beaconX - px;
    const dy = this.beaconY - py;
    const dist = Math.hypot(dx, dy);
    let bearing = Math.atan2(dy, dx) - yaw;
    bearing = Math.atan2(Math.sin(bearing), Math.cos(bearing));
    this._lastBearing = bearing;

    // Non-vanishing full-360 bilateral stereo beacon antennas (0.18 floor)
    const prox = Math.exp(-dist / 3.4);
    const s0 = prox * (0.18 + 0.82 * (0.5 + 0.5 * Math.cos(bearing - 0.90)));
    const s1 = prox * (0.18 + 0.82 * (0.5 + 0.5 * Math.cos(bearing + 0.90)));

    const vx = qvel[0];
    const vy = qvel[1];
    const vTow = (vx * dx + vy * dy) / Math.max(0.05, dist);
    const speed = Math.hypot(vx, vy);
    this._lastVTow = vTow;
    this._lastSpeed = speed;
    this._vTowEma += (vTow - this._vTowEma) * 0.03;
    this._speedEma += (speed - this._speedEma) * 0.03;

    const aKin = 1.0 - Math.exp(-dt / 0.08);
    this._vtowFilt += (vTow - this._vtowFilt) * aKin;
    this._wzFilt += (qvel[5] - this._wzFilt) * aKin;

    const aFt = 1.0 - Math.exp(-dt / 0.35);
    for (let i = 0; i < 4; i++) {
      const fI = clamp(sensordata[i] / 22.0, 0.0, 1.0);
      this._footEma[i] += (fI - this._footEma[i]) * aFt;
    }

    const sensors = [
      s0,
      s1,
      clamp(this._vtowFilt / 0.65, 0.0, 1.0),
      clamp(-this._vtowFilt / 0.65, 0.0, 1.0),
      clamp(this._wzFilt / 2.2, 0.0, 1.0),
      clamp(-this._wzFilt / 2.2, 0.0, 1.0),
      this._footEma[0],
      this._footEma[1],
      this._footEma[2],
      this._footEma[3],
    ];

    const proprio = [0.0, 0.0, 0.0, 0.0];
    for (let i = 0; i < 4; i++) {
      const phL = this.cpgPhase + LEG_PHASES[i] - SERVO_LAG_RAD;
      const qHip = qpos[7 + 2 * i];
      const qdHip = qvel[6 + 2 * i];
      const ampEst = (qHip * Math.sin(phL) + (qdHip / CPG_OMEGA) * Math.cos(phL)) / AMP_NORM;
      proprio[i] = clamp(ampEst, -1.0, 1.0);
    }

    let forceMean = 0.0;
    for (let i = 0; i < 8; i++) forceMean += Math.abs(actForce[i]);
    const strain = clamp(forceMean / 8.0 / 36.0, 0.0, 1.0);

    this._lastSensors = sensors;
    this._lastProprio = proprio;
    return {
      dt,
      sensors,
      proprio,
      absorbed_energy: this._prevAbsorbed,
      pain: this._prevPain,
      damage: 0.0,
      strain,
      circadian_phase: (this.simTime / DAY_DURATION_S) % 1.0,
    };
  }

  _applyActuatorsAndStep(u) {
    const dt = this.config.dt;
    this._lastU = [
      clamp(Number(u[0]), -1.0, 1.0),
      clamp(Number(u[1]), -1.0, 1.0),
      clamp(Number(u[2]), -1.0, 1.0),
      clamp(Number(u[3]), -1.0, 1.0),
    ];
    this.cpgPhase = (this.cpgPhase + CPG_OMEGA * dt) % (2.0 * Math.PI);
    const ctrl = this.data.ctrl;
    for (let i = 0; i < 4; i++) {
      const g = this.legGains[i];
      const ph = this.cpgPhase + LEG_PHASES[i];
      const drv = this._lastU[i];
      const hip = 0.56 * drv * Math.sin(ph);
      const knee = -0.34 * absVal(drv) * Math.cos(ph);
      ctrl[2 * i] = clamp(g * hip, -0.70, 0.70);
      ctrl[2 * i + 1] = clamp(g * knee, -0.60, 0.60);
    }
    for (let s = 0; s < this.config.substeps; s++) {
      this.mujoco.mj_step(this.model, this.data);
    }

    this.stepCount += 1;
    this.simTime += dt;
    this.tTrial += dt;
    this._bucketVTowSum += this._lastVTow;
    this._bucketTicks += 1;
    this._prevAbsorbed = 0.0;
    this._prevPain = 0.0;
    if (this.lastCapturePulse > 0.0) {
      this.lastCapturePulse = Math.max(0.0, this.lastCapturePulse - dt * 1.8);
    }

    const qpos = this.data.qpos;
    if (this.stepCount % 6 === 0) {
      this.trail.push([qpos[0], qpos[1]]);
      if (this.trail.length > 220) this.trail.shift();
    }

    const ndist = Math.hypot(this.beaconX - qpos[0], this.beaconY - qpos[1]);
    if (ndist < this.config.captureRadius) {
      this._prevAbsorbed = 0.28;
      this.captures += 1;
      this.lastCapturePulse = 1.0;
      this.window.push(1);
      if (this.window.length > 12) this.window.shift();
      let wins = 0;
      for (let i = 0; i < this.window.length; i++) wins += this.window[i];
      if (
        !this.lockLesson &&
        this.window.length >= 8 &&
        wins / this.window.length >= 0.75 &&
        this.lesson < LESSONS.length - 1
      ) {
        this.lesson += 1;
        this.window = [];
      }
      this.spawnBeacon();
    } else if (this.tTrial >= LESSONS[this.lesson].timeout) {
      this.fails += 1;
      this.window.push(0);
      if (this.window.length > 12) this.window.shift();
      this.spawnBeacon();
    }

    const { roll: r2, pitch: p2 } = quatToYawRollPitch(qpos, 3);
    if (Math.abs(r2) > 1.7 || Math.abs(p2) > 1.7 || qpos[2] < 0.12) {
      this._prevPain = 0.25;
      this.flipTime += dt;
      if (this.flipTime > 1.5) {
        this.falls += 1;
        qpos[2] = 0.32;
        qpos[3] = 1.0;
        qpos[4] = 0.0;
        qpos[5] = 0.0;
        qpos[6] = 0.0;
        this.data.qvel.fill(0.0);
        this.flipTime = 0.0;
      }
    } else {
      this.flipTime = 0.0;
    }

    if (this._bucketTicks >= 1800) {
      const dc = this.captures - this._bucketCapStart;
      const df = this.fails - this._bucketFailStart;
      this.history.push({
        day: this.simTime / DAY_DURATION_S,
        caps: dc,
        fails: df,
        wr: dc + df > 0 ? dc / (dc + df) : 0.0,
        vTow: this._bucketVTowSum / Math.max(1, this._bucketTicks),
        lesson: this.lesson,
      });
      if (this.history.length > 120) this.history.shift();
      this._bucketCapStart = this.captures;
      this._bucketFailStart = this.fails;
      this._bucketVTowSum = 0.0;
      this._bucketTicks = 0;
    }
  }

  step(agent) {
    const obs = this._buildObservation();
    const act = agent.step(obs);
    this._applyActuatorsAndStep(act.actuators);
  }

  stepScripted() {
    this._buildObservation();
    const u = scriptedTrotActuators(this._lastBearing);
    this._applyActuatorsAndStep(u);
  }

  getTelemetry() {
    let wins = 0;
    for (let i = 0; i < this.window.length; i++) wins += this.window[i];
    const wr = this.window.length > 0 ? wins / this.window.length : 0.0;
    const qpos = this.data.qpos;
    const { yaw, roll, pitch } = quatToYawRollPitch(qpos, 3);
    const touch = this.data.sensordata;
    return {
      step: this.stepCount,
      time: this.simTime,
      day: this.simTime / DAY_DURATION_S,
      lesson: this.lesson,
      lessonLabel: LESSONS[this.lesson].label,
      lessonDist: LESSONS[this.lesson].dist,
      captures: this.captures,
      fails: this.fails,
      falls: this.falls,
      winRate: wr,
      pos: [qpos[0], qpos[1], qpos[2]],
      yaw,
      roll,
      pitch,
      beacon: [this.beaconX, this.beaconY],
      dist: Math.hypot(this.beaconX - qpos[0], this.beaconY - qpos[1]),
      vTow: this._lastVTow,
      vTowEma: this._vTowEma,
      speedEma: this._speedEma,
      touch: [touch[0], touch[1], touch[2], touch[3]],
      footLoad: this._footEma.slice(),
      legGains: this.legGains.slice(),
      floorFriction: this.floorFriction,
      payloadKg: this.payloadKg,
      sensors: this._lastSensors.slice(),
      proprio: this._lastProprio.slice(),
      actuators: this._lastU.slice(),
      capturePulse: this.lastCapturePulse,
    };
  }
}

function absVal(x) {
  return x < 0 ? -x : x;
}
