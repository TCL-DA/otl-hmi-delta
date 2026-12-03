"""Quét nhật ký phiên Claude Code (.jsonl) của 2 ngày làm .dpa: gom LỖI và chỗ TỐN TOKEN / THỜI GIAN.

    python quet_phien.py <thư mục projects/...> <từ ngày YYYY-MM-DD> <file ra .json>
In gọn: số lệnh, số lệnh lỗi theo loại, 15 kết quả lệnh dài nhất, số lần đọc ảnh, thời gian chờ.
"""
import collections
import glob
import json
import os
import re
import sys

ROOT, SINCE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
TAT_CA = "tat-ca" in sys.argv[4:]          # soi MỌI phiên (không lọc theo từ khoá dpa/HMI)
KW = ("dpa", "HMI", "DIAScreen", "emu_", "113_HMI", "mcp-dpa", "ui_kit", "ui_g")

ERR = [
    ("python Traceback", re.compile(r"Traceback \(most recent call last\)")),
    ("SyntaxError", re.compile(r"SyntaxError")),
    ("UnicodeEncodeError cp1252", re.compile(r"UnicodeEncodeError|charmap")),
    ("unicodeescape / thoát chuỗi", re.compile(r"unicodeescape|unterminated string literal")),
    ("AssertionError (vá chuỗi không khớp)", re.compile(r"AssertionError")),
    ("ModuleNotFoundError / ImportError", re.compile(r"ModuleNotFoundError|ImportError")),
    ("KeyError / IndexError", re.compile(r"KeyError|IndexError")),
    ("FileNotFoundError", re.compile(r"FileNotFoundError|No such file")),
    ("bash: unexpected EOF / cú pháp", re.compile(r"unexpected EOF|syntax error near")),
    ("hết giờ lệnh", re.compile(r"timed out|did not complete within|timeout")),
    ("DIAScreen sập / hộp thoại", re.compile(r"ProcessException|0xC0000005|Picture Banks have not")),
    ("guard báo vi phạm", re.compile(r"VI PHAM: [1-9]")),
    ("Edit: chuỗi không tìm thấy", re.compile(r"String to replace not found|old_string")),
    ("file chưa đọc trước khi sửa", re.compile(r"File has not been read yet|has been modified since read")),
]


def text_of(c):
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(x.get("text", "") if isinstance(x, dict) else str(x) for x in c)
    return str(c)


def main():
    stats = {"phien": 0, "lenh": 0, "lenh_loi": 0}
    by_tool = collections.Counter()
    err_kind = collections.Counter()
    err_samples = collections.defaultdict(list)
    big = []
    out_chars = collections.Counter()
    img_reads = 0
    theo_ngay, theo_phien, module_thieu = collections.Counter(), collections.Counter(), collections.Counter()
    for f in glob.glob(os.path.join(ROOT, "*.jsonl")):
        calls, dpa_related = {}, False
        try:
            lines = open(f, encoding="utf-8").read().splitlines()
        except Exception:
            continue
        recs = []
        for ln in lines:
            try:
                d = json.loads(ln)
            except Exception:
                continue
            ts = d.get("timestamp", "")
            if ts and ts[:10] < SINCE:
                continue
            recs.append(d)
            if any(k in ln for k in KW):
                dpa_related = True
        if not recs or not (dpa_related or TAT_CA):
            continue
        stats["phien"] += 1
        for d in recs:
            msg = d.get("message") or {}
            content = msg.get("content")
            if not isinstance(content, list):
                continue
            for c in content:
                if not isinstance(c, dict):
                    continue
                if c.get("type") == "tool_use":
                    calls[c["id"]] = (c["name"], json.dumps(c.get("input", {}), ensure_ascii=False))
                    by_tool[c["name"]] += 1
                    stats["lenh"] += 1
                    if c["name"] == "Read" and re.search(r"\.(png|jpg)", calls[c["id"]][1], re.I):
                        img_reads += 1
                elif c.get("type") == "tool_result":
                    name, inp = calls.get(c.get("tool_use_id"), ("?", ""))
                    t = text_of(c.get("content"))
                    out_chars[name] += len(t)
                    big.append((len(t), name, inp[:160].replace("\n", " ")))
                    bad = bool(c.get("is_error"))
                    # 14/10/2026 — CHÍNH XÁC: bản cũ quét cả NỘI DUNG file mà Read / Grep / sed in ra -> đọc mã có chữ
                    # 'KeyError' / 'Traceback' cũng bị đếm là lỗi (cả khi đọc lại chính quet_phien.py). Chỉ phân loại khi
                    # lệnh THẬT SỰ hỏng (is_error) hoặc hết giờ.
                    if not bad and "did not complete" not in t:
                        continue
                    ngay = (d.get("timestamp") or "")[:10]
                    theo_ngay[ngay] += 1
                    theo_phien[os.path.basename(f)[:8]] += 1
                    for mm in re.findall(r"No module named '([\w.]+)'", t):
                        module_thieu[mm] += 1
                    for kind, rx in ERR:
                        if rx.search(t):
                            # 'timeout' xuất hiện hợp lệ trong mô tả công cụ -> chỉ tính khi lệnh thật sự lỗi
                            if kind == "hết giờ lệnh" and not (bad or "did not complete" in t):
                                continue
                            if kind.startswith("Edit") and not bad:
                                continue
                            err_kind[kind] += 1
                            if len(err_samples[kind]) < 3:
                                m = rx.search(t)
                                err_samples[kind].append((inp[:110].replace("\n", " "), t[max(0, m.start() - 60):m.start() + 140].replace("\n", " ")))
                            bad = True
                    if bad and not any(rx.search(t) for _k, rx in ERR):
                        err_kind["khác (is_error)"] += 1
                        if len(err_samples["khác (is_error)"]) < 6:
                            err_samples["khác (is_error)"].append((inp[:110].replace("\n", " "), t[:200].replace("\n", " ")))
                    stats["lenh_loi"] += bad
    big.sort(reverse=True)
    res = {"thong_ke": stats, "theo_cong_cu": by_tool.most_common(12), "ky_tu_ket_qua_theo_cong_cu": out_chars.most_common(8),
           "doc_anh": img_reads, "loai_loi": err_kind.most_common(), "mau_loi": err_samples,
           "theo_ngay": sorted(theo_ngay.items()), "module_thieu": module_thieu.most_common(),
           "phien_nhieu_loi": theo_phien.most_common(8), "ket_qua_dai_nhat": big[:25]}
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("phien:", stats, "| doc anh:", img_reads)
    print("cong cu:", by_tool.most_common(8))
    print("ky tu ket qua:", [(n, c // 1000) for n, c in out_chars.most_common(6)], "(nghin ky tu)")
    print("loai loi:")
    for k, n in err_kind.most_common():
        print("  %3d  %s" % (n, k))
    print("theo ngay:", sorted(theo_ngay.items()))
    print("module thieu:", module_thieu.most_common(8))
    print("ket qua dai nhat (ky tu, cong cu, lenh):")
    for n, name, inp in big[:14]:
        print("  %6d %-5s %s" % (n, name, inp[:120]))


if __name__ == "__main__":
    main()
