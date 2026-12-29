#!/usr/bin/env python3
"""Revisa las hojas traducidas comparándolas página por página con su original.
uso: calidad.py [--ver] [--arregla] [ID...]      sin ID, todas. --ver escribe el detalle
--arregla rehace las páginas con fallas desde el original y traduce lo que quedó en inglés si ya se sabe cómo se dice;
cada página se cambia solo si queda mejor y no pierde ningún valor.
Busca: fórmulas rotas, valores que faltan, rótulos verticales borrados, cuadritos, unidades µ/Ω perdidas, texto encimado, texto fuera de la hoja, letra muy chica e inglés que quedó."""
import hashlib, json, os, re, subprocess, sys, tempfile, unicodedata
from concurrent.futures import ProcessPoolExecutor
import pymupdf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ejes import DS, FR, perdidos, tapado
from trad_lib import mate, necesita, units
import reglas
pymupdf.TOOLS.mupdf_display_errors(False)
PESO = {"formula": 6, "valor": 8, "chico": 1, "eje": 5, "cuadro": 5, "unidad": 8, "encima": 3, "fuera": 5, "ingles": 1}
ING = re.compile(r"\b(the|and|with|for|from|this|that|which|when|are|is|be|of|to|by|should|must|can|not|voltage|current|temperature|output|input|supply|maximum|minimum|typical|description|features|applications|package|storage|operating|junction|power|ground|low|high|rise|fall|time|delay|test|conditions?|range|value|notes?|side|view)\b", re.I)
AMB = re.compile(r"\b(de|la|el|los|las|que|con|por|para|en|del|una?|se|no|normal|total|material|control)\b", re.I)
_f = pymupdf.Font(fontfile=FR)
UNI = {"~": re.compile("[∼～〜~](?=\\s?[\\d.])"), "µ": re.compile("[µμ\uf06d]\\s?(?=[AVsFHWmg]\\b)"), "Ω": re.compile("[ΩΩ\uf057]")}

Q = lambda t: re.sub(r"\s", "", t)
def renglones(pg):
    for b in pg.get_text("dict", flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)["blocks"]:
        for l in b.get("lines", []):
            S = [s for s in l["spans"] if s["text"].strip()]
            if not S: continue
            t = "".join(s["text"] for s in l["spans"]); q = pymupdf.Rect(l["bbox"]); w = q.width / len(t) if abs(l["dir"][0]) > .9 else 0
            q.x0 += w * (len(t) - len(t.lstrip())) * .6; q.x1 -= w * (len(t) - len(t.rstrip())) * .6     # sin los espacios de las orillas
            yield {"t": t.strip(), "b": q, "h": abs(l["dir"][0]) > .9, "v": abs(l["dir"][0]) < .1, "s": max(s["size"] for s in S), "n": any("Liberation" in s["font"] for s in S), "f": mate(S)}
def tinta(r):
    """Franja donde de verdad hay letra: las cajas de fuente son más altas que el texto."""
    q, b = r["s"] * .28, r["b"]; c = (b.tl + b.br) / 2
    return pymupdf.Rect(b.x0 + .5, c.y - q, b.x1 - .5, c.y + q) if r["h"] else pymupdf.Rect(c.x - q, b.y0 + .5, c.x + q, b.y1 - .5)
def choques(R):
    """Pares de renglones encimados."""
    R = [r for r in R if (r["h"] or r["v"]) and len(r["t"]) > 1 and re.search(r"\w", r["t"]) and not re.search(r"(?:\. ?){6}", r["t"])]; T = sorted(((tinta(r), r) for r in R), key=lambda q: q[0].y0); r = []
    for i, (a, x) in enumerate(T):
        for b, y in T[i + 1:]:
            if b.y0 > a.y1: break
            c = a & b
            if not c.is_empty and c.width > 2 and c.height > 1 and c.get_area() > .12 * min(a.get_area(), b.get_area()): r.append((x, y, c))
    return r
