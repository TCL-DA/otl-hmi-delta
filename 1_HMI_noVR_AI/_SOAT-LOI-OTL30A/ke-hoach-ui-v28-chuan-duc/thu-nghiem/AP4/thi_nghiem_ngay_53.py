# -*- coding: utf-8 -*-
"""L42 (đợt D, ĐNTĐ-53): ô ngày 5.3 của màn 15 v26 có DataFmt=1 (MM/DD/YY). Đo DataFmt 0…7 hiện thế nào trên HMIApp: bản thử chép
15:3 tám lần lên màn 15 của AP4C (file thử riêng), chụp màn 15.
    python thi_nghiem_ngay_53.py   -> thu-nghiem/AP4/ngay53/man15.png"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

C, T3, t_exact = KB.C, KB.T3, KB.t_exact
RA = HERE + '/ngay53'


def main():
    ban = json.load(open(HERE + '/dung_AP4C.json', encoding='utf-8'))['ban']
    head, ini = W.decode(ban)
    i = [n for n, (el, _s) in enumerate(W.elements_of(ini, '15')) if W.getk(bytes(el), 'nPartsID') == '3'][0]
    for f in range(8):
        ini, r = W._op_copy_element(ini, '15', i, to_screen='15', x=120, y=20 + 60 * f, props={'DataFmt': f, 'Width': 200, 'Height': 40})
    os.makedirs(RA, exist_ok=True)
    out = RA + '/T-NGAY53.dpa'
    W.save(out, head, ini, src=ban)
    b = t_exact.dpa_build(out)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        KB.man(2, 2.5)
        KB.man(15, 2.5)
        C.chup(RA, 'man15')
    finally:
        C.tat()
    print('xong')


if __name__ == '__main__':
    main()
