# -*- coding: utf-8 -*-
"""Z55 (13/10/2026) — CẤU HÌNH MÁY: một firmware + một HMI cho mọi biến thể (kế hoạch firmware docs/plan/plan-mot-ban-nhieu-may.md).

Firmware (include/MachineOpt.h) đọc $M62 = cấu hình máy, $M63 = 1 khi thợ chuyển nút +/− lên HMI thay núm vặn.
  bit $M62: 0 núm gas + gió · 1 núm trống · 2 vacuum · 3 loader · 4 cân · 5 relay ngoài ID 7 · 6–8 cỡ máy (R0: 3 = 30 kg)
            · 9 đốt khói · 10 tách đá · 11 khuấy relay riêng (cần bit 5) · 15 đã cấu hình (0 ⇒ board CHẶN rang, mã 422)

HMI:
  · Màn 36 'Cấu hình máy' (chép khung màn 9 Hệ thống): 8 thẻ công tắc ghi BẢN NHÁP $450..$458; nút 'Lưu' (1.7, hỏi lại) ghi $459 = 1;
    Lua kiểm rồi mới ghi $M62 (đã cấu hình + 30 kg). Thẻ thứ 9 = 'Điều khiển trên HMI' ghi thẳng $M63 (áp ngay, kể cả giữa mẻ).
    Mọi công tắc + nút Lưu khoá khi CÔNG NHÂN đăng nhập ($926.0); ô mở màn này trên màn 9 ẩn với công nhân.
  · Lua cauHinh(): gương bit $461 (ẩn / khoá theo cấu hình), kết quả $462 (bit 0 nháp chưa lưu · 1 đã lưu · 2 khuấy riêng thiếu relay
    ngoài · 3 núm trống thiếu núm gas + gió · 4 máy đang chạy), khoá gộp $464.0 nhóm gas / $465.0 gió / $466.0 trống (khoá cũ HOẶC
    đang theo núm vặn).
    Máy không vacuum ⇒ ép $M47 = 0; không loader ⇒ ép $M33 = 0 (HMI cũ để 1 thì board cũng bỏ qua, nhưng nhóm số trên màn sai).
  · Thiết bị KHÔNG lắp thì ẨN (chủ máy 13/10: "ẩn nút đó luôn chứ đừng có dùng icon chặn"): Tay đảo thanh dưới, ba thẻ bảng
    Phụ trợ ($463 = bảng mở VÀ có lắp), công tắc Hút liệu / Tách đá / Hút liệu tự động màn 1 + PID áp hút màn 25 (chữ 'Máy không
    lắp' đứng thay). Nút ± gas / gió / trống màn 2 vẫn KHOÁ (thiết bị có thật, chỉ đang theo núm vặn) — khoá gộp $464..$466.
  · Dải đỏ 'Máy chưa cấu hình' trên màn 2 ($461.0 = 0).
  · Cảnh báo 422 / 423 (W40041) — không chốt vào $990: 422 lặp mỗi lần bấm khi chưa cấu hình, chốt thì phải xác nhận liên tục.
Ô $450..$466 trống ($460, $463 để dành) (quét ZOOM84q 13/10: không phần tử, macro, Lua nào dùng; board ghi $0..$439 / $600..$810)."""
import sys

import theme_otl as T
import ui_kit_v28 as K
import ui_tai_khoan as TK
from ui_kit_v28 import W

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_macro_compiler as MC  # noqa: E402
import t_alarm_macro as TM  # noqa: E402

MAN = '36'
MAN_MAU = '9'
MAN_PHONG = '26'
COT = (8, 349, 690)
RONG = 326
HANG = ((86, 218), (228, 360), (370, 502))
O_NHAP0 = 450                         # $450..$458 bản nháp, theo thứ tự BIT_NHAP
BIT_NHAP = (0, 1, 2, 3, 4, 5, 9, 10, 11)
O_LENH, O_GUONG, O_KQ, O_PHU, O_KG_GAS, O_KG_GIO, O_KG_TRONG = 459, 461, 462, 463, 464, 465, 466
CO_CN = '$926.0'                      # 1 = công nhân đang đăng nhập

