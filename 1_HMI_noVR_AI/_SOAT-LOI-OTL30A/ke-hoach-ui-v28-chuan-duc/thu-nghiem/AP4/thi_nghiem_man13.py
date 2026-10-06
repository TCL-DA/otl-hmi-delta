# -*- coding: utf-8 -*-
"""L38: thí nghiệm lỗi "màn 13: chạm Vận hành / So sánh ra màn 12" (kiem_be.py B lượt 2–4). Đọc W40022 theo thời gian sau khi mở 13
(từ màn 2 và từ màn 6), chụp trước / sau chạm. Chỉ ĐO.  python thi_nghiem_man13.py"""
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
import ui_kit_v28 as K  # noqa: E402

L = K.L
RA = HERE + '/T-MAN13'


def theo(nhan, giay=4.0):
    ds, t0 = [], time.time()
    while time.time() - t0 < giay:
        ds.append(C.doc('W40022')[0])
        time.sleep(0.25)
    print(nhan, ds, flush=True)
    return ds


def main():
    os.makedirs(RA, exist_ok=True)
    dung = json.load(open(HERE + '/dung_AP4B.json', encoding='utf-8'))
    b = t_exact.dpa_build(dung['ban'])
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        C.man(2, 2.5)
        for a_, v_ in T3.NEN:
            C.ghi(a_, v_)
        print('W40016 =', C.doc('W40016')[0], 'W40221..30 =', C.doc('W40221', 10))
        # chuỗi đúng như kiem_be.dot_b: lật trang bằng nút rồi mới mở 13
        tam = lambda h: ((h[0] + h[2]) // 2, (h[1] + h[3]) // 2)
        for nen, hop in ((6, L['trang-sau']), (12, L['trang-truoc']), (12, L['trang-sau']), (13, L['trang-truoc']), (6, L['ve'])):
            C.man(nen, 1.5)
            C.cham(*tam(hop), cho=1.5)
            print('  man %d cham %s -> %s' % (nen, hop, C.doc('W40022')[0]), flush=True)
        C.man(13, 0.3)
        theo('CHUỖI: mở 13 sau lật trang:')
        C.chup(RA, 'chuoi_sau-mo')
        C.cham(*tam(L['ve']), cho=0.2)
        theo('CHUỖI: chạm Vận hành trên 13:')
        C.chup(RA, 'chuoi_sau-van-hanh')
        for tu in (2, 6, 12):
            C.man(tu, 1.5)
            C.man(13, 0.3)
            theo('mở 13 từ %d:' % tu)
            C.chup(RA, 'tu%d_sau-mo' % tu)
            C.cham(507, 43, cho=0.2)                         # Làm mới — không chuyển màn
            theo('  sau chạm Làm mới:', 2.0)
        C.man(13, 1.5)
        C.cham(51, 43, cho=0.2)
        theo('chạm Vận hành trên 13:')
        C.chup(RA, 'sau-van-hanh')
    finally:
        C.tat()


if __name__ == '__main__':
    main()
