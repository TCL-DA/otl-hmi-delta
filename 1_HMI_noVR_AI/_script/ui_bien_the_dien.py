# -*- coding: utf-8 -*-
"""BIẾN THỂ MÁY RANG ĐIỆN (14/10/2026, chủ máy: "như máy auto vậy nhưng mà bếp điện", HMI 110WS + 110CS).
Firmware: env 'dien' (MACHINE_HEAT_ELECTRIC_VX4, include/Config.h) — VX4 ID 6 đọc nhiệt BUỒNG, firmware ghi SV từ 'Nhiệt %'
(0..100 % -> 130..350 °C), nhiệt buồng lên HMI W40097, mất VX4 -> mã 298.
Sinh TỪ bản HMI chung đã dựng (ZOOM…, không đụng nguồn gas), chỉ đổi chữ + ô số:
  · ô Gas màn 2: nhãn 'Gas' -> 'Nhiệt' / 'Heat'; dòng 'Thực xx %' -> 'Thực xxx,x °C' = nhiệt buồng (đọc W40097, 1 số lẻ)
  · dock 'Lệnh gas' -> 'Lệnh nhiệt'; viên lửa 'Có lửa / Không lửa' -> 'Đang nung / Tắt nhiệt' (máy điện không có lửa)
  · nút Dừng 'Gas sẽ tắt / Gas vẫn bật' -> 'Nhiệt …'; chú giải đồ thị 'Gas %' -> 'Nhiệt %'
  · dòng cảnh báo mã 298 (chép dòng 297)
  · 110CS: đổi model DOP-110WS -> DOP-110CS (cùng 1024 × 600; panel không cổng mạng, Z52 tự ẩn dòng địa chỉ web)
    python ui_bien_the_dien.py <bản chung ZOOM.dpa> <thư mục ra>   -> <tên>-DIEN-110WS.dpa + <tên>-DIEN-110CS.dpa"""
import math
import os
import re
import sys

import ui_kit_v28 as K
from ui_kit_v28 import W

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_alarm_macro as TM  # noqa: E402
import t_misc as TMI  # noqa: E402

CHAMBER_W = '{Link2}1@W40097'
THAY = [  # (tìm, thay, ngôn ngữ) — mỗi cặp phải khớp >= 1 nhãn, không khớp thì báo
    ('Lệnh gas', 'Lệnh nhiệt', 'vi'), ('Gas valve', 'Heater', 'en'),
    ('Không lửa', 'Tắt nhiệt', 'vi'), ('No flame', 'Heat off', 'en'),
    ('Có lửa', 'Đang nung', 'vi'), ('Flame on', 'Heating', 'en'),
    ('Gas sẽ tắt', 'Nhiệt sẽ tắt', 'vi'), ('Gas shuts off', 'Heat shuts off', 'en'),
    ('Gas vẫn bật', 'Nhiệt vẫn bật', 'vi'), ('Gas stays ON', 'Heat stays ON', 'en'),
    ('Gas %', 'Nhiệt %', 'vi'), ('Gas %', 'Heat %', 'en'),
]
CANH_BAO = (298, 297, ('298 - Chamber controller VX4 lost (RS485 ID 6) - heater command cut',
                       '298 - Mất kết nối đồng hồ nhiệt buồng VX4 (RS485 ID 6) - đã cắt lệnh nhiệt'))


def _o_gas(kit):
    """Ô Gas màn 2: nhãn 'Gas', nhãn 'Thực', số thực W40067, đơn vị '%' cùng hàng — tìm theo nội dung, không theo số thứ tự."""
    kit.flush()
    ra = {}
    for i, (e, sts) in enumerate(W.elements_of(kit.ini, '2')):
        e = bytes(e)
        try:
            x, y = int(float(W.getk(e, 'X'))), int(float(W.getk(e, 'Y')))
        except (TypeError, ValueError):
            continue
        if not (800 <= x <= 950 and 140 <= y <= 220):
            continue
        t = (W.getstr(bytes(sts[0]), 'wTextLen1') or '').strip() if sts else ''
        if W.getk(e, 'ReadVar') == '{Link2}1@W40067':
            ra['so'] = i
        elif (W.getk(e, 'Type'), t) == ('10', 'Gas'):
            ra['nhan'] = i
        elif (W.getk(e, 'Type'), t) == ('10', 'Thực'):
            ra['thuc'] = i
        elif (W.getk(e, 'Type'), t) == ('10', '%') and y >= 190:
            ra['dv'] = i
    if sorted(ra) != ['dv', 'nhan', 'so', 'thuc']:
        raise K.LoiKit('ô Gas màn 2 không đủ 4 phần tử: %r' % ra)
    return ra


