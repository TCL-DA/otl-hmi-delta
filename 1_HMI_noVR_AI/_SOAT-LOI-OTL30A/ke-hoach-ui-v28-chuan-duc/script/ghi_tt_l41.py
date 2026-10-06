# -*- coding: utf-8 -*-
"""L41 (06/10/2026): lưu chỗ dừng đợt C — chủ máy bảo dừng, mở session mới."""
import json
import os

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'trang-thai.json')
d = json.load(open(F, encoding='utf-8'))
b = d['ap4_be_thi_cong_06_10']
b['dot_c_l41'] = {
    'trang_thai': 'DANG DUNG DOT C - CHUA CO BAN AP4C DUNG XONG (dung giua chung theo lenh chu may)',
    'da_lam': [
        'script/sua_cho_phep_l41.py DA CHAY: C-TAB-01 (tab = ban sao 5:24 goto 21/10/22/23), C-NK-01 (10:2 -> man 9) + C-NK-01b (21), '
        'C-DT-01 (do thi man 21 = ban sao 2:77 bo con tro CUR-01), C-CB-01 (11.1 lich su = ban sao 1:32), C-CB-02 (11.2 dang co nhap tu '
        'Alarm function - EN.dpa man 8 #22 nhu T-ALM2 AP0), C-TT-01 (xoa 23:1 9.5, dieu kien = bang chung thu-nghiem/AP4/C-TT-01_9.5.json '
        'do ui_g4c.bang_chung_tt ghi), TT-AP4C (man 10, 23), MP-01 + man 10, C-MAN-01 khac = kich thuoc man phu, NAV-01/02/03 them '
        'CLOSESUBSCREEN 21, NAV-03/DOCK-04 them man 22, VH-01 them 10/21; nhan GoTo:21/10/22/9/23. Ban truoc o luu-tru/truoc-L41/',
        '_script/ui_g4c.py: them phan dung dot C (dot_c, chuoi_c, dung_c, gac_c, bang_chung_tt, dong_chot, MACRO_CHOT); '
        'man 23 = tab Canh bao (mockup 06), man 22 = tab Thao tac (9.5 chep theo man), man 10 = Bang so, man 21 = Do thi',
    ],
    'cho_dung': 'lan chay "python ui_g4c.py dung" thu 2 loi o o_tab: nhan "So lieu\\r\\nme" rong 96 > 86 px -> DA DOI thanh "So lieu me" '
                '(mot dong), CHUA chay lai. Log: thu-nghiem/AP4/dung_C.log',
    'viec_ke': [
        'chay lai: cd _script; python ui_g4c.py dung (dung + bang chung C-TT-01 + bo gac). Loi tiep theo thi sua trong ui_g4c',
        'bo gac phai 0/0/0; neu lech khoa (vd 2:77 con khoa AP3 khac CUR-01, kich thuoc man 21) thi khai dung muc trong sua_cho_phep_l41.py roi chay lai',
        'bien dich DIAScreen + cham HMIApp: tab 10<->21, 23<->22, 23->10 (tu man nen mo man phu - CHUA kiem), Truoc -> 9, Van hanh -> 2, '
        'nut dieu huong man nen dong 21; ma 410 -> dong CHO XAC NHAN + so $990, cham Xac nhan -> 0; tieng Viet (11.2 mot ngon ngu: tieu de cot VI co the trong)',
        'soi anh 4 man EN/VI; ghi moc thu vien moi (ui_g4c doi ma bam -> B0 lech den khi ghi moc), bao cao §9, commit; roi dot D, E',
    ],
    'luu_y': 'ui_g4c.py va 2 json cho phep da doi -> B0 dau phien se bao LECH ui_g4c.py + cho-phep + nhan-chuc-nang: la do L41, chua ghi moc',
}
json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ghi dot_c_l41')
