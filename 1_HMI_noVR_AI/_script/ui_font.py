# -*- coding: utf-8 -*-
"""Đổi font toàn giao diện v28 sang Noto Sans + tự hạ cỡ chỗ tràn (08/10/2026).

Chủ máy: "kiểm tra kỹ lại font chữ trong toàn bộ giao diện, tôi thấy bị méo mó và chưa đẹp, nâng cấp lại". Soát bản R0:
1961 chuỗi Arial + 35 chuỗi Arial Narrow (tiêu đề màn 24 đậm, 'Afterburner'…) — Narrow là chữ bị bóp. Bản thử T-FONT5 (đổi
tên font, giữ cỡ) trên PANEL THẬT: Noto Sans nét đều, rõ hơn hẳn; nhưng rộng + cao hơn Arial -> 'Profil', 'Charg', 'Thresho',
'rp', nhãn dock hai dòng cụt chân, 'Afterburn/er'. Bước này chạy CUỐI chuỗi dựng:
  1. mọi khoá font (FontName0/1, KPFontName…, UnitFontName…, ElementFontName, MultiLangFontName) Arial / Arial Narrow -> FONT;
  2. đo từng chuỗi (mỗi dòng '\\r\\n') và từng ô số (mẫu '8' theo IntNum / DotNum) bằng file TTF của FONT: rộng ≤ hộp − 2 × LE_NGANG,
     cao (số dòng × bước dòng) ≤ hộp + 2; tràn thì hạ cỡ theo thang cỡ có thật (T-FONT4: không 26/30/34; cỡ 18 chỉ đậm) tới
     CO_SAN; vẫn tràn thì ghi 'con_tran' để sửa tay (không âm thầm cắt chữ);
  3. đặt LY.FNT sang FONT để bộ gác (kiem_kieu) đo cùng font.
Trả báo cáo {doi_font, ha_co: [...], con_tran: [...]}.
"""
import collections
import re

from PIL import ImageFont

import v28_layout as LY
import ui_kit_v28 as K
from ui_kit_v28 import W

FONT = 'Noto Sans'
TTF = {0: 'C:/Windows/Fonts/NotoSans-Regular.ttf', 1: 'C:/Windows/Fonts/NotoSans-Bold.ttf'}
TTF_CU = {0: 'C:/Windows/Fonts/arial.ttf', 1: 'C:/Windows/Fonts/arialbd.ttf'}
BUOC_DONG_CU = 1.15          # Arial vẽ lúc chạy: cỡ 16 -> 18–19 px / dòng (đo AP2)
DUNG_SAI = 1                 # px
HS_CU = 0.95
BUOC_DONG = 1.375            # đo panel thật T-FONT5: nhãn dock cỡ 16 Noto, hai dòng cách 22 px
LE_NGANG = 1                 # chữ vẽ lúc chạy sát mép (đo AP2: căn phải sát mép)
THANG = [96, 72, 64, 48, 40, 36, 32, 28, 24, 22, 20, 18, 16, 14, 12]
NOI = 3                      # px nới hộp chữ tĩnh mỗi bên khi vẫn tràn ở CO_SAN
CO_SAN = 14                  # không tự hạ dưới 14 (chữ ≥ 16 theo R-TXT; 14 chỉ cho chỗ chật, có báo cáo)
KHOA_FONT = rb'(?:FontName\d|KPFontName[\d\-]+|UnitFontName\d|ElementFontName|MultiLangFontName)'
LOAI_SO = {('5', '1'), ('6', '1')}     # ô số hiển thị / nhập (MemFmt số)
_fc = {}


def _f(co, dam, cu=False):
    k = (co, dam, cu)
    if k not in _fc:
        _fc[k] = ImageFont.truetype((TTF_CU if cu else TTF)[dam], co)
    return _fc[k]


def rong(s, co, dam, cu=False):
    if not s:
        return 0
    l, t, r, b = _f(co, dam, cu).getbbox(s)
    return r - l


