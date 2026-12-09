/**
 * Bit-exact Mulberry32 deterministic PRNG matching organism/python/prng.py bit-for-bit.
 */
export class Mulberry32 {
  constructor(seed = 42) {
    this._state = (seed >>> 0);
  }

  nextFloat() {
    this._state = (this._state + 0x6d2b79f5) >>> 0;
    let t = this._state;
    t = Math.imul(t ^ (t >>> 15), t | 1) >>> 0;
    t = (t ^ ((t + (Math.imul(t ^ (t >>> 7), t | 61) >>> 0)) >>> 0)) >>> 0;
    const out = (t ^ (t >>> 14)) >>> 0;
    return out / 4294967296.0;
  }

  uniform(low = -1.0, high = 1.0) {
    return low + (high - low) * this.nextFloat();
  }

  gaussian() {
    let u1 = this.nextFloat();
    if (u1 < 1e-12) u1 = 1e-12;
    const u2 = this.nextFloat();
    return Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2.0 * Math.PI * u2);
  }
}
