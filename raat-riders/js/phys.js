// Riding, crashing and falling. Plain numbers only, so it runs without a screen (see tools/test-phys.mjs).
// Units: metres, seconds, radians. +z is forward, +x is left, +y is up.
import { Grid, SIZE, along, signal } from './city.js';
export const G = 9.81;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };

// ---------- the city as solid shapes, sorted into squares. `movers` are the vehicles near the player, each with its own speed
export class Ground {
  constructor(city) { this.city = city; this.grid = new Grid(8); this.movers = []; for (const o of city.solids) { const b = { y0: 0, vx: 0, vz: 0, ...o, c: Math.cos(o.r || 0), s: Math.sin(o.r || 0) }, ex = Math.abs(b.c) * b.hx + Math.abs(b.s) * b.hz + 1.5, ez = Math.abs(b.s) * b.hx + Math.abs(b.c) * b.hz + 1.5; this.grid.add(b, b.x - ex, b.z - ez, b.x + ex, b.z + ez); } this.height = city.height; }
  // height of a low divider a person can climb over, or 0
  climb(x, z) { let h = 0; for (const b of this.grid.at(x, z)) if (b.low) { const dx = x - b.x, dz = z - b.z; if (Math.abs(dx * b.c - dz * b.s) < b.hx + .2 && Math.abs(dx * b.s + dz * b.c) < b.hz + .1) h = b.h; } return h; }
  // deepest contact of a ball with walls and solids: { nx, ny, nz, d, vx, vz } or null
  hit(x, y, z, r, skip) {
    let best = null; const put = (nx, ny, nz, d, b) => { if (d > 0 && (!best || d > best.d)) best = { nx, ny, nz, d, vx: b ? b.vx : 0, vz: b ? b.vz : 0, b }; };
    const one = b => {
      const dx = x - b.x, dz = z - b.z, R = r + b.hx + b.hz; if (dx * dx + dz * dz > R * R || b === skip || (skip === 'low' && b.low)) return; const lx = dx * b.c - dz * b.s, lz = dx * b.s + dz * b.c, my = (b.y0 + b.h) / 2, hy = (b.h - b.y0) / 2, ly = y - my;
      const qx = Math.abs(lx) - b.hx, qy = Math.abs(ly) - hy, qz = Math.abs(lz) - b.hz; let nx = 0, ny = 0, nz = 0, d;
      if (qx < 0 && qy < 0 && qz < 0) { if (ly > 0 && qy > qx && qy > qz) { ny = 1; d = r - qy; } else if (qx > qz) { nx = Math.sign(lx) || 1; d = r - qx; } else { nz = Math.sign(lz) || 1; d = r - qz; } }
      else { const ax = Math.max(qx, 0) * Math.sign(lx), ay = Math.max(qy, 0) * Math.sign(ly), az = Math.max(qz, 0) * Math.sign(lz), l = Math.hypot(ax, ay, az); if (l >= r || l < 1e-9) return; nx = ax / l; ny = ay / l; nz = az / l; d = r - l; }
      put(nx * b.c + nz * b.s, ny, -nx * b.s + nz * b.c, d, b);
    };
    for (const b of this.grid.at(x, z)) one(b); for (const b of this.movers) one(b); return best;
  }
}

