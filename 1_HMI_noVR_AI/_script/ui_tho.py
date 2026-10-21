# -*- coding: utf-8 -*-
"""Z19 (09/10/2026 đêm) — MÀN THỢ trên màn 2 (chỉ hiện khi công nhân đăng nhập, cờ $926.0).
Chủ máy xem bản Z15 (5 tấm trắng ghi 'Recipe data hidden'): "không phải là che hết 100 % như vậy, có thể thay thế bằng MỨC và
GIAI ĐOẠN … thay % gas thành mức gas (5 mức) bằng cái gì đó sinh động, giản đồ thì giấu đi, thay bằng giai đoạn rang".
Soát bằng skill ui-ux-pro-max (progress-indicators · empty-states · color-not-only · visual-hierarchy · consistency):
  · giữ ĐÚNG CHỖ của chủ xưởng, đổi nội dung thành thứ thợ cần:  hàng mốc -> dải 5 giai đoạn · đồ thị -> ô kính buồng rang
    (hạt đổi màu theo giai đoạn, xoay khi máy chạy) + tên giai đoạn + một câu việc cần làm · BT/ET -> mức nhiệt trống
    · Gas / Gió / Trống ± -> ba thanh mức 0..5 · dòng con trỏ -> 'máy tự chỉnh'
  · KHÔNG có con số công thức nào (°C, %, giây mốc): chỉ mức 0..5 và tên giai đoạn — firmware đã có cờ giai đoạn W40094..96.
Ô nhớ (Lua tính mỗi nhịp 250 ms — lua_tho.lua; macro đồng hồ chép 4 word board sang $880..$883 vì Lua chỉ đọc $):
  $880 / $881 / $882 cờ Dry / Maillard / DEV · $883 quạt làm nguội
  $884 giai đoạn 0..6 (0 chờ · 1 làm nóng · 2 làm khô · 3 chuyển nâu · 4 phát triển · 5 làm nguội · 6 xong mẻ)
  $885 ảnh ô kính 0..16 · $886 chấm hoạt động 0..3 · $887 câu hướng dẫn 0..7 (7 = chưa có hồ sơ)
  $890 mức nhiệt · $891 mức gas · $892 mức gió · $893 mức trống (0..5)"""
import math

from PIL import Image, ImageChops, ImageDraw, ImageFont

import theme_otl as T
import ui_kit_v28 as K
import ui_parts_v28 as P
from ui_kit_v28 import W, mau

SID = '2'
CO_CN = '$926.0'
FONT_DAM = 'C:/Windows/Fonts/NotoSans-Bold.ttf'
LUA_THO = K.HS + '/thu-nghiem/AP4/lua_tho.lua'
# Z22 (chủ máy: 'các nút phải hài hoà màu sắc với tổng thể'): hệ 60-30-10 của ui-ux-pro-max — xám sáng / XANH ĐEN / ĐỎ OTL.
# Bước đang chạy = đỏ (cùng nghĩa 'đang bật' của dock), bước xong = xanh đen, chưa tới = xám; trước: xanh dương + xanh lá.
# Z25 bảng màu theme_otl: bước đang chạy ĐỎ, bước đã qua NÂU cà phê, chưa tới XÁM; ô icon thanh mức ĐEN NHÁM (mức 0 xám),
# cột mức đầy NÂU (đỏ để riêng cho 'đang bật' ở dock — tránh một màn toàn đỏ)
XANH, LUC, MUC = T.DO, T.NAU, mau('ink')                  # (tên cũ giữ cho gọn diff: XANH = bước đang chạy, LUC = bước xong)
XAM_NET, XAM_NHAT, XANH_NHAT = T.XAM, T.XAM_NHAT, T.DO_NHAT
O_MUC, O_TAT, COT_DAY = T.O, T.XAM, T.NAU
K.VAI.setdefault('giai-doan', (40, 1))                   # tên giai đoạn: 40 đậm (cao chữ 6,3 mm — đọc được từ 1,5 m)
K.VAI.setdefault('huong-dan', (20, 0))                   # câu việc cần làm: 20 thường

MACRO = '''#v28 Z19 man tho: co giai doan Dry / Maillard / DEV + quat lam nguoi sang $ (Lua chi doc $)
$880 = {Link2}1@W40094
$881 = {Link2}1@W40095
$882 = {Link2}1@W40096
$883 = {Link2}1@W40005
'''
# Khoá nhóm Gas / PC control với thợ (cờ gộp $921 / $920): ui_zoom.KHOA_GOP + MACRO_GOP (Z20).

