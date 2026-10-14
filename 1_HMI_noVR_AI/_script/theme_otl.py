# -*- coding: utf-8 -*-
"""Z25 (10/10/2026) — BẢNG MÀU OTL cho toàn app. Chủ máy: "phối lại màu toàn bộ app theo màu đỏ, đen nhám, xám, nâu, xanh dương".
Soát bằng ui-ux-pro-max (Flat Design, 60-30-10, color-semantic tokens, color-accessible-pairs ≥ 4,5 : 1):
  60 % XÁM sáng + trắng (nền trang, thẻ) · 30 % ĐEN NHÁM (dải trạng thái, dock, ô icon, nút chính, bảng thương hiệu)
  10 % ĐỎ OTL (đang bật / đang mở / đang chạy / lỗi) · NÂU cà phê (tiến trình rang: bước đã qua, cột mức, kênh Gas đồ thị)
  · XANH DƯƠNG (thông tin / dữ liệu: BT, chọn, 'hợp lệ' — thay xanh lá cũ). Vàng hổ phách giữ cho CẢNH BÁO (IEC 60073).
Đổi ở GỐC của bước ZOOM (ngay sau khi nạp R0, trước mọi bước khác):
  · mọi khoá màu (…Color=) của phần tử / trạng thái / màn có giá trị ĐÚNG BẰNG một màu token cũ -> màu mới;
  · mọi ảnh trong kho ảnh: điểm ảnh nằm trên đoạn trộn giữa hai màu token cũ (khử răng cưa) -> trộn tương ứng của hai màu mới;
    điểm ảnh không thuộc bảng (logo, hạt cà phê, cờ…) giữ nguyên. Ảnh ghi lại ĐÚNG kích thước -> PictureOffset không đổi.
  · K.MAU (token của kit) cập nhật -> mọi phần dựng sau dùng bảng mới."""
import re

import numpy as np

import ui_kit_v28 as K

# token v28 cũ -> màu mới (đỏ · đen nhám · xám · nâu · xanh dương)
MOI = {
    'page': '#E4E4E7', 'card': '#FFFFFF', 'well': '#F1F1F3', 'header': '#1C1C1F',
    'line-card': '#C9C9CF', 'line-ctrl': '#6B6B73', 'ink': '#18181B', 'ink-2': '#3F3F46', 'muted': '#66666E',
    'on-header': '#FFFFFF', 'on-header-2': '#D4D4D8',
    'state-fault': '#C62828', 'state-warn': '#F9A825', 'state-run': '#1565C0', 'state-act': '#1565C0', 'on-state': '#FFFFFF',
    'ch-bt': '#1565C0', 'ch-et': '#C62828', 'ch-ror': '#18181B', 'ch-gas': '#8D5524',
}
# màu cũ của các đời trước còn HIỆN trên màn (đo trên R0) -> màu mới tương ứng
CU_THEM = {'#D7DADE': '#D4D4D8', '#6E7378': '#66666E', '#14161A': '#18181B', '#ECEEEF': '#EEEEF0', '#1A1A1A': '#1C1C1F',
           # hồng / xanh lá đời trước còn hiện (soi LO25: chú giải 'Gas %' của đồ thị vẫn hồng) -> nâu / xanh dương
           '#CC4078': '#8D5524', '#05CB59': '#1565C0', '#00FC00': '#1565C0', '#00FF00': '#1565C0', '#008000': '#1565C0',
           '#D9FFD9': '#E3EEFB'}
# màu dùng riêng cho phần dựng ở bước ZOOM (dock, màn thợ, đăng nhập)
DEN = '#1C1C1F'          # đen nhám — dải dock / dải trạng thái / bảng thương hiệu
O = '#2A2A2E'            # ô trên nền đen nhám
O_VIEN = '#3B3B40'
DO = '#B91C1C'           # đỏ OTL (Z43 11/10: #DC2626 -> #B91C1C như bản thử V7 — chữ trắng trên đỏ 6,5 : 1)
DO_NHAT = '#FDE4E4'
NAU = '#8D5524'          # nâu cà phê
NAU_DAM = '#6B3E1C'
NAU_NHAT = '#F3E8DF'
XANH = '#1565C0'         # xanh dương
XAM_SANG = '#E4E4E7'
XAM = '#A1A1AA'
XAM_NHAT = '#E4E4E7'

