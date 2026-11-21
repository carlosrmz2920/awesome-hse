const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  for (const n of [1, 2, 3]) {
    await p.goto('file://' + path.resolve('carousel.html') + '?n=' + n);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
    await p.screenshot({ path: `../GreatLearning_Carousel_${n}_of_3.png` });
  }
  await b.close();
})();
