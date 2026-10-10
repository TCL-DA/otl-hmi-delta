# -*- coding: utf-8 -*-
"""07/10/2026 (xưởng): bản thử T-B6U = T-B5b + bộ ghi lịch sử lưu ra USB, mỗi mẻ một file CSV.

Chủ máy: rang chỉ bằng màn hình (không bật web) vẫn phải lấy được số liệu -> lưu USB cắm trên panel.
- Bộ ghi 1 đọc $600..$616 (17 ô; 10 ô đầu = W40060..69 cùng thứ tự nên đồ thị / bảng 9.2 không đổi vị trí)
  + đặt tên 17 cột CSV, cột RoR là số có dấu.
- HoldPlace01 (nơi lưu riêng bộ ghi 1) = USB_PLACE; HoldPlace của project (cảnh báo, công thức) GIỮ NGUYÊN trong HMI.
- Nhiều file: MultiFileName01 = OTL30A_, bit cắt file $617.0 — macro đồng hồ bật 1 nhịp khi cờ ghi đồ thị ($615)
  từ 1 về 0 (Drop / dừng mẻ) => mỗi mẻ một file.

    python thi_nghiem_b6u.py [chu_ky_ms] [ra.dpa]     # mặc định 9000 ms -> nap/T-B6U_nap.dpa
"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
import ui_g3 as G3  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

SRC = HERE + '/nap/T-B5b_nap.dpa'
USB_PLACE = os.environ.get('OTL_USB_PLACE', '1')
TEN_COT = ['Lua', 'BT', 'ET', 'RoR_BT', 'RoR_ET', 'Gio', 'Trong', 'Gas', 'Phut', 'Giay',
           'MaxRoR', 'TP_max_s', 'Mark_BT', 'Mark_RoR', 'Mark_ma', 'Ghi_do_thi', 'Mark_t']
CO_DAU = {'RoR_BT', 'RoR_ET', 'MaxRoR', 'Mark_RoR'}
MACRO = '''#07/10 T-B6U: cat file USB khi co ghi do thi $615 tu 1 ve 0 (Drop / dung me)
IF $615 == 0
	IF $618 == 1
		$617 = 1
	ELSE
		$617 = 0
	ENDIF
ELSE
	$617 = 0
ENDIF
$618 = $615
'''


def dat(blk, khoa, gt):
    cu = W.getk(blk, khoa)
    if cu is None:
        raise SystemExit('không có khoá %s' % khoa)
    return W.setk(blk, khoa, gt)


def ten_utf16(blk, so, ten):
    """ColumnLenNN=<số byte UTF-16 kể cả NUL> rồi dòng chữ UTF-16LE."""
    k = ('ColumnLen%02d=' % so).encode()
    i = blk.index(k)
    j = blk.index(b'\r\n', i)
    k2 = blk.index(b'\r\n', j + 2)
    chu = (ten + '\x00').encode('utf-16-le')
    return blk[:i] + k + str(len(chu)).encode() + b'\r\n' + chu + blk[k2:]


def main():
    chu_ky = sys.argv[1] if len(sys.argv) > 1 else '9000'
    out = sys.argv[2] if len(sys.argv) > 2 else HERE + '/nap/T-B6U_nap.dpa'
    k = K.Kit28(src=SRC, kiem_nguon=False)
    G3.noi_cuoi_macro(k, 'ClockMacro', MACRO)
    k.flush()
    a = k.ini.index(b'[History]')
    b = k.ini.index(b'\r\n[', a + 5) + 2
    blk = k.ini[a:b]
    for khoa, gt in (('ReadLink01', '0'), ('ReadVar01', '$600'), ('ReadMemLen01', '17'), ('SampleCycle01', chu_ky),
                     ('HoldPlace01', USB_PLACE), ('ExportCSV01', '1'), ('EnableMultiFile01', '1'),
                     ('MultiFileName01', 'OTL30A_'), ('MultiSaveTriggerVar01', '$617.0')):
        blk = dat(blk, khoa, gt)
    for i, ten in enumerate(TEN_COT):
        so = 3 + i
        blk = ten_utf16(blk, so, ten)
        blk = dat(blk, 'ColumnMemPos%02d' % so, str(i))
        blk = dat(blk, 'ColumnMemFmt%02d' % so, '1')   # .dpa: 1 = có dấu, 2 = không dấu (mo-phong-hmiapp.md)
        blk = dat(blk, 'ColumnIsCheck%02d' % so, '1')
    k.ini = k.ini[:a] + blk + k.ini[b:]
    o, h = k.save(out)
    print('T-B6U: buffer 1 = $600 x17, chu kỳ %s ms, HoldPlace01=%s, nhiều file -> %s %s'
          % (chu_ky, USB_PLACE, os.path.basename(o), h))


if __name__ == '__main__':
    main()
