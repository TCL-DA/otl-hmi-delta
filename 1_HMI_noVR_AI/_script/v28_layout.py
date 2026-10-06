# -*- coding: utf-8 -*-
"""v28_layout.py - MOT bang toa do nguon cua HMI OTL-30A v28 (AP1 buoc 4 va 5; KE-HOACH Rev 4 muc 5.4).
   python v28_layout.py ve     -> 6 mockup PNG 1024x600 + ban ke phan tu (.json) vao thiet-ke/mockup/
   python v28_layout.py ghi    -> dung o AP3 (chua duoc phep: can cong G1, G2 va lenh "lam AP3")

   Moi so do (mau, co chu, o cham) lay tu thiet-ke/tokens.json - KHONG chep so vao tung man.
   Moi chu lay tu thiet-ke/NGU-NGHIA.md muc 5 va 7.1 (nhan da duoc chu may chot o cong G0b).
   Ham chu() TU CHOI chu tran o: thu Arial -> Arial Narrow (chi cho chuoi KHONG co dau tieng Viet: font Arial Narrow
   tren may thieu cac ky tu u, o, a co dau - do 04/10/2026) -> bao loi. Khong co chu de, khong co chu tran.
   Mockup la ban ve PIL, KHONG phai anh runtime. File .dpa that khong bi dung toi."""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding='utf-8')

HS = 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc'
TK = HS + '/thiet-ke'
RA = TK + '/mockup'
TOK = json.load(open(TK + '/tokens.json', encoding='utf-8'))
MAU, CO, LUOI, BO = TOK['mau'], TOK['chu'], TOK['luoi'], TOK['bo']
S = 2                                      # ve gap 2 roi thu nho -> net va chu min
FNT = {(0, 0): 'arial.ttf', (0, 1): 'arialbd.ttf', (1, 0): 'arialn.ttf', (1, 1): 'arialnb.ttf'}
DO_KHOA = '#D32F2F'                        # bien cam cua Delta (ve mo phong)
LUOI_NHAT = '#E3E6E9'


# ============================================================ BANG TOA DO NGUON (px that tren panel 1024x600)
def _bo3(y):
    return {'tru': (732, y, 802, y + 70), 'o': (816, y, 932, y + 70), 'cong': (946, y, 1016, y + 70)}


L = {
    # --- khung co dinh tren moi man chinh (R-NAV-01)
    'dai-trang-thai': (732, 8, 1016, 48), 'chip-che-do': (738, 13, 902, 43), 'huy-hieu': (912, 13, 1010, 43),
    'nav': [(8 + 100 * i, 522, 94 + 100 * i, 592) for i in range(3)],     # 86 px (5.4 ghi 84): "Cảnh báo" cách biên 8 px (R-QA-04)
    'vach-chia': (301, 530, 301, 584),                                      # giua khe 14 px nav <-> dock (R-NAV-02: khe hoac vach chia)
    'dock': [(308 + 102 * i, 522, 396 + 102 * i, 592) for i in range(7)],
    # --- man van hanh chung (SID 2): cot trai. Hang moc cao 70 px vi tho sua nguong DE/FCs giua me (DNTD-10)
    'hang-moc': (8, 8, 718, 78),
    'moc.ho-so': (8, 8, 130, 78), 'moc.nap': (130, 8, 198, 78), 'moc.tp': (198, 8, 266, 78),
    'moc.de': (266, 8, 422, 78), 'moc.de.gieng': (270, 8, 340, 78),
    'moc.fcs': (422, 8, 578, 78), 'moc.fcs.gieng': (426, 8, 496, 78),
    'moc.dev': (578, 8, 648, 78), 'moc.xa': (648, 8, 718, 78),
    'tien-trinh': (130, 80, 718, 84),
    'do-thi': (8, 86, 718, 508), 'do-thi.dai-con-tro': (8, 86, 718, 126), 'do-thi.vung-ve': (54, 101, 678, 480),
    # --- man van hanh chung: cot phai
    'bt': (732, 56, 870, 140), 'et': (878, 56, 1016, 140),
    'gas': _bo3(154), 'gio': _bo3(238), 'trong': _bo3(322),
    'che-do': (732, 406, 844, 476), 'start': (858, 406, 1016, 476),     # 112 + 14 + 158 = 284
    'con-tro': (732, 482, 1016, 508),
    # --- man phu: hang tieu de
    've': (8, 8, 94, 78),
    'trang-truoc': (564, 8, 634, 78), 'trang-sau': (648, 8, 718, 78), 'lam-moi': (466, 8, 550, 78),
    # --- man ho so (SID 6, 12, 13): 2 cot x 5 dong = 10 ho so moi trang (giu R-MOD-08)
    'hs.cot': [8, 370], 'hs.dong': [92 + 84 * i for i in range(5)],
    'hs.chon': (732, 56, 1016, 138), 'hs.moc': (732, 146, 1016, 238),
    'hs.de': (790, 246, 860, 316), 'hs.fcs': (936, 246, 1006, 316),
    'hs.nhiet-nap': (900, 330, 1016, 400),
    'hs.nut': [(732, 414, 817, 484), (831, 414, 916, 484), (930, 414, 1016, 484)],
    # --- hop xac nhan: man phu nho, khong nen mo (DNTD-03), khong che dai trang thai
    'hop': (150, 180, 570, 420), 'hop.huy': (178, 336, 338, 406), 'hop.dong-y': (382, 336, 542, 406),
    # --- man canh bao
    'cb.tab': [(382, 8, 484, 78), (498, 8, 600, 78), (614, 8, 718, 78)],
    'cb.dang-co': (8, 92, 718, 250), 'cb.lich-su': (8, 264, 718, 508),
    'cb.xac-nhan-the': (732, 56, 1016, 250), 'cb.xac-nhan': (744, 168, 1004, 238),
}

