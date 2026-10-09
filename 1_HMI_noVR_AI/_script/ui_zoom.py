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
BG2 = {'SampleCycle02': '1000', 'DataClearVar02': '$1723.0'}      # 09/10: xoá bộ đệm USB mỗi lần Start (xem lua_do_thi_gian.lua)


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


MAN_PHU_DAY = ('1', '5', '9', '10', '14', '15', '19', '21', '24', '25', '30')


def nen_day_man_phu(kit):
    """Z9 (09/10 panel thật, Settings · Preheat 08:54 + Machine functions 14:35): màn phụ 1024 × 514 khai BgColor nhưng runtime KHÔNG
    tô nền -> khe giữa các thẻ lộ góc nút ± của màn vận hành bên dưới. Thêm tấm nền màu trang phủ kín, không viền, ở LỚP DƯỚI CÙNG."""
    from ui_kit_v28 import W
    n = 0
    for sid in MAN_PHU_DAY:
        kit.flush()
        a_, e_, bnd, i, j = W.screen_range(kit.ini, sid)
        w = int(W.getk(kit.ini[bnd[i][0]:bnd[i][1]], 'Width') or 0)
        h = int(W.getk(kit.ini[bnd[i][0]:bnd[i][1]], 'Height') or 0)
        if (w, h) != (1024, 514):
            continue
        mau10_2 = [W.getk(bytes(el), 'nPartsID') for el, _ in W.elements_of(kit.ini, sid)
                   if (W.getk(bytes(el), 'Type'), W.getk(bytes(el), 'SubType')) == ('10', '2')]
        if not mau10_2:
            raise SystemExit('màn %s: không có hình 10.2 làm mẫu nền' % sid)
        cu = K.MAU_THE.get('khoi')
        K.MAU_THE['khoi'] = (sid, mau10_2[0])                  # mẫu v26 2:20 không còn ở bản R0 -> chép hình 10.2 của chính màn này
        try:
            moi = kit.khoi(sid, (0, 0, 1024, 514), 'page', None, 0, vai='nen-man-phu')
        finally:
            K.MAU_THE['khoi'] = cu
        kit.flush()
        items = [(bytes(el), [bytes(s) for s in sts]) for el, sts in W.elements_of(kit.ini, sid)]
        items = [items[moi]] + items[:moi] + items[moi + 1:]
        kit.ini = W._rebuild_screen(kit.ini, sid, items)
        n += 1
    return n


MACRO_MOI_HONG = '''#v28 Z10 (09/10): bao moi lua that bai tren man Preheat - $629 = 1 khi board bao ma 25, xoa khi bat lam nong lai
IF {Link2}1@W40041 == 25
	$629 = 1
ENDIF
IF {Link2}1@W40040 == 1
	$629 = 0
ENDIF
'''


def bao_moi_hong(kit):
    """Z10 (09/10 panel thật 09:29, chủ máy chọn): mồi lửa thất bại 3 lần (mã 25) màn Preheat chỉ còn 'Stopped' — thợ không biết
    vì sao. Chữ đỏ mặt trắng phủ vùng 'Note' của thẻ trái (14: 22..322 × 360..490), chỉ hiện khi $629.0 = 1."""
    import ui_g3 as G3
    G3.noi_cuoi_macro(kit, 'ClockMacro', MACRO_MOI_HONG)
    kit.them_chu('14', (22, 360, 322, 490),
                 'Ignition failed (code 25).\r\nCheck gas supply and\r\nflame sensor, then\r\nstart preheat again.',
                 'Mồi lửa thất bại (mã 25).\r\nKiểm tra nguồn gas và\r\ncảm biến lửa, rồi\r\nbật làm nóng lại.',
                 'nhan-dam', 'state-fault', 'l', mat='card', hien=('$629.0', 1))


def the_con_tro_3_cap(kit):
    """Z11 (09/10 chủ máy chọn 'Bỏ cặp Gas'): thẻ con trỏ 2 (L['con-tro']) có 4 cặp nhãn + ô số BT · ET · RoR · Gas, hết chỗ
    ('Gas0' dính). Giữ nguyên phần tử (không lệch nPartsID), dàn lại 3 cặp đầu với khe nhãn–số 7 px, cặp Gas thu về 1 px
    ở góc thẻ + chữ nhãn rỗng (không còn hiển thị)."""
    import math
    from ui_kit_v28 import W
    sid, (x0, y0, x1, y1) = '2', K.L['con-tro']
    kit.flush()
    nhan, so = {}, {}
    for i, (el, sts) in enumerate(W.elements_of(kit.ini, sid)):
        el = bytes(el)
        try:
            x, y = int(float(W.getk(el, 'X'))), int(float(W.getk(el, 'Y')))
        except ValueError:
            continue
        if not (x0 <= x < x1 and y0 <= y < y1):
            continue
        rv = W.getk(el, 'ReadVar')
        if rv in ('$966', '$965', '$964', '$961'):
            so[rv] = i
        elif (W.getk(el, 'Type'), W.getk(el, 'SubType')) == ('10', '6'):
            t = (W.getstr(bytes(sts[0]), 'wTextLen0') or '').strip()
            if t in ('BT', 'ET', 'RoR', 'Gas'):
                nhan[t] = i
    if len(so) != 4 or len(nhan) != 4:
        raise SystemExit('Z11: thẻ con trỏ không đủ 4 cặp (nhãn %s, số %s)' % (sorted(nhan), sorted(so)))
    cap = [('BT', '$966', '399.9'), ('ET', '$965', '399.9'), ('RoR', '$964', '-50.0')]
    le, g1 = 6, 7
    wl = [int(math.ceil(K.rong_chu(n, 16, 0, 0, 'chay', True))) for n, _, _ in cap]
    wn = [int(math.ceil(K.rong_chu(m, 16, 1, 1, 'chay', True))) for _, _, m in cap]
    khe = (x1 - x0 - 2 * le - sum(wl) - sum(wn) - g1 * 3) / 2.0
    if khe < 8:
        raise SystemExit('Z11: 3 cặp vẫn chật (khe %.1f)' % khe)
    x = float(x0 + le)
    for (n, a, _), l_, s_ in zip(cap, wl, wn):
        xi = int(round(x))
        kit.hop(sid, nhan[n], (xi, y0 + 2, xi + l_ + 1, y1 - 2))
        kit.hop(sid, so[a], (xi + l_ + g1, y0 + 2, xi + l_ + g1 + s_ + 2, y1 - 2))
        x += l_ + g1 + s_ + khe
    kit.hop(sid, nhan['Gas'], (x0 + 1, y0 + 1, x0 + 2, y0 + 2))
    kit.text(sid, nhan['Gas'], en='', vi='')
    kit.hop(sid, so['$961'], (x0 + 1, y0 + 1, x0 + 2, y0 + 2))
    return khe


