# -*- coding: utf-8 -*-
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
import dpa_parser as dpa
B=r"F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A"
try: scr={str(s["id"]):(s.get("name") or "") for s in dpa.app_info(r"F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v23.dpa").get("screens",[])}
except Exception: scr={}
def snm(s):
    n=scr.get(str(s),""); return "Man %s%s"%(s,(" - "+n) if n else "")
P3=json.load(open(B+"/loi_pass3.json",encoding="utf-8"))
P3b=json.load(open(B+"/loi_pass3b.json",encoding="utf-8"))
L=["\n---\n","# PHAN D — CHIEU UX/UI BO SUNG (Pass 3)\n",
   "> D3/D4/D8/D1: muc vua (ergonomic & dong deu). D2b: khuyen cao (le mep hep).\n"]
n=[0]
def dump(items,title,fmt):
    L.append("\n## %s (%d)\n"%(title,len(items)))
    for it in items:
        n[0]+=1; L.append("%d. %s"%(n[0],fmt(it)))
dump(P3["D3"],"Nut dat 136x76 nhung TRUOT chuan ergo 160x90",
     lambda e:"%s | el#%s %s | %sx%s px"%(snm(e["screen"]),e["index"],e["kind"],e["w"],e["h"]))
dump(P3["D4"],"Font KHONG dong nhat trong cung loai/man",
     lambda it:"%s | %s | cac co font: %s"%(snm(it["screen"]),it["kind"],it["fonts"]))
dump(P3["D8"],"Nut ti le qua det/cao (w/h >6 hoac <1/6)",
     lambda e:"%s | el#%s %s | %sx%s (ty le %s)"%(snm(e["screen"]),e["index"],e["kind"],e["w"],e["h"],e["ratio"]))
dump(P3["D1"],"Hang nut khoang cach KHONG deu",
     lambda it:"%s | %s x%s | gaps %s"%(snm(it["screen"]),it["kind"],it["n"],it["gaps"]))
dump(P3b,"[Khuyen cao] Le mep man hep 3-8px (nen >=8)",
     lambda e:"%s | el#%s %s | le %spx"%(snm(e["screen"]),e["index"],e["kind"],e["margin"]))
GT=1016+n[0]
L.append("\n---\n# TONG KET (cap nhat)\n")
L.append("- PHAN A (may, dia chi): **548**\n- PHAN B (soi mat): **51**\n- PHAN C (Pass 2): **417**\n- PHAN D (Pass 3): **%d**\n- **TONG: %d loi/van de**\n"%(n[0],GT))
open(B+"/bao_cao_loi.md","a",encoding="utf-8").write("\n".join(L))
print("PHAN D:",n[0],"| GRAND TOTAL:",GT)
