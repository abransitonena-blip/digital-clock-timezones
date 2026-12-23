"""AP Electric · AP Home POTENCIA MINI rev A (CONCEPTO): la parte de 127 V CA de AP Home en la mitad del área.

Mismo circuito, mismo cable al cerebro (JST XH de 4 hilos) y mismas reglas de aislamiento (6.4 mm red-baja tensión) que AP Home POTENCIA, con dos piezas más chicas
elegidas con su hoja de datos: relé Hongfa HF46F-G/5-HS1 (20.5 x 7 mm, 10 A 250 VCA resistivo, 4000 VCA bobina-contacto) y fuente Hi-Link HLK-2M05 (30 x 16 mm, 5 V 400 mA).
Franja de aislamiento horizontal: red arriba (y <= 24.2), baja tensión abajo (y >= 30.6).

    bash ../../tools/rutear.sh ap-electric/home_potencia_mini AP_HOME_POT_MINI
"""
import os, sys, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import placa  # noqa: E402
import conectores  # noqa: E402

PROJECT = "AP_HOME_POT_MINI"
NS = uuid.UUID("5c1e7a93-6d2f-4b88-9e04-7a3b1f6c2d58")
ROOT_UUID = "8b2d4f6a-1c3e-4d5f-a7b9-3e5c7a9b1d2f"
R06, R12, C06, C08, C12 = ("Resistor_SMD:R_0603_1608Metric", "Resistor_SMD:R_1206_3216Metric",
                           "Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric", "Capacitor_SMD:C_1206_3216Metric")
R, C = "Device:R", "Device:C"
KF2 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"


C_ = [
    ('J1', 'KF128-5.08-2P', 'Connector:Screw_Terminal_01x02', 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal',
     {'1': 'L', '2': 'N'},
     'Red 127 VCA: 1 = L (fase), 2 = N (neutro)'),
    ('J2', 'KF128-5.08-2P', 'Connector:Screw_Terminal_01x02', 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal',
     {'1': 'LS', '2': 'SW'},
     '1 = LS (fase a la lámpara), 2 = SW (fase que regresa del apagador; solo Home Switch)'),
    ('K1', 'HF46F-G/5-HS1', 'Relay:Relay_SPST-NO', 'LetreroLab:Relay_SPST_Hongfa_HF46F-G',
     {'A1': 'V5', 'A2': 'BOB', '13': 'L', '14': 'LS'},
     'Hongfa HF46F-G 5 V (10 A 250 VCA resistivo, 4000 VCA bobina-contacto, hoja del fabricante). Contacto AgNi: para lámparas con pico de arranque la hoja recomienda la versión AgSnO2 (HF46F-G/5-HS1T, misma huella)'),
    ('F1', 'T2A 250VCA', 'Device:Fuse', 'LetreroLab:Fuse_2410_6125Metric',
     {'1': 'L', '2': 'LF'},
     'Fusible de retardo de la fuente y de la entrada (la carga la protege el interruptor de la instalación)'),
    ('RV1', '10D471K', 'Device:Varistor', 'Varistor:RV_Disc_D12mm_W5mm_P7.5mm',
     {'1': 'LF', '2': 'N'},
     'Varistor contra picos'),
    ('PS1', 'HLK-2M05', 'Converter_ACDC:HLK-2M05', 'LetreroLab:Converter_ACDC_Hi-Link_HLK-2Mxx_30x16',
     {'1': 'N', '2': 'LF', '3': 'GND', '4': 'V5'},
     'Hi-Link 5 V 400 mA, aislada (la hoja dice 3000 VCA en características y 2500 VCA en seguridad); sin certificado propio según su hoja'),
    ('RW1', '100k', 'Device:R', 'Resistor_SMD:R_1206_3216Metric',
     {'1': 'SW', '2': 'SWA'},
     'Entrada de apagador (1 de 2): ~0.64 mA a 127 VCA, 41 mW'),
    ('RW2', '100k', 'Device:R', 'Resistor_SMD:R_1206_3216Metric',
     {'1': 'SWA', '2': 'SWB'},
     'Entrada de apagador (2 de 2)'),
    ('OK1', 'LTV-814S', 'Isolator:EL814', 'Package_DIP:SMDIP-4_W9.53mm',
     {'1': 'SWB', '2': 'N', '3': 'GND', '4': 'SWO'},
     'Optoacoplador de entrada CA (LED antiparalelos), 5 kVrms'),
    ('C1', '22uF 25V', 'Device:C', 'Capacitor_SMD:C_1206_3216Metric',
     {'1': 'V5', '2': 'GND'},
     'Salida de la fuente'),
    ('Q1', 'AO3400A', 'Transistor_FET:AO3400A', 'Package_TO_SOT_SMD:SOT-23',
     {'1': 'RELE', '2': 'GND', '3': 'BOB'},
     'Bobina del relé (lado bajo)'),
    ('R1', '10k', 'Device:R', 'Resistor_SMD:R_0603_1608Metric',
     {'1': 'RELE', '2': 'GND'},
     'Relé apagado al arrancar'),
    ('D1', 'SS14', 'Device:D_Schottky', 'Diode_SMD:D_SMA',
     {'1': 'V5', '2': 'BOB'},
     'Diodo de la bobina'),
    ("J4", "A CEREBRO", conectores.SYM[4], conectores.XH4, {"1": "V5", "2": "GND", "3": "RELE", "4": "SWO"},
     "Cable de BAJA tensión al cerebro (JST XH, 1 a 1): 1 = 5 V, 2 = 0 V, 3 = mando del relé (3.3 V), 4 = estado del apagador (salida del optoacoplador, aislada)"),
]

