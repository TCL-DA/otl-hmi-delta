"""Bien dich macro DOPSoft/DIAScreen: van ban -> dong nhi phan (va nguoc lai).

Luat hoc tu 11 file that (xem test_compiler.py): moi lenh = 1 ma 4 byte co dinh,
5 chuoi [cau lenh goc, toan hang 1..4], toan hang bo trong = 'VarN'.
Cau lenh goc giu NGUYEN khoang trang/tab thut dau dong (DIAScreen luu y nguyen).

Chi nhan cac dang lenh DA GAP trong file that. Lenh la -> bao loi, khong doan.
"""
import re
import struct

import dpa_parser as dpa

HDR = dpa.MACRO_HDR
# 12 byte co: dang pho bien nhat; byte 8 = 1 khi co '(SIGNED)'
FLAGS = bytes.fromhex("010101010000000000000000")
FLAGS_SIGNED = bytes.fromhex("010101010000000001000000")
# FMOV (so thuc, 2 word) dung co khac: byte 4 va byte 8 deu = 1
FLAGS_FMOV = bytes.fromhex("010101010100000001000000")

CMP = {"==": 0x48, "!=": 0x49, ">": 0x4A, ">=": 0x4B, "<": 0x4C, "<=": 0x4D}
CMP_SEEN_ELSEIF = {"==": 0x52}          # chi '==' da gap o ELSEIF
SIMPLE = {"ENDIF": "0000005d", "ELSE": "0000005c", "END": "0000001a"}
ONE_ARG = {"OPENSCREEN": "25020184", "CLOSESUBSCREEN": "25020185",
           "DELAY": "14020135", "BITON": "0a00011b", "BITOFF": "0a00011c"}
ADDR = r"(?:\{Link\d+\}\d+@[A-Za-z]+\d+(?:\.\d+)?|\$M?\d+(?:\.\d+)?)"
VAL = r"(?:%s|-?\d+)" % ADDR
# Bien he thong cua macro (09/10/2026, doc tu HMI_AThanh.dpa cua Sang + T-USER3 chay that): DIAScreen luu toan hang IN HOA,
# cung ma lenh IF / BMOV thuong. Chi nhan dang DA GAP: 'IF CurrentUserLevel == n' va 'BMOV(dich, ACCOUNT, n)'.
SYSVAR = r"(?:CurrentUserLevel|ACCOUNT)"


class MacroCompileError(Exception):
    pass


def _up(a):
    """Toan hang trong IF/ELSEIF/bieu thuc: DIAScreen viet '{LINK2}' IN HOA; bien he thong cung IN HOA."""
    if re.fullmatch(SYSVAR, a, re.I):
        return a.upper()
    return re.sub(r"\{link(\d+)\}", lambda m: "{LINK%s}" % m.group(1), a, flags=re.I)


def _line(code, src, ops, signed=False):
    ops = list(ops) + [None] * (4 - len(ops))
    ops = [("Var%d" % (i + 1)) if o is None else o for i, o in enumerate(ops)]
    return (bytes.fromhex(code), [src.encode("latin1")] + [o.encode("latin1") for o in ops],
            FLAGS_SIGNED if signed else FLAGS)


def _rpn(expr):
    """Bieu thuc trung to -> hau to 'a, b, -, c, /' (dung dang DIAScreen luu)."""
    toks = re.findall(ADDR + r"|\d+|[()+\-*/]", expr)
    if "".join(toks) != re.sub(r"\s+", "", expr):
        raise MacroCompileError("Bieu thuc co ky tu la: %s" % expr)
    prec = {"+": 1, "-": 1, "*": 2, "/": 2}
    out, st = [], []
    for t in toks:
        if t in prec:
            while st and st[-1] in prec and prec[st[-1]] >= prec[t]:
                out.append(st.pop())
            st.append(t)
        elif t == "(":
            st.append(t)
        elif t == ")":
            while st and st[-1] != "(":
                out.append(st.pop())
            if not st:
                raise MacroCompileError("Ngoac lech: %s" % expr)
            st.pop()
        else:
            out.append(_up(t))
    while st:
        if st[-1] == "(":
            raise MacroCompileError("Ngoac lech: %s" % expr)
        out.append(st.pop())
    return ", ".join(out)


