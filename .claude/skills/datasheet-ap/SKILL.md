---
name: datasheet-ap
description: Agregar, traducir, corregir o actualizar piezas de la biblioteca HAZ AP (public/datasheets). Úsala cuando pidan una hoja de datos, buscar un componente, traducir un PDF, mejorar fichas o actualizar la página de datasheets.
---
# HAZ AP

Todo pasa por `python3 herramientas/biblioteca.py` (sin argumentos muestra la ayuda). Requiere `pip install pymupdf pillow numpy`.

## Pieza nueva
1. `agregar PIEZA...` busca en LCSC y deja `herramientas/trabajo/<id>/` con PDF, foto, `texto.txt` y `ficha.json`.
2. Completa `ficha.json` en español leyendo el PDF. Cada paso de `medir` es `{t: título, x: texto}`. Compara cada valor con el PDF; los de LCSC son solo una pista. Mira en `catalog.js` una ficha de la misma categoría para `diagrama`, `medir` y `sondas`. Si el PDF no da un dato, déjalo fuera; nunca lo inventes.
3. Mira `foto.jpg`: debe verse la pieza y su marcado. Borra de `_revisar` lo que ya esté hecho.
4. `integrar <id>`.

## Traducir
1. `pendientes <id>` escribe `pendientes.txt`. Escribe `es.txt` al lado con las mismas líneas `número|español`. No juntes ni corras renglones: cada número va en su lugar del PDF. En tablas, texto corto.
2. `traducir <id>` se niega a integrar si falta una línea o se pierde un valor. Revisa las cifras que señale.
   Si avisa que faltan rótulos verticales (ejes de gráficas): `python3 herramientas/traducir_pdf/ejes.py --ver ID` los cuenta y, sin `--ver`, los repone. Al traducir una unidad conserva µ y Ω: en el original pueden venir como símbolos raros (`\uf06d`, `\uf057`).
   Al integrar se revisa y corrige sola contra el original (`traducir_pdf/calidad.py`): fórmulas, valores, unidades, cuadritos, ejes, textos encimados, letra chica e inglés que quedó. Lo que imprima es lo que no pudo arreglar.
   - `calidad.py --ver ID` lista lo que queda, `--arregla ID` vuelve a corregir. `taller.py listo` lo hace con las hojas que cambiaron y se detiene si alguna empeora; si a ojo está bien, `calidad.py --nuevas --acepta`. Registro: `herramientas/calidad.json`.
   - Las frases que siempre se traducen igual van en `traducir_pdf/reglas.py` (`FIJAS`, `PAT`); lo que nunca se traduce, en `ENCAPS`. Así ya no salen en `pendientes.txt`.
3. Si un título sale cortado, escribe `cortos.json` (`{"texto original": "título corto"}`) junto a `es.txt` y repite `traducir`: vale solo para esa hoja.
4. Mira `hoja.png`: tablas, celdas y encabezados. Las comprobaciones no ven una frase bien escrita en la celda equivocada.

Los trozos de frase no se guardan en la memoria de traducción, porque en otra hoja cambian de sentido. `corrige_fragmentos.py --ver ID` lista los que quedaran en hojas viejas.

## Actualizar
`python3 herramientas/taller.py listo` revisa, prueba, arma y dice qué subir; los pasos están en `CLAUDE.md`. Las fotos de portada van en `minis-N.json` por orden de lista: súbelas junto con `catalog.json` e `index.html`, o la app sale sin fotos. En la página, busca con `porId`/`base()` y cambia fotos con `ponFoto`, nunca sobre una copia.

`biblioteca.py estado` lista lo que falta: traducciones, fotos, dibujos y guías.

