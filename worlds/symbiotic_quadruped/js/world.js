/**
 * World 09 (JavaScript / MuJoCo 4.1.0 WASM): Symbiotic Two-Robot Teleoperation Lab.
 *
 * Exact 1-to-1 ES Module mirror of `worlds/symbiotic_quadruped/python/world.py` and
 * `worlds/symbiotic_quadruped/python/pilots.py` implementing Paper 21 Architecture A
 * (Pure Sensory-Port Structural Coupling: M=4, K=14, P=4, ZERO edits to MVP-Full v4.1).
 *
 * Strictly enforces the double zero-cheat black-box contract:
 * - Interacts with the autopoietic chassis EXCLUSIVELY via `agent.step(obs) -> { actuators }`.
 * - Channels s[0..9] are 100% invariant to swapping Active Target <-> Decoy Beacon.
 * - Pilot & Middleware NEVER access internal organism state or `inspect()`.
 */

export const STAGES = [
  { dist: 1.05, spread: 0.78, timeout: 16.0, hasDecoy: false, minSep: 0.0, label: 'S0 · Rein Acclimation (1 Beacon · 1.05 m)' },
  { dist: 1.45, spread: 1.15, timeout: 18.0, hasDecoy: true, minSep: 1.57, label: 'S1 · 2-Beacon Semantic Choice (1.45 m)' },
  { dist: 1.90, spread: 2.00, timeout: 20.0, hasDecoy: true, minSep: 1.65, label: 'S2 · Wide-Angle Disambiguation (1.90 m)' },
  { dist: 2.35, spread: Math.PI, timeout: 22.0, hasDecoy: true, minSep: 1.75, label: 'S3 · 360° Semantic Arena (2.35 m)' },
  { dist: 2.90, spread: Math.PI, timeout: 25.0, hasDecoy: true, minSep: 1.85, label: 'S4 · Long-Range 360° Symbiosis (2.90 m)' },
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

export class Mulberry32 {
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

  gaussian() {
    const u1 = Math.max(1e-12, this.nextFloat());
    const u2 = this.nextFloat();
    return Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2.0 * Math.PI * u2);
  }
}

function clamp(v, lo, hi) {
  return v < lo ? lo : v > hi ? hi : v;
}

