# -*- coding: utf-8 -*-
"""L46 thí nghiệm 3: ghi coil {Link2}B… bằng macro ĐỒNG HỒ hay macro NỀN có khác nhau trên panel thật không.
Kết quả T-COIL lượt 2: B11 (macro đồng hồ BITON mỗi giây) đọc = 0 ở đèn + khoá; B4 (macro nền BITON) đèn khoá sáng đúng. Bản dịch hai dòng
giống hệt byte -> nghi khác ở loại macro. Màn thử 90 (màn khởi động), hàng:
  B21 — chỉ macro đồng hồ BITON · B22 — chỉ macro nền BITON · B4 (macro nền v26, đối chứng) · B11 (macro đồng hồ v26, đối chứng)
mỗi hàng: [chữ hiện khi =1] [chữ hiện khi =0] [đèn] [nút khoá ghi $960+n]. B21/B22 ngoài dải board đọc (B1…B20).
    python thi_nghiem_coil3.py   -> coil/T-COIL3.dpa"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
import ui_g3 as G3  # noqa: E402
import ui_g4e as G4E  # noqa: E402
import thi_nghiem_coil as TC  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

T, LK = TC.T, TC.LK
HANG = [('B21', 'dong ho'), ('B22', 'nen'), ('B4', 'nen v26'), ('B11', 'dong ho v26')]


def man(d):
    k = d.k
    k.op('clone_screen', sid='23', new_id=int(T), name_en='T-COIL3', name_vi='T-COIL3')
    for j in reversed(range(k.n(T))):
        k.op('delete_element', sid=T, index=j)
    P.man_chinh(k, T)
    X = [10, 230, 420, 600, 800]
    for x, t in zip(X, ['coil / ghi boi', 'hien khi =1', 'hien khi =0', 'den', 'nut khoa']):
        P.chu(k, T, (x, 10, x + 180, 40), t, t, 'nhan-dam', 'ink', 'l', nen='page', mot_dong=True)
    for n, (c, ai) in enumerate(HANG):
        y = 60 + 100 * n
        P.chu(k, T, (X[0], y, X[0] + 210, y + 60), '%s (%s)' % (c, ai), '%s (%s)' % (c, ai), 'nut', 'ink', 'l', nen='page', mot_dong=True)
        P.chu(k, T, (X[1], y, X[1] + 170, y + 60), c + '=1', c + '=1', 'tieu-de', 'ch-bt', 'l', nen='page', mot_dong=True, hien=(LK + c, 1))
        P.chu(k, T, (X[2], y, X[2] + 170, y + 60), c + '=0', c + '=0', 'tieu-de', 'ch-et', 'l', nen='page', mot_dong=True, hien=(LK + c, 0))
        i = k.them_den(T, LK + c, ('den 0', 'den 0'), ('den 1', 'den 1'))
        P._den_chu(k, T, i, (X[3], y, X[3] + 170, y + 60), 'tieu-de', 'ink', 'l')
        i = k.op('copy_element', sid='3', index=k.idx('3', '116'), to_screen=T, x=X[4], y=y,
                 props={'WriteVar': '$%d' % (960 + n), 'Width': 200, 'Height': 64})['to']['index']
        k.text(T, i, 'khoa %s 0' % c, 'khoa %s 0' % c, state=0)
        k.text(T, i, 'khoa %s 1' % c, 'khoa %s 1' % c, state=1)
        k.flush()
        k.ini = W._rebuild_screen(k.ini, T, [(TC._dat_khoa(bytes(el), LK + c) if j == i else bytes(el), [bytes(s) for s in sts])
                                             for j, (el, sts) in enumerate(W.elements_of(k.ini, T))])
    P.chu(k, T, (10, 480, 300, 520), 'nhip dong ho $949 =', 'nhip dong ho $949 =', 'nut', 'ink', 'l', nen='page', mot_dong=True)
    k.them_so(T, (300, 480, 420, 520), '$949', 'nut', 'ink', 'l', so_nguyen=5, so_le=0)
    P.chu(k, T, (450, 480, 720, 520), 'nhip nen $948 =', 'nhip nen $948 =', 'nut', 'ink', 'l', nen='page', mot_dong=True)
    k.them_so(T, (720, 480, 840, 520), '$948', 'nut', 'ink', 'l', so_nguyen=5, so_le=0)
    G3.noi_cuoi_macro(k, 'ClockMacro', '#T-COIL3: B21 chi ghi o macro dong ho\nBITON ({Link2}1@B21)\n$949 = $949 + 1\n')
    k.flush()
    a, b = W._sec(k.ini, 'Application')
    k.ini = k.ini[:a] + W.setk(k.ini[a:b], 'DefaultScreen', T) + k.ini[b:]


class NenThem:
    """Macro nền do ui_g3.dung SINH LẠI sau móc -> nối dòng B22 vào đúng bước sinh (như ui_g4e.DenCanThap)."""
    def __enter__(self):
        self.goc = G3.MM.nen
        goc = self.goc
        G3.MM.nen = lambda dong: goc(dong) + ['#T-COIL3: B22 chi ghi o macro nen', 'BITON ({Link2}1@B22)', '$948 = $948 + 1']
        return self

    def __exit__(self, *_):
        G3.MM.nen = self.goc


def them(d):
    G4E.chuoi_e(d)
    man(d)


if __name__ == '__main__':
    os.makedirs(TC.RA, exist_ok=True)
    with G4E.DenCanThap(), NenThem():
        o, h = G3.dung(out=TC.RA + '/T-COIL3.dpa', them=them, ra_json=TC.RA + '/dung_T-COIL3.json')
    print('ra', o, h)
