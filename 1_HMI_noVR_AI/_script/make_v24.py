"""v23 -> v24: sửa lỗi HMI thật (đo bằng dpa_exact + runtime). KHÔNG ghi đè v23."""
import json
import sys

sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
import server  # noqa: E402,F401  (nạp mọi op vào dpa_writer.OPS)
import dpa_writer as W  # noqa: E402

SRC = r"F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1002-v23.dpa"
OUT = r"F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1002-v24.dpa"
PIC_KEYS = ("PictureOffset", "Picture Name", "PIB Name", "PictureWidth", "PictureHeight")
head, ini = W.decode(SRC)
log = []


def op(name, **kw):
    global ini
    ini, res = W.OPS[name](ini, **kw)
    log.append({"op": name, "kw": {k: v for k, v in kw.items() if k != "code"}, "res": res})
    return res


def el(sid, idx):
    return W.elements_of(ini, str(sid))[idx]


def pic_from(sid, idx):
    e, sts = el(sid, idx)
    return {k: W.getk(sts[0], k) for k in PIC_KEYS}


def set_pic(sid, idx, pic, states=(0,), left=False, stretch=None):
    """Gắn ảnh lấy từ phần tử mẫu + toạ độ ảnh (DIAScreen tự tính lại lúc biên dịch theo PictureAlign).
    left=True: ảnh sát trái (PictureAlign 33) để chữ canh phải không đè lên icon."""
    e, sts = el(sid, idx)
    x, y, w, h = (int(W.getk(e, k)) for k in ("X", "Y", "Width", "Height"))
    pw, ph = int(pic["PictureWidth"]), int(pic["PictureHeight"])
    props = dict(pic, PictureCoordX=x + 4 if left else x + (w - pw) // 2, PictureCoordY=y + (h - ph) // 2)
    if left:
        props["PictureAlign"] = 33
    if stretch is not None:
        props["PictureStretch"] = 1 if stretch else 0
    for s in states:
        op("set_state", sid=str(sid), index=idx, props=props, state=s)


# 1) Popup Warm-up 14: ô 'Target' $M52 dùng Gain 10 + DotNum 1 -> "210.0" lệch kiểu với ô Set temp "210"
#    -> Gain 1 + DotNum 0 (KHÔNG chỉ đổi DotNum: Gain 10 còn đó sẽ hiện 2100 -> cắt "100", đo 03/10).
#    Cam #FF8000 trên nền xám (2.15) -> cam đậm #B35900 (4.0) cho cả số và '°C'.
#    Nút START (14/2, Style 3 trên ảnh trắng): chữ trắng tàng hình -> chữ đen.
op("set_prop", sid="14", index=10, props={"DotNum": 0, "GainValue": "1.0"})
op("set_state", sid="14", index=10, props={"FontColor": "#B35900"})
op("set_state", sid="14", index=12, props={"FontColor": "#B35900"})
op("set_state", sid="14", index=2, state=0, props={"FontColor": "#14161A"})
# Màn đăng nhập 15: chữ đen trên nút xanh #3E5F95 (2.83) -> chữ trắng (7.4)
op("set_state", sid="15", index=4, props={"FontColor": "#FFFFFF"})

# 2) Nút chữ trắng Style=3 (mặt nút không được vẽ -> chữ trắng trên tấm trắng, tàng hình):
#    Style 0 + đủ 3 màu tô. Cam thương hiệu #F2761A + chữ trắng chỉ 2.84 -> cam đậm #D9600B (3.7)
for sid, idx in ((4, 56), (21, 4), (21, 6), (21, 21), (21, 38), (22, 4), (22, 6), (22, 21), (22, 38)):
    e, sts = el(sid, idx)
    assert W.getk(e, "Style") == "3", (sid, idx)
    op("set_prop", sid=str(sid), index=idx, props={"Style": 0})
    for s, st in enumerate(sts):
        fg = "#D9600B"
        op("set_state", sid=str(sid), index=idx, state=s,
           props={"FgColor": fg, "FgFillColor": fg, "FgFillStopColor0": fg, "FgFillStopColor1": fg,
                  "FgFillType": 1})

# 3) Popup 8 / 11 chỉ có nút Xoá -> thêm nút Huỷ (mẫu nút đóng của project: 1.5 ghi $777 + CLOSESUBSCREEN)
cancel_pic = pic_from(16, 3)          # dấu X đỏ của popup 16 (nút "No")
for sid in (8, 11):
    op("set_prop", sid=str(sid), index=1, props={"Width": 147})
    set_pic(sid, 1, pic_from(sid, 1))  # canh lại ảnh thùng rác theo bề rộng mới
    r = op("copy_element", sid=str(sid), index=1, x=164, y=98, props={"WriteVar": "$777"})
    n = r["to"]["index"]
    op("set_text", sid=str(sid), index=n, en="Cancel", vi="Huỷ")
    op("macro_write", sid=str(sid), index=n, kind="AfterExecMacro", code="$777 = 0\nCLOSESUBSCREEN(%d)" % sid)
    set_pic(sid, n, cancel_pic)
    for i in (1, n):   # icon sát trái -> chữ canh phải, không đè icon (nút hẹp 147)
        op("set_state", sid=str(sid), index=i, props={"FontAlign": 36})

# 4) Màn 5/24/25: Back / Next / Exit cùng một ảnh "⇆" -> chevron trái / chevron phải / mũi tên quay về
left, right, home = pic_from(12, 220), pic_from(12, 78), pic_from(6, 214)
for sid, (b, nx, ex) in ((5, (21, 22, 23)), (24, (30, 31, 32)), (25, (28, 29, 30))):
    for idx, pic, want in ((b, left, "Back"), (nx, right, "Next"), (ex, home, "Exit")):
        assert W.getstr(el(sid, idx)[1][0], "wTextLen0") == want, (sid, idx, want)
        set_pic(sid, idx, pic, left=True, stretch=False)
        op("set_state", sid=str(sid), index=idx, props={"FontAlign": 36})
# Màn 9: 'Scale' (⇆) và 'Lock' (ổ khoá) cũng có chữ nằm giữa icon -> icon trái, chữ phải
for idx in (30, 31):
    e, sts = el(9, idx)
    op("set_state", sid="9", index=idx, state=0, props={"PictureAlign": 33, "FontAlign": 36,
                                                        "PictureCoordX": int(W.getk(e, "X")) + 4})

# 5) Màn 19: chữ xám #6E7378 trên ô màu (DRYING 2.0 / MAILLARD / DEVELOPMENT) -> màu tương phản cao
for idx, col in ((4, "#14161A"), (5, "#14161A"), (6, "#F5DEB3")):
    op("set_state", sid="19", index=idx, props={"FontColor": col})

# 5b) Nút có icon trái + chữ giữa: bản VI dài hơn đè lên icon ('Xoá toàn bộ', 'Không') -> chữ canh phải
for sid, idxs in ((6, (212, 213)), (12, (227, 228)), (13, (124, 125)), (16, (2, 3)), (17, (2,)), (18, (2,))):
    for idx in idxs:
        assert W.getk(el(sid, idx)[1][0], "PictureAlign") == "33", (sid, idx)
        op("set_state", sid=str(sid), index=idx, props={"FontAlign": 36})
# 14/5 '%' (khung 13 px) tràn phải 4 px bản VI -> rộng 18 (giữ canh đáy 65 cho thẳng hàng số)
op("set_prop", sid="14", index=5, props={"Width": 18})
# Số tiến trình 'NNN %': khung số 486..537 CANH GIỮA chồng khung '%' 519..538 -> đo runtime W40121=100
# ra "100%" chữ 0 đè '%'. Sửa: khung số kết thúc đúng chỗ '%' bắt đầu + canh phải (số dài ra bên trái)
for sid, idx, pidx in ((6, 209, 210), (12, 224, 225), (13, 210, 211), (20, 3, 4)):
    px = int(W.getk(el(sid, pidx)[0], "X"))
    w = int(W.getk(el(sid, idx)[0], "Width"))
    op("set_prop", sid=str(sid), index=idx, props={"X": px - w})
    op("set_state", sid=str(sid), index=idx, props={"FontAlign": 36})
# 4/51 ô gas (khung cao 19): cỡ chữ VI 20 (EN 12) -> tràn đè '%' khi chạy tiếng Việt -> 12
op("set_state", sid="4", index=51, props={"FontSize1": 12})

# 5c) Bản dịch VI sai nghĩa (chỉ lộ khi panel chạy tiếng Việt) — sửa CẢ LOẠI trên mọi màn
VI_FIX = {"%": "%", "Set burner -": "Cài đầu đốt -", "Time out": "Thời hạn", "% MATCH": "% KHỚP",
          "Setup (kg)": "Cài đặt (kg)", "Prof No.": "Hồ sơ số"}
for sid in W.screen_ids(ini):
    for idx, (e, sts) in enumerate(W.elements_of(ini, sid)):
        if not sts:
            continue
        en, vi = W.getstr(sts[0], "wTextLen0").strip(), W.getstr(sts[0], "wTextLen1")
        want = None
        if en in VI_FIX and vi != VI_FIX[en]:
            want = VI_FIX[en]
        elif en.isdigit() and vi.strip() != en and W.getk(e, "Type") == "10":  # số dòng/trang (chữ tĩnh)
            want = en
        elif not en and any(W.getstr(s, "wTextLen1").strip() for s in sts) and W.getk(e, "Type") == "1":
            want = ""                                     # nút EN không chữ mà VI có chữ đè lên icon
        if want is not None:
            op("set_text", sid=str(sid), index=idx, vi=want)

# 6) Xoá phần tử thừa (cuối cùng, chỉ số lớn trước):
#    12/12 = nút "trang sau" lặp lại của 12/78, nằm chồng lên nút Refresh 12/230 (bấm mép trên Refresh lại sang trang)
#    4/54  = nút "Hand" lặp lại của 4/48 (cùng W40015), lệch 15 px -> hiện chữ Hand hai lần
assert W.getk(el(12, 12)[0], "GoToScreenID") == "13" and W.getk(el(12, 78)[0], "GoToScreenID") == "13"
assert W.getk(el(4, 54)[0], "WriteVar") == W.getk(el(4, 48)[0], "WriteVar")
op("delete_element", sid="12", index=12)
op("delete_element", sid="4", index=54)

W.save(OUT, head, ini, src=SRC)
print(json.dumps({"out": OUT, "ops": len(log)}, ensure_ascii=False))
for x in log:
    print(x["op"], json.dumps(x["kw"], ensure_ascii=False)[:150])
