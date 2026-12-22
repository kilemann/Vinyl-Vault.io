/* Vinyl Vault – appen uten nett og bildebuffer (v1.19.1)
   APP: siden og filene den trenger. Hentes alltid fra nettet først, og fra enheten når nettet er borte eller tregt.
   BILDER: coverbilder huskes etter første visning, så de vises straks neste gang – også uten nett.
   Samlingen huskes av selve appen (localStorage). GitHub, MusicBrainz og Wikidata røres ikke her. */
const APP = "vinylvault-app-v1";
const CACHE = "vinylvault-bilder-v2";                // v2: gamle «opaque»-svar (kan være feilsvar) ble kastet
const MAX = 1500;                                  // eldste bilder fjernes over dette antallet
const WAIT = 4000;                                 // så lenge ventes det på tregt nett før kopien brukes (ms)
const PAGE = "./";
const FILES = [PAGE, "manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png", "vendor/chart.umd.js", "covers/index.json"];

self.addEventListener("install", e => {
  self.skipWaiting();
  // én fil som mangler skal ikke stoppe resten
  e.waitUntil(caches.open(APP).then(c => Promise.allSettled(FILES.map(f => c.add(new Request(f, { cache: "no-cache" }))))));
});
self.addEventListener("activate", e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith("vinylvault-") && k !== CACHE && k !== APP) await caches.delete(k);
  await self.clients.claim();
})()));

self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET") return;
  const u = new URL(r.url), base = new URL("./", self.location).href;
  if (r.mode === "navigate") {
    if (u.origin === self.location.origin && [base, base + "index.html"].includes(u.origin + u.pathname)) e.respondWith(netFirst(e, PAGE));
    return;
  }
  if (r.destination === "image") return e.respondWith(image(e));
  const f = FILES.find(x => x !== PAGE && base + x === u.origin + u.pathname);
  if (f) e.respondWith(netFirst(e, f));
});

async function netFirst(e, key) {
  const c = await caches.open(APP), hit = await c.match(key);
  const net = fetch(e.request).then(async res => {
    if (res.ok && !res.redirected) await c.put(key, res.clone()).catch(() => {});
    return res;
  });
  if (!hit) return net;
  e.waitUntil(net.catch(() => {}));
  const copy = hit.clone(), slow = new Promise(res => setTimeout(() => res(copy), WAIT));
  // også en feilside fra serveren (5xx) gir kopien
  return Promise.race([net.then(res => res.ok ? res : hit, () => hit), slow]);
}

async function image(e) {
  const c = await caches.open(CACHE), hit = await c.match(e.request);
  if (hit) return hit;
  const res = await fetch(e.request);
  // bare vanlige, sjekkbare svar huskes. «Opaque» svar (bilder fra andre nettsteder uten CORS) kan være feilsvar og huskes ikke
  if (res.ok && res.type !== "opaque") e.waitUntil(c.put(e.request, res.clone()).then(() => trim(c)).catch(() => {}));
  return res;
}
async function trim(c) {
  const keys = await c.keys();
  for (let i = 0; i < keys.length - MAX; i++) await c.delete(keys[i]);
}
