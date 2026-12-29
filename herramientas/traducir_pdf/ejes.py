#!/usr/bin/env python3
"""Devuelve a su lugar los rótulos verticales (ejes de gráficas) que falten en una hoja traducida.
uso: ejes.py [--ver] ID...     --ver solo cuenta y lista los textos sin traducción guardada
También lo usan trad_apply.py (para escribir en vertical) y biblioteca.py (para avisar si algo se perdió)."""
import json, os, re, sys
from concurrent.futures import ProcessPoolExecutor
import pymupdf
AQUI = os.path.dirname(os.path.abspath(__file__)); DS = os.path.join(AQUI, "..", "..", "public", "datasheets")
FR = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"; FB = FR.replace("Regular", "Bold")
letras = lambda t: len(re.findall("[A-Za-zÀ-ÿ]", t))
pymupdf.TOOLS.mupdf_display_errors(False)

def tapado(pg):
    """Función que dice si un texto quedó debajo de una imagen puesta después (no se ve en la hoja)."""
    op = [pymupdf.Rect(q["bbox"]) for q in pg.get_image_info(xrefs=True) if not q.get("has-mask")]      # las transparentes (marcas de agua) no tapan
    log = pg.get_bboxlog(); im = [(n, pymupdf.Rect(b)) for n, (t, b) in enumerate(log) if t == "fill-image" and any(abs(pymupdf.Rect(b) - v) < 3 for v in op)]
    tx = [(n, pymupdf.Rect(b)) for n, (t, b) in enumerate(log) if "text" in t] if im else []
    def f(bb):
        r = pymupdf.Rect(bb); c = (r.tl + r.br) / 2
        enc = [q for q in im if q[1].x0 - 1 <= r.x0 and q[1].y0 - 1 <= r.y0 and q[1].x1 + 1 >= r.x1 and q[1].y1 + 1 >= r.y1]
        if not enc: return False
        n = [k for k, b in tx if b.intersects(r)]
        return bool(n) and all(any(q[0] > k for q in enc) for k in n)
    return f

def letra(pg, base):
    """Nombre de letra que la hoja todavía no usa: si se repite, sale la versión recortada de antes y se ven cuadritos."""
    ya = {f[4] for f in pg.get_fonts()}; n = 0
    while f"{base}{n}" in ya: n += 1
    return f"{base}{n}"

def escribe(pg, es, bb, d, size, neg, col, ini=False, fn=None):
    """Escribe en vertical sobre la misma línea base; encoge si no cabe. Nunca deja de escribir."""
    f = pymupdf.Font(fontfile=FB if neg else FR); L = bb[3] - bb[1]; largo = f.text_length(es, size); cabe = max(L * 1.2, L + size * 2)
    if largo > cabe: size = max(size * cabe / largo, size * .6); largo = f.text_length(es, size)
    an = bb[2] - bb[0]; cy = (bb[1] + bb[3]) / 2; sube = d[1] < 0
    x = bb[2] - .21 * an if sube else bb[0] + .21 * an
    if ini or re.match(r"[,\-–−]|\S+   ", es): y = bb[3] if sube else bb[1]          # sigue a un símbolo escrito aparte
    else: y = cy + largo / 2 * (1 if sube else -1)
    alto = pg.rect.height if pg.rotation in (0, 180) else pg.rect.width
    if sube: y = min(max(y, largo + 2), alto - 2)
    else: y = max(min(y, alto - 2 - largo), 2)
    pg.insert_text((x, y), es, fontsize=size, fontname=fn or letra(pg, "EB" if neg else "ER"), fontfile=FB if neg else FR, color=col, rotate=90 if sube else 270)

def lineas(pg, vert=True):
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).strip()
            if t and (abs(l["dir"][0]) < .1) == vert: yield t, l["bbox"], l["dir"], max(l["spans"], key=lambda s: len(s["text"]))

def toca(a, b): return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])

