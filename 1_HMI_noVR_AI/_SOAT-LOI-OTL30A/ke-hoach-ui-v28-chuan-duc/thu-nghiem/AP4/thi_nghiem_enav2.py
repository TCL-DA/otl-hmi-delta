# -*- coding: utf-8 -*-
"""Thí nghiệm E-NAV2 (ĐNTĐ-45, lệnh L32 "thử thêm rồi quyết"): như E-NAV, thêm macro Before Execute 'CLOSESUBSCREEN 5' cho nút
"Cảnh báo" 2:227 của màn 2 (cách ghi trong skill dopsoft-dpa buttons.md, đo 01/10 ở project khác). Hỏi: bấm nút điều hướng của màn nền
có đóng màn phụ 5 rồi mới chuyển màn không; dock vẫn chạm được không.
    python thi_nghiem_enav2.py"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(HERE)
MCP = 'F:/Project/112_Quanly/mcp-dpa'
for p_ in (MCP + '/emu', MCP, TN, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script'):
    sys.path.insert(0, p_)
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402
import t_exact  # noqa: E402
import chay_T as C  # noqa: E402
import v28_layout as V  # noqa: E402

DUNG = json.load(open(TN + '/AP3/dung_AP3.json', encoding='utf-8'))
BAN = DUNG['ban']
OUT = HERE + '/OTL30A-T-ENAV2.dpa'
RA = HERE + '/T-ENAV2'


def tam(h):
    return ((h[0] + h[2]) // 2, (h[1] + h[3]) // 2)


def dung():
    k = K.Kit28(src=BAN, kiem_nguon=False)
    k.op('set_prop', sid='2', index=k.idx('2', '87'), props={'GoToScreenID': 5})
    k.op('macro_write', code='CLOSESUBSCREEN 5\n', kind='BeforeExecMacro', sid='2', index=k.idx('2', str(DUNG['canh_bao_pid'])))
    k.flush()
    a, e, bnd, i, j = W.screen_range(k.ini, '5')
    scr = k.ini[bnd[i][0]:bnd[i][1]]
    for k_, v in (('Width', 1024), ('Height', 514), ('CenterSubScreen', 0), ('SubScreenX', 0), ('SubScreenY', 0)):
        scr = W.setk(scr, k_, v)
    k.ini = k.ini[:bnd[i][0]] + scr + k.ini[bnd[i][1]:]
    if os.path.exists(OUT):
        os.remove(OUT)
    out, h = k.save(OUT)
    print('ra', out, h, 'validate', W.validate(OUT).get('ok'))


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
        ranh = C.chup(RA, '0_man2')
        C.cham(*tam(V.L['nav'][1]), cho=2.0)
        mo = C.chup(RA, '1_mo-5')
        kq['W40022_sau_mo_5'] = C.doc('W40022')[0]
        kq['man_phu_5_hien'] = C.hop_khac(mo, ranh, (0, 0, 1024, 514)) is not None
        v0 = C.doc('W40007')[0]
        C.cham(*tam(V.L['dock'][1]), cho=1.2)
        v1 = C.doc('W40007')[0]
        C.cham(*tam(V.L['dock'][1]), cho=1.2)
        kq['dock_W40007'] = [v0, v1, C.doc('W40007')[0]]
        C.cham(*tam(V.L['nav'][2]), cho=2.5)                     # "Cảnh báo" + CLOSESUBSCREEN 5
        sau = C.chup(RA, '2_cham-canh-bao')
        kq['W40022_sau_cham_canh_bao'] = C.doc('W40022')[0]
        C.man(23, 2.0)
        chuan = C.chup(RA, '3_man23-chuan')
        kq['khac_man23_chuan'] = C.hop_khac(sau, chuan, (0, 0, 1024, 600))
    finally:
        C.tat()
    kq['ket_luan'] = ('DONG DUOC man phu' if kq['W40022_sau_cham_canh_bao'] == 23 and kq['khac_man23_chuan'] is None else 'CHUA DONG / KHAC')
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(kq)


if __name__ == '__main__':
    main()
