# -*- coding: utf-8 -*-
"""L38 (06/10/2026): mục cho phép của AP4 đợt B (thiết kế duyệt L35–L37, bao-cao/AP4_thiet-ke-bo-sung_dot-BE.md §6).
Sao lưu bản trước vào luu-tru/truoc-L38/ (một lần). Chạy lại được: mục đã có thì thay bằng bản mới cùng mã.
    python sua_cho_phep_l38.py"""
import json
import os
import shutil
import sys

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'thiet-ke', 'cho-phep-doi-chuc-nang.json')
BK = os.path.join(HS, 'luu-tru', 'truoc-L38')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')

MAN_PHU = ['5', '24', '25', '9', '30', '1', '10', '14', '19']
LUAT_NAV = {'BeforeExecMacroLen': {'chi_noi_cuoi': True, 'duoc_ghi': [], 'su_kien': [['CLOSESUBSCREEN', int(s)] for s in MAN_PHU]}}
MAN_THANH_DUOI = ['6', '12', '13', '23']
DOCK = [('a', '2:37', {}), ('b', '2:39', {}), ('c', '2:42', {}), ('d', '2:45', {}), ('e', '2:149', {'InterLockViewMode': ['0']}),
        ('f', '2:11', {'InterLockViewMode': ['0']}), ('g', '2:2', {})]


