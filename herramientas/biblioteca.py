#!/usr/bin/env python3
"""HAZ AP: todo el recorrido de una pieza en un solo comando.

  biblioteca.py estado                       qué falta: traducciones, fotos, dibujos
  biblioteca.py agregar PIEZA [PIEZA...]     busca en LCSC, baja PDF y foto, deja un borrador
  biblioteca.py integrar ID [ID...]          pasa el borrador revisado al catálogo
  biblioteca.py pendientes ID [ID...]        lista los textos que faltan por traducir
  biblioteca.py traducir ID [ID...]          aplica la traducción, comprueba los valores e integra
  biblioteca.py revisar                      comprueba el catálogo completo (lo usa GitHub Actions)
  biblioteca.py armar CARPETA                prepara lo que cambió para actualizar el Artifact
  biblioteca.py armado CARPETA               anota que esa carpeta ya se envió
  biblioteca.py nube CARPETA                 prepara los PDF que aún no están en el almacén (assets, 1 GB)
  biblioteca.py nubado CARPETA LISTA.json    anota los que ya se subieron, con la respuesta de list_assets

Archivos de trabajo: herramientas/trabajo/ (no se suben al repositorio).
Requiere: pip install pymupdf pillow numpy   (revisar y estado no necesitan nada).
"""
import base64, hashlib, json, os, re, shutil, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DS = os.path.join(os.path.dirname(AQUI), "public", "datasheets")
TRAD = os.path.join(AQUI, "traducir_pdf")
MEM = os.path.join(TRAD, "memoria_traduccion.json")
TRAB = os.path.join(AQUI, "trabajo")
ENVIADO = os.path.join(AQUI, "enviado.json")
NUBE = os.path.join(AQUI, "nube.json")  # {pdf: {id, sha, solo?}}; solo = ya no va también en la página
CAT = os.path.join(DS, "catalog.js")
SIN_HOJA = {"hr8549", "ss36", "motor-qd-42byg-39-15a"}  # buscadas y no encontradas
MAX_MB, MAX_ARCH, ENVIO_MB, ENVIO_ARCH = 256, 511, 64, 255  # límites del Artifact

ruta = lambda *p: os.path.join(DS, *p)
trab = lambda *p: os.path.join(TRAB, *p)
norm = lambda s: re.sub(r"[^A-Z0-9]", "", s.upper())
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:20]

def lee():
    t = open(CAT, encoding="utf8").read(); a, b = t.index("["), t.rindex("]") + 1
    return json.loads(t[a:b]), t[:a], t[b:]

def guarda(c, pre, post):
    with open(CAT + ".tmp", "w", encoding="utf8") as f:
        f.write(pre + "[\n" + ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in c) + "\n]" + post)
    os.replace(CAT + ".tmp", CAT)

def es_pieza(e): return e.get("categoria") not in ("Equipo", "Tarjeta")

def valida_id(i):
    if not re.fullmatch(r"[a-z0-9][a-z0-9\-]*", i): sys.exit(f"id no válido: {i!r}")
    return i

# ---------- agregar ----------
CATS = [("hall|sensor|encoder|temperature|photo ?interrupt|magnet|optical switch", "Sensor"), ("optocoupler|optoisolator", "Optoacoplador"),
        ("triac|scr|thyristor", "Triac / SCR"), ("mosfet", "MOSFET"), ("diode|rectifier|schottky", "Diodo"), ("tvs|esd|fuse|varistor", "Protección"),
        ("transistor|bjt|darlington", "Transistor"), ("motor|gate driver|led driver|driver", "Driver"), ("regulator|ldo|dc-dc|voltage ref", "Regulador"),
        ("ac-dc|pwm|pfc", "Fuente conmutada"), ("eeprom|flash|memory", "Memoria"), ("rs-?485|rs-?232|can |usb|ethernet|transceiver", "Comunicación"),
        ("microcontroller|mcu|soc", "Microcontrolador"), ("capacitor", "Capacitor")]

def categoria(c):
    t = " ".join(str(c.get(k) or "") for k in ("cat", "desc")).lower()
    return next((v for k, v in CATS if re.search(k, t)), "Circuito integrado")

