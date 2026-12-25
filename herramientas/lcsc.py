#!/usr/bin/env python3
"""Busca piezas en LCSC (proveedor chino) y guarda ficha + PDF.
uso:  lcsc.py buscar salida.json PIEZA [PIEZA...]
      lcsc.py bajar  salida.json carpeta        (descarga el PDF elegido de cada pieza)
"""
import json, sys, time, re, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
UA = {"User-Agent": "Mozilla/5.0", "content-type": "application/json"}
API = "https://wmsc.lcsc.com/ftps/wm/product/query/list"
norm = lambda s: re.sub(r"[^A-Z0-9]", "", s.upper())

def pide(url, datos=None):
    for i in range(3):
        try:
            r = urllib.request.Request(url, data=datos and json.dumps(datos).encode(), headers=UA)
            return urllib.request.urlopen(r, timeout=30).read()
        except Exception as e:
            err = e; time.sleep(1.5 * (i + 1))
    raise err

def buscar(q):
    try: d = json.loads(pide(API, {"keyword": q, "currentPage": 1, "pageSize": 25}))["result"] or {}
    except Exception as e: return q, {"error": str(e)}
    out = []
    for p in d.get("dataList") or []:
        m = p.get("productModel") or ""
        # coincidencia real: el modelo empieza por lo pedido
        nota = (norm(m) == norm(q)) * 4 + norm(m).startswith(norm(q)) * 3 + (norm(q) in norm(m))
        if not nota or not p.get("pdfUrl"): continue
        out.append({"nota": nota, "stock": p.get("stockNumber") or 0, "codigo": p["productCode"], "modelo": m,
            "marca": p.get("brandNameEn"), "paquete": p.get("encapStandard"), "cat": p.get("catalogName"),
            "desc": p.get("productIntroEn") or p.get("productDescEn"), "pdf": p["pdfUrl"],
            "fotos": p.get("productImages") or [],
            "param": {x["paramNameEn"]: x["paramValueEn"] for x in p.get("paramVOList") or [] if x.get("paramValueEn") not in (None, "", "-")}})
    out.sort(key=lambda x: (-x["nota"], -x["stock"]))
    return q, out[:5]

def bajar(a):
    q, l, dirr = a
    for c in l if isinstance(l, list) else []:
        try: b = pide(c["pdf"])
        except Exception: continue
        if b[:4] == b"%PDF":
            os.makedirs(f"{dirr}/{norm(q).lower()}", exist_ok=True)
            open(f"{dirr}/{norm(q).lower()}/o.pdf", "wb").write(b)
            return q, c["codigo"], c["modelo"], c["marca"], len(b)
    return q, None

if __name__ == "__main__":
    if sys.argv[1] == "buscar":
        with ThreadPoolExecutor(3) as ex: r = dict(ex.map(buscar, sys.argv[3:]))
        json.dump(r, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
        for q, l in r.items():
            print(q, "|", "-" if not l or "error" in l else " ; ".join(f'{c["modelo"]} {c["marca"][:18]} {c["paquete"]}' for c in l[:2]))
    else:
        d = json.load(open(sys.argv[2]))
        with ThreadPoolExecutor(4) as ex:
            for x in ex.map(bajar, [(q, l, sys.argv[3]) for q, l in d.items()]): print(*x)
