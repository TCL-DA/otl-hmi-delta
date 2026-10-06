# -*- coding: utf-8 -*-
"""AP0 - CHAY cac ban thu tren HMIApp (bo mo phong) va DO bang script.
   python chay_T.py <ma>      (ma: DASH FONT ARC POS SVG BTN ALM SCRIM ...)
   Ket qua: thu-nghiem/T-<ma>/*.png + ket-qua.json.  Bo nho $M rieng 'v28-thu', xoa khi xong."""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
MCP = 'F:/Project/112_Quanly/mcp-dpa'
sys.path.insert(0, MCP)
sys.path.insert(0, MCP + '/emu')
import t_emu as M
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
BUILDS = MCP + '/emu/builds/'
STATE = 'v28-thu'
NEN = (236, 237, 239)


def meta(ma):
    return json.load(open('%s/OTL30A-T-%s.json' % (HERE, ma), encoding='utf-8'))


def thu_muc(ma):
    d = '%s/T-%s' % (HERE, ma)
    os.makedirs(d, exist_ok=True)
    return d


def bat(build, firmware=False, m_profile=False):
    b = build if os.path.isdir(build) else BUILDS + build
    r = M.emu_start(build=b, firmware=firmware, m_profile=m_profile, fresh_state=True, state=STATE)
    time.sleep(3.0)
    return r


def tat():
    try:
        M.emu_stop()
    finally:
        try:
            M.emu_state(action='reset', state=STATE)
        except Exception as e:      # noqa: BLE001
            print('  (khong xoa duoc state: %s)' % e)


def man(n, cho=1.5):
    M.emu_screen(n)
    time.sleep(cho)


def ghi(addr, vals):
    M.emu_write(addr, vals if isinstance(vals, (list, tuple)) else [vals])


def doc(addr, n=1):
    return M.emu_read(addr, n)['values']


def chup(d, ten):
    p = '%s/%s.png' % (d, ten)
    M.emu_shot(p)
    return Image.open(p).convert('RGB')


def toi(px, nguong=128):
    r, g, b = px
    return (r * 299 + g * 587 + b * 114) // 1000 < nguong


def khac_nen(px, nen=NEN, do_lech=10):
    return max(abs(px[0] - nen[0]), abs(px[1] - nen[1]), abs(px[2] - nen[2])) > do_lech


def doan_theo(im, x0, x1, y0, y1, ham):
    """Nhu doan_chay nhung dung ham nhan dang diem 'co net' tuy chon (vd net trang tren nen xam)."""
    px = im.load()
    cot, day = [], 0
    for x in range(x0, x1):
        n = sum(1 for y in range(y0, y1) if ham(px[x, y]))
        cot.append(n > 0)
        day = max(day, n)
    runs, cur, dem = [], cot[0], 0
    for c in cot:
        if c == cur:
            dem += 1
        else:
            runs.append((cur, dem))
            cur, dem = c, 1
    runs.append((cur, dem))
    return runs, day


def phong(im, hop, he_so, duong_ra):
    c = im.crop(hop)
    c = c.resize((c.width * he_so, c.height * he_so), Image.NEAREST)
    c.save(duong_ra)
    return duong_ra


