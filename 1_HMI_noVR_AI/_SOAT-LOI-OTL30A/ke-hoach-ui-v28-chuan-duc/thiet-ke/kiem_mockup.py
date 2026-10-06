# -*- coding: utf-8 -*-
"""AP1 buoc 6 - kiem 6 mockup bang SO DO (khong bang mat): doc ban ke phan tu thiet-ke/mockup/*.json do v28_layout.py sinh.
   K1 tuong phan chu/nen (R-COL-04) · K2 co chu toi thieu va co co that (R-TXT-01, T-FONT4) · K3 o cham >= 70 px (R-NAV-04)
   K2 con chan co 18 kieu thuong (T-FONT4: len panel trong nhu dam, PH-38)
   K4 khe giua hai o cham >= 14 px · K5 muc chu that khong chong nhau, cach nhau >= 6 px khi cung dong (hop "muc" ghi luc ve)
   K6 khong con loi ve (chu tran o, nhan va nguon sat nhau) · K7 Arial Narrow khong dung cho chu co dau Viet
   K8 bien cam khong de len chu · K9 khung co dinh (dai trang thai, thanh duoi) trung vi tri tren moi man (R-NAV-01)
   K10 mo phong mu mau do-luc cho mau kenh do thi va mau trang thai (R-COL-06)
   K11 dai 40 px tren cung cua do thi chi co so truc va lop phu con tro (DNTD-09)
   Ngoai le co chu dich phai khai trong ABW (bien ban lech chuan). python kiem_mockup.py  -> thiet-ke/kiem-mockup.json ; ma thoat 1 neu co loi."""
import glob, json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tokens as T

TOK = json.load(open(os.path.join(HERE, 'tokens.json'), encoding='utf-8'))
MAU, CO_THAT, LUOI = TOK['mau'], {int(k) for k in TOK['co-that']}, TOK['luoi']
DAI_CON_TRO = [8, 86, 718, 126]   # = v28_layout L['do-thi.dai-con-tro']
MIEN_K12 = ('truc', 'don-vi-truc', 'lop-phu-goc')   # so truc va lop phu do chinh phan tu do thi ve
CHO_DUYET = {   # (vai, chu, dam) -> ngoai le DA DUYET o G1 (L18); khong tinh la loi, bao rieng
    ('nut', 'Cảnh báo', 1): 'DNTD-14',             # muc dieu huong dang mo: nen toi + chu dam (R-NAV-03) -> cach bien 6 px
    ('bo3', 'Thực 48.5 rpm', 0): 'DNTD-14',        # toc do trong thuc 1 so le: 106 px trong o 116 px -> 5 px (AP2 thu so nguyen)
}
ABW = {   # ngoai le co chu dich - bien ban o STYLEGUIDE.md muc 9
    'ABW-01': 'chu truc do thi co 12 (gioi han phan tu do thi Delta); ap ca cho 3 chu don vi truc (duyet G1)',
    'ABW-02': 'vung cham con tro do thi cach gieng nguong DE/FCs 8 px (< 14 px)',
    'ABW-03': 'o nhap ten ho so cao 44 px (< 56 px): 10 ho so moi trang la rang buoc firmware (R-MOD-08)',
}


def giao(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])


def khe(a, b):
    """Khoang ho nho nhat giua hai hinh chu nhat (0 neu cham/chong)."""
    dx = max(a[0] - b[2], b[0] - a[2], 0)
    dy = max(a[1] - b[3], b[1] - a[3], 0)
    return max(dx, dy) if (dx == 0 or dy == 0) else (dx ** 2 + dy ** 2) ** 0.5


def hop_chu(p):
    """Hop bao gan dung cua MUC chu (khong phai o chua): theo be rong do duoc va can le."""
    x0, y0, x1, y1 = p['hop']
    dong = p['chu'].split('\n')
    cao = (p['co'] + 3) * (len(dong) - 1) + p['co'] * 0.75
    yc = (y0 + y1) / 2
    return [x0, yc - cao / 2, x1, yc + cao / 2, p['rong']]


