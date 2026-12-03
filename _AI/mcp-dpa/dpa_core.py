"""Loi chung cho bo cong cu v6: dang ky cong cu + mo hinh du lieu project.

Moi cong cu dang ky bang @tool (doc) hoac @optool (ghi). Cong cu ghi la ham
THUAN fn(ini, **kw) -> (ini_moi, ket_qua): vua thanh cong cu MCP rieng, vua vao
dpa_writer.OPS de dpa_batch dung duoc.

Moi cong cu mang 'example' (tham so chay that tren file mau) - test_all.py goi
DU 200 cong cu qua giao thuc MCP bang cac vi du nay.
"""

import os
import re
from collections import OrderedDict

import dpa_parser as dpa
import dpa_writer as dpw

REG = {}          # ten -> {fn, desc, props, required, readonly, example, group}
_GROUP = ["chung"]


def group(name):
    _GROUP[0] = name


def tool(name, desc, props=None, required=("path",), example=None, readonly=True):
    """Dang ky cong cu doc (hoac ghi tu lo lay file - readonly=False)."""
    def deco(fn):
        REG[name] = {"fn": fn, "desc": desc, "props": props or {},
                     "required": list(required), "readonly": readonly,
                     "example": example or {}, "group": _GROUP[0]}
        return fn
    return deco


def optool(name, desc, props=None, required=(), example=None):
    """Dang ky thao tac ghi thuan: tu them path/out, tu vao dpa_writer.OPS."""
    op = name.replace("dpa_", "", 1)

    def deco(fn):
        dpw.OPS[op] = fn

        def run(path, out, **kw):
            if "screen_id" in kw:
                kw["sid"] = kw.pop("screen_id")
            return dpw.apply(path, out, op, **kw)

        p = {"path": {"type": "string", "description": "File .dpa nguon"},
             "out": {"type": "string", "description": "File ra (BAT BUOC)"}}
        p.update(props or {})
        REG[name] = {"fn": run, "desc": desc + " [ghi ra 'out'; dung duoc trong "
                     "dpa_batch voi op='%s']" % op, "props": p,
                     "required": ["path", "out"] + list(required),
                     "readonly": False, "example": example or {},
                     "group": _GROUP[0]}
        return fn
    return deco


def tool_defs():
    out = []
    for name, t in REG.items():
        props = dict(t["props"])
        if "path" in t["required"] and "path" not in props:
            props["path"] = {"type": "string", "description": "Duong dan file .dpa"}
        out.append({
            "name": name, "description": t["desc"],
            "inputSchema": {"type": "object", "properties": props,
                            "required": t["required"]},
            "annotations": {"title": name.replace("dpa_", "DPA ").replace("_", " "),
                            "readOnlyHint": t["readonly"], "destructiveHint": False,
                            "idempotentHint": True, "openWorldHint": False},
        })
    return out


def call(name, args):
    return REG[name]["fn"](**args)


# ---------------------------------------------------------------- kieu du lieu
S = {"type": "string"}
I = {"type": "integer"}
B = {"type": "boolean"}
O = {"type": "object"}
A_I = {"type": "array", "items": {"type": "integer"}}
A_S = {"type": "array", "items": {"type": "string"}}
SCR = {"screen_id": {"type": "string", "description": "ID man hinh"}}
IDX = {"index": {"type": "integer", "description": "Index tu dpa_list_elements"}}
IDXS = {"indices": {"type": "array", "items": {"type": "integer"},
                    "description": "Danh sach index"}}

TYPE_NAMES = {
    "1.5": "nut da trang thai", "1.10": "nut chuyen man", "1": "nut",
    "2.1": "den bao", "5.1": "hien so", "5.2": "hien chu/so khac",
    "6.1": "o nhap so", "6.2": "o nhap chu", "9.1": "do thi xu huong",
    "10.1": "duong thang", "10.2": "hinh chu nhat", "10.3": "hinh tron",
    "10.6": "chu tinh", "10.7": "thanh do", "11.1": "bang canh bao",
    "12.1": "doi tuong he thong", "12.4": "doi tuong he thong",
    "12.6": "doi tuong he thong", "12.7": "doi tuong he thong",
}


