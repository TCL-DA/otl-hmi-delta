"""Xuất TOÀN BỘ ảnh kết quả HMI (03/10/2026) để chủ máy đánh giá — chụp từ HMIApp THẬT (bộ mô phỏng Delta).

    python xuat_anh_ket_qua_261003.py

Ra: _SOAT-LOI-OTL30A/anh-ket-qua-261003/
  01_v25_tat-ca-man/         27 màn v25 (board ảo chạy firmware bản sửa khoá — số liệu sống)
  02_v23_tat-ca-man/         27 màn v23 (cùng điều kiện) — để so
  03_so-sanh_v23-v25/        ghép TRÁI v23 | PHẢI v25 từng màn (tên có _DOI = màn có thay đổi)
  04_chuc-nang/              chứng minh từng việc sửa bằng số liệu đặt sẵn (trước | sau)
  05_firmware_khoa-nut_AB/   bản firmware đang nạp (02/10) vs bản sửa — biển cấm khi nghỉ / khi rang
"""
import os
import shutil
import sys
import time

FW = r"F:\Project\100_OTL_06ALS - CMS - Cacao\tools\fw_sim\out"
os.environ["OTL_FW_EXE"] = os.path.join(FW, "otl_fw_sim_fix.exe")
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
import server  # noqa: E402,F401
import dpa_core  # noqa: E402
from PIL import Image, ImageChops, ImageDraw, ImageFont  # noqa: E402

C = dpa_core.call
HMI = r"F:\Project\113_HMI\1_HMI_noVR_AI"
DPA = {"v23": os.path.join(HMI, "OTL-30A-AI-1002-v23.dpa"), "v25": os.path.join(HMI, "OTL-30A-AI-1002-v25.dpa")}
OUT = os.path.join(HMI, "_SOAT-LOI-OTL30A", "anh-ket-qua-261003")
SCREENS = {1: "SELECT_setup", 2: "PROGRAM-MANUAL", 3: "PROGRAM-AUTO", 4: "Screen4", 5: "CONFIG-trang1",
           6: "PROFILE-trang1", 7: "SAVE-PROFILE", 8: "popup-xoa-ho-so", 9: "SYSTEM", 10: "History",
           11: "popup-xoa-tat-ca", 12: "PROFILE-trang2", 13: "PROFILE-trang3", 14: "popup-Warm-up", 15: "Login",
           16: "popup-xac-nhan-ho-so", 17: "popup-doi-che-do", 18: "popup-doi-che-do-2", 19: "So-sanh-ho-so",
           20: "popup-TUNE", 21: "SELECT-cu", 22: "SELECT-cu-2", 23: "Nhat-ky-thao-tac", 24: "CONFIG-trang2",
           25: "CONFIG-trang3", 30: "SCALE", 31: "PROGRAM-MANUAL-2"}
BASE = {7: 6, 8: 6, 11: 6, 16: 6, 19: 6}          # popup nào mở trên màn nào cho tự nhiên
try:
    FONT = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 22)
except OSError:
    FONT = ImageFont.load_default()


def sub(*p):
    d = os.path.join(OUT, *p[:-1]) if len(p) > 1 else OUT
    os.makedirs(d, exist_ok=True)
    return os.path.join(OUT, *p)


def W(addr, v):
    C("emu_write", {"addr": addr, "values": [int(v) & 0xFFFF]})


def screen(s, base=True):
    if base and s in BASE:
        C("emu_screen", {"screen_id": BASE[s]})
        time.sleep(1.2)
    elif base and s not in (2, 3, 6, 12, 13, 23, 31):
        C("emu_screen", {"screen_id": 2})
        time.sleep(1.0)
    C("emu_screen", {"screen_id": s})
    time.sleep(1.8)


def shot(path):
    C("emu_shot", {"out_png": path})
    return path


# ------------------------------------------------------------------ (A) mọi màn, board ảo firmware bản sửa
def all_screens(ver):
    C("emu_start", {"path": DPA[ver], "firmware": True, "state": "_xuat_anh", "fresh_state": True})
    time.sleep(10)
    folder = "01_v25_tat-ca-man" if ver == "v25" else "02_v23_tat-ca-man"
    for sid, name in SCREENS.items():
        screen(sid)
        shot(sub(folder, "man%02d_%s.png" % (sid, name)))
    C("emu_stop", {})


# ------------------------------------------------------------------ (B) chức năng, số liệu đặt sẵn (không firmware)
PROFILE = {"W40201": 1, "W40016": 1, "W40108": 4, "W40109": 30, "W40111": 7, "W40112": 45, "W40114": 1,
           "W40115": 45, "W40117": 9, "W40118": 30}
LIVE = {"W40074": 4, "W40075": 40, "W40077": 7, "W40078": 50, "W40080": 1, "W40081": 30, "W40068": 9, "W40069": 20}


