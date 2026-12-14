/**
 * Exact 1-to-1 ES Module JavaScript port of organism/python/block6_cortex.py.
 * Optional Continually Plastic Cortico-Hippocampal World Model & Continuous Planner (Block 6).
 *
 * Uses Float64Array + bit-exact Mulberry32 (prng.js) to achieve < 1e-9 cross-language
 * numerical parity with organism/python/block6_cortex.py across v3.0 and v3.1.
 *
 * Enforces INV-01 (Zero-Oracle), INV-02 (Arbitrary K, P), INV-03 (Latent Setpoints),
 * INV-05 (Grounded Caloric Verification), INV-06 (Optional Removable), INV-07 (Sleep Renewal).
 */

import { Mulberry32 } from './prng.js';

function clampScalar(x, lo, hi) {
  if (x < lo) return lo;
  if (x > hi) return hi;
  return x;
}

function bytesToBase64(bytes) {
  if (typeof Buffer !== 'undefined') {
    return Buffer.from(bytes.buffer, bytes.byteOffset, bytes.byteLength).toString('base64');
  }
  let bin = '';
  const chunk = 0x8000;
  for (let i = 0; i < bytes.length; i += chunk) {
    bin += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
  }
  return btoa(bin);
}

function base64ToBytes(b64) {
  if (typeof Buffer !== 'undefined') {
    const buf = Buffer.from(b64, 'base64');
    return new Uint8Array(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength));
  }
  const bin = atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

function packTypedArray(arr, shape, precision = 'f64', isBool = false) {
  if (isBool || arr instanceof Uint8Array) {
    const u8 = arr instanceof Uint8Array ? arr : Uint8Array.from(arr);
    return { dt: 'u8', sh: shape.slice(), b64: bytesToBase64(u8) };
  }
  if (precision === 'f32') {
    const f32 = new Float32Array(arr);
    const bytes = new Uint8Array(f32.buffer, f32.byteOffset, f32.byteLength);
    return { dt: 'f32', sh: shape.slice(), b64: bytesToBase64(bytes) };
  }
  const f64 = arr instanceof Float64Array ? arr : Float64Array.from(arr);
  const bytes = new Uint8Array(f64.buffer, f64.byteOffset, f64.byteLength);
  return { dt: 'f64', sh: shape.slice(), b64: bytesToBase64(bytes) };
}

function unpackTypedArray(payload, asUint8 = false) {
  const bytes = base64ToBytes(payload.b64);
  const dt = payload.dt;
  if (asUint8 || dt === 'u8') {
    return new Uint8Array(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  }
  if (dt === 'f32') {
    const f32 = new Float32Array(bytes.buffer, bytes.byteOffset, bytes.byteLength / 4);
    const out = new Float64Array(f32.length);
    for (let i = 0; i < f32.length; i++) out[i] = f32[i];
    return out;
  }
  return new Float64Array(bytes.buffer, bytes.byteOffset, bytes.byteLength / 8);
}

export class Block6RNG {
  constructor(seed) {
    this._m = new Mulberry32(seed >>> 0);
  }

  random() {
    return this._m.nextFloat();
  }

  standardNormal(n) {
    const out = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      out[i] = this._m.gaussian();
    }
    return out;
  }

  uniformScalar(low, high) {
    return low + (high - low) * this._m.nextFloat();
  }

  uniformArray(low, high, n) {
    const out = new Float64Array(n);
    const span = high - low;
    for (let i = 0; i < n; i++) {
      out[i] = low + span * this._m.nextFloat();
    }
    return out;
  }

  integersScalar(low, high) {
    const span = high - low;
    let r = Math.floor(this._m.nextFloat() * span);
    if (r >= span) r = span - 1;
    return low + r;
  }

  integersArray(low, high, n) {
    const out = new Int32Array(n);
    const span = high - low;
    for (let i = 0; i < n; i++) {
      let r = Math.floor(this._m.nextFloat() * span);
      if (r >= span) r = span - 1;
      out[i] = low + r;
    }
    return out;
  }
}

function huberGrad(pred, target, delta = 1.0) {
  const n = pred.length;
  const invN = 1.0 / n;
  const grad = new Float64Array(n);
  let sumLoss = 0.0;
  for (let i = 0; i < n; i++) {
    const err = pred[i] - target[i];
    const absE = Math.abs(err);
    const quad = absE < delta ? absE : delta;
    sumLoss += 0.5 * quad * quad + delta * (absE - quad);
    grad[i] = clampScalar(err, -delta, delta) * invN;
  }
  return { loss: sumLoss * invN, grad };
}

class AdamLinear {
  constructor(inDim, outDim, rng, scale = null, wd = 1e-4) {
    this.inDim = inDim;
    this.outDim = outDim;
    this.wd = wd;
    const s = scale !== null ? scale : 1.0 / Math.sqrt(Math.max(1, inDim));
    const nW = inDim * outDim;
    this.w = rng.standardNormal(nW);
    for (let i = 0; i < nW; i++) this.w[i] *= s;
    this.b = new Float64Array(outDim);
    this.mw = new Float64Array(nW);
    this.vw = new Float64Array(nW);
    this.mb = new Float64Array(outDim);
    this.vb = new Float64Array(outDim);
    this.stepCount = 0;
    this._lastX = null;
    this._lastBs = 0;
  }

  forward(x, bs, cache = false) {
    if (cache) {
      this._lastX = x;
      this._lastBs = bs;
    }
    const inD = this.inDim;
    const outD = this.outDim;
    const w = this.w;
    const b = this.b;
    const y = new Float64Array(bs * outD);
    for (let r = 0; r < bs; r++) {
      const xOff = r * inD;
      const yOff = r * outD;
      for (let c = 0; c < outD; c++) {
        y[yOff + c] = b[c];
      }
      for (let k = 0; k < inD; k++) {
        const xrk = x[xOff + k];
        if (xrk === 0.0) continue;
        const wOff = k * outD;
        for (let c = 0; c < outD; c++) {
          y[yOff + c] += xrk * w[wOff + c];
        }
      }
    }
    return y;
  }

  backward(gradOut) {
    const x = this._lastX;
    const bs = this._lastBs;
    const inD = this.inDim;
    const outD = this.outDim;
    const w = this.w;
    const gw = new Float64Array(inD * outD);
    const gb = new Float64Array(outD);
    const gx = new Float64Array(bs * inD);

    for (let r = 0; r < bs; r++) {
      const xOff = r * inD;
      const gOff = r * outD;
      for (let c = 0; c < outD; c++) {
        gb[c] += gradOut[gOff + c];
      }
      for (let k = 0; k < inD; k++) {
        const xrk = x[xOff + k];
        const wOff = k * outD;
        let gxSum = 0.0;
        for (let c = 0; c < outD; c++) {
          const grc = gradOut[gOff + c];
          gw[wOff + c] += xrk * grc;
          gxSum += grc * w[wOff + c];
        }
        gx[xOff + k] = gxSum;
      }
    }
    return { gx, gw, gb };
  }

  applyAdam(gw, gb, lr, clipNorm = 3.0) {
    this.stepCount += 1;
    const nW = gw.length;
    const nB = gb.length;
    let sumSq = 1e-12;
    for (let i = 0; i < nW; i++) sumSq += gw[i] * gw[i];
    for (let i = 0; i < nB; i++) sumSq += gb[i] * gb[i];
    const gnorm = Math.sqrt(sumSq);
    const sc = gnorm > clipNorm ? clipNorm / gnorm : 1.0;

    const b1 = 0.9;
    const b2 = 0.999;
    const omb1 = 1.0 - b1;
    const omb2 = 1.0 - b2;
    const eps = 1e-7;
    const bc1 = 1.0 - Math.pow(0.9, this.stepCount);
    const bc2 = 1.0 - Math.pow(0.999, this.stepCount);
    const invBc1 = 1.0 / bc1;
    const invBc2 = 1.0 / bc2;
    const decay = this.wd > 0.0 ? 1.0 - lr * this.wd : 1.0;

    const w = this.w;
    const mw = this.mw;
    const vw = this.vw;
    for (let i = 0; i < nW; i++) {
      const g = gw[i] * sc;
      const m = b1 * mw[i] + omb1 * g;
      const v = b2 * vw[i] + omb2 * g * g;
      mw[i] = m;
      vw[i] = v;
      w[i] = w[i] * decay - (lr * (m * invBc1)) / (Math.sqrt(v * invBc2) + eps);
    }

    const b = this.b;
    const mb = this.mb;
    const vb = this.vb;
    for (let i = 0; i < nB; i++) {
      const g = gb[i] * sc;
      const m = b1 * mb[i] + omb1 * g;
      const v = b2 * vb[i] + omb2 * g * g;
      mb[i] = m;
      vb[i] = v;
      b[i] -= (lr * (m * invBc1)) / (Math.sqrt(v * invBc2) + eps);
    }
  }

  copyFrom(other, tau = 1.0) {
    if (tau >= 1.0) {
      this.w.set(other.w);
      this.b.set(other.b);
    } else {
      const omt = 1.0 - tau;
      for (let i = 0; i < this.w.length; i++) {
        this.w[i] = omt * this.w[i] + tau * other.w[i];
      }
      for (let i = 0; i < this.b.length; i++) {
        this.b[i] = omt * this.b[i] + tau * other.b[i];
      }
    }
  }

  shrink(factor) {
    const w = this.w;
    for (let i = 0; i < w.length; i++) w[i] *= factor;
  }

  exportState(precision = 'f64', includeOpt = true) {
    const out = {
      w: packTypedArray(this.w, [this.inDim, this.outDim], precision),
      b: packTypedArray(this.b, [this.outDim], precision),
      step_count: this.stepCount,
    };
    if (includeOpt) {
      out.mw = packTypedArray(this.mw, [this.inDim, this.outDim], precision);
      out.vw = packTypedArray(this.vw, [this.inDim, this.outDim], precision);
      out.mb = packTypedArray(this.mb, [this.outDim], precision);
      out.vb = packTypedArray(this.vb, [this.outDim], precision);
    }
    return out;
  }

  loadState(st) {
    this.w.set(unpackTypedArray(st.w));
    this.b.set(unpackTypedArray(st.b));
    this.stepCount = Number(st.step_count || 0);
    if (st.mw) {
      this.mw.set(unpackTypedArray(st.mw));
      this.vw.set(unpackTypedArray(st.vw));
      this.mb.set(unpackTypedArray(st.mb));
      this.vb.set(unpackTypedArray(st.vb));
    } else {
      this.mw.fill(0.0);
      this.vw.fill(0.0);
      this.mb.fill(0.0);
      this.vb.fill(0.0);
      this.stepCount = 0;
    }
  }
}

export class MLP {
  constructor(inDim, h1Dim, h2Dim, outDim, rng, outScale = null, wd = 1e-4) {
    this.l1 = new AdamLinear(inDim, h1Dim, rng, null, wd);
    this.l2 = new AdamLinear(h1Dim, h2Dim, rng, null, wd);
    this.l3 = new AdamLinear(
      h2Dim,
      outDim,
      rng,
      outScale !== null ? outScale : 0.35 / Math.sqrt(Math.max(1, h2Dim)),
      wd
    );
    this.h1Ema = new Float64Array(h1Dim);
    this.h1Ema.fill(0.25);
    this.h2Ema = new Float64Array(h2Dim);
    this.h2Ema.fill(0.25);
    this._lastH1 = null;
    this._lastH2 = null;
  }

  forward(x, bs, cache = false) {
    const z1 = this.l1.forward(x, bs, cache);
    const h1 = new Float64Array(z1.length);
    for (let i = 0; i < z1.length; i++) h1[i] = Math.tanh(z1[i]);
    const z2 = this.l2.forward(h1, bs, cache);
    const h2 = new Float64Array(z2.length);
    for (let i = 0; i < z2.length; i++) h2[i] = Math.tanh(z2[i]);

    if (cache) {
      this._lastH1 = h1;
      this._lastH2 = h2;
      const d1 = this.l1.outDim;
      const d2 = this.l2.outDim;
      const invBs = 1.0 / bs;
      for (let j = 0; j < d1; j++) {
        let s = 0.0;
        for (let r = 0; r < bs; r++) s += Math.abs(h1[r * d1 + j]);
        this.h1Ema[j] = 0.985 * this.h1Ema[j] + 0.015 * (s * invBs);
      }
      for (let j = 0; j < d2; j++) {
        let s = 0.0;
        for (let r = 0; r < bs; r++) s += Math.abs(h2[r * d2 + j]);
        this.h2Ema[j] = 0.985 * this.h2Ema[j] + 0.015 * (s * invBs);
      }
    }
    return this.l3.forward(h2, bs, cache);
  }

