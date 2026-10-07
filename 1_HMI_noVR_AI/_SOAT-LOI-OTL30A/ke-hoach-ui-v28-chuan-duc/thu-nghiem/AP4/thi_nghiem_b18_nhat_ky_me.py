# -*- coding: utf-8 -*-
"""08/10/2026 — việc 7 (chủ máy duyệt 07/10 "lưu 1 dòng/mẻ trên HMI"), BẢN THỬ T-B18 = AP4I + nhật ký mẻ 1 dòng / mẻ.
Dựa trên T-B17 (đo 08/10): bộ ghi History kích theo SƯỜN LÊN của bit khi Trigger<nn>=1 + DataSamplingVar<nn>=<bit> (TimerVar thì không ghi).
  · bộ ghi 3 H0003 đọc $721…$732 (12 word), kích $720.0, xuất CSV, cột CSV đặt tên.
  · macro đồng hồ (nối cuối): chốt BT / giây tại từng mốc ($614 mã, $612 BT, $616 giây — chép từ W40046…49), Drop -> tính
    phát triển %, RoR max ($610) rồi bật $720 = 1 trong 30 lượt macro.  Giờ ghi dạng m.ss (11.43 = 11 phút 43 giây).
  · bảng 9.2 màn 10 "Roast log" đọc bộ ghi 3: Mẻ · Charge · TP · FCs · giờ FCs · Drop · Tổng · Phát triển % · RoR max.
    python thi_nghiem_b18_nhat_ky_me.py dung   -> nap/T-B18.dpa
    python thi_nghiem_b18_nhat_ky_me.py do     -> kiem-H/b18/ (HMIApp: bơm 2 mẻ giả qua W40044…49, đếm dòng, so số)"""
import json
import os
import re
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
import thi_nghiem_b17_bo_ghi_3 as B17  # noqa: E402

K, W = B17.K, B17.W
import ui_g3 as G3  # noqa: E402

RA = HERE + '/kiem-H/b18'
BAN = HERE + '/nap/T-B18.dpa'
TEN_CSV = ('Charge_BT', 'TP_BT', 'TP_ms', 'DE_ms', 'FCs_BT', 'FCs_ms', 'Drop_BT', 'Drop_ms', 'Dev_pct', 'RoR_max', 'Me', 'DE_BT')
LE_CSV = (1, 1, 2, 2, 1, 2, 1, 2, 1, 1, 0, 1)                     # số lẻ khi xuất CSV (BT x10, m.ss, % x10, RoR x10)
# (vị trí word, số nguyên, số lẻ, rộng px, EN, VI) — 9 cột như bảng cũ (không thêm khoá mới vào phần tử)
COT = ((10, 3, 0, 60, 'No.', 'Mẻ'), (0, 3, 1, 88, 'Charge °C', 'Charge °C'), (2, 2, 2, 84, 'TP m.ss', 'TP p.gg'),
       (4, 3, 1, 84, 'FCs °C', 'FCs °C'), (5, 2, 2, 92, 'FCs m.ss', 'FCs p.gg'), (6, 3, 1, 88, 'Drop °C', 'Drop °C'),
       (7, 2, 2, 90, 'Total m.ss', 'Tổng p.gg'), (8, 2, 1, 84, 'Dev %', 'PT %'), (9, 2, 1, 80, 'RoR max', 'RoR max'))


def ms(o):
    """Giây -> m.ss. Đo T-B18 lượt 1: macro Delta chia kiểu SỐ THỰC trong biểu thức (77 / 60 * 100 = 128), chỉ CẮT phần lẻ khi gán
    vào word -> gán số phút vào ô trung gian $738 trước."""
    return '$738 = $616 / 60\n\t\t%s = $738 * 100 + $616 - $738 * 60' % o


MACRO = '''#v28 ban thu T-B18 (viec 7, 08/10): nhat ky me 1 dong/me - bo ghi H0003 doc $721..$732, kich suon len $720.0 khi co moc Drop
IF $737 > 0
	$737 = $737 - 1
	IF $737 == 0
		$720 = 0
	ENDIF
ENDIF
IF $614 != $733
	$733 = $614
	IF $614 == 1
		$721 = $612
''' + ''.join('\t\t$%d = 0\n' % a for a in (722, 723, 724, 725, 726, 727, 728, 729, 730, 732, 735, 736)) + '''		$731 = $731 + 1
	ENDIF
	IF $614 == 2
		$722 = $612
		''' + ms('$723') + '''
	ENDIF
	IF $614 == 3
		$732 = $612
		''' + ms('$724') + '''
	ENDIF
	IF $614 == 4
		$725 = $612
		$735 = $616
		''' + ms('$726') + '''
	ENDIF
	IF $614 == 5
		$727 = $612
		$736 = $616
		''' + ms('$728') + '''
		$729 = 0
		IF $735 > 0
			IF $736 > $735
				$729 = ($736 - $735) * 100 / ($736 / 10)
			ENDIF
		ENDIF
		$730 = $610
		$720 = 1
		$737 = 30
	ENDIF
ENDIF
'''


