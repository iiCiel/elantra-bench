// The broken look of a part, its props (drips, sparks, leaves) and the fix played piece by piece.
// Damage is painted and bent onto the good model by a shader, from short specs in faults.js.
import * as THREE from 'three';

/* ── the damage language ──
   "pieces kind [amount] [@x,y,z] [r.4] [ax:x] ; ..."   e.g. "5,7 pit .8; 9 tear @0,1,0 r.3; 1 drip oil @0,-1,0"
   pieces: numbers from the piece list, or * for all. @ is a spot in the piece's own box, -1 to 1. r is a share of its size. */
const PAINT = { rust: 1, oil: 2, crust: 3, soot: 4, burn: 5, rings: 6, crack: 7, tear: 8, polish: 9, corrode: 10, dirt: 11, pit: 12, glaze: 13, heat: 14, haze: 15, cut: 16, bands: 17, streaks: 18, bald: 19, shatter: 20, peel: 21, wet: 22, stain: 23, split: 24 };
const LOCAL = { oil: .8, crust: .7, burn: .5, crack: .8, split: .8, tear: .3, corrode: .6, heat: .8, cut: .05, wet: .8, peel: .7 };
const SHAPE = { warp: 1, dent: 2, thin: 3, curve: 4, swell: 5 };
const MOVE = { wobble: 1, shake: 1, shift: 1, tilt: 1, hide: 1, spin: 1, rattle: 1 };
const PROP = { drip: 1, spark: 1, steam: 1, smoke: 1, chips: 1, leaves: 1, spray: 1, glass: 1 };
const AXV = { x: [1, 0, 0], y: [0, 1, 0], z: [0, 0, 1] };
export function parse(d) {
  return (d || '').split(';').map((s) => s.trim()).filter(Boolean).map((s) => {
    const w = s.split(/\s+/), o = { p: w[0] === '*' ? null : w[0].split(',').map((n) => +n - 1), k: w[1], amt: null, at: null, r: null, ax: null, s: 1, arg: [] };
    if (!(o.k in PAINT || o.k in SHAPE || o.k in MOVE || o.k in PROP)) throw new Error('unknown damage "' + s + '"');
    for (const t of w.slice(2)) { if (t[0] === '@') o.at = t.slice(1).split(',').map(Number); else if (/^r[\d.]/.test(t)) o.r = +t.slice(1); else if (t.startsWith('ax:')) o.ax = AXV[t.slice(3)] || t.slice(3).split(',').map(Number); else if (t.startsWith('s:')) o.s = +t.slice(2); else if (/^-?[\d.]+(,|$)/.test(t)) { const n = t.split(',').map(Number); if (n.length > 1) o.vec = n; else if (o.amt === null) o.amt = n[0]; else o.arg.push(n[0]); } else o.arg.push(t); }
    return o;
  });
}

