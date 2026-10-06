"""BỘ THÀNH PHẦN GIAO DIỆN OTL-30A — một nguồn token + hàm dựng cho cả 22 màn (đợt UI 03/10/2026).

Phong cách = màn 1 'XÁM–ĐỎ–ĐEN' chủ máy đã duyệt (man1_layout.py, v17): nền xám, thẻ #ECEEEF bo 8 viền
#A9ADB2, đầu trang đen + vạch đỏ, nút chính đen chữ trắng, icon họ v5 (đen tắt / đỏ #D32F2F bật).
Cỡ chữ theo target kế hoạch ke-hoach-ui-261003 mục 0.2: nhãn 16 · nút 18 · tiêu đề 24 · số chính 28.

Nguyên tắc dựng (đã chốt 02/10): chữ + số = phần tử Delta; ảnh chỉ cho icon. Không đổi địa chỉ/macro/khoá —
mọi bản ra phải qua ui_guard.py.
"""
import os
import sys

sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
import server  # noqa: E402,F401
import dpa_writer as W  # noqa: E402

HMI = r"F:\Project\113_HMI\1_HMI_noVR_AI"
ICON_SRC = os.path.join(HMI, "Assets", "261001_HMI-Black-From-Image-v5", "png-transparent")
ICON_OUT = os.path.join(HMI, "Assets", "261003_UI-kit-icons")

# ------------------------------------------------------------------ token (màn 1 đã duyệt)
PAGE, CARD, LINE, HAIR = "#C9CCD0", "#ECEEEF", "#A9ADB2", "#CDD0D3"
BLACK, RED, INK, LBL, UNIT, SUB, WHITE = "#1A1A1A", "#D32F2F", "#141414", "#4A4F55", "#6E7378", "#A5A8AC", "#FFFFFF"
FILLK = ("FgColor", "BgColor", "FgFillColor", "FgFillEndColor", "FgFillStopColor0", "FgFillStopColor1")
# cỡ chữ (target 0.2): (cỡ, đậm, màu, căn)  33 trái · 34 giữa · 36 phải · 65/68 đáy-trái/đáy-phải (số + đơn vị)
F = {"title": (24, 1, WHITE, 33), "sub": (14, 1, SUB, 33), "group": (18, 1, INK, 33), "label": (16, 1, LBL, 33),
     "num": (28, 1, INK, 34), "unit": (16, 1, UNIT, 33), "btn": (18, 1, INK, 36), "btn_dark": (18, 1, WHITE, 34)}


