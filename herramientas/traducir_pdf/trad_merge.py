import sys, json, os
pend, es, memf = sys.argv[1:4]
P = json.load(open(pend)); E = json.load(open(es)); M = json.load(open(memf)) if os.path.exists(memf) else {}
for i, t in E.items(): M[P[int(i)]] = t
json.dump(M, open(memf, "w"), ensure_ascii=False, indent=0); print(len(M), "entradas en la memoria")
