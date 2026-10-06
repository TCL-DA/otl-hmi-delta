# -*- coding: utf-8 -*-
"""MACRO DELTA cho bộ gác v28 — đọc LỆNH THẬT, không so chuỗi (CX-01, review G2 của Codex 05/10/2026).

Mỗi dòng macro trong .dpa = (mã lệnh 4 byte, 5 chuỗi [câu chữ, toán hạng 1..4], 12 byte cờ). HMI chạy theo MÃ + TOÁN
HẠNG; câu chữ chỉ để người đọc. Vì vậy:
  1. khop_chu_va_ma()  dịch lại từng câu chữ bằng dpa_macro_compiler: mã và toán hạng phải trùng bản lưu; cờ phải là cờ
                       trình dịch sinh ra hoặc cờ đã gặp ở bản gốc cho đúng mã đó. Lệnh lạ = chặn.
  2. phan_tich()       dựng cây lệnh (IF / ELSEIF / ELSE lồng nhau). Chú thích và dòng trống KHÔNG phải lệnh.
  3. dich_ghi()        đích ghi + DẢI ghi của từng lệnh (FILL/BMOV n ô, GETSYSTEMTIME 7 ô, FMOV 2 ô, FILLASC theo chuỗi).
  4. so_hanh_vi(), theo_dac_ta()   dịch cây lệnh thành hàm Python rồi chạy HẾT bảng chân trị: mỗi ô nhớ đọc trong điều
                       kiện nhận c−1, c, c+1 quanh từng hằng số bị so. So bản mới với bản gốc (mọi ô ngoài danh sách được
                       đổi phải ra cùng giá trị, cùng sự kiện) và với đặc tả Phụ lục C.5 (DAC_TA).
Phạm vi mô phỏng: IF/ELSEIF/ELSE/ENDIF, phép gán, +, biểu thức, BITON/BITOFF, FILL, BMOV, OPENSCREEN, CLOSESUBSCREEN.
Lệnh khác (GOTO, LABEL, END, CALL, DELAY, GETSYSTEMTIME, FMOV, FILLASC) hay địa chỉ bit-trong-word → KhongMoPhong; bên gọi
coi là vi phạm (đóng khi không chắc). Số so là số nguyên không dấu nhỏ; hậu tố (SIGNED) không đổi kết quả trong miền thử.
Mức bằng chứng: E2 (cấu trúc file + mô phỏng trên PC). Hành vi trên HMIApp / panel đo ở AP3 (13 kịch bản C.6).
"""
import itertools
import re

import dpa_macro_compiler as mcc

A_ = mcc.ADDR
V_ = mcc.VAL
TRAN_BANG = 3000000         # số tổ hợp tối đa của bảng chân trị (L27: 400000 -> 1500000: C5-nen thêm 2 đầu vào cho B14 — bản đúng 472392, bản đổi một hằng số tới ~1,42 triệu; L29: 3000000 — C5-nen thêm W40070 cho B18, bản đúng ×2)
SO_O = {'time': 7}          # GETSYSTEMTIME: năm, tháng, ngày, thứ, giờ, phút, giây (đo ở T-HB, BB_T-HB.md)


class LoiMacro(Exception):
    """Macro không phân tích được: lệnh lạ, IF lệch, chữ và mã không khớp."""


class KhongMoPhong(Exception):
    """Macro có lệnh ngoài phạm vi mô phỏng hành vi."""


# ------------------------------------------------------------------ địa chỉ
def dia_chi(a):
    """'{link2}1@w40001' -> ('{Link2}1@W', 40001, None) · '$M23' -> ('$M', 23, None) · '$995.0' -> ('$', 995, 0)."""
    a = a.strip()
    m = re.fullmatch(r'\{link(\d+)\}(\d+)@([A-Za-z]+)(\d+)(?:\.(\d+))?', a, re.I)
    if m:
        return ('{Link%s}%s@%s' % (m.group(1), m.group(2), m.group(3).upper()), int(m.group(4)),
                None if m.group(5) is None else int(m.group(5)))
    m = re.fullmatch(r'\$(M?)(\d+)(?:\.(\d+))?', a, re.I)
    if m:
        return ('$' + m.group(1).upper(), int(m.group(2)), None if m.group(3) is None else int(m.group(3)))
    raise LoiMacro('địa chỉ lạ: %r' % a)


def dia_chi_(k):
    """Nhận chuỗi địa chỉ hoặc bộ đã phân tích; trả bộ (vùng, số, bit)."""
    return dia_chi(k) if isinstance(k, str) else (tuple(k) + (None,))[:3]


def ten(k):
    return '%s%d%s' % (k[0], k[1], '' if len(k) < 3 or k[2] is None else '.%d' % k[2])


