#!/usr/bin/env python3
"""Arma las fichas de equipos con los datos que publican los fabricantes.

  catalogo_equipos.py CARPETA            baja, compara y actualiza el catálogo
  catalogo_equipos.py CARPETA --local    usa lo que ya está bajado en CARPETA

Fuentes: steelpro.mx (products.json) y premiatapro.com (tabla PREMIATA, revisada a mano).
Solo copia lo que dice el fabricante. Las fichas que se crean a mano no se tocan.
Las fotos van juntas en public/datasheets/fotos-equipos.js para no gastar un archivo por equipo.
"""
import base64, html, io, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); DS = os.path.join(AQUI, "..", "public", "datasheets")
TIPOS = [("Lámpara de repuesto", r"foco de descarga|l[aá]mpara de descar(?!.*rob[oó]tica)"), ("Cabeza móvil", r"rob[oó]tica"), ("Seguidor", r"seguidor"), ("Láser", r"l[aá]ser"), ("Barra LED", r"bar-beam"), ("Estrobo o blinder", r"estrobo|blinder"), ("Panel o par LED", r"parled|matrix|fresnel"),
  ("Barra LED", r"barras? led"), ("Consola o antena DMX", r"dmx"), ("Máquina de humo", r"humo(?!.*l[ií]quido)"), ("Burbujas, nieve o fuego", r"burbuja|nieve|fuego|chispero|co2|confet"),
  ("Pantalla LED", r"pantalla led|procesadores de video"), ("Bola o efecto LED", r"esfera|turbina"), ("Amplificador", r"amplificador"), ("Mezcladora", r"mezcladora"),
  ("Bafle amplificado", r"bafles amplificados|bajos amplificados|subwoofer amplificado|sistemas? de|hi-low"), ("Procesador de audio", r"ecualizador|procesador de audio"), ("Autoestéreo", r"unidad principal"),
  ("Micrófono", r"micr[oó]fono"), ("Multicontacto o supresor", r"multicontacto|supresor"), ("Fuente o cargador", r"fuente de")]
FUERA = re.compile(r"l[ií]quido|soporte|conector|cable|guitarra|kit de cables", re.I)
CLAVES = ["Potencia", "Fuente de luz", "Fuente de iluminación", "Canales DMX", "Canal DMX", "Canales", "Prisma", "Gobos", "Alimentación", "Voltaje"]
MODELOS = {  # cómo los escribe el taller
  "2R-SM-GOLD": ["2RSM", "2R-SM"], "RETROBALL-H": ["Retro Ball", "Retro Ball-H"], "9RH-TOUR": ["9R Tour", "9RH Tour"], "2R-MAX": ["2R Max"], "7RH-TOUR": ["7RH Tour"], "CONTOUR 7-SMD": ["Contour 7 SMD", "Contour7 SMD"]}
AVISOS = {"2R-SM-GOLD": "El título del fabricante dice 100 W y su descripción dice 150 W. Comprueba la etiqueta del equipo antes de comprar la lámpara o la fuente.",
  "FULMINE-48C": "Premiata publica dos conteos de LED para este modelo: 768 RGBW + 112 blancos en una página y 960 en otra. Comprueba el tuyo."}
