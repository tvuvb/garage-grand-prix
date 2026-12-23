// tiny static server for the game folder
const http = require("http"), fs = require("fs"), path = require("path");
const root = path.resolve(__dirname, "../..");
const types = { ".js": "text/javascript", ".mjs": "text/javascript", ".html": "text/html", ".css": "text/css", ".png": "image/png" };
module.exports = () => new Promise(ok => {
  const s = http.createServer((q, r) => {
    const f = path.join(root, decodeURIComponent(q.url.split("?")[0]));
    fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": types[path.extname(f)] || "application/octet-stream" }); r.end(d); });
  }).listen(0, () => ok({ url: `http://127.0.0.1:${s.address().port}`, close: () => s.close() }));
});
