// screenshots around the lap with draw calls and triangles: node test/world/track.cjs [quality] [s,s,...] [track]
// an s ending in "d" is the driver view; "" keeps the default list; SIZE=390x664 and OUT=dir override the viewport and folder
const { chromium } = require("playwright"), serve = require("./serve.cjs"), path = require("path");
(async () => {
  const [w, h] = (process.env.SIZE || "844x390").split("x").map(Number);
  const s = await serve(), b = await chromium.launch(), p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  p.on("console", m => !/GPU stall/.test(m.text()) && console.log("console:", m.text())); p.on("pageerror", e => console.log("ERR", e.stack || e.message));
  const q = process.argv[2] || "1", id = process.argv[4] || "monza", size = process.env.SIZE ? `-${process.env.SIZE}` : "";
  const out = f => path.join(process.env.OUT || path.join(__dirname, "shots"), f);
  await p.goto(`${s.url}/test/world/track.html?q=${q}&track=${id}`); await p.waitForFunction("window.ready", null, { timeout: 90000 });
  console.log("scenery build ms", await p.evaluate("api.buildMs"));
  const def = { monza: ["-30", "600", "900", "1870", "2260", "2590", "3040", "3750", "4400", "4900", "5150", "5700d"], budapest: ["-30", "520", "1020", "1260", "1740", "1930", "2310", "2510", "2630", "2860", "3020", "3460", "3680", "3940", "300d"], lemans: ["-60", "250", "985", "1500", "1880", "2600", "4000", "5000", "6100", "7000", "7700", "9000", "9850", "10140", "11500", "12250", "13300", "300d"] };
  def["lemans-straight"] = def.lemans;
  const list = process.argv[3] ? process.argv[3].split(",") : def[id] || def.monza;
  for (const item of list) {
    const at = parseFloat(item), driver = item.endsWith("d");
    const info = await p.evaluate(([at, driver]) => { const o = { driver, lights: at === -30 ? 3 : 0 }, a = api.shot(at, o), c = api.cost(at); api.shot(at, o); return { all: a, scenery: c }; }, [at, driver]);
    console.log("s", item, JSON.stringify(info));
    await p.screenshot({ path: out(`${id}-q${q}-s${item}${size}.png`) });
  }
  await b.close(); s.close();
})();
