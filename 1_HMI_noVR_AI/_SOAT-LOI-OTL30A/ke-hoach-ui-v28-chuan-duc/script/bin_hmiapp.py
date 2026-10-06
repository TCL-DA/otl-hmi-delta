# Mổ HMIApp.exe (runtime panel DOP-100, bản PC) ở cấp binary:
#   1) DLL nạp + hàm Qt nhập theo lớp   2) lớp RTTI (phần tử runtime)
#   3) chuỗi khoá thuộc tính             4) tham số tức thời tại chỗ gọi hàm vẽ quan trọng
import re, sys, json, collections
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

EXE = "C:/Program Files (x86)/Delta Industrial Automation/DIAStudio/DIAScreen 1.8/ScrEditApp/Emulator/100_Series/100/HMIApp.exe"
OUT = "C:/Users/truon/AppData/Local/Temp/claude/f--Project-100-OTL-06ALS---CMS---Cacao/a0cf71a0-5eba-40fa-aa40-8af008817c2b/scratchpad/"
pe = pefile.PE(EXE, fast_load=False)
base = pe.OPTIONAL_HEADER.ImageBase
data = open(EXE, "rb").read()

def demangle(n):
    """?method@Class@@... -> (Class, method); ??0Class@@ -> (Class, ctor)"""
    if n.startswith("??0"):
        m = re.match(r"\?\?0([A-Za-z0-9_]+)@", n)
        return (m.group(1), "<ctor>") if m else (None, n)
    if n.startswith("??_"):
        return (None, n)
    m = re.match(r"\?([A-Za-z0-9_]+)@([A-Za-z0-9_]+)@", n)
    return (m.group(2), m.group(1)) if m else (None, n)

imports = {}       # dll -> list[(name, iat_va)]
for e in getattr(pe, "DIRECTORY_ENTRY_IMPORT", []):
    dll = e.dll.decode(errors="replace")
    imports[dll] = [((i.name or b"#%d" % i.ordinal).decode(errors="replace"), i.address) for i in e.imports]
for e in getattr(pe, "DIRECTORY_ENTRY_DELAY_IMPORT", []):
    dll = "[delay] " + e.dll.decode(errors="replace")
    imports[dll] = [((i.name or b"#%d" % i.ordinal).decode(errors="replace"), i.address) for i in e.imports]

print("== 1) DLL NAP (so ham) ==")
for dll, lst in sorted(imports.items(), key=lambda kv: -len(kv[1])):
    print(f"  {len(lst):5d}  {dll}")

by_class = collections.defaultdict(set)
iat = {}
for dll, lst in imports.items():
    for name, addr in lst:
        c, m = demangle(name)
        if c:
            by_class[c].add(m)
            iat[(c, m, name)] = addr

KEEP = ["QPainter", "QPainterPath", "QPen", "QBrush", "QGradient", "QLinearGradient", "QRadialGradient",
        "QConicalGradient", "QImage", "QPixmap", "QBitmap", "QRegion", "QTransform", "QMatrix", "QFont",
        "QFontMetrics", "QFontMetricsF", "QFontDatabase", "QRawFont", "QMovie", "QImageReader", "QIcon",
        "QSvgRenderer", "QGraphicsDropShadowEffect", "QGraphicsBlurEffect", "QGraphicsOpacityEffect",
        "QGraphicsEffect", "QPropertyAnimation", "QVariantAnimation", "QEasingCurve", "QTimeLine",
        "QScroller", "QGestureEvent", "QSwipeGesture", "QTouchEvent", "QColor", "QOpenGLContext",
        "QStaticText", "QTextDocument", "QTextLayout", "QChart", "QLineSeries", "QWebSocket", "QSound",
        "QSoundEffect", "QMediaPlayer", "QCamera", "QVideoWidget", "QLabel", "QWidget"]
print("\n== 2) HAM QT NHAP THEO LOP (loc lop lien quan ve) ==")
for c in KEEP:
    if c in by_class:
        ms = sorted(by_class[c])
        print(f"  {c} ({len(ms)}): " + ", ".join(ms))
print("  -- lop KHONG co trong import:", ", ".join(c for c in KEEP if c not in by_class))

# ---- RTTI ----
rtti = sorted(set(m.decode() for m in re.findall(rb"\.\?AV([A-Za-z0-9_]{3,60})@@", data)))
print(f"\n== 3) LOP RTTI ({len(rtti)} lop) — loc lop phan tu/ve ==")
pat = re.compile(r"(?i)button|lamp|graph|trend|chart|meter|gauge|bar|pie|picture|image|gif|anim|move|alarm|"
                 r"recipe|table|list|input|display|text|line|rect|circle|ellipse|arc|polygon|pipe|scale|"
                 r"keypad|keyboard|pdf|web|camera|video|media|qr|barcode|slider|scroll|switch|combo|"
                 r"element|object|item|draw|paint|marquee|clock|calendar|log|history|sample|curve|xy|wnd")
