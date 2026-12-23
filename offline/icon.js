// The app icon, drawn in code: the grey die-cast car head-on, sitting on a painted Monza kerb in late sun.
// drawIcon(ctx, size) works on any 2D canvas; offline/make-icons.cjs renders it to PNG.
function drawIcon(g, size) {
  g.scale(size / 512, size / 512);
  const fill = (style, path) => { g.fillStyle = style; g.beginPath(); path(); g.fill(); };
  const box = (x, y, w, h, r, style) => fill(style, () => g.roundRect(x, y, w, h, r));
  const poly = (style, pts) => fill(style, () => pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)));
  const grad = (y0, y1, ...stops) => { const s = g.createLinearGradient(0, y0, 0, y1); stops.forEach((c, i) => s.addColorStop(i / (stops.length - 1), c)); return s; };
  // evening sky, tree line, tarmac
  box(0, 0, 512, 512, 0, grad(0, 300, "#f7a51c", "#ffd36b", "#ffeabb"));
  for (let x = -10, i = 0; x < 540; x += 46, i++) fill("#1b4a30", () => g.arc(x, 290 - (i * 37 % 23), 40 + (i * 13 % 17), 0, 7));
  box(0, 292, 512, 220, 0, "#3d4449");
  // kerb across the foreground
  g.save(); g.beginPath(); g.rect(0, 392, 512, 74); g.clip();
  for (let x = -100, i = 0; x < 620; x += 74, i++) poly(["#c8281e", "#fbfbf8", "#1d6b43", "#fbfbf8"][i % 4], [[x + 36, 392], [x + 112, 392], [x + 76, 466], [x, 466]]);
  g.restore();
  box(0, 466, 512, 46, 0, "#2c3236");
  fill("#00000066", () => g.ellipse(256, 420, 200, 22, 0, 0, 7));
  // tyres
  box(70, 318, 78, 100, 20, "#15181a"); box(364, 318, 78, 100, 20, "#15181a");
  // roof and windscreen
  poly("#5d656c", [[150, 238], [196, 148], [316, 148], [362, 238]]);
  poly(grad(160, 236, "#2b3a46", "#11181e"), [[172, 232], [208, 166], [304, 166], [340, 232]]);
  poly("#ffffff38", [[200, 222], [228, 172], [252, 172], [224, 222]]);
  // mirrors
  box(104, 212, 52, 28, 12, "#7d868e"); box(356, 212, 52, 28, 12, "#7d868e");
  // body
  fill(grad(222, 396, "#cdd3d8", "#8d959d", "#666e76"), () => {
    g.moveTo(98, 372); g.bezierCurveTo(88, 290, 118, 246, 170, 232); g.quadraticCurveTo(256, 214, 342, 232);
    g.bezierCurveTo(394, 246, 424, 290, 414, 372); g.quadraticCurveTo(410, 392, 386, 392); g.lineTo(126, 392); g.quadraticCurveTo(102, 392, 98, 372);
  });
  poly("#3a4046", [[228, 230], [284, 230], [306, 312], [206, 312]]);       // carbon bonnet centre
  poly("#f2740f", [[104, 372], [408, 372], [402, 384], [110, 384]]);       // orange stripe
  // lamps and intake
  poly("#fff6d6", [[116, 298], [186, 312], [180, 330], [118, 320]]); poly("#fff6d6", [[396, 298], [326, 312], [332, 330], [394, 320]]);
  box(178, 334, 156, 36, 12, "#1b2024");
  for (let x = 196; x < 318; x += 22) box(x, 342, 8, 20, 3, "#3f484f");
  box(92, 386, 328, 12, 6, "#171a1d");                                     // splitter
}
