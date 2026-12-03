"""Nhom DIA CHI + DOI CHIEU FIRMWARE."""
import os
import re

import dpa_writer as dpw
from dpa_core import (tool, optool, group, ini_of, addr_values, locate, macro_blocks,
                      src_lines, ADDR_RX, addr_key, reg_num, model, write_csv,
                      S, I, B, O)

group("dia-chi")
EX = {"path": "{SRC}"}


def occurrences(path):
    """Moi lan xuat hien dia chi: o *Var* (doi tuong/canh bao/history/...) + macro."""
    head, ini = ini_of(path)
    where = locate(ini)
    out = []
    for k, v, off in addr_values(ini):
        w = where(off)
        src = {"Element": "element", "Alarm": "alarm", "History": "history",
               "Recipe": "recipe", "EnhanceRcp": "recipe"}.get(w["section"], "other")
        out.append({"addr": addr_key(v), "raw": v, "key": k, "source": src,
                    "section": w["section"], "screen": w["screen"],
                    "element": w["element"]})
    for mb in macro_blocks(ini):
        for ln in src_lines(mb["lines"]):
            for a in ADDR_RX.findall(ln):
                out.append({"addr": addr_key(a), "raw": a, "key": mb["key"],
                            "source": "macro", "section": mb["owner"]["section"],
                            "screen": mb["owner"]["screen"],
                            "element": mb["owner"]["element"], "line": ln})
    return out


def _by_addr(path):
    by = {}
    for o in occurrences(path):
        by.setdefault(o["addr"], []).append(o)
    return by


@tool("dpa_addr_usage", "MOI cho dung 1 dia chi: doi tuong (doc/ghi/an hien/khoa), "
      "canh bao, history, cong thuc, macro. '40085' = '...@W40085'.",
      {"addr": S}, ["path", "addr"], example={"path": "{SRC}", "addr": "40060"})
def addr_usage(path, addr):
    a = str(addr).strip()
    a = "W" + a if a.isdigit() else a
    rx = re.compile(r"(^|@)" + re.escape(a.split("@")[-1]) + r"(\.\d+)?$")
    hits = [o for o in occurrences(path) if rx.search(o["addr"])]
    return {"addr": a, "count": len(hits), "uses": hits[:120]}


@tool("dpa_addr_free", "Thanh ghi W CHUA dung trong 1 khoang - de cap cho tinh "
      "nang moi.", {"start": I, "end": I}, example={"path": "{SRC}", "start": 40001,
                                                   "end": 40200})
def addr_free(path, start=40001, end=40200):
    used = {reg_num(a) for a in _by_addr(path)}
    free = [r for r in range(int(start), int(end) + 1) if r not in used]
    return {"range": [start, end], "free_count": len(free), "free": free}


@tool("dpa_addr_ranges", "Gom thanh ghi W dang dung thanh cac dai lien tuc.",
      example=EX)
def addr_ranges(path):
    regs = sorted({r for r in (reg_num(a) for a in _by_addr(path)) if r})
    out, s = [], None
    for r in regs:
        if s is None:
            s = p = r
        elif r == p + 1:
            p = r
        else:
            out.append([s, p])
            s = p = r
    if s is not None:
        out.append([s, p])
    return {"ranges": out, "registers": len(regs)}


@tool("dpa_addr_matrix", "Bang dia chi x man hinh (dia chi nao hien o man nao).",
      example=EX)
def addr_matrix(path):
    mat = {}
    for o in occurrences(path):
        if o["screen"]:
            mat.setdefault(o["addr"], set()).add(o["screen"])
    return {a: sorted(s, key=lambda x: int(x)) for a, s in sorted(mat.items())}


@tool("dpa_addr_macro_only", "Dia chi CHI xuat hien trong macro (khong doi tuong "
      "nao hien/nhap).", example=EX)
def addr_macro_only(path):
    by = _by_addr(path)
    rows = [a for a, os_ in by.items() if all(o["source"] == "macro" for o in os_)]
    return {"count": len(rows), "addresses": sorted(rows)}


@tool("dpa_addr_internal", "Bo nho TRONG HMI ($ / $M): ai doc, ai ghi, macro nao "
      "dung.", example=EX)
def addr_internal(path):
    by = _by_addr(path)
    rows = {a: sorted({o["source"] + ":" + o["key"] for o in os_})
            for a, os_ in by.items() if a.startswith("$")}
    return {"count": len(rows), "internal": dict(sorted(rows.items()))}


@tool("dpa_addr_export_map", "Xuat bang Modbus: dia chi, doc/ghi, nhan Anh/Viet, "
      "man hinh -> CSV cho tai lieu.", {"out_csv": S}, ["path", "out_csv"],
      example={"path": "{SRC}", "out_csv": "{TMP}/modbus_map.csv"})
