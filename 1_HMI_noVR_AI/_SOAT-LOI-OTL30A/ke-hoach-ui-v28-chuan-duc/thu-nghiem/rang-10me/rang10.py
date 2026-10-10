# -*- coding: utf-8 -*-
"""L47 (07/10/2026, chủ máy: "rang 5 mẻ manual lưu chương trình, rồi dùng 1 trong các hồ sơ đó rang auto liên tiếp 5 mẻ").
Trọn hệ trên máy tính: HMIApp chạy bản AP4G + BOARD ẢO chạy chính firmware FW-01 (tools/fw_sim, thêm phễu nguồn trên cân + máy hút
liệu + hệ số chạy nhanh OTL_SIM_TOC). Thao tác như người: CHẠM nút trên HMI; đổ hạt tay lên phễu (lệnh máy ảo 'set hopper_kg');
thợ dịch vụ cài số mẻ lặp $M11 (màn 25 cần quyền dịch vụ). Mỗi 2 s ghi log.csv: nhiệt / gas / gió / hạt / phễu / cân / relay của máy
ảo + W40001, W40022, W40023, W40016, W40119, W40041 (mã trạng thái), $M36 + kiểm ô gương $9xx = coil B (L46).
    python rang10.py thuong 1          # thử 1 mẻ rang thường lưu vào ô hồ sơ 1
    python rang10.py het               # 5 mẻ thường (ô 1…5, gas khác nhau) rồi 5 mẻ tự động liên tiếp theo hồ sơ 3
    -> thu-nghiem/rang-10me/<phiên>/ (log.csv, su-kien.txt, ảnh, ket-qua.json)"""
import csv, json, os, shutil, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
AP4 = os.path.dirname(HERE) + '/AP4'
sys.path.insert(0, AP4)
TOC = float(os.environ.get('OTL_SIM_TOC') or 4)
os.environ['OTL_SIM_TOC'] = str(TOC)                                 # board ảo (tiến trình con) đọc biến này
import kiem_be as KB  # noqa: E402
import ui_macro28 as MC  # noqa: E402
import ui_guard2 as G  # noqa: E402

C, T3, t_exact, tam, L = KB.C, KB.T3, KB.t_exact, KB.tam, KB.L
FW = 'F:/Project/100_OTL_06ALS - CMS - Cacao/tools/fw_sim'
SD = FW + '/sdcard'
PHIEN = HERE + '/' + time.strftime('%y%m%d-%H%M')
GAS = {1: 50, 2: 55, 3: 60, 4: 55, 5: 50}                            # gas thợ đặt sau nạp, mỗi mẻ một mức
BT_XA = {1: 203, 2: 205, 3: 207, 4: 205, 5: 203}                     # thợ bấm xả khi BT tới (°C)
OK_HOP = (280, 336, 440, 406)
KQ, SK = [], []
BAN = json.load(open(AP4 + '/dung_AP4G.json', encoding='utf-8'))['ban']
S_EL = G.chup(BAN)[0]['el']
GAS_CONG, GAS_TRU = S_EL[('2', '126')]['hop'], S_EL[('2', '127')]['hop']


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


COT = ['t', 'bt', 'et', 'gas_pct', 'air_pct', 'flame', 'beans_kg', 'hopper_kg', 'source_kg', 'feeder', 'rl_charge', 'rl_drop', 'rl_cool',
       'W40001', 'W40022', 'W40023', 'W40016', 'W40119', 'W40041', '$M36', 'guong_sai']
_ghi = None
_mat = 0
LECH = []


def chot():
    """Một dòng log: máy ảo + HMI + kiểm ô gương."""
    global _ghi, _mat
    s = sim()
    _mat = 0 if s else _mat + 1
    if _mat >= 8:
        raise SystemExit('MÁY ẢO KHÔNG TRẢ LỜI 8 lần liền — board ảo đã thoát/sập (xem tools/fw_sim/log, dòng [SAP])')
    w = {a: doc(a) for a in ('W40001', 'W40022', 'W40023', 'W40016', 'W40119', 'W40041', '$M36')}
    sai = [n for n in MC.CO_HMI_L46 if doc('B%d' % n) != doc('$%d' % (920 + n))]
    if sai:
        LECH.append((time.strftime('%H:%M:%S'), sai))
    r = {'t': time.strftime('%H:%M:%S'), 'bt': s.get('bt'), 'et': s.get('et'), 'gas_pct': s.get('gas_pct'), 'air_pct': s.get('air_pct'),
         'flame': s.get('flame'), 'beans_kg': s.get('beans_kg'), 'hopper_kg': s.get('hopper_kg'), 'source_kg': s.get('source_kg'),
         'feeder': s.get('feeder'), 'rl_charge': (s.get('rl') or {}).get('charge'), 'rl_drop': (s.get('rl') or {}).get('drop'),
         'rl_cool': (s.get('rl') or {}).get('cool'), 'guong_sai': ','.join(map(str, sai))}
    r.update(w)
    if _ghi is None:
        f = open(PHIEN + '/log.csv', 'w', newline='', encoding='utf-8')
        _ghi = (f, csv.DictWriter(f, COT))
        _ghi[1].writeheader()
    _ghi[1].writerow(r)
    _ghi[0].flush()
    return r