# Z43 (11/10/2026) BỘ ÁO V7 — chủ máy: "tôi không thích màu đen nữa, loại bỏ màu đen ra" · "xám và đỏ là chủ đạo nhé, xanh dương
# ít ít thôi nhưng vẫn phải có" · CẤM vạch / dải màu ở mép nút hay thẻ. Xám ẤM tông đá (hợp cà phê) thay xám lạnh + đen nhám;
# chữ than đá thay đen. Bản thử chấm 89/100 bằng ui-ux-pro-max (scratchpad V7.png). Áp ở bước cuối ui_ao_v7.dung.
CHU = '#44403C'          # chữ chính — than đá (10,3 : 1 trên trắng), KHÔNG đen tuyền
CHU_2 = '#57534E'        # chữ phụ đậm
CHU_PHU = '#6E6762'      # chữ phụ nhạt (≥ 5 : 1 trên #F5F5F4)
DA_DAI = '#D6D3D1'       # dải dock / khung
DA = '#E7E5E4'           # mặt nút phụ, đầu trang, ô ± (thay đen nhám)
DA_NHAT = '#F5F5F4'      # ô trên dải, dải trạng thái
DA_VIEN = '#78716C'      # viền nút (≥ 3 : 1 trên trắng / xám đá)
DA_400 = '#A8A29E'       # vạch ngăn, viền nhạt
DO_DAM = '#7F1D1D'       # nút chính đang chạy / icon trên ô bật
DO_BAT = '#FECACA'       # ô lệnh ĐANG BẬT (cả ô đỏ nhạt + viền đỏ) — chữ than vẫn 7 : 1 (nhãn dock một màu cho cả hai trạng thái)

# Z60 (14/10/2026) BỘ MÀU ĐỒ THỊ CHUNG với web 6081 / ảnh tem (noVNC/xem_me.js MAU_DT, PHA_MAU) — chủ máy chốt "phân màu chuẩn chỉ",
# chọn "đổi web, ghi việc đổi HMI". Mỗi kênh một màu, không trùng màu pha; NAU (#8D5524) vẫn = tiến trình rang ở chỗ khác.
DT_BT = '#1565C0'        # BT xanh dương (= XANH)
DT_ET = '#C62828'        # ET đỏ
DT_ROR = '#7C3AED'       # RoR tím (trước: xanh thép #2870B0 — gần trùng BT)
DT_GAS = '#EA580C'       # gas cam (trước: nâu — trùng màu pha Maillard)
DT_GIO = '#0891B2'       # gió xanh ngọc
DT_TRONG = '#57534E'     # trống xám đá (trước: đen #000000 — trái V7)
PHA_SAY = '#65A30D'      # pha Sấy xanh lá (hạt còn xanh) — trước: xanh dương, trùng BT
PHA_MAILLARD = '#CA8A04'  # pha Maillard vàng nghệ — trước: nâu, trùng gas
PHA_PHAT_TRIEN = '#7C2D12'  # pha Phát triển nâu cà phê


def so(hexm):
    return int(hexm[1:3], 16) + int(hexm[3:5], 16) * 256 + int(hexm[5:7], 16) * 65536


def _rgb(hexm):
    return (int(hexm[1:3], 16), int(hexm[3:5], 16), int(hexm[5:7], 16))


def bang_doi():
    """{màu cũ '#RRGGBB': màu mới} — token cũ (tokens.json lúc dựng R0) + màu đời trước còn hiện."""
    d = {}
    for ten, cu in K.TOK['mau'].items():
        if ten in MOI and cu.upper() != MOI[ten].upper():
            d[cu.upper()] = MOI[ten].upper()
    d.update({k_.upper(): v.upper() for k_, v in CU_THEM.items()})
    return d


def _doi_khoa(ini, bang):
    """Mọi dòng ...Color...=<số> có giá trị đúng bằng màu cũ -> màu mới. Trả (ini mới, số khoá đã đổi)."""
    so_bang = {so(c): so(m) for c, m in bang.items()}
    dem = [0]

    def thay(m):
        v = int(m.group(2))
        moi = so_bang.get(v & 0xFFFFFF)
        if moi is None:
            return m.group(0)
        dem[0] += 1
        return m.group(1) + str(moi).encode()
    ini = re.sub(rb'(\r\n[A-Za-z]*Colou?r[A-Za-z0-9_]*=)(\d+)(?=\r\n)', thay, ini)
    return ini, dem[0]


