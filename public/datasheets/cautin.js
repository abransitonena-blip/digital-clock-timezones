/* Se arma con herramientas/biblioteca.py desde public/cautin. No la edites aquí. */
/* Cautín: lenguaje de programación en español con unidades eléctricas.
   Etapas: leer (texto -> piezas) · armar (piezas -> árbol) · correr (árbol -> resultados).
   No usa eval ni toca la página: pide datos y escribe mediante yield. */
(function (raiz) {
'use strict';
class Falla extends Error { constructor(m, l) { super(m); this.linea = l; } }

// ---- Valores con unidad: n = número; d = exponentes de [volt, ampere, segundo]
const cant = (n, d) => ({ n, d: d || [0, 0, 0] });
const UNI = { V: [1, 0, 0], A: [0, 1, 0], s: [0, 0, 1], ohm: [1, -1, 0], W: [1, 1, 0], Hz: [0, 0, -1], F: [-1, 1, 1], H: [1, -1, 1], J: [1, 1, 1] };
const PRE = { p: 1e-12, n: 1e-9, u: 1e-6, 'µ': 1e-6, m: 1e-3, k: 1e3, M: 1e6, G: 1e9 };
const esC = v => v && typeof v === 'object' && 'n' in v;
const igD = (a, b) => a.every((x, i) => x === b[i]);
const sinU = d => d.every(x => x === 0);
function nomU(d) {
  if (sinU(d)) return '';
  for (const k in UNI) if (igD(UNI[k], d)) return k === 'ohm' ? 'Ω' : k;
  return ['V', 'A', 's'].map((u, i) => d[i] ? u + (d[i] === 1 ? '' : '^' + d[i]) : '').filter(Boolean).join('·');
}
const cifra = x => String(Number(x.toPrecision(5)));
function texto(v) {
  if (v === null || v === undefined) return 'nada';
  if (v === true) return 'verdadero';
  if (v === false) return 'falso';
  if (typeof v === 'string') return v;
  if (Array.isArray(v)) return '[' + v.map(texto).join(', ') + ']';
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
const tipo = v => v === null ? 'nada' : typeof v === 'string' ? 'texto' : typeof v === 'boolean' ? 'verdadero/falso' : Array.isArray(v) ? 'lista' : esC(v) ? (sinU(v.d) ? 'número sin unidad' : 'valor en ' + nomU(v.d)) : v.pin ? 'pin' : 'función';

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
const CLAVE = new Set(['sea', 'si', 'sino', 'mientras', 'repite', 'para', 'cada', 'en', 'funcion', 'regresa', 'escribe', 'alerta', 'sal', 'y', 'o', 'no', 'mod', 'verdadero', 'falso', 'nada', 'dentro', 'siempre']);
const SIN = { 'función': 'funcion' };
function leer(src, tolera) {
  const T = []; let i = 0, l = 1, hondo = 0;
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
    const o = /^(==|!=|<=|>=|\+-|±|[-+*/^<>=(){}\[\],])/.exec(src.slice(i, i + 2));
    if (!o) { if (!tolera) throw new Falla('No entiendo el signo «' + c + '».', l); i++; continue; }
    i += o[0].length;
    if (o[0] === '(' || o[0] === '[') hondo++;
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
    if (come('funcion')) {
      const n = nombre(), A = []; pide('(');
      if (!ve(')')) do A.push(nombre()); while (come(','));
      pide(')'); const c = enC; enF++; enC = 0; const b = bloque(); enF--; enC = c; return { k: 'fun', n, A, b, l };
    }
    if (come('regresa')) { if (!enF) throw new Falla('«regresa» solo va dentro de una función.', l); return { k: 'reg', e: T[p].t === 'nl' || T[p].t === 'fin' || ve('}') ? null : expr(), l }; }
    if (come('sal')) { if (!enC) throw new Falla('«sal» solo va dentro de un ciclo.', l); return { k: 'sal', l }; }
    const e = expr();
    if (ve('=')) { p++; if (e.k !== 'var' && e.k !== 'ind') throw new Falla('A la izquierda de «=» va un nombre.', l); return { k: 'asi', o: e, e: expr(), l }; }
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
    throw new Falla('Aquí falta un valor y encontré ' + dice(t) + '.', l);
  }
  const S = []; salta();
  while (T[p].t !== 'fin') { if (ve('}')) throw new Falla('Sobra una llave «}».', T[p].l); S.push(orden()); fin(); }
  return S;
}

// ---- 3. Correr
// Órdenes para una tarjeta Arduino Uno. Aquí se piden con yield; quien corre el programa las simula.
const PINES = ['A0', 'A1', 'A2', 'A3', 'A4', 'A5'], PWM = [3, 5, 6, 9, 10, 11];
const HW = { lee: 1, entrada: 1, prende: 1, apaga: 1, pulso: 2, espera: 1, tiempo: 0, escucha: 2, minimo: 1, maximo: 1, cambios: 1 };
function pinDe(v, l, analogo, cual = 'lee') {
  if (v && v.pin) return v.pin;
  if (analogo) throw new Falla('«' + cual + '» usa un pin de A0 a A5.', l);
  if (!esC(v) || !sinU(v.d) || !Number.isInteger(v.n) || v.n < 0 || v.n > 13) throw new Falla('Aquí va un pin, de 0 a 13 o de A0 a A5, y llegó: ' + texto(v) + '.', l);
  return String(v.n);
}
const REG = Symbol(), SAL = Symbol(), TOPE = 300000;
const num = (v, l, q) => { if (!esC(v)) throw new Falla((q || 'Aquí') + ' va un número y llegó: ' + tipo(v) + '.', l); return v; };
const junta = (a, b, l, q) => { num(a, l); num(b, l); if (!igD(a.d, b.d)) throw new Falla('No se puede ' + q + ' ' + texto(a) + ' con ' + texto(b) + ': ' + (sinU(a.d) || sinU(b.d) ? 'a uno le falta la unidad.' : 'son unidades distintas.'), l); };
const real = (n, d, l) => { if (!Number.isFinite(n)) throw new Falla('El resultado es demasiado grande o no existe.', l); return cant(n, d); };
const cerca = (a, b) => Math.abs(a - b) <= 1e-9 * Math.max(Math.abs(a), Math.abs(b));
const FN = {
  raiz: [1, (a, l) => { num(a, l); if (a.n < 0) throw new Falla('No hay raíz de un número negativo.', l); if (a.d.some(x => x % 2)) throw new Falla('No se puede sacar raíz de ' + texto(a) + '.', l); return cant(Math.sqrt(a.n), a.d.map(x => x / 2)); }],
  abs: [1, (a, l) => cant(Math.abs(num(a, l).n), a.d)],
  redondea: [2, (a, b, l) => { num(a, l); num(b, l); const f = 10 ** b.n; return real(Math.round(a.n * f) / f, a.d, l); }],
  min: [2, (a, b, l) => (junta(a, b, l, 'comparar'), a.n <= b.n ? a : b)],
  max: [2, (a, b, l) => (junta(a, b, l, 'comparar'), a.n >= b.n ? a : b)],
  largo: [1, (a, l) => { if (typeof a !== 'string' && !Array.isArray(a)) throw new Falla('«largo» es para textos y listas.', l); return cant(a.length); }],
  agrega: [2, (a, b, l) => { if (!Array.isArray(a)) throw new Falla('«agrega» necesita una lista primero.', l); if (a.length >= 10000) throw new Falla('La lista pasó de 10 000 elementos.', l); a.push(b); return a; }],
  azar: [2, (a, b, l) => (junta(a, b, l, 'usar'), cant(a.n + Math.random() * (b.n - a.n), a.d))],
  paralelo: [2, (a, b, l) => { junta(a, b, l, 'poner en paralelo'); if (a.n + b.n === 0) throw new Falla('Las dos resistencias valen cero.', l); return cant(a.n * b.n / (a.n + b.n), a.d); }],
  numero: [1, (a, l) => cant(num(a, l).n)],
};
const parecido = (n, L) => {
  const D = (a, b) => { let r = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { const s = [i]; for (let j = 1; j <= b.length; j++) s[j] = Math.min(r[j] + 1, s[j - 1] + 1, r[j - 1] + (a[i - 1] !== b[j - 1])); r = s; } return r[b.length]; };
  const m = L.map(x => [D(n.toLowerCase(), x.toLowerCase()), x]).sort((a, b) => a[0] - b[0])[0];
  return m && m[0] <= (n.length > 4 ? 2 : 1) ? ' ¿Quisiste decir «' + m[1] + '»?' : '';
};
function* correr(arbol) {
  let pasos = 0, hondo = 0;
  const base = { v: new Map(), p: null };
  for (const k in UNI) base.v.set(k, cant(1, UNI[k]));
  for (const k in FN) base.v.set(k, { nat: k, na: FN[k][0] });
  for (const k of PINES) base.v.set(k, { pin: k });
  for (const k in HW) base.v.set(k, { hw: k, nat: k });
  const t0 = Date.now(), oido = {};
  base.v.set('pregunta', { nat: 'pregunta' }); base.v.set('confirma', { nat: 'confirma' });
  const busca = (n, E, l) => { for (let e = E; e; e = e.p) if (e.v.has(n)) return e; const L = []; for (let e = E; e; e = e.p) L.push(...e.v.keys()); throw new Falla('No conozco «' + n + '».' + (parecido(n, L) || ' Créalo con «sea ' + n + ' = …».'), l); };
  const boo = (v, l) => { if (typeof v !== 'boolean') throw new Falla('Aquí va algo verdadero o falso y llegó: ' + tipo(v) + '.', l); return v; };
  const lugar = (L, i, l) => { if (!Array.isArray(L)) throw new Falla('Solo las listas usan corchetes.', l); num(i, l); if (!Number.isInteger(i.n) || i.n < 1 || i.n > L.length) throw new Falla('La lista tiene ' + L.length + ' y pediste el lugar ' + texto(i) + '. Se cuenta desde 1.', l); return i.n - 1; };
  const cuenta = l => { if (++pasos > TOPE) throw new Falla('El programa dio demasiadas vueltas y lo detuve. Revisa el ciclo.', l); };
  const igual = (a, b, l) => { if (esC(a) && esC(b)) { junta(a, b, l, 'comparar'); return cerca(a.n, b.n); } return Array.isArray(a) && Array.isArray(b) ? a.length === b.length && a.every((x, i) => igual(x, b[i], l)) : a === b; };
  function* ev(e, E) {
    cuenta(e.l);
    switch (e.k) {
      case 'val': return e.v;
      case 'var': return busca(e.n, E, e.l).v.get(e.n);
      case 'lis': { const r = []; for (const x of e.A) r.push(yield* ev(x, E)); return r; }
      case 'no': return !boo(yield* ev(e.e, E), e.l);
      case 'neg': { const v = num(yield* ev(e.e, E), e.l); return cant(-v.n, v.d); }
      case 'ind': { const L = yield* ev(e.e, E); return L[lugar(L, yield* ev(e.i, E), e.l)]; }
      case 'den': {
        const a = yield* ev(e.a, E), x = yield* ev(e.x, E); junta(a, x, e.l, 'comparar'); let lo = x.n, hi;
        if (e.t) { const t = num(yield* ev(e.t, E), e.l); let m; if (sinU(t.d) && !sinU(x.d)) m = Math.abs(x.n * t.n); else { junta(x, t, e.l, 'sumar'); m = Math.abs(t.n); } lo = x.n - m; hi = x.n + m; }
        else { const z = yield* ev(e.z, E); junta(a, z, e.l, 'comparar'); hi = z.n; }
        return (a.n >= lo || cerca(a.n, lo)) && (a.n <= hi || cerca(a.n, hi));
      }
      case 'bin': {
        const o = e.o, a = yield* ev(e.a, E);
        if (o === 'y') return boo(a, e.l) && boo(yield* ev(e.b, E), e.l);
        if (o === 'o') return boo(a, e.l) || boo(yield* ev(e.b, E), e.l);
        const b = yield* ev(e.b, E), l = e.l;
        if (o === '==') return igual(a, b, l);
        if (o === '!=') return !igual(a, b, l);
        if (o === '+' && (typeof a === 'string' || typeof b === 'string')) { const s = texto(a) + texto(b); if (s.length > 20000) throw new Falla('El texto creció demasiado.', l); return s; }
        num(a, l); num(b, l);
        if (o === '*') return real(a.n * b.n, a.d.map((x, i) => x + b.d[i]), l);
        if (o === '/') { if (b.n === 0) throw new Falla('No se puede dividir entre cero.', l); return real(a.n / b.n, a.d.map((x, i) => x - b.d[i]), l); }
        if (o === '^') { if (!sinU(b.d)) throw new Falla('El exponente no lleva unidad.', l); const d = a.d.map(x => x * b.n); if (!d.every(Number.isInteger)) throw new Falla('Con unidades, usa exponentes enteros o «raiz».', l); return real(a.n ** b.n, d, l); }
        junta(a, b, l, { '+': 'sumar', '-': 'restar', mod: 'dividir' }[o] || 'comparar');
        if (o === '+') return real(a.n + b.n, a.d, l);
        if (o === '-') return real(a.n - b.n, a.d, l);
        if (o === 'mod') { if (b.n === 0) throw new Falla('No se puede dividir entre cero.', l); return cant(a.n - b.n * Math.floor(a.n / b.n), a.d); }
        const q = cerca(a.n, b.n);
        return o === '<' ? !q && a.n < b.n : o === '>' ? !q && a.n > b.n : o === '<=' ? q || a.n < b.n : q || a.n > b.n;
      }
      case 'lla': {
        const f = yield* ev(e.f, E), A = []; for (const x of e.A) A.push(yield* ev(x, E));
        const n = f && (f.nat || f.nom), faltan = k => { if (A.length !== k) throw new Falla('«' + n + '» lleva ' + k + (k === 1 ? ' dato' : ' datos') + ' y le diste ' + A.length + '.', e.l); };
        if (f && f.nat === 'confirma') { faltan(1); return yield { t: 'confirma', x: texto(A[0]) }; }
        if (f && f.nat === 'pregunta') {
          if (A.length < 1 || A.length > 2) faltan(1);
          if (A[1] !== undefined) num(A[1], e.l, 'En la unidad');
          return yield { t: 'pregunta', x: texto(A[0]), u: A[1] || null, nu: A[1] ? nomU(A[1].d) : '' };
        }
        if (f && f.hw) {
          faltan(HW[f.hw]); const l = e.l;
          if (f.hw === 'tiempo') return cant((Date.now() - t0) / 1000, UNI.s);
          if (f.hw === 'espera') { junta(A[0], cant(0, UNI.s), l, 'esperar'); if (A[0].n < 0) throw new Falla('No se puede esperar un tiempo negativo.', l); if (A[0].n > 0) pasos = 0; yield { t: 'espera', ms: A[0].n * 1000 }; return null; }
          const p = pinDe(A[0], l, !['entrada', 'prende', 'apaga', 'pulso'].includes(f.hw), f.hw);
          if (f.hw === 'lee') { const r = yield { t: 'lee', p, x: 'Voltaje en ' + p, u: cant(1, UNI.V), nu: 'V' }; return r; }
          if (f.hw === 'minimo' || f.hw === 'maximo' || f.hw === 'cambios') {
            const o = oido[p]; if (!o) throw new Falla('Primero escucha el pin: escucha(' + p + ', 1s).', l);
            return f.hw === 'cambios' ? cant(o.k) : cant(o[f.hw === 'minimo' ? 'lo' : 'hi'], UNI.V);
          }
          if (f.hw === 'escucha') {
            junta(A[1], cant(0, UNI.s), l, 'medir durante'); if (!(A[1].n > 0 && A[1].n <= 60)) throw new Falla('Mide entre 0 y 60 segundos.', l); pasos = 0;
            oido[p] = yield { t: 'escucha', p, ms: A[1].n * 1000 }; return null;
          }
          if (f.hw === 'entrada') return yield { t: 'entrada', p, x: '¿El pin ' + p + ' está en alto?' };
          let v = f.hw === 'prende' ? 1 : 0;
          if (f.hw === 'pulso') { num(A[1], l); if (!sinU(A[1].d) || A[1].n < 0 || A[1].n > 1) throw new Falla('«pulso» va de 0% a 100%.', l); if (!PWM.includes(+p)) throw new Falla('«pulso» solo funciona en los pines ' + PWM.join(', ') + '.', l); v = A[1].n; }
          yield { t: 'pin', p, v }; return null;
        }
        if (f && f.nat) { faltan(f.na); return FN[f.nat][1](...A, e.l); }
        if (!f || !f.b) throw new Falla('Esto no es una función: ' + tipo(f) + '.', e.l);
        faltan(f.A.length);
        if (++hondo > 150) throw new Falla('«' + n + '» se llama a sí misma demasiadas veces.', e.l);
        const N = { v: new Map(f.A.map((x, i) => [x, A[i]])), p: f.E }, r = yield* bl(f.b, N); hondo--;
        return r && r[0] === REG ? r[1] : null;
      }
    }
  }
  function* bl(S, E) { for (const s of S) { const r = yield* ej(s, E); if (r) return r; } }
  const nuevo = E => ({ v: new Map(), p: E });
  function* ej(s, E) {
    cuenta(s.l);
    switch (s.k) {
      case 'sea': E.v.set(s.n, yield* ev(s.e, E)); return;
      case 'asi': {
        if (s.o.k === 'var') { const D = busca(s.o.n, E, s.l); if (D === base) throw new Falla('«' + s.o.n + '» es del lenguaje. Si quieres usar ese nombre, escribe «sea ' + s.o.n + ' = …».', s.l); D.v.set(s.o.n, yield* ev(s.e, E)); }
        else { const L = yield* ev(s.o.e, E), i = lugar(L, yield* ev(s.o.i, E), s.l); L[i] = yield* ev(s.e, E); }
        return;
      }
      case 'exp': yield* ev(s.e, E); return;
      case 'esc': { const r = []; for (const x of s.a) r.push(texto(yield* ev(x, E))); yield { t: s.aviso ? 'alerta' : 'escribe', x: r.join(' ') }; return; }
      case 'fun': E.v.set(s.n, { nom: s.n, A: s.A, b: s.b, E }); return;
      case 'reg': return [REG, s.e ? yield* ev(s.e, E) : null];
      case 'sal': return [SAL];
      case 'si': if (boo(yield* ev(s.c, E), s.l)) return yield* bl(s.b, nuevo(E)); if (s.s) return yield* bl(s.s, nuevo(E)); return;
      case 'mie': while (boo(yield* ev(s.c, E), s.l)) { const r = yield* bl(s.b, nuevo(E)); if (r) { if (r[0] === SAL) return; return r; } } return;
      case 'sie': for (;;) { cuenta(s.l); const r = yield* bl(s.b, nuevo(E)); if (r) { if (r[0] === SAL) return; return r; } }
      case 'rep': { const c = num(yield* ev(s.c, E), s.l); for (let i = 0; i < c.n; i++) { cuenta(s.l); const r = yield* bl(s.b, nuevo(E)); if (r) { if (r[0] === SAL) return; return r; } } return; }
      case 'para': {
        const a = yield* ev(s.a, E), z = yield* ev(s.z, E); junta(a, z, s.l, 'contar');
        const p = s.s ? yield* ev(s.s, E) : cant(a.n <= z.n ? 1 : -1, a.d); junta(a, p, s.l, 'contar');
        if (p.n === 0) throw new Falla('El paso no puede ser cero.', s.l);
        const v = Math.floor((z.n - a.n) / p.n + 1e-9);
        for (let i = 0; i <= v; i++) { cuenta(s.l); const N = nuevo(E); N.v.set(s.n, cant(a.n + i * p.n, a.d)); const r = yield* bl(s.b, N); if (r) { if (r[0] === SAL) return; return r; } } return;
      }
      case 'cada': { const L = yield* ev(s.e, E); if (!Array.isArray(L)) throw new Falla('«para cada» recorre una lista.', s.l); for (const x of L.slice()) { const N = nuevo(E); N.v.set(s.n, x); const r = yield* bl(s.b, N); if (r) { if (r[0] === SAL) return; return r; } } return; }
    }
  }
  yield* bl(arbol, nuevo(base));
}
const api = { leer, armar, correr, texto, leeDato, Falla, CLAVE, UNI, nomU, igD, sinU, PINES, PWM, volts: n => cant(n, UNI.V), FUNCIONES: [...Object.keys(FN), ...Object.keys(HW), 'pregunta', 'confirma'] };
raiz.Cautin = api;
})(globalThis);
/* Cautín a Arduino Uno: convierte el árbol del programa en un sketch de C++.
   Revisa los tipos y las unidades antes de generar, así los errores salen aquí y no en la tarjeta. */
