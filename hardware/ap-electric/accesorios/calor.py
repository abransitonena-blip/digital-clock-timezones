#!/usr/bin/env python3
"""Cuenta térmica de los módulos Rack: cuánto calienta cada transistor o relé y cuándo hace falta disipador. CALCULADO con hojas de datos; nada medido.
Fuentes: NCV8406A (onsemi): RDS(on) máx. a 5 V = 240 mΩ a 25 °C y 520 mΩ a 150 °C; unión-soldadura 7 °C/W; unión-aire 69 °C/W con 1 in² de cobre de 1 oz.
G2RL-1-E DC24 (Omron): bobina de 1440 Ω. Supuestos marcados con [H]: aire quieto en tablero, placa de aluminio vertical con una cara útil.
    python3 calor.py"""
import math

R25, R150, JS, JA = 0.240, 0.520, 7.0, 69.0
VIAS, D_VIA, CU_VIA, LARGO, K_CU = 20, 0.30, 0.020, 1.6, 390.0             # 20 vías de 0.3 mm con 20 µm de cobre [H: típico de fábrica]
ISLA_BARRA = 8.0 * 13.5                                                    # mm² de cada isla sobre la barra
PAD_T, PAD_K = 2.65, 3.0                                                   # almohadilla aislante de 3 mm comprimida, 3 W/m·K [H]
PLACA_M2, H_AIRE = 0.1824 * 0.1064, 10.0                                   # una cara de la placa trasera; convección + radiación [H]
T_MAX, T_META = 150.0, 110.0                                               # el transistor se protege por encima de 150; meta de diseño [H]


def r_vias(): return LARGO * 1e-3 / (K_CU * math.pi * D_VIA * CU_VIA * 1e-6 * VIAS)
def r_pad(): return PAD_T * 1e-3 / (PAD_K * ISLA_BARRA * 1e-6)
def r_placa(): return 1 / (H_AIRE * PLACA_M2)
def rds(t): return R25 + (R150 - R25) * (t - 25) / 125.0


def union(amp, n, amb, disipador):
    """Temperatura de unión con n salidas a `amp` A. None = se dispara (no hay equilibrio por debajo de 175 °C)."""
    t = amb
    for _ in range(200):
        p = amp * amp * rds(t); u = amb + (p * (JS + r_vias() + r_pad()) + n * p * r_placa() if disipador else p * JA)
        if u > 175: return None
        t = 0.5 * t + 0.5 * u
    return t


def tabla(amb=40.0, total=7.5):
    f = []
    for a in (0.5, 1.0, 1.5, 2.0):
        n = min(16, int(total / a)); f.append((a, n, union(a, n, amb, False), union(a, n, amb, True)))
    return f


if __name__ == "__main__":
    print("vías %.1f °C/W · almohadilla %.1f °C/W · placa al aire %.1f °C/W" % (r_vias(), r_pad(), r_placa()))
    print("| Corriente por salida | Salidas a la vez (fusible de 7.5 A) | Unión sin disipador | Unión con disipador |\n|---|---|---|---|")
    g = lambda t: "se dispara la protección" if t is None or t > T_MAX else "%.0f °C%s" % (t, "" if t <= T_META else " (sin margen)")
    for a, n, s, c in tabla(): print("| %.1f A | %d | %s | %s |" % (a, n, g(s), g(c)))
    print("RL4: 4 bobinas de 24 V = %.1f W repartidos" % (4 * 24 * 24 / 1440))
    print("Relé 16: 16 bobinas de 24 V = %.1f W repartidos" % (16 * 24 * 24 / 2880))
