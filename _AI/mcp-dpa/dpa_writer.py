"""Ghi va ve file project Delta DOPSoft/DIAScreen (.dpa).

Bo doi cua dpa_parser.py (chi doc). Module nay GHI DUOC.

Vi sao ghi duoc (do tren 154 file that, 30/08/2026):
  - Header container KHONG co checksum, KHONG co o do dai payload.
  - KHONG co byte nao sau vung gzip.
  - Tai tao bang zlib level 6 + raw deflate + tu ghep header gzip
    -> ra file TRUNG TUNG BYTE voi ban goc (38/38 file thu).

Nguyen tac an toan:
  - KHONG BAO GIO ghi de file nguon. Moi ham ghi deu bat buoc co duong dan ra.
  - Truoc khi ghi de mot file da ton tai thi tu sao luu .bak.

Ve (render): ve lai man hinh tu chinh file .dpa, khong can mo DIAScreen.
Luu y: bo ve BO QUA FontAlign nen vi tri chu trong o co the lech chut so
voi may that. Dung de soi bo cuc/mau, khong dung de do pixel.
"""

import os
import re
from functools import lru_cache as _lru
import shutil
import struct
import time
import zlib

import dpa_parser as dpa

XOR = bytes(b ^ 0x64 for b in range(256))
GZIP_MAGIC = b"\x1f\x8b\x08"


class DpaWriteError(Exception):
    """Loi khi ghi/ve file .dpa."""


# ---------------------------------------------------------------- vo file
def decode(path):
    """Tách phần đầu nguyên bản và payload INI đã giải mã."""
    with open(path, "rb") as f:
        raw = f.read()
    off = raw.find(GZIP_MAGIC, 40000)
    if off < 0:
        off = raw.find(GZIP_MAGIC)
    if off < 0:
        raise DpaWriteError("Khong thay vung gzip - file nay dinh dang cu "
                            "(khong co 'ABPD'), chua ho tro ghi.")
    decomp = zlib.decompressobj(31)
    try:
        payload = decomp.decompress(raw[off:]) + decomp.flush()
    except zlib.error as exc:
        raise DpaWriteError("Vung gzip hong: %s" % exc) from exc
    if not decomp.eof:
        raise DpaWriteError("Vung gzip bi cat ngan, khong co trailer day du.")
    if decomp.unused_data:
        raise DpaWriteError("Co du lieu thua sau vung gzip.")
    return raw[:off], payload.translate(XOR)


def encode(head, ini):
    """Dong goi lai. Level 6 = dung thu DOPSoft dung -> byte-identical."""
    x = ini.translate(XOR)
    co = zlib.compressobj(6, zlib.DEFLATED, -15)
    body = co.compress(x) + co.flush()
    return (head + b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\x0b" + body
            + struct.pack("<II", zlib.crc32(x) & 0xffffffff, len(x) & 0xffffffff))


LAST_SAVE = {"loi_co_san": []}      # lỗi cấu trúc CÓ SẴN trong file nguồn ở lần save() gần nhất (vẫn cho ghi)


def save(path, head, ini, src=None):
    """Ghi ra file, tu sao luu neu file da ton tai.

    Kiem cau truc TRUOC khi ghi - hong thi khong ghi gi ca.
    src: file nguon - cam ghi de len chinh no.
    """
    if src and os.path.abspath(src).lower() == os.path.abspath(path).lower():
        raise DpaWriteError("Cam ghi de len file nguon. Doi 'out' sang ten khac.")
    ini = normalize_colors(ini)
    errs = structure_errors(ini)
    if errs and src and os.path.exists(src):
        # 07/10/2026: chỉ chặn lỗi DO LẦN SỬA NÀY gây ra. Lỗi có sẵn trong file nguồn (vd nPartsID trùng từ
        # bản DIAScreen cũ) từng chặn MỌI lệnh ghi lên file đó, kể cả lệnh không đụng màn bị lỗi.
        try:
            co_san = set(structure_errors(decode(src)[1]))
        except DpaWriteError:
            co_san = set()
        LAST_SAVE["loi_co_san"] = [e for e in errs if e in co_san]
        errs = [e for e in errs if e not in co_san]
    else:
        LAST_SAVE["loi_co_san"] = []
    if errs:
        raise DpaWriteError("Ban sua lam hong cau truc, KHONG ghi: %s"
                            % "; ".join(errs[:5]))
    if os.path.exists(path):
        bak = "%s.%s.bak" % (path, time.strftime("%Y%m%d_%H%M%S"))
        shutil.copy2(path, bak)
    with open(path, "wb") as fh:
        fh.write(encode(head, ini))
    return path


# Khoa macro: '*MacroLen' (nut/man/chung) VA 'SubMacroNNNLen' (macro con, CALL).
# BAY: quen macro con -> doi dia chi bo sot ca chuong trinh con.
MACRO_NAME = re.compile(rb"\w*MacroLen|SubMacro\d+Len")
MACRO_KEY = re.compile(rb"(?<=\r\n)(\w*MacroLen|SubMacro\d+Len)=(\d+)\r\n")


# ---------------------------------------------------------------- kiem file
# Cac o do dai co chuoi di kem ngay sau (do tren 10 file that, 0 ngoai le).
# O macro (*MacroLen) va StringLen KHONG theo luat nay - khong kiem.
_LEN_KEYS = re.compile(rb"\r\n(w[A-Za-z]*Len[\w-]*|ColumnLen\d+|DIACloud\w*Len"
                       rb"|TextNameLen|FTPPwdLen)=(\d+)\r\n")


def len_errors(ini):
    """O do dai nao khong khop voi chuoi di kem -> DOPSoft se doc lech."""
    bad = []
    for m in _LEN_KEYS.finditer(ini):
        n, e = int(m.group(2)), m.end()
        if ini[e + n:e + n + 2] != b"\r\n":
            bad.append("%s @%d" % (m.group(1).decode("latin1"), m.start()))
    lx = re.search(rb"<EXTENT>LuaXmlFileLen=(\d+)\r\n", ini)
    if lx and not ini[lx.end():lx.end() + int(lx.group(1))].rstrip().endswith(
            b"<AddressList />"):
        bad.append("LuaXmlFileLen lech")
    return bad


def normalize_colors(ini):
    """Doi moi khoa mau dang chuoi '#RRGGBB' sang so COLORREF (tu sua luc ghi).

    Cac ban do cong cu ghi truoc 03/10/2026 (v13..v25 cua OTL-30A) dinh loi nay o 'FgFillStopColor0/1'
    vi setk chi nhan khoa ket thuc bang 'color'. Chi dung ngoai khoi kho anh.
    """
    blob = _picture_blob_range(ini)

    def fix(chunk):
        return re.sub(rb"(?<=\r\n)(\w*Color\d*)=#([0-9A-Fa-f]{6})(?=\r\n)",
                      lambda m: m.group(1) + b"=" + str(color("#" + m.group(2).decode())).encode(), chunk)

    if not blob:
        return fix(ini)
    return fix(ini[:blob[0]]) + ini[blob[0]:blob[1]] + fix(ini[blob[1]:])


def style_errors(ini):
    """Loi cau truc 'mem': file van giai nen duoc nhung DIAScreen doc lech / sap (do 02-03/10/2026).

    - khoa anh cua [State] nam SAU 'PictureAlign' (noi cuoi khoi) -> bao thieu kho anh PicBank01, sap khi dong
    - 'PIB Name' co gia tri ma 'Picture Name' rong -> sap khi dong
    - khoa mau ghi chuoi '#RRGGBB' thay vi so COLORREF
    - trung nPartsID trong mot man
    File do DIAScreen/DOPSoft luu khong bao gio co 4 dang nay (da quet cac ban v19..v26).
    """
    errs = []
    blob = _picture_blob_range(ini)
    text = ini if not blob else ini[:blob[0]] + ini[blob[1]:]
    raw = re.findall(rb"\r\n(\w*Color\d*)=#", text)
    if raw:
        errs.append("%d khoa mau ghi chuoi '#RRGGBB' (vd %s) - phai la so COLORREF"
                    % (len(raw), raw[0].decode("latin1")))
    late = hollow = 0
    for m in re.finditer(rb"\[State\]\r\n", text):
        end = text.find(b"\r\n[", m.end())
        blk = text[m.end() - 2:end if end > 0 else len(text)]
        i, j = blk.find(b"\r\nPIB Name="), blk.find(b"\r\nPictureAlign=")
        if i >= 0 and j >= 0 and i > j:
            late += 1
        if i >= 0 and not blk.startswith(b"\r\nPIB Name=\r\n", i) and b"\r\nPicture Name=\r\n" in blk:
            hollow += 1
    if late:
        errs.append("%d State co khoa anh nam SAU PictureAlign (dung ensure_pic_keys)" % late)
    if hollow:
        errs.append("%d State co 'PIB Name' nhung 'Picture Name' rong" % hollow)
    sid, seen, dup = None, set(), []
    for a, b, name in sections(ini):
        if name == "Screen":
            sid, seen = getk(ini[a:b], "ID"), set()
        elif name == "Element" and sid is not None:
            pid = getk(ini[a:b], "nPartsID")
            if pid and pid in seen:
                dup.append("%s:%s" % (sid, pid))
            seen.add(pid)
    if dup:
        errs.append("trung nPartsID trong man (man:pid) %s" % dup[:6])
    return errs


