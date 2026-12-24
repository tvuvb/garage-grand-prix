// node tools/build.mjs [--src dir] [--out dir]
// dist/online/  the game's run-time files as they are
// dist/offline/ the same plus Home Screen app: manifest, icons, service worker and the head tags
import { createHash } from "node:crypto";
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, relative, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const arg = (name, fallback) => { const i = process.argv.indexOf(name); return i > 0 ? resolve(process.argv[i + 1]) : fallback; };
const src = arg("--src", root), out = arg("--out", join(root, "dist"));
const RUNTIME = ["index.html", "js", "css", "data", "vendor", "garage"];
const PWA = join(root, "offline");

for (const item of RUNTIME) if (!existsSync(join(src, item))) { console.error(`Cannot build: ${join(src, item)} is missing.`); process.exit(1); }
const files = dir => readdirSync(dir).filter(n => !n.startsWith(".")).sort().flatMap(n => { const p = join(dir, n); return statSync(p).isDirectory() ? files(p) : [p]; });
const copy = to => { rmSync(to, { recursive: true, force: true }); mkdirSync(to, { recursive: true }); for (const item of RUNTIME) cpSync(join(src, item), join(to, item), { recursive: true, filter: p => !/[\\/]\./.test(relative(src, p) ? "/" + relative(src, p) : "") }); };

const online = join(out, "online"), offline = join(out, "offline");
copy(online); copy(offline);
cpSync(join(PWA, "manifest.webmanifest"), join(offline, "manifest.webmanifest"));
cpSync(join(PWA, "install.js"), join(offline, "install.js"));
cpSync(join(PWA, "icons"), join(offline, "icons"), { recursive: true });

let html = readFileSync(join(offline, "index.html"), "utf8");
if (!/viewport-fit=cover/.test(html)) console.warn("Warning: index.html has no viewport-fit=cover, so safe areas will not work.");
const head = [
  '<link rel="manifest" href="manifest.webmanifest">',
  '<link rel="apple-touch-icon" sizes="180x180" href="icons/icon-180.png">',
  '<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">',
  '<meta name="apple-mobile-web-app-capable" content="yes">',
  '<meta name="mobile-web-app-capable" content="yes">',
  '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">',
  '<meta name="apple-mobile-web-app-title" content="Grand Prix">',
  /name="theme-color"/.test(html) ? "" : '<meta name="theme-color" content="#1b1f1c">',
  '<script defer src="install.js"></script>'
].filter(Boolean).join("\n");
if (!html.includes("</head>")) { console.error("Cannot build: index.html has no </head>."); process.exit(1); }
writeFileSync(join(offline, "index.html"), html.replace("</head>", () => head + "\n</head>"));

const template = readFileSync(join(PWA, "sw.js"), "utf8");
const list = files(offline).map(p => relative(offline, p).split(sep).join("/"));
const hash = createHash("sha256").update(template);
for (const f of list) hash.update(f).update("\0").update(readFileSync(join(offline, f)));
const forPC = f => /^(js\/pc\/(?!detect)|js\/models\/pc\/|css\/pc\.css)/.test(f);               // a phone never downloads these
const version = hash.digest("hex").slice(0, 12);
writeFileSync(join(offline, "sw.js"), template.replace('"__VERSION__"', JSON.stringify(version)).replace("__FILES__", () => JSON.stringify(list.filter(f => !forPC(f)))).replace("__PCFILES__", () => JSON.stringify(list.filter(forPC))));

const size = dir => (files(dir).reduce((n, p) => n + statSync(p).size, 0) / 1048576).toFixed(2);
console.log(`online  ${files(online).length} files, ${size(online)} MB\noffline ${files(offline).length} files, ${size(offline)} MB, version ${version}`);
