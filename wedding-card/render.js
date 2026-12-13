// Renders card.html into print files.
//   node render.js            -> output/ (A5 PDF, A5 + 3mm bleed PDF, PNG preview)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const OUT = path.join(__dirname, 'output');
const url = q => 'file://' + path.join(__dirname, 'card.html') + q;

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage();
  page.on('pageerror', e => console.error('page error:', e.message));

  for (const [bleed, file] of [[0, 'wedding-card-A5.pdf'], [3, 'wedding-card-A5-print-3mm-bleed.pdf']]) {
    await page.goto(url(`?bleed=${bleed}`));
    await page.waitForFunction(() => window.__ready);
    // Safety check: the text column must end inside the 8 mm bottom margin.
    const fit = await page.evaluate(() => {
      const c = document.getElementById('content'), last = c.lastElementChild;
      const mm = 96 / 25.4, trim = document.getElementById('trim').getBoundingClientRect();
      return { textBottomMm: +((last.getBoundingClientRect().bottom - trim.top) / mm).toFixed(1) };
    });
    if (fit.textBottomMm > 202) throw new Error(`Text runs too low (${fit.textBottomMm} mm) – shorten the text or reduce a font size.`);
    console.log(`${file}: text ends at ${fit.textBottomMm} mm of 210 mm`);
    await page.pdf({
      path: path.join(OUT, file), printBackground: true, preferCSSPageSize: true,
      width: `${148 + 2 * bleed}mm`, height: `${210 + 2 * bleed}mm`, margin: { top: 0, right: 0, bottom: 0, left: 0 },
    });
  }

  // High-resolution PNG (300 dpi) for WhatsApp / Facebook sharing or digital printing
  const px = Math.round(148 / 25.4 * 96), py = Math.round(210 / 25.4 * 96);
  const ctx = await browser.newContext({ viewport: { width: px, height: py }, deviceScaleFactor: 300 / 96 });
  const p2 = await ctx.newPage();
  await p2.goto(url('?bleed=0'));
  await p2.waitForFunction(() => window.__ready);
  await p2.addStyleTag({ content: '#sheet{margin:0!important;box-shadow:none!important}' });
  await (await p2.$('#sheet')).screenshot({ path: path.join(OUT, 'wedding-card-A5-300dpi.png') });
  console.log('wedding-card-A5-300dpi.png');
  await browser.close();
})();
