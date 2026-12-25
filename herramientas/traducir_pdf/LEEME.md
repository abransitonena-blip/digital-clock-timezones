# Traducir una hoja de datos manteniendo su diseño

Reemplaza el texto en inglés del PDF original por español, en la misma posición, sin tocar imágenes, tablas, gráficas ni dibujos (requiere `pip install pymupdf`).

1. `python3 ext_bloques.py original.pdf doc.json`  extrae los bloques de texto con su posición.
2. `python3 trad_pend.py doc.json memoria_traduccion.json pend.json`  lista lo que falta por traducir (lo ya traducido, como el aviso legal de Vishay, se reutiliza).
3. Escribe un `es.json` con `{"número": "texto en español"}` y `python3 trad_merge.py pend.json es.json memoria_traduccion.json`. Lo que no se debe traducir (símbolos) se marca con `trad_same.py`.
4. `python3 trad_apply.py original.pdf doc.json memoria_traduccion.json salida_ES.pdf`

Limitación: el texto que está dentro de imágenes raster no se traduce.

`marca_agua.py hoja.pdf` pone el símbolo muy tenue en lo hecho aquí (`biblioteca.py traducir` ya lo hace). Los manuales oficiales no se marcan. El símbolo sale de `herramientas/logo.py`.
