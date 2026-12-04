"""Suaviza figuras de 1 bit (CCITT/JBIG2) de un PDF para que se vean nítidas en iPhone y al hacer zoom.
Los visores móviles dibujan mal las imágenes de 1 bit (dientes de sierra, líneas rotas). Aquí cada figura se
pasa a 8 bits de gris con sobremuestreo (Lanczos x2) y un ligero enfoque, conservando posición y tamaño.
Uso: python3 -I mejorar_figuras.py entrada.pdf salida.pdf [factor=2]"""
import sys, io, pymupdf
from PIL import Image, ImageFilter

def mejorar(src, dst, f=2, minw=300):
    d = pymupdf.open(src); hechos = set(); n = 0
    for page in d:
        for im in page.get_images(full=True):
            x = im[0]
            if x in hechos or im[4] != 1 or im[2] < minw or im[1]:  # bpc=1, ancho, sin smask
                continue
            hechos.add(x)
            if "ImageMask" in d.xref_object(x, compressed=True):
                continue
            try:
                pix = pymupdf.Pixmap(d, x)
                g = Image.frombytes("L", (pix.width, pix.height), pix.samples) if pix.n == 1 else Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L")
                g = g.resize((g.width * f, g.height * f), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=80, threshold=2))
                b = io.BytesIO(); g.save(b, "JPEG", quality=88, optimize=True)
                page.replace_image(x, stream=b.getvalue()); n += 1
            except Exception as e:
                print("omitida", x, e)
    d.save(dst, garbage=3, deflate=True, deflate_images=True)
    return n

if __name__ == "__main__":
    print("figuras mejoradas:", mejorar(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2))
