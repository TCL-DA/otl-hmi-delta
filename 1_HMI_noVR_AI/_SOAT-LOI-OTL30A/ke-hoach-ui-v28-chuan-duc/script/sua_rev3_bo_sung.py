# -*- coding: utf-8 -*-
"""Rev 3 - sua bo sung sau khi chay kiem_rev3.py lan 1:
   (1) P09 thieu R-CUS-B7; (2) D13 cho lui co 40 nhung co 40 chi dat 14,2' o 1,5 m (< 16')."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rev3_lib import Doc

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

k = Doc(os.path.join(HS, 'KE-HOACH-v28.md'))
k.thay_chuoi('| R-FN-01, R-NAV-06, R-SAF-02, R-MOD-02 |', '| R-FN-01, R-NAV-06, R-SAF-02, R-MOD-02, R-CUS-B7 |')
k.thay_chuoi('**BT, ET cỡ 48 đậm** (lùi về 40 nếu lề chữ < 8 px; không dưới 40 — D13)',
             '**BT, ET cỡ 48 đậm**; BT không bao giờ dưới cỡ 46 — ngưỡng 16′ ở 1,5 m (cách xử lý khi số không vừa ô: D13)')
k.thay_chuoi('Phải xác nhận bằng T-FONT; không vừa thì lùi cỡ 40 (D13).',
             'Phải xác nhận bằng T-FONT; không vừa thì nới ô BT và hạ ET xuống cỡ 40, không hạ BT (D13).')
k.thay_chuoi('Cỡ 28 chỉ đạt 9,9′ ở 1,5 m nên loại.',
             'Cỡ 28 chỉ đạt 9,9′ ở 1,5 m nên loại. Cỡ 40 chỉ đạt 14,2′ nên không dùng cho BT; cỡ nhỏ nhất đạt 16′ ở 1,5 m là 46.')
k.thay_chuoi('| 48 đậm; lùi về 40 nếu lề chữ < 8 px; không dưới 40. Đồng hồ mẻ 32 |',
             '| BT, ET cỡ 48 đậm. Nếu "215.0" cỡ 48 không vừa ô với lề 8 px: giữ BT cỡ 48 trong ô rộng hơn và hạ ET xuống cỡ 40 — không hạ BT (cỡ 40 chỉ đạt 14,2′ ở 1,5 m). Đồng hồ mẻ 32 |')
k.luu()

h = Doc(os.path.join(HS, '00_HO-SO-CHUAN-BI.md'))
h.thay_chuoi('| BT/ET cỡ 48 đậm (lùi 40 nếu lề < 8 px); đồng hồ mẻ 32 |',
             '| BT/ET cỡ 48 đậm; không vừa ô thì nới ô BT và hạ ET xuống 40, không hạ BT; đồng hồ mẻ 32 |')
h.luu()

s = Doc(os.path.join(HS, 'SOAT-KE-HOACH-Rev2.md'))
s.thay_chuoi('BT, ET cỡ **48** đậm. Nếu T-FONT hoặc mockup cho thấy lề chữ dưới 8 px thì lùi về 40; không dưới 40. Đồng hồ mẻ cỡ 32 | EN ISO 9241-303: cỡ 48 cho 17,0′ ở 1,5 m (đạt mức tối thiểu 16′); cỡ 28 chỉ 9,9′ |',
             'BT, ET cỡ **48** đậm. Nếu T-FONT hoặc mockup cho thấy số cỡ 48 không vừa ô với lề 8 px: giữ BT cỡ 48 trong ô rộng hơn và hạ ET xuống cỡ 40 — không hạ BT. Đồng hồ mẻ cỡ 32 | EN ISO 9241-303: ở 1,5 m, cỡ 48 cho 17,0′ (đạt mức tối thiểu 16′); cỡ 40 chỉ 14,2′; cỡ 28 chỉ 9,9′. Cỡ nhỏ nhất đạt ngưỡng là 46 |')
s.luu()