def _doi_anh(arr, bang, nguong=6.0):
    """arr: (H, W, 4) BGRA uint8 -> bản đổi màu (điểm ảnh trên đoạn trộn giữa hai màu cũ -> trộn hai màu mới)."""
    cu = np.array([_rgb(c) for c in bang] + [_rgb(c) for c in ('#FFFFFF', '#000000')], dtype=np.float32)
    moi = np.array([_rgb(bang[c]) for c in bang] + [_rgb(c) for c in ('#FFFFFF', '#000000')], dtype=np.float32)
    # thêm các màu token KHÔNG đổi (đỏ, xanh…) làm đầu mút đoạn trộn: viền khử răng cưa giữa màu đổi và màu giữ
    giu = [v.upper() for v in K.TOK['mau'].values() if v.upper() not in bang]
    if giu:
        cu = np.vstack([cu, np.array([_rgb(c) for c in giu], dtype=np.float32)])
        moi = np.vstack([moi, np.array([_rgb(c) for c in giu], dtype=np.float32)])
    rgb = arr[:, :, 2::-1].reshape(-1, 3).astype(np.float32)       # BGRA -> RGB
    u, inv = np.unique(rgb, axis=0, return_inverse=True)
    n = len(cu)
    ia, ib = np.triu_indices(n, k=1)
    A, B = cu[ia], cu[ib]                                          # (P, 3)
    AB = A - B
    L2 = np.maximum((AB * AB).sum(1), 1e-6)                        # (P,)
    t = ((u[:, None, :] - B[None]) * AB[None]).sum(2) / L2[None]   # (U, P)
    t = np.clip(t, 0.0, 1.0)
    gan = B[None] + t[:, :, None] * AB[None]                       # (U, P, 3)
    d = np.sqrt(((u[:, None, :] - gan) ** 2).sum(2))               # (U, P)
    p = d.argmin(1)
    dmin = d[np.arange(len(u)), p]
    tt = t[np.arange(len(u)), p]
    ra = moi[ib[p]] + tt[:, None] * (moi[ia[p]] - moi[ib[p]])
    ra = np.where((dmin <= nguong)[:, None], ra, u)
    out = ra[inv.reshape(-1)].reshape(arr.shape[0], arr.shape[1], 3)
    kq = arr.copy()
    kq[:, :, 2::-1] = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    return kq


def _doi_kho_anh(ini, bang):
    import struct
    import dpa_picbank as PB
    a, n, _ = PB.find_blob(ini)
    recs = PB.parse(ini[a:a + n])
    moi_recs, doi = [], 0
    for _, w, h, rec in recs:
        bpp = struct.unpack_from('<H', rec, 4 + 14)[0]
        if bpp != 32:
            moi_recs.append(rec)
            continue
        hdr, px = rec[:4 + 40], rec[4 + 40:]
        arr = np.frombuffer(px[:w * h * 4], dtype=np.uint8).reshape(h, w, 4)
        kq = _doi_anh(arr, bang)
        if not np.array_equal(kq, arr):
            doi += 1
        moi_recs.append(hdr + kq.tobytes() + px[w * h * 4:])
        if len(moi_recs[-1]) != len(rec):
            raise K.LoiKit('ảnh đổi màu lệch độ dài bản ghi')
    return PB.replace(ini, PB.build(moi_recs)), doi, len(recs)


def doi_mau_toan_bo(kit):
    """Đổi màu cả project (khoá màu + kho ảnh) theo bảng mới; cập nhật token của kit. Gọi NGAY sau khi nạp R0."""
    import dpa_picbank as PB
    kit.flush()
    bang = bang_doi()
    ini = bytes(kit.ini)
    a, n, _ = PB.find_blob(ini)
    truoc, sau = ini[:a], ini[a + n:]
    truoc, n1 = _doi_khoa(truoc, bang)
    sau, n2 = _doi_khoa(sau, bang)
    ini = truoc + ini[a:a + n] + sau
    ini, n_anh, tong = _doi_kho_anh(ini, bang)
    kit.ini = bytearray(ini) if isinstance(kit.ini, bytearray) else ini
    kit._pic = None
    for ten, v in MOI.items():
        K.MAU[ten] = v
    return {'khoa_mau': n1 + n2, 'anh_doi': n_anh, 'anh_tong': tong, 'cap_mau': len(bang)}
