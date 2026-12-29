#!/usr/bin/env python3
"""Planos del tablero AP: conexiones, bornas, materiales y calor. Una sola lista de hilos alimenta los dibujos, las tablas y la revisión.
Uso: python3 planos.py [--revisar]   Escribe laboratorio/web/planos_es.html y planos_en.html; pdf.cjs los pasa a PDF.
Marcas: [C] catálogo o placa, [H] supuesto por confirmar."""
import collections, html, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); AP = os.path.dirname(AQUI); sys.path.insert(0, os.path.join(AP, "accesorios"))
import hibrido as HB
X = lambda es, en: (es, en)

# ------------------------------------------------ hilos: (de, a, calibre AWG, color, potencial, protección que lo cuida)
PROT = {"ACOM": 15, "QF1": 10, "QF2": 20, "QF3": 20, "PS2": 2, "F1": 2, "F2": 2}                            # amperes; ACOM: circuito que alimenta el tablero; PS2 da 1.5 A y no puede más
R, N, V, B, G, NA = X("rojo", "red"), X("negro", "black"), X("verde", "green"), X("blanco", "white"), X("gris", "gray"), X("cable AP LINK", "AP LINK cable")
LIN = X("Red", "Line")
W = [(LIN + (":L",), "QS1:1", 14, N, "L0", "ACOM"), (LIN + (":N",), "QS1:3", 14, B, "N0", "ACOM"), (LIN + (":PE",), "PE:1", 14, V, "PE", None),
     ("QS1:2", "QF1:1", 14, N, "L1", "ACOM"), ("QS1:4", "QF1:3", 14, B, "N1", "ACOM"), ("QF1:2", "PS1:L", 14, N, "L2", "QF1"), ("QF1:4", "PS1:N", 14, B, "N2", "QF1"),
     ("QF1:2", "FV1:L", 14, N, "L2", "QF1"), ("QF1:4", "FV1:N", 14, B, "N2", "QF1"), ("PS1:L", "PS2:L", 14, N, "L2", "QF1"), ("PS1:N", "PS2:N", 14, B, "N2", "QF1"), ("PE:2", "PS1:FG", 14, V, "PE", None), ("PE:3", "FV1:PE", 14, V, "PE", None),
     ("PE:4", X("Puerta", "Door") + (":PE",), 14, V, "PE", None), ("PE:5", X("Platina", "Back plate") + (":PE",), 14, V, "PE", None), ("PE:6", "X3:1", 14, V, "PE", None),
     ("PS1:+1", "QF2:1", 10, R, "24P", "PS1"), ("PS1:+2", "QF3:1", 10, R, "24P", "PS1"), ("PS1:-1", "FZ:J1:2", 10, N, "0V", "PS1"), ("PS1:-2", "X0:1", 10, N, "0V", "PS1"),
     ("QF2:2", "FZ:J1:1", 10, R, "24A", "QF2"), ("QF2:2", "X0:F2a", 12, R, "24A", "QF2"),
     ("PS2:+", "X0:F1a", 18, R, "24S", "PS2"), ("PS2:-", "X0:2", 18, N, "0V", "PS2"), ("X0:F1b", "PS1:OK1", 18, R, "24C", "F1"), ("PS1:OK2", "CB:J6:1", 18, G, "OK", "F1"),
     ("QF3:2", "XP1:P1", 10, R, "24B", "QF3"), ("X0:3", "XP1:P2", 10, N, "0V", "QF3"),
     ("X0:F1b", "CB:J1:1", 18, R, "24C", "F1"), ("X0:2", "CB:J1:2", 18, N, "0V", "F1"), ("X0:F2b", "X2:1", 18, R, "24D", "F2"), ("X0:4", "X2:12", 18, N, "0V", "F2"), ("X0:4", "CB:J7:1", 18, N, "0V", "F2"),
     ("X2:3", "S1:3", 18, R, "24D", "F2"), ("S1:3", "S2:1", 18, R, "24D", "F2"), ("S1:4", "CB:J3:1", 18, G, "I1", "F2"), ("S2:2", "CB:J3:2", 18, G, "I2", "F2"),
     ("CB:J8:2", "H1:1", 18, R, "24Q", "F1"), ("H1:2", "CB:J8:1", 18, G, "CQ1", "F1")]
