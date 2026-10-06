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
    m1 = [x for x in d['them_phan_tu'] if x['ma'] == 'C-CB-01'][0]          # L43 (PH-107): bảng Lịch sử ngày DD/MM/YYYY
    m1['khac'] = {'DateFmt': ['1']}
    m1['yeu_cau'] = 'L39 (PH-103); mockup 06; L43 (PH-107)'
    m1['ly_do'] = ('bang "Lich su" man canh bao = ban sao bang 11.1 man 1 (dai 11.1 man 1 bo o dot E), phong to · L43 (PH-107): DateFmt 0 '
                   '(MM/DD/YYYY, "10/06/2026" = 06/10) -> 1 (DD/MM/YYYY, do o thi_nghiem_ngay_53)')
    m['yeu_cau'] = 'L39 (PH-103); mockup 06; T-ALM2 (AP0); DNTD-66 (L42)'
    m['ly_do'] = ('bang "Dang co" = bang 11.2 nhap tu vi du Delta (v26 khong co 11.2) — cach da dat o T-ALM2 (AP0, HMIApp) · DNTD-66 (L42): '
                  'bo cot STT, gio HH:MM, cot thoi diem 150 px (11.2 luon hien ngay tren HMIApp) de cot Noi dung rong cho dong tieng Viet')
    dot_d(d)
    dot_e(d)
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('C-CB-02 khac =', m['khac'])
    nhan_d()
    nhan_e()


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




