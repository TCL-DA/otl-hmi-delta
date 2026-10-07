# -*- coding: utf-8 -*-
"""08/10/2026 — tiếp T-B16: CurveStyle 2…5 KHÔNG vẽ gì (chỉ 0 = đường, 1 = bậc thang). Thử cách khác để bỏ gai từ 0:
đặt đáy thang riêng kênh 7 LineCurveMin7 = 1 (0,1 °C) -> giá trị 0 giữa các mốc nằm NGOÀI dải. Nếu Delta bỏ điểm ngoài dải thì chỉ còn
đoạn cam trùng đường BT trong 15 s giữ mốc (vạch đánh dấu), không còn gai.
  T-B16m1: LineCurveMin7 = 1                    (đường, dày 2 như bản phát hành)
  T-B16m2: LineCurveMin7 = 1, CurveWidth7 = 6   (vạch đậm dễ thấy)
    python thi_nghiem_b16b_cat_day.py dung | do      -> nap/T-B16m*.dpa ; kiem-H/b16b/"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
import thi_nghiem_b16_cham_moc as B  # noqa: E402

BIEN = {'m1': {'LineCurveMin7': 1}, 'm2': {'LineCurveMin7': 1, 'CurveWidth7': 6}}
B.KIEU = list(BIEN)
B.RA = HERE + '/kiem-H/b16b'
B.ban = lambda k: HERE + '/nap/T-B16%s.dpa' % k


def dung():
    for k, dat in BIEN.items():
        kit = B.K.Kit28(src=B.SRC, kiem_nguon=False)
        kit.flush()
        for sid, pid in B.DO_THI.items():
            items, n = [], 0
            for e, sts in B.W.elements_of(kit.ini, sid):
                e, sts = bytes(e), [bytes(s) for s in sts]
                if B.W.getk(e, 'nPartsID') == pid:
                    if B.W.getk(e, 'MemPos7') != '12' or B.W.getk(e, 'LineCurveMin7') != '0':
                        raise SystemExit('%s:%s kênh 7 không như AP4I' % (sid, pid))
                    for kk, v in dat.items():
                        e = B.W.setk(e, kk, v)
                    n += 1
                items.append((e, sts))
            if n != 1:
                raise SystemExit('màn %s không thấy đồ thị' % sid)
            kit.ini = B.W._rebuild_screen(kit.ini, sid, items)
        o, h = kit.save(B.ban(k))
        print('T-B16%s -> %s %s' % (k, os.path.basename(o), h))


if __name__ == '__main__':
    {'dung': dung, 'do': B.do}[sys.argv[1] if len(sys.argv) > 1 else 'dung']()
