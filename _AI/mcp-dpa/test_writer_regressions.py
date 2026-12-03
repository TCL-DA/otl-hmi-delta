# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy cho các lỗi ghi và tách section của file DPA."""

import os
import tempfile
import unittest

import dpa_writer as writer
import t_element  # noqa: F401 - đăng ký các thao tác đối tượng vào writer.OPS


def _ini_hai_man(macro=b""):
    """Tạo payload nhỏ có hai màn và một macro tùy chọn trong phần tử đầu."""
    macro_field = (b"AfterExecMacroLen=%d\r\n" % len(macro) + macro
                   if macro else b"")
    return (b"[Screen]\r\nID=1\r\n"
            b"[Element]\r\nnPartsID=1\r\n" + macro_field +
            b"[State]\r\nFontColor=0\r\n"
            b"[Screen]\r\nID=2\r\n"
            b"[Element]\r\nnPartsID=1\r\n"
            b"[State]\r\nFontColor=0\r\n"
            b"[END]\r\n")


class WriterRegressionTests(unittest.TestCase):
    def test_el_set_colors_doi_mau_chuoi_va_dong_bo_stop_color(self):
        ini = _ini_hai_man()

        changed, result = writer.OPS["el_set_colors"](
            ini, sid="1", indices=[0], fill="#CDD0D3")

        self.assertEqual(result["changed"], 1)
        state = writer.elements_of(changed, "1")[0][1][0]
        expected = str(writer.color("#CDD0D3"))
        self.assertEqual(writer.getk(state, "FgFillColor"), expected)
        self.assertEqual(writer.getk(state, "FgFillStopColor0"), expected)
        self.assertEqual(writer.getk(state, "FgFillStopColor1"), expected)
        self.assertNotIn(b"#CDD0D3", state)

    def test_rebuild_screen_giu_muc_phu_sau_screen(self):
        """PH-52: sua mot phan tu khong duoc lam mat [AuxKeyElement] dung ngay sau [Screen]."""
        ini = (b"[Screen]\r\nID=1\r\n"
               b"[AuxKeyElement]\r\n"
               b"[Element]\r\nnPartsID=1\r\nX=0\r\n"
               b"[State]\r\nFontColor=0\r\n"
               b"[Element]\r\nnPartsID=2\r\nX=0\r\n"
               b"[State]\r\nFontColor=0\r\n"
               b"[Screen]\r\nID=2\r\n"
               b"[Element]\r\nnPartsID=1\r\n"
               b"[State]\r\nFontColor=0\r\n"
               b"[END]\r\n")

        changed, _ = writer.OPS["delete_element"](ini, sid="1", index=0)

        self.assertEqual([n for _a, _b, n in writer.sections(changed)][:3],
                         ["Screen", "AuxKeyElement", "Element"])
        self.assertEqual(len(writer.elements_of(changed, "1")), 1)
        self.assertEqual(len(writer.elements_of(changed, "2")), 1)
        items = writer.elements_of(ini, "1")
        self.assertEqual(writer._rebuild_screen(ini, "1", items), ini)

    def test_sections_bo_qua_tieu_de_gia_trong_macro(self):
        macro = (b"\x02REV\r\n[Screen]\r\nID=999\r\n"
                 b"[Element]\r\nnPartsID=999\r\n")
        ini = _ini_hai_man(macro)

        self.assertEqual(writer.screen_ids(ini), [1, 2])
        self.assertEqual(len(writer.elements_of(ini, "1")), 1)
        self.assertEqual(len(writer.elements_of(ini, "2")), 1)
        self.assertIsInstance(writer.sections(ini), tuple)

    def test_sections_nhan_application_sau_tien_to_nhi_phan(self):
        prefix = b"\x20\x01\x08\x10\x05I,)-D7\x07\x16\x01\x01\nD!\x00\r\x10\x0b\x16D"
        ini = (prefix + b"[Application]\r\nVersion=4.00.10.17\r\n"
               + _ini_hai_man())

        names = [name for _, _, name in writer.sections(ini)]
        self.assertEqual(names[:2], ["Application", "Screen"])

    def test_sections_bo_qua_tieu_de_gia_trong_picture_bank(self):
        fake = (b"DOP-100IMAGE1.0\r\n[Screen]\r\nID=999\r\n"
                b"[Element]\r\nnPartsID=999\r\n")
        ini = (b"[Application]\r\nName=TEST\r\n"
               + b"[Picture]\r\nSize=%d\r\n" % len(fake) + fake
               + b"\r\n[Screen]\r\nID=1\r\n[END]\r\n")

        self.assertEqual(writer.screen_ids(ini), [1])
        names = [name for _, _, name in writer.sections(ini)]
        self.assertEqual(names, ["Application", "Picture", "Screen", "END"])

    def test_decode_tu_choi_gzip_bi_cat_ngan(self):
        payload = _ini_hai_man()
        packed = writer.encode(b"ABPD-test", payload)
        with tempfile.TemporaryDirectory(prefix="dpa_writer_reg_") as tmp:
            valid = os.path.join(tmp, "valid.dpa")
            truncated = os.path.join(tmp, "truncated.dpa")
            trailing = os.path.join(tmp, "trailing.dpa")
            with open(valid, "wb") as f:
                f.write(packed)
            with open(truncated, "wb") as f:
                f.write(packed[:-4])
            with open(trailing, "wb") as f:
                f.write(packed + b"du-lieu-thua")

            _, decoded = writer.decode(valid)
            self.assertEqual(decoded, payload)
            with self.assertRaisesRegex(writer.DpaWriteError, "cat ngan"):
                writer.decode(truncated)
            with self.assertRaisesRegex(writer.DpaWriteError, "du lieu thua"):
                writer.decode(trailing)


if __name__ == "__main__":
    unittest.main()
