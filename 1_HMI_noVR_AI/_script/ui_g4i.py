# -*- coding: utf-8 -*-
"""Đợt I của HMI OTL-30A v28 — L49 (07/10/2026 tối): gộp bản thử xưởng T-B11 -> T-B12 -> T-B13 -> T-B14 (panel thật đang chạy
T-B14 cb95df53, mẻ thử 19:54 đủ 5 vạch mốc, tự giãn 3 cấp đúng 90 %) vào bản phát hành, cộng dồn trên chuỗi H. Gói 'AP4c'
(mục gói AP4 / AP4b vẫn hiệu lực). Firmware tương ứng: commit d9b59e7 (tắt đồ thị trễ sau Drop) + 6e33f60 (giữ mốc 15 s).
  I1 (T-B11) đồ thị 2:77 + bản sao 21:11: kênh 7 cam = $612 (BT tại mốc, MemPos 12) -> mỗi mốc Charge/TP/DE/FCs/Drop thành
             một vạch dựng; XZoomInVar/OutVar/ResetVar = $944.0/.1/.2 (macro I4 bấm thay người)
  I2 (T-B12) macro đồng hồ chép W40054 -> $945; bộ ghi 1 DataClearVar01 = $945.0 (xoá riêng đồ thị, mẻ 2 vẽ lại từ đầu),
             HistoryClearVar chung = None (không xoá bộ ghi 2 USB)
  I3 (T-B13) bộ ghi 1: 9000 -> 12500 ms => khung gốc 35 phút
  I4 (T-B13) macro đồng hồ tự giãn khung 11,7 -> 17,5 -> 35 phút ở 90 % khung ($946…$949; macro panel thật ~1,95 nhịp/giây)
  I5 (T-B14) màu đường theo đồ thị mẫu WinCC (BT xanh đậm dày 3, ET đỏ gạch, RoR xanh thép, Gas hồng, dày 2) + 4 ô chú giải
             mỗi màn đổi cùng màu; GridNumber 1 -> 8 (lưới ngang)
  Bộ ghi 1 của T-B11 đọc $600 × 13 (thêm $610…$612) — có sẵn trong khối [History] của T-B14.
[History] chép NGUYÊN BYTE từ T-B14 (ghim mã băm file — mục muc_cau_hinh HIS-L49). [LuaData] T-B14 = T-B10 (kiểm khi dựng).
    python ui_g4i.py dung     # A -> … -> H -> I -> OTL-30A-AI-<MMDD>-v28-AP4I.dpa + bộ gác
    python ui_g4i.py gac
"""
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_g3 as G3  # noqa: E402
import ui_g4b as G4B  # noqa: E402
import ui_g4c as G4C  # noqa: E402
import ui_g4e as G4E  # noqa: E402
import ui_g4f as G4F  # noqa: E402
import ui_g4h as G4H  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

GOI = 'AP4c'
TB14 = K.HS + '/thu-nghiem/AP4/nap/T-B14_nap.dpa'
TB14_SHA = 'cb95df536fd21a1c'          # = bản đang chạy trên panel thật 07/10 tối; đổi là phải xét lại cả đợt I
DO_THI = {'2': '77', '21': '11'}


def mau(r, g, b):
    return r + g * 256 + b * 65536


# I1 — kênh mốc (thi_nghiem_b11.py)
KENH_MOC, WORD_MOC, MAU_MOC = 7, 12, mau(230, 140, 0)
ZOOM = {'XZoomInVar': '$944.0', 'XZoomOutVar': '$944.1', 'XZoomResetVar': '$944.2'}
# I5 — kênh: (màu cũ, màu mới, dày) (thi_nghiem_b14.py)
KENH = {6: (12608789, mau(24, 40, 210), 3),     # BT
        5: (2631878, mau(178, 48, 36), 2),      # ET
        4: (2367259, mau(40, 112, 176), 2),     # RoR
        1: (5706925, mau(204, 64, 120), 2)}     # Gas
