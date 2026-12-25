/* Administración: pedidos, precios y disponibilidad, proveedores y nombres. Quién puede escribir lo deciden las reglas de la base, no esta página. */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); }, C = window.AP_CATALOGO, T = window.AP_TIENDA;
  var ESTADOS = ["Recibida", "En revisión", "Respondida", "Piloto o muestra confirmados", "En lista de espera", "Cerrada", "No viable"], VENTA = [["preventa", "Preventa"], ["venta", "En venta"], ["agotado", "Agotado"], ["pausa", "En pausa"]];
  var db = null, todas = [], conf = {}, tienda = {}, ver = "abiertos";
  function el(t, x, c) { var e = document.createElement(t); if (x != null) e.textContent = x; if (c) e.className = c; return e; }
  function lista(v) { return Array.isArray(v) ? v.filter(function (z) { return z && typeof z === "object"; }) : []; }
  function nombre(id) { var p = C.filter(function (x) { return x.id === id; })[0]; return p ? p.nombre : (window.AP_NOMBRES_ANTES[id] || String(id)); }
  function campo(t, e, id) { var l = el("label", t, "campo"); e.id = id; l.htmlFor = id; l.appendChild(e); return l; }
  function guardar(col, id, dato, msg) { var r = db.collection(col).doc(id); msg.className = "gris chica"; msg.textContent = "Guardando…"; return r.get().then(function (d) { return d.exists ? r.update(dato) : r.set(dato); }).then(function () { msg.textContent = "Guardado"; }, function (e) { msg.className = "err"; msg.textContent = "No se guardó (" + ((e && e.code) || "error") + ")."; throw e; }); }

  function pintaPedidos() {
    var c = $("pedidosL"), f = []; if (c.contains(document.activeElement) && document.activeElement.tagName === "TEXTAREA") return; c.textContent = "";
    todas.forEach(function (u) { lista(u.pedidos).forEach(function (x) { f.push({ u: u.id, x: x, c: (conf[u.id] || {})[x.folio] || {} }); }); }); f.sort(function (a, b) { return String(a.x.fecha) < String(b.x.fecha) ? 1 : -1; });
    var cerr = ["Cerrada", "No viable"], ab = f.filter(function (y) { return cerr.indexOf(y.c.estado) < 0; }); $("nAb").textContent = "Por atender (" + ab.length + ")"; $("nTo").textContent = "Todos (" + f.length + ")"; $("nAb").setAttribute("aria-pressed", String(ver === "abiertos")); $("nTo").setAttribute("aria-pressed", String(ver === "todos"));
    var v = ver === "todos" ? f : ab; if (!v.length) { c.appendChild(el("p", ver === "todos" ? "Todavía no hay pedidos." : "No hay pedidos por atender.", "gris")); return; }
    v.forEach(function (y, i) {
      var x = y.x, d = el("article", null, "ped"), cab = el("div", null, "renglon"); d.dataset.folio = x.folio; cab.appendChild(el("span", x.folio || "(sin folio)", "folio")); cab.appendChild(el("span", String(x.fecha || "").slice(0, 10) + " · " + (x.tipo || ""), "gris")); d.appendChild(cab);
      d.appendChild(el("b", lista(x.items).map(function (k) { return (+k.cant || 1) + " × " + nombre(k.id) + (+k.precio ? " (" + T.pesos(+k.precio) + ")" : ""); }).join(" · ") || "Sin productos"));
      d.appendChild(el("p", [x.nombre || x.org, x.contacto || "sin contacto", x.ciudad, x.seg].filter(Boolean).join(" · "))); if (x.msg) d.appendChild(el("p", x.msg, "gris"));
      var s = el("select"), n = el("textarea"), b = el("button", "Guardar respuesta", "btn p c"), m = el("span", "", "gris chica"); ESTADOS.forEach(function (e) { s.add(new Option(e, e)); }); s.value = ESTADOS.indexOf(y.c.estado) >= 0 ? y.c.estado : "Recibida"; n.rows = 2; n.maxLength = 500; n.value = y.c.nota || ""; b.type = "button"; m.setAttribute("role", "status");
      b.addEventListener("click", function () { var p = {}; p[x.folio] = { estado: s.value, nota: n.value.trim(), fecha: new Date().toISOString() }; b.focus(); guardar("confirmaciones", y.u, p, m).catch(function () {}); });
      d.appendChild(campo("Estado", s, "es" + i)); d.appendChild(campo("Respuesta que verá el cliente", n, "no" + i)); var r = el("div", null, "fila"); r.appendChild(b); r.appendChild(m); d.appendChild(r); c.appendChild(d);
    });
  }
  function pintaPrecios() {
    var c = $("preciosL"); if (c.contains(document.activeElement) && document.activeElement.tagName === "INPUT") return; c.textContent = "";
    T.abiertos().forEach(function (p) {
      var v = tienda[p.id] || {}, d = el("article", null, "ped"), h = el("h3", p.nombre), pr = el("input"), s = el("select"), n = el("input"), b = el("button", "Guardar", "btn p c"), m = el("span", "", "gris chica"), puede = T.puedeVenderse(p); d.dataset.id = p.id;
      pr.type = "number"; pr.min = 0; pr.step = 1; pr.inputMode = "numeric"; pr.placeholder = "Por definir"; pr.value = T.precio(v) || ""; n.maxLength = 200; n.value = typeof v.nota === "string" ? v.nota : ""; b.type = "button"; m.setAttribute("role", "status");
      VENTA.forEach(function (e) { var o = new Option(e[1], e[0]); if (e[0] === "venta" && !puede) o.disabled = true; s.add(o); }); s.value = T.estado(p, v);
      d.appendChild(h); if (!puede) d.appendChild(el("p", (p.placas || []).length ? "Va en la etapa " + T.etapa(p) + " de 7. «En venta» se habilita en la " + T.minimo(p) + (p.red ? " (certificado, porque toca 127 V)." : " (piloto terminado).") : "«En venta» se habilita cuando las piezas estén impresas y probadas.", "gris chica"));
      var g = el("div", null, "tres"); g.appendChild(campo("Precio en MXN", pr, "pr_" + p.id)); g.appendChild(campo("Disponibilidad", s, "di_" + p.id)); g.appendChild(campo("Nota para el cliente", n, "nt_" + p.id)); d.appendChild(g);
      b.addEventListener("click", function () { var k = pr.value === "" ? 0 : +pr.value; if (!(k >= 0) || k > 1e7) { m.className = "err"; m.textContent = "Escribe un precio válido o déjalo vacío."; return; } if (s.value === "venta" && !k && !p.servicio) { m.className = "err"; m.textContent = "Para ponerlo en venta escribe el precio."; return; } b.focus(); guardar("tienda", p.id, { precio: Math.round(k), estado: s.value, nota: n.value.trim(), actualizado: new Date().toISOString() }, m).catch(function () {}); });
      var r = el("div", null, "fila"); r.appendChild(b); r.appendChild(m); d.appendChild(r); c.appendChild(d);
    });
  }
  $("nAb").addEventListener("click", function () { ver = "abiertos"; pintaPedidos(); }); $("nTo").addEventListener("click", function () { ver = "todos"; pintaPedidos(); });
  function cerrado(t) { $("puerta").textContent = t; $("adentro").hidden = true; }
  if (!window.claude || !window.claude.use) return cerrado("Esta parte funciona dentro de Claude, con la sesión de quien administra la página.");
  window.claude.use("user").then(function (u) {
    if (!(u && u.canEdit && u.canEdit())) return cerrado("Solo quien administra la página puede ver los pedidos y cambiar precios.");
    return window.claude.use("db").then(function (d) {
      if (!d) return cerrado("No se pudo abrir la base de la página. Recarga e intenta de nuevo."); db = d; $("puerta").textContent = ""; $("adentro").hidden = false;
      function oye(col, f, donde) { d.collection(col).onSnapshot(function (s) { f(s.docs); }, function (e) { $(donde).textContent = "No se pudo leer (" + ((e && e.code) || "error") + ")."; }); }
      oye("solicitudes", function (z) { todas = z.map(function (x) { var o = Object.assign({}, x.data() || {}); o.id = x.id; return o; }); pintaPedidos(); }, "pedidosL");
      oye("confirmaciones", function (z) { conf = {}; z.forEach(function (x) { conf[x.id] = x.data() || {}; }); pintaPedidos(); }, "pedidosL");
      oye("tienda", function (z) { tienda = {}; z.forEach(function (x) { tienda[x.id] = x.data() || {}; }); pintaPrecios(); }, "preciosL"); pintaPrecios();
    });
  }).catch(function () { cerrado("No se pudo abrir la base de la página. Recarga e intenta de nuevo."); });
})();