W, H = 45.0, 44.0
RADIO_ESQUINA = 2.0
HOLES = [(4.0, 4.0), (41.6, 40.6)]
POS = {
    "J1": (19.08, 5.4, 180), "J2": (38.0, 5.4, 180),
    "PS1": (9.0, 14.8, 270), "K1": (41.0, 33.3, 270), "F1": (22.5, 13.2, 180), "RV1": (20.1, 17.7, 0),
    "RW1": (33.6, 14.5, 270), "RW2": (33.6, 19.2, 270), "OK1": (29.5, 27.9, 270),
    "C1": (22.0, 33.4, 0), "J4": (21.0, 39.0, 0), "Q1": (34.2, 41.1, 0), "R1": (37.2, 41.0, 90), "D1": (35.1, 36.45, 0),
}
RED = ["L", "N", "LF", "LS", "SW"]
NETCLASS = {"Red": (2.0, 0.6, RED), "RedR": (0.6, 0.6, ["SWA", "SWB"]), "Media": (0.6, 0.25, ["V5", "BOB", "VBUS"])}
PRE = [
    ("LS", 2.5, [(38.0, 5.4), (41.0, 8.4), (41.0, 14.8)]),
    ("L", 2.5, [(19.08, 5.4), (22.0, 8.6), (28.6, 8.9), (32.2, 12.5), (32.2, 19.3), (34.7, 21.8), (41.0, 21.8)], "B"),
    ("L", 1.0, [(19.08, 5.4), (24.8, 9.6), (25.3, 13.2)]),
    ("LF", 1.0, [(19.7, 13.2), (20.1, 17.7), (18.0, 19.8), (9.0, 19.8)]),
    ("N", 1.0, [(14.0, 5.4), (9.0, 10.4), (9.0, 14.8)]),
    ("N", 0.8, [(9.0, 14.8), (10.2, 13.6), (25.6, 13.6), (27.6, 15.6), (27.6, 19.9)], "B"),
    ("N", 0.6, [(27.6, 19.9), (28.23, 20.7), (28.23, 23.1)]),
    ("SW", 0.6, [(32.92, 5.4), (33.6, 7.0), (33.6, 13.04)]),
    ("SWA", 0.6, [(33.6, 15.96), (33.6, 17.74)]),
    ("SWB", 0.6, [(33.6, 20.66), (31.2, 23.1), (30.77, 23.1)]),
]
PREVIAS = []
DRU = ('(rule "aislamiento_red" (condition "(A.NetClass == \'Red\' || A.NetClass == \'RedR\') && B.NetClass != \'Red\' && B.NetClass != \'RedR\' && B.NetName != \'unconnected-*\'") '
       '(constraint clearance (min 6.4mm)) (constraint creepage (min 6.4mm)))\n'
       '(rule "entre_redes" (condition "A.NetClass == \'Red\' && B.NetClass == \'Red\' && A.NetName != B.NetName") '
       '(constraint clearance (min 2.0mm)) (constraint creepage (min 2.4mm)))\n')
SIN_RELLENO = [[(0.3, 0.3), (44.7, 0.3), (44.7, 30.6), (0.3, 30.6)]]
SILK = [
    ("N", 10.0, 5.4, 1.2, "F"), ("L", 23.3, 5.4, 1.2, "F"), ("SW", 28.4, 5.4, 1.2, "F"), ("LS", 42.7, 5.4, 1.1, "F"),
    ("127 VCA", 22.0, 24.0, 0.9, "F"),
    ("A CEREBRO", 24.8, 43.1, 0.8, "F"),
    ("AP Home POTENCIA MINI rev A - CONCEPTO", 22.5, 27.0, 0.8, "B"),
    ("PELIGRO 127 VCA", 22.5, 24.8, 0.9, "B"),
]
FLAGS = [("LF", 50.8, 20.32), ("N", 66.04, 20.32)]
NOTES = [(150.0, 15.0, "AP Electric · AP Home POTENCIA MINI rev A (CONCEPTO): HF46F-G/5-HS1, HLK-2M05 + T2A + 10D471K,\n"
                       "entrada de apagador de red con LTV-814S. Sin cerebro: va a AP Home CEREBRO por un cable de baja tensión.")]
TITLE = "AP Electric · AP Home POTENCIA MINI rev A - 1 canal de 127 VCA, sin cerebro (CONCEPTO)"
SUBTITLES = ["Placa de 2 capas, 2 oz (JLCPCB)", "Estado: concepto. Límites del producto por determinar por ensayo"]
COMPANY = "PCB 45 x 44 mm, 2 capas, 2 oz"

OCULTAR_REF = ("J1", "J2", "RW1", "RW2")

if __name__ == "__main__":
    if "--cajas" in sys.argv:
        placa.cajas(sys.modules[__name__])
    else:
        placa.main(sys.modules[__name__])
