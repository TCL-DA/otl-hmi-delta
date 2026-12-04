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


# Z44 (12/10/2026): bảng tóm tắt mẻ trên thẻ nhớ 1000 + b*32 chạm vùng sự kiện (EM 100000) sau 3 092 mẻ và moMe() không chặn
# -> đè sự kiện (30 mẻ / ngày = ~3,4 tháng). Ghi VÒNG: mẻ b dùng ô (b-1) % 3092 + 1; dùng lại ô thì xoá ô 9..22 của mẻ cũ (mốc
# thiếu ở mẻ mới không mang số mẻ cũ, 'xong' về 0 cho noiTiep). Web đọc cùng công thức: panel_web.o_tom_tat.
VONG_TOM_TAT = (
    ('local SUM0, SUMW = 1000, 32\n',
     'local SUM0, SUMW = 1000, 32\n'
     'local SUC_CHUA = 3092                  -- 12/10: o tom tat 1..3092 (o 3093 cham vung su kien EM 100000) -> ghi VONG\n'
     'local function oTomTat(b) return (b - 1) % SUC_CHUA + 1 end\n'),
    ('    base = SUM0 + nb * SUMW\n    local y, mo, d, h, mi, se = gio()\n',
     '    base = SUM0 + oTomTat(nb) * SUMW\n'
     '    if nb > SUC_CHUA then                  -- dung lai o cua me nb - 3092: xoa so cu (moc, so ban ghi, co xong)\n'
     '        for i = 9, 22 do emW(base + i, 0) end\n'
     '    end\n'
     '    local y, mo, d, h, mi, se = gio()\n'),
    ('        base = SUM0 + nb * SUMW\n        if emR(base + 21) == 0 then\n',
     '        base = SUM0 + oTomTat(nb) * SUMW\n        if emR(base + 21) == 0 then\n'),
)


# Z44 (12/10): đồ thị trống lúc làm nóng (Start -> gần Charge, có khi 20–30 phút) không nói gì với thợ (ui-ux-pro-max
# empty-states / seven-questions: "chuyện gì đang xảy ra?"). Lua lua_do_thi_gian.lua ghi $816 = 1 khi xoá đồ thị lúc Start,
# = 0 khi có điểm đầu tiên. $816 nằm trong $811..$819 board không ghi.
CO_DO_THI_TRONG = '$816.0'
GOI_Y_DO_THI = ('The curve starts by itself shortly before charge.', 'Đường cong tự vẽ ngay trước khi nạp hạt.')
# Z66 (21/10, soát panel thật): hộp gợi ý đọc $815 do Lua tính — bit 0 = gợi ý đồ thị ($816 VÀ đang có mẻ VÀ không phải công
# nhân), bit 1 = mã 53 (lồng nóng hơn nhiệt nạp, board tắt gas chờ BT nguội; trước đây HMI chỉ hiện "52 Đang reset dữ liệu").
# Trước Z66 hộp đọc thẳng $816: còn sau khi Dừng mẻ và đè lên mặt đồng hồ của màn công nhân.
CO_GOI_Y = '$815'
GOI_Y_NGUOI = ('Drum hotter than charge temperature.\r\nGas stays off until BT cools, then re-lights.',
               'Lồng nóng hơn nhiệt nạp.\r\nMáy tắt gas chờ BT nguội rồi tự mồi lửa lại.')


def goi_y_do_thi(kit):
    """Dòng gợi ý giữa vùng đồ thị (màn 2 + màn 21), mặt đặc màu thẻ để không lẫn vào lưới: $815.0 gợi ý đồ thị, $815.1 chờ nguội."""
    from ui_kit_v28 import W
    kit.flush()
    n = 0
    for sid, pid in DO_THI:
        el = kit.el(sid, kit.idx(sid, pid))[0]
        x, y, w, h = [int(float(W.getk(el, k) or 0)) for k in ('X', 'Y', 'Width', 'Height')]
        cx, cy = x + w // 2, y + h // 2
        kit.them_chu(sid, (cx - 220, cy - 24, cx + 220, cy + 24), GOI_Y_DO_THI[0], GOI_Y_DO_THI[1], 'nhan', 'ink-2', 'c',
                     hien=(CO_GOI_Y + '.0', 1), mat='card')
        kit.them_chu(sid, (cx - 220, cy - 24, cx + 220, cy + 24), GOI_Y_NGUOI[0], GOI_Y_NGUOI[1], 'nhan', 'ink-2', 'c',
                     hien=(CO_GOI_Y + '.1', 1), mat='card')
        n += 1
    return n


# Z45 (12/10): ô ⚠ trên dải trạng thái đã đỏ + mã khi có cảnh báo nghiêm trọng chờ xác nhận ($991.0, ui_g4e.o_canh_bao) nhưng
# đứng yên. Luật P1 (ui-ux-pro-max book alarm-priority-symbols, Hollifield): nhấp nháy tới khi xác nhận. KHÔNG dùng Twinkles
# (Delta đảo màu XOR — R-COL-07). Lua đảo $817 mỗi 0,5 s; một ô đặc màu đỏ 24 × 24 đè ĐÚNG chỗ icon ⚠ hiện khi $817 = 1
# -> icon chớp tắt trên nền đỏ. Lua chết thì nền đỏ + mã VẪN còn (chỉ icon đứng yên / mất) — không bao giờ giấu cảnh báo.
CO_NHAY_CB = '$817'
LUA_NHAY_CB = '''-- 12/10 (Z45): canh bao nghiem trong cho xac nhan ($991 bit 0) -> $817 dao 0/1 moi 0,5 s (icon o canh bao nhap nhay)
local nhayDem = 0
local function nhayCanhBao()
    if rd(991) % 2 == 1 then
        nhayDem = (nhayDem + 1) % 4
        wr(817, (nhayDem >= 2) and 1 or 0)
    else
        nhayDem = 0
        wr(817, 0)
    end
end
'''


