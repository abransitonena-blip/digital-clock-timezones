const D=new URL('../../../public/cautin/',import.meta.url).href,H=new URL('.',import.meta.url).pathname;await import(D+'cautin.js');await import(D+'motor.js');await import(D+'arduino.js');await import(D+'ejemplos.js');
import {writeFileSync,mkdirSync,copyFileSync} from 'fs';import {spawnSync} from 'child_process';
const C=globalThis.Cautin,S=process.argv[2];
const P=[...EJEMPLOS.map(e=>[e.n,e.c]),
['mezcla','sea int = 3\nsea año = 2\nsea ano = 5\nescribe int + año * ano, 7 mod 3, -2^2, 2^8\nsea x = 1\nsi x == 1 { sea x = x + 4\n escribe x }\nescribe x\nescribe "a \\"b\\" ?" + 5V, verdadero, no falso y 1 < 2'],
['func','funcion doble(v) { regresa v * 2 }\nescribe doble(3V), doble(4A), doble(5)\nfuncion s(n) { si n > 2 { regresa "alto" } sino { regresa "bajo" } }\nescribe s(1), s(3)\nfuncion q() { escribe "hola" }\nq()'],
['ciclos','para i de 3 a 1 { escribe i }\npara v de 0V a 1V por 0.25V { escribe v }\nsea n = 0\nmientras verdadero { n = n + 1\n si n >= 3 { sal } }\nrepite n { escribe "r" }\nsiempre { n = n - 1\n si n == 0 { sal } sino si n == 1 { escribe "uno" } sino { escribe "mas" } }\nescribe n, 10kohm*100nF, paralelo(1kohm,2.2kohm), raiz(4V*9V), redondea(3.14159,2), abs(-3mA), min(1,2), max(1V,2V), 5V/20mA'],
['listas','sea m = [5V, 12V, 28V]\nescribe m, largo(m), m[2]\nm[2] = m[1] + 1V\npara cada x en m { m[3] = 0V\n escribe x }\nm = [m[3], m[1], m[2]]\nescribe m\nsea p = [[1,2],[3,4]]\npara cada q en p { q[1] = q[1] * 10\n escribe q, q[2] }\nescribe p[1][1]\nsea i = 2\nescribe p[i][i]\nfuncion f(k) { sea z = ["a","b"]\n regresa z[k] }\nescribe f(2)\npara cada c en [verdadero,falso] { sea w = [1,2]\n w[1] = 9\n escribe c, w }\nescribe [1,2]'],
['nuevo','sea n = 0\npara i de 1 a 5 { si i mod 2 == 0 { sigue }\n n += i }\nescribe n, 3300mV en V, piso(1.9), techo(1.1), suma([1V,2V]), promedio([2,4]), redondea(pi,2), log(100)\ncomprueba n == 9\nfuncion d(x) = x * 2\nescribe d(4V), texto(3) + "a"'],
['loop','sea n = 0\nsiempre { n += 1\n si n == 2 { sigue }\n escribe n }'],
['pide','sea v = pregunta("Cuanto", V)\nsi confirma("Pita?") { escribe v * 2 }']];
let mal=0;for(const [n,c] of P){let k;try{k=C.arduino(C.armar(c))}catch(e){console.log('--',n,'=> L'+e.linea,e.message,e instanceof C.Falla?'':e.stack);continue}
const d=S+'/x';mkdirSync(d,{recursive:true});writeFileSync(d+'/sketch.ino.cpp','#include "./Arduino.h"\n'+k);copyFileSync(H+'main.cpp',d+'/main.cpp');copyFileSync(H+'Arduino.h',d+'/Arduino.h');
const g=spawnSync('g++',['-std=c++11','-Wall','-O0','-o',d+'/a',d+'/main.cpp'],{encoding:'utf8'});if(g.status){mal++;console.log('NO COMPILA',n,g.stderr.slice(0,1500),k);continue}
const r=spawnSync(d+'/a',{input:'3,3\ns\n3.3\ns\n',encoding:'utf8',timeout:5000}).stdout;
if(/vigila/.test(n))console.log(k);
let out='';if(!/Arduino|pide|Revisar|Main y|Encoder|Hall|Motor|Fuente|Señales|loop/.test(n)){const G=C.correr(C.armar(c));let q=G.next();while(!q.done){out+=(q.value.t==='alerta'?'AVISO: ':'')+q.value.x+'\n';q=G.next()}
const z=s=>s.replace(/Ω/g,'ohm').replace(/µ/g,'u').replace(/\d+(\.\d+)?/g,x=>String(+(+x).toPrecision(3)));if(z(out)!==z(r)){mal++;console.log('DISTINTO',n,'\n'+out+'---\n'+r)}else console.log('igual',n)}else console.log('ok',n,JSON.stringify(r.slice(0,300)))}
console.log('malos',mal);process.exit(mal?1:0)
