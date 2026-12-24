"""AP Electric Industrial · AP Rack RL4 rev B (CONCEPTO): módulo de 4 relés con contacto conmutado (NA, común, NC) para la cadena AP LINK.

Es la placa AP Rack 16 con 4 de sus salidas protegidas (NCV8406A) manejando la bobina de un relé Omron G2RL-1-E DC24 cada una (diodo de bobina SS14 y LED de
bobina como en el Rack 16) y un bloque de 3 polos por relé: normalmente abierto, común y normalmente cerrado. Cada contacto lleva un supresor SMAJ33CA contra la
chispa de las cargas con bobina en CC. La rev A solo sacaba común y NA. Los agujeros aceptan también el relé G2RL-1A-E (solo NA) si falta el otro. Se alimenta con 24 V CC (la bobina es de 24 V: 21.6 a 26.4 V). Conserva las
8 entradas de 12-30 V, el panel de LED y el enlace AP LINK. Se anuncia en la cadena como tipo 5 (4 salidas, 8 entradas).

NO está diseñada ni validada para tensión de red: los contactos del relé tienen la clasificación de la hoja del fabricante, pero la placa no cumple distancias de
aislamiento de red. Úsala solo con cargas de hasta 30 V (igual que el piloto del 7R Tour).

    bash ../../tools/rutear_rapido.sh ap-electric/rl4 AP_RL4
"""
import os, sys, uuid, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import placa  # noqa: E402
_spec = importlib.util.spec_from_file_location("rack16_make", os.path.join(HERE, "..", "..", "rack16", "gen", "make.py"))
B = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(B)

PROJECT = "AP_RL4"
NS = uuid.UUID("a3c81e56-92d4-4b07-8e1f-5d0b7c2a9e63")
ROOT_UUID = "c4e6a8b0-1d3f-4e5a-9c7b-2f4d6a8c0e51"
NREL = 4
_quitar = {"U7", "C16", "U11", "U12", "U13", "C20", "C21", "C22"} | {"J%d" % k for k in range(6, 14)}
for _p in ("Q", "DQ", "RD", "RL", "DL"):
    _quitar |= {"%s%d" % (_p, k) for k in range(NREL + 1, 17)}
C_ = [c for c in B.C_BASE if c[0] not in _quitar]
# U6 (TCA9554 0x20): solo P0-P3 se usan (compuertas 1-4)
C_ = [B.tca("U6", ("GND", "GND", "GND"), ["IN1", "IN2", "IN3", "IN4", None, None, None, None], "0x20: P0-P3 = compuertas de las salidas 1-4 (los relés)") if c[0] == "U6" else c for c in C_]
for k in range(1, NREL + 1):
    C_ += [
        ("K%d" % k, "G2RL-1-E DC24", "Relay:Relay_SPDT", "Relay_THT:Relay_SPDT_Omron_G2RL-1-E",
         {"A1": "V24", "A2": "Q%d" % k, "11": "C%d" % k, "14": "NA%d" % k, "12": "NC%d" % k},
         "Relé %d: Omron G2RL-1-E 24 V, 1.44 kOhm (contacto 16 A 24 VCC resistivo según la hoja; el límite de la placa está por medir)" % k),
        ("J%d" % (5 + k), "KF128-5.08-3P", "Connector:Screw_Terminal_01x03", B.KF3, {"1": "NC%d" % k, "2": "C%d" % k, "3": "NA%d" % k},
         "Relé %d: NA = normalmente abierto, C = común, NC = normalmente cerrado (contacto seco)" % k),
        ("DA%d" % k, "SMAJ33CA", "Device:D_TVS", B.SMA, {"1": "NA%d" % k, "2": "C%d" % k}, "Relé %d: supresor bidireccional entre NA y común (cargas CC con bobina, hasta 30 V)" % k),
        ("DC%d" % k, "SMAJ33CA", "Device:D_TVS", B.SMA, {"1": "C%d" % k, "2": "NC%d" % k}, "Relé %d: supresor bidireccional entre NC y común" % k),
    ]
_refs = [c[0] for c in C_]
assert len(_refs) == len(set(_refs)), "referencias repetidas: %s" % sorted({r for r in _refs if _refs.count(r) > 1})
W, H = B.W, B.H
RADIO_ESQUINA = B.RADIO_ESQUINA
HOLES = B.HOLES
PX = B.PX
X0 = B.X0
XC = [40.0 + 17.0 * k for k in range(NREL)]          # eje de cada relé
YB = 46.5                                             # patas de la bobina; contactos: NC en y = 31.5, común en 26.5, NA en 21.5
POS = {k: v for k, v in B.POS.items() if k in {c[0] for c in C_}}
for k, xc in enumerate(XC, start=1):
    POS["K%d" % k] = (xc + 3.75, YB, 180); POS["J%d" % (5 + k)] = (xc + 5.08, B.YT, 180)
    POS["DA%d" % k] = (xc - 2.54, 14.1, 0); POS["DC%d" % k] = (xc + 2.54, 17.7, 0)
