# -*- coding: utf-8 -*-
"""AP1 buoc 2 - sinh thiet-ke/tokens.json: mau, thang chu, luoi, ban kinh, khoang cach cua HMI OTL-30A v28.
   Nguon: KE-HOACH-v28.md Rev 4 muc 5.2, 5.3, 5.4; so do T-FONT / T-FONT4; quyet dinh D1, D13, D19.
   Script TU TINH tuong phan (cong thuc WCAG) va TU CHOI (ma thoat 1) neu mot cap dung that khong dat nguong.
   python tokens.py            -> ghi tokens.json + in bang tuong phan"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))

MAU = {
    # nen va be mat
    'page': '#DADDE1', 'card': '#FFFFFF', 'well': '#EEF0F2', 'header': '#23272C',
    # net
    'line-card': '#B9BEC4', 'line-ctrl': '#6E757D',
    # chu
    'ink': '#1B1F24', 'ink-2': '#474D55', 'muted': '#6B7178', 'on-header': '#FFFFFF', 'on-header-2': '#C9CED4',
    # trang thai (EN 60204-1 Bang 4; D1: dang chay = xanh la, do chi cho loi va lenh dung)
    'state-fault': '#C62828', 'state-warn': '#F9A825', 'state-run': '#2E7D32', 'state-act': '#1565C0', 'on-state': '#FFFFFF',
    # kenh do thi (R-COL-05: so BT, ET mang mau kenh; R-COL-06: phan biet bang do sang + be day net)
    'ch-bt': '#1565C0', 'ch-et': '#C62828', 'ch-ror': '#1B1F24', 'ch-gas': '#AD1457',
}

# (chu, nen, nguong, dung o dau) - chi liet ke cap DUNG THAT tren man
CAP = [
    ('ink', 'card', 4.5, 'so, tieu de tren the'), ('ink', 'well', 4.5, 'so trong gieng nhap'), ('ink', 'page', 4.5, 'chu tren nen trang'),
    ('ink-2', 'card', 4.5, 'nhan tren the'), ('ink-2', 'well', 4.5, 'nhan trong gieng'), ('ink-2', 'page', 4.5, 'nhan tren nen trang'),
    ('muted', 'card', 4.5, 'don vi, phu chu tren the'),
    ('on-header', 'header', 4.5, 'chu tren dai trang thai'), ('on-header-2', 'header', 4.5, 'chu phu tren dai trang thai'),
    ('on-state', 'state-fault', 4.5, 'chu tren nen do'), ('on-state', 'state-run', 4.5, 'chu tren nen xanh la'),
    ('on-state', 'state-act', 4.5, 'chu tren nen xanh duong'), ('ink', 'state-warn', 4.5, 'chu tren nen vang'),
    ('state-fault', 'card', 4.5, 'chu do tren the'), ('state-run', 'card', 4.5, 'chu xanh la tren the'), ('state-act', 'card', 4.5, 'chu xanh duong tren the'),
    ('ch-bt', 'card', 4.5, 'so BT'), ('ch-et', 'card', 4.5, 'so ET'), ('ch-gas', 'card', 3.0, 'duong gas tren do thi'), ('ch-ror', 'card', 3.0, 'duong RoR'),
    ('line-ctrl', 'card', 3.0, 'vien nut, o nhap tren the'), ('line-ctrl', 'well', 3.0, 'vien trong gieng'), ('line-ctrl', 'page', 3.0, 'vien nut tren nen trang'),
]

# Thang chu: co khai trong DIAScreen -> chieu cao chu so do duoc tren HMIApp (px). Nguon: T-FONT, T-FONT3 (AP0), T-FONT4 (AP1 buoc 0).
CO_THAT = {12: 9, 14: 10, 16: 12, 18: 13, 20: 15, 22: 16, 24: 17, 28: 20, 32: 23, 36: 26, 40: 29, 48: 35, 64: 46, 72: 53, 96: 70}
CHU = {
    'font': 'Arial', 'font-so': 'Arial Bold', 'font-hep': 'Arial Narrow Bold',
    'truc': 12,       # truc do thi - ngoai le ABW-01
    'nhan': 16,       # nhan, don vi - toi thieu (R-TXT-01)
    'nut': 18,        # chu tren nut
    'tieu-de': 24,    # tieu de man, so phu
    'so-the': 32,     # so trong the, dong ho me
    'pv': 48,         # BT, ET (D13)
}
MM_PX = 0.2162        # DOP-110: mm moi diem anh

LUOI = {
    'man': [1024, 600], 'le': 8, 'khe-the': 8,
    'o-cham': 70, 'khe-cham': 14,                 # R-NAV-04 / D19 (VDI/VDE 3850-3: 15 mm / 3 mm)
    'o-cham-ngoai-le': 56, 'khe-cham-ngoai-le': 10, 'o-cham-san': 44,
    'le-chu-ngang': 8, 'le-chu-doc': 4,           # R-QA-04
    'dai-trang-thai': [732, 8, 1016, 48], 'thanh-duoi': [8, 522, 1016, 592], 'than': [8, 8, 1016, 508],
}
BO = {'the': 8, 'nut': 6, 'gieng': 6, 'vien-trang-thai': 11}
NET = {'vien-the': 1, 'vien-nut': 1, 'icon': 2}


def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def do_sang(hex_):
    h = hex_.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def tuong_phan(a, b):
    la, lb = do_sang(a), do_sang(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def main():
    loi, bang = [], []
    for chu, nen, nguong, dung in CAP:
        tp = tuong_phan(MAU[chu], MAU[nen])
        dat = tp >= nguong
        bang.append({'chu': chu, 'nen': nen, 'ti-le': round(tp, 2), 'nguong': nguong, 'dat': dat, 'dung': dung})
        print('%s %-12s tren %-12s %5.2f:1 (>= %.1f)  %s' % ('DAT' if dat else 'LOI', chu, nen, tp, nguong, dung))
        if not dat:
            loi.append('%s/%s %.2f < %.1f' % (chu, nen, tp, nguong))
    for ten in ('truc', 'nhan', 'nut', 'tieu-de', 'so-the', 'pv'):
        if CHU[ten] not in CO_THAT:
            loi.append('co chu %s = %d khong co that tren panel' % (ten, CHU[ten]))
    goc = lambda px, m: __import__('math').degrees(2 * __import__('math').atan(px * MM_PX / (2 * m * 1000))) * 60
    thang = {str(k): {'cao-chu-so-px': v, 'cao-mm': round(v * MM_PX, 2), 'goc-0.5m': round(goc(v, 0.5), 1), 'goc-1.5m': round(goc(v, 1.5), 1)} for k, v in CO_THAT.items()}
    if thang[str(CHU['pv'])]['goc-1.5m'] < 16:
        loi.append('BT/ET co %d chi dat %.1f phut cung o 1,5 m (< 16)' % (CHU['pv'], thang[str(CHU['pv'])]['goc-1.5m']))
    if thang[str(CHU['nhan'])]['goc-0.5m'] < 16:
        loi.append('nhan co %d chi dat %.1f phut cung o 0,5 m (< 16)' % (CHU['nhan'], thang[str(CHU['nhan'])]['goc-0.5m']))
    if LUOI['o-cham'] * MM_PX < 15 or LUOI['khe-cham'] * MM_PX < 3:
        loi.append('o cham / khe duoi 15 mm / 3 mm')
    out = {'ban': 'v28 AP1', 'mau': MAU, 'tuong-phan': bang, 'chu': CHU, 'co-that': thang, 'luoi': LUOI, 'bo': BO, 'net': NET, 'mm-moi-px': MM_PX}
    if loi:
        print('\nTU CHOI: %d token duoi nguong: %s' % (len(loi), loi))
        sys.exit(1)
    json.dump(out, open(os.path.join(HERE, 'tokens.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\nOK tokens.json: %d mau, %d cap tuong phan dat, o cham %d px = %.1f mm, khe %d px = %.1f mm; BT/ET co %d = %.1f phut cung o 1,5 m' % (
        len(MAU), len(bang), LUOI['o-cham'], LUOI['o-cham'] * MM_PX, LUOI['khe-cham'], LUOI['khe-cham'] * MM_PX, CHU['pv'], thang[str(CHU['pv'])]['goc-1.5m']))


if __name__ == '__main__':
    main()
