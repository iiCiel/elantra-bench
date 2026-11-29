// Page close-ups and mesh picking for the Elantra Bench (proof shots, not part of the smoke test).
// Usage: node tests/probe.cjs <out-prefix> <view>[,<view>...] [--pick x,y;x,y...] [--eval file.js] [--w 1400 --h 860]
//   views: named below, or custom "px:py:pz:tx:ty:tz[:fov]" (page units, 1 = 100 mm, car nose toward +z).
//   --pick prints, for each screen point of the LAST view (page px), the first mesh the ray hits:
//   part id, GLB node:material name, material colour. Writes <prefix>-<view>.png for each view.
// Don't run this while tests/smoke.cjs is running (two swiftshader WebGL pages time out).
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..');
const { chromium } = require('playwright');
const args = process.argv.slice(2);
const out = args[0], viewArg = args[1] || 'front34';
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const W = +opt('w', 1400), H = +opt('h', 860);
const VIEWS = {
  front34: [[-35, 8, 32], [0, -1, -12]], front: [[0, 3, 40], [0, 0, 0]], hl: [[-9, 2, 20], [-5, 0.5, 5]],
  hlR: [[9, 2, 20], [5, 0.5, 5]], side: [[-75, 2, -14], [0, 0, -14], 20], rear34: [[-30, 8, -62], [0, -1, -20]],
  rear: [[0, 4, -66], [0, 0, -30]], cowl: [[-22, 14, 8], [-4, 2, -6]], pillar: [[-26, 10, 6], [-7, 4, -6]],
  rglass: [[-18, 14, -48], [0, 6, -26]], mirror: [[-28, 6, 20], [8, 3, -6]], top: [[0, 80, -14], [0, 0, -14.01], 30],
  engine: [[-22, 18, 24], [0, 2, 2]],
};
const types = { '.html': 'text/html', '.js': 'text/javascript', '.glb': 'model/gltf-binary' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/^\/+/, '') || 'index.html'); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  await new Promise((r) => srv.listen(0, '127.0.0.1', r));
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: W, height: H } }); p.on('pageerror', (e) => console.log('pageerror', e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`);
  await p.waitForFunction(() => window.__bench && window.__bench.bodyGLB(), null, { timeout: 60000 }); await wait(4000);
  try { await p.getByRole('button', { name: 'Pause' }).click({ timeout: 3000 }); } catch { }
  if (opt('eval')) { console.log('eval:', await p.evaluate(fs.readFileSync(opt('eval'), 'utf8'))); await wait(800); }
  const views = viewArg.split(',');
  for (const k of views) {
    const v = VIEWS[k] || (() => { const n = k.split(':').map(Number); return [n.slice(0, 3), n.slice(3, 6), n[6]]; })();
    if (v[0]) { await p.evaluate(([pos, t, fov]) => window.__bench.cam(pos, t, fov || 32), v); await wait(1800); }
    const name = VIEWS[k] ? k : 'custom' + views.indexOf(k);
    const clip = W >= 900 ? { x: 17, y: 120, width: 954, height: 660 } : undefined;
    await p.screenshot({ path: `${out}-${name}.png`, clip }); console.log('shot', `${out}-${name}.png`);
  }
  if (opt('pick')) {
    const pts = opt('pick').split(';').map((s) => s.split(',').map(Number));
    const res = await p.evaluate((pts) => {
      const B = window.__bench, T = B.THREE, cr = document.getElementById('c').getBoundingClientRect();
      const shown = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
      const ray = new T.Raycaster(), ndc = new T.Vector2();
      return pts.map(([x, y]) => {
        ndc.set((x - cr.left) / cr.width * 2 - 1, -((y - cr.top) / cr.height) * 2 + 1); ray.setFromCamera(ndc, B.camera);
        const hits = ray.intersectObjects([B.scene], true).filter((h) => shown(h.object)).slice(0, 3);
        return `(${x},${y}) ` + hits.map((h) => `${h.object.userData.partId || '?'}|${h.object.name || '-'}|#${h.object.material && h.object.material.color ? h.object.material.color.getHexString() : '?'}|${h.object.material.transparent ? 'transp' : 'opaque'}|d=${h.distance.toFixed(1)}`).join('  >  ');
      });
    }, pts);
    console.log(res.join('\n'));
  }
  await b.close(); srv.close();
})().catch((e) => { console.error(e); srv.close(); process.exit(1); });