(function () {
  "use strict";
  var CATEGORIAS = ["Componentes", "PCB y ensamble", "Manufactura en México", "Gabinetes y plásticos", "Certificación y pruebas", "Radio y homologación", "Marca y legal"];
  var ESTADOS = ["Por verificar", "Por contactar", "Cotizando", "Verificado", "Aprobado", "Descartado"];
  var $ = function (id) { return document.getElementById(id); };
  var proveedores = [], nombres = [], filtroEstado = "", puedeEditar = false, db = null, editando = null;

  CATEGORIAS.forEach(function (c) { $("fCategoria").add(new Option(c, c)); $("eCategoria").add(new Option(c, c)); });
  ESTADOS.forEach(function (e) { $("eEstado").add(new Option(e, e)); });

  function txt(tag, text, cls) { var el = document.createElement(tag); if (text != null) el.textContent = text; if (cls) el.className = cls; return el; }
  function enlace(url, texto) {
    if (!/^https?:\/\//i.test(url || "")) return null;
    var a = txt("a", texto); a.href = url; a.target = "_blank"; a.rel = "noopener noreferrer"; return a;
  }
  function cadenas(v) { return Array.isArray(v) ? v.filter(function (z) { return typeof z === "string"; }) : []; }   // datos de la base: se asumen malformados
  function pill(e) { var s = txt("span", e, "pill"); s.setAttribute("data-e", e); return s; }

  function pintarResumen() {
    var cont = $("resumen"); cont.textContent = "";
    ESTADOS.forEach(function (e) {
      var n = proveedores.filter(function (p) { return p.estado === e; }).length;
      var b = txt("button"); b.type = "button"; b.setAttribute("aria-pressed", String(filtroEstado === e));
      b.appendChild(txt("b", String(n), "mono")); b.appendChild(txt("span", e));
      b.addEventListener("click", function () { filtroEstado = filtroEstado === e ? "" : e; pintar(); });
      cont.appendChild(b);
    });
  }

  function pintar() {
    pintarResumen();
    var q = $("fBuscar").value.trim().toLowerCase(), cat = $("fCategoria").value, lin = $("fLinea").value;
    var lista = proveedores.filter(function (p) {
      if (filtroEstado && p.estado !== filtroEstado) return false;
      if (cat && p.categoria !== cat) return false;
      if (lin && p.linea !== lin && p.linea !== "Todas las líneas") return false;
      if (q && [p.nombre, p.suministra, p.ubicacion, p.siguiente].join(" ").toLowerCase().indexOf(q) < 0) return false;
      return true;
    }).sort(function (a, b) { return CATEGORIAS.indexOf(a.categoria) - CATEGORIAS.indexOf(b.categoria) || String(a.nombre).localeCompare(String(b.nombre)); });
    var tb = $("filas"); tb.textContent = "";
    if (!lista.length) {
      var tr = txt("tr"), td = txt("td", proveedores.length ? "Ningún proveedor coincide con el filtro." : (db ? "Todavía no hay proveedores. Usa «Agregar proveedor» para crear el primero." : "La lista vive en la base de datos de la página: ábrela dentro de Claude con tu sesión iniciada."), "vacio");
      td.colSpan = 7; tr.appendChild(td); tb.appendChild(tr); return;
    }
    lista.forEach(function (p) {
      var tr = txt("tr");
      var c1 = txt("td"); c1.appendChild(txt("b", p.nombre));
      var meta = txt("span", p.ubicacion || "", "gris chica"); c1.appendChild(meta);
      var s = enlace(p.sitio, "sitio"); if (s) { c1.appendChild(document.createElement("br")); c1.appendChild(s); }
      tr.appendChild(c1);
      tr.appendChild(txt("td", p.categoria));
      var c3 = txt("td", p.suministra || "");
      var f = enlace(p.fuente, "fuente"); if (f) { c3.appendChild(document.createTextNode(" · ")); c3.appendChild(f); }
      tr.appendChild(c3);
      tr.appendChild(txt("td", p.linea));
      var c5 = txt("td"); c5.appendChild(pill(p.estado)); tr.appendChild(c5);
      tr.appendChild(txt("td", p.siguiente || ""));
      var c7 = txt("td");
      if (puedeEditar) { var b = txt("button", "Editar", "btn c"); b.type = "button"; b.addEventListener("click", function () { abrir(p); }); c7.appendChild(b); }
      tr.appendChild(c7);
      tb.appendChild(tr);
    });
  }

  function pintarNombres() {
    var tb = $("nombres"); tb.textContent = "";
    if (!nombres.length) { var tr = txt("tr"), td = txt("td", db ? "Todavía no hay nombres en estudio." : "Los nombres viven en la base de datos de la página: ábrela dentro de Claude.", "vacio"); td.colSpan = 4; tr.appendChild(td); tb.appendChild(tr); return; }
    nombres.slice().sort(function (a, b) { return (a.orden || 99) - (b.orden || 99); }).forEach(function (n) {
      var tr = txt("tr"), c1 = txt("td"); c1.appendChild(txt("b", n.nombre)); tr.appendChild(c1);
      tr.appendChild(txt("td", n.tipo || ""));
      var c3 = txt("td"); c3.appendChild(pill(n.estado || "")); tr.appendChild(c3);
      tr.appendChild(txt("td", n.nota || ""));
      tb.appendChild(tr);
    });
  }

  ["fBuscar", "fCategoria", "fLinea"].forEach(function (id) { $(id).addEventListener("input", pintar); });

  var CAMPOS = { nombre: "eNombre", estado: "eEstado", categoria: "eCategoria", linea: "eLinea", ubicacion: "eUbicacion", suministra: "eSuministra", sitio: "eSitio", fuente: "eFuente", siguiente: "eSiguiente" };
  function abrir(p) {
    editando = p || null;
    $("edTitulo").textContent = p ? "Editar: " + p.nombre : "Nuevo proveedor";
    Object.keys(CAMPOS).forEach(function (k) { $(CAMPOS[k]).value = p ? (p[k] || "") : ""; });
    if (!p) { $("eEstado").value = "Por contactar"; $("eCategoria").value = CATEGORIAS[0]; $("eLinea").value = "Todas las líneas"; }
    $("edBorrar").hidden = !p; $("edBorrar").textContent = "Borrar"; $("edBorrar").dataset.confirmar = "";
    $("edMsg").textContent = ""; $("editor").hidden = false; $("eNombre").focus();
  }
  $("btnNuevo").addEventListener("click", function () { abrir(null); });
  $("edCancelar").addEventListener("click", function () { $("editor").hidden = true; });
  $("edGuardar").addEventListener("click", function () {
    var d = {}; Object.keys(CAMPOS).forEach(function (k) { d[k] = $(CAMPOS[k]).value.trim(); });
    if (!d.nombre) { $("edMsg").className = "msg mal"; $("edMsg").textContent = "Escribe el nombre del proveedor."; return; }
    d.actualizado = new Date().toISOString();
    var ref = editando ? db.collection("proveedores").doc(editando.id) : db.collection("proveedores").doc();
    $("edMsg").className = "msg"; $("edMsg").textContent = "Guardando…";
    (editando ? ref.update(d) : ref.set(d)).then(function () { $("editor").hidden = true; }).catch(function (e) {
      $("edMsg").className = "msg mal"; $("edMsg").textContent = "No se guardó (" + (e && e.code || "error") + "). Solo quien puede editar la página guarda cambios.";
    });
  });
  $("edBorrar").addEventListener("click", function () {
    var b = $("edBorrar");
    if (!b.dataset.confirmar) { b.dataset.confirmar = "1"; b.textContent = "Confirmar borrado"; return; }
    db.collection("proveedores").doc(editando.id).delete().then(function () { $("editor").hidden = true; }).catch(function (e) {
      $("edMsg").className = "msg mal"; $("edMsg").textContent = "No se borró (" + (e && e.code || "error") + ").";
    });
  });

  var interes = [], usuario = null;
  function pintarInteres() {
    if (!puedeEditar || !usuario || !interes.length) return;
    $("iEquipo").hidden = false;
    usuario.profiles(interes.map(function (x) { return x.id; })).catch(function () { return {}; }).then(function (ps) {
      var tb = $("iLista"); tb.textContent = "";
      interes.forEach(function (x) { var tr = txt("tr"), pr = ps && ps[x.id]; tr.appendChild(txt("td", (pr && pr.name) || "Alguien")); tr.appendChild(txt("td", cadenas(x.productos).join(", "))); tr.appendChild(txt("td", x.nota || "")); tb.appendChild(tr); });
    });
  }

  pintar(); pintarNombres(); pintarInteres();

  if (!window.claude || !window.claude.use) { $("modo").textContent = "Vista sin base de datos"; return; }
  window.claude.use("user").then(function (u) {
    usuario = u;
    puedeEditar = !!(u && u.canEdit && u.canEdit());
    pintarInteres();
    $("btnNuevo").hidden = !puedeEditar;
    $("modo").textContent = puedeEditar ? "Puedes editar" : "Solo lectura";
    pintar();
  }).catch(function () {});
  window.claude.use("db").then(function (d) {
    if (!d) { $("modo").textContent = "Vista sin base de datos"; return; }
    db = d;
    db.collection("proveedores").onSnapshot(function (s) {
      proveedores = s.docs.map(function (x) { var o = x.data() || {}; o.id = x.id; return o; }); pintar();
    }, function (e) { $("modo").textContent = "No se pudo leer la lista (" + e.code + ")"; });
    db.collection("interes").onSnapshot(function (s) {
      interes = s.docs.map(function (x) { var o = x.data() || {}; o.id = x.id; return o; });
      pintarInteres();
    }, function () {});
    db.collection("nombres").onSnapshot(function (s) {
      nombres = s.docs.map(function (x) { var o = x.data() || {}; o.id = x.id; return o; }); pintarNombres();
    }, function () {});
    pintar(); pintarNombres();
  });
})();
