"""Marca de agua discreta en las hojas hechas aquí: el símbolo solo, sin nombre, al 6 %.
  marca_agua.py ENTRADA.pdf [SALIDA.pdf]     la pone, o cambia la marca vieja (azul, con nombre) por la nueva
Los manuales oficiales de los fabricantes no se marcan. Guarda agregando al final para que el archivo casi no cambie."""
import sys, os, shutil, pymupdf
AQUI = os.path.dirname(os.path.abspath(__file__)); W, H = 800, 532; OP = .06; SELLO = "marca-ap-2"

def imagen():
    """El símbolo centrado en un lienzo del tamaño de la marca vieja: así al cambiarla queda en su lugar."""
    from PIL import Image; import io
    s = Image.open(os.path.join(AQUI, "..", "..", "public", "datasheets", "img", "marca.png")).convert("RGBA").resize((H, H))
    s.putalpha(s.getchannel("A").point(lambda a: round(a * OP))); o = Image.new("RGBA", (W, H), (14, 106, 86, 0)); o.paste(s, ((W - H) // 2, 0)); b = io.BytesIO(); o.save(b, "PNG"); return b.getvalue()

def vieja(doc, im, ref):
    """Es la marca anterior si mide lo mismo y tiene la misma transparencia."""
    if (im[2], im[3]) != (ref.width, ref.height) or not im[1]: return False
    m = pymupdf.Pixmap(doc, im[1]).samples; r = pymupdf.Pixmap(None, ref).samples if ref.alpha else b""
    return len(m) == len(r) and sum(abs(a - b) for a, b in zip(m[::97], r[::97])) / (len(m) / 97) < 6

def marca(src, dst=None):
    if dst and dst != src: shutil.copy(src, dst)
    dst = dst or src; doc = pymupdf.open(dst)
    if doc.xref_get_key(-1, "Info")[0] != "null" and SELLO in (doc.metadata.get("keywords") or ""): return "ya la tenía"
    png = imagen(); ref = pymupdf.Pixmap(open(os.path.join(AQUI, "marca", "marca_agua.png"), "rb").read()); cambio = set(); nx = 0; puestas = 0
    for p in doc:
        v = [i[0] for i in p.get_images() if i[0] in cambio or vieja(doc, i, ref)]
        for x in v:
            if x not in cambio: p.replace_image(x, stream=png); cambio.add(x)
        if v: continue
        r = p.rect; w = min(r.width, r.height) * .6; h = w * H / W; c = pymupdf.Rect((r.width - w) / 2, (r.height - h) / 2, (r.width + w) / 2, (r.height + h) / 2)
        q = c * p.derotation_matrix; q.normalize()
        if nx: p.insert_image(q, xref=nx, rotate=-p.rotation % 360, overlay=True)
        else: nx = p.insert_image(q, stream=png, rotate=-p.rotation % 360, overlay=True)
        puestas += 1
    m = doc.metadata; m["keywords"] = " ".join(filter(None, [m.get("keywords"), SELLO])); doc.set_metadata(m)
    if doc.can_save_incrementally(): doc.save(dst, incremental=True, deflate=True, encryption=pymupdf.PDF_ENCRYPT_KEEP)
    else: doc.save(dst + ".t", garbage=3, deflate=True); doc.close(); os.replace(dst + ".t", dst)
    return f"{len(cambio)} cambiadas, {puestas} páginas nuevas"

if __name__ == "__main__": print(marca(*sys.argv[1:3]))
