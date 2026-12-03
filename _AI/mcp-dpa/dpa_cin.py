"""Đọc bản BIÊN DỊCH của DIAScreen (HMI.cin) — dữ liệu runtime panel dùng để vẽ.

Vì sao: .dpa là file nguồn của trình soạn thảo; HMI.cin mới là thứ HMIApp (runtime
panel / bộ mô phỏng) thực sự đọc. Kiểm trên HMI.cin là kiểm đúng thứ sẽ hiện ra màn —
không cần chụp màn hình (giống Illustrator MCP hỏi thẳng cây đối tượng).

Định dạng (đo 02/10/2026, DIAScreen 1.8.1.19): gzip của văn bản INI CRLF.
  [Screen] ... [Element] ... [State] ... [ElementEnd] ... [ScreenEnd]
  * chuỗi UTF-16LE đi sau ô độ dài byte (wTextLen0=…, FontNameLen0=…, wElementDescTextLen0=…)
  * màu = ARGB có dấu kiểu Qt (BgColor=-1249809 -> 0xFFECEDEF)
  * địa chỉ = chuỗi hex: {Link2}1@W40061 = 01 01 00 7D 9C FF FF; {Link2}1@B6 = 01 01 80 00 00 05 00;
    $M52 = 84 34 00; $10 = 8F 0A 00 00 00
  * số phần tử từng màn và thứ tự = đúng như .dpa (kiểm 27/27 màn, 1546 phần tử)

    m = load_cin(r"emu\\builds\\OTL-30A-AI-1002-v23\\HMI.cin")
    for el in m["screens"][2]["elements"]: el["type"], el["box"], el["states"][0]["text0"]
"""
from __future__ import annotations

import gzip
import re
import struct

_LEN_KEYS = re.compile(rb"^(wTextLen\d|FontNameLen\d|wElementDescTextLen\d|wScreenDESCTextLen\d|"
                       rb"QMLText[\w-]*|TitleTextLen[\w-]*|MultiLangFontNameLen\w*|w[\w-]*Len[\w-]*)$")
# (w[\w-]*Len[\w-]*: tiêu đề cột bảng lịch sử 9.2 'wTitleLen001-000' — có dấu '-', đo 03/10/2026)


def argb(v) -> str:
    """Màu ARGB có dấu (kiểu Qt) -> '#RRGGBB' (bỏ alpha) ; alpha giữ ở 'a'."""
    v = int(v) & 0xFFFFFFFF
    return "#%02X%02X%02X" % ((v >> 16) & 255, (v >> 8) & 255, v & 255)


def decode_addr(h: str) -> str:
    """Chuỗi hex địa chỉ trong HMI.cin -> dạng chữ như .dpa."""
    if not h or len(h) < 6 or len(h) % 2 or not re.fullmatch(r"[0-9a-fA-F]+", h):
        return h
    b = bytes.fromhex(h)
    if len(b) >= 7 and b[2] == 0x00:          # link word: 01 01 00 <int32 số thanh ghi>
        reg = struct.unpack_from("<i", b, 3)[0] & 0xFFFF
        return "{Link%d}%d@W%d" % (b[0] + 1, b[1], reg)
    if len(b) >= 7 and b[2] == 0x80:          # link bit: 01 01 80 00 00 <u16 n-1>
        return "{Link%d}%d@B%d" % (b[0] + 1, b[1], struct.unpack_from("<H", b, 5)[0] + 1)
    if len(b) == 3 and b[0] == 0x84:          # $M
        return "$M%d" % struct.unpack_from("<H", b, 1)[0]
    if len(b) == 5 and b[0] == 0x8F:          # $
        return "$%d" % struct.unpack_from("<I", b, 1)[0]
    return "hex:" + h


def _parse_block(raw: bytes) -> dict:
    """Khối INI (đã tách theo [Section]) -> dict khoá:chuỗi; chuỗi UTF-16 giải sẵn."""
    out = {}
    pos = 0
    n = len(raw)
    while pos < n:
        e = raw.find(b"\r\n", pos)
        if e < 0:
            e = n
        line = raw[pos:e]
        pos = e + 2
        if not line or line.startswith(b"["):
            continue
        k, sep, v = line.partition(b"=")
        if not sep:
            continue
        key = k.decode("latin1")
        if _LEN_KEYS.match(k) and v.isdigit():
            ln = int(v)
            data = raw[pos:pos + ln]
            pos += ln + 2  # chuỗi + CRLF
            out[key] = ln
            out[key + "$"] = data.decode("utf-16le", "ignore").replace("\x00", "")
            continue
        out[key] = v.decode("latin1")
    return out


