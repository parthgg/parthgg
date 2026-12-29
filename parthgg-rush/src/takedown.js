
/* ================= takedowns and racer powers =================
   Hit a rival hard enough and they flip, crash and come back with a boost. Either driver's phone can call it, whichever sees the crash first; only the victim's phone wrecks the kart, so it counts once. */
const WRECK = 1.5, POWERS = {
  pip: { n: 'Rocket Ram', t: 3, about: 'Blast forward and wreck anyone you touch.' },
  bitsy: { n: 'Ghost', t: 4, about: 'Drive through karts. Nothing can hit you.' },
  dicey: { n: 'Lucky Roll', t: 0, about: 'Get a shield, a boost and a random item.' },
  hart: { n: 'Stampede', t: 0, about: 'A shockwave around you, plus a shield.' },
  joy: { n: 'Giant', t: 4.5, about: 'Grow huge, crush rivals, nothing hurts you.' },
  nova: { n: 'Star Storm', t: 0, about: 'Fire three bouncers at once.' } };
const active = (k, id) => k.pT > 0 && k.id === id, tough = k => active(k, 'bitsy') || active(k, 'joy'), noTouch = k => k.wreck || active(k, 'bitsy');
const charge = (k, v) => { if (k.net) return; const was = k.pw; k.pw = Math.min(1, k.pw + v); if (k.me && was < 1 && k.pw >= 1) { sfx.star(); say(POWERS[k.id].n + ' ready!'); } };
/* called for the first touch of two karts: nx,nz points from b to a, h is how fast they were closing, before = speeds from before the bump */
function ramCheck(a, b, nx, nz, h, before) {
  if (G.st !== 'race') return; const ia = -(before[0] * nx + before[1] * nz), ib = before[2] * nx + before[3] * nz, aFirst = ia >= ib, k = aFirst ? a : b, o = aFirst ? b : a; if (k.net && o.net || k.spin > 0 || o.fin || G.clock - (k.ramT ?? -9) < .5) return;
  const v = Math.hypot(k.vx, k.vz), power = active(k, 'pip') || active(k, 'joy'), side = Math.abs(nx * Math.sin(k.psi) - nz * Math.cos(k.psi)) < .6; let need = power ? .6 : side ? k.boost > 0 ? 3.2 : 5 : k.boost > 0 ? 4.5 : 8; if (!power && v < 22) return;
  if (o.pin !== undefined && G.t - o.pin < .25) need *= .7; if (!k.me && k.pid == null) { need *= 1.6;  if (o.pid != null || o.me) { if (G.clock - (o.downT ?? -9) < 10) return; } } // computer racers go easier on people
  need *= (1 - .05 * lvOf(k, 'str')) * (1 + .09 * lvOf(o, 'str')); if (h < need) return; k.ramT = G.clock; const [vx, vz] = aFirst ? before : [before[2], before[3]]; if (!k.net) { k.vx = vx * .97; k.vz = vz * .97; } const s = aFirst ? -1 : 1, i = (k.slot || 0) * 1000 + (NET.iid = (NET.iid + 1) % 1000);
  if (o.net) netEv({ e: 'strike', k: k.slot, q: o.slot, i, w: 1, x: r3(nx * s), z: r3(nz * s) }); else downed(o, i, k, nx * s, nz * s); }
/* the wreck is thrown aside, off the attacker's line */
function downed(o, i, own, dx, dz) { const ok = crashOut(o, dx, dz, own); netEv({ e: 'hit', k: o.slot, i, ok: ok ? 1 : 0, w: 1 }); if (ok) { o.foe = own; if (!own.net) reward(own, o); if (o.me) say(nameOf(own) + ' took you down!'); } }
function crashOut(k, dx, dz, own) { if (k.inv > 0 || k.wreck || tough(k)) return false; if (k.shield) { k.shield = 0; k.inv = 1; if (k.me) { sfx.shield(); say('Shield saved you'); } return false; }
  k.spin = WRECK; k.boost = k.trick = k.tr = 0; k.drift = k.dq = k.lvl = 0; k.downT = G.clock; { const w = own && k.d < own.d ? -1 : 1, q = Math.abs(k.d) > WID - 3.5 ? 2 : 8; k.vx = k.vx * .75 + dx * 9 + F.hx[k.i] * w * q; k.vz = k.vz * .75 + dz * 9 + F.hz[k.i] * w * q; } k.vy = 10.5; k.r = (dx * Math.cos(k.psi) + dz * Math.sin(k.psi) < 0 ? -1 : 1) * 2.5; k.coins = Math.max(0, k.coins - 3); wreckFx(k); return true; }
