# -*- coding: utf-8 -*-
"""08/10/2026 — R0 đầu–cuối (ACC-38): HMIApp chạy T-R0 + web 6081 bản R0 chạy thử ở cổng 6092 (Modbus -> HMIApp 127.0.0.1).
Chạm nút Khoá web trên HMI -> trong ≤ 1 s (+ nhịp macro) web báo khoa_web = true và từ chối 'Xin quyền' (423); chạm lại -> mở."""
import http.client
import json
import os
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlencode

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
NOVNC = 'F:/Project/112_Quanly/noVNC'
RA = HERE + '/kiem-H/r0d'
NUT = (683, 43)
MK = 'thu-r0-khoa-web-1'


def goi(ph, u, body=None, h=None):
    c = http.client.HTTPConnection('127.0.0.1', 6092, timeout=10)
    c.request(ph, u, body=body, headers=h or {})
    r = c.getresponse()
    return r.status, r.read(), r


def main():
    import kiem_be as KB
    C, T3 = KB.C, KB.T3
    os.makedirs(RA, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='r0d_')
    env = dict(os.environ, OTL_WEB_PORT='6092', OTL_PANEL_IP='127.0.0.1', OTL_VNC_IP='127.0.0.9',
               OTL_WEB_TK=tmp + '/tk.json', OTL_WEB_NHAT_KY=tmp + '/nk.csv', OTL_WEB_DATA=tmp + '/du-lieu')
    subprocess.run([sys.executable, NOVNC + '/bao_ve.py', 'them', 'Thu R0', 'dieu_khien'], cwd=NOVNC,
                   env=dict(env, OTL_WEB_MK=MK), check=True, stdout=subprocess.DEVNULL)
    b = KB.t_exact.dpa_build(HERE + '/nap/T-R0.dpa')
    C.STATE = T3.STATE
    C.bat(b['build'])
    web = subprocess.Popen([sys.executable, NOVNC + '/panel_web.py'], cwd=NOVNC, env=env,
                           stdout=open(tmp + '/web.log', 'w'), stderr=subprocess.STDOUT)
    kq = {}
    try:
        time.sleep(4.0)
        st, _, r = goi('POST', '/dang-nhap', urlencode({'ten': 'Thu R0', 'mk': MK}),
                       {'Content-Type': 'application/x-www-form-urlencoded', 'Origin': 'http://127.0.0.1:6092', 'Host': '127.0.0.1:6092'})
        ck = r.getheader('Set-Cookie').split(';')[0]
        h = {'Cookie': ck, 'Origin': 'http://127.0.0.1:6092', 'Host': '127.0.0.1:6092', 'Content-Type': 'application/x-www-form-urlencoded'}
        q = lambda: json.loads(goi('GET', '/api/quyen', h={'Cookie': ck})[1])['khoa_web']   # noqa: E731
        KB.man(9, 2.0)
        kq['dau'] = q()
        C.cham(*NUT, cho=0.2)
        t0, kq['khoa_sau_s'] = time.time(), None
        while time.time() - t0 < 5:
            if q():
                kq['khoa_sau_s'] = round(time.time() - t0, 2)
                break
            time.sleep(0.1)
        kq['xin_quyen_khi_khoa'] = goi('POST', '/api/quyen', 'lam=xin', h)[0]
        C.cham(*NUT, cho=0.2)
        t0, kq['mo_sau_s'] = time.time(), None
        while time.time() - t0 < 5:
            if not q():
                kq['mo_sau_s'] = round(time.time() - t0, 2)
                break
            time.sleep(0.1)
        kq['xin_quyen_khi_mo'] = goi('POST', '/api/quyen', 'lam=xin', h)[0]
    finally:
        web.terminate()
        C.tat()
    kq['nhat_ky'] = [l.strip() for l in open(tmp + '/nk.csv', encoding='utf-8-sig') if 'khoa_web' in l]
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False))


if __name__ == '__main__':
    main()