def type_name(t, sub):
    return TYPE_NAMES.get("%s.%s" % (t, sub)) or TYPE_NAMES.get(str(t), "loai %s.%s" % (t, sub))


# ---------------------------------------------------------------- nap + mo hinh
_CACHE_LIMIT = 8
_cache = OrderedDict()
_model_cache = OrderedDict()


def _file_key(path):
    """Chuẩn hoá đường dẫn và lấy dấu vân tay đủ chính xác để vô hiệu cache."""
    norm = os.path.normcase(os.path.realpath(os.path.abspath(os.fspath(path))))
    st = os.stat(norm)
    return norm, (norm, st.st_mtime_ns, st.st_size)


def _drop_stale(cache, key):
    """Bỏ bản cũ của cùng một file và giữ cache theo LRU có giới hạn."""
    for old in list(cache):
        if old[0] == key[0] and old != key:
            del cache[old]


def _cache_put(cache, key, value):
    cache[key] = value
    cache.move_to_end(key)
    while len(cache) > _CACHE_LIMIT:
        cache.popitem(last=False)


def _decoded(path, key):
    _drop_stale(_cache, key)
    if key in _cache:
        _cache.move_to_end(key)
        return _cache[key]
    value = dpw.decode(path)
    _cache_put(_cache, key, value)
    return value


def clear_caches():
    """Xoá cache lõi; chủ yếu dùng cho đo tốc độ và kiểm thử có kiểm soát."""
    _cache.clear()
    _model_cache.clear()


def ini_of(path):
    """Trả ``(head, ini)`` với cache theo đường dẫn, mtime nano giây và kích thước."""
    norm, key = _file_key(path)
    _drop_stale(_model_cache, key)
    return _decoded(norm, key)


def _int(v, d=0):
    try:
        return int(str(v).strip() or d)
    except ValueError:
        return d


def panel_size(ini):
    for a, b, n in dpw.sections(ini):
        if n == "Screen":
            blk = ini[a:b]
            return (_int(dpw.getk(blk, "PanelSizeX"), 1024) or 1024,
                    _int(dpw.getk(blk, "PanelSizeY"), 600) or 600)
    return 1024, 600


def screens_of(ini):
    out = []
    for a, b, n in dpw.sections(ini):
        if n == "Screen":
            blk = ini[a:b]
            out.append({"id": dpw.getk(blk, "ID"), "name": dpw.getstr(blk, "wTextLen"),
                        "vi": dpw.getstr(blk, "wScreenDESCTextLen001"),
                        "is_sub": dpw.getk(blk, "IsSubScreen") == "1",
                        "bg": dpw.color_hex(_int(dpw.getk(blk, "BgColor", "0")))})
    return out


def el_row(sid, n, el, sts):
    kv = dpw.block_kv(el)
    st = [dpw.block_kv(s) for s in sts]
    s0 = st[0] if st else {}
    return {
        "screen": str(sid), "index": n, "type": kv.get("Type", ""),
        "sub": kv.get("SubType", ""),
        "kind": type_name(kv.get("Type", ""), kv.get("SubType", "")),
        "x": _int(kv.get("X")), "y": _int(kv.get("Y")),
        "w": _int(kv.get("Width")), "h": _int(kv.get("Height")),
        "read": kv.get("ReadVar", "None"), "write": kv.get("WriteVar", "None"),
        "visible": kv.get("VisibleVar", "None"),
        "interlock": kv.get("InterLockVar", "None"),
        "goto": kv.get("GoToScreenID"),
        "label_en": s0.get("wTextLen0", ""), "label_vi": s0.get("wTextLen1", ""),
        "font_size": _int(s0.get("FontSize0"), 0),
        "font_color": s0.get("FontColor"), "fill": s0.get("FgFillColor") or s0.get("FgColor"),
        "states": len(sts), "kv": kv, "st": st,
    }


