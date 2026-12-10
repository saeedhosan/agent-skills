#!/usr/bin/env node
// Render a resume HTML file to PDF with headless Chromium and report layout checks.
//
// Usage:
//   node render.mjs <resume.html> <resume.pdf> [--fit] [--max-pages 1]
//
// --fit       Adjust only spacing (--gap 0.6–1.5) and line height (--line 1.15–1.35) so the
//             content fills 96–99.5% of the last page without overflowing, and write the
//             values back into the HTML file. Font sizes and margins are never changed.
//             If spacing alone can't get there, status is overflow (cut content) or
//             underfill (add content).
//
// Prints a JSON report:
//   pages, fill (last page, %), status (ok | overflow | underfill),
//   singleWordLines (lines ending on one leftover word), line, gap, fonts (actually rendered),
//   hint (what to change when status is not ok).
//
// Needs Playwright: `npm i -D playwright && npx playwright install chromium`
// (or a global install). Falls back to a system Chrome if Playwright's browser is missing.

import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { createRequire } from "node:module";

const args = process.argv.slice(2);
const [htmlArg, pdfArg] = args.filter((a) => !a.startsWith("--") && !/^\d+$/.test(a));
const fit = args.includes("--fit");
const maxPagesIdx = args.indexOf("--max-pages");
const maxPages = maxPagesIdx >= 0 ? Number(args[maxPagesIdx + 1]) : 1;
if (!htmlArg || !pdfArg) {
  console.error("Usage: node render.mjs <resume.html> <resume.pdf> [--fit] [--max-pages 1]");
  process.exit(2);
}
const htmlPath = resolve(htmlArg);
const pdfPath = resolve(pdfArg);

async function loadChromium() {
  const tries = ["playwright", "playwright-core"];
  for (const name of tries) {
    try { return (await import(name)).chromium; } catch {}
    try { return createRequire(import.meta.url)(name).chromium; } catch {}
    try {
      const { execSync } = await import("node:child_process");
      const root = execSync("npm root -g", { encoding: "utf8" }).trim();
      return createRequire(root + "/")(name).chromium;
    } catch {}
  }
  console.error("Playwright not found. Run: npm i -D playwright && npx playwright install chromium");
  process.exit(3);
}