def nhay_canh_bao(kit):
    """Ô đặc đỏ đè icon ⚠ của ô cảnh báo trên mọi màn có ô đó; hiện khi $817.0 = 1 VÀ chỉ khi $991.0 = 1."""
    from ui_kit_v28 import W
    import theme_otl as TO
    kit.flush()
    n = 0
    for sid in ('2', '6', '12', '13', '22', '23'):
        o = [i for i in range(kit.n(sid)) if W.getk(kit.el(sid, i)[0], 'ReadVar') == '$991.0'
             and (W.getk(kit.el(sid, i)[0], 'Type'), W.getk(kit.el(sid, i)[0], 'SubType')) == ('2', '1')]
        if len(o) != 1:
            raise K.LoiKit('màn %s: cần đúng 1 ô ⚠ đọc $991.0, thấy %d' % (sid, len(o)))
        el = kit.el(sid, o[0])[0]
        x, y = int(float(W.getk(el, 'X'))), int(float(W.getk(el, 'Y')))
        j = kit.them_den(sid, CO_NHAY_CB + '.0')
        kit.hop(sid, j, (x + 12, y + 3, x + 36, y + 27))              # chỗ icon: ui_g4e.o_canh_bao _dan_icon(…, 24, …, 12, 3)
        # màu ĐỎ V7 thẳng (theme_otl.DO #B91C1C = nền ô ⚠ sau Z43); 'state-fault' #C62828 lộ thành mảng vuông nhạt (soi LO66)
        kit.dat_anh(sid, j, kit.mat_anh('nhay-cb-v7_24', 24, 24, lambda d, S: d.rectangle([0, 0, 24 * S, 24 * S], fill=TO.DO),
                                        nen='state-fault'), states=[1])
        kit.chen_khoa(sid, j, 'VisibleLink', 1)
        kit.chen_khoa(sid, j, 'VisibleVar', '$991.0')
        kit.chen_khoa(sid, j, 'VisibleCondition', 0)                   # hiện khi $991.0 = 1
        n += 1
    return n


def chu_tren_nut_start(kit):
    """Z46 (12/10 soi LO65 lúc đang có mẻ): bộ áo V7 đổi mặt nút Start / Stop sang ĐỎ nhưng dòng hậu quả 'Gas shuts off' ($M37) và hai
    dòng lý do khoá Start ('No profile loaded' / 'Drop door open') vẫn chữ mực #3C3F44 -> tối trên đỏ, gần như không đọc được (câu an
    toàn: bấm Stop thì gas tắt hay không); chấm 'đang chạy' 14 px ($932.0) thành vòng trắng dính mép trái nút. -> chữ trắng, dòng hậu
    quả căn giữa cùng hộp với tấm che; bỏ chấm (chữ 'Stop program' + mặt đỏ sẫm đã nói đang chạy; chủ máy cấm kiểu đèn LED)."""
    from ui_kit_v28 import W
    kit.flush()
    S = '2'
    els = [kit.el(S, i)[0] for i in range(kit.n(S))]
    ty = lambda e: (W.getk(e, 'Type'), W.getk(e, 'SubType'))              # noqa: E731
    che = [e for e in els if ty(e) == ('10', '6') and W.getk(e, 'VisibleVar') == '$932.0']
    if len(che) != 1:
        raise K.LoiKit('màn 2: cần đúng 1 tấm che dòng hậu quả (hiện theo $932.0), thấy %d' % len(che))
    x0, w0 = int(W.getk(che[0], 'X')), int(W.getk(che[0], 'Width'))
    hq = [i for i, e in enumerate(els) if ty(e) == ('2', '1') and W.getk(e, 'ReadVar') == '$M37']
    ly_do = [i for i, e in enumerate(els) if ty(e) == ('10', '6') and W.getk(e, 'VisibleVar') in ('$935.0', '$936.0')
             and int(W.getk(e, 'X')) == x0]
    cham = [i for i, e in enumerate(els) if ty(e) == ('2', '1') and W.getk(e, 'ReadVar') == '$932.0' and W.getk(e, 'Width') == '14']
    if (len(hq), len(ly_do), len(cham)) != (1, 2, 1):
        raise K.LoiKit('màn 2 nút Start: hậu quả %d / lý do khoá %d / chấm %d (cần 1 / 2 / 1)' % (len(hq), len(ly_do), len(cham)))
    kit.op('set_prop', sid=S, index=hq[0], props={'X': x0, 'Width': w0})
    for st in (0, 1):
        kit.op('set_state', sid=S, index=hq[0], state=st, props={'FontColor': '16777215', 'FontAlign': str(CAN_GIUA)})
    for i in ly_do:
        kit.op('set_state', sid=S, index=i, state=0, props={'FontColor': '16777215'})
    kit.op('delete_element', sid=S, index=cham[0])
    return {'hau_qua': 1, 'ly_do_khoa': len(ly_do), 'bo_cham': 1}


CAN_GIUA = 34                         # FontAlign căn giữa (ui_kit_v28.CAN['c'])


def _ve_cong_tac_v7(icon, bat, w, h):
    """Thẻ công tắc Phụ trợ vẽ THẲNG màu V7 (không qua đổi màu Z43): nền DA_NHAT (= màu Z43 đổi từ ô #2A2A2E, nền ô chữ tên),
    viền 1 px DA_VIEN trung tính cả hai trạng thái (KHÔNG viền đỏ khi bật — chủ máy cấm vạch màu ở mép); bật = rãnh đỏ + 'I' trắng +
    icon đỏ; tắt = rãnh xám nhạt + núm trắng viền + 'O' than đá + icon than đá."""
    import icon_dock as ID
    import theme_otl as TO

    def ve(d, S):
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=6 * S, fill=TO.DA_VIEN)
        d.rounded_rectangle([S, S, w * S - 1 - S, h * S - 1 - S], radius=5 * S, fill=TO.DA_NHAT)
        ic = ID.anh(icon, TO.DO if bat else TO.CHU_2, 24, S)
        d._image.paste(ic, (12 * S, 37 * S), ic)
        x0, y0, x1, y1 = w - 12 - 72, 35, w - 12, 63                        # công tắc 72 × 28 (cùng chỗ bản Z41)
        r = (y1 - y0) / 2.0
        if bat:
            d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=TO.DO)
        else:
            d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=TO.DA_400)
            d.rounded_rectangle([(x0 + 1.5) * S, (y0 + 1.5) * S, (x1 - 1.5) * S, (y1 - 1.5) * S], radius=(r - 1.5) * S, fill=TO.DA)
        cy, kr = (y0 + y1) / 2.0, r - 3.5
        kx = (x1 - 3.5 - kr) if bat else (x0 + 3.5 + kr)
        if not bat:
            d.ellipse([(kx - kr - 1.2) * S, (cy - kr - 1.2) * S, (kx + kr + 1.2) * S, (cy + kr + 1.2) * S], fill=TO.DA_400)
        d.ellipse([(kx - kr) * S, (cy - kr) * S, (kx + kr) * S, (cy + kr) * S], fill='#FFFFFF')
        if bat:
            mx = x0 + 3.5 + kr
            d.rounded_rectangle([(mx - 1.5) * S, (cy - 6.5) * S, (mx + 1.5) * S, (cy + 6.5) * S], radius=1.5 * S, fill='#FFFFFF')
        else:
            mx = x1 - 3.5 - kr
            d.ellipse([(mx - 6.5) * S, (cy - 6.5) * S, (mx + 6.5) * S, (cy + 6.5) * S], outline=TO.DA_VIEN, width=int(2.4 * S))
    return ve


