#!/usr/bin/env python3
"""Cable AP Híbrido, su conector, su puerto y el tablero completo con puerta: modelo paramétrico en milímetros.

    python3 hibrido.py            genera stl/ap_h_*.stl (imprimibles), ../web/modelos3d/AP_HIBRIDO_*.glb, AP_PUERTO.glb y AP_TABLERO*.glb, y comprueba choques

DISEÑO SIN FABRICAR. [N] medida normalizada, [C] de catálogo, [H] supuesta: medir la pieza comprada antes de imprimir o perforar.
Marco del conector: z = 0 es la cara del puerto; el cable sale hacia +z. Marco del tablero: x derecha, y arriba, z hacia quien mira; z = 0 en el muro."""
import json, math, os, sys
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial
from manifold3d import Manifold as M
import accesorios as A
from accesorios import bb, box, cyl, cyl_x, cyl_y, rbox, tornillo_avellanado

AQUI = os.path.dirname(os.path.abspath(__file__)); GLB = os.path.join(AQUI, "..", "web", "modelos3d")
MAT = {  # nombre: (rgb, metal, rugosidad, alfa)
 "naranja": ((.90, .42, .10), 0, .5, 1), "grafito": ((.12, .125, .135), 0, .55, 1), "acero": ((.74, .75, .76), .9, .35, 1), "cobre": ((.80, .42, .22), .95, .3, 1), "oro": ((.86, .66, .26), .95, .25, 1),
 "rojo": ((.68, .07, .05), 0, .45, 1), "negro": ((.03, .03, .035), 0, .5, 1), "amarillo": ((.88, .66, .04), 0, .45, 1), "blanco": ((.90, .90, .87), 0, .5, 1), "azul": ((.08, .28, .60), 0, .45, 1), "verde": ((.10, .42, .18), 0, .45, 1),
 "lamina": ((.80, .81, .80), .0, .5, 1), "zinc": ((.70, .71, .72), .7, .45, 1), "gris": ((.52, .54, .56), 0, .65, 1), "claro": ((.74, .75, .74), 0, .6, 1), "vidrio": ((.70, .82, .88), 0, .08, .22), "pantalla": ((.78, .84, .86), 0, .3, 1)}

# ------------------------------------------------ medidas
AWG10, AWG22 = (1.45, 2.2), (0.38, 0.80)                       # radio de cobre y radio con aislante [H]
HILOS = {"P1": (-2.25, 1.2, AWG10, "rojo"), "P2": (2.25, 1.2, AWG10, "negro"), "1": (-3.5, -2.1, AWG22, "amarillo"), "2": (-.82, -2.9, AWG22, "blanco"), "3": (.82, -2.9, AWG22, "azul"), "4": (3.5, -2.1, AWG22, "verde")}
R_MALLA, R_NUCLEO, R_CUB = 1.72, 5.0, 6.2                      # malla del par, relleno y cubierta: 12.4 mm de diámetro
BRIDA = (39.2, 12.5, 0.8); PASO_TORN = 33.3                    # casco D-sub tamaño A, el de 15 polos normales [N]
CONTACTOS = {"P1": (-8.4, 0, 2.75), "P2": (8.4, 0, 2.75), "1": (-2.77, 1.42, .55), "2": (0, 1.42, .55), "3": (2.77, 1.42, .55), "4": (-1.385, -1.42, .55), "5": (1.385, -1.42, .55)}      # [H] distribución 7W2 por confirmar con el fabricante
CAP = (47.0, 18.0, 48.0)                                       # capucha
PUERTO = (66.0, 42.0, 5.0)
TAB = (600.0, 600.0, 250.0); PLATINA_Z = 20.0; RIEL = 7.5      # gabinete comercial de 600 x 600 x 250 [C]


def d_forma(w, h, z0, z1, r=2.0):
    """Prisma en D: arriba w, abajo más angosto 10 grados por lado."""
    q = h * math.tan(math.radians(10))
    return M.batch_hull([cyl(r, z1 - z0, sx * (w / 2 - r - (q if sy < 0 else 0)), sy * (h / 2 - r), z0, 20) for sx in (-1, 1) for sy in (-1, 1)])


