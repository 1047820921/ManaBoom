/**
 * 用无头 Chrome 把 4 张幻灯片渲染为 1080x1920 PNG。
 *   node render.js
 * 输出位于 ./output/slide{n}.png
 */
const path = require("path");
const fs = require("fs");
const puppeteer = require("puppeteer");

const SLIDES = ["slide1", "slide2", "slide3", "slide4"];
const WIDTH = 1080;
const HEIGHT = 1920;

(async () => {
  const outDir = path.join(__dirname, "output");
  fs.mkdirSync(outDir, { recursive: true });

  const browser = await puppeteer.launch({
    headless: "new",
    args: [
      "--no-sandbox",
      "--disable-setuid-sandbox",
      "--font-render-hinting=medium",
      "--force-color-profile=srgb",
    ],
  });

  for (const name of SLIDES) {
    const page = await browser.newPage();
    await page.setViewport({
      width: WIDTH,
      height: HEIGHT,
      deviceScaleFactor: 1,
    });
    const url = "file://" + path.join(__dirname, "slides", `${name}.html`);
    await page.goto(url, { waitUntil: "networkidle0" });
    await new Promise((r) => setTimeout(r, 200));

    const file = path.join(outDir, `${name}.png`);
    await page.screenshot({
      path: file,
      type: "png",
      clip: { x: 0, y: 0, width: WIDTH, height: HEIGHT },
    });
    console.log("✔  rendered", file);
    await page.close();
  }

  await browser.close();
})();