LUA_CAU_HINH = '''-- 13/10 (Z55): cau hinh may $M62 <-> ban nhap $450..$458; lenh $459 (1 luu, 2 huy); guong $461; ket qua $462; khoa gop $464..$466
local chBit = {0, 1, 2, 3, 4, 5, 9, 10, 11}
local chM, chKq, chNhapTC = -1, 0, -1
local function chB(v, n) return math.floor(v / (2 ^ n)) % 2 end
local function cauHinh()
    local m = mem.static.Read(62) % 65536
    local cf = chB(m, 15)
    local function co(n) return cf * chB(m, n) end
    wr(461, cf + 2 * co(2) + 4 * co(3) + 8 * co(4) + 16 * co(0) + 32 * co(0) * co(1) + 64 * co(9) + 128 * co(10)
            + 256 * co(11) + 512 * co(5))
    -- may khong lap thi o $M cu khong duoc giu 1 (HMI cu de 1: nhom so vacuum / loader hien sai)
    if cf == 1 and co(2) == 0 and mem.static.Read(47) % 65536 ~= 0 then mem.static.Write(47, 0) end
    if cf == 1 and co(3) == 0 and mem.static.Read(33) % 65536 ~= 0 then mem.static.Write(33, 0) end
    local lenh = rd(459)
    -- $M62 doi (vua luu / khoi dong / board khac) hoac bam Huy: nap lai ban nhap tu $M62
    if m ~= chM or lenh == 2 then
        for k = 1, 9 do wr(449 + k, chB(m, chBit[k])) end
        -- cau hinh doi / Huy: bo loi tu choi cu (soi panel that 13/10: 'Chua luu: tay dao can relay' con treo sau khi ve chua cau hinh)
        if lenh == 2 or chKq ~= 2 then chKq = 0 end
        chM = m
    end
    local nhap, khac = 0, (cf == 0)
    for k = 1, 9 do
        local b = rd(449 + k) % 2
        nhap = nhap + b * 2 ^ chBit[k]
        if b ~= chB(m, chBit[k]) then khac = true end
    end
    if lenh == 1 then
        local bat = rd(0) % 2 == 1 or rd(1) % 2 == 1 or rd(39) % 2 == 1 or rd(59) % 2 == 1
        if rd(458) % 2 == 1 and rd(455) % 2 == 0 then chKq = 4
        elseif rd(451) % 2 == 1 and rd(450) % 2 == 0 then chKq = 8
        elseif bat then chKq = 16
        else
            mem.static.Write(62, nhap + 3 * 64 + 32768)
            chKq = 2; khac = false
        end
        if chKq >= 4 then chNhapTC = nhap end
    end
    if lenh ~= 0 then wr(459, 0) end
    -- MOT dong moi luc (cac cau cung mot o): tu choi (giu toi khi sua nhap) > chua luu > da luu
    if chKq >= 4 and nhap ~= chNhapTC then chKq = 0 end
    local kq = 0
    if chKq >= 4 then kq = chKq
    elseif khac then kq = 1
    else kq = chKq end
    wr(462, kq)
    -- khoa gop nut +/-: khoa cu HOAC dang theo num van (co num, $M63 = 0)
    local num = (co(0) == 1) and (mem.static.Read(63) % 65536 == 0)
    local numTrong = num and co(1) == 1
    wr(464, (rd(921) % 2 == 1 or num) and 1 or 0)
    wr(465, (rd(926) % 2 == 1 or num) and 1 or 0)
    wr(466, (rd(926) % 2 == 1 or numTrong) and 1 or 0)
    -- nhan 'Num van' tren the Gas / Gio (bit0) va Trong (bit1) man 2: nut +/- khong an thi tho phai biet vi sao
    wr(460, (num and 1 or 0) + (numTrong and 2 or 0))
    -- co HIEN nut +/- (LO89): theo num thi AN han (khong bien cam); gio con an khi nhom gio nhuong cho ap hut ($930 = 1)
    wr(467, (num and 0 or 1) + ((not num and rd(930) % 2 == 0) and 2 or 0) + (numTrong and 0 or 4))
    -- the bang Phu tro chi hien khi bang mo VA may co lap: bit0 hut lieu, bit1 dot khoi, bit2 tach da
    local mo = rd(811) % 2
    wr(463, mo * (co(3) + 2 * co(9) + 4 * co(10)))
end
'''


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
        raise K.LoiKit('Z55 màn %s: %s — thấy %d phần tử' % (sid, ten, len(ra)))
    return ra[0]


def _khoa(kit, sid, i, bit, muc):
    """Khoá liên động theo BIT NỘI BỘ $n.b (panel thật không khoá theo coil {Link2}B — P1). muc 0 = khoá khi bit = 1,
    1 = khoá khi bit = 0; luôn hiện biển cấm. Phần tử đã có khoá KHÁC thì dừng dựng (G11: không đè âm thầm)."""
    e = kit.el(sid, i)[0]
    cu = W.getk(e, 'InterLockVar')
    if cu not in (None, '', 'None', bit) and W.getk(e, 'InterLockLink') == '1':
        raise K.LoiKit('Z55 màn %s phần tử %s đã có khoá %s — không đè sang %s' % (sid, i, cu, bit))
    for k_, v in (('InterLockLink', 1), ('InterLockVar', bit), ('InterLockLevel', muc), ('InterLockViewMode', 1)):
        kit.chen_khoa(sid, i, k_, v)


def _doi_khoa(kit, sid, i, cu, moi):
    e = kit.el(sid, i)[0]
    if W.getk(e, 'InterLockVar') != cu:
        raise K.LoiKit('Z55 màn %s phần tử %s: khoá %r, chờ %r' % (sid, i, W.getk(e, 'InterLockVar'), cu))
    kit.chen_khoa(sid, i, 'InterLockVar', moi)


