# -*- coding: utf-8 -*-
"""Z61 (14/10/2026) — DÀN LẠI CỘT PHẢI MÀN 2 sau Z57. Chủ máy soi panel thật: "mày thấy lỗi không" — nút Chế độ / Bắt đầu mẻ
và thẻ con trỏ 2 dòng bị Z57 nhét vào: khe nút–thẻ 2 px, thẻ–dải nút dưới 2 px (trông như bị cắt đáy), chữ 'Bắt đầu mẻ' dính
mép trên, chữ 'Rang thường' dính mép dưới. Chủ máy chọn "Ép 3 hàng ± còn 66 px":
    hàng Gas / Gió / Trống  154..224 / 238..308 / 322..392 (70)  ->  148..214 / 228..294 / 308..374 (66, khe ô chạm 14)
    nút Chế độ + Bắt đầu    400..466                              ->  388..454 (66, khe với hàng Trống 14)
    thẻ con trỏ 2 dòng      468..510                              ->  460..504 (44; khe nút 6, khe dải nút dưới 8)
Cách dời: hàm toạ độ dọc TUYẾN TÍNH TỪNG ĐOẠN (ánh xạ cả khe giữa các hàng) cho mọi phần tử x >= 728, y 140..512;
phần tử cao > 26 px (nút, thẻ, tấm nền) ánh xạ hai mép; chữ / số / icon nhỏ GIỮ chiều cao, dời theo tâm (không xén chữ).
Trong nút: chữ trên xuống 2, chữ dưới + icon Chế độ lên 2 (đệm mép 3–4 px thay 1–2 px).
Bỏ qua phần tử bảng Phụ trợ (VisibleVar $463.x / $811.x / $963.x — chỉ hiện khi bảng mở, có nền riêng) như Z57.
Chạy SAU Z57 (Z57 đặt toạ độ cũ) — gác: khung nút / thẻ phải đúng toạ độ Z57 để lại, khác là dừng dựng."""
import ui_kit_v28 as K
from ui_kit_v28 import W

SID = '2'
X_TU, Y_TU, Y_DEN = 728, 140, 512
NUT_CU = (732, 400, 844, 466)
THE_CU = (732, 468, 1016, 510)
# (y cũ, y mới) — các mốc của hàm tuyến tính từng đoạn
MOC = ((140, 140), (154, 148), (224, 214), (238, 228), (308, 294), (322, 308), (392, 374), (400, 388), (466, 454),
       (468, 460), (510, 504), (512, 512))
BO_QUA = ('$463', '$811', '$963')
NHO = 26                                   # cao <= 26 px: giữ chiều cao, dời theo tâm
CHINH = {'237': 2, '233': -2, '235': -2}   # trong nút: chữ 'Bắt đầu mẻ' xuống 2 · chữ chế độ + icon ⇆ lên 2


def f(y):
    for (a0, b0), (a1, b1) in zip(MOC, MOC[1:]):
        if a0 <= y <= a1:
            return b0 + (y - a0) * (b1 - b0) / (a1 - a0)
    return y


def _hop(e):
    try:
        x, y, w, h = (int(float(W.getk(e, k))) for k in ('X', 'Y', 'Width', 'Height'))
    except (ValueError, TypeError):
        return None
    return x, y, x + w, y + h


