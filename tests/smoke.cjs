// Smoke test for the Elantra Engine Bench.
// Serves this folder, opens index.html in headless Chromium, exercises the main features,
// fails on any page error, and saves screenshots to .shots/ (git-ignored) to look at.
// Usage (Windows PowerShell, from this folder): node build.mjs; node tests\smoke.cjs   (or: npm test)
// First time on a machine: npm install; npm run test:setup   (Playwright is pinned to 1.63.0 = Chromium build 1243)
// No network dependencies after the build. BENCH_GPU=1 enables Direct3D on Windows.
const http = require('http');
const fs = require('fs');
const path = require('path');

// Use this folder's pinned Playwright (package.json). PLAYWRIGHT_PATH overrides it; the old shared copy is a last resort.
const PW = process.env.PLAYWRIGHT_PATH || (fs.existsSync(path.join(__dirname, '..', 'node_modules', 'playwright')) ? 'playwright'
  : 'C:/Users/solim/Documents/Internship Path/tools/intern/node_modules/playwright');
if (PW !== 'playwright') console.warn(`WARNING: not using the pinned Playwright (${PW}). Run: npm install; npm run test:setup`);
const { chromium } = require(PW);

const root = path.join(__dirname, '..');
const shots = path.join(root, '.shots');
fs.mkdirSync(shots, { recursive: true });

