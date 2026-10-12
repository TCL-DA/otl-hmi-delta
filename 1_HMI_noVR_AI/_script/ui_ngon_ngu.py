# -*- coding: utf-8 -*-
"""Z26 (10/10/2026) — CÔNG TẮC NGÔN NGỮ Tiếng Việt / English ở màn đăng nhập (15) và màn Cài đặt (1).
Chủ máy (gửi ảnh mẫu 'Ngôn ngữ [cờ VN Tiếng Việt | cờ UK English]'): "làm thêm cái này ở trang đăng nhập và trong cài đặt, để
khách nó đổi, đổi là phải nhớ kể cả tắt máy".
  · Ngôn ngữ của project do ô điều khiển hệ thống {Link2}1@W40057 quyết định (byte thấp: 0 EN, 1 VI) — ô RAM, MẤT khi tắt máy.
  · Lựa chọn lưu ở $M1535 (vùng $M giữ khi mất điện, ngoài vùng board đọc $M1..$M68 / hồ sơ $M100..$M1029 / tài khoản $M1500..1534);
    macro đồng hồ chép $M1535 -> W40057 khi khác nhau -> bật máy lại là đúng ngôn ngữ đã chọn.
  · Hai nút 'ghi hằng số' (1.7, chép nút Acknowledge 23:49): nửa trái ghi 1 (Tiếng Việt), nửa phải ghi 0 (English) — bấm lại
    đúng nửa đang chọn không đảo ngôn ngữ (công tắc 1.5 đa trạng thái sẽ đảo).
  · Mặt công tắc = đèn đọc WORD $M1535, 2 trạng thái ảnh (nửa đang chọn tô đen nhám chữ trắng). Tên ngôn ngữ để trong ảnh vì là
    tên riêng không dịch (Tiếng Việt luôn là 'Tiếng Việt'); nhãn 'Language / Ngôn ngữ' là chữ Delta, đổi theo ngôn ngữ.
Soát ui-ux-pro-max: segmented control (lựa chọn loại trừ, thấy cả hai), touch-target ≥ 56 px, nhãn hiện, trạng thái đang chọn
không chỉ bằng màu (đậm + tô nền), cờ là hình nhận biết nhanh."""
from PIL import Image, ImageDraw, ImageFont

import theme_otl as T
import ui_kit_v28 as K
from ui_kit_v28 import W

O_NN = '$M1535'
MACRO = ('#v28 Z26 ngon ngu nho qua mat dien: $M1535 (giu khi tat may) -> W40057 (dieu khien he thong, byte thap)\n'
         '#  panel that co the con rac $M1535 tu project cu -> ngoai 0 / 1 thi ve 0 (English)\n'
         'IF $M1535 >= 2\n\t$M1535 = 0\nENDIF\n'
         'IF {Link2}1@W40057 != $M1535\n\t{Link2}1@W40057 = $M1535\nENDIF\n')
FONT = {0: 'C:/Windows/Fonts/NotoSans-Regular.ttf', 1: 'C:/Windows/Fonts/NotoSans-Bold.ttf'}
VIEN, NEN_TRANG = T.DA_VIEN, '#FFFFFF'          # Z43 V7: viền xám đá (>= 3 : 1)


def _co_vn(w, h, S):
    im = Image.new('RGBA', (w * S, h * S), '#DA251D')
    d = ImageDraw.Draw(im)
    import math
    cx, cy, R = w * S / 2.0, h * S / 2.0, h * S * 0.33
    r = R * 0.382
    p = []
    for k in range(10):
        a = math.radians(-90 + 36 * k)
        rr = R if k % 2 == 0 else r
        p.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(p, fill='#FFDD00')
    return im


def _co_uk(w, h, S):
    W_, H_ = w * S, h * S
    im = Image.new('RGBA', (W_, H_), '#012169')
    d = ImageDraw.Draw(im)
    d.line([(0, 0), (W_, H_)], fill='#FFFFFF', width=int(H_ * 0.2))
    d.line([(0, H_), (W_, 0)], fill='#FFFFFF', width=int(H_ * 0.2))
    d.line([(0, 0), (W_, H_)], fill='#C8102E', width=int(H_ * 0.07))
    d.line([(0, H_), (W_, 0)], fill='#C8102E', width=int(H_ * 0.07))
    d.rectangle([W_ / 2 - H_ * 0.17, 0, W_ / 2 + H_ * 0.17, H_], fill='#FFFFFF')
    d.rectangle([0, H_ / 2 - H_ * 0.17, W_, H_ / 2 + H_ * 0.17], fill='#FFFFFF')
    d.rectangle([W_ / 2 - H_ * 0.1, 0, W_ / 2 + H_ * 0.1, H_], fill='#C8102E')
    d.rectangle([0, H_ / 2 - H_ * 0.1, W_, H_ / 2 + H_ * 0.1], fill='#C8102E')
    return im


