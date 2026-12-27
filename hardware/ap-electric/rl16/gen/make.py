"""AP Electric Industrial · AP Relé 16 rev A (CONCEPTO): 16 relés de contacto seco y 8 entradas para la cadena AP LINK.

Misma base que el AP Rack 16 (alimentación, ESP32-C3, USB-C, panel de LED, 8 entradas y AP LINK). Cambia el frente:
- 16 relés Hongfa HF46F/24-HS1 (7 mm de ancho, bobina de 24 V y 0.2 W, contacto normalmente abierto) en 8 parejas. Cada pareja comparte el común:
  bloque de 3 polos = NA impar, común, NA par.
- Bobinas con 3 x ULN2003A (diodo incluido) desde dos TCA9554 en 0x26 y 0x27 (así el programa lo distingue del Rack 16). Resistencia de 10 k a 0 V en cada
  entrada: relés apagados al arrancar, aunque el expansor tenga su resistencia interna a 3.3 V.
- Un supresor SMAJ33CA por contacto, contra la chispa de cargas con bobina en CC. Un LED por relé.
Se alimenta con 24 V CC (bobina de 24 V). Se anuncia como tipo 10 (16 salidas, 8 entradas).

NO está diseñada ni validada para tensión de red: contactos solo hasta 30 V, como la RL4. La red se manda con contactor.

    bash ../../tools/rutear_rapido.sh ap-electric/rl16 AP_RL16
"""
import os, sys, uuid, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import placa  # noqa: E402
_spec = importlib.util.spec_from_file_location("rack16_make", os.path.join(HERE, "..", "..", "rack16", "gen", "make.py"))
B = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(B)

PROJECT = "AP_RL16"
NS = uuid.UUID("b71f0c52-3e8a-4d19-9b46-0a5c7e2d8f13")
ROOT_UUID = "e25b8d10-6c4f-4a7e-8d93-1f3a5c7b9d20"
NREL = 16
_quitar = {"U6", "U7", "U10", "U11", "U12", "U13", "C19", "C20", "C21", "C22"} | {"J%d" % k for k in range(6, 14)}
for _p in ("Q", "DQ", "RD", "RL", "DL"):
    _quitar |= {"%s%d" % (_p, k) for k in range(1, 17)}
C_ = [c for c in B.C_BASE if c[0] not in _quitar]
C_ += [B.tca("U6", ("GND", "3V3", "3V3"), ["IN%d" % k for k in range(1, 9)], "0x26: P0-P7 = relés 1-8"),
       B.tca("U7", ("3V3", "3V3", "3V3"), ["IN%d" % k for k in range(9, 17)], "0x27: P0-P7 = relés 9-16")]
