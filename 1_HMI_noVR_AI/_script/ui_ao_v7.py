# -*- coding: utf-8 -*-
"""Z43 (11/10/2026) — BỘ ÁO V7: KHÔNG ĐEN · xám ấm tông đá + đỏ nhấn · xanh dương ít.
Chủ máy: "tôi không thích màu đen nữa, loại bỏ màu đen ra, phối lại màu" · "xám và đỏ là chủ đạo nhé, xanh dương ít ít thôi
nhưng vẫn phải có" · "cực ghét … cấm tuyệt đối" vạch / dải màu ở mép nút hay thẻ. Bản thử 89/100 (ui-ux-pro-max, scratchpad V7.png).
Dock, dải trạng thái, nút chính, bảng thương hiệu đã vẽ theo V7 ở NGUỒN (ui_dock, ui_otl_style, ui_tai_khoan). Bước CUỐI này quét
phần còn lại của bản dựng (màn R0 + các bước khác vẫn dùng đen nhám):
  A. từng phần tử: mặt ĐEN NHÁM (khối tô / ảnh nền tối) -> xám đá; chữ TRẮNG nằm trên mặt tối đó -> chữ than đá; nét / chữ đen trên
     mặt sáng -> than đá. Mặt màu (đỏ, xanh, nâu…) giữ chữ trắng.
  B. vạch đỏ trang trí (khối tô đỏ rộng <= 8, cao 14..44: vạch tiêu đề trang / thẻ) -> cùng màu mặt bên dưới (ẩn hẳn).
  C. khoá màu còn lại toàn file: chữ đen mực / xám lạnh -> than đá / xám đá; mặt xám lạnh -> xám đá.
  D. kho ảnh: ảnh NỀN TỐI (mặt đen nhám >= 35 %) -> nền xám đá, nét sáng thành than đá (trắng nối với mép ảnh = nền ngoài, giữ);
     ảnh nền sáng có nét đen -> nét than đá. Đỏ / nâu / xanh / hổ phách / logo giữ nguyên. Ảnh ghi lại ĐÚNG độ dài bản ghi.
"""
import re
import struct

import numpy as np
from PIL import Image, ImageFilter

import theme_otl as T
import ui_kit_v28 as K
from ui_kit_v28 import W


def _rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def _hx(v):
    v = int(v) & 0xFFFFFF
    return '#%02X%02X%02X' % (v & 255, (v >> 8) & 255, (v >> 16) & 255)


# mặt TỐI cũ -> mặt sáng mới (khi đen nhám là NỀN)
TOI_MAT = {'#1C1C1F': T.DA, '#2A2A2E': T.DA_NHAT, '#3B3B40': T.DA_VIEN, '#23272C': T.DA, '#0F172A': T.DA,
           '#1E293B': T.DA_NHAT, '#334155': T.DA_VIEN, '#1A1A1A': T.DA}
# nét SÁNG nằm trên mặt tối -> than đá
SANG_NET = {'#FFFFFF': T.CHU, '#E4E4E7': T.CHU, '#F4F4F5': T.CHU, '#D4D4D8': T.CHU_2, '#CBD5E1': T.CHU_2, '#C9CED4': T.CHU_2,
            '#8A8F98': T.CHU_PHU}
# chữ / nét tối trên mặt sáng -> than đá
CHU_MAP = {'#18181B': T.CHU, '#000000': T.CHU, '#1C1C1F': T.CHU, '#2A2A2E': T.CHU, '#3B3B40': T.CHU_2, '#1B1F24': T.CHU,
           '#14161A': T.CHU, '#23272C': T.CHU, '#3F3F46': T.CHU_2, '#474D55': T.CHU_2, '#66666E': T.CHU_PHU,
           '#6B7178': T.CHU_PHU, '#6B6B73': T.DA_VIEN,
           '#C9C9CF': T.DA_DAI, '#A1A1AA': T.DA_400}             # 'FontColor' của khối 10.2 = màu VIỀN -> xám đá
