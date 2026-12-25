// Prueba de la página de campaña con una base de datos de mentira: boceto, armado, aprobación, comentario y reparto de gasto.
const { chromium } = require("playwright"), http = require("http"), fs = require("fs"), path = require("path"), SAL = process.argv[2];
let mal = 0; const ok = (c, m) => { if (!c) { mal++; console.log("  FALLA: " + m); } };
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(__dirname, q.url === "/" ? "index.html" : q.url); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": f.endsWith("jpg") ? "image/jpeg" : "text/html; charset=utf-8" }); r.end(f.endsWith("html") ? "<!doctype html><meta name=viewport content='width=device-width'>" + fs.readFileSync(f) : fs.readFileSync(f)); }).listen(0);
  const nav = await chromium.launch();
  await Promise.all([[1280, 900, "light"], [390, 844, "dark"]].map(async ([w, h, c]) => {
    const p = await (await nav.newContext({ viewport: { width: w, height: h }, colorScheme: c })).newPage(); p.on("pageerror", e => ok(0, e.message)); await p.route(/fonts\.g/, r => r.abort());
    await p.addInitScript(() => { const D = {}; let cb; const s = () => cb && cb({ docs: Object.entries(D).map(([id, v]) => ({ id, data: () => v })) }); window.D = D; window.claude = { use: async () => ({ doc: r => ({ set: async v => { D[r.split("/")[1]] = v; s(); } }), collection: () => ({ onSnapshot: f => { cb = f; D.muelle = { estado: "descartada", nota: "" }; s(); } }) }) }; });
    await p.goto("http://localhost:" + srv.address().port); await p.waitForTimeout(300); const T = q => p.textContent(q);
    ok(/Descartada/.test(await T("#muelle .est")), "no lee lo guardado"); if (SAL) await p.screenshot({ path: `${SAL}/camp_${w}a.png`, fullPage: true });
    await p.click("#nombre >> text=Me gusta, ármala"); ok(await p.isVisible("#nombre .arm"), "no enseña la pieza armada"); await p.click("#nombre >> text=Aprobar pieza"); ok((await T("#nombre .est")) === "Aprobada", "no aprueba");
    await p.fill("#n-bomba", "Más grande <b>x</b>"); await p.click("#bomba >> text=Pedir cambios"); await p.waitForTimeout(100); const D = await p.evaluate(() => D); ok(D.nombre.estado === "aprobada" && D.bomba.estado === "cambios" && /<b>/.test(D.bomba.nota), "no guarda: " + JSON.stringify(D));
    ok(/\$750/.test(await T("#cu")), "reparto: " + await T("#cu")); await p.click("text=Inglés"); ok(/Subject/.test(await T("#carta")), "carta en inglés"); ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "se desborda en " + w);
    for (const i of ["bomba", "muelle", "tablero"]) await p.click(`#${i} >> text="Armado"`); if (SAL) { await p.evaluate(() => document.querySelectorAll("img").forEach(i => i.loading = "eager")); await p.waitForTimeout(500); await p.screenshot({ path: `${SAL}/camp_${w}b.png`, fullPage: true }); }
  }));
  await nav.close(); srv.close(); console.log(mal ? `Campaña: ${mal} fallas` : "Campaña: todo bien"); process.exit(mal ? 1 : 0);
})();