// ---------- a set of heavy points joined by rods: used for the falling rider and the tumbling scooter
export class Points {
  constructor(P, rad, fr = .6) { this.n = P.length / 3; this.p = Float64Array.from(P); this.o = Float64Array.from(P); this.v = new Float64Array(P.length); this.w = new Float64Array(this.n).fill(1); this.rad = rad; this.fr = fr; this.rods = []; this.t = 0; this.quiet = 0; this.hitV = 0; }
  dist(a, b) { const p = this.p; return Math.hypot(p[a * 3] - p[b * 3], p[a * 3 + 1] - p[b * 3 + 1], p[a * 3 + 2] - p[b * 3 + 2]); }
  rod(a, b, lo = 1, hi = lo, len = this.dist(a, b)) { this.rods.push([a, b, len * lo, len * hi]); }
  solveRods() {
    const p = this.p, w = this.w; for (const [a, b, lo, hi] of this.rods) { const i = a * 3, j = b * 3, x = p[i] - p[j], y = p[i + 1] - p[j + 1], z = p[i + 2] - p[j + 2], l = Math.hypot(x, y, z) || 1e-6, L = l < lo ? lo : l > hi ? hi : l; if (L === l) continue; const k = (l - L) / l / (w[a] + w[b]); p[i] -= x * k * w[a]; p[i + 1] -= y * k * w[a]; p[i + 2] -= z * k * w[a]; p[j] += x * k * w[b]; p[j + 1] += y * k * w[b]; p[j + 2] += z * k * w[b]; }
  }
  touch(g, dt) { // contacts, with sliding friction
    const p = this.p, o = this.o; for (let k = 0; k < this.n; k++) {
      const i = k * 3, r = this.rad[k]; let q = g.hit(p[i], p[i + 1], p[i + 2], r), gy = g.height(p[i], p[i + 2]) + r - p[i + 1];
      for (let m = 0; m < 2; m++) { let nx, ny, nz, d, vx = 0, vz = 0; if (m === 0) { if (!q) continue; ({ nx, ny, nz, d, vx, vz } = q); } else { if (gy <= 0) continue; nx = nz = 0; ny = 1; d = gy; }
        d = Math.min(d, .25); let tx = p[i] - o[i] - vx * dt, ty = p[i + 1] - o[i + 1], tz = p[i + 2] - o[i + 2]; const vn = tx * nx + ty * ny + tz * nz; if (-vn / dt > this.hitV) this.hitV = -vn / dt; tx -= vn * nx; ty -= vn * ny; tz -= vn * nz; const tl = Math.hypot(tx, ty, tz), f = tl > 1e-9 ? Math.min(1, this.fr * (d + Math.max(0, -vn) * .12) / tl) : 0;
        p[i] += nx * d - tx * f; p[i + 1] += ny * d - ty * f; p[i + 2] += nz * d - tz * f; if (m === 0) gy = g.height(p[i], p[i + 2]) + r - p[i + 1]; }
    }
  }
  begin(dt) { const { p, o, v } = this; for (let i = 0; i < p.length; i++) { if (i % 3 === 1) v[i] -= G * dt; o[i] = p[i]; p[i] += v[i] * dt; } }
  end(dt) { const { p, o, v } = this; let e = 0; const damp = Math.exp(-dt * .35); for (let i = 0; i < p.length; i++) { v[i] = clamp((p[i] - o[i]) / dt * damp, -32, 32); e += v[i] * v[i]; } this.speed = Math.sqrt(e / this.n); this.t += dt; this.quiet = this.speed < .55 ? this.quiet + dt : 0; }
  shift(dz) { for (let i = 2; i < this.p.length; i += 3) { this.p[i] += dz; this.o[i] += dz; } }
  mean(out = [0, 0, 0]) { out[0] = out[1] = out[2] = 0; for (let i = 0; i < this.p.length; i++) out[i % 3] += this.p[i] / this.n; return out; }
}

