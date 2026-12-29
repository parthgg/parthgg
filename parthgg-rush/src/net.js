
/* ================= multiplayer =================
   Phones connect directly to each other (WebRTC). The room's creator is the host: every guest talks to the host, who passes messages on.
   Each phone drives its own kart, so steering never waits for the network. The host also drives the computer racers.
   Messages from other phones are never trusted: everything is checked and limited before it is used. */
const PEER_JS = 'https://cdn.jsdelivr.net/npm/peerjs@1.5.5/dist/peerjs.min.js', PEER_SRI = 'sha384-x0YgkOr/3UOZP2CRDxGW9e0Q+2Qjyr3uJrm4xU32Y7ZCNAo7Cc7bjhrZMi/dwczu', PRE = 'parthgg-rush-v1-', NVER = 3, MAXP = 6;
const NET = { on: false, host: false, racing: false, code: '', me: 0, peer: null, up: null, guests: new Map(), list: [], grid: null, n: 0, wait: new Set(), rdy: false, lq: -1, seq: 0, acc: 0, rtt: .08, iid: 0, sAt: 0, seen: 0, nextPid: 1 };
const cleanName = s => String(s ?? '').replace(/[^\p{L}\p{N} _.\-!]/gu, '').trim().slice(0, 12) || 'Player', nums = (a, n) => Array.isArray(a) && a.length === n && a.every(Number.isFinite), pnow = () => performance.now() / 1000;
const nameOf = k => NET.list.find(p => p.p === k.pid)?.n || RACERS[k.id].name;

/* ---- sending ---- */
function put1(c, m) { const f = () => { try { if (c?.open) c.send(m); } catch {} }; window.__lag && LOCAL ? setTimeout(f, window.__lag * (.7 + Math.random() * .6)) : f(); }
const toAll = (m, not) => { for (const g of NET.guests.values()) if (g.pid !== not && g.in) put1(g.c, m); }, LOCAL = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
const out = (m, not) => { if (NET.host) toAll(m, not); else put1(NET.up, m); };
const netEv = m => { if (NET.on && NET.racing) out({ t: 'e', n: NET.n, ...m }); };
const PK = 21, r3 = v => Math.round(v * 1000) / 1000;
const pack = k => [k.p.x, k.p.y, k.p.z, k.vx, k.vy, k.vz, k.psi, k.r, k.pit, k.rol, k.dist, Math.max(0, k.spin), k.boost, k.inv, (k.shield ? 1 : 0) + (k.wreck ? 2 : 0) + (k.pT > 0 ? 4 : 0), k.drift, k.lvl, k.coins, k.fin, k.stv, k.air ? 1 : 0].map(r3);
const packed = k => k.net && k.sn ? [k.slot, 0, k.sn.c, ...k.sn.a] : [k.slot, k.away ? 1 : 0, r3(G.clock), ...pack(k)];
function netStep(dt) { // twenty times a second while racing
  if (!NET.on || !NET.racing || (NET.acc += dt) < .05) return; NET.acc %= .05;
  if (NET.host) { const m = { t: 's', n: NET.n, c: r3(G.clock), k: karts.map(packed) }; for (const g of NET.guests.values()) if (g.in && !((g.c.dataChannel?.bufferedAmount || 0) > 24000)) put1(g.c, m); }
  else if (!P.adopt && !((NET.up?.dataChannel?.bufferedAmount || 0) > 12000)) put1(NET.up, { t: 's', n: NET.n, k: [P.slot, 0, r3(G.clock), ...pack(P)] });
}

