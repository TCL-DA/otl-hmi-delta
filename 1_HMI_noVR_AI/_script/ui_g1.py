"""G1 — làm thử bộ thành phần trên nhóm đại diện (kế hoạch ke-hoach-ui-261003 mục 11).

Nguồn v26 (hash 7351ef51…, không ghi đè) -> OTL-30A-AI-1002-v27-thu-G1.dpa
Bước 1: màn 24 (Cấu hình trang 2) — đầu trang đen, 3 thẻ, giếng ô nhập, nút điều hướng có icon họ v5.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ui_kit import Kit, PAGE, CARD, LINE, RED, BLACK, WHITE, INK  # noqa: E402

HMI = r"F:\Project\113_HMI\1_HMI_noVR_AI"
SRC = os.path.join(HMI, "OTL-30A-AI-1002-v26.dpa")
OUT = os.path.join(HMI, "OTL-30A-AI-1002-v27-thu-G1.dpa")
COLS = (40, 344, 648)


def draw_x(d, s):
    w = int(s * 0.17)
    m = int(s * 0.16)
    d.line([(m, m), (s - m, s - m)], fill=255, width=w)
    d.line([(s - m, m), (m, s - m)], fill=255, width=w)


def draw_trash(d, s):
    w = int(s * 0.12)
    d.rectangle([int(s * .18), int(s * .16), int(s * .82), int(s * .16) + w], fill=255)          # nắp
    d.rectangle([int(s * .40), int(s * .06), int(s * .60), int(s * .16)], fill=255)              # quai
    d.polygon([(int(s * .24), int(s * .32)), (int(s * .76), int(s * .32)), (int(s * .70), int(s * .94)),
               (int(s * .30), int(s * .94))], fill=255)                                            # thân
    for x in (.40, .50, .60):
        d.line([(int(s * x), int(s * .42)), (int(s * x), int(s * .84))], fill=0, width=max(1, w // 2))


NAV_VI = {"Back": "Trước", "Next": "Sau", "Exit": "Thoát"}


def config_page(k, sid, cards, nav, accent, title, sub, icons):
    """Họ trang cấu hình 960x600: đầu trang đen + 3 nút điều hướng + các thẻ 3 cột (ô nhập có giếng trắng)."""
    k.bg(sid, PAGE)
    hb = k.add_shape(sid, 0, 0, 960, 72, BLACK)
    k.box(sid, accent, 16, 16, 7, 40)
    k.shape(sid, accent, RED)
    k.box(sid, title, 32, 10, 480, 32)
    k.font(sid, title, "title")
    k.box(sid, sub, 32, 44, 480, 20)
    k.font(sid, sub, "sub")
    for i, (idx, pic) in enumerate(zip(nav, icons)):
        k.box(sid, idx, 508 + 146 * i, 8, 136, 56)        # 136 = bề rộng chủ máy đã duyệt
        k.fill(sid, idx, CARD)
        k.font(sid, idx, "btn", FontAlign=34)
        k.set_icon(sid, idx, pic)
        en = __import__("dpa_writer").getstr(k.el(sid, idx)[1][0], "wTextLen0")
        if en in NAV_VI:
            k.text(sid, idx, vi=NAV_VI[en])
    bottom = [k.pid(sid, hb)]
    wells = []
    for c, (card, bar, ttl, fields) in enumerate(cards):
        y = 84 + 168 * c
        k.box(sid, card, 24, y, 912, 160)
        k.shape(sid, card, CARD, radius=8, border=LINE)
        k.box(sid, bar, 40, y + 14, 4, 24)
        k.shape(sid, bar, RED)
        k.box(sid, ttl, 52, y + 12, 600, 28)
        k.font(sid, ttl, "group")
        bottom.append(k.pid(sid, card))
        for col, (lbl, inp) in enumerate(fields):
            x = COLS[col]
            k.box(sid, lbl, x, y + 48, 272, 24)
            k.font(sid, lbl, "label")
            k.box(sid, inp, x, y + 80, 200, 56)
            k.font(sid, inp, "num")
            wells.append(k.pid(sid, k.add_shape(sid, x, y + 80, 200, 56, WHITE, radius=6, border=LINE)))
    k.layer(sid, bottom + wells)


def warmup_popup(k, sid=14):
    """Popup Warm-up 480x360 (kế hoạch 8.5). Cặp số+đơn vị canh ĐÁY (68/65) để chung đường chân chữ."""
    k.popup_size(sid, 480, 360)
    k.bg(sid, CARD)
    L = lambda i, x, y, w, h, key="label", **o: (k.box(sid, i, x, y, w, h), k.font(sid, i, key, **o))  # noqa
    L(6, 24, 16, 200, 24)                                   # Bean temp
    L(7, 24, 40, 112, 44, "num", FontAlign=68, FontColor="#224FC4")
    L(8, 144, 40, 32, 44, "unit", FontAlign=65)
    L(11, 280, 16, 176, 24, FontAlign=36)                   # Target
    L(10, 312, 40, 104, 44, "num", FontAlign=68)
    L(12, 424, 40, 32, 44, "unit", FontAlign=65)
    k.box(sid, 9, 24, 96, 432, 2)
    for x, lab, unit, minus, inp, plus, cont, t1, t2 in ((24, 13, 15, 28, 14, 24, 0, 16, 17),
                                                        (248, 19, 21, 29, 20, 25, 18, 22, 23)):
        L(lab, x, 112, 150, 24)
        L(unit, x + 150, 112, 58, 24, "unit", FontAlign=36)
        k.box(sid, cont, x, 144, 208, 56)
        k.shape(sid, cont, WHITE, radius=6, border=LINE)
        for b_, t_, bx in ((minus, t1, x), (plus, t2, x + 164)):
            k.box(sid, t_, bx + 4, 150, 40, 44)
            k.shape(sid, t_, CARD, radius=4, border=LINE)
            k.box(sid, b_, bx + 4, 150, 40, 44)
            k.font(sid, b_, "num", FontAlign=34)
        k.box(sid, inp, x + 52, 144, 104, 56)
        k.font(sid, inp, "num", FontAlign=34)
    k.box(sid, 26, 24, 208, 432, 2)
    L(27, 24, 216, 320, 24)                                 # Process
    L(4, 360, 212, 72, 28, "num", FontSize0=18, FontSize1=18, FontBold=0, FontAlign=68)
    L(5, 432, 212, 24, 28, "unit", FontAlign=65)
    k.box(sid, 3, 24, 248, 432, 24)
    k.fill(sid, 3, RED)
    k.op("set_state", sid=str(sid), index=3, state=0,          # rãnh trắng (nguồn: đen #141414)
         props={"BgFillType": 1, "BgFillColor": WHITE, "BgFillEndColor": WHITE, "BgFillStopColor0": WHITE,
                "BgFillStopColor1": WHITE})
    k.box(sid, 1, 24, 288, 432, 56)
    k.shape(sid, 1, BLACK)
    k.box(sid, 2, 24, 288, 432, 56)
    k.no_picture(sid, 2)
    k.op("set_prop", sid=str(sid), index=2, props={"Style": 0})
    for st, face in ((0, BLACK), (1, RED)):
        k.fill(sid, 2, face, state=st)
        k.font(sid, 2, "btn_dark", state=st)


POPUP_TITLE = {8: ("Delete profile", "Xoá hồ sơ"), 11: ("Delete all profiles", "Xoá tất cả hồ sơ")}


def delete_popup(k, sid, trash_pic, x_pic):
    """Popup xoá 480x224 (kế hoạch 8.1): câu hỏi 18 đậm; Xoá = ĐỎ chữ trắng; Huỷ = trắng chữ đen."""
    k.popup_size(sid, 480, 224)
    k.popup_title(sid, *POPUP_TITLE[sid])
    k.bg(sid, CARD)
    k.box(sid, 0, 24, 24, 432, 88)
    k.font(sid, 0, "group", FontAlign=34)
    for idx, x, face, fkey, pic in ((1, 24, RED, "btn_dark", trash_pic), (2, 248, WHITE, "btn", x_pic)):
        k.box(sid, idx, x, 144, 208, 56)
        k.op("set_prop", sid=str(sid), index=idx, props={"Style": 0})
        e, sts = k.el(sid, idx)
        for st in range(len(sts)):
            k.fill(sid, idx, face, state=st)
            k.font(sid, idx, fkey, state=st, FontAlign=34)
        k.set_icon(sid, idx, pic, states=[0])


# thanh dưới màn 2: (ô nền, nhãn, phần tử dưới, đè thêm, nguồn icon OFF/ON)
#   nguồn icon: ("v5", tên) = họ v5 đã duyệt; ("bank", off, on) = icon cũ trong kho ảnh, cắt sát 32 px
BAR2 = [(79, 90, 80, [], ("bank", 10, 11)), (30, 32, 31, [35], ("bank", 7, 8)), (23, 25, 24, [], ("bank", 3, 4)),
        (27, 29, 28, [], ("bank", 5, 6)), (82, 136, 135, [], ("v5", "05_afterburner")),
        (83, 87, 86, [], ("bank", 12, 13)), (84, 131, 130, [], ("v5", "07_mixer")),
        (26, 133, 132, [], ("v5", "08_cooling")), (85, 92, 93, "num", None), (22, 89, 88, "num", None)]


def bottom_bar(k, sid, slots, y0=516, h=80):
    """10 ô thanh dưới kiểu ô thiết bị màn 1: nhãn trên (14 đậm, đỏ khi bật), icon 32 px dưới, ô #ECEEEF bo 8.
    Lưới ngang kế hoạch 4.4: x = 16 + 100i, rộng 92. (Cao 80 tạm thời: cột phải hiện xuống tới y=515.)"""
    lamp_cache = {}
    for i, (tile, lab, low, extra, src) in enumerate(slots):
        x = 16 + 100 * i
        k.box(sid, tile, x, y0, 92, h)
        k.shape(sid, tile, CARD, radius=8, border=LINE)
        k.box(sid, lab, x, y0 + 2, 92, 28)
        e, sts = k.el(sid, lab)
        for st in range(len(sts)):
            k.font(sid, lab, "label", state=st, FontSize0=14, FontSize1=14, FontAlign=34,
                   FontColor=RED if st else INK)
        if extra == "num":
            k.box(sid, low, x + 8, y0 + 32, 76, 44)
            k.font(sid, low, "num", FontAlign=34)
            continue
        k.box(sid, low, x, y0 + 30, 92, h - 32)
        if src[0] == "v5":
            pics = (k.icon_v5(src[1]), k.icon_v5(src[1], on=True))
        else:
            pics = (k.icon_from_bank(src[1]), k.icon_from_bank(src[2]))
        for st, pic in enumerate(pics):
            k.set_icon(sid, low, pic, align=34, states=[st])
        for ov in extra:                                    # đèn ngọn lửa Ignition: cùng khung với icon
            k.box(sid, ov, x, y0 + 30, 92, h - 32)
            e, sts = k.el(sid, ov)
            for st, s_ in enumerate(sts):
                nm = __import__("dpa_writer").getk(s_, "Picture Name")
                if nm:
                    n_ = int(nm[-5:])
                    if n_ not in lamp_cache:
                        lamp_cache[n_] = k.icon_from_bank(n_)
                    k.set_icon(sid, ov, lamp_cache[n_], align=34, states=[st], trans=CARD)


def main():
    k = Kit(SRC)
    icons = (k.icon("01_back"), k.icon("01_back", mirror=True), k.icon("exit_x", draw=draw_x))
    config_page(k, 24, cards=[(0, 1, 9, [(10, 11), (12, 13), (14, 15)]),
                              (2, 3, 16, [(17, 18), (19, 20), (21, 22)]),
                              (4, 5, 23, [(24, 25), (26, 27), (28, 29)])],
                nav=(30, 31, 32), accent=6, title=7, sub=8, icons=icons)
    bottom_bar(k, 2, BAR2)
    warmup_popup(k, 14)
    trash = k.icon("trash", draw=draw_trash, color=WHITE, bg=RED)
    xdark = k.icon("close_x", draw=draw_x, color=INK, bg=WHITE)
    for sid in (8, 11):
        delete_popup(k, sid, trash, xdark)
    k.save(OUT)
    print(json.dumps({"out": OUT, "thao_tac": len(k.log), "icon": icons}, ensure_ascii=False))


if __name__ == "__main__":
    main()
