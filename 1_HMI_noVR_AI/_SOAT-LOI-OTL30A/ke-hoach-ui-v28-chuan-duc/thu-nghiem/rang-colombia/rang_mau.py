# -*- coding: utf-8 -*-
"""08/10/2026 tối — chủ máy: "chọn 1 hồ sơ rang đẹp dưới 15 phút (có sẵn trong máy), cố gắng rang lại hồ sơ đó, nhập DE và FCs khớp
với hồ sơ; rang lưu chương trình; dùng skill rang; check nhiệt mỗi 10 s". Đồng thời thử đồ thị tự giãn mới (ui_zoom.py).
Hồ sơ mẫu (skill rang-ca-phe, quét 40 hồ sơ F:/Artisan/Profile): 1904/2.CSV — 19/04/2026, nạp 189,5 · TP 1:07 75,2 · DE 6:18 155,0 ·
FCs 10:14 194,0 · xả 13:33 213,6 °C, DTR 24,5 %, RoR giảm đều 18,5 -> 6, gas 18 -> 81 -> 10 %, gió 43 %, trống 100 %.
"Thợ" mỗi 10 s: gas = k × gas hồ sơ (nhìn trước 40 s) + 1,5 × lệch RoR + 0,6 × lệch BT; k tự học chậm theo lệch BT (máy khác máy
mẫu — lượt 2148 cho thấy máy ảo cần ~0,6 × số gas hồ sơ); mỗi lần đổi ≤ 6 %, từ 60 s trước FCs ≤ 3 % và tăng ≤ 2 % (tránh flick).
    python rang_mau.py"""
import csv, json, os, re, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
AP4 = os.path.dirname(HERE) + '/AP4'
sys.path.insert(0, AP4)
sys.path.insert(0, HERE)
os.environ['OTL_SIM_TOC'] = '1'
import kiem_be as KB  # noqa: E402
import ban_thu_tcp_rong as TR  # noqa: E402
import rang_colombia as RC  # noqa: E402

