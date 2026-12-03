# -*- coding: utf-8 -*-
"""Chay DU moi cong cu dang ky (dpa_core.REG) qua giao thuc MCP bang 'example'.

Dat: khong isError; file .dpa ghi ra phai qua dpa_validate; anh PNG phai co.
Chay: python test_all.py   (them -v de in ket qua tung cong cu)
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dpa_core                                             # noqa: E402
import dpa_writer as dpw                                    # noqa: E402
import t_lint, t_addr, t_screen, t_element, t_alarm_macro   # noqa: E402,F401
import t_lua_project, t_misc                                # noqa: E402,F401
import t_anh                                                # noqa: E402,F401
import t_trend                                              # noqa: E402,F401

SRC = (r"F:\File-Manual\27_Update_2025"
       r"\CMS_30_2025_Update_v3.5.3 (option_Auto_Turnoff_Burner)\CMS_30_0825.dpa")
SRC_A = (r"F:\File-Manual\27_Update_2025"
         r"\CMS_30_2025_Update_v3.5 (Profile name)\CMS_30_0725.dpa")
DIR = r"F:\File-Manual\27_Update_2025"
FW = r"f:\Project\100_OTL_06ALS - CMS - Cacao\include\Define.h"
SRC_WEB = r"C:\Users\truon\Desktop\GATE_DIASCREEN\HMI_OTL_NANGCAP.dpa"  # co [WEB_OUTPUT]
TMP = tempfile.mkdtemp(prefix="dpa_all_")


def facts():
    """Gia tri phu thuoc file mau: doi tuong co macro, dong gan, nut chuyen man."""
    head, ini = dpw.decode(SRC)
    f = {}
    for sid in dpw.screen_ids(ini):
        items = dpw.elements_of(ini, sid)
        withkey = [n for n, (el, _) in enumerate(items) if b"\r\nAfterExecMacroLen=" in el]
        full = [n for n in withkey
                if not re.search(rb"\r\nAfterExecMacroLen=0\r\n", items[n][0])]
        if full and len(withkey) > 1 and "MAC_SCR" not in f:
            f["MAC_SCR"], f["MAC_IDX"] = str(sid), full[0]
            f["MAC_IDX2"] = [n for n in withkey if n != full[0]][0]
        for n, (el, _) in enumerate(items):
            if dpw.getk(el, "GoToScreenID") not in ("", "0") and "GOTO_SCR" not in f:
                f["GOTO_SCR"], f["GOTO_IDX"] = str(sid), n
    # doi tuong man 2 CO dia chi W - de dpa_el_array chay that duong tang dia chi
    for n, (el, _) in enumerate(dpw.elements_of(ini, "2")):
        if "@W" in dpw.getk(el, "ReadVar") + dpw.getk(el, "WriteVar"):
            f["ADDR_IDX"] = n
            break
    rx = re.compile(rb"^(\s*)(\S+)\s*=\s*(-?\d+)\s*$")
    for mb in dpa_core.macro_blocks(ini):
        for n, (c, s, fl) in enumerate(mb["lines"]):
            if s and rx.match(s[0]) and s[2].strip() == rx.match(s[0]).group(3):
                f["ASSIGN_OFF"], f["ASSIGN_LINE"] = mb["start"], n
                break
        if "ASSIGN_OFF" in f:
            break
    return f


def resolve(v, F):
    if isinstance(v, str):
        if v == "{SNAPSHOT}":
            s = sorted(glob.glob(os.path.join(TMP, "snaps", "*.dpa")))
            return s[-1] if s else "(chua co ban luu)"
        m = re.fullmatch(r"\{([A-Z_0-9]+)\}", v)
        if m and m.group(1) in F:
            return F[m.group(1)]
        for k, x in F.items():
            v = v.replace("{%s}" % k, str(x))
        return v
    if isinstance(v, list):
        return [resolve(x, F) for x in v]
    if isinstance(v, dict):
        return {k: resolve(x, F) for k, x in v.items()}
    return v


def main():
    verbose = "-v" in sys.argv
    F = dict(facts(), SRC=SRC, SRC_A=SRC_A, DIR=DIR, FW=FW, TMP=TMP, SRC_WEB=SRC_WEB)
    p = subprocess.Popen([sys.executable, os.path.join(HERE, "server.py")],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE)

    def rpc(i, method, params):
        p.stdin.write((json.dumps({"jsonrpc": "2.0", "id": i, "method": method,
                                   "params": params}) + "\n").encode())
        p.stdin.flush()
        return json.loads(p.stdout.readline().decode("utf-8"))

    rpc(0, "initialize", {"protocolVersion": "2025-06-18"})
    total_tools = len(rpc(1, "tools/list", {})["result"]["tools"])
    ok, bad = 0, []
    for n, (name, t) in enumerate(dpa_core.REG.items(), 10):
        args = resolve(t["example"], F)
        r = rpc(n, "tools/call", {"name": name, "arguments": args})["result"]
        txt = r["content"][0]["text"]
        why = None
        if r.get("isError"):
            why = txt[:300]
        else:
            out = args.get("out")
            if isinstance(out, str) and out.endswith(".dpa"):
                v = dpw.validate(out)
                src = args.get("path")
                co_san = set(dpw.validate(src)["errors"]) if isinstance(src, str) and os.path.isfile(src) else set()
                moi = [e for e in v["errors"] if e not in co_san]     # lỗi có sẵn ở file nguồn không tính
                if moi:
                    why = "file ra hong: %s" % moi[:3]
            body = json.loads(txt) if txt.startswith("{") else {}
            png = body.get("png") if isinstance(body, dict) else None
            if png and not os.path.isfile(png):
                why = "khong thay anh %s" % png
        if why:
            bad.append((name, why))
        else:
            ok += 1
        if verbose:
            print("  %s %-32s %s" % ("DAT" if not why else "LOI", name,
                                     (why or txt[:90]).replace("\n", " ")))
    p.stdin.close()
    p.wait(timeout=60)
    print("\ntong cong cu server: %d | dang ky nhom: %d | dat: %d | loi: %d"
          % (total_tools, len(dpa_core.REG), ok, len(bad)))
    for name, why in bad:
        print("  LOI %-32s %s" % (name, why.replace("\n", " ")[:260]))
    print("thu muc thu:", TMP)
    sys.exit(0 if not bad else 1)


if __name__ == "__main__":
    main()
