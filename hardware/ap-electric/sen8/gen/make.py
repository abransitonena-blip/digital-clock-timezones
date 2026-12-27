"""AP Electric Industrial · AP Sense 8 rev A (CONCEPTO): 8 puertos para las tarjetas de sensor AP Sense, en la cadena AP LINK.

Misma base que el AP Rack 16 (alimentación 12-30 V, ESP32-C3, USB-C, panel de LED, AP LINK). Cambia el frente:
- 8 puertos AP SENSE (JST XH de 6 patas: 24 V, 5 V, 0 V, SDA, SCL, PULSO). Cada puerto tiene su propia rama I2C con un TCA9548A en 0x71 (0x70 no: es la
  dirección general del PCA9685 del LED8 y del AO4): por eso se pueden poner 8 tarjetas iguales sin cambiar direcciones.
- Las ramas trabajan a 5 V (resistencias de 4.7 k) y el ESP32 a 3.3 V: el TCA9548A separa los niveles.
- Cada puerto lleva su rearmable de 100 mA en 24 V y otro en 5 V, y un supresor de 5 líneas: una tarjeta en corto no tumba a las demás.
- PULSO de los puertos 1, 2 y 3 va también directo al ESP32 (IO7, IO20, IO21) para contar rápido; los 8 se leen como entradas en el TCA9554 0x22.
Se anuncia como tipo 11 (0 salidas, 8 entradas, 8 analógicas). Cada analógica va de 0 a 10 000 = 0 a 100 % del alcance guardado en la tarjeta. No aislado.

    FR=/tmp/claude-0/fr/fr2.0.1.jar bash ../../tools/rutear_rapido.sh ap-electric/sen8 AP_SEN8
"""
import os, sys, uuid, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import placa  # noqa: E402
_spec = importlib.util.spec_from_file_location("rack16_make", os.path.join(HERE, "..", "..", "rack16", "gen", "make.py"))
B = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(B)

PROJECT = "AP_SEN8"
NS = uuid.UUID("3e8d5a71-9c24-4f60-b1d7-6a0f8c2e4b95")
ROOT_UUID = "f47c1a92-0b3d-4e58-9a6c-2d5e7f8091b3"
XH6 = "Connector_JST:JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical"
_quitar = {"U6", "U7", "C16"} | {"U%d" % k for k in range(10, 14)} | {"C%d" % k for k in range(19, 23)} | {"J%d" % k for k in range(3, 14)}
for _p in ("Q", "DQ", "RD", "RL", "DL"): _quitar |= {"%s%d" % (_p, k) for k in range(1, 17)}
for _p in ("RA", "RC", "LI", "RS", "DI", "OK", "RQ"): _quitar |= {"%s%d" % (_p, k) for k in range(1, 9)}
C_ = []
for c in B.C_BASE:
    if c[0] in _quitar: continue
    if c[0] == "U3":
        p = dict(c[4]); p.update({"6": "E1", "11": "E2", "12": "E3"})
        c = c[:4] + (p, c[5] + ", IO7/IO20/IO21 = PULSO de los puertos 1, 2 y 3")
    C_.append(c)
_sel = {"1": "3V3", "2": "GND", "3": "3V3", "12": "GND", "21": "GND", "22": "SCL", "23": "SDA", "24": "3V3"}
for k, (d, s) in enumerate([("4", "5"), ("6", "7"), ("8", "9"), ("10", "11"), ("13", "14"), ("15", "16"), ("17", "18"), ("19", "20")], 1):
    _sel[d], _sel[s] = "SD%d" % k, "SC%d" % k
C_.append(("U6", "TCA9548APWR", "Interface_Expansion:TCA9548APWR", "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm", _sel, "Selector I2C 0x71: una rama por puerto"))
for k in range(1, 9):
    C_ += [("J%d" % (2 + k), "AP SENSE", "Connector_Generic:Conn_01x06", XH6, {"1": "P%dV" % k, "2": "P%d5" % k, "3": "GND", "4": "SD%d" % k, "5": "SC%d" % k, "6": "PU%d" % k},
            "Puerto %d: 1 = 24 V, 2 = 5 V, 3 = 0 V, 4 = SDA, 5 = SCL, 6 = PULSO" % k),
           ("FA%d" % k, "nSMD010", "Device:Polyfuse", "Fuse:Fuse_1206_3216Metric", {"1": "V24", "2": "P%dV" % k}, "Puerto %d: rearmable de 24 V" % k),
           ("FB%d" % k, "nSMD010", "Device:Polyfuse", "Fuse:Fuse_1206_3216Metric", {"1": "V5", "2": "P%d5" % k}, "Puerto %d: rearmable de 5 V" % k),
           ("DS%d" % k, "SMF05C", "Connector_Generic:Conn_01x06", "Package_TO_SOT_SMD:SOT-363_SC-70-6", {"1": "SD%d" % k, "2": "GND", "3": "SC%d" % k, "4": "PU%d" % k, "5": None, "6": "P%d5" % k}, "Puerto %d: supresor" % k),
           ("RX%d" % k, "4.7k", B.R, B.R06, {"1": "V5", "2": "SD%d" % k}, "Rama %d" % k), ("RY%d" % k, "4.7k", B.R, B.R06, {"1": "V5", "2": "SC%d" % k}, "Rama %d" % k),
           ("RZ%d" % k, "4.7k", B.R, B.R06, {"1": "3V3", "2": "PU%d" % k}, "PULSO %d en reposo = 1" % k), ("RW%d" % k, "1k", B.R, B.R06, {"1": "PU%d" % k, "2": "E%d" % k}, "Serie de PULSO %d" % k)]
