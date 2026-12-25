"""AP Electric Industrial · PLC Fuerza rev A (CONCEPTO): etapa de potencia de 24 V CC para el PLC Cerebro.

Qué hace: recibe órdenes del Cerebro por AP LINK y abre o cierra 8 cargas de 24 V CC de hasta 9 A cada una (corriente nominal del fabricante a 85 °C; meta del conjunto:
40 A en total). Mide la corriente de cada salida, la tensión de entrada y la temperatura en dos puntos, y corta sola si algo se pasa.
- Salidas por el lado alto (conmutan el +): Infineon BTT6010-1ERA, 10 mΩ, 5-36 V, protegido contra corto y temperatura, con salida de medición (pata IS).
  La carga va entre la borna de la salida y su propio 0 V. Diodo SS510 por salida para bobinas y motores.
- La aleta de los 8 interruptores es el +V: un solo plano hace de barra de corriente y de camino del calor hasta el disipador de abajo.
- Placa de 4 capas, 2 oz afuera y 1 oz adentro: In1 = 0 V completo, In2 = +V completo, y +V por abajo bajo los interruptores.
- Entrada de potencia al centro de la fila: cada lado lleva la mitad de la corriente. Borna MX1016B (57 A, hasta 6 AWG); salidas KF7620 (32 A, hasta 10 AWG).
- Corriente por canal: IS -> 1 kΩ -> ADS1115 (0x48 y 0x49). 9 A dan 2.3 V. El fabricante da ±9-10 % desde 4 A, ±18 % a 2 A y ±40 % a 0.5 A: es para vigilar, no para medir energía.
- Temperatura: 2 x TMP1075 (0x4A y 0x4B) pegados al cobre de los interruptores.
- La protección principal contra corto del cableado es EXTERNA: interruptor o fusible de CC de 40 A antes de la borna, y uno por cable de carga si el cable es más delgado.
- 0 V de AP LINK con fusible rearmable (F2, 100 mA 60 V): si se afloja el 0 V grueso de J1, la corriente de las cargas (hasta 40 A) no puede regresar por la pata 4 del cable de datos.
  Al abrirse, la electrónica se queda sin 0 V y las salidas se apagan. Puede dañar el SP3485: es para que no se queme el cable, no para que siga trabajando. Falta ensayarlo.
- Electrónica aparte: fusible de 3 A y diodo en serie, así una polaridad invertida no la daña (las salidas sí conducen por el diodo interno: respetar la polaridad).
No conmuta red de CA: motores y resistencias de 127/220/440 V se mandan con contactor, cuya bobina de 24 V CC sí maneja esta placa. No es una función de seguridad.

La lógica (ESP32-C3, AP LINK, 8 entradas aisladas, fuentes, USB) es la del AP Rack 16.
"""
import os, sys, uuid, re, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
import placa  # noqa: E402
_spec = importlib.util.spec_from_file_location("rack16_make", os.path.join(HERE, "..", "..", "rack16", "gen", "make.py"))
B = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(B)

PROJECT = "AP_PLC_FUERZA"
NS = uuid.UUID("3f6b1c8e-5d27-4a90-b3e4-7c1a9d5f2e60")
ROOT_UUID = "a4d7e1b3-6c95-4f28-91ba-2e8d0c7f5a36"
R, C, R06, C06, C12, SMA = B.R, B.C, B.R06, B.C06, B.C12, B.SMA
NSAL, NENT = 8, 8
_quitar = re.compile(r"^(J(1|6|7|8|9|1[0-3])|F1|D1|C(1|2)|U(6|7|9|1[0-3])|C(16|19|20|21|22)|Q\d+|DQ\d+|RD\d+|RL\d+|DL\d+)$")
C_ = []
for c in B.C_:
    if c[0] in ("JL1", "JL2"):
        c = c[:4] + (dict(c[4], **{"4": "GNDL"}),) + c[5:]
    if _quitar.match(c[0]):
        continue
    C_.append((c[0], c[1], c[2], c[3], {p: ("VE" if n == "V24" and c[0] not in ("R6", "TP1") else n) for p, n in c[4].items()}, c[5]))