// ---------- the rider's body: 18 joints
export const J = { pelvis: 0, hipL: 1, hipR: 2, chest: 3, neck: 4, head: 5, shL: 6, shR: 7, elL: 8, elR: 9, wrL: 10, wrR: 11, knL: 12, knR: 13, anL: 14, anR: 15, toL: 16, toR: 17 };
const RAD = [.12, .11, .11, .13, .07, .115, .085, .085, .05, .05, .05, .05, .065, .065, .055, .055, .04, .04];
export function bodyRods(b) { // lengths come from the seated pose the body is built in
  const r = (a, c, lo, hi, len) => b.rod(J[a], J[c], lo, hi, len), L = (a, c) => b.dist(J[a], J[c]);
  for (const [a, c] of [['pelvis', 'hipL'], ['pelvis', 'hipR'], ['hipL', 'hipR'], ['chest', 'shL'], ['chest', 'shR'], ['shL', 'shR'], ['neck', 'shL'], ['neck', 'shR'], ['neck', 'chest'], ['pelvis', 'chest'], ['neck', 'head']]) r(a, c, 1);
  r('pelvis', 'neck', .86, 1.03); for (const s of 'LR') { const o = s === 'L' ? 'R' : 'L'; r('hip' + s, 'sh' + s, .80, 1.12); r('hip' + s, 'sh' + o, .84, 1.10); r('hip' + s, 'chest', .88, 1.10); r('head', 'sh' + s, .80, 1.22);
    r('sh' + s, 'el' + s, 1); r('el' + s, 'wr' + s, 1); r('hip' + s, 'kn' + s, 1); r('kn' + s, 'an' + s, 1); r('an' + s, 'to' + s, 1); const leg = L('hip' + s, 'kn' + s) + L('kn' + s, 'an' + s), arm = L('sh' + s, 'el' + s) + L('el' + s, 'wr' + s), foot = L('an' + s, 'to' + s), shin = L('kn' + s, 'an' + s);
    r('hip' + s, 'an' + s, .40, .995, leg); r('sh' + s, 'wr' + s, .36, .99, arm); r('kn' + s, 'to' + s, .86, 1.14, Math.hypot(shin, foot)); r('kn' + s, 'sh' + s, .42, 9, leg); r('wr' + s, 'head', .16, 99, 1); r('wr' + s, 'pelvis', .17, 99, 1); r('el' + s, 'pelvis', .20, 99, 1); }
  r('knL', 'knR', .13, 99, 1); r('anL', 'anR', .11, 99, 1); r('head', 'chest', .82, 1.1);
}
export class Ragdoll extends Points {
  constructor(P) { super(P, RAD, .75); for (const k of ['pelvis', 'chest', 'hipL', 'hipR']) this.w[J[k]] = .45; for (const k of ['wrL', 'wrR', 'anL', 'anR', 'toL', 'toR']) this.w[J[k]] = 1.7; bodyRods(this); }
  // knees fold back, elbows fold forward, thighs do not bend far behind
  hinges() {
    const p = this.p, at = k => J[k] * 3, sub = (a, b) => [p[a] - p[b], p[a + 1] - p[b + 1], p[a + 2] - p[b + 2]], X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], D = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], N = a => { const l = Math.hypot(...a); return l < 1e-6 ? null : [a[0] / l, a[1] / l, a[2] / l]; }, mv = (i, d, k) => { p[i] += d[0] * k; p[i + 1] += d[1] * k; p[i + 2] += d[2] * k; };
    const hx = sub(at('hipL'), at('hipR')), sx = sub(at('shL'), at('shR')), up = sub(at('neck'), at('pelvis')), fw = N(X(hx, up)); for (const s of 'LR') {
      const h = at('hip' + s), k = at('kn' + s), a = at('an' + s), th = sub(h, k), f = N(X(hx, th)); if (f) { const e = D(sub(a, k), f); if (e > .02) { mv(a, f, -(e - .02) * .5); mv(k, f, (e - .02) * .35); } } if (fw) { const e = D(sub(k, h), fw); if (e < -.18) mv(k, fw, (-.18 - e) * .5); }
      const q = at('sh' + s), l = at('el' + s), w = at('wr' + s), g = X(sx, sub(q, l)); if (Math.hypot(...g) > .04) { const n = N(g), e = D(sub(w, l), n); if (e < 0) { mv(w, n, -e * .5); mv(l, n, e * .35); } } }
  }
  step(dt, g) { this.begin(dt); for (let i = 0; i < 5; i++) { this.solveRods(); if (i < 3) this.hinges(); } this.touch(g, dt); this.solveRods(); this.end(dt); }
}

