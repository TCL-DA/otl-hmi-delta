"""Phân tích CHÍNH XÁC TỚI ĐIỂM ẢNH trên bản biên dịch (HMI.cin + HMI.IMG) — không chụp màn.

Giống Illustrator MCP hỏi thẳng cây đối tượng: ở đây hỏi thẳng dữ liệu runtime panel vẽ ra.

* Chữ tĩnh (UseBMPText=1) là ảnh 1 bit DIAScreen render sẵn trong HMI.IMG — lấy đúng mặt nạ mực.
* Luật đặt ảnh chữ vào khung (hiệu chuẩn 02/10/2026 trên HMIApp thật, 113/115 phần tử khớp
  TỪNG ĐIỂM ẢNH, 2 phần tử lệch 1 điểm dọc):
    căn trái  (FontAlign&1): dx = 0                         ; dy = ceil((H-bh)/2)
    căn giữa  (FontAlign&2): dx = floor((W-bw)/2 + 0.5) + 1 ; dy = floor((H-bh)/2)
    căn phải  (FontAlign&4): dx = W - bw                    ; dy = ceil((H-bh)/2)
  (bw, bh = kích thước ẢNH chữ, đã gồm lề; mực nằm trong ảnh theo bbox)
* Màn phụ: gốc = (SubScreenX, SubScreenY), hoặc căn giữa màn 1024x600 khi CenterSubScreen=1.

    from dpa_exact import Build
    b = Build(r"F:\\...\\emu\\builds\\OTL-30A-AI-1002-v23")
    rep = b.lint()            # dict: tóm tắt + danh sách lỗi có toạ độ
"""
from __future__ import annotations

import math
import os
import re
from functools import lru_cache

import dpa_cin as C
import dpa_img as I

PANEL_W, PANEL_H = 1024, 600
INTERACTIVE = {"1", "5", "6", "7", "12", "17"}   # Type: nút, nhập/hiển thị số, ô nhập, ...
BACKGROUND = {("10", "2"), ("10", "1"), ("10", "3"), ("10", "4"), ("10", "5"), ("9", "1"), ("9", "2")}


def _argb(v):
    v = int(v or 0) & 0xFFFFFFFF
    return ((v >> 16) & 255, (v >> 8) & 255, v & 255)


def _lum(c):
    def ch(x):
        x /= 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = c
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = _lum(a), _lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def place(align: int, W: int, H: int, bw: int, bh: int):
    """Gốc ảnh chữ trong khung phần tử (dx, dy) theo luật runtime đã hiệu chuẩn."""
    if align & 2:
        return math.floor((W - bw) / 2 + 0.5) + 1, math.floor((H - bh) / 2)
    if align & 4:
        return W - bw, math.ceil((H - bh) / 2)
    return 0, math.ceil((H - bh) / 2)


_FONT_FILES = {"arial": "arial", "arial black": "ariblk", "arial narrow": "arialn", "tahoma": "tahoma",
               "verdana": "verdana"}


@lru_cache(maxsize=256)
def _pil_font(name: str, px: int, bold: bool):
    """Font Windows gần với runtime Qt (đo 02/10: cao chữ số khớp, rộng lệch ±2 px do hinting)."""
    from PIL import ImageFont
    base = _FONT_FILES.get((name or "arial").strip().lower(), "arial")
    cand = [base + ("bd" if bold and base in ("arial", "tahoma", "verdana") else ""), base, "arial"]
    for c in cand:
        p = os.path.join(r"C:\Windows\Fonts", c + ".ttf")
        if os.path.exists(p):
            return ImageFont.truetype(p, max(6, px))
    return ImageFont.load_default()


def _range_for(ranges, addr):
    """Khớp địa chỉ ô số với khoá value_ranges: 'W40086', '{Link2}1@W40086', '$M52'."""
    if not ranges or not addr:
        return None
    short = addr.split("@")[-1]
    for k in (addr, short):
        if k in ranges:
            lo, hi = ranges[k]
            return float(lo), float(hi)
    return None


def range_number(p: dict, lo: float, hi: float) -> str:
    """Chuỗi số dài nhất khi biết DẢI THẬT của thanh ghi (đơn vị thô): hiện = thô x GainValue / 10^DotNum."""
    try:
        gain = float(p.get("GainValue") or 1)
        dot = int(p.get("DotNum", "0") or 0)
    except ValueError:
        gain, dot = 1.0, 0
    vals = [lo * gain / 10 ** dot, hi * gain / 10 ** dot]
    s = max(("%.*f" % (dot, v) for v in vals), key=len)
    return re.sub(r"\d", "8", s)


