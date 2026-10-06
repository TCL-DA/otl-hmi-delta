# -*- coding: utf-8 -*-
"""L41: đo lại riêng lỗi "màn 23: Thao tác -> 22" của kiem_c.py (bước ngay sau chạm nút điều hướng màn nền — nghi PH-100).
Ba cách vào màn 23 rồi chạm tab Thao tác: (a) C.man(23) thẳng; (b) như kiem_c (màn phụ 21 -> nút Cảnh báo -> 23); (c) như (b) nhưng
chạm vùng trống trung tính trước. Mỗi cách 2 lần."""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402

C, L, T3, t_exact = KB.C, KB.L, KB.T3, KB.t_exact
tam, man, w22 = KB.tam, KB.man, KB.w22
TRUNG_TINH = (850, 400)                                     # vùng trống dưới thẻ xác nhận màn 23


def main():
    b = t_exact.dpa_build(json.load(open(HERE + '/dung_AP4C.json', encoding='utf-8'))['ban'])
    C.STATE = T3.STATE
    C.bat(b['build'])
    kq = []
    try:
        man(2, 2.5)
        for a_, v_ in T3.NEN:
            C.ghi(a_, v_)
        for lan in range(2):
            for cach in ('a', 'b', 'c'):
                if cach == 'a':
                    man(23, 2.0)
                else:
                    man(2, 1.5)
                    man(21, 1.5)
                    C.cham(*tam(L['nav'][2]), cho=2.2)
                    if cach == 'c':
                        C.cham(*TRUNG_TINH, cho=1.0)
                truoc = w22()
                C.cham(*tam(L['cb.tab'][2]), cho=1.8)
                kq.append((lan, cach, truoc, w22()))
                print('lan %d cach %s: truoc %s -> sau cham Thao tac %s' % (lan, cach, truoc, w22()), flush=True)
    finally:
        C.tat()
    json.dump(kq, open(HERE + '/kiem-C/tab23.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
