# -*- coding: utf-8 -*-
"""Z64 bước 1 (20/10/2026) — GOM CÂU CẦN DỊCH của bản ZOOM: chữ phần tử (wTextLen), đơn vị (UnitTextLen), chữ bàn phím
(wKPFStringLen / Gx…), cảnh báo (wMessageLen), tiêu đề màn (wTitleTextLen), bảng chữ (wTextLen###-), tiêu đề bảng (wTitleLen###-).
Khoá = câu tiếng Anh (khe 0). Ghi JSON: [{en, vi, ho, man[], rong, cao, co}] — rong / cao / co = hộp nhỏ nhất + cỡ chữ lớn nhất
nơi câu đó xuất hiện (để dịch vừa ô). Mô tả phần tử (wDescTextLen, chỉ vào nhật ký thao tác) KHÔNG gom: khe mới chép tiếng Anh.
    python i18n_gom.py <bản ZOOM.dpa> <ra.json>"""
import json
import re
import sys

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_writer as W  # noqa: E402

TXT = rb'=(\d+)\r\n((?:(?!\r\n)[\s\S])*)\r\n'


def _chu(b):
    return b.decode('utf-16le', 'ignore').replace('\x00', '')


def can_dich(s):
    """Câu có chữ cái (không phải mẫu số '123.4', '###', ký hiệu đơn)."""
    t = s.strip()
    return bool(re.search(r'[A-Za-zÀ-ỹ]', t)) and t not in ('###',)


def gom(ini):
    ra = {}

    def them(en, vi, ho, man=None, hop=None, co=None):
        en = en.strip('\x00')
        if not can_dich(en):
            return
        d = ra.setdefault(en, {'en': en, 'vi': vi, 'ho': ho, 'man': [], 'rong': 9999, 'cao': 9999, 'co': 0})
        if man is not None and man not in d['man']:
            d['man'].append(man)
        if hop:
            d['rong'], d['cao'] = min(d['rong'], hop[0]), min(d['cao'], hop[1])
        if co:
            d['co'] = max(d['co'], co)
        if not d['vi'] and vi:
            d['vi'] = vi

    for sid in W.screen_ids(ini):
        for e, sts in W.elements_of(ini, str(sid)):
            e = bytes(e)
            w, h = int(float(W.getk(e, 'Width') or 0)), int(float(W.getk(e, 'Height') or 0))
            for s in sts:
                s = bytes(s)
                en, vi = W.getstr(s, 'wTextLen0'), W.getstr(s, 'wTextLen1')
                them(en, vi, 'chu', sid, (w, h), int(W.getk(s, 'FontSize0') or 0))
            en, vi = W.getstr(e, 'UnitTextLen0'), W.getstr(e, 'UnitTextLen1')
            them(en, vi, 'don_vi', sid)
            for m in re.finditer(rb'\r\nwKPFStringLen(\d{3})-000' + TXT, e):
                vi = W.getstr(e, 'wKPFStringLen%s-001' % m.group(1).decode())
                them(_chu(m.group(3)), vi, 'ban_phim', sid)
    for m in re.finditer(rb'\r\n(G[A-Z]wKPFStringLen)(\d{3})-000' + TXT, ini):
        them(_chu(m.group(4)), W.getstr(ini[m.start():m.start() + 600], '%s%s-001' % (m.group(1).decode(), m.group(2).decode())),
             'ban_phim_chung')
    for m in re.finditer(rb'\r\nwMessageLen(\d{3})-000' + TXT, ini):
        them(_chu(m.group(3)), W.getstr(ini[m.start():m.start() + 2000], 'wMessageLen%s-001' % m.group(1).decode()), 'canh_bao')
    for fam in (rb'wTitleTextLen', rb'wTitleLen\d{3}-', rb'wTextLen\d{3}-'):
        for m in re.finditer(rb'\r\n(' + fam + rb')000' + TXT, ini):
            them(_chu(m.group(3)), W.getstr(ini[m.start():m.start() + 600], m.group(1).decode() + '001'), 'tieu_de')
    return sorted(ra.values(), key=lambda d: (d['ho'], d['en'].lower()))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    _, ini = W.decode(sys.argv[1])
    ds = gom(ini)
    json.dump(ds, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    print(len(ds), 'câu ·', dict(Counter(d['ho'] for d in ds)), '·', sum(len(d['en']) for d in ds), 'ký tự')