def _model_from_ini(ini):
    """Dựng mô hình bằng đúng một lần quét danh sách section của payload."""
    bounds = dpw.sections(ini)
    screens = []
    first_items = {}
    active_items = None
    active_states = None
    panel = (1024, 600)

    for a, b, name in bounds:
        blk = ini[a:b]
        if name == "Screen":
            if not screens:
                panel = (_int(dpw.getk(blk, "PanelSizeX"), 1024) or 1024,
                         _int(dpw.getk(blk, "PanelSizeY"), 600) or 600)
            sid = dpw.getk(blk, "ID")
            screens.append({"id": sid, "name": dpw.getstr(blk, "wTextLen"),
                            "vi": dpw.getstr(blk, "wScreenDESCTextLen001"),
                            "is_sub": dpw.getk(blk, "IsSubScreen") == "1",
                            "bg": dpw.color_hex(_int(dpw.getk(blk, "BgColor", "0")))})
            # elements_of() lấy màn đầu tiên khi ID bị trùng; giữ nguyên hành vi đó.
            if sid not in first_items:
                active_items = first_items.setdefault(sid, [])
            else:
                active_items = None
            active_states = None
        elif name == "Element" and active_items is not None:
            active_states = []
            active_items.append((blk, active_states))
        elif name == "State" and active_states is not None:
            active_states.append(blk)
        elif name == "AuxKeyElement":
            active_states = None
        else:
            active_items = None
            active_states = None

    rows = []
    for screen in screens:
        for n, (el, states) in enumerate(first_items.get(screen["id"], [])):
            rows.append(el_row(screen["id"], n, el, states))
    return {"ini": ini, "panel": panel, "screens": screens, "elements": rows}


def _copy_model(value):
    """Sao chép các phần có thể sửa mà không sao chép payload bytes bất biến."""
    rows = []
    for row in value["elements"]:
        cloned = dict(row)
        cloned["kv"] = dict(row["kv"])
        cloned["st"] = [dict(state) for state in row["st"]]
        rows.append(cloned)
    return {"ini": value["ini"], "panel": value["panel"],
            "screens": [dict(screen) for screen in value["screens"]],
            "elements": rows}


def model(path):
    """Mọi đối tượng của mọi màn hình; kết quả cache luôn được sao chép khi trả ra."""
    norm, key = _file_key(path)
    _drop_stale(_cache, key)
    _drop_stale(_model_cache, key)
    if key not in _model_cache:
        _head, ini = _decoded(norm, key)
        _cache_put(_model_cache, key, _model_from_ini(ini))
    else:
        _model_cache.move_to_end(key)
    # Không để bên gọi sửa nhầm dữ liệu đang nằm trong cache dùng chung cho các lint.
    return _copy_model(_model_cache[key])


def slim(r):
    """Ban gon 1 doi tuong de tra ve (bo kv/st day du)."""
    return {k: v for k, v in r.items() if k not in ("kv", "st")}


def addr_values(ini):
    """[(khoa, gia tri, offset)] moi o *Var* co dia chi that (ngoai vung nhi phan)."""
    import bisect
    prot = dpw._protected(ini)
    starts = [r[0] for r in prot]
    out = []
    for m in re.finditer(rb"\r\n([A-Za-z_][\w-]*Var[\w-]*)=([^\r\n]*)", ini):
        i = bisect.bisect_right(starts, m.start(2)) - 1
        if i >= 0 and prot[i][0] <= m.start(2) < prot[i][1]:
            continue
        v = m.group(2).decode("latin1")
        if v and v != "None":
            out.append((m.group(1).decode("latin1"), v, m.start()))
    return out


def locate(ini):
    """Ham offset -> {section, screen, element} de biet 1 khoa thuoc ai."""
    import bisect
    marks = []
    cur_scr, el_n = None, -1
    for a, b, n in dpw.sections(ini):
        if n == "Screen":
            cur_scr, el_n = dpw.getk(ini[a:b], "ID"), -1
        elif n == "Element":
            el_n += 1
        elif n not in ("State", "AuxKeyElement"):
            cur_scr, el_n = None, -1
        marks.append((a, n, cur_scr, el_n if n in ("Element", "State") else None))
    starts = [m[0] for m in marks]

    def where(pos):
        i = bisect.bisect_right(starts, pos) - 1
        if i < 0:
            return {"section": None, "screen": None, "element": None}
        _, n, s, e = marks[i]
        return {"section": "Element" if n == "State" else n, "screen": s, "element": e}
    return where