def cot_csv(khoi):
    """Cột CSV của bộ ghi 3: 01 Time, 02 Date, 03…14 = 12 word, 15…20 rỗng (như cột kết thúc của bộ ghi 2)."""
    for i in range(3, 21):
        k = '%02d' % i
        ten = TEN_CSV[i - 3] if i - 3 < len(TEN_CSV) else ''
        khoi = W.setstr(khoi, 'ColumnLen' + k, ten)
        khoi = W.setk(khoi, 'ColumnMemPos' + k, i - 3)
        khoi = W.setk(khoi, 'ColumnDotNum' + k, LE_CSV[i - 3] if i - 3 < len(LE_CSV) else 0)
    return khoi


def dung():
    kit = K.Kit28(src=B17.SRC, kiem_nguon=False)
    kit.flush()
    a, b = W._sec(kit.ini, 'History')
    sec = W.setk(B17.khoi_bo_ghi_3(kit.ini[a:b], {'DataSamplingVar03': '$720.0', 'MultiFileName03': 'Batches'}), 'HistoryCount', 3)
    i = sec.index(b'\r\nReadLink03=') + 2
    j = re.search(rb'CSVTitleRow03=[^\r\n]*\r\n', sec).end()
    sec = sec[:i] + cot_csv(sec[i:j]) + sec[j:]
    kit.ini = kit.ini[:a] + sec + kit.ini[b:]
    items, n = [], 0
    for e, sts in W.elements_of(kit.ini, '10'):
        e, sts = bytes(e), [bytes(s) for s in sts]
        if W.getk(e, 'Type') == '9' and W.getk(e, 'SubType') == '2':
            if W.getk(e, 'nField') != '9':
                raise SystemExit('bảng màn 10 không còn 9 cột như AP4I')
            e = W.setk(e, 'ReadBuffer', 3)
            for f, (pos, nguyen, le, rong, en, vi) in enumerate(COT, 1):
                for kk, v in (('MemPos', pos), ('IntNum', nguyen), ('DotNum', le), ('ColumnWidth', rong), ('FillZero', 0)):
                    e = W.setk(e, '%s%d' % (kk, f), v)
                e = W.setstr(e, 'wTitleLen%03d-000' % f, en)
                e = W.setstr(e, 'wTitleLen%03d-001' % f, vi)
            n += 1
        items.append((e, sts))
    if n != 1:
        raise SystemExit('màn 10 không có đúng 1 bảng 9.2')
    kit.ini = W._rebuild_screen(kit.ini, '10', items)
    so = G3.noi_cuoi_macro(kit, 'ClockMacro', MACRO)
    o, h = kit.save(BAN)
    print('T-B18 -> %s %s (macro nối %d dòng)' % (os.path.basename(o), h, so))


# 2 mẻ giả: (mã mốc, BT x10, giây từ Charge); RoR max x10 đặt trước Drop
ME = (((1, 1880, 0), (2, 719, 77), (3, 1600, 399), (4, 1970, 593), (5, 2169, 703)), 205,
      ((1, 1905, 0), (2, 735, 81), (3, 1612, 410), (4, 1985, 610), (5, 2190, 742)), 198)
# phát triển % x10 = cắt phần lẻ của (Drop - FCs) / Drop (chia số thực): 110 / 703 = 15,65 % -> 156; 132 / 742 = 17,79 % -> 177
KY_VONG = ([1880, 719, 117, 639, 1970, 953, 2169, 1143, 156, 205], [1905, 735, 121, 650, 1985, 1010, 2190, 1222, 177, 198])


def do():
    import kiem_be as KB
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(BAN)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % str(b)[:400])
    kq = {'me': []}
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        KB.man(10, 2.5)
        C.chup(RA, '0_truoc')
        for k in (0, 2):
            moc, ror = ME[k], ME[k + 1]
            for ma, bt, giay in moc:
                if ma == 5:
                    C.ghi('W40044', ror)
                C.ghi('W40046', bt)
                C.ghi('W40049', giay)
                C.ghi('W40048', ma)
                time.sleep(1.5)
                C.ghi('W40048', 0)
                time.sleep(1.0)
            time.sleep(4.0)
            kq['me'].append({'doc_721': C.doc('$721', 12), 'bit_720': C.doc('$720')})
        time.sleep(4.0)
        KB.man(2, 1.5)
        KB.man(10, 2.5)
        C.chup(RA, '1_sau')
        C.ghi('W40057', 1)
        time.sleep(2.0)
        C.chup(RA, '2_sau_VI')
        C.ghi('W40057', 0)
    finally:
        C.tat()
    for i, m in enumerate(kq['me']):
        v = m['doc_721']
        m['so_ky_vong'] = KY_VONG[i]
        m['dat'] = [v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7], v[8], v[9]] == KY_VONG[i] and v[10] == i + 1
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False))


if __name__ == '__main__':
    {'dung': dung, 'do': do}[sys.argv[1] if len(sys.argv) > 1 else 'dung']()
