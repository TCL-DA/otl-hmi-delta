"""Doc file project Delta DOPSoft (.dpa) - CHI DOC, khong bao gio ghi.

Cau truc file:
  [0 : ~47286]     thumbnail BMP 164x96x24bpp
  [.. : +20]       header container ('ABPD' magic o offset 16)
  [.. : ]          gzip -> giai nen ra du lieu INI da XOR voi 0x64

Ma hoa chuoi ben trong - KHAC NHAU tuy cho:
  - nhan/tieu de/canh bao : UTF-16LE, do dai cho o dong 'w<Ten>Len...=<so byte>'
  - ma macro              : van ban 8-bit (latin1), KHONG phai UTF-16
Doc nham bang UTF-16 se ra chu Trung Quoc vo nghia.
"""

import gzip
import io
import os
import re
from collections import OrderedDict

XOR_KEY = 0x64
_XOR_TBL = bytes(i ^ XOR_KEY for i in range(256))  # translate() chay bang C, nhanh gap ~111 lan vong lap Python
GZIP_MAGIC = b"\x1f\x8b\x08"

MACRO_KINDS = [
    "InitialMacro", "BackgroundMacro", "ClockMacro",
    "OpenMacro", "CloseMacro", "CycleMacro",
    "BeforeExecMacro", "AfterExecMacro",
]


class DpaError(Exception):
    """Loi doc file .dpa - server bat va tra ve thong bao gon."""


# --------------------------------------------------------------------------
# Nap file
# --------------------------------------------------------------------------

def _payload(raw):
    off = raw.find(GZIP_MAGIC, 40000)
    if off < 0:
        off = raw.find(GZIP_MAGIC)
    if off < 0:
        raise DpaError("Khong tim thay vung gzip - co the khong phai file .dpa")
    try:
        data = gzip.GzipFile(fileobj=io.BytesIO(raw[off:])).read()
    except (OSError, EOFError) as e:
        raise DpaError("Giai nen gzip hong: %s" % e)
    return data.translate(_XOR_TBL)


_cache = OrderedDict()
_CACHE_LIMIT = 6


def load(path):
    """Nạp và giải mã; giữ tối đa sáu đường dẫn, kiểm thời gian đến nano giây."""
    if not os.path.isfile(path):
        raise DpaError("Khong thay file: %s" % path)
    st = os.stat(path)
    canonical = os.path.normcase(os.path.realpath(path))
    key = (canonical, st.st_mtime_ns, st.st_size)
    if key in _cache:
        _cache.move_to_end(key)
        return _cache[key]
    with open(path, "rb") as fh:
        data = _payload(fh.read())
    for old in list(_cache):
        if old[0] == canonical:
            del _cache[old]
    _cache[key] = data
    while len(_cache) > _CACHE_LIMIT:
        _cache.popitem(last=False)
    return data


# --------------------------------------------------------------------------
# Tien ich
# --------------------------------------------------------------------------

def _kv(block):
    out = {}
    for line in block.split(b"\r\n"):
        if b"=" in line:
            k, _, v = line.partition(b"=")
            k = k.strip().decode("latin1", "replace")
            if k.isascii() and k.replace("_", "").isalnum():
                out.setdefault(k, v.strip().decode("latin1", "replace"))
    return out


def _sections(data, name):
    """Cắt section thật, bỏ các dấu ngoặc nằm trong dữ liệu nhị phân."""
    return [data[a:b] for a, b, section in _section_index(data) if section == name]


def _section_index(data):
    """Dùng chung chỉ mục; nhập muộn để tránh vòng lặp khi nạp hai module."""
    from dpa_writer import sections
    return sections(data)


def _utf16_after(blk, key):
    """Doc chuoi UTF-16LE nam ngay sau dong '<key>=<so byte>'."""
    m = re.search(key + rb"=(\d+)\r\n", blk)
    if not m:
        return ""
    txt = blk[m.end():m.end() + int(m.group(1))]
    return txt.decode("utf-16le", "replace").strip("\x00 \t\r\n")


