# -*- coding: utf-8 -*-
"""08/10/2026 tối — chủ máy: "thử nạp rang thử một mẻ, mẻ mẫu, chọn lưu profile vào slot thứ 3, nhập tên mẻ đó là colombia, chọn cài
nhiệt charge cho mẻ đó là 180 độ, rang sao cho DE 150 độ ở phút thứ 6, FCs 190 độ ở phút thứ 11, drop ở 210 độ ở phút thứ 13".
Trọn hệ trên máy tính (ở nhà, không có panel): HMIApp chạy bản v28-R0 (Noto) — bản thử bảng TCP rộng, giao diện y hệt bản nạp —
+ BOARD ẢO chạy firmware thật (tools/fw_sim), thời gian THẬT (x1) để đồng hồ HMI và firmware khớp nhau. Thao tác như thợ: CHẠM.
    python rang_colombia.py kham     # chỉ chụp bàn phím chữ của ô tên hồ sơ
    python rang_colombia.py me       # trọn mẻ
    -> thu-nghiem/rang-colombia/<phiên>/ (log.csv, su-kien.txt, ảnh, ket-qua.json)"""
import csv, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
AP4 = os.path.dirname(HERE) + '/AP4'
sys.path.insert(0, AP4)
os.environ['OTL_SIM_TOC'] = '1'
import kiem_be as KB  # noqa: E402
import ban_thu_tcp_rong as TR  # noqa: E402

C, t_exact, tam, L = KB.C, KB.t_exact, KB.tam, KB.L
SRC = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1008-v28-R0.dpa'
BAN = AP4 + '/nap/T-R0-COLOMBIA.dpa'
FW_SD = 'F:/Project/100_OTL_06ALS - CMS - Cacao/tools/fw_sim/sdcard'
PHIEN = HERE + '/' + time.strftime('%y%m%d-%H%M')
O = 3                                                    # ô hồ sơ
TEN = 'colombia'
NAP, DE, FCS, XA = 180, 150, 190, 210                    # °C
MOC = [(0, None), (360, DE), (660, FCS), (780, XA)]      # (giây sau nạp, BT mục tiêu)
X, Y = L['hs.cot'][(O - 1) // 5], L['hs.dong'][(O - 1) % 5]
O_CHON = (X, Y, X + 70, Y + 70)
O_TEN = (X + 84, Y, X + 348, Y + 44)
GAS_TRU, GAS_CONG = (733, 155, 801, 223), (947, 155, 1015, 223)
KQ, SK = [], []


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:400]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % str(ct)[:240]) if ct != '' else ''), flush=True)


def su_kien(s):
    d = '%s  %s' % (time.strftime('%H:%M:%S'), s)
    SK.append(d)
    print('   ·', d, flush=True)
    open(PHIEN + '/su-kien.txt', 'a', encoding='utf-8').write(d + '\n')


def sim(cmd='status'):
    for _ in range(5):
        try:
            with open(r'\\.\pipe\otl_fw_sim', 'r+b', buffering=0) as f:
                f.write(cmd.encode())
                return json.loads(f.read(4096).decode())
        except OSError:
            time.sleep(0.3)
    return {}


def doc(a):
    return C.doc(a)[0]


def cham(h, cho_=1.5):
    C.cham(*tam(h), cho=cho_)


def chup(ten):
    return C.chup(PHIEN, ten)


def ve_man2():
    cham(L['ve'], 1.5)
    if doc('W40022') != 2:
        C.man(2, 1.5)


def dung_ban():
    o, _ = TR.lam(SRC, BAN)
    b = t_exact.dpa_build(o)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % str(b)[:300])
    return b['build']


def bat():
    os.makedirs(PHIEN, exist_ok=True)
    b = dung_ban()
    C.STATE = '_colombia'
    C.bat(b, firmware=True, m_profile=True)
    time.sleep(6)
    ve_man2()
    su_kien('phiên %s · bản R0 (TCP rộng) · board ảo x1 · máy ảo %s' % (os.path.basename(PHIEN), sim()))


