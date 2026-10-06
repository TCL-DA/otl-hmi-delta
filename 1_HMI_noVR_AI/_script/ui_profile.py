"""Họ hồ sơ SID 6/12/13 (kế hoạch ke-hoach-ui-261003 mục 7) — bảng 10 dòng + cột thống kê.

Ba màn cùng cấu trúc nhưng CHỈ SỐ phần tử khác nhau -> không chép tay chỉ số: nhận vai trò từng phần tử theo
TOẠ ĐỘ NGUỒN v26 (cột x, hàng y) rồi đặt vào lưới mới. Giữ đủ 10 dòng, mọi địa chỉ và macro.
"""
import dpa_writer as W
from ui_kit import PAGE, CARD, LINE, HAIR, RED, BLACK, WHITE, INK, LBL
from ui_parts import cell, well, icon_button, text_button, popup_button, bar, finish

ROW_NUM = {409: ("tmin", 344, 28, 36), 438: ("tsec", 380, 28, 33), 503: ("dd", 424, 24, 34), 532: ("mo", 456, 24, 34),
           561: ("yy", 488, 24, 34), 594: ("hh", 524, 24, 36), 623: ("mi", 556, 24, 33)}
ROW_SEP = {430: 372, 524: 448, 553: 480, 615: 548}            # x nguồn của ':' '/' -> x mới (rộng 8)
STAT_SRC_Y = (34, 60, 105, 174, 231, 255)                     # Charge, TP, DE, FCs, DROP, DEV ở nguồn
STAT_Y = (72, 108, 144, 188, 232, 268)                        # hàng DE/FCs cao 44 (ô nhập), còn lại 36
STAT_H = (36, 36, 44, 44, 36, 36)


def _near(v, table, tol=6):
    for key in table:
        if abs(v - key) <= tol:
            return key
    return None


def _scan(k, sid):
    out = []
    k.flush()
    for i, (e, sts) in enumerate(W.elements_of(k.ini, str(sid))):
        g = lambda key: W.getk(e, key) or ""  # noqa: E731
        x, y, w, h = (int(float(g(q) or 0)) for q in ("X", "Y", "Width", "Height"))
        out.append({"i": i, "t": g("Type") + "." + g("SubType"), "x": x, "y": y, "w": w, "h": h,
                    "txt": W.getstr(sts[0], "wTextLen0") if sts else "", "go": g("GoToScreenID"),
                    "wv": g("WriteVar"), "rv": g("ReadVar"), "pid": g("nPartsID"), "n": len(sts)})
    return out


