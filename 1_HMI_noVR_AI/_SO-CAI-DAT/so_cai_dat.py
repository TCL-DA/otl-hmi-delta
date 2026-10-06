# -*- coding: utf-8 -*-
"""Soi 100% cai dat cua 1 file .dpa -> bo file CSV + so tay Markdown de sau de sua."""
import sys, os, re, csv, io, collections
sys.path.insert(0, r"F:\Project\112_Quanly\mcp-dpa")
import dpa_writer as dpw

SRC = sys.argv[1] if len(sys.argv) > 1 else r"F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1001-v19.dpa"
OUT = os.path.join(os.path.dirname(SRC), "_SO-CAI-DAT")
os.makedirs(OUT, exist_ok=True)
head, ini = dpw.decode(SRC)
NEXT = re.compile(rb"(?<=\r\n)\[[A-Za-z]")

def sec_block(ten):
    m = re.search((r"\r\n\[" + re.escape(ten) + r"\]\r\n").encode(), ini)
    if not m:
        return b""
    n = NEXT.search(ini, m.end())
    return ini[m.end(): n.start() if n else len(ini)]

def kv(blk):
    return [(k.decode("latin1"), v.decode("latin1"))
            for k, v in re.findall(rb"\r?\n?([A-Za-z0-9_]+)=([^\r\n]*)", b"\r\n" + blk)]

def ghi_csv(ten, cot, hang):
    p = os.path.join(OUT, ten)
    with io.open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(cot); w.writerows(hang)
    return len(hang)

# ---------- 1. Cai dat phan mem / project ----------
ds = [t for _, _, t in dpw.sections(ini)]
dem = collections.Counter(ds)
QUAN_TRONG = ["Application", "Comm", "Communication", "Ethernet", "Modbus_TCP_Server",
              "Security", "Password", "Language", "Screensaver", "History", "Recipe",
              "AlarmSetting", "Alarm", "Picture", "Environment", "Printer", "Network"]
rows = []
for ten in [t for t in QUAN_TRONG if t in dem]:
    for k, v in kv(sec_block(ten)):
        if k.lower() in ("size",) and len(v) > 40:
            v = "<blob %s byte>" % v
        rows.append([ten, k, v[:300]])
n1 = ghi_csv("01-cai-dat-phan-mem.csv", ["section", "khoa", "gia_tri"], rows)

# ---------- 2. Man hinh ----------
sids = dpw.screen_ids(ini)
man, tong_el = [], 0
el_rows, khoa_rows, nut_tho, chu_tran = [], [], [], []
GAP = 24             # khoang ho toi da van coi la cung mot vung bam
MIN_PX = 45          # ~10 mm tren DOP-110 1024x600 (~0,22 mm/px) - ngon tay nguoi lon
NUT = ("1", "12")    # Type 1 = nut, 12 = nut he thong
for sid in [str(x) for x in sids]:
    _a, _end, bnd, i, _j = dpw.screen_range(ini, sid)
    scr = ini[bnd[i][0]:bnd[i][1]]          # rieng khoi [Screen], khong gom Element
    ten = dpw.getstr(scr, "wTextLen") or ""
    els = list(dpw.elements_of(ini, sid))
    tong_el += len(els)
    man.append([sid, ten, dpw.getk(scr, "Width"), dpw.getk(scr, "Height"),
                dpw.getk(scr, "IsSubScreen", "0"), dpw.color_hex(dpw.getk(scr, "BgColor", "0") or 0),
                dpw.getk(scr, "OpenMacro", "0"), dpw.getk(scr, "CloseMacro", "0"),
                dpw.getk(scr, "CycleMacro", "0"), len(els)])
    for n, (el, sts) in enumerate(els):
        st = sts[0] if sts else b""
        t, sub = dpw.getk(el, "Type"), dpw.getk(el, "SubType")
        x, y, w, h = (dpw.getk(el, k, "0") for k in ("X", "Y", "Width", "Height"))
        il = dpw.getk(el, "InterLockVar", "None") or "None"
        en = dpw.getstr(st, "wTextLen0"); vi = dpw.getstr(st, "wTextLen1")
        el_rows.append([sid, n, "%s.%s" % (t, sub), x, y, w, h,
                        dpw.getk(el, "ReadVar", "None"), dpw.getk(el, "WriteVar", "None"),
                        il, dpw.getk(el, "InterLockLevel", ""), dpw.getk(el, "VisibleVar", "None"),
                        dpw.getk(el, "Level", "0"), dpw.getk(el, "Style", ""),
                        dpw.getk(st, "FontSize0", ""), dpw.getk(st, "FontAlign", ""),
                        en.replace("\r\n", " / "), vi.replace("\r\n", " / ")])
        if il != "None":
            khoa_rows.append([sid, n, "%s.%s" % (t, sub), il,
                              dpw.getk(el, "InterLockLevel", ""),
                              dpw.getk(el, "InterLockViewMode", ""), en or vi])
        if t in NUT:
            try:
                iw, ih = int(w), int(h)
            except ValueError:
                continue
            # dich cua nut: dia chi ghi, hoac man dich neu la Goto
            dich = dpw.getk(el, "WriteVar", "None") or "None"
            if dich == "None":
                dich = "goto:" + (dpw.getk(el, "GoToScreenID", "") or
                                  dpw.getk(el, "GoToScreenName", ""))
            nut_tho.append([sid, n, "%s.%s" % (t, sub), int(x), int(y), iw, ih,
                            dich, en or vi])