_BIT_ADDR = re.compile(r"(\.\d+$)|(@[BXYMS]\d)|(^\{[^}]*\}\d+@[A-Z]+\d+\.\d+$)")


def history_errors(ini):
    """Ô điều khiển từng bộ ghi History phải là địa chỉ BIT.

    Đo 07/10/2026: DataClearVar01=$945 (word) -> DIAScreen báo 'Data clearing address error (ID:1)' trong Output,
    KHÔNG bật hộp thoại, không ra HMI.cin; $945.0 thì dịch được. (HistoryClearVar chung nhận word — W40054 dịch được.)
    """
    try:
        a, b = _sec(ini, "History")
    except DpaWriteError:
        return []
    errs = []
    for m in re.finditer(rb"\r\n(DataClearVar(\d\d))=([^\r\n]*)", ini[a:b]):
        v = m.group(3).decode("latin1").strip()
        if v and v != "None" and not _BIT_ADDR.search(v):
            errs.append("[History] %s=%s phai la dia chi BIT (vd $945.0) — word lam DIAScreen bao "
                        "'Data clearing address error (ID:%d)'" % (m.group(1).decode(), v, int(m.group(2))))
    return errs


def structure_errors(ini):
    errs = len_errors(ini) + style_errors(ini) + history_errors(ini)
    ids = screen_ids(ini)
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        errs.append("trung ID man hinh %s" % dup)
    if b"[END]" not in ini[-64:]:
        errs.append("mat [END] cuoi file")
    return errs


def validate(path):
    """Kiem 1 file .dpa: giai nen, o do dai, ID man hinh, Lua XML, dong goi lai."""
    import xml.etree.ElementTree as ET
    raw = open(path, "rb").read()
    head, ini = decode(path)
    errs = structure_errors(ini)
    lx = re.search(rb"<EXTENT>LuaXmlFileLen=(\d+)\r\n", ini)
    if lx:
        xml = ini[lx.end():lx.end() + int(lx.group(1))]
        try:
            ET.fromstring(b"<r>" + re.sub(rb"<\?xml[^>]*\?>", b"", xml) + b"</r>")
        except ET.ParseError as e:
            errs.append("Lua XML hong: %s" % e)
    return {
        "file": path, "ok": not errs, "errors": errs[:20],
        "screens": len(screen_ids(ini)),
        "payload_bytes": len(ini),
        # file do DOPSoft/DIAScreen luu thuong trung tung byte khi dong goi lai
        "repack_identical": encode(head, ini) == raw,
    }


# ---------------------------------------------------------------- section
_SECTION_RX = re.compile(rb"\[([A-Za-z_0-9]{2,20})\]")


@_lru(maxsize=4)
def sections(ini):
    """Tuple ``(đầu, cuối, tên)`` cho mỗi section thật trong payload.

    Macro, chuỗi UTF-16, Lua và Picture Bank có thể chứa byte trông giống tiêu
    đề section. Chỉ nhận tiêu đề ở đầu dòng và bỏ mọi vị trí thuộc vùng bảo vệ.
    Cache nhỏ giữ tốc độ cho các thao tác liên tiếp mà không giữ vô hạn payload
    DPA lớn trong RAM.
    """
    protected = _protected(ini)
    protected_index = 0
    marks = []
    # Không quét trong khối kho ảnh (vài MB nhị phân, sinh hàng nghìn '[..]' giả) — đo 03/10/2026.
    blob = _picture_blob_range(ini)
    spans = ((0, len(ini)),) if not blob else ((0, blob[0]), (blob[1], len(ini)))
    for match in (m for lo, hi in spans for m in _SECTION_RX.finditer(ini, lo, hi)):
        start = match.start()
        name = match.group(1).decode("latin1")
        # Một số file thật có tiền tố nhị phân ngắn trước [Application], không
        # có CRLF ngăn cách. Đây luôn là section đầu tiên của payload.
        after_binary_prefix = name == "Application" and not marks and start <= 256
        if start and ini[start - 2:start] != b"\r\n" and not after_binary_prefix:
            continue
        while (protected_index < len(protected)
               and protected[protected_index][1] <= start):
            protected_index += 1
        if (protected_index < len(protected)
                and protected[protected_index][0] <= start
                < protected[protected_index][1]):
            continue
        marks.append((start, name))
    return tuple((marks[i][0],
                  marks[i + 1][0] if i + 1 < len(marks) else len(ini),
                  marks[i][1])
                 for i in range(len(marks)))


def screen_range(ini, sid):
    """Vung byte cua 1 man hinh: tu [Screen] den het chuoi Element/State cua no.

    Man hinh gan doi tuong THEO THU TU nam trong file, khong co o dem tong.
    """
    bnd = sections(ini)
    hit = [i for i, b in enumerate(bnd)
           if b[2] == "Screen"
           and re.search((r"\r\nID=%s\r\n" % sid).encode(), ini[b[0]:b[1]])]
    if not hit:
        raise DpaWriteError("Khong thay man hinh ID=%s" % sid)
    i = hit[0]
    j = i + 1
    while j < len(bnd) and bnd[j][2] in ("Element", "State", "AuxKeyElement"):
        j += 1
    end = bnd[j][0] if j < len(bnd) else len(ini)
    return bnd[i][0], end, bnd, i, j


def screen_ids(ini):
    out = []
    for a, b, n in sections(ini):
        if n == "Screen":
            m = re.search(rb"\r\nID=(\d+)\r\n", ini[a:b])
            if m:
                out.append(int(m.group(1)))
    return out


def elements_of(ini, sid):
    """[(element, [state...]), ...] cua 1 man hinh - giu DU moi khoi State.

    BAY: nut bam (Type=1) mang 2 khoi [State] (tat/bat), den bao cung vay.
    Lay thieu la nut mat trang thai.
    """
    a, end, bnd, i, j = screen_range(ini, sid)
    out = []
    k = i + 1
    while k < j:
        if bnd[k][2] == "Element":
            el = ini[bnd[k][0]:bnd[k][1]]
            sts = []
            m = k + 1
            while m < j and bnd[m][2] == "State":
                sts.append(ini[bnd[m][0]:bnd[m][1]])
                m += 1
            out.append((el, sts))
            k = m
        else:
            k += 1
    return out


# ---------------------------------------------------------------- vá field
@_lru(maxsize=1024)
def _keypat(key):
    """Mau regex cho 1 ten khoa - dung lai, khoi dung lai moi lan goi getk."""
    return re.compile((r"\r\n" + re.escape(key) + r"=([^\r\n]*)\r\n").encode())


def getk(blk, key, default=""):
    m = _keypat(key).search(blk)
    return m.group(1).decode("latin1") if m else default


def setk(blk, key, val):
    """Đặt ``key=val`` và thêm vào cuối khối nếu khóa chưa có.

    Mọi khóa màu được chuẩn hóa tập trung sang COLORREF. Khi đổi màu nền chính,
    hai stop color phải đi cùng để DIAScreen không giữ lại stop đen cũ.
    """
    # ...Color VÀ ...ColorN (FgFillStopColor0/1...): đo 03/10/2026 — chỉ bắt đuôi 'color' thì stop color
    # bị ghi nguyên chuỗi '#D32F2F' vào file (DIAScreen đọc thành rác).
    if re.search(r"color\d*$", key.lower()):
        val = color(val)

    def put(data, field, value):
        pat = (r"\r\n" + re.escape(field) + r"=[^\r\n]*\r\n").encode()
        rep = ("\r\n%s=%s\r\n" % (field, value)).encode()
        new, n = re.subn(pat, rep, data, count=1)
        if n == 0:
            new = (data.rstrip(b"\r\n") + b"\r\n"
                   + ("%s=%s" % (field, value)).encode() + b"\r\n")
        return new

    new = put(blk, key, val)
    if key == "FgFillColor":
        new = put(new, "FgFillStopColor0", val)
        new = put(new, "FgFillStopColor1", val)
    return new


PIC_KEYS = ("PictureCoordX", "PictureCoordY", "PictureWidth", "PictureHeight", "PictureOffset",
            "PIB Name", "Picture Name")


def ensure_pic_keys(st, el=b""):
    """Bao dam khoi [State] co du 7 khoa anh DUNG VI TRI DIAScreen sinh: ngay TRUOC 'PictureAlign='.

    Do 03/10/2026: State von khong co anh (vd nut 12.2/12.5) ma noi 'PIB Name'/'Picture Name' vao CUOI khoi
    (setk mac dinh) thi DIAScreen doc lech -> bao 'Picture Banks have not been installed: PicBank01' luc dong
    va SAP ngau nhien 0xC0000005. Khoa da nam dung cho thi giu nguyen.
    """
    i = st.find(b"\r\nPictureAlign=")
    j = st.find(b"\r\nPIB Name=")
    if i < 0 or (0 <= j < i and all(("\r\n%s=" % k).encode() in st[:i] for k in PIC_KEYS)):
        return st
    vals = {k: getk(st, k) for k in PIC_KEYS}
    if not vals["PictureCoordX"]:
        vals["PictureCoordX"], vals["PictureCoordY"] = getk(el, "X", "0"), getk(el, "Y", "0")
    for k in PIC_KEYS:
        st = re.sub((r"\r\n" + re.escape(k) + r"=[^\r\n]*(?=\r\n)").encode(), b"", st, count=1)
    i = st.find(b"\r\nPictureAlign=")
    ins = "".join("\r\n%s=%s" % (k, vals[k]) for k in PIC_KEYS).encode("latin1")
    return st[:i] + ins + st[i:]