def functions(ver):
    C("emu_start", {"path": DPA[ver], "firmware": False, "state": "_xuat_anh", "fresh_state": True})
    time.sleep(4)
    d = lambda n: sub("04_chuc-nang", "_tho", "%s_%s.png" % (n, ver))  # noqa: E731
    # 1) thanh dưới + tốc độ trống 50 Hz
    screen(2)
    W("W40085", 5000)
    W("W40012", 0)
    time.sleep(1.2)
    shot(d("f1_man2_tat"))
    if ver == "v25":
        C("emu_tap", {"x": 454, "y": 565})
        time.sleep(1.5)
    shot(d("f1_man2_bat-AB"))
    screen(3)
    W("W40085", 5000)
    time.sleep(1.2)
    shot(d("f2_man3_AUTO"))
    # 2) chân không -1000 Pa, tiến trình 100 %
    screen(2)
    W("W40086", -1000)
    time.sleep(1.2)
    shot(d("f3_man2_chan-khong-1000Pa"))
    screen(6)
    W("W40121", 100)
    time.sleep(1.2)
    shot(d("f4_man6_tien-trinh-100"))
    # 3) so sánh hồ sơ (màn 19) với hồ sơ đã chọn + mẻ đang rang
    for a, v in {**PROFILE, **LIVE}.items():
        W(a, v)
    time.sleep(1.5)
    shot(d("f5_man6_thong-ke-ho-so"))
    if ver == "v25":
        C("emu_tap", {"x": 880, "y": 466})          # nút Compare roast
    else:
        C("emu_screen", {"screen_id": 19})
    time.sleep(2.5)
    shot(d("f6_man19_so-sanh"))
    # 4) popup xoá có/không Huỷ
    for s in (8, 11):
        screen(s)
        shot(d("f7_popup%02d" % s))
    # 5) warm-up: START + Target $M52
    screen(14)
    W("W40061", 2105)
    W("W40125", 100)
    time.sleep(1.2)
    shot(d("f8_popup14_warm-up"))
    # 6) bảng lịch sử: bật lấy mẫu B1, ghi 3 mẫu (RoR âm)
    C("emu_write", {"addr": "B1", "values": [1]})
    for k in range(3):
        for a, v in {"W40061": 1850 + 10 * k, "W40062": 2400, "W40063": -350, "W40064": 1210, "W40065": 450,
                     "W40066": 600, "W40067": 380, "W40068": 5, "W40069": 10 + k}.items():
            W(a, v)
        time.sleep(6.5)
    screen(10)
    shot(d("f9_man10_lich-su"))
    # 7) nhật ký thao tác sau vài thao tác
    screen(2)
    C("emu_tap", {"x": 626 + 32, "y": 537 + 28})
    time.sleep(1)
    C("emu_tap", {"x": 422 + 32, "y": 537 + 28})
    time.sleep(1)
    screen(23)
    shot(d("f10_man23_nhat-ky"))
    # 8) nút điều hướng trang cấu hình
    screen(5)
    shot(d("f11_man5_dieu-huong"))
    screen(9)
    shot(d("f12_man9_he-thong"))
    C("emu_stop", {})


def pair(a, b, out, title_a="v23 (TRƯỚC)", title_b="v25 (SAU)", crop=None):
    A, B = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
    if crop:
        A, B = A.crop(crop), B.crop(crop)
    w, h = A.size
    canvas = Image.new("RGB", (w * 2 + 12, h + 40), (40, 40, 40))
    canvas.paste(A, (0, 40))
    canvas.paste(B, (w + 12, 40))
    dr = ImageDraw.Draw(canvas)
    dr.text((10, 8), title_a, fill=(255, 200, 120), font=FONT)
    dr.text((w + 22, 8), title_b, fill=(140, 230, 140), font=FONT)
    canvas.save(out)
    diff = ImageChops.difference(A, B).getbbox()
    return diff is not None


if __name__ == "__main__":
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    for v in ("v25", "v23"):
        all_screens(v)
        functions(v)
    C("emu_state", {"action": "reset", "state": "_xuat_anh"})
    # (A') ghép so sánh từng màn
    changed = []
    for sid, name in SCREENS.items():
        a = sub("02_v23_tat-ca-man", "man%02d_%s.png" % (sid, name))
        b = sub("01_v25_tat-ca-man", "man%02d_%s.png" % (sid, name))
        tmp = sub("03_so-sanh_v23-v25", "_tmp.png")
        doi = pair(a, b, tmp)
        final = sub("03_so-sanh_v23-v25", "man%02d_%s%s.png" % (sid, name, "_DOI" if doi else ""))
        os.replace(tmp, final)
        if doi:
            changed.append(sid)
    # (B') ghép chức năng trước | sau
    raw = sub("04_chuc-nang", "_tho", "x")[:-1]
    for f in sorted(os.listdir(raw)):
        if f.endswith("_v25.png"):
            stem = f[:-8]
            a, b = os.path.join(raw, stem + "_v23.png"), os.path.join(raw, f)
            if os.path.exists(a):
                pair(a, b, sub("04_chuc-nang", stem + ".png"))
    # (C) A/B khoá firmware: ảnh chụp 03/10 (HMI v25 + board ảo 2 bản firmware)
    lock = r"C:\Users\truon\AppData\Local\Temp\claude\f--Project-100-OTL-06ALS---CMS---Cacao\5d02fa40-7260-4d72-8102-180d9641c6e7\scratchpad\shots_lock"
    names = {"cur": "ban-dang-nap-0210", "fix": "ban-sua-0310"}
    for state, label in (("nghi", "may-nghi"), ("rang", "dang-rang")):
        for s in (1, 2):
            a, b = os.path.join(lock, "cur_%s_%d.png" % (state, s)), os.path.join(lock, "fix_%s_%d.png" % (state, s))
            if os.path.exists(a) and os.path.exists(b):
                pair(a, b, sub("05_firmware_khoa-nut_AB", "%s_man%d.png" % (label, s)),
                     "Firmware ĐANG NẠP (02/10)", "Firmware BẢN SỬA (03/10)")
    print("man co thay doi:", changed)
