"""AP SENSE: lo que comparten las tarjetas de sensor (50 x 50 mm). Cada tarjeta (sense_agua, sense_peso...) solo describe su circuito.

Puerto AP SENSE (JST XH de 6 patas, cable 1 a 1, hasta 1 m; más largo está por probar):
  1 = 24 V (la entrada del módulo, 12-30 V, con rearmable de 100 mA)   2 = 5 V (rearmable de 100 mA)   3 = 0 V
  4 = SDA   5 = SCL (I2C a 5 V, 100 kHz; las resistencias están en la base)   6 = PULSO (colector abierto, activo en 0)
Todas llevan una memoria M24C02 en 0x50 con quién es (modelo, serie), su calibración y una suma de comprobación: firmware/APRack/sense.h.
La memoria IDENTIFICA y calibra; no es una cerradura: no impide que alguien la copie.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools"))
import placa  # noqa: E402

R06 = "Resistor_SMD:R_0603_1608Metric"
C06, C08 = "Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric"
R, C = "Device:R", "Device:C"
LED06 = "LED_SMD:LED_0603_1608Metric"
SMA = "Diode_SMD:D_SMA"
SOIC8, SOIC14, SOIC16 = "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"
KF2 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
KF3 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal"
XH6 = "Connector_JST:JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical"
SYM6 = "Connector_Generic:Conn_01x06"
PUERTO = {"1": "V24", "2": "V5", "3": "GND", "4": "SDA", "5": "SCL", "6": "PUL"}
W = H = 50.0
HOLES = [(3.5, 3.5), (46.5, 3.5), (3.5, 46.5), (46.5, 46.5)]


def borna(ref, redes, func):
    n = len(redes)
    return (ref, "KF128-5.08-%dP" % n, "Connector:Screw_Terminal_01x0%d" % n, KF2 if n == 2 else KF3, {str(i + 1): r for i, r in enumerate(redes)}, func)


def ads(ref, ain, func):
    return (ref, "ADS1115IDGSR", "Analog_ADC:ADS1115IDGS", "Package_SO:TSSOP-10_3x3mm_P0.5mm",
            {"1": "GND", "2": None, "3": "GND", "4": ain[0], "5": ain[1], "6": ain[2], "7": ain[3], "8": "V5", "9": "SDA", "10": "SCL"}, func)


def nau(ref, in_n, in_p, in2_n, in2_p, func):
    """NAU7802 (sin símbolo en KiCad: se dibuja como conector de 2 x 8 con la numeración del encapsulado). DVDD = 5 V; AVDD = 3.3 V de su propio regulador."""
    return (ref, "NAU7802SGI", "Connector_Generic:Conn_02x08_Counter_Clockwise", SOIC16,
            {"1": "AVDD", "2": in_n, "3": in_p, "4": in2_n, "5": in2_p, "6": "VBG", "7": "GND", "8": "GND", "9": "GND", "10": "GND", "11": None, "12": None,
             "13": "SCL", "14": "SDA", "15": "V5", "16": "AVDD"}, func)


def armar(g, proyecto, nombre, nota, piezas, pos, usa_pul=False, usa_24=False, **mas):
    """Completa el módulo de la tarjeta (g = globals())."""
    import uuid
    puerto = dict(PUERTO)
    if not usa_pul: puerto["6"] = None
    if not usa_24: puerto["1"] = None
    c = [("J1", "AP SENSE", SYM6, XH6, puerto, "Puerto AP SENSE: 1 = 24 V, 2 = 5 V, 3 = 0 V, 4 = SDA, 5 = SCL, 6 = PULSO"),
         ("U1", "M24C02-WMN6TP", "Memory_EEPROM:M24C02-WMN", SOIC8, {"1": "GND", "2": "GND", "3": "GND", "4": "GND", "5": "SDA", "6": "SCL", "7": "GND", "8": "V5"},
          "Memoria de identidad y calibración (0x50)"),
         ("C1", "100nF", C, C06, {"1": "V5", "2": "GND"}, "Desacoplo de la memoria"),
         ("C2", "10uF", C, C08, {"1": "V5", "2": "GND"}, "Reserva de 5 V"),
         ("R1", "4.7k", R, R06, {"1": "V5", "2": "LON"}, "LED de energía"), ("D1", "VERDE", "Device:LED", LED06, {"1": "GND", "2": "LON"}, "Tarjeta con energía")]
    p = {"J1": (18.75, 44.6, 0), "U1": (12.0, 35.5, 0), "C1": (17.0, 35.5, 90), "C2": (33.5, 36.4, 90), "R1": (39.5, 39.0, 90), "D1": (42.0, 39.0, 90)}
    p.update(pos)
    base = dict(PROJECT=proyecto, NS=uuid.uuid5(uuid.UUID("0f6a2c1e-5b7d-4e93-9a41-7c8d2e5f1b60"), proyecto), W=W, H=H, HOLES=HOLES, RADIO_ESQUINA=2.0,
                C_=c + piezas, POS=p, NETCLASS={"Media": (0.5, 0.2, ["V5", "V24"])}, LETREROS=True, COSTURA=6.0, PAPER="A3",
                SILK=[("AP SENSE " + nombre, 25.0, 30.6, 1.1, "F"), ("AP ELECTRIC AP SENSE %s rev A - CONCEPTO" % nombre, 25.0, 25.0, 0.9, "B"), (nota, 25.0, 27.5, 0.8, "B")],
                FLAGS=[(r, 60.96 + 20.32 * i, 20.32) for i, r in enumerate(["GND", "V5"] + (["V24"] if usa_24 else []) + mas.pop("BANDERAS", []))],
                NOTES=[(150.0, 15.0, "AP Electric Industrial · AP Sense %s rev A (CONCEPTO). Se conecta al puerto AP SENSE del módulo AP Sense 8." % nombre)],
                TITLE="AP Electric Industrial · AP Sense %s rev A (CONCEPTO)" % nombre, SUBTITLES=["Placa de 2 capas, 1 oz (JLCPCB)", "Estado: concepto. Nada medido"],
                COMPANY="PCB 50 x 50 mm, 2 capas, 1 oz", OCULTAR_REF=tuple(x[0] for x in c + piezas if x[0][0] in "J"))
    base["ROOT_UUID"] = str(uuid.uuid5(base["NS"], "hoja"))
    for k, v in mas.items():
        base[k] = base[k] + v if isinstance(v, list) and k in base else ({**base[k], **v} if isinstance(v, dict) and k in base else v)
    g.update(base)