def getstr(blk, lenkey):
    """Doc chuoi UTF-16LE di kem o do dai."""
    m = re.search((r"\r\n" + re.escape(lenkey) + r"=(\d+)\r\n").encode()
                  + rb"((?:(?!\r\n)[\s\S])*)\r\n", blk)
    if not m:
        return ""
    return m.group(2).decode("utf-16le", "ignore").replace("\x00", "")


def setstr(blk, lenkey, s):
    """Dat chuoi UTF-16LE VA cap nhat o do dai (tinh ca 2 byte null cuoi).

    Quen sua o do dai la DOPSoft doc lech -> hong ca man hinh.
    """
    b = s.encode("utf-16le") + b"\x00\x00"
    pat = ((r"\r\n" + re.escape(lenkey) + r"=\d+\r\n").encode()
           + rb"(?:(?!\r\n)[\s\S])*\r\n")
    rep = ("\r\n%s=%d\r\n" % (lenkey, len(b))).encode() + b + b"\r\n"
    # lambda: rep là BYTE DỮ LIỆU, không phải mẫu thay thế — chữ UTF-16 có byte 0x5C ('\', vd '作' = 5C 4F) làm re báo
    # "bad escape" (21/10/2026, ghi mô tả tiếng Trung / Nhật vào phần tử)
    new, n = re.subn(pat, lambda _m: rep, blk, count=1)
    if n == 0:
        raise DpaWriteError("Khong thay o do dai '%s' trong khoi" % lenkey)
    return new


# ---------------------------------------------------------------- mau
def color(spec):
    """'#1187E9' hoac so -> COLORREF kieu Win32 (BGR): R | G<<8 | B<<16.

    BAY: doc nham sang RGB la do thanh xanh.
    """
    if isinstance(spec, int):
        return spec
    t = str(spec).strip().lstrip("#")
    if re.fullmatch(r"[0-9A-Fa-f]{6}", t):
        r, g, b = int(t[0:2], 16), int(t[2:4], 16), int(t[4:6], 16)
        return r | (g << 8) | (b << 16)
    return int(t)


def color_hex(v):
    v = int(v)
    return "#%02X%02X%02X" % (v & 255, (v >> 8) & 255, (v >> 16) & 255)


# ---------------------------------------------------------------- thao tac
def _op_clone_screen(ini, sid, new_id, name_en=None, name_vi=None, bg=None):
    """Nhan ban 1 man hinh sang ID moi, giu nguyen moi dia chi va chuc nang."""
    if new_id in screen_ids(ini):
        raise DpaWriteError("ID=%s da ton tai. Chon so khac." % new_id)
    a, end, bnd, i, j = screen_range(ini, sid)
    scr = ini[bnd[i][0]:bnd[i][1]]
    rest = ini[bnd[i][1]:end]

    scr = setk(scr, "ID", new_id)
    if name_en is not None:
        scr = setstr(scr, "wTextLen", name_en)
        scr = setstr(scr, "wScreenDESCTextLen000", name_en)
    if name_vi is not None:
        scr = setstr(scr, "wScreenDESCTextLen001", name_vi)
    if bg is not None:
        scr = setk(scr, "BgColor", color(bg))

    ini2 = ini[:end] + scr + rest + ini[end:]
    return ini2, {"cloned_from": sid, "new_id": new_id,
            "elements": len(elements_of(ini2, new_id)),
            "screens": sorted(screen_ids(ini2))}


THEMES = {
    # nen sang tuong phan cao - hop xuong sang, man 10 inch, tho deo gang
    "industrial-light": {
        "screen_bg": "EDEFF2", "card": "FFFFFF", "ink": "16181D",
        "dim": "6B7280", "line": "D8DCE2", "accent": "1187E9",
    },
    # nen toi - chi hop phong toi/it choi sang
    "dark": {
        "screen_bg": "000000", "card": "1C1C1E", "ink": "FFFFFF",
        "dim": "8E8E93", "line": "2C2C2E", "accent": "0A84FF",
    },
    # Cong nghiep chau Au (Siemens/Probat/Buhler): truong mau trung tinh tiet
    # che, MOT mau tin hieu duy nhat, vach ngan manh, phan cap chu bang CO chu
    # chu khong bang mau. Mau nhan F2761A = "than hong" (ember) lay tu design
    # token cua app OTL Roast Lab, de HMI va app cung mot ngon ngu.
    # VAN LA NEN SANG - tong toi da thu va bi bac (xuong sang, do thi nen trang).
    "euro-industrial": {
        "screen_bg": "ECEDEF", "card": "FFFFFF", "ink": "14161A",
        "dim": "6E7378", "line": "D7DADE", "accent": "F2761A",
    },
}


def _la_mau_xam(v):
    """Mau nay la XAM/trung tinh (trang tri) hay BAO HOA (mang nghia)?

    Luat: man HMI dung mau bao hoa de MA HOA chuc nang - o chu giai xanh/do/hong
    bat cap voi duong tren do thi, so dat mau xanh la = trong, hong = gas. Son
    de len cac mau do la cat dut lien ket, nguoi van hanh khong doi chieu duoc.
    Nen chi son lai cai nao gan nhu xam.
    """
    try:
        v = int(v)
    except (TypeError, ValueError):
        return True
    r, g, b = v & 255, (v >> 8) & 255, (v >> 16) & 255
    return max(r, g, b) - min(r, g, b) <= 30


def _op_restyle_screen(ini, sid, theme="industrial-light", radius=14,
                   accent_regs=None, giu_mau_chuc_nang=True):
    """Son lai 1 man hinh theo tong mau, GIU NGUYEN vi tri va dia chi.

    accent_regs: {'40061': '#E5670B', ...} - to mau chu theo thanh ghi doc.
    giu_mau_chuc_nang: giu nguyen moi mau BAO HOA dang co (o chu giai, so co ma
        mau) - xem _la_mau_xam. Tat di thi son bang het, de mat ma mau.
    """
    if theme not in THEMES:
        raise DpaWriteError("Khong co tong mau '%s'. Co: %s"
                            % (theme, ", ".join(THEMES)))
    T = THEMES[theme]
    card, ink, dim = color(T["card"]), color(T["ink"]), color(T["dim"])
    line = color(T["line"])
    accent_regs = {k: color(v) for k, v in (accent_regs or {}).items()}

    a, end, bnd, i, j = screen_range(ini, sid)
    scr = setk(ini[bnd[i][0]:bnd[i][1]], "BgColor", color(T["screen_bg"]))

    parts = [scr]
    touched = 0
    for el, sts in elements_of(ini, sid):
        t, sub = getk(el, "Type"), getk(el, "SubType")
        m = re.search(r"W(\d+)", getk(el, "ReadVar", "") or "")
        reg = m.group(1) if m else None
        new_sts = []
        for k, st in enumerate(sts):
            st = bytes(st)
            nen_cu = getk(st, "FgFillColor", getk(st, "FgColor", "0"))
            chu_cu = getk(st, "FontColor", "0")
            # Mau BAO HOA = mang nghia, giu nguyen. O chu giai la hinh chu nhat
            # NHO to mau dac - son trang la dut lien ket voi duong tren do thi.
            giu_nen = giu_mau_chuc_nang and not _la_mau_xam(nen_cu)
            giu_chu = giu_mau_chuc_nang and not _la_mau_xam(chu_cu)
            if t == "10" and sub == "6":                 # chu
                if not giu_chu:
                    st = setk(st, "FontColor", dim)
                fill = card
            elif t == "5":                                # so
                if reg in accent_regs:
                    st = setk(st, "FontColor", accent_regs[reg])
                elif not giu_chu:
                    st = setk(st, "FontColor", ink)
                fill = card
            elif t == "10" and sub == "2":                # hinh chu nhat -> the
                fill = card
                if not giu_chu:
                    st = setk(st, "FontColor", dim)
            elif t in ("1", "2", "6"):                    # nut / den / o nhap
                fill = color(T["accent"]) if k else card
                if not giu_chu:
                    st = setk(st, "FontColor",
                              color("FFFFFF") if k else ink)
                st = setk(st, "FontBold", 1)
            else:
                new_sts.append(st)
                continue
            if giu_nen:                 # o chu giai / den mau - giu nguyen nen
                new_sts.append(st)
                continue
            for kk in ("FgColor", "BgColor", "FgFillColor", "FgFillEndColor",
                       "FgFillStopColor0", "FgFillStopColor1"):
                st = setk(st, kk, fill)
            st = setk(st, "FgFillType", 1)
            st = setk(st, "FillStyle", 1)
            st = setk(st, "BorderStyle", 0)
            new_sts.append(st)
        if t == "10" and sub == "2":
            el = setk(el, "RoundRadius", radius)
            for kk in ("RoundRadiusLTVar", "RoundRadiusRTVar",
                       "RoundRadiusLBVar", "RoundRadiusRBVar"):
                el = setk(el, kk, radius)
            el = setk(el, "EnableCustomRadius", 1)
            el = setk(el, "ShowBorder", 0)
        if t in ("1", "2", "6", "5", "10"):
            el = setk(el, "BorderColor", line)
        touched += 1
        parts.append(el + b"".join(new_sts))

    ini2 = ini[:bnd[i][0]] + b"".join(parts) + ini[end:]
    return ini2, {"screen": sid, "theme": theme, "elements_restyled": touched}


