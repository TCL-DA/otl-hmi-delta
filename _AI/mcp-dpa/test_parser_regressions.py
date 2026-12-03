"""Hồi quy parser: ranh giới nhị phân, cache và gzip bị cắt ngang."""

import gzip
import importlib.util
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import mock_open, patch

import dpa_parser as parser
import dpa_writer as writer


class ParserRegressionTests(unittest.TestCase):
    def setUp(self):
        parser._cache.clear()

    def tearDown(self):
        parser._cache.clear()

    def test_fake_sections_inside_macro_are_ignored(self):
        source = b"// [FAKE]\r\n[Screen]\r\nID=999\r\n[Element]\r\nType=99"
        macro = writer.macro_build([
            (b"\0" * 4, [source, b"", b"", b"", b""], b"\0" * 12)
        ])
        ini = (b"[Screen]\r\nID=1\r\n[Element]\r\nType=1\r\n"
               b"AfterExecMacroLen=" + str(len(macro)).encode() + b"\r\n" + macro
               + b"\r\n[State]\r\nFontColor=1\r\n"
               b"[Element]\r\nType=5\r\n[END]\r\n")
        self.assertEqual([s["id"] for s in parser.screens(ini)], ["1"])
        self.assertEqual([e["type"] for e in parser.elements(ini)], ["1", "5"])
        self.assertEqual([e["screen_id"] for e in parser.elements(ini)], ["1", "1"])
        self.assertEqual(len(parser.elements(ini, "1")), 2)
        self.assertEqual(len(parser.elements(ini, "999")), 0)
        self.assertEqual(parser.sections_census(ini),
                         {"Element": 2, "Screen": 1, "State": 1, "END": 1})
        self.assertIn(macro, parser._sections(ini, "Element")[0])

    def test_application_after_binary_preamble(self):
        ini = (b"\x20\x01\x08\x10" * 11 + b"[Application]\r\n"
               b"Name=TEST\r\nbaud0=115200\r\n[END]\r\n")
        self.assertEqual(parser.app_info(ini), {"Name": "TEST", "baud0": "115200"})
        self.assertEqual(parser.comm_info(ini), {"serial": {"baud0": "115200"}})

    def test_real_project_outputs_match_legacy_parser(self):
        # So toàn bộ giá trị trả về, không chỉ số lượng hoặc trạng thái thành công.
        baseline = os.path.join(os.path.dirname(__file__),
                                "_bak_20261002_codex", "dpa_parser.py")
        fixtures = [
            r"F:\File-Manual\27_Update_2025\CMS_30_2025_Update_v3.5.3 (option_Auto_Turnoff_Burner)\CMS_30_0825.dpa",
            r"F:\File-Manual\27_Update_2025\CMS_30_2025_Update_v3.5 (Profile name)\CMS_30_0725.dpa",
        ]
        if not os.path.isfile(baseline) or not all(os.path.isfile(p) for p in fixtures):
            self.skipTest("Thiếu parser gốc hoặc project mẫu cục bộ để đối chiếu")
        spec = importlib.util.spec_from_file_location("dpa_parser_baseline", baseline)
        legacy = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(legacy)
        for path in fixtures:
            data = parser.load(path)
            for name in ("app_info", "comm_info", "screens", "elements", "addresses",
                         "alarms", "macros", "macro_calls", "recipe_data", "recipes",
                         "lua", "network", "history"):
                with self.subTest(file=os.path.basename(path), function=name):
                    self.assertEqual(getattr(parser, name)(data), getattr(legacy, name)(data))

    def test_cache_invalidates_nanosecond_change(self):
        # Float mtime giống nhau; chỉ nano giây thay đổi.
        stamp = SimpleNamespace(st_mtime=2000000000.0,
                                st_mtime_ns=2000000000000000000, st_size=10)
        with patch.object(parser.os.path, "isfile", return_value=True), \
                patch.object(parser.os, "stat", return_value=stamp), \
                patch("builtins.open", mock_open(read_data=b"payload")), \
                patch.object(parser, "_payload", side_effect=[b"old", b"new"]) as decode:
            self.assertEqual(parser.load("cache-test.dpa"), b"old")
            stamp.st_mtime_ns += 100
            self.assertEqual(parser.load("cache-test.dpa"), b"new")
            self.assertEqual(decode.call_count, 2)
            self.assertEqual(len(parser._cache), 1)

    def test_cache_invalidates_size_change(self):
        stamp = SimpleNamespace(st_mtime_ns=1, st_size=10)
        with patch.object(parser.os.path, "isfile", return_value=True), \
                patch.object(parser.os, "stat", return_value=stamp), \
                patch("builtins.open", mock_open(read_data=b"payload")), \
                patch.object(parser, "_payload", side_effect=[b"old", b"new"]):
            self.assertEqual(parser.load("cache-test.dpa"), b"old")
            stamp.st_size += 1
            self.assertEqual(parser.load("cache-test.dpa"), b"new")
            self.assertEqual(len(parser._cache), 1)

    def test_cache_normalizes_path_and_reuses_payload(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "source.dpa")
            with open(path, "wb") as stream:
                stream.write(writer.encode(b"", b"[END]\r\n"))
            alternate = os.path.join(directory, ".", "source.dpa")
            self.assertIs(parser.load(path), parser.load(alternate))
            self.assertEqual(len(parser._cache), 1)

    def test_cache_evicts_least_recent_path(self):
        stamp = SimpleNamespace(st_mtime_ns=1, st_size=10)
        with patch.object(parser.os.path, "isfile", return_value=True), \
                patch.object(parser.os, "stat", return_value=stamp), \
                patch("builtins.open", mock_open(read_data=b"payload")), \
                patch.object(parser, "_payload", return_value=b"ini") as decode:
            for number in range(parser._CACHE_LIMIT):
                parser.load("cache-%d.dpa" % number)
            parser.load("cache-0.dpa")
            parser.load("cache-new.dpa")
            self.assertEqual(len(parser._cache), parser._CACHE_LIMIT)
            paths = {key[0] for key in parser._cache}
            self.assertIn(os.path.normcase(os.path.realpath("cache-0.dpa")), paths)
            self.assertNotIn(os.path.normcase(os.path.realpath("cache-1.dpa")), paths)
            self.assertEqual(decode.call_count, parser._CACHE_LIMIT + 1)

    def test_truncated_gzip_raises_parser_error(self):
        packed = gzip.compress(b"[END]\r\n".translate(parser._XOR_TBL))
        with self.assertRaises(parser.DpaError):
            parser._payload(packed[:-4])


if __name__ == "__main__":
    unittest.main()
