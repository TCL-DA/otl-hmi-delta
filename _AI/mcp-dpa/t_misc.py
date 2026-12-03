"""Nhom CHU/DICH, VE ANH, NHIEU FILE, DU LIEU/MANG, TRA CUU."""
import glob
import os
import re
import struct
import tempfile

import dpa_parser as dpa
import dpa_writer as dpw
from dpa_core import (tool, optool, group, ini_of, model, slim, sec_edit, set_many,
                      write_csv, read_csv, addr_key, reg_num, _int, REG,
                      S, I, B, O, A_I, SCR, IDXS)

EX = {"path": "{SRC}"}

# ================================================================ CHU / DICH
group("chu-dich")


def _label_op(ini, fn, screen_id=None):
    """fn(en, vi, sid, idx, state) -> (en_moi|None, vi_moi|None). Tra so o doi."""
    n = 0
    for sid in dpw.screen_ids(ini):
        if screen_id is not None and str(sid) != str(screen_id):
            continue
        items = dpw.elements_of(ini, sid)
        changed = False
        for i, (el, sts) in enumerate(items):
            new = []
            for k, st in enumerate(sts):
                if b"\r\nwTextLen0=" in st:
                    en, vi = dpw.getstr(st, "wTextLen0"), dpw.getstr(st, "wTextLen1")
                    ne, nv = fn(en, vi, str(sid), i, k)
                    if ne is not None and ne != en:
                        st, n, changed = dpw.setstr(st, "wTextLen0", ne), n + 1, True
                    if nv is not None and nv != vi and b"\r\nwTextLen1=" in st:
                        st, n, changed = dpw.setstr(st, "wTextLen1", nv), n + 1, True
                new.append(st)
            items[i] = (el, new)
        if changed:
            ini = dpw._rebuild_screen(ini, sid, items)
    return ini, n


def _labels(path):
    out = []
    for r in model(path)["elements"]:
        for k, st in enumerate(r["st"]):
            if "wTextLen0" in st:
                out.append({"screen": r["screen"], "index": r["index"], "state": k,
                            "kind": r["kind"], "en": st.get("wTextLen0", ""),
                            "vi": st.get("wTextLen1", "")})
    return out


@tool("dpa_text_export", "Xuat MOI nhan (man, index, trang thai, Anh, Viet) ra CSV "
      "de dich/soat trong Excel.", {"out_csv": S}, ["path", "out_csv"],
      example={"path": "{SRC}", "out_csv": "{TMP}/labels.csv"})
def text_export(path, out_csv):
    rows = [r for r in _labels(path) if r["en"] or r["vi"]]
    return write_csv(out_csv, ["screen", "index", "state", "kind", "en", "vi"], rows)


@optool("dpa_text_import", "Nap CSV nhan (cot screen,index,state,en,vi) - chi sua "
        "o co gia tri. state trong = moi trang thai.", {"csv_path": S}, ["csv_path"],
        example={"path": "{SRC}", "csv_path": "{TMP}/labels.csv",
                 "out": "{TMP}/timport.dpa"})
def op_text_import(ini, csv_path):
    want = {}
    for r in read_csv(csv_path):
        if r.get("screen") and r.get("index") not in (None, ""):
            key = (str(r["screen"]), int(r["index"]),
                   None if r.get("state", "") == "" else int(r["state"]))
            want[key] = (r.get("en") or None, r.get("vi") or None)

    def fn(en, vi, sid, i, k):
        w = want.get((sid, i, k)) or want.get((sid, i, None))
        return w if w else (None, None)
    ini, n = _label_op(ini, fn)
    return ini, {"labels_changed": n, "rows": len(want)}


@optool("dpa_text_replace", "Tim-thay chu trong NHAN toan project (hoac 1 man). "
        "lang: en | vi | both.", {"find": S, "replace": S, "lang": S, "screen_id": S},
        ["find", "replace"],
        example={"path": "{SRC}", "find": "Roast", "replace": "ROAST", "lang": "en",
                 "out": "{TMP}/trepl.dpa"})
def op_text_replace(ini, find, replace, lang="both", sid=None):
    def fn(en, vi, sid, i, k):
        return (en.replace(find, replace) if lang in ("en", "both") else None,
                vi.replace(find, replace) if lang in ("vi", "both") else None)
    ini, n = _label_op(ini, fn, sid)
    if not n:
        raise dpw.DpaWriteError("Khong co nhan nao chua '%s'" % find)
    return ini, {"labels_changed": n}


@optool("dpa_text_translate", "Dien tieng Viet cho NHAN theo tu dien {'Anh': 'Viet'} "
        "(khop nguyen nhan). overwrite=false chi dien o trong.",
        {"dictionary": O, "overwrite": B}, ["dictionary"],
        example={"path": "{SRC}", "dictionary": {"START": "BAT DAU"}, "overwrite": True,
                 "out": "{TMP}/ttr.dpa"})
def op_text_translate(ini, dictionary, overwrite=False):
    d = {k.strip().lower(): v for k, v in dictionary.items()}

    def fn(en, vi, sid, i, k):
        t = d.get(en.strip().lower())
        return None, (t if t and (overwrite or not vi.strip()) else None)
    ini, n = _label_op(ini, fn)
    return ini, {"labels_changed": n}