def _clean_macro(body):
    """Ma macro la van ban 8-bit lan byte dieu khien - loc lay phan doc duoc."""
    txt = body.decode("latin1", "replace")
    txt = re.sub(r"[^\x20-\x7e\r\n]", " ", txt)
    lines = []
    for ln in txt.replace("\r\n", "\n").split("\n"):
        ln = re.sub(r"\s+", " ", ln).strip()
        if len(ln) > 2:
            lines.append(ln)
    return lines


def sections_census(data):
    """Dem moi section co trong file - de biet con gi chua doc toi."""
    out = {}
    for _, _, n in _section_index(data):
        out[n] = out.get(n, 0) + 1
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


# --------------------------------------------------------------------------
# Thong tin chung
# --------------------------------------------------------------------------

def app_info(data):
    blocks = _sections(data, "Application")
    info = _kv(blocks[0]) if blocks else {}
    keep = (
        "Name", "PanelName", "PanelSeries", "Version", "DefaultScreen",
        "ControllerName0", "ControllerSection0", "baud0", "databits0",
        "stopbits0", "parity0", "CommTimeout0", "HMIStationNr0",
    )
    return {k: info[k] for k in keep if k in info}


def comm_info(data):
    """Cau hinh truyen thong: COM, Ethernet, Modbus TCP server."""
    out = {}
    for sec in ("Application", "Ethernet", "Modbus_TCP_Server"):
        b = _sections(data, sec)
        if not b:
            continue
        kv = _kv(b[0])
        if sec == "Application":
            out["serial"] = {k: v for k, v in kv.items()
                             if re.match(r"(baud|databits|stopbits|parity|"
                                         r"CommTimeout|ControllerName|"
                                         r"ControllerSection|HMIStationNr)", k)}
        else:
            out[sec] = {k: v for k, v in kv.items() if len(v) < 60}
    return out


# --------------------------------------------------------------------------
# Man hinh & doi tuong
# --------------------------------------------------------------------------

def screens(data):
    out = []
    for blk in _sections(data, "Screen"):
        kv = _kv(blk)
        out.append({
            "id": kv.get("ID", "?"),
            "name": _utf16_after(blk, rb"wTextLen") or "(khong ten)",
            "desc": _utf16_after(blk, rb"wScreenDESCTextLen000"),
            "size": "%sx%s" % (kv.get("DocSizeX", "?"), kv.get("DocSizeY", "?")),
            "is_sub": kv.get("IsSubScreen") == "1",
            "is_keypad": kv.get("IsKeypadScreen") == "1",
            "is_template": kv.get("IsTemplateScreen") == "1",
            "base_screen_id": kv.get("BaseScreenID"),
        })
    return out


def _screen_ranges(data):
    """Vị trí section màn hình thật để gán đúng chủ sở hữu."""
    starts = []
    for a, b, name in _section_index(data):
        if name == "Screen":
            blk = data[a:b]
            starts.append((a, _kv(blk).get("ID", "?"),
                           _utf16_after(blk, rb"wTextLen")))
    return starts


def elements(data, screen_id=None):
    """Doi tuong, CO gan man hinh chua no."""
    ranges = _screen_ranges(data)

    def owner(pos):
        cur = ("?", "")
        for start, sid, sname in ranges:
            if start <= pos:
                cur = (sid, sname)
            else:
                break
        return cur

    out = []
    for i, end, name in _section_index(data):
        if name != "Element":
            continue
        blk = data[i:end]
        kv = _kv(blk)
        sid, sname = owner(i)
        if screen_id is None or str(sid) == str(screen_id):
            out.append({
                "screen_id": sid,
                "screen_name": sname,
                "type": kv.get("Type", ""),
                "subtype": kv.get("SubType", ""),
                "x": kv.get("X", ""), "y": kv.get("Y", ""),
                "w": kv.get("Width", ""), "h": kv.get("Height", ""),
                "read": kv.get("ReadVar", "None"),
                "write": kv.get("WriteVar", "None"),
                "label": _utf16_after(blk, rb"wDescTextLen0"),
            })
    return out


