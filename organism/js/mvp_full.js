/**
 * Exact 1-to-1 ES Module JavaScript port of organism/python/mvp_full.py.
 * General, embodiment-agnostic MVP-Full continual-learning organism
 * (Blocks 0A, 0B_IMM, 0B_SLEEP, 1_ACT, 1_SENS, THAL, 2, 3, 4, 5; B6 optional/unplugged).
 *
 * Cross-language numerical parity with Python canonical core is verified to < 1e-9
 * by tests/verify_parity.py.
 */

import { Mulberry32 } from './prng.js';

function clamp(x, lo, hi) {
  if (!Number.isFinite(x)) return 0.0;
  if (x < lo) return lo;
  if (x > hi) return hi;
  return x;
}

function solveLinear(mat, rhs) {
  const n = rhs.length;
  const a = mat.map((row) => row.slice());
  const b = rhs.slice();

  for (let col = 0; col < n; col++) {
    let pivotRow = col;
    let pivotVal = Math.abs(a[col][col]);
    for (let r = col + 1; r < n; r++) {
      const v = Math.abs(a[r][col]);
      if (v > pivotVal) {
        pivotVal = v;
        pivotRow = r;
      }
    }
    if (pivotVal < 1e-10) continue;
    if (pivotRow !== col) {
      const tmpRow = a[col];
      a[col] = a[pivotRow];
      a[pivotRow] = tmpRow;
      const tmpB = b[col];
      b[col] = b[pivotRow];
      b[pivotRow] = tmpB;
    }
    const diag = a[col][col];
    for (let r = col + 1; r < n; r++) {
      const factor = a[r][col] / diag;
      for (let c = col; c < n; c++) {
        a[r][c] -= factor * a[col][c];
      }
      b[r] -= factor * b[col];
    }
  }

  const x = new Array(n).fill(0.0);
  for (let r = n - 1; r >= 0; r--) {
    const diag = a[r][r];
    if (Math.abs(diag) < 1e-10) {
      x[r] = 0.0;
      continue;
    }
    let s = b[r];
    for (let c = r + 1; c < n; c++) {
      s -= a[r][c] * x[c];
    }
    x[r] = s / diag;
  }
  return x;
}

export class MVPFullOrganism {
  constructor(config) {
    this.config = config;
    this._rng = new Mulberry32(config.seed);

    this._m = config.num_actuators;
    this._k = config.num_sensors;
    this._p = config.num_proprio;

    this._tick = 0;
    this._time = 0.0;

    // BLOCK 0A
    this._e_fast = 0.72;
    this._e_slow = 0.78;
    this._h_star = 0.78;
    this._m_stress = 1.0;
    this._m_scarcity = 1.0;
    this._ultradian_phase = 0.0;
    this._power_ceiling = 1.0;
    this._total_absorbed = 0.0;
    this._neuropod_events = 0;

    // BLOCK 0B-1
    this._damage_ema = 0.0;
    this._strain_ema = 0.0;
    this._strain_base = 0.08;
    this._sickness = 0.0;
    this._sickness_safe_mode = false;

    // BLOCK 0B-2
    this._process_s = 0.05;
    this._process_c = 0.0;
    this._internal_circadian = 0.20;
    this._sleep_state = 'WAKE';
    this._sleep_timer = 0.0;
    this._sleep_cycles = 0;
    this._shy_events = 0;
    this._pruned_slots_total = 0;

    // BLOCK 1
    this._s_fast = new Array(this._k).fill(0.0);
    this._s_prev = new Array(this._k).fill(0.0);
    this._s_base = new Array(this._k).fill(0.0);
    this._ds = new Array(this._k).fill(0.0);
    this._s_initialized = false;

    this._pairs = [];
    for (let i = 0; i < this._k; i++) {
      for (let j = i + 1; j < this._k; j++) {
        if (this._pairs.length < 12) this._pairs.push([i, j]);
      }
    }

    this._cpg_phase = [];
    for (let i = 0; i < this._m; i++) {
      this._cpg_phase.push(this._rng.uniform(0.0, 2.0 * Math.PI));
    }
    this._cpg_freq = [];
    for (let idx = 0; idx < this._m; idx++) {
      this._cpg_freq.push(0.52 + 0.31 * idx);
    }
    this._u_prev = new Array(this._m).fill(0.0);
    this._u_ema = new Array(this._m).fill(0.0);

    this._w_mot = Array.from({ length: this._m }, () => new Array(this._p).fill(0.0));
    this._p_mot = Array.from({ length: this._m }, (_, i) =>
      Array.from({ length: this._m }, (__, j) => (i === j ? 8.0 : 0.0))
    );
    this._e_m = 0.0;
    this._mot_conf = 0.0;

    this._w_sens = Array.from({ length: this._m }, () => new Array(this._k).fill(0.0));
    this._p_sens = Array.from({ length: this._m }, (_, i) =>
      Array.from({ length: this._m }, (__, j) => (i === j ? 8.0 : 0.0))
    );
    this._e_s = 0.0;

    // BLOCK 2
    this._drive_prev = 0.0;
    this._drive_now = 0.0;
    this._pain_ema = 0.0;
    this._recoil_timer = 0.0;
    this._recoil_u = new Array(this._m).fill(0.0);
    this._delta_td = 0.0;
    this._v_prev = 0.0;
    this._v_now = 0.0;
    this._v_sel_prev = 0.0;
    this._r_sel_accum = 0.0;
    this._pain_sel_accum = 0.0;
    this._credit_sel_accum = 0.0;

    // BLOCK 3
    this._da = 0.0;
    this._ne = 0.35;
    this._ach = 0.55;
    this._serotonin = 0.60;
    this._surprise_ema = 0.0;
    this._curve_s_gain = 1.0;
    this._curve_invu_center = 0.30;
    this._curve_u_floor = 0.14;
    this._curve_w_dip = 0.25;

    // THAL + BLOCK 4
    this._d_z = 2 * this._k + this._pairs.length + this._p + 1;
    this._d_sparse = 48;
    this._top_k = 10;
    this._d_phi = this._d_z + this._d_sparse;
    this._n_slots = 12;

    const scale = 1.0 / Math.sqrt(this._d_z + 1);
    this._r_proj = [];
    for (let i = 0; i < this._d_sparse; i++) {
      const row = [];
      for (let j = 0; j < this._d_z + 1; j++) {
        row.push(this._rng.gaussian() * scale);
      }
      this._r_proj.push(row);
    }
    this._phi_now = new Array(this._d_phi).fill(0.0);
    this._phi_prev = new Array(this._d_phi).fill(0.0);
    this._phi_sel_prev = new Array(this._d_phi).fill(0.0);

    this._slot_targets = this._initSlotPrototypes();

    this._w_d1 = Array.from({ length: this._n_slots }, () => new Array(this._d_phi).fill(0.0));
    this._w_d2 = Array.from({ length: this._n_slots }, () => new Array(this._d_phi).fill(0.0));
    this._e_trace = Array.from({ length: this._n_slots }, () => new Array(this._d_phi).fill(0.0));
    this._slot_utility = new Array(this._n_slots).fill(0.15);
    this._slot_uses = new Array(this._n_slots).fill(0);
    this._slot_fatigue = new Array(this._n_slots).fill(0.0);

    this._w_val = new Array(this._d_phi).fill(0.0);
    this._e_val = new Array(this._d_phi).fill(0.0);

    this._active_slot = 1;
    this._selection_accum = 0.0;
    this._selection_dt = 0.14;
    this._dwell_timer = 0.0;
    this._dwell_duration = 0.55;
    this._policy_conf = 0.0;
    this._plasticity_burn_step = 0.0;

    // BLOCK 5
    this._b5_capacity = 120;
    this._b5_buffer = [];
    this._b5_archive = [];
    this._swr_bursts = 0;
    this._last_swr_time = -999.0;
  }

