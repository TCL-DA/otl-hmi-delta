# -*- coding: utf-8 -*-
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
import dpa_parser as dpa
try: scr = {str(s["id"]):(s.get("name") or "") for s in dpa.app_info(r"F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v23.dpa").get("screens",[])}
except Exception: scr = {}
def snm(s):
    n = scr.get(str(s),""); return "Man %s%s"%(s, (" - "+n) if n else "")
D = json.load(open(r"F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/loi_pass2.json",encoding="utf-8"))
L=[]
L.append("\n---\n")
L.append("# PHAN C — CHIEU LOI UI/UX BO SUNG (may do, Pass 2)\n")
L.append("> Muc do: C1/C5/C7 nang vua; C2 trung binh; C3/C4/C6 nhe (chat luong/dong deu).\n")
n=0
def dump(key,title,fmt):
    global n
    items=D.get(key,[])
    L.append("\n## %s (%d)\n"%(title,len(items)))
    for it in items:
        n_=inc(); L.append("%d. %s"%(n_,fmt(it)))
def inc():
    global n; n+=1; return n
dump("C1","Chu qua nho (font < 12px)", lambda e:"%s | el#%s %s | font %s | \"%s\""%(snm(e["screen"]),e["index"],e["kind"],e["font_size"],e.get("label_en")))
dump("C2","Phan tu sat/tran mep man (<3px)", lambda e:"%s | el#%s %s | (%s,%s) %sx%s"%(snm(e["screen"]),e["index"],e["kind"],e["x"],e["y"],e["w"],e["h"]))
dump("C3","Lech canh hang (le 1-6px)", lambda it:"%s | el#%s vs el#%s | truc %s lech %spx"%(snm(it["screen"]),it["a"],it["b"],it["axis"],it["delta"]))
dump("C4","Nut cung loai KHAC kich co", lambda it:"%s | %s x%s | cac co: %s"%(snm(it["screen"]),it["kind"],it["n"],it["sizes"]))
dump("C5","Truot chuan tuong phan AAA 7:1 (4.5<=r<7)", lambda e:"%s | el#%s %s | ty le %s:1"%(snm(e["screen"]),e["index"],e["kind"],e["ratio"]))
dump("C7","Hai nut sat nhau <4px", lambda it:"%s | el#%s - el#%s | gap %spx"%(snm(it["screen"]),it["a"],it["b"],it["gap"]))
rare=D.get("C6_rare_colors",{})
L.append("\n## Mau dung <=3 lan — palette loan (%d)\n"%len(rare))
for h,c in rare.items():
    n_=inc(); L.append("%d. Mau %s chi dung %s lan"%(n_,h,c))
L.append("\n---\n# TONG KET (cap nhat)\n- PHAN A (may, co dia chi): **548**\n- PHAN B (soi mat UI/UX): **51**\n- PHAN C (chieu bo sung, may do): **%d**\n- **TONG: %d loi/van de**\n"%(n, 548+51+n))
open(r"F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/bao_cao_loi.md","a",encoding="utf-8").write("\n".join(L))
print("PHAN C items:",n,"| GRAND TOTAL:",548+51+n)