def vao_ho_so():
    """Chạm 'Profiles'; HMIApp đôi khi bỏ lần chạm đầu sau khi bật -> chạm lại; vẫn không sang thì báo (không ép màn)."""
    for lan in range(3):
        cham(L['nav'][1], 2.5)
        if doc('W40022') == 6:
            return True
        su_kien('chạm Profiles lần %d: W40022 = %s' % (lan + 1, doc('W40022')))
    return False


def kham():
    bat()
    try:
        kiem('vào màn hồ sơ bằng chạm', vao_ho_so(), doc('W40022'))
        chup('k1_man-ho-so')
        cham(O_TEN, 2.0)
        chup('k2_ban-phim-ten')
    finally:
        C.tat()


# ------------------------------------------------------------------ bàn phím
COT_X = [64 + round(68.8 * i) for i in range(12)]
HANG_Y = {'so': 246, 'q': 321, 'a': 396, 'z': 470}
HANG = {'so': '1234567890-=', 'q': 'QWERTYUIOP[]', 'a': "ASDFGHJKL;'`", 'z': 'ZXCVBNM,./\\'}
PHIM_CHU = {ch: (COT_X[i], HANG_Y[h]) for h, s in HANG.items() for i, ch in enumerate(s)}
ALT, ENT, CLR = (925, 171), (925, 470), (925, 396)


# Chạm nhanh (chủ máy 08/10 tối: "cải thiện bấm phím nhanh hơn nữa"): emu_tap giữ 80 ms + ngủ cứng 0,5 s + chờ của kịch bản
# ≈ 1 s / phím. Gọi thẳng cửa sổ mô phỏng: giữ 30 ms, cách 70 ms; mọi chỗ nhập đều ĐỌC LẠI để kiểm, sai thì chậm gấp đôi gõ lại.
NHANH = {'giu': 0.03, 'cach': 0.07}


def nhanh(x, y, cach=None):
    C.M._S['emu'].tap(int(x), int(y), hold=NHANH['giu'])
    time.sleep(NHANH['cach'] if cach is None else cach)


def cham_cho_man(hop, man, toi_da=4.0):
    """Chạm nút chuyển màn rồi chờ W40022 = man (thay cho ngủ cứng)."""
    nhanh(*tam(hop))
    t = time.time()
    while time.time() - t < toi_da:
        if doc('W40022') == man:
            time.sleep(0.3)
            return True
        time.sleep(0.1)
    return False


def thu_lai(lam, dung, ten):
    """Gõ bằng lam(); kiểm dung(); sai thì chậm gấp đôi gõ lại (tối đa 3 lần), ghi số lần + tốc độ."""
    goc = dict(NHANH)
    try:
        for lan in range(3):
            t0 = time.time()
            lam()
            if dung():
                su_kien('%s: đúng lần %d (giữ %.0f ms, cách %.0f ms, %.1f s)' % (ten, lan + 1, NHANH['giu'] * 1000, NHANH['cach'] * 1000,
                                                                              time.time() - t0))
                return True
            NHANH['giu'], NHANH['cach'] = NHANH['giu'] * 2, NHANH['cach'] * 2
        return False
    finally:
        NHANH.update(goc)


def doc_chuoi(a, n=4):
    """Ô ASCII $M: thử cả hai thứ tự byte, trả chuỗi đọc được."""
    v = C.doc(a, n)
    lo = ''.join(chr(x & 0xFF) + chr(x >> 8) for x in v).rstrip('\x00 ')
    hi = ''.join(chr(x >> 8) + chr(x & 0xFF) for x in v).rstrip('\x00 ')
    return lo if lo.isprintable() and lo else hi


