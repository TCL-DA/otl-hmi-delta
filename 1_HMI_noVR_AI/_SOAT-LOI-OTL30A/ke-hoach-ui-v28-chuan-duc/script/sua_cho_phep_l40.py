# -*- coding: utf-8 -*-
"""L40 (06/10/2026, "làm tiếp đi" sau L39 / ĐNTĐ-65): mục cho phép cho hai luật mới của bộ gác ui_guard2 — them_man (màn mới
cho tab của màn 10 / 23, PH-104) và canh_bao_chot (dòng "CHỜ XÁC NHẬN" của R-ALM-05).
Sao lưu bản trước vào luu-tru/truoc-L40/ (một lần). Chạy lại được: mục đã có thì thay bằng bản mới cùng mã.
    python sua_cho_phep_l40.py"""
import json
import os
import shutil

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'thiet-ke', 'cho-phep-doi-chuc-nang.json')
FN = os.path.join(HS, 'thiet-ke', 'nhan-chuc-nang.json')
BK = os.path.join(HS, 'luu-tru', 'truoc-L40')
GHI_CHU = '; AP4 dot C L40 06/10/2026 (them_man C-MAN-01/02, canh_bao_chot ALM-05d, ALM-05b nut 1.7 mau ngoai)'
NUT17 = 'C:/ProgramData/Delta Industrial Automation/DIAStudio/DIAScreen 1.8/ScrEditApp/Example/1/Alarm function/Alarm function - EN.dpa'
NUT17_SHA = 'ae60464b551a5f77'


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
    if GHI_CHU not in d['ban']:
        d['ban'] += GHI_CHU
    tm = d.setdefault('them_man', [])
    dat(tm, {'ma': 'C-MAN-01', 'yeu_cau': 'L39 (DNTD-65, PH-102, PH-104); mockup C1', 'goi': 'AP4', 'man': ['21'], 'nhu_man': '10', 'khac': {},
             'ly_do': 'tab "Do thi" cua so lieu me: man rieng chep tu man 10 (bang 9.2 v26), vi 9.x khong co khoa an/hien (PH-104)'})
    dat(tm, {'ma': 'C-MAN-02', 'yeu_cau': 'L39 (DNTD-65, PH-103, PH-104); mockup 06', 'goi': 'AP4', 'man': ['22'], 'nhu_man': '23', 'khac': {},
             'ly_do': 'tab thu hai cua man canh bao / nhat ky: man rieng chep tu man 23 (nhat ky thao tac 9.5 v26) (PH-104)'})
    dat(d.setdefault('canh_bao_chot', []), {
        'ma': 'ALM-05d', 'yeu_cau': 'R-ALM-05 (DNTD-08, L39)', 'goi': 'AP4', 'o_chot': '$990', 'nguon_var': '{Link2}1@W40041',
        'ma_tu': 401, 'ma_den': 430,
        'ly_do': 'dong "CHO XAC NHAN" kich theo o chot $990 (macro ALM-05m), ban sao dong ma nghiem trong dang co o v26 (401...412); '
                 '413...430 chua co dong nguon -> chua chot duoc (viec FW-01 / HMI 15 dong)'})
    # ---- ALM-05b: nút "Xác nhận đã xem" = nút đặt giá trị 1.7 của ví dụ Delta (v26 không có 1.7), ghi $990 = 0
    #      (thu-nghiem/AP4/thi_nghiem_nut_17.py 12/12 trên HMIApp, chữ EN + VI)
    for m in d['them_phan_tu']:
        if m['ma'] == 'ALM-05b':
            m.pop('ghi_chu', None)
            m.update({'man': ['23', '22'], 'nhu_mau': {'tep': NUT17, 'sha256_16': NUT17_SHA, 'man': '8', 'chi_so': 26},
                      'khac': {'WriteVar': ['$990'], 'SetValue': ['0']},
                      'ly_do': "nut 'Xac nhan da xem' xoa o chot canh bao nghiem trong $990 (T-ALM); nut dat gia tri 1.7 nhap tu vi du Delta "
                               "(L40, thi_nghiem_nut_17.py), khong khoa lien dong: xac nhan luc nao cung duoc, ma con thi macro chot lai"})
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('them_man: %s | canh_bao_chot: %s' % ([m['ma'] for m in d['them_man']], [m['ma'] for m in d['canh_bao_chot']]))
    # ---- nhãn được phép (PH-60) của chức năng ghi $990
    if not os.path.exists(os.path.join(BK, os.path.basename(FN))):
        shutil.copy2(FN, BK)
    n = json.load(open(FN, encoding='utf-8'))
    cu = n['nhan'].setdefault('$990', [])
    cu += [x for x in ('Acknowledge', 'Xác nhận đã xem', 'Xác nhận') if x not in cu]
    n['ghi_chu_L40'] = 'AP4 dot C (L40, 06/10/2026): nut xac nhan canh bao nghiem trong ghi $990 = 0 (R-ALM-05, ALM-05b)'
    json.dump(n, open(FN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('nhan $990: %s' % cu)


if __name__ == '__main__':
    main()
