# -*- coding: utf-8 -*-
"""L45 (06/10/2026): ghi lại mốc thu_vien_AP4E (L45) — bản gốc ghi_moc_l42.py; mốc sau khi dựng đợt D (ui_g4d.py) và E (ui_g4e.py). Bộ gác mở thêm khoá project
SaveScrDelayTime (ĐNTĐ-64) + trường thay_muc (CAN-03 thay MOD-07b); ui_macro28 thêm đặc tả C5-nen-L42 (đèn cân 24 kg, ĐNTĐ-61).
Danh sách = thu_vien_AP4C + công cụ đợt D, E. Chạy lại được (ghi đè mốc AP4E).
    python ghi_moc_l45.py"""
import hashlib
import json
import os

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'trang-thai.json')
THEM = ('../../_script/ui_g4d.py', '../../_script/ui_g4e.py', 'thu-nghiem/AP4/kiem_d.py', 'thu-nghiem/AP4/kiem_e.py',
        'thu-nghiem/AP4/thi_nghiem_ngay_53.py', 'thu-nghiem/AP4/kiem_l45.py', 'thu-nghiem/AP4/nap_panel.py',
        'thu-nghiem/AP4/kiem_panel.py', 'thu-nghiem/AP4/soak_panel.py', 'thu-nghiem/AP4/quay_clip.py')
GHI_CHU = ('Sau L45 (15 dong canh bao FW-01, chot 401..414+417, luat canh_bao_chot mo rong dong_moi / ma_chot; test_v28 don-vi 300/300; HMIApp kiem_l45 10/10, kiem_e 23/23; cong cu nap + kiem panel that). Truoc do: Sau L42 (dot D: hop 8/11/16/17/18/20, man 14, 15; dot E: man 1, 30, 2 macro can, bao ve man hinh 30 phut, o canh bao tren dai trang '
           'thai): ban AP4D bo gac 0/0/0 + HMIApp 24/24; ban AP4E bo gac 0/0/0 + HMIApp 23/23; test_v28 don-vi 294/294 (8 ca L42: SCR-01, CAN-03). '
           'Doi tiep phai co lenh va ghi moc moi')


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main():
    st = json.load(open(F, encoding='utf-8'))
    mg = st['moc_goc']
    ds = [f for f in mg['thu_vien_AP4C'] if not f.startswith('_')]
    ds += [f for f in THEM if f not in ds]
    moc = {'_ghi_chu': GHI_CHU}
    for f in ds:
        moc[f] = h16(os.path.join(HS, f))
    mg['thu_vien_AP4E'] = moc
    json.dump(st, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for f, h in moc.items():
        if not f.startswith('_'):
            print('%-46s %s' % (f, h))


if __name__ == '__main__':
    main()
