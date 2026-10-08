# -*- coding: utf-8 -*-
"""08/10/2026 — GĐ0 kế hoạch tài khoản (T-ACC-09): lớp chạm phủ trên nút có ẩn / hiện theo bit được không, và khi ẩn thì chạm có
xuyên xuống nút bên dưới không. CHỈ ĐO trên bản sao AP4I.
  T-ACC9 = AP4I + một nút chép từ 6:172 (đi màn, cấp 0) đặt ĐÈ lên nút "Sau" 6:153 (đi màn 12), đổi đích -> màn 15 (đăng nhập),
  VisibleVar = $734.0 (VisibleCondition = 1 có sẵn: hiện khi bit = 0, đo AP4F).
  Đạt khi: $734 = 0 (lớp hiện) -> chạm -> màn 15 ; $734 = 1 (lớp ẩn) -> chạm -> màn 12.
    python thi_nghiem_acc9_lop_cham.py dung | do"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

SRC = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1007-v28-AP4I.dpa'
BAN = HERE + '/nap/T-ACC9.dpa'
RA = HERE + '/kiem-H/acc9'
BIT = '$734'
NUT = (648, 8, 70, 70)                                # 6:153 "Sau" -> màn 12


def dung():
    kit = K.Kit28(src=SRC, kiem_nguon=False)
    kit.flush()
    i0 = kit.idx('6', '172')
    e = bytes(W.elements_of(kit.ini, '6')[i0][0])
    if W.getk(e, 'GoToScreenID') != '2' or W.getk(e, 'VisibleCondition') != '1':
        raise SystemExit('6:172 không như AP4I')
    r = kit.op('copy_element', sid='6', index=i0, to_screen='6', x=NUT[0], y=NUT[1],
               props={'GoToScreenID': '15', 'Width': NUT[2], 'Height': NUT[3]})
    kit.chen_khoa('6', r['to']['index'], 'VisibleVar', BIT + '.0')    # nút đi-màn gốc không có khoá ẩn / hiện -> chèn sau khi chép
    o, h = kit.save(BAN)
    print('T-ACC9 ->', os.path.basename(o), h, r['to'])


def do():
    import kiem_be as KB
    C, T3 = KB.C, KB.T3
    os.makedirs(RA, exist_ok=True)
    b = KB.t_exact.dpa_build(BAN)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % str(b)[:400])
    kq = {}
    C.STATE = T3.STATE
    C.bat(b['build'])
    tam = (NUT[0] + NUT[2] // 2, NUT[1] + NUT[3] // 2)
    try:
        for bit, ten in ((0, 'lop_hien'), (1, 'lop_an')):
            KB.man(6, 2.5)
            C.ghi(BIT, bit)
            time.sleep(1.5)
            C.chup(RA, '%s_truoc' % ten)
            C.cham(*tam, cho=2.0)
            kq[ten] = {'bit': bit, 'man_sau_cham': KB.w22()}
            C.chup(RA, '%s_sau' % ten)
    finally:
        C.tat()
    kq['dat'] = kq['lop_hien']['man_sau_cham'] == 15 and kq['lop_an']['man_sau_cham'] == 12
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False))


if __name__ == '__main__':
    {'dung': dung, 'do': do}[sys.argv[1] if len(sys.argv) > 1 else 'dung']()