# mặt / viền xám LẠNH -> xám đá (ấm)
MAT_MAP = {'#E4E4E7': T.DA, '#F1F1F3': T.DA_NHAT, '#EEEEF0': T.DA_NHAT, '#C9C9CF': T.DA_DAI, '#D4D4D8': T.DA_DAI,
           '#A1A1AA': T.DA_400, '#6B6B73': T.DA_VIEN, '#66666E': T.CHU_PHU, '#18181B': T.CHU, '#3F3F46': T.CHU_2,
           # quét LO58 (11/10): màu SÓT ngoài bảng token — rãnh thanh tiến trình 'Đã nạp' gần đen, dòng tiêu đề bảng nhật ký
           # xám đen lạnh, viền / lưới xám lạnh
           '#141414': T.DA_DAI, '#3A3F45': T.DA, '#9AA0A6': T.DA_400, '#E3E6E9': T.DA, '#D5D8DC': T.DA_DAI,
           '#FF0000': T.DO}                              # đỏ chói Delta mặc định (dải cho phép '0 ~ 100', tìm kiếm) -> đỏ OTL
CHU_MAP['#FF0000'] = T.DO
DO_SET = {'#B91C1C', '#DC2626', '#C62828', '#D32F2F', '#7F1D1D'}
KP_CHU = re.compile(r'^G?[A-Z]?KPFontColor\d+$')       # bàn phím số Delta: KP / GAKP / GBKP / GDKP / GHKP
KP_NEN = re.compile(r'^G?[A-Z]?KPBkgndColor\d+$')
FONT_KEY = re.compile(r'(?:FontColor|UnitFontColor|ScaleFontColor|TitleFontColor|ScaleColor|FieldColor\d+)$')
BO_DEN = re.compile(r'^(?:TransColor|BDR\w*|ColorVary|BgFill\w*|FgFillStop\w*|StateColor|Enable\w*Color|RowColorMode|'
                    r'CurveColor\d+|CurveGrad\w*)$')    # khoá #000000 là MẶC ĐỊNH / chưa dùng -> không đụng


def _bao_hoa(h):
    r, g, b = _rgb(h)
    return max(r, g, b) - min(r, g, b)


def _lop_mat(rgb):
    """Lớp MẶT theo màu thật SAU khi đổi: 'den' (tối — chữ trắng đọc được, gồm cả đỏ OTL / đỏ đậm) hay 'sang' (chữ phải tối)."""
    def kenh(v):
        v = float(v) / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    L = 0.2126 * kenh(r) + 0.7152 * kenh(g) + 0.0722 * kenh(b)
    return 'den' if L < 0.30 else 'sang'


# ---------------------------------------------------------------- D. kho ảnh (phân loại trước để A biết mặt ảnh tối / màu)
def _anh_rgb(rec, w, h):
    px = rec[4 + 40:]
    arr = np.frombuffer(px[:w * h * 4], dtype=np.uint8).reshape(h, w, 4)
    return arr


def _phan_loai(arr):
    rgb = arr[:, :, 2::-1].reshape(-1, 3).astype(np.int16)
    toi = np.array([_rgb(c) for c in TOI_MAT], dtype=np.int16)
    d = np.abs(rgb[:, None, :] - toi[None]).sum(2).min(1)
    phan_toi = float((d <= 18).mean())
    do = np.array([_rgb(c) for c in DO_SET], dtype=np.int16)
    phan_do = float((np.abs(rgb[:, None, :] - do[None]).sum(2).min(1) <= 30).mean())
    bh = (rgb.max(1) - rgb.min(1))
    phan_mau = float((bh >= 60).mean())
    if phan_toi >= 0.35:
        return 'toi'
    if phan_do >= 0.35 or phan_mau >= 0.5:
        return 'mau'
    return 'sang'


