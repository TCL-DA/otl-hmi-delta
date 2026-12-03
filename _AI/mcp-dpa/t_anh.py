# -*- coding: utf-8 -*-
"""Nhom ANH + DUNG MAN: bank anh, gan anh cho doi tuong, nhap doi tuong tu file
.dpa khac, va dieu khien cua so DIAScreen dang mo.

Gop tu repo SangTDH-HT/DIA_MCP_Sever (dpa/picbank.py, dpa/edit.py, dpa/editor.py,
import_icons.py) - phan giai ma bank anh va cach nap lai editor la cua repo do;
o day viet lai theo mo hinh byte cua bo cong cu nay va kiem lai tren file that.
"""
import os
import re
import struct

import dpa_editor as ed
import dpa_picbank as pb
import dpa_writer as dpw
from dpa_core import tool, optool, group, ini_of, S, I, B, SCR, IDX

group("anh")

ICON_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "lucide")
EX = {"path": "{SRC}"}


def _raster(files, size, color, tmp_dir):
    """Duong dan anh -> danh sach anh raster. SVG thi ve ra PNG truoc."""
    out = []
    for f in files:
        if str(f).lower().endswith(".svg"):
            png = os.path.join(tmp_dir, os.path.basename(f)[:-4] + ".png")
            out.append(pb.svg_png(f, png, int(size), color))
        else:
            out.append(f)
    return out


def _bg(background):
    """'#606B6B' | [96,101,107] -> (R, G, B). None de giu alpha."""
    if background is None:
        return None
    if isinstance(background, str):
        s = background.lstrip("#")
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    return tuple(int(v) for v in background)[:3]


# ------------------------------------------------------------------ doc bank
@tool("dpa_pic_list", "Liet ke BANK ANH cua project: so thu tu (chinh la so trong "
      "'Picture Name'), kich thuoc, so byte. Bank rieng cua project la 'PicBank01'; "
      "'$Modern*.pib' la thu vien san cua Delta.",
      {"limit": I}, ["path"], example=dict(EX, limit=8))
def pic_list(path, limit=200):
    head, ini = ini_of(path)
    pics = pb.read(ini)
    pre = pb.app_name(ini)
    return {"images": len(pics), "prefix": pre,
            "bank_bytes": sum(len(r) for _, _, _, r in pics) + len(pb.MAGIC),
            "note": "Ten anh = %s + so thu tu %d chu so" % (pre, pb.name_width(ini, pre)),
            "list": [{"index": i, "name": pb.pic_name(ini, i, pre), "w": w, "h": h,
                      "bytes": len(r)} for i, w, h, r in pics[:int(limit)]]}


@tool("dpa_pic_export", "XUAT anh trong bank ra file PNG (xem icon dang co, hoac lay "
      "lai anh goc de sua). indices de trong = xuat het.",
      {"out_dir": S, "indices": {"type": "array", "items": I}},
      ["path", "out_dir"], readonly=False,
      example=dict(EX, out_dir="{TMP}/anh", indices=[1, 2]))
def pic_export(path, out_dir, indices=None):
    head, ini = ini_of(path)
    pics = pb.read(ini)
    pick = [int(i) for i in indices] if indices else [i for i, _, _, _ in pics]
    done, miss = [], []
    for i in pick:
        rec = next((r for n, _, _, r in pics if n == i), None)
        if rec is None:
            miss.append(i)
            continue
        done.append(pb.to_png(rec, os.path.join(out_dir, "%s.png" % pb.pic_name(ini, i))))
    return {"exported": len(done), "dir": out_dir, "files": done[:40],
            "not_in_bank": miss}


# ------------------------------------------------------------------ ghi bank
@optool("dpa_pic_add", "THEM anh vao bank cua project (PNG/JPG/BMP, hoac SVG thi tu ve "
        "ra PNG). Man hinh Delta KHONG tron alpha: PNG trong suot phai cho "
        "'background' la mau cho no se nam, khong thi vien anh se den. Tra ve so thu "
        "tu + ten de dua vao dpa_el_set_picture.",
        {"files": {"type": "array", "items": S}, "background": S, "size": I,
         "color": S},
        ["files"], example=dict(EX, files=[os.path.join(ICON_DIR, "house.svg")],
                                size=48, background="#1E2430", out="{TMP}/picadd.dpa"))
