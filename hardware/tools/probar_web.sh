#!/bin/bash
# Pruebas en navegador de la tienda, la administración, la consola AP Base y la página de ingeniería del laboratorio, de los planos y de la campaña (a la vez).
# Requiere Node y Playwright (npm i -g playwright).
cd "$(dirname "$0")/../ap-electric/web/pruebas" || exit 1
export NODE_PATH="$(npm root -g)"
node prueba_tienda.cjs & a=$!; node prueba_web.cjs & b=$!; node prueba_sitio.cjs & c=$!
node ../../laboratorio/pruebas/prueba_lab.cjs & d=$!; node ../../campana/prueba_campana.cjs & e=$!; node ../../laboratorio/pruebas/prueba_modelos.cjs & f=$!; node ../../tablero/pdf.cjs --revisar & g=$!
r=0; wait $a || r=1; wait $b || r=1; wait $c || r=1; wait $d || r=1; wait $e || r=1; wait $f || r=1; wait $g || r=1; exit $r