# ============================================================ CHU (NGU-NGHIA.md muc 5, 7.1)
CHU = {
    'vi': {
        'thuong': 'RANG THƯỜNG', 'tu-dong': 'RANG TỰ ĐỘNG', 'nav': ['Cài đặt', 'Hồ sơ', 'Cảnh báo'],
        'dock': ['Lệnh gas', 'Nạp liệu', 'Mở cửa\ntrống', 'Mở cửa\nxả khay', 'Quạt\nlàm nguội', 'Tay đảo', 'Buồng\nđốt khói'],
        'gas': 'Gas', 'gio': 'Gió', 'trong': 'Trống', 'tho': 'Thợ', 'auto': 'Tự động', 'thuc': 'Thực', 'cai': 'Cài',
        'che-do': 'Chế độ', 'cd-thuong': 'Rang thường', 'cd-auto': 'Tự động', 'dang-co-me': 'Đang có mẻ',
        'start': 'Bắt đầu mẻ', 'stop': 'Dừng chương trình', 'gas-tat': 'Gas sẽ tắt', 'gas-giu': 'Gas KHÔNG tắt',
        'nap': 'Nạp', 'xa': 'Xả', 'nguong': 'Ngưỡng', 'me': 'Mẻ', 'ho-so': 'Hồ sơ', 've': 'Vận hành', 'phut': 'phút',
        'truoc': 'Trước', 'sau': 'Sau', 'lam-moi': 'Làm mới',
        'nguon-ho-so': 'Hồ sơ',     # rut gon cua "Tu dong (theo ho so)" (NGU-NGHIA muc 8) vi khong vua o 116 px - DNTD-12, chot o G1
    },
    'en': {
        'thuong': 'MANUAL ROAST', 'tu-dong': 'AUTO ROAST', 'nav': ['Settings', 'Profiles', 'Alarms'],
        'dock': ['Gas\ncommand', 'Charge', 'Drum\ndrop', 'Tray\ndischarge', 'Cooling\nfan', 'Mixer', 'Afterburner'],
        'gas': 'Gas', 'gio': 'Air', 'trong': 'Drum', 'tho': 'Hand', 'auto': 'Auto', 'thuc': 'Actual', 'cai': 'Set',
        'che-do': 'Mode', 'cd-thuong': 'Manual', 'cd-auto': 'Auto', 'dang-co-me': 'Batch running',
        'start': 'Start batch', 'stop': 'Stop program', 'gas-tat': 'Gas will shut off', 'gas-giu': 'Gas stays ON',
        'nap': 'Charge', 'xa': 'Drop', 'nguong': 'Threshold', 'me': 'Batch', 'ho-so': 'Profile', 've': 'Operate', 'phut': 'min',
        'truoc': 'Back', 'sau': 'Next', 'lam-moi': 'Refresh',
        'nguon-ho-so': 'Profile',
    },
}
DOCK_ICON = ['lua', 'nap-lieu', 'mo-cua-trong', 'xa-khay', 'quat-lam-nguoi', 'tay-dao', 'buong-dot-khoi']
NAV_ICON = ['cai-dat', 'ho-so', 'canh-bao']
KY_TU_PHU = '‹›–—…°·ΔΩ≥≤'


# ============================================================ BO VE
def _f(co, dam=0, hep=0):
    return ImageFont.truetype('C:/Windows/Fonts/' + FNT[(hep, dam)], int(co * S))


def rong(s, co, dam=0, hep=0):
    l, t, r, b = _f(co, dam, hep).getbbox(s)
    return (r - l) / S


def hep_duoc(s):
    """Arial Narrow tren may chi co 656 ky tu: thieu chu co dau tieng Viet -> chi dung cho chuoi Latin-1."""
    return all(ord(c) < 256 or c in KY_TU_PHU for c in s)