  _initSlotPrototypes() {
    const targets = [new Array(this._p).fill(0.0)];
    const primes = [2, 3, 5, 7, 11, 13, 17, 19];
    for (let idx = 1; idx < this._n_slots; idx++) {
      let vec = [];
      for (let d = 0; d < this._p; d++) {
        const base = primes[d % primes.length];
        let f = 1.0;
        let r = 0.0;
        let n = idx;
        while (n > 0) {
          f /= base;
          r += f * (n % base);
          n = Math.floor(n / base);
        }
        const val = (2.0 * r - 1.0) * 0.94 + this._rng.uniform(-0.06, 0.06);
        vec.push(clamp(val, -0.95, 0.95));
      }
      let norm2 = 0.0;
      for (let d = 0; d < this._p; d++) norm2 += vec[d] * vec[d];
      const norm = Math.sqrt(norm2);
      if (norm < 0.62) {
        const s = 0.68 / Math.max(norm, 1e-4);
        vec = vec.map((v) => clamp(v * s, -0.95, 0.95));
      }
      targets.push(vec);
    }
    return targets;
  }

  step(obs) {
    const dt = obs.dt > 0.0 ? Number(obs.dt) : this.config.dt;
    this._tick += 1;
    this._time += dt;
    this._plasticity_burn_step = 0.0;

    const sensors = obs.sensors.map(Number);
    const proprio = obs.proprio.map(Number);
    const absorbed = Math.max(0.0, Number(obs.absorbed_energy || 0.0));
    const pain = Math.max(0.0, Number(obs.pain || 0.0));
    const damage = Math.max(0.0, Number(obs.damage || 0.0));
    const strain = Math.max(0.0, Number(obs.strain || 0.0));
    const extCirc = obs.circadian_phase !== undefined && obs.circadian_phase !== null
      ? Number(obs.circadian_phase)
      : null;

    this._stepB0bImmune(dt, damage, strain);
    const neuropodCredit = this._stepB0aEndocrine(dt, absorbed);
    this._stepB0bSleep(dt, extCirc);

    if (this._sleep_state !== 'WAKE') {
      this._u_prev = new Array(this._m).fill(0.0);
      this._u_ema = this._u_ema.map((v) => v * 0.9);
      this._s_prev = sensors.slice();
      return { actuators: new Array(this._m).fill(0.0) };
    }

    this._stepB1SensorimotorUpdate(dt, sensors, proprio, pain);

    this._pain_ema += (pain - this._pain_ema) * Math.min(1.0, dt / 0.25);
    const zT = this._buildThalamicState(proprio);
    this._phi_prev = this._phi_now;
    this._phi_now = this._buildB4Features(zT);
    this._v_prev = this._v_now;
    this._v_now = this._predictValue(this._phi_now);

    const hardBoundary = this._stepB2Homeostasis(dt, neuropodCredit, pain);
    this._stepB3Neuromodulators(dt, pain);
    this._stepB4B5LearningAndSelection(dt, proprio, neuropodCredit, pain, hardBoundary);
    const uOut = this._synthesizeActuation(dt);

    this._u_prev = uOut.slice();
    const emaA = Math.min(1.0, dt / 0.18);
    for (let i = 0; i < this._m; i++) {
      this._u_ema[i] += (uOut[i] - this._u_ema[i]) * emaA;
    }

    return { actuators: uOut };
  }

