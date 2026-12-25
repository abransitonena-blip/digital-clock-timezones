"""Símbolo de la aplicación: una cabeza móvil que proyecta una hoja con patas de chip. No lleva letras: sirve con cualquier nombre.
  python3 herramientas/logo.py      escribe public/datasheets/img/logo.svg, logo.png (icono) y marca.png (marca de agua)
Los trazos de HOJA y CABEZA son los mismos que lleva index.html en el encabezado y en la portada."""
import os, subprocess, json
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "datasheets", "img")
PATAS = "M27 17h-6M27 26h-6M27 35h-6M69 26h6M69 35h6"
HOJA = "M33 6h21l13 13v21a4 4 0 0 1-4 4H33a4 4 0 0 1-4-4V10a4 4 0 0 1 4-4z"
DOBLEZ = "M54 6v9a4 4 0 0 0 4 4h9"
RENGLON = "M37 27h22M37 35h14"
HAZ = "M41 63 29 48h38L55 63z"
CABEZA = "M39 62h18a3 3 0 0 1 3 3l-2 10a5 5 0 0 1-5 4H43a5 5 0 0 1-5-4l-2-10a3 3 0 0 1 3-3z"
YUGO = "M30 67v12a6 6 0 0 0 6 6h24a6 6 0 0 0 6-6V67"
BASE = "M34 91h28"
def dibujo(claro, haz, patas, hueco):
    return (f'<path d="{HAZ}" fill="{haz}"/><path d="{PATAS}" stroke="{patas}" stroke-width="3.6" stroke-linecap="round"/><path d="{HOJA}" fill="{claro}"/>'
            f'<path d="{DOBLEZ}" stroke="{hueco}" stroke-width="2.6" stroke-linejoin="round"/><path d="{RENGLON}" stroke="{hueco}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<path d="{CABEZA}" fill="{claro}"/><path d="{YUGO}" stroke="{claro}" stroke-width="4.4" stroke-linecap="round"/><path d="{BASE}" stroke="{claro}" stroke-width="5" stroke-linecap="round"/>')
def svg(d, fondo="", caja="0 0 96 96"): return f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="{caja}" fill="none">{fondo}{d}</svg>'
if __name__ == "__main__":
    icono = svg(dibujo("#ffffff", "#ffb65c", "#ffb65c", "#0e6a56"), '<rect x="-10" y="-10" width="116" height="116" rx="26" fill="#0e6a56"/>', "-10 -10 116 116")
    marca = svg(dibujo("#0e6a56", "#9cc9bd", "#0e6a56", "#ffffff"))
    open(os.path.join(IMG, "logo.svg"), "w").write(icono)
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:512,height:512}});for(const [n,s] of "
          + json.dumps([["logo.png", icono], ["marca.png", marca]]) + "){await p.setContent('<style>*{margin:0}svg{display:block}</style>'+s);await p.screenshot({path:process.argv[1]+'/'+n,omitBackground:true})}await b.close()})()")
    subprocess.run(["node", "-e", js, os.path.abspath(IMG)], check=True)