def cho(dk, giay, ten, nhip=2.0):
    """Chờ tới khi dk(r) đúng (r = dòng log), tối đa giay giây THẬT. Trả dòng cuối hoặc None khi hết giờ."""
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


def cham(h, cho_=1.5):
    C.cham(*tam(h), cho=cho_)


def chup(ten):
    return C.chup(PHIEN, ten)


def ve_man2():
    cham(L['ve'], 1.5)
    if doc('W40022') != 2:
        C.man(2, 1.5)


def chon_ho_so(n):
    cham(L['nav'][1], 2.0)
    if n > 10:
        cham(L['trang-sau'], 2.0)
    i = (n - 1) % 10
    x, y = L['hs.cot'][i // 5], L['hs.dong'][i % 5]
    cham((x, y, x + 70, y + 70), 2.0)
    chup('chon-ho-so-%d' % n)


def dat_che_do(tu_dong):
    if doc('W40023') != tu_dong:
        cham(L['che-do'], 2.0)
        cham(OK_HOP, 2.5)
    su_kien('chế độ W40023 = %s (mong %s)' % (doc('W40023'), tu_dong))


def dat_gas(muc):
    for _ in range(30):
        g = doc('$M36')
        if g == muc:
            break
        cham(GAS_CONG if g < muc else GAS_TRU, 0.6)
    su_kien('gas đặt $M36 = %s (mong %s)' % (doc('$M36'), muc))


def me_thuong(k):
    """Rang thường lưu vào ô hồ sơ k: chọn ô -> RANG THƯỜNG -> START -> Ghi đè -> máy tự gia nhiệt, tự nạp -> thợ đặt gas ->
    thợ bấm Xả khi BT tới mức -> làm nguội -> hồ sơ k.csv trên thẻ."""
    su_kien('==== MẺ THƯỜNG %d (gas %d %%, xả %d °C)' % (k, GAS[k], BT_XA[k]))
    s = sim()
    if (s.get('hopper_kg') or 0) < 25:
        sim('set hopper_kg 30')
        su_kien('thợ đổ 30 kg lên phễu máy rang')
    ve_man2()
    dat_che_do(0)
    chon_ho_so(k)
    ve_man2()
    t0 = time.time()
    cham(L['start'], 2.5)
    if doc('W40001') != 1:
        chup('m%d_hop-ghi-de' % k)
        cham(L['hop.dong-y'], 2.5)
    r = cho(lambda r: r['W40001'] == 1, 15, 'START')
    kiem('mẻ %d: START + Ghi đè -> W40001 = 1, ô hồ sơ W40016 = %s' % (k, doc('W40016')), r is not None, doc('W40016'))
    if r is None:
        return False
    r = cho(lambda r: (r['beans_kg'] or 0) > 1, 900, 'máy tự nạp')
    kiem('mẻ %d: máy tự gia nhiệt và nạp (BT lúc nạp %s)' % (k, r and r['bt']), r is not None)
    if r is None:
        return False
    chup('m%d_sau-nap' % k)
    time.sleep(8)
    dat_gas(GAS[k])
    r = cho(lambda r: (r['bt'] or 0) >= BT_XA[k], 1500, 'BT tới mức xả')
    chup('m%d_truoc-xa' % k)
    cham(L['dock'][2], 2.0)                                           # thợ bấm Mở cửa trống (xả)
    r2 = cho(lambda r: (r['beans_kg'] or 0) < 1 and r['W40001'] == 0, 60, 'xả + kết thúc mẻ')
    kiem('mẻ %d: thợ bấm Xả ở BT %s -> hạt ra, W40001 = 0 (%.0f s thật)' % (k, r and r['bt'], time.time() - t0), r2 is not None)
    chup('m%d_sau-xa' % k)
    cho(lambda r: False, 300 / TOC + 10, 'làm nguội')               # làm nguội $M22 = 240 s máy
    f = '%s/%d.csv' % (SD, k)
    moi = os.path.exists(f) and os.path.getmtime(f) >= t0
    dong = sum(1 for _ in open(f, encoding='utf-8', errors='replace')) if moi else 0
    kiem('mẻ %d: hồ sơ %d.csv ghi mới trên thẻ (%d dòng)' % (k, k, dong), moi and dong > 60, f)
    if moi:
        shutil.copy2(f, '%s/ho-so_%d.csv' % (PHIEN, k))
    return bool(r2)


def tu_dong(n_ho_so=3, so_me=5):
    su_kien('==== %d MẺ TỰ ĐỘNG liên tiếp theo hồ sơ %d' % (so_me, n_ho_so))
    ve_man2()
    cham(L['nav'][1], 2.0)
    cham(L['lam-moi'], 6.0)                                           # quét lại thẻ SD
    chon_ho_so(n_ho_so)
    ve_man2()
    C.ghi('$M11', so_me)                                              # thợ dịch vụ: số mẻ lặp (màn 25, quyền dịch vụ)
    C.ghi('$M33', 1)                                                  # hút liệu tự động bật (công tắc màn 1)
    sim('set source_kg 300')
    if (sim().get('hopper_kg') or 0) < 25:
        sim('set hopper_kg 30')
        su_kien('thợ đổ 30 kg cho mẻ đầu; phễu nguồn trên cân 300 kg')
    dat_che_do(1)
    su_kien('W40119 (hồ sơ hợp lệ) = %s, $M11 = %s, $M33 = %s' % (doc('W40119'), doc('$M11'), doc('$M33')))
    chup('tu-dong_truoc-start')
    t0 = time.time()
    cham(L['start'], 3.0)
    r = cho(lambda r: r['W40001'] == 1, 15, 'START tự động')
    kiem('tự động: START -> W40001 = 1', r is not None)
    if r is None:
        return
    nap = xa = 0
    trong_long = False
    while time.time() - t0 < so_me * 1500 / TOC * 1.6 + 300:
        r = chot()
        co = (r['beans_kg'] or 0) > 1
        if co and not trong_long:
            nap += 1
            su_kien('NẠP mẻ tự động %d (BT %s, phễu còn %s kg, cân %s kg)' % (nap, r['bt'], r['hopper_kg'], r['source_kg']))
            chup('td%d_nap' % nap)
        if trong_long and not co:
            xa += 1
            su_kien('XẢ mẻ tự động %d (BT %s)' % (xa, r['bt']))
            chup('td%d_xa' % xa)
        trong_long = co
        if r['W40041'] and r['W40041'] >= 400:
            su_kien('MÃ LỖI %s' % r['W40041'])
        if xa >= so_me and r['W40001'] == 0:
            break
        time.sleep(2.0)
    kiem('tự động: %d lần nạp, %d lần xả (mong %d), W40001 cuối = %s, %.0f phút thật' % (nap, xa, so_me, doc('W40001'), (time.time() - t0) / 60),
         nap == so_me and xa == so_me and doc('W40001') == 0)


def main():
    os.makedirs(PHIEN, exist_ok=True)
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'het'
    b = t_exact.dpa_build(BAN)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    su_kien('phiên %s · bản %s · board ảo chạy nhanh x%.0f' % (os.path.basename(PHIEN), os.path.basename(BAN), TOC))
    C.STATE = '_rang10'
    C.bat(b['build'], firmware=True, m_profile=True)
    try:
        time.sleep(6)
        ve_man2()
        su_kien('máy ảo: %s' % sim())
        if lenh == 'thuong':
            me_thuong(int(sys.argv[2]))
        else:
            for k in range(1, 6):
                me_thuong(k)
            tu_dong(3, 5)
    finally:
        try:
            chup('cuoi')
        finally:
            C.tat()
    kiem('ô gương $9xx = coil B suốt phiên (%d lần lệch)' % len(LECH), not LECH, LECH[:5])
    json.dump({'kq': KQ, 'su_kien': SK, 'lech_guong': LECH}, open(PHIEN + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KET QUA rang10 (%s): %d/%d dat · %s' % (lenh, sum(1 for x in KQ if x['dat']), len(KQ), PHIEN))


if __name__ == '__main__':
    main()