def huecos(A, Z, tapa):
    """Renglones del original con cifras que ya no están y cuyo lugar quedó vacío."""
    T = Q(" ".join(z["t"] for z in Z)).replace("−", "-"); r = []; cif = lambda t: re.findall(r"\d+", t)
    for x in A:
        l = x["t"]
        if x["f"] or not x["h"] or not re.search(r"\d", l) or x["s"] < 4 or re.search("[\u3000-\u9fff\uff00-\uffef]|[A-Za-z]{4}", l) or re.search("[\0-\x1f]", l) or not re.search(r"[=<>≤≥±≈≅×°µμΩ%\uf0a3\uf0b0\uf044]|\d\s?[munpkM]?[VAWFHs]\b", l): continue
        if Q(l.translate({0xf0a3: "≤", 0xf0b3: "≥", 0xf0b0: "°", 0xf044: "Δ", 0xf0b1: "±"} | {c: None for c in range(0xf080, 0xf090)})).replace("−", "-") in T: continue
        t = tinta(x); ot = [z for z in Z if z["b"].intersects(x["b"] + (-40, -26, 40, 26))]; n = [c for z in ot for c in cif(z["t"])]
        if any(not (tinta(z) & t).is_empty and (tinta(z) & t).get_area() > .06 * t.get_area() for z in ot) or all(c in n for c in cif(l)) or tapa(x["b"]): continue
        r.append(x)
    return r
def pagina(a, z):
    """Lista de (clase, detalle) de una página traducida frente a su original."""
    A, Z = list(renglones(a)), list(renglones(z)); r = []
    for x in Z:
        if x["n"] and (m := re.search("[\0\ufffd\u25a1\ue000-\uf8ff]", x["t"]) or next((c for c in x["t"] if ord(c) > 126 and not c.isspace() and unicodedata.category(c) != "Cf" and not _f.has_glyph(ord(c))), None)): r.append(("cuadro", x["t"][:70]))
    for q in z.get_texttrace():        # letra que no tiene dibujo: se ve un cuadrito
        if "Liberation" in q["font"] and (m := "".join(chr(c[0]) for c in q["chars"] if c[1] == 0 and not chr(c[0]).isspace())): r.append(("cuadro", m[:70]))
    r += [("formula", x["t"][:70]) for x in A if x["f"] and not any(abs(y["b"].x0 - x["b"].x0) < 2 and abs(y["b"].y0 - x["b"].y0) < 2 and Q(y["t"]) == Q(x["t"]) for y in Z)]
    ta, tz = " ".join(x["t"] for x in A), " ".join(x["t"] for x in Z)
    for u, e in UNI.items():
        d = len(e.findall(ta)) - len(e.findall(tz)) - (len(re.findall(r"\d\S* a [-–−+]?\d", tz)) if u == "~" else 0)
        if d > 0: r += [("unidad", f"{u} ×{d}")]
    vis = tapado(a); r += [("valor", x["t"][:70]) for x in huecos(A, Z, vis)]; antes = [c for *_, c in choques(A)]
    for x, y, c in choques(Z):
        if (x["n"] or y["n"]) and not any(c.intersects(o) for o in antes) and not vis(x["b"]) and not vis(y["b"]): r.append(("encima", x["t"][:45] + " ⟂ " + y["t"][:45]))
    W = z.rect * z.derotation_matrix; W.normalize(); of = {x["t"] for x in A}
    for x in Z:
        t = tinta(x)
        if reglas.ENCAPS.fullmatch(x["t"]): continue
        if x["n"] and (t.x1 > W.x1 + 1 or t.x0 < W.x0 - 1 or t.y1 > W.y1 + 1 or t.y0 < W.y0 - 1): r.append(("fuera", x["t"][:70]))
        if x["n"] and x["s"] < 3.9 and x["t"] not in of and any(o["s"] > x["s"] * 1.3 and o["b"].intersects(x["b"]) for o in A): r.append(("chico", x["t"][:70]))
        if not x["n"] and not x["f"] and x["t"] in of and len(ING.findall(re.sub(r"\bI[Ss]\b", "", x["t"]))) - len(AMB.findall(x["t"])) >= (2 if len(x["t"].split()) > 5 else 1) and not re.search(r"https?:|www\.|©|Copyright|Inc\b|Ltd", x["t"]) and not vis(x["b"]): r.append(("ingles", x["t"][:90]))
    return r
def mira(i):
    A = pymupdf.open(os.path.join(DS, "pdf", i + ".pdf")); Z = pymupdf.open(os.path.join(DS, "pdf_es", i + ".pdf")); r = {}
    for p, t, *_ in perdidos(A, Z): r.setdefault(p, []).append(("eje", t[:70]))
    for p in range(min(len(A), len(Z))):
        q = pagina(A[p], Z[p])
        if q: r.setdefault(p, []).extend(q)
    return i, len(Z), r
