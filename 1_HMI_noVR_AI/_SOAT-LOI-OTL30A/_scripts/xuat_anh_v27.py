"""Xuất bộ ảnh đánh giá v27 (đợt UI 03/10/2026) vào anh-ket-qua-261003:
    08_v27_UI-moi\\manNN_<tên>.png           22 màn runtime (HMIApp) của v27
    09_so-sanh_v26-v27\\manNN_<tên>.png      v26 (trái) | v27 (phải)

    python xuat_anh_v27.py <thư mục ảnh chụp v27 (manNN.png)>
Tên màn lấy theo bộ 07_v26_tat-ca-man để hai bộ khớp từng file.
"""
import os
import re
import sys

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "anh-ket-qua-261003")
V26 = os.path.join(ROOT, "07_v26_tat-ca-man")
NEW = os.path.join(ROOT, "08_v27_UI-moi")
CMP = os.path.join(ROOT, "09_so-sanh_v26-v27")


def main(src):
    os.makedirs(NEW, exist_ok=True)
    os.makedirs(CMP, exist_ok=True)
    names = {int(re.match(r"man(\d+)", f).group(1)): f for f in os.listdir(V26) if f.startswith("man")}
    n = 0
    for sid, fname in sorted(names.items()):
        shot = os.path.join(src, "man%02d.png" % sid)
        if not os.path.exists(shot):
            print("thiếu ảnh v27 màn", sid)
            continue
        new = Image.open(shot).convert("RGB")
        new.save(os.path.join(NEW, fname))
        old = Image.open(os.path.join(V26, fname)).convert("RGB")
        sheet = Image.new("RGB", (old.width + new.width + 12, max(old.height, new.height)), (211, 47, 47))
        sheet.paste(old, (0, 0))
        sheet.paste(new, (old.width + 12, 0))
        sheet.save(os.path.join(CMP, fname))
        n += 1
    print("đã xuất", n, "màn ->", NEW, "|", CMP)


if __name__ == "__main__":
    main(sys.argv[1])
