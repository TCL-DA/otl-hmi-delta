"""Nhom CANH BAO + MACRO."""
import re

import dpa_parser as dpa
import dpa_writer as dpw
from dpa_core import (tool, optool, group, ini_of, macro_blocks, src_lines,
                      rewrite_macro_lines, write_csv, read_csv, sec_edit, set_many,
                      ADDR_RX, addr_key, _int, S, I, B, O, A_I, SCR)

group("canh-bao")
EX = {"path": "{SRC}"}


def _alarms(path):
    return dpa.alarms(dpa.load(path))


def _entry(blk, no):
    """(dau, cuoi) 1 muc canh bao: tu 'AlarmEnableNNN=' toi het 'AlarmGroup0NNN=..'."""
    k = "%03d" % int(no)
    a = blk.find(("\r\nAlarmEnable%s=" % k).encode())
    if a < 0:
        raise dpw.DpaWriteError("Khong co canh bao so %s" % no)
    g = re.compile(("\r\nAlarmGroup0%s=[^\r\n]*\r\n" % k).encode()).search(blk, a)
    if not g:
        raise dpw.DpaWriteError("Muc canh bao %s thieu AlarmGroup" % no)
    return a + 2, g.end()


def _renumber(entry, old, new):
    """Doi so trong TEN khoa (bo qua chuoi UTF-16 di kem)."""
    out, i = [], 0
    o, n = "%03d" % int(old), "%03d" % int(new)
    while i < len(entry):
        j = entry.find(b"\r\n", i)
        j = len(entry) if j < 0 else j
        line = entry[i:j]
        k, eq, v = line.partition(b"=")
        key = k.decode("latin1")
        nk = re.sub(r"^([A-Za-z]+)(0?)" + o, lambda m: m.group(1) + m.group(2) + n, key)
        out.append(nk.encode("latin1") + eq + v + b"\r\n")
        i = j + 2
        if key.startswith("w") and "Len" in key and v.isdigit():
            out.append(entry[i:i + int(v) + 2])
            i += int(v) + 2
    return b"".join(out)


@tool("dpa_alarm_find", "Tim canh bao theo chu (Anh/Viet) hoac dia chi.",
      {"query": S}, ["path", "query"], example={"path": "{SRC}", "query": "burner"})
def alarm_find(path, query):
    q = query.lower()
    return {"alarms": [a for a in _alarms(path)
                       if q in (" ".join(a["messages"]) + " " + a["addr"]).lower()]}


def _trig(blk, k):
    g = lambda key: dpw.getk(blk, key)
    return {"fmt": g("AlarmTriggerFmt" + k), "count": g("AlarmTriggerCount" + k),
            "operator": g("AlarmTriggerOperator%s-001" % k),
            "min": g("AlarmTriggerMin%s-001" % k), "max": g("AlarmTriggerMax%s-001" % k),
            "color": g("AlarmColor" + k), "category": g("AlarmCategory" + k)}


@tool("dpa_alarm_triggers", "Dieu kien kich hoat tung canh bao (dinh dang, toan tu, "
      "min/max, mau, nhom).", example=EX)
def alarm_triggers(path):
    head, ini = ini_of(path)
    blk = ini[slice(*dpw._sec(ini, "Alarm"))]
    return {"alarms": [dict(no=a["no"], addr=a["addr"], **_trig(blk, "%03d" % a["no"]))
                       for a in _alarms(path)]}


@tool("dpa_alarm_export_full", "Xuat canh bao DAY DU (so, dia chi, bat, Anh, Viet, "
      "dieu kien) ra CSV - sua trong Excel roi dpa_alarm_import_csv.",
      {"out_csv": S}, ["path", "out_csv"],
      example={"path": "{SRC}", "out_csv": "{TMP}/alarms.csv"})
