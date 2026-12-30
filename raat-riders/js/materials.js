// Shared shader pieces: procedural noise, street lighting, wet and snowy surfaces, skin, interiors.
import * as T from 'three';
export const U = { // every shader reads these
  time: { value: 0 }, wet: { value: .6 }, rain: { value: 0 }, snow: { value: 0 }, shift: { value: 0 }, lamp: { value: 1 }, night: { value: 1 },
  // set by the place you are in. lampP: lamp x, height, spacing, power. roadP: half width, where lanes start, lane width, lanes each way
  lampP: { value: new T.Vector4(6.85, 5.7, 16, 46) }, shopX: { value: 9.7 }, roadP: { value: new T.Vector4(7, 0, 3.4, 2) },
  refl: { value: null }, reflM: { value: new T.Matrix4() }, reflOn: { value: 1 }, sss: { value: 1 }, noiseOn: { value: 1 }, nrm: { value: 1 }, rgh: { value: 1 }, aoOn: { value: 1 }, eye: { value: new T.Vector3() }
};
export const NOISE = /* glsl */`
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec2 h22(vec2 p){ float n = h21(p); return vec2(n, h21(p + n + 7.1)); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++) { s += a * vn(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p; a *= .5; } return s; }`;
// Street lamps repeat every 16 m and shopfronts every 8 m, so their light is worked out rather than placed.
export const STREETLIGHT = /* glsl */`
uniform float uTime, uWet, uRain, uSnow, uShift, uLamp, uNight, uNoise, uNrm, uRgh, uAo, uShopX; uniform vec4 uLampP, uRoadP;
vec3 shopCol(float id){ float h = h21(vec2(id, 3.7)); return h < .22 ? vec3(1., .42, .12) : h < .42 ? vec3(1., .72, .38) : h < .58 ? vec3(.15, .75, 1.) : h < .74 ? vec3(1., .16, .30) : h < .88 ? vec3(.55, 1., .62) : vec3(.85, .35, 1.); }
vec3 streetLight(vec3 p, vec3 n){
  vec3 c = vec3(0.); float z = p.z - uShift;
  for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 2; k++) {
    float sx = float(s), off = s > 0 ? 0. : uLampP.z * .5, lz = (floor((z - off) / uLampP.z) + float(k)) * uLampP.z + off; vec3 L = vec3(sx * uLampP.x, uLampP.y, lz + uShift) - p; float d2 = dot(L, L); vec3 l = L * inversesqrt(d2);
    c += vec3(1., .60, .27) * uLampP.w * uLamp * max(dot(n, l) * .85 + .15, 0.) / (d2 + 1.) * smoothstep(.05, .75, l.y);
  }
  float side = p.x < 0. ? -1. : 1.; for (int k = -1; k <= 1; k++) {
    float id = floor(z / 8.) + float(k); vec3 L = vec3(side * uShopX, 2.6, id * 8. + 4. + uShift) - p; float d2 = dot(L, L); vec3 l = L * inversesqrt(d2);
    c += shopCol(mod(id, 6.) + side * 11.) * 6.5 * uLamp * max(dot(n, l) * .7 + .3, 0.) / (d2 + .8);
  }
  return c;
}`;
const bindU = s => Object.assign(s.uniforms, { uTime: U.time, uWet: U.wet, uRain: U.rain, uSnow: U.snow, uShift: U.shift, uLamp: U.lamp, uNight: U.night, uNoise: U.noiseOn, uNrm: U.nrm, uRgh: U.rgh, uAo: U.aoOn, uLampP: U.lampP, uShopX: U.shopX, uRoadP: U.roadP });
const VP = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP; varying vec3 vWN;').replace('#include <project_vertex>', `#include <project_vertex>
  vec4 wpp = vec4(transformed, 1.); vec3 wnn = objectNormal;
  #ifdef USE_INSTANCING
    wpp = instanceMatrix * wpp; wnn = mat3(instanceMatrix) * wnn;
  #endif
  vWP = (modelMatrix * wpp).xyz; vWN = normalize(mat3(modelMatrix) * wnn);`); };
const HEAD = '#include <common>\nvarying vec3 vWP; varying vec3 vWN;\n' + NOISE + STREETLIGHT;
// weathering for everything outdoors: grime, rain darkening, settled snow, lamp light
export function outdoor(m, { grime = .5, lit = 1, wet = 1, snow = 1, scale = 1, still = false } = {}) {
  m.onBeforeCompile = s => {
    bindU(s); VP(s);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', HEAD)
      .replace('#include <map_fragment>', `#include <map_fragment>
  vec3 q = vWP; ${still ? '' : 'q.z -= uShift;'} float gr = uNoise > .5 ? fbm(q.xz * .9 + q.y * vec2(.7, .35)) : .5; float gr2 = uNoise > .5 ? vn(vec2(q.x + q.z, q.y * .22) * 5.) : .5;
  diffuseColor.rgb *= mix(1., .42 + .8 * gr + .3 * gr2, ${grime.toFixed(2)});
  float snowK = smoothstep(.45, .8, vWN.y + (gr - .5) * .7) * uSnow * ${snow.toFixed(2)}; diffuseColor.rgb = mix(diffuseColor.rgb * (1. - .35 * uWet * ${wet.toFixed(2)}), vec3(.80, .85, .93), snowK);`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
  if (uRgh < .5) roughnessFactor = .8; roughnessFactor = mix(roughnessFactor, roughnessFactor * (.32 + .3 * gr), uWet * ${wet.toFixed(2)}); roughnessFactor = mix(roughnessFactor, .92, snowK);`)
      .replace('#include <normal_fragment_maps>', `vec3 nFlat = normal;\n#include <normal_fragment_maps>\n normal = normalize(mix(nFlat, normal, uNrm));`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
  vec3 wn = normalize((vec4(normal, 0.) * viewMatrix).xyz); totalEmissiveRadiance += diffuseColor.rgb * streetLight(vWP, wn) * ${(.32 * lit).toFixed(3)};`)
      .replace('#include <aomap_fragment>', 'if (uAo > .5) {\n#include <aomap_fragment>\n}');
  }; m.customProgramCacheKey = () => ['o', grime, lit, wet, snow, still].join(); return m;
}
// The road: asphalt, puddles from noise, ripples, tyre-packed snow, and a mirrored view of the street blurred by roughness.
export function road(m) {
  m.onBeforeCompile = s => {
    bindU(s); VP(s); s.uniforms.tRefl = U.refl; s.uniforms.uReflM = U.reflM; s.uniforms.uReflOn = U.reflOn;
    s.vertexShader = s.vertexShader.replace('varying vec3 vWN;', 'varying vec3 vWN; varying vec4 vRef; uniform mat4 uReflM;').replace('vWN = normalize(mat3(modelMatrix) * wnn);', 'vWN = vec3(0., 1., 0.); vRef = uReflM * vec4(vWP, 1.);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', HEAD + `varying vec4 vRef; uniform sampler2D tRefl; uniform float uReflOn; float gPud, gSnow; vec2 gRip;
vec2 ripple(vec2 p, float t){ vec2 g = vec2(0.); for (int k = 0; k < 2; k++) { vec2 c = floor(p), f = fract(p) - .5; vec2 r = h22(c + float(k) * 19.); float ph = fract(t * (.8 + r.x * .5) + r.y); vec2 o = f - (r - .5) * .5; float d = length(o), w = d - ph * .45; g += normalize(o + 1e-4) * sin(w * 60.) * exp(-abs(w) * 26.) * (1. - ph); p = p * 1.37 + 5.3; } return g; }`)
      .replace('#include <map_fragment>', `#include <map_fragment>
  vec2 rp = vec2(vWP.x, vWP.z - uShift); float n1 = uNoise > .5 ? fbm(rp * vec2(.55, .32) + 3.) : .5, n2 = uNoise > .5 ? fbm(rp * 2.6) : .5; float ax = abs(rp.x), hw = uRoadP.x, lc = (ax - uRoadP.y) / uRoadP.z, li = floor(lc + .5), ld = abs(lc - li) * uRoadP.z, mid = abs(fract(lc) - .5) * uRoadP.z;
  gPud = smoothstep(.53 - .12 * uRain, .62, n1 + .08 * n2 + .07 * smoothstep(hw - 1.1, hw + .1, ax)) * smoothstep(.15, .55, uWet); float tyre = smoothstep(.42, .16, abs(mid + .12 * sin(rp.y * .15) - .1) - .30) * step(lc, uRoadP.w);
  gSnow = uSnow * smoothstep(.32, .52, n1 * .5 + n2 * .35 + .22 * smoothstep(hw * .35, hw + .1, ax) - tyre * .28 + .12); 
  diffuseColor.rgb *= .55 + .6 * n2; float solid = max(step(uRoadP.w - .5, lc), step(.5, uRoadP.y) * step(li, .5)); float lane = smoothstep(.08, .06, ld) * step(-.2, lc) * step(li, uRoadP.w + .1) * mix(step(fract(rp.y / 6.), .5), 1., solid); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.62, .60, .52), lane * smoothstep(.25, .6, n2) * .75);
  diffuseColor.rgb = mix(diffuseColor.rgb * (1. - .5 * uWet), diffuseColor.rgb * .35, gPud); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.74, .79, .87) * (.75 + .35 * n2), gSnow);`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
  roughnessFactor = mix(roughnessFactor, .34 + .22 * n2, uWet); roughnessFactor = mix(roughnessFactor, .03, gPud); roughnessFactor = mix(roughnessFactor, .9, gSnow); if (uRgh < .5) roughnessFactor = .5;`)
      .replace('#include <normal_fragment_maps>', `vec3 nFlat = normal;\n#include <normal_fragment_maps>
  gRip = uRain > .01 ? ripple(rp * 3.2, uTime) * uRain : vec2(0.); normal = normalize(mix(nFlat, normal, uNrm * (1. - .93 * gPud) * (1. - .5 * uWet)));`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
  vec3 wn = normalize((vec4(normal, 0.) * viewMatrix).xyz); totalEmissiveRadiance += diffuseColor.rgb * streetLight(vWP, wn) * .34;`)
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\n reflectedLight.directSpecular = min(reflectedLight.directSpecular, vec3(.55)); reflectedLight.indirectSpecular *= uReflOn > .5 ? .12 : 1.;')
      .replace('#include <opaque_fragment>', `if (uReflOn > .5) {
    vec3 V = normalize(cameraPosition - vWP); float fr = .04 + .96 * pow(1. - max(V.y, 0.), 5.); vec2 ruv = vRef.xy / vRef.w; vec2 dis = wn.xz * (.05 * (1. - gPud) + .012) + gRip * .011 * gPud + gRip * .004;
    float lod = roughnessFactor * 9.; vec3 r = vec3(0.); dis.y += (h21(gl_FragCoord.xy) - .5) * .022 * roughnessFactor; for (int k = -2; k <= 2; k++) r += min(textureLod(tRefl, ruv + dis + vec2(0., float(k) * .022 * roughnessFactor), lod).rgb, vec3(4.)) * (k == 0 ? .3 : abs(k) == 1 ? .22 : .13); 
    float wetK = max(uWet * (1. - .75 * smoothstep(.2, .9, roughnessFactor)), .06) * (1. - gSnow); outgoingLight += r * wetK * mix(fr * 1.5 + .05, fr * 1.2 + .14, gPud); }
  #include <opaque_fragment>`);
  }; m.customProgramCacheKey = () => 'road'; return m;
}
// Skin: red light bleeds past the shadow edge and through thin parts such as ears.
export function skin(m) {
  m.onBeforeCompile = s => {
    bindU(s); VP(s); s.uniforms.uSss = U.sss;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', HEAD + 'uniform float uSss;').replace('#include <lights_physical_pars_fragment>', T.ShaderChunk.lights_physical_pars_fragment
      .replace('vec3 irradiance = dotNL * directLight.color;', `float rawNL = dot(geometryNormal, directLight.direction); vec3 wrap = vec3(.34, .15, .09) * uSss; vec3 sssNL = clamp((vec3(rawNL) + wrap) / ((1. + wrap) * (1. + wrap)), 0., 1.); sssNL = mix(vec3(dotNL), sssNL, uSss);
	float through = pow(clamp(dot(geometryViewDir, -normalize(directLight.direction + geometryNormal * .35)), 0., 1.), 5.) * uSss; vec3 irradiance = sssNL * directLight.color; reflectedLight.directDiffuse += vec3(.55, .10, .045) * through * .10 * directLight.color;`).replace(/reflectedLight\.directSpecular \+= irradiance/g, 'reflectedLight.directSpecular += dotNL * directLight.color').replace(/sheenSpecularDirect \+= irradiance/g, 'sheenSpecularDirect += dotNL * directLight.color'))
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
  roughnessFactor = uRgh > .5 ? clamp(.46 + (uNoise > .5 ? (vn(vMapUv * 420.) - .5) * .16 + (vn(vMapUv * 60.) - .5) * .12 : 0.), .1, 1.) * mix(1., .66, uRain) : .6;`)
      .replace('#include <normal_fragment_maps>', 'vec3 nFlat = normal;\n#include <normal_fragment_maps>\n normal = normalize(mix(nFlat, normal, uNrm));');
  }; m.customProgramCacheKey = () => 'skin'; return m;
}
// clothes: woven normal detail, damp in rain, a dusting of snow on the shoulders
export function cloth(m, weave) {
  m.onBeforeCompile = s => {
    bindU(s); VP(s); s.uniforms.tWeave = { value: weave };
    s.fragmentShader = s.fragmentShader.replace('#include <common>', HEAD + 'uniform sampler2D tWeave;').replace('#include <map_fragment>', `#include <map_fragment>
  vec2 wuv = vMapUv * 46.; float fold = uNoise > .5 ? fbm(vMapUv * 9.) : .5; diffuseColor.rgb *= (.80 + .36 * fold) * (1. - .38 * uRain); float sn = smoothstep(.62, .95, vWN.y + (vn(vMapUv * 90.) - .5) * .7) * uSnow; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.85, .89, .95), sn * .8);`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor *= mix(1., .58, uRain); if (uRgh < .5) roughnessFactor = .8;')
      .replace('#include <normal_fragment_maps>', `vec3 nFlat = normal;\n#include <normal_fragment_maps>\n { vec3 w = texture2D(tWeave, wuv).xyz * 2. - 1.; vec3 dp1 = dFdx(-vViewPosition), dp2 = dFdy(-vViewPosition); vec2 d1 = dFdx(vMapUv), d2 = dFdy(vMapUv); vec3 t = normalize(dp1 * d2.y - dp2 * d1.y + 1e-9), b = normalize(dp2 * d1.x - dp1 * d2.x + 1e-9); float far = clamp(1.4 - length(vViewPosition) * .28, 0., 1.); normal = normalize(normal + (t * w.x + b * w.y) * .55 * far); } normal = normalize(mix(nFlat, normal, uNrm));`);
  }; m.customProgramCacheKey = () => 'cloth'; return m;
}
// Rooms seen through windows and shopfronts, traced inside the shader so a flat pane has real depth.
export function interior() {
  return new T.ShaderMaterial({
    uniforms: { ...T.UniformsUtils.clone(T.UniformsLib.fog), uTime: U.time, uShift: U.shift, uLamp: U.lamp }, fog: true,
    vertexShader: `attribute vec4 room; varying vec2 vU; flat varying vec4 vR; varying vec3 vD; varying float vFogDepth; void main(){ vU = uv; vR = room; vec4 w = modelMatrix * vec4(position, 1.); vec3 d = w.xyz - cameraPosition; vec3 n = normalize(mat3(modelMatrix) * normal), up = vec3(0., 1., 0.), r = cross(up, n); vD = vec3(dot(d, r), d.y, -dot(d, n)); vec4 mv = viewMatrix * w; vFogDepth = -mv.z; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `${NOISE} varying vec2 vU; flat varying vec4 vR; varying vec3 vD; varying float vFogDepth; uniform vec3 fogColor; uniform float fogDensity, uTime, uLamp;
void main(){ // vR: seed, kind (0 flat, 1 shop), width, height
  vec3 sz = vec3(vR.z, vR.w, vR.y > .5 ? 3.2 : 2.6), o = vec3(vU * sz.xy, 0.), d = normalize(vD); vec3 inv = 1. / d, t1 = (vec3(0.) - o) * inv, t2 = (sz - o) * inv, tm = max(t1, t2); float t = min(min(tm.x, tm.y), tm.z); vec3 p = o + d * t; float h = h21(vec2(vR.x, 1.3)), h2 = h21(vec2(vR.x, 9.1)); vec3 c, lamp;
  if (vR.y > .5) { // shop: shelves of goods on three walls, tube lights
    lamp = h < .5 ? vec3(1., .80, .52) : vec3(.80, .94, 1.); bool wall = t < tm.y; bool rolls = h2 < .36; vec2 s = t == tm.z ? p.xy : p.zy; float row = floor(s.y * 2.6); vec2 g = vec2(s.x * (2.6 + 5. * h21(vec2(row, vR.x))), s.y * 2.6), id = floor(g), f = fract(g); float item = h21(id + vR.x * 7.), hh = .45 + .45 * h21(id + 31.); vec3 goods = .5 + .5 * cos(6.283 * (item * 1.7 + vec3(0., .33, .67))); goods = mix(vec3(dot(goods, vec3(.33))), goods, .55); goods = mix(goods * goods, vec3(.62, .48, .32), .6) * (.55 + .7 * h21(id + 77.)); if (h21(id.yy + vR.x) < .3) goods = mix(goods, vec3(.7, .55, .3) * (.6 + .5 * h), .75);
    c = vec3(.55, .5, .42); if (wall) { c = f.y < .08 ? vec3(.35, .22, .12) : (f.y < hh && abs(f.x - .5) < .40) ? goods * (.55 + .45 * smoothstep(.45, .1, abs(f.x - .5))) : vec3(.12, .10, .08); if (rolls) { float cx = s.x * 7., k2 = h21(vec2(floor(cx), vR.x)); vec3 dye = .5 + .5 * cos(6.283 * (k2 + vec3(0., .25, .6))); dye = mix(dye * dye, vec3(.55, .30, .22), .5); c = dye * .8 * (.35 + .65 * sin(fract(cx) * 3.14)) * (step(.35, s.y) * step(s.y, 2.2 + .3 * k2) * .8 + .08) * (.8 + .2 * step(.93, fract(s.y * 3. + k2))); } c *= .45 + .55 * smoothstep(0., .5, p.z); } else if (p.y < .1) c = vec3(.30, .27, .24) * (.7 + .3 * step(.5, fract((p.x + p.z) * 1.0))); else { c = vec3(.7); float tube = smoothstep(.08, .03, abs(p.x - sz.x * .5)) * step(abs(p.z - 1.6), .7); c += lamp * tube * 6.; }
    float lum = 1.6 / (1. + pow(length(p - vec3(sz.x * .5, sz.y - .1, 1.6)), 2.) * .28); c *= lamp * lum * 1.9;
  } else { // flat: curtains, a warm or cool lamp, some dark
    lamp = h < .55 ? vec3(1., .62, .30) : h < .8 ? vec3(1., .82, .58) : vec3(.55, .75, 1.); float on = step(.42, h2); float tv = h > .8 ? .6 + .4 * vn(vec2(uTime * 6., vR.x)) : 1.; c = mix(vec3(.55, .42, .32), vec3(.35, .5, .5), h2) * (t == tm.z ? .8 : 1.); if (t == tm.z && p.y > sz.y * .35 && abs(p.x - sz.x * .55) < sz.x * .18 && p.y < sz.y * .75) c *= vec3(.4, .3, .25);
    c *= lamp * tv * 1.5 / (1. + pow(length(p - vec3(sz.x * .5, sz.y * .9, 1.2)), 2.) * .5); float fold = .75 + .25 * sin(vU.x * vR.z * 40. + h * 20.); float cur = smoothstep(.30, .27, min(vU.x, 1. - vU.x) + (h2 - .5) * .2); c = mix(c, lamp * mix(vec3(.5, .15, .12), vec3(.35, .32, .2), h) * fold * .55 * tv, cur); c = mix(vec3(.012, .016, .026), c, on);
  }
  c *= .35 + .65 * uLamp; float fogK = 1. - exp(-fogDensity * fogDensity * vFogDepth * vFogDepth); gl_FragColor = vec4(mix(c * (vR.y > .5 ? 1. : .8), fogColor, fogK), 1.); }`
  });
}
