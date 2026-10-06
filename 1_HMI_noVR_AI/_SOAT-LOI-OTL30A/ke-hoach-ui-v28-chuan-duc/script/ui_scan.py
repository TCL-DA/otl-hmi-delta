# Quét kích thước + bảng màu chủ đạo của ảnh tham chiếu và ảnh v27
import os, sys, json
from PIL import Image
from collections import Counter

REF = "F:/Kho-anh/images-giao diện 30kg hiện đại"
V27 = "F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/anh-ket-qua-261003/08_v27_UI-moi"

def sizes(folder):
    out = []
    for f in sorted(os.listdir(folder)):
        if f.lower().endswith(".png"):
            im = Image.open(os.path.join(folder, f))
            out.append((f, im.size))
    return out

def palette(path, n=14, box=None):
    im = Image.open(path).convert("RGB")
    if box:
        im = im.crop(box)
    # gom màu về lưới 4 mức để bỏ khử răng cưa
    px = [(r // 4 * 4, g // 4 * 4, b // 4 * 4) for (r, g, b) in im.getdata()]
    c = Counter(px)
    tot = len(px)
    return [("#%02X%02X%02X" % k, round(v * 100 / tot, 1)) for k, v in c.most_common(n)]

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "sizes":
        r = sizes(REF)
        groups = Counter(s for _, s in r)
        print("REF", len(r), dict(groups))
        for f, s in r:
            if s not in [(1280, 800)]:
                print("  ", f, s)
        v = sizes(V27)
        print("V27", len(v), dict(Counter(s for _, s in v)))
    elif mode == "pal":
        for name in sys.argv[2:]:
            p = name if ":" in name else os.path.join(REF, name)
            print(os.path.basename(p), palette(p))