n2 = ghi_csv("02-man-hinh.csv",
             ["man", "ten", "rong", "cao", "la_popup", "mau_nen", "macro_mo",
              "macro_dong", "macro_chu_ky", "so_doi_tuong"], man)
n3 = ghi_csv("03-doi-tuong.csv",
             ["man", "index", "type", "x", "y", "rong", "cao", "doc", "ghi",
              "khoa_lien_dong", "khoa_muc", "an_hien", "cap_bao_mat", "style",
              "co_chu", "can_le", "chu_EN", "chu_VI"], el_rows)
n4 = ghi_csv("05-khoa-lien-dong.csv",
             ["man", "index", "type", "bit_khoa", "muc", "kieu_hien", "nhan"], khoa_rows)
# --- GOP nut dinh nhau cung dich thanh MOT vung bam ---
# Mot "nut" tren man thuong la NHIEU phan tu chong nhau cung dia chi (o thiet bi
# man 1 = dai chu 106x24 + vung icon 106x106). Do tung phan tu roi la thoi phong.
def gop(ds):
    """Nut cung man + cung DICH, khung cach nhau <= 24 px = MOT vung bam.

    24 px vi man 1 co "PROFILE" (100x22) va nut thu muc (110x62) cach 17 px
    nhung CUNG goto man 6 - nguoi dung bam cai nao cung ra ket qua do.
    """
    con = list(ds)
    doi = True
    while doi:
        doi = False
        for i in range(len(con)):
            for j in range(i + 1, len(con)):
                a, b = con[i], con[j]
                if a[0] != b[0] or a[7] != b[7] or a[7] in ("None", "goto:"):
                    continue
                ax, ay, aw, ah = a[3], a[4], a[5], a[6]
                bx, by, bw, bh = b[3], b[4], b[5], b[6]
                if (ax - GAP < bx + bw and bx - GAP < ax + aw and
                        ay - GAP < by + bh and by - GAP < ay + ah):
                    x1, y1 = min(ax, bx), min(ay, by)
                    x2, y2 = max(ax + aw, bx + bw), max(ay + ah, by + bh)
                    con[i] = [a[0], "%s+%s" % (a[1], b[1]), a[2], x1, y1,
                              x2 - x1, y2 - y1, a[7], a[8] or b[8]]
                    con.pop(j); doi = True
                    break
            if doi:
                break
    return con

vung = gop(nut_tho)
nut_nho = [[r[0], r[1], r[2], r[5], r[6], round(min(r[5], r[6]) * 0.22, 1), r[8]]
           for r in vung if r[5] < MIN_PX or r[6] < MIN_PX]
print("Nut (phan tu roi):", len(nut_tho), "-> sau khi gop vung bam:", len(vung))
n5 = ghi_csv("06-nut-nho-hon-ngon-tay.csv",
             ["man", "index", "type", "rong_px", "cao_px", "canh_nho_nhat_mm", "nhan"], nut_nho)

print("Man hinh        :", n2)
print("Doi tuong       :", n3)
print("Co khoa lien dong:", n4)
print("Nut < %d px     : %d" % (MIN_PX, n5))
print("Khoa cai dat    :", n1)
print("Thu muc         :", OUT)
