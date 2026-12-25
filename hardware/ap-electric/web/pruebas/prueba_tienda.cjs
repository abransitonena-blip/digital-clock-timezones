// Pruebas en navegador (Playwright) de la tienda (index.html) y de la administración (equipo.html).
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const base = 'file://' + path.resolve(__dirname, '..') + '/';
let fallas = 0;
const ok = (c, m) => { if (!c) { console.log('  falla: ' + m); fallas++; } };
const stub = `(function(){const st=window.__inicial||{},subs=[];
 const mk=p=>({get:async()=>({exists:p in st,data:()=>st[p],id:p.split('/').pop()}),set:async d=>{st[p]=JSON.parse(JSON.stringify(d));fire()},
  update:async d=>{if(!(p in st))throw{code:'invalid_argument'};st[p]=Object.assign({},st[p],JSON.parse(JSON.stringify(d)));fire()},
  onSnapshot:f=>{subs.push([p,f]);setTimeout(fire,0);return()=>{}}});
 function fire(){subs.forEach(([p,f])=>{if(p.split('/').length==2)f({exists:p in st,data:()=>st[p],id:p.split('/')[1]});else f({docs:Object.keys(st).filter(k=>k.startsWith(p+'/')).map(k=>({id:k.split('/')[1],data:()=>st[k]}))})})}
 const db={collection:c=>({doc:i=>mk(c+'/'+i),onSnapshot:f=>{subs.push([c,f]);setTimeout(fire,0);return()=>{}}})};
 window.claude={use:async n=>n=='user'?{canEdit:()=>window.__team===true,id:async()=>'u1',isOwner:()=>false,profiles:async()=>({})}:n=='db'?db:null};window.__store=st})();`;