def profile_page(k, ic, sid):
    els = _scan(k, sid)
    k.bg(sid, PAGE)
    bottom, wells, junk, used = [], [], [], set()

    def take(pred):
        got = [d for d in els if d["i"] not in used and pred(d)]
        used.update(d["i"] for d in got)
        return got

    # ---- hai thẻ nền
    cards = take(lambda d: d["t"] == "10.2" and d["w"] > 250 and d["h"] > 500)
    left = [d for d in cards if d["x"] < 100][0]
    right = [d for d in cards if d["x"] > 700]
    for d, box in ((left, (16, 16, 688, 528)), (right[0], (720, 16, 288, 528))):
        k.box(sid, d["i"], *box)
        k.shape(sid, d["i"], CARD, radius=8, border=LINE)
        bottom.append(d["pid"])
    junk += [d["pid"] for d in right[1:]]                      # màn 12 có 2 thẻ phải chồng nhau

    # ---- đầu bảng
    for txt, x, w, al in (("No.", 24, 32, 34), ("Name", 64, 96, 33), ("Time", 328, 96, 34), ("Date", 416, 176, 34)):
        d = take(lambda d, t=txt: d["t"] == "10.6" and d["y"] < 30 and d["txt"] == t)[0]
        cell(k, sid, d["i"], x, 24, w, 24, size=16, bold=1, color=LBL, align=al)
        if txt == "Time":
            k.text(sid, d["i"], vi="Thời gian")               # 'Thời gian rang' tràn 2 dòng ở cột 80 px
    pen = take(lambda d: d["t"] == "10.2" and d["y"] < 30 and d["w"] < 60)[0]
    k.box(sid, pen["i"], 164, 24, 24, 24)
    k.set_icon(sid, pen["i"], k.icon_from_bank(2, size=18, canvas=(24, 24)), align=34)
    for n, d in enumerate(sorted(take(lambda d: d["t"] == "10.1" and d["x"] < 20 and d["w"] > 700),
                                 key=lambda d: d["y"])):
        k.box(sid, d["i"], 24, 56 + 48 * n, 672, 2)
        k.op("set_state", sid=str(sid), index=d["i"], props={"FgColor": HAIR, "BgColor": HAIR})

    # ---- 10 dòng
    sw_off, sw_on = ic.switch()
    for d in take(lambda d: d["x"] < 740 and 26 <= d["y"] < 548 and d["t"] in ("10.6", "6.2", "5.1", "1.5")):
        r = max(0, min(9, round((d["y"] + d["h"] / 2 - 51) / 52)))
        ry = 56 + 48 * r
        if d["t"] == "10.6" and d["x"] < 35:
            cell(k, sid, d["i"], 24, ry + 12, 32, 24, bold=1, color=LBL)
        elif d["t"] == "6.2":
            cell(k, sid, d["i"], 64, ry + 2, 264, 44, align=33)
        elif d["t"] == "5.1":
            _, x, w, al = ROW_NUM[_near(d["x"], ROW_NUM)]
            cell(k, sid, d["i"], x, ry + 12, w, 24, align=al)
        elif d["t"] == "10.6":
            cell(k, sid, d["i"], ROW_SEP[_near(d["x"], ROW_SEP)], ry + 12, 8, 24)
        else:                                                   # công tắc chọn hồ sơ W402xx
            k.box(sid, d["i"], 608, ry + 2, 88, 44)
            k.set_icon(sid, d["i"], sw_off, align=34, states=[0])
            k.set_icon(sid, d["i"], sw_on, align=34, states=[1])

    # ---- thống kê
    d = take(lambda d: d["txt"] == "Statistics")[0]
    cell(k, sid, d["i"], 736, 28, 144, 28, bold=1, align=33)
    wells.append(icon_button(k, sid, take(lambda d: d["wv"].endswith("W40039"))[0]["i"], 888, 20, 48, 44,
                             [ic("refresh", bg=WHITE, center=True)], en="", vi=""))
    wells.append(icon_button(k, sid, take(lambda d: d["t"] == "1.10" and d["go"] == "2")[0]["i"], 944, 20, 48, 44,
                             [ic("01_back", bg=WHITE, center=True)]))
    lines = sorted(take(lambda d: d["t"] == "10.1" and d["x"] >= 740), key=lambda d: d["y"])
    for d, y in zip(lines, (68, 306, 376)):
        k.box(sid, d["i"], 728, y, 272, 2)
        k.op("set_state", sid=str(sid), index=d["i"], props={"FgColor": HAIR, "BgColor": HAIR})
    junk += [d["pid"] for d in lines[3:]]
    cy = [y + h // 2 for y, h in zip(STAT_Y, STAT_H)]
    for d, (y0, y1) in zip(sorted(take(lambda d: d["t"] == "10.2" and d["w"] == 15), key=lambda d: d["y"]),
                           ((cy[0], cy[2]), (cy[2], cy[3]), (cy[3], cy[4]))):   # dải pha: nạp→DE→FCs→xả
        k.box(sid, d["i"], 732, y0, 4, y1 - y0)
        k.op("set_prop", sid=str(sid), index=d["i"], props={"ShowBorder": 0, "RoundRadius": 0,
                                                             "EnableCustomRadius": 0})
    for d in take(lambda d: d["x"] >= 740 and 28 <= d["y"] <= 275 and d["h"] <= 20
                  and d["t"] in ("10.6", "5.1", "6.1", "10.3")):
        j = min(range(6), key=lambda q: abs(d["y"] - STAT_SRC_Y[q]))
        y = STAT_Y[j] + (STAT_H[j] - 28) // 2
        if d["t"] == "10.3":                                    # chấm độ
            k.box(sid, d["i"], 884, y + 5, 7, 7)
        elif d["t"] == "10.6" and d["txt"] == ":":
            if d["x"] < 850:
                junk.append(d["pid"])                           # ':' sau nhãn — bảng đã thẳng cột
            else:
                cell(k, sid, d["i"], 938, y, 8, 28)
        elif d["t"] == "10.6" and d["txt"] == "%":
            cell(k, sid, d["i"], 884, y, 20, 28, size=16, color=LBL, align=33)
        elif d["t"] == "10.6":
            cell(k, sid, d["i"], 744, y, 64, 28, size=16, bold=1, color=LBL, align=33)
        elif d["x"] < 850:                                      # nhiệt độ / tỉ lệ
            if d["t"] == "6.1":                                 # DE, FCs nhập được -> giếng 72x44
                cell(k, sid, d["i"], 808, STAT_Y[j], 72, 44)
                wells.append(well(k, sid, 808, STAT_Y[j], 72, 44))
            else:
                cell(k, sid, d["i"], 812, y, 64, 28, align=36)
        elif d["x"] < 910:
            cell(k, sid, d["i"], 908, y, 28, 28, align=36)
        else:
            cell(k, sid, d["i"], 948, y, 28, 28, align=33)

    # ---- trạng thái hồ sơ + tên hồ sơ đang chọn
    lamp = take(lambda d: d["t"] == "2.1" and d["rv"].endswith("W40119") and not d["txt"])[0]
    k.box(sid, lamp["i"], 744, 310, 32, 32)
    k.set_icon(sid, lamp["i"], ic("x", color=RED, center=True), align=34, states=[0], trans=CARD)
    k.set_icon(sid, lamp["i"], ic("check", color=INK, center=True), align=34, states=[1], trans=CARD)
    d = take(lambda d: d["t"] == "2.1" and d["rv"].endswith("W40119"))[0]
    k.box(sid, d["i"], 784, 310, 208, 32)
    for st, col, en, vi in ((0, RED, "Invalid", "Không hợp lệ"), (1, INK, "Valid", "Hợp lệ")):
        k.font(sid, d["i"], "label", state=st, FontColor=col)
        k.text(sid, d["i"], en=en, vi=vi, state=st)
    d = take(lambda d: d["t"] == "5.2")[0]
    cell(k, sid, d["i"], 744, 342, 248, 32, size=16, align=33)

    # ---- trang, so sánh, xoá
    page = take(lambda d: d["t"] == "10.6" and d["x"] >= 740 and 360 <= d["y"] <= 380)[0]
    cell(k, sid, page["i"], 816, 380, 104, 48, size=28, bold=1)
    for d in take(lambda d: d["t"] == "1.10" and 360 <= d["y"] <= 380):
        nxt = d["x"] > 900
        wells.append(icon_button(k, sid, d["i"], 928 if nxt else 744, 380, 64, 48,
                                 [ic("01_back", bg=WHITE, size=32, mirror=nxt)]))
    d = take(lambda d: d["go"] == "19")[0]
    popup_button(k, sid, d["i"], 744, 436, 248, BLACK, "btn_dark", ic("compare", color=WHITE, bg=BLACK), h=48)
    d = take(lambda d: d["t"] == "1.10" and d["go"] == "8")[0]
    wells.append(text_button(k, sid, d["i"], 744, 492, 144, 44, color=RED, lock_right=True))
    d = take(lambda d: d["t"] == "1.10" and d["go"] == "11")[0]
    wells.append(text_button(k, sid, d["i"], 896, 492, 96, 44, color=RED))
    k.text(sid, d["i"], vi="Xoá hết")

    # ---- thanh tiến trình
    d = take(lambda d: d["t"] == "3.1")[0]
    k.box(sid, d["i"], 16, 556, 992, 28)
    bar(k, sid, d["i"])
    d = take(lambda d: d["t"] == "5.1" and d["y"] > 540)[0]
    cell(k, sid, d["i"], 456, 556, 56, 28, align=36)
    d = take(lambda d: d["t"] == "10.6" and d["y"] > 540)[0]
    cell(k, sid, d["i"], 514, 556, 20, 28, size=16, color=LBL, align=33)

    rest = [d for d in els if d["i"] not in used]
    if rest:
        raise SystemExit("SID %s còn %d phần tử chưa xếp: %s" % (sid, len(rest), [(d["i"], d["t"], d["x"], d["y"])
                                                                                 for d in rest][:12]))
    finish(k, sid, bottom, wells, delete=junk)
