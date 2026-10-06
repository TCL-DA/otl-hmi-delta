"""Màn vận hành SID 2 (MANUAL) và SID 3 (AUTO) — kế hoạch ke-hoach-ui-261003 mục 4.

Bố cục chung 1024x600:
    y   4..48   nút/nhãn chế độ + các ô mốc rang (nhãn + thời gian bên trái, nhiệt độ bên phải)
    y  50..68   đơn vị trục °C (trái) + chú giải đường cong (phải)
    y  70..496  biểu đồ 768x426 (nguồn 825x480), thang RoR 0..30 đặt KHỚP vùng vẽ
    x 792..1008 cột phải 216 px: nạp + START · số đo · điều chỉnh (nút ± 44x44)
    y 504..592  thanh dưới 10 ô 92x88 = 2 vùng chạm 44 (nhãn / icon)
Chỉ số phần tử chép từ kiểm kê v26; mọi địa chỉ, macro, khoá giữ nguyên (ui_guard.py kiểm).
"""
import os

import dpa_writer as W
from ui_kit import PAGE, CARD, LINE, RED, BLACK, WHITE, INK, LBL, UNIT
from ui_parts import cell, well, finish

SKIP = set(os.environ.get("OTL_SKIP", "").split(","))     # chỉ để dò lỗi biên dịch: bỏ bớt từng phần
SX = 792                        # mép trái cột phải
BAR_Y, BAR_H = 504, 88
CHART = (16, 70, 768, 426)
# Vùng vẽ của biểu đồ 9.1 nằm trong khung phần tử: lề trên/dưới ĐO trên runtime (xem do_plot_rect trong
# g_plot.py). Thang RoR 10.7 phải phủ đúng vùng vẽ, nếu không vạch 0..30 lệch dần xuống dưới như v26
# (v26: thang 52..462 trong khi vùng vẽ 48..486 -> RoR 5 lệch 19 px).
PLOT_TOP = 15
PLOT_BOTTOM = {2: 28, 3: 47}    # màn 3 có ShowDTBar=1 (thanh ngày giờ) nên lề dưới lớn hơn 19 px


def src_color(k, sid, idx):
    return int(W.getk(k.el(sid, idx)[1][0], "FontColor") or 0)


# ------------------------------------------------------------------ thanh trên
def mode_button(k, sid, idx, w):
    """Nút chế độ 1.5 (màn 2): mặt đen chữ trắng 24 ở mọi State; macro đổi chế độ giữ nguyên."""
    k.box(sid, idx, 16, 4, w, 44)
    k.op("set_prop", sid=str(sid), index=idx, props={"Style": 0})
    e, sts = k.el(sid, idx)
    for st in range(len(sts)):
        k.fill(sid, idx, BLACK, state=st)
        k.font(sid, idx, "title", state=st, FontAlign=34)


def mode_label(k, sid, idx, w, bottom):
    """Nhãn chế độ 10.6 (màn 3): chữ trắng 24 trên thẻ đen."""
    bottom.append(k.pid(sid, k.add_shape(sid, 16, 4, w, 44, BLACK, radius=6)))
    k.box(sid, idx, 16, 4, w, 44)
    k.font(sid, idx, "title", FontAlign=34)


def milestone(k, sid, cx, cw, lab, colon, val, mark, tm, bottom, wells, junk, lw=48, en=None, vi=None):
    """Ô mốc rang: nhãn + mm:ss ở cột trái (rộng lw), nhiệt độ ở cột phải. Ô nhập (DE/FCs) có giếng 44 px cao.
    DEV: đơn vị '%' ghi vào nhãn ('DEV %') — cột phải chỉ đủ cho số 4 chữ, phần tử '%' rời bị bỏ."""
    bottom.append(k.pid(sid, k.add_shape(sid, cx, 4, cw - 4, 44, CARD, radius=6, border=LINE)))
    cell(k, sid, lab, cx + 6, 6, lw, 20, size=14, bold=1, color=LBL, align=33)
    if en or vi:
        k.text(sid, lab, en=en, vi=vi)
    junk.append(k.pid(sid, colon))
    if tm:
        mm, c, ss = tm
        cell(k, sid, mm, cx + 6, 26, 18, 18, size=16, align=36)
        cell(k, sid, c, cx + 24, 26, 6, 18, size=16)
        cell(k, sid, ss, cx + 30, 26, 18, 18, size=16, align=33)
    vx, vw = cx + lw + 8, cw - 4 - (lw + 8) - 4
    if W.getk(k.el(sid, val)[0], "Type") == "6":
        cell(k, sid, val, vx, 4, vw, 44, size=16)
        wells.append(well(k, sid, vx, 4, vw, 44))
    else:
        cell(k, sid, val, vx, 14, vw, 24, size=16, align=36)
    if mark is not None:
        junk.append(k.pid(sid, mark))                           # chấm độ / '%': đơn vị đã ghi ở trục, ở nhãn


