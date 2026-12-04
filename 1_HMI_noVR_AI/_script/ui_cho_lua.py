# -*- coding: utf-8 -*-
"""Z53 (12/10/2026) — ĐẾM NGƯỢC CHỜ LỬA trong viên lửa của ô 'Lệnh gas' (chủ máy: "bật lửa lên có đếm ngược chờ gas đánh lửa nha").

Board không gửi số giây còn lại -> Lua đếm theo đúng mốc firmware (Program.h STP_GAS, Preheat_PID.h WU_IGNITE, Config.h):
  - LÀM NÓNG TRỐNG (W40040 = $39 bật): board mở gas mồi, chờ tín hiệu lửa tối đa PH_IGNITE_TMO = 60 s (đầu đốt premix
    PH_IGNITE_TMO_PREMIX = 65 s); hụt -> tắt / mở lại gas (thử lại, đếm lại), 3 lần hụt -> mã 25.
  - RANG (START W40001 = $0 bật, đầu đốt THƯỜNG $M29 = 0): bước STP_GAS chờ lửa tối đa 60 s, quá -> cắt gas, mã 414.
    Đầu đốt premix khi rang: board KHÔNG chờ lửa -> không đếm.
  Bắt đầu đếm: sườn lên relay gas (W40002 = $1) lúc chưa có lửa (W40060 = $59), hoặc mã trạng thái (W40041 = $40) vừa chuyển sang
  54 'chờ tín hiệu lửa' khi relay đã bật sẵn. Dừng: có lửa / relay tắt. Mọi trường hợp còn lại (bấm gas tay lúc rảnh, rang với premix): chốt chung của firmware — gas mở mà 75 s không có lửa thì board
  TỰ ĐÓNG GAS (PC_Link.h pclSafety, PCL_FLAME_TMO_S = 75; đo bàn thử 12/10: hai mẻ treo vì công tắc lửa tắt) -> đếm 75.
Hiện: tấm 'Chờ lửa' (EN 'Igniting') + số giây đè lên viên lửa (313..391 × 567..589), ẩn / hiện theo $999.0, số ở $998.
Ô $998 / $999 trống (quét bản dựng 12/10)."""
import ui_kit_v28 as K

O_SO, O_CO = 998, 999
VIEN = (313, 567, 391, 589)
TMO, TMO_PREMIX = 60, 65            # Config.h PH_IGNITE_TMO / PH_IGNITE_TMO_PREMIX

LUA_CHO_LUA = '''-- 12/10 (Z53): dem nguoc cho lua (lam nong 60 / premix 65 s; rang dau dot thuong 60 s) -> $998 giay, $999 co
local clT0, clDai, clRelayCu, clSttCu, clDem, clLan = 0, 0, 0, 0, false, 1
local function choLua()
    local relay, coLua, stt = rd(1) % 2, rd(59) % 2, rd(40)
    local premix = (mem.static ~= nil) and (mem.static.Read(29) % 65536) or 0
    -- moi luc gas mo ma khong co lua: chot chung cua firmware dong gas sau 75 s (PC_Link_Map.h PCL_FLAME_TMO_S)
    local dai = 75
    if rd(39) % 2 == 1 then dai = (premix == 1) and 65 or 60
    elseif rd(0) % 2 == 1 and premix ~= 1 then dai = 60 end
    local len = (relay == 1 and clRelayCu == 0) or (stt == 54 and clSttCu ~= 54 and relay == 1)
    if len and coLua == 0 and dai > 0 and coTick then clDem = true; clT0 = sys.GetTick(); clDai = dai end
    clRelayCu, clSttCu = relay, stt
    if relay == 0 or coLua == 1 then clDem = false end
    if relay == 0 or rd(39) % 2 == 0 then clLan = 1 end
    local con = 0
    if clDem then
        con = clDai - math.floor(msTu(clT0) / 1000)
        if con <= 0 then
            -- lam nong: board tat / mo lai gas trong CUNG mot nhip (HMI khong thay relay nhay) -> tu dem lai, toi da 3 lan nhu board
            if rd(39) % 2 == 1 and clLan < 3 then clLan = clLan + 1; clT0 = sys.GetTick(); con = clDai
            else con = 0; clDem = false end
        end
    end
    wr(998, con)
    wr(999, (con > 0) and 1 or 0)
end
'''


O_MA_CU = '$943'
CHOT_CU = ['IF {Link2}1@W40041 >= 401', 'IF {Link2}1@W40041 <= 414', '$990 = {Link2}1@W40041', 'ENDIF', 'ENDIF',
           'IF {Link2}1@W40041 == 417', '$990 = {Link2}1@W40041', 'ENDIF']