def macro_blocks(ini):
    """Moi macro: {key, start(khoa), body_a, n, lines, owner}."""
    where = locate(ini)
    out = []
    for mc in dpw.MACRO_KEY.finditer(ini):
        n = int(mc.group(2))
        if not n:
            continue
        body = ini[mc.end():mc.end() + n]
        try:
            lines = dpa.macro_parse(body)
        except dpa.DpaError:
            continue
        out.append({"key": mc.group(1).decode(), "start": mc.start(),
                    "body_a": mc.end(), "n": n, "lines": lines,
                    "owner": where(mc.start())})
    return out


def rewrite_macro_lines(ini, fn, only=None):
    """Sua macro tung dong: fn(strs[5 bytes], owner) -> strs moi | None (giu).

    only: tap offset khoa macro can sua (None = het). Tu tinh lai moi do dai.
    """
    parts, last, changed = [], 0, 0
    for mb in macro_blocks(ini):
        if only is not None and mb["start"] not in only:
            continue
        new, hit = [], False
        for code, strs, flags in mb["lines"]:
            if strs is not None:
                ns = fn(list(strs), mb["owner"])
                if ns is not None and ns != strs:
                    strs, hit = ns, True
                    changed += 1
            new.append((code, strs, flags))
        if hit:
            nb = dpw.macro_build(new)
            parts += [ini[last:mb["start"]],
                      b"%s=%d\r\n" % (mb["key"].encode(), len(nb)), nb]
            last = mb["body_a"] + mb["n"]
    parts.append(ini[last:])
    return b"".join(parts), changed


def src_lines(lines):
    return [s[0].decode("latin1").strip() for _, s, _ in lines if s is not None]


ADDR_RX = re.compile(r"(\{[^}]+\}\d+@[A-Za-z]+\d+(?:\.\d+)?|\$M?\d+(?:\.\d+)?)")


def addr_key(a):
    """Chuan hoa de so sanh: bo khac biet hoa/thuong o tien to Link."""
    return re.sub(r"\{(link)(\d+)\}", lambda m: "{Link%s}" % m.group(2), a, flags=re.I)


def reg_num(a):
    """'{Link2}1@W40085' -> 40085 (None neu khong phai thanh ghi W)."""
    m = re.search(r"@W(\d+)", a)
    return int(m.group(1)) if m else None


def contrast(c1, c2):
    """Ti le tuong phan WCAG giua 2 COLORREF (so nguyen BGR)."""
    def lum(v):
        v = _int(v)
        rgb = [(v & 255) / 255, ((v >> 8) & 255) / 255, ((v >> 16) & 255) / 255]
        rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
    a, b = lum(c1), lum(c2)
    return round((max(a, b) + 0.05) / (min(a, b) + 0.05), 2)


def edit_elements(ini, sid, fn, indices=None):
    """Sua nhieu doi tuong 1 man: fn(el, sts, n) -> (el, sts). indices None = het."""
    items = dpw.elements_of(ini, sid)
    pick = set(range(len(items))) if indices is None else set(int(i) for i in indices)
    bad = [i for i in pick if not 0 <= i < len(items)]
    if bad:
        raise dpw.DpaWriteError("index ngoai khoang 0..%d: %s" % (len(items) - 1, bad))
    out = []
    for n, (el, sts) in enumerate(items):
        if n in pick:
            el, sts = fn(bytes(el), [bytes(s) for s in sts], n)
        out.append((el, sts))
    return dpw._rebuild_screen(ini, sid, out), len(pick)


def set_many(blk, props):
    for k, v in props.items():
        if v is None:
            continue
        if isinstance(v, bool):
            v = int(v)
        blk = dpw.setk(blk, k, dpw.color(v) if k.lower().endswith("color") else v)
    return blk


def sec_edit(ini, name, fn):
    """Sua 1 section theo ten: fn(blk) -> (blk, ket_qua)."""
    a, b = dpw._sec(ini, name)
    blk, res = fn(ini[a:b])
    return ini[:a] + blk + ini[b:], res


def write_csv(path, cols, rows):
    import csv
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, "") if isinstance(r, dict) else r[i]
                        for i, c in enumerate(cols)])
    return {"file": path, "rows": len(rows)}


def read_csv(path):
    import csv
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))
