"""AP Electric Industrial · PLC Cerebro rev A (CONCEPTO): la placa madre del PLC de dos piezas. Piensa, mide, comunica y muestra; la corriente fuerte va en el PLC Fuerza.

Parte del AP PLC C24 rev B (ESP32-S3, Ethernet W5500, reloj, Modbus RTU, AP LINK, 12 entradas aisladas) y cambia:
- Fuente autorregulable de 10 a 30 V CC: TPS54360 (convertidor de 60 V y 3.5 A) a 5 V y AP63203 a 3.3 V. Mide su propia entrada, arranca a ~8 V y se apaga sola a ~6.3 V.
- Pantalla táctil a color de 2.8" (320 x 240, SPI, ILI9341 + XPT2046) en un zócalo de 14 patas; la luz de fondo la maneja un MOSFET de canal P (AO3401A).
- 4 entradas analógicas (ADS1115, 0x48): 0-10 V o 4-20 mA con puente, para presión, nivel, temperatura con transmisor, etc.
- 8 salidas pequeñas a transistor (NCV8406A, meta 0.5 A cada una) para relevadores, pilotos y bobinas de contactor. Lo grande va al PLC Fuerza por AP LINK.
- 4 capas (In1 = 0 V, In2 = 3.3 V) y borna de tornillo para la alimentación.
Pines nuevos del ESP32-S3: IO10 CS de la pantalla, IO14 DC, IO21 MOSI, IO47 SCK, IO48 MISO, IO13 CS del táctil, IO1 su interrupción, IO15 luz de fondo.
"""
import os, sys, uuid, re, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import placa  # noqa: E402
_spec = importlib.util.spec_from_file_location("plcb_make", os.path.join(HERE, "..", "..", "plcb", "gen", "make.py"))
B = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(B)

PROJECT = "AP_PLC_CEREBRO"
NS = uuid.UUID("5a9c2e7f-83d1-4b06-9f4a-1c6e8d3b7a25")
ROOT_UUID = "c7e1a5d9-2b84-4f63-a0d7-9e3b5c1f8a42"
R, C, R06, R08, C06, C12, SMA, KF3, SJO = B.R, B.C, B.R06, B.R08, B.C06, B.C12, B.SMA, B.KF3, B.SJO
NSAL, NENT, NAN = 8, 12, 4
_quitar = re.compile(r"^(J(1|12|13)|U(1|7|12)|L1|D2|C(3|4|5|16|21)|RB[12]|(Q|DQ|RD|RL|DL)(9|1[0-2]))$")
C_ = [c for c in B.C_ if not _quitar.match(c[0])]
for i, c in enumerate(C_):
    if c[0] == "U3":
        p = dict(c[4]); p.update({"18": "LCD_CS", "22": "LCD_DC", "23": "LCD_MOSI", "24": "LCD_SCK", "25": "LCD_MISO", "21": "T_CS", "39": "T_IRQ", "8": "BLK"})
        C_[i] = c[:4] + (p, c[5] + ". Pantalla: IO10 CS, IO14 DC, IO21 MOSI, IO47 SCK, IO48 MISO, IO13 CS táctil, IO1 su interrupción, IO15 luz de fondo")
