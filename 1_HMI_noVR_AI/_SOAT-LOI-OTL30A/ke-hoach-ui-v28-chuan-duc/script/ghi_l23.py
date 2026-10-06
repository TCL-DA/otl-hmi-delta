# -*- coding: utf-8 -*-
"""Ghi trang-thai.json sau lenh L23 (05/10/2026): Claude review G2 lan 2 thay Codex. Chay SAU script/nk.py."""
import hashlib, json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


P = os.path.join(HS, 'trang-thai.json')
t = json.loads(open(P, encoding='utf-8-sig').read())
t['lenh_thi_cong']['L23'] = ("codex hit limit roi, nen ban review luon di  (05/10/2026) => Claude review G2 lan 2 thay Codex (tu review; khong thay duoc review doc lap). "
                             "Hieu hep: chi review va ghi phat hien, KHONG sua thu vien / ho so (Q4). KHONG gom: sua bo gac, AP3 tro di, nap, commit")
t['cong']['G2'] = ("CHUA DAT theo review lan 2 cua Claude (05/10/2026, L23): 8/10 ca pha lot bo gac; PH-60, 61 (cao), PH-62..66 (trung binh), PH-59 mo. "
                   "Bao cao: bao-cao/G2_review-lan2_Claude_2026-10-05.md. Cho chu may: lenh cho sua bo gac + quyet DNTD-20")
t['de_nghi_thay_doi'].append({'ma': 'DNTD-20', 'tom_tat': 'Canh bao CHUA XAC NHAN hien the nao khi v28 khong nhap nhay (PH-66: R-ALM-01, P10, D10 con doi nhap nhay, trai DNTD-19). '
                              'A khong nhap nhay o dau ca (bieu tuong dac + chu); B ngoai le cho bieu tuong canh bao, nhap nhay cung mau bang hai mat anh + coil nhip; C giu chu cu, quyet o AP5',
                              'quyet_dinh': 'CHO chu may (G2 lan 2, 05/10/2026)'})
bc = os.path.join(HS, 'bang-chung', 'Claude-G2-review-20261005')
t['g2_review_lan2_05_10'] = {
    'luc': '2026-10-05 12:21', 'lenh': 'L23: codex hit limit roi, nen ban review luon di',
    'ket_qua': 'G2 CHUA DAT. 10 ca pha tren ban sao v26: 8 lot (0 vi pham), 2 bi chan vi ly do phu. Khong sua gi',
    'phat_hien': {'PH-60': 'cao — trao nhan / mat nut giua hai nut lenh khong bi bat (chu, anh la khoa chi-hien-thi)',
                  'PH-61': 'cao — day nut ra ngoai man, thu 1x1, de nut len nut khong bi bat (toa do la khoa chi-hien-thi; phan A khong kiem hinh hoc)',
                  'PH-62': 'trung binh — trung nPartsID: phan tu gia lot van tay (Kit.save co chan, bo gac thi khong)',
                  'PH-63': 'trung binh — phan tu hien thi moi doc dia chi la khong bi xet',
                  'PH-64': 'trung binh — bo gac khong doi thay doi bat buoc (v26 nguyen ven qua nhu ban phat hanh)',
                  'PH-65': 'trung binh — B0 khong bam thu vien AP2 va danh sach cho phep',
                  'PH-66': 'trung binh — Rev 6 mau thuan: R-ALM-01, P10, D10 con doi nhap nhay (loi cua Claude khi lap Rev 6) -> DNTD-20',
                  'PH-59': 'mo tu L22'},
    'ma_bam': {'bao-cao/G2_review-lan2_Claude_2026-10-05.md': h16(os.path.join(HS, 'bao-cao', 'G2_review-lan2_Claude_2026-10-05.md')),
               'pha_bo_gac.py': h16(os.path.join(bc, 'pha_bo_gac.py')), 'kiem_p7.py': h16(os.path.join(bc, 'kiem_p7.py')),
               'ket-qua_pha.json': h16(os.path.join(bc, 'ket-qua_pha.json'))},
    'cho_chu_may': 'lenh cho sua bo gac theo PH-60..64 (+ them 10 ca pha vao test); quyet DNTD-20; co cho Codex review doc lap sau khi sua hay khong',
    'khong_duoc_lam_khi_chua_co_lenh': 'sua bo gac / thu vien / ho so, AP3 tro di, nap board/panel, commit, AP0-P, FW-02, sua v26/v27',
    'dntd_ke_tiep': 'DNTD-21', 'ph_ke_tiep': 'PH-67'}
open(P, 'w', encoding='utf-8', newline='').write(json.dumps(t, ensure_ascii=False, indent=1) + '\n')
print('trang-thai.json', h16(P))
