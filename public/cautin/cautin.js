/* Cautín: lenguaje de programación en español con unidades eléctricas.
   Aquí están los valores, leer (texto -> piezas) y armar (piezas -> árbol). El motor va en motor.js.
   No usa eval ni toca la página. */
(function (raiz) {
'use strict';
class Falla extends Error { constructor(m, l) { super(m); this.linea = l; } }

// ---- Valores con unidad: n = número; d = exponentes de [volt, ampere, segundo]
const D0 = [0, 0, 0], cant = (n, d) => ({ n, d: d || D0 });
class Ficha { constructor(m) { this.m = m || new Map(); } } // datos con nombre: {marca: "L298", v: 5V}
const UNI = { V: [1, 0, 0], A: [0, 1, 0], s: [0, 0, 1], ohm: [1, -1, 0], W: [1, 1, 0], Hz: [0, 0, -1], F: [-1, 1, 1], H: [1, -1, 1], J: [1, 1, 1] };
const PRE = { p: 1e-12, n: 1e-9, u: 1e-6, 'µ': 1e-6, m: 1e-3, k: 1e3, M: 1e6, G: 1e9 };
const esC = v => typeof v === 'object' && v !== null && v.d !== undefined;
const igD = (a, b) => a === b || a[0] === b[0] && a[1] === b[1] && a[2] === b[2];
const sinU = d => d === D0 || !d[0] && !d[1] && !d[2];
function nomU(d) {
  if (sinU(d)) return '';
  for (const k in UNI) if (igD(UNI[k], d)) return k === 'ohm' ? 'Ω' : k;
  return ['V', 'A', 's'].map((u, i) => d[i] ? u + (d[i] === 1 ? '' : '^' + d[i]) : '').filter(Boolean).join('·');
}
const cifra = x => String(Number(x.toPrecision(5)));
let gasto = 0; // tope para listas enormes o que se contienen a sí mismas
function texto(v, h = 0) {
  if (!h) gasto = 0;
  if (v === null || v === undefined) return 'nada';
  if (v === true) return 'verdadero';
  if (v === false) return 'falso';
  if (typeof v === 'string') return v;
  if (h > 20 || ++gasto > 20000) return '…';
  if (Array.isArray(v)) return '[' + v.map(x => texto(x, h + 1)).join(', ') + ']';
  if (v instanceof Ficha) return '{' + [...v.m].map(([k, x]) => k + ': ' + texto(x, h + 1)).join(', ') + '}';
  if (esC(v)) {
    const u = nomU(v.d);
    if (!u) return String(Number(v.n.toPrecision(12)));
    if (!Object.values(UNI).some(d => igD(d, v.d))) return cifra(v.n) + ' ' + u;
    const a = Math.abs(v.n);
    if (a === 0) return '0 ' + u;
    for (const [p, f] of [['G', 1e9], ['M', 1e6], ['k', 1e3], ['', 1], ['m', 1e-3], ['µ', 1e-6], ['n', 1e-9], ['p', 1e-12]])
      if (a >= f * 0.999995 || p === 'p') return cifra(v.n / f) + ' ' + p + u;
  }
  return v.pin ? v.pin : 'función';
}
const tipo = v => v === null ? 'nada' : typeof v === 'string' ? 'texto' : typeof v === 'boolean' ? 'verdadero/falso' : Array.isArray(v) ? 'lista' : v instanceof Ficha ? 'ficha' : esC(v) ? (sinU(v.d) ? 'número sin unidad' : 'valor en ' + nomU(v.d)) : v.pin ? 'pin' : 'función';

const NUM = /^(\d+(?:\.\d+)?|\.\d+)(?:([pnuµmkMG])?(ohms?|Hz|Ω|V|A|W|F|H|J|s)(?![\p{L}\d_])|([pnuµmkMG])(?![\p{L}\d_])|(%))?/u;
function hazNum(m) {
  const n = +m[1];
  if (m[5]) return cant(n / 100);
  const u = m[3] && (m[3] === 'Ω' || m[3] === 'ohms' ? 'ohm' : m[3]);
  return cant(n * (PRE[m[2] || m[4]] || 1), u ? UNI[u] : null);
}
// Lee lo que alguien contesta: "3.3", "3,3 V", "470 ohm", "10k"
function leeDato(t, unidad) {
  const s = String(t).trim().replace(',', '.'), neg = s[0] === '-', c = s.replace(/^[-+]\s*/, '').replace(/^([\d.]+)\s+/, '$1');
  const m = NUM.exec(c);
  if (!m || m[0].length !== c.length) return null;
  const v = hazNum(m);
  if (neg) v.n = -v.n;
  if (unidad) { if (sinU(v.d)) v.d = unidad.d; else if (!igD(v.d, unidad.d)) return null; }
  return v;
}

// ---- 1. Leer
const CLAVE = new Set(['sea', 'si', 'sino', 'mientras', 'repite', 'para', 'cada', 'en', 'funcion', 'regresa', 'escribe', 'alerta', 'sal', 'y', 'o', 'no', 'mod', 'verdadero', 'falso', 'nada', 'dentro', 'siempre', 'sigue', 'intenta', 'comprueba']);
const UNIDAD = /^([pnuµmkMG])?(ohms?|Hz|Ω|V|A|W|F|H|J|s)$/;
const SIN = { 'función': 'funcion' };
function leer(src, tolera) {
  const T = []; let i = 0, l = 1, hondo = 0; const pila = []; // dentro de ( y [ la línea sigue; dentro de { no
  const pon = (t, v, a) => T.push({ t, v, l, a, b: i }); // a..b: lugar en el texto
  while (i < src.length) {
    const c = src[i], a = i;
    if (c === '\n') { i++; if (!hondo) pon('nl', '\n', a); l++; continue; }
    if (/\s/.test(c)) { i++; continue; }
    if (c === '#') { while (i < src.length && src[i] !== '\n') i++; if (tolera) pon('com', '', a); continue; }
    if (c === '"') {
      let s = ''; i++;
      while (i < src.length && src[i] !== '"' && src[i] !== '\n') { if (src[i] === '\\' && i + 1 < src.length && src[i + 1] !== '\n') { i++; s += src[i] === 'n' ? '\n' : src[i]; } else s += src[i]; i++; }
      if (src[i] !== '"') { if (!tolera) throw new Falla('Falta cerrar las comillas de un texto.', l); } else i++;
      pon('txt', s, a); continue;
    }
    const m = /[\d.]/.test(c) && NUM.exec(src.slice(i, i + 40));
    if (m) {
      i += m[0].length;
      if (/[\p{L}_]/u.test(src[i] || '')) { const r = /^[\p{L}\d_]+/u.exec(src.slice(i))[0]; if (!tolera) throw new Falla('No conozco la unidad «' + r + '». Usa V, A, ohm, W, Hz, s, F o H.', l); i += r.length; }
      pon('num', hazNum(m), a); continue;
    }
    const p = /^[\p{L}_][\p{L}\d_]*/u.exec(src.slice(i, i + 80));
    if (p) { i += p[0].length; const w = SIN[p[0]] || p[0]; pon(CLAVE.has(w) ? 'cl' : 'id', w, a); continue; }
    const o = /^(==|!=|<=|>=|\+-|±|\+=|-=|\*=|\/=|[-+*/^<>=(){}\[\],.:])/.exec(src.slice(i, i + 2));
    if (!o) { if (!tolera) throw new Falla('No entiendo el signo «' + c + '».', l); i++; continue; }
    i += o[0].length;
    if (o[0] === '(' || o[0] === '[') hondo++;
    if (o[0] === '{') { pila.push(hondo); hondo = 0; }
    if (o[0] === '}') hondo = pila.pop() || 0;
    if (o[0] === ')' || o[0] === ']') hondo = Math.max(0, hondo - 1);
    pon('op', o[0] === '+-' ? '±' : o[0], a);
  }
  pon('fin', 'el final', i);
  return T;
}

// ---- 2. Armar
function armar(src) {
  const T = leer(src); let p = 0, enF = 0, enC = 0;
  const ve = v => T[p].t !== 'txt' && T[p].t !== 'num' && T[p].v === v;
  const come = v => ve(v) && (p++, true);
  const dice = t => t.t === 'nl' ? 'el fin de la línea' : t.t === 'num' ? texto(t.v) : '«' + t.v + '»';
  const pide = (v, q) => { if (!come(v)) throw new Falla('Esperaba «' + v + '»' + (q ? ' ' + q : '') + ' y encontré ' + dice(T[p]) + '.', T[p].l); };
  const nombre = () => { if (T[p].t !== 'id') throw new Falla(T[p].t === 'cl' ? '«' + T[p].v + '» es palabra del lenguaje; usa otro nombre.' : 'Aquí va un nombre y encontré ' + dice(T[p]) + '.', T[p].l); return T[p++].v; };
  const salta = () => { while (T[p].t === 'nl') p++; };
  function bloque() {
    salta(); pide('{', 'para abrir el bloque'); const l0 = T[p - 1].l, S = []; salta();
    while (!ve('}')) { if (T[p].t === 'fin') throw new Falla('Falta cerrar con «}» el bloque que abre en esta línea.', l0); S.push(orden()); fin(); }
    p++; return S;
  }
  const fin = () => { if (T[p].t === 'nl') salta(); else if (T[p].t !== 'fin' && !ve('}')) throw new Falla('Sobra ' + dice(T[p]) + '. Cada orden va en su propia línea.', T[p].l); };
  const ciclo = () => { enC++; const b = bloque(); enC--; return b; };
  function sies(l) {
    const c = expr(), b = bloque(), g = p; let s = null; salta();
    if (come('sino')) { const l2 = T[p - 1].l; s = come('si') ? [sies(l2)] : bloque(); } else p = g;
    return { k: 'si', c, b, s, l };
  }
  function cuerpo() { // (a, b) { … }   o   (a, b) = expresión
    const A = []; pide('(');
    if (!ve(')')) do { const l = T[p].l, n = nombre(); if (A.includes(n)) throw new Falla('El dato «' + n + '» está repetido.', l); A.push(n); } while (come(','));
    pide(')'); if (come('=')) { const l = T[p].l; return { A, b: [{ k: 'reg', e: expr(), l }] }; }
    const c = enC; enF++; enC = 0; const b = bloque(); enF--; enC = c; return { A, b };
  }
  function orden() {
    const l = T[p].l;
    if (come('sea')) { const n = nombre(); pide('=', 'después del nombre'); return { k: 'sea', n, e: expr(), l }; }
    if (ve('escribe') || ve('alerta')) { const k = T[p++].v, a = [expr()]; while (come(',')) a.push(expr()); return { k: 'esc', aviso: k === 'alerta', a, l }; }
    if (come('si')) return sies(l);
    if (come('sino')) throw new Falla('Este «sino» no tiene un «si» antes.', l);
    if (come('mientras')) return { k: 'mie', c: expr(), b: ciclo(), l };
    if (come('siempre')) return { k: 'sie', b: ciclo(), l };
    if (come('repite')) return { k: 'rep', c: expr(), b: ciclo(), l };
    if (come('para')) {
      if (come('cada')) { const n = nombre(); pide('en'); return { k: 'cada', n, e: expr(), b: ciclo(), l }; }
      const n = nombre(); pide('de'); const a = expr(); pide('a'); const z = expr(), s = come('por') ? expr() : null;
      return { k: 'para', n, a, z, s, b: ciclo(), l };
    }
    if (ve('funcion') && T[p + 1].v !== '(') { p++;
      const n = nombre(); return { k: 'fun', n, ...cuerpo(), l };
    }
    if (come('regresa')) { if (!enF) throw new Falla('«regresa» solo va dentro de una función.', l); return { k: 'reg', e: T[p].t === 'nl' || T[p].t === 'fin' || ve('}') ? null : expr(), l }; }
    if (come('sal')) { if (!enC) throw new Falla('«sal» solo va dentro de un ciclo.', l); return { k: 'sal', l }; }
    if (come('sigue')) { if (!enC) throw new Falla('«sigue» solo va dentro de un ciclo.', l); return { k: 'sig', l }; }
    if (come('intenta')) { const b = bloque(), g = p; let s = null; salta(); if (come('sino')) s = bloque(); else p = g; return { k: 'int', b, s, l }; }
    if (come('comprueba')) { const e = expr(), m = come(',') ? expr() : null; return { k: 'com', e, m, l }; }
    const e = expr();
    for (const o of ['=', '+=', '-=', '*=', '/=']) if (come(o)) { if (e.k !== 'var' && e.k !== 'ind') throw new Falla('A la izquierda de «' + o + '» va un nombre.', l); return { k: 'asi', o: e, op: o.length > 1 ? o[0] : '', e: expr(), l }; }
    return { k: 'exp', e, l };
  }
  const NIV = [['o'], ['y'], ['==', '!=', '<', '>', '<=', '>='], ['+', '-'], ['*', '/', 'mod']];
  const expr = () => bin(0);
  function bin(n) {
    if (n === 2 && ve('no')) { const l = T[p++].l; return { k: 'no', e: bin(2), l }; }
    if (n === NIV.length) return neg();
    let a = bin(n + 1);
    for (;;) {
      const l = T[p].l;
      if (n === 2 && come('dentro')) {
        pide('de'); const x = bin(3);
        if (come('±')) a = { k: 'den', a, x, t: bin(3), l }; else { pide('a', '(por ejemplo: dentro de 3.2V a 3.4V)'); a = { k: 'den', a, x, z: bin(3), l }; }
        continue;
      }
      if (n === 2 && come('en')) { // v en mV: el valor escrito en esa unidad
        const m = T[p].t === 'id' && UNIDAD.exec(T[p].v); if (!m) throw new Falla('Después de «en» va una unidad, como mV, kohm o A.', l);
        const u = m[2] === 'Ω' || m[2] === 'ohms' ? 'ohm' : m[2]; a = { k: 'en', e: a, f: PRE[m[1]] || 1, d: UNI[u], u: (m[1] === 'u' ? 'µ' : m[1] || '') + (u === 'ohm' ? 'Ω' : u), l }; p++; continue;
      }
      const o = NIV[n].find(ve); if (!o) return a;
      p++; a = { k: 'bin', o, a, b: bin(n + 1), l };
    }
  }
  function neg() { const l = T[p].l; if (come('-')) return { k: 'neg', e: neg(), l }; const a = post(); return come('^') ? { k: 'bin', o: '^', a, b: neg(), l } : a; }
  function post() {
    let e = atomo();
    for (;;) {
      const l = T[p].l;
      if (come('(')) { const A = []; if (!ve(')')) do A.push(expr()); while (come(',')); pide(')'); e = { k: 'lla', f: e, A, l }; }
      else if (come('[')) { const i = expr(); pide(']'); e = { k: 'ind', e, i, l }; }
      else if (come('.')) { if (T[p].t !== 'id' && T[p].t !== 'cl') throw new Falla('Después del punto va el nombre de un dato.', l); e = { k: 'ind', e, i: { k: 'val', v: T[p++].v, l }, l }; }
      else return e;
    }
  }
  function atomo() {
    const t = T[p], l = t.l;
    if (t.t === 'num' || t.t === 'txt') { p++; return { k: 'val', v: t.v, l }; }
    if (t.t === 'id') { p++; return { k: 'var', n: t.v, l }; }
    if (come('verdadero')) return { k: 'val', v: true, l };
    if (come('falso')) return { k: 'val', v: false, l };
    if (come('nada')) return { k: 'val', v: null, l };
    if (come('(')) { const e = expr(); pide(')'); return e; }
    if (come('[')) { const A = []; if (!ve(']')) do A.push(expr()); while (come(',')); pide(']'); return { k: 'lis', A, l }; }
    if (come('funcion')) return { k: 'lam', ...cuerpo(), l };
    if (come('{')) { // ficha
      const A = [], K = new Set(); salta();
      while (!ve('}')) {
        const c = T[p]; if (!['id', 'cl', 'txt'].includes(c.t)) throw new Falla('En una ficha va «nombre: valor» y encontré ' + dice(c) + '.', c.l);
        if (K.has(c.v)) throw new Falla('«' + c.v + '» está dos veces en la ficha.', c.l); K.add(c.v); p++; pide(':', 'después de «' + c.v + '»'); salta(); A.push([c.v, expr()]);
        const h = T[p].t === 'nl'; salta(); if (T[p].t === 'fin') throw new Falla('Falta cerrar la ficha con «}».', l); if (!come(',') && !h && !ve('}')) throw new Falla('Separa los datos de la ficha con comas.', T[p].l); salta();
      }
      p++; return { k: 'fic', A, l };
    }
    throw new Falla('Aquí falta un valor y encontré ' + dice(t) + '.', l);
  }
  const S = []; salta();
  while (T[p].t !== 'fin') { if (ve('}')) throw new Falla('Sobra una llave «}».', T[p].l); S.push(orden()); fin(); }
  return S;
}

raiz.Cautin = { leer, armar, texto, leeDato, Falla, Ficha, CLAVE, UNI, D0, nomU, igD, sinU, esC, cant, tipo, cifra, volts: n => cant(n, UNI.V) };
})(globalThis);