MA_KHONG_CHOT = 409      # 06/11/2026 (chủ máy: "không có SD/USB thì HMI vẫn chạy bình thường, không báo lỗi"):
# 409 'SD card fault' nằm giữa dải 401…414 nên bị chốt vào $990 -> huy hiệu đỏ + 'CHỜ XÁC NHẬN' trên máy KHÔNG lắp thẻ nhớ,
# thợ phải bấm xác nhận mỗi lần bật máy. Thẻ SD hỏng chỉ mất chỗ lưu hồ sơ, không phải lỗi an toàn như cắt gas / kẹt cửa xả,
# nên hạ xuống mức thường: vẫn vào bảng cảnh báo và nhật ký (dòng 011 / 409 giữ nguyên), chỉ không chốt chờ xác nhận.
CHOT_MOI = ['IF {Link2}1@W40041 != %s' % O_MA_CU, '%s = {Link2}1@W40041' % O_MA_CU,
            'IF %s >= 401' % O_MA_CU, 'IF %s <= 414' % O_MA_CU, 'IF %s != %d' % (O_MA_CU, MA_KHONG_CHOT),
            '$990 = %s' % O_MA_CU, 'ENDIF', 'ENDIF', 'ENDIF',
            'IF %s == 417' % O_MA_CU, '$990 = %s' % O_MA_CU, 'ENDIF', 'ENDIF']


def chot_theo_suon(kit):
    """Z54 (12/10/2026, đo panel + board thật): macro đồng hồ chốt mã nghiêm trọng vào $990 theo MỨC — chừng nào W40041 còn là
    401..414 / 417 thì mỗi nhịp lại chốt. Board chỉ ghi W40041 khi có sự kiện MỚI, nên sau một lỗi (vd 414 cắt gas) mà máy đứng
    yên, bấm 'Xác nhận đã xem' xoá $990 xong là nhịp sau chốt lại: KHÔNG XÁC NHẬN ĐƯỢC, bảng lịch sử thêm một dòng 'CHỜ XÁC NHẬN'
    mỗi lần bấm. Nay chốt theo SƯỜN: chỉ chốt khi W40041 ĐỔI sang mã nghiêm trọng (nhớ mã cũ ở $943). Giữ từng byte các dòng khác
    của macro (G3.ghi_macro_giu_byte)."""
    import sys
    sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
    import t_alarm_macro as TM
    import ui_g3 as G3
    kit.flush()
    mb = TM._find_block(kit.ini, kind='ClockMacro')
    goc = list(TM.src_lines(mb['lines']))
    chu = [x.strip() for x in goc]
    if CHOT_MOI[0] in chu:
        return 0
    vt = [i for i in range(len(chu) - len(CHOT_CU) + 1) if chu[i:i + len(CHOT_CU)] == CHOT_CU]
    if len(vt) != 1:
        raise K.LoiKit('Z54: cần đúng 1 khối chốt mã theo mức trong macro đồng hồ, thấy %d' % len(vt))
    moi = goc[:vt[0]] + CHOT_MOI + goc[vt[0] + len(CHOT_CU):]
    if len(moi) > 512:
        raise K.LoiKit('Z54: macro đồng hồ %d dòng > 512' % len(moi))
    giu, dich = G3.ghi_macro_giu_byte(kit, 'ClockMacro', mb['lines'], moi)
    return {'dong': len(moi), 'giu': giu, 'dich_moi': dich}


def dung(kit):
    """Tấm chờ lửa trên 7 màn có thanh dưới (như viên lửa Z48)."""
    import theme_otl as TO
    import ui_dock as DK
    kit.flush()
    n = 0
    x0, y0, x1, y1 = VIEN
    for sid in DK.MAN_DOCK + ('26',):
        j = kit.op('copy_element', sid='2', index=kit.idx('2', '9'), to_screen=sid, x=x0, y=y0,
                   props={'Width': x1 - x0, 'Height': y1 - y0})['to']['index']
        kit.op('set_prop', sid=sid, index=j, props={'RoundRadius': 6, 'RoundRadiusLTVar': 6, 'RoundRadiusRTVar': 6,
                                                    'RoundRadiusLBVar': 6, 'RoundRadiusRBVar': 6, 'antialiasing': 1})
        mat = DK.so(TO.DA_400)
        kit.op('set_state', sid=sid, index=j, props=dict({k_: mat for k_ in K.FILLK}, FontColor=mat))
        kit.chen_khoa(sid, j, 'VisibleLink', 1)
        kit.chen_khoa(sid, j, 'VisibleVar', '$%d.0' % O_CO)
        kit.chen_khoa(sid, j, 'VisibleCondition', 0)
        chu = kit.them_den(sid, '$%d.0' % O_CO, chu0=('', ''), chu1=('Igniting', 'Chờ lửa'))
        kit.hop(sid, chu, (x0 + 3, y0, x0 + 52, y1))
        so = kit.them_so(sid, (x0 + 50, y0, x0 + 68, y1), '$%d' % O_SO, so_nguyen=2, so_le=0)
        s = kit.them_den(sid, '$%d.0' % O_CO, chu0=('', ''), chu1=('s', 's'))
        kit.hop(sid, s, (x0 + 67, y0, x1, y1))
        for i in (chu, so, s):
            for st in range(len(kit.el(sid, i)[1])):
                kit.op('set_state', sid=sid, index=i, state=st, props={'FontColor': DK.so(TO.CHU), 'FontBold': 1, 'FontSize0': 13,
                                                                       'FontSize1': 13, 'FontAlign': 33 if i == chu else 34})
        kit.chen_khoa(sid, so, 'VisibleLink', 1)
        kit.chen_khoa(sid, so, 'VisibleVar', '$%d.0' % O_CO)
        kit.chen_khoa(sid, so, 'VisibleCondition', 0)
        n += 1
    return n