def dat(ds, muc):
    """Thay mục cùng mã (nếu có) hoặc thêm vào cuối."""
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
    d['ban'] += '; AP4 dot B L38 06/10/2026 (NAV-02/01 mo rong, NAV-03, DOCK-04, KHOA-B2b, DNTD-11b 3 trang, TT-AP4B, MP-01 + 19, VH-02, CMP-01)'
    # ---- NAV-02 / NAV-01: đóng MỌI màn phụ v28
    for m in d['doi_phan_tu']:
        if m['ma'] == 'NAV-02':
            m['luat_macro'] = LUAT_NAV
            m['ly_do'] = m['ly_do'].split(' · L38')[0] + ' · L38: dong MOI man phu v28 (5, 24, 25, 9, 30, 1, 10, 14, 19)'
    for m in d['them_phan_tu']:
        if m['ma'] == 'NAV-01':
            m['luat_macro'] = LUAT_NAV
    # ---- thanh dưới chép sang màn chính khác màn 2 (R-NAV-01: khung cố định; R-MOD-08: màn hồ sơ phải là màn chính)
    tw = {'Twinkles': None}
    dat(d['them_phan_tu'], {'ma': 'NAV-03a', 'yeu_cau': 'R-NAV-01; mockup 04 / 06 (G1)', 'goi': 'AP4', 'man': MAN_THANH_DUOI, 'nhu_pt': '2:75',
                            'khac': dict(tw), 'luat_macro': LUAT_NAV,
                            'ly_do': 'muc "Cai dat" cua thanh duoi tren man chinh ho so / canh bao = ban sao chuc nang 2:75 (macro $10 mo man phu 1 + NAV-02)'})
    dat(d['them_phan_tu'], {'ma': 'NAV-03b', 'yeu_cau': 'R-NAV-01; mockup 04 / 06 (G1)', 'goi': 'AP4', 'man': MAN_THANH_DUOI, 'nhu_pt': '2:87',
                            'khac': dict(tw), 'luat_macro': LUAT_NAV, 'ly_do': 'muc "Ho so" = ban sao chuc nang 2:87 (-> man 6)'})
    dat(d['them_phan_tu'], {'ma': 'NAV-03c', 'yeu_cau': 'R-NAV-01; mockup 04 / 06 (G1)', 'goi': 'AP4', 'man': MAN_THANH_DUOI, 'nhu_pt': '2:87',
                            'khac': dict(tw, GoToScreenID=['23']), 'luat_macro': LUAT_NAV,
                            'ly_do': 'muc "Canh bao" = ban sao chuc nang 2:87 chi khac dich (23), nhu NAV-01'})
    for x, pt, khac in DOCK:
        dat(d['them_phan_tu'], {'ma': 'DOCK-04' + x, 'yeu_cau': 'R-NAV-01, R-NAV-06; mockup 04 / 06 (G1)', 'goi': 'AP4', 'man': MAN_THANH_DUOI,
                                'nhu_pt': pt, 'khac': dict(tw, **khac),
                                'ly_do': 'o lenh may cua dock tren man chinh ho so / canh bao = ban sao chuc nang %s (AP3: an bien cam B6 voi 2:149, 2:11)' % pt})
    # ---- DNTD-11b: ô nhiệt nạp $M23 ở cả 3 trang hồ sơ (cột phải giống nhau)
    for m in d['them_phan_tu']:
        if m['ma'] == 'DNTD-11b':
            m['man'] = ['6', '12', '13']
            m['ly_do'] = m['ly_do'].split(' · L38')[0] + ' · L38: ca 3 trang ho so (cot phai mockup 04 giong nhau)'
    # ---- KHOA-B2b: 30 nút chọn hồ sơ giữ khoá B2, ẩn biển cấm -> dòng lý do dưới tiêu đề
    import ui_guard2 as G
    import ui_kit_v28 as K
    A = G.chup(K.SRC)[0]
    pts = sorted(('%s:%s' % (s, p) for (s, p), v in A['el'].items() if s in ('6', '12', '13') and G._g(v, 'Type') == '1'
                  and G._g(v, 'SubType') == '5' and (G._g(v, 'WriteVar') or '').startswith('{Link2}1@W402')), key=lambda x: (int(x.split(':')[0]), int(x.split(':')[1])))
    if len(pts) != 30:
        raise SystemExit('KHOA-B2b: tìm được %d nút chọn hồ sơ (cần 30)' % len(pts))
    dat(d['doi_phan_tu'], {'ma': 'KHOA-B2b', 'yeu_cau': 'R-MOD-03, R-SEM-04; mockup 04 (G1), L38', 'goi': 'AP4', 'pt': pts,
                           'khoa': {'InterLockViewMode': '0'},
                           'ly_do': 'giu khoa B2 (dang co me) cua 30 nut chon ho so, an bien cam 38 px (de len so ho so); ly do = dong '
                                    '"Dang co me: khong doi duoc ho so" duoi tieu de, hien theo B2'})
    xoa = sorted(('%s:%s' % (s, p) for (s, p), v in A['el'].items() if s in ('6', '12', '13') and G._g(v, 'GoToScreenID') in ('8', '11')),
                 key=lambda x: (int(x.split(':')[0]), int(x.split(':')[1])))
    if len(xoa) != 6:
        raise SystemExit('KHOA-XOA: tìm được %d nút xoá (cần 6)' % len(xoa))
    dat(d['doi_phan_tu'], {'ma': 'KHOA-XOA', 'yeu_cau': 'R-MOD-03, R-SEM-04; DNTD-16 B (cach lam), L38', 'goi': 'AP4', 'pt': xoa,
                           'khoa': {'InterLockViewMode': '0'},
                           'ly_do': 'nut Xoa ho so (B4) / Xoa toan bo (B2) giu khoa cua v26, an bien cam 38 px (de len hai dong chu cua nut 70 px — '
                                    'soi anh L38); thay bang icon khoa 24 px giua nut = den doc chinh coil khoa'})
    # ---- xoá trang trí thuần 6 / 12 / 13 / 19; màn 19 thành màn phụ 1024 × 514; nút Exit chép
    dat(d['xoa_trang_tri'], {'ma': 'TT-AP4B', 'yeu_cau': 'mockup 04 (G1), mockup B1 (L35); luat DNTD-21', 'goi': 'AP4', 'man': ['6', '12', '13', '19'],
                             'ly_do': 'man ho so va man so sanh dung lai theo mockup: khung, chu, vach cua v26 khong con cho'})
    for m in d['doi_man']:
        if m['ma'] == 'MP-01' and '19' not in m['man']:
            m['man'].append('19')
    dat(d['doi_man'], {'ma': 'TB-01', 'yeu_cau': 'DNTD-47, DNTD-50 (L35); soi anh man 19 L38', 'goi': 'AP4', 'man': ['19', '8', '11', '14', '20'],
                       'khoa': {'IsUseTitleBar': '0'},
                       'ly_do': 'tat thanh tieu de he thong cua Delta (nut — / X): runtime ve thanh xam o mep tren va day ca man phu xuong ~40 px, '
                                'che thanh duoi. Man nao cung co nut dong rieng cua v28 (Van hanh / Truoc / Huy / Dung do)'})
    for m in d['them_phan_tu']:
        if m['ma'] == 'VH-01' and '19' not in m['man']:
            m['man'].append('19')
    dat(d['them_phan_tu'], {'ma': 'VH-02', 'yeu_cau': 'DNTD-47 (L35)', 'goi': 'AP4', 'man': ['19'], 'nhu_pt': '5:24', 'khac': {'GoToScreenID': ['6']},
                            'ly_do': 'nut "Truoc" tren man phu 19 = ban sao nut Exit 5:24 (goto, CloseScreen = 1) chi khac dich: man ho so 6. v26 man 19 '
                                     'khong co nut dong (chi nut X he thong cua Delta, HMIApp khong ve)'})
    # ---- DNTD-63: cờ giai đoạn đã có số liệu mẻ
    dat(d['macro'], {'ma': 'CMP-01', 'yeu_cau': 'DNTD-63 (L35)', 'goi': 'AP4', 'noi': 'Application.ClockMacroLen',
                     'luat': {'chi_noi_cuoi': True, 'duoc_ghi': ['$3041..$3044']},
                     'ly_do': 'macro dong ho tinh co bit 0 cua $3041..$3044 = giai doan say kho / Maillard / phat trien / tong da co so lieu me '
                              '(W40074+75, 77+78, 80+81, 68+69 > 0); man 19 che o so bang "--:--" khi bit = 0'})
    for x in ('$3041.0', '$3042.0', '$3043.0', '$3044.0'):
        d['dia_chi_moi'][x] = 'bit an/hien "--:--" cua man 19 (DNTD-63, CMP-01)'
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok: %d nut chon KHOA-B2b; NAV-03a..c, DOCK-04a..g, VH-02, CMP-01, TT-AP4B' % len(pts))
    # ---- nhãn được phép (PH-60) của các nút màn hồ sơ / so sánh — chữ theo bảng chữ đã duyệt (L35 §3, mockup 04)
    FN = os.path.join(HS, 'thiet-ke', 'nhan-chuc-nang.json')
    if not os.path.exists(os.path.join(BK, os.path.basename(FN))):
        shutil.copy2(FN, BK)
    n = json.load(open(FN, encoding='utf-8'))
    lat = ['Back', 'Next', 'Trước', 'Sau']
    THEM = {'GoTo:12': lat, 'GoTo:13': lat, 'GoTo:6': lat, 'GoTo:8': ['Delete', 'Xoá', 'profile', 'hồ sơ'],
            'GoTo:11': ['Delete', 'Xoá', 'all', 'toàn bộ'], '{Link2}1@W40039': ['Refresh', 'Làm mới'], 'GoTo:19': ['Compare', 'So sánh']}
    for k_, ds in THEM.items():
        cu = n['nhan'].setdefault(k_, [])
        cu += [x for x in ds if x not in cu]
    n['ghi_chu_L38'] = ('AP4 dot B (L38, 06/10/2026): man ho so 6/12/13 + so sanh 19 theo mockup 04 / B1 — lat trang Truoc / Sau (6, 12, 13), '
                        'Xoa + "ho so" / "toan bo" (8, 11), Lam moi (W40039), So sanh (19)')
    json.dump(n, open(FN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok: nhan PH-60 cho %d chuc nang' % len(THEM))


if __name__ == '__main__':
    main()
