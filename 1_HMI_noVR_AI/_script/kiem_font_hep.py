# -*- coding: utf-8 -*-
"""Kiểm kê chữ Arial Narrow (chữ 'méo' — chủ máy 08/10/2026) trong một bản .dpa: màn, nPartsID, kiểu, chuỗi, cỡ, đậm,
bề rộng hộp, và bề rộng nếu đổi sang Arial cùng cỡ (cận trên runtime). In bảng + ghi JSON.
    python kiem_font_hep.py <ban.dpa> [ra.json]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402


def ke(ban):
    _, ini = W.decode(ban)
    ra = []
    for sid in W.screen_ids(ini):
        for el, sts in W.elements_of(ini, str(sid)):
            h = K.hop_cua(el)
            cach = 'anh' if K.chu_tinh_anh(el) else 'chay'
            for si, st in enumerate(sts):
                for lang in (0, 1):
                    fn = W.getk(st, 'FontName%d' % lang) or W.getk(st, 'FontName0')
                    if 'Narrow' not in (fn or ''):
                        continue
                    s = W.getstr(st, 'wTextLen%d' % lang) or ''
                    co = int(W.getk(st, 'FontSize%d' % lang) or W.getk(st, 'FontSize0') or 0)
                    dam = 1 if W.getk(st, 'FontBold') == '1' else 0
                    dong = s.split('\r\n') if s else ['']
                    r_hep = max(K.rong_chu(d, co, dam, 1, cach, True) for d in dong) if s else 0
                    r_thuong = max(K.rong_chu(d, co, dam, 0, cach, True) for d in dong) if s else 0
                    ra.append({'man': str(sid), 'pid': W.getk(el, 'nPartsID'),
                               'kieu': '%s.%s' % (W.getk(el, 'Type'), W.getk(el, 'SubType')), 'state': si,
                               'lang': lang, 'chu': s, 'co': co, 'dam': dam, 'hop_rong': h[2] - h[0],
                               'hop_cao': h[3] - h[1], 'rong_hep': round(r_hep), 'rong_arial': round(r_thuong),
                               'can': W.getk(st, 'FontAlign'), 'cach': cach})
    return ra


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ban = sys.argv[1]
    ra = ke(ban)
    if len(sys.argv) > 2:
        json.dump(ra, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    gon = {}
    for r in ra:
        if r['chu']:
            gon.setdefault((r['man'], r['pid'], r['kieu'], r['chu'], r['co'], r['dam'], r['hop_rong']), r)
    tran = 0
    for (m, p, kieu, s, co, dam, hr), r in sorted(gon.items(), key=lambda x: (int(x[0][0]), int(x[0][1] or 0))):
        vua = r['rong_arial'] <= hr - 4
        tran += not vua
        print('%3s:%-4s %-5s %2d%s hop %3d  hep %3d  arial %3d %s  %r' % (
            m, p, kieu, co, 'B' if dam else ' ', hr, r['rong_hep'], r['rong_arial'], '  ' if vua else 'TRAN', s[:40]))
    print('Tong: %d dong (state x ngon ngu), %d chu khac nhau, %d se tran neu doi Arial cung co' % (len(ra), len(gon), tran))