C_ += [
    ("J1", "MX1016B-10.16-02P", "Connector:Screw_Terminal_01x02", "LetreroLab:TerminalBlock_Maixu_MX1016B_1x02_P10.16mm", {"1": "V24", "2": "GND"},
     "Entrada de potencia 24 V CC: 1 = +, 2 = 0 V. 57 A, 20-6 AWG, 1.2 N·m. ANTES va un interruptor o fusible de CC de 40 A"),
    ("D1", "SMCJ33A", "Device:D_TVS", "Diode_SMD:D_SMC", {"1": "V24", "2": "GND"}, "Supresor de picos de la barra (1.5 kW)"),
    ("CE1", "330uF 50V", "Device:C_Polarized", "Capacitor_SMD:CP_Elec_10x10.5", {"1": "V24", "2": "GND"}, "Reserva de la barra"),
    ("CE2", "330uF 50V", "Device:C_Polarized", "Capacitor_SMD:CP_Elec_10x10.5", {"1": "V24", "2": "GND"}, "Reserva de la barra"),
    ("F1", "3A", "Device:Fuse", "Fuse:Fuse_1206_3216Metric", {"1": "V24", "2": "VF"}, "Fusible de la electrónica (no protege las salidas)"),
    ("F2", "nSMD010", "Device:Polyfuse", "Fuse:Fuse_1206_3216Metric", {"1": "GNDL", "2": "GND"}, "0 V de AP LINK: rearmable 100 mA 60 V. Si falla el 0 V de J1, la corriente de las cargas no vuelve por el cable de datos"),
    ("D7", "SS510", "Device:D_Schottky", SMA, {"1": "VE", "2": "VF"}, "Polaridad invertida: la electrónica no la ve"),
    ("D8", "SMBJ33A", "Device:D_TVS", B.SMB, {"1": "VE", "2": "GND"}, "Supresor de la electrónica"),
    ("C1", "10uF 50V", C, C12, {"1": "VE", "2": "GND"}, "Reserva de la electrónica"),
    ("C2", "10uF 50V", C, C12, {"1": "V24", "2": "GND"}, "Alta frecuencia de la barra"),
    B.tca("U6", ("GND", "GND", "GND"), ["IN%d" % k for k in range(1, 9)], "0x20: P0-P7 = salidas 1-8"),
    B.tca("U9", ("3V3", "3V3", "GND"), ["LP1", "LP2", "LP4", "LP8", "LRUN", "LFAL", "LCOM", "LHEAD"], "0x23: LED del panel"),
    ("U16", "TMP1075D", "Sensor_Temperature:TMP1075D", B.SOIC8, {"1": "SDA", "2": "SCL", "3": None, "4": "GND", "5": "GND", "6": "3V3", "7": "GND", "8": "3V3"},
     "Temperatura junto a las salidas 2 y 3 (0x4A)"),
    ("U17", "TMP1075D", "Sensor_Temperature:TMP1075D", B.SOIC8, {"1": "SDA", "2": "SCL", "3": None, "4": "GND", "5": "GND", "6": "3V3", "7": "3V3", "8": "3V3"},
     "Temperatura junto a las salidas 6 y 7 (0x4B)"),
    ("C40", "100nF", C, C06, {"1": "3V3", "2": "GND"}, "Desacoplo U16"),
    ("C41", "100nF", C, C06, {"1": "3V3", "2": "GND"}, "Desacoplo U17"),
]
ADS = "Package_SO:TSSOP-10_3x3mm_P0.5mm"
for ref, cref, dirn, an, cod in (("U14", "C42", "GND", range(1, 5), "0x48"), ("U15", "C43", "3V3", range(5, 9), "0x49")):
    C_ += [(ref, "ADS1115IDGSR", "Analog_ADC:ADS1115IDGS", ADS,
            {"1": dirn, "2": None, "3": "GND", "4": "AN%d" % an[0], "5": "AN%d" % an[1], "6": "AN%d" % an[2], "7": "AN%d" % an[3], "8": "3V3", "9": "SDA", "10": "SCL"},
            "Corriente de las salidas %d-%d (%s)" % (an[0], an[3], cod)),
           (cref, "100nF", C, C06, {"1": "3V3", "2": "GND"}, "Desacoplo %s" % ref)]