def vua(dong, co, dam, w, h, co_goc, la_so=False):
    """Vừa khi rộng ≤ hộp (trừ lề) HOẶC không rộng hơn bản Arial ở cỡ gốc (chỗ Arial đã vượt hộp mà panel vẫn đúng — ô số đo
    theo số chữ số tối đa, dấu ':' hộp 6 px — thì chỉ đòi Noto không tệ hơn); cao tương tự."""
    r_moi = max((rong(d, co, dam) if la_so else K.rong_chu(d, co, dam, 0, 'chay', True)) for d in dong)
    r_cu = max(rong(d, co_goc, dam, True) for d in dong) * HS_CU      # Arial thật trên runtime = 0,95 × PIL (HS_RONG chay, AP2)
    # chữ: đo chặt như bộ gác (PH-42: rộng PIL + 1 > hộp -> Delta ngắt giữa từ); ô số: không rộng hơn Arial cũ
    # một ký tự (dấu ':' giữa giờ và phút, hộp 5 px): không có gì để ngắt -> giữ cỡ cho cùng cỡ với số hai bên (như kit, PH-42)
    mot_ky_tu = all(len(d) <= 1 for d in dong)
    ngang = (r_moi <= w - 2 * LE_NGANG + DUNG_SAI or r_moi <= r_cu + DUNG_SAI) if la_so else (mot_ky_tu or r_moi <= w)
    n = len(dong)
    doc = n == 1 or n * co * BUOC_DONG <= h + 2 or n * co * BUOC_DONG <= n * co_goc * BUOC_DONG_CU + DUNG_SAI
    return ngang and doc


def nhieu_dong_tran(dong, w, h):
    return len(dong) > 1 and len(dong) * CO_SAN * BUOC_DONG > h + 2


def _mau_so(e):
    try:
        n, l = int(W.getk(e, 'IntNum') or 0), int(W.getk(e, 'DotNum') or 0)
    except ValueError:
        return None
    if n <= 0:
        return None
    return '8' * n + ('.' + '8' * l if l > 0 else '')


def _co_ke(co, dam):
    for c in THANG:
        if c < co and c >= CO_SAN and not (c == 18 and not dam):
            return c
    return None


