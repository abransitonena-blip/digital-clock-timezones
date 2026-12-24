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
  base.v.set('pi', { y: N(CERO), c: '3.14159265' });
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
      case 'en': { const x = num(ev(e.e, E), l); if (!igD(x.y.d, e.d)) falla('No se puede escribir ' + dice(x.y) + ' en ' + e.u + '.', l); return { y: T, c: `(String(${x.c} / ${flo(e.f)}, 3) + " ${e.u.replace('Ω', 'ohm').replace('µ', 'u')}")` }; }
      case 'fic': return falla('Las fichas todavía no pasan a Arduino. Usa variables separadas.', l);
      case 'lam': return falla('Las funciones sin nombre no pasan a Arduino. Ponle nombre.', l);
    }
    return falla('Esta parte todavía no pasa a Arduino.', l);
  }
  const NAT = {
    raiz: [1, (A, l) => { num(A[0], l); if (A[0].y.d.some(x => x % 2)) falla('No se puede sacar raíz de un ' + dice(A[0].y) + '.', l); return { y: N(A[0].y.d.map(x => x / 2)), c: `sqrt(${A[0].c})` }; }],
    abs: [1, (A, l) => ({ y: num(A[0], l).y, c: `fabs(${A[0].c})` })],
    redondea: [2, (A, l) => { num(A[0], l); num(A[1], l); return { y: A[0].y, c: `${pide('redondea')}(${A[0].c}, ${A[1].c})` }; }],
    min: [2, (A, l) => (mismas(A[0], A[1], l), { y: A[0].y, c: `fmin(${A[0].c}, ${A[1].c})` })],
    max: [2, (A, l) => (mismas(A[0], A[1], l), { y: A[0].y, c: `fmax(${A[0].c}, ${A[1].c})` })],
    azar: [2, (A, l) => (mismas(A[0], A[1], l), { y: A[0].y, c: `${pide('azar')}(${A[0].c}, ${A[1].c})` })],
    paralelo: [2, (A, l) => (mismas(A[0], A[1], l), { y: A[0].y, c: `${pide('paralelo')}(${A[0].c}, ${A[1].c})` })],
    piso: [1, (A, l) => ({ y: num(A[0], l).y, c: `floor(${A[0].c})` })], techo: [1, (A, l) => ({ y: num(A[0], l).y, c: `ceil(${A[0].c})` })],
    log: [1, (A, l) => { num(A[0], l); if (!sinU(A[0].y.d)) falla('«log» no lleva unidad.', l); return { y: N(CERO), c: `log10(${A[0].c})` }; }],
    texto: [1, (A, l) => ({ y: T, c: txt(A[0], l) })],
    ...Object.fromEntries(['suma', 'promedio'].map(k => [k, [1, (A, l) => { const L = A[0]; if (L.y.t !== 'l' || L.y.e.t !== 'n') falla('«' + k + '» necesita una lista de números.', l); const c = '(' + Array.from({ length: L.y.n }, (_, i) => elem(L, i).c).join(' + ') + ')'; return { y: L.y.e, c: k === 'suma' ? c : `(${c} / ${flo(L.y.n)})` }; }]])),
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
    if (!v) { const f = Object.hasOwn(NAT, n) && NAT[n]; if (!f && raiz.Cautin.FUNCIONES.includes(n)) falla('«' + n + '» todavía no pasa a Arduino.', l); if (!f) falla('No conozco «' + n + '».', l); if (n !== 'pregunta' && A.length !== f[0]) falla('«' + n + '» lleva ' + f[0] + (f[0] === 1 ? ' dato.' : ' datos.'), l); return f[1](A, l, e); }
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
        const x = literal(ev(s.op ? { k: 'bin', o: s.op, a: s.o, b: s.e, l } : s.e, E), l), ind = s.o.k === 'ind', v = ind ? ev(s.o, E) : busca(s.o.n, E, l); if (!ind && (v.fun || base.v.get(s.o.n) === v)) falla('«' + s.o.n + '» no se puede cambiar.', l);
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
      case 'sig': return t + (sep && s.libre ? 'return' : 'continue') + ';\n';
      case 'com': return `${t}if (!(${boo(ev(s.e, E), l)})) { Serial.println(${cad('No se cumple la línea ' + l + '. Detenido.')}); while (true) {} }\n`;
      case 'int': return falla('«intenta» todavía no pasa a Arduino.', l);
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
  if (sep) (function marca(S) { for (const s of S) { if (s.k === 'sig') s.libre = true; if (s.k === 'si') { marca(s.b); if (s.s) marca(s.s); } } })(u.b); // en loop() «sigue» es return
  ini = bloque(sep ? arbol.slice(0, -1) : arbol, E, 1);
  if (sep) lazo = bloque(u.b, hijo(E), 1);
  return ['// Hecho con Cautín para Arduino Uno. Monitor serie: 9600.',
    [...ayuda].map(k => AYUDA[k]).join('\n'), glob.join('\n'), funs.join('\n\n'),
    `void setup() {\n  Serial.begin(9600);\n${ayuda.has('azar') ? '  randomSeed(analogRead(A5));\n' : ''}${ini}}`,
    `void loop() {\n${lazo}}`].filter(Boolean).join('\n\n') + '\n';
}
raiz.Cautin.arduino = arduino;
})(globalThis);
