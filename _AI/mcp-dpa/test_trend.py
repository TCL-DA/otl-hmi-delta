# -*- coding: utf-8 -*-
"""Kiểm thử nhóm đồ thị lịch sử (t_trend) trên bản thử thật OTL-30A T-B13 -> T-B14 (đã chạy panel 07/10/2026)."""
import os
import tempfile
import unittest

import dpa_writer as dpw
import t_trend

AP4 = "F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4/nap/"
B13, B14 = AP4 + "T-B13_nap.dpa", AP4 + "T-B14_nap.dpa"
KENH_B14 = [{"kenh": 6, "mau": "#1828D2", "day": 3}, {"kenh": 5, "mau": "#B23024", "day": 2},
            {"kenh": 4, "mau": "#2870B0", "day": 2}, {"kenh": 1, "mau": "#CC4078", "day": 2}]


def _do_thi(path, sid, pid):
    for e, _s in dpw.elements_of(dpw.decode(path)[1], sid):
        if dpw.getk(bytes(e), "nPartsID") == pid:
            return bytes(e)


@unittest.skipUnless(os.path.exists(B13) and os.path.exists(B14), "không có bản thử OTL-30A")
class TrendTests(unittest.TestCase):
    def test_doc_kenh_va_bo_ghi(self):
        r = t_trend.dpa_trend_get(B14, 2)
        dt = r["do_thi"][0]
        self.assertEqual(dt["parts_id"], "77")
        k6 = [k for k in dt["kenh"] if k["kenh"] == 6][0]
        self.assertEqual((k6["mempos"], k6["mau_ve"], k6["day"]), (1, "#1828D2", 3))
        self.assertEqual(dt["luoi"], "8")
        self.assertEqual(dt["thu_phong"]["XZoomInVar"], "$944.0")
        b1 = r["history"]["bo_ghi"][0]
        self.assertEqual((b1["chu_ky_ms"], b1["o_xoa"], b1["doc"]), ("12500", "$945.0", "$600"))

    def test_ghi_trung_tung_byte_ban_da_chay_panel(self):
        with tempfile.TemporaryDirectory() as d:
            p = B13
            for sid, pid in (("2", 77), ("21", 11)):
                out = os.path.join(d, "t%s.dpa" % sid)
                dpw.apply(p, out, "trend_set", sid=sid, parts_id=pid, kenh=KENH_B14, luoi=8)
                p = out
            for sid, pid in (("2", "77"), ("21", "11")):
                self.assertEqual(_do_thi(p, sid, pid), _do_thi(B14, sid, pid))

    def test_tu_choi_phan_tu_khong_phai_do_thi(self):
        ini = dpw.decode(B13)[1]
        with self.assertRaises(dpw.DpaWriteError):
            dpw.OPS["trend_set"](ini, sid="2", parts_id=22, luoi=3)


if __name__ == "__main__":
    unittest.main()
