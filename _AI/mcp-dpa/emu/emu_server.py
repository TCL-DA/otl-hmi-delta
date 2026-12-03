"""Giữ bộ mô phỏng (HMIApp + board ảo) sống trong MỘT tiến trình, nhận lệnh qua thư mục hàng đợi.

    python emu_server.py <thư mục phiên>
Lệnh: ghi file  <phiên>/cmd/<n>.json = {"tool": "emu_tap", "args": {...}}  -> kết quả ở <phiên>/out/<n>.json
Mỗi giây ghi 1 dòng vào <phiên>/log.csv: trạng thái board ảo + vài thanh ghi HMI (để vẽ lại mẻ rang).
Lệnh {"tool": "quit"} tắt mô phỏng và thoát.
"""
import json
import os
import sys
import threading
import time
import traceback

sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
os.chdir(r"F:/Project/112_Quanly/mcp-dpa")
import server  # noqa: E402,F401
import dpa_core  # noqa: E402

D = sys.argv[1]
CMD, OUT = os.path.join(D, "cmd"), os.path.join(D, "out")
os.makedirs(CMD, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
LOCK = threading.Lock()
RUN = True
WATCH = ["W40016", "W40151", "W40061", "W40062", "W40068", "W40069", "W40023"]


def call(tool, args):
    with LOCK:
        return dpa_core.call(tool, args)


def sampler():
    f = open(os.path.join(D, "log.csv"), "a", encoding="utf-8")
    f.write("t,bt,et,wall,gas,air,flame,beans,rl_gas,rl_charge,rl_drop,rl_cool," + ",".join(WATCH) + "\n")
    t0 = time.time()
    while RUN:
        try:
            st = call("emu_board", {"cmd": "status"})
            if isinstance(st, str):
                st = json.loads(st)
            if "bt" in st:
                regs = []
                for a in WATCH:
                    try:
                        r = call("emu_read", {"addr": a, "count": 1})
                        v = r.get("values") if isinstance(r, dict) else r
                        regs.append(str(v[0] if isinstance(v, list) else v))
                    except Exception:
                        regs.append("")
                rl = st.get("rl", {})
                f.write("%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%d,%.1f,%d,%d,%d,%d,%s\n" % (
                    time.time() - t0, st["bt"], st["et"], st["drum_wall"], st["gas_pct"], st["air_pct"],
                    st["flame"], st["beans_kg"], rl.get("gas", 0), rl.get("charge", 0), rl.get("drop", 0),
                    rl.get("cool", 0), ",".join(regs)))
                f.flush()
        except Exception:
            pass
        time.sleep(1.0)


def main():
    global RUN
    threading.Thread(target=sampler, daemon=True).start()
    print("san sang", flush=True)
    while RUN:
        names = sorted((n for n in os.listdir(CMD) if n.endswith(".json")), key=lambda n: int(n[:-5]))
        for n in names:
            p = os.path.join(CMD, n)
            try:
                c = json.load(open(p, encoding="utf-8"))
            except Exception:
                continue                                    # file đang ghi dở
            os.remove(p)
            if c.get("tool") == "quit":
                RUN = False
                res = {"ok": True}
                try:
                    call("emu_stop", {})
                except Exception as e:
                    res = {"loi": str(e)}
            else:
                try:
                    res = call(c["tool"], c.get("args") or {})
                except Exception as e:
                    res = {"loi": "%s: %s" % (type(e).__name__, e), "tb": traceback.format_exc()[-400:]}
            tmp = os.path.join(OUT, n + ".tmp")
            json.dump(res, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, default=str)
            os.replace(tmp, os.path.join(OUT, n))
        time.sleep(0.15)


if __name__ == "__main__":
    main()
