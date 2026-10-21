# -*- coding: utf-8 -*-
"""Z68 (21/10/2026) — trang Cài đặt 'Rang tự động, an toàn' (màn 39) + mặc định lần đầu cho $M53..$M61.

Chủ máy 21/10: "cài đặt $M53 để cài bù nhiệt agtron nữa, mới nhất ko có à" -> soát bảng $M firmware đọc với HMI LO110:
  · $M54 dropTrim (bù nhiệt xả theo thời gian — giữ màu Agtron khi mẻ lê, v3.10.0) KHÔNG có ô nào ghi -> firmware đọc 0 = TẮT.
  · $M55..$M61 (hạn / ổn định / dải giữ nhiệt làm nóng, cảnh báo DEV, khoá tự xả sau nạp, cửa xả khay mở tay thêm, chờ cửa
    trống đóng) cũng không có ô — firmware dùng số mặc định Config.h khi đọc 0, riêng $M60 = 0 là 'không cộng thêm'.
  · $M53 'Chế độ xả khay' CÓ ô (màn 9) nhưng env genericSTM32F103RC build cờ MACHINE_HAS_AUTO_ESCAPE_SWITCH = 0 -> firmware bỏ qua
    (sửa phía firmware: platformio.ini). Bật cờ thì panel đang để 0 sẽ NGỪNG tự xả khay -> HMI đặt mặc định lần đầu.

Làm:
  1. Màn 39 = chép màn 24 (giữ khung thẻ, khoá quyền dịch vụ, thanh trên); 8 thẻ $M54..$M61, bỏ thẻ thứ 9 và nút 'Giải thích'.
  2. Chuỗi trang Cài đặt 5 -> 24 -> 25 -> 39 -> 5 (trước: 25 -> 5).
  3. Ba ô điều hướng dock màn phông 26: Before Execute đóng thêm màn 39 (như Z42 / Z55); đèn mục Cài đặt sáng ở 39.
  4. Lua macDinhM(): MỘT lần (cờ $M1541 = 111) đặt mặc định cho ô nào đang = 0 — $M53 = 1 (tự xả khay như cũ), $M54 = 5
     (0,5 °C — mức đã gợi ý khách 10/09), $M55..$M61 = số mặc định của firmware ($M60 = 15 s như ghi chú Define.h).
Chạy SAU Z66, TRƯỚC Z64 (chữ mới được dịch 14 ngôn ngữ từ i18n/nguon.tsv 644..)."""
import sys

import ui_kit_v28 as K
import ui_tai_khoan as TK
from ui_kit_v28 import W

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_macro_compiler as MC  # noqa: E402
import t_alarm_macro as TM  # noqa: E402

MAN, MAU, MAN_PHONG = '39', '24', '26'
CO_MAC_DINH, GIA_TRI_CO = 1541, 111

# (ô cũ trên màn 24 -> địa chỉ mới, tiêu đề en / vi, dải en(=vi), Min, Max, IntNum, DotNum, mặc định lần đầu)
THE = (
    ('$M10', '$M54', 'Drop trim by roast time (°C)', 'Bù nhiệt xả theo thời gian (°C)', '0.0 … 1.0 °C', 0, 10, 2, 1, 5),
    ('$M8', '$M59', 'Auto drop lockout after charge (s)', 'Khoá tự xả sau khi nạp (s)', '0 … 600 s', 0, 600, 3, 0, 120),
    ('$M9', '$M58', 'Development warning (%)', 'Ngưỡng cảnh báo phát triển (%)', '0.0 … 50.0 %', 0, 500, 3, 1, 300),
    ('$M7', '$M55', 'Preheat deadline (s)', 'Hạn đạt nhiệt làm nóng (s)', '0 … 900 s', 0, 900, 3, 0, 180),
    ('$M27', '$M56', 'Preheat settle time (s)', 'Thời gian ổn định làm nóng (s)', '0 … 300 s', 0, 300, 3, 0, 45),
    ('$M30', '$M57', 'Preheat hold band (°C)', 'Dải giữ nhiệt làm nóng (°C)', '0.0 … 10.0 °C', 0, 100, 3, 1, 30),
    ('$M19', '$M60', 'Manual tray door extra (s)', 'Cửa xả khay mở tay thêm (s)', '0 … 120 s', 0, 120, 3, 0, 15),
    ('$M26', '$M61', 'Drum door close wait (s)', 'Chờ cửa trống đóng (s)', '0 … 300 s', 0, 300, 3, 0, 60),
)
O_BO = '$M28'                         # thẻ thứ 9 của màn 24 -> xoá cả thẻ
TIEU_DE = ('Settings ·\r\nAuto roast, safety', 'Cài đặt ·\r\nRang tự động, an toàn')

