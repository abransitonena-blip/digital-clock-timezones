#!/usr/bin/env python3
"""Estado real de cada placa, calculado con evidencia (nadie lo escribe a mano). Lee ap-electric/productos.json y escribe
ap-electric/ESTADO.md, ap-electric/estado.json y la tabla «En qué va cada equipo» de la web.

    python3 tools/estado.py              calcula y escribe
    python3 tools/estado.py --kicad      además repite ERC y DRC con KiCad (contenedor kc) sobre los archivos de hoy
    python3 tools/estado.py --revisar    no escribe: falla si lo publicado ya no coincide con la evidencia

Etapas (ver ap-electric/PROCESO.md). Las dos primeras las comprueba la computadora; de la 3 en adelante hace falta un registro firmado por una
persona en ap-electric/banco/registros/*.json. Una etapa solo cuenta si están cumplidas todas las anteriores."""
import datetime, glob, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); AP = os.path.join(REPO, "ap-electric")
ETAPAS = [("diseno", "Diseño"), ("software", "Verificado por software"), ("revision", "Revisado por una persona"), ("pedido", "Pedido y recibido"),
          ("banco", "Probado en banco"), ("piloto", "Piloto"), ("certificacion", "Certificado")]
CON_REGISTRO = [e for e, _ in ETAPAS[2:]]


def leer(*r):
    try: return open(os.path.join(*r), encoding="utf-8").read()
    except FileNotFoundError: return ""


def cuenta(texto, patron):
    m = re.search(patron, texto); return int(m.group(1)) if m else None


def pcb_reglas(p, kicad):
    """Errores de ERC y DRC: de los informes guardados o, con --kicad, de una corrida de ahora mismo."""
    c, n = p["carpeta"], p["proyecto"]; base = os.path.join(AP, c, "fabricacion", "reportes")
    if kicad:
        d = "/tmp/estado_" + n; k = "/work/hardware/ap-electric/%s/kicad/%s" % (c, n)
        subprocess.run(["docker", "exec", "kc", "sh", "-c", "rm -rf {d}; mkdir -p {d}; kicad-cli sch erc --severity-all -o {d}/E.rpt {k}.kicad_sch; kicad-cli pcb drc --schematic-parity --severity-all -o {d}/D.rpt {k}.kicad_pcb".format(d=d, k=k)], capture_output=True)
        erc, drc = (subprocess.run(["docker", "exec", "kc", "cat", d + f], capture_output=True, text=True).stdout for f in ("/E.rpt", "/D.rpt"))
    else: erc, drc = leer(base, "ERC_%s.rpt" % n), leer(base, "DRC_%s.rpt" % n)
    r = {"erc": cuenta(erc, r"ERC messages: (\d+)"), "drc": cuenta(drc, r"Found (\d+) DRC violations"), "sin_unir": cuenta(drc, r"Found (\d+) unconnected"), "huellas": cuenta(drc, r"Found (\d+) Footprint errors")}
    return r


def pedido(p):
    sal = []
    for v in p.get("variantes") or [None]:
        q = subprocess.run([sys.executable, os.path.join(REPO, "tools", "revisar_pedido.py"), os.path.join("ap-electric", p["carpeta"]), p["proyecto"]] + ([v] if v else []), cwd=REPO, capture_output=True, text=True)
        sal.append("RESULTADO: sin errores" in q.stdout and q.returncode == 0)
    return all(sal)


