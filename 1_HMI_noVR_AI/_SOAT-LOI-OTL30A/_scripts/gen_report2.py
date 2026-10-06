# -*- coding: utf-8 -*-
"""Pass 2: cac chieu loi UI/UX moi (khong trung Pass A)."""
import sys, io, json, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
from dpa_core import model, contrast, _int
import dpa_writer as dpw

PATH = r"F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v23.dpa"
M = model(PATH)
els = M["elements"]
PX, PY = M["panel"]
INTER = {"1", "2", "5", "6"}
def scr(e): return e["screen"]

# phan bo font
fonts = {}
for e in els:
    if e.get("label_en"):
        fonts[e["font_size"]] = fonts.get(e["font_size"], 0) + 1
print("Panel:", PX, PY)
print("Font size phan bo (co chu):", dict(sorted(fonts.items())))

# --- C1 Font nho ---
C1 = [e for e in els if e.get("label_en") and 0 < e["font_size"] < 12]
# --- C2 Sat/tran mep man ---
C2 = []
for e in els:
    if e["w"] <= 0 or e["h"] <= 0: continue
    if e["x"] < 3 or e["y"] < 3 or e["x"]+e["w"] > PX-3 or e["y"]+e["h"] > PY-3:
        C2.append(e)
# --- C3 lech canh hang (gan nhung khong thang) ---
C3 = []
by = {}
for e in els:
    if e["type"] in INTER and e["w"]>0: by.setdefault(scr(e), []).append(e)
for sid, rs in by.items():
    for i in range(len(rs)):
        a = rs[i]
        for b in rs[i+1:]:
            dx = abs(a["x"]-b["x"]); dy = abs(a["y"]-b["y"])
            if 1 <= dx <= 6 and a["y"] != b["y"]:   # cot le trai 1-6px
                C3.append({"screen":sid,"a":a["index"],"b":b["index"],"axis":"x","delta":dx}); break
            if 1 <= dy <= 6 and a["x"] != b["x"]:   # hang le tren 1-6px
                C3.append({"screen":sid,"a":a["index"],"b":b["index"],"axis":"y","delta":dy}); break
# --- C4 nut cung loai khac co ---
C4 = []
grp = {}
for e in els:
    if e["type"] in ("1","6") and e["w"]>0:
        grp.setdefault((scr(e), e["kind"]), []).append(e)
for (sid,kind), rs in grp.items():
    sizes = {(r["w"],r["h"]) for r in rs}
    if len(rs) >= 2 and len(sizes) >= 2:
        C4.append({"screen":sid,"kind":kind,"n":len(rs),"sizes":sorted(sizes)})
# --- C5 tuong phan AAA (4.5<=r<7) ---
C5 = []
for e in els:
    if e["type"] not in ("1","2","5","6"): continue
    for k, st in enumerate(e["st"]):
        fc = st.get("FontColor"); bg = st.get("FgFillColor") or st.get("FgColor")
        if fc is None or bg is None or not (st.get("wTextLen0") or st.get("wTextLen1")): continue
        c = contrast(fc, bg)
        if 4.5 <= c < 7.0:
            C5.append({"screen":scr(e),"index":e["index"],"kind":e["kind"],"ratio":round(c,2)})
            break
# --- C6 mau mot-lan (palette sprawl) ---
cnt = {}
for e in els:
    for st in e["st"]:
        for key in ("FontColor","FgFillColor","FgColor","BgColor"):
            if st.get(key) not in (None,""):
                h = dpw.color_hex(_int(st[key])); cnt[h]=cnt.get(h,0)+1
rare = {h:n for h,n in cnt.items() if n <= 3}
# --- C7 khoang cach qua chat (<4px, khong chong) ---
C7 = []
for sid, rs in by.items():
    for i in range(len(rs)):
        a = rs[i]
        for b in rs[i+1:]:
            # gap ngang khi cung hang
            if not (a["y"]+a["h"]<=b["y"] or b["y"]+b["h"]<=a["y"]):
                gap = max(a["x"],b["x"]) - min(a["x"]+a["w"], b["x"]+b["w"])
                if 0 < gap < 4:
                    C7.append({"screen":sid,"a":a["index"],"b":b["index"],"gap":gap}); break

cats = [
 ("C1","Chu qua nho (font < 12, kho doc o xa)",C1,"el"),
 ("C2","Phan tu sat/tran mep man (<3px)",C2,"el"),
 ("C3","Lech canh hang (le 1-6px, khong thang luoi)",C3,"pair"),
 ("C4","Nut cung loai tren 1 man nhung KHAC KICH CO",C4,"grp"),
 ("C5","Tuong phan dat min 4.5 nhung TRUOT chuan AAA 7:1",C5,"el"),
 ("C7","Hai nut sat nhau <4px (de bam nham)",C7,"pair"),
]
total = sum(len(c[2]) for c in cats) + len(rare)
print("\n=== PASS 2 counts ===")
for k,d,items,_ in cats: print(" %-3s %4d  %s" % (k,len(items),d))
print(" C6  %4d  mau dung <=3 lan (palette sprawl)" % len(rare))
print(" TONG PASS 2:", total)

json.dump({"C1":C1,"C2":C2,"C3":C3,"C4":C4,"C5":C5,"C7":C7,"C6_rare_colors":rare},
          open(r"F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/loi_pass2.json","w",encoding="utf-8"),
          ensure_ascii=False, indent=1, default=str)