def _anh_xa(u, cu, moi, nguong=9.0):
    """u (U, 3) màu duy nhất -> màu mới theo ĐOẠN TRỘN gần nhất giữa hai mốc cũ (khử răng cưa); xa mọi đoạn > nguong -> giữ."""
    cu = np.asarray(cu, np.float32)
    moi = np.asarray(moi, np.float32)
    n = len(cu)
    ia, ib = np.triu_indices(n, k=1)
    A, B = cu[ia], cu[ib]
    AB = A - B
    L2 = np.maximum((AB * AB).sum(1), 1e-6)
    ra = u.copy()
    for s in range(0, len(u), 4000):
        uu = u[s:s + 4000]
        t = np.clip(((uu[:, None, :] - B[None]) * AB[None]).sum(2) / L2[None], 0.0, 1.0)
        gan = B[None] + t[:, :, None] * AB[None]
        dd = np.sqrt(((uu[:, None, :] - gan) ** 2).sum(2))
        # mốc ĐƠN (đúng một màu cũ) ưu tiên: điểm ảnh trùng mốc lấy thẳng màu mới của mốc đó
        dm = np.sqrt(((uu[:, None, :] - cu[None]) ** 2).sum(2))
        p = dd.argmin(1)
        dmin = dd[np.arange(len(uu)), p]
        tt = t[np.arange(len(uu)), p]
        kq = moi[ib[p]] + tt[:, None] * (moi[ia[p]] - moi[ib[p]])
        q = dm.argmin(1)
        don = dm[np.arange(len(uu)), q] <= 2.0
        kq[don] = moi[q[don]]
        ra[s:s + 4000] = np.where((np.minimum(dmin, dm[np.arange(len(uu)), q]) <= nguong)[:, None], kq, uu)
    return ra


GIU = [T.DO, '#DC2626', '#C62828', T.DO_DAM, T.DO_BAT, T.NAU, '#6B3E1C', T.XANH, '#F9A825', '#FDE4E4', T.CHU, T.DA, T.DA_NHAT,
       T.DA_DAI, T.DA_VIEN, T.DA_400]


def _bang_mode(mode, ngoai=False):
    """Danh sách (cũ, mới) theo chế độ ảnh. ngoai=True: điểm ảnh sát nền NGOÀI ảnh tối (trắng = nền thẻ, giữ trắng)."""
    if mode == 'toi':
        cap = list(TOI_MAT.items())
        cap += [(k_, v) for k_, v in SANG_NET.items() if not (ngoai and k_ == '#FFFFFF')]
        if ngoai:
            cap.append(('#FFFFFF', '#FFFFFF'))
        cap += [('#A1A1AA', T.DA_400), ('#6B6B73', T.DA_VIEN), ('#3A3F45', T.DA_DAI), ('#66666E', T.CHU_PHU), ('#000000', T.CHU)]
    else:
        cap = [('#FFFFFF', '#FFFFFF')] + list(MAT_MAP.items())
        cap += [(k_, v) for k_, v in CHU_MAP.items() if k_ not in MAT_MAP and k_ != '#000000']
        cap += [('#000000', T.CHU)]                     # đen tuyền (icon cũ, chữ logo) -> than đá: KHÔNG còn đen
    cu = [c for c, _ in cap]
    giu = GIU if mode != 'toi' else [c for c in GIU if _bao_hoa(c) >= 40]   # ảnh tối: xám trung gian là răng cưa, không phải mốc
    cap += [(c, c) for c in giu if c.upper() not in [x.upper() for x in cu]]
    return [_rgb(c) for c, _ in cap], [_rgb(m) for _, m in cap]


