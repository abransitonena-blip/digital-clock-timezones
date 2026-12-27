#!/usr/bin/env python3
"""Rótulos de las cajas Rack y PLC. El texto de cada borne sale de la red de su pata en KiCad (placas.json), igual que en la placa.
  letras(carpeta)      sólido de las letras sobre las paredes: accesorios.py lo resta (grabado de 0.6 mm); en los renders va relleno de blanco
  python3 rotulos.py   escribe letras/<módulo>.stl (relleno para imprimir a dos colores) y estampas/<módulo>.pdf a tamaño real (1:1) para imprimir en papel adhesivo; alternativa al grabado
"""
import os, re, sys
import numpy as np
import manifold3d
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path
from matplotlib.textpath import TextPath
import accesorios as A
sys.path.insert(0, os.path.join(A.HERE, "..", "..", "tools"))
from letreros import nombre                                                # el mismo nombre en la placa y en la caja

FUENTE = FontProperties(family="DejaVu Sans", weight="bold")               # viene con matplotlib: mismo resultado en cualquier equipo
HONDO = 0.6
ALIM = {"rl4": "24 V CC", "rl16": "24 V CC", "plc_cerebro": "10-30 V CC", "plc_fuerza": "24 V CC"}                                                  # las bobinas de la RL4 son de 24 V; los demás módulos, 12-30 V
MODELOS = {"rack16": "AP RACK 16", "in16": "AP RACK IN16", "ai8": "AP RACK AI8", "led8": "AP RACK LED8", "rl4": "AP RACK RL4", "ao4": "AP RACK AO4", "rl16": "AP RELÉ 16", "sen8": "AP SENSE 8", "plcb": "AP PLC C24", "plc_cerebro": "AP PLC CEREBRO", "plc_fuerza": "AP PLC FUERZA"}


def _titulo(redes, carpeta):
    """Nombre del grupo de una borna según las redes que lleva."""
    r = " ".join(redes)
    if "VIN_RAW" in r or (carpeta == "plc_fuerza" and "V24" in r): return ALIM.get(carpeta, "12-30 V CC")
    if re.search(r"\bNA\d", r): return "RELÉ " + re.search(r"\bNA(\d)", r).group(1)
    if re.search(r"\bCM\d", r): return "RELÉS"
    if "MB_A" in r: return "RS-485"
    if re.search(r"\bAO\d", r): return "0-10 V"
    if re.search(r"\bQ\d", r): return "SALIDAS"
    if re.search(r"\b(IN|AI)\d+\b", r): return "ANALÓGICAS"
    return "ENTRADAS"


def rotulos(carpeta):
    """[(pared, centro, z de la base, texto, altura, ancho máximo)] en coordenadas de la caja."""
    P = A.PLACAS[carpeta]; sal, grupos, juntas = [], [], []; b1, b2 = (2.0, 3.2) if A.alto_int(carpeta) < 30 else (0.0, 0.0)      # caja baja: renglones más abajo
    pared = {v["ref"]: v for v in A.ventanas(carpeta)}
    for c in P["conectores"]:
        v = pared.get(c["ref"])
        if not v: continue
        cen = (v["a"] + v["b"]) / 2
        if c["huella"].startswith("RJ45"): sal.append((v["pared"], cen, 28.5 - b1, "RED", 4.0, 16)); continue
        if c["huella"].startswith("USB_C"): sal.append((v["pared"], cen, 19.5, "USB", 3.0, 12)); continue
        if c["ref"] in ("JL1", "JL2"):
            sal += [(v["pared"], cen, 31.8 - b2, "ENTRA" if c["ref"] == "JL1" else "SIGUE", 3.6, 13.0), (v["pared"], cen, 27.0 - b1, "AP LINK", 2.4, 12.5)]; continue
        if c["huella"].startswith("JST_XH_B6"):                            # puerto AP SENSE: patas a 2.5 mm, un letrero por puerto
            sal += [(v["pared"], cen, 31.8, "PUERTO %d" % (int(c["ref"][1:]) - 2), 3.4, 17.0), (v["pared"], cen, 27.0, "AP SENSE", 2.4, 14.0)]; continue
        paso = min(abs(a[0] - b[0]) for a in c["patas"] for b in c["patas"] if a is not b)
        sal += [(v["pared"], x, 26.8 - b1, nombre(red), 2.6, paso - 1.1) for x, red in c["patas"]]
        grupos.append((v["pared"], v["a"], v["b"], _titulo([red for _, red in c["patas"]], carpeta)))
    for g in sorted(grupos):                                               # bornas vecinas del mismo tipo: un solo título
        if juntas and juntas[-1][0] == g[0] and juntas[-1][3] == g[3]: juntas[-1][2] = g[2]
        else: juntas.append(list(g))
    sal += [(p, (a + b) / 2, 31.8 - b2, t, 3.6, 21.0 if t.endswith("V CC") else b - a - 1.0) for p, a, b, t in juntas]
    return sal