def recorta(orig, dest):
    """Recorta la foto alrededor de la pieza (la mancha oscura más grande) y la deja en 400 × 400."""
    from collections import deque
    import numpy as np
    from PIL import Image
    im = Image.open(orig).convert("RGB"); W, H, n = im.width, im.height, 150
    a = np.asarray(im.resize((n, n))).astype(int); mx, mn = a.max(2), a.min(2)
    m = (mx < 120) & (mx - mn < 45); m[int(n * .62):] = 0; visto = np.zeros_like(m); mejor = []
    for y, x in zip(*np.nonzero(m)):
        if visto[y, x]: continue
        q = deque([(y, x)]); visto[y, x] = 1; c = []
        while q:
            u, v = q.popleft(); c.append((u, v))
            for r in (u - 1, u, u + 1):
                for s in (v - 1, v, v + 1):
                    if 0 <= r < n and 0 <= s < n and m[r, s] and not visto[r, s]: visto[r, s] = 1; q.append((r, s))
        if len(c) > len(mejor): mejor = c
    if mejor:
        b = np.array(mejor); (y0, x0), (y1, x1) = b.min(0), b.max(0)
        cx, cy, w = (x0 + x1) / 2 * W / n, (y0 + y1) / 2 * H / n, max(x1 - x0, y1 - y0) * W / n * 1.75
        w = min(max(w, W * .24), W, H); l = min(max(cx - w / 2, 0), W - w); t = min(max(cy - w * .46, 0), H - w)
        im = im.crop((int(l), int(t), int(l + w), int(t + w)))
    im.resize((400, 400), Image.LANCZOS).save(dest, quality=80, optimize=True)

