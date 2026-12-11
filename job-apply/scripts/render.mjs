#!/usr/bin/env node
// Render a resume HTML file to PDF with headless Chromium and report layout checks.
//
// Usage:
//   node render.mjs <resume.html> <resume.pdf> [--fit] [--max-pages 1]
//
// --fit       Starting from the template's FlowCV spacing, adjust section/entry spacing
//             (--gap 0.8–1.6), then line height (--line 1.125–1.2), then body size
//             (--body up to 10.5pt) so the content fills 96–99.5% of the last page (at least
//             50% when --max-pages is above 1)
//             without overflowing. Writes the chosen values back into the HTML file.
//             Margins and heading sizes never change. If that can't get there, status is
//             overflow (cut content) or underfill (add content).
//
// Prints a JSON report:
//   pages, fill (last page, %), status (ok | too-wide | overflow | underfill),
//   singleWordLines (lines ending on one leftover word), tooWide (lines wider than the page), line, gap, fonts (actually rendered),
//   hint (what to change when status is not ok).
//
// Needs Playwright: `npm i -D playwright && npx playwright install chromium`
// (or a global install). Falls back to a system Chrome if Playwright's browser is missing.

import { readFileSync, writeFileSync, mkdirSync, copyFileSync, existsSync, readdirSync } from "node:fs";
import { resolve, dirname, join } from "node:path";
import { pathToFileURL, fileURLToPath } from "node:url";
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
const fontsDir = join(dirname(fileURLToPath(import.meta.url)), "..", "assets", "fonts");

// Copy the fonts next to the HTML so it looks the same when opened in a browser for editing.
try {
  const dest = join(dirname(htmlPath), "fonts");
  mkdirSync(dest, { recursive: true });
  for (const f of readdirSync(fontsDir)) if (f.endsWith(".woff2") && !existsSync(join(dest, f))) copyFileSync(join(fontsDir, f), join(dest, f));
} catch {}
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
  probe.style.cssText = "position:absolute;visibility:hidden;width:1px;height:calc(var(--page-height) - var(--margin-top, 0pt) - var(--margin-bottom, 0pt))";
  document.body.appendChild(probe);
  const pageH = probe.getBoundingClientRect().height; // printable height per page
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
  // Anything wider than the page makes Chrome shrink the whole PDF to fit.
  const wide = [];
  const limit = pageEl.clientWidth;
  for (const el of pageEl.querySelectorAll("header *, .row, .row > span, p, li, .link")) {
    if (el.scrollWidth > el.clientWidth + 1 || el.getBoundingClientRect().right > pageEl.getBoundingClientRect().left + limit + 1)
      wide.push(el.textContent.trim().slice(0, 60));
  }
  if (document.documentElement.scrollWidth > limit + 1 && !wide.length) wide.push("(page content wider than the page)");
  return { pages, fill: lastFill, single, wide: [...new Set(wide)] };
};

const chromium = await loadChromium();
const browser = await launch(chromium);
const page = await browser.newPage();
await page.emulateMedia({ media: "print" });
async function open() {
  await page.goto(pathToFileURL(htmlPath).href, { waitUntil: "networkidle" });
  // Load the bundled fonts by absolute path so the HTML can live in any folder.
  const face = (file, weight, style) =>
    `@font-face{font-family:"IBM Plex Sans";src:url("${pathToFileURL(join(fontsDir, file)).href}") format("woff2");font-weight:${weight};font-style:${style};}`;
  await page.addStyleTag({ content: [
    face("IBMPlexSans-Regular.woff2", 400, "normal"), face("IBMPlexSans-Bold.woff2", 700, "normal"),
    face("IBMPlexSans-Italic.woff2", 400, "italic"), face("IBMPlexSans-BoldItalic.woff2", 700, "italic"),
  ].join("") });
  await page.evaluate(async () => { await document.fonts.ready; });
}
await open();
const pageWidthPx = await page.evaluate(() => {
  const p = document.createElement("div");
  p.style.cssText = "position:absolute;width:var(--page-width)";
  document.body.appendChild(p);
  const w = p.getBoundingClientRect().width; p.remove(); return Math.round(w);
});
await page.setViewportSize({ width: pageWidthPx || 816, height: 1100 });

