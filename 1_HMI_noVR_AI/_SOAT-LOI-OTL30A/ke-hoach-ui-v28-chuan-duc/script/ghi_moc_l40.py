# -*- coding: utf-8 -*-
"""L40 (06/10/2026): ghi mốc thư viện thu_vien_AP4C sau khi mở bộ gác (them_man + canh_bao_chot) và thêm mục cho phép L40.
Danh sách file = thu_vien_AP4A + công cụ đợt B (ui_g4b.py, kiem_be.py). Chạy lại được (ghi đè mốc AP4C bằng mã băm hiện tại).
    python ghi_moc_l40.py"""
import hashlib
import json
import os

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'trang-thai.json')
THEM = ('../../_script/ui_g4b.py', 'thu-nghiem/AP4/kiem_be.py', '../../_script/ui_g4c.py', 'thu-nghiem/AP4/thi_nghiem_nut_17.py')
GHI_CHU = ('Sau L40 (mo bo gac dot C: them_man + canh_bao_chot + nhu_mau (phan tu goc o file vi du Delta, dung ma bam); muc C-MAN-01/02, '
           'ALM-05d, ALM-05b (nut 1.7) + nhan $990 qua script/sua_cho_phep_l40.py; gom ca muc cho phep dot B L38 chua ghi moc): '
           'test_v28 don-vi 286/286 (26 ca L40; CX-02, CX-03 doi ky vong sang luat moi); bo gac tren ban AP4B van 0/0/0; '
           'nut 1.7 tren HMIApp 12/12 (thi_nghiem_nut_17.py). Phan dung / bien-dich / chay cua test_v28 KHONG chay lai o L40 (khong doi Kit). '
           'Doi tiep phai co lenh va ghi moc moi')


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main():
    st = json.load(open(F, encoding='utf-8'))
    mg = st['moc_goc']
    ds = [f for f in mg['thu_vien_AP4A'] if not f.startswith('_')] + list(THEM)
    moc = {'_ghi_chu': GHI_CHU}
    for f in ds:
        moc[f] = h16(os.path.join(HS, f))
    mg['thu_vien_AP4C'] = moc
    json.dump(st, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for f, h in moc.items():
        if not f.startswith('_'):
            print('%-46s %s' % (f, h))


if __name__ == '__main__':
    main()
