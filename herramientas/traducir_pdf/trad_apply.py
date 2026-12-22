import sys, json, os, pymupdf
sys.path.insert(0, os.path.dirname(__file__))
from trad_lib import *
src, docf, memf, out = sys.argv[1:5]
B = json.load(open(docf)); mem = json.load(open(memf))
FR = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"; FB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
import re as _re
import os as _os
BANDA = float(_os.environ.get('BANDA', '0.12'))  # súbela (p. ej. 0.45) si queda texto original bajo la traducción
def limpia(t):
    t = _re.sub('[①-⑨]', lambda m: str(ord(m[0]) - 0x245f) + ')', t)
    return _re.sub(r'[\ue000-\uf8ff]', '•', t)

def itb(page, r, es, **kw):
    es = limpia(es)
    rc = page.insert_textbox(r, es, **kw)
    if rc < 0 and r.height < kw["fontsize"] * 1.9:
        r2 = pymupdf.Rect(r.x0, r.y0, r.x1, r.y0 + kw["fontsize"] * 1.5)
        rc = page.insert_textbox(r2, es, **kw)
    return rc

fr = pymupdf.Font(fontfile=FR); fb = pymupdf.Font(fontfile=FB)
doc = pymupdf.open(src); falt = 0
for _p in doc:
    _mb = _p.mediabox; _cb = _p.cropbox
    if _p.rotation == 0 and (_cb.y0 < _mb.y0 - 0.1 or _cb.y1 > _mb.y1 + 0.1 or _cb.x0 < _mb.x0 - 0.1 or _cb.x1 > _mb.x1 + 0.1):
        _r = pymupdf.Rect(max(_cb.x0, _mb.x0), max(_cb.y0, _mb.y0), min(_cb.x1, _mb.x1), min(_cb.y1, _mb.y1))
        _p.set_cropbox(_r)
