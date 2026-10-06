# -*- coding: utf-8 -*-
"""AP4 đợt C của HMI OTL-30A v28 — lệnh L39 (ĐNTĐ-65) + L40 ("làm tiếp đi"). Dùng chung cho bản dựng và bài thử.

Nút "Xác nhận đã xem" (R-ALM-05): v26 không có nút ĐẶT GIÁ TRỊ (1.7) -> nhập từ ví dụ Delta 'Alarm function - EN.dpa' màn 8
phần tử 26 (thu-nghiem/AP4/thi_nghiem_nut_17.py: chạm ghi $990 = 0 trên HMIApp, 8/8). File ví dụ chỉ một ngôn ngữ: State thiếu
khối ngôn ngữ 1 (FontSize1, FontRatio1, FontName1, wTextLen1) và khối tô nền FgFill* -> bo_sung_state() chèn ĐÚNG chỗ Delta lưu
(chép cấu trúc State của một nút v26), không nối cuối khối (bài học A1: khoá nối sau PictureAlign làm DIAScreen sập).
"""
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
