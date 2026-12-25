/* Tienda AP Electric: vistas por ancla (#p-<id>, #carrito, #pedidos), carrito guardado en este navegador y pedidos con folio en la base.
   No cobra. Si la base no está disponible NO dice que el pedido se envió. */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); }, T = window.AP_TIENDA, C = T.abiertos(), TODOS = window.AP_CATALOGO, NS = "http://www.w3.org/2000/svg";
  var LINEAS = [["", "Todo"], ["casa", "Casa"], ["industria", "Industria"], ["luz", "Luz"], ["servicios", "Servicios"]];
  var VENTA = { preventa: "Preventa", venta: "Disponible", agotado: "Agotado", pausa: "En pausa" };
  var linea = "", q = "", vivos = {}, db = null, miId = null, mios = [], estados = {}, enviando = false, cargando = !!(window.claude && window.claude.use);
  function el(tag, text, cls) { var e = document.createElement(tag); if (text != null) e.textContent = text; if (cls) e.className = cls; return e; }
  function mete(p) { for (var i = 1; i < arguments.length; i++) if (arguments[i]) p.appendChild(arguments[i]); return p; }
  function ico(id) { var s = document.createElementNS(NS, "svg"), u = document.createElementNS(NS, "use"); s.setAttribute("aria-hidden", "true"); u.setAttribute("href", "#" + id); s.appendChild(u); return s; }
  function liga(href, t, cls) { var a = el("a", t, cls); a.href = href; return a; }
  function foto(p, i, alt) { var m = el("img"); m.src = p.foto || "img/tienda/" + p.fotos[i || 0] + ".jpg"; m.alt = alt || ""; m.width = 1200; m.height = 900; return m; }
  function por(id) { return C.filter(function (p) { return p.id === id; })[0]; }
  function nombre(id) { var p = TODOS.filter(function (x) { return x.id === id; })[0]; return p ? p.nombre : (window.AP_NOMBRES_ANTES[id] || String(id)); }
  function plano(s) { return String(s).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""); }
  function estado(p) { return T.estado(p, vivos[p.id]); }
  function precio(p) { return T.precio(vivos[p.id]); }
  function sePide(p) { var e = estado(p); return e === "preventa" || e === "venta"; }

  /* ---------- carrito ---------- */
  var carro = {};
  try { var g = JSON.parse(localStorage.getItem("apCarrito") || "{}"); Object.keys(g || {}).forEach(function (k) { var n = Math.floor(+g[k]); if (por(k) && n > 0) carro[k] = Math.min(n, 999); }); } catch (e) {}
  function guarda() { try { localStorage.setItem("apCarrito", JSON.stringify(carro)); } catch (e) {} pintaNumero(); }
  function piezas() { return Object.keys(carro).reduce(function (s, k) { return s + carro[k]; }, 0); }
  function pintaNumero() { var n = piezas(); $("nCarro").textContent = n; $("aCarro").setAttribute("aria-label", "Carrito, " + n + (n === 1 ? " producto" : " productos")); }
  var reloj = 0;
  function agrega(p, n) {
    carro[p.id] = Math.min(999, (carro[p.id] || 0) + n); guarda(); $("listo").textContent = "";
    $("avisoT").textContent = p.nombre + " está en tu carrito"; $("avisoF").hidden = false; clearTimeout(reloj); reloj = setTimeout(function () { $("avisoF").hidden = true; }, 6000);
  }

  /* ---------- piezas de pantalla ---------- */
  function sello(p) { var e = estado(p); return el("span", p.servicio && e === "preventa" ? "Servicio" : VENTA[e], "sello " + e); }
  function textoPrecio(p) { var n = precio(p); return el("span", n ? T.pesos(n) : (p.servicio ? "Según tu caso" : "Precio por definir"), "precio" + (n ? "" : " no")); }
  function boton(p, chico, n) {
    var ok = sePide(p), b = el("button", ok ? (p.servicio ? "Solicitar" : estado(p) === "venta" ? "Agregar al carrito" : "Apartar sin pagar") : VENTA[estado(p)], "btn p" + (chico ? " c" : ""));
    b.type = "button"; b.disabled = !ok; b.setAttribute("aria-label", b.textContent + ": " + p.nombre); b.addEventListener("click", function () { agrega(p, n ? n() : 1); }); return b;
  }
  function tarjeta(p) {
    var a = el("article", null, "prod"), d = el("div", null, "d"), h = el("h4"), pie = el("div", null, "pie"), im = foto(p); im.loading = "lazy"; a.dataset.id = p.id;
    h.appendChild(liga("#p-" + p.id, p.nombre)); mete(pie, mete(el("div", null, "renglon"), textoPrecio(p), sello(p)), boton(p, true)); mete(d, h, el("p", p.corto), pie); return mete(a, im, d);
  }
  function pintaLista() {
    var f = $("filtros"), l = $("lista"), ps = plano(q).split(/\s+/).filter(Boolean); f.textContent = ""; l.textContent = "";
    var hay = LINEAS.filter(function (x) { return !x[0] || C.some(function (p) { return T.enLista(p) && p.linea === x[0]; }); }); f.hidden = hay.length < 3;
    if (!f.hidden) hay.forEach(function (x) { var b = el("button", x[1]); b.type = "button"; b.dataset.l = x[0]; b.setAttribute("aria-pressed", String(linea === x[0])); b.addEventListener("click", function () { linea = x[0]; q = ""; $("busca").value = ""; pintaLista(); }); f.appendChild(b); });
    var r = C.filter(function (p) { if (!T.enLista(p)) return false; if (ps.length) { var t = plano([p.nombre, p.corto, p.texto, p.claves, p.sirve.join(" ")].join(" ")); return ps.every(function (w) { return t.indexOf(w) >= 0; }); } return f.hidden || !linea || p.linea === linea; });
    $("cuantos").textContent = ps.length ? (r.length ? r.length + (r.length === 1 ? " resultado" : " resultados") + " para «" + q + "»" : "") : "";
    if (!r.length) { mete(l, mete(el("div", null, "vacio"), el("h3", "No encontramos «" + q + "»"), el("p", "Prueba con otra palabra o cuéntanos qué quieres controlar.", "gris"), liga("#p-a-medida", "Contar mi caso", "btn p"))); return; }
    var gs = []; r.forEach(function (p) { if (gs.indexOf(p.grupo) < 0) gs.push(p.grupo); });
    gs.forEach(function (n) { var s = el("div", null, "grupo"), j = el("div", null, "reja"); r.forEach(function (p) { if (p.grupo === n) j.appendChild(tarjeta(p)); }); if (j.children.length === 1) j.firstChild.classList.add("sola"); l.appendChild(mete(s, el("h3", n), j)); });
  }
  function cantidad(v, al) {
    var d = el("div", null, "cant"), i = el("input"), m = el("button", "−"), s = el("button", "+"); i.type = "number"; i.min = 1; i.max = 999; i.value = v; i.inputMode = "numeric"; i.setAttribute("aria-label", "Cantidad"); m.type = s.type = "button"; m.setAttribute("aria-label", "Quitar uno"); s.setAttribute("aria-label", "Agregar uno");
    function pon(n) { n = Math.max(1, Math.min(999, Math.floor(n) || 1)); i.value = n; if (al) al(n); }
    m.addEventListener("click", function () { pon(+i.value - 1); }); s.addEventListener("click", function () { pon(+i.value + 1); }); i.addEventListener("change", function () { pon(+i.value); }); mete(d, m, i, s); d.valor = function () { return Math.max(1, Math.min(999, Math.floor(+i.value) || 1)); }; return d;
  }
  function bloque(t, xs, no) { if (!xs || !xs.length) return null; var u = el("ul", null, "lista" + (no ? " no" : "")); xs.forEach(function (x) { u.appendChild(mete(el("li"), ico(no ? "i-no" : "i-si"), el("span", x))); }); return mete(el("div", null, "bloque"), el("h2", t), u); }
  function filas(xs) { var tb = el("table", null, "datos"); xs.forEach(function (x) { var th = el("th", x[0]); th.scope = "row"; tb.appendChild(mete(el("tr"), th, el("td", x[1]))); }); return tb; }
  function conecta(p) {
    if (!p.con) return null; var im = el("img", null, "cadena"); im.src = "img/cadena.svg"; im.loading = "lazy"; im.width = 1200; im.height = 600; im.alt = "Tres módulos en cadena: cada uno recibe 24 V de la fuente y el cable AP LINK va de SIGUE a ENTRA del siguiente"; if (/^plc_/.test(p.placas[0])) { im.src = "img/cerebro_fuerza.svg"; im.height = 560; im.alt = "La fuente de 24 V alimenta al PLC Cerebro y, pasando por un interruptor de 40 A, al PLC Fuerza. Un cable AP LINK los une. El Cerebro recibe sensores y el Fuerza mueve las cargas"; }
    return mete(el("div", null, "bloque"), el("h2", "Cómo se conecta"), filas(p.con), im);
  }
  function pintaFicha(p) {
    var f = $("ficha"); f.textContent = "";
    var fig = el("figure", null, "fotos"), gr = foto(p, 0, p.nombre), inf = el("div", null, "info"), h = el("h1", p.nombre); h.tabIndex = -1; fig.appendChild(gr);
    if (p.fotos && p.fotos.length > 1) { var ms = el("div", null, "minis"); p.fotos.forEach(function (n, i) { var b = el("button"); b.type = "button"; b.setAttribute("aria-pressed", String(!i)); b.setAttribute("aria-label", /_abierto$/.test(n) ? "Ver por dentro" : /_atras$/.test(n) ? "Ver por detrás" : /_disipador$/.test(n) ? "Ver con disipador" : "Ver cerrado"); b.appendChild(foto(p, i)); b.addEventListener("click", function () { gr.src = "img/tienda/" + n + ".jpg"; Array.prototype.forEach.call(ms.children, function (x) { x.setAttribute("aria-pressed", String(x === b)); }); }); ms.appendChild(b); }); fig.appendChild(ms); }
    fig.appendChild(el("figcaption", "Render del diseño; el producto final puede cambiar."));
    mete(inf, sello(p), h, el("p", p.corto, "lead"), textoPrecio(p));
    if (p.refPrecio && !precio(p)) inf.appendChild(el("p", p.refPrecio, "gris"));
    var c = cantidad(1); inf.appendChild(p.servicio ? boton(p) : mete(el("div", null, "comprar"), c, boton(p, false, c.valor)));
    if (vivos[p.id] && typeof vivos[p.id].nota === "string" && vivos[p.id].nota) inf.appendChild(el("p", vivos[p.id].nota, "gris"));
    if (!p.servicio && estado(p) === "preventa") inf.appendChild(el("p", p.red ? "Todavía no se fabrica ni está certificado. Como se conecta a 127 V, no saldrá a la venta sin sus pruebas de seguridad." : "Todavía no se fabrica ni se ha medido. Al apartarlo no pagas nada; te avisamos cuando pase sus pruebas.", "nota"));
    mete(inf, el("p", p.texto), bloque("Sirve para", p.sirve), bloque("Incluye", p.incluye), bloque("Qué necesitas", p.necesitas), bloque("No es para", p.no, true));
    var con = conecta(p); if (con) inf.appendChild(con);
    var det = el("details", null, "plega"); mete(det, el("summary", "Datos técnicos"), filas(p.datos)); inf.appendChild(det);
    if (p.tecnica) inf.appendChild(liga("ingenieria.html#" + p.tecnica, "Ver la ingeniería de esta línea"));
    mete(f, fig, inf); var v = $("van"); v.textContent = ""; p.van.map(por).forEach(function (x) { if (x) v.appendChild(tarjeta(x)); }); if (v.children.length === 1) v.firstChild.classList.add("sola");
  }

  /* ---------- pedido ---------- */
  function suma(ids) { var s = 0, falta = false; ids.forEach(function (k) { var n = precio(por(k)); if (n && estado(por(k)) === "venta") s += n * carro[k]; else falta = true; }); return { s: s, falta: falta }; }
  function pintaCarrito() {
    var ids = Object.keys(carro), l = $("lineas"); $("cVacio").hidden = !!ids.length || !!$("listo").firstChild; $("cLleno").hidden = !ids.length; l.textContent = "";
    ids.forEach(function (k) {
      var p = por(k), d = el("div", null, "d"), x = el("button", "Quitar", "quitar"); x.type = "button"; x.setAttribute("aria-label", "Quitar " + p.nombre); x.addEventListener("click", function () { delete carro[k]; guarda(); pintaCarrito(); });
      mete(d, liga("#p-" + k, p.nombre, "n"), textoPrecio(p), mete(el("div", null, "fila"), p.servicio ? null : cantidad(carro[k], function (n) { carro[k] = n; guarda(); pintaTotal(); }), x));
      if (!sePide(p)) d.appendChild(el("span", VENTA[estado(p)] + ": quítalo para poder enviar el pedido.", "err")); l.appendChild(mete(el("div", null, "lin"), foto(p), d));
    });
    pintaTotal();
  }
  function pintaTotal() { var t = suma(Object.keys(carro)); $("total").textContent = t.falta ? "Por definir" : T.pesos(t.s); $("totalNota").textContent = t.falta ? "Te damos el precio en la respuesta. Hoy no pagas nada." : "Sin envío. El pago se acuerda en la respuesta; aquí no se cobra."; }
  function folio() {
    var d = new Date(), z = function (n) { return String(n).padStart(2, "0"); }, a = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789", r = "", u = new Uint8Array(6);
    if (window.crypto && crypto.getRandomValues) crypto.getRandomValues(u); else for (var j = 0; j < 6; j++) u[j] = Math.floor(Math.random() * 256);
    for (var i = 0; i < 6; i++) r += a[u[i] % a.length]; return "AP-" + String(d.getFullYear()).slice(2) + z(d.getMonth() + 1) + z(d.getDate()) + "-" + r;
  }
  function lista(v) { return Array.isArray(v) ? v.filter(function (z) { return z && typeof z === "object"; }) : []; }
  function renglones(x) { return lista(x.items).map(function (i) { return (+i.cant || 1) + " × " + nombre(i.id); }); }
  function resumen(x) { return ["Pedido AP Electric (preventa, sin pago)", renglones(x).join("\n"), "Nombre: " + x.nombre, "Contacto: " + x.contacto, x.ciudad ? "Ciudad: " + x.ciudad : "", x.msg ? "Caso: " + x.msg : ""].filter(Boolean).join("\n"); }
  function copiar(t, texto) {
    var b = el("button", t, "btn c"), caja = el("div", null, "bloque"); b.type = "button"; caja.appendChild(b);
    b.addEventListener("click", function () { (navigator.clipboard ? navigator.clipboard.writeText(texto) : Promise.reject()).then(function () { b.textContent = "Copiado"; }, function () { if (caja.children.length > 1) return; var a = el("textarea"); a.readOnly = true; a.rows = 5; a.value = texto; a.style.width = "100%"; a.setAttribute("aria-label", "Texto para copiar"); caja.appendChild(a); a.select(); }); }); return caja;
  }
  function vePedido(x, nuevo) {
    var e = (estados[x.folio] && String(estados[x.folio].estado || "")) || "Recibida", nota = estados[x.folio] && estados[x.folio].nota, d = el("div", null, "ped"), or = ["Recibida", "En revisión", "Respondida"], k = or.indexOf(e);
    mete(d, el("div", x.folio, "folio"), el("span", String(x.fecha || "").slice(0, 10) + (x.tipo ? " · " + x.tipo : ""), "gris"));
    var r = renglones(x); if (r.length) { var u = el("ul"); u.style.paddingLeft = "20px"; r.forEach(function (t) { u.appendChild(el("li", t)); }); d.appendChild(u); }
    if (k >= 0) { var o = el("ol", null, "avance"); or.forEach(function (n, i) { var li = el("li", n, i <= k ? "si" : ""); if (i === k) li.setAttribute("aria-current", "step"); o.appendChild(li); }); d.appendChild(o); } else d.appendChild(el("b", e));
    if (nota) d.appendChild(el("p", "AP Electric: " + nota));
    if (!nuevo && x.folio) { var b = el("button", "Borrar este pedido", "quitar"); b.type = "button"; b.style.justifySelf = "start"; b.style.paddingLeft = 0; b.addEventListener("click", function () {
      if (!b.dataset.si) { b.dataset.si = "1"; b.textContent = "Confirmar: borrar " + x.folio; return; }
      var resto = mios.filter(function (y) { return y.folio !== x.folio; }); b.disabled = true;
      db.collection("solicitudes").doc(miId).set({ pedidos: resto, actualizado: new Date().toISOString() }).then(function () { mios = resto; pintaMios(); }, function () { b.disabled = false; b.textContent = "No se pudo borrar. Intenta de nuevo."; });
    }); d.appendChild(b); }
    return d;
  }
  function pintaMios() {
    var m = $("mios"); m.textContent = "";
    if (!mios.length) { mete(m, mete(el("div", null, "vacio"), el("p", cargando ? "Buscando tus pedidos…" : db ? "Todavía no has enviado pedidos." : "Para ver tus pedidos abre esta página en Claude con tu sesión iniciada.", "gris"), cargando ? null : liga("#productos", "Ver productos", "btn p"))); return; }
    mios.slice().reverse().forEach(function (x) { m.appendChild(vePedido(x)); });
  }
  function contactoOk(c) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(c) || (/^[+\d\s().-]+$/.test(c) && c.replace(/\D/g, "").length >= 10); }
  function falta(campo, err, si) { $(err).hidden = !si; if (si) { $(campo).setAttribute("aria-invalid", "true"); $(campo).setAttribute("aria-describedby", err); } else $(campo).removeAttribute("aria-invalid"); return si ? $(campo) : null; }
  $("formPedido").addEventListener("submit", function (ev) {
    ev.preventDefault(); if (enviando) return;
    var ids = Object.keys(carro), n = $("pNombre").value.trim(), c = $("pContacto").value.trim(), st = $("pEstado"); st.textContent = "";
    var m = [falta("pNombre", "eNombre", !n), falta("pContacto", "eContacto", !contactoOk(c)), falta("pAcepto", "eAcepto", !$("pAcepto").checked)].filter(Boolean)[0]; if (m) { m.focus(); return; }
    if (!ids.length || !ids.every(function (k) { return sePide(por(k)); })) { st.appendChild(el("p", "Quita del pedido los productos que no están disponibles.", "err")); return; }
    var t = suma(ids), ls = ids.map(function (k) { return por(k).linea; });
    var x = { folio: folio(), tipo: carro.piloto ? "Participar en el piloto (AP Monitor 24)" : carro["a-medida"] ? "Diseño a medida" : "Cotización", fecha: new Date().toISOString(), seg: ls.indexOf("industria") >= 0 ? "Industrial" : ls.indexOf("casa") >= 0 ? "Hogar" : ls.indexOf("luz") >= 0 ? "Luz" : "Servicios",
      nombre: n, org: "", contacto: c, ciudad: $("pCiudad").value.trim(), msg: $("pMsg").value.trim(), total: t.falta ? null : t.s, items: ids.map(function (k) { return { id: k, cant: carro[k], precio: precio(por(k)) || null }; }) };
    enviando = true; $("bEnviar").disabled = true; st.appendChild(el("p", "Enviando…"));
    var ir = cargando ? Promise.reject({ code: "cargando" }) : !db || !miId ? Promise.reject({ code: "sin_base" }) : mios.length >= 20 ? Promise.reject({ code: "limite" }) : db.collection("solicitudes").doc(miId).set({ pedidos: mios.concat([x]), actualizado: x.fecha });
    ir.then(function () {
      if (!mios.some(function (y) { return y.folio === x.folio; })) mios = mios.concat([x]); carro = {}; guarda(); st.textContent = ""; $("pMsg").value = ""; $("pAcepto").checked = false;
      var d = el("div"), h = el("h1", "Recibimos tu pedido"); h.tabIndex = -1; d.style.cssText = "display:grid;gap:18px;max-width:640px;padding-block:24px 60px";
      mete(d, h, el("p", "Guarda tu folio. Te respondemos a " + c + " con precio y disponibilidad. No se cobró nada."), vePedido(x, true), liga("#pedidos", "Ver mis pedidos", "btn p"));
      $("listo").textContent = ""; $("listo").appendChild(d); pintaMios(); pintaCarrito(); window.scrollTo(0, 0); h.focus({ preventScroll: true });
    }, function (e) {
      var k = e && e.code; st.textContent = "";
      mete(st, el("p", k === "sin_base" ? "Tu pedido NO se envió. Para enviarlo abre esta página en Claude con tu sesión iniciada." : k === "cargando" ? "Tu pedido todavía NO se envió: la página está terminando de cargar. Intenta otra vez en unos segundos." : k === "limite" ? "Tu pedido NO se envió: ya tienes 20 guardados. Borra uno en «Mis pedidos»." : "Tu pedido NO se envió por una falla (" + (k || "error") + "). Lo que escribiste sigue aquí; intenta de nuevo.", "err"), copiar("Copiar mi pedido", resumen(x)));
    }).then(function () { enviando = false; $("bEnviar").disabled = false; });
  });
  ["pNombre", "pContacto", "pAcepto"].forEach(function (i) { $(i).addEventListener("input", function () { $(i).removeAttribute("aria-invalid"); $("e" + i.slice(1)).hidden = true; }); });

  /* ---------- vistas ---------- */
  var TECNICAS = ["cadena", "panel", "modelos", "acabados", "rustico", "materiales", "home", "industrial", "software", "elegir", "placa", "electronica-plc", "como-trabajamos"], ANTES = { catalogo: "productos", solicitud: "carrito", "dos-mundos": "productos", empezar: "productos", "contacto-marca": "p-a-medida", interes: "productos" }, vista = "inicio", primera = true, buscando = false;
  function ruta() {
    var h = location.hash.slice(1); if (TECNICAS.indexOf(h) >= 0) { location.replace("ingenieria.html#" + h); return; } if (h === "proveedores" || h === "marca") { location.replace("equipo.html#" + h); return; } h = ANTES[h] || h;
    var p = h.slice(0, 2) === "p-" ? por(h.slice(2)) : null, v = p ? "producto" : h === "carrito" ? "carrito" : h === "pedidos" ? "pedidos" : "inicio", antes = vista; vista = v; $("avisoF").hidden = true;
    ["inicio", "producto", "carrito", "pedidos"].forEach(function (n) { $("v-" + n).hidden = n !== v; });
    if (p) pintaFicha(p); if (v === "carrito") pintaCarrito(); else $("listo").textContent = ""; if (v === "pedidos") pintaMios();
    document.title = p ? p.nombre + " · AP Electric" : "AP Electric";
    if (v !== "inicio") { window.scrollTo({ top: 0, behavior: "instant" }); var t = document.querySelector("#v-" + v + " h1[tabindex]:not([hidden])"); Array.prototype.forEach.call(document.querySelectorAll("#v-" + v + " h1"), function (x) { if (x.offsetParent) t = x; }); if (t && !primera) t.focus({ preventScroll: true }); }
    else { var cat = LINEAS.some(function (x) { return x[0] && x[0] === h; }); if (cat || (h === "productos" && antes === "inicio" && !primera)) { linea = cat ? h : linea; } if ((cat || (h === "productos" && antes !== "inicio")) && !buscando) { if (h === "productos") linea = ""; q = ""; $("busca").value = ""; } buscando = false; pintaLista(); var d = $(cat ? "productos" : h); if (d && h) d.scrollIntoView({ behavior: antes === "inicio" && !primera ? "smooth" : "instant" }); else if (antes !== "inicio") window.scrollTo(0, 0); }
    primera = false;
  }
  window.addEventListener("hashchange", ruta);
  document.addEventListener("click", function (e) { var a = e.target.closest && e.target.closest("a[href^='#']"); if (a && a.getAttribute("href") === location.hash) { e.preventDefault(); ruta(); } });
  function buscar() { q = $("busca").value.trim(); if (vista !== "inicio") { buscando = true; location.hash = "#productos"; } pintaLista(); }
  $("busca").addEventListener("input", function () { if (vista === "inicio") { q = this.value.trim(); pintaLista(); if (q) $("productos").scrollIntoView({ behavior: "instant" }); } });
  $("fBusca").addEventListener("submit", function (e) { e.preventDefault(); buscar(); $("productos").scrollIntoView(); });

  /* precio y disponibilidad cambian en vivo; no se repinta la ficha mientras alguien la usa salvo que cambie algo */
  function repinta() { pintaLista(); if (vista === "producto") { var p = por(location.hash.slice(3)); if (p) pintaFicha(p); } if (vista === "carrito") pintaCarrito(); var hay = C.some(function (p) { return !p.servicio && estado(p) === "venta"; }); if (hay) $("franja").textContent = "Algunos equipos ya están disponibles. Los demás se apartan sin pagar."; }
  pintaNumero(); pintaMios(); ruta();
  window.__tienda = { catalogo: C, estado: estado };
  if (!cargando) return;
  function fin() { cargando = false; pintaMios(); }
  window.claude.use("user").then(function (u) { if (u && u.canEdit && u.canEdit()) $("aEquipo").hidden = false; return u && u.id ? u.id() : null; }).then(function (id) { miId = id; return window.claude.use("db"); }).then(function (d) {
    if (!d) return fin();
    d.collection("tienda").onSnapshot(function (s) { var n = {}; s.docs.forEach(function (x) { n[x.id] = x.data() || {}; }); if (JSON.stringify(n) === JSON.stringify(vivos)) return; vivos = n; repinta(); }, function () {});
    if (!miId) return fin(); db = d;
    d.collection("solicitudes").doc(miId).onSnapshot(function (s) { mios = s.exists ? lista((s.data() || {}).pedidos).map(function (x) { x.folio = String(x.folio || ""); return x; }) : []; fin(); }, function () { db = null; fin(); });   // sin leer los pedidos anteriores no se escribe: se borrarían
    d.collection("confirmaciones").doc(miId).onSnapshot(function (s) { estados = s.exists ? s.data() || {} : {}; pintaMios(); }, function () {});
  }).catch(fin);
})();
