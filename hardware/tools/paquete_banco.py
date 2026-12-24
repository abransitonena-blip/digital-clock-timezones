#!/usr/bin/env python3
"""Arma ap-electric/banco/AP_HOME_BANCO.zip: todo lo que hace falta para pedir, imprimir y probar AP Home (Cerebro + Potencia Mini).
Mismo contenido -> mismo archivo (fechas fijas).      python3 tools/paquete_banco.py"""
import csv, glob, io, os, subprocess, sys, zipfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); AP = os.path.join(REPO, "ap-electric")
PLACAS = [("home_cerebro", "AP_HOME_CEREBRO"), ("home_potencia_mini", "AP_HOME_POT_MINI")]
JUEGOS, REPUESTO = 2, 1
STL = ["caja_home_mini", "tapa_home_mini", "caja_home_cerebro", "tapa_home_cerebro", "boton_home_cerebro"]
EXTRA = [("Cable de 4 hilos con conector JST XH 2.5 mm en las dos puntas, 1 a 1, 20 a 30 cm", "", 2, "Revisar que NO venga cruzado"),
         ("Cable USB-A con puntas sueltas o a Dupont hembra", "", 1, "Para programar por J3"),
         ("Tornillo de nailon M3 x 6", "", 4, "Placa Mini en su caja"), ("Tornillo M3 x 10", "", 6, "Tapa de la Mini, por fuera"), ("Tornillo M3 x 20", "", 4, "Tapa del Cerebro, sujeta también la placa")]


def filas(ruta): return list(csv.DictReader(open(ruta, encoding="utf-8-sig")))


def compras():
    """Las piezas que no monta el pedido económico: diferencia entre el BOM completo y el «solo SMD»."""
    s = io.StringIO(); w = csv.writer(s, lineterminator="\n"); w.writerow(["Pieza", "Placa", "Designadores", "Codigo LCSC", "Cantidad", "Nota"])
    for c, p in PLACAS:
        d = os.path.join(AP, c, "fabricacion", "jlcpcb"); smd = {f["Designator"] for f in filas(os.path.join(d, p + "_BOM_JLCPCB_solo_SMD.csv"))}
        for f in filas(os.path.join(d, p + "_BOM_JLCPCB.csv")):
            if f["Designator"] not in smd:
                w.writerow([f["Comment"], p, f["Designator"], f["LCSC Part #"], int(f["Cantidad"]) * (JUEGOS + REPUESTO), "SOLDAR AL FINAL (parte E de la guía)" if f["Designator"] == "PS1" else "Soldar a mano"])
    for n, cod, k, nota in EXTRA: w.writerow([n, "", "", cod, k, nota])
    return s.getvalue()


def main():
    for c, p in PLACAS:
        r = subprocess.run([sys.executable, "tools/revisar_pedido.py", "ap-electric/" + c, p], cwd=REPO, capture_output=True, text=True)
        if "RESULTADO: sin errores" not in r.stdout: print(r.stdout); raise SystemExit("no se arma el paquete: el pedido de %s tiene errores" % p)
    m = {"LEEME_PRIMERO.txt": """AP HOME - PAQUETE DE BANCO (Cerebro + Potencia Mini)

ESTADO: diseno verificado solo por software. NADA se ha fabricado ni medido. Sin certificacion.
NO instalar. NO vender. La parte de 127 V la prueba solo una persona competente.

1. Que otra persona revise el esquema y la placa con 3_guia/REVISION_HOME.md (20 preguntas).
2. 1_pedir     archivos para JLCPCB (Gerber, BOM y CPL solo SMD) y COMPRAS.csv para lo demas.
3. 2_imprimir  cajas en STL. El plastico impreso comun NO sirve para dejarlo con 127 V.
4. 3_guia      BANCO_HOME.md: las pruebas en orden. La fuente PS1 se suelda AL FINAL.
5. 4_programa  APControl_completo_0x0.bin (se graba en la direccion 0x0).
6. 5_registro  plantilla para anotar mediciones.
""", "1_pedir/COMPRAS.csv": compras()}
    a = {}
    for c, p in PLACAS:
        d = os.path.join(AP, c, "fabricacion")
        for n in ("%s_gerber_JLCPCB.zip", "%s_BOM_JLCPCB_solo_SMD.csv", "%s_CPL_JLCPCB_solo_SMD.csv"): a["1_pedir/" + n % p] = os.path.join(d, "jlcpcb", n % p)
        a["3_guia/%s_esquema.pdf" % p] = os.path.join(d, "esquema", p + "_esquema.pdf"); a["3_guia/%s_ensamble.pdf" % p] = os.path.join(d, "pcb", "ensamble_lado_componentes.pdf")
    for n in STL: a["2_imprimir/%s.stl" % n] = os.path.join(AP, "accesorios", "stl", n + ".stl")
    for n in ("REVISION_HOME.md", "BANCO_HOME.md", "PROCESO.md"): a["3_guia/" + n] = os.path.join(AP, n)
    a["4_programa/APControl_completo_0x0.bin"] = os.path.join(AP, "firmware", "binarios", "APControl_completo_0x0.bin"); a["5_registro/PLANTILLA.json"] = os.path.join(AP, "banco", "PLANTILLA.json")
    m.update({k: open(v, "rb").read() for k, v in a.items()})
    sal = os.path.join(AP, "banco", "AP_HOME_BANCO.zip")
    with zipfile.ZipFile(sal, "w", zipfile.ZIP_DEFLATED) as z:
        for k in sorted(m):
            i = zipfile.ZipInfo("AP_HOME_BANCO/" + k, (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; z.writestr(i, m[k])
    print("%s: %d archivos, %d KB" % (os.path.relpath(sal, REPO), len(m), os.path.getsize(sal) // 1024)); print(m["1_pedir/COMPRAS.csv"])


if __name__ == "__main__":
    main()