C, t_exact, tam, L = KB.C, KB.t_exact, KB.tam, KB.L
ZOOM = AP4 + '/nap/T-R0-ZOOM.dpa'
BAN = AP4 + '/nap/T-R0-ZOOM-TCP.dpa'
MAU = 'F:/Artisan/Profile/1904/2.CSV'
PHIEN = HERE + '/' + time.strftime('%y%m%d-%H%M') + '_mau'
O, TEN = 4, 'mau1904'
NAP, DE, FCS = 190, 155, 194
GIO, TRONG = 43, 100
KQ, SK = [], []
RC.PHIEN = PHIEN                      # dùng chung hàm chạm / bàn phím / gas của rang_colombia, ảnh ghi vào phiên này
RC.KQ, RC.SK = KQ, SK
RC.O = O
RC.TEN = TEN
RC.NAP, RC.DE, RC.FCS = NAP, DE, FCS
X, Y = L['hs.cot'][(O - 1) // 5], L['hs.dong'][(O - 1) % 5]
RC.O_CHON = (X, Y, X + 70, Y + 70)
RC.O_TEN = (X + 84, Y, X + 348, Y + 44)
GIO_TRU, GIO_CONG = (733, 239, 801, 307), (947, 239, 1015, 307)
TRONG_TRU, TRONG_CONG = (733, 323, 801, 391), (947, 323, 1015, 391)


def doc_mau():
    """BT, gas theo giây sau nạp + mốc của hồ sơ mẫu."""
    lines = open(MAU, encoding='latin-1').read().splitlines()
    g = lambda s: int(s[:2]) * 60 + int(s[3:5])
    hd = dict(re.findall(r'(\w+):([^\t]*)', lines[0]))
    bt, gas = {}, {}
    for ln in lines[2:]:
        c = ln.split('\t')
        if len(c) > 7 and c[1]:
            bt[g(c[1])], gas[g(c[1])] = float(c[3]), float(c[6])
    t_max = max(bt)
    for d in (bt, gas):
        v = None
        for t in range(t_max + 1):
            v = d.get(t, v)
            d[t] = v
    return bt, gas, {'de': g(hd['DRYe']), 'fcs': g(hd['FCs']), 'xa': g(hd['DROP'])}


BT_M, GAS_M, MOC_M = doc_mau()
T_XA, BT_XA = MOC_M['xa'], BT_M[MOC_M['xa']]


def bt_mau(t):
    return BT_M[min(max(0, int(t)), T_XA)]


def ror_mau(t):
    return (bt_mau(t) - bt_mau(t - 30)) * 2


def su_kien(s):
    RC.su_kien(s)


def nhan(tru, cong, doc_, muc, ten):
    for _ in range(60):
        v = doc_()
        if v == muc:
            break
        RC.cham(cong if v < muc else tru, 0.4)
    su_kien('%s = %s (mong %s)' % (ten, doc_(), muc))


def chup_do_thi(ten):
    im = RC.chup(ten)
    return im


def roast(t_nap):
    """Chủ máy 08/10: "kịch bản không nên cố chấp, rang bất định, tùy cơ ứng biến mới ra hồ sơ tốt".
    Thợ kiểm mỗi 10 s, KHÔNG ép BT trùng hồ sơ từng giây:
      · RoR dự báo 30 s tới = RoR 30 s + xu hướng RoR 60 s (gas tác dụng trễ — chỉnh theo cái SẮP xảy ra)
      · RoR mong muốn = ½ RoR hồ sơ + ½ RoR cần để tới mốc kế (DE 155 / FCs 194) giữa cửa sổ cho phép; luôn KHÔNG TĂNG so với lần
        trước (+0,3 sai số) — hình RoR giảm đều mới là mục tiêu
      · lệch < 1 °C/phút thì để yên; gas đổi = 2,5 %/(°C/phút), ≤ 5 % mỗi lần, cộng bước chủ động của lịch gas hồ sơ (× k)
      · từ 60 s trước FCs: chỉ giảm (≤ 5 %), chỉ tăng ≤ 2 % khi RoR sắp sập (< 3 °C/phút)
      · xả theo phát triển: sau FCs ≥ 21 % tổng thời gian và BT ≥ 209, hoặc ≥ 25 %, hoặc BT ≥ 215 °C"""
    k, gas, lich, ror_lich = 0.6, None, [], []
    t_ke, ror_muon_cu = 0.0, 99.0
    t_de = t_fc = None
    while True:
        s = RC.sim()
        t = (s.get('t_ms', t_nap) - t_nap) / 1000.0
        bt = s.get('bt') or 0
        lich.append((t, bt))
        if t_de is None and bt >= DE and t > 90:
            t_de = t
            su_kien('DE (BT ≥ %d) ở %d:%02d — hồ sơ 6:18' % (DE, int(t) // 60, int(t) % 60))
        if t_fc is None and bt >= FCS and t > 90:
            t_fc = t
            su_kien('FCs (BT ≥ %d) ở %d:%02d — hồ sơ 10:14' % (FCS, int(t) // 60, int(t) % 60))
            RC.chup('6_fcs')
        if t >= t_ke:
            t_ke = t + 10.0
            truoc = [p for p in lich if p[0] <= t - 30]
            ror = (bt - truoc[-1][1]) / max(1.0, t - truoc[-1][0]) * 60 if truoc else 0.0
            ror_lich.append((t, ror))
            cu60 = [r for tt, r in ror_lich if tt <= t - 60]
            xu = (ror - cu60[-1]) if cu60 else 0.0            # RoR đổi bao nhiêu trong 60 s qua
            ror_du = ror + xu * 0.5                          # dự báo 30 s tới
            if gas is None:
                gas = max(10, round(k * GAS_M[int(t + 40)]))
                RC.dat_gas(gas)
            ly_do = 'theo lịch'
            if t >= 75:
                if t_de is None:
                    dich, t_dich = DE, 6 * 60 + 18
                elif t_fc is None:
                    dich, t_dich = FCS, 10 * 60 + 14
                else:
                    dich, t_dich = None, None
                ror_hs = ror_mau(t)
                if dich is not None:
                    con = max(45.0, t_dich - t)
                    ror_can = (dich - bt) / con * 60
                    ror_muon = 0.5 * ror_hs + 0.5 * ror_can
                else:
                    ror_muon = ror_hs
                ror_muon = min(ror_muon, ror_muon_cu + 0.3)
                ror_muon_cu = ror_muon
                lech = ror_muon - ror_du
                buoc = k * (GAS_M[min(T_XA, int(t + 40))] - GAS_M[min(T_XA, int(t + 30))])
                if abs(lech) >= 1.0:
                    buoc += 2.5 * lech
                    ly_do = 'RoR dự báo %.1f, muốn %.1f' % (ror_du, ror_muon)
                else:
                    ly_do = 'lệch nhỏ (%.1f) — để yên' % lech
                buoc = max(-5, min(5, buoc))
                if t_fc is not None or t >= 10 * 60 + 14 - 60:
                    buoc = min(buoc, 2 if ror_du < 3 else 0)
                moi = max(10, min(100, round(gas + buoc)))
                if moi != gas:
                    gas = moi
                    RC.dat_gas(gas)
            RC.chot(giay=t, muc=bt_mau(t), gas=gas)
            print('   %5.0f s  BT %6.1f  hồ sơ %6.1f  RoR %5.1f (hồ sơ %5.1f)  gas %3d  · %s' % (
                t, bt, bt_mau(t), ror, ror_mau(t), gas, ly_do), flush=True)
            if t_fc is not None:
                pt = (t - t_fc) / t
                if (pt >= 0.21 and bt >= 209) or pt >= 0.25 or bt >= 215:
                    RC.chup('7_truoc-xa')
                    RC.cham(L['dock'][2], 1.0)
                    su_kien('THỢ BẤM XẢ ở %d:%02d, BT %.1f °C, phát triển %.1f %% (hồ sơ 13:33, 213,6 °C, 24,5 %%)' % (
                        int(t) // 60, int(t) % 60, bt, 100 * pt))
                    return
        cap = C.doc('$700')[0]
        if cap != getattr(roast, 'cap', None):
            roast.cap = cap
            su_kien('đồ thị: cấp khung %s (đã ghi %s điểm, ghi lại lần %s)' % (cap, C.doc('$701')[0], C.doc('$703')[0]))
            time.sleep(4.0)
            chup_do_thi('do-thi_cap%s_%03ds' % (cap, int(t)))
        time.sleep(1.0)


def roast_cu(t_nap):
    """Lượt đầu (bỏ): ép BT bám hồ sơ từng giây."""
    k, gas, lich, moc_da = 0.6, None, [], set()
    t_ke = 0.0
    while True:
        s = RC.sim()
        t = (s.get('t_ms', t_nap) - t_nap) / 1000.0
        bt = s.get('bt') or 0
        lich.append((t, bt))
        if t >= t_ke:
            t_ke = t + 10.0
            truoc = [p for p in lich if p[0] <= t - 30]
            ror = (bt - truoc[-1][1]) / max(1.0, t - truoc[-1][0]) * 60 if truoc else 0.0
            e_bt, e_ror = bt_mau(t) - bt, ror_mau(t) - ror
            if t < 75:
                muon = k * GAS_M[int(t + 40)]
            else:
                k = max(0.4, min(1.3, k + 0.003 * e_bt))
                muon = k * GAS_M[min(T_XA, int(t + 40))] + 1.5 * e_ror + 0.6 * max(-10, min(10, e_bt))
            muon = max(10, min(100, round(muon)))
            cu = gas if gas is not None else muon
            gioi = 6
            if t >= MOC_M['fcs'] - 60:
                gioi = 3
                muon = min(muon, cu + 2)
            gas = max(cu - gioi, min(cu + gioi, muon))
            RC.dat_gas(gas)
            RC.chot(giay=t, muc=bt_mau(t), gas=gas)
            print('   %5.0f s  BT %6.1f  mẫu %6.1f  RoR %5.1f/%5.1f  gas %3d  k %.2f' % (t, bt, bt_mau(t), ror, ror_mau(t), gas, k), flush=True)
            for ten, tm in (('DE', MOC_M['de']), ('FCs', MOC_M['fcs'])):
                if t >= tm and ten not in moc_da:
                    moc_da.add(ten)
                    su_kien('mốc %s của hồ sơ (%d:%02d): BT %.1f, hồ sơ %.1f' % (ten, tm // 60, tm % 60, bt, bt_mau(tm)))
        cap = C.doc('$700')[0]
        if cap != getattr(roast, 'cap', None):
            roast.cap = cap
            su_kien('đồ thị: cấp khung %s (đã ghi %s điểm, ghi lại lần %s)' % (cap, C.doc('$701')[0], C.doc('$703')[0]))
            time.sleep(4.0)
            chup_do_thi('do-thi_cap%s_%03ds' % (cap, int(t)))
        if (bt >= BT_XA - 0.3 and t >= T_XA - 40) or t >= T_XA + 30 or bt >= BT_XA + 4:
            chup_do_thi('7_truoc-xa')
            RC.cham(L['dock'][2], 1.0)
            su_kien('THỢ BẤM XẢ ở %d:%02d, BT %.1f °C (hồ sơ %d:%02d, %.1f °C)' % (int(t) // 60, int(t) % 60, bt, T_XA // 60, T_XA % 60, BT_XA))
            return
        time.sleep(1.0)


def me():
    os.makedirs(PHIEN, exist_ok=True)
    o, _ = TR.lam(ZOOM, BAN)
    b = t_exact.dpa_build(o)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % str(b)[:300])
    C.STATE = '_mau1904'
    C.bat(b['build'], firmware=True, m_profile=True)
    time.sleep(6)
    RC.ve_man2()
    su_kien('phiên %s · bản T-R0-ZOOM (TCP rộng) · board ảo x1 · hồ sơ mẫu %s' % (os.path.basename(PHIEN), MAU))
    su_kien('Lua: nhịp $510 = %s, pcall $515 = %s' % (C.doc('$510')[0], C.doc('$515')[0]))
    try:
        # chủ máy 08/10: "tăng nhiệt trước charge quá chậm và giả tạo, nhảy lên nhảy xuống" — lượt 2235 đặt cứng BT/ET/thành trống
        # làm máy ảo mất cân bằng. Nay: máy NGUỘI như thật, firmware tự mồi + hâm bằng gas mồi $M8; TUA ×6 phần hâm, hạt vào là ×1.
        su_kien('máy nguội: BT %s, ET %s °C — không đặt cứng nhiệt' % (RC.sim().get('bt'), RC.sim().get('et')))
        RC.chuan_bi()
        t0 = time.time()
        # thẻ Gió có ô $M35 chồng ô áp hút $M48 (lượt 2235: bấm ± kéo $M35 về 0) -> ghi thẳng $M35, lỗi giao diện ghi lại để sửa
        C.ghi('$M35', GIO)
        RC.kiem('gió $M35 = %d %% (ghi thẳng — ô ± chồng ô $M48)' % GIO, C.doc('$M35')[0] == GIO, C.doc('$M35')[0])
        RC.kiem('trống $M34 = %d %%' % TRONG, RC.dat_gas(TRONG, '$M34', TRONG_TRU, TRONG_CONG) == TRONG, C.doc('$M34')[0])
        su_kien('gió + trống trong %.1f s' % (time.time() - t0))
        RC.chup('3b_man2-truoc-start')
        if RC.doc('W40023') != 0:
            RC.cham(L['che-do'], 2.0)
            RC.cham((280, 336, 440, 406), 2.5)
        RC.cham(L['start'], 2.5)
        if RC.doc('W40001') != 1:
            RC.chup('4_hop-ghi-de')
            RC.cham(L['hop.dong-y'], 2.5)
        r = RC.cho(lambda r: r['W40001'] == 1, 15, 'START')
        RC.kiem('START (+ Ghi đè ô %d) -> W40001 = 1' % O, r is not None)
        if r is None:
            return
        su_kien('tua ×6 phần hâm nóng: %s' % RC.sim('set toc 6'))
        r = RC.cho(lambda r: (r['beans_kg'] or 0) > 1, 900, 'máy tự gia nhiệt + nạp', nhip=0.3)
        su_kien('hạt vào lồng — về thời gian thật: %s' % RC.sim('set toc 1'))
        RC.kiem('máy tự nạp (BT lúc nạp %s °C)' % (r and r['bt']), r is not None)
        if r is None:
            return
        RC.chup('5_sau-nap')
        roast(r['t_ms'])
        RC.cho(lambda r: (r['beans_kg'] or 0) < 1 and r['W40001'] == 0, 90, 'xả + kết thúc mẻ')
        RC.chup('8_sau-xa')
        RC.cho(lambda r: False, 260, 'làm nguội')
        f = '%s/%d.csv' % (RC.FW_SD, O)
        moi = os.path.exists(f) and os.path.getmtime(f) >= time.time() - 3600
        RC.kiem('hồ sơ %d.csv ghi mới trên thẻ SD ảo' % O, moi, f)
        if moi:
            import shutil
            shutil.copy2(f, '%s/ho-so_%d.csv' % (PHIEN, O))
        RC.vao_ho_so()
        time.sleep(1.0)
        RC.chup('9_man-ho-so-cuoi')
    finally:
        try:
            RC.chup('cuoi')
        finally:
            C.tat()
        json.dump({'kq': KQ, 'su_kien': SK}, open(PHIEN + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('KET QUA rang_mau: %d/%d dat · %s' % (sum(1 for x in KQ if x['dat']), len(KQ), PHIEN))


if __name__ == '__main__':
    me()
