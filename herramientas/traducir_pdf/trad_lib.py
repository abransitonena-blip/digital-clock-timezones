import re, json, os
ENG = re.compile(r"[A-Za-z]{3,}|\b(to|or|of|at|in|on|is|an|as|no|by)\b")
def units(b):
    """Devuelve lista de (clave, modo, bbox, indices_de_linea). modo: 'bloque' o 'lineas'."""
    L = b["lines"]
    if len(L) == 1 or max(l["bbox"][0] for l in L) - min(l["bbox"][0] for l in L) <= 6:
        return [(b["text"], "bloque", b["bbox"], None)]
    return [(l["text"], "linea", l["bbox"], i) for i, l in enumerate(L)]
def necesita(t):
    return bool(ENG.search(re.sub(r"https?://\S+|www\.\S+|\S+@\S+", "", t)))
