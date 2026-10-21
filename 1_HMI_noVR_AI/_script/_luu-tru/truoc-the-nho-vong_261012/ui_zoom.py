# -*- coding: utf-8 -*-
"""08/10/2026 tối — chủ máy: đồ thị tự giãn 5 -> 10 -> 15 -> 20 -> 30 -> 35 phút, "mượt, không méo kiểu đầu to đuôi nhỏ";
bộ ghi USB "nhuyễn lên 1 s/lần".
Delta 9.1 chỉ phóng theo bội số nguyên của khung gốc (T-B13) và xếp điểm CÁCH ĐỀU theo thứ tự — đổi chu kỳ giữa chừng thì méo.
Cách làm: bộ ghi 1 (đồ thị) lấy mẫu THEO BIT, Lua giữ số liệu gốc mỗi giây và tới 90 % khung thì xoá + ghi lại cả đường theo
chu kỳ mới (khung × 60 / 168) — xem thu-nghiem/AP4/lua_do_thi_gian.lua.
  Z1 [History] bộ ghi 1: ReadVar $820 -> $1700 (cùng bố cục 13 word), Trigger01=1, DataSamplingVar01=$1720.0,
     DataClearVar01 $945.0 -> $1721.0 (Lua giữ)
  Z2 bộ ghi 2 (USB): SampleCycle02 9000 -> 1000 ms
  Z3 bộ ghi 3 MỚI = bộ ghi 1 cũ (12,5 s, $820 × 13, khoá $942.0, xoá $945.0) cho bảng lịch sử 10:1 (ReadBuffer 1 -> 3):
     bảng không bị dòng ghi lại của đồ thị làm loạn giờ
  Z4 đồ thị 2:77 + 21:11: XZoomInVar/OutVar/ResetVar $944.x -> $1722.x (Lua chỉ bấm về gốc lúc đầu mẻ); đoạn macro đồng hồ
     tự phóng $944…$949 (đợt I4) còn chạy nhưng không còn nối vào đâu — bản phát hành xoá bằng công cụ macro
  Z5 Lua = Lua của nguồn + phần đồ thị + nhịp 1 giây của bản ghi EM theo giờ HMI (vòng Lua chậm lại khi đồ thị ghi lại)
  Z40 (10/10 tối) DỜI CẢ KHỐI $600..$699 -> $820..$919 (ui_doi_khoi.py): bước đầu dời nội dung có sẵn của R0, mọi địa chỉ
     trong file này và các bước sau viết THẲNG địa chỉ mới; cuối cùng gác kiem_sach() — còn trỏ $6dd là dừng dựng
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
BG2 = {'SampleCycle02': '1000', 'DataClearVar02': '$1723.0',     # 09/10: xoá bộ đệm USB mỗi lần Start (xem lua_do_thi_gian.lua)
       'MultiFileName02': 'OTL_'}                                    # 10/10: bỏ model 'OTL30A_' khỏi tên file USB (web đọc cả hai)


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
    if lines[vt['ReadVar01']] != 'ReadVar01=$820' or lines[vt['SampleCycle01']] != 'SampleCycle01=12500':
        raise SystemExit('bộ ghi 1 không còn là $820 / 12,5 s — xét lại')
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
    import ui_doi_khoi as DK0            # Z40: Lua của nguồn R0 còn đọc $600..$626 -> dời +220 (rd / wr) trước khi ghép
    s, _n = DK0.doi_lua(cu.decode('utf-8'))
    them = open(LUA_DO_THI, encoding='utf-8').read()
    nhip_cu = ('        nhip = nhip + 1\n'
               '        if nhip >= 4 then                    -- 4 x 250 ms = 1 giay\n'
               '            nhip = 0\n')
    nhip_moi = ('        nhip = nhip + 1\n'
                '        -- 08/10: 1 giay theo sys.GetTick (vong Lua cham lai khi do thi ghi lai; gio board $842 chi doi theo phut)\n'
                '        local giayMoi = false\n'
                '        if coTick then\n'
                '            if msTu(sCu) >= 1000 then\n'
                '                sCu = (msTu(sCu) > 5000) and sys.GetTick() or ((sCu + 1000) % 4294967296)\n'
                '                giayMoi = true\n'
                '            end\n'
                '        elseif nhip >= 4 then giayMoi = true end\n'
                '        if giayMoi then\n'
                '            nhip = 0\n')
    import ui_tai_khoan as TK                                   # Z16: Lua tài khoản PIN (khoá 5 phút, mã gọi OTL)
    them_tk = TK.lua(os.environ.get('OTL_MAY', 'BAN-THU-0910'))
    import ui_tho as TH                                         # Z19: Lua màn thợ (giai đoạn rang + mức 0..5)
    them_tk += '\n' + open(TH.LUA_THO, encoding='utf-8').read()
    import ui_pha as PA                  # Z38: thanh giai đoạn Sấy / Maillard / Phát triển (Lua tính, macro chép 5 word board)
    them_tk += '\n' + open(PA.LUA_PHA, encoding='utf-8').read()
    for cu_, moi_ in ((nhip_cu, nhip_moi), ('        phucVu()\n', '        phucVu()\n        doThi()\n        taiKhoan()\n        thoView()\n'
                                           '        phaView()\n'),
                      ('\nwhile true do\n', '\n' + them + '\n' + them_tk + '\nlocal sCu = coTick and sys.GetTick() or 0\nwhile true do\n')):
        if s.count(cu_) != 1:
            raise SystemExit('Lua nguồn không khớp đoạn: %r' % cu_[:60])
        s = s.replace(cu_, moi_)
    return s.encode('utf-8')


MAN_PHU_DAY = ('1', '5', '9', '10', '14', '15', '19', '21', '24', '25', '30')


def _co_man(kit, sid):
    from ui_kit_v28 import W
    a_, e_, bnd, i, j = W.screen_range(kit.ini, sid)
    blk = kit.ini[bnd[i][0]:bnd[i][1]]
    return W.getk(blk, 'IsSubScreen') == '1', int(W.getk(blk, 'Width') or 0), int(W.getk(blk, 'Height') or 0)


def _co_tam_nen(kit, sid, w, h):
    """Lớp dưới cùng của màn là hình 10.2 phủ kín (0, 0, w, h)?"""
    from ui_kit_v28 import W
    els = W.elements_of(kit.ini, sid)
    if not els:
        return False
    el = bytes(els[0][0])
    x, y, ww, hh = [int(W.getk(el, k) or 0) for k in ('X', 'Y', 'Width', 'Height')]
    return (W.getk(el, 'Type'), W.getk(el, 'SubType')) == ('10', '2') and x <= 0 and y <= 0 and x + ww >= w and y + hh >= h


def kiem_nen_man_phu(kit):
    """Z29: MỌI màn phụ phải có tấm nền phủ kín ở lớp dưới cùng — panel thật không tô BgColor của màn phụ (HMIApp có tô nên bài
    thử máy mô phỏng không bắt được)."""
    from ui_kit_v28 import W
    kit.flush()
    thieu = []
    for sid in map(str, W.screen_ids(kit.ini)):
        phu, w, h = _co_man(kit, sid)
        if phu and not _co_tam_nen(kit, sid, w, h):
            thieu.append('%s (%dx%d)' % (sid, w, h))
    if thieu:
        raise SystemExit('màn phụ thiếu tấm nền đáy: %s' % ', '.join(thieu))


def nen_day_man_phu(kit, moi_co=False):
    """Z9 (09/10 panel thật, Settings · Preheat 08:54 + Machine functions 14:35): màn phụ 1024 × 514 khai BgColor nhưng runtime KHÔNG
    tô nền -> khe giữa các thẻ lộ góc nút ± của màn vận hành bên dưới. Thêm tấm nền màu trang phủ kín, không viền, ở LỚP DƯỚI CÙNG.
    Z29 (10/10 panel thật LO31): màn đăng nhập 15 cỡ 1024 × 600 bị bỏ qua vì chỉ xét 1024 × 514 -> lộ dock + viên chế độ của màn
    dưới quanh thẻ PIN. moi_co=True: phủ đúng cỡ của MỌI màn phụ còn thiếu (gọi ở cuối bước dựng, chỉ số phần tử không còn ai dùng)."""
    from ui_kit_v28 import W
    n = 0
    kit.flush()
    for sid in (map(str, W.screen_ids(kit.ini)) if moi_co else MAN_PHU_DAY):
        kit.flush()
        phu, w, h = _co_man(kit, sid)
        if not phu or w <= 0 or h <= 0 or _co_tam_nen(kit, sid, w, h):
            continue
        if not moi_co and (w, h) != (1024, 514):
            continue
        mau10_2 = [W.getk(bytes(el), 'nPartsID') for el, _ in W.elements_of(kit.ini, sid)
                   if (W.getk(bytes(el), 'Type'), W.getk(bytes(el), 'SubType')) == ('10', '2')]
        if not mau10_2:
            raise SystemExit('màn %s: không có hình 10.2 làm mẫu nền' % sid)
        cu = K.MAU_THE.get('khoi')
        K.MAU_THE['khoi'] = (sid, mau10_2[0])                  # mẫu v26 2:20 không còn ở bản R0 -> chép hình 10.2 của chính màn này
        try:
            moi = kit.khoi(sid, (0, 0, w, h), 'page', None, 0, vai='nen-man-phu')
        finally:
            K.MAU_THE['khoi'] = cu
        kit.flush()
        items = [(bytes(el), [bytes(s) for s in sts]) for el, sts in W.elements_of(kit.ini, sid)]
        items = [items[moi]] + items[:moi] + items[moi + 1:]
        kit.ini = W._rebuild_screen(kit.ini, sid, items)
        n += 1
    return n


MACRO_MOI_HONG = '''#v28 Z10 (09/10): bao moi lua that bai tren man Preheat - $849 = 1 khi board bao ma 25, xoa khi bat lam nong lai
IF {Link2}1@W40041 == 25
	$849 = 1
ENDIF
IF {Link2}1@W40040 == 1
	$849 = 0
ENDIF
'''


def bao_moi_hong(kit):
    """Z10 (09/10 panel thật 09:29, chủ máy chọn): mồi lửa thất bại 3 lần (mã 25) màn Preheat chỉ còn 'Stopped' — thợ không biết
    vì sao. Chữ đỏ mặt trắng phủ vùng 'Note' của thẻ trái (14: 22..322 × 360..490), chỉ hiện khi $849.0 = 1."""
    import ui_g3 as G3
    G3.noi_cuoi_macro(kit, 'ClockMacro', MACRO_MOI_HONG)
    kit.them_chu('14', (18, 350, 326, 500),                 # Z35 soi: (22, 360) hở mép chữ 'Note' (20, 352) -> sót nét
                 'Ignition failed (code 25).\r\nCheck gas supply and\r\nflame sensor, then\r\nstart preheat again.',
                 'Mồi lửa thất bại (mã 25).\r\nKiểm tra nguồn gas và\r\ncảm biến lửa, rồi\r\nbật làm nóng lại.',
                 'nhan-dam', 'state-fault', 'l', mat='card', hien=('$849.0', 1))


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


MACRO_KHOA_B2 = '''#v28 Z14 (09/10): $922 = guong B2 (khoa chon ho so / xoa / che do khi dang rang) tinh tu START W40001
IF {Link2}1@W40001 == 1
	$922 = 1
ELSE
	$922 = 0
ENDIF
'''


def khoa_b2_noi_bo(kit):
    """Z14 (09/10 panel thật, kịch bản chủ xưởng 18:50 — chủ máy: 'sao tôi bấm vào mấy chỗ này ko dc'): 54 phần tử khoá theo
    coil {Link2}1@B2 (30 nút chọn hồ sơ, xoá, Switch to AUTO…). Board ghi B2 = 1 lúc Start và 0 lúc xả / huỷ bằng MỘT lệnh
    writeSingleCoil không gửi lại -> hụt một lần là máy rảnh vẫn khoá: cả ngày không chọn được ô hồ sơ nào ('Profile 0',
    mẻ Manual lưu vào ô 0). Khoá theo bit nội bộ $922.0 (quy ước L46 $920+n) do macro đồng hồ tính từ START W40001 (word
    board ghi lại mỗi vòng). Trả số khoá đã đổi."""
    from ui_kit_v28 import W
    import ui_g3 as G3
    kit.flush()
    n = 0
    for sid in [str(s) for s in W.screen_ids(kit.ini)]:
        items, doi = [], False
        for el, sts in W.elements_of(kit.ini, sid):
            el = bytes(el)
            for key in ('InterLockVar', 'ReadVar', 'VisibleVar'):      # đèn biển cấm đọc cùng cờ (panel thật đọc coil Link2 sai)
                if W.getk(el, key) == '{Link2}1@B2':
                    el = W.setk(el, key, '$922.0')
                    n += 1
                    doi = True
            items.append((el, [bytes(s) for s in sts]))
        if doi:
            kit.ini = W._rebuild_screen(kit.ini, sid, items)
    G3.noi_cuoi_macro(kit, 'ClockMacro', MACRO_KHOA_B2)
    return n


CO_CN = '$926.0'                     # 1 = công nhân đang đăng nhập (dải cờ L46 $920..$939)
CHE = ('Recipe data hidden' + K.CRLF + '(master only)', 'Thông số đã ẩn' + K.CRLF + '(chỉ chủ xưởng)')
CHE_1 = ('Hidden (master only)', 'Đã ẩn (chỉ chủ xưởng)')
CHE_MAN2 = ((128, 8, 718, 86), (8, 88, 718, 510), (733, 56, 1016, 142), (733, 150, 1016, 396), (733, 480, 1016, 510))
CHE_HO_SO = ((733, 146, 1016, 408),)
# Z20: khoá cũ -> cờ gộp (khoá cũ HOẶC thợ). $920 + n là quy ước ảnh coil Bn (L46): B0 không dùng, B1 đã chép sang $942 (L48)
KHOA_GOP = {'$922.0': '$920.0',          # PC control: đang có mẻ (Z14) hoặc thợ
            '$933.0': '$921.0'}          # nhóm Gas ($M36 ô + hai nút ±): gas tự động hoặc thợ
MACRO_GOP = '''#v28 Z20 co khoa gop: khoa cu HOAC tho ($926)
$920 = $926
IF $922 == 1
	$920 = 1
ENDIF
$921 = $926
IF $933 == 1
	$921 = 1
ENDIF
'''
HOP_TIEU_DE_1 = (106, 8, 430, 50)
HOP_USER_1 = (108, 52, 430, 74)
HOP_DANG_XUAT = (442, 8, 512, 78)



def tai_khoan(kit):
    """Z15 (09/10, chủ máy: 'fix phần tài khoản cho xong'; kịch bản chủ xưởng / công nhân; chốt 'Admin cấp 6 và 7, thấp hơn là
    công nhân'). Đăng nhập = hộp Login của Delta (chạm phần tử có Level > cấp hiện tại — đo panel thật 19:42); cấp đọc bằng biến
    macro CurrentUserLevel (T-USER3 04/10, bản ghi khớp từng byte HMI_AThanh). Trả bảng đếm việc đã làm."""
    from ui_kit_v28 import W
    import ui_g3 as G3
    import ui_r0 as R0
    dem = {}
    # 2. phần tử: khoá theo công nhân / nâng cấp bảo mật
    kit.flush()
    n_khoa, n_cap = 0, 0
    for sid in ('1', '2', '6', '12', '13'):
        for i in range(kit.n(sid)):
            el = kit.el(sid, i)[0]
            ty = (W.getk(el, 'Type'), W.getk(el, 'SubType'))
            wv, go, il = W.getk(el, 'WriteVar') or '', W.getk(el, 'GoToScreenID') or '', W.getk(el, 'InterLockVar') or ''
            x, y = int(float(W.getk(el, 'X') or 0)), int(float(W.getk(el, 'Y') or 0))
            if sid == '2' and wv == '{Link2}1@W40023':                       # nút Manual / AUTO
                kit.op('set_prop', sid=sid, index=i, props={'InterLockVar': '$927.0'})
                n_khoa += 1
                continue
            muc = (
                (sid == '2' and wv in ('$M20', '$M21', '$M34', '$M35', '$M36', '$M48'))  # ngưỡng DE / FCs, trống, gió, GAS
                or (sid in ('6', '12', '13') and ty == ('6', '2'))                      # tên hồ sơ
                or (sid in ('6', '12', '13') and ty == ('6', '1') and y == 246)        # ngưỡng DE / FCs của hồ sơ
                # Z20: PC control là W40014 (firmware PC_CONTROL_BTN_W 14). Bản Z15 ghi W40010 = DESTONER_BTN_W -> khoá NHẦM nút
                # tách đá của thợ, còn PC control thì thợ bật được khi máy rảnh (chỉ khoá lúc có mẻ, $922)
                or (sid == '1' and wv in ('{Link2}1@W40014', '$M22'))                   # PC control, thời gian làm nguội
            )
            if muc:
                # Z20: phần tử ĐÃ có khoá khác -> cờ gộp 'khoá cũ HOẶC thợ' (Z15 bỏ qua âm thầm: nhóm Gas khoá theo gas tự động $933
                # nằm ngay dưới thanh mức của thợ, đèn / chữ phủ lên không chặn chạm -> thợ đổi được lửa mà không thấy số)
                if il in ('', 'None'):
                    # Z20: ô TÊN hồ sơ khoá không vẽ biển cấm — biển 38 px đè giữa ô che mất tên, mà thợ phải đọc tên để chọn hồ
                    # sơ chạy AUTO (soi ảnh HMIApp: 10 biển đỏ một màn); các phần tử khác giữ biển cấm làm dấu 'không được bấm'
                    kit.khoa(sid, i, CO_CN, 0, 0 if ty == ('6', '2') else 1)
                elif il in KHOA_GOP:
                    kit.khoa(sid, i, KHOA_GOP[il], 0, 1)
                elif il not in (CO_CN,) + tuple(KHOA_GOP.values()):
                    raise K.LoiKit('màn %s phần tử %d (%s): khoá sẵn %s chưa có cờ gộp với thợ — thêm vào KHOA_GOP' % (sid, i, wv, il))
                n_khoa += 1
            if (sid in ('6', '12', '13') and go in ('8', '11', '19')) or (sid == '1' and (go == '5' or W.getk(el, 'nPartsID') == '399')):
                # xoá hồ sơ / xoá hết / so sánh hồ sơ (xem đường cong — Z20: trước khoá + biển cấm, biển đè lên chữ 'Compare')
                # / Parameters + chữ 'Parameters' (1:399)
                kit.chen_khoa(sid, i, 'VisibleLink', 1)           # PIN (Z16): ẩn với công nhân (Level Delta không đọc được)
                kit.chen_khoa(sid, i, 'VisibleVar', CO_CN)
                kit.chen_khoa(sid, i, 'VisibleCondition', 1)      # hiện khi $926.0 = 0
                n_cap += 1
    # Z20: nút Xoá hồ sơ / Xoá hết đã ẩn với thợ nhưng NHÃN của chúng là phần tử riêng (chữ 'Delete' / 'profile' / 'all', đèn ổ
    # khoá đọc $924 / $922, dòng 'Delete needs level 2 access') -> còn trơ trên màn thợ. Ẩn theo vị trí + chữ (nPartsID khác nhau
    # giữa các màn hồ sơ). Dòng chú thích: 'level 2' là biệt ngữ của bảo mật Delta -> nói thẳng việc sẽ xảy ra.
    for sid in ('6', '12', '13'):
        for i in range(kit.n(sid)):
            el, sts = kit.el(sid, i)
            ty = (W.getk(el, 'Type'), W.getk(el, 'SubType'))
            x, y = int(float(W.getk(el, 'X') or 0)), int(float(W.getk(el, 'Y') or 0))
            chu = (W.getstr(sts[0], 'wTextLen0') or '') if sts else ''
            nhan_xoa = (ty == ('10', '6') and x >= 820 and 400 <= y <= 486 and chu in ('Delete', 'profile', 'all')) or \
                (ty == ('10', '6') and x >= 720 and 400 <= y <= 486 and chu == 'Compare')
            den_xoa = ty == ('2', '1') and x >= 820 and 420 <= y <= 460 and W.getk(el, 'ReadVar') in ('$924.0', '$922.0')
            chu_thich = ty == ('10', '6') and chu.startswith('Delete needs level 2')
            if chu_thich:
                en, vi = 'Delete asks for admin password', 'Xoá sẽ hỏi mật khẩu admin'
                if max(K.rong_chu(en, 16, 0, 0, 'chay', True), K.rong_chu(vi, 16, 0, 0, 'chay', True)) > int(W.getk(el, 'Width')) - 4:
                    raise K.LoiKit('màn %s: chú thích nút xoá không vừa %s px' % (sid, W.getk(el, 'Width')))
                kit.text(sid, i, en=en, vi=vi)
            if nhan_xoa or den_xoa or chu_thich:
                kit.chen_khoa(sid, i, 'VisibleLink', 1)
                kit.chen_khoa(sid, i, 'VisibleVar', CO_CN)
                kit.chen_khoa(sid, i, 'VisibleCondition', 1)
                n_cap += 1
    dem['khoa_cong_nhan'], dem['an_voi_cong_nhan'] = n_khoa, n_cap
    # 3. tấm che thông số (chỉ hiện khi công nhân) — chữ mặt đặc nằm trên cùng
    # Z19 (chủ máy: 'không phải che hết 100 %'): màn 2 không còn tấm trắng — ui_tho.py dựng MÀN THỢ (giai đoạn + mức 0..5)
    import ui_tho as TH
    dem.update(TH.dung(kit))
    G3.noi_cuoi_macro(kit, 'ClockMacro', TH.MACRO + MACRO_GOP)
    n_che = 0
    for sid in ('6', '12', '13'):
        for hop in CHE_HO_SO:
            # Z20: cùng câu + ổ khoá như màn thợ (consistency); chữ ink-2 thay muted (tương phản 7,5 : 1)
            kit.them_chu(sid, hop, 'Recipe values are hidden for operators.', 'Thông số công thức được ẩn với thợ vận hành.',
                         'nhan', 'ink-2', 'c', hien=(CO_CN, 1), mat='card')
            cx, cy = (hop[0] + hop[2]) // 2, (hop[1] + hop[3]) // 2
            j = kit.them_den(sid, CO_CN)                  # ổ khoá: đèn đọc cờ thợ, trạng thái 1 mang icon (mẫu ảnh 2:52 không còn ở R0)
            kit.hop(sid, j, (cx - 12, cy - 56, cx + 12, cy - 32))
            kit.dat_anh(sid, j, kit.icon('khoa', 24, 'muc', 'card'), states=[1])
            n_che += 1
    dem['tam_che'] = n_che
    # 4. Z16 tài khoản PIN: macro, màn Login PIN, màn Accounts 31, nút Account trên Settings
    import ui_tai_khoan as TK
    dem.update(TK.dung(kit))
    return dem


def lam(src, out):
    K.dung_font('Noto Sans')          # Z18: chữ thêm ở bước ZOOM từng ra Arial (mặc định của kit) trong khi cả máy là Noto Sans
    kit = K.Kit28(src=src, kiem_nguon=False)
    kit.flush()
    import ui_doi_khoi as DK0            # Z40: dời CẢ KHỐI $600..$699 -> $820..$919 (board ghi đè $600..$809) — TRƯỚC mọi bước
    print('Z40 doi khoi $600 -> $820: %s' % DK0.doi(kit))
    import theme_otl as TH                # Z25: đổi màu CẢ APP (khoá màu + kho ảnh) theo bảng đỏ · đen nhám · xám · nâu · xanh dương
    print('Z25 doi mau toan app: %s' % TH.doi_mau_toan_bo(kit))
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
    print('Z14 khoá B2 -> $922.0: %d phần tử' % khoa_b2_noi_bo(kit))
    print('Z15 tài khoản: %s' % tai_khoan(kit))
    import ui_dock as DK                 # Z21: thanh dưới bộ áo OTL xanh đen + xám + đỏ (6 màn có dock)
    import ui_g3 as G3
    print('Z21 dock: %s' % DK.dung(kit))
    G3.noi_cuoi_macro(kit, 'ClockMacro', DK.MACRO)
    import ui_ngon_ngu as NN             # Z26: công tắc Tiếng Việt / English (màn 15 + màn 1), nhớ qua mất điện ($M1535 -> W40057)
    print('Z26 %s' % NN.dung(kit))
    import ui_otl_style as OS           # Z28: phong cách OTL cho Cài đặt / Tài khoản / Preheat / Vận hành
    print('Z28 phong cach OTL: %s' % OS.dung(kit))
    import ui_preheat as PR              # Z35: màn làm nóng sinh động (thanh nhiệt 10 ô + thẻ tiến trình 3 bước)
    print('Z35 lam nong: %s' % PR.dung(kit))
    import ui_pha as PA                  # Z38: thanh giai đoạn Sấy / Maillard / Phát triển (màn 2, chủ xưởng)
    print('Z38 thanh giai doan: %s' % PA.dung(kit))
    import ui_khoa as KH                 # Z39: dấu KHOÁ nút ± gas khi nguồn gas AUTO (rang thật 10/10)
    print('Z39 khoa gas: %s' % KH.dung(kit))
    G3.noi_cuoi_macro(kit, 'ClockMacro', NN.MACRO)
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
    G3.noi_cuoi_macro(kit, 'ClockMacro', '#v28 Z6 (09/10): chep START cho Lua xoa do thi khi bam Start batch\n$848 = {Link2}1@W40001\n'
                      # Z7 (09/10 panel thật 13:19:55): Lua vẽ lại đồ thị ($702 = 1) làm panel chậm nhận giây rang W40069 > 2 s
                      # -> lớp "BOARD CONNECTION LOST" hiện giả. Trong lúc vẽ lại không tính mất nhịp, đặt lại bộ đếm (nối SAU khối AP3).
                      '#v28 Z7 (09/10): Lua dang ve lai do thi -> khong tinh mat nhip (bao gia BOARD CONNECTION LOST)\n'
                      'IF $702 == 1\n\t$970 = 0\n\t$973 = 0\n\t$977 = 0\n\t$975 = $986\n\t$971 = {Link2}1@W40069\nENDIF\n')
    import ui_phong as PH                # Z33: Cài đặt mở trên màn nền 'phông' 26 (panel thật vẽ màn thợ đè lên Cài đặt)
    print('Z33 phông Cài đặt: %s' % PH.dung(kit))
    import ui_giai_thich as GT           # Z42: 4 màn GIẢI THÍCH thông số cài đặt (32..35) + nút 'Giải thích' trên 4 trang thông số
    print('Z42 giai thich thong so: %s' % GT.dung(kit))
    import ui_phu_tro as PT              # Z41: ô cuối thanh dưới -> ô nhóm 'Phụ trợ' + bảng 3 công tắc (SAU Z33 và Z42: màn phông
    print('Z41 o nhom Phu tro: %s' % PT.dung(kit))   # 26 đã có; ô nhóm màn phông chép Before Execute đã thêm màn giải thích)
    print('Z29 nền đáy màn phụ mọi cỡ: %d màn' % nen_day_man_phu(kit, moi_co=True))
    import ui_ao_v7 as AO                # Z43 (11/10): bộ áo V7 — KHÔNG đen, xám đá + đỏ nhấn; gỡ vạch đỏ trang trí (chủ máy cấm)
    print('Z43 bo ao V7: %s' % AO.dung(kit))
    kiem_nen_man_phu(kit)
    print('Z40 gac: khong con tro $600..$699; %d o dang dung trong $820..$919' % DK0.kiem_sach(kit))
    return kit.save(out)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(lam(sys.argv[1], sys.argv[2]))
