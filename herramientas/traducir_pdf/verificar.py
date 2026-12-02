import sys, os, json, glob, subprocess
sys.path.insert(0, os.path.dirname(__file__))
import pymupdf
from trad_lib import units, necesita
ENG = ("the ","and ","of the","with ","for ","is ","are ","this ","that ","from ")
def ingles(pdf):
    n = 0; tot = 0
    for pg in pymupdf.open(pdf):
        for l in pg.get_text().split("\n"):
            t = l.strip().lower() + " "
            if len(t) < 12: continue
            tot += 1
            if sum(w in t for w in ENG) >= 1 and necesita(l): n += 1
    return n, tot
for a in sys.argv[1:]:
    for f in sorted(glob.glob(f"agents/{a}/out/*_ES.pdf")):
        i = os.path.basename(f)[:-7]
        o = ingles(f"/home/user/digital-clock-timezones/public/datasheets/pdf/{i}.pdf"); t = ingles(f)
        print(f"{a:3} {i:16} inglés restante: {t[0]:4}/{t[1]:4} líneas (original {o[0]}/{o[1]})  = {100*t[0]/max(o[0],1):.0f}% del original")
