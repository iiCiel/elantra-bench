// Written by build.mjs from tools/sw.template.js. Don't edit sw.js.
// Files are kept under their content hash, so a file is downloaded again only when it really changed.
const PAGE = "f798ab678610", KEEP = ["assets/scenery.js?h=9c86146b75f4","parts/_tools.js?h=a0784597b839","parts/ac.js?h=ac8fc6124a6a","parts/aclines.js?h=83ba3932e5a4","parts/airbox.js?h=462a56af0145","parts/airfilter.js?h=37d28a6a872f","parts/alternator.js?h=c4976f1fa5ca","parts/axles.js?h=4e32437dc589","parts/battery.js?h=14c9cdfc0051","parts/bearings.js?h=535ba2eb7f7f","parts/belt.js?h=67cc1df2df6d","parts/block.js?h=c995eede3bbc","parts/blower.js?h=0e493413f7f4","parts/body.js?h=43ced6b94523","parts/brakefluid.js?h=8c7f2b7df22b","parts/brakesF.js?h=ed16dffd0f59","parts/brakesR.js?h=458aea430920","parts/cabinFilter.js?h=cacdcae7dfcc","parts/camEx.js?h=8fe5e95a857b","parts/camIn.js?h=08816c341ba2","parts/cat.js?h=b7e5ae1f398d","parts/centerMuffler.js?h=a286cb70728d","parts/chain.js?h=d727a4461347","parts/ckp.js?h=4dfa298f3296","parts/cmp.js?h=903b99866984","parts/coils.js?h=70266eb47ad2","parts/condenser.js?h=209852e6ca71","parts/controlArms.js?h=923a0204f01c","parts/crank.js?h=3f19b6150af9","parts/crankpulley.js?h=3ea08dd6f054","parts/dash.js?h=f2b636aaa666","parts/dipstick.js?h=0bddacd26b98","parts/doors.js?h=1acd75d34f07","parts/drainplug.js?h=8e68ea2eb664","parts/ect.js?h=f4f54b1eb19b","parts/enginecover.js?h=efd66813eae6","parts/exManifold.js?h=13677767ee1a","parts/exhaustPipe.js?h=0d6689460701","parts/fan.js?h=fb8f4e46d804","parts/fillcap.js?h=e812470cc264","parts/flexplate.js?h=5c182cfea3c4","parts/fuelLines.js?h=4cf536907378","parts/fuelTank.js?h=09d677377ed9","parts/fuelrail.js?h=6b6947a08946","parts/fusebox.js?h=3028761e2ade","parts/glass.js?h=ce26f5727cbb","parts/guides.js?h=8800a19a2c2c","parts/harness.js?h=e1cf6d77d9b5","parts/head.js?h=93ccf1bb52b5","parts/heatshield.js?h=5f32e456e04f","parts/hood.js?h=18ecc7cb8605","parts/hoses.js?h=cc8f2d1965f8","parts/injectors.js?h=0c6547adbedd","parts/intakeManifold.js?h=7c186a06c84c","parts/knock.js?h=a6f31ef185da","parts/ladder.js?h=1cc46f8d5970","parts/lights.js?h=972833f019d1","parts/map.js?h=f9d9e42668c5","parts/mdps.js?h=b3bda6c90251","parts/mounts.js?h=faff1249ae0d","parts/o2down.js?h=b5f14a1b0fc0","parts/o2up.js?h=a0d202d43f2b","parts/ocv.js?h=b211e60dcd8c","parts/oilfilter.js?h=9aca93f5f44a","parts/oilpan.js?h=0bb7209ea380","parts/oilpump.js?h=c9e15700d02d","parts/ops.js?h=9209666c1bc5","parts/pcv.js?h=42f635f40974","parts/phasers.js?h=49b119ad8190","parts/pistons.js?h=ce5b6b24c1d7","parts/purge.js?h=376816d6cf41","parts/radiator.js?h=d31bb05d601d","parts/reservoir.js?h=f9b4360b7eab","parts/rods.js?h=d86b2fc12b9e","parts/rollRod.js?h=1bdfbfa68140","parts/seats.js?h=6d3b528a65ea","parts/sparkplugs.js?h=426e5bc9c4d1","parts/starter.js?h=d39581093899","parts/steering.js?h=e18559f71605","parts/steeringWheel.js?h=1cfdb4b74cdd","parts/struts.js?h=9d658eae3c29","parts/subframe.js?h=ca91e2422e58","parts/swayBar.js?h=a654267c6735","parts/tensioner.js?h=c5d8cb796899","parts/thermostat.js?h=b322347a9c97","parts/throttle.js?h=1c4b3048cb07","parts/tieRods.js?h=8e1ad5a64be6","parts/timingcover.js?h=16242a1833f1","parts/torsionBeam.js?h=8804acee9599","parts/trans.js?h=be15ca44628e","parts/trunk.js?h=6749e3539d5d","parts/valvecover.js?h=701260d9eac4","parts/valves.js?h=bf1433dfd29e","parts/washer.js?h=913ac7075709","parts/waterpump.js?h=3557c6790434","parts/wheelsF.js?h=4164f882b569","parts/wheelsR.js?h=70c8ef34146a"], CACHE = 'elantra-bench';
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