  inspect() {
    let activeLtm = 0;
    for (let i = 0; i < this._n_slots; i++) {
      if (this._slot_utility[i] > 0.30) activeLtm += 1;
    }
    return {
      tick: this._tick,
      time: this._time,
      b0a: {
        e_fast: this._e_fast,
        e_slow: this._e_slow,
        h_star: this._h_star,
        m_stress: this._m_stress,
        m_scarcity: this._m_scarcity,
        power_ceiling: this._power_ceiling,
        total_absorbed: this._total_absorbed,
        neuropod_events: this._neuropod_events,
      },
      b0b: {
        sleep_state: this._sleep_state,
        process_s: this._process_s,
        process_c: this._process_c,
        sleep_cycles: this._sleep_cycles,
        shy_events: this._shy_events,
        pruned_slots_total: this._pruned_slots_total,
        sickness: this._sickness,
        sickness_safe_mode: this._sickness_safe_mode,
        strain_ema: this._strain_ema,
      },
      b1: {
        e_m: this._e_m,
        e_s: this._e_s,
        mot_conf: this._mot_conf,
        w_mot: this._w_mot.map((row) => row.slice()),
        s_fast: this._s_fast.slice(),
        ds: this._ds.slice(),
      },
      b2: {
        drive: this._drive_now,
        delta_td: this._delta_td,
        v_now: this._v_now,
        recoil_active: this._recoil_timer > 0.0,
      },
      b3: {
        da: this._da,
        ne: this._ne,
        ach: this._ach,
        serotonin: this._serotonin,
        curve_s_gain: this._curve_s_gain,
        curve_w_dip: this._curve_w_dip,
      },
      b4: {
        active_slot: this._active_slot,
        active_target: this._slot_targets[this._active_slot].slice(),
        active_ltm_slots: activeLtm,
        slot_targets: this._slot_targets.map((g) => g.slice()),
        slot_utility: this._slot_utility.slice(),
        slot_uses: this._slot_uses.slice(),
      },
      b5: {
        buffer_len: this._b5_buffer.length,
        archive_len: this._b5_archive.length,
        swr_bursts: this._swr_bursts,
      },
    };
  }

  _stepB0bImmune(dt, damage, strain) {
    this._damage_ema += (damage - this._damage_ema) * Math.min(1.0, dt / 0.8);
    this._strain_ema += (strain - this._strain_ema) * Math.min(1.0, dt / 0.5);
    this._strain_base += (this._strain_ema - this._strain_base) * Math.min(1.0, dt / 25.0);
    const strainExcess = Math.max(0.0, this._strain_ema - this._strain_base - 0.18);
    const targetSick = clamp(2.2 * this._damage_ema + 1.5 * strainExcess, 0.0, 1.0);
    this._sickness += (targetSick - this._sickness) * Math.min(1.0, dt / 1.5);
    if (this._sickness > 0.45) this._sickness_safe_mode = true;
    else if (this._sickness < 0.20) this._sickness_safe_mode = false;
  }

  _stepB0aEndocrine(dt, absorbed) {
    let sumU2 = 0.0;
    for (let i = 0; i < this._m; i++) sumU2 += this._u_prev[i] * this._u_prev[i];
    const meanU2 = sumU2 / this._m;
    const burn = this._sleep_state === 'WAKE'
      ? (0.0022 + 0.0032 * meanU2) * dt
      : 0.0006 * dt;

    this._e_fast = clamp(this._e_fast - burn, 0.0, 1.0);

    let neuropodCredit = 0.0;
    if (absorbed > 0.0) {
      this._total_absorbed += absorbed;
      this._neuropod_events += 1;
      neuropodCredit = absorbed;
      const roomFast = 1.0 - this._e_fast;
      const toFast = Math.min(roomFast, absorbed);
      this._e_fast += toFast;
      const overflow = absorbed - toFast;
      if (overflow > 0.0) {
        this._e_slow = clamp(this._e_slow + 0.75 * overflow, 0.0, 1.0);
      }
    }

    if (this._e_fast < 0.52 && this._e_slow > 0.05) {
      const transfer = Math.min(0.014 * dt, this._e_slow * 0.15 * dt, 0.52 - this._e_fast);
      this._e_slow -= transfer;
      this._e_fast += transfer;
    } else if (this._e_fast > 0.78 && this._e_slow < 0.98) {
      const store = Math.min(0.012 * dt, this._e_fast - 0.78, 0.98 - this._e_slow);
      this._e_fast -= store;
      this._e_slow += store;
    }

    const scarcityLoad =
      Math.max(0.0, this._h_star - this._e_fast) +
      0.6 * Math.max(0.0, this._h_star - this._e_slow);
    const stressLoad = this._pain_ema + this._sickness + 0.4 * scarcityLoad;
    this._m_scarcity = clamp(
      this._m_scarcity * (1.0 + 0.004 * (scarcityLoad - 0.20) * dt),
      0.65,
      2.20
    );
    this._m_stress = clamp(
      this._m_stress * (1.0 + 0.005 * (stressLoad - 0.18) * dt),
      0.65,
      2.20
    );

    const targetH = clamp(0.74 + 0.09 * (this._m_scarcity - 1.0), 0.70, 0.90);
    this._h_star += (targetH - this._h_star) * Math.min(1.0, dt / 60.0);

    this._ultradian_phase = (this._ultradian_phase + dt * 0.05) % 1.0;

    const combinedEnergy = this._e_fast + 0.45 * this._e_slow;
    let baseCeil = 0.46 + 0.54 * clamp(combinedEnergy / 0.85, 0.0, 1.0);
    if (this._sickness_safe_mode) baseCeil *= 0.62;
    this._power_ceiling = clamp(baseCeil, 0.32, 1.0);

    return neuropodCredit;
  }