def load_cin(path: str) -> dict:
    raw = gzip.decompress(open(path, "rb").read())
    # tách section theo dòng tiêu đề thật (đầu dòng)
    heads = [(m.start(), m.group(1).decode()) for m in re.finditer(rb"(?:(?<=\r\n)|^)\[(\w+)\]\r\n", raw)]
    model = {"app": {}, "screens": {}, "sections": {}}
    cur_screen = None
    cur_el = None
    for i, (s, name) in enumerate(heads):
        e = heads[i + 1][0] if i + 1 < len(heads) else len(raw)
        body = raw[s + len(name) + 4:e]
        if name == "Screen":
            d = _parse_block(body)
            sid = int(d.get("ID", "-1"))
            cur_screen = {"id": sid, "props": d, "elements": [],
                          "name": d.get("wScreenDESCTextLen0$", "")}
            model["screens"][sid] = cur_screen
            cur_el = None
        elif name == "Element" and cur_screen is not None:
            d = _parse_block(body)
            cur_el = {"props": d, "states": [], "index": len(cur_screen["elements"])}
            cur_screen["elements"].append(cur_el)
        elif name == "State" and cur_el is not None:
            d = _parse_block(body)
            cur_el["states"].append(d)
        elif name in ("ElementEnd",):
            pass
        elif name in ("ScreenEnd",):
            cur_screen = None
            cur_el = None
        else:
            if name not in model["sections"]:
                model["sections"][name] = _parse_block(body) if len(body) < 2_000_000 else {"_bytes": len(body)}
    model["app"] = model["sections"].get("Application", {})
    # tiện dụng
    for scr in model["screens"].values():
        for el in scr["elements"]:
            p = el["props"]
            el["type"] = "%s.%s" % (p.get("Type", "?"), p.get("SubType", "?"))
            el["box"] = tuple(int(p.get(k, "0") or 0) for k in ("X", "Y", "Width", "Height"))
            for k in ("ReadVar", "WriteVar", "VisibleVar", "InterLockVar"):
                if k in p:
                    el[k] = decode_addr(p[k])
            for st in el["states"]:
                st["text0"] = st.get("wTextLen0$", "")
                st["text1"] = st.get("wTextLen1$", "")
                st["font0"] = st.get("FontNameLen0$", "")
    return model


def img_key(img_path: str) -> int:
    """Khoá khớp cin<->IMG: 4 byte cuối khối đuôi 'CM' của HMI.IMG (u32 LE)."""
    b = open(img_path, "rb").read()
    if b[-18:-16] != b"CM":
        raise ValueError("HMI.IMG không có khối đuôi 'CM' ở cuối")
    return struct.unpack("<I", b[-4:])[0]


def save_cin(cin_path: str, raw: bytes, img_path: str) -> int:
    """Ghi lại HMI.cin (văn bản INI đã sửa) sao cho HMIApp CHẤP NHẬN.

    Đo 03/10/2026: DIAScreen ghi 'CRC' vào trường MTIME của header gzip (byte 4..7) và đúng số đó vào
    4 byte cuối HMI.IMG. HMIApp so hai số ("check crc of cin/img was failed ... crc in cin header X,
    crc in img Y") rồi THOÁT nếu lệch. gzip.compress mặc định ghi giờ hiện tại -> runtime chết.
    Chỉ dùng cho mô phỏng / thí nghiệm; bản nạp panel thật vẫn phải do DIAScreen biên dịch."""
    key = img_key(img_path)
    open(cin_path, "wb").write(gzip.compress(raw, mtime=key))
    return key


if __name__ == "__main__":
    import sys
    m = load_cin(sys.argv[1])
    print("màn:", len(m["screens"]), "phần tử:", sum(len(s["elements"]) for s in m["screens"].values()))
    for sid in sorted(m["screens"])[:3]:
        s = m["screens"][sid]
        print(sid, s["name"], len(s["elements"]))
        for el in s["elements"][:5]:
            st = el["states"][0] if el["states"] else {}
            print("   ", el["index"], el["type"], el["box"], repr(st.get("text0", ""))[:30],
                  st.get("FontSize0"), st.get("font0"), el.get("ReadVar", ""))
