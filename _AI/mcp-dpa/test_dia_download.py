# -*- coding: utf-8 -*-
"""Kiểm thử emu/dia_download.py (nạp HMI qua dây mạng — 14/10/2026), phần chạy được không cần DIAScreen / panel:

- kiem_ini: bản DOPSoft.ini sạch -> []; bản bị DIAScreen ghi lệch (đúng các khoá đã hỏng ngày 14/10) -> báo đủ;
  mất CRLF -> báo; CommInterface lạ -> báo.
- nap_mang từ chối ngay (không mở DIAScreen) khi ini hỏng.
- MCP dpa_nap_panel_mang: không truyền xac_nhan='NAP' thì là chạy THỬ (không bao giờ nạp nhầm).
Chạy: python -m unittest test_dia_download -v
"""
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "emu"))

import dia_download as X  # noqa: E402

SACH = ("[ENVIRONMENT]\r\nOutputPath=C:\\out\r\nLanguage=English\r\nSkinPath=DOP-B\r\nCommInterface=2\r\n"
        "StaticIP=0.0.0.0\r\nHMIPackagesInfoFileName=HMIPackages_1.8.0.xml\r\n[END]\r\n")
HONG_1410 = ("[ENVIRONMENT]\r\nOutputPath=C:\\out\r\nLanguage=\r\nSkinPath=\r\nCommInterface=83416732\r\n"
             "HMIPackagesInfoFileName=HMIPackages.xml\r\n[END]\r\n")


class KiemIni(unittest.TestCase):
    def _ghi(self, noi_dung):
        f = tempfile.NamedTemporaryFile("wb", suffix=".ini", delete=False)
        f.write(noi_dung.encode("latin1"))
        f.close()
        self.addCleanup(os.remove, f.name)
        return f.name

    def test_ban_sach(self):
        with mock.patch.object(X, "INI", self._ghi(SACH)):
            self.assertEqual(X.kiem_ini(), [])

    def test_ban_hong_14_10(self):
        with mock.patch.object(X, "INI", self._ghi(HONG_1410)):
            loi = " | ".join(X.kiem_ini())
        for k in ("HMIPackagesInfoFileName", "Language", "SkinPath", "CommInterface"):
            self.assertIn(k, loi)

    def test_mat_crlf(self):
        with mock.patch.object(X, "INI", self._ghi(SACH.replace("\r\n", "\n").replace("Language", "\r\nLanguage", 1))):
            self.assertTrue(any("CRLF" in x for x in X.kiem_ini()))

    def test_nap_tu_choi_khi_ini_hong(self):
        with mock.patch.object(X, "INI", self._ghi(HONG_1410)), \
                mock.patch.object(X.D, "dia_pids", return_value=[]), \
                mock.patch.object(X.subprocess, "Popen") as po:
            with self.assertRaises(X.LoiNap):
                X.nap_mang(__file__)
            po.assert_not_called()

    def test_tu_choi_khi_dang_co_diascreen(self):
        with mock.patch.object(X.D, "dia_pids", return_value=[1234]), \
                mock.patch.object(X.subprocess, "Popen") as po:
            with self.assertRaises(X.LoiNap):
                X.nap_mang(__file__)
            po.assert_not_called()


class McpChiThuKhiChuaXacNhan(unittest.TestCase):
    def test_khong_xac_nhan_la_thu(self):
        import t_exact
        goi = {}

        def gia(path, ip, thu, log):
            goi["thu"] = thu
            return {"nap": False}
        with mock.patch.object(X, "nap_mang", gia):
            t_exact.dpa_nap_panel_mang(__file__)
            self.assertTrue(goi["thu"])
            t_exact.dpa_nap_panel_mang(__file__, xac_nhan="nap")      # sai chữ hoa -> vẫn chỉ THỬ
            self.assertTrue(goi["thu"])
            t_exact.dpa_nap_panel_mang(__file__, xac_nhan="NAP")
            self.assertFalse(goi["thu"])


if __name__ == "__main__":
    unittest.main()