def alarm_export_full(path, out_csv):
    head, ini = ini_of(path)
    blk = ini[slice(*dpw._sec(ini, "Alarm"))]
    rows = []
    for a in _alarms(path):
        m = a["messages"] + ["", ""]
        rows.append(dict(no=a["no"], addr=a["addr"], enabled=int(bool(a["enabled"])),
                         en=m[0], vi=m[1], **_trig(blk, "%03d" % a["no"])))
    return write_csv(out_csv, ["no", "addr", "enabled", "en", "vi", "operator", "min",
                               "max", "color", "category"], rows)


@optool("dpa_alarm_add", "THEM canh bao moi (chep cau truc canh bao cuoi, so hieu "
        "moi). Chua mo DIAScreen xac nhan - kiem truoc khi nap.",
        {"addr": S, "en": S, "vi": S, "no": I}, ["addr", "en"],
        example={"path": "{SRC}", "addr": "{Link2}1@W40150", "en": "Test alarm",
                 "vi": "Canh bao thu", "out": "{TMP}/aladd.dpa"})
def op_alarm_add(ini, addr, en, vi=None, no=None):
    def fn(blk):
        ids = [int(x) for x in re.findall(rb"\r\nAlarmEnable(\d{3})=", blk)]
        if not ids:
            raise dpw.DpaWriteError("Bang canh bao trong - khong co mau de chep")
        new = int(no) if no else max(ids) + 1
        if new in ids or not 1 <= new <= 999:
            raise dpw.DpaWriteError("So %s da co hoac ngoai 1..999" % new)
        a, b = _entry(blk, max(ids))
        e = _renumber(blk[a:b], max(ids), new)
        k = "%03d" % new
        e = b"\r\n" + e
        e = dpw.setk(e, "AlarmVar" + k, addr)
        e = dpw.setk(e, "AlarmEnable" + k, 1)
        e = dpw.setstr(e, "wMessageLen%s-000" % k, en)
        e = dpw.setstr(e, "wMessageLen%s-001" % k, vi if vi is not None else en)
        return blk[:b] + e[2:] + blk[b:], {"added": new, "addr": addr}
    return sec_edit(ini, "Alarm", fn)


@optool("dpa_alarm_delete", "XOA han 1 canh bao (bang canh bao von danh so thua nen "
        "an toan).", {"no": I}, ["no"],
        example={"path": "{SRC}", "no": 43, "out": "{TMP}/aldel.dpa"})
def op_alarm_delete(ini, no):
    def fn(blk):
        a, b = _entry(blk, no)
        return blk[:a] + blk[b:], {"deleted": int(no)}
    return sec_edit(ini, "Alarm", fn)


@optool("dpa_alarm_import_csv", "Nap lai CSV (cot no,addr,enabled,en,vi) vao canh "
        "bao CO SAN - chi sua o co gia tri.", {"csv_path": S}, ["csv_path"],
        example={"path": "{SRC}", "csv_path": "{TMP}/alarms.csv",
                 "out": "{TMP}/alimp.dpa"})
def op_alarm_import_csv(ini, csv_path):
    rows = read_csv(csv_path)
    n = 0
    for r in rows:
        if not r.get("no"):
            continue
        kw = {"en": r.get("en") or None, "vi": r.get("vi") or None,
              "addr": r.get("addr") or None,
              "enabled": None if r.get("enabled", "") == "" else r["enabled"] in ("1", "True", "true")}
        ini, _ = dpw._op_set_alarm(ini, int(r["no"]), **kw)
        n += 1
    return ini, {"updated": n}


@optool("dpa_alarm_bulk_enable", "Bat/tat hang loat canh bao (danh sach so, bo trong "
        "= tat ca).", {"nos": A_I, "enabled": B}, ["enabled"],
        example={"path": "{SRC}", "nos": [1, 2], "enabled": False,
                 "out": "{TMP}/alen.dpa"})
def op_alarm_bulk_enable(ini, enabled, nos=None):
    def fn(blk):
        ids = nos or [int(x) for x in re.findall(rb"\r\nAlarmEnable(\d{3})=", blk)]
        for k in ids:
            blk = dpw.setk(blk, "AlarmEnable%03d" % int(k), int(bool(enabled)))
        return blk, {"changed": len(ids), "enabled": bool(enabled)}
    return sec_edit(ini, "Alarm", fn)


