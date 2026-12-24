#!/usr/bin/env python3
"""Un solo comando para trabajar en el proyecto sin volver a leer archivos enteros.

  taller.py mapa [TEXTO]            dónde está cada función (archivo:línea). Con TEXTO, solo las que coincidan
  taller.py ver NOMBRE [NOMBRE...]  el código de esas funciones y nada más
  taller.py prueba [NOMBRE...]      corre las pruebas, tres a la vez (sin nombres, todas)
  taller.py listo [--sin-pruebas]   revisa, prueba, arma y dice qué archivos subir a cada Artifact
  taller.py enviado CUAL VERSION    anota lo que se subió (CUAL: datasheet o cautin)
  taller.py cuaderno igual VIVO.json                 compara el cuaderno de la nube con la copia local
  taller.py cuaderno agrega NOTAS.json [--tras ID]   mete notas a la copia local, revisadas

Lo ya subido queda en herramientas/publicado.json. Salidas en herramientas/trabajo/ (no va al repositorio).
"""
import concurrent.futures as cf, hashlib, http.server, json, os, re, shutil, subprocess, sys, tarfile, threading, time, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
PRU, TRAB, PUB = os.path.join(AQUI, "pruebas"), os.path.join(AQUI, "trabajo"), os.path.join(AQUI, "publicado.json")
DS, CAU = os.path.join(RAIZ, "public", "datasheets"), os.path.join(RAIZ, "public", "cautin")
ENVIO, SAL, LIB, EQ = (os.path.join(TRAB, x) for x in ("envio", "pruebas", "lib", "db/eq.json"))
CODIGO = [os.path.join(DS, "index.html"), *(os.path.join(CAU, f) for f in ("cautin.js", "motor.js", "arduino.js", "pantalla.js", "index.html")), os.path.join(AQUI, "biblioteca.py"), os.path.join(AQUI, "taller.py")]
CAU_ARCH = ["index.html", "cautin.js", "motor.js", "arduino.js", "ejemplos.js", "pantalla.js"]
ARGS = {"lienzo": ["d"], "editor": ["t"], "hoja": ["b"]}
LIBS = {"jspdf.js": ("jspdf", "2.5.1", {"package/dist/jspdf.umd.min.js": "jp/jspdf.js"}), "pdf-lib.js": ("pdf-lib", "1.17.1", {"package/dist/pdf-lib.min.js": "pj/package/build/pdf-lib.min.js"}), "pdf.js": ("pdfjs-dist", "3.11.174", {"package/build/pdf.min.js": "pj/package/build/pdf.min.js", "package/build/pdf.worker.min.js": "pj/package/build/pdf.worker.min.js"})}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:20]
corto = lambda p: os.path.relpath(p, RAIZ)

# ---------- mapa ----------
DEF = re.compile(r"^(\s{0,6})(?:(?:const|let)\s+([\w$]+)\s*=|(?:async\s+)?function\*?\s+([\w$]+)|def\s+(\w+)|([A-Z_]+)\s*=)")
def defs():
    for p in CODIGO:
        L = open(p, encoding="utf8").read().split("\n"); hoy = None; q = []
        for i, l in enumerate(L):
            m = DEF.match(l)
            if m: q.append((i, len(m[1]), next(x for x in m.groups()[1:] if x)))
        for i, s, n in q:
            f = i + 1
            if not re.search(r"[;}]\s*(//.*)?$", L[i]) or p.endswith(".py"):
                while f < len(L) and (not L[f].strip() or len(L[f]) - len(L[f].lstrip()) > s or re.match(r"\s*[}\])]", L[f])): f += 1
            while f > i + 1 and not L[f - 1].strip(): f -= 1
            nota = L[i - 1].strip() if i and re.match(r"\s*(//|/\*|#)", L[i - 1]) else ""
            yield p, i, f, n, nota, L
