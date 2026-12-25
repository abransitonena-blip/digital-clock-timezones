// «hoja(...)» lee el catálogo desde el cuaderno
const {chromium}=require('playwright');let mal=0;const ok=(c,n)=>{if(!c)mal=1;console.log(c?'ok  ':'MAL ',n)};
(async()=>{const b=await chromium.launch(),c=await b.newContext({serviceWorkers:'block'}),p=await c.newPage(),er=[];p.on('pageerror',e=>er.push(e.message));await p.goto('http://localhost:8123/');await p.waitForTimeout(800);
await p.click('#btnMas');await p.click('#btnNuevoEq');await p.getByLabel('Nombre del equipo').fill('Prueba');await p.getByRole('button',{name:'Crear y empezar'}).click();await p.waitForTimeout(600);
const h=p.locator('.hlado');if(await h.isVisible())await h.getByRole('button',{name:'Programa',exact:true}).click();else{await p.getByRole('button',{name:'Insertar',exact:true}).first().click();await p.locator('.hins').getByRole('button',{name:'Programa',exact:true}).click()}
await p.locator('.hins .hlis button').filter({hasText:'Lee la hoja'}).first().click();const k=p.locator('.cau').first();
for(const [q,r] of [['l298',/Driver puente H doble[^]*Máximo absoluto VS: 50 V[^]*Para medirla/],['zzz99',/No está en el catálogo: zzz99/]]){await k.getByRole('button',{name:/^Ejecutar/}).click();await k.locator('.dato').fill(q);await k.locator('.dato').press('Enter');await p.waitForTimeout(300);const t=await k.innerText();ok(r.test(t),q+' '+(r.test(t)?'':t.slice(0,300)))}
ok(!er.length,'sin errores '+er.join('|'));await b.close();process.exit(mal)})().catch(e=>{console.log('MAL',String(e).slice(0,500));process.exit(1)});
