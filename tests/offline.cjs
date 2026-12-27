// What the page downloads: first visit, later visits, no internet, mobile data, a new version. The server counts every byte
// and forbids the browser's own cache, so whatever is not asked for again was really kept by sw.js.
const { chromium } = require('playwright'), http = require('node:http'), fs = require('node:fs'), path = require('node:path'), zlib = require('node:zlib'), crypto = require('node:crypto'), assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..'), types = { '.html': 'text/html', '.js': 'text/javascript' }, swap = new Map(); let log = [];
const server = http.createServer((q, r) => {
  const rel = q.url.split('?')[0].slice(1) || 'index.html'; let b; try { b = swap.get(rel) || fs.readFileSync(path.join(root, rel)); } catch { r.writeHead(404); return r.end(); }
  const z = zlib.gzipSync(b, { level: 1 }); log.push([rel, z.length]); r.writeHead(200, { 'Content-Type': types[path.extname(rel)] || 'application/octet-stream', 'Content-Encoding': 'gzip', 'Cache-Control': 'no-store' }); r.end(z);
});
const took = () => { const l = log; log = []; return { names: l.map((x) => x[0]), mb: l.reduce((s, x) => s + x[1], 0) / 1e6 }; };
const hash = (b) => crypto.createHash('sha256').update(b).digest('hex').slice(0, 12);
(async () => {
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok)); const url = `http://127.0.0.1:${server.address().port}/`;
  const exe = process.env.CHROME, browser = await chromium.launch({ ...(exe ? { executablePath: exe } : {}), args: process.platform === 'win32' ? ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] : ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const pass = (t) => console.log('PASS', t), errors = [];
  const phone = async (cell) => { const c = await browser.newContext({ viewport: { width: 390, height: 780 } }); if (cell) await c.addInitScript(() => Object.defineProperty(navigator, 'connection', { value: { type: 'cellular', saveData: false } })); return c; };
  const open = async (c, q = '') => { const p = await c.newPage(); p.on('pageerror', (e) => errors.push(e.message)); await p.goto(url + q); await p.waitForFunction(() => window.__bench?.bodyGLB(), null, { timeout: 120000 }); return p; };
  const scenery = (p) => p.waitForFunction(() => __bench.scenery(), null, { timeout: 90000 }), kept = (p, f) => p.waitForFunction((f) => __bench.NET.has(f), f, { timeout: 60000 });
  const piece = (p) => p.waitForFunction(() => __bench.CU.C.ready, null, { timeout: 60000 });
  try {
    const sw = fs.readFileSync(path.join(root, 'sw.js'), 'utf8'), KEEP = JSON.parse(sw.match(/KEEP = (\[.*?\])/)[1]);
    assert.equal(sw.match(/PAGE = "(\w+)"/)[1], hash(fs.readFileSync(path.join(root, 'index.html'))), 'run node build.mjs'); for (const k of KEEP) { const [f, h] = k.split('?h='); assert.equal(hash(fs.readFileSync(path.join(root, f))), h, f + ' changed: run node build.mjs'); }
    pass(`sw.js knows the exact ${KEEP.length + 1} files`);

    let c = await phone(), p = await open(c); await scenery(p); await p.evaluate(() => __bench.openPiece('bearings')); await piece(p); await kept(p, 'assets/scenery.js'); await kept(p, 'parts/bearings.js'); const first = took();
    assert.equal(first.names.filter((n) => n === 'assets/scenery.js').length, 1); assert.equal(first.names.filter((n) => n === 'parts/bearings.js').length, 1); pass(`first visit, ${first.mb.toFixed(1)} MB, background and part downloaded once`); await p.close();

    p = await open(c, '?part=bearings'); await piece(p); assert(await p.evaluate(() => __bench.scenery())); await p.waitForTimeout(3000); const again = took();
    assert(again.names.every((n) => n === 'sw.js' || n === 'favicon.ico'), again.names.join()); assert(again.mb < .01); pass(`second visit, ${(again.mb * 1000).toFixed(1)} KB: page, car, background and the part come from the device`); await p.close();

    await c.setOffline(true); p = await open(c, '?part=bearings&broken=1'); await piece(p); assert(await p.evaluate(() => __bench.scenery())); pass('opens with no internet');
    await p.evaluate(() => __bench.openPiece('ac')); await p.waitForFunction(() => __bench.CU.C.err); assert((await p.textContent('#cuLoad')).includes('could not be loaded')); pass('a part never opened says so when offline'); await c.setOffline(false); await p.close(); took();

    // A new version: only the page is downloaded again
    const old = fs.readFileSync(path.join(root, 'index.html'), 'utf8'), next = old.replace('<title>', '<title>v2 '), sw2 = sw.replace(/PAGE = "\w+"/, `PAGE = "${hash(next)}"`); assert.notEqual(next, old);
    swap.set('sw.js', sw2); p = await open(c); await p.waitForTimeout(3000); assert(await p.isHidden('#netPill')); assert(!(await p.title()).startsWith('v2')); await p.close(); assert(took().names.includes('index.html'), 'the update was not tried'); pass('half-updated server: keeps the version it has');
    swap.set('index.html', next); p = await open(c); await p.waitForFunction(() => !document.getElementById('netPill').hidden, null, { timeout: 30000 }); assert((await p.textContent('#netPill')).includes('new version')); const up = took(); assert(!up.names.some((n) => /scenery|parts/.test(n)), up.names.join());
    await Promise.all([p.waitForNavigation(), p.click('#netPill button')]); await p.waitForFunction(() => window.__bench?.bodyGLB(), null, { timeout: 120000 }); assert((await p.title()).startsWith('v2')); assert(await p.evaluate(() => __bench.scenery())); pass(`new version, ${up.mb.toFixed(1)} MB, background kept`); swap.clear(); await c.close(); took();

    // Mobile data, nothing saved yet
    c = await phone(true); p = await open(c); await p.waitForTimeout(2500); const cell = took(); assert(!cell.names.includes('assets/scenery.js')); assert((await p.textContent('#netPill')).includes('mobile data')); await p.screenshot({ path: path.join(root, '.shots/phone-mobile-data.png') }); pass(`first visit on mobile data, ${cell.mb.toFixed(1)} MB counting the copy it keeps, no background`);
    await p.click('#netPill button'); await scenery(p); await p.waitForTimeout(1500); assert(await p.isHidden('#netPill')); await p.screenshot({ path: path.join(root, '.shots/phone-mobile-data-loaded.png') }); pass('background loads when asked');
    await p.locator('#netLine').scrollIntoViewIfNeeded(); await p.screenshot({ path: path.join(root, '.shots/phone-saved-line.png') });
    await p.click('#netLine button'); await p.waitForFunction(() => /Everything is saved/.test(document.getElementById('netLine').textContent), null, { timeout: 240000 }); took(); await c.setOffline(true); await p.evaluate(() => __bench.openPiece('doors')); await piece(p); assert.equal(took().names.length, 0); pass('Save all: every part opens with no internet');
    assert.deepEqual(errors, []); pass('no page errors');
  } finally { await browser.close(); server.close(); }
})().catch((e) => { console.error(e); process.exit(1); });
