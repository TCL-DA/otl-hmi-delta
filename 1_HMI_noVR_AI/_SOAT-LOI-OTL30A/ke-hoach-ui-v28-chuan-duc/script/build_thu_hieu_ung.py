# Bản THỬ (không giao khách) từ v27: bật khử răng cưa + làm mượt chữ toàn file,
# và gắn 4 hiệu ứng lên màn 2 để chứng minh trên runtime HMIApp: bo góc lớn, trong suốt, xoay, bóng đổ.
import os, re, sys
sys.path.insert(0, "F:/Project/112_Quanly/mcp-dpa")
import dpa_writer as W

SRC = "F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v27.dpa"
OUTDIR = "C:/Users/truon/AppData/Local/Temp/claude/f--Project-100-OTL-06ALS---CMS---Cacao/a0cf71a0-5eba-40fa-aa40-8af008817c2b/scratchpad/thu_hieu_ung"
OUT = OUTDIR + "/OTL30A-thu-hieu-ung.dpa"
os.makedirs(OUTDIR, exist_ok=True)

head, ini = W.decode(SRC)
n_aa = ini.count(b"\r\nantialiasing=0\r\n")
n_sf = ini.count(b"\r\nSmoothFont=0\r\n")
ini = ini.replace(b"\r\nantialiasing=0\r\n", b"\r\nantialiasing=1\r\n")
ini = ini.replace(b"\r\nSmoothFont=0\r\n", b"\r\nSmoothFont=1\r\n")


def put_before_aa(blk, key, val):
    """Khoá có rồi thì sửa; chưa có thì chèn ngay trước 'antialiasing=' như Delta tự lưu."""
    pat = ("\r\n%s=[^\r\n]*\r\n" % re.escape(key)).encode()
    rep = ("\r\n%s=%s\r\n" % (key, val)).encode()
    new, n = re.subn(pat, rep, blk, count=1)
    if n:
        return new
    i = blk.find(b"\r\nantialiasing=")
    if i < 0:
        raise SystemExit("khong thay antialiasing trong phan tu")
    return blk[:i] + ("\r\n%s=%s" % (key, val)).encode() + blk[i:]


EDITS = {
    5: {"RoundRadius": "16"},                                   # thẻ Charge: bo góc lớn
    7: {"RoundRadius": "16", "opacity": "120"},                 # thẻ cài đặt lớn: bán trong suốt
    53: {"nAngle": "90"},                                       # chữ 'DEV %': xoay 90°
    24: {"EnableShadowEffect": "1", "ShadowBlurRadius": "8",    # số BT: bóng đổ
         "ShadowOffsetX": "3", "ShadowOffsetY": "3", "ShadowColor": "#000000"},
}

a, end, bnd, i, j = W.screen_range(ini, "2")
items = W.elements_of(ini, "2")
parts = [ini[bnd[i][0]:bnd[i][1]]]
for n, (el, sts) in enumerate(items):
    if n in EDITS:
        for k, v in EDITS[n].items():
            if k.lower().endswith("color"):
                el = W.setk(el, k, v)
            else:
                el = put_before_aa(el, k, v)
    parts.append(el + b"".join(sts))
ini = ini[:bnd[i][0]] + b"".join(parts) + ini[end:]

W.save(OUT, head, ini, src=SRC)
print("ok", OUT, "| antialiasing 0->1:", n_aa, "| SmoothFont 0->1:", n_sf)
print("validate:", W.validate(OUT))
