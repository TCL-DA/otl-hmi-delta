# -*- coding: utf-8 -*-
"""Z59 (14/10/2026, chủ máy: "dùng illustrator thiết kế nâng cấp bootlogo xịn xò đẹp đẽ hơn" — "bạn tự làm đi") — ảnh khởi động.
Delta KHÔNG lưu boot logo theo tên ảnh: [..] EnableCustomerLogo=1 · CustomerLogoSize=<n> rồi NGAY SAU là một ảnh BMP DIB thô
(BITMAPINFOHEADER 40 byte, rộng 1024, cao 599, 24 bit BGR, dòng từ DƯỚI lên, mỗi dòng 3072 byte) — đo ZOOM92: 40 + 1024 × 599 × 3 =
1 840 168 = CustomerLogoSize. Bước này thay khối DIB bằng ảnh thiết kế mới (Illustrator, kho ảnh) CÙNG kích thước, giữ nguyên
mọi byte khác. Ảnh nguồn 1024 × 600 -> bỏ 1 dòng dưới cùng (chân trang cách đáy 40 px, không mất gì)."""
import struct

from PIL import Image

ANH = 'F:/Kho-anh/99_Xuat-Photoshop/261014_bootlogo-hmi/bootlogo-hmi_1024x600.png'
KHOA = b'\r\nCustomerLogoSize='


def dib(anh, w, h):
    im = Image.open(anh).convert('RGB')
    if im.width != w or im.height < h:
        raise ValueError('Z59: ảnh %dx%d, cần rộng %d cao >= %d' % (im.width, im.height, w, h))
    im = im.crop((0, 0, w, h))
    b, g, r = im.split()[2], im.split()[1], im.split()[0]
    hang = w * 3
    dem = (4 - hang % 4) % 4
    du = Image.merge('RGB', (b, g, r)).transpose(Image.FLIP_TOP_BOTTOM).tobytes()
    than = b''.join(du[y * hang:(y + 1) * hang] + b'\x00' * dem for y in range(h))
    dau = struct.pack('<IiiHHIIiiII', 40, w, h, 1, 24, 0, len(than), 0, 0, 0, 0)
    return dau + than


def dung(kit, anh=ANH):
    kit.flush()
    ini = bytes(kit.ini)
    i = ini.find(KHOA)
    if i < 0 or ini.rfind(b'EnableCustomerLogo=1', 0, i) < 0:
        raise ValueError('Z59: không thấy EnableCustomerLogo=1 / CustomerLogoSize')
    j = ini.find(b'\r\n', i + len(KHOA))
    n = int(ini[i + len(KHOA):j])
    a = j + 2
    dau = struct.unpack('<IiiHHIIiiII', ini[a:a + 40])
    if dau[0] != 40 or dau[4] != 24 or dau[5] != 0 or 40 + dau[6] != n:
        raise ValueError('Z59: khối logo không phải DIB 24 bit như đã đo (%r, n=%d)' % (dau, n))
    moi = dib(anh, dau[1], dau[2])
    if len(moi) != n:
        raise ValueError('Z59: DIB mới %d byte khác %d' % (len(moi), n))
    if ini[a:a + n] == moi:
        return 'da co'
    kq = ini[:a] + moi + ini[a + n:]
    kit.ini = bytearray(kq) if isinstance(kit.ini, bytearray) else kq
    kit.flush()
    return '%dx%d %d byte' % (dau[1], dau[2], n)