CHU_GIAI = {'2': {'182': 6, '184': 5, '186': 4, '188': 1}, '21': {'14': 6, '16': 5, '18': 4, '20': 1}}
# I6 (L50) ô giây "RoR max" 2:407 (W40045 = giây từ TP, số nguyên) chép khuôn ô RoR 2:405 nên mang GainValue 0.1:
# firmware 107 -> panel "10", 94 -> "9" (PH ô giây). Hệ số về 1, giữ rộng 36 px ("999" cỡ 16 lọt — soi ảnh kiem_i)
O_GIAY, GAIN_GIAY = '407', '1.000000'
LUOI = 8
# I2 + I4 — macro đồng hồ (thi_nghiem_b12.py, thi_nghiem_b13.py)
NHIP_S = 1.95
CAP3, CAP2 = round(0.9 * 702 * NHIP_S), round(0.9 * 1050 * NHIP_S)
MACRO_DH = '''#v28 L49 (T-B12): lenh xoa do thi tu word W40054 (firmware STP_DATA), panel that khong doc word Link2 cho History
IF {Link2}1@W40054 == 1
	$945 = 1
ELSE
	$945 = 0
ENDIF
#v28 L49 (T-B13): do thi tu gian khung 11,7 -> 17,5 -> 35 phut ($948 nhip ghi, $949 cap dich, $946 cap dang ap, $947 nhip bam)
IF {Link2}1@W40054 == 1
	$948 = 0
	$946 = 0
ENDIF
IF $942 == 1
	$948 = $948 + 1
	IF $948 < %d
		$949 = 3
	ELSE
		IF $948 < %d
			$949 = 2
		ELSE
			$949 = 1
		ENDIF
	ENDIF
ENDIF
IF $947 > 0
	$947 = $947 - 1
	IF $947 == 1
		$944 = 0
	ENDIF
ELSE
	IF $942 == 1
		IF $946 != $949
			IF $946 == 0
				$944 = 4
				$946 = 1
			ELSE
				IF $949 == 1
					$944 = 4
					$946 = 1
				ELSE
					IF $949 > $946
						$944 = 1
						$946 = $946 + 1
					ELSE
						$944 = 2
						$946 = $946 - 1
					ENDIF
				ENDIF
			ENDIF
			$947 = 9
		ENDIF
	ENDIF
ENDIF
''' % (CAP3, CAP2)
O_MOI = ('$944', '$945', '$946', '$947', '$948', '$949')


def _sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def khoi_tb14():
    """{'History': bytes, 'LuaData': bytes} của T-B14 (ghim mã băm file)."""
    if _sha(TB14) != TB14_SHA:
        raise SystemExit('T-B14 đã đổi (%s, ghim %s) — xét lại đợt I' % (_sha(TB14), TB14_SHA))
    _h, ini = W.decode(TB14)
    return {ten: bytes(ini[a:b]) for ten in ('History', 'LuaData') for a, b in [G4H._khoi(ini, ten)]}


def _doi_mau(blk, cu, moi):
    return re.sub(rb'^(\w*Colou?r\w*)=%d(?=\r?$)' % cu, lambda m: m.group(1) + b'=%d' % moi, blk, flags=re.M)


def _do_thi(e):
    """I1 + I5 trên một phần tử đồ thị 9.1."""
    if W.getk(e, 'CurveEnable%d' % KENH_MOC) != '0':
        raise SystemExit('kênh %d của đồ thị đang dùng' % KENH_MOC)
    for kk, vv in (('CurveEnable', 1), ('MemPos', WORD_MOC), ('CurveColor', MAU_MOC), ('CurveGradColor', MAU_MOC),
                   ('CurveWidth', 2)):
        e = W.setk(e, '%s%d' % (kk, KENH_MOC), vv)
    for kk, vv in ZOOM.items():
        e = W.setk(e, kk, vv)
    for ch, (cu, moi, day) in KENH.items():
        if W.getk(e, 'CurveEnable%d' % ch) != '1' or W.getk(e, 'CurveGradColor%d' % ch) != str(cu):
            raise SystemExit('kênh %d của đồ thị không như mong đợi' % ch)
        for kk in ('CurveColor%d', 'CurveGradColor%d', 'CurveGradStopColor0%d', 'CurveGradStopColor1%d'):
            e = W.setk(e, kk % ch, moi)
        e = W.setk(e, 'CurveWidth%d' % ch, day)
    return W.setk(e, 'GridNumber', LUOI)


