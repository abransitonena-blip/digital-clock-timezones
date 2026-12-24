// node public/cautin/prueba.mjs
import './cautin.js'; import './motor.js'; import './arduino.js'; import './ejemplos.js'; import as from 'node:assert';
const C = globalThis.Cautin, EJ = globalThis.EJEMPLOS;
function corre(src, R = []) { const s = [], g = C.correr(C.armar(src)); let r = g.next(); while (!r.done) { const v = r.value; let x; if (v.t === 'pregunta') x = v.tx ? R.shift() : C.leeDato(R.shift(), v.u); else if (v.t === 'confirma') x = R.shift(); else s.push((v.t === 'alerta' ? '! ' : '') + v.x); r = g.next(x); } return s.join('|'); }
const ok = (a, b, R) => as.strictEqual(corre(a, R), b, a);
const mal = (a, m, l) => { try { corre(a); } catch (e) { as(e instanceof C.Falla, a + ' -> ' + e.stack); as(e.message.includes(m), a + ' -> ' + e.message); if (l) as.strictEqual(e.linea, l, a); return; } as.fail('debía fallar: ' + a); };
ok('escribe 1 + 2 * 3 ^ 2', '19'); ok('escribe 0.1 + 0.2 == 0.3, 0.1 + 0.2', 'verdadero 0.3');
ok('escribe 5V / 470ohm', '10.638 mA'); ok('escribe 28V * 2A, 5V/20mA, 1/1ms, 10kohm*100nF', '56 W 250 Ω 1 kHz 1 ms');
ok('escribe -2^2, 7 mod 3, 10 - 3 - 2', '-4 1 5'); ok('escribe 10k, 50%, 4.7kΩ, 999.999V', '10000 0.5 4.7 kΩ 1 kV'.replace('1 kV', '1 kV'));
ok('escribe 5.25V dentro de 5V ± 5%, 5.26V dentro de 5V +- 5%, 3.2V dentro de 3.2V a 3.4V', 'verdadero falso verdadero');
ok('sea x = 0\nmientras verdadero {\n x = x + 1\n si x == 4 { sal }\n}\nescribe x', '4');
ok('funcion f(n) { si n <= 1 { regresa 1 }\n regresa n * f(n - 1) }\nescribe f(10)', '3628800');
ok('funcion c() { sea n = 0\n funcion s() { n = n + 1\n regresa n }\n regresa s }\nsea a = c()\na()\nescribe a()', '2');
ok('para i de 3 a 1 { escribe i }', '3|2|1'); ok('para v de 0V a 1V por 0.5V { escribe v }', '0 V|500 mV|1 V');
ok('sea l = [1, [2, 3]]\nl[1] = "a"\nagrega(l, 9)\nescribe l, largo(l), l[2][1]', '[a, [2, 3], 9] 3 2');
ok('sea a = 1\nsi falso { escribe 1 }\nsino si no falso y (a == 1) { escribe "b" }\nsino { escribe 2 }', 'b');
ok('escribe pregunta("x", V), pregunta("y", ohm)', '3.3 V 10 kΩ', ['3,3', '10k']); ok('escribe raiz(4V*1V), paralelo(1kohm, 1kohm)', '2 V 500 Ω');
ok('sea V = 3\nescribe V # nota', '3'); ok('escribe "a\\"b" + 5V', 'a"b5 V'); ok('', '');
as.strictEqual(C.leeDato('3 A', { n: 1, d: [1, 0, 0] }), null); as.strictEqual(C.leeDato('hola'), null); as.strictEqual(C.leeDato('-2 V').n, -2);
mal('escribe 5V + 20mA', 'unidades distintas', 1); mal('escribe 5V > 3', 'falta la unidad'); mal('\nescribe vlor', 'No conozco', 2);
mal('sea valor = 1\nescribe valro', '«valor»', 2); mal('mientras verdadero { }', 'vueltas'); mal('funcion f() { f() }\nf()', 'demasiadas veces');
mal('si 1 { }', 'verdadero o falso'); mal('escribe 1 / 0', 'cero'); mal('escribe [1][2]', 'desde 1'); mal('si verdadero {\nescribe 1', 'cerrar', 1);
mal('escribe "a', 'comillas'); mal('sea si = 1', 'palabra del lenguaje'); mal('escribe 5volts', 'unidad'); mal('regresa 1', 'función'); mal('sal', 'ciclo'); mal('escribe 1 2', 'Sobra'); mal('abs = 3', 'del lenguaje'); mal('escribe abs(1,2)', 'lleva 1'); mal('repite 1000000000 { }', 'vueltas');
as.strictEqual(corre(EJ[0].c, ['3.3', '5.02', false]), '3V3 bien: 3.3 V|5V bien: 5.02 V|Sin corto entre 5V y las señales.');
as(corre(EJ[0].c, ['5', '5', true]).startsWith('! Apaga. 3V3 está alto: 5 V'));
for (const e of EJ.slice(1, 4)) console.log(e.n + ': ' + corre(e.c)); mal(EJ[4].c, 'No se puede sumar 5 V con 20 mA', 8);
// Pines simulados
{ const pide = [], g = C.correr(C.armar('sea n = 0\nsiempre {\n sea v = lee(A0)\n si v > 2.5V { prende(13) } sino { apaga(13) }\n pulso(9, 50%)\n espera(200ms)\n n = n + 1\n si n == 3 { sal }\n}\nescribe entrada(2)'));
  let r = g.next(), k = 0; while (!r.done) { const v = r.value; pide.push(v.t + (v.p || '') + (v.v ?? v.ms ?? (v.t === 'escribe' ? v.x : ''))); r = g.next(v.t === 'lee' ? C.volts(++k) : v.t === 'entrada' ? true : undefined); }
  as.strictEqual(pide.join(' '), 'leeA0 pin130 pin90.5 espera200 leeA0 pin130 pin90.5 espera200 leeA0 pin131 pin90.5 espera200 entrada2 escribeverdadero'); }