def perdidos(A, Z):
    for p in range(min(len(A), len(Z))):
        o = list(lineas(A[p]))
        if not o: continue
        z = list(lineas(Z[p])); tap = None
        for t, bb, d, s in o:
            if letras(t) < 4 or sum(letras(u) for u, c, *_ in z if toca(bb, c)) >= 3: continue
            tap = tap or tapado(A[p])
            if not tap(bb): yield p, t, bb, d, s, o, z

def limpia(t): return re.sub(r"[\t\n\r]", " ", t.replace("∼", "~").replace("\uf06d", "µ").replace("\uf057", "Ω").replace("\x03", "µ").replace("\uf02d", "−")).strip()

def busca(t, M):
    for k in (t, re.sub(r"\s+", " ", t)):
        if M.get(k): return limpia(M[k])

def arregla(a):
    i, ver, M = a; A = pymupdf.open(os.path.join(DS, "pdf", i + ".pdf")); z = os.path.join(DS, "pdf_es", i + ".pdf"); Z = pymupdf.open(z)
    faltan, sin, por = 0, [], {}
    for p, t, bb, d, s, o, es in perdidos(A, Z):
        faltan += 1; por.setdefault(p, []).append((t, bb, d, s, o, es)); 
        if not busca(t, M): sin.append(t)
    if ver or not por: return i, faltan, sin
    for p, L in por.items():
        pg = Z[p]; hor = list(lineas(pg, False)); borra = []
        bloques = [b for b in A[p].get_text("dict")["blocks"] if len(b.get("lines", [])) > 1 and all(abs(l["dir"][0]) < .1 for l in b["lines"])]
        for t, bb, d, s, o, es in L:
            # restos del original (un paréntesis o una letra suelta)
            borra += [c for u, c, *_ in es if letras(u) < 3 and toca(bb, c) and not any(u == v and toca(c, e) for v, e, *_ in o)]
            # traducción de varios rótulos juntos que quedó escrita en horizontal
            for b in bloques:
                if toca(b["bbox"], bb):
                    junto = busca(" ".join("".join(q["text"] for q in l["spans"]).strip() for l in b["lines"]), M)
                    if junto: borra += [c for u, c, *_ in hor if u in junto and letras(u) and toca((b["bbox"][0] - 45, b["bbox"][1] - 12, b["bbox"][2] + 60, b["bbox"][3] + 12), c)]
        for c in borra:
            v = c[3] - c[1] > c[2] - c[0]; m = [(c[0] + c[2]) / 2, (c[1] + c[3]) / 2]; g = .6
            pg.add_redact_annot(pymupdf.Rect(m[0] - g, c[1] + .3, m[0] + g, c[3] - .3) if v else pymupdf.Rect(c[0] + .3, m[1] - g, c[2] - .3, m[1] + g), fill=False)
        if borra: pg.apply_redactions(images=0, graphics=0)
        fu = letra(pg, "ER"), letra(pg, "EB")
        for t, bb, d, s, *_ in L:
            escribe(pg, busca(t, M) or limpia(t), bb, d, s["size"], "bold" in s["font"].lower() or bool(s["flags"] & 16), tuple((s["color"] >> x & 255) / 255 for x in (16, 8, 0)), False, fu["bold" in s["font"].lower() or bool(s["flags"] & 16)])
    Z.subset_fonts(); Z.save(z + ".t", garbage=3, deflate=True); n = len(Z); Z.close(); assert len(pymupdf.open(z + ".t")) == n; os.replace(z + ".t", z)
    return i, faltan, sin

if __name__ == "__main__":
    ver = "--ver" in sys.argv; ids = [x for x in sys.argv[1:] if not x.startswith("--")]
    M = json.load(open(os.path.join(AQUI, "memoria_traduccion.json"))); sin = set(); n = 0
    with ProcessPoolExecutor(4) as x:
        for i, f, s in x.map(arregla, [(i, ver, M) for i in ids]):
            n += f; sin |= set(s)
            if f: print(i, f, "rótulos", "faltan" if ver else "devueltos", flush=True)
    print("total", n, "| sin traducción guardada:", len(sin)); 
    if ver:
        for t in sorted(sin): print("  ", t)