  _stepB0bSleep(dt, extCircadian) {
    let phase;
    if (extCircadian !== null) {
      phase = ((extCircadian % 1.0) + 1.0) % 1.0;
      this._internal_circadian = phase;
    } else {
      this._internal_circadian = (this._internal_circadian + dt / 150.0) % 1.0;
      phase = this._internal_circadian;
    }

    this._process_c = 0.5 * (1.0 - Math.sin(2.0 * Math.PI * phase));

    if (this._sleep_state === 'WAKE') {
      const wakeAccrual =
        (0.0052 + 0.012 * this._sickness) * dt + 0.025 * this._plasticity_burn_step;
      this._process_s = clamp(this._process_s + wakeAccrual, 0.0, 1.0);

      const sleepPressure = this._process_s + 0.24 * this._process_c;
      if (sleepPressure >= 0.95 && this._e_fast > 0.18 && this._pain_ema < 0.15) {
        this._sleep_state = 'NREM';
        this._sleep_timer = 0.0;
        this._sleep_cycles += 1;
        this._runNremMaintenance();
      }
    } else if (this._sleep_state === 'NREM') {
      this._sleep_timer += dt;
      this._process_s = clamp(this._process_s - 0.15 * dt, 0.04, 1.0);
      if (this._sleep_timer >= 5.0 || this._e_fast < 0.14) {
        this._sleep_state = 'REM';
        this._sleep_timer = 0.0;
        this._runRemRecombination();
      }
    } else {
      this._sleep_timer += dt;
      this._process_s = clamp(this._process_s - 0.05 * dt, 0.04, 1.0);
      if (this._sleep_timer >= 2.0 || this._e_fast < 0.14) {
        this._sleep_state = 'WAKE';
        this._sleep_timer = 0.0;
      }
    }
  }

  _runNremMaintenance() {
    for (const ep of this._b5_archive) {
      for (const [phi, slotIdx, weight] of ep) {
        const lr = 0.045 * weight;
        for (let d = 0; d < this._d_phi; d++) {
          if (phi[d] !== 0.0) {
            this._w_val[d] += lr * 0.6 * phi[d];
            this._w_d1[slotIdx][d] += lr * phi[d];
          }
        }
        this._slot_utility[slotIdx] = Math.min(1.5, this._slot_utility[slotIdx] + 0.05 * weight);
      }
    }

    const shyAlpha = 0.95;
    for (let d = 0; d < this._d_phi; d++) this._w_val[d] *= shyAlpha;
    for (let j = 0; j < this._n_slots; j++) {
      for (let d = 0; d < this._d_phi; d++) {
        this._w_d1[j][d] *= shyAlpha;
        this._w_d2[j][d] *= shyAlpha;
      }
      this._slot_utility[j] *= 0.92;
    }
    this._shy_events += 1;

    let weakest = -1;
    let weakVal = 0.13;
    for (let j = 1; j < this._n_slots; j++) {
      if (this._slot_utility[j] < weakVal) {
        weakVal = this._slot_utility[j];
        weakest = j;
      }
    }
    if (weakest > 0) {
      this._w_d1[weakest] = new Array(this._d_phi).fill(0.0);
      this._w_d2[weakest] = new Array(this._d_phi).fill(0.0);
      this._e_trace[weakest] = new Array(this._d_phi).fill(0.0);
      const nt = [];
      for (let p = 0; p < this._p; p++) nt.push(this._rng.uniform(-0.92, 0.92));
      this._slot_targets[weakest] = nt;
      this._slot_utility[weakest] = 0.16;
      this._slot_uses[weakest] = 0;
      this._pruned_slots_total += 1;
    }
  }

  _runRemRecombination() {
    this._ne = 0.0;
    this._ach = 0.85;
    const order = [];
    for (let j = 1; j < this._n_slots; j++) order.push(j);
    order.sort((a, b) => this._slot_utility[b] - this._slot_utility[a]);
    if (order.length >= 3 && this._slot_utility[order[0]] > 0.28) {
      const a = order[0];
      const b = order[1];
      const weak = order[order.length - 1];
      if (this._slot_utility[weak] < 0.16) {
        for (let p = 0; p < this._p; p++) {
          const mid = 0.5 * (this._slot_targets[a][p] + this._slot_targets[b][p]);
          const jitter = this._rng.uniform(-0.18, 0.18);
          this._slot_targets[weak][p] = clamp(mid + jitter, -0.95, 0.95);
        }
        this._slot_utility[weak] = 0.18;
      }
    }
  }

  _rlsUpdate(wMat, pMat, xIn, yObs, lam) {
    const m = xIn.length;
    const outDim = yObs.length;

    let errSq = 0.0;
    const err = new Array(outDim).fill(0.0);
    for (let o = 0; o < outDim; o++) {
      let pred = 0.0;
      for (let i = 0; i < m; i++) pred += wMat[i][o] * xIn[i];
      const e = yObs[o] - pred;
      err[o] = e;
      errSq += e * e;
    }

    const px = new Array(m).fill(0.0);
    let quad = 0.0;
    for (let i = 0; i < m; i++) {
      let s = 0.0;
      for (let j = 0; j < m; j++) s += pMat[i][j] * xIn[j];
      px[i] = s;
      quad += xIn[i] * s;
    }

    const denom = lam + Math.max(0.0, quad);
    const invD = 1.0 / denom;
    const gain = px.map((v) => v * invD);

    for (let i = 0; i < m; i++) {
      const g = gain[i];
      for (let o = 0; o < outDim; o++) {
        wMat[i][o] = clamp(wMat[i][o] + g * err[o], -4.0, 4.0);
      }
    }

    const invLam = 1.0 / lam;
    const newP = Array.from({ length: m }, () => new Array(m).fill(0.0));
    for (let i = 0; i < m; i++) {
      const gi = gain[i];
      for (let j = 0; j < m; j++) {
        newP[i][j] = (pMat[i][j] - gi * px[j]) * invLam;
      }
    }

    let trace = 0.0;
    for (let i = 0; i < m; i++) {
      for (let j = i; j < m; j++) {
        let sym = 0.5 * (newP[i][j] + newP[j][i]);
        if (i === j) {
          sym = Math.max(sym, 1e-3) + 1e-4;
          trace += sym;
        }
        pMat[i][j] = sym;
        pMat[j][i] = sym;
      }
    }

    const maxTrace = 24.0 * m;
    if (trace > maxTrace) {
      const scale = maxTrace / trace;
      for (let i = 0; i < m; i++) {
        for (let j = 0; j < m; j++) pMat[i][j] *= scale;
      }
    }

    return Math.sqrt(errSq / outDim);
  }

