# -*- coding: utf-8 -*-
"""L41 (06/10/2026): ghi lại mốc thu_vien_AP4C sau khi DỰNG đợt C (ui_g4c.dot_c, mục cho phép L41, bài thử kiem_c.py).
Danh sách file = thu_vien_AP4A + công cụ đợt B (ui_g4b.py, kiem_be.py). Chạy lại được (ghi đè mốc AP4C bằng mã băm hiện tại).
    python ghi_moc_l41.py"""
import hashlib
import json
import os

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'trang-thai.json')
THEM = ('../../_script/ui_g4b.py', 'thu-nghiem/AP4/kiem_be.py', '../../_script/ui_g4c.py', 'thu-nghiem/AP4/thi_nghiem_nut_17.py', 'thu-nghiem/AP4/kiem_c.py', 'thu-nghiem/AP4/thi_nghiem_cot_112.py')
GHI_CHU = ('Sau L41 (dung dot C: man 10/21 nhat ky Bang so/Do thi, man 23/22 Canh bao/Thao tac, 12 dong cho xac nhan 276..287, macro '
           'chot ALM-05m, nut 1.7; muc cho phep script/sua_cho_phep_l41.py): ban OTL-30A-AI-1006-v28-AP4C.dpa bo gac 0/0/0, validate dat, '
           'DIAScreen dich duoc, cham HMIApp kiem_c.py 22/22, test_v28 don-vi 286/286. Doi tiep phai co lenh va ghi moc moi')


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