def agregar(piezas):
    sys.path.insert(0, AQUI); import lcsc, pymupdf
    c, *_ = lee(); hay = {norm(x): e["id"] for e in c for x in [e["parte"], e["id"], *(e.get("marcas") or [])]}
    for q in piezas:
        i = valida_id(re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-"))
        if norm(q) in hay: print(f"{q}: ya está en la biblioteca ({hay[norm(q)]})"); continue
        _, l = lcsc.buscar(q)
        if not isinstance(l, list): print(f"{q}: LCSC no respondió ({l['error'][:90]})"); continue
        d = trab(i); hecho = None
        for x in l:
            try: b = lcsc.pide(x["pdf"])
            except Exception: continue
            if b[:4] != b"%PDF": continue
            os.makedirs(d, exist_ok=True); open(os.path.join(d, "original.pdf"), "wb").write(b)
            try: doc = pymupdf.open(os.path.join(d, "original.pdf")); texto = " ".join(p.get_text() for p in doc); pag = len(doc)
            except Exception: continue
            hecho = x; break
        if not hecho: print(f"{q}: sin hoja de datos en LCSC"); continue
        x = hecho; img = None
        try:
            r = json.loads(lcsc.pide("https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=" + x["codigo"]))["result"] or {}
            fotos = r.get("productImages") or x["fotos"]
            if fotos:
                f = next((z for z in fotos if "front" in z), fotos[0]); open(os.path.join(d, "foto_grande.jpg"), "wb").write(lcsc.pide(f))
                recorta(os.path.join(d, "foto_grande.jpg"), os.path.join(d, "foto.jpg")); img = f"img/{i}.jpg"
        except Exception as err: print(f"  {q}: sin foto ({repr(err)[:80]})")
        chino = len(re.findall(r"[\u4e00-\u9fff]", texto)); avisos = []
        if norm(q)[:6] not in norm(texto): avisos.append("el PDF no menciona la pieza: comprueba que sea la hoja correcta")
        if norm(x["modelo"]) != norm(q): avisos.append(f"LCSC la vende como {x['modelo']}: confirma que es la misma")
        e = {"id": i, "parte": q.upper(), "nombre": "", "fabricante": x["marca"] or "", "categoria": categoria(x), "descripcion": "", "caracteristicas": [],
             "especificaciones": [[k, v] for k, v in x["param"].items()][:8] + [["Encapsulado", x["paquete"] or ""]], "aplicaciones": [], "etiquetas": [], "marcas": [q.upper()],
             "archivo": f"pdf/{i}.pdf", "fuente": x["pdf"], "idioma": "Chino" if chino > 200 else "Inglés", "version": "", "paginas": pag, "proyecto": "", "imagen": img,
             "medir": [], "diagrama": None, "sondas": [], "proveedor": {"tienda": "LCSC", "codigo": x["codigo"], "modelo": x["modelo"], "marca": x["marca"], "paquete": x["paquete"]},
             "_revisar": avisos + ["escribe nombre y descripción en español", "pasa las especificaciones al español y compáralas con el PDF", "llena diagrama (patas), medir y sondas solo con lo que diga el PDF"]}
        if img: e["credito"] = "Foto: LCSC"
        if chino > 200: e["original"] = "Original en chino"
        json.dump(e, open(os.path.join(d, "ficha.json"), "w"), ensure_ascii=False, indent=1); open(os.path.join(d, "texto.txt"), "w").write(texto)
        print(f"{q}: borrador en herramientas/trabajo/{i}/ficha.json · {x['modelo']} {x['marca']} {x['paquete']} · {pag} págs." + "".join("\n  ojo: " + a for a in avisos))

def integrar(ids):
    c, pre, post = lee(); hay = {e["id"] for e in c}
    for i in map(valida_id, ids):
        e = json.load(open(trab(i, "ficha.json"))); falta = e.pop("_revisar", [])
        if falta: sys.exit(f"{i}: todavía tiene puntos en _revisar; bórralos cuando estén hechos:\n  - " + "\n  - ".join(falta))
        if i in hay: sys.exit(f"{i}: ya está en el catálogo")
        if e.get("id") != i: sys.exit(f"{i}: el id del borrador no coincide")
        for k in ("diagrama", "sondas", "medir"):
            if not e.get(k): e.pop(k, None)
        shutil.copy(trab(i, "original.pdf"), ruta("pdf", i + ".pdf"))
        if e.get("imagen"): shutil.copy(trab(i, "foto.jpg"), ruta("img", i + ".jpg"))
        else: e.pop("imagen", None)
        err = errores([e])
        if err: sys.exit("\n".join(err))
        c.append(e); print(i, "integrada")
    guarda(c, pre, post)

# ---------- traducir ----------
def corre(prog, *a):
    r = subprocess.run([sys.executable, "-I", "-W", "ignore", os.path.join(TRAD, prog), *a], capture_output=True, text=True)
    if r.returncode: sys.exit(f"{prog} falló:\n{r.stderr[-1500:]}")
    return r.stdout.strip()

def fragmento(k, v):
    """Trozo de frase que solo vale en su hoja: no se reutiliza en otras."""
    k, v = k.strip(), v.strip()
    if not k or not v: return True
    corto = len(k.split()) <= 3 and len(k) < 32
    return corto and (k[0].islower() or k[0].isupper() and v[0].islower() or bool(re.fullmatch(r"[\u4e00-\u9fff]{1,2}。", k)))

def memoria():
    return {k: v for k, v in json.load(open(MEM)).items() if not fragmento(k, v)}

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "traducir_pdf"))
import reglas
auto = reglas.fija      # textos que siempre se traducen igual

def trab_base():
    os.makedirs(TRAB, exist_ok=True); return trab("memoria_base.json")

def pendientes(ids):
    M = memoria(); json.dump(M, open(trab_base(), "w"), ensure_ascii=False); parecida = reglas.Parecidas(M); c = {e["id"]: e for e in lee()[0]}
    for i in map(valida_id, ids):
        if i not in c: sys.exit(f"{i}: no está en el catálogo")
        os.makedirs(trab(i), exist_ok=True); corre("ext_bloques.py", ruta("pdf", i + ".pdf"), trab(i, "bloques.json")); corre("trad_pend.py", trab(i, "bloques.json"), trab_base(), trab(i, "pend.json"))
        P = json.load(open(trab(i, "pend.json"))); P = list(P.values()) if isinstance(P, dict) else P; json.dump(P, open(trab(i, "todo.json"), "w"), ensure_ascii=False)
        S = {n: v for n, t in enumerate(P) if (v := auto(t) or parecida(t))}; json.dump(S, open(trab(i, "auto.json"), "w"), ensure_ascii=False)
        with open(trab(i, "pendientes.txt"), "w") as f:
            for n, t in enumerate(P):
                if n not in S: f.write(f"{n}|" + t.replace("\n", "⏎") + "\n")
        print(f"{i}: {len(P) - len(S)} textos ({len(S)} más ya resueltos solos) en herramientas/trabajo/{i}/pendientes.txt  →  escribe es.txt al lado, con las mismas líneas «número|español»")