LUA = '''-- 21/10 (Z68): mac dinh LAN DAU cho $M53..$M61 (o nao dang = 0); co $M1541 = 111 -> khong dat lai nua
local mdXong = false
local function macDinhM()
    if mdXong then return end
    mdXong = true
    if mem.static.Read(%d) %% 65536 == %d then return end
    local mac = {%s}
    for i = 1, #mac, 2 do
        if mem.static.Read(mac[i]) %% 65536 == 0 then mem.static.Write(mac[i], mac[i + 1]) end
    end
    mem.static.Write(%d, %d)
end
''' % (CO_MAC_DINH, GIA_TRI_CO,
       ', '.join('%d, %d' % (int(o[2:]), v) for o, v in [('$M53', 1)] + [(t[1], t[9]) for t in THE]),
       CO_MAC_DINH, GIA_TRI_CO)


def _hop(el):
    return tuple(int(float(W.getk(el, k) or 0)) for k in ('X', 'Y', 'Width', 'Height'))


def _kieu(el):
    return (W.getk(el, 'Type') or '') + '.' + (W.getk(el, 'SubType') or '')


def _tim(kit, sid, dk):
    kit.flush()
    return [i for i in range(kit.n(sid)) if dk(kit.el(sid, i)[0], kit.el(sid, i)[1])]


def _mot(kit, sid, dk, ten):
    ra = _tim(kit, sid, dk)
    if len(ra) != 1:
        raise K.LoiKit('Z68 màn %s: %s — thấy %d phần tử' % (sid, ten, len(ra)))
    return ra[0]


def _chu(kit, sid, i):
    sts = kit.el(sid, i)[1]
    return (W.getstr(sts[0], 'wTextLen0') or '') if sts else ''


def _trong(h, the):
    x, y, w, hh = h
    return the[0] <= x and x + w <= the[0] + the[2] + 1 and the[1] <= y and y + hh <= the[1] + the[3] + 1


def _the_cua(kit, sid, i_o):
    """Khung thẻ (10.2, rộng 326) chứa ô nhập i_o."""
    x, y, _, _ = _hop(kit.el(sid, i_o)[0])
    ds = [j for j in _tim(kit, sid, lambda e, s: _kieu(e) == '10.2' and _hop(e)[2] == 326)
          if _trong((x, y, 116, 56), _hop(kit.el(sid, j)[0]))]
    if len(ds) != 1:
        raise K.LoiKit('Z68 màn %s: ô %s nằm trong %d khung thẻ' % (sid, i_o, len(ds)))
    return _hop(kit.el(sid, ds[0])[0])


def man_moi(kit):
    if MAN in map(str, W.screen_ids(kit.ini)):
        raise K.LoiKit('Z68: màn %s đã có' % MAN)
    kit.op('clone_screen', sid=MAU, new_id=int(MAN), name_en='Auto roast safety', name_vi='Rang tu dong an toan')
    kit.flush()
    # tiêu đề
    i_td = _mot(kit, MAN, lambda e, s: _kieu(e) == '10.6' and _hop(e)[:2] == (106, 8), 'tiêu đề (106, 8)')
    kit.text(MAN, i_td, en=TIEU_DE[0], vi=TIEU_DE[1])
    n_the = 0
    for cu, moi, en, vi, dai, lo, hi, so_nguyen, so_le, _ in THE:
        i = _mot(kit, MAN, lambda e, s, cu=cu: _kieu(e) == '6.1' and W.getk(e, 'WriteVar') == cu, 'ô nhập %s' % cu)
        the = _the_cua(kit, MAN, i)
        kit.op('set_prop', sid=MAN, index=i, props={'ReadVar': moi, 'WriteVar': moi, 'MinValue': lo, 'MaxValue': hi,
                                                     'IntNum': so_nguyen, 'DotNum': so_le})
        TK._mo_ta(kit, MAN, i, (en, vi))
        chu = [j for j in _tim(kit, MAN, lambda e, s: _kieu(e) == '10.6') if _trong(_hop(kit.el(MAN, j)[0]), the)]
        td = [j for j in chu if _hop(kit.el(MAN, j)[0])[2] == 302]
        dai_o = [j for j in chu if _hop(kit.el(MAN, j)[0])[2:] == (174, 24)]
        if len(td) != 1 or len(dai_o) != 1:
            raise K.LoiKit('Z68 thẻ %s: tiêu đề %d, dòng dải %d' % (cu, len(td), len(dai_o)))
        kit.text(MAN, td[0], en=en, vi=vi)
        kit.text(MAN, dai_o[0], en=dai, vi=dai)
        n_the += 1
    # thẻ thứ 9 (nút 'Giải thích' giữ lại — trỏ sang màn giải thích 40 ở giai_thich())
    i9 = _mot(kit, MAN, lambda e, s: _kieu(e) == '6.1' and W.getk(e, 'WriteVar') == O_BO, 'ô nhập %s' % O_BO)
    the9 = _the_cua(kit, MAN, i9)
    bo = set(j for j in range(kit.n(MAN)) if _trong(_hop(kit.el(MAN, j)[0]), the9))
    for j in sorted(bo, reverse=True):
        kit.op('delete_element', sid=MAN, index=j)
    kit.flush()
    # Trước -> 25, Sau -> 5 (màn mẫu 24: Trước 5 @x564, Sau 25 @x648)
    for x, dich, ten in ((564, '25', 'CONFIGURATION'), (648, '5', 'CONFIGURATION')):
        j = _mot(kit, MAN, lambda e, s, x=x: _kieu(e) == '1.10' and _hop(e)[:2] == (x, 8), 'nút x=%d' % x)
        kit.op('set_prop', sid=MAN, index=j, props={'GoToScreenID': dich, 'GoToScreenName': ten})
    return {'the': n_the, 'xoa': len(bo)}


