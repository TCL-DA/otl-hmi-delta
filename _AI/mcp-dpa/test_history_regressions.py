# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy cho luật [History] đo trên DIAScreen 1.8 + panel DOP-110WS thật (07/10/2026)."""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "emu"))

import dpa_writer as writer  # noqa: E402
import dia_compile  # noqa: E402


def _ini(clear01=b"None", clear02=b"None", chung=b"{Link2}1@W40054"):
    return (b"[Application]\r\nX=1\r\n"
            b"[History]\r\nHistoryClearVar=" + chung + b"\r\nHistoryCount=2\r\n"
            b"DataClearVar01=" + clear01 + b"\r\nSampleCycle01=9000\r\n"
            b"DataClearVar02=" + clear02 + b"\r\n"
            b"[END]\r\n")


class HistoryRegressionTests(unittest.TestCase):
    def test_o_xoa_bo_ghi_la_word_bi_chan(self):
        errs = writer.history_errors(_ini(clear01=b"$945"))
        self.assertEqual(len(errs), 1)
        self.assertIn("DataClearVar01", errs[0])
        self.assertIn("ID:1", errs[0])

    def test_o_xoa_bo_ghi_la_bit_qua(self):
        for v in (b"$945.0", b"{Link2}1@B5", b"$M10.3", b"None", b""):
            self.assertEqual(writer.history_errors(_ini(clear01=v, clear02=v)), [], v)

    def test_o_xoa_chung_nhan_word(self):
        # HistoryClearVar chung = word vẫn dịch được (W40054 trong bản thật)
        self.assertEqual(writer.history_errors(_ini(chung=b"{Link2}1@W40054")), [])

    def test_bo_ghi_thu_hai_cung_bi_kiem(self):
        errs = writer.history_errors(_ini(clear02=b"{Link2}1@W40054"))
        self.assertEqual(len(errs), 1)
        self.assertIn("ID:2", errs[0])

    def test_structure_errors_gom_luat_history(self):
        self.assertTrue(any("DataClearVar01" in e for e in writer.structure_errors(_ini(clear01=b"$945"))))

    def test_khong_co_section_history(self):
        self.assertEqual(writer.history_errors(b"[Application]\r\nX=1\r\n[END]\r\n"), [])

    def test_loc_dong_loi_output(self):
        rows = ["Compiling all data ...", "Check all error ...",
                "The set value of the scrolling bar is too large", "Data clearing address error (ID:1)",
                "Compiling Clock Macro ... OK"]
        self.assertEqual(dia_compile.compile_errors(rows), ["Data clearing address error (ID:1)"])


if __name__ == "__main__":
    unittest.main()
