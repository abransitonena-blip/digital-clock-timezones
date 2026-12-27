"""AP Sense Temperatura rev A (CONCEPTO): una sonda PT100 de 3 hilos (también de 2) con NAU7802 de 24 bits.

Puente: 3.3 kohm + sonda contra 3.3 kohm + 100 ohm (0.1 %, 25 ppm/°C). El tercer hilo pone la resistencia del cable en los dos brazos y se cancela.
Corriente en la sonda: ~1 mA. El amplificador interno va puenteado porque la señal está cerca de 0 V (hoja de datos, 9.3).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "sense", "gen"))
from sense_comun import *  # noqa: E402,F403
P_ = [borna("J2", ["TA", "TB", "GND"], "PT100: A = hilo suelto, B y b = los dos del mismo color"),
      nau("U2", "FN", "FP", None, None, "Convertidor de 24 bits (0x2A)"), ("C3", "100nF", C, C06, {"1": "V5", "2": "GND"}, "Desacoplo digital"), ("C4", "1uF", C, C06, {"1": "AVDD", "2": "GND"}, "Salida del regulador interno"),
      ("C5", "100nF", C, C06, {"1": "VBG", "2": "GND"}, "Referencia interna"),
      ("R2", "3.3k 0.1%", R, R06, {"1": "AVDD", "2": "TA"}, "Brazo de la sonda (0.1 %, 25 ppm/°C)"), ("R3", "3.3k 0.1%", R, R06, {"1": "AVDD", "2": "RN"}, "Brazo de referencia (0.1 %, 25 ppm/°C)"),
      ("R4", "100 0.1%", R, R06, {"1": "RN", "2": "TB"}, "100 ohm de referencia = 0 °C"), ("R5", "1k", R, R06, {"1": "TA", "2": "FP"}, "Filtro"), ("R6", "1k", R, R06, {"1": "RN", "2": "FN"}, "Filtro"),
      ("C7", "100nF", C, C06, {"1": "FP", "2": "FN"}, "Filtro diferencial")]
Q_ = {"J2": (30.08, 6.4, 180), "U2": (23.0, 22.0, 180), "C3": (17.0, 23.0, 90), "C4": (17.0, 27.0, 90), "C5": (28.8, 26.0, 90), "R2": (31.0, 16.0, 90), "R4": (34.0, 16.0, 90), "R3": (37.0, 16.0, 90),
      "R5": (31.0, 20.5, 90), "R6": (34.0, 20.5, 90), "C7": (37.0, 20.5, 90)}
armar(globals(), "AP_SENSE_TEMP", "TEMP", "PT100 de 3 hilos. Sin medir.", P_, Q_, BANDERAS=["AVDD"])

if __name__ == "__main__":
    placa.cajas(sys.modules[__name__]) if "--cajas" in sys.argv else placa.main(sys.modules[__name__])
