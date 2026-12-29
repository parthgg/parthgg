import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/* ================= helpers ================= */
const $ = id => document.getElementById(id);
const PI = Math.PI, rnd = (a, b) => a + Math.random() * (b - a), clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt)), mod = (a, n) => ((a % n) + n) % n;
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const M = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1) => new T.Matrix4().compose(V(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), Array.isArray(s) ? V(...s) : V(s, s, s));
const C = { cob: '#1f3bea', org: '#ff5410', cream: '#fff0d6', yel: '#ffc414', ink: '#0b1034', mint: '#1fe0b0', sky: '#4fb8ff', red: '#ff2a4a' };
const TEST = location.hash === '#test', TOUCH = matchMedia('(pointer:coarse)').matches || 'ontouchstart' in window, uT = { value: 0 };

/* ================= saved progress (same key as version 1, so coins and racers carry over) ================= */
let save = { coins: 0, bt: {}, trk: 0, own: ['pip', 'bitsy', 'dicey'], pick: 'pip', cls: 1, mute: false, name: 'Player', sharp: false, pr: 0, ctl: 'tilt', smart: true, sens: 1 };
try { Object.assign(save, JSON.parse(localStorage.getItem('parthgg-rush') || '{}')); } catch {}
let ownPicks = null; // while in a friend's room: this player's own track, speed and racer, which stay the saved ones
const store = () => { try { localStorage.setItem('parthgg-rush', JSON.stringify({ ...save, ...ownPicks })); } catch {} };

/* ================= renderer ================= */
const canvas = $('c'), R = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
const LOW = true; let pr = 1; R.toneMapping = T.NeutralToneMapping; R.toneMappingExposure = 1; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap;
const scene = new T.Scene(), cam = new T.PerspectiveCamera(60, 2, .25, 1500);

/* sharpness follows the frame rate: it starts modest and only ever changes in small steps, without rebuilding anything */
const CAP = () => Math.min(devicePixelRatio || 1, save.sharp ? 2 : 1.5), FLOOR = 1;
pr = clamp(save.pr || CAP(), FLOOR, CAP()); R.setPixelRatio(pr);