# ------------------------------------------------------------------ màn 36
def _cong_tac(kit, sid, mau, x, y, dia_chi, mo_ta):
    i = kit.op('copy_element', sid=MAN_MAU, index=mau, to_screen=sid, x=x, y=y,
               props={'WriteVar': dia_chi, 'ReadVar': dia_chi})['to']['index']
    kit.chen_khoa(sid, i, 'ConFirmWindow', 0)          # mẫu $M53 hỏi 'Are you sure?' -> chạm nhanh 8 công tắc bị hộp nuốt; Lưu mới hỏi
    _khoa(kit, sid, i, CO_CN, 0)
    TK._mo_ta(kit, sid, i, mo_ta)
    return i


THE = (  # (en, vi) tiêu đề, (en, vi) mô tả, ô nháp (None = thẻ đặc biệt)
    (('Control knobs (VR)', 'Núm vặn (VR)'), None, None),
    (('Vacuum control', 'Điều khiển áp hút'), ('Pressure sensor + air PID (air inverter RS485 ID 5)',
                                               'Cảm biến áp hút + PID gió (biến tần gió RS485 ID 5)'), 452),
    (('Auto loader', 'Hút liệu tự động'), ('Without scale: runs the set seconds', 'Không có cân: hút đủ số giây cài'), 453),
    (('Scale', 'Cân'), ('Loader stops at the set weight', 'Hút liệu dừng theo khối lượng cài'), 454),
    (('External relay module', 'Module relay ngoài'), ('Modbus ID 7: drum / fan, mixer', 'Modbus ID 7: trống / quạt, tay đảo'), 455),
    (('Separate mixer relay', 'Tay đảo relay riêng'), ('Needs the external relay module', 'Cần module relay ngoài'), 458),
    (('Afterburner', 'Buồng đốt khói'), ('Auto-on during the roast', 'Tự bật trong mẻ rang'), 456),
    (('Destoner', 'Tách đá'), ('Auto-on before tray discharge', 'Tự bật trước khi xả khay'), 457),
    (('Control on HMI', 'Điều khiển trên HMI'), ('Knob broken: use +/− buttons now', 'Núm hỏng: chỉnh bằng nút +/− ngay'), None),
)


def man_cau_hinh(kit):
    if MAN in map(str, W.screen_ids(kit.ini)):
        raise K.LoiKit('Z55: màn %s đã có' % MAN)
    mau_ct = _mot(kit, MAN_MAU, lambda e, s: W.getk(e, 'WriteVar') == '$M53' and _kieu(e) == '1.5', 'công tắc $M53')
    kit.op('clone_screen', sid=MAN_MAU, new_id=int(MAN), name_en='Machine setup', name_vi='Cau hinh may')
    kit.flush()
    giu, tieu_de = set(), None
    for i in range(kit.n(MAN)):
        el, sts = kit.el(MAN, i)
        h, ty = _hop(el), _kieu(el)
        if (ty == '10.2' and h == (0, 0, 1024, 514)) or h[1] + h[3] <= 80:
            giu.add(i)
        if ty == '10.6' and h[:2] == (106, 8):
            tieu_de = i
    if tieu_de is None:
        raise K.LoiKit('Z55: màn mẫu %s không có tiêu đề ở (106, 8)' % MAN_MAU)
    nen = [i for i in giu if _kieu(kit.el(MAN, i)[0]) == '10.2' and _hop(kit.el(MAN, i)[0]) == (0, 0, 1024, 514)]
    nhan = [i for i in giu if _kieu(kit.el(MAN, i)[0]) == '10.6' and _hop(kit.el(MAN, i)[0])[1] == 51]
    if len(nen) != 1 or not nhan:
        raise K.LoiKit('Z55: màn mẫu thiếu tấm nền (%d) hoặc nhãn ô đầu hàng (%d)' % (len(nen), len(nhan)))
    pid_td, pid_nen, pid_nhan = kit.pid(MAN, tieu_de), kit.pid(MAN, nen[0]), kit.pid(MAN, nhan[0])
    for i in sorted(set(range(kit.n(MAN))) - giu, reverse=True):
        kit.op('delete_element', sid=MAN, index=i)
    kit.flush()
    i_td = kit.idx(MAN, pid_td)
    # mẫu thẻ / chữ = tấm nền + nhãn của chính màn (mẫu v26 2:20 / 2:27 không còn ở R0 — như Z42)
    cu_mau = {k_: K.MAU_THE.get(k_) for k_ in ('khoi', 'chu')}
    K.MAU_THE['khoi'] = (MAN, pid_nen)
    K.MAU_THE['chu'] = (MAN, pid_nhan)
    try:
        return _noi_dung(kit, i_td, mau_ct)
    finally:
        K.MAU_THE.update(cu_mau)


