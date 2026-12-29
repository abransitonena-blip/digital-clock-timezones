import sys, json, os, unicodedata, pymupdf
sys.path.insert(0, os.path.dirname(__file__))
from trad_lib import *
from ejes import escribe, letra, tapado
src, docf, memf, out = sys.argv[1:5]
B = json.load(open(docf)); mem = json.load(open(memf))
FR = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"; FB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
import re as _re
import os as _os
BANDA = float(_os.environ.get('BANDA', '0.12'))  # súbela (p. ej. 0.45) si queda texto original bajo la traducción
def limpia(t):
    t = t.replace('∼', '~')
    t = _re.sub('[①-⑨]', lambda m: str(ord(m[0]) - 0x245f) + ')', t)
    t = _re.sub(r'[\ue000-\uf8ff]', '•', t.replace('\uf06d', 'µ').replace('\uf057', 'Ω'))
    return ''.join(c if c.isspace() or fr.has_glyph(ord(c)) else CAMBIO.get(c) or ''.join(x for x in unicodedata.normalize('NFKC', c) if fr.has_glyph(ord(x))) for c in t)   # sin cuadritos
CAMBIO = {'≅': '≈', '․': '.', '⎯': '—', '⟶': '→', '➔': '→', '⇒': '→', '✓': '√', '✔': '√', '⩽': '≤', '⩾': '≥', '≦': '≤', '≧': '≥', '㎜': 'mm', '●': '•', '○': '°', '、': ',', '。': '.', '“': '"', '”': '"'}

def itb(page, r, es, **kw):
    es = limpia(es)
    rc = page.insert_textbox(r, es, **kw)
    if rc < 0 and r.height < kw["fontsize"] * 1.9:
        r2 = pymupdf.Rect(r.x0, r.y0, r.x1, r.y0 + kw["fontsize"] * 1.5)
        rc = page.insert_textbox(r2, es, **kw)
    return rc

def contorno(page, b, bb, es, f, fn, size, col, otros):
    """Párrafo que rodea una figura o un recuadro: se escribe renglón por renglón, con el ancho que tenía cada uno."""
    L = sorted((l["bbox"] for l in b["lines"]), key=lambda q: q[1]); propios = [l["bbox"] for l in b["lines"]]
    lim = [q[2] if any(o not in propios and o[0] >= q[2] - 1 and o[0] < bb[2] - 4 and o[1] < q[3] and o[3] > q[1] for o in otros) else bb[2] for q in L]
    if not any(bb[2] - x > 3 * size for x in lim) or min(lim) == max(lim): return False
    s = size
    while s >= size * .6:
        P = es.split(); R = []
        for q, x in zip(L, lim):
            r = ""
            while P and f.text_length((r + " " + P[0]).strip(), fontsize=s) <= x - q[0] + 1: r = (r + " " + P.pop(0)).strip()
            R.append(r)
        if not P:
            for q, r in zip(L, R):
                if r: page.insert_text((q[0], q[3] - .22 * (q[3] - q[1])), r, fontname=fn, fontsize=s, color=col)
            return True
        s -= .25
    return False

fr = pymupdf.Font(fontfile=FR); fb = pymupdf.Font(fontfile=FB)
doc = pymupdf.open(src); falt = 0
for _p in doc:
    _mb = _p.mediabox; _cb = _p.cropbox
    if _p.rotation == 0 and (_cb.y0 < _mb.y0 - 0.1 or _cb.y1 > _mb.y1 + 0.1 or _cb.x0 < _mb.x0 - 0.1 or _cb.x1 > _mb.x1 + 0.1):
        _r = pymupdf.Rect(max(_cb.x0, _mb.x0), max(_cb.y0, _mb.y0), min(_cb.x1, _mb.x1), min(_cb.y1, _mb.y1))
        _p.set_cropbox(_r)
