# -*- coding: utf-8 -*-
"""07/10/2026 (L48, chủ máy gửi ảnh đồ thị mẫu WinCC: "thấy của người ta màu sắc ko" -> "những gì làm đc thì làm trước đi").
Bản thử T-B14 = T-B13 + màu đường theo đồ thị mẫu + lưới nền:
  BT  xanh dương đậm, dày 3 · ET đỏ gạch, dày 2 · RoR xanh thép, dày 2 · Gas hồng, dày 2 (vạch mốc cam giữ nguyên)
  đổi cùng màu 4 ô chú giải (màn 2: 182/184/186/188, màn 21: 14/16/18/20) — chỉ khoá màu đang bằng màu cũ của kênh đó
  GridNumber 1 -> 8 (thử lưới ngang theo vạch chia 50 °C, màu lưới cũ xám nhạt)
Không đổi: màu chữ chung (27,31,36 trùng màu RoR cũ), ô số BT/ET lớn.
    python thi_nghiem_b14.py dung   -> nap/T-B14_nap.dpa
    python thi_nghiem_b14.py do     -> kiem-H/b14/ (HMIApp: chụp màn 2 + 21 có số liệu)"""
import os
import re
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

SRC = HERE + '/nap/T-B13_nap.dpa'
OUT = HERE + '/nap/T-B14_nap.dpa'
RA = HERE + '/kiem-H/b14'


def mau(r, g, b):
    return r + g * 256 + b * 65536


# kênh: (màu cũ, màu mới, dày)
KENH = {6: (12608789, mau(24, 40, 210), 3),     # BT
        5: (2631878, mau(178, 48, 36), 2),      # ET
        4: (2367259, mau(40, 112, 176), 2),     # RoR
        1: (5706925, mau(204, 64, 120), 2)}     # Gas
DO_THI = {'2': '77', '21': '11'}
CHU_GIAI = {'2': {'182': 6, '184': 5, '186': 4, '188': 1}, '21': {'14': 6, '16': 5, '18': 4, '20': 1}}
LUOI = 8


def _doi_mau(blk, cu, moi):
    return re.sub(rb'^(\w*Colou?r\w*)=%d(?=\r?$)' % cu, lambda m: m.group(1) + b'=%d' % moi, blk, flags=re.M)


def dung():
    k = K.Kit28(src=SRC, kiem_nguon=False)
    k.flush()
    for sid in ('2', '21'):
        items, n_dt, n_cg = [], 0, 0
        for e, sts in W.elements_of(k.ini, sid):
            e, sts = bytes(e), [bytes(s) for s in sts]
            pid = W.getk(e, 'nPartsID')
            if pid == DO_THI[sid]:
                n_dt += 1
                for ch, (cu, moi, day) in KENH.items():
                    if W.getk(e, 'CurveEnable%d' % ch) != '1' or W.getk(e, 'CurveGradColor%d' % ch) != str(cu):
                        raise SystemExit('%s:%s kênh %d không như mong đợi' % (sid, pid, ch))
                    for kk in ('CurveColor%d', 'CurveGradColor%d', 'CurveGradStopColor0%d', 'CurveGradStopColor1%d'):
                        e = W.setk(e, kk % ch, moi)
                    e = W.setk(e, 'CurveWidth%d' % ch, day)
                e = W.setk(e, 'GridNumber', LUOI)
            elif pid in CHU_GIAI[sid]:
                n_cg += 1
                cu, moi, _ = KENH[CHU_GIAI[sid][pid]]
                e2 = _doi_mau(e, cu, moi)
                sts2 = [_doi_mau(s, cu, moi) for s in sts]
                if e2 == e and sts2 == sts:
                    raise SystemExit('%s:%s không có màu cũ để đổi' % (sid, pid))
                e, sts = e2, sts2
            items.append((e, sts))
        if n_dt != 1 or n_cg != 4:
            raise SystemExit('màn %s: đồ thị %d, chú giải %d' % (sid, n_dt, n_cg))
        k.ini = W._rebuild_screen(k.ini, sid, items)
    o, h = k.save(OUT)
    print('T-B14 -> %s %s' % (os.path.basename(o), h))


def do():
    import kiem_be as KB
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(OUT)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        C.man(2, 2.5)
        C.ghi('W40054', 0)
        C.ghi('W40058', 1)
        for i in range(24):                       # đường dốc giả: BT 80 -> 200, ET 230, RoR, gas bậc
            C.ghi('W40061', 800 + i * 50)
            C.ghi('W40062', 2300)
            C.ghi('W40063', 2000 - i * 60)
            C.ghi('W40067', 60 if i < 12 else 40)
            time.sleep(1.5)
        C.chup(RA, 'b14_2')
        C.man(21, 2.5)
        C.chup(RA, 'b14_21')
        C.ghi('W40058', 0)
    finally:
        C.tat()
    print('ảnh -> %s' % RA)


if __name__ == '__main__':
    {'dung': dung, 'do': do}[sys.argv[1] if len(sys.argv) > 1 else 'dung']()
