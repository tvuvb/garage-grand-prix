// build times, and proof that other garage shapes are untouched: node test/world/compare.cjs <folder of an older copy of the game>
const { chromium } = require("playwright"), path = require("path");
(async () => {
  const res = {};
  for (const [tag, dir] of [["new", path.join(__dirname, "../..")], ["old", process.argv[2]]]) {
    const s = await require(path.join(dir, "test/world/serve.cjs"))(), b = await chromium.launch(), times = [];
    for (let k = 0; k < 4; k++) {
      const p = await b.newPage(); await p.goto(s.url + "/test/world/cars.html"); await p.waitForFunction("window.ready", null, { timeout: 60000 });
      times.push(await p.evaluate(async () => { const { createCarModel } = await import("/js/carmodel.js"), ids = ["one1", "gt3rs", "amggt", "murcielago", "p1gtr"], t0 = performance.now(); for (const i of ids) createCarModel(i, { lod: "lo" }); const t1 = performance.now(); createCarModel("one1", { lod: "hi" }); return [t1 - t0, performance.now() - t1].map(Math.round); }));
      if (k === 0) res[tag] = await p.evaluate(() => {
        const names = [["Ferrari", "LaFerrari", ""], ["Porsche", "911", "Turbo", 1986], ["Toyota", "Supra", "", 1994], ["Ford", "GT", ""], ["McLaren", "P1", ""], ["Lamborghini", "Murcielago", "LP640"], ["Mercedes-Benz", "AMG GT", "R"], ["Koenigsegg", "Jesko", ""], ["Land Rover", "Defender", ""], ["Volkswagen", "Beetle", "", 1965], ["Nissan", "Skyline", "GT-R"], ["Dodge", "Viper", ""]], o = {};
        for (const [brand, model, spec, year] of names) for (const lod of ["hi", "lo"]) { const g = Car3D.geometry(Car3D.look({ brand, model, spec, year: year || 2015, color: "Red" }), lod); let h = 0, n = 0; for (const k of Object.keys(g.slots).sort()) { const a = g.slots[k].attributes.position.array; n += a.length; for (let i = 0; i < a.length; i++) h = (h * 31 + Math.round(a[i] * 1e5)) | 0; } o[brand + model + spec + lod] = h + ":" + n; }
        return o;
      });
      await p.close();
    }
    console.log(tag, "[five lo, one hi] ms:", JSON.stringify(times)); await b.close(); s.close();
  }
  const bad = Object.keys(res.new).filter(k => res.new[k] !== res.old[k]); console.log(Object.keys(res.new).length, "shapes compared, changed:", bad);
})();
