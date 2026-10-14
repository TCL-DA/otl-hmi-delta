# -*- coding: utf-8 -*-
"""Z55 — SOI ĐIỂM ẢNH màn 36 (Cấu hình máy) + dải 'Máy chưa cấu hình' màn 2, hai ngôn ngữ, bằng emu_lint_chu (tương phản < 3 : 1).
Trạng thái: chưa cấu hình (dải hiện, dòng 'Chưa lưu'), đã lưu, từ chối (dòng đỏ).
    python soi_cau_hinh_emu.py <bản biên dịch> <thư mục ảnh>"""
import json
import os
import sys
import time
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402

BUILD, RA = sys.argv[1], sys.argv[2]
os.makedirs(RA, exist_ok=True)
KQ = []


def kiem(ten, r):
    yeu = r.get('yeu') or r.get('loi') or r.get('hop_yeu') or []
    dat = not yeu
    KQ.append({'muc': ten, 'dat': dat, 'ct': str(yeu)[:300]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, '' if dat else ' — %s' % (yeu,)), flush=True)


def main():
    prof = json.load(open('F:/Project/112_Quanly/mcp-dpa/emu/m_profile_30kg.json', encoding='utf-8'))
    prof['62'] = 0
    pj = os.path.join(RA, 'm_profile_soi.json')
    json.dump(prof, open(pj, 'w', encoding='utf-8'))
    E.emu_start(build=BUILD, state='_soi_cau_hinh', fresh_state=True, m_profile=pj)
    time.sleep(22)
    try:
        E.emu_write('$955', [2026])
        time.sleep(5)
        for lang, ten in ((1, 'vi'), (0, 'en')):
            E.emu_write('W40057', [lang])          # byte thấp W40057 = ngôn ngữ ($M1535 không ghi được qua TCP — P12)
            time.sleep(3)
            E.emu_write('$M62', [0])
            time.sleep(2)
            E.emu_screen(2); time.sleep(2.5)
            kiem('màn 2 chưa cấu hình (%s)' % ten, E.emu_lint_chu(screen_id=2, out_png=os.path.join(RA, 'm2_%s.png' % ten)))
            E.emu_screen(9); time.sleep(2.5)
            kiem('màn 9 có ô Cấu hình (%s)' % ten, E.emu_lint_chu(screen_id=9, out_png=os.path.join(RA, 'm9_%s.png' % ten)))
            E.emu_screen(36); time.sleep(2.5)
            kiem('màn 36 nháp chưa lưu (%s)' % ten, E.emu_lint_chu(screen_id=36, out_png=os.path.join(RA, 'm36_nhap_%s.png' % ten)))
            E.emu_write('$M62', [36604])
            time.sleep(2.5)
            kiem('màn 36 đã cấu hình (%s)' % ten, E.emu_lint_chu(screen_id=36, out_png=os.path.join(RA, 'm36_da_%s.png' % ten)))
            E.emu_write('$458', [1]); E.emu_write('$455', [0]); E.emu_write('$459', [1])
            time.sleep(2.5)
            kiem('màn 36 từ chối, dòng đỏ (%s)' % ten, E.emu_lint_chu(screen_id=36, out_png=os.path.join(RA, 'm36_tu_choi_%s.png' % ten)))
            E.emu_shot(os.path.join(RA, 'm36_tu_choi_%s_toan.png' % ten))
            E.emu_write('$459', [2])
            time.sleep(1.5)
    finally:
        E.emu_stop()
    n = sum(1 for k in KQ if k['dat'])
    print('KET QUA: DAT %d / %d' % (n, len(KQ)))
    sys.exit(0 if n == len(KQ) else 1)


if __name__ == '__main__':
    main()
