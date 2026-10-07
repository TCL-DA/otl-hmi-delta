# -*- coding: utf-8 -*-
"""L49 (07/10/2026 tối): đợt I — gộp bản thử xưởng T-B11 … T-B14 (panel thật chạy T-B14, mẻ thử 19:54 đạt) vào bản phát hành
(_script/ui_g4i.py). Chủ máy ở xưởng: "chấm mốc lên giản đồ", xoá đồ thị giữa mẻ, tự giãn khung 3 cấp, màu theo đồ thị mẫu.
Mọi mục gói 'AP4c' (mục gói AP4 / AP4b vẫn hiệu lực):
  · doi_phan_tu  DT-L49       đồ thị 2:77: kênh 7 bật (MemPos 12 = $612 BT mốc), độ dày kênh, GridNumber 8, XZoom*Var = $944.x
  · them_phan_tu C-DT-01-L49  bản sao đồ thị màn 21 = C-DT-01-L48 + đúng các khoá trên
  · macro        DH-L49       macro đồng hồ nối cuối: $944…$949 (lệnh xoá đồ thị $945, tự giãn khung)
  · muc_cau_hinh HIS-L49      [History] = đúng khối T-B14 (thay HIS-L48 từ gói AP4c — luật L49 ở ui_guard2: mục gói sau thắng)
Sao lưu bản trước vào luu-tru/truoc-L49/ (một lần). Chạy lại được.
    python sua_cho_phep_l49.py"""
import copy
import hashlib
import json
import os
import shutil
import sys

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HS)), '_script'))
import ui_guard2 as G  # noqa: E402

F = os.path.join(HS, 'thiet-ke', 'cho-phep-doi-chuc-nang.json')
BK = os.path.join(HS, 'luu-tru', 'truoc-L49')
GHI_CHU = '; AP4c L49 07/10/2026 (dot I: gop ban thu xuong T-B11..T-B14 - vach moc, xoa do thi $945.0, khung 35 phut tu gian 3 cap, mau duong)'
GOI = 'AP4c'
YC = 'L49 (chu may o xuong 07/10 toi; panel that chay T-B14 cb95df53, me thu 19:54 du 5 vach moc, gian 3 cap dung 90 %)'
TB14 = os.path.join(HS, 'thu-nghiem', 'AP4', 'nap', 'T-B14_nap.dpa').replace('\\', '/')
KHOA_DT = {'CurveEnable7': '1', 'MemPos7': '12', 'CurveWidth1': '2', 'CurveWidth4': '2', 'CurveWidth5': '2', 'CurveWidth7': '2',
           'GridNumber': '8', 'XZoomInVar': '$944.0', 'XZoomOutVar': '$944.1', 'XZoomResetVar': '$944.2'}


def dat(ds, muc):
    for i, m in enumerate(ds):
        if m.get('ma') == muc['ma']:
            ds[i] = muc
            return
    ds.append(muc)


def tim(ds, ma):
    return [m for m in ds if m.get('ma') == ma][0]


def main():
    os.makedirs(BK, exist_ok=True)
    if not os.path.exists(os.path.join(BK, os.path.basename(F))):
        shutil.copy2(F, BK)
    d = json.load(open(F, encoding='utf-8'))
    if GHI_CHU not in d['ban']:
        d['ban'] += GHI_CHU
    dat(d['doi_phan_tu'], {'ma': 'DT-L49', 'yeu_cau': YC, 'goi': GOI, 'pt': ['2:77'], 'khoa': dict(KHOA_DT),
                           'ly_do': 'kenh 7 cam doc $612 (macro dong ho chep W40046 = BT tai moc, firmware giu 15 s) -> vach dung o '
                                    'moi moc Charge/TP/DE/FCs/Drop (T-B11); XZoomIn/Out/ResetVar = $944.0/.1/.2 do macro tu gian bam '
                                    '(T-B13); do day kenh BT 3 / ET, RoR, Gas 2 + luoi ngang 8 theo do thi mau WinCC (T-B14)'})
    m = copy.deepcopy(tim(d['them_phan_tu'], 'C-DT-01-L48'))
    m.update(ma='C-DT-01-L49', yeu_cau=m['yeu_cau'] + '; ' + YC, goi=GOI)
    m['khac'].update({k: [v] for k, v in KHOA_DT.items()})
    m['ly_do'] = m['ly_do'] + ' — L49: vach moc, thu phong $944, do day, luoi nhu DT-L49'
    dat(d['them_phan_tu'], m)
    dat(d['macro'], {'ma': 'DH-L49', 'yeu_cau': YC, 'goi': GOI, 'noi': 'Application.ClockMacroLen',
                     'luat': {'chi_noi_cuoi': True, 'duoc_ghi': ['$%d' % n for n in range(944, 950)]},
                     'ly_do': '$945 = (W40054 == 1): lenh xoa do thi (DataClearVar01 = $945.0 — panel khong doc word Link2 cho '
                              'History, T-B12); $948 nhip ghi trong me, $949 cap dich (<1232 nhip x3, <1843 x2, con lai x1 — 90 % '
                              'khung, macro panel ~1,95 nhip/giay), $946 cap dang ap, $947 giu bit $944 8 nhip (T-B13)'})
    sec = G.chup(TB14)[0]['sec']
    sha = hashlib.sha256(open(TB14, 'rb').read()).hexdigest()[:16]
    dat(d['muc_cau_hinh'], {'ma': 'HIS-L49', 'yeu_cau': YC, 'goi': GOI, 'muc': 'History#1', 'sha1_12': sec['History#1'],
                            'tep_mau': TB14, 'sha256_16': sha,
                            'ly_do': 'bo ghi 1: doc $600 x 13 (them $610..$612 — T-B11), DataClearVar01 = $945.0, HistoryClearVar '
                                     '= None (khong xoa bo ghi 2 USB — T-B12), chu ky 9000 -> 12500 ms = khung goc 35 phut (T-B13); '
                                     'bo ghi 2 USB giu nhu HIS-L48'})
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('L49: DT-L49, C-DT-01-L49, DH-L49, HIS-L49 %s (T-B14 %s)' % (sec['History#1'], sha))


if __name__ == '__main__':
    main()
