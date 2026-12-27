#!/usr/bin/env python3
"""Une UNA red que el ruteador dejó suelta, sin tocar lo demás: busca el camino más corto en una cuadrícula de 0.1 mm y dos capas.
    python3 tools/unir_red.py placa.kicad_pcb RED REF1-PATA REF2-PATA [ancho]        (en el contenedor de KiCad, con la placa ya ruteada)
Respeta 0.2 mm a cobre ajeno y 0.5 mm a la orilla. Después rellena las zonas; el DRC de KiCad tiene la última palabra."""
import heapq, sys
import pcbnew
f, red, a, b = sys.argv[1:5]; ancho = float(sys.argv[5]) if len(sys.argv) > 5 else 0.25; P = 0.1; SEP = 0.21; VIA, BAR = 0.6, 0.3
B = pcbnew.LoadBoard(f); mm = pcbnew.ToMM; nm = pcbnew.FromMM; bb = B.GetBoardEdgesBoundingBox(); BX, BY, BW, BH = (mm(v) for v in (bb.GetX(), bb.GetY(), bb.GetWidth(), bb.GetHeight()))
X0, Y0 = BX // .5 * .5, BY // .5 * .5; NX, NY = int((BX + BW - X0) / P) + 1, int((BY + BH - Y0) / P) + 1      # origen a medio milímetro: las patas de paso 0.5 caen en la cuadrícula
CAPAS = (pcbnew.F_Cu, pcbnew.B_Cu); pista = [bytearray(NX * NY) for _ in CAPAS]; via = bytearray(NX * NY); nombre = "/" + red


def pinta(m, poli):
    for o in range(poli.OutlineCount()):
        c = poli.Outline(o); pts = [((mm(c.CPoint(i).x) - X0) / P, (mm(c.CPoint(i).y) - Y0) / P) for i in range(c.PointCount())]; ys = [p[1] for p in pts]
        for j in range(max(0, int(min(ys))), min(NY - 1, int(max(ys)) + 1) + 1):
            xs = sorted(p[0] + (j - p[1]) * (q[0] - p[0]) / (q[1] - p[1]) for p, q in zip(pts, pts[1:] + pts[:1]) if (p[1] <= j) != (q[1] <= j))
            for u, v in zip(xs[::2], xs[1::2]):
                i0, i1 = max(0, int(u)), min(NX - 1, int(v) + 1)
                if i1 >= i0: m[j * NX + i0:j * NX + i1 + 1] = b"\1" * (i1 - i0 + 1)


def bloquea(it, capa, m, extra):
    s = pcbnew.SHAPE_POLY_SET(); it.TransformShapeToPolygon(s, capa, nm(extra), nm(0.01), pcbnew.ERROR_OUTSIDE); pinta(m, s)


cosas = list(B.GetPads()) + list(B.GetTracks())
for it in cosas:
    for k, c in enumerate(CAPAS):
        if not it.IsOnLayer(c): continue
        if it.GetNetname() != nombre: bloquea(it, c, pista[k], SEP + ancho / 2); bloquea(it, c, via, SEP + VIA / 2)
    if it.GetClass() == "PAD" and it.GetNetname() == nombre: [bloquea(it, c, via, .1 + VIA / 2) for c in CAPAS if it.IsOnLayer(c)]      # ninguna vía en la pata: se llevaría la soldadura
    if it.GetClass() in ("PCB_VIA",) or getattr(it, "HasHole", lambda: False)(): bloquea(it, CAPAS[0], via, 0.26 + BAR / 2)
for z in B.Zones():
    if z.GetIsRuleArea() and z.GetDoNotAllowTracks(): [pinta(m, z.Outline()) for m in pista + [via]]
for m, d in ((pista[0], .5 + ancho / 2), (pista[1], .5 + ancho / 2), (via, .5 + VIA / 2)):
    x0, x1, y0, y1 = [int(v / P) + 1 for v in (BX + d - X0, BX + BW - d - X0 - P, BY + d - Y0, BY + BH - d - Y0 - P)]
    for k in range(NY):
        if not y0 <= k <= y1: m[k * NX:(k + 1) * NX] = b"\1" * NX
        else: m[k * NX:k * NX + x0] = b"\1" * x0; m[k * NX + x1 + 1:(k + 1) * NX] = b"\1" * (NX - x1 - 1)


def pata(t):
    r, n = t.rsplit("-", 1); p = next(p for p in B.FindFootprintByReference(r).Pads() if p.GetNumber() == n); assert p.GetNetname() == nombre, p.GetNetname()
    q = p.GetPosition(); return round((mm(q.x) - X0) / P), round((mm(q.y) - Y0) / P), p


(ax, ay, pa), (bx, by, pb) = pata(a), pata(b); DIR = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
h = lambda x, y: max(abs(x - bx), abs(y - by)) + .4142 * min(abs(x - bx), abs(y - by)); ini = (ax, ay, 0); G = {ini: 0}; de = {}; Q = [(h(ax, ay), ini)]; hecho = set(); fin = None
while Q:
    _, s = heapq.heappop(Q)
    if s in hecho: continue
    hecho.add(s); x, y, k = s
    if (x, y, k) == (bx, by, 0): fin = s; break
    for dx, dy, c in DIR:
        u, v = x + dx, y + dy
        if 0 <= u < NX and 0 <= v < NY and not pista[k][v * NX + u]:
            g = G[s] + c; t = (u, v, k)
            if g < G.get(t, 1e9): G[t] = g; de[t] = s; heapq.heappush(Q, (g + h(u, v), t))
    if not via[y * NX + x] and not pista[1 - k][y * NX + x]:
        g = G[s] + 25; t = (x, y, 1 - k)
        if g < G.get(t, 1e9): G[t] = g; de[t] = s; heapq.heappush(Q, (g + h(x, y), t))
if not fin: print("sin camino para", red, "· celdas vistas:", len(hecho)); sys.exit(1)
C = [fin]
while C[-1] in de: C.append(de[C[-1]])
C.reverse(); red_ = B.FindNet(nombre); pos = lambda s: pcbnew.VECTOR2I(nm(X0 + s[0] * P), nm(Y0 + s[1] * P)); i = 0; nv = 0
def traza(p, q, k): t = pcbnew.PCB_TRACK(B); t.SetStart(p); t.SetEnd(q); t.SetWidth(nm(ancho)); t.SetLayer(CAPAS[k]); t.SetNet(red_); B.Add(t)
traza(pa.GetPosition(), pos(C[0]), 0); traza(pos(C[-1]), pb.GetPosition(), 0)
while i < len(C) - 1:
    if C[i][2] != C[i + 1][2]:
        v = pcbnew.PCB_VIA(B); v.SetPosition(pos(C[i])); v.SetWidth(nm(VIA)); v.SetDrill(nm(BAR)); v.SetNet(red_); B.Add(v); nv += 1; i += 1; continue
    d = (C[i + 1][0] - C[i][0], C[i + 1][1] - C[i][1]); j = i + 1
    while j < len(C) - 1 and C[j + 1][2] == C[i][2] and (C[j + 1][0] - C[j][0], C[j + 1][1] - C[j][1]) == d: j += 1
    traza(pos(C[i]), pos(C[j]), C[i][2]); i = j
pcbnew.ZONE_FILLER(B).Fill(B.Zones()); B.Save(f); print("%s unida: %.1f mm, %d vías" % (red, G[fin] * P, nv))
