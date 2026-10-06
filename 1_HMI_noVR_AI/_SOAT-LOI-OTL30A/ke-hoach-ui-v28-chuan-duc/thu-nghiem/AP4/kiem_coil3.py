# -*- coding: utf-8 -*-
"""L46 đo T-COIL3 trên panel thật: mỗi hàng (B21 macro đồng hồ · B22 macro nền · B4 · B11) — chữ ẩn/hiện qua 20 khung, đèn, khoá
(chạm 3 lần, đọc $960+n qua Modbus TCP). In bảng + lưu coil/coil3/ket-qua.json."""
from panel_mk import MK  # noqa: E402  (L47: mật khẩu VNC từ biến môi trường OTL_PANEL_MK)
import json, os, socket, struct, sys, time, warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')
from vncdotool import api
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
RA = HERE + '/coil/coil3'
os.makedirs(RA, exist_ok=True)
HANG = ['B21 (dong ho)', 'B22 (nen)', 'B4 (nen v26)', 'B11 (dong ho v26)']
X = [10, 230, 420, 600, 800]


def doc(n):
    s = socket.create_connection(('169.254.116.153', 502), 3)
    s.send(struct.pack('>HHHBBHH', 1, 0, 6, 1, 3, 960 + n, 1))
    r = s.recv(64)
    s.close()
    return struct.unpack('>H', r[9:11])[0]


def toi(im, hop):
    return sum(1 for v in im.crop(hop).convert('L').getdata() if v < 150)


def main():
    c = api.connect('169.254.116.153::5900', password=MK)
    kq = []
    try:
        ks = []
        for i in range(20):
            p = '%s/k%02d.png' % (RA, i)
            c.captureScreen(p)
            ks.append(Image.open(p).convert('RGB'))
            time.sleep(0.3)
        for n, ten in enumerate(HANG):
            y = 60 + 100 * n
            h1 = [toi(im, (X[1], y, X[1] + 170, y + 60)) > 40 for im in ks]
            h0 = [toi(im, (X[2], y, X[2] + 170, y + 60)) > 40 for im in ks]
            # đèn: chữ 'den 1' vs 'den 0' -> so chữ số cuối với ảnh mẫu bằng độ tối nửa phải
            den = [toi(im, (X[3] + 95, y, X[3] + 170, y + 60)) for im in ks]
            vs = [doc(n)]
            for _ in range(3):
                c.mouseMove(X[4] + 100, y + 32)
                c.mousePress(1)
                time.sleep(1.5)
                vs.append(doc(n))
            doi = sum(1 for a, b in zip(vs, vs[1:]) if a != b)
            r = {'hang': ten, 'hien_=1_so_khung': sum(h1), 'hien_=0_so_khung': sum(h0), 'den_do_toi': sorted(set(den)),
                 'khoa': 'khoá' if doi == 0 else ('mở' if doi == 3 else 'chập chờn %d/3' % doi), 'gia_tri': vs}
            kq.append(r)
            print(r, flush=True)
        c.captureScreen(RA + '/cuoi.png')
    finally:
        c.disconnect()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
