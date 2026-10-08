# -*- coding: utf-8 -*-
"""08/10/2026 tối — lập chiến lược gas TRƯỚC mẻ (skill rang-ca-phe: chỉnh sớm, ít lần, không đuổi theo tín hiệu trễ).
Hồ sơ mẫu: F:/Artisan/Thanh/0 14_06 Roaster Scope 2024-12-07.alog (mẻ của chủ máy: nạp 171,5 · DE 6:41 155 · FCs 10:33 194 ·
xả 14:06 218 °C, chủ máy đổi gas ~12 lần, bước 0,5 nấc). Mô hình = máy ảo 30 kg (tools/fw_sim/fit_plant2.py, bếp premix).
Tìm lịch gas đặt ($M36, bội số 5 %, DAC = đặt × 80 %) đổi tối đa mỗi 60 s, ±5…10 % mỗi lần, sao cho BT mô hình bám BT mẫu.
    python lap_lich_gas.py -> lich_gas.json"""
import ast, json, os, sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/100_OTL_06ALS - CMS - Cacao/tools/fw_sim')
import fit_plant2 as F  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MAU = r'F:/Artisan/Thanh/0 14_06 Roaster Scope 2024-12-07.alog'
HS = json.load(open(r'C:/Users/truon/AppData/Local/Temp/claude/f--Project-100-OTL-06ALS---CMS---Cacao/39ac4d28-fe3e-40db-9100-8d1e7d9e663d/scratchpad/fit_premix4.json'))
P = [HS[n] for n in F.NAMES]
GIO = 43.0
TRAN = 1.0                                   # premix: mô hình nhận LỆNH gas % (= công suất bếp), HMI ép $M28 ≤ 50 %


def mau():
    p = ast.literal_eval(open(MAU, encoding='utf-8', errors='replace').read())
    tx, bt, et, ti = p['timex'], p['temp2'], p['temp1'], p['timeindex']
    t0 = tx[ti[0]]
    t = np.array(tx[ti[0]:ti[6] + 1]) - t0
    g = np.arange(0, int(t[-1]) + 1)
    return np.interp(g, t, bt[ti[0]:ti[6] + 1]), np.interp(g, t, et[ti[0]:ti[6] + 1])


def trang_thai_nap(nap):
    """Trạng thái máy lúc nạp — đúng trình tự đo trên máy ảo (fit_plant2.truoc_nap): Preheat lệnh 40 % 15 phút, START chờ nguội
    về nạp − 20, mồi 40 s, gas mồi lệnh 40 % tới nạp − 3."""
    st = (F.AMB, F.AMB, F.AMB, F.AMB)
    for _ in range(900):
        st = F.step(P, st, 20.0, 40.0, False)
    for _ in range(1800):
        st = F.step(P, st, GIO, -1.0, False)
        if st[3] <= nap - 20:
            break
    for _ in range(40):
        st = F.step(P, st, GIO, -1.0, False)
    for _ in range(900):
        st = F.step(P, st, GIO, 40.0, False)
        if st[3] >= nap - 3:
            break
    return (st[0], st[1], F.AMB, st[3])


def chay(st, dat, giay):
    bt = []
    for _ in range(giay):
        st = F.step(P, st, GIO, dat * TRAN, True)
        bt.append(st[3])
    return st, np.array(bt)


def lap(bt_m, nap):
    T = len(bt_m) - 1
    st = trang_thai_nap(nap)
    dat, lich, bt_mh = 40, [], []
    t = 0
    while t < T:
        buoc = 60
        if not lich or t >= 60:
            best = None
            for d in sorted({max(0, min(100, dat + k)) for k in (-10, -5, 0, 5, 10)}):
                _, b = chay(st, d, min(150, T - t))
                ref = bt_m[t + 1:t + 1 + len(b)]
                loi = float(np.sum((b[:len(ref)] - ref) ** 2)) + (0 if d == dat else 40.0)   # đổi gas có "giá" -> ít lần đổi
                if best is None or loi < best[0]:
                    best = (loi, d)
            if best[1] != dat or not lich:
                lich.append((t, best[1]))
            dat = best[1]
        st, b = chay(st, dat, min(buoc, T - t))
        bt_mh += list(b)
        t += len(b)
    bt_mh = np.array(bt_mh)
    e = bt_mh - bt_m[1:len(bt_mh) + 1]
    return lich, bt_mh, e


def main():
    bt_m, et_m = mau()
    kq = []
    for nap in range(170, 215, 5):
        lich, bt_mh, e = lap(bt_m, nap)
        sau_tp = e[90:]
        kq.append((float(np.sqrt(np.mean(sau_tp ** 2))), nap, lich, bt_mh, e))
        print('  nap %d: RMS sau TP %.1f, max %.1f, %d lan doi gas' % (nap, kq[-1][0], float(np.max(np.abs(sau_tp))), len(lich) - 1))
    _, nap, lich, bt_mh, e = min(kq, key=lambda x: x[0])
    print('CHON nhiet nap %d C' % nap)
    print('lich gas dat ($M36): %d lan doi' % (len(lich) - 1))
    for t_, d in lich:
        print('  %2d:%02d  gas %d %%' % (t_ // 60, t_ % 60, d))
    for x in (60, 120, 240, 401, 633, 846):
        if x < len(bt_mh):
            print('  t=%3d  BT mau %.1f  mo hinh %.1f' % (x, bt_m[x], bt_mh[x - 1]))
    print('lech BT: RMS %.1f, max %.1f' % (float(np.sqrt(np.mean(e ** 2))), float(np.max(np.abs(e)))))
    json.dump({'mau': MAU, 'nap': nap, 'lich': lich, 'bt_mau': [round(float(x), 1) for x in bt_m], 'et_mau': [round(float(x), 1) for x in et_m]},
              open(os.path.join(HERE, 'lich_gas.json'), 'w', encoding='utf-8'), ensure_ascii=False)


if __name__ == '__main__':
    main()