(async () => {
  let b; try { b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }); } catch (e) { b = await chromium.launch(); }
  const errs = [], abiertas = [];
  const nueva = async (init, vp, vitrina) => { const c = await b.newContext({ viewport: vp || { width: 1200, height: 900 } }), p = await c.newPage(); p.setDefaultTimeout(5000); p.on('pageerror', e => errs.push(String(e))); if (!vitrina) await p.addInitScript("window.AP_MOSTRAR_TODO=true;"); if (init) await p.addInitScript(init); abiertas.push(c); return p; };
  const ir = async (p, h) => { await p.evaluate(x => { location.hash = x; }, h); await p.waitForTimeout(120); };
  const llena = async (p) => { await p.fill('#pNombre', 'Ana'); await p.fill('#pContacto', 'x@y.mx'); await p.check('#pAcepto'); };

  const sinBase = async () => {
    const p = await nueva(); await p.goto(base + 'index.html'); await p.waitForTimeout(200);
    const n = await p.evaluate(() => AP_CATALOGO.length);
    ok(await p.$$eval('#lista .prod', e => e.length) === n && n >= 12, 'catálogo completo');
    ok(await p.evaluate(() => AP_CATALOGO.every(x => x.van.every(v => AP_CATALOGO.some(y => y.id === v)) && x.sirve.length && x.incluye.length && x.datos.length)), 'cada producto tiene su información y sus relacionados existen');
    ok(!/\$\s?\d/.test(await p.innerText('#lista')), 'sin precio definido no aparece ningún precio');
    ok(await p.$$eval('#v-inicio img', es => Promise.all(es.map(i => { i.loading = 'eager'; return i.complete ? i.naturalWidth > 0 : new Promise(r => { i.onload = () => r(true); i.onerror = () => r(false); }); }))).then(a => a.every(Boolean)), 'todas las fotos cargan');
    const fotos = await p.evaluate(() => AP_CATALOGO.flatMap(x => x.foto ? [x.foto] : x.fotos.map(f => 'img/tienda/' + f + '.jpg'))); fotos.forEach(f => ok(fs.existsSync(path.join(__dirname, '..', f)), 'falta la foto ' + f));
    await p.click('#filtros button[data-l=luz]'); ok(await p.$$eval('#lista .prod', e => e.map(x => x.dataset.id).join()) === 'led8', 'filtro Luz');
    await p.fill('#busca', 'presión'); await p.waitForTimeout(80); ok((await p.$$eval('#lista .prod', e => e.map(x => x.dataset.id))).includes('ai8'), 'buscar «presión» encuentra el AI8');
    await p.fill('#busca', 'PRESION'); await p.waitForTimeout(80); ok((await p.$$eval('#lista .prod', e => e.map(x => x.dataset.id))).includes('ai8'), 'buscar sin acentos ni mayúsculas');
    await p.fill('#busca', 'zzzz'); await p.waitForTimeout(80); ok((await p.innerText('#lista')).includes('No encontramos') && await p.$$eval('#lista a[href="#p-a-medida"]', e => e.length) === 1, 'sin resultados ofrece contar el caso');
    await p.click('#lista a[href="#p-a-medida"]'); await p.waitForTimeout(150); ok(await p.isVisible('#v-producto') && !(await p.isVisible('#v-inicio')), 'abre la ficha');
    await ir(p, 'p-home'); ok(await p.innerText('#ficha h1') === 'AP Home' && (await p.innerText('#ficha')).includes('127 V'), 'ficha de AP Home con su límite');
    await p.click('.minis button:nth-child(2)'); ok((await p.getAttribute('.fotos > img', 'src')).includes('home_abierto'), 'la segunda foto cambia la grande');
    await ir(p, 'p-rl4'); const cx = await p.innerText('#ficha'); ok(cx.includes('Cómo se conecta') && cx.includes('SIGUE') && cx.includes('NA, C y NC') && !cx.includes('12 a 30 V. Cada módulo'), 'la RL4 explica sus conexiones y pide 24 V');
    ok(await p.evaluate(async () => { const f = ['img/cadena.svg'].concat(...AP_CATALOGO.map(c => (c.fotos || []).map(n => 'img/tienda/' + n + '.jpg'))); return (await Promise.all(f.map(u => new Promise(r => { const i = new Image(); i.onload = () => r(true); i.onerror = () => r(false); i.src = u; })))).every(Boolean); }), 'todas las fotos del catálogo existen');
    await ir(p, 'p-home');
    await p.click('#ficha .cant button:last-child'); await p.click('#ficha .comprar .btn'); ok(await p.innerText('#nCarro') === '2' && await p.isVisible('#avisoF'), 'agregar 2 al carrito');
    await ir(p, 'productos'); await p.click('.prod[data-id=in16] .btn'); ok(await p.innerText('#nCarro') === '3', 'agregar desde la lista');
    await ir(p, 'p-ai8'); await p.fill('#busca', 'letrero'); await p.keyboard.press('Enter'); await p.waitForTimeout(200); ok(await p.isVisible('#lista') && await p.$$eval('#lista .prod', e => e.map(x => x.dataset.id).join()) === 'led8', 'buscar desde una ficha lleva a los resultados');
    await p.reload(); await p.waitForTimeout(150); ok(await p.innerText('#nCarro') === '3', 'el carrito se conserva al recargar');
    await ir(p, 'carrito'); ok(await p.$$eval('#lineas .lin', e => e.length) === 2 && (await p.innerText('#total')) === 'Por definir', 'carrito con dos productos y total por definir');
    await p.click('#bEnviar'); ok(await p.isVisible('#eNombre') && await p.isVisible('#eContacto') && await p.isVisible('#eAcepto') && await p.evaluate(() => document.activeElement.id) === 'pNombre', 'pide lo que falta y enfoca el primer campo');
    await p.fill('#pNombre', 'Ana'); await p.fill('#pContacto', '123'); await p.check('#pAcepto'); await p.click('#bEnviar'); ok(await p.isVisible('#eContacto'), 'rechaza un teléfono incompleto');
    await p.fill('#pContacto', '55 1234 5678'); await p.click('#bEnviar'); await p.waitForTimeout(150);
    ok((await p.innerText('#pEstado')).includes('NO se envió') && !/AP-\d{6}-/.test(await p.innerText('#v-carrito')), 'sin base avisa que NO se envió y no da folio');
    ok(await p.innerText('#nCarro') === '3' && await p.inputValue('#pNombre') === 'Ana', 'sin enviar no se pierde nada');
    ok(await p.evaluate(() => !Object.values(localStorage).some(v => /Ana|5678/.test(v))), 'el contacto no se guarda en el navegador');
    await p.click('#lineas .quitar'); ok(await p.$$eval('#lineas .lin', e => e.length) === 1, 'quitar del carrito');
    for (const [a, d] of [['solicitud', 'carrito'], ['catalogo', 'inicio']]) { await ir(p, a); ok(await p.isVisible('#v-' + d), 'enlace anterior #' + a); }
    await p.goto(base + 'index.html#materiales'); await p.waitForTimeout(400); ok(p.url().includes('ingenieria.html#materiales'), 'los enlaces técnicos anteriores llevan a ingeniería');
  };

  // lo que ve el público: solo los dos PLC; lo archivado no se lista, no se abre ni se busca, pero conserva su nombre en pedidos viejos
  const vitrina = async () => {
    const p = await nueva('window.__inicial={"solicitudes/u1":{pedidos:[{folio:"AP-V",fecha:"2026-01-01",items:[{id:"home",cant:1}]}]}};try{localStorage.setItem("apCarrito",JSON.stringify({home:2,"plc-fuerza":1}))}catch(e){}' + stub, null, true); await p.goto(base + 'index.html'); await p.waitForTimeout(400);
    const ids = () => p.$$eval('#lista .prod', e => e.map(x => x.dataset.id).join());
    ok(await ids() === 'plc-cerebro,plc-fuerza' && !(await p.isVisible('#filtros')), 'vitrina: solo Cerebro y Fuerza, sin filtros'); ok(await p.innerText('#nCarro') === '1', 'vitrina: el carrito suelta lo archivado');
    ok(!/AP Home|Rack|LED8/.test(await p.innerText('#v-inicio')), 'vitrina: la portada no nombra lo archivado');
    ok(await p.$$eval('#v-inicio img', es => Promise.all(es.map(i => { i.loading = 'eager'; return i.complete ? i.naturalWidth > 0 : new Promise(r => { i.onload = () => r(true); i.onerror = () => r(false); }); }))).then(a => a.every(Boolean)), 'vitrina: todas las fotos cargan');
    ok((await p.innerText('#pantalla')).includes('datos simulados'), 'vitrina: las pantallas avisan que son simuladas');
    await p.fill('#busca', 'disipador'); await p.waitForTimeout(80); ok(await ids() === 'plc-fuerza', 'vitrina: buscar'); await p.fill('#busca', 'letrero'); await p.waitForTimeout(80); ok(await ids() === '', 'vitrina: buscar no enseña lo archivado');
    await ir(p, 'p-home'); ok(await p.isVisible('#v-inicio'), 'vitrina: una liga vieja lleva al inicio'); await ir(p, 'p-a-medida'); ok(await p.isVisible('#v-producto'), 'vitrina: se puede contar un caso');
    for (const [i, t] of [['plc-cerebro', '10 a 30 V'], ['plc-fuerza', 'contactor']]) { await ir(p, 'p-' + i); const x = await p.innerText('#ficha'); ok(x.includes(t) && x.includes('SIGUE') && await p.getAttribute('#ficha .cadena', 'src') === 'img/cerebro_fuerza.svg', 'vitrina: ficha ' + i); }
    await ir(p, 'pedidos'); ok((await p.innerText('#mios')).includes('AP Home'), 'vitrina: un pedido viejo conserva el nombre');
    for (const w of [390, 320]) for (const h of ['', 'p-plc-fuerza']) { await p.setViewportSize({ width: w, height: 844 }); await ir(p, h); ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'vitrina: sin desplazamiento horizontal ' + h + ' ' + w); }
    await p.setViewportSize({ width: 390, height: 844 }); await ir(p, ''); const alto = await p.evaluate(() => document.documentElement.scrollHeight); ok(alto < 12000, 'la portada en teléfono es corta: ' + alto + ' px');
    ok(await p.evaluate(() => [...document.querySelectorAll('a[href^="#p-"]')].every(a => __tienda.catalogo.some(c => '#p-' + c.id === a.getAttribute('href')))), 'vitrina: ninguna liga lleva a algo archivado');
  };

  const conBase = async () => {
    const p = await nueva('window.__inicial={"solicitudes/u1":{pedidos:[{folio:"AP-VIEJO",tipo:"Cotización",fecha:"2026-01-01",items:[{id:"ap-uno",cant:1}]}]},"solicitudes/evil":{pedidos:"basura"},"tienda/plc-c24":{precio:5000,estado:"venta"},"tienda/capacitacion":{precio:900,estado:"venta"},"tienda/in16":{estado:"pausa"},"tienda/home":{precio:"<b>x",estado:7}};window.__team=true;' + stub);
    await p.goto(base + 'index.html'); await p.waitForTimeout(400);
    ok((await p.innerText('.prod[data-id=plc-c24]')).includes('$5,000') && (await p.innerText('.prod[data-id=plc-c24] .sello')) === 'Preventa', 'el precio aparece, pero sin sus pruebas no puede estar «Disponible»');
    ok(await p.$eval('.prod[data-id=in16] .btn', e => e.disabled), 'en pausa no se puede pedir'); ok((await p.innerText('.prod[data-id=home]')).includes('Precio por definir'), 'un precio malformado se ignora');
    ok(await p.isVisible('#aEquipo'), 'quien administra ve el enlace');
    await p.click('.prod[data-id=capacitacion] .btn'); await ir(p, 'carrito'); ok(await p.innerText('#total') === '$900 MXN', 'total cuando todo tiene precio');
    await llena(p); await p.evaluate(() => { const f = document.getElementById('formPedido'); f.requestSubmit(); f.requestSubmit(); }); await p.waitForTimeout(400);
    const ps = await p.evaluate(() => window.__store['solicitudes/u1'].pedidos); ok(ps.length === 2 && ps[0].folio === 'AP-VIEJO', 'doble envío = un pedido, y conserva los anteriores');
    ok(ps[1].items[0].precio === 900 && ps[1].total === 900, 'guarda el precio que vio el cliente'); ok(/AP-\d{6}-[A-Z0-9]{6}/.test(await p.innerText('#listo')) && (await p.innerText('#listo')).includes('No se cobró nada'), 'confirmación con folio');
    ok(await p.innerText('#nCarro') === '0', 'el carrito queda vacío');
    await ir(p, 'pedidos'); ok(await p.$$eval('#mios .ped', e => e.length) === 2 && (await p.innerText('#mios')).includes('AP UNO'), 'mis pedidos muestra también los anteriores');
    await p.evaluate(f => { window.__store['confirmaciones/u1'] = { [f]: { estado: 'Respondida', nota: 'Hola <i>Ana</i>' } }; window.claude.use('db').then(d => d.collection('confirmaciones').doc('zz').set({})); }, ps[1].folio); await p.waitForTimeout(200);
    ok((await p.innerText('#mios')).includes('Hola <i>Ana</i>'), 'el cliente ve la respuesta como texto');
    await p.click('#mios .ped:last-child .quitar'); ok((await p.innerText('#mios .ped:last-child .quitar')).includes('Confirmar'), 'borrar pide confirmación'); await p.click('#mios .ped:last-child .quitar'); await p.waitForTimeout(150);
    ok(await p.evaluate(() => window.__store['solicitudes/u1'].pedidos.length) === 1, 'borra solo ese pedido');
    await p.evaluate(() => { window.__store['solicitudes/u1'].pedidos = Array.from({ length: 20 }, (_, i) => ({ folio: 'F' + i, items: [] })); return window.claude.use('db').then(d => d.collection('x').doc('y').set({})); }); await p.waitForTimeout(150);
    await ir(p, 'p-ai8'); await p.click('#ficha .comprar .btn'); await ir(p, 'carrito'); await llena(p); await p.click('#bEnviar'); await p.waitForTimeout(200);
    ok((await p.innerText('#pEstado')).includes('20') && await p.evaluate(() => window.__store['solicitudes/u1'].pedidos.length) === 20, 'en el límite de 20 avisa y no borra nada');
  };

  const falla = async () => {   // si no se pueden leer los pedidos anteriores no se debe escribir: se borrarían
    const p = await nueva(stub + "(function(){var u=window.claude.use;window.claude.use=async function(n){var d=await u(n);if(n!=='db')return d;return{collection:c=>({doc:i=>Object.assign({},d.collection(c).doc(i),c==='solicitudes'?{onSnapshot:(f,e)=>{setTimeout(()=>e({code:'unavailable'}),20)}}:{}),onSnapshot:d.collection(c).onSnapshot})}}})();");
    await p.goto(base + 'index.html#p-ai8'); await p.waitForTimeout(300); await p.click('#ficha .comprar .btn'); await ir(p, 'carrito'); await llena(p); await p.click('#bEnviar'); await p.waitForTimeout(150);
    ok((await p.innerText('#pEstado')).includes('NO se envió') && await p.evaluate(() => !window.__store['solicitudes/u1']), 'si no se leen los pedidos anteriores no se escribe encima');
  };

  const equipo = async () => {
    const ini = 'window.__inicial={"solicitudes/u2":{pedidos:[{folio:"AP-1",tipo:"Cotización",fecha:"2026-01-02",nombre:"Ana",contacto:"x@y.mx",items:[{id:"home",cant:2}],msg:"<img src=x onerror=window.__xss=1>"}]},"solicitudes/evil":{pedidos:"basura"},"proveedores/a":{nombre:"LCSC",categoria:"Componentes",estado:"Verificado",linea:"Todas las líneas"}};';
    const p = await nueva(ini + 'window.__team=true;' + stub); await p.goto(base + 'equipo.html'); await p.waitForTimeout(400);
    ok(await p.$$eval('#pedidosL .ped', e => e.length) === 1 && (await p.innerText('#pedidosL')).includes('2 × AP Home'), 'equipo: ve el pedido aunque haya un documento malformado'); ok(!(await p.evaluate(() => window.__xss)), 'equipo: el texto del cliente no se ejecuta');
    await p.selectOption('#es0', 'Respondida'); await p.fill('#no0', 'Te escribimos hoy'); await p.click('#pedidosL .btn'); await p.waitForTimeout(200);
    ok(await p.evaluate(() => { const c = window.__store['confirmaciones/u2']['AP-1']; return c.estado === 'Respondida' && c.nota === 'Te escribimos hoy'; }), 'equipo: responde un pedido');
    ok(await p.$eval('#di_plc-c24 option[value=venta]', e => e.disabled) && await p.$eval('#di_home option[value=venta]', e => e.disabled) && !(await p.$eval('#di_capacitacion option[value=venta]', e => e.disabled)), 'equipo: «En venta» bloqueado sin pruebas; los servicios sí');
    await p.fill('#pr_home', '1500'); await p.click('[data-id=home] .btn'); await p.waitForTimeout(150); ok(await p.evaluate(() => window.__store['tienda/home'].precio) === 1500, 'equipo: guarda el precio');
    await p.selectOption('#di_capacitacion', 'venta'); await p.click('[data-id=capacitacion] .btn'); await p.waitForTimeout(150); ok(await p.evaluate(() => window.__store['tienda/capacitacion'].estado) === 'venta', 'equipo: pone un servicio en venta');
    ok(await p.$$eval('#filas tr', e => e.length) === 1 && (await p.innerText('#filas')).includes('LCSC') && !(await p.$eval('#btnNuevo', e => e.hidden)), 'equipo: proveedores');
    const v = await nueva(ini + stub); await v.goto(base + 'equipo.html'); await v.waitForTimeout(300); ok(!(await v.isVisible('#adentro')) && (await v.innerText('#puerta')).includes('Solo quien administra'), 'equipo: un visitante no entra');
    await p.setViewportSize({ width: 390, height: 800 }); await p.waitForTimeout(100); ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'equipo: móvil sin desplazamiento horizontal');
  };

  const movil = async () => {
    const p = await nueva(null, { width: 390, height: 844 }); await p.goto(base + 'index.html'); await p.waitForTimeout(300);
    for (const h of ['', 'p-plc-c24', 'carrito', 'pedidos']) {
      if (h === 'carrito') await p.click('#ficha .comprar .btn'); await ir(p, h);
      for (const w of [390, 320]) { await p.setViewportSize({ width: w, height: 844 }); ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'sin desplazamiento horizontal en #' + h + ' a ' + w); }
      ok(await p.evaluate(() => { const i = [...document.querySelectorAll('[id]')].map(e => e.id); return i.length === new Set(i).size && [...document.querySelectorAll('a[href^="#"]')].every(a => { const x = a.getAttribute('href').slice(1); return x.startsWith('p-') ? AP_CATALOGO.some(c => 'p-' + c.id === x) : ['carrito', 'pedidos', 'casa', 'industria', 'luz', 'servicios'].includes(x) || document.getElementById(x); }); }), 'ids únicos y enlaces vivos en #' + h);
      ok(await p.evaluate(() => [...document.querySelectorAll('main button, main a.btn, header a, header button, main select')].filter(e => e.offsetParent).every(e => e.getBoundingClientRect().height >= 40)), 'botones de al menos 40 px en #' + h);
      const cb = await p.evaluate(() => { const L = c => { const v = c.match(/[\d.]+/g).slice(0, 3).map(x => { x /= 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
        const mal = []; for (const t of ['light', 'dark']) { document.documentElement.setAttribute('data-theme', t); document.querySelectorAll('main p, main span, main a, main button, main b, main h1, main h2, main h3, main h4, main td, main th, main label').forEach(e => { if (!e.offsetParent || !e.textContent.trim() || e.disabled || e.closest('.hero')) return; let f = e, bg; while (f && /rgba\(0, 0, 0, 0\)|transparent/.test(bg = getComputedStyle(f).backgroundColor)) f = f.parentElement; const a = L(getComputedStyle(e).color), z = L(bg), r = (Math.max(a, z) + .05) / (Math.min(a, z) + .05); if (r < 4.5) mal.push(t + ' ' + r.toFixed(1) + ' ' + e.textContent.trim().slice(0, 30)); }); } document.documentElement.removeAttribute('data-theme'); return mal; });
      ok(!cb.length, 'contraste en #' + h + ': ' + cb.slice(0, 3).join(' | '));
    }
  };

  await Promise.all([sinBase, vitrina, conBase, falla, equipo, movil].map(f => f().catch(e => { ok(false, f.name + ' se detuvo: ' + String(e).split('\n')[0]); })));
  ok(errs.length === 0, 'errores de página: ' + errs.slice(0, 3).join(' | '));
  await b.close(); console.log(fallas ? 'Tienda: ' + fallas + ' fallas' : 'Tienda: todo bien'); process.exit(fallas ? 1 : 0);
})();
