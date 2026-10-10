# -*- coding: utf-8 -*-
"""09/10/2026 — chủ máy: "check thật kỹ 100% tính năng tài khoản", "test thật trên màn hình kìa".
Bàn thử: panel DOP-110WS thật + board thật, máy RẢNH (không mẻ). Không đụng web 6081 đang dùng: chạy web thử cổng 6092 trỏ PANEL THẬT
(Modbus TCP + VNC thật) với tài khoản tạm (thư mục <phiên>/web). Mỗi bước chụp màn panel làm bằng chứng.
  A. HMI: nút có cấp bảo mật (Configuration 1:34 cấp 2, Delete profile 6:144 cấp 2) — có hộp đăng nhập không, có vào được không
  B. Web thật: chưa đăng nhập / chỉ xem bấm panel bị lọc / điều khiển bấm được / Khoá web tại máy -> web chỉ xem / mở khoá
    python kiem_tk_panel.py <phiên>"""
import http.client
import json
import os
import subprocess
import sys
import time
from urllib.parse import urlencode

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
NOVNC = 'F:/Project/112_Quanly/noVNC'
sys.path.insert(0, NOVNC + '/kiem')
sys.path.insert(0, NOVNC)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4')
import warnings  # noqa: E402
warnings.filterwarnings('ignore')
from panel_mk import MK as VNC_MK  # noqa: E402
from vncdotool import api  # noqa: E402

IP, CONG = '169.254.116.153', 6092
PHIEN = sys.argv[1]
os.makedirs(PHIEN + '/web', exist_ok=True)
MK = 'Kiem-tai-khoan-0910'
KQ = []
NAV_SETTINGS, NAV_PROFILES, NAV_ALARMS = (51, 557), (151, 557), (251, 557)
VE = (51, 43)
CONFIG, KHOA_WEB = (666, 43), (563, 43)
DEL_PROFILE = (873, 448)


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:300]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % ct) if ct != '' else ''), flush=True)


_v = {'c': None}


def vnc():
    if _v['c'] is None:
        _v['c'] = api.connect('%s::5900' % IP, password=VNC_MK)
    return _v['c']


def cham(xy, cho=1.5):
    c = vnc()
    c.mouseMove(*xy)
    c.mousePress(1)
    time.sleep(cho)


def chup(ten):
    p = '%s/%s_%s.png' % (PHIEN, time.strftime('%H%M%S'), ten)
    vnc().captureScreen(p)
    return np.asarray(Image.open(p).convert('L')).astype(int), p


def khac(a, b):
    return float((abs(a - b) > 24).mean() * 100)


def goi(ph, u, body=None, h=None):
    c = http.client.HTTPConnection('127.0.0.1', CONG, timeout=10)
    c.request(ph, u, body=body, headers=h or {})
    r = c.getresponse()
    return r.status, r.read(), r


GOC = {'Origin': 'http://127.0.0.1:%d' % CONG, 'Host': '127.0.0.1:%d' % CONG, 'Content-Type': 'application/x-www-form-urlencoded'}


def dang_nhap(ten):
    st, _, r = goi('POST', '/dang-nhap', urlencode({'ten': ten, 'mk': MK}), GOC)
    return r.getheader('Set-Cookie').split(';')[0] if st == 303 else None


def phan_a():
    print('== A. HMI: nút có cấp bảo mật', flush=True)
    cham(VE, 2.0)
    cham(NAV_SETTINGS, 2.5)
    a, p = chup('a1_settings')
    cham(CONFIG, 2.5)
    b, p2 = chup('a2_cham-configuration-cap2')
    d = khac(a, b)
    kiem('A1 chạm Configuration (cấp 2) khi CHƯA đăng nhập: không vào, có hộp đăng nhập', False if d > 30 else None,
         'màn đổi %.0f %% (%s)' % (d, os.path.basename(p2)))
    if d > 30:                       # vào được màn cấu hình không cần đăng nhập -> quay ra
        KQ[-1].update(dat=False, ct=KQ[-1]['ct'] + ' -> VÀO ĐƯỢC không cần đăng nhập')
    else:
        KQ[-1].update(dat=False, ct=KQ[-1]['ct'] + ' -> không vào, KHÔNG có hộp đăng nhập (không cách nào đăng nhập)')
    # A2 Delete profile (cấp 2) KHÔNG chạm thử: nếu mở được, hộp xác nhận xoá ngay hồ sơ ô đang chọn (ô 2 vừa rang). Cùng cấp với A1.
    cham(VE, 2.0)


