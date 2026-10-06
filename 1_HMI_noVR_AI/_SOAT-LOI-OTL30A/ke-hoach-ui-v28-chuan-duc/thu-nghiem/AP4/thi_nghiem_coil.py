# -*- coding: utf-8 -*-
"""L46 (06/10/2026, chủ máy: "thí nghiệm trước rồi sửa"): trên PANEL THẬT, phần tử ẩn / hiện theo coil {Link2}B… nhảy / sai (clip 10 s
16:57: thẻ Gió trống + chớp, "Profile 0" mất / hiện, chữ nguồn gas nhảy, dải "Locked by controller" chỉ hiện chữ không hiện nền) trong khi
$M47 = 0 cố định và board không thấy coil nào đổi. Giả thuyết: runtime đọc coil của link RTU-slave cho ẩn / hiện / đèn KHÔNG ổn định.
Bản thử T-COIL = chuỗi AP4E + màn thử 90 (màn khởi động). Mỗi coil một hàng:
  [chữ hiện khi coil=1 (Link2)] [chữ hiện khi coil=0 (Link2)] [đèn đọc coil Link2] [chữ hiện khi bit nội bộ=1] [chữ hiện khi bit=0] [đèn bit]
bit nội bộ $950+n bit 0 do macro đồng hồ chép từ coil (IF coil ON -> BITON $950+n.0). Thêm $M47 và bộ đếm nhịp $949 của macro.
    python thi_nghiem_coil.py dung     -> thu-nghiem/AP4/coil/T-COIL.dpa
    (nạp: nap_panel.py; quan sát: quay_clip.py coil 20)"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
import ui_g3 as G3  # noqa: E402
import ui_g4e as G4E  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

RA = HERE + '/coil'
T = '90'
LK = '{Link2}1@'
COIL = ['B5', 'B6', 'B10', 'B11', 'B13', 'B14']


NGUON = {'B5': ('{Link2}1@W40023', '==', '1'), 'B10': ('$M47', '==', '1'), 'B11': ('$M47', '==', '0'), 'B13': ('{Link2}1@W40015', '==', '2')}


def macro_chep():
    """Delta không nhận 'IF coil == 1' (DIAScreen: Clock Macro Error) và trình dịch chưa có 'IF coil == ON' -> bit nội bộ $950+n.0 tính
    lại từ CHÍNH ô word nguồn mà macro v26 dùng để đặt coil (B10/B11 theo $M47, B5 theo W40023, B13 theo W40015). B6, B14: không chép."""
    dong = ['#T-COIL (L46): bit noi bo $950+n.0 tinh tu o word nguon cua coil + dem nhip $949', '$949 = $949 + 1']
    for n, c in enumerate(COIL):
        if c not in NGUON:
            continue
        o, op, v = NGUON[c]
        dong += ['IF %s %s %s' % (o, op, v), '	BITON ($%d.0)' % (950 + n), 'ELSE', '	BITOFF ($%d.0)' % (950 + n), 'ENDIF']
    return '\n'.join(dong) + '\n'


def man_thu(d):
    k = d.k
    k.op('clone_screen', sid='23', new_id=int(T), name_en='T-COIL', name_vi='T-COIL')
    for j in reversed(range(k.n(T))):
        k.op('delete_element', sid=T, index=j)
    P.man_chinh(k, T)
    hd = ['coil', 'Link2 =1', 'Link2 =0', 'den Link2', 'noi bo =1', 'noi bo =0', 'den noi bo']
    X = [10, 110, 260, 410, 560, 710, 860]
    for x, t in zip(X, hd):
        P.chu(k, T, (x, 10, x + 140, 40), t, t, 'nhan-dam', 'ink', 'l', nen='page', mot_dong=True)
    for n, c in enumerate(COIL):
        y = 50 + 70 * n
        b = '$%d.0' % (950 + n)
        P.chu(k, T, (X[0], y, X[0] + 95, y + 50), c, c, 'tieu-de', 'ink', 'l', nen='page', mot_dong=True)
        P.chu(k, T, (X[1], y, X[1] + 140, y + 50), c + '=1', c + '=1', 'tieu-de', 'ch-bt', 'l', nen='page', mot_dong=True, hien=(LK + c, 1))
        P.chu(k, T, (X[2], y, X[2] + 140, y + 50), c + '=0', c + '=0', 'tieu-de', 'ch-et', 'l', nen='page', mot_dong=True, hien=(LK + c, 0))
        i = k.them_den(T, LK + c, ('den 0', 'den 0'), ('den 1', 'den 1'))
        P._den_chu(k, T, i, (X[3], y, X[3] + 140, y + 50), 'tieu-de', 'ink', 'l')
        P.chu(k, T, (X[4], y, X[4] + 140, y + 50), 'nb=1', 'nb=1', 'tieu-de', 'ch-bt', 'l', nen='page', mot_dong=True, hien=(b, 1))
        P.chu(k, T, (X[5], y, X[5] + 140, y + 50), 'nb=0', 'nb=0', 'tieu-de', 'ch-et', 'l', nen='page', mot_dong=True, hien=(b, 0))
        i = k.them_den(T, b, ('den 0', 'den 0'), ('den 1', 'den 1'))
        P._den_chu(k, T, i, (X[6], y, X[6] + 140, y + 50), 'tieu-de', 'ink', 'l')
    y = 480
    P.chu(k, T, (10, y, 200, y + 40), '$M47 =', '$M47 =', 'tieu-de', 'ink', 'l', nen='page', mot_dong=True)
    k.them_so(T, (200, y, 300, y + 40), '$M47', 'tieu-de', 'ink', 'l', so_nguyen=5, so_le=0)
    P.chu(k, T, (360, y, 560, y + 40), 'nhip $949 =', 'nhip $949 =', 'tieu-de', 'ink', 'l', nen='page', mot_dong=True)
    k.them_so(T, (560, y, 700, y + 40), '$949', 'tieu-de', 'ink', 'l', so_nguyen=5, so_le=0)
    G3.noi_cuoi_macro(k, 'ClockMacro', macro_chep())
    k.flush()
    a, b = W._sec(k.ini, 'Application')
    k.ini = k.ini[:a] + W.setk(k.ini[a:b], 'DefaultScreen', T) + k.ini[b:]


KHOA = [('{Link2}1@B11', 'L B11'), ('{Link2}1@B10', 'L B10'), ('{Link2}1@B13', 'L B13'), ('{Link2}1@B6', 'L B6'),
        ('$953.0', 'nb B11'), ('$952.0', 'nb B10')]          # nút n ghi $960+n; khoá mức 0 = khoá khi biến = 1, hiện biển cấm


def _dat_khoa(el, var):
    """Khoá liên động thô (Kit.khoa chỉ nhận coil link): InterLockLink=1, InterLockVar, mức 0, hiện biển cấm 1 — đúng thứ tự v26."""
    import re
    for k_ in (b'InterLockLink', b'InterLockVar'):
        el = re.sub(rb'\r\n' + k_ + rb'=[^\r\n]*', b'', el, count=1)
    i = el.find(b'\r\nInterLockLevel=')
    el = el[:i] + b'\r\nInterLockLink=1\r\nInterLockVar=' + var.encode() + el[i:]
    el = W.setk(el, 'InterLockLevel', 0)
    return W.setk(el, 'InterLockViewMode', 1)


def man_khoa(d):
    """L46 thử khoá: 6 nút bật/tắt (mẫu 3:116 v26, 2 trạng thái, không macro) ghi ô nội bộ vô hại $960…$965, khoá theo từng loại địa chỉ."""
    k = d.k
    for n, (var, ten) in enumerate(KHOA):
        x = 10 + 168 * n
        i = k.op('copy_element', sid='3', index=k.idx('3', '116'), to_screen=T, x=x, y=530,
                 props={'WriteVar': '$%d' % (960 + n), 'Width': 150, 'Height': 64})['to']['index']
        k.text(T, i, ten + ' 0', ten + ' 0', state=0)
        k.text(T, i, ten + ' 1', ten + ' 1', state=1)
        k.flush()
        k.ini = W._rebuild_screen(k.ini, T, [(_dat_khoa(bytes(el), var) if j == i else bytes(el), [bytes(s) for s in sts])
                                             for j, (el, sts) in enumerate(W.elements_of(k.ini, T))])


def them(d):
    G4E.chuoi_e(d)
    man_thu(d)
    man_khoa(d)


if __name__ == '__main__':
    os.makedirs(RA, exist_ok=True)
    with G4E.DenCanThap():
        o, h = G3.dung(out=RA + '/T-COIL.dpa', them=them, ra_json=RA + '/dung_T-COIL.json')
    print('ra', o, h)