mal('lee(3)', 'A0 a A5'); mal('prende(20)', 'pin'); mal('pulso(2, 50%)', 'pines 3'); mal('pulso(3, 5)', '100%'); mal('espera(5V)', 'unidades'); mal('siempre { }', 'vueltas'); mal('escribe prende(1) + 1', 'nada');
const malA = (a, m, l) => { try { C.arduino(C.armar(a)); } catch (e) { as(e instanceof C.Falla && e.message.includes(m), a + ' -> ' + e.stack); if (l) as.strictEqual(e.linea, l); return; } as.fail('debía fallar en Arduino: ' + a); };
malA('escribe 1\nescribe 5V + 20mA', 'combinar', 2); malA('sea a = [1, 5V]', 'mismo tipo'); malA('sea a = [1]\nsea b = a', 'no se copia'); malA('sea a = [1]\nescribe a[2]', 'lugar 2'); malA('sea a = [1]\nagrega(a, 2)', 'no crecen'); malA('sea a = [1]\nfuncion f(x) { regresa x[1] }\nescribe f(a)', 'a una función'); mal('escucha(3, 1s)', 'A0 a A5'); mal('escucha(A0, 2V)', 'unidades'); mal('escucha(A0, 90s)', '60'); mal('escribe minimo(A1)', 'Primero escucha'); malA('escribe cambios(A0)', 'Primero escucha'); malA('sea a = 1\na = 5V', 'no puede cambiar'); malA('funcion f(x) { regresa f(x) }\nescribe f(1)', 'a sí misma'); malA('espera(3V)', 'combinar'); malA('escribe prende(3)', 'no se puede escribir');
// ---- 0.4: fichas, funciones como valor, errores, textos, listas
ok('sea f = {marca: "L298", v: 5V,\n  patas: [1, 2]}\nescribe f.marca, f.v, f.patas[2], f\nf.v = 12V\nf.nuevo = {x: 1}\nf.nuevo.x += 4\nescribe f.v, f.nuevo.x, f["marca"], largo(f), contiene(f, "v"), contiene(f, "z")', 'L298 5 V 2 {marca: L298, v: 5 V, patas: [1, 2]}|12 V 5 L298 4 verdadero falso');
ok('para cada k en {a: 1, b: 2} { escribe k }\nescribe {a: 1} == {a: 1}, {a: 1} == {a: 2}, claves({x: 1})', 'a|b|verdadero falso [x]');
ok('sea f = {n: 2, sube: funcion(x) = x + 1}\nescribe f.sube(f.n)\nfuncion doble(x) = x * 2\nescribe transforma([1V, 2V], doble)', '3|[2 V, 4 V]');
ok('escribe filtra([1, 5, 9], funcion(x) = x > 3), ordena([3, 1, 2]), ordena(["b", "a10", "a2"]), ordena([1, 2, 3], funcion(x) = -x)', '[5, 9] [1, 2, 3] [a2, a10, b] [3, 2, 1]');
ok('escribe transforma([1, 2], funcion(x) {\n  sea w = x * x\n  regresa w\n})', '[1, 4]');
ok('escribe suma([1V, 500mV]), promedio([2, 4]), min([3, 1]), max([3V, 9V]), suma([]), invierte([1, 2]), [1] + [2]', '1.5 V 3 1 9 V 0 [2, 1] [1, 2]');
ok('escribe 3300mV en V, 4.7kohm en ohm, 0.02A en mA', '3.3 V 4700 Ω 20 mA'); ok('escribe piso(1.9), techo(1.1), log(1000), redondea(pi, 4)', '1 2 3 3.1416');
ok('escribe mayus("ñu"), minus("AB"), parte("a, b", ","), une([1, 2V], "-"), reemplaza("aXa", "a", "b"), "hola"[1], largo("ñandú"), numero("3,5"), numero("4.7k"), numero("x"), tipo(5V), texto(5V) + "!"', 'ÑU ab [a, b] 1-2 V bXb h 5 3.5 4700 nada valor en V 5 V!');
ok('para i de 1 a 5 {\n si i mod 2 == 0 { sigue }\n escribe i\n}\nsea n = 0\nmientras n < 3 { n += 1\n si n == 2 { sigue }\n escribe n }', '1|3|5|1|3');
ok('sea x = 10\nx -= 1\nx *= 2\nx /= 3\nescribe x\nsea l = [1]\nl[1] += 5\nescribe l', '6|[6]');
ok('intenta { escribe 1\n escribe 5V + 2A\n escribe 3 } sino { escribe error }\nintenta { escribe 1 / 0 }\nescribe "sigue"', '1|No se puede sumar 5 V con 2 A: son unidades distintas.|sigue');
ok('funcion f() { intenta { regresa 7 } sino { regresa 8 } }\nescribe f()\nfuncion g(n) { si n == 0 { regresa 1 / 0 }\n regresa g(n - 1) }\nrepite 500 { intenta { g(3) } }\nescribe "ok"', '7|ok');
ok('intenta { sea v = pregunta("x", V)\n comprueba v > 3V, "bajo"\n } sino { alerta error }', '! No se cumple «bajo»: 2 V > 3 V.', ['2']);
ok('comprueba 1 + 1 == 2\ncomprueba 5V dentro de 4V a 6V\nescribe "bien"', 'bien'); mal('\ncomprueba 1 == 2', '1 == 2', 2); mal('comprueba falso', 'No se cumple');
ok('funcion a(n) { si n == 0 { regresa "fin" }\n regresa b(n - 1) }\nfuncion b(n) = a(n)\nescribe a(5)', 'fin'); ok('sea f = []\npara i de 1 a 3 { agrega(f, funcion() = i) }\nescribe f[1](), f[3]()', '1 3');
ok('sea x = 1\nfuncion f() = x\nsi verdadero { sea x = 2\n escribe f(), x }\nx = 9\nescribe f()', '1 2|9'); ok('sea a = [1, 2]\nsea b = copia(a)\nb[1] = 9\nescribe a, b, quita(a, 1), a', '[1, 2] [9, 2] 1 [2]'.replace('[1, 2] [9', '[2] [9').replace('[2] [9, 2] 1 [2]', '[2] [9, 2] 1 [2]'));
ok('funcion p(t) = pregunta(t, V)\nsea t = 0V\npara cada n en ["a", "b"] { t += p(n) }\nescribe t', '5 V', ['2', '3']); ok('sea t = 0\npara i de 1 a 200000 { t += i }\nescribe t', '20000100000');
ok('sea a = []\nagrega(a, a)\nagrega(a, a)\nsea b = copia(a)\nescribe largo(b), largo(texto(a)) > 10', '2 verdadero');
mal('sea f = {a: 1}\nescribe f.b', 'no tiene «b»', 2); mal('sea f = {marca: 1}\nescribe f.marcha', '«marca»'); mal('escribe {a: 1, a: 2}', 'dos veces'); mal('escribe [1].x', 'no tiene el dato'); mal('funcion f(a, a) = 1', 'repetido'); mal('sigue', 'ciclo'); mal('escribe 5V en A', 'en A'); mal('escribe 5 en gatos', 'unidad'); mal('sea f = {a: 1', 'cerrar');
mal('transforma([1], funcion(x) = pregunta("a"))', 'preguntas'); mal('"abc"[1] = "x"', 'reemplaza'); mal('sea x = "a"\nrepite 100 { x += x }', 'creció'); mal('siempre { escribe 1 }', 'demasiad'); mal('siempre { intenta { sea x = 1 / 0 } }', 'vueltas'); mal('funcion f(n) = f(n + 1)\nescribe f(1)', 'demasiadas veces'); mal('ordena([1, 2V])', 'unidad');
ok('guarda("x", [{v: 5V, t: "a"}, falso, nada])\nsea r = recuerda("x")\nescribe r, r[1].v + 1V, recuerda("otro")', '[{v: 5 V, t: a}, falso, nada] 6 V nada'); mal('guarda("x", funcion() = 1)', 'No se puede guardar'); mal('hoja("L298")', 'DATASHEET AP');
C.hojas = q => q === 'L298' ? { m: [['parte', 'L298'], ['datos', { m: [['Máximo', '50 V']] }]] } : null; ok('sea h = hoja("L298")\nescribe h.parte, numero(h.datos["Máximo"]) / 2, hoja("zz")', 'L298 25 V nada'); C.hojas = null;
ok('sea m = pregunta("¿Qué dice?", texto)\nescribe mayus(m)', 'L298', ['l298']); malA('sea m = pregunta("a", texto)', '');
const avi = (a, ...m) => { const r = C.analiza(C.armar(a)).map(x => x.l + x.m); as.strictEqual(r.length, m.length, a + ' -> ' + r); m.forEach((x, i) => as(r[i].includes(x), a + ' -> ' + r)); };
avi('sea a = 1\nescribe b', '1«a» se crea', '2No conozco «b»'); avi('funcion f(x) = x\nescribe f(1, 2), abs()', '2«abs» no lleva 0', '2«f» lleva 1'); avi('funcion f() {\n regresa 1\n escribe 2\n}\nf()', '3Esta línea nunca'); avi('funcion f() = g()\nfuncion g() = 1\nescribe f()'); avi('x = 1', '1No conozco «x»');
for (const e of EJ) if (!/error/.test(e.n)) avi(e.c);
malA('sea f = {a: 1}', 'fichas'); malA('intenta { escribe 1 }', 'intenta'); malA('sea f = funcion(x) = x', 'sin nombre'); malA('escribe mayus("a")', 'todavía no pasa');
console.log('Todo en orden');