  _stepB1SensorimotorUpdate(dt, sensors, proprio, pain = 0.0) {
    if (!this._s_initialized) {
      this._s_fast = sensors.slice();
      this._s_prev = sensors.slice();
      this._s_base = sensors.slice();
      this._s_initialized = true;
    }

    const aFast = 1.0 - Math.exp(-dt / 0.08);
    const aBase = 1.0 - Math.exp(-dt / 2.60);
    const deltaS = new Array(this._k).fill(0.0);
    for (let k = 0; k < this._k; k++) {
      const prev = this._s_fast[k];
      this._s_fast[k] = prev + (sensors[k] - prev) * aFast;
      this._s_base[k] += (this._s_fast[k] - this._s_base[k]) * aBase;
      this._ds[k] = Math.tanh(7.0 * (this._s_fast[k] - this._s_base[k]));
      deltaS[k] = clamp((this._s_fast[k] - prev) / Math.max(dt, 1e-3), -3.0, 3.0);
    }
    this._s_prev = sensors.slice();

    let uNorm2 = 0.0;
    for (let i = 0; i < this._m; i++) uNorm2 += this._u_prev[i] * this._u_prev[i];
    if (uNorm2 > 1e-4 && pain < 0.05) {
      this._e_m = this._rlsUpdate(this._w_mot, this._p_mot, this._u_prev, proprio, 0.988);
      this._e_s = this._rlsUpdate(this._w_sens, this._p_sens, this._u_prev, deltaS, 0.992);
    } else {
      this._e_m *= 0.95;
      this._e_s *= 0.95;
    }

    let frob = 0.0;
    for (let i = 0; i < this._m; i++) {
      for (let j = 0; j < this._p; j++) frob += this._w_mot[i][j] * this._w_mot[i][j];
    }
    this._mot_conf = clamp(Math.sqrt(frob) / 0.55, 0.0, 1.0);
  }

  _buildThalamicState(proprio) {
    const trnGain = 0.78 + 0.35 * this._ach;
    const z = [];
    for (let k = 0; k < this._k; k++) z.push(Math.tanh(2.5 * this._s_fast[k]) * trnGain);
    for (let k = 0; k < this._k; k++) z.push(this._ds[k] * trnGain);
    for (const [i, j] of this._pairs) {
      const denom = Math.abs(this._s_fast[i]) + Math.abs(this._s_fast[j]) + 0.02;
      const contrast = Math.tanh((9.5 * (this._s_fast[i] - this._s_fast[j])) / denom);
      z.push(contrast * trnGain);
    }
    for (let p = 0; p < this._p; p++) z.push(Math.tanh(1.4 * proprio[p]));
    z.push(Math.tanh(3.0 * this._pain_ema));
    return z;
  }

  _buildB4Features(zT) {
    const phiDirect = zT.map((v) => 0.52 * v);

    const raw = new Array(this._d_sparse).fill(0.0);
    const zExt = zT.concat([0.25]);
    for (let i = 0; i < this._d_sparse; i++) {
      const row = this._r_proj[i];
      let s = 0.0;
      for (let j = 0; j < zExt.length; j++) s += row[j] * zExt[j];
      raw[i] = s > 0.0 ? s : 0.0;
    }

    const indices = [];
    for (let i = 0; i < this._d_sparse; i++) indices.push(i);
    indices.sort((a, b) => raw[b] - raw[a]);

    const phiSparse = new Array(this._d_sparse).fill(0.0);
    let norm2 = 0.0;
    for (let t = 0; t < this._top_k; t++) {
      const idx = indices[t];
      const v = raw[idx];
      phiSparse[idx] = v;
      norm2 += v * v;
    }

    if (norm2 > 1e-12) {
      let zSq = 0.0;
      for (let i = 0; i < zT.length; i++) zSq += zT[i] * zT[i];
      const zMag = Math.tanh(Math.sqrt(zSq));
      const inv = (0.65 * zMag) / Math.sqrt(norm2);
      for (let t = 0; t < this._top_k; t++) {
        phiSparse[indices[t]] *= inv;
      }
    }

    return phiDirect.concat(phiSparse);
  }

  _predictValue(phi) {
    let s = 0.0;
    for (let d = 0; d < this._d_phi; d++) {
      if (phi[d] !== 0.0) s += this._w_val[d] * phi[d];
    }
    return clamp(s, -2.5, 2.5);
  }

