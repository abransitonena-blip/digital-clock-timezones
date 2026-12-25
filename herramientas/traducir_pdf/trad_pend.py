import sys, json, os
sys.path.insert(0, os.path.dirname(__file__))
from trad_lib import *
doc, memf, out = sys.argv[1:4]
B = json.load(open(doc)); mem = json.load(open(memf)) if os.path.exists(memf) else {}
seen = []; 
for b in B:
    for k, m, bb, i in units(b):
        if k in mem or k in seen or not necesita(k): continue
        seen.append(k)
json.dump(seen, open(out, "w"), ensure_ascii=False)
for n, k in enumerate(seen): print(n, "|", k)
print(len(seen), "pendientes,", sum(len(k.split()) for k in seen), "palabras")
