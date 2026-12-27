// Keeps downloads small. The page, the background and every part opened once stay on the device (sw.js),
// so the next visit loads them from there. On mobile data the big background waits until it is asked for.
// window.__site is written by build.mjs: { path: [content hash, compressed bytes] } for the background and the parts.
const site = window.__site || {}, CACHE = 'elantra-bench', web = location.protocol.startsWith('http');
export const SCENERY = 'assets/scenery.js';
export const url = (path) => web && site[path] ? path + '?h=' + site[path][0] : path;
export const bytes = (path) => site[path]?.[1] || 0;
export const mb = (n) => (n < 1e6 ? '<1' : Math.round(n / 1e6)) + ' MB';
export const canKeep = web && 'serviceWorker' in navigator && 'caches' in window && !!site[SCENERY];
export const metered = () => { const c = navigator.connection; return !!c && (c.saveData === true || c.type === 'cellular'); };

const full = (path) => new URL(url(path), document.baseURI).href;
export async function has(path) { try { return canKeep && !!(await (await caches.open(CACHE)).match(full(path))); } catch { return false; } }
export async function kept(paths) { try { const on = new Set((await (await caches.open(CACHE)).keys()).map((r) => r.url)); return paths.filter((p) => on.has(full(p))); } catch { return []; } }

let onNew = () => {}; export const whenNew = (f) => { onNew = f; };
// Settles once downloads go through the worker, so a first visit keeps what it loads. Never blocks for long.
export const ready = (async () => {
  if (!canKeep) return;
  const sw = navigator.serviceWorker, had = !!sw.controller;
  const taken = new Promise((ok) => sw.addEventListener('controllerchange', () => { if (had) onNew(); ok(); }));
  try { const old = await sw.getRegistration(), reg = sw.register('sw.js'); reg.catch(() => {}); if (had || old?.active) { old?.update().catch(() => {}); return; } // a few KB: is there a new version?
    await Promise.race([reg.then(() => taken), new Promise((ok) => setTimeout(ok, 6000))]); } catch {}
})();

let scenery = null;
export function loadScenery() { // resolves true when window.__sky and window.__street are there
  return scenery ||= ready.then(() => new Promise((ok) => { const s = document.createElement('script'); s.src = url(SCENERY); s.onload = () => { s.remove(); ok(!!window.__sky); }; s.onerror = () => { s.remove(); scenery = null; ok(false); }; document.head.appendChild(s); }));
}

let stop = false; export const stopSaving = () => { stop = true; };
export async function saveAll(paths, step) { // three at a time; resolves true when all of them are on the device
  await ready; stop = false; const on = new Set(await kept(paths)), todo = paths.filter((p) => !on.has(p));
  let done = on.size, bad = 0; step(done); navigator.storage?.persist?.().catch(() => {});
  if (!navigator.serviceWorker.controller) return false; // a forced reload runs without the worker, nothing would be kept
  const one = async () => { while (todo.length && !stop) { const p = todo.shift(); const r = await fetch(url(p), { headers: { 'x-keep': '1' } }).catch(() => null); if (r?.status === 204) step(++done); else if (++bad > 3) stop = true; } };
  await Promise.all([one(), one(), one()]); return done === paths.length;
}
