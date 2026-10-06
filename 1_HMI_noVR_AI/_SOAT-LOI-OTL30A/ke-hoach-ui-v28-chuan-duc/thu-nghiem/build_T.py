# -*- coding: utf-8 -*-
"""AP0 - dung cac BAN THU kha thi (khong giao khach). Moi thu nghiem MOT ham, MOT ky thuat, doc v26, ghi
   thu-nghiem/OTL30A-T-<ma>.dpa.  Khong bao gio ghi vao v26/v27.
   python build_T.py <ma> [<ma> ...]     ma: DASH FONT ARC POS SVG BTN BTN0 ALM SCRIM CURSOR KPD MODE USER HB
   Man thu: nhan ban man 23 -> man 90 roi xoa het phan tu (man chinh trong 1024x600)."""
import hashlib, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
MCP = 'F:/Project/112_Quanly/mcp-dpa'
sys.path.insert(0, MCP)
import dpa_writer as W
import t_anh as TA
import t_alarm_macro as TM
import dpa_picbank as PB

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
SRC = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v26.dpa'
SRC_SHA = '7351ef51786ad029'
EX = 'C:/ProgramData/Delta Industrial Automation/DIAStudio/DIAScreen 1.8/ScrEditApp/Example/'
FD = EX + '1/Example2_Full_Element_Demo/Full_Element_Demo.dpa'
AF = EX + '1/Alarm function/Alarm function - EN.dpa'
SANG = 'F:/HMI/2025/1_Sang/HMI_AThanh.dpa'
NEN = '#ECEDEF'            # BgColor man chinh v26 (COLORREF 15724012)
T = '90'                   # ID man thu


def nap():
    h = hashlib.sha256(open(SRC, 'rb').read()).hexdigest()[:16]
    if h != SRC_SHA:
        raise SystemExit('NGUON v26 LECH MA BAM: %s' % h)
    return W.decode(SRC)


