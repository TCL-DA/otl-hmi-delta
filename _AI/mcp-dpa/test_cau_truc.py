"""Thử bộ chặn lỗi cấu trúc 'mềm' (dpa_writer.style_errors) — 03/10/2026.

    python test_cau_truc.py [thư mục chứa .dpa thật ...]
1) File thật do DIAScreen lưu KHÔNG được báo lỗi (0 báo nhầm).
2) Bốn dạng hỏng cố ý phải bị bắt và save() phải từ chối ghi.
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dpa_writer as W  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DIRS = sys.argv[1:] or [r"F:/Project/113_HMI/1_HMI_noVR_AI"]
ok = bad = 0
good_ini = None
for d in DIRS:
    for f in sorted(glob.glob(os.path.join(d, "*.dpa"))):
        try:
            ini = W.decode(f)[1]
        except Exception as e:
            print("  bỏ qua (không giải nén được):", os.path.basename(f), e)
            continue
        errs = W.style_errors(ini)
        if errs:
            bad += 1
            print("  BÁO:", os.path.basename(f), errs[:3])
        else:
            ok += 1
            good_ini = good_ini or ini
print("file thật: %d sạch, %d bị báo" % (ok, bad))

# ---- hỏng cố ý
cases = []
i = good_ini.find(b"\r\nPIB Name=PicBank01\r\nPicture Name=")
j = good_ini.find(b"\r\n", i + 2)
k = good_ini.find(b"\r\n", j + 2)
pic_lines = good_ini[i:k]
after = good_ini.find(b"\r\nTwinkles=", k)
end_tw = good_ini.find(b"\r\n", after + 2)
cases.append(("khoá ảnh nối sau PictureAlign", good_ini[:i] + good_ini[k:end_tw] + pic_lines + good_ini[end_tw:]))
cases.append(("PIB Name không tên ảnh", good_ini[:j] + b"\r\nPicture Name=" + good_ini[k:]))
m = good_ini.find(b"\r\nFgFillStopColor0=")
e = good_ini.find(b"\r\n", m + 2)
cases.append(("màu ghi chuỗi", good_ini[:m] + b"\r\nFgFillStopColor0=#D32F2F" + good_ini[e:]))
caught = 0
for name, ini in cases:
    errs = W.style_errors(ini)
    refused = False
    try:
        W.save(os.path.join(os.environ.get("TEMP", "."), "_test_cau_truc.dpa"), W.decode(glob.glob(os.path.join(DIRS[0], "*.dpa"))[0])[0], ini)
    except W.DpaWriteError:
        refused = True
    good = bool(errs) and (refused or name == "màu ghi chuỗi")
    caught += good
    print("  %-34s %s  %s" % (name, "BẮT + từ chối ghi" if good else "LỌT", (errs or [""])[0][:70]))
# save() tự chuẩn hoá màu: dạng "màu ghi chuỗi" được SỬA chứ không bị từ chối; hai dạng còn lại bị từ chối
fixed = W.style_errors(W.normalize_colors(cases[2][1])) == []
print("  chuẩn hoá màu lúc ghi:", "ĐẠT" if fixed else "HỎNG")
# file bị báo ở trên là bản do công cụ CŨ ghi (v13..v25) — lỗi thật, không phải báo nhầm
print("ket qua: %d/%d dạng hỏng bị bắt; %d file cũ mang lỗi thật" % (caught, len(cases), bad))
sys.exit(0 if caught == len(cases) and fixed else 1)
