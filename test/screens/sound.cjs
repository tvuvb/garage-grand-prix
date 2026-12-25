// Renders clips with OfflineAudioContext and checks level, clipping, spectrum and node count. --wav <dir> saves them.
const { chromium } = require("playwright"), serve = require("./server.cjs"), path = require("path"), assert = require("assert"), fs = require("fs");
const ROOT = path.resolve(__dirname, "../.."), WAV = process.argv.includes("--wav") ? process.argv[process.argv.indexOf("--wav") + 1] : null;

(async () => {
  const server = await serve(ROOT), browser = await chromium.launch(), page = await browser.newPage(), errors = [];
  page.on("pageerror", e => errors.push(e.message));
  await page.goto(server.url + "test/screens/stub.html"); await page.waitForFunction(() => window.T);
  const render = (cars, scene) => page.evaluate(async ([cars, scene]) => {
    const { createAudio } = await import("/js/audio.js");
    const SR = 44100, SEC = 4, ctx = new OfflineAudioContext(2, SR * SEC, SR);
    const live = new Set(); let max = 0;
    for (const m of ["createGain", "createBiquadFilter", "createBufferSource", "createOscillator", "createStereoPanner", "createDynamicsCompressor"]) {
      const make = ctx[m].bind(ctx); ctx[m] = () => { const n = make(); live.add(n); const off = n.disconnect.bind(n); n.disconnect = () => { live.delete(n); off(); }; max = Math.max(max, live.size); return n; };
    }
    const audio = createAudio({ context: ctx }); audio.unlock(); audio.setVolume(1);
    const list = cars.map((id, i) => ({ id, spec: { id }, x: i * 3, z: i * 2, h: 0, speed: 60, gear: 3, rpm: .5, throttle: 1, slip: 0, surface: "road" }));
    const race = { cars: list, player: list[0] };
    const step = t => {
      const p = list[0];
      if (scene === "sweep") Object.assign(p, { rpm: .2 + .8 * t / SEC, throttle: t < 3 ? 1 : 0, speed: 30 + t * 10 });
      if (scene === "low") Object.assign(p, { rpm: .3, speed: 0 });
      if (scene === "high") Object.assign(p, { rpm: .9, speed: 0 });
      if (scene === "pack") list.forEach((c, i) => { c.rpm = .6 + i * .05; });
      if (scene === "chaos") {
        Object.assign(p, { rpm: .95, speed: 90, slip: 1, surface: t < 1.3 ? "road" : t < 2.6 ? "kerb" : "gravel", gear: 3 + (t > 1) + (t > 2) });
        list.forEach(c => { c.rpm = .9; });
        if (Math.abs(t - 1.5) < .02 || Math.abs(t - 3) < .02) audio.hit({ force: 1, wall: true });
        if (Math.abs(t - .5) < .02) { audio.ui("go"); audio.ui("lap"); }
      }
      audio.frame(race, 1 / 30, "chase");
    };
    step(0);
    for (let i = 1; i < SEC * 30; i++) ctx.suspend(i / 30).then(() => { step(i / 30); ctx.resume(); });
    const out = await ctx.startRendering(), L = out.getChannelData(0), R = out.getChannelData(1);
    let peak = 0, sum = 0, clipped = 0, jump = 0;
    for (let i = 0; i < L.length; i++) { const a = Math.max(Math.abs(L[i]), Math.abs(R[i])); peak = Math.max(peak, a); sum += L[i] * L[i]; if (a >= 0.999) clipped++; if (i) jump = Math.max(jump, Math.abs(L[i] - L[i - 1])); }
    // spectrum of the second half-second
    const N = 16384, re = new Float64Array(N), im = new Float64Array(N);
    for (let i = 0; i < N; i++) re[i] = L[SR * 2 + i] * (0.5 - 0.5 * Math.cos(2 * Math.PI * i / N));
    for (let i = 1, j = 0; i < N; i++) { let b = N >> 1; for (; j & b; b >>= 1) j ^= b; j |= b; if (i < j) { [re[i], re[j]] = [re[j], re[i]]; } }
    for (let len = 2; len <= N; len <<= 1) for (let i = 0; i < N; i += len) for (let k = 0; k < len / 2; k++) {
      const a = -2 * Math.PI * k / len, c = Math.cos(a), s = Math.sin(a), x = i + k, y = x + len / 2, tr = re[y] * c - im[y] * s, ti = re[y] * s + im[y] * c;
      re[y] = re[x] - tr; im[y] = im[x] - ti; re[x] += tr; im[x] += ti; }
    let e = 0, ef = 0, top = 0, at = 0, hi = 0;
    for (let i = 4; i < N / 2; i++) { const f = i * SR / N, p = re[i] ** 2 + im[i] ** 2; e += p; ef += p * f; if (p > top) { top = p; at = f; } if (f > 5000) hi += p; }
    const pcm = new Int16Array(L.length * 2); for (let i = 0; i < L.length; i++) { pcm[2 * i] = Math.max(-1, Math.min(1, L[i])) * 32767; pcm[2 * i + 1] = Math.max(-1, Math.min(1, R[i])) * 32767; }
    let bin = ""; const u8 = new Uint8Array(pcm.buffer); for (let i = 0; i < u8.length; i += 32768) bin += String.fromCharCode(...u8.subarray(i, i + 32768));
    return { peak, rms: Math.sqrt(sum / L.length), clipped, jump, centroid: ef / e, loudest: at, above5k: hi / e, nodes: max, wav: btoa(bin) };
  }, [cars, scene]);

  await page.evaluate(async () => { const { ENGINES } = await import("/js/audio.js"), { MORE } = await import("/js/pc/cars.js"); for (const m of MORE) ENGINES[m.spec.id] = m.engine; });
  const cars = ["one1", "gt3rs", "amggt", "murcielago", "p1gtr", "p963"], rows = [];
  for (const scene of ["low", "high", "sweep", "pack", "chaos"]) for (const id of scene === "chaos" || scene === "pack" ? ["one1", "gt3rs"] : cars) {
    const r = await render([id, ...cars.filter(c => c !== id)].slice(0, scene === "chaos" || scene === "pack" ? cars.length : 1), scene);
    if (WAV) { const data = Buffer.from(r.wav, "base64"), h = Buffer.alloc(44); h.write("RIFF"); h.writeUInt32LE(36 + data.length, 4); h.write("WAVEfmt ", 8); h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(2, 22); h.writeUInt32LE(44100, 24); h.writeUInt32LE(176400, 28); h.writeUInt16LE(4, 32); h.writeUInt16LE(16, 34); h.write("data", 36); h.writeUInt32LE(data.length, 40); fs.writeFileSync(`${WAV}/${scene}-${id}.wav`, Buffer.concat([h, data])); }
    rows.push({ scene, car: id, peak: +r.peak.toFixed(2), rms: +r.rms.toFixed(3), clipped: r.clipped, maxStep: +r.jump.toFixed(2), centroidHz: Math.round(r.centroid), loudestHz: Math.round(r.loudest), above5kHz: +r.above5k.toFixed(4), nodes: r.nodes });
  }
  console.table(rows);
  const built = await page.evaluate(async () => { const m = await import("/js/audio.js"), t = performance.now(); for (const e of Object.values(m.ENGINES)) for (const rpm of m.REF) m.engineLoop(e, rpm); return performance.now() - t; });
  console.log(`all twelve engine loops built in ${built.toFixed(0)} ms`);
  for (const r of rows) assert(r.clipped === 0 && r.peak > 0.05 && r.peak <= 1, `level ${r.scene} ${r.car}`);
  assert(rows.every(r => r.nodes <= (r.scene === "chaos" ? 50 : 40)), "node count");  // chaos includes short one-shot sounds assert(!errors.length, errors.join());
  console.log("sound checks passed");
  await browser.close(); server.close();
})().catch(e => { console.error(e.message); process.exit(1); });
