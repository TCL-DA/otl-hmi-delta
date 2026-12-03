"""Nhom LUA + DU AN (cai dat chung, ngon ngu, anh thu nho, ban luu)."""
import base64
import os
import re
import shutil
import struct
import time

import dpa_parser as dpa
import dpa_writer as dpw
from dpa_core import (tool, optool, group, ini_of, sec_edit, set_many, model,
                      screens_of, _int, S, I, B, O)

group("lua")
EX = {"path": "{SRC}"}


def _lua_xml(ini):
    lx = re.search(rb"<EXTENT>LuaXmlFileLen=(\d+)\r\n", ini)
    if not lx:
        raise dpw.DpaWriteError("File khong co khoi Lua (chi dong DOP-100/DIAScreen)")
    return lx, lx.end(), lx.end() + int(lx.group(1))


def _put_xml(ini, lx, a, b, xml):
    return ini[:lx.start()] + b"<EXTENT>LuaXmlFileLen=%d\r\n" % len(xml) + xml + ini[b:]


FILE_RX = rb'<file name="%s"[^>]*>\s*<content>[^<]*</content>\s*</file>\r\n'


@tool("dpa_lua_get", "Ma nguon 1 file Lua (mac dinh Main).", {"name": S}, example=EX)
def lua_get(path, name="Main"):
    for f in dpa.lua(dpa.load(path)).get("files", []):
        if f["name"] == name:
            return f
    raise dpw.DpaWriteError("Khong co file Lua '%s'" % name)


@tool("dpa_lua_export", "Xuat moi file Lua ra thu muc (.lua) de sua bang VS Code.",
      {"out_dir": S}, ["path", "out_dir"],
      example={"path": "{SRC}", "out_dir": "{TMP}/lua"})
