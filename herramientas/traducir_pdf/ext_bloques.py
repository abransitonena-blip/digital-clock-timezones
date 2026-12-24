import pymupdf, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trad_lib import mate
src, out = sys.argv[1], sys.argv[2]
doc = pymupdf.open(src); B = []
for pn, page in enumerate(doc):
    d = page.get_text("dict")
    for b in d["blocks"]:
        if b["type"] != 0: continue
        LL = []; sizes = []; bold = 0; n = 0; col = 0
        for l in b["lines"]:
            seg = None
            for s in l["spans"]:
                if not s["text"].strip(): 
                    if seg: seg["text"] += s["text"]
                    continue
                sizes.append(s["size"]); bold += bool(s["flags"] & 16); n += 1; col = s["color"]
                if seg and s["bbox"][0] - seg["bbox"][2] <= 3.0 * s["size"]:
                    seg["text"] += s["text"]; seg["s"].append(s); seg["bbox"][2] = s["bbox"][2]; seg["bbox"][1] = min(seg["bbox"][1], s["bbox"][1]); seg["bbox"][3] = max(seg["bbox"][3], s["bbox"][3])
                else:
                    if seg: LL.append(seg)
                    seg = dict(bbox=list(s["bbox"]), text=s["text"], dir=[round(l["dir"][0]), round(l["dir"][1])], s=[s])
            if seg: LL.append(seg)
        for x in LL:
            if mate(x.pop("s")): x["f"] = 1
            x["text"] = x["text"].strip(); x["bbox"] = [round(v, 1) for v in x["bbox"]]
        LL = [x for x in LL if x["text"]]
        if not LL: continue
        bb = [min(x["bbox"][0] for x in LL), min(x["bbox"][1] for x in LL), max(x["bbox"][2] for x in LL), max(x["bbox"][3] for x in LL)]
        B.append(dict(id=len(B), p=pn, bbox=bb, size=round(sum(sizes)/len(sizes), 1), bold=bold > n/2, color=col, text=" ".join(x["text"] for x in LL), lines=LL))
json.dump(B, open(out, "w"), ensure_ascii=False, indent=0)
print(len(B), "bloques,", sum(len(b["text"].split()) for b in B), "palabras")