// ---------- the scooter as one stiff body
export const SHELL = [0, .03, .69, 0, .43, .92, 0, .03, -.575, 0, .43, -.80, .36, 1.06, .27, -.36, 1.06, .27, 0, 1.12, .52, .21, .30, .10, -.21, .30, .10, .17, .80, -.45, -.17, .80, -.45, .21, .92, -.93, -.21, .92, -.93, .21, 1.31, -.93, -.21, 1.31, -.93, .21, 1.31, -.55, -.21, 1.31, -.55, .20, .62, .42, -.20, .62, .42];
export class Hull extends Points {
  constructor(m) { // m(point) moves a scooter-local point into the world
    const w = []; for (let i = 0; i < SHELL.length; i += 3) w.push(...m(SHELL[i], SHELL[i + 1], SHELL[i + 2])); super(w, new Float64Array(SHELL.length / 3).fill(.03), .5); this.rest = Float64Array.from(SHELL); const c = [0, 0, 0]; this.m = this.rest.map(() => 1); this.mass = Float64Array.from({ length: this.n }, (_, k) => SHELL[k * 3 + 1] > .85 ? .35 : k < 4 ? 2.4 : 1.3); this.M = this.mass.reduce((a, b) => a + b); for (let i = 0; i < this.rest.length; i++) c[i % 3] += this.rest[i] * this.mass[i / 3 | 0] / this.M; for (let i = 0; i < this.rest.length; i++) this.rest[i] -= c[i % 3]; this.com = c; this.q = [0, 0, 0, 1]; this.c = [0, 0, 0]; this.fit(40);
  }
  fit(it = 3) { // best rigid fit to the points, then snap them onto it
    const { p, rest, q, c, mass } = this; c[0] = c[1] = c[2] = 0; for (let i = 0; i < p.length; i++) c[i % 3] += p[i] * mass[i / 3 | 0] / this.M; const A = [0, 0, 0, 0, 0, 0, 0, 0, 0]; for (let i = 0; i < p.length; i += 3) for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) A[b * 3 + a] += (p[i + a] - c[a]) * rest[i + b] * mass[i / 3];
    for (let k = 0; k < it; k++) { const R = qmat(q), w = [0, 0, 0]; const S = [0, 0, 0, 0, 0, 0, 0, 0, 0]; for (let b = 0; b < 3; b++) { const r = [R[b], R[3 + b], R[6 + b]], a = [A[b * 3], A[b * 3 + 1], A[b * 3 + 2]]; w[0] += r[1] * a[2] - r[2] * a[1]; w[1] += r[2] * a[0] - r[0] * a[2]; w[2] += r[0] * a[1] - r[1] * a[0]; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) S[i * 3 + j] += (r[i] * a[j] + r[j] * a[i]) / 2; } solve3(S, w); const l = Math.hypot(...w); if (l < 1e-9) break; const h = Math.sin(l / 2) / l; qmulTo(q, [w[0] * h, w[1] * h, w[2] * h, Math.cos(l / 2)]); }
    const R = qmat(q); for (let i = 0; i < p.length; i += 3) for (let a = 0; a < 3; a++) p[i + a] = c[a] + R[a * 3] * rest[i] + R[a * 3 + 1] * rest[i + 1] + R[a * 3 + 2] * rest[i + 2];
  }
  origin() { const R = qmat(this.q), k = this.com; return [0, 1, 2].map(a => this.c[a] - R[a * 3] * k[0] - R[a * 3 + 1] * k[1] - R[a * 3 + 2] * k[2]); }
  step(dt, g) { this.begin(dt); for (let i = 0; i < 2; i++) { this.touch(g, dt); this.fit(2); } this.end(dt); }
  shift(dz) { super.shift(dz); this.c[2] += dz; }
}
// turn needed to line the body up: (trace(S) I - S) w = torque
function solve3(S, w) { const t = S[0] + S[4] + S[8] + 1e-9, a = t - S[0], b = -S[1], c = -S[2], d = t - S[4], e = -S[5], f = t - S[8], A = d * f - e * e, B = c * e - b * f, C = b * e - c * d, k = 1 / (a * A + b * B + c * C || 1e-9), [x, y, z] = w; w[0] = (A * x + B * y + C * z) * k; w[1] = (B * x + (a * f - c * c) * y + (b * c - a * e) * z) * k; w[2] = (C * x + (b * c - a * e) * y + (a * d - b * b) * z) * k; const l = Math.hypot(...w); if (l > .6) for (let i = 0; i < 3; i++) w[i] *= .6 / l; }
export function qmat([x, y, z, w]) { return [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]; }
function qmulTo(q, a) { const [x, y, z, w] = q, [b, c, d, e] = a; q[0] = e * x + b * w + c * z - d * y; q[1] = e * y - b * z + c * w + d * x; q[2] = e * z + b * y - c * x + d * w; q[3] = e * w - b * x - c * y - d * z; const l = Math.hypot(...q); for (let i = 0; i < 4; i++) q[i] /= l; }