@tool("dpa_text_untranslated", "Nhan CHUA dich: tieng Viet trong hoac y het tieng "
      "Anh.", example=EX)
def text_untranslated(path):
    rows = [r for r in _labels(path)
            if r["en"].strip() and (not r["vi"].strip() or r["vi"].strip() == r["en"].strip())]
    return {"count": len(rows), "labels": rows[:200]}


@optool("dpa_text_copy_en_to_vi", "O tieng Viet trong -> chep tieng Anh sang (de "
        "tho khong thay o trang khi chuyen ngon ngu).", {}, [],
        example={"path": "{SRC}", "out": "{TMP}/tcopy.dpa"})
def op_text_copy_en_to_vi(ini):
    ini, n = _label_op(ini, lambda en, vi, s, i, k: (None, en if en.strip() and not vi.strip() else None))
    return ini, {"labels_changed": n}


# ================================================================ VE ANH
group("ve-anh")


def _render(path, sid, out_png, scale=1, state=0):
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    return dpw.render(path, sid, out_png, scale=scale, state=state)


@tool("dpa_render_all", "Ve MOI man hinh ra PNG vao 1 thu muc.", {"out_dir": S, "scale": I},
      ["path", "out_dir"], example={"path": "{SRC}", "out_dir": "{TMP}/png"})
def render_all(path, out_dir, scale=1):
    head, ini = ini_of(path)
    made = []
    for sid in dpw.screen_ids(ini):
        p = os.path.join(out_dir, "screen_%s.png" % sid)
        _render(path, sid, p, scale)
        made.append(p)
    return {"files": made}


@tool("dpa_render_sheet", "Bang tong hop MOI man trong 1 anh (co ten man) - xem "
      "nhanh ca project.", {"out_png": S, "cols": I}, ["path", "out_png"],
      example={"path": "{SRC}", "out_png": "{TMP}/sheet.png"})
def render_sheet(path, out_png, cols=3):
    from PIL import Image, ImageDraw, ImageFont
    head, ini = ini_of(path)
    names = {s["id"]: s["name"] for s in model(path)["screens"]}
    tmp = tempfile.mkdtemp(prefix="dpasheet_")
    tiles = []
    for sid in dpw.screen_ids(ini):
        p = os.path.join(tmp, "%s.png" % sid)
        _render(path, sid, p)
        im = Image.open(p).convert("RGB")
        im.thumbnail((400, 240))
        tiles.append((str(sid), im))
    cols = max(1, int(cols))
    W, H = 410, 270
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W, rows * H), (240, 240, 240))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 14)
    for n, (sid, im) in enumerate(tiles):
        x, y = (n % cols) * W + 5, (n // cols) * H + 22
        sheet.paste(im, (x, y))
        dr.text((x, y - 18), "%s: %s" % (sid, names.get(sid, "")), fill=(20, 20, 20), font=font)
    sheet.save(out_png)
    return {"png": out_png, "screens": len(tiles)}


def _overlay(path, screen_id, out_png, draw_fn, scale=1, state=0):
    from PIL import Image, ImageDraw, ImageFont
    _render(path, screen_id, out_png, scale, state)
    im = Image.open(out_png).convert("RGB")
    dr = ImageDraw.Draw(im)
    font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 11 * scale)
    rows = [r for r in model(path)["elements"] if r["screen"] == str(screen_id)]
    for r in rows:
        draw_fn(dr, font, r, scale)
    im.save(out_png)
    return {"png": out_png, "elements": len(rows)}


@tool("dpa_render_overlay", "Ve man + GHI DE so index (mode=indices) hoac dia chi "
      "(mode=addresses) len tung doi tuong - de chi dung cho can sua.",
      dict(SCR, out_png=S, mode=S, scale=I), ["path", "screen_id", "out_png"],
      example={"path": "{SRC}", "screen_id": "2", "out_png": "{TMP}/ov.png",
               "mode": "indices"})
def render_overlay(path, screen_id, out_png, mode="indices", scale=1):
    def fn(dr, font, r, s):
        if r["type"] == "10" and mode == "addresses":
            return
        txt = str(r["index"]) if mode == "indices" else (
            (addr_key(r["write"]) if r["write"] != "None" else addr_key(r["read"]))
            .split("@")[-1] if (r["write"] != "None" or r["read"] != "None") else "")
        if not txt:
            return
        x, y = r["x"] * s, r["y"] * s
        dr.rectangle([x, y, x + r["w"] * s, y + r["h"] * s], outline=(255, 0, 170))
        bb = dr.textbbox((x, y), txt, font=font)
        dr.rectangle(bb, fill=(255, 0, 170))
        dr.text((x, y), txt, fill=(255, 255, 255), font=font)
    return _overlay(path, screen_id, out_png, fn, scale)


@tool("dpa_render_diff", "So 2 file 1 man BANG ANH: trai A, giua B, phai vung khac "
      "(to do).", dict(SCR, path_a=S, path_b=S, out_png=S),
      ["path_a", "path_b", "screen_id", "out_png"],
      example={"path_a": "{SRC_A}", "path_b": "{SRC}", "screen_id": "2",
               "out_png": "{TMP}/rdiff.png"})
