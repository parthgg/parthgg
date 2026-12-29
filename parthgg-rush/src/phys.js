/* ================= track centre line ================= */
const LAPS = 3; let WID = 11, N = 1200; // half width of the road, laps per race, samples along the track
let BOX = {}, LEN = 1, DS = 1, F, pads = [], ramps = []; const RL = 10, RH = 2.3, RW = 5; // ramp length, height, half width
let GR = 60; // tyre grip on this map's surface
function setTrack(pts) { GR = 60 * (TH.grip || 1);
  const curve = new T.CatmullRomCurve3(pts.map(p => V(...p)), true, 'centripetal'); curve.arcLengthDivisions = 2400; LEN = curve.getLength(); WID = TH.wid || 11; N = TH.big ? Math.round(LEN) : 1200; DS = LEN / N; { const x = pts.map(p => p[0]), z = pts.map(p => p[2]); BOX = TH.big ? { x0: Math.min(...x) - 230, x1: Math.max(...x) + 230, z0: Math.min(...z) - 230, z1: Math.max(...z) + 230 } : { x0: -260, x1: 480, z0: -460, z1: 480 }; BOX.cx = TH.big ? (BOX.x0 + BOX.x1) / 2 : 100; BOX.cz = TH.big ? (BOX.z0 + BOX.z1) / 2 : 0; BOX.r = TH.big ? Math.max(BOX.x1 - BOX.x0, BOX.z1 - BOX.z0) / 2 - 370 : 0; BOX.k = TH.big ? LEN / 1200 : 1; }
  F = { p: [], t: [], r: [], u: [], k: [], hx: [], hz: [], tx: [], tz: [], bank: [] };
  for (let i = 0; i < N; i++) F.p.push(curve.getPointAt(i / N));
  for (let i = 0; i < N; i++) F.t.push(F.p[(i + 1) % N].clone().sub(F.p[mod(i - 1, N)]).normalize());
  const raw = [], flat = [];
  for (let i = 0; i < N; i++) { const r = V().crossVectors(F.t[i], V(0, 1, 0)).normalize(); flat.push(r); raw.push(F.t[(i + 2) % N].clone().sub(F.t[mod(i - 2, N)]).dot(r) / (4 * DS)); F.hx.push(r.x); F.hz.push(r.z); const q = Math.hypot(F.t[i].x, F.t[i].z); F.tx.push(F.t[i].x / q); F.tz.push(F.t[i].z / q); }
  for (let i = 0; i < N; i++) { let s = 0; for (let j = -10; j <= 10; j++) s += raw[mod(i + j, N)]; F.k.push(s / 21); }
  for (let i = 0; i < N; i++) { const b = clamp(F.k[i] * 5, -.13, .13); F.bank.push(-Math.tan(b)); const r = flat[i].clone().applyAxisAngle(F.t[i], b); F.r.push(r); F.u.push(V().crossVectors(r, F.t[i]).normalize()); }
  pads = (TH.big ? [.035, .08, .16, .245, .33, .41, .59, .68, .76, .85, .95] : [.08, .2, .37, .6, .69, .87]).map((f, i) => ({ s: straight(f), d: [0, -5, 5, 0, -5, 5][i % 6] })); ramps = (TH.big ? [.06, .205, .37, .635, .8, .92] : [.13, .42, .9]).map(f => ({ s: straight(f, 70), d: 0 }));
}
const fr = { p: V(), t: V(), r: V(), u: V(), k: 0 };
function at(s, o = fr) { const x = mod(s, LEN) / DS, i = Math.floor(x) % N, j = (i + 1) % N, f = x - Math.floor(x); for (const q of ['p', 't', 'r', 'u']) o[q].lerpVectors(F[q][i], F[q][j], f); o.t.normalize(); o.r.normalize(); o.u.normalize(); o.k = lerp(F.k[i], F.k[j], f); return o; }
const idx = s => Math.floor(mod(s, LEN) / DS) % N, kap = s => F.k[idx(s)];
const pos = (s, d, h = 0, out = V()) => { const f = at(s); return out.copy(f.p).addScaledVector(f.r, d).addScaledVector(f.u, h); };
const mtx = (s, d, h = 0, yaw = 0, sc = 1) => { const f = at(s), m = new T.Matrix4().makeBasis(f.r, f.u, f.t.clone().negate()); m.setPosition(pos(s, d, h)); return m.multiply(M(0, 0, 0, 0, yaw, 0, sc)); };
const sd = (a, b) => mod(a - b + LEN / 2, LEN) - LEN / 2; // signed distance round the loop
function straight(frac, span = 45) { let b = 0, bs = 1e9; for (let o = -40; o <= 40; o += 4) { let c = 0; for (let q = 0; q < span; q += 3) c += Math.abs(kap(frac * LEN + o + q)); c += Math.abs(o) * .002; if (c < bs) { bs = c; b = o; } } return mod(frac * LEN + b, LEN); }

