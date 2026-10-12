# -*- coding: utf-8 -*-
"""Z40 (10/10/2026 tối, chủ máy chốt 17:45: "dời cả khối, web 6081 nhận cả hai bản HMI cũ / mới") — DỜI CẢ KHỐI ô nội bộ
$600..$699 -> $820..$919 (+220).

VÌ SAO: panel là Modbus RTU Slave nên word board W400nn CHÍNH LÀ ô nội bộ $(nn-1). Board ghi bảng ngày giờ 30 hồ sơ vào
W40601..W40810 = $600..$809 (lúc khởi động, lúc bấm 'Làm mới' màn Hồ sơ, mỗi lần cửa xả đóng) -> đè lên các ô v28 đặt trong
$600..$699; ngược lại macro v28 ghi số liệu vào đó nên màn Hồ sơ hiện ngày giờ rác ('01/88/57 86:86'). Vùng board KHÔNG ghi:
$811..$919. Đợt 10/10 chiều đã dời riêng ô của thẻ tiến trình ($680..$699 -> $900..$919, cùng quy tắc +220); gói này dời nốt.

CÁCH LÀM (bước ĐẦU của ui_zoom.lam, trước mọi bước khác):
  · bản nguồn R0 giữ nguyên ở $600 (đã commit, bộ gác / bài thử của R0 không đổi) -> doi() dời nội dung ĐÃ NẰM SẴN trong R0:
    phần tử + [History] + macro (dpa_writer._op_replace_address, khớp đúng lề: không đụng $M6dd, $6ddd, giữ bit '.n'),
    bảng Modbus TCP dòng 3 ($600 × 28 -> $819 × 29), Lua của nguồn (doi_lua: tham số đầu của rd / wr);
  · mã nguồn của bước ZOOM (ui_zoom / ui_khoa / ui_preheat / ui_tai_khoan / ui_tho + 4 file Lua) viết THẲNG địa chỉ mới;
  · Ô ĐÁNH DẤU $819 = 820 (macro đồng hồ ghi mỗi nhịp): web 6081 / lò ảo / công cụ đọc qua TCP đọc $819 — bằng 820 thì khối
    ở $820, khác (bản HMI cũ: 0 hoặc ngoại lệ Modbus) thì khối ở $600;
  · kiem_sach() ở CUỐI ui_zoom.lam: còn bất kỳ chỗ nào trỏ $600..$699 (phần tử, history, macro, bảng TCP, Lua) -> DỪNG dựng."""
import base64
import re
import sys

import ui_kit_v28 as K
from ui_kit_v28 import W

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_writer as DPW  # noqa: E402
from dpa_core import addr_values, macro_blocks, src_lines  # noqa: E402

DAU, CUOI, LECH = 600, 699, 220
O_DAU = '$819'                       # ô đánh dấu: giá trị = địa chỉ đầu khối (820)
DONG_TCP = '003'                     # dòng 3 của [Modbus_TCP_Server] trong R0: (4, 601, 28, '$600')
TCP_CU = ('4', '601', '28', '$600')
TCP_MOI = (4, 820, 29, O_DAU)        # $819 (đánh dấu) + $820..$847 (28 word như cũ; $847 = Khoá web)
MACRO_DAU = '#v28 Z40 (10/10): o danh dau - khoi so lieu noi bo da doi +220 (ban HMI cu: o nay = 0)\n%s = %d\n' % (O_DAU, DAU + LECH)
RX_O = re.compile(r'(?<![\w$])\$(\d+)(?:\.\d+)?(?!\d)')
RX_LUA_HAM = re.compile(r'\b(rd|wr)\(\s*(6\d\d)\b(?!\s*[*/])')
RX_LUA_DO = re.compile(r'(?<![\w$])\$(6\d\d)(?!\d)')
RX_LUA_KHOI = re.compile(rb'<EXTENT>LuaXmlFileLen=\d+\r\n.*?<content>([A-Za-z0-9+/=]*)</content>', re.S)


def _trong_khoi(n, lo=DAU, hi=CUOI):
    return lo <= n <= hi


def _dung(ini, lo, hi):
    """{ô: số lần} mọi chỗ trỏ $lo..$hi ở phần tử / history / cảnh báo (khoá *Var*) và trong macro."""
    ra = {}
    for _k, v, _off in addr_values(ini):
        for m in RX_O.finditer(v):
            if _trong_khoi(int(m.group(1)), lo, hi):
                ra[int(m.group(1))] = ra.get(int(m.group(1)), 0) + 1
    for mb in macro_blocks(ini):
        for ln in src_lines(mb['lines']):
            for m in RX_O.finditer(ln):
                if _trong_khoi(int(m.group(1)), lo, hi):
                    ra[int(m.group(1))] = ra.get(int(m.group(1)), 0) + 1
    return ra


def _tcp(ini):
    a, b = W._sec(ini, 'Modbus_TCP_Server')
    return a, b, ini[a:b]