def go_chu(chuoi):
    """ALT là phím GÀI (lượt 2148: 8 chữ sau một lần ALT đều thường) và đổi CẢ hàng số thành ký hiệu (lượt 2232: '1904' -> '!()$')
    -> gài ALT chỉ khi gõ chữ thường, nhả trước khi gõ số / chữ hoa."""
    nhanh(*CLR)
    alt = False
    for ch in chuoi:
        can = ch.isalpha() and ch.islower()
        if can != alt:
            nhanh(*ALT, cach=NHANH['cach'] + 0.05)
            alt = can
        nhanh(*PHIM_CHU[ch.upper()])
    nhanh(*ENT, cach=0.6)


# ô ngưỡng DE / FCs màn 2 mở cửa sổ "Numeric Keypad" (modal, dải 1~300) — bố cục khác bàn phím mặc định của KB.PHIM
PHIM_KP = {'1': (166, 243), '2': (265, 243), '3': (364, 243), '4': (166, 314), '5': (265, 314), '6': (364, 314), '7': (166, 385),
           '8': (265, 385), '9': (364, 385), '0': (265, 456), '.': (364, 456), 'CLR': (514, 385), 'ENT': (514, 456)}


def go_kp(chuoi, phim=None):
    phim = phim or PHIM_KP
    nhanh(*phim['CLR'])
    for ch in chuoi:
        nhanh(*phim[ch])
    nhanh(*phim['ENT'], cach=0.5)


def dat_gas(muc, dia_chi='$M36', tru=None, cong=None):
    """Nút ± như thợ: bấm TỪNG NHỊP (giữ 50 ms, cách 250 ms), tối đa 3 lần bấm thì đọc lại — KHÔNG bấm dồn.
    08/10 23:41: bấm dồn 100 ms/lần -> HMI cộng dồn, $M36 vọt 100 rồi bị bấm trừ về 0 -> gas 0 ↔ 100, mẻ hỏng."""
    muc = max(0, min(100, int(round(muc))))
    tru, cong = tru or GAS_TRU, cong or GAS_CONG
    for _ in range(80):
        g = doc(dia_chi)
        if g == muc:
            break
        for _ in range(min(3, abs(muc - g))):
            C.M._S['emu'].tap(*tam(cong if g < muc else tru), hold=0.05)
            time.sleep(0.25)
        time.sleep(0.15)
    return doc(dia_chi)


# ------------------------------------------------------------------ log
COT = ['t', 'giay', 'bt', 'et', 'gas_pct', 'air_pct', 'flame', 'beans_kg', 'muc_tieu', 'gas_dat', 'W40001', 'W40041']
_ghi = None


def chot(giay=None, muc=None, gas=None):
    global _ghi
    s = sim()
    r = {'t': time.strftime('%H:%M:%S'), 'giay': None if giay is None else round(giay, 1), 'bt': s.get('bt'), 'et': s.get('et'),
         'gas_pct': s.get('gas_pct'), 'air_pct': s.get('air_pct'), 'flame': s.get('flame'), 'beans_kg': s.get('beans_kg'),
         'muc_tieu': None if muc is None else round(muc, 1), 'gas_dat': gas, 'W40001': doc('W40001'), 'W40041': doc('W40041'),
         't_ms': s.get('t_ms')}
    if _ghi is None:
        f = open(PHIEN + '/log.csv', 'w', newline='', encoding='utf-8')
        _ghi = (f, csv.DictWriter(f, COT, extrasaction='ignore'))
        _ghi[1].writeheader()
    _ghi[1].writerow(r)
    _ghi[0].flush()
    return r


def cho(dk, giay, ten, nhip=2.0):
    t = time.time()
    ma = None
    while time.time() - t < giay:
        r = chot()
        if r['W40041'] != ma:
            ma = r['W40041']
            su_kien('mã trạng thái W40041 = %s (BT %s)' % (ma, r['bt']))
        if dk(r):
            return r
        time.sleep(nhip)
    su_kien('HẾT GIỜ chờ: %s' % ten)
    return None


def muc_tieu(t, moc):
    for (t0, b0), (t1, b1) in zip(moc, moc[1:]):
        if t <= t1:
            return b0 + (b1 - b0) * (t - t0) / float(t1 - t0)
    return moc[-1][1]


