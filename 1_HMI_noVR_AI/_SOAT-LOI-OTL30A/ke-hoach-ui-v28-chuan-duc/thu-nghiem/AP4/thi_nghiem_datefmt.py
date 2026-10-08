# -*- coding: utf-8 -*-
"""08/10/2026 — đo mã DateFmt của bảng 9.2 (màn 10, Nhật ký rang: đang 6 = "10/08" tháng/ngày) và 9.5 (màn 22, Nhật ký thao tác:
đang 0 = MM/DD/YYYY). Chấm UI/UX AP4I mục 3.2 + chủ máy chốt T-B18 "ngày hiện ngày/tháng (08/10)". Mỗi biến thể = bản R0 vừa dựng
+ DateFmt = v ở cả hai bảng — CHỈ ĐỂ ĐO, không phát hành. Chụp màn 10 và 22 rồi soi bằng mắt.
    python thi_nghiem_datefmt.py 1 2 5 7"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')

RA = HERE + '/kiem-H/datefmt'
BANG = (('10', '9', '2'), ('22', '9', '5'))          # màn, Type, SubType


def dung(v):
    import ui_kit_v28 as K
    from ui_kit_v28 import W
    nguon = json.load(open(HERE + '/dung_R0.json', encoding='utf-8'))['ban']
    import ban_thu_tcp_rong as TR
    kit = TR.tcp_rong(K.Kit28(src=nguon, kiem_nguon=False))     # R0 thu hẹp TCP -> bộ thử không ghi được T3.NEN
    for sid, ty, st in BANG:
        kit.flush()
        chi_so = [i for i, (e, _) in enumerate(W.elements_of(kit.ini, sid))
                  if (W.getk(bytes(e), 'Type'), W.getk(bytes(e), 'SubType')) == (ty, st)]
        if len(chi_so) != 1:
            raise SystemExit('màn %s: %d bảng %s.%s' % (sid, len(chi_so), ty, st))
        kit.op('set_prop', sid=sid, index=chi_so[0], props={'DateFmt': v})
    return kit.save('%s/nap/T-DATE%d.dpa' % (HERE, v))


def main():
    import kiem_be as KB
    C, T3 = KB.C, KB.T3
    os.makedirs(RA, exist_ok=True)
    for v in [int(x) for x in sys.argv[1:]] or [1, 5, 7]:
        o, _ = dung(v)
        b = KB.t_exact.dpa_build(o)
        if not b.get('build'):
            print('DateFmt %d: dịch lỗi %s' % (v, str(b)[:200]))
            continue
        C.STATE = T3.STATE
        C.bat(b['build'])
        try:
            KB.man(2, 2.5)
            for a_, v_ in T3.NEN:
                C.ghi(a_, v_)
            time.sleep(1.5)
            # bộ ghi H0001 (bảng màn 10) lấy mẫu 12,5 s khi $942.0 = 1 -> giữ bit ~40 s để có 3 dòng; nhật ký thao tác 22 có dòng
            # nhờ các lần ghi T3.NEN / đổi màn ở trên
            for _ in range(20):
                C.ghi('W40058', 1)                 # macro đồng hồ chép W40058 (firmware setTrendSample) -> $942 (ui_g4h MACRO_DH)
                time.sleep(2.0)
            print('  $942 =', C.doc('$942'))
            for sid, _, _ in BANG:
                KB.man(2, 1.2)
                KB.man(int(sid), 2.0)
                C.chup(RA, 'df%d_man%s' % (v, sid))
        finally:
            C.tat()
        print('DateFmt %d: chụp xong' % v)


if __name__ == '__main__':
    main()
