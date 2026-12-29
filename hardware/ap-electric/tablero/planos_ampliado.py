#!/usr/bin/env python3
"""Planos del tablero ampliado (600 x 1000 mm): lo de planos.py más el AP Relé 16, el AP Sense 8, cinco tarjetas y la regleta X4.
Uso: python3 planos_ampliado.py [--revisar]   Escribe laboratorio/web/planos_ampliado_es.html y planos_ampliado_en.html."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import planos as P
from planos import X, D, R, N, B, G, V, NA
HB = P.HB; W = P.W
EV, OTRO = X("Válvula %d", "Valve %d"), X("Otro equipo", "Other equipment")
CS = X("cable AP SENSE", "AP SENSE cable"); BL = X("malla", "shield")
P.CABLES[CS[0]] = ("24 × 6", "1-6", X("sensor", "sensor"))

# ------------------------------------------------ equipos y tarjetas: clave, conector del Sense 8, bornas de campo (borna, letrero, red de la placa)
PTO = HB.PUERTO_SENSE
TARJ = {"pulso": ("SL", "AP_SENSE_PULSO", X("Pulso", "Pulse"), X("Caudalímetro PNP", "PNP flow meter"), [("J2:1", "24 V", "/V24"), ("J2:2", "S", "/SIG"), ("J2:3", "0 V", "/GND")]),
        "agua": ("SA", "AP_SENSE_AGUA", X("Agua", "Water"), X("Electrodos", "Probes"), [("J2:1", "1", "/E1"), ("J2:2", "2", "/E2"), ("J2:3", "3", "/E3"), ("J3:1", "4", "/E4"), ("J3:2", "COM", "/COMA")]),
        "peso": ("SP", "AP_SENSE_PESO", X("Peso", "Weight"), X("Celda de carga", "Load cell"), [("J2:1", "E+", "/AVDD"), ("J2:2", "S+", "/SP"), ("J2:3", "S-", "/SN"), ("J3:1", "E-", "/GND"), ("J3:2", X("malla", "shield"), "/GND")]),
        "temp": ("ST", "AP_SENSE_TEMP", X("Temperatura", "Temperature"), X("PT100 de 3 hilos", "3-wire PT100"), [("J2:1", "A", "/TA"), ("J2:2", "B1", "/TB"), ("J2:3", "B2", "/GND")]),
        "corriente": ("SC", "AP_SENSE_CORRIENTE", X("Corriente", "Current"), X("Pinza de 1 V", "1 V clamp"), [("J2:1", "P1", "/CT1"), ("J2:2", "P2", "/VMED"), ("J2:3", X("malla", "shield"), "/GND")])}
ORDEN = sorted(TARJ, key=PTO.get)
P.PLACAS.update({"RL": "rl16/kicad/AP_RL16.kicad_pcb", "SE": "sen8/kicad/AP_SEN8.kicad_pcb"}); P.PLACAS.update({t[0]: "sense_%s/kicad/%s.kicad_pcb" % (k, t[1]) for k, t in TARJ.items()})
HB.BORNAS.update(HB.BORNAS_4)

# ------------------------------------------------ hilos que se agregan
W[:] = [w for w in W if not (w[0].__class__ is str and w[0].startswith("FZ:JL2:"))]                # la cadena de datos ya no va del Fuerza al puerto: sigue por los módulos
for i, (a, b) in enumerate((("FZ:JL2", "RL:JL1"), ("RL:JL2", "SE:JL1"), ("SE:JL2", "XP1"))):
    for k, n in enumerate(("SEN%d" % (2 + i), "RSB", "RSA", "0VS")): W.append(("%s:%d" % (a, k + 1), "%s:%d" % (b, k + 1), 22, NA, n, None))
    P.REDES["SEN%d" % (2 + i)] = ("/SENSE_OC", "/SENSE_IC")
P.PROT["F3"] = 2
W += [("X0:F2b", "RL:J1:1", 18, R, "24D", "F2"), ("RL:J1:1", "SE:J1:1", 18, R, "24D", "F2"), ("X0:1", "X4:1", 14, N, "0V", "F3"), ("X4:1", "RL:J1:2", 18, N, "0V", "F2"), ("X4:10", "SE:J1:2", 18, N, "0V", "F2"),
      ("X0:F2a", "X4:F3a", 12, R, "24A", "QF2"), ("X4:F3b", "RL:J6:2", 18, R, "24E", "F3")] + [("RL:J%d:2" % (6 + b), "RL:J%d:2" % (7 + b), 18, R, "24E", "F3") for b in range(3)]
rele = lambda n: "RL:J%d:%d" % (6 + (n - 1) // 2, 3 if n % 2 else 1)                               # orden real de la placa: R(par) · C · R(impar)
for n in range(1, 9): ev = X(*(t % n for t in EV)); W += [(rele(n), ev + (":1",), 18, G, "R%d" % n, "F3"), ("X4:%d" % (n + 1), ev + (":2",), 18, N, "0V", "F3")]
for n in range(9, 17): W.append((rele(n), OTRO + (":R%d" % n,), 18, G, "R%d" % n, None))
for b in range(4, 8): W.append(("RL:J%d:2" % (6 + b), OTRO + (":C%d-%d" % (2 * b + 1, 2 * b + 2),), 18, G, "C%d" % (b + 1), None)); P.REDES["C%d" % (b + 1)] = "/CM%d" % (b + 1)
P.REDES.update({"R%d" % n: "/R%d" % n for n in range(1, 17)}); P.REDES.update({"24E": tuple("/CM%d" % k for k in range(1, 5)), "24D": "/VIN_RAW"})
for k in ORDEN:
    c, _, nom, campo, bs = TARJ[k]; p = PTO[k]
    for q, (n, a, b) in enumerate((("V", "/P%dV", "/V24"), ("5", "/P%d5", "/V5"), ("G", "/GND", "/GND"), ("D", "/SD%d", "/SDA"), ("C", "/SC%d", "/SCL"), ("U", "/PU%d", "/PUL"))):
        W.append(("SE:J%d:%d" % (2 + p, q + 1), "%s:J1:%d" % (c, q + 1), 24, CS, "P%d%s" % (p, n), None)); P.REDES["P%d%s" % (p, n)] = (a % p if "%" in a else a, b, "unconnected-(J1-Pin_%d-Pad%d)" % (q + 1, q + 1))
    for j, (t, letra, red) in enumerate(bs):
        n = "%s%d" % (c, j + 1); P.REDES[n] = red; let = letra if isinstance(letra, tuple) else (letra, letra); W.append(("%s:%s" % (c, t), tuple(campo[l] + ":" + let[l] for l in (0, 1)) + ("",), 22, BL if let[0] == "malla" else G, n, None))
P.PUENTES += [("X4:%d" % i, "X4:%d" % (i + 1), "0V") for i in range(1, 11)]
P.UNIDOS += [("%s:JL1:%d" % (m, i), "%s:JL2:%d" % (m, i)) for m in ("RL", "SE") for i in (2, 3, 4)]
P.CARGA = {"QF2": 13.0, "QF3": 3.0}                                                               # [H]: 9 A de cargas del Fuerza, 1 A de control, 3 A de módulos y válvulas, 3 A por el puerto
P.MAS_CALOR["ampliacion"] = 8.0                                                                    # 3.2 W de bobinas (calculado) y lo demás supuesto [H]
P.CAL["ampliacion"] = X("Relé 16, Sense 8 y tarjetas, supuesto en parte", "Relé 16, Sense 8 and cards, partly assumed")
F2 = {"6 sensores PNP": .18, "botones": .02, "Relé 16": .23, "Sense 8": .10, "8 puertos de sensor": .80}; VALV = .20      # amperes; [H] salvo las bobinas y el tope de los puertos


# ------------------------------------------------ dibujos
def d_reles(l):
    d = D(1040, 640, l, X("Diagrama del AP Relé 16: alimentación, ocho válvulas y ocho contactos secos", "AP Relé 16 diagram: supply, eight valves and eight dry contacts")); bx = lambda b: 296 + 96 * b
    d.caja(230, 110, 790, 80, "AP Relé 16", X("16 contactos hasta 30 V; entradas I1 a I8 libres", "16 contacts up to 30 V; inputs I1 to I8 spare"))
    d.hilo([(270, 110), (270, 60)], "r"); d.tx(262, 50, "X0:F2, 18", "end", "m"); d.tx(276, 104, "J1:1", c="m"); d.hilo([(330, 110), (330, 60)], "n"); d.tx(326, 50, "X4:1, 18", c="m"); d.tx(336, 104, "J1:2", c="m")
    d.hilo([(270, 78), (440, 78)], "r"); d.punto(270, 78); d.tx(446, 83, X("AP Sense 8, J1:1 (18); su 0 V sale de X4:10", "AP Sense 8, J1:1 (18); its 0 V comes from X4:10"), c="m")
    d.hilo([(50, 265), (90, 265)], "r"); d.tx(14, 250, "X0:F2, 12", c="m"); d.caja(90, 250, 100, 30, "F3  2 A", c="fu"); d.tx(90, 242, "X4", c="b"); d.hilo([(190, 265), (bx(3), 265)], "r"); d.tx(196, 258, "18", c="m")
    for b in range(8):
        x = bx(b); d.hilo([(x, 190), (x, 265 if b < 4 else 340)], "r" if b < 4 else "g"); b < 4 and d.punto(x, 265); d.tx(x, 183, "C", "middle", "m")
        for s, n in ((-28, 2 * b + 1), (28, 2 * b + 2)):
            d.hilo([(x + s, 190), (x + s, 340)], "g"); d.tx(x + s, 183, "R%d" % n, "middle", "m")
            if b < 4: d.caja(x + s - 23, 340, 46, 40, "EV%d" % n, c="fu"); d.hilo([(x + s, 380), (x + s, 430)], "n"); d.borna(x + s, 430, str(n + 1), 40)
        if b > 3: d.caja(x - 38, 340, 76, 40, "%d-%d" % (2 * b + 1, 2 * b + 2), c="fu")
    d.tx(bx(0) - 100, 452, "X4", "end", "b"); d.borna(bx(0) - 72, 430, "1", 40); d.hilo([(bx(0) - 72, 474), (bx(3) + 28, 474)], "n"); d.hilo([(bx(0) - 72, 430), (bx(0) - 72, 400), (110, 400)], "n"); d.tx(104, 405, "X0:1, 14", "end", "m"); d.tx(bx(0) - 28, 496, X("0 V unido", "common 0 V"), c="m")
    d.tx((bx(4) + bx(7)) / 2, 405, X("contactos secos hacia otro equipo", "dry contacts to other equipment"), "middle", "m"); d.tx((bx(4) + bx(7)) / 2, 424, X("cada circuito lleva su propio fusible, hasta 30 V", "each circuit needs its own fuse, 30 V max"), "middle", "m")
    for i, t in enumerate((X("Válvulas de 24 V CC de hasta 0.2 A cada una, si trabajan las ocho a la vez. F3 las cuida a todas.", "24 V DC valves, up to 0.2 A each with all eight on. F3 protects them all."),
                           X("Para señales débiles no: la hoja del relé pide cerca de 100 mA a 5 V para un buen contacto.", "Not for low-level signals: the relay datasheet asks for about 100 mA at 5 V."),
                           X("Nunca conectar 127 o 220 V: la placa no tiene las distancias. La corriente por contacto no está medida.", "Never connect 120 or 240 V: the board lacks the spacing. Contact current has not been measured."))): d.tx(20, 545 + 24 * i, t)
    return d.svg()


def d_sensores(l):
    d = D(1040, 560, l, X("Diagrama de sensores: AP Sense 8 y cinco tarjetas", "Sensor diagram: AP Sense 8 and five cards"))
    d.caja(20, 60, 1000, 80, "AP Sense 8", X("puertos 6, 7 y 8 libres", "ports 6, 7 and 8 spare"))
    for i, k in enumerate(ORDEN):
        c, _, nom, campo, bs = TARJ[k]; x = 25 + 201 * i; m = x + 93; d.hilo([(m, 140), (m, 230)], "o"); d.tx(m + 8, 160, "J%d" % (2 + PTO[k]), c="m"); d.tx(m + 8, 186, "24 × 6", c="m"); d.tx(m + 8, 222, "J1", c="m"); d.tx(m - 8, 186, X("Puerto %d" % PTO[k], "Port %d" % PTO[k]), "end", "b")
        d.caja(x, 230, 186, 70, X(*("AP Sense " + t for t in nom)), c); n = len(bs); p = 186 / n
        for j, (_, t, _) in enumerate(bs): d.borna(x + p * (j + .5), 300, t if len(bs) < 5 or not isinstance(t, tuple) else X("mal.", "sh."), p - 1); d.hilo([(x + p * (j + .5), 334), (x + p * (j + .5), 400)], "g")
        d.caja(x + 4, 400, 178, 44, campo, c="fu")
    for i, t in enumerate((X("El Pulso va en el puerto 1, 2 o 3: solo esos cuentan rápido. Con sensor PNP, su puente JP1 queda abierto.", "Pulse goes on port 1, 2 or 3: only those count fast. With a PNP sensor, its JP1 jumper stays open."),
                           X("Cable del puerto de hasta 1 m. La malla se une solo del lado de la tarjeta.", "Port cable up to 1 m. Connect the shield at the card end only."),
                           X("La pinza debe tener salida de 1 V, nunca de corriente. La coloca un electricista con el circuito apagado.", "The clamp must have a 1 V output, never a current output. An electrician installs it with the circuit off."))): d.tx(20, 485 + 24 * i, t)
    return d.svg()


def d_datos(l):
    d = D(1040, 480, l, X("Cadena de datos y direcciones que usa el programa", "Data chain and program addresses")); y = 60
    EQ = (("PLC Cerebro", "I1-I12", "Q1-Q8", "A1-A4"), ("PLC Fuerza", "I13-I20", "Q9-Q16", "A5-A12"), ("AP Relé 16", "I21-I28", "Q17-Q32", "–"), ("AP Sense 8", "I29-I36", "–", "A13-A20"))
    for i, (n, a, b, c) in enumerate(EQ):
        x = 20 + 215 * i; d.caja(x, y, 165, 56, n); d.hilo([(x + 165, y + 28), (x + 215, y + 28)], "o"); d.tx(x + 82, y + 80, X("entradas ", "inputs ")[l] + a, "middle", "m"); d.tx(x + 82, y + 100, X("salidas ", "outputs ")[l] + b, "middle", "m"); d.tx(x + 82, y + 120, X("analógicas ", "analog ")[l] + c, "middle", "m")
    d.caja(880, y, 140, 56, "XP1", X("puerto", "port")); d.tx(20, 44, X("Cable AP LINK de 4 hilos, 1 a 1: de SIGUE (JL2) a ENTRA (JL1)", "4-wire AP LINK cable, 1 to 1: from SIGUE (JL2) to ENTRA (JL1)"), c="m")
    d.tx(20, 222, X("Sensores", "Sensors"), c="b")
    for i, k in enumerate(ORDEN): d.caja(20 + 201 * i, 236, 186, 50, TARJ[k][2], "A%d" % (12 + PTO[k]), c="fu")
    d.tx(20, 326, X("Salidas del Relé 16", "Relé 16 outputs"), c="b"); d.tx(200, 326, X("R1 a R16 son Q17 a Q32. Las válvulas EV1 a EV8 son Q17 a Q24.", "R1 to R16 are Q17 to Q32. Valves EV1 to EV8 are Q17 to Q24."))
    for i, t in enumerate((X("JP2 y JP3 se cierran solo en el Cerebro. JP1 se cierra solo en el último equipo de la cadena: el Sense 8 si el puerto va vacío.", "Close JP2 and JP3 on the Cerebro only. Close JP1 only on the last unit: the Sense 8 when the port is unused."),
                           X("Si se cambia el orden del cable, cambian las direcciones. Apagar antes de conectar.", "Changing the cable order changes the addresses. Power off before connecting."),
                           X("Si se corta el cable, los módulos que siguen apagan sus salidas. No es una función de seguridad.", "If the cable is cut, modules past the break turn their outputs off. This is not a safety function."))): d.tx(20, 372 + 28 * i, t)
    return d.svg()


# ------------------------------------------------ materiales, textos y revisión
def cambia(ref, *nuevo): i = next(i for i, m in enumerate(P.MAT) if ref in (m[0], m[2][0])); P.MAT[i] = nuevo
cambia("F1, F2", "F1, F2, F3", 3, X("Borna portafusible con fusible", "Fuse terminal block with fuse"), X("2 A, para 12 AWG", "2 A, accepts 12 AWG"))
cambia("X1, X2", "X1, X2, X4", 37, X("Borna de paso: 12 grises y 25 azules", "Feed-through terminal: 12 gray, 25 blue"), "12 AWG")
cambia("Gabinete con platina, cerradura y ventana", "", 1, X("Gabinete con platina, cerradura y ventana", "Enclosure with back plate, lock and window"), X("600 × 1000 × 250 mm; tipo según el lugar", "600 × 1000 × 250 mm; type per location"))
cambia("Riel DIN de 35 mm", "", 5, X("Riel DIN de 35 mm", "35 mm DIN rail"), "480 mm"); cambia("Canaleta ranurada de 40 × 60 mm", "", 6, X("Canaleta ranurada de 40 × 60 mm", "Slotted duct, 40 × 60 mm"), X("cinco de 486 mm y una de 924 mm", "five of 486 mm, one of 924 mm"))
i = next(i for i, m in enumerate(P.MAT) if m[0] == "KM1, KM2"); PROTO = X("prototipo; lo entrega AP Electric", "prototype; supplied by AP Electric")
P.MAT[i:i] = [("RL", 1, "AP Electric AP Relé 16", PROTO), ("SE", 1, "AP Electric AP Sense 8", PROTO), (", ".join(TARJ[k][0] for k in ORDEN), 5, X("Tarjetas AP Sense: pulso, agua, peso, temperatura y corriente", "AP Sense cards: pulse, water, weight, temperature and current"), PROTO)]
P.MAT += [("", 5, X("Tope de riel", "DIN rail end stop"), "35 mm"), ("", 5, X("Cable AP SENSE con conector XH de 6 patas", "AP SENSE cable with 6-pin XH plugs"), X("hasta 1 m; lo entrega AP Electric", "up to 1 m; supplied by AP Electric")), ("", 4, X("Cable AP LINK de 4 hilos", "4-wire AP LINK cable"), PROTO)]
P.PREG.insert(5, X("Los módulos usan clips impresos en prototipo. ¿Qué clip metálico para riel recomiendan?", "Modules use 3D-printed clips in the prototype. Which metal DIN clip would you recommend?"))
P.NOM.update({"rl16": "AP Relé 16", "sen8": "AP Sense 8"}); P.NOM.update({"sense_" + k: TARJ[k][0] for k in TARJ})
P.PREG[1] = X("Los dos PLC, los módulos y las tarjetas son prototipos sin certificar. ¿Cómo los tratarían dentro del tablero?", "Both PLCs, the modules and the cards are uncertified prototypes. How would you treat them in the panel?")
P.C.update(refs=X("Los números junto a los hilos son el calibre AWG, todos de cobre. CB, FZ, RL y SE son el Cerebro, el Fuerza, el Relé 16 y el Sense 8; SL, SA, SP, ST y SC son las tarjetas. Lo que sigue es la borna de cada placa.", "Numbers next to wires are AWG sizes, all copper. CB, FZ, RL and SE are the Cerebro, Fuerza, Relé 16 and Sense 8; SL, SA, SP, ST and SC are the cards. What follows is the terminal on each board."), grande=True, archivo="planos_ampliado", pestana=X("Planos del tablero ampliado", "AP Large Panel Drawings"), titulo=X("Tablero AP ampliado, planos para cotizar", "AP large control panel, drawings for quotation"), gabinete="600 × 1000 × 250 mm",
           reparto=X("9 A para cargas del Fuerza, 1 A de control, 3 A para módulos y válvulas, 3 A para el puerto", "9 A Fuerza loads, 1 A control, 3 A modules and valves, 3 A port"),
           libres=X("Cerebro I3, I10 a I12, AI3 y AI4; Fuerza I1 a I8; Relé 16 I1 a I8; puertos 6 a 8 del Sense 8", "Cerebro I3, I10 to I12, AI3 and AI4; Fuerza I1 to I8; Relé 16 I1 to I8; Sense 8 ports 6 to 8"),
           puentes=X("Puentes: X0 1 a 4, X2 1 a 3, X2 12 a 14, X3 1 a 4 y X4 1 a 11. X4:11 queda libre.", "Jumpers: X0 1-4, X2 1-3, X2 12-14, X3 1-4 and X4 1-11. X4:11 is spare."))
P.C["hojas"][3:3] = [(X("Relés", "Relays"), d_reles), (X("Sensores", "Sensors"), d_sensores), (X("Datos y direcciones", "Data and addresses"), d_datos)]
revisar0 = P.revisar


def revisar():
    HB.medida(True); mal = revisar0(); HB.medida(False); ok = lambda c, t: (print("  %s %s" % ("bien " if c else "FALLA", t)), None if c else mal.append(t))
    s = sum(F2.values()); ok(s <= .8 * P.PROT["F2"], "F2 lleva %.2f A, 80 %% de 2 A o menos" % s); ok(8 * VALV <= .8 * P.PROT["F3"] + 1e-9, "F3 lleva %.1f A con las ocho válvulas" % (8 * VALV))
    ok(s + 8 * VALV <= 3.0, "módulos, sensores y válvulas caben en los 3 A del reparto (%.2f A)" % (s + 8 * VALV)); ok(PTO["pulso"] <= 3, "la tarjeta de pulso va en un puerto que cuenta rápido")
    n = [m for m in HB.BORNAS if m.startswith("X4:")]; ok(len(n) == 12, "X4 tiene un portafusible y %d bornas de 0 V" % (len(n) - 1)); return mal


P.revisar = revisar
if __name__ == "__main__": sys.exit(P.main())