class Kit:
    def __init__(self, src):
        self.src = src
        self.head, self.ini = W.decode(src)
        self.log = []
        self._sid = self._items = None          # phiên sửa 1 màn trong bộ nhớ
        self._dirty = False
        self._pic = None                        # {số ảnh: (rộng, cao, offset)} + tên — tính lại sau pic_add

    # ---------------------------------------------------------------- phiên sửa trong bộ nhớ
    # Đo 03/10/2026: mỗi W.OPS quét lại cả file (~83 ms) -> màn hồ sơ 217 phần tử dựng mất hơn 1 phút/màn.
    # set_prop / set_state / set_text / el_set_picture (>95% thao tác) sửa thẳng trên danh sách phần tử của
    # màn đang mở; ghép lại MỘT lần khi chuyển màn hoặc khi cần thao tác đường chậm (flush).
    def _open(self, sid):
        sid = str(sid)
        if self._sid != sid:
            self.flush()
            self._items = [[bytes(e), [bytes(x) for x in sts]] for e, sts in W.elements_of(self.ini, sid)]
            self._sid = sid
        return self._items

    def flush(self):
        if self._sid is not None and self._dirty:
            self.ini = W._rebuild_screen(self.ini, self._sid, [(e, sts) for e, sts in self._items])
        self._sid = self._items = None
        self._dirty = False

    def _item(self, sid, index):
        items = self._open(sid)
        if not 0 <= int(index) < len(items):
            raise W.DpaWriteError("màn %s: index %s ngoài 0..%d" % (sid, index, len(items) - 1))
        return items[int(index)]

    def _fast_set_prop(self, sid, index, props):
        it = self._item(sid, index)
        for key, v in props.items():
            it[0] = W.setk(it[0], key, v)
        self._dirty = True
        return {"screen": sid, "index": index}

    def _fast_set_state(self, sid, index, props, state=None):
        it = self._item(sid, index)
        if not it[1]:
            raise W.DpaWriteError("màn %s phần tử %s không có State" % (sid, index))
        for st in (range(len(it[1])) if state is None else [int(state)]):
            for key, v in props.items():
                it[1][st] = W.setk(it[1][st], key, v)
        self._dirty = True
        return {"screen": sid, "index": index}

    def _fast_set_text(self, sid, index, en=None, vi=None, state=None):
        it = self._item(sid, index)
        for st in (range(len(it[1])) if state is None else [int(state)]):
            if en is not None:
                it[1][st] = W.setstr(it[1][st], "wTextLen0", en)
            if vi is not None:
                it[1][st] = W.setstr(it[1][st], "wTextLen1", vi)
        self._dirty = True
        return {"screen": sid, "index": index}

    def _pics(self):
        if self._pic is None:
            import dpa_picbank as pb
            prefix = pb.app_name(self.ini)
            width = pb.name_width(self.ini, prefix)
            pos, info = len(pb.MAGIC), {}
            for i, w, h, rec in pb.read(self.ini):
                info[i] = (w, h, pos, pb.pic_name(self.ini, i, prefix, width))
                pos += len(rec)
            self._pic = info
        return self._pic

    def _fast_el_set_picture(self, sid, index, picture, bank="PicBank01", stretch=True, force=False, states=None):
        w, h, _off, name = self._pics()[int(picture)]
        it = self._item(sid, index)
        for st in (range(len(it[1])) if states is None else [int(x) for x in states]):
            it[1][st] = W.ensure_pic_keys(it[1][st], it[0])     # khoá ảnh phải nằm TRƯỚC PictureAlign
            for key, v in (("PIB Name", bank), ("Picture Name", name), ("PictureWidth", w), ("PictureHeight", h),
                           ("PictureStretch", 1 if stretch else 0)):
                it[1][st] = W.setk(it[1][st], key, v)
        self._dirty = True
        return {"screen": sid, "index": index, "picture": picture}

    # ---------------------------------------------------------------- thao tác thô
    def op(self, name, **kw):
        fast = getattr(self, "_fast_" + name, None)
        if fast is not None:
            res = fast(**kw)
        else:
            self.flush()
            self.ini, res = W.OPS[name](self.ini, **kw)
            if name == "pic_add":
                self._pic = None
        self.log.append((name, {k: v for k, v in kw.items() if k not in ("code",)}))
        return res

    def el(self, sid, idx):
        it = self._item(sid, idx)
        return it[0], it[1]

    def n(self, sid):
        return len(self._open(sid))

    def box(self, sid, idx, x, y, w, h):
        self.op("set_prop", sid=str(sid), index=idx, props={"X": x, "Y": y, "Width": w, "Height": h})

    def font(self, sid, idx, key, state=None, **over):
        sz, bold, col, al = F[key]
        p = {"FontSize0": sz, "FontSize1": sz, "FontBold": bold, "FontColor": col, "FontAlign": al,
             "FontName0": "Arial", "FontName1": "Arial"}          # nguồn lẫn Tahoma -> nét đậm không đều
        p.update(over)
        kw = dict(sid=str(sid), index=idx, props=p)
        if state is not None:
            kw["state"] = state
        self.op("set_state", **kw)

    def fill(self, sid, idx, color, state=None):
        """Tô PHẲNG (FgFillType=1): nhiều phần tử gốc đặt 6 = chuyển sắc (cấm gradient theo luật thiết kế)."""
        props = {k: color for k in FILLK}
        props["FgFillType"] = 1
        kw = dict(sid=str(sid), index=idx, props=props)
        if state is not None:
            kw["state"] = state
        self.op("set_state", **kw)

    def shape(self, sid, idx, color, radius=0, border=None):
        """Tô một hình 10.2 kiểu thẻ màn 1: màu nền, bo góc, viền (None = không viền)."""
        r = {"RoundRadius": radius, "EnableCustomRadius": 1 if radius else 0, "RoundRadiusLTVar": radius,
             "RoundRadiusRTVar": radius, "RoundRadiusLBVar": radius, "RoundRadiusRBVar": radius,
             "ShowBorder": 1 if border else 0}
        if border:
            r["BorderColor"] = border
        self.op("set_prop", sid=str(sid), index=idx, props=r)
        self.fill(sid, idx, color)
        if border:      # NÉT VIỀN hình 10.2 vẽ bằng FontColor của State, không phải BorderColor (đo điểm ảnh
            #             03/10/2026: hàng màn 19 giữ FontColor vàng cũ -> viền vàng). Một màu viền cho cả bộ.
            self.op("set_state", sid=str(sid), index=idx, props={"FontColor": UNIT})
        self.op("set_state", sid=str(sid), index=idx, props={"BorderStyle": 1 if border else 0, "FillStyle": 1})

    def add_shape(self, sid, x, y, w, h, color, radius=0, border=None):
        """Thêm hình trang trí (chép thẻ mẫu 1/5 — đúng cấu trúc DIAScreen sinh), trả về chỉ số mới."""
        r = self.op("copy_element", sid="1", index=5, to_screen=str(sid), x=x, y=y,
                    props={"Width": w, "Height": h})
        i = r["to"]["index"]
        self.shape(sid, i, color, radius, border)
        return i

    def bg(self, sid, color):
        self.op("set_screen", sid=str(sid), bg=color)

    def screen_keys(self, sid, **kv):
        """Khoá cấp màn (vd cỡ popup: DocSizeX/DocSizeY/Width/Height)."""
        self.flush()
        a, e, bnd, i, j = W.screen_range(self.ini, str(sid))
        scr = self.ini[bnd[i][0]:bnd[i][1]]
        for k_, v in kv.items():
            scr = W.setk(scr, k_, v)
        self.ini = self.ini[:bnd[i][0]] + scr + self.ini[bnd[i][1]:]
        self.log.append(("screen_keys", {"sid": sid, **kv}))

    def popup_title(self, sid, en, vi):
        """Chữ trên thanh tiêu đề gốc của popup (khoá wTitleTextLen000/001)."""
        self.flush()
        a, e, bnd, i, j = W.screen_range(self.ini, str(sid))
        scr = W.setstr(W.setstr(self.ini[bnd[i][0]:bnd[i][1]], "wTitleTextLen000", en), "wTitleTextLen001", vi)
        self.ini = self.ini[:bnd[i][0]] + scr + self.ini[bnd[i][1]:]
        self.log.append(("popup_title", {"sid": sid, "en": en, "vi": vi}))

    def popup_size(self, sid, w, h):
        self.screen_keys(sid, DocSizeX=w, DocSizeY=h, Width=w, Height=h)

    def no_picture(self, sid, idx):
        """Bỏ ảnh khỏi mọi State (nút chuyển sang mặt tô màu + chữ) — ĐÚNG dạng State không ảnh của DIAScreen:
        mọi khoá ảnh RỖNG, kể cả 'PIB Name'. Đo 03/10: để PIB Name='$100_Classic Symbol' + tên rỗng thì DIAScreen
        đòi kho thư viện '100 Series(Default)' chưa cài và SẬP 0xC0000005 khi đóng."""
        e, sts = self.el(sid, idx)
        for k_, st in enumerate(sts):
            props = {"PictureAlign": 34, "PictureStretch": 0, "StretchMode": 0}
            for key in ("PIB Name", "Picture Name", "PictureOffset", "PictureWidth", "PictureHeight"):
                if ("\r\n%s=" % key).encode() in st:           # chỉ làm rỗng khoá ĐÃ có — nối khoá mới vào cuối
                    props[key] = ""                              # khối là sai cấu trúc (xem W.ensure_pic_keys)
            self.op("set_state", sid=str(sid), index=idx, state=k_, props=props)

    def text(self, sid, idx, en=None, vi=None, state=None):
        """state=None: mọi State cùng chữ; đèn/nút nhiều State mỗi State một chữ thì truyền state."""
        self.op("set_text", sid=str(sid), index=idx, en=en, vi=vi, state=state)

    # ---------------------------------------------------------------- lớp vẽ
    def layer(self, sid, bottom_first):
        """Xếp lại thứ tự vẽ: các nPartsID trong bottom_first (theo thứ tự) xuống dưới cùng, còn lại giữ nguyên."""
        self.flush()
        items = W.elements_of(self.ini, str(sid))
        pid = [W.getk(e, "nPartsID") for e, _ in items]
        want = [str(p) for p in bottom_first]
        lo = [items[pid.index(p)] for p in want]
        rest = [it for it, p in zip(items, pid) if p not in want]
        self.ini = W._rebuild_screen(self.ini, str(sid), lo + rest)
        self.log.append(("layer", {"sid": sid, "bottom": want}))

    def pid(self, sid, idx):
        return W.getk(self.el(sid, idx)[0], "nPartsID")

    # ---------------------------------------------------------------- icon họ v5
    def icon(self, name, size=24, canvas=(32, 32), at=(8, 4), color=INK, bg=CARD, mirror=False, draw=None):
        """PNG icon họ v5 bẹt lên màu nền (Delta không trộn alpha) -> thêm vào kho ảnh, trả về số ảnh."""
        from PIL import Image, ImageDraw
        os.makedirs(ICON_OUT, exist_ok=True)
        S = 8
        cw, ch = canvas
        im = Image.new("RGB", (cw * S, ch * S), bg)
        if draw:
            g = Image.new("L", (size * S, size * S), 0)
            draw(ImageDraw.Draw(g), size * S)
        else:
            src = Image.open(os.path.join(ICON_SRC, "%s_256.png" % name)).convert("RGBA")
            g = src.getchannel("A").resize((size * S, size * S), Image.LANCZOS)
            if mirror:
                g = g.transpose(Image.FLIP_LEFT_RIGHT)
        im.paste(Image.new("RGB", g.size, color), (at[0] * S, at[1] * S), g)
        im = im.resize((cw, ch), Image.LANCZOS)
        fn = os.path.join(ICON_OUT, "%s_%s-on-%s_%d%s.png" % (name, color.strip("#"), bg.strip("#"), size,
                                                              "_m" if mirror else ""))
        im.save(fn)
        res = self.op("pic_add", files=[fn], background=bg)
        return res["pictures"][0]["index"]

    def _flat(self, src_rgba_or_rgb, size, canvas, bg, key_bg=None):
        """Cắt sát nét, thu vừa size x size giữ tỉ lệ, đặt giữa canvas trên nền bg (Delta không trộn alpha)."""
        from PIL import Image, ImageChops
        im = src_rgba_or_rgb
        if im.mode == "RGBA" and key_bg is None and im.getchannel("A").getextrema()[0] < 250:
            a = im.getchannel("A")                       # ảnh có kênh trong suốt thật -> dùng nó
            rgb = im.convert("RGB")
        else:
            rgb = im.convert("RGB")
            kb = key_bg or rgb.getpixel((0, 0))
            diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, kb)).convert("L")
            a = diff.point(lambda v: min(255, v * 3))
        bb = a.getbbox()
        if bb:
            rgb, a = rgb.crop(bb), a.crop(bb)
        sc = min(size / rgb.width, size / rgb.height)
        nw, nh = max(1, round(rgb.width * sc)), max(1, round(rgb.height * sc))
        rgb, a = rgb.resize((nw, nh), Image.LANCZOS), a.resize((nw, nh), Image.LANCZOS)
        out = Image.new("RGB", canvas, bg)
        out.paste(rgb, ((canvas[0] - nw) // 2, (canvas[1] - nh) // 2), a)
        return out

    def _add_png(self, im, name, bg):
        os.makedirs(ICON_OUT, exist_ok=True)
        fn = os.path.join(ICON_OUT, name + ".png")
        im.save(fn)
        return self.op("pic_add", files=[fn], background=bg)["pictures"][0]["index"]

    def icon_from_bank(self, pic, size=32, canvas=(32, 32), bg=CARD):
        """Icon có sẵn trong kho ảnh project (vd mặt nút 65x57 thanh dưới) -> bản 32 px cắt sát, nền bg."""
        import dpa_picbank as pb
        rec = [r for i, _w, _h, r in pb.read(self.ini) if i == pic][0]
        im = self._flat(pb.to_image(rec), size, canvas, bg)
        return self._add_png(im, "bank%03d_%d" % (pic, size), bg)

    def icon_v5(self, name, on=False, size=32, canvas=(32, 32), bg=CARD):
        """Icon họ v5 đã duyệt: OFF đen / ON đỏ #D32F2F (Assets/261001_HMI-v5-OFF-ON)."""
        from PIL import Image
        d = os.path.join(HMI, "Assets", "261001_HMI-v5-OFF-ON", "ON" if on else "OFF", "png-transparent")
        f = os.path.join(d, "%s_%s_256.png" % (name, "ON" if on else "OFF"))
        im = self._flat(Image.open(f).convert("RGBA"), size, canvas, bg)
        return self._add_png(im, "v5_%s_%s_%d" % (name, "ON" if on else "OFF", size), bg)

    def switch(self, on, bg=CARD, size=(64, 36)):
        """Công tắc gạt vẽ mới: TẮT rãnh xám #8A8F96, BẬT rãnh đỏ; núm trắng. Một cỡ cho mọi màn
        (nguồn lẫn 3 bộ ảnh: 99x51, 147x76 và kho thư viện Delta 'Toggle Switches')."""
        from PIL import Image, ImageDraw
        S = 8
        w, h = size
        im = Image.new("RGB", (w * S, h * S), bg)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([4 * S, 4 * S, (w - 4) * S, (h - 4) * S], radius=(h - 8) * S // 2,
                            fill=RED if on else "#8A8F96")
        r = h - 14
        x0 = (w - 7 - r) if on else 7
        d.ellipse([x0 * S, 7 * S, (x0 + r) * S, (7 + r) * S], fill=WHITE)
        im = im.resize((w, h), Image.LANCZOS)
        return self._add_png(im, "switch_%s_%s" % ("on" if on else "off", bg.strip("#")), bg)

    def pic_offset(self, pic):
        """PictureOffset = vị trí byte của ảnh trong khối kho ảnh (tính cả 15 byte 'DOP-100IMAGE1.0').
        Đo 03/10/2026 trên v26: ảnh 2..9 khớp 100%. DIAScreen tìm ảnh theo offset này."""
        try:
            return self._pics()[int(pic)][2]
        except KeyError:
            raise ValueError("không có ảnh số %d" % pic)

    def set_icon(self, sid, idx, pic, align=33, states=None, trans=None):
        """trans=màu nền ảnh -> TransEffect=1 + TransColor: BẮT BUỘC cho đèn 2.1 có Twinkles=1 (nhấp nháy).
        Delta nhấp nháy bằng cách ĐẢO MÀU phần không trong suốt: không đặt trans thì cả khung ảnh đảo thành
        ô vuông đen; có trans thì chỉ nét icon đảo (đỏ <-> xanh lơ) — đúng như bản gốc v26 (đo 03/10/2026,
        chụp 8 khung liên tiếp). Ảnh chụp 1 khung có thể trúng pha đảo: KHÔNG phải lỗi màu."""
        self.op("el_set_picture", sid=str(sid), index=idx, picture=pic, stretch=False, force=True,
                states=states)
        e, sts = self.el(sid, idx)
        off = self.pic_offset(pic)
        for k in (range(len(sts)) if states is None else states):
            p = {"PictureAlign": align, "PictureStretch": 0, "TransEffect": 1 if trans else 0, "PictureOffset": off}
            if trans:
                p["TransColor"] = trans
            self.op("set_state", sid=str(sid), index=idx, state=k, props=p)

    def save(self, out):
        self.flush()
        W.save(out, self.head, self.ini, src=self.src)
        return out
