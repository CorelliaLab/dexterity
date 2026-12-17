/**
 * Exact 1-to-1 ES Module JavaScript port of organism/python/block6_analog_cortex.py.
 * Analog-Compatible Local-Learning Cortico-Hippocampal Cortex (Block 6 v4.0 — Path 2).
 *
 * Brand-new module leaving block6_cortex.js (v3.0-v3.2) 100% untouched.
 * Contains ZERO backprop methods anywhere — all credit assignment runs strictly via:
 *   1. Precision-Weighted Predictive Coding (PCN, Friston / Whittington-Bogacz / Millidge)
 *      with local dendritic shunting capacitance & optional Kolen-Pollack zero-weight-transport feedback.
 *   2. Centered +-beta Equilibrium Propagation (EqProp, Scellier-Bengio / Laborieux) on an
 *      impedance-tapered symmetric Hopfield energy circuit (zero error neurons).
 *   3. Coupled local Actor-Critic voltage/current junction + per-synapse local homeostasis
 *      and live analog silicon non-idealities (memristor write noise & finite conductance levels).
 */

import { Block6RNG } from './block6_cortex.js';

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

// Fast Float64Array matrix helpers (row-major)
function matmulAddBias(x, bs, inD, w, b, outD, out = null) {
  const y = out || new Float64Array(bs * outD);
  for (let r = 0; r < bs; r++) {
    const xOff = r * inD;
    const yOff = r * outD;
    for (let c = 0; c < outD; c++) y[yOff + c] = b[c];
    for (let k = 0; k < inD; k++) {
      const xrk = x[xOff + k];
      if (xrk === 0.0) continue;
      const wOff = k * outD;
      for (let c = 0; c < outD; c++) y[yOff + c] += xrk * w[wOff + c];
    }
  }
  return y;
}

// y = a @ B where a is (bs x m), B is (m x n)
function matmulAB(a, bs, m, bMat, n, out = null) {
  const y = out || new Float64Array(bs * n);
  y.fill(0.0);
  for (let r = 0; r < bs; r++) {
    const aOff = r * m;
    const yOff = r * n;
    for (let k = 0; k < m; k++) {
      const ark = a[aOff + k];
      if (ark === 0.0) continue;
      const bOff = k * n;
      for (let c = 0; c < n; c++) y[yOff + c] += ark * bMat[bOff + c];
    }
  }
  return y;
}

// y = a @ W^T where a is (bs x outD), W is (inD x outD) -> y is (bs x inD)
function matmulATW(a, bs, outD, w, inD, out = null) {
  const y = out || new Float64Array(bs * inD);
  for (let r = 0; r < bs; r++) {
    const aOff = r * outD;
    const yOff = r * inD;
    for (let i = 0; i < inD; i++) {
      const wOff = i * outD;
      let acc = 0.0;
      for (let c = 0; c < outD; c++) acc += a[aOff + c] * w[wOff + c];
      y[yOff + i] = acc;
    }
  }
  return y;
}

// y = scale * (a^T @ b) where a is (bs x inD), b is (bs x outD) -> (inD x outD)
function outerSumScaled(a, b, bs, inD, outD, scale) {
  const out = new Float64Array(inD * outD);
  for (let r = 0; r < bs; r++) {
    const aOff = r * inD;
    const bOff = r * outD;
    for (let i = 0; i < inD; i++) {
      const ari = a[aOff + i] * scale;
      if (ari === 0.0) continue;
      const oOff = i * outD;
      for (let c = 0; c < outD; c++) out[oOff + c] += ari * b[bOff + c];
    }
  }
  return out;
}

function colSumScaled(a, bs, dim, scale) {
  const out = new Float64Array(dim);
  for (let r = 0; r < bs; r++) {
    const off = r * dim;
    for (let c = 0; c < dim; c++) out[c] += a[off + c];
  }
  for (let c = 0; c < dim; c++) out[c] *= scale;
  return out;
}

class AnalogSynapse {
  constructor(inDim, outDim, rng, scale = null, wd = 1e-4) {
    this.inDim = inDim;
    this.outDim = outDim;
    this.wd = wd;
    const s = scale !== null ? scale : 1.0 / Math.sqrt(Math.max(1, inDim));
    const nW = inDim * outDim;
    this.w = rng.standardNormal(nW);
    for (let i = 0; i < nW; i++) this.w[i] *= s;
    this.b = new Float64Array(outDim);

    const sFb = 0.25 / Math.sqrt(Math.max(1, outDim));
    this.bFb = rng.standardNormal(outDim * inDim);
    for (let i = 0; i < this.bFb.length; i++) this.bFb[i] *= sFb;

    this.mw = new Float64Array(nW);
    this.vw = new Float64Array(nW);
    this.vw.fill(1e-8);
    this.mb = new Float64Array(outDim);
    this.vb = new Float64Array(outDim);
    this.vb.fill(1e-8);
    this.adamVw = new Float64Array(nW);
    this.adamVb = new Float64Array(outDim);
    this.stepCount = 0;
  }

  // Multiply e (bs x outDim) by feedback matrix (outDim x inDim) -> (bs x inDim)
  feedbackMul(e, bs, feedbackMode, out = null) {
    if (feedbackMode === 'kolen_pollack') {
      return matmulAB(e, bs, this.outDim, this.bFb, this.inDim, out);
    }
    return matmulATW(e, bs, this.outDim, this.w, this.inDim, out);
  }

  feedbackAlignmentCos() {
    const inD = this.inDim;
    const outD = this.outDim;
    let num = 0.0;
    let nB = 0.0;
    let nW = 0.0;
    for (let o = 0; o < outD; o++) {
      const bOff = o * inD;
      for (let i = 0; i < inD; i++) {
        const bv = this.bFb[bOff + i];
        const wv = this.w[i * outD + o];
        num += bv * wv;
        nB += bv * bv;
        nW += wv * wv;
      }
    }
    return num / Math.sqrt(nB * nW + 1e-12);
  }

  applyLocalUpdate(
    gw,
    gb,
    lr,
    optimizerMode,
    feedbackMode,
    rng,
    conductanceNoise = 0.0,
    bitPrecision = 0,
    clipNorm = 3.0
  ) {
    this.stepCount += 1;
    const nW = this.w.length;
    const outD = this.outDim;
    const inD = this.inDim;
    const wBefore = feedbackMode === 'kolen_pollack' ? this.w.slice() : null;

    if (optimizerMode === 'adam') {
      let sq = 1e-12;
      for (let i = 0; i < nW; i++) sq += gw[i] * gw[i];
      for (let i = 0; i < outD; i++) sq += gb[i] * gb[i];
      const gnorm = Math.sqrt(sq);
      const sc = gnorm > clipNorm ? clipNorm / gnorm : 1.0;

      const b1 = 0.9;
      const b2 = 0.999;
      const eps = 1e-7;
      const bc1 = 1.0 - Math.pow(0.9, this.stepCount);
      const bc2 = 1.0 - Math.pow(0.999, this.stepCount);
      const decay = this.wd > 0.0 ? 1.0 - lr * this.wd : 1.0;

      for (let i = 0; i < nW; i++) {
        const g = gw[i] * sc;
        this.mw[i] = b1 * this.mw[i] + (1.0 - b1) * g;
        this.adamVw[i] = b2 * this.adamVw[i] + (1.0 - b2) * (g * g);
        if (this.wd > 0.0) this.w[i] *= decay;
        this.w[i] -= lr * (this.mw[i] / bc1) / (Math.sqrt(this.adamVw[i] / bc2) + eps);
      }
      for (let i = 0; i < outD; i++) {
        const g = gb[i] * sc;
        this.mb[i] = b1 * this.mb[i] + (1.0 - b1) * g;
        this.adamVb[i] = b2 * this.adamVb[i] + (1.0 - b2) * (g * g);
        this.b[i] -= lr * (this.mb[i] / bc1) / (Math.sqrt(this.adamVb[i] / bc2) + eps);
      }
    } else if (optimizerMode === 'local_homeo') {
      const rhoM = 0.85;
      const rhoV = 0.992;
      const decay = this.wd > 0.0 ? 1.0 - lr * this.wd : 1.0;
      for (let i = 0; i < nW; i++) {
        const g = gw[i];
        this.mw[i] = rhoM * this.mw[i] + (1.0 - rhoM) * g;
        this.vw[i] = rhoV * this.vw[i] + (1.0 - rhoV) * (g * g);
        const step = clampScalar(this.mw[i] / (Math.sqrt(this.vw[i]) + 1e-6), -3.0, 3.0);
        if (this.wd > 0.0) this.w[i] *= decay;
        this.w[i] -= lr * step;
      }
      for (let i = 0; i < outD; i++) {
        const g = gb[i];
        this.mb[i] = rhoM * this.mb[i] + (1.0 - rhoM) * g;
        this.vb[i] = rhoV * this.vb[i] + (1.0 - rhoV) * (g * g);
        const step = clampScalar(this.mb[i] / (Math.sqrt(this.vb[i]) + 1e-6), -3.0, 3.0);
        this.b[i] -= lr * step;
      }
    } else {
      const rhoM = 0.80;
      const decay = this.wd > 0.0 ? 1.0 - lr * this.wd : 1.0;
      const stepGain = lr * 8.0;
      for (let i = 0; i < nW; i++) {
        this.mw[i] = rhoM * this.mw[i] + (1.0 - rhoM) * gw[i];
        if (this.wd > 0.0) this.w[i] *= decay;
        this.w[i] -= stepGain * clampScalar(this.mw[i], -1.5, 1.5);
      }
      for (let i = 0; i < outD; i++) {
        this.mb[i] = rhoM * this.mb[i] + (1.0 - rhoM) * gb[i];
        this.b[i] -= stepGain * clampScalar(this.mb[i], -1.5, 1.5);
      }
    }

    if (conductanceNoise > 0.0) {
      const sig = conductanceNoise * Math.max(0.002, Math.sqrt(lr) * 0.25);
      const nw = rng.standardNormal(nW);
      for (let i = 0; i < nW; i++) this.w[i] += nw[i] * sig;
      const nb = rng.standardNormal(outD);
      for (let i = 0; i < outD; i++) this.b[i] += nb[i] * sig;
    }

    if (bitPrecision > 0) {
      const levels = (1 << (bitPrecision | 0)) - 1;
      const wMax = 1.6;
      const stepQ = (2.0 * wMax) / levels;
      const uQ = rng.uniformArray(0.0, 1.0, nW);
      for (let i = 0; i < nW; i++) {
        const wCl = clampScalar(this.w[i], -wMax, wMax);
        const scaled = (wCl + wMax) / stepQ;
        const fl = Math.floor(scaled);
        const prob = scaled - fl;
        const qIdx = fl + (uQ[i] < prob ? 1.0 : 0.0);
        this.w[i] = clampScalar(qIdx * stepQ - wMax, -wMax, wMax);
      }
    }

    if (feedbackMode === 'kolen_pollack' && wBefore !== null) {
      const kpDecay = 3e-4;
      const keep = 1.0 - kpDecay;
      for (let i = 0; i < inD; i++) {
        const wOff = i * outD;
        for (let o = 0; o < outD; o++) {
          const dwAct = this.w[wOff + o] - wBefore[wOff + o];
          this.w[wOff + o] *= keep;
          this.bFb[o * inD + i] = keep * this.bFb[o * inD + i] + dwAct;
        }
      }
    }
  }

  copyFrom(other, tau = 1.0) {
    if (tau >= 1.0) {
      this.w.set(other.w);
      this.b.set(other.b);
      this.bFb.set(other.bFb);
    } else {
      const omt = 1.0 - tau;
      for (let i = 0; i < this.w.length; i++) this.w[i] = omt * this.w[i] + tau * other.w[i];
      for (let i = 0; i < this.b.length; i++) this.b[i] = omt * this.b[i] + tau * other.b[i];
      for (let i = 0; i < this.bFb.length; i++) this.bFb[i] = omt * this.bFb[i] + tau * other.bFb[i];
    }
  }

  shrink(factor) {
    for (let i = 0; i < this.w.length; i++) this.w[i] *= factor;
    for (let i = 0; i < this.bFb.length; i++) this.bFb[i] *= factor;
  }

