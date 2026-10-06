# -*- coding: utf-8 -*-
"""L42 (06/10/2026, chủ máy trả lời 4 câu sau đợt C): ĐNTĐ-66 — bảng cảnh báo "Đang có" (11.2, màn 23) bỏ cột STT, cột thời điểm chỉ giờ,
rộng 90 px -> cột Nội dung rộng thêm cho dòng tiếng Việt dài. (Tiêu đề cột tiếng Việt là khoá chỉ-hiển-thị — không cần mục.)
Sao lưu bản trước vào luu-tru/truoc-L42/ (một lần). Chạy lại được.
    python sua_cho_phep_l42.py"""
import json
import os
import shutil

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'thiet-ke', 'cho-phep-doi-chuc-nang.json')
BK = os.path.join(HS, 'luu-tru', 'truoc-L42')
GHI_CHU = '; AP4 L42 06/10/2026 (DNTD-66: cot bang canh bao dang co)'


def main():
    os.makedirs(BK, exist_ok=True)
    if not os.path.exists(os.path.join(BK, os.path.basename(F))):
        shutil.copy2(F, BK)
    d = json.load(open(F, encoding='utf-8'))
    if GHI_CHU not in d['ban']:
        d['ban'] += GHI_CHU
    m = [x for x in d['them_phan_tu'] if x['ma'] == 'C-CB-02'][0]
    m['khac'] = {'EnableCol1': ['0'], 'TimeFmt': ['1'], 'ColWidth2': ['150']}
    m['yeu_cau'] = 'L39 (PH-103); mockup 06; T-ALM2 (AP0); DNTD-66 (L42)'
    m['ly_do'] = ('bang "Dang co" = bang 11.2 nhap tu vi du Delta (v26 khong co 11.2) — cach da dat o T-ALM2 (AP0, HMIApp) · DNTD-66 (L42): '
                  'bo cot STT, gio HH:MM, cot thoi diem 150 px (11.2 luon hien ngay tren HMIApp) de cot Noi dung rong cho dong tieng Viet')
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('C-CB-02 khac =', m['khac'])


if __name__ == '__main__':
    main()
