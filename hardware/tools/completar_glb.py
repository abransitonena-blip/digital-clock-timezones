#!/usr/bin/env python3
"""Agrega a un GLB de KiCad las piezas que kicad-cli OMITE al exportar:
  - las de modelo VRML (.wrl): justo las más altas (fuente Hi-Link, relés, RJ45); la forma sale de tools/modelos_propios/;
  - las que la librería de KiCad 9 nombra pero no trae en STEP (botón, conector VH, USB-C, fusible 2512): cuerpo sencillo de SUPLENTES.

    python3 tools/completar_glb.py salida.glb placa.kicad_pcb [registro de kicad-cli]          (repetible: si ya están, no las duplica)
"""
import json, math, os, re, struct, sys

PROPIOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modelos_propios")
GRUESO = 1.6          # mm: cara superior de la placa en el GLB
# cuerpo sencillo: cajas (x0, y0, x1, y1, z0, z1, color) en mm, ejes de la huella (Y hacia ABAJO), alturas de dibujo [H]
SUPLENTES = {
    "L_Changjiang_FXL0630": [(-3.5, -3.3, 3.5, 3.3, 0, 2.8, (0.22, 0.22, 0.24))],
    "SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm": [(-1.95, -2.45, 1.95, 2.45, 0.1, 1.6, (0.1, 0.1, 0.11))] +
        [(x * 2.45 - 0.55, y - 0.2, x * 2.45 + 0.55, y + 0.2, 0, 0.25, (0.78, 0.80, 0.84)) for x in (-1, 1) for y in (-1.905, -0.635, 0.635, 1.905)],
    "SW_Push_1P1T_XKB_TS-1187A": [(-2.55, -2.55, 2.55, 2.55, 0, 1.0, (0.75, 0.76, 0.78)), (-1.2, -1.2, 1.2, 1.2, 1.0, 1.5, (0.1, 0.1, 0.11))],
    "JST_VH_B2P-VH_1x02_P3.96mm_Vertical": [(-1.95, -2.0, 5.91, 6.5, 0, 8.2, (0.90, 0.88, 0.80))],
    "USB_C_Receptacle_HRO_TYPE-C-31-M-12": [(-4.47, -3.65, 4.47, 3.65, 0, 3.2, (0.78, 0.80, 0.84))],
    "Fuse_2512_6332Metric": [(-3.15, -1.6, 3.15, 1.6, 0, 0.8, (0.85, 0.80, 0.60))],
}
NUM = r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?"


