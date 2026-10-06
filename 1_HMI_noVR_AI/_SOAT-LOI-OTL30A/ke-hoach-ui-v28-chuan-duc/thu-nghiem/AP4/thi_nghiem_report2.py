# -*- coding: utf-8 -*-
"""Thí nghiệm PH-86b (L33): nút Report List 12.7 (9:28, Style 256) vẽ viền VUÔNG xám đè khung bo của ảnh mặt, dù BorderColor và màu
state đã là màu thẻ. Trên BẢN SAO AP4A, chép 9:28 bốn lần xuống dòng dưới (y 420) với Style 257…260 (byte cao 256 = thiết bị lưu, byte thấp = hình dáng?), dịch + chụp màn 9 trên HMIApp.
Bản nào dịch được và mất viền vuông thì dùng.  python thi_nghiem_report2.py"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(HERE)
MCP = 'F:/Project/112_Quanly/mcp-dpa'
for p_ in (MCP + '/emu', MCP, TN, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script'):
    sys.path.insert(0, p_)
import ui_kit_v28 as K  # noqa: E402

BAN = json.load(open(HERE + '/dung_AP4A.json', encoding='utf-8'))['ban']
OUT = HERE + '/OTL30A-T-REPORT2.dpa'
BIEN = [(256, 20, 250), (257, 520, 250), (258, 20, 350), (259, 520, 350), (260, 20, 440)]   # lần 1 (0, 1, 2, 4): cả 4 "HMI does not support SMC card"
# lần 2 đặt đè thẻ màn 9 — khó đọc; lần 3 đặt ở vùng trống màn 30 (dưới thẻ $M44), 302 × 56 như 9:28


def dung():
    k = K.Kit28(src=BAN, kiem_nguon=False)
    goc = k.idx('9', '5')
    for st, x, y in BIEN:
        i = k.op('copy_element', sid='9', index=goc, to_screen='30', x=x, y=y)['to']['index']
        k.hop('30', i, (x, y, x + 302, y + 56))
        k.op('set_prop', sid='30', index=i, props={'Style': st})
    if os.path.exists(OUT):
        os.remove(OUT)
    print(k.save(OUT))


def main():
    import t_exact
    import chay_T as C
    dung()
    b = t_exact.dpa_build(OUT)
    print('build', bool(b.get('build')), str(b)[:300] if not b.get('build') else '')
    if not b.get('build'):
        return
    C.bat(b['build'])
    try:
        C.man(2, 2.0)
        C.man(30, 2.0)
        C.chup(HERE + '/T-REPORT2', 'man30')
    finally:
        C.tat()


if __name__ == '__main__':
    main()