def phan_b():
    print('== B. Web thật (cổng %d trỏ panel thật)' % CONG, flush=True)
    import test_r0_tai_khoan as T
    env = dict(os.environ, OTL_WEB_PORT=str(CONG), OTL_PANEL_IP=IP, OTL_VNC_MK=VNC_MK, OTL_WEB_TK=PHIEN + '/web/tk.json',
               OTL_WEB_NHAT_KY=PHIEN + '/web/nk.csv', OTL_WEB_DATA=PHIEN + '/web/du-lieu', PYTHONIOENCODING='utf-8')
    for ten, vt in (('Chu xuong', 'dieu_khien'), ('Cong nhan', 'chi_xem')):
        subprocess.run([sys.executable, NOVNC + '/bao_ve.py', 'them', ten, vt], cwd=NOVNC, env=dict(env, OTL_WEB_MK=MK), check=True,
                       stdout=subprocess.DEVNULL)
    web = subprocess.Popen([sys.executable, NOVNC + '/panel_web.py'], cwd=NOVNC, env=env, stdout=open(PHIEN + '/web/web.log', 'w'),
                           stderr=subprocess.STDOUT)
    try:
        for _ in range(60):
            try:
                goi('GET', '/dang-nhap')
                break
            except OSError:
                time.sleep(0.5)
        kiem('B1 chưa đăng nhập: / chuyển trang đăng nhập, API 401',
             goi('GET', '/')[0] == 303 and goi('GET', '/api/song')[0] == 401 and goi('GET', '/vnc')[0] == 401)
        cc, cx = dang_nhap('Chu xuong'), dang_nhap('Cong nhan')
        kiem('B2 đăng nhập 2 tài khoản (điều khiển + chỉ xem)', bool(cc and cx))
        time.sleep(3)
        s = json.loads(goi('GET', '/api/song', h={'Cookie': cx})[1] or b'{}')
        kiem('B3 chỉ xem vẫn thấy số liệu sống của panel thật', bool(s), str(s)[:160])
        cham(VE, 2.0)
        a, _ = chup('b1_truoc-cong-nhan-bam')
        x = T.WsKhach(CONG, cx).vao()
        x.bam(*NAV_ALARMS)
        time.sleep(2.0)
        x.dong()
        b, p = chup('b2_cong-nhan-bam-alarms-qua-web')
        kiem('B4 tài khoản CHỈ XEM bấm Alarms qua web -> panel KHÔNG đổi', khac(a, b) < 8, '%.1f %% (%s)' % (khac(a, b), os.path.basename(p)))
        kiem('B5 chỉ xem xin quyền -> 403', goi('POST', '/api/quyen', 'lam=xin', dict(GOC, Cookie=cx))[0] == 403)
        k = T.WsKhach(CONG, cc).vao()
        k.bam(*NAV_ALARMS)
        time.sleep(2.5)
        b2, p = chup('b3_chu-xuong-bam-alarms-qua-web')
        kiem('B6 tài khoản ĐIỀU KHIỂN bấm Alarms qua web -> panel sang màn Alarms', khac(a, b2) > 8,
             '%.1f %% (%s)' % (khac(a, b2), os.path.basename(p)))
        k.bam(*VE)
        time.sleep(2.0)
        k.dong()
        goi('POST', '/api/quyen', 'lam=tra', dict(GOC, Cookie=cc))
        # Khoá web tại máy (người đứng panel bấm)
        cham(NAV_SETTINGS, 2.5)
        cham(KHOA_WEB, 2.0)
        chup('b4_bam-khoa-web-tai-may')
        time.sleep(1.5)
        q = json.loads(goi('GET', '/api/quyen', h={'Cookie': cc})[1])
        kiem('B7 bấm Khoá web tại máy -> web thấy khoa_web = true trong ≤ 1,5 s', q.get('khoa_web') is True, q)
        kiem('B8 khoá web: tài khoản điều khiển xin quyền -> 423', goi('POST', '/api/quyen', 'lam=xin', dict(GOC, Cookie=cc))[0] == 423)
        cham(VE, 2.0)
        a, _ = chup('b5_truoc-bam-khi-khoa')
        k = T.WsKhach(CONG, cc).vao()
        k.bam(*NAV_ALARMS)
        time.sleep(2.0)
        k.dong()
        b, p = chup('b6_chu-xuong-bam-khi-khoa-web')
        kiem('B9 khoá web: tài khoản điều khiển bấm qua web -> panel KHÔNG đổi', khac(a, b) < 8, '%.1f %% (%s)' % (khac(a, b), os.path.basename(p)))
        cham(NAV_SETTINGS, 2.5)
        cham(KHOA_WEB, 2.0)
        chup('b7_mo-khoa-web-tai-may')
        time.sleep(1.5)
        q = json.loads(goi('GET', '/api/quyen', h={'Cookie': cc})[1])
        kiem('B10 mở khoá tại máy -> web điều khiển lại được', q.get('khoa_web') is False and
             goi('POST', '/api/quyen', 'lam=xin', dict(GOC, Cookie=cc))[0] == 200, q)
        goi('POST', '/api/quyen', 'lam=tra', dict(GOC, Cookie=cc))
        cham(VE, 2.0)
        goi('POST', '/dang-xuat', '', dict(GOC, Cookie=cc))
        kiem('B11 đăng xuất -> cookie cũ 401', goi('GET', '/api/song', h={'Cookie': cc})[0] == 401)
        nk = open(PHIEN + '/web/nk.csv', encoding='utf-8-sig').read()
        kiem('B12 nhật ký web có đăng nhập / mở panel / khoá web / mở khoá / đăng xuất',
             all(s_ in nk for s_ in ('dang_nhap,', 'mo_panel,', 'khoa_web,', 'mo_khoa_web,', 'dang_xuat,')), nk[-400:])
    finally:
        web.terminate()


def main():
    try:
        if 'b' not in sys.argv[2:]:
            phan_a()
        phan_b()
    finally:
        json.dump(KQ, open(PHIEN + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('KET QUA kiem_tk_panel: %d/%d dat' % (sum(1 for x in KQ if x['dat']), len(KQ)), flush=True)


if __name__ == '__main__':
    main()
