# -*- coding: utf-8 -*-
"""Z33 (10/10/2026, panel thật LO34) — MÀN PHÔNG dưới Cài đặt.
Panel thật ghép lớp màn phụ SAI: phần tử màn NỀN đổi trạng thái / ẩn hiện được vẽ ĐÈ lên màn phụ đang mở (HMIApp ghép đúng nên bài
mô phỏng không thấy). Đo được: công nhân mở Cài đặt -> cả màn thợ (ô kính, mức gas / gió / trống, dải 5 giai đoạn) đè lên Cài đặt.
Cách sửa: Cài đặt và các màn con (Tài khoản, Preheat, Parameters…) mở trên MÀN NỀN 'phông' 26 = dock của màn 2, vùng trên dock bỏ
trống (màn phụ 1024 × 514 che kín) -> dưới màn phụ không còn phần tử động nào để vẽ đè.
  · Nút Cài đặt ở dock các màn nền: IF $10 == 1 -> OPENSCREEN(26) rồi OPENSCREEN(1).
  · Nút Cài đặt ở phông: tắt Cài đặt ($10 = 0) -> đóng màn phụ như cũ + OPENSCREEN(2).
  · PIN tạm (macro đồng hồ mở màn Tài khoản 31, ui_tai_khoan.MACRO_DH): mở phông trước.
Nút 'Vận hành' trên các màn phụ vẫn Goto màn 2 như cũ."""
import sys

import ui_dock as DK
import ui_kit_v28 as K
from ui_kit_v28 import W

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_macro_compiler as MC  # noqa: E402
import t_alarm_macro as TM  # noqa: E402

MAN_PHONG = '26'
NUT_CAI_DAT = (8, 522, 86, 70)                     # ô 'Cài đặt' của dock (ui_dock)
Y_DOCK = 512


def _hop(el):
    return tuple(int(W.getk(el, k) or 0) for k in ('X', 'Y', 'Width', 'Height'))


def _macro(kit, sid, i, kind='AfterExecMacro'):
    ini = bytes(kit.ini)
    mb = TM._find_block(ini, sid, i, kind)
    return MC.decompile(ini[mb['body_a']:mb['body_a'] + mb['n']])


def _nut_cai_dat(kit, sid):
    kit.flush()
    ra = [i for i in range(kit.n(sid)) if W.getk(kit.el(sid, i)[0], 'Type') == '1'
          and W.getk(kit.el(sid, i)[0], 'WriteVar') == '$10' and _hop(kit.el(sid, i)[0]) == NUT_CAI_DAT]
    if len(ra) != 1:
        raise K.LoiKit('màn %s: nút Cài đặt của dock — thấy %d' % (sid, len(ra)))
    return ra[0]


def den_cai_dat(kit):
    """Z36 (10/10, ui-ux-pro-max nav-state-active): ô Cài đặt của dock sáng ở MỌI màn nhóm Cài đặt. Khối L47 chỉ đếm 1/5/9/24/25/30;
    Z21 vá màn 31 bằng gán '$940 = 1' SAU '$940 = $941' (gán 2 lần một nhịp — kiểu gây nhấp nháy trên panel thật) và thiếu màn
    làm nóng 14 + phông 26. Gom 31 / 14 / 26 vào $941 trước dòng chép, bỏ khối vá Z21."""
    kit.flush()
    ini = bytes(kit.ini)
    mb = TM._find_block(ini, None, None, 'ClockMacro')
    s = MC.decompile(ini[mb['body_a']:mb['body_a'] + mb['n']])
    cu = 'IF {Link2}1@W40022 == 30\n\t$941 = 1\nENDIF\n$940 = $941\n'
    if s.count(cu) != 1 or s.count(DK.MACRO) != 1:
        raise K.LoiKit('macro đồng hồ: khối đèn Cài đặt khác mẫu (%d / %d)' % (s.count(cu), s.count(DK.MACRO)))
    them = ''.join('IF {Link2}1@W40022 == %s\n\t$941 = 1\nENDIF\n' % m for m in ('31', '14', MAN_PHONG))
    s = s.replace(cu, cu.replace('$940 = $941\n', them + '$940 = $941\n')).replace(DK.MACRO, '')
    kit.ini, _ = TM.op_macro_write(kit.ini, s, kind='ClockMacro')
    kit.flush()
    return 3


