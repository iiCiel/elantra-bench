// Written by build.mjs from tools/sw.template.js. Don't edit sw.js.
// Files are kept under their content hash, so a file is downloaded again only when it really changed.
const PAGE = '__PAGE__', KEEP = __KEEP__, CACHE = 'elantra-bench';
const at = (p) => new URL(p, self.registration.scope).href, page = () => at('index.html?h=' + PAGE);
const sum = async (buf) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', buf))].map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, 12);

async function keep(req, res, hash) { // only the exact bytes the build knows; a half-updated server is tried again next time
  if (!res.ok || await sum(await res.clone().arrayBuffer()) !== hash) return false;
  await (await caches.open(CACHE)).put(req, res); return true;
}
self.addEventListener('install', (e) => e.waitUntil((async () => {
  if (!await (await caches.open(CACHE)).match(page())) {
    const got = await keep(page(), await fetch(at('./')), PAGE) || await keep(page(), await fetch(page(), { cache: 'reload' }), PAGE);
    if (!got) throw new Error('the page on the server is not this version yet');
  }
  await self.skipWaiting();
})()));
self.addEventListener('activate', (e) => e.waitUntil((async () => {
  const c = await caches.open(CACHE), ok = new Set([page(), ...KEEP.map(at)]);
  for (const r of await c.keys()) if (!ok.has(r.url)) await c.delete(r);
  await self.clients.claim();
})()));
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || !u.href.startsWith(self.registration.scope)) return;
  if (e.request.mode === 'navigate') {
    const bare = u.origin + u.pathname; if (bare !== at('./') && bare !== at('index.html')) return;
    e.respondWith(caches.match(page()).then((r) => r || fetch(e.request))); return;
  }
  const h = u.searchParams.get('h'); if (!h) return;
  if (e.request.headers.get('x-keep')) { // "Save all": keep it and only answer whether that worked
    e.respondWith((async () => { try { return new Response(null, { status: await keep(u.href, await fetch(u.href), h) ? 204 : 409 }); } catch { return new Response(null, { status: 503 }); } })()); return;
  }
  e.respondWith(caches.match(u.href).then((hit) => hit || fetch(u.href).then((r) => { e.waitUntil(keep(u.href, r.clone(), h).catch(() => {})); return r; })));
});