def render_diff(path_a, path_b, screen_id, out_png):
    from PIL import Image, ImageChops
    t = tempfile.mkdtemp(prefix="dpadiff_")
    pa, pb = os.path.join(t, "a.png"), os.path.join(t, "b.png")
    _render(path_a, screen_id, pa)
    _render(path_b, screen_id, pb)
    a, b = Image.open(pa).convert("RGB"), Image.open(pb).convert("RGB")
    b = b.resize(a.size)
    d = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 16 else 0)
    red = Image.new("RGB", a.size, (230, 30, 30))
    mix = Image.composite(red, a.point(lambda v: v // 3 + 170), d)
    out = Image.new("RGB", (a.width * 3 + 20, a.height), (255, 255, 255))
    out.paste(a, (0, 0))
    out.paste(b, (a.width + 10, 0))
    out.paste(mix, (a.width * 2 + 20, 0))
    out.save(out_png)
    changed = sum(1 for v in d.getdata() if v)
    return {"png": out_png, "changed_pixels": changed,
            "changed_pct": round(100.0 * changed / (a.width * a.height), 2)}


@tool("dpa_render_touch_map", "Ban do vung BAM: xanh = du lon cho gang tay, do = "
      "qua nho.", dict(SCR, out_png=S, min_w=I, min_h=I), ["path", "screen_id", "out_png"],
      example={"path": "{SRC}", "screen_id": "2", "out_png": "{TMP}/touch.png"})
def render_touch_map(path, screen_id, out_png, min_w=136, min_h=76):
    def fn(dr, font, r, s):
        if r["type"] in ("1", "6"):
            ok = r["w"] >= min_w and r["h"] >= min_h
            dr.rectangle([r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]],
                         outline=(20, 170, 60) if ok else (230, 30, 30), width=3)
    return _overlay(path, screen_id, out_png, fn)


@tool("dpa_render_state", "Ve man voi doi tuong o trang thai 'state' (1 = nut BAT, "
      "den SANG).", dict(SCR, out_png=S, state=I, scale=I), ["path", "screen_id", "out_png"],
      example={"path": "{SRC}", "screen_id": "2", "out_png": "{TMP}/on.png", "state": 1})
def render_state(path, screen_id, out_png, state=1, scale=1):
    return _render(path, screen_id, out_png, scale, state)


@tool("dpa_render_alarm_sheet", "Bang MA LOI in duoc (so, Anh, Viet, dia chi) ra PNG "
      "- dan canh may cho tho tra.", {"out_png": S}, ["path", "out_png"],
      example={"path": "{SRC}", "out_png": "{TMP}/alarms.png"})
def render_alarm_sheet(path, out_png):
    from PIL import Image, ImageDraw, ImageFont
    al = dpa.alarms(dpa.load(path))
    f = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 16)
    fb = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 16)
    H = 34 * (len(al) + 1) + 20
    im = Image.new("RGB", (1400, H), (255, 255, 255))
    dr = ImageDraw.Draw(im)
    cols = [(10, "So"), (70, "English"), (620, "Tieng Viet"), (1170, "Dia chi")]
    for x, t in cols:
        dr.text((x, 10), t, fill=(0, 0, 0), font=fb)
    for n, a in enumerate(al, 1):
        y = 10 + 34 * n
        if n % 2:
            dr.rectangle([0, y - 4, 1400, y + 28], fill=(242, 244, 247))
        m = a["messages"] + ["", ""]
        for (x, _), t in zip(cols, [str(a["no"]), m[0][:60], m[1][:60], a["addr"].split("@")[-1]]):
            dr.text((x, y), t, fill=(20, 20, 20), font=f)
    im.save(out_png)
    return {"png": out_png, "alarms": len(al)}


# ================================================================ NHIEU FILE
group("nhieu-file")
DIR = {"dir": {"type": "string", "description": "Thu muc chua .dpa (quet ca thu muc con)"}}
EXD = {"dir": "{DIR}"}


def _files(d):
    fs = sorted(glob.glob(os.path.join(d, "**", "*.dpa"), recursive=True))
    if not fs:
        raise FileNotFoundError("Khong co file .dpa trong %s" % d)
    return fs


@tool("dpa_bulk_inventory", "Kiem ke MOI file .dpa trong thu muc: ten, model HMI, so "
      "man/doi tuong/canh bao, ngay sua.", DIR, ["dir"], example=EXD)
def bulk_inventory(dir):
    import time as _t
    out = []
    for f in _files(dir):
        try:
            d = dpa.load(f)
            info = dpa.app_info(d)
            out.append({"file": f, "name": info.get("Name"), "panel": info.get("PanelName"),
                        "screens": len(dpa.screens(d)), "alarms": len(dpa.alarms(d)),
                        "modified": _t.strftime("%Y-%m-%d", _t.localtime(os.path.getmtime(f)))})
        except Exception as e:
            out.append({"file": f, "error": str(e)})
    return {"count": len(out), "files": out}