def _hang_tren(kit):
    """Chữ chế độ 'Tay / Manual' và 'Tự động / Auto' cùng hàng nhãn ô (căn phải, y ~150)."""
    ra = []
    for i, (e, sts) in enumerate(W.elements_of(kit.ini, '2')):
        e = bytes(e)
        try:
            x, y = int(float(W.getk(e, 'X'))), int(float(W.getk(e, 'Y')))
        except (TypeError, ValueError):
            continue
        t = (W.getstr(bytes(sts[0]), 'wTextLen1') or '').strip() if sts else ''
        if 850 <= x <= 870 and 145 <= y <= 155 and (W.getk(e, 'ReadVar') == '{Link2}1@W40015' or t == 'Tự động'):
            ra.append(i)
    return ra


def o_nhiet(kit):
    """Ô cũ (bộ soi LO99-DIEN): nhãn 'Gas' 824..856 nên 'Heat' xuống dòng 'Hea / t'; 'Chamber' chiếm chỗ số -> 245,6 hiện '4.5'.
    Nay: nhãn trên 822..872 (Nhiệt đậm 16 <= 47,4 px), chữ chế độ căn phải 868..929 (Manual <= 57,5 · Tự động 14 <= 56);
    hàng dưới giữ nhãn 'Thực / Act.' như ô Gió + Trống (°C nói rõ là nhiệt), số 859..905 (350.0 <= 41,5 px), °C 906..929."""
    o = _o_gas(kit)
    kit.text('2', o['nhan'], en='Heat', vi='Nhiệt')
    kit.text('2', o['dv'], en='°C', vi='°C')
    e = bytes(kit.el('2', o['nhan'])[0])
    t0, t1 = int(float(W.getk(e, 'Y'))), int(float(W.getk(e, 'Y'))) + int(float(W.getk(e, 'Height')))
    kit.hop('2', o['nhan'], (822, t0, 872, t1))
    for i in _hang_tren(kit):
        b = bytes(kit.el('2', i)[0])
        y, h = int(float(W.getk(b, 'Y'))), int(float(W.getk(b, 'Height')))
        kit.hop('2', i, (868, y, 929, y + h))
    e = bytes(kit.el('2', o['thuc'])[0])
    y0, y1 = int(float(W.getk(e, 'Y'))), int(float(W.getk(e, 'Y'))) + int(float(W.getk(e, 'Height')))
    w_nhan = int(math.ceil(max(K.rong_chu(s, 16, 0, 0, 'chay', True) for s in ('Thực', 'Act.'))))
    so_x0 = 819 + w_nhan + 2
    if 905 - so_x0 < int(math.ceil(K.rong_chu('350.0', 16, 0, 0, 'chay', True))):
        raise K.LoiKit('ô Nhiệt: số 350.0 không đủ chỗ (%d px)' % (905 - so_x0))
    kit.hop('2', o['thuc'], (819, y0, so_x0, y1))
    kit.hop('2', o['so'], (so_x0, y0, 905, y1))
    kit.hop('2', o['dv'], (906, y0, 929, y1))
    kit.dat_doc('2', o['so'], CHAMBER_W)
    # ô Gas cũ có GainValue 0,1 -> bỏ (W40097 đã ×10, DotNum 1 tự đặt dấu phẩy); để lại thì 245,6 hiện '24.5'
    kit.op('set_prop', sid='2', index=o['so'], props={'IntNum': 3, 'DotNum': 1, 'GainValue': 1})
    return o


# Cụm đổi theo nghĩa (chạy TRƯỚC phép đổi từ 'gas' chung) — đổi máy móc sẽ thành 'van nhiệt', 'tốn nhiệt'
CUM = [
    ('Co thang van gas: lệnh gas 100 % chỉ\r\nmở van tới mức này.', 'Co thang nhiệt: lệnh nhiệt 100 % chỉ\r\nlên tới mức này.', 'vi'),
    ('Scales the gas valve: a 100 % gas\r\ncommand opens the valve only to this\r\nlevel.',
     'Scales the heat: a 100 % heat\r\ncommand rises only to this\r\nlevel.', 'en'),
    ('tốn gas hơn', 'tốn điện hơn', 'vi'), ('more gas is used', 'more power is used', 'en'),
    ('nguồn gas', 'nguồn điện trở', 'vi'), ('gas supply', 'heater supply', 'en'),
    ('Auto: máy tự chỉnh gas, gió, trống', 'Auto: máy chỉnh nhiệt, gió, trống', 'vi'),
    # dpa_lint_text_fit so với bản gas (14/10): hai câu này dài thêm thì tràn ô
    ('PC/app điều khiển gas,', 'PC/app chỉnh nhiệt,', 'vi'),
    ('ở đoạn này; giảm nếu gas dao động liên\r\ntục.', 'ở đoạn này; giảm nếu nhiệt dao động\r\nliên tục.', 'vi'),
]
TU = {'vi': (('Gas', 'Nhiệt'), ('gas', 'nhiệt')), 'en': (('Gas', 'Heat'), ('gas', 'heat'))}


