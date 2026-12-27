#!/usr/bin/env python3
"""Letreros de los bornes de la familia Rack y PLC, sacados del CIRCUITO (la red de cada pata), no escritos a mano.

Las primeras placas llevaban textos fijos heredados que quedaron lejos de su conector («ENTRA/SIGUE» junto a la antena, «I1…I8» arriba a la izquierda).
placa.py llama a poner() al terminar una placa con LETREROS = True. Para una placa ya ruteada (no toca pistas), dentro del contenedor y desde hardware/:
    python3 tools/letreros.py ap-electric/rack16 AP_RACK16 [más pares carpeta PROYECTO]
nombre() la usa también la caja 3D (accesorios.py): placa y caja dicen siempre lo mismo."""
import os, re, shutil, sys

LED_PANEL = ("1", "2", "4", "8", "RUN", "FAL", "COM", "CAB")
VIEJOS = ("+V  0V", "+24V  0V", "I1 I2 I3", "I1-I12 COM", "ENTRA", "SIGUE", "MODULO 8 4 2 1", "RUN FALLA COM CABEZA", "L1 L2  L3 L4", "NA  C  NC")
MARCA = 121000                                       # grueso de trazo (nm) que identifica los textos puestos por esta herramienta


def nombre(red):
    """Nombre corto de una red para el letrero de su borne."""
    fijos = {"COMI": "COM", "V24": "+V", "VIN_RAW": "+V", "GND": "0V", "MB_A": "A", "MB_B": "B",
             "V5": "5V", "COMA": "COM", "AVDD": "E+", "SP": "S+", "SN": "S-", "TA": "A", "TB": "B", "SIG": "S", "CT1": "P1", "VMED": "P2"}      # tarjetas AP Sense
    if red in fijos: return fijos[red]
    for patron, sale in ((r"IN(\d+)X", r"I\1"), (r"IN(\d+)", r"A\1"), (r"AI(\d+)", r"A\1"), (r"(Q\d+)", r"\1"), (r"(AO\d+)", r"\1"), (r"(E[1-4])", r"\1"), (r"R(\d+)", r"R\1"), (r"CM\d", "C"), (r"(NA|NC|C)\d", r"\1")):
        if re.fullmatch(patron, red): return re.sub(patron, sale, red)
    raise SystemExit("letreros.py: no sé cómo llamar a la red " + red)


def poner(b, x0=100.0, y0=100.0, alto=100.0):
    """Quita los textos viejos o puestos antes por aquí y escribe uno por borne. Devuelve cuántos."""
    import pcbnew
    mm = lambda v: pcbnew.ToMM(v)
    pedidos = []                                      # primero se lee todo; borrar antes de leer las piezas tumba a pcbnew
    txt = lambda t, x, y, h=0.8: pedidos.append((t, x, y, h))
    leds, plc = [], False
    for f in b.GetFootprints():
        r, h = f.GetReference(), str(f.GetFPID().GetLibItemName())
        if r == "SW3": plc = True
        if re.fullmatch(r"DP[1-8]", r): leds.append((int(r[2:]), mm(f.GetPosition().x) - x0, mm(f.GetPosition().y) - y0))
        if not r.startswith("J"): continue
        ps = {p.GetNumber(): (mm(p.GetPosition().x) - x0, mm(p.GetPosition().y) - y0, p.GetNetname().lstrip("/")) for p in f.Pads() if p.GetNumber()}
        if h.startswith("TerminalBlock"):
            xs = [v[0] for v in ps.values()]; c = sum(xs) / len(xs)
            for num, (x, y, red) in ps.items():
                t = nombre(red)
                if y < alto / 2:                      # fila de arriba: entre la borna y el borde; la pata 1 deja libre el triángulo de la huella
                    txt(t, x + (0.0 if num != "1" else (0.75 + 0.36 * len(t)) * (1 if c > x else -1)), 0.95)
                else: txt(t, x, 87.2, 1.0)            # fila de abajo: por dentro de la borna
        elif h.startswith("JST_VH"):
            for x, y, red in ps.values(): txt(nombre(red), x, 3.9, 0.9)
        elif r in ("JL1", "JL2"):
            txt("ENTRA" if r == "JL1" else "SIGUE", sum(v[0] for v in ps.values()) / 4, 90.5, 0.9)
    if not plc:                                       # el PLC tiene su propio panel de LED, ya rotulado
        for k, x, y in leds: txt(LED_PANEL[k - 1], x, y - 1.95, 0.7)
        txt("MODO", 136.3, 66.0); txt("RESET", 136.0, 72.0)
    viejos = [d for d in b.GetDrawings() if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS and (d.GetTextThickness() == MARCA or d.GetText().startswith(VIEJOS))]
    for d in viejos: b.Remove(d)
    for t, x, y, h in pedidos:
        q = pcbnew.PCB_TEXT(b); q.SetText(t); q.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x0 + x), pcbnew.FromMM(y0 + y)))
        q.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(h), pcbnew.FromMM(h))); q.SetTextThickness(MARCA); q.SetLayer(pcbnew.F_SilkS); b.Add(q)
    return len(pedidos)


if __name__ == "__main__":
    import pcbnew
    a = sys.argv[1:]
    for carpeta, p in zip(a[::2], a[1::2]):
        base = os.path.join(carpeta, "kicad", p); pro = base + ".kicad_pro"; shutil.copy(pro, "/tmp/" + p + ".pro")
        b = pcbnew.LoadBoard(base + ".kicad_pcb"); sys.path.insert(0, os.path.join(carpeta, "gen"))
        import importlib.util
        e = importlib.util.spec_from_file_location("m_" + p, os.path.join(carpeta, "gen", "make.py")); S = importlib.util.module_from_spec(e); e.loader.exec_module(S)
        quiere = {t: (x, y) for t, x, y, h, lado in S.SILK if lado == "F"}
        for d in b.GetDrawings():                     # textos fijos que cambiaron de sitio en make.py
            if d.GetClass() == "PCB_TEXT" and d.GetText() in quiere and d.GetTextThickness() != MARCA:
                x, y = quiere[d.GetText()]
                if list(t for t, *_ in S.SILK).count(d.GetText()) == 1: d.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(100 + x), pcbnew.FromMM(100 + y)))
        n = poner(b); b.Save(base + ".kicad_pcb"); shutil.copy("/tmp/" + p + ".pro", pro)
        hay = open(base + ".kicad_pcb").read().count("(thickness 0.121)")
        if hay != n: raise SystemExit("%s: pedí %d letreros y el archivo guardado tiene %d" % (p, n, hay))
        print("%s: %d letreros" % (p, n))
