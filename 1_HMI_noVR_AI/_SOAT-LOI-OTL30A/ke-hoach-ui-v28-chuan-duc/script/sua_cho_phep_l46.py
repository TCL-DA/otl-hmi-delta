# -*- coding: utf-8 -*-
"""L46 (06/10/2026, chủ máy: "sửa luôn theo hướng đó"): đo trên PANEL THẬT — đèn / khoá liên động đọc coil {Link2}1@Bn do MACRO HMI
ghi luôn ra 0 (khoá START, chế độ, gas, xoá, nhiệt nạp không khoá). Đợt F (ui_g4f) cho mỗi cờ HMI một ô gương nội bộ $9(20+n),
phần tử đọc '$9(20+n).0'. Khai:
  · co_noi_bo L46-CO   cặp Bn -> $9(20+n).0 (chỉ đúng cặp; khoá đọc cờ InterLockVar / ReadVar / VisibleVar — ui_guard2._bang)
  · macro NEN-L46      thay CAN-03: như CAN-03 + được ghi các ô gương, đặc tả C5-nen-L46 (ô gương = cờ gốc ở MỌI tổ hợp)
  · macro DH-L46       macro đồng hồ nối cuối $928 / $930 / $931 (gương B8 / B10 / B11)
Sao lưu bản trước vào luu-tru/truoc-L46/ (một lần). Chạy lại được.
    python sua_cho_phep_l46.py"""
import json
import os
import shutil

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'thiet-ke', 'cho-phep-doi-chuc-nang.json')
BK = os.path.join(HS, 'luu-tru', 'truoc-L46')
GHI_CHU = '; AP4 L46 06/10/2026 (dot F: co HMI coil Link2 -> o guong noi bo $920..$939)'
CO_HMI = (3, 4, 5, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19)    # = ui_macro28.CO_HMI_L46
GUONG = ['$%d' % (920 + n) for n in CO_HMI]
LY_DO_DO = ('do panel that (thu-nghiem/AP4/thi_nghiem_coil*.py, kiem_khoa_coil.py, kiem_coil3.py): sau {Link2}1@Bn den / khoa doc vung '
            'board ghi -> co do macro HMI tinh luon = 0, khoa khong khoa; bit noi bo $n.0 chay dung ca an/hien, den, khoa')


def dat(ds, muc):
    for i, m in enumerate(ds):
        if m.get('ma') == muc['ma']:
            ds[i] = muc
            return
    ds.append(muc)


def main():
    os.makedirs(BK, exist_ok=True)
    if not os.path.exists(os.path.join(BK, os.path.basename(F))):
        shutil.copy2(F, BK)
    d = json.load(open(F, encoding='utf-8'))
    if GHI_CHU not in d['ban']:
        d['ban'] += GHI_CHU
    d['co_noi_bo'] = [{'ma': 'L46-CO', 'yeu_cau': 'L46 (chu may duyet "sua luon theo huong do")', 'goi': 'AP4',
                       'cap': {'{Link2}1@B%d' % n: '$%d.0' % (920 + n) for n in CO_HMI},
                       'ly_do': LY_DO_DO + '; moi khoa / den / an-hien doc co HMI Bn doi sang o guong $9(20+n).0 — chi dung cap nay'}]
    can03 = [x for x in d['macro'] if x['ma'] == 'CAN-03'][0]
    l = json.loads(json.dumps(can03['luat']))
    l['duoc_doi'] += [g for g in GUONG if g not in l['duoc_doi']]
    l['dac_ta'] = 'C5-nen-L46'
    dat(d['macro'], {'ma': 'NEN-L46', 'yeu_cau': 'L46 + DNTD-61 (nhu CAN-03)', 'goi': 'AP4', 'noi': 'Application.BackgroundMacroLen',
                     'thay_muc': 'CAN-03', 'luat': l,
                     'ly_do': 'nhu CAN-03 + sau moi BITON / BITOFF co HMI Bn ghi o guong $9(20+n) = 1 / 0; dac ta C5-nen-L46 doi o guong '
                              'ra DUNG gia tri co goc o moi to hop dau vao (ca hai khong ghi cung duoc)'})
    dat(d['macro'], {'ma': 'DH-L46', 'yeu_cau': 'L46', 'goi': 'AP4', 'noi': 'Application.ClockMacroLen',
                     'luat': {'chi_noi_cuoi': True, 'duoc_ghi': ['$928', '$930', '$931']},
                     'ly_do': 'o guong B8 (theo W40023), B10 / B11 (theo $M47) — chep dung tung nhanh IF cua v26 o dau macro dong ho '
                              '(test_v28 don_vi_l46 so hanh vi)'})
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('L46-CO: %d cap · NEN-L46 duoc_doi +%d o guong · DH-L46' % (len(CO_HMI), len(GUONG)))


if __name__ == '__main__':
    main()
