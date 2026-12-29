import sys, json
pend, memf = sys.argv[1:3]; idx = sys.argv[3:]
P = json.load(open(pend)); M = json.load(open(memf))
for i in idx: M[P[int(i)]] = P[int(i)]
json.dump(M, open(memf, "w"), ensure_ascii=False, indent=0)
