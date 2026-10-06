"""Thử chức năng sau khi đổi bố cục: chạm vào vị trí MỚI của từng nút, đọc lại địa chỉ.
    python smoke.py <dpa>
Mỗi bước in: tên | địa chỉ | trước -> sau | ĐẠT/HỎNG."""
import json
import os
import sys
import time

sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
os.chdir(r"F:/Project/112_Quanly/mcp-dpa")
import server  # noqa: E402,F401
import dpa_core  # noqa: E402

C = dpa_core.call
P = sys.argv[1]


def rd(addr):
    r = C("emu_read", {"addr": addr, "count": 1})
    v = r.get("values") or r.get("value") or r
    return v[0] if isinstance(v, list) else v


def tap(x, y, hold=0):
    C("emu_tap", {"x": x, "y": y, **({"hold_ms": hold} if hold else {})})
    time.sleep(0.9)


C("emu_start", {"path": P, "state": "_smoke", "fresh_state": True})
time.sleep(4)
C("emu_screen", {"screen_id": 2})
time.sleep(1.5)
ok = 0
steps = [
    # (tên, địa chỉ, (x, y), kỳ vọng: hàm(trước, sau))
    ("man2 trong +", "$M34", (954, 310), lambda a, b: b == a + 5),
    ("man2 trong -", "$M34", (822, 310), lambda a, b: b == a - 5),
    ("man2 gio +", "$M35", (954, 376), lambda a, b: b == a + 5),
    ("man2 gas +", "$M36", (954, 472), lambda a, b: b == a + 5),
    ("man2 gas -", "$M36", (822, 472), lambda a, b: b == a - 5),
    ("man2 Charge (nhan)", "W40007", (262, 526), lambda a, b: b != a),
    ("man2 Charge (icon)", "W40007", (262, 570), lambda a, b: b != a),
    ("man2 Mixer (nhan)", "W40004", (662, 526), lambda a, b: b != a),
    ("man2 Mixer (icon)", "W40004", (662, 570), lambda a, b: b != a),
    ("man2 Cooling (icon)", "W40005", (762, 570), lambda a, b: b != a),
    ("man2 Cooling (nhan)", "W40005", (762, 526), lambda a, b: b != a),
]
for name, addr, (x, y), chk in steps:
    a = rd(addr)
    tap(x, y)
    b = rd(addr)
    good = chk(a, b)
    ok += good
    print("%-22s %-8s %s -> %s  %s" % (name, addr, a, b, "DAT" if good else "HONG"))
print("ket qua: %d/%d" % (ok, len(steps)))
C("emu_stop", {})
C("emu_state", {"action": "reset", "state": "_smoke"})