def noi_chuoi(kit):
    """25 'Sau' 5 -> 39 ; 5 'Trước' 25 -> 39."""
    n = 0
    for sid, x, cu in (('25', 648, '5'), ('5', 564, '25')):
        j = _mot(kit, sid, lambda e, s, x=x: _kieu(e) == '1.10' and _hop(e)[:2] == (x, 8), 'màn %s nút x=%d' % (sid, x))
        if W.getk(kit.el(sid, j)[0], 'GoToScreenID') != cu:
            raise K.LoiKit('Z68 màn %s nút x=%d: đang tới %s, chờ %s' % (sid, x, W.getk(kit.el(sid, j)[0], 'GoToScreenID'), cu))
        kit.op('set_prop', sid=sid, index=j, props={'GoToScreenID': MAN, 'GoToScreenName': 'Auto roast safety'})
        n += 1
    return n


# ------------------------------------------------------------------ màn giải thích 40 (chủ máy 21/10: "ủa không có giải thích à")
MAN_GT, MAU_GT = '40', '33'           # chép màn giải thích của trang 24 (cùng lưới thẻ 3 × 3, cùng hàng đầu)
TIEU_DE_GT = ('Guide · Auto roast, safety', 'Giải thích · Rang tự động, an toàn')
# Lời soạn từ firmware: Program.h (dropTempTarget, batchRunning, devWarned, loop2Ti) + Preheat_PID.h (svEff, WU_HOLDING).
# (en, vi) LIỀN — bọc dòng bằng bo_dong() lúc dựng; i18n/nguon.tsv giữ đúng chuỗi đã bọc (¶) làm khoá tra bản dịch.
GIAI = (
    ('Auto roast, DEV over 3 min: a batch over 15 s behind the profile drops this much lower (earlier); ahead, this much '
     'higher. Keeps Agtron colour. 0 = off.',
     'Rang tự động, DEV quá 3 phút: mẻ chậm hơn mẫu quá 15 s thì xả thấp hơn (sớm hơn) đúng số này, nhanh hơn thì xả cao '
     'hơn. Giữ màu Agtron. 0 = tắt.'),
    ('For this long after charge the machine does not auto drop or start early cooling. Stops a low drop temperature from '
     'dropping at once. 0 = 120 s.',
     'Trong khoảng này sau khi nạp, máy không tự xả, không bật làm nguội sớm. Chặn hồ sơ nhiệt xả thấp xả ngay khi vừa đổ '
     'hạt. 0 = 120 s.'),
    ('Buzzer and warning once per batch when development passes this share of the roast time. Warning only: never drops '
     'by itself. 0 = 30 %.',
     'Kêu chuông và báo một lần mỗi mẻ khi thời gian phát triển vượt tỉ lệ này của thời gian rang. Chỉ cảnh báo, máy không '
     'tự xả. 0 = 30 %.'),
    ('The preheat setpoint ramps from the start BT to the target over this time. Shorter: fires harder at first. 0 = 180 s.',
     'Điểm đặt làm nóng đi dần từ BT lúc bắt đầu tới nhiệt đích trong thời gian này. Ngắn hơn: đốt mạnh hơn lúc đầu. '
     '0 = 180 s.'),
    ('Once the preheat is holding, this settling time is skipped before hold stability is judged (PID auto-tune check). '
     '0 = 45 s.',
     'Sau khi làm nóng chuyển sang giữ nhiệt, bỏ qua khoảng ổn định này rồi mới chấm độ ổn định (kiểm tự dò PID). 0 = 45 s.'),
    ('Within target ± this band the preheat switches to holding. Above target + band at start, it cools first. '
     '0 = 3.0 °C.',
     'BT trong đích ± dải này thì làm nóng chuyển sang giữ nhiệt. Lúc bắt đầu cao hơn đích + dải thì chờ nguội trước. '
     '0 = 3,0 °C.'),
    ('Tray mode cooling only: a tray door opened by hand closes after the tray discharge time plus this; buzzer 5 s '
     'before. 0 = no extra.',
     'Khi xả khay để tay: cửa khay mở tay tự đóng sau thời gian xả khay cộng thêm số này, còi báo trước 5 s. '
     '0 = không cộng thêm.'),
    ('After drop, if the drum door is still open this long the cylinder counts as stuck: the machine stops and will not '
     'charge. 0 = 60 s.',
     'Sau khi xả, cửa trống còn mở quá thời gian này thì coi như xi-lanh kẹt: máy dừng, không nạp mẻ sau. 0 = 60 s.'),
)
RONG_LOI, DONG_TOI_DA = 302, 4


