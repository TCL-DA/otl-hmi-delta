# -*- coding: utf-8 -*-
"""L38: icon khoá B2 trên nút "Xoá toàn bộ" hiện ở màn 6 nhưng không thấy ở 12, 13 trong tờ xem-B. Mở từng màn khi B2 = 1, chụp sau
1 s / 3 s / 6 s; đổi B2 0 -> 1 khi ĐANG ở màn. Chỉ ĐO.   python thi_nghiem_khoa_xoa.py"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(HERE)
MCP = 'F:/Project/112_Quanly/mcp-dpa'
for p_ in (MCP + '/emu', MCP, TN, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script'):
    sys.path.insert(0, p_)
import t_exact  # noqa: E402
import chay_T as C  # noqa: E402
from PIL import Image  # noqa: E402

RA = HERE + '/T-KHOA-XOA'
HOP = (930, 414, 1016, 484)


def main():
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(json.load(open(HERE + '/dung_AP4B.json', encoding='utf-8'))['ban'])
    C.bat(b['build'])
    anh = []
    try:
        C.man(2, 2.5)
        C.ghi('W40057', int(sys.argv[1]) if len(sys.argv) > 1 else 0)       # 0 = EN, 1 = VI
        time.sleep(2.0)
        C.ghi('B2', 1)
        for s in (6, 12, 13):
            C.man(s, 0.2)
            for t in (1, 3, 6):
                time.sleep(t - (0 if t == 1 else (1 if t == 3 else 3)))
                anh.append(('%d mở khi B2=1, %ds' % (s, t), C.chup(RA, 'm%d_%ds' % (s, t))))
            print(s, 'B2 =', C.doc('B2')[0], flush=True)
        for s in (12, 13):
            C.ghi('B2', 0)
            C.man(s, 1.5)
            C.ghi('B2', 1)
            time.sleep(2.0)
            anh.append(('%d B2 0->1 tại màn' % s, C.chup(RA, 'm%d_doi' % s)))
    finally:
        C.tat()
    t = Image.new('RGB', (100 * len(anh), 90), 'white')
    for i, (_n, im) in enumerate(anh):
        t.paste(Image.open('%s/%s.png' % (RA, os.path.splitext(os.path.basename(im))[0]) if isinstance(im, str) else im).crop(HOP) if False else
                (im if not isinstance(im, str) else Image.open(im)).convert('RGB').crop(HOP), (100 * i, 0))
    t.save(RA + '/cat.png')
    print([n for n, _ in anh])


if __name__ == '__main__':
    main()