GIAI_DOAN = (('Heating', 'Làm nóng'), ('Drying', 'Làm khô'), ('Browning', 'Chuyển nâu'), ('Development', 'Phát triển'),
             ('Cooling', 'Làm nguội'))
# chỉ số = $887
TEN = (('Ready', 'Sẵn sàng'), ('Heating up', 'Làm nóng'), ('Drying', 'Làm khô'), ('Browning', 'Chuyển nâu'),
       ('Development', 'Phát triển'), ('Cooling', 'Làm nguội'), ('Batch done', 'Xong mẻ'), ('No profile', 'Chưa có hồ sơ'),
       ('Drum cooling', 'Chờ lồng nguội'))          # 8 (Z66, 21/10): mã 53 — board tắt gas chờ BT nguội (lua_tho.lua)
# Z20: '\n' = ngắt dòng theo câu (soi HMIApp: ngắt tự động để lại một chữ mồ côi 'signal.' / 'coming.' / 'batch.' ở dòng 2)
VIEC = (('Press Start batch to begin.', 'Bấm Start batch để bắt đầu.'),
        ('The drum is heating.\nWait for the charge signal.', 'Trống đang nóng lên.\nChờ máy báo nạp hạt.'),
        ('Beans are drying.\nKeep the doors closed.', 'Hạt đang khô.\nKhông mở cửa.'),
        ('Beans are turning brown.\nListen for the first crack.', 'Hạt đang chuyển nâu.\nNghe tiếng nổ đầu.'),
        ('First crack.\nStay at the machine - drop is coming.', 'Hạt đang nổ.\nĐứng tại máy - sắp xả.'),
        ('Beans are cooling in the tray.', 'Hạt đang nguội trên khay.'),
        ('Empty the cooling tray,\nthen start the next batch.', 'Lấy hạt khỏi khay,\nrồi chạy mẻ tiếp.'),
        ('Open Profiles and load a profile first.', 'Mở Hồ sơ và nạp một hồ sơ trước.'),
        ('Drum is hotter than charge.\nGas is off until it cools.', 'Lồng nóng hơn nhiệt nạp.\nMáy tắt gas chờ nguội.'))
MUC_LOAI = (('nhiet', '$890', ('Heat', 'Độ nóng')),               # Z20: 'Drum heat' dễ lẫn với hàng 'Drum' (tốc độ trống)
             ('gas', '$891', ('Gas', 'Gas')), ('gio', '$892', ('Air', 'Gió')),
            ('trong', '$893', ('Drum', 'Trống')))
MAU_MUC = {'gas': mau('ch-gas'), 'gio': mau('state-act'), 'trong': mau('header')}
ICON_MUC = {'gas': 'lua', 'gio': 'gio', 'trong': 'trong'}
# màu hạt theo giai đoạn (thân, rãnh): xanh -> vàng nâu -> nâu -> nâu sẫm
HAT = {2: ('#A9B65C', '#6C7A30'), 3: ('#CB9548', '#8C5D22'), 4: ('#8B5527', '#53300F'), 5: ('#5E3A1E', '#34200F')}
HAT_O = ((66, 8, 30), (62, 52, -40), (36, 28, 75), (40, 88, 10), (68, 96, -65))      # (bán kính, góc, góc xoay hạt) × 3 cánh 120°


# ------------------------------------------------------------------ vẽ PIL (ve(draw, S) của Kit.mat_anh, S = 4)
def _font(co, S):
    return ImageFont.truetype(FONT_DAM, int(round(co * S)))


def _o(d, S, cx, cy, r, **kw):
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S - 1, (cy + r) * S - 1], **kw)


def _dau_tich(d, S, cx, cy, mau_='#FFFFFF', day=2.6):
    p = [((cx - 5.5) * S, (cy + 0.5) * S), ((cx - 1.5) * S, (cy + 4.5) * S), ((cx + 6) * S, (cy - 4) * S)]
    d.line(p, fill=mau_, width=int(day * S), joint='curve')
    r = day * S / 2.0
    for x, y in p:
        d.ellipse([x - r, y - r, x + r, y + r], fill=mau_)