def _seccion(texto, alto, ancho):
    """Texto como polígonos con altura de mayúscula `alto`; se angosta hasta 70 % y después se reduce parejo."""
    tp = TextPath((0, 0), texto, size=10, prop=FUENTE); cap = TextPath((0, 0), "H", size=10, prop=FUENTE).get_extents().height
    k = alto / cap; e = tp.get_extents(); kx = min(k, ancho / e.width)
    if kx < 0.7 * k: k = kx / 0.7
    cx = (e.x0 + e.x1) / 2
    pol = [np.column_stack([(q[:-1, 0] - cx) * kx, q[:-1, 1] * k]) for q in tp.to_polygons() if len(q) > 3]
    area = lambda q: float(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]))
    for i, q in enumerate(pol):                                             # contornos en sentido positivo y huecos (la O, la A) en negativo
        hueco = sum(Path(o).contains_point(q[0]) for j, o in enumerate(pol) if j != i) % 2 == 1
        if (area(q) > 0) == hueco: pol[i] = q[::-1]
    return manifold3d.CrossSection(pol)


def letras(carpeta, hondo=HONDO, fuera=0.0):
    """Sólido de todas las letras, desde `hondo` dentro de la pared hasta `fuera` por afuera."""
    W, H, e, _, _ = A._dims(carpeta); L = manifold3d.Manifold()
    for p, cen, z, t, alto, ancho in rotulos(carpeta):
        s = manifold3d.Manifold.extrude(_seccion(t, alto, ancho), hondo + fuera).rotate([90, 0, 0])      # de frente a quien mira hacia +y
        s = s.translate([0, hondo, 0])
        if p == "y0": s = s.translate([cen, -e, z])
        elif p == "y1": s = s.rotate([0, 0, 180]).translate([cen, H + e, z])
        else: s = s.rotate([0, 0, 90]).translate([W + e, cen, z])
        L = L + s
    return L


def estampas(destino=os.path.join(A.HERE, "estampas")):
    """Una hoja carta por módulo, 1:1: tira de cada pared con sus letreros y placa de datos para la tapa."""
    import matplotlib; matplotlib.use("pdf")
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.figure import Figure
    from matplotlib.patches import PathPatch, Rectangle
    from matplotlib.transforms import Affine2D
    os.makedirs(destino, exist_ok=True); AN, AL = 279.4, 215.9
    for car, modelo in MODELOS.items():
        W, H, e, OW, OH = A._dims(car); fig = Figure((AN / 25.4, AL / 25.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, AN); ax.set_ylim(0, AL); ax.axis("off")
        def poner(t, x, y, alto, ancho, izq=False):
            tp = TextPath((0, 0), t, size=10, prop=FUENTE); cap = TextPath((0, 0), "H", size=10, prop=FUENTE).get_extents().height; b = tp.get_extents()
            k = alto / cap; kx = min(k, ancho / b.width); k = k if kx >= 0.7 * k else kx / 0.7
            ax.add_patch(PathPatch(tp, fc="black", lw=0, transform=Affine2D().translate(-(b.x0 if izq else (b.x0 + b.x1) / 2), 0).scale(kx, k).translate(x, y) + ax.transData))
        x0 = (AN - OW) / 2; poner("%s · ESTAMPAS A TAMAÑO REAL: imprimir al 100 %%, sin ajustar a la página" % modelo, 15, 200, 2.6, 250, True)
        filas = [("y1", "PARED DE ATRÁS (vista por fuera)", 165), ("y0", "PARED DEL FRENTE", 130), ("x1", "PARED DERECHA", 95)]
        rs = rotulos(car)
        for p, tit, y in filas:
            sub = [r for r in rs if r[0] == p]
            if not sub: continue
            largo = OW if p != "x1" else OH
            ax.add_patch(Rectangle((x0, y), largo, 10.6, fill=False, ec="0.6", lw=0.3)); poner(tit, x0, y + 12.5, 1.8, 120, True)
            for _, cen, z, t, alto, ancho in sub:
                u = cen + e if p != "y1" else OW - (cen + e)
                u += x0
                if z < 25: ax.add_patch(Rectangle((u - 6, y - 9), 12, 5, fill=False, ec="0.6", lw=0.3)); poner(t, u, y - 8, alto, ancho)
                else: poner(t, u, y + z - 25.6, alto, ancho)
        ax.add_patch(Rectangle((x0, 45), 80, 30, fill=False, ec="0.6", lw=0.3)); poner(modelo, x0 + 4, 64, 5.0, 72, True)
        for k, t in enumerate(("Entrada %s. Prototipo: sin certificar." % ALIM.get(car, "12-30 V CC"), "Contactos solo hasta 30 V: no conectar red." if car in ("rl4", "rl16") else "Sin red eléctrica en las bornas.", "No. de módulo: ____   Fecha: ________")): poner(t, x0 + 4, 57.5 - 4.5 * k, 2.0, 72, True)
        ax.plot([x0, x0 + 100], [30, 30], "k-", lw=0.8); [ax.plot([x0 + d, x0 + d], [28, 32], "k-", lw=0.8) for d in (0, 50, 100)]; poner("Esta línea debe medir 100 mm", x0, 24, 2.2, 90, True)
        with PdfPages(os.path.join(destino, car + ".pdf"), metadata={"CreationDate": None, "Producer": None, "Creator": None}) as pdf: pdf.savefig(fig)
    return len(MODELOS)


if __name__ == "__main__":
    print("estampas:", estampas(), "hojas")
    d = os.path.join(A.HERE, "letras"); os.makedirs(d, exist_ok=True)       # relleno del grabado, para impresora de dos colores y para los renders
    for c in MODELOS: A.guardar_si_cambia(A.a_trimesh(letras(c)), os.path.join(d, c + ".stl"))
    print("letras:", len(MODELOS), "archivos STL en la misma posición que su caja")
