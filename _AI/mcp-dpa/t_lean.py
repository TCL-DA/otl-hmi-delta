"""Nhóm DỌN GỌN: tìm phần tử 'chết' có ĐỐI CHIẾU FIRMWARE (03/10/2026, dùng để ra OTL-30A v26).

Chết = không bao giờ có tác dụng:
- trung_bi_che : 2 phần tử cùng loại/khung/địa chỉ/chữ chồng nhau -> bản NẰM DƯỚI không nhận chạm, vẽ lại thừa
                 (xoá bản dưới, giữ bản trên => hình + hành vi không đổi; có cờ 'macro_khac' khi 2 bản khác macro)
- hien_thi_khong_ai_ghi : ô hiển thị đọc địa chỉ mà firmware, macro, phần tử khác, HMI đều không ghi
- ghi_khong_ai_doc      : ô nhập/nút ghi địa chỉ mà firmware, macro, phần tử khác, cấu hình đều không đọc
                          (bỏ qua nút có macro hoặc chuyển màn)
- ngoai_man             : khung nằm hẳn ngoài màn hoặc kích thước 0
Firmware: #define *_W N trong include/*.h + các lệnh writeSingleRegister/Coil(X-1 | X+2000) + vùng đọc khối
(rwHMI_1 W40001..41, rwHMI_2 W40060..86, $M1..61, coil B1..20) — đúng firmware OTL hiện tại.
"""
import glob
import os
import re
import tempfile
from collections import defaultdict

import dpa_core
import dpa_writer as W
from dpa_core import tool, group, S

group("don-gon")
FW_DEFAULT = r"F:\Project\100_OTL_06ALS - CMS - Cacao\include"
ADDR = r"(\{Link\d\}\d@[A-Z]+\d+(?:\.\d+)?|\$M?\d+(?:\.\d+)?)"


def _norm(a):
    if not a or a == "None":
        return None
    return re.sub(r"\.\d+$", "", a.split("@")[-1].upper())


def _firmware(inc):
    defs, src = {}, ""
    for f in glob.glob(os.path.join(inc, "*.h")):
        if "Define v3" in f:
            continue
        t = open(f, encoding="utf-8", errors="ignore").read()
        src += t
        for m in re.finditer(r"#define\s+(\w+_W)\s+(\d+)", t):
            defs[m.group(1)] = int(m.group(2))
    rd = {"W4%04d" % n for n in range(1, 42)} | {"W4%04d" % n for n in range(60, 87)}
    rd |= {"$M%d" % n for n in range(1, 62)} | {"B%d" % n for n in range(1, 21)} | {"W40810"}
    wr = {"W4%04d" % n for n in range(60, 87)} | {"W4%04d" % n for n in range(601, 831)}
    for pat, fmt in ((r"writeSingleRegister\(\s*(\w+)\s*-\s*1", "W4%04d"), (r"writeSingleRegister\(\s*(\w+)\s*\+\s*2000", "$M%d"),
                     (r"writeSingleCoil\(\s*(\w+)\s*-\s*1", "B%d")):
        for m in re.finditer(pat, src):
            if m.group(1) in defs:
                wr.add(fmt % defs[m.group(1)])
    return rd, wr


def _macros(path):
    tmp = os.path.join(tempfile.gettempdir(), "dpa_lean_macro.txt")
    dpa_core.call("dpa_macro_export_text", {"path": path, "out_txt": tmp})
    w, r = set(), set()
    for line in open(tmp, encoding="utf-8", errors="ignore").read().splitlines():
        t = line.strip()
        m = re.match(ADDR + r"\s*=(.*)", t, re.I)
        if m:
            w.add(_norm(m.group(1)))
            r |= {_norm(a) for a in re.findall(ADDR, m.group(2), re.I)}
            continue
        m = re.search(r"FILL\s*\(\s*" + ADDR + r"\s*,\s*-?\d+\s*,\s*(\d+)", t, re.I)
        if m:
            k = re.match(r"([A-Z$]+)(\d+)", _norm(m.group(1)))
            w |= {"%s%d" % (k.group(1), int(k.group(2)) + i) for i in range(int(m.group(2)))}
            continue
        m = re.search(r"BIT(?:ON|OFF)\s*\(?\s*" + ADDR, t, re.I)
        if m:
            w.add(_norm(m.group(1)))
            continue
        r |= {_norm(a) for a in re.findall(ADDR, t, re.I)}
    return w, r


@tool("dpa_lint_dead_objects", "TÌM PHẦN TỬ CHẾT có ĐỐI CHIẾU FIRMWARE: phần tử trùng bị che (bản dưới không bao giờ "
      "nhận chạm), ô hiển thị không ai ghi, ô nhập không ai đọc (firmware + macro + phần tử + cấu hình), khung ngoài màn. "
      "Bỏ qua các màn không có đường vào (dpa_lint_unused_screens — xoá cả màn). Gợi ý xoá: bản DƯỚI của cặp trùng.",
      {"path": S, "fw_include": {"type": "string", "description": "thư mục include/ firmware (mặc định repo OTL)"}},
      ["path"])
