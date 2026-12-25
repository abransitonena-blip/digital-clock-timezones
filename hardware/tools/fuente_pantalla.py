#!/usr/bin/env python3
"""Genera ap-electric/firmware/APRack/letra.h: DejaVu Sans suavizada (4 bits por punto) en tres tamaños para la pantalla del PLC Cerebro.
DejaVu es de uso libre (derivada de Bitstream Vera). Requiere Pillow. Uso, desde hardware/:  python3 tools/fuente_pantalla.py"""
import os
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__))
D = "/usr/share/fonts/truetype/dejavu/"
LETRAS = [chr(c) for c in range(32, 127)] + list("°±·áéíóúüñÁÉÍÓÚÑ¿¡µ²‹›")


def fuente(nombre, archivo, tam, letras):
    f = ImageFont.truetype(D + archivo, tam)
    sube, baja = f.getmetrics()
    datos, tabla = [], []
    for ch in sorted(set(letras)):
        x0, y0, x1, y1 = f.getbbox(ch)
        w, h = max(0, x1 - x0), max(0, y1 - y0)
        im = Image.new("L", (w + 1, h + 1), 0)
        ImageDraw.Draw(im).text((-x0, -y0), ch, font=f, fill=255)
        px = [min(15, (im.getpixel((x, y)) + 8) // 17) for y in range(h) for x in range(w)]
        if len(px) % 2:
            px.append(0)
        tabla.append((ord(ch), len(datos), w, h, x0, y0, round(f.getlength(ch))))
        datos += [px[i] << 4 | px[i + 1] for i in range(0, len(px), 2)]
    s = "static const uint8_t %s_b[] PROGMEM = {%s};\n" % (nombre, ",".join(map(str, datos)))
    s += "static const Glifo %s_g[] PROGMEM = {%s};\n" % (nombre, ",".join("{%d,%d,%d,%d,%d,%d,%d}" % t for t in tabla))
    return s + "static const Letra %s = {%s_b, %s_g, %d, %d};\n" % (nombre, nombre, nombre, len(tabla), sube + baja), len(datos)


s = ("// Generado por tools/fuente_pantalla.py (DejaVu Sans). No editar a mano.\n#pragma once\n#include <stdint.h>\n#ifndef PROGMEM\n#define PROGMEM\n#endif\nnamespace pantalla {\n"
     "struct Glifo { uint16_t c; uint16_t i; uint8_t w, h; int8_t x, y; uint8_t av; };\nstruct Letra { const uint8_t* b; const Glifo* g; uint16_t n; uint8_t alto; };\n")
tot = 0
for a in (("CHICA", "DejaVuSans.ttf", 11, LETRAS), ("MEDIA", "DejaVuSans-Bold.ttf", 13, LETRAS), ("GRANDE", "DejaVuSans-Bold.ttf", 21, "0123456789.-+ ")):
    t, n = fuente(*a)
    s += t
    tot += n
open(os.path.join(AQUI, "..", "ap-electric", "firmware", "APRack", "letra.h"), "w").write(s + "}  // namespace pantalla\n")
print("letra.h:", tot, "bytes de dibujo")