def registros(carpetas):
    """Registros de pruebas hechas por personas. Un registro mal llenado detiene el programa: es la única evidencia física."""
    sal, mal = [], []
    for f in sorted(glob.glob(os.path.join(AP, "banco", "registros", "*.json"))):
        n = os.path.basename(f)
        try: r = json.loads(leer(f))
        except ValueError as e: mal.append("%s: no es JSON (%s)" % (n, e)); continue
        if r.get("placa") not in carpetas: mal.append(n + ": placa desconocida")
        if r.get("etapa") not in CON_REGISTRO: mal.append(n + ": etapa desconocida")
        if r.get("resultado") not in ("paso", "fallo", "parcial"): mal.append(n + ": resultado debe ser paso, fallo o parcial")
        for k in ("responsable", "unidad"):
            if not str(r.get(k, "")).strip(): mal.append("%s: falta %s" % (n, k))
        try:
            if datetime.date.fromisoformat(r.get("fecha", "")) > datetime.date.today() + datetime.timedelta(days=1): mal.append(n + ": fecha en el futuro")
        except ValueError: mal.append(n + ": fecha AAAA-MM-DD")
        ev = r.get("evidencia") or []
        if not ev: mal.append(n + ": falta la evidencia (foto, captura o informe)")
        mal += ["%s: no existe la evidencia %s" % (n, e) for e in ev if not os.path.isfile(os.path.join(AP, "banco", "registros", e))]
        for m in r.get("mediciones", []):
            if not all(str(m.get(k, "")).strip() for k in ("que", "valor", "unidad", "instrumento")): mal.append(n + ": cada medición lleva que, valor, unidad e instrumento")
        if r.get("resultado") == "paso" and any(m.get("cumple") is not True for m in r.get("mediciones", [])): mal.append(n + ": dice «paso» con mediciones que no cumplen")
        if r.get("resultado") == "paso" and r.get("etapa") == "banco" and not r.get("mediciones"): mal.append(n + ": una prueba de banco sin mediciones no cuenta")
        sal.append(dict(r, archivo=n))
    if mal: print("REGISTROS CON ERRORES:"); [print(" -", m) for m in mal]; sys.exit(1)
    return sal


def evaluar(p, regs, ens, kicad):
    c = os.path.join(AP, p["carpeta"]); falta = []; e = {}
    archivos = [os.path.join(c, "kicad", p["proyecto"] + x) for x in (".kicad_sch", ".kicad_pcb")] + [os.path.join(c, "LEEME.md")]
    e["diseno"] = all(os.path.exists(a) for a in archivos)
    if not e["diseno"]: falta.append("esquema, placa o LEEME")
    r = pcb_reglas(p, kicad); malos = [k for k, v in r.items() if v != 0]
    ped = pedido(p); caja = ens.get(p["carpeta"])
    if malos: falta.append("reglas de KiCad: " + ", ".join("%s=%s" % (k, r[k]) for k in malos))
    if not ped: falta.append("el pedido a JLCPCB tiene errores")
    e["software"] = not malos and ped
    for etapa in CON_REGISTRO:
        rs = sorted((x for x in regs if x["placa"] == p["carpeta"] and x["etapa"] == etapa), key=lambda x: (x["fecha"], x["archivo"]))
        e[etapa] = bool(rs) and rs[-1]["resultado"] == "paso"             # manda el último
        if rs and not e[etapa]: falta.append("%s: el último registro dice «%s»" % (dict(ETAPAS)[etapa], rs[-1]["resultado"]))
    n = 0
    for k, _ in ETAPAS:
        if not e[k]: break
        n += 1
    sig = ETAPAS[n][1] if n < len(ETAPAS) else "—"
    return {"carpeta": p["carpeta"], "nombre": p["nombre"], "linea": p["linea"], "etapa": n, "etapa_nombre": ETAPAS[n - 1][1] if n else "Idea", "sigue": sig, "red": p["red"], "reglas": r, "pedido_ok": ped,
            "caja": "3D comprobada" if caja else ("aparte" if p.get("caja") else "sin caja"), "guia_banco": p.get("guia_banco"), "relevada_por": p.get("relevada_por"), "falta": falta}


def md(f, kicad):
    nom = {x["carpeta"]: x["nombre"] for x in f}
    L = ["# Estado de cada placa", "", "> Generado por `python3 tools/estado.py` con la evidencia del repositorio. **No se edita a mano.** Qué pide cada etapa: [PROCESO.md](PROCESO.md).", "",
         "**%d placas · %d verificadas por software · %d probadas en banco · %d certificadas.**" % (len(f), sum(x["etapa"] >= 2 for x in f), sum(x["etapa"] >= 5 for x in f), sum(x["etapa"] >= 7 for x in f)), "",
         "| Placa | Línea | Etapa cumplida | Sigue | ERC / DRC / sin unir | Pedido | Caja | Guía de banco |", "|---|---|---|---|---|---|---|---|"]
    for x in f:
        r = x["reglas"]; v = lambda k: "?" if r[k] is None else str(r[k])
        L.append("| [%s](%s/LEEME.md)%s%s | %s | %d · %s | %s | %s / %s / %s | %s | %s | %s |" % (x["nombre"], x["carpeta"], " ⚡" if x["red"] else "", " (relevada por %s)" % nom[x["relevada_por"]] if x["relevada_por"] else "", x["linea"], x["etapa"], x["etapa_nombre"], x["sigue"],
                 v("erc"), v("drc"), v("sin_unir"), "sin errores" if x["pedido_ok"] else "con errores", x["caja"], "[sí](%s)" % x["guia_banco"] if x["guia_banco"] else "falta"))
    L += ["", "⚡ = toca la red de 127 V: su banco lo hace una persona competente.", ""]
    pend = [x for x in f if x["falta"]]
    if pend: L += ["## Lo que impide avanzar", ""] + ["- **%s:** %s." % (x["nombre"], "; ".join(x["falta"])) for x in pend] + [""]
    L += ["## Cómo leerlo", "", "- «Verificado por software» quiere decir que los archivos son coherentes entre sí. **No quiere decir que la placa funcione**: ninguna se ha fabricado mientras la columna no diga lo contrario.",
          "- De la etapa 3 en adelante se avanza con un registro en `banco/registros/` (copiar `banco/PLANTILLA.json`), con responsable, fecha, evidencia y mediciones con su instrumento.", ""]
    return "\n".join(L)