  backward(gradOut) {
    const { gx: gh2, gw: gw3, gb: gb3 } = this.l3.backward(gradOut);
    const h2 = this._lastH2;
    const gz2 = new Float64Array(gh2.length);
    for (let i = 0; i < gh2.length; i++) gz2[i] = gh2[i] * (1.0 - h2[i] * h2[i]);
    const { gx: gh1, gw: gw2, gb: gb2 } = this.l2.backward(gz2);
    const h1 = this._lastH1;
    const gz1 = new Float64Array(gh1.length);
    for (let i = 0; i < gh1.length; i++) gz1[i] = gh1[i] * (1.0 - h1[i] * h1[i]);
    const { gx, gw: gw1, gb: gb1 } = this.l1.backward(gz1);
    return { gx, grads: { gw1, gb1, gw2, gb2, gw3, gb3 } };
  }

  stepGrads(grads, lr) {
    this.l3.applyAdam(grads.gw3, grads.gb3, lr);
    this.l2.applyAdam(grads.gw2, grads.gb2, lr);
    this.l1.applyAdam(grads.gw1, grads.gb1, lr);
  }

  backwardAndStep(gradOut, lr) {
    const { gx, grads } = this.backward(gradOut);
    this.stepGrads(grads, lr);
    return gx;
  }

  copyFrom(other, tau = 1.0) {
    this.l1.copyFrom(other.l1, tau);
    this.l2.copyFrom(other.l2, tau);
    this.l3.copyFrom(other.l3, tau);
  }

  sleepHygiene(rng, shrinkFactor = 0.9985) {
    this.l1.shrink(shrinkFactor);
    this.l2.shrink(shrinkFactor);
    this.l3.shrink(shrinkFactor);
    let recycled = 0;
    const layers = [
      [this.h1Ema, this.l1, this.l2],
      [this.h2Ema, this.l2, this.l3],
    ];
    for (const [ema, prevL, nextL] of layers) {
      const dormant = [];
      for (let j = 0; j < ema.length; j++) {
        if (ema[j] < 0.015) dormant.push(j);
      }
      if (dormant.length > 0) {
        const sIn = 1.0 / Math.sqrt(Math.max(1, prevL.inDim));
        const limit = Math.min(2, dormant.length);
        for (let di = 0; di < limit; di++) {
          const idx = dormant[di];
          const newCol = rng.standardNormal(prevL.inDim);
          for (let r = 0; r < prevL.inDim; r++) {
            const pos = r * prevL.outDim + idx;
            prevL.w[pos] = newCol[r] * sIn;
            prevL.mw[pos] = 0.0;
            prevL.vw[pos] = 0.0;
          }
          prevL.b[idx] = 0.0;
          prevL.mb[idx] = 0.0;
          prevL.vb[idx] = 0.0;
          const nextRowOff = idx * nextL.outDim;
          for (let c = 0; c < nextL.outDim; c++) {
            nextL.w[nextRowOff + c] = 0.0;
            nextL.mw[nextRowOff + c] = 0.0;
            nextL.vw[nextRowOff + c] = 0.0;
          }
          ema[idx] = 0.25;
          recycled += 1;
        }
      }
    }
    return recycled;
  }

  exportState(precision = 'f64', includeOpt = true) {
    return {
      l1: this.l1.exportState(precision, includeOpt),
      l2: this.l2.exportState(precision, includeOpt),
      l3: this.l3.exportState(precision, includeOpt),
      h1_ema: packTypedArray(this.h1Ema, [this.h1Ema.length], precision),
      h2_ema: packTypedArray(this.h2Ema, [this.h2Ema.length], precision),
    };
  }

  loadState(st) {
    this.l1.loadState(st.l1);
    this.l2.loadState(st.l2);
    this.l3.loadState(st.l3);
    this.h1Ema.set(unpackTypedArray(st.h1_ema));
    this.h2Ema.set(unpackTypedArray(st.h2_ema));
  }
}

class ResidualValueNet {
  constructor(dX, kSensors, hDim, rng) {
    this.dX = dX;
    this.k = kSensors;
    this.lin = new AdamLinear(kSensors, 1, rng, 0.05, 2e-4);
    this.mlp = new MLP(dX, hDim, hDim, 1, rng, 0.08, 2e-4);
  }

  forward(x, bs, cache = false) {
    const sSlice = new Float64Array(bs * this.k);
    for (let r = 0; r < bs; r++) {
      const src = r * this.dX;
      const dst = r * this.k;
      for (let j = 0; j < this.k; j++) sSlice[dst + j] = x[src + j];
    }
    const yLin = this.lin.forward(sSlice, bs, cache);
    const yMlp = this.mlp.forward(x, bs, cache);
    const out = new Float64Array(bs);
    for (let r = 0; r < bs; r++) out[r] = yLin[r] + yMlp[r];
    return out;
  }

  backwardAndStep(gradOut, lrLin, lrMlp) {
    const { gw: gwL, gb: gbL } = this.lin.backward(gradOut);
    this.lin.applyAdam(gwL, gbL, lrLin);
    this.mlp.backwardAndStep(gradOut, lrMlp);
  }

  copyFrom(other, tau = 1.0) {
    this.lin.copyFrom(other.lin, tau);
    this.mlp.copyFrom(other.mlp, tau);
  }

  sleepHygiene(rng, shrinkFactor = 0.9985) {
    this.lin.shrink(shrinkFactor);
    return this.mlp.sleepHygiene(rng, shrinkFactor);
  }

  exportState(precision = 'f64', includeOpt = true) {
    return {
      lin: this.lin.exportState(precision, includeOpt),
      mlp: this.mlp.exportState(precision, includeOpt),
    };
  }

  loadState(st) {
    this.lin.loadState(st.lin);
    this.mlp.loadState(st.mlp);
  }
}

export class Block6Cortex {
  constructor({
    numSensors,
    numProprio,
    nModes = 24,
    pairs = null,
    seed = 101,
    hiddenDim = 64,
    replayCapacity = 24000,
    smoothAlliesthesia = true,
    anticipationV32 = false,
  }) {
    this.ACT_SCALE = 0.92;
    this.LOG_STD_MIN = -2.6;
    this.LOG_STD_MAX = 0.0;
    this.DS_SCALE = 8.0;
    this.GAMMA = 0.95;
    this.GAMMA_SLOW = 0.994;
    this.TD_LAMBDA = 0.85;
    this.DWELL_TAUS = [1.5, 5.0, 16.0];

    this.k = numSensors;
    this.p = numProprio;
    this.nModes = nModes;
    this.smoothAlliesthesia = smoothAlliesthesia;
    this.anticipationV32 = anticipationV32;

    let resolvedPairs = pairs;
    if (resolvedPairs === null || resolvedPairs === undefined) {
      resolvedPairs = [];
      for (let stride = 1; stride < numSensors; stride++) {
        for (let i = 0; i < numSensors - stride; i++) {
          if (resolvedPairs.length < 18) resolvedPairs.push([i, i + stride]);
        }
      }
    }
    this._pairs = resolvedPairs.map((pr) => [pr[0], pr[1]]);
    this.nPairs = this._pairs.length;
    this._pairI = new Int32Array(this.nPairs);
    this._pairJ = new Int32Array(this.nPairs);
    for (let i = 0; i < this.nPairs; i++) {
      this._pairI[i] = this._pairs[i][0];
      this._pairJ[i] = this._pairs[i][1];
    }

    this.dX = 3 * numSensors + this.nPairs + numProprio + 2 + (anticipationV32 ? 4 : 0);
    this.hDim = hiddenDim;
    this.rng = new Block6RNG((seed + 6001) >>> 0);

    // 1. Squashed-Gaussian Continuous Actor
    this.actor = new MLP(this.dX, hiddenDim, hiddenDim, 2 * this.p, this.rng, 0.10);
    this.logAlpha = Math.log(0.025);
    this.mAlpha = 0.0;
    this.vAlpha = 0.0;
    this.alphaStep = 0;
    this.baseTargetEntropy = -0.55 * this.p;

    // 2. Linear-Skip State Value V(x) + Polyak Target
    this.vNet = new ResidualValueNet(this.dX, this.k, hiddenDim, this.rng);
    this.vTgt = new ResidualValueNet(this.dX, this.k, hiddenDim, this.rng);
    this.vTgt.copyFrom(this.vNet, 1.0);

    // 3. Twin 1-Step Critics Q1, Q2
    const qIn = this.dX + this.p;
    this.q1 = new MLP(qIn, hiddenDim, hiddenDim, 1, this.rng, 0.12);
    this.q2 = new MLP(qIn, hiddenDim, hiddenDim, 1, this.rng, 0.12);

    // 4. 2-Member Dynamics + Reward Ensemble
    const dynOut = this.k + this.p + 1;
    this.dyn1 = new MLP(qIn, 56, 56, dynOut, this.rng, 0.18);
    this.dyn2 = new MLP(qIn, 56, 56, dynOut, this.rng, 0.18);

    // 5. GCSL / HER Goal-Reaching Policy
    const gcslIn = 3 * this.k + this.p;
    this.gcsl = new MLP(gcslIn, 48, 48, this.p, this.rng, 0.15);

    // 5b. v3.2 5-HT Serotonin-Modulated Differential Anticipatory Critic (H_slow + Q_slow)
    this.vSlow = null;
    this.vSlowTgt = null;
    this.qSlow = null;
    this.rBar = 0.0;
    if (anticipationV32) {
      this.vSlow = new ResidualValueNet(this.dX, this.k, hiddenDim, this.rng);
      const h1 = this.vSlow.mlp.l1.outDim;
      for (let r = this.dX - 4; r < this.dX; r++) {
        const off = r * h1;
        for (let c = 0; c < h1; c++) this.vSlow.mlp.l1.w[off + c] *= 0.05;
      }
      this.vSlowTgt = new ResidualValueNet(this.dX, this.k, hiddenDim, this.rng);
      this.vSlowTgt.copyFrom(this.vSlow, 1.0);
      this.qSlow = new MLP(qIn, hiddenDim, hiddenDim, 1, this.rng, 0.12);
    }

    // 6. Preallocated Ring Replay Buffer
    this.cap = replayCapacity;
    this.bufX = new Float64Array(this.cap * this.dX);
    this.bufS = new Float64Array(this.cap * this.k);
    this.bufP = new Float64Array(this.cap * this.p);
    this.bufXn = new Float64Array(this.cap * this.dX);
    this.bufSn = new Float64Array(this.cap * this.k);
    this.bufPn = new Float64Array(this.cap * this.p);
    this.bufA = new Float64Array(this.cap * this.p);
    this.bufR = new Float64Array(this.cap);
    this.bufDelayed = new Float64Array(this.cap);
    this.bufCredit = new Float64Array(this.cap);
    this.bufDone = new Uint8Array(this.cap);
    this.bufTime = new Float64Array(this.cap);
    this.bufPtr = 0;
    this.bufSize = 0;
    this.totalMacroSteps = 0;
    this.posIndices = [];

    // 7. Frontier Goal Archive
    this.frontierCap = 64;
    this.frontierG = new Float64Array(this.frontierCap * this.k);
    this.frontierVisits = new Float64Array(this.frontierCap);
    this.frontierRare = new Float64Array(this.frontierCap);
    this.frontierYield = new Float64Array(this.frontierCap);
    this.frontierCount = 0;
    this.recentFrontiers = [];
    this.activeGoalIdx = -1;
    this.activeGoalTimer = 0.0;
    this.frontierGoalsReached = 0;

    // 8. Multi-Minute Salient Macro-Event Log
    this.eventLog = [];
    this.eventLogCap = 512;
    this.meanMealCredit = 0.0;
    this.mealCount = 0;
    this.lastMealTime = -999.0;
    this.delayedCreditLinks = 0;

    // 9. Correlated OU Exploration
    this._ouNoise = new Float64Array(this.p);
    this._ouSweep = new Float64Array(this.p);
    this._sweepTimer = 0.0;

    // Step tracking & stasis detector
    this._hasPrev = false;
    this._prevX = null;
    this._prevS = null;
    this._prevP = null;
    this._prevA = null;
    this._dwellAnchorS = null;
    this._dwellTime = 0.0;
    this._stateAnchorS = null;
    this._stateDwellSec = 0.0;
    this._noCreditTime = 0.0;
    this._macroElapsed = 0.0;
    this._macroCreditAcc = 0.0;
    this._macroStoredAcc = 0.0;
    this._macroDriveDropAcc = 0.0;
    this._macroPainAcc = 0.0;

    // Diagnostics
    this.lastAction = new Float64Array(this.p);
    this.lastVEst = 0.0;
    this.lastVSlowEst = 0.0;
    this.lastP5ht = 0.0;
    this.lastAnticipating = false;
    this.lastTdError = 0.0;
    this.lastTdSlow = 0.0;
    this.lastEpistemic = 0.0;
    this.lastWmLoss = 0.5;
    this.lastQLoss = 0.0;
    this.lastVLoss = 0.0;
    this.lastActorLoss = 0.0;
    this.lastGcslLoss = 0.0;
    this.totalUpdates = 0;
    this.recycledUnitsTotal = 0;
    this.plasticityFrozen = false;
  }