@optool("dpa_alarm_translate", "Dien tieng Viet cho canh bao theo tu dien "
        "{'cau Anh': 'cau Viet'} (khop nguyen cau, khong phan biet hoa thuong).",
        {"dictionary": O, "overwrite": B}, ["dictionary"],
        example={"path": "{SRC}", "dictionary": {"Start roasting program": "Bat dau rang"},
                 "overwrite": True, "out": "{TMP}/altr.dpa"})
def op_alarm_translate(ini, dictionary, overwrite=False):
    d = {k.strip().lower(): v for k, v in dictionary.items()}
    n = 0
    for a in dpa.alarms(ini):
        m = a["messages"]
        if m and m[0].strip().lower() in d and (overwrite or len(m) < 2):
            ini, _ = dpw._op_set_alarm(ini, a["no"], vi=d[m[0].strip().lower()])
            n += 1
    return ini, {"translated": n}


@optool("dpa_alarm_settings_set", "Doi cai dat chung: chu ky quet (giay), so ban "
        "ghi luu, xuat CSV.", {"sample_cycle": {"type": "number"}, "record_number": I,
                                "export_csv": B}, [],
        example={"path": "{SRC}", "record_number": 200, "out": "{TMP}/alset.dpa"})
def op_alarm_settings_set(ini, sample_cycle=None, record_number=None, export_csv=None):
    v = {"SampleCycle": None if sample_cycle is None else "%.6f" % float(sample_cycle),
         "RecordNumber": record_number, "AlarmExportCSV": export_csv}
    return sec_edit(ini, "Alarm", lambda blk: (set_many(blk, v), {
        k: x for k, x in v.items() if x is not None}))


@optool("dpa_alarm_number_codes", "Them ma loi dau cau 'E01 ', 'E02 '... theo so "
        "canh bao (tho doc ma bao ky thuat nhanh). Bo qua cau da co ma.",
        {"prefix": S}, [], example={"path": "{SRC}", "out": "{TMP}/alcode.dpa"})
def op_alarm_number_codes(ini, prefix="E"):
    n = 0
    for a in dpa.alarms(ini):
        code = "%s%02d " % (prefix, a["no"])
        m = a["messages"] + ["", ""]
        kw = {}
        if m[0] and not re.match(re.escape(prefix) + r"\d+ ", m[0]):
            kw["en"] = code + m[0]
        if m[1] and not re.match(re.escape(prefix) + r"\d+ ", m[1]):
            kw["vi"] = code + m[1]
        if kw:
            ini, _ = dpw._op_set_alarm(ini, a["no"], **kw)
            n += 1
    return ini, {"coded": n}


# ================================================================ MACRO
group("macro")
KIND = {"kind": {"type": "string", "description": "AfterExecMacro, BeforeExecMacro, "
                 "BackgroundMacro, InitialMacro, OpenMacro..."}}


def _owner_str(o):
    return "%s/%s/%s" % (o["section"], o["screen"], o["element"])


def _rows(ini):
    out = []
    for mb in macro_blocks(ini):
        out.append({"key": mb["key"].replace("Len", ""), "offset": mb["start"],
                    "screen": mb["owner"]["screen"], "element": mb["owner"]["element"],
                    "section": mb["owner"]["section"],
                    "lines": len([1 for _, s, _ in mb["lines"] if s is not None]),
                    "bytes": mb["n"]})
    return out


@tool("dpa_macro_list", "Moi macro kem CHU cua no (man / doi tuong / chung), so dong.",
      example=EX)
def macro_list(path):
    head, ini = ini_of(path)
    r = _rows(ini)
    return {"count": len(r), "macros": r}


