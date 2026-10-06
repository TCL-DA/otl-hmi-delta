# -*- coding: utf-8 -*-
"""L38: "chạm treo" — sau khi chạm nút chuyển màn trên màn 13, lần sau mở lại 13 thì chạm chỗ khác vẫn ra màn đích cũ? So bản AP4B với
v26 gốc (cùng nút goto 12 của màn 13, ở toạ độ riêng của từng bản). Chỉ ĐO.   python thi_nghiem_man13b.py"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(HERE)
MCP = 'F:/Project/112_Quanly/mcp-dpa'
for p_ in (MCP + '/emu', MCP, TN, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script'):
    sys.path.insert(0, p_)
import t_exact  # noqa: E402
import chay_T as C  # noqa: E402
import test_ap3 as T3  # noqa: E402

BAN = {'AP4B': (json.load(open(HERE + '/dung_AP4B.json', encoding='utf-8'))['ban'], (599, 43), (51, 43), (507, 43), (683, 43)),
       'v26': ('F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v26.dpa', (784, 400), (986, 64), (986, 152), (972, 400))}


def chuoi_dai(ten, truoc, ve, sau):
    """Đúng chuỗi kiem_be.dot_b lượt 2–4."""
    kq = []
    for nen, d in ((6, sau), (12, truoc), (12, sau), (13, truoc), (6, ve)):
        C.man(nen, 1.5)
        C.cham(*d, cho=0.2)
        kq.append('%d->%s' % (nen, w()))
    C.man(13, 1.5)
    C.cham(*ve, cho=0.2)
    kq.append('mở 13, Vận hành -> %s' % w())
    print('%s CHUỖI DÀI: %s' % (ten, ' · '.join(kq)), flush=True)


def w():
    time.sleep(1.5)
    return C.doc('W40022')[0]


def main():
    for ten, (f, truoc, ve, lam_moi, sau) in BAN.items():
        b = t_exact.dpa_build(f)
        C.STATE = T3.STATE
        C.bat(b['build'])
        try:
            C.man(2, 2.5)
            chuoi_dai(ten, truoc, ve, sau)
            C.man(2, 1.5)
            C.man(13, 1.5)
            C.cham(*truoc, cho=0.2)
            a1 = w()
            C.man(13, 1.5)
            C.cham(*lam_moi, cho=0.2)
            a2 = w()
            C.cham(*ve, cho=0.2)
            a3 = w()
            C.man(12, 1.5)
            C.man(13, 1.5)
            C.cham(*ve, cho=0.2)
            a4 = w()
            print('%s: 13 "Trước" -> %s · mở lại 13, chạm Làm mới -> %s · chạm Vận hành -> %s · (qua 12) mở 13, chạm Vận hành -> %s'
                  % (ten, a1, a2, a3, a4), flush=True)
        finally:
            C.tat()


if __name__ == '__main__':
    main()
