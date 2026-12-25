#!/usr/bin/env python3
"""PLC Fuerza: comprueba en la placa ruteada los caminos de corriente y de calor (DRC no los mira) y calcula pérdidas y caídas.
Dentro del contenedor, desde hardware/:  python3 tools/revisar_calor_fuerza.py
Las temperaturas son de cálculo, con supuestos escritos abajo. Falta medirlas en una placa armada (ver ap-electric/PLC_DOS_PIEZAS.md)."""
import sys
import numpy as np
import pcbnew
b = pcbnew.LoadBoard("ap-electric/plc_fuerza/kicad/AP_PLC_FUERZA.kicad_pcb"); mm = pcbnew.ToMM; mal = []
CAPAS = {"F": (pcbnew.F_Cu, .070), "1": (pcbnew.In1_Cu, .035), "2": (pcbnew.In2_Cu, .035), "B": (pcbnew.B_Cu, .070)}      # espesor de cobre, mm (2 oz afuera, 1 oz adentro)
RHO = 1.724e-5 * (1 + .00393 * 55)                      # ohm·mm a 75 °C
PASO = 0.8
lleno = {}
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for n, (c, _) in CAPAS.items():
        if z.IsOnLayer(c): lleno.setdefault((z.GetNetname(), n), []).append(z.GetFilledPolysList(c))
vias = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
pt = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(100 + float(x)), pcbnew.FromMM(100 + float(y)))


def malla(red, x0, y0, x1, y1):
    """conductancia de lámina (1/ohm) por celda: suma de las capas donde esa red tiene cobre, unidas por vías"""
    X, Y = np.arange(x0, x1, PASO), np.arange(y0, y1, PASO); g = np.zeros((len(Y), len(X)))
    for n, (_, e) in CAPAS.items():
        ps = lleno.get((red, n), [])
        for j, y in enumerate(Y):
            for i, x in enumerate(X):
                if any(p.Contains(pt(x, y)) for p in ps): g[j, i] += e / RHO
    return X, Y, g


def caida(X, Y, g, fuentes, tierra):
    """reparto de corriente en la lámina (diferencias finitas, gradiente conjugado). fuentes = [(x, y, A)], tierra = [(x, y)]. Devuelve el potencial."""
    act = g > 0; idx = -np.ones(g.shape, int); idx[act] = np.arange(act.sum()); n = act.sum(); f, c, v = [], [], []; diag = np.full(n, 1e-9); I = np.zeros(n)
    for dj, di in ((0, 1), (1, 0)):
        a = idx[:g.shape[0] - dj, :g.shape[1] - di]; q = idx[dj:, di:]; ga, gq = g[:g.shape[0] - dj, :g.shape[1] - di], g[dj:, di:]; s = (a >= 0) & (q >= 0); k = 2 * ga[s] * gq[s] / (ga[s] + gq[s])
        f += [a[s], q[s]]; c += [q[s], a[s]]; v += [-k, -k]; np.add.at(diag, a[s], k); np.add.at(diag, q[s], k)
    cel = lambda x, y: min(((X[i] - x) ** 2 + (Y[j] - y) ** 2, idx[j, i]) for j in range(max(0, int((y - Y[0]) / PASO) - 6), min(len(Y), int((y - Y[0]) / PASO) + 7)) for i in range(max(0, int((x - X[0]) / PASO) - 6), min(len(X), int((x - X[0]) / PASO) + 7)) if idx[j, i] >= 0)[1]
    for x, y, i in fuentes: I[cel(x, y)] += i
    for x, y in tierra: diag[cel(x, y)] += 1e6
    F, C_, K = np.concatenate(f), np.concatenate(c), np.concatenate(v)
    por = lambda x: diag * x + np.bincount(F, K * x[C_], n)
    V = np.zeros(n); r = I.copy(); z_ = r / diag; p = z_.copy(); rz = r @ z_
    for _ in range(6000):
        q = por(p); al = rz / (p @ q); V += al * p; r -= al * q
        if np.abs(r).max() < 1e-7: break
        z_ = r / diag; rn = r @ z_; p = z_ + rn / rz * p; rz = rn
    U = np.full(g.shape, np.nan); U[act] = V
    dens = 0
    for dj, di in ((0, 1), (1, 0)):                       # densidad máxima, A por mm de ancho, lejos de fuentes y bornas
        A, B = U[:g.shape[0] - dj, :g.shape[1] - di], U[dj:, di:]; gg = np.minimum(g[:g.shape[0] - dj, :g.shape[1] - di], g[dj:, di:]); J = np.abs(A - B) * gg / PASO; dens = max(dens, np.nanpercentile(J, 99.5))
    return U, dens, sum(U[np.where(idx == cel(x, y))][0] * i for x, y, i in fuentes)