def cong_tac_v7(kit):
    """Z47 (12/10 chủ máy, ảnh bảng Phụ trợ: "mấy cái nút gạt nó mờ mờ ko đẹp v"): thẻ công tắc Z41 vẽ cho nền TỐI rồi Z43 đổi màu
    từng điểm ảnh sang V7 -> điểm khử răng cưa ở mép rãnh / núm / chữ 'O' lệch màu, trông nhoè. Vẽ lại thẳng màu V7 SAU Z43 cho 3
    thẻ trên mọi màn có bảng; nền bảng vẽ lại DA trơn + viền 1 px trung tính (bỏ dải sáng 2 px ở mép trên / trái — vạch ở mép)."""
    from ui_kit_v28 import W
    import theme_otl as TO
    import ui_dock as DK
    import ui_phu_tro as PT
    kit.flush()
    bw, bh = PT.BANG[2] - PT.BANG[0], PT.BANG[3] - PT.BANG[1]

    def ve_bang(d, S):
        d.rectangle([0, 0, bw * S, bh * S], fill=TO.DA_VIEN)
        d.rectangle([S, S, bw * S, bh * S], fill=TO.DA)

    anh = {'bang': kit.mat_anh('phu-tro-v7_bang_%dx%d' % (bw, bh), bw, bh, ve_bang, nen=TO.DA)}
    for icon, _dc, _ten, _mt in PT.THIET_BI:
        for b in (0, 1):
            anh[(icon, b)] = kit.mat_anh('phu-tro-v7_the_%s_%d' % (icon, b), PT.THE_W, PT.THE_H,
                                         _ve_cong_tac_v7(icon, b, PT.THE_W, PT.THE_H), nen=TO.DA)
    dia = {dc: icon for icon, dc, _t, _m in PT.THIET_BI}
    n_the, n_bang = 0, 0
    for sid in DK.MAN_DOCK:
        for i in range(kit.n(sid)):
            el = kit.el(sid, i)[0]
            if W.getk(el, 'Type') != '1':
                continue
            hop = PT._hop(el)
            wv = W.getk(el, 'WriteVar')
            if wv in dia and hop[2:] == (PT.THE_W, PT.THE_H) and hop[1] == PT.Y_THE:
                kit.dat_anh(sid, i, anh[(dia[wv], 0)], states=[0])
                kit.dat_anh(sid, i, anh[(dia[wv], 1)], states=[1])
                n_the += 1
            elif wv == PT.O_GIA and hop == (PT.BANG[0], PT.BANG[1], bw, bh):
                kit.dat_anh(sid, i, anh['bang'])
                n_bang += 1
    if n_the != 3 * len(DK.MAN_DOCK) or n_bang != len(DK.MAN_DOCK):
        raise K.LoiKit('Z47: thẻ công tắc %d (cần %d), nền bảng %d (cần %d)' % (n_the, 3 * len(DK.MAN_DOCK), n_bang, len(DK.MAN_DOCK)))
    return {'the': n_the, 'bang': n_bang}


def bao_lua(kit):
    """Z48 (12/10 chủ máy, panel thật: "khi có lửa, báo có lửa rất quan trọng… người thợ rang dễ dàng nhận biết có lửa hoặc không có
    lửa"). Trước: chỉ icon 20 px đổi rỗng -> đặc, và trên panel thật icon đặc mang nền đỏ nhạt nằm lạc trên ô trắng khi có lửa mà
    lệnh gas tắt. Nay: VIÊN TRẠNG THÁI có chữ ngay trong ô 'Lệnh gas' của thanh dưới (có trên cả 6 màn dock):
        có lửa  = viên ĐỎ đặc, chữ trắng đậm 'Có lửa' / 'Flame on'      không lửa = viên xám nhạt viền, chữ than 'Không lửa' / 'No flame'
    Luật ui-ux-pro-max (book): color-not-sole (màu + CHỮ + đặc / rỗng), run-state-brightness (trạng thái = mặt đổi + từ),
    natural-mapping (nằm ngay trên nút lệnh gas), active-state-fill (đổi màu cả viên, không vạch mép).
    Hai hình bo góc gốc Delta (không phụ thuộc nền ô trắng / đỏ nhạt) + đèn chữ trong suốt; đọc ô gương $820 = W40060."""
    from ui_kit_v28 import W
    import theme_otl as TO
    import ui_dock as DK
    kit.flush()
    LUA = '$820.0'
    VIEN = (313, 567, 391, 589)
    n = 0
    for sid in DK.MAN_DOCK + ('26',):                  # 26 = màn phông của nhóm Cài đặt, mang thanh dưới riêng (soi panel thật 12/10)
        nhan = DK._tim(kit, sid, lambda g, hop, sts: g('Type') == '10' and g('SubType') == '6' and hop == (312, 544, 80, 44))
        if len(nhan) != 1:
            raise K.LoiKit('Z48 màn %s: cần đúng 1 nhãn ô Lệnh gas (312, 544, 80, 44), thấy %d' % (sid, len(nhan)))
        kit.hop(sid, nhan[0], (312, 545, 392, 567))
        kit.text(sid, nhan[0], 'Gas valve', 'Lệnh gas')
        for i in DK._tim(kit, sid, lambda g, hop, sts: g('Type') == '2' and g('ReadVar') == '{Link2}1@W40060' and hop[1] == 526):
            kit.bo_anh(sid, i)                                            # icon đặc nền đỏ nhạt: bỏ (viên có chữ thay)
        for mat, vien, hien in ((TO.DA_NHAT, TO.DA_400, None), (TO.DO, TO.DO, LUA)):
            j = kit.op('copy_element', sid='2', index=kit.idx('2', '9'), to_screen=sid, x=VIEN[0], y=VIEN[1],
                       props={'Width': VIEN[2] - VIEN[0], 'Height': VIEN[3] - VIEN[1]})['to']['index']
            kit.op('set_prop', sid=sid, index=j, props={'RoundRadius': 6, 'RoundRadiusLTVar': 6, 'RoundRadiusRTVar': 6,
                                                        'RoundRadiusLBVar': 6, 'RoundRadiusRBVar': 6, 'antialiasing': 1,
                                                        'BorderColor': DK.so(vien)})
            kit.op('set_state', sid=sid, index=j, props=dict({k_: DK.so(mat) for k_ in K.FILLK}, FontColor=DK.so(mat)))
            if hien:
                kit.chen_khoa(sid, j, 'VisibleLink', 1)
                kit.chen_khoa(sid, j, 'VisibleVar', hien)
                kit.chen_khoa(sid, j, 'VisibleCondition', 0)               # hiện khi có lửa
        d = kit.them_den(sid, LUA, chu0=('No flame', 'Không lửa'), chu1=('Flame on', 'Có lửa'))
        kit.hop(sid, d, VIEN)
        for st, mau_chu, dam in ((0, TO.CHU, 0), (1, '#FFFFFF', 1)):
            kit.op('set_state', sid=sid, index=d, state=st, props={'FontColor': DK.so(mau_chu), 'FontBold': dam,
                                                                   'FontSize0': 14, 'FontSize1': 14, 'FontAlign': 34})
        n += 1
    return n