def dot_e(d):
    """Đợt E (L42): đúng thiết kế duyệt ĐNTĐ-54…57, 60…62, 64 (L35–L37) + ô ⚠ (L42, chỉ hiển thị)."""
    tp, dp, xp = d['them_phan_tu'], d['doi_phan_tu'], d['xoa_phan_tu']
    them_vao([x for x in d['doi_man'] if x['ma'] == 'MP-01'][0]['man'], '1')
    them_vao([x for x in tp if x['ma'] == 'VH-01'][0]['man'], '1')
    luat_kep = {'AfterExecMacroLen': {'duoc_doi': ['$M32', '$992']}}
    dat(dp, {'ma': 'KHOA-1', 'yeu_cau': 'DNTD-54 (L35), DNTD-30', 'goi': 'AP4', 'pt': ['1:12', '1:2', '1:36'], 'khoa': {'InterLockViewMode': '0'},
             'ly_do': 'giu khoa B2 (PC control) / B6 (hut lieu, trong + quat hut) cua v26, an bien cam 38 px; ly do hien khi khoa (den doc coil)'})
    dat(dp, {'ma': 'CAN-02', 'yeu_cau': 'DNTD-60 (L36)', 'goi': 'AP4', 'pt': ['1:111'], 'khoa': {'DotNum': '2'},
             'ly_do': 'firmware gui W40084 x100 (Modbus_Master.h:868-870) -> o hien thi 2 so le, dung kg'})
    dat(dp, {'ma': 'CAN-04', 'yeu_cau': 'DNTD-61, DNTD-62 (L36, L37)', 'goi': 'AP4', 'pt': ['1:9'], 'khoa': {'MinValue': '0', 'MaxValue': '30'},
             'macro': ['AfterExecMacroLen'], 'luat_macro': luat_kep,
             'ly_do': 'o $M32 (x10 kg): dai 0.0 ... 30.0 kg (v26 0 ... 7); macro kep $M32 x 10 <= W40084 (v26 so thang x10 voi x100), o tam $992'})
    dat(tp, {'ma': 'E-M14', 'yeu_cau': 'DNTD-56 (L35); mockup E2', 'goi': 'AP4', 'man': ['30'], 'nhu_pt': '1:17', 'khac': {}, 'luat_macro': luat_kep,
             'ly_do': 'thoi gian thoi cap lieu $M14 sang man 30 (the thu 2) = ban sao chuc nang 1:17; macro kep $M32 cua v26 (chep nham tu o $M32) '
                      'sua thang nhu CAN-04'})
    dat(xp, {'ma': 'E-XOA-01', 'yeu_cau': 'DNTD-55 (L36), DNTD-18 A (nut nhan doi)', 'goi': 'AP4',
             'pt': ['1:%s' % p for p in ('3', '4', '24', '32', '42', '43', '44', '18', '28', '30', '33', '34', '39', '40', '13', '14', '37')],
             'ly_do': 'man 1 mot trang 9 the (mockup E1): bo Switch to AUTO (nut che do man 2), dai 11.1 + nut tren dai (man 23), Auto mode, '
                      'the PROFILE (man 2 + Ho so), 3 cong tac trung dock (W40005, W40004, W40012), 3 nut nhan doi (W40006, W40010, W40003 — '
                      'con nut icon cung chuc nang), nut dong $777 (thanh dieu huong dong man phu 1)',
             'dieu_kien_may': {'bang_chung': {'tep': 'thu-nghiem/AP4/E-XOA-01_man1.json', 'truong': ['ban', 'cach_do', 'so_do']}}})
    dat(xp, {'ma': 'E-XOA-02', 'yeu_cau': 'DNTD-56 (L35)', 'goi': 'AP4', 'pt': ['1:17'], 'ly_do': '$M14 chuyen sang man 30 (E-M14)',
             'dieu_kien_may': {'can_co': 'E-M14'}})
    m = [x for x in d['macro'] if x['ma'] == 'MOD-07b'][0]            # lượt 1 L42 nới MOD-07b (W40124 vào duoc_doi): ca CX-01 lọt -> hoàn lại
    if '{Link2}1@W40124' in m['luat']['duoc_doi']:
        m['luat']['duoc_doi'].remove('{Link2}1@W40124')
    m['ly_do'] = m['ly_do'].split(' · L42')[0]
    l = json.loads(json.dumps(m['luat']))
    l['duoc_doi'].append('{Link2}1@W40124')
    l['dac_ta'] = 'C5-nen-L42'
    dat(d['macro'], {'ma': 'CAN-03', 'yeu_cau': 'DNTD-61 (L36, L37) + R-MOD-07 (nhu MOD-07b)', 'goi': 'AP4', 'noi': 'Application.BackgroundMacroLen',
                     'thay_muc': 'MOD-07b', 'luat': l,
                     'ly_do': 'nhu MOD-07b + den can thap W40124 = 1 khi va chi khi W40084 < 2400 (24 kg x100, LOADER_MIN_NETW Config.h:274-275); '
                              'dac ta C5-nen-L42 chan moi nguong khac (v26: < 45 sai thang)'})
    dat(d['macro'], {'ma': 'ALM-05h', 'yeu_cau': 'L42 (o canh bao tren dai trang thai)', 'goi': 'AP4', 'noi': 'Application.ClockMacroLen',
                     'luat': {'chi_noi_cuoi': True, 'duoc_ghi': ['$991']},
                     'ly_do': 'co $991 = 1 khi co ma nghiem trong cho xac nhan ($990 khac 0) cho o canh bao do tren dai trang thai'})
    dat(d['cau_hinh'], {'ma': 'SCR-01', 'yeu_cau': 'DNTD-64 (L37)', 'goi': 'AP4', 'khoa_project': {'SaveScrDelayTime': '30'},
                        'ly_do': 'tat man sau 30 phut khong cham (v26: 1 phut) — chu may chap nhan rui ro me dai'})
    dat(d['xoa_trang_tri'], {'ma': 'TT-AP4E', 'yeu_cau': 'mockup E1; luat DNTD-21', 'goi': 'AP4', 'man': ['1'],
                             'ly_do': 'man 1 dung lai theo mockup E1: khung, chu, vach cua v26 khong con cho'})


def nhan_e():
    fn = os.path.join(HS, 'thiet-ke', 'nhan-chuc-nang.json')
    n = json.load(open(fn, encoding='utf-8'))
    bt = ('On', 'Off', 'Bật', 'Tắt')                              # công tắc thẻ màn 1 (mặt chấm + Bật / Tắt như đợt A)
    for hd, xs in (('GoTo:5', ('Parameters', 'Thông số')), ('GoTo:14', ('Open preheat', 'Mở làm nóng lồng')), ('{Link2}1@W40006', bt),
                   ('{Link2}1@W40010', bt), ('$M33', bt), ('{Link2}1@W40014', bt), ('{Link2}1@W40003', bt)):
        them_vao(n['nhan'].setdefault(hd, []), *xs)
    n['ghi_chu_L42'] = 'AP4 dot D, E (L42): hop 8/11/16/17/18/20, man 14, 15; man 1 chuc nang may'
    json.dump(n, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