def _noi_dung(kit, i_td, mau_ct):
    kit.hop(MAN, i_td, (106, 8, 360, 48))
    kit.text(MAN, i_td, en='Settings · Machine', vi='Cài đặt · Cấu hình máy')
    # dòng kết quả dưới tiêu đề (một bit $462.k mỗi câu, Lua chỉ bật một)
    for b, en, vi, mau_ in ((0, 'Not saved yet', 'Chưa lưu', 'state-fault'),
                            (1, 'Saved', 'Đã lưu', 'ink-2'),
                            (2, 'Not saved: mixer needs relay', 'Chưa lưu: tay đảo cần relay', 'state-fault'),
                            (3, 'Not saved: no gas knob', 'Chưa lưu: thiếu núm gas', 'state-fault'),
                            (4, 'Not saved: stop machine', 'Chưa lưu: dừng máy trước', 'state-fault')):
        kit.them_chu(MAN, (106, 48, 360, 76), en, vi, 'nhan', mau_, 'l', nen='page', hien=('$%d.%d' % (O_KQ, b), 1))
    # nút Lưu (1.7 ghi hằng) ngay trước ô đầu hàng
    mau_luu = _tim(kit, '15', lambda e, s: _kieu(e) == '1.7' and W.getk(e, 'WriteVar') == '$M1535' and _hop(e)[2:] == (126, 52))
    if not mau_luu:
        raise K.LoiKit('Z55: màn 15 không còn nút 1.7 ghi $M1535 cỡ 126 × 52 làm mẫu')
    mau_luu = mau_luu[0]                                   # hai nút ngôn ngữ cùng kiểu — lấy cái đầu, mọi khoá đặt lại bên dưới
    j = kit.op('copy_element', sid='15', index=mau_luu, to_screen=MAN, x=368, y=8,
               props={'Width': 84, 'Height': 70, 'WriteVar': '$%d' % O_LENH})['to']['index']
    kit.chen_khoa(MAN, j, 'SetValue', 1)
    kit.chen_khoa(MAN, j, 'ConFirmWindow', 1)
    kit.dat_anh(MAN, j, kit.mat_anh('dau-luu_84x70', 84, 70, _ve_nut_dau('check'), nen='page'))
    _khoa(kit, MAN, j, CO_CN, 0)
    TK._mo_ta(kit, MAN, j, ('Save machine setup', 'Luu cau hinh may'))
    kit.them_chu(MAN, (370, 51, 450, 71), 'Save', 'Lưu', 'nhan', 'ink', 'c', mot_dong=True, nen='card')
    # 9 thẻ
    for k_, ((en, vi), mo, o) in enumerate(THE):
        x, (y0, y1) = COT[k_ % 3], HANG[k_ // 3]
        kit.khoi(MAN, (x, y0, x + RONG, y1), 'card', 'line-card', vai='the-cau-hinh')
        kit.them_chu(MAN, (x + 12, y0 + 10, x + RONG - 12, y0 + 34), en, vi, 'nhan-dam', 'ink', 'l', nen='card')
        if k_ == 0:                                                    # núm vặn: hai công tắc + nhãn dưới
            for dx, oo, (e2, v2) in ((12, 450, ('Gas + air', 'Gas + gió')), (170, 451, ('Drum', 'Trống'))):
                _cong_tac(kit, MAN, mau_ct, x + dx, y0 + 44, '$%d' % oo, ('Knob %s' % e2, 'Num van %s' % v2))
                kit.them_chu(MAN, (x + dx, y0 + 102, x + dx + 140, y0 + 124), e2, v2, 'nhan', 'ink-2', 'l', nen='card')
            continue
        dia_chi = '$%d' % o if o else '$M63'
        _cong_tac(kit, MAN, mau_ct, x + 12, y0 + 52, dia_chi, (en, vi))
        kit.them_chu(MAN, (x + 142, y0 + 46, x + RONG - 12, y1 - 8), mo[0], mo[1], 'nhan', 'ink-2', 'tl', nen='card')
    kit.flush()
    return kit.n(MAN)


def _ve_nut_dau(ten_icon):
    import ui_parts_v28 as P
    sys.path.insert(0, K.TK + '/icons')
    import ve_icon
    from PIL import Image
    svg = open('%s/%s.svg' % (TK.LUCIDE, ten_icon), encoding='utf-8').read()

    def ve(d, S):
        P._khung(d, S, 84, 70, 'card', 'line-ctrl', 1, P.BO['nut'])
        ic = ve_icon.ve(svg, 28, K.mau('ink')).resize((28 * S, 28 * S), Image.LANCZOS)
        d._image.paste(ic, (int((84 - 28) / 2.0 * S), 8 * S), ic)
    return ve


def o_mo_tu_man_9(kit):
    """Ô 'Cấu hình' trên hàng đầu màn 9 (trước ô đầu hàng, khe 14), ẩn khi công nhân đăng nhập."""
    nut = _tim(kit, MAN_MAU, lambda e, s: _kieu(e) == '1.10' and _hop(e)[1] == 8 and W.getk(e, 'GoToScreenID') != '2')
    if not nut:
        raise K.LoiKit('Z55: màn 9 không có ô đầu hàng để làm mẫu')
    x_dau = min(_hop(kit.el(MAN_MAU, i)[0])[0] for i in nut)
    x0 = x_dau - 14 - 84
    i_td = _mot(kit, MAN_MAU, lambda e, s: _kieu(e) == '10.6' and _hop(e)[:2] == (106, 8), 'tiêu đề màn 9')
    if _hop(kit.el(MAN_MAU, i_td)[0])[0] + _hop(kit.el(MAN_MAU, i_td)[0])[2] > x0 - 8:
        kit.hop(MAN_MAU, i_td, (106, 8, x0 - 8, 78))
    i = kit.op('copy_element', sid=MAN_MAU, index=nut[0], to_screen=MAN_MAU, x=x0, y=8,
               props={'Width': 84, 'Height': 70, 'GoToScreenID': MAN, 'GoToScreenName': 'Machine setup'})['to']['index']
    kit.dat_anh(MAN_MAU, i, kit.mat_anh('dau-cau-hinh_84x70', 84, 70, _ve_nut_dau('sliders-horizontal'), nen='page'))
    TK._mo_ta(kit, MAN_MAU, i, ('Open machine setup', 'Mo cau hinh may'))
    for k_, v in (('VisibleLink', 1), ('VisibleVar', CO_CN), ('VisibleCondition', 1)):   # hiện khi KHÔNG phải công nhân
        kit.chen_khoa(MAN_MAU, i, k_, v)
    kit.them_chu(MAN_MAU, (x0 + 2, 51, x0 + 82, 71), 'Machine', 'Cấu hình', 'nhan', 'ink', 'c', mot_dong=True, nen='page',
                 hien=(CO_CN, 0))
    return x0


def dong_theo_dock(kit):
    """Ba ô điều hướng dock màn phông: Before Execute đóng thêm màn 36 (như Z42 với 32..35)."""
    n = 0
    for x in (8, 108, 208):
        kit.flush()
        i = _mot(kit, MAN_PHONG, lambda e, s, x=x: W.getk(e, 'Type') == '1' and _hop(e) == (x, 522, 86, 70), 'ô điều hướng x=%d' % x)
        ini = bytes(kit.ini)
        mb = TM._find_block(ini, MAN_PHONG, i, 'BeforeExecMacro')
        cu = MC.decompile(ini[mb['body_a']:mb['body_a'] + mb['n']])
        if 'CLOSESUBSCREEN %s' % MAN in cu:
            continue
        if 'CLOSESUBSCREEN 35' not in cu:
            raise K.LoiKit('Z55 phông: Before Execute của ô x=%d chưa có Z42:\n%s' % (x, cu))
        kit.ini, _ = TM.op_macro_write(kit.ini, cu.rstrip('\n') + '\nCLOSESUBSCREEN %s\n' % MAN, sid=MAN_PHONG, index=i,
                                       kind='BeforeExecMacro')
        n += 1
    kit.flush()
    return n


def den_cai_dat(kit):
    """Đèn ô Cài đặt thanh dưới sáng cả ở màn 36: nới dải Z42 '<= 35' thành '<= 36' (không thêm dòng macro)."""
    kit.flush()
    ini = bytes(kit.ini)
    mb = TM._find_block(ini, None, None, 'ClockMacro')
    s = MC.decompile(ini[mb['body_a']:mb['body_a'] + mb['n']])
    cu, moi = '\tIF {Link2}1@W40022 <= 35\n', '\tIF {Link2}1@W40022 <= 36\n'
    if s.count(cu) != 1:
        raise K.LoiKit('Z55 macro đồng hồ: không thấy đúng một dòng %r' % cu)
    kit.ini, _ = TM.op_macro_write(kit.ini, s.replace(cu, moi), kind='ClockMacro')
    kit.flush()
    return s.count('\n')


# ------------------------------------------------------------------ khoá theo cấu hình trên các màn khác
def _an(kit, sid, i, bit, khi=1):
    """Chỉ hiện khi bit = khi (VisibleCondition 0 -> hiện khi bit = 1). Phần tử đã ẩn / hiện theo bit KHÁC thì dừng (không đè)."""
    cu = W.getk(kit.el(sid, i)[0], 'VisibleVar')
    if cu not in (None, '', 'None', bit) and W.getk(kit.el(sid, i)[0], 'VisibleLink') == '1':
        raise K.LoiKit('Z55 màn %s phần tử %s đã ẩn / hiện theo %s — không đè sang %s' % (sid, i, cu, bit))
    for k_, v in (('VisibleLink', 1), ('VisibleVar', bit), ('VisibleCondition', 0 if khi else 1)):
        kit.chen_khoa(sid, i, k_, v)


def an_theo_cau_hinh(kit):
    """Chủ máy 13/10 (soi panel thật): "nếu máy đó bị cài là ko có tay đảo, thì nên ẨN nút đó luôn chứ đừng có dùng icon chặn".
    Thiết bị KHÔNG lắp -> phần tử của nó biến mất (không biển cấm). Bit gương $461: 1 vacuum · 2 loader · 6 đốt khói ·
    7 tách đá · 8 khuấy riêng.
      · Tay đảo thanh dưới (mọi màn có dock): nút + nhãn ẩn theo $461.8.
      · Ba thẻ bảng Phụ trợ: đang ẩn / hiện theo $811.0 (bảng mở) -> theo $463.k = bảng mở VÀ có lắp (Lua tính).
      · Công tắc trang Cài đặt (Hút liệu, Tách đá, Hút liệu tự động, PID áp hút): công tắc ẩn, chữ 'Máy không lắp' đứng thay."""
    n = {'dock': 0, 'phu_tro': 0, 'cai_dat': 0}
    pt = {'{Link2}1@W40006': 0, '{Link2}1@W40012': 1, '{Link2}1@W40010': 2}
    # W40003 Trống + quạt hút (màn 1): board chỉ có 8 relay, drum/fan chạy qua kênh 1 module relay ngoài -> theo bit relay (9)
    cd = {'{Link2}1@W40006': 2, '{Link2}1@W40010': 7, '$M33': 2, '$M47': 1, '{Link2}1@W40003': 9}
    for sid in map(str, W.screen_ids(kit.ini)):
        if sid == MAN:
            continue
        for i in _tim(kit, sid, lambda e, s: _kieu(e) == '1.5' and W.getk(e, 'WriteVar') in set(pt) | set(cd) | {'{Link2}1@W40004'}):
            e = kit.el(sid, i)[0]
            wv, h = W.getk(e, 'WriteVar'), _hop(e)
            if wv == '{Link2}1@W40004' and h == (818, 522, 88, 70):                      # Tay đảo thanh dưới + nhãn
                _an(kit, sid, i, '$%d.8' % O_GUONG)
                for j in _tim(kit, sid, lambda e2, s2: _kieu(e2) == '10.6' and _hop(e2) == (822, 544, 80, 44)):
                    _an(kit, sid, j, '$%d.8' % O_GUONG)
                n['dock'] += 1
            elif wv in pt and W.getk(e, 'VisibleVar') == '$811.0':                      # thẻ bảng Phụ trợ + nhãn
                bit = '$%d.%d' % (O_PHU, pt[wv])
                kit.chen_khoa(sid, i, 'VisibleVar', bit)
                x, y, w, hh = h
                for j in _tim(kit, sid, lambda e2, s2: _kieu(e2) == '10.6' and W.getk(e2, 'VisibleVar') == '$811.0'
                              and x <= _hop(e2)[0] and _hop(e2)[0] + _hop(e2)[2] <= x + w and y <= _hop(e2)[1] <= y + hh):
                    kit.chen_khoa(sid, j, 'VisibleVar', bit)
                n['phu_tro'] += 1
            elif wv in cd and h[2:] == (116, 56):                                       # công tắc trang Cài đặt
                bit = '$%d.%d' % (O_GUONG, cd[wv])
                _an(kit, sid, i, bit)
                x, y, w, hh = h
                kit.them_chu(sid, (x, y + 14, x + 150, y + 42), 'Not installed', 'Máy không lắp', 'nhan', 'ink-2', 'l',
                             nen='card', hien=(bit, 0))
                n['cai_dat'] += 1
    return n


def khoa_nut_num(kit):
    """Nút ± và ô nhập gas / gió / trống (màn 2): khoá cũ -> khoá gộp có thêm 'đang theo núm vặn' (Lua tính)."""
    doi = {'$M36': ('$921.0', '$%d.0' % O_KG_GAS), '$M35': ('$926.0', '$%d.0' % O_KG_GIO), '$M34': ('$926.0', '$%d.0' % O_KG_TRONG)}
    n = 0
    for i in _tim(kit, '2', lambda e, s: _kieu(e) in ('1.8', '1.9', '6.1') and W.getk(e, 'WriteVar') in doi):
        cu, moi = doi[W.getk(kit.el('2', i)[0], 'WriteVar')]
        _doi_khoa(kit, '2', i, cu, moi)
        if _kieu(kit.el('2', i)[0]) == '6.1':
            # soi panel thật LO87 13/10: biển cấm Delta vẽ GIỮA ô nhập số -> đè lên con số gió '50'. Ô số không hiện biển cấm
            # (nhãn 'Núm' đã nói vì sao); nút ± vẫn hiện.
            kit.chen_khoa('2', i, 'InterLockViewMode', 0)
        else:
            # soi panel thật LO88 13/10: ± Gió hiện biển cấm, ± Gas không (Z39) -> lệch nhau, trái luật chủ máy "ẩn chứ đừng
            # dùng icon chặn". Theo núm thì ± ẨN hẳn ($460: bit0 gas + gió, bit1 trống); $M63 = 1 (núm hỏng) -> ± hiện lại.
            # Nút ± Gió vốn ẩn theo $930.0 (hiện khi = 0: nhóm gió nhường chỗ cho áp hút) -> Lua gộp vào $467.1.
            e = kit.el('2', i)[0]
            wv = W.getk(e, 'WriteVar')
            if W.getk(e, 'VisibleLink') == '1':
                if (W.getk(e, 'VisibleVar'), W.getk(e, 'VisibleCondition')) != ('$930.0', '1') or wv != '$M35':
                    raise K.LoiKit('Z55 màn 2 phần tử %s: ẩn / hiện lạ %s' % (i, W.getk(e, 'VisibleVar')))
            for k_, v in (('VisibleLink', 1), ('VisibleVar', '$467.%d' % {'$M36': 0, '$M35': 1, '$M34': 2}[wv]),
                          ('VisibleCondition', 0)):
                kit.chen_khoa('2', i, k_, v)
        n += 1
    if n != 9:
        raise K.LoiKit('Z55: chờ 9 phần tử ± / ô nhập gas gió trống trên màn 2, thấy %d' % n)
    # Nhãn nguồn 'Núm' ở góc trên phải thẻ (cùng chỗ, cùng nghĩa với 'Tay' / 'Tự động' / 'PC' = nguồn điều khiển): soi panel thật 13/10 — nhóm Gas khoá theo núm mà
    # KHÔNG có dấu gì (khoá Z39 ẩn biển cấm), thợ bấm ± không ăn không biết vì sao. $460.0 = gas + gió theo núm, $460.1 = trống.
    for y, bit in ((156, 0), (240, 0), (324, 1)):
        kit.them_chu('2', (858, y, 926, y + 22), 'Knob', 'Núm', 'nhan', 'ink', 'r', nen='card',
                     hien=('$460.%d' % bit, 1), mat='card')
    return n


def dai_chua_cau_hinh(kit):
    """Dải đỏ trên màn vận hành khi máy chưa cấu hình (board đang chặn gas / Start, mã 422)."""
    i = kit.them_chu('2', (12, 130, 712, 160), 'Machine not set up: Expert opens Settings › System › Machine',
                     'Máy chưa cấu hình: Chuyên gia vào Cài đặt › Hệ thống › Cấu hình', 'nhan-dam', 'state-fault', 'l',
                     hien=('$%d.0' % O_GUONG, 0), mat='card')
    return i


def canh_bao(kit):
    """Cảnh báo 422 / 423 theo W40041: CHÉP dòng 421 (cùng địa chỉ W40041, toán tử '=' giá trị Max), đánh số lại, đặt số + chữ.
    Bản R0 không có khoá AlarmGroup nên op_alarm_add của MCP không tách được dòng — mỗi dòng kết thúc ở AlarmTriggerMin###-001."""
    import re
    kit.flush()
    ini = bytes(kit.ini)
    ids = [int(x) for x in re.findall(rb'\r\nAlarmEnable(\d{3})=', ini)]

    def dong(no):
        a_ = ini.find(('\r\nAlarmEnable%03d=' % no).encode())
        m = re.compile(('\r\nAlarmTriggerMin%03d-001=[^\r\n]*' % no).encode()).search(ini, a_)
        if a_ < 0 or not m:
            raise K.LoiKit('Z55: không tách được dòng cảnh báo %d' % no)
        return a_, m.end()

    def khoa(no, ten):
        a_, b_ = dong(no)
        return W.getk(ini[a_:b_], ten % no)

    if any(khoa(n, 'AlarmVar%03d') == '{Link2}1@W40041' and khoa(n, 'AlarmTriggerMax%03d-001') == '422' for n in ids):
        return []
    mau = [n for n in ids if khoa(n, 'AlarmVar%03d') == '{Link2}1@W40041' and khoa(n, 'AlarmTriggerMax%03d-001') == '421']
    if len(mau) != 1:
        raise K.LoiKit('Z55: chờ đúng 1 dòng cảnh báo W40041 = 421 làm mẫu, thấy %r' % mau)
    a0, b0 = dong(mau[0])
    cuoi = dong(max(ids))[1]
    them, chen = [], b''
    for k_, (ma, en, vi) in enumerate(((422, '422 - Machine not set up - Expert: Settings > System > Machine',
                                        '422 - Máy chưa cấu hình - Chuyên gia: Cài đặt > Hệ thống > Cấu hình'),
                                       (423, '423 - Machine setup rejected - kept the previous setup',
                                        '423 - Cấu hình máy bị từ chối - giữ cấu hình cũ'))):
        so = max(ids) + 1 + k_
        e = b'\r\n' + TM._renumber(ini[a0 + 2:b0], mau[0], so)
        e = W.setk(e, 'AlarmTriggerMax%03d-001' % so, ma)
        e = W.setstr(e, 'wMessageLen%03d-000' % so, en)
        e = W.setstr(e, 'wMessageLen%03d-001' % so, vi)
        chen += e
        them.append((so, ma))
    moi = ini[:cuoi] + chen + ini[cuoi:]
    kit.ini = bytearray(moi) if isinstance(kit.ini, bytearray) else moi
    kit.flush()
    return them


def _ve_io_v7(bat, w=116, h=56):
    """Công tắc I / O vẽ THẲNG bằng hằng màu V7 (G3: không đổi màu ảnh mép cong theo từng điểm ảnh). Ảnh ve_io cũ qua bước đổi màu
    Z43 ra viền #A19B97 trên trắng = 2,74 : 1 (emu_lint_chu 13/10, mọi công tắc ĐANG TẮT ở trang Cài đặt) — dưới 3 : 1 của thành phần
    giao diện. Viền / núm / chữ O nay dùng DA_VIEN #78716C (≥ 3 : 1 trên trắng)."""
    def ve(d, S):
        x0, y0, x1, y1 = 6, 8, w - 6, h - 8
        r = (y1 - y0) / 2.0
        if bat:
            d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=T.DO)
        else:
            d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=T.DA_VIEN)
            d.rounded_rectangle([(x0 + 2) * S, (y0 + 2) * S, (x1 - 2) * S, (y1 - 2) * S], radius=(r - 2) * S, fill=T.DA_NHAT)
        cy = (y0 + y1) / 2.0
        kr = r - 4
        kx = (x1 - 4 - kr) if bat else (x0 + 4 + kr)
        if not bat:
            d.ellipse([(kx - kr - 2) * S, (cy - kr - 2) * S, (kx + kr + 2) * S, (cy + kr + 2) * S], fill=T.DA_VIEN)
        d.ellipse([(kx - kr) * S, (cy - kr) * S, (kx + kr) * S, (cy + kr) * S], fill='#FFFFFF')
        if bat:
            mx = x0 + 4 + kr
            d.rounded_rectangle([(mx - 1.6) * S, (cy - 8) * S, (mx + 1.6) * S, (cy + 8) * S], radius=1.6 * S, fill='#FFFFFF')
        else:
            mx = x1 - 4 - kr
            d.ellipse([(mx - 7.5) * S, (cy - 7.5) * S, (mx + 7.5) * S, (cy + 7.5) * S], outline=T.DA_VIEN, width=int(2.6 * S))
    return ve


