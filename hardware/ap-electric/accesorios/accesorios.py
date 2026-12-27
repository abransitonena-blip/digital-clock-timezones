#!/usr/bin/env python3
"""AP Electric · complementos 3D (bridas, abrazaderas, anclajes, soportes y modelos de referencia de cables y conectores).

PROTOTIPOS DE DISEÑO PARA IMPRESIÓN 3D. Ninguna pieza se ha impreso ni probado con las piezas reales: las medidas de los
componentes comprados (bornes KF128, USB-C, pila, prensaestopas, sensores) son de dibujo o de catálogo y deben comprobarse
con la pieza en la mano antes de imprimir un lote. Ver LEEME.md.

    python3 accesorios.py            genera stl/ (imprimibles), ref/ (modelos de referencia, no imprimibles) y catalogo.json

Unidades: mm. Cada pieza se apoya en z = 0 (orientación de impresión). Usa manifold3d (sólidos válidos) y trimesh (STL/GLB).
"""
import json, math, os, sys
import numpy as np
import trimesh
from manifold3d import Manifold as M

HERE = os.path.dirname(os.path.abspath(__file__))
TOL = 0.25            # holgura de ajuste por lado entre piezas impresas y piezas compradas (FDM 0.4 mm) [H]
SEG = 48

# ---------------------------------------------------------------- primitivas
def box(w, d, h, x=0.0, y=0.0, z=0.0):
    """Prisma con la base en z y centrado en (x, y)."""
    return M.cube([w, d, h]).translate([x - w / 2, y - d / 2, z])

def cyl(r, h, x=0.0, y=0.0, z=0.0, seg=SEG):
    return M.cylinder(h, r, r, seg).translate([x, y, z])

def cyl_x(r, l, x0=0.0, y=0.0, z=0.0):
    """Cilindro con eje a lo largo de X, desde x0 hasta x0 + l."""
    return M.cylinder(l, r, r, SEG).rotate([0, 90, 0]).translate([x0, y, z])

def cyl_y(r, l, y0=0.0, x=0.0, z=0.0):
    """Cilindro con eje a lo largo de Y, desde y0 hasta y0 + l."""
    return M.cylinder(l, r, r, SEG).rotate([-90, 0, 0]).translate([x, y0, z])

def bb(x0, x1, y0, y1, z0, z1):
    """Prisma por límites."""
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def rbox(w, d, h, r, x=0.0, y=0.0, z=0.0):
    """Prisma de esquinas redondeadas (casco de 4 cilindros)."""
    r = min(r, w / 2 - 0.01, d / 2 - 0.01)
    pts = [cyl(r, h, x + sx * (w / 2 - r), y + sy * (d / 2 - r), z, 24) for sx in (-1, 1) for sy in (-1, 1)]
    return M.batch_hull(pts)

def tornillo_avellanado(r, r_cab, h, x, y, z=0.0):
    """Barreno pasante con avellanado en la cara superior (cabeza plana)."""
    return cyl(r, h + 2, x, y, z - 1) + M.cylinder(r_cab - r + 0.01, r, r_cab, SEG).translate([x, y, z + h - (r_cab - r)])

# ---------------------------------------------------------------- constantes de componentes comprados
DIN_ANCHO = 35.0          # riel TS35 (EN 60715): ancho 35 mm
DIN_LABIO = 1.0           # espesor de la lámina del riel [CG]; el de 1.5 mm también existe
DIN_PROF = 7.5            # riel TS35x7.5
KF_PASO = 5.08            # bornera KF128-5.08 [E]: paso
KF_ALTO = 11.0            # alto del cuerpo de la bornera [H: medir la pieza]
KF_FONDO = 9.0            # fondo del cuerpo de la bornera [H: medir la pieza]
USBC_RECEP = (8.94, 3.26) # abertura del receptáculo USB-C (especificación USB-C) [CG]
USBC_PLUG = (8.4, 2.6)    # cuerpo metálico del conector USB-C [CG]
CR2032 = (20.0, 3.2)      # diámetro, grueso
CR1220 = (12.5, 2.0)
PLACA_7R = (176.0, 90.0)
AGUJEROS_7R = [(3.5, 38.0), (128.0, 38.0), (61.5, 86.5), (145.2, 86.4)]   # gen/make.py de la placa 7R Tour

# ---------------------------------------------------------------- piezas imprimibles
# Convención: cada pieza se imprime en la orientación indicada, apoyada en z = 0, sin soportes salvo que se diga lo contrario.
def clip_cable(d):
    """Abrazadera omega para cable de d mm, a tornillo (M3). Abierta arriba: el cable entra a presión."""
    ri = d / 2 + 0.15
    ro = ri + 2.2
    ancho = 9.0
    zc = 2.4 + ri - 0.2
    pieza = box(2 * (ro + 9.0), ancho, 2.4) + cyl_y(ro, ancho, -ancho / 2, 0, zc)
    pieza = pieza - cyl_y(ri, ancho + 2, -ancho / 2 - 1, 0, zc) - box(d * 0.78, ancho + 2, ri + ro, 0, 0, zc)
    for sx in (-1, 1):
        pieza = pieza - tornillo_avellanado(1.7, 3.2, 2.4, sx * (ro + 5.0), 0)
    return pieza

def base_brida(ancho_brida=4.8):
    """Base para brida de plástico de hasta 4.8 mm de ancho: túnel de 2.2 mm de alto; 2 tornillos M3 (o cinta de doble cara)."""
    w = ancho_brida + 0.6
    pieza = rbox(24, 24, 2.6, 2.5) + bb(-7, 7, -5, 5, 0, 5.6)
    pieza = pieza - bb(-9, 9, -w / 2, w / 2, 2.6, 4.8)
    for sy in (-1, 1):
        pieza = pieza - tornillo_avellanado(1.7, 3.2, 2.6, 0, sy * 8.2)
    return pieza

def hebilla_velcro(ancho=20.0):
    """Hebilla de paso para cinta de gancho y felpa de 20 mm (la cinta se compra aparte)."""
    return rbox(ancho + 8, 12, 3.0, 2.0) - bb(-(ancho + 0.8) / 2, (ancho + 0.8) / 2, -3.7, -1.1, -1, 4) - bb(-(ancho + 0.8) / 2, (ancho + 0.8) / 2, 1.1, 3.7, -1, 4)

def peine_cables(n=8, paso=6.0, ancho_diente=1.4):
    """Peine organizador de n+1 dientes para conductores de hasta 4 mm; 2 tornillos M3."""
    largo = n * paso + 6.0
    pieza = rbox(largo, 16, 3.0, 2.0)
    for i in range(n + 1):
        pieza = pieza + box(ancho_diente, 10, 11, -n * paso / 2 + i * paso, 3.0, 3.0)
    for sx in (-1, 1):
        pieza = pieza - tornillo_avellanado(1.7, 3.2, 3.0, sx * (largo / 2 - 3.2), -5.5)
    return pieza

def gancho_din(L, z0):
    """Base de ganchos para riel DIN TS35 (EN 60715). Marco de impresión: las funciones de la pieza quedan DEBAJO de z0 (sobre la cama);
    arriba van la plataforma (z0..z0+3) y los ganchos, cuyos dientes entran bajo los labios del riel (labio de 1.0 mm) [H]."""
    gap = DIN_ANCHO + 2 * TOL
    pieza = box(gap + 6.0, L, 3.0, 0, 0, z0)
    for sx in (-1, 1):
        pieza = pieza + box(3.0, L, 5.7, sx * (gap / 2 + 1.5), 0, z0)
        pieza = pieza + box(2.0, L, 1.4, sx * (gap / 2 - 1.0), 0, z0 + 4.3)
    return pieza

def clip_riel_cable(n=3, d=6.0):
    """Sujetacables para riel DIN: n nidos abiertos para cables de d mm. Los nidos se imprimen con la boca sobre la cama."""
    L = 22.0
    ro = d / 2 + 2.15
    zc = ro - 0.3
    pieza = gancho_din(L, 2 * ro - 0.6)
    paso = 2 * ro - 0.8
    for i in range(n):
        x = (i - (n - 1) / 2) * paso
        pieza = pieza + cyl_y(ro, L, -L / 2, x, zc)
        pieza = pieza - cyl_y(d / 2 + 0.15, L + 2, -L / 2 - 1, x, zc) - bb(x - d * 0.35, x + d * 0.35, -L / 2 - 1, L / 2 + 1, -1, zc)
    return pieza

def tope_riel():
    """Tope final de riel DIN: columna de 24 mm y un tornillo M4 vertical (rosca en el plástico) que aprieta sobre el labio del riel."""
    L, h = 12.0, 24.0
    gap = DIN_ANCHO + 2 * TOL
    xt = gap / 2 - 1.2
    pieza = gancho_din(L, h) + bb(xt - 4.0, xt + 4.0, -L / 2, L / 2, 0, h)
    return pieza - cyl(1.65, h + 8.0, xt, 0, -1)

