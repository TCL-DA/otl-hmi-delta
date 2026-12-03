"""Nhom DOI TUONG - tim, bo cuc, thuoc tinh hang loat."""
import re

import dpa_writer as dpw
from dpa_core import (tool, optool, group, model, slim, edit_elements, set_many,
                      addr_key, _int, S, I, B, O, SCR, IDX, IDXS)

group("doi-tuong")
EXS = {"path": "{SRC}", "screen_id": "2"}


def _w(path, out):
    return {"path": path, "out": out}


# ---------------------------------------------------------------- tim
@tool("dpa_el_find", "Loc doi tuong toan project: theo man, loai (vd '1' nut, '6' "
      "o nhap), dia chi, chu trong nhan.",
      {"screen_id": S, "type": S, "addr": S, "text": S, "limit": I},
      example={"path": "{SRC}", "type": "6"})
def el_find(path, screen_id=None, type=None, addr=None, text=None, limit=200):
    rows = []
    for r in model(path)["elements"]:
        if screen_id is not None and r["screen"] != str(screen_id):
            continue
        if type is not None and r["type"] != str(type).split(".")[0]:
            continue
        if type and "." in str(type) and r["sub"] != str(type).split(".")[1]:
            continue
        if addr and not any(str(addr) in addr_key(r[k]) for k in ("read", "write", "visible")):
            continue
        if text and text.lower() not in (r["label_en"] + " " + r["label_vi"]).lower():
            continue
        rows.append(slim(r))
    return {"count": len(rows), "elements": rows[:limit]}


@tool("dpa_el_at", "Doi tuong nam DUOI 1 diem (x,y) tren man - 'cho nay la cai gi'.",
      dict(SCR, x=I, y=I), ["path", "screen_id", "x", "y"],
      example={"path": "{SRC}", "screen_id": "2", "x": 650, "y": 560})
def el_at(path, screen_id, x, y):
    return {"elements": [slim(r) for r in model(path)["elements"]
                         if r["screen"] == str(screen_id)
                         and r["x"] <= x <= r["x"] + r["w"] and r["y"] <= y <= r["y"] + r["h"]]}


# ---------------------------------------------------------------- bo cuc
def _geo(el):
    return {k: _int(dpw.getk(el, k)) for k in ("X", "Y", "Width", "Height")}


@optool("dpa_el_move", "Doi nhieu doi tuong di dx/dy.", dict(SCR, **IDXS, dx=I, dy=I),
        ["screen_id", "indices"],
        example=dict(EXS, indices=[0, 1], dx=8, out="{TMP}/elmove.dpa"))
def op_el_move(ini, sid, indices, dx=0, dy=0):
    def fn(el, sts, n):
        g = _geo(el)
        return set_many(el, {"X": g["X"] + int(dx), "Y": g["Y"] + int(dy)}), sts
    ini, n = edit_elements(ini, sid, fn, indices)
    return ini, {"moved": n}


@optool("dpa_el_move_to", "Dat vi tri tuyet doi x/y cho 1 doi tuong.",
        dict(SCR, **IDX, x=I, y=I), ["screen_id", "index"],
        example=dict(EXS, index=0, x=20, y=20, out="{TMP}/elmoveto.dpa"))
def op_el_move_to(ini, sid, index, x=None, y=None):
    ini, n = edit_elements(ini, sid, lambda el, sts, k: (set_many(el, {"X": x, "Y": y}), sts),
                           [index])
    return ini, {"index": index, "x": x, "y": y}


@optool("dpa_el_resize", "Dat rong/cao cho nhieu doi tuong.",
        dict(SCR, **IDXS, w=I, h=I), ["screen_id", "indices"],
        example=dict(EXS, indices=[0], w=140, h=80, out="{TMP}/elresize.dpa"))
def op_el_resize(ini, sid, indices, w=None, h=None):
    ini, n = edit_elements(ini, sid,
                           lambda el, sts, k: (set_many(el, {"Width": w, "Height": h}), sts),
                           indices)
    return ini, {"resized": n}


