#!/usr/bin/env python3
"""Ensambles para ver en 3D (web/modelos3d/), con las mismas piezas y posiciones que comprueba ensamble.py:
  AP_HOME_DOS_PIEZAS.glb  cerebro y POTENCIA MINI con su caja y la tapa levantada
  AP_PLC_EN_CAJA.glb      AP PLC C24 rev B en su caja, tapa levantada
  AP_CEREBRO_EN_CAJA.glb y AP_FUERZA_EN_CAJA.glb  los dos PLC en su caja (el Fuerza con disipador y patas)
  AP_CAJA_RACK.glb        caja, tapa y unión del AP Rack 16"""
import os
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial
import accesorios as A
import ensamble as E


def pintar(m, rgb, alfa=1.0, nombre="pieza"):
    m = m.copy(); m.unmerge_vertices()                     # caras planas
    m.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(name=nombre, baseColorFactor=[int(255 * c) for c in rgb] + [int(255 * alfa)], metallicFactor=0.0, roughnessFactor=0.65, alphaMode="BLEND" if alfa < 1 else "OPAQUE", doubleSided=True))
    return m


def sumar(esc, otra, mov, pre):
    """Agrega la placa junta por material (una malla por color): cientos de piezas sueltas hacían el armado muy lento."""
    grupos = {}
    for n in otra.graph.nodes_geometry:
        M, g = otra.graph[n]; m = otra.geometry[g]; mat = getattr(m.visual, "material", None)
        c = getattr(mat, "baseColorFactor", None); c = tuple(int(v) for v in c) if c is not None else (128, 128, 133, 255)
        k = c + (round(float(getattr(mat, "metallicFactor", 0) or 0), 2), round(float(getattr(mat, "roughnessFactor", 0.6) or 0.6), 2))
        grupos.setdefault(k, []).append((trimesh.transform_points(m.vertices, M), m.faces if np.linalg.det(M[:3, :3]) > 0 else m.faces[:, ::-1]))
    for i, (k, L) in enumerate(grupos.items()):
        v, f, n = [], [], 0
        for a, b in L: v.append(a); f.append(b + n); n += len(a)
        m = trimesh.Trimesh(np.vstack(v), np.vstack(f), process=False)
        m.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(name="%smat%d" % (pre, i), baseColorFactor=list(k[:4]), metallicFactor=k[4], roughnessFactor=k[5], doubleSided=True))
        poner(esc, m, mov, "%splaca%d" % (pre, i))


def poner(esc, m, mov, nombre):
    T = np.eye(4); T[:3, 3] = mov; esc.add_geometry(m, node_name=nombre, geom_name=nombre, transform=T)


def guardar(esc, nombre):
    # mm con Z arriba -> metros con Y arriba (glTF)
    esc.apply_transform(np.array([[.001, 0, 0, 0], [0, 0, .001, 0], [0, -.001, 0, 0], [0, 0, 0, 1.0]]))
    ruta = os.path.join(E.M3D, nombre + ".glb"); esc.export(ruta); print(nombre, os.path.getsize(ruta) // 1024, "KB")


def montaje(esc, carpeta, mov, color, color_tapa, sube, pre):
    glb, caja, tapa, z0, alto = E.MONTAJES[carpeta]
    poner(esc, pintar(A.a_trimesh(E.F[caja]()), color, nombre=pre + "caja"), mov, pre + "caja")
    poner(esc, pintar(E.tapa_montada(carpeta, tapa, alto), color_tapa, nombre=pre + "tapa"), np.add(mov, [0, 0, sube]), pre + "tapa")
    sumar(esc, E.placa(carpeta, glb, z0)[0], mov, pre)


def main():
    crema, grafito, naranja = (0.66, 0.60, 0.50), (0.16, 0.17, 0.18), (0.90, 0.42, 0.10)
    s = trimesh.Scene()
    montaje(s, "home_cerebro", [0, 0, 0], crema, crema, 26, "cerebro_"); montaje(s, "home_potencia_mini", [80, 0, 0], grafito, naranja, 26, "mini_")
    guardar(s, "AP_HOME_DOS_PIEZAS")
    s = trimesh.Scene(); montaje(s, "plcb", [0, 0, 0], grafito, naranja, 60, "plc_"); guardar(s, "AP_PLC_EN_CAJA")
    s = trimesh.Scene(); montaje(s, "plc_cerebro", [0, 0, 0], grafito, naranja, 60, "cerebro_"); guardar(s, "AP_CEREBRO_EN_CAJA")
    s = trimesh.Scene(); montaje(s, "plc_fuerza", [0, 0, 0], grafito, naranja, 60, "fuerza_")
    for n, m in A.disipador_fuerza().items(): poner(s, pintar(A.a_trimesh(m), (0.10, 0.33, 0.55) if n.startswith("lamina") else (0.75, 0.76, 0.78), nombre=n), [0, 0, 0], n)
    poner(s, pintar(A.a_trimesh(A.patas_montadas()), grafito, nombre="patas"), [0, 0, 0], "patas")
    guardar(s, "AP_FUERZA_EN_CAJA")
    s = trimesh.Scene(); poner(s, pintar(A.a_trimesh(A.caja_rack()), grafito, nombre="caja"), [0, 0, 0], "caja")
    poner(s, pintar(A.a_trimesh(A.tapa_caja_rack()), naranja, nombre="tapa"), [0, 0, 78], "tapa"); poner(s, pintar(A.a_trimesh(A.union_cajas_rack()), naranja, nombre="union"), [215, 50, 0], "union")
    guardar(s, "AP_CAJA_RACK")


if __name__ == "__main__":
    main()
