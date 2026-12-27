#!/usr/bin/env python3
"""Ensambla en la computadora cada placa (GLB de KiCad) con su caja y su tapa y comprueba que de verdad coinciden:
  1. cada pieza imprimible es UN solo cuerpo (nada flotando);
  2. los postes tienen el barreno justo debajo de los agujeros de la placa;
  3. ninguna pieza de la placa queda metida en el plástico de la caja ni de la tapa;
  4. frente a cada conector del borde hay salida libre (si la caja estuviera en espejo, falla aquí);
  5. la pieza más alta cabe bajo la tapa;
  6. la placa puede entrar a la caja por arriba;
  7. disipador de la Rack 16: la barra pasa por el piso sin tocar plástico, queda bajo las 16 islas de cobre y ninguna pata la alcanza;
  8. cuánto queda libre en las cajas de registro (AP Home POTENCIA MINI).
Con «pip install embreex» tarda la cuarta parte y da lo mismo.
Es geometría del diseño: no sustituye imprimir y montar con las piezas en la mano.     python3 ensamble.py"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import trimesh
import accesorios as A

M3D = os.path.join(A.HERE, "..", "web", "modelos3d")
# carpeta: (GLB, caja, tapa, cara superior de la placa, alto de la caja)
MONTAJES = {
    "plc_cerebro": ("AP_PLC_CEREBRO", "caja_plc_cerebro", "tapa_plc_cerebro", A.CAJA_Z0, A.CAJA_Z0 + A.alto_int("plc_cerebro")),
    "plc_fuerza": ("AP_PLC_FUERZA", "caja_plc_fuerza", "tapa_plc_fuerza", A.CAJA_Z0, A.CAJA_Z0 + A.CAJA_ALTO_INT),
    "plc": ("AP_PLC_C24", "caja_plc", "tapa_caja_plc", A.CAJA_Z0, A.CAJA_Z0 + A.CAJA_ALTO_INT),
    "plcb": ("AP_PLC_C24B", "caja_plc", "tapa_caja_plc", A.CAJA_Z0, A.CAJA_Z0 + A.CAJA_ALTO_INT),
    "rack16": ("AP_RACK16", "caja_rack", "tapa_caja_rack", A.CAJA_Z0, A.CAJA_Z0 + A.CAJA_ALTO_INT),
    **{k: (g, "caja_" + k, "tapa_caja_rack", A.CAJA_Z0, A.CAJA_Z0 + A.CAJA_ALTO_INT) for k, g in
       (("in16", "AP_IN16"), ("ai8", "AP_AI8"), ("led8", "AP_LED8"), ("rl4", "AP_RL4"), ("ao4", "AP_RACKAO4"), ("rl16", "AP_RL16"), ("sen8", "AP_SEN8"))},
    **{"sense_" + k: ("AP_SENSE_" + k.upper(), "caja_sense", "tapa_sense", A.CAJA_Z0, A.CAJA_Z0 + A.alto_int("sense_agua")) for k in A.SENSE},
    "rl4+ventilada": ("AP_RL4", "caja_rl4", "tapa_rack_ventilada", A.CAJA_Z0, A.CAJA_Z0 + A.CAJA_ALTO_INT),
    "rack16+disipador": ("AP_RACK16", "caja_rack_disipador", "tapa_rack_ventilada", A.CAJA_Z0, A.CAJA_Z0 + A.CAJA_ALTO_INT),
    "home_potencia_mini": ("AP_HOME_POT_MINI", "caja_home_mini", "tapa_home_mini", A.MINI_Z0, A.MINI_ALTO),
    "home_cerebro": ("AP_HOME_CEREBRO", "caja_home_cerebro", "tapa_home_cerebro", A.CER_Z0, A.CER_ALTO),
}
F = {x[1]: x[3] for x in A.IMPRIMIBLES}
# Medidas publicadas (fuentes en home_potencia_mini/LEEME.md): exterior largo x ancho x fondo. El interior útil descuenta 1 mm de lámina por pared [H].
REGISTROS = [("Chalupa 2 x 4 in, fondo 1-1/2 in", 95.0, 54.0, 38.1), ("Chalupa 2 x 4 in, fondo 1-7/8 in", 95.0, 54.0, 47.6), ("Cuadrada 4 x 4 in, fondo 1.563 in", 101.6, 101.6, 39.7)]


def tapa_montada(carpeta, nombre, alto):
    """Tapa en su lugar. Las de Home se imprimen volteadas: aquí se regresan (giro de 180° sobre el eje Y)."""
    t = A.a_trimesh(F[nombre]())
    if nombre.startswith("tapa_home"):
        W = A.PLACAS[carpeta]["ancho"]
        t.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [0, 1, 0])); t.apply_translation([W, 0, alto + A.HM_TAPA])
    else:
        t.apply_translation([0, 0, alto])
    return t


def placa(carpeta, glb, z0):
    """Placa en el marco de la caja, en mm. Devuelve la escena y una nube de puntos (vértices y puntos sobre las caras)."""
    esc = trimesh.load(os.path.join(M3D, glb + ".glb")); H = A.PLACAS[carpeta]["alto"]
    # GLB: x = x_kicad, z = y_kicad (abajo), y = altura; en metros, con la placa en (100, 100) mm
    T = np.array([[1000, 0, 0, -100], [0, 0, -1000, 100 + H], [0, 1000, 0, z0 - A.GRUESO_PLACA], [0, 0, 0, 1.0]])
    esc.apply_transform(T)
    m = esc.to_geometry() if hasattr(esc, "to_geometry") else esc.dump(concatenate=True)
    pts, _ = trimesh.sample.sample_surface(m, 25000, seed=7)
    v = m.vertices[np.random.default_rng(7).choice(len(m.vertices), min(8000, len(m.vertices)), replace=False)]
    return esc, m, np.vstack([pts, v])


def revisar_disipador(c, pts, z0):
    """Barra y almohadilla contra la caja y la placa. pts: nube de puntos de la placa."""
    mal = []; D = A.disipador(); caja = A.M(A.manifold_malla(c)); x0, x1, y0, y1 = A.DIS_BARRA; bajo = z0 - A.GRUESO_PLACA
    for n, m in D.items():
        if (caja ^ m).volume() > 0.5: mal.append("el disipador (%s) choca con la caja" % n)
    en = pts[(pts[:, 0] > x0 - 1) & (pts[:, 0] < x1 + 1) & (pts[:, 1] > y0 - 1) & (pts[:, 1] < y1 + 1)]
    if (en[:, 2] < bajo - 0.15).any(): mal.append("hay patas o piezas por debajo de la placa encima de la barra: harían corto con el aluminio")
    faltan = [q for q in range(16) if not x0 <= 36.1 + 17.2 * (q // 2) + 8.6 * (q % 2) <= x1]
    if faltan: mal.append("transistores fuera de la barra: %s" % faltan)
    return mal


def revisar_fuerza(c, pts, z0):
    """PLC Fuerza: disipador, barra, lámina y patas contra la caja y contra la placa; los 8 interruptores sobre la barra."""
    mal = []; caja = A.M(A.manifold_malla(c)); D = A.disipador_fuerza(); patas = A.patas_montadas(); x0, x1, y0, y1 = A.FZ_BARRA; bajo = z0 - A.GRUESO_PLACA
    for n, m in list(D.items()) + [("patas", patas)]:
        if (caja ^ m).volume() > 0.5: mal.append("%s choca con la caja" % n)
    if (D["disipador_aletas"] ^ patas).volume() > 0.5: mal.append("las patas chocan con el disipador")
    en = pts[(pts[:, 0] > x0 - 1) & (pts[:, 0] < x1 + 1) & (pts[:, 1] > y0 - 1) & (pts[:, 1] < y1 + 1)]
    if (en[:, 2] < bajo - 0.15).any(): mal.append("hay patas o piezas bajo la placa encima de la barra")
    if min(p[2] for p in [patas.bounding_box()]) >= D["disipador_aletas"].bounding_box()[2]: mal.append("las aletas tocan el riel")
    if not (y0 < 66.0 and y1 > 73.0): mal.append("los interruptores no quedan sobre la barra")
    return mal


def revisar_pantalla(c, t, pts, z0):
    """PLC Cerebro: el módulo de pantalla (86 x 50) cabe entre la placa y la tapa, y su cara queda al fondo de la ventana."""
    mal = []; x0, x1, y0, y1 = A.PANTALLA_MODULO; m = A.bb(x0, x1, y0, y1, z0 + 11.0, z0 + A.PANTALLA_ALTO)
    if (A.M(A.manifold_malla(t)) ^ m).volume() > 0.5: mal.append("la pantalla choca con la tapa")
    if (A.M(A.manifold_malla(c)) ^ m).volume() > 0.5: mal.append("la pantalla choca con la caja")
    en = pts[(pts[:, 0] > x0) & (pts[:, 0] < x1 - 5) & (pts[:, 1] > y0) & (pts[:, 1] < y1)]
    if en[:, 2].max() > z0 + 10.5: mal.append("una pieza de %.1f mm queda debajo de la pantalla" % (en[:, 2].max() - z0))
    return mal


def revisar(carpeta):
    glb, caja, tapa, z0, alto = MONTAJES[carpeta]; pedido, carpeta = carpeta, carpeta.split("+")[0]; P = A.PLACAS[carpeta]; W, H = P["ancho"], P["alto"]; mal = []
    c, t = A.a_trimesh(F[caja]()), tapa_montada(carpeta, tapa, alto)
    esc, m, pts = placa(carpeta, glb, z0)
    alta = float(m.bounds[1][2])
    if abs(m.bounds[0][0]) > 0.6 or abs(m.bounds[0][1]) > 0.6: mal.append("la placa no quedó centrada en la caja")
    if alta > alto: mal.append("la pieza más alta no cabe bajo la tapa")
    # postes
    for (x, y) in P["agujeros"]:
        if carpeta == "plc_fuerza" and A._en_barra_fuerza(x, H - y): continue          # ese tornillo va a la barra, no a un poste
        d = c.contains([[x, H - y, z0 - 3.0], [x + 2.0, H - y, z0 - 3.0], [x - 2.0, H - y, z0 - 3.0]])
        if d[0] or not (d[1] or d[2]): mal.append("poste mal puesto en (%.1f, %.1f)" % (x, y))
    # interferencias: puntos de la placa dentro del plástico (se quita la piel de 0.05 mm del apoyo en los postes)
    q = pts[np.abs(pts[:, 2] - (z0 - A.GRUESO_PLACA)) > 0.08]
    n = c.contains(q); u = t.contains(q[np.abs(q[:, 2] - z0) > 0.08])
    if n.any(): mal.append("%d puntos de la placa dentro de la caja, p. ej. %s" % (n.sum(), q[n][0].round(1).tolist()))
    if u.any(): mal.append("%d puntos de la placa dentro de la tapa" % u.sum())
    # la placa entra por arriba, en línea recta, sin chocar con nada (con todo y las piezas que asoman del borde)
    s = pts[::9]
    if any(c.contains(s + [0, 0, k]).any() for k in np.linspace(0.3, alto - z0 + 2.0, 14)): mal.append("la placa no puede entrar por arriba")
    if pedido == "plc_fuerza": mal += revisar_fuerza(c, pts, z0)
    if pedido == "plc_cerebro": mal += revisar_pantalla(c, t, pts, z0)
    if pedido.endswith("+disipador"): mal += revisar_disipador(c, pts, z0)
    # caja contra tapa
    if (F[caja]() ^ A.M(A.manifold_malla(t))).volume() > 1.0: mal.append("la tapa se encima con la caja")
    # salida de los conectores del borde
    libres = 0
    for v in P["conectores"]:
        if v["huella"].startswith(("SolderJumper", "PinHeader", "PinSocket")): continue
        x0, y0, x1, y1 = v["caja"]; vert = v["huella"].startswith("JST")
        zz = z0 + (9.0 if vert else 3.0)                      # altura por donde sale el cable
        if v["huella"].startswith("RJ45"): o = [[x1, H - (y0 + (y1 - y0) * f), zz] for f in (0.15, 0.5, 0.85)]; d = [1.0, 0, 0]
        else:
            arriba = y0 < H - y1; yy = H - y0 if arriba else H - y1
            o = [[x0 + (x1 - x0) * f, yy, zz] for f in (0.1, 0.5, 0.9)]; d = [0, 1.0 if arriba else -1.0, 0]
        s = np.vstack([np.array(o) + np.array(d) * k for k in np.arange(0.2, 14, 0.4)])
        if c.contains(s).any() or t.contains(s).any(): mal.append("%s (%s): el plástico tapa la salida" % (v["ref"], v["valor"]))
        else: libres += 1
    return mal, {"placa": pedido, "caja": caja, "conectores_libres": libres, "alto_placa_mm": round(alta - z0, 1), "libre_bajo_tapa_mm": round(alto - alta, 1),
                 "exterior_mm": [round(float(a), 1) for a in trimesh.util.concatenate([c, t]).extents]}, (esc, c, t)


def cabe(ext):
    """Espacio que sobra al meter la caja de la MINI en cada caja de registro."""
    a, b, h = sorted(ext[:2], reverse=True) + [ext[2]]; sal = []
    for n, L, An, f in REGISTROS:
        r = [L - 2 - a, An - 2 - b, f - 1 - h]
        sal.append({"registro": n, "sobra_mm": [round(v, 1) for v in r], "cabe": min(r) >= 0})
    return sal


def _uno(carpeta):
    return revisar(carpeta)[:2]


def espejo():
    """La propia prueba, a prueba: una caja en espejo TIENE que fallar."""
    buena = F["caja_rack"]; F["caja_rack"] = lambda: buena().mirror([0, 1, 0]).translate([0, 100.0, 0])
    try: return any("tapa la salida" in v for v in revisar("rack16")[0])
    finally: F["caja_rack"] = buena


def main():
    mal, filas = [], []
    for x in A.IMPRIMIBLES:
        k = len(x[3]().decompose())
        if k != 1: mal.append("%s: son %d cuerpos sueltos" % (x[1], k))
    import rotulos                                                         # los letreros (0.6 mm por fuera de la pared) no cambian el ajuste y multiplican las caras: aquí se revisa sin ellos
    rotulos.letras = lambda *a, **k: A.M()
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        res = list(ex.map(_uno, MONTAJES))
    for carpeta, (e, r) in zip(MONTAJES, res):
        mal += [carpeta + ": " + v for v in e]; filas.append(r)
        print("%-19s %-18s %2d salidas libres · alto %.1f mm, sobran %.1f bajo la tapa · exterior %s%s" % (carpeta, r["caja"], r["conectores_libres"], r["alto_placa_mm"], r["libre_bajo_tapa_mm"], r["exterior_mm"], "  <-- FALLA" if e else ""))
    c = cabe([r for r in filas if r["placa"] == "home_potencia_mini"][0]["exterior_mm"])
    for r in c: print("  MINI en %s: %s, sobran %s mm" % (r["registro"], "cabe" if r["cabe"] else "NO CABE", r["sobra_mm"]))
    with open(os.path.join(A.HERE, "ensambles.json"), "w", encoding="utf-8") as fh:
        json.dump({"nota": "Geometría del diseño; nada impreso ni montado", "ensambles": filas, "mini_en_registro": c}, fh, ensure_ascii=False, indent=1); fh.write("\n")
    if not espejo(): mal.append("la prueba no detecta una caja en espejo")
    if mal:
        print("FALLAS DE ENSAMBLE:"); [print(" -", v) for v in mal]; sys.exit(1)
    print("Ensambles 3D: %d placas entran en su caja con todas las salidas libres (geometría, nada impreso)" % len(filas))


if __name__ == "__main__":
    main()