def _find_block(ini, screen_id=None, index=None, kind=None, offset=None):
    for mb in macro_blocks(ini):
        o = mb["owner"]
        if offset is not None:
            if mb["start"] == int(offset):
                return mb
            continue
        if kind and mb["key"] != kind + "Len":
            continue
        if str(o["screen"]) == str(screen_id) if screen_id is not None else o["screen"] is None:
            if index is None or o["element"] == int(index):
                return mb
    raise dpw.DpaWriteError("Khong thay macro (screen=%s index=%s kind=%s offset=%s)"
                            % (screen_id, index, kind, offset))


LOC = dict(screen_id=S, index=I, kind=KIND["kind"], offset=I)


@tool("dpa_macro_get", "Doc 1 macro TUNG DONG: so dong, cau lenh, toan hang. Chon "
      "bang offset (tu dpa_macro_list) hoac screen_id+index+kind.", LOC,
      example={"path": "{SRC}", "kind": "BackgroundMacro"})
def macro_get(path, screen_id=None, index=None, kind=None, offset=None):
    head, ini = ini_of(path)
    mb = _find_block(ini, screen_id, index, kind, offset)
    lines = []
    for n, (code, s, f) in enumerate(mb["lines"]):
        lines.append({"line": n, "opcode": code.hex(),
                      "text": s[0].decode("latin1").strip() if s else "",
                      "operands": [x.decode("latin1") for x in s[1:]] if s else []})
    import dpa_macro_compiler as mcc2
    text = mcc2.decompile(ini[mb["body_a"]:mb["body_a"] + mb["n"]])
    # 'text' sua xong dua thang vao dpa_macro_write
    return {"key": mb["key"], "offset": mb["start"], "owner": mb["owner"], "lines": lines,
            "text": text}


@tool("dpa_macro_search", "Tim dong macro theo regex (vd 'OPENSCREEN', 'W4002[0-9]').",
      {"pattern": S}, ["path", "pattern"],
      example={"path": "{SRC}", "pattern": "W4002[0-9]"})
def macro_search(path, pattern):
    head, ini = ini_of(path)
    rx = re.compile(pattern, re.I)
    hits = []
    for mb in macro_blocks(ini):
        for n, (c, s, f) in enumerate(mb["lines"]):
            if s and rx.search(s[0].decode("latin1")):
                hits.append({"offset": mb["start"], "key": mb["key"], "line": n,
                             "owner": mb["owner"], "text": s[0].decode("latin1").strip()})
    return {"count": len(hits), "hits": hits[:150]}


@tool("dpa_macro_addresses", "Dia chi dung trong macro + so lan.", example=EX)
def macro_addresses(path):
    head, ini = ini_of(path)
    cnt = {}
    for mb in macro_blocks(ini):
        for ln in src_lines(mb["lines"]):
            for a in ADDR_RX.findall(ln):
                cnt[addr_key(a)] = cnt.get(addr_key(a), 0) + 1
    return {"count": len(cnt), "addresses": dict(sorted(cnt.items()))}


@tool("dpa_macro_export_text", "Xuat MOI macro ra file .txt doc duoc (co ten chu "
      "macro) - luu tru / review.", {"out_txt": S}, ["path", "out_txt"],
      example={"path": "{SRC}", "out_txt": "{TMP}/macros.txt"})
def macro_export_text(path, out_txt):
    import os
    head, ini = ini_of(path)
    os.makedirs(os.path.dirname(os.path.abspath(out_txt)), exist_ok=True)
    n = 0
    with open(out_txt, "w", encoding="utf-8") as fh:
        for mb in macro_blocks(ini):
            fh.write("=== %s  @%s  (%s)\n" % (mb["key"], mb["start"], _owner_str(mb["owner"])))
            for ln in src_lines(mb["lines"]):
                fh.write("    %s\n" % ln)
            n += 1
    return {"file": out_txt, "macros": n}


@tool("dpa_macro_diff", "So macro 2 file theo CHU macro: them, bot, doi noi dung.",
      {"path_a": S, "path_b": S}, ["path_a", "path_b"],
      example={"path_a": "{SRC_A}", "path_b": "{SRC}"})