# Z51 (12/10 chủ máy: "còn thêm thời gian đếm ngược cho các chức năng tự đóng"; sửa cùng ngày: "khi charge cà phê vào, xi lanh
# charge sẽ tự đóng, thì lúc đó mới có đếm ngược chứ"). Board KHÔNG gửi số giây còn lại lên HMI -> Lua tự đếm, nhưng CHỈ khi board
# thật sự bật timer tự đóng (Program.h):
#   cửa nạp  ($6 = W40007, $M1)  — nạp trong mẻ: chargeTimerEn = 1 ở bước chờ nạp           -> lệnh bật lúc START ($0) đang 1
#   cửa trống ($7 = W40008, $M2) — xả trong mẻ: dropTimerEn = 1 (board hạ START ngay khi xả) -> START đang 1 hoặc vừa tắt <= 5 s
#   làm nguội ($4 = W40005, $M22) — coolStep bật lúc xả / bật sớm trước xả (coolTimer_R > 0)  -> lệnh bật lúc START đang 1 hoặc vừa tắt <= 5 s
#   cửa xả khay ($8 = W40009, $M3) — chuỗi làm nguội tự mở xả khay ĐÚNG lúc hết giờ làm nguội -> lệnh bật khi bộ đếm làm nguội đang
#       chạy và còn <= 3 s (quạt vẫn bật trong lúc xả khay). LO75 đặt lỏng ('quạt đang chạy' / 'cửa trống đang mở') -> bấm tay ba
#       nút lần lượt lúc rảnh vẫn ra số; chủ máy bắt được trên panel.
# Bấm tay lúc máy rảnh: board không tự đóng -> KHÔNG hiện số (đo trên bàn thử 12/10: cửa nạp bấm tay mở mãi tới khi bấm lại).
# Xả khay bằng tay ở chế độ 'chỉ làm mát' có timer riêng ($M3 + phần cộng thêm trong firmware) — HMI không biết phần cộng -> không hiện.
# Giây còn lại ghi vào $962 / $967 / $968 / $969, bit k của $963 = đang đếm (ẩn / hiện ô số). Lệnh tắt -> về 0.
# Z51b (12/10 chủ máy: "quạt làm nguội và tay đảo, nó ko có đếm ngược à, hút liệu, buồng đốt khói, và tách đá nữa"):
#   tay đảo   ($3 = W40004) — firmware bật / tắt cùng chuỗi làm nguội (SOURCE_AI_VR_FROM_HMI) -> hiện số giây làm nguội còn lại
#   hút liệu  ($5 = W40006, $M14) — board LUÔN tự tắt sau $M14 giây khi bật (cả bấm tay)                 -> đếm từ lúc bật
#   buồng đốt khói ($11 = W40012, $M27) — chỉ tự tắt khi xả mẻ lúc đang bật (abTimer)                   -> đếm từ lúc xả
#   tách đá   ($9 = W40010, $M19) — chỉ tự tắt khi chuỗi làm nguội bật nó (destonerTimer)              -> đếm khi bật lúc làm nguội đang đếm
#   Giây còn lại: $994 / $995 / $996 / $997; cờ: bit 4..7 của $963 (ba thiết bị Phụ trợ chỉ bật cờ khi bảng Phụ trợ đang mở —
#   số nằm trên thẻ công tắc, bảng đóng thì không được lơ lửng trên màn). Ô $900..$919 KHÔNG dùng: khối thanh giai đoạn (Lua
#   ghi theo phép tính địa chỉ, quét chữ không thấy) — đo 12/10 thấy sẵn số lạ ở $903 / $909.
# ⛔ KHÔNG dùng $980..$986: macro đồng hồ '$980 = GETSYSTEMTIME' ghi đè cả 7 ô (vấp trên panel thật LO73 — phép quét '$98x'
# trong file không thấy vì chỉ ô đầu được viết ra).
O_DEM_CO = 963
O_DEM = (962, 967, 968, 969)
O_DEM2 = (994, 995, 996, 997)             # tay đảo, hút liệu, buồng đốt khói, tách đá
DEM_KENH = ((1, 6, 1), (2, 7, 2), (3, 8, 3), (4, 4, 22))        # (ô lệnh thứ j trên thanh dưới, $ lệnh, $M thời gian)
LUA_DEM_NGUOC = '''-- 12/10 (Z51): dem nguoc CHI KHI board tu dong (nap / xa / lam nguoi / xa khay trong chuoi me) -> $962 $967 $968 $969, co $963
local DN_LENH = {6, 7, 8, 4}
local DN_M = {1, 2, 3, 22}
local DN_BIT = {1, 2, 4, 8}
local DN_O = {962, 967, 968, 969}
local dnT0 = {0, 0, 0, 0}
local dnDai = {0, 0, 0, 0}
local dnCu = {0, 0, 0, 0}
local dnDem = {false, false, false, false}
local dnCon = {0, 0, 0, 0}
local DN2_LENH = {5, 11, 9}
local DN2_M = {14, 27, 19}
local DN2_BIT = {32, 64, 128}
local dn2Cu = {0, 0, 0}
local dn2Dem = {false, false, false}
local dn2T0 = {0, 0, 0}
local dn2Dai = {0, 0, 0}
local dnXaTrong = false
local dnTS, dnCoS = 0, false
local function demNguoc()
    local co = 0
    if not coTick then wr(963, 0); return end
    local st = rd(0) % 2
    if st == 1 then dnTS = sys.GetTick(); dnCoS = true end
    local ganMe = (st == 1) or (dnCoS and msTu(dnTS) <= 5000)
    for k = 1, 4 do
        local bat = rd(DN_LENH[k]) % 2
        local len = (bat == 1 and dnCu[k] == 0)
        local kich
        if k == 3 then kich = len and dnDem[4] and dnCon[4] <= 3
        else kich = len and ganMe end
        if bat == 0 then dnDem[k] = false end
        if k == 2 then dnXaTrong = kich and true or false end
        if kich then
            dnDem[k] = true
            dnT0[k] = sys.GetTick()
            dnDai[k] = (mem.static ~= nil) and (mem.static.Read(DN_M[k]) % 65536) or 0
        end
        dnCu[k] = bat
        local con = 0
        if dnDem[k] and dnDai[k] > 0 and dnDai[k] < 3600 then
            con = dnDai[k] - math.floor(msTu(dnT0[k]) / 1000)
            if con < 0 then con = 0 end
        end
        dnCon[k] = con
        wr(DN_O[k], con)
        if con > 0 then co = co + DN_BIT[k] end
    end
    -- Z51b: tay đảo (theo làm nguội), hút liệu, buồng đốt khói, tách đá
    local mo = rd(811) % 2
    local tay = rd(3) % 2
    local c5 = (tay == 1 and dnDem[4]) and dnCon[4] or 0
    wr(994, c5)
    if c5 > 0 then co = co + 16 end
    for j = 1, 3 do
        local bat = rd(DN2_LENH[j]) % 2
        local len = (bat == 1 and dn2Cu[j] == 0)
        local kich
        if j == 1 then kich = len
        elseif j == 2 then kich = bat == 1 and dnXaTrong and not dn2Dem[j]
        else kich = len and dnDem[4] end
        if bat == 0 then dn2Dem[j] = false end
        if kich then
            dn2Dem[j] = true
            dn2T0[j] = sys.GetTick()
            dn2Dai[j] = (mem.static ~= nil) and (mem.static.Read(DN2_M[j]) % 65536) or 0
        end
        dn2Cu[j] = bat
        local con = 0
        if dn2Dem[j] and dn2Dai[j] > 0 and dn2Dai[j] < 3600 then
            con = dn2Dai[j] - math.floor(msTu(dn2T0[j]) / 1000)
            if con < 0 then con = 0 end
        end
        wr(994 + j, con)
        if con > 0 and mo == 1 then co = co + DN2_BIT[j] end
    end
    wr(963, co)
end
'''