class Ve:
    def __init__(self, ten, mo_ta):
        self.ten, self.mo_ta = ten, mo_ta
        self.im = Image.new('RGB', (1024 * S, 600 * S), MAU['page'])
        self.d = ImageDraw.Draw(self.im)
        self.pt, self.loi, self.icons = [], [], []
        self.lop = 0                                        # 0 = man nen, 1 = man phu (hop xac nhan) ve de len

    def _h(self, hop):
        return tuple(int(round(v * S)) for v in hop)

    def khoi(self, hop, nen, vien=None, bo=0, day=1):
        self.d.rounded_rectangle(self._h((hop[0], hop[1], hop[2] - 1, hop[3] - 1)), int(bo * S), fill=MAU.get(nen, nen) if nen else None,
                                 outline=MAU.get(vien, vien) if vien else None, width=int(day * S))
        self.pt.append({'loai': 'khung', 'lop': self.lop, 'hop': [round(a, 1) for a in hop]})    # de kiem le chu toi bien khung (K12)

    def net(self, p, mau, day=1):
        self.d.line([(x * S, y * S) for x, y in p], fill=MAU.get(mau, mau), width=max(1, int(day * S)), joint='curve')

    def cham_tron(self, cx, cy, r, dac, mau_dac='state-run', mau_rong='muted', day=1.5):
        """Ky hieu trang thai: DAC = dang bat / da qua ; VONG rong = tat / chua toi (hinh khac nhau, khong chi mau)."""
        if dac:
            self.d.ellipse(self._h((cx - r, cy - r, cx + r, cy + r)), fill=MAU[mau_dac])
        else:
            self.d.ellipse(self._h((cx - r, cy - r, cx + r, cy + r)), outline=MAU[mau_rong], width=int(day * S))

    def chu(self, hop, s, co, mau='ink', dam=0, can='l', nen='card', le=8, vai='nhan', doc='m', hep=None, buoc=None):
        """Chu trong o hop. Nhieu dong: xuong dong bang \\n. TU CHOI neu tran."""
        x0, y0, x1, y1 = hop
        dong = s.split('\n')
        cho = (x1 - x0) - 2 * le
        dung_hep = 0
        if hep == 1 or (hep is None and max(rong(t, co, dam, 0) for t in dong) > cho):
            if hep_duoc(s):
                dung_hep = 1
            elif hep == 1:
                self.loi.append('FONT: "%s" co dau tieng Viet, khong dung duoc Arial Narrow' % s)
        w = max(rong(t, co, dam, dung_hep) for t in dong)
        buoc = buoc or (co + 3)
        cao = buoc * (len(dong) - 1) + co * 0.75          # chieu cao muc that cua chu Arial ~ 0,72 co
        if w > cho + 0.5 or cao > (y1 - y0):
            self.loi.append('CHU TRAN: "%s" co %d rong %.0f/%.0f cao %.0f/%d tai %s' % (s.replace('\n', ' / '), co, w, cho, cao, y1 - y0, tuple(int(a) for a in hop)))
        f = _f(co, dam, dung_hep)
        yc0 = {'m': (y0 + y1) / 2 - buoc * (len(dong) - 1) / 2, 't': y0 + co / 2 + 2, 'b': y1 - co / 2 - 2 - buoc * (len(dong) - 1)}[doc]
        for i, t in enumerate(dong):
            yc = yc0 + buoc * i
            if can == 'l':
                self.d.text(((x0 + le) * S, yc * S), t, font=f, fill=MAU.get(mau, mau), anchor='lm')
            elif can == 'r':
                self.d.text(((x1 - le) * S, yc * S), t, font=f, fill=MAU.get(mau, mau), anchor='rm')
            else:
                self.d.text(((x0 + x1) / 2 * S, yc * S), t, font=f, fill=MAU.get(mau, mau), anchor='mm')
        mx = {'l': x0 + le, 'r': x1 - le - w}.get(can, (x0 + x1) / 2 - w / 2)     # hop MUC chu that (de kiem K5)
        muc = [round(mx, 1), round(yc0 - co * 0.375, 1), round(mx + w, 1), round(yc0 + buoc * (len(dong) - 1) + co * 0.375, 1)]
        self.pt.append({'loai': 'chu', 'lop': self.lop, 'hop': [round(a, 1) for a in hop], 'muc': muc, 'chu': s, 'co': co, 'dam': dam, 'hep': dung_hep, 'mau': mau, 'nen': nen, 'vai': vai, 'rong': round(w, 1)})
        return w

    def icon(self, ten, co, mau, x, y):
        self.icons.append((ten, co, mau, int(x), int(y)))

    def cham(self, hop, ten, ngoai_le=None):
        self.pt.append({'loai': 'cham', 'lop': self.lop, 'hop': list(hop), 'ten': ten, 'ngoai_le': ngoai_le})

    def bien_cam(self, hop):
        cx, cy, r = (hop[0] + hop[2]) / 2, (hop[1] + hop[3]) / 2, 13
        self.d.ellipse(self._h((cx - r, cy - r, cx + r, cy + r)), outline=DO_KHOA, width=int(2.5 * S))
        k = r * 0.707
        self.d.line(self._h((cx - k, cy - k, cx + k, cy + k)), fill=DO_KHOA, width=int(2.5 * S))
        self.pt.append({'loai': 'bien-cam', 'hop': [cx - r, cy - r, cx + r, cy + r]})

    def luu(self):
        os.makedirs(RA, exist_ok=True)
        im = self.im.resize((1024, 600), Image.LANCZOS)
        for ten, co, mau, x, y in self.icons:
            ic = Image.open('%s/icons/%s_%d_%s.png' % (TK, ten, co, mau)).convert('RGBA')
            im.paste(ic, (x, y), ic)
        im.save('%s/%s.png' % (RA, self.ten))
        json.dump({'ten': self.ten, 'mo_ta': self.mo_ta, 'kich_thuoc': [1024, 600], 'loi_ve': self.loi, 'phan_tu': self.pt},
                  open('%s/%s.json' % (RA, self.ten), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('%s %s.png: %d chu, %d o cham%s' % ('LOI' if self.loi else 'OK ', self.ten, sum(1 for p in self.pt if p['loai'] == 'chu'),
                                              sum(1 for p in self.pt if p['loai'] == 'cham'), ''.join('\n     ' + e for e in self.loi)))
        return not self.loi


# ============================================================ THANH PHAN DUNG CHUNG
def the(v, hop, vien='line-card'):
    v.khoi(hop, 'card', vien, BO['the'])


def nut(v, hop, ten, nen='card', vien='line-ctrl', day=1, ngoai_le=None):
    v.khoi(hop, nen, vien, BO['nut'], day)
    v.cham(hop, ten, ngoai_le)


def nut_icon(v, hop, icon, nhan, ten, mo=False):
    """Nut 70 px: icon 28 o tren, nhan co 16 o duoi."""
    nut(v, hop, ten, 'header' if mo else 'card', 'header' if mo else 'line-ctrl')
    v.icon(icon, 28, 'trang' if mo else 'muc', (hop[0] + hop[2]) / 2 - 14, hop[1] + 8)
    v.chu((hop[0], hop[1] + 40, hop[2], hop[3] - 4), nhan, CO['nhan'], 'on-header' if mo else 'ink', 1 if mo else 0, 'c', 'header' if mo else 'card', le=6, vai='nut')


def dai_trang_thai(v, ng, tu_dong, canh_bao):
    t = CHU[ng]
    v.khoi(L['dai-trang-thai'], 'header', None, BO['the'])
    c = L['chip-che-do']
    if tu_dong:                         # chip DAC = tu dong ; chip VIEN = rang thuong (hinh khac nhau, khong chi mau - R-MOD-03)
        v.khoi(c, 'on-header', None, BO['vien-trang-thai'] + 4)
        v.chu(c, t['tu-dong'], CO['nhan'], 'header', 1, 'c', 'on-header', vai='chip')
    else:
        v.khoi(c, 'header', 'on-header', BO['vien-trang-thai'] + 4, 1.5)
        v.chu(c, t['thuong'], CO['nhan'], 'on-header', 1, 'c', 'header', vai='chip')
    h = L['huy-hieu']
    nen, mau = ('state-fault', 'on-state') if canh_bao else ('header', 'on-header-2')
    v.khoi(h, nen, None if canh_bao else 'on-header-2', BO['vien-trang-thai'] + 4, 1)
    v.icon('canh-bao', 24, 'trang', h[0] + 12, h[1] + 3)
    v.chu((h[0] + 40, h[1], h[2], h[3]), str(canh_bao), CO['nut'], mau, 1, 'c', nen, vai='huy-hieu')


def thanh_duoi(v, ng, nav_mo=None, bat=()):
    t = CHU[ng]
    for i, hop in enumerate(L['nav']):
        nut_icon(v, hop, NAV_ICON[i], t['nav'][i], 'nav.' + NAV_ICON[i], nav_mo == i)
    x = L['vach-chia'][0]
    v.net([(x, 530), (x, 584)], 'line-ctrl', 1)
    for i, hop in enumerate(L['dock']):
        on = i in bat
        nut(v, hop, 'dock.' + DOCK_ICON[i], 'card', 'state-run' if on else 'line-ctrl', 2.5 if on else 1)
        v.icon(DOCK_ICON[i], 24, 'muc', hop[0] + 8, hop[1] + 5)
        v.cham_tron(hop[2] - 18, hop[1] + 17, 8, on, mau_rong='line-ctrl', day=2)      # den lenh
        # nhan luon chu thuong: trang thai bat = vien xanh 2,5 px + den dac (R-ICO-03); chu dam se cham bien (R-QA-04)
        v.chu((hop[0], hop[1] + 31, hop[2], hop[3] - 3), t['dock'][i], CO['nhan'], 'ink', 0, 'c', 'card', le=8, vai='dock', buoc=17)


def hang_tieu_de(v, ng, tieu_de, x1=466):
    nut_icon(v, L['ve'], 've-van-hanh', CHU[ng]['ve'], 've-van-hanh')
    v.chu((106, 8, x1, 78), tieu_de, CO['tieu-de'], 'ink', 1, 'l', 'page', le=0, vai='tieu-de')


# ============================================================ MAN VAN HANH CHUNG
def _bt(t):
    return 93.4 + 106.6 * math.exp(-t / 16.0) if t <= 75 else 93.4 + 124.6 * (1 - math.exp(-(t - 75) / 270.0))


def _et(t):
    return 185 + 55 * (1 - math.exp(-t / 200.0))


def _ror(t):
    return 0.0 if t <= 75 else 27.69 * math.exp(-(t - 75) / 270.0)


def _ror_et(t):
    return 16.5 * math.exp(-t / 200.0)


def _gas(t):
    return 40 if t < 180 else 55 if t < 400 else 45


def mmss(s):
    return '%02d:%02d' % (int(s) // 60, int(s) % 60)


def do_thi(v, ng, giay, con_tro=None):
    hop, vv = L['do-thi'], L['do-thi.vung-ve']
    the(v, hop)
    x0, y0, x1, y1 = vv
    X = lambda t: x0 + (x1 - x0) * t / 900.0
    Y = lambda c: y1 - (y1 - y0) * c / 300.0
    Y2 = lambda p: y1 - (y1 - y0) * p / 100.0          # truc phai: gas % ; RoR ve theo thang 0..30 = 0..100 %
    for c in range(0, 301, 50):                         # luoi nhat + truc trai (co 12 - ABW-01)
        v.net([(x0, Y(c)), (x1, Y(c))], LUOI_NHAT, 1)
        v.chu((hop[0] + 2, Y(c) - 8, x0 - 4, Y(c) + 8), '%d' % c, CO['truc'], 'ink-2', 0, 'r', 'card', le=0, vai='truc')
    for p in range(0, 101, 25):
        v.chu((x1 + 4, Y2(p) - 8, hop[2] - 2, Y2(p) + 8), '%d' % p, CO['truc'], 'ink-2', 0, 'l', 'card', le=0, vai='truc')
    for m in range(0, 16, 3):
        v.net([(X(m * 60), y0), (X(m * 60), y1)], LUOI_NHAT, 1)
        v.chu((X(m * 60) - 20, y1 + 4, X(m * 60) + 20, y1 + 20), '%d' % m, CO['truc'], 'ink-2', 0, 'c', 'card', le=0, vai='truc')
    # don vi truc dat giua hai vach chia, ngoai dai 40 px tren cung danh cho lop phu con tro (DNTD-09)
    # (chu don vi truc la chu tinh dat len do thi, cung co 12 voi so truc - xin ap ABW-01 o G1)
    v.chu((hop[0] + 8, Y(175) - 8, x0 - 4, Y(175) + 8), '°C', CO['truc'], 'ink-2', 0, 'l', 'card', le=0, vai='don-vi-truc')
    v.chu((x1 + 4, Y2(62.5) - 8, hop[2] - 2, Y2(62.5) + 8), '%', CO['truc'], 'ink-2', 0, 'l', 'card', le=0, vai='don-vi-truc')
    v.chu((x1 + 14, y1 + 4, hop[2] - 2, y1 + 20), CHU[ng]['phut'], CO['truc'], 'ink-2', 0, 'l', 'card', le=0, vai='don-vi-truc')
    v.khoi((x0, y0, x1 + 1, y1 + 1), None, 'line-ctrl', 0, 1)
    ts = list(range(0, int(giay) + 1, 3))
    v.net([(X(t), Y2(_gas(t))) for t in ts], 'ch-gas', 1.5)
    v.net([(X(t), Y2(_ror(t) / 30.0 * 100)) for t in ts if t > 75], 'ch-ror', 1)
    v.net([(X(t), Y(_et(t))) for t in ts], 'ch-et', 3)
    v.net([(X(t), Y(_bt(t))) for t in ts], 'ch-bt', 3)
    # chu giai: CHI HIEN THI (DNTD-05), dat duoi dai 40 px danh cho lop phu con tro (DNTD-09)
    muc = (('BT', 'ch-bt', 3), ('ET', 'ch-et', 3), ('RoR', 'ch-ror', 1), ('Gas %', 'ch-gas', 1.5))
    gx = x1 - 10 - sum(26 + rong(m_[0], CO['nhan']) for m_ in muc) - 16 * (len(muc) - 1)     # goc tren phai: vung khong co duong nao di qua
    gy = L['do-thi.dai-con-tro'][3] + 6
    for ten, mau, day in muc:
        v.net([(gx, gy + 9), (gx + 22, gy + 9)], mau, day)
        w = v.chu((gx + 26, gy, gx + 90, gy + 18), ten, CO['nhan'], 'ink', 0, 'l', 'card', le=0, vai='chu-giai')
        gx += 26 + w + 16
    if con_tro:                                           # con tro native: vach doc + day so cua chinh do thi o 40 px tren cung
        xc = X(con_tro)
        for y in range(int(y0), int(y1), 6):
            v.net([(xc, y), (xc, y + 3)], 'ink', 1)
        d = L['do-thi.dai-con-tro']
        bx = min(xc + 6, x1 - 250)
        for s, mau in (('%.1f' % _bt(con_tro), 'ch-bt'), ('%.1f' % _et(con_tro), 'ch-et'), ('%.1f' % _ror(con_tro), 'ch-ror'), ('%d' % _gas(con_tro), 'ch-gas')):
            w = v.chu((bx, d[1] + 18, bx + 70, d[3] - 2), s, CO['nhan'], mau, 0, 'l', 'card', le=0, vai='lop-phu-goc')
            bx += w + 12
    v.cham(hop, 'do-thi.con-tro', 'ABW-02')              # ca phan tu do thi nhan cham (dat con tro)


def o_moc(v, hop, nhan, dong2, dong3, dat, dam2=1):
    x0, y0, x1, y1 = hop
    v.cham_tron(x0 + 11, y0 + 14, 5, dat)                  # cham tien trinh: DAC = da qua ; VONG = chua toi
    v.chu((x0 + 18, y0 + 4, x1, y0 + 24), nhan, CO['nhan'], 'ink', 1, 'l', 'card', le=1, vai='moc')
    v.chu((x0, y0 + 25, x1, y0 + 45), dong2, CO['nhan'], 'ink' if dat else 'muted', dam2, 'l', 'card', le=6, vai='moc')
    if dong3:
        v.chu((x0, y0 + 46, x1, y0 + 66), dong3, CO['nhan'], 'ink-2', 0, 'l', 'card', le=6, vai='moc')


def o_nguong(v, khoi, gieng, nhan, nguong, gio, dat, ng):
    t = CHU[ng]
    v.khoi(gieng, 'well', 'line-ctrl', BO['gieng'])
    v.chu(gieng, nguong, CO['tieu-de'], 'ink', 1, 'c', 'well', vai='o-nhap')
    v.cham(gieng, 'nguong.' + nhan)
    x0 = gieng[2] + 2
    v.cham_tron(x0 + 9, khoi[1] + 14, 5, dat)
    v.chu((x0 + 16, khoi[1] + 4, khoi[2], khoi[1] + 24), nhan + ' °C', CO['nhan'], 'ink', 1, 'l', 'card', le=1, vai='moc')
    v.chu((x0, khoi[1] + 25, khoi[2], khoi[1] + 45), '‹ ' + t['nguong'], CO['nhan'], 'ink-2', 0, 'l', 'card', le=3, vai='moc')
    v.chu((x0, khoi[1] + 46, khoi[2], khoi[1] + 66), gio, CO['nhan'], 'ink' if dat else 'muted', 1 if dat else 0, 'l', 'card', le=3, vai='moc')


def bo3(v, ten, nhan, nguon, cai, don_vi, thuc, khoa, ng):
    t = CHU[ng]
    b = L[ten]
    for k in ('tru', 'cong'):
        nut(v, b[k], '%s.%s' % (ten, k))
        if khoa:
            v.bien_cam(b[k])
        else:
            v.icon(k, 28, 'muc', b[k][0] + 21, b[k][1] + 21)
    o = b['o']
    nen = 'card' if khoa else 'well'                       # khoa: o chi hien thi (khong phai gieng nhap), kem chu nguon
    v.khoi(o, nen, 'line-card' if khoa else 'line-ctrl', BO['gieng'])
    if not khoa:
        v.cham(o, ten + '.o-nhap')
    wn = v.chu((o[0], o[1] + 3, o[0] + 62, o[1] + 23), nhan, CO['nhan'], 'ink', 1, 'l', nen, le=8, vai='bo3')
    if nguon:                                              # gio, trong: chi ghi nguon khi chay theo ho so (NGU-NGHIA muc 8)
        # chu thuong ca khi khoa (khoa da the hien bang bien cam + o hien thi): "Gas" + "Tự động" dam khong vua le 8 px
        ws = v.chu((o[0], o[1] + 3, o[2], o[1] + 23), nguon, CO['nhan'], 'ink' if khoa else 'ink-2', 0, 'r', nen, le=8, vai='nguon')
        khe = (o[2] - 8 - ws) - (o[0] + 8 + wn)
        if khe < 6:                                        # cung luat K5: hai muc chu rieng tren mot dong cach nhau >= 6 px
            v.loi.append('CHU SAT: "%s" va "%s" cach nhau %.1f px (< 6) trong o %s' % (nhan, nguon, khe, ten))
    wc = rong(cai, CO['so-the'], 1)
    x = (o[0] + o[2]) / 2 - (wc + 4 + rong(don_vi, CO['nhan'])) / 2
    v.chu((x, o[1] + 21, x + wc + 2, o[1] + 51), cai, CO['so-the'], 'ink', 1, 'l', nen, le=0, vai='so-cai')
    v.chu((x + wc + 4, o[1] + 30, o[2], o[1] + 50), don_vi, CO['nhan'], 'ink-2', 0, 'l', nen, le=0, vai='don-vi')
    v.chu((o[0], o[1] + 49, o[2], o[1] + 68), '%s %s' % (t['thuc'], thuc), CO['nhan'], 'ink-2', 0, 'c', nen, le=4, vai='bo3')


def van_hanh(ten, ng, tu_dong, giay, mo_ta):
    t = CHU[ng]
    v = Ve(ten, mo_ta)
    bt, et = _bt(giay), _et(giay)
    da_de, da_fcs = giay >= 281, giay >= 543
    # ---- hang moc (70 px: gieng nguong DE/FCs cham duoc - DNTD-10)
    the(v, L['hang-moc'])
    h = L['moc.ho-so']
    v.chu((h[0], h[1] + 3, h[2], h[1] + 21), 'ETHIOPIA-01' if tu_dong else t['ho-so'] + ' 05', CO['nhan'], 'ink', 1, 'l', 'card', le=8, vai='moc')
    v.chu((h[0], h[1] + 20, h[2], h[1] + 52), mmss(giay), CO['so-the'], 'ink', 1, 'l', 'card', le=8, vai='dong-ho-me')
    v.chu((h[0], h[1] + 50, h[2], h[1] + 68), '%s 1/3' % t['me'] if tu_dong else t['cd-thuong'], CO['nhan'], 'ink-2', 0, 'l', 'card', le=8, vai='moc')
    o_moc(v, L['moc.nap'], t['nap'], '200.0', '%s 200' % t['cai'], True)
    o_moc(v, L['moc.tp'], 'TP', '93.4', '01:15', True)
    o_nguong(v, L['moc.de'], L['moc.de.gieng'], 'DE', '160', '04:41' if da_de else '--:--', da_de, ng)
    o_nguong(v, L['moc.fcs'], L['moc.fcs.gieng'], 'FCs', '196', '09:03' if da_fcs else '--:--', da_fcs, ng)
    o_moc(v, L['moc.dev'], 'DEV', '%.1f %%' % ((giay - 543) * 100.0 / giay) if da_fcs else '-- %', mmss(giay - 543) if da_fcs else '--:--', da_fcs)
    o_moc(v, L['moc.xa'], t['xa'], '---', '', False, 0)
    for k in ('moc.nap', 'moc.tp', 'moc.de', 'moc.fcs', 'moc.dev', 'moc.xa'):
        v.net([(L[k][0], 14), (L[k][0], 72)], 'line-card', 1)
    p = L['tien-trinh']                                    # thanh tien trinh 3 doan theo co W40094/95/96 (DNTD-04)
    for a, b, dat in ((L['moc.nap'][0], L['moc.de'][2], True), (L['moc.fcs'][0], L['moc.fcs'][2], da_de), (L['moc.dev'][0], L['moc.xa'][2], da_fcs)):
        v.khoi((a + 1, p[1], b - 1, p[3]), 'state-run' if dat else 'line-card', None, 2)
    do_thi(v, ng, giay, con_tro=giay * 0.62 if tu_dong else None)
    # ---- cot phai
    dai_trang_thai(v, ng, tu_dong, 0)
    for k, so, mau, r in (('bt', bt, 'ch-bt', _ror(giay)), ('et', et, 'ch-et', _ror_et(giay))):
        hop = L[k]
        the(v, hop)
        v.chu((hop[0], hop[1] + 3, hop[2], hop[1] + 23), k.upper() + ' °C', CO['nhan'], 'ink-2', 1, 'l', 'card', vai='pv-nhan')
        v.chu((hop[0], hop[1] + 21, hop[2], hop[1] + 65), '%.1f' % so, CO['pv'], mau, 1, 'c', 'card', le=8, hep=0, vai='pv')
        v.chu((hop[0], hop[1] + 63, hop[2], hop[1] + 82), 'RoR %.1f' % r, CO['nhan'], 'ink-2', 0, 'l', 'card', vai='pv-phu')
    bo3(v, 'gas', t['gas'], t['auto'] if tu_dong else t['tho'], '%d' % _gas(giay), '%', '%d %%' % (_gas(giay) - 2), tu_dong, ng)
    # gio, trong: khong khoa; rang thuong khong ghi nguon; rang tu dong da nap ghi "theo ho so" (NGU-NGHIA muc 8; chu rut gon - DNTD-12)
    bo3(v, 'gio', t['gio'], t['nguon-ho-so'] if tu_dong else '', '60', '%', '60 %', False, ng)
    bo3(v, 'trong', t['trong'], t['nguon-ho-so'] if tu_dong else '', '75', '%', '48.5 rpm', False, ng)
    c = L['che-do']                                         # nut che do: khoa bang coil B12 khi dang co me (R-MOD-04)
    nut(v, c, 'che-do')
    v.chu((c[0], c[1] + 2, c[2], c[1] + 21), t['dang-co-me'], CO['nhan'], 'ink-2', 0, 'c', 'card', le=8, vai='ly-do-khoa')
    v.bien_cam(c)
    v.chu((c[0], c[1] + 49, c[2], c[1] + 68), t['cd-auto'] if tu_dong else t['cd-thuong'], CO['nhan'], 'ink', 0, 'c', 'card', le=8, vai='nut')
    s = L['start']                                          # START/STOP: mat trung tinh (R-COL-02); chu theo W40001
    nut(v, s, 'start-stop', 'card', 'ink', 2)
    # co 16 chu thuong: "Dừng chương trình" co 18 khong vua 158 px; dam thi chi cach bien 4 px (R-QA-04 can 8)
    v.chu((s[0], s[1] + 3, s[2], s[1] + 27), t['stop'], CO['nhan'], 'ink', 0, 'c', 'card', le=8, vai='nut')
    w = rong(t['gas-tat'], CO['nhan'])
    xm = (s[0] + s[2]) / 2
    v.cham_tron(xm - w / 2 - 12, s[1] + 56, 6, True)        # cham xanh dac = chuong trinh dang chay
    v.chu((xm - w / 2 - 2, s[1] + 45, s[2], s[1] + 67), t['gas-tat'], CO['nhan'], 'ink-2', 0, 'l', 'card', le=2, vai='hau-qua')
    k = L['con-tro']                                        # the so con tro do thi: doc $961..$966 (DNTD-09)
    the(v, k)
    v.icon('con-tro', 24, 'muc', k[0] + 6, k[1] + 1)
    if tu_dong:
        tc = giay * 0.62
        x = k[0] + 36
        for nh, so in (('BT', '%.1f' % _bt(tc)), ('ET', '%.1f' % _et(tc)), ('RoR', '%.1f' % _ror(tc)), ('Gas', '%d' % _gas(tc))):
            w = v.chu((x, k[1], x + 80, k[3]), '%s %s' % (nh, so), CO['nhan'], 'ink', 1, 'l', 'card', le=0, hep=1, vai='con-tro')
            x += w + 9
    else:
        v.chu((k[0] + 36, k[1], k[2], k[3]), 'BT ---   ET ---   RoR ---   Gas ---', CO['nhan'], 'muted', 0, 'l', 'card', le=0, hep=1, vai='con-tro')
    thanh_duoi(v, ng, None, bat=(0, 6) if tu_dong else (0,))
    return v


# ============================================================ MAN CAI DAT (SID 5)
THAM_SO = [   # (o nho, nhan VI, nhan EN, gia tri mau, don vi, dai cho phep)  - nhan: NGU-NGHIA muc 5 ; dai: tu-dien-so-lieu.csv
    ('$M1', 'Thời gian mở cửa nạp (s)', 'Charge door open duration (s)', '30', 's', '10 … 100'),
    ('$M2', 'Thời gian mở cửa trống (s)', 'Drum door open duration (s)', '40', 's', '15 … 100'),
    ('$M3', 'Thời gian mở cửa xả khay (s)', 'Cooling tray discharge duration (s)', '60', 's', '15 … 250'),
    ('$M4', 'Trần bù gas tự động\ntrước DE (%)', 'Auto gas correction limit\nbefore DE (%)', '30', '%', '10 … 50'),
    ('$M5', 'Trần bù gas tự động\ntừ DE tới FCs (%)', 'Auto gas correction limit\nDE to FCs (%)', '30', '%', '10 … 50'),
    ('$M31', 'Trần bù gas tự động\nsau FCs (%)', 'Auto gas correction limit\nafter FCs (%)', '20', '%', '10 … 50'),
]


def man_cai_dat(ten, ng, mo_ta):
    t = CHU[ng]
    vi = ng == 'vi'
    v = Ve(ten, mo_ta)
    dai_trang_thai(v, ng, False, 0)
    hang_tieu_de(v, ng, 'Cài đặt · Thời gian mở cửa, bù gas' if vi else 'Settings · Door timing, gas correction', 550)
    nut_icon(v, L['trang-truoc'], 'trang-truoc', t['truoc'], 'trang-truoc')
    nut_icon(v, L['trang-sau'], 'trang-sau', t['sau'], 'trang-sau')
    for i, (o, nvi, nen_, gt, dv, dai) in enumerate(THAM_SO):
        x, y = 8 + (i % 3) * 341, 92 + (i // 3) * 170
        hop = (x, y, x + 326, y + 156)
        the(v, hop)
        v.chu((x, y + 6, x + 326, y + 50), nvi if vi else nen_, CO['nhan'], 'ink', 1, 'l', 'card', le=12, vai='nhan-o-nhap', buoc=20)
        g = (x + 12, y + 56, x + 128, y + 126)
        v.khoi(g, 'well', 'line-ctrl', BO['gieng'])
        v.chu(g, gt, CO['so-the'], 'ink', 1, 'c', 'well', vai='o-nhap')
        v.cham(g, 'o-nhap.' + o)
        v.chu((x + 140, y + 62, x + 326, y + 82), 'Dải cho phép' if vi else 'Allowed range', CO['nhan'], 'ink-2', 0, 'l', 'card', le=0, vai='dai')
        v.chu((x + 140, y + 86, x + 326, y + 110), '%s %s' % (dai, dv), CO['nut'], 'ink', 1, 'l', 'card', le=0, vai='dai')
        v.icon('khoa', 24, 'muc', x + 12, y + 129)
        v.chu((x + 40, y + 130, x + 326, y + 152), 'Cần quyền dịch vụ' if vi else 'Service access required', CO['nhan'], 'muted', 0, 'l', 'card', le=0, vai='ghi-chu')
    u = (8, 438, 864, 508)
    the(v, u)
    v.icon('nguoi-dung', 28, 'muc', u[0] + 14, u[1] + 21)
    v.chu((u[0] + 50, u[1], u[2], u[3]), 'Người dùng: Default user' if vi else 'User: Default user', CO['nhan'], 'ink', 0, 'l', 'card', le=0, vai='nguoi-dung')
    dx = (878, 438, 1016, 508)
    nut(v, dx, 'dang-xuat')
    v.chu(dx, 'Đăng xuất' if vi else 'Log out', CO['nut'], 'ink', 1, 'c', 'card', vai='nut')
    thanh_duoi(v, ng, 0, bat=())
    return v


# ============================================================ MAN HO SO (SID 6) + HOP XAC NHAN
HO_SO = ['BRAZIL-CERRADO', 'ETHIOPIA-01', 'COLOMBIA-HUILA', 'VN-ROBUSTA-01', 'HOUSE-BLEND', '', 'KENYA-AA', '', '', '']
NGAY = ['02/10/2026 09:14', '02/10/2026 10:40', '03/10/2026 08:05', '03/10/2026 15:22', '04/10/2026 14:32', '', '30/09/2026 16:48', '', '', '']


def man_ho_so(ten, ng, mo_ta, hop_xoa=False):
    t = CHU[ng]
    v = Ve(ten, mo_ta)
    dai_trang_thai(v, ng, False, 0)
    hang_tieu_de(v, ng, 'Hồ sơ rang · trang 1/3', 466)
    nut_icon(v, L['lam-moi'], 'lam-moi', t['lam-moi'], 'lam-moi')
    nut_icon(v, L['trang-truoc'], 'trang-truoc', t['truoc'], 'trang-truoc')
    nut_icon(v, L['trang-sau'], 'trang-sau', t['sau'], 'trang-sau')
    chon = 4
    for i in range(10):
        x, y = L['hs.cot'][i // 5], L['hs.dong'][i % 5]
        c = (x, y, x + 70, y + 70)                          # cong tac chon ho so: so o goc tren trai, giua o de trong cho bien cam
        mo = i == chon
        nut(v, c, 'chon-ho-so.%02d' % (i + 1), 'header' if mo else 'card', 'header' if mo else 'line-ctrl')
        v.chu((c[0], c[1] + 3, c[2], c[1] + 31), '%02d' % (i + 1), CO['tieu-de'], 'on-header' if mo else 'ink', 1, 'l', 'header' if mo else 'card', vai='so-ho-so')
        if mo:
            v.icon('dong-y', 24, 'trang', c[0] + 40, c[1] + 40)
        else:
            v.cham_tron(c[0] + 52, c[1] + 52, 8, False, mau_rong='line-ctrl', day=2)
        g = (x + 84, y, x + 348, y + 44)                    # o nhap ten: cao 44 px - ABW-03
        v.khoi(g, 'well', 'line-ctrl', BO['gieng'])
        v.cham(g, 'ten-ho-so.%02d' % (i + 1), 'ABW-03')
        if HO_SO[i]:
            v.chu(g, HO_SO[i], CO['nhan'], 'ink', 1, 'l', 'well', vai='o-nhap')
            v.chu((x + 84, y + 48, x + 348, y + 68), NGAY[i], CO['nhan'], 'ink-2', 0, 'l', 'page', le=8, vai='ngay')
        else:
            v.chu(g, '(trống)', CO['nhan'], 'ink-2', 0, 'l', 'well', vai='o-nhap')
    a = L['hs.chon']
    the(v, a)
    v.chu((a[0], a[1] + 4, a[2], a[1] + 24), 'Hồ sơ đang chọn', CO['nhan'], 'ink-2', 0, 'l', 'card', vai='nhan')
    v.chu((a[0], a[1] + 26, a[2], a[1] + 52), '05 · HOUSE-BLEND', CO['nut'], 'ink', 1, 'l', 'card', vai='ten')
    v.cham_tron(a[0] + 16, a[1] + 66, 7, True)
    v.chu((a[0] + 22, a[1] + 55, a[0] + 150, a[1] + 78), 'Hợp lệ', CO['nhan'], 'state-run', 1, 'l', 'card', le=6, vai='trang-thai')
    v.chu((a[0] + 130, a[1] + 55, a[2], a[1] + 78), 'Đã nạp 100 %', CO['nhan'], 'ink-2', 0, 'r', 'card', vai='trang-thai')
    m = L['hs.moc']
    the(v, m)
    for j, (nh, gt) in enumerate((('Nhiệt nạp', '200.0 °C'), ('TP', '93.4 °C · 01:15'), ('DEV', '18.2 % · 01:45'), ('Xả', '215.0 °C · 11:20'))):
        yy = m[1] + 5 + 21 * j
        v.chu((m[0], yy, m[0] + 110, yy + 20), nh, CO['nhan'], 'ink-2', 0, 'l', 'card', vai='nhan')
        v.chu((m[0] + 90, yy, m[2], yy + 20), gt, CO['nhan'], 'ink', 1, 'r', 'card', vai='gia-tri')
    for g, nh, gt, gio in ((L['hs.de'], 'DE °C', '160', '04:41'), (L['hs.fcs'], 'FCs °C', '196', '09:03')):
        v.khoi(g, 'well', 'line-ctrl', BO['gieng'])
        v.chu(g, gt, CO['tieu-de'], 'ink', 1, 'c', 'well', vai='o-nhap')
        v.cham(g, 'moc-ho-so.' + nh[:3].strip())
        v.chu((g[0] - 58, g[1] + 8, g[0] - 2, g[1] + 30), nh, CO['nhan'], 'ink', 1, 'l', 'page', le=0, vai='nhan')
        v.chu((g[0] - 58, g[1] + 36, g[0] - 2, g[1] + 58), gio, CO['nhan'], 'ink-2', 0, 'l', 'page', le=0, vai='gia-tri')
    n = L['hs.nhiet-nap']                                    # o nhap nhiet nap rang thuong $M23: chuyen tu man van hanh sang day (DNTD-11)
    v.khoi(n, 'well', 'line-ctrl', BO['gieng'])
    v.chu(n, '200.0', CO['so-the'], 'ink', 1, 'c', 'well', vai='o-nhap')
    v.cham(n, 'o-nhap.$M23')
    v.chu((732, n[1] + 2, n[0] - 6, n[1] + 24), 'Nhiệt nạp', CO['nhan'], 'ink', 1, 'l', 'page', le=0, vai='nhan')
    v.chu((732, n[1] + 24, n[0] - 6, n[1] + 46), 'rang thường (°C)', CO['nhan'], 'ink', 0, 'l', 'page', le=0, vai='nhan')
    v.chu((732, n[1] + 46, n[0] - 6, n[1] + 68), '0.0 … 250.0', CO['nhan'], 'ink-2', 0, 'l', 'page', le=0, vai='dai')
    b0, b1, b2 = L['hs.nut']
    nut_icon(v, b0, 'do-thi', 'So sánh', 'so-sanh')
    for b, d2, tn in ((b1, 'hồ sơ', 'xoa'), (b2, 'toàn bộ', 'xoa-toan-bo')):   # nut co khoa (B4, B2) + cap 2: chu o tren va duoi, giua de trong
        nut(v, b, tn)                                       # mau trung tinh: do chi cho loi va lenh dung (D1); chong xoa nham = hop xac nhan + cap 2
        v.chu((b[0], b[1] + 3, b[2], b[1] + 25), 'Xoá', CO['nut'], 'ink', 1, 'c', 'card', le=4, vai='nut')
        v.chu((b[0], b[1] + 46, b[2], b[1] + 67), d2, CO['nhan'], 'ink', 1, 'c', 'card', le=4, vai='nut')
    v.chu((732, 486, 1016, 508), 'Xoá cần quyền cấp 2', CO['nhan'], 'ink-2', 0, 'l', 'page', le=0, vai='ghi-chu')
    thanh_duoi(v, ng, 1, bat=())
    if hop_xoa:
        v.lop = 1                                           # lop man phu: phan tu man nen nam duoi hop bi che
        h = L['hop']
        v.khoi(h, 'card', 'ink', BO['the'], 2)
        v.khoi((h[0], h[1], h[2], h[1] + 50), 'header', None, BO['the'])
        v.khoi((h[0], h[1] + 30, h[2], h[1] + 50), 'header', None, 0)
        v.icon('canh-bao', 28, 'trang', h[0] + 14, h[1] + 11)
        v.chu((h[0] + 50, h[1], h[2], h[1] + 50), 'Xoá hồ sơ 05?', CO['nut'], 'on-header', 1, 'l', 'header', le=0, vai='tieu-de-hop')
        v.chu((h[0], h[1] + 60, h[2], h[1] + 84), 'HOUSE-BLEND', CO['nut'], 'ink', 1, 'l', 'card', le=20, vai='hop')
        v.chu((h[0], h[1] + 88, h[2], h[1] + 110), 'Dữ liệu rang của hồ sơ này sẽ bị xoá.', CO['nhan'], 'ink', 0, 'l', 'card', le=20, vai='hau-qua')
        v.chu((h[0], h[1] + 112, h[2], h[1] + 134), 'Không khôi phục được.', CO['nhan'], 'ink', 0, 'l', 'card', le=20, vai='hau-qua')
        a_, b_ = L['hop.huy'], L['hop.dong-y']
        nut(v, a_, 'hop.huy')
        v.chu(a_, 'Huỷ', CO['nut'], 'ink', 1, 'c', 'card', vai='nut')
        nut(v, b_, 'hop.xoa', 'header', 'header')            # nut chinh ben phai, mat dam trung tinh (D1: khong dung do)
        v.chu(b_, 'Xoá hồ sơ', CO['nut'], 'on-header', 1, 'c', 'header', vai='nut')
    return v


# ============================================================ MAN CANH BAO
DANG_CO = [('08:09:40', '410 - CHỜ XÁC NHẬN - Bật đầu đốt thất bại 3 lần liên tiếp', True),
           ('08:09:43', '023 - Đang bật đầu đốt', False)]
LICH_SU = [('08:09:43', '023 - Đang bật đầu đốt', False),
           ('08:09:37', '410 - Bật đầu đốt thất bại 3 lần liên tiếp - kiểm tra gas và đầu đốt', True),
           ('08:08:12', '023 - Đang bật đầu đốt', False),
           ('08:07:55', '021 - Người dùng bấm nút làm nóng máy, bắt đầu', False),
           ('07:52:10', '401 - BÁO CHÁY: Nhiệt độ BT vượt 250°C - đã tắt lửa ngay lập tức', True)]


def _bang(v, hop, tieu_de, dong):
    the(v, hop)
    v.chu((hop[0], hop[1] + 4, hop[2], hop[1] + 30), tieu_de, CO['nut'], 'ink', 1, 'l', 'card', le=12, vai='tieu-de-bang')
    y = hop[1] + 34
    v.chu((hop[0] + 44, y, hop[0] + 130, y + 22), 'Giờ', CO['nhan'], 'ink-2', 1, 'l', 'card', le=0, vai='cot')
    v.chu((hop[0] + 132, y, hop[2], y + 22), 'Nội dung', CO['nhan'], 'ink-2', 1, 'l', 'card', le=0, vai='cot')
    v.net([(hop[0] + 10, y + 24), (hop[2] - 10, y + 24)], 'line-card', 1)
    for i, (gio, nd, nang) in enumerate(dong):
        yy = y + 28 + 28 * i
        if nang:                                             # muc nghiem trong: tam giac (hinh) + chu do dam - khong to do ca hang
            v.icon('canh-bao', 24, 'muc', hop[0] + 12, yy + 1)
        v.chu((hop[0] + 44, yy, hop[0] + 130, yy + 26), gio, CO['nhan'], 'ink', 0, 'l', 'card', le=0, vai='bang')
        v.chu((hop[0] + 132, yy, hop[2], yy + 26), nd, CO['nhan'], 'state-fault' if nang else 'ink', 1 if nang else 0, 'l', 'card', le=0, vai='bang')


def man_canh_bao(ten, ng, mo_ta):
    v = Ve(ten, mo_ta)
    dai_trang_thai(v, ng, False, 1)
    hang_tieu_de(v, ng, 'Cảnh báo', 370)
    for hop, nh, mo, tn in zip(L['cb.tab'], ('Cảnh báo', 'Số liệu\nmẻ', 'Thao tác'), (True, False, False), ('tab.canh-bao', 'tab.so-lieu', 'tab.thao-tac')):
        nut(v, hop, tn, 'header' if mo else 'card', 'header' if mo else 'line-ctrl')
        # co 16 nhu thanh dieu huong: co 18 kieu thuong len panel trong nhu dam (T-FONT4, PH-38) -> muc dang mo = nen toi + chu dam
        v.chu(hop, nh, CO['nhan'], 'on-header' if mo else 'ink', 1 if mo else 0, 'c', 'header' if mo else 'card', le=6, vai='tab', buoc=19)
    _bang(v, L['cb.dang-co'], 'Đang có', DANG_CO)
    _bang(v, L['cb.lich-su'], 'Lịch sử', LICH_SU)
    c = L['cb.xac-nhan-the']
    the(v, c)
    v.chu((c[0], c[1] + 6, c[2], c[1] + 32), '1 cảnh báo nghiêm trọng', CO['nut'], 'state-fault', 1, 'l', 'card', le=12, vai='tieu-de-the')
    v.chu((c[0], c[1] + 32, c[2], c[1] + 56), 'chờ xác nhận', CO['nut'], 'state-fault', 1, 'l', 'card', le=12, vai='tieu-de-the')
    v.chu((c[0], c[1] + 60, c[2], c[1] + 106), 'Cảnh báo nghiêm trọng đứng trên\nmàn tới khi bấm Xác nhận.', CO['nhan'], 'ink', 0, 'l', 'card', le=12, vai='giai-thich', buoc=21)
    x = L['cb.xac-nhan']
    nut(v, x, 'xac-nhan-canh-bao', 'state-act', 'state-act')
    v.chu(x, 'Xác nhận đã xem', CO['nut'], 'on-state', 1, 'c', 'state-act', vai='nut')
    thanh_duoi(v, ng, 2, bat=())
    return v


# ============================================================ LENH
def ghi():
    raise SystemExit('ghi: chua duoc phep. Lenh nay dung o AP3, sau cong G1 (chot mockup), G2 (thu vien) va lenh "lam AP3" cua chu may.')


def ve():
    ds = [
        van_hanh('01_van-hanh_rang-thuong_VI', 'vi', False, 312, 'Màn vận hành chung — rang thường, nguồn thợ, đang rang phút 05:12 (tiếng Việt)'),
        van_hanh('02_van-hanh_rang-tu-dong_EN', 'en', True, 580, 'Màn vận hành chung — rang tự động, nguồn tự động, phút 09:40, con trỏ đồ thị đang bật (tiếng Anh)'),
        man_cai_dat('03_cai-dat-5_VI', 'vi', 'Màn cài đặt 5 — thời gian mở cửa và trần bù gas (tiếng Việt)'),
        man_ho_so('04_ho-so-6_VI', 'vi', 'Màn hồ sơ 6 — 10 hồ sơ mỗi trang, ô nhập nhiệt nạp rang thường (tiếng Việt)'),
        man_ho_so('05_hop-xac-nhan-xoa_VI', 'vi', 'Hộp xác nhận xoá hồ sơ (màn phụ nhỏ, không nền mờ) trên màn hồ sơ', hop_xoa=True),
        man_canh_bao('06_canh-bao_VI', 'vi', 'Màn cảnh báo — bảng đang có, lịch sử, nút xác nhận cảnh báo nghiêm trọng (tiếng Việt)'),
    ]
    ok = all([v.luu() for v in ds])
    # hai to hop con lai cua man van hanh (khong luu anh): chu cung phai vua o o ca hai ngon ngu x hai che do
    for v in (van_hanh('_kiem_vi_tu-dong', 'vi', True, 580, ''), van_hanh('_kiem_en_thuong', 'en', False, 312, '')):
        print('%s %s (to hop kiem, khong luu anh)%s' % ('LOI' if v.loi else 'OK ', v.ten, ''.join('\n     ' + e for e in v.loi)))
        ok = ok and not v.loi
    print('KET QUA VE: %s' % ('DAT' if ok else 'CON LOI - sua bang toa do roi ve lai'))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    {'ve': ve, 'ghi': ghi}[sys.argv[1] if len(sys.argv) > 1 else 've']()
