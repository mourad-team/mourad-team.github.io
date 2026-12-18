#!/usr/bin/env node
/**
 * Build the site icons and brand files from the "OG" mark.
 *
 *   node scripts/brand/make-icons.mjs
 *
 * Writes
 *   public/favicon.svg, favicon.ico (16/32/48), favicon-32.png,
 *   apple-touch-icon.png (180), icon-192.png, icon-512.png
 *   public/brand/og-mark*.svg, og-app-icon.svg
 *   public/og-image.png (1200x630 link preview) and
 *   public/brand/oussalah-group-lockup.png, when Playwright is available
 *
 * The mark's geometry and colours match src/components/OgMark.astro. Small
 * icons use thicker strokes, and the 16 px one drops the lens, so they stay
 * legible (as in the brand sheet).
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { execSync } from "node:child_process";
import { createRequire } from "node:module";
import sharp from "sharp";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const PUB = path.join(ROOT, "public");
const BRAND = path.join(PUB, "brand");

const C = { navy: "#0b2a4a", blue: "#155e9c", lens: "#2fb3c2", light: "#8fc3ee", ink: "#141414", grey: "#9aa6b2" };

// The mark's three shapes, drawn in its own 104 x 72 box (viewBox 8 4 104 72).
const mark = ({ o, g, lens, sw = 9 }) =>
  (lens ? `<path d="M60 17A28 28 0 0 1 60 63A28 28 0 0 1 60 17Z" fill="${lens}"/>` : "") +
  `<circle cx="44" cy="40" r="28" fill="none" stroke="${o}" stroke-width="${sw}"/>` +
  `<path d="M95.8 20.2A28 28 0 1 0 104 40H81" fill="none" stroke="${g}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round"/>`;

const markSvg = (opts, label = "Oussalah Group logo") =>
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="8 4 104 72" role="img" aria-label="${label}">${mark(opts)}</svg>\n`;

// A square tile with the mark centred. `fill` is the share of the width the mark takes.
function tileSvg(size, { sw = 9, lens = true, round = true, fill = 0.8 } = {}) {
  const w = size * fill, h = (w * 72) / 104;
  const r = round ? size * 0.22 : 0;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">` +
    `<rect width="${size}" height="${size}" rx="${r}" fill="${C.blue}"/>` +
    `<svg x="${(size - w) / 2}" y="${(size - h) / 2}" width="${w}" height="${h}" viewBox="8 4 104 72">` +
    mark({ o: "#ffffff", g: "#ffffff", lens: lens ? C.lens : null, sw }) + `</svg></svg>\n`;
}

const png = (svg, size) => sharp(Buffer.from(svg), { density: 72 * 4 }).resize(size, size).png().toBuffer();

// ICO with PNG entries (supported by every current browser).
function ico(images) {
  const head = Buffer.alloc(6 + 16 * images.length);
  head.writeUInt16LE(0, 0); head.writeUInt16LE(1, 2); head.writeUInt16LE(images.length, 4);
  let offset = head.length;
  images.forEach(({ size, data }, i) => {
    const e = 6 + 16 * i;
    head.writeUInt8(size >= 256 ? 0 : size, e); head.writeUInt8(size >= 256 ? 0 : size, e + 1);
    head.writeUInt16LE(1, e + 4); head.writeUInt16LE(32, e + 6);
    head.writeUInt32LE(data.length, e + 8); head.writeUInt32LE(offset, e + 12);
    offset += data.length;
  });
  return Buffer.concat([head, ...images.map((x) => x.data)]);
}

// Playwright from the project, or else from a global install (npm root -g).
async function loadChromium() {
  const require = createRequire(import.meta.url);
  try { return require("playwright").chromium; } catch { /* not a project dependency */ }
  try {
    const globalRoot = execSync("npm root -g", { encoding: "utf8" }).trim();
    return require(require.resolve("playwright", { paths: [globalRoot] })).chromium;
  } catch {
    return null;
  }
}

