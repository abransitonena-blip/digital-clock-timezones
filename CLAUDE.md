# HAZ AP y Cautín

App del taller de iluminación (antes DATASHEET AP). Incluye hojas de datos en español para reparar cabezas móviles (`public/datasheets`) y el lenguaje de programación Cautín (`public/cautin`). Página estática, sin compilador. Todo texto que ve la persona va en español sencillo.

**No leas archivos enteros.** `index.html` pesa más de 850 KB y `catalog.js` casi 1 MB. Usa:

```
python3 herramientas/taller.py mapa TEXTO     dónde está cada función
python3 herramientas/taller.py ver NOMBRE     su código
python3 herramientas/taller.py prueba [X]     pruebas (sin nombre, todas: unos 3 minutos)
python3 herramientas/taller.py listo          revisa, prueba, arma y da la lista exacta para subir
```

## Dónde está qué
- `public/datasheets/index.html`: toda la app. `catalog.js`: fichas (se edita con `biblioteca.py` o Python, nunca a mano). `cautin.js`: se genera, no se edita.
- `public/cautin/`: `cautin.js` (leer y armar), `motor.js` (correr), `arduino.js`, `pantalla.js`, `ejemplos.js`, `index.html` (editor y manual).
- `herramientas/biblioteca.py`: piezas, fotos y traducciones. Los pasos están en la guía `datasheet-ap` (`.claude/skills/datasheet-ap/SKILL.md`); lee solo el apartado que toque.
- `public/datasheets/librerias.json` y `man/`: canales, menús y manuales oficiales de SteelPro. Los arma `herramientas/librerias.py` desde los ZIP de su página; no se editan a mano.
- En `index.html`: `MEDIR` son las guías que piden cada dato y lo anotan en la hoja; `MED_FIG` y `RUTA_FIG` dicen qué dibujo lleva cada dato y `FGP` lo dibuja (toda medida nueva lleva el suyo); `montarPorModelo` junta por modelo fallas y medidas (tipo `modelo` en `cfg`).
- `herramientas/pruebas/`: pruebas del navegador; usan `equipo.json`, un equipo inventado.
- `herramientas/publicado.json`: identificador, versión y contenido de lo último subido a cada Artifact.

## Subir un cambio
1. Si la persona va a notar el cambio, pon al día `VERSION` y `NOVEDADES` en `index.html`: avisan que la página se actualizó. Luego `taller.py listo` (en segundo plano). Corrige y revisa solo las traducciones que cambiaron, prueba, arma y da `slug` y `files` para `publish_files`, ya partidos en lotes si pesan mucho.
2. Confirma con `get_artifact` que la versión sigue siendo la anotada; si no, averigua qué cambió antes de subir.
3. `publish_files` con esa versión como `base_version`. No declares `contract` ni capacidades: se conservan.
4. `taller.py enviado datasheet|cautin VERSION`, commit y push a la rama de trabajo.

## Cuaderno de un equipo
Vive en la base del Artifact (`taller/datos/eq/<id>`), no aquí. Trae el documento, `taller.py cuaderno igual VIVO.json`; si es igual, `cuaderno agrega NOTAS.json` y escribe `herramientas/trabajo/db/eq.json` con la versión leída (`update`).

## Criterio al diagnosticar
- No des la razón por cortesía ni ataques solo lo que se pide. Primero di cómo debe funcionar, luego qué se cumple y qué no, y al final qué prueba lo separa.
- Sigue la cadena: orden (DMX o menú) → main → driver → motor → mecanismo → sensor. Párate en el primer eslabón que no cumple.
- Si una idea no coincide con el principio o con lo medido, corrígela con respeto y explica por qué. No declares mala una main sin descartar cable, sensor, motor y alimentación.
- Empieza por lo básico. Especialidad: SteelPro. Lo de otras marcas va aparte y se marca como parecido, no como igual.
- Guía por pasos: pide el dato, insiste si falta o sale raro y no pases al siguiente sin él. Al cerrar, anota la falla en el modelo.

## Reglas
- Ningún valor sin fuente: hoja de datos, rótulo o medida hecha. Lo deducido se marca como probable.
- Nunca metas al repositorio órdenes, cuadernos reales ni nombres de personas.
- No subas originales de hojas ya traducidas. No borres archivos del almacén que estén en `nube.json`.
- Una función nueva de Cautín va en `FN` de `motor.js`, en `arduino.js` si pasa a la tarjeta, en `REF` del manual y en `prueba.mjs`.