def ve_buoc(gd, w=582, h=66):
    """Dải 5 giai đoạn. gd 0 = chưa chạy · 1..5 = đang ở bước đó · 6 = xong cả. Bước xong: tròn lục + dấu tích; đang chạy:
    tròn lam có số + nền lam nhạt sau nhãn; chưa tới: tròn rỗng số xám (không chỉ dựa vào màu: tích / số / nền nhãn)."""
    n = len(GIAI_DOAN)
    bw = w / float(n)
    dang = gd - 1 if 1 <= gd <= n else (n if gd > n else -1)

    def ve(d, S):
        cy = 21
        for i in range(n - 1):
            x0, x1 = bw * (i + .5) + 19, bw * (i + 1.5) - 19
            d.rounded_rectangle([x0 * S, (cy - 2) * S, x1 * S, (cy + 2) * S - 1], radius=2 * S, fill=LUC if i < dang else '#D4D4D8')
        for i in range(n):
            cx = bw * (i + .5)
            if i < dang:
                _o(d, S, cx, cy, 13, fill=LUC)
                _dau_tich(d, S, cx, cy)
            elif i == dang:
                d.rounded_rectangle([(cx - 55) * S, 39 * S, (cx + 55) * S - 1, 65 * S - 1], radius=13 * S, fill=XANH_NHAT)
                _o(d, S, cx, cy, 18, fill=XANH_NHAT)
                _o(d, S, cx, cy, 14, fill=XANH)
                d.text((cx * S, (cy - .5) * S), str(i + 1), font=_font(17, S), fill='#FFFFFF', anchor='mm')
            else:
                _o(d, S, cx, cy, 13, fill='#FFFFFF', outline=XAM_NET, width=2 * S)
                d.text((cx * S, (cy - .5) * S), str(i + 1), font=_font(15, S), fill=mau('muted'), anchor='mm')
    return ve


def _nhiet_ke(d, S, cx, cy, nen):
    tr = '#FFFFFF'
    d.rounded_rectangle([(cx - 5) * S, (cy - 16) * S, (cx + 5) * S - 1, (cy + 8) * S], radius=5 * S, fill=tr)
    _o(d, S, cx, cy + 9, 8.5, fill=tr)
    d.rounded_rectangle([(cx - 2.6) * S, (cy - 13.6) * S, (cx + 2.6) * S - 1, (cy + 8) * S], radius=2.6 * S, fill=nen)
    _o(d, S, cx, cy + 9, 6, fill=nen)
    d.rounded_rectangle([(cx - 1.2) * S, (cy - 5) * S, (cx + 1.2) * S - 1, (cy + 8) * S], radius=1.2 * S, fill=tr)
    _o(d, S, cx, cy + 9, 3.8, fill=tr)


def ve_muc(loai, muc, w=270, h=64):
    """Một hàng mức: ô màu có icon · 'n/5' · 5 cột cao dần (kiểu cột sóng). Mức 0 = ô xám, không cột nào đầy."""
    def ve(d, S):
        c = COT_DAY
        o_mau = O_MUC if muc > 0 else O_TAT
        d.rounded_rectangle([0, 10 * S, 44 * S - 1, 54 * S - 1], radius=10 * S, fill=o_mau)
        # Z27: icon KHỐI ĐẶC cùng bộ với dock (icon_dock) — trước: nhiệt kế vẽ tay + icon nét mảnh, lệch kiểu với dock
        import icon_dock as ID
        ic = ID.anh({'nhiet': 'nhiet', 'gas': 'lua-dac', 'gio': 'gio', 'trong': 'trong'}[loai], '#FFFFFF', 26, S)
        d._image.paste(ic, (9 * S, 19 * S), ic)
        d.text((56 * S, 45 * S), '%d/5' % muc, font=_font(22, S), fill=MUC, anchor='lm')
        for k_ in range(5):
            x0, cao = 160 + k_ * 22, 14 + k_ * 8
            d.rounded_rectangle([x0 * S, (57 - cao) * S, (x0 + 16) * S - 1, 57 * S - 1], radius=3 * S, fill=c if k_ < muc else XAM_NHAT)
    return ve


def ve_cham(k, w=60, h=14):
    """Ba chấm 'máy đang chạy': k = 1..3 chấm thứ k đậm; 0 = không vẽ (máy đứng)."""
    def ve(d, S):
        if k:
            for i in range(3):
                _o(d, S, 8 + i * 20, 7, 5.5 if i + 1 == k else 4, fill=MUC if i + 1 == k else '#C5CAD0')
    return ve


