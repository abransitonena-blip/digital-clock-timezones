"""AP Sense Pulso rev A (CONCEPTO): medidor de flujo de agua, sensor inductivo o contador, de 5 o 24 V, NPN o PNP.

JP1 cerrado (como sale si se pide así) = colector abierto / NPN / medidor de flujo de 3 hilos. JP1 abierto = PNP o salida que empuja.
Para contar rápido van en los puertos 1, 2 o 3 del módulo AP Sense 8; en los demás solo se lee si está activo.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "sense", "gen"))
from sense_comun import *  # noqa: E402,F403
P_ = [borna("J2", ["V24", "SIG", "GND"], "Sensor de 24 V: +, señal, 0 V"), borna("J3", ["V5", "GND"], "Alimentación de un sensor de 5 V (la señal va en J2)"),
      ("D2", "1N4148W", "Device:D", "Diode_SMD:D_SOD-123", {"1": "PU", "2": "V5"}, "Que 24 V no regresen al 5 V"), ("R2", "4.7k", R, R06, {"1": "PU", "2": "PUJ"}, "Resistencia para colector abierto"),
      ("JP1", "NPN", "Jumper:SolderJumper_2_Open", "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", {"1": "PUJ", "2": "SIG"}, "Cerrado = colector abierto (NPN)"),
      ("R3", "10k", R, R06, {"1": "SIG", "2": "SF"}, "Limita la corriente con 24 V (1.9 mA)"), ("R4", "100k", R, R06, {"1": "SF", "2": "GND"}, "Sin sensor = 0"), ("C3", "1nF", C, C06, {"1": "SF", "2": "GND"}, "Filtro (10 µs)"),
      ("D3", "BAT54S", "Diode:BAT54S", "Package_TO_SOT_SMD:SOT-23", {"1": "GND", "2": "V5", "3": "SF"}, "Recorta a 0-5 V"), ("D4", "SMAJ33CA", "Device:D_TVS", SMA, {"1": "SIG", "2": "GND"}, "Supresor de la señal"),
      ("U2", "74HC14D", "74xx:74HC14", SOIC14, {"1": "SF", "2": "INV", "3": "GND", "4": None, "5": "GND", "6": None, "9": "GND", "8": None, "11": "GND", "10": None, "13": "GND", "12": None, "7": "GND", "14": "V5"}, "Entrada con histéresis"),
      ("C4", "100nF", C, C06, {"1": "V5", "2": "GND"}, "Desacoplo"), ("R5", "4.7k", R, R06, {"1": "INV", "2": "BT"}, "Base"),
      ("Q1", "MMBT3904", "Transistor_BJT:Q_NPN_BEC", "Package_TO_SOT_SMD:SOT-23", {"1": "BT", "2": "GND", "3": "PUL"}, "PULSO en colector abierto"),
      ("R6", "2.2k", R, R06, {"1": "INV", "2": "LS"}, "LED"), ("D5", "AMARILLO", "Device:LED", LED06, {"1": "GND", "2": "LS"}, "Señal en 0")]
Q_ = {"J2": (22.66, 6.4, 180), "J3": (37.08, 6.4, 180), "D4": (12.0, 15.0, 0), "D2": (22.0, 15.0, 0), "R2": (26.5, 15.0, 0), "JP1": (31.5, 15.0, 0), "R3": (9.0, 20.0, 90), "R4": (11.5, 20.0, 90), "C3": (14.0, 20.0, 90),
      "D3": (18.0, 20.5, 90), "U2": (28.0, 22.6, 0), "C4": (34.0, 21.0, 90), "R5": (38.0, 21.0, 90), "Q1": (42.5, 21.0, 0), "R6": (38.0, 26.5, 90), "D5": (41.0, 26.5, 90)}
armar(globals(), "AP_SENSE_PULSO", "PULSO", "JP1 cerrado = NPN o medidor de flujo. Abierto = PNP.", P_, Q_, usa_pul=True, usa_24=True)

if __name__ == "__main__":
    placa.cajas(sys.modules[__name__]) if "--cajas" in sys.argv else placa.main(sys.modules[__name__])
