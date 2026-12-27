#!/usr/bin/env python3
"""Vistas y fotos web de las placas Rack y PLC a partir de los renders de fabricacion/3d y del dibujo de KiCad (para que no queden imágenes de una revisión vieja).
Desde hardware/, con el contenedor kc:  python3 tools/vistas_placas.py   (requiere Pillow; las caras se dibujan con Chromium de Playwright)"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
AP = "ap-electric"; TMP = "/tmp/vistas_placas"
P = {"rack16": ("AP_RACK16", "rack16"), "in16": ("AP_IN16", "in16"), "ai8": ("AP_AI8", "ai8"), "led8": ("AP_LED8", "led8"), "rl4": ("AP_RL4", "rl4"), "ao4": ("AP_RACKAO4", "ao4"), "rl16": ("AP_RL16", "rl16"), "sen8": ("AP_SEN8", "sen8"), **{"sense_" + k: ("AP_SENSE_" + k.upper(), "sense_" + k) for k in ("agua", "peso", "temp", "pulso", "corriente")}, "plc": ("AP_PLC_C24", "plc_c24"), "plcb": ("AP_PLC_C24B", None), "plc_cerebro": ("AP_PLC_CEREBRO", None), "plc_fuerza": ("AP_PLC_FUERZA", None)}
CARAS = {"cara_superior": "F.Cu,F.Mask,F.SilkS,Edge.Cuts", "cara_inferior": "B.Cu,B.Mask,B.SilkS,Edge.Cuts", "pistas": "B.Cu,F.Cu,Edge.Cuts"}


def una(d):
    p, web = P[d]; v = os.path.join(AP, d, "vistas"); r = Image.open(os.path.join(AP, d, "fabricacion/3d/render_perspectiva.png")).convert("RGB")
    if web:
        W, H = 1400, 840; an = int(r.width * 0.88); al = an * H // W; x, y = (r.width - an) // 2, (r.height - al) // 2
        r.crop((x, y, x + an, y + al)).resize((W, H), Image.LANCZOS).save(os.path.join(AP, "web/img", web + ".jpg"), quality=86)
    if not os.path.isdir(v): return d
    r.save(os.path.join(v, p + "_render_perspectiva.png"))
    if os.path.exists(os.path.join(v, p + "_render_superior.png")): Image.open(os.path.join(AP, d, "fabricacion/3d/render_superior.png")).save(os.path.join(v, p + "_render_superior.png"))
    for n, capas in CARAS.items():
        sal = os.path.join(v, "%s_%s.png" % (p, n))
        if not os.path.exists(sal): continue
        svg = os.path.join(TMP, p + n + ".svg")
        subprocess.run(["docker", "exec", "-w", "/work/hardware/%s/%s/kicad" % (AP, d), "kc", "kicad-cli", "pcb", "export", "svg", "--mode-single", "--page-size-mode", "2", "--exclude-drawing-sheet", "-l", capas, "-o", "/tmp/%s.svg" % (p + n), p + ".kicad_pcb"], check=True, capture_output=True)
        subprocess.run(["docker", "cp", "-q", "kc:/tmp/%s.svg" % (p + n), svg], check=True)
        subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--hide-scrollbars", "--window-size=2000,1140", "--screenshot=" + os.path.abspath(sal), "file://" + pag(svg)], check=True, capture_output=True)
    return d


def pag(svg):
    h = svg[:-4] + ".html"; open(h, "w").write('<body style="margin:0;background:#fff"><img src="%s" style="width:2000px;display:block">' % os.path.basename(svg)); return h


if __name__ == "__main__":
    os.makedirs(TMP, exist_ok=True)
    with ThreadPoolExecutor(2) as ex: print("vistas:", *ex.map(una, sys.argv[1:] or P))
