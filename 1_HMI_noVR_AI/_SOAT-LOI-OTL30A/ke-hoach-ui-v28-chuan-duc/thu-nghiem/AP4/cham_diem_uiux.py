# -*- coding: utf-8 -*-
"""Chấm điểm UI/UX bản AP4F (skill ui-ux-pro-max + chuẩn máy VDI 3850 / ISO 9241) — CHỈ ĐO, không sửa bản dựng.
  1. HMIApp: chụp MỌI màn (23 màn, màn phụ mở trên màn nền) cả EN (W40057 = 0) và VI (1), số liệu nền T3.NEN
  2. Đo từ file .dpa: vùng chạm (≥ 70 px = 15 mm VDI 3850 trên DOP-110 117 ppi; ≥ 44 px mức tối thiểu của skill), khe giữa hai nút
     (≥ 14 px = 3 mm VDI; ≥ 8 px skill), cỡ chữ vẽ lúc chạy theo từng ngôn ngữ
  3. Đo trên ẢNH: tương phản chữ / nền của từng phần tử có chữ (nền = màu chiếm nhiều nhất trong hộp, chữ = phân vị 3 % xa nền nhất
     theo độ chói) — WCAG 4.5:1 chữ thường, 3:1 chữ ≥ 18 px đậm / 24 px
    python cham_diem_uiux.py          -> thu-nghiem/AP4/cham-diem/{EN,VI}/manNN.png + do.json"""
import json, os, sys, time
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402
import ui_guard2 as G  # noqa: E402
import dpa_writer as W  # noqa: E402

C, T3, t_exact, man = KB.C, KB.T3, KB.t_exact, KB.man
DOT = sys.argv[1] if len(sys.argv) > 1 else 'AP4F'          # python cham_diem_uiux.py AP4I -> cham-diem-AP4I/ (AP4F giữ thư mục cũ)
BAN = json.load(open(HERE + '/dung_%s.json' % DOT, encoding='utf-8'))['ban']
RA = HERE + ('/cham-diem' if DOT == 'AP4F' else '/cham-diem-' + DOT)
NEN_CUA = {'8': '6', '11': '6', '19': '12'}                 # màn phụ mở trên màn nền nào (còn lại: màn 2)
VDI_O, VDI_KHE, SKILL_O, SKILL_KHE = 70, 14, 44, 8


def lum(c):
    def k(x):
        x /= 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * k(c[0]) + 0.7152 * k(c[1]) + 0.0722 * k(c[2])