def luu_kq(d, kq):
    json.dump(kq, open('%s/ket-qua.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


# ------------------------------------------------------------------ T-DASH
def doan_chay(im, x0, x1, y0, y1):
    """Theo chieu ngang: cot nao co diem toi trong dai [y0,y1) -> day do dai (bat, tat, bat, ...) + be day net."""
    px = im.load()
    cot = []
    day = 0
    for x in range(x0, x1):
        n = sum(1 for y in range(y0, y1) if toi(px[x, y]))
        cot.append(n > 0)
        day = max(day, n)
    runs = []
    cur, dem = cot[0], 0
    for c in cot:
        if c == cur:
            dem += 1
        else:
            runs.append((cur, dem))
            cur, dem = c, 1
    runs.append((cur, dem))
    return runs, day


def loai_net(runs):
    bat_ = [n for c, n in runs if c]
    tat_ = [n for c, n in runs[1:-1] if not c]
    if not bat_:
        return 'KHONG VE', {}
    if len(bat_) == 1 and not tat_:
        return 'lien', {'bat': bat_[0]}
    ds = sorted(set(bat_[1:-1] or bat_))
    tt = {'so_doan': len(bat_), 'bat': sorted(set(bat_))[:6], 'tat': sorted(set(tat_))[:6]}
    if len(ds) >= 2 and max(ds) >= 3 * max(1, min(ds)):
        return 'dut-cham', tt
    if max(ds) <= 3:
        return 'cham', tt
    return 'dut', tt


def do_dash():
    ma = 'DASH'
    d, m = thu_muc(ma), meta(ma)['ghi_chu']
    bat('OTL30A-T-DASH')
    kq = {'duong': [], 'linestyle': [], 'chu_nhat': []}
    try:
        man(90)
        im = chup(d, 'man90')
        for nhom in ('duong', 'linestyle'):
            for e in m[nhom]:
                runs, day = doan_chay(im, e['x'], e['x'] + e['w'], e['y'] - 4, e['y'] + 9)
                loai, tt = loai_net(runs)
                r = dict(e, loai=loai, be_day_px=day, **tt)
                kq[nhom].append(r)
                print('%-9s %-22s -> %-9s day %d px  %s' % (nhom, e.get('hex', 'LineStyle=%s' % e.get('LineStyle')), loai, day, tt))
        for e in m['chu_nhat']:
            runs, day = doan_chay(im, e['x'] + 12, e['x'] + e['w'] - 12, e['y'] - 3, e['y'] + 5)      # canh tren
            loai, tt = loai_net(runs)
            kq['chu_nhat'].append(dict(e, loai=loai, be_day_px=day, **tt))
            print('chu nhat  BdrDashType=%s -> %-9s day %d px  %s' % (e['BdrDashType'], loai, day, tt))
        phong(im, (30, 20, 600, 280), 2, '%s/zoom_duong_tren.png' % d)
        phong(im, (30, 270, 600, 540), 2, '%s/zoom_duong_duoi.png' % d)
        phong(im, (630, 20, 1000, 580), 2, '%s/zoom_phai.png' % d)
    finally:
        tat()
    luu_kq(d, kq)


def do_dash2():
    ma = 'DASH2'
    d, m = thu_muc(ma), meta(ma)['ghi_chu']
    bat('OTL30A-T-DASH2')
    kq = {'luoi': [], 'huong': []}
    try:
        man(90)
        im = chup(d, 'man90')
        for e in m['luoi']:
            # canh tren cua chu nhat (bo 2 goc bo): tim hang co net toi trong 4 px dau
            runs, day = doan_chay(im, e['x'] + 18, e['x'] + e['w'] - 18, e['y'] - 2, e['y'] + 4)
            loai, tt = loai_net(runs)
            kq['luoi'].append(dict(e, loai=loai, be_day_px=day, **tt))
        for bd in sorted(set(e['BdrDashType'] for e in kq['luoi'])):
            print('BdrDashType=%d: %s' % (bd, ' | '.join('BT%d:%s' % (e['BorderType'], e['loai']) for e in kq['luoi'] if e['BdrDashType'] == bd)))
        px = im.load()
        for e in m['huong']:
            # hinh dang duong trong o 100x100: diem co net o 4 goc + giua
            pts = [(x, y) for x in range(e['x'] - 4, e['x'] + e['w'] + 4) for y in range(e['y'] - 4, e['y'] + e['h'] + 4) if khac_nen(px[x, y])]
            if pts:
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                bb = (min(xs) - e['x'], min(ys) - e['y'], max(xs) - e['x'], max(ys) - e['y'])
            else:
                bb = None
            kq['huong'].append(dict(e, so_diem=len(pts), hop_net=bb))
            print('byte cao %d: %d diem, hop net (so voi goc phan tu) %s' % (e['byte_cao'], len(pts), bb))
        phong(im, (0, 0, 520, 410), 2, '%s/zoom_luoi_trai.png' % d)
        phong(im, (480, 0, 880, 410), 2, '%s/zoom_luoi_phai.png' % d)
    finally:
        tat()
    luu_kq(d, kq)


def hop_muc(im, hop, ham=toi):
    """Hop bao cua 'muc' (diem toi) trong vung hop=(x0,y0,x1,y1) + so diem + do rong net ngang trung vi."""
    px = im.load()
    x0, y0, x1, y1 = hop
    xs, ys, n, runs = [], [], 0, []
    for y in range(y0, y1):
        dai = 0
        for x in range(x0, x1):
            if ham(px[x, y]):
                xs.append(x)
                ys.append(y)
                n += 1
                dai += 1
            elif dai:
                runs.append(dai)
                dai = 0
        if dai:
            runs.append(dai)
    if not n:
        return None
    runs.sort()
    return {'x0': min(xs), 'y0': min(ys), 'x1': max(xs), 'y1': max(ys), 'rong': max(xs) - min(xs) + 1, 'cao': max(ys) - min(ys) + 1,
            'so_diem': n, 'net_trung_vi': runs[len(runs) // 2], 'so_mau': None}


def so_mau(im, hop):
    c = im.crop(hop)
    return len(set(c.getdata()))


def do_font(them_font=None):
    ma = 'FONT'
    d, m = thu_muc(ma), meta(ma)['ghi_chu']
    nhan = 'mac-dinh'
    if them_font:
        import otl_emu as E
        os.environ['OTL_EMU_FONT_ALLOW'] = ','.join(E.FONT_ALLOW + them_font)
        nhan = 'them-font'
    bat('OTL30A-T-FONT')
    kq = {'che_do_font_mo_phong': nhan, 'font': [], 'dam': [], 'so': []}
    try:
        man(90)
        ghi('W40061', 2150)
        time.sleep(1.5)
        im = chup(d, 'man90_%s' % nhan)
        for e in m['font']:
            h = hop_muc(im, (e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h']))
            kq['font'].append(dict(e, muc=h))
            print('font %-20s muc: %s' % (e['font'], h and (h['rong'], h['cao'], h['so_diem'], h['net_trung_vi'])))
        for nhom in ('dam', 'so'):
            for e in m[nhom]:
                hop = (e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h'])
                h = hop_muc(im, hop)
                kq[nhom].append(dict(e, muc=h, so_mau=so_mau(im, hop)))
                print('%-28s co %d dam %d -> rong %s cao %s net %s diem %s mau %d' % (
                    e['loai'], e['co'], e['dam'], h and h['rong'], h and h['cao'], h and h['net_trung_vi'], h and h['so_diem'], so_mau(im, hop)))
        phong(im, (0, 0, 1024, 125), 2, '%s/zoom_font_1_%s.png' % (d, nhan))
        phong(im, (0, 105, 1024, 246), 2, '%s/zoom_font_2_%s.png' % (d, nhan))
        im.crop((0, 246, 1024, 600)).save('%s/vung_dam_%s.png' % (d, nhan))
    finally:
        tat()
    json.dump(kq, open('%s/ket-qua_%s.json' % (d, nhan), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def do_font2():
    do_font(['Bahnschrift', 'Noto Sans', 'DeltaSans', 'DeltaSans SemiBold'])


def ghep(ra, cot, cap, cat=None, he_so=1.0):
    """cap = [(nhan, duong dan anh)] -> mot to anh."""
    from PIL import ImageDraw, ImageFont
    ims = []
    for nhan, p in cap:
        im = Image.open(p).convert('RGB')
        if cat:
            im = im.crop(cat)
        if he_so != 1.0:
            im = im.resize((int(im.width * he_so), int(im.height * he_so)), Image.NEAREST if he_so >= 1 else Image.LANCZOS)
        ims.append((nhan, im))
    w, h = max(i.width for _, i in ims), max(i.height for _, i in ims)
    rows = (len(ims) + cot - 1) // cot
    try:
        f = ImageFont.truetype('arial.ttf', 18)
    except OSError:
        f = ImageFont.load_default()
    sheet = Image.new('RGB', (cot * w + (cot + 1) * 8, rows * (h + 28) + 8), (40, 40, 40))
    dr = ImageDraw.Draw(sheet)
    for i, (nhan, im) in enumerate(ims):
        x, y = 8 + (i % cot) * (w + 8), 8 + (i // cot) * (h + 28)
        dr.text((x, y), nhan, fill=(255, 255, 255), font=f)
        sheet.paste(im, (x, y + 24))
    sheet.save(ra)
    return ra


def do_arc():
    ma = 'ARC'
    d, m = thu_muc(ma), meta(ma)['ghi_chu']
    bat('OTL30A-T-ARC')
    kq = {'gia_tri': {}}
    try:
        man(90)
        anh = {}
        for v in (0, 25, 50, 75, 100):
            for a in ('$940', '$941', '$942', '$943'):
                ghi(a, v)
            time.sleep(1.5)
            anh[v] = chup(d, 'v%03d' % v)
        e = m['pie_13_2']
        hop = (e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h'])
        p0 = anh[0].crop(hop).load()
        for v in (0, 25, 50, 75, 100):
            pv = anh[v].crop(hop)
            px = pv.load()
            mau = {}
            for y in range(pv.height):
                for x in range(pv.width):
                    c = px[x, y]
                    if khac_nen(c):
                        mau[c] = mau.get(c, 0) + 1
            top = sorted(mau.items(), key=lambda kv: -kv[1])[:4]
            doi = sum(1 for y in range(pv.height) for x in range(pv.width) if px[x, y] != p0[x, y])
            kq['gia_tri'][v] = {'mau_chinh': [(list(c), n) for c, n in top], 'diem_doi_so_voi_0': doi}
            print('gia tri %3d: mau chinh %s | diem doi so voi 0: %d' % (v, top, doi))
        ghep('%s/to_5-gia-tri.png' % d, 3, [('gia tri %d' % v, '%s/v%03d.png' % (d, v)) for v in (0, 25, 50, 75, 100)],
             cat=(20, 20, 860, 500), he_so=0.5)
    finally:
        tat()
    luu_kq(d, kq)


def do_svg():
    ma = 'SVG'
    d, m = thu_muc(ma), meta(ma)['ghi_chu']
    bat('OTL30A-T-SVG')
    kq = {'nut': []}
    try:
        man(90)
        im = chup(d, 'man90')
        cap = []
        for e in m['nut']:
            hop = (e['x'] - 2, e['y'] - 2, e['x'] + e['canh'] + 2, e['y'] + e['canh'] + 2)
            c = im.crop(hop)
            px = c.load()
            dam = nhat = trung = 0
            for y in range(c.height):
                for x in range(c.width):
                    r, g, b = px[x, y]
                    l = (r * 299 + g * 587 + b * 114) // 1000
                    if l < 70:
                        dam += 1
                    elif l > 215:
                        nhat += 1
                    else:
                        trung += 1
            h = hop_muc(im, hop, ham=lambda p: toi(p, 200))
            r_ = dict(e, so_mau=len(set(c.getdata())), diem_dam=dam, diem_trung_gian=trung,
                      ti_le_trung_gian=round(trung / max(1, dam + trung), 3), hop_icon=h and (h['rong'], h['cao']))
            kq['nut'].append(r_)
            print('%-28s mau %-3d dam %-4d trung gian %-4d (%.0f %%) hop icon %s' % (
                e['ten'], r_['so_mau'], dam, trung, 100 * r_['ti_le_trung_gian'], r_['hop_icon']))
            p = '%s/icon_%s.png' % (d, e['ten'].split(':')[0])
            he = 8 if e['canh'] == 40 else 4
            cc = c.resize((c.width * he, c.height * he), Image.NEAREST)
            cc.save(p)
            cap.append((e['ten'], p))
        ghep('%s/to_icon_phong-to.png' % d, 3, cap)
    finally:
        tat()
    luu_kq(d, kq)


def do_btn():
    d = thu_muc('BTN')
    kq = {}
    cap = []
    for ma in ('BTN0', 'BTN'):
        m = meta(ma)['ghi_chu']
        bat('OTL30A-T-%s' % ma)
        try:
            man(90)
            im = chup(d, 'man90_%s' % ma)
            kq[ma] = {'ElementSmoothFont': m['ElementSmoothFont'], 'nut': []}
            for e in m['nut']:
                hop = (e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h'])
                c = im.crop(hop)
                mau = len(set(c.getdata()))
                h = hop_muc(im, hop, ham=lambda p: not toi(p, 128))          # chu trang tren nen den
                r = dict(e, so_mau=mau, muc=h and {'rong': h['rong'], 'cao': h['cao'], 'net': h['net_trung_vi'], 'diem': h['so_diem']})
                kq[ma]['nut'].append(r)
                print('%-5s %-40s mau %-3d chu: %s' % (ma, e['ten'], mau, r['muc']))
                p = '%s/nut_%s_%d.png' % (d, ma, len(kq[ma]['nut']))
                c.resize((c.width * 3, c.height * 3), Image.NEAREST).save(p)
                cap.append(('%s | %s' % ('lam muot' if m['ElementSmoothFont'] else 'khong lam muot', e['ten'][:26]), p))
        finally:
            tat()
    ghep('%s/to_nut.png' % d, 4, cap)
    luu_kq(d, kq)


def do_alm():
    ma = 'ALM'
    d = thu_muc(ma)
    bat('OTL30A-T-ALM')
    kq = {'buoc': []}
    try:
        man(90)
        # (ma ghi vao W40041, giay giu, ten anh)
        chuoi = [(21, 3, 'a_ma21'), (401, 3, 'b_ma401'), (23, 3, 'c_ma23'), (410, 3, None), (414, 3, 'd_ma410-roi-414'),
                 (999, 4, 'e_ma999-khong-co-dong'), (401, 3, 'f_ma401-lan2'), (0, 4, 'g_ma0')]
        cap = []
        for code, giu, ten in chuoi:
            ghi('W40041', code)
            time.sleep(giu)
            if ten:
                chup(d, ten)
                cap.append((ten, '%s/%s.png' % (d, ten)))
            kq['buoc'].append({'ma': code, 'giu_s': giu, 'anh': ten})
        ghep('%s/to_chuoi-ma.png' % d, 2, cap, he_so=0.62)
    finally:
        tat()
    luu_kq(d, kq)


def do_scrim():
    ma = 'SCRIM'
    d = thu_muc(ma)
    bat('OTL30A-T-SCRIM')
    kq = {}
    try:
        man(2)
        ghi('W40061', 1987)
        ghi('W40062', 2310)
        time.sleep(1.0)
        nen = chup(d, 'a_man2_truoc')
        ghi('W40201', 1)
        ghi('W40016', 1)
        time.sleep(1.0)
        kq['truoc_khi_bam'] = {'W40016': doc('W40016')[0], 'W40001': doc('W40001')[0], 'W40023': doc('W40023')[0], 'B3': doc('B3')[0]}
        M.emu_tap(969, 42)
        time.sleep(1.5)
        sau = chup(d, 'b_sau-khi-bam-START')
        kq['sau_khi_bam'] = {'W40151': doc('W40151')[0], 'W40001': doc('W40001')[0]}
        # so sanh ngoai vung hop thoai (312..712 x 190..410): diem lay mau tren nen
        pa, pb = nen.load(), sau.load()
        mau = []
        for (x, y) in [(60, 60), (400, 100), (860, 100), (870, 150), (100, 300), (500, 480), (900, 560), (50, 560), (760, 300)]:
            a, b = pa[x, y], pb[x, y]
            mau.append({'xy': [x, y], 'truoc': list(a), 'sau': list(b), 'ti_le': [round(b[i] / a[i], 2) if a[i] else None for i in range(3)]})
        kq['mau_diem'] = mau
        khac = sum(1 for y in range(0, 600, 4) for x in range(0, 1024, 4) if pa[x, y] != pb[x, y])
        kq['ti_le_diem_doi'] = round(khac / (150 * 256), 3)
        # vung ngoai hop thoai co con chi tiet cua man nen khong: do lech chuan cua do sang tren 1 dai
        import statistics
        dai_truoc = [sum(pa[x, 100]) / 3 for x in range(20, 800)]
        dai_sau = [sum(pb[x, 100]) / 3 for x in range(20, 800)]
        kq['do_lech_chuan_dai_y100'] = {'truoc': round(statistics.pstdev(dai_truoc), 1), 'sau': round(statistics.pstdev(dai_sau), 1)}
        for r in mau:
            print(r)
        print('ti le diem doi: %s | do lech chuan dai y=100: %s | %s' % (kq['ti_le_diem_doi'], kq['do_lech_chuan_dai_y100'], kq['sau_khi_bam']))
        ghep('%s/to_truoc-sau.png' % d, 2, [('truoc', '%s/a_man2_truoc.png' % d), ('sau khi bam START (mo man 16)', '%s/b_sau-khi-bam-START.png' % d)], he_so=0.6)
    finally:
        tat()
    luu_kq(d, kq)


def cham(x, y, cho=0.9):
    M.emu_tap(x, y)
    time.sleep(cho)


def do_mode():
    ma = 'MODE'
    d = thu_muc(ma)
    bat('OTL30A-T-MODE')
    kq = {}
    NUT_CHE_DO, START, OK_POPUP, CONG, TRU = (763, 17), (969, 42), (512, 350), (969, 489), (850, 489)

    def tt():
        return {'W40001': doc('W40001')[0], 'W40151': doc('W40151')[0], 'W40023': doc('W40023')[0], 'W40119': doc('W40119')[0],
                'W40008': doc('W40008')[0], 'B2': doc('B2')[0], 'B3': doc('B3')[0], 'B5': doc('B5')[0], 'B12': doc('B12')[0], 'B13': doc('B13')[0]}
    try:
        man(2)
        for a, v in (('W40001', 0), ('W40023', 0), ('W40119', 0), ('W40008', 0), ('W40015', 0), ('W40016', 0)):
            ghi(a, v)
        time.sleep(1.0)
        # ---------- (a) khoa doi che do bang coil rieng B12
        a = {'nghi': tt()}
        chup(d, 'a1_nghi')
        cham(*NUT_CHE_DO)
        a['sau_cham_khi_nghi'] = tt()
        chup(d, 'a2_sau-cham-khi-nghi')
        cham(*OK_POPUP)
        ghi('W40023', 0)
        time.sleep(0.6)
        ghi('W40001', 1)
        time.sleep(1.0)
        a['dang_co_me'] = tt()
        chup(d, 'a3_dang-co-me')
        cham(*NUT_CHE_DO)
        a['sau_cham_khi_co_me'] = tt()
        for b2 in (1, 0):
            ghi('B2', b2)
            time.sleep(0.6)
            cham(*NUT_CHE_DO)
            a['B2=%d_sau_cham' % b2] = tt()
        ghi('W40001', 0)
        time.sleep(0.8)
        a['ve_nghi'] = tt()
        kq['a'] = a
        kq['a']['DAT'] = (a['nghi']['B12'] == 0 and a['sau_cham_khi_nghi']['W40023'] == 1 and a['dang_co_me']['B12'] == 1
                          and a['sau_cham_khi_co_me']['W40023'] == 0 and a['B2=1_sau_cham']['W40023'] == 0 and a['B2=0_sau_cham']['W40023'] == 0)
        print('(a)', kq['a']['DAT'], {k: (v['W40023'], v['B12']) for k, v in a.items() if isinstance(v, dict)})
        # ---------- (b) an/hien theo B5
        b = {}
        ghi('W40061', 2150)
        for che_do in (0, 1):
            ghi('W40023', che_do)
            time.sleep(1.0)
            im = chup(d, 'b_che-do-%d' % che_do)
            h = hop_muc(im, (600, 2, 690, 32), ham=lambda p: khac_nen(p, (236, 237, 239), 40))
            b['W40023=%d' % che_do] = {'B5': doc('B5')[0], 'diem_khac_nen': h and h['so_diem']}
        ghi('W40023', 0)
        time.sleep(0.6)
        b['DAT'] = (b['W40023=0']['B5'] == 0 and not b['W40023=0']['diem_khac_nen'] and b['W40023=1']['B5'] == 1 and bool(b['W40023=1']['diem_khac_nen']))
        kq['b'] = b
        print('(b)', b)
        # ---------- (c2) khoa o gas theo W40015 qua coil phan chieu B13
        c = {}
        ghi('$M36', 40)
        time.sleep(0.5)
        ghi('W40015', 2)
        time.sleep(1.0)
        chup(d, 'c1_nguon-tu-dong')
        c['tu_dong'] = {'B13': doc('B13')[0], 'M36_truoc': doc('$M36')[0]}
        cham(*CONG)
        cham(*TRU)
        cham(*CONG)
        c['tu_dong']['M36_sau_3_lan_cham'] = doc('$M36')[0]
        ghi('W40015', 0)
        time.sleep(1.0)
        chup(d, 'c2_nguon-tho')
        c['tho'] = {'B13': doc('B13')[0], 'M36_truoc': doc('$M36')[0]}
        cham(*CONG)
        c['tho']['M36_sau_cham_cong'] = doc('$M36')[0]
        cham(*TRU)
        c['tho']['M36_sau_cham_tru'] = doc('$M36')[0]
        c['DAT'] = (c['tu_dong']['B13'] == 1 and c['tu_dong']['M36_sau_3_lan_cham'] == c['tu_dong']['M36_truoc'] and c['tho']['B13'] == 0
                    and c['tho']['M36_sau_cham_cong'] != c['tho']['M36_truoc'])
        kq['c2'] = c
        print('(c2)', c)
        # ---------- (e) macro C.5
        e = {}
        ghi('W40023', 1); ghi('W40119', 0); ghi('W40008', 0)
        time.sleep(1.0)
        e['e1_auto_chua_nap_truoc'] = tt()
        chup(d, 'e1_auto-chua-nap-ho-so')
        cham(*START)
        e['e1_sau_cham_START'] = tt()
        ghi('W40119', 1)
        time.sleep(1.0)
        e['e2_auto_da_nap_truoc'] = tt()
        cham(*START)
        e['e2_sau_cham_START'] = tt()
        ghi('W40008', 1)                      # cua xa mo trong luc me dang chay
        time.sleep(1.0)
        e['e3_dang_chay_cua_xa_mo'] = tt()
        chup(d, 'e3_dang-chay-cua-xa-mo')
        cham(*START)                          # bam DUNG
        e['e3_sau_cham_DUNG'] = tt()
        ghi('W40008', 0)
        time.sleep(1.0)
        cham(*START)
        e['e4_chay_lai'] = tt()
        ghi('W40119', 0)                      # ho so "mat" giua me
        time.sleep(2.0)
        e['e4_sau_khi_W40119_ve_0_2s'] = tt()
        cham(*START)
        e['e4_sau_cham_DUNG'] = tt()
        ghi('W40023', 0)
        time.sleep(1.0)
        cham(*OK_POPUP)                       # phong khi co popup
        e['e5_rang_thuong_truoc'] = tt()
        cham(*START)
        e['e5_sau_cham_START'] = tt()
        cham(*START)
        e['e5_sau_cham_DUNG'] = tt()
        e['DAT'] = (e['e1_auto_chua_nap_truoc']['B3'] == 1 and e['e1_sau_cham_START']['W40001'] == 0
                    and e['e2_auto_da_nap_truoc']['B3'] == 0 and e['e2_sau_cham_START']['W40001'] == 1
                    and e['e3_dang_chay_cua_xa_mo']['B3'] == 0 and e['e3_sau_cham_DUNG']['W40001'] == 0
                    and e['e4_chay_lai']['W40001'] == 1 and e['e4_sau_khi_W40119_ve_0_2s']['W40001'] == 1 and e['e4_sau_cham_DUNG']['W40001'] == 0
                    and e['e5_sau_cham_START']['W40001'] == 1 and e['e5_sau_cham_DUNG']['W40001'] == 0)
        kq['e'] = e
        for k, v in e.items():
            if isinstance(v, dict):
                print('  %-28s W40001=%s W40151=%s B3=%s B12=%s W40119=%s W40008=%s' % (k, v['W40001'], v['W40151'], v['B3'], v['B12'], v['W40119'], v['W40008']))
        print('(e)', e['DAT'])
        ghep('%s/to_a-c-e.png' % d, 2, [(t, '%s/%s.png' % (d, t)) for t in ('a1_nghi', 'a3_dang-co-me', 'c1_nguon-tu-dong', 'c2_nguon-tho',
                                                                        'e1_auto-chua-nap-ho-so', 'e3_dang-chay-cua-xa-mo')],
             cat=(560, 0, 1024, 600), he_so=0.8)
    finally:
        tat()
    luu_kq(d, kq)


def do_user():
    ma = 'USER'
    d = thu_muc(ma)
    bat('OTL30A-T-USER')
    kq = {'buoc': []}

    def doc_lua(ten):
        v = doc('$950', 6)
        ch = doc('$960', 8)
        s = ''.join(chr(w & 0xFF) + chr((w >> 8) & 0xFF) for w in ch).replace('\x00', '')
        r = {'buoc': ten, 'ret': v[0], 'level': v[1], 'do_dai_ten': v[2], 'ACCOUNT_LEVEL': v[3], 'ALARM_COUNT': v[4], 'nhip_dem': v[5], 'ten': s.strip(),
             'W40057': doc('W40057')[0]}
        kq['buoc'].append(r)
        print(r)
        return r
    try:
        man(2)
        time.sleep(3)
        r0 = doc_lua('khoi dong')
        time.sleep(2)
        r1 = doc_lua('2 s sau (nhip dem phai tang neu Lua dang chay)')
        kq['lua_dang_chay'] = r1['nhip_dem'] != r0['nhip_dem']
        kq['trang_thai_lua_60000'] = doc('$60000', 2) if False else None
        for cap in (1, 2, 3, 0):
            ghi('W40057', cap << 8)            # khoi dieu khien he thong: bit 8-11 = dat cap nguoi dung
            time.sleep(2.0)
            doc_lua('ghi W40057 = cap %d << 8' % cap)
        ghi('W40041', 401)
        time.sleep(3.0)
        doc_lua('W40041 = 401 (co canh bao dang hoat dong)')
        ghi('W40041', 0)
        time.sleep(3.0)
        doc_lua('W40041 = 0')
        # man 15 (dang nhap): chup de biet hop mat khau trong ra sao
        man(15)
        chup(d, 'man15_dang-nhap')
        M.emu_tap(512, 417)
        time.sleep(1.5)
        chup(d, 'man15_sau-khi-cham-LOGIN')
        doc_lua('sau khi cham TOUCH TO LOGIN')
    finally:
        tat()
    luu_kq(d, kq)


def do_user2():
    d = thu_muc('USER')
    bat('OTL30A-T-USER2')
    kq = {}
    try:
        man(2)
        time.sleep(4)
        v = doc('$950', 8)
        ch = doc('$960', 8)
        ten = ''.join(chr(w & 0xFF) + chr((w >> 8) & 0xFF) for w in ch).replace('\x00', '').strip()
        kq = {'ret': v[0], 'level': v[1], 'do_dai_ten': v[2], 'ACCOUNT_LEVEL': v[3], 'nhip_dem': v[5], 'ret_Add': v[6], 'ret_Login': v[7], 'ten_doc_tu_bo_nho': ten}
        im = chup(d, 'user2_man2')
        c = im.crop((540, 0, 830, 40))
        c.resize((c.width * 3, c.height * 3), Image.NEAREST).save('%s/user2_zoom_o-ten.png' % d)
        h = hop_muc(im, (560, 4, 690, 31))
        kq['o_hien_ten_co_muc'] = bool(h)
        print(kq)
    finally:
        tat()
    json.dump(kq, open('%s/ket-qua_user2.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def do_user3():
    d = thu_muc('USER')
    bat('OTL30A-T-USER3')
    kq = {}
    try:
        man(2)
        time.sleep(3)
        ch = doc('$960', 10)
        ten = ''.join(chr(w & 0xFF) + chr((w >> 8) & 0xFF) for w in ch).replace('\x00', '').strip()
        im = chup(d, 'user3_man2')
        c = im.crop((540, 0, 830, 40))
        c.resize((c.width * 3, c.height * 3), Image.NEAREST).save('%s/user3_zoom_o-ten.png' % d)
        h = hop_muc(im, (560, 4, 690, 31))
        kq = {'chuoi_trong_$960': ten, 'o_hien_ten_co_muc': bool(h), 'hop_muc': h and (h['rong'], h['cao'])}
        print(kq)
    finally:
        tat()
    json.dump(kq, open('%s/ket-qua_user3.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def do_cursor(giay=210):
    """T-CURSOR + T-CURVE trong cung mot phien: nap du lieu biet truoc vao bo dem lich su (B1 = 1), cham 5 vi tri X,
       doc gia tri con tro; sau do thu cac tu dieu khien do thi (W40052, W40053) xem co an/hien kenh khong."""
    ma = 'CURSOR'
    d = thu_muc(ma)
    bat('OTL30A-T-CURSOR')
    kq = {'nap': [], 'cham': [], 'curve': []}
    try:
        man(2)
        ghi('B1', 1)
        t0 = time.time()
        for t in range(giay):
            bt, et, ror, gas = 1000 + 5 * t, 2000 + 3 * t, 500 - t, (t % 100) * 10
            ghi('W40060', [1, bt, et, ror & 0xFFFF, 0, 0, 0, gas, t // 60, t % 60])
            kq['nap'].append([round(time.time() - t0, 2), t])
            while time.time() - t0 < t + 1:
                time.sleep(0.02)
        im = chup(d, 'a_sau-khi-nap')
        px = im.load()
        # cot co net XANH DUONG dam (duong BT, COLORREF 16711680 = (0,0,255)) trong vung ve
        cots = [x for x in range(46, 826) if any(px[x, y][2] > 200 and px[x, y][0] < 80 and px[x, y][1] < 80 for y in range(50, 480))]
        kq['duong_BT_cot'] = [min(cots), max(cots)] if cots else None
        print('duong BT nam o cot', kq['duong_BT_cot'], '| so cot:', len(cots))
        x0, x1 = (min(cots), max(cots)) if cots else (60, 800)
        truoc = doc('$961', 6)
        kq['truoc_khi_cham'] = truoc
        for pc in (5, 25, 50, 75, 95):
            x = int(x0 + (x1 - x0) * pc / 100)
            M.emu_tap(x, 260)
            time.sleep(1.2)
            v = doc('$961', 6)          # $961 gas, $964 RoR, $965 ET, $966 BT
            gas, ror, et, bt = v[0], v[3], v[4], v[5]
            ror = ror - 65536 if ror > 32767 else ror
            r = {'pc': pc, 'x': x, 'gas': gas, 'ror': ror, 'et': et, 'bt': bt,
                 't_theo_bt': (bt - 1000) / 5 if bt else None, 't_theo_et': (et - 2000) / 3 if et else None, 't_theo_ror': 500 - ror}
            r['khop_nhau'] = (bt > 0 and abs(r['t_theo_bt'] - r['t_theo_et']) < 0.01 and abs(r['t_theo_bt'] - r['t_theo_ror']) < 0.01
                              and gas == (int(r['t_theo_bt']) % 100) * 10)
            kq['cham'].append(r)
            print(r)
            chup(d, 'b_cham_%02d' % pc)
        ghep('%s/to_cham.png' % d, 2, [('cham %d %%' % p, '%s/b_cham_%02d.png' % (d, p)) for p in (5, 50, 95)] + [('truoc khi cham', '%s/a_sau-khi-nap.png' % d)],
             cat=(0, 0, 1024, 520), he_so=0.6)
        # ---------------- T-CURVE: tu dieu khien do thi
        goc = chup(d, 'c_goc')
        pg = goc.load()
        for addr, vals in (('W40052', [1, 2, 4, 8, 16, 255, 0]), ('W40053', [1, 2, 255, 0])):
            for v in vals:
                ghi(addr, v)
                time.sleep(1.2)
                im2 = chup(d, 'c_%s_%d' % (addr, v))
                p2 = im2.load()
                doi = sum(1 for y in range(48, 485, 2) for x in range(46, 826, 2) if p2[x, y] != pg[x, y])
                r = {'ghi': '%s = %d' % (addr, v), 'doc_lai': doc(addr)[0], 'diem_doi_trong_vung_ve': doi}
                kq['curve'].append(r)
                print(r)
    finally:
        tat()
    luu_kq(d, kq)


def do_cursor2():
    """So lop phu con tro GOC giua v26 (EnableAnchorLine=0) va ban thu (=1): cham vao do thi, do hop bao vung thay doi."""
    d = thu_muc('CURSOR')
    kq = {}
    for nhan, build in (('v26', 'OTL-30A-AI-1002-v26'), ('T-CURSOR', 'OTL30A-T-CURSOR')):
        bat(build)
        try:
            man(2)
            ghi('B1', 1)
            t0 = time.time()
            for t in range(45):
                ghi('W40060', [1, 1000 + 20 * t, 2000 + 10 * t, 300, 0, 0, 0, 400, 0, t])
                while time.time() - t0 < t + 1:
                    time.sleep(0.02)
            a = chup(d, 'd_%s_truoc' % nhan)
            M.emu_tap(62, 300)
            time.sleep(1.5)
            b = chup(d, 'd_%s_sau-cham' % nhan)
            pa, pb = a.load(), b.load()
            # bo qua cot so do nhiet ben phai (so doi theo thoi gian): chi xet vung do thi x<826
            diem = [(x, y) for y in range(0, 520) for x in range(0, 826) if pa[x, y] != pb[x, y]]
            tren = [(x, y) for x, y in diem if y < 75]
            duong = [(x, y) for x, y in diem if y >= 75]
            hop = lambda ps: [min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)] if ps else None
            kq[nhan] = {'so_diem_doi': len(diem), 'hop_vung_tren_y<75': hop(tren), 'so_diem_vung_tren': len(tren),
                        'hop_vung_duoi': hop(duong), 'so_diem_vung_duoi': len(duong), 'gia_tri_chep': doc('$961', 6)}
            print(nhan, kq[nhan])
            c = b.crop((0, 30, 830, 80))
            c.resize((c.width * 2, c.height * 2), Image.NEAREST).save('%s/d_%s_zoom-hang-tren.png' % (d, nhan))
        finally:
            tat()
    json.dump(kq, open('%s/ket-qua_lop-phu.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def hop_khac(a, b, vung=(0, 0, 1024, 600)):
    pa, pb = a.load(), b.load()
    xs, ys = [], []
    for y in range(vung[1], vung[3]):
        for x in range(vung[0], vung[2]):
            if pa[x, y] != pb[x, y]:
                xs.append(x)
                ys.append(y)
    return [min(xs), min(ys), max(xs), max(ys)] if xs else None


def do_kpd1():
    """Pha 1: ban phim so hien o dau - v26 (mac dinh) va ban thu T-KPD (dat KeyPadLeft/Top/Right/Bottom)."""
    d = thu_muc('KPD')
    kq = {}
    for nhan, build in (('v26', 'OTL-30A-AI-1002-v26'), ('T-KPD', 'OTL30A-T-KPD')):
        bat(build, m_profile=True)
        try:
            man(2)
            ghi('W40061', 2150)
            time.sleep(1.0)
            a = chup(d, '1_%s_truoc' % nhan)
            M.emu_tap(877, 41)                       # o nhap $M23 (833,16) 88x50
            time.sleep(1.5)
            b = chup(d, '1_%s_ban-phim' % nhan)
            kq[nhan] = {'hop_ban_phim': hop_khac(a, b), 'M23': doc('$M23')[0]}
            print(nhan, kq[nhan])
        finally:
            tat()
    json.dump(kq, open('%s/ket-qua_pha1.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ghep('%s/to_ban-phim.png' % d, 2, [('v26: ban phim mac dinh', '%s/1_v26_ban-phim.png' % d), ('T-KPD: KeyPad 60,120,420,560', '%s/1_T-KPD_ban-phim.png' % d)], he_so=0.6)


PHIM = {'1': (312, 252), '2': (412, 252), '3': (512, 252), 'DEL': (662, 252), '4': (312, 322), '5': (412, 322), '6': (512, 322),
        '7': (312, 390), '8': (412, 390), '9': (512, 390), 'CLR': (662, 390), '0': (412, 460), '.': (512, 460), 'ENT': (662, 460), 'X': (747, 120)}


def go(chuoi, ket='ENT'):
    cham(*PHIM['CLR'], cho=0.35)
    for ch in chuoi:
        cham(*PHIM[ch], cho=0.35)
    if ket:
        cham(*PHIM[ket], cho=0.9)


def do_kpd2():
    """Pha 2 (v26, ban phim mac dinh): don vi cua khoang nhap; o qua gioi han; PH-16 ($M32 toi da 7); PH-14 (sua moc DE -> $M4 = 0);
       PH-13 (xoa ho so -> xoa ten o 1)."""
    d = thu_muc('KPD')
    kq = {}
    bat('OTL-30A-AI-1002-v26', m_profile=True)
    try:
        man(2)
        time.sleep(1.0)
        # --- 1. $M23 (o 3+1, min 0 max 250): nhap 200 -> tho ?
        r = {'truoc': doc('$M23')[0]}
        cham(877, 41)
        go('200')
        r['sau_nhap_200'] = doc('$M23')[0]
        cham(877, 41)
        go('300')                       # vuot max 250
        time.sleep(0.5)
        chup(d, '2_M23_nhap-300')
        r['sau_nhap_300'] = doc('$M23')[0]
        cham(*PHIM['X'], cho=0.6)       # dong ban phim neu con mo
        cham(877, 41)
        go('25.5')
        r['sau_nhap_25.5'] = doc('$M23')[0]
        cham(*PHIM['X'], cho=0.6)
        kq['M23'] = r
        print('$M23:', r)
        # --- 2. $M32 (man 1, o 3+1, min 0 max 7) tren may 30 kg
        ghi('W40050', 1)
        time.sleep(1.5)
        r = {'truoc': doc('$M32')[0]}
        a = chup(d, '2_man1_truoc')
        cham(433, 258)
        b = chup(d, '2_M32_ban-phim')
        r['hop_ban_phim'] = hop_khac(a, b)
        go('30')
        time.sleep(0.5)
        chup(d, '2_M32_nhap-30')
        r['sau_nhap_30'] = doc('$M32')[0]
        cham(*PHIM['X'], cho=0.6)
        cham(433, 258)
        go('6.5')
        r['sau_nhap_6.5'] = doc('$M32')[0]
        cham(*PHIM['X'], cho=0.6)
        kq['M32'] = r
        print('$M32:', r)
        # --- 3. PH-14: sua moc DE cua ho so (man 6) -> $M4 ?
        man(6)
        ghi('$M4', 30)
        ghi('$M5', 30)
        time.sleep(0.8)
        r = {'M4_truoc': doc('$M4')[0], 'M5_truoc': doc('$M5')[0], 'W40107_truoc': doc('W40107')[0]}
        cham(839, 112)
        chup(d, '2_man6_DE_ban-phim')
        go('155')
        time.sleep(0.8)
        r.update({'M4_sau': doc('$M4')[0], 'M5_sau': doc('$M5')[0], 'W40107_sau': doc('W40107')[0]})
        cham(*PHIM['X'], cho=0.6)
        kq['PH14_sua_moc_DE'] = r
        print('PH-14:', r)
        # --- 4. PH-13: xoa ho so o 5 -> ten o nao bi xoa
        ghi('$M100', [0x4141, 0x4141, 0])            # ten o 1 = "AAAA"
        ghi('$M220', [0x4545, 0x4545, 0])            # ten o 5 = "EEEE"
        ghi('W40205', 1)
        ghi('W40016', 5)
        time.sleep(1.0)
        r = {'truoc': {'M100': doc('$M100', 2), 'M220': doc('$M220', 2), 'W40016': doc('W40016')[0], 'B4': doc('B4')[0]}}
        ghi('W40050', 8)                             # mo hop xoa (man phu 8) bang khoi dieu khien
        time.sleep(1.5)
        chup(d, '2_man8_hop-xoa')
        cham(433, 345)                               # nut "Delete | Dong y"
        time.sleep(1.5)
        r['sau'] = {'M100': doc('$M100', 2), 'M220': doc('$M220', 2), 'W40016': doc('W40016')[0], 'W40018': doc('W40018')[0]}
        chup(d, '2_sau-khi-xoa')
        kq['PH13_xoa_ho_so_o_5'] = r
        print('PH-13:', r)
    finally:
        tat()
    json.dump(kq, open('%s/ket-qua_pha2.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def do_kpd3():
    """Pha 3 (v26): lam lai phan $M32 cho dung (pha 2 bi hop 'Exceed the limit' chan); do hop bao ban phim + hop loi."""
    d = thu_muc('KPD')
    OK_LOI = (653, 368)
    kq = {}
    bat('OTL-30A-AI-1002-v26', m_profile=True)
    try:
        man(2)
        ghi('W40050', 1)
        time.sleep(1.5)
        r = {'truoc': doc('$M32')[0], 'W40084': doc('W40084')[0]}
        cham(433, 258)
        chup(d, '3_M32_ban-phim')
        go('30')
        time.sleep(0.6)
        chup(d, '3_M32_nhap-30')
        r['sau_nhap_30'] = doc('$M32')[0]
        cham(*OK_LOI, cho=0.6)
        cham(*PHIM['X'], cho=0.6)
        chup(d, '3_M32_sau-khi-dong')
        cham(433, 258)
        go('6.5')
        time.sleep(0.6)
        r['sau_nhap_6.5'] = doc('$M32')[0]
        cham(*OK_LOI, cho=0.4)
        cham(*PHIM['X'], cho=0.6)
        ghi('W40084', 3000)                 # can 30,00 kg (thang x100 nhu firmware gui)
        time.sleep(1.0)
        cham(433, 258)
        go('7')
        time.sleep(0.6)
        r['can_30kg_sau_nhap_7'] = doc('$M32')[0]
        cham(*OK_LOI, cho=0.4)
        cham(*PHIM['X'], cho=0.6)
        ghi('W40084', 40)                   # can 0,40 kg (x100) -> macro kep $M32 <= W40084 ?
        time.sleep(1.0)
        cham(433, 258)
        go('5')
        time.sleep(0.8)
        r['can_0.40kg_sau_nhap_5'] = doc('$M32')[0]
        r['W40124_den_can_thap_khi_W40084=40'] = doc('W40124')[0]
        cham(*OK_LOI, cho=0.4)
        cham(*PHIM['X'], cho=0.6)
        ghi('W40084', 300)                  # can 3,00 kg (x100)
        time.sleep(1.2)
        r['W40124_khi_W40084=300'] = doc('W40124')[0]
        chup(d, '3_man1_can-3kg')
        kq['M32'] = r
        print(r)
    finally:
        tat()
    json.dump(kq, open('%s/ket-qua_pha3.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ghep('%s/to_pha3.png' % d, 2, [(t, '%s/%s.png' % (d, t)) for t in ('3_M32_ban-phim', '3_M32_nhap-30', '3_M32_sau-khi-dong', '3_man1_can-3kg')], he_so=0.6)


def do_kpd4():
    """Pha 4 (v26): PH-12 - macro kep can dich va o hien khoi luong khi firmware gui W40084 thang x100. Khong cham thua."""
    d = thu_muc('KPD')
    kq = []
    bat('OTL-30A-AI-1002-v26', m_profile=True)
    try:
        man(2)
        ghi('W40050', 1)
        time.sleep(1.5)
        for tho, y_nghia in ((500, '5,00 kg neu thang x100 (firmware hien tai)'), (50, '0,50 kg neu x100 / 5,0 kg neu x10 (HMI gia dinh)')):
            ghi('W40084', tho)
            time.sleep(1.0)
            cham(433, 258)
            go('6.5')                          # 6,5 kg <= 7,0 nen duoc nhan; ban phim tu dong
            time.sleep(0.8)
            r = {'W40084_tho': tho, 'y_nghia': y_nghia, 'M32_sau_khi_nhap_6.5': doc('$M32')[0], 'W40124_den_can_thap': doc('W40124')[0]}
            im = chup(d, '4_can-tho-%d' % tho)
            c = im.crop((262, 150, 700, 250))
            c.resize((c.width * 2, c.height * 2), Image.NEAREST).save('%s/4_zoom_can-tho-%d.png' % (d, tho))
            kq.append(r)
            print(r)
    finally:
        tat()
    json.dump(kq, open('%s/ket-qua_pha4.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def do_hb(build='OTL30A-T-HB', ten_kq='ket-qua'):
    """T-HB: macro dong ho so giay rang W40069; board 'ngung' = script ngung ghi."""
    d = thu_muc('HB')
    kq = {'build': build, 'pha': []}
    bat(build)

    def co():
        v = doc('$970', 3)
        return {'co_mat_nhip': v[0], 'giay_luu': v[1], 'dem': v[2]}
    try:
        man(2)
        ghi('W40001', 1); ghi('W40082', 1795); ghi('W40083', 0)
        # A: board dang gui giay rang deu
        a = []
        for s in range(1, 8):
            ghi('W40069', s)
            time.sleep(1.0)
            a.append(co())
        kq['pha'].append({'ten': 'A. giay rang chay deu 7 s', 'co_mat_nhip_cac_giay': [x['co_mat_nhip'] for x in a], 'dem_lon_nhat': max(x['dem'] for x in a)})
        # B: board ngung gui
        t0 = time.time()
        bat_co = None
        b = []
        while time.time() - t0 < 7:
            c = co()
            b.append((round(time.time() - t0, 2), c['co_mat_nhip'], c['dem']))
            if c['co_mat_nhip'] == 1 and bat_co is None:
                bat_co = round(time.time() - t0, 2)
            time.sleep(0.25)
        kq['pha'].append({'ten': 'B. ngung gui', 'giay_tu_luc_ngung_toi_khi_co_bat': bat_co, 'mau': b[::4]})
        # C: gui lai
        ghi('W40069', 20)
        time.sleep(0.6)
        kq['pha'].append({'ten': 'C. gui lai 1 gia tri moi', **co()})
        # D: dung chuong trinh (W40001 = 0), giay dung yen
        ghi('W40001', 0)
        time.sleep(4.5)
        kq['pha'].append({'ten': 'D. W40001 = 0, giay dung yen 4,5 s', **co()})
        # E: dang chay nhung chua nap (W40082 = 0)
        ghi('W40001', 1); ghi('W40082', 0)
        time.sleep(4.5)
        kq['pha'].append({'ten': 'E. W40001 = 1, chua nap (W40082 = 0), giay dung yen 4,5 s', **co()})
        # F: da xa (W40083 != 0)
        ghi('W40082', 1795); ghi('W40083', 2150)
        time.sleep(4.5)
        kq['pha'].append({'ten': 'F. da xa (W40083 != 0), giay dung yen 4,5 s', **co()})
        for p in kq['pha']:
            print(p)
    finally:
        tat()
    json.dump(kq, open('%s/%s.json' % (d, ten_kq), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def do_hb2():
    do_hb('OTL30A-T-HB2', 'ket-qua_HB2')


def do_perf(lan=10):
    """T-PERF (chi tham khao): thoi gian doi man 2 <-> 6 tren mo phong, v27 so voi ban bat lam muot (thu-T3)."""
    import statistics
    d = thu_muc('PERF')
    kq = {}

    def nho(im):
        return list(im.resize((64, 38)).convert('L').getdata())

    def lech(a, b):
        return sum(abs(x - y) for x, y in zip(a, b)) / len(a)

    for nhan, build in (('v27', 'OTL-30A-AI-1002-v27'), ('lam-muot_T3', 'OTL30A-thu-T3')):
        bat(build)
        try:
            e = M._S['emu']
            lc = M._link()
            man(2)
            time.sleep(1.5)
            ref = {2: nho(e.shot(None))}
            man(6)
            time.sleep(1.5)
            ref[6] = nho(e.shot(None))
            man(2)
            time.sleep(1.5)
            t_chup = []
            for _ in range(10):
                t0 = time.perf_counter()
                e.shot(None)
                t_chup.append(time.perf_counter() - t0)
            do = {'2->6': [], '6->2': []}
            for i in range(lan):
                for dich, ten in ((6, '2->6'), (2, '6->2')):
                    t0 = time.perf_counter()
                    lc.write_words(40050, [dich])
                    t_anh = None
                    while time.perf_counter() - t0 < 5.0:
                        im = nho(e.shot(None))
                        if lech(im, ref[dich]) < 1.5:
                            t_anh = time.perf_counter() - t0
                            break
                    do[ten].append(round(t_anh * 1000) if t_anh else None)
                    time.sleep(0.8)
            kq[nhan] = {'ms_moi_lan_chup_trung_vi': round(statistics.median(t_chup) * 1000, 1)}
            for ten, v in do.items():
                ok = [x for x in v if x is not None]
                kq[nhan][ten] = {'ms': v, 'trung_vi': statistics.median(ok) if ok else None, 'min': min(ok) if ok else None, 'max': max(ok) if ok else None}
                print(nhan, ten, kq[nhan][ten], '| moi lan chup ~%s ms' % kq[nhan]['ms_moi_lan_chup_trung_vi'])
        finally:
            tat()
    luu_kq(d, kq)


def do_perf2(lan=10):
    """T-PERF lan 2: doi man bang CHAM nut dieu huong (khong qua khoi dieu khien - lan 1 cho thay khoi dieu khien tu no tre ~2,3 s).
       v27: o 'Loop./Prof' (862,526) -> man 6; nut quay lai (968,42) -> man 2."""
    import statistics
    d = thu_muc('PERF')
    kq = {}

    def nho(im):
        return list(im.resize((64, 38)).convert('L').getdata())

    def lech(a, b):
        return sum(abs(x - y) for x, y in zip(a, b)) / len(a)

    for nhan, build in (('v27', 'OTL-30A-AI-1002-v27'), ('lam-muot_T3', 'OTL30A-thu-T3')):
        bat(build)
        try:
            e = M._S['emu']
            man(2)
            time.sleep(2.5)
            ref = {2: nho(e.shot(None))}
            e.tap(862, 526)
            time.sleep(2.0)
            ref[6] = nho(e.shot(None))
            kq[nhan] = {'man_6_khac_man_2': round(lech(ref[2], ref[6]), 1), 'W40022_sau_cham': doc('W40022')[0]}
            e.tap(968, 42)
            time.sleep(2.0)
            kq[nhan]['ve_man_2_lech'] = round(lech(nho(e.shot(None)), ref[2]), 2)
            do = {'2->6': [], '6->2': []}
            for i in range(lan):
                for (x, y), dich, ten in (((862, 526), 6, '2->6'), ((968, 42), 2, '6->2')):
                    e.tap(x, y, hold=0.05)
                    t0 = time.perf_counter()
                    t_anh = None
                    while time.perf_counter() - t0 < 4.0:
                        if lech(nho(e.shot(None)), ref[dich]) < 1.5:
                            t_anh = time.perf_counter() - t0
                            break
                    do[ten].append(round(t_anh * 1000) if t_anh else None)
                    time.sleep(1.0)
            for ten, v in do.items():
                ok = [x for x in v if x is not None]
                kq[nhan][ten] = {'ms': v, 'trung_vi': statistics.median(ok) if ok else None, 'min': min(ok) if ok else None, 'max': max(ok) if ok else None}
                print(nhan, ten, kq[nhan][ten])
            print(nhan, {k: v for k, v in kq[nhan].items() if not isinstance(v, dict)})
        finally:
            tat()
    json.dump(kq, open('%s/ket-qua_cham.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def do_font3():
    d, m = thu_muc('FONT'), meta('FONT3')['ghi_chu']
    bat('OTL30A-T-FONT3')
    kq = {'tinh': [], 'so': [], 'nut': []}
    try:
        man(90)
        ghi('W40061', 215)
        time.sleep(1.5)
        im = chup(d, 'font3_man90')
        for nhom in ('tinh', 'so'):
            for e in m[nhom]:
                h = hop_muc(im, (e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h']))
                kq[nhom].append(dict(e, cao_chu=h and h['cao'], rong=h and h['rong'], net=h and h['net_trung_vi']))
                print('%-5s co %-3d -> cao chu %s px, rong %s, net %s' % (nhom, e['co'], h and h['cao'], h and h['rong'], h and h['net_trung_vi']))
        for e in m['nut']:
            hop = (e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h'])
            h = hop_muc(im, hop)
            kq['nut'].append(dict(e, so_mau=so_mau(im, hop), rong=h and h['rong'], cao=h and h['cao']))
        phong(im, (0, 250, 660, 500), 2, '%s/font3_zoom_nut.png' % d)
    finally:
        tat()
    json.dump(kq, open('%s/ket-qua_font3.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def do_mode2():
    d, m = thu_muc('MODE'), meta('MODE2')['ghi_chu']
    bat('OTL30A-T-MODE2')
    kq = []
    try:
        man(2)
        ghi('W40061', 2150)
        for che_do in (0, 1):
            ghi('W40023', che_do)
            time.sleep(1.5)
            im = chup(d, 'mode2_che-do-%d' % che_do)
            for e in m['phan_tu']:
                h = hop_muc(im, (e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h']), ham=lambda p: khac_nen(p, (236, 237, 239), 40))
                r = {'W40023': che_do, 'B5': doc('B5')[0], 'VisibleCondition': e['VisibleCondition'], 'hien': bool(h)}
                kq.append(r)
                print(r)
    finally:
        tat()
    json.dump(kq, open('%s/ket-qua_mode2.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def do_alm2():
    d = thu_muc('ALM')
    bat('OTL30A-T-ALM2')
    kq = []
    try:
        man(90)
        cap = []
        for code, giu, ten, xoa_chot in ((21, 3, None, False), (410, 4, 'alm2_a_ma410', False), (23, 4, 'alm2_b_ma23-sau-410', False),
                                         (0, 4, 'alm2_c_ma0', False), (0, 3, 'alm2_d_sau-khi-xac-nhan', True)):
            if xoa_chot:
                ghi('$990', 0)
            ghi('W40041', code)
            time.sleep(giu)
            r = {'W40041': code, 'chot_$990': doc('$990')[0]}
            if ten:
                chup(d, ten)
                cap.append((ten, '%s/%s.png' % (d, ten)))
            kq.append(r)
            print(r)
        ghep('%s/to_alm2.png' % d, 2, cap, cat=(0, 0, 1024, 460), he_so=0.62)
    finally:
        tat()
    json.dump(kq, open('%s/ket-qua_alm2.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def _xanh_BT(im):
    """Diem cua duong BT (xanh duong dam) trong vung ve do thi man 2 -> (so diem, hop bao)."""
    px = im.load()
    ps = [(x, y) for y in range(48, 485) for x in range(46, 826) if px[x, y][2] > 200 and px[x, y][0] < 80 and px[x, y][1] < 80]
    return len(ps), ([min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)] if ps else None)


def _do_ET(im):
    px = im.load()
    ps = [(x, y) for y in range(48, 485) for x in range(46, 826) if px[x, y][0] > 200 and px[x, y][1] < 60 and px[x, y][2] < 60]
    return len(ps), ([min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)] if ps else None)


def _nap_do_thi(giay, bt0=1000, dbt=20, et0=2000, det=10):
    ghi('B1', 1)
    t0 = time.time()
    for t in range(giay):
        ghi('W40060', [1, bt0 + dbt * t, et0 + det * t, 300, 0, 0, 0, 400, 0, t])
        while time.time() - t0 < t + 1:
            time.sleep(0.02)


def do_curve2():
    """T-CURVE bo sung (1): OffsetVar6 = $967 (BT), OffsetVar5 = $968 (ET). Nap 40 s du lieu, roi ghi lan luot gia tri vao $967
       va do duong BT (so diem xanh + hop bao). BT giu nguyen trong luc do (khong nap them) de so sanh cong bang."""
    d = thu_muc('CURVE')
    bat('OTL30A-T-CURVE2')
    kq = {'buoc': []}
    try:
        man(2)
        _nap_do_thi(40)
        cap = []
        for nhan, a967, a968 in (('0_goc', 0, 0), ('1_BT+500', 500, 0), ('2_BT+2000', 2000, 0), ('3_BT+30000', 30000, 0), ('4_BT-2000', 65536 - 2000, 0),
                                 ('5_ve-0', 0, 0), ('6_ET+30000', 0, 30000), ('7_ve-0', 0, 0)):
            ghi('$967', a967)
            ghi('$968', a968)
            time.sleep(2.5)
            im = chup(d, 'o_%s' % nhan)
            nb, hb = _xanh_BT(im)
            ne, he = _do_ET(im)
            r = {'buoc': nhan, '$967': a967, '$968': a968, 'BT_so_diem': nb, 'BT_hop': hb, 'ET_so_diem': ne, 'ET_hop': he}
            kq['buoc'].append(r)
            print(r)
            cap.append((nhan, '%s/o_%s.png' % (d, nhan)))
        ghep('%s/to_offset.png' % d, 2, cap, cat=(0, 30, 830, 500), he_so=0.6)
    finally:
        tat()
    json.dump(kq, open('%s/ket-qua_offset.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def do_curve3():
    """T-CURVE bo sung (2): EnableTimeLapseCurve = 1. Nap cung du lieu vao v26 va ban thu, so hinh; cham vao do thi xem co gi moi."""
    d = thu_muc('CURVE')
    kq = {}
    anh = {}
    for nhan, build in (('v26', 'OTL-30A-AI-1002-v26'), ('CURVE3', 'OTL30A-T-CURVE3')):
        bat(build)
        try:
            man(2)
            _nap_do_thi(40)
            a = chup(d, 'tl_%s_sau-nap' % nhan)
            M.emu_tap(300, 260)
            time.sleep(1.5)
            b = chup(d, 'tl_%s_sau-cham' % nhan)
            anh[nhan] = (a, b)
            kq[nhan] = {'BT_sau_nap': _xanh_BT(a), 'BT_sau_cham': _xanh_BT(b), 'hop_doi_khi_cham': hop_khac(a, b, (0, 30, 826, 520))}
            print(nhan, kq[nhan])
        finally:
            tat()
    kq['hop_khac_giua_hai_ban_sau_nap'] = hop_khac(anh['v26'][0], anh['CURVE3'][0], (0, 30, 826, 520))
    kq['hop_khac_giua_hai_ban_sau_cham'] = hop_khac(anh['v26'][1], anh['CURVE3'][1], (0, 30, 826, 520))
    print(kq)
    ghep('%s/to_timelapse.png' % d, 2, [('v26 sau nap', '%s/tl_v26_sau-nap.png' % d), ('CURVE3 sau nap', '%s/tl_CURVE3_sau-nap.png' % d),
                                        ('v26 sau cham', '%s/tl_v26_sau-cham.png' % d), ('CURVE3 sau cham', '%s/tl_CURVE3_sau-cham.png' % d)],
         cat=(0, 30, 830, 500), he_so=0.6)
    json.dump(kq, open('%s/ket-qua_timelapse.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def _xam_nen(im):
    """Diem cua duong X-Y mau xam (128,128,128) trong vung ve -> (so diem, hop bao)."""
    px = im.load()
    ps = [(x, y) for y in range(48, 485) for x in range(46, 826) if px[x, y] == (128, 128, 128)]
    return len(ps), ([min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)] if ps else None)


def _co_do_thi(v, toi_da=10.0):
    """Ghi co vao tu dieu khien do thi W40052 va CHO HMI tu tra ve 0 (ReadCtrlFlagAutoClear = 1). Tra ve so giay.
       Do 04/10: thoi gian HMI nhan co dao dong 0,5..2,5 s tren bo mo phong -> khong duoc giu co theo thoi gian co dinh."""
    ghi('W40052', v)
    t0 = time.time()
    while time.time() - t0 < toi_da:
        time.sleep(0.2)
        if doc('W40052')[0] == 0:
            return round(time.time() - t0, 2)
    ghi('W40052', 0)
    return None


def do_curve4(builds=('OTL30A-T-CURVE4', 'OTL30A-T-CURVE5', 'OTL30A-T-CURVE6')):
    """T-CURVE bo sung (3): do thi X-Y 8.2 de len do thi 9.1 lam 'duong nen'.
       Buoc: nap 40 s du lieu that vao 9.1 -> ghi mang tham chieu vao $800/$830/$860 -> co ve so 3 (W40052 bit 2, cho HMI tra co) -> do duong xam;
       kiem duong BT cua 9.1 con thay khong (nen trong suot?); doi mang roi ve lai; cham vao do thi; co xoa (bit 10)."""
    d = thu_muc('CURVE')
    kq = {}
    for build in builds:
        nhan = build[-6:]
        bat(build)
        r = {}
        try:
            man(2)
            _nap_do_thi(40)
            a = chup(d, 'xy_%s_a_truoc' % nhan)
            px = a.load()
            r['truoc'] = {'xam': _xam_nen(a), 'BT_9.1': _xanh_BT(a)[0], 'mau_nen_tai_(400,300)': list(px[400, 300])}
            n = 20
            ghi('$800', [30 * k for k in range(n)])                 # 0..570 s
            ghi('$830', [1000 + 95 * k for k in range(n)])          # 100,0..280,5 do C
            ghi('$860', n)
            time.sleep(1.0)
            r['giay_co_ve'] = _co_do_thi(4)
            time.sleep(0.8)
            b = chup(d, 'xy_%s_c_sau-co-ve' % nhan)
            r['sau_co_ve'] = {'xam': _xam_nen(b), 'BT_9.1': _xanh_BT(b)[0]}
            ghi('$830', [2500 - 60 * k for k in range(n)])          # ho so khac
            r['giay_co_ve_lan_2'] = _co_do_thi(4)
            time.sleep(0.8)
            c = chup(d, 'xy_%s_d_ve-lai-ho-so-khac' % nhan)
            r['ve_lai_ho_so_khac'] = {'xam': _xam_nen(c)}
            M.emu_tap(300, 260)
            time.sleep(1.5)
            e = chup(d, 'xy_%s_e_sau-cham' % nhan)
            r['cham_vao_do_thi'] = {'hop_doi': hop_khac(c, e, (0, 30, 826, 520))}
            r['giay_co_xoa'] = _co_do_thi(1024)
            time.sleep(0.8)
            f = chup(d, 'xy_%s_f_sau-co-xoa' % nhan)
            r['sau_co_xoa'] = {'xam': _xam_nen(f), 'BT_9.1': _xanh_BT(f)[0]}
        finally:
            tat()
        kq[nhan] = r
        print(nhan, json.dumps(r, ensure_ascii=False))
        ghep('%s/to_xy_%s.png' % (d, nhan), 2, [(t, '%s/xy_%s_%s.png' % (d, nhan, t)) for t in ('a_truoc', 'c_sau-co-ve', 'd_ve-lai-ho-so-khac', 'f_sau-co-xoa')],
             cat=(0, 30, 830, 500), he_so=0.6)
    json.dump(kq, open('%s/ket-qua_xy.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def do_curve7():
    """T-CURVE bo sung (4): do thi 9.1 co nhan khoa VisibleVar chen tay khong. B5 theo W40023 (macro nen v26)."""
    d = thu_muc('CURVE')
    kq = []
    bat('OTL30A-T-CURVE7')
    try:
        man(2)
        _nap_do_thi(30)
        for che_do in (0, 1, 0):
            ghi('W40023', che_do)
            time.sleep(2.5)
            im = chup(d, 'vis_W40023-%d' % che_do)
            r = {'W40023': che_do, 'B5': doc('B5')[0], 'BT_9.1_so_diem': _xanh_BT(im)[0], 'ET_9.1_so_diem': _do_ET(im)[0]}
            kq.append(r)
            print(r)
    finally:
        tat()
    json.dump(kq, open('%s/ket-qua_visible.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def do_cursor3():
    """CURSOR-PROOF-12 (ShowDTBar = 1) va -13 (ngon ngu VI): nap 45 s, cham 2 vi tri, do hop lop phu goc + gia tri chep."""
    d = thu_muc('CURSOR')
    kq = {}
    for nhan, build in (('CURSORB', 'OTL30A-T-CURSORB'), ('CURSORV', 'OTL30A-T-CURSORV')):
        bat(build)
        try:
            man(2)
            ghi('B1', 1)
            t0 = time.time()
            for t in range(45):
                ghi('W40060', [1, 1000 + 20 * t, 2000 + 10 * t, 300 - 5 * t, 0, 0, 0, 400, 0, t])
                while time.time() - t0 < t + 1:
                    time.sleep(0.02)
            a = chup(d, 'p_%s_truoc' % nhan)
            r = {'buoc': []}
            for x in (52, 62):
                M.emu_tap(x, 300)
                time.sleep(1.5)
                b = chup(d, 'p_%s_sau-cham-x%d' % (nhan, x))
                pa, pb = a.load(), b.load()
                diem = [(px_, py_) for py_ in range(0, 520) for px_ in range(0, 826) if pa[px_, py_] != pb[px_, py_]]
                tren = [q for q in diem if q[1] < 75]
                duoi = [q for q in diem if q[1] >= 75]
                hop = lambda ps: [min(q[0] for q in ps), min(q[1] for q in ps), max(q[0] for q in ps), max(q[1] for q in ps)] if ps else None
                v = doc('$961', 6)
                ror = v[3] - 65536 if v[3] > 32767 else v[3]
                bt, et = v[5], v[4]
                r['buoc'].append({'x': x, 'hop_vung_tren_y<75': hop(tren), 'hop_vung_duoi': hop(duoi), 'gas': v[0], 'ror': ror, 'et': et, 'bt': bt,
                                  't_theo_bt': (bt - 1000) / 20 if bt else None, 't_theo_et': (et - 2000) / 10 if et else None,
                                  't_theo_ror': (300 - ror) / 5})
            c = b.crop((0, 30, 830, 80))
            c.resize((c.width * 2, c.height * 2), Image.NEAREST).save('%s/p_%s_zoom-hang-tren.png' % (d, nhan))
            c = b.crop((0, 440, 830, 520))
            c.resize((c.width * 2, c.height * 2), Image.NEAREST).save('%s/p_%s_zoom-hang-duoi.png' % (d, nhan))
            kq[nhan] = r
            print(nhan, json.dumps(r, ensure_ascii=False))
        finally:
            tat()
    json.dump(kq, open('%s/ket-qua_proof-12-13.json' % d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


HAM = {'CURSOR3': do_cursor3, 'CURVE7': do_curve7, 'CURVE4': do_curve4, 'CURVE2': do_curve2, 'CURVE3': do_curve3, 'FONT3': do_font3, 'MODE2': do_mode2, 'ALM2': do_alm2, 'PERF': do_perf, 'PERF2': do_perf2, 'DASH': do_dash, 'DASH2': do_dash2, 'FONT': do_font, 'FONT2': do_font2, 'ARC': do_arc, 'SVG': do_svg, 'BTN': do_btn,
       'ALM': do_alm, 'SCRIM': do_scrim, 'MODE': do_mode, 'USER': do_user, 'USER2': do_user2, 'USER3': do_user3, 'CURSOR': do_cursor,
       'CURSOR2': do_cursor2, 'KPD1': do_kpd1, 'KPD2': do_kpd2, 'KPD3': do_kpd3, 'KPD4': do_kpd4, 'HB': do_hb, 'HB2': do_hb2}

if __name__ == '__main__':
    for ma in sys.argv[1:]:
        HAM[ma]()