def worst_number(p: dict) -> str:
    """Chuỗi số DÀI NHẤT ô có thể hiện (theo IntNum/DotNum) — để kiểm tràn ô."""
    try:
        n_int = int(p.get("IntNum", "4") or 4)
        n_dot = int(p.get("DotNum", "0") or 0)
    except ValueError:
        n_int, n_dot = 4, 0
    s = "8" * max(1, n_int)
    if n_dot:
        s += "." + "8" * n_dot
    # ReadMemFmt: 2 = số CÓ DẤU (ô RoR ET W40064), 3 = không dấu (ô ET W40062) — đo 02/10/2026.
    # Có MinValue/MaxValue (ô nhập) thì lấy độ dài thật của giới hạn.
    try:
        lo, hi = int(p.get("MinValue", "0") or 0), int(p.get("MaxValue", "0") or 0)
    except ValueError:
        lo = hi = 0
    if hi or lo:
        scale = 10 ** n_dot
        mx = max(abs(lo), abs(hi))
        ip = str(mx // scale) if n_dot else str(mx)
        s = "8" * len(ip) + (("." + "8" * n_dot) if n_dot else "")
        if lo < 0:
            s = "-" + s
        return s
    if str(p.get("ReadMemFmt", p.get("MemFmt", ""))) == "2":
        s = "-" + s
    return s


class Build:
    def __init__(self, build_dir: str, dpa_path: str | None = None):
        self.dir = build_dir
        self.cin_path = os.path.join(build_dir, "HMI.cin")
        self.img_path = next((os.path.join(build_dir, f) for f in ("HMI.IMG", "HMI.Img")
                              if os.path.exists(os.path.join(build_dir, f))), None)
        self.m = C.load_cin(self.cin_path)
        self.labels = {}
        self._pic_cache = {}
        if dpa_path:
            self._load_labels(dpa_path)

    def _load_labels(self, dpa_path):
        """Chữ thật (EN/VI) của từng phần tử lấy từ .dpa — cùng thứ tự phần tử với HMI.cin."""
        import dpa_writer as W
        head, ini = W.decode(dpa_path)
        for sid in W.screen_ids(ini):
            for n, (el, sts) in enumerate(W.elements_of(ini, sid)):
                if sts:
                    self.labels[(sid, n)] = (W.getstr(sts[0], "wTextLen0"), W.getstr(sts[0], "wTextLen1"))

    def label(self, sid, idx, lang=0):
        t = self.labels.get((sid, idx))
        return (t[lang] if t and lang < 2 else "") or ""

    @staticmethod
    def face_color(el):
        """Màu MẶT runtime tự sơn cho phần tử (None = trong suốt).

        Đo trên HMIApp 02-03/10/2026: Style=3 (Invisible) và 32768 KHÔNG sơn mặt (nút chữ trắng Style=3
        trên tấm trắng = tàng hình, màn 4); Style 0/1/2 sơn FgFillColor (vd nút 'Auto mode' màn 1 nền
        #1A1A1A; ô chữ 10.6 'DRYING' màn 19 nền #B8973A). Tấm nền 10.x: sơn trừ khi FgFillType=0."""
        p = el["props"]
        tp = (p.get("Type"), p.get("SubType"))
        st = el["states"][0] if el["states"] else {}
        fill = st.get("FgFillColor") or st.get("FgColor")
        if fill in (None, ""):
            return None
        if tp in BACKGROUND:
            return None if st.get("FgFillType", "1") == "0" else _argb(fill)
        if tp[0] in ("1", "5", "6", "10") and p.get("Style", "0") not in ("3", "32768"):
            return _argb(fill)
        return None

    def under_color(self, sid, idx, rect):
        """Màu nền THẬT dưới 1 vùng chữ của phần tử idx — đi đúng THỨ TỰ VẼ: nền màn -> mọi phần tử vẽ trước
        (mặt + ảnh) -> mặt + ảnh của CHÍNH phần tử (chữ nằm trên cùng). Chỉ tính phần tử chứa tâm vùng."""
        cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
        ox, oy = self.origin(sid)
        scr = self.m["screens"][sid]
        col = _argb(scr["props"].get("BgColor", "-1"))
        for el in scr["elements"][:idx + 1]:
            x, y, W, H = el["box"]
            if not (ox + x <= cx < ox + x + W and oy + y <= cy < oy + y + H):
                continue
            f = self.face_color(el)
            if f is not None:
                col = f
            st = el["states"][0] if el["states"] else {}
            po = int(st.get("PictureOffset", "0") or 0)
            if po:  # ảnh: lấy mẫu ĐÚNG điểm ảnh trong HMI.IMG
                c = self._picture_sample(po, el, (ox + x, oy + y, W, H), rect)
                if c is not None:
                    col = c
        return col

    def _picture(self, off):
        if off not in self._pic_cache:
            try:
                self._pic_cache[off] = I.image(self.img_path, off).convert("RGB")
            except Exception:  # noqa: BLE001
                self._pic_cache[off] = None
        return self._pic_cache[off]

    def picture_at(self, el, box, state=0):
        """(ảnh RGB, gốc x, gốc y) của ảnh phần tử ĐÚNG như runtime vẽ.

        Đo 03/10/2026: HMI.IMG lưu ảnh ĐÃ thu phóng sẵn đúng cỡ (vd chevron 52x52 trong nút 136x76
        PictureStretch=1 -> 68x68); vị trí = gốc phần tử + (PictureCoordX, PictureCoordY) do DIAScreen
        tính lúc biên dịch theo PictureAlign (33 trái / 34 giữa)."""
        st = el["states"][state] if len(el["states"]) > state else {}
        po = int(st.get("PictureOffset", "0") or 0)
        im = self._picture(po) if po else None
        if im is None:
            return None
        bx, by, W, H = box
        if "PictureCoordX" in st:
            return im, bx + int(st.get("PictureCoordX") or 0), by + int(st.get("PictureCoordY") or 0)
        if el["props"].get("ImageStretch") == "1" or im.width > W or im.height > H:
            return im.resize((max(1, W), max(1, H))), bx, by
        return im, bx + (W - im.width) // 2, by + (H - im.height) // 2

    def _picture_sample(self, off, el, box, rect):
        hit = self.picture_at(el, box)
        if hit is None:
            return None
        im, px0, py0 = hit
        x0, y0 = max(rect[0], px0), max(rect[1], py0)
        x1, y1 = min(rect[2], px0 + im.width), min(rect[3], py0 + im.height)
        if x0 >= x1 or y0 >= y1:
            return None
        reg = im.crop((x0 - px0, y0 - py0, x1 - px0, y1 - py0)).resize((1, 1))
        return reg.getpixel((0, 0))

    # ------------------------------------------------------------ hình học
    def origin(self, sid):
        P = self.m["screens"][sid]["props"]
        if P.get("IsSubScreen") != "1":
            return 0, 0
        w, h = int(P.get("Width", PANEL_W) or PANEL_W), int(P.get("Height", PANEL_H) or PANEL_H)
        if P.get("CenterSubScreen") == "1":
            return (PANEL_W - w) // 2, (PANEL_H - h) // 2
        return int(P.get("SubScreenX", "0") or 0), int(P.get("SubScreenY", "0") or 0)

    def screen_size(self, sid):
        P = self.m["screens"][sid]["props"]
        if P.get("IsSubScreen") == "1":
            return int(P.get("Width", PANEL_W) or PANEL_W), int(P.get("Height", PANEL_H) or PANEL_H)
        return PANEL_W, PANEL_H

    @lru_cache(maxsize=4096)
    def _mask(self, off):
        return I.text_mask(self.img_path, off)

    def _runtime_text(self, sid, el, si, st, lang, ox, oy):
        """Chữ KHÔNG có ảnh render sẵn (UseBMPText=0, vd màn 19): HMIApp vẽ bằng font Windows lúc chạy.
        Dựng mặt nạ bằng PIL cùng font/cỡ (sai số ±2 px như ô số) — đủ để bắt tràn, đè, tương phản."""
        from PIL import Image, ImageDraw
        txt = st.get("wTextLen%d$" % lang) or (st.get("text0") if lang == 0 else "")
        if not txt or not txt.strip():
            return None
        try:
            px = round(int(st.get("FontSize%d" % lang, st.get("FontSize0", "16")) or 16)
                       * int(st.get("FontRatio%d" % lang, "100") or 100) / 100)
        except ValueError:
            px = 16
        font = _pil_font(st.get("FontNameLen%d$" % lang) or st.get("font0") or "Arial", px,
                         st.get("FontBold") == "1")
        al = int(st.get("FontAlign", "34") or 34)
        # chuỗi nhiều dòng ('\r\n' — xuống dòng cứng của Delta): mỗi dòng căn ngang riêng theo FontAlign, bước dòng
        # round(cỡ × 1,15) (đo AP2: cỡ 16 -> 18–19 px). Trước 05/10/2026 (PH-75, L30) cả chuỗi đo như MỘT dòng -> X1 giả 7–27 px
        dong = [d for d in txt.replace("\r\n", "\n").split("\n")]
        buoc = int(round(px * 1.15))
        hop = [font.getbbox(d) if d else (0, 0, 0, 0) for d in dong]
        t = hop[0][1]
        bw = max(1, max(h_[2] - h_[0] for h_ in hop))
        bh = max(1, (len(dong) - 1) * buoc + hop[-1][3] - t)
        mask = Image.new("L", (bw, bh), 0)
        dr = ImageDraw.Draw(mask)
        for i, (d, h_) in enumerate(zip(dong, hop)):
            w_ = h_[2] - h_[0]
            xd = (bw - w_) / 2 if al & 2 else (bw - w_ if al & 4 else 0)
            dr.text((xd - h_[0], i * buoc - t), d, font=font, fill=255)
        bb = mask.getbbox()
        if not bb:
            return None
        x, y, W, H = el["box"]
        dx = (W - bw) / 2 if al & 2 else (W - bw - 1 if al & 4 else 1)
        dy = (H - bh) / 2 if al & 32 or not al & (8 | 16) else (1 if al & 8 else H - bh - 1)
        ax, ay = round(ox + x + dx), round(oy + y + dy)
        return {"screen": sid, "index": el["index"], "state": si, "type": el["type"], "text": txt,
                "box": (ox + x, oy + y, W, H), "img_origin": (ax, ay),
                "ink": (ax + bb[0], ay + bb[1], ax + bb[2], ay + bb[3]), "mask": mask, "bb": bb,
                "color": _argb(st.get("FontColor")), "visible": el.get("VisibleVar"), "align": al,
                "runtime": True}

    def texts(self, sid, lang=0):
        """Mọi chữ tĩnh của màn: toạ độ TUYỆT ĐỐI trên panel, bbox mực, mặt nạ.
        Chữ có ảnh sẵn (HMI.IMG) = đúng từng điểm ảnh; chữ vẽ lúc chạy ('runtime': True) = PIL ±2 px."""
        ox, oy = self.origin(sid)
        out = []
        for el in self.m["screens"][sid]["elements"]:
            for si, st in enumerate(el["states"]):
                off = int(st.get("TextOffset%d" % lang, "0") or 0)
                if not off and el["props"].get("Type") in ("1", "10"):  # nút + chữ tĩnh (ô số: numbers())
                    rt = self._runtime_text(sid, el, si, st, lang, ox, oy)
                    if rt:
                        out.append(rt)
                    continue
                if not off or not self.img_path:
                    continue
                try:
                    bw, bh, bb, mask = self._mask(off)
                except Exception:  # noqa: BLE001
                    continue
                if not bb:
                    continue
                x, y, W, H = el["box"]
                al = int(st.get("FontAlign", "33") or 33)
                dx, dy = place(al, W, H, bw, bh)
                ax, ay = ox + x + dx, oy + y + dy
                ink = (ax + bb[0], ay + bb[1], ax + bb[2], ay + bb[3])
                out.append({"screen": sid, "index": el["index"], "state": si, "type": el["type"],
                            "text": (st.get("wElementTextLen%d$" % lang) or st.get("wTextLen%d$" % lang) or
                                     el["props"].get("wElementDescTextLen%d$" % lang, "")),
                            "box": (ox + x, oy + y, W, H), "img_origin": (ax, ay), "ink": ink,
                            "mask": mask, "bb": bb, "color": _argb(st.get("FontColor")),
                            "visible": el.get("VisibleVar"), "align": al})
        return out

    # ------------------------------------------------------------ số vẽ lúc chạy (ô số)
    def numbers(self, sid, lang=0, value_ranges=None):
        """Ô số / ô nhập (chữ vẽ lúc chạy bằng font Windows): khung mực của SỐ DÀI NHẤT có thể hiện.
        value_ranges {"W40086": [-1000, 1000], ...} (đơn vị THÔ của thanh ghi): dùng dải thật thay cho
        chuỗi 8 dài nhất theo IntNum (vd chân không không bao giờ ra -88888)."""
        ox, oy = self.origin(sid)
        out = []
        for el in self.m["screens"][sid]["elements"]:
            p = el["props"]
            if p.get("Type") not in ("5", "6") or "IntNum" not in p or p.get("UseBMPText") == "1":
                continue
            st = el["states"][0] if el["states"] else {}
            try:
                px = round(int(st.get("FontSize%d" % lang, st.get("FontSize0", "16")) or 16)
                           * int(st.get("FontRatio%d" % lang, "100") or 100) / 100)
            except ValueError:
                px = 16
            font = _pil_font(st.get("FontNameLen%d$" % lang) or st.get("font0") or "Arial", px,
                             st.get("FontBold") == "1")
            rng = _range_for(value_ranges, el.get("ReadVar"))
            txt = range_number(p, *rng) if rng else worst_number(p)
            l, t, r, b = font.getbbox(txt)
            w, h = r - l, b - t
            x, y, W, H = el["box"]
            al = int(st.get("FontAlign", "34") or 34)
            if al & 2:
                dx = (W - w) / 2
            elif al & 4:
                dx = W - w - 1
            else:
                dx = 1
            dy = (H - h) / 2
            ink = (round(ox + x + dx), round(oy + y + dy), round(ox + x + dx + w), round(oy + y + dy + h))
            out.append({"screen": sid, "index": el["index"], "type": el["type"], "addr": el.get("ReadVar"),
                        "worst": txt, "px": px, "box": (ox + x, oy + y, W, H), "ink": ink, "text_w": w,
                        "color": _argb(st.get("FontColor"))})
        return out

    # ------------------------------------------------------------ kiểm
    def lint(self, screens=None, lang=0, min_overlap_px=3, min_touch=40, min_contrast=3.0, value_ranges=None):
        """Bộ kiểm chính xác điểm ảnh. Mã lỗi:
        X1 chữ tràn khung chính nó · X2 chữ ra ngoài màn · X3 chữ đè chữ (giao mực thật)
        X4 chữ đè lên nút/ô khác · X5 tương phản thấp (nền THẬT dưới chữ) · X6 vùng bấm nhỏ
        X7 cùng địa chỉ hiện ĐỘ LỚN khác nhau (Gain/10^DotNum) · X8 số dài nhất tràn ô
        X9 số đè lên chữ khác · X10 chữ đè lên nét icon
        Chữ vẽ lúc chạy (UseBMPText=0) cũng được kiểm ('runtime': True, sai số ±2 px).
        """
        issues = []
        sids = sorted(self.m["screens"]) if screens is None else [int(s) for s in screens]
        for sid in sids:
            scr = self.m["screens"][sid]
            ox, oy = self.origin(sid)
            sw, sh = self.screen_size(sid)
            T = [t for t in self.texts(sid, lang) if t["state"] == 0]
            for t in T:
                t["text"] = self.label(sid, t["index"], lang) or t["text"]
            N = self.numbers(sid, lang, value_ranges)
            els = scr["elements"]
            # X1/X2 chữ tràn
            for t in T:
                bx, by, W, H = t["box"]
                x0, y0, x1, y1 = t["ink"]
                over = (max(0, bx - x0), max(0, by - y0), max(0, x1 - (bx + W)), max(0, y1 - (by + H)))
                if any(over):
                    issues.append({"code": "X1_CHU_TRAN_KHUNG", "screen": sid, "index": t["index"],
                                   "text": t["text"], "tran_px": dict(zip(("trai", "tren", "phai", "duoi"), over)),
                                   "box": t["box"], "ink": t["ink"]})
                if x0 < ox or y0 < oy or x1 > ox + sw or y1 > oy + sh:
                    issues.append({"code": "X2_CHU_RA_NGOAI_MAN", "screen": sid, "index": t["index"],
                                   "text": t["text"], "ink": t["ink"]})
            vis = {el["index"]: el.get("VisibleVar") for el in els}
            dk = {el["index"]: el["props"].get("VisibleCondition") for el in els}

            def thay_nhau(ia, ib):
                """PH-75 (L30): cùng một bit ẩn/hiện, điều kiện NGƯỢC nhau -> không bao giờ cùng hiện (vd 'Profile' và tên hồ sơ
                theo B5). PH-87 (L33): dùng cho cả X3 (lý do khoá / "cần quyền dịch vụ" thay nhau theo B2)."""
                a_, b_ = vis.get(ia), vis.get(ib)
                return bool(a_ and a_ not in ("None", "") and a_ == b_ and dk.get(ia) != dk.get(ib))
            # X3 chữ đè chữ (mực thật)
            for i in range(len(T)):
                for j in range(i + 1, len(T)):
                    a, b = T[i], T[j]
                    if a["index"] == b["index"]:
                        continue
                    ix0, iy0 = max(a["ink"][0], b["ink"][0]), max(a["ink"][1], b["ink"][1])
                    ix1, iy1 = min(a["ink"][2], b["ink"][2]), min(a["ink"][3], b["ink"][3])
                    if ix0 >= ix1 or iy0 >= iy1:
                        continue
                    n = _mask_overlap(a, b, (ix0, iy0, ix1, iy1))
                    if n >= min_overlap_px:
                        va, vb = a["visible"], b["visible"]
                        issues.append({"code": "X3_CHU_DE_CHU", "screen": sid, "a": a["index"], "b": b["index"],
                                       "text_a": a["text"], "text_b": b["text"], "diem_trung": n,
                                       "vung": (ix0, iy0, ix1, iy1),
                                       "co_the_loai_tru": bool(va and vb and va != vb) or thay_nhau(a["index"], b["index"]),
                                       "an_hien": [va, vb]})
            # X4 chữ đè lên nút/ô khác
            boxes = []
            for el in els:
                tp, stp = el["props"].get("Type"), el["props"].get("SubType")
                # nút Style=3 không có mặt -> khung của nó vô hình (chạm nhãn = chạm nút, không phải lỗi);
                # phần nhìn thấy là ICON -> đã có X10 kiểm. PH-87 (L33): mọi loại nút (1.x và 12.x), không riêng Type 1; Report List
                # 12.7 dùng 259 = 256 (nơi lưu báo cáo, PH-86) + 3
                if tp in ("1", "12") and el["props"].get("Style") in ("3", "259"):
                    continue
                if tp in INTERACTIVE and (tp, stp) not in BACKGROUND:
                    x, y, W, H = el["box"]
                    boxes.append((el["index"], (ox + x, oy + y, ox + x + W, oy + y + H), el["type"]))
            num_by_idx = {n_["index"]: n_ for n_ in N}
            for t in T:
                for idx, (x0, y0, x1, y1), tp in boxes:
                    if idx == t["index"]:
                        continue
                    va, vb = t["visible"], vis.get(idx)
                    # ẩn/hiện theo 2 bit khác nhau (vd %/Pa theo B10/B11) — thường không hiện cùng lúc; cùng bit điều kiện ngược: không bao giờ
                    loai_tru = bool(va and vb and "None" not in (va, vb) and va != vb) or thay_nhau(t["index"], idx)
                    # ô số: chỉ tính khi CHỮ SỐ thật (khung mực số dài nhất) chạm chữ — khung ô to không phải lỗi
                    if idx in num_by_idx:
                        continue
                    ix0, iy0 = max(t["ink"][0], x0), max(t["ink"][1], y0)
                    ix1, iy1 = min(t["ink"][2], x1), min(t["ink"][3], y1)
                    if ix0 < ix1 and iy0 < iy1:
                        n = _mask_count(t, (ix0, iy0, ix1, iy1))
                        if n >= min_overlap_px:
                            issues.append({"code": "X4_CHU_DE_LEN_NUT_O", "screen": sid, "chu": t["index"],
                                           "text": t["text"], "phan_tu": idx, "loai": tp, "diem_trung": n,
                                           "co_the_loai_tru": loai_tru})
            # X8/X9 số vẽ lúc chạy
            for n_ in N:
                bx, by, W, H = n_["box"]
                if n_["text_w"] > W + 2:  # dung sai ±2 px (hinting Qt vs PIL)
                    issues.append({"code": "X8_SO_TRAN_O", "screen": sid, "index": n_["index"], "dia_chi": n_["addr"],
                                   "so_dai_nhat": n_["worst"], "rong_so": n_["text_w"], "rong_o": W, "co_px": n_["px"]})
                for t in T:
                    if t["index"] == n_["index"]:
                        continue
                    ix0, iy0 = max(t["ink"][0], n_["ink"][0]), max(t["ink"][1], n_["ink"][1])
                    ix1, iy1 = min(t["ink"][2], n_["ink"][2]), min(t["ink"][3], n_["ink"][3])
                    if ix0 < ix1 and iy0 < iy1:
                        k = _mask_count(t, (ix0, iy0, ix1, iy1))
                        if k >= min_overlap_px:
                            issues.append({"code": "X9_SO_DE_CHU", "screen": sid, "o_so": n_["index"],
                                           "dia_chi": n_["addr"], "chu": t["index"], "text": t["text"],
                                           "diem_trung": k, "so_dai_nhat": n_["worst"],
                                           "co_the_loai_tru": thay_nhau(t["index"], n_["index"]),       # PH-75 (L30)
                                           "an_hien": [t["visible"], vis.get(n_["index"])]})
            # X5 tương phản với nền THẬT dưới chữ
            for t in T:
                bg = self.under_color(sid, t["index"], t["ink"])
                cr = contrast(t["color"], bg)
                if cr < min_contrast:
                    issues.append({"code": "X5_TUONG_PHAN_THAP", "screen": sid, "index": t["index"], "text": t["text"],
                                   "ti_le": round(cr, 2), "mau_chu": "#%02X%02X%02X" % t["color"],
                                   "mau_nen": "#%02X%02X%02X" % bg})
            for n_ in N:
                bg = self.under_color(sid, n_["index"], n_["ink"])
                cr = contrast(n_["color"], bg)
                if cr < min_contrast:
                    issues.append({"code": "X5_TUONG_PHAN_THAP", "screen": sid, "index": n_["index"],
                                   "text": "(ô số %s)" % n_["addr"], "ti_le": round(cr, 2),
                                   "mau_chu": "#%02X%02X%02X" % n_["color"], "mau_nen": "#%02X%02X%02X" % bg})
            # X10 chữ đè lên NÉT icon (ảnh của chính nút hoặc phần tử vẽ trước) — vd 'Exit' nằm giữa mũi tên
            for t in T:
                for el in els[:t["index"] + 1]:
                    x, y, W, H = el["box"]
                    pa = self.picture_at(el, (ox + x, oy + y, W, H))
                    if pa is None:
                        continue
                    k = _icon_overlap(t, *pa)
                    if k >= min_overlap_px * 3:
                        issues.append({"code": "X10_CHU_DE_ICON", "screen": sid, "chu": t["index"], "text": t["text"],
                                       "anh_cua": el["index"], "diem_trung": k})
            # X6 vùng bấm nhỏ. Các nút LIỀN NHAU (khe <=4 px) cùng địa chỉ ghi là MỘT vùng chạm — đo 03/10/2026:
            # ô thanh dưới màn 2 = nút nhãn 92x28 + nút icon 92x48 cùng ghi W400xx -> vùng chạm thật 92x76.
            touch = [el for el in els if el["props"].get("Type") == "1"
                     or (el["props"].get("Type") in ("5", "6") and el.get("WriteVar"))]

            def _near(a, b, gap=4):
                return (a[0] - gap <= b[2] and b[0] - gap <= a[2] and a[1] - gap <= b[3] and b[1] - gap <= a[3])

            def _act(el_):
                """Khoá hành động: địa chỉ ghi, hoặc màn đích của nút chuyển màn (cùng đích = cùng hành động)."""
                wv_ = el_.get("WriteVar")
                if wv_ and wv_ != "None":
                    return ("w", wv_)
                go = el_["props"].get("GoToScreen") or el_["props"].get("GoToScreenID")   # cin ghi 'GoToScreen'
                return ("g", go) if el_["props"].get("Type") == "1" and go not in (None, "", "0") else None

            for el in touch:
                x, y, W, H = el["box"]
                u, wv = [x, y, x + W, y + H], _act(el)
                if wv:
                    grew = True
                    while grew:
                        grew = False
                        for o in touch:
                            ob = o["box"]
                            ob = [ob[0], ob[1], ob[0] + ob[2], ob[1] + ob[3]]
                            if _act(o) == wv and _near(u, ob) and (
                                    ob[0] < u[0] or ob[1] < u[1] or ob[2] > u[2] or ob[3] > u[3]):
                                u = [min(u[0], ob[0]), min(u[1], ob[1]), max(u[2], ob[2]), max(u[3], ob[3])]
                                grew = True
                uw, uh = u[2] - u[0], u[3] - u[1]
                if min(uw, uh) < min_touch:
                    it = {"code": "X6_VUNG_BAM_NHO", "screen": sid, "index": el["index"],
                          "w": uw, "h": uh, "loai": el["type"], "text": self.label(sid, el["index"], lang)}
                    if (uw, uh) != (W, H):
                        it["vung_gop"] = u
                    issues.append(it)
        # X7 cùng địa chỉ mà HIỆN RA ĐỘ LỚN KHÁC NHAU. Số hiện = giá trị x GainValue / 10^DotNum
        # (đo 03/10: ô 'Target' $M52 Gain 10 + DotNum 1 hiện 210 -> "210.0", ĐÚNG; chỉ so DotNum là báo nhầm).
        fmt = {}
        for sid in sids:
            for el in self.m["screens"][sid]["elements"]:
                p = el["props"]
                if "DotNum" in p and el.get("ReadVar"):
                    try:
                        mag = round(float(p.get("GainValue") or 1) / 10 ** int(p.get("DotNum") or 0), 6)
                    except ValueError:
                        continue
                    fmt.setdefault(el["ReadVar"], []).append(
                        {"man": sid, "index": el["index"], "loai": el["type"], "DotNum": p.get("DotNum"),
                         "Gain": p.get("GainValue", "1"), "do_lon": mag})
        for addr, s in fmt.items():
            if len({r["do_lon"] for r in s}) > 1:
                issues.append({"code": "X7_DO_LON_KHAC_NHAU", "dia_chi": addr,
                               "cac_cho": sorted(s, key=lambda r: (r["man"], r["index"]))})
        summary = {}
        for it in issues:
            summary[it["code"]] = summary.get(it["code"], 0) + 1
        return {"build": self.dir, "so_man": len(sids), "tom_tat": summary, "loi": issues}


def _mask_overlap(a, b, rect):
    x0, y0, x1, y1 = rect
    ma, mb = a["mask"].load(), b["mask"].load()
    n = 0
    for Y in range(y0, y1):
        for X in range(x0, x1):
            pa = (X - a["img_origin"][0], Y - a["img_origin"][1])
            pb = (X - b["img_origin"][0], Y - b["img_origin"][1])
            try:
                if ma[pa] and mb[pb]:
                    n += 1
            except IndexError:
                pass
    return n


def _icon_overlap(t, im, px0, py0):
    """Số điểm mực chữ nằm trên NÉT icon: điểm ảnh khác hẳn màu viền ảnh (trung vị 4 góc)."""
    x0, y0 = max(t["ink"][0], px0), max(t["ink"][1], py0)
    x1, y1 = min(t["ink"][2], px0 + im.width), min(t["ink"][3], py0 + im.height)
    if x0 >= x1 or y0 >= y1:
        return 0
    corners = sorted(im.getpixel(p) for p in ((0, 0), (im.width - 1, 0), (0, im.height - 1),
                                              (im.width - 1, im.height - 1)))
    bg = corners[1]
    pix, m = im.load(), t["mask"].load()
    n = 0
    for Y in range(y0, y1):
        for X in range(x0, x1):
            try:
                if not m[X - t["img_origin"][0], Y - t["img_origin"][1]]:
                    continue
            except IndexError:
                continue
            c = pix[X - px0, Y - py0]
            if max(abs(c[0] - bg[0]), abs(c[1] - bg[1]), abs(c[2] - bg[2])) > 80:
                n += 1
    return n


def _mask_count(t, rect):
    x0, y0, x1, y1 = rect
    m = t["mask"].load()
    n = 0
    for Y in range(y0, y1):
        for X in range(x0, x1):
            try:
                if m[X - t["img_origin"][0], Y - t["img_origin"][1]]:
                    n += 1
            except IndexError:
                pass
    return n


def render_texts(build: Build, sid: int, lang=0, out_png=None, base=None):
    """Vẽ lại ĐÚNG lớp chữ tĩnh của màn (đỏ = mực) lên ảnh nền (tuỳ chọn) — để đối chiếu."""
    from PIL import Image
    img = base.copy() if base is not None else Image.new("RGB", (PANEL_W, PANEL_H), (255, 255, 255))
    for t in build.texts(sid, lang):
        if t["state"]:
            continue
        col = Image.new("RGB", t["mask"].size, t["color"])
        img.paste(col, t["img_origin"], t["mask"])
    if out_png:
        img.save(out_png)
    return img
