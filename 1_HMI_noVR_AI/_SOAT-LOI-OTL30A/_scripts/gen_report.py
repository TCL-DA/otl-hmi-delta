# -*- coding: utf-8 -*-
"""Gom toan bo loi HMI OTL-30A (tru loi dich) -> bao cao Markdown + JSON."""
import sys, io, json, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
import t_lint, dpa_parser as dpa

# Bo gioi han 80 -> lay het
t_lint._hits = lambda rows, limit=None: {"count": len(rows), "items": list(rows)}

PATH = r"F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v23.dpa"
OUT  = r"F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A"
os.makedirs(OUT, exist_ok=True)

# Ten man (neu co)
try:
    scr = {s["id"]: (s.get("name") or "") for s in dpa.app_info(PATH).get("screens", [])}
except Exception:
    scr = {}
def snm(sid):
    n = scr.get(sid) or scr.get(str(sid)) or ""
    return "Man %s%s" % (sid, (" - " + n) if n else "")

cats = [
    ("touch", "Nut/o nham qua nho (<136x76, kho bam bang gang tay)", t_lint.lint_touch_size),
    ("contrast", "Tuong phan chu/nen kem (<4.5:1, kho doc)", t_lint.lint_contrast),
    ("overlap", "Phan tu bam chong len nhau (>2px)", t_lint.lint_overlap),
    ("write", "Nhieu phan tu CUNG ghi 1 dia chi (xung dot ghi)", t_lint.lint_write_conflicts),
    ("unused", "Man mo coi (khong man nao goi toi)", t_lint.lint_unused_screens),
    ("decimal", "Cung dia chi nhung so le thap phan khac nhau (hien sai gia tri)", t_lint.lint_decimal),
    ("macro", "Macro qua dai (>40 dong, lam HMI cham)", t_lint.lint_macro_heavy),
    ("security", "Lo an ninh", t_lint.lint_security),
    ("alarm_dup", "Bao dong trung dia chi trigger", t_lint.lint_alarm_dup_addr),
]

data = {}
total = 0
for key, desc, fn in cats:
    try:
        r = fn(PATH)
    except Exception as e:
        r = {"count": 0, "items": [], "error": str(e)}
    items = r.get("items") or r.get("issues") or []
    cnt = r.get("count", len(items))
    data[key] = {"desc": desc, "count": cnt, "items": items}
    total += cnt

# --- Markdown ---
md = []
md.append("# BAO CAO SOAT LOI HMI — OTL-30A")
md.append("")
md.append("**File:** `OTL-30A-AI-1002-v23.dpa` (ban dang chay tren panel, VNC bat)")
md.append("**Phuong phap:** doc file .dpa cap binary (bo lint tung phan tu) + anh VNC truc tiep.")
md.append("**Pham vi:** KHONG tinh loi dich (toan bo coi nhu tieng Anh).")
md.append("")
md.append("## Tong hop")
md.append("")
md.append("| # | Loai loi | So luong |")
md.append("|---|----------|---------:|")
for i, (key, desc, _) in enumerate(cats, 1):
    md.append("| %d | %s | %d |" % (i, desc, data[key]["count"]))
md.append("| | **TONG** | **%d** |" % total)
md.append("")

n = 0
for key, desc, _ in cats:
    d = data[key]
    md.append("")
    md.append("## %s (%d)" % (desc, d["count"]))
    md.append("")
    for it in d["items"]:
        n += 1
        if key == "touch":
            md.append("%d. %s | el#%s %s | %sx%s px (can >=%s) %s" % (
                n, snm(it.get("screen")), it.get("index"), it.get("kind"),
                it.get("w"), it.get("h"), it.get("need"),
                ("| \"%s\"" % it.get("label")) if it.get("label") else ""))
        elif key == "contrast":
            md.append("%d. %s | el#%s %s | ty le %.2f:1 | chu %s / nen %s %s" % (
                n, snm(it.get("screen")), it.get("index"), it.get("kind"),
                it.get("ratio", 0), it.get("font"), it.get("fill"),
                ("| \"%s\"" % it.get("label")) if it.get("label") else ""))
        elif key == "overlap":
            md.append("%d. %s | el#%s (%s) chong el#%s (%s) | dien tich %s px2" % (
                n, snm(it.get("screen")), it.get("a"), it.get("a_kind"),
                it.get("b"), it.get("b_kind"), it.get("overlap_px")))
        elif key == "write":
            ws = it.get("writers", [])
            who = "; ".join("man%s/el%s %s" % (w.get("screen"), w.get("index"), w.get("kind")) for w in ws)
            md.append("%d. Dia chi `%s` bi ghi boi %d phan tu: %s" % (
                n, it.get("addr"), len(ws), who))
        elif key == "unused":
            md.append("%d. %s" % (n, snm(it if not isinstance(it, dict) else it.get("screen", it))))
        elif key == "decimal":
            md.append("%d. Dia chi `%s` hien voi so le khac nhau: %s" % (
                n, it.get("addr"), it.get("dot_nums")))
        elif key == "macro":
            md.append("%d. Macro `%s` (%s): %s dong, %s byte" % (
                n, it.get("key"), it.get("owner"), it.get("lines"), it.get("bytes")))
        elif key == "security":
            md.append("%d. %s" % (n, it))
        elif key == "alarm_dup":
            md.append("%d. %s" % (n, json.dumps(it, ensure_ascii=False)))
        else:
            md.append("%d. %s" % (n, json.dumps(it, ensure_ascii=False)))
    md.append("")

report = "\n".join(md)
open(os.path.join(OUT, "bao_cao_loi.md"), "w", encoding="utf-8").write(report)
json.dump(data, open(os.path.join(OUT, "loi_chi_tiet.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

print("TONG LOI (tru dich):", total)
for key, desc, _ in cats:
    print("  %-10s %4d" % (key, data[key]["count"]))
print("Da ghi:", OUT)
