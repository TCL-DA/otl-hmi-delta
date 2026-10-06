# -*- coding: utf-8 -*-
"""Pass 4: LOI HIEN THI (chong chu/so/anh) + THIEU THONG MINH."""
import sys, io, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
from dpa_core import model
M = model(r"F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v23.dpa")
els = M["elements"]; PX,PY=M["panel"]
INTER={"1","2","5","6"}
def sc(e): return e["screen"]
def disp(e):  # phan tu co ve ra man
    return e["w"]>0 and e["h"]>0 and (e.get("label_en") or e["type"] in ("1","2","3","4","5","6"))

# ---------- E1: chong lap MOI phan tu hien thi (tru nut-nut da tinh o Phan A) ----------
by={}
for e in els:
    if disp(e): by.setdefault(sc(e),[]).append(e)
E1=[]
for s,rs in by.items():
    for i in range(len(rs)):
        a=rs[i]
        for b in rs[i+1:]:
            ox=min(a["x"]+a["w"],b["x"]+b["w"])-max(a["x"],b["x"])
            oy=min(a["y"]+a["h"],b["y"]+b["h"])-max(a["y"],b["y"])
            if ox>2 and oy>2:
                both_inter = a["type"] in INTER and a["type"]=="1" and b["type"]=="1"
                # chi lay cap co it nhat 1 ben la CHU/SO/ANH (type 2,3,4,5) -> loi hien thi moi
                if not (a["type"]=="1" and b["type"]=="1"):
                    E1.append({"screen":s,"a":a["index"],"a_kind":a["kind"],"a_lbl":a.get("label_en",""),
                               "b":b["index"],"b_kind":b["kind"],"b_lbl":b.get("label_en",""),
                               "area":ox*oy})
# ---------- E2: gia tri so KHONG co don vi ke ben ----------
texts=[e for e in els if e["type"]=="2" and e.get("label_en")]
E2=[]
UNIT=re.compile(r'^(C|°C|%|s|kg|Pa|rpm|Rpm|min|RPM|cc|ml|g|kW|V|A|Hz)$|%|°')
for e in els:
    if e["type"] in ("5","6") and e["read"] not in (None,"None"):
        near=False
        for t in texts:
            if t["screen"]!=sc(e): continue
            # text ngay ben phai hoac duoi, sat (<70px) va cung hang
            dx=t["x"]-(e["x"]+e["w"]); dy=abs(t["y"]-e["y"])
            if -5<dx<70 and dy<40 and UNIT.search((t["label_en"] or "").strip()):
                near=True; break
        if not near:
            E2.append({"screen":sc(e),"index":e["index"],"kind":e["kind"]})
# ---------- E3: phan tu NHIEU trang thai, co trang thai nhan RONG (hien chop/mat chu) ----------
E3=[]
for e in els:
    if e["states"]>1:
        labs=[(s.get("wTextLen0") or "") for s in e["st"]]
        if any(labs) and any(not l for l in labs):
            E3.append({"screen":sc(e),"index":e["index"],"kind":e["kind"],"states":e["states"]})

# ================= THIEU THONG MINH =================
# S1: man "cut" - khong co nut Goto/Back nao (dead-end, phai tat nguon?)
goto_by={}
for e in els:
    if e.get("goto"): goto_by.setdefault(sc(e),0); goto_by[sc(e)]+=1
S1=[{"screen":s["id"],"name":s.get("name","")} for s in M["screens"]
    if goto_by.get(str(s["id"]),0)==0 and not s.get("is_sub")]
# S2: nut PHA HUY (delete/clear/reset/xoa) -> khong co man xac nhan (goto None)
S2=[]
for e in els:
    lab=((e.get("label_en") or "")+ " "+(e.get("label_vi") or "")).lower()
    if any(k in lab for k in ("delete","clear","reset","erase","xoa")):
        S2.append({"screen":sc(e),"index":e["index"],"label":e.get("label_en"),"goto":e.get("goto") or "None"})
# S3: o nhap so (type 6) KHONG co gioi han (lint_inputs_no_limits=0 => thu field Min/Max rong)
S3=[]
for e in els:
    if e["type"]=="6":
        kv=e["kv"]
        lo=kv.get("InputLow") or kv.get("Min") or kv.get("LimitLow")
        hi=kv.get("InputHigh") or kv.get("Max") or kv.get("LimitHigh")
        if (lo in (None,"","0") and hi in (None,"","0")):
            S3.append({"screen":sc(e),"index":e["index"],"read":e["read"]})

for nm,arr in [("E1 chong hien thi (chu/so/anh)",E1),("E2 so thieu don vi",E2),
               ("E3 trang thai nhan rong",E3),("S1 man dead-end (khong back/goto)",S1),
               ("S2 nut pha huy",S2),("S3 o nhap khong gioi han",S3)]:
    print(" %-36s %4d"%(nm,len(arr)))
json.dump({"E1":E1,"E2":E2,"E3":E3,"S1":S1,"S2":S2,"S3":S3},
          open(r"F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/loi_pass4.json","w",encoding="utf-8"),
          ensure_ascii=False,indent=1,default=str)