def dpa_lint_dead_objects(path, fw_include=None):
    h, ini = W.decode(path)
    dead_scr = {int(s) for s in dpa_core.call("dpa_lint_unused_screens", {"path": path})["screens"]}
    fw_r, fw_w = _firmware(fw_include or FW_DEFAULT)
    mac_w, mac_r = _macros(path)
    cfg_r = set()
    first = ini.find(b"\r\n[Screen]")
    for blob in (ini[:first], ini[ini.rfind(b"[ScreenEnd]"):]):
        cfg_r |= {_norm(m.group(1).decode()) for m in
                  re.finditer(rb"(?<=\r\n)\w+=(\{Link\d\}\d@[A-Z]+\d+(?:\.\d+)?|\$M?\d+)(?=\r\n)", blob)}
    els, size = [], {}
    for sid in W.screen_ids(ini):
        a2, e2, bnd, i, j = W.screen_range(ini, sid)
        scr = ini[bnd[i][0]:bnd[i][1]]
        size[int(sid)] = ((int(W.getk(scr, "Width") or 1024), int(W.getk(scr, "Height") or 600))
                          if W.getk(scr, "IsSubScreen") == "1" else (1024, 600))
        if int(sid) in dead_scr:
            continue
        for n, (el, sts) in enumerate(W.elements_of(ini, sid)):
            g = lambda k: W.getk(el, k)  # noqa: E731
            # lookbehind: 2 khoá macro liền nhau dùng chung 1 '\r\n' (BeforeExec=0 rồi AfterExec=235)
            mac = [m.group(1).decode() for m in re.finditer(rb"(?<=\r\n)(\w*Macro\w*Len)=(\d+)\r\n", el)
                   if int(m.group(2)) > 0]
            els.append({"s": int(sid), "n": n, "t": "%s.%s" % (g("Type"), g("SubType")),
                        "box": tuple(int(g(k) or 0) for k in ("X", "Y", "Width", "Height")),
                        "rv": _norm(g("ReadVar")), "wv": _norm(g("WriteVar")), "vis": _norm(g("VisibleVar")),
                        "il": _norm(g("InterLockVar")), "goto": g("GoToScreenID") not in (None, "", "0"),
                        "mac": mac, "macro_bytes": len(el), "txt": W.getstr(sts[0], "wTextLen0") if sts else ""})
    el_w, el_r = defaultdict(set), defaultdict(set)
    for e in els:
        if e["wv"]:
            el_w[e["wv"]].add((e["s"], e["n"]))
        for a in (e["rv"] or e["wv"], e["vis"], e["il"]):
            if a:
                el_r[a].add((e["s"], e["n"]))
    writers, readers = fw_w | mac_w | {"W40021"}, fw_r | mac_r | cfg_r
    out = defaultdict(list)
    seen = {}
    for e in els:
        me, t0 = (e["s"], e["n"]), e["t"].split(".")[0]
        key = (e["s"], e["t"], e["box"], e["rv"], e["wv"], e["vis"], e["il"], e["txt"])
        if key in seen:
            lo = seen[key]
            out["trung_bi_che"].append({"man": e["s"], "xoa_ban_duoi": lo["n"], "giu_ban_tren": e["n"], "loai": e["t"],
                                        "khung": e["box"], "macro_khac": lo["macro_bytes"] != e["macro_bytes"]})
        seen[key] = e
        rd = e["rv"] or (e["wv"] if t0 in ("2", "3", "5", "7", "8") else None)
        if rd and t0 in ("2", "3", "5", "7", "8") and not rd.startswith("$M") \
                and rd not in writers and not (el_w.get(rd, set()) - {me}):
            out["hien_thi_khong_ai_ghi"].append({"man": e["s"], "index": e["n"], "loai": e["t"], "dia_chi": rd})
        if e["wv"] and t0 in ("1", "6") and not e["mac"] and not e["goto"] and not e["wv"].startswith("$M") \
                and e["wv"] not in readers and not (el_r.get(e["wv"], set()) - {me}):
            out["ghi_khong_ai_doc"].append({"man": e["s"], "index": e["n"], "loai": e["t"], "dia_chi": e["wv"],
                                            "chu": e["txt"][:30]})
        x, y, w, hh = e["box"]
        sw, sh = size[e["s"]]
        if w <= 0 or hh <= 0 or x >= sw or y >= sh or x + w <= 0 or y + hh <= 0:
            out["ngoai_man"].append({"man": e["s"], "index": e["n"], "loai": e["t"], "khung": e["box"]})
    return {"man_khong_duong_vao": sorted(dead_scr), "so_phan_tu_xet": len(els),
            "tom_tat": {k: len(v) for k, v in out.items()}, **out}
