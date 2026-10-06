# -*- coding: utf-8 -*-
"""L46 (06/10/2026): ghi mốc thu_vien_AP4F — sau đợt F (ui_g4f.py: cờ HMI coil {Link2}1@Bn -> ô gương nội bộ $9(20+n)). Bộ gác thêm
luật co_noi_bo (cặp Bn -> $9(20+n).0), miễn PH-61 cho đèn trong suốt chỉ chữ; ui_macro28 thêm đặc tả C5-nen-L46 (ô gương = cờ gốc).
Danh sách = thu_vien_AP4E + công cụ đợt F + thí nghiệm coil panel thật. Chạy lại được (ghi đè mốc AP4F).
    python ghi_moc_l46.py"""
import hashlib
import json
import os
import sys

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'trang-thai.json')
THEM = ('../../_script/ui_g4f.py', 'thu-nghiem/AP4/kiem_f.py', 'thu-nghiem/AP4/thi_nghiem_coil.py', 'thu-nghiem/AP4/thi_nghiem_coil3.py',
        'thu-nghiem/AP4/kiem_khoa_coil.py', 'thu-nghiem/AP4/kiem_coil3.py')
GHI_CHU = ('Sau L46 (dot F: co HMI B3, B4, B5, B8, B10...B19 -> o guong $923...$939, 57 khoa / den / an-hien doi; chu an/hien theo coil board '
           'B1/B2/B6 dung bang den trong suot): ban AP4F bo gac 0/0/0; test_v28 don-vi %s; HMIApp kiem_f %s + chay lai B, C, D, E, L45 tren AP4F. '
           'CHUA thu tren panel that. Doi tiep phai co lenh va ghi moc moi')


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main(don_vi, hmiapp):
    st = json.load(open(F, encoding='utf-8'))
    mg = st['moc_goc']
    ds = [f for f in mg['thu_vien_AP4E'] if not f.startswith('_')]
    ds += [f for f in THEM if f not in ds]
    moc = {'_ghi_chu': GHI_CHU % (don_vi, hmiapp)}
    for f in ds:
        moc[f] = h16(os.path.join(HS, f))
    mg['thu_vien_AP4F'] = moc
    json.dump(st, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for f, h in moc.items():
        if not f.startswith('_'):
            print('%-46s %s' % (f, h))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(*(sys.argv[1:3] if len(sys.argv) > 2 else ('?', '?')))
