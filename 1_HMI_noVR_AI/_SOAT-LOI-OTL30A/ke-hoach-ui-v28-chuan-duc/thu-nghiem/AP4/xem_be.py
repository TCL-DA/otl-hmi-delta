# -*- coding: utf-8 -*-
"""Soi nhanh bản AP4 đợt B…E trên HMIApp: dịch, mở từng màn (màn phụ mở ĐÈ lên màn nền như thợ chạm), đổ số liệu mẫu, chụp EN / VI
lúc rảnh và lúc B2 = 1; ghép tờ để soi bằng mắt. Chỉ ĐO, không sửa bản dựng.
    python xem_be.py B          -> thu-nghiem/AP4/xem-B/"""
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

# (màn nền, màn phụ hoặc None, tên)
MAN = {'B': [(6, None, 'm6'), (12, None, 'm12'), (13, None, 'm13'), (6, 19, 'm19')]}


def so_lieu():
    """Số liệu mẫu: ngày giờ 3 hồ sơ, mốc hồ sơ đang nạp, so sánh mẻ (giai đoạn phát triển đang chạy -> Maillard đã có, phát triển có)."""
    for n, (dd, mo, yy, hh, mi, rm, rs) in ((0, (2, 10, 26, 9, 14, 11, 20)), (4, (4, 10, 26, 14, 32, 10, 48)), (12, (3, 10, 26, 8, 5, 12, 2))):
        for j, v in enumerate((dd, mo, yy, hh, mi, rm, rs)):
            C.ghi('W%d' % (40601 + 7 * n + j), v)
    for a, v in (('W40103', 2000), ('W40104', 934), ('W40105', 1), ('W40106', 15), ('W40107', 1600), ('W40108', 4), ('W40109', 41),
                 ('W40110', 1960), ('W40111', 9), ('W40112', 3), ('W40113', 182), ('W40114', 1), ('W40115', 45), ('W40116', 2150),
                 ('W40117', 10), ('W40118', 48), ('W40119', 1), ('W40121', 100), ('W40016', 5), ('W40205', 1), ('$M23', 2000),
                 ('W40074', 4), ('W40075', 35), ('W40077', 9), ('W40078', 5), ('W40080', 1), ('W40081', 20), ('W40068', 10), ('W40069', 25)):
        C.ghi(a, v)


def main():
    dot = sys.argv[1] if len(sys.argv) > 1 else 'B'
    dung = json.load(open(HERE + '/dung_AP4%s.json' % dot, encoding='utf-8'))
    ra = HERE + '/xem-%s' % dot
    os.makedirs(ra, exist_ok=True)
    b = t_exact.dpa_build(dung['ban'])
    print('dich:', {k_: b.get(k_) for k_ in ('build', 'sap_khi_dong', 'canh_bao_kho_anh', 'loi')})
    if not b.get('build'):
        raise SystemExit(1)
    C.bat(b['build'])
    anh = []
    try:
        C.man(2, 2.5)
        so_lieu()
        for lg in (0, 1):
            C.ghi('W40057', lg)
            time.sleep(2.0)
            for b2 in (0, 1):
                C.ghi('B2', b2)
                for nen, phu, ten in MAN[dot]:
                    C.man(nen, 1.8)
                    if phu:
                        C.man(phu, 1.8)
                    t = '%s_%s_B2-%d' % (ten, 'vi' if lg else 'en', b2)
                    C.chup(ra, t)
                    anh.append(t)
                    print(t, 'W40022 =', C.doc('W40022')[0])
                C.man(2, 1.0)
    finally:
        C.tat()
    for lg in ('en', 'vi'):
        for b2 in (0, 1):
            ds = [x for x in anh if ('_%s_B2-%d' % (lg, b2)) in x]
            t = Image.new('RGB', (2048, 600 * ((len(ds) + 1) // 2)), (40, 40, 40))
            d = ImageDraw.Draw(t)
            for i, x in enumerate(ds):
                t.paste(Image.open('%s/%s.png' % (ra, x)).convert('RGB'), ((i % 2) * 1024, (i // 2) * 600))
                d.text(((i % 2) * 1024 + 4, (i // 2) * 600 + 2), x, fill=(255, 0, 255))
            t.save('%s/to_%s_B2-%d.png' % (ra, lg, b2))


if __name__ == '__main__':
    main()