def etiquetero_riel(ancho=30.0, alto=12.0):
    """Portaetiquetas para riel DIN: etiqueta de ancho x alto mm que entra deslizando por el extremo +X. Se imprime de canto."""
    L = 14.0
    z0 = alto + 2.0
    pieza = gancho_din(L, z0) + bb(-(ancho + 5) / 2, (ancho + 5) / 2, L / 2 - 1.0, L / 2 + 3.0, 0, z0 + 3.0)
    pieza = pieza - bb(-ancho / 2 - 0.3, ancho / 2 + 10.0, L / 2 + 0.3, L / 2 + 1.7, 1.0, 1.0 + alto + 0.6)
    pieza = pieza - bb(-(ancho - 3) / 2, (ancho - 3) / 2, L / 2 + 1.7, L / 2 + 4.0, 2.5, 2.5 + alto - 3.0)
    return pieza

def cubierta_bornera(polos=3):
    """Cubierta de protección para bornera KF128-5.08 de N polos; se imprime con el techo en la cama. Ajuste por fricción."""
    w = polos * KF_PASO + 0.4 + 2 * TOL
    d = KF_FONDO + 2 * TOL
    h = KF_ALTO + 1.4
    pared = 1.6
    pieza = rbox(w + 2 * pared, d + 2 * pared, h + pared, 1.2) - bb(-w / 2, w / 2, -d / 2, d / 2, pared, h + pared + 1)
    for i in range(polos):
        x = (i - (polos - 1) / 2) * KF_PASO
        pieza = pieza - cyl(1.9, pared + 2, x, 0, -1)                                    # acceso al tornillo con destornillador
        pieza = pieza - cyl_y(1.6, pared + 2, -(d / 2 + pared) - 1, x, pared + 3.0)      # entrada del conductor
    return pieza

def alivio_usbc(cable=3.6):
    """Alivio de tensión (bota) para un cable USB-C con conector sobremoldeado, impreso acostado."""
    w, e = USBC_PLUG[0] + 1.6, USBC_PLUG[1] + 1.4
    largo = 30.0
    cuerpo = rbox(w + 4.0, largo, e + 4.0, 1.8)
    hueco = bb(-w / 2, w / 2, -largo / 2 - 1, -largo / 2 + 0.45 * largo, 2.0, 2.0 + e)
    return cuerpo - hueco - cyl_y(cable / 2 + 0.2, largo + 2, -largo / 2 - 1, 0, (e + 4.0) / 2)

def tapon_usbc():
    """Tapón antipolvo para el receptáculo USB-C del 7R Tour: el cuerpo entra sin forzar y la cabeza queda por fuera."""
    ancho, grueso = USBC_RECEP[0] - 0.5, USBC_RECEP[1] - 0.5
    return rbox(ancho + 4.0, grueso + 4.0, 1.6, 1.4) + rbox(ancho, grueso, 6.0, 0.8, 0, 0, 1.6)

def portapila(tipo=CR2032):
    """Alojamiento para pila de botón con salida de cable hacia el conector de batería de 2 pines. Sin contactos (los cables se sueldan
    a una pila con lengüetas o se compra el portapila metálico y esta pieza lo aloja). Túnel inferior para una brida."""
    d, g = tipo
    D = d + 2 * 1.2
    piso, tapa = 3.0, 0.8
    alto = piso + g + 0.4 + tapa
    caja = rbox(D + 3.0, D + 3.0, alto, 3.0)
    pieza = caja - cyl(d / 2 + 0.2, g + 0.4 + 0.01, 0, 0, piso) - cyl(d / 2 - 1.5, alto + 2, 0, 0, piso)
    pieza = pieza - bb(-d * 0.35, d * 0.35, -(D + 3) / 2 - 1, 0, piso, piso + g + 0.4)
    pieza = pieza - bb(-2.7, 2.7, 0, (D + 3) / 2 + 1, piso, piso + g + 0.4)
    return pieza - bb(-(D + 4) / 2, (D + 4) / 2, -2.6, 2.6, 0.6, 2.2)

def separador_m3(h=8.0, od=8.0, id_=3.2):
    """Separador M3 de 8 mm con asiento hexagonal para tuerca (5.5 mm entre caras) en la base."""
    return cyl(od / 2, h) - cyl(id_ / 2, h + 2, 0, 0, -1) - M.cylinder(2.6, 3.2, 3.2, 6).translate([0, 0, -0.01])