@optool("dpa_el_align", "Can le nhieu doi tuong: left/right/top/bottom/hcenter/"
        "vcenter (theo doi tuong dau tien, hoac 'to' la toa do).",
        dict(SCR, **IDXS, edge=S, to=I), ["screen_id", "indices", "edge"],
        example=dict(EXS, indices=[0, 1, 2], edge="left", out="{TMP}/elalign.dpa"))
def op_el_align(ini, sid, indices, edge, to=None):
    items = dpw.elements_of(ini, sid)
    ref = _geo(items[int(indices[0])][0])
    if edge not in ("left", "right", "top", "bottom", "hcenter", "vcenter"):
        raise dpw.DpaWriteError("edge: left/right/top/bottom/hcenter/vcenter")
    tgt = to if to is not None else {
        "left": ref["X"], "right": ref["X"] + ref["Width"], "top": ref["Y"],
        "bottom": ref["Y"] + ref["Height"], "hcenter": ref["X"] + ref["Width"] // 2,
        "vcenter": ref["Y"] + ref["Height"] // 2}[edge]

    def fn(el, sts, n):
        g = _geo(el)
        v = {"left": {"X": tgt}, "right": {"X": tgt - g["Width"]}, "top": {"Y": tgt},
             "bottom": {"Y": tgt - g["Height"]}, "hcenter": {"X": tgt - g["Width"] // 2},
             "vcenter": {"Y": tgt - g["Height"] // 2}}[edge]
        return set_many(el, v), sts
    ini, n = edit_elements(ini, sid, fn, indices)
    return ini, {"aligned": n, "edge": edge, "to": tgt}


@optool("dpa_el_distribute", "Dan DEU khoang cach nhieu doi tuong theo truc x hoac y "
        "(giu 2 dau).", dict(SCR, **IDXS, axis=S), ["screen_id", "indices", "axis"],
        example=dict(EXS, indices=[0, 1, 2], axis="x", out="{TMP}/eldist.dpa"))
def op_el_distribute(ini, sid, indices, axis="x"):
    if len(indices) < 3:
        raise dpw.DpaWriteError("Can it nhat 3 doi tuong")
    items = dpw.elements_of(ini, sid)
    P, L = ("X", "Width") if axis == "x" else ("Y", "Height")
    order = sorted(indices, key=lambda i: _geo(items[int(i)][0])[P])
    g = [_geo(items[int(i)][0]) for i in order]
    total = g[-1][P] + g[-1][L] - g[0][P]
    gap = (total - sum(x[L] for x in g)) / (len(g) - 1)
    pos, cur = {}, g[0][P]
    for i, x in zip(order, g):
        pos[int(i)] = round(cur)
        cur += x[L] + gap
    ini, n = edit_elements(ini, sid, lambda el, sts, k: (set_many(el, {P: pos[k]}), sts),
                           indices)
    return ini, {"distributed": n, "gap": round(gap, 1)}


@optool("dpa_el_snap_grid", "Keo vi tri (va tuy chon kich thuoc) ve luoi N px.",
        dict(SCR, grid=I, sizes=B, **IDXS), ["screen_id"],
        example=dict(EXS, grid=4, out="{TMP}/elsnap.dpa"))
def op_el_snap_grid(ini, sid, grid=4, sizes=False, indices=None):
    G = int(grid)

    def fn(el, sts, n):
        g = _geo(el)
        v = {"X": round(g["X"] / G) * G, "Y": round(g["Y"] / G) * G}
        if sizes:
            v.update(Width=max(G, round(g["Width"] / G) * G),
                     Height=max(G, round(g["Height"] / G) * G))
        return set_many(el, v), sts
    ini, n = edit_elements(ini, sid, fn, indices)
    return ini, {"snapped": n, "grid": G}


@optool("dpa_el_same_size", "Cho nhieu doi tuong cung kich thuoc voi 1 doi tuong mau.",
        dict(SCR, **IDXS, ref=I), ["screen_id", "indices", "ref"],
        example=dict(EXS, indices=[1, 2], ref=0, out="{TMP}/elsame.dpa"))
def op_el_same_size(ini, sid, indices, ref):
    g = _geo(dpw.elements_of(ini, sid)[int(ref)][0])
    ini, n = edit_elements(ini, sid, lambda el, sts, k: (
        set_many(el, {"Width": g["Width"], "Height": g["Height"]}), sts), indices)
    return ini, {"resized": n, "size": [g["Width"], g["Height"]]}


def _reorder(ini, sid, index, front):
    items = dpw.elements_of(ini, sid)
    it = items.pop(int(index))
    items.append(it) if front else items.insert(0, it)
    return dpw._rebuild_screen(ini, sid, items), {
        "old_index": int(index), "new_index": len(items) - 1 if front else 0}


@optool("dpa_el_bring_front", "Dua doi tuong len TREN CUNG (ve sau cung).",
        dict(SCR, **IDX), ["screen_id", "index"],
        example=dict(EXS, index=0, out="{TMP}/elfront.dpa"))
def op_el_bring_front(ini, sid, index):
    return _reorder(ini, sid, index, True)


@optool("dpa_el_send_back", "Dua doi tuong xuong DUOI CUNG.", dict(SCR, **IDX),
        ["screen_id", "index"], example=dict(EXS, index=5, out="{TMP}/elback.dpa"))
def op_el_send_back(ini, sid, index):
    return _reorder(ini, sid, index, False)


def _bump(v, step):
    m = re.search(r"(@W)(\d+)", v)
    return v[:m.start(2)] + str(int(m.group(2)) + step) + v[m.end(2):] if m else v


@optool("dpa_el_array", "NHAN MANG 1 doi tuong thanh luoi rows x cols, moi ban sao "
        "tang dia chi W them addr_step (vd 8 o nhap cho 8 buoc profile).",
        dict(SCR, **IDX, rows=I, cols=I, pitch_x=I, pitch_y=I, addr_step=I),
        ["screen_id", "index", "rows", "cols"],
        example=dict(EXS, index="{ADDR_IDX}", rows=2, cols=3, pitch_x=150, pitch_y=90,
                     addr_step=1, out="{TMP}/elarray.dpa"))
def op_el_array(ini, sid, index, rows, cols, pitch_x=0, pitch_y=0, addr_step=0):
    items = dpw.elements_of(ini, sid)
    el, sts = items[int(index)]
    g = _geo(el)
    px = int(pitch_x) or g["Width"] + 8
    py = int(pitch_y) or g["Height"] + 8
    used = dpw.used_part_ids(items)
    made = []
    for r in range(int(rows)):
        for c in range(int(cols)):
            if r == 0 and c == 0:
                continue
            k = r * int(cols) + c
            e = set_many(bytes(el), {"X": g["X"] + c * px, "Y": g["Y"] + r * py,
                                     "GroupID": 0})
            if addr_step:
                for key in ("ReadVar", "WriteVar"):
                    v = dpw.getk(e, key)
                    if v and v != "None":
                        e = dpw.setk(e, key, _bump(v, k * int(addr_step)))
            e = dpw.setk(e, "nPartsID", dpw.new_part_id(used))
            items.append((e, [bytes(s) for s in sts]))
            made.append(len(items) - 1)
    return dpw._rebuild_screen(ini, sid, items), {"copies": len(made), "new_indices": made}


# ---------------------------------------------------------------- thuoc tinh
def _one(name, desc, props, req, keys, example):
    """Sinh thao tac 'dat vai khoa cua nhieu doi tuong'."""
    @optool(name, desc, dict(SCR, **IDXS, **props), ["screen_id", "indices"] + req,
            example=example)
    def op(ini, sid, indices, **kw):
        vals = {keys[k]: v for k, v in kw.items() if k in keys and v is not None}
        if not vals:
            raise dpw.DpaWriteError("Khong co gia tri nao")
        ini, n = edit_elements(ini, sid, lambda el, sts, i: (set_many(el, vals), sts),
                               indices)
        return ini, {"changed": n, "set": vals}
    return op


_one("dpa_el_set_address", "Dat dia chi doc/ghi cho doi tuong (vd '{Link2}1@W40086').",
     {"read": S, "write": S}, [], {"read": "ReadVar", "write": "WriteVar"},
     dict(EXS, indices=[0], write="{Link2}1@W40099", out="{TMP}/eladdr.dpa"))
_one("dpa_el_set_visible", "Dat thanh ghi AN/HIEN (VisibleVar) - 'None' de bo.",
     {"var": S}, ["var"], {"var": "VisibleVar"},
     dict(EXS, indices=[0], var="{Link2}1@W40131", out="{TMP}/elvis.dpa"))
_one("dpa_el_set_interlock", "Dat khoa lien dong: chi bam duoc khi thanh ghi/bit "
     "thoa (InterLockVar + muc).", {"var": S, "level": I}, ["var"],
     {"var": "InterLockVar", "level": "InterLockLevel"},
     dict(EXS, indices=[0], var="{Link2}1@W40060.0", level=1, out="{TMP}/elil.dpa"))
_one("dpa_el_set_limits", "Gioi han Min/Max cho o nhap so.", {"min": I, "max": I}, [],
     {"min": "MinValue", "max": "MaxValue"},
     dict(EXS, indices=[0], min=0, max=100, out="{TMP}/ellim.dpa"))
_one("dpa_el_set_format", "So chu so nguyen / thap phan hien thi (IntNum/DotNum).",
     {"int_digits": I, "decimals": I}, [], {"int_digits": "IntNum", "decimals": "DotNum"},
     dict(EXS, indices=[0], decimals=1, out="{TMP}/elfmt.dpa"))
_one("dpa_el_confirm", "Bat/tat HOP XAC NHAN truoc khi thuc hien (cho nut nguy hiem: "
     "xa, xoa profile...).", {"on": B}, ["on"], {"on": "ConFirmWindow"},
     dict(EXS, indices=[0], on=True, out="{TMP}/elconf.dpa"))
@optool("dpa_el_set_goto", "Nut chuyen man: dat man dich (tu dien ca ten man).",
        dict(SCR, **IDX, target=S), ["screen_id", "index", "target"],
        example={"path": "{SRC}", "screen_id": "{GOTO_SCR}", "index": "{GOTO_IDX}",
                 "target": "3",
                 "out": "{TMP}/elgoto.dpa"})
def op_el_set_goto(ini, sid, index, target):
    dpw.screen_range(ini, target)
    a, end, bnd, i, j = dpw.screen_range(ini, target)
    name = dpw.getstr(ini[bnd[i][0]:bnd[i][1]], "wTextLen") or "Screen_%s" % target
    items = dpw.elements_of(ini, sid)
    if dpw.getk(items[int(index)][0], "GoToScreenID") == "":
        raise dpw.DpaWriteError("Doi tuong nay khong phai nut chuyen man")
    ini, n = edit_elements(ini, sid, lambda el, sts, k: (
        set_many(el, {"GoToScreenID": target, "GoToScreenName": name}), sts), [index])
    return ini, {"index": index, "target": str(target), "name": name}


def _st(name, desc, props, req, keys, example, color_keys=()):
    @optool(name, desc, dict(SCR, **IDXS, state=I, **props),
            ["screen_id", "indices"] + req, example=example)
    def op(ini, sid, indices, state=None, **kw):
        vals = {}
        for k, v in kw.items():
            if k in keys and v is not None:
                for kk in keys[k]:
                    vals[kk] = int(v) if isinstance(v, bool) else v

        def fn(el, sts, n):
            return el, [set_many(s, vals) if state is None or k == int(state) else s
                        for k, s in enumerate(sts)]
        if not vals:
            raise dpw.DpaWriteError("Khong co gia tri nao")
        ini, n = edit_elements(ini, sid, fn, indices)
        return ini, {"changed": n, "set": {k: str(v) for k, v in vals.items()}}
    return op


_st("dpa_el_set_font", "Co chu / phong / dam / nghieng cho doi tuong (moi trang thai "
    "hoac 1 'state').", {"size": I, "name": S, "bold": B, "italic": B}, [],
    {"size": ("FontSize0", "FontSize1"), "name": ("FontName0", "FontName1"),
     "bold": ("FontBold",), "italic": ("FontItalic",)},
    dict(EXS, indices=[0], size=20, bold=True, out="{TMP}/elfont.dpa"))
_st("dpa_el_set_colors", "Mau chu / nen / vien trong tung trang thai ('#RRGGBB').",
    {"font": S, "fill": S, "fg": S, "bg": S}, [],
    {"font": ("FontColor",), "fill": ("FgFillColor",), "fg": ("FgColor",),
     "bg": ("BgColor",)},
    dict(EXS, indices=[0], font="#FFFFFF", fill="#1187E9", state=1,
         out="{TMP}/elcol.dpa"))
@optool("dpa_el_set_border", "Mau vien + bat/tat vien.", dict(SCR, **IDXS, color=S, show=B),
        ["screen_id", "indices"],
        example=dict(EXS, indices=[0], color="#D8DCE2", show=True, out="{TMP}/elbd.dpa"))
def op_el_set_border(ini, sid, indices, color=None, show=None):
    v = {"BorderColor": color, "ShowBorder": None if show is None else int(bool(show))}
    ini, n = edit_elements(ini, sid, lambda el, sts, k: (set_many(el, v), sts), indices)
    return ini, {"changed": n}


@optool("dpa_el_round", "Bo goc hinh chu nhat (RoundRadius, ca 4 goc).",
        dict(SCR, **IDXS, radius=I), ["screen_id", "indices", "radius"],
        example=dict(EXS, indices=[0], radius=12, out="{TMP}/elrnd.dpa"))
def op_el_round(ini, sid, indices, radius):
    r = int(radius)
    v = {"RoundRadius": r, "RoundRadiusLTVar": r, "RoundRadiusRTVar": r,
         "RoundRadiusLBVar": r, "RoundRadiusRBVar": r, "EnableCustomRadius": 1}
    ini, n = edit_elements(ini, sid, lambda el, sts, k: (set_many(el, v), sts), indices)
    return ini, {"changed": n, "radius": r}


@optool("dpa_el_delete_where", "Xoa moi doi tuong tren 1 man khop bo loc (loai / "
        "dia chi / chu). Phai co it nhat 1 dieu kien.",
        dict(SCR, type=S, addr=S, text=S), ["screen_id"],
        example=dict(EXS, text="Multistate_000", out="{TMP}/eldelw.dpa"))
def op_el_delete_where(ini, sid, type=None, addr=None, text=None):
    if not (type or addr or text):
        raise dpw.DpaWriteError("Can it nhat 1 dieu kien loc")
    keep, gone = [], []
    for n, (el, sts) in enumerate(dpw.elements_of(ini, sid)):
        kv = dpw.block_kv(el)
        lab = " ".join(dpw.getstr(s, k) for s in sts[:1] for k in ("wTextLen0", "wTextLen1"))
        lab += " " + kv.get("wDescTextLen0", "") + " " + kv.get("wDescTextLen1", "")
        hit = ((type is None or kv.get("Type") == str(type).split(".")[0]) and
               (addr is None or any(str(addr) in kv.get(k, "") for k in
                                    ("ReadVar", "WriteVar"))) and
               (text is None or text.lower() in lab.lower()))
        (gone if hit else keep).append((n, (el, sts)))
    if not gone:
        raise dpw.DpaWriteError("Khong co doi tuong nao khop")
    return dpw._rebuild_screen(ini, sid, [x for _, x in keep]), {
        "deleted": [n for n, _ in gone]}


@optool("dpa_el_copy_many", "Chep NHIEU doi tuong sang man khac (giu bo cuc, tuy "
        "chon doi dx/dy).", dict(SCR, **IDXS, to_screen=S, dx=I, dy=I),
        ["screen_id", "indices", "to_screen"],
        example=dict(EXS, indices=[0, 1], to_screen="3", out="{TMP}/elcpm.dpa"))
def op_el_copy_many(ini, sid, indices, to_screen, dx=0, dy=0):
    src = dpw.elements_of(ini, sid)
    dst = dpw.elements_of(ini, to_screen)
    used = dpw.used_part_ids(dst)
    for i in indices:
        el, sts = src[int(i)]
        g = _geo(el)
        e = set_many(bytes(el), {"X": g["X"] + int(dx), "Y": g["Y"] + int(dy),
                                 "GroupID": 0})
        e = dpw.setk(e, "nPartsID", dpw.new_part_id(used))
        dst.append((e, [bytes(s) for s in sts]))
    return dpw._rebuild_screen(ini, to_screen, dst), {
        "copied": len(indices), "to": str(to_screen),
        "new_indices": list(range(len(dst) - len(indices), len(dst)))}