# --------------------------------------------------------------------------
# Dia chi PLC
# --------------------------------------------------------------------------

def addresses(data, prefix=None):
    seen = {}
    for el in elements(data):
        for kind in ("read", "write"):
            addr = el[kind]
            if not addr or addr == "None":
                continue
            if prefix and not addr.startswith(prefix):
                continue
            r = seen.setdefault(addr, {"addr": addr, "read_by": [],
                                       "write_by": [], "screens": set()})
            who = el["label"] or ("type" + str(el["type"]))
            (r["read_by"] if kind == "read" else r["write_by"]).append(who)
            r["screens"].add(str(el["screen_id"]))
    out = []
    for r in sorted(seen.values(), key=lambda x: x["addr"]):
        out.append({
            "addr": r["addr"],
            "read_by": sorted(set(r["read_by"]))[:8],
            "write_by": sorted(set(r["write_by"]))[:8],
            "screens": sorted(r["screens"]),
        })
    return out


# --------------------------------------------------------------------------
# Canh bao (Alarm) - song ngu, kem dia chi PLC
# --------------------------------------------------------------------------

def alarms(data):
    blocks = _sections(data, "Alarm")
    if not blocks:
        return []
    blk = blocks[0]
    out = []
    for m in re.finditer(rb"AlarmVar(\d{3})=(\S+)", blk):
        idx = m.group(1)
        msgs = []
        for lang in (b"000", b"001", b"002"):
            mm = re.search(rb"wMessageLen" + idx + rb"-" + lang + rb"=(\d+)\r\n", blk)
            if mm:
                n = int(mm.group(1))
                s = blk[mm.end():mm.end() + n].decode("utf-16le", "replace")
                s = s.strip("\x00 \t\r\n")
                if s:
                    msgs.append(s)
        en = re.search(rb"AlarmEnable" + idx + rb"=(\d+)", blk)
        out.append({
            "no": int(idx),
            "addr": m.group(2).decode("latin1", "replace"),
            "enabled": (en.group(1) == b"1") if en else None,
            "messages": msgs,
        })
    return out


# --------------------------------------------------------------------------
# Macro - ma lenh dieu khien HMI
# --------------------------------------------------------------------------

MACRO_HDR = b"\x02REV"


def macro_parse(body):
    """Macro DA BIEN DICH -> [(ma_lenh 4 byte, [5 chuoi] | None, co 12 byte | None)].

    Sau header '\\x02REV', moi dong la:
      - 4 byte ma lenh + CRLF                      (dong trong), hoac
      - 4 byte ma lenh + 5 chuoi (uint32 LE do dai dung truoc: cau lenh goc,
        roi 4 toan hang) + 12 byte co + CRLF.
    Do tren 10 file that: 557/557 macro, 19253 dong, doc het khong du byte.
    """
    import struct
    if not body.startswith(MACRO_HDR):
        raise DpaError("Macro khong co header REV")
    i, n, lines = 4, len(body), []
    while i < n:
        code = body[i:i + 4]
        i += 4
        if body[i:i + 2] == b"\r\n":
            lines.append((code, None, None))
            i += 2
            continue
        strs = []
        for _ in range(5):
            if i + 4 > n:
                raise DpaError("Macro cut ngang o dong %d" % len(lines))
            ln = struct.unpack("<I", body[i:i + 4])[0]
            i += 4
            if ln > n - i:
                raise DpaError("Macro sai do dai o dong %d" % len(lines))
            strs.append(body[i:i + ln])
            i += ln
        flags = body[i:i + 12]
        i += 12
        if body[i:i + 2] != b"\r\n":
            raise DpaError("Macro sai cau truc o dong %d" % len(lines))
        i += 2
        lines.append((code, strs, flags))
    return lines


def _macro_source(body):
    """Cau lenh goc tung dong - sach, khong rac byte."""
    try:
        return [s[0].decode("latin1").strip() or "(trong)"
                for _, s, _ in macro_parse(body) if s is not None]
    except DpaError:
        return _clean_macro(body)


