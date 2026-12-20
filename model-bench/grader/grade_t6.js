// Generic grader for the outcome-based dashboard (task t6). No checks for named widgets.
// Usage: node grade_t6.js <workDir> <outDir>
// Saves desktop.png (full page), fold.png (first 1440x900 screen), mobile.png and page_text.txt in outDir.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const [workDir, outDir] = process.argv.slice(2);
const axeSrc = fs.readFileSync(require.resolve('axe-core/axe.min.js', { paths: [path.join(__dirname, '..')] }), 'utf8');

(async () => {
  const file = path.join(workDir, 'index.html');
  const r = { exists: fs.existsSync(file), checks: {}, notes: [] };
  if (!r.exists) { r.checks_passed = 0; r.checks_total = 5; console.log(JSON.stringify(r)); return; }
  r.bytes = fs.statSync(file).size;
  const browser = await chromium.launch();
  try {
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    const consoleErrors = [], external = [];
    page.on('console', m => { if (m.type() === 'error') consoleErrors.push(m.text().slice(0, 200)); });
    page.on('pageerror', e => consoleErrors.push(String(e).slice(0, 200)));
    await page.route('**/*', route => {
      const u = route.request().url();
      if (u.startsWith('file:') || u.startsWith('data:') || u.startsWith('blob:') || u === 'about:blank') return route.continue();
      external.push(u.slice(0, 200)); return route.abort();
    });
    await page.goto('file://' + file, { waitUntil: 'load', timeout: 20000 });
    await page.waitForTimeout(1500);

    const info = await page.evaluate(() => ({
      text: document.body ? document.body.innerText : '',
      height: document.documentElement.scrollHeight,
      svgShapes: document.querySelectorAll('svg path, svg rect, svg circle, svg polyline, svg line').length,
      canvases: document.querySelectorAll('canvas').length,
    }));
    r.page_height = info.height; r.text_chars = info.text.length; r.svg_shapes = info.svgShapes; r.canvases = info.canvases;
    fs.writeFileSync(path.join(outDir, 'page_text.txt'), info.text);
    r.checks.renders_content = info.text.trim().length > 200;

    await page.screenshot({ path: path.join(outDir, 'fold.png') });
    await page.screenshot({ path: path.join(outDir, 'desktop.png'), fullPage: true });

    await page.addScriptTag({ content: axeSrc });
    const axe = await page.evaluate(async () => {
      const res = await window.axe.run(document, { resultTypes: ['violations'] });
      return res.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.length }));
    });
    r.axe_serious = axe.filter(v => ['serious', 'critical'].includes(v.impact)).reduce((s, v) => s + v.nodes, 0);
    r.axe_rules = axe.map(v => v.id);

    await page.setViewportSize({ width: 390, height: 844 });
    await page.waitForTimeout(700);
    const sw = await page.evaluate(() => document.documentElement.scrollWidth);
    r.mobile_scroll_width = sw;
    r.checks.mobile_no_hscroll = sw <= 392;
    await page.screenshot({ path: path.join(outDir, 'mobile.png'), fullPage: true });

    r.console_errors = consoleErrors;
    r.external_requests = external;
    r.checks.no_console_errors = consoleErrors.length === 0;
    r.checks.no_external = external.length === 0 && !/<script[^>]+src=["']https?:|<link[^>]+href=["']https?:/i.test(fs.readFileSync(file, 'utf8'));
    r.checks.single_file = true;
  } catch (e) {
    r.notes.push('grader error: ' + String(e).slice(0, 300));
  } finally {
    await browser.close();
  }
  r.checks_passed = Object.values(r.checks).filter(Boolean).length;
  r.checks_total = 5;
  console.log(JSON.stringify(r));
})();
