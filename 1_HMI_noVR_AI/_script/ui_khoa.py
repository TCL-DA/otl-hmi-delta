# -*- coding: utf-8 -*-
"""Z39 (10/10/2026, rang thật trên bàn LO41) — DẤU KHOÁ cho nút ± gas khi board chuyển nguồn gas sang AUTO (W40015 = 2 -> $933 = 1,
khoá cũ của nhóm Gas). Đo: sau FCs thợ ảo bấm '−' gas 2 lần, $M36 đứng yên mà màn không báo gì ("đặt gas 25 nhưng $M36 = 30").
ui-ux-pro-max: state-clarity / disabled-states (khoá phải NHÌN thấy được), color-not-only (ổ khoá + viền đứt, không chỉ màu) —
kiểu 'KHÓA' của bộ thành phần chủ máy gửi 10/10 (viền đứt nét, mờ, biểu tượng khoá). Đèn ảnh không chặn chạm: nút vẫn khoá bằng
InterLock cũ. Cờ hiện $913 = $933 VÀ không phải công nhân ($926 = 0) — tính qua ô tạm $899 rồi chép một lần (tránh nhấp nháy)."""
import theme_otl as T
import ui_kit_v28 as K

SID = '2'
MACRO = '''#v28 Z39 dau khoa nut +/- gas khi nguon gas AUTO ($933) - chi chu xuong ($926 = 0)
$899 = 0
IF $933 == 1
	IF $926 == 0
		$899 = 1
	ENDIF
ENDIF
$913 = $899
'''
NUT = ((732, 154, 802, 224), (946, 154, 802 + 214, 224))


def ve_khoa(w=70, h=70):
    def ve(d, S):
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=8 * S, fill='#F1F1F3')
        dai, ho = 6 * S, 4 * S                            # viền đứt nét
        for x in range(int(4 * S), int((w - 4) * S), dai + ho):
            for y in (S, (h - 2) * S):
                d.rectangle([x, y, min(x + dai, (w - 4) * S), y + 1.6 * S], fill=T.XAM)
        for y in range(int(4 * S), int((h - 4) * S), dai + ho):
            for x in (S, (w - 2) * S):
                d.rectangle([x, y, x + 1.6 * S, min(y + dai, (h - 4) * S)], fill=T.XAM)
        cx, cy = w / 2.0, h / 2.0 + 3                    # ổ khoá khối đặc
        d.rounded_rectangle([(cx - 11) * S, (cy - 4) * S, (cx + 11) * S, (cy + 13) * S], radius=3 * S, fill=T.XAM)
        d.arc([(cx - 7.5) * S, (cy - 17) * S, (cx + 7.5) * S, (cy + 1) * S], 180, 360, fill=T.XAM, width=int(3.2 * S))
        d.rectangle([(cx - 7.5) * S, (cy - 8) * S, (cx - 4.3) * S, (cy - 3) * S], fill=T.XAM)
        d.rectangle([(cx + 4.3) * S, (cy - 8) * S, (cx + 7.5) * S, (cy - 3) * S], fill=T.XAM)
    return ve


def dung(kit):
    import ui_g3 as G3
    kit.flush()
    pic = kit.mat_anh('khoa-nut-gas_70', 70, 70, ve_khoa(), nen='page')
    for hop in NUT:
        i = kit.them_den(SID, '$954.0')
        kit.hop(SID, i, hop)
        kit.dat_anh(SID, i, pic)
        kit.chen_khoa(SID, i, 'VisibleLink', 1)
        kit.chen_khoa(SID, i, 'VisibleVar', '$913.0')
        kit.chen_khoa(SID, i, 'VisibleCondition', 0)      # hiện khi $913.0 = 1
    # Biển cấm ⊘ đỏ 38 px có sẵn của Delta (InterLockViewMode = 1) trên nút ± và ô số gas ($921.0) chồng lên dấu khoá trên
    # và che mất số gas (khung 13:40:59 clip LO41) -> tắt biển cấm, vẫn khoá như cũ: một kiểu khoá duy nhất (consistency)
    tat = 0
    for i in range(kit.n(SID)):
        e, _ = kit.el(SID, i)
        if K.W.getk(e, 'InterLockVar', None) == '$921.0' and K.W.getk(e, 'InterLockViewMode', None) == '1':
            kit.chen_khoa(SID, i, 'InterLockViewMode', 0)
            tat += 1
    G3.noi_cuoi_macro(kit, 'ClockMacro', MACRO)
    return {'khoa_nut_gas': len(NUT), 'tat_bien_cam': tat}