def macros(data, min_lines=1, limit=400):
    """Boc moi macro co noi dung, kem man hinh chua no."""
    out = []
    ranges = _screen_ranges(data)
    # SubMacroNNN = macro con (goi bang CALL) - de sot la thieu ca chuong trinh con
    pat = re.compile(rb"(" + b"|".join(k.encode() for k in MACRO_KINDS)
                     + rb"|SubMacro\d+)Len=(\d+)\r\n")
    for m in pat.finditer(data):
        ln = int(m.group(2))
        if ln < 8:
            continue
        lines = _macro_source(data[m.end():m.end() + ln])
        if len(lines) < min_lines:
            continue
        sid = None
        for start, s, _ in ranges:
            if start <= m.start():
                sid = s
        out.append({
            "kind": m.group(1).decode(),
            "screen_id": sid,
            "offset": m.start(),
            "bytes": ln,
            "lines": lines[:60],
        })
        if len(out) >= limit:
            break
    return out


def macro_calls(data):
    """Thong ke lenh macro duoc dung (IF, BMOV, OPENSCREEN, phep gan =...)."""
    stat = {}
    for mc in macros(data):
        for ln in mc["lines"]:
            m = re.match(r"\s*([A-Z][A-Z0-9_]*)\b", ln)
            cmd = m.group(1) if m else ("(gan =)" if "=" in ln else "(khac)")
            stat[cmd] = stat.get(cmd, 0) + 1
    return dict(sorted(stat.items(), key=lambda kv: -kv[1]))


def recipe_data(data):
    """Bang cong thuc [Recipe]: RcpGroup nhom x RcpLen word (uint16 LE).

    Thu tu nhom-truoc (nhom g, word w o vi tri g*RcpLen+w) - file OTL chi co
    RcpLen=1 nen chua kiem duoc thu tu khi RcpLen>1.
    """
    import struct
    b = _sections(data, "Recipe")
    if not b:
        return {"present": False}
    kv = _kv(b[0])
    m = re.search(rb"RcpLen=(\d+)\r\nRcpGroup=(\d+)\r\n", b[0])
    if not m:
        return {"present": True, "enabled": kv.get("EnableRcp") == "1",
                "groups": [], "note": "khong thay khoi du lieu"}
    L, G = int(m.group(1)), int(m.group(2))
    raw = b[0][m.end():m.end() + L * G * 2]
    words = list(struct.unpack("<%dH" % (L * G), raw)) if len(raw) == L * G * 2 else []
    return {"present": True, "enabled": kv.get("EnableRcp") == "1",
            "read_var": kv.get("ReadRcpVar"), "words_per_group": L, "groups_count": G,
            "groups": [words[g * L:(g + 1) * L] for g in range(G)] if words else []}


# --------------------------------------------------------------------------
# Cong thuc (Recipe) & ngan hang chu (TextBank)
# --------------------------------------------------------------------------

def recipes(data):
    out = {}
    for sec in ("Recipe", "Recipe32", "EnhanceRcp"):
        b = _sections(data, sec)
        if not b:
            continue
        kv = _kv(b[0])
        out[sec] = {k: v for k, v in kv.items() if len(v) < 60}
    return out


# --------------------------------------------------------------------------
# Lua (DOP-100/DIAScreen) - ma nam trong XML, noi dung ma hoa base64
# --------------------------------------------------------------------------

def _lua_xml(data):
    """(khoi LuaData, xml). O 'LuaXmlFileLen' = so byte XML ngay sau dong do."""
    b = _sections(data, "LuaData")
    if not b:
        return None, b""
    m = re.search(rb"<EXTENT>LuaXmlFileLen=(\d+)\r\n", b[0])
    if not m:
        return b[0], b""
    return b[0], b[0][m.end():m.end() + int(m.group(1))]