def formas(wrl):
    """Lista de (color, vértices en mm, triángulos). VRML de KiCad: 1 unidad = 2.54 mm."""
    t = re.sub(r"#[^\n]*", "", open(wrl, encoding="utf-8").read())
    sal = []
    for m in re.finditer(r"(?:translation\s+(%s)\s+(%s)\s+(%s)\s+children\s+)?Shape\s*\{(.*?)(?=(?:Transform\s*\{|Shape\s*\{|\Z))" % (NUM, NUM, NUM), t, re.S):
        d = [float(v or 0) for v in m.group(1, 2, 3)]; c = m.group(4)
        col = [float(v) for v in re.search(r"diffuseColor\s+(%s)\s+(%s)\s+(%s)" % (NUM, NUM, NUM), c).groups()]
        b = re.search(r"Box\s*\{\s*size\s+(%s)\s+(%s)\s+(%s)" % (NUM, NUM, NUM), c)
        if b:
            s = [float(v) / 2 for v in b.groups()]
            V = [[d[0] + s[0] * x, d[1] + s[1] * y, d[2] + s[2] * z] for z in (-1, 1) for (x, y) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            C = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
        else:
            n = [float(v) for v in re.findall(NUM, re.search(r"point\s*\[(.*?)\]", c, re.S).group(1))]
            V = [[n[i] + d[0], n[i + 1] + d[1], n[i + 2] + d[2]] for i in range(0, len(n), 3)]
            C, act = [], []
            for v in re.findall(r"-?\d+", re.search(r"coordIndex\s*\[(.*?)\]", c, re.S).group(1)):
                if v == "-1": C.append(act); act = []
                else: act.append(int(v))
        sal.append((col, [[2.54 * a for a in v] for v in V], [[f[0], f[i], f[i + 1]] for f in C for i in range(1, len(f) - 1)]))
    return sal


def prisma(x0, y0, x1, y1, z0, z1, col):
    V = [[x, -y, z] for z in (z0, z1) for (x, y) in ((x0, y1), (x1, y1), (x1, y0), (x0, y0))]
    C = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return list(col), V, [[f[0], f[i], f[i + 1]] for f in C for i in (1, 2)]


def bloques(t, abre):
    """Bloques (abre ...) del primer nivel donde aparezcan, con paréntesis balanceados y respetando las cadenas."""
    i = 0
    while True:
        i = t.find(abre, i)
        if i < 0: return
        n, j, cad = 0, i, False
        while True:
            ch = t[j]
            if ch == "\\" and cad: j += 2; continue
            if ch == '"': cad = not cad
            elif not cad: n += (ch == "(") - (ch == ")")
            j += 1
            if n == 0 and not cad: break
        yield t[i:j]
        i = j


def piezas(pcb):
    for f in bloques(open(pcb, encoding="utf-8").read(), "(footprint "):
        for m in bloques(f, "(model "):
            ruta = re.match(r'\(model\s+"([^"]+)"', m).group(1)
            base = os.path.splitext(os.path.basename(ruta))[0]
            if not ruta.endswith(".wrl") and base not in SUPLENTES: continue
            if '(layer "B.Cu")' in f[:400]: raise SystemExit("pieza VRML en la cara de abajo: no contemplado")
            at = [float(v) for v in re.search(r"\(at\s+([^)]+)\)", f).group(1).split()[:3]] + [0.0]
            ref = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', f).group(1)
            v3 = lambda k, o: [float(v) for v in (re.search(r"\(%s\s*\(xyz\s+([^)]+)\)" % k, m).group(1).split() if re.search(r"\(%s\s*\(xyz" % k, m) else o)]
            if ruta.endswith(".wrl") and (v3("rotate", [0, 0, 0]) != [0, 0, 0] or v3("scale", [1, 1, 1]) != [1, 1, 1]): raise SystemExit(ref + ": modelo con giro o escala propios, no contemplado")
            cuerpo = formas(os.path.join(PROPIOS, os.path.basename(ruta))) if ruta.endswith(".wrl") else [prisma(*c) for c in SUPLENTES[base]]
            yield ref, cuerpo, at[0], at[1], math.radians(at[2]), v3("offset", [0, 0, 0]) if ruta.endswith(".wrl") else [0, 0, 0]


def main(glb, pcb):
    b = open(glb, "rb").read()
    lj, _ = struct.unpack("<I4s", b[12:20]); j = json.loads(b[20:20 + lj])
    k = 20 + lj; lb, _ = struct.unpack("<I4s", b[k:k + 8]); binario = bytearray(b[k + 8:k + 8 + lb])
    ya = {n.get("name") for n in j["nodes"]}; mats = {}; puestas = []
    for ref, cuerpo, px, py, a, off in piezas(pcb):
        nombre = "PIEZA_" + ref
        if nombre in ya: continue
        prims = []
        for col, V, T in cuerpo:
            clave = tuple(col)
            if clave not in mats:
                mats[clave] = len(j.setdefault("materials", [])); metal = col[0] > 0.6
                j["materials"].append({"name": "wrl%d" % len(mats), "pbrMetallicRoughness": {"baseColorFactor": col + [1.0], "metallicFactor": 0.9 if metal else 0.0, "roughnessFactor": 0.35 if metal else 0.5}, "doubleSided": True})
            P = []
            for x, y, z in V:
                x, y, z = x + off[0], y + off[1], z + off[2]
                P.append([(px + x * math.cos(a) - y * math.sin(a)) / 1000, (GRUESO + z) / 1000, (py - (x * math.sin(a) + y * math.cos(a))) / 1000])
            P = [P[i] for t in T for i in t]                                   # caras planas: sin vértices compartidos
            for datos, tipo, comp, extra in ((b"".join(struct.pack("<3f", *p) for p in P), "VEC3", 5126, {"min": [min(p[i] for p in P) for i in range(3)], "max": [max(p[i] for p in P) for i in range(3)]}),):
                while len(binario) % 4: binario.append(0)
                j["bufferViews"].append({"buffer": 0, "byteOffset": len(binario), "byteLength": len(datos), "target": 34962}); binario += datos
                j["accessors"].append(dict({"bufferView": len(j["bufferViews"]) - 1, "componentType": comp, "count": len(P), "type": tipo}, **extra))
            prims.append({"attributes": {"POSITION": len(j["accessors"]) - 1}, "material": mats[clave]})
        j["meshes"].append({"name": nombre, "primitives": prims}); j["nodes"].append({"name": nombre, "mesh": len(j["meshes"]) - 1})
        j["scenes"][j.get("scene", 0)]["nodes"].append(len(j["nodes"]) - 1); puestas.append(ref)
    while len(binario) % 4: binario.append(0)
    j["buffers"][0]["byteLength"] = len(binario)
    s = json.dumps(j, separators=(",", ":")).encode(); s += b" " * (-len(s) % 4)
    with open(glb, "wb") as fh:
        fh.write(struct.pack("<4sII", b"glTF", 2, 28 + len(s) + len(binario)) + struct.pack("<I4s", len(s), b"JSON") + s + struct.pack("<I4s", len(binario), b"BIN\0") + binario)
    print("%s: piezas agregadas: %s" % (os.path.basename(glb), ", ".join(puestas) or "ninguna"))


def faltantes(registro):
    """Modelos que kicad-cli dijo no encontrar y para los que tampoco hay suplente: se detiene en vez de dejar un hueco sin avisar."""
    t = open(registro, encoding="utf-8").read()
    malos = sorted({os.path.splitext(os.path.basename(r))[0] for r in re.findall(r"File not found: (\S+)", t)} - set(SUPLENTES))
    if malos: raise SystemExit("modelos sin suplente en tools/completar_glb.py: " + ", ".join(malos))


if __name__ == "__main__":
    if len(sys.argv) > 3: faltantes(sys.argv[3])
    main(*sys.argv[1:3])
