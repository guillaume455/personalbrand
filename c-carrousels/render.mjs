// Exporte un carrousel en images 1080 x 1350.
// node render.mjs <carrousel> [dossier]   (serveur local : python3 -m http.server 8774 dans ce dossier)
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW || '/opt/node-tools/node_modules/playwright');
const [c, out = `../exports/carrousels/${process.argv[2]}`] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
await page.goto(`http://127.0.0.1:8774/carrousel.html?c=${c}&s=1`);
await page.evaluate(() => window.ready);
const nb = await page.evaluate(() => window.NB);
for (let s = 1; s <= nb; s++) {
  await page.goto(`http://127.0.0.1:8774/carrousel.html?c=${c}&s=${s}`);
  await page.evaluate(() => window.ready);
  const f = `${out}/${c}_${String(s).padStart(2, '0')}.png`;
  await page.locator('.slide').screenshot({ path: f });
  console.log(f);
}
await browser.close();
