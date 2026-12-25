#!/usr/bin/env python3
"""Huellas propias del PLC Fuerza y el PLC Cerebro, con su modelo 3D sencillo (WRL). Medidas tomadas de las hojas de datos de LCSC (dic-2026):
  - Infineon PG-TDSO-14 (BTT6010-1ERA, C534858): cuerpo 3.9 x 8.65, patas a 6.0 mm, paso 1.27, aleta 2.65 x 6.4.
  - KEFA KF7620-7.62-2P (C475104): paso 7.62, agujero 1.8, cuerpo 15.24 x 12.85 x 21.5 mm, pata a 5.40 mm de una cara. 32 A, 22-10 AWG, 0.5 N·m.
  - Maixu MX1016B-10.16-02P (C5188532): 2 polos con 4 patas cada uno (5.08 x 10.16), agujero 2.0, cuerpo 20.32 x 18.3 x 28.3 mm. 57 A, 20-6 AWG, 1.2 N·m.
El frente (por donde entra el cable) mira hacia -y. Uso, desde hardware/:  python3 tools/huellas_plc.py"""
import os
AQUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(AQUI, "huellas", "LetreroLab.pretty")
GRIS, METAL, NEGRO, VERDE = (.42, .45, .47), (.78, .78, .76), (.09, .09, .1), (.18, .42, .30)


def caja(x0, y0, z0, x1, y1, z1, col):
    """caja en mm (x, y hacia abajo como en la placa; z hacia arriba) -> Shape VRML; KiCad usa unidades de 2.54 mm"""
    e = 1 / 2.54
    v = [(x * e, -y * e, z * e) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    f = [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)]
    return ("Shape { appearance Appearance { material Material { diffuseColor %.2f %.2f %.2f specularColor .2 .2 .2 shininess .3 } }\n"
            " geometry IndexedFaceSet { solid FALSE coord Coordinate { point [ %s ] } coordIndex [ %s ] } }\n") % (
        *col, ", ".join("%.4f %.4f %.4f" % p for p in v), ", ".join("%d, %d, %d, %d, -1" % q for q in f))


def linea(x0, y0, x1, y1, capa, w):
    return '\t(fp_line (start %g %g) (end %g %g) (stroke (width %g) (type solid)) (layer "%s"))\n' % (x0, y0, x1, y1, w, capa)


def rect(x0, y0, x1, y1, capa, w):
    return linea(x0, y0, x1, y0, capa, w) + linea(x1, y0, x1, y1, capa, w) + linea(x1, y1, x0, y1, capa, w) + linea(x0, y1, x0, y0, capa, w)


def huella(nombre, desc, attr, cuerpo, pads, extra="", ref=(0, 0)):
    x0, y0, x1, y1 = cuerpo
    s = '(footprint "%s"\n\t(version 20241229)\n\t(generator "huellas_plc")\n\t(layer "F.Cu")\n\t(descr "%s")\n\t(attr %s)\n' % (nombre, desc, attr)
    s += '\t(property "Reference" "REF**" (at %g %g 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n' % ref
    s += '\t(property "Value" "%s" (at %g %g 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n' % (nombre, ref[0], ref[1] + 2)
    s += rect(x0, y0, x1, y1, "F.Fab", 0.1) + rect(x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, "F.SilkS", 0.12) if attr == "through_hole" else rect(x0, y0, x1, y1, "F.Fab", 0.1)
    s += extra + "".join(pads)
    s += '\t(model "${KIPRJMOD}/3d/%s.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n' % nombre
    open(os.path.join(DEST, nombre + ".kicad_mod"), "w").write(s)


def tht(n, x, y, d, hueco, forma="circle"):
    return '\t(pad "%s" thru_hole %s (at %g %g) (size %g %g) (drill %g) (layers "*.Cu" "*.Mask"))\n' % (n, forma, x, y, d, d, hueco)


def modelo(nombre, cajas, carpetas):
    for c in carpetas:
        d = os.path.join(AQUI, "..", "ap-electric", c, "kicad", "3d"); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, nombre + ".wrl"), "w").write("#VRML V2.0 utf8\n" + "".join(caja(*q) for q in cajas))