  _stepB2Homeostasis(dt, neuropodCredit, pain) {
    this._drive_prev = this._drive_now;

    const dFast = Math.max(0.0, this._h_star - this._e_fast);
    const dSlow = Math.max(0.0, this._h_star - this._e_slow);
    const dMeta = dFast * dFast + 0.5 * dSlow * dSlow;
    let dImm = 0.35 * this._sickness;
    if (this._e_fast < 0.22) dImm *= 0.3;
    this._drive_now = dMeta + dImm + 0.6 * this._pain_ema;

    let hardBoundary = false;
    if (pain > 0.08) {
      hardBoundary = true;
      if (this._recoil_timer <= 0.06) {
        this._recoil_timer = 0.38;
        this._recoil_u = [];
        for (let i = 0; i < this._m; i++) {
          const kick = 0.55 * Math.sin(this._cpg_phase[i] + 1.45 * i);
          this._recoil_u.push(clamp(-0.80 * this._u_ema[i] + kick, -1.0, 1.0));
        }
      }
    }
    if (this._recoil_timer > 0.0) {
      this._recoil_timer = Math.max(0.0, this._recoil_timer - dt);
    }

    const rCal = 5.0 * neuropodCredit;
    this._r_sel_accum += rCal;
    this._pain_sel_accum = Math.max(this._pain_sel_accum, pain);
    this._credit_sel_accum += neuropodCredit;
    return hardBoundary;
  }

  _stepB3Neuromodulators(dt, pain) {
    const surprise = clamp(0.55 * this._e_m + 0.45 * this._e_s + 0.8 * pain, 0.0, 2.0);
    this._surprise_ema += (surprise - this._surprise_ema) * Math.min(1.0, dt / 0.45);

    const hunger = Math.max(0.0, this._h_star - this._e_fast);
    const urgency =
      1.0 / (1.0 + Math.exp(-6.0 * (hunger * this._m_scarcity * this._curve_s_gain - 0.22)));
    const ultradian = 0.90 + 0.10 * Math.sin(2.0 * Math.PI * this._ultradian_phase);

    this._da = clamp(this._delta_td * (0.80 + 0.50 * urgency) * ultradian, -2.5, 2.5);

    let sumDs = 0.0;
    for (let k = 0; k < this._k; k++) sumDs += Math.abs(this._ds[k]);
    const signalLevel = sumDs / this._k;
    const boredom = Math.max(0.0, 0.12 - signalLevel) * 2.2;
    const highErr = Math.max(0.0, this._surprise_ema - 0.28) * 1.3;
    let uVal = this._curve_u_floor + boredom + highErr + 0.25 * pain;
    if (this._sickness_safe_mode) uVal *= 0.55;
    this._ne = clamp(uVal * (0.85 + 0.20 * this._m_stress), 0.06, 1.0);

    const diff = this._surprise_ema - this._curve_invu_center;
    const invU = Math.exp(-(diff * diff) / 0.16);
    this._ach = clamp((0.30 + 0.70 * invU) * ultradian, 0.18, 1.0);

    const hd = hunger - 0.35;
    const wVal =
      0.62 - this._curve_w_dip * Math.exp(-(hd * hd) / 0.04) + 0.20 * (1.0 - this._sickness);
    this._serotonin = clamp(wVal, 0.20, 0.95);

    if (this._da > 0.30) {
      this._curve_w_dip = clamp(this._curve_w_dip + 0.008, 0.15, 0.55);
      this._curve_s_gain = clamp(this._curve_s_gain + 0.003, 0.80, 1.40);
    }
  }

  _slotSimilarity(a, b) {
    if (a === b) return 1.0;
    const ga = this._slot_targets[a];
    const gb = this._slot_targets[b];
    let d2 = 0.0;
    for (let p = 0; p < this._p; p++) {
      const diff = ga[p] - gb[p];
      d2 += diff * diff;
    }
    const sim = Math.exp(-d2 / 0.36);
    return sim > 0.25 ? sim : 0.0;
  }

