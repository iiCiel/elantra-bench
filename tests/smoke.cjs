// Smoke test for the Elantra Engine Bench.
// Serves this folder, opens index.html in headless Chromium, exercises the main features,
// fails on any page error, and saves screenshots to .shots/ (git-ignored) to look at.
// Usage (Windows PowerShell, from this folder): node build.mjs; node tests\smoke.cjs
// Needs internet: three.js loads from cdn.jsdelivr.net.
const http = require('http');
const fs = require('fs');
const path = require('path');

const PW = process.env.PLAYWRIGHT_PATH || 'C:/Users/solim/Documents/Internship Path/tools/intern/node_modules/playwright';
const { chromium } = require(PW);

const root = path.join(__dirname, '..');
const shots = path.join(root, '.shots');
fs.mkdirSync(shots, { recursive: true });

const types = { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg' };
const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(req.url.split('?')[0]).replace(/^\/+/, '') || 'index.html';
  const file = path.join(root, rel);
  if (!file.startsWith(root)) { res.writeHead(403); return res.end(); }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream' });
    res.end(data);
  });
});

const wait = (ms) => new Promise((r) => setTimeout(r, ms));

// Launch headless Chromium. If the Playwright copy wants a browser build that isn't downloaded,
// fall back to the newest headless shell in ms-playwright, then to installed Chrome.
async function launch() {
  const args = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'];
  try { return await chromium.launch({ args }); } catch (e) { if (!/Executable doesn't exist/.test(e.message)) throw e; }
  const base = path.join(process.env.LOCALAPPDATA || '', 'ms-playwright');
  const shells = fs.existsSync(base) ? fs.readdirSync(base).filter((d) => /^chromium_headless_shell-\d+$/.test(d))
    .sort((a, b) => +b.split('-')[1] - +a.split('-')[1]) : [];
  for (const d of shells) {
    const exe = path.join(base, d, 'chrome-headless-shell-win64', 'chrome-headless-shell.exe');
    if (fs.existsSync(exe)) { console.log(`Using ${d}`); return chromium.launch({ args, executablePath: exe }); }
  }
  console.log('Using installed Chrome');
  return chromium.launch({ args, channel: 'chrome' });
}

(async () => {
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const url = `http://127.0.0.1:${server.address().port}/index.html`;
  const browser = await launch();
  const errors = [];
  const checks = [];
  const ok = (name, pass) => { checks.push(`${pass ? 'PASS' : 'FAIL'} ${name}`); if (!pass) errors.push(`check failed: ${name}`); };

  async function open(width, height) {
    const page = await browser.newPage({ viewport: { width, height } });
    page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
    page.on('console', (m) => { if (m.type() === 'error' && !/fonts\.g/.test(m.text())) errors.push(`console: ${m.text()}`); });
    await page.goto(url, { waitUntil: 'load' });
    await page.waitForFunction(() => window.__bench, null, { timeout: 30000 });
    await wait(4000);
    return page;
  }

  // Desktop: whole car, hood open
  let page = await open(1400, 860);
  ok('starts on the whole car', await page.evaluate(() => window.__bench.S.view === 'car'));
  ok('has 80+ parts', await page.evaluate(() => Object.keys(window.__bench.parts).length >= 80));
  await page.screenshot({ path: path.join(shots, 'desktop-car.png') });

  // Select a part from the list
  await page.evaluate(() => window.__bench.select('brakesF', true));
  await wait(1500);
  ok('part card opens', (await page.textContent('#pane')).includes('Front brakes'));

  // See-through body + a diagnose entry
  await page.evaluate(() => window.__bench.setTab('diag'));
  await page.click('[data-diag="brakenoise"]');
  await wait(1500);
  ok('diagnose highlights parts', await page.evaluate(() => window.__bench.S.focusSet && window.__bench.S.focusSet.has('brakesF')));
  await page.screenshot({ path: path.join(shots, 'desktop-diagnose.png') });

  // A job: tire rotation removes the wheels
  await page.evaluate(() => window.__bench.startJob('rotate'));
  await page.click('#jNext'); await page.click('#jNext');
  await wait(2000);
  ok('job removes wheels', await page.evaluate(() => window.__bench.parts.wheelsF.removeTo === 1));
  await page.screenshot({ path: path.join(shots, 'desktop-job.png') });

  // Body-model loader: a small OBJ box replaces the generic shell, then goes back
  const fit = await page.evaluate(async () => {
    const v = [[-0.9, 0, -2.3], [0.9, 0, -2.3], [0.9, 1.4, -2.3], [-0.9, 1.4, -2.3], [-0.9, 0, 2.3], [0.9, 0, 2.3], [0.9, 1.4, 2.3], [-0.9, 1.4, 2.3]];
    const f = [[1, 2, 3, 4], [5, 8, 7, 6], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 8, 4], [4, 8, 5, 1]];
    const txt = v.map((a) => 'v ' + a.join(' ')).join('\n') + '\n' + f.map((a) => 'f ' + a.join(' ')).join('\n');
    await window.__bench.useModel('test-box.obj', new TextEncoder().encode(txt).buffer, false, false);
    const w = window.__bench.model().wrap; w.updateMatrixWorld(true);
    let z0 = Infinity, z1 = -Infinity; w.traverse((o) => { if (o.isMesh) { o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); z0 = Math.min(z0, b.min.z); z1 = Math.max(z1, b.max.z); } });
    return z1 - z0;
  });
  ok('body model loads at car length', Math.abs(fit - 45.7) < 0.5);
  await page.evaluate(() => window.__bench.removeModel(true));
  ok('body model removed', await page.evaluate(() => !window.__bench.model()));

  // Engine view + explode
  await page.evaluate(() => { window.__bench.setTab('part'); window.__bench.setView('engine'); window.__bench.S.explode = 1; });
  await wait(2000);
  ok('engine view', await page.evaluate(() => window.__bench.S.view === 'engine'));
  await page.screenshot({ path: path.join(shots, 'desktop-engine-exploded.png') });
  ok('no sideways scroll (desktop)', await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  await page.close();

  // Phone
  page = await open(390, 844);
  ok('no sideways scroll (phone)', await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  await page.screenshot({ path: path.join(shots, 'phone-car.png') });
  await page.close();

  await browser.close();
  server.close();
  console.log(checks.join('\n'));
  if (errors.length) { console.error(`\n${errors.length} problem(s):\n${errors.join('\n')}`); process.exit(1); }
  console.log(`\nAll good. Screenshots in ${shots}`);
})().catch((e) => { console.error(e); server.close(); process.exit(1); });