def bo_dong(s):
    """Bọc dòng lời giải thích như Z42 (chữ thân 16, ô 302 px). Dùng chung cho bước dựng và bước thêm câu i18n."""
    import re
    co, dam = K.VAI['nhan']
    nb = ' '                                                       # cụm số + đơn vị và '0 = …' không bị ngắt giữa chừng
    s = re.sub(r'(\d+(?:[.,]\d+)?) (s|°C|%|min|phút)(?!\w)', lambda m: m.group(1) + nb + m.group(2), s)
    s = re.sub(r'\b0 = ', '0' + nb + '=' + nb, s)
    d = [x for p in s.split('\n') for x in K.ngat_dong(p, co, dam, RONG_LOI, 'chay', False, None)]
    if len(d) > DONG_TOI_DA:
        raise K.LoiKit('Z68 giải thích quá %d dòng: %r' % (DONG_TOI_DA, s[:50]))
    return '\r\n'.join(d)


def giai_thich(kit):
    if MAN_GT in map(str, W.screen_ids(kit.ini)):
        raise K.LoiKit('Z68: màn %s đã có' % MAN_GT)
    kit.op('clone_screen', sid=MAU_GT, new_id=int(MAN_GT), name_en='Guide auto roast', name_vi='Giai thich rang tu dong')
    kit.flush()
    i_td = _mot(kit, MAN_GT, lambda e, s: _kieu(e) == '10.6' and _hop(e) == (106, 8, 528, 70), 'tiêu đề màn giải thích')
    kit.text(MAN_GT, i_td, en=TIEU_DE_GT[0], vi=TIEU_DE_GT[1])
    i_lai = _mot(kit, MAN_GT, lambda e, s: _kieu(e) == '1.10' and _hop(e) == (648, 8, 70, 70), "nút 'Quay lại'")
    kit.op('set_prop', sid=MAN_GT, index=i_lai, props={'GoToScreenID': MAN, 'GoToScreenName': 'Auto roast safety'})
    TK._mo_ta(kit, MAN_GT, i_lai, ('Back to settings page %s' % MAN, 'Ve trang thong so %s' % MAN))
    cot, hang = (8, 349, 690), (86, 228, 370)
    for k_, ((_, _, en, vi, *_), (b_en, b_vi)) in enumerate(zip(THE, GIAI)):
        x, y = cot[k_ % 3], hang[k_ // 3]
        td = _mot(kit, MAN_GT, lambda e, s, x=x, y=y: _kieu(e) == '10.6' and _hop(e) == (x + 12, y + 8, 302, 22), 'tên thẻ %d' % k_)
        loi = _mot(kit, MAN_GT, lambda e, s, x=x, y=y: _kieu(e) == '10.6' and _hop(e) == (x + 12, y + 34, 302, 92),
                   'lời thẻ %d' % k_)
        kit.text(MAN_GT, td, en=en, vi=vi)
        kit.text(MAN_GT, loi, en=bo_dong(b_en), vi=bo_dong(b_vi))
    the9 = (690, 370, 326, 132)
    bo = [j for j in range(kit.n(MAN_GT)) if _trong(_hop(kit.el(MAN_GT, j)[0]), the9)]
    for j in sorted(bo, reverse=True):
        kit.op('delete_element', sid=MAN_GT, index=j)
    kit.flush()
    # nút 'Giải thích' của trang 39 (chép từ 24, đang trỏ 33) -> 40
    j = _mot(kit, MAN, lambda e, s: _kieu(e) == '1.10' and W.getk(e, 'GoToScreenID') == MAU_GT, "nút 'Giải thích' màn 39")
    kit.op('set_prop', sid=MAN, index=j, props={'GoToScreenID': MAN_GT, 'GoToScreenName': 'Guide auto roast'})
    return {'the': len(GIAI), 'xoa': len(bo)}


def dock_dong(kit):
    """Ba ô điều hướng dock màn phông: Before Execute đóng thêm màn 39 + 40 (như Z55 với 36)."""
    n = 0
    for x in (8, 108, 208):
        kit.flush()
        i = _mot(kit, MAN_PHONG, lambda e, s, x=x: W.getk(e, 'Type') == '1' and _hop(e) == (x, 522, 86, 70), 'ô dock x=%d' % x)
        ini = bytes(kit.ini)
        mb = TM._find_block(ini, MAN_PHONG, i, 'BeforeExecMacro')
        cu = MC.decompile(ini[mb['body_a']:mb['body_a'] + mb['n']])
        if 'CLOSESUBSCREEN %s' % MAN in cu:
            continue
        if 'CLOSESUBSCREEN 36' not in cu:
            raise K.LoiKit('Z68 phông: Before Execute ô x=%d chưa có Z55:\n%s' % (x, cu))
        kit.ini, _ = TM.op_macro_write(kit.ini, cu.rstrip('\n') + '\nCLOSESUBSCREEN %s\nCLOSESUBSCREEN %s\n' % (MAN, MAN_GT),
                                       sid=MAN_PHONG, index=i, kind='BeforeExecMacro')
        n += 1
    kit.flush()
    return n


def den_cai_dat(kit):
    """Đèn mục Cài đặt dock sáng ở màn 39 / 40: MỘT khối dải >= 39 / <= 40 trước dòng chép $940 (như Z42) — không nới dải 32..36
    (37 / 38 là Ngôn ngữ). Macro đồng hồ sát trần 512 dòng của Delta -> chặn ở 505 như Z42."""
    kit.flush()
    ini = bytes(kit.ini)
    mb = TM._find_block(ini, None, None, 'ClockMacro')
    s = MC.decompile(ini[mb['body_a']:mb['body_a'] + mb['n']])
    cu = '$940 = $941\n'
    if s.count(cu) != 1:
        raise K.LoiKit('Z68 macro đồng hồ: không thấy đúng một dòng %r' % cu)
    them = 'IF {Link2}1@W40022 >= %s\n\tIF {Link2}1@W40022 <= %s\n\t\t$941 = 1\n\tENDIF\nENDIF\n' % (MAN, MAN_GT)
    if them in s:
        return s.count('\n')
    s = s.replace(cu, them + cu)
    if s.count('\n') > 505:
        raise K.LoiKit('Z68: macro đồng hồ %d dòng — sát trần 512 của Delta' % s.count('\n'))
    kit.ini, _ = TM.op_macro_write(kit.ini, s, kind='ClockMacro')
    kit.flush()
    return s.count('\n')


def them_lua(kit):
    import ui_g4h as G4H
    kit.flush()
    a, b = G4H._khoi(kit.ini, 'LuaData')
    s = G4H.kiem_lua_khoi(bytes(kit.ini[a:b])).decode('utf-8')
    if 'macDinhM()' in s:
        return 0
    for cu, moi in (('        cauHinh()\n', '        cauHinh()\n        macDinhM()\n'),
                    ('\nlocal sCu = coTick', '\n' + LUA + '\nlocal sCu = coTick')):
        if s.count(cu) != 1:
            raise K.LoiKit('Z68 Lua: không khớp đúng một đoạn %r' % cu[:40])
        s = s.replace(cu, moi)
    kit.ini = kit.ini[:a] + G4H.lua_khoi(bytes(kit.ini[a:b]), s.encode('utf-8')) + kit.ini[b:]
    kit.flush()
    return s.count('\n')


def dung(kit):
    kit.flush()
    dem = {'man39': man_moi(kit)}
    dem['man40'] = giai_thich(kit)
    dem['chuoi'] = noi_chuoi(kit)
    dem['dock'] = dock_dong(kit)
    dem['den'] = den_cai_dat(kit)
    dem['lua'] = them_lua(kit)
    return dem


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    kit = K.Kit28(src=sys.argv[1], kiem_nguon=False)
    print(dung(kit))
    print(kit.save(sys.argv[2]))