nota = lambda q: sum(PESO[k] for k, _ in q)
def todas(ids, n=4):
    ids = sorted(ids, key=lambda i: -os.path.getsize(os.path.join(DS, "pdf_es", i + ".pdf")))
    with ProcessPoolExecutor(n) as x: return {i: (n, r) for i, n, r in x.map(mira, ids)}


# ---------- arreglar ----------
AQUI = os.path.dirname(os.path.abspath(__file__)); TRAB = os.path.join(AQUI, "..", "trabajo")
def corre(prog, *a):
    r = subprocess.run([sys.executable, "-W", "ignore", os.path.join(AQUI, prog), *a], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(prog + ": " + r.stderr[-400:])
N_ = lambda t: re.sub(r"[^\w.¡]", "", t)     # sin signos: un ≅ que pasa a ≈ no es un valor perdido
def medida(a, z, M):
    """(nota, valores perdidos, renglones que siguen en inglés): menos es mejor."""
    A = pymupdf.open(); A.insert_pdf(a.parent, from_page=a.number, to_page=a.number); Z = pymupdf.open(); Z.insert_pdf(z.parent, from_page=z.number, to_page=z.number)
    ej = sum(1 for _ in perdidos(A, Z)); tz = N_(z.get_text()); L = [l.strip() for l in a.get_text().split("\n")]; es = {x["t"] for x in renglones(z) if not x["n"]}
    val = sum(1 for l in L if re.search(r"\d", l) and not re.search("[\u3000-\u9fff\uff00-\uffef]|[A-Za-z]{4}", l) and N_(l) not in tz and not (M.get(l) and N_(M[l]) in tz) and N_(reglas.fija(l) or "\0¡") not in tz)
    return nota(pagina(a, z)) + 5 * ej, val, sum(1 for x in renglones(a) if x["t"] in es and not x["f"] and necesita(x["t"]) and not reglas.ENCAPS.fullmatch(x["t"]))
def mejor(n, v): return n[1] <= v[1] and n[0] <= v[0] and n[2] <= v[2] + (v[0] - n[0]) // 8 and n != v
def sello(z, n):
    """La marca de agua de la página vieja pasa a la nueva."""
    for im in z.get_images(full=True):
        if any(q[2:4] == im[2:4] for q in n.get_images(full=True)): continue
        for r in z.get_image_rects(im[0]):
            if min(abs(r.width - z.rect.width * .6), abs(r.width - min(z.rect.width, z.rect.height) * .6)) < 3:
                px = pymupdf.Pixmap(z.parent, im[0]); px = pymupdf.Pixmap(px, pymupdf.Pixmap(z.parent, im[1])) if im[1] else px; n.insert_image(r, pixmap=px); return
def cosecha(U, z):
    """Saca de la página ya traducida qué texto español corresponde a cada texto original, por su lugar."""
    r = {}
    for x in renglones(z):
        if not x["n"] or not (x["h"] or x["v"]): continue
        t = tinta(x); c = [(((pymupdf.Rect(bb) + (-2, 0, 2, 0)) & t).get_area(), n) for n, (k, bb, v) in enumerate(U) if v == x["v"] and pymupdf.Rect(bb).intersects(t)]
        if c and max(c)[0] > 0: r.setdefault(max(c)[1], []).append(x)
    m = {}
    for n, L in r.items():
        k = U[n][0]; L.sort(key=lambda x: (round(x["b"].y0), x["b"].x0)); es = reglas.liso(" ".join(x["t"] for x in L)).replace("\0", "\ufffd")
        if "\ufffd" in es:           # signo que ya estaba perdido: se toma del original si no hay duda de cuál es
            raro = [c for c in k if c in "∼～〜" or ord(c) > 126 and not c.isspace() and not _f.has_glyph(ord(c))]
            if len(raro) != es.count("\ufffd"): continue
            for c in raro: es = es.replace("\ufffd", "~" if c in "∼～〜" else c, 1)
        es = reglas.unidades(k, es)
        if es and es != k and sorted(re.findall(r"\d+", es)) == sorted(re.findall(r"\d+", k)): m[k] = None if m.get(k, es) != es else es
    return {k: v for k, v in m.items() if v}
def aplica(D, pags, M, P, d, suelto, viejo=None, no=()):
    """Pasa el traductor a esas páginas de D. suelto: cada renglón por separado (para lo que quedó en inglés)."""
    e = os.path.join(d, "e.pdf"); T = pymupdf.open()
    for p in pags: T.insert_pdf(D, from_page=p, to_page=p)
    T.save(e); corre("ext_bloques.py", e, os.path.join(d, "b.json")); B = json.load(open(os.path.join(d, "b.json"))); m = {}
    if suelto: B = [{**b, "bbox": l["bbox"], "text": l["text"], "lines": [l]} for b in B for l in b["lines"]]
    H = {}
    for n, p in enumerate(pags if viejo else []): H.update(cosecha([(k, bb, bb[3] - bb[1] > 2.2 * b["size"] and any(l["bbox"] == bb and l["dir"][0] == 0 for l in b["lines"])) for b in B if b["p"] == n for k, _, bb, _ in units(b)], viejo[p]))
    for b in B:
        for k, *_ in units(b):
            v = reglas.sabida(k, M, P if necesita(k) else None); v = H.get(k, v) if v in (None, k) else v
            if v and v not in no: m[k] = reglas.unidades(k, v) or v
    json.dump(B, open(os.path.join(d, "b.json"), "w")); json.dump(m, open(os.path.join(d, "m.json"), "w")); s = os.path.join(d, "s.pdf")
    corre("trad_apply.py", e, os.path.join(d, "b.json"), os.path.join(d, "m.json"), s); return pymupdf.open(stream=open(s, "rb").read(), filetype="pdf")
def cambia(Z, nuevas):
    toc = Z.get_toc(False)
    for p, (N, k) in nuevas.items(): sello(Z[p], N[k]); Z.delete_page(p); Z.insert_pdf(N, from_page=k, to_page=k, start_at=p if p < len(Z) else -1)
    if toc: Z.set_toc(toc)
_M = None
def general():
    """La memoria sin los trozos de frase, y las parecidas."""
    global _M
    if _M is None:
        sys.path.insert(0, os.path.dirname(AQUI)); import biblioteca; m = biblioteca.memoria(); _M = m, reglas.Parecidas(m)
    return _M
def arregla(i):
    M, P = general(); a, z = (os.path.join(DS, c, i + ".pdf") for c in ("pdf", "pdf_es")); own = os.path.join(TRAB, i, "mem.json"); M = {**(json.load(open(own)) if os.path.exists(own) else {}), **M}
    antes = mira(i)[2]; A = pymupdf.open(a); Z = pymupdf.open(stream=open(z, "rb").read(), filetype="pdf"); n = len(Z); hechas = [0, 0, 0]
    with tempfile.TemporaryDirectory() as d:
        for paso, D, pags in ((0, A, [p for p, q in antes.items() if any(k != "ingles" for k, _ in q)]), (1, Z, None)):
            if pags is None: pags = [p for p in range(n) if any(not x["n"] and reglas.sabida(x["t"], M) not in (None, x["t"]) for x in renglones(Z[p]))]
            if not pags: continue
            N = aplica(D, pags, M, P, d, bool(paso), None if paso else Z); nuevas = {}
            if paso:            # lo que solo cabría con letra ilegible se queda como estaba
                no = {t for k, p in enumerate(pags) for c, t in pagina(A[p], N[k]) if c == "chico"} - {t for p in pags for c, t in pagina(A[p], Z[p]) if c == "chico"}
                if no: N = aplica(D, pags, M, P, d, True, None, no)
            for k, p in enumerate(pags):
                m, v = medida(A[p], N[k], M), medida(A[p], Z[p], M)
                if mejor(m, v): nuevas[p] = (N, k)
                elif os.environ.get("DICE"): print("rechazada", i, p + 1, "paso", paso, m, v, [q for q in pagina(A[p], N[k]) if q not in pagina(A[p], Z[p])][:3], flush=True)
            cambia(Z, nuevas); hechas[paso] = len(nuevas)
        for p in range(n):          # valores cuyo lugar quedó vacío: se ponen como vienen en el original
            zz = list(renglones(Z[p])); o = list(renglones(A[p])); esta = lambda x: any(abs(y["b"].x0 - x["b"].x0) < 2 and abs(y["b"].y0 - x["b"].y0) < 2 and Q(y["t"]) == Q(x["t"]) for y in zz)
            H = [x for x in o if x["f"] and not esta(x)] + huecos(o, zz, tapado(A[p]))
            H = [x for x in H if not any((t := tinta(y) & tinta(x)).is_empty is False and t.get_area() > .2 * tinta(x).get_area() for y in zz if y["n"])]
            if not H or A[p].rotation: continue
            hechas[2] += len(H)
            for x in H:             # se recorta del original, no se vuelve a escribir
                r = (tinta(x) + (-1, -1 - .15 * x["s"], 1, 1 + .3 * x["s"])) & A[p].rect; Z[p].show_pdf_page(r, A, p, clip=r)
        if hechas[2]: Z.subset_fonts()
        if any(hechas):
            assert len(Z) == n; Z.save(z + ".t", garbage=4, deflate=True); os.replace(z + ".t", z)
    return i, hechas
def arregla_todas(ids, n=4):
    ids = sorted(ids, key=lambda i: -os.path.getsize(os.path.join(DS, "pdf_es", i + ".pdf"))); general()
    with ProcessPoolExecutor(n) as x: return {i: h for i, h in x.map(arregla, ids)}

REG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "calidad.json"); GRAVES = ("formula", "valor", "unidad", "cuadro", "eje", "fuera")
def nuevas(acepta=False):
    """Revisa y corrige solo las hojas que cambiaron desde la última vez. Falla si una quedó con más errores graves que antes."""
    G = json.load(open(REG)) if os.path.exists(REG) else {}; dir_ = os.path.join(DS, "pdf_es"); hu = lambda i: hashlib.sha256(open(f"{dir_}/{i}.pdf", "rb").read()).hexdigest()[:16]
    H = {f[:-4]: hu(f[:-4]) for f in sorted(os.listdir(dir_)) if f.endswith(".pdf")}; van = [i for i in H if G.get(i, [""])[0] != H[i]]; mal = 0
    if van and not acepta: arregla_todas(van)
    for i, (_, r) in (todas(van) if van else {}).items():
        r = [(p + 1, c, t) for p, q in sorted(r.items()) for c, t in q]
        g = sum(1 for _, c, _ in r if c in GRAVES); viejo = G.get(i, ["", 0, 0])[1]
        if g > viejo and not acepta:
            mal = 1; print(f"{i}: {g} errores graves (antes {viejo}):"); [print(f"   p{p} {c}: {t}") for p, c, t in r if c in GRAVES]
        else: G[i] = [hu(i), g, len(r) - g]
    G = {i: v for i, v in sorted(G.items()) if i in H}
    with open(REG, "w") as f: f.write("{\n" + ",\n".join(f"{json.dumps(i)}: {json.dumps(v)}" for i, v in G.items()) + "\n}\n")
    print(f"traducciones: {len(van)} revisadas, {len(H) - len(van)} sin cambios; {sum(v[1] for v in G.values())} errores graves y {sum(v[2] for v in G.values())} detalles menores en toda la biblioteca")
    return mal
if __name__ == "__main__":
    if "--nuevas" in sys.argv: sys.exit(nuevas("--acepta" in sys.argv))
    ids = [x for x in sys.argv[1:] if not x.startswith("--")] or [f[:-4] for f in os.listdir(os.path.join(DS, "pdf_es"))]
    if "--arregla" in sys.argv:
        for i, h in arregla_todas(ids).items():
            if any(h): print(f"{i}: {h[0]} páginas rehechas, {h[1]} con frases pasadas al español, {h[2]} valores repuestos")
    T = todas(ids); suma = {}
    for i, (n, r) in sorted(T.items(), key=lambda q: -sum(map(nota, q[1][1].values()))):
        c = {}
        for q in r.values():
            for k, _ in q: c[k] = c.get(k, 0) + 1; suma[k] = suma.get(k, 0) + 1
        if c: print(i, f"({n} págs.)", " ".join(f"{k}:{v}" for k, v in c.items()))
        if "--ver" in sys.argv:
            for p, q in sorted(r.items()):
                for k, t in q: print(f"   p{p + 1} {k}: {t}")
    print("total", suma, "| hojas limpias:", sum(not r for _, r in T.values()), "de", len(T))