def addr_export_map(path, out_csv):
    rows = {}
    for r in model(path)["elements"]:
        for k in ("read", "write"):
            if r[k] == "None":
                continue
            a = addr_key(r[k])
            e = rows.setdefault(a, {"addr": a, "reg": reg_num(a) or "", "read": "",
                                    "write": "", "label_en": "", "label_vi": "",
                                    "screens": set()})
            e[k] = "x"
            e["label_en"] = e["label_en"] or r["label_en"]
            e["label_vi"] = e["label_vi"] or r["label_vi"]
            e["screens"].add(r["screen"])
    out = []
    for a in sorted(rows):
        e = rows[a]
        e["screens"] = " ".join(sorted(e["screens"], key=int))
        out.append(e)
    return write_csv(out_csv, ["addr", "reg", "read", "write", "label_en",
                               "label_vi", "screens"], out)


@tool("dpa_addr_compare_files", "So tap dia chi 2 file: chi A co, chi B co, chung.",
      {"path_a": S, "path_b": S}, ["path_a", "path_b"],
      example={"path_a": "{SRC_A}", "path_b": "{SRC}"})
def addr_compare_files(path_a, path_b):
    a, b = set(_by_addr(path_a)), set(_by_addr(path_b))
    return {"only_a": sorted(a - b), "only_b": sorted(b - a), "common": len(a & b)}


@tool("dpa_addr_search", "Tim dia chi theo regex, vd '4008[0-9]' hoac '\\$M8'.",
      {"pattern": S}, ["path", "pattern"],
      example={"path": "{SRC}", "pattern": "4008[0-9]"})
def addr_search(path, pattern):
    rx = re.compile(pattern)
    by = _by_addr(path)
    rows = {a: sorted({o["source"] for o in os_}) for a, os_ in by.items() if rx.search(a)}
    return {"count": len(rows), "addresses": rows}


@optool("dpa_addr_shift_range", "Doi CA DAI thanh ghi W start..end sang +offset "
        "(vd don bang dia chi). Sua ca doi tuong, canh bao, history, macro.",
        {"start": I, "end": I, "offset": I}, ["start", "end", "offset"],
        example={"path": "{SRC}", "start": 40100, "end": 40105, "offset": 500,
                 "out": "{TMP}/shift.dpa"})
def op_addr_shift_range(ini, start, end, offset):
    mp = {"W%d" % r: "W%d" % (r + int(offset)) for r in range(int(start), int(end) + 1)}
    return dpw._op_replace_address(ini, mp)


@optool("dpa_addr_swap", "Doi cheo 2 dia chi tren ca project (ca macro).",
        {"a": S, "b": S}, ["a", "b"],
        example={"path": "{SRC}", "a": "40061", "b": "40062", "out": "{TMP}/swap.dpa"})
def op_addr_swap(ini, a, b):
    return dpw._op_replace_address(ini, {a: b, b: a})


@optool("dpa_addr_relink", "Doi so Link cua MOI dia chi (vd {Link2} -> {Link1}) - "
        "khi doi cong/giao thuc. Giu nguyen hoa/thuong trong macro.",
        {"old_link": I, "new_link": I}, ["old_link", "new_link"],
        example={"path": "{SRC}", "old_link": 2, "new_link": 3,
                 "out": "{TMP}/relink.dpa"})
def op_addr_relink(ini, old_link, new_link):
    import dpa_parser as dpa
    rx = re.compile(r"(\{link)%d(\})" % int(old_link), re.I)
    rep = lambda m: m.group(1) + str(int(new_link)) + m.group(2)
    rules = [(rx, rep, "Link%s" % old_link)]
    ini, mh = dpw._rewrite_macros(ini, rules)
    parts, last, n = [], 0, 0
    for k, v, off in addr_values(ini):
        nv, c = rx.subn(rep, v)
        if c:
            i = ini.index(b"=", off) + 1
            parts += [ini[last:i], nv.encode("latin1")]
            last = i + len(v)
            n += 1
    parts.append(ini[last:])
    if not n and not mh:
        raise dpw.DpaWriteError("Khong co dia chi {Link%s}" % old_link)
    return b"".join(parts), {"var_changed": n, "macro_lines_changed": len(mh)}


# ================================================================ FIRMWARE
group("firmware")
FW_DEFAULT = r"f:\Project\100_OTL_06ALS - CMS - Cacao\include\Define.h"
FW = {"define_h": {"type": "string", "description": "Duong dan Define.h (mac dinh "
                   "firmware OTL-06ALS)"}}
EXF = {"path": "{SRC}", "define_h": "{FW}"}


