# -*- coding: utf-8 -*-
"""SOI TƯƠNG PHẢN CHỮ TRÊN ẢNH MÀN THẬT (12/10/2026).

Vì sao có: bộ áo V7 đổi MẶT ẢNH của nút Start / ô cảnh báo sang đỏ nhưng chữ đè lên vẫn màu mực -> 'Gas shuts off' và mã '414'
tối trên đỏ, gần như không đọc được; lọt qua 4 bản dựng (LO62..LO67) vì lint theo khoá màu (dpa_lint_contrast) lấy FgColor của
phần tử — với mặt là ẢNH hoặc phần tử trong suốt thì FgColor không phải màu người ta thấy; dpa_exact_lint thì chỉ đúng với chữ ảnh.
Cách đo ở đây không cần mô hình: lấy hộp của từng phần tử có chữ / số (từ .dpa), đo trên ẢNH CHỤP:
  nền  = màu chiếm nhiều điểm nhất trong hộp (≥ 35 % hộp — không thì là ảnh / đồ thị, bỏ qua)
  mực  = các điểm lệch nền > 48 mức, chia HAI PHÍA: tối hơn nền / sáng hơn nền. Một phía là "chữ" khi: ≥ 1,5 % hộp, trải ≥ 6 hàng
         và ≥ 6 cột, không dồn > 40 % vào một hàng / một cột (đó là đường kẻ, viền của phần tử khác lọt vào hộp)
  màu lõi của phía = màu ở phân vị 75 % số điểm khi xếp theo tương phản với nền (điểm khử răng cưa ở mép nét nằm dưới)
  tương phản(màu lõi, nền) < min_ratio -> báo.
Ba cách đã thử và bỏ (12/10): 'mực tương phản cao nhất' — vài điểm nền sáng lọt hộp che mất chữ tối trên đỏ; 'cụm màu đông nhất' —
chữ nhỏ thì sắc khử răng cưa đông hơn lõi, báo nhầm 29 / 172 hộp; 'chỉ phía đông điểm hơn' — hộp ô số lấn ra ngoài ô ⚠, điểm
nền sáng đông hơn nét chữ, sót mã '414'.
Phần tử đang ẨN: hộp của nó chứa mảnh phần tử khác -> báo nhầm. Khi soi màn đang chạy (MCP emu_lint_chu) truyền doc_bit để đọc
bit ẩn / hiện thật và bỏ phần tử ẩn; soi ảnh đã chụp thì không biết — xem ảnh ghép rồi tự loại.
Dùng: MCP emu_lint_chu (màn đang chạy) hoặc  python soi_chu.py <ảnh.png> <file.dpa> <số màn> [min_ratio]  (ảnh đã chụp).
"""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

LOAI_CO_CHU = {'1': 'nút', '2': 'đèn', '5': 'ô số', '6': 'ô nhập', '10': 'chữ tĩnh'}


