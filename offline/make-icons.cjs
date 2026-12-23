// Renders offline/icon.js to the PNG sizes the Home Screen needs. Run after changing the drawing; the PNGs are kept in offline/icons/.
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => {
  const browser = await chromium.launch(), page = await browser.newPage();
  await page.addScriptTag({ path: path.join(__dirname, "icon.js") });
  for (const size of [180, 192, 512]) {
    const url = await page.evaluate(n => { const c = document.createElement("canvas"); c.width = c.height = n; drawIcon(c.getContext("2d"), n); return c.toDataURL("image/png"); }, size);
    fs.writeFileSync(path.join(__dirname, "icons", `icon-${size}.png`), Buffer.from(url.split(",")[1], "base64"));
  }
  await browser.close();
})();
