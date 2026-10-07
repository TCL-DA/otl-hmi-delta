# -*- coding: utf-8 -*-
"""Mockup THANH 3 GIAI ĐOẠN trên đầu đồ thị màn 2 (08/10/2026 đêm — việc 5, chờ chủ máy duyệt).
Vẽ PIL đè lên ảnh VNC panel thật (mẻ T-B14 ngày 07/10): giữa mẻ (07:38, đang Maillard) và sau xả.
Toạ độ đo trên chính ảnh: vạch mốc Charge / DE / FCs / Drop ở x ≈ 96 / 352 / 480 / 540 (0 / 399 / 593 / 703 s) -> 0,64 px/s;
đồ thị bắt đầu vẽ ở x = 56 (đoạn trước nạp). Bản đầu đặt thanh y 107…123 thì đè dải 375…400 °C của vùng vẽ -> chuyển xuống dưới trục thời gian y 484…500.
Chỉ vẽ thứ Delta làm được: thanh = 4 Bar Graph chồng nhau (không dời được chữ theo đoạn — AP0), nhãn % đặt cố định
ở hàng chú giải bên phải.
    python ve_thanh_3_giai_doan.py   -> mockup/I-thanh-3gd_giua-me.png, _sau-xa.png, _ghep.png"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ANH = HERE + '/../../thu-nghiem/AP4/panel-G/'
RA = HERE + '/mockup/'
F = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 12)
FB = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 12)

X_CHARGE, PX_S = 96, 0.64
Y0, Y1 = 484, 500                          # dưới trục thời gian: dải trắng y 480…505 (đo ảnh thật), không che số liệu
MAU = {'say': (79, 154, 58), 'mai': (168, 120, 24), 'pt': (122, 75, 38), 'nen': (226, 230, 235)}
CHU_TOI, CHU_SANG = (31, 41, 55), (255, 255, 255)


def tuong_phan(a, b):
    def L(c):
        v = [x / 255 for x in c]
        v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    la, lb = sorted((L(a), L(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def x(t):
    return round(X_CHARGE + t * PX_S)


def ve(nen, t_now, de, fcs, drop):
    im = Image.open(ANH + nen).convert('RGB')
    d = ImageDraw.Draw(im)
    d.rectangle((56, Y0, x(0) - 1, Y1), fill=MAU['nen'])                 # đoạn trước nạp: xám nhạt
    het = drop if drop else t_now
    doan = [('say', 0, de or t_now)]
    if de:
        doan.append(('mai', de, fcs or t_now))
    if fcs:
        doan.append(('pt', fcs, het))
    for k, a, b in doan:
        d.rectangle((x(a), Y0, x(b), Y1), fill=MAU[k])
    # chú giải cố định cạnh hàng chú giải đường (y 131…150), x 676…875
    tong = het
    muc = [('say', 'Sấy', (de or t_now)), ('mai', 'Mai', ((fcs or t_now) - de) if de else 0),
           ('pt', 'PT', (het - fcs) if fcs else 0)]
    xx = 676
    for k, nhan, giay in muc:
        d.rectangle((xx, 136, xx + 9, 145), fill=MAU[k])
        s = '%s %d%%' % (nhan, round(giay * 100 / tong)) if giay else '%s –' % nhan
        d.text((xx + 13, 133), s, font=F, fill=CHU_TOI)
        xx += 67
    return im


def main():
    os.makedirs(RA, exist_ok=True)
    a = ve('b14_t09.png', 458, 399, None, None)
    b = ve('b14_cuoi.png', 703, 399, 593, 703)
    a.save(RA + 'I-thanh-3gd_giua-me.png')
    b.save(RA + 'I-thanh-3gd_sau-xa.png')
    g = Image.new('RGB', (1024, 2 * 520 + 12), 'white')
    g.paste(a.crop((0, 0, 1024, 520)), (0, 0))
    g.paste(b.crop((0, 0, 1024, 520)), (0, 532))
    g.save(RA + 'I-thanh-3gd_ghep.png')
    for k, c in MAU.items():
        print('%-4s tương phản với nền trắng %.2f : 1' % (k, tuong_phan(c, (255, 255, 255))))


if __name__ == '__main__':
    main()