HSOP = "Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm_ThermalVias"
C_ += [
    ("J1", "KF128-5.08-2P", "Connector:Screw_Terminal_01x02", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
     {"1": "VIN_RAW", "2": "GND"}, "Alimentación 10-30 V CC: 1 = +, 2 = 0 V"),
    # fuente autorregulable: valores del ejemplo de 5 V de la hoja de datos (600 kHz), con resistencias de serie E24
    ("U1", "TPS54360DDA", "Regulator_Switching:TPS54360DDA", HSOP,
     {"1": "BST", "2": "V24", "3": "ENB", "4": "RTB", "5": "FB", "6": "CMP", "7": "GND", "8": "SW", "9": "GND"}, "Buck de 60 V y 3.5 A a 5 V"),
    ("L1", "8.2uH", "Device:L", "Inductor_SMD:L_Changjiang_FXL0630", {"1": "SW", "2": "V5"}, "Bobina de 5 V: 5 A eficaces, 6 A de saturación"),
    ("D2", "SS510", "Device:D_Schottky", SMA, {"1": "SW", "2": "GND"}, "Rueda libre del buck (100 V)"),
    ("C3", "100nF", C, C06, {"1": "BST", "2": "SW"}, "Bootstrap"),
    ("C4", "10uF 50V", C, C12, {"1": "V24", "2": "GND"}, "Entrada del buck"),
    ("C49", "10uF 50V", C, C12, {"1": "V24", "2": "GND"}, "Entrada del buck"),
    ("C5", "22uF 25V", C, C12, {"1": "V5", "2": "GND"}, "Salida 5 V"),
    ("C50", "22uF 25V", C, C12, {"1": "V5", "2": "GND"}, "Salida 5 V"),
    ("C51", "22uF 25V", C, C12, {"1": "V5", "2": "GND"}, "Salida 5 V"),
    ("C52", "22uF 25V", C, C12, {"1": "V5", "2": "GND"}, "Salida 5 V"),
    ("RB1", "68k", R, R06, {"1": "V5", "2": "FB"}, "Divisor: 0.8 V x (1 + 68/13) = 4.98 V"),
    ("RB2", "13k", R, R06, {"1": "FB", "2": "GND"}, "Divisor"),
    ("RT5", "160k", R, R06, {"1": "RTB", "2": "GND"}, "Frecuencia: unos 600 kHz"),
    ("RN1", "510k", R, R06, {"1": "V24", "2": "ENB"}, "Arranque a unos 8 V y apagado a unos 6.3 V"),
    ("RN2", "82k", R, R06, {"1": "ENB", "2": "GND"}, "Arranque a unos 8 V y apagado a unos 6.3 V"),
    ("RCM", "13k", R, R06, {"1": "CMP", "2": "CMZ"}, "Compensación"),
    ("CCM", "6.8nF", C, C06, {"1": "CMZ", "2": "GND"}, "Compensación"),
    ("CPM", "47pF", C, C06, {"1": "CMP", "2": "GND"}, "Compensación"),
    # pantalla
    ("J17", "PANTALLA 2.8 SPI", "Connector_Generic:Conn_01x14", "Connector_PinSocket_2.54mm:PinSocket_1x14_P2.54mm_Vertical",
     {"1": "3V3", "2": "GND", "3": "LCD_CS", "4": "EN", "5": "LCD_DC", "6": "LCD_MOSI", "7": "LCD_SCK", "8": "LCD_BL", "9": "LCD_MISO",
      "10": "LCD_SCK", "11": "T_CS", "12": "LCD_MOSI", "13": "LCD_MISO", "14": "T_IRQ"},
     "Módulo ILI9341 + XPT2046: VCC, GND, CS, RESET, DC, SDI, SCK, LED, SDO, T_CLK, T_CS, T_DIN, T_DO, T_IRQ. Confirmar el orden con el módulo comprado antes de enchufar"),
    ("Q20", "AO3401A", "Transistor_FET:AO3401A", "Package_TO_SOT_SMD:SOT-23", {"1": "BLK", "2": "3V3", "3": "LCD_BL"}, "Luz de fondo de la pantalla (canal P: 0 = encendida)"),
    ("R34", "10k", R, R06, {"1": "3V3", "2": "BLK"}, "Luz de fondo apagada al arrancar"),
    ("R35", "10k", R, R06, {"1": "3V3", "2": "LCD_CS"}, "Pantalla sin seleccionar al arrancar"),
    ("R36", "10k", R, R06, {"1": "3V3", "2": "T_CS"}, "Táctil sin seleccionar al arrancar"),
    ("C53", "10uF", C, B.C08, {"1": "3V3", "2": "GND"}, "Reserva de la pantalla"),
    # analógicas
    ("U7", "ADS1115IDGSR", "Analog_ADC:ADS1115IDGS", "Package_SO:TSSOP-10_3x3mm_P0.5mm",
     {"1": "GND", "2": None, "3": "GND", "4": "AN1", "5": "AN2", "6": "AN3", "7": "AN4", "8": "3V3", "9": "SDA", "10": "SCL"}, "ADC de 16 bits, I2C 0x48"),
    ("C16", "100nF", C, C06, {"1": "3V3", "2": "GND"}, "Desacoplo U7"),
]
for k in range(1, NAN + 1):
    C_ += [
        ("RT%d" % k, "22k", R, R06, {"1": "AI%d" % k, "2": "DV%d" % k}, "Divisor analógico %d (10 V -> 3.125 V)" % k),
        ("RV%d" % k, "10k", R, R06, {"1": "DV%d" % k, "2": "GND"}, "Divisor analógico %d" % k),
        ("RF%d" % k, "1k", R, R06, {"1": "DV%d" % k, "2": "AN%d" % k}, "Filtro analógico %d" % k),
        ("CF%d" % k, "100nF", C, C06, {"1": "AN%d" % k, "2": "GND"}, "Filtro analógico %d" % k),
        ("RM%d" % k, "150", R, R08, {"1": "AI%d" % k, "2": "MA%d" % k}, "Resistencia de 4-20 mA, canal %d (20 mA = 3.0 V)" % k),
        ("JP%d" % (4 + k), "4-20mA", "Jumper:SolderJumper_2_Open", SJO, {"1": "MA%d" % k, "2": "GND"}, "Cerrar para medir 4-20 mA en el canal %d. Cerrado, NO conectar una fuente de voltaje" % k),
    ]