  exportState(precision = 'f64', includeOpt = true) {
    const out = {
      w: packTypedArray(this.w, [this.inDim, this.outDim], precision),
      b: packTypedArray(this.b, [this.outDim], precision),
      b_fb: packTypedArray(this.bFb, [this.outDim, this.inDim], precision),
      step_count: this.stepCount,
    };
    if (includeOpt) {
      out.mw = packTypedArray(this.mw, [this.inDim, this.outDim], precision);
      out.vw = packTypedArray(this.vw, [this.inDim, this.outDim], precision);
      out.mb = packTypedArray(this.mb, [this.outDim], precision);
      out.vb = packTypedArray(this.vb, [this.outDim], precision);
      out.adam_vw = packTypedArray(this.adamVw, [this.inDim, this.outDim], precision);
      out.adam_vb = packTypedArray(this.adamVb, [this.outDim], precision);
    }
    return out;
  }

  loadState(st) {
    this.w = unpackTypedArray(st.w);
    this.b = unpackTypedArray(st.b);
    if (st.b_fb) {
      this.bFb = unpackTypedArray(st.b_fb);
    } else {
      this.bFb = new Float64Array(this.outDim * this.inDim);
      for (let i = 0; i < this.inDim; i++) {
        for (let o = 0; o < this.outDim; o++) {
          this.bFb[o * this.inDim + i] = this.w[i * this.outDim + o];
        }
      }
    }
    this.stepCount = Number(st.step_count || 0);
    if (st.mw) {
      this.mw = unpackTypedArray(st.mw);
      this.vw = unpackTypedArray(st.vw);
      this.mb = unpackTypedArray(st.mb);
      this.vb = unpackTypedArray(st.vb);
      this.adamVw = unpackTypedArray(st.adam_vw);
      this.adamVb = unpackTypedArray(st.adam_vb);
    } else {
      this.mw = new Float64Array(this.w.length);
      this.vw = new Float64Array(this.w.length);
      this.vw.fill(1e-8);
      this.mb = new Float64Array(this.b.length);
      this.vb = new Float64Array(this.b.length);
      this.vb.fill(1e-8);
      this.adamVw = new Float64Array(this.w.length);
      this.adamVb = new Float64Array(this.b.length);
      this.stepCount = 0;
    }
  }
}

export class AnalogLayerNet {
  static EQPROP_LAMBDA = 0.25;
  static PCN_LAMBDA = 0.20;

