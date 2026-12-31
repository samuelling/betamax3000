// What something did, written down against the clock everything broken runs on (D.t in ruin.js): a row of numbers for every moment in which it changed. Asked for a moment, it says how things stood; run backwards, it forgets.
export class Reel {
  constructor(n, ang = []) { this.n = n; this.t = []; this.r = []; this.ang = ang }
  get last() { return this.r[this.r.length - 1] }
  /** at the moment t it is so. A row like the one before is not written twice; when something begins to move after a rest, the rest is closed first */
  push(t, row, e = 1e-5) { const l = this.last, m = this.t.length; if (l) { let same = true; for (let i = 0; i < this.n; i++) if (Math.abs(l[i] - row[i]) > e) { same = false; break } if (same) { this.idle = t; return false } if (this.idle > this.t[m - 1]) { this.t.push(this.idle); this.r.push(l) } } this.idle = 0; this.t.push(t); this.r.push(Float64Array.from(row)); return true }
  /** how things stood at t. cut: and everything after that has not happened */
  at(t, o, cut) {
    const T = this.t, m = T.length; if (!m) return null; if (this.idle > t) this.idle = 0; let a = 0, b = m - 1; while (a < b) { const k = (a + b + 1) >> 1; if (T[k] <= t) a = k; else b = k - 1 } const p = this.r[a], q = this.r[Math.min(m - 1, a + 1)], t0 = T[a], t1 = T[Math.min(m - 1, a + 1)], u = t1 > t0 ? Math.min(1, Math.max(0, (t - t0) / (t1 - t0))) : 0; for (let i = 0; i < this.n; i++) { let d = q[i] - p[i]; if (this.ang.includes(i)) { d %= 2 * Math.PI; if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI } o[i] = p[i] + d * u } if (cut && a + 2 < m) { T.length = a + 2; this.r.length = a + 2 } return o
  }
  /** has anything changed between these two moments? */ busy(a, b) { const T = this.t; for (let i = T.length - 1; i > 0; i--) { if (T[i] < a) return false; if (T[i - 1] <= b && T[i] >= a && T[i] - T[i - 1] < .4) return true } return false }
  /** only how it began */ first() { this.t.length = this.r.length = Math.min(1, this.t.length); this.idle = 0; return this.r[0] }
}
