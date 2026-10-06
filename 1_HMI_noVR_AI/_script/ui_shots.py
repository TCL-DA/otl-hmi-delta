"""python g_shots.py <dpa> <outdir> <sid,sid,...> [--lang 0|1] [--no-compile] [--lint-only]"""
import sys, time, os, json
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa/emu")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(r"F:/Project/112_Quanly/mcp-dpa")
import server, dpa_core, t_exact, dia_compile
C = dpa_core.call
P, OUT, sids = sys.argv[1], sys.argv[2], [int(s) for s in sys.argv[3].split(",")]
os.makedirs(OUT, exist_ok=True)
if "--no-compile" not in sys.argv:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import dia_compile_check as g_compile
    res, logs = g_compile.compile_check(P)
    print("bien dich:", res[:120], "| canh bao kho anh:", sum("Picture Banks" in x for x in logs))
VR = {"{Link2}1@W40086": [-1000, 1000]}
for lang in (0, 1):
    r = t_exact.dpa_exact_lint(path=P, screens=sids, lang=lang, value_ranges=VR)
    print("lint lang", lang, r["tom_tat"])
    for e in r.get("loi") or []:
        if e["code"] in ("X3_CHU_DE_CHU",) and e.get("co_the_loai_tru"):
            continue
        print("   ", json.dumps(e, ensure_ascii=False)[:230])
if "--lint-only" in sys.argv:
    sys.exit(0)
lang = 1 if "--vi" in sys.argv else 0
C("emu_start", {"path": P, "state": "_g2", "fresh_state": True}); time.sleep(4)
from PIL import Image, ImageChops
for s in sids:
    base = 6 if s in (8, 11, 19) else 2
    fn = os.path.join(OUT, "man%02d.png" % s)
    for attempt in range(3):
        C("emu_screen", {"screen_id": base}); time.sleep(1.5)
        if s == base:
            C("emu_shot", {"out_png": fn}); break
        C("emu_shot", {"out_png": fn + ".base.png"})
        C("emu_screen", {"screen_id": s}); time.sleep(2.5)
        C("emu_shot", {"out_png": fn})
        diff = ImageChops.difference(Image.open(fn).convert("RGB"), Image.open(fn + ".base.png").convert("RGB"))
        os.remove(fn + ".base.png")
        if diff.getbbox():
            break
        print("  man", s, "chua mo, thu lai", attempt + 1)
C("emu_stop", {}); C("emu_state", {"action": "reset", "state": "_g2"})
print(sorted(os.listdir(OUT)))
