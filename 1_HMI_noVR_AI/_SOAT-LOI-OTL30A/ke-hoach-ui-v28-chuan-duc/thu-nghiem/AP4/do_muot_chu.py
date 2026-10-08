# -*- coding: utf-8 -*-
"""08/10/2026 — ĐỘ MƯỢT chữ trên ảnh HMIApp (chủ máy: "kiểm tra … độ mượt"). Đọc ảnh của cham_diem_uiux.py (cham-diem-<gói>/{EN,VI}/
manNN.png), cắt hộp từng phần tử có chữ, đếm số màu KHÁC NỀN: chữ khử răng cưa (Delta vẽ lúc chạy, mượt) có ≥ 6 mức mép;
chữ răng cưa / ảnh chữ 2 màu chỉ 1–3 màu. Ô không thấy mực (đang ẩn) bỏ qua. CHỈ ĐO.
    python do_muot_chu.py R0cham"""
import json
import os
import sys
from collections import Counter

from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import kiem_be  # noqa: E402,F401  (nạp đường dẫn mcp-dpa như cham_diem_uiux)
import ui_guard2 as G  # noqa: E402
from cham_diem_uiux import lech, NEN_CUA  # noqa: E402,F401

DOT = sys.argv[1] if len(sys.argv) > 1 else 'R0cham'
BAN = json.load(open(HERE + '/dung_%s.json' % DOT, encoding='utf-8'))['ban']
RA = HERE + '/cham-diem-' + DOT
NGUONG = 6


def dem(im, hop):
    x0, y0, x1, y1 = [int(v) for v in hop]
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(1024, x1), min(600, y1)
    if x1 - x0 < 3 or y1 - y0 < 3:
        return None
    px = list(im.crop((x0, y0, x1, y1)).getdata())
    c = Counter(px)
    nen = c.most_common(1)[0][0]
    khac = [k for k in c if k != nen and sum(abs(a - b) for a, b in zip(k, nen)) > 24]
    if sum(c[k] for k in khac) < 6:
        return None
    return len(khac)


def main():
    S, _ = G.chup(BAN)
    kq = {}
    for ng in ('EN', 'VI'):
        rang_cua, muot = [], 0
        for sid in sorted(S['scr'], key=int):
            f = '%s/%s/man%02d.png' % (RA, ng, int(sid))
            if not os.path.exists(f):
                continue
            im = Image.open(f).convert('RGB')
            dx, dy = lech(sid, S['scr'][sid]['kv'])
            for (s2, pid), v in S['el'].items():
                if s2 != sid or not v['chu']:
                    continue
                h = v['hop']
                n = dem(im, (h[0] + dx, h[1] + dy, h[2] + dx, h[3] + dy))
                if n is None:
                    continue
                if n < NGUONG:
                    rang_cua.append({'pt': '%s:%s' % (sid, pid), 'chu': sorted(v['chu'])[:1], 'so_mau': n})
                else:
                    muot += 1
        kq[ng] = {'muot': muot, 'it_mau': rang_cua}
        print('%s: mượt %d · ít màu (< %d) %d' % (ng, muot, NGUONG, len(rang_cua)))
        for x in rang_cua[:40]:
            print('   ', x)
    json.dump(kq, open(RA + '/do_muot.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