## Equipos y bitácora
- `python3 herramientas/catalogo_equipos.py CARPETA` baja los modelos de Steelpro y arma las fichas de equipos (`auto: 1`); los de Premiata y los nombres del taller están en sus tablas. No edites a mano las fichas `auto`: se regeneran.
- La bitácora vive en la base de datos del Artifact, en `taller/datos/rep` (órdenes) y `taller/datos/inv` (cajón), no en el repositorio. Nunca copies esas órdenes ni nombres de personas aquí.
- «Mis equipos» (`montarEquipos` en `index.html`): un expediente por equipo en `taller/datos/eq` y el logo y datos del taller en `taller/datos/cfg/marca`. `reparte()` separa lo dictado por apartados y `cambiosDichos()` saca «cambié X por Y». Si subes la versión de la base local (`dsap-taller`), prueba que los datos de la versión anterior sigan ahí. Tampoco copies expedientes al repositorio.
- «Técnico» (`montarTecnico`): manda fotos, síntoma, fichas con `puntos`/`diagnostico`, guías y expediente a Claude con `sample.json`, y limpia la respuesta con `tecLimpio()`. `FALLAS` es la lista de fallas comunes que funciona sin Claude. No agregues códigos de error ni voltajes sin fuente. Al agregar una tarjeta llena `puntos` y `diagnostico`: es lo que el técnico lee.
- **Diagramas de conexión** (`DIAGRAMAS` en `index.html`): cada hilo es un texto `"Bloque.pata > Bloque.pata | pos/neg/sen/alt/bob | voltaje | qué medir"` y el dibujo se arma solo (`cxEstrellas` elige el centro, `cxDibujo` pinta). Nombres de bloque de hasta 10 letras. `r` o `c` dicen en qué fichas sale. Patas solo de la hoja; `base` dice de dónde salió y `ojo` el peligro. Los cables del expediente se dibujan con el mismo motor (`cxCables`).
- **Si falla** (`EFECTOS`): qué le pasa a la main, por tipo de pieza. Gana la primera regla que coincida con `"id categoría"`. Al agregar una pieza, mira que caiga en la regla correcta (LM317 no es LM324).
- Al actualizar el Artifact conserva las capacidades `downloads`, `db` (regla `taller`, solo quien edita), `assets`, `user`, `sample` (con `images`), `dictation` y `speech`: si declaras otras, van todas juntas.
- Dictado: `interpreta()` en `index.html` convierte lo hablado en campos sin internet (reglas en `REGLAS_V`, etapas en `ETAPAS`). En la app del teléfono no hay micrófono propio de la página: se usa el del teclado. Si cambias una regla, prueba frases reales antes de actualizar.
- `TERMINOS` (index.html) son los tecnicismos: `grupo|término|otros nombres con coma|qué es|en el taller`. Si un nombre coincide con un dato de la ficha, se explica solo en la pestaña Datos.
- `arreglaDicho` limpia lo dictado (unidades, repeticiones, nombres del taller). Los nombres que el dictado oye mal van en `TER_V`.
- En `es.txt` usa signos normales: los anchos chinos (`，：（）`) y `․` salen como cuadritos en el PDF. Si una celda junta varias condiciones con sus valores, deja el original para que no se desalineen.

## Buscador y sensores al revés

- `busca(q, todos)` en `index.html` acepta faltas de ortografía y nombres de taller. Los nombres viven en `APODOS` (`k` frases, `de` qué hojas entran, `pri` cuáles van primero). Si el usuario usa otra palabra para una pieza, agrégala ahí. Un número que no existe nunca se cambia en silencio: se avisa que es otro.
- La herramienta «¿Está al revés?» usa `diagrama.pines` de las hojas Hall con `tipo: fila3` y tres patas. Copia el orden de la hoja, nunca lo supongas: el 3144 es VCC, GND, OUT; el OH44E en SOT-23 dibujado aquí es VCC, OUT, GND.
- `biblioteca.py agregar` puede traer otra pieza parecida: compara el PDF y la foto antes de integrar.

## Arreglos dibujados (Mis equipos)

`AR_T` en `index.html` guarda las piezas que se pueden dibujar: dos lados con `[rótulo, función, dónde está]` y `ok`, los pares de patas que van juntas. Para agregar una pieza basta un renglón nuevo; si no hay hoja o medición que confirme el orden, deja `ok` fuera y la app solo comparará por nombre. Cada equipo guarda sus dibujos en `arreglos` (`antes` y `ahora` como textos "izquierda-derecha", porque la nube no acepta listas dentro de listas).

## Lienzo (dibujar con el dedo) y «Traducir» en el visor