def tubo(pts, r, sec=14):
    """Tubo por una polilínea suavizada, con marco transportado y tapas."""
    P = np.asarray(pts, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    n = np.cross(T[0], [0, 0, 1.0]); n = np.cross(T[0], [0, 1.0, 0]) if np.linalg.norm(n) < .1 else n; n /= np.linalg.norm(n); a = np.linspace(0, 2 * math.pi, sec, endpoint=False); V = []
    for p, t in zip(P, T):
        n = n - t * (n @ t); n /= np.linalg.norm(n); b = np.cross(t, n); V.append(p + r * (np.cos(a)[:, None] * n + np.sin(a)[:, None] * b))
    k = len(P); V = np.vstack(V + [P[:1], P[-1:]]); F = []
    for i in range(k - 1):
        for j in range(sec): q = (j + 1) % sec; F += [(i * sec + j, i * sec + q, (i + 1) * sec + q), (i * sec + j, (i + 1) * sec + q, (i + 1) * sec + j)]
    for j in range(sec): q = (j + 1) % sec; F += [(k * sec, q, j), (k * sec + 1, (k - 1) * sec + j, (k - 1) * sec + q)]
    m = trimesh.Trimesh(V, F, process=False); m.fix_normals(); return m


def curva(ctrl, n=14):
    """Catmull-Rom centrípeta por los puntos de control."""
    C = [np.asarray(c, float) for c in ctrl]; C = [2 * C[0] - C[1]] + C + [2 * C[-1] - C[-2]]; sal = []
    for a, b, c, d in zip(C, C[1:], C[2:], C[3:]):
        for t in np.linspace(0, 1, n, endpoint=False): sal.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return sal + [C[-2]]


def redondear(ctrl, r=14.0, n=6):
    """Ruta de cable con esquinas de radio r (para canaletas)."""
    C = [np.asarray(c, float) for c in ctrl]; s = [C[0]]
    for a, b, c in zip(C, C[1:], C[2:]):
        u, v = a - b, c - b; k = min(r, .45 * np.linalg.norm(u), .45 * np.linalg.norm(v)); p, q = b + u / np.linalg.norm(u) * k, b + v / np.linalg.norm(v) * k
        s += [(1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q for t in np.linspace(0, 1, n)]
    return s + [C[-1]]


def lineal(c): return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4      # glTF guarda el color base en lineal


class Esc:
    def __init__(s): s.p = []                                  # (nombre, malla, material)
    def add(s, n, g, mat, T=None):
        m = g.copy() if isinstance(g, trimesh.Trimesh) else A.a_trimesh(g)
        if T is not None: m.apply_transform(T)
        s.p.append((n, m, mat)); return m
    def une(s, o, T=None, pre=""):
        for n, m, mat in o.p: s.add(pre + n, m, mat, T)
        return s
    def guardar(s, nombre):
        e = trimesh.Scene()
        for i, (n, m, mat) in enumerate(s.p):
            m = trimesh.graph.smooth_shade(trimesh.Trimesh(m.vertices, m.faces, process=True), angle=math.radians(35)); m.vertex_normals; rgb, me, ru, al = MAT[mat]
            m.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(name=mat, baseColorFactor=[int(255 * lineal(c)) for c in rgb] + [int(255 * al)], metallicFactor=me, roughnessFactor=ru, alphaMode="BLEND" if al < 1 else "OPAQUE", doubleSided=True))
            e.add_geometry(m, node_name="%s__%d" % (n, i), geom_name="%s__%d" % (n, i))
        e.apply_transform(np.array([[.001, 0, 0, 0], [0, 0, .001, 0], [0, -.001, 0, 0], [0, 0, 0, 1.0]]) if nombre not in EN_PIE else np.diag([.001, .001, .001, 1.0]))
        f = os.path.join(GLB, nombre + ".glb"); e.export(f, include_normals=True); print("%-24s %5d KB" % (nombre, os.path.getsize(f) // 1024))


EN_PIE = ("AP_TABLERO", "AP_TABLERO_PUERTA")                   # el tablero ya tiene Y arriba, como glTF


def texto(t, alto, x, y, z, grueso=.5):
    """Letrero centrado en (x, y). Misma letra que las cajas."""
    import rotulos
    c = rotulos._seccion(t, alto, 400); a = c.bounds()
    return c.extrude(grueso).translate([x - (a[0] + a[2]) / 2, y - (a[1] + a[3]) / 2, z])


def mover(x=0, y=0, z=0, rot=None):
    T = np.eye(4) if rot is None else trimesh.transformations.rotation_matrix(math.radians(rot[0]), rot[1]); T[:3, 3] = (x, y, z); return T


# ------------------------------------------------ cable
def cable_corte(L=70.0):
    """Tramo pelado por capas para ver lo que lleva dentro. Eje z; las puntas de cobre quedan arriba."""
    e = Esc(); e.add("cubierta", cyl(R_CUB, L * .42) - cyl(R_NUCLEO, L, 0, 0, -1), "naranja")
    rel = cyl(R_NUCLEO - .05, L * .50); malla = cyl(R_MALLA, L * .66, 0, -2.9) - cyl(1.62, L, 0, -2.9, -1)
    for y, r in [(-2.9, R_MALLA)]: rel = rel - cyl(r + .02, L, 0, y, -1)
    for k, (x, y, (rc, ra), mat) in HILOS.items():
        t = L * (.90 if k[0] == "P" else .84); e.add("aislante_" + k, cyl(ra, t, x, y) - cyl(rc + .01, L, x, y, -1), mat); e.add("cobre_" + k, _hilo(rc, L + (0 if k[0] == "P" else -3), x, y), "cobre")
        if k not in "23": rel = rel - cyl(ra + .02, L, x, y, -1)
    e.add("relleno", rel, "blanco"); e.add("malla", malla, "acero"); return e


def _hilo(rc, h, x, y):
    n = 19 if rc > 1 else 7; r = rc / (5 if n == 19 else 3); pos = [(0, 0)] + [(2 * r * math.cos(i * math.pi / 3), 2 * r * math.sin(i * math.pi / 3)) for i in range(6)] + ([(4 * r * math.cos(i * math.pi / 6), 4 * r * math.sin(i * math.pi / 6)) for i in range(12)] if n == 19 else [])
    return M.batch_boolean([cyl(r * .98, h, x + a, y + b, 0, 10) for a, b in pos], __import__("manifold3d").OpType.Add)


# ------------------------------------------------ conector y capucha
def inserto(macho):
    """Conector 7W2 comprado: casco D, base negra y siete contactos. El macho entra en z < 0."""
    e = Esc(); w, h, t = BRIDA; b = rbox(w, h, t, 1.0, 0, 0, 1.0 if macho else -1.0 - t)
    for s in (-1, 1): b = b - cyl(1.55, 6, s * PASO_TORN / 2, 0, -4)
    if macho: casco = d_forma(25.0, 8.4, -3.8, 1.2) - d_forma(24.2, 7.6, -9, 9); base = d_forma(24.2, 7.6, .9, 9.0); z = (-3.6, 12.0)
    else: casco = d_forma(23.6, 7.0, -1.2, 3.7, 1.7) - d_forma(22.8, 6.2, -9, 9, 1.4); base = d_forma(22.8, 6.2, -11.0, 3.6, 1.4); z = (-14.0, 3.4)
    for k, (x, y, r) in CONTACTOS.items():
        rr = (.5 if macho else .8) if k[0] != "P" else (1.8 if macho else 2.6); base = base - cyl(rr + .01, 40, x, y, -20); c = cyl(rr, z[1] - z[0], x, y, z[0])
        if not macho: c = c - cyl(1.85 if k[0] == "P" else .54, 11, x, y, -6.0)
        e.add("contacto_" + k, c, "oro")
    if macho: b, casco = b - d_forma(24.2, 7.6, -9, 9), casco - b
    else: b, casco = b - d_forma(22.8, 6.2, -20, 9, 1.4), casco - b
    e.add("brida", b, "acero"); e.add("casco", casco, "acero"); e.add("base", base, "negro"); return e


def capucha():
    """Las dos mitades de la capucha (se imprimen acostadas) con prensa para el cable y ranura para la brida."""
    w, d, h = CAP; z0 = .6
    P = M.hull(rbox(w, d, 30, 4, 0, 0, z0) + rbox(26, d, h - .5, 6, 0, 0, z0 + .5))
    P = P - rbox(40.2, 13.4, 1.5, 1.0, 0, 0, .75) - rbox(29.4, 9.4, 3, 1.0, 0, 0, z0 - 1) - M.hull(rbox(29.4, 13.0, 19, 1.5, 0, 0, 2.1) + rbox(16, 13.0, 27, 1.5, 0, 0, 2.1)) - cyl(R_CUB - .25, 40, 0, 0, 20)
    for s in (-1, 1):
        P = P - cyl(1.9, 60, s * PASO_TORN / 2, 0, -2) - cyl(3.4, 40, s * PASO_TORN / 2, 0, 24.0)                                     # tornillos que aprietan contra el puerto
        P = P - cyl_y(1.6, 40, -20, s * 10.4, 37.5) - cyl_y(3.0, 5, d / 2 - 2.6, s * 10.4, 37.5) - cyl_y(3.1, 5, -d / 2 - 2.4, s * 10.4, 37.5)   # M3 de lado a lado
    for i in range(5): P = P - bb(-w / 2 - 1, -w / 2 + .8, -d, d, 7 + 3.4 * i, 8.4 + 3.4 * i) - bb(w / 2 - .8, w / 2 + 1, -d, d, 7 + 3.4 * i, 8.4 + 3.4 * i)
    corte = bb(-60, 60, 0, 40, -10, 90); lengua = bb(-15.6, -14.9, -.8, .8, 5, 20) + bb(14.9, 15.6, -.8, .8, 5, 20)
    return P ^ corte, P - corte


def placa_puerto():
    w, h, t = PUERTO; P = rbox(w, h, t, 6, 0, 0, -t) - d_forma(26.0, 11.4, -9, 9, 2.4) - rbox(41, 13.6, 4, 1.5, 0, 0, -t - 3.0)
    for s in (-1, 1):
        P = P - cyl(1.7, 20, s * PASO_TORN / 2, 0, -10)
        for u in (-1, 1): P = P - tornillo_avellanado(2.2, 4.2, t, s * 27, u * 15, -t)
    return P


def caja_puerto():
    """Caja trasera del puerto: guarda las soldaduras y separa los hilos gruesos de los de datos."""
    w, h, L = 48.0, 28.0, 40.0; z1 = -PUERTO[2] - 1.5; P = rbox(w, h, L, 3, 0, 0, z1 - L) - rbox(w - 4, h - 4, L, 2, 0, 0, z1 - L + 2)
    P = P + bb(-13, 13, -.8, .8, z1 - L + 1, z1 - 20)
    for s in (-1, 1): P = P + (bb(s * 24 - (4 if s > 0 else 4), s * 24 + 4, -14, 14, z1 - 3, z1) - rbox(w - 4, h - 4, 9, 2, 0, 0, z1 - 6))
    for x in (-8.5, 8.5): P = P - cyl(2.7, 9, x, 6.4, z1 - L - 3)
    return P - cyl(3.2, 9, 0, -7.0, z1 - L - 3)


def tapa_puerto():
    P = rbox(34, 19, 9, 4, 0, 0, .3) - d_forma(25.5, 8.9, -1, 6.4); return P + bb(-23, -15, -3, 3, .3, 2.8) - cyl(1.6, 9, -20, 0, -2)


def conector(L=150.0, despiece=0.0, con_cable=True):
    """Punta del cable: inserto macho, capucha y cable. despiece separa las piezas."""
    e = Esc(); e.une(inserto(True), mover(z=-despiece * .6)); a, b = capucha(); e.add("capucha_a", a, "grafito", mover(y=despiece)); e.add("capucha_b", b, "grafito", mover(y=-despiece))
    for s in (-1, 1): e.add("tornillo", cyl(1.45, 33, s * PASO_TORN / 2, 0, -8) + cyl(3.2, 9, s * PASO_TORN / 2, 0, 25), "acero")
    for k, (x, y, (rc, ra), mat) in HILOS.items():
        cx, cy, _ = CONTACTOS[k]; e.add("hilo_" + k, tubo(curva([(cx, cy, 11.0), (cx, cy, 13.5), ((cx + x) / 2, (cy + y) / 2, 19), (x, y, 26), (x, y, 33)]), ra * .98, 12), mat)
    if con_cable: e.add("cable", tubo(curva([(0, 0, 31), (0, 0, 52), (0, 6, 80), (0, 0, L)]), R_CUB, 28), "naranja")
    x0 = 0; e.add("marca", M.batch_boolean([bb(-9, -7, -CAP[1] / 2 - .5, -CAP[1] / 2 + .2, 10, 24), bb(7, 9, -CAP[1] / 2 - .5, -CAP[1] / 2 + .2, 10, 24), bb(-9, 9, -CAP[1] / 2 - .5, -CAP[1] / 2 + .2, 22, 24)], __import__("manifold3d").OpType.Add), "naranja", mover(y=-despiece)); return e


def puerto(despiece=0.0, cola=45.0):
    e = Esc(); e.add("puerto_placa", placa_puerto(), "grafito"); e.une(inserto(False), mover(z=-3.0 - despiece * .5)); e.add("puerto_caja", caja_puerto(), "naranja", mover(z=-despiece * 1.4)); z = -PUERTO[2] - 41.5 - despiece * 1.4
    for x, m in ((-8.5, "rojo"), (8.5, "negro")): e.add("salida_" + m, tubo(curva([(x, 6.4, z + 6), (x, 6.4, z - cola * .3), (x * (1.6 if cola > 20 else 1), 6.4, z - cola)]), AWG10[1], 14), m)
    e.add("salida_datos", tubo(curva([(0, -7, z + 6), (0, -7, z - cola * .3), (0, -7 - cola / 22, z - cola)]), 2.6, 14), "gris"); return e


# ------------------------------------------------ tablero
DUCTO = 40.0; YP = 30.0; XP = 30.0                              # platina de 540 x 540, a 30 mm de la orilla
FILA = {1: YP + 470, 2: YP + 292, 3: YP + 117}                  # centros de los tres rieles
MODS = {}                                                       # nombre: (x0, x1, y0, y1, z0, z1) para comprobar choques


def bloque(e, n, x, fila, w, h, prof, mat, z0=None, r=2.0):
    y = FILA[fila]; z = PLATINA_Z + 2.0 if z0 is None else z0; MODS[n] = (x, x + w, y - h / 2, y + h / 2, z, z + prof); e.add(n, rbox(w, h, prof, r, x + w / 2, y, z), mat); return x, x + w, y, z + prof


CEREBRO, FUERZA = (XP + 22, FILA[2] - 50, PLATINA_Z + 10.0), (XP + 296, FILA[2] - 50, PLATINA_Z + 10.0 + 24.0)


def _bornas():
    """Regleta: X0 reparte 24 V de control, X1 cargas del Fuerza, X2 sensores, X3 tierra. La usa también tablero_electrico.py."""
    r, x = {}, XP + 170
    for g, ns, w, c in (("X0", ("F1", "F2", 1, 2, 3, 4), 8.2, "claro"), ("X1", range(1, 13), 6.2, "gris"), ("X2", range(1, 15), 6.2, "azul"), ("X3", range(1, 5), 6.2, "verde")):
        for n in ns: r["%s:%s" % (g, n)] = (x, w, c); x += w
        x += 8
    return r


BORNAS = _bornas()
BORNAS_4 = {"X4:%s" % n: (XP + 384 + (8.2 + 6.2 * (n - 1) if n != "F3" else 0), 6.2 if n != "F3" else 8.2, "azul" if n != "F3" else "claro") for n in ("F3",) + tuple(range(1, 12))}      # riel 5 del ampliado: F3 da 24 V a los comunes R1-R8; el resto es 0 V
PUERTO_SENSE = {"pulso": 1, "agua": 2, "peso": 3, "temp": 4, "corriente": 5}                                                  # la de pulso va en 1, 2 o 3: son los que cuentan rápido
VENTANA = (CEREBRO[0] + 89.5, CEREBRO[1] + 51.5, 150.0, 110.0)  # centrada en la pantalla del Cerebro
SUBE = 400.0; GRANDE = False                                    # gabinete ampliado de 600 x 1000: todo lo de arriba sube 400 mm y abajo quedan dos rieles más


def medida(grande):
    """Cambia entre el tablero de 600 x 600 y el ampliado de 600 x 1000 mm."""
    global TAB, YP, FILA, CEREBRO, FUERZA, VENTANA, GRANDE
    d = SUBE * (bool(grande) - GRANDE)
    if d: TAB = (TAB[0], TAB[1] + d, TAB[2]); YP += d; FILA = {k: y + d for k, y in FILA.items() if k < 4}; CEREBRO, FUERZA, VENTANA = [(v[0], v[1] + d) + v[2:] for v in (CEREBRO, FUERZA, VENTANA)]; GRANDE = bool(grande)
    if GRANDE: FILA.update({4: YP - 60.0, 5: YP - 225.0})


CLIP_H = 3.0                                                    # plataforma del clip: el piso de la caja queda a 3 mm del labio del riel
def clip_puesto(clip, x, y):
    """Clip DIN en su lugar: ganchos hacia el riel, plataforma contra la caja."""
    m = A.a_trimesh(clip()); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 0, 1])); m.apply_translation([x, y, PLATINA_Z + RIEL + CLIP_H]); return m