def _doi(kit, tim, thay, ng):
    kit.flush()
    try:
        kit.op('text_replace', find=tim, replace=thay, lang=ng)
        return 'ok'
    except Exception as ex:  # noqa: BLE001 — nhãn không có ở bản này: ghi lại, không dừng
        return 'KHONG CO (%s)' % str(ex)[:40]


def thay_chu(kit):
    kq = {}
    for tim, thay, ng in THAY + CUM:
        kq['%s:%s' % (ng, tim[:30])] = _doi(kit, tim, thay, ng)
    # mọi chữ 'gas' còn lại trên nhãn (Cài đặt, thẻ giải thích, chế độ…) — sai một chỗ thì sửa cả loại
    for ng, cap in TU.items():
        for tim, thay in cap:
            kq['tu %s:%s' % (ng, tim)] = _doi(kit, tim, thay, ng)
    kq['chu_giai_nong'] = _chu_giai_rong(kit)
    return kq


def _chu_giai_rong(kit):
    """Chú giải đồ thị 'Gas %' (ô 49 px) -> 'Nhiệt %' cần ~56 px: nới sang phải (bên phải chú giải là lề trống đồ thị)."""
    can = int(math.ceil(K.rong_chu('Nhiệt %', 16, 0, 0, 'chay', True))) + 4
    kit.flush()
    dem = 0
    for sid in ('2', '21'):
        for i, (e, sts) in enumerate(W.elements_of(kit.ini, sid)):
            e = bytes(e)
            if W.getk(e, 'Type') != '10' or not sts:
                continue
            if (W.getstr(bytes(sts[0]), 'wTextLen1') or '').strip() != 'Nhiệt %':
                continue
            x, y, w, h = (int(float(W.getk(e, k))) for k in ('X', 'Y', 'Width', 'Height'))
            if w < can:
                kit.hop(sid, i, (x, y, x + can, y + h))
                dem += 1
    return dem


def canh_bao(kit):
    ma, mau, (en, vi) = CANH_BAO
    kit.flush()
    ini = bytes(kit.ini)
    ids = [int(x) for x in re.findall(rb'\r\nAlarmEnable(\d{3})=', ini)]

    def dong(no):
        a_ = ini.find(('\r\nAlarmEnable%03d=' % no).encode())
        m = re.compile(('\r\nAlarmTriggerMin%03d-001=[^\r\n]*' % no).encode()).search(ini, a_)
        return a_, m.end()

    def ma_cua(no):
        a_, b_ = dong(no)
        seg = ini[a_:b_]
        return W.getk(seg, 'AlarmTriggerMax%03d-001' % no) if W.getk(seg, 'AlarmVar%03d' % no) == '{Link2}1@W40041' else None

    if any(ma_cua(n) == str(ma) for n in ids):
        return 'da co'
    m = [n for n in ids if ma_cua(n) == str(mau)]
    if len(m) != 1:
        raise K.LoiKit('cần 1 dòng cảnh báo %d làm mẫu, thấy %r' % (mau, m))
    a0, b0 = dong(m[0])
    so = max(ids) + 1
    e = b'\r\n' + TM._renumber(ini[a0 + 2:b0], m[0], so)
    e = W.setk(e, 'AlarmTriggerMax%03d-001' % so, ma)
    e = W.setstr(e, 'wMessageLen%03d-000' % so, en)
    e = W.setstr(e, 'wMessageLen%03d-001' % so, vi)
    cuoi = dong(max(ids))[1]
    kq = ini[:cuoi] + e + ini[cuoi:]
    kit.ini = bytearray(kq) if isinstance(kit.ini, bytearray) else kq
    kit.flush()
    return so


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    goc, ra = sys.argv[1], sys.argv[2]
    K.dung_font('Noto Sans')
    ten = os.path.splitext(os.path.basename(goc))[0]
    kit = K.Kit28(src=goc, kiem_nguon=False)
    print('o nhiet:', o_nhiet(kit))
    print('thay chu:', thay_chu(kit))
    print('canh bao 298: dong', canh_bao(kit))
    f_ws = os.path.join(ra, ten + '-DIEN-110WS.dpa').replace('\\', '/')
    print(kit.save(f_ws))
    kit2 = K.Kit28(src=f_ws, kiem_nguon=False)
    kit2.flush()
    ini2, kq = TMI.op_set_model(bytes(kit2.ini), 'DOP-110CS')
    kit2.ini = bytearray(ini2) if isinstance(kit2.ini, bytearray) else ini2
    print('110CS:', kq)
    print(kit2.save(os.path.join(ra, ten + '-DIEN-110CS.dpa').replace('\\', '/')))


if __name__ == '__main__':
    main()