@tool("dpa_bulk_validate", "Kiem cau truc MOI file trong thu muc.", DIR, ["dir"],
      example=EXD)
def bulk_validate(dir):
    rows = []
    for f in _files(dir):
        try:
            v = dpw.validate(f)
            rows.append({"file": f, "ok": v["ok"], "errors": v["errors"][:3]})
        except Exception as e:
            rows.append({"file": f, "ok": False, "errors": [str(e)]})
    return {"ok": sum(r["ok"] for r in rows), "total": len(rows), "files": rows}


@tool("dpa_bulk_diff_baseline", "So MOI file voi 1 file goc: khac bao nhieu man/dia "
      "chi/canh bao/macro.", dict(DIR, baseline=S), ["dir", "baseline"],
      example={"dir": "{DIR}", "baseline": "{SRC}"})
def bulk_diff_baseline(dir, baseline):
    out = []
    for f in _files(dir):
        if os.path.abspath(f) == os.path.abspath(baseline):
            continue
        d = dpa.diff(baseline, f)
        out.append({"file": f,
                    "screens": len(d["screens"]["only_in_a"]) + len(d["screens"]["only_in_b"]),
                    "addresses": len(d["addresses"]["only_in_a"]) + len(d["addresses"]["only_in_b"]),
                    "alarms": len(d["alarms"]["text_changed"]),
                    "macros": d["macros"]["only_in_a"] + d["macros"]["only_in_b"]})
    return {"baseline": baseline, "files": out}


@tool("dpa_bulk_find_address", "File nao dung 1 dia chi.", dict(DIR, addr=S),
      ["dir", "addr"], example={"dir": "{DIR}", "addr": "40085"})
def bulk_find_address(dir, addr):
    import t_addr
    out = []
    for f in _files(dir):
        n = t_addr.addr_usage(f, addr)["count"]
        if n:
            out.append({"file": f, "uses": n})
    return {"addr": addr, "files": out}


@tool("dpa_bulk_find_text", "File nao co chu nay (nhan, canh bao, ten man, macro).",
      dict(DIR, text=S), ["dir", "text"], example={"dir": "{DIR}", "text": "burner"})
def bulk_find_text(dir, text):
    q = text.lower()
    out = []
    for f in _files(dir):
        d = dpa.load(f)
        hits = sum(q in (e["label"]).lower() for e in dpa.elements(d))
        hits += sum(q in " ".join(a["messages"]).lower() for a in dpa.alarms(d))
        hits += sum(q in (s["name"]).lower() for s in dpa.screens(d))
        if hits:
            out.append({"file": f, "hits": hits})
    return {"text": text, "files": out}


@tool("dpa_bulk_replace_address", "Doi dia chi tren NHIEU file mot luot, ghi ban moi "
      "vao out_dir (khong dung file goc).", dict(DIR, mapping=O, out_dir=S),
      ["dir", "mapping", "out_dir"], readonly=False,
      example={"dir": "{DIR}", "mapping": {"40085": "40086"}, "out_dir": "{TMP}/bulk"})