async function launch(chromium) {
  try { return await chromium.launch(); } catch (e) {
    for (const channel of ["chrome", "msedge"]) {
      try { return await chromium.launch({ channel }); } catch {}
    }
    for (const p of ["/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
      "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]) {
      try { return await chromium.launch({ executablePath: p }); } catch {}
    }
    throw e;
  }
}

const measure = () => {
  const pageEl = document.querySelector(".page") || document.body;
  const probe = document.createElement("div");
  probe.style.cssText = "position:absolute;visibility:hidden;height:var(--page-height);width:1px";
  document.body.appendChild(probe);
  const pageH = probe.getBoundingClientRect().height;
  probe.remove();
  const contentH = pageEl.getBoundingClientRect().height;
  const pages = Math.max(1, Math.ceil((contentH - 0.5) / pageH));
  const lastFill = (contentH - (pages - 1) * pageH) / pageH;

  // Lines that end on a single word.
  const single = [];
  for (const el of pageEl.querySelectorAll("p, li, .contact, .headline")) {
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const words = [];
    let node;
    while ((node = walker.nextNode())) {
      const re = /\S+/g; let m;
      while ((m = re.exec(node.data))) {
        const r = document.createRange();
        r.setStart(node, m.index); r.setEnd(node, m.index + m[0].length);
        const rect = r.getClientRects()[0];
        if (rect) words.push({ w: m[0], top: Math.round(rect.top) });
      }
    }
    if (!words.length) continue;
    const tops = [...new Set(words.map((x) => x.top))].sort((a, b) => a - b);
    // Merge tops within 3px (bold/inline differences).
    const lines = [];
    for (const t of tops) if (!lines.length || t - lines[lines.length - 1] > 3) lines.push(t);
    if (lines.length < 2) continue;
    const last = lines[lines.length - 1];
    const lastWords = words.filter((x) => x.top >= last - 3);
    if (lastWords.length === 1) single.push(`${el.textContent.trim().slice(0, 60)}… → "${lastWords[0].w}"`);
  }
  return { pages, fill: lastFill, single };
};

const chromium = await loadChromium();
const browser = await launch(chromium);
const page = await browser.newPage();
await page.emulateMedia({ media: "print" });
await page.goto(pathToFileURL(htmlPath).href, { waitUntil: "networkidle" });
const pageWidthPx = await page.evaluate(() => {
  const p = document.createElement("div");
  p.style.cssText = "position:absolute;width:var(--page-width)";
  document.body.appendChild(p);
  const w = p.getBoundingClientRect().width; p.remove(); return Math.round(w);
});
await page.setViewportSize({ width: pageWidthPx || 816, height: 1100 });

const getVar = (name) => page.evaluate((n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim(), name);
const setVars = (line, gap) => page.evaluate(([l, g]) => {
  document.documentElement.style.setProperty("--line", String(l));
  document.documentElement.style.setProperty("--gap", String(g));
}, [line, gap]);

let line = parseFloat(await getVar("--line")) || 1.25;
let gap = parseFloat(await getVar("--gap")) || 1;
let m = await page.evaluate(measure);

if (fit) {
  const LO = 0.96, HI = 0.995, GAP_MIN = 0.6, GAP_MAX = 1.5;
  const tryFit = async (l) => {
    let a = GAP_MIN, b = GAP_MAX, best = null;
    for (let i = 0; i < 18; i++) {
      const g = (a + b) / 2;
      await setVars(l, g);
      const r = await page.evaluate(measure);
      const over = r.pages > maxPages || (r.pages === maxPages && r.fill > HI);
      if (!over && r.pages === maxPages && r.fill >= LO) best = { g, r };
      if (over) b = g; else a = g;
    }
    return best;
  };
  let result = null;
  for (const l of [line, 1.25, 1.2, 1.3, 1.15, 1.35]) {
    result = await tryFit(l);
    if (result) { line = l; gap = Math.round(result.g * 100) / 100; break; }
  }
  if (!result) {
    // Pick the tightest or loosest setting to report the direction to fix.
    await setVars(1.15, 0.6);
    const tight = await page.evaluate(measure);
    if (tight.pages > maxPages || (tight.pages === maxPages && tight.fill > HI)) { line = 1.15; gap = 0.6; }
    else { line = 1.35; gap = 1.5; }
  }
  await setVars(line, gap);
  // Write chosen values back into the HTML source.
  let src = readFileSync(htmlPath, "utf8");
  src = src.replace(/--line:\s*[\d.]+;/, `--line: ${line};`).replace(/--gap:\s*[\d.]+;/, `--gap: ${gap};`);
  writeFileSync(htmlPath, src);
  await page.goto(pathToFileURL(htmlPath).href, { waitUntil: "networkidle" });
  m = await page.evaluate(measure);
}

// Fonts the browser actually used for body text.
let fonts = [];
try {
  const cdp = await page.context().newCDPSession(page);
  await cdp.send("DOM.enable"); await cdp.send("CSS.enable");
  const { root } = await cdp.send("DOM.getDocument");
  const names = new Set();
  for (const sel of ["li", "p", "h1"]) {
    const { nodeId } = await cdp.send("DOM.querySelector", { nodeId: root.nodeId, selector: sel });
    if (!nodeId) continue;
    const { fonts: f } = await cdp.send("CSS.getPlatformFontsForNode", { nodeId });
    f.forEach((x) => names.add(x.familyName));
  }
  fonts = [...names];
} catch {}

await page.pdf({ path: pdfPath, preferCSSPageSize: true, printBackground: true });
await browser.close();

// Count pages in the PDF itself.
const pdfText = readFileSync(pdfPath, "latin1");
const pdfPages = (pdfText.match(/\/Type\s*\/Page(?!s)/g) || []).length || m.pages;

const status = pdfPages > maxPages ? "overflow"
  : pdfPages === maxPages && m.fill < 0.96 ? "underfill" : "ok";
const hint = status === "overflow" ? "Cut the lowest-ranked bullet or skill item, then re-run with --fit."
  : status === "underfill" ? "Add one relevant bullet (master or reserve) or a skills line, then re-run with --fit."
  : m.single.length ? "Reword the listed lines so the last line has two or more words, then re-run."
  : "";

console.log(JSON.stringify({
  pdf: pdfPath,
  pages: pdfPages,
  fill: Math.round(m.fill * 1000) / 10,
  status,
  singleWordLines: m.single,
  line, gap,
  fonts,
  hint,
}, null, 2));
process.exit(status === "ok" && m.single.length === 0 ? 0 : 1);