# el circuito de cada salida: el de aplicación del fabricante (RIN, RDEN, RIS, RSENSE, red de tierra RGND + diodo, COUT), con diodo de bobina
for k in range(1, NSAL + 1):
    q = "Q%d" % k
    C_ += [
        ("QH%d" % k, "BTT6010-1ERA", "Connector_Generic:Conn_01x15", "LetreroLab:Infineon_PG-TDSO-14_3.9x8.65mm_P1.27mm_EP2.65x6.4mm",
         {"1": None, "2": None, "3": "PG%d" % k, "4": "NI%d" % k, "5": "ND%d" % k, "6": "IS%d" % k, "7": None, "8": None, "9": None, "10": q, "11": q, "12": q,
          "13": None, "14": None, "15": "V24"}, "Salida %d: interruptor protegido del lado alto. 3 GND, 4 IN, 5 DEN, 6 IS, 10-12 OUT, 15 (aleta) = VS" % k),
        ("RG%d" % k, "27", R, R06, {"1": "PG%d" % k, "2": "PD%d" % k}, "Red de tierra del interruptor %d" % k),
        ("DG%d" % k, "1N4148W", "Device:D", "Diode_SMD:D_SOD-123", {"1": "GND", "2": "PD%d" % k}, "Red de tierra del interruptor %d (polaridad)" % k),
        ("RI%d" % k, "4.7k", R, R06, {"1": "IN%d" % k, "2": "NI%d" % k}, "Orden de la salida %d" % k),
        ("RE%d" % k, "4.7k", R, R06, {"1": "3V3", "2": "ND%d" % k}, "Diagnóstico siempre activo"),
        ("RS%dI" % k, "1k", R, R06, {"1": "IS%d" % k, "2": "GND"}, "Corriente a voltaje: I / 3900 x 1 kΩ (9 A = 2.3 V)"),
        ("RF%d" % k, "10k", R, R06, {"1": "IS%d" % k, "2": "AN%d" % k}, "Filtro y protección del ADC"),
        ("CF%d" % k, "100nF", C, C06, {"1": "AN%d" % k, "2": "GND"}, "Filtro de la corriente (1 ms)"),
        ("RD%d" % k, "10k", R, R06, {"1": "IN%d" % k, "2": "GND"}, "Salida %d apagada al arrancar" % k),
        ("DQ%d" % k, "SS510", "Device:D_Schottky", SMA, {"1": q, "2": "GND"}, "Rueda libre de la salida %d" % k),
        ("CO%d" % k, "10nF", C, C06, {"1": q, "2": "GND"}, "Descargas en la borna"),
        ("RL%d" % k, "15k", R, R06, {"1": q, "2": "LA%d" % k}, "LED de la salida %d" % k),
        ("DL%d" % k, "VERDE", "Device:LED", B.LED06, {"1": "GND", "2": "LA%d" % k}, "Salida %d con tensión" % k),
        ("J%d" % (5 + k), "KF7620-7.62-2P", "Connector:Screw_Terminal_01x02", "LetreroLab:TerminalBlock_KEFA_KF7620_1x02_P7.62mm", {"1": q, "2": "GND"},
         "Salida %d: 1 = + conmutado, 2 = 0 V. Hasta 10 AWG, 0.5 N·m" % k),
    ]
_refs = [c[0] for c in C_]
assert len(_refs) == len(set(_refs)), "referencias repetidas: %s" % sorted({r for r in _refs if _refs.count(r) > 1})

W, H = B.W, B.H
CAPAS = 4
PLANOS = [("GND", "In1"), ("V24", "In2")]
RADIO_ESQUINA = B.RADIO_ESQUINA
DISIPADOR = [(5.4, 30.0), (167.5, 30.0), (83.0, 48.0)]          # tornillos M3 del disipador
HOLES = B.HOLES + DISIPADOR
XP = [11.81 + 16.0 * i for i in range(4)] + [98.81 + 16.0 * i for i in range(4)]        # pata 1 de cada borna de salida
XC = {k: XP[k - 1] + 3.81 for k in range(1, 9)}
POS = {k: v for k, v in B.POS.items() if k in set(_refs)}
POS.update({"J1": (75.04, 7.0, 0), "CE1": (77.0, 28.5, 270), "CE2": (89.0, 28.5, 90), "D1": (83.0, 38.5, 0), "C2": (91.0, 38.5, 0),
            "F1": (22.0, 50.5, 0), "F2": (75.75, 89.5, 0), "D7": (28.5, 50.5, 180), "D8": (36.6, 51.0, 0), "C1": (30.0, 54.8, 0),
            "U6": (54.0, 54.0, 0), "C15": (59.0, 54.0, 90), "U14": (72.0, 52.0, 0), "C42": (76.5, 52.0, 90), "U15": (104.0, 52.0, 0), "C43": (108.5, 52.0, 90),
            "U16": (39.6, 39.3, 90), "C40": (39.6, 44.6, 0), "U17": (126.6, 39.3, 90), "C41": (126.6, 44.6, 0)})