def legend(k, sid, items, unit_c, unit_ring):
    """Dòng y 50..68: '°C' của trục trái + chú giải (ô màu 12x12, nhãn 14) dồn phải tới mép biểu đồ."""
    k.box(sid, unit_ring, 20, 54, 7, 7)
    cell(k, sid, unit_c, 28, 51, 14, 18, size=14, bold=1, color=LBL, align=33)
    x = CHART[0] + CHART[2] - 84 * len(items)
    for chip, lab in items:
        k.box(sid, chip, x, 54, 12, 12)
        cell(k, sid, lab, x + 18, 51, 62, 18, size=14, bold=1, color=LBL, align=33)
        x += 84


def chart(k, sid, trend, scale):
    x, y, w, h = CHART
    k.box(sid, trend, x, y, w, h)
    # Chữ trục GIỮ cỡ nguồn 12: trục trái do biểu đồ tự vẽ (đổi FontSize không ăn), thang RoR lên 14 thì vạch
    # chia đè lên số trong khung 23 px (đo 03/10/2026). Hai trục phải cùng cỡ -> ngoại lệ có ghi nhận.
    k.box(sid, scale, x + w - 25, y + PLOT_TOP, 23, h - PLOT_TOP - PLOT_BOTTOM[int(sid)])


# ------------------------------------------------------------------ cột phải
def side_card(k, sid, idx, y, h, bottom):
    if idx is None:
        idx = k.add_shape(sid, SX, y, 216, h, CARD, radius=8, border=LINE)
    else:
        k.box(sid, idx, SX, y, 216, h)
        k.shape(sid, idx, CARD, radius=8, border=LINE)
    bottom.append(k.pid(sid, idx))


def start_row(k, sid, y, lab, pencil, val, start, wells, junk):
    """Nhãn nhiệt độ nạp + ô số 96x44 + START 96x44 (đen; State 1 = STOP đỏ).
    Ô NHẬP (6.x, màn 2) có giếng trắng + bút chì; ô CHỈ ĐỌC (5.x, màn 3) không giếng, bỏ bút chì gây hiểu nhầm."""
    cell(k, sid, lab, SX + 8, y, 176, 18, size=14, bold=1, color=LBL, align=33)
    cell(k, sid, val, SX + 8, y + 20, 96, 44, size=28, bold=1)
    if W.getk(k.el(sid, val)[0], "Type") == "6":
        k.box(sid, pencil, SX + 186, y, 22, 18)
        if "pencil" not in SKIP:
            k.set_icon(sid, pencil, k.icon_from_bank(2, size=16, canvas=(22, 18)), align=34)
        wells.append(well(k, sid, SX + 8, y + 20, 96, 44))
    else:
        junk.append(k.pid(sid, pencil))
    k.box(sid, start, SX + 112, y + 20, 96, 44)
    k.op("set_prop", sid=str(sid), index=start, props={"Style": 0})
    for st, face in ((0, BLACK), (1, RED)):
        k.fill(sid, start, face, state=st)
        k.font(sid, start, "btn_dark", state=st)


def temp_row(k, sid, y, lab, val, unit, ror, ror_lab):
    """Nhiệt độ (BT/ET): số 24 giữ MÀU nguồn (trùng màu đường cong), RoR bên phải."""
    cell(k, sid, lab, SX + 8, y, 148, 18, size=14, bold=1, color=LBL, align=33)
    cell(k, sid, val, SX + 8, y + 18, 84, 28, size=24, bold=1, color=src_color(k, sid, val), align=33)
    cell(k, sid, unit, SX + 94, y + 22, 26, 22, size=14, color=src_color(k, sid, unit), align=33)
    cell(k, sid, ror_lab, SX + 160, y, 48, 18, size=14, bold=1, color=LBL, align=36)
    cell(k, sid, ror, SX + 144, y + 18, 64, 28, size=18, color=src_color(k, sid, ror), align=36)