for i, p in enumerate(("J4:1", "J4:2", "J4:3", "J5:1", "J5:2", "J5:3")): W.append(("X2:%d" % (4 + i), "CB:" + p, 18, G, "I%d" % (4 + i), "F2"))
W += [("X2:10", "CB:J12:1", 18, B, "AI1", "F2"), ("X2:11", "CB:J12:3", 18, B, "AI2", "F2")]
for i in range(6): W += [("FZ:J%d:1" % (6 + i), "X1:%d" % (2 * i + 1), 12, R, "Q%d" % (i + 1), "QF2"), ("FZ:J%d:2" % (6 + i), "X1:%d" % (2 * i + 2), 12, N, "0V", "QF2")]
for i in range(2): W += [("FZ:J%d:1" % (12 + i), "KM%d:A1" % (i + 1), 12, R, "Q%d" % (7 + i), "QF2"), ("FZ:J%d:2" % (12 + i), "KM%d:A2" % (i + 1), 12, N, "0V", "QF2")]
for k, n in enumerate(("SEN1", "RSB", "RSA", "0VS")): W.append(("CB:JL2:%d" % (k + 1), "FZ:JL1:%d" % (k + 1), 22, NA, n, None))
for k, n in enumerate(("SEN2", "RSB", "RSA", "0VS")): W.append(("FZ:JL2:%d" % (k + 1), "XP1:%d" % (k + 1), 22, NA, n, None))
W.append(("PE:7", "XP1:5", 22, X("malla", "shield"), "PE", None))
PUENTES = [("X2:1", "X2:2", "24D"), ("X2:2", "X2:3", "24D"), ("X2:12", "X2:13", "0V"), ("X2:13", "X2:14", "0V"), ("X0:1", "X0:2", "0V"), ("X0:2", "X0:3", "0V"), ("X0:3", "X0:4", "0V")] + [("X3:%d" % i, "X3:%d" % (i + 1), "PE") for i in (1, 2, 3)]
EXTREMO = lambda t, l=0: t if isinstance(t, str) else t[l] + t[2]
# lo que cada red del tablero debe tocar en las placas
REDES = {"24C": "/VIN_RAW", "24Q": "/V24", "CQ1": "/Q1", "OK": "/IN10X", "SEN1": ("/SENSE_OC", "/SENSE_IC"), "SEN2": "/SENSE_OC", "RSB": "/RSB", "RSA": "/RSA", "0VS": ("/GND", "/GNDL"), "0V": ("/GND", "/COMI"), "24A": "/V24", "AI1": "/AI1", "AI2": "/AI2"}
REDES.update({"I%d" % i: "/IN%dX" % i for i in range(1, 13)}); REDES.update({"Q%d" % i: "/Q%d" % i for i in range(1, 9)})
AMP = {10: 30, 12: 20, 14: 15, 18: 7, 22: 1}                                                      # protección máxima por calibre de cobre: 14, 12 y 10 según boletín de Eaton; 18 y 22 [H]
OHM = {10: 3.28, 12: 5.21, 14: 8.28, 18: 21.0}                                                    # mΩ por metro, cobre a 20 °C
CARGA = {"QF2": 11.0, "QF3": 5.0}                                                                 # reparto de diseño [H]: 10 A de cargas del Fuerza + 1 A de sensores, 5 A por el puerto
EF, KTER, INT_MAX = .955, 5.5, 50.0                                                               # eficiencia [C]; W/m²K de lámina pintada [H]; aire interior que usan los cálculos de las placas


PLACAS = {"CB": "plc_cerebro/kicad/AP_PLC_CEREBRO.kicad_pcb", "FZ": "plc_fuerza/kicad/AP_PLC_FUERZA.kicad_pcb"}
UNIDOS = [("PE:%d" % i, "PE:%d" % (i + 1)) for i in range(1, 7)] + [("PS1:+1", "PS1:+2"), ("PS1:-1", "PS1:-2")] + [("FZ:J1:2", "FZ:J%d:2" % i) for i in range(6, 14)] + [("FZ:JL1:%d" % i, "FZ:JL2:%d" % i) for i in (2, 3, 4)]      # lo que ya viene unido dentro de cada equipo
CABLES = {NA[0]: ("22 × 4", "1-4", X("datos", "data"))}                                           # cables de varios hilos: una sola línea en la lista
MAS_CALOR = {}                                                                                    # vatios que agrega planos_ampliado.py


def calor(amps):
    """vatios dentro del gabinete y subida media del aire; superficie útil de un gabinete de pared, [H]"""
    w, h, d = (v / 1000 for v in HB.TAB); area = 1.4 * w * (h + d) + 1.8 * d * h
    p = collections.OrderedDict([("fuente", 24 * amps * (1 / EF - 1)), ("fuente2", 2.0), ("fuerza", 3.8), ("cerebro", 3.0), ("bobinas", 10.0), ("polos", 6.0), ("proteccion", 8.0), ("cableado", 6.0)]); p.update(MAS_CALOR)
    t = sum(p.values()); return p, t, area, t / (area * KTER)


def patas():
    r = {}
    for k, f in PLACAS.items():
        for t in re.split(r"\n\t\(footprint ", open(os.path.join(AP, f)).read())[1:]:
            ref = re.search(r'"Reference" "([^"]+)"', t).group(1)
            for n, red in re.findall(r'\(pad "([^"]*)".*?\(net \d+ "([^"]*)"\)', t, re.S): r["%s:%s:%s" % (k, ref, n)] = red
    return r