def cong_tac_io_v7(kit):
    """Mọi công tắc I / O 116 × 56 (mặt ảnh io_0 / io_1 của ui_otl_style.cong_tac_io) -> ảnh V7 vẽ thẳng. Trả số công tắc."""
    kit.flush()
    # cặp ảnh chuẩn = ảnh của công tắc $M53 màn 9 (tên trong kho ảnh là số thứ tự, không phải tên tệp vẽ)
    i53 = _mot(kit, MAN_MAU, lambda e, s: W.getk(e, 'WriteVar') == '$M53' and _kieu(e) == '1.5', 'công tắc $M53')
    cap = tuple(W.getk(s, 'Picture Name') for s in kit.el(MAN_MAU, i53)[1])
    p0 = kit.mat_anh('io-v7_0_116x56', 116, 56, _ve_io_v7(False), nen='card')
    p1 = kit.mat_anh('io-v7_1_116x56', 116, 56, _ve_io_v7(True), nen='card')
    n = 0
    for sid in map(str, W.screen_ids(kit.ini)):
        for i in range(kit.n(sid)):
            e, sts = kit.el(sid, i)
            if _kieu(e) != '1.5' or len(sts) != 2 or _hop(e)[2:] != (116, 56):
                continue
            if tuple(W.getk(s, 'Picture Name') for s in sts) == cap:
                kit.dat_anh(sid, i, p0, states=[0])
                kit.dat_anh(sid, i, p1, states=[1])
                n += 1
    if n == 0:
        raise K.LoiKit('Z55: không thấy công tắc I / O nào mang ảnh io_0 / io_1 — tên ảnh đã đổi?')
    return n


