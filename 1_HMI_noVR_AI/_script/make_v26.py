"""v25 -> v26 (03/10/2026): DỌN GỌN — xoá màn không có đường vào + phần tử trùng bị che. Hình và hành vi không đổi.

Sao lưu trước khi xoá: _archive/261003_truoc-don-gon/OTL-30A-AI-1002-v25.dpa (sha1 khớp).

Căn cứ (đối chiếu firmware + toàn bộ HMI, scratchpad reach.py / dead_objects.py):
- Firmware KHÔNG đổi màn: SCRNUM_CONTROL_W (W40050 = CtrlScreenVar) chỉ #define, không lệnh ghi nào;
  không macro nào ghi W40050; Lua chỉ là khung mặc định rỗng; không khoá cấu hình nào trỏ tới các màn dưới.
- Màn 4 'Screen_4', 7 'SAVE PROFILE', 21/22 'SELECT' (bản cũ), 31 'PROGRAM MANUAL' (bản sao dùng W41xxx mà
  firmware không đọc/ghi): KHÔNG có nút GoTo, macro OPENSCREEN hay đường nào dẫn tới. Màn 7 còn ghi đè thẳng
  W40060..75 (ô firmware hiện BT/ET) — nếu mở được cũng là lỗi.
- Màn 12: 10 đường kẻ 12/2..11 trùng hệt 12/67..76 (chỉ khác GroupID) và 3 công tắc chọn hồ sơ 12/12,13,14
  nằm DƯỚI 12/88,89,91 cùng chỗ cùng địa chỉ — bản dưới mang macro đời cũ (GOTO LABEL, BMOV $M970), bị che
  nên không bao giờ nhận chạm; bản trên dùng macro chuẩn giống mọi công tắc trang 1/2 -> giữ bản trên.
- Ô hiển thị / ô nhập trên các màn còn giữ: 345/345 ô có nguồn ghi, 0 ô nhập không ai đọc -> không xoá thêm.
"""
import json
import re
import sys

sys.path.insert(0, r"F:/Project/112_Quanly/mcp-dpa")
import server  # noqa: E402,F401
import dpa_writer as W  # noqa: E402

SRC = r"F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1002-v25.dpa"
OUT = r"F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1002-v26.dpa"
DEAD = [31, 22, 21, 7, 4]
head, ini = W.decode(SRC)
log = []


def el(sid, idx):
    return W.elements_of(ini, str(sid))[idx]


def same(a, b):
    """Cùng loại, cùng khung, cùng địa chỉ đọc/ghi/ẩn hiện, cùng chữ."""
    ea, sa = el(12, a)
    eb, sb = el(12, b)
    keys = ("Type", "SubType", "X", "Y", "Width", "Height", "ReadVar", "WriteVar", "VisibleVar", "InterLockVar")
    return all(W.getk(ea, k) == W.getk(eb, k) for k in keys) and \
        [W.getstr(s, "wTextLen0") for s in sa] == [W.getstr(s, "wTextLen0") for s in sb]


# 1) màn 12: xoá bản NẰM DƯỚI của các cặp trùng (giữ bản trên cùng -> hình + chạm không đổi)
pairs = [(i, i + 65) for i in range(2, 12)] + [(12, 88), (13, 89), (14, 91)]
for lo, hi in pairs:
    assert same(lo, hi), (lo, hi)
for lo, hi in pairs[10:]:   # công tắc: bản trên phải là macro chuẩn 5 dòng (FILL rồi bật chính nó)
    mac = el(12, hi)[0]
    assert b"FILL" in mac and b"GOTO LABEL" not in mac, hi
    assert b"GOTO LABEL" in el(12, lo)[0], lo
for lo, _ in sorted(pairs, reverse=True):
    ini, r = W.OPS["delete_element"](ini, sid="12", index=lo)
    log.append(("xoa phan tu 12/%d" % lo, r["type"]))

# 2) xoá 5 màn không có đường vào — chỉ khi mọi chỗ trỏ tới nó đều nằm trong chính nhóm màn chết
for sid in DEAD:
    refs = [x for x in W._screen_refs(ini, str(sid)) if x.get("in_screen") != str(sid)]
    bad = [x for x in refs if int(x.get("in_screen") or -1) not in DEAD]
    assert not bad, (sid, bad[:3])
    n = len(W.elements_of(ini, str(sid)))
    ini, r = W.OPS["delete_screen"](ini, sid=str(sid), force=True)
    log.append(("xoa man %d" % sid, "%d phan tu" % n))

W.save(OUT, head, ini, src=SRC)
print(json.dumps({"out": OUT, "buoc": log}, ensure_ascii=False, indent=1))
