/* Pantalla de Cautín: corre un programa dentro de un nodo, hace las preguntas y simula los pines.
   La usan la página del lenguaje y el cuaderno de DATASHEET AP. */
(function (raiz) {
'use strict';
const C = raiz.Cautin;
C.pantalla = function (nodo, op) {
  op = op || {}; let turno = 0, suelta = null, pines = null;
  const crea = (t, cls, x) => { const e = document.createElement(t); if (cls) e.className = cls; if (x !== undefined) e.textContent = x; return e; };
  const abajo = () => { nodo.scrollTop = nodo.scrollHeight; };
  const linea = (x, c) => { nodo.append(crea('div', c, x)); abajo(); };
  const estado = t => op.estado && op.estado(t);
  function pin(p, clase) {
    if (!pines) { pines = { d: crea('div', 'pines') }; nodo.prepend(pines.d); }
    const k = p + clase; if (pines[k]) return pines[k];
    const f = crea('label', 'pin ' + clase), n = crea('b', '', /^\d/.test(p) ? 'Pin ' + p : p), v = crea('span'), r = { v }; f.append(n);
    if (clase === 'lee') { const i = crea('input'); i.type = 'range'; i.min = 0; i.max = 5; i.step = 0.01; i.value = 2.5; r.i = i; const pon = () => { v.textContent = Number(i.value).toFixed(2) + ' V'; }; i.oninput = pon; pon(); f.append(i); }
    if (clase === 'entrada') { const i = crea('input'); i.type = 'checkbox'; i.checked = true; r.i = i; const pon = () => { v.textContent = i.checked ? 'alto' : 'bajo'; }; i.onchange = pon; pon(); f.append(i); }
    if (clase === 'sal') { const l = crea('i'); r.l = l; f.append(l); }
    f.append(v); pines.d.append(f); return (pines[k] = r);
  }
  function preguntar(p, resp) {
    return new Promise(ok => {
      const f = crea('form'), l = crea('label', '', p.x), av = crea('span'); f.append(l);
      const listo = (v, t) => { f.remove(); linea(p.x + ' ' + t); resp.push({ q: p.x, a: t }); suelta = null; ok(v); };
      suelta = () => { f.remove(); suelta = null; ok(); };
      const b = (t, h) => { const x = crea('button', '', t); x.type = 'button'; x.onclick = h; f.append(x); return x; }; let foco;
      if (p.t === 'confirma') { foco = b('Sí', () => listo(true, 'Sí')); b('No', () => listo(false, 'No')); f.onsubmit = e => e.preventDefault(); }
      else {
        const i = foco = crea('input'); i.autocomplete = 'off'; i.placeholder = p.nu ? 'en ' + p.nu : ''; i.setAttribute('aria-label', p.x); i.className = 'dato'; f.append(i);
        const manda = e => { if (e) e.preventDefault(); if (p.tx) { const t = i.value.trim().slice(0, 500); if (t) listo(t, t); else { av.textContent = 'Escribe la respuesta'; i.focus(); } return; } const v = C.leeDato(i.value, p.u); if (v === null) { av.textContent = p.nu ? 'Escribe un número en ' + p.nu + ', como 3.3' : 'Escribe un número, como 3.3'; i.focus(); } else listo(v, C.texto(v)); };
        b('Enviar', () => manda()); f.onsubmit = manda; f.append(av);
      }
      nodo.append(f); abajo(); foco.focus({ preventScroll: true });
    });
  }
  async function corre(src) {
    if (suelta) suelta(); const este = ++turno, lineas = [], resp = []; nodo.textContent = ''; pines = null; estado('Corriendo'); let n = 0, falla = null;
    try {
      const g = C.correr(C.armar(src)); let r = g.next();
      while (!r.done) {
        const v = r.value; let x;
        if (v.t === 'escribe' || v.t === 'alerta') {
          lineas.push({ x: v.x, a: v.t === 'alerta' }); if (lineas.length > 500) lineas.shift();
          linea(v.x, v.t === 'alerta' ? 'al' : ''); n++;
          if (n > 500) { const q = nodo.querySelector(':scope > div:not(.pines)'); if (q) q.remove(); }
          if (n % 100 === 0) await new Promise(q => setTimeout(q));
        } else if (v.t === 'espera') await new Promise(q => { const t = setTimeout(q, v.ms); suelta = () => { clearTimeout(t); suelta = null; q(); }; });
        else if (v.t === 'lee') x = C.volts(+pin(v.p, 'lee').i.value);
        else if (v.t === 'escucha') { // toma el deslizador varias veces, como lo haría la tarjeta
          const i = pin(v.p, 'lee').i, fin = Date.now() + v.ms; let lo = 9, hi = 0, k = 0, alto = null, vivo = true;
          for (;;) {
            const q = +i.value; lo = Math.min(lo, q); hi = Math.max(hi, q); if (alto === null) alto = q >= 1.5; if (alto ? q < 1 : q > 2) { alto = !alto; k++; }
            const falta = fin - Date.now(); if (falta <= 0 || !vivo) break;
            await new Promise(ok => { const t = setTimeout(ok, Math.min(20, falta)); suelta = () => { clearTimeout(t); suelta = null; vivo = false; ok(); }; });
          }
          x = { lo, hi, k };
        } else if (v.t === 'entrada') x = pin(v.p, 'entrada').i.checked;
        else if (v.t === 'pin') { const q = pin(v.p, 'sal'); q.l.style.opacity = 0.12 + v.v * 0.88; q.v.textContent = v.v === 1 ? 'encendido' : v.v === 0 ? 'apagado' : Math.round(v.v * 100) + '%'; }
        else { estado('Espera tu dato'); x = await preguntar(v, resp); }
        if (este !== turno) return null;
        estado('Corriendo'); r = g.next(x);
      }
      if (!n && !pines && !resp.length) linea('El programa terminó sin escribir nada.', 'no');
    } catch (e) {
      if (este !== turno) return null;
      falla = e instanceof C.Falla ? e : new C.Falla('El programa es demasiado complejo para esta versión.', 0);
      if (falla !== e) console.error(e); linea((falla.linea ? 'Línea ' + falla.linea + ': ' : '') + falla.message, 'er');
    }
    estado(falla ? 'Con error' : 'Terminó'); return { falla, lineas, resp };
  }
  const para = () => { turno++; if (suelta) suelta(); linea('Detenido.', 'no'); estado('Detenido'); };
  return { corre, para, linea };
};
})(globalThis);
