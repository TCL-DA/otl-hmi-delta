# -*- coding: utf-8 -*-
"""L47 (06/10/2026 đêm): ghi mốc thu_vien_AP4G — sau đợt G (ui_g4g.py: sửa theo bản chấm UI/UX AP4F). Bộ gác thêm
khoá chỉ-hiển-thị wT(Date|Time|Index)Len, mục den_dang_mo (đèn mục đang mở không tính che).
Danh sách = thu_vien_AP4F + công cụ đợt G + công cụ chấm điểm. Chạy lại được (ghi đè mốc AP4G).
    python ghi_moc_l47.py <don-vi> <hmiapp>"""
import hashlib
import json
import os
import sys

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'trang-thai.json')
THEM = ('../../_script/ui_g4g.py', 'thu-nghiem/AP4/kiem_g.py', 'thu-nghiem/AP4/cham_diem_uiux.py', 'thu-nghiem/AP4/cham_diem_soi.py')
GHI_CHU = ('Sau L47 (dot G theo ban cham UI/UX AP4F: o xac nhan 23 phu khi khong co ma, nut xac nhan toi, tieu de cot VI man 10, dong "#" '
           '7 man, icon nut che do / START, "°C" truc Y man 2 / 21, muc Cai dat dang mo $940): ban AP4G bo gac 0/0/0; test_v28 don-vi %s; '
           'HMIApp kiem_g %s + chay lai B, C, D, E, L45, F tren AP4G. CHUA thu tren panel that. Doi tiep phai co lenh va ghi moc moi')


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main(don_vi, hmiapp):
    st = json.load(open(F, encoding='utf-8'))
    mg = st['moc_goc']
    ds = [f for f in mg['thu_vien_AP4F'] if not f.startswith('_')]
    ds += [f for f in THEM if f not in ds]
    moc = {'_ghi_chu': GHI_CHU % (don_vi, hmiapp)}
    for f in ds:
        moc[f] = h16(os.path.join(HS, f))
    mg['thu_vien_AP4G'] = moc
    json.dump(st, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for f, h in moc.items():
        if not f.startswith('_'):
            print('%-46s %s' % (f, h))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(*(sys.argv[1:3] if len(sys.argv) > 2 else ('?', '?')))
