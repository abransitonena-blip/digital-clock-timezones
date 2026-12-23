#!/bin/bash
# Exporta las placas de productos.json a GLB (con colores y con TODAS las piezas) para el visor 3D de la web y para comprobar las cajas.
# Requiere el contenedor de KiCad (kc) en marcha y Python con trimesh/manifold3d. Uso (desde hardware/):  bash tools/exportar_modelos3d.sh
set -e
cd "$(dirname "$0")/.."
D=ap-electric/web/modelos3d; mkdir -p $D
uno() {
  dd=${1%%:*}; p=${1##*:}; D=ap-electric/web/modelos3d
  # cada placa en su carpeta: kicad-cli usa un temporal de nombre fijo junto a la salida y en paralelo se pisan
  docker exec -w /work/hardware/ap-electric/$dd/kicad kc sh -c "mkdir -p /tmp/glb_$p && kicad-cli pcb export glb -f -o /tmp/glb_$p/$p.glb $p.kicad_pcb" >/tmp/glb_$p.log 2>&1 || true   # sale con error si falta un modelo: lo revisa completar_glb.py
  grep -q "Export time" /tmp/glb_$p.log || { tail -5 /tmp/glb_$p.log; echo "FALLÓ la exportación de $p"; exit 255; }
  docker cp -q kc:/tmp/glb_$p/$p.glb $D/$p.glb
  python3 tools/colorear_glb.py $D/$p.glb >/dev/null
  python3 tools/completar_glb.py $D/$p.glb ap-electric/$dd/kicad/$p.kicad_pcb /tmp/glb_$p.log || exit 255
}
export -f uno
python3 -c "
import json
for p in json.load(open('ap-electric/productos.json'))['placas']:
    if p.get('modelo3d'): print(p['carpeta'] + ':' + p['proyecto'])" | xargs -P 3 -I{} bash -c 'uno {}'
docker exec -w /work/hardware kc python3 tools/conectores_caja.py 2>/dev/null       # datos de las placas para las cajas
(cd ap-electric/accesorios && python3 ensamble_glb.py)
