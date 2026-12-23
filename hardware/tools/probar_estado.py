#!/usr/bin/env python3
"""Prueba de tools/estado.py: nadie puede «avanzar» una placa con un registro incompleto, saltándose una etapa o con una prueba fallida."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estado as E

P = {"carpeta": "home_cerebro", "proyecto": "AP_HOME_CEREBRO", "nombre": "x", "linea": "Home", "red": False}
OK = {"placa": "home_cerebro", "etapa": "revision", "fecha": "2026-01-02", "responsable": "prueba", "unidad": "diseño", "resultado": "paso", "evidencia": ["f.txt"]}
MED = [{"que": "3V3", "valor": 3.3, "unidad": "V", "instrumento": "multímetro", "cumple": True}]
ap = E.AP; fallas = []


def con(regs):
    """Etapa que resulta con esos registros, o None si el programa los rechaza."""
    with tempfile.TemporaryDirectory() as d:
        r = os.path.join(d, "banco", "registros"); os.makedirs(r); open(os.path.join(r, "f.txt"), "w").close()
        for i, x in enumerate(regs): json.dump(x, open(os.path.join(r, "%02d.json" % i), "w"))
        E.AP = d; so = sys.stdout; sys.stdout = open(os.devnull, "w")
        try: g = E.registros({"home_cerebro"})
        except SystemExit: g = None
        finally: sys.stdout.close(); sys.stdout = so; E.AP = ap
        return None if g is None else E.evaluar(P, g, {}, False)["etapa"]


def ok(c, m): fallas.append(m) if not c else None


ped, ban = dict(OK, etapa="pedido"), dict(OK, etapa="banco", mediciones=MED)
ok(con([]) == 2, "sin registros debe quedar en 2")
ok(con([OK]) == 3, "revisión válida: 3")
ok(con([ped, ban]) == 2, "no se puede saltar la revisión")
ok(con([OK, ped, ban]) == 5, "cadena completa: 5")
ok(con([OK, ped, ban, dict(ban, fecha="2026-02-01", resultado="fallo")]) == 4, "una falla posterior regresa la placa")
ok(con([dict(OK, evidencia=[])]) is None, "sin evidencia se rechaza")
ok(con([dict(OK, evidencia=["no.jpg"])]) is None, "evidencia inexistente se rechaza")
ok(con([dict(OK, responsable=" ")]) is None, "sin responsable se rechaza")
ok(con([dict(OK, fecha="2999-01-01")]) is None, "fecha futura se rechaza")
ok(con([dict(ban, mediciones=[])]) is None, "banco sin mediciones se rechaza")
ok(con([dict(ban, mediciones=[dict(MED[0], cumple=False)])]) is None, "«paso» con medición que no cumple se rechaza")
ok(con([dict(ban, mediciones=[dict(MED[0], instrumento="")])]) is None, "medición sin instrumento se rechaza")
if fallas: print("FALLAS en estado.py:"); [print(" -", f) for f in fallas]; sys.exit(1)
print("estado.py: 12 pruebas de las reglas de avance, bien")