def perdidos(a, b, mem):
    """Valores del original (con cifras y sin palabras) que ya no aparecen en la traducción."""
    import pymupdf
    pymupdf.TOOLS.mupdf_display_errors(False); q = lambda s: re.sub(r"\s", "", s); r = []
    for p, (x, y) in enumerate(zip(pymupdf.open(a), pymupdf.open(b)), 1):
        t = q(y.get_text())
        for bl in x.get_text("blocks"):
            for l in bl[4].split("\n"):
                z = q(l)
                if not z or not re.search(r"\d", z) or re.search("[\u3000-\u9fff\uff00-\uffef]|[A-Za-z]{4}", z) or z in t: continue
                if l.strip() in mem and q(mem[l.strip()]) in t: continue  # se tradujo a propósito
                r.append((p, l.strip()))
    return r

def traducir(ids):
    import pymupdf
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "traducir_pdf"))
    from ejes import perdidos as ejes_perdidos
    M = json.load(open(MEM)); base = memoria(); c, pre, post = lee(); C = {e["id"]: e for e in c}; mal = 0
    for i in map(valida_id, ids):
        P = json.load(open(trab(i, "todo.json"))); E = {int(n): t for n, t in json.load(open(trab(i, "auto.json"))).items()} if os.path.exists(trab(i, "auto.json")) else {n: auto(t) for n, t in enumerate(P) if auto(t)}
        for l in open(trab(i, "es.txt"), encoding="utf8"):
            m = re.match(r"(\d+)\|(.*)", l.rstrip("\n"))
            if m: E[int(m[1])] = m[2].replace("⏎", "\n")
        falta = [n for n in range(len(P)) if n not in E]
        if falta: print(f"{i}: faltan {len(falta)} líneas en es.txt: {falta[:20]}"); mal = 1; continue
        for n in E:                 # un µ o un Ω que se quedó en el camino vuelve a su sitio
            if n < len(P): E[n] = reglas.unidades(P[n], E[n]) or E[n]
        # las cifras de cada texto deben seguir ahí
        cif = lambda s: sorted(re.findall(r"\d+", s))
        dif = [n for n in E if n < len(P) and E[n].strip() and not re.search(r"[\u4e00-\u9fff]", P[n]) and cif(P[n]) != cif(E[n])]
        if dif: print(f"{i}: revisa las cifras de las líneas {dif[:30]}")
        N = dict(base); N.update({P[n]: t.replace("％", "%").replace("～", "~").replace("℃", "°C") for n, t in E.items() if n < len(P)}); q = trab(i, "cortos.json"); N.update(json.load(open(q)) if os.path.exists(q) else {}); json.dump(N, open(trab(i, "mem.json"), "w"), ensure_ascii=False)
        orig = ruta("pdf", i + ".pdf"); sal = trab(i, "es.pdf")
        print(i, corre("trad_apply.py", orig, trab(i, "bloques.json"), trab(i, "mem.json"), sal).split("|")[-1].strip())
        per = perdidos(orig, sal, N)
        if per: print(f"{i}: NO se integra, se perdieron {len(per)} valores: {per[:12]}\n   (si los revisaste a ojo y están bien: --acepta)"); 
        if per and "--acepta" not in sys.argv: mal = 1; continue
        eje = [x[1] for x in ejes_perdidos(pymupdf.open(orig), pymupdf.open(sal))]
        if eje: print(f"{i}: AVISO, faltan {len(eje)} rótulos verticales: {eje[:6]}")
        if len(pymupdf.open(sal)) != len(pymupdf.open(orig)): sys.exit(f"{i}: cambió el número de páginas")
        shutil.copy(sal, ruta("pdf_es", i + ".pdf")); corre("marca_agua.py", ruta("pdf_es", i + ".pdf")); e = C[i]; e["traduccion"] = f"pdf_es/{i}.pdf"
        e["idioma"] = "Español (texto traducido; figuras en el original)"
        for n, t in E.items():
            if n < len(P) and not fragmento(P[n], t): M[P[n]] = t
        json.dump(M, open(MEM, "w"), ensure_ascii=False, indent=0); guarda(c, pre, post)
        print(corre("calidad.py", "--arregla", "--ver", i)); hoja(i); print(f"{i}: integrada. Mira herramientas/trabajo/{i}/hoja.png")
    if mal: sys.exit(1)

