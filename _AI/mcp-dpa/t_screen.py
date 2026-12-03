"""Nhom MAN HINH."""
import json
import os
import re

import dpa_writer as dpw
from dpa_core import (tool, optool, group, ini_of, model, slim, macro_blocks,
                      src_lines, rewrite_macro_lines, set_many, edit_elements,
                      screens_of, addr_key, _int, S, I, B, O, SCR)

group("man-hinh")
EX = {"path": "{SRC}", "screen_id": "2"}


@tool("dpa_screen_summary", "Tong quan 1 man: so doi tuong theo loai, dia chi "
      "doc/ghi, macro, nut chuyen man di dau.", SCR, ["path", "screen_id"], example=EX)
def screen_summary(path, screen_id):
    m = model(path)
    rows = [r for r in m["elements"] if r["screen"] == str(screen_id)]
    if not rows and str(screen_id) not in {s["id"] for s in m["screens"]}:
        raise dpw.DpaWriteError("Khong co man %s" % screen_id)
    kinds = {}
    for r in rows:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    return {"screen": str(screen_id), "elements": len(rows), "by_kind": kinds,
            "reads": sorted({addr_key(r["read"]) for r in rows if r["read"] != "None"}),
            "writes": sorted({addr_key(r["write"]) for r in rows if r["write"] != "None"}),
            "goto": sorted({r["goto"] for r in rows if r["goto"] not in (None, "", "0")}),
            "macros": sum(1 for r in rows if r["kv"].get("AfterExecMacroLen")
                          or r["kv"].get("BeforeExecMacroLen"))}


def nav_edges(path):
    m = model(path)
    edges = set()
    for r in m["elements"]:
        if r["goto"] not in (None, "", "0"):
            edges.add((r["screen"], r["goto"], "nut"))
    head, ini = ini_of(path)
    for mb in macro_blocks(ini):
        for ln in src_lines(mb["lines"]):
            g = re.match(r"\s*((?:OPEN|CLOSE|CHG|CHANGE|GOTO)?\w*SCREEN\w*)\s*\(\s*(\d+)", ln, re.I)
            if g:
                edges.add((mb["owner"]["screen"] or "global", g.group(2), g.group(1).upper()))
    return m, sorted(edges)


@tool("dpa_screen_nav_graph", "So do dieu huong giua cac man (nut + macro) dang "
      "Mermaid - dan vao tai lieu la ra hinh.", example={"path": "{SRC}"})
def screen_nav_graph(path):
    m, edges = nav_edges(path)
    names = {s["id"]: s["name"] for s in m["screens"]}
    md = ["graph LR"]
    for sid, nm in names.items():
        md.append('  S%s["%s: %s"]' % (sid, sid, (nm or "").replace('"', "'")))
    for a, b, how in edges:
        md.append("  S%s -->|%s| S%s" % (a, how, b) if a != "global"
                  else "  G((macro chung)) -->|%s| S%s" % (how, b))
    return {"edges": [{"from": a, "to": b, "via": h} for a, b, h in edges],
            "mermaid": "\n".join(md)}


@tool("dpa_screen_export_json", "Xuat TOAN BO khoa cua moi doi tuong 1 man ra JSON "
      "(de luu tru, so sanh, soat tay).", dict(SCR, out_json=S),
      ["path", "screen_id", "out_json"],
      example={"path": "{SRC}", "screen_id": "2", "out_json": "{TMP}/scr2.json"})
def screen_export_json(path, screen_id, out_json):
    rows = [{"index": r["index"], "element": r["kv"], "states": r["st"]}
            for r in model(path)["elements"] if r["screen"] == str(screen_id)]
    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump({"screen": str(screen_id), "elements": rows}, fh,
                  ensure_ascii=False, indent=1)
    return {"file": out_json, "elements": len(rows)}


def _sig(r):
    return (r["kind"], addr_key(r["read"]), addr_key(r["write"]),
            (r["label_en"] or r["label_vi"]).strip())


@tool("dpa_screen_diff", "So 1 man giua 2 file o muc doi tuong: them, bot, doi vi "
      "tri.", dict(SCR, path_a=S, path_b=S), ["path_a", "path_b", "screen_id"],
      example={"path_a": "{SRC_A}", "path_b": "{SRC}", "screen_id": "2"})