# etapas de las bobinas: bloque en la parte superior derecha, libre
XQ = [124.0 + 11.0 * k for k in range(NREL)]
for k, xc in enumerate(XQ, start=1):
    POS.update({"Q%d" % k: (xc, 31.5, 90), "DQ%d" % k: (xc - 1.9, 21.5, 270), "RD%d" % k: (xc, 39.0, 90),
                "RL%d" % k: (xc + 2.3, 20.5, 90), "DL%d" % k: (xc + 2.3, 24.0, 90)})
POS["U10"] = (114.0, 47.0, 90); POS["C19"] = (120.5, 47.0, 90)
NETCLASS = {"Potencia": B.NETCLASS["Potencia"], "Media": (0.8, 0.2, ["V24", "V5"] + ["Q%d" % k for k in range(1, NREL + 1)]), "Bus": B.NETCLASS["Bus"],
            "Contacto": (2.0, 0.3, ["%s%d" % (n, k) for n in ("C", "NA", "NC") for k in range(1, NREL + 1)])}
PRE = []
for k, xc in enumerate(XC, start=1):
    na, co, nc = "NA%d" % k, "C%d" % k, "NC%d" % k
    PRE += [
        (na, 2.0, [(xc + 3.75, 21.5), (xc - 3.75, 21.5)], "F"),                                     # une las dos patas de NA
        (na, 2.0, [(xc - 3.75, 21.5), (xc - 5.08, 19.5), (xc - 5.08, 7.0)], "F"), (na, 2.0, [(xc - 3.75, 21.5), (xc - 5.08, 19.5), (xc - 5.08, 7.0)], "B"),
        (co, 2.0, [(xc - 3.75, 26.5), (xc + 3.75, 26.5)], "F"), (co, 2.0, [(xc - 3.75, 26.5), (xc + 3.75, 26.5)], "B"),
        (co, 3.0, [(xc, 26.5), (xc, 7.0)], "B"),                                                     # tronco del común por abajo
        (co, 2.0, [(xc, 17.7), (xc, 7.0)], "F"),                                                     # alimenta los dos supresores
        (nc, 2.0, [(xc - 3.75, 31.5), (xc + 7.3, 31.5), (xc + 7.3, 10.0), (xc + 5.08, 7.8), (xc + 5.08, 7.0)], "F"),
        (nc, 2.0, [(xc - 3.75, 31.5), (xc + 7.3, 31.5), (xc + 7.3, 10.0), (xc + 5.08, 7.8), (xc + 5.08, 7.0)], "B"),
        (nc, 2.0, [(xc + 7.3, 17.7), (xc + 4.54, 17.7)], "F"),
    ]
SIN_RELLENO = [[(32.0, 0.3), (101.0, 0.3), (101.0, 34.0), (32.0, 34.0)]]
SIN_COBRE = B.SIN_COBRE
LETREROS = True                                       # los de los bornes salen del circuito (tools/letreros.py)
SILK = [
    ("AP ELECTRIC INDUSTRIAL  AP RACK RL4  rev B", 68.0, 52.0, 1.2, "F"),
    *[("R%d" % k, xc, 34.8, 1.2, "F") for k, xc in enumerate(XC, 1)],
    ("SOLO HASTA 30 V - NO RED", 118.0, 8.0, 1.0, "F"),
    ("AP ELECTRIC AP RACK RL4 rev B - CONCEPTO. 24 V CC (21.6-26.4 V). Contactos solo hasta 30 V, sin distancias de red. SENSE/A/B: solo AP LINK.", 88.0, 98.5, 0.8, "B"),
]
FLAGS = B.FLAGS
NOTES = [(115.0, 15.0, "AP Electric Industrial · AP Rack RL4 rev B (CONCEPTO): TCA9554 (0x20) -> 74HCT125 -> 4 x NCV8406A -> 4 x relé G2RL-1-E DC24 (conmutado),\n"
                       "8 entradas de 12-30 V LTV-217 (TCA9554 0x22, 0x23 LED), SP3485 + 2 x JST XH4 (AP LINK), ESP32-C3. Alimentación 24 V. Sin red de CA.")]
TITLE = "AP Electric Industrial · AP Rack RL4 rev B - 4 relés de contacto seco, 8 entradas, AP LINK (CONCEPTO)"
SUBTITLES = B.SUBTITLES
COMPANY = B.COMPANY
COSTURA = B.COSTURA
PAPER = "A3"
OCULTAR_REF = tuple("J%d" % k for k in range(1, 10)) + tuple(["JL1", "JL2"] + ["RL%d" % k for k in range(1, 5)] + ["RD%d" % k for k in range(1, 5)])

if __name__ == "__main__":
    if "--cajas" in sys.argv:
        placa.cajas(sys.modules[__name__])
    else:
        placa.main(sys.modules[__name__])