const GLSL = `
uniform int dN; uniform vec4 dA[6]; uniform vec4 dC[6]; uniform vec3 dX[6];
float dh(vec3 p){ p = fract(p * .3183099 + vec3(.11,.17,.13)); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float dn(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f);
  return mix(mix(mix(dh(i), dh(i + vec3(1,0,0)), f.x), mix(dh(i + vec3(0,1,0)), dh(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(dh(i + vec3(0,0,1)), dh(i + vec3(1,0,1)), f.x), mix(dh(i + vec3(0,1,1)), dh(i + vec3(1,1,1)), f.x), f.y), f.z); }
float df(vec3 p){ return dn(p) * .5 + dn(p * 2.13 + 7.) * .27 + dn(p * 4.31 + 3.) * .15 + dn(p * 8.9) * .08; }
vec2 dcell(vec3 x){ vec3 b = floor(x), f = fract(x); vec2 r = vec2(8.); for(int k=-1;k<=1;k++)for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){ vec3 g = vec3(i,j,k); vec3 o = vec3(dh(b+g), dh(b+g+31.), dh(b+g+57.)); vec3 q = g + o - f; float d = dot(q,q); if(d < r.x){ r.y = r.x; r.x = d; } else if(d < r.y) r.y = d; } return sqrt(r); }
float dHgt = 0.;
`;
// Paint pass: runs right after the colour, roughness and metalness of the good part are known.
const PASS = `
{ float dRo = roughnessFactor, dMe = metalnessFactor; vec3 dCo = diffuseColor.rgb; float dAl = diffuseColor.a; vec3 lo = dCo;
for (int i = 0; i < 6; i++) { if (i >= dN) break;
  int k = int(dA[i].x + .5); float a = dA[i].y, R = dA[i].z, S = dC[i].w; vec3 q = vMM - dC[i].xyz, X = dX[i]; float f = 9. / S, sd = dA[i].w * 13.7;
  float n = df(vMM * f + sd), nn = dn(vMM * f * 6. + sd), fine = dn(vMM * f * 22. + sd); float dist = length(q);
  float near = R > 0. ? smoothstep(R * 1.05, R * .45, dist * (.72 + .6 * n)) : 1.;
  if (k == 1) { float m = smoothstep(.72 - a * .46, .84 - a * .46, n * .8 + nn * .2) * near; vec3 c = mix(vec3(.030,.0095,.004), vec3(.175,.045,.011), nn); c = mix(c, vec3(.32,.095,.024), smoothstep(.62,.9,fine) * .7); dCo = mix(dCo, c, m * .96); dRo = mix(dRo, .96, m); dMe = mix(dMe, .05, m); dHgt += m * (.45 + .55 * fine) * .0065 * S; }
  else if (k == 2 || k == 3 || k == 22) { vec3 e = q; e.y = e.y < 0. ? e.y * .42 : e.y * 1.7; float st = df(vec3(vMM.x, vMM.y * .16, vMM.z) * f * 2.2 + sd); float m = smoothstep(R * 1.1, R * .5, length(e) * (.55 + .95 * st)) * a;
    m = clamp(m * 1.35, 0., 1.);
    if (k == 2) { dCo = mix(dCo, mix(dCo * .16, vec3(.0017,.0005,.0001), .75), m * .95); dRo = mix(dRo, .13 + .25 * nn, m); dMe = mix(dMe, .12, m); }
    else if (k == 22) { dCo = mix(dCo, dCo * .45, m); dRo = mix(dRo, .06, m); }
    else { float g = smoothstep(.25, .6, nn * .6 + st * .5); dCo = mix(dCo, mix(vec3(.3494,.6121,.4854), vec3(.8524,.8933,.7931), fine), m * g * .95); dRo = mix(dRo, .97, m * g); dMe = mix(dMe, 0., m * g); dHgt += m * g * fine * .012 * S; } }
  else if (k == 4) { float m = smoothstep(.95 - a, 1.2 - a, n + near * .35 - (R > 0. ? .35 : 0.)) * near; m = clamp(m * 1.2, 0., 1.); dCo = mix(dCo, vec3(.012) + .018 * fine, m); dRo = mix(dRo, 1., m); dMe = mix(dMe, 0., m); dHgt += m * nn * .008 * S; }
  else if (k == 5) { float t = dist / R + (n - .5) * .7; float m = smoothstep(1.1, .65, t) * a, b = smoothstep(.75, .25, t) * a; dCo = mix(dCo, vec3(.0394,.0063,.0004), clamp(m, 0., 1.)); dCo = mix(dCo, vec3(.0001,.0000,.0000), clamp(b * 1.3, 0., 1.)); dRo = mix(dRo, .9, m); dMe = mix(dMe, 0., m); dHgt += b * nn * .03 * S; totalEmissiveRadiance *= 1. - clamp(m, 0., 1.); }
  else if (k == 6 || k == 17 || k == 18) { float h = dot(q, X); vec3 rad = q - X * h; float u = k == 6 ? length(rad) : k == 17 ? h : atan(dot(rad, normalize(vec3(X.y, X.z, X.x) + vec3(.001))), dot(rad, cross(X, normalize(vec3(X.y, X.z, X.x) + vec3(.001))))) * S * .5;
    float ln = dn(vec3(u * f * 9. + sd, 1.5, 2.5)) * .6 + dn(vec3(u * f * 31. + sd, 4.5, 2.5)) * .4; float br = k == 6 ? 1. : smoothstep(.2, .5, dn(vec3(u * f * 4., (k == 17 ? 0. : h) * f * .5, 9.))); float m = near * br;
    float gr = smoothstep(.5, .2, ln); dCo = mix(dCo, dCo * (.35 + 1.05 * ln), m * a); dRo = mix(dRo, mix(.2, .75, gr), m * a); dHgt -= gr * m * a * .014 * S; }
  else if (k == 7) { float w = dot(q, X) + (df(vMM * f * 1.6 + sd) - .5) * R * .5 + (nn - .5) * R * .05; float L = dist / R; float th = a * R * .045 * smoothstep(1., .35, L); float m = L < 1. ? smoothstep(th * 1.35, th * .7, abs(w)) : 0.; if (L < 1. && abs(w) < th * .32 && a > .75) discard; dCo = mix(dCo, vec3(.006), m); dRo = mix(dRo, 1., m); dMe = mix(dMe, 0., m); dHgt -= m * .02 * S; }
  else if (k == 24) { float w = dot(q, X) + (dn(vMM * f * .35 + sd) - .5) * R * .5 + (dn(vMM * f * 1.7 + sd) - .5) * R * .06; float L = dist / R; float m = L < 1. ? smoothstep(a * R * .0045, a * R * .0018, abs(w)) : 0.; dCo = mix(dCo, vec3(.86,.92,.92), m); dAl = mix(dAl, .95, m); dRo = mix(dRo, .5, m); }
  else if (k == 8) { float t = dist / R + (n - .5) * 1.15 + (nn - .5) * .22; if (t < .62 * a + .1) discard; float m = smoothstep(.62 * a + .34, .62 * a + .1, t); dCo = mix(dCo, dCo * .35 + vec3(.03), m * .8); dRo = mix(dRo, .95, m); }
  else if (k == 9) { float m = near * smoothstep(.75 - a * .6, 1. - a * .6, n + .2); dCo = mix(dCo, vec3(.5156,.5310,.5627), m); dMe = mix(dMe, 1., m); dRo = mix(dRo, .14 + .12 * fine, m); }
  else if (k == 10) { float m = smoothstep(.3, .62, near * (.35 + a * .5) + n * .35 + nn * .14 - .12) * step(.001, near); vec3 c = mix(vec3(.7176,.8324,.7931), vec3(.0358,.3494,.3250), smoothstep(.45, .8, dn(vMM * f * 3. + 4.))); dCo = mix(dCo, c * (.75 + .35 * fine), m); dRo = mix(dRo, 1., m); dMe = mix(dMe, 0., m); dHgt += m * (nn * .6 + fine * .6) * .05 * S; }
  else if (k == 11) { float up = .55 + .45 * clamp(n * 1.6 - .2, 0., 1.); float m = clamp(near * a * up * (.75 + .6 * nn), 0., 1.); dCo = mix(dCo, mix(vec3(.0112,.0070,.0039), vec3(.0872,.0608,.0340), fine), m * .93); dRo = mix(dRo, 1., m); dMe = mix(dMe, 0., smoothstep(0., .35, m)); dHgt += m * m * fine * .004 * S; }
  else if (k == 12) { vec2 c = dcell(vMM * f * 2.3 + sd); float gate = step(1. - a * .8, dn(floor(vMM * f * 2.3 + sd) + 3.3) + .3); float m = smoothstep(.46, .24, c.x + (nn - .5) * .22) * near * clamp(a * 1.4, 0., 1.); dCo = mix(dCo, vec3(.0014,.0009,.0007) + .1 * fine, m); dRo = mix(dRo, .9, m); dMe = mix(dMe, .3, m); dHgt -= m * .035 * S; }
  else if (k == 13) { dCo = mix(dCo, dCo * .8 + vec3(.0002,.0001,.0000), near * a); dRo = mix(dRo, .1, near * a); }
  else if (k == 14) { float t = clamp(1.25 - dist / R + (n - .5) * .35, 0., 1.); vec3 c = t < .3 ? mix(lo, vec3(.4854,.2373,.0358), t / .3) : t < .55 ? mix(vec3(.4854,.2373,.0358), vec3(.1190,.0112,.0815), (t - .3) / .25) : mix(vec3(.1190,.0112,.0815), vec3(.0029,.0154,.1483), (t - .55) / .45); dCo = mix(dCo, c, a * smoothstep(0., .1, t)); dMe = mix(dMe, .9, a * .6); }
  else if (k == 15) { float m = near * a * (.6 + .5 * n); dCo = mix(dCo, vec3(.5156,.3746,.1056), m); dRo = mix(dRo, .85, m); dAl = mix(dAl, .9, m * .85); }
  else if (k == 16) { float w = dot(q, X) + (n - .5) * R * 1.6 + (nn - .5) * R * .5; if (abs(w) < R * .5) discard; float m = smoothstep(R * 1.1, R * .5, abs(w)); dCo = mix(dCo, vec3(.0707,.0657,.0608) * (.6 + .6 * fine), m * a); dRo = mix(dRo, .85, m); }
  else if (k == 19) { dCo = mix(dCo, vec3(.0014,.0014,.0015) + .03 * fine, near * a); dRo = mix(dRo, .55, near * a); }
  else if (k == 20) { vec2 c = dcell(vMM * f * (R > 0. ? mix(3.2, 1.1, clamp(dist / R, 0., 1.)) : 2.) + sd); float m = smoothstep(.05, .012, c.y - c.x) * (R > 0. ? step(dist, R * (.7 + .5 * n)) : 1.); dCo = mix(dCo, vec3(.8324,.9141,.9352), m); dAl = mix(dAl, .95, m); dRo = mix(dRo, .7, m); dMe = mix(dMe, 0., m); }
  else if (k == 21) { float e = n + nn * .18; float m = smoothstep(.8 - a * .42, .815 - a * .42, e) * step(.01, near); float ed = smoothstep(.74 - a * .42, .8 - a * .42, e) * (1. - m); dCo = mix(dCo, vec3(.1643,.1812,.1989) * (.85 + .25 * fine), m); dCo = mix(dCo, vec3(.5310,.5627,.6121), ed * near * .7); dRo = mix(dRo, .85, m); dMe = mix(dMe, .1, m); dHgt -= m * .01 * S; }
  else if (k == 23) { float m = near * a * smoothstep(.3, .62, n); dCo = mix(dCo, dCo * vec3(.2176,.1056,.0358), m); dRo = mix(dRo, .8, m); }
}
diffuseColor.rgb = dCo; diffuseColor.a = dAl; roughnessFactor = clamp(dRo, .04, 1.); metalnessFactor = clamp(dMe, 0., 1.); }
`;
const BUMP = `
{ vec3 px = dFdx(vViewPosition), py = dFdy(vViewPosition); float hs = dU; vec2 dh2 = vec2(dFdx(dHgt), dFdy(dHgt)) * hs; vec3 r1 = cross(py, normal), r2 = cross(normal, px); float de = dot(px, r1) * faceDirection; vec3 gr = sign(de) * (dh2.x * r1 + dh2.y * r2); vec3 nb = abs(de) * normal - gr; float ln = length(nb); if (ln > 1e-9) { nb /= ln; normal = normalize(mix(normal, nb, .85)); } }
`;
const VERT = `
{ for (int i = 0; i < 3; i++) { if (i >= vN) break; int k = int(vA[i].x + .5); float a = vA[i].y, R = vA[i].z; vec3 q = transformed - vC[i].xyz, X = vX[i]; float S = vC[i].w;
  if (k == 1) { float h = dot(q, X); vec3 rad = q - X * h; vec3 u = normalize(vec3(X.y, X.z, X.x)), v = cross(X, u); float an = atan(dot(rad, u), dot(rad, v)); transformed += X * a * S * sin(an * 2. + .6) * length(rad) / S * 2.; }
  else if (k == 2) { float t = smoothstep(R, 0., length(q)); transformed -= X * a * S * t; }
  else if (k == 3) { transformed -= X * dot(q, X) * a; }
  else if (k == 4) { float l = dot(q, vL[i]) / S * 2.; transformed += X * a * S * l * l; }
  else if (k == 5) { float t = smoothstep(R, 0., length(q)); transformed += normalize(q + vec3(1e-4)) * a * S * t; }
} }
`;
/* Give a mesh's material the damage pass. grain is the piece's own casting grain hook, kept running underneath. */
function hook(m, paint, shape, unit) {
  if (!m.userData.obc) m.userData.obc = [m.onBeforeCompile, m.customProgramCacheKey]; const [base, key] = m.userData.obc; const hasGrain = !!m.userData.grain;
  const pad = (n, f) => Array.from({ length: n }, (_, i) => f(i)); const V4 = () => new THREE.Vector4(), V3 = () => new THREE.Vector3(0, 1, 0);
  const U = { dU: { value: unit }, dN: { value: paint.length }, dA: { value: pad(6, (i) => paint[i]?.A || V4()) }, dC: { value: pad(6, (i) => paint[i]?.C || V4()) }, dX: { value: pad(6, (i) => paint[i]?.X || V3()) }, vN: { value: shape.length }, vA: { value: pad(3, (i) => shape[i]?.A || V4()) }, vC: { value: pad(3, (i) => shape[i]?.C || V4()) }, vX: { value: pad(3, (i) => shape[i]?.X || V3()) }, vL: { value: pad(3, (i) => shape[i]?.L || V3()) } };
  m.onBeforeCompile = (s, r) => {
    if (hasGrain) base(s, r); Object.assign(s.uniforms, U);
    if (!hasGrain) { s.vertexShader = 'varying vec3 vMM;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvMM = position;'); s.fragmentShader = 'varying vec3 vMM;\n' + s.fragmentShader; }
    s.vertexShader = 'uniform int vN; uniform vec4 vA[3]; uniform vec4 vC[3]; uniform vec3 vX[3]; uniform vec3 vL[3];\n' + s.vertexShader.replace('vMM = position;', 'vMM = position;\n' + VERT);
    s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float dU;\n' + GLSL + 'void main() {').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n' + PASS).replace('#include <clearcoat_normal_fragment_begin>', BUMP + '\n#include <clearcoat_normal_fragment_begin>');
  };
  m.customProgramCacheKey = () => 'dmg' + (hasGrain ? 'g' : ''); m.needsUpdate = true; m.userData.dmg = true;
}
function unhook(m) { if (!m.userData.dmg) return; [m.onBeforeCompile, m.customProgramCacheKey] = m.userData.obc; m.userData.dmg = false; m.needsUpdate = true; }

