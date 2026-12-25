// Prueba de la página de campaña con una base de datos de mentira: boceto, armado, aprobación, comentario y reparto de gasto.
const { chromium } = require("playwright"), http = require("http"), fs = require("fs"), path = require("path"), SAL = process.argv[2];
let mal = 0; const ok = (c, m) => { if (!c) { mal++; console.log("  FALLA: " + m); } };
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(__dirname, q.url === "/" ? "index.html" : q.url); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": f.endsWith("jpg") ? "image/jpeg" : "text/html; charset=utf-8" }); r.end(f.endsWith("html") ? "<!doctype html><meta name=viewport content='width=device-width'>" + fs.readFileSync(f) : fs.readFileSync(f)); }).listen(0);
  const nav = await chromium.launch();
  await Promise.all([[1280, 900, "light"], [390, 844, "dark"]].map(async ([w, h, c]) => {
    const p = await (await nav.newContext({ viewport: { width: w, height: h }, colorScheme: c })).newPage(); p.on("pageerror", e => ok(0, e.message)); await p.route(/fonts\.g/, r => r.abort());
    await p.addInitScript(() => { const D = { propuestas: { muelle: { estado: "descartada", nota: "" } }, socios: {} }, cb = {}, s = c => cb[c] && cb[c]({ docs: Object.entries(D[c]).map(([id, v]) => ({ id, data: () => v })) }); window.D = D; window.claude = { use: async () => ({ doc: r => { const [c, id] = r.split("/"); return { set: async v => { D[c][id] = v; s(c); }, delete: async () => { delete D[c][id]; s(c); } }; }, collection: c => ({ onSnapshot: f => { cb[c] = f; s(c); } }) }) }; });
    await p.goto("http://localhost:" + srv.address().port); await p.waitForTimeout(300); const T = q => p.textContent(q);
    ok(/Descartada/.test(await T("#muelle .est")), "no lee lo guardado"); if (SAL) await p.screenshot({ path: `${SAL}/camp_${w}a.png`, fullPage: true });
    await p.click("#nombre >> text=Me gusta, ármala"); ok(await p.isVisible("#nombre .arm"), "no enseña la pieza armada"); await p.click("#nombre >> text=Aprobar pieza"); ok((await T("#nombre .est")) === "Aprobada", "no aprueba");
    await p.fill("#n-bomba", "Más grande <b>x</b>"); await p.click("#bomba >> text=Pedir cambios"); await p.waitForTimeout(100); const D = await p.evaluate(() => D.propuestas); ok(D.nombre.estado === "aprobada" && D.bomba.estado === "cambios" && /<b>/.test(D.bomba.nota), "no guarda: " + JSON.stringify(D));
    ok(/\$750/.test(await T("#cu")), "reparto: " + await T("#cu")); await p.click("[data-l=en]"); ok(/Subject/.test(await T("#carta")), "carta en inglés"); ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "se desborda en " + w);
    await p.fill("#sn", "Prueba <i>SA</i> $&"); await p.fill("#sp", "dos bombas"); await p.selectOption("#si", "en"); await p.click("#sg"); await p.waitForSelector(".soc2"); ok(!(await p.$(".soc2 i")), "el nombre entra como HTML"); await p.selectOption(".soc2 select", "acordado"); ok(/Acordados: 1/.test(await T("#sr")), "estado del socio");
    await p.click(".soc2 >> text=Hacer carta"); ok((await T("#carta")).includes("Hello Prueba <i>SA</i> $&,") && /You bring: dos bombas/.test(await T("#carta")), "la carta no se llena"); await p.click(".soc2 >> text=Editar"); await p.fill("#sn", "Otro nombre"); await p.click("#sg"); await p.waitForSelector("text=Otro nombre"); ok(await p.evaluate(() => Object.values(D.socios)[0].estado === "acordado"), "editar pierde el estado");
    if (SAL) await (await p.$("section:has(#fs)")).screenshot({ path: `${SAL}/camp_soc${w}.png` }); await p.click(".soc2 >> text=Borrar"); await p.click("text=Sí, borrar"); ok(!(await p.$(".soc2")), "no borra");
    for (const i of ["bomba", "muelle", "tablero"]) await p.click(`#${i} >> text="Armado"`); if (SAL) { await p.evaluate(() => document.querySelectorAll("img").forEach(i => i.loading = "eager")); await p.waitForTimeout(500); await p.screenshot({ path: `${SAL}/camp_${w}b.png`, fullPage: true }); }
  }));
  await nav.close(); srv.close(); console.log(mal ? `Campaña: ${mal} fallas` : "Campaña: todo bien"); process.exit(mal ? 1 : 0);
})();
