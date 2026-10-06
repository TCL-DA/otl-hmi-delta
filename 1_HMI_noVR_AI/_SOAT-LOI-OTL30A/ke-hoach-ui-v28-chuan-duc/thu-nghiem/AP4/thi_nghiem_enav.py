# -*- coding: utf-8 -*-
"""Thí nghiệm E-NAV (AP4 bước 0, ĐNTĐ-45) — trên BẢN SAO bản AP3b: màn phụ 5 đặt cao 514 px ở (0, 0) (không căn giữa) để lộ thanh dưới
của màn 2; nút "Hồ sơ" 2:87 tạm trỏ sang 5. Hỏi: khi màn phụ đang mở, ô dock / nút điều hướng của màn 2 còn chạm được không?
    python thi_nghiem_enav.py   -> thu-nghiem/AP4/T-ENAV/*.png + ket-qua.json"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(HERE)
MCP = 'F:/Project/112_Quanly/mcp-dpa'
for p_ in (MCP + '/emu', MCP, TN, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script'):
    sys.path.insert(0, p_)
import dpa_writer as W  # noqa: E402
import t_exact  # noqa: E402
import chay_T as C  # noqa: E402
import v28_layout as V  # noqa: E402

BAN = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1005-v28-AP3b.dpa'
OUT = HERE + '/OTL30A-T-ENAV.dpa'
RA = HERE + '/T-ENAV'


def tam(h):
    return ((h[0] + h[2]) // 2, (h[1] + h[3]) // 2)


def dung():
    head, ini = W.decode(BAN)
    a, e, bnd, i, j = W.screen_range(ini, '5')
    scr = ini[bnd[i][0]:bnd[i][1]]
    for k_, v in (('Width', 1024), ('Height', 514), ('CenterSubScreen', 0), ('SubScreenX', 0), ('SubScreenY', 0)):
        scr = W.setk(scr, k_, v)
    ini = ini[:bnd[i][0]] + scr + ini[bnd[i][1]:]
    items = [[bytes(x), [bytes(s) for s in sts]] for x, sts in W.elements_of(ini, '2')]
    for it in items:
        if W.getk(it[0], 'nPartsID') == '87':
            it[0] = W.setk(it[0], 'GoToScreenID', 5)
    ini = W._rebuild_screen(ini, '2', [(x, s) for x, s in items])
    if os.path.exists(OUT):
        os.remove(OUT)
    W.save(OUT, head, ini, src=BAN)
    print('validate', W.validate(OUT).get('ok'))


def main():
    os.makedirs(RA, exist_ok=True)
    dung()
    b = t_exact.dpa_build(OUT)
    if not b.get('build'):
        raise SystemExit('dich loi: %s' % b)
    kq = {}
    C.bat(b['build'])
    try:
        C.man(2, 2.5)
        C.chup(RA, '0_man2')
        C.cham(*tam(V.L['nav'][1]), cho=2.0)                   # "Hồ sơ" -> màn phụ 5
        C.chup(RA, '1_mo-5')
        kq['W40022_sau_mo_5'] = C.doc('W40022')[0]
        v0 = C.doc('W40007')[0]
        C.cham(*tam(V.L['dock'][1]), cho=1.2)                   # "Nạp liệu" của màn 2 (dưới mép màn phụ)
        v1 = C.doc('W40007')[0]
        C.chup(RA, '2_cham-dock-khi-mo-5')
        C.cham(*tam(V.L['dock'][1]), cho=1.2)
        v2 = C.doc('W40007')[0]
        kq['dock_nap_lieu_W40007'] = [v0, v1, v2]
        C.cham(*tam(V.L['nav'][2]), cho=2.0)                    # "Cảnh báo" của màn 2 -> màn 23
        C.chup(RA, '3_cham-canh-bao-khi-mo-5')
        kq['W40022_sau_cham_canh_bao'] = C.doc('W40022')[0]
        C.man(2, 2.0)
        C.chup(RA, '4_ve-man-2')
    finally:
        C.tat()
    kq['ket_luan_dock'] = 'CHAM DUOC' if kq['dock_nap_lieu_W40007'] == [0, 1, 0] else 'KHONG CHAM DUOC'
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(kq)


if __name__ == '__main__':
    main()
