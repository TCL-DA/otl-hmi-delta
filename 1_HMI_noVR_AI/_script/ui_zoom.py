# -*- coding: utf-8 -*-
"""08/10/2026 tối — chủ máy: đồ thị tự giãn 5 -> 10 -> 15 -> 20 -> 30 -> 35 phút, "mượt, không méo kiểu đầu to đuôi nhỏ";
bộ ghi USB "nhuyễn lên 1 s/lần".
Delta 9.1 chỉ phóng theo bội số nguyên của khung gốc (T-B13) và xếp điểm CÁCH ĐỀU theo thứ tự — đổi chu kỳ giữa chừng thì méo.
Cách làm: bộ ghi 1 (đồ thị) lấy mẫu THEO BIT, Lua giữ số liệu gốc mỗi giây và tới 90 % khung thì xoá + ghi lại cả đường theo
chu kỳ mới (khung × 60 / 168) — xem thu-nghiem/AP4/lua_do_thi_gian.lua.
  Z1 [History] bộ ghi 1: ReadVar $600 -> $1700 (cùng bố cục 13 word), Trigger01=1, DataSamplingVar01=$1720.0,
     DataClearVar01 $945.0 -> $1721.0 (Lua giữ)
  Z2 bộ ghi 2 (USB): SampleCycle02 9000 -> 1000 ms
  Z3 bộ ghi 3 MỚI = bộ ghi 1 cũ (12,5 s, $600 × 13, khoá $942.0, xoá $945.0) cho bảng lịch sử 10:1 (ReadBuffer 1 -> 3):
     bảng không bị dòng ghi lại của đồ thị làm loạn giờ
  Z4 đồ thị 2:77 + 21:11: XZoomInVar/OutVar/ResetVar $944.x -> $1722.x (Lua chỉ bấm về gốc lúc đầu mẻ); đoạn macro đồng hồ
     tự phóng $944…$949 (đợt I4) còn chạy nhưng không còn nối vào đâu — bản phát hành xoá bằng công cụ macro
  Z5 Lua = Lua của nguồn + phần đồ thị + nhịp 1 giây của bản ghi EM theo giờ HMI (vòng Lua chậm lại khi đồ thị ghi lại)
    python ui_zoom.py <nguồn.dpa> <ra.dpa>"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_g4h as G4H  # noqa: E402

LUA_DO_THI = K.HS + '/thu-nghiem/AP4/lua_do_thi_gian.lua'
DO_THI = (('2', '77'), ('21', '11'))
BANG = ('10', '1')
ZOOM = {'XZoomInVar': '$1722.0', 'XZoomOutVar': '$1722.1', 'XZoomResetVar': '$1722.2'}
BG1 = {'ReadVar01': '$1700', 'Trigger01': '1', 'DataSamplingVar01': '$1720.0', 'DataClearVar01': '$1721.0'}
BG2 = {'SampleCycle02': '1000'}


def _dat(lines, khoa, gia_tri):
    tien_to = khoa + '='
    vt = [i for i, ln in enumerate(lines) if ln.startswith(tien_to)]
    if len(vt) != 1:
        raise SystemExit('[History] khoá %s có %d dòng' % (khoa, len(vt)))
    lines[vt[0]] = tien_to + gia_tri


def _doi_hau_to(ln):
    """Dòng của bộ ghi 1 -> bộ ghi 3: hậu tố 01 -> 03 (và -01 -> -03); khoá Column* đánh số theo cột, giữ nguyên."""
    if '=' not in ln or ln.startswith('Column'):
        return ln
    k, v = ln.split('=', 1)
    if re.search(r'-01$', k):
        k = k[:-3] + '-03'
    elif k.endswith('01'):
        k = k[:-2] + '03'
    else:
        raise SystemExit('khoá bộ ghi 1 không có hậu tố 01: %s' % k)
    if k == 'Title03':
        v = 'H0003'
    elif k == 'MultiFileName03':
        v = 'DataLog3'
    return k + '=' + v


def bo_ghi(blk):
    lines = blk.decode('latin-1').split('\r\n')
    vt = {ln.split('=')[0]: i for i, ln in enumerate(lines) if '=' in ln}
    if 'ReadLink03' in vt or lines[vt['HistoryCount']] != 'HistoryCount=2':
        raise SystemExit('[History] không phải 2 bộ ghi như R0')
    if lines[vt['ReadVar01']] != 'ReadVar01=$600' or lines[vt['SampleCycle01']] != 'SampleCycle01=12500':
        raise SystemExit('bộ ghi 1 không còn là $600 / 12,5 s — xét lại')
    bg3 = [_doi_hau_to(ln) for ln in lines[vt['ReadLink01']:vt['CSVTitleRow01'] + 1]]
    for k, v in BG1.items():
        _dat(lines, k, v)
    for k, v in BG2.items():
        _dat(lines, k, v)
    _dat(lines, 'HistoryCount', '3')
    cuoi = vt['CSVTitleRow02'] + 1
    lines = lines[:cuoi] + bg3 + lines[cuoi:]
    return '\r\n'.join(lines).encode('latin-1')


def lua_moi(cu):
    s = cu.decode('utf-8')
    them = open(LUA_DO_THI, encoding='utf-8').read()
    nhip_cu = ('        nhip = nhip + 1\n'
               '        if nhip >= 4 then                    -- 4 x 250 ms = 1 giay\n'
               '            nhip = 0\n')
    nhip_moi = ('        nhip = nhip + 1\n'
                '        -- 08/10: 1 giay theo sys.GetTick (vong Lua cham lai khi do thi ghi lai; gio board $622 chi doi theo phut)\n'
                '        local giayMoi = false\n'
                '        if coTick then\n'
                '            if msTu(sCu) >= 1000 then\n'
                '                sCu = (msTu(sCu) > 5000) and sys.GetTick() or ((sCu + 1000) % 4294967296)\n'
                '                giayMoi = true\n'
                '            end\n'
                '        elseif nhip >= 4 then giayMoi = true end\n'
                '        if giayMoi then\n'
                '            nhip = 0\n')
    for cu_, moi_ in ((nhip_cu, nhip_moi), ('        phucVu()\n', '        phucVu()\n        doThi()\n'),
                      ('\nwhile true do\n', '\n' + them + '\nlocal sCu = coTick and sys.GetTick() or 0\nwhile true do\n')):
        if s.count(cu_) != 1:
            raise SystemExit('Lua nguồn không khớp đoạn: %r' % cu_[:60])
        s = s.replace(cu_, moi_)
    return s.encode('utf-8')


def lam(src, out):
    kit = K.Kit28(src=src, kiem_nguon=False)
    kit.flush()
    a, b = G4H._khoi(kit.ini, 'History')
    kit.ini = kit.ini[:a] + bo_ghi(bytes(kit.ini[a:b])) + kit.ini[b:]
    a, b = G4H._khoi(kit.ini, 'LuaData')
    cu = G4H.kiem_lua_khoi(bytes(kit.ini[a:b]))
    kit.ini = kit.ini[:a] + G4H.lua_khoi(bytes(kit.ini[a:b]), lua_moi(cu)) + kit.ini[b:]
    for sid, pid in DO_THI:
        kit.op('set_prop', sid=sid, index=kit.idx(sid, pid), props=ZOOM)
    kit.op('set_prop', sid=BANG[0], index=kit.idx(*BANG), props={'ReadBuffer': 3})
    return kit.save(out)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(lam(sys.argv[1], sys.argv[2]))
