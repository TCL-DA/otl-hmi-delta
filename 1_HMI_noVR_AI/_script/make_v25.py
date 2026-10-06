"""v24 -> v25 (03/10/2026): làm nốt 4 việc chủ máy giao.

1. Tốc độ trống thực W40085 (tần số biến tần x100, 5000 = 50 Hz = 49 rpm): Gain 0.098 mọi màn.
2. Ô trống thanh dưới (x=417) màn 2/3/31 -> nút AFTERBURNER (W40012; firmware tự bật/tắt và ghi
   trạng thái về đây, tôn trọng lệnh tắt tay abUserOff) — trước chỉ có trong popup Setup.
3. Màn 10 'History': bảng dữ liệu lịch sử 9.2 (bộ đệm 1 = W40060..69) — mẫu Delta 'History function.dpa'.
   Màn 23 'Operation logging': bảng nhật ký thao tác 9.5 — mẫu project công ty CMS_06_0426.dpa.
4. Màn 19 'Roast profile comparison': dàn lại, nối dữ liệu THẬT (hồ sơ mục tiêu W40103..118 vs mẻ đang rang
   W40068..81) bằng macro chu kỳ -> thời lượng từng pha mm:ss + % khớp; nút 'So sánh' ở màn 6/12/13.

Không ghi đè v24. Chạy: python make_v25.py
"""
import json
import re
import sys

sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
import server  # noqa: E402,F401  (nạp mọi op vào dpa_writer.OPS)
import dpa_writer as W  # noqa: E402

SRC = r"F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1002-v24.dpa"
OUT = r"F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1002-v25.dpa"
HIS_TPL = (r"C:\ProgramData\Delta Industrial Automation\DIAStudio\DIAScreen 1.8\ScrEditApp\Example\1"
           r"\History function\History function.dpa", "40", 0)
OPL_TPL = (r"F:\HMI\3XILANH_NOLOADCELL\HMI_3XILANH_NOLOADCELL_23_02_2020\Thanh\10_2025\17_CMS_2026"
           r"\CMS_06_0426.dpa", "10", 1)
PIC_KEYS = ("PictureOffset", "Picture Name", "PIB Name", "PictureWidth", "PictureHeight")
DARK, WHITE, ORANGE = "#14161A", "#FFFFFF", "#D9600B"
head, ini = W.decode(SRC)
log = []


def op(name, **kw):
    global ini
    ini, res = W.OPS[name](ini, **kw)
    log.append({"op": name, "kw": {k: v for k, v in kw.items() if k != "code"}})
    return res


def el(sid, idx):
    return W.elements_of(ini, str(sid))[idx]


def find(sid, pred):
    return [n for n, (e, s) in enumerate(W.elements_of(ini, str(sid))) if pred(e, s)]


def edit_el(sid, idx, fn):
    """Sửa thẳng khối phần tử (fn(el_bytes, states) -> (el, states)) rồi dựng lại màn."""
    global ini
    items = W.elements_of(ini, str(sid))
    e, s = items[idx]
    items[idx] = fn(bytes(e), [bytes(x) for x in s])
    ini = W._rebuild_screen(ini, str(sid), items)
    log.append({"op": "edit_el", "kw": {"sid": sid, "idx": idx}})


def addstr(blk, after_key, key, text):
    """Thêm ô chuỗi UTF-16 'key' ngay sau ô chuỗi 'after_key' (nếu đã có thì đặt lại)."""
    if re.search((r"\r\n" + re.escape(key) + r"=\d+\r\n").encode(), blk):
        return W.setstr(blk, key, text)
    m = re.search((r"\r\n" + re.escape(after_key) + r"=(\d+)\r\n").encode() + rb"(?:(?!\r\n)[\s\S])*\r\n", blk)
    if not m:
        raise W.DpaWriteError("thiếu ô %s" % after_key)
    b = text.encode("utf-16le") + b"\x00\x00"
    ins = ("%s=%d\r\n" % (key, len(b))).encode() + b + b"\r\n"
    return blk[:m.end()] + ins + blk[m.end():]