// ---------- riding
export const grip = (wet, snow) => (.95 - .27 * wet) * (1 - .64 * snow);
const PROBES = [[0, .32, .72, .22], [0, .32, -.60, .22], [.30, 1.0, .30, .07], [-.30, 1.0, .30, .07], [0, 1.0, -.74, .22], [0, .5, .1, .2]];
export class Bike {
  constructor(x = 1.6, z = 0, yaw = 0) { Object.assign(this, { x, z, y: 0, vy: 0, yaw, v: 0, lean: 0, leanV: 0, steer: 0, pitch: 0, slip: 0, use: 0, acc: 0, spin: 0, yawRate: 0 }); }
  get fx() { return Math.sin(this.yaw); } get fz() { return Math.cos(this.yaw); }
  // local point -> world, with lean and pitch
  at(px, py, pz) { const cl = Math.cos(this.lean), sl = Math.sin(this.lean), cp = Math.cos(this.pitch), sp = Math.sin(this.pitch), x = px * cl + py * sl, y = -px * sl + py * cl, y2 = y * cp + pz * sp, z2 = -y * sp + pz * cp; return [this.x + x * this.fz + z2 * this.fx, this.y + y2, this.z - x * this.fx + z2 * this.fz]; }
  // returns null, or what caused the crash
  step(dt, inp, g, mu) {
    const s = clamp(inp.steer, -1, 1), v0 = this.v, av = Math.abs(this.v), lim = mu * G; let a = 0;
    if (inp.gas > 0 && this.v > -.1) a += inp.gas * Math.min(6.4, 142 / Math.max(av, 1)) * clamp((37 - this.v) / 3, 0, 1); if (inp.gas > 0 && this.v <= -.1) a += 4;
    if (inp.brake > 0) { if (this.v > .25) a -= inp.brake * Math.min(8.6, lim * .88); else a -= inp.brake * clamp((this.v + 1.5) * 3, 0, 1.6); } a = clamp(a, -lim * .9, lim * .8);
    const drag = .0026 * av * av + (av > .05 ? .16 + (inp.gas ? 0 : .45) : 0); this.v += (a - Math.sign(this.v) * drag) * dt; if (!inp.gas && !inp.brake && Math.abs(this.v) < .06) this.v = 0; this.acc += ((this.v - v0) / dt - this.acc) * Math.min(1, dt * 12);
    // above walking pace the scooter turns by leaning; below it, by turning the handlebar
    const fast = smooth(1.8, 4.6, av), most = Math.min(.74, Math.atan(mu * .92)), want = s * lerp(.05, most, fast); this.leanV += ((want - this.lean) * 92 - this.leanV * 16.5) * dt; this.lean += this.leanV * dt;
    const bar = s * .62, slow = this.v * Math.tan(bar) / 1.265, lean = G * Math.tan(this.lean) / Math.max(av, 1.8); this.yawRate = lerp(slow, lean, fast); this.yaw += this.yawRate * dt; this.steer += (lerp(bar, clamp(Math.atan(1.265 * this.yawRate / Math.max(av, 2)), -.5, .5), fast) - this.steer) * Math.min(1, dt * 16);
    // the tyres share their grip between turning and braking; ask for too much and they let go
    this.use = Math.hypot(a, this.yawRate * this.v * fast) / lim; this.slip = clamp(this.slip + (this.use > 1 ? (this.use - 1) * 6.5 : -1.6) * dt, 0, 1.01); if (this.slip >= 1 && av > 3) return { why: 'slide', v: av, side: Math.sign(this.lean) || 1 };
    this.x += this.fx * this.v * dt; this.z += this.fz * this.v * dt; this.spin += this.v * dt / .232;
    // kerbs and suspension
    const hf = g.height(this.x + this.fx * .69, this.z + this.fz * .69), hr = g.height(this.x - this.fx * .575, this.z - this.fz * .575), h = (hf + hr) / 2; if (this.hf !== undefined && hf > this.hf + .05) { this.v *= 1 - .22 * Math.abs(this.fx); this.bump = av * .05; } this.hf = hf; this.vy += ((h - this.y) * 420 - this.vy * 30) * dt; this.y += this.vy * dt; this.pitch += (Math.atan((hf - hr) / 1.265) + clamp(this.acc, -7, 4) * .007 - this.pitch) * Math.min(1, dt * 14);
    // walls, poles and other vehicles
    for (const [px, py, pz, r] of PROBES) { const w = this.at(px, py, pz), q = g.hit(w[0], w[1], w[2], r); if (!q) continue; const nl = Math.hypot(q.nx, q.nz); if (nl < .3) continue; const nx = q.nx / nl, nz = q.nz / nl; this.x += nx * q.d; this.z += nz * q.d; const rvx = this.fx * this.v - q.vx, rvz = this.fz * this.v - q.vz, vn = -(rvx * nx + rvz * nz); if (vn <= 0) continue; if (vn > 6) return { why: 'hit', v: vn, nx, nz, vx: q.vx, vz: q.vz, b: q.b };
      const kx = this.fx * this.v + nx * vn * 1.05, kz = this.fz * this.v + nz * vn * 1.05, nv = kx * this.fx + kz * this.fz; if (vn > .8) this.knock = Math.max(this.knock || 0, vn); this.yaw += clamp(kx * this.fz - kz * this.fx, -3, 3) / Math.max(av, 2) * .5; this.v = Math.abs(nv) < .1 ? 0 : nv; }
    return null;
  }
}
const lerp = (a, b, t) => a + (b - a) * t;
// throw the rider off and let the scooter go. P: the 18 joints in the world at this moment
export function fall(bike, why, P, rnd = Math.random) {
  const vx = bike.fx * bike.v, vz = bike.fz * bike.v, rider = new Ragdoll(P), hull = new Hull((x, y, z) => bike.at(x, y, z)), side = why.side || Math.sign(bike.lean) || (rnd() < .5 ? -1 : 1), lx = bike.fz, lz = -bike.fx; const hard = why.why === 'hit' ? clamp(why.v / 14, .2, 1) : 0;
  for (let k = 0; k < rider.n; k++) { const i = k * 3, h = P[i + 1] - bike.y - .9; rider.v[i] = vx + lx * side * (why.why === 'slide' ? .9 + h * 2.2 : .3) + (rnd() - .5) * .5; rider.v[i + 1] = hard * 2.1 + (rnd() - .5) * .4; rider.v[i + 2] = vz + lz * side * (why.why === 'slide' ? .9 + h * 2.2 : .3) + (rnd() - .5) * .5; if (why.why === 'hit' && !(k >= 12)) { rider.v[i] += bike.fx * h * 3 * hard; rider.v[i + 2] += bike.fz * h * 3 * hard; } if (why.b && (why.vx || why.vz)) { rider.v[i] += why.vx * .35; rider.v[i + 2] += why.vz * .35; } }
  for (let k = 0; k < hull.n; k++) { const i = k * 3, h = hull.p[i + 1] - bike.y; let ax = vx, az = vz; if (why.why === 'hit') { ax += why.nx * why.v * 1.18; az += why.nz * why.v * 1.18; } const roll = why.why === 'slide' ? 2.6 : 1.5; hull.v[i] = ax + lx * side * h * roll; hull.v[i + 1] = hard * .7; hull.v[i + 2] = az + lz * side * h * roll; }
  return { rider, hull };
}

