# -*- coding: utf-8 -*-
"""07/10/2026 (L48, chủ máy chọn "3 cấp 12→18→35"): đồ thị tự giãn khung thời gian theo độ dài mẻ.
Delta 9.1 chỉ thu phóng theo bội số nguyên của khung gốc (đo panel thật: 9 s/mẫu -> 25,2 / 12,6 / 8,4 phút; giữ bit ≥ 3 s).
Bản thử T-B13 = T-B12 +
  bộ ghi 1: SampleCycle01 9000 -> 12500 ms  => khung gốc 25,2 × 12,5 / 9 = 35 phút (max chủ máy chốt)
  macro đồng hồ (1 s): $948 = số NHỊP macro đồ thị đang ghi trong mẻ (về 0 khi lệnh xoá W40054 — đọc thẳng, $945 bị History tự hạ); cấp đích $949:
      < 630 s -> 3 (×3 = 11,7 phút) · < 990 s -> 2 (×2 = 17,5 phút) · còn lại -> 1 (35 phút)
  bộ nhịp $947: mỗi lần bấm giữ bit $944 8 nhịp (~4 s trên panel, cần ≥ 3 s) rồi nhả 1 nhịp; $946 = cấp đang áp (0 = chưa biết -> về gốc trước)
      lên cấp (phóng)  $944.0 · xuống 3 -> 2  $944.1 · về 1 (gốc)  $944.2
    python thi_nghiem_b13.py dung   -> nap/T-B13_nap.dpa
    python thi_nghiem_b13.py do     -> kiem-H/b13/ (HMIApp: $946/$949 theo $948, bit $944 đúng nhịp)"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
import ui_g3 as G3  # noqa: E402

SRC = HERE + '/nap/T-B12_nap.dpa'
OUT = HERE + '/nap/T-B13_nap.dpa'
RA = HERE + '/kiem-H/b13'
NHIP_S = 1.95                    # macro đồng hồ panel thật chạy ~1,95 lần/giây (đo 07/10: 39 nhịp/20 s), KHÔNG phải 1 lần
CAP3, CAP2 = round(0.9 * 702 * NHIP_S), round(0.9 * 1050 * NHIP_S)   # 90 % khung (chủ máy 07/10): ×3 = 702 s, ×2 = 1050 s -> 1232, 1843 nhịp
MACRO = '''#07/10 T-B13: do thi tu gian khung 11,7 -> 17,5 -> 35 phut ($948 giay ghi, $949 cap dich, $946 cap dang ap, $947 nhip bam)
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
DOI = ((b'SampleCycle01=9000\r\n', b'SampleCycle01=12500\r\n'),)


def dung():
    k = K.Kit28(src=SRC, kiem_nguon=False)
    k.flush()
    for o in (b'$946', b'$947', b'$948', b'$949'):
        if o in k.ini:
            raise SystemExit('%s đã có chỗ dùng — chọn ô khác' % o.decode())
    n = G3.noi_cuoi_macro(k, 'ClockMacro', MACRO)
    for cu, moi in DOI:
        if k.ini.count(cu) != 1:
            raise SystemExit('không thấy đúng 1 dòng %r' % cu)
        k.ini = k.ini.replace(cu, moi)
    o, h = k.save(OUT)
    print('macro đồng hồ +%d dòng; SampleCycle01 = 12500 -> %s %s' % (n, os.path.basename(o), h))


def do():
    """HMIApp: rút ngắn bằng cách ghi thẳng $948 (giây ghi) rồi xem cấp đích / cấp áp / bit bấm qua từng nhịp."""
    import kiem_be as KB
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(OUT)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    kq = {'nhip': []}

    def ghi_nhip(nhan, giay):
        for _ in range(int(giay / 0.5)):
            kq['nhip'].append((nhan, C.doc('$944')[0], C.doc('$946')[0], C.doc('$947')[0], C.doc('$948')[0], C.doc('$949')[0]))
            time.sleep(0.5)
    try:
        C.man(2, 2.5)
        C.ghi('W40061', 1500)
        C.ghi('W40054', 0)
        C.ghi('W40058', 1)
        ghi_nhip('dau-me', 35)                       # 0 -> về gốc (4) -> phóng (1) -> phóng (1): cấp 3
        C.ghi('$948', CAP3)
        ghi_nhip('qua-%d' % CAP3, 12)                 # 3 -> 2 (bit 2)
        C.ghi('$948', CAP2)
        ghi_nhip('qua-%d' % CAP2, 12)                 # 2 -> 1 (bit 4)
        C.ghi('W40058', 0)
        C.ghi('W40054', 1)
        ghi_nhip('xoa', 4)                           # $948, $946 về 0
        C.ghi('W40054', 0)
    finally:
        C.tat()
    cap_cuoi = {}
    for nh in ('dau-me', 'qua-%d' % CAP3, 'qua-%d' % CAP2, 'xoa'):
        dong = [r for r in kq['nhip'] if r[0] == nh]
        cap_cuoi[nh] = {'cap_ap': dong[-1][2], 'bit_da_bam': sorted({r[1] for r in dong} - {0})}
    kq['tom_tat'] = cap_cuoi
    kq['dat'] = (cap_cuoi['dau-me'] == {'cap_ap': 3, 'bit_da_bam': [1, 4]}
                 and cap_cuoi['qua-%d' % CAP3] == {'cap_ap': 2, 'bit_da_bam': [2]}
                 and cap_cuoi['qua-%d' % CAP2] == {'cap_ap': 1, 'bit_da_bam': [4]}
                 and cap_cuoi['xoa']['cap_ap'] == 0)
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({'tom_tat': cap_cuoi, 'dat': kq['dat']}, ensure_ascii=False))


if __name__ == '__main__':
    {'dung': dung, 'do': do}[sys.argv[1] if len(sys.argv) > 1 else 'dung']()
