"""Catálogo de piezas Basic/Preferred de JLCPCB (sin cargo de montaje por tipo) y asignación de códigos LCSC.

El catálogo (jlcpcb_catalogo.csv) sale de la biblioteca JLCPCB-KiCad-Library de CDFER (MIT), que trae cada pieza con su
código LCSC, clase, existencias y precio. Se actualiza con:  bash tools/descargar_biblioteca_jlcpcb.sh

    from jlcpcb import buscar
    buscar("10uF 50V", "C_1206_3216Metric")  ->  {"lcsc": "C13585", "clase": "Basic Component", ...}  o  None
"""
import csv, os, re

_CAT = None
_UNID = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "µ": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6, "": 1.0}


# Piezas que no vienen en el catálogo Basic/Preferred (casi todas "Extended": ~3 USD de montaje por tipo).
# Códigos conocidos; confirmar existencias en jlcpcb.com/parts antes de pedir.
CONOCIDOS = {
    ("ESP32-C3-WROOM-02", "ESP32-C3-WROOM-02"): ("C2934560", "Extended"),
    ("ESP32-C3-WROOM-02", "ESP32-C3-WROOM-02_JLC"): ("C2934560", "Extended"),
    ("USBLC6-2SC6", "SOT-23-6"): ("C7519", "Extended"),
    ("USB-C", "USB_C_Receptacle_HRO_TYPE-C-31-M-12"): ("C165948", "Extended"),
    ("AP63203WU", "TSOT-23-6"): ("C780769", "Extended"),
    ("VERDE", "LED_0603_1608Metric"): ("C72043", "Basic Component"),
    ("LTV-217-B", "SOP-4_4.4x2.6mm_P1.27mm"): ("C115450", "Basic Component"),        # LTV-217-B-G en el catálogo
    # Extended verificadas en lcsc.com / jlcpcb.com (octubre 2026); revisar existencias al pedir
    ("INA238", "VSSOP-10_3x3mm_P0.5mm"): ("C2868250", "Extended"),
    ("LMR16006XDDC", "SOT-23-6"): ("C87080", "Extended"),
    ("UCC27524D", "SOIC-8_3.9x4.9mm_P1.27mm"): ("C465729", "Extended"),
    ("AL8860MP", "MSOP-8-1EP_3x3mm_P0.65mm_EP1.5x1.8mm"): ("C500782", "Extended"),
    ("TMP1075D", "SOIC-8_3.9x4.9mm_P1.27mm"): ("C2878381", "Extended"),
    ("SP3485EN", "SOIC-8_3.9x4.9mm_P1.27mm"): ("C8963", "Basic"),            # SP3485EN-L/TR (RS-485 a 3.3 V)
    ("BSC028N06LS3", "TDSON-8-1"): ("C534316", "Extended"),
    ("BSC016N06NS", "TDSON-8-1"): ("C454269", "Extended"),
    ("47uH", "L_Changjiang_FNR4030S"): ("C167888", "Extended"),           # FNR4030S470MT
    ("47uH", "L_Changjiang_FNR6045S"): ("C168087", "Extended"),           # FNR6045S470MT
    ("4.7uH", "L_Changjiang_FNR4030S"): ("C167874", "Extended"),          # FNR4030S4R7MT
    ("330uF 50V", "CP_Elec_10x10.5"): ("C2687701", "Extended"),           # RVT1H331M1010 (10 x 10.2 mm)
    ("3A", "Fuse_1206_3216Metric"): ("C355685", "Extended"),              # JK 12 100.3, rápido
    ("nSMD010", "Fuse_1206_3216Metric"): ("C70065", "Extended"),          # TECHFUSE rearmable 100 mA, 60 V, 100 A máx., 1.6-15 ohm (jlcpcb.com, 25-dic-2026)
    ("1mR 2512 2W", "R_2512_Kelvin_NetTie"): ("C2924520", "Extended"),    # HoJLR2512-2W-1mR-1%-75ppm
    ("0R1", "R_1206_Kelvin_NetTie"): ("C25334", "Basic Component"),       # UNI-ROYAL 1206W4F100LT5E, 0.1 ohm 1 %
    ("TSOP38238", "Vishay_MINICAST-3Pin"): ("C141632", "Extended"),
    ("B1212S-1WR3", "Converter_DCDC_Murata_MEE1SxxxxSC_THT"): ("C49260979", "Extended"),
    ("SRD-12VDC-SL-C", "Relay_SPDT_SANYOU_SRD_Series_Form_C"): ("C30431", "Extended"),
    ("74HCT125D", "SOIC-14_3.9x8.7mm_P1.27mm"): ("C5962", "Extended"),          # Nexperia 74HCT125D,653
    ("TCA9554PWR", "TSSOP-16_4.4x5mm_P0.65mm"): ("C477924", "Extended"),        # TI, expansor I2C 8 bits
    ("NCV8406ASTT3G", "SOT-223-3_TabPin2"): ("C459816", "Extended"),         # onsemi, lado bajo protegido 65 V 7 A
    ("78L05G-AB3-R", "SOT-89-3"): ("C71136", "Basic Component"),               # UTC, 5 V 100 mA (entrada hasta 30 V)
    ("TJA1051T/3", "SOIC-8_3.9x4.9mm_P1.27mm"): ("C38695", "Extended"),        # NXP, transceptor CAN con VIO 3.3 V
    ("ADS1115IDGSR", "TSSOP-10_3x3mm_P0.5mm"): ("C37593", "Extended"),          # TI, ADC 16 bits I2C (VSSOP-10)
    ("PCA9685PW", "TSSOP-28_4.4x9.7mm_P0.65mm"): ("C2678753", "Extended"),      # NXP PCA9685PW,118: 16 PWM de 12 bits I2C
    ("LM324DT", "SOIC-14_3.9x8.7mm_P1.27mm"): ("C71035", "Basic Component"),     # ST, 4 amplificadores (0-10 V)
    # red de 127/220 V (verificadas en lcsc.com / jlcpcb.com, octubre 2026)
    ("IRM-20-24", "Converter_ACDC_MeanWell_IRM-20-xx_THT"): ("C194964", "Extended"),  # Mean Well 24 V 0.9 A, 85-264 VCA
    ("T2A 250VCA", "Fuse_2410_6125Metric"): ("C2838939", "Extended"),   # prosemi 2410LC-2A, retardo, 50 A a 250 VCA
    ("10D471K", "RV_Disc_D12mm_W5mm_P7.5mm"): ("C317795", "Extended"),   # COV 10D471K, 300 VCA, 67 J
    ("KF128-5.08-2P", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"): ("C474952", "Extended"),
    ("KF128-5.08-3P", "TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal"): ("C474953", "Extended"),
    ("SRD-24VDC-SL-C", "Relay_SPDT_SANYOU_SRD_Series_Form_C"): ("C15840", "Extended"),   # Songle, 10 A 250 VCA
    # AP Electric 7R Tour / AP Home (verificadas en lcsc.com / jlcpcb.com por búsqueda, octubre 2026; ver ARQUITECTURA.md)
    ("G2RL-1A-E DC24", "Relay_SPST_Omron_G2RL-1A-E"): ("C231362", "Extended"),         # Omron, 16 A 250 VCA, bobina 24 V
    ("G2RL-1-E DC24", "Relay_SPDT_Omron_G2RL-1-E"): ("C6048328", "Extended"),          # Omron, conmutado NA/NC, 16 A 24 VCC resistivo, bobina 24 V (lcsc.com, dic-2026; pocas existencias)
    ("SMAJ33CA", "D_SMA"): ("C19077549", "Preferred Component"),                       # supresor bidireccional 33 V 400 W
    ("G2RL-1A-E-HA DC5", "Relay_SPST_Omron_G2RL-1A-E"): ("C1139035", "Extended"),      # Omron, 16 A, bobina 5 V
    ("HF46F-G/5-HS1", "Relay_SPST_Hongfa_HF46F-G"): ("C165255", "Extended"),          # Hongfa, 10 A 250 VCA, bobina 5 V (lcsc.com, dic-2026)
    ("HF46F/24-HS1", "Relay_SPST_Hongfa_HF46F-G"): ("C5116035", "Extended"),          # Hongfa, 5 A, bobina 24 V (jlcpcb.com, 27-dic-2026: 30616 piezas)
    ("NAU7802SGI", "SOIC-16_3.9x9.9mm_P1.27mm"): ("C2614351", "Extended"),           # Nuvoton, convertidor de 24 bits para celda de carga (1747 piezas)
    ("TCA9548APWR", "TSSOP-24_4.4x7.8mm_P0.65mm"): ("C130026", "Extended"),          # TI, selector I2C de 8 ramas (14672 piezas)
    ("74HC14D", "SOIC-14_3.9x8.7mm_P1.27mm"): ("C5605", "Basic Component"),          # Nexperia 74HC14D,653
    ("3.3k 0.1%", "R_0603_1608Metric"): ("C309653", "Extended"),                    # Yageo RT0603BRD073K3L
    ("100 0.1%", "R_0603_1608Metric"): ("C122970", "Extended"),                      # Yageo RT0603BRD07100RL
    ("SMAJ5.0CA", "D_SMA"): ("C78402", "Extended"),                                  # supresor bidireccional 5 V
    ("SMF05C", "SOT-363_SC-70-6"): ("C15879", "Extended"),                           # onsemi SMF05CT1G, 5 líneas
    ("BAT54S", "SOT-23"): ("C47546", "Extended"),                                    # Nexperia BAT54S,215
    ("HLK-2M05", "Converter_ACDC_Hi-Link_HLK-2Mxx_30x16"): ("C209909", "Extended"),   # Hi-Link 5 V 400 mA (lcsc.com, dic-2026)
    ("ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1"): ("C2913198", "Extended"),                 # Espressif N8 (lcsc.com, dic-2026)
    ("IRM-03-5", "Converter_ACDC_MeanWell_IRM-03-xx_THT"): ("C6969425", "Extended"),   # Mean Well 5 V 600 mA
    ("LTV-814S", "SMDIP-4_W9.53mm"): ("C108051", "Extended"),                          # LTV-814S-TA1-A, entrada CA
    ("CA-IS3092W", "SOIC-16W_7.5x10.3mm_P1.27mm"): ("C2890051", "Extended"),          # Chipanalog, RS-485 aislado con fuente
    ("DSWB08LHGET", "SW_DIP_SPSTx08_Slide_9.78x22.5mm_W7.62mm_P2.54mm"): ("C99413", "Extended"),
    ("ULN2003ADR", "SOIC-16_3.9x9.9mm_P1.27mm"): ("C7512", "Basic Component"),
    ("SMBJ33A", "D_SMB"): ("C19077586", "Preferred Component"),
    # 7R Tour rev B: reloj de tiempo real (verificadas en lcsc.com / jlcpcb.com por búsqueda, octubre 2026)
    # AP PLC C24 (octubre 2026): códigos confirmados en lcsc.com; revisar existencias al pedir
    ("W5500", "LQFP-48_7x7mm_P0.5mm"): ("C32843", "Extended"),                    # WIZnet, Ethernet por SPI
    ("HR911105A", "RJ45_Hanrun_HR911105A_Horizontal"): ("C12074", "Extended"),    # Hanrun, RJ45 con magnéticos y LED, de patas
    ("25MHz", "Crystal_SMD_3225-4Pin_3.2x2.5mm"): ("C331600", "Extended"),        # TXC 7V25000025, 18 pF
    ("PCF8563T/5,518", "SOIC-8_3.9x4.9mm_P1.27mm"): ("C7440", "Extended"),               # NXP, RTC I2C
    ("32.768kHz 12.5pF", "Crystal_SMD_3215-2Pin_3.2x1.5mm"): ("C32346", "Extended"),     # Epson Q13FC13500004, 12.5 pF
    # PLC Cerebro y PLC Fuerza (diciembre 2026): códigos vistos en lcsc.com; revisar existencias al pedir
    ("BTT6010-1ERA", "Infineon_PG-TDSO-14_3.9x8.65mm_P1.27mm_EP2.65x6.4mm"): ("C534858", "Extended"),      # Infineon PROFET, 9 A nominales
    ("MX1016B-10.16-02P", "TerminalBlock_Maixu_MX1016B_1x02_P10.16mm"): ("C5188532", "Extended"),          # borna de entrada, existencia baja (352)
    ("KF7620-7.62-2P", "TerminalBlock_KEFA_KF7620_1x02_P7.62mm"): ("C475104", "Extended"),
    ("TPS54360DDA", "SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.71x3.4mm_ThermalVias"): ("C44377", "Extended"),
    ("8.2uH", "L_Changjiang_FXL0630"): ("C167222", "Extended"),
    ("SS510", "D_SMA"): ("C18199171", "Extended"),
    ("SMCJ33A", "D_SMC"): ("C42371548", "Extended"),
    ("AO3401A", "SOT-23"): ("C15127", "Basic Component"),
    ("6.8nF", "C_0603_1608Metric"): ("C1631", "Extended"), ("47pF", "C_0603_1608Metric"): ("C1671", "Extended"),
    ("13k", "R_0603_1608Metric"): ("C22797", "Extended"), ("160k", "R_0603_1608Metric"): ("C22813", "Extended"), ("510k", "R_0603_1608Metric"): ("C23192", "Extended"),
    ("82k", "R_0603_1608Metric"): ("C23254", "Extended"), ("68k", "R_0603_1608Metric"): ("C23231", "Extended"), ("27", "R_0603_1608Metric"): ("C25190", "Extended"),
    ("22k", "R_0603_1608Metric"): ("C31850", "Extended"), ("150", "R_0805_2012Metric"): ("C17471", "Extended"),
    ("BAT54C", "SOT-23"): ("C181200", "Extended"),                                       # Hottech, 2 Schottky cátodo común
}

# Piezas cuyo valor es una etiqueta ("RESET", "MODO / BOOT"): se reconocen por la huella.
POR_HUELLA = {
    "SW_Push_1P1T_XKB_TS-1187A": ("C318884", "Basic Component"),     # botón 5.1 x 5.1 mm, 160 gf
    "PinSocket_2x08_P2.54mm_Vertical": ("C30734", "Extended"),          # zócalo 2x8, 8.5 mm de alto
    "PinHeader_2x08_P2.54mm_Vertical": ("C68234", "Extended"),
    "PinSocket_1x14_P2.54mm_Vertical": ("C2905420", "Extended"),        # zócalo de la pantalla, 8.5 mm de alto
    "PinHeader_1x04_P2.54mm_Vertical": ("C5116483", "Extended"),
    "PinHeader_1x02_P2.54mm_Vertical": ("C5116481", "Extended"),        # ZHOURI 2.54-1*2
    "JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal": ("C160404", "Extended"),
    "Fuseholder_Blade_Mini_Keystone_3568": ("C3206956", "Extended"),    # Keystone 3568
    # clema de 2 polos 5.08 mm: KEFA KF128-5.08-2P (misma separación que la Phoenix MKDS 3)
    "TerminalBlock_Phoenix_MKDS-3-2-5.08_1x02_P5.08mm_Horizontal": ("C474952", "Extended"),
    "TerminalBlock_Phoenix_MKDS-3-3-5.08_1x03_P5.08mm_Horizontal": ("C474953", "Extended"),   # KEFA KF128-5.08-3P
    # AP CONNECT: conectores con cable en lugar de borneras (códigos verificados en lcsc.com / jlcpcb.com)
    "AMASS_XT60PW-M_1x02_P7.20mm_Horizontal": ("C98732", "Extended"),   # XT60PW-M, 30 A
    "JST_VH_B2P-VH_1x02_P3.96mm_Vertical": ("C160315", "Extended"),      # JST B2P-VH, 10 A por pata
    "JST_VH_B3P-VH_1x03_P3.96mm_Vertical": ("C160316", "Extended"),      # JST B3P-VH
    "JST_VH_B4P-VH_1x04_P3.96mm_Vertical": ("C160317", "Extended"),      # JST B4P-VH (2 patas + y 2 patas -: 20 A)
    "JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical": ("C158012", "Extended"),    # JST B2B-XH-A, 3 A
    "JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical": ("C144394", "Extended"),    # JST B3B-XH-A
    "JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical": ("C144397", "Extended"),    # JST B6B-XH-A (AP SENSE)
    "JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical": ("C144395", "Extended"),    # JST B4B-XH-A
}


def catalogo():
    global _CAT
    if _CAT is None:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jlcpcb_catalogo.csv"), newline="") as f:
            _CAT = list(csv.DictReader(f))
    return _CAT


def _num(txt):
    """'4.7k' -> 4700, '0R1' -> 0.1, '100nF' -> 1e-7, '10kΩ' -> 1e4, '100mΩ' -> 0.1."""
    t = txt.strip().replace("Ω", "").replace("F", "").replace("ohm", "")
    m = re.match(r"^(\d+)R(\d+)$", t)
    if m:
        return float(m.group(1) + "." + m.group(2))
    m = re.match(r"^(\d+(?:\.\d+)?)\s*([pnuµmkM]?)$", t)
    if m:
        return float(m.group(1)) * _UNID[m.group(2)]
    m = re.match(r"^(\d+)([pnuµkM])(\d+)$", t)          # 4k7, 2u2
    if m:
        return float(m.group(1) + "." + m.group(3)) * _UNID[m.group(2)]
    return None


def _encapsulado(huella):
    m = re.search(r"_(0201|0402|0603|0805|1206|1210|2010|2512)_", huella + "_")
    return m.group(1) if m else None


def _voltaje(desc):
    m = re.match(r"^(\d+(?:\.\d+)?)V\b", desc)
    return float(m.group(1)) if m else 0.0


def _orden(r):
    return (0 if r["clase"].startswith("Basic") else 1, -int(r["stock"] or 0))


_PAQ = {"D_SMA": "SMA", "D_SMB": "SMB", "D_SOD-123": "SOD-123", "SOT-23": "SOT-23", "SOT-23-6": "SOT-23-6",
        "SOT-23-5": "SOT-23-5", "LED_0603": "0603", "LED_0805": "0805"}


def buscar(valor, huella):
    cat = catalogo()
    v = valor.strip()
    if (v, huella) in CONOCIDOS or huella in POR_HUELLA:
        lcsc, clase = CONOCIDOS.get((v, huella)) or POR_HUELLA[huella]
        return {"lcsc": lcsc, "clase": clase, "parte": v, "huella": huella, "descripcion": "lista CONOCIDOS"}
    enc = _encapsulado(huella)
    if huella.startswith("R_") and enc:                              # resistencias
        x = _num(v.split()[0])
        if x is None:
            return None
        c = [r for r in cat if r["categoria"].startswith("Resistors") and r["huella"] == "R_" + enc
             and _num(r["valor"]) is not None and abs(_num(r["valor"]) - x) <= 0.005 * max(x, 1e-6)]
        return sorted(c, key=_orden)[0] if c else None
    if huella.startswith("C_") and enc:                              # capacitores cerámicos
        partes = v.split()
        x = _num(partes[0])
        vmin = float(partes[1].rstrip("V")) if len(partes) > 1 and partes[1].endswith("V") else 10.0
        if x is None:
            return None
        c = [r for r in cat if r["categoria"].startswith("Capacitors") and r["huella"] == "C_" + enc
             and _num(r["valor"]) is not None and abs(_num(r["valor"]) - x) <= 0.01 * x
             and _voltaje(r["descripcion"]) >= vmin]
        return sorted(c, key=lambda r: (_orden(r)[0], _voltaje(r["descripcion"]), _orden(r)[1]))[0] if c else None
    if huella.startswith("LED_") and enc:                            # LED indicadores por color
        color = {"ROJO": "Red", "VERDE": "Green", "LED": "Red", "AZUL": "Blue", "AMARILLO": "Yellow"}.get(v.upper())
        c = [r for r in cat if r["huella"].endswith(enc) and "LED" in r["descripcion"]
             and color and (color in r["descripcion"] or (color == "Green" and "Emerald" in r["descripcion"]))]
        return sorted(c, key=_orden)[0] if c else None
    paq = next((p for k, p in _PAQ.items() if huella.startswith(k)), None)   # semiconductores por número de parte
    v = v.split()[0]                                                 # "MMSZ5242B 12V" -> "MMSZ5242B"
    c = [r for r in cat if r["parte"].upper() == v.upper() and (paq is None or paq in r["huella"])]
    return sorted(c, key=_orden)[0] if c else None


def construir(carpeta_simbolos, salida=None):
    """Rehace jlcpcb_catalogo.csv desde los .kicad_sym de la biblioteca JLCPCB-KiCad-Library (una fila por pieza)."""
    import glob
    salida = salida or os.path.join(os.path.dirname(os.path.abspath(__file__)), "jlcpcb_catalogo.csv")
    filas = []
    for f in sorted(glob.glob(os.path.join(carpeta_simbolos, "*.kicad_sym"))):
        for bloque in re.split(r'\n\t\(symbol "', open(f, encoding="utf-8").read())[1:]:
            pr = dict(re.findall(r'\(property "([^"]+)" "([^"]*)"', bloque))
            if not pr.get("LCSC"):
                continue
            filas.append([pr["LCSC"], pr.get("Class", ""), pr.get("Part", ""), pr.get("Manufacturer", ""),
                          pr.get("Value", ""), pr.get("Footprint", "").split(":")[-1], pr.get("Stock", "0"),
                          pr.get("Price", ""), pr.get("Category", ""), pr.get("Description", "")])
    with open(salida, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["lcsc", "clase", "parte", "fabricante", "valor", "huella", "stock", "precio", "categoria",
                    "descripcion"])
        w.writerows(filas)
    return len(filas)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "construir":
        print(construir(sys.argv[2]), "piezas")
    elif len(sys.argv) > 2:
        print(buscar(sys.argv[1], sys.argv[2]))
    else:
        print("uso: python3 jlcpcb.py construir <carpeta symbols>  |  python3 jlcpcb.py <valor> <huella>")