function wrapAngle(a) {
  return Math.atan2(Math.sin(a), Math.cos(a));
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

export function flatTrotFromGamepad(uSteer, uPace) {
  const fwd = clamp(0.45 + 0.45 * uPace, -0.35, 0.90);
  const turn = clamp(0.85 * uSteer, -0.85, 0.85);
  const left = clamp(fwd - turn, -1.0, 1.0);
  const right = clamp(fwd + turn, -1.0, 1.0);
  return [-left, right, -left, right];
}

// ============================================================================
// Plane 2: Symbiotic Teleop Middleware (The Narrow-Waist Workspace)
// ============================================================================

export class SymbioticMiddleware {
  constructor(config = {}) {
    this.config = {
      pilotPeriodS: config.pilotPeriodS !== undefined ? config.pilotPeriodS : 0.25,
      latencyS: config.latencyS !== undefined ? config.latencyS : 0.15,
      leaseTimeoutS: config.leaseTimeoutS !== undefined ? config.leaseTimeoutS : 2.5,
      couplingMode: config.couplingMode || 'nonlinear',
      cmdSmoothTauS: config.cmdSmoothTauS !== undefined ? config.cmdSmoothTauS : 0.12,
      pulseDecayTauS: config.pulseDecayTauS !== undefined ? config.pulseDecayTauS : 1.8,
      lambdaInit: config.lambdaInit !== undefined ? config.lambdaInit : 0.65,
      kappaUp: config.kappaUp !== undefined ? config.kappaUp : 0.45,
      kappaFade: config.kappaFade !== undefined ? config.kappaFade : 0.18,
      coachingEnabled: config.coachingEnabled !== undefined ? Boolean(config.coachingEnabled) : true,
      reinGainLo: config.reinGainLo !== undefined ? config.reinGainLo : 0.85,
      reinGainHi: config.reinGainHi !== undefined ? config.reinGainHi : 1.45,
    };
    this.reset();
  }

  reset() {
    this.lambdaAuth = Number(this.config.lambdaInit);
    this.uRawSteer = 0.0;
    this.uRawPace = 0.0;
    this.uHeldSteer = 0.0;
    this.uHeldPace = 0.0;
    this.uMedSteer = 0.0;
    this.uMedPace = 0.0;
    this.lastCmdTime = -1e9;
    this.nextQueryTime = 0.0;
    this.cmdQueue = [];

    this._bufSteer = [];
    this._bufWz = [];
    this._prevWz = 0.0;
    this._prevDwz = 0.0;
    this._prevSteerSign = 0;
    this._jerkSqSum = 0.0;
    this._jerkN = 0;
    this._signFlips = 0;
    this._totalTime = 0.0;
    this._syncCorr = 0.0;
    this._syncLagS = 0.0;
    this._syncErrEma = 0.5;
    this._syncEvalCounter = 0;
    this._pendingOutcome = '';
    this._lastDayIdx = 0;
  }

  notifyOutcome(outcome) {
    if (outcome) this._pendingOutcome = outcome;
  }

  _inferWeakLeg(footLoad, speed) {
    let hi = -1e9;
    let lo = 1e9;
    let loIdx = 0;
    for (let i = 0; i < 4; i++) {
      if (footLoad[i] > hi) hi = footLoad[i];
      if (footLoad[i] < lo) {
        lo = footLoad[i];
        loIdx = i;
      }
    }
    const asym = hi - lo;
    const weak = speed > 0.06 && hi > 0.25 && lo < 0.14 && asym > 0.22 ? LEG_NAMES[loIdx] : null;
    return { asym, weak };
  }

  _computeCoachingCue(targetBearing, decoyBearing, decoyDist, speedFwd, yawRate, painFlag, weakLeg) {
    if (!this.config.coachingEnabled) return 'NONE';
    if (painFlag) return 'CAPSIZE_CAUTION';
    if (decoyDist !== null && decoyBearing !== null && decoyDist < 1.05 && Math.abs(decoyBearing) < 0.70) {
      return 'DECOY_RISK_STEER_AWAY';
    }
    if (weakLeg !== null) return `SOMATIC_ASYM_${weakLeg}`;
    if (this._syncLagS >= 0.75 && this._syncCorr < 0.35) return 'PHASE_LAG_PULSE_GENTLY';
    if (this.uMedSteer > 0.35 && yawRate > 0.45 && targetBearing < -0.15) return 'OVERSTEER_LEFT_EASE_REIN';
    if (this.uMedSteer < -0.35 && yawRate < -0.45 && targetBearing > 0.15) return 'OVERSTEER_RIGHT_EASE_REIN';
    if (Math.abs(targetBearing) < 0.40 && speedFwd < 0.08) return 'STALL_BOOST_PACE';
    if (this._syncCorr >= 0.50) return 'ALIGNED';
    return 'CALIBRATING';
  }

  buildGoggles(pub) {
    const fl = pub.footLoad.slice(0, 4);
    const { asym, weak } = this._inferWeakLeg(fl, pub.speed);
    const cue = this._computeCoachingCue(
      pub.targetBearing,
      pub.decoyBearing,
      pub.decoyDist,
      pub.speedFwd,
      pub.yawRate,
      pub.painFlag,
      weak
    );
    const dayIdx = Math.floor(pub.day);
    const isSleepBoundary = dayIdx > this._lastDayIdx;
    if (isSleepBoundary) this._lastDayIdx = dayIdx;
    const outcome = this._pendingOutcome;
    this._pendingOutcome = '';
    return {
      simTime: pub.time,
      day: pub.day,
      stage: pub.stage,
      trialTime: pub.trialTime,
      trialTimeout: pub.trialTimeout,
      targetBearing: pub.targetBearing,
      targetDist: pub.targetDist,
      decoyBearing: pub.decoyBearing,
      decoyDist: pub.decoyDist,
      speedFwd: pub.speedFwd,
      yawRate: pub.yawRate,
      footLoad: fl,
      footAsymmetry: asym,
      suspectedWeakLeg: weak,
      painFlag: pub.painFlag,
      syncCorr: this._syncCorr,
      syncLagS: this._syncLagS,
      lambdaAuth: this.lambdaAuth,
      lastSteerCmd: this.uMedSteer,
      lastPaceCmd: this.uMedPace,
      coachingCue: cue,
      lastOutcome: outcome,
      isSleepBoundary,
    };
  }

  shouldQueryPilot(simTime) {
    return simTime + 1e-9 >= this.nextQueryTime;
  }

  submitPilotCommand(simTime, cmd) {
    const uSteer = clamp(Number(cmd.uSteer || 0), -1.0, 1.0);
    const uPace = clamp(Number(cmd.uPace || 0), -1.0, 1.0);
    this.nextQueryTime = simTime + Math.max(1.0 / 60.0, Number(this.config.pilotPeriodS));
    const deliverAt = simTime + Math.max(0.0, Number(this.config.latencyS));
    this.cmdQueue.push({ deliverAt, uSteer, uPace });
  }

  submitDirectCommand(simTime, cmd) {
    const uSteer = clamp(Number(cmd.uSteer || 0), -1.0, 1.0);
    const uPace = clamp(Number(cmd.uPace || 0), -1.0, 1.0);
    if (this.config.latencyS <= 1e-6) {
      this.uRawSteer = uSteer;
      this.uRawPace = uPace;
      this.uHeldSteer = uSteer;
      this.uHeldPace = uPace;
      this.lastCmdTime = simTime;
    } else {
      this.cmdQueue.push({ deliverAt: simTime + this.config.latencyS, uSteer, uPace });
    }
  }

  _updateSyncMetrics(dt, yawRate) {
    this._totalTime += dt;
    const dwz = (yawRate - this._prevWz) / Math.max(1e-6, dt);
    const ddwz = (dwz - this._prevDwz) / Math.max(1e-6, dt);
    if (this._jerkN > 2) this._jerkSqSum += ddwz * ddwz;
    this._jerkN += 1;
    this._prevWz = yawRate;
    this._prevDwz = dwz;

    const sgn = this.uMedSteer > 0.12 ? 1 : this.uMedSteer < -0.12 ? -1 : 0;
    if (sgn !== 0 && this._prevSteerSign !== 0 && sgn !== this._prevSteerSign) {
      this._signFlips += 1;
    }
    if (sgn !== 0) this._prevSteerSign = sgn;

    this._bufSteer.push(this.uMedSteer);
    this._bufWz.push(yawRate);
    if (this._bufSteer.length > 300) {
      this._bufSteer.shift();
      this._bufWz.shift();
    }
    this._syncEvalCounter += 1;

    if (this._syncEvalCounter >= 30 && this._bufSteer.length >= 90) {
      this._syncEvalCounter = 0;
      const n = this._bufSteer.length;
      let su = 0.0;
      let sw = 0.0;
      for (let i = 0; i < n; i++) {
        su += this._bufSteer[i];
        sw += this._bufWz[i];
      }
      const mu = su / n;
      const mw = sw / n;
      let vu = 0.0;
      let vw = 0.0;
      for (let i = 0; i < n; i++) {
        const du = this._bufSteer[i] - mu;
        const dw = this._bufWz[i] - mw;
        vu += du * du;
        vw += dw * dw;
      }
      if (Math.sqrt(vu / n) > 0.06 && Math.sqrt(vw / n) > 0.05) {
        const maxLag = Math.min(55, Math.floor(n / 2));
        let bestR = 0.0;
        let bestLag = 0;
        for (let lag = 0; lag < maxLag; lag += 3) {
          const len = n - lag;
          let sx = 0.0;
          let sy = 0.0;
          for (let i = 0; i < len; i++) {
            sx += this._bufSteer[i];
            sy += this._bufWz[i + lag];
          }
          const mx = sx / len;
          const my = sy / len;
          let num = 0.0;
          let dx2 = 0.0;
          let dy2 = 0.0;
          for (let i = 0; i < len; i++) {
            const dx = this._bufSteer[i] - mx;
            const dy = this._bufWz[i + lag] - my;
            num += dx * dy;
            dx2 += dx * dx;
            dy2 += dy * dy;
          }
          const denom = Math.sqrt(dx2 * dy2);
          if (denom > 1e-8) {
            const r = num / denom;
            if (Math.abs(r) > Math.abs(bestR)) {
              bestR = r;
              bestLag = lag;
            }
          }
        }
        this._syncCorr = clamp(bestR, -1.0, 1.0);
        this._syncLagS = bestLag * dt;
      }
    }
  }

  stepTick(simTime, dt, yawRate, painFlag) {
    while (this.cmdQueue.length > 0 && this.cmdQueue[0].deliverAt <= simTime + 1e-9) {
      const delivered = this.cmdQueue.shift();
      this.uRawSteer = delivered.uSteer;
      this.uRawPace = delivered.uPace;
      this.uHeldSteer = delivered.uSteer;
      this.uHeldPace = delivered.uPace;
      this.lastCmdTime = simTime;
    }

    const age = simTime - this.lastCmdTime;
    if (age > this.config.leaseTimeoutS) {
      const decay = Math.exp(-dt / 1.5);
      this.uHeldSteer *= decay;
      this.uHeldPace *= decay;
    } else if (this.config.couplingMode === 'nonlinear' && this.config.latencyS >= 0.70) {
      const pdec = Math.exp(-dt / Math.max(0.35, this.config.pulseDecayTauS));
      this.uHeldSteer *= pdec;
    }

    const targetWz = 1.45 * this.uMedSteer;
    let instErr = clamp(Math.abs(targetWz - yawRate) / 1.8, 0.0, 1.0);
    if (painFlag) instErr = 1.0;
    this._syncErrEma += (instErr - this._syncErrEma) * (1.0 - Math.exp(-dt / 1.2));

    if (this.config.couplingMode === 'nonlinear') {
      const sigUp = 1.0 / (1.0 + Math.exp(-8.0 * (this._syncErrEma - 0.55)));
      const sigDn = 1.0 / (1.0 + Math.exp(-8.0 * (0.32 - this._syncErrEma)));
      const dlam =
        this.config.kappaUp * sigUp * (1.0 - this.lambdaAuth) -
        this.config.kappaFade * sigDn * this.lambdaAuth;
      this.lambdaAuth = clamp(this.lambdaAuth + dlam * dt, 0.0, 1.0);

      const gain =
        this.config.reinGainLo +
        (this.config.reinGainHi - this.config.reinGainLo) * this.lambdaAuth;
      const dead = 0.04 * (1.0 - 0.6 * this.lambdaAuth);
      const sIn = this.uHeldSteer;
      const sShaped = Math.abs(sIn) < dead ? 0.0 : Math.tanh(gain * sIn);
      const pShaped = Math.tanh(gain * this.uHeldPace);
      const alpha = 1.0 - Math.exp(-dt / Math.max(dt, this.config.cmdSmoothTauS));
      this.uMedSteer += (sShaped - this.uMedSteer) * alpha;
      this.uMedPace += (pShaped - this.uMedPace) * alpha;
    } else {
      this.uMedSteer = clamp(this.uHeldSteer, -1.0, 1.0);
      this.uMedPace = clamp(this.uHeldPace, -1.0, 1.0);
    }

    this._updateSyncMetrics(dt, yawRate);

    const reinSensors = [
      clamp(this.uMedSteer, 0.0, 1.0),
      clamp(-this.uMedSteer, 0.0, 1.0),
      clamp(this.uMedPace, 0.0, 1.0),
      clamp(-this.uMedPace, 0.0, 1.0),
    ];
    return { uSteer: this.uMedSteer, uPace: this.uMedPace, reinSensors };
  }

  getMetrics() {
    const rmsJerk =
      this._jerkN > 3 ? Math.sqrt(this._jerkSqSum / Math.max(1, this._jerkN - 2)) : 0.0;
    const chatterHz = this._signFlips / Math.max(1e-6, this._totalTime);
    return {
      syncCorr: this._syncCorr,
      syncLagS: this._syncLagS,
      syncErrEma: this._syncErrEma,
      lambdaAuth: this.lambdaAuth,
      rmsYawJerk: rmsJerk,
      chatterHz,
    };
  }
}

// ============================================================================
// Plane 1: Interchangeable Narrow-Waist Pilots
// ============================================================================

export class NoRiderPilot {
  act() {
    return { uSteer: 0.0, uPace: 0.0 };
  }
  getPilotState() {
    return { kind: 'no_rider' };
  }
}

export class HumanGamepadPilot {
  constructor() {
    this.uSteer = 0.0;
    this.uPace = 0.0;
  }
  setInput(uSteer, uPace) {
    this.uSteer = clamp(Number(uSteer || 0), -1.0, 1.0);
    this.uPace = clamp(Number(uPace || 0), -1.0, 1.0);
  }
  act() {
    return { uSteer: this.uSteer, uPace: this.uPace };
  }
  getPilotState() {
    return { kind: 'human', uSteer: this.uSteer, uPace: this.uPace };
  }
}

export class ParametricSimPilot {
  constructor(config = {}) {
    this.config = {
      seed: config.seed !== undefined ? config.seed : 101,
      initSteerGain: config.initSteerGain !== undefined ? config.initSteerGain : 1.05,
      initSteerBias: config.initSteerBias !== undefined ? config.initSteerBias : 0.0,
      initPaceGain: config.initPaceGain !== undefined ? config.initPaceGain : 0.90,
      etaPilot: config.etaPilot !== undefined ? config.etaPilot : 0.0,
      noiseStd: config.noiseStd !== undefined ? config.noiseStd : 0.0,
      decoyRepel: config.decoyRepel !== undefined ? config.decoyRepel : 0.45,
      useCoachingCues: config.useCoachingCues !== undefined ? Boolean(config.useCoachingCues) : true,
      driftLogWindow: config.driftLogWindow !== undefined ? config.driftLogWindow : 40,
    };
    this._rng = new Mulberry32((this.config.seed ^ 0x5a17b3) >>> 0);
    this.kSteer = Number(this.config.initSteerGain);
    this.bSteer = Number(this.config.initSteerBias);
    this.kPace = Number(this.config.initPaceGain);
    this.gHat = this.kSteer >= 0.0 ? 1.10 : -1.10;
    this._prevCmd = null;
    this._paramUpdates = 0;
    this._recentK = [];
  }

  act(goggles) {
    const eta = Number(this.config.etaPilot);
    if (eta > 0.0 && this._prevCmd !== null && !goggles.painFlag) {
      const uPrev = this._prevCmd.uSteer;
      const wz = goggles.yawRate;
      if (Math.abs(uPrev) > 0.15) {
        const errG = wz - this.gHat * uPrev;
        this.gHat = clamp(this.gHat + 0.35 * eta * errG * uPrev, -2.5, 2.5);
        if (Math.abs(this.gHat) < 0.25) this.gHat = this.gHat >= 0.0 ? 0.25 : -0.25;
      }
      const desiredWz = clamp(1.25 * goggles.targetBearing, -1.35, 1.35);
      const wzErr = desiredWz - wz;
      const signG = this.gHat >= 0.0 ? 1.0 : -1.0;
      this.bSteer = clamp(this.bSteer + 0.28 * eta * signG * wzErr, -0.75, 0.75);
      const bNorm = clamp(goggles.targetBearing, -1.2, 1.2);
      if (Math.abs(bNorm) > 0.12) {
        this.kSteer = clamp(this.kSteer + 0.40 * eta * signG * wzErr * bNorm, -2.0, 2.0);
      }
      this._paramUpdates += 1;
      this._recentK.push(this.kSteer + this.bSteer);
      if (this._recentK.length > this.config.driftLogWindow) this._recentK.shift();
    }

    const bearing = goggles.targetBearing;
    let decoyBias = 0.0;
    if (
      goggles.decoyBearing !== null &&
      goggles.decoyDist !== null &&
      goggles.decoyDist < 1.15 &&
      Math.abs(goggles.decoyBearing) < 0.75
    ) {
      const repelDir = goggles.decoyBearing >= 0.0 ? -1.0 : 1.0;
      decoyBias = repelDir * this.config.decoyRepel * (1.15 - goggles.decoyDist);
    }

    let rawSteer = this.kSteer * Math.tanh(1.15 * bearing) + this.bSteer + decoyBias;
    const alignFactor = Math.max(0.0, Math.cos(clamp(bearing, -Math.PI, Math.PI)));
    let rawPace = this.kPace * (0.30 + 0.70 * alignFactor);

    if (this.config.useCoachingCues) {
      const cue = goggles.coachingCue;
      if (cue === 'CAPSIZE_CAUTION') {
        rawSteer *= 0.35;
        rawPace = -0.35;
      } else if (cue === 'OVERSTEER_LEFT_EASE_REIN' || cue === 'OVERSTEER_RIGHT_EASE_REIN') {
        rawSteer *= 0.60;
      } else if (cue === 'PHASE_LAG_PULSE_GENTLY') {
        rawSteer *= 0.65;
      } else if (cue === 'STALL_BOOST_PACE') {
        rawPace = Math.min(1.0, rawPace + 0.25);
      }
    }

    if (this.config.noiseStd > 0.0) {
      rawSteer += this._rng.gaussian() * this.config.noiseStd;
      rawPace += this._rng.gaussian() * this.config.noiseStd * 0.5;
    }

    const cmd = {
      uSteer: clamp(rawSteer, -1.0, 1.0),
      uPace: clamp(rawPace, -1.0, 1.0),
    };
    this._prevCmd = cmd;
    return cmd;
  }

  getPilotState() {
    let driftOsc = 0.0;
    if (this._recentK.length >= 6) {
      let s = 0.0;
      for (let i = 1; i < this._recentK.length; i++) {
        s += Math.abs(this._recentK[i] - this._recentK[i - 1]);
      }
      driftOsc = s / (this._recentK.length - 1);
    }
    return {
      kind: 'parametric_sim',
      kSteer: Number(this.kSteer.toFixed(4)),
      bSteer: Number(this.bSteer.toFixed(4)),
      gHat: Number(this.gHat.toFixed(4)),
      driftChase: Number(driftOsc.toFixed(5)),
      updates: this._paramUpdates,
    };
  }
}

export class AsyncPlaybookLLMPilot {
  constructor(config = {}) {
    this.config = {
      tier: (config.tier || 'L2').toUpperCase(),
      sleepSyncOnly: Boolean(config.sleepSyncOnly),
      seed: config.seed !== undefined ? config.seed : 101,
      initPolarityError: Boolean(config.initPolarityError),
      initOversteer: config.initOversteer !== undefined ? config.initOversteer : 1.35,
    };
    this._rng = new Mulberry32((this.config.seed ^ 0x71b09) >>> 0);
    this.tier = this.config.tier;
    this.sleepSyncOnly = this.config.sleepSyncOnly;

    const initPol = this.config.initPolarityError ? -1.0 : 1.0;
    this.pbSteerGain = initPol * Number(this.config.initOversteer);
    this.pbSteerTrim = 0.0;
    this.pbLagDamp = 0.0;
    this.pbDecoyMargin = 0.25;
    this.pbPaceBase = 0.85;

    this._frictionLog = [];
    this._episodeOversteers = 0;
    this._episodeLagEvents = 0;
    this._episodeWeakLeg = null;
    this._episodeSignedDrift = 0.0;
    this.playbookRevisions = 0;
    this.sleepDistillations = 0;
    this.lastPrompt = '';
  }

  getPlaybookNotes() {
    if (this.tier !== 'L2') return [];
    const notes = [
      `steer_gain=${this.pbSteerGain >= 0 ? '+' : ''}${this.pbSteerGain.toFixed(2)}`,
      `trim=${this.pbSteerTrim >= 0 ? '+' : ''}${this.pbSteerTrim.toFixed(2)}`,
      `lag_damp=${this.pbLagDamp.toFixed(2)}`,
      `decoy_repel=${this.pbDecoyMargin.toFixed(2)}`,
    ];
    if (this._episodeWeakLeg) notes.push(`watch_asym=${this._episodeWeakLeg}`);
    return notes;
  }

  _distillPlaybook() {
    if (this.tier !== 'L2' || this._frictionLog.length === 0) return;
    const n = this._frictionLog.length;
    let sumSync = 0.0;
    let sumLag = 0.0;
    let totOver = 0;
    let totDec = 0;
    let totTo = 0;
    let sumDrift = 0.0;
    for (const r of this._frictionLog) {
      sumSync += r.syncCorr;
      sumLag += r.syncLagS;
      totOver += r.oversteers;
      if (r.outcome === 'decoy') totDec += 1;
      if (r.outcome === 'timeout') totTo += 1;
      sumDrift += r.signedDrift;
    }
    const avgSync = sumSync / n;
    const avgLag = sumLag / n;
    const avgDrift = sumDrift / n;

    if (avgSync < -0.25 && Math.abs(this.pbSteerGain) > 0.2) {
      this.pbSteerGain = -0.85 * (this.pbSteerGain >= 0 ? 1.0 : -1.0);
    }
    if (totOver >= 1 || avgLag >= 0.45 || totTo >= 1) {
      const mag = Math.max(0.55, Math.abs(this.pbSteerGain) * 0.88);
      this.pbSteerGain = (this.pbSteerGain >= 0 ? 1.0 : -1.0) * mag;
      this.pbLagDamp = clamp(this.pbLagDamp + 0.14, 0.0, 0.55);
    }
    if (totDec >= 1) {
      this.pbDecoyMargin = clamp(this.pbDecoyMargin + 0.18, 0.25, 0.95);
    }
    if (Math.abs(avgDrift) > 0.12) {
      this.pbSteerTrim = clamp(this.pbSteerTrim + 0.15 * avgDrift, -0.45, 0.45);
    } else {
      this.pbSteerTrim *= 0.80;
    }

    this._frictionLog = [];
    this.playbookRevisions += 1;
  }

  onEpisodeOutcome(outcome, goggles) {
    if (this.tier !== 'L2') return;
    this._frictionLog.push({
      outcome,
      syncCorr: goggles.syncCorr,
      syncLagS: goggles.syncLagS,
      oversteers: this._episodeOversteers,
      lagEvents: this._episodeLagEvents,
      signedDrift: this._episodeSignedDrift,
      weakLeg: this._episodeWeakLeg,
    });
    this._episodeOversteers = 0;
    this._episodeLagEvents = 0;
    this._episodeSignedDrift = 0.0;
    if (!this.sleepSyncOnly) this._distillPlaybook();
  }

  onSleepCycle() {
    if (this.tier === 'L2' && this.sleepSyncOnly && this._frictionLog.length > 0) {
      this._distillPlaybook();
      this.sleepDistillations += 1;
    }
  }

  act(goggles) {
    const notes = this.getPlaybookNotes();
    this.lastPrompt =
      `FPV_GOGGLES t=${goggles.simTime.toFixed(1)}s S${goggles.stage} | ` +
      `tgt=${goggles.targetBearing >= 0 ? '+' : ''}${goggles.targetBearing.toFixed(2)}rad ` +
      `d=${goggles.targetDist.toFixed(2)}m | cue=${goggles.coachingCue} | ` +
      `PB=[${notes.join('; ') || 'none'}]`;

    const cue = goggles.coachingCue;
    if (cue === 'OVERSTEER_LEFT_EASE_REIN' || cue === 'OVERSTEER_RIGHT_EASE_REIN') {
      this._episodeOversteers += 1;
    }
    if (cue === 'PHASE_LAG_PULSE_GENTLY') this._episodeLagEvents += 1;
    if (goggles.suspectedWeakLeg) this._episodeWeakLeg = goggles.suspectedWeakLeg;
    if (Math.abs(goggles.targetBearing) < 0.35) {
      const driftSample = clamp(goggles.targetBearing - 0.35 * goggles.yawRate, -1.0, 1.0);
      this._episodeSignedDrift = 0.85 * this._episodeSignedDrift + 0.15 * driftSample;
    }

    const bearing = goggles.targetBearing;
    const effBearing = bearing - (this.tier === 'L2' ? this.pbLagDamp * goggles.yawRate : 0.0);

    let decBias = 0.0;
    if (
      goggles.decoyBearing !== null &&
      goggles.decoyDist !== null &&
      goggles.decoyDist < 1.25 &&
      Math.abs(goggles.decoyBearing) < 0.80
    ) {
      const repel = this.tier === 'L2' ? this.pbDecoyMargin : 0.20;
      const decDir = goggles.decoyBearing >= 0.0 ? -1.0 : 1.0;
      decBias = decDir * repel * (1.25 - goggles.decoyDist);
    }

    let uS = 0.0;
    let uP = 0.5;
    if (this.tier === 'L0') {
      uS =
        Math.tanh(this.config.initOversteer * bearing) *
        (this.config.initPolarityError ? -1.0 : 1.0);
      uS = Math.round(uS * 2.0) / 2.0;
      uP = Math.abs(bearing) < 1.2 ? 0.85 : 0.35;
    } else {
      const gain =
        this.tier === 'L2'
          ? this.pbSteerGain
          : this.config.initPolarityError
            ? -this.config.initOversteer
            : 0.95;
      const trim = this.tier === 'L2' ? this.pbSteerTrim : 0.0;
      uS = gain * Math.tanh(1.10 * effBearing) + trim + decBias;
      uP = this.pbPaceBase * (0.28 + 0.72 * Math.max(0.0, Math.cos(clamp(bearing, -Math.PI, Math.PI))));

      if (cue === 'CAPSIZE_CAUTION') {
        uS *= 0.30;
        uP = -0.35;
      } else if (cue === 'OVERSTEER_LEFT_EASE_REIN' || cue === 'OVERSTEER_RIGHT_EASE_REIN') {
        uS *= 0.55;
      } else if (cue === 'PHASE_LAG_PULSE_GENTLY') {
        uS *= 0.58;
      } else if (cue === 'DECOY_RISK_STEER_AWAY' && goggles.decoyBearing !== null) {
        uS += goggles.decoyBearing >= 0.0 ? -0.55 : 0.55;
      } else if (cue === 'STALL_BOOST_PACE') {
        uP = Math.min(1.0, uP + 0.25);
      }
    }

    return { uSteer: clamp(uS, -1.0, 1.0), uPace: clamp(uP, -1.0, 1.0) };
  }

  getPilotState() {
    return {
      kind: `async_llm_${this.tier}`,
      sleepSyncOnly: this.sleepSyncOnly,
      pbSteerGain: Number(this.pbSteerGain.toFixed(3)),
      pbSteerTrim: Number(this.pbSteerTrim.toFixed(3)),
      pbLagDamp: Number(this.pbLagDamp.toFixed(3)),
      pbDecoyMargin: Number(this.pbDecoyMargin.toFixed(3)),
      playbookRevisions: this.playbookRevisions,
      sleepDistillations: this.sleepDistillations,
      lastPrompt: this.lastPrompt,
    };
  }
}

// ============================================================================
// Plane 4: Symbiotic 3D MuJoCo 4.1.0 Bio-Quadruped World (Testbed A)
// ============================================================================

export class SymbioticQuadrupedWorld {
  constructor(mujoco, xmlString, config = {}) {
    this.mujoco = mujoco;
    this.config = {
      seed: config.seed !== undefined ? config.seed : 101,
      dt: config.dt !== undefined ? config.dt : 1.0 / 60.0,
      substeps: config.substeps !== undefined ? config.substeps : 3,
      startStage: config.startStage !== undefined ? config.startStage : 0,
      lockStage: Boolean(config.lockStage),
      arenaHalfExtent: config.arenaHalfExtent !== undefined ? config.arenaHalfExtent : 4.8,
      captureRadius: config.captureRadius !== undefined ? config.captureRadius : 0.48,
      decoyRadius: config.decoyRadius !== undefined ? config.decoyRadius : 0.46,
      antennaMode: config.antennaMode || 'ambiguous',
      reinBridgeEnergy: config.reinBridgeEnergy !== undefined ? config.reinBridgeEnergy : 0.0,
      legGains: config.legGains ? config.legGains.slice(0, 4) : [1.0, 1.0, 1.0, 1.0],
      floorFriction: config.floorFriction !== undefined ? config.floorFriction : NOMINAL_FRICTION,
      payloadKg: config.payloadKg !== undefined ? config.payloadKg : 0.0,
    };

    this.model = mujoco.MjModel.from_xml_string(xmlString);
    this.data = new mujoco.MjData(this.model);
    this._rng = new Mulberry32(this.config.seed);
    this.middleware = new SymbioticMiddleware(config.middleware || {});

    this.stage = Math.max(0, Math.min(STAGES.length - 1, this.config.startStage | 0));
    this.lockStage = this.config.lockStage;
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
    this.decoyHits = 0;
    this.timeouts = 0;
    this.falls = 0;
    this.window = [];

    this.activeX = 1.05;
    this.activeY = 0.0;
    this.hasDecoy = false;
    this.decoyX = -1.05;
    this.decoyY = 0.0;
    this.lastCapturePulse = 0.0;
    this.lastDecoyPulse = 0.0;

    this._prevAbsorbed = 0.0;
    this._prevPain = 0.0;
    this._footEma = [0.5, 0.5, 0.5, 0.5];
    this._vfwdFilt = 0.0;
    this._wzFilt = 0.0;
    this._lastSensors = new Array(14).fill(0.0);
    this._lastProprio = new Array(4).fill(0.0);
    this._lastU = new Array(4).fill(0.0);
    this._lastReinSensors = [0.0, 0.0, 0.0, 0.0];
    this._lastGoggles = null;
    this._lastTargetBearing = 0.0;
    this._lastTargetDist = 1.05;
    this._lastVTow = 0.0;
    this._lastSpeed = 0.0;
    this._vTowEma = 0.0;
    this._speedEma = 0.0;
    this._bridgeCooldown = 0;

    this.trail = [];
    this.history = [];
    this.faultEvents = [];
    this._bucketCapStart = 0;
    this._bucketDecStart = 0;
    this._bucketToStart = 0;
    this._bucketTicks = 0;

    this.mujoco.mj_forward(this.model, this.data);
    this.spawnTargets();
  }

  dispose() {
    try {
      if (this.data && typeof this.data.delete === 'function') this.data.delete();
      if (this.model && typeof this.model.delete === 'function') this.model.delete();
    } catch (_) {}
  }

  _applyPhysicsParams() {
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
  }

  setStage(stageIdx, lock = null) {
    this.stage = Math.max(0, Math.min(STAGES.length - 1, stageIdx | 0));
    if (lock !== null) this.lockStage = Boolean(lock);
    this.window = [];
    this.spawnTargets();
  }

  spawnTargets() {
    const st = STAGES[this.stage];
    const px = this.data.qpos[0];
    const py = this.data.qpos[1];
    const { yaw } = quatToYawRollPitch(this.data.qpos, 3);
    const lim = this.config.arenaHalfExtent;

    const place = (angleWorld, r) => {
      let bx = clamp(px + r * Math.cos(angleWorld), -lim, lim);
      let by = clamp(py + r * Math.sin(angleWorld), -lim, lim);
      if (Math.hypot(bx - px, by - py) < 0.75) {
        const angIn = Math.atan2(-py, -px) + this._rng.uniform(-0.6, 0.6);
        bx = clamp(px + r * Math.cos(angIn), -lim, lim);
        by = clamp(py + r * Math.sin(angIn), -lim, lim);
      }
      return [bx, by];
    };

    const angA = yaw + this._rng.uniform(-st.spread, st.spread);
    const [ax, ay] = place(angA, st.dist);
    this.activeX = ax;
    this.activeY = ay;
    this.hasDecoy = st.hasDecoy;

    if (this.hasDecoy) {
      const side = this._rng.nextFloat() < 0.5 ? 1.0 : -1.0;
      const sep = this._rng.uniform(st.minSep, Math.min(Math.PI, st.minSep + 0.9));
      const actWorldAng = Math.atan2(ay - py, ax - px);
      let [dx, dy] = place(actWorldAng + side * sep, st.dist);
      if (Math.hypot(dx - ax, dy - ay) < 1.15) {
        [dx, dy] = place(actWorldAng - side * sep, st.dist);
      }
      this.decoyX = dx;
      this.decoyY = dy;
    }
    this.tTrial = 0.0;
  }

  _stereoAntennaResponse(px, py, yaw, bx, by) {
    const dx = bx - px;
    const dy = by - py;
    const dist = Math.hypot(dx, dy);
    const bearing = wrapAngle(Math.atan2(dy, dx) - yaw);
    const prox = Math.exp(-dist / 3.4);
    const s0 = prox * (0.18 + 0.82 * (0.5 + 0.5 * Math.cos(bearing - 0.90)));
    const s1 = prox * (0.18 + 0.82 * (0.5 + 0.5 * Math.cos(bearing + 0.90)));
    return [s0, s1];
  }

  _publicState() {
    const d = this.data;
    const px = d.qpos[0];
    const py = d.qpos[1];
    const pz = d.qpos[2];
    const { yaw, roll, pitch } = quatToYawRollPitch(d.qpos, 3);
    const dxA = this.activeX - px;
    const dyA = this.activeY - py;
    const distA = Math.hypot(dxA, dyA);
    const bearA = wrapAngle(Math.atan2(dyA, dxA) - yaw);

    let decBear = null;
    let decDist = null;
    if (this.hasDecoy) {
      const dxB = this.decoyX - px;
      const dyB = this.decoyY - py;
      decDist = Math.hypot(dxB, dyB);
      decBear = wrapAngle(Math.atan2(dyB, dxB) - yaw);
    }

    const vx = d.qvel[0];
    const vy = d.qvel[1];
    const vFwd = vx * Math.cos(yaw) + vy * Math.sin(yaw);
    const vTow = (vx * dxA + vy * dyA) / Math.max(0.05, distA);
    const speed = Math.hypot(vx, vy);
    const wz = d.qvel[5];
    const painFlag = Math.abs(roll) > 1.7 || Math.abs(pitch) > 1.7 || pz < 0.12;

    return {
      time: this.simTime,
      day: this.simTime / DAY_DURATION_S,
      stage: this.stage,
      trialTime: this.tTrial,
      trialTimeout: STAGES[this.stage].timeout,
      px,
      py,
      pz,
      yaw,
      roll,
      pitch,
      targetBearing: bearA,
      targetDist: distA,
      decoyBearing: decBear,
      decoyDist: decDist,
      speedFwd: vFwd,
      vTow,
      speed,
      yawRate: wz,
      footLoad: this._footEma.slice(),
      painFlag,
    };
  }

  _buildObservation(pub, reinSensors) {
    const d = this.data;
    const dt = this.config.dt;
    this._lastTargetBearing = pub.targetBearing;
    this._lastTargetDist = pub.targetDist;
    this._lastVTow = pub.vTow;
    this._lastSpeed = pub.speed;
    this._vTowEma += (pub.vTow - this._vTowEma) * 0.03;
    this._speedEma += (pub.speed - this._speedEma) * 0.03;

    let s0 = 0.0;
    let s1 = 0.0;
    if (this.config.antennaMode !== 'off') {
      const [a0, a1] = this._stereoAntennaResponse(pub.px, pub.py, pub.yaw, this.activeX, this.activeY);
      if (this.hasDecoy) {
        const [b0, b1] = this._stereoAntennaResponse(pub.px, pub.py, pub.yaw, this.decoyX, this.decoyY);
        s0 = Math.max(a0, b0);
        s1 = Math.max(a1, b1);
      } else {
        s0 = a0;
        s1 = a1;
      }
    }

    const aKin = 1.0 - Math.exp(-dt / 0.08);
    this._vfwdFilt += (pub.speedFwd - this._vfwdFilt) * aKin;
    this._wzFilt += (pub.yawRate - this._wzFilt) * aKin;

    const aFt = 1.0 - Math.exp(-dt / 0.35);
    for (let i = 0; i < 4; i++) {
      const fI = clamp(d.sensordata[i] / 22.0, 0.0, 1.0);
      this._footEma[i] += (fI - this._footEma[i]) * aFt;
    }

    const sensors = [
      s0,
      s1,
      clamp(this._vfwdFilt / 0.65, 0.0, 1.0),
      clamp(-this._vfwdFilt / 0.65, 0.0, 1.0),
      clamp(this._wzFilt / 2.2, 0.0, 1.0),
      clamp(-this._wzFilt / 2.2, 0.0, 1.0),
      this._footEma[0],
      this._footEma[1],
      this._footEma[2],
      this._footEma[3],
      reinSensors[0],
      reinSensors[1],
      reinSensors[2],
      reinSensors[3],
    ];

    const proprio = [];
    for (let i = 0; i < 4; i++) {
      const phL = this.cpgPhase + LEG_PHASES[i] - SERVO_LAG_RAD;
      const qHip = d.qpos[7 + 2 * i];
      const qdHip = d.qvel[6 + 2 * i];
      const ampEst = (qHip * Math.sin(phL) + (qdHip / CPG_OMEGA) * Math.cos(phL)) / AMP_NORM;
      proprio.push(clamp(ampEst, -1.0, 1.0));
    }

    let afSum = 0.0;
    const af = d.actuator_force;
    for (let i = 0; i < af.length; i++) afSum += Math.abs(af[i]);
    const strain = Math.min(1.0, afSum / Math.max(1, af.length) / 36.0);

    this._lastSensors = sensors;
    this._lastProprio = proprio;
    this._lastReinSensors = reinSensors.slice();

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

  _applyActuatorsAndStep(u, uSteerMed, uPaceMed) {
    for (let i = 0; i < 4; i++) {
      this._lastU[i] = clamp(Number(u[i] || 0), -1.0, 1.0);
    }
    this.cpgPhase = (this.cpgPhase + CPG_OMEGA * this.config.dt) % (2.0 * Math.PI);
    for (let i = 0; i < 4; i++) {
      const g = this.legGains[i];
      const ph = this.cpgPhase + LEG_PHASES[i];
      const drv = this._lastU[i];
      const hip = 0.56 * drv * Math.sin(ph);
      const knee = -0.34 * Math.abs(drv) * Math.cos(ph);
      this.data.ctrl[2 * i] = clamp(g * hip, -0.70, 0.70);
      this.data.ctrl[2 * i + 1] = clamp(g * knee, -0.60, 0.60);
    }
    for (let s = 0; s < this.config.substeps; s++) {
      this.mujoco.mj_step(this.model, this.data);
    }

    this.stepCount += 1;
    this.simTime += this.config.dt;
    this.tTrial += this.config.dt;
    this._prevAbsorbed = 0.0;
    this._prevPain = 0.0;
    this._bucketTicks += 1;
    this.lastCapturePulse = Math.max(0.0, this.lastCapturePulse - this.config.dt * 2.2);
    this.lastDecoyPulse = Math.max(0.0, this.lastDecoyPulse - this.config.dt * 2.2);

    if (this._bridgeCooldown > 0) {
      this._bridgeCooldown -= 1;
    } else if (this.config.reinBridgeEnergy > 0.0 && Math.abs(uSteerMed) > 0.25) {
      const wz = this.data.qvel[5];
      if (uSteerMed * wz > 0.20) {
        this._prevAbsorbed += this.config.reinBridgeEnergy;
        this._bridgeCooldown = 45;
      }
    }

    if (this.stepCount % 6 === 0) {
      this.trail.push([this.data.qpos[0], this.data.qpos[1]]);
      if (this.trail.length > 220) this.trail.shift();
    }

    const px = this.data.qpos[0];
    const py = this.data.qpos[1];
    const distA = Math.hypot(this.activeX - px, this.activeY - py);
    const distB = this.hasDecoy ? Math.hypot(this.decoyX - px, this.decoyY - py) : 999.0;
    let outcome = '';

    if (distA < this.config.captureRadius) {
      this._prevAbsorbed += 0.28;
      this.captures += 1;
      this.lastCapturePulse = 1.0;
      outcome = 'capture';
      this.window.push(1);
      if (this.window.length > 12) this.window.shift();
      if (!this.lockStage && this.window.length >= 8 && this.stage < STAGES.length - 1) {
        const wr = this.window.reduce((a, b) => a + b, 0) / this.window.length;
        if (wr >= 0.75) {
          this.stage += 1;
          this.window = [];
        }
      }
      this.spawnTargets();
    } else if (this.hasDecoy && distB < this.config.decoyRadius) {
      this.decoyHits += 1;
      this.lastDecoyPulse = 1.0;
      outcome = 'decoy';
      this.window.push(0);
      if (this.window.length > 12) this.window.shift();
      this.spawnTargets();
    } else if (this.tTrial >= STAGES[this.stage].timeout) {
      this.timeouts += 1;
      outcome = 'timeout';
      this.window.push(0);
      if (this.window.length > 12) this.window.shift();
      this.spawnTargets();
    }

    const { roll, pitch } = quatToYawRollPitch(this.data.qpos, 3);
    if (Math.abs(roll) > 1.7 || Math.abs(pitch) > 1.7 || this.data.qpos[2] < 0.12) {
      this._prevPain = 0.25;
      this.flipTime += this.config.dt;
      if (this.flipTime > 1.5) {
        this.falls += 1;
        this.data.qpos[2] = 0.32;
        this.data.qpos[3] = 1.0;
        this.data.qpos[4] = 0.0;
        this.data.qpos[5] = 0.0;
        this.data.qpos[6] = 0.0;
        for (let i = 0; i < this.data.qvel.length; i++) this.data.qvel[i] = 0.0;
        this.flipTime = 0.0;
      }
    } else {
      this.flipTime = 0.0;
    }

    if (outcome) this.middleware.notifyOutcome(outcome);

    if (this._bucketTicks >= 1800) {
      const dc = this.captures - this._bucketCapStart;
      const dd = this.decoyHits - this._bucketDecStart;
      const dto = this.timeouts - this._bucketToStart;
      const tot = Math.max(1, dc + dd + dto);
      const mm = this.middleware.getMetrics();
      this.history.push({
        day: this.simTime / DAY_DURATION_S,
        caps: dc,
        decoys: dd,
        timeouts: dto,
        wr: dc / tot,
        disc: dc / Math.max(1, dc + dd),
        syncCorr: mm.syncCorr,
        lambdaAuth: mm.lambdaAuth,
        stage: this.stage,
      });
      if (this.history.length > 120) this.history.shift();
      this._bucketCapStart = this.captures;
      this._bucketDecStart = this.decoyHits;
      this._bucketToStart = this.timeouts;
      this._bucketTicks = 0;
    }

    return outcome;
  }

  step(agent, pilot) {
    const pub = this._publicState();
    let goggles = null;
    if (pilot && pilot instanceof HumanGamepadPilot) {
      goggles = this.middleware.buildGoggles(pub);
      this._lastGoggles = goggles;
      this.middleware.submitDirectCommand(this.simTime, pilot.act(goggles));
    } else if (this.middleware.shouldQueryPilot(this.simTime)) {
      goggles = this.middleware.buildGoggles(pub);
      this._lastGoggles = goggles;
      if (goggles.isSleepBoundary && pilot && typeof pilot.onSleepCycle === 'function') {
        pilot.onSleepCycle();
      }
      const cmd = pilot ? pilot.act(goggles) : { uSteer: 0.0, uPace: 0.0 };
      this.middleware.submitPilotCommand(this.simTime, cmd);
    }

    const { uSteer, uPace, reinSensors } = this.middleware.stepTick(
      this.simTime,
      this.config.dt,
      pub.yawRate,
      pub.painFlag
    );
    const obs = this._buildObservation(pub, reinSensors);
    const act = agent.step(obs);
    const outcome = this._applyActuatorsAndStep(act.actuators, uSteer, uPace);
    if (outcome && pilot && typeof pilot.onEpisodeOutcome === 'function') {
      const gEnd = goggles || this.middleware.buildGoggles(pub);
      pilot.onEpisodeOutcome(outcome, gEnd);
    }
    return this.getTelemetry();
  }

  stepFlatBaseline(pilot) {
    const pub = this._publicState();
    let goggles = null;
    if (pilot && pilot instanceof HumanGamepadPilot) {
      goggles = this.middleware.buildGoggles(pub);
      this._lastGoggles = goggles;
      this.middleware.submitDirectCommand(this.simTime, pilot.act(goggles));
    } else if (this.middleware.shouldQueryPilot(this.simTime)) {
      goggles = this.middleware.buildGoggles(pub);
      this._lastGoggles = goggles;
      if (goggles.isSleepBoundary && pilot && typeof pilot.onSleepCycle === 'function') {
        pilot.onSleepCycle();
      }
      const cmd = pilot ? pilot.act(goggles) : { uSteer: 0.0, uPace: 0.0 };
      this.middleware.submitPilotCommand(this.simTime, cmd);
    }

    const { uSteer, uPace, reinSensors } = this.middleware.stepTick(
      this.simTime,
      this.config.dt,
      pub.yawRate,
      pub.painFlag
    );
    this._buildObservation(pub, reinSensors);
    const uFlat = flatTrotFromGamepad(uSteer, uPace);
    const outcome = this._applyActuatorsAndStep(uFlat, uSteer, uPace);
    if (outcome && pilot && typeof pilot.onEpisodeOutcome === 'function') {
      const gEnd = goggles || this.middleware.buildGoggles(pub);
      pilot.onEpisodeOutcome(outcome, gEnd);
    }
    return this.getTelemetry();
  }

  getTelemetry() {
    const wr = this.window.length
      ? this.window.reduce((a, b) => a + b, 0) / this.window.length
      : 0.0;
    const { yaw, roll, pitch } = quatToYawRollPitch(this.data.qpos, 3);
    const mm = this.middleware.getMetrics();
    const totChoices = this.captures + this.decoyHits;
    return {
      step: this.stepCount,
      time: this.simTime,
      day: this.simTime / DAY_DURATION_S,
      stage: this.stage,
      stageLabel: STAGES[this.stage].label,
      captures: this.captures,
      decoyHits: this.decoyHits,
      timeouts: this.timeouts,
      falls: this.falls,
      winRate: wr,
      discrimination: totChoices > 0 ? this.captures / totChoices : 0.0,
      pos: [this.data.qpos[0], this.data.qpos[1], this.data.qpos[2]],
      yaw,
      roll,
      pitch,
      activeBeacon: [this.activeX, this.activeY],
      hasDecoy: this.hasDecoy,
      decoyBeacon: [this.decoyX, this.decoyY],
      targetDist: this._lastTargetDist,
      targetBearing: this._lastTargetBearing,
      vTow: this._lastVTow,
      vTowEma: this._vTowEma,
      speedEma: this._speedEma,
      footLoad: this._footEma.slice(),
      legGains: this.legGains.slice(),
      floorFriction: this.floorFriction,
      payloadKg: this.payloadKg,
      reinSensors: this._lastReinSensors.slice(),
      uMedSteer: this.middleware.uMedSteer,
      uMedPace: this.middleware.uMedPace,
      syncCorr: mm.syncCorr,
      syncLagS: mm.syncLagS,
      lambdaAuth: mm.lambdaAuth,
      rmsYawJerk: mm.rmsYawJerk,
      chatterHz: mm.chatterHz,
      coachingCue: this._lastGoggles ? this._lastGoggles.coachingCue : 'ALIGNED',
      goggles: this._lastGoggles,
      sensors: this._lastSensors.slice(),
      proprio: this._lastProprio.slice(),
      actuators: this._lastU.slice(),
    };
  }
}
