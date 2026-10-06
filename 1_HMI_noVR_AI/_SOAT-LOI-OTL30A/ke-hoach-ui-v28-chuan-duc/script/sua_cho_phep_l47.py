# -*- coding: utf-8 -*-
"""L47 (06/10/2026 đêm): đợt G theo bản chấm UI/UX AP4F — chủ máy chọn mục 1, 4, 5, 6, 7a, 7b. Mọi thay đổi là phần tử HIỂN THỊ
(không qua mục them_phan_tu) trừ một cờ hiển thị trong macro đồng hồ:
  · den_dang_mo    NAV-L47: đèn đọc $940.0 trùng hộp mục Cài đặt không tính là che nút (ui_guard2._den_dang_mo)
  · macro DH-L47   nối cuối macro đồng hồ: $940 = 1 khi W40022 (màn đang mở) ∈ {1, 5, 9, 24, 25, 30} — đèn mục Cài đặt đang mở
                   trên dock ($941 ô tạm để $940 đổi một lần mỗi lượt)
Sao lưu bản trước vào luu-tru/truoc-L47/ (một lần). Chạy lại được.
    python sua_cho_phep_l47.py"""
import json
import os
import shutil

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'thiet-ke', 'cho-phep-doi-chuc-nang.json')
BK = os.path.join(HS, 'luu-tru', 'truoc-L47')
GHI_CHU = '; AP4 L47 06/10/2026 (dot G: cham diem UI/UX - co $940 muc Cai dat dang mo)'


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
    dat(d['macro'], {'ma': 'DH-L47', 'yeu_cau': 'L47 (bao-cao/AP4F_cham-diem-UIUX.md muc 2.4; skill nav-state-active)', 'goi': 'AP4',
                     'noi': 'Application.ClockMacroLen', 'luat': {'chi_noi_cuoi': True, 'duoc_ghi': ['$940', '$941']},
                     'ly_do': 'co hien thi $940 = 1 khi man dang mo la man cai dat (W40022 = 1, 5, 9, 24, 25, 30): den "Cai dat dang mo" '
                              'tren dock moi man chinh (man cai dat la man phu, dock la cua man nen); $941 o tam'})
    d['den_dang_mo'] = [{'ma': 'NAV-L47', 'yeu_cau': 'L47 muc 2.4', 'goi': 'AP4', 'bit': '$940.0',
                         'ly_do': 'den "muc Cai dat dang mo" trung hop nut Cai dat cua dock (moi man chinh): tat thi khong ve gi, bat thi '
                                  've mat dang mo (nen toi, icon trang) nhu muc Ho so / Canh bao; den khong nhan cham - nut duoi van bam duoc'}]
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('DH-L47: duoc_ghi $940, $941 · den_dang_mo $940.0')


if __name__ == '__main__':
    main()
