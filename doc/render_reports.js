const { chromium } = require('playwright');
const path = require('path');
const { pathToFileURL } = require('url');

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
  const page = await browser.newPage({
    viewport: { width: 1240, height: 300 },
    deviceScaleFactor: 2,
  });
  const target = pathToFileURL(path.join(__dirname, 'diagram.html')).href;
  await page.goto(target);
  await page.evaluate(() => document.fonts.ready);
  await page.locator('.canvas').screenshot({ path: path.join(__dirname, 'diagram.png') });
  const report = path.resolve(__dirname, '..', 'report');
  await page.goto(pathToFileURL(path.join(report, 'dashboard.html')).href);
  await page.pdf({
    path: path.join(report, 'dashboard.pdf'),
    format: 'A4',
    printBackground: true,
    preferCSSPageSize: true,
  });
  await browser.close();
})();
