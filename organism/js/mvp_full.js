/**
 * Exact 1-to-1 ES Module JavaScript port of organism/python/mvp_full.py.
 * General, embodiment-agnostic MVP-Full continual-learning organism
 * (Blocks 0A, 0B_IMM, 0B_SLEEP, 1_ACT, 1_SENS, THAL, 2, 3, 4, 5; B6 optional/unplugged).
 *
 * Cross-language numerical parity with Python canonical core is verified to < 1e-9
 * by tests/verify_parity.py.
 */

import { Mulberry32 } from './prng.js';
import { Block6Cortex } from './block6_cortex.js';
import { Block6AnalogCortex } from './block6_analog_cortex.js';
import { Block6StreamingAnalogCortex } from './block6_streaming_cortex.js';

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
  constructor(config, version = '1.0') {
    const resolvedVersion =
      typeof version === 'object' && version !== null && 'version' in version
        ? String(version.version)
        : String(version || '1.0');
    this.config = config;
    this.version = resolvedVersion;
    this._is_v41 =
      resolvedVersion === '4.1' ||
      resolvedVersion === '4.1-analog' ||
      resolvedVersion === '4.1-rls' ||
      resolvedVersion === '4.1-sym';
    this._use_nlms_b1 =
      resolvedVersion === '4.1' ||
      resolvedVersion === '4.1-analog' ||
      resolvedVersion === '4.1-sym';
    this._use_rc_actuation = this._is_v41;
    this._is_v40 =
      resolvedVersion === '4.0' ||
      resolvedVersion === '4.0-pcn' ||
      resolvedVersion === '4.0-kp' ||
      resolvedVersion === '4.0-eqprop' ||
      resolvedVersion === '4.0-analog';
    this._is_v32 = resolvedVersion === '3.2';
    this._is_v31 = resolvedVersion === '3.1' || resolvedVersion === '3.2' || this._is_v40 || this._is_v41;
    this._is_v30 = resolvedVersion === '3.0' || resolvedVersion === '3.1' || resolvedVersion === '3.2' || this._is_v40 || this._is_v41;
    this._is_v20 =
      resolvedVersion === '2.0' ||
      resolvedVersion === '3.0' ||
      resolvedVersion === '3.1' ||
      resolvedVersion === '3.2' ||
      this._is_v40 ||
      this._is_v41;
    this._is_v12 =
      resolvedVersion === '1.2' ||
      resolvedVersion === '2.0' ||
      resolvedVersion === '3.0' ||
      resolvedVersion === '3.1' ||
      resolvedVersion === '3.2' ||
      this._is_v40 ||
      this._is_v41;
    this._is_v11 =
      resolvedVersion === '1.1' ||
      resolvedVersion === '1.2' ||
      resolvedVersion === '2.0' ||
      resolvedVersion === '3.0' ||
      resolvedVersion === '3.1' ||
      resolvedVersion === '3.2' ||
      this._is_v40 ||
      this._is_v41;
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
    this._wake_arousal_timer = 0.0;
    this._sleep_cycles = 0;
    this._shy_events = 0;
    this._pruned_slots_total = 0;

    // BLOCK 1
    this._s_fast = new Array(this._k).fill(0.0);
    this._s_prev = new Array(this._k).fill(0.0);
    this._s_base = new Array(this._k).fill(0.0);
    this._ds = new Array(this._k).fill(0.0);
    this._s_initialized = false;

    this._s_mem_med = new Array(this._k).fill(0.0);
    this._s_mem_slow = new Array(this._k).fill(0.0);
    this._s_delta_mem = new Array(this._k).fill(0.0);

    this._pairs = [];
    if (this._is_v20) {
      for (let stride = 1; stride < this._k; stride++) {
        for (let i = 0; i < this._k - stride; i++) {
          if (this._pairs.length < 18) this._pairs.push([i, i + stride]);
        }
      }
    } else {
      for (let i = 0; i < this._k; i++) {
        for (let j = i + 1; j < this._k; j++) {
          if (this._pairs.length < 12) this._pairs.push([i, j]);
        }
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
    this._u_rc = new Array(this._m).fill(0.0);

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
    this._consume_refract = 0.0;

    // BLOCK 3
    this._da = 0.0;
    this._ne = 0.35;
    this._ach = 0.55;
    this._serotonin = 0.60;
    this._surprise_ema = 0.0;
    this._dv_ema = 0.0;
    this._dv_bar = 0.0;
    this._stagnation_time = 0.0;
    this._curve_s_gain = 1.0;
    this._curve_invu_center = 0.30;
    this._curve_u_floor = 0.12;
    this._curve_w_dip = 0.25;

    // THAL + BLOCK 4
    if (this._is_v20) {
      if (this._p === 1) {
        this._n_slots = 4;
      } else if (this._p === 2) {
        this._n_slots = 12;
      } else if (this._p === 3) {
        this._n_slots = 18;
      } else {
        this._n_slots = Math.min(38, 2 * this._p + 4 * Math.max(this._p - 1, 4));
      }
    } else if (this._is_v11 && this._p > 2) {
      this._n_slots = Math.min(32, 2 * this._p + 4 * Math.floor((this._p * (this._p - 1)) / 2));
    } else {
      this._n_slots = Math.max(12, 4 * this._p);
    }

    this._d_z =
      2 * this._k +
      this._pairs.length +
      this._p +
      1 +
      (this._is_v11 ? 3 : 0) +
      (this._is_v20 ? 3 * this._k + this._n_slots : 0);
    this._d_sparse = 48;
    this._top_k = 10;
    this._d_phi = this._d_z + this._d_sparse;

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

    // Pure sensory-level potential critic V(psi_val)
    this._val_pairs = [];
    if (this._is_v20) {
      for (let stride = 1; stride < this._k; stride++) {
        for (let i = 0; i < this._k - stride; i++) {
          if (this._val_pairs.length < 36) this._val_pairs.push([i, i + stride]);
        }
      }
    } else if (this._is_v11) {
      for (let i = 0; i < this._k; i++) {
        for (let j = i + 1; j < this._k; j++) {
          if (this._val_pairs.length < 24) this._val_pairs.push([i, j]);
        }
      }
    }
    this._d_val = this._k + this._val_pairs.length;
    this._psi_val_now = new Array(this._d_val).fill(0.0);
    this._psi_val_sel_prev = new Array(this._d_val).fill(0.0);
    this._w_val = new Array(this._d_val).fill(0.0);
    this._e_val = new Array(this._d_val).fill(0.0);

    this._slot_targets = this._initSlotPrototypes();
    this._slot_init_targets = this._slot_targets.map((g) => g.slice());
    this._wtm_target = this._slot_targets[0].slice();
    this._b_blend = this._slot_targets[0].slice();

    this._w_d1 = Array.from({ length: this._n_slots }, () => new Array(this._d_phi).fill(0.0));
    this._w_d2 = Array.from({ length: this._n_slots }, () => new Array(this._d_phi).fill(0.0));
    this._e_trace = Array.from({ length: this._n_slots }, () => new Array(this._d_phi).fill(0.0));
    this._slot_utility = new Array(this._n_slots).fill(0.15);
    this._slot_uses = new Array(this._n_slots).fill(0);
    this._slot_recent_use = new Array(this._n_slots).fill(1.0);
    this._slot_fatigue = new Array(this._n_slots).fill(0.0);

    // v2.0 Pillars 1-4 state
    this._d_ref = 2 * this._k + this._pairs.length;
    this._psi_ref_now = new Array(this._d_ref).fill(0.0);
    this._g_ref = this._is_v20
      ? Array.from({ length: this._n_slots }, () =>
          Array.from({ length: this._p }, () => new Array(this._d_ref).fill(0.0))
        )
      : [];
    this._e_ref_g = this._is_v20
      ? Array.from({ length: this._p }, () => new Array(this._d_ref).fill(0.0))
      : [];
    this._e_ref_b = new Array(this._p).fill(0.0);
    this._ou_xi = new Array(this._p).fill(0.0);
    this._ou_xi_acc = new Array(this._p).fill(0.0);
    this._ou_psi_acc = new Array(this._d_ref).fill(0.0);
    this._ou_acc_n = 0;
    this._last_ou_sigma = 0.08;
    this._mode_recency = new Array(this._n_slots).fill(0.0);
    this._mode_ior = new Array(this._n_slots).fill(0.0);
    this._prev_slot = 0;
    this._neg_streak = 0;
    this._event_cooldown = 0.0;
    this._ior_retries = 0;
    this._event_switches = 0;
    this._ltm_capacity = 192;
    this._b5_ltm = [];
    this._ltm_recall_hits = 0;
    this._last_ltm_bonus = 0.0;
    this._last_ltm_matched_eps = [];

    this._active_slot = 0;
    this._selection_accum = 0.0;
    this._selection_dt = 0.12;
    this._dwell_timer = 0.0;
    this._dwell_duration = 0.55;
    this._policy_conf = 0.0;
    this._plasticity_burn_step = 0.0;
    this._wake_plasticity_accum = 0.0;
    this._slot_switches = 0;
    this._last_noise_std = 0.0;
    this._last_q_margin = 0.0;
    this._last_noise_flipped = false;

    // BLOCK 5
    this._b5_capacity = 120;
    this._b5_buffer = [];
    this._b5_archive = [];
    this._swr_bursts = 0;
    this._last_swr_time = -999.0;

    // BLOCK 6 (Optional Removable Cortex — INV-06, active strictly in v3.0 / v3.1)
    this._b6 = null;
    this._b6_active = false;
    this._b6_accum = 0.0;
    this._b6_target = null;
    this._b6_prev_target = null;
    this._b6_ref_weights = [[0, 1.0]];
    this._b6_g_eff = [];
    this._b6_e_g = [];
    this._last_stored_gain = 0.0;
    if (this._is_v41) {
      const fbMode = resolvedVersion === '4.1-sym' ? 'symmetric' : 'kolen_pollack';
      this._b6 = new Block6StreamingAnalogCortex({
        numSensors: this._k,
        numProprio: this._p,
        nModes: this._n_slots,
        pairs: this._pairs,
        seed: config.seed,
        feedbackMode: fbMode,
        optimizerMode: 'local_homeo',
        relaxSteps: 8,
      });
      this._b6_g_eff = Array.from({ length: this._p }, () => new Array(this._d_ref).fill(0.0));
      this._b6_e_g = Array.from({ length: this._p }, () => new Array(this._d_ref).fill(0.0));
    } else if (this._is_v40) {
      const engine = resolvedVersion === '4.0-eqprop' ? 'eqprop' : 'pcn';
      const fbMode =
        resolvedVersion === '4.0-kp' || resolvedVersion === '4.0-analog' ? 'kolen_pollack' : 'symmetric';
      const optMode = resolvedVersion === '4.0-analog' ? 'local_homeo' : 'adam';
      this._b6 = new Block6AnalogCortex({
        numSensors: this._k,
        numProprio: this._p,
        nModes: this._n_slots,
        pairs: this._pairs,
        seed: config.seed,
        engine,
        feedbackMode: fbMode,
        optimizerMode: optMode,
        relaxSteps: engine === 'eqprop' ? 6 : 8,
      });
      this._b6_g_eff = Array.from({ length: this._p }, () => new Array(this._d_ref).fill(0.0));
      this._b6_e_g = Array.from({ length: this._p }, () => new Array(this._d_ref).fill(0.0));
    } else if (this._is_v30) {
      this._b6 = new Block6Cortex({
        numSensors: this._k,
        numProprio: this._p,
        nModes: this._n_slots,
        pairs: this._pairs,
        seed: config.seed,
        smoothAlliesthesia: this._is_v31,
        anticipationV32: this._is_v32,
      });
      this._b6_g_eff = Array.from({ length: this._p }, () => new Array(this._d_ref).fill(0.0));
      this._b6_e_g = Array.from({ length: this._p }, () => new Array(this._d_ref).fill(0.0));
    }
    this._plasticity_frozen = false;
  }

  setAnalogConfig(cfg = {}) {
    if (this._b6 !== null && typeof this._b6.setAnalogConfig === 'function') {
      this._b6.setAnalogConfig(cfg);
    }
  }

  setPlasticityFrozen(frozen) {
    const flag = Boolean(frozen);
    this._plasticity_frozen = flag;
    if (this._b6 !== null) {
      this._b6.plasticityFrozen = flag;
    }
  }

  _buildPsiVal() {
    const base = this._s_fast.map((s) => Math.tanh(2.4 * s));
    if (!this._is_v11) return base;
    const out = base.slice();
    for (let idx = 0; idx < this._val_pairs.length; idx++) {
      const [i, j] = this._val_pairs[idx];
      out.push(base[i] * base[j]);
    }
    return out;
  }

  _initSlotPrototypes() {
    if (this._is_v20) {
      const targetsV2 = [];
      for (let d = 0; d < this._p; d++) {
        const pos = new Array(this._p).fill(0.0);
        const neg = new Array(this._p).fill(0.0);
        pos[d] = 0.80;
        neg[d] = -0.80;
        targetsV2.push(pos, neg);
      }
      if (this._p === 1) {
        while (targetsV2.length < this._n_slots) {
          targetsV2.push([targetsV2.length % 2 === 0 ? 0.35 : -0.35]);
        }
        return targetsV2.slice(0, this._n_slots);
      }
      if (this._p === 2) {
        const extraAngles = [
          Math.PI / 6.0,
          Math.PI / 3.0,
          (2.0 * Math.PI) / 3.0,
          (5.0 * Math.PI) / 6.0,
          -Math.PI / 6.0,
          -Math.PI / 3.0,
          (-2.0 * Math.PI) / 3.0,
          (-5.0 * Math.PI) / 6.0,
        ];
        for (const ang of extraAngles) {
          if (targetsV2.length >= this._n_slots) break;
          targetsV2.push([0.80 * Math.cos(ang), 0.80 * Math.sin(ang)]);
        }
        return targetsV2.slice(0, this._n_slots);
      }
      const s2 = 0.58;
      const pairList = [];
      for (let stride = 1; stride < this._p; stride++) {
        for (let i = 0; i < this._p - stride; i++) {
          pairList.push([i, i + stride]);
        }
      }
      const quads = [
        [1.0, 1.0],
        [-1.0, -1.0],
        [1.0, -1.0],
        [-1.0, 1.0],
      ];
      for (const [i, j] of pairList) {
        if (targetsV2.length >= this._n_slots) break;
        for (const [si, sj] of quads) {
          if (targetsV2.length >= this._n_slots) break;
          const vec = new Array(this._p).fill(0.0);
          vec[i] = si * s2;
          vec[j] = sj * s2;
          targetsV2.push(vec);
        }
      }
      return targetsV2.slice(0, this._n_slots);
    }

    // Embodiment-agnostic balanced motor chord bank in R^P:
    // 2*P cardinal axes (+0.85/-0.85) plus balanced diagonal/antipodal chords.
    const targets = [];
    for (let d = 0; d < this._p; d++) {
      const pos = new Array(this._p).fill(0.0);
      const neg = new Array(this._p).fill(0.0);
      pos[d] = 0.85;
      neg[d] = -0.85;
      targets.push(pos, neg);
    }
    if (this._is_v11 && this._p > 2) {
      const s2 = 0.85 / Math.sqrt(2.0);
      for (let i = 0; i < this._p; i++) {
        for (let j = i + 1; j < this._p; j++) {
          for (const si of [1.0, -1.0]) {
            for (const sj of [1.0, -1.0]) {
              if (targets.length >= this._n_slots) break;
              const vec = new Array(this._p).fill(0.0);
              vec[i] = si * s2;
              vec[j] = sj * s2;
              targets.push(vec);
            }
          }
        }
      }
      return targets.slice(0, this._n_slots);
    }
    if (this._p === 2) {
      // Even angular coverage on the 2D unit circle (8 extra angles -> 12 total @ 30 deg!)
      const extraAngles = [
        Math.PI / 6,
        Math.PI / 3,
        (2 * Math.PI) / 3,
        (5 * Math.PI) / 6,
        (-Math.PI) / 6,
        (-Math.PI) / 3,
        (-2 * Math.PI) / 3,
        (-5 * Math.PI) / 6,
      ];
      for (const ang of extraAngles) {
        if (targets.length >= this._n_slots) break;
        const v0 = clamp(0.85 * Math.cos(ang) + this._rng.uniform(-0.03, 0.03), -0.95, 0.95);
        const v1 = clamp(0.85 * Math.sin(ang) + this._rng.uniform(-0.03, 0.03), -0.95, 0.95);
        targets.push([v0, v1]);
      }
    }
    const primes = [2, 3, 5, 7, 11, 13, 17, 19];
    let idx = 1;
    while (targets.length < this._n_slots) {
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
        vec.push(2.0 * r - 1.0);
      }
      let norm2 = 0.0;
      for (let d = 0; d < this._p; d++) norm2 += vec[d] * vec[d];
      const norm = Math.sqrt(Math.max(norm2, 1e-6));
      vec = vec.map((v) => clamp((0.85 * v) / norm, -0.95, 0.95));
      targets.push(vec);
      if (targets.length < this._n_slots) {
        targets.push(vec.map((v) => -v));
      }
      idx += 1;
    }
    return targets.slice(0, this._n_slots);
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
      // Passive thalamic sensory monitoring during sleep (hungry wake-on-salience)
      if (!this._s_initialized) {
        this._s_fast = sensors.slice();
        this._s_base = sensors.slice();
        if (this._is_v20) {
          this._s_mem_med = sensors.slice();
          this._s_mem_slow = sensors.slice();
        }
        this._s_initialized = true;
      } else {
        const aFast = 1.0 - Math.exp(-dt / 0.07);
        for (let k = 0; k < this._k; k++) {
          this._s_fast[k] += (sensors[k] - this._s_fast[k]) * aFast;
        }
        if (this._is_v20) {
          const aMed = 1.0 - Math.exp(-dt / 2.0);
          const aSlow = 1.0 - Math.exp(-dt / 10.0);
          for (let k = 0; k < this._k; k++) {
            this._s_mem_med[k] += (this._s_fast[k] - this._s_mem_med[k]) * aMed;
            this._s_mem_slow[k] += (this._s_fast[k] - this._s_mem_slow[k]) * aSlow;
          }
        }
      }
      this._psi_val_now = this._buildPsiVal();
      this._v_now = this._predictValue(this._psi_val_now);
      if ((this._v_now > 0.10 && this._e_fast < 0.72) || pain > 0.10) {
        this._sleep_state = 'WAKE';
        this._sleep_timer = 0.0;
        this._wake_arousal_timer = 15.0;
        this._v_sel_prev = this._v_now;
      } else {
        this._u_prev = new Array(this._m).fill(0.0);
        this._u_ema = this._u_ema.map((v) => v * 0.9);
        this._s_prev = sensors.slice();
        return { actuators: new Array(this._m).fill(0.0) };
      }
    }

    this._stepB1SensorimotorUpdate(dt, sensors, proprio, pain);

    this._pain_ema += (pain - this._pain_ema) * Math.min(1.0, dt / 0.25);
    if (this._is_v20) {
      const recDec = Math.exp(-dt / 3.5);
      for (let j = 0; j < this._n_slots; j++) this._mode_recency[j] *= recDec;
      this._mode_recency[this._active_slot] +=
        (1.0 - Math.exp(-dt / 1.0)) * (1.0 - this._mode_recency[this._active_slot]);
      const iorDec = Math.exp(-dt / 1.8);
      for (let j = 0; j < this._n_slots; j++) this._mode_ior[j] *= iorDec;
      if (this._event_cooldown > 0.0) {
        this._event_cooldown = Math.max(0.0, this._event_cooldown - dt);
      }
      this._psi_ref_now = this._buildReflexFeatures(proprio);
    }

    if (this._is_v30 && this._b6_active) {
      // Skip redundant B4 feature expansion when continuous Block 6 is leading
    } else if (this._is_v30) {
      if (this._selection_accum + dt >= this._selection_dt || this._tick === 1) {
        const zT = this._buildThalamicState(proprio);
        this._phi_prev = this._phi_now;
        this._phi_now = this._buildB4Features(zT);
      }
    } else {
      const zT = this._buildThalamicState(proprio);
      this._phi_prev = this._phi_now;
      this._phi_now = this._buildB4Features(zT);
    }
    this._psi_val_now = this._buildPsiVal();
    this._v_prev = this._v_now;
    this._v_now = this._predictValue(this._psi_val_now);

    const hardBoundary = this._stepB2Homeostasis(dt, neuropodCredit, pain);
    this._stepB3Neuromodulators(dt, pain);

    if (this._b6 !== null) {
      this._b6.accumulateTick(
        dt,
        neuropodCredit,
        this._last_stored_gain,
        Math.max(0.0, this._drive_prev - this._drive_now),
        pain
      );
      this._b6_accum += dt;
      if (!this._b6_active) {
        this._stepB4B5LearningAndSelection(dt, proprio, neuropodCredit, pain, hardBoundary);
        this._stepV20B1ContinuousReflex(dt);
      }
      if (this._b6_accum >= 0.18 || neuropodCredit > 0.02) {
        this._b6_accum = 0.0;
        const execSp =
          this._is_v31 && this._b6_active && this._b6_target !== null
            ? this._b6_target
            : this._wtm_target;
        const [gCtx, isActive] = this._b6.stepControl({
          nowTime: this._time,
          sFast: this._s_fast,
          sMemMed: this._s_mem_med,
          sMemSlow: this._s_mem_slow,
          sDeltaMem: this._s_delta_mem,
          proprio,
          eFast: this._e_fast,
          eSlow: this._e_slow,
          hStar: this._h_star,
          executedSetpoint: execSp,
          serotonin: this._serotonin,
        });
        if (
          !this._plasticity_frozen &&
          this._is_v31 &&
          this._b6_active &&
          Math.abs(this._b6.lastTdError) > 0.015
        ) {
          this._updateB6SpinalReflexWeights(this._b6.lastTdError, 0.030);
        }
        this._b6_active = isActive;
        if (isActive && gCtx !== null) {
          this._b6_target = gCtx;
          if (this._is_v31) {
            this._refreshB6SpinalReflexBlend(gCtx);
          } else {
            this._wtm_target = gCtx.slice();
          }
          this._policy_conf = Math.min(
            0.95,
            Math.max(this._policy_conf, this._b6.totalUpdates / 300.0)
          );
          this._v_now = Math.max(this._v_now, clamp(0.15 * this._b6.lastVEst, 0.0, 1.0));
          if (!this._plasticity_frozen && neuropodCredit > 0.02) {
            const vErr = clamp(neuropodCredit - this._predictValue(this._psi_val_now), -0.5, 1.5);
            for (let k = 0; k < this._d_val; k++) {
              this._w_val[k] += 0.08 * vErr * this._psi_val_now[k];
            }
          }
          if (!this._plasticity_frozen) {
            this._plasticity_burn_step += 0.008;
          }
        }
      }
      if (this._b6_active && this._b6_target !== null) {
        if (this._is_v31) {
          this._stepB6SpinalReflex60hz(dt, pain);
        } else {
          this._wtm_target = this._b6_target.slice();
        }
        this._v_now = Math.max(this._v_now, clamp(0.15 * this._b6.lastVEst, 0.0, 1.0));
      }
    } else {
      this._stepB4B5LearningAndSelection(dt, proprio, neuropodCredit, pain, hardBoundary);
      if (this._is_v20) {
        this._stepV20B1ContinuousReflex(dt);
      }
    }
    const uOut = this._synthesizeActuation(dt);

    this._wake_plasticity_accum += this._plasticity_burn_step;
    this._u_prev = uOut.slice();
    const emaA = Math.min(1.0, dt / 0.18);
    for (let i = 0; i < this._m; i++) {
      this._u_ema[i] += (uOut[i] - this._u_ema[i]) * emaA;
    }

    return { actuators: uOut };
  }

  inspect() {
    let activeLtm = 0;
    let meanW1 = 0.0;
    let meanW2 = 0.0;
    let maxDrift = 0.0;
    let meanGNorm = 0.0;
    let activeGNorm = 0.0;
    for (let j = 0; j < this._n_slots; j++) {
      if (this._slot_utility[j] > 0.30) activeLtm += 1;
      let w1Sq = 0.0;
      let w2Sq = 0.0;
      for (let d = 0; d < this._d_phi; d++) {
        w1Sq += this._w_d1[j][d] * this._w_d1[j][d];
        w2Sq += this._w_d2[j][d] * this._w_d2[j][d];
      }
      meanW1 += Math.sqrt(w1Sq);
      meanW2 += Math.sqrt(w2Sq);
      let drSq = 0.0;
      for (let p = 0; p < this._p; p++) {
        const df = this._slot_targets[j][p] - this._slot_init_targets[j][p];
        drSq += df * df;
      }
      const dr = Math.sqrt(drSq);
      if (dr > maxDrift) maxDrift = dr;
      if (this._is_v20) {
        let gsq = 0.0;
        const gm = this._g_ref[j];
        for (let p = 0; p < this._p; p++) {
          for (let d = 0; d < this._d_ref; d++) gsq += gm[p][d] * gm[p][d];
        }
        const gn = Math.sqrt(gsq);
        meanGNorm += gn;
        if (j === this._active_slot) activeGNorm = gn;
      }
    }
    meanW1 /= this._n_slots;
    meanW2 /= this._n_slots;
    if (this._is_v20) meanGNorm /= this._n_slots;
    return {
      version: this.version,
      plasticity_frozen: this._plasticity_frozen,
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
        mean_g_norm: meanGNorm,
        active_g_norm: activeGNorm,
        ou_sigma: this._last_ou_sigma,
        actuation_solver: this._use_rc_actuation ? 'analog_rc_loop' : 'tikhonov_solve',
        forward_model_rule: this._use_nlms_b1 ? 'local_nlms' : 'rls_cov',
        hil_io: {
          in_analog: this._k + this._p + 4,
          out_analog: this._m,
          rate_hz: Math.round(1.0 / Math.max(1e-4, this.config.dt)),
        },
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
        active_target: this._wtm_target.slice(),
        active_ltm_slots: activeLtm,
        policy_conf: this._policy_conf,
        slot_targets: this._slot_targets.map((g) => g.slice()),
        slot_utility: this._slot_utility.slice(),
        slot_uses: this._slot_uses.slice(),
        mean_w1_norm: meanW1,
        mean_w2_norm: meanW2,
        max_slot_drift: maxDrift,
        slot_switches: this._slot_switches,
        last_noise_std: this._last_noise_std,
        last_q_margin: this._last_q_margin,
        last_noise_flipped: this._last_noise_flipped,
        latch_dwell: this._dwell_duration,
        ior_retries: this._ior_retries,
        event_switches: this._event_switches,
      },
      b5: {
        buffer_len: this._b5_buffer.length,
        archive_len: this._b5_archive.length,
        swr_bursts: this._swr_bursts,
        ltm_len: this._b5_ltm.length,
        ltm_recall_hits: this._ltm_recall_hits,
        last_ltm_bonus: this._last_ltm_bonus,
      },
      ...(this._b6 !== null ? { b6: this._b6.inspect() } : {}),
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
    // Thyroid T3 fasting metabolic downregulation slows waking burn when E_f is low
    const thyroidScale = 0.50 + 0.50 * this._e_fast;
    const burn = this._sleep_state === 'WAKE'
      ? (0.0018 + 0.0028 * meanU2) * thyroidScale * dt
      : 0.0004 * dt;

    this._e_fast = clamp(this._e_fast - burn, 0.0, 1.0);

    let neuropodCredit = 0.0;
    this._last_stored_gain = 0.0;
    if (absorbed > 0.0) {
      this._total_absorbed += absorbed;
      this._neuropod_events += 1;
      neuropodCredit = absorbed;
      this._consume_refract = 0.42;
      const roomFast = 1.0 - this._e_fast;
      const toFast = Math.min(roomFast, absorbed);
      this._e_fast += toFast;
      const overflow = absorbed - toFast;
      let storedSlow = 0.0;
      if (overflow > 0.0) {
        const prevSlow = this._e_slow;
        this._e_slow = clamp(this._e_slow + 0.25 * overflow, 0.0, 1.0);
        storedSlow = this._e_slow - prevSlow;
      }
      this._last_stored_gain = toFast + storedSlow;
    }

    // 6x slow adipose vault capacity (E_s buffers multi-day droughts into blood glucose E_f)
    if (this._e_fast < 0.52 && this._e_slow > 0.02) {
      const transfer = Math.min(0.014 * dt, this._e_slow * 0.90 * dt, 0.52 - this._e_fast);
      this._e_slow = clamp(this._e_slow - transfer / 6.0, 0.0, 1.0);
      this._e_fast += transfer;
    } else if (this._e_fast > 0.78 && this._e_slow < 0.98) {
      const store = Math.min(0.012 * dt, this._e_fast - 0.78, (0.98 - this._e_slow) * 4.0);
      this._e_fast -= store;
      this._e_slow = clamp(this._e_slow + store / 4.0, 0.0, 1.0);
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

    let meanS = 0.0;
    for (let k = 0; k < this._k; k++) meanS += Math.abs(this._s_fast[k]);
    meanS /= this._k;
    const barrenQuiet = this._neuropod_events > 0 && this._v_now < 0.05 && meanS < 0.025;

    const combinedEnergy = this._e_fast + 0.45 * this._e_slow;
    let baseCeil = 0.46 + 0.54 * clamp(combinedEnergy / 0.85, 0.0, 1.0);
    if (barrenQuiet) {
      // Fasting conservation patrol during barren sensory voids (saves ~4x motor energy)
      baseCeil = Math.min(baseCeil, 0.36 + 0.28 * this._e_fast);
    } else if (this._v_now > 0.07) {
      // Sympathetic adrenaline surge unlocks full foraging sprint the instant rewarding cue appears
      baseCeil = Math.max(baseCeil, 0.88);
    }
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

    if (this._wake_arousal_timer > 0.0) {
      this._wake_arousal_timer = Math.max(0.0, this._wake_arousal_timer - dt);
    }

    if (this._sleep_state === 'WAKE') {
      const wakeAccrual =
        (0.0052 + 0.012 * this._sickness) * dt + 0.020 * this._plasticity_burn_step;
      this._process_s = clamp(this._process_s + wakeAccrual, 0.0, 1.0);

      const sleepPressure = this._process_s + 0.24 * this._process_c;
      const activeHungryCue = this._v_now > 0.10 && this._e_fast < 0.72;
      if (
        sleepPressure >= 0.95 &&
        this._e_fast > 0.06 &&
        this._pain_ema < 0.15 &&
        !activeHungryCue &&
        this._wake_arousal_timer <= 0.0
      ) {
        this._sleep_state = 'NREM';
        this._sleep_timer = 0.0;
        this._sleep_cycles += 1;
        this._runNremMaintenance();
      }
    } else if (this._sleep_state === 'NREM') {
      this._sleep_timer += dt;
      this._process_s = clamp(this._process_s - 0.15 * dt, 0.04, 1.0);
      if (this._sleep_timer >= 5.0 || this._e_fast < 0.04) {
        this._sleep_state = 'REM';
        this._sleep_timer = 0.0;
        this._runRemRecombination();
      }
    } else {
      this._sleep_timer += dt;
      this._process_s = clamp(this._process_s - 0.05 * dt, 0.04, 1.0);
      if (this._sleep_timer >= 2.0 || this._e_fast < 0.04) {
        this._sleep_state = 'WAKE';
        this._sleep_timer = 0.0;
      }
    }
  }

  _runNremMaintenance() {
    if (this._plasticity_frozen) {
      if (this._b6 !== null) this._b6.onNremSleep();
      return;
    }
    if (this._b6 !== null) {
      this._b6.onNremSleep();
    }
    for (const ep of this._b5_archive) {
      for (const [phi, psiV, slotIdx, weight] of ep) {
        const vEst = this._predictValue(psiV);
        const vErr = clamp(weight - vEst, -0.5, 1.2);
        if (vErr > 0.0) {
          for (let k = 0; k < this._d_val; k++) this._w_val[k] += 0.04 * vErr * psiV[k];
        }
        const lr = 0.035 * Math.max(0.0, vErr);
        if (lr > 0.0) {
          for (let d = 0; d < this._d_phi; d++) {
            if (phi[d] !== 0.0) this._w_d1[slotIdx][d] += lr * phi[d];
          }
        }
        this._slot_utility[slotIdx] = Math.min(1.5, this._slot_utility[slotIdx] + 0.04 * weight);
      }
    }

    if (this._is_v20 && this._b5_ltm.length > 0) {
      const nLtm = this._b5_ltm.length;
      const stepK = Math.max(1, Math.floor(nLtm / 12));
      let replayed = 0;
      for (let idx = 0; idx < nLtm; idx += stepK) {
        if (replayed >= 12) break;
        const ep = this._b5_ltm[idx];
        const phiE = ep.phi;
        const psiE = ep.psi_val;
        const modeE = ep.mode;
        const wE = ep.val_gain;
        const vEst = this._predictValue(psiE);
        const vErr = clamp(wE - vEst, -0.4, 1.0);
        if (vErr > 0.0) {
          for (let k = 0; k < this._d_val; k++) this._w_val[k] += 0.025 * vErr * psiE[k];
          const lrL = 0.032 * vErr;
          for (let d = 0; d < this._d_phi; d++) {
            if (phiE[d] !== 0.0) this._w_d1[modeE][d] += lrL * phiE[d];
          }
        }
        this._slot_utility[modeE] = Math.min(1.5, this._slot_utility[modeE] + 0.02 * wE);
        replayed += 1;
      }
    }

    // Activity-dependent SHY: downscale proportional to waking plasticity accrued since last sleep
    // (quiet barren fasting days preserve consolidated survival skills across multi-day droughts!)
    const shyFrac = clamp(this._wake_plasticity_accum / 12.0, 0.0, 1.0);
    this._wake_plasticity_accum = 0.0;
    if (this._is_v12) {
      const shyD1 = 1.0 - 0.025 * shyFrac;
      const shyD2 = 1.0 - 0.085 * shyFrac;
      const utilDecay = 1.0 - 0.10 * shyFrac;
      for (let k = 0; k < this._d_val; k++) this._w_val[k] *= shyD1;
      for (let j = 0; j < this._n_slots; j++) {
        for (let d = 0; d < this._d_phi; d++) {
          this._w_d1[j][d] *= shyD1;
          this._w_d2[j][d] *= shyD2;
        }
        this._slot_utility[j] *= utilDecay;
        this._slot_recent_use[j] *= 0.84;
      }
      if (this._is_v20) {
        const shyG = 1.0 - 0.012 * shyFrac;
        for (let j = 0; j < this._n_slots; j++) {
          const gm = this._g_ref[j];
          for (let p = 0; p < this._p; p++) {
            for (let d = 0; d < this._d_ref; d++) {
              gm[p][d] *= shyG;
            }
          }
        }
      }
    } else {
      const shyAlpha = 1.0 - 0.035 * shyFrac;
      const utilDecay = 1.0 - 0.08 * shyFrac;

      for (let k = 0; k < this._d_val; k++) this._w_val[k] *= shyAlpha;
      for (let j = 0; j < this._n_slots; j++) {
        for (let d = 0; d < this._d_phi; d++) {
          this._w_d1[j][d] *= shyAlpha;
          this._w_d2[j][d] *= shyAlpha;
        }
        this._slot_utility[j] *= utilDecay;
      }
    }
    this._shy_events += 1;

    let weakest = -1;
    if (this._is_v12) {
      const anchorEnd = Math.min(this._n_slots, 2 * this._p);
      let weakVal = 0.22;
      for (let j = anchorEnd; j < this._n_slots; j++) {
        if (this._slot_utility[j] < weakVal && this._slot_recent_use[j] < 0.12) {
          weakVal = this._slot_utility[j];
          weakest = j;
        }
      }
      if (weakest >= 0) {
        this._w_d1[weakest] = new Array(this._d_phi).fill(0.0);
        this._w_d2[weakest] = new Array(this._d_phi).fill(0.0);
        this._e_trace[weakest] = new Array(this._d_phi).fill(0.0);
        if (this._is_v20) {
          this._g_ref[weakest] = Array.from({ length: this._p }, () =>
            new Array(this._d_ref).fill(0.0)
          );
        }
        let bestVec = new Array(this._p).fill(0.0);
        let bestMinD = -1.0;
        for (let cIdx = 0; cIdx < 12; cIdx++) {
          let cand = [];
          for (let p = 0; p < this._p; p++) cand.push(this._rng.uniform(-0.92, 0.92));
          let norm2 = 0.0;
          for (let p = 0; p < this._p; p++) norm2 += cand[p] * cand[p];
          const norm = Math.sqrt(norm2);
          if (norm < 0.65) {
            const sc = 0.72 / Math.max(norm, 1e-4);
            cand = cand.map((v) => clamp(v * sc, -0.95, 0.95));
          }
          let minD = 1e9;
          for (let k = 0; k < this._n_slots; k++) {
            if (k === weakest) continue;
            let d2 = 0.0;
            const gk = this._slot_targets[k];
            for (let p = 0; p < this._p; p++) {
              const df = cand[p] - gk[p];
              d2 += df * df;
            }
            const dk = Math.sqrt(d2);
            if (dk < minD) minD = dk;
          }
          if (minD > bestMinD) {
            bestMinD = minD;
            bestVec = cand;
          }
        }
        this._slot_targets[weakest] = bestVec;
        this._slot_init_targets[weakest] = bestVec.slice();
        this._slot_utility[weakest] = 0.25;
        this._slot_recent_use[weakest] = 0.60;
        this._slot_uses[weakest] = 0;
        this._pruned_slots_total += 1;
      }
    } else {
      let weakVal = 0.13;
      for (let j = 0; j < this._n_slots; j++) {
        if (this._slot_utility[j] < weakVal && this._slot_uses[j] < 20) {
          weakVal = this._slot_utility[j];
          weakest = j;
        }
      }
      if (weakest >= 0) {
        this._w_d1[weakest] = new Array(this._d_phi).fill(0.0);
        this._w_d2[weakest] = new Array(this._d_phi).fill(0.0);
        this._e_trace[weakest] = new Array(this._d_phi).fill(0.0);
        let vec = [];
        for (let p = 0; p < this._p; p++) vec.push(this._rng.uniform(-0.92, 0.92));
        let norm2 = 0.0;
        for (let p = 0; p < this._p; p++) norm2 += vec[p] * vec[p];
        const norm = Math.sqrt(norm2);
        if (norm < 0.65) {
          const sc = 0.72 / Math.max(norm, 1e-4);
          vec = vec.map((v) => clamp(v * sc, -0.95, 0.95));
        }
        this._slot_targets[weakest] = vec;
        this._slot_utility[weakest] = 0.16;
        this._slot_uses[weakest] = 0;
        this._pruned_slots_total += 1;
      }
    }
  }

  _runRemRecombination() {
    this._ne = 0.0;
    this._ach = 0.85;
    if (this._plasticity_frozen) return;
    const order = [];
    for (let j = 0; j < this._n_slots; j++) order.push(j);
    order.sort((a, b) => this._slot_utility[b] - this._slot_utility[a]);
    if (order.length >= 3 && this._slot_utility[order[0]] > 0.28) {
      const a = order[0];
      const b = order[1];
      if (this._is_v12) {
        const anchorEnd = Math.min(this._n_slots, 2 * this._p);
        let weak = -1;
        for (let idx = order.length - 1; idx >= 0; idx--) {
          if (order[idx] >= anchorEnd) {
            weak = order[idx];
            break;
          }
        }
        if (weak >= 0 && this._slot_utility[weak] < 0.18) {
          let vec = [];
          for (let p = 0; p < this._p; p++) {
            const mid = 0.5 * (this._slot_targets[a][p] + this._slot_targets[b][p]);
            const jitter = this._rng.uniform(-0.18, 0.18);
            vec.push(clamp(mid + jitter, -0.95, 0.95));
          }
          let norm2 = 0.0;
          for (let p = 0; p < this._p; p++) norm2 += vec[p] * vec[p];
          const norm = Math.sqrt(norm2);
          if (norm < 0.65) {
            const sc = 0.72 / Math.max(norm, 1e-4);
            vec = vec.map((v) => clamp(v * sc, -0.95, 0.95));
          }
          const dSep = this._p > 2 ? 0.40 : 0.28;
          let minD = 1e9;
          for (let k = 0; k < this._n_slots; k++) {
            if (k === weak) continue;
            let d2 = 0.0;
            const gk = this._slot_targets[k];
            for (let p = 0; p < this._p; p++) {
              const df = vec[p] - gk[p];
              d2 += df * df;
            }
            const dk = Math.sqrt(d2);
            if (dk < minD) minD = dk;
          }
          if (minD >= dSep) {
            this._slot_targets[weak] = vec;
            this._slot_init_targets[weak] = vec.slice();
            if (this._is_v20) {
              const ga = this._g_ref[a];
              const gb = this._g_ref[b];
              this._g_ref[weak] = Array.from({ length: this._p }, (_, p) =>
                Array.from({ length: this._d_ref }, (__, d) => 0.45 * (ga[p][d] + gb[p][d]))
              );
            }
            this._slot_utility[weak] = 0.22;
            this._slot_recent_use[weak] = 0.60;
          }
        }
      } else {
        const weak = order[order.length - 1];
        if (this._slot_utility[weak] < 0.16) {
          let vec = [];
          for (let p = 0; p < this._p; p++) {
            const mid = 0.5 * (this._slot_targets[a][p] + this._slot_targets[b][p]);
            const jitter = this._rng.uniform(-0.18, 0.18);
            vec.push(clamp(mid + jitter, -0.95, 0.95));
          }
          let norm2 = 0.0;
          for (let p = 0; p < this._p; p++) norm2 += vec[p] * vec[p];
          const norm = Math.sqrt(norm2);
          if (norm < 0.65) {
            const sc = 0.72 / Math.max(norm, 1e-4);
            vec = vec.map((v) => clamp(v * sc, -0.95, 0.95));
          }
          this._slot_targets[weak] = vec;
          this._slot_utility[weak] = 0.18;
        }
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

  _nlmsUpdate(wMat, xIn, yObs, lr, eps = 0.25) {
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

    let xPow = eps;
    for (let i = 0; i < m; i++) xPow += xIn[i] * xIn[i];
    const step = lr / xPow;
    for (let i = 0; i < m; i++) {
      const gx = step * xIn[i];
      for (let o = 0; o < outDim; o++) {
        wMat[i][o] = clamp(wMat[i][o] + gx * err[o], -4.0, 4.0);
      }
    }
    return Math.sqrt(errSq / outDim);
  }

  _stepB1SensorimotorUpdate(dt, sensors, proprio, pain = 0.0) {
    if (!this._s_initialized) {
      this._s_fast = sensors.slice();
      this._s_prev = sensors.slice();
      this._s_base = sensors.slice();
      if (this._is_v20) {
        this._s_mem_med = sensors.slice();
        this._s_mem_slow = sensors.slice();
        this._s_delta_mem = new Array(this._k).fill(0.0);
      }
      this._s_initialized = true;
    }

    const aFast = 1.0 - Math.exp(-dt / 0.07);
    const aBase = 1.0 - Math.exp(-dt / 2.20);
    const aMed = this._is_v20 ? 1.0 - Math.exp(-dt / 2.0) : 0.0;
    const aSlow = this._is_v20 ? 1.0 - Math.exp(-dt / 10.0) : 0.0;
    const deltaS = new Array(this._k).fill(0.0);
    for (let k = 0; k < this._k; k++) {
      const prev = this._s_fast[k];
      this._s_fast[k] = prev + (sensors[k] - prev) * aFast;
      this._s_base[k] += (this._s_fast[k] - this._s_base[k]) * aBase;
      this._ds[k] = Math.tanh(8.0 * (this._s_fast[k] - this._s_base[k]));
      deltaS[k] = clamp((this._s_fast[k] - prev) / Math.max(dt, 1e-3), -3.0, 3.0);
      if (this._is_v20) {
        this._s_mem_med[k] += (this._s_fast[k] - this._s_mem_med[k]) * aMed;
        this._s_mem_slow[k] += (this._s_fast[k] - this._s_mem_slow[k]) * aSlow;
        this._s_delta_mem[k] = Math.tanh(4.0 * (this._s_fast[k] - this._s_mem_med[k]));
      }
    }
    this._s_prev = sensors.slice();

    let uNorm2 = 0.0;
    for (let i = 0; i < this._m; i++) uNorm2 += this._u_prev[i] * this._u_prev[i];
    const recoilBlock = this._is_v11 && this._recoil_timer > 0.0;
    if (uNorm2 > 1e-4 && pain < 0.05 && !recoilBlock) {
      if (this._plasticity_frozen) {
        let errM = 0.0;
        for (let o = 0; o < this._p; o++) {
          let pred = 0.0;
          for (let i = 0; i < this._m; i++) pred += this._w_mot[i][o] * this._u_prev[i];
          const e = proprio[o] - pred;
          errM += e * e;
        }
        this._e_m = Math.sqrt(errM / this._p);
        let errS = 0.0;
        for (let o = 0; o < this._k; o++) {
          let pred = 0.0;
          for (let i = 0; i < this._m; i++) pred += this._w_sens[i][o] * this._u_prev[i];
          const e = deltaS[o] - pred;
          errS += e * e;
        }
        this._e_s = Math.sqrt(errS / this._k);
      } else if (this._use_nlms_b1) {
        let errSq = 0.0;
        for (let o = 0; o < this._p; o++) {
          let pred = 0.0;
          for (let i = 0; i < this._m; i++) pred += this._w_mot[i][o] * this._u_prev[i];
          const e = proprio[o] - pred;
          errSq += e * e;
        }
        const eMPre = Math.sqrt(errSq / this._p);
        const sustainedErr = eMPre >= 0.40 && this._e_m >= 0.36;
        const lrMot = this._mot_conf <= 0.95 ? 0.028 : (sustainedErr ? 0.018 : 0.002);
        this._e_m = this._nlmsUpdate(this._w_mot, this._u_prev, proprio, lrMot);
        this._e_s = this._nlmsUpdate(this._w_sens, this._u_prev, deltaS, 0.025);
      } else if (this._is_v11 && this._mot_conf > 0.95) {
        const savedW = this._w_mot.map((row) => row.slice());
        const savedP = this._p_mot.map((row) => row.slice());
        this._e_m = this._rlsUpdate(this._w_mot, this._p_mot, this._u_prev, proprio, 0.988);
        if (this._e_m < 0.22) {
          for (let i = 0; i < this._m; i++) {
            for (let j = 0; j < this._p; j++) {
              this._w_mot[i][j] = 0.98 * savedW[i][j] + 0.02 * this._w_mot[i][j];
            }
            for (let j = 0; j < this._m; j++) {
              this._p_mot[i][j] = 0.98 * savedP[i][j] + 0.02 * this._p_mot[i][j];
            }
          }
        }
        this._e_s = this._rlsUpdate(this._w_sens, this._p_sens, this._u_prev, deltaS, 0.992);
      } else {
        this._e_m = this._rlsUpdate(this._w_mot, this._p_mot, this._u_prev, proprio, 0.988);
        this._e_s = this._rlsUpdate(this._w_sens, this._p_sens, this._u_prev, deltaS, 0.992);
      }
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

  _buildReflexFeatures(proprio) {
    const psi = [];
    for (let k = 0; k < this._k; k++) {
      psi.push(this._ds[k]);
    }
    for (const [i, j] of this._pairs) {
      const ai = Math.abs(this._s_fast[i]);
      const aj = Math.abs(this._s_fast[j]);
      const denom = ai + aj + 0.012;
      const contrast = Math.tanh((18.0 * (this._s_fast[i] - this._s_fast[j])) / denom);
      const gateD = ai + aj + 0.02;
      const coact = (4.0 * ai * aj) / (gateD * gateD);
      psi.push(contrast * coact);
    }
    for (let k = 0; k < this._k; k++) {
      psi.push(this._s_delta_mem[k]);
    }
    let n2 = 0.0;
    for (let idx = 0; idx < psi.length; idx++) n2 += psi[idx] * psi[idx];
    if (n2 > 4.0) {
      const sc = 2.0 / Math.sqrt(n2);
      for (let idx = 0; idx < psi.length; idx++) psi[idx] *= sc;
    }
    return psi;
  }

  _evalV20ModeBase(modeIdx, psiRef, bOverride = null) {
    const bm = bOverride !== null ? bOverride : this._slot_targets[modeIdx];
    const gm = this._g_ref[modeIdx];
    const out = new Array(this._p).fill(0.0);
    for (let p = 0; p < this._p; p++) {
      let refRaw = 0.0;
      const rowM = gm[p];
      for (let d = 0; d < this._d_ref; d++) refRaw += rowM[d] * psiRef[d];
      out[p] = 0.95 * Math.tanh(1.25 * bm[p] + 0.65 * Math.tanh(refRaw));
    }
    return out;
  }

  _capGRef(modeIdx) {
    const gm = this._g_ref[modeIdx];
    let sq = 0.0;
    for (let p = 0; p < this._p; p++) {
      const row = gm[p];
      for (let d = 0; d < this._d_ref; d++) sq += row[d] * row[d];
    }
    const fn = Math.sqrt(sq);
    if (fn > 1.15) {
      const sc = 1.15 / fn;
      for (let p = 0; p < this._p; p++) {
        const row = gm[p];
        for (let d = 0; d < this._d_ref; d++) row[d] *= sc;
      }
    }
  }

  _v20ReflexMaturity(modeIdx) {
    let msq = 0.0;
    const gm = this._g_ref[modeIdx];
    for (let p = 0; p < this._p; p++) {
      const rm = gm[p];
      for (let d = 0; d < this._d_ref; d++) {
        msq += rm[d] * rm[d];
      }
    }
    return clamp(Math.sqrt(msq) / 0.85, 0.0, 1.0);
  }

  _stepV20B1ContinuousReflex(dt) {
    const sigmaXi = clamp(
      0.025 + 0.18 * this._ne * (1.0 - 0.60 * this._policy_conf),
      0.025,
      0.22
    );
    this._last_ou_sigma = sigmaXi;
    const aOu = Math.exp(-dt / 0.20);
    const sOu = sigmaXi * Math.sqrt(Math.max(0.0, 1.0 - aOu * aOu));
    for (let p = 0; p < this._p; p++) {
      this._ou_xi[p] = aOu * this._ou_xi[p] + sOu * this._rng.gaussian();
    }

    const gBase = this._evalV20ModeBase(this._active_slot, this._psi_ref_now, this._b_blend);
    const target = new Array(this._p);
    for (let p = 0; p < this._p; p++) {
      target[p] = clamp(gBase[p] + this._ou_xi[p], -0.95, 0.95);
    }
    this._wtm_target = target;

    if (this._recoil_timer <= 0.0) {
      for (let p = 0; p < this._p; p++) this._ou_xi_acc[p] += this._ou_xi[p];
      for (let d = 0; d < this._d_ref; d++) this._ou_psi_acc[d] += this._psi_ref_now[d];
      this._ou_acc_n += 1;
    }
  }

  _reblendB6GEff() {
    const gEff = this._b6_g_eff;
    const dRef = this._d_ref;
    for (let p = 0; p < this._p; p++) {
      const row = gEff[p];
      for (let d = 0; d < dRef; d++) row[d] = 0.0;
    }
    for (const [idx, w] of this._b6_ref_weights) {
      const gm = this._g_ref[idx];
      for (let p = 0; p < this._p; p++) {
        const row = gEff[p];
        const src = gm[p];
        for (let d = 0; d < dRef; d++) row[d] += w * src[d];
      }
    }
  }

  _refreshB6SpinalReflexBlend(gCtx) {
    if (this._b6_prev_target !== null) {
      let jumpSq = 0.0;
      for (let p = 0; p < this._p; p++) {
        const df = gCtx[p] - this._b6_prev_target[p];
        jumpSq += df * df;
      }
      if (jumpSq > 0.42) {
        for (let p = 0; p < this._p; p++) {
          const egRow = this._b6_e_g[p];
          for (let d = 0; d < this._d_ref; d++) egRow[d] *= 0.30;
        }
      }
    }
    this._b6_prev_target = gCtx.slice();

    let gSq = 0.0;
    for (let p = 0; p < this._p; p++) gSq += gCtx[p] * gCtx[p];
    const gNorm = Math.sqrt(gSq);
    if (gNorm < 1e-4) {
      this._b6_ref_weights = [[0, 1.0]];
      this._reblendB6GEff();
      return;
    }

    const scored = [];
    for (let j = 0; j < this._n_slots; j++) {
      const bj = this._slot_targets[j];
      let dot = 0.0;
      let bn2 = 0.0;
      for (let p = 0; p < this._p; p++) {
        dot += gCtx[p] * bj[p];
        bn2 += bj[p] * bj[p];
      }
      const cosSim = dot / (gNorm * Math.sqrt(Math.max(bn2, 1e-8)));
      scored.push([cosSim, j]);
    }
    scored.sort((a, b) => (b[0] - a[0]) || (a[1] - b[1]));
    const top3 = scored.slice(0, 3);
    const mSc = top3[0][0];
    const ws = top3.map(([sc]) => Math.exp(clamp(5.0 * (sc - mSc), -10.0, 0.0)));
    let wSum = 0.0;
    for (let i = 0; i < ws.length; i++) wSum += ws[i];
    wSum = Math.max(wSum, 1e-8);
    this._b6_ref_weights = top3.map(([, j], i) => [j, ws[i] / wSum]);
    this._reblendB6GEff();
  }

  _updateB6SpinalReflexWeights(daSignal, lrBase = 0.030) {
    const sSign = daSignal > 0.0 ? 1.0 : 0.55;
    const lrEff = lrBase * this._ach * sSign * daSignal;
    const dRef = this._d_ref;
    for (const [idx, w] of this._b6_ref_weights) {
      const lrJ = lrEff * w;
      const gm = this._g_ref[idx];
      for (let p = 0; p < this._p; p++) {
        const row = gm[p];
        const egRow = this._b6_e_g[p];
        for (let d = 0; d < dRef; d++) {
          row[d] = clamp(0.9997 * row[d] + lrJ * egRow[d], -1.5, 1.5);
        }
      }
      this._capGRef(idx);
    }
    this._reblendB6GEff();
  }

  _stepB6SpinalReflex60hz(dt, pain) {
    let sigmaF = 0.0;
    if (this._plasticity_frozen) {
      this._last_ou_sigma = 0.0;
      for (let p = 0; p < this._p; p++) this._ou_xi[p] = 0.0;
    } else {
      sigmaF = clamp(
        0.020 + 0.055 * this._ne * (1.0 - 0.65 * this._policy_conf),
        0.020,
        0.075
      );
      this._last_ou_sigma = sigmaF;
      const aOu = Math.exp(-dt / 0.10);
      const sOu = sigmaF * Math.sqrt(Math.max(0.0, 1.0 - aOu * aOu));
      for (let p = 0; p < this._p; p++) {
        this._ou_xi[p] = aOu * this._ou_xi[p] + sOu * this._rng.gaussian();
      }
    }

    const psi = this._psi_ref_now;
    const gEff = this._b6_g_eff;
    const dRef = this._d_ref;
    let refGate = 1.0;
    if (this._is_v32) {
      let gSq = 0.0;
      for (let p = 0; p < this._p; p++) gSq += this._b6_target[p] * this._b6_target[p];
      refGate = Math.min(1.0, Math.sqrt(gSq) / 0.20);
    }
    const gCmd = new Array(this._p).fill(0.0);
    for (let p = 0; p < this._p; p++) {
      const row = gEff[p];
      let raw = 0.0;
      for (let d = 0; d < dRef; d++) raw += row[d] * psi[d];
      const deltaRef = 0.42 * refGate * Math.tanh(raw);
      gCmd[p] = clamp(
        this._b6_target[p] + deltaRef + this._ou_xi[p] * (0.45 + 0.55 * refGate),
        -0.95,
        0.95
      );
    }
    this._wtm_target = gCmd;

    if (!this._plasticity_frozen && this._recoil_timer <= 0.0) {
      const lamF = Math.exp(-dt / 0.14);
      const invSig = 1.0 / Math.max(0.03, sigmaF);
      for (let p = 0; p < this._p; p++) {
        const zP = clamp(this._ou_xi[p] * invSig, -2.5, 2.5);
        const egRow = this._b6_e_g[p];
        for (let d = 0; d < dRef; d++) {
          egRow[d] = lamF * egRow[d] + zP * psi[d];
        }
      }
    }

    // Golgi tendon organ Ib 60 Hz autogenic pain-limiting reflex
    if (!this._plasticity_frozen && pain > 0.01) {
      this._updateB6SpinalReflexWeights(-0.22 * pain, 0.045);
    }
  }

  _buildLtmKey(proprio) {
    const vec = [];
    for (let k = 0; k < this._k; k++) vec.push(Math.tanh(2.4 * this._s_fast[k]));
    for (let k = 0; k < this._k; k++) vec.push(0.75 * Math.tanh(2.4 * this._s_mem_med[k]));
    for (let p = 0; p < this._p; p++) vec.push(0.45 * Math.tanh(1.2 * proprio[p]));
    let n2 = 0.0;
    for (let i = 0; i < vec.length; i++) n2 += vec[i] * vec[i];
    const norm = Math.sqrt(n2);
    if (norm > 1e-6) {
      const inv = 1.0 / norm;
      for (let i = 0; i < vec.length; i++) vec[i] *= inv;
    }
    return vec;
  }

  _queryB5Ltm(key, prevMode) {
    const bonus = new Array(this._n_slots).fill(0.0);
    this._last_ltm_matched_eps = [];
    if (this._b5_ltm.length === 0) {
      this._last_ltm_bonus = 0.0;
      return bonus;
    }
    const nKey = key.length;
    let maxB = 0.0;
    const matchedEps = [];
    for (const ep of this._b5_ltm) {
      const ek = ep.key;
      let dot = 0.0;
      for (let i = 0; i < nKey; i++) dot += key[i] * ek[i];
      if (dot > 0.84) {
        const sim = (dot - 0.84) / 0.16;
        const seqMult = ep.prev_mode === prevMode ? 1.25 : 1.0;
        const contrib = 0.30 * sim * sim * ep.val_gain * ep.strength * seqMult;
        const mId = ep.mode;
        if (contrib > bonus[mId]) bonus[mId] = contrib;
        if (bonus[mId] > maxB) maxB = bonus[mId];
        if (contrib > 0.05) matchedEps.push(ep);
      }
    }
    for (let j = 0; j < this._n_slots; j++) {
      if (bonus[j] > 0.32) bonus[j] = 0.32;
    }
    if (matchedEps.length > 0 && maxB > 0.05) {
      this._ltm_recall_hits += 1;
      this._last_ltm_matched_eps = matchedEps;
    }
    this._last_ltm_bonus = Math.min(0.32, maxB);
    return bonus;
  }

  _destabilizeRecalledLtm(failedMode) {
    if (this._last_ltm_matched_eps.length === 0) return;
    let changed = false;
    for (const ep of this._last_ltm_matched_eps) {
      if (ep.mode === failedMode) {
        ep.strength *= 0.75;
        changed = true;
      }
    }
    if (changed) {
      this._b5_ltm = this._b5_ltm.filter((ep) => ep.strength >= 0.12);
    }
    this._last_ltm_matched_eps = [];
  }

  _reconsolidateActiveLtm(activeMode, hadCredit, stepPain, daAct, dvPotential) {
    if (this._last_ltm_matched_eps.length === 0) return;
    let changed = false;
    if (hadCredit || daAct > 0.14) {
      for (const ep of this._last_ltm_matched_eps) {
        if (ep.mode === activeMode) {
          ep.strength = Math.min(1.5, ep.strength + 0.03);
        }
      }
      if (hadCredit) {
        this._last_ltm_matched_eps = [];
      }
      return;
    }
    const stagnated = this._stagnation_time > 1.5 && dvPotential <= 0.001;
    if (stepPain > 0.08 || daAct < -0.14 || stagnated) {
      for (const ep of this._last_ltm_matched_eps) {
        if (ep.mode === activeMode) {
          ep.strength *= 0.84;
          changed = true;
        }
      }
      if (changed) {
        this._b5_ltm = this._b5_ltm.filter((ep) => ep.strength >= 0.12);
        this._last_ltm_matched_eps = this._last_ltm_matched_eps.filter(
          (ep) => ep.strength >= 0.12
        );
      }
    }
  }

  _storeB5LtmEpisode(key, mode, prevMode, valGain, phi, psiVal) {
    const nKey = key.length;
    for (const ep of this._b5_ltm) {
      if (ep.mode === mode) {
        const ek = ep.key;
        let dot = 0.0;
        for (let i = 0; i < nKey; i++) dot += key[i] * ek[i];
        if (dot > 0.96) {
          ep.val_gain = Math.max(ep.val_gain, 0.85 * ep.val_gain + 0.15 * valGain);
          ep.strength = Math.min(1.5, ep.strength + 0.12);
          ep.prev_mode = prevMode;
          return;
        }
      }
    }
    if (this._b5_ltm.length >= this._ltm_capacity) {
      let weakIdx = 0;
      let weakSc = 1e9;
      for (let idx = 0; idx < this._b5_ltm.length; idx++) {
        const ep = this._b5_ltm[idx];
        const sc = ep.strength * ep.val_gain;
        if (sc < weakSc) {
          weakSc = sc;
          weakIdx = idx;
        }
      }
      this._b5_ltm.splice(weakIdx, 1);
    }
    this._b5_ltm.push({
      key: key.slice(),
      mode,
      prev_mode: prevMode,
      val_gain: clamp(valGain, 0.1, 1.5),
      strength: 1.0,
      phi: phi.slice(),
      psi_val: psiVal.slice(),
    });
  }

  _buildThalamicState(proprio) {
    const trnGain = 0.78 + 0.32 * this._ach;
    const z = [];
    for (let k = 0; k < this._k; k++) z.push(0.32 * Math.tanh(2.2 * this._s_fast[k]) * trnGain);
    for (let k = 0; k < this._k; k++) z.push(0.85 * this._ds[k] * trnGain);
    for (const [i, j] of this._pairs) {
      const ai = Math.abs(this._s_fast[i]);
      const aj = Math.abs(this._s_fast[j]);
      const denom = ai + aj + 0.012;
      let contrast = Math.tanh((18.0 * (this._s_fast[i] - this._s_fast[j])) / denom);
      if (this._is_v11) {
        const gateD = ai + aj + 0.02;
        const coact = (4.0 * ai * aj) / (gateD * gateD);
        contrast *= coact;
      }
      z.push(1.25 * contrast * trnGain);
    }
    for (let p = 0; p < this._p; p++) z.push(0.18 * Math.tanh(1.2 * proprio[p]));
    z.push(Math.tanh(3.0 * this._pain_ema));
    if (this._is_v11) {
      z.push(0.55 * Math.tanh(3.0 * (this._h_star - this._e_fast)));
      z.push(0.35 * Math.tanh(2.0 * (this._e_slow - 0.5)));
      z.push(0.35 * Math.tanh(1.5 * (this._m_scarcity - 1.0)));
    }
    if (this._is_v20) {
      const recScale = 0.22 / Math.sqrt(Math.max(1.0, this._n_slots / 8.0));
      for (let k = 0; k < this._k; k++) {
        z.push(0.30 * Math.tanh(2.2 * this._s_mem_med[k]) * trnGain);
      }
      for (let k = 0; k < this._k; k++) {
        z.push(0.18 * Math.tanh(2.2 * this._s_mem_slow[k]) * trnGain);
      }
      for (let k = 0; k < this._k; k++) {
        z.push(0.38 * this._s_delta_mem[k] * trnGain);
      }
      for (let j = 0; j < this._n_slots; j++) {
        z.push(recScale * this._mode_recency[j]);
      }
    }
    return z;
  }

  _buildB4Features(zT) {
    const phiDirect = zT.map((v) => 0.55 * v);

    const raw = new Array(this._d_sparse).fill(0.0);
    const zExt = zT.concat([0.20]);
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
      const inv = (0.62 * zMag) / Math.sqrt(norm2);
      for (let t = 0; t < this._top_k; t++) phiSparse[indices[t]] *= inv;
    }

    return phiDirect.concat(phiSparse);
  }

  _predictValue(psiVal) {
    let s = 0.0;
    for (let k = 0; k < this._d_val; k++) s += this._w_val[k] * psiVal[k];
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
        this._recoil_timer = 0.36;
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

    this._r_sel_accum += 4.8 * neuropodCredit;
    this._pain_sel_accum = Math.max(this._pain_sel_accum, pain);
    this._credit_sel_accum += neuropodCredit;
    return hardBoundary;
  }

  _stepB3Neuromodulators(dt, pain) {
    const surprise = clamp(0.55 * this._e_m + 0.45 * this._e_s + 0.8 * pain, 0.0, 2.0);
    this._surprise_ema += (surprise - this._surprise_ema) * Math.min(1.0, dt / 0.45);

    const hunger = Math.max(0.0, this._h_star - this._e_fast);
    const urgency =
      0.45 +
      0.55 / (1.0 + Math.exp(-6.0 * (hunger * this._m_scarcity * this._curve_s_gain - 0.18)));
    const ultradian = 0.90 + 0.10 * Math.sin(2.0 * Math.PI * this._ultradian_phase);

    this._da = clamp(this._delta_td * (0.85 + 0.45 * urgency) * ultradian, -2.5, 2.5);

    if (this._dv_ema > 0.004) {
      this._stagnation_time *= Math.exp(-dt / 0.45);
    } else if (this._consume_refract <= 0.0) {
      this._stagnation_time = Math.min(8.0, this._stagnation_time + dt);
    }
    const frustration = this._is_v12
      ? clamp((this._stagnation_time - 1.4) / 4.0, 0.0, 0.64)
      : clamp((this._stagnation_time - 1.4) / 4.0, 0.0, 0.68);

    let sumDs = 0.0;
    for (let k = 0; k < this._k; k++) sumDs += Math.abs(this._ds[k]);
    const signalLevel = sumDs / this._k;
    const boredom = Math.max(0.0, 0.10 - signalLevel) * 1.5;
    const highErr = Math.max(0.0, this._surprise_ema - 0.28) * 1.15;
    let uVal = this._curve_u_floor + boredom + frustration + highErr + 0.25 * pain;
    if (this._sickness_safe_mode) uVal *= 0.55;
    if (this._is_v12) {
      const stressMult = 0.85 + 0.20 * Math.min(1.35, this._m_stress);
      this._ne = clamp(uVal * stressMult, 0.05, 0.94);
    } else {
      this._ne = clamp(uVal * (0.85 + 0.20 * this._m_stress), 0.05, 1.0);
    }

    const diff = this._surprise_ema - this._curve_invu_center;
    const invU = Math.exp(-(diff * diff) / 0.16);
    this._ach = clamp((0.32 + 0.68 * invU) * ultradian, 0.20, 1.0);

    const hd = hunger - 0.35;
    const wVal =
      0.62 - this._curve_w_dip * Math.exp(-(hd * hd) / 0.04) + 0.20 * (1.0 - this._sickness);
    this._serotonin = clamp(wVal, 0.20, 0.95);

    if (this._da > 0.30) {
      this._curve_w_dip = clamp(this._curve_w_dip + 0.006, 0.15, 0.55);
      this._curve_s_gain = clamp(this._curve_s_gain + 0.002, 0.80, 1.40);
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
    const sim = Math.exp(-d2 / 0.34);
    return sim > 0.25 ? sim : 0.0;
  }

  _stepB4B5LearningAndSelection(dt, proprio, neuropodCredit, pain, hardBoundary) {
    if (this._consume_refract > 0.0) {
      this._consume_refract = Math.max(0.0, this._consume_refract - dt);
    }

    if (this._b5_buffer.length > 0) {
      const tagDecay = Math.exp(-dt / 24.0);
      const kept = [];
      if (this._is_v20) {
        for (const entry of this._b5_buffer) {
          const nt = entry[3] * tagDecay;
          if (nt > 0.03) {
            kept.push([
              entry[0],
              entry[1],
              entry[2],
              nt,
              entry[4],
              entry[5],
              entry[6],
              entry[7],
              entry[8],
            ]);
          }
        }
      } else {
        for (const [phiE, psiE, slotE, tagE, bndE] of this._b5_buffer) {
          const nt = tagE * tagDecay;
          if (nt > 0.03) kept.push([phiE, psiE, slotE, nt, bndE]);
        }
      }
      this._b5_buffer = kept;
    }

    if (neuropodCredit > 0.02 && this._time - this._last_swr_time > 0.20) {
      // Ensure the capture-causing state-action pair is at the head of the SWR buffer
      if (this._b5_buffer.length >= this._b5_capacity) this._b5_buffer.shift();
      if (this._is_v20) {
        this._b5_buffer.push([
          this._phi_sel_prev.slice(),
          this._psi_val_sel_prev.slice(),
          this._active_slot,
          1.0,
          false,
          this._psi_ref_now.slice(),
          this._wtm_target.slice(),
          this._buildLtmKey(proprio),
          this._prev_slot,
        ]);
      } else {
        this._b5_buffer.push([
          this._phi_sel_prev.slice(),
          this._psi_val_sel_prev.slice(),
          this._active_slot,
          1.0,
          false,
        ]);
      }
      this._fireAwakeReverseSwr(neuropodCredit);
      this._last_swr_time = this._time;
      // Clean hippocampal event boundary: clear short eligibility traces, old buffer & tonic slope expectation
      for (let j = 0; j < this._n_slots; j++) {
        this._e_trace[j].fill(0.0);
      }
      this._e_val.fill(0.0);
      if (this._is_v20) {
        for (let p = 0; p < this._p; p++) {
          this._e_ref_b[p] = 0.0;
          for (let d = 0; d < this._d_ref; d++) {
            this._e_ref_g[p][d] = 0.0;
          }
        }
      }
      this._b5_buffer = [];
      this._dv_bar = 0.0;
    }

    this._selection_accum += dt;
    if (this._selection_accum < this._selection_dt && !(hardBoundary && !this._is_v20)) return;

    const stepDt = this._selection_accum;
    this._selection_accum = 0.0;

    const stepPain = this._pain_sel_accum;
    const hadCredit = this._credit_sel_accum > 0.02;
    const inRefract = this._consume_refract > 0.0 || hadCredit;
    const dvPotential = inRefract ? 0.0 : this._v_now - this._v_sel_prev;

    // Tobler/Niv adaptive-gain advantage: compare instantaneous sensory potential gain
    // against local tonic expected progress rate _dv_bar so suboptimal wrong turns
    // receive negative RPE while clean approaches remain strongly reinforced.
    let advSignal = 0.0;
    if (!inRefract && this._neuropod_events > 0) {
      const dvPos = Math.max(0.0, dvPotential);
      this._dv_bar += (0.40 * dvPos - this._dv_bar) * Math.min(1.0, stepDt / 1.6);
      const scaleDv = Math.max(0.025, 1.8 * this._dv_bar);
      advSignal = clamp((dvPotential - this._dv_bar) / scaleDv, -2.0, 2.0);
    }

    let sumAbsDs = 0.0;
    for (let k = 0; k < this._k; k++) sumAbsDs += Math.abs(this._ds[k]);
    const anomalyMag = sumAbsDs / this._k;
    const caloricMaturity = clamp(this._neuropod_events / 4.0, 0.0, 1.0);
    const antiSpin = Math.max(0.0, 1.0 - 2.0 * this._slot_fatigue[this._active_slot]);
    const lcCuriosity = inRefract
      ? 0.0
      : (1.0 - 0.85 * caloricMaturity) * antiSpin * 0.14 * Math.max(0.0, anomalyMag - 0.08);

    const painPenalty = (this._pain_ema > 0.16 ? 0.55 : 0.10) * stepPain;
    const tdAct = inRefract
      ? clamp(this._r_sel_accum - painPenalty, -2.5, 2.5)
      : clamp(0.85 * advSignal + lcCuriosity - painPenalty, -2.5, 2.5);
    this._delta_td = tdAct;

    const hunger = Math.max(0.0, this._h_star - this._e_fast);
    const urgency =
      0.45 +
      0.55 / (1.0 + Math.exp(-6.0 * (hunger * this._m_scarcity * this._curve_s_gain - 0.18)));
    const daAct = clamp(tdAct * (0.85 + 0.45 * urgency), -2.5, 2.5);
    this._da = daAct;

    this._r_sel_accum = 0.0;
    this._pain_sel_accum = 0.0;
    this._credit_sel_accum = 0.0;
    this._v_sel_prev = this._v_now;

    if (hadCredit) {
      this._stagnation_time = 0.0;
      this._dv_ema = Math.max(this._dv_ema, 0.02);
    } else if (!inRefract) {
      this._dv_ema += (dvPotential - this._dv_ema) * Math.min(1.0, stepDt / 0.55);
    }

    if (this._is_v20 && this._last_ltm_matched_eps.length > 0) {
      this._reconsolidateActiveLtm(
        this._active_slot,
        hadCredit,
        stepPain,
        daAct,
        dvPotential
      );
    }

    // Sharp fast eligibility trace (0.14s) for immediate sensorimotor gradient credit;
    // multi-second episodic credit is handled by B5 SWR.
    const decayE = Math.exp(-stepDt / 0.14);
    for (let j = 0; j < this._n_slots; j++) {
      const tr = this._e_trace[j];
      if (!inRefract) {
        const sim = this._slotSimilarity(j, this._active_slot);
        if (sim > 0.0) {
          for (let d = 0; d < this._d_phi; d++) {
            tr[d] = tr[d] * decayE + sim * this._phi_sel_prev[d];
          }
        } else {
          for (let d = 0; d < this._d_phi; d++) tr[d] *= decayE;
        }
      } else {
        for (let d = 0; d < this._d_phi; d++) tr[d] *= 0.25;
      }
    }

    // v2.0 Pillar 1: score-normalized OU-perturbation eligibility trace (per-mode G_m)
    if (this._is_v20) {
      const lamRef = Math.exp(-stepDt / 0.20);
      if (this._ou_acc_n > 0 && !inRefract) {
        const invN = 1.0 / this._ou_acc_n;
        const invSig = 1.0 / Math.max(0.06, this._last_ou_sigma);
        const zXi = new Array(this._p);
        for (let p = 0; p < this._p; p++) {
          zXi[p] = clamp(this._ou_xi_acc[p] * invN * invSig, -2.5, 2.5);
        }
        const psiBar = new Array(this._d_ref);
        for (let d = 0; d < this._d_ref; d++) psiBar[d] = this._ou_psi_acc[d] * invN;
        for (let p = 0; p < this._p; p++) {
          const xp = zXi[p];
          this._e_ref_b[p] = lamRef * this._e_ref_b[p] + xp;
          const rowEm = this._e_ref_g[p];
          for (let d = 0; d < this._d_ref; d++) {
            rowEm[d] = lamRef * rowEm[d] + xp * psiBar[d];
          }
        }
      } else {
        for (let p = 0; p < this._p; p++) {
          this._e_ref_b[p] *= 0.25;
          const rowEm = this._e_ref_g[p];
          for (let d = 0; d < this._d_ref; d++) {
            rowEm[d] *= 0.25;
          }
        }
      }
      for (let p = 0; p < this._p; p++) this._ou_xi_acc[p] = 0.0;
      for (let d = 0; d < this._d_ref; d++) this._ou_psi_acc[d] = 0.0;
      this._ou_acc_n = 0;
    }

    // Caloric incentive critic w_val: calibrated by verified B5 SWR caloric events,
    // with Rescorla-Wagner cue-gated extinction (zero forgetting during barren voids!).
    let burn = 0.0;
    for (let k = 0; k < this._d_val; k++) {
      const tauExt = this._is_v11 ? 240.0 : 900.0;
      this._w_val[k] *= Math.exp((-stepDt * Math.abs(this._psi_val_now[k])) / tauExt);
    }

    // Basal Ganglia D1/D2 Opponency with Benna-Fusi metaplastic consolidation
    // (rapid plasticity when naive; stabilized LTM once repeatedly verified by B5 SWR)
    if (!inRefract && Math.abs(daAct) > 0.015) {
      const consolidation = 1.0 - 0.58 * clamp(this._swr_bursts / 65.0, 0.0, 1.0);
      const lrAct = 0.16 * consolidation * this._ach;

      // v2.0 Pillar 1 online 3-factor continuous per-mode B1 reflex gain-field update (G_m)
      if (this._is_v20 && Math.abs(daAct) > 0.02) {
        const signSc = daAct > 0.0 ? 1.0 : 0.35;
        const lrG = 0.045 * this._ach * signSc;
        const lrB = 0.010 * consolidation * this._ach * signSc;
        const actM = this._active_slot;
        const gm = this._g_ref[actM];
        const bm = this._slot_targets[actM];
        for (let p = 0; p < this._p; p++) {
          const rowGm = gm[p];
          const rowEm = this._e_ref_g[p];
          for (let d = 0; d < this._d_ref; d++) {
            const dgm = lrG * daAct * rowEm[d];
            rowGm[d] = clamp(rowGm[d] * 0.9997 + dgm, -1.5, 1.5);
            burn += 0.12 * Math.abs(dgm);
          }
        }
        const candB = new Array(this._p);
        for (let p = 0; p < this._p; p++) {
          candB[p] = clamp(bm[p] + lrB * daAct * this._e_ref_b[p], -0.92, 0.92);
        }
        if (actM < 2 * this._p) {
          const b0 = this._slot_init_targets[actM];
          let dr2 = 0.0;
          for (let p = 0; p < this._p; p++) {
            const df = candB[p] - b0[p];
            dr2 += df * df;
          }
          const dr = Math.sqrt(dr2);
          if (dr > 0.30) {
            const scA = 0.30 / dr;
            for (let p = 0; p < this._p; p++) {
              candB[p] = clamp(b0[p] + (candB[p] - b0[p]) * scA, -0.92, 0.92);
            }
          }
        }
        for (let p = 0; p < this._p; p++) bm[p] = candB[p];
        this._capGRef(actM);
      }

      if (daAct > 0.0) {
        for (let j = 0; j < this._n_slots; j++) {
          const tr = this._e_trace[j];
          const wD1 = this._w_d1[j];
          const wD2 = this._w_d2[j];
          let slotDw = 0.0;
          for (let d = 0; d < this._d_phi; d++) {
            if (Math.abs(tr[d]) > 1e-6) {
              const dw = lrAct * daAct * tr[d];
              wD1[d] += dw;
              wD2[d] *= 0.992;
              slotDw += Math.abs(dw);
            }
          }
          if (slotDw > 0.0) {
            burn += slotDw;
            if (this._is_v12) {
              if (j === this._active_slot || this._slotSimilarity(j, this._active_slot) > 0.60) {
                this._slot_utility[j] = Math.min(1.5, this._slot_utility[j] + 0.018 * daAct);
              }
            } else {
              this._slot_utility[j] = Math.min(1.5, this._slot_utility[j] + 0.025 * daAct);
            }
          }
        }
        if (daAct > 0.18 && !this._is_v20) {
          const actJ = this._active_slot;
          const g = this._slot_targets[actJ];
          if (this._is_v12) {
            const isAnchor = actJ < 2 * this._p;
            const etaG = isAnchor ? 0.005 : 0.012;
            let cand = new Array(this._p);
            for (let p = 0; p < this._p; p++) {
              cand[p] = clamp(g[p] + etaG * consolidation * (proprio[p] - g[p]), -0.95, 0.95);
            }
            if (isAnchor) {
              const g0 = this._slot_init_targets[actJ];
              let dr2 = 0.0;
              for (let p = 0; p < this._p; p++) {
                const df = cand[p] - g0[p];
                dr2 += df * df;
              }
              const dr = Math.sqrt(dr2);
              if (dr > 0.26) {
                const scA = 0.26 / dr;
                for (let p = 0; p < this._p; p++) {
                  cand[p] = clamp(g0[p] + (cand[p] - g0[p]) * scA, -0.95, 0.95);
                }
              }
            }
            let gNorm2 = 0.0;
            for (let p = 0; p < this._p; p++) gNorm2 += cand[p] * cand[p];
            const gNorm = Math.sqrt(gNorm2);
            if (gNorm > 1e-4 && gNorm < 0.82) {
              const sc = 0.84 / gNorm;
              for (let p = 0; p < this._p; p++) cand[p] = clamp(cand[p] * sc, -0.95, 0.95);
            }
            const dSep = this._p > 2 ? 0.46 : 0.28;
            let prevMinD = 1e9;
            let candMinD = 1e9;
            for (let k = 0; k < this._n_slots; k++) {
              if (k === actJ) continue;
              const gk = this._slot_targets[k];
              let dp2 = 0.0;
              let dc2 = 0.0;
              for (let p = 0; p < this._p; p++) {
                const dfp = g[p] - gk[p];
                const dfc = cand[p] - gk[p];
                dp2 += dfp * dfp;
                dc2 += dfc * dfc;
              }
              const dp = Math.sqrt(dp2);
              const dc = Math.sqrt(dc2);
              if (dp < prevMinD) prevMinD = dp;
              if (dc < candMinD) candMinD = dc;
            }
            if (candMinD >= dSep || candMinD >= prevMinD) {
              for (let p = 0; p < this._p; p++) g[p] = cand[p];
            }
          } else {
            let gNorm2 = 0.0;
            for (let p = 0; p < this._p; p++) {
              g[p] = clamp(g[p] + 0.012 * consolidation * (proprio[p] - g[p]), -0.95, 0.95);
              gNorm2 += g[p] * g[p];
            }
            const gNorm = Math.sqrt(gNorm2);
            if (gNorm > 1e-4 && gNorm < 0.82) {
              const sc = 0.84 / gNorm;
              for (let p = 0; p < this._p; p++) g[p] = clamp(g[p] * sc, -0.95, 0.95);
            }
          }
        }
      } else {
        const negMag = -daAct;
        const d2Scale = 0.85;
        const w1Keep = this._is_v12 ? (stepPain > 0.08 ? 0.994 : 0.996) : 0.994;
        for (let j = 0; j < this._n_slots; j++) {
          const tr = this._e_trace[j];
          const wD1 = this._w_d1[j];
          const wD2 = this._w_d2[j];
          for (let d = 0; d < this._d_phi; d++) {
            if (Math.abs(tr[d]) > 1e-6) {
              const dw = lrAct * d2Scale * negMag * tr[d];
              wD2[d] += dw;
              wD1[d] *= w1Keep;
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
    this._psi_val_sel_prev = this._psi_val_now.slice();

    const fatDecay = Math.exp(-stepDt / 4.0);
    for (let j = 0; j < this._n_slots; j++) this._slot_fatigue[j] *= fatDecay;
    if (this._is_v12) {
      if (dvPotential > 0.004 || hadCredit) {
        this._slot_fatigue[this._active_slot] *= 0.14;
      } else if (!inRefract) {
        this._slot_fatigue[this._active_slot] = Math.min(
          1.0,
          this._slot_fatigue[this._active_slot] + 0.42 * stepDt
        );
      }
    } else {
      if (dvPotential > 0.006 || hadCredit) {
        this._slot_fatigue[this._active_slot] *= 0.15;
      } else if (!inRefract) {
        this._slot_fatigue[this._active_slot] = Math.min(
          1.0,
          this._slot_fatigue[this._active_slot] + 0.42 * stepDt
        );
      }
    }

    if (!inRefract) {
      if (this._b5_buffer.length >= this._b5_capacity) this._b5_buffer.shift();
      if (this._is_v20) {
        this._b5_buffer.push([
          this._phi_now.slice(),
          this._psi_val_now.slice(),
          this._active_slot,
          1.0,
          hardBoundary || stepPain > 0.08,
          this._psi_ref_now.slice(),
          this._wtm_target.slice(),
          this._buildLtmKey(proprio),
          this._prev_slot,
        ]);
      } else {
        this._b5_buffer.push([
          this._phi_now.slice(),
          this._psi_val_now.slice(),
          this._active_slot,
          1.0,
          hardBoundary || stepPain > 0.08,
        ]);
      }
    }

    // Divisive normalization across motor channels (striatal FSI lateral inhibition)
    const qRaw = new Array(this._n_slots).fill(0.0);
    let qSum = 0.0;
    let qMax = -1e9;
    let qMin = 1e9;
    for (let j = 0; j < this._n_slots; j++) {
      const w1 = this._w_d1[j];
      const w2 = this._w_d2[j];
      let q = 0.0;
      for (let d = 0; d < this._d_phi; d++) {
        if (this._phi_now[d] !== 0.0) q += (w1[d] - w2[d]) * this._phi_now[d];
      }
      qRaw[j] = q;
      qSum += q;
      if (q > qMax) qMax = q;
      if (q < qMin) qMin = q;
    }
    const qMean = qSum / this._n_slots;
    let qVar = 0.0;
    for (let j = 0; j < this._n_slots; j++) {
      const diff = qRaw[j] - qMean;
      qVar += diff * diff;
    }
    const qScale = Math.sqrt(qVar / this._n_slots + 0.09);

    const qSpread = Math.max(0.0, qMax - qMin);
    this._policy_conf = clamp(qSpread / 0.85, 0.0, 1.0);
    const exploitGate = this._policy_conf * (1.0 - 0.65 * this._ne);

    if (this._is_v20) {
      const gMat = this._v20ReflexMaturity(this._active_slot);
      const targetDwell = (1.0 - exploitGate) * 0.88 + exploitGate * (0.16 + 0.34 * gMat);
      this._dwell_duration = clamp(targetDwell, 0.16, 0.92);
      this._dwell_timer += stepDt;

      const activeLoss = !inRefract && dvPotential < -0.008 && daAct < -0.35;
      if (activeLoss) {
        this._neg_streak += 1;
      } else {
        this._neg_streak = 0;
      }

      let maxEv = 0.0;
      for (let k = 0; k < this._k; k++) {
        const av = Math.abs(this._s_delta_mem[k]);
        if (av > maxEv) maxEv = av;
      }
      const painInterrupt = (hardBoundary || stepPain > 0.08) && this._dwell_timer >= 0.14;
      const courseCorrect = !inRefract && daAct < -0.10 && this._dwell_timer >= 0.14;
      const sensoryEvent =
        maxEv > 0.50 && this._dwell_timer >= 0.20 && this._event_cooldown <= 0.0;
      const stnSustained = !inRefract && this._neg_streak >= 6;
      const needSelect =
        painInterrupt ||
        courseCorrect ||
        sensoryEvent ||
        stnSustained ||
        this._dwell_timer >= this._dwell_duration;

      if (needSelect) {
        const painIor = painInterrupt && this._mode_ior[this._active_slot] < 0.25;
        if (painIor || stnSustained) {
          this._mode_ior[this._active_slot] = Math.min(
            1.0,
            this._mode_ior[this._active_slot] + (painIor ? 0.30 : 0.20)
          );
          this._ior_retries += 1;
          this._destabilizeRecalledLtm(this._active_slot);
        }
        if (sensoryEvent) {
          this._event_cooldown = 0.45;
          this._event_switches += 1;
        }
        this._dwell_timer = 0.0;
        if (painInterrupt || stnSustained) {
          this._neg_streak = 0;
        }

        const ltmKey = this._buildLtmKey(proprio);
        const ltmBonus = this._queryB5Ltm(ltmKey, this._prev_slot);
        const progressHyst =
          dvPotential > 0.001 && !painInterrupt && !courseCorrect && !stnSustained
            ? 0.18 * (1.0 - this._slot_fatigue[this._active_slot])
            : 0.0;
        const qNorm = new Array(this._n_slots);
        for (let j = 0; j < this._n_slots; j++) {
          qNorm[j] =
            (qRaw[j] - qMean) / qScale +
            ltmBonus[j] -
            0.72 * this._slot_fatigue[j] -
            0.60 * this._mode_ior[j] +
            (j === this._active_slot ? progressHyst : 0.0);
        }

        let detBest = 0;
        let top1Q = -1e9;
        let top2Q = -1e9;
        for (let j = 0; j < this._n_slots; j++) {
          const qj = qNorm[j];
          if (qj > top1Q) {
            top2Q = top1Q;
            top1Q = qj;
            detBest = j;
          } else if (qj > top2Q) {
            top2Q = qj;
          }
        }

        const dimScale = Math.sqrt(Math.log(12.0) / Math.log(Math.max(4.0, this._n_slots)));
        const noiseStd = (0.02 + (0.85 - 0.74 * exploitGate) * this._ne) * dimScale;
        let bestSlot = 0;
        let bestScore = -1e9;
        const scoredV2 = [];
        for (let j = 0; j < this._n_slots; j++) {
          const sc = qNorm[j] + this._rng.gaussian() * noiseStd;
          scoredV2.push([sc, j]);
          if (sc > bestScore) {
            bestScore = sc;
            bestSlot = j;
          }
        }

        if (bestSlot !== this._active_slot) {
          this._prev_slot = this._active_slot;
          this._slot_switches += 1;
          for (let p = 0; p < this._p; p++) {
            this._e_ref_b[p] *= 0.20;
            for (let d = 0; d < this._d_ref; d++) this._e_ref_g[p][d] *= 0.20;
          }
        }
        this._active_slot = bestSlot;
        this._slot_uses[bestSlot] += 1;
        this._slot_recent_use[bestSlot] = Math.min(2.0, this._slot_recent_use[bestSlot] + 0.04);
        this._last_noise_std = noiseStd;
        this._last_q_margin = Math.max(0.0, top1Q - top2Q);
        this._last_noise_flipped = bestSlot !== detBest;

        // MOSAIC soft responsibility blending of top-3 mode biases when confident
        if (this._policy_conf > 0.18 && this._ne < 0.62) {
          scoredV2.sort((a, b) => b[0] - a[0]);
          const top3 = scoredV2.slice(0, 3);
          const beta = 4.0 + 5.0 * this._policy_conf;
          const mSc = top3[0][0];
          const ws = top3.map(([sc]) => Math.exp(clamp(beta * (sc - mSc), -10.0, 0.0)));
          const wSum = ws.reduce((a, b) => a + b, 0.0);
          const blended = new Array(this._p).fill(0.0);
          for (let idx = 0; idx < top3.length; idx++) {
            const wn = ws[idx] / Math.max(wSum, 1e-8);
            const gj = this._slot_targets[top3[idx][1]];
            for (let p = 0; p < this._p; p++) blended[p] += wn * gj[p];
          }
          this._b_blend = blended.map((v) => clamp(v, -0.92, 0.92));
        } else {
          this._b_blend = this._slot_targets[bestSlot].slice();
        }
      }
      return;
    }

    const qNorm = new Array(this._n_slots).fill(0.0);
    if (this._is_v12) {
      const progressHyst =
        dvPotential > 0.002 ? 0.12 * (1.0 - this._slot_fatigue[this._active_slot]) : 0.0;
      for (let j = 0; j < this._n_slots; j++) {
        qNorm[j] =
          (qRaw[j] - qMean) / qScale -
          0.85 * this._slot_fatigue[j] +
          (j === this._active_slot ? progressHyst : 0.0);
      }
    } else {
      for (let j = 0; j < this._n_slots; j++) {
        qNorm[j] = (qRaw[j] - qMean) / qScale - 0.85 * this._slot_fatigue[j];
      }
    }

    // High policy_conf + low NE -> fast closed-loop steering;
    // High NE (lost/exploring) -> longer ballistic runs to traverse space cleanly!
    if (this._is_v12) {
      const targetDwell = 1.12 - 0.98 * exploitGate;
      this._dwell_duration = clamp(targetDwell, 0.13, 1.12);
    } else {
      const targetDwell = 1.15 - 1.03 * exploitGate;
      this._dwell_duration = clamp(targetDwell, 0.12, 1.20);
    }

    this._dwell_timer += stepDt;
    const stnInterrupt = this._is_v12
      ? hardBoundary || (!inRefract && daAct < -0.06 && this._dwell_timer >= 0.12)
      : hardBoundary || (!inRefract && daAct < -0.05 && this._dwell_timer >= 0.12);
    if (this._dwell_timer >= this._dwell_duration || stnInterrupt) {
      this._dwell_timer = 0.0;
      let detBest = 0;
      let top1Q = -1e9;
      let top2Q = -1e9;
      for (let j = 0; j < this._n_slots; j++) {
        const qj = qNorm[j];
        if (qj > top1Q) {
          top2Q = top1Q;
          top1Q = qj;
          detBest = j;
        } else if (qj > top2Q) {
          top2Q = qj;
        }
      }

      let bestSlot = 0;
      let bestScore = -1e9;
      let noiseStd;
      if (this._is_v12) {
        const dimScale = Math.sqrt(Math.log(12.0) / Math.log(Math.max(4.0, this._n_slots)));
        const exploitCalm = this._policy_conf * (1.0 - 0.65 * this._ne);
        noiseStd = (0.025 + (0.95 - 0.78 * exploitCalm) * this._ne) * dimScale;
      } else {
        noiseStd =
          0.03 + (1.05 - 0.85 * this._policy_conf * (1.0 - 0.80 * this._ne)) * this._ne;
      }
      const scored = [];
      for (let j = 0; j < this._n_slots; j++) {
        const sc = qNorm[j] + this._rng.gaussian() * noiseStd;
        scored.push([sc, j]);
        if (sc > bestScore) {
          bestScore = sc;
          bestSlot = j;
        }
      }
      if (bestSlot !== this._active_slot) this._slot_switches += 1;
      this._active_slot = bestSlot;
      this._slot_uses[bestSlot] += 1;
      this._slot_recent_use[bestSlot] = Math.min(2.0, this._slot_recent_use[bestSlot] + 0.02);
      this._last_noise_std = noiseStd;
      this._last_q_margin = Math.max(0.0, top1Q - top2Q);
      this._last_noise_flipped = bestSlot !== detBest;

      const wtmOk = this._is_v12
        ? this._policy_conf > 0.18 && this._ne < 0.62
        : this._policy_conf > 0.20 && this._ne < 0.55;
      if (wtmOk) {
        scored.sort((a, b) => b[0] - a[0]);
        const top3 = scored.slice(0, 3);
        const beta = 3.2 + 4.8 * this._policy_conf;
        const mSc = top3[0][0];
        const ws = top3.map(([sc]) => Math.exp(clamp(beta * (sc - mSc), -10.0, 0.0)));
        const wSum = ws.reduce((a, b) => a + b, 0.0);
        const blended = new Array(this._p).fill(0.0);
        for (let idx = 0; idx < top3.length; idx++) {
          const wn = ws[idx] / Math.max(wSum, 1e-8);
          const gj = this._slot_targets[top3[idx][1]];
          for (let p = 0; p < this._p; p++) blended[p] += wn * gj[p];
        }
        this._wtm_target = blended.map((v) => clamp(v, -0.95, 0.95));
      } else {
        this._wtm_target = this._slot_targets[bestSlot].slice();
      }
    }
  }

  _fireAwakeReverseSwr(neuropodCredit) {
    if (this._b5_buffer.length === 0) return;
    this._swr_bursts += 1;
    const gammaSwr = 0.91 + 0.05 * this._serotonin;
    let targetVal = clamp(4.2 * neuropodCredit, 0.65, 2.0);

    const n = this._b5_buffer.length;
    const start = Math.max(0, n - 56);
    const archivedEp = [];
    const ltmCandidates = [];
    let burn = 0.0;

    for (let idx = n - 1; idx >= start; idx--) {
      const entry = this._b5_buffer[idx];
      const phiE = entry[0];
      const psiE = entry[1];
      const slotE = entry[2];
      const tagE = entry[3];
      const bndE = entry[4];
      const eff = targetVal * tagE;
      if (eff < 0.03) break;

      const vEst = this._predictValue(psiE);
      const vErr = clamp(eff - vEst, -1.0, 1.6);

      // Update caloric sensory potential w_val on the proximal pre-consummatory window
      // (eff-weighted so far discounted steps cannot overwrite the true consummatory peak)
      if (eff > 0.35 || vErr > 0.0) {
        const lrV = 0.14 * Math.min(1.0, eff);
        for (let k = 0; k < this._d_val; k++) {
          const dv = lrV * vErr * psiE[k];
          this._w_val[k] += dv;
          burn += Math.abs(dv);
        }
      }

      const posRpe = Math.max(0.0, vErr);
      if (posRpe > 0.02) {
        const lrA = 0.07 * posRpe;
        for (let j = 0; j < this._n_slots; j++) {
          const sim = this._slotSimilarity(j, slotE);
          if (sim > 0.0) {
            const wD1 = this._w_d1[j];
            const wD2 = this._w_d2[j];
            const kLr = lrA * sim;
            for (let d = 0; d < this._d_phi; d++) {
              if (phiE[d] !== 0.0) {
                const da = kLr * phiE[d];
                wD1[d] += da;
                wD2[d] *= 0.97;
                burn += Math.abs(da);
              }
            }
          }
        }

        // v2.0: gentle SWR consolidation of winning continuous per-mode B1 reflex trajectory G_m
        if (this._is_v20) {
          const psiRefE = entry[5];
          const gExecE = entry[6];
          const gPred = this._evalV20ModeBase(slotE, psiRefE);
          const lrRg = 0.040 * posRpe;
          const lrRb = 0.010 * posRpe;
          const gm = this._g_ref[slotE];
          const bm = this._slot_targets[slotE];
          for (let p = 0; p < this._p; p++) {
            const epG = gExecE[p] - gPred[p];
            const rowGm = gm[p];
            for (let d = 0; d < this._d_ref; d++) {
              rowGm[d] = clamp(rowGm[d] + lrRg * epG * psiRefE[d], -1.5, 1.5);
            }
            bm[p] = clamp(bm[p] + lrRb * epG, -0.92, 0.92);
          }
          if (slotE < 2 * this._p) {
            const b0 = this._slot_init_targets[slotE];
            let dr2 = 0.0;
            for (let p = 0; p < this._p; p++) {
              const df = bm[p] - b0[p];
              dr2 += df * df;
            }
            const dr = Math.sqrt(dr2);
            if (dr > 0.30) {
              const scA = 0.30 / dr;
              for (let p = 0; p < this._p; p++) {
                bm[p] = clamp(b0[p] + (bm[p] - b0[p]) * scA, -0.92, 0.92);
              }
            }
          }
          this._capGRef(slotE);
        }
      }

      this._slot_utility[slotE] = Math.min(1.5, this._slot_utility[slotE] + 0.08 * eff);
      if (archivedEp.length < 16) {
        archivedEp.push([phiE.slice(), psiE.slice(), slotE, Math.min(1.0, eff)]);
      }
      if (this._is_v20 && eff > 0.18) {
        ltmCandidates.push([entry[7], slotE, entry[8], Math.min(1.5, eff), phiE, psiE]);
      }

      targetVal *= gammaSwr;
      if (bndE) targetVal *= 0.25;
    }

    if (archivedEp.length > 0) {
      if (this._b5_archive.length >= 8) this._b5_archive.shift();
      this._b5_archive.push(archivedEp);
    }

    if (this._is_v20 && ltmCandidates.length > 0) {
      const nc = ltmCandidates.length;
      const picks = Array.from(
        new Set([0, Math.floor(nc / 3), Math.floor((2 * nc) / 3), nc - 1])
      ).sort((a, b) => a - b);
      for (const pidx of picks) {
        const [keyC, modeC, prevC, valC, phiC, psiC] = ltmCandidates[pidx];
        this._storeB5LtmEpisode(keyC, modeC, prevC, valC, phiC, psiC);
      }
    }

    this._plasticity_burn_step += Math.min(burn, 2.0);
    this._applyHomeostaticScaling();
  }

  _applyHomeostaticScaling() {
    let vSq = 0.0;
    for (let k = 0; k < this._d_val; k++) vSq += this._w_val[k] * this._w_val[k];
    const vNorm = Math.sqrt(vSq);
    if (vNorm > 2.2) {
      const s = 2.2 / vNorm;
      for (let k = 0; k < this._d_val; k++) this._w_val[k] *= s;
    }

    const maxN1 = this._is_v20 ? 2.8 : 2.4;
    const maxN2 = this._is_v12 ? 1.90 : 2.4;
    const maxNnet = this._is_v20 ? 3.0 : 2.6;
    for (let j = 0; j < this._n_slots; j++) {
      let s1 = 0.0;
      let s2 = 0.0;
      let sNet = 0.0;
      for (let d = 0; d < this._d_phi; d++) {
        const w1 = this._w_d1[j][d];
        const w2 = this._w_d2[j][d];
        s1 += w1 * w1;
        s2 += w2 * w2;
        const wn = w1 - w2;
        sNet += wn * wn;
      }
      let n1 = Math.sqrt(s1);
      if (n1 > maxN1) {
        const s = maxN1 / n1;
        for (let d = 0; d < this._d_phi; d++) this._w_d1[j][d] *= s;
        n1 = maxN1;
      }
      const n2 = Math.sqrt(s2);
      if (n2 > maxN2) {
        const s = maxN2 / n2;
        for (let d = 0; d < this._d_phi; d++) this._w_d2[j][d] *= s;
      }
      const nNet = Math.sqrt(sNet);
      if (nNet > maxNnet) {
        const s = maxNnet / nNet;
        for (let d = 0; d < this._d_phi; d++) {
          this._w_d1[j][d] *= s;
          this._w_d2[j][d] *= s;
        }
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

    const gTarget = this._wtm_target;
    const rho = 0.07;
    let uGoal;
    if (this._use_rc_actuation) {
      const uRc = this._u_rc;
      const gHat = new Array(this._p).fill(0.0);
      for (let i = 0; i < this._m; i++) {
        const ui = uRc[i];
        const row = this._w_mot[i];
        for (let p = 0; p < this._p; p++) gHat[p] += row[p] * ui;
      }
      for (let step = 0; step < 8; step++) {
        for (let i = 0; i < this._m; i++) {
          const row = this._w_mot[i];
          let cI = rho;
          let curr = -rho * uRc[i];
          for (let p = 0; p < this._p; p++) {
            const wIp = row[p];
            cI += wIp * wIp;
            curr += wIp * (gTarget[p] - gHat[p]);
          }
          const du = (0.72 * curr) / cI;
          uRc[i] += du;
          for (let p = 0; p < this._p; p++) gHat[p] += row[p] * du;
        }
      }
      uGoal = uRc.slice();
    } else {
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

      uGoal = solveLinear(aMat, rhs);
    }
    const cpgAmp = this._plasticity_frozen
      ? 0.0
      : (1.0 - 0.96 * this._mot_conf) * 0.85 + (0.20 - 0.17 * this._policy_conf) * this._ne;
    const uOut = new Array(this._m).fill(0.0);
    for (let i = 0; i < this._m; i++) {
      const raw = this._mot_conf * uGoal[i] + cpgAmp * uCpg[i];
      uOut[i] = clamp(raw * this._power_ceiling, -1.0, 1.0);
    }
    return uOut;
  }

  exportCheckpoint(maxReplay = 512, precision = 'f64', includeOpt = true) {
    return {
      format: 'mvp_full_ckpt_v1',
      version: this.version,
      port_config: {
        num_actuators: this._m,
        num_sensors: this._k,
        num_proprio: this._p,
        dt: this.config.dt,
        seed: this.config.seed,
      },
      rng_state: this._rng._state >>> 0,
      tick: this._tick,
      time: this._time,
      b0a: {
        e_fast: this._e_fast,
        e_slow: this._e_slow,
        h_star: this._h_star,
        m_stress: this._m_stress,
        m_scarcity: this._m_scarcity,
        ultradian_phase: this._ultradian_phase,
        power_ceiling: this._power_ceiling,
        total_absorbed: this._total_absorbed,
        neuropod_events: this._neuropod_events,
      },
      b0b: {
        damage_ema: this._damage_ema,
        strain_ema: this._strain_ema,
        strain_base: this._strain_base,
        sickness: this._sickness,
        sickness_safe_mode: this._sickness_safe_mode,
        process_s: this._process_s,
        process_c: this._process_c,
        internal_circadian: this._internal_circadian,
        sleep_state: this._sleep_state,
        sleep_timer: this._sleep_timer,
        wake_arousal_timer: this._wake_arousal_timer,
        sleep_cycles: this._sleep_cycles,
        shy_events: this._shy_events,
        pruned_slots_total: this._pruned_slots_total,
      },
      b1: {
        s_fast: this._s_fast.slice(),
        s_prev: this._s_prev.slice(),
        s_base: this._s_base.slice(),
        ds: this._ds.slice(),
        s_initialized: this._s_initialized,
        s_mem_med: this._s_mem_med.slice(),
        s_mem_slow: this._s_mem_slow.slice(),
        s_delta_mem: this._s_delta_mem.slice(),
        cpg_phase: this._cpg_phase.slice(),
        u_prev: this._u_prev.slice(),
        u_ema: this._u_ema.slice(),
        u_rc: this._u_rc.slice(),
        w_mot: this._w_mot.map((row) => row.slice()),
        p_mot: this._p_mot.map((row) => row.slice()),
        e_m: this._e_m,
        mot_conf: this._mot_conf,
        w_sens: this._w_sens.map((row) => row.slice()),
        p_sens: this._p_sens.map((row) => row.slice()),
        e_s: this._e_s,
      },
      b2_b3: {
        drive_prev: this._drive_prev,
        drive_now: this._drive_now,
        pain_ema: this._pain_ema,
        v_prev: this._v_prev,
        v_now: this._v_now,
        da: this._da,
        ne: this._ne,
        ach: this._ach,
        serotonin: this._serotonin,
        surprise_ema: this._surprise_ema,
        curve_s_gain: this._curve_s_gain,
        curve_w_dip: this._curve_w_dip,
      },
      b4: {
        w_val: this._w_val.slice(),
        slot_targets: this._slot_targets.map((row) => row.slice()),
        slot_init_targets: this._slot_init_targets.map((row) => row.slice()),
        wtm_target: this._wtm_target.slice(),
        b_blend: this._b_blend.slice(),
        w_d1: this._w_d1.map((row) => row.slice()),
        w_d2: this._w_d2.map((row) => row.slice()),
        slot_utility: this._slot_utility.slice(),
        slot_uses: this._slot_uses.slice(),
        slot_recent_use: this._slot_recent_use.slice(),
        g_ref: this._g_ref.map((mat) => mat.map((row) => row.slice())),
        b6_g_eff: this._b6_g_eff.map((row) => row.slice()),
        b6_ref_weights: this._b6_ref_weights.map(([idx, w]) => [idx, w]),
        b6_active: this._b6_active,
        b6_accum: this._b6_accum,
        b6_target: this._b6_target !== null ? this._b6_target.slice() : null,
        active_slot: this._active_slot,
        policy_conf: this._policy_conf,
        slot_switches: this._slot_switches,
      },
      b6:
        this._b6 !== null
          ? this._b6.exportState(maxReplay, precision, includeOpt)
          : null,
    };
  }

  loadCheckpoint(ckpt, resetEpisodeClock = false) {
    if (!ckpt || ckpt.format !== 'mvp_full_ckpt_v1') {
      throw new Error(`Unsupported checkpoint format: ${ckpt && ckpt.format}`);
    }
    const pc = ckpt.port_config;
    if (
      Number(pc.num_actuators) !== this._m ||
      Number(pc.num_sensors) !== this._k ||
      Number(pc.num_proprio) !== this._p
    ) {
      throw new Error('Checkpoint port_config dimensions do not match organism PortConfig');
    }

    this._rng._state = Number(ckpt.rng_state) >>> 0;
    if (!resetEpisodeClock) {
      this._tick = Number(ckpt.tick);
      this._time = Number(ckpt.time);
    } else {
      this._tick = 0;
      this._time = 0.0;
    }

    const b0a = ckpt.b0a;
    this._e_fast = Number(b0a.e_fast);
    this._e_slow = Number(b0a.e_slow);
    this._h_star = Number(b0a.h_star);
    this._m_stress = Number(b0a.m_stress);
    this._m_scarcity = Number(b0a.m_scarcity);
    this._ultradian_phase = Number(b0a.ultradian_phase);
    this._power_ceiling = Number(b0a.power_ceiling);
    this._total_absorbed = Number(b0a.total_absorbed);
    this._neuropod_events = Number(b0a.neuropod_events);

    const b0b = ckpt.b0b;
    this._damage_ema = Number(b0b.damage_ema);
    this._strain_ema = Number(b0b.strain_ema);
    this._strain_base = Number(b0b.strain_base);
    this._sickness = Number(b0b.sickness);
    this._sickness_safe_mode = Boolean(b0b.sickness_safe_mode);
    this._process_s = Number(b0b.process_s);
    this._process_c = Number(b0b.process_c);
    this._internal_circadian = Number(b0b.internal_circadian);
    this._sleep_state = resetEpisodeClock ? 'WAKE' : String(b0b.sleep_state);
    this._sleep_timer = resetEpisodeClock ? 0.0 : Number(b0b.sleep_timer);
    this._wake_arousal_timer = Number(b0b.wake_arousal_timer);
    this._sleep_cycles = Number(b0b.sleep_cycles);
    this._shy_events = Number(b0b.shy_events);
    this._pruned_slots_total = Number(b0b.pruned_slots_total);

    const b1 = ckpt.b1;
    this._s_fast = b1.s_fast.map(Number);
    this._s_prev = b1.s_prev.map(Number);
    this._s_base = b1.s_base.map(Number);
    this._ds = b1.ds.map(Number);
    this._s_initialized = resetEpisodeClock ? false : Boolean(b1.s_initialized);
    this._s_mem_med = b1.s_mem_med.map(Number);
    this._s_mem_slow = b1.s_mem_slow.map(Number);
    this._s_delta_mem = b1.s_delta_mem.map(Number);
    this._cpg_phase = b1.cpg_phase.map(Number);
    this._u_prev = resetEpisodeClock ? new Array(this._m).fill(0.0) : b1.u_prev.map(Number);
    this._u_ema = resetEpisodeClock ? new Array(this._m).fill(0.0) : b1.u_ema.map(Number);
    this._u_rc = resetEpisodeClock || !b1.u_rc ? new Array(this._m).fill(0.0) : b1.u_rc.map(Number);
    this._w_mot = b1.w_mot.map((row) => row.map(Number));
    this._p_mot = b1.p_mot.map((row) => row.map(Number));
    this._e_m = Number(b1.e_m);
    this._mot_conf = Number(b1.mot_conf);
    this._w_sens = b1.w_sens.map((row) => row.map(Number));
    this._p_sens = b1.p_sens.map((row) => row.map(Number));
    this._e_s = Number(b1.e_s);

    const b23 = ckpt.b2_b3;
    this._drive_prev = Number(b23.drive_prev);
    this._drive_now = Number(b23.drive_now);
    this._pain_ema = resetEpisodeClock ? 0.0 : Number(b23.pain_ema);
    this._recoil_timer = 0.0;
    this._v_prev = Number(b23.v_prev);
    this._v_now = Number(b23.v_now);
    this._da = Number(b23.da);
    this._ne = Number(b23.ne);
    this._ach = Number(b23.ach);
    this._serotonin = Number(b23.serotonin);
    this._surprise_ema = Number(b23.surprise_ema);
    this._curve_s_gain = Number(b23.curve_s_gain);
    this._curve_w_dip = Number(b23.curve_w_dip);

    const b4 = ckpt.b4;
    this._w_val = b4.w_val.map(Number);
    this._slot_targets = b4.slot_targets.map((row) => row.map(Number));
    this._slot_init_targets = b4.slot_init_targets.map((row) => row.map(Number));
    this._wtm_target = b4.wtm_target.map(Number);
    this._b_blend = b4.b_blend.map(Number);
    this._w_d1 = b4.w_d1.map((row) => row.map(Number));
    this._w_d2 = b4.w_d2.map((row) => row.map(Number));
    this._slot_utility = b4.slot_utility.map(Number);
    this._slot_uses = b4.slot_uses.map(Number);
    this._slot_recent_use = b4.slot_recent_use.map(Number);
    if (b4.g_ref && b4.g_ref.length) {
      this._g_ref = b4.g_ref.map((mat) => mat.map((row) => row.map(Number)));
    }
    if (b4.b6_g_eff && b4.b6_g_eff.length) {
      this._b6_g_eff = b4.b6_g_eff.map((row) => row.map(Number));
    }
    this._b6_ref_weights = (b4.b6_ref_weights || [[0, 1.0]]).map(([idx, w]) => [
      Number(idx),
      Number(w),
    ]);
    this._b6_active = Boolean(b4.b6_active);
    this._b6_accum = resetEpisodeClock ? 0.0 : Number(b4.b6_accum);
    this._b6_target = b4.b6_target !== null && b4.b6_target !== undefined ? b4.b6_target.map(Number) : null;
    this._b6_prev_target = this._b6_target !== null ? this._b6_target.slice() : null;
    this._active_slot = Number(b4.active_slot);
    this._policy_conf = Number(b4.policy_conf);
    this._slot_switches = Number(b4.slot_switches);

    if (this._b6 !== null && ckpt.b6) {
      this._b6.loadState(ckpt.b6);
      this._b6.plasticityFrozen = this._plasticity_frozen;
      if (resetEpisodeClock) {
        this._e_fast = Math.max(0.72, this._e_fast);
        this._e_slow = Math.max(0.78, this._e_slow);
        this._process_s = 0.05;
      }
    }
  }
}

