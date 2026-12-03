"""Gửi lệnh cho emu_server.py và in kết quả gọn.
    python ec.py <tool> '<json args>' [<tool> '<json args>' ...]     (chạy tuần tự)
    python ec.py tap 262 526          = emu_tap
    python ec.py rd W40016 [n]        = emu_read
    python ec.py wr W40016 1          = emu_write
    python ec.py scr 6                = emu_screen
    python ec.py shot ten             = emu_shot -> <phiên>/shot/ten.png
    python ec.py st                   = trạng thái board ảo
    python ec.py sleep 2
"""
import json
import os
import sys
import time

# thư mục phiên = nơi emu_server.py đang đọc lệnh: biến môi trường OTL_EMU_PHIEN, mặc định cạnh file này
D = os.environ.get("OTL_EMU_PHIEN") or os.path.dirname(os.path.abspath(__file__))
CMD, OUT = os.path.join(D, "cmd"), os.path.join(D, "out")
os.makedirs(os.path.join(D, "shot"), exist_ok=True)


def send(tool, args, wait=120):
    os.makedirs(CMD, exist_ok=True)
    n = int(time.time() * 1000) % 10 ** 10
    while os.path.exists(os.path.join(CMD, "%d.json" % n)) or os.path.exists(os.path.join(OUT, "%d.json" % n)):
        n += 1
    tmp = os.path.join(CMD, "%d.tmp" % n)
    json.dump({"tool": tool, "args": args}, open(tmp, "w", encoding="utf-8"))
    os.replace(tmp, os.path.join(CMD, "%d.json" % n))
    o = os.path.join(OUT, "%d.json" % n)
    t0 = time.time()
    while not os.path.exists(o):
        if time.time() - t0 > wait:
            return {"loi": "hết giờ chờ"}
        time.sleep(0.1)
    r = json.load(open(o, encoding="utf-8"))
    os.remove(o)
    return r


def main(a):
    i = 0
    while i < len(a):
        c = a[i]
        if c == "tap":
            hold = {}
            r = send("emu_tap", {"x": int(a[i + 1]), "y": int(a[i + 2]), **hold})
            i += 3
            print("tap", a[i - 2], a[i - 1], "->", str(r)[:80])
        elif c == "hold":
            r = send("emu_tap", {"x": int(a[i + 1]), "y": int(a[i + 2]), "hold_ms": int(a[i + 3])})
            i += 4
            print("hold ->", str(r)[:80])
        elif c == "rd":
            n = int(a[i + 2]) if i + 2 < len(a) and a[i + 2].isdigit() else 1
            r = send("emu_read", {"addr": a[i + 1], "count": n})
            print(a[i + 1], "=", r.get("values", r) if isinstance(r, dict) else r)
            i += 3 if n != 1 or (i + 2 < len(a) and a[i + 2].isdigit()) else 2
        elif c == "wr":
            r = send("emu_write", {"addr": a[i + 1], "values": [int(a[i + 2])]})
            print("wr", a[i + 1], a[i + 2], "->", str(r)[:80])
            i += 3
        elif c == "scr":
            r = send("emu_screen", {"screen_id": int(a[i + 1])})
            print("scr", a[i + 1], "->", str(r)[:80])
            i += 2
        elif c == "shot":
            fn = os.path.join(D, "shot", a[i + 1] + ".png")
            r = send("emu_shot", {"out_png": fn})
            print("shot ->", fn if "loi" not in str(r) else r)
            i += 2
        elif c == "st":
            r = send("emu_board", {"cmd": "status"})
            print(r if isinstance(r, str) else json.dumps(r, ensure_ascii=False)[:600])
            i += 1
        elif c == "sleep":
            time.sleep(float(a[i + 1]))
            i += 2
        else:
            args = json.loads(a[i + 1]) if i + 1 < len(a) else {}
            r = send(c, args, wait=300)
            print(c, "->", json.dumps(r, ensure_ascii=False)[:900])
            i += 2


if __name__ == "__main__":
    main(sys.argv[1:])