  _stepB4B5LearningAndSelection(dt, proprio, neuropodCredit, pain, hardBoundary) {
    if (this._b5_buffer.length > 0) {
      const tagDecay = Math.exp(-dt / 24.0);
      const kept = [];
      for (const [phiE, slotE, tagE, bndE] of this._b5_buffer) {
        const nt = tagE * tagDecay;
        if (nt > 0.03) kept.push([phiE, slotE, nt, bndE]);
      }
      this._b5_buffer = kept;
    }

    if (neuropodCredit > 0.02 && this._time - this._last_swr_time > 0.25) {
      this._fireAwakeReverseSwr(neuropodCredit);
      this._last_swr_time = this._time;
    }

    this._selection_accum += dt;
    if (this._selection_accum < this._selection_dt && !hardBoundary) return;

    const stepDt = this._selection_accum;
    this._selection_accum = 0.0;

    const tauGamma = 4.0 + 5.0 * this._serotonin;
    const gammaStep = Math.exp(-stepDt / tauGamma);
    const stepPain = this._pain_sel_accum;
    const hadCredit = this._credit_sel_accum > 0.02;
    const bootstrap = hadCredit ? 0.0 : gammaStep * this._v_now;

    const tdCal = clamp(this._r_sel_accum + bootstrap - this._v_sel_prev, -2.5, 2.5);

    let sumAbsDs = 0.0;
    for (let k = 0; k < this._k; k++) sumAbsDs += Math.abs(this._ds[k]);
    const anomalyMag = sumAbsDs / this._k;
    const caloricMaturity = clamp(this._neuropod_events / 3.0, 0.0, 1.0);
    const antiSpin = Math.max(0.0, 1.0 - 2.0 * this._slot_fatigue[this._active_slot]);
    const lcCuriosity =
      (1.0 - 0.80 * caloricMaturity) * antiSpin * 0.14 * Math.max(0.0, anomalyMag - 0.08);

    const painPenalty = (this._pain_ema > 0.16 ? 0.55 : 0.10) * stepPain;
    const tdAct = clamp(tdCal + lcCuriosity - painPenalty, -2.5, 2.5);
    this._delta_td = tdAct;

    const hunger = Math.max(0.0, this._h_star - this._e_fast);
    const urgency =
      1.0 / (1.0 + Math.exp(-6.0 * (hunger * this._m_scarcity * this._curve_s_gain - 0.22)));
    const daCal = clamp(tdCal * (0.80 + 0.50 * urgency), -2.5, 2.5);
    const daAct = clamp(tdAct * (0.80 + 0.50 * urgency), -2.5, 2.5);
    this._da = daAct;

    this._r_sel_accum = 0.0;
    this._pain_sel_accum = 0.0;
    this._credit_sel_accum = 0.0;
    this._v_sel_prev = this._v_now;

    const decayE = Math.exp(-stepDt / 0.45);
    const decayV = Math.exp(-stepDt / 1.40);
    for (let j = 0; j < this._n_slots; j++) {
      const tr = this._e_trace[j];
      const sim = this._slotSimilarity(j, this._active_slot);
      if (sim > 0.0) {
        for (let d = 0; d < this._d_phi; d++) {
          tr[d] = tr[d] * decayE + sim * this._phi_sel_prev[d];
        }
      } else {
        for (let d = 0; d < this._d_phi; d++) tr[d] *= decayE;
      }
    }
    for (let d = 0; d < this._d_phi; d++) {
      this._e_val[d] = this._e_val[d] * decayV + this._phi_sel_prev[d];
    }

    let burn = 0.0;
    if (Math.abs(daCal) > 0.015 && stepPain < 0.08) {
      const lrVal = (daCal > 0.0 ? 0.060 : 0.015) * this._ach;
      for (let d = 0; d < this._d_phi; d++) {
        const ev = this._e_val[d];
        if (Math.abs(ev) > 1e-6) {
          const dw = lrVal * daCal * ev;
          this._w_val[d] += dw;
          burn += Math.abs(dw);
        }
      }
    }

    if (Math.abs(daAct) > 0.015) {
      const lrAct = 0.16 * this._ach;
      if (daAct > 0.0) {
        for (let j = 0; j < this._n_slots; j++) {
          const tr = this._e_trace[j];
          const wD1 = this._w_d1[j];
          let slotDw = 0.0;
          for (let d = 0; d < this._d_phi; d++) {
            if (Math.abs(tr[d]) > 1e-6) {
              const dw = lrAct * daAct * tr[d];
              wD1[d] += dw;
              slotDw += Math.abs(dw);
            }
          }
          if (slotDw > 0.0) {
            burn += slotDw;
            this._slot_utility[j] = Math.min(1.5, this._slot_utility[j] + 0.025 * daAct);
          }
        }
        if (this._active_slot > 0 && daAct > 0.15) {
          const g = this._slot_targets[this._active_slot];
          for (let p = 0; p < this._p; p++) {
            g[p] = clamp(g[p] + 0.025 * (proprio[p] - g[p]), -0.95, 0.95);
          }
        }
      } else {
        const negMag = -daAct;
        for (let j = 0; j < this._n_slots; j++) {
          const tr = this._e_trace[j];
          const wD2 = this._w_d2[j];
          for (let d = 0; d < this._d_phi; d++) {
            if (Math.abs(tr[d]) > 1e-6) {
              const dw = lrAct * 0.95 * negMag * tr[d];
              wD2[d] += dw;
              burn += Math.abs(dw);
            }
          }
        }
      }
    }

    if (burn > 0.0) {
      this._plasticity_burn_step += Math.min(burn, 1.5);
      this._applyHomeostaticScaling();
    }

    this._phi_sel_prev = this._phi_now.slice();

    const fatDecay = Math.exp(-stepDt / 4.5);
    for (let j = 0; j < this._n_slots; j++) this._slot_fatigue[j] *= fatDecay;
    if (daCal > 0.025 || hadCredit) {
      this._slot_fatigue[this._active_slot] *= 0.20;
    } else {
      this._slot_fatigue[this._active_slot] = Math.min(
        1.0,
        this._slot_fatigue[this._active_slot] + 0.28 * stepDt
      );
    }

    if (this._b5_buffer.length >= this._b5_capacity) this._b5_buffer.shift();
    this._b5_buffer.push([
      this._phi_now.slice(),
      this._active_slot,
      1.0,
      hardBoundary || stepPain > 0.08,
    ]);

    const qVals = new Array(this._n_slots).fill(0.0);
    let qMax = -1e9;
    let qMin = 1e9;
    for (let j = 0; j < this._n_slots; j++) {
      const w1 = this._w_d1[j];
      const w2 = this._w_d2[j];
      let q = 0.0;
      for (let d = 0; d < this._d_phi; d++) {
        if (this._phi_now[d] !== 0.0) q += (w1[d] - w2[d]) * this._phi_now[d];
      }
      if (j === 0 && this._e_fast < this._h_star) q -= 0.35;
      qVals[j] = q - 0.38 * this._slot_fatigue[j];
      if (q > qMax) qMax = q;
      if (q < qMin) qMin = q;
    }

    const qSpread = Math.max(0.0, qMax - qMin);
    this._policy_conf = clamp(qSpread / 0.85, 0.0, 1.0);
    const targetDwell = 1.30 - 1.08 * this._policy_conf;
    this._dwell_duration = clamp(targetDwell, 0.20, 1.35);

    this._dwell_timer += stepDt;
    const stnInterrupt =
      hardBoundary ||
      (daAct < -0.045 && this._dwell_timer >= 0.14) ||
      (this._ne > 0.72 && this._dwell_timer >= 0.14);
    if (this._dwell_timer >= this._dwell_duration || stnInterrupt) {
      this._dwell_timer = 0.0;
      let bestSlot = 0;
      let bestScore = -1e9;
      const noiseStd = 0.04 + (0.28 - 0.16 * this._policy_conf) * this._ne;
      for (let j = 0; j < this._n_slots; j++) {
        const score = qVals[j] + this._rng.gaussian() * noiseStd;
        if (score > bestScore) {
          bestScore = score;
          bestSlot = j;
        }
      }
      this._active_slot = bestSlot;
      this._slot_uses[bestSlot] += 1;
    }
  }