P_ = "https://www.premiatapro.com/"
PREMIATA = [  # modelo, tipo, nombre, página, datos tal como los publica
  ("CONTOUR 7-SMD", "Cabeza móvil", "Cabeza robótica beam de 230 W con aro SMD", "copia-de-contour-9-smd", [["Potencia", "230 W"], ["Canales DMX", "16"], ["Paneo", "540°"], ["Tildeo", "270°"], ["Gobos", "10 + 4 dicroicos"], ["Prismas", "Rotatorios de 24 y 48 caras"], ["Efectos", "Arcoíris y frost"], ["Modos", "DMX512, automático, audiorítmico, maestro/esclavo"]]),
  ("CONTOUR 9-SMD", "Cabeza móvil", "Cabeza robótica beam de 260 W con aro SMD", "copia-de-familia-forza", [["Potencia", "Lámpara de 260 W"], ["Canales DMX", "16"], ["Paneo", "540°"], ["Tildeo", "270°"], ["Colores", "Disco de 15 + medios colores"], ["Gobos", "10 + 4 dicroicos"], ["Prismas", "Rotatorios de 24 y 48 caras"], ["Efectos", "Arcoíris y agua"]]),
  ("FORZA-12R", "Cabeza móvil", "Cabeza robótica beam con lámpara de 291 W y aro SMD", "copia-de-forza-9r", [["Potencia", "Lámpara de 291 W"], ["Canales DMX", "20"], ["Paneo", "540°"], ["Tildeo", "270°"], ["Colores", "Disco de 14 + medios colores"], ["Gobos", "11 + 4 dicroicos"], ["Prismas", "8, 16, 24 y 48 caras, ovalado de 6 y asterisco de 24"], ["Efectos", "Arcoíris, agua y frost"]]),
  ("FULMINE-48C", "Estrobo o blinder", "Estrobo profesional RGBW de 48 secciones", "estroboblinder-matrix-diavolo-400", [["Secciones", "48"], ["LED", "768 RGBW + 112 blancos"], ["Color", "RGBW 4 en 1"], ["Modos", "DMX512, automático, audiorítmico, maestro/esclavo"]]),
  ("FULMINE-360", "Estrobo o blinder", "Estrobo profesional LED con cabeza móvil", "estroboblinder-matrix-fulmine-360", [["LED", "216 blancos de 0,5 W (SMD5730) + 144 RGB (SMD5050)"], ["Canales DMX", "7, 13 y 148"], ["Medidas", "28 × 29,5 × 21,9 cm"], ["Peso", "3,50 kg"]]),
  ("PICCOLO 1R", "Cabeza móvil", "Cabeza robótica beam LED con aro SMD", "picoolo", [["Potencia", "100 W"], ["Canales DMX", "12 y 14"], ["Paneo", "540°"], ["Tildeo", "270°"], ["Gobos", "6 + 2 dicroicos"], ["Prisma", "Rotatorio de 18 caras"]]),
  ("VETRO-SMD", "Cabeza móvil", "Cabeza robótica spot de 120 W con aro SMD", "vetro-smd", [["Potencia", "120 W"], ["Canales DMX", "15"], ["Paneo", "540°"], ["Tildeo", "270°"], ["Gobos", "8 + 6 dicroicos"], ["Prisma", "Rotatorio de 5 caras"]]),
  ("DISEGNO-C", "Cabeza móvil", "Cabeza móvil LED spot de 90 W con aro SMD", "disegno-c", [["Potencia", "90 W"], ["Canales DMX", "9 / 11"], ["Paneo", "540°"], ["Tildeo", "270°"], ["Gobos", "7 + círculo"]]),
  ("DONATTO-C", "Cabeza móvil", "Cabeza robótica láser y beam", "donatto-c", [["LED", "6 × 10 W RGBW"], ["Canales DMX", "15"], ["Paneo", "540°"], ["Láser", "Azul"]]),
  ("STREGA", "Cabeza móvil", "Cabeza robótica láser y wash", "strega", [["LED", "6 × 10 W RGBW"], ["Canales DMX", "33"], ["Láser", "RGB de 2 W"], ["Paneo", "540°"], ["Tildeo", "270°"]]),
  ("FRACTTALE 300 SMD", "Cabeza móvil", "Cabeza robótica wash con zoom", "fracttale", [["LED", "19 × 15 W RGBW"], ["Paneo", "540°"], ["Zoom", "Motorizado"]]),
  ("ARMATURA-7R", "Cabeza móvil", "Seguidor profesional con lámpara 7R", "seguidoresprofesionales-armatura-7r", [["Potencia", "Foco de 230 W"], ["Canales DMX", "4"], ["Colores", "6"], ["Funciones", "Iris, zoom y enfoque"]]),
  ("INFURIATO", "Panel o par LED", "Par LED de alta potencia RGBW + UV", "parled-infuriato", [["LED", "18 × 10 W"], ["Canales DMX", "8"], ["Color", "RGBW + UV, 5 en 1"]]),
]
MANO = [  # modelos del taller que hoy no están en los sitios oficiales
  ("FORZA-8R", "Premiata", "Cabeza móvil", "Cabeza robótica beam", "Premiata nombra este modelo en su sitio, pero ya no publica sus datos."),
  ("MACCHIA-2R", "Premiata", "Cabeza móvil", "Cabeza robótica beam", "Este modelo ya no aparece en el sitio de Premiata. La tarjeta principal sí está en la biblioteca: busca «Macchia» en Tarjetas."),
  ("2R SM-H", "Steelpro", "Cabeza móvil", "Cabeza robótica beam con prisma y arcoíris", "Steelpro ya no lo publica. Su caja dice «Prism & Rainbow». El modelo actual parecido es 2R-SM-GOLD; no se sabe si comparten piezas."),
  ("7R-TOUR", "Steelpro", "Cabeza móvil", "Cabeza robótica beam", "Steelpro ya no lo publica. El modelo actual parecido es 7RH-TOUR; no se sabe si comparten piezas."),
  ("7R STUDIO", "", "Cabeza móvil", "Cabeza robótica", "No aparece en los sitios oficiales de Steelpro ni de Premiata."),
  ("8R 2P", "", "Cabeza móvil", "Cabeza robótica", "No aparece en los sitios oficiales de Steelpro ni de Premiata."),
  ("STAGE-200", "", "Cabeza móvil", "Cabeza robótica", "No aparece en los sitios oficiales; una tienda lo vende como kit beam de 230 W, sin confirmar."),
]
DATOS = {  # el sitio los da en texto corrido o con viñetas que «datos» no separa; copiados a mano de su página
  "7RH-LITE": [["Fuente de luz", "Lámpara de descarga de 230 W"], ["Canales DMX", "16"], ["Gobos", "10 metálicos + 4 dicroicos"], ["Colores", "12 + blanco + medios colores"], ["Prisma", "Rotatorios de 24 y 48 caras"], ["Efectos", "Arcoíris y frost"], ["Enfoque", "Sí"], ["Paneo", "540°"], ["Tildeo", "270°"], ["Modos", "DMX, automático, audiorítmico, maestro/esclavo"]],
  "BEAM-100 WIDE": [["Potencia", "100 W"], ["Fuente de luz", "LED RGBW 4 en 1"], ["Canales DMX", "17"], ["Colores", "Disco de 7 con rotación continua"], ["Efectos", "Estrobo y dímer electrónico"], ["Paneo", "540°"], ["Tildeo", "270°"], ["Conector DMX", "XLR de 3 patas"], ["Modos", "DMX512, automático, audiorítmico, maestro/esclavo"]],
  "AEROSTAR": [["Consumo", "90 W"], ["LED", "8 × 10 W RGBW 4 en 1"], ["Estrobo", "8 LED de 5 W"], ["Láser", "Rojo de 100 mW y verde de 100 mW"], ["Canales DMX", "17"], ["Paneo", "540°"], ["Tildeo", "Giro infinito"], ["Modos", "DMX512, automático, audiorítmico, maestro/esclavo"]],
  "AIRTREK-H": [["LED", "10 RGBW"], ["Láser", "Rojo y verde"], ["Cabezales", "6, giratorios"], ["Canales DMX", "17"], ["Alimentación", "110 V, 50/60 Hz"], ["Modos", "DMX, audiorítmico, maestro/esclavo"]],
  "NOVA": [["Colores", "Mezcla RGBW"], ["Estrobo", "4 LED de 5 W"], ["Láser", "Verde de 100 mW"], ["Canales DMX", "14"], ["Paneo", "540°"], ["Tildeo", "270°; el fabricante también anuncia giro infinito"], ["Modos", "DMX, audiorítmico, maestro/esclavo"]],
  "RETROBALL-H": [["LED", "8 × 10 W RGBW 4 en 1"], ["Aro", "SMD de 7 colores"], ["Canales DMX", "14 / 16"], ["Tildeo", "Giro infinito en los dos sentidos"], ["Efectos", "Estrobo y velocidad ajustable"], ["Modos", "DMX512, automático, audiorítmico, maestro/esclavo"]],
  "STUDIO-7R": [["Fuente de luz", "Lámpara de descarga 7R de 230 W"], ["Canales DMX", "4"], ["Colores", "6"], ["Luz", "Cálida y fría"], ["Funciones", "Obturador, estrobo, zoom y enfoque"]],
  "W2-LINK-8": [["Entrada", "1 señal DMX512"], ["Salidas", "8, independientes"]]}