/* ---- karts driven on another phone ---- */
const g1 = { s: 0, d: 0, y: 0, i: 0 };
function takeSnap(k, q) { // q: [slot, flag, clock, ...state]
  const c = q[2], a = q.slice(3); if (k.sn && c <= k.sn.c) return; a[3] = clamp(a[3], -90, 90); a[5] = clamp(a[5], -90, 90); a[4] = clamp(a[4], -40, 40); a[7] = clamp(a[7], -12, 12);
  if (Math.abs(a[0]) > 2000 || Math.abs(a[2]) > 2000 || Math.abs(a[1]) > 500 || Math.abs(a[10]) > LEN * (LAPS + 6)) return; const g = ground(a[0], a[2], idx(a[10]), g1); k.sn = { c, a, off: clamp(a[1] - g.y, -.5, 30) };
  k.spin = Math.min(WRECK, a[11]); { const q = Math.round(a[14]) || 0; if (q & 2) { if (!k.wreck) wreckFx(k); } else k.wreck = 0; k.pT = q & 4 ? .5 : 0; a[14] = q & 1; k.sn.w = q & 2; } k.boost = clamp(a[12], 0, 5); k.inv = clamp(a[13], 0, 2); k.shield = a[14] ? 1 : 0; k.drift = Math.sign(a[15]); k.lvl = clamp(Math.round(a[16]), 0, 3); k.coins = clamp(Math.round(a[17]), 0, 999); if (a[18] > 0 && !k.fin && a[10] > LEN * LAPS - 40) k.fin = a[18]; }
function stepNet(k, dt) {
  const S = k.sn; k.inv = Math.max(0, k.inv - dt); k.boost = Math.max(0, k.boost - dt); if (k.spin > 0) k.spin = Math.max(0, k.spin - dt); stepPower(k, dt);
  if (!S) { drive(k, 0, .01, 0, dt); return; }
  // where that kart should be right now, judging by its last message
  let a = S.a, age = clamp(G.clock - S.c, 0, .4); if (S.w && age > a[11]) { const i = idx(a[10]), x = F.tx[i], z = F.tz[i], v = cls().v * .85, t = a[11]; a = S.b ||= Object.assign([...a], { 0: a[0] + a[3] * t, 2: a[2] + a[5] * t, 3: x * v, 5: z * v, 6: Math.atan2(x, -z), 7: 0, 11: 0 }); age -= t; k.wreck = 0; } // it is back in the race by now: revive() on its own phone does the same
  const old = G.clock - S.c > .8, q = a[11] > 0 ? 0 : a[7] * age * .5, c = Math.cos(q), s = Math.sin(q), vx = old ? 0 : a[3] * c - a[5] * s, vz = old ? 0 : a[3] * s + a[5] * c, tx = a[0] + vx * age, tz = a[2] + vz * age, ex = tx - k.p.x, ez = tz - k.p.z;
  const s0 = k.s; if (ex * ex + ez * ez > 576) { k.p.x = tx; k.p.z = tz; k.vx = vx; k.vz = vz; k.psi = a[6]; k.i = idx(a[10]); k.s = mod(a[10], LEN); } else { const f = 1 - Math.exp(-dt * 9), h = 1 - Math.exp(-dt * 10); k.vx += (vx - k.vx) * h; k.vz += (vz - k.vz) * h; k.p.x += k.vx * dt + ex * f; k.p.z += k.vz * dt + ez * f; }
  k.r = a[7]; k.psi = wrap(k.psi + (old ? 0 : a[7] * dt) + wrap(a[6] + a[7] * age - k.psi) * (1 - Math.exp(-dt * 12)));
  const g = ground(k.p.x, k.p.z, k.i, g1), up = a[20] ? Math.max(0, S.off + a[4] * age - GRAV * .5 * age * age) : S.off; k.p.y = Math.max(g.y - .1, damp(k.p.y, g.y + up, a[20] ? 25 : 40, dt)); k.vy = a[4]; k.pit = damp(k.pit, a[8], 15, dt); k.rol = damp(k.rol, a[9], 15, dt); k.stv = damp(k.stv, a[19], 15, dt);
  k.i = g.i; k.s = g.s; k.d = g.d; k.adv = sd(g.s, s0); k.dist = a[10] + sd(g.s, mod(a[10], LEN)); k.h = Math.max(0, k.p.y - g.y); k.air = a[20] ? k.air + dt : 0; k.v = k.vx * Math.sin(k.psi) - k.vz * Math.cos(k.psi); k.wa -= Math.hypot(k.vx, k.vz) * dt / .58;
  const f = Math.sin(k.psi), e = Math.cos(k.psi), wy = k.p.y; for (let w = 0; w < 4; w++) { const [x, z] = WH[w]; k.gp[w] = a[20] ? g.y : wy + k.pit * z + k.rol * x; } k.maxLap = lapOf(k);
  for (const b of boxes) if (b.t <= 0 && Math.abs(sd(b.s, k.dist)) < 2.1 && Math.abs(b.d - k.d) < 2.1 && k.h < 2.4) b.t = 3; for (const o of coins) if (o.t <= 0 && Math.abs(sd(o.s, k.dist)) < 2.2 && Math.abs(o.d - k.d) < 2 && Math.abs(o.h - 1 - k.h) < 2.2) o.t = 6;
}
const lead = () => { if (!NET.on || !NET.racing) return P.dist; let s = 0, n = 0; for (const k of karts) if (k.pid != null) { s += k.dist; n++; } return n ? s / n : P.dist; }; // computer racers pace themselves on the average player