def web(f, html):
    """Tabla de la web entre las marcas ESTADO."""
    act = [x for x in f if not x["relevada_por"]]
    filas = "\n".join('          <tr><th scope="row">%s</th><td>%s</td><td><span class="etapa-b" aria-hidden="true">%s</span> %s</td><td>%s</td></tr>' % (
        x["nombre"], x["linea"], "".join('<i class="on"></i>' if i < x["etapa"] else "<i></i>" for i in range(len(ETAPAS))), x["etapa_nombre"], x["sigue"]) for x in act)
    return re.sub(r"(<!--ESTADO-->).*?(\s*<!--/ESTADO-->)", lambda m: m.group(1) + "\n" + filas + m.group(2), html, flags=re.S)


def main():
    kicad, rev = "--kicad" in sys.argv, "--revisar" in sys.argv
    placas = json.loads(leer(AP, "productos.json"))["placas"]
    sueltas = {os.path.basename(os.path.dirname(os.path.dirname(x))) for x in glob.glob(os.path.join(AP, "*", "kicad", "*.kicad_pcb"))} - {p["carpeta"] for p in placas}
    if sueltas: print("placas sin registrar en productos.json:", ", ".join(sorted(sueltas))); sys.exit(1)
    regs = registros({p["carpeta"] for p in placas})
    ens = {x["placa"] for x in json.loads(leer(AP, "accesorios", "ensambles.json") or '{"ensambles":[]}')["ensambles"]}; ens = {k: True for k in ens}
    with ThreadPoolExecutor(4) as ex: f = list(ex.map(lambda p: evaluar(p, regs, ens, kicad), placas))
    ruta = os.path.join(AP, "web", "ingenieria.html"); html = leer(ruta)   # la tienda (index.html) solo lee estado.js
    sal = {os.path.join(AP, "ESTADO.md"): md(f, kicad), os.path.join(AP, "estado.json"): json.dumps({"etapas": [n for _, n in ETAPAS], "placas": f}, ensure_ascii=False, indent=1) + "\n", ruta: web(f, html),
           os.path.join(AP, "web", "estado.js"): "/* Lo escribe tools/estado.py: no editar. Etapa de cada placa; la tienda la usa para no dejar poner en venta lo que no ha pasado sus pruebas. */\nwindow.AP_ETAPAS = %s;\n" % json.dumps({x["carpeta"]: x["etapa"] for x in f})}
    if rev:
        viejos = [os.path.relpath(k, REPO) for k, v in sal.items() if leer(k) != v]
        if viejos: print("ESTADO DESACTUALIZADO (correr python3 tools/estado.py):", ", ".join(viejos)); sys.exit(1)
    else:
        for k, v in sal.items():
            if leer(k) != v: open(k, "w", encoding="utf-8").write(v)
    malas = [x["nombre"] for x in f if x["etapa"] < 2]
    print("Estado%s: %d placas; %d en «Verificado por software» o más; %d probadas en banco" % (" (ERC y DRC repetidos ahora)" if kicad else "", len(f), sum(x["etapa"] >= 2 for x in f), sum(x["etapa"] >= 5 for x in f)))
    if malas: print("SIN VERIFICAR:", ", ".join(malas)); sys.exit(1)


if __name__ == "__main__":
    main()
