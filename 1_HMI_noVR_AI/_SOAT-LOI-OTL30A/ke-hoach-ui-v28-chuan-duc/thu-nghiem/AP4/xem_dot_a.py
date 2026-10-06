# -*- coding: utf-8 -*-
"""Soi nhanh bản AP4A trên HMIApp: mở từng màn phụ đợt A (emu_screen), chụp EN / VI lúc rảnh và lúc B2 = 1; ghép tờ để soi bằng mắt.
    python xem_dot_a.py"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(HERE)
MCP = 'F:/Project/112_Quanly/mcp-dpa'
for p_ in (MCP + '/emu', MCP, TN):
    sys.path.insert(0, p_)
import t_exact  # noqa: E402
import chay_T as C  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

DUNG = json.load(open(HERE + '/dung_AP4A.json', encoding='utf-8'))
RA = HERE + '/xem-A'
MAN = ('5', '24', '25', '9', '30')


def main():
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(DUNG['ban'])
    print('dich:', {k_: b.get(k_) for k_ in ('build', 'sap_khi_dong', 'canh_bao_kho_anh', 'loi')})
    if not b.get('build'):
        return
    C.bat(b['build'])
    anh = []
    try:
        C.man(2, 2.5)
        for a, v in (('$M1', 30), ('$M2', 40), ('$M3', 60), ('$M4', 30), ('$M5', 30), ('$M31', 20), ('$M10', 2), ('$M8', 45), ('$M9', 20),
                     ('$M7', 180), ('$M27', 60), ('$M30', 2), ('$M19', 120), ('$M26', 5), ('$M28', 100), ('$M6', 4096), ('$M24', 250),
                     ('$M25', 4097), ('$M12', 1), ('$M13', 38400), ('$M11', 2), ('$M37', 1), ('$M49', -200), ('$M50', 200), ('$M53', 1),
                     ('$M44', 20)):
            C.ghi(a, v)
        for lg in (0, 1):
            C.ghi('W40057', lg)
            time.sleep(2.0)
            for b2 in (0, 1):
                C.ghi('B2', b2)
                for s in MAN:
                    C.man(int(s), 1.8)
                    ten = 'm%s_%s_B2-%d' % (s, 'vi' if lg else 'en', b2)
                    C.chup(RA, ten)
                    anh.append(ten)
                    print(ten, 'W40022 =', C.doc('W40022')[0])
                C.man(2, 1.0)
    finally:
        C.tat()
    for lg in ('en', 'vi'):
        for b2 in (0, 1):
            ds = [x for x in anh if ('_%s_B2-%d' % (lg, b2)) in x]
            t = Image.new('RGB', (2048, 1800), (40, 40, 40))
            d = ImageDraw.Draw(t)
            for i, x in enumerate(ds):
                t.paste(Image.open('%s/%s.png' % (RA, x)).convert('RGB'), ((i % 2) * 1024, (i // 2) * 600))
                d.text(((i % 2) * 1024 + 4, (i // 2) * 600 + 2), x, fill=(255, 0, 255))
            t.save('%s/to_%s_B2-%d.png' % (RA, lg, b2))


if __name__ == '__main__':
    main()