def rgb(c): return ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)
for pn, page in enumerate(doc):
    LR, LB = letra(page, "LR"), letra(page, "LB"); page.insert_font(fontname=LR, fontfile=FR); page.insert_font(fontname=LB, fontfile=FB)
    bl = [b for b in B if b["p"] == pn]; ops = []; oculto = tapado(page)
    for b in bl:
        for k, m, bb, i in units(b):
            if k in mem and mem[k] and mem[k] != k and not oculto(bb): ops.append((b, bb, mem[k], m))
    pm = page.get_pixmap(dpi=72, alpha=False)
    def fondo(bb):
        from collections import Counter
        if page.rotation: bb = pymupdf.Rect(bb) * page.rotation_matrix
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
            vert = lb[3] - lb[1] > 2.2 * b["size"] or any(x["bbox"] == lb and x.get("dir", [1, 0])[0] == 0 for x in b["lines"])
            if vert: g = max(BANDA, .3) * b["size"]; cx = (lb[0] + lb[2]) / 2; q = pymupdf.Rect(cx - g, lb[1] + 0.3, cx + g, lb[3] - 0.3)
            else: cy = (lb[1] + lb[3]) / 2; q = pymupdf.Rect(lb[0] + 0.5, cy - BANDA * b["size"], lb[2] - 0.5, cy + BANDA * b["size"])
            page.add_redact_annot(q, fill=ff)
    page.apply_redactions(images=0, graphics=0)
    _w = page.rect * page.derotation_matrix; _w.normalize(); DER = _w.x1 - 6; IZQ = _w.x0 + 6   # hasta dónde se puede escribir en esta página
    otros = [ln["bbox"] for x in bl for ln in x["lines"]]
    try:
        for im in page.get_image_info(): otros.append(list(im["bbox"]))
        for dw in page.get_drawings():
            r = dw["rect"]
            if (r.width <= 2.5 and r.height >= 6) : otros.append([r.x0, r.y0, r.x1, r.y1])
            elif "s" in dw["type"] and r.width > 20 and r.height >= 6 and dw["items"][0][0] == "re": otros += [[r.x0, r.y0, r.x0 + 1, r.y1], [r.x1 - 1, r.y0, r.x1, r.y1]]      # orillas de un recuadro
    except Exception: pass
    def dirde(b, bb):
        for x in b["lines"]:
            if x["bbox"] == bb: return x.get("dir", [1, 0])
        return b["lines"][0].get("dir", [1, 0]) if len(b["lines"]) == 1 else [1, 0]
    for b, bb, es, m in ops:
        dr = dirde(b, bb)
        if dr[0] == 0 and dr[1] != 0:
            escribe(page, limpia(es), bb, dr, b["size"], b["bold"], rgb(b["color"]), bool(page.rotation), LB if b["bold"] else LR)
            continue
        f = fb if b["bold"] else fr; fn = LB if b["bold"] else LR; size = b["size"]; r = pymupdf.Rect(bb)
        col = rgb(b["color"])
        w1 = f.text_length(limpia(es), fontsize=size)
        if "\n" not in es and (m == "linea" or len(b["lines"]) == 1) and r.height < size * 1.9:
            # una sola línea: extender a la derecha si hay espacio libre; si no, reducir
            libre = DER
            for o in otros:
                if o != bb and o[0] >= bb[2] - 1 and not (o[3] < bb[1] or o[1] > bb[3]): libre = min(libre, o[0] - 2)
            corto = (bb[2] - bb[0]) <= 6 * size and m == "linea" or (bb[2] - bb[0]) <= 6 * size
            if corto and w1 > bb[2] - bb[0]:
                cx = (bb[0] + bb[2]) / 2; lib_l = IZQ; lib_r = DER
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
            if m == "bloque" and "\n" not in es and len(b["lines"]) > 2 and contorno(page, b, bb, limpia(es), f, fn, size, col, otros): continue
            s = size; mw = max([f.text_length(w, fontsize=size) for w in limpia(es).split()] or [0]) + 1
            if mw > r.width: r = pymupdf.Rect(r.x0 - (mw - r.width) / 2, r.y0, r.x1 + (mw - r.width) / 2, r.y1)
            while True:
                rc = itb(page, r, es, fontname=fn, fontfile=(FB if b["bold"] else FR), fontsize=s, color=col, align=0)
                if rc >= 0 or s < size * 0.6: break
                s -= 0.25
            if rc < 0:
                # ampliar el recuadro hacia el espacio libre de abajo y de la derecha y probar de nuevo
                abajo = page.rect.y1 - 12; der = max(bb[2], min(bb[2] + (bb[2] - bb[0]) * 0.25, DER))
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