def op_pic_add(ini, files, background=None, size=48, color="#FFFFFF"):
    import tempfile
    tmp = tempfile.mkdtemp(prefix="dpa_pic_")
    pics = pb.read(ini)
    recs = [r for _, _, _, r in pics]
    added = []
    for f in _raster(files, size, color, tmp):
        rec = pb.encode(f, _bg(background))
        recs.append(rec)
        _, w, h = struct.unpack_from("<Iii", rec, 4)
        added.append({"index": len(recs), "w": w, "h": abs(h), "file": f})
    ini2 = pb.replace(ini, pb.build(recs))
    for a in added:
        a["name"] = pb.pic_name(ini2, a["index"])
    return ini2, {"added": len(added), "images_now": len(recs), "pictures": added,
                  "bank": "PicBank01",
                  "next": "Gan len doi tuong bang dpa_el_set_picture(picture=<index>)"}


@optool("dpa_pic_icons", "THEM icon Lucide (bo 42 icon kem theo trong assets/lucide) "
        "vao bank: ghi ten khong duoi, vd ['house','cog','fan']. Tu ve SVG ra PNG vuong "
        "'size' px mau 'color', be len 'background'.",
        {"icons": {"type": "array", "items": S}, "size": I, "color": S,
         "background": S, "folder": S}, ["icons"],
        example=dict(EX, icons=["house", "cog"], size=48, color="#FFFFFF",
                     background="#1E2430", out="{TMP}/picicon.dpa"))
def op_pic_icons(ini, icons, size=48, color="#FFFFFF", background=None, folder=None):
    d = folder or ICON_DIR
    files, miss = [], []
    for n in icons:
        f = os.path.join(d, n if str(n).lower().endswith(".svg") else "%s.svg" % n)
        if os.path.isfile(f):
            files.append(f)
        else:
            miss.append(n)
    if not files:
        have = sorted(x[:-4] for x in os.listdir(d) if x.endswith(".svg"))
        raise dpw.DpaWriteError("Khong co icon %s trong %s. Co: %s" % (miss, d, have))
    ini2, res = op_pic_add(ini, files, background, size, color)
    res["not_found"] = miss
    return ini2, res


@optool("dpa_el_set_picture", "GAN anh trong bank cho 1 doi tuong (dat 'Picture Name' + "
        "'PIB Name' + kich thuoc anh tren moi State). 'picture' la so thu tu tu "
        "dpa_pic_list. Doi tuong chua co o anh thi phai dat force=true.",
        dict(SCR, **IDX, picture=I, bank=S, stretch=B, force=B,
             states={"type": "array", "items": I}),
        ["screen_id", "index", "picture"],
        example=dict(EX, screen_id="2", index=1, picture=2, stretch=True,
                     out="{TMP}/elpic.dpa"))
def op_el_set_picture(ini, sid, index, picture, bank="PicBank01", stretch=True,
                      force=False, states=None):
    pics = pb.read(ini)
    hit = next((p for p in pics if p[0] == int(picture)), None)
    if hit is None:
        raise dpw.DpaWriteError("Bank chi co %d anh, khong co so %s. Them anh bang "
                                "dpa_pic_add." % (len(pics), picture))
    _, w, h, _ = hit
    name = pb.pic_name(ini, int(picture))
    items = dpw.elements_of(ini, sid)
    if not 0 <= int(index) < len(items):
        raise dpw.DpaWriteError("Man %s co %d doi tuong (index 0..%d)"
                                % (sid, len(items), len(items) - 1))
    el, sts = items[int(index)]
    el, sts = bytes(el), [bytes(s) for s in sts]
    pick = [int(i) for i in states] if states else list(range(len(sts)))
    touched = []
    for i in pick:
        if i >= len(sts):
            raise dpw.DpaWriteError("Doi tuong co %d State, khong co State %d"
                                    % (len(sts), i))
        if "Picture Name" not in dpw.block_kv(sts[i]) and not force:
            raise dpw.DpaWriteError("State %d cua doi tuong nay khong co o anh "
                                    "('Picture Name') - loai nay co the khong hien "
                                    "anh. Chac chan thi dat force=true." % i)
        s = dpw.ensure_pic_keys(sts[i], el)
        for k, v in (("PIB Name", bank), ("Picture Name", name),
                     ("PictureWidth", w), ("PictureHeight", h),
                     ("PictureStretch", 1 if stretch else 0)):
            s = dpw.setk(s, k, v)
        sts[i] = s
        touched.append(i)
    items[int(index)] = (el, sts)
    return dpw._rebuild_screen(ini, sid, items), {
        "screen": str(sid), "index": int(index), "picture": int(picture),
        "name": name, "bank": bank, "size": [w, h], "states": touched}


# ------------------------------------------------- nhap doi tuong tu file khac
@optool("dpa_el_import", "NHAP 1 doi tuong tu file .dpa KHAC vao man nay (dung file mau "
        "lam thu vien: nut, do thi, bang da chuan roi thi khong ve lai). Cap nPartsID "
        "moi, bo GroupID cu; canh bao neu doi tuong tro vao bank anh cua file nguon.",
        dict(SCR, src=S, src_screen=S, src_index=I, x=I, y=I, w=I, h=I, clear_vars=B),
        ["screen_id", "src", "src_screen", "src_index"],
        example=dict(EX, screen_id="3", src="{SRC_A}", src_screen="3", src_index=0,
                     x=40, y=40, out="{TMP}/elimport.dpa"))
