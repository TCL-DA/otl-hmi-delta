# -*- coding: utf-8 -*-
"""Gói R0 "Khoá Cơ Bản" của HMI OTL-30A v28 (08/10/2026) — nối sau đợt I (AP4I). Kế hoạch tài khoản Rev 15
(113_HMI/…/bao-cao/DE-XUAT_quan-ly-tai-khoan_chuan-EU.md), chủ máy: "làm phần quản lý trước", "bắt đầu sửa đi".
  R0-1 (T-ACC-15, ACC-03) bảng Modbus TCP 502 chỉ còn vùng web 6081 cần — $300×100, $500×16, $600×28 ($627 khoá web),
       $M32×1 — mạng KHÔNG ghi được $M (thông số board), $0.., coil. Bảng nối tiếp cho board (Modbus_COM_Server) giữ nguyên.
       Đo HMIApp: thi_nghiem_acc15_vung_tcp.py (DataMode 3 tắt cả dòng -> mọi dòng DataMode 4).
  R0-2 (W-4, ACC-38) nút "Lock" màn 9 (chuyển màn đăng nhập 15) -> nút KHOÁ WEB: nút nhiều trạng thái ghi word $M1500
       (vùng $M giữ khi mất điện, ngoài vùng board đọc $M1..$M68, ngoài vùng hồ sơ $M100..$M999 + đệm $M1000..$M1029 — $M1020 đo bị BMOV/FILL đè, thi_nghiem_r0c —, ngoài bảng TCP hẹp -> chỉ bấm được tại máy hoặc qua
       màn panel trên web; web không bấm được khi đang khoá vì cầu VNC bỏ thao tác). Mặt trắng viền xám icon đen = web
       được điều khiển; viền đỏ 3 px + icon đỏ = web chỉ xem; nhãn dưới icon là đèn đọc $M1500 ('Web' / 'Locked', chữ đỏ
       trên nền trắng cho đủ tương phản). Màn khoá 15 giữ nguyên (không còn nút tới).
  (Chữ báo 'Web locked' trên màn 2 đã thử và BỎ: mọi chỗ trống của màn 2 nằm trong dải 40 px quanh đồ thị — ĐNTĐ-09.
   Trạng thái hiện trên chính nút màn 9 và trên web; báo "đang điều khiển từ xa" tại máy là W-5, gói R1.)
  R0-4 (W-4) macro đồng hồ: $627 = $M1500 -> web 6081 đọc qua Modbus TCP mỗi 0,5 s (web KHÔNG BAO GIỜ ghi ô này).
    python ui_r0.py dung     # A -> … -> I -> R0 -> OTL-30A-AI-<MMDD>-v28-R0.dpa + bộ gác
    python ui_r0.py gac
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_g3 as G3  # noqa: E402
import ui_g4b as G4B  # noqa: E402
import ui_g4c as G4C  # noqa: E402
import ui_g4e as G4E  # noqa: E402
import ui_g4f as G4F  # noqa: E402
import ui_g4h as G4H  # noqa: E402
import ui_g4i as G4I  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
from ui_kit_v28 import W, BO  # noqa: E402

GOI = 'R0'
KHOA_WEB = '$M1500'                  # word, 0 = web được điều khiển, 1 = web chỉ xem
O_WEB = '$627'
#        DataMode  StartAddr  Length  MemAddr      (dòng 1..4 của [Modbus_TCP_Server], thay nguyên bảng cũ 4 dòng)
BANG_TCP = [(4, 301, 100, '$300'),
            (4, 501, 16, '$500'),
            (4, 601, 28, '$600'),
            (4, 2033, 1, '$M32')]
PT_LOCK, PT_NHAN_LOCK, PT_MAU_NUT = '31', '36', '24'      # màn 9: nút Lock (goto 15), chữ 'Lock', nút gạt khay $M53 làm khuôn
HOP_NUT = (648, 8, 718, 78)
HOP_NHAN = (650, 51, 716, 71)
PT_MOI = (900, 901)                  # nPartsID nút + nhãn mới: không trùng mã nào của v26 (bộ gác so theo mã của nguồn)


def out_r0():
    return '%s/OTL-30A-AI-%s-v28-R0.dpa' % (G3.GOC, time.strftime('%m%d'))


MACRO_R0 = '''#R0 (W-4): chep Khoa web $M1500 (giu khi mat dien) sang $627 cho web 6081 doc qua Modbus TCP
$627 = $M1500
'''


def bang_tcp(k):
    k.flush()
    a, b = W._sec(k.ini, 'Modbus_TCP_Server')
    sec = k.ini[a:b]
    for i, (kieu, st, n, mem) in enumerate(BANG_TCP, 1):
        s = '%03d' % i
        if W.getk(sec, 'DataMode' + s) == '':
            raise SystemExit('bảng Modbus TCP không có dòng %s' % s)
        for khoa, v in (('DataMode', kieu), ('StartAddr', st), ('Length', n), ('MemAddr', mem)):
            sec = W.setk(sec, khoa + s, v)
    if W.getk(sec, 'DataMode%03d' % (len(BANG_TCP) + 1)) not in ('', '255'):     # dòng 5..16 của AP4I = 255 (tắt)
        raise SystemExit('bảng Modbus TCP có hơn %d dòng đang bật — xét lại' % len(BANG_TCP))
    k.ini = k.ini[:a] + sec + k.ini[b:]


def _icon_do(d, S, x, y):
    """Icon khoá 28 tô màu state-fault (bộ icon AP1 chỉ có mực / trắng): giữ kênh alpha của bản 'muc', thay màu."""
    from PIL import Image
    ic = Image.open('%s/icons/khoa_28_muc.png' % K.TK).convert('RGBA').resize((28 * S, 28 * S), Image.LANCZOS)
    from PIL import ImageColor
    m = K.mau('state-fault')
    do = Image.new('RGBA', ic.size, (ImageColor.getrgb(m) if isinstance(m, str) else tuple(m)[:3]) + (255,))
    do.putalpha(ic.getchannel('A'))
    d._image.paste(do, (int(x * S), int(y * S)), do)


def nut_khoa_web(k):
    sid = '9'
    i_lock = k.idx(sid, PT_LOCK)
    if W.getk(k.el(sid, i_lock)[0], 'GoToScreenID') != '15':
        raise SystemExit('9:%s không còn là nút chuyển màn 15' % PT_LOCK)
    i_mau = k.idx(sid, PT_MAU_NUT)
    e0 = k.el(sid, i_mau)[0]
    if (W.getk(e0, 'Type'), W.getk(e0, 'SubType'), W.getk(e0, 'WriteVar')) != ('1', '5', '$M53'):
        raise SystemExit('9:%s không còn là nút nhiều trạng thái ghi $M53' % PT_MAU_NUT)
    w, h = HOP_NUT[2] - HOP_NUT[0], HOP_NUT[3] - HOP_NUT[1]
    i = k.op('copy_element', sid=sid, index=i_mau, to_screen=sid, x=HOP_NUT[0], y=HOP_NUT[1],
             props={'Width': w, 'Height': h, 'ReadVar': KHOA_WEB, 'WriteVar': KHOA_WEB, 'ConFirmWindow': 0})['to']['index']
    P._nut_trong(k, sid, i)

    def mat(khoa):
        def ve(d, S):
            P._khung(d, S, w, h, 'card', 'state-fault' if khoa else 'line-ctrl', 3 if khoa else 1, BO['nut'])
            if khoa:
                _icon_do(d, S, (w - 28) / 2.0, 10)
            else:
                P._dan_icon(d, S, 'khoa', 28, 'muc', (w - 28) / 2.0, 10)
        return ve
    k.dat_anh(sid, i, k.mat_anh('khoa-web_0_%dx%d' % (w, h), w, h, mat(False)), states=[0])
    k.dat_anh(sid, i, k.mat_anh('khoa-web_1_%dx%d' % (w, h), w, h, mat(True)), states=[1])
    for st in (0, 1):
        k.text(sid, i, en='', vi='', state=st)
    k.ghi_vai(sid, i, 'nut-khoa-web', mat='card')
    # nhãn đổi theo trạng thái (đèn đọc cùng word): 'Web' chữ đậm mực / 'Locked' chữ trắng trên mặt đỏ
    j = k.them_den(sid, KHOA_WEB, ('Web', 'Web'), ('Locked', 'Khoá'))
    k.hop(sid, j, HOP_NHAN)
    k.op('set_prop', sid=sid, index=j, props={'Style': 3})
    k.chu_kieu(sid, j, 'nhan', 'ink', 'c', state=0)
    k.chu_kieu(sid, j, 'nhan', 'ink', 'c', state=1)          # chữ đỏ chỉ cho lỗi / dừng (D1); viền + icon đỏ đã báo khoá
    for x, p in ((i, PT_MOI[0]), (j, PT_MOI[1])):
        if str(p) in [k.pid(sid, y) for y in range(k.n(sid))]:
            raise SystemExit('9: nPartsID %s đã có' % p)
        k.op('set_prop', sid=sid, index=x, props={'nPartsID': p})
    k.ghi_vai(sid, j, 'nhan-khoa-web')
    # bỏ nút Lock cũ (chuyển màn 15) và chữ 'Lock' của nó — xoá chỉ số lớn trước
    for x in sorted((k.idx(sid, PT_LOCK), k.idx(sid, PT_NHAN_LOCK)), reverse=True):
        k.op('delete_element', sid=sid, index=x)
    return i, j


def chuoi_r0(d):
    G4I.chuoi_i(d)
    k = d.k
    k.flush()
    for o in (KHOA_WEB, O_WEB):
        if (o + '\r').encode() in k.ini or (o + ' ').encode() in k.ini or (o + '.').encode() in k.ini:
            raise SystemExit('%s đã có chỗ dùng trước gói R0' % o)
    bang_tcp(k)
    nut_khoa_web(k)
    m = G3.noi_cuoi_macro(k, 'ClockMacro', MACRO_R0)
    d.viec.append('gói R0: bảng Modbus TCP 4 dòng ($300×100, $500×16, $600×28, $M32) — mạng không ghi $M/coil; nút Lock màn 9 '
                  '-> nút Khoá web ghi %s (viền + icon đỏ khi khoá, nhãn Web / Locked); macro đồng hồ '
                  '+%d dòng (%s = %s)' % (KHOA_WEB, m, O_WEB, KHOA_WEB))


def dung_r0():
    os.makedirs(G4B.RA, exist_ok=True)
    with G4E.DenCanThap(), G4F.NenNoiBo():
        o, h = G3.dung(out=out_r0(), them=chuoi_r0, ra_json=G4B.RA + '/dung_R0.json')
    print('  ra %s %s' % (os.path.basename(o), h))
    G4C.bang_chung_tt(o)
    G4E.bang_chung_xoa(o)
    return o, h


def gac(ban=None):
    import ui_guard2 as G
    import ui_g4d as G4D
    kieu = tuple(dict.fromkeys(G4H.KIEU + tuple(G4D.MAN_D)))
    r = G.chay(K.SRC, ban or out_r0(), goi=GOI, kieu=kieu, ra=G4B.RA + '/gac_R0.json')
    print('BỘ GÁC (gói R0): %d vi phạm chức năng · %d vi phạm kiểu · %d đổi được phép' % (
        len(r['vi_pham_chuc_nang']), len(r['vi_pham_kieu']), len(r['doi_duoc_phep'])))
    for v in (r['vi_pham_chuc_nang'] + r['vi_pham_kieu'])[:80]:
        print('  ', str(v)[:300])
    return r


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    if lenh == 'dung':
        dung_r0()
    if lenh in ('dung', 'gac'):
        gac(sys.argv[2] if len(sys.argv) > 2 else None)
