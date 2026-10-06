# -*- coding: utf-8 -*-
"""L44: khoanh vùng lỗi "nút màn nền vẽ đè lên màn phụ 10 / 21" trên PANEL THẬT (HMIApp không bị). Ba đường mở màn 10:
  A  màn 2 -> Cài đặt? không: màn 9 (qua thanh dưới Cài đặt -> màn 1 -> ... ) — dùng: Cài đặt (màn 1) -> Thông số cần cấp 2 -> bỏ;
     thay bằng: Cảnh báo (23) -> tab Số liệu mẻ -> 10 -> Đồ thị -> 21 -> Trước -> 9 -> Nhật ký rang -> 10   (nền vẫn là 23)
  B  Vận hành (2) -> Cảnh báo (23) -> Số liệu mẻ -> 10 -> Đồ thị -> 21                                    (nền 23, không qua 22)
  C  Vận hành (2) -> Cảnh báo (23) -> Thao tác (22) -> Số liệu mẻ -> 10 -> Đồ thị -> 21                    (nền 22, như lần lỗi)
Mỗi bước chụp hàng tiêu đề."""
from panel_mk import MK  # noqa: E402  (L47: mật khẩu VNC từ biến môi trường OTL_PANEL_MK)
import os, sys, time, warnings
warnings.filterwarnings('ignore')
from vncdotool import api
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
RA = HERE + '/panel/de-nut'
os.makedirs(RA, exist_ok=True)
c = api.connect('169.254.116.153::5900', password=MK)
ANH = []


def cham(x, y, t=2.5):
    c.mouseMove(x, y)
    c.mousePress(1)
    time.sleep(t)


def chup(ten):
    p = '%s/%s.png' % (RA, ten)
    c.captureScreen(p)
    ANH.append((ten, p))


VE, NAV_CB, TAB_SO, TAB_TT, TAB_DT, TAB_BS, TRUOC = (51, 43), (251, 557), (549, 43), (666, 43), (590, 43), (488, 43), (683, 43)
try:
    for duong, buoc in (('B', [VE, NAV_CB, TAB_SO, TAB_DT]), ('C', [VE, NAV_CB, TAB_TT, TAB_SO, TAB_DT]),
                        ('A', [VE, NAV_CB, TAB_SO, TAB_DT, TRUOC, (414, 330), TAB_DT, TAB_BS])):
        for j, (x, y) in enumerate(buoc):
            cham(x, y)
            chup('%s%d' % (duong, j))
    cham(*VE)
finally:
    c.disconnect()
rows = [Image.open(p).convert('RGB').crop((0, 0, 1024, 86)) for _t, p in ANH]
o = Image.new('RGB', (1024, 86 * len(rows)), 'white')
for i, r in enumerate(rows):
    o.paste(r, (0, 86 * i))
o.save(RA + '/to_tieu_de.png')
print([t for t, _p in ANH])