GRUPOS = [range(1, 7), range(7, 12), range(12, 17)]                    # relés que maneja cada ULN2003A
for n, g in enumerate(GRUPOS):
    p = {"8": "GND", "9": "V24"}
    for i in range(7):
        r = g[i] if i < len(g) else None
        p[str(1 + i)] = "IN%d" % r if r else "GND"; p[str(16 - i)] = "Q%d" % r if r else None
    C_.append(("U%d" % (10 + n), "ULN2003ADR", "Transistor_Array:ULN2003A", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm", p, "Bobinas de los relés %d a %d (diodos incluidos)" % (g[0], g[-1])))
for k in range(1, NREL + 1):
    b = (k + 1) // 2
    C_ += [
        ("K%d" % k, "HF46F/24-HS1", "Relay:Relay_SPST-NO", "LetreroLab:Relay_SPST_Hongfa_HF46F-G", {"A1": "V24", "A2": "Q%d" % k, "13": "CM%d" % b, "14": "R%d" % k},
         "Relé %d: Hongfa HF46F/24-HS1, bobina 24 V 0.2 W, contacto NA (5 A según la hoja; el límite de la placa está por medir)" % k),
        ("DA%d" % k, "SMAJ33CA", "Device:D_TVS", B.SMA, {"1": "R%d" % k, "2": "CM%d" % b}, "Relé %d: supresor bidireccional entre contactos (cargas de CC hasta 30 V)" % k),
        ("RD%d" % k, "10k", B.R, B.R06, {"1": "IN%d" % k, "2": "GND"}, "Relé %d apagado al arrancar" % k),
        ("RL%d" % k, "15k", B.R, B.R06, {"1": "V24", "2": "LA%d" % k}, "LED del relé %d" % k),
        ("DL%d" % k, "VERDE", "Device:LED", B.LED06, {"1": "Q%d" % k, "2": "LA%d" % k}, "Relé %d cerrado" % k)]
for b in range(1, 9):
    C_.append(("J%d" % (5 + b), "KF128-5.08-3P", "Connector:Screw_Terminal_01x03", B.KF3, {"1": "R%d" % (2 * b), "2": "CM%d" % b, "3": "R%d" % (2 * b - 1)},
               "Relés %d y %d: NA%d, común C%d, NA%d (contacto seco)" % (2 * b - 1, 2 * b, 2 * b - 1, b, 2 * b)))
_refs = [c[0] for c in C_]
assert len(_refs) == len(set(_refs)), "referencias repetidas: %s" % sorted({r for r in _refs if _refs.count(r) > 1})
W, H = B.W, B.H
RADIO_ESQUINA = B.RADIO_ESQUINA
HOLES = B.HOLES
PX = B.PX
XB = [38.92 + PX * i for i in range(8)]                 # eje de cada pareja
YK = 36.0                                               # patas de la bobina; contactos en YK - 11.5 (común) y YK - 18.5 (NA)
POS = {k: v for k, v in B.POS.items() if k in {c[0] for c in C_}}
POS.update({"U6": (44.0, 55.0, 0), "C15": (49.0, 55.0, 90), "U7": (100.0, 55.0, 0), "C16": (105.0, 55.0, 90)})
NETCLASS = {"Potencia": B.NETCLASS["Potencia"], "Media": (0.8, 0.2, ["V24", "V5"]), "Bobina": (0.3, 0.2, ["Q%d" % k for k in range(1, NREL + 1)]), "Bus": B.NETCLASS["Bus"],
            "Contacto": (2.0, 0.3, ["CM%d" % b for b in range(1, 9)] + ["R%d" % k for k in range(1, NREL + 1)])}
RUTEO_PROHIBIDO = [[(94.0, 99.1), (172.0, 99.1), (172.0, 100.2), (94.0, 100.2)]]            # que ninguna pista quede a milésimas del borde
PREVIAS = [("RS_RX", 88.0, 66.32), ("RS_RX", 91.49, 80.0)]
PRE = [("RS_RX", 0.25, [(72.095, 64.475), (72.095, 64.98), (73.24, 66.12), (74.85, 66.12), (75.05, 66.32), (88.0, 66.32)], "F"), ("RS_RX", 0.25, [(88.0, 66.32), (88.0, 76.51), (91.49, 80.0)], "B"),      # mismo camino que en la RL4
       ("RS_RX", 0.25, [(91.49, 80.0), (91.68, 79.81), (108.03, 79.81), (108.88, 78.97), (135.77, 78.97), (140.05, 83.25), (155.08, 83.25), (157.5, 85.67), (157.5, 86.75)], "F"),
       ("RSA", 0.25, [(85.062, 61.05), (85.062, 60.6), (85.9, 59.75), (88.7, 59.75), (90.537, 61.5), (90.537, 62.0)], "F"),      # protección y terminación del bus
       ("SW", 0.45, [(63.137, 75.05), (64.225, 75.05), (67.275, 72.0), (71.5, 76.0)], "F"),               # nodo del conmutador: corto y directo
       ("V24", 1.2, [(XB[0] - 1.9, 33.7), (XB[7] + 6.7, 33.7)], "B")]
for b, x in enumerate(XB):
    k, co = 2 * b + 1, "CM%d" % (b + 1)
    POS["J%d" % (6 + b)] = (x + 5.08, B.YT, 180)
    for s, kk, px in ((-1, k, x - 1.9), (1, k + 1, x + 6.7)):
        na = "R%d" % kk
        POS["K%d" % kk] = (px, YK, 270); POS["DA%d" % kk] = (x + 4.3 * s, 14.0, 0 if s < 0 else 180)
        POS["RL%d" % kk] = (px - 3.9, 40.2, 90); POS["DL%d" % kk] = (px - 0.9, 40.2, 90)
        PRE += [(na, 2.0, [(x + 5.08 * s, B.YT), (x + 5.08 * s, 10.0), (x + 6.3 * s, 11.4), (x + 6.3 * s, 14.0), (x + 6.3 * s, 15.5), (x + 6.3 * s + (1.9 if s < 0 else 0), 17.5), (px, 17.5)], "F"),
                (na, 2.0, [(x + 5.08 * s, B.YT), (x + 5.08 * s, 15.9), (px, 17.5)], "B"),
                ("V24", 1.2, [(px, 33.7), (px, YK)], "B")]
    PRE += [(co, 2.4, [(x, B.YT), (x, 14.0)], "F"), (co, 1.8, [(x - 2.3, 14.0), (x + 2.3, 14.0)], "F"), (co, 2.4, [(x + 2.3, 14.0), (x + 2.3, 24.5)], "F"),
            (co, 2.4, [(x, B.YT), (x, 12.0), (x + 2.3, 15.0), (x + 2.3, 24.5)], "B"), (co, 2.4, [(x - 1.9, 24.5), (x + 6.7, 24.5)], "F"), (co, 2.4, [(x - 1.9, 24.5), (x + 6.7, 24.5)], "B")]
XU = [58.0, 104.0, 147.0]
for n, g in enumerate(GRUPOS):
    POS["U%d" % (10 + n)] = (XU[n], 47.2, 90)
    for i, r in enumerate(g): POS["RD%d" % r] = (XU[n] + 7.4 + 2.0 * i, 47.2, 90)
for _t in ("TP9", "TP10"):
    POS[_t] = (POS[_t][0], 53.6, POS[_t][2])                                 # deja libre al ULN2003A de los relés 12 a 16
SIN_RELLENO = [[(30.4, 0.3), (168.4, 0.3), (168.4, 30.5), (30.4, 30.5)]]
SIN_COBRE = B.SIN_COBRE
LETREROS = True
SILK = [
    ("AP ELECTRIC  AP RELE 16  rev A", 125.0, 56.8, 1.2, "F"),
    ("SOLO HASTA 30 V - NO RED", 76.0, 56.8, 1.0, "F"),
    ("AP ELECTRIC AP RELE 16 rev A - CONCEPTO. 24 V CC (21.6-26.4 V). Contactos solo hasta 30 V, sin distancias de red. SENSE/A/B: solo AP LINK.", 88.0, 98.5, 0.8, "B"),
]
FLAGS = B.FLAGS
NOTES = [(115.0, 15.0, "AP Electric Industrial · AP Relé 16 rev A (CONCEPTO): 2 x TCA9554 (0x26, 0x27) -> 3 x ULN2003A -> 16 x HF46F/24-HS1 en parejas con común,\n"
                       "8 entradas de 12-30 V LTV-217 (TCA9554 0x22, 0x23 LED), SP3485 + 2 x JST XH4 (AP LINK), ESP32-C3. Alimentación 24 V. Sin red de CA.")]
TITLE = "AP Electric Industrial · AP Relé 16 rev A - 16 relés, 8 entradas, AP LINK (CONCEPTO)"
SUBTITLES = B.SUBTITLES
COMPANY = B.COMPANY
COSTURA = B.COSTURA
PAPER = "A3"
OCULTAR_REF = tuple("J%d" % k for k in range(1, 14)) + ("JL1", "JL2") + tuple("%s%d" % (p, k) for p in ("RL", "RD", "DL") for k in range(1, 17))

if __name__ == "__main__":
    if "--cajas" in sys.argv:
        placa.cajas(sys.modules[__name__])
    else:
        placa.main(sys.modules[__name__])