/* name tag floating over each friend */
function tagKart(k) { const g = k.car.g, o = g.getObjectByName('tag'); if (o) { g.remove(o); o.material.map.dispose(); o.material.dispose(); } if (!NET.on || k.pid == null || k.me) return; const t = tex(256, 64, c => { c.font = '900 34px Unbounded, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; const s = nameOf(k), w = Math.min(236, c.measureText(s).width + 34); c.fillStyle = 'rgba(24,30,110,.85)'; c.beginPath(); c.roundRect(128 - w / 2, 6, w, 52, 26); c.fill(); c.fillStyle = '#fff'; c.fillText(s, 128, 34, 210); }), m = new T.Sprite(new T.SpriteMaterial({ map: t, transparent: true, depthWrite: false, fog: false })); m.name = 'tag'; m.scale.set(3.4, .85, 1); m.position.set(0, 3.5, 0); g.add(m); }

/* ---- events: items thrown, hits ---- */
function netEvent(m, from) { // from: player number of the sender, null when it came from the host
  if (m.n !== NET.n || !NET.racing || G.st === 'menu') return false; const k = Number.isInteger(m.k) && karts[m.k]; if (!k || k === P || (from != null && k.pid !== from) || !Number.isFinite(m.i)) return false;
  if (m.e === 'use') { if (![m.s, m.d, m.v, m.c].every(Number.isFinite) || shots.length + traps.length > 40 || !['ball', 'trap', 'pulse'].includes(m.it)) return false; if (m.it === 'pulse') { ring(k); return true; } const d = clamp(m.d, -WID, WID), s = mod(m.s, LEN * 99); if (m.it === 'ball') { const v = clamp(m.v, 30, 130); addShot(k, s + v * clamp(G.clock - m.c, 0, .4), d, v, m.i); } else addTrap(k, s, d, m.i); return true; }
  if (m.e === 'strike') { const q = Number.isInteger(m.q) && karts[m.q]; if (!q || q === k) return false; for (const o of shots) if (o.i === m.i) o.t = 0; if (!q.net) { if (m.w) { const x = +m.x, z = +m.z, l = Math.hypot(x, z); if (!(l > .1 && l < 2) || Math.hypot(q.p.x - k.p.x, q.p.z - k.p.z) > 16) return true; downed(q, m.i, k, x / l, z / l); } else struck(q, m.i, k); } return true; } // the thrower's phone decides that a ball hit; the phone driving the target spins it
  if (m.e === 'hit') { for (const o of shots) if (o.i === m.i) o.t = 0; for (const o of traps) if (o.i === m.i) o.t = 0; if (m.ok && m.w) { k.spin = WRECK; k.boost = 0; wreckFx(k); const own = karts[Math.floor(m.i / 1000)]; if (own && !own.net) reward(own, k); return true; } if (m.ok) { k.spin = 1.1; k.boost = 0; spark(k.p, [C.yel, '#ffcf6a'], 16, 7, 8); if (Math.floor(m.i / 1000) === P.slot) { goal('hits'); charge(P, .2); say('Got ' + nameOf(k) + '!'); } } return true; }
  return false;
}

/* ---- receiving ---- */
function fromGuest(g, m) {
  if (!m || typeof m !== 'object') return; g.seen = pnow();
  if (m.t === 'p') return put1(g.c, { t: 'o', x: m.x }); if (m.t === 'o') { if (Number.isFinite(m.x)) g.rtt = clamp(pnow() - m.x, 0, 2); return; }
  if (m.t === 'hi') { if (g.in) return; if (m.v !== NVER) return put1(g.c, { t: 'no', m: 'You and your friend have different versions. Both reload the page.' }); if ([...NET.guests.values()].filter(q => q.in).length >= MAXP - 1) return put1(g.c, { t: 'no', m: 'That room is full.' }); g.in = true; g.pid = NET.nextPid++; g.name = cleanName(m.name); if (g.name === 'Player') g.name = 'Player ' + (g.pid + 1); g.own = Array.isArray(m.own) ? m.own.filter(i => IDS.includes(i)) : []; const free = i => IDS.includes(i) && !taken(i); g.pick = free(m.pick) ? m.pick : g.own.find(free) || IDS.find(free); sfx.item(); return lobby(); }
  if (!g.in) return;
  if (m.t === 'pick') { if (IDS.includes(m.id) && !taken(m.id) && !NET.wait.size) { g.pick = m.id; lobby(); } return; }
  if (m.t === 'skin') { const s = cleanSkin(m.s); if (s + '' !== cleanSkin(g.skin) + '') { g.skin = s; lobby(); } return; }
  if (m.t === 'rdy') { g.rdy = !!m.r; return lobby(); }
  if (m.t === 'load') { if (m.n === NET.n && NET.wait.delete(g.pid) && !NET.wait.size) goAll(); return; }
  if (m.n !== NET.n || !NET.racing) return; const k = karts.find(q => q.pid === g.pid); if (!k || G.st === 'menu') return;
  if (m.t === 's') { g.sAt = pnow(); if (!k.away && nums(m.k, PK + 3)) { m.k[2] = Math.min(m.k[2], G.clock + .3); takeSnap(k, m.k); } }
  else if (m.t === 'back') { if (k.away) { k.away = false; k.net = true; k.sn = null; g.sAt = pnow(); } }
  else if (m.t === 'e' && !k.away && netEvent(m, g.pid)) toAll(m, g.pid);
}
function fromHost(m) {
  if (!m || typeof m !== 'object') return; NET.seen = pnow();
  if (m.t === 'p') return put1(NET.up, { t: 'o', x: m.x }); if (m.t === 'o') { if (Number.isFinite(m.x)) NET.rtt = lerp(NET.rtt, clamp(pnow() - m.x, 0, 2), .3); return; }
  if (m.t === 'no') return leave(String(m.m).slice(0, 90));
  if (m.t === 'lobby') { if (!(m.q > NET.lq) || !Array.isArray(m.l)) return; NET.lq = m.q; NET.me = m.you; NET.list = m.l.slice(0, MAXP).filter(p => IDS.includes(p.id) && Number.isFinite(p.p)).map(p => ({ p: p.p, n: cleanName(p.n), id: p.id, r: !!p.r, s: cleanSkin(p.s) })); NET.busy = !!m.racing; const me = NET.list.find(p => p.p === NET.me); if (me) { save.pick = me.id; const s = mySkin(me.id); if (s + '' !== me.s + '') put1(NET.up, { t: 'skin', s }); } useTrack(m.trk, m.cls); if (view === 'map') go2('hub'); NET.joined?.(); if (G.st === 'menu' && !NET.grid) { setup(); renderMenu(); } return; }
  if (m.t === 'start') { const g = m.g; if (!Array.isArray(g) || g.length !== 6 || new Set(g.map(q => q?.id)).size !== 6 || !g.every(q => IDS.includes(q.id)) || !g.some(q => q.p === NET.me)) return; NET.n = m.n; NET.grid = g.map(q => ({ id: q.id, p: Number.isFinite(q.p) ? q.p : null })); NET.racing = false; $('pauseBox').hidden = true; useTrack(m.trk, m.cls); show('menu'); renderMenu(); const n = NET.n; loadShow('Getting everyone ready…').then(() => { if (!NET.on || NET.n !== n) return; readyTrack(); setup(); put1(NET.up, { t: 'load', n }); }); return; }
  if (m.t === 'go') { if (m.n !== NET.n || !NET.grid) return; NET.racing = true; NET.sAt = pnow(); start(3.6 - clamp(NET.rtt / 2, 0, .5)); return; }
  if (m.t === 'end') { NET.grid = null; NET.racing = false; NET.busy = false; menu(); loadHide(); return; }
  if (m.n !== NET.n || !NET.racing || G.st === 'menu') return;
  if (m.t === 'e') return void netEvent(m, null);
  if (m.t === 's' && Number.isFinite(m.c) && Array.isArray(m.k)) { NET.sAt = pnow();
    if (G.st === 'count') { if (m.c > .3) G.cd = Math.min(G.cd, .001); return; } if (!m.c) return; const e = m.c + NET.rtt / 2 - G.clock; G.clock += Math.abs(e) > .4 ? e : e * .05; // one shared race clock
    P.adopt = false; for (const q of m.k.slice(0, 6)) { if (!nums(q, PK + 3)) continue; const k = Number.isInteger(q[0]) && karts[q[0]]; if (!k) continue; if (k !== P) takeSnap(k, q); else if (q[1] && !P.fin) { P.adopt = true; const a = q.slice(3); P.p.set(a[0], a[1], a[2]); P.vx = a[3]; P.vy = a[4]; P.vz = a[5]; P.psi = a[6]; P.r = 0; P.s = mod(a[10], LEN); P.i = idx(a[10]); P.dist = a[10]; P.gp = [null, null, null, null]; keep(P); put1(NET.up, { t: 'back', n: NET.n }); } } } // our phone was away and the host drove for us: carry on from there
}

/* ---- room ---- */
const taken = id => save.pick === id || [...NET.guests.values()].some(g => g.in && g.pick === id);
function lobby() { if (!NET.host) return; NET.list = [{ p: 0, n: cleanName(save.name), id: save.pick, r: true, s: mySkin(save.pick) }, ...[...NET.guests.values()].filter(g => g.in).map(g => ({ p: g.pid, n: g.name, id: g.pick, r: !!g.rdy, s: cleanSkin(g.skin) }))]; NET.seq++; for (const g of NET.guests.values()) if (g.in) put1(g.c, { t: 'lobby', q: NET.seq, you: g.pid, l: NET.list, trk: save.trk, cls: save.cls, racing: NET.racing }); if (G.st === 'menu') { if (!NET.grid) setup(); renderMenu(); } }
function useTrack(t, c) { if (Number.isInteger(t) && TRACKS[t]) save.trk = t; if (Number.isInteger(c) && CLS[c]) save.cls = c; }
function readyTrack() { if (TH !== TRACKS[save.trk]) loadTrack(save.trk); }
const mix = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
function hostStart() { if (busy || NET.wait.size) return; const pl = NET.list; NET.n++; NET.racing = false; NET.grid = [...mix(IDS.filter(i => !pl.some(p => p.id === i))).map(id => ({ id, p: null })), ...mix(pl).map(p => ({ id: p.id, p: p.p }))]; NET.wait = new Set(pl.map(p => p.p)); show('menu'); renderMenu(); toAll({ t: 'start', n: NET.n, trk: save.trk, cls: save.cls, g: NET.grid }); const n = NET.n; loadShow('Getting everyone ready…').then(() => { if (!NET.on || NET.n !== n) return; readyTrack(); setup(); if (NET.wait.delete(0) && !NET.wait.size) goAll(); }); setTimeout(() => { if (NET.on && NET.n === n && NET.wait.size) goAll(); }, 15000); }
function goAll() { NET.wait.clear(); NET.racing = true; const t = pnow(); for (const g of NET.guests.values()) { g.sAt = t + 5; g.rdy = false; } toAll({ t: 'go', n: NET.n }); start(3.6); }
const racingStill = () => NET.racing && karts.some(k => k.pid != null && k.net && !k.fin); // friends still on the track
function toLobby() { if (NET.host) { if (racingStill() && pnow() < NET.endBy) return; NET.grid = null; NET.racing = false; toAll({ t: 'end' }); lobby(); } NET.grid = null; if (!NET.host) NET.racing = false; menu(); }
function dropGuest(id) { const g = NET.guests.get(id); if (!g) return; NET.guests.delete(id); try { g.c.close(); } catch {} if (!g.in) return; const k = karts.find(q => q.pid === g.pid); if (k && NET.racing) { toBot(k); tagKart(k); } if (NET.wait.delete(g.pid) && !NET.wait.size) goAll(); if (NET.on) { if (G.st === 'race') say(g.name + ' left'); lobby(); } }
function toBot(k) { k.net = k.away = false; k.wreck = k.wreck && k.spin > 0 ? 1 : 0; k.pid = null; k.sk = cls().ai; k.sn = null; if (k.spin <= 0) k.r = 0; }
function leave(msg) { const was = NET.racing && G.st !== 'menu'; if (!NET.on && !NET.peer) return; const pr0 = NET.peer; NET.on = NET.host = NET.racing = false; NET.peer = NET.up = NET.grid = null; NET.guests.clear(); NET.wait.clear(); NET.list = []; NET.rdy = false; NET.lq = -1; NET.joined = null; clearTimeout(NET.to); setTimeout(() => { try { pr0?.destroy(); } catch {} }, 150); delete document.body.dataset.room; mpBusy(false); if (window.loaded) loadHide();
  $('quit').textContent = 'Quit'; $('restart').hidden = false;
  if (was && msg) { G.auto = false; $('pauseBox').hidden = true; karts.forEach(k => { if (!k.me) toBot(k); tagKart(k); }); say(msg); if (G.st === 'done') results(); return; } // race on against the computer
  menu(); if (msg) { if ($('mp').hidden) note(msg); else $('mpNote').textContent = msg; } }
let tick0 = pnow(); setInterval(() => { // keep-alive and lost phones
  const t = pnow(), nap = t - tick0 > 4; tick0 = t; if (!NET.on) return;
  if (nap) { NET.seen = NET.sAt = t; for (const g of NET.guests.values()) g.seen = g.sAt = t; } // this phone was asleep: give everyone a moment before calling them lost
  const calm = G.st === 'menu' ? 90 : 14; // in the room people switch apps to send the code, so wait longer there
  if (NET.host) { if (NET.racing && G.st === 'count') toAll({ t: 's', n: NET.n, c: 0, k: [] }); for (const [id, g] of NET.guests) { put1(g.c, { t: 'p', x: t }); if (t - g.seen > Math.max(25, calm)) dropGuest(id); else if (NET.racing && g.in && t - g.sAt > 2.5) { const k = karts.find(q => q.pid === g.pid); if (k && k.net && !k.fin && G.st !== 'count' && G.st !== 'menu') { k.net = false; k.away = true; k.sk = cls().ai; if (k.spin <= 0) k.r = 0; } } } if (NET.peer?.disconnected && !NET.peer.destroyed) try { NET.peer.reconnect(); } catch {} }
  else { put1(NET.up, { t: 'p', x: t }); if (NET.racing && G.st === 'race' && t - NET.sAt > 3) say('Waiting for the host…'); if (t - NET.seen > calm || NET.racing && G.st === 'race' && t - NET.sAt > 9) leave('Lost the host'); }
  if (G.st === 'done' && NET.racing) results();
}, 1000);

/* ---- connecting ---- */
let peerLoad = null; const loadPeer = () => window.Peer ? Promise.resolve() : peerLoad ||= new Promise((ok, no) => { const s = document.createElement('script'); s.src = PEER_JS; s.integrity = PEER_SRI; s.crossOrigin = 'anonymous'; s.onload = ok; s.onerror = () => { peerLoad = null; s.remove(); no(new Error('load')); }; document.head.append(s); });
const peerOpt = () => LOCAL && window.__peer || { debug: 0 };
const NETMSG = 'Could not reach the matching service. Check your internet and try again.';
function mpBusy(b, s) { NET.busyUi = b; for (const i of ['mpMake', 'mpJoin']) $(i).disabled = b; if (s !== undefined) $('mpNote').textContent = s; }
function enter() { ownPicks ||= { trk: save.trk, cls: save.cls, pick: save.pick }; NET.on = true; NET.seen = pnow(); }
async function makeRoom(tries = 4) {
  if (NET.on || NET.busyUi && tries === 4) return; mpBusy(true, 'Making a room…'); try { await loadPeer(); } catch { return mpBusy(false, NETMSG); }
  const code = String(Math.floor(1e4 + Math.random() * 9e4)), p = new Peer(PRE + code, peerOpt()); let up = false; const fail = () => { if (up) return; up = true; p.destroy(); mpBusy(false, NETMSG); }, to = setTimeout(fail, 15000);
  p.on('open', () => { if (up) return; up = true; clearTimeout(to); mpBusy(false, ''); enter(); NET.host = true; NET.peer = p; NET.code = code; NET.me = 0; NET.nextPid = 1; document.body.dataset.room = 'host'; $('mp').hidden = true; lobby(); });
  p.on('error', e => { if (up) return; if (e.type === 'unavailable-id' && tries > 1) { up = true; clearTimeout(to); p.destroy(); makeRoom(tries - 1); } else { clearTimeout(to); fail(); } });
  p.on('connection', c => { if (NET.guests.size > 11) return c.close(); const g = { c, seen: pnow(), sAt: 0, in: false }; NET.guests.set(c.connectionId, g); c.on('data', m => { if (NET.guests.get(c.connectionId) === g) fromGuest(g, m); }); c.on('close', () => dropGuest(c.connectionId)); c.on('error', () => dropGuest(c.connectionId)); });
}
async function joinRoom(code) {
  if (NET.on || NET.busyUi) return; if (!/^\d{5}$/.test(code)) return void ($('mpNote').textContent = 'Type the 5 numbers of the room code.'); mpBusy(true, 'Joining…'); try { await loadPeer(); } catch { return mpBusy(false, NETMSG); }
  const p = new Peer(peerOpt()); let c = null, done = false; const fail = s => { if (done) return; done = true; clearTimeout(NET.to); if (NET.peer === p) leave(s); else p.destroy(); mpBusy(false, s); }; NET.to = setTimeout(() => fail(c ? 'Could not connect to that phone. Try both on Wi‑Fi.' : NETMSG), 18000);
  p.on('error', e => fail(e.type === 'peer-unavailable' ? 'No room with that code.' : NETMSG));
  p.on('open', () => { if (c || done) return; c = p.connect(PRE + code, { reliable: false, serialization: 'json' }); c.on('open', () => { if (done) return; enter(); NET.host = false; NET.peer = p; NET.up = c; NET.code = code; NET.lq = -1; NET.joined = () => { done = true; NET.joined = null; clearTimeout(NET.to); mpBusy(false, ''); $('mp').hidden = true; document.body.dataset.room = 'guest'; sfx.item(); }; put1(c, { t: 'hi', v: NVER, name: save.name, pick: save.pick, own: save.own }); }); c.on('data', m => { if (NET.up === c) fromHost(m); }); c.on('close', () => { if (NET.up === c) { done = true; leave('The host left'); } }); });
}
addEventListener('pagehide', () => { try { NET.peer?.destroy(); } catch {} });

/* ---- screens ---- */
let codeIn = ''; const showCode = () => { $('mpCode').textContent = codeIn.padEnd(5, '·'); };
function renderRoom() {
  if (!NET.on) { $('playT').textContent = 'Race'; $('play').disabled = false; return; } const mine = NET.list.find(p => p.p === NET.me), rd = NET.list.filter(p => p.r).length;
  $('roomCode').textContent = NET.code; $('who').replaceChildren(...NET.list.map(p => { const e = document.createElement('span'); e.style.setProperty('--k', colOf(p.id)); e.textContent = (p.p === NET.me ? 'You' : p.n) + (p.p === 0 ? ' (host)' : p.r ? ' ✓' : ''); return e; }));
  $('play').disabled = NET.wait.size > 0; $('playT').textContent = NET.host ? 'Start' : mine?.r ? 'Ready ✓' : 'I’m ready';
  note(NET.host ? NET.list.length < 2 ? 'Send friends the code or the invite. Computer racers fill empty places.' : `${rd} of ${NET.list.length} ready` : NET.busy ? 'A race is on. You are in the next one.' : 'The host starts the race.');
}
async function roomPlay() { audioInit(); if (NET.host) { if (save.ctl === 'tilt' && TOUCH && !tiltOn) { const ok = await tryTilt(); if (ok === null) return; } hostStart(); return; } const me = NET.list.find(p => p.p === NET.me), r = !me?.r; if (r && save.ctl === 'tilt' && TOUCH && !tiltOn) { const ok = await tryTilt(); if (ok === null) return; } wide(); put1(NET.up, { t: 'rdy', r }); }
$('friends').onclick = () => { audioInit(); const inApp = !!window.claude; $('mpNote').textContent = inApp ? 'Rooms work on the game’s own web page, not inside Claude.' : ''; $('mpMake').disabled = $('mpJoin').disabled = inApp; $('mpName').textContent = 'Name: ' + cleanName(save.name); showCode(); $('mp').hidden = false; };
$('mpX').onclick = () => { if (NET.peer && !NET.host) leave(); $('mp').hidden = true; };
$('mpName').onclick = () => { let s = null; try { s = prompt('Your name (up to 12 letters)', save.name || ''); } catch {} if (s !== null) { save.name = cleanName(s); store(); $('mpName').textContent = 'Name: ' + save.name; } };
$('mpMake').onclick = () => { audioInit(); makeRoom(); }; $('mpJoin').onclick = () => { audioInit(); joinRoom(codeIn); };
$('keys').onclick = e => { const b = e.target.closest('button'); if (!b) return; const k = b.dataset.n; codeIn = k === 'x' ? codeIn.slice(0, -1) : k === 'c' ? '' : (codeIn + k).slice(0, 5); showCode(); };
addEventListener('keydown', e => { if ($('mp').hidden) return; if (/^\d$/.test(e.key)) codeIn = (codeIn + e.key).slice(0, 5); else if (e.key === 'Backspace') codeIn = codeIn.slice(0, -1); showCode(); });
$('invite').onclick = async () => { const url = location.origin + location.pathname + '#room=' + NET.code, text = 'Race me in PARTHGG Rush! Room code ' + NET.code; try { if (navigator.share) await navigator.share({ title: 'PARTHGG Rush', text, url }); else { await navigator.clipboard.writeText(text + ' ' + url); note('Invite copied. Paste it to your friends.'); } } catch (e) { if (e.name !== 'AbortError') note('Room code: ' + NET.code); } };
$('leave').onclick = () => leave();
function openInvite() { const m = location.hash.match(/^#room=(\d{5})$/); if (!m || NET.on) return; codeIn = m[1]; $('friends').onclick(); $('mpNote').textContent = 'You are invited! Tap Join.'; try { history.replaceState(null, '', location.pathname + location.search); } catch {} }
addEventListener('hashchange', openInvite);
/* keep the screen awake while racing: with tilt steering nobody touches it */
let awake = null; async function stayAwake(on) { try { if (on && !awake) { awake = await navigator.wakeLock?.request('screen'); awake?.addEventListener('release', () => awake = null); } else if (!on) { await awake?.release(); awake = null; } } catch {} }
