# -*- coding: utf-8 -*-
"""07/10/2026 tối (L49, chủ máy ở nhà: "test thử trên web xem"): thử web (panel_web.py) với HMIApp thay panel thật.
HMIApp chạy bản .dpa (mặc định AP4I) — có máy chủ Modbus TCP 502 trên 127.0.0.1 như panel; script này đóng vai firmware: ghi các
word {Link2} W400xx theo ĐÚNG mẻ Artisan (thời gian thực), macro đồng hồ HMI chép sang $600…$626, web đọc như ở xưởng.
  W40060 lửa · 61 BT×10 · 62 ET×10 · 63 RoR BT×100 · 64 RoR ET×100 · 65 gió · 66 trống · 67 gas · 68 phút · 69 giây
  W40044/45 max RoR TP->FCs + giây từ TP · W40046 BT mốc · 47 RoR mốc · 49 giây mốc · 48 mã mốc 1..5 (ghi sau cùng, giữ 15 s)
  W40058 cờ ghi đồ thị (bật trước nạp, tắt sau Drop 16,5 s — trendStopLater) · W40054 lệnh xoá (bật ở STP_DATA)
Không có firmware thật: gas / gió / trống là hằng số; không có mã trạng thái W40041.
    python phat_lai_me_web.py [ban.dpa] [--alog f] [--nhanh 1]    # chụp màn 2 vào kiem-H/web/"""
import ast
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import kiem_be as KB  # noqa: E402

ALOG = 'F:/Artisan/Thanh/1 11_41 Roaster Scope 2026-06-26.alog'
RA = HERE + '/kiem-H/web'
TRUOC_NAP = 60                 # giây phát trước CHARGE (đồ thị bật sớm khi BT ≥ nạp − 30)
GIU_MOC = 15                   # MARK_HOLD_MS firmware 6e33f60
TAT_TRE = 16.5                 # trendStopLater = MARK_HOLD_MS + 1,5 s
GAS, GIO, TRONG = 55, 40, 50


def _arg(ten, mac_dinh):
    return sys.argv[sys.argv.index(ten) + 1] if ten in sys.argv else mac_dinh


def nap_alog(f):
    d = ast.literal_eval(open(f, encoding='utf-8', errors='replace').read())
    tx, et, bt, ti = d['timex'], d['temp1'], d['temp2'], d['timeindex']
    t0 = tx[ti[0]]
    return [(t - t0, b, e) for t, b, e in zip(tx, bt, et)], {k: tx[ti[i]] - t0 for k, i in (('DE', 1), ('FCs', 2), ('Drop', 6))
                                                            if ti[i] > 0}


def noi_suy(ds, t):
    for (ta, ba, ea), (tb, bb, eb) in zip(ds, ds[1:]):
        if ta <= t <= tb:
            r = (t - ta) / (tb - ta) if tb > ta else 0
            return ba + r * (bb - ba), ea + r * (eb - ea)
    return ds[-1][1], ds[-1][2]


def ror(ds, t, cot):
    a, b = noi_suy(ds, t - 30), noi_suy(ds, t)
    return (b[cot] - a[cot]) * 2.0               # °C / phút trên 30 s


def main():
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    ban = next((a for a in sys.argv[1:] if a.endswith('.dpa')), None)
    if not ban:
        import ui_g4b as G4B
        ban = G4B.out_cua('I')
    nhanh = float(_arg('--nhanh', '1'))
    ds, moc = nap_alog(_arg('--alog', ALOG))
    drop = moc['Drop']
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(ban)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    print('HMIApp chạy %s — web nối 127.0.0.1:502' % os.path.basename(ban), flush=True)
    try:
        C.man(2, 2.5)
        for w, v in (('W40054', 0), ('W40058', 0), ('W40060', 1), ('W40065', GIO), ('W40066', TRONG), ('W40067', GAS)):
            C.ghi(w, v)
        time.sleep(5)
        C.ghi('W40054', 0)
        C.ghi('W40058', 1)                                       # setTrendSample(1): W40054 = 0 rồi W40058 = 1
        tp, max_ror, moc_dang, het_moc, da = None, (0, 0), None, 0, set()
        t = -TRUOC_NAP
        bat_dau = time.time()
        while t <= drop + TAT_TRE + 2:
            bt, et = noi_suy(ds, max(t, ds[0][0]))
            rb, re_ = ror(ds, t, 0), ror(ds, t, 1)
            C.ghi('W40061', round(bt * 10))
            C.ghi('W40062', round(et * 10))
            C.ghi('W40063', round(rb * 100))
            C.ghi('W40064', round(re_ * 100))
            tr = max(0, int(t))
            C.ghi('W40068', tr // 60)
            C.ghi('W40069', tr % 60)
            if t >= 0 and tp is None and t > 60 and rb > 0:     # đáy thật: BT nhỏ nhất từ nạp tới giờ
                tt = min((x for x in range(0, int(t))), key=lambda x: noi_suy(ds, x)[0])
                tp = tt
                moc_dang = ('TP', 2, tt)
            if tp is not None and t <= moc.get('FCs', drop) and rb > max_ror[0]:
                max_ror = (rb, int(t - tp))
                C.ghi('W40044', round(rb * 100))
                C.ghi('W40045', max_ror[1])
            for ten, ma in (('Charge', 1), ('DE', 3), ('FCs', 4), ('Drop', 5)):
                tm = 0 if ten == 'Charge' else moc.get(ten)
                if tm is not None and ten not in da and t >= tm:
                    moc_dang = (ten, ma, tm)
            if moc_dang and moc_dang[0] not in da:
                ten, ma, tm = moc_dang
                da.add(ten)
                bm = noi_suy(ds, tm)[0]
                C.ghi('W40046', round(bm * 10))
                C.ghi('W40047', round(ror(ds, tm, 0) * 100))
                C.ghi('W40049', int(tm))
                C.ghi('W40048', ma)
                het_moc = t + GIU_MOC
                print('%7.1f s  mốc %s BT %.1f' % (t, ten, bm), flush=True)
            if het_moc and t >= het_moc:
                for w in ('W40048', 'W40046', 'W40047'):
                    C.ghi(w, 0)
                het_moc = 0
            if t >= drop + TAT_TRE and 'tat' not in da:
                da.add('tat')
                C.chup(RA, 'man2_truoc-tat')
                C.ghi('W40058', 0)
                print('%7.1f s  tắt đồ thị' % t, flush=True)
            if int(t) % 60 == 0:
                print('%7.1f s  BT %.1f ET %.1f RoR %.1f  $946=%s' % (t, bt, et, rb, C.doc('$946')), flush=True)
            t += 1
            ngu = bat_dau + (t + TRUOC_NAP) / nhanh - time.time()
            if ngu > 0:
                time.sleep(ngu)
        time.sleep(3)
        C.ghi('W40054', 1)                                       # STP_DATA
        time.sleep(40)                                           # web đóng mẻ / Lua chờ 15 s
        C.chup(RA, 'man2_sau-me')
        print('xong — giữ HMIApp thêm 120 s cho web đồng bộ', flush=True)
        time.sleep(120)
    finally:
        C.tat()


if __name__ == '__main__':
    main()
