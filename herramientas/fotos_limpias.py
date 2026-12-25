"""Pone las fotos de fondo blanco (carpeta con <id>.jpg) en las tarjetas; la original queda en «foto» y se ve dentro de la ficha.
   python3 herramientas/fotos_limpias.py CARPETA"""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import biblioteca as B
# aquí el recorte perdía patas, cristal o la lengüeta: se quedan con su foto original
MAL = set("""1n4001 1n4007 1n4148 1n5408 1n5817 1n5819 1n5822 2n5551 a1302 bh1750 esp32 esp32-c3 esp32-c3-wroom esp8266 hs0038 itr8307 opt101 pt2262 mmbt3904 sm712 moc3052 smbj
uf4007 us1881 vishay-26011 vishay-26012 vishay-26017 vishay-26022 vishay-28161 ws2812b""".split())
def main(d):
    c, ini, fin = B.lee(); n = 0
    for e in c:
        p = os.path.join(d, e["id"] + ".jpg")
        if e.get("credito") != "Foto: LCSC" or e.get("limpia") or e["id"] in MAL or not os.path.exists(p): continue
        q = f"img/{e['id']}-b.jpg"; Image.open(p).convert("RGB").resize((330, 330), Image.LANCZOS).save(B.ruta(q), quality=84, optimize=True)
        e["foto"] = e["imagen"]; e["imagen"] = q; e["limpia"] = True; n += 1
    B.guarda(c, ini, fin); return n
if __name__ == "__main__": print(main(sys.argv[1]))