def _hat(S, than, ran, goc):
    a, b, c = 18 * S, 12 * S, 26 * S
    t = Image.new('RGBA', (52 * S, 52 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.ellipse([c - a, c - b, c + a, c + b], fill=than)
    d.arc([c - a * 0.86, c - b * 0.2, c + a * 0.86, c + b * 1.5], start=205, end=335, fill=ran, width=int(2.6 * S))
    return t.rotate(goc, resample=Image.BICUBIC)


def _lua_svg(px, net, to):
    """Ngọn lửa (đường của icon 'lua' bộ v28) vẽ lại ở cỡ lớn, có tô — không kéo giãn ảnh icon (ĐNTĐ-02)."""
    import io
    import fitz
    s = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="%s" stroke="%s" '
         'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3'
         '-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 '
         '2.5z"/></svg>') % (to, net)
    doc = fitz.open(stream=s.encode('utf-8'), filetype='svg')
    z = px / 24.0
    pix = doc[0].get_pixmap(matrix=fitz.Matrix(z, z), alpha=True)
    im = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGBA')
    doc.close()
    return im


def ve_o_kinh(gd, f, w=220, h=220):
    """Ô kính buồng rang. gd 0 trống · 1 làm nóng (ngọn lửa, 3 khung to dần) · 2..5 hạt màu theo giai đoạn, xoay 40°/khung
    (bố trí hạt đối xứng 3 cánh nên 3 khung nối vòng liền mạch) · 5 nền sáng (khay làm nguội)."""
    def ve(d, S):
        im = d._image
        c = w / 2.0
        _o(d, S, c, c, 106, fill=T.O)                                        # vành thép (Z25: đen nhám)
        _o(d, S, c, c, 99, fill='#55555C')
        _o(d, S, c, c, 91, fill=T.DEN)
        for k_ in range(8):                                                  # 8 bu-lông
            a = math.radians(22.5 + 45 * k_)
            _o(d, S, c + 102.5 * math.cos(a), c + 102.5 * math.sin(a), 2.4, fill=T.XAM)
        R = 88
        nen = {0: '#E4E7EA', 1: '#F8E2D8', 5: '#DDE7F1'}.get(gd, '#2A2623')
        _o(d, S, c, c, R, fill=nen)
        mat_na = Image.new('L', im.size, 0)
        ImageDraw.Draw(mat_na).ellipse([(c - R) * S, (c - R) * S, (c + R) * S - 1, (c + R) * S - 1], fill=255)
        lop = Image.new('RGBA', im.size, (0, 0, 0, 0))
        dl = ImageDraw.Draw(lop)
        if gd == 0:                                                          # trống rỗng: ba cánh đảo mờ
            for k_ in range(3):
                a = math.radians(90 + 120 * k_)
                dl.line([(c * S, c * S), ((c + 80 * math.cos(a)) * S, (c + 80 * math.sin(a)) * S)], fill='#C3C9CF', width=5 * S)
            dl.ellipse([(c - 9) * S, (c - 9) * S, (c + 9) * S, (c + 9) * S], fill='#C3C9CF')
        elif gd == 1:
            px = int((104 + 14 * f) * S)
            lua = _lua_svg(px, '#C62828', '#F3A08F')
            lop.alpha_composite(lua, (int(c * S - px / 2.0), int((c + 56) * S - px)))
        else:
            than, ran = HAT[gd]
            for canh in range(3):
                for r, goc, xoay in HAT_O:
                    a = math.radians(goc + 120 * canh)
                    t = _hat(S, than, ran, xoay - 120 * canh)
                    lop.alpha_composite(t, (int((c + r * math.cos(a)) * S - t.width / 2.0), int((c + r * math.sin(a)) * S - t.height / 2.0)))
            t = _hat(S, than, ran, 20)
            lop.alpha_composite(t, (int(c * S - t.width / 2.0), int(c * S - t.height / 2.0)))
            lop = lop.rotate(-40 * f, resample=Image.BICUBIC, center=(c * S, c * S))
        im.paste(lop, (0, 0), ImageChops.multiply(lop.getchannel('A'), mat_na))
        bong = Image.new('RGBA', im.size, (0, 0, 0, 0))                      # vệt sáng trên kính
        ImageDraw.Draw(bong).arc([(c - 76) * S, (c - 76) * S, (c + 76) * S, (c + 76) * S], start=198, end=250,
                                 fill=(255, 255, 255, 70 if gd in (0, 1, 5) else 46), width=7 * S)
        im.paste(bong, (0, 0), bong.getchannel('A'))
    return ve


# ------------------------------------------------------------------ phần tử
def _hien(kit, i, bit=CO_CN, k=1):
    kit.chen_khoa(SID, i, 'VisibleLink', 1)
    kit.chen_khoa(SID, i, 'VisibleVar', bit)
    kit.chen_khoa(SID, i, 'VisibleCondition', 0 if k == 1 else 1)


def _the(kit, hop, vien=True):
    """Thẻ trắng chỉ hiện với thợ (chép cặp hình 10.2 của thẻ mốc màn 2: nPartsID 8 viền + 9 lòng). vien=False: tấm che phẳng,
    góc vuông (đồ thị 9.1 vuông góc — tấm bo sẽ hở góc)."""
    x0, y0, x1, y1 = hop
    for pid, d in ((('8', 0), ('9', 1)) if vien else (('9', 0),)):
        i = kit.op('copy_element', sid=SID, index=kit.idx(SID, pid), to_screen=SID, x=x0 + d, y=y0 + d,
                   props={'Width': x1 - x0 - 2 * d, 'Height': y1 - y0 - 2 * d})['to']['index']
        if not vien:
            kit.op('set_prop', sid=SID, index=i, props={'RoundRadius': 0, 'RoundRadiusLTVar': 0, 'RoundRadiusRTVar': 0,
                                                        'RoundRadiusLBVar': 0, 'RoundRadiusRBVar': 0, 'antialiasing': 0})
        _hien(kit, i)


def den_n(kit, hop, dia_chi, n):
    """Đèn 2.1 NHIỀU trạng thái đọc WORD (giá trị k -> State k), chỉ hiện với thợ. Mẫu v26 2:36 có 2 State — nối thêm bản chép
    State 1 với Value = 2..n-1 (Full_Element_Demo màn 6 phần tử 4: đèn 2.1 bảy State, số State = số khối [State])."""
    i = kit.them_den(SID, dia_chi)
    it = kit._item(SID, i)
    goc = it[1][1]
    while len(it[1]) < n:
        it[1].append(W.setk(goc, 'Value', len(it[1])))
    kit._dirty = True
    kit.hop(SID, i, hop)
    _hien(kit, i)
    return i


def _chu(kit, hop, en, vi, vai='nhan', mau_='ink', can='l'):
    return kit.them_chu(SID, hop, en, vi, vai, mau_, can, hien=(CO_CN, 1))


def _den_chu(kit, hop, dia_chi, cap, vai, can='l'):
    """Đèn chữ nhiều trạng thái: cap = [(EN, VI)] theo giá trị; chữ dài tự ngắt ở dấu cách (Delta ngắt giữa từ)."""
    co, dam = K.VAI[vai]
    w = hop[2] - hop[0]
    i = den_n(kit, hop, dia_chi, len(cap))
    for k_, (en, vi) in enumerate(cap):
        d_en = [d for p in en.split('\n') for d in K.ngat_dong(p, co, dam, w, 'chay', False, None)]
        d_vi = [d for p in vi.split('\n') for d in K.ngat_dong(p, co, dam, w, 'chay', False, None)]
        can_cao = max(len(d_en), len(d_vi)) * K.buoc_dong(co)
        if can_cao > hop[3] - hop[1] + 2:
            raise K.LoiKit('màn thợ: %r / %r cần %d px, hộp cao %d px' % (d_en, d_vi, can_cao, hop[3] - hop[1]))
        kit.text(SID, i, en='\r\n'.join(d_en), vi='\r\n'.join(d_vi), state=k_)
        kit.chu_kieu(SID, i, vai, 'ink', can, state=k_)
    return i


def dung(kit):
    kit.flush()
    dem = {}
    # 1. che số của chủ xưởng: ba tấm phẳng (hàng mốc, đồ thị, dòng con trỏ) + hai thẻ mới (BT/ET, Gas/Gió/Trống ±)
    _the(kit, (131, 10, 715, 76), vien=False)
    _the(kit, (11, 89, 715, 505), vien=False)
    _the(kit, (736, 484, 1012, 506), vien=False)
    _the(kit, (732, 56, 1016, 140))
    _the(kit, (732, 154, 1016, 392))
    # Z20: vạch tiến trình 3 đoạn cũ (Dry / Maillard / DEV, y 80–84, nằm trên nền trang giữa hai thẻ) lòi ra dưới dải 5 giai
    # đoạn của thợ, lệch nhịp với 5 bước -> chỉ hiện với chủ xưởng
    for pid in ('177', '178', '179'):
        _hien(kit, kit.idx(SID, pid), CO_CN, 0)
    # Z20: mọi thứ ghi được nằm DƯỚI lớp của thợ phải đã khoá theo thợ (đèn / chữ phủ lên KHÔNG chặn chạm) — kiểm, không tự sửa
    for i in range(kit.n(SID)):
        e = kit.el(SID, i)[0]
        if W.getk(e, 'WriteVar') in ('$M20', '$M21', '$M34', '$M35', '$M36', '$M48') and \
                W.getk(e, 'InterLockVar') not in ('$926.0', '$921.0'):
            raise K.LoiKit('màn 2 phần tử %d ghi %s nằm dưới màn thợ nhưng khoá %r' % (i, W.getk(e, 'WriteVar'), W.getk(e, 'InterLockVar')))
    # 2. dải giai đoạn (chỗ hàng mốc Charge / TP / DE / FCs / Drop)
    i = den_n(kit, (131, 10, 713, 76), '$884', 7)
    for gd in range(7):
        kit.dat_anh(SID, i, kit.mat_anh('tho-buoc_%d' % gd, 582, 66, ve_buoc(gd), nen='card'), states=[gd])
    bw = 582 / 5.0
    for k_, (en, vi) in enumerate(GIAI_DOAN):
        _chu(kit, (int(131 + bw * k_ + 3), 41, int(131 + bw * (k_ + 1) - 3), 65), en, vi, 'nhan', 'ink', 'c')
    # 3. chỗ đồ thị: ô kính + tên giai đoạn + câu việc cần làm
    i = den_n(kit, (44, 152, 264, 372), '$885', 17)
    anh = {0: kit.mat_anh('tho-kinh_0_0', 220, 220, ve_o_kinh(0, 0), nen='card')}
    for gd in range(1, 6):
        for f in range(3):
            anh[1 + (gd - 1) * 3 + f] = kit.mat_anh('tho-kinh_%d_%d' % (gd, f), 220, 220, ve_o_kinh(gd, f), nen='card')
    anh[16] = anh[13]                                                       # xong mẻ: hạt sẫm đứng yên
    for st, pic in anh.items():
        kit.dat_anh(SID, i, pic, states=[st])
    _chu(kit, (300, 152, 700, 176), 'Roast stage', 'Giai đoạn rang', 'nhan-dam', 'ink-2')
    _den_chu(kit, (298, 180, 706, 240), '$887', TEN, 'giai-doan')
    i = den_n(kit, (302, 250, 362, 264), '$886', 4)
    for k_ in range(4):
        kit.dat_anh(SID, i, kit.mat_anh('tho-cham_%d' % k_, 60, 14, ve_cham(k_), nen='card'), states=[k_])
    _den_chu(kit, (300, 280, 700, 340), '$887', VIEC, 'huong-dan')
    i = kit.them_den(SID, CO_CN)                                            # ổ khoá nhỏ: đèn bit $926.0 (State 0 trong suốt)
    kit.hop(SID, i, (28, 462, 52, 486))
    kit.dat_anh(SID, i, kit.icon('khoa', 24, 'muc', 'card'), states=[1])
    _chu(kit, (60, 462, 700, 486), 'Recipe values are hidden for operators.', 'Thông số công thức được ẩn với thợ vận hành.',
         'nhan', 'ink-2')
    # 4. cột phải: mức nhiệt trống (thẻ BT/ET) + mức gas / gió / trống (thẻ ±)
    y_hang = (66, 162, 238, 314)
    for (loai, dia_chi, (en, vi)), y in zip(MUC_LOAI, y_hang):
        i = den_n(kit, (739, y, 1009, y + 64), dia_chi, 6)
        for m in range(6):
            kit.dat_anh(SID, i, kit.mat_anh('tho-muc_%s_%d' % (loai, m), 270, 64, ve_muc(loai, m), nen='card'), states=[m])
        _chu(kit, (795, y + 8, 895, y + 30), en, vi, 'nhan-dam')
    _chu(kit, (738, 484, 1010, 506), 'Auto: machine sets gas, air, drum', 'Tự động: máy chỉnh gas, gió, trống', 'nhan', 'ink-2', 'c')
    # 5. lớp báo MẤT KẾT NỐI BOARD phải nằm TRÊN thẻ mức nhiệt (bản Z15: tấm che đè mất lớp báo của chủ xưởng -> thợ không thấy)
    P.lop_mat_ket_noi(kit, SID, (736, 77, 1012, 121), '$970.0')
    dem['man_tho'] = 'dai 5 giai doan + o kinh 17 anh + 4 thanh muc'
    return dem