def revisar():
    mal = []; ok = lambda c, t: (print("  %s %s" % ("bien " if c else "FALLA", t)), None if c else mal.append(t)); P = patas(); en = collections.defaultdict(set); usos = collections.Counter()
    for a, b, _, _, pot, _ in W:
        for t in (EXTREMO(a), EXTREMO(b)): en[t].add(pot); usos[t] += 1
    for a, b, pot in PUENTES: en[a].add(pot); en[b].add(pot)
    x = [t for t, s in en.items() if len(s) > 1]; ok(not x, "ningún punto une dos voltajes distintos %s" % (x or ""))
    x = [t for t in en if t[:2] in PLACAS and t not in P]; ok(not x, "todas las bornas nombradas existen en las placas %s" % (x or ""))
    x = [(t, P[t], s) for t, s in en.items() if t in P for n in s if P[t] not in ((REDES[n],) if isinstance(REDES[n], str) else REDES[n])]; ok(not x, "cada hilo llega a la señal correcta de la placa (%d puntos) %s" % (sum(t in P for t in en), x or ""))
    x = [t for t, n in usos.items() if n > 2 and t.split(":")[0] != "PE"]; ok(not x, "no hay más de dos hilos por borna %s" % (x or ""))
    x = [(EXTREMO(a), EXTREMO(b)) for a, b, c, _, _, p in W if p and p != "PS1" and PROT[p] > AMP[c]]; ok(not x, "cada hilo aguanta más que su protección %s" % (x or ""))
    x = [n for n in HB.BORNAS if not any(t == n or t.startswith(n) and t[-1] in "ab" for t in en)]; libres = [n for n in x if not n.startswith("X")]; ok(not x, "las %d bornas del modelo 3D tienen uso %s" % (len(HB.BORNAS), x or "")); ok(all(t.rstrip("ab") in HB.BORNAS for t in en if re.match(r"X\d:", t)), "las bornas de los planos existen en el modelo 3D")
    grupo = {}                                                                                    # continuidad: cada potencial es un solo grupo unido
    def raiz(t):
        while grupo.setdefault(t, t) != t: t = grupo[t]
        return t
    for a, b in [(EXTREMO(a), EXTREMO(b)) for a, b, *_ in W] + [(a, b) for a, b, _ in PUENTES] + UNIDOS: grupo[raiz(a)] = raiz(b)
    pot = collections.defaultdict(set)
    for t, s in en.items(): pot[next(iter(s))].add(raiz(t))
    x = [n for n, s in pot.items() if len(s) > 1]; ok(not x, "cada voltaje es un solo circuito, sin tramos sueltos %s" % (x or ""))
    ok(en["CB:J1:1"] == {"24C"} and raiz("CB:J1:1") != raiz("PS1:+1") and raiz("X0:F1a") == raiz("PS2:+"), "el Cerebro tiene su propia fuente: un corto en la de fuerza no lo apaga")
    ok(sum(CARGA.values()) <= 16 and all(CARGA[k] <= .8 * PROT[k] for k in CARGA), "el reparto suma %.0f A: 80 %% de la fuente y de cada interruptor" % sum(CARGA.values()))
    _, t, area, dt = calor(16); _, t2, _, dt2 = calor(20); ok(dt2 < 25, "calor: %.0f W a 16 A suben el aire %.0f °C; %.0f W a 20 A, %.0f °C (superficie útil %.2f m²)" % (t, dt, t2, dt2, area)); return mal


# ------------------------------------------------ dibujos
class D:
    def __init__(s, w, h, l, titulo): s.w, s.h, s.l, s.o, s.t = w, h, l, [], titulo
    def tx(s, x, y, t, a="start", c=""): s.o.append('<text x="%g" y="%g" text-anchor="%s" class="%s">%s</text>' % (x, y, a, c, html.escape(t if isinstance(t, str) else t[s.l])))
    def caja(s, x, y, w, h, t, sub=None, c="eq"):
        s.o.append('<rect x="%g" y="%g" width="%g" height="%g" class="%s"/>' % (x, y, w, h, c)); s.tx(x + w / 2, y + h / 2 + (0 if sub else 5), t, "middle", "b")
        if sub: s.tx(x + w / 2, y + h / 2 + 18, sub, "middle", "m")
    def hilo(s, pts, c="n", t=None, tx=None): s.o.append('<path d="M%s" class="h %s"/>' % ("L".join("%g %g" % p for p in pts), c)); t and s.tx(tx[0], tx[1], t, "start" if len(tx) < 3 else tx[2], "m")
    def punto(s, x, y): s.o.append('<circle cx="%g" cy="%g" r="3.5" class="pt"/>' % (x, y))
    def borna(s, x, y, t, w=30, c="bo"): s.o.append('<rect x="%g" y="%g" width="%g" height="34" class="%s"/>' % (x - w / 2, y, w, c)); s.tx(x, y + 22, t, "middle", "m")
    def svg(s): return '<div class="rueda"><svg viewBox="0 0 %d %d" role="img" aria-label="%s">%s</svg></div>' % (s.w, s.h, html.escape(s.t[s.l]), "".join(s.o))