def _op_set_text(ini, sid, index, en=None, vi=None, state=None):
    """Doi nhan hien thi cua 1 doi tuong (khe 0 = Anh, khe 1 = Viet).

    state=None: MOI State nhan cung mot chu (hanh vi cu). Den/nut nhieu State moi State mot chu
    (vd 'Invalid'/'Valid') thi PHAI truyen state=k, khong la mat chu cua State con lai.
    """
    a, end, bnd, i, j = screen_range(ini, sid)
    items = elements_of(ini, sid)
    if not 0 <= index < len(items):
        raise DpaWriteError("index %d ngoai khoang 0..%d" % (index, len(items) - 1))
    parts = [ini[bnd[i][0]:bnd[i][1]]]
    old = None
    for n, (el, sts) in enumerate(items):
        if n == index and sts:
            old = getstr(sts[0], "wTextLen1") or getstr(sts[0], "wTextLen0")
            sts = [bytes(s) for s in sts]
            for k in (range(len(sts)) if state is None else [int(state)]):
                if en is not None:
                    sts[k] = setstr(sts[k], "wTextLen0", en)
                if vi is not None:
                    sts[k] = setstr(sts[k], "wTextLen1", vi)
        parts.append(el + b"".join(sts))
    ini2 = ini[:bnd[i][0]] + b"".join(parts) + ini[end:]
    return ini2, {"screen": sid, "index": index,
            "old_label": old, "new_en": en, "new_vi": vi}


def _op_set_prop(ini, sid, index, props):
    """Dat thuoc tinh cua 1 doi tuong: X, Y, Width, Height, ReadVar, VisibleVar...

    Mau (FontColor/FgFillColor...) nam trong [State] - dung set_prop_state.
    """
    a, end, bnd, i, j = screen_range(ini, sid)
    items = elements_of(ini, sid)
    if not 0 <= index < len(items):
        raise DpaWriteError("index %d ngoai khoang 0..%d" % (index, len(items) - 1))
    parts = [ini[bnd[i][0]:bnd[i][1]]]
    before = {}
    for n, (el, sts) in enumerate(items):
        if n == index:
            el = bytes(el)
            for k, v in props.items():
                before[k] = getk(el, k)
                if k.lower().endswith("color"):
                    v = color(v)
                el = setk(el, k, v)
        parts.append(el + b"".join(sts))
    ini2 = ini[:bnd[i][0]] + b"".join(parts) + ini[end:]
    return ini2, {"screen": sid, "index": index,
            "before": before, "after": props}


# ---------------------------------------------------------------- ve
_DEMO = {"40061": "198.4", "40062": "231.0", "40063": "8.2", "40064": "4.1",
         "40065": "60", "40066": "38", "40067": "45", "40068": "12",
         "40069": "45", "40070": "182.0", "40071": "0", "40072": "12",
         "40073": "155.0", "40074": "1", "40075": "30", "40076": "176.0",
         "40077": "6", "40078": "12", "40079": "196.0", "40080": "9",
         "40081": "20", "40082": "182.0", "40083": "204.5", "40084": "61.7",
         "40086": "-80", "40060": "1", "40140": "30"}