def mapa(t=""):
    k = t.lower(); v = 0
    for p, i, f, n, nota, L in defs():
        if k and k not in n.lower() and k not in nota.lower(): continue
        if not k and p.endswith("datasheets/index.html") and f - i < 3 and not nota: continue
        v += 1; print(f"{corto(p)}:{i + 1}" + (f"-{f}" if f > i + 1 else ""), n, nota[:110])
    if not v: print("Nada coincide. Busca dentro del código con grep.")
def ver(nombres):
    for x in nombres:
        h = [d for d in defs() if d[3] == x]
        for p, i, f, n, nota, L in h: print(f"== {corto(p)}:{i + 1}"); print("\n".join(l[:6000] for l in L[i:min(f, i + 220)]))
        if not h: print("==", x, "no existe")

# ---------- pruebas ----------
class Callado(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Servidor(http.server.ThreadingHTTPServer): allow_reuse_address = True; daemon_threads = True
def sirve(d, puerto): s = Servidor(("127.0.0.1", puerto), lambda *a, **k: Callado(*a, directory=d, **k)); threading.Thread(target=s.serve_forever, daemon=True).start(); return s
def prepara():
    sys.path.insert(0, AQUI); import biblioteca as B
    shutil.rmtree(SAL, ignore_errors=True); os.makedirs(SAL + "/sitio")
    for n, (pq, v, F) in LIBS.items():
        if not all(os.path.exists(os.path.join(LIB, d)) for d in F.values()):
            print("bajando", pq, v); os.makedirs(LIB, exist_ok=True); t = os.path.join(LIB, pq + ".tgz"); urllib.request.urlretrieve(f"https://registry.npmjs.org/{pq}/-/{pq}-{v}.tgz", t)
            with tarfile.open(t) as z:
                for a, d in F.items(): d = os.path.join(LIB, d); os.makedirs(os.path.dirname(d), exist_ok=True); open(d, "wb").write(z.extractfile(a).read())
    for d in ("jp", "pj"): os.symlink(os.path.join(LIB, d), os.path.join(SAL, d))
    for f in ("nube-simulada.js", "equipo.json"): shutil.copy(os.path.join(PRU, f), SAL)
    shutil.copy(os.path.join(DS, "img", "l298.jpg"), SAL + "/foto.jpg")
    txt, html, usa, _, minis = B.paquete(); w = lambda n, t: open(os.path.join(SAL, "sitio", n), "w", encoding="utf8").write(t)  # la página como queda en el Artifact
    w("index.html", '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>' + html + "</body></html>"); w("catalog.json", txt); [w(n, t) for n, t in minis.items()]
    for p in usa: d = os.path.join(SAL, "sitio", p); os.makedirs(os.path.dirname(d), exist_ok=True); os.symlink(os.path.join(DS, p), d)
def prueba(cuales=()):
    js = {f[:-3]: ["node", os.path.join(PRU, f), SAL, *ARGS.get(f[:-3], [])] for f in sorted(os.listdir(PRU)) if f.endswith(".js") and f != "nube-simulada.js"}
    T = {"lenguaje": ["node", os.path.join(CAU, "prueba.mjs")], "arduino": ["node", os.path.join(PRU, "ino", "arduino.mjs"), SAL], **js, "programas": [*js["programas"], "cel"], "programas-pc": [*js["programas"], "pc"]}
    malos = [c for c in cuales if c not in T]
    if malos: sys.exit("No hay prueba: " + ", ".join(malos) + ". Existen: " + ", ".join(T))
    T = {k: v for k, v in T.items() if not cuales or k in cuales}; prepara(); S = [sirve(DS, 8123), sirve(SAL + "/sitio", 8124), sirve(CAU, 8131)]
    def una(k):
        t = time.time()
        try: r = subprocess.run([*T[k][:1], *(["-r", os.path.join(PRU, "sin-portada.cjs")] if k not in ("entrada", "marcas", "lenguaje", "arduino") else []), *T[k][1:]], cwd=RAIZ if k == "visor" else DS, capture_output=True, text=True, timeout=150); o, c = r.stdout + r.stderr, r.returncode
        except subprocess.TimeoutExpired as e: o, c = "tardó demasiado\n" + ((e.stdout or b"").decode() if isinstance(e.stdout, bytes) else e.stdout or ""), 1
        open(os.path.join(SAL, k + ".txt"), "w").write(o); return k, c, time.time() - t, o
    mal = 0
    with cf.ThreadPoolExecutor(3) as ex:
        for q in cf.as_completed([ex.submit(una, k) for k in T]):
            k, c, t, o = q.result(); print("ok " if not c else "MAL", k, f"{t:.0f}s", flush=True)
            if c: mal += 1; print("   " + "\n   ".join(([l for l in o.split("\n") if re.search("MAL|Error|DISTINTO|NO COMPILA|tardó", l)] or o.split("\n")[-6:])[:6]))
    for s in S: s.shutdown()
    print(f"{len(T) - mal} de {len(T)} pruebas bien"); return mal

# ---------- armar y enviar ----------
def actual():
    d = os.path.join(ENVIO, "datasheet"); q = {f: os.path.join(d, f) for f in os.listdir(d) if os.path.isfile(os.path.join(d, f))}
    return {"datasheet": {f: sha(p) for f, p in q.items() if f != "cautin.js"}, "cautin": {f: sha(os.path.join(CAU, f)) for f in CAU_ARCH}}
def lotes(F, base, tope=50e6, n=200):
    """Parte lo que se sube en lotes que caben en una llamada. La página y el catálogo van en el último, cuando todo lo demás ya está."""
    ult = [f for f in F if f in ("index.html", "catalog.json", "catalog.js")]; L = [[]]; p = 0
    for f in [f for f in F if f not in ult] + ult:
        t = os.path.getsize(os.path.join(base, f))
        if L[-1] and (p + t > tope or len(L[-1]) >= n): L.append([]); p = 0
        L[-1].append(f); p += t
    return L
def almacen(B):
    """Si cambió un PDF que ya vive en el almacén, prepara las copias nuevas: sin eso la página lo cargaría como archivo propio."""
    d = os.path.join(TRAB, "nube"); shutil.rmtree(d, ignore_errors=True); r = subprocess.run([*B, "nube", d, "--cambiados"], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout + r.stderr)
    if "SUBIDA" in r.stdout: sys.exit(f"Cambiaron PDF del almacén. Sube cada grupo de {corto(d)} con upload_asset, y corre: biblioteca.py nubado {corto(d)} LISTA (LISTA: la transcripción .jsonl de la sesión, o la respuesta guardada en un archivo). Después repite listo.\n{r.stdout}")
def listo(con=True):
    B = [sys.executable, os.path.join(AQUI, "biblioteca.py")]
    if subprocess.run([sys.executable, os.path.join(AQUI, "traducir_pdf", "calidad.py"), "--nuevas"]).returncode: sys.exit("No está listo: hay traducciones con errores. Corrígelas (calidad.py --ver ID) o, si las viste a ojo y están bien, calidad.py --nuevas --acepta")
    almacen(B)
    if subprocess.run([*B, "revisar"]).returncode or con and prueba(): sys.exit("No está listo: arregla lo de arriba.")
    shutil.rmtree(ENVIO, ignore_errors=True); os.makedirs(ENVIO); d = os.path.join(ENVIO, "datasheet"); r = subprocess.run([*B, "armar", d], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout + r.stderr)
    print(r.stdout.split("\n\nENVÍO")[0]); m = json.load(open(d + ".files.json")); P = json.load(open(PUB)); A = actual()
    m["index.html"] = "index.html"; va = {"datasheet": [k for k, v in m.items() if v and A["datasheet"].get(k) != P["datasheet"]["archivos"].get(k, "")], "cautin": [k for k, s in A["cautin"].items() if P["cautin"]["archivos"].get(k) != s]}
    for k, base in (("datasheet", d), ("cautin", CAU)):
        q = [x for x, v in m.items() if v is None] if k == "datasheet" else [x for x in P[k]["archivos"] if x not in A[k]]
        print(f"\n== {k}: slug {P[k]['slug']}, última versión {P[k]['version']}" + ("" if va[k] or q else " — sin cambios"))
        L = lotes(va[k], base)
        for n, l in enumerate(L):
            if len(L) > 1: print(f"-- lote {n + 1} de {len(L)}" + (": base_version es la versión que devolvió el anterior" if n else ""))
            print(json.dumps({"files": [{"as": f, "path": os.path.join(base, f)} for f in l], **({"remove": q} if q and n == len(L) - 1 else {})}))
def enviado(cual, version):
    P = json.load(open(PUB)); P[cual].update(version=version, archivos=actual()[cual]); json.dump(P, open(PUB, "w"), indent=1); open(PUB, "a").write("\n")
    if cual == "datasheet": subprocess.run([sys.executable, os.path.join(AQUI, "biblioteca.py"), "armado", "x"], check=True)
    print(cual, "anotado en", version)

# ---------- cuaderno ----------
CLASES = {"", "h", "n", "l", "a", "c", "m", "f", "g", "d", "p"}
def cuaderno(a):
    L = json.load(open(EQ)); N = L["notas"]
    if a[0] == "igual":
        V = json.load(open(a[1])); V = next((V[k] for k in ("data", "fields", "document") if isinstance(V.get(k), dict)), V); W = V["notas"]; ids = lambda q: {n["id"]: n for n in q}; x, y = ids(N), ids(W)
        d = [k for k in x if k in y and x[k] != y[k]]; print("nuevas en la nube:", [k for k in y if k not in x], "\nfaltan en la nube:", [k for k in x if k not in y], "\ndistintas:", d, "\nmismo orden:", [n["id"] for n in N] == [n["id"] for n in W])
        print("IGUAL" if N == W else "DISTINTO: parte de lo que hay en la nube, no de la copia"); return 0 if N == W else 1
    nuevas = json.load(open(a[1])); usados = {n["id"] for n in N}; k = 23000 + max([int(m[1]) - 23000 for n in N if (m := re.fullmatch(r"bj(23\d{3})", n["id"]))] or [0])
    for n in nuevas:
        if n.get("k", "") not in CLASES or not n.get("sec") or n["sec"] not in {z["sec"] for z in N}: sys.exit(f"nota mala: {n}")
        if "id" not in n: k += 1; n["id"] = f"bj{k}"
        if n["id"] in usados: sys.exit("id repetido " + n["id"])
        usados.add(n["id"]); n.setdefault("s", ""); n.setdefault("k", ""); n.setdefault("x", ""); n.setdefault("t", time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime()))
    i = next(i for i, n in enumerate(N) if n["id"] == a[a.index("--tras") + 1]) + 1 if "--tras" in a else len(N)
    N[i:i] = nuevas; L["act"] = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime()); json.dump(L, open(EQ, "w"), ensure_ascii=False); print(len(nuevas), "notas agregadas:", [n["id"] for n in nuevas], "total", len(N)); return 0

if __name__ == "__main__":
    a = sys.argv[1:]; c = a[0] if a else ""
    if c == "mapa": mapa(" ".join(a[1:]))
    elif c == "ver" and a[1:]: ver(a[1:])
    elif c == "prueba": sys.exit(1 if prueba(a[1:]) else 0)
    elif c == "listo": listo("--sin-pruebas" not in a)
    elif c == "enviado" and len(a) == 3 and a[1] in ("datasheet", "cautin"): enviado(a[1], a[2])
    elif c == "cuaderno" and len(a) > 2 and a[1] in ("igual", "agrega"): sys.exit(cuaderno(a[1:]))
    else: print(__doc__)