def _lum(c):
    def k(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * k(c[0]) + 0.7152 * k(c[1]) + 0.0722 * k(c[2])


def tuong_phan(a, b):
    la, lb = _lum(a), _lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def hop_co_chu(dpa, sid):
    """{(x0, y0, x1, y1): [(chỉ số, loại, chữ EN, VisibleVar, VisibleCondition)]} — hộp các phần tử mang chữ / số của màn sid."""
    import dpa_writer as W
    _head, ini = W.decode(dpa)
    ra = {}
    for i, (el, sts) in enumerate(W.elements_of(ini, str(sid))):
        el = bytes(el)
        ty = W.getk(el, 'Type')
        if ty not in LOAI_CO_CHU or (ty == '10' and W.getk(el, 'SubType') != '6'):
            continue
        try:
            x, y, w, h = [int(float(W.getk(el, k) or 0)) for k in ('X', 'Y', 'Width', 'Height')]
        except ValueError:
            continue
        if w < 8 or h < 8 or w * h > 60000 or h > 130:
            continue
        chu = ''
        try:
            chu = (W.getstr(bytes(sts[0]), 'wTextLen0') or '') if sts else ''
        except Exception:  # noqa: BLE001
            pass
        vv = W.getk(el, 'VisibleVar') or ''
        ra.setdefault((x, y, x + w, y + h), []).append(
            (i, LOAI_CO_CHU[ty], chu.replace('\r\n', ' ')[:40], '' if vv in ('', 'None') else vv, W.getk(el, 'VisibleCondition') or '0'))
    return ra


def _dang_an(pt, doc_bit):
    """Phần tử có khoá ẩn / hiện và bit thật nói đang ẩn (VisibleCondition 0: hiện khi bit = 1; 1: hiện khi bit = 0)."""
    _i, _loai, _chu, vv, dk = pt
    if not vv or doc_bit is None:
        return False
    try:
        bit = int(doc_bit(vv))
    except Exception:  # noqa: BLE001
        return False
    return bit != (0 if dk == '1' else 1)


def _phia_la_chu(px, hop, nen, phia_toi, n_hop):
    """Điểm mực của MỘT phía (tối hơn / sáng hơn nền) có dáng chữ không; trả [(màu, số điểm)] hoặc None."""
    x0, y0, x1, y1 = hop
    l_nen = _lum(nen)
    dem, hang, cot = collections.Counter(), collections.Counter(), collections.Counter()
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = px[x, y]
            if max(abs(c[j] - nen[j]) for j in range(3)) > 48 and ((_lum(c) < l_nen) == phia_toi):
                dem[c] += 1
                hang[y] += 1
                cot[x] += 1
    n = sum(dem.values())
    if n < 0.015 * n_hop or n > 0.55 * n_hop or len(hang) < 6 or len(cot) < 6:
        return None
    if max(hang.values()) > 0.4 * n or max(cot.values()) > 0.4 * n:
        return None
    return list(dem.items())


def soi(png, dpa, sid, min_ratio=3.0, out_png=None, doc_bit=None):
    """Trả {'so_hop', 'yeu': [{hop, phan_tu, nen, muc, ti_le}]} — 'yeu' xếp từ tệ nhất. out_png: tờ ghép các hộp yếu (phóng 3×).
    doc_bit(dia_chi_bit) -> 0 / 1: đọc bit ẩn / hiện thật (màn đang chạy) để bỏ phần tử đang ẩn."""
    from PIL import Image
    im = Image.open(png).convert('RGB')
    wd, hd = im.size
    px = im.load()
    hop = hop_co_chu(dpa, sid)
    yeu, bo_an = [], 0
    for (x0, y0, x1, y1), pt in hop.items():
        hien = [p for p in pt if not _dang_an(p, doc_bit)]
        if not hien:
            bo_an += 1
            continue
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(wd, x1), min(hd, y1)
        # lùi vào 3 px khi hộp đủ lớn: VIỀN xám của chính phần tử (nút, ô nhập) không phải chữ — 12/10 nút 'Next' viền DA_400 kéo
        # tỉ lệ xuống 2,86 ở một trong hai chế độ vẽ của HMIApp (lúc báo lúc không)
        if x1 - x0 >= 24 and y1 - y0 >= 24:
            x0, y0, x1, y1 = x0 + 3, y0 + 3, x1 - 3, y1 - 3
        n = (x1 - x0) * (y1 - y0)
        if x1 - x0 < 8 or y1 - y0 < 8:
            continue
        nen, n_nen = collections.Counter(px[x, y] for y in range(y0, y1) for x in range(x0, x1)).most_common(1)[0]
        if n_nen < 0.35 * n:
            continue
        te = None
        for phia_toi in (True, False):
            muc = _phia_la_chu(px, (x0, y0, x1, y1), nen, phia_toi, n)
            if not muc:
                continue
            n_muc, tot, loi = sum(k for _c, k in muc), 0, muc[0][0]
            for c, k in sorted(muc, key=lambda ck: tuong_phan(ck[0], nen)):
                tot += k
                loi = c
                if tot >= 0.75 * n_muc:
                    break
            tl = tuong_phan(loi, nen)
            if tl < min_ratio and (te is None or tl < te[0]):
                te = (tl, loi)
        if te:
            yeu.append({'hop': [x0, y0, x1, y1], 'phan_tu': [p[:3] for p in hien], 'nen': '#%02X%02X%02X' % nen,
                        'muc': '#%02X%02X%02X' % te[1], 'ti_le': round(te[0], 2)})
    yeu.sort(key=lambda v: v['ti_le'])
    if out_png and yeu:
        cat = [im.crop(tuple(v['hop'])).resize(((v['hop'][2] - v['hop'][0]) * 3, (v['hop'][3] - v['hop'][1]) * 3), Image.NEAREST)
               for v in yeu[:12]]
        to = Image.new('RGB', (max(c.width for c in cat) + 8, sum(c.height + 6 for c in cat) + 6), (255, 255, 255))
        y = 6
        for c in cat:
            to.paste(c, (4, y))
            y += c.height + 6
        to.save(out_png)
    return {'man': int(sid), 'so_hop': len(hop), 'bo_vi_an': bo_an, 'nguong': min_ratio, 'yeu': yeu,
            'anh_ghep': out_png if (out_png and yeu) else None}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    r = soi(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 3.0)
    print('man %s: %d hop co chu, %d hop tuong phan < %.1f' % (r['man'], r['so_hop'], len(r['yeu']), r['nguong']))
    for v in r['yeu']:
        print('  %.2f  nen %s muc %s  hop %s  %s' % (v['ti_le'], v['nen'], v['muc'], v['hop'], v['phan_tu'][:2]))
