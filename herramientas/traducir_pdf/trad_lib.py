import re, json, os
ENG = re.compile(r"[A-Za-z]{3,}|\b(to|or|of|at|in|on|is|an|as|no|by)\b")
def units(b):
    """Devuelve lista de (clave, modo, bbox, indices_de_linea). modo: 'bloque' o 'lineas'."""
    L = b["lines"]
    if len(L) > 1 and all(l.get("dir", [1, 0])[0] == 0 for l in L):  # rótulos verticales: cada uno por su lado
        return [(l["text"], "linea", l["bbox"], i) for i, l in enumerate(L)]
    if len(L) == 1 or max(l["bbox"][0] for l in L) - min(l["bbox"][0] for l in L) <= 6:
        return [(b["text"], "bloque", b["bbox"], None)]
    return [(l["text"], "linea", l["bbox"], i) for i, l in enumerate(L)]
UNITS = {"Vdc","Adc","mAdc","nAdc","Vpk","mhos","mAmps","Volts","Amps"}
SHORT = {"to","or","of","at","in","on","is","an","as","no","by","and","for","per","max","min","typ"}
CJK = re.compile("[\u4e00-\u9fff]")
def necesita(t):
    if CJK.search(t): return True
    t = re.sub(r"https?://\S+|www\.\S+|\S+@\S+", "", t)
    for w in re.findall(r"[A-Za-z]+", t):
        if w in UNITS: continue
        if w.lower() in SHORT and len(w) >= 2 and not w.isupper(): return True
        if len(w) >= 3 and any(c.islower() for c in w): return True
        if w.isupper() and len(w) >= 5: return True
    return False
