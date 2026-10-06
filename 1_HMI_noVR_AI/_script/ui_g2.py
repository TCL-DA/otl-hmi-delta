"""G2 — triển khai giao diện theo đợt (kế hoạch ke-hoach-ui-261003 mục 11), CỘNG DỒN từ nguồn v26.

    python ui_g2.py A      -> G1 + đợt A  -> OTL-30A-AI-1002-v27-dotA.dpa
    python ui_g2.py B      -> G1 + A + B  -> ...-v27-dotB.dpa   (v.v. tới E)

Nguồn v26 (hash 7351ef51…) không bao giờ bị ghi. Mỗi bản ra phải qua ui_guard.py (0 vi phạm) rồi mới compile.
Đợt A = họ trang cấu hình 5/24/25 + hệ thống 9 + cân 30, cùng khung với màn 24 đã duyệt ở G1.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_g1 as G1  # noqa: E402  (nạp ui_kit -> thêm đường dẫn mcp-dpa)
import dpa_writer as W_  # noqa: E402
import ui_parts as P_  # noqa: E402
from ui_profile import profile_page  # noqa: E402
from ui_main import main_manual, main_auto, setup_menu  # noqa: E402
from ui_kit import Kit, PAGE, CARD, LINE, HAIR, RED, BLACK, WHITE, INK  # noqa: E402
from ui_parts import (COLS, Icons, header, card, well, label, field_num, field_toggle, field_button, finish,  # noqa: E402
                      copy_text, bar, popup_button, popup_icon, cell)

HMI = r"F:\Project\113_HMI\1_HMI_noVR_AI"
SRC = os.path.join(HMI, "OTL-30A-AI-1002-v26.dpa")
OUT = os.path.join(HMI, "OTL-30A-AI-1002-v27-dot%s.dpa")
DOTS = ("G1", "A", "B", "C", "D", "E")


# ------------------------------------------------------------------ đợt A
def config3(k, ic, sid, accent, title, sub, nav, cards):
    """Trang cấu hình 3 thẻ (24/25): cards = [(thẻ, vạch, tiêu đề, [(nhãn, ô, loại)])]."""
    bottom = [header(k, sid, accent, title, sub, nav)]
    wells = []
    for c, (ci, bar, ttl, fields) in enumerate(cards):
        y = 84 + 168 * c
        bottom.append(card(k, sid, ci, bar, ttl, y, 160))
        for col, f in enumerate(fields):
            if len(f) == 3 and f[2] == "toggle":
                field_toggle(k, sid, f[0], f[1], COLS[col], y + 48, ic.switch())
            else:
                wells.append(field_num(k, sid, f[0], f[1], COLS[col], y + 48))
    finish(k, sid, bottom, wells)


def nav3(ic, back, nxt, ex):
    return [(back, ic("01_back"), None, "Trước"), (nxt, ic("01_back", mirror=True), None, "Sau"),
            (ex, ic("x"), None, "Thoát")]


def dot_A(k, ic):
    # SID 24 — trang 2/3 (đã duyệt ở G1; dựng lại bằng khung chung)
    config3(k, ic, 24, 6, 7, 8, nav3(ic, 30, 31, 32),
            [(0, 1, 9, [(10, 11), (12, 13), (14, 15)]), (2, 3, 16, [(17, 18), (19, 20), (21, 22)]),
             (4, 5, 23, [(24, 25), (26, 27), (28, 29)])])
    # SID 25 — trang 3/3; nhóm Modbus chỉ 2 ô (cột 3 để trống, không thêm setting giả — kế hoạch 6.2)
    config3(k, ic, 25, 6, 7, 8, nav3(ic, 28, 29, 30),
            [(0, 1, 9, [(10, 11), (12, 13), (14, 15)]), (2, 3, 16, [(17, 18), (19, 20)]),
             (4, 5, 21, [(22, 23, "toggle"), (24, 25, "toggle"), (26, 27, "toggle")])])
    # SID 5 — trang 1/3: 2 thẻ + thẻ tài khoản (kế hoạch 6.3)
    sid = 5
    bottom = [header(k, sid, 4, 5, 6, nav3(ic, 21, 22, 23))]
    wells = []
    for c, (ci, bar, ttl, fields) in enumerate([(0, 1, 7, [(8, 9), (10, 11), (12, 13)]),
                                                (2, 3, 14, [(15, 16), (17, 18), (19, 20)])]):
        y = 84 + 168 * c
        bottom.append(card(k, sid, ci, bar, ttl, y, 160))
        for col, (lb, inp) in enumerate(fields):
            wells.append(field_num(k, sid, lb, inp, COLS[col], y + 48))
    y = 420
    ttl = copy_text(k, sid, 26, 52, y + 12, 600, 28, "group", "ACCOUNT", "TÀI KHOẢN")
    bottom.append(card(k, sid, k.add_shape(sid, 24, y, 912, 160, CARD), None, ttl, y, 160))
    k.text(sid, 26, en="User accounts", vi="Tài khoản người dùng")
    k.text(sid, 27, en="Session", vi="Phiên đăng nhập")
    k.text(sid, 24, en="Accounts", vi="Tài khoản")
    for lb, b, x, pic in ((26, 24, COLS[0], ic("user", bg=WHITE)), (27, 25, COLS[1], ic("logout", bg=WHITE))):
        label(k, sid, lb, x, y + 48)
        k.box(sid, b, x, y + 80, 272, 56)
        k.op("set_prop", sid="5", index=b, props={"Style": 259})
        k.font(sid, b, "btn", FontAlign=34)
        k.set_icon(sid, b, pic, align=33)
        wells.append(well(k, sid, x, y + 80, 272))
    finish(k, sid, bottom, wells)

    # SID 9 — hệ thống (kế hoạch 6.4): Lock -> 15, Scale -> 30, nút ⇄ -> 5 (trang thông số) giữ đích nguồn
    sid = 9
    junk9 = [k.pid(9, 11)]          # đường 10.1 cỡ 2x2 ở (250,560): hiện thành chấm lạ dưới thẻ
    bottom = [header(k, sid, 25, 28, 29, [(31, ic("lock"), None, None, 128), (30, ic("scale"), None, None, 128),
                                          (4, ic("sliders"), "Params", "Thông số", 176)])]
    wells = []
    bottom.append(card(k, sid, 0, 26, 2, 84, 256))
    W_ = lambda n: ic(n, bg=WHITE, size=32)  # noqa: E731
    for lb, b, x, y, pics in ((1, 3, COLS[0], 132, [W_("grid")]), (6, 5, COLS[1], 132, [W_("sun")]),
                              (8, 7, COLS[2], 132, [W_("doc")]), (10, 9, COLS[0], 228, [W_("clock")]),
                              (12, 13, COLS[1], 228, [W_("list")])):
        wells.append(field_button(k, sid, lb, b, x, y, pics))
    field_toggle(k, sid, 23, 24, COLS[2], 228, ic.switch())
    bottom.append(card(k, sid, 14, 27, 15, 348, 160))
    wells.append(field_num(k, sid, 16, 18, COLS[0], 396))
    wells.append(field_num(k, sid, 19, 17, COLS[1], 396))
    wells.append(field_button(k, sid, 20, 22, COLS[2], 396, [W_("wrench"), ic("wrench", color=RED, bg=WHITE, size=32)],
                              well_idx=21))
    finish(k, sid, bottom, wells, delete=junk9)

    # SID 30 — ngưỡng cân (kế hoạch 6.5): nút ⇄ -> 5 giữ đích nguồn
    sid = 30
    bottom = [header(k, sid, 17, 18, 19, [(16, ic("sliders"), "Params", "Thông số", 176)])]
    bottom.append(card(k, sid, 0, 20, 1, 84, 384))
    wells = []
    rows =[[(2, 3), (4, 5), (6, 7)], [(8, 9), (10, 11), (12, 13)], [(14, 15)]]
    for r, row in enumerate(rows):
        for col, (lb, inp) in enumerate(row):
            wells.append(field_num(k, sid, lb, inp, COLS[col], 132 + 112 * r))
    finish(k, sid, bottom, wells)


def dot_B(k, ic):
    ok_dark = ic("check", color=WHITE, bg=BLACK)
    # SID 16 — xác nhận ghi đè hồ sơ khi bấm START (Yes: W40001=1, W40151=1; No: huỷ) — kế hoạch 8.2
    sid = 16
    k.popup_size(sid, 480, 240)
    k.bg(sid, CARD)
    copy_text(k, sid, 1, 24, 16, 432, 28, "group", "Overwrite profile", "Ghi đè hồ sơ", FontSize0=24, FontSize1=24)
    popup_icon(k, sid, 0, 24, 64, ic("warn", color=RED, size=32))
    k.box(sid, 1, 72, 56, 384, 48)
    k.font(sid, 1, "label", FontSize0=18, FontSize1=18, FontColor=INK)
    k.text(sid, 1, en="You will overwrite profile no.", vi="Bạn sắp ghi đè lên hồ sơ số")
    k.box(sid, 4, 72, 100, 120, 48)
    k.font(sid, 4, "num", FontSize0=32, FontSize1=32, FontAlign=33)
    popup_button(k, sid, 2, 24, 168, 208, BLACK, "btn_dark", ok_dark)
    popup_button(k, sid, 3, 248, 168, 208, WHITE, "btn", ic("x", color=INK, bg=WHITE))
    # SID 17/18 — thông báo ĐÃ chuyển chế độ (macro đóng popup + $10=0, không phải xác nhận) — kế hoạch 8.3
    for sid, en, vi in ((17, "Switched to automatic roasting mode.", "Đã chuyển sang chế độ rang tự động."),
                        (18, "Switched to manual roasting mode.", "Đã chuyển sang chế độ rang thủ công.")):
        k.popup_size(sid, 480, 224)
        k.bg(sid, CARD)
        popup_icon(k, sid, 0, 24, 40, ic("info", color=INK, size=32))
        k.box(sid, 1, 72, 24, 384, 64)
        k.font(sid, 1, "label", FontSize0=18, FontSize1=18, FontColor=INK)
        k.text(sid, 1, en=en, vi=vi)
        popup_button(k, sid, 2, 136, 144, 208, BLACK, "btn_dark", ok_dark)
    # SID 20 — đang tự chỉnh. Nút nguồn 'Close' ghi W40032=0 = DỪNG tự chỉnh (firmware pidFactoryTuneStop)
    #          -> nhãn thật 'Stop tuning', nút ĐỎ; macro giữ nguyên — kế hoạch 8.4
    sid = 20
    k.popup_size(sid, 480, 240)
    k.popup_title(sid, "Auto tuning", "Tự chỉnh PID")
    k.bg(sid, CARD)
    k.box(sid, 0, 24, 20, 432, 48)
    k.font(sid, 0, "label", FontSize0=18, FontSize1=18, FontColor=INK, FontAlign=34)
    k.text(sid, 0, en="Tuning in progress...", vi="Đang tự chỉnh PID...")
    k.box(sid, 2, 24, 88, 352, 24)
    bar(k, sid, 2)
    k.box(sid, 3, 384, 80, 48, 40)
    k.font(sid, 3, "num", FontSize0=18, FontSize1=18, FontBold=0, FontAlign=68)   # 18/22 ĐẬM: runtime vẽ sai font
    k.box(sid, 4, 432, 80, 24, 40)
    k.font(sid, 4, "unit", FontAlign=65)
    popup_button(k, sid, 1, 120, 152, 240, RED, "btn_dark", ic("stop", color=WHITE, bg=RED),
                 en="Stop tuning", vi="Dừng tự chỉnh")


def compare_page(k, sid=19):
    """SID 19 — so sánh mẻ rang (kế hoạch 9.1): bỏ bảng nâu/vàng phủ cả cột; hàng trắng, màu pha chỉ còn
    vạch 6 px đầu hàng (lấy đúng màu pha nguồn). Giữ đủ 2 word phút/giây của từng ô và ô % khớp."""
    k.popup_title(sid, "Roast comparison", "So sánh mẻ rang")
    k.bg(sid, PAGE)
    hb = k.add_shape(sid, 0, 0, 974, 64, BLACK)
    k.add_shape(sid, 16, 12, 7, 40, RED)
    k.op("set_prop", sid=str(sid), index=2, props={"Style": 32768})
    k.box(sid, 2, 32, 14, 700, 36)
    k.font(sid, 2, "title")
    k.box(sid, 1, 24, 80, 926, 44)
    k.shape(sid, 1, HAIR, radius=8)
    k.box(sid, 3, 48, 86, 190, 32)
    k.font(sid, 3, "group")
    for idx, x in zip((11, 12, 13), (254, 486, 718)):
        k.box(sid, idx, x, 86, 232, 32)
        k.font(sid, idx, "group", FontAlign=34)
    rows = [(4, 0, (14, 15, 16), (17, 18, 19), 20, "#B8973A"), (5, 8, (21, 22, 23), (24, 25, 26), 27, "#B5651D"),
            (6, 9, (28, 29, 30), (31, 32, 33), 34, "#7B4013"), (7, 10, (35, 36, 37), (38, 39, 40), 41, "#663333")]
    bottom, wells = [k.pid(sid, hb), k.pid(sid, 1)], []
    for r, (lab, bgi, tgt, live, match, col) in enumerate(rows):
        y = 132 + 76 * r
        k.box(sid, bgi, 24, y, 926, 64)
        k.shape(sid, bgi, WHITE, radius=8, border=LINE)
        wells.append(k.pid(sid, bgi))
        k.add_shape(sid, 32, y + 10, 6, 44, col, radius=3)
        k.op("set_prop", sid=str(sid), index=lab, props={"Style": 32768})
        k.box(sid, lab, 48, y + 16, 198, 32)
        k.font(sid, lab, "group")
        for (m, c, s_), x in ((tgt, 254), (live, 486)):
            cell(k, sid, m, x + 48, y + 14, 56, 36, size=28, bold=1, align=36)
            cell(k, sid, c, x + 104, y + 14, 12, 36, size=28, bold=1)
            cell(k, sid, s_, x + 116, y + 14, 56, 36, size=28, bold=1, align=33)
        cell(k, sid, match, 786, y + 14, 96, 36, size=28, bold=1)
    finish(k, sid, bottom, wells)


def dot_C(k, ic):
    for sid in (6, 12, 13):
        profile_page(k, ic, sid)
    compare_page(k)


def dot_D(k, ic):
    only = os.environ.get("OTL_D", "manual,auto").split(",")     # dò lỗi: OTL_D=manual chỉ dựng màn 2
    if "manual" in only:
        main_manual(k, ic)
    if "auto" in only:
        main_auto(k, ic)
    setup_menu(k, ic)


# ------------------------------------------------------------------ đợt E — bảng + đăng nhập
TABLE_HEAD = {"TitleBkgColor": BLACK, "TitleFontColor": WHITE, "GridColor": HAIR, "RowAlternateColor": "#F4F5F6"}


def table_header(k, ic, sid, back, accent, title):
    """Đầu trang đen 1024x64 + vạch đỏ + tiêu đề 24 + nút Back 136x56 (giữ đích nguồn)."""
    k.bg(sid, PAGE)
    hb = k.add_shape(sid, 0, 0, 1024, 64, BLACK)
    if accent is None:
        k.add_shape(sid, 16, 12, 7, 40, RED)
    else:
        k.box(sid, accent, 16, 12, 7, 40)
        k.shape(sid, accent, RED)
    k.box(sid, title, 32, 14, 760, 36)
    k.font(sid, title, "title")
    k.box(sid, back, 872, 4, 136, 56)
    k.fill(sid, back, CARD)
    k.font(sid, back, "btn", FontAlign=34)
    k.set_icon(sid, back, ic("01_back"))
    k.text(sid, back, en="Back", vi="Trở về")
    return k.pid(sid, hb)


def dot_E(k, ic):
    # SID 23 — nhật ký thao tác (bảng 9.5). Tiêu đề = chữ trang trí chép từ màn 10 (làm TRƯỚC khi xếp lớp màn 10)
    sid = 23
    ttl = k.op("copy_element", sid="10", index=3, to_screen="23", x=32, y=14)["to"]["index"]
    k.text(sid, ttl, en="OPERATION LOG", vi="NHẬT KÝ THAO TÁC")
    hb = table_header(k, ic, sid, 0, None, ttl)
    k.box(sid, 1, 16, 76, 992, 508)
    e, _ = k.el(sid, 1)
    props = dict(TABLE_HEAD)
    on = [n for n in range(1, 11) if W_.getk(e, "EnableCol%d" % n) == "1"]
    total = sum(int(W_.getk(e, "ColWidth%d" % n)) for n in on)
    for n in on:                                               # chia lại theo tỉ lệ nguồn cho vừa 992 - thanh cuộn
        props["ColWidth%d" % n] = int(int(W_.getk(e, "ColWidth%d" % n)) * 970 / total)
    k.op("set_prop", sid=str(sid), index=1, props=props)
    k.op("set_state", sid=str(sid), index=1, props={"FontSize0": 16, "FontSize1": 16})
    finish(k, sid, [hb], [])
    # SID 10 — lịch sử dữ liệu rang (bảng 9.2): chữ 18, cột chia lại, tổng 970 (chừa thanh cuộn)
    sid = 10
    hb = table_header(k, ic, sid, 0, 2, 3)
    k.box(sid, 1, 16, 76, 992, 508)
    props = dict(TABLE_HEAD, FontSize=18, TimeFieldWidth=88, DateFieldWidth=112)
    for n, w in enumerate((92, 92, 96, 96, 84, 80, 86, 72, 72), 1):     # BT ET RoR-BT RoR-ET Gas Air Drum Min Sec
        props["ColumnWidth%d" % n] = w
    k.op("set_prop", sid=str(sid), index=1, props=props)
    finish(k, sid, [hb], [])
    # SID 15 — đăng nhập: thẻ trắng (logo nền trắng), người dùng icon nét, nút chính đen
    sid = 15
    k.bg(sid, PAGE)
    k.box(sid, 0, 272, 88, 480, 424)
    k.shape(sid, 0, WHITE, radius=8, border=LINE)
    k.box(sid, 6, 412, 120, 200, 65)
    k.box(sid, 5, 480, 220, 64, 64)
    k.set_icon(sid, 5, ic("user", bg=WHITE, size=64), align=34)
    k.box(sid, 1, 336, 368, 352, 64)
    k.shape(sid, 1, BLACK, radius=8)
    k.box(sid, 4, 336, 368, 352, 64)
    k.font(sid, 4, "btn_dark")
    k.text(sid, 4, vi="CHẠM ĐỂ ĐĂNG NHẬP")
    cell(k, sid, 3, 16, 548, 200, 24, size=16, align=33)
    cell(k, sid, 2, 16, 572, 200, 24, size=16, align=33)


def dot_G1(k, ic):
    G1.warmup_popup(k, 14)
    trash = ic("trash", color=WHITE, bg=RED)
    xdark = ic("x", color=INK, bg=WHITE)
    for sid in (8, 11):
        G1.delete_popup(k, sid, trash, xdark)


def main(upto):
    k = Kit(SRC)
    ic = Icons(k)
    for d in DOTS[:DOTS.index(upto) + 1]:
        globals()["dot_" + d](k, ic)
    out = OUT % (upto + os.environ.get("OTL_TAG", ""))
    k.save(out)
    with open(out + ".cho-xoa.txt", "w") as f:
        f.write(",".join(P_.DELETED))
    print(json.dumps({"out": out, "thao_tac": len(k.log), "icon": len(ic.c), "xoa": P_.DELETED}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "A")
