"""BỘ GÁC BẢO TOÀN cho đợt chỉnh giao diện (kế hoạch ke-hoach-ui-261003, mục 2.2 + F03/F04/F07).

Chụp 'vân tay chức năng' của mọi phần tử / màn / cấu hình, rồi so bản nguồn với bản sửa:
được đổi hình học, font, màu, chữ, ảnh; KHÔNG được đổi địa chỉ, macro, khoá, định dạng số, giới hạn,
đích chuyển màn, cấu hình logic. Phần tử thêm mới chỉ được là trang trí (không địa chỉ ghi, không macro).

    python ui_guard.py <nguon.dpa> <ban_sua.dpa> [--cho-xoa sid:nPartsID,...]
"""
import hashlib
import os
import re
import sys

sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
import dpa_writer as W  # noqa: E402

ELEMENT_KEYS = ("Type", "SubType", "ReadVar", "WriteVar", "VisibleVar", "InterLockVar", "InterLockLevel",
                "Level", "GoToScreenID", "CloseScreen", "SetValue", "StepValue", "LimitValue", "MinValue",
                "MaxValue", "IntNum", "DotNum", "GainValue", "OffsetValue", "MemFmt", "MemLen", "ReadMemType",
                "WriteMemType", "ConFirmWindow", "ReadBuffer", "nField", "Variation", "StateNum", "ReadMemFmt")
STATE_KEYS = ("Value",)
SECTIONS = ("History", "LOG", "Recipe", "Recipe32", "EnhanceRcp", "Modbus_TCP_Server", "Modbus_COM_Server",
            "SubMacro", "LuaData")
MACRO = re.compile(rb"(?<=\r\n)(\w*Macro\w*Len)=(\d+)\r\n")


def _macros(blob):
    out = {}
    for m in MACRO.finditer(blob):
        n = int(m.group(2))
        body = blob[m.end():m.end() + n]
        out[m.group(1).decode()] = hashlib.sha1(body).hexdigest()[:12] if n else ""
    return out


def snapshot(path):
    h, ini = W.decode(path)
    snap = {"el": {}, "scr": {}, "sec": {}}
    for sid in W.screen_ids(ini):
        a, e, bnd, i, j = W.screen_range(ini, sid)
        scr = ini[bnd[i][0]:bnd[i][1]]
        snap["scr"][sid] = {"macros": _macros(scr),
                            **{k: W.getk(scr, k) for k in ("EnableCycleMacro", "IsSubScreen", "Level")}}
        for n, (el, sts) in enumerate(W.elements_of(ini, sid)):
            pid = W.getk(el, "nPartsID")
            snap["el"][(sid, pid)] = {
                "index": n, **{k: W.getk(el, k) for k in ELEMENT_KEYS}, "macros": _macros(el),
                "states": len(sts), "state_vals": [tuple(W.getk(s, k) for k in STATE_KEYS) for s in sts]}
    for sec in SECTIONS:
        if ("[%s]" % sec).encode() in ini:
            a, b = W._sec(ini, sec)
            snap["sec"][sec] = hashlib.sha1(ini[a:b]).hexdigest()[:12]
    a, b = W._sec(ini, "Application")
    snap["sec"]["Application.macros"] = _macros(ini[a:b])
    return snap


def compare(src, dst, allow_deleted=()):
    A, B = snapshot(src), snapshot(dst)
    bad = []
    for k, va in A["el"].items():
        vb = B["el"].get(k)
        if vb is None:
            if "%s:%s" % k not in allow_deleted:
                bad.append(("MAT phan tu", k, va["Type"], va["WriteVar"] or va["ReadVar"]))
            continue
        for f in va:
            if f == "index":
                continue
            if va[f] != vb[f]:
                bad.append(("DOI khoa bao ve", k, f, va[f], vb[f]))
    for k, vb in B["el"].items():
        if k not in A["el"]:
            if vb["WriteVar"] not in (None, "", "None") or any(vb["macros"].values()) or vb["GoToScreenID"] not in (None, "", "0"):
                bad.append(("THEM phan tu co chuc nang", k, vb["Type"], vb["WriteVar"], vb["GoToScreenID"]))
    for sid, va in A["scr"].items():
        if B["scr"].get(sid) != va:
            bad.append(("DOI man", sid, va, B["scr"].get(sid)))
    for sec, va in A["sec"].items():
        if B["sec"].get(sec) != va:
            bad.append(("DOI cau hinh", sec))
    raw = re.findall(rb"\r\n(\w*Color\d*)=#", W.decode(dst)[1])     # màu chưa đổi sang COLORREF
    if raw:
        bad.append(("MAU GHI THO '#RRGGBB'", len(raw), sorted(set(x.decode() for x in raw))[:6]))
    _h, ini_b = W.decode(dst)                                   # khoá ảnh nối CUỐI khối State (sau PictureAlign)
    late = 0                                                    # -> DIAScreen báo thiếu kho ảnh + sập khi đóng
    for sid in W.screen_ids(ini_b):
        for _e, sts in W.elements_of(ini_b, str(sid)):
            for st in sts:
                i, j = st.find(b"\r\nPIB Name="), st.find(b"\r\nPictureAlign=")
                late += 1 if (i >= 0 and j >= 0 and i > j) else 0
    if late:
        bad.append(("KHOA ANH SAI VI TRI (sau PictureAlign)", late))
    added = sorted(k for k in B["el"] if k not in A["el"])
    return {"vi_pham": bad, "them_trang_tri": len(added), "so_phan_tu": (len(A["el"]), len(B["el"]))}


if __name__ == "__main__":
    allow = ()
    if "--cho-xoa" in sys.argv:
        allow = tuple(sys.argv[sys.argv.index("--cho-xoa") + 1].split(","))
    elif os.path.exists(sys.argv[2] + ".cho-xoa.txt"):        # ui_g2.py ghi kèm danh sách phần tử rác đã xoá
        allow = tuple(x for x in open(sys.argv[2] + ".cho-xoa.txt").read().split(",") if x)
        print("cho xoa (tu file):", allow)
    r = compare(sys.argv[1], sys.argv[2], allow)
    print("phan tu nguon/sua:", r["so_phan_tu"], "| them trang tri:", r["them_trang_tri"],
          "| VI PHAM:", len(r["vi_pham"]))
    for v in r["vi_pham"][:40]:
        print("  ", v)
    sys.exit(1 if r["vi_pham"] else 0)