  get alpha() {
    return Math.exp(this.logAlpha);
  }

  isReady() {
    return (
      this.totalUpdates >= 40 &&
      ((this.bufSize >= 220 && this.posIndices.length >= 5) ||
        this.bufSize >= 450 ||
        this.totalMacroSteps >= 450)
    );
  }

  _computePatienceGate(serotonin, eFast, eSlow) {
    const safeF = clampScalar((eFast - 0.25) / 0.30, 0.0, 1.0);
    const safeS = clampScalar((eSlow - 0.18) / 0.28, 0.0, 1.0);
    return clampScalar(Number(serotonin) * safeF * safeS, 0.0, 1.0);
  }

  _computeContrastBatch(s, bs) {
    const nP = this.nPairs;
    const out = new Float64Array(bs * nP);
    if (nP === 0) return out;
    const k = this.k;
    const pI = this._pairI;
    const pJ = this._pairJ;
    for (let r = 0; r < bs; r++) {
      const sOff = r * k;
      const oOff = r * nP;
      for (let m = 0; m < nP; m++) {
        const si = s[sOff + pI[m]];
        const sj = s[sOff + pJ[m]];
        const ai = Math.abs(si);
        const aj = Math.abs(sj);
        const denom = ai + aj + 0.012;
        const contrast = Math.tanh((18.0 * (si - sj)) / denom);
        const gateD = ai + aj + 0.02;
        const coact = (4.0 * ai * aj) / (gateD * gateD);
        out[oOff + m] = contrast * coact;
      }
    }
    return out;
  }

  buildInput(sFast, sMemMed, sMemSlow, sDeltaMem, proprio, eFast, eSlow, hStar, p5ht = 0.0) {
    const arr = new Float64Array(this.dX);
    const k = this.k;
    const nP = this.nPairs;
    const p = this.p;
    const sArr = new Float64Array(k);
    for (let j = 0; j < k; j++) {
      sArr[j] = sFast[j];
      arr[j] = sFast[j];
      arr[k + j] = sDeltaMem[j];
      if (this._prevS !== null) {
        arr[2 * k + j] = Math.tanh(5.0 * (sFast[j] - this._prevS[j]));
      } else {
        arr[2 * k + j] = 0.0;
      }
    }
    if (nP > 0) {
      const c = this._computeContrastBatch(sArr, 1);
      for (let m = 0; m < nP; m++) arr[3 * k + m] = c[m];
    }
    const off = 3 * k + nP;
    for (let j = 0; j < p; j++) arr[off + j] = proprio[j];
    arr[off + p] = clampScalar(hStar - eFast, -0.5, 1.0);
    arr[off + p + 1] = clampScalar(hStar - eSlow, -0.5, 1.0);
    if (this.anticipationV32) {
      const dw = this._stateDwellSec;
      arr[off + p + 2] = 1.0 - Math.exp(-dw / this.DWELL_TAUS[0]);
      arr[off + p + 3] = 1.0 - Math.exp(-dw / this.DWELL_TAUS[1]);
      arr[off + p + 4] = 1.0 - Math.exp(-dw / this.DWELL_TAUS[2]);
      arr[off + p + 5] = p5ht;
    }
    return arr;
  }

  _actorSample(x, bs, cache = false, deterministic = false) {
    const raw = this.actor.forward(x, bs, cache);
    const p = this.p;
    const twoP = 2 * p;
    const mu = new Float64Array(bs * p);
    const std = new Float64Array(bs * p);
    const tLs = new Float64Array(bs * p);
    const logStd = new Float64Array(bs * p);
    const halfSpan = 0.5 * (this.LOG_STD_MAX - this.LOG_STD_MIN);
    const mid = 0.5 * (this.LOG_STD_MAX + this.LOG_STD_MIN);

    for (let r = 0; r < bs; r++) {
      const rawOff = r * twoP;
      const pOff = r * p;
      for (let j = 0; j < p; j++) {
        mu[pOff + j] = raw[rawOff + j];
        const tl = Math.tanh(raw[rawOff + p + j]);
        tLs[pOff + j] = tl;
        const ls = mid + halfSpan * tl;
        logStd[pOff + j] = ls;
        std[pOff + j] = Math.exp(ls);
      }
    }

    const eps = deterministic ? new Float64Array(bs * p) : this.rng.standardNormal(bs * p);
    const th = new Float64Array(bs * p);
    const act = new Float64Array(bs * p);
    const logProb = new Float64Array(bs);
    const log2Pi = Math.log(2.0 * Math.PI);

    for (let r = 0; r < bs; r++) {
      const pOff = r * p;
      let lp = 0.0;
      for (let j = 0; j < p; j++) {
        const idx = pOff + j;
        const u = mu[idx] + std[idx] * eps[idx];
        const t = Math.tanh(u);
        th[idx] = t;
        act[idx] = this.ACT_SCALE * t;
        lp +=
          -0.5 * (eps[idx] * eps[idx] + 2.0 * logStd[idx] + log2Pi) -
          Math.log(1.0 - t * t + 1e-6);
      }
      logProb[r] = lp;
    }
    return { act, logProb, mu, std, eps, th, tLs };
  }

  _actorMean(x, bs) {
    const raw = this.actor.forward(x, bs, false);
    const p = this.p;
    const twoP = 2 * p;
    const out = new Float64Array(bs * p);
    for (let r = 0; r < bs; r++) {
      const rawOff = r * twoP;
      const oOff = r * p;
      for (let j = 0; j < p; j++) {
        out[oOff + j] = this.ACT_SCALE * Math.tanh(raw[rawOff + j]);
      }
    }
    return out;
  }

  _concatXA(x, a, bs) {
    const dX = this.dX;
    const p = this.p;
    const qIn = dX + p;
    const xa = new Float64Array(bs * qIn);
    for (let r = 0; r < bs; r++) {
      const xOff = r * dX;
      const aOff = r * p;
      const oOff = r * qIn;
      for (let j = 0; j < dX; j++) xa[oOff + j] = x[xOff + j];
      for (let j = 0; j < p; j++) xa[oOff + dX + j] = a[aOff + j];
    }
    return xa;
  }

  _imagineStep(x, a, bs) {
    const xa = this._concatXA(x, a, bs);
    const p1 = this.dyn1.forward(xa, bs, false);
    const p2 = this.dyn2.forward(xa, bs, false);
    const k = this.k;
    const nP = this.nPairs;
    const p = this.p;
    const dX = this.dX;
    const dynOut = k + p + 1;
    const kp = k + p;
    const invKp = 1.0 / kp;

    const xNext = new Float64Array(x);
    const sNext = new Float64Array(bs * k);
    const rHat = new Float64Array(bs);
    const uEpi = new Float64Array(bs);

    for (let r = 0; r < bs; r++) {
      const pOff = r * dynOut;
      const xOff = r * dX;
      const sOff = r * k;

      let disSq = 0.0;
      for (let j = 0; j < kp; j++) {
        const df = p1[pOff + j] - p2[pOff + j];
        disSq += df * df;
      }
      const dis = Math.sqrt(disSq * invKp + 1e-8);
      uEpi[r] = Math.min(0.45, dis * 0.85);

      const pmR = 0.5 * (p1[pOff + kp] + p2[pOff + kp]);
      rHat[r] = clampScalar(pmR, -0.2, 6.0);

      let maxDs = 0.0;
      for (let j = 0; j < k; j++) {
        const pmS = 0.5 * (p1[pOff + j] + p2[pOff + j]);
        const dsHat = clampScalar(pmS / this.DS_SCALE, -0.8, 0.8);
        const absDs = Math.abs(dsHat);
        if (absDs > maxDs) maxDs = absDs;
        const sn = clampScalar(x[xOff + j] + dsHat, 0.0, 1.2);
        sNext[sOff + j] = sn;
        xNext[xOff + j] = sn;
        xNext[xOff + k + j] = Math.tanh(0.92 * x[xOff + k + j] + 3.6 * dsHat);
        xNext[xOff + 2 * k + j] = Math.tanh(5.0 * dsHat);
      }
      const off = 3 * k + nP;
      for (let j = 0; j < p; j++) {
        const pmP = 0.5 * (p1[pOff + k + j] + p2[pOff + k + j]);
        const dpHat = clampScalar(pmP, -1.2, 1.2);
        xNext[xOff + off + j] = clampScalar(x[xOff + off + j] + dpHat, -1.0, 1.0);
      }
      if (this.anticipationV32) {
        const stayFrac = clampScalar(1.0 - maxDs / 0.14, 0.0, 1.0);
        for (let ti = 0; ti < 3; ti++) {
          const col = off + p + 2 + ti;
          const dec = Math.exp(-0.18 / this.DWELL_TAUS[ti]);
          const curVal = x[xOff + col];
          const adv = 1.0 - (1.0 - curVal) * dec;
          xNext[xOff + col] = stayFrac * adv + (1.0 - stayFrac) * (curVal * 0.25);
        }
      }
    }

    if (nP > 0) {
      const cBatch = this._computeContrastBatch(sNext, bs);
      for (let r = 0; r < bs; r++) {
        const xOff = r * dX + 3 * k;
        const cOff = r * nP;
        for (let m = 0; m < nP; m++) xNext[xOff + m] = cBatch[cOff + m];
      }
    }
    return { xNext, rHat, uEpi };
  }

  _predictEpistemic(x, a, bs) {
    const xa = this._concatXA(x, a, bs);
    const p1 = this.dyn1.forward(xa, bs, false);
    const p2 = this.dyn2.forward(xa, bs, false);
    const kp = this.k + this.p;
    const dynOut = kp + 1;
    const invKp = 1.0 / kp;
    const uEpi = new Float64Array(bs);
    for (let r = 0; r < bs; r++) {
      const off = r * dynOut;
      let disSq = 0.0;
      for (let j = 0; j < kp; j++) {
        const df = p1[off + j] - p2[off + j];
        disSq += df * df;
      }
      const dis = Math.sqrt(disSq * invKp + 1e-8);
      uEpi[r] = Math.min(0.45, dis * 0.85);
    }
    return uEpi;
  }

  accumulateTick(dt, credit, storedGain, driveDrop, pain) {
    this._macroElapsed += dt;
    if (credit > 0.0) {
      this._macroCreditAcc += credit;
      this._macroStoredAcc += storedGain;
    }
    if (driveDrop > 0.0) this._macroDriveDropAcc += driveDrop;
    if (pain > this._macroPainAcc) this._macroPainAcc = pain;
  }

  onSleepBoundary() {
    if (this.bufSize > 0) {
      const lastIdx = (this.bufPtr - 1 + this.cap) % this.cap;
      this.bufDone[lastIdx] = 1;
    }
    this._hasPrev = false;
    this._dwellAnchorS = null;
    this._dwellTime = 0.0;
    this._stateAnchorS = null;
    this._stateDwellSec = 0.0;
    this._macroElapsed = 0.0;
    this._macroCreditAcc = 0.0;
    this._macroStoredAcc = 0.0;
    this._macroDriveDropAcc = 0.0;
    this._macroPainAcc = 0.0;
    this.activeGoalIdx = -1;
    this.activeGoalTimer = 0.0;
    this._ouNoise.fill(0.0);
  }

  _gatherRows(buf, indices, dim) {
    const bs = indices.length;
    const out = new Float64Array(bs * dim);
    for (let r = 0; r < bs; r++) {
      const src = indices[r] * dim;
      const dst = r * dim;
      for (let j = 0; j < dim; j++) out[dst + j] = buf[src + j];
    }
    return out;
  }

  _computeFreshTdLambda(indices, horizon = 8) {
    const bs = indices.length;
    const stepR = new Array(horizon);
    const stepVnext = new Array(horizon);
    const stepDone = new Array(horizon);
    const stepValid = new Array(horizon);
    for (let h = 0; h < horizon; h++) {
      stepR[h] = new Float64Array(bs);
      stepVnext[h] = new Float64Array(bs);
      stepDone[h] = new Uint8Array(bs);
      stepValid[h] = new Uint8Array(bs);
    }

    const alive = new Uint8Array(bs);
    alive.fill(1);
    const writeHead = this.bufPtr % this.cap;
    const curArr = new Int32Array(bs);

    for (let h = 0; h < horizon; h++) {
      let anyAlive = false;
      for (let b = 0; b < bs; b++) {
        const cur = (indices[b] + h) % this.cap;
        curArr[b] = cur;
        if (h > 0 && cur === writeHead) alive[b] = 0;
        if (alive[b]) anyAlive = true;
      }
      if (!anyAlive) break;
      const xnH = this._gatherRows(this.bufXn, curArr, this.dX);
      const vnH = this.vTgt.forward(xnH, bs, false);
      for (let b = 0; b < bs; b++) {
        const cur = curArr[b];
        stepValid[h][b] = alive[b];
        stepR[h][b] = this.bufR[cur] + this.bufDelayed[cur];
        stepDone[h][b] = this.bufDone[cur];
        stepVnext[h][b] = vnH[b];
        if (stepDone[h][b]) alive[b] = 0;
      }
    }

    const gam = this.GAMMA;
    const lam = this.TD_LAMBDA;
    const oneMLam = 1.0 - lam;
    const g = new Float64Array(bs);
    const hasNext = new Uint8Array(bs);

    for (let h = horizon - 1; h >= 0; h--) {
      const vH = stepValid[h];
      let anyValid = false;
      for (let b = 0; b < bs; b++) {
        if (vH[b]) {
          anyValid = true;
          break;
        }
      }
      if (!anyValid) continue;
      const rH = stepR[h];
      const dH = stepDone[h];
      const vnH = stepVnext[h];
      for (let b = 0; b < bs; b++) {
        if (vH[b]) {
          const boot = hasNext[b] ? oneMLam * vnH[b] + lam * g[b] : vnH[b];
          g[b] = rH[b] + (dH[b] ? 0.0 : gam * boot);
          hasNext[b] = 1;
        }
      }
    }
    for (let b = 0; b < bs; b++) g[b] = clampScalar(g[b], -0.2, 12.0);
    return g;
  }

