"""Giải mã HMI.IMG (bản biên dịch DIAScreen 1.8) — ảnh THẬT panel sẽ hiện, không cần chụp màn.

Định dạng (đo 02/10/2026): chuỗi khối nối nhau, mỗi khối
    'Z' + loại (1 byte) + u32 kích thước gốc + u32 kích thước nén + zlib(nén)
  loại 'S' = ảnh BMP màn khởi động (RGB565)
  loại 'A' = ảnh/biểu tượng trong kho ảnh
  loại 'T' = ẢNH CHỮ: chữ tĩnh (UseBMPText=1) DIAScreen render sẵn bằng font Windows lúc biên dịch,
             BMP 1 bit (mặt nạ), runtime tô bằng FontColor. Phần tử trỏ tới bằng TextOffset0/1
             (= vị trí byte của khối trong HMI.IMG; 0 = không có chữ).
  cuối file: 'CM' + 16 byte (kiểm tra)
"""
from __future__ import annotations

import io
import struct
import zlib
from functools import lru_cache


@lru_cache(maxsize=8)
def chunks(path: str):
    b = open(path, "rb").read()
    out = {}
    o = 0
    while o < len(b) - 10 and b[o:o + 1] == b"Z":
        kind = chr(b[o + 1])
        raw, comp = struct.unpack_from("<II", b, o + 2)
        out[o] = (kind, raw, comp)
        o += 10 + comp
    return b, out


def blob(path: str, offset: int) -> bytes:
    b, ch = chunks(path)
    if offset not in ch:
        raise KeyError("không có khối ảnh tại %d" % offset)
    kind, raw, comp = ch[offset]
    return zlib.decompress(b[offset + 10:offset + 10 + comp])


def image(path: str, offset: int):
    """PIL Image của khối (chữ 1 bit -> chế độ '1'; mực = 1)."""
    from PIL import Image
    data = blob(path, offset)
    if data[:2] == b"BM":
        return Image.open(io.BytesIO(data))
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return Image.open(io.BytesIO(data))
    raise ValueError("khối %d không phải BMP/PNG (%s)" % (offset, data[:8].hex()))


def text_mask(path: str, offset: int):
    """(rộng, cao, bbox mực trong ảnh (x0,y0,x1,y1) hoặc None, ảnh mặt nạ 'L' 255=mực).

    BMP 1 bit của DIAScreen: bảng màu 2 ô; ô nào là mực thì xác định theo số điểm (mực ít hơn nền).
    """
    from PIL import Image
    im = image(path, offset)
    g = im.convert("L")
    w, h = g.size
    hist = g.histogram()
    dark = sum(hist[:128])
    light = sum(hist[128:])
    # mực = phía ít điểm hơn (chữ thưa hơn nền); trùng nhau thì lấy tối = mực
    ink_is_dark = dark <= light
    mask = g.point(lambda v: 255 if ((v < 128) == ink_is_dark) else 0)
    return w, h, mask.getbbox(), mask
