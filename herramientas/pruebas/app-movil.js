const {chromium}=require('playwright');const S=process.argv[2];(async()=>{const b=await chromium.launch();const x=await b.newContext({viewport:{width:390,height:1100}});const p=await x.newPage();p.setDefaultNavigationTimeout(45000),p.setDefaultTimeout(6000);const er=[];p.on('pageerror',e=>er.push(e.message));
await p.goto('http://localhost:8123/',{timeout:8000});await p.waitForTimeout(1500);
await p.evaluate(()=>[...document.querySelectorAll('#modos button')].find(b=>b.textContent.startsWith('Herramientas')).click());await p.getByRole('button',{name:'Abrir herramienta: Buscador'}).click();
await p.selectOption('.herr select >> nth=0','irfz44n');await p.fill('.hrej input >> nth=0','24');await p.fill('.hrej input >> nth=1','5');await p.waitForTimeout(400);await p.screenshot({path:S+'/app-movil-r1.png'});
console.log('ov',await p.evaluate(()=>document.documentElement.scrollWidth));
await p.goto('http://localhost:8123/?a#main-premiata-macchia2r',{timeout:8000});await p.waitForTimeout(1200);console.log('pestaña',await p.locator('[role=tab][aria-selected=true]').allInnerTexts());await p.screenshot({path:S+'/app-movil-r0.png'});await p.getByText('Guía paso a paso para esta falla').click();await p.waitForTimeout(500);await p.screenshot({path:S+'/app-movil-r2.png'});
await p.goto('http://localhost:8123/?b#bc557',{timeout:8000});await p.waitForTimeout(1000);console.log((await p.innerText('.lreemp')));
const r=await p.evaluate(async()=>{await navigator.serviceWorker.ready;const r=await fetch('pdf/bc557.pdf');return (await r.arrayBuffer()).byteLength});
await p.waitForTimeout(800);await x.setOffline(true);await p.goto('http://localhost:8123/?c#bc557',{timeout:8000});await p.waitForTimeout(1200);
console.log('sin red:',await p.locator('#rejilla .tarjeta').count(),r,await p.evaluate(async()=>(await (await fetch('pdf/bc557.pdf',{headers:{Range:'bytes=0-9'}})).arrayBuffer()).byteLength),await p.evaluate(()=>fetch('pdf/l293d.pdf').then(r=>'ok',()=>'no guardado')));
console.log(er);await b.close()})()