// ---------- traffic: follows the lanes, stops at red lights, brakes for whatever is in front
export class Traffic {
  constructor(g, n = 60, far = 200, rnd = Math.random) { this.g = g; this.city = g.city; this.far = far; this.rnd = rnd; this.list = []; this.time = 0; this.bag = Object.entries(this.city.mix).flatMap(([k, c]) => Array(c).fill(k)); this.want = n; }
  // drop a vehicle on a random lane, not too close to the player and not on top of another
  spawn(b, px, pz, lo, hi) {
    const o = [0, 0], q = [0, 0]; for (let k = 0; k < 14; k++) { const L = this.local, p = L[Math.floor(this.rnd() * L.length)]; if (!p) return false; const at = this.rnd() * p.l; along(p, at, o); const d = Math.hypot(o[0] - px, o[1] - pz); if (d < lo || d > hi) continue; const [hx, hz, h] = SIZE[b.kind]; if (hz > 3 && p.R.w < 6) continue; if (at < hz || at > p.l - hz) continue; if (this.list.some(c => c !== b && c.p && Math.abs(c.x - o[0]) < 16 && Math.hypot(c.x - o[0], c.z - o[1]) < c.hz + hz + 5)) continue;
      const small = b.kind === 'moto'; Object.assign(b, { p, at, hx, hz, h, y0: 0, x: o[0], z: o[1], off: small ? (this.rnd() - .5) * 1.7 : (this.rnd() - .5) * .3, k: (small ? 1.12 : hz > 3 ? .8 : 1) * (.85 + this.rnd() * .3), stuck: 0, spin: 0, vx: 0, vz: 0, nx: null, go: 0 }); b.v = p.v * b.k * .8; for (const c of this.list) if (c !== b && c.p === p) { const q = c.at - at - c.hz - hz; if (q > 0) b.v = Math.min(b.v, Math.sqrt(Math.max(0, 9 * (q - 1.4))) + c.v); else if (q > -20 && c.at < at) c.v = Math.min(c.v, Math.sqrt(Math.max(0, 9 * (at - c.at - c.hz - hz - 1.4))) + b.v); } this.turn(b); this.place(b, 0); return true; } return false;
  }
  turn(b) { const N = b.p.next; b.nx = N.length ? N[Math.floor(this.rnd() * N.length)] : null; }
  place(b, dt) { const a = [0, 0], c = [0, 0], k = Math.min(b.hz * .6, 2.6), ahead = b.at + k, behind = b.at - k; if (ahead > b.p.l && b.nx) along(b.nx, ahead - b.p.l, a); else along(b.p, ahead, a); if (behind < 0 && b.pv) along(b.pv, b.pv.l + behind, c); else along(b.p, Math.max(0, behind), c); const ex = a[0] - c[0], ez = a[1] - c[1]; if (Math.hypot(ex, ez) > .2) b.r = Math.atan2(ex, ez); b.c = Math.cos(b.r); b.s = Math.sin(b.r); b.x = (a[0] + c[0]) / 2 + b.c * b.off; b.z = (a[1] + c[1]) / 2 - b.s * b.off; b.vx = b.s * b.v; b.vz = b.c * b.v; b.spin += b.v * dt / .2; }
  step(dt, px, pz, blocks = []) { // blocks: [x, z, size, vx, vz] of people and scooters
    this.time += dt; if (!this.local || (this.next -= dt) < 0) { this.next = .7; const o = [0, 0]; this.local = []; for (const p of this.city.lanes) { let d = 1e9; for (let s = 0; s <= p.l; s += Math.max(12, p.l / 8)) { along(p, s, o); d = Math.min(d, Math.hypot(o[0] - px, o[1] - pz)); } if (d < this.far) for (let k = Math.max(1, Math.round(Math.min(p.l, this.far) / 25 * (p.R.w > 6 ? 1.6 : .8))); k > 0; k--) this.local.push(p); } }
    while (this.list.length < this.want) { const b = { kind: this.bag[Math.floor(this.rnd() * this.bag.length)], tint: Math.floor(this.rnd() * 999) }; if (!this.spawn(b, px, pz, 15, this.far)) break; this.list.push(b); } if (this.list.length > this.want) this.list.length = this.want;
    const L = this.list; for (const b of L) { let gap = 99, lim = 99; const fx = b.s, fz = b.c, left = b.p.l - b.at; const see = (q, v) => { gap = Math.min(gap, q); v = Math.max(0, v); lim = Math.min(lim, q < 1.4 ? v * .8 : Math.sqrt(8 * Math.max(0, q - 1.4 - b.v * .12) + v * v)); };
      for (const [x, z, r, vx, vz] of blocks) { const dx = x - b.x, dz = z - b.z; if (Math.abs(dx) > 45 || Math.abs(dz) > 45) continue; const f = dx * fx + dz * fz, l = dx * fz - dz * fx; if (f > 0 && Math.abs(l) < b.hx + .3 + r) see(f - b.hz - r, vx * fx + vz * fz); }
      for (const o of L) { if (o === b) continue; const dx = o.x - b.x, dz = o.z - b.z; if (Math.abs(dx) > 42 || Math.abs(dz) > 42) continue; if (o.p === b.p) { if (o.at > b.at && Math.abs(o.off - b.off) < o.hx + b.hx + .15) see(o.at - b.at - o.hz - b.hz, o.v); continue; } if (o.p === b.nx) { see(left + o.at - o.hz - b.hz, o.v); continue; } if (b.p.turn && o.p.turn && o.nx === b.nx) { const q = left - (o.p.l - o.at); if (q > 0 || (q === 0 && o.off > b.off)) see(q - o.hz - b.hz, o.v); continue; } if (b.go > 0) continue; const f = dx * fx + dz * fz; if (f < 0 || f > 24) continue; const l = Math.abs(dx * fz - dz * fx), cr = Math.abs(o.s * fz - o.c * fx), co = Math.abs(o.s * fx + o.c * fz); if (l < b.hx + cr * o.hz + co * o.hx + .15 && (b.p.turn || cr > .35 || left < 12)) { const q = f - b.hz - co * o.hz - cr * o.hx; if (q < 9 && !(o.p.turn && b.p.turn && o.at > b.at && q < -1)) see(q, 0); } }
      let tgt = b.p.v * b.k; if (b.nx) { const c = b.nx.v; if (c < tgt) tgt = Math.min(tgt, Math.sqrt(c * c + 6 * Math.max(0, left - 1))); const n = b.p.to; if (n?.lights && signal(n, b.p.phase, this.time) !== 2) { const q = left - b.hz - .6; if (q > -1 && q > b.v * b.v / 15 - 1) see(q + 1.4, 0); } } else tgt = Math.min(tgt, Math.sqrt(8 * Math.max(0, left - 2)));
      tgt = Math.min(tgt, lim); b.stuck = tgt < .6 && gap < 8 ? b.stuck + dt : 0; b.go -= dt; if (b.stuck > 7) { b.go = 3; b.stuck = 0; } b.v += clamp(tgt - b.v, -8 * dt, 3 * dt); if (b.v < .03) b.v = 0; b.at += b.v * dt; if (b.at > b.p.l && b.nx) { b.at -= b.p.l; b.pv = b.p; b.p = b.nx; this.turn(b); }
      this.place(b, dt); if (Math.hypot(b.x - px, b.z - pz) > this.far + 25) { b.pv = null; this.spawn(b, px, pz, this.far * .6, this.far + 15); } }
    this.g.movers = L.filter(b => Math.abs(b.x - px) < 34 && Math.abs(b.z - pz) < 34);
  }
}
