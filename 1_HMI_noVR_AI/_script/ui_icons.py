"""Icon nét vẽ bằng PIL cho bộ UI OTL-30A (đợt 03/10/2026) — cùng họ với icon pilot (X, thùng rác).

Mỗi hàm draw_*(d, s) vẽ MẶT NẠ trắng (255) lên ảnh L cỡ s x s (đã siêu lấy mẫu); Kit.icon() tô màu + bẹt nền.
Nét chuẩn ~0.09 s để 24 px ra nét 2 px như kế hoạch mục 3.3.
"""
import math


def _w(s, k=0.09):
    return max(1, int(s * k))


def P(s, *v):
    return [int(s * x) for x in v]


def draw_x(d, s):
    w = int(s * 0.17)
    m = int(s * 0.16)
    d.line([(m, m), (s - m, s - m)], fill=255, width=w)
    d.line([(s - m, m), (m, s - m)], fill=255, width=w)


def draw_trash(d, s):
    w = int(s * 0.12)
    d.rectangle([int(s * .18), int(s * .16), int(s * .82), int(s * .16) + w], fill=255)
    d.rectangle([int(s * .40), int(s * .06), int(s * .60), int(s * .16)], fill=255)
    d.polygon([(int(s * .24), int(s * .32)), (int(s * .76), int(s * .32)), (int(s * .70), int(s * .94)),
               (int(s * .30), int(s * .94))], fill=255)
    for x in (.40, .50, .60):
        d.line([(int(s * x), int(s * .42)), (int(s * x), int(s * .84))], fill=0, width=max(1, w // 2))


def draw_lock(d, s):
    w = _w(s, .11)
    d.arc(P(s, .27, .04, .73, .58), 180, 360, fill=255, width=w)
    d.rectangle([int(s * .27), int(s * .30), int(s * .27) + w, int(s * .46)], fill=255)
    d.rectangle([int(s * .73) - w, int(s * .30), int(s * .73), int(s * .46)], fill=255)
    d.rounded_rectangle(P(s, .14, .42, .86, .96), radius=int(s * .08), fill=255)
    d.ellipse(P(s, .43, .56, .57, .70), fill=0)
    d.rectangle(P(s, .47, .64, .53, .84), fill=0)


def draw_scale(d, s):
    w = _w(s)
    d.rounded_rectangle(P(s, .10, .08, .90, .20), radius=int(s * .04), fill=255)
    d.rectangle(P(s, .45, .20, .55, .36), fill=255)
    d.rounded_rectangle(P(s, .08, .36, .92, .94), radius=int(s * .10), outline=255, width=w)
    d.ellipse(P(s, .32, .46, .68, .82), outline=255, width=w)
    d.line([(int(s * .50), int(s * .64)), (int(s * .60), int(s * .52))], fill=255, width=w)


def draw_sliders(d, s):
    w = _w(s)
    r = int(s * .11)
    for y, kx in ((.20, .32), (.50, .68), (.80, .44)):
        d.line([(int(s * .06), int(s * y)), (int(s * .94), int(s * y))], fill=255, width=w)
        d.ellipse([int(s * kx) - r, int(s * y) - r, int(s * kx) + r, int(s * y) + r], fill=255)


def draw_grid(d, s):
    g, a, b = int(s * .12), int(s * .08), int(s * .92)
    m = (a + b) // 2
    for x0, x1 in ((a, m - g // 2), (m + g // 2, b)):
        for y0, y1 in ((a, m - g // 2), (m + g // 2, b)):
            d.rounded_rectangle([x0, y0, x1, y1], radius=int(s * .06), fill=255)


def draw_sun(d, s):
    c, r, w = s / 2, s * .19, _w(s, .085)
    d.ellipse([c - r, c - r, c + r, c + r], fill=255)
    for k in range(8):
        a = k * math.pi / 4
        d.line([(c + math.cos(a) * s * .31, c + math.sin(a) * s * .31),
                (c + math.cos(a) * s * .46, c + math.sin(a) * s * .46)], fill=255, width=w)


def draw_doc(d, s):
    w = _w(s)
    d.rounded_rectangle(P(s, .16, .04, .84, .96), radius=int(s * .07), outline=255, width=w)
    for y in (.30, .50, .70):
        d.line([(int(s * .32), int(s * y)), (int(s * .68), int(s * y))], fill=255, width=w)


def draw_clock(d, s):
    w = _w(s)
    d.ellipse(P(s, .05, .05, .95, .95), outline=255, width=w)
    d.line([(s // 2, int(s * .22)), (s // 2, s // 2)], fill=255, width=w)
    d.line([(s // 2, s // 2), (int(s * .70), int(s * .64))], fill=255, width=w)


def draw_list(d, s):
    w = _w(s, .10)
    r = int(s * .075)
    for y in (.18, .50, .82):
        cx = int(s * .14)
        d.ellipse([cx - r, int(s * y) - r, cx + r, int(s * y) + r], fill=255)
        d.line([(int(s * .34), int(s * y)), (int(s * .94), int(s * y))], fill=255, width=w)


def draw_wrench(d, s):
    w = int(s * .17)
    d.line([(int(s * .20), int(s * .80)), (int(s * .58), int(s * .42))], fill=255, width=w)
    d.ellipse([int(s * .20) - w // 2, int(s * .80) - w // 2, int(s * .20) + w // 2, int(s * .80) + w // 2], fill=255)
    r, cx, cy = int(s * .25), int(s * .66), int(s * .34)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    d.polygon([(cx, cy), (cx + int(s * .34), cy - int(s * .08)), (cx + int(s * .08), cy - int(s * .34))], fill=0)


def draw_user(d, s):
    d.ellipse(P(s, .30, .04, .70, .44), fill=255)
    d.pieslice(P(s, .08, .52, .92, 1.36), 180, 360, fill=255)


def draw_logout(d, s):
    w = _w(s)
    d.line([(int(s * .46), int(s * .08)), (int(s * .08), int(s * .08)), (int(s * .08), int(s * .92)),
            (int(s * .46), int(s * .92))], fill=255, width=w, joint="curve")
    d.line([(int(s * .32), s // 2), (int(s * .88), s // 2)], fill=255, width=w)
    d.line([(int(s * .66), int(s * .28)), (int(s * .90), s // 2), (int(s * .66), int(s * .72))],
           fill=255, width=w, joint="curve")


def draw_play(d, s):
    d.polygon([(int(s * .22), int(s * .10)), (int(s * .86), s // 2), (int(s * .22), int(s * .90))], fill=255)


def draw_check(d, s):
    w = int(s * .15)
    d.line([(int(s * .10), int(s * .52)), (int(s * .38), int(s * .80)), (int(s * .90), int(s * .22))],
           fill=255, width=w, joint="curve")


def draw_stop(d, s):
    d.rounded_rectangle(P(s, .14, .14, .86, .86), radius=int(s * .08), fill=255)


def draw_compare(d, s):
    w = _w(s)
    d.rounded_rectangle(P(s, .04, .14, .44, .86), radius=int(s * .05), outline=255, width=w)
    d.rounded_rectangle(P(s, .56, .14, .96, .86), radius=int(s * .05), outline=255, width=w)
    d.line([(int(s * .50), int(s * .02)), (int(s * .50), int(s * .98))], fill=255, width=_w(s, .05))


def draw_folder(d, s):
    w = _w(s)
    d.polygon([(int(s * .06), int(s * .20)), (int(s * .38), int(s * .20)), (int(s * .46), int(s * .30)),
               (int(s * .94), int(s * .30)), (int(s * .94), int(s * .86)), (int(s * .06), int(s * .86))],
              outline=255, width=w)


def draw_up(d, s):
    w = int(s * .14)
    d.line([(int(s * .14), int(s * .66)), (s // 2, int(s * .30)), (int(s * .86), int(s * .66))],
           fill=255, width=w, joint="curve")


def draw_down(d, s):
    w = int(s * .14)
    d.line([(int(s * .14), int(s * .34)), (s // 2, int(s * .70)), (int(s * .86), int(s * .34))],
           fill=255, width=w, joint="curve")


def draw_home(d, s):
    w = _w(s)
    d.line([(int(s * .06), int(s * .50)), (s // 2, int(s * .10)), (int(s * .94), int(s * .50))],
           fill=255, width=w, joint="curve")
    d.rectangle(P(s, .18, .44, .82, .92), outline=255, width=w)
    d.rectangle(P(s, .42, .62, .58, .92), fill=255)


def draw_warn(d, s):
    d.polygon([(s // 2, int(s * .04)), (int(s * .98), int(s * .94)), (int(s * .02), int(s * .94))], fill=255)
    d.rectangle(P(s, .45, .34, .55, .66), fill=0)
    d.ellipse(P(s, .44, .73, .56, .85), fill=0)


def draw_info(d, s):
    d.ellipse(P(s, .02, .02, .98, .98), fill=255)
    d.ellipse(P(s, .43, .17, .57, .31), fill=0)
    d.rectangle(P(s, .44, .40, .56, .82), fill=0)


def draw_refresh(d, s):
    w = _w(s, .11)
    c, r = s / 2, s * .38
    d.arc([c - r, c - r, c + r, c + r], 50, 330, fill=255, width=w)
    a = math.radians(330)
    px, py = c + math.cos(a) * (r - w / 2), c + math.sin(a) * (r - w / 2)
    t = math.radians(330 + 90)                       # hướng tiếp tuyến (chiều kim đồng hồ)
    tip = (px + math.cos(t) * s * .26, py + math.sin(t) * s * .26)
    d.polygon([(px + math.cos(a) * s * .20, py + math.sin(a) * s * .20),
               (px - math.cos(a) * s * .20, py - math.sin(a) * s * .20), tip], fill=255)
