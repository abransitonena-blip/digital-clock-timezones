/* Motor de Cautín: convierte el árbol en funciones de JavaScript ya enlazadas y las corre.
   Lo que solo calcula corre directo. Lo que espera algo (preguntas, pines) corre por pasos con yield:
     {t:'escribe'|'alerta', x} · {t:'pregunta', x, u, nu} · {t:'confirma', x} · {t:'lee'|'entrada', p} · {t:'pin', p, v} · {t:'espera', ms} · {t:'escucha', p, ms}
   Cada pieza compilada es {s: función directa o null, g: generador}. */
(function (raiz) {
'use strict';
const { Falla, Ficha, UNI, D0, nomU, igD, sinU, esC, cant, tipo, texto, cifra, leeDato } = raiz.Cautin;
const PINES = ['A0', 'A1', 'A2', 'A3', 'A4', 'A5'], PWM = [3, 5, 6, 9, 10, 11];
const HW = { lee: 1, entrada: 1, prende: 1, apaga: 1, pulso: 2, espera: 1, tiempo: 0, escucha: 2, minimo: 1, maximo: 1, cambios: 1 };
const PAUSA = new Set(['pregunta', 'confirma', ...Object.keys(HW)]);
const SAL = 1, SIG = 2, REG = 3, TOPE = 3e6, HONDO = 400, LARGO = 100000, LINEAS = 20000;

const num = (v, l, q) => { if (!esC(v)) throw new Falla((q || 'Aquí') + ' va un número y llegó: ' + tipo(v) + '.', l); return v; };
const boo = (v, l) => { if (typeof v !== 'boolean') throw new Falla('Aquí va algo verdadero o falso y llegó: ' + tipo(v) + '.', l); return v; };
const lis = (v, l, n) => { if (!Array.isArray(v)) throw new Falla('«' + n + '» necesita una lista y llegó: ' + tipo(v) + '.', l); return v; };
const txt = (v, l, n) => { if (typeof v !== 'string') throw new Falla('«' + n + '» necesita un texto y llegó: ' + tipo(v) + '.', l); return v; };
const junta = (a, b, l, q) => { num(a, l); num(b, l); if (!igD(a.d, b.d)) throw new Falla('No se puede ' + q + ' ' + texto(a) + ' con ' + texto(b) + ': ' + (sinU(a.d) || sinU(b.d) ? 'a uno le falta la unidad.' : 'son unidades distintas.'), l); };
const real = (n, d, l) => { if (!Number.isFinite(n)) throw new Falla('El resultado es demasiado grande o no existe.', l); return { n, d }; };
const cerca = (a, b) => a === b || Math.abs(a - b) <= 1e-9 * Math.max(Math.abs(a), Math.abs(b));
const corto = (s, l) => { if (s.length > 20000) throw new Falla('El texto creció demasiado.', l); return s; };
const cabe = (L, l) => { if (L.length > LARGO) throw new Falla('La lista pasó de 100 000 elementos.', l); return L; };
let gasto = 0;
function igual(a, b, l, h = 0) {
  if (!h) gasto = 0; if (++gasto > 1e6) throw new Falla('Son demasiados datos para compararlos.', l);
  if (esC(a) && esC(b)) { junta(a, b, l, 'comparar'); return cerca(a.n, b.n); }
  if (a === b || h > 50) return a === b;
  if (Array.isArray(a) && Array.isArray(b)) return a.length === b.length && a.every((x, i) => igual(x, b[i], l, h + 1));
  if (a instanceof Ficha && b instanceof Ficha) return a.m.size === b.m.size && [...a.m].every(([k, x]) => b.m.has(k) && igual(x, b.m.get(k), l, h + 1));
  return false;
}
const orden = (a, b, l) => { if (typeof a === 'string' && typeof b === 'string') return a.localeCompare(b, 'es', { numeric: true }); junta(a, b, l, 'comparar'); return a.n - b.n; };
const D = (a, b, s) => sinU(b) ? a : a.map((x, i) => x + s * b[i]);
const OP = {
  '+': (a, b, l) => { if (typeof a === 'string' || typeof b === 'string') return corto(texto(a) + texto(b), l); if (Array.isArray(a) && Array.isArray(b)) return cabe(a.concat(b), l); junta(a, b, l, 'sumar'); return real(a.n + b.n, a.d, l); },
  '-': (a, b, l) => { junta(a, b, l, 'restar'); return real(a.n - b.n, a.d, l); },
  '*': (a, b, l) => { num(a, l); num(b, l); return real(a.n * b.n, D(a.d, b.d, 1), l); },
  '/': (a, b, l) => { num(a, l); num(b, l); if (b.n === 0) throw new Falla('No se puede dividir entre cero.', l); return real(a.n / b.n, D(a.d, b.d, -1), l); },
  '^': (a, b, l) => { num(a, l); num(b, l); if (!sinU(b.d)) throw new Falla('El exponente no lleva unidad.', l); const d = sinU(a.d) ? a.d : a.d.map(x => x * b.n); if (!d.every(Number.isInteger)) throw new Falla('Con unidades, usa exponentes enteros o «raiz».', l); return real(a.n ** b.n, d, l); },
  mod: (a, b, l) => { junta(a, b, l, 'dividir'); if (b.n === 0) throw new Falla('No se puede dividir entre cero.', l); return cant(a.n - b.n * Math.floor(a.n / b.n), a.d); },
  '==': igual, '!=': (a, b, l) => !igual(a, b, l),
  '<': (a, b, l) => { junta(a, b, l, 'comparar'); return a.n < b.n && !cerca(a.n, b.n); }, '>': (a, b, l) => { junta(a, b, l, 'comparar'); return a.n > b.n && !cerca(a.n, b.n); },
  '<=': (a, b, l) => { junta(a, b, l, 'comparar'); return a.n <= b.n || cerca(a.n, b.n); }, '>=': (a, b, l) => { junta(a, b, l, 'comparar'); return a.n >= b.n || cerca(a.n, b.n); },
};
const extremo = (s, n) => (a, b, l) => {
  if (b !== undefined) { junta(a, b, l, 'comparar'); return (a.n - b.n) * s <= 0 ? a : b; }
  if (!lis(a, l, n).length) throw new Falla('La lista está vacía.', l); return a.reduce((x, y) => { junta(x, y, l, 'comparar'); return (x.n - y.n) * s <= 0 ? x : y; }, num(a[0], l));
};
const suma = (a, l, n) => { if (!lis(a, l, n).length) return cant(0); return a.reduce((x, y) => { junta(x, y, l, 'sumar'); return real(x.n + y.n, x.d, l); }, cant(0, num(a[0], l).d)); };
// Lo que «guarda» conserva entre una corrida y otra. La página pone C.memoria = {lee, pon} y C.hojas = texto => datos.
const aPlano = (v, l, h = 0) => { if (h > 20) throw new Falla('Ese dato es demasiado profundo para guardarlo.', l); return v === null || typeof v === 'string' || typeof v === 'boolean' ? v : esC(v) ? { n: v.n, d: v.d } : Array.isArray(v) ? v.map(x => aPlano(x, l, h + 1)) : v instanceof Ficha ? { m: [...v.m].map(([k, x]) => [k, aPlano(x, l, h + 1)]) } : (() => { throw new Falla('No se puede guardar: ' + tipo(v) + '.', l); })(); };
const dePlano = (v, h = 0) => h > 21 || v === undefined ? null : v === null || typeof v === 'string' || typeof v === 'boolean' ? v : Array.isArray(v) ? v.map(x => dePlano(x, h + 1)) : v && Number.isFinite(v.n) && Array.isArray(v.d) && v.d.length === 3 && v.d.every(Number.isInteger) ? cant(v.n, v.d) : v && Array.isArray(v.m) ? new Ficha(new Map(v.m.filter(x => Array.isArray(x) && typeof x[0] === 'string').map(([k, x]) => [k, dePlano(x, h + 1)]))) : null;
const enRAM = new Map(), memoria = () => raiz.Cautin.memoria || { lee: k => enRAM.get(k), pon: (k, v) => { enRAM.set(k, v); return true; } };
const entero = (v, l, n) => { num(v, l); if (!sinU(v.d) || !Number.isInteger(v.n)) throw new Falla('«' + n + '» necesita un número entero sin unidad.', l); return v.n; };
const usaF = (f, l, n) => { if (!f || !f.fn) throw new Falla('«' + n + '» necesita una función.', l); if (!f.s) throw new Falla('La función de «' + n + '» no puede hacer preguntas ni usar pines.', l); return f; };
/* nombre: [datos mínimos, datos máximos, función(…datos, línea, llama)] */
const FN = {
  raiz: [1, 1, (a, l) => { num(a, l); if (a.n < 0) throw new Falla('No hay raíz de un número negativo.', l); if (a.d.some(x => x % 2)) throw new Falla('No se puede sacar raíz de ' + texto(a) + '.', l); return cant(Math.sqrt(a.n), a.d.map(x => x / 2)); }],
  abs: [1, 1, (a, l) => cant(Math.abs(num(a, l).n), a.d)],
  redondea: [2, 2, (a, b, l) => { num(a, l); num(b, l); const f = 10 ** b.n; return real(Math.round(a.n * f) / f, a.d, l); }],
  piso: [1, 1, (a, l) => cant(Math.floor(num(a, l).n), a.d)], techo: [1, 1, (a, l) => cant(Math.ceil(num(a, l).n), a.d)],
  log: [1, 1, (a, l) => { num(a, l); if (!sinU(a.d)) throw new Falla('«log» no lleva unidad. Divide primero entre una referencia.', l); if (a.n <= 0) throw new Falla('«log» necesita un número mayor que cero.', l); return cant(Math.log10(a.n)); }],
  min: [1, 2, extremo(1, 'min')], max: [1, 2, extremo(-1, 'max')],
  suma: [1, 1, (a, l) => suma(a, l, 'suma')], promedio: [1, 1, (a, l) => { const t = suma(a, l, 'promedio'); if (!a.length) throw new Falla('La lista está vacía.', l); return cant(t.n / a.length, t.d); }],
  azar: [2, 2, (a, b, l) => (junta(a, b, l, 'usar'), cant(a.n + Math.random() * (b.n - a.n), a.d))],
  paralelo: [2, 2, (a, b, l) => { junta(a, b, l, 'poner en paralelo'); if (a.n + b.n === 0) throw new Falla('Las dos resistencias valen cero.', l); return cant(a.n * b.n / (a.n + b.n), a.d); }],
  numero: [1, 1, (a, l) => typeof a === 'string' ? leeDato(a) : cant(num(a, l).n)], texto: [1, 1, a => texto(a)], tipo: [1, 1, a => tipo(a)],
  largo: [1, 1, (a, l) => { if (a instanceof Ficha) return cant(a.m.size); if (typeof a !== 'string' && !Array.isArray(a)) throw new Falla('«largo» es para textos, listas y fichas.', l); return cant(typeof a === 'string' ? [...a].length : a.length); }],
  agrega: [2, 2, (a, b, l) => { lis(a, l, 'agrega').push(b); return cabe(a, l); }],
  quita: [2, 2, (a, b, l) => { if (a instanceof Ficha) { const k = txt(b, l, 'quita'), v = a.m.get(k); a.m.delete(k); return v === undefined ? null : v; } const i = entero(b, l, 'quita'); if (i < 1 || i > lis(a, l, 'quita').length) throw new Falla('La lista tiene ' + a.length + ' y pediste quitar el lugar ' + i + '.', l); return a.splice(i - 1, 1)[0]; }],
  copia: [1, 1, a => { const ya = new Map(), c = v => { if (ya.has(v)) return ya.get(v); if (Array.isArray(v)) { const r = []; ya.set(v, r); for (const x of v) r.push(c(x)); return r; } if (v instanceof Ficha) { const r = new Ficha(); ya.set(v, r); for (const [k, x] of v.m) r.m.set(k, c(x)); return r; } return v; }; return c(a); }],
  invierte: [1, 1, (a, l) => typeof a === 'string' ? [...a].reverse().join('') : [...lis(a, l, 'invierte')].reverse()],
  contiene: [2, 2, (a, b, l) => typeof a === 'string' ? a.includes(txt(b, l, 'contiene')) : a instanceof Ficha ? a.m.has(b) : lis(a, l, 'contiene').some(x => (!esC(x) || !esC(b) || igD(x.d, b.d)) && igual(x, b, l))],
  claves: [1, 1, (a, l) => { if (!(a instanceof Ficha)) throw new Falla('«claves» necesita una ficha y llegó: ' + tipo(a) + '.', l); return [...a.m.keys()]; }],
  mayus: [1, 1, (a, l) => txt(a, l, 'mayus').toLocaleUpperCase('es')], minus: [1, 1, (a, l) => txt(a, l, 'minus').toLocaleLowerCase('es')],
  parte: [2, 2, (a, b, l) => txt(a, l, 'parte').split(txt(b, l, 'parte')).map(x => x.trim())], une: [2, 2, (a, b, l) => corto(lis(a, l, 'une').map(x => texto(x)).join(txt(b, l, 'une')), l)],
  reemplaza: [3, 3, (a, b, c, l) => corto(txt(a, l, 'reemplaza').split(txt(b, l, 'reemplaza')).join(txt(c, l, 'reemplaza')), l)],
  guarda: [2, 2, (a, b, l) => { const t = JSON.stringify(aPlano(b, l)); if (t.length > 200000) throw new Falla('Ese dato es demasiado grande para guardarlo.', l); if (!memoria().pon(txt(a, l, 'guarda'), t)) throw new Falla('Aquí no se pudo guardar. Quizá el navegador no lo permite o está lleno.', l); return b; }],
  recuerda: [1, 1, (a, l) => { try { const t = memoria().lee(txt(a, l, 'recuerda')); return t ? dePlano(JSON.parse(t)) : null; } catch (e) { if (e instanceof Falla) throw e; return null; } }],
  hoja: [1, 1, (a, l) => { const h = raiz.Cautin.hojas; txt(a, l, 'hoja'); if (!h) throw new Falla('«hoja» solo funciona dentro de DATASHEET AP, donde está el catálogo.', l); const q = h(a); return q ? dePlano(q) : null; }],
  transforma: [2, 2, (a, f, l, ll) => { usaF(f, l, 'transforma'); return lis(a, l, 'transforma').slice().map(x => ll(f, [x], l)); }],
  filtra: [2, 2, (a, f, l, ll) => { usaF(f, l, 'filtra'); return lis(a, l, 'filtra').slice().filter(x => boo(ll(f, [x], l), l)); }],
  ordena: [1, 2, (a, f, l, ll) => { lis(a, l, 'ordena'); if (f === undefined) return [...a].sort((x, y) => orden(x, y, l)); usaF(f, l, 'ordena'); return a.map(x => [ll(f, [x], l), x]).sort((x, y) => orden(x[0], y[0], l)).map(x => x[1]); }],
};
const parecido = (n, L) => {
  const D = (a, b) => { let r = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { const s = [i]; for (let j = 1; j <= b.length; j++) s[j] = Math.min(r[j] + 1, s[j - 1] + 1, r[j - 1] + (a[i - 1] !== b[j - 1])); r = s; } return r[b.length]; };
  const m = [...new Set(L)].map(x => [D(n.toLowerCase(), x.toLowerCase()), x]).sort((a, b) => a[0] - b[0])[0];
  return m && m[0] <= (n.length > 4 ? 2 : 1) ? ' ¿Quisiste decir «' + m[1] + '»?' : '';
};
function pinDe(v, l, analogo, cual) {
  if (v && v.pin) return v.pin;
  if (analogo) throw new Falla('«' + cual + '» usa un pin de A0 a A5.', l);
  if (!esC(v) || !sinU(v.d) || !Number.isInteger(v.n) || v.n < 0 || v.n > 13) throw new Falla('Aquí va un pin, de 0 a 13 o de A0 a A5, y llegó: ' + texto(v) + '.', l);
  return String(v.n);
}
const BASE = new Map([...Object.keys(UNI).map(k => [k, cant(1, UNI[k])]), ['pi', cant(Math.PI)], ...PINES.map(k => [k, { pin: k }]), ...[...Object.keys(FN), ...PAUSA].map(k => [k, { fn: k, nat: k, s: !PAUSA.has(k) }])]);

/* ---- Qué puede pausar: se decide por nombre, y ante la duda se corre por pasos ---- */
const hijos = x => !x || typeof x !== 'object' ? [] : Array.isArray(x) ? x : Object.entries(x).filter(([k]) => !['v', 'd', 'l', 'k'].includes(k)).map(e => e[1]);
function analizaPausa(arbol) {
  const funs = new Map(), otros = new Set(); let algo = false;
  (function ve(x) {
    if (!x || typeof x !== 'object') return;
    if (x.k === 'fun') { funs.set(x.n, [...(funs.get(x.n) || []), x.b]); x.A.forEach(a => otros.add(a)); } if (x.k === 'lam') x.A.forEach(a => otros.add(a));
    if (['sea', 'para', 'cada'].includes(x.k)) otros.add(x.n); if (x.k === 'asi' && x.o.k === 'var') otros.add(x.o.n);
    if (x.k === 'var' && PAUSA.has(x.n)) algo = true; hijos(x).forEach(ve);
  })(arbol);
  const lentas = new Set();
  const llamaLenta = f => algo && (f.k !== 'var' || PAUSA.has(f.n) || lentas.has(f.n) || otros.has(f.n) || !funs.has(f.n) && !FN[f.n]);
  const pausa = x => !!x && typeof x === 'object' && (x.k === 'lla' && llamaLenta(x.f) || x.k !== 'fun' && x.k !== 'lam' && hijos(x).some(pausa));
  if (algo) for (let cambio = true; cambio;) { cambio = false; for (const [n, B] of funs) if (!lentas.has(n) && B.some(pausa)) { lentas.add(n); cambio = true; } }
  return { llamaLenta, pausa };
}

function compila(arbol) {
  const { llamaLenta, pausa } = analizaPausa(arbol), cola = [], avisos = [], t0 = Date.now(), oido = {}, tarde = [];
  let reloj = Date.now(), pasos = 0, hondo = 0, vuelta = null; // vuelta: lo que entrega «regresa»
  const cuenta = l => { if (++pasos > TOPE || !(pasos & 255) && Date.now() - reloj > 4000) { const e = new Falla('El programa dio demasiadas vueltas y lo detuve. Revisa el ciclo.', l); e.dura = true; throw e; } };
  const escribe = (t, x, l) => { if (cola.length >= LINEAS) { const e = new Falla('El programa escribió demasiadas líneas y lo detuve.', l); e.dura = true; throw e; } cola.push({ t, x }); };
  function* vacia() { while (cola.length) { yield* cola.splice(0); reloj = Date.now(); } }

  // ---- Alcances: cada bloque con nombres propios es un arreglo [padre, valor1, valor2…]
  const alcance = (p, f) => ({ p, f, m: new Map() });
  const mete = (A, n, l, q) => { let o = A.m.get(n); if (!o) A.m.set(n, o = { i: A.m.size + 1, n, l, q, u: 0, w: 0 }); else o.w++; return o; };
  function ubica(n, A) { // de adentro hacia afuera; fuera de la función propia un nombre puede no existir todavía
    const r = []; let h = 0, propio = true;
    for (let a = A; a; a = a.p) { const o = a.m.get(n); if (o) { r.push({ h, i: o.i, o }); if (propio) return r; } if (a.f) propio = false; h++; }
    return r;
  }
  const sube = (E, h) => { while (h--) E = E[0]; return E; };
  const nada = (n, A, l) => { const L = []; for (let a = A; a; a = a.p) L.push(...a.m.keys()); L.push(...BASE.keys()); return new Falla('No conozco «' + n + '».' + (parecido(n, L) || ' Créalo con «sea ' + n + ' = …».'), l); };
  function lee(n, A, l) {
    const r = ubica(n, A), b = BASE.get(n); r.forEach(x => x.o.u++);
    if (!r.length) { if (b !== undefined) return () => b; const e = nada(n, A, l); avisos.push({ l, m: e.message }); return () => { throw nada(n, A, l); }; }
    const { h, i } = r[0], resto = r.slice(1);
    const falta = E => { for (const q of resto) { const v = sube(E, q.h)[q.i]; if (v !== undefined) return v; } if (b !== undefined) return b; throw nada(n, A, l); };
    if (h === 0) return E => { const v = E[i]; return v !== undefined ? v : falta(E); };
    if (h === 1) return E => { const v = E[0][i]; return v !== undefined ? v : falta(E); };
    if (h === 2) return E => { const v = E[0][0][i]; return v !== undefined ? v : falta(E); };
    return E => { const v = sube(E, h)[i]; return v !== undefined ? v : falta(E); };
  }
  function pone(n, A, l) {
    const r = ubica(n, A); r.forEach(x => { x.o.w++; });
    if (!r.length && !BASE.has(n)) avisos.push({ l, m: nada(n, A, l).message });
    return (E, v) => { for (const q of r) { const F = sube(E, q.h); if (F[q.i] !== undefined) { F[q.i] = v; return; } } if (BASE.has(n)) throw new Falla('«' + n + '» es del lenguaje. Si quieres usar ese nombre, escribe «sea ' + n + ' = …».', l); throw nada(n, A, l); };
  }

  // ---- Piezas: junta partes ya compiladas con una función
  const une = (C, f) => {
    let s = null; const [a, b, c] = C.map(x => x.s);
    if (C.every(x => x.s)) s = C.length === 0 ? () => f() : C.length === 1 ? E => f(a(E)) : C.length === 2 ? E => { const x = a(E); return f(x, b(E)); } : C.length === 3 ? E => { const x = a(E), y = b(E); return f(x, y, c(E)); } : E => f(...C.map(x => x.s(E)));
    return { s, g: s ? null : function* (E) { const r = []; for (const x of C) r.push(x.s ? x.s(E) : yield* x.g(E)); return f(...r); } };
  };
  const corre = function* (x, E) { return x.s ? x.s(E) : yield* x.g(E); };

  // ---- Llamadas
  const entra = (f, A, l) => {
    if (A.length !== f.na) throw new Falla('«' + f.fn + '» lleva ' + f.na + (f.na === 1 ? ' dato' : ' datos') + ' y le diste ' + A.length + '.', l);
    cuenta(l); if (hondo >= HONDO) throw new Falla('«' + f.fn + '» se llama a sí misma demasiadas veces.', l); hondo++; return [f.E, ...A];
  };
  const fin = r => { hondo--; if (r === REG) { const v = vuelta; vuelta = null; return v; } return null; };
  const nativa = (f, A, l) => {
    const [lo, hi, h] = FN[f.nat]; if (A.length < lo || A.length > hi) throw new Falla('«' + f.nat + '» lleva ' + (lo === hi ? lo : lo + ' o ' + hi) + (hi === 1 ? ' dato' : ' datos') + ' y le diste ' + A.length + '.', l);
    if (Array.isArray(A[0])) pasos += A[0].length >> 5; while (A.length < hi) A.push(undefined); return h(...A, l, llama);
  };
  const noF = (f, l) => { if (!f || !f.fn) throw new Falla('Esto no es una función: ' + tipo(f) + '.', l); };
  function llama(f, A, l) { noF(f, l); if (f.nat) return nativa(f, A, l); const F = entra(f, A, l); return fin(f.s(F)); }
  function* llamaG(f, A, l) {
    noF(f, l); if (f.nat && f.s) return nativa(f, A, l);
    if (f.nat) { yield* vacia(); const r = yield* pausada(f.nat, A, l); reloj = Date.now(); return r; }
    const F = entra(f, A, l); return fin(f.s ? f.s(F) : yield* f.g(F));
  }
  function* pausada(n, A, l) {
    const faltan = k => { if (A.length !== k) throw new Falla('«' + n + '» lleva ' + k + (k === 1 ? ' dato' : ' datos') + ' y le diste ' + A.length + '.', l); };
    if (n === 'confirma') { faltan(1); return yield { t: 'confirma', x: texto(A[0]) }; }
    if (n === 'pregunta') { if (A.length < 1 || A.length > 2) faltan(1); if (A[1] && A[1].nat === 'texto') return yield { t: 'pregunta', x: texto(A[0]), tx: true, u: null, nu: '' }; if (A[1] !== undefined) num(A[1], l, 'En la unidad'); return yield { t: 'pregunta', x: texto(A[0]), u: A[1] || null, nu: A[1] ? nomU(A[1].d) : '' }; }
    faltan(HW[n]);
    if (n === 'tiempo') return cant((Date.now() - t0) / 1000, UNI.s);
    if (n === 'espera') { junta(A[0], cant(0, UNI.s), l, 'esperar'); if (A[0].n < 0) throw new Falla('No se puede esperar un tiempo negativo.', l); if (A[0].n > 0) pasos = 0; yield { t: 'espera', ms: A[0].n * 1000 }; return null; }
    const p = pinDe(A[0], l, !['entrada', 'prende', 'apaga', 'pulso'].includes(n), n);
    if (n === 'lee') return yield { t: 'lee', p, x: 'Voltaje en ' + p, u: cant(1, UNI.V), nu: 'V' };
    if (n === 'minimo' || n === 'maximo' || n === 'cambios') { const o = oido[p]; if (!o) throw new Falla('Primero escucha el pin: escucha(' + p + ', 1s).', l); return n === 'cambios' ? cant(o.k) : cant(o[n === 'minimo' ? 'lo' : 'hi'], UNI.V); }
    if (n === 'escucha') { junta(A[1], cant(0, UNI.s), l, 'medir durante'); if (!(A[1].n > 0 && A[1].n <= 60)) throw new Falla('Mide entre 0 y 60 segundos.', l); pasos = 0; oido[p] = yield { t: 'escucha', p, ms: A[1].n * 1000 }; return null; }
    if (n === 'entrada') return yield { t: 'entrada', p, x: '¿El pin ' + p + ' está en alto?' };
    let v = n === 'prende' ? 1 : 0;
    if (n === 'pulso') { num(A[1], l); if (!sinU(A[1].d) || A[1].n < 0 || A[1].n > 1) throw new Falla('«pulso» va de 0% a 100%.', l); if (!PWM.includes(+p)) throw new Falla('«pulso» solo funciona en los pines ' + PWM.join(', ') + '.', l); v = A[1].n; }
    yield { t: 'pin', p, v }; return null;
  }
  // El cuerpo se compila al final, cuando ya se conocen todos los nombres de afuera
  function funcion(x, A, n) {
    const F = alcance(A, true), c = { s: null, g: null, na: x.A.length, fn: n }; x.A.forEach(p => mete(F, p, x.l, 'dato')); const lenta = x.b.some(pausa);
    tarde.push(() => { const b = bloque(x.b, F); c.s = b.s; c.g = b.g; }); c.lenta = lenta;
    return E => ({ fn: n, na: c.na, E, s: c.s, g: c.g });
  }

  const lugar = (L, i, l) => {
    if (L instanceof Ficha) { if (typeof i !== 'string') throw new Falla('Una ficha se abre con el nombre del dato, como f.nombre.', l); return i; }
    if (typeof i === 'string') throw new Falla((Array.isArray(L) ? 'Una lista' : 'Un valor de tipo ' + tipo(L)) + ' no tiene el dato «' + i + '».', l);
    if (!Array.isArray(L) && typeof L !== 'string') throw new Falla('Solo las listas usan corchetes.', l);
    num(i, l); if (!Number.isInteger(i.n) || i.n < 1 || i.n > L.length) throw new Falla((typeof L === 'string' ? 'El texto' : 'La lista') + ' tiene ' + L.length + ' y pediste el lugar ' + texto(i) + '. Se cuenta desde 1.', l); return i.n - 1;
  };
  const abre = (L, i, l) => { const k = lugar(L, i, l); if (!(L instanceof Ficha)) return L[k]; const v = L.m.get(k); if (v === undefined) throw new Falla('La ficha no tiene «' + k + '».' + parecido(k, [...L.m.keys()]), l); return v; };
  const guarda = (L, i, v, l) => { if (typeof L === 'string') throw new Falla('Un texto no se cambia por partes. Usa «reemplaza».', l); const k = lugar(L, i, l); if (L instanceof Ficha) { if (L.m.size >= 10000 && !L.m.has(k)) throw new Falla('La ficha tiene demasiados datos.', l); L.m.set(k, v); } else L[k] = v; };

  function ev(e, A) {
    const l = e.l;
    switch (e.k) {
      case 'val': { const v = e.v; return { s: () => v }; }
      case 'var': return { s: lee(e.n, A, l) };
      case 'lis': return une(e.A.map(x => ev(x, A)), (...r) => r);
      case 'fic': { const K = e.A.map(x => x[0]); return une(e.A.map(x => ev(x[1], A)), (...r) => new Ficha(new Map(r.map((v, i) => [K[i], v])))); }
      case 'lam': { const f = funcion(e, A, 'función'); return { s: f }; }
      case 'no': return une([ev(e.e, A)], v => !boo(v, l));
      case 'neg': return une([ev(e.e, A)], v => { num(v, l); return { n: -v.n, d: v.d }; });
      case 'en': return une([ev(e.e, A)], v => { num(v, l); if (!igD(v.d, e.d)) throw new Falla('No se puede escribir ' + texto(v) + ' en ' + e.u + '.', l); return cifra(v.n / e.f) + ' ' + e.u; });
      case 'ind': return une([ev(e.e, A), ev(e.i, A)], (L, i) => abre(L, i, l));
      case 'den': {
        const ent = (a, lo, hi) => (a.n >= lo || cerca(a.n, lo)) && (a.n <= hi || cerca(a.n, hi));
        if (e.t) return une([ev(e.a, A), ev(e.x, A), ev(e.t, A)], (a, x, t) => { junta(a, x, l, 'comparar'); num(t, l); let m; if (sinU(t.d) && !sinU(x.d)) m = Math.abs(x.n * t.n); else { junta(x, t, l, 'sumar'); m = Math.abs(t.n); } return ent(a, x.n - m, x.n + m); });
        return une([ev(e.a, A), ev(e.x, A), ev(e.z, A)], (a, x, z) => { junta(a, x, l, 'comparar'); junta(a, z, l, 'comparar'); return ent(a, x.n, z.n); });
      }
      case 'bin': {
        const a = ev(e.a, A), b = ev(e.b, A), y = e.o === 'y';
        if (y || e.o === 'o') {
          if (a.s && b.s) { const p = a.s, q = b.s; return { s: y ? E => boo(p(E), l) && boo(q(E), l) : E => boo(p(E), l) || boo(q(E), l) }; }
          return { s: null, g: function* (E) { const v = boo(yield* corre(a, E), l); return v === y ? boo(yield* corre(b, E), l) : v; } };
        }
        const f = OP[e.o]; return une([a, b], (p, q) => f(p, q, l));
      }
      case 'lla': {
        const f = ev(e.f, A), D = e.A.map(x => ev(x, A));
        if (e.f.k === 'var') { const r = ubica(e.f.n, A), o = r.length === 1 && r[0].o, n = o ? o.na : !r.length && FN[e.f.n] ? null : undefined, k = D.length;
          if (o) tarde.push(() => { if (o.q === 'función' && !o.w && o.na !== k) avisos.push({ l, m: '«' + e.f.n + '» lleva ' + o.na + (o.na === 1 ? ' dato' : ' datos') + ' y le diste ' + k + '.' }); });
          else if (n === null && (k < FN[e.f.n][0] || k > FN[e.f.n][1])) avisos.push({ l, m: '«' + e.f.n + '» no lleva ' + k + (k === 1 ? ' dato.' : ' datos.') }); }
        if (!llamaLenta(e.f)) return une([f, ...D], (g, ...V) => llama(g, V, l));
        return { s: null, g: function* (E) { const g = yield* corre(f, E), V = []; for (const x of D) V.push(yield* corre(x, E)); return yield* llamaG(g, V, l); } };
      }
    }
    throw new Falla('Esta versión no entiende esa parte.', l);
  }

  const propios = S => S.some(s => s.k === 'sea' || s.k === 'fun');
  function bloque(S, A) { // S corre en el alcance A
    const C = S.map(s => ej(s, A)), n = C.length;
    S.forEach((s, i) => { if (i < n - 1 && ['reg', 'sal', 'sig'].includes(s.k)) avisos.push({ l: S[i + 1].l, m: 'Esta línea nunca se alcanza.' }); });
    if (C.every(x => x.s)) { const F = C.map(x => x.s); if (n === 1) return { s: F[0] }; return { s: E => { for (let i = 0; i < n; i++) { const r = F[i](E); if (r) return r; } return 0; } }; }
    return { s: null, g: function* (E) { for (let i = 0; i < n; i++) { const r = C[i].s ? C[i].s(E) : yield* C[i].g(E); if (r) return r; } return 0; } };
  }
  function dentro(S, A) { // bloque con alcance nuevo solo si crea nombres
    if (!propios(S)) return bloque(S, A);
    const b = bloque(S, alcance(A, false)); return b.s ? { s: E => b.s([E]) } : { s: null, g: function* (E) { return yield* b.g([E]); } };
  }
  /* todos los ciclos: C = datos que se calculan al empezar; arma(…datos) da una función que entrega el valor de cada vuelta o undefined */
  function ciclo(C, arma, s, A, cond) {
    const N = s.n !== undefined, l = s.l, F = N || propios(s.b) ? alcance(A, false) : A; if (N) mete(F, s.n, l, 'ciclo').u++;
    const c = cond && ev(cond, A), b = bloque(s.b, F), ini = une(C, arma);
    const marco = F === A ? E => E : N ? (E, v) => [E, v] : E => [E];
    if (ini.s && b.s && (!c || c.s)) return { s: E => {
      const sig = ini.s(E);
      for (;;) { cuenta(l); if (c && !boo(c.s(E), l)) return 0; const v = sig(); if (v === undefined) return 0; const r = b.s(marco(E, v)); if (r) { if (r === SAL) return 0; if (r === REG) return r; } }
    } };
    return { s: null, g: function* (E) {
      const sig = yield* corre(ini, E);
      for (;;) { cuenta(l); if (cola.length) yield* vacia(); if (c && !boo(yield* corre(c, E), l)) return 0; const v = sig(); if (v === undefined) return 0; const M = marco(E, v), r = b.s ? b.s(M) : yield* b.g(M); if (r) { if (r === SAL) return 0; if (r === REG) return r; } }
    } };
  }
  const sin = () => () => true;
  function ej(s, A) {
    const l = s.l;
    switch (s.k) {
      case 'sea': { const v = ev(s.e, A), { i } = mete(A, s.n, l, 'sea'); return v.s ? { s: E => { E[i] = v.s(E); return 0; } } : { s: null, g: function* (E) { E[i] = yield* v.g(E); return 0; } }; }
      case 'fun': { const o = mete(A, s.n, l, 'función'), f = funcion(s, A, s.n), i = o.i; o.na = s.A.length; return { s: E => { E[i] = f(E); return 0; } }; }
      case 'asi': {
        const v = ev(s.e, A), f = s.op && OP[s.op];
        if (s.o.k === 'var') {
          const p = pone(s.o.n, A, l), a = f && lee(s.o.n, A, l); if (a) ubica(s.o.n, A).forEach(x => x.o.u--);
          return v.s ? { s: f ? E => { const x = a(E); p(E, f(x, v.s(E), l)); return 0; } : E => { p(E, v.s(E)); return 0; } } : { s: null, g: function* (E) { const x = f && a(E), y = yield* v.g(E); p(E, f ? f(x, y, l) : y); return 0; } };
        }
        return une([ev(s.o.e, A), ev(s.o.i, A), v], (L, i, x) => { guarda(L, i, f ? f(abre(L, i, l), x, l) : x, l); return 0; });
      }
      case 'exp': return une([ev(s.e, A)], () => 0);
      case 'esc': { const t = s.aviso ? 'alerta' : 'escribe'; return une(s.a.map(x => ev(x, A)), (...r) => { escribe(t, corto(r.map(x => texto(x)).join(' '), l), l); return 0; }); }
      case 'reg': return s.e ? une([ev(s.e, A)], v => { vuelta = v; return REG; }) : { s: () => { vuelta = null; return REG; } };
      case 'sal': return { s: () => SAL };
      case 'sig': return { s: () => SIG };
      case 'com': {
        const e = s.e, par = e.k === 'bin' && ['==', '!=', '<', '>', '<=', '>='].includes(e.o), m = s.m ? [ev(s.m, A)] : [], no = (t, d) => { throw new Falla('No se cumple' + (d === undefined ? '' : ' «' + texto(d) + '»') + (t ? ': ' + t : '') + '.', l); };
        if (par) return une([ev(e.a, A), ev(e.b, A), ...m], (a, b, d) => { if (!OP[e.o](a, b, l)) no(texto(a) + ' ' + e.o + ' ' + texto(b), d); return 0; });
        return une([ev(e, A), ...m], (v, d) => { if (!boo(v, l)) no('', d); return 0; });
      }
      case 'si': {
        const c = ev(s.c, A), b = dentro(s.b, A), z = s.s ? dentro(s.s, A) : { s: () => 0 };
        if (c.s && b.s && z.s) { const p = c.s, q = b.s, r = z.s; return { s: E => boo(p(E), l) ? q(E) : r(E) }; }
        return { s: null, g: function* (E) { const x = boo(yield* corre(c, E), l) ? b : z; return x.s ? x.s(E) : yield* x.g(E); } };
      }
      case 'int': {
        const b = dentro(s.b, A); let z = { s: () => 0 }; if (s.s) { const F = alcance(A, false); mete(F, 'error', l, 'ciclo'); const q = bloque(s.s, F); z = q; }
        const cae = (e, h) => { if (!(e instanceof Falla) || e.dura) throw e; hondo = h; vuelta = null; return e.message; };
        if (b.s && z.s) return { s: E => { const h = hondo; let m; try { return b.s(E); } catch (e) { m = cae(e, h); } return z.s([E, m]); } };
        return { s: null, g: function* (E) { const h = hondo; let m; try { return b.s ? b.s(E) : yield* b.g(E); } catch (e) { m = cae(e, h); } return yield* corre(z, [E, m]); } };
      }
      case 'mie': return ciclo([], sin, s, A, s.c);
      case 'sie': return ciclo([], sin, s, A);
      case 'rep': return ciclo([ev(s.c, A)], c => { num(c, l); let i = 0; return () => i++ < c.n ? true : undefined; }, s, A);
      case 'para': return ciclo([ev(s.a, A), ev(s.z, A), ...(s.s ? [ev(s.s, A)] : [])], (a, z, p) => {
        junta(a, z, l, 'contar'); if (!p) p = cant(a.n <= z.n ? 1 : -1, a.d); junta(a, p, l, 'contar'); if (p.n === 0) throw new Falla('El paso no puede ser cero.', l);
        const v = Math.floor((z.n - a.n) / p.n + 1e-9); let i = 0; return () => i <= v ? { n: a.n + i++ * p.n, d: a.d } : undefined;
      }, s, A);
      case 'cada': return ciclo([ev(s.e, A)], L => { const q = Array.isArray(L) ? L.slice() : typeof L === 'string' ? [...L] : L instanceof Ficha ? [...L.m.keys()] : null; if (!q) throw new Falla('«para cada» recorre una lista, un texto o una ficha.', l); let i = 0; return () => q[i++]; }, s, A);
    }
    throw new Falla('Esta versión no entiende esa orden.', l);
  }
  const G = alcance(null, true), todos = [G], todo = bloque(arbol, G);
  while (tarde.length) tarde.shift()();
  for (const o of G.m.values()) if (o.q === 'sea' && !o.u) avisos.push({ l: o.l, m: '«' + o.n + '» se crea pero no se usa.' });
  avisos.sort((a, b) => a.l - b.l);
  return { todo, vacia, avisos, G };
}
function* correr(arbol) {
  const M = compila(arbol), E = [null];
  try { if (M.todo.s) M.todo.s(E); else yield* M.todo.g(E); } catch (e) { yield* M.vacia(); if (e instanceof RangeError) throw new Falla('El programa se metió demasiado hondo.', 0); throw e; }
  yield* M.vacia();
}
/* Revisa sin correr: nombres que no existen, datos de más o de menos, líneas que nunca se alcanzan */
const analiza = arbol => { const v = new Set(); return compila(arbol).avisos.filter(a => { const k = a.l + a.m; return !v.has(k) && v.add(k); }); };
Object.assign(raiz.Cautin, { correr, analiza, PINES, PWM, FUNCIONES: [...Object.keys(FN), ...PAUSA, 'pi'] });
})(globalThis);