for b in range(2):
    C_.append(("J%d" % (12 + b), "KF128-5.08-3P", "Connector:Screw_Terminal_01x03", KF3, {"1": "AI%d" % (2 * b + 1), "2": "GND", "3": "AI%d" % (2 * b + 2)},
               "Analógicas %d y %d: 1 = señal %d, 2 = 0 V, 3 = señal %d" % (2 * b + 1, 2 * b + 2, 2 * b + 1, 2 * b + 2)))
_refs = [c[0] for c in C_]
assert len(_refs) == len(set(_refs)), "referencias repetidas: %s" % sorted({r for r in _refs if _refs.count(r) > 1})

W, H = B.W, B.H
CAPAS = 4
PLANOS = [("GND", "In1"), ("3V3", "In2")]
RADIO_ESQUINA, HOLES = B.RADIO_ESQUINA, B.HOLES
POS = {k: v for k, v in B.POS.items() if k in set(_refs)}
POS.update({
    "J1": (15.6, 6.4, 180),
    "U1": (92.0, 77.0, 0), "C3": (91.0, 72.4, 0), "D2": (98.4, 71.4, 0), "L1": (105.4, 77.0, 0), "C4": (86.0, 75.5, 90), "C49": (83.2, 75.5, 90),
    "C5": (112.6, 74.5, 90), "C50": (102.8, 83.0, 0), "C51": (108.0, 83.0, 0), "C52": (103.0, 86.0, 0), "D3": (117.5, 84.4, 0), "C7": (112.8, 80.6, 90),
    "RN1": (82.5, 82.6, 90), "RN2": (84.5, 82.6, 90), "RT5": (86.5, 82.6, 90), "RB1": (92.5, 82.6, 90), "RB2": (90.5, 82.6, 90), "RCM": (94.5, 82.6, 90), "CCM": (96.5, 82.6, 90), "CPM": (88.5, 82.6, 90),
    "U9": (116.0, 47.0, 0), "C18": (110.0, 47.0, 90), "R11": (122.5, 67.0, 0), "JP1": (117.0, 67.0, 0),
    "R19": (172.5, 28.2, 270),
    "J17": (131.0, 32.0, 0), "Q20": (125.0, 55.0, 0), "R34": (121.5, 55.0, 90), "R35": (126.5, 38.0, 0), "R36": (126.5, 42.0, 0), "C53": (126.5, 34.0, 0),
    "U7": (113.0, 33.0, 0), "C16": (118.0, 33.0, 90),
})
for k in range(1, NAN + 1):
    x = 101.4 + 8.6 * (k - 1)
    POS.update({"RT%d" % k: (x, 17.5, 90), "RV%d" % k: (x + 2.0, 17.5, 90), "RF%d" % k: (x + 4.0, 17.5, 90), "CF%d" % k: (x + 6.0, 17.5, 90),
                "RM%d" % k: (x + 0.4, 23.5, 90), "JP%d" % (4 + k): (x + 4.4, 23.5, 90)})