def _doi_mot_anh(arr, mode=None):
    """Đổi màu MỘT ảnh theo TỪNG VÙNG (LO56: chip VI/EN — một ảnh nửa sáng nửa tối — bị xếp cả ảnh 'sáng' nên nửa tối thành than đặc):
      · vùng MẶT tối = điểm ảnh đen nhám cũ, bỏ nét mảnh (co 7 px) rồi nở lại -> mặt xám đá, nét sáng nằm trong thành than đá;
      · NỀN trắng rộng (góc bo ngoài, thẻ) -> giữ trắng; chỗ còn lại: nét đen mảnh -> than đá, xám lạnh -> xám đá.
    Màu (đỏ, nâu, xanh, hổ phách, logo) không gần mốc nào -> giữ nguyên."""
    h, w = arr.shape[:2]
    rgb = arr[:, :, 2::-1].astype(np.float32)
    flat = rgb.reshape(-1, 3)
    u, inv = np.unique(flat, axis=0, return_inverse=True)
    cu_t, moi_t = _bang_mode('toi')
    cu_s, moi_s = _bang_mode('sang')
    ra_t = _anh_xa(u, cu_t, moi_t)[inv.reshape(-1)].reshape(h, w, 3)
    ra_s = _anh_xa(u, cu_s, moi_s)[inv.reshape(-1)].reshape(h, w, 3)
    toi = np.array([_rgb(c) for c in TOI_MAT], dtype=np.float32)
    gan_toi = (np.abs(rgb[:, :, None, :] - toi[None, None]).sum(3).min(2) <= 14)
    mk = Image.fromarray((gan_toi * 255).astype(np.uint8), 'L')
    mat = np.asarray(mk.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(11))) > 0
    trang = (np.abs(rgb - 255).sum(2) <= 90)
    mt = Image.fromarray((trang * 255).astype(np.uint8), 'L')
    nen_trang = np.asarray(mt.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(7))) > 0
    dung_toi = mat & ~nen_trang
    out = np.where(dung_toi[:, :, None], ra_t, ra_s)
    kq = arr.copy()
    kq[:, :, 2::-1] = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    return kq


def kho_anh(kit):
    """Đổi màu cả kho ảnh theo V7. Trả ({vị trí PictureOffset: loại}, {loại: số ảnh đổi})."""
    import dpa_picbank as PB
    kit.flush()
    ini = bytes(kit.ini)
    a, n, _ = PB.find_blob(ini)
    recs = PB.parse(ini[a:a + n])
    loai_theo_vt, dem, moi_recs = {}, {'toi': 0, 'sang': 0, 'mau': 0, 'giu': 0}, []
    vt = len(PB.MAGIC)
    for _, w, h, rec in recs:
        bpp = struct.unpack_from('<H', rec, 4 + 14)[0]
        if bpp != 32:
            moi_recs.append(rec)
            loai_theo_vt[vt] = 'giu'
            vt += len(rec)
            continue
        arr = _anh_rgb(rec, w, h)
        loai = _phan_loai(arr)
        kq = _doi_mot_anh(arr)
        loai_theo_vt[vt] = _lop_mat(kq[:, :, 2::-1].reshape(-1, 3).mean(0))
        px = rec[4 + 40:]
        moi = rec[:4 + 40] + kq.tobytes() + px[w * h * 4:]
        if len(moi) != len(rec):
            raise K.LoiKit('Z43: ảnh đổi màu lệch độ dài bản ghi')
        if moi != rec:
            dem[loai] += 1
        moi_recs.append(moi)
        vt += len(rec)
    kit.ini = bytearray(PB.replace(ini, PB.build(moi_recs))) if isinstance(kit.ini, bytearray) else PB.replace(ini, PB.build(moi_recs))
    kit._pic = None
    return loai_theo_vt, dem


# ---------------------------------------------------------------- A + B. từng phần tử
def _so(s, k_):
    v = W.getk(s, k_)
    if v in (None, '') or not str(v).lstrip('-').isdigit():
        return None
    return _hx(int(v))


def _hop(e):
    return tuple(int(float(W.getk(e, k_) or 0)) for k_ in ('X', 'Y', 'Width', 'Height'))