- `abreLienzo({titulo, fondo, trazos, clave, alGuardar})` en `index.html`: editor a pantalla completa. Todo son objetos (`l` trazo, `s` recta, `f` flecha, `r` cuadro, `o` óvalo, `w` cable, `t` texto, `z` pieza). Los cables guardan a qué pata van (`a`, `b`) y siguen a la pieza. `lzLee` valida lo guardado.
- El dibujo se guarda como foto JPEG del equipo (`x.fotos`), con `tr` (trazos, para seguir editando) y `fb` (foto de fondo). La foto original nunca se cambia. Tope: 40 000 caracteres por dibujo y 110 000 por equipo; si se pasa queda solo la imagen.
- Pieza nueva: agrégala a `LZ_PZ`; si es de caja, sus patas salen del texto «Nombre: pata, pata».
- Traducir: `trPagina` saca los textos con su lugar, los manda a Claude y `trPon` los pone encima. Si se pierde una cifra deja el original. Las páginas sin texto se leen como imagen y salen debajo. El texto entra mientras Claude contesta (`trUna`), con tres pedidos a la vez (`trTurno`): primero lo que se ve, luego la página siguiente y, con «Todo», el resto. Lo que ya se sabe no se pide: `TR_G` es el glosario, solo términos completos y sin doble sentido, y `trMem` guarda lo ya traducido. Lo que pierde cifras se pide una segunda vez. Se guarda en `taller/datos/trad` (o en el navegador), por página y con la suma del texto original.
- Las hojas cuyo PDF tiene texto girado o encimado (s8550, b772, l9110s) pierden cifras con `traducir`: déjalas en inglés, se leen con el botón.

## La hoja del equipo (Mis equipos)

Cada equipo es una hoja tipo Word: `notas` es la lista de renglones **en el orden en que se ven** (no por fecha). Cada renglón lleva `sec` (apartado) y `k`:

- Texto (`HJ_T`): `""` párrafo, `n` paso numerado, `l` viñeta, `c` casilla, `h` subtítulo, `a` aviso. `ok` marca el paso hecho.
- Recursos (`HJ_OT`): `m` tabla (`cab`, `fil: [{c: []}]`), `f` foto (`r` = `foto.i`), `g` unir patas (`r` = id del arreglo), `d` componente (`r` = id de la ficha).

`eqLimpio` convierte lo guardado antes (`v` distinto de 2) y garantiza que cada foto y cada arreglo tenga su renglón. - `p` es un programa de Cautín (`n` nombre, `x` código, `res` último resultado, `ant` hasta 5 anteriores). `cauCarga` trae el lenguaje al usarlo y `cauHoja` le da el catálogo.

Un recurso nuevo se agrega en cuatro lugares: `HJ_OT` y `eqLimpio`, `cuerpo` (pantalla), `recursos` (menú y panel lateral, se toca o se arrastra) y `pdfEquipo` (PDF). `hjTexto` da su versión en texto para la búsqueda, el técnico y la bitácora. Las listas de pasos hechos están en `HJ_PL`; las de tarjetas salen del `diagnostico` de cada ficha.

Para no saturar la pantalla: arriba solo van los seis botones de siempre; lo demás entra por «Insertar», «⋯» o la barra del renglón que se está tocando.

La vista (letra chica, mediana o grande; fondo liso, cuadrícula o puntos) es de cada aparato (`dsap-hj`), no del equipo.

## El editor de diagramas

`abreLienzo` guarda objetos: `z` pieza, `w` cable, `t` texto y figuras. Las piezas nuevas llevan `e: 2` (patas sobre la cuadrícula de 20); las que no lo llevan son de la versión anterior y se dibujan con sus medidas viejas: no las conviertas. Una pieza nueva va en `LZ_PZ` (nombre, texto, tipo), en `LZ_CAT` (grupo del panel), y si no es de caja, en `lzForma` (patas) y `lzPinta` (símbolo). Los integrados del catálogo salen solos de `diagrama.pines` (`lzFicha`). `lzMejor` traza los cables sin encimarlos y `lzLista` saca la tabla de conexiones y piezas.

**Probar un circuito:** `simCorre(D, st)` resuelve corriente directa estable (Newton, sin tiempo) sobre los mismos objetos del editor y devuelve avisos (`av`), supuestos (`sup`), lo que no simula (`no`), piezas, luz y voltajes por red. Una pieza nueva de `LZ_PZ` necesita su caso en `simCorre` o sale como «no simulada». Lo que el motor supone se dice siempre en pantalla. Los ejemplos van en `LZ_EJ`; revisa que cada uno abra con el resultado que promete.

