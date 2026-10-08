# -*- coding: utf-8 -*-
"""08/10/2026 tối — chủ máy: "tôi thấy nút charge không tự bật, không có xanh lên". Đo: firmware tự nạp có ghi W40007 = 1 không,
HMI có vẽ đèn nút Charge (dock[1]) xanh không, giữ bao lâu, relay nạp + hạt vào lồng khi nào.
Chạy: bật máy nguội (mô hình nhiệt mới), START rang thường, tua ×8 tới khi BT còn cách nhiệt nạp 12 °C rồi về ×1,
đọc mỗi 0,25 s + chụp mỗi 1 s từ 5 s trước khi nạp tới 25 s sau.
    python thu_charge.py"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, os.path.dirname(HERE) + '/AP4')
sys.path.insert(0, HERE)
os.environ['OTL_SIM_TOC'] = '1'
import kiem_be as KB  # noqa: E402
import rang_colombia as RC  # noqa: E402
from PIL import Image  # noqa: E402

C, L = KB.C, KB.L
PHIEN = HERE + '/' + time.strftime('%y%m%d-%H%M') + '_charge'
RC.PHIEN = PHIEN
NUT = L['dock'][1]                     # nút Charge
DEN = (NUT[2] - 18, NUT[1] + 16)       # tâm chấm đèn góc phải trên (o_lenh: _cham(w - 18, y_icon + 12))


def mau_den(p):
    im = Image.open(p).convert('RGB')
    vung = [im.getpixel((DEN[0] + dx, DEN[1] + dy)) for dx in range(-3, 4) for dy in range(-3, 4)]
    xanh = sum(1 for r, g, b in vung if g > 100 and g > r + 40 and g > b + 20)
    return xanh, vung[24]


def main():
    os.makedirs(PHIEN, exist_ok=True)
    b = KB.t_exact.dpa_build(os.path.dirname(HERE) + '/AP4/nap/T-R0-ZOOM-TCP.dpa')
    C.STATE = '_thu_charge'
    C.bat(b['build'], firmware=True, m_profile=True)
    nhat = []
    try:
        time.sleep(6)
        RC.ve_man2()
        C.ghi('$M23', 1800)                      # nhiệt nạp 180,0 °C (máy ảo mới bật: $M23 mặc định không chắc)
        nap = C.doc('$M23')[0] / 10.0
        RC.su_kien('nhiệt nạp $M23 = %.1f, dung sai $M12 = %s' % (nap, C.doc('$M12')[0]))
        RC.cham(L['start'], 2.5)
        if RC.doc('W40001') != 1:
            RC.cham(L['hop.dong-y'], 2.5)
        RC.su_kien('START: W40001 = %s, tua ×8: %s' % (RC.doc('W40001'), RC.sim('set toc 8')))
        t0 = time.time()
        while time.time() - t0 < 600:
            s = RC.sim()
            if (s.get('bt') or 0) >= nap - 12:
                break
            time.sleep(0.5)
        RC.su_kien('BT %.1f — về ×1: %s' % (RC.sim().get('bt'), RC.sim('set toc 1')))
        t_nap, chup_den = None, 0
        t1 = time.time()
        while time.time() - t1 < 240:
            s = RC.sim()
            w7 = C.doc('W40007')[0]
            r = {'t': round(time.time() - t1, 2), 'bt': s.get('bt'), 'W40007': w7, 'rl_charge': (s.get('rl') or {}).get('charge'),
                 'beans': s.get('beans_kg'), 'W40041': C.doc('W40041')[0]}
            if t_nap is None and (w7 == 1 or r['rl_charge'] or (r['beans'] or 0) > 1):
                t_nap = time.time()
                RC.su_kien('NẠP: %s' % r)
            if t_nap is not None and time.time() - chup_den >= 1.0:
                chup_den = time.time()
                p = '%s/den_%05.1fs.png' % (PHIEN, time.time() - t_nap)
                C.M.emu_shot(p)
                r['den_xanh'], r['mau_tam'] = mau_den(p)
            nhat.append(r)
            if t_nap is not None and time.time() - t_nap > 25:
                break
            time.sleep(0.25)
    finally:
        C.tat()
        json.dump(nhat, open(PHIEN + '/nhat.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    bat = [r for r in nhat if r['W40007'] == 1]
    xanh = [r for r in nhat if r.get('den_xanh', 0) > 10]
    print('W40007 = 1 trong %d lần đọc (%.1f s); ảnh đèn xanh: %d / %d' % (
        len(bat), (bat[-1]['t'] - bat[0]['t']) if bat else 0, len(xanh), sum(1 for r in nhat if 'den_xanh' in r)))
    for r in nhat:
        if 'den_xanh' in r:
            print('  ', r)


if __name__ == '__main__':
    main()
