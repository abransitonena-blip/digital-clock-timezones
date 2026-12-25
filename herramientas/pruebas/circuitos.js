const {chromium}=require('playwright');const S=process.argv[2];let mal=0;const ok=(c,n)=>{if(!c)mal=1;console.log(c?'ok  ':'MAL ',n)};
(async()=>{const b=await chromium.launch(),er=[];const c=await b.newContext({viewport:{width:390,height:844},serviceWorkers:'block',acceptDownloads:true});const p=await c.newPage();p.on('pageerror',e=>er.push(e.message));p.setDefaultTimeout(8000);await p.goto('http://localhost:8123/');await p.waitForTimeout(1200);
const abre=async()=>{await p.getByText('Probador de circuitos',{exact:true}).first().click();await p.waitForTimeout(500)};
await p.evaluate(()=>[...document.querySelectorAll('#modos button')].find(b=>/Herramientas/.test(b.textContent)).click());await p.waitForTimeout(400);await abre();ok(await p.locator('.cirs button').count()===10,'10 ejemplos');await p.screenshot({path:S+'/circuitos-s_lista.png'});
const n=await p.locator('.cirs button').count();
for(let i=0;i<n;i++){await p.locator('.cirs button').nth(i).click();await p.waitForTimeout(500);const t=await p.locator('.lzsim').innerText();console.log('---',i,t.replace(/\n+/g,' | ').slice(0,420));ok(await p.locator('.lzsim').isVisible(),'prueba '+i);await p.screenshot({path:S+'/s_'+i+'.png'});await p.evaluate(()=>{const d=document.querySelector('dialog.lz');[...d.querySelectorAll('header button')][0].click()});await p.waitForTimeout(300);const q=p.locator('dialog button',{hasText:/salir|descartar|sin guardar/i});if(await q.count())await q.first().click();await p.waitForTimeout(200);ok(!await p.locator('dialog.lz').count(),'cierra '+i)}
// tocar interruptor, leer cable, salir a editar, guardar
await p.locator('.cirs button').first().click();await p.waitForTimeout(500);const a=await p.locator('.lzsim').innerText();
const r=await p.locator('dialog.lz canvas').boundingBox();const sc=await p.evaluate(()=>0);
const W=700,H=640;const z=Math.min(r.width/W,r.height/H);const ox=(r.width-W*z)/2,oy=(r.height-H*z)/2;const toca=async(x,y)=>{await p.mouse.click(r.x+ox+x*z,r.y+oy+y*z);await p.waitForTimeout(250)};
await toca(280,200);const d2=await p.locator('.lzsim').innerText();ok(a!==d2,'el interruptor cambia: '+d2.replace(/\n+/g,' | ').slice(0,140));await p.screenshot({path:S+'/circuitos-s_int.png'});await toca(280,200);await toca(380,200);console.log('fila:',await p.locator('dialog.lz .lzay').first().innerText());
await p.locator('dialog.lz button',{hasText:/^Probar$/}).click();await p.waitForTimeout(200);ok(!await p.locator('.lzsim').isVisible(),'vuelve a editar');
await p.locator('dialog.lz button',{hasText:/^Guardar$/}).click();await p.waitForTimeout(800);ok(await p.locator('.cirm').count()===1,'guardado');await p.screenshot({path:S+'/circuitos-s_mio.png'});
const [dl]=await Promise.all([p.waitForEvent('download'),p.locator('.cirm button',{hasText:'Descargar'}).click()]).catch(()=>[null]);ok(dl,'descarga '+(dl&&dl.suggestedFilename()));
const w=await p.evaluate(()=>document.documentElement.scrollWidth);ok(w<=390,'ancho '+w);
ok(!er.length,'sin errores '+er.join('|'));await b.close();process.exit(mal)})().catch(e=>{console.log('MAL',String(e).slice(0,500));process.exit(1)})