  constructor(inDim, h1Dim, h2Dim, outDim, rng, outScale = null, wd = 1e-4) {
    this.inDim = inDim;
    this.h1Dim = h1Dim;
    this.h2Dim = h2Dim;
    this.outDim = outDim;
    this.l1 = new AnalogSynapse(inDim, h1Dim, rng, null, wd);
    this.l2 = new AnalogSynapse(h1Dim, h2Dim, rng, null, wd);
    this.l3 = new AnalogSynapse(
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
  }

  _eqpropRelax(x, bs, s1Init, s2Init, s3Init, nudgeOut, steps, eta = 0.65, recordTrace = false) {
    const lam = AnalogLayerNet.EQPROP_LAMBDA;
    const ome = 1.0 - eta;
    const h1D = this.h1Dim;
    const h2D = this.h2Dim;
    const outD = this.outDim;
    const xw1b1 = matmulAddBias(x, bs, this.inDim, this.l1.w, this.l1.b, h1D);

    let s1 = s1Init.slice();
    let s2 = s2Init.slice();
    let s3 = s3Init.slice();
    const fb1 = new Float64Array(bs * h1D);
    const fwd2 = new Float64Array(bs * h2D);
    const fb2 = new Float64Array(bs * h2D);
    const fwd3 = new Float64Array(bs * outD);
    const trace = [];

    for (let st = 0; st < steps; st++) {
      matmulATW(s2, bs, h2D, this.l2.w, h1D, fb1);
      let res1 = 0.0;
      for (let i = 0; i < s1.length; i++) {
        const tgt = Math.tanh(xw1b1[i] + lam * fb1[i]);
        const nv = ome * s1[i] + eta * tgt;
        if (recordTrace) {
          const d = nv - s1[i];
          res1 += d * d;
        }
        s1[i] = nv;
      }

      matmulAddBias(s1, bs, h1D, this.l2.w, this.l2.b, h2D, fwd2);
      matmulATW(s3, bs, outD, this.l3.w, h2D, fb2);
      let res2 = 0.0;
      for (let i = 0; i < s2.length; i++) {
        const tgt = Math.tanh(fwd2[i] + lam * fb2[i]);
        const nv = ome * s2[i] + eta * tgt;
        if (recordTrace) {
          const d = nv - s2[i];
          res2 += d * d;
        }
        s2[i] = nv;
      }

      matmulAddBias(s2, bs, h2D, this.l3.w, this.l3.b, outD, fwd3);
      let res3 = 0.0;
      for (let i = 0; i < s3.length; i++) {
        const tgt = nudgeOut !== null ? fwd3[i] + nudgeOut[i] : fwd3[i];
        const nv = ome * s3[i] + eta * tgt;
        if (recordTrace) {
          const d = nv - s3[i];
          res3 += d * d;
        }
        s3[i] = nv;
      }

      if (recordTrace) {
        trace.push(res1 / s1.length + res2 / s2.length + res3 / s3.length);
      }
    }
    return { s1, s2, s3, trace };
  }

  forward(x, bs, engine = 'pcn', eqpropFreeSteps = 5, trackEma = false) {
    const z1 = matmulAddBias(x, bs, this.inDim, this.l1.w, this.l1.b, this.h1Dim);
    let r1 = new Float64Array(z1.length);
    for (let i = 0; i < z1.length; i++) r1[i] = Math.tanh(z1[i]);
    const z2 = matmulAddBias(r1, bs, this.h1Dim, this.l2.w, this.l2.b, this.h2Dim);
    let r2 = new Float64Array(z2.length);
    for (let i = 0; i < z2.length; i++) r2[i] = Math.tanh(z2[i]);
    let out = matmulAddBias(r2, bs, this.h2Dim, this.l3.w, this.l3.b, this.outDim);

    if (engine === 'eqprop') {
      const eq = this._eqpropRelax(x, bs, r1, r2, out, null, eqpropFreeSteps, 0.65, false);
      r1 = eq.s1;
      r2 = eq.s2;
      out = eq.s3;
    }

    if (trackEma) {
      const invBs = 1.0 / bs;
      for (let c = 0; c < this.h1Dim; c++) {
        let s = 0.0;
        for (let r = 0; r < bs; r++) s += Math.abs(r1[r * this.h1Dim + c]);
        this.h1Ema[c] = 0.985 * this.h1Ema[c] + 0.015 * (s * invBs);
      }
      for (let c = 0; c < this.h2Dim; c++) {
        let s = 0.0;
        for (let r = 0; r < bs; r++) s += Math.abs(r2[r * this.h2Dim + c]);
        this.h2Ema[c] = 0.985 * this.h2Ema[c] + 0.015 * (s * invBs);
      }
    }
    return out;
  }

  computeLocalUpdates(
    x,
    bs,
    gOut,
    engine = 'pcn',
    feedbackMode = 'symmetric',
    relaxSteps = 8,
    pcnBeta = 0.08,
    pcnEta = 0.55,
    eqpropBetaEff = 0.05,
    recordDiag = false
  ) {
    if (engine === 'eqprop') {
      return this._computeEqPropUpdates(x, bs, gOut, feedbackMode, relaxSteps, eqpropBetaEff, recordDiag);
    }
    return this._computePcnUpdates(x, bs, gOut, feedbackMode, relaxSteps, pcnBeta, pcnEta, recordDiag);
  }

  _computePcnUpdates(x, bs, gOut, feedbackMode, relaxSteps, beta, eta, recordDiag) {
    const lam = AnalogLayerNet.PCN_LAMBDA;
    const invLam = 1.0 / lam;
    const invLam2 = invLam * invLam;
    const invBeta = 1.0 / beta;
    const h1D = this.h1Dim;
    const h2D = this.h2Dim;
    const outD = this.outDim;

    const mu1 = matmulAddBias(x, bs, this.inDim, this.l1.w, this.l1.b, h1D);
    const z1 = mu1.slice();
    const r1 = new Float64Array(z1.length);
    for (let i = 0; i < z1.length; i++) r1[i] = Math.tanh(z1[i]);
    const mu2_0 = matmulAddBias(r1, bs, h1D, this.l2.w, this.l2.b, h2D);
    const z2 = mu2_0.slice();
    const r2 = new Float64Array(z2.length);
    for (let i = 0; i < z2.length; i++) r2[i] = Math.tanh(z2[i]);
    const mu3_0 = matmulAddBias(r2, bs, h2D, this.l3.w, this.l3.b, outD);

    const z3 = new Float64Array(mu3_0.length);
    for (let i = 0; i < z3.length; i++) z3[i] = mu3_0[i] - beta * gOut[i];

    // Local dendritic shunting capacitance C_{l,i} = 1 + lam * sum_j W_{l+1,ij}^2
    const c2Inv = new Float64Array(h2D);
    for (let i = 0; i < h2D; i++) {
      let s = 0.0;
      const off = i * outD;
      for (let j = 0; j < outD; j++) s += this.l3.w[off + j] * this.l3.w[off + j];
      c2Inv[i] = 1.0 / (1.0 + lam * s);
    }
    const c1Inv = new Float64Array(h1D);
    for (let i = 0; i < h1D; i++) {
      let s = 0.0;
      const off = i * h2D;
      for (let j = 0; j < h2D; j++) s += this.l2.w[off + j] * this.l2.w[off + j];
      c1Inv[i] = 1.0 / (1.0 + lam * s);
    }

    const e1 = new Float64Array(z1.length);
    const e2 = new Float64Array(z2.length);
    const e3 = new Float64Array(z3.length);
    for (let i = 0; i < z3.length; i++) e3[i] = z3[i] - mu3_0[i];

    const mu2 = new Float64Array(z2.length);
    const mu3 = new Float64Array(z3.length);
    const fb3 = new Float64Array(z2.length);
    const fb2 = new Float64Array(z1.length);
    const feTrace = [];

    if (recordDiag) {
      let s3 = 0.0;
      for (let i = 0; i < e3.length; i++) s3 += e3[i] * e3[i];
      feTrace.push(0.5 * lam * lam * (s3 / e3.length) * invBeta * invBeta);
    }

    mu2.set(mu2_0);
    for (let st = 0; st < relaxSteps; st++) {
      for (let i = 0; i < z2.length; i++) r2[i] = Math.tanh(z2[i]);
      matmulAddBias(r2, bs, h2D, this.l3.w, this.l3.b, outD, mu3);
      for (let i = 0; i < z3.length; i++) e3[i] = z3[i] - mu3[i];
      for (let i = 0; i < z2.length; i++) e2[i] = z2[i] - mu2[i];

      this.l3.feedbackMul(e3, bs, feedbackMode, fb3);
      for (let r = 0; r < bs; r++) {
        const off = r * h2D;
        for (let c = 0; c < h2D; c++) {
          const idx = off + c;
          const tp = 1.0 - r2[idx] * r2[idx];
          const dz = (-e2[idx] + lam * tp * fb3[idx]) * c2Inv[c];
          z2[idx] += eta * dz;
        }
      }

      for (let i = 0; i < z2.length; i++) e2[i] = z2[i] - mu2[i];
      for (let i = 0; i < z1.length; i++) e1[i] = z1[i] - mu1[i];

      this.l2.feedbackMul(e2, bs, feedbackMode, fb2);
      for (let r = 0; r < bs; r++) {
        const off = r * h1D;
        for (let c = 0; c < h1D; c++) {
          const idx = off + c;
          const tp = 1.0 - r1[idx] * r1[idx];
          const dz = (-e1[idx] + lam * tp * fb2[idx]) * c1Inv[c];
          z1[idx] += eta * dz;
        }
      }
      for (let i = 0; i < z1.length; i++) r1[i] = Math.tanh(z1[i]);
      matmulAddBias(r1, bs, h1D, this.l2.w, this.l2.b, h2D, mu2);

      if (recordDiag) {
        let s1 = 0.0;
        let s2 = 0.0;
        let s3 = 0.0;
        for (let i = 0; i < e1.length; i++) s1 += e1[i] * e1[i];
        for (let i = 0; i < e2.length; i++) s2 += e2[i] * e2[i];
        for (let i = 0; i < e3.length; i++) s3 += e3[i] * e3[i];
        feTrace.push(
          0.5 * (s1 / e1.length + lam * (s2 / e2.length) + lam * lam * (s3 / e3.length)) * invBeta * invBeta
        );
      }
    }

    for (let i = 0; i < z2.length; i++) r2[i] = Math.tanh(z2[i]);
    for (let i = 0; i < z1.length; i++) e1[i] = z1[i] - mu1[i];
    for (let i = 0; i < z2.length; i++) e2[i] = z2[i] - mu2[i];
    matmulAddBias(r2, bs, h2D, this.l3.w, this.l3.b, outD, mu3);
    for (let i = 0; i < z3.length; i++) e3[i] = z3[i] - mu3[i];

    const gw3 = outerSumScaled(r2, e3, bs, h2D, outD, -invBeta);
    const gb3 = colSumScaled(e3, bs, outD, -invBeta);
    const gw2 = outerSumScaled(r1, e2, bs, h1D, h2D, -invBeta * invLam);
    const gb2 = colSumScaled(e2, bs, h2D, -invBeta * invLam);
    const gw1 = outerSumScaled(x, e1, bs, this.inDim, h1D, -invBeta * invLam2);
    const gb1 = colSumScaled(e1, bs, h1D, -invBeta * invLam2);

    const gxRaw = this.l1.feedbackMul(e1, bs, feedbackMode);
    const gX = new Float64Array(gxRaw.length);
    const sGx = -invBeta * invLam2;
    for (let i = 0; i < gX.length; i++) gX[i] = gxRaw[i] * sGx;

    const diag = {};
    if (recordDiag) {
      let s1 = 0.0;
      let s2 = 0.0;
      let s3 = 0.0;
      for (let i = 0; i < e1.length; i++) s1 += e1[i] * e1[i];
      for (let i = 0; i < e2.length; i++) s2 += e2[i] * e2[i];
      for (let i = 0; i < e3.length; i++) s3 += e3[i] * e3[i];
      diag.fe_trace = feTrace;
      diag.layer_energies = [
        0.5 * (s1 / e1.length) * invBeta * invBeta * invLam2 * invLam2,
        0.5 * (s2 / e2.length) * invBeta * invBeta * invLam2,
        0.5 * (s3 / e3.length) * invBeta * invBeta,
      ];
    }
    return { grads: [gw1, gb1, gw2, gb2, gw3, gb3], gX, diag };
  }

  _computeEqPropUpdates(x, bs, gOut, feedbackMode, relaxSteps, betaEff, recordDiag) {
    const lam = AnalogLayerNet.EQPROP_LAMBDA;
    const alpha1 = 1.0;
    const alpha2 = lam;
    const alpha3 = lam * lam;
    const beta = alpha3 * betaEff;
    const nudgeNeg = new Float64Array(gOut.length);
    const nudgePos = new Float64Array(gOut.length);
    for (let i = 0; i < gOut.length; i++) {
      nudgeNeg[i] = -betaEff * gOut[i];
      nudgePos[i] = betaEff * gOut[i];
    }

    const z1 = matmulAddBias(x, bs, this.inDim, this.l1.w, this.l1.b, this.h1Dim);
    const s1_0 = new Float64Array(z1.length);
    for (let i = 0; i < z1.length; i++) s1_0[i] = Math.tanh(z1[i]);
    const z2 = matmulAddBias(s1_0, bs, this.h1Dim, this.l2.w, this.l2.b, this.h2Dim);
    const s2_0 = new Float64Array(z2.length);
    for (let i = 0; i < z2.length; i++) s2_0[i] = Math.tanh(z2[i]);
    const s3_0 = matmulAddBias(s2_0, bs, this.h2Dim, this.l3.w, this.l3.b, this.outDim);

    const tFree = Math.max(5, Math.min(8, relaxSteps));
    const eqF = this._eqpropRelax(x, bs, s1_0, s2_0, s3_0, null, tFree, 0.65, false);

    const tNudge = Math.max(6, relaxSteps);
    const eqP = this._eqpropRelax(x, bs, eqF.s1, eqF.s2, eqF.s3, nudgeNeg, tNudge, 0.65, recordDiag);
    const eqM = this._eqpropRelax(x, bs, eqF.s1, eqF.s2, eqF.s3, nudgePos, tNudge, 0.65, false);

    const inv2b = 1.0 / (2.0 * beta);
    const c1 = alpha1 * inv2b;
    const c2 = alpha2 * inv2b;
    const c3 = alpha3 * inv2b;

    const ds1 = new Float64Array(eqP.s1.length);
    for (let i = 0; i < ds1.length; i++) ds1[i] = eqP.s1[i] - eqM.s1[i];
    const ds2 = new Float64Array(eqP.s2.length);
    for (let i = 0; i < ds2.length; i++) ds2[i] = eqP.s2[i] - eqM.s2[i];
    const ds3 = new Float64Array(eqP.s3.length);
    for (let i = 0; i < ds3.length; i++) ds3[i] = eqP.s3[i] - eqM.s3[i];

    const gw1 = outerSumScaled(x, ds1, bs, this.inDim, this.h1Dim, -c1);
    const gb1 = colSumScaled(ds1, bs, this.h1Dim, -c1);

    const gw2P = outerSumScaled(eqP.s1, eqP.s2, bs, this.h1Dim, this.h2Dim, -c2);
    const gw2M = outerSumScaled(eqM.s1, eqM.s2, bs, this.h1Dim, this.h2Dim, c2);
    for (let i = 0; i < gw2P.length; i++) gw2P[i] += gw2M[i];
    const gb2 = colSumScaled(ds2, bs, this.h2Dim, -c2);

    const gw3P = outerSumScaled(eqP.s2, eqP.s3, bs, this.h2Dim, this.outDim, -c3);
    const gw3M = outerSumScaled(eqM.s2, eqM.s3, bs, this.h2Dim, this.outDim, c3);
    for (let i = 0; i < gw3P.length; i++) gw3P[i] += gw3M[i];
    const gb3 = colSumScaled(ds3, bs, this.outDim, -c3);

    const gxRaw = this.l1.feedbackMul(ds1, bs, feedbackMode);
    const gX = new Float64Array(gxRaw.length);
    for (let i = 0; i < gX.length; i++) gX[i] = -c1 * gxRaw[i];

    const diag = {};
    if (recordDiag) {
      const invB2 = 1.0 / Math.max(1e-12, betaEff * betaEff);
      diag.fe_trace = eqP.trace.map((v) => v * invB2);
      const scale = 0.5 / betaEff;
      let e1s = 0.0;
      let e2s = 0.0;
      let e3s = 0.0;
      for (let i = 0; i < ds1.length; i++) {
        const v = ds1[i] * scale;
        e1s += v * v;
      }
      for (let i = 0; i < ds2.length; i++) {
        const v = ds2[i] * scale;
        e2s += v * v;
      }
      for (let i = 0; i < ds3.length; i++) {
        const v = ds3[i] * scale;
        e3s += v * v;
      }
      diag.layer_energies = [
        0.5 * (e1s / ds1.length),
        0.5 * (e2s / ds2.length),
        0.5 * (e3s / ds3.length),
      ];
    }
    return { grads: [gw1, gb1, gw2P, gb2, gw3P, gb3], gX, diag };
  }

  learnStep(
    x,
    bs,
    gOut,
    lr,
    engine,
    feedbackMode,
    optimizerMode,
    relaxSteps,
    rng,
    conductanceNoise = 0.0,
    bitPrecision = 0,
    recordDiag = false
  ) {
    const { grads, gX, diag } = this.computeLocalUpdates(
      x,
      bs,
      gOut,
      engine,
      feedbackMode,
      relaxSteps,
      0.08,
      0.55,
      0.05,
      recordDiag
    );
    const [gw1, gb1, gw2, gb2, gw3, gb3] = grads;
    this.l3.applyLocalUpdate(gw3, gb3, lr, optimizerMode, feedbackMode, rng, conductanceNoise, bitPrecision);
    this.l2.applyLocalUpdate(gw2, gb2, lr, optimizerMode, feedbackMode, rng, conductanceNoise, bitPrecision);
    this.l1.applyLocalUpdate(gw1, gb1, lr, optimizerMode, feedbackMode, rng, conductanceNoise, bitPrecision);
    return { gX, grads, diag };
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
    const pairs = [
      [this.h1Ema, this.l1, this.l2],
      [this.h2Ema, this.l2, this.l3],
    ];
    for (const [ema, prevL, nextL] of pairs) {
      const dormant = [];
      for (let i = 0; i < ema.length; i++) {
        if (ema[i] < 0.015) dormant.push(i);
      }
      const nRec = Math.min(2, dormant.length);
      if (nRec > 0) {
        const sIn = 1.0 / Math.sqrt(Math.max(1, prevL.inDim));
        for (let k = 0; k < nRec; k++) {
          const idx = dormant[k];
          const wCol = rng.standardNormal(prevL.inDim);
          for (let r = 0; r < prevL.inDim; r++) {
            const pIdx = r * prevL.outDim + idx;
            prevL.w[pIdx] = wCol[r] * sIn;
            prevL.mw[pIdx] = 0.0;
            prevL.vw[pIdx] = 1e-8;
            prevL.adamVw[pIdx] = 0.0;
          }
          prevL.b[idx] = 0.0;
          prevL.mb[idx] = 0.0;
          prevL.vb[idx] = 1e-8;
          prevL.adamVb[idx] = 0.0;
          const fbRow = rng.standardNormal(prevL.inDim);
          const fbOff = idx * prevL.inDim;
          for (let r = 0; r < prevL.inDim; r++) prevL.bFb[fbOff + r] = fbRow[r] * (0.25 * sIn);

          const nOff = idx * nextL.outDim;
          for (let c = 0; c < nextL.outDim; c++) {
            nextL.w[nOff + c] = 0.0;
            nextL.mw[nOff + c] = 0.0;
            nextL.vw[nOff + c] = 1e-8;
            nextL.adamVw[nOff + c] = 0.0;
            nextL.bFb[c * nextL.inDim + idx] = 0.0;
          }
          ema[idx] = 0.25;
          recycled += 1;
        }
      }
    }
    return recycled;
  }

  meanKpAlignment() {
    return (
      this.l1.feedbackAlignmentCos() +
      this.l2.feedbackAlignmentCos() +
      this.l3.feedbackAlignmentCos()
    ) / 3.0;
  }

  exportState(precision = 'f64', includeOpt = true) {
    return {
      l1: this.l1.exportState(precision, includeOpt),
      l2: this.l2.exportState(precision, includeOpt),
      l3: this.l3.exportState(precision, includeOpt),
      h1_ema: packTypedArray(this.h1Ema, [this.h1Dim], precision),
      h2_ema: packTypedArray(this.h2Ema, [this.h2Dim], precision),
    };
  }

  loadState(st) {
    this.l1.loadState(st.l1);
    this.l2.loadState(st.l2);
    this.l3.loadState(st.l3);
    this.h1Ema = unpackTypedArray(st.h1_ema);
    this.h2Ema = unpackTypedArray(st.h2_ema);
  }
}

class AnalogResidualValueNet {
  constructor(dX, kSensors, hDim, rng) {
    this.dX = dX;
    this.k = kSensors;
    this.lin = new AnalogSynapse(kSensors, 1, rng, 0.05, 2e-4);
    this.mlp = new AnalogLayerNet(dX, hDim, hDim, 1, rng, 0.08, 2e-4);
  }

