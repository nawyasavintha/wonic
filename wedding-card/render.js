// Renders card.html into print files for each card size.
//   node render.js     -> output/<size>/...
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

// A4 cut into three: along the long side (99 x 210) and along the short side (70 x 297)
const SIZES = [[99, 210], [70, 297]];
const BLEED = 3;
const url = q => 'file://' + path.join(__dirname, 'card.html') + q;

(async () => {
  const browser = await browser_();
  for (const [w, h] of SIZES) {
    const tag = `${w}x${h}mm`, out = path.join(__dirname, 'output', tag);
    fs.mkdirSync(out, { recursive: true });
    const page = await browser.newPage();
    page.on('pageerror', e => console.error('page error:', e.message));

    for (const bleed of [0, BLEED]) {
      await page.goto(url(`?size=${w}x${h}&bleed=${bleed}`));
      await page.waitForFunction(() => window.__ready);
      const fit = await page.evaluate(() => {
        const mm = 96 / 25.4, c = document.querySelector('.content'), trim = document.querySelector('.trim').getBoundingClientRect();
        const kids = [...c.querySelectorAll('.blk > *')];
        const wide = kids.filter(k => k.scrollWidth > c.clientWidth + 1).map(k => k.className);
        const bottom = Math.max(...kids.map(k => k.getBoundingClientRect().bottom));
        return { bottomMm: +((bottom - trim.top) / mm).toFixed(1), wide };
      });
      if (fit.wide.length) throw new Error(`${tag}: text too wide in ${fit.wide.join(', ')}`);
      if (fit.bottomMm > h - 6) throw new Error(`${tag}: text runs too low (${fit.bottomMm} mm)`);
      const file = bleed ? `wedding-card-${tag}-print-${BLEED}mm-bleed.pdf` : `wedding-card-${tag}.pdf`;
      await page.pdf({ path: path.join(out, file), printBackground: true, preferCSSPageSize: true,
        width: `${w + 2 * bleed}mm`, height: `${h + 2 * bleed}mm`, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
      console.log(`${tag}/${file}  (text ends at ${fit.bottomMm} of ${h} mm)`);
    }

    // Three cards on one A4 sheet (cut along the marks)
    await page.goto(url(`?size=${w}x${h}&nup=3`));
    await page.waitForFunction(() => window.__ready);
    const a4 = `wedding-card-${tag}-3-on-A4.pdf`;
    await page.pdf({ path: path.join(out, a4), printBackground: true, preferCSSPageSize: true,
      width: `${w * 3}mm`, height: `${h}mm`, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
    console.log(`${tag}/${a4}`);

    // 300 dpi PNG preview
    const ctx = await browser.newContext({ viewport: { width: Math.round(w / 25.4 * 96) + 2, height: Math.round(h / 25.4 * 96) + 2 }, deviceScaleFactor: 300 / 96 });
    const p2 = await ctx.newPage();
    await p2.goto(url(`?size=${w}x${h}`));
    await p2.waitForFunction(() => window.__ready);
    await p2.addStyleTag({ content: '.sheet{margin:0!important;box-shadow:none!important}' });
    await (await p2.$('.sheet')).screenshot({ path: path.join(out, `wedding-card-${tag}-300dpi.png`) });
    console.log(`${tag}/wedding-card-${tag}-300dpi.png`);
    await ctx.close(); await page.close();
  }
  await browser.close();
})().catch(e => { console.error(e.message); process.exit(1); });

function browser_() { return chromium.launch(); }