def _hang_bo(im, n_tren, n_duoi):
    """Chọn hàng điểm ảnh bỏ được mà mắt không thấy: hàng GIỐNG HỆT hàng ngay dưới, ở nửa trên (gần 1/4 cao) và nửa dưới
    (gần 3/4 cao) — vùng nền trơn giữa viền và dấu ±. Thiếu hàng trơn -> None (không cắt mò)."""
    w, h = im.size
    px = im.load()
    # 'giống' = mọi điểm lệch <= 8 mức mỗi kênh: viền nét đứt / chữ đã khử răng cưa không bao giờ trùng tuyệt đối, bỏ một hàng như
    # thế chỉ làm một nét đứt ngắn đi 1 px (ảnh khoá 00565 đo 14/10)
    trong = [y for y in range(3, h - 4) if all(max(abs(a - b) for a, b in zip(px[x, y], px[x, y + 1])) <= 8 for x in range(w))]
    tren = sorted((y for y in trong if y < h // 2), key=lambda y: abs(y - h // 4))[:n_tren]
    duoi = sorted((y for y in trong if y >= h // 2), key=lambda y: abs(y - 3 * h // 4))[:n_duoi]
    return set(tren) | set(duoi) if len(tren) == n_tren and len(duoi) == n_duoi else None


def _anh_vua_khung(kit):
    """kit.hop chỉ đổi khung phần tử; Delta KHÔNG co ảnh (đo 14/10: đặt PictureHeight 66 vẫn xén) -> ảnh nút ± cao 70 trong khung
    66 mất viền trên / dưới. Dựng ảnh mới từ CHÍNH ảnh cũ: bỏ hàng nền trơn (giữ nguyên viền, góc bo, dấu ±, không đổi màu điểm nào
    — tránh lỗi mép lệch màu G3), thêm vào kho, gắn lại đúng State."""
    import os
    from PIL import Image
    pics = kit._pics()
    ten_so = {v[3]: i for i, v in pics.items()}
    rec = {i: r for i, _w, _h, r in K.PB.read(kit.ini)}
    moi, dem = {}, {'anh_moi': 0, 'gan_anh': 0}
    viec = []
    for i, (e, sts) in enumerate(W.elements_of(kit.ini, SID)):
        e = bytes(e)
        b = _hop(e)
        if not b or b[0] < X_TU or not (Y_TU <= b[1] < Y_DEN) or (W.getk(e, 'VisibleVar') or '').startswith(BO_QUA):
            continue
        for st, s in enumerate(sts):
            s = bytes(s)
            ten = W.getk(s, 'Picture Name')
            if ten and int(float(W.getk(s, 'PictureHeight') or 0)) > b[3] - b[1]:
                viec.append((i, st, ten, b[2] - b[0], b[3] - b[1]))
    for i, st, ten, w, h in viec:
        if (ten, w, h) not in moi:
            im = K.PB.to_image(rec[ten_so[ten]]).convert('RGB')
            if im.size[0] != w:
                raise K.LoiKit('Z61: ảnh %s rộng %d, khung rộng %d — không cắt ngang' % (ten, im.size[0], w))
            bo = _hang_bo(im, (im.size[1] - h) // 2, im.size[1] - h - (im.size[1] - h) // 2)
            if bo is None:
                raise K.LoiKit('Z61: ảnh %s không đủ hàng nền trơn để cắt %d -> %d px' % (ten, im.size[1], h))
            giu = [y for y in range(im.size[1]) if y not in bo]
            ra = Image.new('RGB', (w, h))
            for yy, y in enumerate(giu):
                ra.paste(im.crop((0, y, w, y + 1)), (0, yy))
            os.makedirs(K.ANH_OUT, exist_ok=True)
            f = '%s/z61_%s_%dx%d.png' % (K.ANH_OUT, ten, w, h)
            ra.save(f)
            r, g, b_ = ra.getpixel((w // 2, 3))
            moi[(ten, w, h)] = kit._them_anh(f, '#%02X%02X%02X' % (r, g, b_))
            kit._pic = None                                   # kho ảnh vừa thêm: đọc lại bảng tên ảnh
            dem['anh_moi'] += 1
        kit.dat_anh(SID, i, moi[(ten, w, h)], states=[st])
        dem['gan_anh'] += 1
    kit.flush()
    return dem


def dung(kit):
    kit.flush()
    ds = [(i, bytes(e)) for i, (e, _) in enumerate(W.elements_of(kit.ini, SID))]
    hops = [_hop(e) for _, e in ds]
    if NUT_CU not in hops or THE_CU not in hops:
        raise K.LoiKit('Z61: không thấy nút Chế độ %r / thẻ con trỏ %r như Z57 để lại — xét lại' % (NUT_CU, THE_CU))
    dem = {'lon': 0, 'nho': 0, 'chinh': 0, 'bo_qua': 0}
    for (i, e), b in zip(ds, hops):
        if not b or b[0] < X_TU or not (Y_TU <= b[1] < Y_DEN):
            continue
        if (W.getk(e, 'VisibleVar') or '').startswith(BO_QUA):
            dem['bo_qua'] += 1
            continue
        h = b[3] - b[1]
        # đèn ảnh lớp phủ màn CÔNG NHÂN (VisibleVar $926.0, 64 px) KHÔNG ép nhỏ: ảnh không có hàng nền trơn để cắt -> giữ cao,
        # dời theo tâm. Lớp khoá phủ đúng nút ± ($913.0) thì co theo nút + vẽ lại ảnh như nút.
        if h > NHO and not (W.getk(e, 'Type') == '2' and (W.getk(e, 'VisibleVar') or '').startswith('$926')):
            moi = (b[0], round(f(b[1])), b[2], round(f(b[3])))
            dem['lon'] += 1
        else:
            tam = f((b[1] + b[3]) / 2)
            y0 = round(tam - h / 2)
            moi = (b[0], y0, b[2], y0 + h)
            dem['nho'] += 1
        d = CHINH.get(W.getk(e, 'nPartsID'), 0) if NUT_CU[1] <= b[1] < NUT_CU[3] else 0
        if d:
            moi = (moi[0], moi[1] + d, moi[2], moi[3] + d)
            dem['chinh'] += 1
        if moi != b:
            kit.hop(SID, i, moi)
    kit.flush()
    dem.update(_anh_vua_khung(kit))
    hops = [_hop(bytes(e)) for e, _ in W.elements_of(kit.ini, SID)]
    for can in ((732, 388, 844, 454), (858, 388, 1016, 454), (732, 460, 1016, 504), (732, 148, 802, 214), (732, 308, 802, 374)):
        if can not in hops:
            raise K.LoiKit('Z61: sau khi dời thiếu khung %r — xét lại bảng MOC' % (can,))
    return dem