def ve_cong_tac(w, h, chon_vi, gon=False):
    """Mặt công tắc 2 nửa (trái Tiếng Việt, phải English). chon_vi: nửa trái đang chọn. gon=True: cờ trên + mã VI / EN dưới."""
    def ve(d, S):
        im = d._image
        bo = 8 * S
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=bo, fill=VIEN)
        d.rounded_rectangle([S, S, w * S - 1 - S, h * S - 1 - S], radius=bo - S, fill=NEN_TRANG)
        nua = w * S / 2.0
        x_chon = 0 if chon_vi else nua
        # nửa đang chọn: ĐẢO MÀU cả nửa — than đá, chữ trắng (Z43 V7: bỏ đen nhám; 'mục đang chọn = đảo màu cả ô')
        mat = Image.new('L', im.size, 0)
        ImageDraw.Draw(mat).rounded_rectangle([S, S, w * S - 1 - S, h * S - 1 - S], radius=bo - S, fill=255)
        chon = Image.new('L', im.size, 0)
        ImageDraw.Draw(chon).rectangle([x_chon, 0, x_chon + nua, h * S], fill=255)
        from PIL import ImageChops
        im.paste(T.CHU_2, (0, 0), ImageChops.multiply(mat, chon))
        d.line([(nua, 2 * S), (nua, h * S - 2 * S)], fill=VIEN, width=S)
        for k, (co, ten, ma) in enumerate(((_co_vn, 'Tiếng Việt', 'VI'), (_co_uk, 'English', 'EN'))):
            dang = (k == 0) == chon_vi
            mau_chu = '#FFFFFF' if dang else T.CHU
            x0 = k * nua
            if gon:
                cw, ch = 30, 20
                f = ImageFont.truetype(FONT[1], 16 * S)
                cy = 8
                anh = co(cw, ch, S)
                im.paste(anh, (int(x0 + (nua - cw * S) / 2), cy * S))
                d.text((x0 + nua / 2, (cy + ch + 4 + 9) * S), ma, font=f, fill=mau_chu, anchor='mm')
            else:
                cw, ch = 30, 20
                f = ImageFont.truetype(FONT[1 if dang else 0], 16 * S)
                tw = d.textlength(ten, font=f)
                tong = cw * S + 10 * S + tw
                xa = x0 + (nua - tong) / 2
                anh = co(cw, ch, S)
                im.paste(anh, (int(xa), int((h * S - ch * S) / 2)))
                d.text((xa + cw * S + 10 * S, h * S / 2.0), ten, font=f, fill=mau_chu, anchor='lm')
    return ve


def _mo_ta(kit, sid, i, en, vi):
    def ham(el):
        for k_, t in (('wDescTextLen0', en), ('wDescTextLen1', vi)):
            if ('\r\n%s=' % k_).encode() in el:
                el = W.setstr(el, k_, t)
        return el
    kit._sua_el(sid, i, ham)


def cong_tac(kit, sid, hop, gon=False, nhan=None):
    """Đặt công tắc ngôn ngữ vào màn sid tại hop. nhan=(hộp, cỡ vai): thêm nhãn 'Language / Ngôn ngữ'."""
    x0, y0, x1, y1 = hop
    w, h = x1 - x0, y1 - y0
    ten = 'ngon-ngu_%s_%dx%d' % ('gon' if gon else 'du', w, h)
    p0 = kit.mat_anh(ten + '_en', w, h, ve_cong_tac(w, h, False, gon), nen='page')
    p1 = kit.mat_anh(ten + '_vi', w, h, ve_cong_tac(w, h, True, gon), nen='page')
    den = kit.them_den(sid, O_NN)
    kit.hop(sid, den, hop)
    kit.op('set_prop', sid=str(sid), index=den, props={'Style': 3})
    kit.dat_anh(sid, den, p0, states=[0])
    kit.dat_anh(sid, den, p1, states=[1])
    i0 = kit.idx('23', '49')                                     # nút 'ghi hằng số' Acknowledge
    nua = w // 2
    for gt, (a, b), en, vi in ((1, (x0, x0 + nua), 'Language: Vietnamese', 'Ngôn ngữ: Tiếng Việt'),
                              (0, (x0 + nua, x1), 'Language: English', 'Ngôn ngữ: English')):
        i = kit.op('copy_element', sid='23', index=i0, to_screen=str(sid), x=a, y=y0,
                   props={'Width': b - a, 'Height': h, 'WriteVar': O_NN, 'SetValue': gt})['to']['index']
        kit.text(sid, i, en='', vi='')
        kit.bo_anh(sid, i)            # nút mẫu Acknowledge mang ảnh mặt đen 260 × 70 -> đè kín công tắc (soi LO25) — bỏ ảnh, Style 3 = vô hình
        _mo_ta(kit, sid, i, en, vi)
    if nhan:
        kit.them_chu(sid, nhan, 'LANGUAGE', 'NGÔN NGỮ', 'nhan-dam', 'ink-2', 'r', hien=('$954.0', 1))   # Z37 bản vẽ: in hoa, căn phải
    return den


def dung(kit):
    kit.flush()
    cong_tac(kit, '15', (740, 50, 992, 102), gon=False, nhan=(740, 24, 992, 46))       # Z37 bản vẽ 'Lock screen': góc trên phải
    cong_tac(kit, '1', (296, 15, 424, 71), gon=True)                                   # Cài đặt: chỗ trống sau chữ 'Settings'
    return {'ngon_ngu': 'man 15 + man 1, $M1535 -> W40057'}
