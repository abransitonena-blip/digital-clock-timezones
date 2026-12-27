#!/usr/bin/env python3
"""Saca de cada placa lo que su caja necesita saber (contorno, agujeros, conectores, botones y LED) y lo guarda en
ap-electric/accesorios/placas.json. Las cajas 3D se dibujan con esos datos, no con números copiados a mano.

Se corre dentro del contenedor de KiCad, desde hardware/:   python3 tools/conectores_caja.py
Coordenadas en mm con el origen en la esquina superior izquierda de la placa e Y HACIA ABAJO (como KiCad).
"""
import json, os
import pcbnew

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "ap-electric"))
PLACAS = {"plc_cerebro": "AP_PLC_CEREBRO", "plc_fuerza": "AP_PLC_FUERZA", "plc": "AP_PLC_C24", "plcb": "AP_PLC_C24B", "rack16": "AP_RACK16", "in16": "AP_IN16", "ai8": "AP_AI8", "led8": "AP_LED8", "rl4": "AP_RL4", "ao4": "AP_RACKAO4", "rl16": "AP_RL16", "sen8": "AP_SEN8",
          **{"sense_" + k: "AP_SENSE_" + k.upper() for k in ("agua", "peso", "temp", "pulso", "corriente")},
          "home_cerebro": "AP_HOME_CEREBRO", "home_potencia": "AP_HOME_POTENCIA", "home_potencia_mini": "AP_HOME_POT_MINI"}
mm = pcbnew.ToMM
sal = {}
for carpeta, proy in PLACAS.items():
    b = pcbnew.LoadBoard(os.path.join(RAIZ, carpeta, "kicad", proy + ".kicad_pcb"))
    # contorno por el centro de la línea Edge.Cuts (la caja envolvente incluye el grueso de la línea)
    xs, ys = [], []
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            c = d.GetBoundingBox(); w = mm(d.GetWidth()) / 2
            xs += [mm(c.GetX()) + w, mm(c.GetRight()) - w]; ys += [mm(c.GetY()) + w, mm(c.GetBottom()) - w]
    x0, y0 = min(xs), min(ys)
    p = {"proyecto": proy, "ancho": round(max(xs) - x0, 2), "alto": round(max(ys) - y0, 2), "agujeros": [], "conectores": [], "botones": [], "leds": []}
    for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
        r, q = f.GetReference(), f.GetPosition()
        pos = [round(mm(q.x) - x0, 2), round(mm(q.y) - y0, 2)]
        huella = str(f.GetFPID().GetLibItemName())
        if "MountingHole" in huella:
            p["agujeros"].append(pos); continue
        if r.startswith("J") or r.startswith("SW") or "LED" in huella:
            # contorno del cuerpo: capa de fabricación; si no hay, los pads
            cx, cy = [], []
            for g in f.GraphicalItems():
                if g.GetLayer() == pcbnew.F_Fab and g.GetClass() != "PCB_TEXT":
                    c = g.GetBoundingBox(); cx += [mm(c.GetX()), mm(c.GetRight())]; cy += [mm(c.GetY()), mm(c.GetBottom())]
            if not cx:
                for a in f.Pads():
                    c = a.GetBoundingBox(); cx += [mm(c.GetX()), mm(c.GetRight())]; cy += [mm(c.GetY()), mm(c.GetBottom())]
            e = {"ref": r, "valor": f.GetValue(), "huella": huella, "pos": pos, "caja": [round(v, 2) for v in (min(cx) - x0, min(cy) - y0, max(cx) - x0, max(cy) - y0)]}
            if r.startswith("J"):   # qué señal lleva cada pata: de aquí salen los letreros de la caja
                vis = {}
                for a in f.Pads():
                    if a.GetNumber() and a.GetNumber() not in vis and a.GetNetname(): vis[a.GetNumber()] = [round(mm(a.GetPosition().x) - x0, 2), a.GetNetname().lstrip("/")]
                if huella.startswith(("TerminalBlock", "JST")): e["patas"] = list(vis.values())
            p["conectores" if r.startswith("J") else "botones" if r.startswith("SW") else "leds"].append(e)
    sal[carpeta] = p
with open(os.path.join(RAIZ, "accesorios", "placas.json"), "w", encoding="utf-8") as fh:
    json.dump(sal, fh, ensure_ascii=False, indent=1)
print("placas.json: %d placas" % len(sal))
