# -*- coding: utf-8 -*-
"""Kiem cac tinh nang v5 qua dung giao thuc MCP (stdio JSON-RPC).

Moi cong cu ghi: ghi ra file tam -> DOC LAI -> so voi gia tri vua ghi.
Khong bao gio ghi vao file nguon.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = (r"F:\File-Manual\27_Update_2025"
       r"\CMS_30_2025_Update_v3.5.3 (option_Auto_Turnoff_Burner)\CMS_30_0825.dpa")
TMP = tempfile.mkdtemp(prefix="dpa_v5_")
T = lambda n: os.path.join(TMP, n)

STEPS = [
    ("dpa_element_detail", {"path": SRC, "screen_id": "2", "index": 0}),      # 0
    ("dpa_screen_refs", {"path": SRC, "screen_id": "2"}),                    # 1
    ("dpa_recipe_data", {"path": SRC}),                                      # 2
    ("dpa_list_elements", {"path": SRC, "screen_id": "2", "limit": 500}),    # 3
    ("dpa_set_state", {"path": SRC, "screen_id": "2", "index": 0,            # 4
                       "props": {"FontColor": "#E5670B"}, "out": T("st.dpa")}),
    ("dpa_element_detail", {"path": T("st.dpa"), "screen_id": "2", "index": 0}),
    ("dpa_copy_element", {"path": SRC, "screen_id": "2", "index": 0,         # 6
                          "to_screen": "3", "x": 11, "y": 22,
                          "out": T("cp.dpa")}),
    ("dpa_list_elements", {"path": T("cp.dpa"), "screen_id": "3", "limit": 500}),
    ("dpa_delete_element", {"path": SRC, "screen_id": "2", "index": 0,       # 8
                            "out": T("del.dpa")}),
    ("dpa_list_elements", {"path": T("del.dpa"), "screen_id": "2", "limit": 500}),
    ("dpa_delete_screen", {"path": SRC, "screen_id": "6",                    # 10
                           "out": T("dscr.dpa")}),   # phai TU CHOI: con cho tro
    ("dpa_set_screen", {"path": SRC, "screen_id": "3", "name_en": "TEST EN", # 11
                        "name_vi": "THỬ VI", "bg": "#EDEFF2",
                        "out": T("scr.dpa")}),
    ("dpa_screens", {"path": T("scr.dpa")}),                                 # 12
    ("dpa_set_comm", {"path": SRC, "baud": 57600, "retry": 3,                # 13
                      "out": T("comm.dpa")}),
    ("dpa_comm", {"path": T("comm.dpa")}),                                   # 14
    ("dpa_set_network", {"path": SRC, "service": "remote", "enabled": False, # 15
                         "password": "Otl2026", "out": T("net.dpa")}),
    ("dpa_network", {"path": T("net.dpa")}),                                 # 16
    ("dpa_set_history", {"path": SRC, "samples": 5000,                       # 17
                         "columns": {"6": "BT"}, "out": T("his.dpa")}),
    ("dpa_history", {"path": T("his.dpa")}),                                 # 18
    ("dpa_set_recipe", {"path": SRC, "group": 5, "values": [1234],           # 19
                        "out": T("rcp.dpa")}),
    ("dpa_recipe_data", {"path": T("rcp.dpa")}),                             # 20
    ("dpa_batch", {"path": SRC, "out": T("batch.dpa"), "steps": [            # 21
        {"op": "set_text", "screen_id": "2", "index": 1, "vi": "LÔ 1"},
        {"op": "replace_address", "mapping": {"40085": "40086"}},
        {"op": "set_network", "service": "vnc", "password": "Abc12345"}]}),
    ("dpa_validate", {"path": T("batch.dpa")}),                              # 22
    ("dpa_batch", {"path": SRC, "out": T("bad.dpa"), "steps": [              # 23
        {"op": "set_text", "screen_id": "2", "index": 1, "vi": "X"},
        {"op": "delete_element", "screen_id": "2", "index": 99999}]}),
    ("dpa_macros", {"path": SRC, "kind": "BackgroundMacro", "limit": 1}),    # 24
    ("dpa_validate", {"path": T("cp.dpa")}),                                 # 25
    ("dpa_validate", {"path": T("del.dpa")}),                                # 26
]


def main():
    lines = [{"jsonrpc": "2.0", "id": 900, "method": "initialize", "params": {}}]
    for i, (name, args) in enumerate(STEPS):
        lines.append({"jsonrpc": "2.0", "id": i, "method": "tools/call",
                      "params": {"name": name, "arguments": args}})
    p = subprocess.run([sys.executable, os.path.join(HERE, "server.py")],
                       input="".join(json.dumps(x) + "\n" for x in lines).encode(),
                       capture_output=True, timeout=900)
    res = {}
    for ln in p.stdout.decode("utf-8", "replace").splitlines():
        if ln.strip():
            r = json.loads(ln)
            res[r["id"]] = r

    def txt(i):
        return res[i]["result"]["content"][0]["text"]

    def body(i):
        return json.loads(txt(i))

    def err(i):
        return res[i]["result"].get("isError", False)

    n_src2 = body(3)["total"]
    checks = [
        ("element_detail co khoa + State",
         "X" in body(0)["element"] and isinstance(body(0)["states"], list)),
        ("screen_refs man 2 co cho tro", body(1)["count"] > 0),
        ("recipe 50 nhom", body(2)["groups_count"] == 50),
        ("set_state doc lai FontColor",
         body(5)["states"] and all(s.get("FontColor") == str(0x0B67E5)
                                   for s in body(5)["states"])),
        ("copy_element sang man 3 dung x/y",
         not err(6) and body(7)["elements"][-1]["x"] == "11"
         and body(7)["elements"][-1]["y"] == "22"),
        ("delete_element bot 1", body(9)["total"] == n_src2 - 1),
        ("delete_screen bi tu choi (con cho tro)",
         err(10) and "tro toi" in txt(10)),
        ("set_screen doc lai ten",
         [s for s in body(12)["screens"] if s["id"] == "3"][0]["name"] == "TEST EN"),
        ("set_comm doc lai baud 57600",
         body(14)["serial"].get("baud0") == "57600"),
        ("set_network: remote tat, het canh bao remote",
         body(16)["services"]["remote_control"]["enabled"] is False and
         not body(16)["services"]["remote_control"]["password_is_default"]),
        ("set_history doc lai cot 6 = BT",
         "BT" in body(18)["buffers"][0]["columns"] and
         body(18)["buffers"][0]["samples"] == "5000"),
        ("set_recipe doc lai nhom 5", body(20)["groups"][4] == [1234]),
        ("batch 3 buoc ghi 1 lan", not err(21) and body(21)["steps"] == 3),
        ("file batch hop le", body(22)["ok"]),
        ("batch hong 1 buoc -> khong ghi file",
         err(23) and not os.path.exists(T("bad.dpa"))),
        ("macro doc sach (khong rac REV)",
         not any("REV" in ln for ln in body(24)["macros"][0]["lines"])),
        ("file copy/delete hop le", body(25)["ok"] and body(26)["ok"]),
        ("khong lo mat khau moi", "Otl<PIN>" not in txt(15) + txt(16)),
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