for k in range(1, 9):
    x = XC[k]
    POS.update({"J%d" % (5 + k): (x - 3.81, 8.0, 0), "QH%d" % k: (x, 30.0, 90), "DQ%d" % k: (x + 2.6, 18.4, 0), "CO%d" % k: (x + 3.2, 21.9, 0),
                "RL%d" % k: (x - 6.6, 21.0, 270), "DL%d" % k: (x - 5.0, 21.2, 270),
                "RG%d" % k: (x - 3.6, 37.6, 90), "RI%d" % k: (x - 1.6, 37.6, 90), "RE%d" % k: (x + 0.4, 37.6, 90), "RS%dI" % k: (x + 2.4, 37.6, 90), "RF%d" % k: (x + 4.4, 37.6, 90),
                "DG%d" % k: (x - 3.0, 43.6, 0), "RD%d" % k: (x - 1.2, 41.0, 0), "CF%d" % k: (x + 2.4, 41.5, 0)})
NETCLASS = {"Media": (0.8, 0.2, ["VF", "VE", "V5", "GNDL"]), "Potencia": (1.5, 0.3, ["V24"] + ["Q%d" % k for k in range(1, 9)]), "Bus": (0.25, 0.2, ["RSA", "RSB"])}
PRE, PREVIAS, POWER_ZONES = [], [], []
KEEPOUT_NETS = ["V24"] + ["Q%d" % k for k in range(1, 9)]
# +V por arriba: un peine por cada lado, con muescas para las patas; por abajo, un rectángulo liso donde apoya el disipador
for lado in ((1, 2, 3, 4), (5, 6, 7, 8)):
    a, z = XC[lado[0]] - 7.6, XC[lado[-1]] + 7.6
    pts = [(a, 24.0)]
    for k in lado:
        pts += [(XC[k] - 4.8, 24.0), (XC[k] - 4.8, 28.75), (XC[k] + 4.8, 28.75), (XC[k] + 4.8, 24.0)]
    pts += [(z, 24.0), (z, 35.4)]
    for k in reversed(lado):
        pts += [(XC[k] + 4.8, 35.4), (XC[k] + 4.8, 31.25), (XC[k] - 4.8, 31.25), (XC[k] - 4.8, 35.4)]
    POWER_ZONES.append(("V24", pts + [(a, 35.4)]))
POWER_ZONES += [("V24", [(8.0, 23.5), (72.4, 23.5), (72.4, 4.0), (82.4, 4.0), (82.4, 23.5), (165.0, 23.5), (165.0, 36.0), (8.0, 36.0)], "B"),
                ("V24", [(72.4, 4.0), (82.4, 4.0), (82.4, 21.0), (79.0, 23.5), (79.0, 35.0), (71.5, 35.0), (71.5, 24.0), (72.4, 21.0)])]
for k in range(1, 9):
    x, q = XC[k], "Q%d" % k
    POWER_ZONES.append((q, [(x - 7.0, 4.0), (x - 0.4, 4.0), (x - 0.4, 14.0), (x + 2.2, 16.6), (x + 2.2, 28.2), (x - 2.2, 28.2), (x - 2.2, 20.4), (x - 4.6, 18.0), (x - 7.0, 18.0)]))
    PREVIAS += [("V24", round(x + a, 3), 30 + b) for a in (-2.4, -1.2, 0, 1.2, 2.4) for b in (-0.8, 0.0, 0.8)]           # bajo la aleta
    PREVIAS += [("V24", round(x + a, 3), y) for a in (-7.0, -6.0, 6.0, 7.0) for y in (25.5, 27.0, 28.5, 30.0, 31.5, 33.0) if x + a > 9.3]  # a los lados
    PREVIAS += [("GND", round(x + a, 3), y) for a in (6.6, 7.4) for y in (17.4, 18.4, 19.4)]                              # regreso del diodo
    PRE += [("GND", 1.6, [(x + 4.6, 18.4), (x + 7.0, 18.4)]), (q, 0.8, [(x + 1.6, 20.0), (x + 2.4, 21.9)]), (q, 0.4, [(x - 6.6, 20.175), (x - 6.6, 17.0)])]