def macro_diff(path_a, path_b):
    def mp(p):
        h, ini = ini_of(p)
        return {(mb["key"], _owner_str(mb["owner"])): src_lines(mb["lines"])
                for mb in macro_blocks(ini)}
    a, b = mp(path_a), mp(path_b)
    changed = []
    for k in sorted(set(a) & set(b)):
        if a[k] != b[k]:
            changed.append({"macro": k[0], "owner": k[1],
                            "removed": [x for x in a[k] if x not in b[k]][:20],
                            "added": [x for x in b[k] if x not in a[k]][:20]})
    return {"only_a": [list(k) for k in set(a) - set(b)],
            "only_b": [list(k) for k in set(b) - set(a)], "changed": changed}


def _el_macro_span(el, kind):
    m = re.search((r"(?<=\r\n)%sLen=(\d+)\r\n" % kind).encode(), el)
    if not m:
        raise dpw.DpaWriteError("Doi tuong khong co o %sLen" % kind)
    return m.start(), m.end() + int(m.group(1))


@optool("dpa_macro_copy", "Chep macro tu doi tuong A sang doi tuong B (vd nut moi "
        "can cung logic nut cu).",
        dict(screen_id=S, index=I, to_screen=S, to_index=I, kind=KIND["kind"]),
        ["screen_id", "index", "to_screen", "to_index", "kind"],
        example={"path": "{SRC}", "screen_id": "{MAC_SCR}", "index": "{MAC_IDX}",
                 "to_screen": "{MAC_SCR}", "to_index": "{MAC_IDX2}", "kind": "AfterExecMacro",
                 "out": "{TMP}/mcopy.dpa"})
def op_macro_copy(ini, sid, index, to_screen, to_index, kind):
    src_el = dpw.elements_of(ini, sid)[int(index)][0]
    a, b = _el_macro_span(src_el, kind)
    blob = src_el[a:b]
    items = dpw.elements_of(ini, to_screen)
    el, sts = items[int(to_index)]
    c, d = _el_macro_span(el, kind)
    items[int(to_index)] = (el[:c] + blob + el[d:], sts)
    return dpw._rebuild_screen(ini, to_screen, items), {
        "copied_bytes": len(blob), "to": [str(to_screen), int(to_index)]}


@optool("dpa_macro_clear", "Xoa trang macro cua 1 doi tuong (kind).",
        dict(screen_id=S, index=I, kind=KIND["kind"]), ["screen_id", "index", "kind"],
        example={"path": "{SRC}", "screen_id": "{MAC_SCR}", "index": "{MAC_IDX}",
                 "kind": "AfterExecMacro", "out": "{TMP}/mclear.dpa"})
def op_macro_clear(ini, sid, index, kind):
    items = dpw.elements_of(ini, sid)
    el, sts = items[int(index)]
    c, d = _el_macro_span(el, kind)
    items[int(index)] = (el[:c] + ("%sLen=0\r\n" % kind).encode() + el[d:], sts)
    return dpw._rebuild_screen(ini, sid, items), {"cleared": kind}


ASSIGN = re.compile(rb"^(\s*)(\S+)\s*=\s*(-?\d+)\s*$")
CONTROL = re.compile(rb"^\s*(IF|ELSE|ENDIF|FOR|NEXT|LABEL|GOTO|END|THEN)\b", re.I)


@optool("dpa_macro_set_constant", "Doi HANG SO trong 1 dong gan 'dia chi = so' (vd "
        "'{Link2}1@W40016 = 3' -> 5). Dong xem bang dpa_macro_get.",
        {"offset": I, "line": I, "value": I}, ["offset", "line", "value"],
        example={"path": "{SRC}", "offset": "{ASSIGN_OFF}", "line": "{ASSIGN_LINE}",
                 "value": 7, "out": "{TMP}/mconst.dpa"})
