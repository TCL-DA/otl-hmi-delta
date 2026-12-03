"""Test MCP server dpa qua dung giao thuc JSON-RPC tren stdio."""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(HERE, "server.py")

A = (r"F:\File-Manual\27_Update_2025"
     r"\CMS_30_2025_Update_v3.5 (Profile name)\CMS_30_0725.dpa")
B = (r"F:\File-Manual\27_Update_2025"
     r"\CMS_30_2025_Update_v3.5.3 (option_Auto_Turnoff_Burner)\CMS_30_0825.dpa")

CALLS = [
    ("dpa_find", {"pattern": "F:/File-Manual/**/*.dpa"}),
    ("dpa_info", {"path": B}),
    ("dpa_screens", {"path": B}),
    ("dpa_elements", {"path": B, "limit": 5}),
    ("dpa_elements", {"path": B, "screen_id": "2", "limit": 3}),
    ("dpa_addresses", {"path": B}),
    ("dpa_addresses", {"path": B, "filter": "{Link2}"}),
    ("dpa_alarms", {"path": B}),
    ("dpa_macros", {"path": B, "limit": 3}),
    ("dpa_macros", {"path": B, "kind": "AfterExecMacro", "limit": 2}),
    ("dpa_macro_calls", {"path": B}),
    ("dpa_comm", {"path": B}),
    ("dpa_recipes", {"path": B}),
    ("dpa_sections", {"path": B}),
    ("dpa_search", {"path": B, "query": "burner"}),
    ("dpa_diff", {"path_a": A, "path_b": B}),
    # loi co chu y
    ("dpa_info", {"path": r"F:\khong\ton\tai.dpa"}),
    ("cong_cu_khong_ton_tai", {}),
]


def main():
    lines = [json.dumps({"jsonrpc": "2.0", "id": 0, "method": "initialize",
                         "params": {}}),
             json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
             json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})]
    for i, (n, args) in enumerate(CALLS, start=2):
        lines.append(json.dumps({"jsonrpc": "2.0", "id": i, "method": "tools/call",
                                 "params": {"name": n, "arguments": args}},
                                ensure_ascii=False))

    p = subprocess.run([sys.executable, "-B", SERVER],
                       input="\n".join(lines) + "\n", capture_output=True,
                       text=True, encoding="utf-8", timeout=300)

    by_id = {}
    for ln in p.stdout.splitlines():
        ln = ln.strip()
        if ln:
            try:
                r = json.loads(ln)
                by_id[r.get("id")] = r
            except json.JSONDecodeError:
                pass

    print("=" * 62)
    print("TEST MCP SERVER DPA")
    print("=" * 62)
    print("initialize :", by_id.get(0, {}).get("result", {}).get("serverInfo"))
    tools = by_id.get(1, {}).get("result", {}).get("tools", [])
    print("tools/list :", len(tools), "cong cu")
    print("-" * 62)

    ok = fail = 0
    for i, (n, args) in enumerate(CALLS, start=2):
        r = by_id.get(i)
        if r is None:
            print("  [MAT ]", n)
            fail += 1
            continue
        res = r.get("result", {})
        is_err = res.get("isError", False)
        text = res.get("content", [{}])[0].get("text", "")
        expect_err = (n == "cong_cu_khong_ton_tai"
                      or "khong" in str(args) and "ton" in str(args))
        if expect_err:
            if is_err:
                print("  [OK  ] %-22s bao loi dung nhu mong doi" % n)
                ok += 1
            else:
                print("  [FAIL] %-22s le ra phai bao loi" % n)
                fail += 1
        elif is_err:
            print("  [FAIL] %-22s %s" % (n, text[:85].replace("\n", " ")))
            fail += 1
        else:
            print("  [OK  ] %-22s %d ky tu" % (n, len(text)))
            ok += 1

    print("-" * 62)
    print("KET QUA: %d dat / %d hong" % (ok, fail))
    if p.stderr.strip():
        print("\nstderr:\n", p.stderr[-1000:])
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