def them_lua(kit):
    import ui_g4h as G4H
    kit.flush()
    a, b = G4H._khoi(kit.ini, 'LuaData')
    s = G4H.kiem_lua_khoi(bytes(kit.ini[a:b])).decode('utf-8')
    if 'cauHinh()' in s:
        return 0
    for cu, moi in (('        choLua()\n', '        choLua()\n        cauHinh()\n'),
                    ('\nlocal sCu = coTick', '\n' + LUA_CAU_HINH + '\nlocal sCu = coTick')):
        if s.count(cu) != 1:
            raise K.LoiKit('Z55 Lua: không khớp đúng một đoạn %r' % cu[:40])
        s = s.replace(cu, moi)
    kit.ini = kit.ini[:a] + G4H.lua_khoi(bytes(kit.ini[a:b]), s.encode('utf-8')) + kit.ini[b:]
    kit.flush()
    return s.count('\n')


def dung(kit):
    kit.flush()
    dem = {'man36': man_cau_hinh(kit)}
    dem['o_man9_x'] = o_mo_tu_man_9(kit)
    dem['dock'] = dong_theo_dock(kit)
    dem['macro_dong_ho'] = den_cai_dat(kit)
    dem['an_thiet_bi'] = an_theo_cau_hinh(kit)
    dem['khoa_num'] = khoa_nut_num(kit)
    dem['dai'] = dai_chua_cau_hinh(kit)
    dem['canh_bao'] = canh_bao(kit)
    dem['lua_dong'] = them_lua(kit)
    dem['cong_tac_io_v7'] = cong_tac_io_v7(kit)
    return dem


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    kit = K.Kit28(src=sys.argv[1], kiem_nguon=False)
    print(dung(kit))
    print(kit.save(sys.argv[2]))
