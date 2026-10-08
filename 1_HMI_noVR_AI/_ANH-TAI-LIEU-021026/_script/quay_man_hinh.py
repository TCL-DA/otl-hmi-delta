# -*- coding: utf-8 -*-
"""Chụp ảnh + quay clip 3 giây TỪNG MÀN của HMI OTL-30A qua Ethernet (VNC).

Chạy được khi panel đã bật VNC: System Setting -> Network App -> VNC -> Enable.

    python quay_man_hinh.py --kiem              # chỉ thử kết nối, chụp 1 ảnh
    python quay_man_hinh.py                     # chạy đủ: mỗi màn 1 ảnh + 1 clip 3 s

⛔ AN TOÀN — đọc trước khi chạy:
  · Script CHỈ bấm vào nút ĐIỀU HƯỚNG đã liệt kê trong BAN_DO bên dưới.
  · TUYỆT ĐỐI không thêm toạ độ của Ignition / Charge / Drop / Escape / START vào
    BAN_DO: đây là panel của máy rang THẬT, bấm nhầm là ra lệnh cho máy.
  · Trước khi chạy, script tự đọc Modbus TCP 502 kiểm máy có đang rang không.
    Đang rang thì DỪNG, không bấm gì.

Clip ghép bằng ffmpeg từ các khung chụp liên tiếp, nên thấy được số liệu nhảy
(BT, đồng hồ rang) — đó là cái ảnh tĩnh không cho thấy.
"""
import argparse
import pathlib
import subprocess
import sys
import time

IP = "169.254.116.153"
MAT_KHAU = "12345678"          # [VNCCtrl] VNCPWD trong .dpa — đổi trước khi giao khách
GIAY = 3.0
FPS = 5                        # 3 s x 5 = 15 khung; VNC panel không mượt hơn được mấy

RA = pathlib.Path(__file__).resolve().parent.parent
ANH = RA / "03_THAT-anh-day-du"
CLIP = RA / "04_THAT-clip-3s"

# Toạ độ nút ĐIỀU HƯỚNG trên màn 1024x600. Đo từ ảnh chụp thật 02/10/2026.
# (ten_man, [chuoi cac cu bam de toi man do], [chuoi bam de quay ve])
BAN_DO = [
    ("man02_PROGRAM-MANUAL", [], []),
    ("man01_SELECT",         [(46, 556)], [(763, 28)]),       # Setup -> mui ten quay lai
    ("man05_CONFIGURATION-1", [(46, 556), (318, 155)], [(868, 54), (763, 28)]),
    ("man24_CONFIGURATION-2", [(46, 556), (318, 155), (720, 54)], [(868, 54), (763, 28)]),
    ("man25_CONFIGURATION-3", [(46, 556), (318, 155), (720, 54), (720, 54)],
                              [(868, 54), (763, 28)]),
    ("man14_Preheat",        [(46, 556), (455, 155)], [(763, 28)]),
    ("man06_PROFILE",        [(46, 556), (590, 265)], [(986, 64)]),
    # … bổ sung dần sau khi soi ảnh từng bước, ĐỪNG đoán toạ độ.
]


def may_dang_rang():
    """Đọc số liệu sống $600.. qua Modbus TCP 502. True = đang rang -> không được bấm gì.
    Từ gói R0 (08/10/2026) cổng 502 chỉ mở $300.., $500.., $600..$626, $M32 — không đọc $M0.. được nữa."""
    try:
        from pymodbus.client import ModbusTcpClient
    except ImportError:
        print("! chưa có pymodbus, bỏ qua bước kiểm an toàn"); return False
    c = ModbusTcpClient(IP, port=502, timeout=3)
    if not c.connect():
        print("! không nối được Modbus 502 — coi như không an toàn"); return True
    try:
        r = c.read_holding_registers(600, 16, slave=1)
        if r.isError():
            return True
        lua, trong, co_ghi = r.registers[0], r.registers[6], r.registers[15]   # $600 lửa · $606 trống · $615 cờ ghi đồ thị
        return lua > 0 or trong > 0 or co_ghi > 0
    finally:
        c.close()


def chup(client, duong):
    duong.parent.mkdir(parents=True, exist_ok=True)
    client.captureScreen(str(duong))


def quay(client, ten):
    """Chụp liên tiếp FPS*GIAY khung rồi ghép thành mp4."""
    tam = CLIP / "_khung"
    tam.mkdir(parents=True, exist_ok=True)
    for f in tam.glob("*.png"):
        f.unlink()
    n = int(FPS * GIAY)
    moc = time.monotonic()
    for i in range(n):
        client.captureScreen(str(tam / f"{i:03d}.png"))
        cho = moc + (i + 1) / FPS - time.monotonic()
        if cho > 0:
            time.sleep(cho)
    ra = CLIP / f"{ten}.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
        "-i", str(tam / "%03d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(ra)
    ], check=True)
    for f in tam.glob("*.png"):
        f.unlink()
    tam.rmdir()
    return ra


def main():
    bo = argparse.ArgumentParser()
    bo.add_argument("--kiem", action="store_true", help="chỉ thử kết nối, không bấm gì")
    t = bo.parse_args()

    from vncdotool import api
    c = api.connect(f"{IP}::5900", password=MAT_KHAU)
    c.timeout = 20

    if t.kiem:
        chup(c, ANH / "_thu-ket-noi.png")
        print("OK — đã chụp", ANH / "_thu-ket-noi.png")
        return 0

    if may_dang_rang():
        print("⛔ MÁY ĐANG RANG (hoặc không đọc được trạng thái) — DỪNG, không bấm gì.")
        return 1

    for ten, toi, ve in BAN_DO:
        for x, y in toi:
            c.mouseMove(x, y); time.sleep(0.25); c.mousePress(1); time.sleep(1.2)
        chup(c, ANH / f"{ten}.png")
        print("  ảnh :", ten)
        print("  clip:", quay(c, ten).name)
        for x, y in ve:
            c.mouseMove(x, y); time.sleep(0.25); c.mousePress(1); time.sleep(1.2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