def pair_row(k, sid, y, left, right):
    """Hai số phụ cạnh nhau (tốc độ trống thực · áp suất): (nhãn, số, đơn vị)."""
    for (lab, val, unit, en, vi, u), x, vw in ((left + ("Drum speed", "Tốc độ trống", "rpm"), SX + 8, 52),
                                             (right + ("Vacuum", "Áp suất", "Pa"), SX + 112, 60)):
        k.text(sid, lab, en=en, vi=vi)           # nhãn nguồn dài hơn cột 96 px; đơn vị viết thường theo kế hoạch 3.2
        k.text(sid, unit, en=u, vi=u)
        cell(k, sid, lab, x, y, 96, 18, size=14, bold=1, color=LBL, align=33)
        cell(k, sid, val, x, y + 18, vw, 26, size=18, align=36)
        cell(k, sid, unit, x + vw + 4, y + 22, 32, 20, size=14, color=UNIT, align=33)


def time_row(k, sid, y, lab, mm, colon, ss):
    cell(k, sid, lab, SX + 8, y + 6, 102, 24, size=14, bold=1, color=LBL, align=33)
    cell(k, sid, mm, SX + 112, y, 40, 36, size=28, bold=1, align=36)
    cell(k, sid, colon, SX + 152, y, 10, 36, size=28, bold=1)
    cell(k, sid, ss, SX + 162, y, 40, 36, size=28, bold=1, align=33)


def adjuster(k, sid, y, bg, t_minus, t_plus, sets, wells):
    """Bộ − số +: khung trắng 176x44, ô − / + nền thẻ 40x40, nút chạm 44x44, số 28 giữ màu nguồn, đơn vị 16.
    sets = [(nhãn, ô nhập, đơn vị, nút +, nút −)] — nhóm gió/áp suất có 2 bộ chồng theo VisibleVar."""
    k.box(sid, bg, SX + 8, y, 176, 44)
    k.shape(sid, bg, WHITE, radius=6, border=LINE)
    wells.append(k.pid(sid, bg))
    for t, x in ((t_minus, SX + 10), (t_plus, SX + 142)):
        k.box(sid, t, x, y + 2, 40, 40)
        k.shape(sid, t, CARD, radius=4, border=LINE)
    for lab, inp, unit, plus, minus in sets:
        if lab is not None:
            cell(k, sid, lab, SX + 8, y - 18, 200, 18, size=14, bold=1, color=LBL, align=33)
        for b, x in ((minus, SX + 8), (plus, SX + 140)):
            k.box(sid, b, x, y, 44, 44)
            k.font(sid, b, "num", FontAlign=34)
        cell(k, sid, inp, SX + 52, y, 88, 44, size=28, bold=1, color=src_color(k, sid, inp))
        cell(k, sid, unit, SX + 186, y + 10, 22, 24, size=16, color=UNIT, align=33)


def mode_switch(k, sid, idx, x, y, w, wells):
    """Nút nguồn gas Hand/PC/Auto (W40015, 3 State): chữ 16 đậm trên giếng trắng 44 cao."""
    k.box(sid, idx, x, y, w, 44)
    e, sts = k.el(sid, idx)
    for st in range(len(sts)):
        k.font(sid, idx, "btn", state=st, FontSize0=16, FontSize1=16, FontAlign=34,
               FontColor=INK if st == 0 else RED)
    wells.append(well(k, sid, x, y, w, 44))


# ------------------------------------------------------------------ thanh dưới
def bar(k, ic, sid, slots, wells, lamps):
    """slots = [(vị trí, ô nền, nhãn, phần dưới, loại, nguồn icon)]
    loại 'btn' : nhãn + icon là 2 nút cùng địa chỉ (2 vùng chạm 44 liền nhau);
         'num' : nhãn + số; 'lamp:<idx>' : thêm đèn chồng lên icon (lửa)."""
    for pos, tile, lab, low, kind, src in slots:
        x = 16 + 100 * pos
        k.box(sid, tile, x, BAR_Y, 92, BAR_H)
        k.shape(sid, tile, CARD, radius=8, border=LINE)
        k.box(sid, lab, x, BAR_Y, 92, 44)
        e, sts = k.el(sid, lab)
        for st in range(len(sts)):
            k.font(sid, lab, "label", state=st, FontSize0=14, FontSize1=14, FontAlign=34,
                   FontColor=RED if st else INK)
        if kind == "num":
            if W.getk(k.el(sid, low)[0], "Type") == "6":           # ô nhập: vùng chạm 92x44 + giếng
                cell(k, sid, low, x + 4, BAR_Y + 42, 84, 44, size=28, bold=1)
                wells.append(well(k, sid, x + 4, BAR_Y + 42, 84, 44))
            else:
                cell(k, sid, low, x + 4, BAR_Y + 40, 84, 44, size=28, bold=1)
            continue
        k.box(sid, low, x, BAR_Y + 44, 92, 44)
        if src[0] == "v5":
            pics = (k.icon_v5(src[1]), k.icon_v5(src[1], on=True))
        else:
            pics = (k.icon_from_bank(src[1]), k.icon_from_bank(src[2]))
        e, sts = k.el(sid, low)
        for st in range(len(sts)):
            k.set_icon(sid, low, pics[st], align=34, states=[st])
        if kind.startswith("lamp:"):
            ov = int(kind[5:])
            k.box(sid, ov, x, BAR_Y + 44, 92, 44)
            e, sts = k.el(sid, ov)
            for st, s_ in enumerate(sts):
                nm = W.getk(s_, "Picture Name")
                if nm:
                    n_ = int(nm[-5:])
                    if n_ not in lamps:
                        lamps[n_] = k.icon_from_bank(n_)
                    k.set_icon(sid, ov, lamps[n_], align=34, states=[st], trans=CARD)