def render(path, sid, out_png, caps=None, demo=None, scale=1, state=0,
           hide_types=None, hide_indices=None, lang=0):
    """Ve lai man hinh ra PNG - khong can mo DIAScreen.

    caps: {'40131': 0} - gia lap co nang luc tat, de xem may thieu do trong the nao.

    lang: o ngon ngu de ve (0 = thu nhat). Chu va CO PHONG deu lay theo o nay
        (wTextLen<lang> / FontSize<lang>), thieu thi rot ve o 0.
    state: trang thai ve cho doi tuong co nhieu trang thai (1 = nut dang bat).

    hide_types / hide_indices: BO QUA mot so doi tuong khi ve.
        Bo ve nay son theo THU TU INDEX, khong theo thu tu lop that cua
        DIAScreen, nen vat nen co index lon se phu kin chu co index nho va
        anh xem truoc giau mat ca khu vuc. Vi du that (OTL-30A man 2): dai moc
        rang bi Historical Trend Graph (Type 9) va khung nen Rectangle_034
        phu trang, soi may cung khong thay.
        hide_types=["9"] hoac ["10.2"] - theo Type hoac "Type.SubType".
        hide_indices=[94] - theo index trong dpa_list_elements.
        Chi anh huong anh ve ra; KHONG dung den file .dpa.
    """
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        raise DpaWriteError("Thieu thu vien Pillow: pip install pillow")

    caps = caps or {}
    vals = dict(_DEMO)
    vals.update(demo or {})
    head, ini = decode(path)
    a, end, bnd, i, j = screen_range(ini, sid)
    scr = ini[bnd[i][0]:bnd[i][1]]
    W = int(getk(scr, "PanelSizeX", "1024") or 1024)
    H = int(getk(scr, "PanelSizeY", "600") or 600)

    def rgb(v):
        try:
            v = int(v)
        except (TypeError, ValueError):
            return (128, 128, 128)
        return (v & 255, (v >> 8) & 255, (v >> 16) & 255)

    _fcache = {}

    def fnt(sz, bold=0):
        """Font da nap thi dung lai - truoc day doc file TTF moi lan ve chu."""
        px = max(8, int(sz * 1.05 * scale))
        f = _fcache.get((px, bold))
        if f is None:
            ten = r"C:\Windows\Fonts\%s.ttf" % ("arialbd" if bold else "arial")
            f = _fcache[(px, bold)] = ImageFont.truetype(ten, px)
        return f

    img = Image.new("RGB", (W * scale, H * scale), rgb(getk(scr, "BgColor", "0")))
    dr = ImageDraw.Draw(img)
    S = scale

    # Anh trong bank cua project: truoc day renderer chi ve o mau nen icon mat
    # het. Chi bank rieng (PicBank01) nam trong file; thu vien $Modern*.pib cua
    # Delta thi khong, nen anh do van ve o trong nhu cu.
    _bank = {}

    def pic_of(st):
        name = getk(st, "Picture Name", "")
        if not name:
            return None
        if not _bank:
            try:
                import dpa_picbank
                _bank.update(dpa_picbank.bank_map(ini))
            except Exception:
                _bank["?"] = None
        rec = _bank.get(name)
        if rec is None:
            return None
        try:
            import dpa_picbank
            return dpa_picbank.to_image(rec)
        except Exception:
            return None

    def put(text, bx, by, bw, bh, size, bold, colour, align=0):
        """Dat chu trong khung theo FontAlign. Bit 1 trai / 2 giua / 4 phai,
        16 tren / 64 duoi / con lai giua doc (doc tu bo ve cua Sang 02/10)."""
        face = fnt(size, bold)
        ax = "r" if align & 4 else "m" if align & 2 else "l"
        ay = "a" if align & 16 else "d" if align & 64 else "m"
        tx = bx + bw - 3 * S if ax == "r" else bx + bw / 2 if ax == "m" else bx + 3 * S
        ty = by + 2 * S if ay == "a" else by + bh - 2 * S if ay == "d" else by + bh / 2
        dr.multiline_text((tx, ty), text.replace(chr(13) + chr(10), chr(10)),
                          font=face, fill=colour,
                          anchor=ax + ay, spacing=round(size * 0.15),
                          align={"l": "left", "r": "right", "m": "center"}[ax])

    hide_t = {str(v) for v in (hide_types or [])}
    hide_i = {int(v) for v in (hide_indices or [])}
    shown = 0
    hidden = 0
    for _n, (el, sts) in enumerate(elements_of(ini, sid)):
        vv = getk(el, "VisibleVar", "None") or "None"
        m = re.search(r"W(\d+)", vv)
        if m and caps.get(m.group(1), 1) == 0:
            continue
        st = sts[min(int(state), len(sts) - 1)] if sts else b""
        t, sub = getk(el, "Type"), getk(el, "SubType")
        if _n in hide_i or t in hide_t or ("%s.%s" % (t, sub)) in hide_t:
            hidden += 1
            continue
        try:
            x, y, w, h = (int(getk(el, k, "0") or 0)
                          for k in ("X", "Y", "Width", "Height"))
        except ValueError:
            continue
        x, y, w, h = x * S, y * S, w * S, h * S
        fg = rgb(getk(st, "FgFillColor", getk(st, "FgColor", "11842740")))
        fc = rgb(getk(st, "FontColor", "0"))
        L = int(lang or 0)
        sz = int(getk(st, "FontSize%d" % L, getk(st, "FontSize0", "14")) or 14)
        bold = int(getk(st, "FontBold", "0") or 0)
        rad = int(getk(el, "RoundRadius", "0") or 0) * S
        label = getstr(st, "wTextLen%d" % L) or getstr(st, "wTextLen0")
        align = int(getk(st, "FontAlign", "0") or 0)
        shown += 1
        pic = pic_of(st)
        if pic is not None and w > 0 and h > 0:
            if getk(st, "PictureStretch", "0") == "1" or pic.width > w or pic.height > h:
                pic = pic.resize((w, h), Image.LANCZOS)
            px, py = x + (w - pic.width) // 2, y + (h - pic.height) // 2
            alpha = pic.getchannel("A")
            img.paste(pic.convert("RGB"), (px, py),
                      alpha if alpha.getextrema()[1] else None)
            if label:
                put(label, x, y, w, h, sz, bold, fc, align or 2 | 64)
            continue
        if t == "10" and sub in ("2", "6"):
            if sub == "2":
                dr.rounded_rectangle([x, y, x + w, y + h],
                                     radius=min(rad, min(w, h) // 2), fill=fg)
            if label:
                put(label, x, y, w, h, sz, bold, fc, align)
        elif t == "10" and sub == "3":
            dr.ellipse([x, y, x + w, y + h], fill=fg)
        elif t == "10" and sub == "1":
            dr.line([x, y, x + w, y + h], fill=fg, width=2 * S)
        elif t == "9":
            dr.rectangle([x, y, x + w, y + h], fill=(250, 250, 250),
                         outline=(150, 150, 150))
            dr.text((x + 8 * S, y + 6 * S), "[ DO THI RANG ]",
                    font=fnt(13), fill=(110, 110, 110))
        elif t == "5":
            k = re.search(r"W(\d+)", getk(el, "ReadVar", "") or "")
            dr.text((x + 2 * S, y),
                    vals.get(k.group(1), "123.4") if k else "---",
                    font=fnt(sz), fill=fc)
        elif t in ("1", "6", "2"):
            dr.rounded_rectangle([x, y, x + w, y + h],
                                 radius=min(rad or 4 * S, min(w, h) // 2),
                                 fill=fg, outline=(150, 150, 150))
            if label:
                put(label, x, y, w, h, sz, bold, fc, align or 2)
        else:
            dr.rectangle([x, y, x + w, y + h], outline=(170, 170, 170))

    img.save(out_png)
    res = {"png": out_png, "screen": sid, "size": "%dx%d" % (W, H),
           "elements_drawn": shown, "lang": int(lang or 0), "state": int(state)}
    if hidden:
        res["elements_hidden"] = hidden
    return res


def list_elements(path, sid, limit=200):
    """Liet ke doi tuong KEM index de dung cho set_text / set_prop."""
    head, ini = decode(path)
    rows = []
    for n, (el, sts) in enumerate(elements_of(ini, sid)):
        st = sts[0] if sts else b""
        rows.append({
            "index": n,
            "type": "%s.%s" % (getk(el, "Type"), getk(el, "SubType")),
            "x": getk(el, "X"), "y": getk(el, "Y"),
            "w": getk(el, "Width"), "h": getk(el, "Height"),
            "read": getk(el, "ReadVar", "None"),
            "write": getk(el, "WriteVar", "None"),
            "visible": getk(el, "VisibleVar", "None"),
            "states": len(sts),
            "label_en": getstr(st, "wTextLen0"),
            "label_vi": getstr(st, "wTextLen1"),
            "font_color": color_hex(getk(st, "FontColor", "0") or 0),
        })
    return {"screen": sid, "total": len(rows), "elements": rows[:limit]}


# ---------------------------------------------------------------- v4: Lua
def _op_set_lua(ini, code, name="Main"):
    """Thay ma Lua cua 1 file trong project (mac dinh 'Main').

    Lua luu base64 trong XML; o 'LuaXmlFileLen' = so byte XML -> tu tinh lai.
    CHUA thu nap len HMI that - mo bang DIAScreen kiem truoc khi nap.
    """
    import base64
    lx = re.search(rb"<EXTENT>LuaXmlFileLen=(\d+)\r\n", ini)
    if not lx:
        raise DpaWriteError("File khong co khoi Lua (chi dong DOP-100/DIAScreen co).")
    a, b = lx.end(), lx.end() + int(lx.group(1))
    xml = ini[a:b]
    pat = (rb'(<file name="' + re.escape(name.encode("utf-8"))
           + rb'"[^>]*>\s*<content>)([^<]*)(</content>)')
    m = re.search(pat, xml)
    if not m:
        have = re.findall(rb'<file name="([^"]*)"', xml)
        raise DpaWriteError("Khong co file Lua '%s'. Co: %s"
                            % (name, [h.decode() for h in have]))
    old = base64.b64decode(m.group(2)).decode("utf-8", "replace")
    enc = base64.b64encode(code.replace("\r\n", "\n").encode("utf-8"))
    xml2 = xml[:m.start(2)] + enc + xml[m.end(2):]
    ini2 = (ini[:lx.start()] + b"<EXTENT>LuaXmlFileLen=%d\r\n" % len(xml2)
            + xml2 + ini[b:])
    return ini2, {"lua_file": name,
            "old_lines": old.count("\n") + 1, "new_lines": code.count("\n") + 1,
            "note": "Chua thu tren HMI that - mo bang DIAScreen, bam Compile "
                    "truoc khi nap."}


# ---------------------------------------------------------------- v4: canh bao
def _op_set_alarm(ini, no, en=None, vi=None, addr=None, enabled=None):
    """Sua 1 canh bao co san: noi dung Anh/Viet, dia chi kich hoat, bat/tat."""
    sec = [s for s in sections(ini) if s[2] == "Alarm"]
    if not sec:
        raise DpaWriteError("File khong co bang canh bao.")
    a, b, _ = sec[0]
    blk = ini[a:b]
    k = "%03d" % int(no)
    if ("\r\nAlarmVar%s=" % k).encode() not in blk:
        raise DpaWriteError("Khong co canh bao so %s" % no)
    before = {"addr": getk(blk, "AlarmVar" + k),
              "enabled": getk(blk, "AlarmEnable" + k),
              "en": getstr(blk, "wMessageLen%s-000" % k),
              "vi": getstr(blk, "wMessageLen%s-001" % k)}
    if en is not None:
        blk = setstr(blk, "wMessageLen%s-000" % k, en)
    if vi is not None:
        blk = setstr(blk, "wMessageLen%s-001" % k, vi)
    if addr is not None:
        blk = setk(blk, "AlarmVar" + k, addr)
    if enabled is not None:
        blk = setk(blk, "AlarmEnable" + k, 1 if enabled else 0)
    ini2 = ini[:a] + blk + ini[b:]
    return ini2, {"alarm": int(no), "before": before,
            "after": {"addr": addr, "enabled": enabled, "en": en, "vi": vi}}


# ---------------------------------------------------------------- v4: doi dia chi
_PROTECTED_KEY = re.compile(
    rb"(?<=\r\n)(?:w[A-Za-z]*Len[\w-]*|ColumnLen\d+|DIACloud\w*Len|TextNameLen|FTPPwdLen"
    rb"|\w*MacroLen|SubMacro\d+Len)=(\d+)\r\n")
_PROT_STR = re.compile(rb"\r\n(?:w[A-Za-z]*Len[\w-]*|ColumnLen\d+|DIACloud\w*Len|TextNameLen|FTPPwdLen)"
                       rb"=(\d+)(?=\r\n)")
_PROT_SUB = re.compile(rb"\r\nSubMacro\d+Len=(\d+)(?=\r\n)")
_PROT_MACRO = re.compile(rb"MacroLen=(\d+)(?=\r\n)")
_WORD = re.compile(rb"\w*")
_PROTECTED_LEN = re.compile(rb"(?<=\r\n)([A-Za-z_][\w-]*Len[\w-]*)=(\d+)\r\n")


def _picture_blob_range(ini):
    """Tìm nhanh vùng Picture Bank; lùi về bộ đọc chuẩn nếu bố cục khác mẫu."""
    tag = b"[Picture]\r\n"
    pos = 0
    while True:
        pos = ini.find(tag, pos)
        if pos < 0:
            break
        if pos == 0 or ini[pos - 2:pos] == b"\r\n":
            size = re.match(rb"Size=(\d+)\r\n", ini[pos + len(tag):])
            if size:
                start = pos + len(tag) + size.end()
                length = int(size.group(1))
                blob = ini[start:start + min(length, len(GZIP_MAGIC) + 12)]
                if (start + length <= len(ini)
                        and (length == 0 or blob.startswith(b"DOP-100IMAGE1.0")
                             or (length == 1 and blob == b"0"))):
                    return start, start + length
        pos += len(tag)
    try:
        import dpa_picbank
        start, length, _ = dpa_picbank.find_blob(ini)
        return start, start + length
    except Exception:
        return None


def _protected(ini):
    """Vùng byte là chuỗi/mã nhị phân, không được quét như văn bản INI."""
    rng = []
    picture = _picture_blob_range(ini)
    if picture:
        rng.append(picture)
        text_ranges = ((0, picture[0]), (picture[1], len(ini)))
    else:
        text_ranges = ((0, len(ini)),)
    # lookbehind, KHONG an '\r\n' dung truoc: hai khoa Len nam sat nhau
    # ('BeforeExecMacroLen=0' roi 'AfterExecMacroLen=176') se bi sot khoa sau.
    # Ba lượt dò, mỗi lượt BẮT ĐẦU BẰNG CHUỖI CỐ ĐỊNH để bộ máy regex nhảy cóc thay vì thử từng byte
    # (bản có (?<=\r\n) đứng đầu mất ~65 ms trên 5 MB văn bản — đo 03/10/2026). Đuôi '\r\n' để ở dạng
    # nhìn trước: hai khoá Len nằm sát nhau dùng chung một '\r\n', nuốt nó là sót khoá sau.
    for lo, hi in text_ranges:
        lo2 = max(0, lo - 2) if lo else 0
        for m in _PROT_STR.finditer(ini, lo2, hi):
            rng.append((m.end() + 2, m.end() + 2 + int(m.group(1))))
        for m in _PROT_SUB.finditer(ini, lo2, hi):
            rng.append((m.end() + 2, m.end() + 2 + int(m.group(1))))
        for m in _PROT_MACRO.finditer(ini, lo, hi):
            st = ini.rfind(b"\r\n", lo, m.start() + 8)
            if st >= 0 and _WORD.fullmatch(ini, st + 2, m.start()):
                rng.append((m.end() + 2, m.end() + 2 + int(m.group(1))))
    lx = re.search(rb"<EXTENT>LuaXmlFileLen=(\d+)\r\n", ini)
    if lx:
        rng.append((lx.end(), lx.end() + int(lx.group(1))))
    return sorted(rng)


def _norm_addr(s):
    s = str(s).strip()
    return "W" + s if s.isdigit() else s


def _addr_rule(old, new):
    """(regex, ham thay) doi 1 dia chi, giu tien to Link va bit '.n'.

    '$M37'            -> khop '$M37' dung le (khong khop '$M370').
    'W40085' / 40085  -> khop sau '@' ('{Link2}1@W40085', '{LINK2}1@W40085.3').
    '{Link2}1@W40085' -> khop ca tien to (tien to khong phan biet hoa thuong,
                         vi macro ghi '{LINK2}' o toan hang).
    """
    old, new = _norm_addr(old), _norm_addr(new)
    opre, _, oadr = old.rpartition("@")
    npre, _, nadr = new.rpartition("@")
    if npre and not opre:
        raise DpaWriteError("'%s' -> '%s': muon doi ca tien to Link thi ghi tien "
                            "to o ca dia chi cu" % (old, new))
    if oadr.startswith("$"):
        return (re.compile(r"(?<![\w$])" + re.escape(oadr) + r"(?!\d)"),
                lambda m: nadr, old)
    if opre:
        return (re.compile(r"((?i:" + re.escape(opre) + r")@)" + re.escape(oadr)
                           + r"(?!\d)"),
                lambda m: (npre + "@" if npre else m.group(1)) + nadr, old)
    return (re.compile(r"(?<=@)" + re.escape(oadr) + r"(?!\d)"),
            lambda m: nadr, old)


def _sub_all(text, rules):
    """Thay moi luat CUNG LUC (doi cheo A<->B khong bi thay 2 lan)."""
    hits = []
    for rx, fn, _ in rules:
        for m in rx.finditer(text):
            hits.append((m.start(), m.end(), fn(m)))
    if not hits:
        return text, 0
    hits.sort()
    out, last, n = [], 0, 0
    for a, b, rep in hits:
        if a < last:
            continue
        out.append(text[last:a])
        out.append(rep)
        last, n = b, n + 1
    out.append(text[last:])
    return "".join(out), n


def macro_build(lines):
    """Nguoc cua dpa_parser.macro_parse."""
    parts = [dpa.MACRO_HDR]
    for code, strs, flags in lines:
        parts.append(code)
        if strs is not None:
            for s in strs:
                parts.append(struct.pack("<I", len(s)) + s)
            parts.append(flags)
        parts.append(b"\r\n")
    return b"".join(parts)


def _rewrite_macros(ini, rules):
    """Doi dia chi trong MOI macro: cau lenh goc + toan hang, tu tinh lai do dai."""
    parts, last, hits = [], 0, []
    for mc in re.finditer(MACRO_KEY, ini):
        if mc.start() < last:
            continue
        n = int(mc.group(2))
        if n == 0:
            continue
        a, b = mc.end(), mc.end() + n
        lines = dpa.macro_parse(ini[a:b])
        new, changed = [], False
        for code, strs, flags in lines:
            if strs is None:
                new.append((code, strs, flags))
                continue
            ns = []
            for s in strs:
                t, k = _sub_all(s.decode("latin1"), rules)
                ns.append(t.encode("latin1"))
                changed = changed or k > 0
            if ns != strs:
                hits.append({"macro": mc.group(1).decode(), "offset": mc.start(),
                             "old": strs[0].decode("latin1").strip(),
                             "new": ns[0].decode("latin1").strip()})
            new.append((code, ns, flags))
        if changed:
            nb = macro_build(new)
            parts += [ini[last:mc.start()],
                      b"%s=%d\r\n" % (mc.group(1), len(nb)), nb]
            last = b
    parts.append(ini[last:])
    return b"".join(parts), hits


def _op_replace_address(ini, mapping, include_macros=True):
    """Doi dia chi hang loat: moi o '*Var*' + (mac dinh) ca trong macro."""
    import bisect
    if not mapping:
        raise DpaWriteError("mapping rong")
    rules = [_addr_rule(o, n) for o, n in mapping.items()]

    macro_hits = []
    if include_macros:
        ini, macro_hits = _rewrite_macros(ini, rules)

    prot = _protected(ini)
    starts = [r[0] for r in prot]

    def inside(pos):
        i = bisect.bisect_right(starts, pos) - 1
        return i >= 0 and prot[i][0] <= pos < prot[i][1]

    changes, parts, last = [], [], 0
    for m in re.finditer(rb"\r\n([A-Za-z_][\w-]*Var[\w-]*)=([^\r\n]*)", ini):
        if inside(m.start(2)):
            continue
        v = m.group(2).decode("latin1")
        nv, k = _sub_all(v, rules)
        if k:
            changes.append({"key": m.group(1).decode("latin1"), "old": v, "new": nv})
            parts += [ini[last:m.start(2)], nv.encode("latin1")]
            last = m.end(2)
    parts.append(ini[last:])
    by_key = {}
    for c in changes:
        k = re.sub(r"\d+$", "", c["key"])
        by_key[k] = by_key.get(k, 0) + 1
    if not changes and not macro_hits:
        raise DpaWriteError("Khong co o nao khop %s" % [r[2] for r in rules])
    return b"".join(parts), {
        "var_changed": len(changes), "by_key": by_key, "sample": changes[:40],
        "macro_lines_changed": len(macro_hits), "macro_sample": macro_hits[:40]}


def replace_address(path, mapping, out=None, dry_run=True, include_macros=True):
    """Doi dia chi hang loat. Mac dinh dry_run: chi liet ke, khong ghi."""
    head, ini = decode(path)
    ini2, res = _op_replace_address(ini, mapping, include_macros)
    res["dry_run"] = dry_run
    if not dry_run:
        if not out:
            raise DpaWriteError("Can 'out' khi dry_run=false")
        save(out, head, ini2, src=path)
        res["out"] = out
    return res


# ---------------------------------------------------------------- v4: xuat CSV
def export_csv(path, out_dir, what=("addresses", "alarms", "elements")):
    """Xuat bang ra CSV (UTF-8 co BOM - Excel mo dung tieng Viet)."""
    import csv
    import dpa_parser as dpa
    data = dpa.load(path)
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(path))[0]
    made = {}

    def dump(name, rows, cols):
        fn = os.path.join(out_dir, "%s_%s.csv" % (base, name))
        with open(fn, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(cols)
            for r in rows:
                w.writerow(["; ".join(r[c]) if isinstance(r[c], list) else r[c]
                            for c in cols])
        made[name] = {"file": fn, "rows": len(rows)}

    if "addresses" in what:
        dump("addresses", dpa.addresses(data),
             ["addr", "read_by", "write_by", "screens"])
    if "alarms" in what:
        rows = []
        for al in dpa.alarms(data):
            m = al["messages"] + ["", ""]
            rows.append({"no": al["no"], "addr": al["addr"],
                         "enabled": al["enabled"], "en": m[0], "vi": m[1]})
        dump("alarms", rows, ["no", "addr", "enabled", "en", "vi"])
    if "elements" in what:
        dump("elements", dpa.elements(data),
             ["screen_id", "screen_name", "type", "subtype", "x", "y", "w", "h",
              "read", "write", "label"])
    return {"out_dir": out_dir, "files": made}


# ================================================================ v5
# Moi thao tac ghi la ham THUAN _op_*(ini, ...) -> (ini_moi, ket_qua).
# Ham cong khai = giai nen -> _op -> kiem cau truc -> ghi. dpa_batch ghep
# nhieu _op tren bo nho roi ghi MOT lan: hong 1 buoc la khong ghi gi.

def _sec(ini, name):
    """(dau, cuoi) cua section dau tien ten 'name'."""
    for a, b, n in sections(ini):
        if n == name:
            return a, b
    raise DpaWriteError("File khong co section [%s]" % name)


def _pick(items, index):
    if not 0 <= int(index) < len(items):
        raise DpaWriteError("index %s ngoai khoang 0..%d" % (index, len(items) - 1))
    return int(index)


def used_part_ids(items):
    """Moi nPartsID dang dung tren 1 man. nPartsID la SO THU TU doi tuong trong
    man, duy nhat trong man do - kiem tren OTL-30A-2909: 1.473 doi tuong, 24/24
    man khong trung, khong cai nao =0. Chep ma giu so cu -> trung so."""
    out = set()
    for el, _ in items:
        try:
            out.add(int((getk(bytes(el), "nPartsID", "0") or "0").strip()))
        except ValueError:
            pass
    return out


def new_part_id(used):
    """So thu tu con trong nho nhat; tu ghi vao 'used' de goi lien tiep duoc."""
    n = 1
    while n in used:
        n += 1
    used.add(n)
    return n


def _rebuild_screen(ini, sid, items):
    """Ghep lai 1 man hinh tu danh sach (element, [state...]).

    GIU cac muc phu cua man nam giua [Screen] va phan tu dau tien (vd [AuxKeyElement] rong o man 1 va 30 cua
    OTL-30A v26). Ban truoc 05/10/2026 chi ghep [Screen] + phan tu nen lam mat cac muc do moi lan sua phan tu
    (PH-52 cua ho so v28). Muc phu nam XEN GIUA cac phan tu chua tung gap -> tu choi thay vi lang le bo.
    """
    a, end, bnd, i, j = screen_range(ini, sid)
    k = i + 1
    while k < j and bnd[k][2] not in ("Element", "State"):
        k += 1
    xen = [bnd[x][2] for x in range(k, j) if bnd[x][2] not in ("Element", "State")]
    if xen:
        raise DpaWriteError("Man %s co muc %s xen giua cac phan tu - _rebuild_screen chua biet giu" % (sid, xen))
    body = ini[bnd[i][0]:bnd[k - 1][1]] + b"".join(el + b"".join(st) for el, st in items)
    return ini[:bnd[i][0]] + body + ini[end:]


# ---------------------------------------------------------------- doc chi tiet
_STR_KEY = re.compile(r"w[A-Za-z]*Len[\w-]*|ColumnLen\d+|TextNameLen")


def block_kv(blk):
    """Moi khoa=gia tri cua 1 khoi, chuoi UTF-16 giai san, macro chi ghi so byte."""
    out, i = {}, blk.find(b"\r\n") + 2
    while 0 < i < len(blk):
        j = blk.find(b"\r\n", i)
        j = len(blk) if j < 0 else j
        k, _, v = blk[i:j].partition(b"=")
        key, val = k.decode("latin1"), v.decode("latin1")
        i = j + 2
        if _STR_KEY.fullmatch(key) and val.isdigit():
            out[key] = blk[i:i + int(val)].decode("utf-16le", "replace").rstrip("\x00")
            i += int(val) + 2
        elif MACRO_NAME.fullmatch(key.encode("latin1")) and val.isdigit():
            out[key] = int(val)
            i += int(val)
        elif key:
            out.setdefault(key, val)
    return out


def element_detail(path, sid, index):
    """Toan bo khoa cua 1 doi tuong + tung khoi State - de biet ten khoa ma sua."""
    head, ini = decode(path)
    items = elements_of(ini, sid)
    el, sts = items[_pick(items, index)]
    return {"screen": sid, "index": int(index), "element": block_kv(el),
            "states": [block_kv(s) for s in sts]}


_SCREEN_KEYS = re.compile(
    rb"(?<=\r\n)(GoToScreenID|KeypadScreenID|PwdKeypadScreenID|BaseScreenID|"
    rb"DefaultScreen|AlarmScreenID\d+|\w*TemplateScreenID|G[A-Z]KPScreenID|"
    rb"MotionScreenID|GotoSaveScrID)=(\d+)(?=\r\n)")


def _screen_refs(ini, sid):
    sid = str(sid)
    starts = [(a, getk(ini[a:b], "ID")) for a, b, n in sections(ini) if n == "Screen"]

    def owner(pos):
        cur = None
        for a, s in starts:
            if a <= pos:
                cur = s
        return cur

    refs = []
    for m in _SCREEN_KEYS.finditer(ini):
        if m.group(2).decode() == sid:
            refs.append({"key": m.group(1).decode(), "in_screen": owner(m.start())})
    for mc in re.finditer(MACRO_KEY, ini):
        n = int(mc.group(2))
        if not n:
            continue
        try:
            lines = dpa.macro_parse(ini[mc.end():mc.end() + n])
        except dpa.DpaError:
            continue
        for _, strs, _ in lines:
            if strs and b"SCREEN" in strs[0].upper() and \
                    any(s.strip() == sid.encode() for s in strs[1:]):
                refs.append({"key": "macro " + mc.group(1).decode(),
                             "line": strs[0].decode("latin1").strip(),
                             "in_screen": owner(mc.start())})
    return refs


def screen_refs(path, sid):
    head, ini = decode(path)
    refs = _screen_refs(ini, sid)
    return {"screen": str(sid), "count": len(refs), "refs": refs}


# ---------------------------------------------------------------- doi tuong
def _op_set_state(ini, sid, index, props, state=None):
    """Dat khoa trong khoi [State] (mau, co chu, nen...). state=None: moi trang thai."""
    items = elements_of(ini, sid)
    n = _pick(items, index)
    el, sts = items[n]
    if not sts:
        raise DpaWriteError("Doi tuong nay khong co khoi State")
    targets = range(len(sts)) if state is None else [int(state)]
    before, new = {}, list(sts)
    for k in targets:
        if not 0 <= k < len(sts):
            raise DpaWriteError("state %s ngoai khoang 0..%d" % (k, len(sts) - 1))
        st = bytes(sts[k])
        before[k] = {p: getk(st, p) for p in props}
        for p, v in props.items():
            st = setk(st, p, color(v) if p.lower().endswith("color") else v)
        new[k] = st
    items[n] = (el, new)
    return _rebuild_screen(ini, sid, items), {
        "screen": sid, "index": n, "states": list(targets), "before": before,
        "after": props}


def _op_copy_element(ini, sid, index, to_screen=None, x=None, y=None, dx=0, dy=0,
                     props=None):
    """Chep 1 doi tuong (du moi State) sang cho moi / man khac - cach THEM doi
    tuong an toan nhat, vi giu nguyen cau truc DOPSoft da sinh."""
    items = elements_of(ini, sid)
    el, sts = items[_pick(items, index)]
    el = bytes(el)
    nx = int(x) if x is not None else int(getk(el, "X", "0") or 0) + int(dx)
    ny = int(y) if y is not None else int(getk(el, "Y", "0") or 0) + int(dy)
    el = setk(setk(el, "X", nx), "Y", ny)
    if getk(el, "GroupID", "0") not in ("", "0"):
        el = setk(el, "GroupID", 0)          # khong keo theo nhom cu
    for p, v in (props or {}).items():
        el = setk(el, p, color(v) if p.lower().endswith("color") else v)
    tgt = str(to_screen if to_screen is not None else sid)
    dst = elements_of(ini, tgt)
    el = setk(el, "nPartsID", new_part_id(used_part_ids(dst)))
    dst.append((el, [bytes(s) for s in sts]))
    return _rebuild_screen(ini, tgt, dst), {
        "from": {"screen": sid, "index": int(index)},
        "to": {"screen": tgt, "index": len(dst) - 1}, "x": nx, "y": ny}


def _op_delete_element(ini, sid, index):
    items = elements_of(ini, sid)
    n = _pick(items, index)
    el, sts = items.pop(n)
    return _rebuild_screen(ini, sid, items), {
        "screen": sid, "deleted_index": n, "type": getk(el, "Type"),
        "read": getk(el, "ReadVar"), "write": getk(el, "WriteVar"),
        "note": "Index cac doi tuong phia sau lui 1."}


# ---------------------------------------------------------------- man hinh
def _op_delete_screen(ini, sid, force=False):
    """Xoa 1 man hinh + moi doi tuong cua no. Tu choi neu con cho tro toi."""
    app = ini[slice(*_sec(ini, "Application"))]
    if getk(app, "DefaultScreen") == str(sid):
        raise DpaWriteError("Man %s la man khoi dong (DefaultScreen) - khong xoa." % sid)
    refs = [r for r in _screen_refs(ini, sid) if r.get("in_screen") != str(sid)]
    if refs and not force:
        raise DpaWriteError("Con %d cho tro toi man %s (vd %s). Sua truoc, hoac "
                            "force=true." % (len(refs), sid, refs[:3]))
    a, end, bnd, i, j = screen_range(ini, sid)
    n_el = len(elements_of(ini, sid))
    return ini[:a] + ini[end:], {"deleted_screen": str(sid), "elements": n_el,
                                 "dangling_refs": refs}


def _op_set_screen(ini, sid, name_en=None, name_vi=None, bg=None):
    a, end, bnd, i, j = screen_range(ini, sid)
    scr = ini[bnd[i][0]:bnd[i][1]]
    before = {"name": getstr(scr, "wTextLen"), "bg": color_hex(getk(scr, "BgColor", "0") or 0)}
    if name_en is not None:
        scr = setstr(scr, "wTextLen", name_en)
        scr = setstr(scr, "wScreenDESCTextLen000", name_en)
    if name_vi is not None:
        scr = setstr(scr, "wScreenDESCTextLen001", name_vi)
    if bg is not None:
        scr = setk(scr, "BgColor", color(bg))
    return ini[:bnd[i][0]] + scr + ini[bnd[i][1]:], {
        "screen": sid, "before": before,
        "after": {"name_en": name_en, "name_vi": name_vi, "bg": bg}}


# ---------------------------------------------------------------- cau hinh
_COMM = {"baud": "baud", "parity": "parity", "databits": "databits",
         "stopbits": "stopbits", "hmi_station": "HMIStationNr",
         "plc_station": "DefPLCStationNr", "timeout_ms": "CommTimeout",
         "retry": "CommRetry", "delay_ms": "CommDelayTime"}
_BAUDS = {1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200, 187500}


def _op_set_comm(ini, link=0, **kw):
    """Cau hinh COM cua 1 lien ket (link 0 = Link2 o file OTL)."""
    a, b = _sec(ini, "Application")
    app = ini[a:b]
    before, after = {}, {}
    for k, v in kw.items():
        if v is None:
            continue
        if k not in _COMM:
            raise DpaWriteError("Khong ho tro '%s'. Co: %s" % (k, ", ".join(_COMM)))
        v = int(v)
        if k == "baud" and v not in _BAUDS:
            raise DpaWriteError("baud %s la. Chon: %s" % (v, sorted(_BAUDS)))
        if k == "databits" and v not in (7, 8) or k == "stopbits" and v not in (1, 2) \
                or k == "parity" and v not in (0, 1, 2):
            raise DpaWriteError("%s=%s khong hop le" % (k, v))
        key = "%s%d" % (_COMM[k], int(link))
        if ("\r\n%s=" % key).encode() not in app:
            raise DpaWriteError("Khong co khoa %s (sai link?)" % key)
        before[k] = getk(app, key)
        app = setk(app, key, v)
        after[k] = v
    if not after:
        raise DpaWriteError("Khong co gia tri nao de dat")
    return ini[:a] + app + ini[b:], {
        "link": int(link), "before": before, "after": after,
        "note": "parity: 0/1/2 theo ma DIAScreen (file OTL: 0 = None). Doi COM "
                "HMI thi phai doi khop phia STM32/PLC."}


_NET = {  # dich vu -> (section, khoa bat, khoa cong, khoa mat khau)
    "vnc": ("VNCCtrl", "VNCEnable", "VNCPort", "VNCPWD"),
    "remote": ("RemoteCtrl", "RemoEnable", "RemoPort", "RemoPWD"),
    "web": ("WEB_OUTPUT", "Enable", None, "Password"),
    "lua_debug": ("LuaData", None, "DebugHMIPort", "DebugHMIPassword"),
    "ftp": ("FTP", "ActiveFTPServer", "FTPServerPort", None),
}


def _op_set_network(ini, service, enabled=None, port=None, password=None):
    """Bat/tat dich vu mang, doi cong, doi mat khau (4-8 ky tu chu/so)."""
    if service not in _NET:
        raise DpaWriteError("service phai la: %s" % ", ".join(_NET))
    sec, k_en, k_port, k_pwd = _NET[service]
    a, b = _sec(ini, sec)
    blk = ini[a:b]
    done = {}
    if enabled is not None:
        if not k_en:
            raise DpaWriteError("%s khong co cong tac bat/tat" % service)
        blk = setk(blk, k_en, 1 if enabled else 0)
        done["enabled"] = bool(enabled)
    if port is not None:
        if not k_port or not 1 <= int(port) <= 65535:
            raise DpaWriteError("cong khong hop le cho %s" % service)
        blk = setk(blk, k_port, int(port))
        done["port"] = int(port)
    if password is not None:
        if not k_pwd:
            raise DpaWriteError("%s: mat khau ma hoa rieng, chua ho tro doi" % service)
        if not re.fullmatch(r"[0-9A-Za-z]{4,8}", str(password)):
            raise DpaWriteError("Mat khau 4-8 ky tu chu/so (gioi han an toan cua HMI)")
        blk = setk(blk, k_pwd, password)
        done["password_changed"] = True
    if not done:
        raise DpaWriteError("Khong co gi de doi")
    return ini[:a] + blk + ini[b:], {"service": service, "changed": done}


def _op_set_history(ini, no=1, read_var=None, words=None, sample_cycle=None,
                    samples=None, columns=None):
    """Sua bo dem History. columns: {so_cot: ten} - chi khi project co 1 bo dem."""
    a, b = _sec(ini, "History")
    blk = ini[a:b]
    k = "%02d" % int(no)
    if ("\r\nReadVar%s=" % k).encode() not in blk:
        raise DpaWriteError("Khong co bo dem History so %s" % no)
    done = {}
    for key, v in (("ReadVar", read_var), ("ReadMemLen", words),
                   ("SampleCycle", sample_cycle), ("SampleNumber", samples)):
        if v is not None:
            done[key] = {"before": getk(blk, key + k), "after": v}
            blk = setk(blk, key + k, v)
    if columns:
        if getk(blk, "HistoryCount") != "1":
            raise DpaWriteError("Nhieu bo dem - chua xac dinh duoc cot thuoc bo nao")
        for c, name in columns.items():
            key = "ColumnLen%02d" % int(c)
            done[key] = {"before": getstr(blk, key), "after": name}
            blk = setstr(blk, key, name)
    if not done:
        raise DpaWriteError("Khong co gi de doi")
    return ini[:a] + blk + ini[b:], {"history": int(no), "changed": done}


def _op_set_recipe(ini, group, values):
    """Ghi gia tri 1 nhom cong thuc (so nhom tinh tu 1). values: [word...]."""
    a, b = _sec(ini, "Recipe")
    blk = ini[a:b]
    m = re.search(rb"RcpLen=(\d+)\r\nRcpGroup=(\d+)\r\n", blk)
    if not m:
        raise DpaWriteError("Khong thay khoi du lieu cong thuc")
    L, G = int(m.group(1)), int(m.group(2))
    g = int(group)
    if not 1 <= g <= G:
        raise DpaWriteError("group 1..%d" % G)
    if not values or len(values) > L:
        raise DpaWriteError("Moi nhom toi da %d word" % L)
    off = m.end() + (g - 1) * L * 2
    old = list(struct.unpack("<%dH" % len(values), blk[off:off + 2 * len(values)]))
    new = struct.pack("<%dH" % len(values), *[int(v) & 0xFFFF for v in values])
    blk = blk[:off] + new + blk[off + len(new):]
    return ini[:a] + blk + ini[b:], {"group": g, "before": old, "after": list(values)}


# ---------------------------------------------------------------- cong khai
OPS = {
    "clone_screen": _op_clone_screen, "restyle_screen": _op_restyle_screen,
    "set_text": _op_set_text, "set_prop": _op_set_prop, "set_state": _op_set_state,
    "copy_element": _op_copy_element, "delete_element": _op_delete_element,
    "delete_screen": _op_delete_screen, "set_screen": _op_set_screen,
    "set_lua": _op_set_lua, "set_alarm": _op_set_alarm,
    "replace_address": _op_replace_address, "set_comm": _op_set_comm,
    "set_network": _op_set_network, "set_history": _op_set_history,
    "set_recipe": _op_set_recipe,
}


def apply(path, out, op, **kw):
    """Chay 1 thao tac ghi: giai nen -> thao tac -> kiem -> ghi file moi."""
    if op not in OPS:
        raise DpaWriteError("Khong co thao tac '%s'. Co: %s" % (op, ", ".join(OPS)))
    head, ini = decode(path)
    ini2, res = OPS[op](ini, **kw)
    save(out, head, ini2, src=path)
    res["out"] = out
    if LAST_SAVE["loi_co_san"]:
        res["loi_co_san_trong_nguon"] = LAST_SAVE["loi_co_san"][:5]
    return res


def batch(path, steps, out):
    """Nhieu thao tac tren bo nho, ghi MOT lan. Hong 1 buoc -> khong ghi gi.

    steps: [{"op": "set_text", "sid": "2", "index": 3, "vi": "..."}, ...]
    """
    if not steps:
        raise DpaWriteError("steps rong")
    head, ini = decode(path)
    results = []
    for n, st in enumerate(steps):
        st = dict(st)
        op = st.pop("op", None)
        if "screen_id" in st:                 # cung ten tham so voi cong cu MCP
            st["sid"] = st.pop("screen_id")
        if op not in OPS:
            raise DpaWriteError("Buoc %d: khong co thao tac '%s'" % (n, op))
        try:
            ini, res = OPS[op](ini, **st)
        except TypeError as e:
            raise DpaWriteError("Buoc %d (%s): sai tham so - %s" % (n, op, e))
        except DpaWriteError as e:
            raise DpaWriteError("Buoc %d (%s): %s - KHONG ghi gi" % (n, op, e))
        results.append({"step": n, "op": op, "result": res})
    save(out, head, ini, src=path)
    return {"out": out, "steps": len(results), "results": results}


# ten cu giu nguyen cho ai goi thang thu vien
def clone_screen(path, sid, new_id, out, name_en=None, name_vi=None, bg=None):
    return apply(path, out, "clone_screen", sid=sid, new_id=new_id,
                 name_en=name_en, name_vi=name_vi, bg=bg)


def restyle_screen(path, sid, out, theme="industrial-light", radius=14,
                   accent_regs=None):
    return apply(path, out, "restyle_screen", sid=sid, theme=theme, radius=radius,
                 accent_regs=accent_regs)


def set_text(path, sid, index, out, en=None, vi=None, state=None):
    return apply(path, out, "set_text", sid=sid, index=index, en=en, vi=vi, state=state)


def set_prop(path, sid, index, props, out):
    return apply(path, out, "set_prop", sid=sid, index=index, props=props)


def set_lua(path, code, out, name="Main"):
    return apply(path, out, "set_lua", code=code, name=name)


def set_alarm(path, no, out, en=None, vi=None, addr=None, enabled=None):
    return apply(path, out, "set_alarm", no=no, en=en, vi=vi, addr=addr,
                 enabled=enabled)
