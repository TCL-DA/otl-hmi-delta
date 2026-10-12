# -*- coding: utf-8 -*-
"""Z52 (12/10/2026) — địa chỉ WEB trên màn Cài đặt; một bản HMI dùng cho cả DOP-110WS (có cổng mạng, có web) và DOP-110CS (không).

Chủ máy: "bản này dùng cho cả HMI 110CS và 110WS; bản CS thì không có web, bản WS thì có web; cho nên bản WS trên HMI nên có chỗ
show ip ra cho người dùng biết ip mà truy cập lên web; bản CS thì chỗ show ip đó ẩn đi".

Cách làm (không cần hai bản dựng):
  - web 6081 (noVNC/panel_web.py chay_bao_ip) chạy trên máy tính nối panel, mỗi 5 s ghi IP LAN của máy tính + cổng + nhịp sống
    vào $1100..$1105 qua Modbus TCP (dòng bảng TCP riêng do bước này thêm — cả bản phát hành lẫn bản thử);
  - Lua (LUA_IP) mỗi ~2 s: nhịp sống đổi trong 15 s -> chuỗi 'Web a.b.c.d:port'; không có web nhưng panel có IP mạng
    (sys.GetInterParam NET1_IP1..4) -> 'IP a.b.c.d'; không có gì (110CS) -> chuỗi rỗng, cờ $1122.0 = 0 -> ô chữ ẨN.
  - ô chữ: ô nhập chữ 6.2 chép từ ô tên hồ sơ màn 6, ReadOnly = 1, đọc $1110 (24 ký tự ASCII), dưới tiêu đề màn Cài đặt (màn 1).
Ô $1100..$1122 đã đo trống (12/10, quét bản dựng + bảng TCP bản thử không phủ dải này)."""
import ui_kit_v28 as K
from ui_kit_v28 import W

O_WEB, O_CHU, O_CO = 1100, 1110, 1122
DONG_TCP = (4, O_WEB + 1, 6, '$%d' % O_WEB)        # DataMode, StartAddr (1-based), Length, MemAddr
HOP = (108, 58, 292, 80)          # tới trước nút VI / EN (x 298) — soi panel 12/10: hộp rộng hơn bị nút che đuôi ':6081'

LUA_IP = '''-- 12/10 (Z52): dia chi web (may tinh chay web ghi $1100..$1105) hoac IP panel; 110CS khong mang -> an
local ipNhip, ipCu, ipT, ipDem = -1, -1, 0, 0
local function ipSo(ten)
    local v = sys.GetInterParam(ten)
    return tonumber(v) or 0
end
local function ipWeb()
    ipDem = ipDem + 1
    if ipDem < 8 then return end
    ipDem = 0
    local hb = rd(1105)
    if hb ~= ipCu then ipCu = hb; ipT = coTick and sys.GetTick() or 0 end
    local s = ""
    if hb ~= 0 and coTick and msTu(ipT) <= 15000 and rd(1100) > 0 then
        s = "Web " .. rd(1100) .. "." .. rd(1101) .. "." .. rd(1102) .. "." .. rd(1103) .. ":" .. rd(1104)
    else
        local a = ipSo("NET1_IP1")
        if a > 0 then
            s = "IP " .. a .. "." .. ipSo("NET1_IP2") .. "." .. ipSo("NET1_IP3") .. "." .. ipSo("NET1_IP4")
        end
    end
    mem.inter.WriteAscii(1110, s .. string.rep(" ", 24 - string.len(s)), 24)
    wr(1122, (s ~= "") and 1 or 0)
end
'''


def them_dong_tcp(kit):
    """Thêm dòng ($1100 × 6) vào bảng Modbus TCP ở dòng tắt đầu tiên (DataMode 255 / trống). Đã có thì thôi."""
    kit.flush()
    a, b = W._sec(kit.ini, 'Modbus_TCP_Server')
    sec = kit.ini[a:b]
    for i in range(1, 17):
        s = '%03d' % i
        if W.getk(sec, 'MemAddr' + s) == DONG_TCP[3]:
            return i
        if W.getk(sec, 'DataMode' + s) in ('255', ''):
            if W.getk(sec, 'DataMode' + s) == '':
                raise K.LoiKit('Z52: bảng Modbus TCP không có dòng %s để thêm' % s)
            for khoa, v in zip(('DataMode', 'StartAddr', 'Length', 'MemAddr'), DONG_TCP):
                sec = W.setk(sec, khoa + s, v)
            kit.ini = kit.ini[:a] + sec + kit.ini[b:]
            return i
    raise K.LoiKit('Z52: bảng Modbus TCP đã đầy 16 dòng')


def dung(kit):
    import theme_otl as TO
    import ui_dock as DK
    kit.flush()
    goc = [i for i in range(kit.n('6')) if W.getk(kit.el('6', i)[0], 'Type') == '6' and W.getk(kit.el('6', i)[0], 'SubType') == '2']
    if not goc:
        raise K.LoiKit('Z52: màn 6 không còn ô nhập chữ 6.2 làm mẫu')
    x0, y0, x1, y1 = HOP
    i = kit.op('copy_element', sid='6', index=goc[0], to_screen='1', x=x0, y=y0, props={'Width': x1 - x0, 'Height': y1 - y0})['to']['index']
    kit.op('set_prop', sid='1', index=i, props={'ReadVar': '$%d' % O_CHU, 'WriteVar': '$%d' % O_CHU, 'ReadOnly': 1, 'StringLen': 24,
                                                'InterLockVar': 'None', 'Level': 0, 'IgnoreHistOP': 1})
    kit.chen_khoa('1', i, 'VisibleVar', '$%d.0' % O_CO)
    kit.chen_khoa('1', i, 'VisibleCondition', 0)
    nen = DK.so(TO.DA)                                       # nền màn Cài đặt: chữ nằm thẳng trên nền, không khung
    kit.op('set_state', sid='1', index=i, props=dict({k_: nen for k_ in K.FILLK + ('BgFillColor', 'BgFillEndColor', 'BgFillStopColor0', 'BgFillStopColor1')}, FontColor=DK.so(TO.CHU_2), FontBold=0,
                                                     FontSize0=14, FontSize1=14, FontAlign=33, wTextLen0='', wTextLen1=''))
    return {'o': i, 'tcp_dong': them_dong_tcp(kit)}