def d_fuerza(l):
    d = D(1040, 590, l, X("Diagrama de energía: de la red a la fuente, y de la fuente al Fuerza, al control y al puerto", "Power diagram: line to supply, then to Fuerza, control and port"))
    d.tx(14, 62, X("Red", "Line"), c="b"); d.tx(14, 82, "120-240 V", c="m")
    for y, k, n in ((110, "n", "L"), (150, "bl", "N / L2")):
        d.tx(14, y + 5, n); d.hilo([(70, y), (112, y)], k); d.hilo([(218, y), (270, y)], k); d.hilo([(360, y), (470, y)], k)
    d.caja(112, 85, 106, 90, "QS1", X("desconectador", "disconnect")); d.caja(270, 85, 90, 90, "QF1", "2P, 10 A"); d.tx(236, 104, "14", c="m"); d.tx(430, 104, "14", c="m")
    d.caja(470, 60, 130, 140, "PS1", "24 V, 20 A"); d.caja(620, 340, 110, 75, "PS2", "24 V, 1.5 A"); d.hilo([(484, 200), (484, 354), (620, 354)], "n"); d.hilo([(492, 200), (492, 368), (620, 368)], "bl"); d.caja(360, 260, 110, 60, "FV1", X("supresor", "surge prot."))
    d.hilo([(395, 110), (395, 260)], "n"); d.punto(395, 110); d.hilo([(425, 150), (425, 260)], "bl"); d.punto(425, 150)
    d.tx(14, 385, X("Tierra", "Ground")); d.hilo([(70, 380), (540, 380)], "v"); d.caja(80, 395, 150, 44, "PE", X("barra de tierra", "ground bar")); d.hilo([(155, 380), (155, 395)], "v")
    d.hilo([(415, 320), (415, 380)], "v"); d.punto(415, 380); d.hilo([(500, 200), (500, 380)], "v"); d.punto(500, 380); d.hilo([(540, 380), (540, 420)], "v"); d.tx(572, 440, X("platina, puerta, X3, malla", "plate, door, X3, shield"), "end", "m")
    d.hilo([(600, 90), (660, 90)], "r"); d.hilo([(600, 120), (640, 120), (640, 240), (660, 240)], "r"); d.caja(660, 60, 80, 60, "QF2", "20 A"); d.caja(660, 210, 80, 60, "QF3", "20 A"); d.tx(612, 84, "10", c="m")
    d.hilo([(740, 90), (880, 90)], "r"); d.tx(800, 84, "10", c="m"); d.caja(880, 60, 150, 90, X("PLC Fuerza", "PLC Fuerza"), "J1"); d.hilo([(740, 240), (880, 240)], "r"); d.tx(800, 234, "10", c="m"); d.caja(880, 215, 150, 90, "XP1", X("puerto AP Híbrido", "AP Hybrid port"))
    d.hilo([(770, 90), (770, 395), (815, 395)], "r"); d.punto(770, 90); d.tx(776, 390, "12", c="m"); d.hilo([(730, 358), (750, 358), (750, 345), (815, 345)], "r"); d.tx(776, 340, "18", c="m"); d.hilo([(709, 415), (709, 473)], "n"); d.tx(715, 434, "18", c="m")
    for y, n, a, q in ((330, "F1", "J1:1", X("Cerebro", "Cerebro")), (380, "F2", "X2:1", X("Sensores", "Sensors"))): d.caja(815, y, 70, 30, n + "  2 A", c="fu"); d.hilo([(885, y + 15), (930, y + 15)], "r"); d.tx(936, y + 20, q); d.tx(890, y + 9, "18", c="m")
    d.hilo([(560, 200), (560, 320), (835, 320), (835, 135), (880, 135)], "n"); d.tx(690, 314, "0 V, 10", c="m")
    d.hilo([(580, 200), (580, 490), (660, 490)], "n"); d.tx(586, 482, "0 V, 10", c="m")
    for i in range(4): d.borna(675 + 34 * i, 473, str(i + 1))
    d.tx(798, 466, X("X0, 0 V unido", "X0, common 0 V"), c="b"); d.hilo([(675 + 34 * 2, 507), (743, 545), (1035, 545), (1035, 320), (1000, 320), (1000, 305)], "n"); d.tx(800, 540, X("al puerto, 10", "to port, 10"), c="m")
    d.hilo([(709, 507), (709, 565)], "n"); d.tx(600, 582, X("al Cerebro, 18", "to Cerebro, 18"), c="m"); d.hilo([(792, 490), (840, 490)], "n"); d.tx(846, 495, X("a sensores, 18", "to sensors, 18"), c="m"); C["grande"] and d.tx(14, 540, X("X0:F2 alimenta también los módulos,", "X0:F2 also feeds the modules,"), c="m"); C["grande"] and d.tx(14, 558, X("y el 24 V de F2 sigue a F3: hoja 4.", "and F2 supply continues to F3: sheet 4."), c="m"); return d.svg()


def d_control(l):
    d = D(1040, 560, l, X("Diagrama de control: botones, sensores y PLC Cerebro", "Control diagram: push buttons, sensors and PLC Cerebro"))
    d.caja(150, 150, 740, 110, "PLC Cerebro", X("entradas abajo, salidas arriba", "inputs below, outputs above"))
    d.tx(160, 168, "J1", c="m"); d.hilo([(180, 150), (180, 90)], "r"); d.hilo([(210, 150), (210, 90)], "n"); d.tx(180, 80, "X0:F1", "middle", "m"); d.tx(222, 80, "X0:2", "start", "m")
    d.hilo([(330, 150), (330, 60), (380, 60)], "r"); d.caja(380, 40, 80, 40, "H1", c="fu"); d.hilo([(460, 60), (500, 60), (500, 150)], "g"); d.tx(334, 144, "J8:2 +24 V", c="m"); d.tx(506, 144, "J8:1 Q1", c="m"); d.tx(420, 30, X("LUZ", "LIGHT"), "middle", "m")
    d.hilo([(820, 150), (820, 90)], "o"); d.tx(812, 80, X("JL2 → PLC Fuerza, AP LINK", "JL2 → PLC Fuerza, AP LINK"), "middle", "m")
    d.hilo([(620, 150), (620, 90)], "g"); d.tx(626, 144, "J6:1 I10", c="m"); d.tx(620, 80, X("PS1, «24 V bien»", "PS1, DC OK"), "middle", "m")
    xb = lambda n: 230 + 52 * (n - 1)
    for n in range(1, 15): d.borna(xb(n), 400, str(n), 46)
    d.tx(230 - 23, 392, "X2", c="b");
    for i, n in enumerate(range(4, 10)): d.hilo([(xb(n), 400), (xb(n), 260)], "g"); d.tx(xb(n) + 4, 278, "I%d" % n, c="m"); d.tx(xb(n), 452, X("sensor", "sensor"), "middle", "m")
    for n, a in ((10, "AI1"), (11, "AI2")): d.hilo([(xb(n), 400), (xb(n), 260)], "az"); d.tx(xb(n) + 4, 278, a, c="m"); d.tx(xb(n), 452, "0-10 V", "middle", "m")
    d.hilo([(xb(12), 400), (xb(12), 310), (850, 310), (850, 260)], "n"); d.tx(854, 278, "COM", c="m")
    for a, b, k in ((1, 3, "r"), (12, 14, "n")): d.hilo([(xb(a), 442), (xb(b), 442)], k)
    d.tx(xb(2), 464, "+24 V", "middle", "m"); d.tx(xb(13), 464, "0 V", "middle", "m"); d.hilo([(xb(1), 400), (xb(1), 360), (150, 360)], "r"); d.tx(144, 365, "X0:F2", "end", "m")
    d.hilo([(xb(3), 400), (xb(3), 345), (60, 345), (60, 330)], "r"); d.caja(20, 290, 80, 40, "S2", c="fu"); d.hilo([(60, 290), (60, 262)], "g")
    d.hilo([(130, 345), (130, 330)], "r"); d.punto(130, 345); d.caja(105, 290, 62, 40, "S1", c="fu"); d.hilo([(136, 290), (136, 284), (185, 284), (185, 260)], "g"); d.tx(189, 278, "I1", c="m")
    d.hilo([(60, 262), (60, 235), (150, 235)], "g"); d.tx(126, 229, "I2", c="m");
    d.tx(20, 505, X("S1 MARCHA: contacto abierto, cierra al oprimir.  S2 PARO: contacto cerrado; si se corta el hilo, el programa lo ve como paro.", "S1 START: normally open.  S2 STOP: normally closed; a broken wire reads as a stop."))
    d.tx(20, 527, X("Los sensores son PNP: entregan +24 V a la entrada. PARO es de operación, no de emergencia.", "Sensors are PNP (they feed +24 V to the input). STOP is operational. It is not an emergency stop.")); return d.svg()


