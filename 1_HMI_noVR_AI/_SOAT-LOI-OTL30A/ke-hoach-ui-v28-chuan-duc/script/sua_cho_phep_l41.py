# -*- coding: utf-8 -*-
"""L41 (06/10/2026, "làm tiếp" — dựng đợt C theo quyết định L39 / ĐNTĐ-65): mục cho phép cho màn 10 / 21 (nhật ký rang: tab Bảng số /
Đồ thị) và màn 23 / 22 (Cảnh báo / Thao tác, mockup 06). Chỉ khai đúng phần L39 đã chốt:
  · tab = MÀN riêng (PH-104), chuyển tab bằng bản sao nút Exit 5:24 chỉ khác đích (C-TAB-01)
  · màn 10, 21 là màn phụ 1024 × 514 như màn cài đặt (MP-01), có "Vận hành" (VH-01) và "Trước" về màn 9 (ĐNTĐ-49: 10:2 đổi đích)
  · tab Đồ thị = bản sao chức năng đồ thị 9.1 của màn 2 (2:77 đọc CÙNG bộ đệm 1 với bảng 9.2) — C-DT-01
  · màn 23 = tab Cảnh báo: bảng lịch sử = bản sao 11.1 của màn 1 (1:32), bảng đang có = 11.2 nhập từ ví dụ Delta (cách đã đạt ở
    T-ALM2, AP0) — C-CB-01, C-CB-02; nhật ký thao tác 9.5 chuyển sang màn 22 (tab Thao tác) — C-TT-01, điều kiện máy = tệp bằng
    chứng do ui_g4c ghi sau khi dựng (22:1 cùng vân tay 23:1 của v26)
  · màn 21 là màn phụ mới -> mọi nút điều hướng màn nền phải đóng cả 21 (NAV-01/02/03: thêm CLOSESUBSCREEN 21)
  · thanh dưới của màn 22 = bản sao như màn 23 (NAV-03a…c, DOCK-04a…g thêm màn 22)
Sao lưu bản trước vào luu-tru/truoc-L41/ (một lần). Chạy lại được: mục cùng mã thì thay.
    python sua_cho_phep_l41.py"""
import json
import os
import shutil

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'thiet-ke', 'cho-phep-doi-chuc-nang.json')
FN = os.path.join(HS, 'thiet-ke', 'nhan-chuc-nang.json')
BK = os.path.join(HS, 'luu-tru', 'truoc-L41')
GHI_CHU = '; AP4 dot C L41 06/10/2026 (man 10/21 nhat ky, man 23/22 canh bao / thao tac: C-TAB-01, C-DT-01, C-CB-01/02, C-TT-01, C-NK-01)'
AF = 'C:/ProgramData/Delta Industrial Automation/DIAStudio/DIAScreen 1.8/ScrEditApp/Example/1/Alarm function/Alarm function - EN.dpa'
AF_SHA = 'ae60464b551a5f77'
MP = {'Width': '1024', 'Height': '514', 'CenterSubScreen': '0', 'SubScreenX': '0', 'SubScreenY': '0'}


def dat(ds, muc):
    for i, m in enumerate(ds):
        if m.get('ma') == muc['ma']:
            ds[i] = muc
            return
    ds.append(muc)


def tim(ds, ma):
    m = [x for x in ds if x.get('ma') == ma]
    if len(m) != 1:
        raise SystemExit('không thấy đúng một mục %s' % ma)
    return m[0]


def them_vao(lst, *xs):
    for x in xs:
        if x not in lst:
            lst.append(x)