const types = { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary' };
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
  const args = process.env.BENCH_GPU === '1'
    ? ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu']
    : ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'];
  try { return await chromium.launch({ args }); } catch (e) { if (!/Executable doesn't exist/.test(e.message)) throw e; }
  console.warn('WARNING: the browser this Playwright wants is missing. Run: npm run test:setup. Falling back for now.');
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

// Allowed mean brightness (0-255 luma) of the painted side panels in the default desktop car view.
const SIDE_MIN = 45, SIDE_MAX = 110;
const EXTERIOR = ['body', 'hood', 'trunk', 'doors', 'glass', 'lights', 'wheelsF', 'wheelsR'];

// Screen box (page px) of every visible vertex of the given parts, plus the clear part of the stage
// (inside #stage, below the chip row, above the button dock).
function carFrame(page, ids = EXTERIOR) {
  return page.evaluate((ids) => {
    const B = window.__bench, T = B.THREE, cam = B.camera;
    B.scene.updateMatrixWorld(true); cam.updateMatrixWorld();
    const cr = document.getElementById('c').getBoundingClientRect();
    const shown = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
    const v = new T.Vector3(), mi = new T.Matrix4(), mw = new T.Matrix4();
    const r = { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity }; let verts = 0;
    for (const id of ids) {
      const p = B.parts[id]; if (!p) continue;
      p.group.traverse((o) => {
        if (!(o.isMesh || o.isInstancedMesh) || !shown(o)) return;
        const pos = o.geometry.attributes.position; const k = o.isInstancedMesh ? o.count : 1;
        for (let i = 0; i < k; i++) {
          if (o.isInstancedMesh) { o.getMatrixAt(i, mi); mw.multiplyMatrices(o.matrixWorld, mi); } else mw.copy(o.matrixWorld);
          for (let j = 0; j < pos.count; j++) {
            v.fromBufferAttribute(pos, j).applyMatrix4(mw).project(cam); verts++;
            const x = cr.left + (v.x + 1) / 2 * cr.width, y = cr.top + (1 - v.y) / 2 * cr.height;
            if (x < r.x0) r.x0 = x; if (x > r.x1) r.x1 = x; if (y < r.y0) r.y0 = y; if (y > r.y1) r.y1 = y;
          }
        }
      });
    }
    const st = document.getElementById('stage').getBoundingClientRect();
    const chips = document.getElementById('chips').getBoundingClientRect();
    const dock = document.querySelector('#stage .dock:not(.cuDock)').getBoundingClientRect();
    const free = { x0: Math.max(st.left, cr.left), x1: Math.min(st.right, cr.right), y0: Math.max(cr.top, chips.bottom), y1: Math.min(cr.bottom, dock.top) };
    return { rect: r, free, verts };
  }, ids);
}

// Mean luma of screenshot pixels whose first visible hit is painted body or door skin facing sideways.
async function sideBrightness(page, png) {
  const { rect } = await carFrame(page, ['body', 'doors']);
  return page.evaluate(async ({ rect, b64, ids }) => {
    const B = window.__bench, T = B.THREE;
    const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
    const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const cx = cv.getContext('2d'); cx.drawImage(img, 0, 0); const px = cx.getImageData(0, 0, cv.width, cv.height).data;
    const cr = document.getElementById('c').getBoundingClientRect();
    const shown = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
    const groups = ids.map((id) => B.parts[id] && B.parts[id].group).filter(Boolean);
    // Skip hidden fallback meshes before intersection. The same visibility and
    // material tests previously ran after raycasting the complete scene at each pixel.
    const visible = [];
    for (const group of groups) group.traverse(o => {
      if (shown(o) && !(o.material?.transparent && o.material.opacity < 0.5)) visible.push(o);
    });
    const ray = new T.Raycaster(), ndc = new T.Vector2(), n = new T.Vector3();
    const step = Math.max(4, Math.ceil(Math.sqrt((rect.x1 - rect.x0) * (rect.y1 - rect.y0) / 2500)));
    let sum = 0, cnt = 0;
    for (let y = Math.ceil(rect.y0); y < rect.y1; y += step) for (let x = Math.ceil(rect.x0); x < rect.x1; x += step) {
      if (x < 0 || y < 0 || x >= cv.width || y >= cv.height) continue;
      ndc.set((x - cr.left) / cr.width * 2 - 1, -((y - cr.top) / cr.height) * 2 + 1); ray.setFromCamera(ndc, B.camera);
      const hit = ray.intersectObjects(visible, false)[0];
      if (!hit || !hit.face || !['body', 'doors'].includes(hit.object.userData.partId)) continue;
      n.copy(hit.face.normal).transformDirection(hit.object.matrixWorld);
      if (Math.abs(n.x) < 0.8) continue; // side-facing skin only, not hood/roof/bumper
      if (n.dot(ray.ray.direction) > -0.2) continue; // facing the camera (skips the far side seen through the glass)
      const i = (y * cv.width + x) * 4; sum += 0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2]; cnt++;
      cx.fillStyle = '#ff00ff'; cx.fillRect(x - 1, y - 1, 3, 3);
    }
    // Mask: the screenshot with each measured pixel marked magenta, saved as .shots/side-mask.png.
    return { mean: cnt ? sum / cnt : 0, n: cnt, mask: cv.toDataURL('image/png').split(',')[1] };
  }, { rect, b64: png.toString('base64'), ids: EXTERIOR });
}

(async () => {
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const url = `http://127.0.0.1:${server.address().port}/index.html`;
  const browser = await launch();
  const errors = [];
  const checks = [];
  const ok = (name, pass) => { checks.push(`${pass ? 'PASS' : 'FAIL'} ${name}`); if (!pass) errors.push(`check failed: ${name}`); };

  // Headless Chromium sometimes drops the WebGL context a few seconds after load and hands it back
  // 5-10 s later. The page re-renders its studio env on restore (bench.html, webglcontextrestored);
  // here we just wait until any loss is over before measuring, and report it.
  async function glSettled(page) {
    await page.waitForFunction(() => { const g = window.__bench.gl; return g.lost === g.restored && !window.__bench.renderer.getContext().isContextLost(); }, null, { timeout: 30000 });
    const g = await page.evaluate(() => window.__bench.gl);
    if (g.lost) { console.log(`WebGL context was lost and restored ${g.lost}x (handled)`); await wait(1500); }
  }

  async function open(width, height) {
    const page = await browser.newPage({ viewport: { width, height } });
    page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
    page.on('console', (m) => { if (m.type() === 'error' && !/fonts\.g/.test(m.text())) errors.push(`console: ${m.text()}`); });
    await page.goto(url, { waitUntil: 'load' });
    await page.waitForFunction(() => window.__bench, null, { timeout: 30000 });
    await page.waitForFunction(() => window.__bench.bodyGLB(), null, { timeout: 30000 }); // Blender body loaded (or failed and kept the procedural one)
    await page.waitForFunction(() => window.__bench.scenery(), null, { timeout: 60000 }); // the background comes after the car
    await wait(4000);
    await glSettled(page);
    return page;
  }

  // Desktop: whole car, hood open
  let page = await open(1400, 860);
  ok('starts on the whole car', await page.evaluate(() => window.__bench.S.view === 'car'));
  ok('has 80+ parts', await page.evaluate(() => Object.keys(window.__bench.parts).length >= 80));
  const glb = await page.evaluate(() => window.__bench.bodyGLB());
  ok(`Blender body loaded (${glb.status}, ${glb.meshes || 0} meshes)`, glb.status === 'ok' && glb.meshes >= 20);
  const deskPng = await page.screenshot({ path: path.join(shots, 'desktop-car.png') });

  // Lighting check: mean brightness of the car's painted side panels in the default view.
  // Settled 2026-10-29 at about 0.36 studio base; near-black sides read about 25-30, washed out about 120+.
  let side = await sideBrightness(page, deskPng);
  if (side.mean < SIDE_MIN || side.mean > SIDE_MAX) { // the first frames can come before the studio lighting is ready: settle once, then measure again
    await wait(4000); await glSettled(page); side = await sideBrightness(page, await page.screenshot({ path: path.join(shots, 'desktop-car.png') }));
  }
  fs.writeFileSync(path.join(shots, 'side-mask.png'), Buffer.from(side.mask, 'base64'));
  console.log(`side paint brightness: mean ${side.mean.toFixed(1)} over ${side.n} px (allowed ${SIDE_MIN}-${SIDE_MAX})`);
  ok(`car side brightness in range (${side.mean.toFixed(0)})`, side.n >= 200 && side.mean >= SIDE_MIN && side.mean <= SIDE_MAX);

  const pose = () => page.evaluate(() => [...__bench.camera.position.toArray(), __bench.camera.fov]);
  const initial = await pose();
  await page.click('#studioBtn');
  await page.click('[data-angle=cabin]');
  ok('studio cabin camera and display textures',await page.evaluate(()=>{
    const B=__bench, screens=B.parts.dash.mats.filter(m=>m.emissiveMap?.isCanvasTexture);
    return B.camera.position.z < -15 && B.camera.position.z > -21 && B.camera.fov>=55 && screens.length>=4;
  }));
  await page.screenshot({path:path.join(shots,'desktop-cabin.png')});
  await page.click('[data-angle=rear]');
  ok('studio rear view', await page.evaluate(() => __bench.camera.position.z < -40 && __bench.camera.fov === 24));
  await page.click('#studioLights');
  ok('studio lights switch', await page.evaluate(() => !__bench.S.lights));
  await page.click('#studioLights');
  await page.keyboard.press('Escape');
  ok('studio restores bench camera', (await pose()).every((n,i)=>Math.abs(n-initial[i])<.001));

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

  // Routine checks: every finding points at a real broken part, diagnosis and job, and a round can be walked and saved
  const ck = await page.evaluate(() => { const B = __bench, bad = []; let n = 0; for (const c of B.CHECKS) { if (!c.ids.every((x) => B.parts[x])) bad.push(c.id + ' parts'); if (!c.how.length || !c.good.length || !c.bad.length) bad.push(c.id + ' empty'); for (const x of c.bad) { n++; if (!['ok', 'soon', 'stop'].includes(x.l) || !x.d.length) bad.push(c.id + ' level'); if (x.f && !B.FAULTS[x.f[0]]?.x.filter((q) => (q.v || 0) === x.f[1])[x.f[2]]) bad.push(c.id + ' fault ' + x.f); if (x.g && !B.DIAG.some((d) => d.id === x.g)) bad.push(c.id + ' diagnosis ' + x.g); if (x.j && !B.JOBS.some((j) => j.id === x.j)) bad.push(c.id + ' job ' + x.j); } } return { bad, n, c: B.CHECKS.length }; });
  ok(`routine checks point at real parts, faults and jobs (${ck.c} checks, ${ck.n} findings)`, !ck.bad.length); if (ck.bad.length) console.log('  ' + ck.bad.join('\n  '));
  await page.evaluate(() => localStorage.removeItem('checks')); await page.click('#tCheck'); await page.click('[data-run="fuel"]'); await wait(1500);
  ok('a check opens the hood and lights up the part', await page.evaluate(() => __bench.S.hood && __bench.S.focusSet.has('dipstick')));
  await page.click('[data-found="0"]'); await page.screenshot({ path: path.join(shots, 'desktop-check.png') });
  ok('a finding shows what to do', (await page.textContent('.find.on')).includes('Do this')); await page.click('#ckNext');
  for (let i = 0; i < 4; i++) { await page.click('#ckOk'); await wait(200); }
  ok('the round ends with a summary', (await page.textContent('#pane h2')).includes('4 fine, 1 to sort out')); await page.click('#ckSave'); await wait(300);
  ok('what you found stays on the list until fixed', await page.evaluate(() => { const v = () => JSON.parse(localStorage.getItem('checks')); const a = v().todo.length === 1 && !!v().last.fuel; document.querySelector('[data-fixed]').click(); return a && v().todo.length === 0; }));

  // Service log: logging an oil change moves the oil due mileage to that service + 7,500
  await page.evaluate(() => { localStorage.removeItem('svclog'); localStorage.setItem('miles', '40000'); window.__bench.setTab('spec'); });
  await page.fill('#logMiles', '38000'); await page.selectOption('#logWhat', 'oil'); await page.fill('#logNote', 'smoke test entry');
  await page.click('#logForm button[type=submit]'); await wait(300);
  const dueTxt = await page.textContent('#due');
  ok('service log moves oil due date', dueTxt.includes('45,500 mi') && dueTxt.includes('last done 38,000') && (await page.textContent('#logList')).includes('smoke test entry'));
  await page.screenshot({ path: path.join(shots, 'desktop-log.png') });
  await page.click('#logList .x'); await wait(200);
  ok('service log entry removed', await page.evaluate(() => JSON.parse(localStorage.getItem('svclog') || '[]').length === 0));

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
  // Close-ups: every part opens its own detailed model, and the way back works
  await page.evaluate(() => { __bench.S.explode = 0; __bench.setView('car'); }); await wait(2500);
  const warns = []; const onWarn = (m) => { if (/close-up/.test(m.text())) warns.push(m.text()); }; page.on('console', onWarn);
  await page.evaluate(() => __bench.openPiece('bearings')); await page.waitForFunction(() => __bench.CU.C.ready, null, { timeout: 60000 });
  ok('close-up opens the wheel bearing', await page.evaluate(() => !document.getElementById('cu').hidden && document.getElementById('cuName').textContent.includes('bearings') && __bench.CU.C.pieces.length >= 8));
  await wait(1500); await page.screenshot({ path: path.join(shots, 'desktop-closeup.png') });
  await page.evaluate(() => { const r = document.getElementById('cuApart'); r.value = 100; r.dispatchEvent(new Event('input', { bubbles: true })); }); await wait(2500);
  ok('take apart spreads the pieces and numbers them', await page.evaluate(() => __bench.CU.C.apart > .9 && document.querySelectorAll('#cuPins .cuPin').length === __bench.CU.C.pieces.length));
  await page.screenshot({ path: path.join(shots, 'desktop-closeup-apart.png') });
  await page.click('#cuReset'); await page.click('#cuCut'); await wait(1500);
  ok('cut open', await page.evaluate(() => __bench.CU.C.cut)); await page.screenshot({ path: path.join(shots, 'desktop-closeup-cut.png') });
  await page.click('#cuVars [data-v="1"]'); await page.waitForFunction(() => __bench.CU.C.ready && __bench.CU.C.v === 1, null, { timeout: 60000 });
  ok('rear hub is its own model', await page.evaluate(() => document.querySelector('#cuVars [data-v="1"]').getAttribute('aria-pressed') === 'true'));
  await page.keyboard.press('Escape');
  ok('Escape goes back to the car', await page.evaluate(() => !__bench.CU.C.open && document.getElementById('cu').hidden));
  for (let i = 0, last = ''; i < 40; i++) { const now = await page.evaluate(() => JSON.stringify([__bench.camera.position, __bench.S.explode].map((v) => v.x === undefined ? v : [v.x, v.y, v.z].map((n) => n.toFixed(2))))); if (now === last) break; last = now; await wait(700); } // a click only lands once the camera has settled
  const at = await page.evaluate(() => { const B = __bench; B.setTab('part'); B.select(null); B.scene.updateMatrixWorld(true); const g = B.parts.wheelsF.group, b = new B.THREE.Box3(); let best = null; g.traverse((o) => { if (o.isMesh) { const c = new B.THREE.Box3().setFromObject(o).getCenter(new B.THREE.Vector3()); if (!best || c.x > best.x) best = c; } }); const p = best.project(B.camera), r = document.getElementById('c').getBoundingClientRect(); return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height]; });
  await page.mouse.click(...at); await wait(500);
  ok('clicking a part on the car opens its close-up', await page.evaluate(() => __bench.CU.C.open && ['wheelsF', 'brakesF', 'bearings'].includes(__bench.CU.C.id)));
  await page.keyboard.press('Escape');
  const every = await page.evaluate(async () => { const B = __bench, bad = []; let pieces = 0; for (const id of Object.keys(B.parts)) { B.openPiece(id); const t0 = performance.now(); while (!B.CU.C.ready && !B.CU.C.err && performance.now() - t0 < 30000) await new Promise((r) => setTimeout(r, 30)); if (!B.CU.C.ready || !B.CU.C.pieces.length || B.CU.C.id !== id) bad.push(id); else pieces += B.CU.C.pieces.length; } B.closePiece(); return { bad, n: Object.keys(B.parts).length, pieces }; });
  ok(`all ${every.n} parts have a close-up (${every.pieces} pieces)`, every.bad.length === 0); if (every.bad.length) console.log('  missing:', every.bad.join(', '));
  // Broken looks and fixes: every part has one, every step points at real pieces and parts, and all of them play through
  const big = page.viewportSize(); await page.setViewportSize({ width: 700, height: 420 }); // small frames: software WebGL is slow
  const data = await page.evaluate(async () => { const B = __bench, bad = [], T = await B.CU.load('_tools'), tools = T.scene.children.map((n) => n.userData.label); let faults = 0, steps = 0, heard = 0; const vids = new Set();
    for (const id of Object.keys(B.parts)) { const F = B.FAULTS[id]; if (!F || !F.x.length) { bad.push(id + ' has no fault'); continue; } if (!B.WHERE[id]) bad.push(id + ' has no place'); const seen = {};
      for (const x of F.x) { const i = seen[x.v] = (seen[x.v] ?? -1) + 1, tag = id + ':' + x.v + ':' + i; faults++; if (B.CU.C.id !== id || B.CU.C.v !== x.v) { B.openPiece(id, x.v); while (!B.CU.C.ready && !B.CU.C.err) await new Promise((r) => setTimeout(r, 30)); } const n = B.CU.C.pieces.length;
        for (const k of ['t', 'look', 'hear', 'check', 'lv', 'tm', 'tools', 'd']) if (!x[k]) bad.push(tag + ' misses ' + k); for (const v of x.vids) if (!B.SOUNDS[v] && !B.videos[v]) bad.push(tag + ' sound ' + v); if (x.vids.length) heard++;
        try { for (const s of B.stepsOf(x)) { steps++; for (const [, ids] of s.car) for (const c of ids) if (!B.parts[c]) bad.push(tag + ' step part ' + c); for (const [op, l, name] of s.a) { if (l !== 'all') for (const q of l) if (!(q >= 0 && q < n)) bad.push(tag + ' step piece ' + (q + 1)); if (op === '!' && !tools.includes(name)) bad.push(tag + ' tool ' + name); } }
          B.showFault(i); if (!B.CU.C.pieces.some((p) => p.dmg || (p.mv || []).length || p.hidden)) bad.push(tag + ' shows no damage'); B.CU.frame(.016); B.startFix(i); const m = B.fx().steps.length; for (let k = 0; k < m; k++) { B.fixGo(k); if (B.CU.C.open && k === m - 1) B.CU.frame(.016); } if (B.CU.C.pieces.some((p) => p.offTo)) bad.push(tag + ' ends with pieces off'); if (B.fx().gone.size) bad.push(tag + ' ends with parts off the car: ' + [...B.fx().gone]); if (!B.CU.C.pieces.some((p) => p.isNew)) bad.push(tag + ' fixes nothing'); B.endFix(true); } catch (e) { bad.push(tag + ' ' + e.message); B.endFix(false); } } }
    B.closePiece(); return { bad, faults, steps, heard }; });
  await page.setViewportSize(big); await wait(500);
  ok(`every part can break and be fixed (${data.faults} faults, ${data.steps} steps, ${data.heard} with recordings)`, !data.bad.length); if (data.bad.length) console.log('  ' + data.bad.join('\n  '));
  ok('fix leaves the car whole', await page.evaluate(() => Object.values(__bench.parts).every((p) => p.removeTo === 0) && !__bench.S.focusSet && !document.body.classList.contains('injob')));
  await page.emulateMedia({ colorScheme: 'light' }); await page.evaluate(() => { __bench.setTab('part'); __bench.openPiece('bearings', 0); }); await page.waitForFunction(() => __bench.CU.C.ready); await wait(300);
  ok('sound titles are readable', await page.evaluate(() => { const b = document.querySelector('.fault [data-recording]'), lum = (c) => c.match(/[\d.]+/g).slice(0, 3).reduce((x, y) => x + +y, 0) / 3; return Math.abs(lum(getComputedStyle(b).color) - lum(getComputedStyle(b.closest('.fault')).backgroundColor)) > 100; }));
  await page.keyboard.press('Escape'); await wait(300);
  // Search
  await page.evaluate(() => { __bench.setTab('part'); __bench.select(null); }); await page.fill('#findQ', 'weel bearing'); await wait(300);
  ok('search finds the wheel bearing, typo and all', (await page.textContent('#hits')).includes('In the center of every wheel'));
  ok('search knows everyday names', await page.evaluate(() => [['cv joint', 'axles'], ['rotor', 'brakesF'], ['motor mount', 'mounts'], ['clock spring', 'steeringWheel'], ['gas cap', 'fuelTank'], ['sparkplug', 'sparkplugs'], ['shock', 'struts'], ['serpentine belt', 'belt']].every(([q, id]) => __bench.find(q)[0]?.id === id)));
  await page.click('#hits [data-go]'); await page.waitForFunction(() => __bench.CU.C.ready && __bench.CU.C.id === 'bearings', null, { timeout: 60000 }); ok('search result opens the part', true); await page.keyboard.press('Escape');

  ok('close-ups use only known materials', warns.length === 0); if (warns.length) console.log([...new Set(warns)].join('\n')); page.off('console', onWarn);

  ok('no sideways scroll (desktop)', await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  await page.close();

  // Phone
  page = await open(390, 844);
  ok('no sideways scroll (phone)', await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  await page.screenshot({ path: path.join(shots, 'phone-car.png') });

  // Framing check: every vertex of the car's outside (body, glass, lights, wheels, open hood) lands
  // inside the clear part of the 3D stage, between the chip row and the button dock.
  const fr = await carFrame(page);
  const inside = fr.rect.x0 >= fr.free.x0 && fr.rect.x1 <= fr.free.x1 && fr.rect.y0 >= fr.free.y0 && fr.rect.y1 <= fr.free.y1;
  const r4 = (o) => [o.x0, o.y0, o.x1, o.y1].map((v) => Math.round(v)).join(',');
  console.log(`phone car box ${r4(fr.rect)} inside clear stage ${r4(fr.free)} (${fr.verts} vertices)`);
  ok('whole car inside the phone frame', fr.verts > 1000 && inside);
  await page.evaluate(() => __bench.openPiece('alternator')); await page.waitForFunction(() => __bench.CU.C.ready, null, { timeout: 60000 }); await wait(1500);
  ok('phone close-up fits', await page.evaluate(() => { const s = document.getElementById('stage').getBoundingClientRect(); return [...document.querySelectorAll('#cu .cuTitle, #cuClose, #cu .cuDock, #cuMap')].every((e) => { const r = e.getBoundingClientRect(); return r.left >= s.left && r.right <= s.right && r.bottom <= s.bottom; }) && document.documentElement.scrollWidth <= innerWidth; }));
  await page.screenshot({ path: path.join(shots, 'phone-closeup.png') }); await page.click('#cuClose'); await wait(300);
  await page.click('#studioBtn');
  await page.click('[data-angle=side]');
  await page.screenshot({ path: path.join(shots, 'phone-studio.png') });
  ok('phone studio controls fit', await page.evaluate(() => {
    const bar = document.querySelector('.studioTools').getBoundingClientRect();
    return bar.left >= 0 && bar.right <= innerWidth && bar.bottom <= innerHeight;
  }));
  await page.click('[data-angle=cabin]');
  await page.screenshot({path:path.join(shots,'phone-cabin.png')});
  ok('phone cabin view',await page.evaluate(()=>__bench.camera.fov>60 && __bench.camera.zoom===1));
  await page.click('#exitStudio');
  await page.close();

  await browser.close();
  server.close();
  console.log(checks.join('\n'));
  if (errors.length) { console.error(`\n${errors.length} problem(s):\n${errors.join('\n')}`); process.exit(1); }
  console.log(`\nAll good. Screenshots in ${shots}`);
})().catch((e) => { console.error(e); server.close(); process.exit(1); });
