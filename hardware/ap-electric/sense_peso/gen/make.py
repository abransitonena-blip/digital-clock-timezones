"""AP Sense Peso rev A (CONCEPTO): una celda de carga de 4 hilos (peso o fuerza) con NAU7802 de 24 bits.

La celda se alimenta con los 3.3 V del propio convertidor (REFP = AVDD: medida relativa, no depende del valor exacto). El regulador interno garantiza 10 mA:
una celda de 350 ohm (9.4 mA) o varias de 1 kohm. Cero y escala se calibran con un peso conocido y se guardan en la memoria de la tarjeta.
No es una báscula legal para vender ni un limitador de carga de seguridad.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "sense", "gen"))
from sense_comun import *  # noqa: E402,F403
P_ = [borna("J2", ["AVDD", "SP", "SN"], "Celda: E+, S+, S-"), borna("J3", ["GND", "GND"], "Celda: E- y malla"),
      nau("U2", "FN", "FP", "CF", "CG", "Convertidor de 24 bits (0x2A)"), ("C3", "100nF", C, C06, {"1": "V5", "2": "GND"}, "Desacoplo digital"), ("C4", "1uF", C, C06, {"1": "AVDD", "2": "GND"}, "Salida del regulador interno"),
      ("C5", "100nF", C, C06, {"1": "VBG", "2": "GND"}, "Referencia interna"), ("C6", "330pF", C, C06, {"1": "CF", "2": "CG"}, "Filtro del amplificador (hoja de datos, 3.3 V)"),
      ("R2", "100", R, R06, {"1": "SP", "2": "FP"}, "Filtro de S+"), ("R3", "100", R, R06, {"1": "SN", "2": "FN"}, "Filtro de S-"), ("C7", "100nF", C, C06, {"1": "FP", "2": "FN"}, "Filtro diferencial")]
Q_ = {"J2": (22.66, 6.4, 180), "J3": (37.08, 6.4, 180), "U2": (25.0, 22.0, 0), "C3": (31.0, 21.0, 90), "C4": (31.0, 17.0, 90), "C5": (18.0, 25.0, 90), "C6": (15.0, 23.0, 90), "R2": (18.0, 16.0, 90), "R3": (14.0, 16.0, 90), "C7": (18.0, 20.5, 90)}
armar(globals(), "AP_SENSE_PESO", "PESO", "No apta para venta por peso ni limite de carga.", P_, Q_, BANDERAS=["AVDD"])

if __name__ == "__main__":
    placa.cajas(sys.modules[__name__]) if "--cajas" in sys.argv else placa.main(sys.modules[__name__])
