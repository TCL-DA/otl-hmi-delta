"""Bank anh cua project .dpa - doc, them anh, xuat ra PNG.

Nguon goc phan giai ma: repo SangTDH-HT/DIA_MCP_Sever (dpa/picbank.py), da
kiem lai tren OTL-30A-2909.dpa: bank 94 anh, doc het dung 3.938.591 byte.

Cau truc: section [Picture], khoa 'Size=<so byte>' roi den khoi nhi phan:

    'DOP-100IMAGE1.0'                15 byte nhan dang
    lap lai:  uint32 do_dai          so byte theo sau cua anh nay
              BITMAPINFOHEADER 40B   32 bit/diem, khong nen
              diem anh               BGRA, dong duoi len tren

Bank KHONG luu ten. Doi tuong tro vao anh bang 'Picture Name' = <ten app> +
so thu tu (1-based) trong bank, va 'PIB Name' = bank nao ('PicBank01' la bank
rieng cua project; '$Modern*.pib' la thu vien san cua Delta).

Do rong so thu tu KHAC NHAU tung project (OTL-30 dung 3 chu so:
'HMI-OTL-ROASTER094') nen luon suy tu ten dang co trong file, dung ghi cung.
"""

import os
import re
import struct

MAGIC = b"DOP-100IMAGE1.0"
BIH = 40                      # BITMAPINFOHEADER
SIZE_KEY = re.compile(rb"(?<=\r\n)Size=(\d+)\r\n")


class PicError(Exception):
    pass


# ------------------------------------------------------------------ giai ma
def parse(blob):
    """[(index_1based, rong, cao, record)] - record la ban goc co tien to do dai."""
    if not blob.startswith(MAGIC):
        if not blob or blob == b"0":
            return []
        raise PicError("khoi nay khong phai bank anh DOP-100")
    out, pos = [], len(MAGIC)
    while pos + 4 <= len(blob):
        n = struct.unpack_from("<I", blob, pos)[0]
        if n == 0 or pos + 4 + n > len(blob):
            break
        _, w, h = struct.unpack_from("<Iii", blob, pos + 4)
        out.append((len(out) + 1, w, abs(h), blob[pos:pos + 4 + n]))
        pos += 4 + n
    return out


def build(records):
    return MAGIC + b"".join(records)


def encode(path, background=None):
    """Anh -> 1 record: DIB 32 bit BGRA, dong duoi len tren.

    Man hinh Delta KHONG tron alpha, nen PNG trong suot phai be len mot mau nen
    (background = (R, G, B) cua cho no se nam). De None thi giu nguyen alpha.
    """
    from PIL import Image
    img = Image.open(path).convert("RGBA")
    if background is not None:
        flat = Image.new("RGBA", img.size, (tuple(background)[0], tuple(background)[1],
                                            tuple(background)[2], 255))
        flat.alpha_composite(img)
        img = flat
    w, h = img.size
    rows = img.tobytes("raw", "BGRA")
    stride = w * 4
    px = b"".join(rows[y * stride:(y + 1) * stride] for y in range(h - 1, -1, -1))
    hdr = struct.pack("<IiiHHIIiiII", BIH, w, h, 1, 32, 0, len(px), 0, 0, 0, 0)
    body = hdr + px
    return struct.pack("<I", len(body)) + body


def to_image(record):
    """1 record bank -> anh PIL RGBA (da lat lai dung chieu)."""
    from PIL import Image
    _, w, h = struct.unpack_from("<Iii", record, 4)
    top_down = h < 0
    h = abs(h)
    bpp = struct.unpack_from("<H", record, 4 + 14)[0]
    if bpp != 32:
        raise PicError("chi doc duoc anh 32 bit, anh nay %d bit" % bpp)
    px = record[4 + BIH:]
    stride = w * 4
    rows = [px[y * stride:(y + 1) * stride] for y in range(h)]
    if not top_down:
        rows.reverse()
    return Image.frombytes("RGBA", (w, h), b"".join(rows), "raw", "BGRA")


def to_png(record, out_path):
    """1 record bank -> file PNG."""
    img = to_image(record)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    img.save(out_path)
    return {"file": out_path, "w": img.width, "h": img.height}


def bank_map(ini):
    """{ten anh: record} cho bank rieng cua project - de renderer tra nhanh."""
    pre = app_name(ini)
    w = name_width(ini, pre)          # do MOT lan cho ca bank
    return {"%s%0*d" % (pre, w, i): r for i, _, _, r in read(ini)}


# ------------------------------------------------------- SVG -> PNG (Lucide)
def svg_png(svg_path, png_path, size=48, color="#FFFFFF"):
    """Ve 1 icon SVG thanh PNG vuong. Lucide la net vien nen doi mau bang
    'stroke' trong chinh file SVG truoc khi rasterise."""
    import fitz                      # pymupdf
    src = open(svg_path, encoding="utf-8").read()
    src = re.sub(r'stroke="[^"]*"', 'stroke="%s"' % color, src, count=1)
    if 'stroke=' not in src:
        src = src.replace("<svg", '<svg stroke="%s"' % color, 1)
    tmp = png_path + ".svg"
    open(tmp, "w", encoding="utf-8").write(src)
    try:
        doc = fitz.open(tmp)
        page = doc[0]
        zoom = size / max(page.rect.width, page.rect.height)
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=True)
        os.makedirs(os.path.dirname(os.path.abspath(png_path)), exist_ok=True)
        pix.save(png_path)
        doc.close()
    finally:
        os.remove(tmp)
    return png_path


# ------------------------------------------------- doc/ghi trong khoi ini
def find_blob(ini):
    """(offset_dau_khoi, so_byte) cua bank anh trong ini."""
    a, b = _picture_section(ini)
    m = SIZE_KEY.search(ini, a, b)
    if not m:
        raise PicError("section [Picture] khong co khoa Size")
    return m.end(), int(m.group(1)), m.start()


_NEXT_SEC = re.compile(rb"(?<=\r\n)\[[A-Za-z]")


def _picture_section(ini):
    m = re.search(rb"(?<=\r\n)\[Picture\]\r\n", ini)
    if not m:
        raise PicError("file khong co section [Picture]")
    # quet thang tu m.end(): cat 'ini[m.end():]' la chep ca duoi file 4 MB
    nxt = _NEXT_SEC.search(ini, m.end())
    return m.start(), (nxt.start() if nxt else len(ini))


def read(ini):
    a, n, _ = find_blob(ini)
    return parse(ini[a:a + n])


def replace(ini, blob):
    """Ghi bank moi + cap nhat khoa Size cho khop."""
    a, n, key_at = find_blob(ini)
    head = b"Size=%d\r\n" % len(blob)
    return ini[:key_at] + head + blob + ini[a + n:]


def app_name(ini):
    m = re.search(rb"\[Application\].{0,200000}?\r\nName=([^\r\n]*)", ini, re.S)
    return m.group(1).decode("latin1") if m else "NewHMI"


def name_width(ini, prefix):
    """Do rong so thu tu trong 'Picture Name' dang co (mac dinh 3)."""
    rx = re.compile(re.escape(prefix.encode("latin1")) + rb"(\d+)(?=\r\n)")
    widths = {len(m.group(1)) for m in rx.finditer(ini)}
    return min(widths) if widths else 3


def pic_name(ini, index, prefix=None, width=None):
    """So thu tu trong bank -> gia tri cho khoa 'Picture Name'.

    width: dua san be rong da do de khoi quet lai ca file (goi nhieu lan 1 vong).
    """
    prefix = prefix or app_name(ini)
    return "%s%0*d" % (prefix, width or name_width(ini, prefix), index)
