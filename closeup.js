/* Close-up: shows one real piece of the car on its own, big, in 3D.
   The models live in parts/<id>.js (built by blender/parts, packed by tools/pack_parts.mjs) and load one at a time.
   Units inside a part file: millimetres. */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { initBroken } from './broken.js';

/* name: [color, metalness, roughness, grain size mm, grain depth, extras] */
const MAT = {
  woodHandle: ['#b88a54', 0, .55, 1.2, .1], blueCloth: ['#3f6fae', 0, .98, 1.4, .6], lcd: ['#a9b89f', 0, .3, 0, 0],
  pane: ['#8fa9a5', 0, .04, 0, 0, { opacity: .13, env: .3 }], ghostPlastic: ['#8b9299', 0, .4, 0, 0, { opacity: .3, env: .5 }],
  whitePaint: ['#e8eaec', 0, .5, 0, 0], yellowFoam: ['#d9c27a', 0, .97, 1.6, .5], print: ['#23262a', 0, .7, 0, 0],
  machined: ['#d3d6d9', 1, .28, .5, .05], bearingSteel: ['#aeb5bb', 1, .18, 0, 0], chrome: ['#e8ecef', 1, .07, 0, 0], steel: ['#b4babf', 1, .34, .5, .06], stainless: ['#b4b5b3', 1, .3, .8, .05],
  forged: ['#a0a5a9', .95, .46, 1.1, .16], castSteel: ['#94999d', .88, .53, 1.3, .28], castIron: ['#686c70', .8, .58, 1.3, .32], castAlu: ['#b7bcc0', .92, .45, .9, .22], pistonAlu: ['#bfc3c7', .95, .36, .5, .06], castAluDark: ['#8d9296', .9, .52, 1.1, .26], dieCast: ['#bfc3c6', .95, .38, 1.6, .1],
  zinc: ['#ccd3d8', 1, .3, .6, .06], zincYellow: ['#b9a469', .95, .36, .6, .08], blackZinc: ['#3a3d41', .85, .42, .6, .08], darkSteel: ['#484d52', .85, .45, .9, .16], springBlack: ['#25282b', .25, .42, .8, .06], eCoat: ['#24272b', .3, .42, 1.4, .1], blackPaint: ['#202327', .25, .34, 1.6, .06],
  brass: ['#c09a4c', 1, .3, .6, .06], copper: ['#b4683f', 1, .34, .5, .05], enamel: ['#8a3417', .55, .33, 0, 0], gold: ['#d8b25a', 1, .22, 0, 0], lead: ['#6d7175', .8, .6, 1, .2],
  exhaustSteel: ['#a69c90', 1, .37, 1.2, .08], heatBlue: ['#918a8d', 1, .34, 1.2, .08], rusty: ['#77604f', .55, .74, .9, .35], aluminized: ['#a2a6a8', .95, .42, .7, .12], shieldAlu: ['#c4c7c9', 1, .33, 1.6, .05],
  blackPlastic: ['#26292d', 0, .56, .7, .16], glossPlastic: ['#121416', 0, .22, 0, 0], nylonBlack: ['#26292d', 0, .44, .9, .08], greyPlastic: ['#7b8085', 0, .55, .7, .12], darkGrey: ['#3a3e42', 0, .55, .7, .12], whitePlastic: ['#e6e5df', 0, .45, .8, .06], natural: ['#dcd8c4', 0, .42, 1.2, .05], beige: ['#cfbf91', 0, .5, .8, .08],
  cageBrown: ['#7a4a22', 0, .5, .6, .06], magnetBrown: ['#4a3126', .1, .6, .4, .1], rubber: ['#1f2123', 0, .78, .8, .14], softRubber: ['#1f2022', 0, .66, 1.1, .08], tire: ['#1a1b1d', 0, .86, 1.2, .25], silicone: ['#c4502e', 0, .5, 0, 0], greenSeal: ['#1f7a4c', 0, .45, 0, 0], blueSeal: ['#2456a8', 0, .45, 0, 0], foam: ['#2b2c2e', 0, 1, 1.4, .8],
  bluePlastic: ['#1f64c8', 0, .42, .8, .06], redPlastic: ['#b8231d', 0, .42, .8, .06], yellowPlastic: ['#f0b91a', 0, .42, .8, .06], greenPlastic: ['#2f8f4e', 0, .45, .8, .06], orangePlastic: ['#df6a1c', 0, .45, 0, 0], grayRubber: ['#4a4d50', 0, .7, .8, .1],
  filterBlue: ['#174a92', .35, .3, 0, 0, { clearcoat: .7 }], paper: ['#d9c792', 0, .93, .5, .3], paperWhite: ['#eeede7', 0, .95, .4, .3], cardboard: ['#a98a5c', 0, .9, .6, .3], label: ['#f2f2ee', 0, .5, 0, 0], labelYellow: ['#f0c81e', 0, .5, 0, 0], ink: ['#15171a', 0, .5, 0, 0], inkWhite: ['#eceeef', 0, .45, 0, 0], inkBlue: ['#2d6fb7', 0, .45, 0, 0], inkRed: ['#c22b22', 0, .5, 0, 0],
  ceramic: ['#f0efea', 0, .16, 0, 0, { clearcoat: .8 }], graphite: ['#2a2c2f', .3, .6, .4, .2], honeycomb: ['#b3a78f', 0, .85, 1.2, .25], friction: ['#4b4641', .15, .9, .7, .7], clutch: ['#5a4630', 0, .9, .6, .5], magnet: ['#3b3e42', .4, .55, .7, .15],
  paint: ['#223e79', .55, .3, 0, 0, { clearcoat: 1, clearcoatRoughness: .04 }], primer: ['#7d868d', .2, .6, 1.2, .06], paintInner: ['#1c3260', .35, .5, 0, 0], galv: ['#aab0b4', .9, .42, 2.5, .08], rim: ['#7e848d', .85, .3, 0, 0, { clearcoat: .5, clearcoatRoughness: .2 }],
  glass: ['#9fb8b4', 0, .03, 0, 0, { opacity: .24, clearcoat: 1 }], glassDark: ['#0d1513', 0, .05, 0, 0, { opacity: .72, clearcoat: 1 }], glassEdge: ['#1d4a40', 0, .1, 0, 0, { opacity: .8 }], lens: ['#ffffff', 0, .02, 0, 0, { opacity: .13, clearcoat: 1 }], redLens: ['#a00612', 0, .06, 0, 0, { opacity: .72, clearcoat: 1 }], redSolid: ['#8a0a12', .1, .22, 0, 0, { clearcoat: 1 }], amberLens: ['#e06a08', 0, .08, 0, 0, { opacity: .8, clearcoat: 1 }], clearPlastic: ['#e8ecec', 0, .12, 0, 0, { opacity: .34, clearcoat: .6 }], mirror: ['#dfe5ea', 1, .02, 0, 0],
  tank: ['#e4e5d6', 0, .4, 1.2, .04, { opacity: .66 }], coolant: ['#2f9c6a', 0, .12, 0, 0, { opacity: .78 }], brakeFluid: ['#c58b2a', 0, .1, 0, 0, { opacity: .7 }], washerFluid: ['#2f7fd6', 0, .1, 0, 0, { opacity: .7 }], fuel: ['#d8a93a', 0, .1, 0, 0, { opacity: .6 }], electrolyte: ['#b8cfd6', 0, .1, 0, 0, { opacity: .5 }],
  fabric: ['#6f6e6c', 0, .97, .8, .55], fabricInsert: ['#848280', 0, .97, 1.2, .75], leather: ['#191b1d', 0, .6, 1.4, .35], dashBlack: ['#1b1d1f', 0, .78, 1.1, .3], dashGrey: ['#66676a', 0, .74, 1.1, .25], silverTrim: ['#aeb2b6', .8, .34, 0, 0], piano: ['#0a0b0c', 0, .16, 0, 0, { env: .45 }], carpet: ['#232426', 0, 1, 1, 1],
  led: ['#ffffff', 0, .3, 0, 0, { emissive: '#dfe9ff', ei: 1.5 }], screen: ['#0b1520', 0, .12, 0, 0, { emissive: '#1c4d7c', ei: .7, clearcoat: 1 }], screenText: ['#cfe8ff', 0, .4, 0, 0, { emissive: '#a9d3ff', ei: 1.2 }], pcb: ['#1c5a38', .1, .5, 0, 0], tape: ['#202124', 0, .7, .8, .3], loom: ['#1a1b1d', 0, .6, 0, 0],
  wireRed: ['#b3261e', 0, .45, 0, 0], wireBlue: ['#2a55a8', 0, .45, 0, 0], wireYellow: ['#e3b520', 0, .45, 0, 0], wireGreen: ['#2f7d43', 0, .45, 0, 0], wireWhite: ['#dcdcd8', 0, .45, 0, 0], wireBrown: ['#6b4327', 0, .45, 0, 0], wireBlack: ['#1b1c1e', 0, .45, 0, 0]
};
const CUTS = ['#c9d3dc', '#dcc9a8', '#b8cfc4', '#d9bdb2', '#c6c2de', '#d8d6b4', '#b9cbe0', '#e0c4cf']; // faint tints so neighbouring cut faces read apart
const ACCENT = new THREE.Color('#E9A33A');