def op_el_import(ini, sid, src, src_screen, src_index, x=None, y=None, w=None, h=None,
                 clear_vars=False):
    h2, other = dpw.decode(src)
    items_src = dpw.elements_of(other, src_screen)
    if not 0 <= int(src_index) < len(items_src):
        raise dpw.DpaWriteError("Man %s cua file nguon co %d doi tuong (index 0..%d)"
                                % (src_screen, len(items_src), len(items_src) - 1))
    el, sts = items_src[int(src_index)]
    el, sts = bytes(el), [bytes(s) for s in sts]

    dst = dpw.elements_of(ini, sid)
    el = dpw.setk(el, "nPartsID", dpw.new_part_id(dpw.used_part_ids(dst)))
    if dpw.getk(el, "GroupID", "0") not in ("", "0"):
        el = dpw.setk(el, "GroupID", 0)
    for key, v in (("X", x), ("Y", y), ("Width", w), ("Height", h)):
        if v is not None:
            el = dpw.setk(el, key, int(v))
    if clear_vars:
        for key in ("ReadVar", "WriteVar", "InterLockVar", "VisibleVar"):
            if dpw.getk(el, key, "None") not in ("", "None"):
                el = dpw.setk(el, key, "None")

    pics = sorted({m.group(1).decode("latin1") for s in sts
                   for m in re.finditer(rb"\r\nPicture Name=([^\r\n]+)\r\n", s)})
    own = [p for p in pics if p.startswith(pb.app_name(other))]
    dst.append((el, sts))
    return dpw._rebuild_screen(ini, sid, dst), {
        "screen": str(sid), "new_index": len(dst) - 1, "type": dpw.getk(el, "Type"),
        "sub": dpw.getk(el, "SubType"), "states": len(sts),
        "read": dpw.getk(el, "ReadVar"), "write": dpw.getk(el, "WriteVar"),
        "goto": dpw.getk(el, "GoToScreenID"), "pictures_referenced": pics,
        "warning": ("Doi tuong tro vao bank anh cua file nguon (%s) - bank ben nay "
                    "khong co anh do, phai dpa_pic_add roi dpa_el_set_picture lai."
                    % ", ".join(own)) if own else ""}


# ---------------------------------------------------------- cua so DIAScreen
group("editor")


@tool("dpa_editor_windows", "Liet ke cua so DIAScreen dang mo (hwnd, pid, tieu de) va "
      "duong dan DIAScreen.exe tren may nay.", {}, [], example={})
def editor_windows():
    try:
        exe = ed.editor_path()
    except ed.EditorError as e:
        exe = "(%s)" % e
    return {"diascreen": exe, "windows": ed.windows_list()}


def _editor_tool(name, desc, fn, note):
    """Sinh 1 cong cu dieu khien cua so: chung dang tham so va loi dry_run."""
    @tool(name, desc, {"path": S, "dry_run": B}, ["path"], readonly=False,
          example={"path": "{SRC}", "dry_run": True})
    def run(path, dry_run=False, _fn=fn, _note=note):
        hit = [{"hwnd": a, "pid": b, "title": c} for a, b, c in ed.find_document(path)]
        if dry_run:
            return {"dry_run": True, "file": path, "windows_with_this_file": hit,
                    "would": _note}
        return dict(_fn(path), file=path, windows_before=hit)
    return run


_editor_tool("dpa_editor_open", "MO file .dpa trong DIAScreen (bo qua neu da mo). "
             "dry_run=true chi bao se lam gi.", ed.open_document,
             "mo DIAScreen tren file nay neu chua co cua so nao mo no")

_editor_tool("dpa_editor_close", "DONG cua so DIAScreen dang mo file nay, GIU lai viec "
             "nguoi dung dang go (hoi luu thi tra loi Co). Chay TRUOC khi ghi de file. "
             "dry_run=true chi bao se lam gi.", ed.close_document,
             "dong cua so dang mo file nay; hop thoai hoi luu thi tra loi Co")

_editor_tool("dpa_editor_reload", "NAP LAI file trong DIAScreen sau khi cong cu ghi de "
             "(dong cua so roi mo lai). KHONG tra loi hop thoai nao: co hop thoai thi tu "
             "choi de khong mat viec dang go. dry_run=true chi bao se lam gi.",
             ed.reload_document,
             "dong cua so dang mo file nay roi mo lai tren byte moi")