def compile_line(src):
    """1 dong van ban -> (ma 4 byte, [5 chuoi] | None, co 12 byte | None)."""
    s = src.rstrip("\r\n")
    t = s.strip()
    signed = bool(re.search(r"\(SIGNED\)\s*$", t, re.I))
    core = re.sub(r"\s*\(SIGNED\)\s*$", "", t, flags=re.I)
    if not t:
        return (bytes.fromhex("00000067"), None, None)
    if t.startswith("#"):
        # toan hang 2 = cau chu thich da gop dau cach + bo khoang trang cuoi
        norm = re.sub(" +", " ", s).rstrip()
        return (bytes.fromhex("00000034"),
                [s.encode("latin1"), b"", norm.encode("latin1"), b"", b""], FLAGS)
    u = core.upper()
    if u in SIMPLE:
        return _line(SIMPLE[u], s, [])
    m = re.fullmatch(r"(IF|ELSEIF)\s+(%s)\s*(==|!=|>=|<=|>|<)\s*(%s)\s+THEN\s+GOTO\s+LABEL\s+(\d+)"
                     % (VAL, VAL), core, re.I)
    if m:
        if m.group(1).upper() != "IF" or m.group(3) != "==":
            raise MacroCompileError("Chi ho tro 'IF a == b THEN GOTO LABEL n' (da gap): %s" % t)
        return _line("140e070a", s, [_up(m.group(2)), _up(m.group(4)), m.group(5)], signed)
    m = re.fullmatch(r"IF\s+(CurrentUserLevel)\s*(==)\s*(\d+)", core, re.I)
    if m:
        return _line("%08x" % (0x140e0300 | CMP["=="]), s, [_up(m.group(1)), m.group(3)])
    m = re.fullmatch(r"(IF|ELSEIF)\s+(%s)\s*(==|!=|>=|<=|>|<)\s*(%s)" % (VAL, VAL), core, re.I)
    if m:
        kw, op = m.group(1).upper(), m.group(3)
        if kw == "ELSEIF" and op not in CMP_SEEN_ELSEIF:
            raise MacroCompileError("ELSEIF chi moi gap '==' - dung IF long nhau: %s" % t)
        code = 0x140e0300 | (CMP[op] if kw == "IF" else CMP_SEEN_ELSEIF[op])
        return _line("%08x" % code, s, [_up(m.group(2)), _up(m.group(4))], signed)
    m = re.fullmatch(r"LABEL\s+(\d+)", core, re.I)
    if m:
        return _line("10020115", s, [m.group(1)])
    m = re.fullmatch(r"CALL\s+(\d+)", core, re.I)
    if m:
        return _line("14020116", s, [m.group(1)])
    # co hoac khong co ngoac: 'OPENSCREEN(17)' / 'OPENSCREEN 17' deu gap trong file that
    m = (re.fullmatch(r"(OPENSCREEN|CLOSESUBSCREEN|DELAY|BITON|BITOFF)\s*\(\s*(%s)\s*\)" % VAL,
                      core, re.I)
         or re.fullmatch(r"(OPENSCREEN|CLOSESUBSCREEN|DELAY|BITON|BITOFF)\s+(%s)" % VAL, core, re.I))
    if m:
        return _line(ONE_ARG[m.group(1).upper()], s, [m.group(2)])
    m = re.fullmatch(r"BMOV\s*\(\s*(%s)\s*,\s*(ACCOUNT)\s*,\s*(\d+)\s*\)" % ADDR, core, re.I)
    if m:
        return _line("0506071f", s, [m.group(1), "ACCOUNT", m.group(3)])
    m = re.fullmatch(r"(BMOV|FILL)\s*\(\s*(%s)\s*,\s*(%s)\s*,\s*(\d+)\s*\)" % (VAL, VAL), core, re.I)
    if m:
        code = "0506071f" if m.group(1).upper() == "BMOV" else "04070720"
        return _line(code, s, [m.group(2), m.group(3), m.group(4)])
    m = re.fullmatch(r"(%s)\s*=\s*GETSYSTEMTIME" % ADDR, core, re.I)
    if m:
        return _line("04000137", s, [m.group(1)])
    # FMOV: 1 so thuc chiem 2 word. Khung tu repo Sang, doc tu HMISiloFinal.dpa (01/10/2026)
    m = re.fullmatch(r"(%s)\s*=\s*FMOV\s*\(\s*(%s)\s*\)\s*\(Signed DW\)" % (ADDR, VAL),
                     core, re.I)
    if m:
        a, b = m.group(1), m.group(2)
        src2 = "%s = FMOV(%s) (Signed DW)" % (a, b)
        return (bytes.fromhex("25010341"),
                [src2.encode("latin1"), a.encode("latin1"), b.encode("latin1"),
                 b"Var3", b"Var4"], FLAGS_FMOV)
    # FILLASC: do chuoi vao cac word lien tiep. Toan hang 3,4 de RONG (khong phai VarN)
    m = re.fullmatch(r'FILLASC\s*\(\s*(%s)\s*,\s*"([^"]*)"\s*\)' % ADDR, core, re.I)
    if m:
        a, txt = m.group(1), m.group(2)
        src2 = 'FILLASC(%s,"%s")' % (a, txt)
        return (bytes.fromhex("04000321"),
                [src2.encode("latin1"), a.encode("latin1"), txt.encode("latin1"), b"", b""],
                FLAGS)
    m = re.fullmatch(r"(%s)\s*=\s*(%s)\s*\+\s*(%s)" % (ADDR, VAL, VAL), core)
    if m:
        return _line("240f0700", s, [m.group(1), m.group(2), m.group(3)], signed)
    m = re.fullmatch(r"(%s)\s*=\s*(%s)" % (ADDR, VAL), core)
    if m:
        return _line("2507031e", s, [m.group(1), m.group(2)], signed)
    m = re.fullmatch(r"(%s)\s*=\s*(.+)" % ADDR, core)
    if m:
        return (bytes.fromhex("0500008e"),
                [s.encode("latin1"), _up(m.group(1)).encode("latin1"),
                 _rpn(m.group(2)).encode("latin1"), b"", b""],
                FLAGS_SIGNED if signed else FLAGS)
    raise MacroCompileError("Chua ho tro dong: %r" % t)