def _trong(hop, vung, du=2):
    x, y, w, h = hop
    cx, cy = x + w / 2.0, y + h / 2.0
    X, Y, Wv, Hv = vung
    return X - du <= cx <= X + Wv + du and Y - du <= cy <= Y + Hv + du and w <= Wv + 2 * du and h <= Hv + 2 * du


def _mat_state(s, loai_anh, la_khoi, hop=None):
    """Lớp MẶT (sau đổi màu) của một state: 'den' / 'sang' / None. Mặt = ảnh của state (mọi loại phần tử) hoặc màu tô (chỉ khối 10.2
    — chữ tĩnh / ô số có khoá tô mặc định dù vẽ trong suốt)."""
    vt = W.getk(s, 'PictureOffset')
    if vt not in (None, '') and str(vt).isdigit() and (W.getk(s, 'Picture Name') or ''):
        return loai_anh.get(int(vt), 'sang')
    if not la_khoi:
        return None
    f = _so(s, 'FgFillColor') or _so(s, 'BgColor')
    if f is None:
        return None
    return _lop_mat(_rgb(_mat_moi(f, hop)))


def _mat_moi(f, hop):
    """Màu mới của mặt TỐI cũ theo VAI: ô tab ĐANG CHỌN ở đầu trang (y <= 12, cao 60..76, rộng <= 120 — màn 10/21/22/23) = đảo
    màu cả ô (than đá, chữ trắng giữ) theo luật chủ máy 'mục đang chọn = đảo màu cả ô, không gạch chân'; mặt tối khác -> xám đá."""
    if f in TOI_MAT and hop is not None and hop[1] <= 12 and 60 <= hop[3] <= 76 and hop[2] <= 120:
        return T.CHU_2
    return TOI_MAT.get(f, MAT_MAP.get(f, f))


KENH = {'BT': T.XANH, 'ET': '#C62828'}
SO_KENH = {'#1565C0', '#C62828'}