(function (raiz) {
'use strict';
const { UNI, nomU, igD, sinU, PINES, PWM, Falla } = raiz.Cautin;
const N = d => ({ t: 'n', d }), CERO = [0, 0, 0], B = { t: 'b' }, T = { t: 't' }, NADA = { t: '-' };
const TC = { n: 'float', b: 'bool', t: 'String', p: 'int', '-': 'void' }, INI = { n: '0', b: 'false', t: '""', p: '0' };
const dice = y => y.t === 'l' ? 'lista de ' + y.n : y.t === 'n' ? (sinU(y.d) ? 'número sin unidad' : 'valor en ' + nomU(y.d)) : { b: 'verdadero/falso', t: 'texto', p: 'pin', '-': 'nada' }[y.t];
const igT = (a, b) => a.t === b.t && (a.t !== 'n' || igD(a.d, b.d)) && (a.t !== 'l' || a.n === b.n && igT(a.e, b.e));
// declara una variable: las listas pasan a arreglos de tamaño fijo
const decl = (y, c) => { let q = ''; while (y.t === 'l') { q += '[' + y.n + ']'; y = y.e; } return TC[y.t] + ' ' + c + q; };
const flo = n => { const s = String(Number(n.toPrecision(9))); return /[.e]/.test(s) ? s : s + '.0'; };
const cad = s => '"' + s.replace(/[\\"]/g, '\\$&').replace(/\n/g, '\\n').replace(/\?/g, '\\?') + '"';
const uC = d => cad(nomU(d).replace('Ω', 'ohm').replace(/·/g, '.'));

const AYUDA = {
  cifra: `// Escribe un número con su prefijo: 0.0213 A -> 21.3 mA
String cifra(float v, const char *u) {
  if (!u[0]) { String s = String(v, 4); while (s.endsWith("0")) s.remove(s.length() - 1); if (s.endsWith(".")) s.remove(s.length() - 1); return s; }
  const char *p[] = {"G", "M", "k", "", "m", "u", "n", "p"};
  float f = 1e9; int i = 0;
  while (i < 7 && fabs(v) < f * 0.99999) { f /= 1000; i++; }
  if (v == 0) { i = 3; f = 1; }
  return String(v / f, 3) + " " + p[i] + u;
}`,
  siNo: `String siNo(bool v) { return v ? "verdadero" : "falso"; }`,
  igual: `bool igual(float a, float b) { return fabs(a - b) <= 1e-5 * max(fabs(a), fabs(b)); }`,
  dentro: `bool dentro(float v, float a, float b) { return v >= a - 1e-5 * fabs(a) && v <= b + 1e-5 * fabs(b); }`,
  tolera: `bool tolera(float v, float x, float t) { return fabs(v - x) <= fabs(t) + 1e-5 * fabs(x); }`,
  modulo: `float modulo(float a, float b) { return a - b * floor(a / b); }`,
  paralelo: `float paralelo(float a, float b) { return a * b / (a + b); }`,
  redondea: `float redondea(float v, float n) { float f = pow(10, n); return floor(v * f + 0.5) / f; }`,
  azar: `float azar(float a, float b) { return a + random(10001) / 10000.0 * (b - a); }`,
  lee: `// Voltaje en un pin analógico. Máximo 5 V en el pin.
float lee(int p) { return analogRead(p) * 5.0 / 1023.0; }`,
  lugar: `// Las listas se cuentan desde 1
int lugar(float i, int n) {
  if (i == floor(i) && i >= 1 && i <= n) return (int)i - 1;
  Serial.println("Ese lugar no existe en la lista. Detenido."); while (true) {}
}`,
  escucha: `// Vigila un pin durante s segundos y guarda mínimo, máximo y cambios
int bajo_[6], alto_[6]; long saltos_[6];
void escucha(int p, float s) {
  int lo = 1023, hi = 0, v = analogRead(p); long k = 0; bool alto = v > 307;
  unsigned long t = millis(), ms = (unsigned long)(s * 1000);
  do {
    v = analogRead(p); if (v < lo) lo = v; if (v > hi) hi = v;
    if (alto ? v < 205 : v > 409) { alto = !alto; k++; }
  } while (millis() - t < ms);
  bajo_[p - A0] = lo; alto_[p - A0] = hi; saltos_[p - A0] = k;
}`,
  entrada: `bool entrada(int p) { pinMode(p, INPUT_PULLUP); return digitalRead(p) == HIGH; }`,
  prende: `void prende(int p) { pinMode(p, OUTPUT); digitalWrite(p, HIGH); }`,
  apaga: `void apaga(int p) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }`,
  pulso: `void pulso(int p, float v) { pinMode(p, OUTPUT); analogWrite(p, (int)(constrain(v, 0, 1) * 255 + 0.5)); }`,
  espera: `void espera(float s) { delay((unsigned long)(s * 1000 + 0.5)); }`,
  linea: `// Lee lo que se escribe en el monitor serie
String linea() { while (!Serial.available()) {} String s = Serial.readStringUntil('\\n'); s.trim(); return s; }`,
  pregunta: `float pregunta(String t) { Serial.print(t + " "); String s = linea(); s.replace(",", "."); float v = s.toFloat(); Serial.println(v, 4); return v; }`,
  confirma: `bool confirma(String t) { Serial.print(t + " (s/n) "); String s = linea(); Serial.println(s); return s.startsWith("s") || s.startsWith("S"); }`,
};
const USA = { pregunta: ['linea'], confirma: ['linea'] };
const RESERVA = new Set(('int float double char bool byte long short void if else for while do switch case break continue return class new delete this true false const static struct union enum public private protected template typename using namespace try catch throw auto register signed unsigned volatile inline operator default goto sizeof extern friend virtual and or not xor min max abs round random map delay millis setup loop String Serial HIGH LOW INPUT OUTPUT PI DEC HEX BIN OCT word sq bit pow sqrt sin cos tan log exp floor ceil time boolean tone F').split(' ').concat(Object.keys(AYUDA), ['minimo', 'maximo', 'cambios']));

function arduino(arbol) {
  const ayuda = new Set(), usados = new Set(), glob = [], funs = [], hechas = new Map(), enCurso = new Set();
  const pide = k => { (USA[k] || []).forEach(pide); ayuda.add(k); return k; };
  const falla = (m, l) => { throw new Falla(m, l); };
  const nom = n => { let b = n.normalize('NFD').replace(/[^\w]/g, '') || 'dato'; if (RESERVA.has(b) || /^(A\d+|B[01]+|_|\d)/.test(b)) b = 'v_' + b; let c = b, i = 2; while (usados.has(c)) c = b + '_' + i++; usados.add(c); return c; };
  const base = { v: new Map(), p: null };
  for (const k in UNI) base.v.set(k, { y: N(UNI[k]), c: '1.0' });
  for (const k of PINES) base.v.set(k, { y: { t: 'p' }, c: k });
  const busca = (n, E, l) => { for (let e = E; e; e = e.p) if (e.v.has(n)) return e.v.get(n); return falla('No conozco «' + n + '».', l); };
  const num = (x, l) => x.y.t === 'n' ? x : falla('Aquí va un número y llegó: ' + dice(x.y) + '.', l);
  const mismas = (a, b, l) => { num(a, l); num(b, l); if (!igD(a.y.d, b.y.d)) falla('No se puede combinar ' + dice(a.y) + ' con ' + dice(b.y) + '.', l); };
  const boo = (x, l) => x.y.t === 'b' ? x.c : falla('Aquí va algo verdadero o falso y llegó: ' + dice(x.y) + '.', l);
  const elem = (x, i) => x.lit ? x.lit[i] : { y: x.y.e, c: x.c + '[' + i + ']' };
  const llena = (c, x, t) => Array.from({ length: x.y.n }, (_, i) => { const q = elem(x, i); return q.y.t === 'l' ? llena(c + '[' + i + ']', q, t) : `${t}${c}[${i}] = ${q.c};\n`; }).join('');
  const literal = (x, l) => { if (x.y.t === 'l' && !x.lit) falla('En Arduino no se copia una lista completa. Usa sus lugares, como m[1].', l); return x; };
  const txt = (x, l) => x.y.t === 'l' ? '(String("[") + ' + Array.from({ length: x.y.n }, (_, i) => { const q = elem(x, i); return txt(q, l); }).join(' + ", " + ') + ' + "]")' : x.y.t === 't' ? x.c : x.y.t === 'b' ? pide('siNo') + '(' + x.c + ')' : x.y.t === 'n' ? pide('cifra') + '(' + x.c + ', ' + uC(x.y.d) + ')' : falla('Esto no se puede escribir: ' + dice(x.y) + '.', l);
  const fijo = e => e.k === 'val' && e.v && e.v.d && sinU(e.v.d) ? e.v.n : e.k === 'neg' ? (x => x === null ? null : -x)(fijo(e.e)) : null;
  const pin = (x, e, l) => { if (x.y.t === 'p') return x.c; if (x.y.t !== 'n' || !sinU(x.y.d)) falla('Aquí va un pin, de 0 a 13 o de A0 a A5.', l); const f = fijo(e); if (f !== null && !(Number.isInteger(f) && f >= 0 && f <= 13)) falla('El pin va de 0 a 13 o de A0 a A5.', l); return f !== null ? String(f) : '(int)' + x.c; };

  function ev(e, E) {
    const l = e.l;
    switch (e.k) {
      case 'val': if (e.v === null) falla('«nada» todavía no pasa a Arduino.', l); return typeof e.v === 'boolean' ? { y: B, c: String(e.v) } : typeof e.v === 'string' ? { y: T, c: 'String(' + cad(e.v) + ')' } : { y: N(e.v.d), c: flo(e.v.n) };
      case 'var': { const v = busca(e.n, E, l); if (v.fun) falla('Una función no se puede guardar ni pasar en Arduino.', l); return { y: v.y, c: v.c }; }
      case 'lis': {
        const L = e.A.map(q => literal(ev(q, E), l)); if (!L.length) falla('En Arduino la lista necesita sus valores desde el principio.', l); if (L.length > 60) falla('En Arduino la lista llega a 60 lugares.', l);
        L.forEach(q => { if (q.y.t === '-' || q.y.t === 'p') falla('Una lista no puede guardar: ' + dice(q.y) + '.', l); if (!igT(q.y, L[0].y)) falla('En Arduino la lista lleva valores del mismo tipo. Hay ' + dice(L[0].y) + ' y ' + dice(q.y) + '.', l); });
        return { y: { t: 'l', e: L[0].y, n: L.length }, lit: L };
      }
      case 'ind': {
        const L = ev(e.e, E), i = num(ev(e.i, E), l), f = fijo(e.i); if (L.y.t !== 'l') falla('Solo las listas usan corchetes.', l); if (L.lit) falla('Guarda primero la lista con «sea».', l);
        if (!sinU(i.y.d)) falla('El lugar de una lista no lleva unidad.', l); if (f !== null && !(Number.isInteger(f) && f >= 1 && f <= L.y.n)) falla('La lista tiene ' + L.y.n + ' y pediste el lugar ' + f + '. Se cuenta desde 1.', l);
        return { y: L.y.e, c: `${L.c}[${f !== null ? f - 1 : `${pide('lugar')}(${i.c}, ${L.y.n})`}]` };
      }
      case 'no': return { y: B, c: '!(' + boo(ev(e.e, E), l) + ')' };
      case 'neg': { const x = num(ev(e.e, E), l); return { y: x.y, c: '(-' + x.c + ')' }; }
      case 'den': {
        const a = ev(e.a, E), x = ev(e.x, E); mismas(a, x, l);
        if (e.z) { const z = ev(e.z, E); mismas(a, z, l); return { y: B, c: `${pide('dentro')}(${a.c}, ${x.c}, ${z.c})` }; }
        const t = num(ev(e.t, E), l), rel = sinU(t.y.d) && !sinU(x.y.d); if (!rel) mismas(x, t, l);
        return { y: B, c: `${pide('tolera')}(${a.c}, ${x.c}, ${rel ? x.c + ' * ' + t.c : t.c})` };
      }
      case 'bin': {
        const o = e.o, a = ev(e.a, E), b = ev(e.b, E);
        if (o === 'y' || o === 'o') return { y: B, c: `(${boo(a, l)} ${o === 'y' ? '&&' : '||'} ${boo(b, l)})` };
        if (o === '==' || o === '!=') {
          if (a.y.t !== b.y.t) falla('No se puede comparar ' + dice(a.y) + ' con ' + dice(b.y) + '.', l);
          if (a.y.t === 'n') mismas(a, b, l);
          const c = a.y.t === 'n' ? `${pide('igual')}(${a.c}, ${b.c})` : `(${a.c} == ${b.c})`; return { y: B, c: o === '==' ? c : '!' + c };
        }
        if (o === '+' && (a.y.t === 't' || b.y.t === 't')) return { y: T, c: `(${txt(a, l)} + ${txt(b, l)})` };
        num(a, l); num(b, l);
        if (o === '*') return { y: N(a.y.d.map((x, i) => x + b.y.d[i])), c: `(${a.c} * ${b.c})` };
        if (o === '/') return { y: N(a.y.d.map((x, i) => x - b.y.d[i])), c: `(${a.c} / ${b.c})` };
        if (o === '^') { const f = fijo(e.b); if (!sinU(b.y.d)) falla('El exponente no lleva unidad.', l); if (!sinU(a.y.d) && (f === null || !Number.isInteger(f))) falla('Con unidades, escribe el exponente con un número entero.', l); return { y: N(a.y.d.map(x => x * (f || 0))), c: `pow(${a.c}, ${b.c})` }; }
        mismas(a, b, l);
        if (o === '+' || o === '-') return { y: a.y, c: `(${a.c} ${o} ${b.c})` };
        if (o === 'mod') return { y: a.y, c: `${pide('modulo')}(${a.c}, ${b.c})` };
        return { y: B, c: `(${a.c} ${o} ${b.c})` };
      }
      case 'lla': return llama(e, E);
    }
  }
  const NAT = {
    raiz: [1, (A, l) => { num(A[0], l); if (A[0].y.d.some(x => x % 2)) falla('No se puede sacar raíz de un ' + dice(A[0].y) + '.', l); return { y: N(A[0].y.d.map(x => x / 2)), c: `sqrt(${A[0].c})` }; }],
    abs: [1, (A, l) => ({ y: num(A[0], l).y, c: `fabs(${A[0].c})` })],
    redondea: [2, (A, l) => { num(A[0], l); num(A[1], l); return { y: A[0].y, c: `${pide('redondea')}(${A[0].c}, ${A[1].c})` }; }],
    min: [2, (A, l) => (mismas(A[0], A[1], l), { y: A[0].y, c: `fmin(${A[0].c}, ${A[1].c})` })],
    max: [2, (A, l) => (mismas(A[0], A[1], l), { y: A[0].y, c: `fmax(${A[0].c}, ${A[1].c})` })],
    azar: [2, (A, l) => (mismas(A[0], A[1], l), { y: A[0].y, c: `${pide('azar')}(${A[0].c}, ${A[1].c})` })],
    paralelo: [2, (A, l) => (mismas(A[0], A[1], l), { y: A[0].y, c: `${pide('paralelo')}(${A[0].c}, ${A[1].c})` })],
    numero: [1, (A, l) => ({ y: N(CERO), c: num(A[0], l).c })],
    largo: [1, (A, l) => A[0].y.t === 'l' ? { y: N(CERO), c: flo(A[0].y.n) } : A[0].y.t === 't' ? { y: N(CERO), c: `(float)${A[0].c}.length()` } : falla('«largo» es para textos y listas.', l)],
    agrega: [2, (A, l) => falla('En Arduino las listas no crecen. Escribe todos los lugares desde el principio.', l)],
    lee: [1, (A, l) => A[0].y.t === 'p' ? { y: N(UNI.V), c: `${pide('lee')}(${A[0].c})` } : falla('«lee» usa un pin de A0 a A5.', l)],
    escucha: [2, (A, l) => { if (A[0].y.t !== 'p') falla('«escucha» usa un pin de A0 a A5.', l); mismas(A[1], { y: N(UNI.s) }, l); return { y: NADA, c: `${pide('escucha')}(${A[0].c}, ${A[1].c})` }; }],
    ...Object.fromEntries([['minimo', 'bajo_'], ['maximo', 'alto_'], ['cambios', 'saltos_']].map(([k, m]) => [k, [1, (A, l) => { if (A[0].y.t !== 'p') falla('«' + k + '» usa un pin de A0 a A5.', l); if (!ayuda.has('escucha')) falla('Primero escucha el pin: escucha(A0, 1s).', l); const c = `${m}[${A[0].c} - A0]`; return k === 'cambios' ? { y: N(CERO), c: '(float)' + c } : { y: N(UNI.V), c: `(${c} * 5.0 / 1023.0)` }; }]])),
    entrada: [1, (A, l, e) => ({ y: B, c: `${pide('entrada')}(${pin(A[0], e.A[0], l)})` })],
    prende: [1, (A, l, e) => ({ y: NADA, c: `${pide('prende')}(${pin(A[0], e.A[0], l)})` })],
    apaga: [1, (A, l, e) => ({ y: NADA, c: `${pide('apaga')}(${pin(A[0], e.A[0], l)})` })],
    pulso: [2, (A, l, e) => { num(A[1], l); if (!sinU(A[1].y.d)) falla('«pulso» va de 0% a 100%.', l); const f = fijo(e.A[0]); if (A[0].y.t === 'p' || f !== null && !PWM.includes(f)) falla('«pulso» solo funciona en los pines ' + PWM.join(', ') + '.', l); return { y: NADA, c: `${pide('pulso')}(${pin(A[0], e.A[0], l)}, ${A[1].c})` }; }],
    espera: [1, (A, l) => (mismas(A[0], { y: N(UNI.s) }, l), { y: NADA, c: `${pide('espera')}(${A[0].c})` })],
    tiempo: [0, () => ({ y: N(UNI.s), c: '(millis() / 1000.0)' })],
    confirma: [1, (A, l) => ({ y: B, c: `${pide('confirma')}(${txt(A[0], l)})` })],
    pregunta: [0, (A, l) => { if (A.length < 1 || A.length > 2) falla('«pregunta» lleva el texto y la unidad.', l); return { y: A[1] ? num(A[1], l).y : N(CERO), c: `${pide('pregunta')}(${A[1] ? txt(A[0], l) + ` + ${cad(' [' + nomU(A[1].y.d).replace('Ω', 'ohm') + ']')}` : txt(A[0], l)})` }; }],
  };
  function llama(e, E) {
    const l = e.l; if (e.f.k !== 'var') falla('Esta llamada no pasa a Arduino.', l);
    const n = e.f.n; let v = null; for (let s = E; s && !v; s = s.p) v = s.v.get(n) || null;
    const A = e.A.map(x => ev(x, E));
    if (!v) { const f = Object.hasOwn(NAT, n) && NAT[n]; if (!f) falla('No conozco «' + n + '».', l); if (n !== 'pregunta' && A.length !== f[0]) falla('«' + n + '» lleva ' + f[0] + (f[0] === 1 ? ' dato.' : ' datos.'), l); return f[1](A, l, e); }
    if (!v.fun) falla('«' + n + '» no es una función.', l);
    const F = v.fun; if (A.length !== F.A.length) falla('«' + n + '» lleva ' + F.A.length + ' y le diste ' + A.length + '.', l);
    A.forEach(a => a.y.t === 'l' && falla('En Arduino no se puede dar una lista a una función. Úsala directo por su nombre.', l));
    A.forEach(a => a.y.t === '-' && falla('Un dato de «' + n + '» no tiene valor.', l));
    const firma = v.id + '|' + A.map(a => a.y.t + (a.y.d || '')).join('|');  // una versión por cada juego de unidades
    if (enCurso.has(firma)) falla('Una función que se llama a sí misma no pasa a Arduino.', l);
    if (!hechas.has(firma)) {
      enCurso.add(firma); const c = nom(n), X = { v: new Map(), p: v.E, ret: { y: null } }, ps = F.A.map((p, i) => { const q = nom(p); X.v.set(p, { y: A[i].y, c: q }); return TC[A[i].y.t] + ' ' + q; });
      const cu = bloque(F.b, X, 1), y = X.ret.y || NADA; enCurso.delete(firma);
      funs.push(`${TC[y.t]} ${c}(${ps.join(', ')}) {\n${cu}${y.t === '-' ? '' : '  return ' + INI[y.t] + ';\n'}}`); hechas.set(firma, { c, y });
    }
    const h = hechas.get(firma); return { y: h.y, c: `${h.c}(${A.map(a => a.c).join(', ')})` };
  }
  const cambia = (c, x, t) => { const q = nom('nueva'); return `${t}{\n${t}  ${decl(x.y, q)};\n${llena(q, x, t + '  ')}${llena(c, { y: x.y, c: q }, t + '  ')}${t}}\n`; };
  const deFun = E => { for (let e = E; e; e = e.p) if (e.ret) return e.ret; };
  function bloque(S, E, h) { return S.map(s => orden(s, E, h)).join(''); }
  const hijo = E => ({ v: new Map(), p: E });
  function orden(s, E, h) {
    const t = '  '.repeat(h), l = s.l, cu = (b, X) => ` {\n${bloque(b, X || hijo(E), h + 1)}${t}}`;
    switch (s.k) {
      case 'sea': {
        const x = literal(ev(s.e, E), l), L = x.y.t === 'l'; if (x.y.t === '-') falla('Esto no entrega ningún valor.', l);
        const ya = E.v.get(s.n); if (ya && !ya.fun && igT(ya.y, x.y)) return L ? cambia(ya.c, x, t) : `${t}${ya.c} = ${x.c};\n`;
        const c = nom(s.n); E.v.set(s.n, { y: x.y, c });
        if (L) { if (E.global) glob.push(decl(x.y, c) + ';'); return (E.global ? '' : `${t}${decl(x.y, c)};\n`) + llena(c, x, t); }
        if (E.global) { glob.push(`${TC[x.y.t]} ${c} = ${INI[x.y.t]};`); return `${t}${c} = ${x.c};\n`; }
        return `${t}${TC[x.y.t]} ${c} = ${x.c};\n`;
      }
      case 'asi': {
        const x = literal(ev(s.e, E), l), ind = s.o.k === 'ind', v = ind ? ev(s.o, E) : busca(s.o.n, E, l); if (!ind && (v.fun || base.v.get(s.o.n) === v)) falla('«' + s.o.n + '» no se puede cambiar.', l);
        if (!igT(v.y, x.y)) falla((ind ? 'Ese lugar' : '«' + s.o.n + '»') + ' es ' + dice(v.y) + ' y le das ' + dice(x.y) + '. En Arduino no puede cambiar.', l);
        return x.lit ? cambia(v.c, x, t) : `${t}${v.c} = ${x.c};\n`;
      }
      case 'exp': return `${t}${ev(s.e, E).c};\n`;
      case 'esc': { const p = s.a.map(a => txt(ev(a, E), l)); if (s.aviso) p.unshift('String("AVISO:")'); return p.map((c, i) => `${t}Serial.print${i === p.length - 1 ? 'ln' : ''}(${c.replace(/^String\(("(?:[^"\\]|\\.)*")\)$/, '$1')});${i < p.length - 1 ? ' Serial.print(" ");' : ''}\n`).join(''); }
      case 'fun': E.v.set(s.n, { fun: s, E, id: s.n + ':' + l + ':' + E.v.size }); return '';
      case 'reg': {
        const R = deFun(E), x = s.e ? ev(s.e, E) : { y: NADA };
        if (!R.y) R.y = x.y; else if (!igT(R.y, x.y)) falla('Esta función regresa a veces ' + dice(R.y) + ' y a veces ' + dice(x.y) + '.', l);
        return s.e ? `${t}return ${x.c};\n` : `${t}return;\n`;
      }
      case 'sal': return t + 'break;\n';
      case 'si': { const c = boo(ev(s.c, E), l); let r = `${t}if (${c.replace(/^\((.*)\)$/, (m, q) => { let n = 0; for (const z of q) { if (z === '(') n++; if (z === ')' && --n < 0) return m; } return q; })})` + cu(s.b); if (s.s) r += ' else' + (s.s.length === 1 && s.s[0].k === 'si' ? ' ' + orden(s.s[0], hijo(E), h).trimStart().trimEnd() : cu(s.s)); return r + '\n'; }
      case 'mie': return `${t}while (${boo(ev(s.c, E), l)})${cu(s.b)}\n`;
      case 'sie': return `${t}while (true)${cu(s.b)}\n`;
      case 'rep': { const c = num(ev(s.c, E), l), i = nom('vuelta'), z = nom('veces'); return `${t}for (long ${i} = 0, ${z} = ceil(${c.c}); ${i} < ${z}; ${i}++)${cu(s.b)}\n`; }
      case 'para': {
        const a = ev(s.a, E), z = ev(s.z, E); mismas(a, z, l); const p = s.s ? ev(s.s, E) : null; if (p) mismas(a, p, l);
        const c = nom(s.n), d = nom('desde'), f = nom('hasta'), q = nom('paso'), i = nom('k'), X = hijo(E); X.v.set(s.n, { y: a.y, c });
        return `${t}float ${d} = ${a.c}, ${f} = ${z.c}, ${q} = ${p ? p.c : `${d} <= ${f} ? 1 : -1`};\n${t}for (long ${i} = 0, ${i}_n = floor((${f} - ${d}) / ${q} + 1e-4); ${i} <= ${i}_n; ${i}++) {\n${t}  float ${c} = ${d} + ${i} * ${q};\n${bloque(s.b, X, h + 1)}${t}}\n`;
      }
      case 'cada': {
        const L = ev(s.e, E); if (L.y.t !== 'l') falla('«para cada» recorre una lista.', l);
        const i = nom('k'), X = hijo(E), c = nom(s.n), y = L.y.e, hondo = y.t === 'l'; let pre = '', de = L.c;
        if (L.lit || !hondo) { de = nom('lista'); pre = `${t}${decl(L.y, de)};\n` + llena(de, L, t); }  // recorre una copia, como en Cautín
        X.v.set(s.n, { y, c });
        return `${pre}${t}for (int ${i} = 0; ${i} < ${L.y.n}; ${i}++) {\n${t}  ${hondo ? decl(y, '(&' + c + ')') : TC[y.t] + ' ' + c} = ${de}[${i}];\n${bloque(s.b, X, h + 1)}${t}}\n`;
      }
    }
  }
  const E = { v: new Map(), p: base, global: true }, u = arbol[arbol.length - 1];
  let ini = '', lazo = '';
  // El «siempre» del final pasa a loop(), salvo que tenga un «sal» propio
  const sale = S => S.some(s => s.k === 'sal' || s.k === 'si' && (sale(s.b) || s.s && sale(s.s)));
  const sep = u && u.k === 'sie' && !sale(u.b);
  ini = bloque(sep ? arbol.slice(0, -1) : arbol, E, 1);
  if (sep) lazo = bloque(u.b, hijo(E), 1);
  return ['// Hecho con Cautín para Arduino Uno. Monitor serie: 9600.',
    [...ayuda].map(k => AYUDA[k]).join('\n'), glob.join('\n'), funs.join('\n\n'),
    `void setup() {\n  Serial.begin(9600);\n${ayuda.has('azar') ? '  randomSeed(analogRead(A5));\n' : ''}${ini}}`,
    `void loop() {\n${lazo}}`].filter(Boolean).join('\n\n') + '\n';
}
raiz.Cautin.arduino = arduino;
})(globalThis);
/* Programas de muestra de Cautín. */
globalThis.EJEMPLOS = [
{ n: 'Revisar una main', d: 1, c: `# Revisa la main antes de conectar la pantalla
sea v3 = pregunta("¿Cuánto da 3V3 contra GND?", V)

si v3 dentro de 3.2V a 3.4V {
  escribe "3V3 bien:", v3
} sino si v3 > 3.6V {
  alerta "Apaga. 3V3 está alto:", v3
  escribe "Sospecha del regulador 1117."
} sino {
  alerta "3V3 fuera de rango:", v3
  escribe "Revisa el 1117 o busca un corto."
}

sea v5 = pregunta("¿Cuánto da 5V en DISP?", V)
si v5 dentro de 5V ± 5% {
  escribe "5V bien:", v5
} sino {
  alerta "5V fuera de rango:", v5
}

si confirma("Apagada: ¿pita 5V con alguna señal?") {
  alerta "Hay corto. No conectes la pantalla."
} sino {
  escribe "Sin corto entre 5V y las señales."
}
` },
{ n: 'Resistencia para un LED', c: `# Calcula la resistencia de un LED
sea fuente = 12V
sea led = 2.1V
sea corriente = 15mA

sea r = (fuente - led) / corriente
sea p = (fuente - led) * corriente

escribe "Resistencia:", r
escribe "Potencia:", p

# Busca el valor comercial que sigue
para cada c en [470ohm, 560ohm, 680ohm, 820ohm, 1kohm] {
  si c >= r {
    escribe "Usa", c, "y pasan", (fuente - led) / c
    sal
  }
}
` },
{ n: '¿Se cae la fuente?', c: `# Compara la fuente quieta y con el motor en marcha
funcion revisa(nombre, quieta, moviendo, minimo) {
  sea caida = quieta - moviendo
  escribe nombre, "baja", caida, "(", redondea(caida / quieta * 100, 1), "% )"
  si moviendo < minimo {
    alerta nombre, "queda debajo de", minimo
    regresa falso
  }
  regresa verdadero
}

sea a = revisa("28 V", 28V, 26.1V, 26V)
sea b = revisa("5 V", 5.02V, 4.98V, 4.75V)

si a y b {
  escribe "La fuente no explica la falla."
} sino {
  escribe "Revisa fuente, cables y capacitores."
}
` },
{ n: 'Divisor con señal de 5 V', c: `# Baja una señal de 5V para una entrada de 3.3V
funcion divisor(v, arriba, abajo) {
  regresa v * abajo / (arriba + abajo)
}

sea pares = [[1kohm, 2kohm], [4.7kohm, 10kohm], [10kohm, 10kohm]]
para cada p en pares {
  sea sale = divisor(5V, p[1], p[2])
  si sale dentro de 2.4V a 3.6V {
    escribe p[1], "y", p[2], "dan", sale, "- sirve"
  } sino {
    escribe p[1], "y", p[2], "dan", sale, "- no sirve"
  }
}
` },
{ n: 'Cautín detecta el error', c: `# El lenguaje no deja mezclar unidades
sea v = 5V
sea i = 20mA

escribe "Dividir sí se puede:", v / i
escribe "Multiplicar también:", v * i
escribe "Sumar no:"
escribe v + i
` },
{ n: 'Arduino: vigila los 5 V', c: `# Avisa con un LED si los 5V se salen de rango.
# Une GND con GND. En A0 nunca pases de 5V.
# El divisor de 10k y 10k entrega la mitad.
sea led = 13

siempre {
  sea v = lee(A0) * 2
  si v dentro de 4.75V a 5.25V {
    apaga(led)
    escribe "Bien:", v
  } sino {
    prende(led)
    alerta "Fuera de rango:", v
  }
  espera(500ms)
}
` },
{ n: 'Arduino: ¿Habla esta señal?', c: `# Escucha una señal entre main y pantalla. Solo escucha, no manda nada.
# GND con GND. La señal al pin A0 con 1k en serie. Nunca más de 5V.
# Un pulso muy corto se puede escapar: repite la prueba.
siempre {
  escucha(A0, 2s)
  sea bajo = minimo(A0)
  sea alto = maximo(A0)
  sea n = cambios(A0)
  escribe "De", bajo, "a", alto, "- cambios:", n
  si n > 0 {
    escribe "Se mueve: esta línea lleva datos."
  } sino si bajo > 2V {
    escribe "Quieta en alto: en reposo, o es la que escucha."
  } sino si alto < 1V {
    escribe "Quieta en bajo: sin señal o en corto."
  } sino {
    escribe "Quieta a medio voltaje: revisa cable y GND."
  }
}
` },
{ n: 'Arduino: encoder A y B', c: `# A del encoder a A0 y B a A1. Une GND con GND.
# Gira el eje despacio, a mano. Deben salir las cuatro combinaciones.
sea vistas = [falso, falso, falso, falso]
sea cuenta = 0

siempre {
  sea a = lee(A0) > 2.5V
  sea b = lee(A1) > 2.5V
  sea k = 1
  si a { k = k + 2 }
  si b { k = k + 1 }
  si no vistas[k] {
    vistas[k] = verdadero
    cuenta = cuenta + 1
    escribe "A alta:", a, "- B alta:", b
    si cuenta == 4 {
      escribe "Salieron las cuatro: el encoder trabaja."
    }
  }
  espera(1ms)
}
` },
{ n: 'Arduino: guarda el mínimo', c: `# Mide cuánto se cae la fuente de 28V al mover un motor.
# Divisor: 82k arriba y 10k abajo, al pin A0.
funcion fuente() {
  regresa lee(A0) * (82kohm + 10kohm) / 10kohm
}

sea menor = fuente()
siempre {
  sea v = fuente()
  si v < menor {
    menor = v
    escribe "Nuevo mínimo:", menor
  }
  espera(5ms)
}
` },
{ n: 'Arduino: prueba un ventilador', c: `# El pin 9 manda la compuerta de un MOSFET, no el ventilador directo.
para cada n en [25%, 50%, 75%, 100%] {
  escribe "Potencia:", n * 100, "%"
  pulso(9, n)
  espera(2s)
}
apaga(9)
escribe "Listo"
` },
{ n: 'Señales del display en 5 V', d: 1, c: `# Main sola: las dos señales de DISP marcan 5V. ¿De dónde salen?
# Negro del multímetro en GND de la main.
sea r3 = pregunta("Encendida: ¿cuánto da 3V3 contra GND?", V)

si r3 > 3.6V {
  alerta "Apaga. 3V3 está alto:", r3
  escribe "Revisa el regulador de 3.3V y si 3V3 pita con 5V."
} sino si r3 < 3.2V {
  alerta "3V3 está bajo:", r3
  escribe "Mide la entrada del regulador y busca qué se calienta."
} sino {
  escribe "3V3 bien:", r3
  sea r = pregunta("Apagada: ohms entre 5V y la señal más baja", ohm)
  si r < 10ohm {
    alerta "Corto entre 5V y la señal:", r
  } sino {
    escribe "Sin corto:", r
    sea v = pregunta("Encendida, con 1k de la señal a GND: ¿cuánto queda?", V)
    si v < 1V {
      escribe "Es una señal débil: la sube una resistencia, no un corto."
      escribe "Prueba el display con 470 ohms en serie en cada señal."
    } sino si v > 4V {
      alerta "Algo empuja 5V con fuerza a la señal:", v
      escribe "No conectes el display. Revisa esa línea en la main."
    } sino {
      escribe "Queda en", v, "- anótalo y repite en la otra señal."
    }
  }
}
` },
{ n: 'Main y pantalla no se comunican', d: 1, c: `# Los cambios de hilos, siempre apagado. Usa 470 ohms en serie en cada señal.
si no confirma("¿3V3 de la main da de 3.2 a 3.4 V?") {
  alerta "Arregla primero 3V3. No conectes la pantalla."
} sino si confirma("Apagada: ¿pita 5V con alguna señal?") {
  alerta "Hay corto. No conectes la pantalla."
} sino si confirma("Señales en el primer orden: ¿mover Tilt en manual mueve la cabeza?") {
  escribe "Responde. Marca los hilos y deja ese orden."
} sino si confirma("Señales cruzadas: ¿ahora sí mueve?") {
  escribe "Responde cruzado. Marca los hilos y deja ese orden."
} sino si confirma("Main sola: ¿mueve los motores al encender?") {
  escribe "La main trabaja, pero no se entiende con esa pantalla."
  escribe "Pide al vendedor el diagrama del juego o el cambio."
} sino {
  alerta "La main no arranca sola."
  escribe "Revisa sus voltajes antes de culpar a la pantalla."
}
` },
{ n: 'Encoder de X o Y', d: 1, c: `# Encendido, sin mover el eje con motor. Mide cada señal contra GND.
sea v5 = pregunta("5V del encoder contra GND", V)

funcion cambia(nombre) {
  sea libre = pregunta(nombre + " con la ranura libre", V)
  sea tapada = pregunta(nombre + " con la ranura tapada", V)
  si abs(libre - tapada) > 2V {
    escribe nombre, "cambia bien"
    regresa verdadero
  }
  alerta nombre, "casi no cambia:", libre, "y", tapada
  regresa falso
}

si no (v5 dentro de 4.75V a 5.25V) {
  alerta "Arregla primero la alimentación:", v5
} sino {
  sea a = cambia("A")
  sea b = cambia("B")
  si a y b {
    si confirma("Gira muy lento: ¿hay un punto donde A y B son distintas?") {
      escribe "El encoder trabaja. Revisa polea, prisionero y orden de A y B."
    } sino {
      alerta "A y B van iguales: la main no sabe hacia dónde gira."
      escribe "Apagado, mide si A y B están unidas. Luego centra el disco."
    }
  } sino {
    escribe "Limpia la ranura y revisa esa señal hasta la main."
    escribe "Si en la main está bien el cable, cambia el encoder."
  }
}
` },
{ n: 'Sensor Hall de origen', d: 1, c: `# Encendido. Mide S contra GND y acerca el imán por sus dos caras.
sea v5 = pregunta("5V del sensor contra GND", V)
si no (v5 dentro de 4.75V a 5.25V) {
  alerta "Arregla primero la alimentación:", v5
} sino {
  sea lejos = pregunta("S sin imán", V)
  sea cerca = pregunta("S con el imán pegado", V)
  si abs(lejos - cerca) > 2V {
    escribe "El sensor cambia bien."
    si confirma("¿Cambia igual midiendo en el conector de la main?") {
      escribe "Sensor y cable bien. Revisa que el imán del eje pase cerca."
    } sino {
      alerta "El cable no lleva la señal hasta la main."
    }
  } sino si lejos < 1V {
    alerta "S se queda baja:", lejos
    escribe "Desconecta S de la main. Si sube, el corto está en la main."
  } sino {
    alerta "S se queda alta:", lejos
    escribe "Compara GND, S y 5V con los rótulos y prueba otro sensor."
  }
}
` },
{ n: 'Motor a pasos', d: 1, c: `# Apagado y con el motor desconectado de la main.
sea a = pregunta("Ohms de la primera bobina", ohm)
sea b = pregunta("Ohms de la segunda bobina", ohm)

si a < 0.3ohm o b < 0.3ohm {
  alerta "Bobina en corto. No conectes este motor."
} sino si a > 1kohm o b > 1kohm {
  alerta "Bobina abierta, o esos hilos no son pareja."
} sino si no (b dentro de a ± 10%) {
  alerta "Las bobinas no son iguales:", a, "y", b
  escribe "Mide otra vez con las puntas limpias. Si sigue, cambia el motor."
} sino si confirma("¿Algún hilo tiene continuidad con la carcasa?") {
  alerta "Bobina a carcasa. Cambia el motor."
} sino {
  escribe "Bobinas bien:", a, "y", b
  si confirma("Suelto de la banda: ¿el motor gira parejo?") {
    escribe "El motor está bien. Busca lo que atora la mecánica."
  } sino {
    escribe "Pruébalo en otra salida igual de la main."
    escribe "Si la falla se va con él, es motor o cable. Si no, es el driver."
  }
}
` },
{ n: 'Fuente mientras se mueve', d: 1, c: `# Pon el multímetro en MIN, mueve el eje y anota el menor valor.
funcion prueba(nombre, minimo) {
  sea v = pregunta("Mínimo de " + nombre, V)
  si v >= minimo {
    escribe nombre, "aguanta:", v
    regresa 0
  }
  alerta nombre, "se cae a", v, "y debe quedar en", minimo, "o más"
  regresa 1
}

sea malas = prueba("28V", 26V) + prueba("12V", 11.4V)
malas = malas + prueba("5V", 4.75V) + prueba("3V3", 3.2V)

si malas == 0 {
  escribe "La fuente aguanta. Busca la falla en motor, sensor o main."
} sino {
  escribe "Prueba otra vez con los motores desconectados."
  escribe "Si ya no se cae, algo consume de más. Si sigue, es la fuente."
}
` }
];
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
        const manda = e => { if (e) e.preventDefault(); const v = C.leeDato(i.value, p.u); if (v === null) { av.textContent = p.nu ? 'Escribe un número en ' + p.nu + ', como 3.3' : 'Escribe un número, como 3.3'; i.focus(); } else listo(v, C.texto(v)); };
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
