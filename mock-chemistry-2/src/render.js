const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const jobs = process.argv.slice(2); // name:footer(0/1)
  for (const j of jobs) {
    const [name, foot] = j.split(':');
    await page.goto('file://' + path.resolve(__dirname, name + '.html'));
    await page.evaluate(() => document.fonts.ready);
    await page.pdf({
      path: path.resolve(__dirname, '../build', name + '.pdf'),
      format: 'A4', printBackground: true, preferCSSPageSize: true,
      displayHeaderFooter: foot === '1',
      headerTemplate: '<div></div>',
      footerTemplate: '<div style="width:100%;text-align:center;font-size:10px;font-family:IPAMincho">−&nbsp;<span class="pageNumber"></span>&nbsp;−</div>',
    });
  }
  await browser.close();
})();