def chuoi_i(d):
    G4H.chuoi_h(d)
    k = d.k
    k.flush()
    for o in O_MOI:
        if o.encode() in k.ini:
            raise SystemExit('%s đã có chỗ dùng trước đợt I' % o)
    khoi = khoi_tb14()
    a, b = G4H._khoi(k.ini, 'LuaData')
    if bytes(k.ini[a:b]) != khoi['LuaData']:
        raise SystemExit('[LuaData] chuỗi H khác T-B14 — xét lại (T-B11…14 không đụng Lua)')
    a, b = G4H._khoi(k.ini, 'History')                                            # I2 bộ ghi, I3, (T-B11 $600 × 13)
    k.ini = k.ini[:a] + khoi['History'] + k.ini[b:]
    for sid, pid in DO_THI.items():                                               # I1, I5
        items, n_dt, n_cg, n_giay = [], 0, 0, 0
        for e, sts in W.elements_of(k.ini, sid):
            e, sts = bytes(e), [bytes(s) for s in sts]
            p = W.getk(e, 'nPartsID')
            if p == pid:
                n_dt += 1
                e = _do_thi(e)
            elif sid == '2' and p == O_GIAY:                                      # I6
                if W.getk(e, 'ReadVar') != '{Link2}1@W40045' or W.getk(e, 'GainValue') != '0.1':
                    raise SystemExit('2:%s không còn là ô giây RoR max hệ số 0.1 — xét lại I6' % O_GIAY)
                n_giay += 1
                e = W.setk(e, 'GainValue', GAIN_GIAY)
            elif p in CHU_GIAI[sid]:
                n_cg += 1
                cu, moi, _ = KENH[CHU_GIAI[sid][p]]
                e2, sts2 = _doi_mau(e, cu, moi), [_doi_mau(s, cu, moi) for s in sts]
                if e2 == e and sts2 == sts:
                    raise SystemExit('%s:%s không có màu cũ để đổi' % (sid, p))
                e, sts = e2, sts2
            items.append((e, sts))
        if n_dt != 1 or n_cg != 4 or n_giay != (1 if sid == '2' else 0):
            raise SystemExit('màn %s: đồ thị %d, chú giải %d, ô giây %d' % (sid, n_dt, n_cg, n_giay))
        k.ini = W._rebuild_screen(k.ini, sid, items)
    m = G3.noi_cuoi_macro(k, 'ClockMacro', MACRO_DH)                              # I2 macro, I4
    d.viec.append('đợt I (L49): gộp bản thử xưởng T-B11…T-B14 — vạch mốc kênh 7 + thu phóng $944 (2 đồ thị), xoá đồ thị '
                  '$945.0, bộ ghi 1 12,5 s (khung 35 phút) theo khối T-B14, tự giãn 3 cấp, màu đường + chú giải, lưới 8; '
                  'macro đồng hồ +%d dòng; ô giây RoR max 2:%s hệ số 0.1 -> 1 (L50)' % (m, O_GIAY))


def dung_i():
    os.makedirs(G4B.RA, exist_ok=True)
    with G4E.DenCanThap(), G4F.NenNoiBo():
        o, h = G3.dung(out=G4B.out_cua('I'), them=chuoi_i, ra_json=G4B.RA + '/dung_AP4I.json')
    print('  ra %s %s' % (os.path.basename(o), h))
    G4C.bang_chung_tt(o)
    G4E.bang_chung_xoa(o)
    return o, h


def gac(ban=None):
    import ui_guard2 as G
    import ui_g4d as G4D
    kieu = tuple(dict.fromkeys(G4H.KIEU + tuple(G4D.MAN_D)))
    r = G.chay(K.SRC, ban or G4B.out_cua('I'), goi=GOI, kieu=kieu, ra=G4B.RA + '/gac_AP4I.json')
    print('BỘ GÁC (đợt I): %d vi phạm chức năng · %d vi phạm kiểu · %d đổi được phép' % (
        len(r['vi_pham_chuc_nang']), len(r['vi_pham_kieu']), len(r['doi_duoc_phep'])))
    for v in (r['vi_pham_chuc_nang'] + r['vi_pham_kieu'])[:80]:
        print('  ', str(v)[:300])
    return r


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    if lenh == 'dung':
        dung_i()
    if lenh in ('dung', 'gac'):
        gac(sys.argv[2] if len(sys.argv) > 2 else None)