def lam(src, out):
    kit = K.Kit28(src=src, kiem_nguon=False)
    kit.flush()
    a, b = G4H._khoi(kit.ini, 'History')
    kit.ini = kit.ini[:a] + bo_ghi(bytes(kit.ini[a:b])) + kit.ini[b:]
    a, b = G4H._khoi(kit.ini, 'LuaData')
    cu = G4H.kiem_lua_khoi(bytes(kit.ini[a:b]))
    kit.ini = kit.ini[:a] + G4H.lua_khoi(bytes(kit.ini[a:b]), lua_moi(cu)) + kit.ini[b:]
    for sid, pid in DO_THI:
        # Z12 (09/10 chủ máy "đồ thị xấu"): kênh 7 = BT tại mốc (0 ngoài mốc) vẽ thành cột cam dựng đứng 0 -> BT. Mốc đã có ở hàng
        # mốc phía trên (giờ + nhiệt) -> tắt kênh trên đồ thị.
        # Z13 (09/10 chủ máy: "max nên là 350 thôi"): trục 0–400 -> 0–350 (cả thang từng kênh)
        # (09/10 panel thật: 8 vạch chia 0–350 ra nhãn 306.2 / 262.5 / 218.8 -> 7 vạch = bước 50, nhãn số nguyên)
        # ⛔ KHÔNG đổi DotNum: đồ thị dùng nó để CHIA giá trị (BT 1557 = 155,7 °C). 09/10 thử DotNum=0 -> BT/ET vượt trục, mất hết.
        truc = {'CurveMax': 350, 'GridNumber': 7, 'MainScale': 8}
        truc.update({'LineCurveMax%d' % n: 350 for n in range(1, 21)})
        kit.op('set_prop', sid=sid, index=kit.idx(sid, pid), props=dict(ZOOM, CurveEnable7=0, **truc))
    kit.op('set_prop', sid=BANG[0], index=kit.idx(*BANG), props={'ReadBuffer': 3})
    print('Z9 nền đáy màn phụ: %d màn' % nen_day_man_phu(kit))
    bao_moi_hong(kit)
    print('Z10 báo mồi lửa thất bại màn 14')
    print('Z11 thẻ con trỏ 3 cặp, khe giữa cặp %.1f px' % the_con_tro_3_cap(kit))
    # Z8 (09/10 panel thật 14:17, chủ máy: "fix ko cho nó lặp lại"): Nhật ký thao tác lưu trong HMI, tối đa 10 000 dòng, ĐẦY THÌ DỪNG
    # -> mỗi lần chạm sau đó bật hộp "Reach the maximum numbers of records. Operation stopped" che màn rang. Thợ chỉnh gas/gió/trống
    # vài trăm lần/ngày -> vài tuần là đầy. Chuyển sang USB (2, như bộ ghi 2 HoldPlace02=2) + đầy thì GHI ĐÈ (1; 0 = dừng như đo).
    a, b = G4H._khoi(kit.ini, 'LOG')
    log = bytes(kit.ini[a:b])
    for k_, v_ in ((b'LogHoldPlace', b'2'), (b'LogOutOfSpace', b'1')):
        if log.count(b'\r\n' + k_ + b'=') != 1:
            raise SystemExit('[LOG] không có đúng 1 khoá %s' % k_.decode())
        log = re.sub(rb'(\r\n' + k_ + rb'=)[^\r]*', lambda m: m.group(1) + v_, log)
    kit.ini = kit.ini[:a] + log + kit.ini[b:]
    # 09/10: Lua xoá đồ thị khi bấm Start batch — cần cờ START ở vùng $ (Lua chỉ đọc $)
    import ui_g3 as G3
    G3.noi_cuoi_macro(kit, 'ClockMacro', '#v28 Z6 (09/10): chep START cho Lua xoa do thi khi bam Start batch\n$628 = {Link2}1@W40001\n'
                      # Z7 (09/10 panel thật 13:19:55): Lua vẽ lại đồ thị ($702 = 1) làm panel chậm nhận giây rang W40069 > 2 s
                      # -> lớp "BOARD CONNECTION LOST" hiện giả. Trong lúc vẽ lại không tính mất nhịp, đặt lại bộ đếm (nối SAU khối AP3).
                      '#v28 Z7 (09/10): Lua dang ve lai do thi -> khong tinh mat nhip (bao gia BOARD CONNECTION LOST)\n'
                      'IF $702 == 1\n\t$970 = 0\n\t$973 = 0\n\t$977 = 0\n\t$975 = $986\n\t$971 = {Link2}1@W40069\nENDIF\n')
    return kit.save(out)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(lam(sys.argv[1], sys.argv[2]))