MEC = json.load(open(os.path.join(AQUI, "funciones_equipos.json"), encoding="utf8"))  # qué mecanismos anuncia cada cabeza y máquina de humo
def limpia(t): return re.sub(r"\s+", " ", re.sub(r"[✅✔★●▪]|🔥|⚡", "", html.unescape(re.sub(r"<[^>]+>", " ", t)))).strip(" -•:;")
def frase(t):  # «Cabeza Móvil Beam» -> «Cabeza móvil beam»; respeta siglas y nombres propios
    return " ".join(w if n == 0 or not re.fullmatch(r"[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+[.,]?", w) or w in ("Bluetooth", "Android", "Jethro") else w.lower() for n, w in enumerate(t.split()))
def ide(m): return "eq-" + re.sub(r"[^a-z0-9]+", "-", m.lower()).strip("-")
def base(sku): return "BEAM-100 WIDE" if re.match(r"BEAM-?100[ -]?WIDE", sku.strip(), re.I) else re.sub(r"(?:-?K8|-BAG|(?<=TOUR)[24]|(?<=MAX)[24]|(?<=1915H)4|(?<=GOLD)K|(?<=STR)-K|(?<=PAR)[68])$", "", sku.strip().upper())
def datos(cuerpo):
    t = html.unescape(re.sub(r"<[^>]+>", "\n", cuerpo)); m = re.search(r"ESPECIFICACIONES[^\n]*\n(.*?)(?:IDEAL PARA|APLICACIONES|\bEnv[ií]os\b|SERVICIO T|INCLUYE|\Z)", t, re.S | re.I)
    if not m: return []
    l = [re.sub(r"\s+", " ", re.sub(r"[✅✔•]", "", x)).strip() for x in m[1].split("\n")]; l = [x for x in l if x and not re.fullmatch(r"[-–—]+", x)]; r = []; i = 0
    while i < len(l):
        m2 = re.match(r"^([^:]{3,45}):\s*(.*)$", l[i])
        if m2:
            k, v = m2[1].strip(" -"), m2[2].strip(); j = i + 1; extra = []
            if not v:
                while j < len(l) and ":" not in l[j] and len(extra) < 8 and len(l[j]) < 70:
                    extra.append(l[j].strip(" -")); j += 1
                    if not re.search(r"modo|efecto|gobo|control|conex|incluye", k, re.I): break
                v = ", ".join(extra); i = j - 1
            if v and len(v) <= 160 and not re.search(r"aplicaci|servicio|garant|ideal|cantidad|modelo|marca", k, re.I): r.append([k[0].upper() + k[1:], v.rstrip(".;")])
        i += 1
    r = [x for n, x in enumerate(r) if x[0].lower() not in {y[0].lower() for y in r[:n]}]
    return sorted(r, key=lambda x: CLAVES.index(x[0]) if x[0] in CLAVES else 50)[:14]
