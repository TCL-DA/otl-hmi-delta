# -*- coding: utf-8 -*-
"""Đợt G của HMI OTL-30A v28 — L47 (06/10/2026 đêm): sửa theo bản chấm UI/UX AP4F (bao-cao/AP4F_cham-diem-UIUX.md).
Chủ máy chọn mục 1, 4, 5, 6, 7a, 7b (ô tên hồ sơ giữ 44 px). Không đổi chức năng nào của v26 — chỉ thêm phần tử hiển thị
và một cờ hiển thị trong macro đồng hồ:
  G1 màn 23  ô xác nhận cảnh báo nghiêm trọng: khi $991 = 0 (không có mã chờ) phủ thẻ "Không có cảnh báo nghiêm trọng chờ xác nhận"
             (chữ tĩnh mặt card, hiện khi $991 = 0) — tiêu đề đỏ + nút Xác nhận chỉ lộ ra khi có mã (mục 2.1)
  G2 màn 23  nút Xác nhận đã xem: mặt tối (header) như nút chính hộp thoại, bỏ nút xanh tô đặc duy nhất (mục 2.11)
  G3 màn 10  bảng 9.2: tiêu đề cột ngày / giờ / STT ngôn ngữ 2 (wTDateLen2 / wTTimeLen2 / wTIndexLen2) — VI hết "TIME", "DATE" (2.6)
  G4 màn cài đặt 1, 5, 9, 24, 25, 30, 14: dòng "# = ngoài dải cho phép" dưới dải trạng thái (mục 2.5)
  G5 màn 2   icon chức năng giữa nút chế độ (⇄, đèn 2:235 trạng thái 0) và START (▶ / ■ theo W40001, đèn mới NẰM DƯỚI
             đèn khoá 2:240) — khi khoá vẫn là ổ khoá; chữ nút giữ chỗ cũ (dòng lý do khoá dùng phần dưới) (mục 2.7)
  G6 màn 2, 21 chữ đơn vị "°C" đầu trục Y, cùng hàng chú giải (dải 40 px trên cùng đồ thị vẫn trống — ĐNTĐ-09) (mục 2.8)
  G7 dock    mục "Cài đặt" tô đậm khi đang mở màn cài đặt: cờ $940 (macro đồng hồ theo W40022 ∈ {1, 5, 9, 24, 25, 30}),
             hai đèn đè mục Cài đặt ở mọi màn chính có dock (mặt tối + chữ trắng) (mục 2.4)
Chưa làm (cần chủ máy ở DIAScreen): mật khẩu (bản mã hoá trong NETAPP), nút trang cho bảng (chưa có mẫu FunctionKeyPartID).
    python ui_g4g.py dung     # A -> … -> F -> G -> OTL-30A-AI-<MMDD>-v28-AP4G.dpa + bộ gác
    python ui_g4g.py gac
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
import ui_g3 as G3  # noqa: E402
import ui_g4b as G4B  # noqa: E402
import ui_g4c as G4C  # noqa: E402
import ui_g4e as G4E  # noqa: E402
import ui_g4f as G4F  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

L = K.L
MAN_CAI_DAT = ('1', '5', '9', '24', '25', '30')                    # màn phụ cài đặt (mở từ mục Cài đặt của dock)
MAN_SO = MAN_CAI_DAT + ('14',)                                      # màn có ô nhập số (Delta hiện '#' khi ngoài dải)
MAN_DOCK = ('2', '6', '12', '13', '22', '23')                       # màn chính có thanh dưới (dock)
CO_CAI_DAT = '$940'
MACRO_DH = '#v28 L47: co $940 = 1 khi dang mo man cai dat - den muc Cai dat dang mo tren dock\n$941 = 0\n' + ''.join(
    'IF {Link2}1@W40022 == %s\n\t$941 = 1\nENDIF\n' % s for s in MAN_CAI_DAT) + '$940 = $941\n'


def _el(k, sid, pid, loai):
    """Chỉ số phần tử nPartsID pid; kiểm loại (Type.SubType) để không sửa nhầm khi số phần tử đổi."""
    k.flush()
    i = k.idx(sid, pid)
    el = bytes(W.elements_of(k.ini, sid)[i][0])
    t = '%s.%s' % (W.getk(el, 'Type'), W.getk(el, 'SubType'))
    if t != loai:
        raise K.LoiKit('màn %s phần tử %s là %s, cần %s' % (sid, pid, t, loai))
    return i, el


def _hop_cua(el):
    x, y = int(W.getk(el, 'X')), int(W.getk(el, 'Y'))
    return (x, y, x + int(W.getk(el, 'Width')), y + int(W.getk(el, 'Height')))


def _anh(k, ten, ve, nen='card', co=24):
    return k.mat_anh('g-%s_%d' % (ten, co), co, co, ve, nen=nen)


def _net(S, co):
    return max(1, int(round(2 * S * co / 24.0)))


def ve_chay(d, S, co=24):
    w, f = _net(S, co), lambda v: v * S * co / 24.0
    d.line([(f(7), f(4)), (f(19), f(12)), (f(7), f(20)), (f(7), f(4))], fill=K.mau('ink'), width=w, joint='curve')


def ve_dung(d, S, co=24):
    f = lambda v: v * S * co / 24.0
    d.rounded_rectangle([f(5), f(5), f(19), f(19)], radius=f(2), outline=K.mau('ink'), width=_net(S, co))


def ve_doi(d, S, co=24):
    w, f, m = _net(S, co), (lambda v: v * S * co / 24.0), K.mau('ink')
    for a in ([(8, 3), (4, 7), (8, 11)], [(4, 7), (20, 7)], [(16, 13), (20, 17), (16, 21)], [(20, 17), (4, 17)]):
        d.line([(f(x), f(y)) for x, y in a], fill=m, width=w, joint='curve')


# ------------------------------------------------------------------ G1, G2 — màn 23
def man_23(k):
    s = '23'
    _i, khung = _el(k, s, '43', '10.2')
    x0, y0, x1, y1 = _hop_cua(khung)
    k.them_chu(s, (x0 + 3, y0 + 3, x1 - 3, y1 - 3), '', '', mat='card', hien=('$991.0', 0))
    k.them_chu(s, (x0 + 14, y0 + 66, x1 - 14, y0 + 118), 'No critical alarm awaiting acknowledgement.',
                     'Không có cảnh báo nghiêm trọng chờ xác nhận.', 'nhan', 'ink-2', 'c', nen='card', hien=('$991.0', 0))
    i, nut = _el(k, s, '49', '1.7')
    h = _hop_cua(nut)
    w, hh = h[2] - h[0], h[3] - h[1]
    k.dat_anh(s, i, k.mat_anh('nut-xac-nhan-toi_%dx%d' % (w, hh), w, hh, lambda d, S_: P._khung(d, S_, w, hh, 'header', None, 0, P.BO['nut'])))
    k.chu_kieu(s, i, 'nut', 'on-header', 'c')
    k.ghi_vai(s, i, 'nut-xac-nhan', mat='header')


# ------------------------------------------------------------------ G3 — màn 10
TIEU_DE_VI = (('wTDateLen2', 'Ngày'), ('wTTimeLen2', 'Giờ'), ('wTIndexLen2', 'STT'))


def bang_10(k):
    s = '10'
    i, _ = _el(k, s, '1', '9.2')
    items = []
    for n, (el, sts) in enumerate(W.elements_of(k.ini, s)):
        el = bytes(el)
        if n == i and b'\r\nwTDateLen2=' not in el:
            a, b = el.index(b'\r\nwTDateLen1='), el.index(b'\r\nnField=')
            khoi = el[a:b]
            if khoi.count(b'Len1=') != 3:
                raise K.LoiKit('khối tiêu đề ngày/giờ/STT của 10:1 lạ: %r' % khoi[:80])
            el = el[:b] + khoi.replace(b'Len1=', b'Len2=') + el[b:]
            for key, chu in TIEU_DE_VI:
                el = W.setstr(el, key, chu)
        items.append((el, [bytes(x) for x in sts]))
    k.ini = W._rebuild_screen(k.ini, s, items)


# ------------------------------------------------------------------ G4 — màn có ô nhập số
def ghi_chu_thang(k):
    for s in MAN_SO:
        k.them_chu(s, (732, 54, 1016, 78), '# = outside allowed range', '# = ngoài dải cho phép', 'nhan', 'ink-2', 'r',
                         nen='page', mot_dong=True)


# ------------------------------------------------------------------ G5, G6 — màn 2, 21
def nut_man_2(k):
    s = '2'
    i, _ = _el(k, s, '235', '2.1')                                   # đèn khoá nút chế độ: trạng thái 0 = icon đổi chế độ
    k.dat_anh(s, i, _anh(k, 'doi-che-do', ve_doi), states=[0])
    j, den_khoa = _el(k, s, '240', '2.1')                            # đèn khoá START (ổ khoá khi $923 = 1)
    h = _hop_cua(den_khoa)
    n = k.them_den(s, LK_W40001)
    k.hop(s, n, h)
    k.dat_anh(s, n, _anh(k, 'chay', ve_chay), states=[0])
    k.dat_anh(s, n, _anh(k, 'dung', ve_dung), states=[1])
    k.ghi_vai(s, n, 'icon')
    return j


LK_W40001 = '{Link2}1@W40001'


def don_vi_truc(k):
    for s in ('2', '21'):
        P.chu(k, s, (66, 132, 106, 152), '°C', '°C', 'nhan', 'ink-2', 'l', nen='card', mot_dong=True)


def dua_len_tren(k, s, j):
    """Chép đèn khoá START lên trên cùng (để ổ khoá che icon ▶ / ■ khi khoá) rồi xoá bản cũ — làm SAU CÙNG (bẫy cấp lại nPartsID)."""
    k.op('copy_element', sid=s, index=j, to_screen=s)
    k.op('delete_element', sid=s, index=j)


# ------------------------------------------------------------------ G7 — dock: mục Cài đặt đang mở
def den_cai_dat(k):
    hop = L['nav'][0]
    w, h = hop[2] - hop[0], hop[3] - hop[1]

    def ve(d, S_):
        P._khung(d, S_, w, h, 'header', 'header', 1, P.BO['nut'])
        P._dan_icon(d, S_, 'cai-dat', 28, 'trang', (w - 28) / 2.0, 8)
    pic = k.mat_anh('nav_cai-dat_1_%dx%d' % (w, h), w, h, ve)          # cùng ảnh mục điều hướng đang mở của P.o_dieu_huong
    for s in MAN_DOCK:
        m = k.them_den(s, CO_CAI_DAT + '.0')
        k.hop(s, m, hop)
        k.dat_anh(s, m, pic, states=[1])
        k.ghi_vai(s, m, 'dieu-huong-dang-mo', mat='header')
        c = k.them_den(s, CO_CAI_DAT + '.0', ('', ''), ('Settings', 'Cài đặt'))
        k.hop(s, c, (hop[0] + 2, hop[1] + 43, hop[2] - 2, hop[1] + 63))
        for st in (0, 1):                                            # 08/10: State 0 rỗng cũng đặt cỡ 16 (chấm AP4I mục 3.3 đếm cỡ 14)
            k.chu_kieu(s, c, 'nhan-dam', 'on-header', 'c', state=st)
        k.ghi_vai(s, c, 'nhan-dieu-huong', mat='header', dong=[1, 1], hop=[hop[0] + 2, hop[1] + 43, hop[2] - 2, hop[1] + 63])


def chuoi_g(d):
    G4F.chuoi_f(d)
    k = d.k
    with G4E.SoMoi(d.a4b.A):                                         # số mới > mọi nPartsID v26 (bẫy cấp lại số, L41/L42)
        man_23(k)
        bang_10(k)
        ghi_chu_thang(k)
        don_vi_truc(k)
        j = nut_man_2(k)
        den_cai_dat(k)
        m = G3.noi_cuoi_macro(k, 'ClockMacro', MACRO_DH)
        dua_len_tren(k, '2', j)
    d.viec.append('đợt G (L47): ô xác nhận 23 phủ khi không có mã, nút xác nhận tối, tiêu đề cột VI màn 10, dòng "#" %d màn, '
                  'icon nút chế độ / START, "°C" trục Y màn 2, 21, mục Cài đặt đang mở (%d màn, macro đồng hồ +%d dòng)'
                  % (len(MAN_SO), len(MAN_DOCK), m))


def dung_g():
    os.makedirs(G4B.RA, exist_ok=True)
    with G4E.DenCanThap(), G4F.NenNoiBo():
        o, h = G3.dung(out=G4B.out_cua('G'), them=chuoi_g, ra_json=G4B.RA + '/dung_AP4G.json')
    print('  ra %s %s' % (os.path.basename(o), h))
    G4C.bang_chung_tt(o)
    G4E.bang_chung_xoa(o)
    return o, h


KIEU = ('2',) + G4E.G4.MAN_A + tuple(G4B.MAN_DOT['B']) + tuple(G4C.MAN_C) + ('1', '14', '21', '22', '23', '10')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    if lenh == 'dung':
        dung_g()
    if lenh in ('dung', 'gac'):
        import ui_guard2 as G
        import ui_g4d as G4D
        kieu = tuple(dict.fromkeys(KIEU + tuple(G4D.MAN_D)))
        r = G.chay(K.SRC, G4B.out_cua('G'), goi='AP4', kieu=kieu, ra=G4B.RA + '/gac_AP4G.json')
        print('BỘ GÁC (đợt G): %d vi phạm chức năng · %d vi phạm kiểu · %d đổi được phép' % (
            len(r['vi_pham_chuc_nang']), len(r['vi_pham_kieu']), len(r['doi_duoc_phep'])))
        for v in (r['vi_pham_chuc_nang'] + r['vi_pham_kieu'])[:80]:
            print('  ', str(v)[:250])