def bulk_replace_address(dir, mapping, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    out = []
    for f in _files(dir):
        dst = os.path.join(out_dir, os.path.basename(f))
        try:
            r = dpw.replace_address(f, mapping, dst, dry_run=False)
            out.append({"file": f, "out": dst, "vars": r["var_changed"],
                        "macro_lines": r["macro_lines_changed"]})
        except dpw.DpaWriteError as e:
            out.append({"file": f, "skipped": str(e)})
    return {"files": out}


@tool("dpa_bulk_export", "Xuat CSV dia chi/canh bao/doi tuong cho MOI file.",
      dict(DIR, out_dir=S), ["dir", "out_dir"],
      example={"dir": "{DIR}", "out_dir": "{TMP}/bulkcsv"})
def bulk_export(dir, out_dir):
    return {"files": [dpw.export_csv(f, out_dir)["files"] for f in _files(dir)]}


@tool("dpa_bulk_alarms_matrix", "Bang canh bao x file: so hieu nao co o file nao, "
      "chu co khac nhau khong.", DIR, ["dir"], example=EXD)
def bulk_alarms_matrix(dir):
    mat = {}
    fs = _files(dir)
    for f in fs:
        for a in dpa.alarms(dpa.load(f)):
            mat.setdefault(a["no"], {})[os.path.basename(f)] = (a["messages"] or [""])[0]
    rows = [{"no": k, "files": len(v), "variants": len(set(v.values())), "texts": v}
            for k, v in sorted(mat.items())]
    return {"files": len(fs), "alarms": rows}


@tool("dpa_bulk_render", "Anh thu nho (nhung trong file) cua MOI file ghep 1 tam.",
      dict(DIR, out_png=S), ["dir", "out_png"],
      example={"dir": "{DIR}", "out_png": "{TMP}/bulk_thumbs.png"})
def bulk_render(dir, out_png):
    from PIL import Image, ImageDraw, ImageFont
    import t_lua_project
    fs = _files(dir)
    t = tempfile.mkdtemp(prefix="dpathumb_")
    cols = 4
    W, H = 340, 230
    sheet = Image.new("RGB", (cols * W, ((len(fs) + cols - 1) // cols) * H), (245, 245, 245))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 12)
    for n, f in enumerate(fs):
        p = os.path.join(t, "%d.png" % n)
        try:
            t_lua_project.thumbnail(f, p, 2)
            im = Image.open(p)
        except Exception:
            continue
        x, y = (n % cols) * W + 5, (n // cols) * H + 5
        sheet.paste(im, (x, y))
        dr.text((x, y + 195), os.path.basename(f)[:48], fill=(0, 0, 0), font=font)
    sheet.save(out_png)
    return {"png": out_png, "files": len(fs)}


# ================================================================ DU LIEU / MANG
group("du-lieu-mang")


@tool("dpa_recipe_export_csv", "Xuat bang cong thuc ra CSV (nhom, w0, w1...).",
      {"out_csv": S}, ["path", "out_csv"],
      example={"path": "{SRC}", "out_csv": "{TMP}/recipe.csv"})
def recipe_export_csv(path, out_csv):
    r = dpa.recipe_data(dpa.load(path))
    L = r.get("words_per_group", 0)
    cols = ["group"] + ["w%d" % i for i in range(L)]
    rows = [[g + 1] + vals for g, vals in enumerate(r.get("groups", []))]
    return write_csv(out_csv, cols, rows)


@optool("dpa_recipe_import_csv", "Nap CSV cong thuc (group, w0, w1...) vao file.",
        {"csv_path": S}, ["csv_path"],
        example={"path": "{SRC}", "csv_path": "{TMP}/recipe.csv", "out": "{TMP}/rcpimp.dpa"})
def op_recipe_import_csv(ini, csv_path):
    n = 0
    for r in read_csv(csv_path):
        vals = [int(r[k]) for k in sorted((k for k in r if re.fullmatch(r"w\d+", k)),
                                          key=lambda k: int(k[1:])) if r[k] != ""]
        if r.get("group") and vals:
            ini, _ = dpw._op_set_recipe(ini, int(r["group"]), vals)
            n += 1
    return ini, {"groups_written": n}


@optool("dpa_recipe_fill", "Dat cung gia tri cho day nhom start..end.",
        {"start": I, "end": I, "values": A_I}, ["start", "end", "values"],
        example={"path": "{SRC}", "start": 10, "end": 20, "values": [0],
                 "out": "{TMP}/rcpfill.dpa"})
def op_recipe_fill(ini, start, end, values):
    for g in range(int(start), int(end) + 1):
        ini, _ = dpw._op_set_recipe(ini, g, values)
    return ini, {"groups": [int(start), int(end)], "values": values}


@optool("dpa_recipe_enable", "Bat/tat chuc nang cong thuc.", {"enabled": B},
        ["enabled"], example={"path": "{SRC}", "enabled": True, "out": "{TMP}/rcpen.dpa"})
def op_recipe_enable(ini, enabled):
    return sec_edit(ini, "Recipe", lambda b: (set_many(b, {"EnableRcp": enabled}),
                                              {"enabled": bool(enabled)}))


@optool("dpa_history_enable_csv", "Bat/tat xuat CSV cho bo dem History.",
        {"no": I, "enabled": B}, ["enabled"],
        example={"path": "{SRC}", "enabled": True, "out": "{TMP}/hcsv.dpa"})
def op_history_enable_csv(ini, enabled, no=1):
    return sec_edit(ini, "History", lambda b: (
        set_many(b, {"ExportCSV%02d" % int(no): enabled}), {"no": int(no), "csv": bool(enabled)}))


@optool("dpa_history_interlock", "Dieu kien CHO PHEP ghi History (vd chi ghi khi dang "
        "rang). var='None' de bo.", {"no": I, "var": S}, ["var"],
        example={"path": "{SRC}", "var": "{Link2}1@B1", "out": "{TMP}/hil.dpa"})
def op_history_interlock(ini, var, no=1):
    k = "%02d" % int(no)
    return sec_edit(ini, "History", lambda b: (set_many(b, {
        "EnableInterlock" + k: 0 if var == "None" else 1, "InterlockVar" + k: var}),
        {"no": int(no), "interlock": var}))


def _mtcp(ini):
    blk = ini[slice(*dpw._sec(ini, "Modbus_TCP_Server"))]
    rows = []
    for i in range(1, 100):
        k = "%03d" % i
        if ("\r\nDataMode%s=" % k).encode() not in blk:
            break
        rows.append({"row": i, "mode": dpw.getk(blk, "DataMode" + k),
                     "start": _int(dpw.getk(blk, "StartAddr" + k)),
                     "length": _int(dpw.getk(blk, "Length" + k)),
                     "mem": dpw.getk(blk, "MemAddr" + k)})
    return rows


@tool("dpa_modbus_lookup", "Dia chi Modbus TCP (so thanh ghi/coil) -> o nho HMI "
      "tuong ung theo bang anh xa.", {"modbus_addr": I}, ["path", "modbus_addr"],
      example={"path": "{SRC}", "modbus_addr": 10})
def modbus_lookup(path, modbus_addr):
    head, ini = ini_of(path)
    a = int(modbus_addr)
    hits = []
    for r in _mtcp(ini):
        if r["mode"] != "255" and r["start"] <= a < r["start"] + r["length"]:
            m = re.match(r"(\$M?)(\d+)(?:\.(\d+))?", r["mem"])
            off = a - r["start"]
            mem = r["mem"]
            if m:
                mem = "%s%d" % (m.group(1), int(m.group(2)) + off) if m.group(3) is None \
                    else "%s%d.%d" % (m.group(1), int(m.group(2)) + (int(m.group(3)) + off) // 16,
                                      (int(m.group(3)) + off) % 16)
            hits.append(dict(r, hmi_mem=mem))
    return {"modbus_addr": a, "matches": hits,
            "note": "DataMode la ma DIAScreen (file OTL: 0 = bit, 4 = word)."}


@optool("dpa_modbus_tcp_set_map", "Sua 1 dong bang anh xa Modbus TCP server "
        "(row 1..; mode 255 = tat dong).", {"row": I, "mode": I, "start": I, "length": I,
                                            "mem": S}, ["row"],
        example={"path": "{SRC}", "row": 5, "mode": 4, "start": 3001, "length": 100,
                 "mem": "$M1000", "out": "{TMP}/mtcp.dpa"})
def op_modbus_tcp_set_map(ini, row, mode=None, start=None, length=None, mem=None):
    k = "%03d" % int(row)

    def fn(b):
        if ("\r\nDataMode%s=" % k).encode() not in b:
            raise dpw.DpaWriteError("Khong co dong %s" % row)
        return set_many(b, {"DataMode" + k: mode, "StartAddr" + k: start,
                            "Length" + k: length, "MemAddr" + k: mem}), {"row": int(row)}
    return sec_edit(ini, "Modbus_TCP_Server", fn)


@optool("dpa_set_ethernet_ports", "Cong TCP cua HMI: lien lac (CommEthPort) va Modbus "
        "TCP (ModbusPort).", {"comm_port": I, "modbus_port": I}, [],
        example={"path": "{SRC}", "modbus_port": 1502, "out": "{TMP}/ports.dpa"})
def op_set_ethernet_ports(ini, comm_port=None, modbus_port=None):
    for p in (comm_port, modbus_port):
        if p is not None and not 1 <= int(p) <= 65535:
            raise dpw.DpaWriteError("Cong 1..65535")
    return sec_edit(ini, "Ethernet", lambda b: (set_many(b, {
        "CommEthPort": comm_port, "ModbusPort": modbus_port}),
        {"comm_port": comm_port, "modbus_port": modbus_port}))


@optool("dpa_web_monitor_set", "Web Monitor (/RemoteMon/): bat/tat, chu ky lam moi, "
        "so dong/trang, mat khau.", {"enabled": B, "refresh_s": I, "rows": I, "password": S},
        [], example={"path": "{SRC_WEB}", "enabled": True, "refresh_s": 10,
                     "password": "Web2026", "out": "{TMP}/web.dpa"})
def op_web_monitor_set(ini, enabled=None, refresh_s=None, rows=None, password=None):
    if password is not None and not re.fullmatch(r"[0-9A-Za-z]{4,8}", password):
        raise dpw.DpaWriteError("Mat khau 4-8 chu/so")
    return sec_edit(ini, "WEB_OUTPUT", lambda b: (set_many(b, {
        "Enable": enabled, "RefreshTime": refresh_s, "RowPerPage": rows,
        "Password": password}), {"enabled": enabled, "password_changed": password is not None}))


@tool("dpa_ports", "Moi cong TCP HMI co the mo (de khai bao tuong lua / tai lieu "
      "IT): dich vu, cong, dang bat khong.", example=EX)
def ports(path):
    s = dpa.network(dpa.load(path))["services"]
    rows = [{"service": "modbus_tcp_server", "port": s["modbus_tcp_server"]["port"],
             "enabled": bool(s["modbus_tcp_server"]["map"])},
            {"service": "ftp", "port": s["ftp_server"]["port"], "enabled": s["ftp_server"]["enabled"]},
            {"service": "vnc", "port": s["vnc_server"]["port"], "enabled": s["vnc_server"]["enabled"]},
            {"service": "vnc_web", "port": s["vnc_server"]["web_port"], "enabled": s["vnc_server"]["enabled"]},
            {"service": "web_monitor", "port": "80", "enabled": s["web_monitor"]["enabled"]},
            {"service": "remote_control", "port": s["remote_control"]["port"],
             "enabled": s["remote_control"]["enabled"]},
            {"service": "comm_eth", "port": s["comm_eth_port"], "enabled": None}]
    return {"ports": rows}


# ================================================================ TRA CUU
group("tra-cuu")


@tool("dpa_tools_catalog", "Danh muc MOI cong cu theo nhom (doc/ghi) - bat dau tu day "
      "khi chua biet dung cong cu nao.", {"group": S}, [], example={})
def tools_catalog(group=None):
    out = {}
    for name, t in REG.items():
        if group and t["group"] != group:
            continue
        out.setdefault(t["group"], []).append(
            {"name": name, "write": not t["readonly"], "desc": t["desc"][:110]})
    return {"groups": {k: len(v) for k, v in out.items()}, "tools": out}


@tool("dpa_type_codes", "Bang ma loai doi tuong (Type.SubType) -> y nghia; neu co "
      "path thi dem so luong trong file.", {}, [], example={"path": "{SRC}"})
def type_codes(path=None):
    from dpa_core import TYPE_NAMES
    res = {"codes": TYPE_NAMES}
    if path:
        cnt = {}
        for r in model(path)["elements"]:
            k = "%s.%s" % (r["type"], r["sub"])
            cnt[k] = cnt.get(k, 0) + 1
        res["in_file"] = dict(sorted(cnt.items(), key=lambda x: -x[1]))
    return res


KEYS = {
    "X/Y/Width/Height": "Toa do + kich thuoc tuyet doi (px), khong co reflow.",
    "ReadVar/WriteVar": "Dia chi doc/ghi, dang {Link2}1@W40001 (PLC) hoac $M37 (noi bo).",
    "VisibleVar": "Thanh ghi an/hien doi tuong.",
    "InterLockVar/InterLockLevel": "Khoa lien dong: chi thao tac khi bit/thanh ghi thoa.",
    "GoToScreenID/GoToScreenName": "Man dich cua nut chuyen man.",
    "MinValue/MaxValue": "Gioi han o nhap so.",
    "IntNum/DotNum": "So chu so nguyen / thap phan hien thi.",
    "MemFmt": "Dinh dang du lieu (2 = word co dau o file OTL).",
    "Level": "Cap bao mat can de thao tac.",
    "ConFirmWindow": "Hop xac nhan truoc khi thuc hien.",
    "nPartsID": "Hinh nut tu thu vien (icon) - dat 0 KHONG go duoc icon.",
    "GroupID": "Nhom doi tuong (0 = khong nhom).",
    "FontColor/FgFillColor/FgColor/BgColor": "Mau trong [State], COLORREF BGR: R|G<<8|B<<16.",
    "FontSize0/FontSize1": "Co chu khe ngon ngu 0 (Anh) / 1 (Viet).",
    "wTextLen0/wTextLen1": "Nhan Anh/Viet - UTF-16LE, o do dai tinh ca 2 byte null.",
    "FontAlign": "Can chu (ma so DIAScreen).",
    "Twinkles": "Nhap nhay o trang thai.",
    "*MacroLen": "Macro DA BIEN DICH ngay sau: header \\x02REV + dong (ma 4 byte + 5 chuoi + 12 byte co).",
    "AlarmVarNNN": "Dia chi kich hoat canh bao NNN (danh so thua).",
    "wMessageLenNNN-000/001": "Noi dung canh bao Anh/Viet.",
    "LuaXmlFileLen": "So byte XML chua ma Lua (base64).",
    "DefaultScreen": "Man khoi dong.",
    "LanguageEnableN": "Bat ngon ngu khe N.",
    "CommPLCPassword0": "Mat khau PLC cua lien ket 0.",
}


@tool("dpa_explain_key", "Giai thich 1 khoa trong file .dpa (vd 'VisibleVar', "
      "'MacroLen'); bo trong = ca bang.", {"key": S}, [], example={"key": "Visible"})
def explain_key(key=None):
    if not key:
        return KEYS
    k = key.lower()
    return {n: v for n, v in KEYS.items() if k in n.lower()} or {"note": "Chua co trong "
            "bang - dung dpa_find_key / dpa_element_detail de xem gia tri that."}


@tool("dpa_find_key", "Tim 1 KHOA tho (regex) o moi noi trong file: gia tri + thuoc "
      "section/man/doi tuong nao. Cho nguoi can dao sau.", {"key": S, "limit": I},
      ["path", "key"], example={"path": "{SRC}", "key": "^SaveScr"})
def find_key(path, key, limit=100):
    from dpa_core import locate
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
        raise ValueError("limit phai la so nguyen trong khoang 1..1000")
    _head, ini = ini_of(path)
    where = locate(ini)
    rx = re.compile(key)
    # Chỉ quét các khoảng văn bản. Chuỗi UTF-16, macro, Lua và bank ảnh có thể chứa
    # byte trông giống ``Key=Value`` nhưng đó không phải khoá cấu hình thật.
    protected = dpw._protected(ini)
    ranges = []
    pos = 0
    for a, b in protected:
        a, b = max(0, a), min(len(ini), b)
        if pos < a:
            ranges.append((pos, a))
        pos = max(pos, b)
    if pos < len(ini):
        ranges.append((pos, len(ini)))

    line_rx = re.compile(rb"(?:\A|\r\n)([A-Za-z_][A-Za-z0-9_ -]*)=([^\r\n]*)")
    hits = []
    truncated = False
    for a, b in ranges:
        for m in line_rx.finditer(ini, a, b):
            k = m.group(1).decode("latin1")
            if not rx.search(k):
                continue
            if len(hits) >= limit:
                truncated = True
                break
            offset = m.start(1)
            hits.append(dict(key=k, value=m.group(2).decode("latin1", "replace"),
                             **where(offset)))
        if truncated:
            break
    return {"count": len(hits), "truncated": truncated, "hits": hits}


@tool("dpa_health", "Kham tong quat 1 file: cau truc hop le, diem suc khoe, loi an "
      "toan, so dia chi thieu firmware.", example=EX)
def health(path):
    v = dpw.validate(path)
    sc = REG["dpa_lint_score"]["fn"](path=path)
    sec = REG["dpa_lint_security"]["fn"](path=path)
    try:
        fw = REG["dpa_fw_crosscheck"]["fn"](path=path)
    except Exception as e:
        fw = {"error": str(e)}
    return {"structure_ok": v["ok"], "score": sc["score"], "security_issues": sec["count"],
            "firmware": fw}


@tool("dpa_server_info", "Phien ban server, so cong cu theo nhom, giao thuc ho tro.",
      {}, [], example={})
def server_info():
    import sys
    # server chay duoi ten __main__ - 'import server' se nap LAI ca server
    server = sys.modules.get("server") or sys.modules["__main__"]
    g = {}
    for t in REG.values():
        g[t["group"]] = g.get(t["group"], 0) + 1
    return {"version": server.VERSION, "tools_total": len(server.TOOLS),
            "registry_groups": g, "protocols": list(server.PROTOCOLS)}


# ================================================================ MODEL PANEL
# Model nam HAI cho trong payload: khoa so `ModelName` va chuoi ASCII ten model.
# Phai doc/sua CA HAI moi dong bo. Do tren 32 file O Tesla 02/10/2026.
MODEL_MA = {
    "268505088": "DOP-110WS",
    "268505090": "DOP-110CS",
}
MODEL_TEN = {v: k for k, v in MODEL_MA.items()}
_RX_MODEL = re.compile(rb"\r\nModelName=(\d+)\r\n")
_RX_TEN = re.compile(rb"DOP-1[0-9]{2}[A-Z]{2}")


def _doc_model(ini, ky=False):
    """(ma, ten, nguon). Nhanh: ma so thuong nam dau file -> quet 64 KB truoc."""
    m = _RX_MODEL.search(ini, 0, 65536) or _RX_MODEL.search(ini)
    ma = m.group(1).decode() if m else None
    ten = MODEL_MA.get(ma)
    if ten and not ky:
        return ma, ten, "bang ma"
    # chua biet ma, hoac doi kiem ky -> quet chuoi (bo magic kho anh DOP-100IMAGE1.0)
    hits = {h.decode() for h in _RX_TEN.findall(ini)} - {"DOP-100IM"}
    return ma, (sorted(hits)[0] if hits else ten), "quet chuoi"


@tool("dpa_model", "Model panel cua file (DOP-110WS / DOP-110CS...) + do phan giai - "
      "KHONG can mo DIAScreen. kiem_ky=true thi quet them chuoi trong payload de "
      "doi chieu voi ma so.",
      {"kiem_ky": B}, example={"path": "{SRC}"})
def model_doc(path, kiem_ky=False):
    head, ini = ini_of(path)
    ma, ten, nguon = _doc_model(ini, kiem_ky)
    r = {"model": ten, "ModelName": ma, "nguon": nguon}
    for k in ("DocSizeX", "DocSizeY"):
        g = re.search((r"\r\n" + k + r"=([^\r\n]*)\r\n").encode(), ini)
        if g:
            r[k] = g.group(1).decode()
    if kiem_ky:
        hits = {h.decode() for h in _RX_TEN.findall(ini)} - {"DOP-100IM"}
        r["chuoi_trong_payload"] = sorted(hits)
        r["khop"] = (MODEL_MA.get(ma) in hits) if ma else None
    return r


@optool("dpa_set_model", "DOI model panel (vd 'DOP-110WS'): sua CA khoa ModelName "
        "lan chuoi ten trong payload. CHI dung khi hai model CUNG do phan giai - "
        "khac co man thi phai dung Change Model cua DIAScreen de no tinh lai toa do.",
        {"model": S}, ["model"],
        example={"path": "{SRC}", "model": "DOP-110WS", "out": "{TMP}/model.dpa"})
def op_set_model(ini, model):
    ten = str(model).strip().upper()
    if ten not in MODEL_TEN:
        raise dpw.DpaWriteError("Chua biet model %r - da biet: %s"
                                % (model, ", ".join(sorted(MODEL_TEN))))
    ma_cu, ten_cu, _ = _doc_model(ini, ky=True)
    if ten_cu == ten:
        return ini, {"doi": False, "detail": "file da la %s" % ten}
    ma_moi = MODEL_TEN[ten]
    n1 = len(_RX_MODEL.findall(ini))
    ini = _RX_MODEL.sub(("\r\nModelName=%s\r\n" % ma_moi).encode(), ini)
    n2 = 0
    if ten_cu and len(ten_cu) == len(ten):
        n2 = ini.count(ten_cu.encode())
        ini = ini.replace(ten_cu.encode(), ten.encode())
    return ini, {"doi": True, "tu": ten_cu, "sang": ten,
                 "ModelName": "%s -> %s" % (ma_cu, ma_moi),
                 "so_cho_ma": n1, "so_cho_chuoi": n2,
                 "nhac": "Mo thu trong DIAScreen xac nhan truoc khi nap xuong panel"}
