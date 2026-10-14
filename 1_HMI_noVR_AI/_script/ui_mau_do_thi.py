# -*- coding: utf-8 -*-
"""Z60 (14/10/2026) — MÀU ĐỒ THỊ CHUNG với web 6081 / ảnh tem. Chủ máy chốt bộ màu "phân màu chuẩn chỉ" cho web và chọn
"đổi web, ghi việc đổi HMI": đồ thị HMI phải cùng màu đồ thị web (web hiện màn panel ngay cạnh đồ thị của nó).

Đổi trên 2 đồ thị 9.1 (màn 2 pid 77, màn 21 pid 11) và 8 ô chú giải 10.2 (màn 2: 182 / 184 / 186 / 188, màn 21: 14 / 16 / 18 / 20):
  kênh 6 BT  #1828D2 -> DT_BT    · kênh 5 ET  #B23024 -> DT_ET    · kênh 4 RoR #2870B0 -> DT_ROR (tím)
  kênh 1 Gas #8D5524 -> DT_GAS (cam) · kênh 3 Gió (đang tắt) -> DT_GIO · kênh 2 Trống (đang tắt, đen) -> DT_TRONG
Kênh 7 (mốc) / 8 (đường giờ cho con trỏ — cố ý cùng màu lưới) / 9 giữ nguyên.
Màu pha (Sấy / Maillard / Phát triển) đổi ở ui_pha (Z38) qua token theme_otl.PHA_*.
Như I5 (ui_g4i): kiểm ĐÚNG màu cũ trước khi đổi — khác là dừng dựng (LoiKit), không đổi mò."""
import re

import theme_otl as T
import ui_kit_v28 as K
from ui_kit_v28 import W

DO_THI = (('2', '77'), ('21', '11'))
# kênh: (màu cũ, màu mới) — màu cũ đo trên R0-1014-ZOOM93 bằng dpa_trend_get
KENH = {6: ('#1828D2', T.DT_BT), 5: ('#B23024', T.DT_ET), 4: ('#2870B0', T.DT_ROR), 1: ('#8D5524', T.DT_GAS),
        3: ('#1565C0', T.DT_GIO), 2: ('#000000', T.DT_TRONG)}
CHU_GIAI = {'2': {'182': 6, '184': 5, '186': 4, '188': 1}, '21': {'14': 6, '16': 5, '18': 4, '20': 1}}
KHOA_KENH = ('CurveColor%d', 'CurveGradColor%d', 'CurveGradStopColor0%d', 'CurveGradStopColor1%d')


def _doi_mau(blk, cu, moi):
    """Mọi khoá ...Color... = màu cũ -> màu mới (trừ viền: BorderColor của ô chú giải là xám đá, không phải màu kênh)."""
    return re.sub(rb'(?m)^((?!Border)\w*Colou?r\w*)=%d(?=\r?$)' % T.so(cu), lambda m: m.group(1) + b'=%d' % T.so(moi), blk)


def dung(kit):
    kit.flush()
    dem = {'kenh': 0, 'chu_giai': 0}
    for sid, pid in DO_THI:
        items, n_dt, n_cg = [], 0, 0
        for e, sts in W.elements_of(kit.ini, sid):
            e, sts = bytes(e), [bytes(s) for s in sts]
            p = W.getk(e, 'nPartsID')
            if p == pid:
                n_dt += 1
                for ch, (cu, moi) in KENH.items():
                    if W.getk(e, 'CurveGradColor%d' % ch) != str(T.so(cu)):
                        raise K.LoiKit('Z60 màn %s: kênh %d đồ thị không mang màu cũ %s (đang %s) — xét lại' %
                                       (sid, ch, cu, W.getk(e, 'CurveGradColor%d' % ch)))
                    for kk in KHOA_KENH:
                        e = W.setk(e, kk % ch, T.so(moi))
                    dem['kenh'] += 1
            elif p in CHU_GIAI[sid]:
                n_cg += 1
                cu, moi = KENH[CHU_GIAI[sid][p]]
                e2, sts2 = _doi_mau(e, cu, moi), [_doi_mau(s, cu, moi) for s in sts]
                if e2 == e and sts2 == sts:
                    raise K.LoiKit('Z60 %s:%s không có màu cũ %s để đổi' % (sid, p, cu))
                e, sts = e2, sts2
                dem['chu_giai'] += 1
            items.append((e, sts))
        if n_dt != 1 or n_cg != 4:
            raise K.LoiKit('Z60 màn %s: đồ thị %d (cần 1), chú giải %d (cần 4)' % (sid, n_dt, n_cg))
        kit.ini = W._rebuild_screen(kit.ini, sid, items)
    return dem