def bo_24kg(kit):
    """Z36 (10/10, chủ máy 'đừng để lộ OTL-30… giao diện cho nhiều máy khác xài'): chữ ngưỡng hút liệu '24 kg' (LOADER_MIN_NETW
    riêng máy 30 kg) trên màn Cài đặt -> cách nói chung. Logic đèn (W40124) giữ nguyên."""
    kit.flush()
    moi = {('2', 0): ('Enough', 'Đủ'), ('2', 1): ('Low - refill', 'Thấp - cần bổ sung'),
           ('10', 0): ('Below minimum: series stops', 'Dưới mức tối thiểu: dừng chuỗi')}
    n = 0
    for i, (e, sts) in enumerate(W.elements_of(kit.ini, '1')):
        for k_, s in enumerate(sts):
            if '24 kg'.encode('utf-16-le') in bytes(s) or b'24 kg' in bytes(s):
                en, vi = moi[(W.getk(bytes(e), 'Type'), k_)]
                kit.text('1', i, en=en, vi=vi, state=k_)
                n += 1
    kit.flush()
    if n != 3:
        raise K.LoiKit('màn 1: thấy %d chữ "24 kg" (mong 3)' % n)
    return n


def dung(kit):
    kit.flush()
    if MAN_PHONG in map(str, W.screen_ids(kit.ini)):
        raise K.LoiKit('màn %s đã có — không dựng phông chồng' % MAN_PHONG)
    kit.op('clone_screen', sid='2', new_id=int(MAN_PHONG), name_en='Settings backdrop', name_vi='Phong cai dat')
    kit.flush()
    xoa = [i for i in range(kit.n(MAN_PHONG)) if _hop(kit.el(MAN_PHONG, i)[0])[1] + _hop(kit.el(MAN_PHONG, i)[0])[3] <= Y_DOCK]
    for i in sorted(xoa, reverse=True):
        kit.op('delete_element', sid=MAN_PHONG, index=i)
    kit.flush()
    con = [_hop(kit.el(MAN_PHONG, i)[0]) for i in range(kit.n(MAN_PHONG))]
    tren = [h for h in con if h[1] < Y_DOCK]
    if tren:
        raise K.LoiKit('phông %s còn phần tử thò lên trên dock: %r' % (MAN_PHONG, tren[:5]))
    sua = 0
    for sid in DK.MAN_DOCK + (MAN_PHONG,):
        i = _nut_cai_dat(kit, sid)
        cu = _macro(kit, sid, i)
        if sid == MAN_PHONG:
            moi = cu.replace('\t$10 = 0\nENDIF', '\t$10 = 0\n\tOPENSCREEN(2)\nENDIF', 1)
        else:
            moi = cu.replace('IF $10 == 1\n\tOPENSCREEN(1)', 'IF $10 == 1\n\tOPENSCREEN(%s)\n\tOPENSCREEN(1)' % MAN_PHONG, 1)
        if moi == cu:
            raise K.LoiKit('màn %s: macro nút Cài đặt khác mẫu:\n%s' % (sid, cu))
        kit.flush()
        kit.ini, _ = TM.op_macro_write(kit.ini, moi, sid=sid, index=i, kind='AfterExecMacro')
        sua += 1
    # Đang ở Cài đặt (trên phông) bấm Hồ sơ / Cảnh báo của dock -> sang màn nền khác, Cài đặt đóng theo; trả cờ $10 = 0 để lần
    # bấm Cài đặt sau mở ngay (không thì cờ kẹt 1 -> phải bấm 2 lần, như lỗi Z32 sau đăng xuất)
    roi = 0
    kit.flush()
    for i in range(kit.n(MAN_PHONG)):
        el = kit.el(MAN_PHONG, i)[0]
        if W.getk(el, 'Type') == '1' and _hop(el) in ((108, 522, 86, 70), (208, 522, 86, 70)) and W.getk(el, 'GoToScreenID'):
            if (W.getk(el, 'AfterExecMacroLen') or '0') != '0':
                raise K.LoiKit('phông: ô điều hướng %r đã có macro' % (_hop(el),))
            kit.ini, _ = TM.op_macro_write(kit.ini, '$10 = 0', sid=MAN_PHONG, index=i, kind='AfterExecMacro')
            kit.flush()
            roi += 1
    if roi != 2:
        raise K.LoiKit('phông: thấy %d ô Hồ sơ / Cảnh báo (mong 2)' % roi)
    return {'man_phong': MAN_PHONG, 'xoa': len(xoa), 'con': len(con), 'nut_cai_dat': sua, 'o_roi_cai_dat': roi,
            'den_cai_dat_them_man': den_cai_dat(kit), 'bo_24kg': bo_24kg(kit)}