def lua_export(path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    made = []
    for f in dpa.lua(dpa.load(path)).get("files", []):
        p = os.path.join(out_dir, re.sub(r"[^\w.-]", "_", f["name"]) + ".lua")
        open(p, "w", encoding="utf-8", newline="\n").write(f["code"])
        made.append(p)
    return {"files": made}


def check_lua(code):
    """Soat cau truc Lua (khoi mo/dong) - HEURISTIC, khong thay trinh bien dich."""
    s = re.sub(r"--\[(=*)\[.*?\]\1\]", " ", code, flags=re.S)
    s = re.sub(r"--[^\n]*", " ", s)
    s = re.sub(r"\[(=*)\[.*?\]\1\]", '""', s, flags=re.S)
    s = re.sub(r'"(\\.|[^"\\\n])*"|\'(\\.|[^\'\\\n])*\'', '""', s)
    stack, problems = [], []
    for ln, line in enumerate(s.split("\n"), 1):
        for w in re.findall(r"\b(function|if|do|repeat|end|until)\b", line):
            if w in ("function", "if", "do", "repeat"):
                stack.append((w, ln))
            elif w == "end":
                if not stack or stack[-1][0] == "repeat":
                    problems.append("dong %d: 'end' thua" % ln)
                else:
                    stack.pop()
            elif w == "until":
                if not stack or stack[-1][0] != "repeat":
                    problems.append("dong %d: 'until' thua" % ln)
                else:
                    stack.pop()
    problems += ["'%s' o dong %d chua dong" % (w, ln) for w, ln in stack]
    for ln, line in enumerate(s.split("\n"), 1):
        if line.count("(") != line.count(")"):
            problems.append("dong %d: ngoac tron lech" % ln)
    bien_dich, canh_bao = _bien_dich_lua(code), _bay_lua(s)
    if bien_dich.startswith("LOI"):
        problems.insert(0, bien_dich)
    elif bien_dich == "dat":
        problems = []          # trinh dich that da qua: bo bao nham cua phep dem ngoac theo dong (cau lenh nhieu dong)
    return {"ok": not problems, "problems": problems[:30], "bien_dich": bien_dich, "canh_bao": canh_bao,
            "note": "bien_dich = trinh dich Lua that (lupa) neu may co cai; canh_bao = bay da do tren panel that "
                    "(skill dopsoft-dpa -> so-loi-tuan-0510-1210.md). Van phai Compile trong DIAScreen."}


def _bien_dich_lua(code):
    """12/10/2026: bien dich THAT bang lupa (pip install lupa) - chi load, khong chay. Bat loi cu phap trong mili giay,
    khoi cho ~7 phut dung + bien dich DIAScreen roi moi thay hop loi Lua tren HMI."""
    try:
        import lupa
    except ImportError:
        return "khong co lupa (pip install lupa) - chi soat cau truc"
    try:
        loi = lupa.LuaRuntime(unpack_returned_tuples=True).eval(
            'function(s) local f, e = load(s, "hmi") if f then return "" end return e end')(code)
    except Exception as exc:  # noqa: BLE001
        return "LOI trinh dich: %s" % exc
    return "dat" if loi == "" else "LOI cu phap: %s" % loi


def _bay_lua(s):
    """Bay Lua cua Delta DOP da do tren panel that / HMIApp (s = ma da bo chu thich)."""
    ra = []
    if re.search(r"\bos\.(date|time|clock)\b", s):
        ra.append("os.date / os.time: lam may Lua cua PANEL THAT sap (07/10/2026, pcall khong do duoc) - lay gio tu o $ do macro "
                  "dong ho chep (W40033..38)")
    if re.search(r"\bpcall\s*\(", s) and not re.search(r"pcall\s+or\b", s):
        ra.append("pcall goi thang: HMIApp KHONG co pcall (\"attempt to call a nil value\") - dung 'local thu = pcall or "
                  "function(f, ...) f(...) return true end'")
    if re.search(r"mem\.em\.Write", s) and not re.search(r"%\s*[A-Z_0-9]+\s*\+\s*1|SUC_CHUA|>=\s*\d{3,}", s):
        ra.append("ghi EM theo chi so tang dan ma khong thay chan / ghi vong: bang 1000 + b*32 da cham vung su kien EM 100000 sau "
                  "3 092 me (sua 12/10/2026 bang o (b-1) % 3092 + 1)")
    if len(re.findall(r"mem\.em\.Write|emW\(", s)) and re.search(r"for\s+\w+\s*=\s*1\s*,\s*(3\d|[4-9]\d|\d{3,})\s+do[^\n]*\n?[^\n]*emW", s):
        ra.append("vong lap ghi >= 30 o EM trong mot nhip: panel that tung CHAY LAI Lua giua me (07/10/2026) - chia nho theo nhip")
    return ra


@tool("dpa_lua_check", "Soat cau truc Lua (function/if/do/repeat vs end/until, "
      "ngoac) cua file Lua trong project hoac 'code' dua vao.",
      {"name": S, "code": S}, [], example={"path": "{SRC}"})
def lua_check(path=None, name="Main", code=None):
    if code is None:
        code = lua_get(path, name)["code"]
    return check_lua(code)


@tool("dpa_lua_diff", "So ma Lua 2 file theo dong (them/bot).",
      {"path_a": S, "path_b": S}, ["path_a", "path_b"],
      example={"path_a": "{SRC_A}", "path_b": "{SRC}"})
def lua_diff(path_a, path_b):
    import difflib
    fa = {f["name"]: f["code"] for f in dpa.lua(dpa.load(path_a)).get("files", [])}
    fb = {f["name"]: f["code"] for f in dpa.lua(dpa.load(path_b)).get("files", [])}
    out = {}
    for n in sorted(set(fa) | set(fb)):
        d = list(difflib.unified_diff(fa.get(n, "").splitlines(), fb.get(n, "").splitlines(),
                                      lineterm="", n=1))
        if d:
            out[n] = d[:200]
    return {"identical": not out, "diff": out}


@optool("dpa_lua_add_file", "Them 1 file Lua moi vao project (chep khung XML cua "
        "Main). CHUA mo DIAScreen xac nhan project nhieu file.",
        {"name": S, "code": S}, ["name", "code"],
        example={"path": "{SRC}", "name": "Helper", "code": "-- helper\n",
                 "out": "{TMP}/luaadd.dpa"})
def op_lua_add_file(ini, name, code):
    lx, a, b = _lua_xml(ini)
    xml = ini[a:b]
    if re.search(FILE_RX % re.escape(name.encode()), xml):
        raise dpw.DpaWriteError("Da co file Lua '%s'" % name)
    m = re.search(FILE_RX % rb"[^\"]*", xml)
    if not m:
        raise dpw.DpaWriteError("Khong thay khung <file> de chep")
    tpl = m.group(0)
    new = re.sub(rb'name="[^"]*"', b'name="' + name.encode() + b'"', tpl, count=1)
    new = re.sub(rb"<content>[^<]*</content>",
                 b"<content>" + base64.b64encode(code.replace("\r\n", "\n").encode()) + b"</content>",
                 new)
    xml = xml[:m.end()] + new + xml[m.end():]
    return _put_xml(ini, lx, a, b, xml), {"added": name}


@optool("dpa_lua_delete_file", "Xoa 1 file Lua (khong cho xoa Main).", {"name": S},
        ["name"], example={"path": "{TMP}/luaadd.dpa", "name": "Helper",
                           "out": "{TMP}/luadel.dpa"})
def op_lua_delete_file(ini, name):
    if name == "Main":
        raise dpw.DpaWriteError("Khong xoa file Main")
    lx, a, b = _lua_xml(ini)
    xml, n = re.subn(FILE_RX % re.escape(name.encode()), b"", ini[a:b])
    if not n:
        raise dpw.DpaWriteError("Khong co file Lua '%s'" % name)
    return _put_xml(ini, lx, a, b, xml), {"deleted": name}


@optool("dpa_lua_import", "Nap file .lua tren dia vao 1 file Lua cua project.",
        {"lua_path": S, "name": S}, ["lua_path"],
        example={"path": "{SRC}", "lua_path": "{TMP}/lua/Main.lua",
                 "out": "{TMP}/luaimp.dpa"})
def op_lua_import(ini, lua_path, name="Main"):
    code = open(lua_path, encoding="utf-8").read()
    chk = check_lua(code)
    ini, res = dpw._op_set_lua(ini, code, name)
    res["check"] = chk
    return ini, res


@optool("dpa_lua_set_settings", "Cai dat Lua: do uu tien, dia chi $ trang thai/file/"
        "thong bao, cong debug.",
        {"priority": I, "state_addr": S, "file_addr": S, "msg_addr": S, "debug_port": I},
        [], example={"path": "{SRC}", "priority": 1, "out": "{TMP}/luaset.dpa"})
def op_lua_set_settings(ini, priority=None, state_addr=None, file_addr=None,
                        msg_addr=None, debug_port=None):
    v = {"LuaPriority": priority, "LuaStateAddr": state_addr, "LuaFileAddr": file_addr,
         "LuaMsgAddr": msg_addr, "DebugHMIPort": debug_port}
    return sec_edit(ini, "LuaData", lambda blk: (set_many(blk, v), {
        k: x for k, x in v.items() if x is not None}))


# ================================================================ DU AN
group("du-an")


def _app(ini):
    return ini[slice(*dpw._sec(ini, "Application"))]


def languages_of(ini):
    app = _app(ini)
    out = []
    for i in range(0, 16):
        n = dpw.getstr(app, "wLanguageNameLen%d" % i)
        if not n and not dpw.getk(app, "LanguageEnable%d" % i):
            break
        out.append({"index": i, "name": n,
                    "enabled": dpw.getk(app, "LanguageEnable%d" % i) == "1",
                    "font": dpw.getk(app, "LanguageFontName%d" % i),
                    "font_size": dpw.getk(app, "LanguageFontSize%d" % i)})
    return out, dpw.getk(app, "DefaultLanguage")


@tool("dpa_languages", "Ngon ngu cua project: ten, bat/tat, phong, co chu, ngon ngu "
      "mac dinh. Khe 0 = Anh, 1 = Viet o file OTL.", example=EX)
def languages(path):
    head, ini = ini_of(path)
    l, d = languages_of(ini)
    return {"languages": l, "default": d}


@tool("dpa_project_settings", "Cai dat chung: ten, model, man khoi dong, bao ve man "
      "hinh, tre khoi dong, phong mac dinh, cap bao mat.", example=EX)
def project_settings(path):
    head, ini = ini_of(path)
    app = _app(ini)
    keys = ("Name", "PanelName", "PanelSeries", "Version", "DefaultScreen", "SaveScr",
            "SaveScrDelayTime", "BacklightSaving", "BootDelayEnable", "StartupDelayTime",
            "ElementFontName", "MultiLangFontName", "SysFontName", "StartLevel",
            "UserRestriction", "PasswordPolicy", "ClockMacroDelayTime", "LuaDelayTime")
    return {k: dpw.getk(app, k) for k in keys}


@tool("dpa_thumbnail", "Xuat ANH THU NHO nhung o dau file .dpa ra PNG (164x96).",
      {"out_png": S, "scale": I}, ["path", "out_png"],
      example={"path": "{SRC}", "out_png": "{TMP}/thumb.png", "scale": 3})
def thumbnail(path, out_png, scale=1):
    from PIL import Image
    raw = open(path, "rb").read(200000)
    if raw[:2] != b"BM":
        raise dpw.DpaWriteError("Dau file khong co anh BMP")
    off = struct.unpack("<I", raw[10:14])[0]
    w, h, _, bpp = struct.unpack("<iiHH", raw[18:30])
    if bpp != 24:
        raise dpw.DpaWriteError("Anh %d bit - chua ho tro" % bpp)
    stride = (w * 3 + 3) & ~3
    img = Image.frombytes("RGB", (w, abs(h)), raw[off:off + stride * abs(h)], "raw",
                          "BGR", stride, -1 if h > 0 else 1)
    if int(scale) > 1:
        img = img.resize((w * int(scale), abs(h) * int(scale)), Image.NEAREST)
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    img.save(out_png)
    return {"png": out_png, "size": [w, abs(h)]}


@tool("dpa_project_report", "Bao cao Markdown 1 trang ve project: thong tin, man "
      "hinh, so doi tuong, canh bao, macro, mang, diem suc khoe - dan vao ho so may.",
      example=EX)
def project_report(path):
    import dpa_core
    d = dpa.load(path)
    info = dpa.app_info(d)
    m = model(path)
    by = {}
    for r in m["elements"]:
        by[r["screen"]] = by.get(r["screen"], 0) + 1
    score = dpa_core.REG["dpa_lint_score"]["fn"](path=path)["score"]
    net = dpa.network(d)
    md = ["# %s" % info.get("Name", os.path.basename(path)), "",
          "- File: `%s`" % path, "- HMI: %s" % info.get("PanelName", "?"),
          "- Man khoi dong: %s" % info.get("DefaultScreen", "?"),
          "- Diem suc khoe: **%s/100**" % score, "",
          "| Man | Ten | Doi tuong |", "|---|---|---|"]
    for s in m["screens"]:
        md.append("| %s | %s | %d |" % (s["id"], s["name"], by.get(s["id"], 0)))
    md += ["", "- Canh bao: %d" % len(dpa.alarms(d)),
           "- Macro: %d" % len(dpa.macros(d)),
           "- Canh bao mang: %s" % ("; ".join(net["warnings"]) or "khong")]
    return {"markdown": "\n".join(md)}


SNAP_DIR = {"snap_dir": {"type": "string", "description": "Thu muc luu ban (mac "
                         "dinh <thu muc file>/_dpa_snapshots)"}}


def _snapdir(path, snap_dir):
    return snap_dir or os.path.join(os.path.dirname(os.path.abspath(path)), "_dpa_snapshots")


@tool("dpa_snapshot", "Chup 1 BAN LUU cua file .dpa (sao nguyen file, ten co gio) - "
      "truoc khi sua lon. Khong sua file goc.", SNAP_DIR, readonly=False,
      example={"path": "{SRC}", "snap_dir": "{TMP}/snaps"})
def snapshot(path, snap_dir=None):
    d = _snapdir(path, snap_dir)
    os.makedirs(d, exist_ok=True)
    base = os.path.splitext(os.path.basename(path))[0]
    dst = os.path.join(d, "%s__%s.dpa" % (base, time.strftime("%Y%m%d_%H%M%S")))
    shutil.copy2(path, dst)
    return {"snapshot": dst, "bytes": os.path.getsize(dst)}


@tool("dpa_snapshots_list", "Liet ke ban luu cua 1 file (moi nhat truoc).", SNAP_DIR,
      example={"path": "{SRC}", "snap_dir": "{TMP}/snaps"})
def snapshots_list(path, snap_dir=None):
    d = _snapdir(path, snap_dir)
    base = os.path.splitext(os.path.basename(path))[0]
    if not os.path.isdir(d):
        return {"snapshots": []}
    fs = sorted((f for f in os.listdir(d) if f.startswith(base + "__")), reverse=True)
    return {"dir": d, "snapshots": fs}


@tool("dpa_restore_snapshot", "Lay 1 ban luu ra file 'out' (KHONG de len file dang "
      "dung, tru khi anh tu chon out la file do).", {"snapshot": S, "out": S},
      ["snapshot", "out"], readonly=False,
      example={"snapshot": "{SNAPSHOT}", "out": "{TMP}/restored.dpa"})
def restore_snapshot(snapshot, out):
    dpw.decode(snapshot)                      # dam bao la file .dpa doc duoc
    if os.path.exists(out):
        shutil.copy2(out, "%s.%s.bak" % (out, time.strftime("%Y%m%d_%H%M%S")))
    shutil.copy2(snapshot, out)
    return {"restored": out}


def _app_op(ini, vals, res=None):
    a, b = dpw._sec(ini, "Application")
    app = set_many(ini[a:b], vals)
    return ini[:a] + app + ini[b:], res or {k: v for k, v in vals.items() if v is not None}


@optool("dpa_language_enable", "Bat/tat 1 ngon ngu (vd bat tieng Viet khe 1).",
        {"index": I, "enabled": B}, ["index", "enabled"],
        example={"path": "{SRC}", "index": 1, "enabled": True, "out": "{TMP}/lang.dpa"})
def op_language_enable(ini, index, enabled):
    if not dpw.getk(_app(ini), "LanguageEnable%d" % int(index)):
        raise dpw.DpaWriteError("Khong co khe ngon ngu %s" % index)
    return _app_op(ini, {"LanguageEnable%d" % int(index): int(bool(enabled))})


@optool("dpa_language_default", "Ngon ngu hien khi bat HMI.", {"index": I}, ["index"],
        example={"path": "{SRC}", "index": 1, "out": "{TMP}/langdef.dpa"})
def op_language_default(ini, index):
    return _app_op(ini, {"DefaultLanguage": int(index)})


@optool("dpa_set_project_name", "Doi ten project (hien trong DIAScreen/HMI).",
        {"name": S}, ["name"],
        example={"path": "{SRC}", "name": "HMI-OTL-30KG", "out": "{TMP}/pname.dpa"})
def op_set_project_name(ini, name):
    if not re.fullmatch(r"[\w .-]{1,40}", name):
        raise dpw.DpaWriteError("Ten 1-40 ky tu chu/so/_ .-")
    return _app_op(ini, {"Name": name})


@optool("dpa_set_screensaver", "Bao ve man hinh: bat/tat, sau bao nhieu phut, tat "
        "den nen.", {"enabled": B, "delay_min": I, "backlight_off": B}, [],
        example={"path": "{SRC}", "enabled": True, "delay_min": 10,
                 "out": "{TMP}/saver.dpa"})
def op_set_screensaver(ini, enabled=None, delay_min=None, backlight_off=None):
    return _app_op(ini, {"SaveScr": enabled, "SaveScrDelayTime": delay_min,
                         "BacklightSaving": backlight_off})


@optool("dpa_set_startup_delay", "Tre khi khoi dong HMI (cho PLC/STM32 len truoc).",
        {"enabled": B, "seconds": I}, [],
        example={"path": "{SRC}", "enabled": True, "seconds": 3,
                 "out": "{TMP}/boot.dpa"})
def op_set_startup_delay(ini, enabled=None, seconds=None):
    return _app_op(ini, {"BootDelayEnable": enabled, "StartupDelayTime": seconds})


@optool("dpa_set_plc_password", "Doi mat khau PLC cua lien ket (mac dinh Delta "
        "12345678). 4-8 chu/so.", {"password": S, "link": I}, ["password"],
        example={"path": "{SRC}", "password": "Otl12345", "out": "{TMP}/plcpwd.dpa"})
def op_set_plc_password(ini, password, link=0):
    if not re.fullmatch(r"[0-9A-Za-z]{4,8}", str(password)):
        raise dpw.DpaWriteError("Mat khau 4-8 chu/so")
    return _app_op(ini, {"CommPLCPassword%d" % int(link): password},
                   {"link": int(link), "password_changed": True})



@optool("dpa_set_section_key", "Dat 1 khoa CO SAN trong 1 section cai dat bat ky "
        "(RTC, LOG, SIP, FTPFile, DataExchange...). Khong cho sua khoa do dai/chuoi/"
        "macro. Xem ten khoa bang dpa_find_key.",
        {"section": S, "key": S, "value": S}, ["section", "key", "value"],
        example={"path": "{SRC}", "section": "RTC", "key": "PollingTime", "value": "2",
                 "out": "{TMP}/seckey.dpa"})
def op_set_section_key(ini, section, key, value):
    if section in ("Screen", "Element", "State"):
        raise dpw.DpaWriteError("Doi tuong/man hinh: dung dpa_set_prop / dpa_set_state")
    if re.search(r"Len", key) or dpw.MACRO_NAME.fullmatch(key.encode()):
        raise dpw.DpaWriteError("Khoa do dai/macro - khong sua tho duoc")
    if re.search(r"[\r\n]", str(value)):
        raise dpw.DpaWriteError("Gia tri khong duoc xuong dong")
    a, b = dpw._sec(ini, section)
    blk = ini[a:b]
    hits = re.findall((r"\r\n%s=" % re.escape(key)).encode(), blk)
    if len(hits) != 1:
        raise dpw.DpaWriteError("Khoa '%s' xuat hien %d lan trong [%s] (can dung 1)"
                                % (key, len(hits), section))
    old = dpw.getk(blk, key)
    return ini[:a] + dpw.setk(blk, key, value) + ini[b:], {
        "section": section, "key": key, "before": old, "after": str(value)}
