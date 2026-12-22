#!/usr/bin/env python3
"""Corrige en su sitio palabras sueltas que recibieron el trozo de frase de otra hoja.
uso: corrige_fragmentos.py [--ver] ID...      (--ver solo lista, no guarda)
No toca la palabra si la línea vecina ya completa la frase («Temperatura» / «de la caja»)."""
import json, os, re, sys, subprocess
from concurrent.futures import ProcessPoolExecutor
import pymupdf
AQUI = os.path.dirname(os.path.abspath(__file__)); DS = os.path.join(AQUI, "..", "..", "public", "datasheets")
FR = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"; FB = FR.replace("Regular", "Bold")
BIEN = json.load(open(os.path.join(AQUI, "fragmentos.json")))  # inglés -> [[trozos malos], traducción suelta]
pymupdf.TOOLS.mupdf_display_errors(False)

def lineas(pg):
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).strip()
            if t: yield t, pymupdf.Rect(l["bbox"]), l["dir"], l["spans"][0]

def raiz(t): return re.sub(r"[^a-záéíóúñ]", "", t.lower().split()[0])[:5]

def arregla(a):
    i, ver = a; z = os.path.join(DS, "pdf_es", i + ".pdf"); A = pymupdf.open(os.path.join(DS, "pdf", i + ".pdf")); Z = pymupdf.open(z); hechos = []
    for p in range(min(len(A), len(Z))):
        pg = Z[p]; src = [x for x in lineas(A[p]) if x[0] in BIEN]
        if not src: continue
        es = list(lineas(pg)); tarea = []; usadas = set()
        for t, r, d, s in src:
            malo, bueno = BIEN[t]; tam = s["size"]; c = (r.tl + r.br) / 2; mejor = None
            for n, (u, q, e, w) in enumerate(es):
                if u not in malo or n in usadas: continue
                k = (q.tl + q.br) / 2; dist = abs(k.x - c.x) + abs(k.y - c.y)
                if abs(k.x - c.x) < max(60, r.width) and abs(k.y - c.y) < 1.5 * tam and (not mejor or dist < mejor[0]): mejor = (dist, n)
            if not mejor: continue
            n = mejor[1]; u, q, e, w = es[n]; rz = raiz(bueno); al = max(tam, 5); cerca = ""
            for m, (v, o, *_ ) in enumerate(es):
                if m == n: continue
                gx = max(o.x0 - q.x1, q.x0 - o.x1); gy = max(o.y0 - q.y1, q.y0 - o.y1)
                if (gy < .7 * al and gx < 0) or (gx < .9 * al and gy < -.3 * al): cerca += " " + v.lower()
            if rz and rz in cerca: continue
            usadas.add(n); tarea.append((t, malo, bueno, r, d, s, q)); hechos.append((p + 1, t, u, bueno, cerca.strip()[:60]))
        if ver or not tarea: continue
        for *_, d, s, q in tarea:
            k = (q.tl + q.br) / 2; g = .12 * s["size"]
            pg.add_redact_annot(pymupdf.Rect(q.x0 + .5, k.y - g, q.x1 - .5, k.y + g) if abs(d[0]) > .5 else pymupdf.Rect(k.x - g, q.y0 + .5, k.x + g, q.y1 - .5), fill=False)
        pg.apply_redactions(images=0, graphics=0)
        for t, malo, bueno, r, d, s, q in tarea:
            neg = "bold" in s["font"].lower() or s["flags"] & 16; f = pymupdf.Font(fontfile=FB if neg else FR); tam = s["size"]; largo = f.text_length(bueno, tam)
            hor = abs(d[0]) > .5; cabe = max(r.width if hor else r.height, q.width if hor else q.height) * 1.08
            if largo > cabe: tam = max(tam * cabe / largo, tam * .6); largo = f.text_length(bueno, tam)
            c = (r.tl + r.br) / 2; col = tuple((s["color"] >> x & 255) / 255 for x in (16, 8, 0)); kw = dict(fontsize=tam, fontname="CB9" if neg else "CR9", fontfile=FB if neg else FR, color=col)
            if hor: pg.insert_text((c.x - largo / 2 if r.width <= 6 * s["size"] else r.x0, s["origin"][1]), bueno, **kw)
            else: pg.insert_text((s["origin"][0], c.y + largo / 2 * (1 if d[1] < 0 else -1)), bueno, rotate=90 if d[1] < 0 else 270, **kw)
    if hechos and not ver:
        Z.subset_fonts(); Z.save(z + ".t", garbage=3, deflate=True); n = len(Z); Z.close(); assert len(pymupdf.open(z + ".t")) == n; os.replace(z + ".t", z)
    return i, hechos

if __name__ == "__main__":
    ver = "--ver" in sys.argv; ids = [x for x in sys.argv[1:] if x != "--ver"]
    with ProcessPoolExecutor() as x:
        for i, h in x.map(arregla, [(i, ver) for i in ids]):
            for q in h: print(i, *q, sep=" | ")
