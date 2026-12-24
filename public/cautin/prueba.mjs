// node public/cautin/prueba.mjs
import './cautin.js'; import './arduino.js'; import './ejemplos.js'; import as from 'node:assert';
const C = globalThis.Cautin, EJ = globalThis.EJEMPLOS;
function corre(src, R = []) { const s = [], g = C.correr(C.armar(src)); let r = g.next(); while (!r.done) { const v = r.value; let x; if (v.t === 'pregunta') x = C.leeDato(R.shift(), v.u); else if (v.t === 'confirma') x = R.shift(); else s.push((v.t === 'alerta' ? '! ' : '') + v.x); r = g.next(x); } return s.join('|'); }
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
console.log('Todo en orden');
