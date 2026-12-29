#!/bin/bash
# Todas las comprobaciones por software de la familia AP Electric, en una sola orden. Los bloques no dependen entre sí y corren a la vez.
# No sustituye ensayos físicos (ver ap-electric/PROCESO.md). Requiere g++, Python 3 (trimesh, manifold3d, scipy, rtree), Node y Playwright.
# Las placas salen de ap-electric/productos.json. Con --kicad repite además ERC y DRC (contenedor kc en marcha).
cd "$(dirname "$0")/.."
D=$(mktemp -d); K=""; [ "$1" = "--kicad" ] && K="--kicad"
NOMBRES=(); PIDS=()
bloque() { local n=$1; shift; NOMBRES+=("$n"); ( "$@" >"$D/$n.log" 2>&1 ) & PIDS+=($!); }
piezas() { cd ap-electric/accesorios && python3 validar.py && python3 ensamble.py && python3 hibrido.py --revisar && python3 ../tablero/planos.py --revisar && python3 ../tablero/planos_ampliado.py --revisar; }
placas() { python3 tools/revisar_pines.py && python3 tools/probar_estado.py; }
bloque programa bash tools/probar_apbus.sh
bloque placas placas
bloque piezas3d piezas
bloque web bash tools/probar_web.sh
[ -n "$K" ] && bloque calor docker exec -w /work/hardware kc python3 tools/revisar_calor_rack16.py
[ -n "$K" ] && bloque calor_fuerza docker exec -w /work/hardware kc python3 tools/revisar_calor_fuerza.py
MAL=0
for i in "${!PIDS[@]}"; do
  n=${NOMBRES[$i]}
  if wait "${PIDS[$i]}"; then echo "== $n: bien"; tail -3 "$D/$n.log" | sed 's/^/   /'; else echo "== $n: FALLA"; cat "$D/$n.log"; MAL=1; fi
done
# al final, con todo lo anterior ya regenerado
if python3 tools/estado.py --revisar $K; then :; else MAL=1; fi
rm -rf "$D"
[ $MAL = 0 ] && echo "TODO BIEN (por software)" || { echo "HAY FALLAS"; exit 1; }
