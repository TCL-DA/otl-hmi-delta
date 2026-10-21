# -*- coding: utf-8 -*-
"""21/10/2026 — dựng NHANH bản ZOOM108 từ R0-1021-Z65b.dpa (= bản ZOOM đã qua Z65, CHƯA Z64) — cùng cách các bản 100..107.
Các sửa ở bước SỚM của ui_zoom.lam (đã sửa trong nguồn cho lần dựng trọn sau) được vá thẳng vào Z65b:
  · Lua: lua_do_thi_gian.lua thêm goiY() ($815) + lamMoiHoSo() (đảo W40039 khi mở Hồ sơ); lua_tho.lua câu 8 'Chờ lồng nguội'
  · màn thợ: đèn $887 (tiêu đề + câu việc) thêm trạng thái 8 (ui_tho.TEN / VIEC [8])
  · hộp gợi ý đồ thị màn 2 / 21 đọc $815.0 (thay $816.0) + hộp mới mã 53 đọc $815.1 (ui_zoom.goi_y_do_thi)
rồi Z66 (ui_sua_soat.dung) -> Z64 (14 ngôn ngữ) -> Z67 (ui_sua_soat.mo_ta).
    python dung_nhanh_lo108.py <Z65b.dpa> <ZOOM108-NN.dpa>"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
SCRIPT = 'F:/Project/113_HMI/1_HMI_noVR_AI/_script'
sys.path.insert(0, SCRIPT)
os.chdir(SCRIPT)
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402
import ui_g4h as G4H  # noqa: E402

LUA_DT_CU = b'local function doThi()\n    xoaKhiStart()\n    gioConTro()'
LUA_THO_CU = b'        cau = gd\n    elseif rd(939) ~= 0 then'


def va_lua(kit):
    """Thay hai đoạn Lua bằng bản mới lấy từ chính tệp nguồn AP4 (mỗi đoạn phải gặp đúng 1 lần)."""
    here = os.path.dirname(os.path.abspath(__file__))
    dt = open(os.path.join(here, 'lua_do_thi_gian.lua'), 'rb').read().replace(b'\r\n', b'\n')
    tho = open(os.path.join(here, 'lua_tho.lua'), 'rb').read().replace(b'\r\n', b'\n')
    a_ = dt.index(b'-- 21/10 (Z66, soat panel that)')
    dt_moi = dt[a_:dt.index(b'    gioConTro()', a_) + len(b'    gioConTro()')]
    a_ = tho.index(b'        cau = gd\n')
    tho_moi = tho[a_:tho.index(b'    elseif rd(939) ~= 0 then', a_) + len(b'    elseif rd(939) ~= 0 then')]
    a, b = G4H._khoi(kit.ini, 'LuaData')
    cu = G4H.kiem_lua_khoi(bytes(kit.ini[a:b]))
    for old, new in ((LUA_DT_CU, dt_moi), (LUA_THO_CU, tho_moi)):
        if cu.count(old) != 1:
            raise SystemExit('Lua: đoạn cũ gặp %d lần (mong 1): %r' % (cu.count(old), old[:40]))
        cu = cu.replace(old, new)
    kit.ini = kit.ini[:a] + G4H.lua_khoi(bytes(kit.ini[a:b]), cu) + kit.ini[b:]
    return len(cu)


def tho_trang_thai_8(kit):
    import ui_tho as TH
    n = 0
    for cap, vai, hop in ((TH.TEN, 'giai-doan', (298, 180, 706, 240)), (TH.VIEC, 'huong-dan', (300, 280, 700, 340))):
        kit.flush()
        ds = [i for i in range(kit.n('2')) if W.getk(kit.el('2', i)[0], 'ReadVar') == '$887'
              and tuple(int(W.getk(kit.el('2', i)[0], k)) for k in ('X', 'Y')) == hop[:2]]
        if len(ds) != 1 or len(kit.el('2', ds[0])[1]) != 8:
            raise SystemExit('màn thợ: đèn $887 tại %r — thấy %r' % (hop, ds))
        i = ds[0]
        it = kit._item('2', i)
        it[1].append(W.setk(it[1][7], 'Value', 8))
        kit._dirty = True
        co, dam = K.VAI[vai]
        en, vi = cap[8]
        d_en = [d for p in en.split('\n') for d in K.ngat_dong(p, co, dam, hop[2] - hop[0], 'chay', False, None)]
        d_vi = [d for p in vi.split('\n') for d in K.ngat_dong(p, co, dam, hop[2] - hop[0], 'chay', False, None)]
        kit.text('2', i, en='\r\n'.join(d_en), vi='\r\n'.join(d_vi), state=8)
        n += 1
    return n


def goi_y(kit):
    import ui_zoom as Z
    kit.flush()
    n = 0
    for sid, pid in Z.DO_THI:
        ds = [i for i in range(kit.n(sid)) if W.getk(kit.el(sid, i)[0], 'VisibleVar') == '$816.0'
              and (W.getk(kit.el(sid, i)[0], 'Type'), W.getk(kit.el(sid, i)[0], 'SubType')) == ('10', '6')]
        if len(ds) != 1:
            raise SystemExit('màn %s: hộp gợi ý đồ thị — thấy %d' % (sid, len(ds)))
        kit.op('set_prop', sid=sid, index=ds[0], props={'VisibleVar': Z.CO_GOI_Y + '.0'})
        el = kit.el(sid, kit.idx(sid, pid))[0]
        x, y, w, h = [int(float(W.getk(el, k) or 0)) for k in ('X', 'Y', 'Width', 'Height')]
        cx, cy = x + w // 2, y + h // 2
        kit.them_chu(sid, (cx - 220, cy - 24, cx + 220, cy + 24), Z.GOI_Y_NGUOI[0], Z.GOI_Y_NGUOI[1], 'nhan', 'ink-2', 'c',
                     hien=(Z.CO_GOI_Y + '.1', 1), mat='card')
        n += 1
    return n


def lam(src, out):
    K.dung_font('Noto Sans')
    kit = K.Kit28(src=src, kiem_nguon=False)
    kit.flush()
    print('Lua va: %d byte' % va_lua(kit))
    print('tho trang thai 8: %d den' % tho_trang_thai_8(kit))
    print('goi y do thi $815: %d man' % goi_y(kit))
    import ui_sua_soat as SS
    print('Z66: %s' % SS.dung(kit))
    import ui_trang_rang_tu_dong as Z68     # 21/10 (LO111): trang 'Rang tự động, an toàn' $M54..$M61 + mặc định lần đầu
    print('Z68: %s' % Z68.dung(kit))
    import ui_doi_khoi as DK0
    print('Z40 gac: %d o' % DK0.kiem_sach(kit))
    import ui_da_ngon_ngu as DNN
    print('Z64: %s' % DNN.dung(kit))
    print('Z67: %s' % SS.mo_ta(kit))
    return kit.save(out)


if __name__ == '__main__':
    print(lam(sys.argv[1], sys.argv[2]))
