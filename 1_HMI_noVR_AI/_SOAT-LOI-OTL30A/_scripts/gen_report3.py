# -*- coding: utf-8 -*-
"""Pass 3: them chieu UX/UI (khong trung A/B/C)."""
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
from dpa_core import model
M = model(r"F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v23.dpa")
els = M["elements"]; INTER={"1","2","5","6"}
def sc(e): return e["screen"]

# D3: nut dat 136x76 nhung TRUOT chuan ergo 160x90 (roi rac voi Pass A <136x76)
D3=[e for e in els if e["type"] in ("1","6") and e["w"]>0
    and (e["w"]<160 or e["h"]<90) and not (e["w"]<136 or e["h"]<76)]
# D4: font khong dong nhat trong cung kind/man
grp={}
for e in els:
    if e.get("label_en") and e["font_size"]>0:
        grp.setdefault((sc(e),e["kind"]),set()).add(e["font_size"])
D4=[{"screen":s,"kind":k,"fonts":sorted(v)} for (s,k),v in grp.items() if len(v)>=2]
# D8: nut ti le qua det/qua cao (w/h >6 hoac <1/6)
D8=[]
for e in els:
    if e["type"] in ("1","6") and e["w"]>0 and e["h"]>0:
        r=e["w"]/e["h"]
        if r>6 or r<1/6: D8.append({"screen":sc(e),"index":e["index"],"kind":e["kind"],"w":e["w"],"h":e["h"],"ratio":round(r,1)})
# D1: hang >=3 nut cung kind, khoang cach ngang KHONG deu
D1=[]
rows={}
for e in els:
    if e["type"] in ("1","6") and e["w"]>0: rows.setdefault(sc(e),[]).append(e)
for s,rs in rows.items():
    bykind={}
    for e in rs: bykind.setdefault(e["kind"],[]).append(e)
    for kind,es in bykind.items():
        # nhom theo hang (y gan nhau)
        es=sorted(es,key=lambda e:(round(e["y"]/20),e["x"]))
        line=[e for e in es if abs(e["y"]-es[0]["y"])<20]
        if len(line)>=3:
            gaps=[line[i+1]["x"]-(line[i]["x"]+line[i]["w"]) for i in range(len(line)-1)]
            gaps=[g for g in gaps if g>-5]
            if len(gaps)>=2 and (max(gaps)-min(gaps))>8:
                D1.append({"screen":s,"kind":kind,"n":len(line),"gaps":gaps})

cats=[("D3","Nut dat 136x76 nhung TRUOT chuan ergo 160x90",D3),
      ("D4","Font khong dong nhat trong cung loai/man",D4),
      ("D1","Hang nut khoang cach KHONG deu (>8px chenh)",D1),
      ("D8","Nut ti le qua det/cao (w/h >6 hoac <1/6)",D8)]
tot=sum(len(c[2]) for c in cats)
for k,d,i in cats: print(" %-3s %4d  %s"%(k,len(i),d))
print(" TONG PASS 3:",tot)
json.dump({k:i for k,_,i in cats}, open(r"F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/loi_pass3.json","w",encoding="utf-8"),ensure_ascii=False,indent=1,default=str)
