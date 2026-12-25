"""Pone F2 y la red GNDL en la placa ya ruteada, sin volver a rutear lo demás. Se corre una vez, dentro del contenedor: python3 gen/injertar_f2.py
Toma pieza, posición y pistas de make.py; una placa ruteada de nuevo desde cero ya las trae."""
import os, uuid
import make as M
import placa, pcbnew
from placa import P, mm

placa._defaults(M)
ruta = os.path.join(M.KI, M.PROJECT + ".kicad_pcb")
b = pcbnew.LoadBoard(ruta)
assert not b.FindFootprintByReference("F2"), "F2 ya está en la placa"
red = pcbnew.NETINFO_ITEM(b, "/GNDL"); b.Add(red)
for ref in ("JL1", "JL2"):
    for pad in b.FindFootprintByReference(ref).Pads():
        if pad.GetNumber() == "4":
            pad.SetNet(red)
c = next(c for c in M.C_ if c[0] == "F2")
lib, nom = c[3].split(":")
f = pcbnew.FootprintLoad(os.path.join(placa.FPL, lib + ".pretty"), nom)
f.SetFPID(pcbnew.LIB_ID(lib, nom)); f.SetReference("F2"); f.SetValue(c[1]); f.Value().SetVisible(False)
x, y, g = M.POS["F2"][:3]
f.SetPosition(P(x, y)); f.SetOrientationDegrees(g); f.SetPath(pcbnew.KIID_PATH("/" + str(uuid.uuid5(M.NS, "F2"))))
b.Add(f)
for pad in f.Pads():
    pad.SetNet(b.FindNet("/" + c[4][pad.GetNumber()]))
for it in M.PRE:
    if it[0] == "GNDL" or (it[0] == "GND" and it[2][0] == (77.15, 89.5)):
        for a, d in zip(it[2], it[2][1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*d)); t.SetWidth(mm(it[1]))
            t.SetLayer(pcbnew.B_Cu if len(it) > 3 else pcbnew.F_Cu); t.SetNet(b.FindNet("/" + it[0])); t.SetLocked(True); b.Add(t)
for n, x, y in M.PREVIAS:
    if n == "GNDL":
        v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetNet(red); v.SetLocked(True); b.Add(v)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(ruta)
placa.write_project(M); placa.schematic(M)
print("F2 puesto")