def lua(data):
    """Chuong trinh Lua + dia chi dieu khien. Mat khau debug KHONG tra ra."""
    import base64
    blk, xml = _lua_xml(data)
    if blk is None:
        return {"present": False}
    kv = _kv(blk)
    files = []
    for m in re.finditer(rb'<file name="([^"]*)"[^>]*path="([^"]*)"[^>]*>\s*'
                         rb"<content>([^<]*)</content>", xml):
        try:
            code = base64.b64decode(m.group(3)).decode("utf-8", "replace")
        except ValueError:
            code = "(base64 hong)"
        files.append({"name": m.group(1).decode("utf-8", "replace"),
                      "path": m.group(2).decode("utf-8", "replace"),
                      "lines": code.count("\n") + 1, "code": code})
    default = all("Add loop code here" in f["code"] and f["lines"] < 20
                  for f in files)
    return {
        "present": True,
        "is_default_template": default,
        "state_addr": kv.get("LuaStateAddr"), "file_addr": kv.get("LuaFileAddr"),
        "msg_addr": kv.get("LuaMsgAddr"), "priority": kv.get("LuaPriority"),
        "debug_port": kv.get("DebugHMIPort"),
        "debug_password_is_default": kv.get("DebugHMIPassword") == "12345678",
        "files": files,
    }


# --------------------------------------------------------------------------
# Dich vu mang cua HMI khi chay: FTP / VNC / Web Monitor / Remote / Modbus TCP
# --------------------------------------------------------------------------

DEFAULT_PWD = "12345678"


def network(data):
    """Cong nao HMI mo ra ngoai + canh bao mat khau mac dinh. KHONG tra mat khau."""
    def kv(sec):
        b = _sections(data, sec)
        return _kv(b[0]) if b else {}

    eth, ftp, vnc = kv("Ethernet"), kv("FTP"), kv("VNCCtrl")
    web, rem, luad = kv("WEB_OUTPUT"), kv("RemoteCtrl"), kv("LuaData")
    mtcp = kv("Modbus_TCP_Server")
    maps = []
    for i in range(1, 100):
        k = "%03d" % i
        if "DataMode" + k not in mtcp:
            break
        if mtcp["DataMode" + k] != "255":
            maps.append({"modbus_start": mtcp.get("StartAddr" + k),
                         "length": mtcp.get("Length" + k),
                         "hmi_mem": mtcp.get("MemAddr" + k),
                         "mode": mtcp.get("DataMode" + k)})
    svc = {
        "modbus_tcp_server": {"port": eth.get("ModbusPort"), "map": maps},
        "ftp_server": {"enabled": ftp.get("ActiveFTPServer") == "1",
                       "port": ftp.get("FTPServerPort"),
                       "anonymous": ftp.get("FTPAnonymousOn") == "1"},
        "vnc_server": {"enabled": vnc.get("VNCEnable") == "1",
                       "port": vnc.get("VNCPort"), "web_port": vnc.get("VNCWebPort"),
                       "password_is_default": vnc.get("VNCPWD") == DEFAULT_PWD},
        "web_monitor": {"enabled": web.get("Enable") == "1",
                        "url": "http://<IP HMI>/RemoteMon/",
                        "refresh_s": web.get("RefreshTime"),
                        "password_is_default": web.get("Password") == DEFAULT_PWD},
        "remote_control": {"enabled": rem.get("RemoEnable") == "1",
                           "port": rem.get("RemoPort"),
                           "password_is_default": rem.get("RemoPWD") == DEFAULT_PWD},
        "lua_debug": {"port": luad.get("DebugHMIPort"),
                      "password_is_default":
                          luad.get("DebugHMIPassword") == DEFAULT_PWD},
        "diacloud": {"enabled": eth.get("EnableDIACloud") == "1"},
        "comm_eth_port": eth.get("CommEthPort"),
        "has_mqtt": bool(re.search(rb"\[MQTTFile\]\r\n(?!\[END\])[^\[]", data)),
    }
    warn = []
    for name in ("vnc_server", "web_monitor", "remote_control"):
        s = svc[name]
        if s["enabled"] and s.get("password_is_default"):
            warn.append("%s DANG BAT va dung mat khau mac dinh cua Delta - doi truoc khi noi mang" % name)
    if svc["ftp_server"]["enabled"] and svc["ftp_server"]["anonymous"]:
        warn.append("ftp_server DANG BAT va cho dang nhap an danh")
    return {"services": svc, "warnings": warn}


