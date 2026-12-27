"""AP Sense Corriente rev A (CONCEPTO): pinza de corriente alterna con salida de 1 V (tipo SCT-013-030: 30 A = 1 V), para ver si un motor trabaja y cuánto consume.

La pinza abraza UN cable con su aislamiento: a esta tarjeta no llega la red. SOLO pinzas con salida en VOLTS (resistencia interna): una pinza con salida en
corriente, abierta, da voltajes peligrosos. ADS1115 en modo diferencial a 860 muestras por segundo; el programa calcula el valor eficaz.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "sense", "gen"))
from sense_comun import *  # noqa: E402,F403
P_ = [borna("J2", ["CT1", "VMED", "GND"], "Pinza (2 hilos) y malla"), ("R2", "10k", R, R06, {"1": "V5", "2": "VMED"}, "Punto medio"), ("R3", "10k", R, R06, {"1": "VMED", "2": "GND"}, "Punto medio"),
      ("C3", "10uF", C, C08, {"1": "VMED", "2": "GND"}, "Punto medio firme"), ("D2", "SMAJ5.0CA", "Device:D_TVS", SMA, {"1": "CT1", "2": "VMED"}, "Supresor de la pinza"),
      ("R4", "1k", R, R06, {"1": "CT1", "2": "AP"}, "Filtro"), ("C4", "10nF", C, C06, {"1": "AP", "2": "VMED"}, "Filtro"),
      ads("U2", ("AP", "VMED", "GND", "GND"), "ADS1115 en 0x48, canal 0 contra canal 1"), ("C5", "100nF", C, C06, {"1": "V5", "2": "GND"}, "Desacoplo")]
Q_ = {"J2": (30.08, 6.4, 180), "D2": (27.0, 15.0, 0), "R2": (32.0, 15.0, 90), "R3": (34.5, 15.0, 90), "C3": (32.0, 20.0, 90), "R4": (17.0, 20.0, 90), "C4": (20.0, 20.0, 90), "U2": (25.0, 22.5, 0), "C5": (29.1, 22.5, 90)}
armar(globals(), "AP_SENSE_CORRIENTE", "CORRIENTE", "SOLO pinza con salida de 1 V. La red no llega aqui.", P_, Q_, PRE=[("V5", 0.25, [(27.15, 22.5), (28.325, 22.5), (29.1, 23.275)], "F")])

if __name__ == "__main__":
    placa.cajas(sys.modules[__name__]) if "--cajas" in sys.argv else placa.main(sys.modules[__name__])