def bandeja_7r():
    """Bandeja de banco para la placa 7R Tour (176 x 90) vista desde arriba: 4 postes en los agujeros de gen/make.py (y espejado,
    porque KiCad cuenta Y hacia abajo), ranuras de pared para M4 y túneles para bridas. Pruebas de la primera tanda; NO es un gabinete."""
    W, H = PLACA_7R
    m = 14.0
    P = rbox(W + 2 * m, H + 2 * m, 3.0, 5.0, W / 2, H / 2, 0)
    for (hx, hy) in AGUJEROS_7R:
        P = P + cyl(3.4, 8.0, hx, H - hy, 2.5)
    for (hx, hy) in AGUJEROS_7R:
        P = P - cyl(1.35, 12.0, hx, H - hy, 1.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = W / 2 + sx * (W / 2 + 8.0), H / 2 + sy * (H / 2 + 8.0)
            P = P - bb(cx - 5.2, cx + 5.2, cy - 2.2, cy + 2.2, -1, 5)
    for i in range(4):
        P = P - bb(25.0 + i * 42.0 - 6.0, 25.0 + i * 42.0 + 6.0, H / 2 - 2.6, H / 2 + 2.6, -1, 4)
    return P

def pasacables(d_cable=6.0, d_agujero=12.5):
    """Pasacables flexible (TPU 95A) para agujero de panel de d_agujero mm (PG7 = 12.5) y cable de d_cable mm; garganta de 1.6 mm para el panel."""
    p = cyl(d_agujero / 2 + 2.4, 1.4) + cyl(d_agujero / 2 - 0.1, 4.0) + cyl(d_agujero / 2 + 0.5, 1.0, 0, 0, 3.0)
    p = p - cyl(d_cable / 2 - 0.4, 8.0, 0, 0, -1)
    return p - bb(-0.4, 0.4, 0, d_agujero / 2 + 4.0, -1, 6)

def soporte_sensor(d=12.0):
    """Escuadra para sensor cilíndrico roscado M12 (M8: d = 8): agujero pasante en la pared y 2 tornillos M4 a la máquina."""
    t = 4.0
    L = bb(-15, 15, -11, 11, 0, t) + bb(-15, 15, -11, -11 + t, 0, 26)
    L = L - cyl_y(d / 2 + 0.25, t + 2, -12, 0, 15.0)
    for sx in (-1, 1):
        L = L - tornillo_avellanado(2.15, 4.0, t, sx * 10.0, 4.0)
    return L

def bandeja_rack():
    """Bandeja para los módulos AP Rack (176 x 100 mm): 4 postes M3 en los agujeros de la placa (esquinas a 3.5 mm del borde, Y espejado) y
    4 agujeros para atornillar dos clips de riel DIN por detrás (separados 120 mm; el riel corre a lo largo). Pruebas de banco y riel; NO es un gabinete."""
    W, H = 176.0, 100.0
    m = 8.0
    P = rbox(W + 2 * m, H + 2 * m, 3.0, 5.0, W / 2, H / 2, 0)
    pts = [(3.5, 3.5), (172.5, 3.5), (3.5, 96.5), (172.5, 96.5)]
    for (hx, hy) in pts:
        P = P + cyl(3.4, 8.0, hx, hy, 2.5)
    for (hx, hy) in pts:
        P = P - cyl(1.35, 12.0, hx, hy, 1.0)
    for y in (H / 2 - 25.0, H / 2 + 25.0):
        for x in (W / 2 - 60.0, W / 2 + 60.0):
            P = P - cyl(1.7, 6.0, x, y, -1)
    return P

# ---- cajas de las placas: se dibujan con placas.json (tools/conectores_caja.py lo saca de KiCad)
# Marco de la caja: vista desde arriba, x a la derecha, y HACIA ARRIBA. KiCad cuenta la Y hacia abajo: y_caja = alto - y_placa.
# Olvidar ese cambio deja la caja EN ESPEJO (pasó en la primera versión): ensamble.py lo vigila.
PLACAS = json.load(open(os.path.join(HERE, "placas.json"), encoding="utf-8"))
CAJA_PARED = 2.4
CAJA_HOLG = 0.8                      # holgura alrededor de la placa por lado [H]
CAJA_POSTE = 6.0                     # altura de los postes bajo la placa
CAJA_PISO = 3.0
SENSE = ("agua", "peso", "temp", "pulso", "corriente")                          # tarjetas de 50 x 50: una sola caja y una sola tapa para las cinco
CAJA_ALTO_DE = {**{"sense_" + k: 20.0 for k in SENSE}, "plc_cerebro": 23.0}  # caja baja: la pantalla enchufada queda a ~16.6 mm de la placa y debe verse de cerca
CAJA_ALTO_INT = 30.0                 # espacio sobre la placa: bornas KF128 (≈11 mm), relé G2RL (≈16 mm) [H: medir con las piezas]
GRUESO_PLACA = 1.6
CAJA_Z0 = CAJA_PISO + CAJA_POSTE + GRUESO_PLACA      # cara superior de la placa
DIN_X, DIN_Y = 60.0, 25.0            # tornillos de los dos clips DIN: el riel corre a lo largo de la caja

def alto_int(carpeta): return CAJA_ALTO_DE.get(carpeta, CAJA_ALTO_INT)

def _dims(carpeta):
    W, H = PLACAS[carpeta]["ancho"], PLACAS[carpeta]["alto"]
    e = CAJA_HOLG + CAJA_PARED
    return W, H, e, W + 2 * e, H + 2 * e

def _tornillos_tapa(carpeta):
    """Los 4 tornillos de la tapa van en orejas POR FUERA de las paredes cortas: por dentro no dejarían entrar la placa, y en las paredes
    largas taparían la entrada de los cables a las bornas."""
    W, H, e, _, _ = _dims(carpeta)
    return [(x, y) for x in (-e - 2.0, W + e + 2.0) for y in (H / 2 - 12.0, H / 2 + 12.0)]

def _orejas(carpeta, h):
    W, H, e, _, _ = _dims(carpeta); q = None
    for (x, y) in _tornillos_tapa(carpeta):
        o = cyl(3.0, h, x, y) + bb(min(x, -e + 1 if x < 0 else W + e - 1), max(x, -e + 1 if x < 0 else W + e - 1), y - 3.0, y + 3.0, 0, h)
        q = o if q is None else q + o
    return q

def ventanas(carpeta):
    """Ventana (pared, desde, hasta, z bajo, z alto) de cada conector que da al exterior; coordenadas de la caja. pared: 'y0', 'y1', 'x0', 'x1'."""
    P = PLACAS[carpeta]; W, H = P["ancho"], P["alto"]; sal = []
    for c in P["conectores"]:
        x0, y0, x1, y1 = c["caja"]; h = c["huella"]
        if h.startswith("TerminalBlock"): m, z = 0.0, (-0.5, 13.0)       # sin margen: queda una costilla de ~1.8 mm entre bornas
        elif h.startswith("USB_C"): m, z = 2.2, (-2.4, 6.0)              # cabe el cuerpo del cable, no solo el metal
        elif h.startswith(("JST_XH", "JST_VH")): m, z = 0.5, (0.0, 14.0)  # el cable sale por arriba del conector y dobla
        elif h.startswith("RJ45"): m, z = 1.8, (-0.5, 15.0)
        else: continue                                                    # puentes de soldadura y conectores internos
        if h.startswith("RJ45"): pared, a, b = "x1", H - y1, H - y0
        elif y0 < H - y1: pared, a, b = "y1", x0, x1
        else: pared, a, b = "y0", x0, x1
        sal.append({"ref": c["ref"], "pared": pared, "a": a - m, "b": b + m, "z0": CAJA_Z0 + z[0], "z1": CAJA_Z0 + z[1]})
    return sal

def caja_modulo(carpeta, disipador=False):
    """Caja de una placa de la familia Rack o PLC: 4 postes M3 en los agujeros reales, una ventana por conector, 4 orejas de tapa por
    fuera de las paredes cortas y agujeros para dos clips de riel DIN (avellanados por dentro). Los letreros de cada
    borne van grabados arriba de su ventana (rotulos.py). Con disipador=True el piso lleva la ventana de la barra de aluminio (ver disipador)."""
    W, H, e, OW, OH = _dims(carpeta)
    alto = CAJA_Z0 + alto_int(carpeta); fz = carpeta == "plc_fuerza"
    postes = [(x, y) for x, y in PLACAS[carpeta]["agujeros"] if not (fz and _en_barra_fuerza(x, H - y))]      # los 3 tornillos de en medio aprietan contra la barra
    P = rbox(OW, OH, alto, 4.0, W / 2, H / 2, 0) + _orejas(carpeta, alto) - rbox(OW - 2 * CAJA_PARED, OH - 2 * CAJA_PARED, alto, 2.5, W / 2, H / 2, CAJA_PISO)
    for (hx, hy) in postes:
        P = P + cyl(3.4, CAJA_POSTE + 0.5, hx, H - hy, CAJA_PISO - 0.5)
    for (hx, hy) in postes:
        P = P - cyl(1.35, 12.0, hx, H - hy, 1.0)
    for (bx, by) in _tornillos_tapa(carpeta):
        P = P - cyl(1.3, 12.0, bx, by, alto - 12.0)
    for v in ventanas(carpeta):
        if v["pared"] == "x1":                                             # el RJ45 asoma del borde: canal en la pared para bajar la placa
            P = P - bb(W + CAJA_HOLG - 0.5, W + e + 1, v["a"], v["b"], v["z0"], v["z1"]) - bb(W + CAJA_HOLG - 0.5, W + CAJA_HOLG + 1.2, v["a"], v["b"], v["z0"], alto + 1)
        elif v["pared"] == "y1": P = P - bb(v["a"], v["b"], H + CAJA_HOLG - 0.5, H + e + 1, v["z0"], v["z1"])
        else: P = P - bb(v["a"], v["b"], -e - 1, -CAJA_HOLG + 0.5, v["z0"], v["z1"])
    if fz:                                                                 # barra por el piso, disipador de aletas por debajo y dos patas que llevan los clips DIN
        x0, x1, y0, y1 = FZ_BARRA
        P = P - bb(x0 - 0.6, x1 + 0.6, y0 - 0.6, y1 + 0.6, -1, CAJA_PISO + 1)
        for x, y in FZ_TORN + FZ_PATAS: P = P - tornillo_avellanado(1.7, 3.2, CAJA_PISO, x, y)
    elif disipador:                                                        # los clips DIN van en la placa de aluminio, no en el piso
        x0, x1, y0, y1 = DIS_BARRA
        P = P - bb(x0 - 0.6, x1 + 0.6, y0 - 0.6, y1 + 0.6, -1, CAJA_PISO + 1)
        for x, y in DIS_TORN: P = P - tornillo_avellanado(1.7, 3.2, CAJA_PISO, x, y)
    else:
        for x in (W / 2 - DIN_X, W / 2 + DIN_X):
            for y in (H / 2 - DIN_Y, H / 2 + DIN_Y): P = P - tornillo_avellanado(1.7, 3.2, CAJA_PISO, x, y)
    import rotulos
    return P - rotulos.letras(carpeta, fuera=0.5)

# Disipador de la Rack 16 rev B. Las islas de cobre de los 16 transistores (cara de abajo) quedan en x 32.1-169, y 63-77.4 de la caja.
DIS_BARRA = (32.0, 169.0, 63.5, 77.0)     # barra de aluminio de 137 x 13.5 mm bajo las islas
DIS_BARRA_Z = 6.35                        # solera comercial de 1/4 de pulgada; queda a 2.65 mm de la placa: almohadilla térmica AISLANTE de 3 mm comprimida
DIS_PLACA_T = 3.0
DIS_TORN = [(14.0, 14.0), (162.0, 14.0), (14.0, 56.0), (162.0, 56.0)]

def disipador():
    """Barra, almohadilla y placa trasera de aluminio en su lugar (coordenadas de la caja; la placa queda debajo del piso, z < 0). No se imprimen."""
    W, H, _, OW, OH = _dims("rack16"); x0, x1, y0, y1 = DIS_BARRA; T = -DIS_PLACA_T
    placa = rbox(OW, OH, DIS_PLACA_T, 4.0, W / 2, H / 2, T)
    for x, y in DIS_TORN: placa = placa - cyl(1.25, 9.0, x, y, T - 1)                                       # roscar M3
    for x in (W / 2 - DIN_X, W / 2 + DIN_X):
        for y in (H / 2 - DIN_Y, H / 2 + DIN_Y - 16.0): placa = placa - cyl(1.25, 9.0, x, y, T - 1)          # clips DIN, roscar M3
    barra = bb(x0, x1, y0, y1, 0.0, DIS_BARRA_Z)
    for x in (x0 + 8, (x0 + x1) / 2, x1 - 8):
        placa = placa - cyl(1.7, 9.0, x, (y0 + y1) / 2, T - 1); barra = barra - cyl(1.25, 5.0, x, (y0 + y1) / 2, -0.01)
    return {"placa_aluminio": placa, "barra_aluminio": barra, "almohadilla": bb(x0, x1, y0, y1, DIS_BARRA_Z, CAJA_PISO + CAJA_POSTE - 0.05)}

# PLC Fuerza: las aletas metálicas (+V) de los 8 interruptores bajan por vías a la cara de abajo, en y 66-73 de la caja.
FZ_BARRA = (2.0, 172.0, 46.6, 78.35)      # solera de aluminio de 5/16 x 1-1/4 de pulgada (7.94 x 31.75 mm), 170 mm de largo
FZ_BARRA_Z = 7.94                         # queda a 1.06 mm de la placa: lámina térmica AISLANTE de 1.5 mm comprimida (la barra va aislada de +V)
FZ_SINK = (12.0, 164.0, 8.0, 92.0)        # disipador extruido de 152 x 84 mm, base de 4 mm y aletas de 16 mm, por fuera de la caja
FZ_BASE, FZ_ALETA, FZ_PASO = 4.0, 16.0, 8.0
FZ_TORN = [(20.0, 16.0), (156.0, 16.0), (20.0, 88.0), (156.0, 88.0)]      # piso contra disipador, roscar M3 en el aluminio
FZ_PATAS = [(9.0 if y < 40 else 7.5, y) for y in (18.0, 88.0)] + [(167.0 if y < 40 else 168.5, y) for y in (18.0, 88.0)]
FZ_PATA_H = FZ_BASE + FZ_ALETA + 4.0      # 4 mm de aire entre las aletas y el riel o el tablero

def _en_barra_fuerza(x, y):
    x0, x1, y0, y1 = FZ_BARRA
    return x0 < x < x1 and y0 < y < y1

def disipador_fuerza():
    """Barra, lámina aislante y disipador de aletas del PLC Fuerza en su lugar (coordenadas de la caja). No se imprimen.
    Las aletas corren a lo alto (eje y de la caja), con el riel DIN horizontal el aire sube entre ellas."""
    x0, x1, y0, y1 = FZ_BARRA; sx0, sx1, sy0, sy1 = FZ_SINK
    sink = bb(sx0, sx1, sy0, sy1, -FZ_BASE, 0.0); n = int((sx1 - sx0) // FZ_PASO)
    for i in range(n + 1): sink = sink + bb(sx0 + i * FZ_PASO, sx0 + i * FZ_PASO + 1.6, sy0, sy1, -FZ_BASE - FZ_ALETA, -FZ_BASE + 0.1) if sx0 + i * FZ_PASO + 1.6 <= sx1 else sink
    for x, y in FZ_TORN: sink = sink - cyl(1.25, 9.0, x, y, -8.0)
    barra = bb(x0, x1, y0, y1, 0.0, FZ_BARRA_Z)
    for hx, hy in PLACAS["plc_fuerza"]["agujeros"]:
        if _en_barra_fuerza(hx, 100.0 - hy): barra = barra - cyl(1.25, 7.0, hx, 100.0 - hy, 1.5)
    for x in (30.0, 146.0): barra = barra - cyl(1.25, 5.0, x, 52.0, -0.01); sink = sink - cyl(1.7, 30.0, x, 52.0, -25.0)
    return {"disipador_aletas": sink, "barra_aluminio": barra, "lamina_aislante": bb(x0, x1, y0, y1, FZ_BARRA_Z, CAJA_PISO + CAJA_POSTE - 0.05)}

def pata_fuerza():
    """Pata del PLC Fuerza (se imprimen dos): separa la caja del riel para que respire el disipador y lleva los tornillos de un clip DIN por lado."""
    _, H, _, _, OH = _dims("plc_fuerza"); w = 13.0
    P = rbox(w, OH, FZ_PATA_H, 3.0, w / 2, H / 2, 0)
    P = P - bb(2.4, w - 2.4, 26.0, 80.0, 3.0, FZ_PATA_H - 3.0)                                             # hueco: aligera y deja pasar aire de lado
    for x, y in FZ_PATAS[:2]: P = P - cyl(1.3, 14.0, x + 3.2, y, FZ_PATA_H - 13.0)
    for y in (H / 2 - 41.0, H / 2 - 9.0, H / 2 + 9.0, H / 2 + 41.0): P = P - cyl(1.3, 2.4 if 26 < y < 80 else 10.0, w / 2, y, -0.01)
    return P

def patas_montadas():
    """Las dos patas en su sitio, para revisar choques y para las fotos."""
    W, _, e, _, _ = _dims("plc_fuerza"); p = pata_fuerza().translate([-e, 0, -FZ_PATA_H])
    return p + p.mirror([1, 0, 0]).translate([W, 0, 0])

def tapa_plc_fuerza():
    """Tapa del PLC Fuerza: los 8 LED del panel y dos filas de ranuras sobre los interruptores y la entrada."""
    P = tapa_modulo("plc_fuerza", LED_RACK)
    for y in (50.0, 70.0):
        for i in range(25): P = P - bb(16.0 + 6.0 * i - 1.25, 16.0 + 6.0 * i + 1.25, y - 7.0, y + 7.0, -1, 5)
    return P

# Pantalla del Cerebro: módulo SPI de 2.8" (86 x 50 mm) enchufado en J17; el conector queda a la derecha de la pantalla
PANTALLA_MODULO = (47.5, 133.5, 26.5, 76.5)
PANTALLA_VISTA = (59.0, 120.0, 28.5, 74.5)      # ventana de 61 x 46 mm para un área activa de 57.6 x 43.2 mm [H: medir el módulo comprado]
PANTALLA_ALTO = 16.6                            # cara de la pantalla sobre la placa: zócalo 8.5 + peine 2.5 + tarjeta 1.6 + vidrio 4 [H]

def tapa_plc_cerebro():
    """Tapa del PLC Cerebro: ventana de la pantalla con marco hundido hasta el vidrio, LED del panel y agujero del botón RUN/STOP."""
    P = tapa_modulo("plc_cerebro", LED_PLC, ("SW3",)); x0, x1, y0, y1 = PANTALLA_VISTA; f = alto_int("plc_cerebro") - PANTALLA_ALTO - 0.6
    cono = lambda m, za, zb, k: M.hull(bb(x0 - m, x1 + m, y0 - m, y1 + m, za, za + 0.05) + bb(x0 - m - k, x1 + m + k, y0 - m - k, y1 + m + k, zb - 0.05, zb))      # paredes inclinadas: la pantalla se ve y se toca de lado
    return P + cono(1.8, -f, 0.2, 5.5) - cono(0.0, -f - 0.01, 2.41, 7.0)

def tapa_modulo(carpeta, leds, botones=()):
    """Tapa con 4 agujeros avellanados M3, una ventana sobre los LED indicados y un agujero de 6.4 mm sobre cada botón indicado."""
    W, H, _, OW, OH = _dims(carpeta); t = 2.4
    P = rbox(OW, OH, t, 4.0, W / 2, H / 2, 0) + _orejas(carpeta, t)
    for (bx, by) in _tornillos_tapa(carpeta):
        P = P - tornillo_avellanado(1.7, 3.2, t, bx, by)
    q = [l["pos"] for l in PLACAS[carpeta]["leds"] if l["ref"] in leds]
    if len(q) != len(leds): raise SystemExit("%s: faltan LED en placas.json" % carpeta)
    xs, ys = [a[0] for a in q], [H - a[1] for a in q]
    P = P - bb(min(xs) - 2.5, max(xs) + 2.5, min(ys) - 2.5, max(ys) + 2.5, -1, t + 1)
    for b in PLACAS[carpeta]["botones"]:
        if b["ref"] in botones: P = P - cyl(3.2, t + 2, b["pos"][0], H - b["pos"][1], -1)
    return P

def tapa_rack_ventilada():
    """Tapa de cualquier caja AP Rack con 2 filas de ranuras de 2.5 mm sobre la zona que se calienta (relés de la RL4, transistores de la Rack 16 y LED8)."""
    P = tapa_modulo("rack16", LED_RACK)
    for y in (57.0, 74.0):
        for i in range(23): P = P - bb(35.0 + 6.0 * i - 1.25, 35.0 + 6.0 * i + 1.25, y - 7.0, y + 7.0, -1, 5)
    return P

LED_RACK = ["DP%d" % i for i in range(1, 9)]
LED_PLC = LED_RACK + ["DLK", "DPW"]

def caja_rack():
    """Caja del módulo AP Rack 16 (176 x 100 mm). Los demás módulos tienen la suya: las bornas no están en el mismo sitio."""
    return caja_modulo("rack16")

def caja_sense():
    """Caja de cualquier tarjeta AP Sense (50 x 50): bornas atrás, puerto al frente y un clip DIN corto por debajo. Una pared abierta sirve para las cinco."""
    W, H, e, OW, OH = _dims("sense_agua"); alto = CAJA_Z0 + alto_int("sense_agua")
    P = rbox(OW, OH, alto, 4.0, W / 2, H / 2, 0) + _orejas("sense_agua", alto) - rbox(OW - 2 * CAJA_PARED, OH - 2 * CAJA_PARED, alto, 2.5, W / 2, H / 2, CAJA_PISO)
    for x, y in PLACAS["sense_agua"]["agujeros"]: P = P + cyl(3.4, CAJA_POSTE + 0.5, x, H - y, CAJA_PISO - 0.5)
    for x, y in PLACAS["sense_agua"]["agujeros"]: P = P - cyl(1.35, 12.0, x, H - y, 1.0)
    for x, y in _tornillos_tapa("sense_agua"): P = P - cyl(1.3, 12.0, x, y, alto - 12.0)
    for v in ("y1", "y0"):                                                       # la ventana más ancha y más alta que piden las cinco
        q = [w for k in SENSE for w in ventanas("sense_" + k) if w["pared"] == v]; a, b, z0, z1 = min(w["a"] for w in q), max(w["b"] for w in q), min(w["z0"] for w in q), max(w["z1"] for w in q)
        P = P - (bb(a, b, H + CAJA_HOLG - 0.5, H + e + 1, z0, z1) if v == "y1" else bb(a, b, -e - 1, -CAJA_HOLG + 0.5, z0, z1))
    for y in (H / 2 - DIN_CORTO, H / 2 + DIN_CORTO): P = P - tornillo_avellanado(1.7, 3.2, CAJA_PISO, W / 2, y)
    return P

def tapa_sense():
    """Tapa de las tarjetas AP Sense con ventana para sus dos LED."""
    return tapa_modulo("sense_pulso", ["D1", "D5"])

DIN_CORTO = 12.0
def clip_din_corto():
    """Clip de riel DIN para la caja AP Sense: tornillos a 24 mm, por dentro de los ganchos."""
    p = gancho_din(20.0, 0.0)
    for s in (-1, 1): p = p - cyl(1.25, 8.0, s * DIN_CORTO, 0, -1)
    return p

def tapa_caja_rack():
    """Tapa de cualquier caja AP Rack: los 8 LED del panel están en el mismo sitio en los seis módulos."""
    return tapa_modulo("rack16", LED_RACK)

def union_cajas_rack():
    """Puente de 2 piezas de ancho para unir dos cajas AP Rack lado a lado (las paredes cortas quedan a 12 mm) con un canal de 10 x 5 mm para el cable AP LINK
    entre el conector SIGUE de una y el ENTRA de la siguiente. Se atornilla con 4 tornillos M3 a las paredes (tuercas en las ranuras)."""
    P = rbox(40.0, 28.0, 3.0, 3.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P = P - cyl(1.7, 6.0, sx * 14.0, sy * 9.0, -1)
    P = P - bb(-5.0, 5.0, -14.0, 14.0, 1.5, 3.1)                      # canal de 1.5 mm de fondo para el cable
    return P

def caja_plc():
    """Caja del AP PLC C24 rev B (200 x 100 mm). Sirve para la rev A, que tiene los mismos conectores menos la borna J16 de RS-485."""
    return caja_modulo("plcb")

def tapa_caja_plc():
    """Tapa de la caja del AP PLC C24: ventana de los LED del panel, energía y enlace, y agujero para el botón RUN/STOP."""
    return tapa_modulo("plcb", LED_PLC, ("SW3",))

# ---- AP Home en dos piezas: caja aislante de la POTENCIA MINI (127 V) y caja del CEREBRO (baja tensión)
HM_PARED, HM_HOLG, HM_PISO = 1.8, 0.5, 2.0
MINI_POSTE, MINI_INT = 3.5, 20.3        # patas de 1.9 mm bajo la placa; la fuente HLK-2M05 llega a 19.2 mm sobre ella
MINI_Z0 = HM_PISO + MINI_POSTE + GRUESO_PLACA
MINI_ALTO = MINI_Z0 + MINI_INT
CER_POSTE, CER_INT = 4.5, 14.0          # conector XH con su cable puesto: ~10 mm más el doblez [H: medir]
CER_Z0 = HM_PISO + CER_POSTE + GRUESO_PLACA
CER_ALTO = CER_Z0 + CER_INT
HM_TAPA = 1.8

def _borde(W, H, h, z=0.0, dentro=0.0, r=2.5):
    e = HM_HOLG + HM_PARED - dentro
    return rbox(W + 2 * e, H + 2 * e, h, max(r - dentro, 0.6), W / 2, H / 2, z)

def _orejas_mini():
    """Tornillos de la tapa POR FUERA de la caja: ningún metal que se pueda tocar atraviesa la pared aislante."""
    H = PLACAS["home_potencia_mini"]["alto"]; y = HM_HOLG + HM_PARED + 2.4
    return [(26.0, H + y), (8.0, -y), (38.0, -y)]

def caja_home_mini():
    """Caja aislante de AP Home POTENCIA MINI. Dos postes M3 ciegos (queda 1 mm de plástico debajo del tornillo), una entrada por borna de
    10.3 mm (menos que el dedo de prueba de 12 mm) y la salida del cable de baja tensión en la pared OPUESTA a la red."""
    P = PLACAS["home_potencia_mini"]; W, H = P["ancho"], P["alto"]
    c = _borde(W, H, MINI_ALTO)
    for (x, y) in _orejas_mini():
        c = c + cyl(3.2, MINI_ALTO, x, y) + bb(x - 2.0, x + 2.0, min(y, H / 2), max(y, H / 2), 0, MINI_ALTO)
    c = c - _borde(W, H, MINI_ALTO, HM_PISO, HM_PARED)
    for (x, y) in P["agujeros"]:
        c = c + cyl(3.0, MINI_POSTE + 0.3, x, H - y, HM_PISO - 0.3)
    for (x, y) in P["agujeros"]:
        c = c - cyl(1.25, 10.0, x, H - y, 1.0)
    for (x, y) in _orejas_mini():
        c = c - cyl(1.25, 12.0, x, y, MINI_ALTO - 10.0)
    for k in P["conectores"]:
        a, _, b, _ = k["caja"]
        if k["ref"] == "J4": c = c - bb(a, b, -5, 0, MINI_Z0 + 5.0, MINI_Z0 + 13.0)
        else: c = c - bb(a, b, H, H + 5, MINI_Z0, MINI_Z0 + 9.0)
    return c

def tapa_home_mini():
    """Tapa de la caja de la POTENCIA MINI: 3 tornillos M3 en las orejas y un reborde que centra y alarga el camino por la superficie."""
    P = PLACAS["home_potencia_mini"]; W, H = P["ancho"], P["alto"]
    t = _borde(W, H, HM_TAPA)
    for (x, y) in _orejas_mini():
        t = t + cyl(3.2, HM_TAPA, x, y) + bb(x - 2.0, x + 2.0, min(y, H / 2), max(y, H / 2), 0, HM_TAPA)
    # en el marco de montaje la tapa mira hacia abajo; se imprime volteada (reborde hacia arriba), por eso x va espejada
    t = t + (_borde(W, H, 0.9, HM_TAPA - 0.1, HM_PARED + 0.2) - _borde(W, H, 3.0, HM_TAPA - 1, HM_PARED + 1.4))
    for (x, y) in _orejas_mini():
        t = t - cyl(1.7, 6, x, y, -1) - M.cylinder(1.5, 3.2, 1.7, SEG).translate([x, y, -0.01])
    return t.mirror([1, 0, 0]).translate([W, 0, 0])

def caja_home_cerebro():
    """Caja del CEREBRO (solo baja tensión): 2 postes M3, 2 apoyos del lado de la antena (sin metal cerca) y salida para el cable de 4 hilos."""
    P = PLACAS["home_cerebro"]; W, H = P["ancho"], P["alto"]
    c = _borde(W, H, CER_ALTO, r=4.0) - _borde(W, H, CER_ALTO, HM_PISO, HM_PARED, r=4.0)
    for (x, y) in P["agujeros"]:
        c = c + cyl(3.2, CER_POSTE + 0.3, x, H - y, HM_PISO - 0.3)
    for (x, y) in P["agujeros"]:
        c = c - cyl(1.25, 10.0, x, H - y, 1.0)
    for x in (2.0, W - 2.0):
        c = c + bb(x - 2.6, x + 2.6, -0.8, 3.0, HM_PISO - 0.3, HM_PISO + CER_POSTE)
    j = [k for k in P["conectores"] if k["ref"] == "J1"][0]["caja"]
    c = c - bb(j[0], j[2], H, H + 5, CER_Z0 + 4.0, CER_Z0 + 12.0)
    return c - bb(13.7, 28.3, -HM_HOLG - 1.3, 0, CER_ALTO - 5.2, CER_ALTO - 2.8)          # ranura ciega para la uña de la tapa

def tapa_home_cerebro():
    """Tapa del CEREBRO: uña del lado de la antena, 2 columnas que aprietan la placa con tornillos M3 x 20, 2 tubos de luz y el agujero del botón."""
    P = PLACAS["home_cerebro"]; W, H = P["ancho"], P["alto"]; f = HM_TAPA; t = _borde(W, H, f, r=4.0)
    col = None
    for (x, y) in P["agujeros"]:
        q = cyl(3.2, CER_INT + 0.1, x, H - y, f - 0.1) + cyl(4.2, 3.0, x, H - y, f - 0.1)
        col = q if col is None else col + q
    t = t + (col ^ bb(-0.2, W + 0.2, -0.2, H + 0.2, 0, 60))
    for l in P["leds"]:
        x, y = l["pos"][0], H - l["pos"][1]
        t = t + cyl(2.4, CER_INT - 1.5 + 0.1, x, y, f - 0.1) - cyl(1.2, 40, x, y, -1)
    b = P["botones"][0]["pos"]
    t = t - cyl(3.2, 6, b[0], H - b[1], -1)
    for (x, y) in P["agujeros"]:
        t = t - cyl(1.7, 40, x, H - y, -1) - cyl(3.1, 2.0, x, H - y, -0.01)
    t = t + bb(14.0, 28.0, -HM_HOLG + 0.15, -HM_HOLG + 1.55, f - 0.1, f + 5.0) + bb(14.0, 28.0, -HM_HOLG - 1.0, -HM_HOLG + 0.3, f + 3.2, f + 4.8)
    return t.mirror([1, 0, 0]).translate([W, 0, 0])

def boton_home_cerebro():
    """Botón suelto: vástago de 5.8 mm que asoma por la tapa, pestaña que lo retiene y varilla que llega al pulsador de la placa."""
    libre = CER_INT - 1.5                                                # del pulsador (1.5 mm de alto) a la cara interior de la tapa
    return cyl(2.9, HM_TAPA + 1.1) + cyl(4.4, 1.2, 0, 0, HM_TAPA + 1.0) + cyl(1.6, libre - 0.6, 0, 0, HM_TAPA + 1.0)


def clip_din_atornillable():
    """Clip de riel DIN TS35 que se atornilla (2 x M3) a una bandeja; se imprime plano con los ganchos hacia arriba."""
    L = 20.0
    pieza = gancho_din(L, 0.0)
    for sx in (-1, 1):
        pieza = pieza - cyl(1.7, 8.0, sx * 25.0, 0, -1)
    return pieza

def riel_demo(longitud=60.0):
    """Tramo de riel TS35x7.5 de pruebas de ajuste, impreso al revés (labios sobre la cama). NO soporta carga."""
    y0, y1 = -longitud / 2, longitud / 2
    pieza = bb(-17.5, 17.5, y0, y1, 0, 1.0)                                        # labios (el riel real los tiene arriba)
    pieza = pieza + bb(-13.5, -12.5, y0, y1, 0, DIN_PROF) + bb(12.5, 13.5, y0, y1, 0, DIN_PROF)
    pieza = pieza + bb(-13.5, 13.5, y0, y1, DIN_PROF - DIN_LABIO, DIN_PROF)         # alma
    return pieza - bb(-12.5, 12.5, y0 - 1, y1 + 1, -1, 1.01)

def placa_pulsadores(n=1):
    """Tapa de pared para chalupa sencilla (caja de 2 x 4 pulgadas; tornillos a 82.55 mm [CG]) con n = 1, 2 o 3 pulsadores
    de 16 mm y una ventana de luz de 3 mm junto a cada uno. Para los pulsadores de AP Home (entradas remotas de bajo voltaje)."""
    W, H, t = 70.0, 115.0, 3.0
    pieza = rbox(W, H, t, 4.0)
    for sy in (-1, 1):
        pieza = pieza - tornillo_avellanado(1.9, 3.6, t, 0, sy * 41.275)
    paso = 30.0
    for i in range(n):
        y = (i - (n - 1) / 2) * paso
        pieza = pieza - cyl(8.15, t + 2, 0, y, -1) - cyl(1.6, t + 2, 0, y + 12.0, -1)
    return pieza

def caja_registro_home():
    """Soporte para fijar la placa AP Home original (55 x 80 mm, 2 agujeros M3) dentro de una caja de registro: base con 2 postes en los
    agujeros reales de la placa (gen/make.py de home: (51.5, 3.5) y (3.6, 76.2), Y espejado) y 2 orejas de tornillo."""
    W, H, m = 55.0, 80.0, 2.5
    pts = [(51.5, H - 3.5), (3.6, H - 76.2)]
    P = rbox(W + 2 * m, H + 2 * m + 16.0, 2.4, 3.0, W / 2, H / 2, 0)
    for (hx, hy) in pts:
        P = P + cyl(3.4, 6.0, hx, hy, 2.0)
    for (hx, hy) in pts:
        P = P - cyl(1.35, 10.0, hx, hy, 1.0)
    for y in (-m - 4.0, H + m + 4.0):
        P = P - tornillo_avellanado(2.15, 4.0, 2.4, W / 2, y)
    return P

# ---------------------------------------------------------------- modelos de referencia (no imprimibles): cables y conectores
def ref_cable_usbc(largo=120.0):
    return {"cable": cyl_y(1.8, largo, 0.0, 0, USBC_PLUG[1] / 2),
            "conector": bb(-USBC_PLUG[0] / 2, USBC_PLUG[0] / 2, -18.0, 0, 0, USBC_PLUG[1]),
            "bota": rbox(USBC_PLUG[0] + 3.0, 22.0, USBC_PLUG[1] + 3.0, 1.4, 0, 7.0, -1.5)}

def ref_cable_sensor_m8(largo=150.0):
    return {"cable": cyl_y(2.0, largo + 9.0, -9.0, 0, 5.0),
            "conector": cyl_y(5.0, 9.0, -18.0, 0, 5.0) + cyl_y(4.2, 14.0, -32.0, 0, 5.0)}

def ref_cable_24v(largo=100.0):
    return {"rojo": cyl_y(1.6, largo, 0, -2.0, 1.6), "negro": cyl_y(1.6, largo, 0, 2.0, 1.6),
            "punteras": cyl_y(1.2, 8.0, -8.0, -2.0, 1.6) + cyl_y(1.2, 8.0, -8.0, 2.0, 1.6)}

def ref_cable_aplink(largo=200.0):
    """Cable AP LINK de 4 hilos con conector JST XH en cada extremo (modelo visual, 1 a 1)."""
    z = 3.0
    hilos = sum((cyl_y(0.6, largo, 0, x, z) for x in (-3.75, -1.25, 1.25, 3.75)), M())
    forro = rbox(12.0, largo * 0.9, 5.0, 1.5, 0, largo / 2, z - 2.5)
    c1 = bb(-5.5, 5.5, -12.0, 0, 0, 7.0)
    c2 = bb(-5.5, 5.5, largo, largo + 12.0, 0, 7.0)
    return {"hilos": hilos, "forro": forro, "conector_entra": c1, "conector_sigue": c2}

def ref_borne_enchufable(polos=3):
    cuerpo = rbox(polos * KF_PASO, KF_FONDO, KF_ALTO, 0.8)
    for i in range(polos):
        cuerpo = cuerpo - box(2.6, 2.6, 3.0, (i - (polos - 1) / 2) * KF_PASO, KF_FONDO / 2 - 0.5, 2.0)
    return {"cuerpo": cuerpo, "tornillos": sum((cyl(1.6, 1.0, (i - (polos - 1) / 2) * KF_PASO, 0, KF_ALTO) for i in range(polos)), M())}

def ref_bateria_cr2032():
    return {"pila": cyl(CR2032[0] / 2, CR2032[1])}

# ---------------------------------------------------------------- catálogo
IMPRIMIBLES = [
    # id, nombre, función, constructor, material sugerido, notas
    ("AP-ACC-001", "clip_cable_4mm", "Abrazadera omega a tornillo para cable de 4 mm", lambda: clip_cable(4.0), "PETG o ABS", "M3 avellanada"),
    ("AP-ACC-002", "clip_cable_6mm", "Abrazadera omega a tornillo para cable de 6 mm", lambda: clip_cable(6.0), "PETG o ABS", "M3 avellanada"),
    ("AP-ACC-003", "clip_cable_8mm", "Abrazadera omega a tornillo para cable de 8 mm", lambda: clip_cable(8.0), "PETG o ABS", "M3 avellanada"),
    ("AP-ACC-004", "base_brida", "Base para brida de plástico de hasta 4.8 mm de ancho", base_brida, "PETG o ABS", "2 tornillos M3 o cinta de doble cara"),
    ("AP-ACC-005", "hebilla_velcro_20", "Hebilla de paso para cinta de gancho y felpa de 20 mm", hebilla_velcro, "PETG", "reusable"),
    ("AP-ACC-006", "peine_cables_8", "Peine organizador de 8 conductores de hasta 4 mm", peine_cables, "PETG o ABS", "2 tornillos M3"),
    ("AP-ACC-007", "clip_riel_3cables", "Sujetacables de riel DIN TS35 para 3 cables de 6 mm", clip_riel_cable, "PETG o ABS", "encaja a presión; verificar el diente con el riel real"),
    ("AP-ACC-008", "tope_riel_din", "Tope final de riel DIN TS35 con tornillo M4", tope_riel, "PETG o ABS", "el tornillo M4 aprieta contra el riel"),
    ("AP-ACC-009", "etiquetero_riel", "Portaetiquetas de riel DIN (etiqueta de 30 x 12 mm)", etiquetero_riel, "PETG", "etiqueta de papel o PET en la ranura"),
    ("AP-ACC-010", "cubierta_bornera_2p", "Cubierta para bornera KF128-5.08 de 2 polos", lambda: cubierta_bornera(2), "PETG o ABS", "medidas de la bornera por confirmar con la pieza"),
    ("AP-ACC-011", "cubierta_bornera_3p", "Cubierta para bornera KF128-5.08 de 3 polos", lambda: cubierta_bornera(3), "PETG o ABS", "medidas de la bornera por confirmar con la pieza"),
    ("AP-ACC-012", "alivio_usbc", "Alivio de tensión (bota) para cable USB-C", alivio_usbc, "TPU 95A o PETG", "se pega al conector con adhesivo flexible"),
    ("AP-ACC-013", "tapon_usbc", "Tapón antipolvo para el receptáculo USB-C", tapon_usbc, "TPU 95A", "ajuste por fricción"),
    ("AP-ACC-014", "portapila_cr2032", "Portapila CR2032 con canal para el cable del conector de batería", portapila, "PETG", "se sujeta con brida; no es un portapila con contactos"),
    ("AP-ACC-015", "portapila_cr1220", "Portapila CR1220 con canal para el cable del conector de batería", lambda: portapila(CR1220), "PETG", "se sujeta con brida"),
    ("AP-ACC-016", "separador_m3_8mm", "Separador M3 de 8 mm con asiento hexagonal", separador_m3, "PETG o ABS", "para pruebas de banco"),
    ("AP-ACC-017", "bandeja_7r_banco", "Bandeja de banco para la placa 7R Tour con 4 postes M3", bandeja_7r, "PETG o ABS", "los 4 postes están en los agujeros reales de la placa; no es un gabinete"),
    ("AP-ACC-018", "pasacables_pg7", "Pasacables flexible para agujero de 12.5 mm y cable de 6 mm", pasacables, "TPU 95A", "con rendija para meter el cable"),
    ("AP-ACC-019", "soporte_sensor_m12", "Escuadra para sensor cilíndrico M12", soporte_sensor, "PETG o ABS", "para M8 usar d = 8"),
    ("AP-ACC-021", "placa_pulsadores_1", "Tapa de pared de chalupa con 1 pulsador de 16 mm y ventana de luz", lambda: placa_pulsadores(1), "PETG o ABS", "chalupa de 2 x 4 pulgadas; tornillos a 82.55 mm por confirmar"),
    ("AP-ACC-022", "placa_pulsadores_2", "Tapa de pared de chalupa con 2 pulsadores", lambda: placa_pulsadores(2), "PETG o ABS", "para Home Switch de varios circuitos (un módulo por pulsador)"),
    ("AP-ACC-023", "placa_pulsadores_3", "Tapa de pared de chalupa con 3 pulsadores", lambda: placa_pulsadores(3), "PETG o ABS", "idem"),
    ("AP-ACC-024", "soporte_home_registro", "Base para fijar la placa AP Home dentro de una caja de registro", caja_registro_home, "PETG o ABS", "postes en los agujeros de la placa; no sustituye la caja ni la tapa certificadas"),
    ("AP-ACC-025", "bandeja_rack", "Bandeja para un módulo AP Rack (176 x 100) con 4 postes M3 y ranuras para clips DIN", bandeja_rack, "PETG o ABS", "los postes están en los agujeros de la placa; no es un gabinete"),
    ("AP-ACC-026", "clip_din_atornillable", "Clip de riel DIN TS35 atornillable (2 x M3)", clip_din_atornillable, "PETG o ABS", "encaje por probar con el riel real"),
    ("AP-ACC-027", "caja_rack", "Caja del módulo AP Rack 16 con postes M3, orejas de tapa y una ventana por conector", caja_rack, "PETG o ABS", "ventanas tomadas de la placa en KiCad; comprobar con las piezas; no es un gabinete certificado"),
    ("AP-ACC-028", "tapa_caja_rack", "Tapa de cualquier caja AP Rack con 4 tornillos M3 y ventana de los LED del panel", tapa_caja_rack, "PETG o ABS", "se imprime plana"),
    ("AP-ACC-029", "union_cajas_rack", "Puente para unir dos cajas AP Rack con canal para el cable AP LINK", union_cajas_rack, "PETG o ABS", "4 tornillos M3; posiciones por confirmar al montar las cajas"),
    ("AP-ACC-030", "caja_plc", "Caja para el AP PLC C24 rev A y rev B con postes M3, orejas de tapa y una ventana por conector (RJ45 incluido)", caja_plc, "PETG o ABS", "ventanas tomadas de la placa en KiCad; comprobar con las piezas; no es un gabinete certificado"),
    ("AP-ACC-031", "tapa_caja_plc", "Tapa de la caja AP PLC C24 con 4 tornillos M3, ventana de LED y agujero del botón RUN/STOP", tapa_caja_plc, "PETG o ABS", "se imprime plana"),
    ("AP-ACC-032", "caja_in16", "Caja del módulo AP Rack IN16 (usa la tapa AP-ACC-028)", lambda: caja_modulo("in16"), "PETG o ABS", "ventanas tomadas de la placa en KiCad; no es un gabinete certificado"),
    ("AP-ACC-033", "caja_ai8", "Caja del módulo AP Rack AI8 (usa la tapa AP-ACC-028)", lambda: caja_modulo("ai8"), "PETG o ABS", "ventanas tomadas de la placa en KiCad; no es un gabinete certificado"),
    ("AP-ACC-034", "caja_led8", "Caja del módulo AP Rack LED8 (usa la tapa AP-ACC-028)", lambda: caja_modulo("led8"), "PETG o ABS", "ventanas tomadas de la placa en KiCad; no es un gabinete certificado"),
    ("AP-ACC-035", "caja_rl4", "Caja del módulo AP Rack RL4 (usa la tapa AP-ACC-028)", lambda: caja_modulo("rl4"), "PETG o ABS", "ventanas tomadas de la placa en KiCad; no es un gabinete certificado"),
    ("AP-ACC-036", "caja_ao4", "Caja del módulo AP Rack AO4 (usa la tapa AP-ACC-028)", lambda: caja_modulo("ao4"), "PETG o ABS", "ventanas tomadas de la placa en KiCad; no es un gabinete certificado"),
    ("AP-ACC-037", "caja_home_mini", "Caja aislante de AP Home POTENCIA MINI (45 x 44), para meterla en una caja de registro", caja_home_mini, "PETG o ABS solo para prueba de montaje", "NO energizar a 127 V con plástico impreso común: falta material con flamabilidad ensayada"),
    ("AP-ACC-038", "tapa_home_mini", "Tapa de la caja de la POTENCIA MINI (3 tornillos M3 por fuera)", tapa_home_mini, "PETG o ABS solo para prueba de montaje", "misma advertencia que la caja"),
    ("AP-ACC-039", "caja_home_cerebro", "Caja del CEREBRO de AP Home (42 x 56), solo baja tensión", caja_home_cerebro, "PETG o ABS", "plástico sin carga metálica ni de carbono: lleva la antena"),
    ("AP-ACC-040", "tapa_home_cerebro", "Tapa del CEREBRO con tubos de luz, uña y agujero del botón (2 tornillos M3 x 20)", tapa_home_cerebro, "PETG o ABS", "se imprime plana, con las columnas hacia arriba"),
    ("AP-ACC-041", "boton_home_cerebro", "Botón suelto de la tapa del CEREBRO", boton_home_cerebro, "PETG", "se pone antes de cerrar la tapa"),
    ("AP-ACC-042", "tapa_rack_ventilada", "Tapa ventilada para cualquier caja AP Rack: ranuras sobre relés y transistores", tapa_rack_ventilada, "PETG o ABS", "para RL4, Rack 16 y LED8; no usar donde caiga rebaba o agua"),
    ("AP-ACC-043", "caja_rack_disipador", "Caja de la Rack 16 rev B con ventana en el piso para la barra de aluminio", lambda: caja_modulo("rack16", True), "PETG o ABS", "con la placa y la barra AP-REF-008; la almohadilla térmica debe ser aislante"),
    ("AP-ACC-044", "caja_plc_cerebro", "Caja del PLC Cerebro", lambda: caja_modulo("plc_cerebro"), "PETG o ABS", "ventanas tomadas de la placa en KiCad; no es un gabinete certificado"),
    ("AP-ACC-045", "tapa_plc_cerebro", "Tapa del PLC Cerebro con ventana para la pantalla de 2.8 pulgadas", tapa_plc_cerebro, "PETG o ABS", "se imprime con el marco hacia arriba (voltear); medir la pantalla comprada antes de imprimir"),
    ("AP-ACC-046", "caja_plc_fuerza", "Caja del PLC Fuerza con paso para la barra de aluminio", lambda: caja_modulo("plc_fuerza"), "ABS o PETG", "con el disipador AP-REF-009 y dos patas AP-ACC-048; no es un gabinete certificado"),
    ("AP-ACC-047", "tapa_plc_fuerza", "Tapa ventilada del PLC Fuerza", tapa_plc_fuerza, "ABS o PETG", "no usar donde caiga rebaba o agua"),
    ("AP-ACC-048", "pata_plc_fuerza", "Pata del PLC Fuerza (van dos): deja respirar al disipador y lleva los clips DIN", pata_fuerza, "ABS o PETG", "se imprimen dos"),
    ("AP-ACC-049", "caja_rl16", "Caja del módulo AP Relé 16 (usa la tapa AP-ACC-028)", lambda: caja_modulo("rl16"), "PETG o ABS", "ventanas tomadas de la placa en KiCad; no es un gabinete certificado"),
    ("AP-ACC-050", "caja_sen8", "Caja del módulo AP Sense 8 (usa la tapa AP-ACC-028)", lambda: caja_modulo("sen8"), "PETG o ABS", "ventanas tomadas de la placa en KiCad; no es un gabinete certificado"),
    ("AP-ACC-051", "caja_sense", "Caja de riel DIN para cualquier tarjeta AP Sense de 50 x 50", caja_sense, "PETG o ABS", "la misma para agua, peso, temperatura, pulso y corriente"),
    ("AP-ACC-052", "tapa_sense", "Tapa de la caja AP Sense con ventana de LED", tapa_sense, "PETG o ABS", "se imprime plana"),
    ("AP-ACC-053", "clip_din_corto", "Clip de riel DIN TS35 para la caja AP Sense (2 x M3 a 24 mm)", clip_din_corto, "PETG o ABS", "el tornillo entra desde la caja y rosca en el clip; probar con el riel real"),
    ("AP-ACC-020", "riel_demo_60", "Tramo de riel DIN TS35 de 60 mm para pruebas de ajuste", riel_demo, "PLA o PETG", "no soporta carga: solo para probar el ajuste"),
]
REFERENCIAS = [
    ("AP-REF-001", "ref_cable_usbc", "Cable USB-C con conector y bota (modelo visual)", ref_cable_usbc),
    ("AP-REF-002", "ref_cable_sensor_m8", "Cable de sensor con conector M8 de 3 hilos (modelo visual)", ref_cable_sensor_m8),
    ("AP-REF-003", "ref_cable_24v", "Cable de alimentación de 24 V con punteras (modelo visual)", ref_cable_24v),
    ("AP-REF-007", "ref_cable_aplink", "Cable AP LINK de 4 hilos con conectores JST XH (modelo visual)", ref_cable_aplink),
    ("AP-REF-004", "ref_borne_3p", "Borne enchufable de 3 polos, paso 5.08 (modelo visual)", lambda: ref_borne_enchufable(3)),
    ("AP-REF-005", "ref_borne_2p", "Borne enchufable de 2 polos, paso 5.08 (modelo visual)", lambda: ref_borne_enchufable(2)),
    ("AP-REF-008", "ref_disipador_rack16", "Disipador de la Rack 16 rev B: placa de 3 mm, barra de 1/4 de pulgada y almohadilla aislante (se maquina, no se imprime)", disipador),
    ("AP-REF-009", "ref_disipador_fuerza", "Disipador del PLC Fuerza: aletas de 152 x 84 mm, barra de 5/16 x 1-1/4 de pulgada y lámina aislante (se maquina, no se imprime)", disipador_fuerza),
    ("AP-REF-006", "ref_pila_cr2032", "Pila CR2032 (modelo visual)", ref_bateria_cr2032),
]
IMPRIMIBLES.sort(key=lambda x: x[0])
REFERENCIAS.sort(key=lambda x: x[0])
COLORES = [(232, 93, 4), (60, 60, 64), (200, 200, 205), (40, 120, 200), (30, 160, 80), (180, 40, 40)]


def manifold_malla(t):
    """trimesh -> malla de manifold3d (para operaciones entre piezas ya colocadas)."""
    from manifold3d import Mesh
    return Mesh(vert_properties=np.asarray(t.vertices, dtype=np.float32), tri_verts=np.asarray(t.faces, dtype=np.uint32))


def misma_forma(a, b, tol=0.5):
    """Lo que tiene una pieza y no la otra suma menos de `tol` mm³ (sin importar cómo están partidos los triángulos; un espejo no pasa)."""
    if not np.allclose(a.bounds, b.bounds, atol=2e-3): return False
    d = lambda x, y: trimesh.boolean.difference([x, y], engine="manifold").volume
    return d(a, b) + d(b, a) < tol


def guardar_si_cambia(t, ruta):
    """Si la geometría es la misma no se toca el archivo: el repositorio solo muestra cambios de verdad."""
    if os.path.exists(ruta) and misma_forma(trimesh.load(ruta), t): return False
    t.export(ruta); return True


def a_trimesh(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(vertices=np.array(mm.vert_properties)[:, :3], faces=np.array(mm.tri_verts), process=True)


def generar(destino=HERE):
    os.makedirs(os.path.join(destino, "stl"), exist_ok=True)
    os.makedirs(os.path.join(destino, "ref"), exist_ok=True)
    catalogo = {"version": 1, "estado": "PROTOTIPO DE DISEÑO: nada impreso ni probado con las piezas reales", "unidades": "mm",
                "holgura_por_lado_mm": TOL, "imprimibles": [], "referencias": []}
    for sku, nombre, funcion, f, material, nota in IMPRIMIBLES:
        m = f()
        if m.is_empty():
            raise SystemExit("pieza vacía: %s" % nombre)
        t = a_trimesh(m)
        guardar_si_cambia(t, os.path.join(destino, "stl", nombre + ".stl"))
        ext = [round(float(v), 2) for v in t.bounding_box.extents]
        catalogo["imprimibles"].append({"sku": sku, "archivo": "stl/%s.stl" % nombre, "nombre": nombre, "funcion": funcion, "material": material,
                                        "nota": nota, "dimensiones_mm": ext, "volumen_cm3": round(float(t.volume) / 1000.0, 2),
                                        "solido_valido": bool(t.is_watertight and t.volume > 0)})
    for sku, nombre, funcion, f in REFERENCIAS:
        partes = f()
        escena = trimesh.Scene()
        for k, (pn, pm) in enumerate(partes.items()):
            t = a_trimesh(pm)
            t.visual = trimesh.visual.ColorVisuals(t, vertex_colors=np.tile(list(COLORES[k % len(COLORES)]) + [255], (len(t.vertices), 1)).astype(np.uint8))
            escena.add_geometry(t, node_name=pn)
        catalogo["referencias"].append({"sku": sku, "archivo": "ref/%s.glb" % nombre, "nombre": nombre, "funcion": funcion, "imprimible": False})
        ruta = os.path.join(destino, "ref", nombre); junta = trimesh.util.concatenate([a_trimesh(pm) for pm in partes.values()])
        if os.path.exists(ruta + ".stl") and os.path.exists(ruta + ".glb") and np.allclose([junta.volume, junta.area], [(v := trimesh.load(ruta + ".stl")).volume, v.area], rtol=1e-5) and np.allclose(junta.bounds, v.bounds, atol=2e-3): continue
        escena.export(ruta + ".glb"); junta.export(ruta + ".stl")
    with open(os.path.join(destino, "catalogo.json"), "w", encoding="utf-8") as fh:
        json.dump(catalogo, fh, ensure_ascii=False, indent=1)
    return catalogo


if __name__ == "__main__":
    c = generar()
    for p in c["imprimibles"]:
        print("%-12s %-26s %s mm  %6.2f cm3  %s" % (p["sku"], p["nombre"], p["dimensiones_mm"], p["volumen_cm3"], "ok" if p["solido_valido"] else "NO VÁLIDO"))
    print(len(c["imprimibles"]), "piezas imprimibles y", len(c["referencias"]), "modelos de referencia")