# --------------------------------------------------------------------------
# History - bo dem ghi du lieu theo chu ky
# --------------------------------------------------------------------------

def history(data):
    b = _sections(data, "History")
    if not b:
        return []
    blk = b[0]
    kv = _kv(blk)
    n = int(kv.get("HistoryCount", "0") or 0)
    # ColumnLenNN = so thu tu COT, khong phai so bo dem. Chi gan cot vao bo dem
    # khi project co dung 1 bo dem (chua co file mau nhieu bo dem de do).
    cols = []
    for m in re.finditer(rb"ColumnLen(\d+)=(\d+)\r\n", blk):
        s = blk[m.end():m.end() + int(m.group(2))].decode(
            "utf-16le", "replace").strip("\x00 ")
        if s:
            cols.append(s)
    out = []
    for i in range(1, n + 1):
        k = "%02d" % i
        out.append({
            "no": i, "title": kv.get("Title" + k),
            "read_var": kv.get("ReadVar" + k), "words": kv.get("ReadMemLen" + k),
            "sample_cycle_raw": kv.get("SampleCycle" + k),
            "samples": kv.get("SampleNumber" + k),
            "interlock_var": kv.get("InterlockVar" + k)
            if kv.get("EnableInterlock" + k) == "1" else None,
            "export_csv": kv.get("ExportCSV" + k) == "1",
            "columns": cols if n == 1 else "(nhieu bo dem - chua tach cot)",
        })
    return out


# --------------------------------------------------------------------------
# Tong hop & so sanh
# --------------------------------------------------------------------------

def summary(path):
    data = load(path)
    return {
        "file": path,
        "app": app_info(data),
        "counts": {
            "screens": len(screens(data)),
            "elements": len(elements(data)),
            "addresses": len(addresses(data)),
            "alarms": len(alarms(data)),
            "macros": len(macros(data)),
        },
    }


def diff(path_a, path_b):
    a, b = load(path_a), load(path_b)

    def scr_map(d):
        return {s["id"]: s for s in screens(d)}

    sa, sb = scr_map(a), scr_map(b)
    only_a = sorted(set(sa) - set(sb))
    only_b = sorted(set(sb) - set(sa))
    changed = [{"id": k, "a": sa[k]["name"], "b": sb[k]["name"]}
               for k in sorted(set(sa) & set(sb))
               if sa[k]["name"] != sb[k]["name"]]

    aa = {x["addr"] for x in addresses(a)}
    ab = {x["addr"] for x in addresses(b)}

    def alarm_map(d):
        return {x["no"]: " // ".join(x["messages"]) for x in alarms(d)}

    ala, alb = alarm_map(a), alarm_map(b)
    alarm_changed = [{"no": k, "a": ala[k], "b": alb[k]}
                     for k in sorted(set(ala) & set(alb)) if ala[k] != alb[k]]

    ma = {(x["kind"], tuple(x["lines"])) for x in macros(a)}
    mb = {(x["kind"], tuple(x["lines"])) for x in macros(b)}

    return {
        "a": {"file": path_a, "app": app_info(a)},
        "b": {"file": path_b, "app": app_info(b)},
        "screens": {
            "only_in_a": [{"id": i, "name": sa[i]["name"]} for i in only_a],
            "only_in_b": [{"id": i, "name": sb[i]["name"]} for i in only_b],
            "renamed": changed,
        },
        "addresses": {
            "only_in_a": sorted(aa - ab)[:120],
            "only_in_b": sorted(ab - aa)[:120],
            "common_count": len(aa & ab),
        },
        "alarms": {
            "only_in_a": sorted(set(ala) - set(alb)),
            "only_in_b": sorted(set(alb) - set(ala)),
            "text_changed": alarm_changed[:60],
        },
        "macros": {
            "only_in_a": len(ma - mb),
            "only_in_b": len(mb - ma),
            "identical": len(ma & mb),
        },
    }