def d_cargas(l):
    d = D(1040, 440, l, X("Diagrama de cargas: ocho salidas del PLC Fuerza", "Load diagram: eight outputs of PLC Fuerza")); d.caja(40, 40, 960, 90, "PLC Fuerza", X("cada salida mide su corriente y se corta sola", "each output measures its current and trips on its own"))
    for i in range(8):
        x = 90 + 116 * i; d.hilo([(x, 130), (x, 210)], "r"); d.hilo([(x + 40, 130), (x + 40, 210)], "n"); d.tx(x - 4, 122, "Q%d" % (i + 1), "middle", "b"); d.tx(x + 40, 122, "0 V", "middle", "m"); d.tx(x + 6, 175, "12", c="m")
        if i < 6: d.borna(x, 210, str(2 * i + 1), 36); d.borna(x + 40, 210, str(2 * i + 2), 36); d.hilo([(x, 244), (x, 290)], "r"); d.hilo([(x + 40, 244), (x + 40, 290)], "n"); d.caja(x - 20, 290, 80, 44, X("Carga %d" % (i + 1), "Load %d" % (i + 1)), c="fu")
        else: d.caja(x - 22, 210, 84, 64, "KM%d" % (i - 5), X("bobina 24 V", "24 V coil"), c="fu"); d.tx(x - 5, 204, "A1", "end", "m"); d.tx(x + 45, 204, "A2", c="m")
    d.tx(62, 232, "X1", "end", "b"); d.hilo([(832, 274), (832, 300)], "n"); d.tx(832, 318, X("a motores", "to motors"), "middle", "m"); d.hilo([(948, 274), (948, 300)], "n"); d.tx(948, 318, X("a motores", "to motors"), "middle", "m")
    d.tx(40, 380, X("Cada motor necesita además su interruptor y su relé de sobrecarga. No están en este plano porque dependen del motor.", "Each motor also needs its own breaker and overload relay. They are not on this drawing because they depend on the motor."))
    d.tx(40, 402, X("Las bobinas llevan supresor. El Fuerza no conmuta corriente de la red.", "Coils need a suppressor. Fuerza does not switch line voltage.")); return d.svg()


NOM = {"desconectador": "QS1", "interruptor_ca": "QF1", "supresor": "FV1", "fuente": "PS1", "fuente2": "PS2", "interruptor_cc": "QF2 QF3", "tierra": "PE", "cerebro": "PLC Cerebro", "fuerza": "PLC Fuerza", "contactor0": "KM1", "contactor1": "KM2", "bornas": "", "puerto": "XP1"}


def d_frente(l):
    gr = C["grande"]; HB.tablero(False, gr); h = HB.TAB[1]; HB.medida(False); d = D(740, h + 70, l, X("Vista de frente con medidas", "Front view with dimensions")); Y = lambda y: h + 30 - y; x0 = 60
    d.o.append('<rect x="%g" y="30" width="600" height="%g" class="gab"/><rect x="%g" y="60" width="540" height="%g" class="pla"/>' % (x0, h, x0 + 30, h - 60))
    for n, (a, b, c, e, _, _) in HB.MODS.items():
        if n.startswith("canaleta"): d.o.append('<rect x="%g" y="%g" width="%g" height="%g" class="can"/>' % (x0 + a, Y(e), b - a, e - c))
        elif n in NOM and n != "bornas": d.o.append('<rect x="%g" y="%g" width="%g" height="%g" class="eq"/>' % (x0 + a, Y(e), b - a, e - c)); d.tx(x0 + (a + b) / 2, Y((c + e) / 2) + 4, NOM[n].split()[0] if "QF3" in NOM[n] else NOM[n], "middle", "b s"); "QF3" in NOM[n] and d.tx(x0 + (a + b) / 2, Y((c + e) / 2) + (24 if gr else 18), "QF3", "middle", "b s")
    for g in ("X0", "X1", "X2", "X3"):
        q = [b for n, b in HB.BORNAS.items() if n.startswith(g)]; a, b = q[0][0], q[-1][0] + q[-1][1]; y = HB.FILA[3] + (HB.SUBE if gr else 0); d.o.append('<rect x="%g" y="%g" width="%g" height="60" class="bo"/>' % (x0 + a, Y(y + 30), b - a)); d.tx(x0 + (a + b) / 2, Y(y) + 4, g, "middle", "b s")
    if gr: a, b, c, e = HB.MODS["bornas4"][:4]; d.o.append('<rect x="%g" y="%g" width="%g" height="%g" class="bo"/>' % (x0 + a, Y(e), b - a, e - c)); d.tx(x0 + (a + b) / 2, Y((c + e) / 2) + 4, "X4", "middle", "b s")
    d.hilo([(x0, h + 45), (x0 + 600, h + 45)], "co"); d.tx(x0 + 300, h + 63, "600 mm", "middle", "m"); d.hilo([(45, 30), (45, h + 30)], "co"); d.tx(6, h / 2 + 34, "%g" % h, c="m"); d.tx(x0 + 300, 20, X("fondo 250 mm, platina 540 × %g mm" % (h - 60), "depth 250 mm, back plate 540 × %g mm" % (h - 60)), "middle", "m"); return d.svg().replace("<svg ", '<svg class="gr" ' if gr else "<svg ")