def op_macro_set_constant(ini, offset, line, value):
    mb = _find_block(ini, offset=offset)
    code, s, f = mb["lines"][int(line)]
    m = ASSIGN.match(s[0]) if s else None
    if not m or s[2].strip() != m.group(3):
        raise dpw.DpaWriteError("Dong %s khong phai 'dia chi = hang so'" % line)
    new = [m.group(1) + m.group(2) + b" = " + str(int(value)).encode(), s[1],
           str(int(value)).encode(), s[3], s[4]]
    lines = list(mb["lines"])
    lines[int(line)] = (code, new, f)
    nb = dpw.macro_build(lines)
    a = mb["start"]
    return (ini[:a] + b"%s=%d\r\n" % (mb["key"].encode(), len(nb)) + nb
            + ini[mb["body_a"] + mb["n"]:],
            {"old": s[0].decode("latin1").strip(), "new": new[0].decode("latin1").strip()})


@optool("dpa_macro_delete_line", "Xoa 1 dong macro THUONG (khong cho xoa IF/ENDIF/"
        "GOTO/LABEL de khoi vo cau truc).", {"offset": I, "line": I}, ["offset", "line"],
        example={"path": "{SRC}", "offset": "{ASSIGN_OFF}", "line": "{ASSIGN_LINE}",
                 "out": "{TMP}/mdel.dpa"})
def op_macro_delete_line(ini, offset, line):
    mb = _find_block(ini, offset=offset)
    code, s, f = mb["lines"][int(line)]
    if s and CONTROL.match(s[0]):
        raise dpw.DpaWriteError("Khong xoa dong dieu khien: %s" % s[0].decode("latin1"))
    lines = [x for n, x in enumerate(mb["lines"]) if n != int(line)]
    nb = dpw.macro_build(lines)
    a = mb["start"]
    return (ini[:a] + b"%s=%d\r\n" % (mb["key"].encode(), len(nb)) + nb
            + ini[mb["body_a"] + mb["n"]:],
            {"deleted": s[0].decode("latin1").strip() if s else "(dong trong)"})


@optool("dpa_macro_add_assign", "Chen dong gan 'dia chi = hang so' vao macro (sau "
        "dong 'after'). Ma lenh chep tu 1 dong gan co san trong project.",
        {"offset": I, "after": I, "target": S, "value": I},
        ["offset", "after", "target", "value"],
        example={"path": "{SRC}", "offset": "{ASSIGN_OFF}", "after": "{ASSIGN_LINE}",
                 "target": "{Link2}1@W40150", "value": 1, "out": "{TMP}/madd.dpa"})
def op_macro_add_assign(ini, offset, after, target, value):
    tpl = None
    for mb in macro_blocks(ini):
        for code, s, f in mb["lines"]:
            if s and ASSIGN.match(s[0]) and s[2].strip() == ASSIGN.match(s[0]).group(3):
                tpl = (code, s, f)
                break
        if tpl:
            break
    if not tpl:
        raise dpw.DpaWriteError("Project khong co dong gan mau nao de chep ma lenh")
    code, s, f = tpl
    t, v = target.encode("latin1"), str(int(value)).encode()
    new = (code, [t + b" = " + v, t, v, s[3], s[4]], f)
    mb = _find_block(ini, offset=offset)
    lines = list(mb["lines"])
    lines.insert(int(after) + 1, new)
    nb = dpw.macro_build(lines)
    a = mb["start"]
    return (ini[:a] + b"%s=%d\r\n" % (mb["key"].encode(), len(nb)) + nb
            + ini[mb["body_a"] + mb["n"]:],
            {"inserted_at": int(after) + 1, "text": "%s = %s" % (target, value)})


# ---------------------------------------------------------------- bien dich macro
import dpa_macro_compiler as mcc                                # noqa: E402

KINDS_EL = ("AfterExecMacro", "BeforeExecMacro", "ButtonOnMacro", "ButtonOffMacro")
KINDS_SCR = ("OpenMacro", "CloseMacro", "CycleMacro")
KINDS_APP = ("InitialMacro", "BackgroundMacro", "ClockMacro")


