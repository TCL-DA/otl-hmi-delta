# -*- coding: utf-8 -*-
"""Rev 3 - sua bo sung lan 2: cac chu con sot theo cach noi Rev 2 (header, G5, 22 man, ho so Codex 01-03)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rev3_lib import Doc

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

k = Doc(os.path.join(HS, 'KE-HOACH-v28.md'))
k.thay_chuoi('một họ icon, một thang chữ, một lưới cho cả 22 màn', 'một họ icon, một thang chữ, một lưới cho mọi màn')
k.thay_chuoi('| Rủi ro F1 | Đo ở G5 | T |', '| Rủi ro F1 | Đo ở G0-P (nếu có lệnh) và G5 | T |')
k.thay_chuoi('Huy hiệu số cảnh báo đang có trên header/điều hướng.', 'Huy hiệu số cảnh báo đang có trên dải trạng thái/điều hướng.')
k.thay_chuoi('| `header` | `#23272C` | Dải đầu trang |', '| `header` | `#23272C` | Nền dải trạng thái và tiêu đề màn |')
k.luu()

h = Doc(os.path.join(HS, '00_HO-SO-CHUAN-BI.md'))
h.thay_chuoi('Hiện đúng tên trên header', 'Hiện đúng tên ở chỗ hiển thị người dùng')
h.thay_chuoi('Chỉ tham khảo; số thật đo ở G5', 'Chỉ tham khảo; số thật đo ở G0-P/G5')
h.thay_chuoi('không đè header/nút', 'không đè dải trạng thái/nút')
h.thay_chuoi('v26, hồ sơ Codex 01–03.', 'v26, hồ sơ Codex 01–04.')
h.thay_chuoi('quét cả 22 màn; dựng lại', 'quét mọi màn; dựng lại')
h.thay_chuoi('quét cả 22 màn → thêm chốt', 'quét mọi màn → thêm chốt')
h.thay_chuoi('(cổng G0b) — Rev 2', '(cổng G0b) — Rev 2, mở rộng ở Rev 3')
h.luu()
