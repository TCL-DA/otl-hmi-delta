# -*- coding: utf-8 -*-
"""09/10/2026 — chủ máy: "test vài lần đi cho ok", "quay lại toàn bộ quá trình, 1 s/khung, xem cho kỹ".
Mỗi mẻ: lò ảo máy nóng -> quay màn panel 1 ảnh/giây -> hồ sơ + Start + rang + xả (rang_that.py) -> dựng MP4 -> soi từng khung.
    python chay_nhieu_me.py <số mẻ> <thư mục tổng kết>
Ghi <tổng kết>/me<N>/{su-kien, video, soi}; dòng 'TONG KET me N: ...' cuối mỗi mẻ."""
import json
import os
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SCR = 'C:/Users/truon/AppData/Local/Temp/claude/f--Project-100-OTL-06ALS---CMS---Cacao/72cfbe56-5fc0-41c2-b951-c36d7c1a3f23/scratchpad'
AP4 = 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4'
VIDEO = 'F:/Kho-anh/10_Video/HMI-v28-panel/261009'
sys.path.insert(0, AP4)
from thi_nghiem_acc15_vung_tcp import Mb  # noqa: E402

N = int(sys.argv[1])
TONG = sys.argv[2]
ENV = dict(os.environ, PYTHONIOENCODING='utf-8', OTL_LO_ET='1', OTL_LO_F_RONG='1.581')


def doc():
    for _ in range(40):
        try:
            m = Mb('169.254.116.153')              # Z40: m.o() chọn khối $600 (bản cũ) / $820 (bản mới)
            return m.doc(3, m.o(600), 28), m.doc(3, m.o(650), 3)
        except Exception:  # noqa: BLE001
            time.sleep(3)
    return None, None


def py(*a, **k):
    return subprocess.Popen([sys.executable, '-W', 'ignore'] + list(a), env=ENV, **k)


for n in range(1, N + 1):
    t0 = time.strftime('%y%m%d-%H%M')
    ph = '%s/me%d_%s' % (TONG, n, t0)
    os.makedirs(ph, exist_ok=True)
    kh = '%s/khung_me%d' % (SCR, n)
    os.makedirs(kh, exist_ok=True)
    for f in os.listdir(kh):
        os.remove(os.path.join(kh, f))
    v, o = doc()
    print('me %d: bat dau %s · board BT %s · START %s relay %s' % (n, t0, v and v[1], o and o[1], o and o[0]), flush=True)
    lo = py(HERE + '/lo_nhiet.py', ph, '205', '210', '190', '0', stdout=open(ph + '/lo.log', 'w'), stderr=subprocess.STDOUT)
    qu = py(HERE + '/quay_1s.py', kh, '45', stdout=open(ph + '/quay.log', 'w'), stderr=subprocess.STDOUT)
    time.sleep(8)
    for buoc in ('ho_so', 'start'):
        r = py(HERE + '/rang_that.py', ph, buoc, stdout=open('%s/%s.log' % (ph, buoc), 'w'), stderr=subprocess.STDOUT)
        r.wait()
    open(kh + '/DUNG', 'w').close()
    qu.wait()
    lo.terminate()
    time.sleep(1)
    mp4 = '%s/me%d_%s_1fps.mp4' % (VIDEO, n, t0)
    ds = kh + '/ds.txt'
    with open(ds, 'w', encoding='ascii') as f:
        for x in sorted(os.listdir(kh)):
            if x.endswith('.jpg'):
                f.write("file '%s/%s'\nduration 1\n" % (kh, x))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', ds, '-vf', 'fps=1,format=yuv420p',
                    '-c:v', 'libx264', mp4])
    with open(ph + '/soi.txt', 'w', encoding='utf-8') as f:
        subprocess.run([sys.executable, SCR + '/soi_khung.py', kh, ph + '/soi'], stdout=f, env=ENV)
    ket = [x for x in open(ph + '/rang_that.log', encoding='utf-8', errors='replace')] if os.path.exists(ph + '/rang_that.log') else []
    kq = [x.strip() for x in open(ph + '/start.log', encoding='utf-8', errors='replace') if x.startswith(('DAT', 'LOI', 'KET QUA'))]
    print('TONG KET me %d: %s' % (n, ' | '.join(kq[-6:])), flush=True)
    print('   video %s · soi %s/soi.txt' % (mp4, ph), flush=True)
    time.sleep(5)
print('XONG %d me' % N, flush=True)
