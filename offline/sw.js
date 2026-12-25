// Offline play. tools/build.mjs fills in the version and the file list. Each version has its own cache and serves only from it,
// (a computer asks for sw.js?pc=1 and gets the PC version's files too; a phone never downloads those),
// and a new version waits until every window of the old one has closed, so two versions are never mixed.
const VERSION = "__VERSION__", FILES = __FILES__.concat(location.search ? __PCFILES__ : []), CACHE = "ggp-" + VERSION;

async function store(cache, file) {
  const res = await fetch(file, { cache: "reload" });
  if (!res.ok) throw new Error(`${file}: ${res.status}`);
  await cache.put(file, res.redirected ? new Response(await res.blob(), { headers: res.headers }) : res);
}

self.addEventListener("install", e => e.waitUntil((async () => {
  const cache = await caches.open(CACHE);
  await Promise.all(FILES.map(file => store(cache, file)));              // all or nothing
})()));

// The page asks "saved?". Look at the files themselves, because a phone can clear them and keep this worker, and put back any that are gone.
async function complete() {
  const cache = await caches.open(CACHE), found = await Promise.all(FILES.map(file => cache.match(file)));
  const missing = FILES.filter((file, i) => !found[i]);
  if (!missing.length) return true;
  const live = await fetch("sw.js", { cache: "no-store" });
  if (!live.ok || !(await live.text()).includes(VERSION)) return false;  // the site has moved on: never mix two versions
  await Promise.all(missing.map(file => store(cache, file)));
  return true;
}
self.addEventListener("message", e => {
  if (e.data === "saved?") e.waitUntil(complete().catch(() => false).then(ok => e.ports[0].postMessage(ok)));
});

self.addEventListener("activate", e => e.waitUntil((async () => {
  for (const key of await caches.keys()) if (key.startsWith("ggp-") && key !== CACHE) await caches.delete(key);
  await self.clients.claim();
})()));

self.addEventListener("fetch", e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const home = req.mode === "navigate" && (url.pathname === new URL("./", location).pathname || url.pathname.endsWith("/index.html"));
    return (await cache.match(home ? "index.html" : req, { ignoreSearch: true })) || fetch(req);
  })());
});
