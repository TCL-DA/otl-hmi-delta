# -*- coding: utf-8 -*-
"""Hồi quy cho mô hình lõi, cache và phép tìm khoá văn bản."""

import os
import shutil
import tempfile
import time
import unittest
from unittest import mock

import dpa_core as core
import dpa_writer as dpw
import t_misc


SRC = (r"F:\File-Manual\27_Update_2025"
       r"\CMS_30_2025_Update_v3.5.3 (option_Auto_Turnoff_Burner)"
       r"\CMS_30_0825.dpa")


def legacy_model(path):
    """Cách dựng v6.7 dùng để chứng minh mô hình mới không đổi dữ liệu trả về."""
    _head, ini = core.ini_of(path)
    rows = []
    for screen in core.screens_of(ini):
        for n, (element, states) in enumerate(dpw.elements_of(ini, screen["id"])):
            rows.append(core.el_row(screen["id"], n, element, states))
    return {"ini": ini, "panel": core.panel_size(ini),
            "screens": core.screens_of(ini), "elements": rows}


class CoreModelRegressionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.path.isfile(SRC):
            raise unittest.SkipTest("Không có file DPA kiểm thử đã được cho phép")

    def setUp(self):
        core.clear_caches()

    def test_model_matches_legacy_fixture(self):
        expected = legacy_model(SRC)
        core.clear_caches()
        actual = core.model(SRC)
        self.assertEqual(actual, expected)
        self.assertEqual(len(actual["screens"]), 11)
        self.assertEqual(len(actual["elements"]), 700)

    def test_model_scans_sections_once_and_reuses_cache(self):
        original = dpw.sections
        with mock.patch.object(dpw, "sections", wraps=original) as sections:
            core.model(SRC)
            self.assertEqual(sections.call_count, 1)
            core.model(SRC)
            self.assertEqual(sections.call_count, 1)

    def test_cached_model_isolated_from_caller_mutation(self):
        first = core.model(SRC)
        original_name = first["screens"][0]["name"]
        original_x = first["elements"][0]["kv"].get("X")
        first["screens"][0]["name"] = "ĐÃ SỬA NHẦM"
        first["elements"][0]["kv"]["X"] = "999999"

        second = core.model(SRC)
        self.assertEqual(second["screens"][0]["name"], original_name)
        self.assertEqual(second["elements"][0]["kv"].get("X"), original_x)

    def test_cache_invalidates_when_file_changes(self):
        with tempfile.TemporaryDirectory(prefix="dpa_core_cache_") as tmpdir:
            path = os.path.join(tmpdir, "cache.dpa")
            shutil.copy2(SRC, path)
            before = core.model(path)
            head, ini = dpw.decode(path)
            bounds = dpw.sections(ini)
            a, b, _name = next(row for row in bounds if row[2] == "Screen")
            changed_name = "CACHE ĐÃ ĐỔI"
            ini2 = ini[:a] + dpw.setstr(ini[a:b], "wTextLen", changed_name) + ini[b:]
            with open(path, "wb") as fh:
                fh.write(dpw.encode(head, ini2))
            st = os.stat(path)
            now = max(time.time_ns(), st.st_mtime_ns + 1_000_000)
            os.utime(path, ns=(st.st_atime_ns, now))

            after = core.model(path)
            self.assertNotEqual(before["screens"][0]["name"], changed_name)
            self.assertEqual(after["screens"][0]["name"], changed_name)


class FindKeyRegressionTest(unittest.TestCase):
    def setUp(self):
        long_value = b"L" * 512
        fake_macro_key = b"\r\nFake-Key=must-not-leak\r\n"
        self.long_value = long_value.decode("ascii")
        self.ini = (
            b"Top-Key=first-line\r\n"
            b"[Screen]\r\nID=7\r\n"
            b"Screen-Key=" + long_value + b"\r\n"
            b"AfterExecMacroLen=" + str(len(fake_macro_key)).encode("ascii") + b"\r\n"
            + fake_macro_key + b"\r\n"
            b"[END]\r\n"
        )

    def test_first_line_hyphen_long_value_and_macro_binary(self):
        with mock.patch.object(t_misc, "ini_of", return_value=(b"", self.ini)):
            result = t_misc.find_key("unused.dpa", r"Key$")
        self.assertEqual([h["key"] for h in result["hits"]],
                         ["Top-Key", "Screen-Key"])
        self.assertEqual(result["hits"][1]["value"], self.long_value)
        self.assertEqual(result["hits"][1]["screen"], "7")
        self.assertFalse(result["truncated"])

    def test_limit_validation_and_truncated_flag(self):
        with mock.patch.object(t_misc, "ini_of", return_value=(b"", self.ini)):
            result = t_misc.find_key("unused.dpa", r"Key$", limit=1)
            self.assertTrue(result["truncated"])
            self.assertEqual(result["count"], 1)
            with self.assertRaises(ValueError):
                t_misc.find_key("unused.dpa", r"Key$", limit=0)
            with self.assertRaises(ValueError):
                t_misc.find_key("unused.dpa", r"Key$", limit=1001)


if __name__ == "__main__":
    unittest.main(verbosity=2)