/* Fine casting / moulding grain as a bump computed from the piece's own position: no texture seams, fades out with distance. */
function grain(m, size, depth) {
  m.onBeforeCompile = (s) => {
    s.uniforms.gS = { value: 1.7 / Math.max(size, .01) }; s.uniforms.gD = { value: depth };
    s.vertexShader = 'varying vec3 vMM;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvMM = position;');
    s.fragmentShader = `varying vec3 vMM; uniform float gS, gD; uniform mat3 normalMatrix;
      float gh(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
      float gn(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f);
        return mix(mix(mix(gh(i), gh(i + vec3(1,0,0)), f.x), mix(gh(i + vec3(0,1,0)), gh(i + vec3(1,1,0)), f.x), f.y),
                   mix(mix(gh(i + vec3(0,0,1)), gh(i + vec3(1,0,1)), f.x), mix(gh(i + vec3(0,1,1)), gh(i + vec3(1,1,1)), f.x), f.y), f.z); }\n` + s.fragmentShader
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor *= .9 + .22 * gn(vMM * gS * .12);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        { vec3 q = vMM * gS; float fw = max(length(dFdx(q)), length(dFdy(q))); float a = gD * (1. - smoothstep(.35, 1.1, fw));
          if (a > .002) { float n0 = gn(q); vec3 g = vec3(gn(q + vec3(.35,0,0)), gn(q + vec3(0,.35,0)), gn(q + vec3(0,0,.35))) - n0;
            normal = normalize(normal - a * .11 * (normalMatrix * g)); } }`);
  };
  m.customProgramCacheKey = () => 'grain';
}
function makeMat(name) {
  const d = MAT[name] || (console.warn('close-up: no material', name), MAT.steel); const [color, metalness, roughness, gs, gd, x = {}] = d;
  const phys = x.clearcoat !== undefined || x.opacity !== undefined;
  const m = new (phys ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial)({ color, metalness, roughness, vertexColors: true, side: x.opacity ? THREE.DoubleSide : THREE.FrontSide });
  if (x.clearcoat) { m.clearcoat = x.clearcoat; m.clearcoatRoughness = x.clearcoatRoughness ?? .05; }
  if (x.opacity) { m.transparent = true; m.opacity = x.opacity; m.depthWrite = false; }
  if (x.emissive) { m.emissive.set(x.emissive); m.emissiveIntensity = x.ei; }
  if (x.env) m.envMapIntensity = x.env;
  if (gs) grain(m, gs, gd);
  m.userData = { grain: !!gs, op: m.opacity, tr: m.transparent, em: m.emissive.clone(), ei: m.emissiveIntensity, name };
  return m;
}

/* Product-photo light: a big overhead softbox, two side strips and dark gaps between them, so metal reads as metal. */
function studioScene(dark) {
  const s = new THREE.Scene(); const b = dark ? .08 : .2;
  s.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.MeshBasicMaterial({ side: THREE.BackSide, color: new THREE.Color(b, b * 1.02, b * 1.06) })));
  const panel = (w, h, I, p, tint = [1, 1, 1]) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, color: new THREE.Color(I * tint[0], I * tint[1], I * tint[2]) })); m.position.set(...p); m.lookAt(0, 0, 0); s.add(m); };
  panel(20, 14, 9, [-7, 24, 10]); panel(8, 30, 5.5, [-27, 6, 8], [1, .97, .92]); panel(5, 30, 9, [25, 8, -8], [.92, .96, 1]); panel(14, 5, 3.4, [12, 10, 26]); panel(30, 5, 4, [0, 12, -27]); panel(3, 24, 5, [-13, 4, 27]);
  panel(60, 60, dark ? .08 : .34, [0, -22, 0]); return s;
}

export function initCloseup(ctx) {
  const { renderer, stage, canvas, decoder, base = 'parts/' } = ctx;
  const scene = new THREE.Scene(), root = new THREE.Group(); scene.add(root);
  const camera = new THREE.PerspectiveCamera(28, 1, .05, 400); const controls = new OrbitControls(camera, canvas);
  controls.enabled = false; controls.enableDamping = true; controls.dampingFactor = .08; controls.minDistance = 3; controls.maxDistance = 90; controls.autoRotateSpeed = 1.1;
  const key = new THREE.DirectionalLight(0xffffff, 1.5); key.position.set(-7, 15, 9); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0004; key.shadow.normalBias = .02; key.shadow.radius = 5;
  scene.add(key, key.target, new THREE.HemisphereLight(0xffffff, 0x4a4f57, .35));
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.ShadowMaterial({ opacity: .26 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const target = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4, stencilBuffer: true });
  const composer = new EffectComposer(renderer, target); composer.addPass(new RenderPass(scene, camera)); composer.addPass(new OutputPass());
  const C = { open: false, id: null, meta: null, pieces: [], v: 0, sel: -1, apart: 0, apartTo: 0, cut: false, cutPos: 0, spin: true, ready: false, err: null };
  const plane = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 0); const cache = new Map(), waiting = new Map(); let env = null, envDark = null, saved = null, unit = 1;

  const vw = () => ({ ...(C.meta?.view || {}), ...(C.meta?.view?.v?.[C.v] || {}), ...(C.vo || {}) }); // camera and cut settings, some per variant

  /* ── loading ── */
  window.__piece = (id, b64) => { const w = waiting.get(id); if (w) w.ok(Uint8Array.from(atob(b64), (c) => c.charCodeAt(0)).buffer); };
  let loaderP = null;
  const loader = () => loaderP ||= (async () => { const dl = new DRACOLoader().setDecoderPath('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/draco/gltf/'); if (decoder) dl._loadLibrary = async (n, t) => t === 'arraybuffer' ? Uint8Array.from(atob(decoder[n]), (c) => c.charCodeAt(0)).buffer : decoder[n]; return new GLTFLoader().setDRACOLoader(dl); })();
  function load(id) {
    if (cache.has(id)) return cache.get(id);
    const p = Promise.resolve(ctx.ready).then(() => new Promise((ok, no) => { waiting.set(id, { ok }); const s = document.createElement('script'); s.src = ctx.url ? ctx.url(base + id + '.js') : base + id + '.js'; s.onerror = () => { s.remove(); no(new Error('missing')); }; s.onload = () => s.remove(); document.head.appendChild(s); }))
      .then(async (buf) => { waiting.delete(id); return (await loader()).parseAsync(buf, ''); });
    cache.set(id, p); p.catch(() => cache.delete(id));
    if (cache.size > 12) { const k = cache.keys().next().value; if (k !== id) cache.delete(k); } return p;
  }

  /* ── building the scene for one part ── */
  function clear() { BK?.clear(); root.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } }); root.clear(); C.pieces = []; }
  function build(gltf) {
    clear(); C.meta = gltf.scene.userData; const V = C.v; const box = new THREE.Box3(); const list = [];
    gltf.scene.children.forEach((n) => { if ((n.userData.v || 0) === V || !(C.meta.vars || []).length) list.push(n); });
    list.forEach((n, i) => {
      const g = new THREE.Group(); const p = { i, label: n.userData.label, note: n.userData.note, ex: new THREE.Vector3(...n.userData.ex), vol: n.userData.vol, open: n.userData.open, group: g, meshes: [], caps: [], box: new THREE.Box3() };
      n.traverse((o) => { if (!o.isMesh) return; const m = makeMat(o.material.name.replace(/\.\d+$/, '')); const me = new THREE.Mesh(o.geometry.clone(), m); if (!me.geometry.attributes.color) m.vertexColors = false; me.castShadow = !m.transparent; me.receiveShadow = !m.transparent; me.userData.i = i; me.geometry.computeBoundingBox(); p.box.union(me.geometry.boundingBox); g.add(me); p.meshes.push(me); });
      box.union(p.box); root.add(g); C.pieces.push(p);
    });
    const size = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3()); C.dim = size; unit = 10 / size.length(); C.center = c; root.scale.setScalar(unit); root.position.copy(c).multiplyScalar(-unit);
    // how far the pieces travel when taken apart
    const b2 = new THREE.Box3(), t = new THREE.Vector3(); C.pieces.forEach((p) => { b2.union(p.box.clone().translate(p.ex)); }); C.bigC = b2.getCenter(new THREE.Vector3()); C.bigDim = b2.getSize(new THREE.Vector3()); C.big = C.bigDim.length() / size.length(); C.bigMin = (b2.min.y - c.y) * unit; C.min = (box.min.y - c.y) * unit;
    BK.fixEnd(); C.faulty = null; C.vo = null; resize(); buildCaps(); setCut(false); C.apart = C.apartTo = 0; select(-1); frameUp(true);
  }

  /* Cut open: slice the piece with a plane and fill the cut faces, using the stencil buffer. */
  const capGeo = new THREE.PlaneGeometry(1, 1);
  function buildCaps() {
    let order = 1; const flat = C.pieces.flatMap((p) => p.meshes.map((m) => ({ p, m }))).sort((a, b) => b.p.vol - a.p.vol);
    C.caps = []; if (vw().open) return;
    for (const { p, m } of flat) {
      if (m.material.transparent || p.open) continue;
      const sm = (side, op) => { const x = new THREE.MeshBasicMaterial({ side, depthWrite: false, depthTest: false, colorWrite: false, stencilWrite: true, stencilFunc: THREE.AlwaysStencilFunc, stencilFail: op, stencilZFail: op, stencilZPass: op, clippingPlanes: [plane] }); const me = new THREE.Mesh(m.geometry, x); me.renderOrder = order; me.visible = false; me.raycast = () => {}; p.group.add(me); return me; };
      const a = sm(THREE.BackSide, THREE.IncrementWrapStencilOp), b = sm(THREE.FrontSide, THREE.DecrementWrapStencilOp);
      const src = m.material, cm = new THREE.MeshStandardMaterial({ color: src.color.clone().lerp(new THREE.Color(CUTS[p.i % CUTS.length]), src.metalness > .5 ? .3 : .1).multiplyScalar(.84), metalness: src.metalness * .3, roughness: Math.max(.45, src.roughness), side: THREE.DoubleSide, stencilWrite: true, stencilRef: 0, stencilFunc: THREE.NotEqualStencilFunc, stencilFail: THREE.ReplaceStencilOp, stencilZFail: THREE.ReplaceStencilOp, stencilZPass: THREE.ReplaceStencilOp });
      cm.userData = { op: 1, tr: false, em: new THREE.Color(0), ei: 1 }; const cap = new THREE.Mesh(capGeo, cm); cap.renderOrder = order + .1; cap.visible = false; cap.userData.i = p.i; cap.raycast = () => {}; scene.add(cap); order += 1;
      C.caps.push({ a, b, cap, p }); p.caps.push(cap);
    }
  }
  function dropCaps() { (C.caps || []).forEach((k) => { scene.remove(k.cap); k.cap.material.dispose(); }); C.caps = []; }
  const AX = { x: [1, 0, 0], y: [0, 1, 0], z: [0, 0, 1], '-x': [-1, 0, 0], '-y': [0, -1, 0], '-z': [0, 0, -1] };
  function setCut(on) {
    C.cut = on; const ax = vw().cut || 'x', n = new THREE.Vector3(...AX[ax]);
    if (ax.length === 1 && ax === 'x' && Math.sin(THREE.MathUtils.degToRad(vw().az ?? 35)) < 0) n.negate(); // open the side that faces you
    if (ax === 'z' && Math.cos(THREE.MathUtils.degToRad(vw().az ?? 35)) < 0) n.negate(); plane.normal.copy(n).negate(); C.cutN = n; cutTo(C.cutPos);
    C.pieces.forEach((p) => p.meshes.forEach((m) => { m.material.clippingPlanes = on ? [plane] : null; m.material.clipShadows = on; if (!m.material.userData.tr) m.material.side = p.open || p.dmg || (on && !C.caps.length) ? THREE.DoubleSide : THREE.FrontSide; m.material.needsUpdate = true; }));
    (C.caps || []).forEach((k) => { k.a.visible = k.b.visible = k.cap.visible = on; });
  }
  function cutTo(v) { // -1..1 across the piece
    C.cutPos = v; if (!C.dim) return; const n = C.cutN || new THREE.Vector3(1, 0, 0); const half = Math.abs(n.dot(C.dim)) * unit / 2; const d = v * half * .98; plane.constant = d + 1e-4;
    (C.caps || []).forEach((k) => { k.cap.position.copy(n).multiplyScalar(d); k.cap.lookAt(k.cap.position.clone().add(n)); k.cap.scale.setScalar(80); });
  }

  /* ── camera ── */
  const pad = () => ctx.pad?.() || [0, 0]; // px covered by the title and the buttons
  // Distance that keeps the whole piece in view while it turns: its swept width and its height, seen from this elevation.
  function fit(d, el) {
    const [pt, pb] = pad(), H = stage.clientHeight, v = Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2), h = v * camera.aspect, w = Math.hypot(d.x, d.z) / 2 * unit, y = d.y / 2 * unit, e = Math.abs(el), f = vw().fit || 1;
    const low = H / Math.max(120, H - pt - pb) * 1.04; return Math.max(w * f / h, (y * Math.cos(e) + w * Math.sin(e) * .8) * f * low / v) + w * .6;
  }
  let tween = null;
  function frameUp(now) {
    const w = vw(), az = THREE.MathUtils.degToRad(w.az ?? 35), el = THREE.MathUtils.degToRad(w.el ?? 24); const d = fit(C.dim, el); const pos = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(d);
    if (now) { camera.position.copy(pos).multiplyScalar(1.12); controls.target.set(0, 0, 0); } tween = { p0: camera.position.clone(), t0: controls.target.clone(), p1: pos, t1: new THREE.Vector3(), t: 0 };
  }
  function look(v = C.apartTo) { // go to this part's (or this fault's) best side, taken apart by v
    const w = vw(), az = THREE.MathUtils.degToRad(w.az ?? 35), el = THREE.MathUtils.degToRad(w.el ?? 24); C.apartTo = v; const t = C.bigC.clone().sub(C.center).multiplyScalar(unit * v), dir = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)); tween = { p0: camera.position.clone(), t0: controls.target.clone(), p1: t.clone().addScaledVector(dir, fit(C.dim.clone().lerp(C.bigDim, v), el)), t1: t, t: 0, orbit: true };
  }
  function apartTo(v) {
    C.apartTo = v; const t = C.bigC.clone().sub(C.center).multiplyScalar(unit * v); const dir = camera.position.clone().sub(controls.target).normalize();
    tween = { p0: camera.position.clone(), t0: controls.target.clone(), p1: t.clone().addScaledVector(dir, fit(C.dim.clone().lerp(C.bigDim, v), Math.asin(dir.y))), t1: t, t: 0 };
  }

  const BK = initBroken({ scene, root, C, makeMat, load, unitOf: () => unit, floorY: () => floor.position.y });
  C.faulty = null;
  function showFault(spec, vo) { C.vo = vo || null; C.faulty = spec || null; BK.fixEnd(); BK.apply(spec); setCut(C.cut); select(-1); ctx.onChange?.('fault'); }

  // During a fix: keep whatever is off and on in view.
  function fixFrame() {
    const b = new THREE.Box3(); C.pieces.forEach((p) => { const d = p.ex.lengthSq() > 1 ? p.ex.clone().multiplyScalar(1.12) : new THREE.Vector3(0, C.dim.y * .8, 0); b.union(p.box.clone().translate(d.multiplyScalar(p.offTo || 0))); });
    const c = b.getCenter(new THREE.Vector3()).sub(C.center).multiplyScalar(unit), dim = b.getSize(new THREE.Vector3()), dir = camera.position.clone().sub(controls.target).normalize(); C.fixDim = dim; tween = { p0: camera.position.clone(), t0: controls.target.clone(), p1: c.clone().addScaledVector(dir, fit(dim, Math.asin(dir.y)) * 1.08), t1: c, t: 0 };
  }

  /* ── selection ── */
  function select(i) {
    C.sel = i; C.pieces.forEach((p) => { const dim = i >= 0 && p.i !== i; [...p.meshes, ...p.caps].forEach((m, k) => { const a = m.material, u = a.userData; a.transparent = u.tr || dim; a.opacity = dim ? u.op * .13 : u.op; a.depthWrite = !a.transparent; if (p.i === i) { a.emissive.copy(ACCENT); a.emissiveIntensity = .22; } else { a.emissive.copy(u.em); a.emissiveIntensity = u.ei; } a.needsUpdate = true; if (k < p.meshes.length) m.castShadow = !a.transparent; }); });
    ctx.onChange?.();
  }
  const ray = new THREE.Raycaster(); let down = null;
  canvas.addEventListener('pointerdown', (e) => { if (C.open) { down = [e.clientX, e.clientY]; C.spin = false; ctx.onChange?.('spin'); } });
  canvas.addEventListener('pointerup', (e) => {
    if (!C.open || !down) return; const d = Math.hypot(e.clientX - down[0], e.clientY - down[1]); down = null; if (d > 6) return; const r = canvas.getBoundingClientRect();
    ray.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), camera);
    const hit = ray.intersectObjects(C.pieces.flatMap((p) => p.meshes), false).find((h) => !C.cut || plane.distanceToPoint(h.point) > -1e-3); const i = hit ? hit.object.userData.i : -1; select(i === C.sel ? -1 : i);
  });

  /* ── open and close ── */
  async function open(id, v = 0) {
    if (!C.open) saved = { tone: renderer.toneMapping, exp: renderer.toneMappingExposure, clip: renderer.localClippingEnabled };
    C.open = true; C.id = id; C.v = v; C.ready = false; C.err = null; C.spin = !matchMedia('(prefers-reduced-motion: reduce)').matches; dropCaps(); clear(); C.meta = null; controls.enabled = true; resize(); ctx.onChange?.('open');
    try { const g = await load(id); if (!C.open || C.id !== id || C.v !== v) return; build(g); C.ready = true; } catch (e) { if (C.id !== id) return; console.warn('close-up', id, e); C.err = e.message; }
    ctx.onChange?.('ready');
  }
  function close() { if (!C.open && !C.paused) return; C.paused = false; BK.fixEnd(); C.open = false; C.id = null; C.sel = -1; controls.enabled = false; dropCaps(); clear(); renderer.toneMapping = saved.tone; renderer.toneMappingExposure = saved.exp; renderer.localClippingEnabled = saved.clip; ctx.onChange?.('close'); }
  function resize() { const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return; composer.setPixelRatio(renderer.getPixelRatio()); composer.setSize(w, h); camera.aspect = w / h; const [pt, pb] = pad(); camera.setViewOffset(w, h, 0, (pb - pt) / 2, w, h); camera.updateProjectionMatrix(); if (C.ready && !tween) { const d = camera.position.clone().sub(controls.target), need = fit(C.dim.clone().lerp(C.bigDim, C.apart), Math.asin(d.y / d.length())); if (d.length() < need) camera.position.copy(controls.target).addScaledVector(d.normalize(), need); } }
  let night = null;
  function theme(dark, bg) { // black parts need a lighter backdrop than the page's own dark one
    if (dark && !night) { const c = document.createElement('canvas'); c.width = 4; c.height = 256; const g = c.getContext('2d'), l = g.createLinearGradient(0, 0, 0, 256); l.addColorStop(0, '#39434e'); l.addColorStop(.55, '#5d6975'); l.addColorStop(1, '#333c46'); g.fillStyle = l; g.fillRect(0, 0, 4, 256); night = new THREE.CanvasTexture(c); night.colorSpace = THREE.SRGBColorSpace; }
    scene.background = dark ? night : bg; if (envDark === dark) return; envDark = dark; const pm = new THREE.PMREMGenerator(renderer), s = studioScene(dark); env?.dispose(); env = pm.fromScene(s, .018); scene.environment = env.texture; pm.dispose(); s.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); }); floor.material.opacity = dark ? .45 : .24;
  }
  // Leave the piece as it is and hand the stage back to the car for a step, then come back to it.
  function pause() { if (!C.open) return; C.open = false; C.paused = true; controls.enabled = false; renderer.toneMapping = saved.tone; renderer.toneMappingExposure = saved.exp; renderer.localClippingEnabled = saved.clip; }
  function resume() { if (!C.paused) return; saved = { tone: renderer.toneMapping, exp: renderer.toneMappingExposure, clip: renderer.localClippingEnabled }; C.open = true; C.paused = false; controls.enabled = true; resize(); }
  const mid = new THREE.Vector3();
  function pins() { // screen spot of every piece, for the numbered markers
    return C.pieces.map((p) => { p.box.getCenter(mid).applyMatrix4(p.group.matrixWorld).project(camera); return { i: p.i, x: (mid.x + 1) / 2 * stage.clientWidth, y: (1 - mid.y) / 2 * stage.clientHeight, on: mid.z < 1 }; });
  }
  function frame(dt) {
    renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.06; renderer.localClippingEnabled = true;
    C.apart += (C.apartTo - C.apart) * Math.min(1, dt * 7); if (Math.abs(C.apart - C.apartTo) < .001) C.apart = C.apartTo;
    if (!BK.F.on) C.pieces.forEach((p) => p.group.position.copy(p.ex).multiplyScalar(C.apart)); BK.tick(dt);
    if (tween) { tween.t = Math.min(1, tween.t + dt / .7); const e = 1 - Math.pow(1 - tween.t, 3); controls.target.lerpVectors(tween.t0, tween.t1, e); if (tween.orbit) { const a = new THREE.Spherical().setFromVector3(tween.p0.clone().sub(tween.t0)), b = new THREE.Spherical().setFromVector3(tween.p1.clone().sub(tween.t1)); let d = b.theta - a.theta; d -= Math.round(d / (2 * Math.PI)) * 2 * Math.PI; camera.position.setFromSpherical(new THREE.Spherical(a.radius + (b.radius - a.radius) * e, a.phi + (b.phi - a.phi) * e, a.theta + d * e)).add(controls.target); } else camera.position.lerpVectors(tween.p0, tween.p1, e); if (tween.t >= 1) tween = null; }
    controls.autoRotate = C.spin && !tween && C.sel < 0; controls.update(dt);
    floor.position.y = (C.min + (C.bigMin - C.min) * C.apart || -4) - .02; floor.visible = camera.position.y > floor.position.y && !vw().nofloor;
    const s = 5.4 * (1 + (Math.max(1, C.big || 1) - 1) * C.apart), sc = key.shadow.camera; key.target.position.copy(controls.target); key.position.set(-7, 15, 9).normalize().multiplyScalar(s * 3).add(controls.target); if (Math.abs(sc.right - s) > .05) { Object.assign(sc, { left: -s, right: s, top: s, bottom: -s, near: .1, far: s * 7 }); sc.updateProjectionMatrix(); }
    composer.render(dt);
  }
  return { C, open, close, frame, resize, theme, select, setCut, cutTo, apartTo, look, frameUp, pins, camera, controls, scene, load, MAT, BK, showFault, fixFrame, pause, resume };
}
