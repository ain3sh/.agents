// Playwright capture helper for design-doc HTML files.
//
// Usage:
//   node screenshot.js <abs-path-to-html> [out-dir] [--sample] [--print]
//
// Default (full sweep), to <out-dir> (default /tmp/doc-previews):
//   scroll-NN.png          single-scroll page segments at 1360px, 2x DPR
//   scroll-<view>-NN.png   segments per [data-view] panel in a multi-view hub
// --sample: hero viewport plus the first instance of each component present
//   (across all [data-view] panels if multi-view).
// --print: also writes doc.pdf with print media (A4) for a pagination check.
//
// Every run fails on console.error / pageerror and checks horizontal overflow
// at 1360px and 390px. Captures run with reduced motion and every <details>
// opened, so collapsed content is checked too.

const path = require('path');
const fs = require('fs');
const { loadModule, launchBrowser, fileUrl, parseArgs, CAPTURE_CSS } = require('./lib');

const { chromium } = loadModule('playwright');

const VIEWPORT_W = 1360;
const MOBILE_W = 390;
const SEG_HEIGHT = 1400;
const SETTLE_MS = 1500;
const VIEW_SETTLE_MS = 250;
const SCROLL_SETTLE_MS = 250;

const COMPONENTS = [
  ['metrics', '.metrics'],
  ['headline', '.headline'],
  ['interactive', '[data-interactive]'],
  ['entries', '.entries'],
  ['findings', '.findings'],
  ['panels', '.two-col'],
  ['timeline', '.timeline'],
  ['stages', '.stages'],
  ['table', '.table-wrap, table'],
  ['chart', 'figure.chart'],
  ['bars', '.bars'],
  ['diagram', 'figure.diagram'],
  ['figure', '.iso-figure'],
  ['decision', '.decision'],
  ['code', 'pre'],
  ['callout', '.callout'],
  ['questions', 'ol.numbered'],
  ['log', 'details'],
];

async function activateView(page, viewKey) {
  await page.evaluate((key) => {
    location.hash = `#${key}`;
  }, viewKey);
  await page.waitForTimeout(VIEW_SETTLE_MS);
  await page.evaluate(() => {
    document.querySelectorAll('details').forEach((d) => { d.open = true; });
    window.scrollTo(0, 0);
  });
  await page.waitForTimeout(100);
}

async function checkOverflow(page, width, label) {
  await page.setViewportSize({ width, height: 900 });
  await page.waitForTimeout(100);
  const { scrollWidth, innerWidth } = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
  }));
  return scrollWidth > innerWidth + 1 ? `${label}@${width}px (scrollWidth=${scrollWidth} > ${innerWidth})` : null;
}

