# Thống kê khoá hiển thị trong .dpa: đang dùng gì, giá trị nào, ở loại phần tử nào
import sys, collections
sys.path.insert(0, "F:/Project/112_Quanly/mcp-dpa")
import dpa_parser as P

KEYS_E = ["RoundRadius", "opacity", "nAngle", "antialiasing", "SmoothFont", "animated", "Style", "FillStyle",
          "PosVary", "SizeVary", "ColorVary", "RadiusVary", "CenterVary", "LineStyle", "Penetrate",
          "EnableShadowEffect", "ShadowBlurRadius", "RotationAngle", "RoundRadiusLT"]
KEYS_S = ["FgFillType", "FgFillStyle", "FillStyle", "BorderStyle", "Twinkles", "TransEffect", "PictureStretch",
          "FontName0", "FontName1", "FontBold", "SoundIndex"]

def stats(path):
    data = P.load(path)
    by_type = collections.Counter()
    ek = collections.defaultdict(collections.Counter)      # key -> Counter((type, value))
    for i, end, name in P._section_index(data):
        blk = data[i:end]
        if name == "Element":
            kv = P._kv(blk)
            t = f"{kv.get('Type','?')}.{kv.get('SubType','?')}"
            by_type[t] += 1
            for k in KEYS_E:
                if k in kv:
                    ek[k][(t, kv[k])] += 1
        elif name == "State":
            kv = P._kv(blk)
            for k in KEYS_S:
                if k in kv:
                    ek["state:" + k][("", kv[k])] += 1
    return by_type, ek

if __name__ == "__main__":
    for path in sys.argv[1:]:
        by_type, ek = stats(path)
        print("=" * 8, path.split("/")[-1], "| loai phan tu:", dict(sorted(by_type.items(), key=lambda kv: -kv[1])))
        for k, c in ek.items():
            # gom theo giá trị (bỏ loại) cho gọn, kèm loại nào có giá trị khác mặc định
            vals = collections.Counter()
            where = collections.defaultdict(set)
            for (t, v), n in c.items():
                vals[v] += n
                where[v].add(t)
            top = ", ".join(f"{v}x{n}" + (f"[{'/'.join(sorted(where[v]))[:40]}]" if k in ("RoundRadius", "opacity", "nAngle", "Style") and len(vals) > 1 else "")
                            for v, n in vals.most_common(8))
            print(f"  {k:22s} {top}")
