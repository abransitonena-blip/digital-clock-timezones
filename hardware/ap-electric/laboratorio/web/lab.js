(async () => {
const $ = i => document.getElementById(i), el = (t, x, c) => { const e = document.createElement(t); if (x != null) e.textContent = x; if (c) e.className = c; return e; };
let M; try { M = await Motor(); } catch (e) { $("cargando").textContent = "No se pudo cargar el programa. Recarga la página."; return; }
const N = "number", S = "string", C = (n, r, t = [], a = []) => M.ccall("lab_" + n, r, t, a);
const poner = (q, v) => C("poner", null, [N, N], [q, +v]), orden = o => C("orden", N, [S], [o]);
const ESC = JSON.parse(C("escenas", S)), NF = ["Normal", "Sobrecarga", "Corto", "Desconectada"];
let esc = 0, vel = 1, bot = 0, j = null, red = 1, cables = [1, 1], atasco = 0, roto = 0, tapa = 0, suelto = 0, quitada = 0, corte2 = 0, cortoF = 0, previo = {};
const fmt = (v, d = 1) => v.toFixed(d), hora = t => { t = Math.floor(t / 1000); return Math.floor(t / 60) + ":" + String(t % 60).padStart(2, "0"); };
const guardar = (k, v) => { try { localStorage.setItem("aplab_" + k, v); } catch (e) {} }, leer = k => { try { return localStorage.getItem("aplab_" + k); } catch (e) { return null; } };
const nota = x => { const li = el("li"); li.append(el("time", hora(j ? j.t : 0)), el("span", x)); $("bit").prepend(li); while ($("bit").children.length > 40) $("bit").lastChild.remove(); };

ESC.forEach((e, i) => { const b = el("button", e.n); b.onclick = () => elegir(i); $("escenas").append(b); });
const FALLAS = [["Se va la luz", () => red = 1 - red, () => !red, () => poner(0, red)], ["Cortar cable de datos", () => cables[0] = 1 - cables[0], () => !cables[0], () => poner(10, cables[0])],
  ["Sensor con cable roto", () => roto = 1 - roto, () => roto, () => poner(2, roto)], ["", () => atasco = 1 - atasco, () => atasco, () => poner(3, atasco)], ["Soltar el 0 V del Fuerza", () => suelto = 1 - suelto, () => suelto, () => poner(14, suelto)], ["Tapar el disipador", () => tapa = 1 - tapa, () => tapa, () => poner(4, tapa)],
  ["Quitar la tarjeta del puerto 1", () => quitada = 1 - quitada, () => quitada, () => poner(15, quitada)], ["Cortar el cable antes del Relé 16", () => corte2 = 1 - corte2, () => corte2, () => poner(16, !corte2)], ["Corto en el cable del Fuerza", () => cortoF = 1 - cortoF, () => cortoF, () => poner(19, cortoF)]];
FALLAS.forEach((f, i) => { const b = el("button", f[0]); b.setAttribute("aria-pressed", "false"); b.onclick = () => { f[1](); f[3](); b.setAttribute("aria-pressed", String(!!f[2]())); nota((f[2]() ? "Falla puesta: " : "Falla quitada: ") + b.textContent); }; $("fallas").append(b); });

for (const m of [0, 1]) for (let c = 0; c < 8; c++) {
  const d = el("div", null, "canal"), s = el("select"); s.setAttribute("aria-label", "Estado de la carga Q" + (9 + m * 8 + c)); NF.forEach((x, i) => { const o = el("option", x); o.value = i; s.append(o); });
  s.onchange = () => { C("carga", null, [N, N], [m * 8 + c, +s.value]); nota("Q" + (9 + m * 8 + c) + ": " + NF[s.value].toLowerCase()); };
  const b = el("div", null, "barra"); b.append(el("i"), el("u")); d.append(el("span", "Q" + (9 + m * 8 + c), "q"), el("span", "", "n"), b, el("span", "", "a"), s); $("fz" + m).append(d);
}
function elegir(i) {
  esc = i; const e = ESC[i]; C("escena", null, [N], [i]); bot = e.b; red = 1; cables = [1, 1]; atasco = roto = tapa = suelto = quitada = corte2 = cortoF = 0; previo = {}; hist = []; tH = -1;
  [...$("escenas").children].forEach((b, k) => b.setAttribute("aria-pressed", String(k === i))); [...$("fallas").children].forEach(b => b.setAttribute("aria-pressed", "false"));
  $("fallas").children[3].textContent = e.f; $("fallas").children[2].hidden = i === 5; const ext = e.r.length > 0; $("fallas").children[6].hidden = !ext; $("fallas").children[7].hidden = !ext || i === 9; $("tSense").hidden = !ext; $("tRele").hidden = !e.r.some(x => x); $("cSp").value = i === 10 ? 3 : 120; $("tLazo").hidden = i < 9; $("tVari").hidden = i !== 10; $("notaL").textContent = i === 10 ? "La bomba sube y baja de velocidad para sostener la presión." : "Autoajustar mueve la salida 25 % arriba y abajo unas cuantas veces, mide el retraso y calcula las constantes. Hazlo cerca de la temperatura; a 20× tarda menos."; $("lDos").hidden = ext; $("nParam").textContent = e.p; $("lParam").hidden = i === 5; $("param").value = e.p0; $("oParam").textContent = e.p0 + " %"; $("ruido").value = 0; $("oRuido").textContent = "0 %";
  $("botones").replaceChildren(); const sens = i === 2 ? [2] : [];
  for (let k = 0; k < (i === 5 ? 8 : 12); k++) { const n = e.e[k] || (i === 5 ? "Interruptor " + (k + 1) : ""); if (!n || n === "Libre" || sens.includes(k)) continue;
    const b = el("button", n); b.prepend(el("b", "I" + (k + 1))); const pinta = () => b.setAttribute("aria-pressed", String(!!(bot >> k & 1))); b.onclick = () => { bot ^= 1 << k; poner(13, bot); pinta(); nota(n + ": " + (bot >> k & 1 ? 1 : 0)); }; pinta(); $("botones").append(b); }
  for (const m of [0, 1]) [...$("fz" + m).children].forEach((d, c) => { const q = e.q[m * 8 + c]; d.querySelector(".n").textContent = q.n || "Sin carga"; d.querySelector("select").value = 0; d.querySelector("select").hidden = !q.n; });
  $("prog").value = leer("p" + i) || C("programa", S); if (leer("p" + i)) cargar(true); $("mProg").textContent = ""; ajustes(); $("bit").replaceChildren(); dibujar(); guardar("e", i);
}
function ajustes() {
  poner(1, $("dosF").checked); $("caja2").hidden = !$("dosF").checked || ESC[esc].r.length > 0; poner(5, parseInt($("imax").value)); poner(17, $("imax").value !== "20n"); poner(18, $("aparte").checked); poner(9, $("awg").value);
  const lim = (i, a, b, d) => { const v = parseFloat($(i).value); return isFinite(v) ? Math.min(b, Math.max(a, v)) : d; }; poner(8, lim("metros", .3, 60, 3)); poner(6, lim("amb", 0, 70, 35));
}
for (const i of ["dosF", "imax", "aparte", "awg", "metros", "amb", "red"]) $(i).onchange = ajustes;
$("param").oninput = e => { poner(7, e.target.value); $("oParam").textContent = e.target.value + " %"; };
$("ruido").oninput = e => { poner(12, e.target.value / 100); $("oRuido").textContent = e.target.value + " %"; };
document.querySelectorAll(".vel button").forEach(b => b.onclick = () => { vel = +b.dataset.v; document.querySelectorAll(".vel button").forEach(x => x.setAttribute("aria-pressed", String(x === b))); });
const toque = (x, y) => { C("tocar", N, [N, N], [Math.floor(x), Math.floor(y)]); pintar(); };
$("pantalla").onclick = e => { const c = $("pantalla"), r = c.getBoundingClientRect(), b = c.clientLeft; toque((e.clientX - r.left - b) * 320 / c.clientWidth, (e.clientY - r.top - b) * 240 / c.clientHeight); };
let pag = 0; $("pantalla").onkeydown = e => { const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? 4 : 0; if (d) { e.preventDefault(); pag = (pag + d) % 5; toque(pag * 64 + 30, 225); } };
$("run").onclick = () => { const r = j && j.api && j.api.plc && j.api.plc.run; if (!orden(r ? "PLC STOP" : "PLC RUN")) nota("El PLC no aceptó la orden"); };
$("recon").onclick = () => orden("AL");
function cargar(callado) {
  const t = $("prog").value, m = $("mProg"); let ok = false, err = "";
  if (t.includes("|")) err = "No uses el signo |"; else { let k = 0; while (!(ok = !!orden("PLC TXT " + t.replace(/\n/g, "|"))) && callado && k++ < 40) C("ms", null, [N], [100]); if (!ok) err = C("error", S) || (t.length > 2000 ? "Programa demasiado largo" : "El PLC está arrancando; intenta otra vez"); }
  if (!callado) { m.textContent = ok ? "Cargado" : err.charAt(0).toUpperCase() + err.slice(1); m.className = ok ? "" : "mal"; } if (ok) { guardar("p" + esc, t); if (!callado) nota("Programa nuevo cargado"); } return ok;
}
$("cargar").onclick = () => cargar(false);
$("volver").onclick = () => { try { localStorage.removeItem("aplab_p" + esc); } catch (e) {} elegir(esc); };
$("fOrden").onsubmit = e => { e.preventDefault(); const o = $("orden").value.trim(); if (o) nota(o + (orden(o) ? ": aceptada" : ": rechazada")); };

// ---- gráficas: una muestra por segundo simulado, diez minutos ----
let hist = [], tH = -1; const UNI = ["Nivel, %", "Temperatura, °C", "Ritmo, piezas por minuto", "Humedad, %", "Agua, cm", "", "Peso, kg", "Tanque, %", "Temperatura, °C", "Temperatura, °C", "Presión, bar"];
function tendencia() {
  const s = Math.floor(j.t / 1000); if (s === tH) return; tH = s; hist.push([s, j.x[0], j.fz[0].a + j.fz[1].a]); while (hist.length && hist[0][0] < s - 600) hist.shift();
  const lz = j.api && j.api.pid && j.api.pid[0]; hist[hist.length - 1].push(lz ? lz.u : 0);
  const una = (k, t) => { const v = hist.map(h => h[k]), a = Math.min(0, ...v), b = Math.max(1, ...v) * 1.1, X = q => 600 - (s - q), Y = q => 74 - (q - a) / (b - a) * 68;
    return `<figure><figcaption><span>${t}</span><b>${v[v.length - 1].toFixed(1)}</b></figcaption><svg viewBox="0 0 600 80" preserveAspectRatio="none" role="img" aria-label="${t}"><path d="M0 74H600M0 6H600" stroke="var(--lin)" vector-effect="non-scaling-stroke"/><polyline points="${hist.map(h => X(h[0]) + "," + Y(h[k]).toFixed(1)).join(" ")}" fill="none" stroke="var(--dato)" stroke-width="2" vector-effect="non-scaling-stroke"/></svg><p class="chica">de ${a.toFixed(0)} a ${(b / 1.1).toFixed(0)}</p></figure>`; };
  $("graf").innerHTML = (UNI[esc] ? una(1, UNI[esc]) : "") + (lz ? una(3, "Salida del lazo, %") : una(2, "Corriente de las cargas, A"));
}
// ---- práctica guiada: cada paso se comprueba solo con lo que pasa en el equipo ----
let paso = -1, vio = false;
const PASOS = [
  ["Llena el tanque hasta 80 %.", "Usa 20× para no esperar. Mira cómo la bomba para sola.", 0, () => j.x[0] >= 80],
  ["Baja el nivel hasta que la bomba arranque otra vez.", "Sube «Consumo de agua» al máximo.", 0, () => (vio = vio || !(j.fz[0].s & 1)) && j.fz[0].s & 1],
  ["Corta el cable de datos y mira qué se apaga.", "Está en «Provoca una falla». Vuelve a 1× para verlo.", 0, () => !cables[0] && !j.fz[0].s && j.al.some(a => a.on && /sin respuesta/i.test(a.x))],
  ["Conecta el cable y reconoce la alarma «sin respuesta».", "Quita la falla, espera a que regrese el Fuerza y toca «Reconocer alarmas».", 0, () => cables[0] && j.viva[0] && !j.al.some(a => /sin respuesta/i.test(a.x))],
  ["Pon la bomba en corto.", "En PLC Fuerza, cambia Q9 de «Normal» a «Corto». Solo se corta esa salida.", 0, () => j.fz[0].d & 1],
  ["Repara la bomba y vuelve a encenderla.", "Regresa Q9 a «Normal». La salida no vuelve sola: detén el programa unos 6 segundos y arráncalo.", 0, () => !(j.fz[0].d & 1) && j.fz[0].s & 1],
  ["Escribe tu primer programa: que I1 encienda Q16.", "Borra todo y escribe dos renglones: LD I1 y OUT Q16. Cárgalo y enciende I1.", 5, () => j.fz[0].s === 128]];
function verGuia() {
  const n = PASOS.length, fin = paso >= n; $("gN").textContent = paso < 0 ? n + " pasos" : fin ? "Completa" : (paso + 1) + " de " + n;
  $("gT").textContent = paso < 0 ? "Aprende a usar el PLC en unos minutos. Cada paso se marca solo." : fin ? "Listo: ya sabes operar, provocar fallas y programar." : PASOS[paso][0]; $("gA").textContent = paso < 0 || fin ? "" : PASOS[paso][1]; $("gIr").textContent = paso < 0 ? "Empezar" : "Empezar de nuevo";
}
function practica() { if (paso < 0 || paso >= PASOS.length || esc !== PASOS[paso][2]) return; if (PASOS[paso][3]()) { nota("Práctica: paso " + (paso + 1) + " listo"); vio = false; paso++; if (paso < PASOS.length && PASOS[paso][2] !== esc) { elegir(PASOS[paso][2]); } verGuia(); } }
$("gIr").onclick = () => { paso = 0; vio = false; try { localStorage.removeItem("aplab_p0"); } catch (e) {} elegir(0); verGuia(); };
$("gNo").onclick = () => { paso = -1; $("guia").hidden = true; guardar("g", "0"); }; $("guia").hidden = leer("g") === "0"; verGuia();

let inf = "";
$("probar").onclick = async () => {
  const n = C("pruebas", N); let bien = 0; $("res").replaceChildren(); $("probar").disabled = true; $("copiar").hidden = true; inf = "AP Laboratorio, prueba completa (simulación)\n";
  for (let i = 0; i < n; i++) { $("mBat").textContent = "Prueba " + (i + 1) + " de " + n; await new Promise(r => setTimeout(r, 15)); const r = C("probar", S, [N], [i]), ok = r[0] === "1", nm = C("nombre", S, [N], [i]); bien += ok;
    const li = el("li"); li.append(el("span", ok ? "Bien" : "Falla", ok ? "r" : "r no"), el("b", nm), el("span", r.slice(1))); $("res").append(li); inf += (ok ? "BIEN   " : "FALLA  ") + nm + ": " + r.slice(1) + "\n"; }
  $("mBat").textContent = bien + " de " + n + " bien"; inf += bien + " de " + n + " bien. No sustituye medir una placa real.\n"; $("probar").disabled = false; $("copiar").hidden = false;
};
$("copiar").onclick = async () => { try { await navigator.clipboard.writeText(inf); $("mBat").textContent = "Informe copiado"; } catch (e) { const r = document.createRange(); r.selectNodeContents($("res")); const s = getSelection(); s.removeAllRanges(); s.addRange(r); $("mBat").textContent = "Selecciona y copia los resultados"; } };

// ---- dibujos del proceso: se arman una vez y luego solo se mueven sus partes ----
const caja = c => `<svg viewBox="0 0 420 220" role="img" aria-label="${ESC[esc].n}">${c}</svg>`, tubo = (d, i) => `<path id="${i}" d="${d}" fill="none" stroke="var(--lin)" stroke-width="9"/>`, disco = (x, y, i, n) => `<circle id="${i}" cx="${x}" cy="${y}" r="22" fill="var(--hun)" stroke="var(--mut)" stroke-width="2"/><path id="${i}g" d="M${x - 13} ${y}h26M${x} ${y - 13}v26" stroke="var(--mut)" stroke-width="4"/><text x="${x}" y="${y + 40}" text-anchor="middle">${n}</text>`;
const DIB = [
  () => tubo("M70 170H200V60H262", "tb") + disco(110, 170, "d1", "Bomba") + `<rect x="262" y="30" width="110" height="150" rx="6" fill="var(--hun)" stroke="var(--mut)" stroke-width="2"/><rect id="ag" x="264" width="106" fill="var(--agua)"/><text id="vv" class="v" x="317" y="115" text-anchor="middle"></text><text x="317" y="204" text-anchor="middle">Tanque</text><rect id="d2" x="186" y="98" width="28" height="22" fill="var(--hun)" stroke="var(--mut)" stroke-width="2"/><text x="176" y="114" text-anchor="end">Válvula</text>`,
  () => `<rect x="110" y="26" width="200" height="150" rx="8" fill="var(--hun)" stroke="var(--mut)" stroke-width="7"/><rect id="ag" x="306" y="70" width="8" height="104" fill="var(--mk)"/><text id="vv" class="v" x="210" y="80" text-anchor="middle"></text>` + disco(155, 125, "d2", "Ventilador") + disco(55, 110, "d1", "Compresor") + `<text x="322" y="125" id="pt"></text>`,
  () => `<rect x="20" y="130" width="330" height="12" rx="6" fill="var(--mut)"/><g id="pz"></g><path d="M200 60v60" stroke="var(--mk)" stroke-width="2" stroke-dasharray="4 4"/><text x="200" y="50" text-anchor="middle">Sensor</text><rect id="d2" x="352" y="86" width="50" height="58" fill="var(--hun)" stroke="var(--mut)" stroke-width="2"/><text x="377" y="166" text-anchor="middle">Caja</text>` + disco(50, 170, "d1", "") + `<text x="82" y="176">Motor</text><text id="vv" x="200" y="190" text-anchor="middle"></text>`,
  () => [0, 1, 2].map(i => `<rect id="z${i}" x="${130 + i * 95}" y="90" width="85" height="70" rx="6" fill="var(--hun)" stroke="var(--mut)" stroke-width="2"/><text x="${172 + i * 95}" y="130" text-anchor="middle">Zona ${i + 1}</text>`).join("") + tubo("M60 60H400", "tb") + disco(60, 60, "d1", "Bomba") + `<text id="vv" x="265" y="195" text-anchor="middle"></text><text id="pt" x="265" y="32" text-anchor="middle"></text>`,
  () => `<path d="M30 60H390L350 190H80Z" fill="var(--hun)" stroke="var(--mut)" stroke-width="3"/><clipPath id="cp"><path d="M32 62H388L349 188H81Z"/></clipPath><rect id="ag" x="0" width="420" fill="var(--agua)" clip-path="url(#cp)"/><text id="vv" class="v" x="215" y="105" text-anchor="middle"></text>` + disco(150, 140, "d1", "") + disco(280, 140, "d2", "") + `<text x="150" y="212" text-anchor="middle">Bomba 1</text><text x="280" y="212" text-anchor="middle">Bomba 2</text><text id="pt" x="215" y="40" text-anchor="middle"></text>`,
  () => `<text x="210" y="100" text-anchor="middle">Ocho cargas de 5 A</text><text class="m" x="210" y="126" text-anchor="middle">Enciéndelas con los interruptores</text>`,
  () => `<path d="M150 46H290V120L238 160H202L150 120Z" fill="var(--hun)" stroke="var(--mut)" stroke-width="2"/><clipPath id="cp"><path d="M151 47H289V119L237 159H203L151 119Z"/></clipPath><rect id="ag" x="150" width="140" fill="var(--mk)" clip-path="url(#cp)"/><path d="M140 96h10M290 96h10M136 96v80M304 96v80" stroke="var(--mut)" stroke-width="4"/><rect x="128" y="176" width="16" height="12" fill="var(--dato)"/><rect x="296" y="176" width="16" height="12" fill="var(--dato)"/><text x="304" y="206" text-anchor="middle">Celda</text><rect id="d2" x="200" y="162" width="40" height="8" fill="var(--mut)"/>` + tubo("M84 30H200V44", "tb") + disco(62, 40, "d1", "Tornillo") + `<text id="vv" class="v" x="220" y="100" text-anchor="middle"></text><text id="pt" x="220" y="196" text-anchor="middle"></text>`,
  () => `<rect x="16" y="120" width="120" height="76" rx="4" fill="var(--hun)" stroke="var(--mut)" stroke-width="2"/><rect id="ag2" x="18" width="116" fill="var(--agua)"/><text id="pt" x="76" y="164" text-anchor="middle"></text><text x="76" y="214" text-anchor="middle">Cisterna</text>` + tubo("M136 180H160V76H182M160 160H182M226 76H262V36H312M226 160H262V76", "tb") + disco(204, 76, "d1", "Bomba A") + disco(204, 160, "d2", "Bomba B") + `<rect x="312" y="22" width="92" height="120" rx="6" fill="var(--hun)" stroke="var(--mut)" stroke-width="2"/><rect id="ag" x="314" width="88" fill="var(--agua)"/><text id="vv" class="v" x="358" y="92" text-anchor="middle"></text><text x="358" y="164" text-anchor="middle">Tanque</text>`,
  () => `<rect x="120" y="24" width="210" height="150" rx="6" fill="var(--hun)" stroke="var(--mut)" stroke-width="8"/>` + [0, 1].map(i => `<path id="z${i}" d="M150 ${146 + i * 14}l15-8 15 8 15-8 15 8 15-8 15 8 15-8 15 8 15-8 15 8" fill="none" stroke="var(--mut)" stroke-width="4"/>`).join("") + disco(62, 90, "d1", "Ventilador") + `<rect id="ag" x="328" y="34" width="8" height="130" fill="var(--mk)"/><text id="vv" class="v" x="225" y="92" text-anchor="middle"></text><text id="pt" x="225" y="204" text-anchor="middle"></text>`,
  () => `<rect x="120" y="24" width="210" height="150" rx="6" fill="var(--hun)" stroke="var(--mut)" stroke-width="8"/><path id="z0" d="M150 152l15-8 15 8 15-8 15 8 15-8 15 8 15-8 15 8 15-8 15 8" fill="none" stroke="var(--mut)" stroke-width="4"/>` + disco(62, 90, "d1", "Ventilador") + `<rect id="ag" x="328" y="34" width="8" height="130" fill="var(--mk)"/><text id="vv" class="v" x="225" y="92" text-anchor="middle"></text><text id="pt" x="225" y="204" text-anchor="middle"></text>`,
  () => `<rect x="16" y="120" width="110" height="76" rx="4" fill="var(--hun)" stroke="var(--mut)" stroke-width="2"/><rect id="ag2" x="18" width="106" y="136" height="58" fill="var(--agua)"/><text x="71" y="214" text-anchor="middle">Cisterna</text>` + tubo("M126 170H180", "ta") + tubo("M224 170H400M300 170V120", "tb") + disco(202, 170, "d1", "Bomba") + `<rect x="150" y="26" width="104" height="70" rx="6" fill="var(--hun)" stroke="var(--mut)" stroke-width="2"/><text x="202" y="48" text-anchor="middle">Variador</text><text id="pt" class="v" x="202" y="78" text-anchor="middle"></text><path d="M202 96v52" stroke="var(--mut)" stroke-width="2" stroke-dasharray="4 4"/><circle cx="300" cy="82" r="38" fill="var(--hun)" stroke="var(--mut)" stroke-width="2"/><path id="ag" d="M300 82L300 52" stroke="var(--mk)" stroke-width="3"/><text id="vv" class="v" x="340" y="34" text-anchor="middle"></text><text x="392" y="156" text-anchor="end">Edificio</text>`];
let ang = 0, tDib = 0;
function dibujar() { $("dibujo").innerHTML = caja(DIB[esc]()); mover(); }
function mover() {
  if (!j) return; const g = i => document.getElementById(i), s = j.fz[0].s, on = c => s >> c & 1, at = (i, k, v) => g(i) && g(i).setAttribute(k, v), gira = (i, o, x, y) => { at(i, "stroke", o ? "var(--on)" : "var(--mut)"); at(i + "g", "stroke", o ? "var(--on)" : "var(--mut)"); if (o) at(i + "g", "transform", `rotate(${ang} ${x} ${y})`); };
  ang = (ang + Math.min(40, (j.t - tDib) * .36)) % 360; tDib = j.t; const x = j.x[0], ob = atasco ? 0 : 1;
  if (esc === 0) { at("ag", "y", 178 - x * 1.46); at("ag", "height", x * 1.46); g("vv").textContent = fmt(x, 0) + " %"; gira("d1", on(0) && ob, 110, 170); at("d2", "fill", on(1) ? "var(--on)" : "var(--hun)"); at("tb", "stroke", on(0) && on(1) && ob && bot & 4 ? "var(--agua)" : "var(--lin)"); }
  if (esc === 1) { g("vv").textContent = fmt(x) + " °C"; gira("d1", on(0) && ob, 55, 110); gira("d2", on(1), 155, 125); at("ag", "height", bot & 2 ? 14 : 104); g("pt").textContent = bot & 2 ? "Abierta" : "Cerrada"; }
  if (esc === 2) { const f = j.x[1] % 1; let h = ""; for (let k = -2; k < 3; k++) { const X = 185 + (f + k) * 75; if (X > 10 && X < 325) h += `<rect x="${X}" y="102" width="28" height="28" rx="3" fill="var(--mk)"/>`; } g("pz").innerHTML = h; gira("d1", on(0) && ob, 50, 170); at("d2", "fill", on(1) ? "var(--on)" : "var(--hun)"); const c = j.api && j.api.plc ? j.api.plc.c : [0, 0]; g("vv").textContent = `Pieza ${c[0]} de 10, ${c[1]} cajas`; }
  if (esc === 3) { for (let i = 0; i < 3; i++) at("z" + i, "fill", on(i) && on(3) && ob ? "var(--agua)" : "var(--hun)"); gira("d1", on(3) && ob, 60, 60); g("vv").textContent = "Humedad del suelo: " + fmt(x) + " %"; g("pt").textContent = bot & 4 ? "Llueve" : ""; }
  if (esc === 4) { at("ag", "y", 190 - x * 2.1); at("ag", "height", x * 2.1); g("vv").textContent = fmt(x, 0) + " cm"; gira("d1", on(0) && ob, 150, 140); gira("d2", on(1), 280, 140); g("pt").textContent = on(2) ? "Sirena encendida" : ""; }
  const rl = c => j.viva[0] && (j.rel >> c & 1);
  if (esc === 6) { at("ag", "y", 160 - x * 2.4); at("ag", "height", Math.max(0, x * 2.4)); g("vv").textContent = fmt(x) + " kg"; gira("d1", on(0) && ob, 62, 40); at("tb", "stroke", on(0) && ob ? "var(--mk)" : "var(--lin)"); at("d2", "x", rl(0) ? 244 : 200); g("pt").textContent = rl(0) ? "Descargando" : ""; }
  if (esc === 7) { const c = j.x[1]; at("ag", "y", 140 - x * 1.16); at("ag", "height", x * 1.16); at("ag2", "y", 194 - c * .72); at("ag2", "height", c * .72); g("vv").textContent = fmt(x, 0) + " %"; g("pt").textContent = fmt(c, 0) + " %"; gira("d1", rl(0), 204, 76); gira("d2", rl(1), 204, 160); at("tb", "stroke", (rl(0) || rl(1)) && ob ? "var(--agua)" : "var(--lin)"); }
  if (esc === 8) { g("vv").textContent = fmt(x) + " °C"; at("z0", "stroke", rl(0) && ob ? "var(--mk)" : "var(--mut)"); at("z1", "stroke", rl(1) ? "var(--mk)" : "var(--mut)"); gira("d1", on(0), 62, 90); at("ag", "height", bot & 4 ? 16 : 130); g("pt").textContent = bot & 4 ? "Puerta abierta" : ""; }
  if (esc === 9) { g("vv").textContent = fmt(x) + " °C"; at("z0", "stroke", on(0) && ob ? "var(--mk)" : "var(--mut)"); gira("d1", on(1), 62, 90); at("ag", "height", bot & 4 ? 16 : 130); g("pt").textContent = bot & 4 ? "Puerta abierta" : ""; }
  if (esc === 10) { const h = j.x[1], w = (x / 10 * 270 - 135) * Math.PI / 180; g("vv").textContent = fmt(x, 2) + " bar"; g("pt").textContent = fmt(h) + " Hz"; gira("d1", h > 1, 202, 170); at("ag", "d", `M300 82L${300 + 30 * Math.sin(w)} ${82 - 30 * Math.cos(w)}`); at("tb", "stroke", x > .1 ? "var(--agua)" : "var(--lin)"); at("ta", "stroke", bot & 4 ? "var(--agua)" : "var(--lin)"); at("ag2", "height", bot & 4 ? 58 : 0); }
}
const lazo1 = () => j && j.api && j.api.pid && j.api.pid[0];
function verLazo() {
  const l = lazo1(), u = esc === 10 ? "bar" : "°C", E = ["Parado", "Regulando", "Sin medida", "Autoajuste en curso"], A = ["", "", "Autoajuste listo", "El autoajuste no terminó: la medida no cruzó la consigna", "El autoajuste se cortó por un paro o una falla", "El autoajuste no pudo medir"];
  $("eLaz").textContent = l ? E[l.e] : "Sin energía"; $("eLaz").className = "est" + (l && l.e !== 2 ? "" : " mal"); $("autoL").hidden = esc === 10; $("autoL").disabled = !l || l.e !== 1; $("ponSp").disabled = !l || l.e === 3;
  const t = (a, b, c) => { const d = el("div", null, "tarj"); d.append(el("span", a), el("strong", b + " " + c)); return d; };
  $("laz").replaceChildren(...(l ? [t("Consigna", fmt(l.sp), u), t("Medida", l.pv === null ? "---" : fmt(l.pv, 2), l.pv === null ? "" : u), t("Salida", fmt(l.u, 0), "%")] : []));
  $("datL").textContent = l ? `Kc ${+l.kc.toPrecision(3)}, Ti ${+l.ti.toPrecision(3)} s, Td ${l.td} s. ${A[l.aj]}` : "";
}
function verModbus() {
  const m = (j.api && j.api.mb) || [], ok = m.length && m.every(x => x.ok); $("eVar").textContent = !m.length ? "Sin energía" : ok ? "Contesta" : "No contesta"; $("eVar").className = "est" + (ok ? "" : " mal");
  const N3 = ["Velocidad real, A201", "Orden de marcha", "Velocidad pedida"]; $("mbs").replaceChildren(...m.map((x, k) => { const d = el("div", null, "tarj" + (x.ok ? "" : " mal")); d.append(el("span", N3[k] || "Punto " + x.k), el("strong", x.v === null ? "---" : k === 0 ? fmt(x.v) + " Hz" : k === 1 ? (x.v === 1151 ? "Marcha" : "Paro") : fmt(x.v / 16384 * 60) + " Hz")); return d; }));
}
$("ponSp").onclick = () => { const l = lazo1(), v = parseFloat($("cSp").value), [a, b] = esc === 10 ? [0.5, 5] : [30, 135]; if (!l || !(v >= a && v <= b)) return nota(`La consigna va de ${a} a ${b}`); const c = esc === 10 ? "1|M5|20|100" : "10|M1"; nota(orden(`PID 1 ${v}|${l.kc}|${l.ti}|${l.td}|${c}`) ? "Consigna nueva: " + v : "El PLC no aceptó la consigna"); };
$("autoL").onclick = () => nota(orden("PID 1 AUTO 25") ? "Autoajuste en curso" : "El lazo tiene que estar regulando para autoajustarse");
const ctx = $("pantalla").getContext("2d"), img = ctx.createImageData(320, 240);
function pintar() { const p = C("pantalla", N); img.data.set(M.HEAPU8.subarray(p, p + 307200)); ctx.putImageData(img, 0, 0); }
const leds = (id, n, m, a) => { const d = el("div"); d.append(el("span", id)); for (let i = 0; i < n; i++) d.append(el("i", a + i, m >> i & 1 ? "on" : "")); return d; };
function ver() {
  j = JSON.parse(C("json", S)); const a = j.api, tot = a ? a.total : 0, run = !!(a && a.plc && a.plc.run); $("reloj").textContent = hora(j.t);
  $("eCer").textContent = !j.viva[0] ? "Sin energía" : a.rol !== "cabeza" ? "Arrancando" : run ? "RUN" : "STOP"; $("eCer").className = "est" + (j.viva[0] ? "" : " mal"); $("run").textContent = run ? "Detener programa" : "Arrancar programa"; $("run").disabled = !j.viva[0];
  const L = $("leds"); L.replaceChildren(leds("Entradas", 12, j.ent, 1), leds("Salidas", 8, a && a.mods[0] ? a.mods[0].s : 0, 1));
  const al = $("alarmas"); al.replaceChildren(); if (!j.al.length) al.append(el("li", j.viva[0] ? "Sin alarmas" : "El Cerebro está apagado")); j.al.forEach(x => { const li = el("li", null, x.on ? "on" : ""); li.append(el("b", x.x), el("span", x.on ? x.h : "Ya pasó. Falta reconocerla.")); al.append(li); if (x.on && !previo[x.x]) nota("Alarma: " + x.x); }); previo = Object.fromEntries(j.al.filter(x => x.on).map(x => [x.x, 1]));
  j.fz.forEach((f, m) => { const e = $("eF" + m), en = a && a.mods[m + 1] && a.mods[m + 1].ok; e.textContent = !j.viva[m + 1] ? "Sin energía" : !en ? "Sin enlace" : `${fmt(f.v)} V, ${fmt(f.a)} A, ${fmt(f.tc, 0)} °C`; e.className = "est" + (j.viva[m + 1] && en && !f.ct ? "" : " mal");
    [...$("fz" + m).children].forEach((d, c) => { const q = d.children[0], cor = f.d >> c & 1; q.className = "q" + (cor ? " cor" : f.s >> c & 1 ? " on" : ""); d.querySelector("i").style.width = Math.min(100, f.m[c] / 125) + "%"; d.querySelector("u").style.left = f.l[c] / 125 + "%"; d.children[3].textContent = cor ? "Cortada" : f.m[c] >= 12800 ? "> 12.6 A" : fmt(f.m[c] / 1000) + " A"; }); });
  if (j.sen) {
    const ok = k => j.viva[0] && a.mods[k] && a.mods[k].ok, est = (i, k, v) => { $(i).textContent = !v ? "Sin energía" : ok(k) ? "Con enlace" : "Sin enlace"; $(i).className = "est" + (v && ok(k) ? "" : " mal"); }; est("eSen", 2, j.v2[0]); est("eRel", 3, j.v2[1]);
    $("sen").replaceChildren(...j.sen.map((t, k) => { const d = el("div", null, "tarj" + (t.ok ? "" : " mal")); d.append(el("span", "Puerto " + (k + 1) + ", A" + (13 + k)), el("b", t.m), el("strong", t.ok ? fmt(t.v) + " " + t.u : t.u ? "Falla" : "Sin tarjeta")); return d; }));
    $("reles").replaceChildren(...ESC[esc].r.map((n, k) => { const d = el("div", null, "tarj" + (j.rel >> k & 1 ? " on" : "")); d.append(el("span", "Q" + (17 + k)), el("b", n), el("strong", j.rel >> k & 1 ? "Cerrado" : "Abierto")); return d; }).filter((_, k) => ESC[esc].r[k]));
  }
  const [V, fa] = $("red").value.split(",").map(Number), P = j.vf * j.if, I = P / .93 / .95 / V / (fa === 3 ? Math.sqrt(3) : 1), im = parseInt($("imax").value), sin = im === 40 && V < 130, dl = $("datosF");
  dl.replaceChildren(); for (const [x, y] of [["Sale de la fuente", fmt(j.vf) + " V, " + fmt(j.if) + " A"], ["Llega al Cerebro", fmt(j.vc) + " V, " + (j.ap ? "fuente aparte" : "misma fuente")], ...(j.ap ? [["Aviso «24 V bien», en I10", j.bien ? "encendido" : "apagado"]] : []), ["Llega al Fuerza", fmt(j.fz[0].v) + " V"], ["Se pierde en el cable", j.viva[1] ? fmt(Math.max(0, j.vf - j.fz[0].v), 2) + " V" : "sin medir"], ["Potencia en 24 V", fmt(P, 0) + " W"], ["Toma de la red (estimado)", fmt(I, 2) + " A"]]) dl.append(el("dt", x), el("dd", y));
  const av = j.bloq ? "La fuente se protegió y quedó apagada. Quita el corto y corta la luz un momento para que vuelva." : cortoF ? (j.ap ? "Hay un corto en el cable: el Fuerza está apagado, pero el Cerebro sigue y avisa." : "Hay un corto en el cable: al bajar el voltaje también se apagó el Cerebro.") : sin ? "La fuente de 40 A que elegimos no trabaja con 120 ni 127 V. Usa la de 20 A o una red de 208 V o más." : j.if > im ? "La carga pide más de lo que da la fuente: el voltaje baja." : im === 20 && fa === 3 && V > 220 ? "Para 440 y 480 V la fuente que elegimos es la de 40 A." : ""; $("avF").hidden = !av; $("avF").textContent = av;
  if (esc >= 9) verLazo(); if (esc === 10) verModbus();
  mover(); pintar(); tendencia(); practica();
}
let ult = performance.now(), debe = 0, tv = 0;
function cuadro(t) {
  const d = Math.min(100, t - ult); ult = t; debe += d * vel; const t0 = performance.now(); while (debe >= 1 && performance.now() - t0 < 24) { const n = Math.min(40, Math.floor(debe)); C("ms", null, [N], [n]); debe -= n; } if (debe > 400) debe = 0;
  if (t - tv > 80) { tv = t; ver(); } requestAnimationFrame(cuadro);
}
$("cargando").hidden = true; $("banco").hidden = false; elegir(Math.min(ESC.length - 1, Math.max(0, +(leer("e") || 0) || 0))); ver(); dibujar(); requestAnimationFrame(cuadro);
window.LAB = { C, estado: () => j };
})();