def screen_diff(path_a, path_b, screen_id):
    def rows(p):
        return [r for r in model(p)["elements"] if r["screen"] == str(screen_id)]
    ra, rb = rows(path_a), rows(path_b)
    sa, sb = {}, {}
    for r in ra:
        sa.setdefault(_sig(r), []).append(r)
    for r in rb:
        sb.setdefault(_sig(r), []).append(r)
    added = [slim(r) for k, v in sb.items() for r in v[len(sa.get(k, [])):]]
    removed = [slim(r) for k, v in sa.items() for r in v[len(sb.get(k, [])):]]
    moved = []
    for k in set(sa) & set(sb):
        for x, y in zip(sa[k], sb[k]):
            if (x["x"], x["y"], x["w"], x["h"]) != (y["x"], y["y"], y["w"], y["h"]):
                moved.append({"kind": k[0], "label": k[3], "a": [x["x"], x["y"], x["w"], x["h"]],
                              "b": [y["x"], y["y"], y["w"], y["h"]]})
    return {"added": added[:60], "removed": removed[:60], "moved": moved[:60],
            "counts": {"a": len(ra), "b": len(rb)}}


# ---------------------------------------------------------------- ghi
@optool("dpa_screen_renumber", "Doi ID man hinh VA sua moi cho tro toi no (nut "
        "chuyen man, ban phim, man khoi dong, macro OPEN/CLOSE SCREEN).",
        dict(SCR, new_id=I), ["screen_id", "new_id"],
        example={"path": "{SRC}", "screen_id": "6", "new_id": 60,
                 "out": "{TMP}/renum.dpa"})
def op_screen_renumber(ini, sid, new_id):
    old, new = str(sid), str(int(new_id))
    if int(new) in dpw.screen_ids(ini):
        raise dpw.DpaWriteError("ID %s da ton tai" % new)
    a, end, bnd, i, j = dpw.screen_range(ini, old)
    ini = ini[:bnd[i][0]] + dpw.setk(ini[bnd[i][0]:bnd[i][1]], "ID", new) + ini[bnd[i][1]:]
    n_keys = [0]

    def sub_key(m):
        if m.group(2) == old.encode():
            n_keys[0] += 1
            return m.group(1) + b"=" + new.encode()
        return m.group(0)
    ini = re.sub(rb"(?<=\r\n)(GoToScreenID|KeypadScreenID|PwdKeypadScreenID|"
                 rb"BaseScreenID|DefaultScreen|AlarmScreenID\d+|\w*TemplateScreenID|"
                 rb"G[A-Z]KPScreenID|MotionScreenID|GotoSaveScrID)=(\d+)(?=\r\n)",
                 sub_key, ini)

    def fn(strs, owner):
        if b"SCREEN" not in strs[0].upper() or not any(s.strip() == old.encode() for s in strs[1:]):
            return None
        src = re.sub(rb"\(\s*" + old.encode() + rb"\s*([,)])", b"(" + new.encode() + rb"\1",
                     strs[0])
        return [src] + [new.encode() if s.strip() == old.encode() else s for s in strs[1:]]
    ini, n_mac = rewrite_macro_lines(ini, fn)
    return ini, {"old_id": old, "new_id": new, "refs_fixed": n_keys[0],
                 "macro_lines_fixed": n_mac}


@optool("dpa_screen_set_default", "Dat man KHOI DONG cua HMI.", SCR, ["screen_id"],
        example={"path": "{SRC}", "screen_id": "3", "out": "{TMP}/defscr.dpa"})
def op_screen_set_default(ini, sid):
    dpw.screen_range(ini, sid)
    a, b = dpw._sec(ini, "Application")
    app = ini[a:b]
    old = dpw.getk(app, "DefaultScreen")
    return ini[:a] + dpw.setk(app, "DefaultScreen", sid) + ini[b:], {
        "before": old, "after": str(sid)}


@optool("dpa_screen_set_sub", "Bien man thanh man PHU (popup) hoac man thuong; "
        "dat vi tri popup.", dict(SCR, is_sub=B, x=I, y=I), ["screen_id", "is_sub"],
        example={"path": "{SRC}", "screen_id": "3", "is_sub": True, "x": 100, "y": 80,
                 "out": "{TMP}/sub.dpa"})
def op_screen_set_sub(ini, sid, is_sub, x=None, y=None):
    a, end, bnd, i, j = dpw.screen_range(ini, sid)
    scr = set_many(ini[bnd[i][0]:bnd[i][1]],
                   {"IsSubScreen": 1 if is_sub else 0, "SubScreenX": x, "SubScreenY": y})
    return ini[:bnd[i][0]] + scr + ini[bnd[i][1]:], {"screen": sid, "is_sub": is_sub}