def ampliacion(e, cab):
    """Dos rieles más: AP Relé 16 y AP Sense 8 arriba, las cinco tarjetas AP Sense abajo, con topes en los extremos."""
    z = PLATINA_Z + RIEL + CLIP_H; F4, F5 = FILA[4], FILA[5]; dA, dB, dC = YP + 28, F4 - 88, F5 - 72; P = A.PLACAS; lib = PLATINA_Z + 34
    X4 = {"rl16": XP + 34.0, "sen8": XP + 252.0}; X5 = {k: XP + 42.0 + 70 * i for i, k in enumerate(A.SENSE)}
    tope = A.a_trimesh(A.tope_riel()); tope.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])); tope.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 0, 1])); tope.apply_translation([0, 0, PLATINA_Z + RIEL + CLIP_H + 24])
    for f, xs in ((4, (XP + 15, XP + 235, XP + 446)), (5, (XP + 25, XP + 467))):
        for x in xs: e.add("tope", tope, "gris", mover(x, FILA[f])); MODS["tope%d_%d" % (f, x)] = (x - 6, x + 6, FILA[f] - 21, FILA[f] + 21, PLATINA_Z, z + 25)
    for k, x in X4.items():
        T = mover(x, F4 - 50, z); alto = A.CAJA_Z0 + A.alto_int(k)
        e.add("%s_caja" % k, trimesh.load(os.path.join(AQUI, "stl", "caja_%s.stl" % k)), "grafito", T); e.add("%s_tapa" % k, trimesh.load(os.path.join(AQUI, "stl", "tapa_caja_rack.stl")), "naranja", mover(x, F4 - 50, z + alto))
        e.add("letras", texto({"rl16": "AP RELÉ 16", "sen8": "AP SENSE 8"}[k], 11, x + 88, F4 + 14, z + alto + 2.4), "blanco")
        for d in (-A.DIN_X, A.DIN_X): e.add("clip", clip_puesto(A.clip_din_atornillable, x + 88 + d, F4), "gris")
        MODS[k] = (x - 8.2, x + 184.2, F4 - 53.2, F4 + 53.2, z, z + alto + 3)
    alto = A.CAJA_Z0 + A.alto_int("sense_agua"); G = trimesh.transformations.rotation_matrix(math.pi, [0, 0, 1])                    # la tarjeta va de cabeza: puerto hacia la canaleta de arriba
    for k, x in X5.items():
        T = mover(x + 50, F5 + 25, z) @ G; e.add("sense_%s_caja" % k, trimesh.load(os.path.join(AQUI, "stl", "caja_sense.stl")), "grafito", T); e.add("sense_%s_tapa" % k, trimesh.load(os.path.join(AQUI, "stl", "tapa_sense.stl")), "naranja", mover(x + 50, F5 + 25, z + alto) @ G)
        e.add("letras", texto({"agua": "AGUA", "peso": "PESO", "temp": "TEMP", "pulso": "PULSO", "corriente": "AMPERES"}[k], 6.5, x + 25, F5 - 4, z + alto + 2.4), "blanco")
        e.add("clip", clip_puesto(A.clip_din_corto, x + 25, F5), "gris"); MODS["sense_" + k] = (x - 8.2, x + 58.2, F5 - 28.2, F5 + 28.2, z, z + alto + 3)
    for n, (x, w, c) in BORNAS_4.items():
        t = bb(x, x + w - .3, F5 - 30, F5 + 30, PLATINA_Z + 2, PLATINA_Z + (58 if n == "X4:F3" else 46)); xm = x + w / 2 - .15; e.add("borna", t - cyl(1.9, 60, xm, F5 + 20, 40) - cyl(1.9, 60, xm, F5 - 20, 40), c)
    MODS["bornas4"] = (XP + 384, max(b[0] + b[1] for b in BORNAS_4.values()), F5 - 30, F5 + 30, PLATINA_Z + 2, PLATINA_Z + 58)
    # cables: cada tarjeta a su puerto; AP LINK sigue del Fuerza al Relé 16 y de ahí al Sense 8
    cj = {k: {c["ref"]: (c["caja"][0] + c["caja"][2]) / 2 for c in P[k]["conectores"]} for k in ("rl16", "sen8")}; zj = z + A.CAJA_Z0 + 9; v = XP + 515
    for i, k in enumerate(A.SENSE):
        a, b = X4["sen8"] + cj["sen8"]["J%d" % (2 + PUERTO_SENSE[k])], X5[k] + 25; w = v - 9 + 4.5 * i
        cab("sense", [(a, F4 + 49, zj), (a, dA - 12 + 5 * i, zj), (w, dA - 12 + 5 * i, lib), (w, dB - 10 + 5 * i, lib), (b, dB - 10 + 5 * i, lib), (b, F5 + 24, zj)], 1.9, "naranja")
        for j in (-1, 1): cab("campo", [(b + 5 * j, F5 - 25, z + 16), (b + 5 * j, dC + 6 * j, z + 16), (400 + 9 * i, dC + 6 * j, lib), (385 + 55 * min(i // 2, 2), 26, 120)], 1.3, "blanco" if j < 0 else "gris")
    x0 = FUERZA[0] + 84; r1, r2 = X4["rl16"] + cj["rl16"]["JL1"], X4["rl16"] + cj["rl16"]["JL2"]; s1 = X4["sen8"] + cj["sen8"]["JL1"]
    cab("aplink", [(x0, FILA[2] - 47, 72), (x0, YP + 208, 72), (XP + 503, YP + 208, lib), (XP + 503, dB + 14, lib), (r1, dB + 14, lib), (r1, F4 - 49, zj)], 2.4, "naranja"); cab("aplink", [(r2, F4 - 49, zj), (r2, dB + 9, lib), (s1, dB + 9, lib), (s1, F4 - 49, zj)], 2.4, "naranja")
    s2 = X4["sen8"] + cj["sen8"]["JL2"]; W = TAB[0]; py, pz = YP + 78.0, 125.0                                                     # el puerto queda al final de la cadena: Sense 8 → puerto
    cab("puerto_datos", [(s2, F4 - 49, zj), (s2, dB + 4, lib), (XP + 520, dB + 4, lib), (XP + 520, py, 60), (XP + 512, py, 60), (XP + 512, py, 117.5), (W - 54, py, 117.5)], 2.4, "gris")
    b0 = lambda n: BORNAS[n][0] + BORNAS[n][1] / 2 - .15; b4 = lambda n: BORNAS_4["X4:%s" % n][0] + BORNAS_4["X4:%s" % n][1] / 2 - .15; j1 = {k: X4[k] + cj[k]["J1"] - 2 for k in X4}
    x = b0("X0:F2"); cab("ampliacion", [(x, FILA[3] - 21, 64), (x, dA + 14, 60), (j1["rl16"], dA + 14, 60), (j1["rl16"], F4 + 49, zj)], 1.4, "rojo"); cab("ampliacion", [(j1["rl16"] + 1.5, F4 + 49, zj), (j1["rl16"] + 1.5, dA + 11, 60), (j1["sen8"], dA + 11, 60), (j1["sen8"], F4 + 49, zj)], 1.4, "rojo")
    for q, (a, b, m, g) in enumerate((("X0:F2", "F3", "rojo", 2.0), ("X0:1", 1, "negro", 1.7))):                                 # bajan por la canaleta de la derecha
        xa, xb, w = b0(a) + 1.5, b4(b), XP + 526 + 4 * q; cab("ampliacion", [(xa, FILA[3] - 21, 64), (xa, dA + 7 - 4 * q, 54), (w, dA + 7 - 4 * q, 54), (w, dB - 14 - 4 * q, 54), (xb, dB - 14 - 4 * q, 54), (xb, F5 + 21, 58)], g, m)
    for q, (k, n) in enumerate((("rl16", 1), ("sen8", 10))):
        xb, x, w = b4(n) + .8, j1[k] + 4, XP + 499 + 3 * q; cab("ampliacion", [(xb, F5 + 21, 58), (xb, dB - 5 + 3 * q, 58), (w, dB - 5 + 3 * q, 58), (w, dA - 1 - 3 * q, 58), (x, dA - 1 - 3 * q, 58), (x, F4 + 49, zj)], 1.4, "negro")
    x = X4["rl16"] + cj["rl16"]["J6"]; cab("ampliacion", [(b4("F3") + 1.5, F5 + 21, 70), (b4("F3") + 1.5, dB + 2, 62), (XP + 508, dB + 2, 62), (XP + 508, dA + 3, 62), (x, dA + 3, 62), (x, F4 + 49, z + 18)], 1.4, "rojo")
    for q in range(8): x = b4(q + 2); cab("campo", [(x, F5 - 21, 58), (x, dC + 8, 58), (330 + 5 * q, dC + 8 - q, 58), (330, 26, 120)], 1.2, "negro")
    for i in range(8):                                                                                                           # contactos del Relé 16 hacia afuera
        x = X4["rl16"] + cj["rl16"]["J%d" % (6 + i)]; w = XP + 11 + 2.2 * i; cab("rele", [(x, F4 + 49, z + 16), (x, dA - 14 + 2 * i, z + 16), (w, dA - 14 + 2 * i, lib), (w, dC - 12 + 2 * i, lib), (330 + 5 * i, dC - 12 + 2 * i, lib), (330, 26, 120)], 1.6, "azul" if i % 2 else "gris")


def tablero(con_plc=True, grande=False):
    """Gabinete abierto, sin puerta: platina, rieles, canaletas, aparatos, cables y puerto. grande=True agrega el Relé 16, el Sense 8 y sus tarjetas."""
    medida(grande)
    MODS.clear(); W, H, D = TAB; e = Esc()
    g = rbox(W, H, D - 3, 4, W / 2, H / 2, 0) - rbox(W - 3, H - 3, D, 3, W / 2, H / 2, 1.5)
    marco = rbox(W - 2, H - 2, 12, 3, W / 2, H / 2, D - 15) - rbox(W - 44, H - 44, 30, 3, W / 2, H / 2, D - 25); g = g + marco
    px, py, pz = W, YP + 78.0, 125.0
    g = g - bb(W - 9, W + 9, py - 25, py + 25, pz - 15, pz + 15)
    for i in range(4): g = g - cyl_y(12.5, 20, -10, 330 + 55 * i, 120)
    e.add("gabinete", g, "lamina")
    for i in range(4): e.add("glandula", (cyl_y(16, 9, -9, 330 + 55 * i, 120) + cyl_y(13, 22, -22, 330 + 55 * i, 120) + cyl_y(15.5, 6, 1.5, 330 + 55 * i, 120)) - cyl_y(7, 60, -30, 330 + 55 * i, 120), "negro")
    e.add("platina", rbox(540, H - 60, 2, 3, W / 2, H / 2, PLATINA_Z - 2), "zinc")
    for f, y in FILA.items(): e.add("riel", bb(XP + 8, XP + 488, y - 17.5, y + 17.5, PLATINA_Z + 6.5, PLATINA_Z + 7.5) - bb(XP, XP + 500, y - 12.5, y + 12.5, PLATINA_Z, PLATINA_Z + 9) + bb(XP + 8, XP + 488, y - 13.5, y + 13.5, PLATINA_Z, PLATINA_Z + 1) + bb(XP + 8, XP + 488, y - 13.5, y - 12.5, PLATINA_Z, PLATINA_Z + 7.5) + bb(XP + 8, XP + 488, y + 12.5, y + 13.5, PLATINA_Z, PLATINA_Z + 7.5), "acero")
    for i, y in enumerate((YP + 8, YP + 184, YP + 361) + ((FILA[4] - 108, FILA[5] - 92) if grande else ())):
        d = bb(XP + 4, XP + 490, y, y + DUCTO, PLATINA_Z, PLATINA_Z + 60) - bb(XP, XP + 495, y + 1.5, y + DUCTO - 1.5, PLATINA_Z + 1.5, PLATINA_Z + 58)
        for k in range(40): d = d - bb(XP + 8 + 12 * k, XP + 13 + 12 * k, y - 1, y + DUCTO + 1, PLATINA_Z + 12, PLATINA_Z + 54)
        e.add("canaleta", d, "gris"); MODS["canaleta%s" % (i if i < 3 else "_a%d" % (i - 3))] = (XP + 4, XP + 490, y, y + DUCTO, PLATINA_Z, PLATINA_Z + 60)
    yb = 30.0 + 8
    d = bb(XP + 494, XP + 536, yb, YP + 532, PLATINA_Z, PLATINA_Z + 60) - bb(XP + 495.5, XP + 534.5, yb - 8, YP + 540, PLATINA_Z + 1.5, PLATINA_Z + 58)
    for k in range(int((YP + 524 - yb) / 12)): d = d - bb(XP + 490, XP + 540, yb + 6 + 12 * k, yb + 11 + 12 * k, PLATINA_Z + 12, PLATINA_Z + 54)
    e.add("canaleta", d, "gris"); MODS["canaleta_v"] = (XP + 494, XP + 536, yb, YP + 532, PLATINA_Z, PLATINA_Z + 60)
    # fila 1: red y fuente
    x0, x1, y, z = bloque(e, "desconectador", XP + 14, 1, 72, 90, 62, "gris"); e.add("perilla", cyl(17, 8, (x0 + x1) / 2, y, z) + box(9, 40, 18, (x0 + x1) / 2, y, z), "rojo")
    x0, x1, y, z = bloque(e, "interruptor_ca", XP + 104, 1, 36, 84, 60, "claro"); e.add("palanca", bb(x0 + 6, x1 - 6, y - 5, y + 6, z, z + 9), "negro")
    x0, x1, y, z = bloque(e, "supresor", XP + 152, 1, 36, 90, 60, "naranja"); e.add("visor", bb(x0 + 8, x0 + 14, y - 3, y + 3, z, z + .6) + bb(x1 - 14, x1 - 8, y - 3, y + 3, z, z + .6), "verde")
    x0, x1, y, z = bloque(e, "fuente", XP + 262, 1, 48, 125.2, 125, "zinc")                                                      # XDR-480-24: 48 x 125.2 x 125 mm [C]
    fr = bb(x0 + 3, x1 - 3, y - 58, y + 58, z, z + 1.2)
    e.add("fuente_frente", fr, "grafito"); e.add("fuente_bornes", bb(x0 + 4, x1 - 4, y + 44, y + 58, z, z + 6) + bb(x0 + 4, x1 - 4, y - 58, y - 44, z, z + 6), "verde"); e.add("fuente_led", cyl(2, 2.2, x1 - 14, y - 30, z), "verde")
    x0, x1, y, z = bloque(e, "fuente2", XP + 322, 1, 35, 90, 54.5, "claro"); e.add("fuente2_led", cyl(1.6, 1.2, x1 - 8, y - 12, z), "verde"); e.add("fuente2_marco", bb(x0 + 5, x1 - 5, y - 6, y + 20, z, z + .6), "gris")      # HDR-30-24: 35 x 90 x 54.5 mm [C]
    x0, x1, y, z = bloque(e, "interruptor_cc", XP + 372, 1, 36, 84, 60, "claro"); e.add("palanca", bb(x0 + 6, x1 - 6, y - 5, y + 6, z, z + 9), "azul")
    x0, x1, y, z = bloque(e, "tierra", XP + 424, 1, 60, 52, 42, "verde")
    # fila 2: los dos PLC
    if con_plc:
        for n, base, w in (("cerebro", CEREBRO, 200), ("fuerza", FUERZA, 176)):
            alto = 33.6 if n == "cerebro" else 40.6; T = mover(*base)
            for f, mat, dz in (("caja_plc_%s" % n, "grafito", 0), ("tapa_plc_%s" % n, "naranja", alto)): e.add("%s_%s" % (n, f[:4]), trimesh.load(os.path.join(AQUI, "stl", f + ".stl")), mat, mover(base[0], base[1], base[2] + dz))
        e.add("cerebro_pantalla", bb(59, 120, 28.5, 74.5, 27.0, 27.6), "pantalla", mover(*CEREBRO))
        for n, m in A.disipador_fuerza().items(): e.add("fuerza_" + n, m, "azul" if n.startswith("lam") else "acero", mover(*FUERZA))
        e.add("fuerza_patas", A.patas_montadas(), "grafito", mover(*FUERZA))
    MODS["cerebro"] = (CEREBRO[0] - 8.2, CEREBRO[0] + 208.2, CEREBRO[1] - 3.2, CEREBRO[1] + 103.2, CEREBRO[2], CEREBRO[2] + 36); MODS["fuerza"] = (FUERZA[0] - 8.2, FUERZA[0] + 184.2, FUERZA[1] - 3.2, FUERZA[1] + 103.2, FUERZA[2] - 24, FUERZA[2] + 43)
    # fila 3: contactores y bornas
    for i in range(2):
        x0, x1, y, z = bloque(e, "contactor%d" % i, XP + 16 + 58 * i, 3, 45, 85, 88, "claro"); e.add("contactor_frente", bb(x0 + 8, x1 - 8, y - 16, y + 16, z, z + 5), "negro")
        for k in range(3): e.add("contactor_tornillo", cyl(3.2, 1.2, x0 + 9 + 13.5 * k, y + 34, z) + cyl(3.2, 1.2, x0 + 9 + 13.5 * k, y - 34, z), "acero")
    for n, (x, w, c) in BORNAS.items():
        t = bb(x, x + w - .3, FILA[3] - 30, FILA[3] + 30, PLATINA_Z + 2, PLATINA_Z + (58 if n in ("X0:F1", "X0:F2") else 46)); xm = x + w / 2 - .15
        e.add("borna", t - cyl(1.9, 60, xm, FILA[3] + 20, 40) - cyl(1.9, 60, xm, FILA[3] - 20, 40), c)
    MODS["bornas"] = (min(b[0] for b in BORNAS.values()), max(b[0] + b[1] for b in BORNAS.values()), FILA[3] - 30, FILA[3] + 30, PLATINA_Z + 2, PLATINA_Z + 58)
    # puerto AP en la pared derecha: el eje z del puerto sale hacia +x
    R = np.array([[0, 0, 1.0, W + 5.0], [1.0, 0, 0, py], [0, 1.0, 0, pz], [0, 0, 0, 1.0]]); e.une(puerto(cola=14.0), R, "puerto_"); MODS["puerto"] = (W - 45, W + 5, py - 33, py + 33, pz - 21, pz + 21)
    Rc = R.copy(); Rc[0, 3] = W + 5.0; e.une(conector(con_cable=False), Rc, "enchufe_"); e.add("enchufe_cable", tubo(curva([(W + 36, py, pz), (W + 58, py, pz), (W + 95, py - 25, pz), (W + 108, py - 90, pz), (W + 98, py - 190, pz), (W + 84, py - 330, pz), (W + 84, py - 480, pz)]), R_CUB, 24), "naranja")
    # cables: salen de cada borne, entran a la canaleta y corren por dentro
    z1 = PLATINA_Z + 34; d2, d3, d1 = YP + 361 + 20, YP + 184 + 20, YP + 8 + 20; F1, F2, F3 = FILA[1], FILA[2], FILA[3]
    def cab(n, pts, r, mat): e.add("cable_" + n, tubo(redondear(pts), r, 10), mat)
    for i, (m, dx) in enumerate((("negro", 0), ("blanco", 9))):
        cab("red", [(XP + 38 + dx * 2, F1 - 44, 60), (XP + 38 + dx * 2, d2 + 6 * i, 60), (XP + 38 + dx * 2, d2 + 6 * i, z1), (XP + 113 + dx * 2, d2 + 6 * i, z1), (XP + 113 + dx * 2, d2 + 6 * i, 58), (XP + 113 + dx * 2, F1 - 41, 58)], 1.8, m)
    zb = lambda n: BORNAS[n][0] + BORNAS[n][1] / 2 - .15; ps = lambda k: XP + 271 + 10 * k                                     # bornes de la fuente: +V, +V, -V, -V
    baja = lambda x, xr, x1, k, z=74.0: [(xr, d2 - 12 + k, z), (xr, d3 + 12 - k, z - 12), (x1, d3 + 12 - k, z - 12)]
    for i in range(2):
        x = ps(i); xq = XP + 382 + 14 * i; cab("cc", [(x, F1 - 51, 152), (x, F1 - 51, 160), (x, F1 - 72, 160), (x, d2 + 4 * i, 100), (x, d2 + 4 * i, z1 + 12), (xq, d2 + 4 * i, z1 + 12), (xq, d2 + 4 * i, 62), (xq, F1 - 41, 62)], 2.6, "rojo")
    x = FUERZA[0] + 69.9; cab("fuerza", [(XP + 382, F1 - 41, 74), (XP + 382, d2 + 9, 74), (x, d2 + 9, 74), (x, F2 + 72, 74), (x, F2 + 47, 74)], 2.6, "rojo")
    x = FUERZA[0] + 80.1; cab("fuerza", [(ps(2), F1 - 51, 152), (ps(2), F1 - 51, 160), (ps(2), F1 - 72, 160), (ps(2), d2 + 13, 100), (ps(2), d2 + 13, 74), (x, d2 + 13, 74), (x, F2 + 72, 74), (x, F2 + 47, 74)], 2.6, "negro")
    cab("control", [(ps(3), F1 - 51, 152), (ps(3), F1 - 51, 160), (ps(3), F1 - 72, 160), (ps(3), d2 + 2, 100), (ps(3), d2 + 2, 66), (XP + 286, d2 + 2, 66), (XP + 286, d3 + 2, 60), (zb("X0:1"), d3 + 2, 60), (zb("X0:1"), F3 + 21, 58)], 2.4, "negro")
    cab("control", [(XP + 388, F1 - 41, 74), (XP + 388, d2 + 4, 70), (XP + 280, d2 + 4, 70), (XP + 280, d3 + 6, 66), (zb("X0:F2"), d3 + 6, 66), (zb("X0:F2"), F3 + 21, 70)], 2.0, "rojo")
    for i, (n, m) in enumerate((("X0:F1", "rojo"), ("X0:2", "negro"))):                                                          # fuente propia del Cerebro
        x, xr = XP + 332 + 14 * i, XP + 290 + 4 * i; b = zb(n) + 1.6 * i; cab("cerebro", [(x, F1 - 43, 50), (x, d2 + 16 - 5 * i, 50), (xr, d2 + 16 - 5 * i, 50), (xr, d3 + 10 - 5 * i, 50), (b, d3 + 10 - 5 * i, 50), (b, F3 + 21, 58)], 1.2, m)
    for i, (n, m) in enumerate((("X0:F1", "rojo"), ("X0:2", "negro"))):                                                          # alimentación del Cerebro
        x = CEREBRO[0] + 13.5 + 5.1 * i; xr = XP + 240 - 4 * i; cab("cerebro", [(zb(n), F3 + 21, 64), (zb(n), d3 - 2 - 4 * i, 64), (xr, d3 - 2 - 4 * i, 64), (xr, d2 - 6 - 4 * i, 64), (x, d2 - 6 - 4 * i, 54), (x, F2 + 47, 54)], 1.2, m)
    JQ = (12, 28, 44, 60, 99, 115, 131, 147)                                                                                     # bornas Q1 a Q8 en la placa del Fuerza
    for i in range(6):
        for j, m in enumerate(("rojo", "negro")):
            x = FUERZA[0] + JQ[i] - 3.8 + 7.6 * j; xr = XP + 272 - 4 * i; b = zb("X1:%d" % (2 * i + j + 1)); cab("salida", [(x, F2 + 47, 74), (x, d2 - 12 + 3 * i, 74 - 5 * j)] + baja(x, xr, b, 3 * i, 74 - 5 * j) + [(b, F3 + 21, 66), (b, F3 + 21, 58)], 1.5, m)
    for i in range(2):                                                                                                           # bobinas de los contactores
        for j, m in enumerate(("rojo", "negro")):
            x = FUERZA[0] + JQ[6 + i] - 3.8 + 7.6 * j; b = XP + 25 + 58 * i + 27 * j; cab("bobina", [(x, F2 + 47, 74), (x, d2 + 6 + 3 * i, 74 - 5 * j)] + baja(x, XP + 246 - 4 * i, b, 3 * i, 70 - 5 * j) + [(b, F3 + 52, 62), (b, F3 + 34, 114)], 1.5, m)
    for i in range(6):
        x = CEREBRO[0] + 22 + 5.1 * i; b = zb("X2:%d" % (4 + i)); cab("sensor", [(x, F2 - 47, 48), (x, d3 - 8 + 3 * i, 48), (b, d3 - 8 + 3 * i, 48), (b, F3 + 21, 66), (b, F3 + 21, 58)], 1.1, "blanco" if i % 2 else "gris")
    cab("aplink", [(CEREBRO[0] + 176, F2 - 47, 50), (CEREBRO[0] + 176, d3 + 14, 50), (FUERZA[0] + 67, d3 + 14, 50), (FUERZA[0] + 67, F2 - 47, 72)], 2.4, "naranja")
    cab("puerto", [(XP + 396, F1 + 41, 66), (XP + 396, F1 + 52, 66), (XP + 512, F1 + 52, 66), (XP + 512, F1 + 30, 60), (XP + 512, py - 8.5, 60), (XP + 506, py - 8.5, 60), (XP + 506, py - 8.5, 131.4), (W - 54, py - 8.5, 131.4)], 2.2, "rojo")
    x = zb("X0:3"); cab("puerto", [(x, F3 + 21, 58), (x, F3 + 21, 66), (x, d3 + 10, 58), (XP + 521, d3 + 10, 58), (XP + 521, py + 8.5, 58), (XP + 506, py + 8.5, 60), (XP + 506, py + 8.5, 131.4), (W - 54, py + 8.5, 131.4)], 2.2, "negro")
    if not grande: cab("puerto_datos", [(FUERZA[0] + 84, F2 - 47, 72), (FUERZA[0] + 84, d3 + 4, 72), (XP + 520, d3 + 4, 60), (XP + 520, py, 60), (XP + 512, py, 60), (XP + 512, py, 117.5), (W - 54, py, 117.5)], 2.4, "gris")
    if grande: ampliacion(e, cab)
    return e


def puerta(grande=False):
    """Puerta con ventana, dos botones, luz y cerradura. Origen en la bisagra (x = 0), cara interior en z = 0."""
    medida(grande); W, H, D = TAB; e = Esc(); vx, vy, vw, vh = VENTANA; P = rbox(W - 2, H - 2, 18, 4, W / 2, H / 2, 0) - rbox(W - 5, H - 5, 18, 3, W / 2, H / 2, -1.5) - rbox(vw, vh, 60, 5, vx, vy, -20)
    bot = {"marcha": (W - 200, "verde"), "paro": (W - 150, "rojo"), "luz": (W - 100, "amarillo")}
    for x, _ in bot.values(): P = P - cyl(11.2, 40, x, vy, -10)
    e.add("puerta", P, "lamina"); e.add("ventana_marco", rbox(vw + 22, vh + 22, 3, 8, vx, vy, 18) - rbox(vw - 6, vh - 6, 9, 4, vx, vy, 14), "negro"); e.add("ventana", rbox(vw + 6, vh + 6, 2.0, 4, vx, vy, 14.4) , "vidrio")
    e.add("empaque", rbox(W - 24, H - 24, 6, 5, W / 2, H / 2, 10.4) - rbox(W - 40, H - 40, 20, 4, W / 2, H / 2, 5), "negro")
    for n, (x, m) in bot.items():
        e.add("boton_aro", cyl(14.5, 4, x, vy, 18) - cyl(10.8, 9, x, vy, 15), "acero"); e.add("boton_" + n, cyl(10.6, 8 if n != "luz" else 11, x, vy, 18), m); e.add("boton_cuerpo", cyl(10.8, 6, x, vy, 12) + box(28, 34, 38, x, vy, -27), "negro")
    e.add("placa_nombre", rbox(150, 34, 1.2, 3, W - 150, H - 70, 18), "naranja"); e.add("letras", texto("AP ELECTRIC", 11, W - 150, H - 70, 19.2), "blanco")
    for n, (x, _) in bot.items(): e.add("letras", texto(n.upper(), 6, x, vy - 25, 18), "negro")
    e.add("cerradura", cyl(12, 6, W - 28, H / 2, 18) + box(4, 16, 9, W - 28, H / 2, 18), "acero"); e.add("pestillo", box(12, 46, 4, W - 34, H / 2, -2), "acero")
    for y in (90, H / 2, H - 90): e.add("bisagra", cyl_y(6, 46, y - 23, -5, 6), "acero")
    e.add("porta_planos", rbox(230, 150, 22, 4, W - 190, 130, -12) - rbox(226, 150, 19, 3, W - 190, 134, -10.5), "claro"); return e


# ------------------------------------------------ comprobaciones
def choca(a, b): return min(a[1], b[1]) - max(a[0], b[0]) > .01 and min(a[3], b[3]) - max(a[2], b[2]) > .01 and min(a[5], b[5]) - max(a[4], b[4]) > .01


def revisar():
    mal = []; ok = lambda c, t: (print("  %s %s" % ("bien " if c else "FALLA", t)), None if c else mal.append(t))
    H = list(HILOS.items()); s = [(k, x, y, w[1]) for k, (x, y, w, _) in H]; sep = min(math.hypot(a[1] - b[1], a[2] - b[2]) - a[3] - b[3] for i, a in enumerate(s) for b in s[i + 1:])
    afuera = max(math.hypot(x, y) + r for _, x, y, r in s); ok(sep > -.01 and afuera <= R_NUCLEO, "los seis hilos caben sin encimarse en un cable de %.1f mm (orilla a %.2f de %.2f)" % (2 * R_CUB, afuera, R_NUCLEO))
    a, b = capucha(); macho = inserto(True); hembra = inserto(False); mano = lambda e, n: next(x for x in e if x[0] == n)
    solido = lambda e: M.batch_boolean([M(__import__("manifold3d").Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32))) for _, m, _ in e.p], __import__("manifold3d").OpType.Add)
    sm, sh = solido(macho), solido(hembra).translate([0, 0, -3.0]); pl, cj, tp = placa_puerto(), caja_puerto(), tapa_puerto()
    v = lambda p, q: (p ^ q).volume()
    for n, x in (("mitad a", a), ("mitad b", b)): ok(v(x, sm) < .05, "la capucha (%s) recibe la brida sin choque (%.3f mm³)" % (n, v(x, sm)))
    casco_h, casco_m = sh, sm
    ok(v(casco_m, casco_h) < .05, "macho y hembra entran uno en otro (%.3f mm³)" % v(casco_m, casco_h)); ok(v(pl, sh) < .05, "la placa del puerto recibe al conector hembra (%.3f mm³)" % v(pl, sh)); ok(v(cj, sh) < .05, "la caja trasera libra al conector (%.3f mm³)" % v(cj, sh))
    ok(v(a + b, pl) < .05, "la capucha cierra contra el puerto"); ok(v(tp, pl + casco_h) < .05, "la tapa contra polvo entra (%.3f mm³)" % v(tp, pl + casco_h))
    for n, p in (("capucha a", a), ("capucha b", b), ("placa", pl), ("caja", cj), ("tapa", tp)): ok(len(p.decompose()) == 1, "%s es una sola pieza imprimible" % n)
    tablero(False); n = list(MODS); q = [(i, j) for k, i in enumerate(n) for j in n[k + 1:] if choca(MODS[i], MODS[j])]; ok(not q, "los %d aparatos del tablero no chocan %s" % (len(n), q or ""))
    ok(BORNAS["X3:4"][0] + 6.2 < XP + 488, "las %d bornas caben en el riel" % len(BORNAS)); dentro = all(m[0] >= 0 and m[1] <= TAB[0] + 6 and m[2] >= 0 and m[3] <= TAB[1] for m in MODS.values()); ok(dentro, "todos caben en la platina de 540 x 540 mm")
    tablero(False, True); n = list(MODS); q = [(i, j) for k, i in enumerate(n) for j in n[k + 1:] if choca(MODS[i], MODS[j])]; ok(not q, "tablero ampliado: los %d aparatos y topes no chocan %s" % (len(n), q or "")); ok(PUERTO_SENSE["pulso"] <= 3 and sorted(PUERTO_SENSE.values()) == [1, 2, 3, 4, 5], "la tarjeta de pulso queda en un puerto que cuenta rápido")
    ok(all(XP <= m[0] and m[1] <= TAB[0] + 6 and 30 <= m[2] and m[3] <= TAB[1] - 30 + 6 for m in MODS.values()), "tablero ampliado: todo cabe en la platina de 540 x 940 mm"); medida(False)
    fondo = max(m[5] for m in MODS.values()); bot = TAB[2] - 27 - 3; ok(fondo + 15 < bot, "con la puerta cerrada quedan %.0f mm entre lo más saliente (%.0f) y los botones (%.0f)" % (bot - fondo, fondo, bot))
    return mal


IMPRIMIBLES = {"ap_h_capucha_a": lambda: capucha()[0].rotate([90, 0, 0]), "ap_h_capucha_b": lambda: capucha()[1].rotate([-90, 0, 0]), "ap_h_puerto_placa": placa_puerto, "ap_h_puerto_caja": caja_puerto, "ap_h_tapa_polvo": lambda: tapa_puerto().rotate([180, 0, 0])}


def main():
    mal = revisar()
    if "--revisar" in sys.argv: return bool(mal)
    for n, f in IMPRIMIBLES.items():
        p = f(); z = p.bounding_box()[2]; m = A.a_trimesh(p.translate([0, 0, -z])); assert m.is_watertight, n; m.export(os.path.join(AQUI, "stl", n + ".stl")); print("%-24s %s mm" % (n, np.round(m.extents, 1).tolist()))
    cable_corte().guardar("AP_HIBRIDO_CORTE"); conector(170).guardar("AP_HIBRIDO_CONECTOR"); e = conector(95, 20); e.guardar("AP_HIBRIDO_DESPIECE")
    e = puerto(18); e.add("tapa_polvo", tapa_puerto(), "naranja", mover(z=26)); e.guardar("AP_PUERTO"); tablero().guardar("AP_TABLERO"); tablero(False).guardar("AP_TABLERO_SIN_PLC"); puerta().guardar("AP_TABLERO_PUERTA"); tablero(True, True).guardar("AP_TABLERO_GRANDE"); puerta(True).guardar("AP_TABLERO_GRANDE_PUERTA"); medida(False); return bool(mal)


EN_PIE += ("AP_TABLERO_SIN_PLC", "AP_TABLERO_GRANDE", "AP_TABLERO_GRANDE_PUERTA")
if __name__ == "__main__": sys.exit(main())