  _computeSlowTdTarget(indices) {
    const bs = indices.length;
    const checkpoints = [4, 16, 40, 72, 108];
    const weights = [0.08, 0.14, 0.22, 0.28, 0.28];
    const gam = this.GAMMA_SLOW;
    const rBar = this.rBar;
    const writeHead = this.bufPtr % this.cap;
    const p = this.p;
    const invP = 1.0 / p;

    const discR = new Float64Array(bs);
    const alive = new Uint8Array(bs);
    alive.fill(1);
    const lastCur = new Int32Array(indices);
    const lastDone = new Uint8Array(bs);
    const lastH = new Int32Array(bs);
    const gMix = new Float64Array(bs);
    const gQ4 = new Float64Array(bs);
    let powG = 1.0;
    let cpPos = 0;

    for (let h = 0; h < 108; h++) {
      for (let b = 0; b < bs; b++) {
        const cur = (indices[b] + h) % this.cap;
        if (h > 0 && cur === writeHead) alive[b] = 0;
        if (alive[b]) {
          const rCal = 2.5 * this.bufCredit[cur] + this.bufDelayed[cur];
          const aOff = cur * p;
          let aSq = 0.0;
          for (let j = 0; j < p; j++) {
            const av = this.bufA[aOff + j];
            aSq += av * av;
          }
          const effCost = 0.0025 * (aSq * invP);
          const rH = rCal - effCost - rBar;
          const dH = this.bufDone[cur];
          discR[b] += powG * rH;
          lastCur[b] = cur;
          lastDone[b] = dH;
          lastH[b] = h + 1;
          if (dH) alive[b] = 0;
        }
      }
      powG *= gam;

      if (cpPos < checkpoints.length && h + 1 === checkpoints[cpPos]) {
        const xnLast = this._gatherRows(this.bufXn, lastCur, this.dX);
        const vn = this.vSlowTgt.forward(xnLast, bs, false);
        const wCp = weights[cpPos];
        for (let b = 0; b < bs; b++) {
          const gamPow = Math.pow(gam, lastH[b]);
          const gCp = discR[b] + (lastDone[b] ? 0.0 : gamPow * vn[b]);
          if (cpPos === 0) gQ4[b] = gCp;
          gMix[b] += wCp * gCp;
        }
        cpPos += 1;
      }
    }

    for (let b = 0; b < bs; b++) {
      gMix[b] = clampScalar(gMix[b], -6.0, 14.0);
      gQ4[b] = clampScalar(gQ4[b], -6.0, 14.0);
    }
    return { yVs: gMix, yQs: gQ4 };
  }

  _updateFrontierArchive(sNow, deltaSMax, nowTime, credit) {
    const k = this.k;
    for (let i = 0; i < this.frontierCount; i++) {
      this.frontierVisits[i] *= 0.9985;
    }

    let idx = -1;
    if (this.frontierCount > 0) {
      let nearest = 0;
      let bestDist = Infinity;
      for (let i = 0; i < this.frontierCount; i++) {
        const off = i * k;
        let d2 = 0.0;
        for (let j = 0; j < k; j++) {
          const df = this.frontierG[off + j] - sNow[j];
          d2 += df * df;
        }
        const dist = Math.sqrt(d2);
        if (dist < bestDist) {
          bestDist = dist;
          nearest = i;
        }
      }
      if (bestDist <= 0.28) idx = nearest;
    }

    if (idx < 0) {
      if (this.frontierCount < this.frontierCap) {
        idx = this.frontierCount;
        this.frontierCount += 1;
      } else {
        let bestIdx = 0;
        let bestEvict = -Infinity;
        for (let i = 0; i < this.frontierCap; i++) {
          const sc =
            this.frontierVisits[i] -
            8.0 * this.frontierYield[i] -
            4.0 * this.frontierRare[i];
          if (sc > bestEvict) {
            bestEvict = sc;
            bestIdx = i;
          }
        }
        idx = bestIdx;
      }
      const off = idx * k;
      for (let j = 0; j < k; j++) this.frontierG[off + j] = sNow[j];
      this.frontierVisits[idx] = 0.0;
      this.frontierRare[idx] = 0.0;
      this.frontierYield[idx] = 0.0;
    } else {
      const off = idx * k;
      for (let j = 0; j < k; j++) {
        this.frontierG[off + j] = 0.95 * this.frontierG[off + j] + 0.05 * sNow[j];
      }
    }

    this.frontierVisits[idx] += 1.0;
    if (deltaSMax > 0.40) {
      this.frontierRare[idx] = Math.min(1.5, this.frontierRare[idx] + 0.35);
    }

    this.recentFrontiers.push([nowTime, idx]);
    if (this.recentFrontiers.length > 64) this.recentFrontiers.shift();

    if (credit > 0.02) {
      for (const [tV, fIdx] of this.recentFrontiers) {
        const age = nowTime - tV;
        if (age >= 0.0 && age <= 15.0) {
          const wAge = Math.exp(-age / 6.0);
          this.frontierYield[fIdx] = Math.min(
            3.0,
            this.frontierYield[fIdx] + 0.35 * credit * wAge
          );
        }
      }
    }

    if (this.activeGoalIdx >= 0 && this.activeGoalIdx < this.frontierCount) {
      const off = this.activeGoalIdx * k;
      let d2 = 0.0;
      for (let j = 0; j < k; j++) {
        const df = sNow[j] - this.frontierG[off + j];
        d2 += df * df;
      }
      if (Math.sqrt(d2) < 0.26) {
        this.frontierGoalsReached += 1;
        this.activeGoalIdx = -1;
        this.activeGoalTimer = 0.0;
      }
    }
    return idx;
  }

  _recordAndLinkMacroEvents(nowTime, replayIdx, sPrev, sNow, credit, frontierPrevIdx) {
    const k = this.k;
    const ds = new Float64Array(k);
    let minDs = Infinity;
    let maxDs = -Infinity;
    for (let j = 0; j < k; j++) {
      const d = sNow[j] - sPrev[j];
      ds[j] = d;
      if (d < minDs) minDs = d;
      if (d > maxDs) maxDs = d;
    }
    let linkedIdx = null;

    if (minDs < -0.45 && (credit <= 0.02 || maxDs > 0.35)) {
      this.eventLog.push({
        time: nowTime,
        replayIdx,
        sPrev: new Float64Array(sPrev),
        sNow: new Float64Array(sNow),
        ds,
        minDs,
        frontierPrev: frontierPrevIdx,
        credited: false,
      });
      if (this.eventLog.length > this.eventLogCap) this.eventLog.shift();
    }

    if (credit >= 0.18) {
      const isWindfall =
        this.mealCount >= 3 && credit > 1.50 * Math.max(0.24, this.meanMealCredit);
      if (isWindfall && this.eventLog.length > 0) {
        let bestEv = null;
        let bestSim = 0.72;
        for (let ei = this.eventLog.length - 1; ei >= 0; ei--) {
          const ev = this.eventLog[ei];
          const age = nowTime - ev.time;
          if (age < 14.0) continue;
          if (age > 600.0) break;
          if (ev.credited || ev.minDs >= -0.45) continue;
          let countHigh = 0;
          let nEvSq = 0.0;
          let nNowSq = 0.0;
          let dot = 0.0;
          for (let j = 0; j < k; j++) {
            if (Math.abs(ev.ds[j]) < 0.25) {
              const cev = ev.sNow[j];
              const cnow = sNow[j];
              if (cev > 0.30) countHigh += 1;
              nEvSq += cev * cev;
              nNowSq += cnow * cnow;
              dot += cev * cnow;
            }
          }
          if (countHigh < 2) continue;
          const nEv = Math.sqrt(nEvSq);
          const nNow = Math.sqrt(nNowSq);
          if (nEv < 0.45 || nNow < 0.45) continue;
          const sim = dot / (nEv * nNow + 1e-8);
          if (sim > bestSim) {
            bestSim = sim;
            bestEv = ev;
          }
        }
        if (bestEv !== null) {
          bestEv.credited = true;
          const rIdx = bestEv.replayIdx;
          if (Math.abs(this.bufTime[rIdx] - bestEv.time) < 1.0) {
            const bonus = Math.min(5.5, 6.5 * credit);
            if (bonus > this.bufDelayed[rIdx]) this.bufDelayed[rIdx] = bonus;
            if (!this.posIndices.includes(rIdx)) this.posIndices.push(rIdx);
            const fp = bestEv.frontierPrev;
            if (fp >= 0 && fp < this.frontierCount) {
              this.frontierYield[fp] = Math.min(3.5, this.frontierYield[fp] + 1.6 * credit);
            }
            this.delayedCreditLinks += 1;
            linkedIdx = rIdx;
          }
        }
      }

      this.mealCount += 1;
      this.lastMealTime = nowTime;
      if (this.mealCount === 1) this.meanMealCredit = credit;
      else this.meanMealCredit = 0.90 * this.meanMealCredit + 0.10 * credit;
    }
    return linkedIdx;
  }

  _selectFrontierGoal(sNow, requireRare = false, minDist = 0.40) {
    const n = this.frontierCount;
    if (n < 2) return -1;
    const k = this.k;
    const eligible = new Uint8Array(n);
    let anyElig = false;
    for (let i = 0; i < n; i++) {
      const off = i * k;
      let d2 = 0.0;
      for (let j = 0; j < k; j++) {
        const df = this.frontierG[off + j] - sNow[j];
        d2 += df * df;
      }
      let ok = Math.sqrt(d2) > minDist;
      if (ok && requireRare) {
        ok =
          this.frontierRare[i] > 0.30 ||
          this.frontierYield[i] > 0.25 ||
          this.frontierVisits[i] < 6.0;
      }
      if (ok) {
        eligible[i] = 1;
        anyElig = true;
      }
    }
    if (!anyElig) return -1;
    const u = this.rng.uniformArray(0.0, 1.0, n);
    let bestIdx = 0;
    let bestScore = -1e12;
    for (let i = 0; i < n; i++) {
      const sc = eligible[i]
        ? (1.0 + 1.2 * this.frontierRare[i]) / Math.sqrt(1.0 + this.frontierVisits[i]) +
          1.8 * this.frontierYield[i] +
          0.25 * u[i]
        : -1e9;
      if (sc > bestScore) {
        bestScore = sc;
        bestIdx = i;
      }
    }
    return bestIdx;
  }

  _sampleCriticBatch(batchSize) {
    const n = this.bufSize;
    const idx = new Int32Array(batchSize);
    const nRec = Math.floor(batchSize * 0.45);
    const nPos = this.posIndices.length >= 2 ? Math.floor(batchSize * 0.25) : 0;
    const nUni = batchSize - nRec - nPos;

    const recWin = Math.min(n, 2400);
    const offs = this.rng.integersArray(1, recWin + 1, nRec);
    for (let i = 0; i < nRec; i++) {
      idx[i] = (((this.bufPtr - offs[i]) % this.cap) + this.cap) % this.cap;
    }

    if (nPos > 0) {
      const pLen = this.posIndices.length;
      const chosen = new Int32Array(nPos);
      if (pLen > 40) {
        const nRp = Math.floor(nPos * 0.65);
        const r1 = this.rng.integersArray(0, 40, nRp);
        const r2 = this.rng.integersArray(0, pLen, nPos - nRp);
        const base = pLen - 40;
        for (let i = 0; i < nRp; i++) chosen[i] = this.posIndices[base + r1[i]];
        for (let i = 0; i < nPos - nRp; i++) chosen[nRp + i] = this.posIndices[r2[i]];
      } else {
        const r = this.rng.integersArray(0, pLen, nPos);
        for (let i = 0; i < nPos; i++) chosen[i] = this.posIndices[r[i]];
      }
      let back;
      if (this.anticipationV32) {
        const halfP = Math.floor(nPos / 2);
        const b1 = this.rng.integersArray(0, 24, halfP);
        const b2 = this.rng.integersArray(0, 108, nPos - halfP);
        back = new Int32Array(nPos);
        back.set(b1, 0);
        back.set(b2, halfP);
      } else {
        back = this.rng.integersArray(0, 24, nPos);
      }
      for (let i = 0; i < nPos; i++) {
        let cand = (((chosen[i] - back[i]) % this.cap) + this.cap) % this.cap;
        if (n < this.cap) {
          if (cand < 0) cand = 0;
          else if (cand > n - 1) cand = n - 1;
        }
        idx[nRec + i] = cand;
      }
    }

    if (nUni > 0) {
      const u = this.rng.integersArray(0, n, nUni);
      for (let i = 0; i < nUni; i++) idx[nRec + nPos + i] = u[i];
    }
    return idx;
  }

