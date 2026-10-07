# -*- coding: utf-8 -*-
"""L49 (07/10/2026 tối): ghi mốc thu_vien_AP4I — sau bản phát hành AP4I (ui_g4i.py: AP4H + bản thử xưởng T-B11 … T-B14:
mốc trên đồ thị kênh 7, xoá đồ thị giữa mẻ $945.0, tự giãn khung 3 cấp, màu đường theo đồ thị mẫu WinCC). Bộ gác thêm gói AP4c
và muc_cau_hinh lấy mục của gói SAU CÙNG. Danh sách = thu_vien_AP4H + công cụ L49. Chạy lại được (ghi đè mốc AP4I). B0 chọn AP4I trước.
    python ghi_moc_l49.py <don-vi> <hmiapp>"""
import hashlib
import json
import os
import sys

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'trang-thai.json')
FW = 'F:/Project/100_OTL_06ALS - CMS - Cacao'
THEM = ('../../_script/ui_g4i.py', 'thu-nghiem/AP4/kiem_i.py', 'thu-nghiem/AP4/thi_nghiem_b13.py', 'script/sua_cho_phep_l49.py', 'thu-nghiem/AP4/kiem_giay.py')
GHI_CHU = ('Sau L49 (AP4I = AP4H + T-B11..T-B14: vach moc kenh 7 $612, xoa do thi $945.0, tu gian 11,7/17,5/35 phut $944/$946..$949, '
           'mau duong theo do thi mau WinCC, GridNumber 8; L50 o giay RoR max 2:407 GainValue 0.1 -> 1): ban AP4I bo gac 0/0/0 (goi AP4c); test_v28 don-vi %s; HMIApp kiem_i %s. '
           'AP4I CHUA nap panel that (panel dang chay T-B14). Doi tiep phai co lenh va ghi moc moi')


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main(don_vi, hmiapp):
    st = json.load(open(F, encoding='utf-8'))
    mg = st['moc_goc']
    ds = [f for f in mg['thu_vien_AP4H'] if not f.startswith('_')]
    ds += [f for f in THEM if f not in ds]
    moc = {'_ghi_chu': GHI_CHU % (don_vi, hmiapp)}
    for f in ds:
        moc[f] = h16(os.path.join(HS, f))
    mg['thu_vien_AP4I'] = moc
    # firmware: tắt đồ thị trễ sau Drop (d9b59e7) + MARK_HOLD_MS 15 s (6e33f60) — AP4I đọc vạch mốc theo chính bản này
    fw = mg['firmware']
    for f in ('include/Modbus_Master.h', 'include/Program.h', 'include/Define.h', 'include/Config.h'):
        fw['file_da_doc_sha256_16'][f] = h16(os.path.join(FW, f))
    fw['_ghi_chu_L49'] = 'L49 07/10/2026: ghi lai 4 file theo commit firmware 6e33f60 (trendStopLater + MARK_HOLD_MS 15 s, da nap board ban)'
    json.dump(st, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for f, h in moc.items():
        if not f.startswith('_'):
            print('%-46s %s' % (f, h))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(*(sys.argv[1:3] if len(sys.argv) > 2 else ('?', '?')))
