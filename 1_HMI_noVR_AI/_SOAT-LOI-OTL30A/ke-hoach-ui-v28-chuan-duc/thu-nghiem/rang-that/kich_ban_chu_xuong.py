# -*- coding: utf-8 -*-
"""09/10/2026 — chủ máy: "bạn trong vai chủ xưởng ... rang ra 3 hồ sơ mẫu ở ô 2, 15, 22, mỗi hồ sơ khác nhau ... thoát acc master,
để màn đăng nhập, công nhân đăng nhập cấp thấp, rang AUTO ô 2, 15, 22 mỗi ô 1 lần".
Chủ máy chọn "chạy kịch bản thử trước" trên bản hiện tại -> ghi rõ ĐẠT / CHƯA CÓ để làm gói VH.
    python kich_ban_chu_xuong.py <thư mục> [chu|cong_nhan|het]
Mỗi mẻ: lò ảo + quay 1 s/khung + rang_that.py (ho_so+start = chủ xưởng Manual; auto = công nhân) -> MP4 -> soi khung."""
import json
import os
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SCR = 'C:/Users/truon/AppData/Local/Temp/claude/f--Project-100-OTL-06ALS---CMS---Cacao/72cfbe56-5fc0-41c2-b951-c36d7c1a3f23/scratchpad'
VIDEO = 'F:/Kho-anh/10_Video/HMI-v28-panel/261009'
A = 'F:/Artisan/Thanh/'
HO_SO = [
    dict(O=2, TEN='nhe1141', NAP=205, DE=155, FCS=194, GIO=43, XA=217, MAU=A + '1 11_41 Roaster Scope 2026-06-26.alog'),
    dict(O=15, TEN='vua1406', NAP=200, DE=155, FCS=194, GIO=43, XA=218, MAU=A + '0 14_06 Roaster Scope 2024-12-07.alog'),
]
# 09/10 19:25 chủ máy: "bỏ ô 22", "ko cần rang mẻ 3" -> chỉ ô 2 + ô 15
# dict(O=22, TEN='dam1502', NAP=210, DE=154, FCS=195, GIO=43, XA=225, MAU=A + '1 15_02 Roaster Scope 2026-03-13.alog'),
TONG = sys.argv[1]
PHAN = sys.argv[2] if len(sys.argv) > 2 else 'het'


def py(env, *a, **k):
    return subprocess.Popen([sys.executable, '-W', 'ignore'] + list(a), env=env, **k)


def me(vai, kb, buoc_ds):
    t0 = time.strftime('%y%m%d-%H%M')
    ten = '%s_o%02d_%s' % (vai, kb['O'], t0)
    ph = '%s/%s' % (TONG, ten)
    os.makedirs(ph, exist_ok=True)
    kh = '%s/khung_%s' % (SCR, ten)
    os.makedirs(kh, exist_ok=True)
    env = dict(os.environ, PYTHONIOENCODING='utf-8', OTL_LO_ET='1', OTL_LO_F_RONG='1.581', OTL_KB=json.dumps(kb))
    print('%s o %d (%s): bat dau %s' % (vai, kb['O'], kb['TEN'], t0), flush=True)
    lo = py(env, HERE + '/lo_nhiet.py', ph, '205', '210', '190', '0', stdout=open(ph + '/lo.log', 'w'), stderr=subprocess.STDOUT)
    qu = py(env, HERE + '/quay_1s.py', kh, '45', stdout=open(ph + '/quay.log', 'w'), stderr=subprocess.STDOUT)
    time.sleep(8)
    for buoc in buoc_ds:
        py(env, HERE + '/rang_that.py', ph, buoc, stdout=open('%s/%s.log' % (ph, buoc), 'w'), stderr=subprocess.STDOUT).wait()
    open(kh + '/DUNG', 'w').close()
    qu.wait()
    lo.terminate()
    time.sleep(1)
    mp4 = '%s/%s_1fps.mp4' % (VIDEO, ten)
    ds = kh + '/ds.txt'
    with open(ds, 'w', encoding='ascii') as f:
        for x in sorted(os.listdir(kh)):
            if x.endswith('.jpg'):
                f.write("file '%s/%s'\nduration 1\n" % (kh, x))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', ds, '-vf', 'fps=1,format=yuv420p',
                    '-c:v', 'libx264', mp4])
    with open(ph + '/soi.txt', 'w', encoding='utf-8') as f:
        subprocess.run([sys.executable, SCR + '/soi_khung.py', kh, ph + '/soi'], stdout=f, env=env)
    kq = []
    for buoc in buoc_ds:
        p = '%s/%s.log' % (ph, buoc)
        kq += [x.strip() for x in open(p, encoding='utf-8', errors='replace') if x.startswith(('DAT', 'LOI'))]
    print('TONG KET %s o %d: %s' % (vai, kb['O'], ' | '.join(kq)), flush=True)
    print('   video %s · %s' % (mp4, ph), flush=True)
    time.sleep(5)


if PHAN in ('het', 'chu'):
    for kb in HO_SO:
        me('chu', kb, ('ho_so', 'start'))
if PHAN in ('het', 'cong_nhan'):
    for kb in HO_SO:
        me('cn', kb, ('auto',))
print('XONG kich ban %s' % PHAN, flush=True)
