# -*- coding: utf-8 -*-
"""L48 (07/10/2026): ghi mốc thu_vien_AP4H — sau đợt H (ui_g4h.py: gộp bản thử xưởng T-B6 … T-B9 + Lua sửa pcall = T-B10).
Bộ gác thêm luật muc_cau_hinh ([History] / [LuaData] = đúng khối của bản thử ghim mã băm) và sửa điều kiện xoá chỉ nhận mục
doi_phan_tu của gói đang kiểm. Danh sách = thu_vien_AP4G + công cụ đợt H. Chạy lại được (ghi đè mốc AP4H). B0 chọn AP4H trước.
    python ghi_moc_l48.py <don-vi> <hmiapp>"""
import hashlib
import json
import os
import sys

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'trang-thai.json')
FW = 'F:/Project/100_OTL_06ALS - CMS - Cacao'
THEM = ('../../_script/ui_g4h.py', 'thu-nghiem/AP4/kiem_h.py', 'thu-nghiem/AP4/lua_ghi_me_usb.lua', 'script/sua_cho_phep_l48.py')
GHI_CHU = ('Sau L48 (dot H: gop ban thu xuong 07/10 - bo khoa B6 14 nut + xoa 16 den khoa B6, bo ghi 1 theo $942.0 / 9 s, truc 0-400, '
           'RoR max man 2, macro dong ho $600..$626, bo ghi 2 USB, Lua the nho; Lua sua pcall = T-B10): ban AP4H bo gac 0/0/0 (goi AP4b); '
           'test_v28 don-vi %s; HMIApp kiem_h %s (ca pha T-B9 bat Lua chet). T-B10 / AP4H CHUA nap panel that. Doi tiep phai co lenh va ghi moc moi')


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main(don_vi, hmiapp):
    st = json.load(open(F, encoding='utf-8'))
    mg = st['moc_goc']
    ds = [f for f in mg['thu_vien_AP4G'] if not f.startswith('_')]
    ds += [f for f in THEM if f not in ds]
    moc = {'_ghi_chu': GHI_CHU % (don_vi, hmiapp)}
    for f in ds:
        moc[f] = h16(os.path.join(HS, f))
    mg['thu_vien_AP4H'] = moc
    # firmware: 4 file sửa ở xưởng 07/10 (bíp ghi Drum, setTrendSample W40058, TREND_PRECHARGE_BAND 300, roastMarkTask) — chủ máy cho
    # commit 51eba14; bản AP4H đọc W40044…49 / W40058 của chính bản này
    fw = mg['firmware']
    for f in ('include/Modbus_Master.h', 'include/Program.h', 'include/Define.h', 'include/Config.h'):
        fw['file_da_doc_sha256_16'][f] = h16(os.path.join(FW, f))
    fw['_ghi_chu_L48'] = 'L48 07/10/2026: ghi lai 4 file theo commit firmware 51eba14 (sua xuong 07/10, board da chay me that 0 loi)'
    json.dump(st, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for f, h in moc.items():
        if not f.startswith('_'):
            print('%-46s %s' % (f, h))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(*(sys.argv[1:3] if len(sys.argv) > 2 else ('?', '?')))