# ------------------------------------------------------------------ SID 2 — MANUAL
def main_manual(k, ic, sid=2):
    k.bg(sid, PAGE)
    bottom, wells, lamps = [], [], {}
    junk = [k.pid(sid, i) for i in (94, 95, 96, 97, 98)]         # khung + vạch ngăn mốc rang cũ
    if "mode" not in SKIP:
        mode_button(k, sid, 91, 136)
    cx = 160                                                    # 5 ô: 120+128+128+124+124 = 624 (160..784)
    for cw, lab, colon, val, mark, tm, en, vi in (
            (120, 47, 48, 46, 49, (44, 43, 45), None, None), (128, 64, 65, 67, 66, (62, 61, 63), None, None),
            (128, 57, 58, 60, 59, (55, 54, 56), None, None), (124, 39, 40, 41, 42, (37, 36, 38), "DEV %", "DEV %"),
            (124, 51, 52, 50, 53, None, None, "Xả")):
        milestone(k, sid, cx, cw, lab, colon, val, mark, tm, bottom, wells, junk, en=en, vi=vi)
        cx += cw
    legend(k, sid, [(75, 74), (70, 69), (72, 71), (73, 76)], 77, 78)
    chart(k, sid, 21, 99)
    side_card(k, sid, 1, 4, 72, bottom)
    start_row(k, sid, 8, 16, 2, 14, 20, wells, junk)
    side_card(k, sid, 0, 82, 178, bottom)
    temp_row(k, sid, 86, 34, 10, 7, 9, 8)
    temp_row(k, sid, 134, 33, 3, 4, 6, 5)
    pair_row(k, sid, 182, (68, 17, 15), (81, 19, 18))
    time_row(k, sid, 222, 100, 12, 13, 11)
    side_card(k, sid, None, 266, 230, bottom)
    adjuster(k, sid, 288, 109, 112, 113, [(116, 110, 111, 114, 115)], wells)
    adjuster(k, sid, 354, 117, 118, 119, [(124, 120, 121, 122, 123), (126, 127, 125, 129, 128)], wells)
    cell(k, sid, 108, SX + 8, 402, 100, 44, size=14, bold=1, color=LBL, align=33)
    k.text(sid, 108, en="Set burner", vi="Đặt đầu đốt")
    mode_switch(k, sid, 134, SX + 112, 402, 96, wells)
    adjuster(k, sid, 450, 101, 104, 105, [(None, 102, 103, 106, 107)], wells)
    bar(k, ic, sid, [
        (0, 79, 90, 80, "btn", ("bank", 10, 11)), (1, 30, 32, 31, "lamp:35", ("bank", 7, 8)),
        (2, 23, 25, 24, "btn", ("bank", 3, 4)), (3, 27, 29, 28, "btn", ("bank", 5, 6)),
        (4, 82, 136, 135, "btn", ("v5", "05_afterburner")), (5, 83, 87, 86, "btn", ("bank", 12, 13)),
        (6, 84, 131, 130, "btn", ("v5", "07_mixer")), (7, 26, 133, 132, "btn", ("v5", "08_cooling")),
        (8, 85, 92, 93, "num", None), (9, 22, 89, 88, "num", None)], wells, lamps)
    finish(k, sid, bottom, wells, delete=junk)


