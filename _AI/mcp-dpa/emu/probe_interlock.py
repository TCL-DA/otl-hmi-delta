"""Đo CHIỀU KHOÁ liên động trên bộ mô phỏng thật: bit = 0 hay bit = 1 thì hiện biển cấm?

Chạy bản biên dịch của 1 file .dpa trong HMIApp, đặt từng trạng thái bit B,
chụp màn, đếm điểm đỏ (biển cấm Delta là vòng tròn gạch chéo màu đỏ) trong khung
mỗi phần tử có InterLockVar.

    python probe_interlock.py <file.dpa> <thư mục build> [thư mục ảnh]
"""
from __future__ import annotations

import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
import dpa_writer as W  # noqa: E402
from otl_emu import Emu, LinkClient  # noqa: E402


def locked_elements(dpa, screens):
    head, ini = W.decode(dpa)
    out = []
    for sid in screens:
        a, end, bnd, i, j = W.screen_range(ini, sid)
        scr = ini[bnd[i][0]:bnd[i][1]]
        ox = int(W.getk(scr, "SubScreenX", "0") or 0) if W.getk(scr, "IsSubScreen") == "1" else 0
        oy = int(W.getk(scr, "SubScreenY", "0") or 0) if W.getk(scr, "IsSubScreen") == "1" else 0
        for n, (el, sts) in enumerate(W.elements_of(ini, sid)):
            iv = W.getk(el, "InterLockVar", "")
            m = re.search(r"@B(\d+)$", iv or "")
            if not m:
                continue
            x, y, w, h = (int(W.getk(el, k, "0") or 0) for k in ("X", "Y", "Width", "Height"))
            lab = W.getstr(sts[0], "wTextLen0") if sts else ""
            out.append(dict(screen=sid, idx=n, bit=int(m.group(1)), box=(ox + x, oy + y, w, h),
                            label=lab.strip()[:18]))
    return out


def red_ratio(img, box):
    x, y, w, h = box
    crop = img.crop((max(0, x), max(0, y), x + w, y + h)).convert("RGB")
    px = list(crop.getdata())
    if not px:
        return 0.0
    red = sum(1 for r, g, b in px if r > 170 and g < 90 and b < 90)
    return red / len(px)


def probe(dpa, build, shots=None, verbose=True):
    """Đo chiều khoá trên màn 2 và 1. Trả {anh, ket_qua:[{man,index,bit,nhan,do_bit0,do_bit1,ket_luan}]}."""
    shots = shots or os.path.join(os.path.dirname(build), "_probe")
    os.makedirs(shots, exist_ok=True)
    els2 = locked_elements(dpa, [2])
    els1 = locked_elements(dpa, [1])
    bits = sorted({e["bit"] for e in els2 + els1})
    states = {"tat_ca_0": {b: 0 for b in bits}, "tat_ca_1": {b: 1 for b in bits}}
    for b in bits:
        states["chi_B%d=1" % b] = {x: (1 if x == b else 0) for x in bits}
    os.environ.setdefault("OTL_EMU_START_DELAY_MS", "0")
    emu = Emu()
    emu.prepare(build, model="DOP-110WS")
    emu.start()
    time.sleep(4)
    lc = LinkClient().open()
    res = {}
    try:
        for phase, els, opener in (("man2", els2, None), ("man1", els1, (47, 556))):
            if opener:
                emu.tap(*opener)
                time.sleep(2)
            for name, st in states.items():
                for b, v in st.items():
                    lc.write_bits(b, [v])
                time.sleep(1.6)
                img = emu.shot(os.path.join(shots, "%s_%s.png" % (phase, name)))
                for e in els:
                    res.setdefault((phase, e["idx"]), {})[name] = red_ratio(img, e["box"])
    finally:
        lc.close()
        emu.stop()
    rows = []
    for phase, els in (("man2", els2), ("man1", els1)):
        for e in els:
            r = res[(phase, e["idx"])]
            r0 = r["tat_ca_0"]
            r1 = r["chi_B%d=1" % e["bit"]]
            if r0 > 0.03 and r1 < 0.01:
                verdict = "KHOÁ khi bit=0"
            elif r1 > 0.03 and r0 < 0.01:
                verdict = "KHOÁ khi bit=1"
            elif r0 > 0.03 and r1 > 0.03:
                verdict = "luôn đỏ (?)"
            else:
                verdict = "không thấy biển cấm"
            rows.append({"man": e["screen"], "index": e["idx"], "bit": "B%d" % e["bit"], "nhan": e["label"],
                         "do_bit0": round(r0, 3), "do_bit1": round(r1, 3), "ket_luan": verdict})
            if verbose:
                print("%-5s %-4d B%-4d %-18s %7.1f%% %7.1f%%  -> %s" % (
                    phase, e["idx"], e["bit"], e["label"], 100 * r0, 100 * r1, verdict))
    return {"anh": shots, "ket_qua": rows}


def main():
    probe(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)


if __name__ == "__main__":
    main()