def setstr2(blk, key_en, key_vi, en, vi):
    blk = W.setstr(blk, key_en, en)
    return addstr(blk, key_en, key_vi, vi)


def setstr_desc(e, text):
    for key in ("wDescTextLen0", "wDescTextLen1"):
        if ("\r\n%s=" % key).encode() in e:
            e = W.setstr(e, key, text)
    return e


def set_screen_key(sid, key, val):
    global ini
    a, end, bnd, i, j = W.screen_range(ini, str(sid))
    scr = W.setk(ini[bnd[i][0]:bnd[i][1]], key, val)
    ini = ini[:bnd[i][0]] + scr + ini[bnd[i][1]:]


def pics_of(sid, idx):
    e, sts = el(sid, idx)
    return [{k: W.getk(s, k) for k in PIC_KEYS} for s in sts]


# ------------------------------------------------------------------ 1) tốc độ trống 49 rpm @ 50 Hz
for sid in W.screen_ids(ini):
    for idx in find(sid, lambda e, s: (W.getk(e, "ReadVar") or "").endswith(("@W40085", "@W41085"))):
        assert W.getk(el(sid, idx)[0], "DotNum") == "1", (sid, idx)
        op("set_prop", sid=str(sid), index=idx, props={"GainValue": "0.098"})   # 5000 x 0.098 / 10 = 49.0

