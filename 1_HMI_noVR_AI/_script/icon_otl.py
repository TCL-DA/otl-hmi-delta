# -*- coding: utf-8 -*-
"""Z23 (10/10/2026) — đọc BỘ ICON RIÊNG CỦA OTL (SVG chủ máy vẽ, F:\\Kho-anh\\04_Icon-HMI\\…\\icon-otl) để dựng mặt nút HMI.
Chủ máy: "tham khảo từ các icon của tôi á (SVG file, các icon cũ như charge, drop …) để có chất riêng".
File xuất từ Illustrator khai màu bằng <style> .cls-n {…}; bộ vẽ SVG của PyMuPDF bỏ qua CSS -> mọi hình tô đen. Ở đây:
  1) nhúng luật CSS theo class thành thuộc tính (fill, stroke, stroke-width…) của từng phần tử, bỏ khối <style>;
  2) đổi MỌI màu tô / nét (trừ 'none') thành một màu đích -> icon một màu, đúng bảng màu của giao diện;
  3) vẽ ở 4× rồi trả ảnh RGBA đã cắt sát nét, co về chiều cao mong muốn (giữ tỉ lệ).
Kho ảnh là bản gốc: chỉ ĐỌC, không ghi đè (quy tắc F:\\Kho-anh\\AGENTS.md)."""
import io
import re

import fitz
from PIL import Image

KHO = 'F:/Kho-anh/04_Icon-HMI/OTL-06ALS-CMS-Cacao_20261003/assets/icon-otl'


def _luat_css(svg):
    luat = {}
    for khoi in re.findall(r'<style[^>]*>(.*?)</style>', svg, re.S):
        for chon, than in re.findall(r'([^{}]+)\{([^{}]*)\}', khoi):
            tc = {}
            for dong in than.split(';'):
                if ':' in dong:
                    k_, v = dong.split(':', 1)
                    tc[k_.strip()] = v.strip()
            for c in chon.split(','):
                c = c.strip()
                if c.startswith('.'):
                    luat.setdefault(c[1:], {}).update(tc)
    return luat


def svg_mot_mau(ten, mau_hex):
    """Văn bản SVG đã nhúng CSS + đổi mọi màu thành mau_hex."""
    svg = open('%s/%s.svg' % (KHO, ten), encoding='utf-8').read()
    luat = _luat_css(svg)

    def thay(m):
        the_mo, cls = m.group(1), m.group(2)
        tc = {}
        for c in cls.split():
            tc.update(luat.get(c, {}))
        thuoc = ''.join(' %s="%s"' % (k_, v) for k_, v in tc.items())
        return '%s%s' % (the_mo, thuoc)
    svg = re.sub(r'<style[^>]*>.*?</style>', '', svg, flags=re.S)
    svg = re.sub(r'(<[a-zA-Z]+\b[^>]*?)\s+class="([^"]+)"', thay, svg)
    svg = re.sub(r'((?:fill|stroke)\s*=\s*")(?!none)[^"]+(")', lambda m: m.group(1) + mau_hex + m.group(2), svg)
    svg = re.sub(r'((?:fill|stroke)\s*:\s*)(?!none)[#\w]+', lambda m: m.group(1) + mau_hex, svg)
    return svg


def anh(ten, mau_hex, cao_px, S=4, rong_toi_da=None):
    """Ảnh RGBA (kích thước thật × S) của icon ten, một màu, cắt sát nét, cao cao_px (× S)."""
    svg = svg_mot_mau(ten, mau_hex)
    doc = fitz.open(stream=svg.encode('utf-8'), filetype='svg')
    pg = doc[0]
    z = 8 * cao_px * S / max(1.0, pg.rect.height)
    pix = pg.get_pixmap(matrix=fitz.Matrix(z, z), alpha=True)
    im = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGBA')
    doc.close()
    hop = im.getchannel('A').getbbox()
    if hop:
        im = im.crop(hop)
    tl = cao_px * S / float(im.height)
    if rong_toi_da and im.width * tl > rong_toi_da * S:
        tl = rong_toi_da * S / float(im.width)
    return im.resize((max(1, int(round(im.width * tl))), max(1, int(round(im.height * tl)))), Image.LANCZOS)
