# -*- coding: utf-8 -*-
"""Web 6081 nhiều ngôn ngữ (21/10/2026) — sinh vào noVNC/i18n/:
  · <mã>.js: window.DICH (câu gốc tiếng Việt -> câu dịch; từ i18n/web_nguon.tsv + i18n/web/<mã>.tsv, số cố định như HMI)
             + window.MA_DICH (mã trạng thái / lỗi -> câu cảnh báo CỦA HMI ở khe ngôn ngữ đó, đọc từ bảng cảnh báo .dpa đã Z64)
  · co/<mã>.png: cờ 72 × 48 (hiện 36 × 24) cùng hình cờ cửa sổ chọn ngôn ngữ HMI (Z65; Ả Rập = UAE).
Chạy lại sau khi sửa tsv web hoặc dựng lại .dpa:   python i18n_web_xuat.py <ZOOM … -NN.dpa>"""
import json
import os
import re
import sys

import ui_chon_ngon_ngu as Z65
import ui_da_ngon_ngu as Z64

HERE = os.path.dirname(os.path.abspath(__file__))
I18N = os.path.join(HERE, 'i18n')
WEB = 'F:/Project/112_Quanly/noVNC/i18n'
KHE = {'en': 0, 'vi': 1}
KHE.update({ma: khe for khe, ma, *_ in Z64.LANGS})
_CO_KHE = {khe: ma_co for khe, ma_co, *_ in Z65.DS}                 # khe -> mã hình cờ của Z65
CO = {ma: _CO_KHE[khe] for ma, khe in KHE.items()}


def _doc_tsv(p):
    d = {}
    if os.path.exists(p):
        for dong in open(p, encoding='utf-8').read().splitlines():
            if '\t' in dong and dong[:1].isdigit():
                k, v = dong.split('\t', 1)
                d[int(k)] = v.split('‖')[0].replace('¶', '\n')
    return d


def tu_dien(ma):
    nguon = [d.split('\t') for d in open(os.path.join(I18N, 'web_nguon.tsv'), encoding='utf-8').read().splitlines()[1:]]
    dich = _doc_tsv(os.path.join(I18N, 'web', ma + '.tsv'))
    ra, thieu = {}, []
    for so, vi, en in nguon:
        v = dich.get(int(so))
        if v is None:
            thieu.append(int(so))
            continue
        # khoảng trắng đầu / cuối theo câu tiếng Anh gốc (câu ghép kiểu 'Máy này: ' + <b>…</b>; tệp tsv dễ mất dấu cách cuối dòng)
        v = v.strip()
        v = (' ' if en[:1] == ' ' else '') + v + (' ' if en[-1:] == ' ' else '')
        ra[vi.replace('¶', '\n')] = v
    return ra, thieu


def canh_bao(dpa):
    """{khe: {mã: câu}} từ khoá wMessageLenIII-KKK ('012 - câu')."""
    import ui_kit_v28 as K
    from ui_kit_v28 import W
    kit = K.Kit28(src=dpa, kiem_nguon=False)
    b = bytes(kit.ini)
    ra = {}
    for m in re.finditer(rb'\r\nwMessageLen(\d{3})-(\d{3})=', b):
        khe = int(m.group(2))
        s = W.getstr(b[m.start():m.start() + 4000], 'wMessageLen%s-%s' % (m.group(1).decode(), m.group(2).decode()))
        mm = re.match(r'^(\d+) - (.*)$', (s or '').strip(), re.S)
        if mm:
            ra.setdefault(khe, {})[int(mm.group(1))] = mm.group(2).replace('\r\n', ' ')
    return ra


def co_png(ma):
    from PIL import Image, ImageDraw
    im = Z65.co(CO[ma], 36, 24, 2).convert('RGB')
    os.makedirs(os.path.join(WEB, 'co'), exist_ok=True)
    p = os.path.join(WEB, 'co', ma + '.png')
    im.save(p)
    return p


def xuat(dpa):
    cb = canh_bao(dpa)
    bao = {}
    for ma, khe in KHE.items():
        co_png(ma)
        if ma == 'vi':
            continue
        dich, thieu = tu_dien(ma) if ma != 'en' else ({}, [])
        js = '/* sinh bởi i18n_web_xuat.py — KHÔNG sửa tay */\nwindow.DICH=%s;\nwindow.MA_DICH=%s;\n' % (
            json.dumps(dich, ensure_ascii=False, separators=(',', ':')),
            json.dumps(cb.get(khe, {}), ensure_ascii=False, separators=(',', ':')))
        with open(os.path.join(WEB, ma + '.js'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(js)
        bao[ma] = {'cau': len(dich), 'thieu': len(thieu), 'ma_canh_bao': len(cb.get(khe, {})), 'kb': round(len(js.encode()) / 1024)}
    return bao


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for k, v in xuat(sys.argv[1]).items():
        print(k, v)