def main():
    os.makedirs(BK, exist_ok=True)
    for f in (F, FN):
        if not os.path.exists(os.path.join(BK, os.path.basename(f))):
            shutil.copy2(f, BK)
    d = json.load(open(F, encoding='utf-8'))
    if GHI_CHU not in d['ban']:
        d['ban'] += GHI_CHU
    tp, dp, xp = d['them_phan_tu'], d['doi_phan_tu'], d['xoa_phan_tu']
    # ---- màn 21 chép màn 10 SAU khi 10 thành màn phụ 1024 × 514 (MP-01)
    m = tim(d['them_man'], 'C-MAN-01')
    m['khac'] = {k: [v] for k, v in MP.items()}
    m['ly_do'] = ('tab "Do thi" cua so lieu me: man rieng chep tu man 10 (bang 9.2 v26), vi 9.x khong co khoa an/hien (PH-104) · L41: '
                  'kich thuoc man phu nhu MP-01')
    them_vao(tim(d['doi_man'], 'MP-01')['man'], '10')
    # ---- màn phụ mới 21: nút điều hướng màn nền đóng cả 21 (luật macro: thêm sự kiện CLOSESUBSCREEN 21)
    for ma in ('NAV-01', 'NAV-02', 'NAV-03a', 'NAV-03b', 'NAV-03c'):
        x = [y for y in tp + dp if y.get('ma') == ma][0]
        them_vao(x['luat_macro']['BeforeExecMacroLen']['su_kien'], ['CLOSESUBSCREEN', 21])
    for ma in ('NAV-03a', 'NAV-03b', 'NAV-03c') + tuple('DOCK-04' + c for c in 'abcdefg'):
        them_vao(tim(tp, ma)['man'], '22')
    them_vao(tim(tp, 'VH-01')['man'], '10', '21')
    # ---- tab
    dat(tp, {'ma': 'C-TAB-01', 'yeu_cau': 'L39 (DNTD-65, PH-104); mockup 06, C1', 'goi': 'AP4', 'man': ['10', '21', '23', '22'], 'nhu_pt': '5:24',
             'khac': {'GoToScreenID': ['21', '10', '22', '23']},
             'ly_do': 'nut tab (Bang so / Do thi tren 10, 21; Canh bao / So lieu me / Thao tac tren 23, 22) = ban sao nut Exit 5:24 (goto, '
                      'CloseScreen = 1) chi khac dich; tab dang mo la khoi + chu tinh (khong phai nut)'})
    # ---- "Trước" của màn nhật ký về màn 9 (ĐNTĐ-49)
    dat(dp, {'ma': 'C-NK-01', 'yeu_cau': 'DNTD-49 (L35)', 'goi': 'AP4', 'pt': ['10:2'], 'khoa': {'GoToScreenID': '9'},
             'ly_do': 'nut quay lai cua man 10 ve man 9 (noi mo man 10), v26 ve man 5 (PH-93)'})
    dat(tp, {'ma': 'C-NK-01b', 'yeu_cau': 'DNTD-49 (L35)', 'goi': 'AP4', 'man': ['21'], 'nhu_pt': '10:2', 'khac': {'GoToScreenID': ['9']},
             'ly_do': 'nut "Truoc" cua man 21 (tab Do thi) = nut 10:2 chep theo man, cung doi dich ve man 9 nhu C-NK-01'})
    # ---- đồ thị nhật ký
    dat(tp, {'ma': 'C-DT-01', 'yeu_cau': 'L39 (DNTD-65, PH-102); mockup C1', 'goi': 'AP4', 'man': ['21'], 'nhu_pt': '2:77', 'khac': {},
             'ly_do': 'tab Do thi = ban sao chuc nang do thi 9.1 man 2 (ReadBuffer = 1: cung bo dem voi bang 9.2 man 10), bo con tro '
                      'CUR-01 (tra ve dung khoa v26)'})
    # ---- màn 23: hai bảng cảnh báo
    dat(tp, {'ma': 'C-CB-01', 'yeu_cau': 'L39 (PH-103); mockup 06', 'goi': 'AP4', 'man': ['23'], 'nhu_pt': '1:32', 'khac': {},
             'ly_do': 'bang "Lich su" man canh bao = ban sao bang 11.1 man 1 (dai 11.1 man 1 bo o dot E), phong to'})
    dat(tp, {'ma': 'C-CB-02', 'yeu_cau': 'L39 (PH-103); mockup 06; T-ALM2 (AP0)', 'goi': 'AP4', 'man': ['23'],
             'nhu_mau': {'tep': AF, 'sha256_16': AF_SHA, 'man': '8', 'chi_so': 22}, 'khac': {},
             'ly_do': 'bang "Dang co" = bang 11.2 nhap tu vi du Delta (v26 khong co 11.2) — cach da dat o T-ALM2 (AP0, HMIApp)'})
    # ---- 9.5 chuyển từ 23 sang 22
    dat(xp, {'ma': 'C-TT-01', 'yeu_cau': 'L39 (PH-103, PH-104); mockup 06', 'goi': 'AP4', 'pt': ['23:1'],
             'ly_do': 'nhat ky thao tac 9.5 chuyen sang man 22 (tab Thao tac, chep nguyen man 23 — C-MAN-02); man 23 thanh tab Canh bao',
             'dieu_kien': 'man 22 con phan tu 9.5 cung van tay 23:1 cua v26; man 23 co nut tab toi 22',
             'dieu_kien_may': {'bang_chung': {'tep': 'thu-nghiem/AP4/C-TT-01_9.5.json', 'truong': ['ban', 'cach_do', 'so_do']}}})
    # ---- trang trí thuần của màn 10 (khung 10.2 + chữ tĩnh 10.6 của v26)
    dat(d['xoa_trang_tri'], {'ma': 'TT-AP4C', 'yeu_cau': 'mockup C1, 06; luat DNTD-21', 'goi': 'AP4', 'man': ['10', '23'],
                             'ly_do': 'man nhat ky va man canh bao dung lai theo mockup: khung, chu cua v26 khong con cho'})
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # ---- nhãn của các chức năng chuyển màn mới
    n = json.load(open(FN, encoding='utf-8'))
    for hd, xs in (('GoTo:21', ('Chart', 'Đồ thị')), ('GoTo:10', ('Table', 'Bảng số', 'Batch data', 'Số liệu mẻ')),
                   ('GoTo:22', ('Operations', 'Thao tác')), ('GoTo:9', ('Back', 'Trước')), ('GoTo:23', ('Alarms', 'Cảnh báo'))):
        them_vao(n['nhan'].setdefault(hd, []), *xs)
    n['ghi_chu_L41'] = 'AP4 dot C (L41): tab man 10/21 (Bang so / Do thi), man 23/22 (Canh bao / So lieu me / Thao tac), Truoc ve man 9'
    json.dump(n, open(FN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('L41: da khai C-TAB-01, C-NK-01/01b, C-DT-01, C-CB-01/02, C-TT-01, TT-AP4C; MP-01 + 10; NAV + CLOSESUBSCREEN 21; man 22 cho thanh duoi')


if __name__ == '__main__':
    main()
