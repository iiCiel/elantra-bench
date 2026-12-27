// Contact sheet of broken parts.  node tools/fault_sheet.cjs out.jpg id[:variant[:fault]] ...   or  id:v="damage spec"
// Reads the built index.html (run node build.mjs first).  SIZE=420 APART=.6 CHROME=/path/to/chrome
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [, , out, ...list] = process.argv, N = +process.env.SIZE || 420;
  const b = await chromium.launch({ ...(process.env.CHROME ? { executablePath: process.env.CHROME } : {}), args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1000, height: 640 } }); const err = []; p.on('pageerror', (e) => err.push(e.message)); p.on('console', (m) => { if (m.type() === 'error' || /no material/.test(m.text())) err.push(m.text().slice(0, 1500)); });
  await p.goto('file://' + path.resolve('index.html').replace(/\\/g, '/')); await p.waitForFunction(() => window.__bench && __bench.CU, null, { timeout: 120000 }); await p.addStyleTag({ content: '#cu{display:none!important}' });
  const pics = [];
  for (const a of list) {
    const [head, spec] = a.split('='), [id, v = '0', f] = head.split(':');
    const label = await p.evaluate(async ([id, v, f, spec, ap]) => {
      const B = __bench; B.openPiece(id, +v); const t0 = performance.now(); while (!B.CU.C.ready && performance.now() - t0 < 60000) await new Promise((r) => setTimeout(r, 40)); const C = B.CU.C; C.spin = false;
      const F = B.FAULTS && B.FAULTS[id]; const x = F && F.x.filter((q) => (q.v || 0) === +v)[+(f || 0)]; const s = spec ?? (x ? x.d : ''); B.CU.showFault(s, x && x.look3d); B.CU.look(ap ? +ap : (x && x.apart) || 0);
      const t1 = performance.now(); while (performance.now() - t1 < 1700) await new Promise((r) => requestAnimationFrame(r)); return id + (+v ? ':' + v : '') + '  ' + (x ? x.t : s); }, [id, v, f, spec, process.env.APART || 0]);
    const url = await p.evaluate(() => new Promise((ok) => requestAnimationFrame(() => { __bench.CU.frame(0); const c = document.getElementById('c'), k = document.createElement('canvas'), s = Math.min(c.width, c.height); k.width = k.height = 640; k.getContext('2d').drawImage(c, (c.width - s) / 2, (c.height - s) / 2, s, s, 0, 0, 640, 640); ok(k.toDataURL('image/jpeg', .9)); })));
    pics.push([label, url]);
  }
  const cols = Math.min(+process.env.COLS || 4, pics.length); await p.setViewportSize({ width: cols * N, height: Math.ceil(pics.length / cols) * N });
  await p.goto('about:blank'); await p.setContent('<body style="margin:0;background:#fff;font:13px sans-serif">' + pics.map(([l, u]) => `<div style="position:relative;float:left;width:${N}px;height:${N}px"><img src="${u}" width="${N}" height="${N}"><b style="position:absolute;left:6px;top:4px;color:#b00;background:#fffa">${l.replace(/</g, '&lt;')}</b></div>`).join('')); await p.waitForTimeout(300); await p.screenshot({ path: out, type: 'jpeg', quality: 88 });
  [...new Set(err)].forEach((e) => console.log('ERR', e)); await b.close();
})();
