#!/usr/bin/env python3
"""Rack 16 rev B: comprueba en la placa ruteada que el camino del calor y el del +V existen (DRC no lo mira).
Dentro del contenedor, desde hardware/:  python3 tools/revisar_calor_rack16.py"""
import sys
import pcbnew
b = pcbnew.LoadBoard("ap-electric/rack16/kicad/AP_RACK16.kicad_pcb"); mm = pcbnew.ToMM; mal = []
pt = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(100 + x), pcbnew.FromMM(100 + y))
lleno = {}
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for c in (pcbnew.F_Cu, pcbnew.B_Cu):
        if z.IsOnLayer(c): lleno.setdefault((z.GetNetname(), c), []).append(z.GetFilledPolysList(c))
vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]; peor = 1e9; vmin = 99
for k in range(1, 17):
    n = "/Q%d" % k; a = sum(p.Area() for p in lleno.get((n, pcbnew.B_Cu), [])) / 1e12; peor = min(peor, a)
    x = b.FindFootprintByReference("Q%d" % k).GetPosition()
    v = sum(1 for t in vias if t.GetNetname() == n and abs(t.GetPosition().x - x.x) < pcbnew.FromMM(4) and abs(t.GetPosition().y - x.y) < pcbnew.FromMM(7)); vmin = min(vmin, v)
    if a < 95: mal.append("%s: isla de abajo de %.0f mm²" % (n, a))
    if v < 20: mal.append("%s: %d vías" % (n, v))
# +V: ancho libre del plano en cada corte vertical entre bornas
ancho = 99
for i in range(30, 165):
    s = sum(0.1 for j in range(30, 225) if any(p.Contains(pt(i, j / 10)) for p in lleno[("/V24", pcbnew.B_Cu)])); ancho = min(ancho, s)
if ancho < 9: mal.append("+V: el plano se angosta a %.1f mm" % ancho)
# 0 V: la franja de regreso bajo los transistores, sin cortes, y el paso hacia el conector
gnd = lleno[("/GND", pcbnew.B_Cu)]; toca = lambda x, y: any(p.Contains(pt(x, y)) for p in gnd)
regreso = min(sum(0.1 for j in range(372, 432) if toca(i / 2, j / 10)) for i in range(64, 338))
if regreso < 4: mal.append("0 V: la franja de regreso se angosta a %.1f mm" % regreso)
lado = min(sum(0.1 for i in range(10, 310) if toca(i / 10, j)) for j in range(24, 43))
if lado < 15: mal.append("0 V: el lado izquierdo se angosta a %.1f mm" % lado)
for k in range(1, 17):
    q = b.FindFootprintByReference("Q%d" % k).GetPosition(); n = sum(1 for t in vias if t.GetNetname() == "/GND" and 0 < mm(t.GetPosition().x - q.x) < 4 and 4 < mm(t.GetPosition().y - q.y) < 9)
    if n < 6: mal.append("Q%d: %d vías de 0 V" % (k, n))
# lo que toca la barra: nada de otras redes en la cara de abajo dentro de las islas y ninguna pata pasante
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetDrillSize().x and 32 < mm(p.GetPosition().x) - 100 < 169 and 23 < mm(p.GetPosition().y) - 100 < 36.5: mal.append(f.GetReference() + ": pata pasante sobre la barra")
if mal: print("FALLAS TÉRMICAS:", *mal, sep="\n - "); sys.exit(1)
print("Rack 16 rev B: 16 islas de %.0f mm² o más, %d vías o más por transistor, +V de %.1f mm y 0 V de %.1f mm en su punto más angosto, sin patas sobre la barra" % (peor, vmin, ancho, regreso))
