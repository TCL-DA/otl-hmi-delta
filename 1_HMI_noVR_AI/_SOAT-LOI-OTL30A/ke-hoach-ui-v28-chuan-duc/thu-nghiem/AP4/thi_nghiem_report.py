# -*- coding: utf-8 -*-
"""Thí nghiệm PH-86 (L33): bản AP4A không biên dịch được — DIAScreen báo "HMI does not support SMC card" sau phần tử Report List 12.7
(9:5) vừa đổi mặt. Trên BẢN SAO AP3b, chép 9:5 năm lần, mỗi bản một bước của P._nut_trong + đổi mặt; một lần dịch, đọc bảng Output.
    python thi_nghiem_report.py"""
import os, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
MCP = 'F:/Project/112_Quanly/mcp-dpa'
for p_ in (MCP + '/emu', MCP, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script'):
    sys.path.insert(0, p_)
import ui_kit_v28 as K  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
import dia_compile as D  # noqa: E402

BAN = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1006-v28-AP3b.dpa'
OUT = HERE + '/OTL30A-T-REPORT.dpa'
BIEN = [('a_chi-doi-hop', 20), ('b_style3', 120), ('c_usebmptext', 220), ('d_anh', 320), ('e_chu-rong', 420)]


def dung():
    k = K.Kit28(src=BAN, kiem_nguon=False)
    goc = k.idx('9', '5')
    for n, (ten, x) in enumerate(BIEN):
        i = k.op('copy_element', sid='9', index=goc, to_screen='9', x=x, y=500)['to']['index']
        k.hop('9', i, (x, 500, x + 90, 556))
        if n >= 1:
            k.op('set_prop', sid='9', index=i, props={'Style': 3})
        if n >= 2:
            k.chen_khoa('9', i, 'UseBMPText', 0)
        if n >= 3:
            k.dat_anh('9', i, k.mat_anh('thu_report', 90, 56, lambda d, S: P._khung(d, S, 90, 56, 'card', 'line-ctrl', 1, 6), nen='card'))
        if n >= 4:
            k.text('9', i, en='', vi='')
    if os.path.exists(OUT):
        os.remove(OUT)
    print(k.save(OUT))


def main():
    dung()
    try:
        D.compile_dpa(OUT, close=False, log=lambda s: None, wait_build=240)
        print('BIEN DICH DUOC')
    except RuntimeError as e:
        print('loi bien dich:', e)
    pid = D.dia_pids()[0]
    o = subprocess.run(['powershell', '-NoProfile', '-File', HERE.replace('/', '\\') + '\\..\\..\\..\\..\\..\\..\\..\\..\\Users\\truon\\AppData\\Local\\Temp\\x.ps1'],
                       capture_output=True, text=True) if False else None
    return pid


if __name__ == '__main__':
    print('PID', main())