/* road surface under any world point: returns distance along, distance across and height */
const G0 = { s: 0, d: 0, y: 0, i: 0 };
function ground(x, z, hint, o = G0) {
  let i = hint, b = 1e9, bi = hint;
  for (let j = -4; j <= 4; j++) { const q = mod(hint + j, N), p = F.p[q], e = (x - p.x) ** 2 + (z - p.z) ** 2; if (e < b) { b = e; bi = q; } }
  if (bi === mod(hint + 4, N) || bi === mod(hint - 4, N)) for (let j = -40; j <= 40; j++) { const q = mod(hint + j, N), p = F.p[q], e = (x - p.x) ** 2 + (z - p.z) ** 2; if (e < b) { b = e; bi = q; } }
  i = bi; const p = F.p[i], dx = x - p.x, dz = z - p.z, a = dx * F.tx[i] + dz * F.tz[i], d = dx * F.hx[i] + dz * F.hz[i];
  o.i = i; o.s = mod(i * DS + a, LEN); o.d = d; const j = a >= 0 ? (i + 1) % N : mod(i - 1, N), w = Math.min(1, Math.abs(a) / DS);
  o.y = lerp(p.y, F.p[j].y, w) + d * lerp(F.bank[i], F.bank[j], w);
  for (const q of ramps) { const e = sd(o.s, q.s); if (e > 0 && e < RL && Math.abs(d - q.d) < RW) o.y += e / RL * RH; }
  return o;
}

/* ================= vehicle physics (120 steps a second) =================
   Planar motion: engine force, tyre grip limited by load, drift, momentum.
   Vertical motion: four spring-damper wheels, so the body squats, leans, jumps and lands. */
