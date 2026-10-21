# -*- coding: utf-8 -*-
"""Z64 bước 2 — SỔ CÂU GỐC i18n/nguon.tsv từ i18n/cau_goc.json (i18n_gom.py). Mỗi câu một SỐ CỐ ĐỊNH: chạy lại chỉ NỐI câu mới
vào cuối, không đánh số lại (file dịch <mã>.tsv tra theo số). Cột: so · ho · rong · cao · co · en · vi (xuống dòng gốc = ¶).
Cảnh báo bỏ mã đầu ('401 - '); 'AWAITING ACK - X' tách thành 'AWAITING ACK' + X. Không đưa vào sổ: mã kỹ thuật, dải số, tên riêng
(KHONG_DICH / chỉ còn ký hiệu sau khi bỏ MA) — khe mới dùng nguyên tiếng Anh.
    python i18n_nguon.py"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SO = os.path.join(HERE, 'i18n', 'nguon.tsv')
MA = r'\b(BT|ET|RoR|TP|DE|FCs|PC|HMI|PID|Pa|rpm|s|min|kg|Modbus|ID|RS485|SD|CSV|CRC|IO|OTL|OK|SV|VR|PIN|maxPT|minPT|TXT|U\d+|N\d+)\b'
KHONG_DICH = {'O Tesla Industry Co., Ltd', 'Ho Chi Minh City, Vietnam', 'otlpro.com@gmail.com', 'OTL Roast Lab', 'Maillard',
              'HH:MM:SS', 'MM/DD/YY', 'DW Char', 'Word Char', 'Word Decimal', 'Word Hex.', 'ALT', 'ASCII-KEY', 'CLR', 'DEL', 'ENT',
              'Web', 'RoR max', 'Enter'}
RX_CB = re.compile(r'^(\d+) - (.*)$', re.S)
ACK = 'AWAITING ACK'


def phang(s):
    return re.sub(r'\s*\r\n\s*', '¶', s.strip())


def can_dich(en):
    t = en.replace('¶', ' ').strip()
    if t in KHONG_DICH or re.fullmatch(r'Header\d+', t):
        return False
    return bool(re.search(r'[A-Za-z]', re.sub(MA, '', t)))


def tach_canh_bao(en):
    """'401 - AWAITING ACK - FIRE…' -> ('401', True, 'FIRE…'); câu không mã -> (None, False, en)."""
    m = RX_CB.match(en.strip())
    if not m:
        return None, False, en
    ma, than = m.group(1), m.group(2)
    if than.startswith(ACK + ' - '):
        return ma, True, than[len(ACK) + 3:]
    return ma, False, than


def doc_so():
    if not os.path.exists(SO):
        return []
    ds = []
    for dong in open(SO, encoding='utf-8').read().splitlines()[1:]:
        c = dong.split('\t')
        ds.append({'so': int(c[0]), 'ho': c[1], 'rong': c[2], 'cao': c[3], 'co': c[4], 'en': c[5], 'vi': c[6] if len(c) > 6 else ''})
    return ds


def main():
    goc = json.load(open(os.path.join(HERE, 'i18n', 'cau_goc.json'), encoding='utf-8'))
    so = doc_so()
    co = {d['en'] for d in so}
    them = []

    def nhan(en, vi, ho, rong='', cao='', c=''):
        en = phang(en)
        if en in co or not can_dich(en):
            return
        co.add(en)
        them.append({'ho': ho, 'rong': rong, 'cao': cao, 'co': c, 'en': en, 'vi': phang(vi or '')})

    nhan(ACK, 'CHỜ XÁC NHẬN', 'canh_bao')
    for d in goc:
        if d['ho'] == 'canh_bao':
            _, _, than = tach_canh_bao(d['en'])
            _, _, than_vi = tach_canh_bao(d['vi'] or '')
            if than_vi.startswith('CHỜ XÁC NHẬN - '):
                than_vi = than_vi[len('CHỜ XÁC NHẬN - '):]
            nhan(than, than_vi, 'canh_bao')
        else:
            r = d['rong'] if d['rong'] < 9999 else ''
            h = d['cao'] if d['cao'] < 9999 else ''
            nhan(d['en'], d['vi'], d['ho'], r, h, d['co'] or '')
    n0 = max([d['so'] for d in so] or [0])
    for k, d in enumerate(them, 1):
        d['so'] = n0 + k
    with open(SO, 'w', encoding='utf-8', newline='\n') as f:
        f.write('so\tho\trong\tcao\tco\ten\tvi\n')
        for d in so + them:
            f.write('\t'.join(str(d[k]) for k in ('so', 'ho', 'rong', 'cao', 'co', 'en', 'vi')) + '\n')
    print('sổ %d câu (thêm %d)' % (len(so) + len(them), len(them)))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