def dem_nguoc(kit):
    """Ô số giây còn lại + chữ 's' bên phải icon của 4 ô lệnh tự đóng, trên mọi màn có thanh dưới; chỉ hiện khi đang đếm."""
    import theme_otl as TO
    import ui_dock as DK
    kit.flush()
    n = 0
    mau = DK.so(DK.C['bat-icon'])
    import ui_phu_tro as PT

    def o_so(sid, x, y, dia_chi, bit):
        so = kit.them_so(sid, (x, y, x + 24, y + 22), dia_chi, so_nguyen=3, so_le=0)
        chu = kit.them_den(sid, '$%d.%d' % (O_DEM_CO, bit), chu0=('', ''), chu1=('s', 's'))
        kit.hop(sid, chu, (x + 23, y, x + 32, y + 22))
        for i in (so, chu):
            for st in range(len(kit.el(sid, i)[1])):
                kit.op('set_state', sid=sid, index=i, state=st, props={'FontColor': mau, 'FontBold': 1, 'FontSize0': 13,
                                                                       'FontSize1': 13, 'FontAlign': 34})
        kit.chen_khoa(sid, so, 'VisibleLink', 1)
        kit.chen_khoa(sid, so, 'VisibleVar', '$%d.%d' % (O_DEM_CO, bit))
        kit.chen_khoa(sid, so, 'VisibleCondition', 0)

    for sid in DK.MAN_DOCK + ('26',):
        for k, (j, _lenh, _m) in enumerate(DEM_KENH):
            o_so(sid, 308 + 102 * j + 55, 525, '$%d' % O_DEM[k], k)
            n += 1
        o_so(sid, 308 + 102 * 5 + 55, 525, '$%d' % O_DEM2[0], 4)                 # Z51b tay đảo (ô lệnh thứ 6)
        n += 1
        if sid in DK.MAN_DOCK:                                                      # bảng Phụ trợ: số giữa icon và công tắc
            for k_ in range(3):
                x = PT.BANG[0] + PT.LE + k_ * (PT.THE_W + PT.KHE)
                o_so(sid, x + 38, PT.Y_THE + 41, '$%d' % O_DEM2[1 + k_], 5 + k_)
                n += 1
    return n