_refs = [c[0] for c in C_]
assert len(_refs) == len(set(_refs)), "referencias repetidas"
W, H = B.W, B.H
RADIO_ESQUINA = B.RADIO_ESQUINA
HOLES = B.HOLES
POS = {k: v for k, v in B.POS.items() if k in set(_refs)}
POS.update({"U6": (90.0, 40.0, 90), "C15": (96.5, 40.0, 90)})
PX = 20.6
for k in range(1, 9):
    if k <= 6:
        xc = 47.0 + PX * (k - 1)
        POS["J%d" % (2 + k)] = (xc + 6.25, 5.6, 180); s = 1
        y1, y2, y3 = 13.4, 17.0, 22.0
    else:
        xc = 19.0 + 20.6 * (k - 7)
        POS["J%d" % (2 + k)] = (xc - 6.25, 94.8, 0)
        y1, y2, y3 = 87.0, 83.4, 78.4
    z = 1 if k <= 6 else -1                                                  # los rearmables, del lado de las patas de 24 V y 5 V
    POS.update({"FA%d" % k: (xc + 6.6 * z, y1, 90 - 90 * z), "FB%d" % k: (xc + 6.6 * z, y2, 90 - 90 * z), "DS%d" % k: (xc - 1.0, y1 + (0.4 if k <= 6 else -0.4), 90), "RX%d" % k: (xc - 5.0 * z, y3, 90), "RY%d" % k: (xc - 2.0 * z, y3, 90),
                "RZ%d" % k: (xc + 1.0 * z, y3, 90), "RW%d" % k: (xc + 4.0 * z, y3, 90)})
NETCLASS = {"Potencia": B.NETCLASS["Potencia"], "Media": (0.8, 0.2, ["V24", "V5"]), "Puerto": (0.5, 0.2, ["P%dV" % k for k in range(1, 9)] + ["P%d5" % k for k in range(1, 9)]), "Bus": B.NETCLASS["Bus"]}
PRE = [("USB_DP", 0.25, [(132.137, 82.95), (133.9, 82.95)], "F"), ("USB_DP", 0.25, [(133.9, 82.95), (139.85, 88.9), (156.0, 88.9)], "B"), ("USB_DP", 0.25, [(156.0, 88.9), (156.0, 86.75)], "F"),      # el par USB al ESP32
       ("VBUS", 0.25, [(132.137, 82.0), (135.0, 82.0)], "F")]
PREVIAS = [("USB_DP", 133.9, 82.95), ("USB_DP", 156.0, 88.9)]
SIN_COBRE = B.SIN_COBRE
RUTEO_PROHIBIDO = [[(60.0, 99.1), (163.0, 99.1), (163.0, 100.2), (60.0, 100.2)]]            # que ninguna pista quede a milésimas del borde
LETREROS = True
SILK = [("AP ELECTRIC  AP SENSE 8  rev A", 125.0, 56.8, 1.3, "F")] + \
       [("P%d" % k, 47.0 + PX * (k - 1) - 5.6, 14.0, 1.3, "F") for k in range(1, 7)] + [("P%d" % k, 19.0 + 20.6 * (k - 7) + 5.4, 87.0, 1.3, "F") for k in (7, 8)] + \
       [("AP ELECTRIC AP SENSE 8 rev A - CONCEPTO. 12-30 V CC. Puertos de 6 patas: solo tarjetas AP SENSE (cable de hasta 1 m). SENSE/A/B: solo AP LINK.", 88.0, 98.5, 0.8, "B")]
FLAGS = [f for f in B.FLAGS if f[0] != "COMI"]
NOTES = [(115.0, 15.0, "AP Electric Industrial · AP Sense 8 rev A (CONCEPTO): TCA9548A (0x71) con 8 ramas I2C a 5 V, 8 puertos JST XH6 con rearmables y supresor,\n"
                       "PULSO en TCA9554 0x22 (y los tres primeros directo al ESP32-C3), SP3485 + 2 x JST XH4 (AP LINK). Sin red de CA.")]
TITLE = "AP Electric Industrial · AP Sense 8 rev A - 8 puertos de sensor, AP LINK (CONCEPTO)"
SUBTITLES = B.SUBTITLES
COMPANY = B.COMPANY
COSTURA = B.COSTURA
PAPER = "A3"
OCULTAR_REF = tuple("J%d" % k for k in range(1, 11)) + ("JL1", "JL2")

if __name__ == "__main__":
    if "--cajas" in sys.argv:
        placa.cajas(sys.modules[__name__])
    else:
        placa.main(sys.modules[__name__])