hit = [c for c in rtti if pat.search(c) and not c.startswith("Q")]
for i in range(0, len(hit), 6):
    print("  " + "  ".join(hit[i:i + 6]))

# ---- chuỗi khoá ----
ascii_ = set(m.decode() for m in re.findall(rb"[\x20-\x7e]{4,60}", data))
keys = sorted(s for s in ascii_ if re.fullmatch(r"[A-Z][A-Za-z0-9_]{3,40}", s))
kw = re.compile(r"(?i)round|radius|corner|alpha|opacit|transp|shadow|glass|gradient|fill|blur|rotat|angle|"
                r"anim|gif|svg|twinkl|blink|flash|stretch|picture|image|font|bold|italic|underl|wrap|elide|"
                r"arc|pie|ellipse|polygon|pen|dash|cap|join|spline|smooth|curve|scale|needle|slider|scroll|"
                r"swipe|gesture|popup|marquee|moving|style|border|frame|shade|3d|effect|bevel|coord|dyn|"
                r"pos|visible|invisible|interlock|align|antialias|bmp|lua|pdf|web|qr|video|camera|sound|beep")
vis = [k for k in keys if kw.search(k)]
print(f"\n== 4) KHOA CHUOI LIEN QUAN HIEN THI ({len(vis)} / {len(keys)} khoa CamelCase) ==")
for i in range(0, len(vis), 8):
    print("  " + "  ".join(vis[i:i + 8]))
json.dump({"keys": keys, "rtti": rtti}, open(OUT + "hmiapp_strings.json", "w"), indent=0)

# ---- tham số tại chỗ gọi ----
text = next(s for s in pe.sections if s.Name.startswith(b".text"))
tbytes = text.get_data()
tva = base + text.VirtualAddress
md = Cs(CS_ARCH_X86, CS_MODE_32)

def callsites(c, m):
    out = []
    for (cc, mm, raw), addr in iat.items():
        if cc == c and mm == m:
            needle = b"\xff\x15" + addr.to_bytes(4, "little")
            for mt in re.finditer(re.escape(needle), tbytes):
                out.append((raw, tva + mt.start(), mt.start()))
    return out

def pushes_before(off, n=6):
    """giải mã ngược: thử các điểm bắt đầu, chọn đường giải mã kết thúc đúng tại lệnh call"""
    for back in range(40, 4, -1):
        st = off - back
        if st < 0:
            continue
        ins = list(md.disasm(tbytes[st:off + 6], tva + st))
        if ins and ins[-1].address == tva + off and ins[-1].mnemonic == "call":
            return [f"{i.mnemonic} {i.op_str}" for i in ins[-1 - n:-1]]
    return []

checks = [("QPainter", "setRenderHint"), ("QPainter", "setRenderHints"), ("QPainter", "setOpacity"),
          ("QPainter", "setCompositionMode"), ("QPainter", "drawRoundedRect"), ("QPainter", "drawRoundRect"),
          ("QPainter", "drawArc"), ("QPainter", "drawPie"), ("QPainter", "drawChord"), ("QPainter", "drawEllipse"),
          ("QPainter", "rotate"), ("QPainter", "setClipPath"), ("QPainter", "setClipRegion"),
          ("QPen", "setCapStyle"), ("QPen", "setJoinStyle"), ("QPen", "setStyle"), ("QPen", "setDashPattern"),
          ("QImage", "convertToFormat"), ("QImage", "createMaskFromColor"), ("QImage", "createHeuristicMask"),
          ("QPixmap", "setMask"), ("QFont", "setStyleStrategy"), ("QFont", "setHintingPreference"),
          ("QFontMetrics", "elidedText"), ("QMovie", "<ctor>"), ("QPainterPath", "addRoundedRect"),
          ("QPainterPath", "arcTo"), ("QPainterPath", "cubicTo"), ("QConicalGradient", "<ctor>"),
          ("QRadialGradient", "<ctor>"), ("QLinearGradient", "<ctor>"), ("QTransform", "rotate")]
print("\n== 5) CHO GOI + THAM SO TUC THOI (5 lenh truoc call) ==")
for c, m in checks:
    cs = callsites(c, m)
    if not cs:
        print(f"  {c}::{m}: 0 cho goi (hoac khong nhap)")
        continue
    imms = collections.Counter()
    for raw, va, off in cs:
        p = pushes_before(off)
        im = [x.split(" ", 1)[1] for x in p if x.startswith("push") and re.fullmatch(r"push (0x[0-9a-f]+|\d+)", x)]
        imms[" ".join(im[-3:])] += 1
    top = "; ".join(f"[{k or '-'}]x{v}" for k, v in imms.most_common(6))
    print(f"  {c}::{m}: {len(cs)} cho goi | push tuc thoi: {top}")