def ti_le(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


def tuong_phan(im, hop):
    x0, y0, x1, y1 = [int(v) for v in hop]
    x0, y0, x1, y1 = max(0, x0 + 2), max(0, y0 + 2), min(1023, x1 - 2), min(599, y1 - 2)
    if x1 - x0 < 4 or y1 - y0 < 4:
        return None
    px = list(im.crop((x0, y0, x1, y1)).getdata())
    nen = Counter(px).most_common(1)[0][0]
    ln = lum(nen)
    xa = sorted(px, key=lambda c: abs(lum(c) - ln), reverse=True)
    n = max(3, len(px) * 3 // 100)
    if sum(1 for c in xa[:n] if abs(lum(c) - ln) > 0.02) < 3:
        return None                                          # không thấy mực (chữ đang ẩn / trạng thái khác)
    chu = xa[n // 2]
    return {'nen': '#%02X%02X%02X' % nen, 'chu': '#%02X%02X%02X' % chu, 'ti_le': ti_le(nen, chu)}


def lech(sid, kv):
    if kv.get('IsSubScreen') != '1':
        return 0, 0
    if kv.get('CenterSubScreen') == '1':
        return (1024 - int(kv['Width'])) // 2, (600 - int(kv['Height'])) // 2
    return int(kv.get('SubScreenX', 0)), int(kv.get('SubScreenY', 0))


def do_tinh(S, ini):
    """Vùng chạm, khe, cỡ chữ — từ file."""
    co = {}
    for sid in S['scr']:
        for el, sts in W.elements_of(ini, sid):
            pid = W.getk(bytes(el), 'nPartsID')
            for lg in (0, 1):
                for st in sts[:1]:
                    f = W.getk(bytes(st), 'FontSize%d' % lg)
                    if f and (sid, pid) in S['el'] and S['el'][(sid, pid)]['chu']:
                        co.setdefault(lg, []).append((int(f), '%s:%s' % (sid, pid)))
    nut, nho, khe = [], [], []
    theo_man = {}
    for (sid, pid), v in S['el'].items():
        if G._hd(v) and G._g(v, 'Type') not in ('9',) and G._g(v, 'Type') not in G.LOAI_HIEN_THI:
            w, h = v['hop'][2] - v['hop'][0], v['hop'][3] - v['hop'][1]
            nut.append(('%s:%s' % (sid, pid), w, h))
            theo_man.setdefault(sid, []).append((pid, v))
            if min(w, h) < VDI_O:
                nho.append(('%s:%s' % (sid, pid), w, h, min(w, h) < SKILL_O))
    for sid, ds in theo_man.items():
        for i, (pa, a) in enumerate(ds):
            for pb, b in ds[i + 1:]:
                A, B = a['hop'], b['hop']
                dx = max(B[0] - A[2], A[0] - B[2])
                dy = max(B[1] - A[3], A[1] - B[3])
                if dx < 0 and dy < 0:
                    continue                                 # chồng / trùng hộp (nút thay nhau hiện) — luật chồng của bộ gác xét
                g = dy if dx < 0 else (dx if dy < 0 else max(dx, dy))   # cạnh nhau ngang / dọc; chéo: lấy khoảng lớn hơn
                if g < VDI_KHE:
                    khe.append(('%s:%s' % (sid, pa), '%s:%s' % (sid, pb), g, g < SKILL_KHE))
    return {'so_nut': len(nut), 'nut_duoi_70': nho, 'khe_duoi_14': khe,
            'co_chu': {lg: {'min': min(x[0] for x in v), 'phan_bo': Counter(x[0] for x in v).most_common(),
                            'duoi_14': [x for x in v if x[0] < 14]} for lg, v in co.items()}}


def chup_het(S):
    out = {}
    for ng, w57 in (('EN', 0), ('VI', 1)):
        d = RA + '/' + ng
        os.makedirs(d, exist_ok=True)
        C.ghi('W40057', w57)
        time.sleep(1.5)
        for sid in sorted(S['scr'], key=int):
            nen = NEN_CUA.get(sid, '2')
            man(int(nen), 1.2)
            if sid != nen:
                man(int(sid), 2.0)
            im = C.chup(d, 'man%02d' % int(sid))
            dx, dy = lech(sid, S['scr'][sid]['kv'])
            for (s2, pid), v in S['el'].items():
                if s2 != sid or not v['chu']:
                    continue
                h = v['hop']
                r = tuong_phan(im, (h[0] + dx, h[1] + dy, h[2] + dx, h[3] + dy))
                if r:
                    out.setdefault(ng, []).append({'pt': '%s:%s' % (sid, pid), 'chu': sorted(v['chu'])[:2], 'nen': r['nen'],
                                                   'mau_chu': r['chu'], 'ti_le': r['ti_le']})
    C.ghi('W40057', 0)
    return out


def main():
    os.makedirs(RA, exist_ok=True)
    S, ini = G.chup(BAN)
    tinh = do_tinh(S, ini)
    b = t_exact.dpa_build(BAN)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        man(2, 2.5)
        for a_, v_ in T3.NEN:
            C.ghi(a_, v_)
        time.sleep(1.5)
        tp = chup_het(S)
    finally:
        C.tat()
    kq = {'ban': os.path.basename(BAN), 'tinh': tinh, 'tuong_phan': tp}
    for ng, ds in tp.items():
        kq['tuong_phan_tom_tat_' + ng] = {'so_do': len(ds), 'duoi_3': [x for x in ds if x['ti_le'] < 3],
                                         'duoi_4_5': [x for x in ds if 3 <= x['ti_le'] < 4.5]}
    json.dump(kq, open(RA + '/do.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print('nút %d · dưới 70 px %d (dưới 44 px %d) · khe dưới 14 px %d (dưới 8 px %d)' % (
        tinh['so_nut'], len(tinh['nut_duoi_70']), sum(1 for x in tinh['nut_duoi_70'] if x[3]),
        len(tinh['khe_duoi_14']), sum(1 for x in tinh['khe_duoi_14'] if x[3])))
    for lg, c in tinh['co_chu'].items():
        print('cỡ chữ lang %s: min %s · %s · dưới 14 px: %d' % (lg, c['min'], c['phan_bo'][:8], len(c['duoi_14'])))
    for ng in tp:
        t = kq['tuong_phan_tom_tat_' + ng]
        print('tương phản %s: đo %d · < 3:1 %d · 3–4.5 %d' % (ng, t['so_do'], len(t['duoi_3']), len(t['duoi_4_5'])))


if __name__ == '__main__':
    main()