# ------------------------------------------------------------------ mẻ
def _o_so(hop, gia_tri, dia_chi, phim, ten):
    def lam():
        nhanh(*tam(hop), cach=0.5)                 # mở bàn phím (cửa sổ cần ~0,5 s mới nhận phím)
        go_kp(str(gia_tri), phim)
    ok = thu_lai(lam, lambda: doc(dia_chi) in (gia_tri, gia_tri * 10), ten)
    kiem('%s %s = %s' % (ten, dia_chi, gia_tri), ok, doc(dia_chi))


def chuan_bi():
    t0 = time.time()
    if not cham_cho_man(L['nav'][1], 6):
        cham_cho_man(L['nav'][1], 6)
    kiem('vào màn hồ sơ bằng chạm', doc('W40022') == 6, doc('W40022'))
    nhanh(*tam(O_CHON), cach=0.8)
    kiem('chọn ô hồ sơ %d (W40016 = %s)' % (O, doc('W40016')), doc('W40016') == O)
    dc = '$M%d' % (100 + 30 * (O - 1))

    def go_ten():
        nhanh(*tam(O_TEN), cach=0.6)
        go_chu(TEN)
    ok = thu_lai(go_ten, lambda: doc_chuoi(dc) == TEN, 'tên ô %d' % O)
    kiem('nhập tên hồ sơ ô %d = %r' % (O, TEN), ok, doc_chuoi(dc))
    _o_so(L['hs.nhiet-nap'], NAP, '$M23', KB.PHIM, 'nhiệt nạp rang thường')
    chup('2_ho-so-sau-cai')
    cham_cho_man(L['ve'], 2)
    _o_so(L['moc.de.gieng'], DE, '$M20', PHIM_KP, 'ngưỡng DE')
    _o_so(L['moc.fcs.gieng'], FCS, '$M21', PHIM_KP, 'ngưỡng FCs')
    chup('3_man2-sau-cai-nguong')
    su_kien('cài đặt trước mẻ xong trong %.1f s' % (time.time() - t0))


