"""AP Sense Agua rev A (CONCEPTO): 4 electrodos y un común para saber por dónde va el agua (nivel por pasos o fuga).

Corriente ALTERNA en el electrodo (oscilador de ~1 kHz con 74HC14 y condensadores en serie): con continua el electrodo se corroe.
Seco: la señal llega completa (~4.5 V tras el rectificador). Mojado: el agua la baja. Un ADS1115 lee los 4 canales; el umbral es del programa.
Solo agua que conduzca (llave, pozo, cisterna). No sirve para agua destilada, aceite ni combustible, y no es apta para atmósferas explosivas.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "sense", "gen"))
from sense_comun import *  # noqa: E402,F403
P_ = [borna("J2", ["E1", "E2", "E3"], "Electrodos 1 (abajo) a 3"), borna("J3", ["E4", "COMA"], "Electrodo 4 (arriba) y común"),
      ("U2", "74HC14D", "74xx:74HC14", SOIC14, {"1": "OSC", "2": "OA", "3": "OA", "4": "OB", "5": "OA", "6": "OC", "9": "GND", "8": None, "11": "GND", "10": None, "13": "GND", "12": None, "7": "GND", "14": "V5"},
       "Oscilador de ~1 kHz y dos salidas de empuje"),
      ("C3", "100nF", C, C06, {"1": "V5", "2": "GND"}, "Desacoplo del 74HC14"),
      ("R2", "10k", R, R06, {"1": "OA", "2": "OSC"}, "Oscilador"), ("C4", "100nF", C, C06, {"1": "OSC", "2": "GND"}, "Oscilador: ~1 kHz (sin medir)"),
      ads("U3", ("V1", "V2", "V3", "V4"), "ADS1115 en 0x48: amplitud de los 4 electrodos"), ("C5", "100nF", C, C06, {"1": "V5", "2": "GND"}, "Desacoplo del ADS1115"),
      ("C6", "1uF", C, C06, {"1": "COMA", "2": "GND"}, "Común sin corriente continua"), ("D6", "SMAJ5.0CA", "Device:D_TVS", SMA, {"1": "COMA", "2": "GND"}, "Supresor del común")]
Q_ = {"J2": (37.16, 6.4, 180), "J3": (17.58, 6.4, 180), "U2": (10.0, 25.6, 0), "C3": (15.5, 25.6, 90), "R2": (4.0, 24.0, 90), "C4": (4.0, 28.0, 90), "U3": (26.5, 35.5, 0), "C5": (30.6, 35.5, 90),
      "C6": (4.0, 18.0, 90), "D6": (9.0, 14.6, 0)}
for k in range(1, 5):
    x = 42.6 - 8.4 * (k - 1)                                                # E1 queda a la derecha: visto desde las bornas se lee 1, 2, 3, 4, COM
    P_ += [("R1%d" % k, "10k", R, R06, {"1": "OB" if k < 3 else "OC", "2": "N%d" % k}, "Electrodo %d: resistencia de medida" % k), ("C1%d" % k, "1uF", C, C06, {"1": "N%d" % k, "2": "E%d" % k}, "Electrodo %d sin continua" % k),
           ("D2%d" % k, "SMAJ5.0CA", "Device:D_TVS", SMA, {"1": "E%d" % k, "2": "GND"}, "Supresor del electrodo %d" % k), ("C2%d" % k, "100nF", C, C06, {"1": "E%d" % k, "2": "K%d" % k}, "Al rectificador"),
           ("D3%d" % k, "BAT54S", "Diode:BAT54S", "Package_TO_SOT_SMD:SOT-23", {"1": "GND", "2": "V%d" % k, "3": "K%d" % k}, "Rectificador de amplitud"),
           ("C3%d" % k, "100nF", C, C06, {"1": "V%d" % k, "2": "GND"}, "Filtro"), ("R3%d" % k, "470k", R, R06, {"1": "V%d" % k, "2": "GND"}, "Descarga del filtro (47 ms)")]
    Q_.update({"D2%d" % k: (x, 14.6, 0)})
    x2 = 37.2 - 5.4 * (k - 1)
    Q_.update({"R1%d" % k: (x2 - 1.2, 18.6, 90), "C1%d" % k: (x2 + 1.2, 18.6, 90), "C2%d" % k: (x2 - 1.2, 22.2, 90), "D3%d" % k: (x2 - 0.2, 26.4, 90) , "C3%d" % k: (x2 + 1.2, 22.2, 90), "R3%d" % k: (18.4 + 3.6 * (5 - k), 40.2, 0)})
armar(globals(), "AP_SENSE_AGUA", "AGUA", "Solo agua que conduzca. No apta para combustible.", P_, Q_, BANDERAS=[], PRE=[("V5", 0.25, [(28.65, 35.5), (29.825, 35.5), (30.6, 36.275)], "F")])

if __name__ == "__main__":
    placa.cajas(sys.modules[__name__]) if "--cajas" in sys.argv else placa.main(sys.modules[__name__])