const FLUID = { oil: ['#2a1505', .9], coolant: ['#36c98a', .82], fuel: ['#e0b04a', .7], brake: ['#c9923a', .75], water: ['#a9cfe6', .6], atf: ['#a3172a', .85], grease: ['#241d14', .95], acid: ['#d7e6d0', .7], washer: ['#3a86d8', .75] };
export function initBroken({ scene, root, C, makeMat, load, unitOf, floorY }) {
  const B = { fault: null, on: false, dmg: [], moves: [], props: new THREE.Group(), t: 0, fx: [] }; scene.add(B.props); const rnd = (s) => { let a = s * 7919 + 13; return () => ((a = (a * 16807) % 2147483647) / 2147483647); };
  const size = (p) => p.box.getSize(new THREE.Vector3()); const spot = (p, at) => { const c = p.box.getCenter(new THREE.Vector3()), s = size(p).multiplyScalar(.5); return at ? c.add(s.multiply(new THREE.Vector3(...at))) : c; };
  const thinAxis = (p) => { const s = size(p); return s.x <= s.y && s.x <= s.z ? [1, 0, 0] : s.y <= s.z ? [0, 1, 0] : [0, 0, 1]; }, longAxis = (p) => { const s = size(p); return s.x >= s.y && s.x >= s.z ? [1, 0, 0] : s.y >= s.z ? [0, 1, 0] : [0, 0, 1]; };
  function clear() { C.pieces.forEach((p) => { p.meshes.forEach((m) => unhook(m.material)); p.dmg = false; p.mv = []; p.hidden = false; p.group.visible = true; }); B.fx.forEach((f) => f.end?.()); B.fx = []; B.props.traverse((o) => { o.geometry?.dispose(); o.material?.dispose?.(); }); B.props.clear(); B.on = false; }
  function apply(spec) { // paint, bend and add props
    clear(); if (!spec) return; B.on = true; const unit = unitOf(), part = C.dim.length(); const ops = parse(spec); const by = new Map(); const get = (p) => by.get(p) || (by.set(p, { paint: [], shape: [] }), by.get(p));
    for (const o of ops) for (const p of o.p ? o.p.map((i) => C.pieces[i]).filter(Boolean) : C.pieces) {
      const S = size(p).length(); const ref = Math.max(S, part * .16);
      if (o.k in PAINT) { const r = (o.r ?? (LOCAL[o.k] || 0)) * S; const c = spot(p, o.at); get(p).paint.push({ A: new THREE.Vector4(PAINT[o.k], o.amt ?? .7, r, o.s), C: new THREE.Vector4(c.x, c.y, c.z, ref), X: new THREE.Vector3(...(o.ax || (['cut', 'streaks', 'bands'].includes(o.k) ? longAxis(p) : thinAxis(p)))).normalize() }); }
      else if (o.k in SHAPE) { const c = spot(p, o.at); get(p).shape.push({ A: new THREE.Vector4(SHAPE[o.k], o.amt ?? .05, (o.r ?? .5) * S, 0), C: new THREE.Vector4(c.x, c.y, c.z, S), X: new THREE.Vector3(...(o.ax || thinAxis(p))).normalize(), L: new THREE.Vector3(...longAxis(p)) }); }
      else if (o.k in MOVE) { if (o.k === 'hide') p.hidden = true; else (p.mv ||= []).push({ k: o.k, a: o.amt ?? (o.k === 'wobble' ? 2 : o.k === 'spin' ? 2 : .01), ax: new THREE.Vector3(...(o.ax || (o.k === 'shake' || o.k === 'rattle' ? [0, 1, 0] : thinAxis(p)))).normalize(), v: o.vec, S, c: spot(p, o.at), ph: p.i * 1.7 }); }
      else prop(o, p, unit);
    }
    by.forEach((d, p) => { p.dmg = true; p.meshes.forEach((m) => { if (d.paint.length || d.shape.length) hook(m.material, d.paint.slice(0, 6), d.shape.slice(0, 3), unit); m.material.side = d.paint.some((x) => [7, 8, 16, 24].includes(x.A.x)) ? THREE.DoubleSide : m.material.side; }); });
    C.pieces.forEach((p) => { p.group.visible = !p.hidden; });
  }
  const disc = (() => { let t; return () => t ||= (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,.9)'); r.addColorStop(.5, 'rgba(255,255,255,.35)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })(); })();
  function prop(o, p, unit) {
    const at = () => p.group.localToWorld(spot(p, o.at || (o.k === 'drip' ? [0, -1, 0] : [0, 0, 0]))); const R = rnd(p.i + 3 + o.s), g = new THREE.Group(); B.props.add(g); const n = o.amt ?? 1;
    if (o.k === 'drip' || o.k === 'spray') {
      const [col, op] = FLUID[o.arg[0]] || FLUID.oil; const mat = new THREE.MeshPhysicalMaterial({ color: col, roughness: .1, metalness: 0, transparent: op < 1, opacity: op, envMapIntensity: .4 }); const drops = [], cnt = o.k === 'spray' ? 26 : 3;
      for (let i = 0; i < cnt; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry((o.k === 'spray' ? .04 : .11) * Math.sqrt(n), 14, 10), mat); m.castShadow = true; g.add(m); drops.push({ m, t: i / cnt, v: [(R() - .5) * 2, R(), (R() - .5) * 2] }); }
      const pud = new THREE.Mesh(new THREE.CircleGeometry(1, 40), mat); { const a = pud.geometry.attributes.position; for (let i = 1; i < a.count; i++) { const w = 1 + .16 * Math.sin(i * .9 + p.i) + .1 * Math.sin(i * 2.3); a.setXY(i, a.getX(i) * w, a.getY(i) * w); } } pud.rotation.x = -Math.PI / 2; g.add(pud); let grow = 0; const dir = new THREE.Vector3(...(o.ax || [0, 0, 1]));
      B.fx.push({ tick(dt, vis) { g.visible = vis; const s = at(), y = floorY() + .025; grow = Math.min(1, grow + dt * .25); pud.position.set(s.x, y, s.z); if (o.k === 'spray') pud.position.addScaledVector(dir, 1.6); pud.scale.setScalar((.4 + .75 * grow) * Math.sqrt(n)); pud.visible = floorY() > -1e3;
        drops.forEach((d) => { d.t += dt * (o.k === 'spray' ? 1.3 : .55); if (d.t > 1) d.t -= 1; const t = d.t; if (o.k === 'spray') { d.m.position.copy(s).addScaledVector(dir, t * 2.6).add(new THREE.Vector3(d.v[0] * .35 * t, d.v[1] * .4 * t - 2.2 * t * t, d.v[2] * .35 * t)); } else { const hang = .35, H = Math.max(.1, s.y - y); if (t < hang) { d.m.position.copy(s); d.m.scale.set(t / hang, t / hang * 1.25, t / hang); } else { const f = (t - hang) / (1 - hang); d.m.position.set(s.x, s.y - H * f * f, s.z); d.m.scale.set(.85, 1.3, .85); } } if (d.m.position.y < y) d.m.position.y = y; }); } });
    } else if (o.k === 'spark') {
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(3 * 2 * 36), 3)); const ln = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: '#bfe0ff', transparent: true })); ln.frustumCulled = false; const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: '#8fc4ff', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); g.add(ln, glow); let t = 0; const L = (o.r ?? .12) * 10;
      B.fx.push({ tick(dt, vis) { g.visible = vis; t += dt; const s = at(), on = (t * 7 % 1) < .55; ln.visible = glow.visible = on; if (!on) return; const a = geo.attributes.position; let i = 0; for (let b = 0; b < 3; b++) { const e = new THREE.Vector3(Math.random() - .5, Math.random() - .5, Math.random() - .5).normalize().multiplyScalar(L), q = s.clone(); for (let j = 0; j < 12; j++) { const w = s.clone().addScaledVector(e, (j + 1) / 12).add(new THREE.Vector3(Math.random() - .5, Math.random() - .5, Math.random() - .5).multiplyScalar(L * .16)); a.setXYZ(i++, q.x, q.y, q.z); a.setXYZ(i++, w.x, w.y, w.z); q.copy(w); } } a.needsUpdate = true; glow.position.copy(s); glow.scale.setScalar(L * (1.3 + Math.random() * .6)); } });
    } else if (o.k === 'steam' || o.k === 'smoke') {
      const col = o.k === 'steam' ? '#ffffff' : '#4a4a4c', list = []; for (let i = 0; i < 14; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: col, transparent: true, depthWrite: false, opacity: 0 })); g.add(s); list.push({ s, t: i / 14, v: [(R() - .5), (R() - .5)] }); } const dir = new THREE.Vector3(...(o.ax || [0, 1, 0]));
      B.fx.push({ tick(dt, vis) { g.visible = vis; const s = at(); list.forEach((q) => { q.t += dt * .38; if (q.t > 1) q.t -= 1; const t = q.t; q.s.position.copy(s).addScaledVector(dir, t * 1.5).add(new THREE.Vector3(q.v[0] * t, t * t * 1.5, q.v[1] * t)); q.s.scale.setScalar((.25 + t * 1.5) * Math.sqrt(n)); q.s.material.opacity = Math.sin(Math.PI * Math.min(1, t * 1.05)) * (o.k === 'steam' ? .34 : .42); }); } });
    } else { // little pieces lying under or inside the part
      const kinds = { chips: ['#c9ccd0', 1, .28, 46, .045], leaves: ['#8a5a22', 0, .85, 14, .34], glass: ['#cfe6e2', 0, .1, 70, .07] }, [col, me, ro, cnt, sz] = kinds[o.k]; const mat = new THREE.MeshStandardMaterial({ color: '#ffffff', metalness: me, roughness: ro, side: THREE.DoubleSide });
      let geo; if (o.k === 'leaves') { const s = new THREE.Shape(); s.moveTo(0, -1); s.bezierCurveTo(.75, -.5, .7, .45, 0, 1.1); s.bezierCurveTo(-.7, .45, -.75, -.5, 0, -1); geo = new THREE.ShapeGeometry(s, 8); const a = geo.attributes.position; for (let i = 0; i < a.count; i++) a.setZ(i, .35 * a.getX(i) * a.getX(i) + .12 * Math.sin(a.getY(i) * 2)); geo.computeVertexNormals(); } else geo = o.k === 'glass' ? new THREE.BoxGeometry(1, 1, 1) : new THREE.TetrahedronGeometry(1);
      const im = new THREE.InstancedMesh(geo, mat, cnt); im.castShadow = true; im.frustumCulled = false; const M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), base = new THREE.Color(col), inside = !!o.at || o.k === 'leaves'; const pos = [];
      for (let i = 0; i < cnt; i++) { const a = R() * 6.283, r = Math.sqrt(R()) * (inside ? (o.r ?? .5) * size(p).length() * unit * .5 : 1.6); pos.push([Math.cos(a) * r, inside ? (R() - .5) * (o.r ?? .5) * size(p).y * unit * .6 : 0, Math.sin(a) * r, R() * 6, R() * 6, R() * 6, sz * (.5 + R()) * Math.sqrt(n)]); im.setColorAt(i, base.clone().offsetHSL(o.k === 'leaves' ? (R() - .5) * .06 : 0, 0, (R() - .5) * .18)); } g.add(im);
      const put = () => { const s = p.group.localToWorld(spot(p, o.at)); pos.forEach((v, i) => { const y = inside ? s.y + v[1] : floorY() + v[6] * .4; e.set(inside ? v[3] : (o.k === 'leaves' ? -1.57 : v[3]), v[4], v[5]); q.setFromEuler(e); M.compose(new THREE.Vector3(s.x + v[0], y, s.z + v[2]), q, new THREE.Vector3(1, 1, 1).multiplyScalar(v[6])); im.setMatrixAt(i, M); }); im.instanceMatrix.needsUpdate = true; };
      B.fx.push({ tick(dt, vis) { g.visible = vis; if (vis) put(); } });
    }
    g.traverse((m) => { m.userData.prop = p; }); B.fx[B.fx.length - 1].p = p;
  }

  /* ── the fix, step by step ── */
  const F = { on: false, k: 0, steps: [], tool: null, tools: null }; const v0 = new THREE.Vector3();
  const lead = (p) => p.ex.lengthSq() > 1 ? p.ex.clone().normalize() : new THREE.Vector3(0, 1, 0);
  function tip(p) { // the outermost spot of a piece in the direction it comes off
    const d = lead(p); let best = -1e9; const out = new THREE.Vector3(), v = v0; p.meshes.forEach((m) => { const a = m.geometry.attributes.position; for (let i = 0; i < a.count; i += 3) { v.fromBufferAttribute(a, i); const s = v.dot(d); if (s > best) { best = s; out.copy(v); } } });
    const lim = size(p).length() * .05, mid = new THREE.Vector3(); let n = 0; p.meshes.forEach((m) => { const a = m.geometry.attributes.position; for (let i = 0; i < a.count; i += 2) { v.fromBufferAttribute(a, i); if (best - v.dot(d) < lim && v.distanceTo(out) < size(p).length() * .16) { mid.add(v); n++; } } }); return n ? mid.divideScalar(n).addScaledVector(d, best - mid.dot(d)) : out;
  }
  async function fixStart(steps, spec) { F.on = true; F.steps = steps; F.spec = spec; F.k = -1; apply(spec); C.pieces.forEach((p) => { p.off = p.offTo = 0; p.isNew = false; p.pop = 0; }); if (!F.tools) load('_tools').then((g) => { F.tools = {}; g.scene.children.forEach((n) => { F.tools[n.userData.label] = n; }); if (F.want) tool(...F.want); }).catch(() => {}); }
  function tool(name, p) {
    if (F.tool) { scene.remove(F.tool.g); F.tool = null; } F.want = name ? [name, p] : null; if (!name || !F.tools || !F.tools[name] || !p) return;
    const g = new THREE.Group(), inner = new THREE.Group(); F.tools[name].traverse((o) => { if (o.isMesh) { const m = new THREE.Mesh(o.geometry, makeMat(o.material.name.replace(/\.\d+$/, ''))); if (!o.geometry.attributes.color) m.material.vertexColors = false; m.castShadow = true; m.raycast = () => {}; inner.add(m); } }); g.add(inner); scene.add(g);
    const len = 230, k = THREE.MathUtils.clamp(C.dim.length() * .5 / len, .12, 4); F.tool = { g, inner, p, name, at: tip(p), dir: lead(p), k, t: 0, mo: F.tools[name].userData.note || 'turn' };
  }
  function fixTo(k) { // state of every piece after step k
    F.k = k; const st = C.pieces.map(() => ({ off: 0, n: false })); let hl = [], tl = null, fresh = [];
    F.steps.slice(0, k + 1).forEach((s, i) => { const last = i === k; if (last) { hl = []; tl = null; } (s.a || []).forEach(([op, list, nm]) => { const L = list === 'all' ? C.pieces.map((_, j) => j) : list; if (op === '-') L.forEach((j) => { if (st[j]) st[j].off = 1; }); if (op === '+') L.forEach((j) => { if (st[j]) st[j].off = 0; }); if (op === '*') { L.forEach((j) => { if (st[j]) st[j].n = true; }); if (last) fresh = L; } if (last && op !== '!') hl.push(...(list === 'all' ? [] : L)); if (last && op === '!') tl = [nm, C.pieces[L[0]]]; }); });
    F.hl = new Set(hl); C.pieces.forEach((p, i) => { const s = st[i]; p.offTo = s.off; if (s.n !== !!p.isNew || (fresh.includes(i))) { p.isNew = s.n; p.pop = s.n && fresh.includes(i) ? 1 : 0; } });
    const nw = new Set(C.pieces.filter((p) => p.isNew).map((p) => p.i)); const key = [...nw].join(); if (key !== F.key) { F.key = key; const keep = parse(F.spec).length ? F.spec.split(';').map((s) => { const [w, ...r] = s.trim().split(/\s+/); if (!w) return ''; const L = (w === '*' ? C.pieces.map((_, i) => i + 1) : w.split(',').map(Number)).filter((n) => !nw.has(n - 1)); return L.length ? [L.join(','), ...r].join(' ') : ''; }).filter(Boolean).join(';') : ''; const sv = C.pieces.map((p) => [p.off, p.offTo, p.isNew, p.pop]); apply(k >= F.steps.length - 1 && nw.size ? '' : keep); C.pieces.forEach((p, i) => { [p.off, p.offTo, p.isNew, p.pop] = sv[i]; }); }
    tool(...(tl || [])); return F.hl;
  }
  function fixEnd() { F.on = false; F.key = null; tool(); C.pieces.forEach((p) => { p.off = p.offTo = 0; p.isNew = false; p.pop = 0; }); }

  const q1 = new THREE.Quaternion(), up = new THREE.Vector3(0, 0, 1), GREEN = new THREE.Color('#37c26b'), AMB = new THREE.Color('#E9A33A');
  function tick(dt) {
    B.t += dt; const unit = unitOf();
    C.pieces.forEach((p) => {
      const g = p.group; if (F.on) { p.off += (p.offTo - p.off) * Math.min(1, dt * 4.5); if (p.pop > 0) p.pop = Math.max(0, p.pop - dt * .85); const e = p.pop > 0 ? 1 - Math.pow(1 - p.pop, 2) : 0; const d = p.ex.lengthSq() > 1 ? p.ex.clone().multiplyScalar(1.12) : new THREE.Vector3(0, C.dim.y * .8, 0); g.position.copy(d).multiplyScalar(p.off).addScaledVector(lead(p), e * C.dim.length() * .75);
        const h = F.hl?.has(p.i), a = .5 + .5 * Math.sin(B.t * 4.2); p.meshes.forEach((m) => { const u = m.material.userData; if (h && !p.dimmed) { m.material.emissive.copy(p.isNew ? GREEN : AMB); m.material.emissiveIntensity = .1 + .17 * a; } else if (C.sel < 0) { m.material.emissive.copy(u.em); m.material.emissiveIntensity = u.ei; } }); }
      g.quaternion.identity(); (p.mv || []).forEach((m) => { const T = B.t; if (m.k === 'shift') g.position.add(v0.set(...(m.v || [0, 0, 0])).multiplyScalar(m.S)); else { let a = 0; if (m.k === 'tilt') a = m.a; else if (m.k === 'wobble') a = m.a * Math.sin(T * 7 + m.ph); else if (m.k === 'spin') a = T * m.a * 57.3; if (a) { q1.setFromAxisAngle(m.ax, a * Math.PI / 180); g.quaternion.premultiply(q1); g.position.add(m.c.clone().sub(m.c.clone().applyQuaternion(q1))); } if (m.k === 'shake' || m.k === 'rattle') g.position.addScaledVector(m.ax, m.S * m.a * (m.k === 'shake' ? Math.sin(T * 38 + m.ph) : Math.sin(T * 61) * (Math.sin(T * 5.1) > .1 ? 1 : 0))); } });
    });
    B.fx.forEach((f) => f.tick(dt, f.p.group.visible && (!F.on || f.p.offTo === 0 || true)));
    const t = F.tool; if (t) { t.t += dt; const come = Math.min(1, t.t / .5), e = 1 - Math.pow(1 - come, 3); t.p.group.updateWorldMatrix(true, false); const at = t.p.group.localToWorld(t.at.clone()); t.g.position.copy(at).addScaledVector(t.dir, (1 - e) * 2.5); t.g.quaternion.setFromUnitVectors(up, t.dir); t.g.scale.setScalar(t.k * unit); const s = t.t; const I = t.inner; I.rotation.set(0, 0, 0); I.position.set(0, 0, 0);
      if (t.mo === 'turn') I.rotation.z = (t.name === 'driver' ? -s * 5 : -Math.abs(((s * .8) % 2) - 1) * 1.1 + .55); else if (t.mo === 'pry') I.rotation.x = .28 * Math.sin(s * 3); else if (t.mo === 'tap') { I.position.z = 60 * Math.abs(Math.sin(s * 4)); } else if (t.mo === 'sweep') I.position.x = 34 * Math.sin(s * 6); else if (t.mo === 'hold') I.rotation.y = .1 * Math.sin(s * 2); else if (t.mo === 'push') I.position.z = 24 + 24 * Math.sin(s * 2.4); }
  }
  return { B, F, apply, clear, fixStart, fixTo, fixEnd, tick };
}
