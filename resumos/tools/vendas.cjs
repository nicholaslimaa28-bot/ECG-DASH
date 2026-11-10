#!/usr/bin/env node
/*
 * Ferramentas de venda dos resumos.
 *
 *   PDF personalizado (nome do comprador no rodapé de todas as páginas):
 *     node tools/vendas.cjs comprador 01-anatomia-cardiovascular.html "Maria Silva · CPF 000.000.000-00"
 *     → pdf/clientes/<nome>-01-anatomia-cardiovascular.pdf
 *
 *   Amostra grátis (páginas escolhidas + marca d'água + página final de chamada):
 *     node tools/vendas.cjs amostra 01-anatomia-cardiovascular.html 1,2,6,11
 *     → pdf/amostra-01-anatomia-cardiovascular.pdf
 *
 *   Imagens de divulgação (Instagram 1080×1350, a partir de divulgacao/posts.html):
 *     node tools/vendas.cjs instagram
 *     → divulgacao/post-*.png
 */
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const [, , cmd, ...args] = process.argv;

const slug = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-zA-Z0-9]+/g, "-").replace(/^-|-$/g, "").toLowerCase();
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");

async function render(htmlFile, transform, outPdf) {
  const src = fs.readFileSync(path.join(ROOT, htmlFile), "utf8");
  const tmp = path.join(ROOT, `._vendas_${htmlFile}`);
  fs.writeFileSync(tmp, transform(src));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 900, height: 1200 } });
  await page.goto("file://" + tmp, { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);
  await page.emulateMedia({ media: "print" });
  fs.mkdirSync(path.dirname(outPdf), { recursive: true });
  await page.pdf({ path: outPdf, format: "A4", printBackground: true, preferCSSPageSize: true });
  await browser.close();
  fs.unlinkSync(tmp);
  console.log("PDF gerado:", path.relative(ROOT, outPdf));
}

(async () => {
  if (cmd === "comprador") {
    const [file, nome] = args;
    if (!file || !nome) throw new Error('Uso: comprador <arquivo.html> "Nome · CPF"');
    const out = path.join(ROOT, "pdf", "clientes", `${slug(nome.split("·")[0])}-${file.replace(/\.html$/, "")}.pdf`);
    await render(file, (h) => h.replace("<body ", `<body data-comprador="${esc(nome)}" `), out);
  } else if (cmd === "amostra") {
    const [file, lista = "1,2"] = args;
    const keep = lista.split(",").map(Number);
    const out = path.join(ROOT, "pdf", `amostra-${file.replace(/\.html$/, "")}.pdf`);
    const css = `<style>
      .amostra-off{display:none !important}
      .page:not(.cover)::after{content:"AMOSTRA GRÁTIS";position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) rotate(-32deg);
        font:800 54pt/1 var(--sans);letter-spacing:.08em;color:rgba(214,51,108,.10);white-space:nowrap;pointer-events:none;z-index:9}
      .cta{display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;gap:6mm}
      .cta h2{font:800 30pt/1.1 var(--serif)} .cta p{font-size:12pt;max-width:140mm;color:var(--ink2)}
      .cta .btn{font:800 13pt var(--sans);background:var(--ac);color:#fff;padding:5mm 10mm;border-radius:12mm}
      .cta ul{text-align:left;font-size:11pt}
    </style>`;
    const cta = `<section class="page cta"><h2>Gostou da amostra?</h2>
      <p>O resumo completo tem todas as páginas, com ilustrações, casos clínicos, prova prática com imagem, questões comentadas, flashcards e plano de revisão.</p>
      <ul class="tick"><li>Conteúdo baseado em livros‑texto, diretrizes e artigos</li><li>Correlações clínicas e com o ECG</li><li>Feito para revisar rápido e lembrar por mais tempo</li></ul>
      <span class="btn">Garanta o resumo completo</span></section>`;
    await render(file, (h) => {
      let i = 0;
      h = h.replace(/<section class="page( [^"]*)?"/g, (m, c) => {
        i += 1;
        return keep.includes(i) ? m : `<section class="page${c || ""} amostra-off"`;
      });
      return h.replace("</head>", css + "</head>").replace('<script src="assets/resumo.js"></script>', cta + '<script src="assets/resumo.js"></script>');
    }, out);
  } else if (cmd === "instagram") {
    const tpl = path.join(ROOT, "divulgacao", "posts.html");
    const browser = await chromium.launch();
    const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
    await page.goto("file://" + tpl, { waitUntil: "load" });
    await page.evaluate(() => document.fonts.ready);
    const posts = await page.$$(".post");
    for (let k = 0; k < posts.length; k++) {
      const out = path.join(ROOT, "divulgacao", `post-${k + 1}.png`);
      await posts[k].screenshot({ path: out });
      console.log("Imagem:", path.relative(ROOT, out));
    }
    await browser.close();
  } else {
    console.log(fs.readFileSync(__filename, "utf8").split("*/")[0]);
  }
})();
