// Screenshot the architecture diagram HTML at 2x device scale (300dpi print quality).
// Diagrams embedded in ReportLab documents are the documented screenshot exception
// (sub-element, not the document itself).
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({
    viewport: { width: 1240, height: 300 },
    deviceScaleFactor: 2,
  });
  const target = 'file:///' + path.resolve(__dirname, 'diagram.html').replace(/\\/g, '/');
  await page.goto(target);
  await page.waitForTimeout(600); // let fonts settle
  await page.locator('.canvas').screenshot({ path: path.join(__dirname, 'diagram.png') });
  await browser.close();
  console.log('DIAGRAM_PNG_OK');
})();