PRE += [("GND", 2.0, [(77.0, 32.7), (77.0, 37.0)]), ("V24", 2.0, [(89.0, 32.7), (89.0, 35.2)]), ("V24", 2.0, [(79.6, 38.5), (79.6, 35.6)])]
PREVIAS += [("GND", x, 37.0) for x in (75.8, 76.65, 77.5)] + [("V24", x, 35.2) for x in (88.2, 89.0, 89.8)] + [("V24", x, 35.6) for x in (79.0, 79.8, 80.6)]
SIN_COBRE = B.SIN_COBRE + [[(x - 3.6, y - 3.6), (x + 3.6, y - 3.6), (x + 3.6, y + 3.6), (x - 3.6, y + 3.6)] for x, y in DISIPADOR]
RUTAS_AUTO = [("IS2", (34.16, 32.65, "F"), (34.02, 38.425, "F"))]      # la única que el ruteador dejó sin unir
LETREROS = True
SILK = [("AP ELECTRIC INDUSTRIAL  PLC FUERZA  rev A", 125.0, 56.8, 1.3, "F"),
        ("DISIPADOR: aislar con lamina termica", 118.0, 41.0, 1.2, "B"),
        ("AP ELECTRIC PLC FUERZA rev A - CONCEPTO. 24 V CC. Proteccion externa de 40 A CC. Red solo con contactor. SENSE/A/B: solo AP LINK.", 88.0, 98.5, 0.8, "B")]
FLAGS = [("GND", 96.52, 20.32), ("V24", 35.56, 20.32), ("VE", 20.32, 20.32), ("V5", 50.8, 20.32), ("3V3", 66.04, 20.32), ("COMI", 81.28, 20.32)]
NOTES = [(150.0, 15.0, "AP Electric Industrial · PLC Fuerza rev A (CONCEPTO): 8 x BTT6010-1ERA (24 V CC, 9 A nominales), corriente por canal (ADS1115 0x48/0x49),\n"
                       "2 x TMP1075 (0x4A/0x4B), 8 entradas LTV-217, SP3485 + 2 x JST XH4 (AP LINK), ESP32-C3. Protección externa de 40 A CC. Sin red de CA.")]
TITLE = "AP Electric Industrial · PLC Fuerza rev A - 8 salidas de 24 V CC con medición y disipador (CONCEPTO)"
SUBTITLES = ["Placa de 4 capas, 2 oz afuera y 1 oz adentro", "Estado: concepto. Límites del producto por determinar por ensayo"]
COMPANY = "PCB 176 x 100 mm, 4 capas"
COSTURA = 5.0
COSTURA_AL_PLANO = True
ABANICO = True
PAPER = "A2"
SOLIDAS = ("J1",) + tuple("J%d" % k for k in range(6, 14)) + tuple("DQ%d" % k for k in range(1, 9))
OCULTAR_REF = tuple("J%d" % k for k in range(1, 14)) + ("JL1", "JL2") + tuple("%s%d%s" % (p, k, "I" if p == "RS" else "") for p in ("RG", "RI", "RE", "RS", "RF", "RD", "RL", "DL", "DG", "CF", "CO") for k in range(1, 9))

# 0 V de AP LINK (GNDL): de la pata 4 de los dos conectores al fusible F2; cruza A, B y SENSE sin moverlos. injertar_f2.py puso esto mismo en la placa ya ruteada.
PRE += [("GNDL", 0.6, [(71.5, 95), (74.35, 92.15), (74.35, 86.5), (75.85, 85), (85.6, 85)]),
        ("GNDL", 0.6, [(85.6, 85), (85.6, 92.5), (87.5, 94.4), (87.5, 95)], "B"),
        ("GND", 0.6, [(77.15, 89.5), (77, 87)]), ("GND", 0.6, [(77.15, 89.5), (77, 92)])]
PREVIAS += [("GNDL", 85.6, 85)]

if __name__ == "__main__":
    if "--cajas" in sys.argv:
        placa.cajas(sys.modules[__name__])
    else:
        placa.main(sys.modules[__name__])