**Bot de electrónica:** `botResponde(q, ctx)` contesta sin internet con fichas, `FALLAS`, `BOT_MIDE`, `TERMINOS`, `DIAGRAMAS`, reemplazos y cuentas. Si no hay dato, dice que no lo tiene: nunca completes valores. Las palabras de síntoma se afinan en `k` de `FALLAS`; las fuentes van en `f: [[nombre, url]]`. La guía de medir usa los `rieles` de la tarjeta y guarda en `dsap_rieles`, igual que «¿Dónde se pierde el voltaje?».

**Plantillas de equipos:** `PL_EQ` en `index.html` (bloques `[apartado, tipo, contenido]`). Solo conocimiento general, nunca datos de un equipo o cliente. Un dibujo que viene de plantilla lleva `plan: true` («Así debe ir») hasta que alguien confirma que lo conectó; no lo muestres como hecho.

## Tarjetas: puntos, vistas y árbol de voltajes

Cada tarjeta del catálogo debe llevar, además de su foto y `diagnostico`:

- `puntos`: `{x, y, t, d, z, ref?, f?}`. `x`/`y` en % de la foto, comprobados dibujándolos encima. `z` es la zona: `E` energía, `C` cerebro, `M` motores, `S` sensores, `X` conectores y otros. `f` es la imagen si el punto no va en la foto principal.
- `vistas`: `{"img/…": "Frente", "img/…-atras.jpg": "Atrás"}` cuando hay más de una cara.
- `rieles`: árbol de voltajes para «¿Dónde se pierde el voltaje?», en el orden en que pasa la electricidad: `{id, n, de?, pr?, min, max, w, p, va, f, nota?, sin?}`. `de` es el id del riel del que sale; `pr: 1` si ese enlace es una deducción; `w` dónde poner las puntas; `p` el índice en `puntos`; `va` qué alimenta; `f` qué revisar; `sin: 1` si no se mide en ohmios.

No inventes voltajes: salen del rótulo de la placa, de la hoja del chip o de una medida hecha. Lo deducido se marca con `pr` y se dice «probable».

## Almacén de 1 GB (assets del Artifact)

La página admite 256 MB y 511 archivos; sus assets, 1 GB y 5,000 (ahí también van las fotos de los equipos). `herramientas/nube.json` dice qué PDF ya están: la página los pide a `/_blob/<id>` y, si no llegan, usa el archivo normal.

1. `biblioteca.py nube CARPETA` prepara los que faltan, aligerados sin pérdida y en grupos. Sube cada grupo con `upload_asset`.
2. `biblioteca.py nubado CARPETA LISTA`: LISTA es la transcripción `.jsonl` de la sesión (ya trae las respuestas) o la de `list_assets` guardada.
   Si solo cambiaron PDF que ya estaban arriba, `taller.py listo` lo detecta y prepara nada más esos (`--cambiados`).
3. `armar` ya no los mete en la página y lista los que se quitan (`null` en `CARPETA.files.json`, van en `remove`). La persona confirmó que los PDF del almacén le abren. Nunca borres un asset que esté en `nube.json`: esa es la única copia que sirve la página (la otra vive en el repositorio).

## Ficha en PDF

`pdfFicha(h)` en `index.html` arma la «Ficha resumen» al momento con el catálogo: foto, datos, patas, medición. No hay que generar nada al agregar una pieza. Los `ficha/*.pdf` viejos solo se abren si no se puede cargar jsPDF.

## Manuales por tipo de equipo y dictado en vivo

- `FAM` une cada familia (cabeza, estrobo, humo) con sus `tipoEquipo`, su guía de `SISTEMAS` y sus `FALLAS` (`t`: "c", "l", "h"; las compartidas, en `FALLA_T`). Un equipo nuevo del catálogo entra solo por su `tipoEquipo`. No edites a mano las fichas `auto:1`.
- `abrirGuia` arma el manual con índice; `numera()` pone los números. Los números van en `data-n`, no en el texto.
- `PROVEEDORES`: fábricas con modelos parecidos y enlace. Siempre «parecido», nunca «fabricante de», salvo prueba.  La familia `f: "tarjeta"` es para mains, pantallas y fuentes de repuesto; salen también en la guía `adaptar`.
- `enVivo(campo)`: lo provisional del dictado se ve dentro del campo, pero `campo.value` devuelve solo lo firme. `sugDic(campo, alPoner)` pone las palabras para tocar; frases en `FRASES_V`. Para guardar o mandar usa `vozPara(true)`, así no se pierde lo último.
- La entrada animada (`#intro`) sale una vez por visita y no aparece con enlaces directos ni con movimiento reducido.
