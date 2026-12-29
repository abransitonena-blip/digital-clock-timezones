// Pasa los planos a PDF tamaño carta y revisa que nada se desborde. Uso: NODE_PATH=$(npm root -g) node tablero/pdf.cjs [carpeta de capturas | --revisar]
const { chromium } = require("playwright"), fs = require("fs"), path = require("path"), REV = process.argv[2] === "--revisar", SAL = REV ? null : process.argv[2];
(async () => {
  let mal = 0; const nav = await chromium.launch(); await Promise.all([["planos", "es"], ["planos", "en"], ["planos_ampliado", "es"], ["planos_ampliado", "en"]].map(async ([a, l]) => {
    const h = "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'>" + fs.readFileSync(path.join(__dirname, `../laboratorio/web/${a}_${l}.html`), "utf8"), p = await nav.newPage({ viewport: { width: 1200, height: 900 } }); await p.route(/fonts\.g/, r => r.abort()); await p.setContent(h);
    const mide = () => p.evaluate(() => [...document.querySelectorAll("svg")].flatMap(s => { const v = s.viewBox.baseVal, T = [...s.querySelectorAll("text")].map(t => [t.textContent, t.getBBox()]); const f = T.filter(([, b]) => b.x < -1 || b.y < -1 || b.x + b.width > v.width + 1 || b.y + b.height > v.height + 1).map(x => "sale: " + x[0]); T.forEach(([a, b], i) => T.slice(i + 1).forEach(([c, d]) => { if (b.x < d.x + d.width - 2 && d.x < b.x + b.width - 2 && b.y < d.y + d.height - 3 && d.y < b.y + b.height - 3) f.push("encima: " + a + " / " + c); })); return f; }));
    const e = await mide(); if (e.length) { mal++; console.log("  FALLA", a, l, e); } if (SAL) await p.screenshot({ path: `${SAL}/${a}_${l}.png`, fullPage: true });
    await p.setViewportSize({ width: 390, height: 800 }); if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) { mal++; console.log("  FALLA: se desborda en celular", l); }
    await p.setViewportSize({ width: 1200, height: 900 }); if (!REV) await p.pdf({ path: path.join(__dirname, `AP_Tablero_${a}_${l}.pdf`), preferCSSPageSize: true, printBackground: true });
  })); await nav.close(); console.log(mal ? "Planos: hay fallas" : "Planos: todo bien"); process.exit(mal ? 1 : 0);
})();