def hoja(i, n=4, tope=24):
    import pymupdf
    from PIL import Image
    d = pymupdf.open(ruta("pdf_es", i + ".pdf")); im = []
    for p in list(d)[:tope]:
        x = p.get_pixmap(dpi=90); im.append(Image.frombytes("RGB", (x.width, x.height), x.samples).resize((640, int(640 * x.height / x.width))))
    h = max(q.height for q in im); o = Image.new("RGB", (640 * n, h * -(-len(im) // n)), "white")
    for k, q in enumerate(im): o.paste(q, (k % n * 640, k // n * h))
    o.save(trab(i, "hoja.png"))

# ---------- revisar ----------
def errores(c):
    r, vistos = [], set()
    for e in c:
        i = e.get("id", "?"); mal = lambda t: r.append(f"{i}: {t}")
        if i in vistos: mal("id repetido")
        vistos.add(i)
        for k in ("parte", "nombre", "categoria"):
            if not str(e.get(k) or "").strip(): mal(f"falta {k}")
        if es_pieza(e) and not e.get("descripcion"): mal("falta descripcion")
        for k in ("archivo", "traduccion", "ficha", "imagen", "foto"):
            p = e.get(k)
            if p and not os.path.isfile(ruta(p)): mal(f"{k} no existe: {p}")
            elif p and p.endswith(".pdf") and open(ruta(p), "rb").read(4) != b"%PDF": mal(f"{k} no es un PDF: {p}")
        if es_pieza(e) and not (e.get("archivo") or e.get("traduccion")) and i not in SIN_HOJA: mal("sin hoja de datos")
        for s in e.get("especificaciones") or []:
            if len(s) != 2 or not str(s[1]).strip(): mal(f"especificación incompleta: {s}")
        if any(not isinstance(z, dict) or not z.get("t") or not z.get("x") for z in e.get("medir") or []): mal("cada paso de medir lleva título (t) y texto (x)")
        d = e.get("diagrama")
        if d and d.get("pines"):
            P = d["pines"]; patas = set(P) if isinstance(P, dict) else {str(n + 1) for n in range(len(P))}
            for s in e.get("sondas") or []:
                for z in (s.get("roja") or []) + (s.get("negra") or []):
                    if re.fullmatch(r"\d+", str(z)) and str(z) not in patas: mal(f"la sonda toca la pata {z}, que no está en el dibujo")
        for s in e.get("sondas") or []:
            if not 0 <= s.get("paso", -1) < len(e.get("medir") or []): mal(f"sonda en un paso que no existe: {s.get('paso')}")
    return r

def revisar():
    cautin(); c, *_ = lee(); r = errores(c); ids = {e["id"] for e in c}; h = open(ruta("index.html"), encoding="utf8").read()
    a = h.index("const SISTEMAS = ["); g = h[a:h.index("/* ---------- herramientas", a)]
    for i in sorted({x for l in re.findall(r"\bc: \[(.*?)\]", g) for x in re.findall(r'"([^"]+)"', l)} - ids): r.append(f"guía enlaza una pieza que no existe: {i}")
    a = h.index("const REEMP = ["); g = h[a:h.index("].map(", a)]
    for i in sorted(set(re.findall(r'\["([^"]+)"', g)) - ids): r.append(f"reemplazos nombra una pieza que no existe: {i}")
    mb = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(DS) for f in fs) / 1e6
    if mb > 950: r.append(f"la biblioteca pesa {mb:.0f} MB; GitHub Pages admite cerca de 1000")
    print(f"{len(c)} fichas, {sum(1 for e in c if e.get('traduccion'))} traducidas, {mb:.0f} MB")
    if r: print("\n".join(r)); sys.exit(1)
    print("Todo en orden")

def estado():
    c, *_ = lee(); p = [e for e in c if es_pieza(e)]
    def fila(t, l): print(f"\n{t}: {len(l)}\n  " + ", ".join(e["id"] for e in l))
    fila("Sin traducir, en chino", [e for e in p if not e.get("traduccion") and str(e.get("idioma", "")).startswith("Chino")])
    fila("Sin traducir, en otro idioma", [e for e in p if not e.get("traduccion") and not re.match("Chino|Esp", str(e.get("idioma", "")))])
    fila("Sin foto real", [e for e in p if not e.get("credito") and not e.get("foto")]); fila("Sin dibujo de patas", [e for e in p if not e.get("diagrama")]); fila("Sin guía para medir", [e for e in p if not e.get("medir")])

# ---------- armar el Artifact ----------
MINIS = (14, 60)  # fotos en la primera parte y en cada una de las demás
def lee_nube(): return json.load(open(NUBE)) if os.path.exists(NUBE) else {}

def aligera(d):
    import pymupdf
    pymupdf.TOOLS.mupdf_display_errors(False); x = pymupdf.open(d); x.save(d + ".t", garbage=4, deflate=True, deflate_images=True, deflate_fonts=True, use_objstms=1); x.close()
    os.replace(d + ".t", d) if os.path.getsize(d + ".t") < os.path.getsize(d) else os.remove(d + ".t")

def nube(sal):
    if os.path.isdir(sal) and os.listdir(sal): sys.exit(f"{sal} no está vacía: usa una carpeta nueva")
    c, *_ = lee(); nb = lee_nube(); os.makedirs(sal, exist_ok=True); m = {}; g, lleva = [[]], 0
    F = {p for e in c for p in [e.get("traduccion") or e.get("archivo")] if p and os.path.isfile(ruta(p)) and nb.get(p, {}).get("sha") != sha(ruta(p)) and (p in nb or "--cambiados" not in sys.argv)}
    if not F: print("almacén al día"); return
    for i, p in enumerate(sorted(F, key=lambda p: -os.path.getsize(ruta(p)))):
        d = os.path.join(sal, f"{i}.pdf"); shutil.copy(ruta(p), d); aligera(d); t = os.path.getsize(d) / 1e6
        m[hashlib.sha256(open(d, "rb").read()).hexdigest()] = [p, sha(ruta(p))]
        if lleva + t > ENVIO_MB - 2 or len(g[-1]) >= 25: g.append([]); lleva = 0
        g[-1].append(f"{i}.pdf"); lleva += t
    json.dump(m, open(os.path.join(sal, "mapa.json"), "w"))
    for n, q in enumerate(g, 1): print(f"SUBIDA {n} de {len(g)}:", *q)

def nubado(sal, lista):
    m = json.load(open(os.path.join(sal, "mapa.json"))); nb = lee_nube(); n = 0
    # sirve la respuesta de list_assets o de upload_asset, o la transcripción de la sesión que la contiene
    A = {sh: i for i, sh in re.findall(r'\\*"opaque_id\\*":\\*"(\w+)\\*"[^{}]*?\\*"sha256\\*":\\*"(\w+)', open(lista, encoding="utf8").read())}
    for h, v in m.items():
        if h in A: nb[v[0]] = {"id": A[h], "sha": v[1], "solo": True}; n += 1
    if n < len(m): print("AVISO: faltan", len(m) - n, "por subir")
    json.dump(dict(sorted(nb.items())), open(NUBE, "w"), indent=0); print(n, "anotados;", len(nb), "en el almacén")

def cautin():
    """Una sola pieza con el lenguaje Cautín, para el cuaderno; se arma de public/cautin."""
    d = os.path.join(os.path.dirname(DS.rstrip("/")), "cautin")
    t = "/* Se arma con herramientas/biblioteca.py desde public/cautin. No la edites aquí. */\n" + "".join(open(os.path.join(d, f + ".js"), encoding="utf8").read() for f in ("cautin", "motor", "arduino", "ejemplos", "pantalla"))
    p = ruta("cautin.js")
    if not os.path.exists(p) or open(p, encoding="utf8").read() != t: open(p, "w", encoding="utf8").write(t); print("cautin.js al día")

def paquete():
    """Catálogo e índice para el Artifact, y los archivos que necesita."""
    c, *_ = lee(); env = json.load(open(ENVIADO)) if os.path.exists(ENVIADO) else {}
    fotos = [{}]  # la foto original de las que tienen portada con fondo blanco: se pide al abrir la ficha
    minis = [{}]  # fotos de portada aparte, en el orden de la lista: cada parte se pide cuando alguien usa una de sus fotos
    feq = [{}]; fq = json.loads(open(ruta("fotos-equipos.js"), encoding="utf8").read().split("=", 1)[1].strip().rstrip(";")) if os.path.isfile(ruta("fotos-equipos.js")) else {}  # las de equipos, igual, de 36 en 36
    orden = lambda e: (e.get("categoria") == "Equipo", (e.get("tipoEquipo") != "Cabeza móvil", e.get("tipoEquipo") or "") if e.get("categoria") == "Equipo" else (False, ""), [(0, int(t), "") if t.isdigit() else (1, 0, t) for t in re.findall(r"\d+|\D+", e["parte"].lower())])
    for e in sorted(c, key=orden):
        if e.get("traduccion") and e.get("archivo") != e["traduccion"]: e["archivo"] = None  # el original queda en el repositorio
        if e.get("limpia") and e.get("foto"):
            if len(fotos[-1]) >= 24: fotos.append({})
            fotos[-1][e["id"]] = "data:image/jpeg;base64," + base64.b64encode(open(ruta(e["foto"]), "rb").read()).decode(); e["foto"] = None; e["mf"] = len(fotos)
        if e.get("auto") and e["id"] in fq:
            if len(feq[-1]) >= 36: feq.append({})
            feq[-1][e["id"]] = fq[e["id"]]; e["feq"] = len(feq)
        elif e.get("auto"): e["feq"] = 0  # equipo sin foto: no se pide nada
        p = e.get("imagen")
        if p and e.get("credito") and p not in env:
            if len(minis[-1]) >= MINIS[min(len(minis), len(MINIS)) - 1]: minis.append({})
            minis[-1][e["id"]] = f"data:image/{'png' if p.endswith('.png') else 'jpeg'};base64," + base64.b64encode(open(ruta(p), "rb").read()).decode(); e["imagen"] = None; e["mini"] = len(minis)
    txt = json.dumps(c, ensure_ascii=False, separators=(",", ":")); h = open(ruta("index.html"), encoding="utf8").read()
    head = h[h.index("<head>") + 6:h.index("</head>")]; b = h[h.index("<body"):h.index("</body>")]; b = b[b.index(">") + 1:]
    head = re.sub(r'<meta charset[^>]*>|<meta name="viewport"[^>]*>|<link rel="manifest"[^>]*>|<meta name="theme-color"[^>]*>', "", head)
    html = re.sub(r'<script src="catalog\.js[^"]*"></script>\s*', "", head + b).strip() + "\n"
    usa = {p for p in re.findall(r"(?<![\w/])(?:pdf_es|pdf|img|ficha)/[\w.\-]+\.\w+", txt + html) if os.path.isfile(ruta(p))}
    cautin(); usa.add("cautin.js")
    if os.path.isfile(ruta("librerias.json")): usa |= {"librerias.json", *(o["man"] for o in json.load(open(ruta("librerias.json"), encoding="utf8"))["l"] if o.get("man") and os.path.isfile(ruta(o["man"])))}  # canales y manuales de SteelPro
    nb = {p: v for p, v in lee_nube().items() if p in usa and v["sha"] == sha(ruta(p))}  # si el PDF cambió, vuelve a la página hasta subirlo otra vez
    if nb:
        html = html.replace("window.CATALOGO = window.CATALOGO || [];", "window.CATALOGO = window.CATALOGO || []; window.NUBE = " + json.dumps({p: v["id"] for p, v in nb.items()}, separators=(",", ":")) + ";", 1)
        if "window.NUBE = {" not in html: sys.exit("no encontré dónde poner window.NUBE en index.html")
        usa -= {p for p, v in nb.items() if v.get("solo")}
    return txt, html, {p: sha(ruta(p)) for p in sorted(usa)}, env, {f"{k}-{n}.json": json.dumps(m) for k, g in (("minis", minis), ("fotos", fotos), ("equipos", feq)) for n, m in enumerate(g, 1) if m}

def armar(sal):
    import pymupdf
    pymupdf.TOOLS.mupdf_display_errors(False); txt, html, usa, env, minis = paquete()
    if os.path.isdir(sal) and os.listdir(sal): sys.exit(f"{sal} no está vacía: usa una carpeta nueva")
    os.makedirs(sal, exist_ok=True); open(os.path.join(sal, "catalog.json"), "w").write(txt); open(os.path.join(sal, "index.html"), "w").write(html)
    for n, t in minis.items(): open(os.path.join(sal, n), "w").write(t)
    envio = {"catalog.json": "catalog.json", **{n: n for n in minis}}; peso = 0
    for p, s in usa.items():
        if env.get(p) == s: continue
        d = os.path.join(sal, p); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy(ruta(p), d)
        if p.endswith(".pdf"):
            x = pymupdf.open(d); x.save(d + ".t", garbage=4, deflate=True, deflate_images=True, deflate_fonts=True, use_objstms=1); x.close()
            os.replace(d + ".t", d) if os.path.getsize(d + ".t") < os.path.getsize(d) else os.remove(d + ".t")
        envio[p] = p; peso += os.path.getsize(d) / 1e6
    for p in env: 
        if p not in usa: envio[p] = None
    json.dump(envio, open(sal.rstrip("/") + ".files.json", "w"), indent=0); tot = sum(os.path.getsize(ruta(p)) for p in usa) / 1048576
    print(f"{sum(v is not None for v in envio.values())} archivos por enviar ({peso:.1f} MB), {sum(v is None for v in envio.values())} por quitar; total {len(usa) + 2 + len(minis)} archivos, {tot:.0f} MB antes de comprimir")
    if len(usa) + 2 + len(minis) > MAX_ARCH or tot > MAX_MB * 1.06: print("AVISO: cerca o por encima del límite del Artifact; traduce más piezas (quita originales) o usa GitHub Pages")
    # cada envío cabe en el límite; lo que se quita y el catálogo van en el primero
    partes = [{k: v for k, v in envio.items() if v is None or k == "catalog.json" or k in minis}]; lleva = sum(os.path.getsize(os.path.join(sal, k)) for k in ["catalog.json", *minis]) / 1e6
    for k in sorted((k for k, v in envio.items() if v and k != "catalog.json" and k not in minis), key=lambda k: k in env):  # primero lo nuevo
        m = os.path.getsize(os.path.join(sal, k)) / 1e6
        if lleva + m > ENVIO_MB or len(partes[-1]) >= ENVIO_ARCH: partes.append({}); lleva = 0
        partes[-1][k] = k; lleva += m
    for n, q in enumerate(partes, 1): print(f"\nENVÍO {n} de {len(partes)}:\n" + json.dumps(q))

def armado(_):
    _, _, usa, *_ = paquete(); json.dump(usa, open(ENVIADO, "w"), indent=0); print(len(usa), "archivos anotados como enviados")

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    f = {"estado": estado, "revisar": revisar}; g = {"agregar": agregar, "integrar": integrar, "pendientes": pendientes, "traducir": traducir}; k = {"armar": armar, "armado": armado}
    if a and a[0] in f and len(a) == 1: f[a[0]]()
    elif len(a) > 1 and a[0] in g: g[a[0]](a[1:])
    elif len(a) == 2 and a[0] in k: k[a[0]](a[1])
    elif len(a) == 2 and a[0] == "nube": nube(a[1])
    elif len(a) == 3 and a[0] == "nubado": nubado(a[1], a[2])
    else: sys.exit(__doc__)