for b in range(2):
    POS["J%d" % (12 + b)] = (B.X0 + B.PX * (4 + b) + 3.0, B.YT, 180)
RUTAS_AUTO = []
ANCHOS = [("RSA", 118.8233, 95.5148, 0.2), ("RSA", 122.9057, 99.5972, 0.2), ("RSA", 170.4028, 99.5972, 0.2), ("RSA", 172.6616, 99.5972, 0.2),
          ("IN3", 52.0781, 33.7409, 0.24), ("IN3", 50.3409, 33.3219, 0.24)]
NETCLASS = {"Potencia": (1.5, 0.3, ["VIN_RAW"]), "Media": (0.8, 0.2, ["V24", "V5", "SW"] + ["Q%d" % k for k in range(1, NSAL + 1)]), "Bus": (0.25, 0.2, ["RSA", "RSB"])}
PRE = [("EXRES", 0.15, [(169.1625, 26.25), (169.94, 26.25), (170.19, 26.5), (170.95, 26.5), (171.825, 27.375), (172.5, 27.375)])]     # entre las dos vías de 3.3 V: el ruteador no la encontraba
SIN_COBRE = B.SIN_COBRE
LETREROS = True
SILK = [("AP ELECTRIC INDUSTRIAL  PLC CEREBRO  rev A", 60.0, 50.5, 1.3, "F"), ("RUN/STOP", 153.0, 90.0, 0.8, "F"), ("RUN FALLA COM NET U1-U4", 147.0, 57.5, 0.8, "F"),
        ("PANTALLA 2.8 SPI", 131.0, 69.5, 0.8, "F"), ("ETHERNET", 186.0, 48.0, 0.8, "F"),
        ("AP ELECTRIC PLC CEREBRO rev A - CONCEPTO. 10-30 V CC. Carga entre +V y la salida. Lo grande va al PLC FUERZA. SENSE/A/B: solo AP LINK.", 88.0, 98.5, 0.8, "B")]
FLAGS = B.FLAGS
NOTES = [(150.0, 15.0, "AP Electric Industrial · PLC Cerebro rev A (CONCEPTO): ESP32-S3, TPS54360 (10-30 V), pantalla SPI de 2.8\", 12 entradas LTV-217,\n"
                       "8 x NCV8406A, 4 analógicas (ADS1115 0x48), W5500 + RJ45, 2 x SP3485 (Modbus RTU y AP LINK), PCF8563T. Sin red de CA.")]
TITLE = "AP Electric Industrial · PLC Cerebro rev A - placa madre con pantalla y fuente de 10 a 30 V (CONCEPTO)"
SUBTITLES = ["Placa de 4 capas", "Estado: concepto. Límites del producto por determinar por ensayo"]
COMPANY = "PCB 200 x 100 mm, 4 capas"
COSTURA = 5.0
COSTURA_AL_PLANO = True
ABANICO = True
PAPER = "A2"
OCULTAR_REF = tuple("J%d" % k for k in range(1, 15)) + tuple(["JL1", "JL2"] + ["RL%d" % k for k in range(1, 9)] + ["RD%d" % k for k in range(1, 9)])

if __name__ == "__main__":
    if "--cajas" in sys.argv:
        placa.cajas(sys.modules[__name__])
    else:
        placa.main(sys.modules[__name__])
