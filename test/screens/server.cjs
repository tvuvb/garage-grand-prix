const http = require("http"), fs = require("fs"), path = require("path");
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".png": "image/png", ".webmanifest": "application/manifest+json", ".json": "application/json" };
module.exports = (root, intercept) => new Promise(done => {
  const s = http.createServer((q, r) => {
    if (intercept?.(q, r)) return;
    let p = path.join(root, decodeURIComponent(q.url.split("?")[0])); if (p.endsWith("/")) p += "index.html";
    fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": TYPES[path.extname(p)] || "application/octet-stream", "cache-control": "no-store" }); r.end(d); });
  }).listen(0, "127.0.0.1", () => done({ url: `http://127.0.0.1:${s.address().port}/`, close: () => s.close() }));
});