def baja(u, tope=60):
    r = subprocess.run(["curl", "-sSfL", "-m", str(tope), u], capture_output=True); return r.stdout if not r.returncode else b""
def foto(u):
    from PIL import Image
    b = baja(u.replace("https://cdn.shopify.com/s/files/1/0610/0916/6447/files/", "https://steelpro.mx/cdn/shop/files/").split("?")[0] + "?width=500")
    try: im = Image.open(io.BytesIO(b)); im = im.convert("RGBA"); f = Image.new("RGB", im.size, "white"); f.paste(im, mask=im.split()[3])
    except Exception: return None
    f.thumbnail((380, 380)); o = io.BytesIO(); f.save(o, "WEBP", quality=62, method=6); return "data:image/webp;base64," + base64.b64encode(o.getvalue()).decode()
def principal():
    car = sys.argv[1]; os.makedirs(car, exist_ok=True); crudo = os.path.join(car, "steelpro.json")
    if "--local" not in sys.argv:
        P = []
        for n in range(1, 12):
            d = json.loads(baja(f"https://steelpro.mx/products.json?limit=250&page={n}") or b"{}").get("products") or []; P += d
            if len(d) < 250: break
        if len(P) < 100: sys.exit("steelpro.mx no contestó bien; no se cambió nada")
        json.dump(P, open(crudo, "w"))
    P = json.load(open(crudo)); fichas = {}; fotos = {}
    for p in P:
        tp = p["product_type"] or p["title"]; tipo = next((t for t, r in TIPOS if re.search(r, tp, re.I)), None)
        if not tipo or FUERA.search(tp) or not p["images"]: continue
        sku = (p["variants"][0].get("sku") or "").strip(); lim = limpia(p["title"])
        if not sku or len(sku) > 28: continue
        m = base(sku); i = ide(m); nom = re.sub(r"\s*\bSteelpro\b\s*", " ", lim, flags=re.I).strip(); nom = re.sub("^" + re.escape(sku) + r"[\s|:-]*", "", nom, flags=re.I)
        nom = re.sub(r"^set (?:de )?\d+ ", "", nom, flags=re.I) if m != sku.upper() or re.match("set", nom, re.I) else nom; nom = nom[0].upper() + nom[1:] if nom else tipo
        if len(nom) > 90: nom = nom[:90].rsplit(" ", 1)[0]
        nom = re.sub(r"(?:\s+(?:con|de|y|para|por|e|el|la|en|a))+$", "", nom, flags=re.I); nom = frase(nom)
        e = {"id": i, "parte": m, "nombre": nom, "fabricante": "Steelpro", "categoria": "Equipo", "tipoEquipo": tipo, "idioma": "Español", "fuente": "https://steelpro.mx/products/" + p["handle"], "sitio": "Steelpro",
             "especificaciones": [x for x in datos(p["body_html"] or "") if not re.match("tipo$|set|configuraci", x[0], re.I)], "etiquetas": [sku] if sku.upper() != m else [], "auto": 1}
        v = fichas.get(i)
        if v:
            v["etiquetas"] = sorted(set(v["etiquetas"] + e["etiquetas"]))
            if len(e["especificaciones"]) > len(v["especificaciones"]): v["especificaciones"] = e["especificaciones"]
            if sku.upper() != m: continue
            e["etiquetas"], e["especificaciones"] = v["etiquetas"], v["especificaciones"]
        fichas[i] = e; fotos[i] = p["images"][0]["src"]
    for m, tipo, nom, pag, esp in PREMIATA:
        fichas[ide(m)] = {"id": ide(m), "parte": m, "nombre": nom, "fabricante": "Premiata", "categoria": "Equipo", "tipoEquipo": tipo, "idioma": "Español", "fuente": P_ + pag, "sitio": "Premiata", "manuales": P_ + "file-share", "especificaciones": esp, "etiquetas": [], "auto": 1}
    for m, fab, tipo, nom, nota in MANO:
        fichas.setdefault(ide(m), {"id": ide(m), "parte": m, "nombre": nom, "fabricante": fab, "categoria": "Equipo", "tipoEquipo": tipo, "idioma": "Español", "especificaciones": [], "etiquetas": [], "pendiente": nota + " Si tienes el manual o una foto de la etiqueta, se completa la ficha.", "auto": 1})
    for e in fichas.values():
        e["descripcion"] = f"{e['nombre']}{' de ' + e['fabricante'] if e['fabricante'] else ''}." + (" Datos publicados por el fabricante." if e.get("fuente") else "")
        if e["parte"] in MODELOS: e["alias"] = MODELOS[e["parte"]]; e["etiquetas"] = sorted(set(e["etiquetas"] + MODELOS[e["parte"]]))
        if e["parte"] in DATOS: e["especificaciones"] = DATOS[e["parte"]]
        if e["parte"] in MEC: e["mec"] = MEC[e["parte"]]
        if e["parte"] in AVISOS: e["pendiente"] = AVISOS[e["parte"]]
        if e["tipoEquipo"] == "Cabeza móvil": e["guia"] = "cabezal"
    fj = os.path.join(DS, "fotos-equipos.js"); F = {}
    if os.path.exists(fj): F = json.loads(open(fj, encoding="utf8").read().split("=", 1)[1].rstrip(";\n"))
    falta = [i for i in fotos if i not in F]
    with ThreadPoolExecutor(6) as ex:
        for i, d in zip(falta, ex.map(lambda i: foto(fotos[i]), falta)):
            if d: F[i] = d
    F = {i: F[i] for i in sorted(F) if i in fichas}; open(fj, "w", encoding="utf8").write("window.FOTOS_EQUIPOS = " + json.dumps(F, separators=(",", ":")) + ";\n")
    cj = os.path.join(DS, "catalog.js"); c = json.loads(re.sub(r",\s*\]\s*$", "]", open(cj, encoding="utf8").read().split("=", 1)[1].strip().rstrip(";")))
    mano = [e for e in c if not e.get("auto")]; ya = {e["id"] for e in mano}; antes = {e["id"] for e in c if e.get("auto")}
    nuevo = mano + sorted((e for i, e in fichas.items() if i not in ya), key=lambda e: e["id"])
    open(cj, "w", encoding="utf8").write("window.CATALOGO = [\n" + ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in nuevo) + "\n];\n")
    print(f"{len(fichas)} equipos ({len(set(fichas) - antes)} nuevos, {len(antes - set(fichas))} retirados), {len(F)} fotos, {os.path.getsize(fj) / 1e6:.1f} MB de fotos")
    from collections import Counter
    print(dict(Counter(e["tipoEquipo"] for e in fichas.values()))); print("sin datos:", [e["parte"] for e in fichas.values() if e.get("fuente") and not e["especificaciones"]])
if __name__ == "__main__": principal() if len(sys.argv) > 1 else sys.exit(__doc__)
