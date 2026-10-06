# Thử nghiệm khả thi T2 (bản sao, không giao khách): chữ mượt có giữ nền trong suốt không?
#   - antialiasing=1 mọi phần tử, SmoothFont=1 mọi Text 10.6 (như T1)
#   - State của Text 10.6: FillStyle=0 (không tô nền)  -> xem còn ô màu sau chữ không
#   - Application: ElementSmoothFont=1                  -> xem số/ nút (5.1, 1.5) có mượt không
import os, re, sys
sys.path.insert(0, "F:/Project/112_Quanly/mcp-dpa")
import dpa_writer as W

SRC = "F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v27.dpa"
OUT = ("C:/Users/truon/AppData/Local/Temp/claude/f--Project-100-OTL-06ALS---CMS---Cacao/"
       "a0cf71a0-5eba-40fa-aa40-8af008817c2b/scratchpad/thu_hieu_ung/OTL30A-thu-T2.dpa")

head, ini = W.decode(SRC)
ini = ini.replace(b"\r\nantialiasing=0\r\n", b"\r\nantialiasing=1\r\n")
ini = ini.replace(b"\r\nSmoothFont=0\r\n", b"\r\nSmoothFont=1\r\n")
n_app = ini.count(b"\r\nElementSmoothFont=0\r\n")
ini = ini.replace(b"\r\nElementSmoothFont=0\r\n", b"\r\nElementSmoothFont=1\r\n")

n_fill = 0
for sid in W.screen_ids(ini):
    a, end, bnd, i, j = W.screen_range(ini, sid)
    items = W.elements_of(ini, sid)
    parts = [ini[bnd[i][0]:bnd[i][1]]]
    for el, sts in items:
        if W.getk(el, "Type") == "10" and W.getk(el, "SubType") == "6":
            new_sts = []
            for st in sts:
                if W.getk(st, "FillStyle") == "1":
                    st = W.setk(st, "FillStyle", "0")
                    n_fill += 1
                new_sts.append(st)
            sts = new_sts
        parts.append(el + b"".join(sts))
    ini = ini[:bnd[i][0]] + b"".join(parts) + ini[end:]

W.save(OUT, head, ini, src=SRC)
print("ok | ElementSmoothFont 0->1:", n_app, "| Text FillStyle 1->0:", n_fill)
print("validate ok:", W.validate(OUT)["ok"])