def kiem(f):
    d = json.load(open(f, encoding='utf-8'))
    pt, loi, gc, cho = d['phan_tu'], [], [], []
    chu = [p for p in pt if p['loai'] == 'chu']
    cham = [p for p in pt if p['loai'] == 'cham']
    # K6
    for e in d['loi_ve']:
        loi.append('K6 ' + e)
    for p in chu:
        # K1
        nen = MAU.get(p['nen'], p['nen'])
        mau = MAU.get(p['mau'], p['mau'])
        tp = T.tuong_phan(mau, nen)
        lon = p['co'] >= 24 or (p['co'] >= 19 and p['dam'])
        nguong = 3.0 if lon else 4.5
        if tp < nguong:
            loi.append('K1 tuong phan %.2f < %.1f: "%s" (%s tren %s)' % (tp, nguong, p['chu'][:30], p['mau'], p['nen']))
        # K2
        if p['co'] not in CO_THAT:
            loi.append('K2 co %d khong co that tren panel: "%s"' % (p['co'], p['chu'][:30]))
        if p['co'] < 16:
            if p['vai'] in ('truc', 'don-vi-truc') and p['co'] == 12:
                gc.append('ABW-01')
            else:
                loi.append('K2 co %d < 16: "%s" (vai %s)' % (p['co'], p['chu'][:30], p['vai']))
        if p['co'] == 18 and not p['dam']:
            loi.append('K2 co 18 kieu thuong (len panel trong nhu dam - dung 16/20 thuong hoac 18 dam): "%s"' % p['chu'][:30])
        # K7
        if p['hep'] and any(ord(c) > 255 and c not in '‹›–—…°·ΔΩ≥≤' for c in p['chu']):
            loi.append('K7 Arial Narrow cho chu co dau: "%s"' % p['chu'][:30])
    # K3, K4
    for p in cham:
        w, h = p['hop'][2] - p['hop'][0], p['hop'][3] - p['hop'][1]
        if min(w, h) < LUOI['o-cham']:
            if p['ngoai_le'] in ABW and min(w, h) >= LUOI['o-cham-san']:
                gc.append(p['ngoai_le'])
            else:
                loi.append('K3 o cham %s chi %dx%d' % (p['ten'], w, h))
    for i in range(len(cham)):
        for j in range(i + 1, len(cham)):
            a, b = cham[i], cham[j]
            gx, gy = giao(a['hop'], b['hop'])
            if gx > 0 and gy > 0:
                # hop xac nhan nam TREN man nen: o cham cua man nen bi che khong tinh
                if a['ten'].startswith('hop.') != b['ten'].startswith('hop.'):
                    continue
                loi.append('K4 hai o cham chong nhau: %s / %s' % (a['ten'], b['ten']))
                continue
            k = khe(a['hop'], b['hop'])
            if k < LUOI['khe-cham']:
                if 'ABW-02' in (a['ngoai_le'], b['ngoai_le']) and k >= 8:
                    gc.append('ABW-02')
                elif a['ten'].startswith('hop.') != b['ten'].startswith('hop.'):
                    continue
                else:
                    loi.append('K4 khe %.0f px < 14: %s / %s' % (k, a['ten'], b['ten']))
    # K5: chu de chu (hop muc giao nhau ca hai chieu > 1 px), bo qua lop phu goc cua do thi va chu trong hop xac nhan de len man nen
    co_hop = any(p.get('ten', '').startswith('hop.') for p in cham)
    hx = next((p['hop'] for p in cham if p.get('ten') == 'hop.huy'), None)
    vung_hop = [150, 180, 570, 420] if co_hop else None
    hc = [(p, hop_chu(p)) for p in chu]
    for i in range(len(chu)):
        for j in range(i + 1, len(chu)):
            p, q = chu[i], chu[j]
            if 'lop-phu-goc' in (p['vai'], q['vai']) or {p['vai'], q['vai']} == {'so-cai', 'don-vi'}:
                continue                                   # lop phu cua do thi; so va don vi la mot cum
            if p.get('lop', 0) != q.get('lop', 0):
                continue                                   # hop xac nhan (lop 1) de len man nen (lop 0)
            a, b = p['muc'], q['muc']
            if min(a[3], b[3]) - max(a[1], b[1]) <= 0:
                continue                                   # khac dong
            kx = max(a[0] - b[2], b[0] - a[2])             # khe ngang; am = chong
            if kx < 6:
                loi.append('K5 chu %s chu (khe %.0f px): "%s" / "%s"' % ('de' if kx < 0 else 'sat', kx, p['chu'][:20].replace('\n', ' '), q['chu'][:20].replace('\n', ' ')))
    # K11: dai 40 px tren cung cua phan tu do thi 9.1 (v28_layout L['do-thi.dai-con-tro']) chi danh cho lop phu con tro (DNTD-09):
    #      chi so truc va lop phu goc (do chinh do thi ve) duoc nam trong dai
    if any(p['ten'] == 'do-thi.con-tro' for p in cham):
        dai = DAI_CON_TRO
        for p in chu:
            if p.get('lop', 0) == 0 and p['vai'] not in ('truc', 'lop-phu-goc'):
                gx, gy = giao(p['muc'], dai)
                if gx > 0 and gy > 0:
                    loi.append('K11 chu tinh nam trong dai 40 px cua lop phu con tro: "%s"' % p['chu'][:24])
    # K12 (R-QA-04): muc chu cach bien khung chua no (khung nho nhat bao tron muc, cung lop) >= 8 px ngang, >= 4 px doc
    khung = [p for p in pt if p['loai'] == 'khung']
    for p in chu:
        if p['vai'] in MIEN_K12:
            continue
        m = p['muc']
        bao = [k['hop'] for k in khung if k.get('lop', 0) == p.get('lop', 0) and k['hop'][0] <= m[0] and k['hop'][1] <= m[1] and k['hop'][2] >= m[2] and k['hop'][3] >= m[3]]
        if not bao:
            continue                                       # chu nam tren nen trang, khong co khung
        k = min(bao, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
        ngang, doc = min(m[0] - k[0], k[2] - m[2]), min(m[1] - k[1], k[3] - m[3])
        if ngang < 8 or doc < 4:
            e = 'K12 chu cach bien khung %.1f px ngang / %.1f px doc (can >= 8 / >= 4): "%s"' % (ngang, doc, p['chu'][:22].replace('\n', ' '))
            ma = CHO_DUYET.get((p['vai'], p['chu'], p['dam']))
            (cho if ma else loi).append(e + (' -> ngoai le da duyet %s (G1)' % ma if ma else ''))
    # K8: bien cam de len chu
    for bc in [p for p in pt if p['loai'] == 'bien-cam']:
        for p, a in hc:
            x0, y0, x1, y1, w = a
            xm = (x0 + x1) / 2
            mx0, mx1 = xm - w / 2, xm + w / 2               # chu trong nut co khoa deu can giua
            gx = min(bc['hop'][2], mx1) - max(bc['hop'][0], mx0)
            gy = min(bc['hop'][3], y1) - max(bc['hop'][1], y0)
            if gx > 1 and gy > 1 and p['hop'][0] <= bc['hop'][0] and p['hop'][2] >= bc['hop'][2]:
                loi.append('K8 bien cam de len chu "%s"' % p['chu'][:24])
    return {'ten': d['ten'], 'chu': len(chu), 'o_cham': len(cham), 'loi': loi, 'ngoai_le': sorted(set(x for x in gc if x.startswith('ABW'))), 'cho_duyet': cho}


def main():
    kq = [kiem(f) for f in sorted(glob.glob(os.path.join(HERE, 'mockup', '*.json')))]
    # K9: khung co dinh trung vi tri
    def khung(f):
        d = json.load(open(f, encoding='utf-8'))
        return sorted(tuple(p['hop']) for p in d['phan_tu'] if p['loai'] == 'cham' and (p['ten'].startswith('nav.') or p['ten'].startswith('dock.')))
    ks = [khung(f) for f in sorted(glob.glob(os.path.join(HERE, 'mockup', '*.json')))]
    k9 = all(k == ks[0] for k in ks) and len(ks[0]) == 10
    tong = 0
    for r in kq:
        tong += len(r['loi'])
        print('%s %-34s %3d chu %3d o cham | ngoai le: %s' % ('LOI' if r['loi'] else 'DAT', r['ten'], r['chu'], r['o_cham'], ', '.join(r['ngoai_le']) or '-'))
        for e in r['loi'] + r['cho_duyet']:
            print('     ' + e)
    print('%s K9 thanh duoi (3 dieu huong + 7 lenh may) trung vi tri tren ca %d mockup' % ('DAT' if k9 else 'LOI', len(ks)))
    # K10: mo phong mu mau do-luc (ma tran Machado 2009, muc 1.0) cho mau kenh do thi va mau trang thai - chi BAO CAO so
    MT = {'protan': [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
          'deutan': [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]}

    def mo_phong(h, m):
        h = h.lstrip('#')
        l = [T._lin(int(h[i:i + 2], 16)) for i in (0, 2, 4)]
        ra = []
        for i in range(3):
            c = min(1.0, max(0.0, sum(m[i][j] * l[j] for j in range(3))))
            ra.append(int(round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055))))
        return ra
    cap = (('ch-bt', 'ch-et'), ('ch-bt', 'ch-gas'), ('ch-et', 'ch-gas'), ('ch-bt', 'ch-ror'), ('state-run', 'state-fault'), ('state-run', 'state-warn'), ('state-fault', 'state-warn'))
    k10 = {}
    for loai, m in MT.items():
        for a, b in cap:
            ca, cb = mo_phong(MAU[a], m), mo_phong(MAU[b], m)
            k10['%s: %s ~ %s' % (loai, a, b)] = round(sum((x - y) ** 2 for x, y in zip(ca, cb)) ** 0.5)
    yeu = sorted(k for k, d in k10.items() if d < 80)
    print('BAO K10 mu mau do-luc: cap mau lech RGB < 80 (phai phan biet bang hinh, chu hoac be day net): %s' % (', '.join('%s = %d' % (k, k10[k]) for k in yeu) or 'khong co'))
    bt_et = min(k10['protan: ch-bt ~ ch-et'], k10['deutan: ch-bt ~ ch-et'])
    print('%s K10 BT ~ ET van phan biet duoc bang mau khi mu mau do-luc (lech RGB %d >= 100)' % ('DAT' if bt_et >= 100 else 'LOI', bt_et))
    tong += 0 if bt_et >= 100 else 1
    so_cho = sum(len(r['cho_duyet']) for r in kq)
    json.dump({'ket_qua': kq, 'K9_khung_co_dinh': k9, 'K10_mu_mau_lech_RGB': k10, 'ABW': ABW, 'cho_duyet': CHO_DUYET and {'%s|%s|%d' % k: v for k, v in CHO_DUYET.items()}},
              open(os.path.join(HERE, 'kiem-mockup.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\nKET QUA: %s%s' % ('DAT' if not tong and k9 else '%d LOI' % (tong + (0 if k9 else 1)),
                              ' - %d ngoai le da duyet (DNTD-14, G1)' % so_cho if so_cho else ''))
    sys.exit(0 if not tong and k9 else 1)


if __name__ == '__main__':
    main()