Q = {k: b.FindFootprintByReference("QH%d" % k).GetPosition() for k in range(1, 9)}; Q = {k: (mm(p.x) - 100, mm(p.y) - 100) for k, p in Q.items()}
vmin = min(sum(1 for t in vias if t.GetNetname() == "/V24" and abs(mm(t.GetPosition().x) - 100 - x) < 2.7 and abs(mm(t.GetPosition().y) - 100 - y) < 1.2) for x, y in Q.values())
if vmin < 15: mal.append("solo %d vías bajo una aleta" % vmin)
area = sum(p.Area() for p in lleno[("/V24", "B")]) / 1e12
if area < 2000: mal.append("+V de abajo: %.0f mm²" % area)
J1 = b.FindFootprintByReference("J1"); mas = [(mm(p.GetPosition().x) - 100, mm(p.GetPosition().y) - 100) for p in J1.Pads() if p.GetNumber() == "1"]; cero = [(mm(p.GetPosition().x) - 100, mm(p.GetPosition().y) - 100) for p in J1.Pads() if p.GetNumber() == "2"]
X, Y, g = malla("/V24", 1, 1, 175, 46); _, d24, p24 = caida(X, Y, g, [(x, y, 5) for x, y in Q.values()], mas)
X, Y, g = malla("/GND", 1, 1, 175, 99); jo = [(mm(p.GetPosition().x) - 100, mm(p.GetPosition().y) - 100) for k in range(6, 14) for p in b.FindFootprintByReference("J%d" % k).Pads() if p.GetNumber() == "2"]
_, d0, p0 = caida(X, Y, g, [(x, y, 5) for x, y in jo], cero)
pq = 0
for k in range(1, 9):
    x = Q[k][0]; X, Y, g = malla("/Q%d" % k, x - 8, 2, x + 8, 29); p1 = [p for p in b.FindFootprintByReference("J%d" % (5 + k)).Pads() if p.GetNumber() == "1"][0].GetPosition()
    _, dq, w = caida(X, Y, g, [(x + a, 27.3, 9 / 3) for a in (-1.27, 0, 1.27)], [(mm(p1.x) - 100, mm(p1.y) - 100)]); pq = max(pq, w)
    if dq > 9 / 2.5: mal.append("Q%d: %.1f A/mm" % (k, dq))
# cobre de abajo dentro de la zona del disipador: solo +V, 0 V y pistas de señal tapadas por la máscara; ninguna pata pasante
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetDrillSize().x and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and 4 < mm(p.GetPosition().x) - 100 < 169 and 22.5 < mm(p.GetPosition().y) - 100 < 46: mal.append(f.GetReference() + ": pata pasante bajo el disipador")
# calor: RDS(on) máxima a 150 °C (22 mΩ) como peor caso; típica a 25 °C (10 mΩ) x 1.5 como caso normal
peor, normal = 8 * 5 ** 2 * .022, 8 * 5 ** 2 * .015; cobre = p24 + p0 + 8 * pq * (5 / 9) ** 2
RJC, RVIAS, RLAM, RDIS = 1.0, 2.1, 2.1, 1.6          # K/W: unión-aleta (hoja de datos); 15 vías de 0.3 mm; lámina de 1.06 mm ya comprimida y 3 W/mK sobre ~170 mm² por interruptor; disipador de 152 x 84 mm con aletas de 16 mm, sin ventilador (supuesto)
tj = lambda ta, w1, tot: ta + tot * RDIS + w1 * (RLAM + RVIAS + RJC)
ta = 50
print("PLC Fuerza: %d vías o más bajo cada interruptor, +V de abajo %.0f mm²" % (vmin, area))
print("  40 A (8 x 5 A): se pierden %.1f W en +V, %.1f W en 0 V; densidad %.1f y %.1f A/mm" % (p24, p0, d24, d0))
print("  pérdidas del conjunto: %.1f W en lo normal, %.1f W en el peor caso; un canal a 9 A: %.2f W + %.2f W de cobre" % (normal + cobre, peor + cobre, 81 * .022, pq))
print("  unión del interruptor con aire a %d °C: %.0f °C (8 x 5 A, peor caso) y %.0f °C (un canal a 9 A con los demás a 4.4 A). Máximo del fabricante: 150 °C" % (ta, tj(ta, .55, peor + cobre), tj(ta, 1.78, 1.78 + 7 * 4.43 ** 2 * .022 + cobre)))
if p24 > 3 or p0 > 3: mal.append("caída excesiva en los planos")
if tj(ta, 1.78, 1.78 + 7 * 4.43 ** 2 * .022 + cobre) > 110: mal.append("unión arriba de 110 °C")
if mal: print("FALLAS:", *mal, sep="\n - "); sys.exit(1)
