# -*- coding: utf-8 -*-
"""Xuất i18n/nguon.tsv + 12 file dịch -> MỘT sheet Excel 14 cột cho người bản ngữ soát (Z64).
Cột 'dài‖ngắn': ô hẹp trên HMI dùng bản ngắn — ghi rõ để người soát thấy. Không ghi đè file đã có (thêm giờ vào tên).
    python i18n_xuat_excel.py"""
import datetime
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

import ui_da_ngon_ngu as N

COT = [('vi', 'Tiếng Việt')] + [(ma, '%s (%s)' % (ten, en)) for _, ma, ten, en, _ in N.LANGS]


def xuat(ra):
    nguon = [d.split('\t') for d in open(os.path.join(N.I18N, 'nguon.tsv'), encoding='utf-8').read().splitlines()[1:]]
    bd = N.BangDich()
    wb = Workbook()
    ws = wb.active
    ws.title = 'Ban dich'
    ws.append(['Số', 'English (gốc)'] + [t for _, t in COT])
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor='44403C')
    for r in nguon:
        so = int(r[0])
        hang = [so, r[5].replace('¶', '\n'), r[6].replace('¶', '\n')]
        for ma, _ in COT[1:]:
            t = bd.dich[ma].get(so)
            hang.append(('' if t is None else t.replace('¶', '\n').replace('‖', '\n[ô hẹp: ') + (']' if t and '‖' in t else '')))
        ws.append(hang)
    ws.freeze_panes = 'C2'
    ws.column_dimensions['A'].width = 6
    for k in range(2, len(COT) + 3):
        ws.column_dimensions[ws.cell(1, k).column_letter].width = 34
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical='top')
    wb.save(ra)
    return ra, len(nguon)


if __name__ == '__main__':
    p = os.path.join(N.I18N, 'BAN-DICH-14-NGON-NGU.xlsx')
    if os.path.exists(p):
        p = p.replace('.xlsx', '_%s.xlsx' % datetime.datetime.now().strftime('%y%m%d-%H%M%S'))
    print(xuat(p))
