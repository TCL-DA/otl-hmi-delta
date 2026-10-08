# -*- coding: utf-8 -*-
"""08/10/2026 — NGƯỠNG NGẮT DÒNG của chữ tĩnh 10.6 vẽ lúc chạy font NOTO SANS (chủ máy chụp HMIApp: 'FCs °C' 16 đậm, PIL 48 px,
trong hộp 51 px bị Delta ngắt thành 'FCs' / 'C'). Kit đang lấy bề rộng runtime = PIL (HS_RONG chay 1,0 — "chưa đo"); với Arial
hệ số 0,95 (đo AP2) vô tình chừa khoảng đệm. Bài đo: mỗi chuỗi đặt trong hộp rộng = mực PIL + d (d = 0…7 px), cao 22; chụp HMIApp,
đo mực thật (rộng, cao) — cao > 24 hoặc rộng hụt = đã ngắt. Ra: d nhỏ nhất không ngắt cho từng chuỗi + tỉ lệ mực thật / PIL.
Nền = v26 + làm mượt project (như thi_nghiem_rt AP2), font Noto Sans đặt thẳng từng chữ; màn thử 92 chép màn 23 rồi xoá hết. CHỈ ĐỂ ĐO.
    python thi_nghiem_noto_ngat.py"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
from PIL import ImageFont  # noqa: E402

RA = HERE + '/kiem-H/noto-ngat'
BAN = HERE + '/nap/T-NOTO-NGAT.dpa'
T = '92'
CHUOI = [('FCs °C', 1), ('Charge', 1), ('Tray discharge', 1), ('Vận hành', 0), ('Hệ thống', 0), ('Afterburner', 0)]
D = list(range(0, 8))
TTF = {0: 'C:/Windows/Fonts/NotoSans-Regular.ttf', 1: 'C:/Windows/Fonts/NotoSans-Bold.ttf'}


def muc_pil(s, dam):
    l, t, r, b = ImageFont.truetype(TTF[dam], 16).getbbox(s)
    return r - l


def dung():
    import ui_kit_v28 as K
    import ui_parts_v28 as P
    k = K.Kit28()                                              # nguồn v26 (kit cần phần tử mẫu của v26) như thi_nghiem_rt AP2
    k.bat_muot_project()
    k.op('clone_screen', sid='23', new_id=T, name_en='NGAT', name_vi='NGAT')
    for j in reversed(range(k.n(T))):
        k.op('delete_element', sid=T, index=j)
    P.man_chinh(k, T)
    nen = [P.the(k, T, (4, 4, 1020, 596))]
    bang = []
    n = 0
    for s, dam in CHUOI:
        w0 = muc_pil(s, dam)
        for d in D:
            cot, hang = n // 16, n % 16
            x, y = 20 + 330 * cot, 14 + 36 * hang
            hop = (x, y, x + w0 + d, y + 22)
            i = k.them_chu(T, (x, y, x + 300, y + 22), '', '', 'nhan-dam' if dam else 'nhan', 'ink', 'l', nen='#FFFFFF')
            k.text(T, i, en=s, vi=s)                       # đặt chữ SAU: không qua bộ ngắt dòng của Kit
            k.hop(T, i, hop)
            k.op('set_state', sid=T, index=i, props={'FontName0': 'Noto Sans', 'FontName1': 'Noto Sans', 'FontBold': dam})
            bang.append({'chu': s, 'dam': dam, 'd': d, 'muc_pil': w0, 'hop': list(hop), 'pid': k.pid(T, i)})
            n += 1
    k.lop(T, nen)
    out, hh = k.save(BAN)
    json.dump(bang, open(RA + '/bien_the.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out


def muc(im, hop):
    x0, y0, x1, y1 = hop
    vung = (x0 - 2, y0 - 2, x1 + 30, y1 + 18)                  # rộng ra phải + xuống dưới: bắt cả dòng 2 khi ngắt
    px = im.crop(vung).load()
    W_, H_ = vung[2] - vung[0], vung[3] - vung[1]
    xs, ys = [], []
    for yy in range(H_):
        for xx in range(W_):
            r, g, b = px[xx, yy][:3]
            if r + g + b < 3 * 150:
                xs.append(xx)
                ys.append(yy)
    if not xs:
        return None
    return max(xs) - min(xs) + 1, max(ys) - min(ys) + 1


def main():
    import kiem_be as KB
    C, T3 = KB.C, KB.T3
    os.makedirs(RA, exist_ok=True)
    o = dung()
    b = KB.t_exact.dpa_build(o)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % str(b)[:300])
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        time.sleep(2.0)
        KB.man(int(T), 2.5)
        im = C.chup(RA, 'man92').convert('RGB')
    finally:
        C.tat()
    bang = json.load(open(RA + '/bien_the.json', encoding='utf-8'))
    kq = {}
    for v in bang:
        m = muc(im, v['hop'])
        ngat = m is None or m[1] > 24
        v.update({'muc_that': m, 'ngat': ngat})
        kq.setdefault(v['chu'], []).append(v)
    tom = {}
    for s, ds in kq.items():
        khong_ngat = [v['d'] for v in ds if not v['ngat']]
        rong = [v['muc_that'][0] for v in ds if not v['ngat'] and v['muc_that']]
        tom[s] = {'muc_pil': ds[0]['muc_pil'], 'd_nho_nhat_khong_ngat': min(khong_ngat) if khong_ngat else None,
                  'muc_that': max(rong) if rong else None}
        print('%-16s PIL %3d  d nhỏ nhất không ngắt: %s  mực thật %s' % (s, ds[0]['muc_pil'], tom[s]['d_nho_nhat_khong_ngat'],
                                                                         tom[s]['muc_that']))
    json.dump({'tom_tat': tom, 'chi_tiet': bang}, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