def tung_phan_tu(kit, loai_anh):
    dem = {'mat_toi': 0, 'chu_trang_tren_sang': 0, 'net_toi': 0, 'vach_do': 0, 'so_bt_et': 0, 'nhan_kenh': 0}
    kit.flush()
    for s_ in range(0, 200):
        sid = str(s_)
        try:
            n = kit.n(sid)
        except Exception:
            continue
        ds = []
        for i in range(n):
            e, sts = kit.el(sid, i)
            ty, st_ = W.getk(e, 'Type') or '', W.getk(e, 'SubType') or ''
            ds.append((i, e, sts, ty, st_, _hop(e), ty == '10' and st_ == '2'))
        # mặt có thể nằm DƯỚI chữ: khối tô + phần tử có ảnh — giữ mặt của TỪNG trạng thái + biến đọc (đèn chữ đi cặp đèn mặt
        # cùng biến, vd mục 'Cài đặt' đang mở $940: trạng thái 1 = mặt than đá, chữ trắng)
        mat = []
        for i, e, sts, ty, st_, hop, la_khoi in ds:
            if sts and hop[2] >= 12 and hop[3] >= 12:
                ms = [_mat_state(s, loai_anh, la_khoi, hop) for s in sts]
                if any(ms):
                    mat.append((hop[2] * hop[3], hop, i, ms, W.getk(e, 'ReadVar') or ''))
        mat.sort(key=lambda t: t[0])

        def mat_duoi(i, hop, k_, bien, n_st):
            ung = [t for t in mat if t[2] != i and _trong(hop, t[1])]
            # ưu tiên mặt CÙNG biến đọc, rồi CÙNG số trạng thái (đèn chữ đi cặp đèn / nút mặt: mục 'Cài đặt' đang mở $940,
            # ô nhóm 'Phụ trợ' -> 'Đóng'), rồi mặt nhỏ nhất. LO56: hai mặt cùng cỡ -> lấy nhầm nút (mặt sáng) -> chữ trắng thành than
            def cap(t):
                return bool(bien and t[4] == bien) or (n_st > 1 and len(t[3]) == n_st)
            ung.sort(key=lambda t: (0 if (bien and t[4] == bien) else (1 if cap(t) else 2), t[0]))
            for _, v, j, ms, bj in ung:
                m = ms[k_] if (cap((0, v, j, ms, bj)) and k_ < len(ms)) else ms[0]
                if m:
                    return m
            return 'sang'                                                    # không nằm trên mặt nào = nền trang sáng
        khoi = [(hop, _so(sts[0], 'FgFillColor')) for i, e, sts, ty, st_, hop, la_khoi in ds if la_khoi and sts and _so(sts[0], 'FgFillColor')]
        for i, e, sts, ty, st_, hop, la_khoi in ds:
            # B. vạch đỏ trang trí (tiêu đề trang / thẻ) -> màu mặt bên dưới
            if la_khoi and sts and (_so(sts[0], 'FgFillColor') or '') in DO_SET and hop[2] <= 8 and 14 <= hop[3] <= 44:
                duoi = [(v[2] * v[3], m) for v, m in khoi if v != hop and m not in DO_SET and _trong(hop, v, 0)]
                m = min(duoi)[1] if duoi else T.DA
                m = TOI_MAT.get(m, MAT_MAP.get(m, m))
                kit.op('set_state', sid=sid, index=i, props=dict({k_: T.so(m) for k_ in K.FILLK}, FontColor=T.so(m)))
                dem['vach_do'] += 1
                continue
            bien = W.getk(e, 'ReadVar') or ''
            chu0 = (W.getstr(sts[0], 'wTextLen0') or '').strip() if sts else ''
            for k_, s in enumerate(sts):
                p = {}
                for fk in K.FILLK:
                    f = _so(s, fk)
                    if f in TOI_MAT:
                        p[fk] = T.so(_mat_moi(f, hop if la_khoi else None))
                rieng = _mat_state(s, loai_anh, la_khoi, hop)
                nen = rieng or mat_duoi(i, hop, k_, bien, len(sts))
                fc = _so(s, 'FontColor')
                if fc is not None:
                    if la_khoi and fc in TOI_MAT:
                        p['FontColor'] = T.so(_mat_moi(fc, hop))              # viền khối tối -> cùng màu mặt mới
                    elif fc in SANG_NET and nen == 'sang':
                        p['FontColor'] = T.so(SANG_NET[fc])                   # chữ trắng mà mặt bên dưới (sau đổi) sáng -> than đá
                        dem['chu_trang_tren_sang'] += 1
                    elif fc in TOI_MAT and not la_khoi and nen == 'sang':
                        p['FontColor'] = T.so(T.CHU)
                        dem['net_toi'] += 1
                    elif ty == '5' and fc in SO_KENH and int(W.getk(s, 'FontSize0') or 0) >= 36:
                        p['FontColor'] = T.so(T.CHU)                          # số BT / ET LỚN -> than đá (V7: màu kênh chỉ ở nhãn)
                        dem['so_bt_et'] += 1
                    elif ty == '10' and st_ == '6' and re.match(r'^(BT|ET)\s*°C$', chu0):
                        p['FontColor'] = T.so(KENH[chu0[:2]])                 # nhãn 'BT °C' / 'ET °C' mang màu kênh đồ thị
                        dem['nhan_kenh'] += 1
                if p:
                    if any(fk in p for fk in K.FILLK):
                        dem['mat_toi'] += 1
                    kit.op('set_state', sid=sid, index=i, state=k_, props=p)
    return dem