@tool("dpa_macro_compile", "BIEN DICH THU macro dang chu (khong ghi file): bao loi "
      "tung dong, IF/ENDIF lech, GOTO thieu LABEL. Ho tro moi lenh da gap trong file "
      "that: IF/ELSEIF/ELSE/ENDIF, gan =, bieu thuc, + , FILL, BMOV, BITON/OFF, "
      "OPENSCREEN, CLOSESUBSCREEN, DELAY, CALL, LABEL/GOTO/END, GETSYSTEMTIME, #chu thich.",
      {"code": S}, ["code"],
      example={"code": "IF {Link2}1@W40016 == 1\n\t{Link2}1@W40017 = 5\n"
                       "\tOPENSCREEN(3)\nENDIF"})
def macro_compile(code):
    try:
        body, n = mcc.compile_text(code)
    except mcc.MacroCompileError as e:
        return {"ok": False, "error": str(e)}
    return {"ok": True, "lines": n, "bytes": len(body)}


def _macro_span(ini, sid=None, index=None, kind=None, sub=None):
    """(dau khoa, cuoi than, ten khoa) cua 1 o macro: nut / man / chung / macro con."""
    if sub is not None:
        a, b = dpw._sec(ini, "SubMacro")
        key = "SubMacro%03dLen" % int(sub)
    elif sid is None:
        if kind not in KINDS_APP:
            raise dpw.DpaWriteError("Macro chung chi: %s" % ", ".join(KINDS_APP))
        a, b = dpw._sec(ini, "Application")
        key = kind + "Len"
    else:
        s0, end, bnd, i, j = dpw.screen_range(ini, sid)
        if index is None:
            if kind not in KINDS_SCR:
                raise dpw.DpaWriteError("Macro man hinh chi: %s" % ", ".join(KINDS_SCR))
            a, b = bnd[i][0], bnd[i][1]
        else:
            if kind not in KINDS_EL:
                raise dpw.DpaWriteError("Macro doi tuong chi: %s" % ", ".join(KINDS_EL))
            els = [k for k in range(i + 1, j) if bnd[k][2] == "Element"]
            if not 0 <= int(index) < len(els):
                raise dpw.DpaWriteError("index %s ngoai khoang 0..%d" % (index, len(els) - 1))
            a, b = bnd[els[int(index)]][0], bnd[els[int(index)]][1]
        key = kind + "Len"
    m = re.search(rb"(?<=\r\n)" + key.encode() + rb"=(\d+)\r\n", ini[a:b])
    if not m:
        raise dpw.DpaWriteError("Khong co o %s o cho nay (doi tuong khong ho tro macro "
                                "loai nay, hoac macro con chua tung tao trong DIAScreen)" % key)
    return a + m.start(), a + m.end() + int(m.group(1)), key


@optool("dpa_macro_write", "GHI macro dang chu vao: nut (screen_id+index+kind), man "
        "(screen_id+kind Open/Close/CycleMacro), macro chung (chi kind Initial/"
        "Background/ClockMacro) hoac macro con (sub). Bien dich + kiem cau truc truoc; "
        "code rong = xoa macro. Doc macro cu dang chu: dpa_macro_get.",
        {"code": S, "screen_id": S, "index": I, "kind": S, "sub": I}, ["code"],
        example={"path": "{SRC}", "screen_id": "{MAC_SCR}", "index": "{MAC_IDX}",
                 "kind": "AfterExecMacro",
                 "code": "IF {Link2}1@W40016 == 1\n\t{Link2}1@W40017 = 5\nENDIF",
                 "out": "{TMP}/mwrite.dpa"})
def op_macro_write(ini, code, sid=None, index=None, kind=None, sub=None):
    a, b, key = _macro_span(ini, sid, index, kind, sub)
    if code != "":                       # "" = xoa macro; dong trang van la noi dung
        try:
            body, n = mcc.compile_text(code)
        except mcc.MacroCompileError as e:
            raise dpw.DpaWriteError(str(e))
    else:
        body, n = b"", 0
    old = ini[a:b]
    new = ("%s=%d\r\n" % (key, len(body))).encode() + body
    return ini[:a] + new + ini[b:], {"macro": key, "lines": n, "bytes": len(body),
                                     "old_bytes": len(old)}