def chu_tu_dong_the_gas(kit):
    """Z49 (12/10 soi LO69 trên PANEL THẬT lúc đang có mẻ): thẻ Gas hiện 'GasTự động' dính liền — chữ 'Tự động' (hiện theo $933.0,
    hộp 852..923) bắt đầu ngay trong hộp chữ 'Gas' (824..856). Máy mô phỏng chạy tiếng Anh ('Auto') nên không thấy.
    -> hộp dời sang 860..925, chữ tiếng Việt 14 px (≈ 55 px, cách 'Gas' ≥ 8 px)."""
    kit.flush()
    import ui_dock as DK
    o = DK._tim(kit, '2', lambda g, hop, sts: g('Type') == '10' and g('SubType') == '6' and g('VisibleVar') == '$933.0'
                and hop == (852, 156, 71, 22))
    if len(o) != 1:
        raise K.LoiKit('Z49: cần đúng 1 chữ "Tự động" trên thẻ Gas (852, 156, 71, 22), thấy %d' % len(o))
    kit.hop('2', o[0], (860, 156, 925, 178))
    kit.op('set_state', sid='2', index=o[0], props={'FontSize1': 14})
    # cùng loại lỗi (chữ tiếng Việt dài hơn hộp, mô phỏng chạy tiếng Anh không thấy): màn Cài đặt 1, thẻ "Khối lượng trên cân" — đèn
    # mức cân (W40124) 'Thấp - …' 18 px đậm bị cắt ở mép hộp 152 px -> chữ tiếng Việt 15 px cho cả hai trạng thái.
    # (12/10 lần đầu sửa nhầm chữ dải '100 … 500 °C' / '1 … 99' ở màn 24 / 25 vì cùng toạ độ — soi panel mới thấy; đã bỏ.)
    den = DK._tim(kit, '1', lambda g, hop, sts: g('Type') == '2' and g('ReadVar') == '{Link2}1@W40124' and hop == (170, 298, 152, 24))
    if len(den) != 1:
        raise K.LoiKit('Z49: cần đúng 1 đèn mức cân trên màn 1 (170, 298, 152, 24), thấy %d' % len(den))
    for st in range(len(kit.el('1', den[0])[1])):
        kit.op('set_state', sid='1', index=den[0], state=st, props={'FontSize1': 15})
    n = 2
    return n


def so_canh_bao_trang(kit):
    """Z46b (12/10 soi LO65): số mã trên ô ⚠ (ui_g4e.o_canh_bao, đọc $990) chữ mực #3C3F44 — đúng trên ô xám, nhưng khi có cảnh báo
    nghiêm trọng ô ĐỎ -> mã '414' tối trên đỏ. Ô hiện số chỉ một màu -> chép thêm bản chữ trắng hiện khi $991.0 = 1, bản gốc chỉ hiện
    khi $991.0 = 0. SAU Z43 (Z43 đổi chữ trắng trên mặt sáng thành mực theo FgColor)."""
    from ui_kit_v28 import W
    kit.flush()
    n = 0
    for sid in ('2', '6', '12', '13', '22', '23'):
        o = [i for i in range(kit.n(sid)) if W.getk(kit.el(sid, i)[0], 'ReadVar') == '$990'
             and (W.getk(kit.el(sid, i)[0], 'Type'), W.getk(kit.el(sid, i)[0], 'Y')) == ('5', '13')]
        if len(o) != 1:
            raise K.LoiKit('màn %s: cần đúng 1 số mã ô ⚠ (đọc $990, y 13), thấy %d' % (sid, len(o)))
        el = kit.el(sid, o[0])[0]
        x, y = int(W.getk(el, 'X')), int(W.getk(el, 'Y'))
        j = kit.op('copy_element', sid=sid, index=o[0], to_screen=sid, x=x, y=y)['to']['index']
        kit.op('set_state', sid=sid, index=j, state=0, props={'FontColor': '16777215'})
        for i, dk in ((o[0], 1), (j, 0)):                                 # gốc: hiện khi bit = 0 · bản trắng: hiện khi bit = 1
            kit.chen_khoa(sid, i, 'VisibleLink', 1)
            kit.chen_khoa(sid, i, 'VisibleVar', '$991.0')
            kit.chen_khoa(sid, i, 'VisibleCondition', dk)
        n += 1
    return n


# Z69 (06/11/2026, chủ máy: "không có SD/USB thì HMI vẫn chạy bình thường, không báo lỗi"): Lua nguồn chờ USB tới 10 s MỖI lần
# bật máy — máy không cắm thẻ thì lần nào cũng đứng 10 s. Nay chờ 1 s rồi chạy tiếp, và TỰ THỬ LẠI mỗi 30 s trong vòng lặp
# (cắm USB giữa chừng vẫn nhận, không phải khởi động lại). Bản gốc để đối chiếu: thu-nghiem/AP4/lua_ghi_me_usb.lua.
USB_CU = ('local okInit = false\n'
          'for lan = 1, 40 do                          -- cho USB san sang (toi 10 s)\n'
          '    okInit = thu(function()\n')
USB_MOI = ('local function khoiTaoEM()\n'
           '    return thu(function()\n')
USB_CU2 = ('    end)\n'
           '    if okInit then break end\n'
           '    sys.Sleep(250)\n'
           'end\n')