def dai(s):
    """'$970' -> ('$', 970, 1) · '$980..$986' -> ('$', 980, 7): một dải ô liên tiếp khai trong danh sách cho phép."""
    a, _, b = s.partition('..')
    ka = dia_chi(a)
    if not b:
        return (ka[0], ka[1], 1)
    kb = dia_chi(b)
    if kb[0] != ka[0] or kb[1] < ka[1]:
        raise LoiMacro('dải lạ: %r' % s)
    return (ka[0], ka[1], kb[1] - ka[1] + 1)


def phu(d, k):
    """Dải ghi d = (vùng, ô đầu, số ô) có chạm ô k = (vùng, số, …) không. Bit-trong-word tính theo word (thận trọng)."""
    return d[0] == k[0] and d[1] <= k[1] < d[1] + d[2]


def trong_dai(d, ds):
    """Dải ghi d nằm TRỌN trong một dải của ds."""
    return any(d[0] == x[0] and x[1] <= d[1] and d[1] + d[2] <= x[1] + x[2] for x in ds)


def _th(x):
    x = x.strip()
    return int(x) if re.fullmatch(r'-?\d+', x) else dia_chi(x)


# ------------------------------------------------------------------ 1. chữ <-> mã
def chu(dong):
    """Danh sách dòng đã dịch [(mã, [5 chuỗi] | None, cờ)] -> danh sách câu chữ ('' cho dòng trống)."""
    return ['' if s is None else s[0].decode('latin1') for _, s, _ in dong]


def co_da_gap(cac_macro):
    """{mã: {cờ}} gom từ mọi macro của bản gốc — cờ nào đã gặp với mã nào."""
    out = {}
    for dong in cac_macro:
        for code, strs, flags in dong:
            out.setdefault(code, set()).add(flags)
    return out


def khop_chu_va_ma(dong, co=None):
    """Lỗi của từng dòng mà câu chữ không dịch ra đúng mã + toán hạng đang lưu (HMI chạy theo mã, người đọc theo chữ)."""
    loi = []
    for n, (code, strs, flags) in enumerate(dong, 1):
        src = '' if strs is None else strs[0].decode('latin1')
        try:
            c2, s2, f2 = mcc.compile_line(src)
        except mcc.MacroCompileError as e:
            loi.append('dòng %d: lệnh lạ %r (%s)' % (n, src.strip()[:40], str(e)[:40]))
            continue
        if c2 != code or s2 != strs:
            loi.append('dòng %d: chữ %r không khớp mã/toán hạng đang lưu' % (n, src.strip()[:40]))
        elif flags != f2 and flags not in (co or {}).get(code, ()):
            loi.append('dòng %d: cờ lạ %s ở %r' % (n, flags.hex() if flags else None, src.strip()[:40]))
    return loi


def chuan_hoa(dong):
    """Dãy LỆNH (mã, toán hạng) bỏ dòng trống, chú thích và cờ — để so hai macro 'cùng tác dụng'."""
    return [(code, tuple(strs[1:])) for code, strs, _ in dong
            if strs is not None and not strs[0].decode('latin1').strip().startswith('#')]