  _trainVQActorOnIndices(
    qIdx,
    curiosityScale = 0.01,
    targetEntropyOverride = null,
    updateActor = true,
    tauV = 0.025,
    updateSlow = true
  ) {
    const bs = qIdx.length;
    const xB = this._gatherRows(this.bufX, qIdx, this.dX);
    const aB = this._gatherRows(this.bufA, qIdx, this.p);
    const xnB = this._gatherRows(this.bufXn, qIdx, this.dX);
    const r1 = new Float64Array(bs);
    for (let i = 0; i < bs; i++) {
      const ii = qIdx[i];
      r1[i] = this.bufR[ii] + this.bufDelayed[ii];
    }

    if (curiosityScale > 0.0) {
      const uEpi = this._predictEpistemic(xB, aB, bs);
      for (let i = 0; i < bs; i++) r1[i] += curiosityScale * uEpi[i];
    }

    // 1. Fresh unbiased H=8 TD(lambda) target for V_fast(x)
    const yV = this._computeFreshTdLambda(qIdx, 8);
    const vPred = this.vNet.forward(xB, bs, true);
    const { loss: lv, grad: gv } = huberGrad(vPred, yV, 1.5);
    this.vNet.backwardAndStep(gv, 4.5e-3, 2.6e-3);
    this.lastVLoss = lv;

    // 2. Exact 1-step Bellman target for Twin Q1, Q2
    const vNext = this.vTgt.forward(xnB, bs, false);
    const y1 = new Float64Array(bs);
    for (let i = 0; i < bs; i++) {
      const done = this.bufDone[qIdx[i]];
      y1[i] = clampScalar(r1[i] + (done ? 0.0 : this.GAMMA * vNext[i]), -0.2, 12.0);
    }
    const xaB = this._concatXA(xB, aB, bs);
    const q1Pred = this.q1.forward(xaB, bs, true);
    const q2Pred = this.q2.forward(xaB, bs, true);
    const { loss: lq1, grad: gq1 } = huberGrad(q1Pred, y1, 1.5);
    const { loss: lq2, grad: gq2 } = huberGrad(q2Pred, y1, 1.5);
    this.q1.backwardAndStep(gq1, 2.6e-3);
    this.q2.backwardAndStep(gq2, 2.6e-3);
    this.lastQLoss = 0.5 * (lq1 + lq2);

    // 2b. v3.2 Matured Differential Long-Horizon Anticipatory Critic H_slow & 4-Step Q_slow
    if (
      updateSlow &&
      this.anticipationV32 &&
      this.vSlow !== null &&
      this.vSlowTgt !== null &&
      this.qSlow !== null &&
      this.bufSize >= 140
    ) {
      const matList = [];
      for (let i = 0; i < bs; i++) {
        const age = (((this.bufPtr - 1 - qIdx[i]) % this.cap) + this.cap) % this.cap;
        if (age >= 108) matList.push(qIdx[i]);
      }
      if (matList.length >= 8) {
        const sIdx = Int32Array.from(matList);
        const sBs = sIdx.length;
        const xsB = this._gatherRows(this.bufX, sIdx, this.dX);
        const asB = this._gatherRows(this.bufA, sIdx, this.p);
        const xasB = this._concatXA(xsB, asB, sBs);
        const { yVs, yQs } = this._computeSlowTdTarget(sIdx);
        const vsPred = this.vSlow.forward(xsB, sBs, true);
        const { grad: gvs } = huberGrad(vsPred, yVs, 1.5);
        this.vSlow.backwardAndStep(gvs, 2.0e-3, 3.2e-3);

        const qsPred = this.qSlow.forward(xasB, sBs, true);
        const { grad: gqs } = huberGrad(qsPred, yQs, 1.5);
        this.qSlow.backwardAndStep(gqs, 2.8e-3);
      }
    }

    // 3. Reparameterized SAC Continuous Actor
    if (updateActor) {
      const { act: actPi, logProb: logpPi, std, eps, th, tLs } = this._actorSample(
        xB,
        bs,
        true,
        false
      );
      const xaPi = this._concatXA(xB, actPi, bs);
      const q1Pi = this.q1.forward(xaPi, bs, true);
      const q2Pi = this.q2.forward(xaPi, bs, true);

      const invBs = 1.0 / bs;
      const alphaF = this.alpha;
      const gQ1Out = new Float64Array(bs);
      const gQ2Out = new Float64Array(bs);
      let gxaS = null;
      let actorLossSum = 0.0;

      if (this.anticipationV32 && this.qSlow !== null) {
        const qsPi = this.qSlow.forward(xaPi, bs, true);
        const matS = Math.min(1.0, this.totalUpdates / 250.0);
        const gQsOut = new Float64Array(bs);
        const dX = this.dX;
        for (let i = 0; i < bs; i++) {
          const useQ1 = q1Pi[i] <= q2Pi[i];
          const qMin = useQ1 ? q1Pi[i] : q2Pi[i];
          const p5 = xB[i * dX + dX - 1];
          const betaS = matS * clampScalar(3.00 * p5, 0.0, 2.40);
          const qEff = qMin + betaS * qsPi[i];
          actorLossSum += alphaF * logpPi[i] - qEff;
          gQ1Out[i] = useQ1 ? -invBs : 0.0;
          gQ2Out[i] = useQ1 ? 0.0 : -invBs;
          gQsOut[i] = -invBs * betaS;
        }
        this.lastActorLoss = actorLossSum * invBs;
        const bwS = this.qSlow.backward(gQsOut);
        gxaS = bwS.gx;
      } else {
        for (let i = 0; i < bs; i++) {
          const useQ1 = q1Pi[i] <= q2Pi[i];
          const qMin = useQ1 ? q1Pi[i] : q2Pi[i];
          actorLossSum += alphaF * logpPi[i] - qMin;
          gQ1Out[i] = useQ1 ? -invBs : 0.0;
          gQ2Out[i] = useQ1 ? 0.0 : -invBs;
        }
        this.lastActorLoss = actorLossSum * invBs;
      }

      const { gx: gxa1 } = this.q1.backward(gQ1Out);
      const { gx: gxa2 } = this.q2.backward(gQ2Out);
      const dX = this.dX;
      const p = this.p;
      const qIn = dX + p;
      const twoP = 2 * p;
      const halfSpan = 0.5 * (this.LOG_STD_MAX - this.LOG_STD_MIN);
      const gActorRaw = new Float64Array(bs * twoP);

      for (let r = 0; r < bs; r++) {
        const qOff = r * qIn + dX;
        const pOff = r * p;
        const aOff = r * twoP;
        for (let j = 0; j < p; j++) {
          const gAct =
            gxa1[qOff + j] + gxa2[qOff + j] + (gxaS !== null ? gxaS[qOff + j] : 0.0);
          const t = th[pOff + j];
          const sech2 = 1.0 - t * t;
          const dSquashDu = (2.0 * t * sech2) / (sech2 + 1e-6);
          const gUFromQ = gAct * this.ACT_SCALE * sech2;
          const gMu = gUFromQ + alphaF * invBs * dSquashDu;
          const se = std[pOff + j] * eps[pOff + j];
          const gLogStd = gUFromQ * se + alphaF * invBs * (-1.0 + dSquashDu * se);
          const tl = tLs[pOff + j];
          gActorRaw[aOff + j] = gMu;
          gActorRaw[aOff + p + j] = gLogStd * halfSpan * (1.0 - tl * tl);
        }
      }
      this.actor.backwardAndStep(gActorRaw, 2.0e-3);

      const hTgt =
        targetEntropyOverride !== null ? targetEntropyOverride : this.baseTargetEntropy;
      let gAlphaSum = 0.0;
      for (let i = 0; i < bs; i++) gAlphaSum += -(logpPi[i] + hTgt);
      const gAlpha = gAlphaSum * invBs;
      this.alphaStep += 1;
      this.mAlpha = 0.9 * this.mAlpha + 0.1 * gAlpha;
      this.vAlpha = 0.999 * this.vAlpha + 0.001 * (gAlpha * gAlpha);
      const mHat = this.mAlpha / (1.0 - Math.pow(0.9, this.alphaStep));
      const vHat = this.vAlpha / (1.0 - Math.pow(0.999, this.alphaStep));
      this.logAlpha = clampScalar(
        this.logAlpha - (5.0e-4 * mHat) / (Math.sqrt(vHat) + 1e-7),
        Math.log(0.004),
        Math.log(0.045)
      );
    }

    this.vTgt.copyFrom(this.vNet, tauV);
    if (updateSlow && this.anticipationV32 && this.vSlow !== null && this.vSlowTgt !== null) {
      this.vSlowTgt.copyFrom(this.vSlow, Math.min(0.08, tauV * 1.4));
    }
  }

  _onCaloricSwr(endIdx, curiosityScale = 0.01) {
    if (this.bufSize < 48) return;
    const maxLen = Math.min(24, this.bufSize - 2);
    const seq = [];
    for (let b = 0; b < maxLen; b++) {
      const c = (((endIdx - b) % this.cap) + this.cap) % this.cap;
      if (b > 0 && this.bufDone[c]) break;
      seq.push(c);
    }
    if (seq.length === 0) return;
    const allowActor = !this.anticipationV32 || this.totalUpdates < 250;
    for (let kPass = 0; kPass < 3; kPass++) {
      const anchors = this.rng.integersArray(0, this.bufSize, 24);
      const qIdx = new Int32Array(seq.length + 24);
      for (let i = 0; i < seq.length; i++) qIdx[i] = seq[i];
      for (let i = 0; i < 24; i++) qIdx[seq.length + i] = anchors[i];
      this.totalUpdates += 1;
      this._trainVQActorOnIndices(
        qIdx,
        curiosityScale,
        null,
        kPass === 2 && allowActor,
        0.06,
        false
      );
    }
  }

  _onMaturedSlowSwr(maturedIdx, curiosityScale = 0.01) {
    if (!this.anticipationV32 || this.bufSize < 140) return;
    const availBack = this.bufSize - 110;
    if (availBack < 12) return;
    const maxNear = Math.min(24, availBack);
    const seq = [];
    let hitDone = false;
    for (let b = 0; b < maxNear; b++) {
      const c = (((maturedIdx - b) % this.cap) + this.cap) % this.cap;
      if (b > 0 && this.bufDone[c]) {
        hitDone = true;
        break;
      }
      seq.push(c);
    }
    if (!hitDone) {
      const maxLong = Math.min(96, availBack);
      for (let b = 28; b < maxLong; b += 4) {
        const c = (((maturedIdx - b) % this.cap) + this.cap) % this.cap;
        if (this.bufDone[c]) break;
        seq.push(c);
      }
    }
    if (seq.length === 0) return;
    for (let kPass = 0; kPass < 2; kPass++) {
      const offs = this.rng.integersArray(109, this.bufSize + 1, 24);
      const qIdx = new Int32Array(seq.length + 24);
      for (let i = 0; i < seq.length; i++) qIdx[i] = seq[i];
      for (let i = 0; i < 24; i++) {
        qIdx[seq.length + i] = (((this.bufPtr - offs[i]) % this.cap) + this.cap) % this.cap;
      }
      this.totalUpdates += 1;
      this._trainVQActorOnIndices(qIdx, curiosityScale, null, kPass === 1, 0.045, true);
    }
  }

