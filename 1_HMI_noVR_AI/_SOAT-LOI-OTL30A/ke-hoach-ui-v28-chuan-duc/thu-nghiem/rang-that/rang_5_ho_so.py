# -*- coding: utf-8 -*-
"""12/10/2026 chủ máy: "rang lưu 5 hồ sơ rang khác nhau" rồi "rang auto 5 hồ sơ rang đó, mỗi hồ sơ 1 mẻ" — trên HMI + board thật.
Mỗi mẻ: lò ảo (lo_nhiet.py, TỰ mở COM3 — KHÔNG mở cổng trong OTL Toolbox) + quay 1 ảnh/giây + rang_that.py, dựng MP4.
    python rang_5_ho_so.py <thư mục tổng> [luu|auto|ca_hai] [bắt đầu pha lưu từ hồ sơ thứ mấy, 1..5]
Pha 'luu': RANG THƯỜNG có lưu vào ô 5..9 (thợ theo 5 đường mẫu khác nhau). Pha 'auto': chọn từng ô, RANG TỰ ĐỘNG, không chạm gas."""
import json
import os
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
VIDEO = 'F:/Kho-anh/10_Video/HMI-v28-panel/261012'
SOI = 'C:/Users/truon/AppData/Local/Temp/claude/f--Project-100-OTL-06ALS---CMS---Cacao/72cfbe56-5fc0-41c2-b951-c36d7c1a3f23/scratchpad/soi_khung.py'
A = 'F:/Artisan/Thanh/'
HO_SO = [  # ô, tên, nạp, DE, FCs, gió, đường mẫu, BT xả
    dict(O=5, TEN='thu1', NAP=200, DE=155, FCS=194, GIO=43, MAU=A + '0 14_06 Roaster Scope 2024-12-07.alog', XA=216),
    dict(O=6, TEN='thu2', NAP=205, DE=150, FCS=192, GIO=45, MAU=A + '1 11_41 Roaster Scope 2026-06-26.alog', XA=214),
    dict(O=7, TEN='thu3', NAP=195, DE=152, FCS=196, GIO=40, MAU=A + '1 15_02 Roaster Scope 2026-03-13.alog', XA=222),
    dict(O=8, TEN='thu4', NAP=190, DE=150, FCS=190, GIO=48, MAU=A + "Kenya Murang's AA Top - Drip - 92AT.alog", XA=200),
    dict(O=9, TEN='thu5', NAP=210, DE=158, FCS=195, GIO=50, MAU=A + 'DE-1.alog', XA=212),
]


def mot_me(tong, ten_me, kb, buoc):
    t0 = time.strftime('%y%m%d-%H%M')
    ph = '%s/%s_%s' % (tong, ten_me, t0)
    kh = ph + '/khung'
    os.makedirs(kh, exist_ok=True)
    env = dict(os.environ, PYTHONIOENCODING='utf-8', OTL_LO_ET='1', OTL_LO_F_RONG='1.581', OTL_KB=json.dumps(kb))
    py = lambda *a, **k: subprocess.Popen([sys.executable, '-W', 'ignore'] + list(a), env=env, **k)  # noqa: E731
    lo = py(HERE + '/lo_nhiet.py', ph, '205', '210', '190', '0', stdout=open(ph + '/lo.log', 'w'), stderr=subprocess.STDOUT)
    qu = py(HERE + '/quay_1s.py', kh, '45', stdout=open(ph + '/quay.log', 'w'), stderr=subprocess.STDOUT)
    time.sleep(8)
    for b in buoc:
        py(HERE + '/rang_that.py', ph, b, stdout=open('%s/%s.log' % (ph, b), 'w'), stderr=subprocess.STDOUT).wait()
    open(kh + '/DUNG', 'w').close()
    qu.wait()
    lo.terminate()
    os.makedirs(VIDEO, exist_ok=True)
    mp4 = '%s/%s_%s_1fps.mp4' % (VIDEO, ten_me, t0)
    with open(kh + '/ds.txt', 'w', encoding='ascii') as f:
        for x in sorted(os.listdir(kh)):
            if x.endswith('.jpg'):
                f.write("file '%s/%s'\nduration 1\n" % (kh, x))
    ff = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', kh + '/ds.txt', '-vf',
                         'fps=1,format=yuv420p', '-c:v', 'libx264', mp4])
    # 14/10/2026: ffmpeg hỏng (đường dẫn tương đối) mà vẫn xoá khung = mất trắng video mẻ -> chỉ xoá khi MP4 đã có thật
    if ff.returncode == 0 and os.path.isfile(mp4) and os.path.getsize(mp4) > 0:
        for x in os.listdir(kh):                               # ảnh khung đã vào MP4 (kho ảnh) -> không giữ trong project
            if x.endswith('.jpg'):
                os.remove(os.path.join(kh, x))
    else:
        print('   LOI dung video (ffmpeg %s) - GIU khung anh o %s' % (ff.returncode, kh), flush=True)
    kq = []
    for b in buoc:
        f = '%s/%s.log' % (ph, b)
        if os.path.exists(f):
            kq += [x.strip() for x in open(f, encoding='utf-8', errors='replace') if x.startswith(('DAT', 'LOI', 'KET QUA'))]
    print('TONG KET %s: %s' % (ten_me, ' | '.join(kq)), flush=True)
    print('   video %s' % mp4, flush=True)
    time.sleep(20)


def main():
    tong = sys.argv[1]
    pha = sys.argv[2] if len(sys.argv) > 2 else 'ca_hai'
    os.makedirs(tong, exist_ok=True)
    tu = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    if pha in ('luu', 'ca_hai'):
        for kb in HO_SO[tu - 1:]:
            mot_me(tong, 'luu_o%d_%s' % (kb['O'], kb['TEN']), kb, ('ho_so', 'start'))
    if pha in ('auto', 'ca_hai'):
        for kb in HO_SO[(tu - 1 if pha == 'auto' else 0):]:
            mot_me(tong, 'auto_o%d_%s' % (kb['O'], kb['TEN']), kb, ('auto',))
    print('XONG pha %s' % pha, flush=True)


if __name__ == '__main__':
    main()