# ------------------------------------------------ hojas
MAT = [("QS1", 1, X("Desconectador de 2 polos con perilla y candado", "2-pole disconnect, lockable handle"), X("según la acometida", "per the feeder")), ("QF1", 1, X("Interruptor de 2 polos para el circuito de la fuente", "2-pole breaker for the supply circuit"), X("10 A; confirmar con la corriente de arranque de la fuente", "10 A; check against supply inrush")),
       ("FV1", 1, X("Supresor de picos para riel", "DIN rail surge protector"), X("según el voltaje de la red", "per line voltage")), ("PS1", 1, X("Fuente de fuerza MEAN WELL XDR-480-24", "Power supply, MEAN WELL XDR-480-24"), X("24 V, 20 A; 48 × 125.2 × 125 mm", "24 V, 20 A; 48 × 125.2 × 125 mm")), ("PS2", 1, X("Fuente del Cerebro MEAN WELL HDR-30-24", "Cerebro supply, MEAN WELL HDR-30-24"), X("24 V, 1.5 A; 35 × 90 × 54.5 mm", "24 V, 1.5 A; 35 × 90 × 54.5 mm")),
       ("QF2, QF3", 2, X("Interruptor de 1 polo para corriente continua", "1-pole breaker rated for DC"), X("20 A, 24 V CC o más", "20 A, 24 V DC or higher")), ("F1, F2", 2, X("Borna portafusible con fusible", "Fuse terminal block with fuse"), X("2 A, para 12 AWG", "2 A, accepts 12 AWG")),
       ("X0", 4, X("Borna de paso", "Feed-through terminal"), "10 AWG"), ("X1, X2", 26, X("Borna de paso: 12 grises y 14 azules", "Feed-through terminal: 12 gray, 14 blue"), "12 AWG"), ("X3", 4, X("Borna de tierra", "Ground terminal"), "12 AWG"), ("PE", 1, X("Barra de tierra", "Ground bar"), X("7 puntos o más", "7 points or more")),
       ("CB", 1, "AP Electric PLC Cerebro", X("prototipo; lo entrega AP Electric", "prototype; supplied by AP Electric")), ("FZ", 1, "AP Electric PLC Fuerza", X("prototipo; lo entrega AP Electric", "prototype; supplied by AP Electric")), ("KM1, KM2", 2, X("Contactor de 3 polos, bobina de 24 V CC con supresor", "3-pole contactor, 24 V DC coil with suppressor"), X("según cada motor", "per motor")),
       ("S1, S2, H1", 3, X("Botón verde NA, botón rojo NC y luz ámbar de 24 V", "Green NO button, red NC button, amber 24 V light"), "22 mm"), ("XP1", 1, X("Puerto AP Híbrido con conector 7W2 hembra", "AP Hybrid port with female 7W2 connector"), X("prototipo; lo entrega AP Electric", "prototype; supplied by AP Electric")),
       ("", 1, X("Gabinete con platina, cerradura y ventana", "Enclosure with back plate, lock and window"), X("600 × 600 × 250 mm; tipo según el lugar", "600 × 600 × 250 mm; type per location")), ("", 3, X("Riel DIN de 35 mm", "35 mm DIN rail"), "480 mm"), ("", 4, X("Canaleta ranurada de 40 × 60 mm", "Slotted duct, 40 × 60 mm"), X("tres de 486 mm y una de 524 mm", "three of 486 mm, one of 524 mm")), ("", 4, X("Entrada de cable", "Cable gland"), X("según el cable", "per cable"))]
PREG = [X("¿Están listados bajo UL 508A y qué cubre su archivo?", "Are you UL 508A listed, and what does your file cover?"), X("Los dos PLC son prototipos sin certificar. ¿Cómo los tratarían dentro del tablero?", "Both PLCs are uncertified prototypes. How would you treat them in the panel?"), X("¿Qué corriente de cortocircuito pueden marcar en la placa con estos equipos?", "What short-circuit current rating can you mark with these components?"),
        X("¿El 0 V se une a tierra? ¿En qué punto?", "Should 0 V be bonded to ground, and where?"), X("¿QF1 debe ser UL 489 o basta con uno suplementario?", "Does QF1 need to be UL 489, or is supplementary protection enough?"), X("¿Qué cambiarían de calibres, colores o separación entre red y 24 V?", "What would you change in wire sizes, colors or line-to-24 V spacing?"), X("Una fuente de 20 A no garantiza el disparo rápido de QF2 y QF3 en un corto. ¿Pondrían protección electrónica por ramal? ¿Cuál?", "A 20 A supply may not trip QF2 or QF3 quickly on a short. Would you use electronic branch protection, and which one?"), X("¿La fuente propuesta tiene el listado que ustedes necesitan? Si no, ¿cuál usarían con contacto de «24 V bien»?", "Does the proposed supply carry the listing you need? If not, which one with a DC OK contact would you use?"), X("Costo y tiempo por una pieza y por cinco.", "Price and lead time for one and for five.")]