# ------------------------------------------------------------------ SID 3 — AUTO
def main_auto(k, ic, sid=3):
    k.bg(sid, PAGE)
    bottom, wells, lamps = [], [], {}
    junk = [k.pid(sid, i) for i in (68, 69, 100, 88, 14)]         # bút chì DE/FCs, gạch nối, 2 ô nền trống
    mode_label(k, sid, 105, 96, bottom)
    k.text(sid, 105, vi="AUTO")                                  # 'TỰ ĐỘNG' cỡ 24 không vừa; màn 2 cũng ghi AUTO
    cx = 120                                                    # 6 ô: 124+104+112+112+108+104 = 664 (120..784)
    for cw, lw, lab, colon, val, mark, tm, en, vi in (
            (124, 58, 65, 66, 64, 67, None, None, "Nạp"), (104, 44, 51, 52, 50, 53, (35, 34, 36), None, None),
            (112, 44, 57, 58, 114, 59, (38, 37, 39), None, None), (112, 44, 54, 55, 113, 56, (41, 40, 42), None, None),
            (108, 48, 46, 47, 48, 49, (44, 43, 45), "DEV %", "DEV %"), (104, 48, 61, 62, 60, 63, None, None, "Xả")):
        milestone(k, sid, cx, cw, lab, colon, val, mark, tm, bottom, wells, junk, lw=lw, en=en, vi=vi)
        cx += cw
    legend(k, sid, [(11, 10), (6, 5), (8, 7), (9, 75)], 76, 77)
    chart(k, sid, 4, 70)
    side_card(k, sid, 2, 4, 100, bottom)
    cell(k, sid, 116, SX + 8, 6, 200, 26, size=16, bold=1, align=33)        # tên hồ sơ đang chạy
    start_row(k, sid, 34, 73, 3, 104, 106, wells, junk)
    side_card(k, sid, 1, 110, 178, bottom)
    temp_row(k, sid, 114, 28, 27, 24, 26, 25)
    temp_row(k, sid, 162, 23, 19, 20, 22, 21)
    pair_row(k, sid, 210, (71, 79, 72), (80, 82, 81))
    time_row(k, sid, 250, 32, 31, 33, 30)
    side_card(k, sid, None, 294, 202, bottom)
    for (lab, val, unit), x in (((84, 83, 85), SX + 8), ((97, 96, 98), SX + 112)):      # trống · đầu đốt
        cell(k, sid, lab, x, 300, 96, 18, size=14, bold=1, color=LBL, align=33)
        cell(k, sid, val, x, 320, 56, 36, size=28, bold=1, align=36)
        cell(k, sid, unit, x + 60, 330, 24, 24, size=16, color=UNIT, align=33)
    cell(k, sid, 94, SX + 8, 366, 96, 18, size=14, bold=1, color=LBL, align=33)         # gió / áp suất
    cell(k, sid, 93, SX + 8, 390, 56, 36, size=28, bold=1, align=36)
    cell(k, sid, 95, SX + 68, 400, 24, 24, size=16, color=UNIT, align=33)
    cell(k, sid, 115, SX + 8, 386, 56, 44, size=28, bold=1, align=36)
    cell(k, sid, 101, SX + 68, 400, 24, 24, size=16, color=UNIT, align=33)
    k.box(sid, 102, SX + 70, 380, 20, 18)
    mode_switch(k, sid, 99, SX + 112, 386, 96, wells)
    bar(k, ic, sid, [
        (0, 78, 103, 112, "btn", ("bank", 10, 11)), (1, 17, 18, 111, "lamp:29", ("bank", 7, 8)),
        (2, 12, 13, 107, "btn", ("bank", 3, 4)), (3, 15, 16, 108, "btn", ("bank", 5, 6)),
        (4, 86, 118, 117, "btn", ("v5", "05_afterburner")), (5, 87, 90, 110, "btn", ("bank", 12, 13)),
        (8, 89, 92, 91, "num", None), (9, 0, 74, 109, "btn", ("v5", "02_profile"))], wells, lamps)
    finish(k, sid, bottom, wells, delete=junk)