  _trainStep(
    batchSize = 48,
    curiosityScale = 0.01,
    targetEntropyOverride = null,
    trainAux = true
  ) {
    if (this.bufSize < Math.max(batchSize + 12, 64)) return;
    this.totalUpdates += 1;

    const qIdx = this._sampleCriticBatch(batchSize);
    this._trainVQActorOnIndices(qIdx, curiosityScale, targetEntropyOverride, true, 0.025, true);

    if (trainAux) {
      let wmAll;
      if (this.anticipationV32) {
        const nRecW = Math.floor(batchSize * 0.70);
        const recW = Math.min(this.bufSize, 1500);
        const wmOffs = this.rng.integersArray(1, recW + 1, nRecW);
        const wmUni = this.rng.integersArray(0, this.bufSize, batchSize - nRecW);
        wmAll = new Int32Array(batchSize);
        for (let i = 0; i < nRecW; i++) {
          wmAll[i] = (((this.bufPtr - wmOffs[i]) % this.cap) + this.cap) % this.cap;
        }
        for (let i = 0; i < batchSize - nRecW; i++) wmAll[nRecW + i] = wmUni[i];
      } else {
        wmAll = this._sampleCriticBatch(batchSize);
      }
      const validList = [];
      for (let i = 0; i < wmAll.length; i++) {
        if (!this.bufDone[wmAll[i]]) validList.push(wmAll[i]);
      }
      if (validList.length >= 8) {
        const wmIdx = Int32Array.from(validList);
        const wBs = wmIdx.length;
        const xW = this._gatherRows(this.bufX, wmIdx, this.dX);
        const aW = this._gatherRows(this.bufA, wmIdx, this.p);
        const k = this.k;
        const p = this.p;
        const dynOut = k + p + 1;
        const yDyn = new Float64Array(wBs * dynOut);
        for (let r = 0; r < wBs; r++) {
          const ii = wmIdx[r];
          const yOff = r * dynOut;
          const sOff = ii * k;
          const pOff = ii * p;
          for (let j = 0; j < k; j++) {
            yDyn[yOff + j] = this.DS_SCALE * (this.bufSn[sOff + j] - this.bufS[sOff + j]);
          }
          for (let j = 0; j < p; j++) {
            yDyn[yOff + k + j] = this.bufPn[pOff + j] - this.bufP[pOff + j];
          }
          yDyn[yOff + k + p] = this.bufR[ii] + this.bufDelayed[ii];
        }
        const xaw = this._concatXA(xW, aW, wBs);
        const p1 = this.dyn1.forward(xaw, wBs, true);
        const p2 = this.dyn2.forward(xaw, wBs, true);
        const { loss: l1, grad: gd1 } = huberGrad(p1, yDyn, 0.5);
        const { loss: l2, grad: gd2 } = huberGrad(p2, yDyn, 0.5);
        this.dyn1.backwardAndStep(gd1, 3.2e-3);
        this.dyn2.backwardAndStep(gd2, 3.2e-3);
        this.lastWmLoss = 0.5 * (l1 + l2);
      }

      // GCSL / HER goal-reaching policy
      const hIdx = this.rng.integersArray(0, this.bufSize, batchSize);
      const k = this.k;
      const p = this.p;
      const gcslIn = 3 * k + p;
      const gIn = new Float64Array(batchSize * gcslIn);
      const aH = new Float64Array(batchSize * p);
      const writeHead = this.bufPtr % this.cap;

      for (let bi = 0; bi < batchSize; bi++) {
        let cur = hIdx[bi];
        const delta = this.rng.integersScalar(1, 16);
        for (let st = 0; st < delta; st++) {
          if (this.bufDone[cur]) break;
          const nxt = (cur + 1) % this.cap;
          if (nxt === writeHead) break;
          cur = nxt;
        }
        const hi = hIdx[bi];
        const sOff = hi * k;
        const pOff = hi * p;
        const gOff = cur * k;
        const inOff = bi * gcslIn;
        const aOff = bi * p;
        for (let j = 0; j < k; j++) {
          const sj = this.bufS[sOff + j];
          const gj = this.bufSn[gOff + j];
          gIn[inOff + j] = sj;
          gIn[inOff + k + p + j] = gj;
          gIn[inOff + 2 * k + p + j] = gj - sj;
        }
        for (let j = 0; j < p; j++) {
          gIn[inOff + k + j] = this.bufP[pOff + j];
          aH[aOff + j] = this.bufA[pOff + j];
        }
      }

      const rawG = this.gcsl.forward(gIn, batchSize, true);
      const thG = new Float64Array(rawG.length);
      const aGPred = new Float64Array(rawG.length);
      for (let i = 0; i < rawG.length; i++) {
        const t = Math.tanh(rawG[i]);
        thG[i] = t;
        aGPred[i] = this.ACT_SCALE * t;
      }
      const { loss: lGcsl, grad: gAg } = huberGrad(aGPred, aH, 0.5);
      const gRaw = new Float64Array(rawG.length);
      for (let i = 0; i < rawG.length; i++) {
        gRaw[i] = gAg[i] * this.ACT_SCALE * (1.0 - thG[i] * thG[i]);
      }
      this.gcsl.backwardAndStep(gRaw, 2.5e-3);
      this.lastGcslLoss = lGcsl;
    }
  }