  _fireAwakeReverseSwr(neuropodCredit) {
    if (this._b5_buffer.length === 0) return;
    this._swr_bursts += 1;
    const gammaSwr = 0.91 + 0.05 * this._serotonin;
    let targetVal = clamp(3.2 * neuropodCredit, 0.45, 2.2);

    const n = this._b5_buffer.length;
    const start = Math.max(0, n - 64);
    const archivedEp = [];
    let burn = 0.0;

    for (let idx = n - 1; idx >= start; idx--) {
      const [phiE, slotE, tagE, bndE] = this._b5_buffer[idx];
      const eff = targetVal * tagE;
      if (eff < 0.03) break;

      const vEst = this._predictValue(phiE);
      const vErr = clamp(eff - vEst, -1.5, 1.8);
      const lrV = 0.18;
      const lrA = 0.13 * eff;
      for (let d = 0; d < this._d_phi; d++) {
        if (phiE[d] !== 0.0) {
          const dv = lrV * vErr * phiE[d];
          this._w_val[d] += dv;
          burn += Math.abs(dv);
        }
      }
      for (let j = 0; j < this._n_slots; j++) {
        const sim = this._slotSimilarity(j, slotE);
        if (sim > 0.0) {
          const wD1 = this._w_d1[j];
          const kLr = lrA * sim;
          for (let d = 0; d < this._d_phi; d++) {
            if (phiE[d] !== 0.0) {
              const da = kLr * phiE[d];
              wD1[d] += da;
              burn += Math.abs(da);
            }
          }
        }
      }

      this._slot_utility[slotE] = Math.min(1.5, this._slot_utility[slotE] + 0.10 * eff);
      if (archivedEp.length < 18) archivedEp.push([phiE.slice(), slotE, Math.min(1.0, eff)]);

      targetVal *= gammaSwr;
      if (bndE) targetVal *= 0.25;
    }

    if (archivedEp.length > 0) {
      if (this._b5_archive.length >= 8) this._b5_archive.shift();
      this._b5_archive.push(archivedEp);
    }

    this._plasticity_burn_step += Math.min(burn, 2.0);
    this._applyHomeostaticScaling();
  }

  _applyHomeostaticScaling() {
    let vSq = 0.0;
    for (let d = 0; d < this._d_phi; d++) vSq += this._w_val[d] * this._w_val[d];
    const vNorm = Math.sqrt(vSq);
    if (vNorm > 2.8) {
      const s = 2.8 / vNorm;
      for (let d = 0; d < this._d_phi; d++) this._w_val[d] *= s;
    }

    for (let j = 0; j < this._n_slots; j++) {
      let s1 = 0.0;
      let s2 = 0.0;
      for (let d = 0; d < this._d_phi; d++) {
        s1 += this._w_d1[j][d] * this._w_d1[j][d];
        s2 += this._w_d2[j][d] * this._w_d2[j][d];
      }
      const n1 = Math.sqrt(s1);
      if (n1 > 2.8) {
        const s = 2.8 / n1;
        for (let d = 0; d < this._d_phi; d++) this._w_d1[j][d] *= s;
      }
      const n2 = Math.sqrt(s2);
      if (n2 > 2.8) {
        const s = 2.8 / n2;
        for (let d = 0; d < this._d_phi; d++) this._w_d2[j][d] *= s;
      }
    }
  }

  _synthesizeActuation(dt) {
    const uCpg = new Array(this._m).fill(0.0);
    for (let i = 0; i < this._m; i++) {
      this._cpg_phase[i] = (this._cpg_phase[i] + this._cpg_freq[i] * dt) % (2.0 * Math.PI);
      uCpg[i] = Math.sin(this._cpg_phase[i]);
    }

    if (this._recoil_timer > 0.0) {
      return this._recoil_u.map((v) => clamp(v * this._power_ceiling, -1.0, 1.0));
    }

    const gTarget = this._slot_targets[this._active_slot];
    const rho = 0.08;
    const aMat = Array.from({ length: this._m }, () => new Array(this._m).fill(0.0));
    const rhs = new Array(this._m).fill(0.0);
    for (let i = 0; i < this._m; i++) {
      for (let j = 0; j < this._m; j++) {
        let s = i === j ? rho : 0.0;
        for (let p = 0; p < this._p; p++) s += this._w_mot[i][p] * this._w_mot[j][p];
        aMat[i][j] = s;
      }
      let r = 0.0;
      for (let p = 0; p < this._p; p++) r += this._w_mot[i][p] * gTarget[p];
      rhs[i] = r;
    }

    const uGoal = solveLinear(aMat, rhs);
    const cpgAmp =
      (1.0 - 0.85 * this._mot_conf) * 0.85 + (0.24 - 0.14 * this._policy_conf) * this._ne;
    const uOut = new Array(this._m).fill(0.0);
    for (let i = 0; i < this._m; i++) {
      const raw = this._mot_conf * uGoal[i] + cpgAmp * uCpg[i];
      uOut[i] = clamp(raw * this._power_ceiling, -1.0, 1.0);
    }
    return uOut;
  }
}