def rgb(c): return ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)
for pn, page in enumerate(doc):
    page.insert_font(fontname="LR", fontfile=FR); page.insert_font(fontname="LB", fontfile=FB)
    bl = [b for b in B if b["p"] == pn]; ops = []
    for b in bl:
        for k, m, bb, i in units(b):
            if k in mem and mem[k] and mem[k] != k: ops.append((b, bb, mem[k], m))
    pm = page.get_pixmap(dpi=72, alpha=False)
    def fondo(bb):
        from collections import Counter
        x0, y0, x1, y1 = [int(round(v)) for v in bb]; c = Counter()
        for x in range(max(0, x0), min(pm.width, x1 + 1)):
            for y in range(max(0, y0), min(pm.height, y1 + 1)):
                c[pm.pixel(x, y)] += 1
        p = c.most_common(1)[0][0] if c else (255, 255, 255)
        return tuple(v / 255 for v in p[:3])
    for b, bb, es, m in ops:
        # una franja fina por renglón: las fuentes chinas tienen cajas muy altas y una caja completa borraría las filas vecinas
        ff = fondo(bb)
        for lb in ([bb] if m == "linea" else [x["bbox"] for x in b["lines"]]):
            vert = lb[3] - lb[1] > 2.2 * b["size"]
            if vert: hh = min(lb[3] - lb[1], b["size"] * 1.2); q = pymupdf.Rect(lb[0] + 0.5, lb[1] + 0.3 * hh, lb[2] - 0.5, lb[3] - 0.3 * hh)
            else: cy = (lb[1] + lb[3]) / 2; q = pymupdf.Rect(lb[0] + 0.5, cy - BANDA * b["size"], lb[2] - 0.5, cy + BANDA * b["size"])
            page.add_redact_annot(q, fill=ff)
    page.apply_redactions(images=0, graphics=0)
    otros = [ln["bbox"] for x in bl for ln in x["lines"]]
    try:
        for im in page.get_image_info(): otros.append(list(im["bbox"]))
        for dw in page.get_drawings():
            r = dw["rect"]
            if (r.width <= 2.5 and r.height >= 6) : otros.append([r.x0, r.y0, r.x1, r.y1])
    except Exception: pass
    def dirde(b, bb):
        for x in b["lines"]:
            if x["bbox"] == bb: return x.get("dir", [1, 0])
        return b["lines"][0].get("dir", [1, 0]) if len(b["lines"]) == 1 else [1, 0]
    for b, bb, es, m in ops:
        dr = dirde(b, bb)
        if dr[0] == 0 and dr[1] != 0:
            f = fb if b["bold"] else fr; size = b["size"]; rot = 90 if dr[1] < 0 else 270
            largo = bb[3] - bb[1]; w1 = f.text_length(limpia(es), fontsize=size)
            if w1 > largo * 1.12: size = max(size * largo * 1.12 / w1, size * 0.5)
            r = pymupdf.Rect(bb[0] - 1, bb[1] - (w1 * size / size - largo) / 2 if False else bb[1] - 2, bb[2] + 2, bb[3] + size * 0.5)
            itb(page, r, es, fontname=("LB" if b["bold"] else "LR"), fontfile=(FB if b["bold"] else FR), fontsize=size, color=rgb(b["color"]), rotate=rot, align=1)
            continue
        f = fb if b["bold"] else fr; fn = "LB" if b["bold"] else "LR"; size = b["size"]; r = pymupdf.Rect(bb)
        col = rgb(b["color"])
        w1 = f.text_length(limpia(es), fontsize=size)
        if "\n" not in es and (m == "linea" or len(b["lines"]) == 1) and r.height < size * 1.9:
            # una sola línea: extender a la derecha si hay espacio libre; si no, reducir
            libre = 590
            for o in otros:
                if o != bb and o[0] >= bb[2] - 1 and not (o[3] < bb[1] or o[1] > bb[3]): libre = min(libre, o[0] - 2)
            corto = (bb[2] - bb[0]) <= 6 * size and m == "linea" or (bb[2] - bb[0]) <= 6 * size
            if corto and w1 > bb[2] - bb[0]:
                cx = (bb[0] + bb[2]) / 2; lib_l = 15; lib_r = 597
                for o in otros:
                    if o != bb and not (o[3] < bb[1] or o[1] > bb[3]):
                        if o[2] <= bb[0] + 1: lib_l = max(lib_l, o[2] + 1)
                        if o[0] >= bb[2] - 1: lib_r = min(lib_r, o[0] - 1)
                disp = 2 * min(cx - lib_l, lib_r - cx); disp = max(disp, bb[2] - bb[0])
                if w1 > disp: size = max(size * disp / w1, size * 0.55); w1 = f.text_length(limpia(es), fontsize=size)
                r = pymupdf.Rect(cx - w1 / 2 - 1, bb[1] - 1, cx + w1 / 2 + 1, bb[3] + size * 0.5)
                itb(page, r, es, fontname=fn, fontfile=(FB if b["bold"] else FR), fontsize=size, color=col, align=1)
                continue
            ancho = max(bb[2] - bb[0], min(w1 + 1, libre - bb[0]))
            if w1 > ancho: size = max(size * ancho / w1, size * 0.55)
            r = pymupdf.Rect(bb[0], bb[1] - 1, bb[0] + max(ancho, f.text_length(es, fontsize=size)) + 1, bb[3] + size * 0.5)
            rc = itb(page, r, es, fontname=fn, fontfile=(FB if b["bold"] else FR), fontsize=size, color=col, align=0)
        else:
            s = size; mw = max([f.text_length(w, fontsize=size) for w in limpia(es).split()] or [0]) + 1
            if mw > r.width: r = pymupdf.Rect(r.x0 - (mw - r.width) / 2, r.y0, r.x1 + (mw - r.width) / 2, r.y1)
            while True:
                rc = itb(page, r, es, fontname=fn, fontfile=(FB if b["bold"] else FR), fontsize=s, color=col, align=0)
                if rc >= 0 or s < size * 0.6: break
                s -= 0.25
            if rc < 0:
                # ampliar el recuadro hacia el espacio libre de abajo y de la derecha y probar de nuevo
                abajo = page.rect.y1 - 12; der = max(bb[2], min(bb[2] + (bb[2] - bb[0]) * 0.25, 590))
                for o in otros:
                    if o == bb: continue
                    if o[1] >= bb[3] - 1 and not (o[2] < bb[0] or o[0] > der): abajo = min(abajo, o[1] - 1)
                    if o[0] >= bb[2] - 1 and not (o[3] < bb[1] or o[1] > bb[3]): der = min(der, o[0] - 2)
                r2 = pymupdf.Rect(bb[0], bb[1], max(der, bb[2]), max(abajo, bb[3])); s = size
                while True:
                    rc = itb(page, r2, es, fontname=fn, fontfile=(FB if b["bold"] else FR), fontsize=s, color=col, align=0)
                    if rc >= 0 or s < size * 0.5: break
                    s -= 0.25
            if rc < 0: falt += 1
doc.subset_fonts(); doc.save(out, garbage=3, deflate=True)
print("guardado", out, "| bloques que no caben:", falt)