def check_structure(lines):
    """IF/ENDIF can bang, GOTO co LABEL, END o cuoi neu dung LABEL."""
    depth, labels, gotos, probs = 0, set(), set(), []
    for n, t in enumerate(lines, 1):
        u = t.strip().upper()
        if re.match(r"IF\b", u) and "THEN GOTO" not in u:
            depth += 1
        elif u.startswith("ENDIF"):
            depth -= 1
            if depth < 0:
                probs.append("dong %d: ENDIF thua" % n)
                depth = 0
        elif re.match(r"(ELSEIF|ELSE)\b", u) and depth == 0:
            probs.append("dong %d: %s ngoai IF" % (n, u.split()[0]))
        m = re.match(r"LABEL\s+(\d+)", u)
        if m:
            labels.add(m.group(1))
        m = re.search(r"GOTO\s+LABEL\s+(\d+)", u)
        if m:
            gotos.add(m.group(1))
    if depth:
        probs.append("thieu %d ENDIF" % depth)
    for g in sorted(gotos - labels):
        probs.append("GOTO LABEL %s nhung khong co LABEL %s" % (g, g))
    return probs


def compile_text(text):
    """Nhieu dong -> body nhi phan day du (co header). Loi -> MacroCompileError."""
    src = text.replace("\r\n", "\n").split("\n")
    # chi bo 1 dong rong do '\n' cuoi van ban; dong trong CO CHU Y (DIAScreen luu
    # dong trong cuoi macro) phai giu de doc ra - ghi lai trung nguyen
    if len(src) > 1 and src[-1] == "":
        src.pop()
    probs = check_structure(src)
    if probs:
        raise MacroCompileError("Cau truc sai: %s" % "; ".join(probs))
    lines = []
    for n, s in enumerate(src, 1):
        try:
            lines.append(compile_line(s))
        except MacroCompileError as e:
            raise MacroCompileError("Dong %d: %s" % (n, e))
    return build(lines), len(lines)


def build(lines):
    parts = [HDR]
    for code, strs, flags in lines:
        parts.append(code)
        if strs is not None:
            for x in strs:
                parts.append(struct.pack("<I", len(x)) + x)
            parts.append(flags)
        parts.append(b"\r\n")
    return b"".join(parts)


def decompile(body):
    """Body nhi phan -> van ban (dung de sua roi bien dich lai)."""
    # moi dong KET THUC bang '\n' -> dong trong o cuoi van giu duoc khi bien dich lai
    return "".join(("" if s is None else s[0].decode("latin1")) + "\n"
                   for _, s, _ in dpa.macro_parse(body))
