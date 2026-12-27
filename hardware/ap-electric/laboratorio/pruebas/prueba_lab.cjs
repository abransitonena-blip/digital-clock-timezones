// Prueba en navegador de AP Laboratorio: abre la página en computadora y celular, maneja cada proceso, provoca fallas y corre la batería completa.
const { chromium } = require("playwright"), http = require("http"), fs = require("fs"), path = require("path");
const W = path.join(__dirname, "../web"), T = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css" }, SAL = process.argv[2];
let mal = 0; const ok = (c, m) => { if (!c) { mal++; console.log("  FALLA: " + m); } };
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(W, q.url === "/" ? "index.html" : q.url.split("?")[0]); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": T[path.extname(f)] }); r.end((f.endsWith("html") ? "<!doctype html><meta name=viewport content='width=device-width'>" : "") + fs.readFileSync(f)); }).listen(0);
  const U = "http://localhost:" + srv.address().port, nav = await chromium.launch();
  const uno = async (nombre, ancho, alto, tema) => {
    const p = await (await nav.newContext({ viewport: { width: ancho, height: alto }, colorScheme: tema })).newPage(), err = []; p.on("pageerror", e => err.push(e.message)); await p.route(/fonts\.g/, r => r.abort());
    await p.goto(U); await p.waitForSelector("#banco:not([hidden])"); const E = () => p.evaluate(() => LAB.estado()), espera = (f, m, t = 15000) => p.waitForFunction(f, null, { timeout: t }).catch(() => ok(0, nombre + ": " + m));
    await espera(() => LAB.estado().fz[0].s & 1, "la bomba no arrancó"); if (SAL) await p.screenshot({ path: `${SAL}/lab_${nombre}.png`, fullPage: true });
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), nombre + ": se desborda a lo ancho"); 
    const chicos = await p.evaluate(() => [...document.querySelectorAll("button,select")].filter(e => e.offsetParent && e.offsetHeight < 43).length); ok(!chicos, nombre + ": botones chicos " + chicos);
    if (nombre === "compu") {
      await p.click("text=Cortar cable de datos"); await espera(() => LAB.estado().fz[0].s === 0 && LAB.estado().al.some(a => a.on && /sin respuesta/.test(a.x)), "corte de cable sin aviso"); await p.click("text=Cortar cable de datos");
      await p.click("text=Se va la luz"); await espera(() => !LAB.estado().viva[0], "sigue vivo sin luz"); ok(await p.isDisabled("#run"), "RUN sin energía"); await p.click("text=Se va la luz"); await espera(() => LAB.estado().fz[0].s & 1, "no volvió tras la luz");
      await p.selectOption("[aria-label='Estado de la carga Q9']", "2"); await espera(() => LAB.estado().fz[0].d & 1, "el corto no cortó"); if (SAL) await p.screenshot({ path: `${SAL}/lab_corto.png` });
      await p.fill("#prog", "LD I1\nOUT Q99Z\nHOLA"); await p.click("#cargar"); ok(/englon/.test(await p.textContent("#mProg")), "error de programa sin renglón"); await p.fill("#prog", "LD I1\nOUT Q16"); await p.click("#cargar"); await espera(() => LAB.estado().fz[0].s === 128, "programa nuevo no corre");
      await p.click("#volver"); for (let i = 1; i < 6; i++) { await p.click(`#escenas button:nth-child(${i + 1})`); if (i === 5) await p.click("#botones button:nth-child(3)"); if (i === 5) await espera(() => LAB.estado().fz[0].s === 4, "banco libre"); else if (i === 2) await espera(() => LAB.estado().fz[0].s & 1, "banda"); else await espera(() => LAB.estado().api && LAB.estado().api.total === 2, "proceso " + i); if (SAL && i !== 5) { await p.waitForTimeout(500); await (await p.$(".proceso")).screenshot({ path: `${SAL}/lab_p${i}.png` }); } }
      for (let i = 6; i < 9; i++) { await p.click(`#escenas button:nth-child(${i + 1})`); await espera(() => LAB.estado().api && LAB.estado().api.total === 4 && LAB.estado().sen.every(t => t.ok), "tarjetas en " + i); await p.click("[data-v='5']"); await espera(() => LAB.estado().rel & 3, "relés en " + i, 40000); await p.click("[data-v='1']"); if (SAL) await p.screenshot({ path: `${SAL}/lab_sense${i}.png`, fullPage: true }); }
      await p.click("text=Quitar la tarjeta del puerto 1"); await espera(() => !LAB.estado().sen[0].ok && LAB.estado().al.some(a => a.on), "tarjeta quitada sin aviso"); await p.click("text=Quitar la tarjeta del puerto 1"); await espera(() => LAB.estado().sen[0].ok, "la tarjeta no volvió");
      await p.click("text=Cortar el cable antes del Relé 16"); await espera(() => !LAB.estado().rel, "relés cerrados sin enlace"); await p.click("#escenas button:nth-child(6)");
      await p.check("#dosF"); await espera(() => LAB.estado().api.total === 3, "segundo Fuerza"); await p.selectOption("#red", "127,1"); await p.selectOption("#imax", "40"); await espera(() => !document.getElementById("avF").hidden, "aviso de 127 V");
      const c = await p.$("#pantalla"), b = await c.boundingBox(); await p.mouse.click(b.x + b.width * .5, b.y + b.height * .93); await p.fill("#orden", "XX"); await p.press("#orden", "Enter"); ok(/rechazada/.test(await p.textContent("#bit")), "orden mala aceptada");
    }
    if (nombre === "oscuro") {                                                       // la práctica guiada completa, con las acciones que pide
      const P = n => espera(new Function(`return document.getElementById("gN").textContent.startsWith("${n}")`), "práctica: no llegó a " + n, 30000), par = v => p.evaluate(v => { const e = document.getElementById("param"); e.value = v; e.dispatchEvent(new Event("input")); }, v);
      await p.click("#gIr"); await p.click("[data-v='20']"); await P("2 de"); await par(100); await P("3 de"); await p.click("[data-v='1']"); await p.click("text=Cortar cable de datos"); await P("4 de"); await p.click("text=Cortar cable de datos"); await p.waitForTimeout(5000); await p.click("#recon"); await P("5 de");
      await par(30); await p.waitForTimeout(500); await p.selectOption("[aria-label='Estado de la carga Q9']", "2"); await P("6 de"); await p.selectOption("[aria-label='Estado de la carga Q9']", "0"); await p.click("#run"); await p.waitForTimeout(6500); await p.click("#run"); await par(100); await p.click("[data-v='20']"); await P("7 de"); await p.click("[data-v='1']");
      await p.fill("#prog", "LD I1\nOUT Q16"); await p.waitForTimeout(4000); await p.click("#cargar"); await p.click("#botones button:first-child"); await P("Completa"); await p.click("text=Soltar el 0 V"); await espera(() => !LAB.estado().viva[1] && LAB.estado().al.some(a => a.on), "0 V suelto"); if (SAL) await p.screenshot({ path: `${SAL}/lab_guia.png`, fullPage: true });
    }
    if (nombre !== "oscuro") { await p.click("#probar"); await espera(() => /de 21 bien/.test(document.getElementById("mBat").textContent), "batería", 60000); ok((await p.textContent("#mBat")) === "21 de 21 bien", "batería: " + await p.textContent("#mBat")); }
    ok(!err.length, nombre + ": " + err.join(" | ")); };
  await Promise.all([uno("compu", 1360, 900, "light"), uno("celular", 390, 844, "light"), uno("oscuro", 1100, 900, "dark")]);
  await nav.close(); srv.close(); console.log(mal ? `Laboratorio en navegador: ${mal} fallas` : "Laboratorio en navegador: todo bien"); process.exit(mal ? 1 : 0);
})();
