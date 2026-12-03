# -*- coding: utf-8 -*-
"""Kiểm thử emu/soi_chu.py (soi tương phản chữ trên ảnh chụp — 12/10/2026) + dpa_lua_check có trình dịch thật.

Ảnh tự vẽ (không phụ thuộc file ngoài): chữ tối trên đỏ PHẢI bị báo; chữ trắng trên đỏ, chữ mực trên trắng KHÔNG;
đường kẻ / viền lọt vào hộp KHÔNG bị coi là chữ; vài điểm nền sáng lọt vào hộp không che mất chữ tối trên đỏ (ca mã '414');
phần tử đang ẩn (bit thật) được bỏ. Chạy: python -m unittest test_soi_chu -v
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "emu"))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import soi_chu  # noqa: E402

DO, MUC, TRANG = (185, 28, 28), (68, 64, 60), (255, 255, 255)
HOP = (10, 10, 190, 50)


def _font():
    for f in ("C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, 24)
    return ImageFont.load_default()


def _anh(nen, chu, mau_chu, ve_them=None):
    im = Image.new("RGB", (200, 60), (231, 229, 228))
    d = ImageDraw.Draw(im)
    d.rectangle([HOP[0], HOP[1], HOP[2] - 1, HOP[3] - 1], fill=nen)
    if chu:
        d.text((24, 16), chu, fill=mau_chu, font=_font())
    if ve_them:
        ve_them(d)
    p = os.path.join(tempfile.gettempdir(), "soi_chu_test_%d_%d.png" % (os.getpid(), abs(hash((nen, chu, mau_chu, bool(ve_them))))))
    im.save(p)
    return p


class SoiChuTests(unittest.TestCase):
    def setUp(self):
        self.goc = soi_chu.hop_co_chu
        self.pt = [(0, "đèn", "Gas shuts off", "", "0")]
        soi_chu.hop_co_chu = lambda dpa, sid: {HOP: list(self.pt)}

    def tearDown(self):
        soi_chu.hop_co_chu = self.goc

    def _soi(self, png, **kw):
        return soi_chu.soi(png, "khong-dung.dpa", 2, 3.0, **kw)

    def test_chu_toi_tren_do_bi_bao(self):
        r = self._soi(_anh(DO, "414 Gas", MUC))
        self.assertEqual(len(r["yeu"]), 1)
        self.assertLess(r["yeu"][0]["ti_le"], 2.0)

    def test_chu_trang_tren_do_va_muc_tren_trang_khong_bao(self):
        self.assertEqual(self._soi(_anh(DO, "414 Gas", TRANG))["yeu"], [])
        self.assertEqual(self._soi(_anh(TRANG, "414 Gas", MUC))["yeu"], [])

    def test_diem_nen_sang_lot_hop_khong_che_chu_toi(self):
        """Ca mã '414': hộp ô số lấn ra ngoài ô đỏ -> có mảng nền sáng đông điểm hơn nét chữ."""
        r = self._soi(_anh(DO, "414", MUC, lambda d: d.rectangle([150, 10, 189, 49], fill=(245, 245, 244))))
        self.assertEqual(len(r["yeu"]), 1)

    def test_duong_ke_khong_phai_chu(self):
        """Viền xám của phần tử khác lọt vào hộp (hộp của phần tử đang ẩn): không báo."""
        r = self._soi(_anh(TRANG, "", MUC, lambda d: (d.line([20, 30, 180, 30], fill=(180, 176, 173), width=1),
                                                     d.line([100, 14, 100, 46], fill=(180, 176, 173), width=1))))
        self.assertEqual(r["yeu"], [])

    def test_phan_tu_an_duoc_bo(self):
        self.pt = [(0, "chữ tĩnh", "Auxiliary devices", "$811.0", "0")]          # hiện khi bit = 1
        png = _anh(DO, "414 Gas", MUC)
        self.assertEqual(len(self._soi(png, doc_bit=lambda a: 1)["yeu"]), 1)       # đang hiện -> báo
        r = self._soi(png, doc_bit=lambda a: 0)                                    # đang ẩn -> bỏ
        self.assertEqual((r["yeu"], r["bo_vi_an"]), ([], 1))


class LuaCheckTests(unittest.TestCase):
    def setUp(self):
        import server  # noqa: F401  (đăng ký công cụ)
        import t_lua_project
        self.T = t_lua_project

    def test_bay_panel_that(self):
        r = self.T.check_lua('local x = os.date("%H")\nif x then pcall(function() end) end\n')
        self.assertEqual(len(r["canh_bao"]), 2)

    def test_trinh_dich_that_bat_loi_cu_phap(self):
        r = self.T.check_lua("local function f( return 1 end")
        if r["bien_dich"].startswith("khong co lupa"):
            self.skipTest("máy chưa cài lupa")
        self.assertFalse(r["ok"])
        self.assertTrue(r["bien_dich"].startswith("LOI"))

    def test_cau_lenh_nhieu_dong_khong_bao_nham(self):
        r = self.T.check_lua("local t = {1,\n  2}\nlocal s = string.format('%d',\n  t[1])\n")
        if r["bien_dich"] == "dat":
            self.assertTrue(r["ok"], r["problems"])


if __name__ == "__main__":
    unittest.main()