async function main() {
  fs.mkdirSync(BRAND, { recursive: true });
  const write = (rel, data) => { fs.writeFileSync(path.join(PUB, rel), data); console.log(`  ${rel}`); };

  // Brand files (vector)
  write("brand/og-mark.svg", markSvg({ o: C.navy, g: C.blue, lens: C.lens }));
  write("brand/og-mark-reversed.svg", markSvg({ o: "#ffffff", g: C.light, lens: C.lens }));
  write("brand/og-mark-mono.svg", markSvg({ o: C.ink, g: C.ink, lens: C.grey }));
  write("brand/og-app-icon.svg", tileSvg(512, { sw: 9, fill: 0.78 }));

  // Favicons: tuned per size
  const t16 = tileSvg(16, { sw: 14, lens: false, fill: 0.88 });
  const t32 = tileSvg(32, { sw: 12, fill: 0.84 });
  const t48 = tileSvg(48, { sw: 11, fill: 0.82 });
  write("favicon.svg", tileSvg(32, { sw: 12, fill: 0.84 }));
  write("favicon-32.png", await png(t32, 32));
  write("favicon.ico", ico([
    { size: 16, data: await png(t16, 16) },
    { size: 32, data: await png(t32, 32) },
    { size: 48, data: await png(t48, 48) },
  ]));
  // Home-screen icons: square (the OS rounds the corners), mark inside the safe zone.
  write("apple-touch-icon.png", await png(tileSvg(180, { sw: 9, round: false, fill: 0.7 }), 180));
  write("icon-192.png", await png(tileSvg(192, { sw: 9, round: false, fill: 0.66 }), 192));
  write("icon-512.png", await png(tileSvg(512, { sw: 9, round: false, fill: 0.66 }), 512));

  // Link preview + lockup need the brand fonts, so they are rendered in a browser.
  const chromium = await loadChromium();
  if (!chromium) {
    console.warn("Playwright not found: skipped public/og-image.png and the lockup PNG.");
    return;
  }
  // Fonts are embedded as data URIs: a page set from memory cannot read local files.
  const font = (pkg, file) => "data:font/woff2;base64," +
    fs.readFileSync(path.join(ROOT, "node_modules", "@fontsource-variable", pkg, "files", file)).toString("base64");
  const page = (w, h, pad) => `<!doctype html><html><head><style>
    @font-face{font-family:SG;src:url(${font("space-grotesk", "space-grotesk-latin-wght-normal.woff2")}) format("woff2");font-weight:300 700}
    @font-face{font-family:IN;src:url(${font("inter", "inter-latin-wght-normal.woff2")}) format("woff2");font-weight:100 900}
    body{margin:0}
    .l{width:${w}px;height:${h}px;box-sizing:border-box;background:#fff;display:flex;align-items:center;justify-content:center;gap:56px;padding:${pad}px;font-family:IN,sans-serif}
    .d{width:2px;height:220px;background:#d6e2ee}
    .n{font-family:SG,sans-serif;font-weight:600;font-size:76px;line-height:1;letter-spacing:-1.5px;color:${C.navy}}
    .t{font-size:22px;line-height:1.4;color:#3d5266;margin-top:14px}
    .i{font-size:14px;font-weight:600;letter-spacing:2.4px;text-transform:uppercase;color:${C.blue};margin-top:14px}
  </style></head><body><div class="l">
    <svg viewBox="8 4 104 72" width="330" height="228">${mark({ o: C.navy, g: C.blue, lens: C.lens })}</svg>
    <div class="d"></div>
    <div><div class="n">Oussalah Group</div><div class="t">Trustworthy AI for language, images and sensor data</div><div class="i">CMVS · University of Oulu</div></div>
  </div></body></html>`;
  const browser = await chromium.launch();
  try {
    for (const [rel, w, h, pad, scale] of [["og-image.png", 1200, 630, 64, 1], ["brand/oussalah-group-lockup.png", 1200, 560, 64, 2]]) {
      const p = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: scale });
      await p.setContent(page(w, h, pad), { waitUntil: "load" });
      await p.evaluate(() => document.fonts.ready);
      const ok = await p.evaluate(() => document.fonts.check('600 76px SG'));
      if (!ok) throw new Error("the Space Grotesk font did not load; is npm install done?");
      write(rel, await p.screenshot({ type: "png" }));
    }
  } finally {
    await browser.close();
  }
}

main().catch((e) => {
  // Debugging block: say what failed and where.
  console.error(`[make-icons] ${e.name}: ${e.message}`);
  if (process.env.DEBUG) console.error(e.stack);
  else console.error("(set DEBUG=1 for the full stack trace)");
  process.exit(1);
});
