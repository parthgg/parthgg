// Simplifies the pedestrian meshes. Usage: node slim.mjs IN_DIR OUT_DIR
import fs from 'fs'; import { MeshoptSimplifier as S } from 'meshoptimizer'; await S.ready; const [,, src, out, tri] = process.argv, K = { int16: Int16Array, uint16: Uint16Array, uint32: Uint32Array, uint8: Uint8Array, int8: Int8Array };
for (let q = 0; q < 8; q++) {
  const b = fs.readFileSync(`${src}/p${q}.bin`), n = b.readUInt32LE(0), m = JSON.parse(b.subarray(4, 4 + n)), a = {}; for (const [k, t, o, c] of m.arrays) { const s = b.byteOffset + 4 + n + o; a[k] = new K[t](b.buffer.slice(s, s + c * K[t].BYTES_PER_ELEMENT)); }
  const P = Float32Array.from(a.p, v => v / 1e4), A = new Float32Array(m.n * 5); for (let i = 0; i < m.n; i++) A.set([a.nr[i * 3] / 127, a.nr[i * 3 + 1] / 127, a.nr[i * 3 + 2] / 127, a.uv[i * 2] / 65535, a.uv[i * 2 + 1] / 65535], i * 5);
  const face = [], rest = []; for (let i = 0; i < a.i.length; i += 3) (P[a.i[i] * 3 + 1] > m.neck[1] - .13 ? face : rest).push(a.i[i], a.i[i + 1], a.i[i + 2]);
  const go = (ix, t, e = .06) => ix.length / 3 <= t ? ix : [...S.simplifyWithAttributes(Uint32Array.from(ix), P, 3, A, 5, [.25, .25, .25, .6, .6], null, t * 3, e, [])[0]];
  const I = [...go(face, 6400), ...go(rest, 3000)], J = [...go(face, 1300, .2), ...go(rest, 1500, .2)]; // near and far versions share one set of points
  const map = new Map(), old = [], re = L => L.map(i => { if (!map.has(i)) { map.set(i, old.length); old.push(i); } return map.get(i); }), N = re(I), N2 = re(J);
  const pick = (r, w) => r.constructor.from(old.flatMap(i => [...r.subarray(i * w, i * w + w)])), arr = { p: pick(a.p, 3), nr: pick(a.nr, 3), uv: pick(a.uv, 2), k: pick(a.k, 4), i: Uint16Array.from(N), j: Uint16Array.from(N2) }; let off = 0; const D = [], L = []; for (const [k, v] of Object.entries(arr)) { const x = Buffer.from(v.buffer, v.byteOffset, v.byteLength), pad = -x.length & 3; L.push([k, v.constructor.name.replace('Array', '').toLowerCase(), off, v.length]); D.push(x, Buffer.alloc(pad)); off += x.length + pad; }
  let h = Buffer.from(JSON.stringify({ ...m, n: old.length, arrays: L })); h = Buffer.concat([h, Buffer.alloc(-h.length & 3, 32)]); const l = Buffer.alloc(4); l.writeUInt32LE(h.length); fs.writeFileSync(`${out}/p${q}.bin`, Buffer.concat([l, h, ...D])); console.log(q, a.i.length / 3, '->', N.length / 3, N2.length / 3);
}
