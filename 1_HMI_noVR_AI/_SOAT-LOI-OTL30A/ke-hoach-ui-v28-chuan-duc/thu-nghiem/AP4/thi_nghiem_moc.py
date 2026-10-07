# -*- coding: utf-8 -*-
"""07/10/2026 (L48, chủ máy duyệt "chấm mốc lên giản đồ"): đo ánh xạ kênh đồ thị 9.1 -> word của bộ ghi 1 trên HMIApp.
Bản T-MOC = T-B10 + bộ ghi 1 đọc $600 x 17 (macro đồng hồ đã chép W40060..69 -> $600..609, W40044..48 -> $610..614,
W40058 -> $615, W40049 -> $616) + đồ thị 2:77 bật cả 10 kênh, mỗi kênh một màu. Trên HMIApp: word k của $600.. = 20*(k+1) °C
(x10) bằng cách ghi thẳng W4xxxx (macro chép sang $6xx), bật ghi đồ thị (W40058 = 1), chờ vài mẫu, chụp, dò mức từng màu.
Chỉ ĐO — không phải bản phát hành.
    python thi_nghiem_moc.py dung   -> nap/T-MOC_nap.dpa
    python thi_nghiem_moc.py do     -> kiem-H/moc/ket-qua.json + ảnh"""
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

SRC = HERE + '/nap/T-B10_nap.dpa'
OUT = HERE + '/nap/T-MOC_nap.dpa'
RA = HERE + '/kiem-H/moc'
# 10 màu dễ tách (R, G, B); DIAScreen lưu BGR: giá trị = R + G*256 + B*65536
MAU = [(255, 0, 0), (0, 160, 0), (0, 0, 255), (255, 140, 0), (160, 0, 200), (0, 200, 200), (120, 70, 20), (255, 0, 160),
       (110, 110, 0), (0, 90, 120)]
NGUON = [('W%d' % (40060 + i), '$%d' % (600 + i)) for i in range(10)] + [('W%d' % (40044 + i), '$%d' % (610 + i)) for i in range(5)] + \
        [('W40058', '$615'), ('W40049', '$616')]


def dung():
    k = K.Kit28(src=SRC, kiem_nguon=False)
    k.flush()
    for cu, moi in ((b'ReadVar01={Link2}1@W40060\r\n', b'ReadVar01=$600\r\n'), (b'ReadMemLen01=10\r\n', b'ReadMemLen01=17\r\n')):
        if k.ini.count(cu) != 1:
            raise SystemExit('không thấy đúng 1 dòng %r' % cu)
        k.ini = k.ini.replace(cu, moi)
    items = []
    for e, sts in W.elements_of(k.ini, '2'):
        e = bytes(e)
        if W.getk(e, 'nPartsID') == '77':
            for i, (r, g, b) in enumerate(MAU, 1):
                e = W.setk(e, 'CurveEnable%d' % i, 1)
                e = W.setk(e, 'CurveColor%d' % i, r + g * 256 + b * 65536)
                e = W.setk(e, 'CurveWidth%d' % i, 3)
        items.append((e, [bytes(s) for s in sts]))
    k.ini = W._rebuild_screen(k.ini, '2', items)
    o, h = k.save(OUT)
    print('T-MOC -> %s %s' % (os.path.basename(o), h))


def do():
    import kiem_be as KB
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
        for w, _o in NGUON:
            if w != 'W40058':
                C.ghi(w, 200 * (NGUON.index((w, _o)) + 1))       # word k = 20*(k+1) °C x10
        C.ghi('W40058', 1)
        time.sleep(3)
        kq['doc_lai'] = {o: C.doc(o)[0] for _w, o in NGUON}
        time.sleep(40)
        im = C.chup(RA, 'moc_2')
        px = im.load()
        for i, (r, g, b) in enumerate(MAU, 1):
            ys = [y for y in range(95, 500) for x in range(60, 700, 3)
                  if abs(px[x, y][0] - r) < 30 and abs(px[x, y][1] - g) < 30 and abs(px[x, y][2] - b) < 30]
            kq['kenh%d' % i] = {'diem': len(ys), 'y_trung_vi': sorted(ys)[len(ys) // 2] if ys else None}
        C.ghi('W40058', 0)
    finally:
        C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    {'dung': dung, 'do': do}[sys.argv[1] if len(sys.argv) > 1 else 'dung']()
