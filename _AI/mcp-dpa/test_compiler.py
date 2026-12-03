# -*- coding: utf-8 -*-
"""Bien dich lai MOI dong macro trong cac file that -> so tung byte voi ban goc.

Dat = ma lenh + 5 chuoi trung khop. Co (12 byte) thong ke rieng: file that co
lan ca '0101..' va '0000..' cho CUNG 1 cau lenh (xem dpa_macro_compiler).
"""
import collections
import glob
import sys

import dpa_core as c
import dpa_macro_compiler as mc
import dpa_writer as w

FILES = ([r"F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-ALS-0926-warm-up-noVR.dpa"]
         + glob.glob(r"F:/File-Manual/**/*.dpa", recursive=True)
         + glob.glob(r"C:/Users/truon/Desktop/GATE_DIASCREEN/*.dpa"))


def _eq(x):
    """So 'tuong duong': bo dem byte 0 ('$10' file cu) + bo cach trong hau to."""
    return x.rstrip(bytes(1)).replace(b", ", b",")


def main():
    ok = bad = unsup = flag_ok = blocks_ok = blocks = equiv = 0
    miss = collections.Counter()
    ex = {}
    for f in FILES:
        h, ini = w.decode(f)
        for mb in c.macro_blocks(ini):
            blocks += 1
            text = "\n".join("" if s is None else s[0].decode("latin1")
                             for _, s, _ in mb["lines"])
            all_ok = True
            for code, s, fl in mb["lines"]:
                src = "" if s is None else s[0].decode("latin1")
                try:
                    c2, s2, f2 = mc.compile_line(src)
                except mc.MacroCompileError as e:
                    unsup += 1
                    all_ok = False
                    miss["(chua ho tro) " + code.hex()] += 1
                    ex.setdefault("(chua ho tro) " + code.hex(), str(e))
                    continue
                if c2 == code and s2 == s:
                    ok += 1
                    flag_ok += (f2 == fl)
                elif (c2 == code and s2 is not None and s is not None
                      and [_eq(x) for x in s2] == [_eq(x) for x in s]):
                    # bien the file cu: '$10' dem byte 0 toi 257, hau to 'a,b,-'
                    # khong cach - cung nghia, khong suy ra duoc tu cau lenh
                    ok += 1
                    equiv += 1
                else:
                    bad += 1
                    all_ok = False
                    miss[code.hex()] += 1
                    ex.setdefault(code.hex(), (src, [x.decode("latin1") for x in (s or [])],
                                               c2.hex(), [x.decode("latin1") for x in (s2 or [])]))
            if all_ok:
                try:
                    mc.compile_text(text)
                    blocks_ok += 1
                except mc.MacroCompileError as e:
                    miss["(khoi) " + str(e)[:60]] += 1
    tot = ok + bad + unsup
    print("dong: %d | trung byte (ma+chuoi): %d (%.2f%%) | sai: %d | chua ho tro: %d"
          % (tot, ok, 100.0 * ok / tot, bad, unsup))
    print("trong do tuong duong (bien the file cu): %d" % equiv)
    print("co 12 byte trung: %d/%d (%.1f%%)" % (flag_ok, ok, 100.0 * flag_ok / max(1, ok)))
    print("khoi macro bien dich tron ven: %d/%d" % (blocks_ok, blocks))
    for k, n in miss.most_common(20):
        print("  ", n, k, str(ex.get(k, ""))[:300])
    rt = roundtrip(FILES[0])
    sys.exit(0 if bad == 0 and unsup == 0 and rt else 1)


def roundtrip(path):
    """Moi macro cua 1 file: doc ra chu -> dpa_macro_write ghi de -> so lai."""
    import t_alarm_macro as tam
    h, ini = w.decode(path)
    where = []
    for mb in c.macro_blocks(ini):
        o, key = mb["owner"], mb["key"]
        if key.startswith("SubMacro"):
            where.append(dict(sub=int(key[8:11])))
        elif o["section"] == "Application":
            where.append(dict(kind=key[:-3]))
        elif o["section"] == "Screen":
            where.append(dict(sid=o["screen"], kind=key[:-3]))
        else:
            where.append(dict(sid=o["screen"], index=o["element"], kind=key[:-3]))
    before = [(mb["key"], [(cd, s) for cd, s, _ in mb["lines"]]) for mb in c.macro_blocks(ini)]
    cur = ini
    for loc in where:
        a, b, key = tam._macro_span(cur, **loc)
        text = mc.decompile(cur[a:b][cur[a:b].index(b"\r\n") + 2:])
        cur, _ = tam.op_macro_write(cur, text, **loc)
    after = [(mb["key"], [(cd, s) for cd, s, _ in mb["lines"]]) for mb in c.macro_blocks(cur)]

    def norm(bl):
        return [(k, [(cd, None if s is None else [_eq(x) for x in s]) for cd, s in ls])
                for k, ls in bl]
    same = norm(before) == norm(after)
    errs = w.structure_errors(cur)
    print("khu hoi dpa_macro_write: %d macro ghi lai | noi dung trung: %s | cau truc: %s"
          % (len(where), same, "OK" if not errs else errs[:3]))
    return same and not errs


if __name__ == "__main__":
    main()
