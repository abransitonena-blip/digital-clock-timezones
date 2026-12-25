import re, json, os
ENG = re.compile(r"[A-Za-z]{3,}|\b(to|or|of|at|in|on|is|an|as|no|by)\b")
MATE = re.compile(r"cambria\W*(?:#20)?math|stix|^cm(?:mi|sy|ex|r)\d|mt ?extra|euclid|interleafmath", re.I)
def mate(spans):
    """¿Es una fórmula? Buena parte de sus letras están en letra matemática. Las fórmulas no se traducen ni se mueven."""
    n = lambda S: sum(len(re.sub(r"\s", "", s["text"])) for s in S); m = n([s for s in spans if MATE.search(re.sub(r"^[A-Z]{6}\+", "", s["font"]))]); return m >= 2 and m >= .4 * n(spans)
def units(b):
    """Devuelve lista de (clave, modo, bbox, indices_de_linea). modo: 'bloque' o 'lineas'."""
    L = b["lines"]
    if any(l.get("f") for l in L): return [(l["text"], "linea", l["bbox"], i) for i, l in enumerate(L) if not l.get("f")]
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
