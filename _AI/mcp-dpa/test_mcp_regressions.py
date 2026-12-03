"""Kiểm tra JSON kết quả lớn và các đường vào MCP/API đi kèm skill."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = [Path.home() / folder / "skills" / "dopsoft-dpa" for folder in (".codex", ".claude")]


class McpRegressions(unittest.TestCase):
    @staticmethod
    def _call_large(arguments):
        script = '''import io, json, server
server.call = lambda name, args: {"value": "x" * 200000}
sys = server.sys
sys.stdin = io.StringIO(json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/call",
                                    "params":{"name":"large","arguments":json.loads(%r)}}))
server.main()
''' % json.dumps(arguments)
        proc = subprocess.run([sys.executable, "-c", script], cwd=HERE,
                              capture_output=True, encoding="utf-8", check=True)
        return json.loads(json.loads(proc.stdout)["result"]["content"][0]["text"])

    def test_large_result_saved_to_file(self):
        # > 20.000 ký tự: lưu bản đủ ra file, trả phần đầu + đường dẫn (tiết kiệm token, 02-03/10/2026)
        body = self._call_large({})
        self.assertTrue(body["cat_bot"])
        self.assertGreater(body["ky_tu_goc"], 190000)
        self.assertEqual(body["tool"], "large")
        self.assertTrue(Path(body["ban_du"]).exists())
        self.assertLessEqual(len(body["dau"]), 6000)

    def test_large_result_full_still_valid_json(self):
        # day_du=true mà vẫn > 190.000 ký tự: không cắt giữa JSON, báo rõ thiếu dữ liệu
        body = self._call_large({"day_du": True})
        self.assertTrue(body["truncated"])
        self.assertGreater(body["original_characters"], 190000)
        self.assertEqual(body["tool"], "large")

    def test_skill_servers_use_current_catalog(self):
        request = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}) + "\n"
        def catalog(path):
            proc = subprocess.run([sys.executable, str(path)], input=request,
                                  capture_output=True, encoding="utf-8", check=True)
            return json.loads(proc.stdout)["result"]["tools"]
        expected = catalog(HERE / "server.py")
        for base in SKILLS:
            with self.subTest(skill=str(base)):
                self.assertEqual(catalog(base / "scripts" / "server.py"), expected)

    def test_skill_parser_uses_current_source(self):
        for base in SKILLS:
            with self.subTest(skill=str(base)):
                script = ("import runpy; m=runpy.run_path(%r); "
                          "print(m['load'].__code__.co_filename)" % str(base / "scripts" / "dpa_parser.py"))
                proc = subprocess.run([sys.executable, "-c", script], capture_output=True,
                                      encoding="utf-8", check=True)
                self.assertEqual(Path(proc.stdout.strip()).resolve(), HERE / "dpa_parser.py")


if __name__ == "__main__":
    unittest.main()