def doi_lua(s):
    """Lua của bản nguồn R0 (lua_ghi_me_usb.lua, đọc $600..$626): tham số ĐẦU của rd / wr trong khối -> +220; chú thích $6dd
    đổi theo cho khớp. Không đụng số khác (600 ms, 'bt10 >= 600')."""
    s2, n = RX_LUA_HAM.subn(lambda m: '%s(%d' % (m.group(1), int(m.group(2)) + LECH), s)
    s2 = RX_LUA_DO.sub(lambda m: '$%d' % (int(m.group(1)) + LECH), s2)
    if not n:
        raise K.LoiKit('Z40: Lua nguồn không có rd / wr nào trong $%d..$%d — đã dời rồi?' % (DAU, CUOI))
    return s2, n


def doi(kit):
    """Dời nội dung có sẵn của bản nguồn. Chặn dời hai lần: bảng TCP dòng 3 phải còn ($600 × 28) và vùng đích phải trống."""
    import ui_g3 as G3
    kit.flush()
    ini = bytes(kit.ini)
    a, b, sec = _tcp(ini)
    co = tuple(W.getk(sec, k_ + DONG_TCP) for k_ in ('DataMode', 'StartAddr', 'Length', 'MemAddr'))
    if co != TCP_CU:
        raise K.LoiKit('Z40: bảng Modbus TCP dòng 3 = %r (mong %r) — bản nguồn không phải R0 khối $600, hoặc đã dời' % (co, TCP_CU))
    dich = _dung(ini, DAU + LECH - 1, CUOI + LECH)
    if dich:
        raise K.LoiKit('Z40: vùng đích $%d..$%d đã có người dùng: %r' % (DAU + LECH - 1, CUOI + LECH, sorted(dich)))
    truoc = _dung(ini, DAU, CUOI)
    ini, kq = DPW._op_replace_address(ini, {'$%d' % n: '$%d' % (n + LECH) for n in range(DAU, CUOI + 1)})
    a, b, sec = _tcp(ini)
    for k_, v in zip(('DataMode', 'StartAddr', 'Length', 'MemAddr'), TCP_MOI):
        sec = W.setk(sec, k_ + DONG_TCP, v)
    kit.ini = ini[:a] + sec + ini[b:]
    kit.flush()
    G3.noi_cuoi_macro(kit, 'ClockMacro', MACRO_DAU)
    con = _dung(bytes(kit.ini), DAU, CUOI)
    if con:
        raise K.LoiKit('Z40: sau khi dời còn trỏ $%d..$%d: %r' % (DAU, CUOI, sorted(con)))
    return {'o_cu': len(truoc), 'var': kq['var_changed'], 'dong_macro': kq['macro_lines_changed'],
            'tcp': '%s x %d' % (TCP_MOI[3], TCP_MOI[2])}


def kiem_sach(kit):
    """Gác cuối bước dựng: KHÔNG còn chỗ nào trỏ $600..$699 — phần tử / history / macro, mọi dòng 'khoá=…$6dd…' ngoài vùng nhị
    phân, bảng TCP, Lua (rd / wr / cộng gốc 600). Ô đánh dấu phải được macro ghi."""
    kit.flush()
    ini = bytes(kit.ini)
    loi = []
    con = _dung(ini, DAU, CUOI)
    if con:
        loi.append('phần tử / macro: %r' % sorted(con))
    prot = DPW._protected(ini)
    import bisect
    dau = [r[0] for r in prot]
    for m in re.finditer(rb'\r\n([A-Za-z_][\w-]*)=([^\r\n]*\$6\d\d(?!\d)[^\r\n]*)', ini):
        i = bisect.bisect_right(dau, m.start(2)) - 1
        if i >= 0 and prot[i][0] <= m.start(2) < prot[i][1]:
            continue
        loi.append('khoá %s=%s' % (m.group(1).decode('latin-1'), m.group(2).decode('latin-1')[:60]))
    m = RX_LUA_KHOI.search(ini)
    if not m:
        loi.append('không thấy khối Lua')
    else:
        lua = base64.b64decode(m.group(1)).decode('utf-8', 'replace')
        ma = '\n'.join(ln.split('--', 1)[0] for ln in lua.split('\n'))            # bỏ chú thích
        for mm in re.finditer(r'\b(?:rd|wr)\(\s*(?:[A-Za-z_]\w*\s*\+\s*)?(\d+)', ma):
            if _trong_khoi(int(mm.group(1))):
                loi.append('Lua %s' % mm.group(0))
    if _dung(ini, int(O_DAU[1:]), int(O_DAU[1:])).get(int(O_DAU[1:]), 0) < 1:
        loi.append('macro không ghi ô đánh dấu %s' % O_DAU)
    if loi:
        raise K.LoiKit('Z40 còn trỏ khối cũ $%d..$%d (board ghi đè):\n  ' % (DAU, CUOI) + '\n  '.join(loi[:30]))
    return len(_dung(ini, DAU + LECH, CUOI + LECH))