(async () => {
  const { positional, options } = parseArgs(process.argv.slice(2));
  const [arg, outDir = '/tmp/doc-previews'] = positional;
  if (!arg) {
    console.error('Usage: node screenshot.js <abs-path-to-html> [out-dir] [--sample] [--print]');
    process.exit(1);
  }
  fs.mkdirSync(outDir, { recursive: true });
  for (const name of fs.readdirSync(outDir)) {
    if (/^(?:scroll-(?:[a-z0-9_-]+-)?\d{2,}|sample-\d{2,}-.+)\.png$|^doc\.pdf$/.test(name)) {
      fs.unlinkSync(path.join(outDir, name));
    }
  }

  const errors = [];
  const browser = await launchBrowser(chromium);
  const context = await browser.newContext({
    viewport: { width: VIEWPORT_W, height: SEG_HEIGHT },
    deviceScaleFactor: 2,
    colorScheme: 'dark',
    reducedMotion: 'reduce',
  });
  const page = await context.newPage();
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(`console.error: ${msg.text()}`);
  });

  await page.goto(fileUrl(arg), { waitUntil: 'networkidle' });
  await page.addStyleTag({ content: CAPTURE_CSS });
  await page.evaluate(() => document.querySelectorAll('details').forEach((d) => { d.open = true; }));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(SETTLE_MS);

  const views = await page.evaluate(() =>
    Array.from(document.querySelectorAll('[data-view]'))
      .map((el) => el.getAttribute('data-view'))
      .filter(Boolean)
  );

  const overflows = [];

  if (options.sample) {
    await page.screenshot({ path: path.join(outDir, 'sample-00-hero.png') });
    const found = ['hero'];
    const sampled = new Set();
    let i = 1;
    const targets = views.length ? views : [null];
    for (const v of targets) {
      if (v) {
        await activateView(page, v);
        await page.screenshot({ path: path.join(outDir, `sample-00-view-${v}.png`) });
        found.push(`view:${v}`);
      }
      for (const [label, selector] of COMPONENTS) {
        if (sampled.has(label)) continue;
        const visibleSelector = selector.split(',').map((s) => `${s.trim()}:visible`).join(', ');
        const el = page.locator(visibleSelector).first();
        if ((await el.count()) === 0 || !(await el.isVisible())) continue;
        await el.scrollIntoViewIfNeeded();
        const box = await el.boundingBox();
        if (!box || box.height <= 0) continue;
        const scrollY = await page.evaluate(() => window.scrollY);
        const pad = 24;
        await page.screenshot({
          path: path.join(outDir, `sample-${String(i++).padStart(2, '0')}-${label}.png`),
          fullPage: true,
          clip: {
            x: 0,
            y: Math.max(0, box.y + scrollY - pad),
            width: VIEWPORT_W,
            height: Math.min(box.height + 2 * pad, SEG_HEIGHT),
          },
        });
        sampled.add(label);
        found.push(label);
      }
    }
    console.log(`sampled ${found.join(', ')}`);
  } else if (views.length) {
    for (const v of views) {
      await activateView(page, v);
      const totalHeight = await page.evaluate(() => document.documentElement.scrollHeight);
      let count = 0;
      for (let y = 0; y < totalHeight; y += SEG_HEIGHT, count++) {
        await page.evaluate((scrollY) => window.scrollTo(0, scrollY), y);
        await page.waitForTimeout(SCROLL_SETTLE_MS);
        await page.screenshot({ path: path.join(outDir, `scroll-${v}-${String(count).padStart(2, '0')}.png`) });
      }
      console.log(`view ${v}: scrollHeight ${totalHeight}, ${count} segments`);
    }
  } else {
    const totalHeight = await page.evaluate(() => document.documentElement.scrollHeight);
    let count = 0;
    for (let y = 0; y < totalHeight; y += SEG_HEIGHT, count++) {
      await page.evaluate((scrollY) => window.scrollTo(0, scrollY), y);
      await page.waitForTimeout(SCROLL_SETTLE_MS);
      await page.screenshot({ path: path.join(outDir, `scroll-${String(count).padStart(2, '0')}.png`) });
    }
    console.log(`scrollHeight ${totalHeight}, ${count} segments`);
  }

  // Horizontal overflow check across desktop (1360px) and mobile (390px).
  const checkTargets = views.length ? views : [null];
  for (const v of checkTargets) {
    if (v) await activateView(page, v);
    for (const w of [VIEWPORT_W, MOBILE_W]) {
      const hit = await checkOverflow(page, w, v || 'page');
      if (hit) overflows.push(hit);
    }
  }
  await page.setViewportSize({ width: VIEWPORT_W, height: SEG_HEIGHT });

  if (options.print) {
    await page.evaluate(() => {
      document.querySelectorAll('details').forEach((d) => { d.open = true; });
    });
    await page.emulateMedia({ media: 'print' });
    await page.pdf({ path: path.join(outDir, 'doc.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
    console.log('wrote doc.pdf');
  }

  await browser.close();
  console.log('out:', outDir);

  if (errors.length) {
    console.error(`runtime errors (${errors.length}):\n  ${errors.join('\n  ')}`);
  }
  if (overflows.length) {
    console.error(`horizontal overflow (${overflows.length}):\n  ${overflows.join('\n  ')}`);
  }
  if (errors.length || overflows.length) process.exit(1);
})();
