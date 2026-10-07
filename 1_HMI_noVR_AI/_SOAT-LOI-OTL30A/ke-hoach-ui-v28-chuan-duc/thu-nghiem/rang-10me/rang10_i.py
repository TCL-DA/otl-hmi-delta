# -*- coding: utf-8 -*-
"""Đêm 08/10/2026 (việc 2, chủ máy giao): mô phỏng trọn hệ 10 mẻ liền — HMI AP4I + board ảo firmware 6e33f60 + WEB.
Dùng lại rang10.py (5 mẻ thường lưu ô 1…5 rồi 5 mẻ tự động theo hồ sơ 3, thao tác CHẠM như người) nhưng:
  * bản màn AP4I, board ảo chạy GIỜ THẬT (OTL_SIM_TOC = 1) — tự giãn đồ thị tính theo nhịp macro (giờ thật), chạy nhanh là sai;
  * web panel_web.py chạy kèm ở cổng 6092, đọc HMIApp 127.0.0.1:502, dữ liệu riêng <phiên>/web-data (không đụng dữ liệu thật);
  * kiem_panel_i.py theo ghi $942 / $945 / $946 / $614 / $616 mỗi 0,5 s.
Cuối phiên chấm: web ghi đủ 10 mẻ, mỗi mẻ đủ 5 mốc (giây tăng dần, Drop > 0); mỗi mẻ bật đồ thị có lệnh xoá ($945) — mẻ sau không
nối mẻ trước; cấp đồ thị về gốc đầu mẻ và giãn khi mẻ dài quá 90 % khung.
    python rang10_i.py            -> thu-nghiem/rang-10me/<phiên>/ (như rang10 + web-data/, panel-I/, ket-qua-i.json)"""
import csv
import glob
import json
import os
import subprocess
import sys
import time

os.environ['OTL_SIM_TOC'] = os.environ.get('OTL_SIM_TOC_I', '1')       # rang10 đọc lúc import
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import rang10 as R  # noqa: E402

R.BAN = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1007-v28-AP4I.dpa'
WEB = 'F:/Project/112_Quanly/noVNC/panel_web.py'
KIEM = R.AP4 + '/kiem_panel_i.py'
CONG = 6092


def _bat_dau_phien(phien):
    from datetime import datetime
    return datetime.strptime(os.path.basename(phien), '%y%m%d-%H%M').timestamp()


def cham_diem(phien):
    kq = []

    def kiem(t, d, ct=''):
        kq.append({'muc': t, 'dat': bool(d), 'ct': str(ct)[:400]})
        print('%s %s %s' % ('DAT' if d else 'LOI', t, ct), flush=True)
    ds, bo = [], 0
    bat_dau = _bat_dau_phien(phien)
    for f in sorted(glob.glob(phien + '/web-data/*/me.json')):
        m = json.load(open(f, encoding='utf-8'))
        # chỉ mẻ web ghi TRỰC TIẾP trong phiên này: HMIApp giữ "thẻ nhớ" EM của các phiên mô phỏng cũ -> web kéo về cả mẻ cũ
        if m.get('nguon', 'web') == 'web' and m.get('bat_dau', 0) >= bat_dau:
            ds.append(m)
        else:
            bo += 1
    kiem('web ghi đủ 10 mẻ trực tiếp (bỏ %d mẻ cũ kéo từ thẻ nhớ giả lập)' % bo, len(ds) == 10, [m['ten'] for m in ds])
    for m in ds:
        tt = m.get('tom_tat') or {}
        giay = [(tt.get(k) or {}).get('t') for k in ('Charge', 'TP', 'DE', 'FCs', 'Drop')]
        du = all(g is not None for g in giay) and giay == sorted(giay) and giay[-1] > 0
        kiem('mẻ %s: đủ 5 mốc, giây tăng dần, Drop > 0' % m['ten'], du, giay)
    log = sorted(glob.glob(phien + '/panel-I/*.csv'))
    if not log:
        kiem('có nhật ký panel', False)
        return kq
    r = list(csv.DictReader(open(log[-1], encoding='utf-8-sig')))
    bat = [i for i in range(1, len(r)) if r[i]['co_do_thi'] == '1' and r[i - 1]['co_do_thi'] != '1']
    xoa = [i for i in range(1, len(r)) if r[i]['xoa_do_thi'] == '1' and r[i - 1]['xoa_do_thi'] != '1']
    kiem('mỗi lần bật đồ thị có lệnh xoá đi trước (mẻ sau không nối mẻ trước)',
         len(bat) >= 10 and all(any(0 <= b - x <= 60 for x in xoa) for b in bat), {'bat': len(bat), 'xoa': len(xoa)})
    cap = [(r[i]['gio'], r[i]['cap_ap']) for i in range(1, len(r)) if r[i]['cap_ap'] != r[i - 1]['cap_ap']]
    kiem('cấp đồ thị đổi theo mẻ (về gốc rồi giãn) — %d lần đổi' % len(cap), len(cap) >= 10, cap[:30])
    return kq


def main():
    phien = R.PHIEN
    os.makedirs(phien + '/web-data', exist_ok=True)
    env = dict(os.environ, OTL_WEB_PORT=str(CONG), OTL_PANEL_IP='127.0.0.1', OTL_WEB_DATA=phien + '/web-data',
               PYTHONIOENCODING='utf-8')
    web = subprocess.Popen([sys.executable, WEB], cwd=os.path.dirname(WEB), env=env,
                           stdout=open(phien + '/web.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)
    theo = subprocess.Popen([sys.executable, KIEM, 'theo', str(6 * 3600)], cwd=phien, env=dict(env),
                            stdout=open(phien + '/panel-I.log', 'w', encoding='utf-8'), stderr=subprocess.STDOUT)
    os.environ['OTL_PANEL_IP'] = '127.0.0.1'
    # rang10 đặt giới hạn chờ cho tốc độ x4 (vd "máy tự nạp" 900 s) -> ở giờ thật phải nhân 4 / TOC, nếu không mẻ 1
    # hết giờ trước khi nạp (lượt 261008-0032: BT mới 155 °C sau 12 phút). "làm nguội" rang10 đã chia TOC sẵn -> giữ.
    cho_goc, he = R.cho, max(1.0, 4.0 / R.TOC)

    def cho_theo_toc(dk, giay, ten, nhip=2.0):
        return cho_goc(dk, giay if ten == 'làm nguội' else giay * he, ten, nhip)
    R.cho = cho_theo_toc
    try:
        sys.argv = [sys.argv[0], 'het']
        R.main()
    finally:
        theo.terminate()
        time.sleep(1)
        web.terminate()
    import shutil
    for p in glob.glob(R.AP4 + '/panel-I/*.csv'):                      # kiem_panel_i ghi theo thư mục của nó
        if os.path.getmtime(p) >= os.path.getmtime(phien + '/web.log') - 5:
            os.makedirs(phien + '/panel-I', exist_ok=True)
            shutil.move(p, phien + '/panel-I/' + os.path.basename(p))
    kq = cham_diem(phien)
    json.dump(kq, open(phien + '/ket-qua-i.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KET QUA rang10_i: %d/%d dat · %s' % (sum(x['dat'] for x in kq), len(kq), phien))


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'cham':                   # chấm lại một phiên đã chạy: python rang10_i.py cham <thư mục>
        kq = cham_diem(sys.argv[2].rstrip('/').rstrip(os.sep))
        json.dump(kq, open(sys.argv[2] + '/ket-qua-i.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('KET QUA cham lai: %d/%d dat' % (sum(x['dat'] for x in kq), len(kq)))
    else:
        main()