const GRAV = 27, WB = 2.4, SPR = 70, DMP = 3.7, REST = GRAV / (4 * SPR);
const WH = [[-1.02, 1.2], [1.02, 1.2], [-1.05, -1.15], [1.05, -1.15]]; // right, forward
function spawn(k, s, d) { const f = at(s); k.s = mod(s, LEN); k.i = idx(s); k.dist = s; k.d = d; pos(s, d, 0, k.p); k.vx = k.vy = k.vz = 0; k.psi = Math.atan2(f.t.x, -f.t.z); k.r = k.pit = k.rol = k.pv = k.rv = 0; k.pt = -9; k.load = 1; k.air = 0; k.bt = k.hx = k.hz = k.hvx = k.hvz = 0; k.gp = [null, null, null, null]; keep(k); }
function keep(k) { const q = k.q0 || (k.q0 = {}); q.x = k.p.x; q.y = k.p.y; q.z = k.p.z; q.psi = k.psi; q.pit = k.pit; q.rol = k.rol; }
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const yawMax = v => Math.min(2.3, Math.max(0, v) * .46 / WB * 1.05, GR * .97 / Math.max(6, v));
function pursue(k, want, look) { // steering needed to reach a point further down the road
  const t = pos(k.dist + look, want, 0, tv), dx = t.x - k.p.x, dz = t.z - k.p.z, a = wrap(Math.atan2(dx, -dz) - k.psi), v = Math.hypot(k.vx, k.vz);
  return clamp(2 * Math.max(v, 5) * Math.sin(clamp(a, -1.4, 1.4)) / Math.hypot(dx, dz) / Math.max(.2, yawMax(v)) * 1.15, -1, 1);
}
const tv = V();
function drive(k, steer, top, power, dt) {
  const s = Math.sin(k.psi), c = Math.cos(k.psi), fx = s, fz = -c, rx = c, rz = s;
  let vf = k.vx * fx + k.vz * fz, vl = k.vx * rx + k.vz * rz; const v = Math.hypot(k.vx, k.vz), on = k.load > .08, ld = Math.min(1.25, k.load);
  let al = 0, af = 0;
  if (on && k.spin <= 0) {
    // engine: strong off the line, fades to nothing at top speed
    af = vf < top ? power * (1 - (Math.max(0, vf) / top) ** 3) + .6 : -Math.min(16, (vf - top) * 2.2);
    if (k.rev > 0) af = vf > -9 ? -30 : 0;
    const i = k.i, slope = (F.p[(i + 1) % N].y - F.p[mod(i - 1, N)].y) / (2 * DS); af -= GRAV * slope * .45 * Math.sign(fx * F.tx[i] + fz * F.tz[i]);
    if (k.drift) { // rear tyres slide: the body holds an angle to the direction of travel
      const vd = Math.atan2(k.vx, -k.vz), o = steer * k.drift, slip = k.drift * (.36 + .2 * o), e = wrap(vd + slip - k.psi); k.r += (clamp(e * 8, -4, 4) - k.r) * (1 - Math.exp(-dt * 16));
      const a = k.drift * GR * 1.1 * (k.gr || 1) * (.52 + .5 * o) * ld, ux = k.vx / (v || 1), uz = k.vz / (v || 1); k.vx += -uz * a * dt; k.vz += ux * a * dt; al = a; af = (v < top ? power * .8 * (1 - (v / top) ** 3) : -Math.min(14, (v - top) * 2)) - 1; k.vx += ux * af * dt; k.vz += uz * af * dt;
    } else {
      const tgt = steer * yawMax(vf) * (k.gr || 1); k.r += (tgt - k.r) * (1 - Math.exp(-dt * (k.bt > 0 ? 4 : 17))); // front tyres bite within about 60 ms
      const cap = GR * (k.gr || 1) * 1.12 * ld; al = clamp(-vl * (k.bt > 0 ? 4 : 17), -cap, cap); vf += af * dt; vl += al * dt; k.vx = fx * vf + rx * vl; k.vz = fz * vf + rz * vl;
    }
  } else if (k.spin > 0) { const q = Math.exp(-dt * (on ? 1.9 : .2)); k.vx *= q; k.vz *= q; k.r *= Math.exp(-dt * 2); }
  else k.r += (steer * .5 - k.r) * (1 - Math.exp(-dt * 3)); // little control in the air
  k.psi = wrap(k.psi + k.r * dt); k.p.x += k.vx * dt; k.p.z += k.vz * dt; k.v = k.vx * Math.sin(k.psi) - k.vz * Math.cos(k.psi);
  k.bt = Math.max(0, k.bt - dt); // tyres scrabbling after a knock
  // the driver's head and shoulders sway on a spring
  k.hvx += (-al * .055 - k.hx * 150 - k.hvx * 11) * dt; k.hvz += (-af * .06 - k.hz * 150 - k.hvz * 11) * dt; k.hx = clamp(k.hx + k.hvx * dt, -.32, .32); k.hz = clamp(k.hz + k.hvz * dt, -.32, .32);
  // suspension
  const s2 = Math.sin(k.psi), c2 = Math.cos(k.psi); let sum = 0, tp = 0, tr = 0, lift = -1e9, lv = 0;
  for (let w = 0; w < 4; w++) {
    const [a, b] = WH[w], g = ground(k.p.x + s2 * b + c2 * a, k.p.z - c2 * b + s2 * a, k.i).y, y = k.p.y + k.pit * b + k.rol * a, gv = k.gp[w] === null ? 0 : clamp((g - k.gp[w]) / dt, -30, 30); k.gp[w] = g;
    const x = g + REST - y; if (x > 0) { const f = Math.max(0, SPR * x + DMP * (gv - (k.vy + k.pv * b + k.rv * a))); sum += f; tp += f * b; tr += f * a; } if (g - y > lift) { lift = g - y; lv = gv; }
  }
  k.vy += (sum - GRAV) * dt; k.pv += (tp / 1.25 + af * .72 * (on ? 1 : 0) - k.pv * 2.2) * dt; k.rv += (tr / .95 + al * .46 * (on ? 1 : 0) - k.rv * 2.6) * dt;
  k.p.y += k.vy * dt; k.pit = clamp(k.pit + k.pv * dt, -.6, .6); k.rol = clamp(k.rol + k.rv * dt, -.4, .4);
  if (lift > .34) { k.p.y += lift - .34; if (k.vy < lv) k.vy = lv; }
  k.load = damp(k.load, sum / GRAV, 40, dt); const wasAir = k.air; k.air = sum > 0 ? 0 : k.air + dt; if (!sum) { k.pit = damp(k.pit, clamp(k.vy * .012, -.2, .2), 1.5, dt); k.rol = damp(k.rol, 0, 2, dt); }
  if (wasAir > .28 && !k.air) landed(k, wasAir);
  // where are we on the track, and did we touch the barrier?
  const g = ground(k.p.x, k.p.z, k.i), ds = sd(g.s, k.s); k.dist += ds; k.adv = ds; k.i = g.i; k.s = g.s; k.d = g.d; k.h = Math.max(0, k.p.y - g.y);
}