@optool("dpa_screen_import", "NHAP 1 man tu file .dpa KHAC vao file nay voi ID moi "
        "(ghep tinh nang giua cac may).", dict(SCR, from_path=S, new_id=I),
        ["from_path", "screen_id", "new_id"],
        example={"path": "{SRC}", "from_path": "{SRC_A}", "screen_id": "3",
                 "new_id": 70, "out": "{TMP}/import.dpa"})
def op_screen_import(ini, from_path, sid, new_id):
    if int(new_id) in dpw.screen_ids(ini):
        raise dpw.DpaWriteError("ID %s da ton tai" % new_id)
    h2, src = dpw.decode(from_path)
    a, end, bnd, i, j = dpw.screen_range(src, sid)
    block = dpw.setk(src[a:bnd[i][1]], "ID", int(new_id)) + src[bnd[i][1]:end]
    pics = len(re.findall(rb"\r\nPicture Name=[^\r\n]+\r\n", block))
    ids = dpw.screen_ids(ini)
    a2, end2, *_ = dpw.screen_range(ini, ids[-1])
    goto = sorted({g.decode() for g in re.findall(rb"\r\nGoToScreenID=(\d+)\r\n", block)} - {"0"})
    return ini[:end2] + block + ini[end2:], {
        "imported": str(sid), "new_id": int(new_id),
        "warning_pictures": pics, "goto_targets_from_other_file": goto,
        "note": "Kiem lai anh (Picture) va nut chuyen man tro ID cua file kia."}


@optool("dpa_screen_clear", "Xoa MOI doi tuong tren 1 man (giu man trong).", SCR,
        ["screen_id"], example={"path": "{SRC}", "screen_id": "3",
                                "out": "{TMP}/clear.dpa"})
def op_screen_clear(ini, sid):
    n = len(dpw.elements_of(ini, sid))
    return dpw._rebuild_screen(ini, sid, []), {"screen": sid, "deleted": n}


@optool("dpa_screen_move_all", "Doi MOI doi tuong 1 man di dx/dy.",
        dict(SCR, dx=I, dy=I), ["screen_id"],
        example={"path": "{SRC}", "screen_id": "2", "dx": 4, "dy": -4,
                 "out": "{TMP}/moveall.dpa"})
def op_screen_move_all(ini, sid, dx=0, dy=0):
    def fn(el, sts, n):
        return set_many(el, {"X": _int(dpw.getk(el, "X")) + int(dx),
                             "Y": _int(dpw.getk(el, "Y")) + int(dy)}), sts
    ini, n = edit_elements(ini, sid, fn)
    return ini, {"screen": sid, "moved": n}


@optool("dpa_screen_scale", "Co gian bo cuc 1 man (vd man 7 inch 800x480 -> 10 inch "
        "1024x600): nhan X/Y/rong/cao, tuy chon ca co chu.",
        dict(SCR, fx={"type": "number"}, fy={"type": "number"}, fonts=B),
        ["screen_id", "fx", "fy"],
        example={"path": "{SRC}", "screen_id": "2", "fx": 0.78125, "fy": 0.8,
                 "fonts": True, "out": "{TMP}/scale.dpa"})
def op_screen_scale(ini, sid, fx, fy, fonts=False):
    fx, fy = float(fx), float(fy)

    def fn(el, sts, n):
        g = lambda k: _int(dpw.getk(el, k))
        el = set_many(el, {"X": round(g("X") * fx), "Y": round(g("Y") * fy),
                           "Width": max(1, round(g("Width") * fx)),
                           "Height": max(1, round(g("Height") * fy))})
        if fonts:
            f = min(fx, fy)
            sts = [set_many(s, {k: max(8, round(_int(dpw.getk(s, k)) * f))
                                for k in ("FontSize0", "FontSize1") if dpw.getk(s, k)})
                   for s in sts]
        return el, sts
    ini, n = edit_elements(ini, sid, fn)
    return ini, {"screen": sid, "scaled": n}


@optool("dpa_screen_resize", "Doi KICH THUOC 1 man hinh - ghi DONG BO DocSizeX/Y "
        "(khung ve) va Width/Height (cua so man phu). Ghi thieu mot cap la man phu "
        "bi cat. Tu choi neu vuot panel, hoac con doi tuong nam ngoai khung moi "
        "(tru khi cho_cat=true).",
        dict(SCR, width=I, height=I, cho_cat=B), ["screen_id", "width", "height"],
        example={"path": "{SRC}", "screen_id": "5", "width": 960, "height": 560,
                 "out": "{TMP}/resize.dpa"})