def doi(ini):
    """-> (ini mới, báo cáo). Chỉ đổi khoá font, FontSize của State, và (khi phải) bề rộng hộp chữ."""
    dung_do_font_noto()
    dem = collections.Counter()

    def thay(m):
        dem[m.group(2).decode()] += 1
        return m.group(1) + b'=' + FONT.encode() + b'\r\n'
    for _ in range(2):                                        # khoá liền nhau: lượt 2 bắt chỗ khớp chồng
        ini = re.sub(rb'(\r\n' + KHOA_FONT + rb')=(Arial Narrow|Arial)\r\n', thay, bytes(ini))
    bc = {'doi_font': dict(dem), 'ha_co': [], 'noi_hop': [], 'nho_soat_mat': [], 'con_tran': [], 'so_kit': []}
    sids = [s for s in (str(i) for i in range(1, 100))]
    for sid in sids:
        try:
            items = W.elements_of(ini, sid)
        except Exception:                                     # noqa: BLE001 — không có màn này
            continue
        doi_man, moi = False, []
        for idx, (e, sts) in enumerate(items):
            e = bytes(e)
            sts = [bytes(s) for s in sts]
            try:
                w, h = int(float(W.getk(e, 'Width') or 0)), int(float(W.getk(e, 'Height') or 0))
            except ValueError:
                moi.append((e, sts))
                continue
            loai = (W.getk(e, 'Type'), W.getk(e, 'SubType'))
            so = _mau_so(e) if loai in LOAI_SO or W.getk(e, 'IntNum') else None
            for si, s in enumerate(sts):
                dam = 1 if W.getk(s, 'FontBold') == '1' else 0
                chu = {}
                for ng in ('0', '1'):
                    if W.getk(s, 'FontName' + ng) != FONT:
                        continue
                    t = so if so else (W.getstr(s, 'wTextLen' + ng) or '')
                    if not t.strip() or t.strip('#') == '':
                        continue
                    try:
                        co = int(W.getk(s, 'FontSize' + ng) or 0)
                    except ValueError:
                        continue
                    if co > 0 and w > 0:
                        chu[ng] = (t, t.split('\r\n'), co)
                if not chu:
                    continue
                pt = '%s:%s' % (sid, W.getk(e, 'nPartsID'))
                co = max(x[2] for x in chu.values())             # bộ gác đo cả hai ngôn ngữ bằng MỘT cỡ -> dùng chung một cỡ
                if so and (sid, W.getk(e, 'nPartsID')) in K.SO_KIT and not all(vua(x[1], co, dam, w, h, co, True) for x in chu.values()):
                    # hộp do Kit đặt theo số THỰC TẾ, đo bằng Noto ('99.9', '-250'…): không hạ cỡ theo mẫu tối đa '888…' — ghi để soi ảnh
                    bc['so_kit'].append({'pt': pt, 'mau': so, 'co': co, 'hop': [w, h]})
                    continue
                if all(vua(x[1], co, dam, w, h, co, bool(so)) for x in chu.values()) and len({x[2] for x in chu.values()}) == 1:
                    continue

                def du(c_, w_):
                    return all(vua(x[1], c_, dam, w_, h, co, bool(so)) for x in chu.values())
                c = co
                while c is not None and not du(c, w):
                    c = _co_ke(c, dam)
                co_san = min(CO_SAN, co)
                if c is None and loai in (('10', '6'), ('2', '1')) and not any(nhieu_dong_tran(x[1], w, h) for x in chu.values()):
                    # chữ vẫn tràn ở CO_SAN: nới hộp tối đa NOI px mỗi bên (nhãn ô lệnh 80 px trong nút 88 px — 'Afterburner')
                    for n_ in range(1, NOI + 1):
                        if du(co_san, w + 2 * n_):
                            e = W.setk(W.setk(e, 'X', int(float(W.getk(e, 'X'))) - n_), 'Width', w + 2 * n_)
                            w, c = w + 2 * n_, co_san
                            bc['noi_hop'].append({'pt': pt, 'chu': chu[min(chu)][0][:40], 'them_px': 2 * n_})
                            break
                if c is None and co < CO_SAN:                    # chữ trục / ô cũ cỡ 12: không hạ được nữa -> soát bằng mắt
                    bc['nho_soat_mat'].append({'pt': pt, 'chu': chu[min(chu)][0][:40], 'co': co, 'hop': [w, h]})
                    continue
                if c is None:
                    bc['con_tran'].append({'pt': pt, 'st': si, 'chu': {k_: v[0][:40] for k_, v in chu.items()}, 'co': co, 'hop': [w, h]})
                    continue
                for ng in chu:
                    s = W.setk(s, 'FontSize' + ng, c)
                sts[si] = s
                doi_man = True
                bc['ha_co'].append({'pt': pt, 'st': si, 'chu': {k_: v[0][:40] for k_, v in chu.items()},
                                    'co': '%s->%d' % ('/'.join(str(v[2]) for v in chu.values()), c), 'hop': [w, h]})
            moi.append((e, sts))
        if doi_man:
            ini = W._rebuild_screen(ini, sid, moi)
    return ini, bc


def dung_do_font_noto():
    """Cho bộ gác / Kit đo chữ bằng Noto Sans (cả 'thường' lẫn 'hẹp' — không còn Arial Narrow)."""
    LY.FNT.update({(0, 0): 'NotoSans-Regular.ttf', (0, 1): 'NotoSans-Bold.ttf',
                   (1, 0): 'NotoSans-Regular.ttf', (1, 1): 'NotoSans-Bold.ttf'})