# ------------------------------------------------------------------ 2) nút Afterburner thanh dưới
ab_pics = pics_of(21, 27)                      # icon AB đen (tắt) / đỏ (bật) cùng bộ với thanh dưới
for sid, reg in ((2, "{Link2}1@W40012"), (31, "{Link2}1@W41012"), (3, "{Link2}1@W40012")):
    src = 31 if sid == 31 else 2
    mixer_pic = find(src, lambda e, s: (W.getk(e, "WriteVar") or "").endswith(("@W40004", "@W41004"))
                     and W.getk(e, "Height") == "57")[0]
    mixer_lbl = find(src, lambda e, s: (W.getk(e, "WriteVar") or "").endswith(("@W40004", "@W41004"))
                     and W.getk(e, "Height") == "27")[0]
    r = op("copy_element", sid=str(src), index=mixer_pic, to_screen=str(sid), x=422,
           props={"WriteVar": reg, "InterLockVar": "None"})
    n = r["to"]["index"]
    for k, pic in enumerate(ab_pics):
        e, sts = el(sid, n)
        x, y, w, h = (int(W.getk(e, q)) for q in ("X", "Y", "Width", "Height"))
        op("set_state", sid=str(sid), index=n, state=k,
           props=dict(pic, PictureCoordX=x + (w - int(pic["PictureWidth"])) // 2,
                      PictureCoordY=y + (h - int(pic["PictureHeight"])) // 2))
    r = op("copy_element", sid=str(src), index=mixer_lbl, to_screen=str(sid), x=417,
           props={"WriteVar": reg, "Width": 76})
    op("set_text", sid=str(sid), index=r["to"]["index"], en="Afterburner", vi="Lọc khói")
    # tên mô tả phần tử = chữ hiện trong NHẬT KÝ THAO TÁC (màn 23); mẫu chép sang mang tên 'Multistate_011'
    for k in (n, r["to"]["index"]):
        edit_el(sid, k, lambda e, sts: (setstr_desc(e, "Afterburner button"), sts))

# ------------------------------------------------------------------ 3a) màn 10: bảng lịch sử 9.2
r = op("el_import", sid="10", src=HIS_TPL[0], src_screen=HIS_TPL[1], src_index=HIS_TPL[2],
       x=16, y=64, w=852, h=520)
tbl = len(W.elements_of(ini, "10")) - 1
# (vị trí trong bộ đệm W40060.., tiêu đề EN, VI, số nguyên, số lẻ, rộng)
COLS = [(1, "BT (°C)", "Nhiệt hạt", 4, 1, 76), (2, "ET (°C)", "Nhiệt khí", 4, 1, 76),
        (3, "RoR BT", "RoR hạt", 3, 2, 76), (4, "RoR ET", "RoR khí", 3, 2, 76),
        (7, "Gas %", "Gas %", 3, 1, 70), (5, "Air %", "Gió %", 3, 1, 70), (6, "Drum %", "Trống %", 3, 1, 70),
        (8, "Min", "Phút", 2, 0, 56), (9, "Sec", "Giây", 2, 0, 56)]


def cfg_hist(e, sts):
    for k, v in {"ReadBuffer": 1, "nField": len(COLS), "ShowTime": 1, "ShowDate": 1, "ShowIndex": 0,
                 "FontSize": 14, "TimeFieldWidth": 84, "DateFieldWidth": 92, "ShowTitle": 1,
                 "TitleBkgColor": "#3A3F45", "TitleFontColor": WHITE, "ShowGrid": 1, "ShowGridRow": 1,
                 "GridColor": "#D5D8DC", "IndexColor": DARK, "RowColor": WHITE, "RowAlternateColor": "#F2F3F5",
                 "RowSelectColor": "#F7C9A6", "RowHoverColor": "#FBE3D0", "BorderColor": "#B4B4B4"}.items():
        e = W.setk(e, k, v)
    for n, (pos, en, vi, ni, nd, w) in enumerate(COLS, 1):
        for k, v in {"MemLen%d" % n: 1, "MemFmt%d" % n: 1, "MemPos%d" % n: pos, "FieldColor%d" % n: 0,
                     "FillZero%d" % n: 1 if pos in (8, 9) else 0, "IntNum%d" % n: ni, "DotNum%d" % n: nd,
                     "ColumnWidth%d" % n: w, "DataFieldAlign%d" % n: 1}.items():
            e = W.setk(e, k, v)
        e = setstr2(e, "wTitleLen%03d-000" % n, "wTitleLen%03d-001" % n, en, vi)
    e = W.setstr(e, "wTDateLen1", "Date")
    e = W.setstr(e, "wTTimeLen1", "Time")
    sts = [W.setk(W.setk(s, "FontColor", DARK), "FontSize0", 14) for s in sts]
    return e, sts


edit_el(10, tbl, cfg_hist)
# tiêu đề màn 10 (chép thanh cam + tiêu đề của màn 5)
for idx, kw in ((4, dict(x=24, y=16)), (5, dict(x=40, y=10))):
    r = op("copy_element", sid="5", index=idx, to_screen="10", **kw)
    if idx == 5:
        op("set_text", sid="10", index=r["to"]["index"], en="ROAST DATA HISTORY", vi="LỊCH SỬ DỮ LIỆU RANG")
        op("set_prop", sid="10", index=r["to"]["index"], props={"Width": 600})

# ------------------------------------------------------------------ 3b) màn 23: bảng nhật ký thao tác 9.5
op("el_import", sid="23", src=OPL_TPL[0], src_screen=OPL_TPL[1], src_index=OPL_TPL[2], x=10, y=10, w=930, h=580)
otb = len(W.elements_of(ini, "23")) - 1
# cột: 1 Time 2 Date 3 User 4 Level 5 Screen 6 Description 7 Action 8 Address 9 Pre 10 Change
# cột: 1 Time 2 Date 3 User 4 Level 5 Screen 6 Description 7 Action 8 Address 9 Pre 10 Change
# Đo runtime 03/10: HMIApp GỘP giờ vào cột Date ("09:15:44 10/03") -> cột Date phải rộng ~150
OCOLS = {1: (1, 84, 0, "Time", "Giờ"), 2: (1, 150, 1, "Date", "Ngày giờ"), 3: (0, 120, 48, "User", "Người dùng"),
         4: (0, 50, 48, "Level", "Cấp"), 5: (1, 150, 2, "Screen", "Màn"), 6: (1, 260, 3, "Description", "Mô tả"),
         7: (1, 100, 4, "Action", "Thao tác"), 8: (0, 120, 48, "Address", "Địa chỉ"),
         9: (1, 100, 5, "Pre Value", "Giá trị cũ"), 10: (1, 110, 6, "Change Value", "Giá trị mới")}


def cfg_oplog(e, sts):
    for k, v in {"TitleBkgColor": "#3A3F45", "TitleFontColor": WHITE, "GridColor": "#D5D8DC", "RowColor": WHITE,
                 "RowAlternateColor": "#F2F3F5", "RowSelectColor": "#F7C9A6", "RowHoverColor": "#FBE3D0",
                 "BorderColor": "#B4B4B4"}.items():
        e = W.setk(e, k, v)
    for n, (en_, w, order, t_en, t_vi) in OCOLS.items():
        e = W.setk(W.setk(W.setk(e, "EnableCol%d" % n, en_), "ColWidth%d" % n, w), "DisplayOrder%d" % n, order)
        e = setstr2(e, "TitleTextLen%d-000" % n, "TitleTextLen%d-001" % n, t_en, t_vi)
    sts = [W.setk(W.setk(W.setk(s, "FontColor", DARK), "FontSize0", 14), "FontSize1", 14) for s in sts]
    return e, sts


edit_el(23, otb, cfg_oplog)

# ------------------------------------------------------------------ 4) màn 19 so sánh hồ sơ — dàn lại + dữ liệu thật
X0, WT = 24, 926                       # bảng 24..950 trong màn 974
COLX = {"phase": (24, 250), "target": (274, 225), "live": (499, 225), "pct": (724, 226)}
op("set_prop", sid="19", index=2, props={"X": 0, "Y": 0, "Width": 974, "Height": 59})
op("set_state", sid="19", index=2, props={"FontAlign": 34})
op("set_text", sid="19", index=2, vi="SO SÁNH HỒ SƠ RANG")
op("set_prop", sid="19", index=1, props={"X": X0, "Y": 80, "Width": WT, "Height": 46})
for idx, key, vi in ((3, "phase", "PHA"), (11, "target", "MỤC TIÊU"), (12, "live", "THỰC TẾ"), (13, "pct", "% KHỚP")):
    x, w = COLX[key]
    op("set_prop", sid="19", index=idx, props={"X": x, "Y": 80, "Width": w, "Height": 46})
    op("set_state", sid="19", index=idx, props={"FontAlign": 34})
    op("set_text", sid="19", index=idx, vi=vi)
ROWS = [(4, 0, "SẤY"), (5, 8, "MAILLARD"), (6, 9, "PHÁT TRIỂN"), (7, 10, "TỔNG")]
for r_, (lbl, tile, vi) in enumerate(ROWS):
    y = 130 + 56 * r_
    op("set_prop", sid="19", index=lbl, props={"X": 24, "Y": y, "Width": 250, "Height": 52})
    op("set_state", sid="19", index=lbl, props={"FontAlign": 34})
    op("set_text", sid="19", index=lbl, vi=vi)
    op("set_prop", sid="19", index=tile, props={"X": 274, "Y": y, "Width": 676, "Height": 52})

# ô số: mm (canh phải) ':' ss (canh trái, 2 chữ số) theo mẫu ô giờ màn 6; % canh giữa
MM, COLON, SS = 116, 115, 117                      # 6/116 W40108 phút, 6/115 ':', 6/117 W40109 giây
assert W.getstr(el(6, COLON)[1][0], "wTextLen0").strip() == ":"
V = {"tD": 3000, "tF": 3001, "tM": 3002, "tV": 3003, "tT": 3004,
     "lD": 3005, "lF": 3006, "lM": 3007, "lV": 3008, "lT": 3009}
DISP = {"target": [3010, 3012, 3014, 3016], "live": [3020, 3022, 3024, 3026]}   # mm; ss = +1
PCT = [3030, 3031, 3032, 3033]
NUM_STATE = {"FontSize0": 22, "FontSize1": 22, "FontBold": 1, "FontColor": DARK}
for r_ in range(4):
    y = 130 + 56 * r_ + 8
    for key in ("target", "live"):
        cx = COLX[key][0] + COLX[key][1] // 2
        mm = DISP[key][r_]
        for src, x, w, addr, align in ((MM, cx - 58, 52, mm, 36), (COLON, cx - 6, 12, None, 34),
                                       (SS, cx + 6, 52, mm + 1, 33)):
            props = {"Width": w, "Height": 36, "VisibleVar": "None"}
            if addr:
                props.update({"ReadVar": "$%d" % addr, "IntNum": 2})
            r = op("copy_element", sid="6", index=src, to_screen="19", x=x, y=y, props=props)
            op("set_state", sid="19", index=r["to"]["index"], props=dict(NUM_STATE, FontAlign=align))
    cx = COLX["pct"][0] + COLX["pct"][1] // 2
    r = op("copy_element", sid="6", index=MM, to_screen="19", x=cx - 50, y=y,
           props={"Width": 100, "Height": 36, "ReadVar": "$%d" % PCT[r_], "IntNum": 3, "LeadingZero": 0,
                  "VisibleVar": "None"})
    op("set_state", sid="19", index=r["to"]["index"], props=dict(NUM_STATE, FontAlign=34))


def dur(dst, m_reg, s_reg):
    return "$%d = {Link2}1@W%d * 60 + {Link2}1@W%d" % (dst, m_reg, s_reg)


def mmss(src, dst):
    return ["$%d = $%d / 60" % (dst, src), "$%d = $%d - $%d * 60" % (dst + 1, src, dst)]


def pct(live, target, dst):
    # word 16 bit: live*100 tràn khi live >= 656 s -> nhánh chia trước
    return ["$%d = 0" % dst,
            "IF $%d > 0" % target,
            "\tIF $%d < 650" % live,
            "\t\t$%d = $%d * 100 / $%d" % (dst, live, target),
            "\tELSE",
            "\t\tIF $%d >= 100" % target,
            "\t\t\t$%d = $%d / ($%d / 100)" % (dst, live, target),
            "\t\tENDIF",
            "\tENDIF",
            "ENDIF"]


code = ["# So sanh ho so muc tieu (W40103..118) voi me dang rang (W40068..81): thoi luong pha (giay)",
        dur(V["tD"], 40108, 40109), dur(V["tF"], 40111, 40112),
        "$%d = 0" % V["tM"], "IF $%d > $%d" % (V["tF"], V["tD"]), "\t$%d = $%d - $%d" % (V["tM"], V["tF"], V["tD"]),
        "ENDIF",
        dur(V["tV"], 40114, 40115), dur(V["tT"], 40117, 40118),
        dur(V["lD"], 40074, 40075), dur(V["lF"], 40077, 40078),
        "$%d = 0" % V["lM"], "IF $%d > $%d" % (V["lF"], V["lD"]), "\t$%d = $%d - $%d" % (V["lM"], V["lF"], V["lD"]),
        "ENDIF",
        dur(V["lV"], 40080, 40081), dur(V["lT"], 40068, 40069)]
for k, (t, l_) in enumerate((("tD", "lD"), ("tM", "lM"), ("tV", "lV"), ("tT", "lT"))):
    code += mmss(V[t], DISP["target"][k]) + mmss(V[l_], DISP["live"][k]) + pct(V[l_], V[t], PCT[k])
op("macro_write", sid="19", kind="CycleMacro", code="\n".join(code))
set_screen_key(19, "CycleMacroDelayTime", 500)

# nút 'So sánh' (mở popup 19) ở khung thống kê màn 6/12/13 — mẫu nút chữ nền tối 'Auto mode' màn 1
for sid in (6, 12, 13):
    r = op("copy_element", sid="1", index=49, to_screen=str(sid), x=746, y=441,
           props={"Width": 269, "Height": 50, "CloseScreen": 0})
    n = r["to"]["index"]
    op("set_text", sid=str(sid), index=n, en="Compare roast", vi="So sánh mẻ rang")
    op("el_set_goto", sid=str(sid), index=n, target="19")

# ------------------------------------------------------------------ xoá 12 ô số cũ màn 19 (cùng đọc W40116) — CUỐI
for idx in range(25, 13, -1):
    assert (W.getk(el(19, idx)[0], "ReadVar") or "").endswith("@W40116"), idx
    op("delete_element", sid="19", index=idx)

W.save(OUT, head, ini, src=SRC)
print(json.dumps({"out": OUT, "ops": len(log)}, ensure_ascii=False))