USB_MOI2 = ('    end)\n'
            'end\n'
            '\n'
            'local okInit = false\n'
            'local demThuLai = 0\n'
            'for lan = 1, 4 do                           -- 06/11: cho 1 s thoi, khong cam the thi khong dung may\n'
            '    okInit = khoiTaoEM()\n'
            '    if okInit then break end\n'
            '    sys.Sleep(250)\n'
            'end\n')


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
                '            nhip = 0\n'
                '            if not okInit then       -- Z69: chua co USB thi thu lai moi 30 s, khong lam cham vong lap\n'
                '                demThuLai = demThuLai + 1\n'
                '                if demThuLai >= 30 then demThuLai = 0; okInit = khoiTaoEM() end\n'
                '            end\n')
    import ui_tai_khoan as TK                                   # Z16: Lua tài khoản PIN (khoá 5 phút, mã gọi OTL)
    them_tk = TK.lua(os.environ.get('OTL_MAY', 'BAN-THU-0910'))
    import ui_tho as TH                                         # Z19: Lua màn thợ (giai đoạn rang + mức 0..5)
    them_tk += '\n' + open(TH.LUA_THO, encoding='utf-8').read()
    import ui_pha as PA                  # Z38: thanh giai đoạn Sấy / Maillard / Phát triển (Lua tính, macro chép 5 word board)
    them_tk += '\n' + open(PA.LUA_PHA, encoding='utf-8').read()
    import ui_ip_web as IPW              # Z52: địa chỉ web / IP panel trên màn Cài đặt
    import ui_cho_lua as CLU             # Z53: đếm ngược chờ lửa trong viên lửa ô Lệnh gas
    them_tk += '\n' + LUA_NHAY_CB + '\n' + LUA_DEM_NGUOC + '\n' + IPW.LUA_IP + '\n' + CLU.LUA_CHO_LUA
    for cu_, moi_ in VONG_TOM_TAT + (
            (USB_CU, USB_MOI), (USB_CU2, USB_MOI2),
            (nhip_cu, nhip_moi), ('        phucVu()\n', '        phucVu()\n        doThi()\n        taiKhoan()\n        thoView()\n'
                                  '        phaView()\n        nhayCanhBao()\n        demNguoc()\n        ipWeb()\n        choLua()\n'),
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


MAU_LUOI = 15001063                     # GridColor của đồ thị 9.1 màn 2 (đo ZOOM89)


def gio_con_tro(kit, sid):
    """Z56 (14/10/2026): đường 8 của đồ thị 9.1 đọc word 8 của bản ghi ($1708) = giây rang thô (Lua lua_do_thi_gian.lua ghi,
    GIO_GOC = 0). Chạm đồ thị: con trỏ chép giá trị tại điểm đó ra $1124, Lua giải ra $1125 phút / $1126 giây. Ô $1124..$1126
    đo trống 14/10 (ZOOM89). LocalDotNum8 = 0: DotNum của 9.1 CHIA giá trị (BT 1557 -> 155,7) — đường giờ là số nguyên thô.
    15/10 (panel thật, thẻ 'Tại' luôn 00:00): nField = 7 thì Delta CHỈ chép con trỏ cho 7 đường đầu -> nField >= 8. Đường 8 trục
    riêng 0..30000 (GlobeMinMax = 0, mỗi đường dùng LineCurveMin/Max riêng) -> giây rang nằm sát đáy, nét màu lưới. Bản vá này
    đã nằm trong R0-1015-ZOOM99 (vá thẳng .dpa); 19/10 đưa vào nguồn để dựng lại không mất."""
    from ui_kit_v28 import W
    kit.flush()
    tim = [i for i, (e, _) in enumerate(W.elements_of(kit.ini, sid))
           if (W.getk(bytes(e), 'Type'), W.getk(bytes(e), 'SubType')) == ('9', '1') and W.getk(bytes(e), 'ValueCopyAddr6') == '$966']
    if len(tim) != 1:
        raise SystemExit('Z56: cần đúng 1 đồ thị 9.1 chép BT ra $966 trên màn %s, thấy %d' % (sid, len(tim)))
    e = bytes(W.elements_of(kit.ini, sid)[tim[0]][0])
    tren, duoi = W.getk(e, 'CurveMax'), W.getk(e, 'CurveMin')
    if int(tren) >= 10000:
        raise SystemExit('Z56: trục đồ thị không còn 0..350 — kiểm lại trước khi tách trục đường giờ')
    lech = [n for n in range(1, 8) if (W.getk(e, 'LineCurveMin%d' % n), W.getk(e, 'LineCurveMax%d' % n)) != (duoi, tren)]
    if lech:
        raise SystemExit('Z56: đường %s có trục riêng khác trục chung — tắt GlobeMinMax sẽ làm lệch BT/ET' % lech)
    kit.op('set_prop', sid=sid, index=tim[0], props={'CurveEnable8': 1, 'LocalCurveAddr8': 1, 'MemPos8': 8, 'CurveWidth8': 1,
                                                    'CurveColor8': MAU_LUOI, 'LocalMemLen8': 1, 'LocalMemFmt8': 1,
                                                    'LocalIntNum8': 5, 'LocalDotNum8': 0,
                                                    'nField': max(8, int(W.getk(e, 'nField') or 0)), 'GlobeMinMax': 0,
                                                    'LineCurveMin8': 0, 'LineCurveMax8': 30000})
    kit.flush()
    kit.con_tro_do_thi(sid, tim[0], {8: '$1124'})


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
    # 12/10 chủ máy (ảnh màn rang): "trên và dưới nó khác gì nhau v" — thẻ này là SỐ TẠI CON TRỎ đồ thị (chạm đồ thị để đọc lại
    # một điểm), nhưng không có dấu gì nên trông y như số đang đo ở trên (luật description-similarity). Đặt lại icon con trỏ
    # 24 px ở đầu thẻ như bản vẽ ĐNTĐ-09 (v28_layout 'con-tro'), ba cặp số dàn sau icon (khe đo 12,5 px).
    # Z56/Z57 (14/10): thêm đường giờ rang cho con trỏ; dòng 'Tại mm:ss' + thẻ 2 dòng đặt ở bước CUỐI (the_2_dong).
    gio_con_tro(kit, sid)
    trai = le + 24 + 6
    j = kit.them_den(sid, '$816.0')            # icon tĩnh: đèn mang CÙNG ảnh ở hai trạng thái (mẫu ảnh 2:52 không còn ở R0)
    kit.hop(sid, j, (x0 + le, y0 + 1, x0 + le + 24, y0 + 25))
    kit.dat_anh(sid, j, kit.icon('con-tro', 24, 'muc', 'card'), states=[0, 1])
    wl = [int(math.ceil(K.rong_chu(n, 16, 0, 0, 'chay', True))) for n, _, _ in cap]
    wn = [int(math.ceil(K.rong_chu(m, 16, 1, 1, 'chay', True))) for _, _, m in cap]
    khe = (x1 - x0 - trai - le - sum(wl) - sum(wn) - g1 * 3) / 2.0
    if khe < 8:
        raise SystemExit('Z11: 3 cặp vẫn chật (khe %.1f)' % khe)
    x = float(x0 + trai)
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
CHE_MAN2 = ((128, 8, 718, 86), (8, 88, 718, 510), (732, 56, 1016, 142), (732, 150, 1016, 396), (732, 480, 1016, 510))
# Z44 (12/10 soi màn thợ): thẻ cột phải viền ở x = 732..1015 -> tấm che từ 733 để lộ viền 1 px + nét chữ ở mép trái
CHE_HO_SO = ((732, 146, 1016, 408),)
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
    print('Z44 goi y do thi trong: %d man' % goi_y_do_thi(kit))     # TRƯỚC Z43: bộ áo V7 đổi màu cả chữ mới thêm
    print('Z45 nhay icon canh bao nghiem trong: %d man' % nhay_canh_bao(kit))
    import ui_ao_v7 as AO               # Z43 (11/10): bộ áo V7 — KHÔNG đen, xám đá + đỏ nhấn; gỡ vạch đỏ trang trí (chủ máy cấm)
    print('Z43 bo ao V7: %s' % AO.dung(kit))
    print('Z46 chu tren nut Start do: %s' % chu_tren_nut_start(kit))     # SAU Z43: mặt nút đã đỏ
    print('Z46b so ma tren o canh bao do: %d man' % so_canh_bao_trang(kit))
    print('Z47 cong tac Phu tro ve thang mau V7: %s' % cong_tac_v7(kit))     # SAU Z43: không qua đổi màu từng điểm ảnh
    print('Z48 vien bao co lua / khong lua trong o Lenh gas: %d man' % bao_lua(kit))
    import ui_ip_web as IPW
    print('Z52 dia chi web tren man Cai dat: %s' % IPW.dung(kit))
    print('Z51 o dem nguoc tren 4 o lenh tu dong: %d' % dem_nguoc(kit))
    import ui_cho_lua as CLU
    print('Z53 dem nguoc cho lua: %d man' % CLU.dung(kit))       # SAU Z48: đè lên viên lửa
    print('Z54 chot canh bao theo suon (bam Xac nhan xoa duoc): %s' % CLU.chot_theo_suon(kit))
    import ui_cau_hinh as CH             # Z55 (13/10): cấu hình máy $M62 / $M63 — màn 36, khoá theo cấu hình, cảnh báo 422 / 423
    print('Z55 cau hinh may: %s' % CH.dung(kit))                # SAU Z42 (dải màn 32..35 + dock) và SAU Lua (thêm cauHinh())
    import ui_ma_96 as M96              # Z56 (14/10): dòng cảnh báo mã 96 (mẻ đang lưu quá 50 phút) — giờ con trỏ nằm trong Z11
    print('Z56 canh bao ma 96: dong %s' % M96.them(kit))
    print('Z49 chu "Tu dong" tren the Gas khong de chu "Gas": %d' % chu_tu_dong_the_gas(kit))
    import ui_cau_chu as CC             # Z50 (12/10): câu chữ chuẩn kỹ thuật + vai Chuyên gia / Tiêu chuẩn — CUỐI, sau mọi bước đặt chữ
    print('Z50 chuan hoa cau chu: %s, canh bao %s' % (CC.dung(kit), CC.canh_bao(kit)))
    import ui_the_2_dong as T2          # Z57 (14/10): thẻ con trỏ 2 dòng 'Tại mm:ss' + hạ nút Bắt đầu / Chế độ — SAU mọi bước đặt chữ
    print('Z57 the con tro 2 dong: %s' % T2.dung(kit))
    import ui_o_ho_so_chon as OHS       # Z58 (14/10): ảnh 'đã chọn' 30 ô hồ sơ in số hai lớp -> dựng lại từ ảnh thường — SAU đổi màu ảnh
    print('Z58 anh o ho so da chon: %s' % OHS.dung(kit))
    import ui_boot_logo as BL           # Z59 (14/10): ảnh khởi động mới (Illustrator) — thay khối DIB sau CustomerLogoSize
    print('Z59 boot logo: %s' % BL.dung(kit))
    import ui_mau_do_thi as MDT         # Z60 (14/10): màu đồ thị + chú giải = bộ màu chung web / ảnh tem (pha đổi ở Z38 qua theme)
    print('Z60 mau do thi chung: %s' % MDT.dung(kit))
    import ui_cot_phai as CP            # Z61 (14/10): dàn lại cột phải màn 2 (hàng ± 66, khe 14 / 6 / 8, ảnh nút vẽ lại) — SAU Z57
    print('Z61 cot phai man 2: %s' % CP.dung(kit))
    print('Z62 lop phu Tu dong len tren the con tro: %s' % T2.lop_phu_len_tren(kit))   # CUỐI: đổi thứ tự phần tử màn 2
    import ui_the_num as TN             # Z63 (20/10): thẻ rộng + thước khi theo núm vặn — SAU Z61 (toạ độ thẻ hẹp) và Z62 (thứ tự lớp)
    print('Z63 the rong theo num: %s' % TN.dung(kit))
    import ui_sua_soat as SS             # Z66 (21/10): sửa lỗi soát tính năng panel thật (xoá hồ sơ, 'Trước', ô cảnh báo…) — TRƯỚC Z64
    print('Z66 sua loi soat panel that: %s' % SS.dung(kit))
    import ui_trang_rang_tu_dong as Z68   # Z68 (21/10): trang Cài đặt 'Rang tự động, an toàn' $M54..$M61 (màn 39) — TRƯỚC Z64
    print('Z68 trang rang tu dong: %s' % Z68.dung(kit))
    import ui_chon_ngon_ngu as CNN       # Z65 (21/10): cửa sổ chọn 14 ngôn ngữ có cờ (màn 37 từ 15, màn 38 từ 1) — TRƯỚC Z64
    print('Z65 chon ngon ngu: %s' % CNN.dung(kit))
    kiem_nen_man_phu(kit)
    print('Z40 gac: khong con tro $600..$699; %d o dang dung trong $820..$919' % DK0.kiem_sach(kit))
    import ui_da_ngon_ngu as DNN         # Z64 (20/10): thêm 12 khe ngôn ngữ (i18n/*.tsv) — CUỐI CÙNG: chép mọi chữ đã dựng xong
    print('Z64 da ngon ngu: %s' % DNN.dung(kit))
    print('Z67 mo ta phan tu cho nhat ky thao tac: %s' % SS.mo_ta(kit))   # SAU Z64: mô tả lấy chữ đã dịch của nhãn
    return kit.save(out)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(lam(sys.argv[1], sys.argv[2]))
