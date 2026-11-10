#!/usr/bin/env node
/*
 * Build dos resumos: inline das figuras SVG (para usar as fontes do documento),
 * verificação de transbordamento de cada página A4, exportação para PDF e
 * geração de imagens (capas e prévias de páginas) para a vitrine.
 *
 * Uso: node tools/build.cjs [arquivo.html ...]   (padrão: todos os NN-*.html)
 * Requer Playwright + Chromium (require('playwright')).
 */
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const OUT_PDF = path.join(ROOT, "pdf");
const OUT_IMG = path.join(ROOT, "assets", "previas");
fs.mkdirSync(OUT_PDF, { recursive: true });
fs.mkdirSync(OUT_IMG, { recursive: true });

function inlineSvgs(html) {
  return html.replace(/<img([^>]*?)src="(assets\/img\/[^"]+\.svg)"([^>]*)>/g, (m, a, src, b) => {
    const attrs = a + b;
    const cls = (attrs.match(/class="([^"]*)"/) || [])[1] || "";
    const style = (attrs.match(/style="([^"]*)"/) || [])[1] || "";
    const alt = (attrs.match(/alt="([^"]*)"/) || [])[1] || "";
    let svg = fs.readFileSync(path.join(ROOT, src), "utf8");
    svg = svg.replace(/<svg([^>]*?)\swidth="[^"]*"\sheight="[^"]*"/, "<svg$1");
    const extra = ` class="${cls}" style="display:block;width:100%;height:auto;${style}" aria-label="${alt}"`;
    return svg.replace("<svg", "<svg" + extra);
  });
}

(async () => {
  const files = process.argv.slice(2).length
    ? process.argv.slice(2).map((f) => path.basename(f))
    : fs.readdirSync(ROOT).filter((f) => /^\d\d-.*\.html$/.test(f)).sort();
  const browser = await chromium.launch();
  let problems = 0;
  for (const f of files) {
    const src = fs.readFileSync(path.join(ROOT, f), "utf8");
    const tmp = path.join(ROOT, `._build_${f}`);
    fs.writeFileSync(tmp, inlineSvgs(src));
    const page = await browser.newPage({ viewport: { width: 900, height: 1200 } });
    await page.goto("file://" + tmp, { waitUntil: "load" });
    await page.evaluate(() => document.fonts.ready);
    // verificação de transbordamento
    const report = await page.evaluate(() => {
      const out = [];
      document.querySelectorAll(".page").forEach((p, i) => {
        const pr = p.getBoundingClientRect();
        const foot = p.querySelector(".run-foot");
        const limit = foot ? foot.getBoundingClientRect().top - 1 : pr.bottom;
        let worst = 0, who = "";
        p.querySelectorAll("*").forEach((el) => {
          if (el.closest(".run-foot") || el.closest(".run-head") || el.closest(".cover")) return;
          const r = el.getBoundingClientRect();
          if (r.height === 0) return;
          const over = r.bottom - limit;
          if (over > worst) { worst = over; who = el.tagName + "." + el.className + " «" + (el.textContent || "").trim().slice(0, 50) + "»"; }
          const overR = r.right - (pr.right - 2);
          if (overR > 1 && overR > worst) { worst = overR; who = "→ lateral " + el.tagName + "." + el.className; }
        });
        out.push({ i: i + 1, over: Math.round(worst), who });
      });
      return out;
    });
    const bad = report.filter((r) => r.over > 0);
    console.log(`\n${f}: ${report.length} páginas` + (bad.length ? "" : " · sem transbordamento"));
    bad.forEach((r) => console.log(`  ⚠ página ${r.i}: excede ${r.over}px — ${r.who}`));
    problems += bad.length;
    // PDF
    const base = f.replace(/\.html$/, "");
    await page.emulateMedia({ media: "print" });
    await page.pdf({ path: path.join(OUT_PDF, base + ".pdf"), format: "A4", printBackground: true, preferCSSPageSize: true });
    await page.emulateMedia({ media: "screen" });
    // imagens: capa em alta e prévias das páginas
    const pages = await page.$$(".page");
    await page.addStyleTag({ content: ".page{margin:0 !important;box-shadow:none !important}" });
    await pages[0].screenshot({ path: path.join(OUT_IMG, base + "-capa.png"), scale: "device" });
    const n = Math.min(pages.length, 99);
    for (let k = 1; k < n; k++) {
      await pages[k].screenshot({ path: path.join(OUT_IMG, `${base}-p${String(k + 1).padStart(2, "0")}.png`) });
    }
    await page.close();
    fs.unlinkSync(tmp);
  }
  await browser.close();
  console.log(problems ? `\n${problems} página(s) com transbordamento.` : "\nOK: nenhuma página transborda.");
})();
