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
    dot_d(d)
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('C-CB-02 khac =', m['khac'])
    nhan_d()


def dat(ds, muc):
    for i, m in enumerate(ds):
        if m.get('ma') == muc['ma']:
            ds[i] = muc
            return
    ds.append(muc)


def them_vao(lst, *xs):
    for x in xs:
        if x not in lst:
            lst.append(x)


def dot_d(d):
    """Đợt D (L42 "dựng D rồi E liền"): đúng thiết kế duyệt ĐNTĐ-50…53 (L35–L37)."""
    L_HOP = (150, 180)                                           # L['hop'] (v28_layout)
    dat(d['doi_man'], {'ma': 'HOP-01', 'yeu_cau': 'DNTD-50, DNTD-51 (L35); mockup 05 (G1), D1…D5', 'goi': 'AP4', 'man': ['8', '11', '16', '17', '18', '20'],
                       'khoa': {'Width': '420', 'Height': '240', 'CenterSubScreen': '0', 'SubScreenX': str(L_HOP[0]), 'SubScreenY': str(L_HOP[1])},
                       'ly_do': 'hop xac nhan / thong bao 420 x 240 dat o L[hop] (khong che BT/ET, R-NAV-07), khong nen mo'})
    them_vao([x for x in d['doi_man'] if x['ma'] == 'MP-01'][0]['man'], '14')
    them_vao([x for x in d['them_phan_tu'] if x['ma'] == 'VH-01'][0]['man'], '14')
    dat(d['them_phan_tu'], {'ma': 'VH-03', 'yeu_cau': 'DNTD-52 (L35); mockup D6', 'goi': 'AP4', 'man': ['14'], 'nhu_pt': '5:24',
                            'khac': {'GoToScreenID': ['1']},
                            'ly_do': 'nut "Truoc" man phu 14 = ban sao nut Exit 5:24 chi khac dich: man 1 (noi mo man 14). v26 man 14 chi co nut X he thong'})
    dat(d['doi_phan_tu'], {'ma': 'KHOA-14', 'yeu_cau': 'DNTD-52 (L35), PH-90', 'goi': 'AP4',
                           'pt': ['14:14', '14:15', '14:27', '14:28', '14:17', '14:23'],
                           'khoa': {'InterLockLink': '1', 'InterLockVar': '{Link2}1@B2', 'InterLockLevel': '0', 'InterLockViewMode': '0'},
                           'ly_do': 'PH-90: o $M52 / $M51 khoa B2 nhung 4 nut +/- khong khoa -> dang co me van chinh duoc; khoa ca nut +/- theo B2, '
                                    'an bien cam (o nhap cung an), ly do = dong "Khoa khi dang co me" hien khi B2 = 1'})
    dat(d['xoa_trang_tri'], {'ma': 'TT-AP4D', 'yeu_cau': 'mockup 05 (G1), D1…D7; luat DNTD-21', 'goi': 'AP4',
                             'man': ['8', '11', '16', '17', '18', '20', '14', '15'],
                             'ly_do': 'hop va man 14, 15 dung lai theo mockup: khung, chu, vach, anh logo cua v26 khong con cho'})


def nhan_d():
    fn = os.path.join(HS, 'thiet-ke', 'nhan-chuc-nang.json')
    if not os.path.exists(os.path.join(BK, os.path.basename(fn))):
        shutil.copy2(fn, BK)
    n = json.load(open(fn, encoding='utf-8'))
    for hd, xs in (('{Link2}1@W40152', ('Cancel', 'Huỷ', 'Overwrite', 'Ghi đè', 'OK', 'Đã hiểu')), ('{Link2}1@W40018', ('Delete', 'Xoá')),
                   ('{Link2}1@W40019', ('Delete all', 'Xoá toàn bộ')), ('{Link2}1@W40150', ('Stop tuning', 'Dừng dò')),
                   ('{Link2}1@W40040', ('Start preheat', 'Stop preheat', 'Bắt đầu làm nóng', 'Dừng làm nóng')),
                   ('$777', ('Cancel', 'Huỷ')), ('GoTo:2', ('Touch to log in', 'Chạm để đăng nhập')), ('GoTo:1', ('Back', 'Trước'))):
        them_vao(n['nhan'].setdefault(hd, []), *xs)
    n['ghi_chu_L42'] = 'AP4 dot D (L42): hop 8/11/16/17/18/20, man 14 (lam nong), man 15 (man khoa)'
    json.dump(n, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