function wreckFx(k) { k.wreck = 1; if (G.t - (k.fxT ?? -9) < 1.2) return; k.fxT = G.t; k.roll = Math.random() < .5 ? -1 : 1; const p = V(k.p.x, k.p.y + .8, k.p.z); spark(p, ['#ffe27a', '#ff8a1a', '#ffffff'], 26, 9, 9, k); puff(p, ['#ff9a2a', '#ffd24a', '#5a5560', '#3a3840'], 12, { s: 1.3, life: .8, sp: 4, up: 3 }); const d = P ? Math.hypot(k.p.x - P.p.x, k.p.z - P.p.z) : 99; if (d < 70) sfx.crash(k.me ? 1 : 1 - d / 80); if (k.me) { G.shake = .8; navigator.vibrate?.([90, 40, 140]); } }
function revive(k) { const x = F.tx[k.i], z = F.tz[k.i], v = cls().v * .85; k.wreck = 0; k.spin = 0; k.inv = 2; k.r = 0; k.psi = Math.atan2(x, -z); k.vx = x * v; k.vz = z * v; k.vy = Math.min(0, k.vy); boost(k, 1.2); puff(k.p, ['#ffffff', '#bfe0ff'], 8, { s: .8, life: .5, sp: 3 }); if (k.me) say('Back in! Boost!'); }
function reward(k, o) { boost(k, 1.1); k.nitro = Math.min(1, k.nitro + .35); charge(k, .34); if (!k.me) return; G.td++; const two = G.clock - (G.tdT ?? -9) < 6; G.tdT = G.clock; G.chain = two ? G.chain + 1 : 1; const back = k.foe === o; if (back) { k.foe = null; charge(k, .2); } G.shake = Math.max(G.shake, .35); navigator.vibrate?.(60); say(two ? ['', '', 'Double', 'Triple'][Math.min(3, G.chain)] + ' takedown!' : back ? 'Revenge on ' + nameOf(o) + '!' : 'Takedown! ' + nameOf(o)); sfx.down(); goal('down'); }
function usePower(k) { if (k.pw < 1 || k.spin > 0 || k.fin || G.st !== 'race') return; const p = POWERS[k.id]; k.pw = 0; k.pT = p.t; if (k.me) { say(p.n + '!'); sfx.power(); navigator.vibrate?.(50); }
  if (k.id === 'pip') boost(k, 2, true); else if (k.id === 'dicey') { k.shield = 1; boost(k, 1.2, true); if (!k.item && !k.roul) give(k); } else if (k.id === 'hart') { k.shield = 1; pulse(k); } else if (k.id === 'joy') boost(k, 1, true); else if (k.id === 'nova') for (const e of [-3.2, 0, 3.2]) throwBall(k, clamp(k.d + e, 1.2 - WID, WID - 1.2)); }
function stepPower(k, dt) { // charges slowly by itself, faster by driving well
  k.m = RACERS[k.id].m * (active(k, 'joy') ? 3 : 1); if (k.net) return; if (!k.fin) charge(k, dt * (k.me ? .014 : .011));
  if (k.pT > 0) { k.pT -= dt; k.over = k.pT <= 0 ? (k.over || 0) : 0; if (k.pT <= 0 && k.id === 'bitsy' && karts.some(o => o !== k && Math.hypot(o.p.x - k.p.x, o.p.z - k.p.z) < 4.9) && (k.gx = (k.gx || 0) + dt) < 2.5) k.pT = dt; else if (k.pT <= 0) { k.pT = 0; k.gx = 0; } } // a ghost only turns solid again when it is clear of other karts
  if ((!k.me || G.auto) && k.pw >= 1 && Math.random() < dt * .7) { const near0 = karts.some(o => { const a = sd(o.dist, k.dist); return o !== k && a > (k.id === 'hart' ? -14 : 3) && a < (k.id === 'nova' ? 60 : 18); }); if (near0 || k.id === 'dicey' || k.id === 'bitsy') usePower(k); } }
const tumQ = new T.Quaternion(), tumV = V(); function tumble(k, g) { // two quick rolls through the air while wrecked
  const u = Math.min(1, (WRECK - k.spin) / .85), a = (k.roll || 1) * 4 * PI * (1 - (1 - u) ** 1.6); if (u >= 1) return; tumV.set(0, .8, 0).applyQuaternion(g.quaternion); g.position.add(tumV); g.quaternion.multiply(tumQ.setFromAxisAngle(v1.set(.25, 0, 1).normalize(), a)); g.position.sub(tumV.set(0, .8, 0).applyQuaternion(g.quaternion)); }
