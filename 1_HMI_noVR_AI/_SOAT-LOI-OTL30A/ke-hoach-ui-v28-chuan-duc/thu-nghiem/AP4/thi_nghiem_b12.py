# -*- coding: utf-8 -*-
"""07/10/2026 (L48, panel thật T-B11): mẻ 2 vẽ CHỒNG lên mẻ 1 — firmware ghi lệnh xoá W40054 = 1 ở STP_DATA (và về 0 trong
setTrendSample(1)) nhưng panel không đọc word Link2 cho điều khiển History (như B1 -> $942 ở T-B1).
Bản thử T-B12 = T-B11 +
  macro đồng hồ chép W40054 -> $945
  bộ ghi 1 (đồ thị): DataClearVar01 = $945.0 bit (xoá RIÊNG bộ ghi 1 — bộ ghi 2 ra USB không bị xoá)
  HistoryClearVar chung = None (nếu panel có đọc W40054 thì sẽ xoá cả bộ ghi 2 USB)
    python thi_nghiem_b12.py dung   -> nap/T-B12_nap.dpa
    python thi_nghiem_b12.py do     -> kiem-H/b12/ (HMIApp: ghi 40 s, xoá, đường BT phải mất rồi vẽ lại từ đầu)"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
import ui_g3 as G3  # noqa: E402

SRC = HERE + '/nap/T-B11_nap.dpa'
OUT = HERE + '/nap/T-B12_nap.dpa'
RA = HERE + '/kiem-H/b12'
MACRO = '''#07/10 T-B12: lenh xoa do thi tu word W40054 (firmware STP_DATA), panel that khong doc word Link2 cho History
IF {Link2}1@W40054 == 1
	$945 = 1
ELSE
	$945 = 0
ENDIF
'''
DOI = ((b'HistoryClearVar={Link2}1@W40054\r\n', b'HistoryClearVar=None\r\n'),
       (b'DataClearVar01=None\r\n', b'DataClearVar01=$945.0\r\n'))


def dung():
    k = K.Kit28(src=SRC, kiem_nguon=False)
    k.flush()
    if b'$945' in k.ini:
        raise SystemExit('$945 đã có chỗ dùng — chọn ô khác')
    n = G3.noi_cuoi_macro(k, 'ClockMacro', MACRO)
    for cu, moi in DOI:
        if k.ini.count(cu) != 1:
            raise SystemExit('không thấy đúng 1 dòng %r' % cu)
        k.ini = k.ini.replace(cu, moi)
    o, h = k.save(OUT)
    print('macro đồng hồ +%d dòng; DataClearVar01 = $945.0, HistoryClearVar = None -> %s %s' % (n, os.path.basename(o), h))


def do():
    import kiem_be as KB
    import thi_nghiem_b11 as B11
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(OUT)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    kq = {}
    try:
        C.man(2, 2.5)
        C.ghi('W40061', 1500)
        C.ghi('W40054', 0)
        C.ghi('W40058', 1)
        time.sleep(40)
        kq['truoc_xoa'] = B11._nhip_bt(C.chup(RA, 'b12_1_truoc-xoa'))
        C.ghi('W40058', 0)                     # firmware: Drop -> tắt ghi; STP_DATA -> W40054 = 1
        C.ghi('W40054', 1)
        time.sleep(3)
        kq['clear_945'] = C.doc('$945')
        kq['sau_xoa'] = B11._nhip_bt(C.chup(RA, 'b12_2_sau-xoa'))
        C.ghi('W40054', 0)                     # setTrendSample(1): W40054 = 0 rồi W40058 = 1
        C.ghi('W40058', 1)
        time.sleep(20)
        kq['me_moi'] = B11._nhip_bt(C.chup(RA, 'b12_3_me-moi'))
        C.ghi('W40058', 0)
    finally:
        C.tat()
    tr, sx, mm = kq['truoc_xoa'], kq['sau_xoa'], kq['me_moi']
    kq['dat'] = bool(tr and (tr[1] - tr[0]) > 20 and (sx is None or (sx[1] - sx[0]) < 5)
                     and mm and (mm[1] - mm[0]) < (tr[1] - tr[0]))
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False))


if __name__ == '__main__':
    {'dung': dung, 'do': do}[sys.argv[1] if len(sys.argv) > 1 else 'dung']()