def op_screen_resize(ini, sid, width, height, cho_cat=False):
    w, h = int(width), int(height)
    if w < 16 or h < 16:
        raise dpw.DpaWriteError("Kich thuoc qua nho: %dx%d." % (w, h))
    a, end, bnd, i, j = dpw.screen_range(ini, str(sid))
    scr = ini[bnd[i][0]:bnd[i][1]]
    pw = _int(dpw.getk(scr, "PanelSizeX")) or 1024
    ph = _int(dpw.getk(scr, "PanelSizeY")) or 600
    if w > pw or h > ph:
        raise dpw.DpaWriteError("Man %s: %dx%d vuot kich thuoc panel %dx%d."
                                % (sid, w, h, pw, ph))
    keys = ("DocSizeX", "DocSizeY", "Width", "Height")
    truoc = {k: _int(dpw.getk(scr, k)) for k in keys if dpw.getk(scr, k) != ""}
    ngoai = []
    for n, (el, _sts) in enumerate(dpw.elements_of(ini, str(sid))):
        x, y = _int(dpw.getk(el, "X")), _int(dpw.getk(el, "Y"))
        ew, eh = _int(dpw.getk(el, "Width")), _int(dpw.getk(el, "Height"))
        if x + ew > w or y + eh > h:
            ngoai.append({"index": n, "x": x, "y": y, "w": ew, "h": eh})
    if ngoai and not cho_cat:
        raise dpw.DpaWriteError(
            "Man %s: %d doi tuong nam ngoai khung %dx%d (vd %s). Don bo cuc truoc, "
            "hoac cho_cat=true." % (sid, len(ngoai), w, h, ngoai[:3]))
    sau = {"DocSizeX": w, "DocSizeY": h}
    if dpw.getk(scr, "Width") != "":       # chi man phu moi co cap Width/Height
        sau.update({"Width": w, "Height": h})
    for k, v in sau.items():
        scr = dpw.setk(scr, k, v)
    ini = ini[:bnd[i][0]] + scr + ini[bnd[i][1]:]
    return ini, {"screen": str(sid), "truoc": truoc, "sau": sau,
                 "ngoai_khung": ngoai}


@optool("dpa_screen_recolor", "Thay mau tren 1 man theo bang {'#cu': '#moi'} (moi "
        "khoa *Color cua doi tuong + trang thai + nen man).",
        dict(SCR, mapping=O), ["screen_id", "mapping"],
        example={"path": "{SRC}", "screen_id": "2",
                 "mapping": {"#FFFFFF": "#F4F5F7"}, "out": "{TMP}/recolor.dpa"})
def op_screen_recolor(ini, sid, mapping):
    mp = {str(dpw.color(k)): str(dpw.color(v)) for k, v in mapping.items()}
    cnt = [0]

    def fix(blk):
        def rep(m):
            if m.group(2).decode() in mp:
                cnt[0] += 1
                return m.group(1) + b"=" + mp[m.group(2).decode()].encode()
            return m.group(0)
        return re.sub(rb"(?<=\r\n)(\w*Color\w*)=(\d+)(?=\r\n)", rep, blk)

    def fn(el, sts, n):
        return fix(el), [fix(s) for s in sts]
    ini, _ = edit_elements(ini, sid, fn)
    a, end, bnd, i, j = dpw.screen_range(ini, sid)
    ini = ini[:bnd[i][0]] + fix(ini[bnd[i][0]:bnd[i][1]]) + ini[bnd[i][1]:]
    return ini, {"screen": sid, "colors_replaced": cnt[0]}


@optool("dpa_screen_set_font", "Dat co chu/phong/dam cho MOI chu tren 1 man (moi "
        "trang thai, ca 2 ngon ngu).", dict(SCR, size=I, name=S, bold=B),
        ["screen_id"], example={"path": "{SRC}", "screen_id": "2", "size": 18,
                                "out": "{TMP}/font.dpa"})
def op_screen_set_font(ini, sid, size=None, name=None, bold=None):
    def fn(el, sts, n):
        out = []
        for s in sts:
            if dpw.getk(s, "FontSize0"):
                s = set_many(s, {"FontSize0": size, "FontSize1": size, "FontName0": name,
                                 "FontName1": name,
                                 "FontBold": None if bold is None else int(bool(bold))})
            out.append(s)
        return el, out
    ini, n = edit_elements(ini, sid, fn)
    return ini, {"screen": sid, "elements": n}
