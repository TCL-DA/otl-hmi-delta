# -*- coding: utf-8 -*-
"""09/10/2026 — đầu-cuối: bộ mô phỏng HMI (tài khoản PIN) + web thử cổng 6092 trỏ vào nó -> web tự ghi đăng nhập / đăng xuất
theo $619, hiện ở /api/su-kien và trong Excel /bao-cao/tai-khoan.xlsx.
    python thu_web_nhat_ky_emu.py <build> <thư mục ra>"""
import http.client
import io
import json
import os
import subprocess
import sys
import time

import openpyxl

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_emu as E  # noqa: E402

BUILD, RA = sys.argv[1], os.path.abspath(sys.argv[2])
NOVNC = 'F:/Project/112_Quanly/noVNC'
os.makedirs(RA + '/web', exist_ok=True)
KQ = []


def kiem(ten, dat, ct=''):
    KQ.append(bool(dat))
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def goi(u):
    c = http.client.HTTPConnection('127.0.0.1', 6092, timeout=20)
    c.request('GET', u)
    r = c.getresponse()
    return r.status, r.read()


def nhap(pin):
    E.emu_write('$955', [pin])
    time.sleep(5)


E.emu_start(build=BUILD, state='_thu_tai_khoan', fresh_state=True, m_profile=True)
time.sleep(22)
env = dict(os.environ, OTL_WEB_PORT='6092', OTL_PANEL_IP='127.0.0.1', OTL_WEB_TK=RA + '/web/tk.json', OTL_WEB_NHAT_KY=RA + '/web/nk.csv',
           OTL_WEB_DATA=RA + '/web/du-lieu', PYTHONIOENCODING='utf-8')
os.makedirs(RA + '/web/du-lieu', exist_ok=True)
web = subprocess.Popen([sys.executable, NOVNC + '/panel_web.py'], cwd=NOVNC, env=env, stdout=open(RA + '/web/web.log', 'w'),
                       stderr=subprocess.STDOUT)
try:
    for _ in range(60):
        try:
            goi('/api/cai-dat')
            break
        except OSError:
            time.sleep(0.5)
    time.sleep(3)
    nhap(1111)                                   # công nhân người 2 đăng nhập
    E.emu_write('$958', [1])                     # đăng xuất
    time.sleep(5)
    nhap(2026)                                   # chủ xưởng người 1
    E.emu_write('$958', [1])
    time.sleep(5)
    st, b = goi('/api/su-kien?loai=thao_tac&n=50')
    ds = json.loads(b) if st == 200 else []
    ma = [e['ma'] for e in ds][::-1]
    kiem('W1 web ghi đủ 4 sự kiện theo $619: vào 2, ra 2, vào 1, ra 1', ma == [9018, 9034, 9017, 9033], ma)
    kiem('W2 câu chữ rõ người', [e['noi_dung'] for e in ds][::-1][:2] == ['Người 2: đăng nhập', 'Người 2: đăng xuất'],
         [e['noi_dung'] for e in ds][::-1])
    st, b = goi('/bao-cao/tai-khoan.xlsx')
    open(RA + '/OTL30A_tai-khoan.xlsx', 'wb').write(b)
    wb = openpyxl.load_workbook(io.BytesIO(b)) if st == 200 else None
    kiem('W3 tải được Excel tài khoản (3 trang)', bool(wb) and wb.sheetnames == ['Tổng theo người', 'Nhật ký tài khoản', 'Mẻ theo người'],
         st)
    if wb:
        ws = wb['Tổng theo người']
        hang = {ws.cell(r, 1).value: (ws.cell(r, 2).value, ws.cell(r, 3).value) for r in range(11, 14) if ws.cell(r, 1).value}
        kiem('W4 Excel đếm đúng: người 1 và người 2 mỗi người 1 lần vào, 1 lần ra', hang.get('Người 1') == (1, 1)
             and hang.get('Người 2') == (1, 1), hang)
finally:
    web.terminate()
    E.emu_stop()
    print('KET QUA web nhat ky: %d/%d dat' % (sum(KQ), len(KQ)), flush=True)