  stepControl({
    nowTime,
    sFast,
    sMemMed,
    sMemSlow,
    sDeltaMem,
    proprio,
    eFast,
    eSlow,
    hStar,
    executedSetpoint,
    serotonin = 0.60,
  }) {
    const sNow = Float64Array.from(sFast);
    const pNow = Float64Array.from(proprio);

    const credit = this._macroCreditAcc;
    const storedGain = this._macroStoredAcc;
    const driveDrop = this._macroDriveDropAcc;
    const pain = this._macroPainAcc;
    const elapsed = this._macroElapsed;
    this._macroElapsed = 0.0;
    this._macroCreditAcc = 0.0;
    this._macroStoredAcc = 0.0;
    this._macroDriveDropAcc = 0.0;
    this._macroPainAcc = 0.0;

    if (credit > 0.02) {
      this._noCreditTime = 0.0;
      this._dwellAnchorS = new Float64Array(sNow);
      this._dwellTime = 0.0;
    } else {
      this._noCreditTime += elapsed;
      let moved = this._dwellAnchorS === null;
      if (!moved) {
        let d2 = 0.0;
        for (let j = 0; j < this.k; j++) {
          const df = sNow[j] - this._dwellAnchorS[j];
          d2 += df * df;
        }
        moved = Math.sqrt(d2) > 0.07;
      }
      if (moved) {
        this._dwellAnchorS = new Float64Array(sNow);
        this._dwellTime = 0.0;
      } else {
        this._dwellTime += elapsed;
      }
    }

    let p5ht = 0.0;
    if (this.anticipationV32) {
      if (credit > 0.02) {
        this._stateAnchorS = new Float64Array(sNow);
        this._stateDwellSec = 0.0;
      } else {
        let movedSt = this._stateAnchorS === null;
        if (!movedSt) {
          let maxDiff = 0.0;
          for (let j = 0; j < this.k; j++) {
            const ad = Math.abs(sNow[j] - this._stateAnchorS[j]);
            if (ad > maxDiff) maxDiff = ad;
          }
          movedSt = maxDiff > 0.18;
        }
        if (movedSt) {
          this._stateAnchorS = new Float64Array(sNow);
          this._stateDwellSec = 0.0;
        } else {
          this._stateDwellSec += elapsed;
        }
      }
      p5ht = this._computePatienceGate(serotonin, eFast, eSlow);
      this.lastP5ht = p5ht;
    }

    const xNow = this.buildInput(
      sFast,
      sMemMed,
      sMemSlow,
      sDeltaMem,
      proprio,
      eFast,
      eSlow,
      hStar,
      p5ht
    );

    let deltaSMax = 0.0;
    if (this._prevS !== null) {
      for (let j = 0; j < this.k; j++) {
        const ad = Math.abs(sNow[j] - this._prevS[j]);
        if (ad > deltaSMax) deltaSMax = ad;
      }
    }
    const prevFrontier =
      this.recentFrontiers.length > 0
        ? this.recentFrontiers[this.recentFrontiers.length - 1][1]
        : -1;
    if (!this.plasticityFrozen) {
      this._updateFrontierArchive(sNow, deltaSMax, nowTime, credit);
    }

    this.lastTdError = 0.0;
    if (
      this._hasPrev &&
      this._prevX !== null &&
      this._prevS !== null &&
      this._prevP !== null &&
      this._prevA !== null
    ) {
      let rExt = 0.0;
      if (credit > 0.0) {
        const hunger =
          Math.max(0.0, hStar - eFast) + 0.45 * Math.max(0.0, hStar - eSlow);
        const satietySat = Math.min(
          1.0,
          Math.max(0.0, (eFast - 0.90) / 0.06) * Math.max(0.0, (eSlow - 0.90) / 0.06)
        );
        const tasteGain = this.smoothAlliesthesia
          ? 0.65 + 2.15 * (1.0 - satietySat)
          : 2.8 * (1.0 - satietySat);
        rExt =
          tasteGain * credit +
          5.2 * storedGain +
          2.2 * credit * Math.min(1.0, hunger / 0.35) +
          2.0 * driveDrop;
        if (!this.smoothAlliesthesia && satietySat >= 0.95 && storedGain < 0.025) {
          rExt = 0.0;
        }
      }
      rExt -= (this.smoothAlliesthesia ? 0.12 : 0.005) * pain;

      const vPrevT = this.vTgt.forward(this._prevX, 1, false)[0];
      const vNowT = this.vTgt.forward(xNow, 1, false)[0];
      const tdFast = rExt + this.GAMMA * vNowT - vPrevT;
      if (this.anticipationV32 && this.vSlowTgt !== null) {
        const rCalExt = 2.5 * credit;
        if (!this.plasticityFrozen) {
          const alphaR =
            this.totalMacroSteps < 200 ? 1.0 / (this.totalMacroSteps + 1) : 0.0005;
          this.rBar = Math.max(0.0, this.rBar + alphaR * (rCalExt - this.rBar));
        }
        const vsPrevT = this.vSlowTgt.forward(this._prevX, 1, false)[0];
        const vsNowT = this.vSlowTgt.forward(xNow, 1, false)[0];
        const tdSlow = rCalExt - this.rBar + this.GAMMA_SLOW * vsNowT - vsPrevT;
        this.lastTdSlow = tdSlow;
        const matSNow = Math.min(1.0, this.totalUpdates / 250.0);
        const wSNow = matSNow * Math.min(0.60, 0.80 * p5ht);
        this.lastTdError = clampScalar(
          (1.0 - wSNow) * tdFast + wSNow * tdSlow,
          -0.6,
          1.4
        );
      } else {
        this.lastTdError = clampScalar(tdFast, -0.6, 1.4);
      }

      if (!this.plasticityFrozen) {
        const idx = this.bufPtr;
        this.bufX.set(this._prevX, idx * this.dX);
        this.bufS.set(this._prevS, idx * this.k);
        this.bufP.set(this._prevP, idx * this.p);
        this.bufXn.set(xNow, idx * this.dX);
        this.bufSn.set(sNow, idx * this.k);
        this.bufPn.set(pNow, idx * this.p);
        this.bufA.set(this._prevA, idx * this.p);
        this.bufR[idx] = rExt;
        this.bufDelayed[idx] = 0.0;
        this.bufCredit[idx] = credit;
        this.bufDone[idx] = 0;
        this.bufTime[idx] = nowTime;

        const salientWin = rExt > (this.smoothAlliesthesia ? 0.14 : 0.16);
        if (salientWin) {
          if (!this.posIndices.includes(idx)) this.posIndices.push(idx);
          if (this.posIndices.length > 1000) this.posIndices.shift();
        } else {
          const posAt = this.posIndices.indexOf(idx);
          if (posAt >= 0) this.posIndices.splice(posAt, 1);
        }

        const linkedIdx = this._recordAndLinkMacroEvents(
          nowTime,
          idx,
          this._prevS,
          sNow,
          credit,
          prevFrontier
        );

        this.bufPtr = (this.bufPtr + 1) % this.cap;
        this.bufSize = Math.min(this.cap, this.bufSize + 1);
        this.totalMacroSteps += 1;

        const sated = eFast >= 0.90 && eSlow >= 0.90;
        const stalled =
          (this._dwellTime >= 4.5 && this._noCreditTime >= 8.0) ||
          this._noCreditTime >= 16.0;
        const curScale =
          sated || stalled ? (this.smoothAlliesthesia ? 0.04 : 0.08) : 0.008;
        const hTgt = stalled || sated ? -0.25 * this.p : this.baseTargetEntropy;

        let maturedHit = false;
        if (this.anticipationV32 && this.bufSize >= 140) {
          const mIdx = (((idx - 108) % this.cap) + this.cap) % this.cap;
          if (this.bufCredit[mIdx] > 0.02) {
            this._onMaturedSlowSwr(mIdx, curScale);
            maturedHit = true;
          }
        }
        if (salientWin) this._onCaloricSwr(idx, curScale);
        if (linkedIdx !== null) this._onCaloricSwr(linkedIdx, curScale);
        if (!salientWin && !maturedHit && linkedIdx === null && this.totalMacroSteps % 2 === 0) {
          this._trainStep(48, curScale, hTgt, this.totalMacroSteps % 4 === 0);
        }
      }
    }

    // Update correlated OU processes
    const ouRho = 0.76;
    const ouSig = Math.sqrt(1.0 - 0.76 * 0.76);
    const ouEps = this.rng.standardNormal(this.p);
    for (let j = 0; j < this.p; j++) {
      this._ouNoise[j] = ouRho * this._ouNoise[j] + ouSig * ouEps[j];
    }

    this._sweepTimer -= elapsed;
    if (this._sweepTimer <= 0.0 || pain > 0.08 || credit > 0.02) {
      const vec = this.rng.uniformArray(-0.92, 0.92, this.p);
      let v2 = 0.0;
      for (let j = 0; j < this.p; j++) v2 += vec[j] * vec[j];
      const vnorm = Math.sqrt(v2);
      if (vnorm < 0.80) {
        const sc = 0.88 / Math.max(vnorm, 1e-4);
        for (let j = 0; j < this.p; j++) {
          vec[j] = clampScalar(vec[j] * sc, -this.ACT_SCALE, this.ACT_SCALE);
        }
      }
      this._ouSweep = vec;
      this._sweepTimer = this.rng.uniformScalar(0.85, 1.85);
    }

    // v3.2 Anticipatory Expectation Probe (4 s horizon)
    let anticipating = false;
    if (this.anticipationV32 && this.vSlow !== null) {
      const xPair = new Float64Array(2 * this.dX);
      xPair.set(xNow, 0);
      xPair.set(xNow, this.dX);
      const offDw = 3 * this.k + this.nPairs + this.p + 2;
      const dwFut = this._stateDwellSec + 4.0;
      xPair[this.dX + offDw] = 1.0 - Math.exp(-dwFut / this.DWELL_TAUS[0]);
      xPair[this.dX + offDw + 1] = 1.0 - Math.exp(-dwFut / this.DWELL_TAUS[1]);
      xPair[this.dX + offDw + 2] = 1.0 - Math.exp(-dwFut / this.DWELL_TAUS[2]);
      const vsPair = this.vSlow.forward(xPair, 2, false);
      const vsNowVal = vsPair[0];
      const vsFutVal = vsPair[1];
      this.lastVSlowEst = vsNowVal;
      let maxSNow = -Infinity;
      for (let j = 0; j < this.k; j++) {
        if (sNow[j] > maxSNow) maxSNow = sNow[j];
      }
      anticipating =
        this.posIndices.length >= 12 &&
        this.totalUpdates >= 350 &&
        p5ht >= 0.35 &&
        maxSNow >= 0.65 &&
        this._stateDwellSec >= 0.35 &&
        this._stateDwellSec < 22.0 &&
        vsNowVal > 0.30 &&
        vsFutVal > vsNowVal + 0.08;
      this.lastAnticipating = anticipating;
    }

    // Frontier goal pursuit on stasis deadlock or deep abundance (suppressed during anticipation)
    const trueDeadlock =
      this._dwellTime >= 4.5 && this._noCreditTime >= 9.0 && !anticipating;
    const deeplySated = eFast >= 0.94 && eSlow >= 0.94;
    const urgentHungry = eFast < 0.50 || eSlow < 0.35;

    if (this.activeGoalIdx >= 0) {
      this.activeGoalTimer += elapsed;
      if (
        this.activeGoalTimer >= 2.2 ||
        urgentHungry ||
        anticipating ||
        (credit > 0.02 && !deeplySated)
      ) {
        this.activeGoalIdx = -1;
        this.activeGoalTimer = 0.0;
        if (trueDeadlock) {
          this._dwellTime = 0.0;
          this._dwellAnchorS = new Float64Array(sNow);
        }
      }
    }

    const frontierP = this.smoothAlliesthesia ? 0.04 : 0.06;
    if (
      this.activeGoalIdx < 0 &&
      !anticipating &&
      (trueDeadlock ||
        (deeplySated && !urgentHungry && this.rng.random() < frontierP)) &&
      this.frontierCount >= 3
    ) {
      this.activeGoalIdx = this._selectFrontierGoal(
        sNow,
        deeplySated && !trueDeadlock
      );
      this.activeGoalTimer = 0.0;
    }

    // Select continuous target setpoint g_ctx
    let gOut = null;
    const active = this.isReady();
    let nextPrevA;
    if (active) {
      let aChosen = new Float64Array(this.p);
      if (
        trueDeadlock &&
        this.activeGoalIdx >= 0 &&
        this.activeGoalIdx < this.frontierCount
      ) {
        const gIn = this._buildGcslInput(sNow, pNow, this.activeGoalIdx);
        const rawG = this.gcsl.forward(gIn, 1, false);
        for (let j = 0; j < this.p; j++) {
          const aG = this.ACT_SCALE * Math.tanh(rawG[j]);
          aChosen[j] = clampScalar(
            aG + 0.18 * this._ouNoise[j],
            -this.ACT_SCALE,
            this.ACT_SCALE
          );
        }
      } else {
        const baseK = 9;
        const kCand = baseK + 2 * this.p + (this.anticipationV32 ? 1 : 0);
        const xRep = new Float64Array(kCand * this.dX);
        for (let r = 0; r < kCand; r++) xRep.set(xNow, r * this.dX);

        const { act: aCands, mu: mu0, std: std0 } = this._actorSample(
          xRep,
          kCand,
          false,
          false
        );
        const p = this.p;
        const aMu = new Float64Array(p);
        for (let j = 0; j < p; j++) aMu[j] = this.ACT_SCALE * Math.tanh(mu0[j]);

        // Candidate 0: actor mean
        aCands.set(aMu, 0);
        // Candidate 1: OU-perturbed mean
        for (let j = 0; j < p; j++) {
          aCands[p + j] = clampScalar(
            aMu[j] + 0.45 * std0[j] * this._ouNoise[j],
            -this.ACT_SCALE,
            this.ACT_SCALE
          );
        }
        // Candidate 2: previous action
        aCands.set(this._prevA !== null ? this._prevA : aMu, 2 * p);
        // Candidate 3 & 7: OU sweep & antipodal sweep
        aCands.set(this._ouSweep, 3 * p);
        for (let j = 0; j < p; j++) aCands[7 * p + j] = -this._ouSweep[j];
        // Candidate 8: GCSL frontier goal or sweep-shifted mean
        if (this.activeGoalIdx >= 0 && this.activeGoalIdx < this.frontierCount) {
          const gIn = this._buildGcslInput(sNow, pNow, this.activeGoalIdx);
          const rawG = this.gcsl.forward(gIn, 1, false);
          for (let j = 0; j < p; j++) {
            aCands[8 * p + j] = this.ACT_SCALE * Math.tanh(rawG[j]);
          }
        } else {
          for (let j = 0; j < p; j++) {
            aCands[8 * p + j] = clampScalar(
              aMu[j] + 0.75 * this._ouSweep[j],
              -this.ACT_SCALE,
              this.ACT_SCALE
            );
          }
        }
        // Candidates 9..9+2P-1: cardinal axis probes
        for (let j = 0; j < p; j++) {
          const posOff = (baseK + 2 * j) * p;
          const negOff = (baseK + 2 * j + 1) * p;
          aCands.set(aMu, posOff);
          aCands.set(aMu, negOff);
          aCands[posOff + j] = 0.90;
          aCands[negOff + j] = -0.90;
        }
        if (this.anticipationV32) {
          const holdOff = (baseK + 2 * p) * p;
          for (let j = 0; j < p; j++) aCands[holdOff + j] = 0.0;
        }

        // 1) Model-free critic evaluation
        const xaC = this._concatXA(xRep, aCands, kCand);
        const q1C = this.q1.forward(xaC, kCand, false);
        const q2C = this.q2.forward(xaC, kCand, false);
        const qMfFast = new Float64Array(kCand);
        for (let i = 0; i < kCand; i++) {
          qMfFast[i] = q1C[i] < q2C[i] ? q1C[i] : q2C[i];
        }
        let betaS = 0.0;
        let qMfSlow = null;
        if (this.anticipationV32 && this.qSlow !== null && this.vSlow !== null) {
          const matSPlan = Math.min(1.0, this.totalUpdates / 250.0);
          betaS = matSPlan * Math.min(2.40, 3.00 * p5ht);
          qMfSlow = this.qSlow.forward(xaC, kCand, false);
        }

        // 2) TD-MPC2 H=2 imagined lookahead
        const { xNext: x1, rHat: r1, uEpi: epi1 } = this._imagineStep(
          xRep,
          aCands,
          kCand
        );
        const a1Mean = this._actorMean(x1, kCand);
        const a1 = new Float64Array(kCand * p);
        if (this.anticipationV32) {
          for (let i = 0; i < a1.length; i++) {
            a1[i] = 0.80 * aCands[i] + 0.20 * a1Mean[i];
          }
          const holdOff = (baseK + 2 * p) * p;
          for (let j = 0; j < p; j++) a1[holdOff + j] = 0.0;
        } else {
          for (let i = 0; i < a1.length; i++) {
            a1[i] = 0.55 * aCands[i] + 0.45 * a1Mean[i];
          }
        }
        const { xNext: x2, rHat: r2, uEpi: epi2 } = this._imagineStep(x1, a1, kCand);
        const v2Fast = this.vNet.forward(x2, kCand, false);
        const v2Slow =
          this.anticipationV32 && qMfSlow !== null && this.vSlow !== null
            ? this.vSlow.forward(x2, kCand, false)
            : null;

        const g2 = this.GAMMA * this.GAMMA;
        const gs2 = this.GAMMA_SLOW * this.GAMMA_SLOW;
        const wmConf = clampScalar(1.0 - this.lastWmLoss / 0.16, 0.0, 1.0);
        const wMb = 0.65 * wmConf;
        const oneMW = 1.0 - wMb;
        const wMbS = 0.55 * wmConf;
        const oneMWS = 1.0 - wMbS;
        const rb = this.rBar;
        const invP = 1.0 / p;
        const satedBeta = this.smoothAlliesthesia ? 0.12 : 0.40;
        const betaE = anticipating
          ? 0.010
          : deeplySated
          ? satedBeta
          : urgentHungry
          ? 0.02
          : 0.05;

        let epiSum = 0.0;
        let maxQPlan = -Infinity;
        let minQPlan = Infinity;
        let bestI = 0;
        let bestSc = -Infinity;

        for (let i = 0; i < kCand; i++) {
          const qMbFast = r1[i] + this.GAMMA * r2[i] + g2 * v2Fast[i];
          const uE = 0.5 * (epi1[i] + epi2[i]);
          epiSum += uE;
          const qFastPlan = oneMW * qMfFast[i] + wMb * qMbFast;
          let qP;
          if (v2Slow !== null) {
            const cOff = i * p;
            let e1Sq = 0.0;
            let e2Sq = 0.0;
            for (let j = 0; j < p; j++) {
              const av1 = aCands[cOff + j];
              const av2 = a1[cOff + j];
              e1Sq += av1 * av1;
              e2Sq += av2 * av2;
            }
            const eff1 = 0.0025 * (e1Sq * invP);
            const eff2 = 0.0025 * (e2Sq * invP);
            const rCal1 = Math.min(0.90, 0.55 * Math.max(0.0, r1[i]));
            const rCal2 = Math.min(0.90, 0.55 * Math.max(0.0, r2[i]));
            const qMbSlow =
              rCal1 -
              eff1 -
              rb +
              this.GAMMA_SLOW * (rCal2 - eff2 - rb) +
              gs2 * v2Slow[i];
            const qSlowPlan = oneMWS * qMfSlow[i] + wMbS * qMbSlow;
            qP = qFastPlan + betaS * qSlowPlan;
          } else {
            qP = qFastPlan;
          }
          if (qP > maxQPlan) maxQPlan = qP;
          if (qP < minQPlan) minQPlan = qP;
          const sc = this.plasticityFrozen ? qP : qP + betaE * uE;
          if (sc > bestSc) {
            bestSc = sc;
            bestI = i;
          }
        }

        this.lastEpistemic = epiSum / kCand;
        this.lastVEst = maxQPlan;
        const qSpread = maxQPlan - minQPlan;
        const bestOff = bestI * p;

        if (!this.plasticityFrozen && qSpread < 0.04 && this._noCreditTime > 2.2 && !anticipating) {
          for (let j = 0; j < p; j++) {
            aChosen[j] = clampScalar(
              0.25 * aCands[bestOff + j] + 0.75 * this._ouSweep[j],
              -this.ACT_SCALE,
              this.ACT_SCALE
            );
          }
        } else {
          const noiseScale = this.plasticityFrozen
            ? 0.0
            : anticipating
            ? 0.025
            : this.posIndices.length > 20 && this._noCreditTime < 6.0
            ? 0.07
            : 0.16;
          for (let j = 0; j < p; j++) {
            aChosen[j] = clampScalar(
              aCands[bestOff + j] + noiseScale * this._ouNoise[j],
              -this.ACT_SCALE,
              this.ACT_SCALE
            );
          }
        }
      }

      this.lastAction = aChosen;
      gOut = Array.from(aChosen);
      nextPrevA = new Float64Array(aChosen);
    } else {
      nextPrevA = Float64Array.from(executedSetpoint);
    }

    this._hasPrev = true;
    this._prevX = xNow;
    this._prevS = sNow;
    this._prevP = pNow;
    this._prevA = nextPrevA;
    return [gOut, active];
  }

