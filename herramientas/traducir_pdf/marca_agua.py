import sys, pymupdf
logo_png, src, dst = sys.argv[1:4]
png = open(logo_png, "rb").read()
doc = pymupdf.open(src); xref = 0
ar = pymupdf.Pixmap(png); ar = ar.height / ar.width
for page in doc:
    r = page.rect; w = r.width * 0.6; h = w * ar
    box = pymupdf.Rect(r.x0 + (r.width - w) / 2, r.y0 + (r.height - h) / 2, r.x0 + (r.width + w) / 2, r.y0 + (r.height + h) / 2)
    if xref: page.insert_image(box, xref=xref, overlay=True)
    else: xref = page.insert_image(box, stream=png, overlay=True)
doc.save(dst, garbage=3, deflate=True)
