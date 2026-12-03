"""Chạy TRỌN HỆ mô phỏng: HMI Delta thật (HMIApp) + board ảo chạy firmware thật.

    python run_system.py <thư mục build HMI> [giây] [--keep]

  * HMIApp nạp bản biên dịch .dpa (dia_compile.py tạo), driver link otl_link
  * otl_fw_sim.exe (firmware src/main.cpp biên dịch cho PC) nối vào HMI như board STM32 thật
  * in log firmware, chụp màn HMI định kỳ
"""
from __future__ import annotations

import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from otl_emu import Emu  # noqa: E402

FW_DIR = r"F:\Project\100_OTL_06ALS - CMS - Cacao\tools\fw_sim"
FW_EXE = os.environ.get("OTL_FW_EXE") or os.path.join(FW_DIR, "out", "otl_fw_sim.exe")  # OTL_FW_EXE: board ảo khác (bản vá thử)


class System:
    def __init__(self, build: str, shots: str | None = None):
        self.build = build
        self.shots = shots or os.path.join(os.path.dirname(os.path.abspath(__file__)), "_run")
        os.makedirs(self.shots, exist_ok=True)
        self.emu = Emu()
        self.fw = None
        self.fw_log = None

    @staticmethod
    def _wait_tcp(timeout=15.0):
        """Chờ Modbus TCP 502 của HMIApp mở (lần đầu sau dựng có thể >2 s — 03/10 từng timeout)."""
        import socket
        t0 = time.time()
        while time.time() - t0 < timeout:
            try:
                socket.create_connection(("127.0.0.1", 502), timeout=1.0).close()
                return True
            except OSError:
                time.sleep(0.5)
        return False

    def load_m(self, path=None):
        """Nạp bộ $M (cài đặt) vào HMI giả lập qua Modbus TCP 502 — làm TRƯỚC khi firmware chạy."""
        import json
        from otl_emu import TcpMaster
        path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "m_profile_30kg.json")
        prof = {int(k): int(v) for k, v in json.load(open(path, encoding="utf-8")).items() if k.isdigit()}
        tm = TcpMaster()
        for n, v in sorted(prof.items()):
            tm.write_M(n, v & 0xFFFF)
        tm.close()
        return len(prof)

    def start(self, prepare=True, m_profile="auto", state=True, fresh_state=False):
        """m_profile: "auto" = chỉ nạp bộ $M giả định khi máy CHƯA có $M đã nhớ (lần đầu / fresh_state);
        True = luôn nạp (đè $M đã nhớ); False = không nạp; chuỗi = đường dẫn json khác."""
        os.environ.setdefault("OTL_EMU_START_DELAY_MS", "0")
        if prepare:
            self.emu.prepare(self.build, model="DOP-110WS", state=state, fresh_state=fresh_state)
        self.emu.start()
        time.sleep(3)
        if m_profile == "auto":
            m_profile = not self.emu.state_restored
        if m_profile:
            self._wait_tcp()
            self.load_m(m_profile if isinstance(m_profile, str) else None)
        self.fw_log = open(os.path.join(self.shots, "fw_console.log"), "w", encoding="utf-8", errors="replace")
        self.fw = subprocess.Popen([FW_EXE], cwd=FW_DIR, stdout=self.fw_log, stderr=subprocess.STDOUT)
        return self

    def alive(self):
        return self.emu.alive() and self.fw and self.fw.poll() is None

    def stop(self):
        if self.fw and self.fw.poll() is None:
            self.fw.kill()
        self.emu.stop()
        if self.fw_log:
            self.fw_log.close()

    def tail(self, n=30):
        p = os.path.join(self.shots, "fw_console.log")
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()[-n:]

    def shot(self, name):
        return self.emu.shot(os.path.join(self.shots, name))


if __name__ == "__main__":
    build = sys.argv[1]
    secs = float(sys.argv[2]) if len(sys.argv) > 2 else 25
    s = System(build).start()
    t0 = time.time()
    k = 0
    while time.time() - t0 < secs and s.alive():
        time.sleep(5)
        s.shot("he_thong_%02d.png" % k)
        k += 1
    print("HMI sống:", s.emu.alive(), "| firmware sống:", s.fw.poll() is None)
    for ln in s.tail(40):
        print("  ", ln[:200])
    if "--keep" not in sys.argv:
        s.stop()
