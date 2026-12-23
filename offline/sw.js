// Offline play. tools/build.mjs fills in the version and the file list. Each version has its own cache and serves only from it,
// and a new version waits until every window of the old one has closed, so two versions are never mixed.
const VERSION = "__VERSION__", FILES = __FILES__, CACHE = "ggp-" + VERSION;

self.addEventListener("install", e => e.waitUntil((async () => {
  const cache = await caches.open(CACHE);
  await Promise.all(FILES.map(async file => {
    const res = await fetch(file, { cache: "reload" });
    if (!res.ok) throw new Error(`${file}: ${res.status}`);              // all or nothing
    await cache.put(file, res.redirected ? new Response(await res.blob(), { headers: res.headers }) : res);
  }));
})()));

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