def me():
    bat()
    try:
        sim('set drum_wall 175')
        sim('set et 190')
        sim('set bt 168')
        su_kien('máy đã chạy nóng từ trước (đặt máy ảo: thành trống 175, ET 190, BT 168 °C) — bớt ~15 phút gia nhiệt')
        chuan_bi()
        if doc('W40023') != 0:
            cham(L['che-do'], 2.0)
            cham((280, 336, 440, 406), 2.5)
        su_kien('chế độ W40023 = %s (0 = rang thường)' % doc('W40023'))
        cham(L['start'], 2.5)
        if doc('W40001') != 1:
            chup('4_hop-ghi-de')
            cham(L['hop.dong-y'], 2.5)
        r = cho(lambda r: r['W40001'] == 1, 15, 'START')
        kiem('START (+ Ghi đè ô %d) -> W40001 = 1, W40016 = %s' % (O, doc('W40016')), r is not None)
        if r is None:
            return
        r = cho(lambda r: (r['beans_kg'] or 0) > 1, 1500, 'máy tự gia nhiệt + nạp')
        kiem('máy tự nạp (BT lúc nạp %s °C)' % (r and r['bt']), r is not None)
        if r is None:
            return
        t_nap = r['t_ms']
        chup('5_sau-nap')
        roast(t_nap)
        cho(lambda r: (r['beans_kg'] or 0) < 1 and r['W40001'] == 0, 90, 'xả + kết thúc mẻ')
        chup('8_sau-xa')
        cho(lambda r: False, 260, 'làm nguội')
        f = '%s/%d.csv' % (FW_SD, O)
        moi = os.path.exists(f) and os.path.getmtime(f) >= time.time() - 3600
        kiem('hồ sơ %d.csv ghi mới trên thẻ SD ảo' % O, moi, f)
        if moi:
            import shutil
            shutil.copy2(f, '%s/ho-so_%d.csv' % (PHIEN, O))
        vao_ho_so()
        time.sleep(1.0)
        chup('9_man-ho-so-cuoi')
        kiem('tên ô %d sau mẻ' % O, doc_chuoi('$M%d' % (100 + 30 * (O - 1))) == TEN, doc_chuoi('$M%d' % (100 + 30 * (O - 1))))
    finally:
        try:
            chup('cuoi')
        finally:
            C.tat()
        json.dump({'kq': KQ, 'su_kien': SK}, open(PHIEN + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('KET QUA rang_colombia: %d/%d dat · %s' % (sum(1 for x in KQ if x['dat']), len(KQ), PHIEN))


def ff(t):
    """Lịch gas dự tính ($M36, %) theo giây sau nạp — rút từ lượt 1: gas đặt 45–55 cho 150 °C lúc 6:00; 30–37 chỉ được ~6,7 °C/phút
    quanh 155–165 °C nên đoạn DE -> FCs (8 °C/phút) cần ~55, đoạn FCs -> xả (10 °C/phút ở 190–210 °C) cần nhiều hơn."""
    return 55 if t < 360 else (58 if t < 660 else 72)


def roast(t_nap):
    """Thợ bám đường mục tiêu bằng nút gas ±: lịch gas dự tính + PI theo sai lệch BT (xem ff)."""
    gas, lich, moc, chot_moc, t_chinh, tich = 60, [], None, {}, 0.0, 0.0
    dat_gas(gas)
    su_kien('sau nạp: gas %d %%' % gas)
    while True:
        r = chot(giay=(sim().get('t_ms', t_nap) - t_nap) / 1000.0, gas=gas)
        t, bt = r['giay'], r['bt'] or 0
        lich.append((t, bt))
        if moc is None and t >= 90:
            moc = [(t, bt)] + [m for m in MOC if m[0] > t]
            su_kien('bắt đầu bám đường từ %.0f s, BT %.1f' % (t, bt))
        for ten, (tm, _) in (('6:00', MOC[1]), ('11:00', MOC[2])):
            if t >= tm and ten not in chot_moc:
                chot_moc[ten] = bt
                su_kien('phút %s: BT %.1f °C' % (ten, bt))
                chup('6_phut-%s' % ten.replace(':', ''))
        if (t >= MOC[3][0] - 5 and bt >= XA - 0.3) or t >= MOC[3][0] + 25 or bt >= XA + 3:
            chup('7_truoc-xa')
            cham(L['dock'][2], 1.0)
            su_kien('THỢ BẤM XẢ ở %d:%02d, BT %.1f °C' % (int(t) // 60, int(t) % 60, bt))
            kiem('xả ở 13:00 ± 25 s, BT 210 ± 3 °C', abs(t - MOC[3][0]) <= 25 and abs(bt - XA) <= 3, '%.0f s · %.1f °C' % (t, bt))
            for ten, v in chot_moc.items():
                muc = DE if ten == '6:00' else FCS
                kiem('phút %s BT %.1f (mục tiêu %d ± 3)' % (ten, v, muc), abs(v - muc) <= 3, v)
            return
        if moc is not None and t - t_chinh >= 6:
            # lượt 1 (2148): chỉ so RoR cần/thật -> hạ gas quá tay giữa mẻ (30 % lúc 6:30), 11:00 thiếu 12,6 °C.
            # Lượt 2: lịch gas dự tính (học từ lượt 1) + PI theo sai lệch BT so với đường mục tiêu, mỗi 6 s đổi tối đa ±4 %.
            sai = muc_tieu(t, moc) - bt
            tich = max(-400.0, min(400.0, tich + sai * (t - t_chinh)))
            t_chinh = t
            muon = ff(t) + 2.0 * sai + 0.02 * tich
            gas = max(25, min(100, gas + max(-4, min(4, round(muon - gas)))))
            dat_gas(gas)
        time.sleep(1.5)


if __name__ == '__main__':
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'me'
    if lenh == 'kham':
        kham()
    else:
        me()
