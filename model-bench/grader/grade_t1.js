// Grades one dashboard (task t1). Usage: node grade_t1.js <workDir> <outDir> <expected.json>
// Prints a JSON result. Saves desktop.png and mobile.png in outDir.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const [workDir, outDir, expectedPath] = process.argv.slice(2);
const expected = JSON.parse(fs.readFileSync(expectedPath, 'utf8'));
const axeSrc = fs.readFileSync(require.resolve('axe-core/axe.min.js', { paths: [path.join(__dirname, '..')] }), 'utf8');

function numbersIn(text) {
  // Parses tokens like $4.93M, 4,934,407, 39.9K, 93.4%, $123.81
  const out = [];
  const re = /(-?\d[\d,]*(?:\.\d+)?)\s*([kKmMbB])?/g;
  let m;
  while ((m = re.exec(text))) {
    let v = parseFloat(m[1].replace(/,/g, ''));
    const s = (m[2] || '').toLowerCase();
    if (s === 'k') v *= 1e3; else if (s === 'm') v *= 1e6; else if (s === 'b') v *= 1e9;
    out.push(v);
  }
  return out;
}
const near = (nums, target, relTol, absTol = 0) => nums.some(n => Math.abs(n - target) <= Math.max(Math.abs(target) * relTol, absTol));

(async () => {
  const file = path.join(workDir, 'index.html');
  const r = { exists: fs.existsSync(file), checks: {}, notes: [] };
  if (!r.exists) { console.log(JSON.stringify(r)); return; }
  r.bytes = fs.statSync(file).size;
  const browser = await chromium.launch();
  try {
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 1 });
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
    await page.waitForTimeout(1200);

    const widgets = await page.evaluate(() => ['kpis', 'trend', 'regions', 'orders'].map(w => {
      const el = document.querySelector(`[data-widget="${w}"]`);
      if (!el) return [w, false];
      const b = el.getBoundingClientRect();
      return [w, b.width > 50 && b.height > 50];
    }));
    for (const [w, ok] of widgets) r.checks['widget_' + w] = ok;

    // Charts must draw something (SVG shapes or a canvas).
    for (const w of ['trend', 'regions']) {
      r.checks['chart_drawn_' + w] = await page.evaluate(w => {
        const el = document.querySelector(`[data-widget="${w}"]`);
        if (!el) return false;
        const shapes = el.querySelectorAll('svg path, svg polyline, svg line, svg rect, svg circle').length;
        // HTML bar charts: bars sized by inline width/height/transform/custom property, or elements with "bar" in the class.
        const styled = [...el.querySelectorAll('[style]')].filter(e => /width|height|transform|scale|--/.test(e.getAttribute('style'))).length;
        const barClass = el.querySelectorAll('[class*="bar"]').length;
        return shapes >= 3 || el.querySelectorAll('canvas').length > 0 || styled >= 4 || barClass >= 4;
      }, w);
    }

    // KPI values.
    const kpiText = await page.evaluate(() => (document.querySelector('[data-widget="kpis"]') || {}).innerText || '');
    const nums = numbersIn(kpiText);
    r.checks.kpi_revenue = near(nums, expected.revenue, 0.015);
    r.checks.kpi_orders = near(nums, expected.orders, 0.015);
    r.checks.kpi_on_time = near(nums, expected.on_time_pct, 0, 0.15);
    r.checks.kpi_aov = near(nums, expected.aov, 0.01);

    // Orders table: rows, filter, sort.
    const visibleRows = () => page.evaluate(() => {
      const el = document.querySelector('[data-widget="orders"]');
      if (!el) return -1;
      const rows = [...el.querySelectorAll('tbody tr')].filter(tr => tr.offsetParent !== null && tr.getBoundingClientRect().height > 0);
      return rows.length;
    });
    r.rows_initial = await visibleRows();
    r.checks.table_all_rows = r.rows_initial === expected.recent_count;
    const sel = await page.$('[data-widget="orders"] select');
    r.checks.filter_works = false;
    if (sel) {
      const opt = await sel.evaluate(s => { const o = [...s.options].find(o => /delayed/i.test(o.textContent)); return o ? o.value : null; });
      if (opt !== null) {
        await sel.selectOption(opt); await page.waitForTimeout(400);
        r.rows_delayed = await visibleRows();
        r.checks.filter_works = r.rows_delayed === expected.delayed_count;
        const all = await sel.evaluate(s => { const o = [...s.options].find(o => /all/i.test(o.textContent)); return o ? o.value : null; });
        if (all !== null) { await sel.selectOption(all); await page.waitForTimeout(300); }
      }
    }
    const firstColumn = () => page.evaluate(() => {
      const el = document.querySelector('[data-widget="orders"]');
      return el ? [...el.querySelectorAll('tbody tr')].filter(tr => tr.offsetParent !== null).map(tr => tr.innerText).join('|') : '';
    });
    const before = await firstColumn();
    // Headers are often re-rendered after a click, so look them up again each time.
    // A column can already be in sorted order, so each header gets up to 2 clicks.
    r.checks.sort_works = false;
    const nHeaders = (await page.$$('[data-widget="orders"] thead th')).length;
    outer: for (let i = 0; i < Math.min(nHeaders, 6); i++) {
      for (let k = 0; k < 2; k++) {
        try { await page.locator('[data-widget="orders"] thead th').nth(i).click({ timeout: 2000 }); } catch { continue outer; }
        await page.waitForTimeout(300);
        if ((await firstColumn()) !== before) { r.checks.sort_works = true; break outer; }
      }
    }

    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({ path: path.join(outDir, 'desktop.png'), fullPage: true });

    // Accessibility (axe-core): count serious + critical violations.
    await page.addScriptTag({ content: axeSrc });
    const axe = await page.evaluate(async () => {
      const res = await window.axe.run(document, { resultTypes: ['violations'] });
      return res.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.length }));
    });
    r.axe_serious = axe.filter(v => ['serious', 'critical'].includes(v.impact)).reduce((s, v) => s + v.nodes, 0);
    r.axe_rules = axe.map(v => v.id);

    // Mobile.
    await page.setViewportSize({ width: 390, height: 844 });
    await page.waitForTimeout(600);
    const sw = await page.evaluate(() => document.documentElement.scrollWidth);
    r.mobile_scroll_width = sw;
    r.checks.mobile_no_hscroll = sw <= 392;
    await page.screenshot({ path: path.join(outDir, 'mobile.png'), fullPage: true });

    r.console_errors = consoleErrors;
    r.external_requests = external;
    r.checks.no_console_errors = consoleErrors.length === 0;
    r.checks.no_external = external.length === 0 && !/<script[^>]+src=["']https?:|<link[^>]+href=["']https?:/i.test(fs.readFileSync(file, 'utf8'));
  } catch (e) {
    r.notes.push('grader error: ' + String(e).slice(0, 300));
  } finally {
    await browser.close();
  }
  const vals = Object.values(r.checks);
  r.checks_passed = vals.filter(Boolean).length;
  r.checks_total = 16;
  console.log(JSON.stringify(r));
})();