const getVar = (name) => page.evaluate((n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim(), name);
const setVars = (line, gap, body) => page.evaluate(([l, g, b]) => {
  document.documentElement.style.setProperty("--line", String(l));
  document.documentElement.style.setProperty("--gap", String(g));
  if (b) document.documentElement.style.setProperty("--body", b + "pt");
}, [line, gap, body]);

let line = parseFloat(await getVar("--line")) || 1.125;
let body = parseFloat(await getVar("--body")) || 10;
let gap = parseFloat(await getVar("--gap")) || 1;
let m = await page.evaluate(measure);

if (fit) {
  const LO = maxPages > 1 ? 0.5 : 0.96, HI = 0.995, GAP_MIN = 0.8, GAP_MAX = 1.6;
  const tryFit = async (l, bd) => {
    let lo = GAP_MIN, hi = GAP_MAX, best = null;
    for (let i = 0; i < 16; i++) {
      const g = (lo + hi) / 2;
      await setVars(l, g, bd);
      const r = await page.evaluate(measure);
      const over = r.pages > maxPages || (r.pages === maxPages && r.fill > HI);
      if (!over && r.pages === maxPages && r.fill >= LO) best = g;
      if (over) hi = g; else lo = g;
    }
    return best;
  };
  const bodies = [...new Set([body, 10.25, 10.5].filter((x) => x >= body && x <= 10.5))];
  const lines = [...new Set([line, 1.125, 1.15, 1.175, 1.2].filter((x) => x >= line))];
  let found = false;
  outer: for (const bd of bodies) {
    for (const l of lines) {
      const g = await tryFit(l, bd);
      if (g !== null) { line = l; body = bd; gap = Math.round(g * 100) / 100; found = true; break outer; }
    }
  }
  if (!found) {
    // Report the direction to fix: tightest setting still overflows → cut; loosest still short → add.
    await setVars(lines[0], GAP_MIN, bodies[0]);
    const tight = await page.evaluate(measure);
    if (tight.pages > maxPages || (tight.pages === maxPages && tight.fill > HI)) { line = lines[0]; gap = GAP_MIN; body = bodies[0]; }
    else { line = lines[lines.length - 1]; gap = GAP_MAX; body = bodies[bodies.length - 1]; }
  }
  let src = readFileSync(htmlPath, "utf8");
  src = src.replace(/--line:\s*[\d.]+;/, `--line: ${line};`)
           .replace(/--gap:\s*[\d.]+;/, `--gap: ${gap};`)
           .replace(/--body:\s*[\d.]+pt;/, `--body: ${body}pt;`);
  writeFileSync(htmlPath, src);
  await open();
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

const status = m.wide.length ? "too-wide"
  : pdfPages > maxPages ? "overflow"
  : pdfPages === maxPages && m.fill < (maxPages > 1 ? 0.5 : 0.96) ? "underfill" : "ok";
const hint = status === "too-wide" ? "Shorten the listed lines (e.g. use a shorter link label); the PDF would be shrunk to fit."
  : status === "overflow" ? "Cut the lowest-ranked bullet or skill item, then re-run with --fit."
  : status === "underfill" ? "Add one relevant bullet (master or reserve) or a skills line, then re-run with --fit."
  : m.single.length ? "Reword the listed lines so the last line has two or more words, then re-run."
  : "";

console.log(JSON.stringify({
  pdf: pdfPath,
  pages: pdfPages,
  fill: Math.round(m.fill * 1000) / 10,
  status,
  singleWordLines: m.single,
  tooWide: m.wide,
  body, line, gap,
  fonts,
  hint,
}, null, 2));
process.exit(status === "ok" && m.single.length === 0 ? 0 : 1);
