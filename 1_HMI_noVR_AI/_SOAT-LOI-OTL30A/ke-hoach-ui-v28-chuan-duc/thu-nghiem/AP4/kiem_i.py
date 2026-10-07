# -*- coding: utf-8 -*-
"""L49 (07/10/2026 tối): kiểm bản phát hành AP4I trên HMIApp bằng chính bài đo của bản thử T-B12 (xoá đồ thị) và T-B13 (tự giãn).
Bài T-B12 dò đường BT theo màu CŨ (21, 101, 192) và chu kỳ 9 s — AP4I mang màu T-B14 (BT 24, 40, 210) và chu kỳ 12,5 s, nên dò lại
màu mới và ghi lâu hơn (75 s ~ 6 mẫu). Ca phá: chạy bài dò màu cũ trên AP4I phải KHÔNG thấy đường BT (chứng minh bài đo đổi đúng).
    python kiem_i.py            -> kiem-H/i/ket-qua.json"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import kiem_be as KB  # noqa: E402
import ui_g4b as G4B  # noqa: E402

RA = HERE + '/kiem-H/i'
BT_MOI, BT_CU = (24, 40, 210), (21, 101, 192)


Y_DO = (156, 500)        # L49: bỏ hàng chú giải y ≈ 141 (ô màu BT x 382…403, RoR x 514…535 làm bài đo cũ báo nhầm)


def nhip(im, mau, sai=25):
    """(x trái, x phải) của đường có màu `mau` trong vùng vẽ màn 2, dưới hàng chú giải."""
    px = im.load()
    xs = [x for x in range(12, 714) for y in range(Y_DO[0], Y_DO[1], 2)
          if all(abs(px[x, y][i] - mau[i]) < sai for i in range(3))]
    return (min(xs), max(xs)) if xs else None


def xoa(C):
    kq = {}
    C.man(2, 2.5)
    C.ghi('W40061', 1500)
    C.ghi('W40054', 0)
    C.ghi('W40058', 1)
    time.sleep(75)
    a = C.chup(RA, 'i1_truoc-xoa')
    kq['truoc_xoa'], kq['ca_pha_mau_cu'] = nhip(a, BT_MOI), nhip(a, BT_CU)
    C.ghi('W40058', 0)
    C.ghi('W40054', 1)
    time.sleep(4)
    kq['sau_xoa'] = nhip(C.chup(RA, 'i2_sau-xoa'), BT_MOI)
    C.ghi('W40054', 0)
    C.ghi('W40058', 1)
    time.sleep(30)
    kq['me_moi'] = nhip(C.chup(RA, 'i3_me-moi'), BT_MOI)
    C.ghi('W40058', 0)
    tr, sx, mm = kq['truoc_xoa'], kq['sau_xoa'], kq['me_moi']
    kq['dat'] = bool(tr and tr[1] - tr[0] > 10 and (sx is None or sx[1] - sx[0] < 3) and mm and mm[1] - mm[0] < tr[1] - tr[0]
                     and kq['ca_pha_mau_cu'] is None)
    return kq


def main():
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    os.makedirs(RA, exist_ok=True)
    o = G4B.out_cua('I')
    b = t_exact.dpa_build(o)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        kq = {'ban': os.path.basename(o), 'xoa': xoa(C)}
    finally:
        C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False))
    import thi_nghiem_b13 as B13                       # bài tự giãn: đọc $944/$946…$949, không phụ thuộc màu
    B13.OUT, B13.RA = o, HERE + '/kiem-H/i13'
    B13.do()


if __name__ == '__main__':
    main()
