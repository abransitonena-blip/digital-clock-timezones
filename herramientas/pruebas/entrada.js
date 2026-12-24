const {chromium}=require('playwright');const S=process.argv[2];let mal=0;const ok=(c,t)=>{console.log((c?'ok ':'MAL ')+t);if(!c)mal++};
const mock=()=>{const H={};window.__v=H;window.claude={use:async n=>{if(n!=='dictation')return null;return{start:async()=>{H.s({state:'listening'})},stop:async()=>{H.s({state:'finishing'});H.s({state:'idle',reason:'stopped'})},onFinal:f=>{H.f=t=>f({text:t})},onPartial:f=>{H.p=t=>f({text:t})},onState:f=>{H.s=f}}}}};
(async()=>{const b=await chromium.launch();const U='http://localhost:8123/';
const er=[];const nuevo=async(sm=1)=>{const c=await b.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true,reducedMotion:sm?'reduce':'no-preference'});const p=await c.newPage();p.on('pageerror',e=>{er.push(e.message)});await p.addInitScript(mock);return p};
try{
// entrada
let p=await nuevo(0);await p.goto(U,{waitUntil:'commit'});await p.waitForSelector('#intro');await p.screenshot({path:S+'/entrada-v0.png'});ok(await p.locator('#intro').isVisible(),'intro visible');await p.waitForTimeout(5500);ok(await p.locator('#intro').isVisible(),'dura más');await p.screenshot({path:S+'/entrada-v0b.png'});await p.waitForFunction(()=>!document.querySelector('#intro'),null,{timeout:6000});ok(true,'intro se quita');await p.reload();await p.waitForTimeout(300);ok(await p.locator('#intro').count()===0,'una vez');await p.context().close();
p=await nuevo(0);await p.goto(U);await p.click('#intro');await p.waitForTimeout(500);ok(await p.locator('#intro').count()===0,'toque salta');await p.context().close();
p=await nuevo();await p.goto(U);await p.waitForTimeout(1200);await p.screenshot({path:S+'/entrada-v1.png'});ok(await p.locator('#atacar button').count()===3,'tres familias');
ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'sin desborde');
// buscador
await p.click('#btnVozQ');await p.evaluate(()=>__v.p('a cuatro nueve'));await p.waitForTimeout(300);ok(await p.inputValue('#q')==='A49','parcial busca '+await p.inputValue('#q'));await p.evaluate(()=>__v.f(' a cuatro nueve ocho ocho.'));await p.waitForTimeout(300);ok(await p.inputValue('#q')==='A4988','final '+await p.inputValue('#q'));ok(await p.locator('#btnVozQ.oye').count()===0,'para solo');await p.screenshot({path:S+'/entrada-v2.png'});
await p.fill('#q','');
// tecnico
await p.click('#btnTecnico');await p.waitForTimeout(400);const T=p.getByLabel('Qué le pasa al equipo');console.log('tec',await T.count(),await T.isVisible().catch(()=>0));
await p.goto(U);await p.waitForTimeout(700);
// orden
await p.click('#btnMas');await p.click('#btnDictar');await p.waitForTimeout(600);const D=p.locator('textarea.dicta').first();const vis=()=>D.evaluate(e=>Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').get.call(e));
if(!await p.locator('.mic.oye').count())await p.locator('.dpanel .mic').click();
await p.evaluate(()=>__v.p('daño no'));ok(/daño no/.test(await vis()),'parcial en campo: '+await vis());ok(await D.evaluate(e=>e.value)==='','firme vacío');await p.evaluate(()=>__v.p('daño no prende medí veinticuatro volts'));ok(/24 V/.test(await vis()),'corrige '+await vis());await p.screenshot({path:S+'/entrada-v3.png'});
await p.evaluate(()=>{__v.f('Daño no prende.');__v.p('cambié el')});await p.waitForTimeout(300);ok(await vis()==='Daño no prende. cambié el','mezcla '+await vis());
await p.evaluate(()=>{__v.f(' Cambié el')});await p.waitForTimeout(300);const s=p.locator('.sugd button');console.log(await s.allTextContents());ok(await s.count()>0,'sugerencias');await s.first().click();ok(/cambié el (capacitor|regulador|sensor)/i.test(await vis()),'toca '+await vis());
await p.evaluate(()=>__v.p('equipo siete erre'));await p.locator('.dpanel .mic').click();await p.waitForTimeout(300);ok(/7R$/.test(await D.evaluate(e=>e.value)),'no pierde lo último: '+await vis());console.log(await s.allTextContents());await p.screenshot({path:S+'/entrada-v4.png'});
await p.locator('textarea.dicta').first().fill('');await p.locator('.dpanel .mic').click();await p.evaluate(()=>{__v.f('Equipo siete erre hache tour. Medí cinco a siete volts, cambié el a cuatro nueve ocho ocho.')});await p.waitForTimeout(300);console.log('DICHO',await vis());
// manuales
for(const [i,g] of ['cabezal','estrobo','humo'].entries()){await p.goto(U);await p.waitForTimeout(700);await p.locator('#atacar button').nth(i).click();await p.waitForTimeout(400);ok(await p.locator('.indice li').count()>=7,g+' índice '+await p.locator('.indice li').count());ok(await p.evaluate(()=>{const h=document.querySelector('.hoja');return h.scrollWidth<=h.clientWidth+1}),g+' ancho');await p.screenshot({path:S+'/v5'+g+'.png'});if(g==='humo'){await p.locator('.falla summary').first().click();await p.waitForTimeout(200);await p.screenshot({path:S+'/entrada-v6.png'});await p.locator('.indice button').nth(2).click();await p.waitForTimeout(900);await p.screenshot({path:S+'/entrada-v7.png'});await p.locator('.indice button').nth(3).evaluate(e=>e.click());await p.waitForTimeout(900);await p.screenshot({path:S+'/entrada-v7b.png'})}}
for(const id of ['eq-fulmine-48c','eq-jet-1500','srd-12vdc-sl-c','a4988']){await p.goto(U+'#'+id);await p.reload();await p.waitForTimeout(900);if(id!=='a4988')await p.click('.tab[data-k=resumen]');await p.waitForTimeout(200);await p.screenshot({path:S+'/v8'+id+'.png'});if(id.startsWith('eq')){await p.click('.tab[data-k=falla]');await p.waitForTimeout(200);ok(await p.locator('.panel:not([hidden]) .falla').count()>5,'fallas del equipo')}await p.locator('.panel:not([hidden]) .pasa .ant, .panel:not([hidden]) .pasa .sig').last().click();await p.waitForTimeout(200)}
await p.screenshot({path:S+'/entrada-v9.png'});
// bot
await p.goto(U);await p.waitForTimeout(700);await p.click('#irBot');for(const q of ['la maquina de humo prende pero no calienta','calienta pero no echa humo','como mido un termostato','como mido el calentador','el estrobo tiene una seccion apagada','fusible termico','que es fazer','los leds parpadean']){await p.locator('.bent input').fill(q);await p.keyboard.press('Enter');await p.waitForTimeout(250);console.log(q,'=>',(await p.locator('.bpie').evaluate(e=>e.parentElement.innerText)).split('\n').filter(Boolean).slice(-40).join(' / ').slice(0,10));}
const ti=await p.evaluate(()=>[...document.querySelectorAll('.herr h4,.herr .bot b')].map(e=>e.textContent).slice(-30));console.log(ti.join(' | '));await p.screenshot({path:S+'/entrada-v10.png'});
}catch(e){console.log('MAL',e.message.slice(0,500));mal++}
ok(!er.length,'sin errores '+er.slice(0,3).join(' || '));await b.close();process.exit(mal?1:0)})();