# ------------------------------------------------------------------ SID 1 — menu Setup (màn mẫu đã duyệt)
def setup_menu(k, ic, sid=1):
    """Giữ nguyên phong cách + bố cục đã duyệt (v17); chỉ nâng cỡ chữ lên target (tiêu đề 24, nhóm 18, nhãn 16,
    nút 16 hai dòng), ô nhập có giếng cao 44, ba thẻ y192..352, hàng thiết bị y360..498 (kế hoạch mục 5)."""
    wells = []
    bottom = [k.pid(sid, i) for i in (0, 5, 3, 2)]              # đầu trang + 3 thẻ: giếng phải nằm TRÊN chúng
    cell(k, sid, 54, 28, 6, 520, 32, size=24, bold=1, color=WHITE, align=33)
    cell(k, sid, 55, 28, 36, 520, 18, size=14, bold=1, color="#A5A8AC", align=33)
    k.box(sid, 46, 628, 6, 60, 44)
    k.op("set_state", sid=str(sid), index=28, props={"FontSize0": 14, "FontSize1": 14})     # bảng cảnh báo 12 -> 14
    for b in (32, 34, 48, 30, 49):                              # 5 nút hành động: chữ 16, tự xuống 2 dòng
        e, sts = k.el(sid, b)
        for st in range(len(sts)):
            k.font(sid, b, "btn_dark", state=st, FontSize0=16, FontSize1=16,
                   FontColor=int(W.getk(sts[st], "FontColor") or 0))
    # --- thẻ Loader & weight (12,192,396,160)
    k.box(sid, 5, 12, 192, 396, 160)
    k.box(sid, 51, 24, 199, 4, 20)
    cell(k, sid, 56, 34, 196, 362, 24, size=18, bold=1, align=33)
    k.box(sid, 60, 208, 226, 2, 118)
    cell(k, sid, 17, 24, 222, 176, 18, size=16, bold=1, color=LBL, align=33)
    cell(k, sid, 16, 24, 242, 92, 40, size=28, bold=1, align=33)
    cell(k, sid, 18, 118, 252, 28, 24, size=16, color=UNIT, align=33)
    k.box(sid, 19, 172, 250, 24, 24)
    cell(k, sid, 26, 24, 286, 176, 18, size=16, bold=1, color=LBL, align=33)
    k.box(sid, 25, 24, 304, 112, 44)
    off, on = ic.switch()
    k.set_icon(sid, 25, off, align=33, states=[0])
    k.set_icon(sid, 25, on, align=33, states=[1])
    for lab, inp, unit, y in ((15, 23, 58, 222), (27, 24, 59, 286)):
        cell(k, sid, lab, 224, y, 176, 18, size=16, bold=1, color=LBL, align=33)
        cell(k, sid, inp, 224, y + 18, 92, 44, size=28, bold=1)
        wells.append(well(k, sid, 224, y + 18, 92, 44))
        cell(k, sid, unit, 322, y + 30, 28, 24, size=16, color=UNIT, align=33)
    # --- thẻ Profile (416,192,128,160): tiêu đề + nút thư mục cùng mở màn 6 -> đặt LIỀN nhau = một vùng chạm
    k.box(sid, 3, 416, 192, 128, 160)
    k.box(sid, 52, 428, 202, 4, 20)
    k.box(sid, 45, 438, 198, 98, 30)
    k.font(sid, 45, "group")
    k.box(sid, 44, 428, 228, 104, 84)
    cell(k, sid, 4, 424, 318, 112, 24, size=16)
    # --- thẻ Cooling (552,192,136,160)
    k.box(sid, 2, 552, 192, 136, 160)
    k.box(sid, 53, 564, 202, 4, 20)
    cell(k, sid, 57, 574, 200, 108, 24, size=18, bold=1, align=33)
    cell(k, sid, 13, 564, 228, 116, 40, size=16, bold=1, color=LBL, align=33)
    cell(k, sid, 12, 564, 276, 84, 44, size=28, bold=1)
    wells.append(well(k, sid, 564, 276, 84, 44))
    cell(k, sid, 14, 654, 288, 24, 24, size=16, color=UNIT, align=33)
    # --- hàng 6 thiết bị y360, h138: nhãn 16 (vùng chạm 106x48) + icon vuông 86 (giữ tỉ lệ ảnh)
    for n, (tile, lab, icon) in enumerate(((6, 8, 7), (9, 11, 10), (20, 22, 21), (38, 40, 39), (41, 43, 42),
                                           (1, 37, 36))):
        x = 12 + 114 * n
        k.box(sid, tile, x, 360, 106, 138)
        k.box(sid, lab, x, 360, 106, 48)
        e, sts = k.el(sid, lab)
        for st in range(len(sts)):
            k.font(sid, lab, "label", state=st, FontAlign=34, FontColor=int(W.getk(sts[st], "FontColor") or 0))
        k.box(sid, icon, x + 10, 408, 86, 86)
    finish(k, sid, bottom, wells)
