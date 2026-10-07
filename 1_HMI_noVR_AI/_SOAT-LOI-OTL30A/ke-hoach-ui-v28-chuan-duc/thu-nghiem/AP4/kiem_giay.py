# -*- coding: utf-8 -*-
"""L50 (07/10/2026 đêm): ô giây "RoR max" 2:407 — bản AP4I sau I6 (GainValue 0.1 -> 1). Ghi W40044 = 1970 (19.7) và W40045 = 94 / 107 / 999,
chụp hàng RoR max, ghép 3 ảnh phóng to để soi bằng mắt (bài đo L48 chỉ xem vùng có đổi nên lọt lỗi 107 -> "10").
    python kiem_giay.py [ban.dpa]   -> kiem-H/giay/giay_ghep.png"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import kiem_be as KB  # noqa: E402
import ui_g4b as G4B  # noqa: E402
from PIL import Image  # noqa: E402

RA = HERE + '/kiem-H/giay'
HANG = (60, 124, 320, 156)          # hàng "°C  RoR max  x / y  s" màn 2
GIAY = (94, 107, 999)


def main():
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    ban = sys.argv[1] if len(sys.argv) > 1 else G4B.out_cua('I')
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(ban)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    anh = []
    try:
        C.man(2, 2.5)
        C.ghi('W40044', 1970)
        for g in GIAY:
            C.ghi('W40045', g)
            time.sleep(2.0)
            anh.append(C.chup(RA, 'giay_%d' % g).crop(HANG))
    finally:
        C.tat()
    w, h = anh[0].size
    ghep = Image.new('RGB', (w * 3, h * len(anh)), 'white')
    for i, a in enumerate(anh):
        ghep.paste(a.resize((w * 3, h * 1)), (0, h * i))
    ghep = ghep.resize((w * 3, h * 3 * len(anh) // 1))
    ghep.save(RA + '/giay_ghep.png')
    print('ban %s -> %s/giay_ghep.png (W40045 = %s)' % (os.path.basename(ban), RA, GIAY))


if __name__ == '__main__':
    main()