  forward(x, bs, engine = 'pcn', eqpropFreeSteps = 5, trackEma = false) {
    const outM = this.mlp.forward(x, bs, engine, eqpropFreeSteps, trackEma);
    const out = new Float64Array(bs);
    const k = this.k;
    const dX = this.dX;
    const lw = this.lin.w;
    const lb = this.lin.b[0];
    for (let r = 0; r < bs; r++) {
      let acc = lb;
      const off = r * dX;
      for (let j = 0; j < k; j++) acc += x[off + j] * lw[j];
      out[r] = acc + outM[r];
    }
    return out;
  }

  learnStep(
    x,
    bs,
    gOut,
    lrLin,
    lrMlp,
    engine,
    feedbackMode,
    optimizerMode,
    relaxSteps,
    rng,
    conductanceNoise = 0.0,
    bitPrecision = 0,
    recordDiag = false
  ) {
    const k = this.k;
    const dX = this.dX;
    const gwL = new Float64Array(k);
    let gbL = 0.0;
    for (let r = 0; r < bs; r++) {
      const g = gOut[r];
      gbL += g;
      const off = r * dX;
      for (let j = 0; j < k; j++) gwL[j] += x[off + j] * g;
    }
    this.lin.applyLocalUpdate(
      gwL,
      new Float64Array([gbL]),
      lrLin,
      optimizerMode,
      feedbackMode,
      rng,
      conductanceNoise,
      bitPrecision
    );
    const { grads, diag } = this.mlp.learnStep(
      x,
      bs,
      gOut,
      lrMlp,
      engine,
      feedbackMode,
      optimizerMode,
      relaxSteps,
      rng,
      conductanceNoise,
      bitPrecision,
      recordDiag
    );
    return { grads, diag };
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

function observerReadOnlyRefCosine(net, x, bs, gOut, localGrads, engine) {
  const [gw1Loc, , gw2Loc, , gw3Loc] = localGrads;
  let gw1Ref;
  let gw2Ref;
  let gw3Ref;
  if (engine === 'eqprop') {
    const ref = net._computeEqPropUpdates(x, bs, gOut, 'symmetric', 20, 1e-4, false);
    [gw1Ref, , gw2Ref, , gw3Ref] = ref.grads;
  } else {
    const z1 = matmulAddBias(x, bs, net.inDim, net.l1.w, net.l1.b, net.h1Dim);
    const r1 = new Float64Array(z1.length);
    for (let i = 0; i < z1.length; i++) r1[i] = Math.tanh(z1[i]);
    const z2 = matmulAddBias(r1, bs, net.h1Dim, net.l2.w, net.l2.b, net.h2Dim);
    const r2 = new Float64Array(z2.length);
    for (let i = 0; i < z2.length; i++) r2[i] = Math.tanh(z2[i]);

    gw3Ref = outerSumScaled(r2, gOut, bs, net.h2Dim, net.outDim, 1.0);
    const gh2 = matmulATW(gOut, bs, net.outDim, net.l3.w, net.h2Dim);
    const dz2 = new Float64Array(gh2.length);
    for (let i = 0; i < dz2.length; i++) dz2[i] = gh2[i] * (1.0 - r2[i] * r2[i]);
    gw2Ref = outerSumScaled(r1, dz2, bs, net.h1Dim, net.h2Dim, 1.0);
    const gh1 = matmulATW(dz2, bs, net.h2Dim, net.l2.w, net.h1Dim);
    const dz1 = new Float64Array(gh1.length);
    for (let i = 0; i < dz1.length; i++) dz1[i] = gh1[i] * (1.0 - r1[i] * r1[i]);
    gw1Ref = outerSumScaled(x, dz1, bs, net.inDim, net.h1Dim, 1.0);
  }
  let num = 0.0;
  let nLoc = 0.0;
  let nRef = 0.0;
  const pairs = [
    [gw1Loc, gw1Ref],
    [gw2Loc, gw2Ref],
    [gw3Loc, gw3Ref],
  ];
  for (const [a, b] of pairs) {
    for (let i = 0; i < a.length; i++) {
      num += a[i] * b[i];
      nLoc += a[i] * a[i];
      nRef += b[i] * b[i];
    }
  }
  return clampScalar(num / Math.sqrt(nLoc * nRef + 1e-18), -1.0, 1.0);
}

export class Block6AnalogCortex {
  static ACT_SCALE = 0.92;
  static LOG_STD_MIN = -2.6;
  static LOG_STD_MAX = 0.0;
  static DS_SCALE = 8.0;
  static GAMMA = 0.95;
  static TD_LAMBDA = 0.85;

  constructor({
    numSensors,
    numProprio,
    nModes = 24,
    pairs = null,
    seed = 101,
    hiddenDim = 64,
    replayCapacity = 24000,
    engine = 'pcn',
    feedbackMode = 'symmetric',
    optimizerMode = 'adam',
    relaxSteps = 8,
    conductanceNoise = 0.0,
    bitPrecision = 0,
  }) {
    this.k = numSensors;
    this.p = numProprio;
    this.nModes = nModes;

    this.engine = engine === 'eqprop' ? 'eqprop' : 'pcn';
    this.feedbackMode = feedbackMode === 'kolen_pollack' ? 'kolen_pollack' : 'symmetric';
    this.optimizerMode = ['adam', 'local_homeo', 'local_sgd'].includes(optimizerMode)
      ? optimizerMode
      : 'adam';
    this.relaxSteps = Math.max(3, Math.min(30, relaxSteps | 0));
    this.conductanceNoise = clampScalar(Number(conductanceNoise), 0.0, 0.25);
    this.bitPrecision = Math.max(0, Math.min(16, bitPrecision | 0));

    let pairList = pairs;
    if (!pairList) {
      pairList = [];
      for (let stride = 1; stride < numSensors; stride++) {
        for (let i = 0; i < numSensors - stride; i++) {
          if (pairList.length < 18) pairList.push([i, i + stride]);
        }
      }
    }
    this._pairs = pairList.map(([a, b]) => [a, b]);
    this.nPairs = this._pairs.length;
    this._pairI = Int32Array.from(this._pairs.map((pr) => pr[0]));
    this._pairJ = Int32Array.from(this._pairs.map((pr) => pr[1]));

    this.dX = 3 * numSensors + this.nPairs + numProprio + 2;
    this.hDim = hiddenDim;
    this.rng = new Block6RNG((seed + 6001) >>> 0);

    // 1. Actor
    this.actor = new AnalogLayerNet(this.dX, hiddenDim, hiddenDim, 2 * this.p, this.rng, 0.10);
    this.logAlpha = Math.log(0.025);
    this.mAlpha = 0.0;
    this.vAlpha = 0.0;
    this.alphaStep = 0;
    this.baseTargetEntropy = -0.55 * this.p;

    // 2. Linear-Skip V + Polyak Target
    this.vNet = new AnalogResidualValueNet(this.dX, this.k, hiddenDim, this.rng);
    this.vTgt = new AnalogResidualValueNet(this.dX, this.k, hiddenDim, this.rng);
    this.vTgt.copyFrom(this.vNet, 1.0);

    // 3. Twin Critics Q1, Q2
    const qIn = this.dX + this.p;
    this.q1 = new AnalogLayerNet(qIn, hiddenDim, hiddenDim, 1, this.rng, 0.12);
    this.q2 = new AnalogLayerNet(qIn, hiddenDim, hiddenDim, 1, this.rng, 0.12);

    // 4. 2-Member Dynamics + Reward Ensemble
    const dynOut = this.k + this.p + 1;
    this.dyn1 = new AnalogLayerNet(qIn, 56, 56, dynOut, this.rng, 0.18);
    this.dyn2 = new AnalogLayerNet(qIn, 56, 56, dynOut, this.rng, 0.18);

    // 5. GCSL / HER Policy
    const gcslIn = 3 * this.k + this.p;
    this.gcsl = new AnalogLayerNet(gcslIn, 48, 48, this.p, this.rng, 0.15);

    // 6. Episodic Replay Ring Buffer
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
    this.bufDone = new Uint8Array(this.cap);
    this.bufTime = new Float64Array(this.cap);
    this.bufPtr = 0;
    this.bufSize = 0;
    this.totalMacroSteps = 0;
    this.posIndices = [];

    // 7. Frontier Archive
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

    // 8. Multi-Minute Macro Event Log
    this.eventLog = [];
    this.eventLogCap = 512;
    this.meanMealCredit = 0.0;
    this.mealCount = 0;
    this.lastMealTime = -999.0;
    this.delayedCreditLinks = 0;

    // 9. OU Processes
    this._ouNoise = new Float64Array(this.p);
    this._ouSweep = new Float64Array(this.p);
    this._sweepTimer = 0.0;

    // Step state
    this._hasPrev = false;
    this._prevX = null;
    this._prevS = null;
    this._prevP = null;
    this._prevA = null;
    this._dwellAnchorS = null;
    this._dwellTime = 0.0;
    this._noCreditTime = 0.0;
    this._macroElapsed = 0.0;
    this._macroCreditAcc = 0.0;
    this._macroStoredAcc = 0.0;
    this._macroDriveDropAcc = 0.0;
    this._macroPainAcc = 0.0;

    // Telemetry
    this.lastAction = new Float64Array(this.p);
    this.lastVEst = 0.0;
    this.lastTdError = 0.0;
    this.lastEpistemic = 0.0;
    this.lastWmLoss = 0.5;
    this.lastQLoss = 0.0;
    this.lastVLoss = 0.0;
    this.lastActorLoss = 0.0;
    this.lastGcslLoss = 0.0;
    this.totalUpdates = 0;
    this.recycledUnitsTotal = 0;
    this.plasticityFrozen = false;
    this.lastFeTrace = [];
    this.lastLayerEnergies = [0.0, 0.0, 0.0];
    this.lastCosV = 1.0;
    this.lastCosQ = 1.0;
    this.lastCosActor = 1.0;
    this.lastCosDyn = 1.0;
    this.lastKpAlign = 1.0;
  }

  setAnalogConfig(cfg = {}) {
    const engine = cfg.engine;
    const fb = cfg.feedback_mode !== undefined ? cfg.feedback_mode : cfg.feedbackMode;
    const opt = cfg.optimizer_mode !== undefined ? cfg.optimizer_mode : cfg.optimizerMode;
    const rSteps = cfg.relax_steps !== undefined ? cfg.relax_steps : cfg.relaxSteps;
    const cNoise = cfg.conductance_noise !== undefined ? cfg.conductance_noise : cfg.conductanceNoise;
    const bPrec = cfg.bit_precision !== undefined ? cfg.bit_precision : cfg.bitPrecision;
    if (engine === 'pcn' || engine === 'eqprop') this.engine = engine;
    if (fb === 'symmetric' || fb === 'kolen_pollack') this.feedbackMode = fb;
    if (opt === 'adam' || opt === 'local_homeo' || opt === 'local_sgd') this.optimizerMode = opt;
    if (rSteps !== undefined && rSteps !== null) this.relaxSteps = Math.max(3, Math.min(30, rSteps | 0));
    if (cNoise !== undefined && cNoise !== null) this.conductanceNoise = clampScalar(Number(cNoise), 0.0, 0.25);
    if (bPrec !== undefined && bPrec !== null) this.bitPrecision = Math.max(0, Math.min(16, bPrec | 0));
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

  _eqFreeSteps() {
    return Math.max(5, Math.min(7, this.relaxSteps));
  }

  _computeContrastBatch(s, bs) {
    const nP = this.nPairs;
    const out = new Float64Array(bs * nP);
    if (nP === 0) return out;
    const k = this.k;
    for (let r = 0; r < bs; r++) {
      const sOff = r * k;
      const oOff = r * nP;
      for (let m = 0; m < nP; m++) {
        const si = s[sOff + this._pairI[m]];
        const sj = s[sOff + this._pairJ[m]];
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

  buildInput(sFast, sMemMed, sMemSlow, sDeltaMem, proprio, eFast, eSlow, hStar) {
    const arr = new Float64Array(this.dX);
    const k = this.k;
    const npC = this.nPairs;
    const p = this.p;
    const sArr = Float64Array.from(sFast);
    for (let i = 0; i < k; i++) {
      arr[i] = sArr[i];
      arr[k + i] = sDeltaMem[i];
      arr[2 * k + i] = this._prevS !== null ? Math.tanh(5.0 * (sArr[i] - this._prevS[i])) : 0.0;
    }
    if (npC > 0) {
      const cVec = this._computeContrastBatch(sArr, 1);
      for (let m = 0; m < npC; m++) arr[3 * k + m] = cVec[m];
    }
    const off = 3 * k + npC;
    for (let j = 0; j < p; j++) arr[off + j] = proprio[j];
    arr[off + p] = clampScalar(hStar - eFast, -0.5, 1.0);
    arr[off + p + 1] = clampScalar(hStar - eSlow, -0.5, 1.0);
    return arr;
  }

  _actorSample(x, bs, trackEma = false, deterministic = false) {
    const raw = this.actor.forward(x, bs, this.engine, this._eqFreeSteps(), trackEma);
    const p = this.p;
    const halfSpan = 0.5 * (Block6AnalogCortex.LOG_STD_MAX - Block6AnalogCortex.LOG_STD_MIN);
    const mid = 0.5 * (Block6AnalogCortex.LOG_STD_MAX + Block6AnalogCortex.LOG_STD_MIN);
    const mu = new Float64Array(bs * p);
    const std = new Float64Array(bs * p);
    const tLs = new Float64Array(bs * p);
    const logStd = new Float64Array(bs * p);
    for (let r = 0; r < bs; r++) {
      const rOff = r * 2 * p;
      const pOff = r * p;
      for (let j = 0; j < p; j++) {
        mu[pOff + j] = raw[rOff + j];
        const tl = Math.tanh(raw[rOff + p + j]);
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
      let lp = 0.0;
      const pOff = r * p;
      for (let j = 0; j < p; j++) {
        const idx = pOff + j;
        const u = mu[idx] + std[idx] * eps[idx];
        const t = Math.tanh(u);
        th[idx] = t;
        act[idx] = Block6AnalogCortex.ACT_SCALE * t;
        lp += -0.5 * (eps[idx] * eps[idx] + 2.0 * logStd[idx] + log2Pi) - Math.log(1.0 - t * t + 1e-6);
      }
      logProb[r] = lp;
    }
    return { act, logProb, mu, std, eps, th, tLs };
  }

  _actorMean(x, bs) {
    const raw = this.actor.forward(x, bs, this.engine, this._eqFreeSteps(), false);
    const p = this.p;
    const out = new Float64Array(bs * p);
    for (let r = 0; r < bs; r++) {
      const rOff = r * 2 * p;
      const oOff = r * p;
      for (let j = 0; j < p; j++) {
        out[oOff + j] = Block6AnalogCortex.ACT_SCALE * Math.tanh(raw[rOff + j]);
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
      xa.set(x.subarray(r * dX, (r + 1) * dX), r * qIn);
      xa.set(a.subarray(r * p, (r + 1) * p), r * qIn + dX);
    }
    return xa;
  }

  _imagineStep(x, a, bs) {
    const xa = this._concatXA(x, a, bs);
    const ef = this._eqFreeSteps();
    const p1 = this.dyn1.forward(xa, bs, this.engine, ef, false);
    const p2 = this.dyn2.forward(xa, bs, this.engine, ef, false);
    const k = this.k;
    const npC = this.nPairs;
    const p = this.p;
    const dX = this.dX;
    const dynOut = k + p + 1;
    const kp = k + p;

    const xNext = x.slice();
    const sNextAll = new Float64Array(bs * k);
    const rHat = new Float64Array(bs);
    const uEpi = new Float64Array(bs);
    for (let r = 0; r < bs; r++) {
      const dOff = r * dynOut;
      const xOff = r * dX;
      const sOff = r * k;
      let disSq = 0.0;
      for (let j = 0; j < kp; j++) {
        const diff = p1[dOff + j] - p2[dOff + j];
        disSq += diff * diff;
      }
      uEpi[r] = Math.min(0.45, Math.sqrt(disSq / kp + 1e-8) * 0.85);
      rHat[r] = clampScalar(0.5 * (p1[dOff + kp] + p2[dOff + kp]), -0.2, 6.0);

      for (let j = 0; j < k; j++) {
        const dsHat = clampScalar(0.5 * (p1[dOff + j] + p2[dOff + j]) / Block6AnalogCortex.DS_SCALE, -0.8, 0.8);
        const sn = clampScalar(x[xOff + j] + dsHat, 0.0, 1.2);
        sNextAll[sOff + j] = sn;
        xNext[xOff + j] = sn;
        xNext[xOff + k + j] = Math.tanh(0.92 * x[xOff + k + j] + 3.6 * dsHat);
        xNext[xOff + 2 * k + j] = Math.tanh(5.0 * dsHat);
      }
      const offP = xOff + 3 * k + npC;
      for (let j = 0; j < p; j++) {
        const dpHat = clampScalar(0.5 * (p1[dOff + k + j] + p2[dOff + k + j]), -1.2, 1.2);
        xNext[offP + j] = clampScalar(x[offP + j] + dpHat, -1.0, 1.0);
      }
    }
    if (npC > 0) {
      const cAll = this._computeContrastBatch(sNextAll, bs);
      for (let r = 0; r < bs; r++) {
        const xOff = r * dX + 3 * k;
        const cOff = r * npC;
        for (let m = 0; m < npC; m++) xNext[xOff + m] = cAll[cOff + m];
      }
    }
    return { xNext, rHat, uEpi };
  }

  _predictEpistemic(x, a, bs) {
    const xa = this._concatXA(x, a, bs);
    const ef = this._eqFreeSteps();
    const p1 = this.dyn1.forward(xa, bs, this.engine, ef, false);
    const p2 = this.dyn2.forward(xa, bs, this.engine, ef, false);
    const kp = this.k + this.p;
    const dynOut = kp + 1;
    const uEpi = new Float64Array(bs);
    for (let r = 0; r < bs; r++) {
      const off = r * dynOut;
      let disSq = 0.0;
      for (let j = 0; j < kp; j++) {
        const d = p1[off + j] - p2[off + j];
        disSq += d * d;
      }
      uEpi[r] = Math.min(0.45, Math.sqrt(disSq / kp + 1e-8) * 0.85);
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
    this._macroElapsed = 0.0;
    this._macroCreditAcc = 0.0;
    this._macroStoredAcc = 0.0;
    this._macroDriveDropAcc = 0.0;
    this._macroPainAcc = 0.0;
    this.activeGoalIdx = -1;
    this.activeGoalTimer = 0.0;
    this._ouNoise.fill(0.0);
  }

  _gatherRows(buf, indices, rowLen) {
    const bs = indices.length;
    const out = new Float64Array(bs * rowLen);
    for (let r = 0; r < bs; r++) {
      const srcOff = indices[r] * rowLen;
      out.set(buf.subarray(srcOff, srcOff + rowLen), r * rowLen);
    }
    return out;
  }

  _computeFreshTdLambda(indices, horizon = 8) {
    const bs = indices.length;
    const stepR = Array.from({ length: horizon }, () => new Float64Array(bs));
    const stepVnext = Array.from({ length: horizon }, () => new Float64Array(bs));
    const stepDone = Array.from({ length: horizon }, () => new Uint8Array(bs));
    const stepValid = Array.from({ length: horizon }, () => new Uint8Array(bs));

    const alive = new Uint8Array(bs);
    alive.fill(1);
    const writeHead = this.bufPtr % this.cap;
    const ef = this._eqFreeSteps();
    const curArr = new Int32Array(bs);

    for (let h = 0; h < horizon; h++) {
      let anyAlive = false;
      for (let i = 0; i < bs; i++) {
        const cur = (indices[i] + h) % this.cap;
        curArr[i] = cur;
        if (h > 0 && cur === writeHead) alive[i] = 0;
        if (alive[i]) anyAlive = true;
      }
      if (!anyAlive) break;
      const xnH = this._gatherRows(this.bufXn, curArr, this.dX);
      const vnH = this.vTgt.forward(xnH, bs, this.engine, ef, false);
      for (let i = 0; i < bs; i++) {
        stepValid[h][i] = alive[i];
        const cur = curArr[i];
        stepR[h][i] = this.bufR[cur] + this.bufDelayed[cur];
        stepDone[h][i] = this.bufDone[cur];
        stepVnext[h][i] = vnH[i];
        if (this.bufDone[cur]) alive[i] = 0;
      }
    }

    const gam = Block6AnalogCortex.GAMMA;
    const lam = Block6AnalogCortex.TD_LAMBDA;
    const oneMLam = 1.0 - lam;
    const g = new Float64Array(bs);
    const hasNext = new Uint8Array(bs);
    for (let h = horizon - 1; h >= 0; h--) {
      for (let i = 0; i < bs; i++) {
        if (!stepValid[h][i]) continue;
        const boot = hasNext[i] ? oneMLam * stepVnext[h][i] + lam * g[i] : stepVnext[h][i];
        g[i] = stepR[h][i] + (stepDone[h][i] ? 0.0 : gam * boot);
        hasNext[i] = 1;
      }
    }
    for (let i = 0; i < bs; i++) g[i] = clampScalar(g[i], -0.2, 12.0);
    return g;
  }

  _updateFrontierArchive(sNow, deltaSMax, nowTime, credit) {
    const k = this.k;
    for (let i = 0; i < this.frontierCount; i++) this.frontierVisits[i] *= 0.9985;
    let idx = -1;
    if (this.frontierCount > 0) {
      let bestD = Infinity;
      let nearest = 0;
      for (let i = 0; i < this.frontierCount; i++) {
        let dSq = 0.0;
        const off = i * k;
        for (let j = 0; j < k; j++) {
          const d = this.frontierG[off + j] - sNow[j];
          dSq += d * d;
        }
        const dist = Math.sqrt(dSq);
        if (dist < bestD) {
          bestD = dist;
          nearest = i;
        }
      }
      if (bestD <= 0.28) idx = nearest;
    }

    if (idx < 0) {
      if (this.frontierCount < this.frontierCap) {
        idx = this.frontierCount;
        this.frontierCount += 1;
      } else {
        let bestEv = -Infinity;
        idx = 0;
        for (let i = 0; i < this.frontierCap; i++) {
          const sc = this.frontierVisits[i] - 8.0 * this.frontierYield[i] - 4.0 * this.frontierRare[i];
          if (sc > bestEv) {
            bestEv = sc;
            idx = i;
          }
        }
      }
      this.frontierG.set(sNow, idx * k);
      this.frontierVisits[idx] = 0.0;
      this.frontierRare[idx] = 0.0;
      this.frontierYield[idx] = 0.0;
    } else {
      const off = idx * k;
      for (let j = 0; j < k; j++) this.frontierG[off + j] = 0.95 * this.frontierG[off + j] + 0.05 * sNow[j];
    }

    this.frontierVisits[idx] += 1.0;
    if (deltaSMax > 0.40) this.frontierRare[idx] = Math.min(1.5, this.frontierRare[idx] + 0.35);
    this.recentFrontiers.push([nowTime, idx]);
    if (this.recentFrontiers.length > 64) this.recentFrontiers.shift();

    if (credit > 0.02) {
      for (const [tV, fIdx] of this.recentFrontiers) {
        const age = nowTime - tV;
        if (age >= 0.0 && age <= 15.0) {
          const wAge = Math.exp(-age / 6.0);
          this.frontierYield[fIdx] = Math.min(3.0, this.frontierYield[fIdx] + 0.35 * credit * wAge);
        }
      }
    }

    if (this.activeGoalIdx >= 0 && this.activeGoalIdx < this.frontierCount) {
      const off = this.activeGoalIdx * k;
      let dSq = 0.0;
      for (let j = 0; j < k; j++) {
        const d = sNow[j] - this.frontierG[off + j];
        dSq += d * d;
      }
      if (Math.sqrt(dSq) < 0.26) {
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
      ds[j] = sNow[j] - sPrev[j];
      if (ds[j] < minDs) minDs = ds[j];
      if (ds[j] > maxDs) maxDs = ds[j];
    }
    let linkedIdx = null;
    if (minDs < -0.45 && (credit <= 0.02 || maxDs > 0.35)) {
      this.eventLog.push({
        time: nowTime,
        replayIdx,
        sPrev: sPrev.slice(),
        sNow: sNow.slice(),
        ds: ds.slice(),
        minDs,
        frontierPrev: frontierPrevIdx,
        credited: false,
      });
      if (this.eventLog.length > this.eventLogCap) this.eventLog.shift();
    }

    if (credit >= 0.18) {
      const isWindfall = this.mealCount >= 3 && credit > 1.50 * Math.max(0.24, this.meanMealCredit);
      if (isWindfall && this.eventLog.length > 0) {
        let bestEv = null;
        let bestSim = 0.72;
        for (let i = this.eventLog.length - 1; i >= 0; i--) {
          const ev = this.eventLog[i];
          const age = nowTime - ev.time;
          if (age < 14.0) continue;
          if (age > 600.0) break;
          if (ev.credited || ev.minDs >= -0.45) continue;
          let activeCnt = 0;
          let dot = 0.0;
          let nEvSq = 0.0;
          let nNowSq = 0.0;
          for (let j = 0; j < k; j++) {
            if (Math.abs(ev.ds[j]) < 0.25) {
              const a = ev.sNow[j];
              const b = sNow[j];
              if (a > 0.30) activeCnt += 1;
              dot += a * b;
              nEvSq += a * a;
              nNowSq += b * b;
            }
          }
          if (activeCnt < 2) continue;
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
    if (this.frontierCount < 2) return -1;
    const fc = this.frontierCount;
    const k = this.k;
    const eligible = new Uint8Array(fc);
    let anyElig = false;
    for (let i = 0; i < fc; i++) {
      let dSq = 0.0;
      const off = i * k;
      for (let j = 0; j < k; j++) {
        const d = this.frontierG[off + j] - sNow[j];
        dSq += d * d;
      }
      let ok = Math.sqrt(dSq) > minDist;
      if (ok && requireRare) {
        ok = this.frontierRare[i] > 0.30 || this.frontierYield[i] > 0.25 || this.frontierVisits[i] < 6.0;
      }
      if (ok) {
        eligible[i] = 1;
        anyElig = true;
      }
    }
    if (!anyElig) return -1;
    const u = this.rng.uniformArray(0.0, 1.0, fc);
    let bestI = -1;
    let bestSc = -Infinity;
    for (let i = 0; i < fc; i++) {
      const sc = eligible[i]
        ? (1.0 + 1.2 * this.frontierRare[i]) / Math.sqrt(1.0 + this.frontierVisits[i]) +
          1.8 * this.frontierYield[i] +
          0.25 * u[i]
        : -1e9;
      if (sc > bestSc) {
        bestSc = sc;
        bestI = i;
      }
    }
    return bestI;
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
        for (let i = 0; i < nRp; i++) chosen[i] = this.posIndices[pLen - 40 + r1[i]];
        for (let i = 0; i < nPos - nRp; i++) chosen[nRp + i] = this.posIndices[r2[i]];
      } else {
        const r1 = this.rng.integersArray(0, pLen, nPos);
        for (let i = 0; i < nPos; i++) chosen[i] = this.posIndices[r1[i]];
      }
      const back = this.rng.integersArray(0, 24, nPos);
      for (let i = 0; i < nPos; i++) {
        let cand = (((chosen[i] - back[i]) % this.cap) + this.cap) % this.cap;
        if (n < this.cap && cand >= n) cand = n - 1;
        idx[nRec + i] = cand;
      }
    }

    if (nUni > 0) {
      const rU = this.rng.integersArray(0, n, nUni);
      for (let i = 0; i < nUni; i++) idx[nRec + nPos + i] = rU[i];
    }
    return idx;
  }

  _trainVQActorOnIndices(
    qIdx,
    curiosityScale = 0.01,
    targetEntropyOverride = null,
    updateActor = true,
    tauV = 0.025
  ) {
    const bs = qIdx.length;
    const xB = this._gatherRows(this.bufX, qIdx, this.dX);
    const aB = this._gatherRows(this.bufA, qIdx, this.p);
    const xnB = this._gatherRows(this.bufXn, qIdx, this.dX);
    const r1 = new Float64Array(bs);
    for (let i = 0; i < bs; i++) r1[i] = this.bufR[qIdx[i]] + this.bufDelayed[qIdx[i]];

    if (curiosityScale > 0.0) {
      const uEpi = this._predictEpistemic(xB, aB, bs);
      for (let i = 0; i < bs; i++) r1[i] += curiosityScale * uEpi[i];
    }

    const eng = this.engine;
    const fb = this.feedbackMode;
    const opt = this.optimizerMode;
    const rsteps = this.relaxSteps;
    const cnoise = this.conductanceNoise;
    const bprec = this.bitPrecision;
    const ef = this._eqFreeSteps();
    const sampleDiag = this.totalUpdates % 12 === 0;

    // 1. State Critic V(x)
    const yV = this._computeFreshTdLambda(qIdx, 8);
    const vPred = this.vNet.forward(xB, bs, eng, ef, true);
    const { loss: lv, grad: gv } = huberGrad(vPred, yV, 1.5);
    if (sampleDiag) {
      const { grads: vGradsLoc, diag: vDiag } = this.vNet.learnStep(
        xB,
        bs,
        gv,
        4.5e-3,
        2.6e-3,
        eng,
        fb,
        opt,
        rsteps,
        this.rng,
        cnoise,
        bprec,
        true
      );
      if (vDiag.fe_trace) this.lastFeTrace = vDiag.fe_trace;
      if (vDiag.layer_energies) this.lastLayerEnergies = vDiag.layer_energies;
      this.lastCosV = observerReadOnlyRefCosine(this.vNet.mlp, xB, bs, gv, vGradsLoc, eng);
    } else {
      this.vNet.learnStep(xB, bs, gv, 4.5e-3, 2.6e-3, eng, fb, opt, rsteps, this.rng, cnoise, bprec, false);
    }
    this.lastVLoss = lv;

    // 2. Twin Critics Q1, Q2
    const vNext = this.vTgt.forward(xnB, bs, eng, ef, false);
    const y1 = new Float64Array(bs);
    for (let i = 0; i < bs; i++) {
      const vn = this.bufDone[qIdx[i]] ? 0.0 : Block6AnalogCortex.GAMMA * vNext[i];
      y1[i] = clampScalar(r1[i] + vn, -0.2, 12.0);
    }
    const xaB = this._concatXA(xB, aB, bs);
    const q1Pred = this.q1.forward(xaB, bs, eng, ef, true);
    const q2Pred = this.q2.forward(xaB, bs, eng, ef, true);
    const { loss: lq1, grad: gq1 } = huberGrad(q1Pred, y1, 1.5);
    const { loss: lq2, grad: gq2 } = huberGrad(q2Pred, y1, 1.5);
    const { grads: q1Grads } = this.q1.learnStep(
      xaB,
      bs,
      gq1,
      2.6e-3,
      eng,
      fb,
      opt,
      rsteps,
      this.rng,
      cnoise,
      bprec
    );
    this.q2.learnStep(xaB, bs, gq2, 2.6e-3, eng, fb, opt, rsteps, this.rng, cnoise, bprec);
    if (sampleDiag) {
      this.lastCosQ = observerReadOnlyRefCosine(this.q1, xaB, bs, gq1, q1Grads, eng);
    }
    this.lastQLoss = 0.5 * (lq1 + lq2);

    // 3. Coupled Local Actor-Critic Junction (zero backprop through Q)
    if (updateActor) {
      const { act: actPi, logProb: logpPi, std, eps, th, tLs } = this._actorSample(xB, bs, true, false);
      const xapi = this._concatXA(xB, actPi, bs);
      const q1Pi = this.q1.forward(xapi, bs, eng, ef, false);
      const q2Pi = this.q2.forward(xapi, bs, eng, ef, false);
      const invBs = 1.0 / bs;
      const alphaF = this.alpha;

      const gQ1Out = new Float64Array(bs);
      const gQ2Out = new Float64Array(bs);
      let actLossSum = 0.0;
      for (let i = 0; i < bs; i++) {
        const useQ1 = q1Pi[i] <= q2Pi[i];
        const qMin = useQ1 ? q1Pi[i] : q2Pi[i];
        actLossSum += alphaF * logpPi[i] - qMin;
        gQ1Out[i] = useQ1 ? -invBs : 0.0;
        gQ2Out[i] = useQ1 ? 0.0 : -invBs;
      }
      this.lastActorLoss = actLossSum * invBs;

      const { gX: gxa1 } = this.q1.computeLocalUpdates(xapi, bs, gQ1Out, eng, fb, rsteps);
      const { gX: gxa2 } = this.q2.computeLocalUpdates(xapi, bs, gQ2Out, eng, fb, rsteps);

      const p = this.p;
      const dX = this.dX;
      const qIn = dX + p;
      const halfSpan = 0.5 * (Block6AnalogCortex.LOG_STD_MAX - Block6AnalogCortex.LOG_STD_MIN);
      const gActorRaw = new Float64Array(bs * 2 * p);
      for (let r = 0; r < bs; r++) {
        const qaOff = r * qIn + dX;
        const pOff = r * p;
        const outOff = r * 2 * p;
        for (let j = 0; j < p; j++) {
          const gAct = gxa1[qaOff + j] + gxa2[qaOff + j];
          const idx = pOff + j;
          const thV = th[idx];
          const sech2 = 1.0 - thV * thV;
          const dSquashDu = (2.0 * thV * sech2) / (sech2 + 1e-6);
          const gUFromQ = gAct * Block6AnalogCortex.ACT_SCALE * sech2;
          const gMu = gUFromQ + alphaF * invBs * dSquashDu;
          const se = std[idx] * eps[idx];
          const gLogStd = gUFromQ * se + alphaF * invBs * (-1.0 + dSquashDu * se);
          const tlv = tLs[idx];
          gActorRaw[outOff + j] = gMu;
          gActorRaw[outOff + p + j] = gLogStd * halfSpan * (1.0 - tlv * tlv);
        }
      }

      const { grads: actGrads } = this.actor.learnStep(
        xB,
        bs,
        gActorRaw,
        2.0e-3,
        eng,
        fb,
        opt,
        rsteps,
        this.rng,
        cnoise,
        bprec
      );
      if (sampleDiag) {
        this.lastCosActor = observerReadOnlyRefCosine(this.actor, xB, bs, gActorRaw, actGrads, eng);
      }

      const hTgt = targetEntropyOverride !== null ? targetEntropyOverride : this.baseTargetEntropy;
      let gAlphaSum = 0.0;
      for (let i = 0; i < bs; i++) gAlphaSum += -(logpPi[i] + hTgt);
      const gAlpha = gAlphaSum * invBs;
      this.alphaStep += 1;
      let stepA;
      if (opt === 'adam') {
        this.mAlpha = 0.9 * this.mAlpha + 0.1 * gAlpha;
        this.vAlpha = 0.999 * this.vAlpha + 0.001 * gAlpha * gAlpha;
        const mHat = this.mAlpha / (1.0 - Math.pow(0.9, this.alphaStep));
        const vHat = this.vAlpha / (1.0 - Math.pow(0.999, this.alphaStep));
        stepA = (5.0e-4 * mHat) / (Math.sqrt(vHat) + 1e-7);
      } else {
        stepA = 5.0e-4 * clampScalar(gAlpha, -2.0, 2.0);
      }
      this.logAlpha = clampScalar(this.logAlpha - stepA, Math.log(0.004), Math.log(0.045));
    }

    this.vTgt.copyFrom(this.vNet, tauV);
    if (sampleDiag) {
      if (fb === 'kolen_pollack') {
        this.lastKpAlign =
          (this.vNet.mlp.meanKpAlignment() +
            this.q1.meanKpAlignment() +
            this.actor.meanKpAlignment() +
            this.dyn1.meanKpAlignment()) /
          4.0;
      } else {
        this.lastKpAlign = 1.0;
      }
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
    for (let kPass = 0; kPass < 3; kPass++) {
      const anchors = this.rng.integersArray(0, this.bufSize, 24);
      const qIdx = new Int32Array(seq.length + 24);
      for (let i = 0; i < seq.length; i++) qIdx[i] = seq[i];
      for (let i = 0; i < 24; i++) qIdx[seq.length + i] = anchors[i];
      this.totalUpdates += 1;
      this._trainVQActorOnIndices(qIdx, curiosityScale, null, kPass === 2, 0.06);
    }
  }

  _trainStep(batchSize = 48, curiosityScale = 0.01, targetEntropyOverride = null, trainAux = true) {
    if (this.bufSize < Math.max(batchSize + 12, 64)) return;
    this.totalUpdates += 1;
    const qIdx = this._sampleCriticBatch(batchSize);
    this._trainVQActorOnIndices(qIdx, curiosityScale, targetEntropyOverride, true, 0.025);

    if (trainAux) {
      const eng = this.engine;
      const fb = this.feedbackMode;
      const opt = this.optimizerMode;
      const rsteps = this.relaxSteps;
      const cnoise = this.conductanceNoise;
      const bprec = this.bitPrecision;
      const ef = this._eqFreeSteps();

      const wmAll = this._sampleCriticBatch(batchSize);
      const validList = [];
      for (let i = 0; i < wmAll.length; i++) {
        if (!this.bufDone[wmAll[i]]) validList.push(wmAll[i]);
      }
      if (validList.length >= 8) {
        const wmIdx = Int32Array.from(validList);
        const wBs = wmIdx.length;
        const xW = this._gatherRows(this.bufX, wmIdx, this.dX);
        const aW = this._gatherRows(this.bufA, wmIdx, this.p);
        const sW = this._gatherRows(this.bufS, wmIdx, this.k);
        const snW = this._gatherRows(this.bufSn, wmIdx, this.k);
        const pW = this._gatherRows(this.bufP, wmIdx, this.p);
        const pnW = this._gatherRows(this.bufPn, wmIdx, this.p);
        const dynOut = this.k + this.p + 1;
        const yDyn = new Float64Array(wBs * dynOut);
        for (let r = 0; r < wBs; r++) {
          const yOff = r * dynOut;
          const sOff = r * this.k;
          const pOff = r * this.p;
          for (let j = 0; j < this.k; j++) yDyn[yOff + j] = Block6AnalogCortex.DS_SCALE * (snW[sOff + j] - sW[sOff + j]);
          for (let j = 0; j < this.p; j++) yDyn[yOff + this.k + j] = pnW[pOff + j] - pW[pOff + j];
          yDyn[yOff + this.k + this.p] = this.bufR[wmIdx[r]] + this.bufDelayed[wmIdx[r]];
        }
        const xaw = this._concatXA(xW, aW, wBs);
        const p1 = this.dyn1.forward(xaw, wBs, eng, ef, true);
        const p2 = this.dyn2.forward(xaw, wBs, eng, ef, true);
        const { loss: l1, grad: gd1 } = huberGrad(p1, yDyn, 0.5);
        const { loss: l2, grad: gd2 } = huberGrad(p2, yDyn, 0.5);
        const { grads: d1Grads } = this.dyn1.learnStep(xaw, wBs, gd1, 3.2e-3, eng, fb, opt, rsteps, this.rng, cnoise, bprec);
        this.dyn2.learnStep(xaw, wBs, gd2, 3.2e-3, eng, fb, opt, rsteps, this.rng, cnoise, bprec);
        if (this.totalUpdates % 12 === 0) {
          this.lastCosDyn = observerReadOnlyRefCosine(this.dyn1, xaw, wBs, gd1, d1Grads, eng);
        }
        this.lastWmLoss = 0.5 * (l1 + l2);
      }

      // GCSL / HER local supervised learning
      const hIdx = this.rng.integersArray(0, this.bufSize, batchSize);
      const gcslIn = 3 * this.k + this.p;
      const gIn = new Float64Array(batchSize * gcslIn);
      const aH = new Float64Array(batchSize * this.p);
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
        const inOff = bi * gcslIn;
        const sOff = hIdx[bi] * this.k;
        const pOff = hIdx[bi] * this.p;
        const gOff = cur * this.k;
        for (let j = 0; j < this.k; j++) gIn[inOff + j] = this.bufS[sOff + j];
        for (let j = 0; j < this.p; j++) gIn[inOff + this.k + j] = this.bufP[pOff + j];
        for (let j = 0; j < this.k; j++) {
          const gv = this.bufSn[gOff + j];
          gIn[inOff + this.k + this.p + j] = gv;
          gIn[inOff + 2 * this.k + this.p + j] = gv - this.bufS[sOff + j];
        }
        for (let j = 0; j < this.p; j++) aH[bi * this.p + j] = this.bufA[pOff + j];
      }
      const rawG = this.gcsl.forward(gIn, batchSize, eng, ef, true);
      const thG = new Float64Array(rawG.length);
      const aGPred = new Float64Array(rawG.length);
      for (let i = 0; i < rawG.length; i++) {
        thG[i] = Math.tanh(rawG[i]);
        aGPred[i] = Block6AnalogCortex.ACT_SCALE * thG[i];
      }
      const { loss: lGcsl, grad: gAg } = huberGrad(aGPred, aH, 0.5);
      const gRaw = new Float64Array(rawG.length);
      for (let i = 0; i < rawG.length; i++) {
        gRaw[i] = gAg[i] * Block6AnalogCortex.ACT_SCALE * (1.0 - thG[i] * thG[i]);
      }
      this.gcsl.learnStep(gIn, batchSize, gRaw, 2.5e-3, eng, fb, opt, rsteps, this.rng, cnoise, bprec);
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
      this._dwellAnchorS = sNow.slice();
      this._dwellTime = 0.0;
    } else {
      this._noCreditTime += elapsed;
      let dNorm = Infinity;
      if (this._dwellAnchorS !== null) {
        let s2 = 0.0;
        for (let j = 0; j < this.k; j++) {
          const d = sNow[j] - this._dwellAnchorS[j];
          s2 += d * d;
        }
        dNorm = Math.sqrt(s2);
      }
      if (this._dwellAnchorS === null || dNorm > 0.07) {
        this._dwellAnchorS = sNow.slice();
        this._dwellTime = 0.0;
      } else {
        this._dwellTime += elapsed;
      }
    }

    const xNow = this.buildInput(sFast, sMemMed, sMemSlow, sDeltaMem, proprio, eFast, eSlow, hStar);
    let deltaSMax = 0.0;
    if (this._prevS !== null) {
      for (let j = 0; j < this.k; j++) {
        const d = Math.abs(sNow[j] - this._prevS[j]);
        if (d > deltaSMax) deltaSMax = d;
      }
    }
    const prevFrontier = this.recentFrontiers.length > 0 ? this.recentFrontiers[this.recentFrontiers.length - 1][1] : -1;
    if (!this.plasticityFrozen) {
      this._updateFrontierArchive(sNow, deltaSMax, nowTime, credit);
    }

    const ef = this._eqFreeSteps();
    this.lastTdError = 0.0;
    if (this._hasPrev && this._prevX !== null) {
      let rExt = 0.0;
      if (credit > 0.0) {
        const hunger = Math.max(0.0, hStar - eFast) + 0.45 * Math.max(0.0, hStar - eSlow);
        const satietySat = Math.min(
          1.0,
          Math.max(0.0, (eFast - 0.90) / 0.06) * Math.max(0.0, (eSlow - 0.90) / 0.06)
        );
        const tasteGain = 0.65 + 2.15 * (1.0 - satietySat);
        rExt =
          tasteGain * credit +
          5.2 * storedGain +
          2.2 * credit * Math.min(1.0, hunger / 0.35) +
          2.0 * driveDrop;
      }
      rExt -= 0.12 * pain;

      const vPrevT = this.vTgt.forward(this._prevX, 1, this.engine, ef, false)[0];
      const vNowT = this.vTgt.forward(xNow, 1, this.engine, ef, false)[0];
      this.lastTdError = clampScalar(rExt + Block6AnalogCortex.GAMMA * vNowT - vPrevT, -0.6, 1.4);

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
        this.bufDone[idx] = 0;
        this.bufTime[idx] = nowTime;

        const salientWin = rExt > 0.14;
        const posAt = this.posIndices.indexOf(idx);
        if (salientWin) {
          if (posAt < 0) this.posIndices.push(idx);
          if (this.posIndices.length > 1000) this.posIndices.shift();
        } else if (posAt >= 0) {
          this.posIndices.splice(posAt, 1);
        }

        const linkedIdx = this._recordAndLinkMacroEvents(nowTime, idx, this._prevS, sNow, credit, prevFrontier);

        this.bufPtr = (this.bufPtr + 1) % this.cap;
        this.bufSize = Math.min(this.cap, this.bufSize + 1);
        this.totalMacroSteps += 1;

        const sated = eFast >= 0.90 && eSlow >= 0.90;
        const stalled = (this._dwellTime >= 4.5 && this._noCreditTime >= 8.0) || this._noCreditTime >= 16.0;
        const curScale = sated || stalled ? 0.04 : 0.008;
        const hTgt = stalled || sated ? -0.25 * this.p : this.baseTargetEntropy;

        if (salientWin) this._onCaloricSwr(idx, curScale);
        if (linkedIdx !== null) this._onCaloricSwr(linkedIdx, curScale);
        if (!salientWin && linkedIdx === null && this.totalMacroSteps % 2 === 0) {
          this._trainStep(48, curScale, hTgt, this.totalMacroSteps % 4 === 0);
        }
      }
    }

    // OU noise & sweeps
    const ouRho = 0.76;
    const ouSig = Math.sqrt(1.0 - 0.76 * 0.76);
    const nVec = this.rng.standardNormal(this.p);
    for (let j = 0; j < this.p; j++) this._ouNoise[j] = ouRho * this._ouNoise[j] + ouSig * nVec[j];

    this._sweepTimer -= elapsed;
    if (this._sweepTimer <= 0.0 || pain > 0.08 || credit > 0.02) {
      const vec = this.rng.uniformArray(-0.92, 0.92, this.p);
      let vSq = 0.0;
      for (let j = 0; j < this.p; j++) vSq += vec[j] * vec[j];
      const vNorm = Math.sqrt(vSq);
      if (vNorm < 0.80) {
        const sc = 0.88 / Math.max(vNorm, 1e-4);
        for (let j = 0; j < this.p; j++) {
          vec[j] = clampScalar(vec[j] * sc, -Block6AnalogCortex.ACT_SCALE, Block6AnalogCortex.ACT_SCALE);
        }
      }
      this._ouSweep = vec;
      this._sweepTimer = this.rng.uniformScalar(0.85, 1.85);
    }

    const trueDeadlock = this._dwellTime >= 4.5 && this._noCreditTime >= 9.0;
    const deeplySated = eFast >= 0.94 && eSlow >= 0.94;
    const urgentHungry = eFast < 0.50 || eSlow < 0.35;

    if (this.activeGoalIdx >= 0) {
      this.activeGoalTimer += elapsed;
      if (this.activeGoalTimer >= 2.2 || urgentHungry || (credit > 0.02 && !deeplySated)) {
        this.activeGoalIdx = -1;
        this.activeGoalTimer = 0.0;
        if (trueDeadlock) {
          this._dwellTime = 0.0;
          this._dwellAnchorS = sNow.slice();
        }
      }
    }

    if (
      this.activeGoalIdx < 0 &&
      (trueDeadlock || (deeplySated && !urgentHungry && this.rng.random() < 0.04)) &&
      this.frontierCount >= 3
    ) {
      this.activeGoalIdx = this._selectFrontierGoal(sNow, deeplySated && !trueDeadlock);
      this.activeGoalTimer = 0.0;
    }

    let gOut = null;
    const active = this.isReady();
    let nextPrevA;
    if (active) {
      const p = this.p;
      let aChosen = new Float64Array(p);
      if (trueDeadlock && this.activeGoalIdx >= 0 && this.activeGoalIdx < this.frontierCount) {
        const gIn = new Float64Array(3 * this.k + p);
        const gOff = this.activeGoalIdx * this.k;
        for (let j = 0; j < this.k; j++) gIn[j] = sNow[j];
        for (let j = 0; j < p; j++) gIn[this.k + j] = pNow[j];
        for (let j = 0; j < this.k; j++) {
          const gv = this.frontierG[gOff + j];
          gIn[this.k + p + j] = gv;
          gIn[2 * this.k + p + j] = gv - sNow[j];
        }
        const rawG = this.gcsl.forward(gIn, 1, this.engine, ef, false);
        for (let j = 0; j < p; j++) {
          const ag = Block6AnalogCortex.ACT_SCALE * Math.tanh(rawG[j]);
          aChosen[j] = clampScalar(ag + 0.18 * this._ouNoise[j], -Block6AnalogCortex.ACT_SCALE, Block6AnalogCortex.ACT_SCALE);
        }
      } else {
        const baseK = 9;
        const kCand = baseK + 2 * p;
        const xRep = new Float64Array(kCand * this.dX);
        for (let r = 0; r < kCand; r++) xRep.set(xNow, r * this.dX);
        const { act: aCands, mu: mu0, std: std0 } = this._actorSample(xRep, kCand, false, false);
        const aMu = new Float64Array(p);
        for (let j = 0; j < p; j++) aMu[j] = Block6AnalogCortex.ACT_SCALE * Math.tanh(mu0[j]);
        aCands.set(aMu, 0);
        for (let j = 0; j < p; j++) {
          aCands[p + j] = clampScalar(aMu[j] + 0.45 * std0[j] * this._ouNoise[j], -Block6AnalogCortex.ACT_SCALE, Block6AnalogCortex.ACT_SCALE);
          aCands[2 * p + j] = this._prevA !== null ? this._prevA[j] : aMu[j];
          aCands[3 * p + j] = this._ouSweep[j];
          aCands[7 * p + j] = -this._ouSweep[j];
        }
        if (this.activeGoalIdx >= 0 && this.activeGoalIdx < this.frontierCount) {
          const gIn = new Float64Array(3 * this.k + p);
          const gOff = this.activeGoalIdx * this.k;
          for (let j = 0; j < this.k; j++) gIn[j] = sNow[j];
          for (let j = 0; j < p; j++) gIn[this.k + j] = pNow[j];
          for (let j = 0; j < this.k; j++) {
            const gv = this.frontierG[gOff + j];
            gIn[this.k + p + j] = gv;
            gIn[2 * this.k + p + j] = gv - sNow[j];
          }
          const rawG = this.gcsl.forward(gIn, 1, this.engine, ef, false);
          for (let j = 0; j < p; j++) aCands[8 * p + j] = Block6AnalogCortex.ACT_SCALE * Math.tanh(rawG[j]);
        } else {
          for (let j = 0; j < p; j++) {
            aCands[8 * p + j] = clampScalar(aMu[j] + 0.75 * this._ouSweep[j], -Block6AnalogCortex.ACT_SCALE, Block6AnalogCortex.ACT_SCALE);
          }
        }
        for (let j = 0; j < p; j++) {
          const idxP = (baseK + 2 * j) * p;
          const idxM = (baseK + 2 * j + 1) * p;
          aCands.set(aMu, idxP);
          aCands.set(aMu, idxM);
          aCands[idxP + j] = 0.90;
          aCands[idxM + j] = -0.90;
        }

        const xaC = this._concatXA(xRep, aCands, kCand);
        const q1C = this.q1.forward(xaC, kCand, this.engine, ef, false);
        const q2C = this.q2.forward(xaC, kCand, this.engine, ef, false);
        const { xNext: x1, rHat: r1, uEpi: epi1 } = this._imagineStep(xRep, aCands, kCand);
        const a1Mean = this._actorMean(x1, kCand);
        const a1 = new Float64Array(kCand * p);
        for (let i = 0; i < a1.length; i++) a1[i] = 0.55 * aCands[i] + 0.45 * a1Mean[i];
        const { xNext: x2, rHat: r2, uEpi: epi2 } = this._imagineStep(x1, a1, kCand);
        const v2 = this.vNet.forward(x2, kCand, this.engine, ef, false);

        const wmConf = clampScalar(1.0 - this.lastWmLoss / 0.16, 0.0, 1.0);
        const wMb = 0.65 * wmConf;
        const betaE = deeplySated ? 0.12 : urgentHungry ? 0.02 : 0.05;
        const gam = Block6AnalogCortex.GAMMA;

        const qPlan = new Float64Array(kCand);
        const scC = new Float64Array(kCand);
        let epiMean = 0.0;
        let qMax = -Infinity;
        let qMin = Infinity;
        let bestScI = 0;
        let bestScVal = -Infinity;
        let bestQI = 0;
        for (let i = 0; i < kCand; i++) {
          const qMf = q1C[i] <= q2C[i] ? q1C[i] : q2C[i];
          const qMb = r1[i] + gam * r2[i] + gam * gam * v2[i];
          const qp = (1.0 - wMb) * qMf + wMb * qMb;
          const ue = 0.5 * (epi1[i] + epi2[i]);
          epiMean += ue;
          qPlan[i] = qp;
          scC[i] = qp + betaE * ue;
          if (qp > qMax) {
            qMax = qp;
            bestQI = i;
          }
          if (qp < qMin) qMin = qp;
          if (scC[i] > bestScVal) {
            bestScVal = scC[i];
            bestScI = i;
          }
        }
        this.lastEpistemic = epiMean / kCand;
        this.lastVEst = qMax;

        if (!this.plasticityFrozen && qMax - qMin < 0.04 && this._noCreditTime > 2.2) {
          for (let j = 0; j < p; j++) {
            aChosen[j] = clampScalar(
              0.25 * aCands[bestScI * p + j] + 0.75 * this._ouSweep[j],
              -Block6AnalogCortex.ACT_SCALE,
              Block6AnalogCortex.ACT_SCALE
            );
          }
        } else {
          const pick = this.plasticityFrozen ? bestQI : bestScI;
          const noiseScale = this.plasticityFrozen
            ? 0.0
            : this.posIndices.length > 20 && this._noCreditTime < 6.0
            ? 0.07
            : 0.16;
          for (let j = 0; j < p; j++) {
            aChosen[j] = clampScalar(
              aCands[pick * p + j] + noiseScale * this._ouNoise[j],
              -Block6AnalogCortex.ACT_SCALE,
              Block6AnalogCortex.ACT_SCALE
            );
          }
        }
      }
      this.lastAction = aChosen;
      gOut = Array.from(aChosen);
      nextPrevA = aChosen.slice();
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

  onNremSleep() {
    this.onSleepBoundary();
    if (this.plasticityFrozen || this.bufSize < 128) return;
    for (let i = 0; i < 24; i++) {
      this._trainStep(48, 0.015, null, i % 2 === 0);
    }
    let rec = 0;
    for (const net of [this.actor, this.vNet, this.q1, this.q2, this.dyn1, this.dyn2, this.gcsl]) {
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
      const oldToNew = new Map();
      const startI = this.bufSize < this.cap ? this.bufSize - nKeep : this.bufPtr - nKeep;
      for (let i = 0; i < nKeep; i++) {
        const oldIdx = (((startI + i) % this.cap) + this.cap) % this.cap;
        order[i] = oldIdx;
        oldToNew.set(oldIdx, i);
      }
      const posMapped = [];
      for (const p of this.posIndices) {
        if (oldToNew.has(p)) posMapped.push(oldToNew.get(p));
      }
      const gather1D = (arr) => {
        const out = arr instanceof Uint8Array ? new Uint8Array(nKeep) : new Float64Array(nKeep);
        for (let i = 0; i < nKeep; i++) out[i] = arr[order[i]];
        return out;
      };
      replayPack = {
        n: nKeep,
        x: packTypedArray(this._gatherRows(this.bufX, order, this.dX), [nKeep, this.dX], precision),
        s: packTypedArray(this._gatherRows(this.bufS, order, this.k), [nKeep, this.k], precision),
        p: packTypedArray(this._gatherRows(this.bufP, order, this.p), [nKeep, this.p], precision),
        xn: packTypedArray(this._gatherRows(this.bufXn, order, this.dX), [nKeep, this.dX], precision),
        sn: packTypedArray(this._gatherRows(this.bufSn, order, this.k), [nKeep, this.k], precision),
        pn: packTypedArray(this._gatherRows(this.bufPn, order, this.p), [nKeep, this.p], precision),
        a: packTypedArray(this._gatherRows(this.bufA, order, this.p), [nKeep, this.p], precision),
        r: packTypedArray(gather1D(this.bufR), [nKeep], precision),
        delayed: packTypedArray(gather1D(this.bufDelayed), [nKeep], precision),
        done: packTypedArray(gather1D(this.bufDone), [nKeep], precision, true),
        time: packTypedArray(gather1D(this.bufTime), [nKeep], precision),
        pos_indices: posMapped,
      };
    }
    return {
      analog_cortex: true,
      engine: this.engine,
      feedback_mode: this.feedbackMode,
      optimizer_mode: this.optimizerMode,
      relax_steps: this.relaxSteps,
      conductance_noise: this.conductanceNoise,
      bit_precision: this.bitPrecision,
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
  }

  loadState(st) {
    this.setAnalogConfig(st);
    this.rng._m._state = st.rng_state >>> 0;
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

    this.actor.loadState(st.actor);
    this.vNet.loadState(st.v_net);
    this.vTgt.loadState(st.v_tgt);
    this.q1.loadState(st.q1);
    this.q2.loadState(st.q2);
    this.dyn1.loadState(st.dyn_1);
    this.dyn2.loadState(st.dyn_2);
    this.gcsl.loadState(st.gcsl);

    const fc = Number(st.frontier_count || 0);
    this.frontierCount = fc;
    this.frontierGoalsReached = Number(st.frontier_goals_reached || 0);
    if (fc > 0) {
      this.frontierG.set(unpackTypedArray(st.frontier_g), 0);
      this.frontierVisits.set(unpackTypedArray(st.frontier_visits), 0);
      this.frontierRare.set(unpackTypedArray(st.frontier_rare), 0);
      this.frontierYield.set(unpackTypedArray(st.frontier_yield), 0);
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
      this.bufDone.set(unpackTypedArray(rp.done, true).subarray(0, n), 0);
      this.bufTime.set(unpackTypedArray(rp.time).subarray(0, n), 0);
      this.bufSize = n;
      this.bufPtr = n % this.cap;
      this.posIndices = (rp.pos_indices || []).map(Number).filter((i) => i >= 0 && i < n);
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
    this._noCreditTime = 0.0;
    this._macroElapsed = 0.0;
    this._macroCreditAcc = 0.0;
    this._macroStoredAcc = 0.0;
    this._macroDriveDropAcc = 0.0;
    this._macroPainAcc = 0.0;
  }

  paramCount() {
    let total = 0;
    for (const mlp of [this.actor, this.vNet.mlp, this.q1, this.q2, this.dyn1, this.dyn2, this.gcsl]) {
      for (const lay of [mlp.l1, mlp.l2, mlp.l3]) total += lay.w.length + lay.b.length;
    }
    total += this.vNet.lin.w.length + this.vNet.lin.b.length;
    return total;
  }

  inspect() {
    const cosMean = (this.lastCosV + this.lastCosQ + this.lastCosActor + this.lastCosDyn) / 4.0;
    return {
      active: this.isReady(),
      analog_cortex: true,
      engine: this.engine,
      feedback_mode: this.feedbackMode,
      optimizer_mode: this.optimizerMode,
      relax_steps: this.relaxSteps,
      conductance_noise: this.conductanceNoise,
      bit_precision: this.bitPrecision,
      plasticity_frozen: this.plasticityFrozen,
      param_count: this.paramCount(),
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
      free_energy_trace: this.lastFeTrace.slice(),
      layer_energies: this.lastLayerEnergies.slice(),
      cos_align_v: this.lastCosV,
      cos_align_q: this.lastCosQ,
      cos_align_actor: this.lastCosActor,
      cos_align_dyn: this.lastCosDyn,
      cos_align_mean: cosMean,
      kp_fb_align: this.lastKpAlign,
    };
  }
}