# ------------------------------------------------------------------ 2. cây lệnh
def _lenh(t):
    """Một câu chữ -> lệnh. None = chú thích / dòng trống."""
    t = t.strip()
    co_dau = bool(re.search(r'\(SIGNED\)\s*$', t, re.I))
    c = re.sub(r'\s*\(SIGNED\)\s*$', '', t, flags=re.I)
    if not c or c.startswith('#'):
        return None
    u = c.upper()
    if u in ('ENDIF', 'ELSE', 'END'):
        return (u.lower(),)
    m = re.fullmatch(r'(IF|ELSEIF)\s+(%s)\s*(==|!=|>=|<=|>|<)\s*(%s)\s+THEN\s+GOTO\s+LABEL\s+(\d+)' % (V_, V_), c, re.I)
    if m:
        return ('goto', (_th(m.group(2)), m.group(3), _th(m.group(4)), co_dau), int(m.group(5)))
    m = re.fullmatch(r'(IF|ELSEIF)\s+(%s)\s*(==|!=|>=|<=|>|<)\s*(%s)' % (V_, V_), c, re.I)
    if m:
        return (m.group(1).lower(), (_th(m.group(2)), m.group(3), _th(m.group(4)), co_dau))
    m = re.fullmatch(r'LABEL\s+(\d+)', c, re.I)
    if m:
        return ('label', int(m.group(1)))
    m = re.fullmatch(r'CALL\s+(\d+)', c, re.I)
    if m:
        return ('sk', 'CALL', int(m.group(1)))
    m = (re.fullmatch(r'(OPENSCREEN|CLOSESUBSCREEN|DELAY|BITON|BITOFF)\s*\(\s*(%s)\s*\)' % V_, c, re.I)
         or re.fullmatch(r'(OPENSCREEN|CLOSESUBSCREEN|DELAY|BITON|BITOFF)\s+(%s)' % V_, c, re.I))
    if m:
        ten_, x = m.group(1).upper(), _th(m.group(2))
        if ten_ in ('BITON', 'BITOFF'):
            if isinstance(x, int):
                raise LoiMacro('%s cần địa chỉ: %r' % (ten_, c))
            return ('bit', x, 1 if ten_ == 'BITON' else 0)
        return ('sk', ten_, x)
    m = re.fullmatch(r'(BMOV|FILL)\s*\(\s*(%s)\s*,\s*(%s)\s*,\s*(\d+)\s*\)' % (V_, V_), c, re.I)
    if m:
        dst, src = _th(m.group(2)), _th(m.group(3))
        if isinstance(dst, int) or (m.group(1).upper() == 'BMOV' and isinstance(src, int)):
            raise LoiMacro('%s cần địa chỉ: %r' % (m.group(1).upper(), c))
        return (m.group(1).lower(), dst, src, int(m.group(4)))
    m = re.fullmatch(r'(%s)\s*=\s*GETSYSTEMTIME' % A_, c, re.I)
    if m:
        return ('time', dia_chi(m.group(1)))
    m = re.fullmatch(r'(%s)\s*=\s*FMOV\s*\(\s*(%s)\s*\)\s*\(Signed DW\)' % (A_, V_), c, re.I)
    if m:
        return ('fmov', dia_chi(m.group(1)), _th(m.group(2)))
    m = re.fullmatch(r'FILLASC\s*\(\s*(%s)\s*,\s*"([^"]*)"\s*\)' % A_, c, re.I)
    if m:
        return ('fillasc', dia_chi(m.group(1)), m.group(2))
    m = re.fullmatch(r'(%s)\s*=\s*(%s)\s*\+\s*(%s)' % (A_, V_, V_), c, re.I)
    if m:
        return ('gan', dia_chi(m.group(1)), ('+', _th(m.group(2)), _th(m.group(3))))
    m = re.fullmatch(r'(%s)\s*=\s*(%s)' % (A_, V_), c, re.I)
    if m:
        return ('gan', dia_chi(m.group(1)), ('v', _th(m.group(2))))
    m = re.fullmatch(r'(%s)\s*=\s*(.+)' % A_, c, re.I)
    if m:
        try:
            rpn = mcc._rpn(m.group(2))
        except mcc.MacroCompileError as e:
            raise LoiMacro(str(e))
        return ('gan', dia_chi(m.group(1)), ('rpn', tuple(x if x in '+-*/' else _th(x) for x in rpn.split(', '))))
    raise LoiMacro('lệnh lạ: %r' % c[:60])


def phan_tich(cau):
    """Danh sách câu chữ -> cây lệnh. Nút IF = ['if', [(điều kiện, khối), …], khối ELSE | None]."""
    goc = []
    chong, mo = [goc], []
    for n, t in enumerate(cau, 1):
        l = _lenh(t)
        if l is None:
            continue
        k = l[0]
        if k == 'if':
            nut = ['if', [(l[1], [])], None]
            chong[-1].append(nut)
            mo.append(nut)
            chong.append(nut[1][-1][1])
        elif k in ('elseif', 'else'):
            if not mo or mo[-1][2] is not None:
                raise LoiMacro('dòng %d: %s ngoài IF' % (n, k.upper()))
            chong.pop()
            if k == 'elseif':
                mo[-1][1].append((l[1], []))
                chong.append(mo[-1][1][-1][1])
            else:
                mo[-1][2] = []
                chong.append(mo[-1][2])
        elif k == 'endif':
            if not mo:
                raise LoiMacro('dòng %d: ENDIF thừa' % n)
            chong.pop()
            mo.pop()
        else:
            chong[-1].append(l)
    if mo:
        raise LoiMacro('thiếu %d ENDIF' % len(mo))
    return goc


def duyet(cay):
    """Mọi lệnh lá (không phải IF) của cây, kể cả trong nhánh."""
    for l in cay:
        if l[0] == 'if':
            for _dk, kh in l[1]:
                yield from duyet(kh)
            if l[2] is not None:
                yield from duyet(l[2])
        else:
            yield l


def dieu_kien(cay):
    for l in cay:
        if l[0] == 'if':
            for dk, kh in l[1]:
                yield dk
                yield from dieu_kien(kh)
            if l[2] is not None:
                yield from dieu_kien(l[2])
        elif l[0] == 'goto':
            yield l[1]