  _buildGcslInput(sNow, pNow, goalIdx) {
    const k = this.k;
    const p = this.p;
    const gOff = goalIdx * k;
    const gIn = new Float64Array(3 * k + p);
    for (let j = 0; j < k; j++) {
      const gj = this.frontierG[gOff + j];
      gIn[j] = sNow[j];
      gIn[k + p + j] = gj;
      gIn[2 * k + p + j] = gj - sNow[j];
    }
    for (let j = 0; j < p; j++) gIn[k + j] = pNow[j];
    return gIn;
  }

  onNremSleep() {
    this.onSleepBoundary();
    if (this.plasticityFrozen || this.bufSize < 128) return;
    for (let i = 0; i < 24; i++) {
      this._trainStep(48, 0.015, null, i % 2 === 0);
    }
    let rec = 0;
    const nets = [
      this.actor,
      this.vNet,
      this.q1,
      this.q2,
      this.dyn1,
      this.dyn2,
      this.gcsl,
    ];
    if (this.anticipationV32 && this.vSlow !== null && this.qSlow !== null) {
      nets.push(this.vSlow, this.qSlow);
    }
    for (const net of nets) {
      rec += net.sleepHygiene(this.rng, 0.9985);
    }
    this.recycledUnitsTotal += rec;
  }

  exportState(maxReplay = 512, precision = 'f64', includeOpt = true) {
    const fc = this.frontierCount;
    const nKeep = Math.min(this.bufSize, Math.max(0, maxReplay | 0));
    let replayPack = null;
    if (nKeep > 0) {
      const order = new Int32Array(nKeep);
      if (this.bufSize < this.cap) {
        const startI = this.bufSize - nKeep;
        for (let i = 0; i < nKeep; i++) order[i] = startI + i;
      } else {
        for (let i = 0; i < nKeep; i++) {
          order[i] = (((this.bufPtr - nKeep + i) % this.cap) + this.cap) % this.cap;
        }
      }
      const oldToNew = new Map();
      for (let i = 0; i < nKeep; i++) oldToNew.set(order[i], i);
      const posMapped = [];
      for (const oldP of this.posIndices) {
        if (oldToNew.has(oldP)) posMapped.push(oldToNew.get(oldP));
      }
      const gather = (buf, stride) => {
        const out = new Float64Array(nKeep * stride);
        for (let i = 0; i < nKeep; i++) {
          const src = order[i] * stride;
          out.set(buf.subarray(src, src + stride), i * stride);
        }
        return out;
      };
      const gather1 = (buf, isU8 = false) => {
        const out = isU8 ? new Uint8Array(nKeep) : new Float64Array(nKeep);
        for (let i = 0; i < nKeep; i++) out[i] = buf[order[i]];
        return out;
      };
      replayPack = {
        n: nKeep,
        x: packTypedArray(gather(this.bufX, this.dX), [nKeep, this.dX], precision),
        s: packTypedArray(gather(this.bufS, this.k), [nKeep, this.k], precision),
        p: packTypedArray(gather(this.bufP, this.p), [nKeep, this.p], precision),
        xn: packTypedArray(gather(this.bufXn, this.dX), [nKeep, this.dX], precision),
        sn: packTypedArray(gather(this.bufSn, this.k), [nKeep, this.k], precision),
        pn: packTypedArray(gather(this.bufPn, this.p), [nKeep, this.p], precision),
        a: packTypedArray(gather(this.bufA, this.p), [nKeep, this.p], precision),
        r: packTypedArray(gather1(this.bufR), [nKeep], precision),
        delayed: packTypedArray(gather1(this.bufDelayed), [nKeep], precision),
        credit: packTypedArray(gather1(this.bufCredit), [nKeep], precision),
        done: packTypedArray(gather1(this.bufDone, true), [nKeep], precision, true),
        time: packTypedArray(gather1(this.bufTime), [nKeep], precision),
        pos_indices: posMapped,
      };
    }

    const out = {
      rng_state: this.rng._m._state >>> 0,
      log_alpha: this.logAlpha,
      m_alpha: this.mAlpha,
      v_alpha: this.vAlpha,
      alpha_step: this.alphaStep,
      total_macro_steps: this.totalMacroSteps,
      total_updates: this.totalUpdates,
      recycled_units_total: this.recycledUnitsTotal,
      mean_meal_credit: this.meanMealCredit,
      meal_count: this.mealCount,
      last_meal_time: this.lastMealTime,
      delayed_credit_links: this.delayedCreditLinks,
      last_wm_loss: this.lastWmLoss,
      r_bar: this.rBar,
      frontier_count: fc,
      frontier_goals_reached: this.frontierGoalsReached,
      frontier_g: packTypedArray(this.frontierG.subarray(0, fc * this.k), [fc, this.k], precision),
      frontier_visits: packTypedArray(this.frontierVisits.subarray(0, fc), [fc], precision),
      frontier_rare: packTypedArray(this.frontierRare.subarray(0, fc), [fc], precision),
      frontier_yield: packTypedArray(this.frontierYield.subarray(0, fc), [fc], precision),
      actor: this.actor.exportState(precision, includeOpt),
      v_net: this.vNet.exportState(precision, includeOpt),
      v_tgt: this.vTgt.exportState(precision, includeOpt),
      q1: this.q1.exportState(precision, includeOpt),
      q2: this.q2.exportState(precision, includeOpt),
      dyn_1: this.dyn1.exportState(precision, includeOpt),
      dyn_2: this.dyn2.exportState(precision, includeOpt),
      gcsl: this.gcsl.exportState(precision, includeOpt),
      replay: replayPack,
    };
    if (this.anticipationV32 && this.vSlow !== null && this.vSlowTgt !== null && this.qSlow !== null) {
      out.v_slow = this.vSlow.exportState(precision, includeOpt);
      out.v_slow_tgt = this.vSlowTgt.exportState(precision, includeOpt);
      out.q_slow = this.qSlow.exportState(precision, includeOpt);
    }
    return out;
  }

  loadState(st) {
    this.rng._m._state = Number(st.rng_state) >>> 0;
    this.logAlpha = Number(st.log_alpha);
    this.mAlpha = Number(st.m_alpha);
    this.vAlpha = Number(st.v_alpha);
    this.alphaStep = Number(st.alpha_step);
    this.totalMacroSteps = Number(st.total_macro_steps);
    this.totalUpdates = Number(st.total_updates);
    this.recycledUnitsTotal = Number(st.recycled_units_total || 0);
    this.meanMealCredit = Number(st.mean_meal_credit || 0.0);
    this.mealCount = Number(st.meal_count || 0);
    this.lastMealTime = Number(st.last_meal_time !== undefined ? st.last_meal_time : -999.0);
    this.delayedCreditLinks = Number(st.delayed_credit_links || 0);
    this.lastWmLoss = Number(st.last_wm_loss !== undefined ? st.last_wm_loss : 0.08);
    this.rBar = Number(st.r_bar || 0.0);

    this.actor.loadState(st.actor);
    this.vNet.loadState(st.v_net);
    this.vTgt.loadState(st.v_tgt);
    this.q1.loadState(st.q1);
    this.q2.loadState(st.q2);
    this.dyn1.loadState(st.dyn_1);
    this.dyn2.loadState(st.dyn_2);
    this.gcsl.loadState(st.gcsl);
    if (
      this.anticipationV32 &&
      st.v_slow &&
      this.vSlow !== null &&
      this.vSlowTgt !== null &&
      this.qSlow !== null
    ) {
      this.vSlow.loadState(st.v_slow);
      this.vSlowTgt.loadState(st.v_slow_tgt);
      this.qSlow.loadState(st.q_slow);
    }

    const fc = Number(st.frontier_count || 0);
    this.frontierCount = fc;
    this.frontierGoalsReached = Number(st.frontier_goals_reached || 0);
    if (fc > 0) {
      this.frontierG.set(unpackTypedArray(st.frontier_g).subarray(0, fc * this.k), 0);
      this.frontierVisits.set(unpackTypedArray(st.frontier_visits).subarray(0, fc), 0);
      this.frontierRare.set(unpackTypedArray(st.frontier_rare).subarray(0, fc), 0);
      this.frontierYield.set(unpackTypedArray(st.frontier_yield).subarray(0, fc), 0);
    }

    const rp = st.replay;
    this.bufPtr = 0;
    this.bufSize = 0;
    this.posIndices = [];
    if (rp && Number(rp.n || 0) > 0) {
      const n = Math.min(this.cap, Number(rp.n));
      this.bufX.set(unpackTypedArray(rp.x).subarray(0, n * this.dX), 0);
      this.bufS.set(unpackTypedArray(rp.s).subarray(0, n * this.k), 0);
      this.bufP.set(unpackTypedArray(rp.p).subarray(0, n * this.p), 0);
      this.bufXn.set(unpackTypedArray(rp.xn).subarray(0, n * this.dX), 0);
      this.bufSn.set(unpackTypedArray(rp.sn).subarray(0, n * this.k), 0);
      this.bufPn.set(unpackTypedArray(rp.pn).subarray(0, n * this.p), 0);
      this.bufA.set(unpackTypedArray(rp.a).subarray(0, n * this.p), 0);
      this.bufR.set(unpackTypedArray(rp.r).subarray(0, n), 0);
      this.bufDelayed.set(unpackTypedArray(rp.delayed).subarray(0, n), 0);
      this.bufCredit.set(unpackTypedArray(rp.credit).subarray(0, n), 0);
      this.bufDone.set(unpackTypedArray(rp.done, true).subarray(0, n), 0);
      this.bufTime.set(unpackTypedArray(rp.time).subarray(0, n), 0);
      this.bufSize = n;
      this.bufPtr = n % this.cap;
      this.posIndices = (rp.pos_indices || [])
        .map((v) => Number(v))
        .filter((v) => v >= 0 && v < n);
    }

    this._hasPrev = false;
    this._prevX = null;
    this._prevS = null;
    this._prevP = null;
    this._prevA = null;
    this._ouNoise.fill(0.0);
    this._ouSweep.fill(0.0);
    this._sweepTimer = 0.0;
    this._dwellAnchorS = null;
    this._dwellTime = 0.0;
    this._stateAnchorS = null;
    this._stateDwellSec = 0.0;
    this._noCreditTime = 0.0;
    this._macroElapsed = 0.0;
    this._macroCreditAcc = 0.0;
    this._macroStoredAcc = 0.0;
    this._macroDriveDropAcc = 0.0;
    this._macroPainAcc = 0.0;
  }

  paramCount() {
    let total = 0;
    const mlps = [
      this.actor,
      this.vNet.mlp,
      this.q1,
      this.q2,
      this.dyn1,
      this.dyn2,
      this.gcsl,
    ];
    if (this.anticipationV32 && this.vSlow !== null && this.qSlow !== null) {
      mlps.push(this.vSlow.mlp, this.qSlow);
    }
    for (const mlp of mlps) {
      for (const lay of [mlp.l1, mlp.l2, mlp.l3]) {
        total += lay.w.length + lay.b.length;
      }
    }
    total += this.vNet.lin.w.length + this.vNet.lin.b.length;
    if (this.anticipationV32 && this.vSlow !== null) {
      total += this.vSlow.lin.w.length + this.vSlow.lin.b.length;
    }
    return total;
  }

  inspect() {
    const out = {
      active: this.isReady(),
      plasticity_frozen: this.plasticityFrozen,
      param_count: this.paramCount(),
      smooth_alliesthesia: this.smoothAlliesthesia,
      buf_size: this.bufSize,
      total_macro_steps: this.totalMacroSteps,
      total_updates: this.totalUpdates,
      alpha: this.alpha,
      last_v_est: this.lastVEst,
      last_td_error: this.lastTdError,
      frontier_count: this.frontierCount,
      frontier_goals_reached: this.frontierGoalsReached,
      active_goal_idx: this.activeGoalIdx,
      event_log_len: this.eventLog.length,
      delayed_credit_links: this.delayedCreditLinks,
      recycled_units: this.recycledUnitsTotal,
      last_epistemic: this.lastEpistemic,
      last_wm_loss: this.lastWmLoss,
      last_q_loss: this.lastQLoss,
      last_v_loss: this.lastVLoss,
      last_actor_loss: this.lastActorLoss,
      last_gcsl_loss: this.lastGcslLoss,
    };
    if (this.anticipationV32) {
      out.anticipation_v32 = true;
      out.last_v_slow_est = this.lastVSlowEst;
      out.r_bar = this.rBar;
      out.last_p_5ht = this.lastP5ht;
      out.state_dwell_sec = this._stateDwellSec;
      out.anticipating = this.lastAnticipating;
    }
    return out;
  }
}

