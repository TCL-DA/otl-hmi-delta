# -*- coding: utf-8 -*-
"""L42 (ĐNTĐ-66): bảng 11.2 "Đang có" màn 23 — ShowDate=0 KHÔNG ẩn ngày trên HMIApp (ảnh kiem-C/e_23_VI.png). Thử 3 biến thể trên
bản AP4C (chỉ sửa phần tử 11.2, file thử riêng), mỗi biến thể dịch + HMIApp + chụp vùng bảng:
  A  ShowTime=1 ShowDate=0 TimeFmt=1      B  ShowDate=0 DateFmt=0 TimeFmt=0      C  ShowTime=0 ShowDate=1 (đối chứng: chỉ ngày)
    python thi_nghiem_cot_112.py   -> thu-nghiem/AP4/cot112/*.png"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

C, T3, t_exact = KB.C, KB.T3, KB.t_exact
RA = HERE + '/cot112'
BIEN = {'A': {'ShowTime': 1, 'ShowDate': 0, 'TimeFmt': 1, 'ColWidth2': 160},
        'B': {'ShowDate': 0, 'DateFmt': 0, 'TimeFmt': 0, 'ColWidth2': 160},
        'C': {'ShowTime': 0, 'ShowDate': 1, 'ColWidth2': 160}}


def main():
    ban = json.load(open(HERE + '/dung_AP4C.json', encoding='utf-8'))['ban']
    head, ini = W.decode(ban)
    i = [n for n, (el, _s) in enumerate(W.elements_of(ini, '23')) if W.getk(bytes(el), 'Type') == '11' and W.getk(bytes(el), 'SubType') == '2'][0]
    os.makedirs(RA, exist_ok=True)
    for ten, props in BIEN.items():
        ini2, _ = W._op_set_prop(ini, '23', i, props)
        out = RA + '/T-COT112-%s.dpa' % ten
        W.save(out, head, ini2, src=ban)
        b = t_exact.dpa_build(out)
        if not b.get('build'):
            print(ten, 'dich loi', b)
            continue
        C.STATE = T3.STATE
        C.bat(b['build'])
        try:
            KB.man(2, 2.5)
            for a_, v_ in T3.NEN:
                C.ghi(a_, v_)
            KB.man(23, 2.0)
            C.ghi('W40041', 410)
            time.sleep(3.0)
            im = C.chup(RA, 'bang_%s' % ten)
            im.crop((8, 92, 718, 250)).save(RA + '/zoom_%s.png' % ten)
            print(ten, props, 'chup xong', flush=True)
        finally:
            C.tat()


if __name__ == '__main__':
    main()
