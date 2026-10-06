# -*- coding: utf-8 -*-
"""L26 (05/10/2026): gom file sao lưu .bak của việc v28 (thư mục hồ sơ + _script) vào MỘT thư mục lưu trữ, giữ đường dẫn tương đối
   (tránh trùng tên), ghi danh sách gốc -> đích + mã băm. KHÔNG xoá file nào. File .bak ở thư mục gốc 1_HMI_noVR_AI (bản HMI cũ
   01–02/10, không thuộc v28) để nguyên. Chạy lại được: file đã chuyển thì bỏ qua."""
import csv, hashlib, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOC = os.path.normpath(os.path.join(HS, '..', '..'))                      # 1_HMI_noVR_AI
DICH = os.path.join(HS, 'luu-tru', 'bak-v28_20261005')
NGUON = [os.path.join(GOC, '_SOAT-LOI-OTL30A', 'ke-hoach-ui-v28-chuan-duc'), os.path.join(GOC, '_script')]


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


ds = []
for n in NGUON:
    for d, _dirs, fs in os.walk(n):
        if os.path.normpath(d).startswith(os.path.normpath(DICH)):
            continue
        ds += [os.path.join(d, f) for f in fs if f.endswith('.bak')]
os.makedirs(DICH, exist_ok=True)
ds_csv = os.path.join(DICH, 'danh-sach.csv')
cu = list(csv.reader(open(ds_csv, encoding='utf-8-sig'))) if os.path.exists(ds_csv) else [['goc', 'dich', 'sha256_16', 'byte']]
for p in sorted(ds):
    tg = os.path.relpath(p, GOC)
    q = os.path.join(DICH, tg)
    os.makedirs(os.path.dirname(q), exist_ok=True)
    if os.path.exists(q):
        raise SystemExit('LOI: đích đã có %s — không ghi đè' % q)
    hb, nb = h16(p), os.path.getsize(p)
    shutil.move(p, q)
    if h16(q) != hb:
        raise SystemExit('LOI: mã băm đổi sau khi chuyển %s' % tg)
    cu.append([tg, os.path.relpath(q, GOC), hb, nb])
w = csv.writer(open(ds_csv, 'w', encoding='utf-8-sig', newline=''))
w.writerows(cu)
print('đã chuyển %d file (tổng trong danh sách %d) -> %s' % (len(ds), len(cu) - 1, os.path.relpath(DICH, GOC)))