def luu(ma, head, ini, ghi_chu=None):
    out = '%s/OTL30A-T-%s.dpa' % (HERE, ma)
    W.save(out, head, ini, src=SRC)
    v = W.validate(out)
    h = hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16]
    print('T-%s -> %s | sha %s | validate ok=%s | loi kieu=%s' % (ma, os.path.basename(out), h, v['ok'], v.get('style_errors')))
    meta = {'ma': ma, 'file': out, 'sha256_16': h, 'validate_ok': v['ok'], 'ghi_chu': ghi_chu or {}}
    json.dump(meta, open('%s/OTL30A-T-%s.json' % (HERE, ma), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not v['ok']:
        raise SystemExit('validate KHONG dat: %s' % v)
    return out


def man_thu(ini, ten='TEST'):
    ini, _ = W._op_clone_screen(ini, '23', T, name_en=ten, name_vi=ten)
    for i in reversed(range(len(W.elements_of(ini, T)))):
        ini, _ = W._op_delete_element(ini, T, i)
    if W.elements_of(ini, T):
        raise SystemExit('man thu chua trong')
    return ini


def chep(ini, sid, idx, x, y, to=T, props=None):
    ini, r = W._op_copy_element(ini, sid, idx, to_screen=to, x=x, y=y, props=props)
    return ini, r['to']['index']


def nhap(ini, src, ssid, sidx, x, y, w=None, h=None, to=T):
    ini, r = TA.op_el_import(ini, to, src, ssid, sidx, x=x, y=y, w=w, h=h)
    return ini, r['new_index']


def dat(ini, idx, props, sid=T):
    ini, _ = W._op_set_prop(ini, sid, idx, props)
    return ini


def dat_st(ini, idx, props, state=None, sid=T):
    ini, _ = W._op_set_state(ini, sid, idx, props, state=state)
    return ini


def chu(ini, idx, en, vi=None, state=None, sid=T, chi_en=False):
    """chi_en=True: phan tu nhap tu file mau mot ngon ngu (State khong co o wTextLen1)."""
    ini, _ = W._op_set_text(ini, sid, idx, en=en, vi=None if chi_en else (vi if vi is not None else en), state=state)
    return ini


def chen_truoc_aa(ini, idx, key, val, sid=T):
    """Khoa CHUA co trong phan tu: chen ngay truoc 'antialiasing=' (dung thu tu Delta tu luu - luat B.7 #7)."""
    items = W.elements_of(ini, sid)
    el, sts = items[idx]
    el = bytes(el)
    pat = ('\r\n%s=[^\r\n]*\r\n' % re.escape(key)).encode()
    rep = ('\r\n%s=%s\r\n' % (key, val)).encode()
    new, n = re.subn(pat, rep, el, count=1)
    if not n:
        i = el.find(b'\r\nantialiasing=')
        if i < 0:
            raise SystemExit('khong thay antialiasing trong phan tu %s/%s' % (sid, idx))
        new = el[:i] + ('\r\n%s=%s' % (key, val)).encode() + el[i:]
    items[idx] = (new, sts)
    return W._rebuild_screen(ini, sid, items)


def gan_anh(ini, idx, so_anh, keo, sid=T):
    """Gan anh trong kho cho moi State + SUA 'PictureOffset' ve dung vi tri ban ghi cua anh moi.
       Do 04/10/2026 (T-SVG lan 1): op_el_set_picture chi doi 'Picture Name'/kich thuoc, de nguyen PictureOffset cu ->
       DIAScreen ve ANH CU (no doc theo offset, khong theo ten)."""
    ini, _ = TA.op_el_set_picture(ini, sid, idx, so_anh, stretch=keo)
    pos, off = len(PB.MAGIC), {}
    for i, w, h, rec in PB.read(ini):
        off[i] = pos
        pos += len(rec)
    return dat_st(ini, idx, {'PictureOffset': off[int(so_anh)]}, sid=sid)


def co_khoa(ini, idx, key, sid=T):
    el, _ = W.elements_of(ini, sid)[idx]
    return ('\r\n%s=' % key).encode() in bytes(el)


# ------------------------------------------------------------------ T-DASH
def t_dash():
    head, ini = nap()
    ini = man_thu(ini, 'T-DASH')
    ghi = {'duong': [], 'linestyle': [], 'chu_nhat': []}
    styles = [0x301, 0x302, 0x303, 0x304, 0x305, 0x300, 0x101, 0x201, 0x401, 0x501, 0x102, 0x202, 0x402, 0x502, 0x103, 0x203]
    for k, s in enumerate(styles):
        y = 30 + 32 * k
        ini, i = chep(ini, '6', 150, 40, y, props={'Width': 540, 'Height': 2, 'Style': s})
        ini = dat_st(ini, i, {'FgColor': '#000000'})
        ghi['duong'].append({'idx': i, 'Style': s, 'hex': hex(s), 'x': 40, 'y': y, 'w': 540})
    for k, ls in enumerate([0, 1, 2, 3, 4, 5]):
        y = 30 + 32 * k
        ini, i = chep(ini, '6', 150, 640, y, props={'Width': 340, 'Height': 2, 'Style': 0x301, 'LineStyle': ls})
        ini = dat_st(ini, i, {'FgColor': '#000000'})
        ghi['linestyle'].append({'idx': i, 'LineStyle': ls, 'x': 640, 'y': y, 'w': 340})
    for k, bd in enumerate([0, 1, 2, 3, 4]):
        y = 240 + 68 * k
        ini, i = nhap(ini, SANG, '9', 0, 640, y, w=340, h=56)
        ini = dat(ini, i, {'BdrDashType': bd})
        ghi['chu_nhat'].append({'idx': i, 'BdrDashType': bd, 'x': 640, 'y': y, 'w': 340, 'h': 56})
    return luu('DASH', head, ini, ghi)


def t_dash2():
    """Luoi vien chu nhat: BorderType 0..6 (cot) x BdrDashType 0..5 (hang) + huong cua duong 10.1 theo byte cao cua Style."""
    head, ini = nap()
    ini = man_thu(ini, 'T-DASH2')
    ghi = {'luoi': [], 'huong': []}
    for r, bd in enumerate([0, 1, 2, 3, 4, 5]):
        for c, bt in enumerate([0, 1, 2, 3, 4, 5, 6]):
            x, y = 10 + 122 * c, 10 + 66 * r
            ini, i = nhap(ini, SANG, '9', 0, x, y, w=112, h=56)
            ini = dat(ini, i, {'BorderType': bt, 'BdrDashType': bd})
            ghi['luoi'].append({'idx': i, 'BorderType': bt, 'BdrDashType': bd, 'x': x, 'y': y, 'w': 112, 'h': 56})
    for c, hi in enumerate([1, 2, 3, 4, 5, 6]):
        x, y = 30 + 150 * c, 420
        ini, i = chep(ini, '6', 150, x, y, props={'Width': 100, 'Height': 100, 'Style': (hi << 8) | 3})
        ghi['huong'].append({'idx': i, 'byte_cao': hi, 'Style': (hi << 8) | 3, 'x': x, 'y': y, 'w': 100, 'h': 100})
    return luu('DASH2', head, ini, ghi)


# ------------------------------------------------------------------ T-FONT
CAU ='Nhiệt độ hạt – Rang thường – Đầu đốt | ą ć ę ł ń ó ś ź ż Ą Ć Ę Ł Ń Ó Ś Ź Ż'
FONTS = ['Arial', 'Tahoma', 'Verdana', 'Segoe UI', 'Bahnschrift', 'Noto Sans', 'DeltaSans SemiBold']


def t_font():
    head, ini = nap()
    ini = man_thu(ini, 'T-FONT')
    ghi = {'font': [], 'dam': [], 'so': []}
    for k, f in enumerate(FONTS):
        y = 6 + 34 * k
        ini, i = chep(ini, '2', 5, 10, y, props={'Width': 1004, 'Height': 30})
        ini = dat_st(ini, i, {'FontName0': f, 'FontSize0': 16, 'FontBold': 0, 'FontAlign': 33, 'FontColor': '#000000'})
        ini = chu(ini, i, '%s: %s' % (f, CAU))
        ghi['font'].append({'idx': i, 'font': f, 'x': 10, 'y': y, 'w': 1004, 'h': 30})
    for r, bold in enumerate([1, 0]):
        for c, sz in enumerate([40, 48, 56]):
            x, y = 10 + 250 * c, 250 + 82 * r
            ini, i = chep(ini, '2', 5, x, y, props={'Width': 240, 'Height': 78})
            ini = dat_st(ini, i, {'FontName0': 'Arial', 'FontSize0': sz, 'FontBold': bold, 'FontAlign': 33, 'FontColor': '#000000'})
            ini = chu(ini, i, '215.0')
            ghi['dam'].append({'idx': i, 'loai': 'chu tinh 10.6', 'co': sz, 'dam': bold, 'x': x, 'y': y, 'w': 240, 'h': 78})
    for r, bold in enumerate([1, 0]):
        for c, sz in enumerate([40, 48, 56]):
            x, y = 10 + 250 * c, 416 + 82 * r
            ini, i = chep(ini, '2', 10, x, y, props={'Width': 240, 'Height': 78})
            ini = dat_st(ini, i, {'FontName0': 'Arial', 'FontSize0': sz, 'FontBold': bold, 'FontAlign': 33, 'FontColor': '#000000'})
            ghi['so'].append({'idx': i, 'loai': 'o so 5.1 doc W40061', 'co': sz, 'dam': bold, 'x': x, 'y': y, 'w': 240, 'h': 78})
    # o so 5.1 voi font khac (ve luc chay -> panel phai co font): Bahnschrift, Noto Sans, co 48 dam
    for c, f in enumerate(['Bahnschrift', 'Noto Sans', 'Segoe UI']):
        x, y = 770, 250 + 82 * c
        ini, i = chep(ini, '2', 10, x, y, props={'Width': 240, 'Height': 78})
        ini = dat_st(ini, i, {'FontName0': f, 'FontSize0': 48, 'FontBold': 1, 'FontAlign': 33, 'FontColor': '#000000'})
        ghi['so'].append({'idx': i, 'loai': 'o so 5.1 font %s' % f, 'co': 48, 'dam': 1, 'x': x, 'y': y, 'w': 240, 'h': 78})
    return luu('FONT', head, ini, ghi)


# ------------------------------------------------------------------ T-ARC
def t_arc():
    head, ini = nap()
    ini = man_thu(ini, 'T-ARC')
    ghi = {}
    ini, i = nhap(ini, FD, '12', 16, 40, 40, w=220, h=220)
    ini = dat(ini, i, {'ReadVar': '$940', 'MinValue': 0, 'MaxValue': 100})
    ghi['pie_13_2'] = {'idx': i, 'x': 40, 'y': 40, 'w': 220, 'h': 220, 'doc': '$940'}
    ini, i = nhap(ini, FD, '12', 16, 300, 40, w=220, h=220)       # quat + dia tron che giua = vong
    ini = dat(ini, i, {'ReadVar': '$940', 'MinValue': 0, 'MaxValue': 100})
    ghi['pie_vong'] = {'idx': i, 'x': 300, 'y': 40, 'w': 220, 'h': 220, 'doc': '$940'}
    ini, j = chep(ini, '2', 49, 300 + 45, 40 + 45, props={'Width': 130, 'Height': 130})
    ini = dat_st(ini, j, {'FgColor': NEN, 'FgFillColor': NEN, 'FontColor': NEN})
    ghi['dia_che'] = {'idx': j, 'x': 345, 'y': 85, 'w': 130, 'h': 130}
    for n, (si, x, y, w, h) in enumerate([(22, 40, 300, 280, 120), (23, 360, 300, 220, 176), (24, 620, 300, 220, 176)]):
        ini, i = nhap(ini, FD, '2', si, x, y, w=w, h=h)
        ini = dat(ini, i, {'ReadVar': '$94%d' % (1 + n), 'MinValue': 0, 'MaxValue': 100})
        ghi['meter_4_%d' % (n + 1)] = {'idx': i, 'x': x, 'y': y, 'w': w, 'h': h, 'doc': '$94%d' % (1 + n)}
    return luu('ARC', head, ini, ghi)


# ------------------------------------------------------------------ T-POS
def t_pos():
    head, ini = nap()
    ini = man_thu(ini, 'T-POS')
    ini, i = nhap(ini, FD, '9', 8, 100, 100)
    ini = dat(ini, i, {'ReadVar': '$950', 'EnableVar': 1, 'XVar': '$951', 'YVar': '$952'})
    # Lan 1 (OTL30A-T-POS1_khong-bien-dich-duoc.dpa): giu anh thu vien '$3DFan.pib' cua file mau -> may nay KHONG co
    # file .pib nao -> DIAScreen dung o man 90 (Screen_00090.ip 0 byte), khong ra HMI.cin. Lan 2: dung anh trong kho project.
    svg = os.path.join(TA.ICON_DIR, 'target.svg')
    ini, r = TA.op_pic_add(ini, [svg], background=NEN, size=48, color='#D32F2F')
    ini, _ = TA.op_el_set_picture(ini, T, i, r['pictures'][0]['index'], stretch=True)
    for st, t in enumerate(['TP', 'DE', 'FCs']):
        ini = dat_st(ini, i, {'FontSize0': 14, 'FontColor': '#000000'}, state=st)
        ini = chu(ini, i, t, state=st, chi_en=True)
    ghi = {'hinh_dong_7_2': {'idx': i, 'x': 100, 'y': 100, 'w': 80, 'h': 64, 'state': '$950', 'XVar': '$951', 'YVar': '$952',
                             'anh': 'lucide target.svg 48 px (kho anh project)', 'chu_state_0_1_2': ['TP', 'DE', 'FCs']}}
    return luu('POS', head, ini, ghi)


def t_pos3():
    """Lan 3: dung hinh trang thai 7.1 CUA PROJECT 2 NGON NGU (file cua Sang, cung doi DIAScreen 1.8) lam khung,
       doi SubType 1 -> 2 va thay khoa ChangeTime bang 3 khoa cua hinh dong 7.2 (EnableVar, XVar, YVar - ten khoa lay tu
       phan tu 7.2 trong Full_Element_Demo va tu ban trung gian DIAScreen sinh ra o lan 1/2)."""
    head, ini = nap()
    ini = man_thu(ini, 'T-POS3')
    ini, i = nhap(ini, SANG, '1', 2, 100, 100, w=80, h=64)
    svg = os.path.join(TA.ICON_DIR, 'target.svg')
    ini, r = TA.op_pic_add(ini, [svg], background=NEN, size=48, color='#D32F2F')
    ini, _ = TA.op_el_set_picture(ini, T, i, r['pictures'][0]['index'], stretch=True)
    items = W.elements_of(ini, T)
    el, sts = items[i]
    el = bytes(el)
    el = W.setk(el, 'SubType', 2)
    el = W.setk(el, 'ReadVar', '$950')
    el = W.setk(el, 'MemLen', 1)
    n = el.count(b'\r\nChangeTime=')
    if n != 1:
        raise SystemExit('ChangeTime xuat hien %d lan' % n)
    el = re.sub(rb'\r\nChangeTime=[^\r\n]*\r\n', b'\r\nEnableVar=1\r\nXVar=$951\r\nYVar=$952\r\n', el, count=1)
    items[i] = (el, sts)
    ini = W._rebuild_screen(ini, T, items)
    for st, t in enumerate(['TP', 'DE']):
        ini = dat_st(ini, i, {'FontSize0': 14, 'FontColor': '#000000'}, state=st)
        ini = chu(ini, i, t, state=st)
    ghi = {'hinh_dong_7_2': {'idx': i, 'x': 100, 'y': 100, 'w': 80, 'h': 64, 'state': '$950', 'XVar': '$951', 'YVar': '$952',
                             'khung': 'hinh trang thai 7.1 cua project 2 ngon ngu, doi SubType + 3 khoa', 'chu_state_0_1': ['TP', 'DE']}}
    return luu('POS3', head, ini, ghi)


# ------------------------------------------------------------------ T-SVG
def t_svg():
    head, ini = nap()
    ini = man_thu(ini, 'T-SVG')
    svg = os.path.join(TA.ICON_DIR, 'fan.svg')
    ghi = {'icon': 'lucide fan.svg', 'nut': []}
    so = {}
    for size in (36, 48, 76, 192):
        ini, r = TA.op_pic_add(ini, [svg], background=NEN, size=size, color='#16181D')
        so[size] = r['pictures'][0]['index']
    # (ten, kich thuoc nut, anh nguon, keo gian)
    ds = [('A40: nguon 48 keo ve 40', 40, 48, True), ('A80: nguon 48 keo len 80', 80, 48, True),
          ('B40: ve san 36, khong keo', 40, 36, False), ('B80: ve san 76, khong keo', 80, 76, False),
          ('C40: nguon 192 thu ve 40', 40, 192, True), ('C80: nguon 192 thu ve 80', 80, 192, True)]
    for k, (ten, canh, nguon, keo) in enumerate(ds):
        x, y = 40 + 150 * k, 60
        ini, i = chep(ini, '2', 24, x, y, props={'Width': canh, 'Height': canh, 'InterLockVar': 'None', 'WriteVar': '$990'})
        ini = gan_anh(ini, i, so[nguon], keo)
        ini = chu(ini, i, '')
        ghi['nut'].append({'idx': i, 'ten': ten, 'x': x, 'y': y, 'canh': canh, 'anh_nguon_px': nguon, 'keo_gian': keo})
    return luu('SVG', head, ini, ghi)


# ------------------------------------------------------------------ T-BTN / T-BTN0
def _btn(smooth):
    head, ini = nap()
    if smooth:
        n = ini.count(b'\r\nElementSmoothFont=0\r\n')
        if n != 1:
            raise SystemExit('ElementSmoothFont=0 xuat hien %d lan' % n)
        ini = ini.replace(b'\r\nElementSmoothFont=0\r\n', b'\r\nElementSmoothFont=1\r\n')
    ini = man_thu(ini, 'T-BTN')
    ghi = {'ElementSmoothFont': int(smooth), 'nut': []}
    ds = [('UseBMPText=1, Arial Black 16 dam (nhu v26)', 1, 'Arial Black', 16), ('UseBMPText=0, Arial Black 16 dam', 0, 'Arial Black', 16),
          ('UseBMPText=1, Arial 24 dam', 1, 'Arial', 24), ('UseBMPText=0, Arial 24 dam', 0, 'Arial', 24)]
    for k, (ten, bmp, font, co) in enumerate(ds):
        x, y = 40 + 240 * k, 60
        ini, j = chep(ini, '2', 0, x, y, props={'Width': 200, 'Height': 90})
        ini = dat_st(ini, j, {'FgColor': '#000000', 'FgFillColor': '#000000', 'BgColor': '#000000'})
        ini, i = chep(ini, '2', 20, x + 10, y + 10, props={'Width': 180, 'Height': 70, 'InterLockVar': 'None', 'WriteVar': '$990',
                                                           'UseBMPText': bmp})
        ini, _ = TM.op_macro_write(ini, '', sid=T, index=i, kind='AfterExecMacro')
        ini = dat_st(ini, i, {'FontColor': '#FFFFFF', 'FgFillColor': '#000000', 'FgColor': '#000000', 'BgColor': '#000000',
                              'FontName0': font, 'FontSize0': co, 'FontBold': 1})
        ini = chu(ini, i, 'START')
        ghi['nut'].append({'idx': i, 'ten': ten, 'x': x + 10, 'y': y + 10, 'w': 180, 'h': 70})
    return luu('BTN' if smooth else 'BTN0', head, ini, ghi)


def t_btn():
    return _btn(True)


def t_btn0():
    return _btn(False)


# ------------------------------------------------------------------ T-ALM
def t_alm():
    head, ini = nap()
    ini = man_thu(ini, 'T-ALM')
    ghi = {}
    ini, i = chep(ini, '1', 28, 10, 10, props={'Width': 1004, 'Height': 200})
    ghi['bang_lich_su_11_1'] = {'idx': i, 'x': 10, 'y': 10, 'w': 1004, 'h': 200}
    ini, i = nhap(ini, AF, '8', 22, 10, 220, w=1004, h=170)
    ghi['bang_dang_co_11_2'] = {'idx': i, 'x': 10, 'y': 220, 'w': 1004, 'h': 170}
    ini, i = nhap(ini, FD, '12', 3, 10, 400, w=1004, h=40)
    ghi['chu_chay_11_4'] = {'idx': i, 'x': 10, 'y': 400, 'w': 1004, 'h': 40}
    ini, i = nhap(ini, FD, '12', 6, 10, 450, w=1004, h=140)
    ghi['bang_tan_suat_11_3'] = {'idx': i, 'x': 10, 'y': 450, 'w': 1004, 'h': 140}
    return luu('ALM', head, ini, ghi)


# ------------------------------------------------------------------ T-SCRIM
def t_scrim():
    head, ini = nap()
    sid = '16'
    a, end, bnd, i, j = W.screen_range(ini, sid)
    scr = ini[bnd[i][0]:bnd[i][1]]
    for k, v in (('DocSizeX', 1024), ('DocSizeY', 600), ('Width', 1024), ('Height', 600), ('CenterSubScreen', 0),
                 ('SubScreenX', 0), ('SubScreenY', 0)):
        scr = W.setk(scr, k, v)
    ini = ini[:bnd[i][0]] + scr + ini[bnd[i][1]:]
    n0 = len(W.elements_of(ini, sid))
    for idx in range(n0):                               # doi 5 phan tu hop thoai vao giua
        el, _ = W.elements_of(ini, sid)[idx]
        ini = dat(ini, idx, {'X': int(W.getk(el, 'X')) + 312, 'Y': int(W.getk(el, 'Y')) + 190}, sid=sid)
    ini, p = chep(ini, '2', 0, 312, 190, to=sid, props={'Width': 400, 'Height': 220})      # tam nen hop thoai (trang)
    ini, s = chep(ini, '2', 0, 0, 0, to=sid, props={'Width': 1024, 'Height': 600, 'RoundRadius': 0})  # lop phu den
    ini = dat_st(ini, s, {'FgColor': '#000000', 'FgFillColor': '#000000', 'BgColor': '#000000'}, sid=sid)
    ini = chen_truoc_aa(ini, s, 'opacity', 128, sid=sid)
    items = W.elements_of(ini, sid)
    items = [items[s], items[p]] + items[:n0]            # thu tu ve: lop phu, tam nen, roi 5 phan tu goc
    ini = W._rebuild_screen(ini, sid, items)
    ghi = {'man': sid, 'lop_phu': {'idx': 0, 'opacity': 128}, 'tam_nen': {'idx': 1, 'x': 312, 'y': 190, 'w': 400, 'h': 220}}
    return luu('SCRIM', head, ini, ghi)


# ------------------------------------------------------------------ T-CURSOR
def t_cursor():
    """Con tro do thi native: EnableAnchorLine + ValueCopyAddr tren do thi 9.1 cua man 2 (4 duong dang bat)."""
    head, ini = nap()
    items = W.elements_of(ini, '2')
    el, sts = items[21]
    el = bytes(el)
    if (W.getk(el, 'Type'), W.getk(el, 'SubType')) != ('9', '1'):
        raise SystemExit('man 2 idx 21 khong phai do thi 9.1')
    ghi = {'man': '2', 'idx': 21, 'EnableAnchorLine': [W.getk(el, 'EnableAnchorLine'), 1], 'duong': []}
    el = W.setk(el, 'EnableAnchorLine', 1)
    ten = {1: 'gas % (W40067)', 4: 'RoR BT (W40063)', 5: 'ET (W40062)', 6: 'BT (W40061)'}
    for n, a in ((1, '$961'), (4, '$964'), (5, '$965'), (6, '$966')):
        if W.getk(el, 'CurveEnable%d' % n) != '1':
            raise SystemExit('duong %d khong bat' % n)
        ghi['duong'].append({'duong': n, 'ten': ten[n], 'MemPos': W.getk(el, 'MemPos%d' % n), 'ValueCopyAddr': [W.getk(el, 'ValueCopyAddr%d' % n), a]})
        el = W.setk(el, 'ValueCopyAddr%d' % n, a)
    ghi['hinh_hoc'] = {k: W.getk(el, k) for k in ('X', 'Y', 'Width', 'Height', 'ShowDTBar', 'ScaleWidth', 'ScaleDock')}
    items[21] = (el, sts)
    ini = W._rebuild_screen(ini, '2', items)
    return luu('CURSOR', head, ini, ghi)


# ------------------------------------------------------------------ T-KPD
def t_kpd():
    """Ban phim so: dat KeyPadLeft/Top/Right/Bottom cho o nhap $M23 (man 2 idx 14)."""
    head, ini = nap()
    el, _ = W.elements_of(ini, '2')[14]
    if W.getk(el, 'WriteVar') != '$M23':
        raise SystemExit('man 2 idx 14 khong phai o $M23')
    cu = {k: W.getk(el, k) for k in ('KeyPadLeft', 'KeyPadTop', 'KeyPadRight', 'KeyPadBottom', 'TitleHeight')}
    moi = {'KeyPadLeft': 60, 'KeyPadTop': 120, 'KeyPadRight': 420, 'KeyPadBottom': 560}
    ini = dat(ini, 14, moi, sid='2')
    return luu('KPD', head, ini, {'man': '2', 'idx': 14, 'o': '$M23', 'cu': cu, 'moi': moi})


# ------------------------------------------------------------------ T-MODE
def khoa_lien_dong(ini, sid, idx, var, level=0, view=1):
    """Dat khoa lien dong. Phan tu chua co InterLockVar: chen 'InterLockLink' + 'InterLockVar' NGAY TRUOC 'InterLockLevel'
       (dung thu tu DIAScreen sinh o nut START man 2), khong noi cuoi khoi."""
    items = W.elements_of(ini, sid)
    el, sts = items[idx]
    el = bytes(el)
    if b'\r\nInterLockVar=' in el:
        el = W.setk(el, 'InterLockVar', var)
    else:
        i = el.find(b'\r\nInterLockLevel=')
        if i < 0:
            raise SystemExit('phan tu %s/%s khong co InterLockLevel' % (sid, idx))
        el = el[:i] + ('\r\nInterLockLink=1\r\nInterLockVar=%s' % var).encode() + el[i:]
    el = W.setk(el, 'InterLockLevel', level)
    el = W.setk(el, 'InterLockViewMode', view)
    items[idx] = (el, sts)
    return W._rebuild_screen(ini, sid, items)


MACRO_NEN_C5 = """IF {Link2}1@W40017 == 1
	#Tat luu time va luu data vao SD
	{Link2}1@W40016 = 0
	{Link2}1@W40017 = 0
	# Tat thanh gat profile 1-30
	FILL({Link2}1@W40201, 0, 30)
ENDIF

#C.5 (Rev 3): chi tinh khoa, KHONG ghi W40001
IF {Link2}1@W40001 == 0
	IF {Link2}1@W40023 == 1
		IF {Link2}1@W40119 == 1
			IF {Link2}1@W40008 == 0
				BITOFF ({Link2}1@B3)
			ELSE
				BITON ({Link2}1@B3)
			ENDIF
		ELSE
			BITON ({Link2}1@B3)
		ENDIF
	ELSE
		IF {Link2}1@W40008 == 0
			BITOFF ({Link2}1@B3)
		ELSE
			BITON ({Link2}1@B3)
		ENDIF
	ENDIF
	BITOFF ({Link2}1@B12)
ELSE
	BITOFF ({Link2}1@B3)
	BITON ({Link2}1@B12)
ENDIF

IF {Link2}1@W40023 == 1
	BITON ({Link2}1@B5)
ELSE
	BITOFF ({Link2}1@B5)
ENDIF

#Khoa o gas khi nguon gas la tu dong (W40015 = 2)
IF {Link2}1@W40015 == 2
	BITON ({Link2}1@B13)
ELSE
	BITOFF ({Link2}1@B13)
ENDIF

IF {Link2}1@W40001 == 0
	IF {Link2}1@W40016 == 0
		BITON ({Link2}1@B4)
	ELSE
		BITOFF ({Link2}1@B4)
	ENDIF
ELSE
	BITON ({Link2}1@B4)
ENDIF

#Reset thong so statistics ve khong.
IF {Link2}1@W40016 == 0
	FILL({Link2}1@W40103, 0, 16)
ENDIF

IF $M29 == 1
	IF $M28 > 50
		$M28 = 50
	ENDIF
ENDIF

IF {Link2}1@W40084 < 45
	{Link2}1@W40124 = 1
ELSE
	{Link2}1@W40124 = 0
ENDIF
"""

MACRO_START_C5 = """IF {Link2}1@W40151 == 1
	IF {Link2}1@W40023 == 1
		IF {Link2}1@W40119 == 1
			{Link2}1@W40001 = 1
		ELSE
			{Link2}1@W40151 = 0
		ENDIF
	ELSE
		IF {Link2}1@W40016 > 0
			IF {Link2}1@W40001 == 0
				OPENSCREEN(16)
				{Link2}1@W40151 = 0
			ENDIF
		ELSE
			{Link2}1@W40001 = 1
		ENDIF
	ENDIF
ENDIF

IF {Link2}1@W40151 == 0
	{Link2}1@W40001 = 0
ENDIF
"""


def t_mode():
    head, ini = nap()
    ghi = {'Bm': 'B12 (khoa doi che do)', 'B13': 'phan chieu W40015 == 2 (khoa o gas)'}
    # (a) nut che do man 2 khoa bang coil rieng B12
    ini = khoa_lien_dong(ini, '2', 91, '{Link2}1@B12')
    ghi['a_nut_che_do'] = {'man': '2', 'idx': 91, 'x': 700, 'y': 0, 'w': 126, 'h': 35}
    # (c2) o gas $M36 + nut +/- khoa bang B13
    for idx in (102, 106, 107):
        ini = khoa_lien_dong(ini, '2', idx, '{Link2}1@B13')
    ghi['c_o_gas'] = {'o_nhap': {'idx': 102, 'x': 873, 'y': 465, 'w': 74, 'h': 50}, 'cong': {'idx': 106, 'x': 944, 'y': 464}, 'tru': {'idx': 107, 'x': 825, 'y': 464}}
    # (e) macro nen + macro nut START theo C.5
    ini, r1 = TM.op_macro_write(ini, MACRO_NEN_C5, kind='BackgroundMacro')
    ini, r2 = TM.op_macro_write(ini, MACRO_START_C5, sid='2', index=20, kind='AfterExecMacro')
    ghi['macro'] = {'nen': r1, 'start': r2}
    # (b) phan tu an/hien theo B5: ban sao o so BT, dat o goc tren (x 600, y 2)
    ini, i = chep(ini, '2', 10, 600, 2, to='2', props={'Width': 90, 'Height': 30, 'VisibleVar': '{Link2}1@B5'})
    ghi['b_an_hien_B5'] = {'idx': i, 'x': 600, 'y': 2, 'w': 90, 'h': 30}
    return luu('MODE', head, ini, ghi)


def t_modeb():
    """Bien the (c1): khoa o nhap gas bang BIT CUA WORD - InterLockVar = {Link2}1@W40015.1 (bit 1 = gia tri 2)."""
    head, ini = nap()
    ini = khoa_lien_dong(ini, '2', 102, '{Link2}1@W40015.1', level=0, view=1)
    return luu('MODEB', head, ini, {'o_nhap_gas': {'man': '2', 'idx': 102, 'InterLockVar': '{Link2}1@W40015.1'}})


# ------------------------------------------------------------------ T-USER
LUA_USER = """-- T-USER (AP0): ghi tài khoản và cấp đăng nhập hiện tại ra bộ nhớ trong $950..$975
while true do
    local ret, name, level = account.GetCurrentLogin()
    if ret == nil then ret = 9991 end
    mem.inter.Write(950, tonumber(ret) or 9992)
    mem.inter.Write(951, tonumber(level) or 9993)
    if name ~= nil then
        mem.inter.Write(952, string.len(name))
        mem.inter.WriteAscii(960, name .. "                ", 16)
    else
        mem.inter.Write(952, 9994)
    end
    local lv = sys.GetInterParam("ACCOUNT_LEVEL")
    mem.inter.Write(953, tonumber(lv) or 9995)
    local ac = sys.GetInterParam("ALARM_COUNT")
    mem.inter.Write(954, tonumber(ac) or 9996)
    mem.inter.Write(955, (mem.inter.Read(955) + 1) % 30000)   -- nhịp đếm: Lua đang chạy
    sys.Sleep(500)
end
"""


def t_user():
    head, ini = nap()
    ini, r = W._op_set_lua(ini, LUA_USER)
    return luu('USER', head, ini, {'lua': r, 'o_nho': {'$950': 'ret', '$951': 'level', '$952': 'do dai ten', '$953': 'ACCOUNT_LEVEL',
                                                      '$954': 'ALARM_COUNT', '$955': 'nhip dem', '$960..': 'ten (ASCII)'}})


LUA_USER2 = """-- T-USER2 (AP0): tạo một tài khoản THỬ rồi đăng nhập bằng Lua, ghi tên + cấp ra $950..$975
-- (không dùng tài khoản thật của máy; bộ nhớ mô phỏng 'v28-thu' bị xoá sau khi thử)
local r1 = account.Add("thu", "1234", 2)
mem.inter.Write(956, tonumber(r1) or 9997)
local r2 = account.Login("thu", "1234")
mem.inter.Write(957, tonumber(r2) or 9998)
while true do
    local ret, name, level = account.GetCurrentLogin()
    if ret == nil then ret = 9991 end
    mem.inter.Write(950, tonumber(ret) or 9992)
    mem.inter.Write(951, tonumber(level) or 9993)
    if name ~= nil then
        mem.inter.Write(952, string.len(name))
        mem.inter.WriteAscii(960, name .. "                ", 16)
    else
        mem.inter.Write(952, 9994)
    end
    local lv = sys.GetInterParam("ACCOUNT_LEVEL")
    mem.inter.Write(953, tonumber(lv) or 9995)
    mem.inter.Write(955, (mem.inter.Read(955) + 1) % 30000)
    sys.Sleep(500)
end
"""


def t_user2():
    head, ini = nap()
    ini, r = W._op_set_lua(ini, LUA_USER2)
    ini, i = nhap(ini, SANG, '4', 19, 560, 4, w=130, h=27, to='2')
    ini = dat(ini, i, {'ReadVar': '$960', 'StringLen': 16}, sid='2')
    return luu('USER2', head, ini, {'lua': r, 'o_hien_ten': {'man': '2', 'idx': i, 'x': 560, 'y': 4, 'w': 130, 'h': 27, 'doc': '$960'},
                                    'tai_khoan_thu': 'thu / cap 2 (tao bang Lua, chi ton tai trong bo nho mo phong)'})


def t_user3():
    """Ten nguoi dang nhap bang MACRO (khong Lua): chep NGUYEN 5 ban ghi dong macro tu project HMI_AThanh.dpa cua Sang
       (if CurrentUserLevel == 0 / FILLASC / else / BMOV(..., ACCOUNT, 20) / ENDIF), doi $5500 -> $960, noi vao cuoi
       macro dong ho cua v26; them o hien chuoi 5.2 (cung chep tu file do) doc $960."""
    import dpa_macro_compiler as mcc
    import dpa_parser as P
    head, ini = nap()
    h2, sang = W.decode(SANG)
    a2, b2, _ = TM._macro_span(sang, None, None, 'ClockMacro', None)
    body2 = sang[a2:b2]
    body2 = body2[body2.index(b'\r\n') + 2:]
    recs = P.macro_parse(body2)
    lay = recs[131:136]
    if lay[0][1][1] != b'CURRENTUSERLEVEL' or lay[3][1][2] != b'ACCOUNT':
        raise SystemExit('khong dung 5 dong mong doi trong macro cua Sang')
    moi = []
    for code, strs, flags in lay:
        strs = [s.replace(b'$5500', b'$960') for s in strs]
        moi.append((code, strs, flags))
    them = mcc.build(moi)[len(mcc.HDR):]
    a, b, key = TM._macro_span(ini, None, None, 'ClockMacro', None)
    old = ini[a:b]
    old_body = old[old.index(b'\r\n') + 2:]
    new_body = old_body + them
    ini = ini[:a] + ('%s=%d\r\n' % (key, len(new_body))).encode() + new_body + ini[b:]
    ini, i = nhap(ini, SANG, '4', 19, 560, 4, w=130, h=27, to='2')
    ini = dat(ini, i, {'ReadVar': '$960', 'StringLen': 16}, sid='2')
    return luu('USER3', head, ini, {'dong_macro_them': [s[0].decode('latin1') for _, s, _ in moi],
                                    'o_hien_ten': {'man': '2', 'idx': i, 'x': 560, 'y': 4, 'w': 130, 'h': 27, 'doc': '$960'}})


# ------------------------------------------------------------------ T-HB
MACRO_HB = """
#T-HB (AP0): giay rang W40069 dung yen qua 3 s trong luc me dang rang -> $970 = 1
IF {Link2}1@W40069 == $971
	$972 = $972 + 1
ELSE
	$971 = {Link2}1@W40069
	$972 = 0
ENDIF
IF $972 > 30
	$972 = 31
	$973 = 0
	IF {Link2}1@W40001 == 1
		IF {Link2}1@W40082 > 0
			IF {Link2}1@W40083 == 0
				$973 = 1
			ENDIF
		ENDIF
	ENDIF
	$970 = $973
ELSE
	$970 = 0
ENDIF
"""


def t_font3():
    """Bo sung T-FONT: (1) co chu lon hon 48 co that khong; (2) chu VE LUC CHAY (nut UseBMPText=0) co du dau Viet/Ba Lan khong."""
    head, ini = nap()
    ini = man_thu(ini, 'T-FONT3')
    ghi = {'tinh': [], 'so': [], 'nut': []}
    co = [44, 52, 60, 64, 72, 96]
    for c, sz in enumerate(co):
        x = 6 + 170 * c
        ini, i = chep(ini, '2', 5, x, 6, props={'Width': 166, 'Height': 110})
        ini = dat_st(ini, i, {'FontName0': 'Arial', 'FontSize0': sz, 'FontBold': 1, 'FontAlign': 33, 'FontColor': '#000000'})
        ini = chu(ini, i, '21.5')
        ghi['tinh'].append({'idx': i, 'co': sz, 'x': x, 'y': 6, 'w': 166, 'h': 110})
        ini, i = chep(ini, '2', 10, x, 126, props={'Width': 166, 'Height': 110, 'IntNum': 2})
        ini = dat_st(ini, i, {'FontName0': 'Arial', 'FontSize0': sz, 'FontBold': 1, 'FontAlign': 33, 'FontColor': '#000000'})
        ghi['so'].append({'idx': i, 'co': sz, 'x': x, 'y': 126, 'w': 166, 'h': 110})
    cau = 'Żółć ąę ŚŹŃ – Đầu đốt hạt'
    for k, (font, bmp) in enumerate([('Arial', 0), ('Noto Sans', 0), ('Arial', 1)]):
        y = 260 + 80 * k
        ini, i = chep(ini, '2', 20, 10, y, props={'Width': 620, 'Height': 70, 'InterLockVar': 'None', 'WriteVar': '$990', 'UseBMPText': bmp})
        ini, _ = TM.op_macro_write(ini, '', sid=T, index=i, kind='AfterExecMacro')
        ini = dat_st(ini, i, {'FontName0': font, 'FontSize0': 24, 'FontBold': 0, 'FontColor': '#000000'})
        ini = chu(ini, i, cau)
        ghi['nut'].append({'idx': i, 'font': font, 'UseBMPText': bmp, 'x': 10, 'y': y, 'w': 620, 'h': 70})
    return luu('FONT3', head, ini, ghi)


def t_mode2():
    """Bo sung T-MODE (b): chieu cua VisibleVar theo VisibleCondition 1 va 0 (B5 = 1 khi tu dong - macro nen v26)."""
    head, ini = nap()
    ghi = []
    for x, dk in ((600, 1), (500, 0)):
        ini, i = chep(ini, '2', 10, x, 2, to='2', props={'Width': 90, 'Height': 30, 'VisibleVar': '{Link2}1@B5', 'VisibleCondition': dk})
        ghi.append({'idx': i, 'x': x, 'y': 2, 'w': 90, 'h': 30, 'VisibleCondition': dk})
    return luu('MODE2', head, ini, {'phan_tu': ghi})


MACRO_CHOT = """
#T-ALM2 (AP0): chot ma nghiem trong (>= 401) vao $990 cho toi khi nguoi van hanh xac nhan ($990 = 0)
IF {Link2}1@W40041 >= 401
	$990 = {Link2}1@W40041
ENDIF
"""


def t_alm2():
    """Bo sung T-ALM: giu canh bao nghiem trong bang macro chot + dong canh bao tren o chot $990 (khong can sua firmware)."""
    import dpa_macro_compiler as mcc
    import dpa_parser as P
    import t_alarm_macro as A
    head, ini = nap()
    # 1) macro chot noi vao cuoi macro dong ho
    a, b, key = TM._macro_span(ini, None, None, 'ClockMacro', None)
    old = ini[a:b]
    old_body = old[old.index(b'\r\n') + 2:]
    src = MACRO_CHOT.strip('\n').split('\n')
    them = mcc.build([mcc.compile_line(s) for s in src])[len(mcc.HDR):]
    new_body = old_body + them
    ini = ini[:a] + ('%s=%d\r\n' % (key, len(new_body))).encode() + new_body + ini[b:]
    # 2) hai dong canh bao tren $990: 401 va 410 (chep cau truc tu dong 401/410 dang co)
    data = P.load(SRC)
    ma2no = {}
    for al in P.alarms(data):
        m = re.match(r'\s*(\d{1,3})\s*-', al['messages'][0] if al['messages'] else '')
        if m:
            ma2no[int(m.group(1))] = al['no']
    s0, s1 = W._sec(ini, 'Alarm')
    blk = ini[s0:s1]
    ids = [int(x) for x in re.findall(rb'\r\nAlarmEnable(\d{3})=', blk)]

    def muc(b_, no):
        pos = sorted((int(m.group(1)), m.start() + 2) for m in re.finditer(rb'\r\nAlarmEnable(\d{3})=', b_))
        i = [k for k, (n, _) in enumerate(pos) if n == no][0]
        return pos[i][1], (pos[i + 1][1] if i + 1 < len(pos) else len(b_))

    them_cb = []
    for ma, en in ((401, 'LATCHED 401 - FIRE ALARM: BT exceeded 250°C (press ACK)'), (410, 'LATCHED 410 - Burner ignition failed (press ACK)')):
        new = max(ids) + 1
        a2, b2 = muc(blk, ma2no[ma])
        e = A._renumber(blk[a2:b2], ma2no[ma], new)
        k = '%03d' % new
        e = b'\r\n' + e
        e = W.setk(e, 'AlarmVar' + k, '$990')
        e = W.setk(e, 'AlarmEnable' + k, 1)
        e = W.setk(e, 'AlarmTriggerMax%s-001' % k, ma)
        e = W.setstr(e, 'wMessageLen%s-000' % k, en)
        e = W.setstr(e, 'wMessageLen%s-001' % k, en)
        blk = blk + e[2:]
        ids.append(new)
        them_cb.append({'so': new, 'ma': ma})
    ini = ini[:s0] + blk + ini[s1:]
    # 3) man thu: bang lich su + bang dang co
    ini = man_thu(ini, 'T-ALM2')
    ini, i1 = chep(ini, '1', 28, 10, 10, props={'Width': 1004, 'Height': 220})
    ini, i2 = nhap(ini, AF, '8', 22, 10, 250, w=1004, h=200)
    return luu('ALM2', head, ini, {'macro_chot': src, 'canh_bao_them': them_cb, 'bang_lich_su': i1, 'bang_dang_co': i2, 'o_chot': '$990'})


MACRO_HB_TIME = """
#T-HB2a (AP0): do bo cuc cua GETSYSTEMTIME
$980 = GETSYSTEMTIME
"""

# T-HB2: do bang DONG HO HE THONG (giay o $986 - do o HB2a), khong dem nhip macro
MACRO_HB2 = """
#T-HB2 (AP0): giay rang W40069 khong doi qua 3 giay THEO DONG HO HE THONG -> $970 = 1 (chi khi me dang rang)
$980 = GETSYSTEMTIME
IF {Link2}1@W40069 == $971
	$976 = $986 + 60
	$976 = $976 - $975
	IF $976 >= 60
		$976 = $976 - 60
	ENDIF
	IF $976 >= 3
		$977 = 1
	ENDIF
ELSE
	$971 = {Link2}1@W40069
	$975 = $986
	$977 = 0
ENDIF
$973 = 0
IF $977 == 1
	IF {Link2}1@W40001 == 1
		IF {Link2}1@W40082 > 0
			IF {Link2}1@W40083 == 0
				$973 = 1
			ENDIF
		ENDIF
	ENDIF
ENDIF
$970 = $973
"""


def _noi_macro_dong_ho(ma, khoi, ghi_chu):
    import dpa_macro_compiler as mcc
    head, ini = nap()
    a, b, key = TM._macro_span(ini, None, None, 'ClockMacro', None)
    old = ini[a:b]
    old_body = old[old.index(b'\r\n') + 2:]
    src = khoi.strip('\n').split('\n')
    loi = mcc.check_structure(src)
    if loi:
        raise SystemExit('cau truc khoi macro moi sai: %s' % loi)
    them = mcc.build([mcc.compile_line(s) for s in src])[len(mcc.HDR):]
    new_body = old_body + them
    ini = ini[:a] + ('%s=%d\r\n' % (key, len(new_body))).encode() + new_body + ini[b:]
    return luu(ma, head, ini, dict(ghi_chu, dong_them=len(src)))


def t_hb2a():
    return _noi_macro_dong_ho('HB2a', MACRO_HB_TIME, {'muc_dich': 'do bo cuc GETSYSTEMTIME tai $980..'})


def t_hb2():
    return _noi_macro_dong_ho('HB2', MACRO_HB2, {'o_nho': {'$970': 'co mat nhip', '$971': 'giay rang lan truoc', '$975': 'giay he thong luc doi',
                                                           '$976': 'so giay dung yen (mod 60)', '$977': 'chot dung yen >= 3 s'}})


def t_hb():
    """Do 04/10/2026: bien dich lai TOAN BO macro dong ho bang trinh bien dich cua bo cong cu lech 1 byte co o dong 'CALL 11'
       (00 -> 01). Vi vay KHONG viet lai macro cu: giu nguyen byte cu, chi NOI THEM cac ban ghi dong moi vao cuoi."""
    import dpa_macro_compiler as mcc
    head, ini = nap()
    a, b, key = TM._macro_span(ini, None, None, 'ClockMacro', None)
    old = ini[a:b]
    hdr_end = old.index(b'\r\n') + 2
    old_body = old[hdr_end:]
    if not old_body.startswith(mcc.HDR):
        raise SystemExit('macro dong ho khong co header REV')
    src = MACRO_HB.strip('\n').split('\n')
    loi = mcc.check_structure(src)
    if loi:
        raise SystemExit('cau truc khoi macro moi sai: %s' % loi)
    them = mcc.build([mcc.compile_line(s) for s in src])[len(mcc.HDR):]
    new_body = old_body + them
    ini = ini[:a] + ('%s=%d\r\n' % (key, len(new_body))).encode() + new_body + ini[b:]
    return luu('HB', head, ini, {'macro_dong_ho': {'byte_cu': len(old_body), 'byte_moi': len(new_body), 'dong_them': len(src)},
                                 'o_nho': {'$970': 'co mat nhip', '$971': 'giay lan truoc', '$972': 'so nhip 100 ms dung yen'}})


# ------------------------------------------------------------------ T-CURVE (bo sung): OffsetVar + EnableTimeLapseCurve
def _do_thi_man2(sua, ma, ghi):
    head, ini = nap()
    items = W.elements_of(ini, '2')
    el, sts = items[21]
    el = bytes(el)
    if (W.getk(el, 'Type'), W.getk(el, 'SubType')) != ('9', '1'):
        raise SystemExit('man 2 idx 21 khong phai do thi 9.1')
    for k, v in sua.items():
        ghi.setdefault('khoa', {})[k] = [W.getk(el, k), v]
        el = W.setk(el, k, v)
    items[21] = (el, sts)
    ini = W._rebuild_screen(ini, '2', items)
    return luu(ma, head, ini, ghi)


def t_curve2():
    """OffsetVarN cua do thi 9.1: gan dia chi noi cho duong 6 (BT) va duong 5 (ET) -> ghi gia tri luc chay xem duong co doi cho / an di khong."""
    return _do_thi_man2({'OffsetVar6': '$967', 'OffsetVar5': '$968'}, 'CURVE2',
                        {'man': '2', 'idx': 21, 'y': 'OffsetVar6 = $967 (duong BT, W40061) ; OffsetVar5 = $968 (duong ET, W40062)'})


def t_curve3():
    """EnableTimeLapseCurve = 1 tren do thi 9.1 (ung vien cho 'duong nen')."""
    return _do_thi_man2({'EnableTimeLapseCurve': 1}, 'CURVE3', {'man': '2', 'idx': 21})


def _xy_tren_do_thi(ma, ref, them=None):
    """Do thi X-Y 8.2 (mau Delta Full_Element_Demo man 13 idx 1), nen trong suot, dat DE LEN vung ve cua do thi 9.1 man 2:
       ung vien cho 'duong nen' (ho so tham chieu). X = giay ($800..), Y = BT x10 ($830..), so diem $860, co ve so 3 (W40052 bit 2)."""
    head, ini = nap()
    ini, i = nhap(ini, FD, '13', 1, 46, 48, w=780, h=437, to='2')
    props = {'ReadVarX': '$800', 'ReadVarY': '$830', 'SampleNumber': '$860', 'MaxSampleNumber': 30, 'HorizMin1': 0, 'HorizMax1': 600,
             'VertMin1': 0, 'VertMax1': 3000, 'HorizLine': 0, 'VertLine': 0, 'CurveWidth1': 2, 'CurveColor1': 8421504, 'Connect': 1,
             'RefereceCurve': ref}
    props.update(them or {})
    el, _ = W.elements_of(ini, '2')[i]
    cu = {k: W.getk(el, k) for k in list(props) + ['Translucent', 'SampleFlag', 'nField', 'GetValLine']}
    ini = dat(ini, i, props, sid='2')
    return luu(ma, head, ini, {'man': '2', 'idx': i, 'x': 46, 'y': 48, 'w': 780, 'h': 437, 'cu': cu, 'moi': props})


def t_curve4():
    return _xy_tren_do_thi('CURVE4', 0)


def t_curve5():
    return _xy_tren_do_thi('CURVE5', 1)


def t_curve6():
    """Nhu CURVE4 nhung Translucent = 0 (so voi 1) de biet khoa nao cho nen trong suot."""
    return _xy_tren_do_thi('CURVE6', 0, {'Translucent': 0})


def t_curve7():
    """Do thi 9.1 KHONG co khoa VisibleVar. Thu chen 3 khoa an/hien (nhu o so 5.1) vao do thi man 2: B5 = 1 (tu dong) thi an.
       Neu chay duoc -> an/hien kenh bang HAI do thi chong nhau (mot du kenh, mot it kenh)."""
    head, ini = nap()
    for k, v in (('VisibleLink', 1), ('VisibleVar', '{Link2}1@B5'), ('VisibleCondition', 1)):
        ini = chen_truoc_aa(ini, 21, k, v, sid='2')
    el, _ = W.elements_of(ini, '2')[21]
    return luu('CURVE7', head, ini, {'man': '2', 'idx': 21, 'chen': {k: W.getk(el, k) for k in ('VisibleLink', 'VisibleVar', 'VisibleCondition')}})


def _cursor_bien_the(ma, them=None, ngon_ngu=None):
    """Nhu T-CURSOR (EnableAnchorLine + ValueCopyAddr) + doi them khoa do thi / ngon ngu mac dinh (CURSOR-PROOF-12, -13)."""
    import t_lua_project as TL
    head, ini = nap()
    items = W.elements_of(ini, '2')
    el, sts = items[21]
    el = W.setk(bytes(el), 'EnableAnchorLine', 1)
    for n, a in ((1, '$961'), (4, '$964'), (5, '$965'), (6, '$966')):
        el = W.setk(el, 'ValueCopyAddr%d' % n, a)
    ghi = {'man': '2', 'idx': 21, 'them': {}}
    for k, v in (them or {}).items():
        ghi['them'][k] = [W.getk(el, k), v]
        el = W.setk(el, k, v)
    items[21] = (el, sts)
    ini = W._rebuild_screen(ini, '2', items)
    if ngon_ngu is not None:
        r = TL.op_language_default(ini, ngon_ngu)
        ini = r[0] if isinstance(r, tuple) else r
        ghi['DefaultLanguage'] = ngon_ngu
    return luu(ma, head, ini, ghi)


def t_cursorb():
    return _cursor_bien_the('CURSORB', {'ShowDTBar': 1})


def t_cursorv():
    return _cursor_bien_the('CURSORV', ngon_ngu=1)


HAM = {'CURSORB': t_cursorb, 'CURSORV': t_cursorv, 'CURVE7': t_curve7, 'CURVE4': t_curve4, 'CURVE5': t_curve5, 'CURVE6': t_curve6, 'CURVE2': t_curve2, 'CURVE3': t_curve3, 'CURSOR': t_cursor, 'KPD': t_kpd, 'MODE': t_mode, 'MODEB': t_modeb, 'USER': t_user, 'USER2': t_user2, 'USER3': t_user3, 'HB': t_hb, 'HB2a': t_hb2a, 'HB2': t_hb2,
       'FONT3': t_font3, 'MODE2': t_mode2, 'ALM2': t_alm2,
       'DASH': t_dash, 'DASH2': t_dash2, 'FONT': t_font, 'ARC': t_arc, 'POS': t_pos, 'POS3': t_pos3, 'SVG': t_svg, 'BTN': t_btn, 'BTN0': t_btn0,
       'ALM': t_alm, 'SCRIM': t_scrim}

if __name__ == '__main__':
    for ma in sys.argv[1:]:
        if ma not in HAM:
            raise SystemExit('khong co thu nghiem %s; co: %s' % (ma, ' '.join(HAM)))
        HAM[ma]()