# ------------------------------------------------------------------ 3. đích ghi, sự kiện
def dich_ghi(cay):
    """[(vùng, ô đầu, số ô, loại lệnh)] — mọi chỗ macro GHI vào bộ nhớ, tính cả dải."""
    out = []
    for l in duyet(cay):
        k = l[0]
        if k in ('gan', 'bit'):
            out.append((l[1][0], l[1][1], 1, k))
        elif k in ('fill', 'bmov'):
            out.append((l[1][0], l[1][1], max(1, l[3]), k))
        elif k == 'time':
            out.append((l[1][0], l[1][1], SO_O['time'], k))
        elif k == 'fmov':
            out.append((l[1][0], l[1][1], 2, k))
        elif k == 'fillasc':
            out.append((l[1][0], l[1][1], max(1, (len(l[2]) + 1) // 2), k))
    return out


def su_kien(cay):
    """[(tên, đối số)] của OPENSCREEN / CLOSESUBSCREEN / DELAY / CALL."""
    return [(l[1], l[2] if isinstance(l[2], int) else ten(l[2])) for l in duyet(cay) if l[0] == 'sk']


def loai_lenh(cay):
    return {('sk:' + l[1]) if l[0] == 'sk' else l[0] for l in duyet(cay)}


# ------------------------------------------------------------------ 4. mô phỏng
def _khoa(x):
    if x[2] is not None:
        raise KhongMoPhong('địa chỉ bit-trong-word %s' % ten(x))
    return x[:2]


def bien_dich(cay):
    """Cây lệnh -> hàm f(m): chạy trên dict m {(vùng, số): giá trị}, trả danh sách sự kiện."""
    ra = ['def f(m):', ' ev = []']

    def gt(x):
        return repr(x) if isinstance(x, int) else 'm[%r]' % (_khoa(x),)

    def bieu_thuc(e):
        if e[0] == 'v':
            return gt(e[1])
        if e[0] == '+':
            return '(%s + %s)' % (gt(e[1]), gt(e[2]))
        st = []
        for x in e[1]:
            if isinstance(x, str) and x in '+-*/':
                b, a = st.pop(), st.pop()
                st.append('(%s %s %s)' % (a, '//' if x == '/' else x, b))
            else:
                st.append(gt(x))
        if len(st) != 1:
            raise KhongMoPhong('biểu thức lạ')
        return st[0]

    def khoi(ds, lui):
        p = ' ' * lui
        if not ds:
            ra.append(p + 'pass')
        for l in ds:
            k = l[0]
            if k == 'if':
                for i, ((a, op, b, _sg), kh) in enumerate(l[1]):
                    ra.append('%s%s %s %s %s:' % (p, 'if' if i == 0 else 'elif', gt(a), op, gt(b)))
                    khoi(kh, lui + 1)
                if l[2] is not None:
                    ra.append(p + 'else:')
                    khoi(l[2], lui + 1)
            elif k == 'gan':
                ra.append('%sm[%r] = %s' % (p, _khoa(l[1]), bieu_thuc(l[2])))
            elif k == 'bit':
                ra.append('%sm[%r] = %d' % (p, _khoa(l[1]), l[2]))
            elif k == 'fill':
                d = _khoa(l[1])
                ra.append('%s_v = %s' % (p, gt(l[2])))
                ra.append('%sfor _i in range(%d): m[(%r, %d + _i)] = _v' % (p, l[3], d[0], d[1]))
            elif k == 'bmov':
                d, s = _khoa(l[1]), _khoa(l[2])
                ra.append('%s_t = [m[(%r, %d + _i)] for _i in range(%d)]' % (p, s[0], s[1], l[3]))
                ra.append('%sfor _i in range(%d): m[(%r, %d + _i)] = _t[_i]' % (p, l[3], d[0], d[1]))
            elif k == 'sk' and l[1] in ('OPENSCREEN', 'CLOSESUBSCREEN'):
                ra.append('%sev.append((%r, %s))' % (p, l[1], gt(l[2])))
            else:
                raise KhongMoPhong('lệnh %s' % (l[1] if k == 'sk' else k).upper())

    khoi(cay, 1)
    ra.append(' return ev')
    ns = {}
    exec('\n'.join(ra), ns)                                  # nguồn sinh từ số nguyên và địa chỉ đã qua regex
    return ns['f']


def _doc(cay):
    """(hằng số bị so theo ô, ô so với ô khác, ô chỉ đọc ở vế phải)."""
    hang, doi, doc = {}, set(), set()
    for a, _op, b, _sg in dieu_kien(cay):
        ia, ib = isinstance(a, int), isinstance(b, int)
        if not ia and ib:
            hang.setdefault(_khoa(a), set()).add(b)
        elif ia and not ib:
            hang.setdefault(_khoa(b), set()).add(a)
        elif not ia and not ib:
            doi |= {_khoa(a), _khoa(b)}
    for l in duyet(cay):
        if l[0] == 'gan':
            e = l[2]
            xs = [e[1]] if e[0] == 'v' else ([e[1], e[2]] if e[0] == '+' else [x for x in e[1] if not isinstance(x, str)])
            doc |= {_khoa(x) for x in xs if not isinstance(x, int)}
        elif l[0] == 'fill' and not isinstance(l[2], int):
            doc.add(_khoa(l[2]))
        elif l[0] == 'bmov':
            s = _khoa(l[2])
            doc |= {(s[0], s[1] + i) for i in range(l[3])}
        elif l[0] == 'sk' and not isinstance(l[2], int):
            doc.add(_khoa(l[2]))
    return hang, doi, doc


def mien(cays, them=None):
    """Miền thử của từng ô đầu vào. Ô trong điều kiện: c−1, c, c+1 quanh mỗi hằng số (coil: 0/1). Ô chỉ đọc ở vế phải:
    MỘT giá trị riêng cho từng ô (để hai nguồn khác nhau không ra cùng số). 'them' = miền do đặc tả khai thêm."""
    hang, doi, doc = {}, set(), set()
    for c in cays:
        h, d, r = _doc(c)
        for k, v in h.items():
            hang.setdefault(k, set()).update(v)
        doi |= d
        doc |= r
    D = {}
    for k, cs in hang.items():
        s = {x for c in cs for x in (c - 1, c, c + 1) if x >= 0}
        D[k] = s
    for k in doi:
        D.setdefault(k, set()).update((0, 1, 2))
    for k, v in (them or {}).items():
        D.setdefault(k, set()).update(v)
    for k in list(D):
        if k[0].endswith('@B'):
            D[k] = {0, 1}
    for i, k in enumerate(sorted(doc - set(D))):
        D[k] = {1000 + 7 * i}
    n = 1
    for v in D.values():
        n *= len(v)
    if n > TRAN_BANG:
        raise KhongMoPhong('bảng chân trị %d tổ hợp > %d' % (n, TRAN_BANG))
    return {k: sorted(v) for k, v in sorted(D.items())}


def _ta(m0):
    return ', '.join('%s=%d' % (ten(k), v) for k, v in sorted(m0.items()) if v < 1000)


def bo_ghi(cay, ks):
    """Bản sao cây lệnh sau khi BỎ các lệnh ghi vào ô thuộc ks. Lệnh ghi dải phủ cả ô trong ks lẫn ô ngoài -> KhongMoPhong."""
    out = []
    for l in cay:
        if l[0] == 'if':
            out.append(['if', [(dk, bo_ghi(kh, ks)) for dk, kh in l[1]], None if l[2] is None else bo_ghi(l[2], ks)])
            continue
        ds = dich_ghi([l])
        if ds:
            trong = {k[:2] for k in ks if phu(ds[0], k)}
            if trong:
                if len(trong) != ds[0][2]:
                    raise KhongMoPhong('lệnh %s ghi dải %s (%d ô) phủ cả ô được đổi lẫn ô khác' % (ds[0][3].upper(), ten(ds[0][:2]), ds[0][2]))
                continue
        out.append(l)
    return out


def so_hanh_vi(cay_cu, cay_moi, duoc_doi=(), dac_ta=None, toi_da=4):
    """Chạy hết bảng chân trị. Trả (lỗi, số tổ hợp).
    (a) PHẦN GIỮ NGUYÊN: bỏ ở CẢ HAI bản các lệnh ghi vào ô thuộc duoc_doi, phần còn lại phải ra cùng giá trị ở mọi ô và cùng
        dãy sự kiện với mọi tổ hợp đầu vào — tức mọi lệnh ngoài phần được đổi còn nguyên cả điều kiện bao quanh nó.
        (So giá trị cuối của hai bản đầy đủ thì sai: bản gốc tự ghi W40001 = 0 rồi mới tính B4 từ W40001.)
    (b) PHẦN ĐƯỢC ĐỔI: có dac_ta thì ô do đặc tả quản phải ra đúng giá trị đặc tả trên bản mới ĐẦY ĐỦ (không ghi = sai)."""
    ks = [dia_chi_(k) for k in duoc_doi]
    f_cu, f_moi = bien_dich(bo_ghi(cay_cu, ks)), bien_dich(bo_ghi(cay_moi, ks))
    dt = DAC_TA[dac_ta] if dac_ta else None
    f_day = bien_dich(cay_moi) if dt else None
    D = mien([cay_cu, cay_moi], dt['vao'] if dt else None)
    kd = list(D)
    loi, n = [], 0
    for to_hop in itertools.product(*D.values()):
        n += 1
        m0 = dict(zip(kd, to_hop))
        m1, m2 = dict(m0), dict(m0)
        try:
            e1, e2 = f_cu(m1), f_moi(m2)
            if dt:
                m3 = dict(m0)
                f_day(m3)
        except (KeyError, ZeroDivisionError) as e:
            raise KhongMoPhong('không chạy được: %r' % (e,))
        if dt:
            mong, _ev = dt['ham'](m0)
            for k, v in mong.items():
                if m3.get(k) != v and len(loi) < toi_da:
                    loi.append('%s ra %s, đặc tả %s đòi %d khi %s' % (ten(k), m3.get(k, 'không ghi'), dac_ta, v, _ta(m0)))
            for b, s in dt.get('guong', ()):                # L46: ô gương phải ra ĐÚNG giá trị ô gốc (cả hai không ghi cũng được)
                if m3.get(s, 'không ghi') != m3.get(b, 'không ghi') and len(loi) < toi_da:
                    loi.append('%s ra %s, đặc tả %s đòi bằng %s (= %s) khi %s' % (ten(s), m3.get(s, 'không ghi'), dac_ta, ten(b),
                                                                             m3.get(b, 'không ghi'), _ta(m0)))
        if e1 != e2 and len(loi) < toi_da:
            loi.append('sự kiện khác bản gốc (%s ≠ %s) khi %s' % (e2, e1, _ta(m0)))
        if m1 != m2 and len(loi) < toi_da:
            k = sorted(x for x in set(m1) | set(m2) if m1.get(x) != m2.get(x))[0]
            loi.append('%s ra %s, bản gốc ra %s khi %s (lệnh ngoài phần được đổi đã khác)' % (ten(k), m2.get(k, 'không ghi'), m1.get(k, 'không ghi'), _ta(m0)))
        if len(loi) >= toi_da:
            break
    return loi, n


def theo_dac_ta(cay_moi, dac_ta, toi_da=4):
    """Macro viết mới hoàn toàn (đặc tả 'đóng'): mọi ô cuối và dãy sự kiện phải đúng đặc tả ở mọi tổ hợp đầu vào."""
    dt = DAC_TA[dac_ta]
    f = bien_dich(cay_moi)
    D = mien([cay_moi], dt['vao'])
    ks = list(D)
    loi, n = [], 0
    for to_hop in itertools.product(*D.values()):
        n += 1
        m0 = dict(zip(ks, to_hop))
        m2 = dict(m0)
        try:
            ev = f(m2)
        except (KeyError, ZeroDivisionError) as e:
            raise KhongMoPhong('không chạy được: %r' % (e,))
        mong, ev_mong = dt['ham'](m0)
        sai = [k for k in set(m2) | set(mong) if m2.get(k) != mong.get(k, m0.get(k))]
        if sai:
            k = sorted(sai)[0]
            loi.append('%s ra %s, đặc tả %s đòi %s khi %s' % (ten(k), m2.get(k), dac_ta, mong.get(k, m0.get(k)), _ta(m0)))
        elif ev != ev_mong:
            loi.append('sự kiện %s, đặc tả %s đòi %s khi %s' % (ev, dac_ta, ev_mong, _ta(m0)))
        if len(loi) >= toi_da:
            break
    return loi, n


# ------------------------------------------------------------------ đặc tả Phụ lục C.5 (bản Rev 5 đã duyệt ở G0b)
# L46 (đo panel thật): đèn / khoá đọc coil {Link2}1@Bn do MACRO HMI ghi luôn ra 0 -> mỗi cờ HMI có ô gương nội bộ $9(20+n), phần tử
# đọc '$9(20+n).0'. Board chỉ ghi B1, B2, B6 (firmware Define.h:918-923) — các cờ đó giữ nguyên.
CO_HMI_L46 = (3, 4, 5, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19)


def _W(n):
    return ('{Link2}1@W', n)


def _B(n):
    return ('{Link2}1@B', n)


def _c5_nen(m):
    """Macro nền (C.5 dòng 111–118 + R-MOD-06): CHỈ TÍNH KHOÁ. B3 khoá chiều bật START · B5 bit chế độ · B12 khoá đổi
    chế độ khi đang có mẻ · B13 khoá ô gas khi nguồn gas là hồ sơ (W40015 = 2) · B14 gió / trống đang chạy theo hồ sơ =
    tự động VÀ đã nạp (W40082 ≠ 0) VÀ chưa xả (W40083 = 0) — NGU-NGHIA mục 8, ĐNTĐ-23 (L27)."""
    if m[_W(40001)] == 0:
        b3 = 1 if (m[_W(40023)] == 1 and m[_W(40119)] != 1) else int(m[_W(40008)] != 0)
    else:
        b3 = 0
    b14 = int(m[_W(40023)] == 1 and m[_W(40082)] != 0 and m[_W(40083)] == 0)
    # L29 (vòng sửa G3): coil hiển thị — B15/B16 lý do khoá START (B3 = B15 hoặc B16, ĐNTĐ-29); B17 hồ sơ lỗi giữa mẻ tự động
    # (ĐNTĐ-33 a); B18 / B19 chấm mốc TP / Xả (ĐNTĐ-33 c)
    ranh, tu_dong, chua_nap = m[_W(40001)] == 0, m[_W(40023)] == 1, m[_W(40119)] != 1
    b15 = int(ranh and tu_dong and chua_nap)
    b16 = int(ranh and m[_W(40008)] != 0 and not b15)
    b17 = int(not ranh and tu_dong and chua_nap)
    return {_B(3): b3, _B(5): int(m[_W(40023)] == 1), _B(12): int(m[_W(40001)] == 1), _B(13): int(m[_W(40015)] == 2), _B(14): b14,
            _B(15): b15, _B(16): b16, _B(17): b17, _B(18): int(m[_W(40070)] != 0), _B(19): int(m[_W(40083)] != 0)}, None


def _c5_nen_l42(m):
    """L42 (ĐNTĐ-61): như C5-nen + đèn cân thấp W40124 = 1 khi và chỉ khi W40084 < 2400 (×100 kg = 24 kg, LOADER_MIN_NETW
    Config.h:274-275; v26: < 45 — sai thang)."""
    r, ev = _c5_nen(m)
    r = dict(r)
    r[_W(40124)] = int(m[_W(40084)] < 2400)
    return r, ev


def _c5_start(m):
    """Nút START (C.5 dòng 121–129): từ chối bật khi AUTO chưa nạp hồ sơ · hỏi ghi đè khi rang thường có ô hồ sơ ·
    bấm dừng (W40151 = 0) thì W40001 = 0."""
    s151, s1, ev = m[_W(40151)], m[_W(40001)], []
    if s151 == 1:
        if m[_W(40023)] == 1 and m[_W(40119)] != 1:
            s151 = 0
        elif m[_W(40023)] == 0 and m[_W(40016)] > 0 and s1 == 0:
            ev.append(('OPENSCREEN', 16))
            s151 = 0
        else:
            s1 = 1
    if s151 == 0:
        s1 = 0
    return {_W(40151): s151, _W(40001): s1}, ev


DAC_TA = {
    'C5-nen': {'ham': _c5_nen, 'ra': (_B(3), _B(5), _B(12), _B(13), _B(14), _B(15), _B(16), _B(17), _B(18), _B(19)),
               'vao': {_W(40001): (0, 1, 2), _W(40023): (0, 1, 2), _W(40119): (0, 1, 2), _W(40008): (0, 1, 2), _W(40015): (1, 2, 3),
                       _W(40082): (0, 1), _W(40083): (0, 1), _W(40070): (0, 1)}},   # chỉ phân biệt = 0 / ≠ 0 (ĐNTĐ-23, L29); miền nhỏ để bảng không vượt trần
    'C5-nen-L42': {'ham': _c5_nen_l42, 'ra': (_B(3), _B(5), _B(12), _B(13), _B(14), _B(15), _B(16), _B(17), _B(18), _B(19), _W(40124)),
                   'vao': {_W(40001): (0, 1, 2), _W(40023): (0, 1, 2), _W(40119): (0, 1, 2), _W(40008): (0, 1, 2), _W(40015): (1, 2, 3),
                           _W(40082): (0, 1), _W(40083): (0, 1), _W(40070): (0, 1)}},   # miền W40084 tự sinh từ hằng số 45 / 2400 (±1)
    'C5-nen-L46': {'ham': _c5_nen_l42, 'guong': tuple((_B(n), ('$', 920 + n)) for n in CO_HMI_L46),
                   'ra': (_B(3), _B(5), _B(12), _B(13), _B(14), _B(15), _B(16), _B(17), _B(18), _B(19), _W(40124)),
                   'vao': {_W(40001): (0, 1, 2), _W(40023): (0, 1, 2), _W(40119): (0, 1, 2), _W(40008): (0, 1, 2), _W(40015): (1, 2, 3),
                           _W(40082): (0, 1), _W(40083): (0, 1), _W(40070): (0, 1)}},   # như C5-nen-L42 + mọi cờ HMI Bn có gương $9(20+n)
    'C5-start': {'ham': _c5_start, 'ra': (_W(40151), _W(40001)), 'su_kien': (('OPENSCREEN', 16),),
                 'vao': {_W(40151): (0, 1, 2), _W(40023): (0, 1, 2), _W(40119): (0, 1, 2), _W(40016): (0, 1, 2), _W(40001): (0, 1, 2)}},
}


# ------------------------------------------------------------------ luật của danh sách cho phép
def kiem(luat, cu, moi, co=None):
    """Kiểm một macro ĐÃ ĐỔI theo luật của mục cho phép. cu, moi = dòng đã dịch [(mã, chuỗi, cờ)]. Trả danh sách lỗi.

    Luật (ít nhất một trong ba nhóm, thiếu là chặn):
      chi_noi_cuoi + duoc_ghi [+ su_kien]   phần đầu trùng TỪNG BYTE bản gốc; phần nối chỉ ghi vào các dải đã khai
      dac_ta_dong                           macro viết mới: chỉ ghi các ô của đặc tả, hành vi đúng đặc tả ở mọi tổ hợp
      cam_ghi / phai_ghi / duoc_doi / dac_ta   macro sửa: không lệnh nào ghi (kể cả dải) vào ô cấm; ô ngoài duoc_doi giữ
                                            nguyên hành vi bản gốc; ô của đặc tả ra đúng đặc tả
    """
    loi = khop_chu_va_ma(moi, co)
    if loi:
        return loi[:4]
    try:
        cay_cu, cay_moi = phan_tich(chu(cu)), phan_tich(chu(moi))
    except LoiMacro as e:
        return ['macro không phân tích được: %s' % e]
    try:
        if luat.get('chi_noi_cuoi'):
            if moi[:len(cu)] != cu:
                return ['không chỉ nối cuối: %d dòng đầu khác bản gốc (so cả mã, toán hạng, cờ)'
                        % (sum(1 for x, y in zip(cu, moi) if x != y) + max(0, len(cu) - len(moi)))]
            try:
                duoi = phan_tich(chu(moi[len(cu):]))
            except LoiMacro as e:
                return ['phần nối cuối không tự cân IF/ENDIF: %s' % e]
            ds = [dai(x) for x in luat.get('duoc_ghi', [])]
            for d in dich_ghi(duoi):
                if not trong_dai(d, ds):
                    loi.append('phần nối cuối ghi %s (%d ô, lệnh %s) ngoài dải được khai' % (ten(d[:2]), d[2], d[3].upper()))
            cho = {tuple(x) for x in luat.get('su_kien', [])}
            for sk in su_kien(duoi):
                if sk not in cho:
                    loi.append('phần nối cuối có %s(%s) ngoài danh sách' % sk)
            la = loai_lenh(duoi) & {'goto', 'label', 'end'}
            if la:
                loi.append('phần nối cuối có lệnh nhảy %s' % sorted(la))
            return loi[:6]
        if luat.get('dac_ta_dong'):
            dt = DAC_TA[luat['dac_ta_dong']]
            ds = [(k[0], k[1], 1) for k in dt['ra']]
            for d in dich_ghi(cay_moi):
                if not trong_dai(d, ds):
                    loi.append('ghi %s (%d ô, lệnh %s) ngoài đặc tả %s' % (ten(d[:2]), d[2], d[3].upper(), luat['dac_ta_dong']))
            for sk in su_kien(cay_moi):
                if sk not in dt.get('su_kien', ()):
                    loi.append('%s(%s) ngoài đặc tả %s' % (sk + (luat['dac_ta_dong'],)))
            if not loi:
                loi, _n = theo_dac_ta(cay_moi, luat['dac_ta_dong'])
            return loi[:6]
        if not any(k in luat for k in ('cam_ghi', 'duoc_doi', 'dac_ta')):
            return ['mục cho phép không có luật nội dung cho macro này (đóng khi không chắc)']
        ghi = dich_ghi(cay_moi)
        for a in luat.get('cam_ghi', []):
            k = dia_chi(a)
            for d in ghi:
                if phu(d, k):
                    loi.append('có lệnh %s ghi %s (%d ô) chạm ô cấm %s' % (d[3].upper(), ten(d[:2]), d[2], a))
        for a in luat.get('phai_ghi', []):
            k = dia_chi(a)
            if not any(phu(d, k) for d in ghi):
                loi.append('không lệnh nào ghi %s (chú thích không tính)' % a)
        if not loi:
            l2, _n = so_hanh_vi(cay_cu, cay_moi, luat.get('duoc_doi', []), luat.get('dac_ta'))
            loi += l2
        return loi[:6]
    except KhongMoPhong as e:
        return ['không kiểm được hành vi: %s' % e]
    except LoiMacro as e:
        return ['luật hoặc macro sai dạng: %s' % e]


def cung_tac_dung(a, b):
    """Hai macro (dòng đã dịch) có cùng dãy lệnh không — bỏ dòng trống, chú thích, cờ."""
    return chuan_hoa(a) == chuan_hoa(b)
