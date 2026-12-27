// Contact sheets of the close-up parts, drawn by the page's own viewer: assembled, taken apart, cut open.
// Usage: node tools/part_sheet.cjs out.jpg id[:variant] [id ...]     SIZE=420 VIEWS=whole,back,apart,cut
const path = require('path'), fs = require('fs'); const root = path.join(__dirname, '..');
const { chromium } = require('playwright'), esbuild = require('esbuild');
(async () => {
  const [, , out, ...ids] = process.argv; const N = +(process.env.SIZE || 420), views = (process.env.VIEWS || 'whole,back,apart,cut').split(',');
  const js = esbuild.buildSync({ stdin: { contents: `import * as THREE from 'three'; import { initCloseup } from './closeup.js'; window.T = THREE; window.init = initCloseup;`, resolveDir: root }, bundle: true, write: false, format: 'iife' }).outputFiles[0].text;
  const d = (n, e) => { const b = fs.readFileSync(path.join(root, 'node_modules/three/examples/jsm/libs/draco/gltf', n)); return e ? b.toString('base64') : b.toString(); };
  const html = path.join(root, '.shots', 'sheet.html'); fs.writeFileSync(html, `<body style="margin:0"><div id="s" style="width:${N}px;height:${N}px"><canvas id="c" style="width:100%;height:100%"></canvas></div><script>window.dec=${JSON.stringify({ 'draco_wasm_wrapper.js': d('draco_wasm_wrapper.js'), 'draco_decoder.wasm': d('draco_decoder.wasm', 1) })}</script><script>${js.replace(/<\/script/g, '<\\/script')}</script>`);
  const b = await chromium.launch({ ...(fs.existsSync('/usr/bin/google-chrome') ? { executablePath: '/usr/bin/google-chrome' } : {}), args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: N, height: N } }); const seen = new Set(); const log = (t) => { t = t.slice(0, 300); if (!seen.has(t) && !/GPU stall|useProgram/.test(t)) { seen.add(t); console.log(t); } };
  p.on('pageerror', (e) => log('ERR ' + e.message)); p.on('console', (m) => ['error', 'warning'].includes(m.type()) && log(m.text()));
  await p.goto('file://' + html);
  const url = await p.evaluate(async ({ ids, views, N }) => {
    const cv = document.getElementById('c'), st = document.getElementById('s'); const r = new T.WebGLRenderer({ canvas: cv, antialias: false }); r.setPixelRatio(1); r.setSize(N, N, false); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap; r.toneMapping = T.ACESFilmicToneMapping;
    const CU = init({ renderer: r, stage: st, canvas: cv, decoder: window.dec, base: '../parts/' }); const dark = false; CU.theme(dark, new T.Color(dark ? '#141b22' : '#cfd6dc'));
    const sheet = document.createElement('canvas'); sheet.width = N * views.length; sheet.height = N * ids.length; const g = sheet.getContext('2d'); let row = 0;
    for (const q of ids) { const [id, v] = q.split(':'); await CU.open(id, +(v || 0)); if (CU.C.err) { g.fillText(id + ' ' + CU.C.err, 10, row * N + 20); row++; continue; } CU.C.spin = false;
      for (let k = 0; k < views.length; k++) { const w = views[k]; CU.setCut(false); CU.C.apart = 0; CU.apartTo(0); CU.frameUp(true); CU.frame(2);
        if (w === 'back') { const c = CU.camera.position.clone(); CU.camera.position.set(-c.x, c.y * .6, -c.z); } if (w === 'under') CU.camera.position.y *= -1.6; if (w === 'top') CU.camera.position.set(.01, CU.camera.position.length(), .4); if (w === 'front') CU.camera.position.set(0, 1, CU.camera.position.length()); if (w === 'close') CU.camera.position.multiplyScalar(.55);
        if (w === 'apart') { CU.apartTo(1); CU.C.apart = 1; } if (w === 'cut') CU.setCut(true);
        CU.frame(2); CU.frame(.01); g.drawImage(cv, k * N, row * N); }
      g.fillStyle = '#c00'; g.font = '14px sans-serif'; g.fillText(q + '  ' + CU.C.pieces.length + 'pc ' + (CU.C.meta.tris / 1000 | 0) + 'k  ' + CU.C.meta.size[CU.C.v].join('x'), 6, row * N + 16); row++; }
    return sheet.toDataURL('image/jpeg', .88);
  }, { ids, views, N });
  fs.writeFileSync(out, Buffer.from(url.split(',')[1], 'base64')); await b.close();
})();