# ---------------------------------------------------------------- C. khoá màu còn lại toàn file
def khoa_con_lai(kit):
    import dpa_picbank as PB
    kit.flush()
    ini = bytes(kit.ini)
    a, n, _ = PB.find_blob(ini)
    dem = [0]

    def thay(m):
        ten = m.group(2).decode()
        h = _hx(int(m.group(3)))
        if h == '#000000' and BO_DEN.match(ten):
            return m.group(0)
        if ten == 'TransColor':
            return m.group(0)
        if ten == 'TitleFontColor' and h == '#FFFFFF':
            moi = T.CHU                                   # dòng tiêu đề bảng: nền nay xám đá sáng -> chữ than
        elif KP_CHU.match(ten):
            moi = {'#000080': T.CHU, '#FF0000': T.DO}.get(h)   # bàn phím số hệ thống: số navy -> than, phím lệnh đỏ chói -> đỏ OTL
        elif KP_NEN.match(ten):
            moi = {'#D8D8F8': T.DA_NHAT}.get(h)               # nền phụ bàn phím tím nhạt -> xám đá nhạt
        elif FONT_KEY.search(ten):
            moi = CHU_MAP.get(h)
        elif ten == 'BorderColor' and h in TOI_MAT:
            moi = T.DA_VIEN
        elif ten == 'BorderColor' and h == '#000000':
            moi = T.DA_400                                # viền đen thanh tiến trình 'Đã nạp' (cao 5 px) nhìn như vạch đen
        else:
            moi = MAT_MAP.get(h) or TOI_MAT.get(h)
        if moi is None or moi.upper() == h:
            return m.group(0)
        dem[0] += 1
        return m.group(1) + m.group(2) + b'=' + str(T.so(moi)).encode()
    rx = rb'(\r\n)([A-Za-z]*Colou?r[A-Za-z0-9_]*)=(\d+)(?=\r\n)'
    truoc = re.sub(rx, thay, ini[:a])
    sau = re.sub(rx, thay, ini[a + n:])
    moi = truoc + ini[a:a + n] + sau
    kit.ini = bytearray(moi) if isinstance(kit.ini, bytearray) else moi
    kit._pic = None
    return dem[0]


def nen_khoi_dong(kit):
    """Màn chờ khởi động (BootDelay): nền = màu góc ảnh logo khởi động (ảnh 1024 × 599 -> 1 dòng nền lộ ra), không đen."""
    import dpa_picbank as PB
    kit.flush()
    ini = bytes(kit.ini)
    m = re.search(rb'\r\nBootDelayPictureOffset=(\d+)\r\n', ini)
    if not m:
        return None
    vt = len(PB.MAGIC)
    for _, w, h, rec in PB.read(ini):
        if vt == int(m.group(1)) and struct.unpack_from('<H', rec, 4 + 14)[0] == 32:
            o = 4 + 40 + (5 * w + 5) * 4                     # điểm (5, 5) trong lòng ảnh (mép có khung 1 px)
            b, g, r = rec[o], rec[o + 1], rec[o + 2]
            mau = '#%02X%02X%02X' % (r, g, b)
            moi = re.sub(rb'(\r\nBootDelayBgColor=)\d+(?=\r\n)', lambda x: x.group(1) + str(T.so(mau)).encode(), ini)
            kit.ini = bytearray(moi) if isinstance(kit.ini, bytearray) else moi
            return mau
        vt += len(rec)
    return None


def dung(kit):
    """Bước Z43 — gọi CUỐI ui_zoom.lam (sau mọi bước vẽ, trước các bước gác)."""
    loai_anh, dem_anh = kho_anh(kit)
    dem = tung_phan_tu(kit, loai_anh)
    kit.flush()
    dem['khoa_con_lai'] = khoa_con_lai(kit)
    dem['anh'] = dem_anh
    dem['nen_khoi_dong'] = nen_khoi_dong(kit)
    for ten, v in (('ink', T.CHU), ('ink-2', T.CHU_2), ('muted', T.CHU_PHU), ('page', T.DA), ('well', T.DA_NHAT),
                   ('line-card', T.DA_DAI), ('line-ctrl', T.DA_VIEN), ('header', T.DA), ('on-header', T.CHU),
                   ('on-header-2', T.CHU_2)):
        K.MAU[ten] = v
    return dem