def fw_map(define_h=None):
    """#define TEN_W  N  -> thanh ghi 40000+N (quy uoc firmware OTL)."""
    p = define_h or FW_DEFAULT
    if not os.path.isfile(p):
        raise FileNotFoundError("Khong thay %s" % p)
    out = []
    for ln, line in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
        m = re.match(r"\s*#define\s+(\w+_W)\s+(\d+)\b\s*(?://\s*(.*))?", line)
        if m:
            out.append({"name": m.group(1), "reg": 40000 + int(m.group(2)),
                        "comment": (m.group(3) or "").strip(), "line": ln})
    return out


@tool("dpa_fw_map", "Doc bang thanh ghi HMI trong firmware (#define *_W N -> 400NN).",
      FW, [], example={"define_h": "{FW}"})
def fw_map_tool(define_h=None):
    rows = fw_map(define_h)
    return {"count": len(rows), "registers": rows}


def _hmi_regs(path):
    regs = {}
    for a in _by_addr(path):
        r = reg_num(a)
        if r:
            regs.setdefault(r, []).append(a)
    return regs


@tool("dpa_fw_missing_in_hmi", "Thanh ghi firmware CO dinh nghia nhung HMI khong "
      "dung (nut/so bi thieu tren man?).", FW, example=EXF)
def fw_missing_in_hmi(path, define_h=None):
    hmi = _hmi_regs(path)
    rows = [r for r in fw_map(define_h) if r["reg"] not in hmi]
    return {"count": len(rows), "registers": rows}


@tool("dpa_fw_missing_in_fw", "Thanh ghi HMI dung nhung firmware KHONG dinh nghia "
      "(dia chi chet hoac quen khai bao).", FW, example=EXF)
def fw_missing_in_fw(path, define_h=None):
    fw = {r["reg"] for r in fw_map(define_h)}
    hmi = _hmi_regs(path)
    rows = {r: v for r, v in sorted(hmi.items()) if r not in fw}
    return {"count": len(rows), "registers": rows}


@tool("dpa_fw_duplicates", "Firmware co nhieu ten #define trung 1 thanh ghi.", FW, [],
      example={"define_h": "{FW}"})
def fw_duplicates(define_h=None):
    by = {}
    for r in fw_map(define_h):
        by.setdefault(r["reg"], []).append(r["name"])
    rows = {k: v for k, v in by.items() if len(v) > 1}
    return {"count": len(rows), "duplicates": rows}


@tool("dpa_fw_crosscheck", "Doi chieu tong hop HMI <-> firmware: khop, thieu ben "
      "nao, trung ten.", FW, example=EXF)
def fw_crosscheck(path, define_h=None):
    fw = fw_map(define_h)
    hmi = _hmi_regs(path)
    both = [r for r in fw if r["reg"] in hmi]
    return {"matched": len(both),
            "fw_not_in_hmi": fw_missing_in_hmi(path, define_h)["count"],
            "hmi_not_in_fw": fw_missing_in_fw(path, define_h)["count"],
            "fw_duplicates": fw_duplicates(define_h)["count"]}


def _labels(path):
    lab = {}
    for r in model(path)["elements"]:
        for k in ("read", "write"):
            n = reg_num(r[k]) if r[k] != "None" else None
            t = r["label_en"] or r["label_vi"]
            if n and t:
                lab.setdefault(n, set()).add(t.replace("\n", " "))
    return lab


@tool("dpa_fw_gen_header", "Sinh khoi #define C tu dia chi HMI (ten goi y tu nhan). "
      "Tra ve van ban, KHONG ghi vao firmware.", {"prefix": S}, example=EX)
def fw_gen_header(path, prefix="HMI_"):
    lab = _labels(path)
    lines = []
    for reg in sorted(_hmi_regs(path)):
        name = re.sub(r"[^A-Z0-9]+", "_", (sorted(lab.get(reg, {"R%d" % reg}))[0])
                      .upper()).strip("_")[:24] or "R%d" % reg
        lines.append("#define %-32s %-4d // %d" % (prefix + name + "_W", reg - 40000, reg))
    return {"count": len(lines), "text": "\n".join(lines)}


@tool("dpa_fw_doc", "Bang tai lieu Markdown: thanh ghi | ten firmware | nhan HMI.",
      FW, example=EXF)
def fw_doc(path, define_h=None):
    fw = {}
    for r in fw_map(define_h):
        fw.setdefault(r["reg"], []).append(r["name"])
    lab = _labels(path)
    regs = sorted(set(fw) | set(_hmi_regs(path)))
    md = ["| Thanh ghi | Firmware | Nhan HMI |", "|---|---|---|"]
    for g in regs:
        md.append("| %d | %s | %s |" % (g, ", ".join(fw.get(g, [])) or "-",
                                        "; ".join(sorted(lab.get(g, []))) or "-"))
    return {"rows": len(regs), "markdown": "\n".join(md)}

