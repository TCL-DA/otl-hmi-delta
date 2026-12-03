# -*- coding: utf-8 -*-
"""Kiem cac tinh nang v4 qua dung giao thuc MCP (stdio JSON-RPC).

Moi cong cu ghi: ghi ra file tam -> DOC LAI bang cong cu doc -> so voi gia tri
vua ghi. Khong bao gio ghi vao file nguon.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = (r"F:\File-Manual\27_Update_2025"
       r"\CMS_30_2025_Update_v3.5.3 (option_Auto_Turnoff_Burner)\CMS_30_0825.dpa")
TMP = tempfile.mkdtemp(prefix="dpa_v4_")
T = lambda n: os.path.join(TMP, n)

LUA = "-- OTL test\nlocal x = 0\nwhile true do\n  x = x + 1\n  sys.Sleep(250)\nend\n"

STEPS = [
    ("initialize", {"protocolVersion": "2025-06-18"}),
    ("ping", {}),
    ("tools/list", {}),
    ("dpa_lua", {"path": SRC}),
    ("dpa_network", {"path": SRC}),
    ("dpa_history", {"path": SRC}),
    ("dpa_validate", {"path": SRC}),
    ("dpa_export", {"path": SRC, "out_dir": T("csv")}),
    ("dpa_set_lua", {"path": SRC, "code": LUA, "out": T("lua.dpa")}),
    ("dpa_lua", {"path": T("lua.dpa")}),
    ("dpa_validate", {"path": T("lua.dpa")}),
    ("dpa_set_alarm", {"path": SRC, "no": 2, "out": T("alarm.dpa"),
                       "vi": "Kết thúc rang — THỬ", "enabled": False}),
    ("dpa_alarms", {"path": T("alarm.dpa")}),
    ("dpa_replace_address", {"path": SRC, "mapping": {"40020": "40021"}}),
    ("dpa_replace_address", {"path": SRC, "mapping": {"40085": "40086"},
                             "dry_run": False, "out": T("addr.dpa")}),
    ("dpa_addresses", {"path": T("addr.dpa"), "filter": "{Link2}1@W4008"}),
    ("dpa_validate", {"path": T("addr.dpa")}),
    ("dpa_preview", {"path": SRC, "screen_id": "2", "out_png": T("p2.png")}),
    # phai BI TU CHOI: ghi de len file nguon
    ("dpa_set_alarm", {"path": T("alarm.dpa"), "no": 2, "out": T("alarm.dpa"),
                       "en": "x"}),
]


def main():
    lines = []
    for i, (name, args) in enumerate(STEPS):
        if name in ("initialize", "ping", "tools/list"):
            lines.append({"jsonrpc": "2.0", "id": i, "method": name, "params": args})
        else:
            lines.append({"jsonrpc": "2.0", "id": i, "method": "tools/call",
                          "params": {"name": name, "arguments": args}})
    p = subprocess.run([sys.executable, os.path.join(HERE, "server.py")],
                       input="".join(json.dumps(x) + "\n" for x in lines).encode(),
                       capture_output=True, timeout=600)
    res = {}
    for ln in p.stdout.decode("utf-8", "replace").splitlines():
        if ln.strip():
            r = json.loads(ln)
            res[r["id"]] = r

    def body(i):
        return json.loads(res[i]["result"]["content"][0]["text"])

    def err(i):
        return res[i]["result"].get("isError", False)

    checks = [
        ("thuong luong 2025-06-18",
         res[0]["result"]["protocolVersion"] == "2025-06-18"),
        ("ping", res[1].get("result") == {}),
        # Kiểm tính duy nhất và công cụ bắt buộc, không khóa vào số lượng lịch sử.
        ("danh muc cong cu + annotations",
         {"dpa_info", "dpa_validate", "dpa_set_lua", "dpa_set_alarm", "dpa_preview"}
         <= {t["name"] for t in res[2]["result"]["tools"]} and
         len({t["name"] for t in res[2]["result"]["tools"]}) == len(res[2]["result"]["tools"]) and
         all("annotations" in t for t in res[2]["result"]["tools"])),
        ("set_lua la cong cu ghi",
         not [t for t in res[2]["result"]["tools"]
              if t["name"] == "dpa_set_lua"][0]["annotations"]["readOnlyHint"]),
        ("doc Lua goc", body(3)["present"] and body(3)["files"][0]["name"] == "Main"),
        ("mang: remote_control bat + canh bao",
         body(4)["services"]["remote_control"]["enabled"] and body(4)["warnings"]),
        ("mang: khong lo mat khau", "12345678" not in json.dumps(body(4))),
        ("history co cot Drum/Air/Gas",
         "Gas" in body(5)["buffers"][0]["columns"]),
        ("file goc hop le + repack trung byte",
         body(6)["ok"] and body(6)["repack_identical"]),
        ("xuat 3 CSV", len(body(7)["files"]) == 3 and
         all(os.path.isfile(f["file"]) for f in body(7)["files"].values())),
        ("set_lua ghi", not err(8)),
        ("doc lai Lua dung ma moi", body(9)["files"][0]["code"] == LUA),
        ("file Lua hop le", body(10)["ok"]),
        ("set_alarm ghi", not err(11) and body(11)["before"]["en"]),
        ("doc lai canh bao 2 dung chu + da tat",
         [a for a in body(12)["alarms"] if a["no"] == 2][0]["messages"][1]
         == "Kết thúc rang — THỬ" and
         [a for a in body(12)["alarms"] if a["no"] == 2][0]["enabled"] is False),
        ("dry_run 40020 sua ca dong macro",
         body(13)["dry_run"] and body(13)["macro_lines_changed"] > 0),
        ("doi 40085 -> 40086 ghi", body(14)["var_changed"] >= 1 and not err(14)),
        ("doc lai: het 40085",
         not [a for a in body(15)["addresses"] if a["addr"].endswith("W40085")]),
        ("file doi dia chi hop le", body(16)["ok"]),
        ("preview tra anh PNG",
         any(c["type"] == "image" for c in res[17]["result"]["content"])),
        ("cam ghi de file nguon",
         err(18) and "file nguon" in res[18]["result"]["content"][0]["text"]),
    ]
    ok = 0
    for name, good in checks:
        print("  %s  %s" % ("DAT" if good else "LOI", name))
        ok += bool(good)
    print("\nket qua: %d/%d dat   (thu muc thu: %s)" % (ok, len(checks), TMP))
    if p.stderr.strip():
        print("stderr:", p.stderr.decode("utf-8", "replace")[:600])
    sys.exit(0 if ok == len(checks) else 1)


if __name__ == "__main__":
    main()
