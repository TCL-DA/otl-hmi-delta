# -*- coding: utf-8 -*-
"""AP4 đợt C của HMI OTL-30A v28 — lệnh L39 (ĐNTĐ-65) + L40 ("làm tiếp đi"). Dùng chung cho bản dựng và bài thử.

Nút "Xác nhận đã xem" (R-ALM-05): v26 không có nút ĐẶT GIÁ TRỊ (1.7) -> nhập từ ví dụ Delta 'Alarm function - EN.dpa' màn 8
phần tử 26 (thu-nghiem/AP4/thi_nghiem_nut_17.py: chạm ghi $990 = 0 trên HMIApp, 8/8). File ví dụ chỉ một ngôn ngữ: State thiếu
khối ngôn ngữ 1 (FontSize1, FontRatio1, FontName1, wTextLen1) và khối tô nền FgFill* -> bo_sung_state() chèn ĐÚNG chỗ Delta lưu
(chép cấu trúc State của một nút v26), không nối cuối khối (bài học A1: khoá nối sau PictureAlign làm DIAScreen sập).
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

AF = 'C:/ProgramData/Delta Industrial Automation/DIAStudio/DIAScreen 1.8/ScrEditApp/Example/1/Alarm function/Alarm function - EN.dpa'
NUT17 = (AF, '8', 26)                                       # (file, màn, chỉ số) của nút 1.7 mẫu
MAU_ST = ('2', 92)                                          # State của nút 1.10 v26 màn 2 phần tử 92: mẫu bố cục khoá State hai ngôn ngữ


class LoiNut(Exception):
    pass


def _doan(st, tu, toi):
    """Đoạn bytes của State từ khoá 'tu' (gồm CRLF đứng trước) tới ngay trước khoá 'toi'."""
    a = st.find(b'\r\n' + tu + b'=')
    b = st.find(b'\r\n' + toi + b'=', a + 2)
    if a < 0 or b < 0:
        raise LoiNut('State mẫu thiếu %s…%s' % (tu, toi))
    return st[a:b]


def mau_state(ini_nguon):
    """Hai đoạn chép từ State nút v26: (khối ngôn ngữ 1, khối tô nền)."""
    st = bytes(W.elements_of(ini_nguon, MAU_ST[0])[MAU_ST[1]][1][0])
    return _doan(st, b'FontSize1', b'FontAlign'), _doan(st, b'FgFillType', b'UsePictureCoord')


def bo_sung_state(st, mau):
    """State của nút nhập (một ngôn ngữ) -> State đủ hai ngôn ngữ + khối tô nền, cùng thứ tự khoá như v26.
    Khối ngôn ngữ 1 lấy cỡ / tỉ lệ / font của ngôn ngữ 0 (chữ để trống, đặt sau bằng set_text)."""
    st = bytes(st)
    ngu1, to_nen = mau
    if b'\r\nwTextLen1=' not in st:
        ngu1 = W.setk(ngu1 + b'\r\n', 'FontSize1', W.getk(st, 'FontSize0'))
        ngu1 = W.setk(ngu1, 'FontRatio1', W.getk(st, 'FontRatio0'))
        ngu1 = W.setk(ngu1, 'FontName1', W.getk(st, 'FontName0'))
        ngu1 = W.setstr(ngu1, 'wTextLen1', '')[:-2]         # bỏ CRLF tạm thêm ở trên: đoạn chèn kết thúc trước '\r\nFontAlign='
        i = st.find(b'\r\nFontAlign=')
        if i < 0:
            raise LoiNut('State nhập không có FontAlign')
        st = st[:i] + ngu1 + st[i:]
    if b'\r\nFgFillType=' not in st:
        i = st.find(b'\r\nUsePictureCoord=')
        if i < 0:
            raise LoiNut('State nhập không có UsePictureCoord')
        st = st[:i] + to_nen + st[i:]
    return st


def xoa_than_macro(el):
    """Nút mẫu mang macro sau-khi-bấm chỉ có chú thích ('#DELAY(5000)', '#$6 = 50') -> để rỗng như macro trống của v26."""
    el = bytes(el)
    for k in (b'BeforeExecMacroLen', b'AfterExecMacroLen'):
        m = re.search(rb'(?<=\r\n)' + k + rb'=(\d+)\r\n', el)
        if m and int(m.group(1)):
            el = el[:m.start()] + k + b'=0\r\n' + el[m.end() + int(m.group(1)):]
    return el


def nhap_nut17(ini, sid, hop, ghi, gia_tri, en, vi, ini_nguon):
    """Nhập nút đặt giá trị 1.7 vào màn sid tại hop (x, y, w, h), ghi 'ghi' = gia_tri, chữ hai ngôn ngữ. Trả (ini, chỉ số)."""
    import t_anh as TA                                       # nạp sau ui_kit (đường dẫn mcp-dpa)
    ini, r = TA.op_el_import(ini, sid, NUT17[0], NUT17[1], NUT17[2], x=hop[0], y=hop[1], w=hop[2], h=hop[3])
    i = r['new_index']
    mau = mau_state(ini_nguon)
    items = [(xoa_than_macro(el), [bo_sung_state(s, mau) for s in sts]) if n == i else (bytes(el), [bytes(s) for s in sts])
             for n, (el, sts) in enumerate(W.elements_of(ini, sid))]
    ini = W._rebuild_screen(ini, sid, items)
    ini, _ = W._op_set_prop(ini, sid, i, {'WriteVar': ghi, 'SetValue': gia_tri})
    ini, _ = W._op_set_text(ini, sid, i, en=en, vi=vi, state=0)
    return ini, i


# ================================================================== ĐỢT C (L41) — màn 10 / 21 nhật ký rang, màn 23 / 22 cảnh báo
#   python ui_g4c.py dung     # v26 -> AP3 -> đợt A -> B -> C -> OTL-30A-AI-<MMDD>-v28-AP4C.dpa + tệp bằng chứng C-TT-01 + bộ gác
#   python ui_g4c.py gac
# Quyết định L39 (ĐNTĐ-65): 9.x / 11.x không có khoá ẩn/hiện (PH-104) -> mỗi tab là MỘT MÀN, chuyển tab bằng bản sao nút Exit 5:24
# (C-TAB-01); tab đang mở là khối + chữ tĩnh. Màn 10 = Bảng số (9.2 v26), 21 = Đồ thị (bản sao 9.1 màn 2, cùng bộ đệm 1). Màn 23 =
# Cảnh báo (mockup 06: 11.2 đang có + 11.1 lịch sử + thẻ xác nhận R-ALM-05), 22 = Thao tác (9.5 v26 chép theo màn).
import ui_parts_v28 as P  # noqa: E402
import ui_guard2 as G  # noqa: E402
import ui_g3 as G3  # noqa: E402
import ui_g4 as G4  # noqa: E402
import ui_g4b as G4B  # noqa: E402

L = K.L
LK = '{Link2}1@'
MAN_C = ('10', '21', '23', '22')
MAN_PHU_C = G4B.MAN_PHU + ('21',)                                # màn phụ mới 21 (NAV-02 mở rộng, L41)
TAB_NK = ((444, 8, 532, 78), (546, 8, 634, 78))                  # Bảng số · Đồ thị (khe 14 tới "Trước" 648)
HOP_NK = (8, 86, 1016, 508)                                      # thẻ bảng / đồ thị nhật ký (mockup C1)
O_CHOT = '$990'
BC_TT = K.HS + '/thu-nghiem/AP4/C-TT-01_9.5.json'               # bằng chứng chuyển 9.5 (C-TT-01)
MACRO_CHOT = '''#v28 AP4 (R-ALM-05, ALM-05m; L45): chot MA LOI 401...414 va 417 vao $990 toi khi nguoi van hanh bam Xac nhan ($990 = 0)
IF {Link2}1@W40041 >= 401
	IF {Link2}1@W40041 <= 414
		$990 = {Link2}1@W40041
	ENDIF
ENDIF
IF {Link2}1@W40041 == 417
	$990 = {Link2}1@W40041
ENDIF
'''


def macro_dong_mp_c(a):
    """Như ui_g4b.macro_dong_mp nhưng đóng thêm màn phụ 21 (không sửa ui_g4b: bản AP4B dựng lại phải ra đúng mã băm cũ)."""
    import ui_macro28 as MC
    k = a.k
    them = [G4.DONG_MP % s for s in MAN_PHU_C]
    for pid, goc in [(p_, p_) for p_ in G4.NAV_MP] + [(str(a.d.pid_canh_bao), '87')]:
        cu = [x for x in MC.chu(a.A['el'][('2', goc)]['mac'].get('BeforeExecMacroLen') or []) if x.strip()]
        k.op('macro_write', code='\n'.join(cu + them) + '\n', kind='BeforeExecMacro', sid='2', index=a.ix('2', pid))
    a.viec.append('NAV-02 (L41): Before Execute của 2:75, 2:87, bản sao Cảnh báo đóng %d màn phụ (thêm 21)' % len(them))


def nut_tab(a, sid, hop, goto, en, vi):
    """Tab chưa mở = bản sao nút Exit 5:24 chỉ khác đích (C-TAB-01)."""
    k = a.k
    i = k.op('copy_element', sid='5', index=a.ix('5', '24'), to_screen=sid, x=hop[0], y=hop[1], props={'GoToScreenID': goto})['to']['index']
    P.o_tab(k, sid, i, hop, en, vi)
    return i


def tab_mo(a, sid, hop, en, vi):
    """Tab đang mở: khối nền header + chữ tĩnh trắng đậm (không phải nút — chạm không làm gì)."""
    k = a.k
    a.nen[sid].append(k.pid(sid, k.khoi(sid, hop, 'header', None, K.BO['nut'], vai='tab-mo')))
    P.chu(k, sid, (hop[0] + 4, hop[1] + 2, hop[2] - 4, hop[3] - 2), en, vi, 'nhan-dam', 'on-header', 'c', nen='header')


def hang_tab(a, sid, tabs, mo):
    for j, (hop, goto, en, vi) in enumerate(tabs):
        (tab_mo(a, sid, hop, en, vi) if j == mo else nut_tab(a, sid, hop, goto, en, vi))


# ------------------------------------------------------------------ màn 10 / 21 — nhật ký rang
def dau_nhat_ky(a, sid, mo, the=True):
    k = a.k
    G4.man_phu(a, sid)
    G4B.nut_exit(a, sid, L['ve'], 2, 've-van-hanh', 'Operate', 'Vận hành')
    i = a.ix(sid, '2')                                             # nút quay lại của v26 (10:2 / bản chép 21:2): đích 5 -> 9 (C-NK-01)
    k.op('set_prop', sid=sid, index=i, props={'GoToScreenID': 9})
    P.o_dieu_huong(k, sid, i, L['trang-sau'], 'trang-truoc', 'Back', 'Trước')
    P.chu(k, sid, (106, 8, TAB_NK[0][0] - 14, 78), 'Roast log', 'Nhật ký rang', 'tieu-de', 'ink', 'l', nen='page', mot_dong=True)
    hang_tab(a, sid, ((TAB_NK[0], 10, 'Table', 'Bảng số'), (TAB_NK[1], 21, 'Chart', 'Đồ thị')), mo)
    G4B.dai_trang_thai(a, sid)
    if the:
        a.nen[sid].append(P.the(k, sid, HOP_NK))


def man_10(a):
    k, s = a.k, '10'
    dau_nhat_ky(a, s, 0)
    k.hop(s, a.ix(s, '1'), (HOP_NK[0] + 4, HOP_NK[1] + 4, HOP_NK[2] - 4, HOP_NK[3] - 4))   # bảng 9.2 v26 (9 cột, bộ đệm 1)


def man_21(a):
    """Màn 21 = bản chép màn 10 (C-MAN-01, chép TRƯỚC khi sửa 10). Bỏ bảng 9.2 + trang trí chép theo; đồ thị = bản sao 9.1 màn 2
    (2:77) trả các khoá con trỏ CUR-01 về như v26 (C-DT-01)."""
    k, s = a.k, '21'
    for p_ in ('1', '3', '4'):
        k.op('delete_element', sid=s, index=a.ix(s, p_))
    dau_nhat_ky(a, s, 1, the=False)
    i = k.op('copy_element', sid='2', index=a.ix('2', '77'), to_screen=s, x=HOP_NK[0], y=HOP_NK[1],
             props={'EnableAnchorLine': 0, 'ValueCopyAddr1': 'None', 'ValueCopyAddr4': 'None', 'ValueCopyAddr5': 'None',
                    'ValueCopyAddr6': 'None'})['to']['index']
    a.nen[s] += P.do_thi(k, s, i, hop=HOP_NK)                       # thẻ nền do do_thi dựng (chú giải gọi SAU: nằm trên đồ thị)
    # chú giải căn PHẢI như màn 2 (ui_g3.do_thi): đặt sát trái thì vạch chú giải đè lên vạch chia trục Y (soi ảnh L41)
    muc = [('BT', 'BT', 'ch-bt', 3), ('ET', 'ET', 'ch-et', 3), ('RoR', 'RoR', 'ch-ror', 1), ('Gas %', 'Gas %', 'ch-gas', 1.5)]
    rong = sum(26 + int(math.ceil(max(k.rong(m_[0], 16, 0, True), k.rong(m_[1], 16, 0, True)))) + 2 for m_ in muc) + 16 * (len(muc) - 1)
    P.chu_giai(k, s, HOP_NK[2] - 40 - rong, HOP_NK[1] + 46, muc)


# ------------------------------------------------------------------ màn 23 / 22 — cảnh báo, thao tác
TAB_CB = ('Alarms', 'Cảnh báo'), ('Batch data', 'Số liệu mẻ'), ('Operations', 'Thao tác')


def dau_canh_bao(a, sid, mo):
    k = a.k
    P.man_chinh(k, sid)
    P.o_dieu_huong(k, sid, a.ix(sid, '2'), L['ve'], 've-van-hanh', 'Operate', 'Vận hành')   # 23:2 / 22:2 của v26: về màn 2
    P.chu(k, sid, (106, 8, L['cb.tab'][0][0] - 14, 78), 'Alarms', 'Cảnh báo', 'tieu-de', 'ink', 'l', nen='page', mot_dong=True)
    hang_tab(a, sid, [(h, g, e, v) for h, g, (e, v) in zip(L['cb.tab'], (23, 10, 22), TAB_CB)], mo)
    G4B.dai_trang_thai(a, sid)
    G4B.thanh_duoi_ban_sao(a, sid, 2)


def mau_bang(k, sid, idx):
    """Bảng cảnh báo 11.x nền thẻ trắng như mockup 06 (11.1 của v26 tô xám #DCDCDC nền + mọi hàng). Chỉ khoá màu (chỉ-hiển-thị);
    giữ màu hàng đang có / đã xác nhận của Delta."""
    c, l = K.mau('card'), K.mau('line-card')
    k.op('set_prop', sid=sid, index=idx, props={'RowColor': c, 'RowAlternateColor': c, 'RowSelectColor': c, 'GridColor': l, 'BorderColor': l})
    st = {'BgColor': c, 'FgColor': l}
    if W.getk(bytes(W.elements_of(k.ini, sid)[idx][1][0]), 'BgFillType') is not None:
        st.update({'BgFillColor': c, 'RowInterlaceFillColor': c, 'RowFillColor': c, 'RowSelecteFillColor': c})
    k.op('set_state', sid=sid, index=idx, props=st)


COT_VI = {2: 'Thời điểm', 3: 'Nội dung'}                       # L42: tiêu đề cột tiếng Việt (v26 / ví dụ Delta để tiếng Anh — PH-105)


def cot_bang(k, sid, idx, props=None):
    """L42: tiêu đề cột ngôn ngữ 1 (tiếng Việt) cho bảng cảnh báo 11.x + khoá cột (ĐNTĐ-66). Bảng nhập từ ví dụ Delta chỉ có
    TitleTextLen<n>-000 -> chèn khoá -001 NGAY SAU khoá -000 cùng cột (thứ tự khoá như 11.1 v26), rồi đặt chữ."""
    k.flush()
    items = []
    for n, (el, sts) in enumerate(W.elements_of(k.ini, sid)):
        el = bytes(el)
        if n == idx:
            for c in sorted(COT_VI):
                if b'\r\nTitleTextLen%d-001=' % c not in el:
                    i = el.index(b'\r\nTitleTextLen%d-000=' % c)
                    j = min(x for x in (el.find(b'\r\nEnableCol%d=' % (c + 1), i), el.find(b'\r\nMaxItemCount=', i)) if x > 0)
                    el = el[:j] + el[i:j].replace(b'-000=', b'-001=', 1) + el[j:]
                el = W.setstr(el, 'TitleTextLen%d-001' % c, COT_VI[c])
        items.append((el, [bytes(s) for s in sts]))
    k.ini = W._rebuild_screen(k.ini, sid, items)
    if props:
        k.op('set_prop', sid=sid, index=idx, props=props)


def the_bang(a, sid, hop, en, vi):
    k = a.k
    a.nen[sid].append(P.the(k, sid, hop))
    P.chu(k, sid, (hop[0] + 12, hop[1] + 4, hop[2] - 12, hop[1] + 30), en, vi, 'nut', 'ink', 'l', mot_dong=True)
    return (hop[0] + 6, hop[1] + 34, hop[2] - 6, hop[3] - 6)


def man_23(a, ini_nguon):
    import t_anh as TA
    k, s = a.k, '23'
    dau_canh_bao(a, s, 0)
    h = the_bang(a, s, L['cb.dang-co'], 'Active', 'Đang có')
    k.flush()
    k.ini, r = TA.op_el_import(k.ini, s, AF, '8', 22, x=h[0], y=h[1], w=h[2] - h[0], h=h[3] - h[1])     # 11.2 (C-CB-02, như T-ALM2)
    k.ghi_vai(s, r['new_index'], 'bang-canh-bao')
    mau_bang(k, s, r['new_index'])
    # ĐNTĐ-66 (L42): bỏ cột STT, giờ HH:MM (11.2 trên HMIApp luôn hiện cả ngày — ShowDate không tác dụng, cot112/to.png) -> cột Nội dung rộng thêm
    cot_bang(k, s, r['new_index'], {'EnableCol1': 0, 'TimeFmt': 1, 'ColWidth2': 150})
    h = the_bang(a, s, L['cb.lich-su'], 'History', 'Lịch sử')
    i = k.op('copy_element', sid='1', index=a.ix('1', '32'), to_screen=s, x=h[0], y=h[1])['to']['index']   # 11.1 (C-CB-01)
    k.hop(s, i, h)
    k.ghi_vai(s, i, 'bang-canh-bao')
    k.flush()
    mau_bang(k, s, i)
    cot_bang(k, s, i, {'DateFmt': 1})                              # L43 (PH-107): ngày DD/MM/YYYY (v26 DateFmt 0 = MM/DD/YYYY)
    # ---- thẻ xác nhận cảnh báo nghiêm trọng (R-ALM-05)
    c, x = L['cb.xac-nhan-the'], L['cb.xac-nhan']
    a.nen[s].append(P.the(k, s, c))
    P.chu(k, s, (c[0] + 12, c[1] + 6, c[2] - 12, c[1] + 32), 'Critical alarm', 'Cảnh báo nghiêm trọng', 'nut', 'state-fault', 'l', mot_dong=True)
    P.chu(k, s, (c[0] + 12, c[1] + 34, c[2] - 70, c[1] + 58), 'Awaiting ack. · code', 'Chờ xác nhận · mã', 'nhan-dam', 'ink', 'l', mot_dong=True)
    k.them_so(s, (c[2] - 68, c[1] + 32, c[2] - 12, c[1] + 60), O_CHOT, 'nut', 'state-fault', 'r', so_nguyen=3, so_le=0)
    P.chu(k, s, (c[0] + 12, c[1] + 62, c[2] - 12, c[1] + 106), 'Stays on screen until\r\nAcknowledge is pressed.',
          'Đứng trên màn tới khi\r\nbấm Xác nhận đã xem.', 'nhan', 'ink', 'l')
    k.flush()
    k.ini, i = nhap_nut17(k.ini, s, (x[0], x[1], x[2] - x[0], x[3] - x[1]), O_CHOT, 0, 'Acknowledge', 'Xác nhận đã xem', ini_nguon)
    P.nut_xac_nhan_canh_bao(k, s, i, x)
    # 9.5 sang màn 22 (C-TT-01) — xoá SAU CÙNG: xoá trước thì phần tử thêm sau được cấp lại nPartsID 1 (bộ gác thấy 23:1 "bị đổi")
    k.op('delete_element', sid=s, index=a.ix(s, '1'))


def man_22(a):
    k, s = a.k, '22'
    dau_canh_bao(a, s, 2)
    h = the_bang(a, s, (8, 92, 1016, 508), 'Operation log', 'Nhật ký thao tác')
    k.hop(s, a.ix(s, '1'), h)                                      # 9.5 v26 chép theo màn (C-MAN-02)


# ------------------------------------------------------------------ cảnh báo chốt (ALM-05d, ALM-05m)
def dong_chot(ini_nguon):
    """12 dòng mới 276…287 = bản sao dòng 264…275 (mã 401…412 kích theo W40041), AlarmVar = $990, chữ mang mã + "chờ xác nhận"."""
    a, b = W._sec(ini_nguon, 'Alarm')
    blk = bytes(ini_nguon[a:b])
    out = []
    for j, so in enumerate(range(264, 276)):
        moi = 276 + j
        i = blk.index(b'\r\nAlarmEnable%03d=' % so)
        e = blk.find(b'\r\nAlarmEnable%03d=' % (so + 1), i + 2)
        d = blk[i:e if e > 0 else len(blk)].rstrip(b'\r\n')
        d = re.sub(rb'(\r\n(?:Alarm[A-Za-z]+|wMessageLen))%03d' % so, rb'\g<1>%03d' % moi, d)
        d = W.setk(d, 'AlarmVar%03d' % moi, O_CHOT)
        for lg, chen in (('000', 'AWAITING ACK'), ('001', 'CHỜ XÁC NHẬN')):
            cu = W.getstr(d, 'wMessageLen%03d-%s' % (moi, lg))
            ma, _g_, con = cu.partition(' - ')
            d = W.setstr(d, 'wMessageLen%03d-%s' % (moi, lg), '%s - %s - %s' % (ma, chen, con))
        out.append(d)
    return out


def noi_canh_bao(k, ini_nguon):
    k.flush()
    a, b = W._sec(k.ini, 'Alarm')
    blk = bytes(k.ini[a:b])
    duoi = blk[len(blk.rstrip(b'\r\n')):]
    k.ini = k.ini[:a] + blk.rstrip(b'\r\n') + b''.join(dong_chot(ini_nguon)) + duoi + k.ini[b:]


def dot_c(d, a):
    k = a.k
    ini_nguon = W.decode(K.SRC)[1]
    # màn mới chép TRƯỚC khi sửa màn mẫu (them_man so với màn mẫu ở nguồn)
    k.op('clone_screen', sid='10', new_id=21, name_en='History chart', name_vi='History chart')
    k.op('clone_screen', sid='23', new_id=22, name_en='Operation log', name_vi='Operation log')
    man_10(a)
    man_21(a)
    man_23(a, ini_nguon)
    man_22(a)
    noi_canh_bao(k, ini_nguon)
    n = G3.noi_cuoi_macro(k, 'ClockMacro', MACRO_CHOT)
    a.viec.append('ALM-05d: 12 dòng chốt 276…287 (mã 401…412, $990); ALM-05m: nối cuối macro đồng hồ %d dòng' % n)


def chuoi_c(d):
    """Hàm them() cho ui_g3.dung: đợt A (ui_g4) -> B (ui_g4b) -> C."""
    G4.dot_a(d)
    man = list(G4B.MAN_DOT['B']) + list(MAN_C)
    a = G4B.A4b(d, man)
    macro_dong_mp_c(a)
    G4B.dot_b(d, a)
    dot_c(d, a)
    G4B.xoa_trang_tri(a, man)
    d.a4b = a
    d.viec += a.viec


def bang_chung_tt(out):
    """C-TT-01: 9.5 của màn 23 v26 còn nguyên ở màn 22 của bản dựng (cùng vân tay chức năng) + màn 23 có nút tab tới 22."""
    A, _ = G.chup(K.SRC)
    B, _ = G.chup(out)
    va = A['el'][('23', '1')]
    vb = B['el'].get(('22', '1'))
    khac = G._khac_nhau(va, vb) if vb else ['22:1 không có']
    # R0-6 (08/10): DateFmt chỉ là cách hiện ngày; giá trị mới do mục R0-NGAY-22 của danh sách cho phép kiểm -> không tính ở đây
    khac = [x for x in khac if not str(x).startswith('DateFmt:')]
    tab = [p for (s, p), v in B['el'].items() if s == '23' and G._g(v, 'GoToScreenID') == '22']
    dat = vb is not None and G._g(vb, 'Type') == '9' and G._g(vb, 'SubType') == '5' and not khac and bool(tab)
    import hashlib
    bc = {'ma': 'C-TT-01', 'ket_qua': 'DAT' if dat else 'LOI', 'nguon_sha256_16': A['sha'],
          'ban': '%s %s' % (os.path.basename(out), hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16]),
          'cach_do': 'ui_guard2.chup: van tay chuc nang 23:1 (v26) so voi 22:1 (ban dung) bang _khac_nhau; tim nut tren man 23 co GoToScreenID = 22',
          'so_do': {'khac_nhau': [str(x) for x in khac][:6], 'nut_tab_23_toi_22': ['23:%s' % p for p in tab]}}
    json.dump(bc, open(BC_TT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('  bằng chứng C-TT-01: %s %s' % (bc['ket_qua'], bc['so_do']))
    return dat


def dung_c():
    os.makedirs(G4B.RA, exist_ok=True)
    o, h = G3.dung(out=G4B.out_cua('C'), them=chuoi_c, ra_json=G4B.RA + '/dung_AP4C.json')
    print('  ra %s %s' % (os.path.basename(o), h))
    bang_chung_tt(o)
    return o, h


def gac_c(phat_hanh=False):
    G4B.MAN_DOT.setdefault('C', MAN_C)
    return G4B.gac('C', phat_hanh=phat_hanh)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    if lenh == 'dung':
        dung_c()
        gac_c()
    elif lenh == 'gac':
        gac_c()
