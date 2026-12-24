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
