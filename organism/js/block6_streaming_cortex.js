/**
 * Exact 1-to-1 ES Module JavaScript port of organism/python/block6_streaming_cortex.py.
 * Zero-RAM-Replay Pure-Analog Streaming Cortico-Hippocampal Cortex (Block 6 v4.1).
 *
 * Brand-new standalone module leaving block6_cortex.js (v3.0-v3.2) and
 * block6_analog_cortex.js (v4.0) 100% untouched (zero diff).
 *
 * Closes every remaining digital proxy from Design Note 06 Section 5:
 *   1. Strictly `batch = 1` single-vector 1D analog crossbars everywhere (zero 2D batches).
 *   2. Biological Synaptic Tag-and-Capture (`accumulateTag` -> `commitCapture`) integrating
 *      decorrelated 1D local Hebbian pulses onto local RC tag capacitors before ONE
 *      per-synapse `local_homeo` + Kolen-Pollack conductance write pulse.
 *   3. Zero 24,000-slot RAM replay buffer (`replay_ram_transitions = 0`): replaced with a
 *      24-stage physical causal delay line + 12x12 CA3 Winning Sequence Engrams (with
 *      Nader-Pedreira surprise destabilization) + 64-slot CA3 Place/Context Attractor Bank
 *      supporting in-place windfall linking and epistemic-gated CA3 Generative Dreaming.
 *   4. Strictly serial time-multiplexed WTA planner (`batch = 1` per candidate).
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

function huberGrad1d(pred, target, delta = 1.0) {
  const n = pred.length;
  const invN = 1.0 / Math.max(1, n);
  const grad = new Float64Array(n);
  let sumLoss = 0.0;
  for (let i = 0; i < n; i++) {
    const err = pred[i] - target[i];
    const absE = Math.abs(err);
    const quad = absE < delta ? absE : delta;
    sumLoss += 0.5 * quad * quad + delta * (absE - quad);
    if (absE <= delta) {
      grad[i] = err * invN;
    } else {
      grad[i] = (err > 0.0 ? delta : (err < 0.0 ? -delta : 0.0)) * invN;
    }
  }
  return [sumLoss * invN, grad];
}

function huberGradScalar(pred, target, delta = 1.5) {
  const err = pred - target;
  const absE = Math.abs(err);
  if (absE <= delta) {
    return [0.5 * err * err, err];
  }
  return [0.5 * delta * delta + delta * (absE - delta), err > 0.0 ? delta : -delta];
}

// Strictly 1D single-vector crossbar operations (ZERO 2D batch loops!)
function vecMatAddBias1d(x, inD, w, b, outD) {
  const y = new Float64Array(outD);
  for (let c = 0; c < outD; c++) y[c] = b[c];
  for (let k = 0; k < inD; k++) {
    const xk = x[k];
    if (xk === 0.0) continue;
    const wOff = k * outD;
    for (let c = 0; c < outD; c++) y[c] += xk * w[wOff + c];
  }
  return y;
}

// y = v @ M where v is length m, M is (m x n) row-major
function vecMat1d(v, m, mat, n) {
  const y = new Float64Array(n);
  for (let k = 0; k < m; k++) {
    const vk = v[k];
    if (vk === 0.0) continue;
    const mOff = k * n;
    for (let c = 0; c < n; c++) y[c] += vk * mat[mOff + c];
  }
  return y;
}

// y = v @ W^T where v is length outD, W is (inD x outD) row-major -> length inD
function vecMatT1d(v, outD, w, inD) {
  const y = new Float64Array(inD);
  for (let r = 0; r < inD; r++) {
    let s = 0.0;
    const wOff = r * outD;
    for (let c = 0; c < outD; c++) s += v[c] * w[wOff + c];
    y[r] = s;
  }
  return y;
}

// out[i, j] = scale * a[i] * b[j]
function outerScale1d(a, b, scale) {
  const m = a.length;
  const n = b.length;
  const out = new Float64Array(m * n);
  for (let i = 0; i < m; i++) {
    const sa = scale * a[i];
    const off = i * n;
    for (let j = 0; j < n; j++) out[off + j] = sa * b[j];
  }
  return out;
}

function concat2(a, b) {
  const out = new Float64Array(a.length + b.length);
  out.set(a, 0);
  out.set(b, a.length);
  return out;
}

function concat4(a, b, c, d) {
  const out = new Float64Array(a.length + b.length + c.length + d.length);
  let off = 0;
  out.set(a, off); off += a.length;
  out.set(b, off); off += b.length;
  out.set(c, off); off += c.length;
  out.set(d, off);
  return out;
}

function l2Diff(a, aOff, b, bOff, len) {
  let s = 0.0;
  for (let i = 0; i < len; i++) {
    const d = a[aOff + i] - b[bOff + i];
    s += d * d;
  }
  return Math.sqrt(s);
}

class _StreamSynapse {
  constructor(inDim, outDim, rng, scale = null, wd = 1e-4, kpDecay = 3e-4) {
    this.inDim = inDim;
    this.outDim = outDim;
    this.wd = wd;
    this.kpDecay = kpDecay;

    const s = scale !== null ? scale : 1.0 / Math.sqrt(Math.max(1, inDim));
    const nW = inDim * outDim;
    this.w = rng.standardNormal(nW);
    for (let i = 0; i < nW; i++) this.w[i] *= s;
    this.b = new Float64Array(outDim);

    const sFb = 0.25 / Math.sqrt(Math.max(1, outDim));
    this.bFb = rng.standardNormal(nW);
    for (let i = 0; i < nW; i++) this.bFb[i] *= sFb;

    this.mw = new Float64Array(nW);
    this.vw = new Float64Array(nW);
    this.vw.fill(1e-8);
    this.mb = new Float64Array(outDim);
    this.vb = new Float64Array(outDim);
    this.vb.fill(1e-8);

    this.tagW = new Float64Array(nW);
    this.tagB = new Float64Array(outDim);
    this.tagCount = 0;
  }

  vecFeedback(e, feedbackMode) {
    if (feedbackMode === 'kolen_pollack') {
      return vecMat1d(e, this.outDim, this.bFb, this.inDim);
    }
    return vecMatT1d(e, this.outDim, this.w, this.inDim);
  }

  feedbackAlignmentCos() {
    let num = 0.0;
    let nf = 0.0;
    let nw = 0.0;
    const inD = this.inDim;
    const outD = this.outDim;
    for (let r = 0; r < outD; r++) {
      const fbOff = r * inD;
      for (let c = 0; c < inD; c++) {
        const bf = this.bFb[fbOff + c];
        const wt = this.w[c * outD + r];
        num += bf * wt;
        nf += bf * bf;
        nw += wt * wt;
      }
    }
    return num / Math.sqrt(nf * nw + 1e-12);
  }

  clearTag() {
    this.tagW.fill(0.0);
    this.tagB.fill(0.0);
    this.tagCount = 0;
  }

  accumulateTag(gw, gb) {
    const nW = this.tagW.length;
    for (let i = 0; i < nW; i++) this.tagW[i] += gw[i];
    const nB = this.tagB.length;
    for (let i = 0; i < nB; i++) this.tagB[i] += gb[i];
    this.tagCount += 1;
  }

  commitCapture(lr, optimizerMode, feedbackMode, rng, conductanceNoise = 0.0, bitPrecision = 0) {
    if (this.tagCount <= 0) return;
    const invN = 1.0 / this.tagCount;
    const nW = this.tagW.length;
    const nB = this.tagB.length;
    const gw = new Float64Array(nW);
    const gb = new Float64Array(nB);
    for (let i = 0; i < nW; i++) gw[i] = this.tagW[i] * invN;
    for (let i = 0; i < nB; i++) gb[i] = this.tagB[i] * invN;
    this.clearTag();
    this.applyLocalUpdate(gw, gb, lr, optimizerMode, feedbackMode, rng, conductanceNoise, bitPrecision);
  }

  applyLocalUpdate(gw, gb, lr, optimizerMode, feedbackMode, rng, conductanceNoise = 0.0, bitPrecision = 0) {
    const nW = this.w.length;
    const nB = this.b.length;
    const wBefore = feedbackMode === 'kolen_pollack' ? this.w.slice() : null;

    if (optimizerMode === 'local_sgd') {
      const rhoM = 0.82;
      const omM = 1.0 - rhoM;
      const wdMul = this.wd > 0.0 ? 1.0 - lr * this.wd : 1.0;
      const stepGain = lr * 8.0;
      for (let i = 0; i < nW; i++) {
        this.mw[i] = rhoM * this.mw[i] + omM * gw[i];
        if (this.wd > 0.0) this.w[i] *= wdMul;
        this.w[i] -= stepGain * clampScalar(this.mw[i], -1.5, 1.5);
      }
      for (let i = 0; i < nB; i++) {
        this.mb[i] = rhoM * this.mb[i] + omM * gb[i];
        this.b[i] -= stepGain * clampScalar(this.mb[i], -1.5, 1.5);
      }
    } else {
      const rhoM = 0.85;
      const omM = 1.0 - rhoM;
      const rhoV = 0.992;
      const omV = 1.0 - rhoV;
      const wdMul = this.wd > 0.0 ? 1.0 - lr * this.wd : 1.0;
      for (let i = 0; i < nW; i++) {
        const g = gw[i];
        this.mw[i] = rhoM * this.mw[i] + omM * g;
        this.vw[i] = rhoV * this.vw[i] + omV * (g * g);
        const dwLoc = clampScalar(this.mw[i] / (Math.sqrt(this.vw[i]) + 1e-6), -3.0, 3.0);
        if (this.wd > 0.0) this.w[i] *= wdMul;
        this.w[i] -= lr * dwLoc;
      }
      for (let i = 0; i < nB; i++) {
        const g = gb[i];
        this.mb[i] = rhoM * this.mb[i] + omM * g;
        this.vb[i] = rhoV * this.vb[i] + omV * (g * g);
        const dbLoc = clampScalar(this.mb[i] / (Math.sqrt(this.vb[i]) + 1e-6), -3.0, 3.0);
        this.b[i] -= lr * dbLoc;
      }
    }

    if (conductanceNoise > 0.0) {
      const sig = conductanceNoise * Math.max(0.002, Math.sqrt(lr) * 0.25);
      const nwNoise = rng.standardNormal(nW);
      for (let i = 0; i < nW; i++) this.w[i] += nwNoise[i] * sig;
      const nbNoise = rng.standardNormal(nB);
      for (let i = 0; i < nB; i++) this.b[i] += nbNoise[i] * sig;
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
      const kpD = this.kpDecay;
      const omKp = 1.0 - kpD;
      const inD = this.inDim;
      const outD = this.outDim;
      for (let r = 0; r < inD; r++) {
        const wOff = r * outD;
        for (let c = 0; c < outD; c++) {
          const idxW = wOff + c;
          const dwActual = this.w[idxW] - wBefore[idxW];
          this.w[idxW] *= omKp;
          const idxFb = c * inD + r;
          this.bFb[idxFb] = omKp * this.bFb[idxFb] + dwActual;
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
      for (let i = 0; i < this.w.length; i++) {
        this.w[i] = omt * this.w[i] + tau * other.w[i];
        this.bFb[i] = omt * this.bFb[i] + tau * other.bFb[i];
      }
      for (let i = 0; i < this.b.length; i++) {
        this.b[i] = omt * this.b[i] + tau * other.b[i];
      }
    }
  }

  shrink(factor) {
    for (let i = 0; i < this.w.length; i++) {
      this.w[i] *= factor;
      this.bFb[i] *= factor;
    }
  }

  exportState(precision = 'f64', includeOpt = true) {
    const out = {
      w: packTypedArray(this.w, [this.inDim, this.outDim], precision),
      b: packTypedArray(this.b, [this.outDim], precision),
      b_fb: packTypedArray(this.bFb, [this.outDim, this.inDim], precision),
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
    this.w = unpackTypedArray(st.w);
    this.b = unpackTypedArray(st.b);
    if (st.b_fb) {
      this.bFb = unpackTypedArray(st.b_fb);
    } else {
      this.bFb = new Float64Array(this.inDim * this.outDim);
      for (let r = 0; r < this.inDim; r++) {
        for (let c = 0; c < this.outDim; c++) {
          this.bFb[c * this.inDim + r] = this.w[r * this.outDim + c];
        }
      }
    }
    if (st.mw) {
      this.mw = unpackTypedArray(st.mw);
      this.vw = unpackTypedArray(st.vw);
      this.mb = unpackTypedArray(st.mb);
      this.vb = unpackTypedArray(st.vb);
    } else {
      this.mw.fill(0.0);
      this.vw.fill(1e-8);
      this.mb.fill(0.0);
      this.vb.fill(1e-8);
    }
    this.clearTag();
  }
}

class _StreamLayerNet {
  constructor(inDim, h1Dim, h2Dim, outDim, rng, outScale = null, wd = 1e-4, kpDecay = 3e-4) {
    this.inDim = inDim;
    this.h1Dim = h1Dim;
    this.h2Dim = h2Dim;
    this.outDim = outDim;
    this.l1 = new _StreamSynapse(inDim, h1Dim, rng, null, wd, kpDecay);
    this.l2 = new _StreamSynapse(h1Dim, h2Dim, rng, null, wd, kpDecay);
    const os = outScale !== null ? outScale : 0.35 / Math.sqrt(Math.max(1, h2Dim));
    this.l3 = new _StreamSynapse(h2Dim, outDim, rng, os, wd, kpDecay);
    this.h1Ema = new Float64Array(h1Dim);
    this.h1Ema.fill(0.25);
    this.h2Ema = new Float64Array(h2Dim);
    this.h2Ema.fill(0.25);
  }

  forward1d(x, trackEma = false) {
    const mu1 = vecMatAddBias1d(x, this.inDim, this.l1.w, this.l1.b, this.h1Dim);
    const r1 = new Float64Array(this.h1Dim);
    for (let i = 0; i < this.h1Dim; i++) r1[i] = Math.tanh(mu1[i]);
    const mu2 = vecMatAddBias1d(r1, this.h1Dim, this.l2.w, this.l2.b, this.h2Dim);
    const r2 = new Float64Array(this.h2Dim);
    for (let i = 0; i < this.h2Dim; i++) r2[i] = Math.tanh(mu2[i]);
    const out = vecMatAddBias1d(r2, this.h2Dim, this.l3.w, this.l3.b, this.outDim);
    if (trackEma) {
      for (let i = 0; i < this.h1Dim; i++) this.h1Ema[i] = 0.994 * this.h1Ema[i] + 0.006 * Math.abs(r1[i]);
      for (let i = 0; i < this.h2Dim; i++) this.h2Ema[i] = 0.994 * this.h2Ema[i] + 0.006 * Math.abs(r2[i]);
    }
    return out;
  }

  computeLocalUpdates1d(x, gOut, feedbackMode = 'kolen_pollack', relaxSteps = 8, beta = 0.08, eta = 0.55, recordDiag = false) {
    const lam = 0.20;
    const invLam = 1.0 / lam;
    const invLam2 = invLam * invLam;
    const invBeta = 1.0 / beta;
    const h1 = this.h1Dim;
    const h2 = this.h2Dim;
    const od = this.outDim;

    const mu1 = vecMatAddBias1d(x, this.inDim, this.l1.w, this.l1.b, h1);
    const z1 = mu1.slice();
    const r1 = new Float64Array(h1);
    for (let i = 0; i < h1; i++) r1[i] = Math.tanh(z1[i]);
    const mu2_0 = vecMatAddBias1d(r1, h1, this.l2.w, this.l2.b, h2);
    const z2 = mu2_0.slice();
    const r2 = new Float64Array(h2);
    for (let i = 0; i < h2; i++) r2[i] = Math.tanh(z2[i]);
    const mu3_0 = vecMatAddBias1d(r2, h2, this.l3.w, this.l3.b, od);

    const z3 = new Float64Array(od);
    for (let i = 0; i < od; i++) z3[i] = mu3_0[i] - beta * gOut[i];

    const c2Inv = new Float64Array(h2);
    for (let i = 0; i < h2; i++) {
      let rowSq = 0.0;
      const off = i * od;
      for (let j = 0; j < od; j++) {
        const wv = this.l3.w[off + j];
        rowSq += wv * wv;
      }
      c2Inv[i] = 1.0 / (1.0 + lam * rowSq);
    }

    const c1Inv = new Float64Array(h1);
    for (let i = 0; i < h1; i++) {
      let rowSq = 0.0;
      const off = i * h2;
      for (let j = 0; j < h2; j++) {
        const wv = this.l2.w[off + j];
        rowSq += wv * wv;
      }
      c1Inv[i] = 1.0 / (1.0 + lam * rowSq);
    }

    const feTrace = [];
    const e1 = new Float64Array(h1);
    const e2 = new Float64Array(h2);
    const e3 = new Float64Array(od);
    for (let i = 0; i < od; i++) e3[i] = z3[i] - mu3_0[i];
    if (recordDiag) {
      let s3 = 0.0;
      for (let i = 0; i < od; i++) s3 += e3[i] * e3[i];
      feTrace.push(0.5 * (lam * lam) * (s3 / od) * (invBeta * invBeta));
    }

    let mu2 = mu2_0;
    for (let step = 0; step < relaxSteps; step++) {
      for (let i = 0; i < h2; i++) r2[i] = Math.tanh(z2[i]);
      const mu3 = vecMatAddBias1d(r2, h2, this.l3.w, this.l3.b, od);
      for (let i = 0; i < od; i++) e3[i] = z3[i] - mu3[i];
      for (let i = 0; i < h2; i++) e2[i] = z2[i] - mu2[i];
      const fb3 = this.l3.vecFeedback(e3, feedbackMode);
      for (let i = 0; i < h2; i++) {
        const tp2 = 1.0 - r2[i] * r2[i];
        const dz2 = (-e2[i] + lam * tp2 * fb3[i]) * c2Inv[i];
        z2[i] += eta * dz2;
      }

      for (let i = 0; i < h2; i++) e2[i] = z2[i] - mu2[i];
      for (let i = 0; i < h1; i++) e1[i] = z1[i] - mu1[i];
      const fb2 = this.l2.vecFeedback(e2, feedbackMode);
      for (let i = 0; i < h1; i++) {
        const tp1 = 1.0 - r1[i] * r1[i];
        const dz1 = (-e1[i] + lam * tp1 * fb2[i]) * c1Inv[i];
        z1[i] += eta * dz1;
        r1[i] = Math.tanh(z1[i]);
      }
      mu2 = vecMatAddBias1d(r1, h1, this.l2.w, this.l2.b, h2);

      if (recordDiag) {
        let s1 = 0.0, s2 = 0.0, s3 = 0.0;
        for (let i = 0; i < h1; i++) s1 += e1[i] * e1[i];
        for (let i = 0; i < h2; i++) s2 += e2[i] * e2[i];
        for (let i = 0; i < od; i++) s3 += e3[i] * e3[i];
        feTrace.push(0.5 * ((s1 / h1) + lam * (s2 / h2) + (lam * lam) * (s3 / od)) * (invBeta * invBeta));
      }
    }

    for (let i = 0; i < h2; i++) r2[i] = Math.tanh(z2[i]);
    for (let i = 0; i < h1; i++) e1[i] = z1[i] - mu1[i];
    for (let i = 0; i < h2; i++) e2[i] = z2[i] - mu2[i];
    const mu3End = vecMatAddBias1d(r2, h2, this.l3.w, this.l3.b, od);
    for (let i = 0; i < od; i++) e3[i] = z3[i] - mu3End[i];

    const s3 = -invBeta;
    const s2 = -(invBeta * invLam);
    const s1 = -(invBeta * invLam2);
    const gw3 = outerScale1d(r2, e3, s3);
    const gb3 = new Float64Array(od);
    for (let i = 0; i < od; i++) gb3[i] = s3 * e3[i];
    const gw2 = outerScale1d(r1, e2, s2);
    const gb2 = new Float64Array(h2);
    for (let i = 0; i < h2; i++) gb2[i] = s2 * e2[i];
    const gw1 = outerScale1d(x, e1, s1);
    const gb1 = new Float64Array(h1);
    for (let i = 0; i < h1; i++) gb1[i] = s1 * e1[i];

    const fb1 = this.l1.vecFeedback(e1, feedbackMode);
    const gX = new Float64Array(this.inDim);
    for (let i = 0; i < this.inDim; i++) gX[i] = s1 * fb1[i];

    const diag = {};
    if (recordDiag) {
      let m1 = 0.0, m2 = 0.0, m3 = 0.0;
      for (let i = 0; i < h1; i++) m1 += e1[i] * e1[i];
      for (let i = 0; i < h2; i++) m2 += e2[i] * e2[i];
      for (let i = 0; i < od; i++) m3 += e3[i] * e3[i];
      diag.feTrace = feTrace;
      diag.layerEnergies = [
        0.5 * (m1 / h1) * (invBeta * invBeta * invLam2 * invLam2),
        0.5 * (m2 / h2) * (invBeta * invBeta * invLam2),
        0.5 * (m3 / od) * (invBeta * invBeta),
      ];
    }
    return [[gw1, gb1, gw2, gb2, gw3, gb3], gX, diag];
  }

  accumulateTag1d(x, gOut, feedbackMode, relaxSteps, recordDiag = false) {
    const [grads, gX, diag] = this.computeLocalUpdates1d(x, gOut, feedbackMode, relaxSteps, 0.08, 0.55, recordDiag);
    const [gw1, gb1, gw2, gb2, gw3, gb3] = grads;
    this.l1.accumulateTag(gw1, gb1);
    this.l2.accumulateTag(gw2, gb2);
    this.l3.accumulateTag(gw3, gb3);
    return [gX, grads, diag];
  }

  commitCapture(lr, feedbackMode, optimizerMode, rng, conductanceNoise = 0.0, bitPrecision = 0) {
    this.l3.commitCapture(lr, optimizerMode, feedbackMode, rng, conductanceNoise, bitPrecision);
    this.l2.commitCapture(lr, optimizerMode, feedbackMode, rng, conductanceNoise, bitPrecision);
    this.l1.commitCapture(lr, optimizerMode, feedbackMode, rng, conductanceNoise, bitPrecision);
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
        for (let d = 0; d < nRec; d++) {
          const idx = dormant[d];
          const wCol = rng.standardNormal(prevL.inDim);
          for (let r = 0; r < prevL.inDim; r++) {
            const pIdx = r * prevL.outDim + idx;
            prevL.w[pIdx] = wCol[r] * sIn;
            prevL.mw[pIdx] = 0.0;
            prevL.vw[pIdx] = 1e-8;
          }
          prevL.b[idx] = 0.0;
          prevL.mb[idx] = 0.0;
          prevL.vb[idx] = 1e-8;
          const fbRow = rng.standardNormal(prevL.inDim);
          const fbOff = idx * prevL.inDim;
          for (let r = 0; r < prevL.inDim; r++) {
            prevL.bFb[fbOff + r] = fbRow[r] * (0.25 * sIn);
          }
          const nOff = idx * nextL.outDim;
          for (let c = 0; c < nextL.outDim; c++) {
            nextL.w[nOff + c] = 0.0;
            nextL.mw[nOff + c] = 0.0;
            nextL.vw[nOff + c] = 1e-8;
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

class _StreamResidualValueNet {
  constructor(dX, kSensors, hDim, rng, kpDecay = 3e-4) {
    this.k = kSensors;
    this.mlp = new _StreamLayerNet(dX, hDim, hDim, 1, rng, 0.12, 1e-4, kpDecay);
    this.wLin = new Float64Array(kSensors);
    this.bLin = 0.0;
    this.mWl = new Float64Array(kSensors);
    this.vWl = new Float64Array(kSensors);
    this.vWl.fill(1e-8);
    this.mBl = 0.0;
    this.vBl = 1e-8;
    this.tagWl = new Float64Array(kSensors);
    this.tagBl = 0.0;
    this.tagCount = 0;
  }

  forward1d(x, trackEma = false) {
    let vLin = this.bLin;
    for (let i = 0; i < this.k; i++) vLin += x[i] * this.wLin[i];
    const vMlp = this.mlp.forward1d(x, trackEma)[0];
    return vLin + vMlp;
  }

  accumulateTag1d(x, gOutScalar, feedbackMode, relaxSteps, recordDiag = false) {
    for (let i = 0; i < this.k; i++) this.tagWl[i] += x[i] * gOutScalar;
    this.tagBl += gOutScalar;
    this.tagCount += 1;
    const [, grads, diag] = this.mlp.accumulateTag1d(
      x,
      Float64Array.from([gOutScalar]),
      feedbackMode,
      relaxSteps,
      recordDiag
    );
    return [grads, diag];
  }

  commitCapture(lrLin, lrMlp, feedbackMode, optimizerMode, rng, conductanceNoise = 0.0, bitPrecision = 0) {
    if (this.tagCount <= 0) return;
    const invN = 1.0 / this.tagCount;
    const gWl = new Float64Array(this.k);
    for (let i = 0; i < this.k; i++) gWl[i] = this.tagWl[i] * invN;
    const gBl = this.tagBl * invN;
    this.tagWl.fill(0.0);
    this.tagBl = 0.0;
    this.tagCount = 0;

    if (optimizerMode === 'local_sgd') {
      for (let i = 0; i < this.k; i++) {
        this.mWl[i] = 0.82 * this.mWl[i] + 0.18 * gWl[i];
        this.wLin[i] = clampScalar(this.wLin[i] - lrLin * 5.0 * this.mWl[i], -4.0, 4.0);
      }
      this.mBl = 0.82 * this.mBl + 0.18 * gBl;
      this.bLin = clampScalar(this.bLin - lrLin * 5.0 * this.mBl, -2.0, 6.0);
    } else {
      for (let i = 0; i < this.k; i++) {
        const g = gWl[i];
        this.mWl[i] = 0.85 * this.mWl[i] + 0.15 * g;
        this.vWl[i] = 0.992 * this.vWl[i] + 0.008 * (g * g);
        const step = lrLin * clampScalar(this.mWl[i] / (Math.sqrt(this.vWl[i]) + 1e-6), -3.0, 3.0);
        this.wLin[i] = clampScalar(this.wLin[i] - step, -4.0, 4.0);
      }
      this.mBl = 0.85 * this.mBl + 0.15 * gBl;
      this.vBl = 0.992 * this.vBl + 0.008 * (gBl * gBl);
      const stepB = lrLin * clampScalar(this.mBl / (Math.sqrt(this.vBl) + 1e-6), -3.0, 3.0);
      this.bLin = clampScalar(this.bLin - stepB, -2.0, 6.0);
    }

    this.mlp.commitCapture(lrMlp, feedbackMode, optimizerMode, rng, conductanceNoise, bitPrecision);
  }

  copyFrom(other, tau = 1.0) {
    this.mlp.copyFrom(other.mlp, tau);
    if (tau >= 1.0) {
      this.wLin.set(other.wLin);
      this.bLin = other.bLin;
    } else {
      const omt = 1.0 - tau;
      for (let i = 0; i < this.k; i++) {
        this.wLin[i] = omt * this.wLin[i] + tau * other.wLin[i];
      }
      this.bLin = omt * this.bLin + tau * other.bLin;
    }
  }

  sleepHygiene(rng, shrinkFactor = 0.9985) {
    for (let i = 0; i < this.k; i++) this.wLin[i] *= shrinkFactor;
    return this.mlp.sleepHygiene(rng, shrinkFactor);
  }

  exportState(precision = 'f64', includeOpt = true) {
    const out = {
      mlp: this.mlp.exportState(precision, includeOpt),
      w_lin: packTypedArray(this.wLin, [this.k], precision),
      b_lin: this.bLin,
    };
    if (includeOpt) {
      out.m_wl = packTypedArray(this.mWl, [this.k], precision);
      out.v_wl = packTypedArray(this.vWl, [this.k], precision);
      out.m_bl = this.mBl;
      out.v_bl = this.vBl;
    }
    return out;
  }

  loadState(st) {
    this.mlp.loadState(st.mlp);
    this.wLin = unpackTypedArray(st.w_lin);
    this.bLin = Number(st.b_lin);
    if (st.m_wl) {
      this.mWl = unpackTypedArray(st.m_wl);
      this.vWl = unpackTypedArray(st.v_wl);
      this.mBl = Number(st.m_bl ?? 0.0);
      this.vBl = Number(st.v_bl ?? 1e-8);
    }
    this.tagWl.fill(0.0);
    this.tagBl = 0.0;
    this.tagCount = 0;
  }
}

function observerRefCosine1d(net, x, gOut, localGrads) {
  const [gw1Loc, , gw2Loc, , gw3Loc] = localGrads;
  const mu1 = vecMatAddBias1d(x, net.inDim, net.l1.w, net.l1.b, net.h1Dim);
  const r1 = new Float64Array(net.h1Dim);
  for (let i = 0; i < net.h1Dim; i++) r1[i] = Math.tanh(mu1[i]);
  const mu2 = vecMatAddBias1d(r1, net.h1Dim, net.l2.w, net.l2.b, net.h2Dim);
  const r2 = new Float64Array(net.h2Dim);
  for (let i = 0; i < net.h2Dim; i++) r2[i] = Math.tanh(mu2[i]);

  const gw3Ref = outerScale1d(r2, gOut, 1.0);
  const dh2Pre = vecMatT1d(gOut, net.outDim, net.l3.w, net.h2Dim);
  const dh2 = new Float64Array(net.h2Dim);
  for (let i = 0; i < net.h2Dim; i++) dh2[i] = dh2Pre[i] * (1.0 - r2[i] * r2[i]);
  const gw2Ref = outerScale1d(r1, dh2, 1.0);
  const dh1Pre = vecMatT1d(dh2, net.h2Dim, net.l2.w, net.h1Dim);
  const dh1 = new Float64Array(net.h1Dim);
  for (let i = 0; i < net.h1Dim; i++) dh1[i] = dh1Pre[i] * (1.0 - r1[i] * r1[i]);
  const gw1Ref = outerScale1d(x, dh1, 1.0);

  let num = 0.0, nLoc = 0.0, nRef = 0.0;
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

export class Block6StreamingAnalogCortex {
  static ACT_SCALE = 0.92;
  static LOG_STD_MIN = -2.6;
  static LOG_STD_MAX = 0.0;
  static DS_SCALE = 8.0;
  static GAMMA = 0.95;
  static TD_LAMBDA = 0.85;
  static DELAY_CAP = 24;
  static ENGRAM_CAP = 12;
  static ENGRAM_LEN = 12;
  static CA3_CAP = 64;

  constructor({
    numSensors,
    numProprio,
    nModes = 24,
    pairs = null,
    seed = 101,
    hiddenDim = 64,
    feedbackMode = 'kolen_pollack',
    optimizerMode = 'local_homeo',
    relaxSteps = 8,
    conductanceNoise = 0.0,
    bitPrecision = 0,
  }) {
    this.k = numSensors;
    this.p = numProprio;
    this.nModes = nModes;
    this.engine = 'pcn';
    this.feedbackMode = feedbackMode === 'symmetric' || feedbackMode === 'kolen_pollack' ? feedbackMode : 'kolen_pollack';
    this.optimizerMode = optimizerMode === 'local_homeo' || optimizerMode === 'local_sgd' ? optimizerMode : 'local_homeo';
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
    this._pairs = pairList.map((pr) => [pr[0], pr[1]]);
    this.nPairs = this._pairs.length;
    this._pairI = Int32Array.from(this._pairs.map((pr) => pr[0]));
    this._pairJ = Int32Array.from(this._pairs.map((pr) => pr[1]));

    this.dX = 3 * numSensors + this.nPairs + numProprio + 2;
    this.hDim = hiddenDim;
    this.rng = new Block6RNG(seed + 6001);

    const kpD = 3.0e-4;

    this.actor = new _StreamLayerNet(this.dX, hiddenDim, hiddenDim, 2 * this.p, this.rng, 0.10, 1e-4, kpD);
    this.logAlpha = Math.log(0.025);
    this.baseTargetEntropy = -0.55 * this.p;

    this.vNet = new _StreamResidualValueNet(this.dX, this.k, hiddenDim, this.rng, kpD);
    this.vTgt = new _StreamResidualValueNet(this.dX, this.k, hiddenDim, this.rng, kpD);
    this.vTgt.copyFrom(this.vNet, 1.0);

    const qIn = this.dX + this.p;
    this.q1 = new _StreamLayerNet(qIn, hiddenDim, hiddenDim, 1, this.rng, 0.12, 1e-4, kpD);
    this.q2 = new _StreamLayerNet(qIn, hiddenDim, hiddenDim, 1, this.rng, 0.12, 1e-4, kpD);

    const dynOut = this.k + this.p + 1;
    this.dyn1 = new _StreamLayerNet(qIn, 56, 56, dynOut, this.rng, 0.18, 1e-4, kpD);
    this.dyn2 = new _StreamLayerNet(qIn, 56, 56, dynOut, this.rng, 0.18, 1e-4, kpD);

    const gcslIn = 3 * this.k + this.p;
    this.gcsl = new _StreamLayerNet(gcslIn, 48, 48, this.p, this.rng, 0.15, 1e-4, kpD);

    // 24-stage physical causal delay line
    const dc = Block6StreamingAnalogCortex.DELAY_CAP;
    this.dlX = new Float64Array(dc * this.dX);
    this.dlS = new Float64Array(dc * this.k);
    this.dlP = new Float64Array(dc * this.p);
    this.dlXn = new Float64Array(dc * this.dX);
    this.dlSn = new Float64Array(dc * this.k);
    this.dlPn = new Float64Array(dc * this.p);
    this.dlA = new Float64Array(dc * this.p);
    this.dlR = new Float64Array(dc);
    this.dlDone = new Uint8Array(dc);
    this.dlPtr = 0;
    this.dlLen = 0;

    // 12 x 12-step CA3 Winning Sequence Engrams
    const ec = Block6StreamingAnalogCortex.ENGRAM_CAP;
    const el = Block6StreamingAnalogCortex.ENGRAM_LEN;
    this.engX = new Float64Array(ec * el * this.dX);
    this.engS = new Float64Array(ec * el * this.k);
    this.engP = new Float64Array(ec * el * this.p);
    this.engXn = new Float64Array(ec * el * this.dX);
    this.engSn = new Float64Array(ec * el * this.k);
    this.engPn = new Float64Array(ec * el * this.p);
    this.engA = new Float64Array(ec * el * this.p);
    this.engR = new Float64Array(ec * el);
    this.engDone = new Uint8Array(ec * el);
    this.engLen = new Int32Array(ec);
    this.engTime = new Float64Array(ec);
    this.engStrength = new Float64Array(ec);
    this.engStrength.fill(1.0);
    this.engCount = 0;
    this.engPtr = 0;

    // 64-slot CA3 Place/Context Prototype Bank
    const cc = Block6StreamingAnalogCortex.CA3_CAP;
    this.ca3X = new Float64Array(cc * this.dX);
    this.ca3S = new Float64Array(cc * this.k);
    this.ca3P = new Float64Array(cc * this.p);
    this.ca3A = new Float64Array(cc * this.p);
    this.ca3Xn = new Float64Array(cc * this.dX);
    this.ca3Sn = new Float64Array(cc * this.k);
    this.ca3Pn = new Float64Array(cc * this.p);
    this.ca3R = new Float64Array(cc);
    this.ca3RDel = new Float64Array(cc);
    this.ca3Visits = new Float64Array(cc);
    this.ca3Rare = new Float64Array(cc);
    this.ca3Yield = new Float64Array(cc);
    this.ca3Salience = new Float64Array(cc);
    this.ca3Time = new Float64Array(cc);
    this.ca3IsDrop = new Uint8Array(cc);
    this.ca3Credited = new Uint8Array(cc);
    this.ca3Count = 0;

    this.recentCa3 = [];
    this.activeGoalIdx = -1;
    this.activeGoalTimer = 0.0;
    this.frontierGoalsReached = 0;
    this.meanMealCredit = 0.0;
    this.mealCount = 0;
    this.lastMealTime = -999.0;
    this.delayedCreditLinks = 0;

    this._ouNoise = new Float64Array(this.p);
    this._ouSweep = new Float64Array(this.p);
    this._sweepTimer = 0.0;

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
    this.totalMacroSteps = 0;
    this.salientEventsSeen = 0;

    this.lastAction = new Float64Array(this.p);
    this.lastVEst = 0.0;
    this.lastTdError = 0.0;
    this.lastEpistemic = 0.0;
    this.lastWmLoss = 0.5;
    this.wmLossEma = 0.35;
    this.lastQLoss = 0.0;
    this.lastVLoss = 0.0;
    this.lastActorLoss = 0.0;
    this.lastGcslLoss = 0.0;
    this.totalUpdates = 0;
    this.ca3DreamsTotal = 0;
    this.ca3Reconsolidations = 0;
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
    const fb = cfg.feedback_mode ?? cfg.feedbackMode;
    const opt = cfg.optimizer_mode ?? cfg.optimizerMode;
    const rs = cfg.relax_steps ?? cfg.relaxSteps;
    const cn = cfg.conductance_noise ?? cfg.conductanceNoise;
    const bp = cfg.bit_precision ?? cfg.bitPrecision;
    if (fb === 'symmetric' || fb === 'kolen_pollack') this.feedbackMode = fb;
    if (opt === 'local_homeo' || opt === 'local_sgd') this.optimizerMode = opt;
    if (rs !== undefined && rs !== null) this.relaxSteps = Math.max(3, Math.min(30, rs | 0));
    if (cn !== undefined && cn !== null) this.conductanceNoise = clampScalar(Number(cn), 0.0, 0.25);
    if (bp !== undefined && bp !== null) this.bitPrecision = Math.max(0, Math.min(16, bp | 0));
  }

  get alpha() {
    return Math.exp(this.logAlpha);
  }

  isReady() {
    return (
      this.totalMacroSteps >= 64 &&
      this.totalUpdates >= 20 &&
      (this.salientEventsSeen >= 1 || this.totalMacroSteps >= 160)
    );
  }

  _computeContrast1d(s) {
    const n = this.nPairs;
    const out = new Float64Array(n);
    for (let idx = 0; idx < n; idx++) {
      const si = s[this._pairI[idx]];
      const sj = s[this._pairJ[idx]];
      const ai = Math.abs(si);
      const aj = Math.abs(sj);
      const denom = ai + aj + 0.04;
      const contrast = Math.tanh((6.0 * (si - sj)) / denom);
      const gateD = ai + aj + 0.02;
      const coact = (4.0 * ai * aj) / (gateD * gateD);
      out[idx] = contrast * coact;
    }
    return out;
  }

  buildInput(sFast, sMemMed, sMemSlow, sDeltaMem, proprio, eFast, eSlow, hStar) {
    const k = this.k;
    const npC = this.nPairs;
    const p = this.p;
    const arr = new Float64Array(this.dX);
    const sf = Float64Array.from(sFast);
    arr.set(sf, 0);
    for (let i = 0; i < k; i++) arr[k + i] = sMemMed[i];
    for (let i = 0; i < k; i++) arr[2 * k + i] = sDeltaMem[i];
    if (npC > 0) {
      arr.set(this._computeContrast1d(sf), 3 * k);
    }
    const off = 3 * k + npC;
    for (let j = 0; j < p; j++) arr[off + j] = proprio[j];
    arr[off + p] = clampScalar(hStar - eFast, -0.5, 1.0);
    arr[off + p + 1] = clampScalar(hStar - eSlow, -0.5, 1.0);
    return arr;
  }

  _actorSample1d(x, trackEma = false, deterministic = false) {
    const raw = this.actor.forward1d(x, trackEma);
    const p = this.p;
    const mu = raw.subarray(0, p);
    const lsRaw = raw.subarray(p, 2 * p);
    const tLs = new Float64Array(p);
    const logStd = new Float64Array(p);
    const std = new Float64Array(p);
    const lo = Block6StreamingAnalogCortex.LOG_STD_MIN;
    const hi = Block6StreamingAnalogCortex.LOG_STD_MAX;
    for (let j = 0; j < p; j++) {
      tLs[j] = Math.tanh(lsRaw[j]);
      logStd[j] = lo + 0.5 * (hi - lo) * (tLs[j] + 1.0);
      std[j] = Math.exp(logStd[j]);
    }
    const eps = deterministic ? new Float64Array(p) : this.rng.standardNormal(p);
    const th = new Float64Array(p);
    const act = new Float64Array(p);
    const log2pi = Math.log(2.0 * Math.PI);
    let logp = 0.0;
    for (let j = 0; j < p; j++) {
      const u = mu[j] + std[j] * eps[j];
      const t = Math.tanh(u);
      th[j] = t;
      act[j] = Block6StreamingAnalogCortex.ACT_SCALE * t;
      const logpU = -0.5 * (eps[j] * eps[j] + log2pi) - logStd[j];
      const logpSq = Math.log(Math.max(1e-6, 1.0 - t * t));
      logp += logpU - logpSq;
    }
    return [act, logp, mu, std, eps, th, tLs];
  }

  _actorMean1d(x) {
    const raw = this.actor.forward1d(x, false);
    const out = new Float64Array(this.p);
    for (let j = 0; j < this.p; j++) {
      out[j] = Block6StreamingAnalogCortex.ACT_SCALE * Math.tanh(raw[j]);
    }
    return out;
  }

  _imagineStep1d(x, a) {
    const xa = concat2(x, a);
    const p1 = this.dyn1.forward1d(xa, false);
    const p2 = this.dyn2.forward1d(xa, false);
    const k = this.k;
    const p = this.p;
    const npC = this.nPairs;
    const dsHat = new Float64Array(k);
    for (let i = 0; i < k; i++) {
      dsHat[i] = clampScalar((0.5 * (p1[i] + p2[i])) / Block6StreamingAnalogCortex.DS_SCALE, -0.8, 0.8);
    }
    const dpHat = new Float64Array(p);
    for (let j = 0; j < p; j++) {
      dpHat[j] = clampScalar(0.5 * (p1[k + j] + p2[k + j]), -1.2, 1.2);
    }
    const rHat = clampScalar(0.5 * (p1[k + p] + p2[k + p]), -0.2, 6.0);

    let disSq = 0.0;
    const kp = k + p;
    for (let i = 0; i < kp; i++) {
      const d = p1[i] - p2[i];
      disSq += d * d;
    }
    const epi = Math.min(0.45, Math.sqrt(disSq / kp + 1e-8) * 0.85);

    const xNext = x.slice();
    const sNext = new Float64Array(k);
    for (let i = 0; i < k; i++) {
      const sn = clampScalar(x[i] + dsHat[i], 0.0, 1.2);
      sNext[i] = sn;
      xNext[i] = sn;
      const sm = 0.92 * x[k + i] + 0.08 * sn;
      xNext[k + i] = sm;
      xNext[2 * k + i] = Math.tanh(3.6 * (sn - sm));
    }
    if (npC > 0) {
      xNext.set(this._computeContrast1d(sNext), 3 * k);
    }
    const off = 3 * k + npC;
    for (let j = 0; j < p; j++) {
      xNext[off + j] = clampScalar(x[off + j] + dpHat[j], -1.0, 1.0);
    }
    return [xNext, rHat, epi];
  }

  _predictEpistemic1d(x, a) {
    const xa = concat2(x, a);
    const p1 = this.dyn1.forward1d(xa, false);
    const p2 = this.dyn2.forward1d(xa, false);
    const kp = this.k + this.p;
    let disSq = 0.0;
    for (let i = 0; i < kp; i++) {
      const d = p1[i] - p2[i];
      disSq += d * d;
    }
    return Math.min(0.45, Math.sqrt(disSq / kp + 1e-8) * 0.85);
  }

  accumulateTick(dt, credit, storedGain, driveDrop, pain) {
    this._macroElapsed += dt;
    this._macroCreditAcc += credit;
    this._macroStoredAcc += storedGain;
    this._macroDriveDropAcc += driveDrop;
    this._macroPainAcc += pain;
  }

  onSleepBoundary() {
    const dc = Block6StreamingAnalogCortex.DELAY_CAP;
    if (this.dlLen > 0) {
      const last = (this.dlPtr - 1 + dc) % dc;
      this.dlDone[last] = 1;
    }
    this._hasPrev = false;
    this._prevX = null;
    this._prevS = null;
    this._prevP = null;
    this._prevA = null;
    this._dwellAnchorS = null;
    this._dwellTime = 0.0;
    this.activeGoalIdx = -1;
    this.activeGoalTimer = 0.0;
    this._ouNoise.fill(0.0);
  }

  _captureWinningEngram(nowTime) {
    if (this.dlLen <= 0) return -1;
    const dc = Block6StreamingAnalogCortex.DELAY_CAP;
    const ec = Block6StreamingAnalogCortex.ENGRAM_CAP;
    const el = Block6StreamingAnalogCortex.ENGRAM_LEN;
    const maxN = Math.min(el, this.dlLen);
    const seqIdx = [];
    for (let b = 0; b < maxN; b++) {
      const c = ((this.dlPtr - 1 - b) % dc + dc) % dc;
      if (b > 0 && this.dlDone[c]) break;
      seqIdx.push(c);
    }
    seqIdx.reverse();
    const L = seqIdx.length;
    if (L === 0) return -1;

    // Pure circular FIFO ring ensures every new win refreshes the oldest engram cleanly
    const slot = this.engPtr;
    for (let tI = 0; tI < L; tI++) {
      const c = seqIdx[tI];
      const eOff = slot * el + tI;
      this.engX.set(this.dlX.subarray(c * this.dX, (c + 1) * this.dX), eOff * this.dX);
      this.engS.set(this.dlS.subarray(c * this.k, (c + 1) * this.k), eOff * this.k);
      this.engP.set(this.dlP.subarray(c * this.p, (c + 1) * this.p), eOff * this.p);
      this.engXn.set(this.dlXn.subarray(c * this.dX, (c + 1) * this.dX), eOff * this.dX);
      this.engSn.set(this.dlSn.subarray(c * this.k, (c + 1) * this.k), eOff * this.k);
      this.engPn.set(this.dlPn.subarray(c * this.p, (c + 1) * this.p), eOff * this.p);
      this.engA.set(this.dlA.subarray(c * this.p, (c + 1) * this.p), eOff * this.p);
      this.engR[eOff] = this.dlR[c];
      this.engDone[eOff] = this.dlDone[c];
    }
    this.engLen[slot] = L;
    this.engTime[slot] = nowTime;
    this.engStrength[slot] = 1.0;
    this.engPtr = (slot + 1) % ec;
    if (this.engCount < ec) this.engCount += 1;
    return slot;
  }

  _updateCa3Bank(nowTime, xPrev, sPrev, pPrev, aPrev, xNow, sNow, pNow, rExt, credit, tdAbs, wmSurprise) {
    const k = this.k;
    const cc = Block6StreamingAnalogCortex.CA3_CAP;
    if (this.ca3Count > 0) {
      const salDecay = wmSurprise ? 0.985 : 0.9992;
      for (let i = 0; i < this.ca3Count; i++) {
        this.ca3Visits[i] *= 0.9985;
        this.ca3Salience[i] *= salDecay;
      }
    }

    let deltaSMax = 0.0;
    let minDs = 1e9;
    let maxDs = -1e9;
    for (let i = 0; i < k; i++) {
      const d = sNow[i] - sPrev[i];
      const ad = Math.abs(d);
      if (ad > deltaSMax) deltaSMax = ad;
      if (d < minDs) minDs = d;
      if (d > maxDs) maxDs = d;
    }
    const isDrop = minDs < -0.45 && (credit <= 0.02 || maxDs > 0.35);
    const salient = rExt > 0.14 || isDrop || deltaSMax > 0.40 || tdAbs > 0.50;

    let idx = -1;
    if (this.ca3Count > 0) {
      let bestD = 1e9;
      let bestI = -1;
      for (let i = 0; i < this.ca3Count; i++) {
        const d = l2Diff(this.ca3S, i * k, sPrev, 0, k);
        if (d < bestD) {
          bestD = d;
          bestI = i;
        }
      }
      const mergeThresh = rExt > 0.14 || isDrop ? 0.12 : 0.28;
      if (bestD <= mergeThresh) idx = bestI;
    }

    let isNewOrRecon = false;
    if (idx < 0) {
      if (this.ca3Count < cc) {
        idx = this.ca3Count;
        this.ca3Count += 1;
      } else {
        let bestEvict = -1e18;
        let evictI = 0;
        for (let i = 0; i < cc; i++) {
          const score =
            this.ca3Visits[i] -
            6.0 * this.ca3Yield[i] -
            4.0 * this.ca3Rare[i] -
            5.0 * this.ca3Salience[i] -
            (this.ca3IsDrop[i] && !this.ca3Credited[i] ? 8.0 : 0.0);
          if (score > bestEvict) {
            bestEvict = score;
            evictI = i;
          }
        }
        idx = evictI;
      }
      this.ca3Visits[idx] = 0.0;
      this.ca3Rare[idx] = 0.0;
      this.ca3Yield[idx] = 0.0;
      this.ca3RDel[idx] = 0.0;
      this.ca3IsDrop[idx] = 0;
      this.ca3Credited[idx] = 0;
      isNewOrRecon = true;
    } else {
      const slotIsPos = this.ca3R[idx] + this.ca3RDel[idx] > 0.14;
      if (wmSurprise || rExt > 0.14 || isDrop || (!slotIsPos && (salient || this.rng.random() < 0.22))) {
        isNewOrRecon = true;
        this.ca3Reconsolidations += 1;
      }
    }

    if (isNewOrRecon) {
      this.ca3X.set(xPrev, idx * this.dX);
      this.ca3S.set(sPrev, idx * k);
      this.ca3P.set(pPrev, idx * this.p);
      this.ca3A.set(aPrev, idx * this.p);
      this.ca3Xn.set(xNow, idx * this.dX);
      this.ca3Sn.set(sNow, idx * k);
      this.ca3Pn.set(pNow, idx * this.p);
      this.ca3R[idx] = rExt;
      this.ca3Time[idx] = nowTime;
      if (isDrop) {
        this.ca3IsDrop[idx] = 1;
        this.ca3Credited[idx] = 0;
      }
    } else {
      const sOff = idx * k;
      for (let i = 0; i < k; i++) {
        this.ca3S[sOff + i] = 0.95 * this.ca3S[sOff + i] + 0.05 * sPrev[i];
      }
    }

    this.ca3Visits[idx] += 1.0;
    if (deltaSMax > 0.40) {
      this.ca3Rare[idx] = Math.min(1.5, this.ca3Rare[idx] + 0.35);
    }
    const newSal = Math.min(3.0, Math.max(this.ca3Salience[idx], 0.4 * tdAbs + (rExt > 0.14 ? 1.5 : 0.15)));
    this.ca3Salience[idx] = newSal;

    this.recentCa3.push([nowTime, idx]);
    if (this.recentCa3.length > 16) this.recentCa3.shift();

    if (credit > 0.02) {
      for (const [tV, fIdx] of this.recentCa3) {
        const age = nowTime - tV;
        if (age >= 0.0 && age <= 15.0) {
          const wAge = Math.exp(-age / 6.0);
          this.ca3Yield[fIdx] = Math.min(3.0, this.ca3Yield[fIdx] + 0.35 * credit * wAge);
        }
      }
    }

    let linkedSlot = null;
    if (credit >= 0.18) {
      const isWindfall = this.mealCount >= 3 && credit > 1.50 * Math.max(0.24, this.meanMealCredit);
      if (isWindfall && this.ca3Count > 0) {
        let bestM = -1;
        let bestSim = 0.72;
        for (let m = 0; m < this.ca3Count; m++) {
          if (!this.ca3IsDrop[m] || this.ca3Credited[m]) continue;
          const age = nowTime - this.ca3Time[m];
          if (age < 14.0 || age > 600.0) continue;
          const mOff = m * k;
          let countActive = 0;
          let nEvSq = 0.0;
          let nNowSq = 0.0;
          let dot = 0.0;
          for (let i = 0; i < k; i++) {
            const dsM = this.ca3Sn[mOff + i] - this.ca3S[mOff + i];
            if (Math.abs(dsM) < 0.25) {
              const ev = this.ca3Sn[mOff + i];
              const nw = sNow[i];
              if (ev > 0.30) countActive += 1;
              nEvSq += ev * ev;
              nNowSq += nw * nw;
              dot += ev * nw;
            }
          }
          if (countActive < 2) continue;
          const nEv = Math.sqrt(nEvSq);
          const nNow = Math.sqrt(nNowSq);
          if (nEv < 0.45 || nNow < 0.45) continue;
          const sim = dot / (nEv * nNow + 1e-8);
          if (sim > bestSim) {
            bestSim = sim;
            bestM = m;
          }
        }
        if (bestM >= 0) {
          this.ca3Credited[bestM] = 1;
          const bonus = Math.min(5.5, 6.5 * credit);
          this.ca3RDel[bestM] = Math.max(this.ca3RDel[bestM], bonus);
          this.ca3Yield[bestM] = Math.min(3.5, this.ca3Yield[bestM] + 1.6 * credit);
          this.ca3Salience[bestM] = 3.0;
          this.delayedCreditLinks += 1;
          linkedSlot = bestM;
        }
      }

      this.mealCount += 1;
      this.lastMealTime = nowTime;
      if (this.mealCount === 1) {
        this.meanMealCredit = credit;
      } else {
        this.meanMealCredit = 0.90 * this.meanMealCredit + 0.10 * credit;
      }
    }

    if (this.activeGoalIdx >= 0 && this.activeGoalIdx < this.ca3Count) {
      if (l2Diff(sNow, 0, this.ca3S, this.activeGoalIdx * k, k) < 0.26) {
        this.frontierGoalsReached += 1;
        this.activeGoalIdx = -1;
        this.activeGoalTimer = 0.0;
      }
    }

    return [idx, linkedSlot];
  }

  _selectFrontierGoal(sNow, requireRare = false, minDist = 0.40) {
    if (this.ca3Count < 2) return -1;
    let bestI = -1;
    let bestSc = -1e9;
    const k = this.k;
    for (let i = 0; i < this.ca3Count; i++) {
      const d = l2Diff(this.ca3S, i * k, sNow, 0, k);
      if (d <= minDist) continue;
      if (requireRare) {
        if (!(this.ca3Rare[i] > 0.30 || this.ca3Yield[i] > 0.25 || this.ca3Visits[i] < 6.0)) {
          continue;
        }
      }
      const sc =
        (1.0 + 1.2 * this.ca3Rare[i]) / Math.sqrt(1.0 + this.ca3Visits[i]) +
        1.8 * this.ca3Yield[i] +
        0.25 * this.rng.random();
      if (sc > bestSc) {
        bestSc = sc;
        bestI = i;
      }
    }
    return bestI;
  }

  _tagOneVQActor1d(x, a, xn, r1, yV, done, curiosityScale, targetEntropyOverride, updateActor, recordDiag) {
    let rEff = r1;
    if (curiosityScale > 0.0) {
      rEff += curiosityScale * this._predictEpistemic1d(x, a);
    }

    const fb = this.feedbackMode;
    const rsteps = this.relaxSteps;

    // 1. V(x)
    const vPred = this.vNet.forward1d(x, true);
    const [lv, gv] = huberGradScalar(vPred, yV, 1.5);
    const [vGrads, vDiag] = this.vNet.accumulateTag1d(x, gv, fb, rsteps, recordDiag);
    if (recordDiag) {
      if (vDiag.feTrace) this.lastFeTrace = vDiag.feTrace;
      if (vDiag.layerEnergies) this.lastLayerEnergies = vDiag.layerEnergies;
      this.lastCosV = observerRefCosine1d(this.vNet.mlp, x, Float64Array.from([gv]), vGrads);
    }

    // 2. Twin 1-step Q1, Q2
    const vNext = done ? 0.0 : this.vTgt.forward1d(xn, false);
    const y1 = clampScalar(rEff + Block6StreamingAnalogCortex.GAMMA * vNext, -0.2, 12.0);
    const xa = concat2(x, a);
    const q1Pred = this.q1.forward1d(xa, true)[0];
    const q2Pred = this.q2.forward1d(xa, true)[0];
    const [lq1, gq1] = huberGradScalar(q1Pred, y1, 1.5);
    const [lq2, gq2] = huberGradScalar(q2Pred, y1, 1.5);
    const [, q1Grads] = this.q1.accumulateTag1d(xa, Float64Array.from([gq1]), fb, rsteps);
    this.q2.accumulateTag1d(xa, Float64Array.from([gq2]), fb, rsteps);
    if (recordDiag) {
      this.lastCosQ = observerRefCosine1d(this.q1, xa, Float64Array.from([gq1]), q1Grads);
    }

    // 3. Coupled Local Actor-Critic Pin Junction
    let actLoss = 0.0;
    let gAlpha = 0.0;
    if (updateActor) {
      const [actPi, logpPi, , std, eps, th, tLs] = this._actorSample1d(x, true, false);
      const xapi = concat2(x, actPi);
      const q1Pi = this.q1.forward1d(xapi, false)[0];
      const q2Pi = this.q2.forward1d(xapi, false)[0];
      const useQ1 = q1Pi <= q2Pi;
      const qMin = useQ1 ? q1Pi : q2Pi;
      const alphaF = this.alpha;
      actLoss = alphaF * logpPi - qMin;

      const negOne = Float64Array.from([-1.0]);
      const [, gxa] = useQ1
        ? this.q1.computeLocalUpdates1d(xapi, negOne, fb, rsteps)
        : this.q2.computeLocalUpdates1d(xapi, negOne, fb, rsteps);

      const p = this.p;
      const gActorRaw = new Float64Array(2 * p);
      const halfSpan = 0.5 * (Block6StreamingAnalogCortex.LOG_STD_MAX - Block6StreamingAnalogCortex.LOG_STD_MIN);
      for (let j = 0; j < p; j++) {
        const gAct = gxa[this.dX + j];
        const sech2 = 1.0 - th[j] * th[j];
        const dSquashDu = (2.0 * th[j] * sech2) / (sech2 + 1e-6);
        const gUFromQ = gAct * Block6StreamingAnalogCortex.ACT_SCALE * sech2;
        const gMu = gUFromQ + alphaF * dSquashDu;
        const se = std[j] * eps[j];
        const gLogStd = gUFromQ * se + alphaF * (-1.0 + dSquashDu * se);
        const gLogStdRaw = gLogStd * halfSpan * (1.0 - tLs[j] * tLs[j]);
        gActorRaw[j] = gMu;
        gActorRaw[p + j] = gLogStdRaw;
      }

      const [, actGrads] = this.actor.accumulateTag1d(x, gActorRaw, fb, rsteps);
      if (recordDiag) {
        this.lastCosActor = observerRefCosine1d(this.actor, x, gActorRaw, actGrads);
      }
      const hTgt = targetEntropyOverride !== null ? targetEntropyOverride : this.baseTargetEntropy;
      gAlpha = -(logpPi + hTgt);
    }

    return [lv, 0.5 * (lq1 + lq2), actLoss, gAlpha];
  }

  _tagOneDyn1d(x, s, p, a, sn, pn, rTotal, recordDiag) {
    const k = this.k;
    const pDim = this.p;
    const yDyn = new Float64Array(k + pDim + 1);
    for (let i = 0; i < k; i++) yDyn[i] = Block6StreamingAnalogCortex.DS_SCALE * (sn[i] - s[i]);
    for (let j = 0; j < pDim; j++) yDyn[k + j] = pn[j] - p[j];
    yDyn[k + pDim] = rTotal;
    const xa = concat2(x, a);
    const p1 = this.dyn1.forward1d(xa, true);
    const p2 = this.dyn2.forward1d(xa, true);
    const [l1, gd1] = huberGrad1d(p1, yDyn, 0.5);
    const [l2, gd2] = huberGrad1d(p2, yDyn, 0.5);
    const [, d1Grads] = this.dyn1.accumulateTag1d(xa, gd1, this.feedbackMode, this.relaxSteps);
    this.dyn2.accumulateTag1d(xa, gd2, this.feedbackMode, this.relaxSteps);
    if (recordDiag) {
      this.lastCosDyn = observerRefCosine1d(this.dyn1, xa, gd1, d1Grads);
    }
    return 0.5 * (l1 + l2);
  }

  _tagOneGcsl1d(s, p, goalS, aTarget) {
    const diff = new Float64Array(this.k);
    for (let i = 0; i < this.k; i++) diff[i] = goalS[i] - s[i];
    const gIn = concat4(s, p, goalS, diff);
    const rawG = this.gcsl.forward1d(gIn, true);
    const thG = new Float64Array(this.p);
    const aPred = new Float64Array(this.p);
    for (let j = 0; j < this.p; j++) {
      thG[j] = Math.tanh(rawG[j]);
      aPred[j] = Block6StreamingAnalogCortex.ACT_SCALE * thG[j];
    }
    const [lG, gAg] = huberGrad1d(aPred, aTarget, 0.5);
    const gRaw = new Float64Array(this.p);
    for (let j = 0; j < this.p; j++) {
      gRaw[j] = gAg[j] * Block6StreamingAnalogCortex.ACT_SCALE * (1.0 - thG[j] * thG[j]);
    }
    this.gcsl.accumulateTag1d(gIn, gRaw, this.feedbackMode, this.relaxSteps);
    return lG;
  }

  _commitVQActor(lvSum, lqSum, laSum, gaSum, nCrit, nAct, tauV, sampleDiag) {
    const fb = this.feedbackMode;
    const opt = this.optimizerMode;
    const cn = this.conductanceNoise;
    const bp = this.bitPrecision;
    this.vNet.commitCapture(4.5e-3, 2.6e-3, fb, opt, this.rng, cn, bp);
    this.q1.commitCapture(2.6e-3, fb, opt, this.rng, cn, bp);
    this.q2.commitCapture(2.6e-3, fb, opt, this.rng, cn, bp);
    if (nAct > 0) {
      this.actor.commitCapture(2.0e-3, fb, opt, this.rng, cn, bp);
      const gAlpha = gaSum / nAct;
      const stepA = 5.0e-4 * clampScalar(gAlpha, -2.0, 2.0);
      this.logAlpha = clampScalar(this.logAlpha - stepA, Math.log(0.004), Math.log(0.045));
      this.lastActorLoss = laSum / nAct;
    }
    if (nCrit > 0) {
      this.lastVLoss = lvSum / nCrit;
      this.lastQLoss = lqSum / nCrit;
    }
    this.vTgt.copyFrom(this.vNet, tauV);

    if (sampleDiag) {
      if (fb === 'kolen_pollack') {
        this.lastKpAlign = (
          this.vNet.mlp.meanKpAlignment() +
          this.q1.meanKpAlignment() +
          this.actor.meanKpAlignment() +
          this.dyn1.meanKpAlignment()
        ) / 4.0;
      } else {
        this.lastKpAlign = 1.0;
      }
    }
  }

  _runEngramBackwardTags(eIdx, maxTags, curiosityScale, targetEntropyOverride, updateActor, recordFirstDiag) {
    const L = this.engLen[eIdx];
    if (L <= 0) return [0.0, 0.0, 0.0, 0.0, 0, 0];
    const el = Block6StreamingAnalogCortex.ENGRAM_LEN;
    const gam = Block6StreamingAnalogCortex.GAMMA;
    const lam = Block6StreamingAnalogCortex.TD_LAMBDA;
    const oneMLam = 1.0 - lam;

    const gVals = new Float64Array(L);
    let gAcc = 0.0;
    for (let tI = L - 1; tI >= 0; tI--) {
      const off = eIdx * el + tI;
      const rH = this.engR[off];
      const dH = Boolean(this.engDone[off]);
      const vnH = dH ? 0.0 : this.vTgt.forward1d(this.engXn.subarray(off * this.dX, (off + 1) * this.dX), false);
      const boot = tI === L - 1 || dH ? vnH : oneMLam * vnH + lam * gAcc;
      gAcc = clampScalar(rH + (dH ? 0.0 : gam * boot), -0.2, 12.0);
      gVals[tI] = gAcc;
    }

    let lvS = 0.0, lqS = 0.0, laS = 0.0, gaS = 0.0;
    let nC = 0, nA = 0;
    const picked = [L - 1];
    for (let k = 0; k < Math.max(0, maxTags - 1); k++) picked.push(this.rng.integersScalar(0, L));
    for (let idxP = 0; idxP < picked.length; idxP++) {
      const tI = picked[idxP];
      const off = eIdx * el + tI;
      const [lv, lq, la, ga] = this._tagOneVQActor1d(
        this.engX.subarray(off * this.dX, (off + 1) * this.dX),
        this.engA.subarray(off * this.p, (off + 1) * this.p),
        this.engXn.subarray(off * this.dX, (off + 1) * this.dX),
        this.engR[off],
        gVals[tI],
        Boolean(this.engDone[off]),
        curiosityScale,
        targetEntropyOverride,
        updateActor,
        recordFirstDiag && idxP === 0
      );
      lvS += lv; lqS += lq; laS += la; gaS += ga;
      nC += 1;
      if (updateActor) nA += 1;
    }
    return [lvS, lqS, laS, gaS, nC, nA];
  }

  _runConsolidationCycle(curiosityScale = 0.01, targetEntropyOverride = null, trainAux = true, sleepMode = false, linkedSlot = null) {
    if ((!sleepMode && this.dlLen < 6) || (this.ca3Count < 2 && this.engCount < 1)) return;
    this.totalUpdates += 1;
    const sampleDiag = this.totalUpdates % 12 === 0;
    const gam = Block6StreamingAnalogCortex.GAMMA;
    const lam = Block6StreamingAnalogCortex.TD_LAMBDA;
    const oneMLam = 1.0 - lam;
    const dc = Block6StreamingAnalogCortex.DELAY_CAP;
    const el = Block6StreamingAnalogCortex.ENGRAM_LEN;

    let lvS = 0.0, lqS = 0.0, laS = 0.0, gaS = 0.0;
    let nC = 0, nA = 0;
    let diagDone = false;

    // (A) Live 24-stage causal delay line passes
    if (!sleepMode && this.dlLen >= 6) {
      const nDl = Math.min(dc, this.dlLen);
      const dlG = new Float64Array(nDl);
      const dlIdx = new Int32Array(nDl);
      let gAcc = 0.0;
      let hasNext = false;
      for (let b = 0; b < nDl; b++) {
        const c = ((this.dlPtr - 1 - b) % dc + dc) % dc;
        dlIdx[b] = c;
        const rH = this.dlR[c];
        const dH = Boolean(this.dlDone[c]);
        const vnH = dH ? 0.0 : this.vTgt.forward1d(this.dlXn.subarray(c * this.dX, (c + 1) * this.dX), false);
        const boot = hasNext && !dH ? oneMLam * vnH + lam * gAcc : vnH;
        gAcc = clampScalar(rH + (dH ? 0.0 : gam * boot), -0.2, 12.0);
        dlG[b] = gAcc;
        hasNext = !dH;
      }
      for (let kP = 0; kP < 4; kP++) {
        const bPick = this.rng.integersScalar(0, nDl);
        const c = dlIdx[bPick];
        const [lv, lq, la, ga] = this._tagOneVQActor1d(
          this.dlX.subarray(c * this.dX, (c + 1) * this.dX),
          this.dlA.subarray(c * this.p, (c + 1) * this.p),
          this.dlXn.subarray(c * this.dX, (c + 1) * this.dX),
          this.dlR[c],
          dlG[bPick],
          Boolean(this.dlDone[c]),
          curiosityScale,
          targetEntropyOverride,
          true,
          sampleDiag && !diagDone
        );
        diagDone = diagDone || sampleDiag;
        lvS += lv; lqS += lq; laS += la; gaS += ga;
        nC += 1; nA += 1;
      }
    }

    // (B) CA3 Winning Sequence Engrams
    const nEngCycles = sleepMode && this.engCount >= 1 ? 2 : (this.engCount >= 1 ? 1 : 0);
    for (let kE = 0; kE < nEngCycles; kE++) {
      const ePick = this.rng.integersScalar(0, this.engCount);
      const [elV, elQ, elA, elGa, ecN, eaN] = this._runEngramBackwardTags(
        ePick, 4, curiosityScale, targetEntropyOverride, true, sampleDiag && !diagDone
      );
      diagDone = diagDone || (sampleDiag && ecN > 0);
      lvS += elV; lqS += elQ; laS += elA; gaS += elGa;
      nC += ecN; nA += eaN;
    }

    // (C) Diverse CA3 Place Prototypes (4 serial 1D anchors)
    const nPlace = 4;
    if (this.ca3Count >= 1) {
      for (let kP = 0; kP < nPlace; kP++) {
        let m;
        if (kP === 0 && linkedSlot !== null && linkedSlot >= 0 && linkedSlot < this.ca3Count) {
          m = linkedSlot;
        } else {
          m = this.rng.integersScalar(0, this.ca3Count);
        }
        const rM = this.ca3R[m] + this.ca3RDel[m];
        const vnM = this.vTgt.forward1d(this.ca3Xn.subarray(m * this.dX, (m + 1) * this.dX), false);
        const yM = clampScalar(rM + gam * vnM, -0.2, 12.0);
        const [lv, lq, la, ga] = this._tagOneVQActor1d(
          this.ca3X.subarray(m * this.dX, (m + 1) * this.dX),
          this.ca3A.subarray(m * this.p, (m + 1) * this.p),
          this.ca3Xn.subarray(m * this.dX, (m + 1) * this.dX),
          rM, yM, false, curiosityScale, targetEntropyOverride, true, sampleDiag && !diagDone
        );
        diagDone = diagDone || sampleDiag;
        lvS += lv; lqS += lq; laS += la; gaS += ga;
        nC += 1; nA += 1;
      }
    }

    // (D) Epistemic-Gated CA3 Generative Dream Rollout (NREM sleep ONLY, V/Q + Imagined-HER only -> zero waking Dyna actor exploitation!)
    const wmConf = clampScalar(1.0 - this.wmLossEma / 0.18, 0.0, 1.0);
    if (sleepMode && wmConf >= 0.35 && this.ca3Count >= 4) {
      const mSeed = this.rng.integersScalar(0, this.ca3Count);
      const xD0 = this.ca3Xn.slice(mSeed * this.dX, (mSeed + 1) * this.dX);
      const [aD0] = this._actorSample1d(xD0, false, false);
      const [xD1, rD0, epi0] = this._imagineStep1d(xD0, aD0);
      if (epi0 < 0.25) {
        const [aD1] = this._actorSample1d(xD1, false, false);
        const [xD2, rD1, epi1] = this._imagineStep1d(xD1, aD1);
        const rD0C = rD0 >= 0.0 ? Math.max(0.0, rD0 - 0.35 * epi0) : Math.max(-0.2, rD0);
        if (epi1 < 0.25) {
          const rD1C = rD1 >= 0.0 ? Math.max(0.0, rD1 - 0.35 * epi1) : Math.max(-0.2, rD1);
          const v2 = this.vTgt.forward1d(xD2, false);
          const yD1 = clampScalar(rD1C + gam * v2, -0.2, 12.0);
          const v1 = this.vTgt.forward1d(xD1, false);
          const yD0 = clampScalar(rD0C + gam * (oneMLam * v1 + lam * yD1), -0.2, 12.0);
          const dreams = [
            [xD1, aD1, xD2, rD1C, yD1],
            [xD0, aD0, xD1, rD0C, yD0],
          ];
          for (const [xd, ad, xnd, rd, yd] of dreams) {
            const [lv, lq] = this._tagOneVQActor1d(
              xd, ad, xnd, rd, yd, false, 0.0, targetEntropyOverride, false, false
            );
            lvS += lv; lqS += lq;
            nC += 1;
          }
          if (trainAux) {
            const offP = 3 * this.k + this.nPairs;
            this._tagOneGcsl1d(
              xD0.subarray(0, this.k),
              xD0.subarray(offP, offP + this.p),
              xD2.subarray(0, this.k),
              aD0
            );
          }
          this.ca3DreamsTotal += 1;
        }
      }
    }

    this._commitVQActor(lvS, lqS, laS, gaS, nC, nA, 0.025, sampleDiag);

    // (E) World Model (dyn1/dyn2) & GCSL Tag-and-Capture
    if (trainAux) {
      let wmSum = 0.0;
      let wmN = 0;
      if (!sleepMode && this.dlLen >= 4) {
        for (let kW = 0; kW < 3; kW++) {
          const off = this.rng.integersScalar(1, this.dlLen + 1);
          const c = ((this.dlPtr - off) % dc + dc) % dc;
          if (!this.dlDone[c]) {
            wmSum += this._tagOneDyn1d(
              this.dlX.subarray(c * this.dX, (c + 1) * this.dX),
              this.dlS.subarray(c * this.k, (c + 1) * this.k),
              this.dlP.subarray(c * this.p, (c + 1) * this.p),
              this.dlA.subarray(c * this.p, (c + 1) * this.p),
              this.dlSn.subarray(c * this.k, (c + 1) * this.k),
              this.dlPn.subarray(c * this.p, (c + 1) * this.p),
              this.dlR[c],
              sampleDiag && kW === 0
            );
            wmN += 1;
          }
        }
      }
      if (this.ca3Count >= 1) {
        for (let kC = 0; kC < 4; kC++) {
          const m = this.rng.integersScalar(0, this.ca3Count);
          wmSum += this._tagOneDyn1d(
            this.ca3X.subarray(m * this.dX, (m + 1) * this.dX),
            this.ca3S.subarray(m * this.k, (m + 1) * this.k),
            this.ca3P.subarray(m * this.p, (m + 1) * this.p),
            this.ca3A.subarray(m * this.p, (m + 1) * this.p),
            this.ca3Sn.subarray(m * this.k, (m + 1) * this.k),
            this.ca3Pn.subarray(m * this.p, (m + 1) * this.p),
            this.ca3R[m] + this.ca3RDel[m],
            sampleDiag && wmN === 0 && kC === 0
          );
          wmN += 1;
        }
      }
      if (this.engCount >= 1) {
        for (let kE = 0; kE < 2; kE++) {
          const eI = this.rng.integersScalar(0, this.engCount);
          const L = this.engLen[eI];
          if (L > 0) {
            const tI = this.rng.integersScalar(0, L);
            const eOff = eI * el + tI;
            if (!this.engDone[eOff]) {
              wmSum += this._tagOneDyn1d(
                this.engX.subarray(eOff * this.dX, (eOff + 1) * this.dX),
                this.engS.subarray(eOff * this.k, (eOff + 1) * this.k),
                this.engP.subarray(eOff * this.p, (eOff + 1) * this.p),
                this.engA.subarray(eOff * this.p, (eOff + 1) * this.p),
                this.engSn.subarray(eOff * this.k, (eOff + 1) * this.k),
                this.engPn.subarray(eOff * this.p, (eOff + 1) * this.p),
                this.engR[eOff],
                false
              );
              wmN += 1;
            }
          }
        }
      }
      if (wmN > 0) {
        const fb = this.feedbackMode;
        const opt = this.optimizerMode;
        this.dyn1.commitCapture(3.2e-3, fb, opt, this.rng, this.conductanceNoise, this.bitPrecision);
        this.dyn2.commitCapture(3.2e-3, fb, opt, this.rng, this.conductanceNoise, this.bitPrecision);
        const wl = wmSum / wmN;
        this.lastWmLoss = wl;
        this.wmLossEma = 0.94 * this.wmLossEma + 0.06 * wl;
      }

      let gSum = 0.0;
      let gN = 0;
      if (!sleepMode && this.dlLen >= 3) {
        for (let kG = 0; kG < 4; kG++) {
          const bEnd = this.rng.integersScalar(0, Math.max(1, this.dlLen - 1));
          const maxD = Math.min(15, this.dlLen - 1 - bEnd);
          if (maxD < 1) continue;
          const delta = this.rng.integersScalar(1, maxD + 1);
          const cStart = ((this.dlPtr - 1 - (bEnd + delta)) % dc + dc) % dc;
          const cEnd = ((this.dlPtr - 1 - bEnd) % dc + dc) % dc;
          let ok = true;
          for (let st = bEnd + 1; st <= bEnd + delta; st++) {
            if (this.dlDone[((this.dlPtr - 1 - st) % dc + dc) % dc]) {
              ok = false;
              break;
            }
          }
          if (ok) {
            gSum += this._tagOneGcsl1d(
              this.dlS.subarray(cStart * this.k, (cStart + 1) * this.k),
              this.dlP.subarray(cStart * this.p, (cStart + 1) * this.p),
              this.dlSn.subarray(cEnd * this.k, (cEnd + 1) * this.k),
              this.dlA.subarray(cStart * this.p, (cStart + 1) * this.p)
            );
            gN += 1;
          }
        }
      }
      if (this.engCount >= 1) {
        for (let kG = 0; kG < 3; kG++) {
          const eI = this.rng.integersScalar(0, this.engCount);
          const L = this.engLen[eI];
          if (L >= 2) {
            const t0 = this.rng.integersScalar(0, L - 1);
            const t1 = this.rng.integersScalar(t0 + 1, L);
            const off0 = eI * el + t0;
            const off1 = eI * el + t1;
            gSum += this._tagOneGcsl1d(
              this.engS.subarray(off0 * this.k, (off0 + 1) * this.k),
              this.engP.subarray(off0 * this.p, (off0 + 1) * this.p),
              this.engSn.subarray(off1 * this.k, (off1 + 1) * this.k),
              this.engA.subarray(off0 * this.p, (off0 + 1) * this.p)
            );
            gN += 1;
          }
        }
      }
      if (gN > 0) {
        this.gcsl.commitCapture(
          2.5e-3, this.feedbackMode, this.optimizerMode, this.rng, this.conductanceNoise, this.bitPrecision
        );
        this.lastGcslLoss = gSum / gN;
      }
    }
  }

  _onCaloricSwrStream(curiosityScale = 0.01) {
    if (this.dlLen < 4) return;
    const dc = Block6StreamingAnalogCortex.DELAY_CAP;
    const gam = Block6StreamingAnalogCortex.GAMMA;
    const lam = Block6StreamingAnalogCortex.TD_LAMBDA;
    const oneMLam = 1.0 - lam;
    const maxLen = Math.min(dc, this.dlLen);

    const seq = [];
    for (let b = 0; b < maxLen; b++) {
      const c = ((this.dlPtr - 1 - b) % dc + dc) % dc;
      if (b > 0 && this.dlDone[c]) break;
      seq.push(c);
    }
    if (seq.length === 0) return;

    for (let swPass = 0; swPass < 2; swPass++) {
      this.totalUpdates += 1;
      let lvS = 0.0, lqS = 0.0, laS = 0.0, gaS = 0.0;
      let nC = 0, nA = 0;
      let gAcc = 0.0;
      const updAct = swPass === 1;
      for (let b = 0; b < seq.length; b++) {
        const c = seq[b];
        const rH = this.dlR[c];
        const dH = Boolean(this.dlDone[c]);
        const vnH = dH ? 0.0 : this.vTgt.forward1d(this.dlXn.subarray(c * this.dX, (c + 1) * this.dX), false);
        const boot = b === 0 ? vnH : oneMLam * vnH + lam * gAcc;
        gAcc = clampScalar(rH + (dH ? 0.0 : gam * boot), -0.2, 12.0);
        const [lv, lq, la, ga] = this._tagOneVQActor1d(
          this.dlX.subarray(c * this.dX, (c + 1) * this.dX),
          this.dlA.subarray(c * this.p, (c + 1) * this.p),
          this.dlXn.subarray(c * this.dX, (c + 1) * this.dX),
          rH, gAcc, dH, curiosityScale, null, updAct, false
        );
        lvS += lv; lqS += lq; laS += la; gaS += ga;
        nC += 1;
        if (updAct) nA += 1;
      }
      if (this.ca3Count >= 2) {
        for (let kP = 0; kP < 6; kP++) {
          const m = this.rng.integersScalar(0, this.ca3Count);
          const rM = this.ca3R[m] + this.ca3RDel[m];
          const vnM = this.vTgt.forward1d(this.ca3Xn.subarray(m * this.dX, (m + 1) * this.dX), false);
          const [lv, lq, la, ga] = this._tagOneVQActor1d(
            this.ca3X.subarray(m * this.dX, (m + 1) * this.dX),
            this.ca3A.subarray(m * this.p, (m + 1) * this.p),
            this.ca3Xn.subarray(m * this.dX, (m + 1) * this.dX),
            rM, clampScalar(rM + gam * vnM, -0.2, 12.0), false, curiosityScale, null, updAct, false
          );
          lvS += lv; lqS += lq; laS += la; gaS += ga;
          nC += 1;
          if (updAct) nA += 1;
        }
      }
      this._commitVQActor(lvS, lqS, laS, gaS, nC, nA, 0.05, false);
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
      this._dwellAnchorS = sNow.slice();
      this._dwellTime = 0.0;
    } else {
      this._noCreditTime += elapsed;
      if (this._dwellAnchorS === null || l2Diff(sNow, 0, this._dwellAnchorS, 0, this.k) > 0.07) {
        this._dwellAnchorS = sNow.slice();
        this._dwellTime = 0.0;
      } else {
        this._dwellTime += elapsed;
      }
    }

    const xNow = this.buildInput(sFast, sMemMed, sMemSlow, sDeltaMem, proprio, eFast, eSlow, hStar);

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

      const vPrevT = this.vTgt.forward1d(this._prevX, false);
      const vNowT = this.vTgt.forward1d(xNow, false);
      const tdFast = rExt + Block6StreamingAnalogCortex.GAMMA * vNowT - vPrevT;
      this.lastTdError = clampScalar(tdFast, -0.6, 1.4);

      if (!this.plasticityFrozen) {
        const dc = Block6StreamingAnalogCortex.DELAY_CAP;
        const dIdx = this.dlPtr;
        this.dlX.set(this._prevX, dIdx * this.dX);
        this.dlS.set(this._prevS, dIdx * this.k);
        this.dlP.set(this._prevP, dIdx * this.p);
        this.dlXn.set(xNow, dIdx * this.dX);
        this.dlSn.set(sNow, dIdx * this.k);
        this.dlPn.set(pNow, dIdx * this.p);
        this.dlA.set(this._prevA, dIdx * this.p);
        this.dlR[dIdx] = rExt;
        this.dlDone[dIdx] = 0;
        this.dlPtr = (dIdx + 1) % dc;
        this.dlLen = Math.min(dc, this.dlLen + 1);
        this.totalMacroSteps += 1;

        const salientWin = rExt > 0.14;
        if (salientWin) {
          this.salientEventsSeen += 1;
          this._captureWinningEngram(nowTime);
        }

        const xaLive = concat2(this._prevX, this._prevA);
        const p1L = this.dyn1.forward1d(xaLive, false);
        const p2L = this.dyn2.forward1d(xaLive, false);
        const k = this.k;
        const pDim = this.p;
        const dynOut = k + pDim + 1;
        let wmErrSum = 0.0;
        for (let i = 0; i < k; i++) {
          wmErrSum += Math.abs(0.5 * (p1L[i] + p2L[i]) - Block6StreamingAnalogCortex.DS_SCALE * (sNow[i] - this._prevS[i]));
        }
        for (let j = 0; j < pDim; j++) {
          wmErrSum += Math.abs(0.5 * (p1L[k + j] + p2L[k + j]) - (pNow[j] - this._prevP[j]));
        }
        wmErrSum += Math.abs(0.5 * (p1L[k + pDim] + p2L[k + pDim]) - rExt);
        const wmLiveErr = wmErrSum / dynOut;
        const wmSurprise = this.totalMacroSteps > 120 && wmLiveErr > Math.max(0.32, 2.4 * this.wmLossEma);
        if (wmSurprise && this.engCount > 0) {
          for (let e = 0; e < this.engCount; e++) this.engStrength[e] *= 0.95;
        }

        const [, linkedSlot] = this._updateCa3Bank(
          nowTime,
          this._prevX,
          this._prevS,
          this._prevP,
          this._prevA,
          xNow,
          sNow,
          pNow,
          rExt,
          credit,
          Math.abs(tdFast),
          wmSurprise
        );

        const sated = eFast >= 0.90 && eSlow >= 0.90;
        const stalled = (this._dwellTime >= 4.5 && this._noCreditTime >= 8.0) || this._noCreditTime >= 16.0;
        const curScale = sated || stalled ? 0.04 : 0.008;
        const hTgt = stalled || sated ? -0.25 * this.p : this.baseTargetEntropy;

        if (salientWin) {
          this._onCaloricSwrStream(curScale);
        }
        if (linkedSlot !== null) {
          for (let r = 0; r < 2; r++) {
            this._runConsolidationCycle(curScale, hTgt, false, false, linkedSlot);
          }
        }
        if (!salientWin && linkedSlot === null && this.totalMacroSteps % 2 === 0) {
          this._runConsolidationCycle(curScale, hTgt, this.totalMacroSteps % 4 === 0, false, null);
        }
      }
    }

    // Correlated OU exploration
    const ouRho = 0.76;
    const ouSig = Math.sqrt(1.0 - ouRho * ouRho);
    const zOu = this.rng.standardNormal(this.p);
    for (let j = 0; j < this.p; j++) {
      this._ouNoise[j] = ouRho * this._ouNoise[j] + ouSig * zOu[j];
    }

    this._sweepTimer -= elapsed;
    if (this._sweepTimer <= 0.0 || pain > 0.08 || credit > 0.02) {
      const vec = this.rng.uniformArray(-0.92, 0.92, this.p);
      let vn2 = 0.0;
      for (let j = 0; j < this.p; j++) vn2 += vec[j] * vec[j];
      const vnorm = Math.sqrt(vn2);
      if (vnorm < 0.80) {
        const sc = 0.88 / Math.max(vnorm, 1e-4);
        for (let j = 0; j < this.p; j++) {
          vec[j] = clampScalar(vec[j] * sc, -Block6StreamingAnalogCortex.ACT_SCALE, Block6StreamingAnalogCortex.ACT_SCALE);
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
      this.ca3Count >= 3
    ) {
      this.activeGoalIdx = this._selectFrontierGoal(sNow, deeplySated && !trueDeadlock);
      this.activeGoalTimer = 0.0;
    }

    let gOut = null;
    const active = this.isReady();
    let nextPrevA;
    if (active) {
      const aScale = Block6StreamingAnalogCortex.ACT_SCALE;
      let aChosen = new Float64Array(this.p);
      if (trueDeadlock && this.activeGoalIdx >= 0 && this.activeGoalIdx < this.ca3Count) {
        const gVec = this.ca3S.subarray(this.activeGoalIdx * this.k, (this.activeGoalIdx + 1) * this.k);
        const diff = new Float64Array(this.k);
        for (let i = 0; i < this.k; i++) diff[i] = gVec[i] - sNow[i];
        const gIn = concat4(sNow, pNow, gVec, diff);
        const rawG = this.gcsl.forward1d(gIn, false);
        for (let j = 0; j < this.p; j++) {
          aChosen[j] = clampScalar(aScale * Math.tanh(rawG[j]) + 0.18 * this._ouNoise[j], -aScale, aScale);
        }
      } else {
        const [aSamp0, , mu0, std0] = this._actorSample1d(xNow, false, false);
        const aMu = new Float64Array(this.p);
        const aNoisy = new Float64Array(this.p);
        const negSweep = new Float64Array(this.p);
        for (let j = 0; j < this.p; j++) {
          aMu[j] = aScale * Math.tanh(mu0[j]);
          aNoisy[j] = clampScalar(aMu[j] + 0.45 * std0[j] * this._ouNoise[j], -aScale, aScale);
          negSweep[j] = -this._ouSweep[j];
        }
        let aGoal = new Float64Array(this.p);
        if (this.activeGoalIdx >= 0 && this.activeGoalIdx < this.ca3Count) {
          const gVec = this.ca3S.subarray(this.activeGoalIdx * this.k, (this.activeGoalIdx + 1) * this.k);
          const diff = new Float64Array(this.k);
          for (let i = 0; i < this.k; i++) diff[i] = gVec[i] - sNow[i];
          const gIn = concat4(sNow, pNow, gVec, diff);
          const rawG = this.gcsl.forward1d(gIn, false);
          for (let j = 0; j < this.p; j++) aGoal[j] = aScale * Math.tanh(rawG[j]);
        } else {
          for (let j = 0; j < this.p; j++) {
            aGoal[j] = clampScalar(aMu[j] + 0.75 * this._ouSweep[j], -aScale, aScale);
          }
        }

        const cands = [
          aMu,
          aNoisy,
          this._prevA !== null ? this._prevA : aMu,
          this._ouSweep,
          negSweep,
          aGoal,
          aSamp0,
        ];
        for (let j = 0; j < this.p; j++) {
          const ap = aMu.slice();
          const am = aMu.slice();
          ap[j] = 0.90;
          am[j] = -0.90;
          cands.push(ap);
          cands.push(am);
        }

        const wmConf = clampScalar(1.0 - this.wmLossEma / 0.16, 0.0, 1.0);
        const wMb = 0.65 * wmConf;
        const betaE = deeplySated ? 0.12 : (urgentHungry ? 0.02 : 0.05);

        let bestScore = -1e18;
        let bestA = aMu;
        let minQ = 1e18;
        let maxQ = -1e18;
        let epiSum = 0.0;
        const gam = Block6StreamingAnalogCortex.GAMMA;

        for (let ci = 0; ci < cands.length; ci++) {
          const aC = cands[ci];
          const xaC = concat2(xNow, aC);
          const q1V = this.q1.forward1d(xaC, false)[0];
          const q2V = this.q2.forward1d(xaC, false)[0];
          const qMf = q1V <= q2V ? q1V : q2V;

          const [x1, r1, epi1] = this._imagineStep1d(xNow, aC);
          const m1 = this._actorMean1d(x1);
          const a1 = new Float64Array(this.p);
          for (let j = 0; j < this.p; j++) a1[j] = 0.55 * aC[j] + 0.45 * m1[j];
          const [x2, r2, epi2] = this._imagineStep1d(x1, a1);
          const v2 = this.vNet.forward1d(x2, false);
          const qMb = r1 + gam * r2 + (gam * gam) * v2;

          const uEpi = 0.5 * (epi1 + epi2);
          epiSum += uEpi;
          const qPlan = (1.0 - wMb) * qMf + wMb * qMb;
          if (qPlan < minQ) minQ = qPlan;
          if (qPlan > maxQ) maxQ = qPlan;
          const sc = this.plasticityFrozen ? qPlan : qPlan + betaE * uEpi;
          if (sc > bestScore) {
            bestScore = sc;
            bestA = aC;
          }
        }

        this.lastEpistemic = epiSum / cands.length;
        this.lastVEst = maxQ;

        const qSpread = maxQ - minQ;
        if (!this.plasticityFrozen && qSpread < 0.04 && this._noCreditTime > 2.2) {
          for (let j = 0; j < this.p; j++) {
            aChosen[j] = clampScalar(0.25 * bestA[j] + 0.75 * this._ouSweep[j], -aScale, aScale);
          }
        } else {
          const noiseScale = this.plasticityFrozen
            ? 0.0
            : (this.salientEventsSeen > 20 && this._noCreditTime < 6.0 ? 0.07 : 0.16);
          for (let j = 0; j < this.p; j++) {
            aChosen[j] = clampScalar(bestA[j] + noiseScale * this._ouNoise[j], -aScale, aScale);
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
    if (this.plasticityFrozen || (this.ca3Count < 4 && this.engCount < 1)) return;
    for (let i = 0; i < 24; i++) {
      this._runConsolidationCycle(0.015, null, i % 2 === 0, true, null);
    }
    let rec = 0;
    const nets = [this.actor, this.vNet, this.q1, this.q2, this.dyn1, this.dyn2, this.gcsl];
    for (const net of nets) {
      rec += net.sleepHygiene(this.rng, 0.9985);
    }
    this.recycledUnitsTotal += rec;
  }

  exportState(maxReplay = 0, precision = 'f64', includeOpt = true) {
    const cc = this.ca3Count;
    const ec = this.engCount;
    const el = Block6StreamingAnalogCortex.ENGRAM_LEN;
    const dc = Block6StreamingAnalogCortex.DELAY_CAP;
    return {
      format: 'block6_streaming_v41',
      k: this.k,
      p: this.p,
      d_x: this.dX,
      h_dim: this.hDim,
      rng_state: this.rng._m._state >>> 0,
      engine: this.engine,
      feedback_mode: this.feedbackMode,
      optimizer_mode: this.optimizerMode,
      relax_steps: this.relaxSteps,
      conductance_noise: this.conductanceNoise,
      bit_precision: this.bitPrecision,
      log_alpha: this.logAlpha,
      total_macro_steps: this.totalMacroSteps,
      salient_events_seen: this.salientEventsSeen,
      total_updates: this.totalUpdates,
      ca3_dreams_total: this.ca3DreamsTotal,
      ca3_reconsolidations: this.ca3Reconsolidations,
      recycled_units_total: this.recycledUnitsTotal,
      mean_meal_credit: this.meanMealCredit,
      meal_count: this.mealCount,
      delayed_credit_links: this.delayedCreditLinks,
      last_wm_loss: this.lastWmLoss,
      wm_loss_ema: this.wmLossEma,
      last_v_est: this.lastVEst,
      last_td_error: this.lastTdError,
      last_epistemic: this.lastEpistemic,
      last_cos_v: this.lastCosV,
      last_cos_q: this.lastCosQ,
      last_cos_actor: this.lastCosActor,
      last_cos_dyn: this.lastCosDyn,
      last_kp_align: this.lastKpAlign,
      actor: this.actor.exportState(precision, includeOpt),
      v_net: this.vNet.exportState(precision, includeOpt),
      v_tgt: this.vTgt.exportState(precision, false),
      q1: this.q1.exportState(precision, includeOpt),
      q2: this.q2.exportState(precision, includeOpt),
      dyn_1: this.dyn1.exportState(precision, includeOpt),
      dyn_2: this.dyn2.exportState(precision, includeOpt),
      gcsl: this.gcsl.exportState(precision, includeOpt),
      engrams: {
        count: ec,
        ptr: this.engPtr,
        x: packTypedArray(this.engX.subarray(0, ec * el * this.dX), [ec, el, this.dX], precision),
        s: packTypedArray(this.engS.subarray(0, ec * el * this.k), [ec, el, this.k], precision),
        p: packTypedArray(this.engP.subarray(0, ec * el * this.p), [ec, el, this.p], precision),
        xn: packTypedArray(this.engXn.subarray(0, ec * el * this.dX), [ec, el, this.dX], precision),
        sn: packTypedArray(this.engSn.subarray(0, ec * el * this.k), [ec, el, this.k], precision),
        pn: packTypedArray(this.engPn.subarray(0, ec * el * this.p), [ec, el, this.p], precision),
        a: packTypedArray(this.engA.subarray(0, ec * el * this.p), [ec, el, this.p], precision),
        r: packTypedArray(this.engR.subarray(0, ec * el), [ec, el], precision),
        done: packTypedArray(this.engDone.subarray(0, ec * el), [ec, el], precision, true),
        len: Array.from(this.engLen.subarray(0, ec)),
        time: packTypedArray(this.engTime.subarray(0, ec), [ec], precision),
        strength: packTypedArray(this.engStrength.subarray(0, ec), [ec], precision),
      },
      ca3: {
        count: cc,
        x: packTypedArray(this.ca3X.subarray(0, cc * this.dX), [cc, this.dX], precision),
        s: packTypedArray(this.ca3S.subarray(0, cc * this.k), [cc, this.k], precision),
        p: packTypedArray(this.ca3P.subarray(0, cc * this.p), [cc, this.p], precision),
        a: packTypedArray(this.ca3A.subarray(0, cc * this.p), [cc, this.p], precision),
        xn: packTypedArray(this.ca3Xn.subarray(0, cc * this.dX), [cc, this.dX], precision),
        sn: packTypedArray(this.ca3Sn.subarray(0, cc * this.k), [cc, this.k], precision),
        pn: packTypedArray(this.ca3Pn.subarray(0, cc * this.p), [cc, this.p], precision),
        r: packTypedArray(this.ca3R.subarray(0, cc), [cc], precision),
        r_del: packTypedArray(this.ca3RDel.subarray(0, cc), [cc], precision),
        visits: packTypedArray(this.ca3Visits.subarray(0, cc), [cc], precision),
        rare: packTypedArray(this.ca3Rare.subarray(0, cc), [cc], precision),
        yield: packTypedArray(this.ca3Yield.subarray(0, cc), [cc], precision),
        salience: packTypedArray(this.ca3Salience.subarray(0, cc), [cc], precision),
        time: packTypedArray(this.ca3Time.subarray(0, cc), [cc], precision),
        is_drop: packTypedArray(this.ca3IsDrop.subarray(0, cc), [cc], precision, true),
        credited: packTypedArray(this.ca3Credited.subarray(0, cc), [cc], precision, true),
      },
      delay_line: {
        len: this.dlLen,
        ptr: this.dlPtr,
        x: packTypedArray(this.dlX, [dc, this.dX], precision),
        s: packTypedArray(this.dlS, [dc, this.k], precision),
        p: packTypedArray(this.dlP, [dc, this.p], precision),
        xn: packTypedArray(this.dlXn, [dc, this.dX], precision),
        sn: packTypedArray(this.dlSn, [dc, this.k], precision),
        pn: packTypedArray(this.dlPn, [dc, this.p], precision),
        a: packTypedArray(this.dlA, [dc, this.p], precision),
        r: packTypedArray(this.dlR, [dc], precision),
        done: packTypedArray(this.dlDone, [dc], precision, true),
      },
    };
  }

  loadState(st) {
    const ecCap = Block6StreamingAnalogCortex.ENGRAM_CAP;
    const el = Block6StreamingAnalogCortex.ENGRAM_LEN;
    const ccCap = Block6StreamingAnalogCortex.CA3_CAP;
    const dc = Block6StreamingAnalogCortex.DELAY_CAP;

    this.rng._m._state = Number(st.rng_state) >>> 0;
    this.feedbackMode = String(st.feedback_mode ?? this.feedbackMode);
    this.optimizerMode = String(st.optimizer_mode ?? this.optimizerMode);
    this.relaxSteps = Number(st.relax_steps ?? this.relaxSteps) | 0;
    this.conductanceNoise = Number(st.conductance_noise ?? this.conductanceNoise);
    this.bitPrecision = Number(st.bit_precision ?? this.bitPrecision) | 0;
    this.logAlpha = Number(st.log_alpha);
    this.totalMacroSteps = Number(st.total_macro_steps ?? 0) | 0;
    this.salientEventsSeen = Number(st.salient_events_seen ?? 0) | 0;
    this.totalUpdates = Number(st.total_updates) | 0;
    this.ca3DreamsTotal = Number(st.ca3_dreams_total ?? 0) | 0;
    this.ca3Reconsolidations = Number(st.ca3_reconsolidations ?? 0) | 0;
    this.recycledUnitsTotal = Number(st.recycled_units_total ?? 0) | 0;
    this.meanMealCredit = Number(st.mean_meal_credit ?? 0.0);
    this.mealCount = Number(st.meal_count ?? 0) | 0;
    this.delayedCreditLinks = Number(st.delayed_credit_links ?? 0) | 0;
    this.lastWmLoss = Number(st.last_wm_loss ?? 0.5);
    this.wmLossEma = Number(st.wm_loss_ema ?? this.lastWmLoss);
    this.lastVEst = Number(st.last_v_est ?? 0.0);
    this.lastTdError = Number(st.last_td_error ?? 0.0);
    this.lastEpistemic = Number(st.last_epistemic ?? 0.0);
    this.lastCosV = Number(st.last_cos_v ?? 1.0);
    this.lastCosQ = Number(st.last_cos_q ?? 1.0);
    this.lastCosActor = Number(st.last_cos_actor ?? 1.0);
    this.lastCosDyn = Number(st.last_cos_dyn ?? 1.0);
    this.lastKpAlign = Number(st.last_kp_align ?? 1.0);

    this.actor.loadState(st.actor);
    this.vNet.loadState(st.v_net);
    this.vTgt.loadState(st.v_tgt);
    this.q1.loadState(st.q1);
    this.q2.loadState(st.q2);
    this.dyn1.loadState(st.dyn_1);
    this.dyn2.loadState(st.dyn_2);
    this.gcsl.loadState(st.gcsl);

    const en = st.engrams;
    if (en) {
      const ec = Math.min(ecCap, Number(en.count ?? 0) | 0);
      this.engCount = ec;
      this.engPtr = (Number(en.ptr ?? 0) | 0) % ecCap;
      if (ec > 0) {
        this.engX.set(unpackTypedArray(en.x).subarray(0, ec * el * this.dX), 0);
        this.engS.set(unpackTypedArray(en.s).subarray(0, ec * el * this.k), 0);
        this.engP.set(unpackTypedArray(en.p).subarray(0, ec * el * this.p), 0);
        this.engXn.set(unpackTypedArray(en.xn).subarray(0, ec * el * this.dX), 0);
        this.engSn.set(unpackTypedArray(en.sn).subarray(0, ec * el * this.k), 0);
        this.engPn.set(unpackTypedArray(en.pn).subarray(0, ec * el * this.p), 0);
        this.engA.set(unpackTypedArray(en.a).subarray(0, ec * el * this.p), 0);
        this.engR.set(unpackTypedArray(en.r).subarray(0, ec * el), 0);
        this.engDone.set(unpackTypedArray(en.done, true).subarray(0, ec * el), 0);
        const lens = en.len || [];
        for (let i = 0; i < ec; i++) this.engLen[i] = i < lens.length ? (Number(lens[i]) | 0) : 0;
        this.engTime.set(unpackTypedArray(en.time).subarray(0, ec), 0);
        if (en.strength) {
          this.engStrength.set(unpackTypedArray(en.strength).subarray(0, ec), 0);
        } else {
          this.engStrength.fill(1.0, 0, ec);
        }
      }
    }

    const ca = st.ca3;
    if (ca) {
      const cc = Math.min(ccCap, Number(ca.count ?? 0) | 0);
      this.ca3Count = cc;
      if (cc > 0) {
        this.ca3X.set(unpackTypedArray(ca.x).subarray(0, cc * this.dX), 0);
        this.ca3S.set(unpackTypedArray(ca.s).subarray(0, cc * this.k), 0);
        this.ca3P.set(unpackTypedArray(ca.p).subarray(0, cc * this.p), 0);
        this.ca3A.set(unpackTypedArray(ca.a).subarray(0, cc * this.p), 0);
        this.ca3Xn.set(unpackTypedArray(ca.xn).subarray(0, cc * this.dX), 0);
        this.ca3Sn.set(unpackTypedArray(ca.sn).subarray(0, cc * this.k), 0);
        this.ca3Pn.set(unpackTypedArray(ca.pn).subarray(0, cc * this.p), 0);
        this.ca3R.set(unpackTypedArray(ca.r).subarray(0, cc), 0);
        this.ca3RDel.set(unpackTypedArray(ca.r_del).subarray(0, cc), 0);
        this.ca3Visits.set(unpackTypedArray(ca.visits).subarray(0, cc), 0);
        this.ca3Rare.set(unpackTypedArray(ca.rare).subarray(0, cc), 0);
        this.ca3Yield.set(unpackTypedArray(ca.yield).subarray(0, cc), 0);
        this.ca3Salience.set(unpackTypedArray(ca.salience).subarray(0, cc), 0);
        this.ca3Time.set(unpackTypedArray(ca.time).subarray(0, cc), 0);
        this.ca3IsDrop.set(unpackTypedArray(ca.is_drop, true).subarray(0, cc), 0);
        this.ca3Credited.set(unpackTypedArray(ca.credited, true).subarray(0, cc), 0);
      }
    }

    const dl = st.delay_line;
    if (dl) {
      this.dlLen = Math.min(dc, Number(dl.len ?? 0) | 0);
      this.dlPtr = (Number(dl.ptr ?? 0) | 0) % dc;
      this.dlX.set(unpackTypedArray(dl.x));
      this.dlS.set(unpackTypedArray(dl.s));
      this.dlP.set(unpackTypedArray(dl.p));
      this.dlXn.set(unpackTypedArray(dl.xn));
      this.dlSn.set(unpackTypedArray(dl.sn));
      this.dlPn.set(unpackTypedArray(dl.pn));
      this.dlA.set(unpackTypedArray(dl.a));
      this.dlR.set(unpackTypedArray(dl.r));
      this.dlDone.set(unpackTypedArray(dl.done, true));
    }

    this._hasPrev = false;
    this._prevX = null;
    this._prevS = null;
    this._prevP = null;
    this._prevA = null;
    this._dwellAnchorS = null;
    this._dwellTime = 0.0;
    this._noCreditTime = 0.0;
    this._ouNoise.fill(0.0);
    this.activeGoalIdx = -1;
    this.activeGoalTimer = 0.0;
    this.recentCa3 = [];
  }

  paramCount() {
    let total = this.vNet.wLin.length + 1;
    const nets = [this.actor, this.vNet.mlp, this.q1, this.q2, this.dyn1, this.dyn2, this.gcsl];
    for (const net of nets) {
      for (const layer of [net.l1, net.l2, net.l3]) {
        total += layer.w.length + layer.b.length;
      }
    }
    return total;
  }

  inspect() {
    const cosMean = 0.25 * (this.lastCosV + this.lastCosQ + this.lastCosActor + this.lastCosDyn);
    const perTr = 2 * this.dX + 2 * this.k + 3 * this.p + 2;
    const dc = Block6StreamingAnalogCortex.DELAY_CAP;
    const ec = Block6StreamingAnalogCortex.ENGRAM_CAP;
    const el = Block6StreamingAnalogCortex.ENGRAM_LEN;
    const cc = Block6StreamingAnalogCortex.CA3_CAP;
    const totalHippoStates = dc + ec * el + cc;
    const hippoKb = Math.round(((totalHippoStates * perTr + cc * 6) * 4.0 / 1024.0) * 10.0) / 10.0;
    return {
      active: this.isReady(),
      analog_cortex: true,
      analog_mode: true,
      streaming_v41: true,
      backprop_calls: 0,
      engine: this.engine,
      feedback_mode: this.feedbackMode,
      optimizer_mode: this.optimizerMode,
      relax_steps: this.relaxSteps,
      conductance_noise: this.conductanceNoise,
      bit_precision: this.bitPrecision,
      buf_size: this.ca3Count + this.engCount * el,
      replay_ram_transitions: 0,
      ca3_count: this.ca3Count,
      ca3_cap: cc,
      engram_count: this.engCount,
      engram_cap: ec,
      engram_len: el,
      delay_len: this.dlLen,
      delay_cap: dc,
      ca3_dreams_total: this.ca3DreamsTotal,
      ca3_reconsolidations: this.ca3Reconsolidations,
      total_updates: this.totalUpdates,
      alpha: this.alpha,
      last_v_est: this.lastVEst,
      last_td_error: this.lastTdError,
      last_epistemic: this.lastEpistemic,
      last_wm_loss: this.lastWmLoss,
      last_q_loss: this.lastQLoss,
      last_v_loss: this.lastVLoss,
      last_actor_loss: this.lastActorLoss,
      last_gcsl_loss: this.lastGcslLoss,
      frontier_count: this.ca3Count,
      frontier_goals_reached: this.frontierGoalsReached,
      delayed_credit_links: this.delayedCreditLinks,
      recycled_units: this.recycledUnitsTotal,
      param_count: this.paramCount(),
      free_energy_trace: this.lastFeTrace.slice(),
      fe_trace: this.lastFeTrace.slice(),
      layer_energies: this.lastLayerEnergies.slice(),
      cos_align_v: this.lastCosV,
      cos_align_q: this.lastCosQ,
      cos_align_actor: this.lastCosActor,
      cos_align_dyn: this.lastCosDyn,
      cos_align_mean: cosMean,
      kp_fb_align: this.lastKpAlign,
      hw_footprint: {
        batch_size_max: 1,
        replay_ram_transitions: 0,
        delay_line_stages: dc,
        ca3_engrams: `${ec}x${el}`,
        ca3_place_slots: cc,
        total_hippo_states: totalHippoStates,
        hippocampal_state_kb: hippoKb,
        total_synapses: this.paramCount(),
      },
    };
  }
}
