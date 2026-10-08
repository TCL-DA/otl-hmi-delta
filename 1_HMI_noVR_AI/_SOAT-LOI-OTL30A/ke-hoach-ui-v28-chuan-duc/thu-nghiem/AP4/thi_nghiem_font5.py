# -*- coding: utf-8 -*-
"""08/10/2026 — T-FONT5: chủ máy "kiểm tra kỹ lại font chữ trong toàn bộ giao diện, tôi thấy bị méo mó và chưa đẹp, nâng cấp lại".
Soát bản R0: 1961 chuỗi Arial, 35 chuỗi Arial Narrow (tiêu đề màn cỡ 24 đậm, nhãn dock 'Afterburner'…) -> Narrow là chữ bị bóp.
Bản thử: thay MỌI khoá font Arial / Arial Narrow bằng FONT (font hệ thống, đủ dấu Việt, DIAScreen tự đóng gói TTF — T-FONT),
giữ nguyên cỡ để xem trên panel thật chữ có đẹp hơn và chỗ nào tràn. CHỈ ĐỂ THỬ — bản phát hành làm qua bộ dựng (Kit đo chữ).
    python thi_nghiem_font5.py <ban_nguon.dpa> [font]"""
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402

FONT = sys.argv[2] if len(sys.argv) > 2 else 'Noto Sans'
KHOA = rb'(?:FontName\d|KPFontName[\d\-]+|UnitFontName\d|ElementFontName|MultiLangFontName|TitleFontName\d*|ScaleFontName\d*)'


def main(src):
    kit = K.Kit28(src=src, kiem_nguon=False)
    kit.flush()
    dem = {}

    def thay(m):
        dem[m.group(2)] = dem.get(m.group(2), 0) + 1
        return m.group(1) + b'=' + FONT.encode() + b'\r\n'
    kit.ini = re.sub(rb'(\r\n' + KHOA + rb')=(Arial Narrow|Arial)\r\n', thay, bytes(kit.ini))
    kit.ini = re.sub(rb'(\r\n' + KHOA + rb')=(Arial Narrow|Arial)\r\n', thay, kit.ini)      # khoá liền nhau (khớp chồng)
    print('đã thay:', {k.decode(): v for k, v in dem.items()})
    ten = FONT.replace(' ', '')
    o, h = kit.save(HERE + '/nap/T-FONT5-%s.dpa' % ten)
    print(o, h)


if __name__ == '__main__':
    main(sys.argv[1])
