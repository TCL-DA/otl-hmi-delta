# -*- coding: utf-8 -*-
"""L46: đo khoá liên động trên PANEL THẬT (màn thử 90 của T-COIL). Nút n ghi $960+n, khoá mức 0 (khoá khi biến = 1):
  L B11 (macro đặt 1 -> PHẢI khoá) · L B10 (0 -> mở) · L B13 (0 -> mở) · L B6 (board ghi) · nb B11 = $953.0 (1 -> khoá) · nb B10 = $952.0 (0 -> mở)
Mỗi nút chạm 3 lần (qua VNC), đọc $960+n qua Modbus TCP trước / sau từng lần; 12 ảnh theo thời gian xem biển cấm có chớp không.
    python kiem_khoa_coil.py   -> coil/khoa/ket-qua.json + ảnh"""
from panel_mk import MK  # noqa: E402  (L47: mật khẩu VNC từ biến môi trường OTL_PANEL_MK)
import json, os, socket, struct, sys, time, warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')
from vncdotool import api
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
RA = HERE + '/coil/khoa'
os.makedirs(RA, exist_ok=True)
TEN = ['L B11', 'L B10', 'L B13', 'L B6', 'nb B11', 'nb B10']
MONG = ['khoá', 'mở', 'mở', '?', 'khoá', 'mở']


def doc(n):
    s = socket.create_connection(('169.254.116.153', 502), 3)
    s.send(struct.pack('>HHHBBHH', 1, 0, 6, 1, 3, 960 + n, 1))          # $960+n -> thanh ghi 961+n (địa chỉ 0-based 960+n)
    r = s.recv(64)
    s.close()
    return struct.unpack('>H', r[9:11])[0]


def main():
    c = api.connect('169.254.116.153::5900', password=MK)
    kq = []
    try:
        for i in range(12):
            c.captureScreen('%s/hang_%02d.png' % (RA, i))
            time.sleep(0.4)
        for n, ten in enumerate(TEN):
            x, y = 10 + 168 * n + 75, 530 + 32
            vs = [doc(n)]
            for _ in range(3):
                c.mouseMove(x, y)
                c.mousePress(1)
                time.sleep(1.5)
                vs.append(doc(n))
            doi = sum(1 for a, b in zip(vs, vs[1:]) if a != b)
            kq.append({'nut': ten, 'mong': MONG[n], 'gia_tri': vs, 'so_lan_doi': doi,
                       'thuc_te': 'khoá' if doi == 0 else ('mở' if doi == 3 else 'chập chờn (%d/3)' % doi)})
            print('%-7s mong %-5s  $%d: %s -> %s' % (ten, MONG[n], 960 + n, vs, kq[-1]['thuc_te']), flush=True)
            c.captureScreen('%s/sau_%d.png' % (RA, n))
    finally:
        c.disconnect()
    # biển cấm có chớp? so vùng từng nút giữa 12 ảnh
    ims = [Image.open('%s/hang_%02d.png' % (RA, i)).convert('RGB') for i in range(12)]
    for n, ten in enumerate(TEN):
        hop = (10 + 168 * n, 530, 160 + 168 * n, 594)
        mau = {ims[i].crop(hop).tobytes() for i in range(12)}
        kq[n]['so_mat_khac_nhau_12_anh'] = len(mau)
        print('%-7s so mat khac nhau trong 12 anh: %d' % (ten, len(mau)))
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