# --- PG-TDSO-14 ---
n = "Infineon_PG-TDSO-14_3.9x8.65mm_P1.27mm_EP2.65x6.4mm"
pads, caj = [], [(-1.95, -4.325, .05, 1.95, 4.325, 1.1, NEGRO)]
for i in range(14):
    izq = i < 7; y = (-3.81 + 1.27 * i) if izq else (3.81 - 1.27 * (i - 7)); x = -2.65 if izq else 2.65
    pads.append('\t(pad "%d" smd roundrect (at %g %g) (size 1.5 0.6) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.25))\n' % (i + 1, x, y))
    s = -1 if izq else 1; caj.append((min(s * 1.95, s * 3), y - .2, 0, max(s * 1.95, s * 3), y + .2, .25, METAL))
pads.append('\t(pad "15" smd rect (at 0 0) (size 2.65 6.4) (layers "F.Cu" "F.Mask"))\n')
for px in (-.66, .66):
    for py in (-2.4, -.8, .8, 2.4):
        pads.append('\t(pad "" smd roundrect (at %g %g) (size 1.05 1.25) (layers "F.Paste") (roundrect_rratio 0.2))\n' % (px, py))
ex = rect(-3.65, -4.6, 3.65, 4.6, "F.CrtYd", 0.05) + linea(-2.0, -4.5, 2.0, -4.5, "F.SilkS", .12) + linea(-2.0, 4.5, 2.0, 4.5, "F.SilkS", .12) + \
    '\t(fp_circle (center -3.3 -4.7) (end -3.1 -4.7) (stroke (width 0.2) (type solid)) (fill yes) (layer "F.SilkS"))\n'
huella(n, "Infineon PG-TDSO-14, aleta expuesta (pata 15 = VS)", "smd", (-1.95, -4.325, 1.95, 4.325), pads, ex, (0, -5.8)); modelo(n, caj, ["plc_fuerza"])


def borna(nombre, desc, paso, polos, y0, y1, alto, pads, codo, carpetas, col, margen):
    x0, x1 = -margen, paso * (polos - 1) + (paso - margen); caj = [(x0, y0, 0, x1, y1, alto * .52, col), (x0, y0 + codo, alto * .52, x1, y1 - codo, alto, col)]
    for p in range(polos):                      # boca del cable (al frente) y tornillo (arriba)
        c = x0 + paso * (p + .5)
        caj += [(c - paso * .33, y0 - .06, alto * .12, c + paso * .33, y0 + .1, alto * .42, NEGRO), (c - paso * .26, y0 - .12, alto * .2, c + paso * .26, y0, alto * .24, METAL),
                (c - paso * .3, (y0 + y1) / 2 - paso * .3, alto, c + paso * .3, (y0 + y1) / 2 + paso * .3, alto + .06, NEGRO), (c - paso * .25, (y0 + y1) / 2 - .5, alto, c + paso * .25, (y0 + y1) / 2 + .5, alto + .12, METAL)]
    ex = rect(x0 - .35, y0 - .5, x1 + .35, y1 + .5, "F.CrtYd", 0.05)
    huella(nombre, desc, "through_hole", (x0, y0, x1, y1), pads, ex, ((x0 + x1) / 2, y1 + 1.5)); modelo(nombre, caj, carpetas)


borna("TerminalBlock_KEFA_KF7620_1x02_P7.62mm", "KEFA KF7620-7.62-2P, 32 A, 22-10 AWG", 7.62, 2, -7.45, 5.40, 21.5,
      [tht(1, 0, 0, 3.4, 1.8, "rect"), tht(2, 7.62, 0, 3.4, 1.8)], 2.6, ["plc_fuerza"], VERDE, 3.81)
borna("TerminalBlock_Maixu_MX1016B_1x02_P10.16mm", "Maixu MX1016B-10.16-02P, 57 A, 20-6 AWG", 10.16, 2, -6.14, 12.16, 28.3,
      [tht(p + 1, 10.16 * p + a, b, 3.6, 2.0, "rect" if p == 0 and a == 0 and b == 0 else "circle") for p in range(2) for a in (0, 5.08) for b in (0, 10.16)], 3.2, ["plc_fuerza"], GRIS, 2.54)
print("huellas listas en", DEST)
