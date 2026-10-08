# -*- coding: utf-8 -*-
"""08/10/2026 tối — rang lại hồ sơ mẫu ĐÚNG QUY TRÌNH máy thật trên máy ảo (bếp premix, mô hình nhiệt khớp lại fit_plant2.py).
Hồ sơ mẫu (skill rang-ca-phe, quét 453 .alog trong F:/Artisan): Thanh/0 14_06 Roaster Scope 2024-12-07.alog — mẻ của chủ máy,
có ET thật: nạp 171,5 · DE 6:41 155 · FCs 10:33 194 · xả 14:06 218 °C · DTR 25 %, RoR giảm êm, chủ máy đổi gas ~12 lần.
Mẻ mẫu 376 g máy nhỏ -> máy 30 kg phải nạp nóng hơn (lap_lich_gas.py, mô hình premix 23:4x: nạp 200 °C, 6 lần đổi gas,
sau TP lệch RMS 3,3 °C: DE 156 lúc 6:41, FCs 193 lúc 10:33, 218 lúc 14:06).
Quy trình: máy nguội -> Cài đặt -> Làm nóng lồng (210 °C, 15 phút, tua ×8) -> hồ sơ ô 4 'mau1406', nạp 195, DE 155, FCs 194
-> Start batch (firmware: tắt gas chờ BT về nạp − $M9, gas mồi $M8 cố định, tự nạp) -> thợ: lịch gas lập trước + kiểm 10 s,
chỉnh 5 % khi lệch > 3 °C (cách lần trước ≥ 60 s), sau FCs chỉ giảm -> xả theo phát triển ~24–25 %.
    python rang_mau2.py"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
AP4 = os.path.dirname(HERE) + '/AP4'
sys.path.insert(0, AP4)
sys.path.insert(0, HERE)
os.environ['OTL_SIM_TOC'] = '1'
import kiem_be as KB  # noqa: E402
import rang_colombia as RC  # noqa: E402
import lap_lich_gas as LG  # noqa: E402

C, L, tam = KB.C, KB.L, KB.tam
BAN = AP4 + '/nap/T-R0-ZOOM-TCP.dpa'
PHIEN = HERE + '/' + time.strftime('%y%m%d-%H%M') + '_mau1406'
O, TEN, NAP, DE, FCS, GIO = 4, 'mau1406', 200, 155, 194, 43
PH_DICH, PH_PHUT = 210, 15
LICH = [(0, 50), (60, 60), (120, 70), (180, 80), (300, 70), (360, 60), (420, 50)]   # lap_lich_gas (mô hình premix 23:4x), nạp 200: 6 lần đổi
KQ, SK = [], []
RC.PHIEN, RC.KQ, RC.SK = PHIEN, KQ, SK
RC.O, RC.TEN, RC.NAP, RC.DE, RC.FCS = O, TEN, NAP, DE, FCS
X, Y = L['hs.cot'][(O - 1) // 5], L['hs.dong'][(O - 1) % 5]
RC.O_CHON, RC.O_TEN = (X, Y, X + 70, Y + 70), (X + 84, Y, X + 348, Y + 44)
BT_M, ET_M = LG.mau()
T_XA = len(BT_M) - 1


def su_kien(s):
    RC.su_kien(s)


def bt_mau(t):
    return float(BT_M[min(max(0, int(t)), T_XA)])


def ror_mau(t):
    return (bt_mau(t) - bt_mau(t - 30)) * 2


def lam_nong():
    """Cài đặt -> Làm nóng lồng: đích $M52, thời gian $M51, bấm Start (W40040)."""
    RC.cham_cho_man(L['nav'][0], 1, 4.0)
    RC.nhanh(171, 158, cach=1.5)                                   # nút "Mở làm nóng lồng" (màn 1: 20,130 302×56)
    RC.chup('p1_man-lam-nong')
    for hop, v, dc, ten in (((451, 130, 521, 200), PH_DICH, '$M52', 'nhiệt làm nóng'), ((451, 338, 521, 408), PH_PHUT, '$M51', 'thời gian làm nóng')):
        ok = False
        for phim in (KB.PHIM, RC.PHIM_KP):
            if RC.thu_lai(lambda: (RC.nhanh(*tam(hop), cach=0.6), RC.go_kp(str(v), phim)), lambda: RC.doc(dc) in (v, v * 10), ten):
                ok = True
                break
            RC.chup('p_ban-phim_%s' % dc.strip('$'))
        RC.kiem('%s %s = %s' % (ten, dc, v), ok, RC.doc(dc))
    RC.nhanh(853, 165, cach=1.5)                                   # Start làm nóng (W40040)
    RC.kiem('bấm Start làm nóng -> W40040 = 1', RC.doc('W40040') == 1, RC.doc('W40040'))
    RC.chup('p2_dang-lam-nong')
    su_kien('tua ×8 phần làm nóng: %s' % RC.sim('set toc 8'))
    t0 = time.time()
    while time.time() - t0 < 420:
        s = RC.sim()
        RC.chot()
        if RC.doc('W40040') == 0:
            break
        time.sleep(2)
    su_kien('làm nóng XONG (W40040 = %s): BT %s, ET %s, thành trống %s' % (RC.doc('W40040'), RC.sim().get('bt'), RC.sim().get('et'),
                                                                       RC.sim().get('drum_wall')))
    RC.chup('p3_lam-nong-xong')


def roast(t_nap):
    """Thợ: lịch gas lập trước + kiểm mỗi 10 s; chỉ chỉnh khi lệch rõ và kéo dài (skill rang-ca-phe: tránh giảm–tăng phản ứng trễ)."""
    bu, t_chinh, t_ke, i_lich = 0, -999.0, 0.0, 0
    lich_bt, t_fc, dat = [], None, None
    while True:
        s = RC.sim()
        t = (s.get('t_ms', t_nap) - t_nap) / 1000.0
        bt = s.get('bt') or 0
        lich_bt.append((t, bt))
        if t_fc is None and bt >= FCS and t > 120:
            t_fc = t
            su_kien('FCs (BT %d) ở %d:%02d — mẫu 10:33' % (FCS, int(t) // 60, int(t) % 60))
            RC.chup('6_fcs')
        if t >= t_ke:
            t_ke = t + 10.0
            ly_do = ''
            while i_lich < len(LICH) and t >= LICH[i_lich][0]:
                ly_do = 'theo lịch %d %%' % LICH[i_lich][1]
                i_lich += 1
            goc = LICH[max(0, i_lich - 1)][1]
            truoc = [p for p in lich_bt if p[0] <= t - 30]
            ror = (bt - truoc[-1][1]) / max(1.0, t - truoc[-1][0]) * 60 if truoc else 0.0
            lech = bt - bt_mau(t)
            if t > 120 and t - t_chinh >= 60 and abs(lech) > 3.0:
                tu_hoi = (lech > 0 and ror < ror_mau(t) - 1) or (lech < 0 and ror > ror_mau(t) + 1)
                if not tu_hoi:
                    b = -5 if lech > 0 else 5
                    if t_fc is not None and b > 0:
                        b = 0                                            # sau FCs không tăng gas (tránh flick)
                    if b:
                        bu, t_chinh = bu + b, t
                        ly_do = 'BT lệch %+.1f °C, RoR %.1f (mẫu %.1f) -> bù %+d %%' % (lech, ror, ror_mau(t), b)
            moi = max(10, min(100, goc + bu))
            if moi != dat:
                dat = moi
                RC.dat_gas(dat)
            RC.chot(giay=t, muc=bt_mau(t), gas=dat)
            print('   %5.0f s  BT %6.1f (mẫu %6.1f)  ET %6.1f (mẫu %6.1f)  RoR %5.1f (mẫu %5.1f)  gas %3d  %s' % (
                t, bt, bt_mau(t), s.get('et') or 0, float(ET_M[min(int(t), T_XA)]), ror, ror_mau(t), dat, ly_do), flush=True)
            if t_fc is not None:
                pt = (t - t_fc) / t
                if (pt >= 0.24 and bt >= 216) or pt >= 0.27 or bt >= 222:
                    RC.chup('7_truoc-xa')
                    RC.cham(L['dock'][2], 1.0)
                    su_kien('THỢ BẤM XẢ ở %d:%02d, BT %.1f °C, phát triển %.1f %% (mẫu 14:06, 218,1 °C, 25 %%)' % (
                        int(t) // 60, int(t) % 60, bt, 100 * pt))
                    return
        cap = C.doc('$700')[0]
        if cap != getattr(roast, 'cap', None):
            roast.cap = cap
            su_kien('đồ thị: khung cấp %s (%s điểm, ghi lại lần %s)' % (cap, C.doc('$701')[0], C.doc('$703')[0]))
            time.sleep(4.0)
            RC.chup('do-thi_cap%s_%03ds' % (cap, int(t)))
        time.sleep(1.0)


def me():
    os.makedirs(PHIEN, exist_ok=True)
    b = KB.t_exact.dpa_build(BAN)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % str(b)[:300])
    C.STATE = '_mau1406'
    C.bat(b['build'], firmware=True, m_profile=True)
    try:
        time.sleep(6)
        RC.ve_man2()
        s = RC.sim()
        su_kien('phiên %s · máy nguội BT %s ET %s · $M29 (bếp) = %s · $M1 = %s · $M8 = %s · $M9 = %s · $M10 = %s' % (
            os.path.basename(PHIEN), s.get('bt'), s.get('et'), C.doc('$M29')[0], C.doc('$M1')[0], C.doc('$M8')[0],
            C.doc('$M9')[0], C.doc('$M10')[0]))
        lam_nong()
        RC.chuan_bi()
        C.ghi('$M35', GIO)                                       # thẻ Gió: ô $M35 chồng ô $M48 -> ghi thẳng (lỗi giao diện ghi lại)
        RC.kiem('gió $M35 = %d %%' % GIO, C.doc('$M35')[0] == GIO, C.doc('$M35')[0])
        RC.chup('3b_truoc-start')
        if RC.doc('W40023') != 0:
            RC.cham(L['che-do'], 2.0)
            RC.cham((280, 336, 440, 406), 2.5)
        RC.cham(L['start'], 2.5)
        if RC.doc('W40001') != 1:
            RC.chup('4_hop-ghi-de')
            RC.cham(L['hop.dong-y'], 2.5)
        RC.kiem('Start batch -> W40001 = 1', RC.doc('W40001') == 1)
        su_kien('chờ nguội về nạp − $M9: tua ×4 %s' % RC.sim('set toc 4'))
        RC.cho(lambda r: (r['bt'] or 999) <= NAP - C.doc('$M9')[0] + 3, 600, 'BT về gần nạp − $M9', nhip=0.5)
        su_kien('về thời gian thật: %s' % RC.sim('set toc 1'))
        t_bat = time.time()
        den, r, t_nap_ms = [], None, None
        while time.time() - t_bat < 900:
            r = RC.chot()
            w7 = C.doc('W40007')[0]
            if w7 == 1 or (r['beans_kg'] or 0) > 1:
                t_nap_ms = RC.sim().get('t_ms')                 # mốc nạp lấy NGAY lúc phát hiện (không sau 6 ảnh)
                for k in range(6):                               # chụp đèn Charge 6 lần, cách 1 s
                    p = '%s/charge_%d.png' % (PHIEN, k)
                    C.M.emu_shot(p)
                    den.append((k, C.doc('W40007')[0], RC.sim().get('beans_kg')))
                    time.sleep(1.0)
                break
            time.sleep(0.5)
        su_kien('lúc nạp: W40007 / hạt theo giây: %s' % den)
        r = RC.cho(lambda r: (r['beans_kg'] or 0) > 1, 60, 'hạt vào lồng')
        RC.kiem('máy tự nạp (BT lúc nạp %s °C, %.0f s sau khi gas mồi bật lại)' % (r and r['bt'], time.time() - t_bat), r is not None)
        if r is None:
            return
        roast(t_nap_ms if den else r['t_ms'])
        RC.cho(lambda r: (r['beans_kg'] or 0) < 1 and r['W40001'] == 0, 90, 'xả + kết thúc mẻ')
        RC.chup('8_sau-xa')
        su_kien('làm nguội (tua ×6): %s' % RC.sim('set toc 6'))
        RC.cho(lambda r: False, 60, 'làm nguội')
        RC.sim('set toc 1')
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
        print('KET QUA rang_mau2: %d/%d dat · %s' % (sum(1 for x in KQ if x['dat']), len(KQ), PHIEN))


if __name__ == '__main__':
    me()
