"""Test nhóm v7 (chinh-xac + mo-phong) — gọi qua dpa_core.call như MCP.

    python test_v7.py [--emu]      (--emu: chạy cả bộ mô phỏng + board ảo, ~40 s)
"""
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import server  # noqa: E402,F401  (nạp mọi nhóm công cụ)
import dpa_core  # noqa: E402

DPA = r"F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1002-v23.dpa"
ok = bad = 0


def check(name, cond, info=""):
    global ok, bad
    if cond:
        ok += 1
        print("  DAT  %-34s %s" % (name, info))
    else:
        bad += 1
        print("  HONG %-34s %s" % (name, info))


def run():
    import t_exact
    d = t_exact.build_dir_for(DPA)
    if os.path.exists(os.path.join(d, "HMI.cin")) and not os.path.exists(os.path.join(d, "stamp.json")):
        json.dump({"dpa": DPA, "sha1": t_exact._sha(DPA)}, open(os.path.join(d, "stamp.json"), "w"))
    info = dpa_core.call("dpa_cin_info", {"path": DPA})
    check("dpa_cin_info", info["so_man"] == 27 and info["so_phan_tu"] == 1546,
          "%d màn %d phần tử, đổi màn qua %s" % (info["so_man"], info["so_phan_tu"],
                                                info["khoi_dieu_khien"].get("CtrlScreenVar")))
    t0 = time.time()
    r = dpa_core.call("dpa_exact_lint", {"path": DPA})
    check("dpa_exact_lint", "tom_tat" in r and time.time() - t0 < 10, "%.1fs %s" % (time.time() - t0, r["tom_tat"]))
    x7 = [x for x in r["loi"] if x["code"] == "X7_DO_LON_KHAC_NHAU"]
    check("X7 bắt W40085 (Gain 0.0966 vs 0.116)", any(x["dia_chi"].endswith("W40085") for x in x7))
    check("X7 KHÔNG báo nhầm $M52 (Gain 10 + DotNum 1)", not any(x["dia_chi"] == "$M52" for x in x7))
    x5all = [x for x in r["loi"] if x["code"] == "X5_TUONG_PHAN_THAP"]
    check("X5 không báo nhầm nút đen 'Auto mode' màn 1", not any(x["screen"] == 1 and x["index"] == 49
                                                                    for x in x5all))
    check("X5 bắt chữ vẽ lúc chạy màn 19 (DRYING)", any(x["screen"] == 19 and x["index"] == 4 for x in x5all))
    x10 = [x for x in r["loi"] if x["code"] == "X10_CHU_DE_ICON"]
    check("X10 bắt 'Exit' đè icon màn 5", any(x["screen"] == 5 and x["text"] == "Exit" for x in x10))
    rv = dpa_core.call("dpa_exact_lint", {"path": DPA, "codes": ["X8", "X9"],
                                          "value_ranges": {"W40086": [-1000, 1000], "W41086": [-1000, 1000],
                                                           "W40084": [-50, 9999], "W40121": [0, 100],
                                                           "W40125": [0, 100], "W40065": [0, 1000]}})
    check("value_ranges: chân không -1000 không còn X8", not any(x["code"].startswith("X8") for x in rv["loi"]),
          "%d mục X8/X9 còn lại" % rv["loi_tong"])
    import dpa_cin as C
    b = t_exact.build_dir_for(DPA)
    img = os.path.join(b, "HMI.IMG") if os.path.exists(os.path.join(b, "HMI.IMG")) else os.path.join(b, "HMI.Img")
    import struct
    head = open(os.path.join(b, "HMI.cin"), "rb").read(8)
    check("khoá CRC: MTIME gzip của HMI.cin = đuôi HMI.IMG", struct.unpack("<I", head[4:8])[0] == C.img_key(img))
    x5 = [x for x in r["loi"] if x["code"] == "X5_TUONG_PHAN_THAP" and x["screen"] == 4 and x["index"] == 56]
    check("X5 bắt nút Preheat trắng/trắng màn 4", bool(x5) and x5[0]["ti_le"] < 1.5)
    x3 = [x for x in r["loi"] if x["code"] == "X3_CHU_DE_CHU"]
    check("X3 %/Pa màn 3 là loại trừ", all(x["co_the_loai_tru"] for x in x3), "%d cặp" % len(x3))
    tx = dpa_core.call("dpa_exact_texts", {"path": DPA, "screen_id": 2})
    deg = [t for t in tx["texts"] if t["index"] == 4]
    check("dpa_exact_texts '°C' đúng điểm ảnh", bool(deg) and tuple(deg[0]["ink"]) == (904, 144, 921, 156),
          str(deg[0]["ink"]) if deg else "")
    out = os.path.join(tempfile.gettempdir(), "v7_man2.png")
    dpa_core.call("dpa_exact_render", {"path": DPA, "screen_id": 2, "out_png": out})
    check("dpa_exact_render", os.path.exists(out))
    V25 = DPA.replace("v23", "v25")
    if os.path.exists(V25):
        d = dpa_core.call("dpa_lint_dead_objects", {"path": V25})
        check("dpa_lint_dead_objects v25: 5 màn chết + 13 trùng bị che",
              d["man_khong_duong_vao"] == [4, 7, 21, 22, 31] and d["tom_tat"].get("trung_bi_che") == 13
              and not d["tom_tat"].get("ghi_khong_ai_doc"), str(d["tom_tat"]))
    names = {t["name"] for t in dpa_core.tool_defs()}
    need = {"dpa_build", "dpa_exact_lint", "dpa_exact_texts", "dpa_exact_render", "dpa_cin_info", "emu_start",
            "emu_stop", "emu_status", "emu_screen", "emu_tap", "emu_shot", "emu_read", "emu_write",
            "emu_probe_interlock", "emu_board"}
    check("đăng ký đủ 15 công cụ v7", need <= names, "tổng %d công cụ" % len(names))
    if "--emu" in sys.argv:
        T = "_test_v7"                       # khoá máy RIÊNG cho test — không đụng $M của máy thật
        s = dpa_core.call("emu_start", {"path": DPA, "firmware": True, "state": T, "fresh_state": True})
        check("emu_start firmware", s["pid"] > 0, "%s | %s" % (s["tieu_de"], s["M_da_nho"]))
        time.sleep(8)
        st = dpa_core.call("emu_status", {})
        check("board ảo sống", st.get("firmware_song") and "board" in st, str(st.get("board", {}).get("bt")))
        b6 = dpa_core.call("emu_read", {"addr": "B6"})
        check("emu_read B6 (firmware ép =1)", b6["values"] == [1])
        m52 = dpa_core.call("emu_read", {"addr": "$M52"})
        check("emu_read $M52 = 210 (bộ $M nạp sẵn)", m52["values"] == [210], str(m52["values"]))
        bt = dpa_core.call("emu_read", {"addr": "W40061"})
        check("emu_read W40061 (BT firmware ghi)", 200 <= bt["values"][0] <= 2000, str(bt["values"]))
        dpa_core.call("emu_screen", {"screen_id": 13})
        shot = os.path.join(tempfile.gettempdir(), "v7_emu13.png")
        dpa_core.call("emu_shot", {"out_png": shot})
        check("emu_screen + emu_shot", os.path.exists(shot))
        dpa_core.call("emu_write", {"addr": "$M52", "values": [222]})
        time.sleep(1)
        dpa_core.call("emu_stop", {})
        s = dpa_core.call("emu_start", {"path": DPA, "state": T})
        m52 = dpa_core.call("emu_read", {"addr": "$M52"})
        check("$M NHỚ sau tắt/bật (222, không bị bộ giả định đè)",
              m52["values"] == [222] and s["M_da_nho"] == "khôi phục", "%s %s" % (m52["values"], s["M_da_nho"]))
        sh = dpa_core.call("emu_state", {"action": "show", "addr": [52]})
        check("emu_state show", sh["M"].get("$M52") == 222, str(sh["M"]))
        dpa_core.call("emu_stop", {})
        rs = dpa_core.call("emu_state", {"action": "reset", "state": T})
        check("emu_state reset", rs["da_xoa"])
    print("ket qua: %d dat / %d hong" % (ok, bad))


if __name__ == "__main__":
    run()