CAL = {"fuente": X("Fuente de fuerza, con 95.5 % de eficiencia de catálogo", "Power supply, at 95.5 % catalog efficiency"), "fuente2": X("Fuente del Cerebro, supuesto", "Cerebro supply, assumed"), "fuerza": X("PLC Fuerza, calculado con 40 A", "PLC Fuerza, calculated at 40 A"), "cerebro": X("PLC Cerebro, supuesto", "PLC Cerebro, assumed"), "bobinas": X("Dos bobinas, supuesto", "Two coils, assumed"), "polos": X("Polos de contactores, supuesto", "Contactor poles, assumed"), "proteccion": X("Interruptores y supresor, supuesto", "Breakers and surge protector, assumed"), "cableado": X("Cables, supuesto", "Wiring, assumed")}
CSS = """@page{size:11in 8.5in;margin:.45in}*{box-sizing:border-box}body{margin:0;background:#fff;color:#23211e;font:400 15px/1.45 Inter,Arial,sans-serif}main{max-width:1120px;margin:auto;padding:22px max(16px,env(safe-area-inset-right,0px)) 40px max(16px,env(safe-area-inset-left,0px))}h1{font-size:1.8rem;margin:0 0 6px}h2{font-size:1.25rem;margin:0 0 10px}h3{font-size:1rem;margin:16px 0 6px}p{margin:0 0 10px;max-width:75ch}section{padding:22px 0;border-top:1px solid #cfcac1}
a{color:#1b4620}.av{background:#f6e6c4;color:#5a3c00;padding:10px 14px;border-radius:8px}.rueda{overflow-x:auto}svg{display:block;width:100%;height:auto;min-width:720px}svg.f{min-width:0}table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:4px 10px 4px 0;border-bottom:1px solid #dcd7ce;vertical-align:top}.dos{columns:2;column-gap:34px}.dos table{font-size:.86rem}.dos tr{break-inside:avoid}li{margin-bottom:4px}
text{font:400 14px Inter,Arial,sans-serif;fill:#23211e}.b{font-weight:600}.m{font-size:12.5px;fill:#5d5850}.s{font-size:12.5px}.eq{fill:#f3f0ea;stroke:#23211e;stroke-width:1.6}.fu{fill:#fff;stroke:#23211e;stroke-width:1.4}.bo{fill:#dfe9ef;stroke:#2c4756;stroke-width:1.2}.gab{fill:#fbfaf8;stroke:#23211e;stroke-width:2.5}.pla{fill:#eceae6;stroke:#8d877d}.can{fill:#cfcac1;stroke:#8d877d}
.h{fill:none;stroke-width:2.4}.n{stroke:#23211e}.r{stroke:#b3271e}.bl{stroke:#8d877d}.v{stroke:#2f7d3b}.g{stroke:#6a655c}.az{stroke:#2c6ca8}.o{stroke:#e2600f;stroke-width:4}.co{stroke:#5d5850;stroke-width:1}.pt{fill:#23211e}
@media(max-width:700px){.dos{columns:1}}@media print{main{max-width:none;padding:0}section{border:0;padding:0;break-before:page}.dos{columns:3;column-gap:20px}.dos table{font-size:10px}section.j{break-before:auto;padding-top:14px}.no{display:none}body{font-size:12.5px}svg{min-width:0;max-height:6.6in}th,td{padding:2.5px 8px 2.5px 0}}"""


def pagina(l):
    T = lambda t: html.escape(t if isinstance(t, str) else t[l]); fila = lambda c, t="td": "<tr>" + "".join("<%s>%s</%s>" % (t, T(x), t) for x in c) + "</tr>"; tabla = lambda cab, fs: '<div class="rueda"><table><thead>%s</thead><tbody>%s</tbody></table></div>' % (fila(cab, "th"), "".join(map(fila, fs)))
    hs = []; vistos = set()
    for a, b, c, col, pot, p in W:
        A, B_ = EXTREMO(a, l), EXTREMO(b, l)
        if col[0] in CABLES:
            q = CABLES[col[0]]; k = (A.rsplit(":", 1)[0], B_.rsplit(":", 1)[0] if B_.count(":") > 1 else B_.split(":")[0] + ":" + q[1])
            if k in vistos: continue
            vistos.add(k); hs.append((k[0], k[1], q[0], col, q[2])); continue
        hs.append((A, B_, str(c), col, pot))
    HB.medida(C["grande"]); p16, t16, area, d16 = calor(16); p20, t20, _, d20 = calor(20); HB.medida(False); lim = lambda i: .72 / (2 * OHM[12] / 1000 * i)
    H = ['<section class="j"><p class="av">%s</p><p>%s</p>%s</section>' % (T(X("Prototipo para cotizar. No está autorizado para construirse ni conectarse sin la revisión de un taller calificado y de una persona electricista. Nada está fabricado ni medido.", "Prototype drawing for quotation. Do not build or energize without review by a qualified panel shop and a licensed electrician. Nothing has been built or measured.")),
         T(C["refs"]),
         tabla((X("Dato", "Item"), X("Valor", "Value")), [(X("Red", "Line"), X("120 a 240 V, una fase, 50 o 60 Hz", "120 to 240 V, single phase, 50/60 Hz")), (X("Control", "Control"), X("24 V CC, 20 A para fuerza (16 A continuos como reparto) y 1.5 A aparte para el Cerebro", "24 V DC, 20 A for power (16 A continuous design budget) plus a separate 1.5 A for Cerebro")), (X("Reparto", "Budget"), C["reparto"]), (X("Gabinete", "Enclosure"), C["gabinete"]), (X("Lugar", "Location"), X("interior, a la sombra, hasta %d °C con carga completa (calculado)" % (5 * int((INT_MAX - d20) / 5)), "indoors, shaded, up to %d °C at full load (calculated)" % (5 * int((INT_MAX - d20) / 5)))), (X("Entradas libres", "Spare inputs"), C["libres"]), (X("Conductor", "Wire"), X("cobre, aislado a 90 °C, calibrado como de 60 °C", "copper, 90 °C insulation, sized at 60 °C"))]))]
    num = lambda t: X(*("%d. %s" % (len(H), x) for x in t))
    for t, f in C["hojas"]: H.append("<section><h2>%s</h2>%s</section>" % (T(num(t)), f(l)))
    H.append('<section><h2>%s</h2><div class="dos">%s</div><p>%s</p></section>' % (T(num(X("Lista de hilos", "Wire list"))), tabla((X("De", "From"), X("A", "To"), "AWG", X("Color", "Color"), X("Voltaje", "Net")), hs), T(C["puentes"])))
    H.append("<section><h2>%s</h2>%s</section>" % (T(num(X("Materiales", "Bill of materials"))), tabla((X("Ref.", "Ref."), X("Cant.", "Qty"), X("Pieza", "Item"), X("Dato", "Spec")), [(a, str(b), c, e) for a, b, c, e in MAT])))
    H.append("<section><h2>%s</h2>%s<p>%s</p><h3>%s</h3>%s</section>" % (T(num(X("Calor y distancia", "Heat and distance"))), tabla((X("Qué calienta", "Heat source"), "16 A", "20 A"), [(CAL[k], "%.0f W" % p16[k], "%.0f W" % p20[k]) for k in p16] + [(X("Total", "Total"), "%.0f W" % t16, "%.0f W" % t20), (X("El aire de adentro sube", "Inside air rises"), "%.0f °C" % d16, "%.0f °C" % d20)]),
         T(X("Cálculo promedio con %.2f m² de superficie útil y 5.5 W/m²K, valores por confirmar. Arriba, junto a la fuente, hará más calor. Al sol directo este cálculo no vale." % area, "Average estimate with %.2f m² effective surface and 5.5 W/m²K, both to be confirmed. It will be hotter at the top, near the supply. Not valid in direct sun." % area)), T(X("Largo máximo hasta la carga con 12 AWG, para perder 3 %", "Longest 12 AWG run to a load for 3 % drop")), tabla((X("Corriente", "Current"), X("Largo", "Length")), [("%d A" % i, "%.0f m (%.0f ft)" % (int(lim(i)), int(lim(i) * 3.281))) for i in (2, 5, 9)])))
    H.append('<section class="j"><h2>%s</h2><ol>%s</ol></section>' % (T(num(X("Preguntas para el taller", "Questions for the panel shop"))), "".join("<li>%s</li>" % T(q) for q in PREG)))
    nav = '<p class="no"><a href="ecosistema.html">Volver al ecosistema</a> · <a href="%s_en.html">English</a></p>' % C["archivo"] if l == 0 else '<p class="no"><a href="%s_es.html">Español</a></p>' % C["archivo"]
    return '<title>%s</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap">\n<style>%s</style>\n<main lang="%s">%s<h1>%s</h1><p>%s</p>%s</main>\n' % (T(C["pestana"]), CSS + (".gr .b,.gr .m{font-size:17px}" if C["grande"] else ""), ("es", "en")[l], nav, T(C["titulo"]), T(X("Revisión A, diciembre de 2026", "Revision A, December 2026")), "".join(H))


# lo que cambia entre el tablero de 600 x 600 y el ampliado
C = dict(refs=X("Los números junto a los hilos son el calibre AWG, todos de cobre. Las referencias CB y FZ son las bornas impresas en cada placa.", "Numbers next to wires are AWG sizes, all copper. CB and FZ references are the terminals printed on each board."),
         grande=False, archivo="planos", pestana=X("Planos del tablero AP", "AP Panel Drawings"), titulo=X("Tablero AP, planos para cotizar", "AP control panel, drawings for quotation"), gabinete="600 × 600 × 250 mm",
         reparto=X("10 A para cargas del Fuerza, 1 A de sensores, 5 A para el puerto", "10 A Fuerza loads, 1 A sensors, 5 A port"), libres=X("Cerebro I3, I11, I12, AI3 y AI4; Fuerza I1 a I8", "Cerebro I3, I11, I12, AI3 and AI4; Fuerza I1 to I8"),
         puentes=X("Puentes: X0 1 a 4, X2 1 a 3, X2 12 a 14 y X3 1 a 4.", "Jumpers: X0 1-4, X2 1-3, X2 12-14 and X3 1-4."),
         hojas=[(X("Energía", "Power"), d_fuerza), (X("Control", "Control"), d_control), (X("Cargas", "Loads"), d_cargas), (X("Acomodo", "Layout"), d_frente)])


def main():
    mal = revisar()
    if "--revisar" not in sys.argv:
        for l, n in enumerate(("es", "en")): open(os.path.join(AP, "laboratorio", "web", "%s_%s.html" % (C["archivo"], n)), "w").write(pagina(l))
    return bool(mal)


if __name__ == "__main__": sys.exit(main())
