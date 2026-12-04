# -*- coding: utf-8 -*-
"""Z66 / Z67 (21/10/2026) — sửa các lỗi tìm được khi SOÁT TÍNH NĂNG trên panel thật LO107 + board thật (chủ máy: "tìm ra các tính
năng trên HMI mà nó đang không hoạt động hoặc hoạt động không hiệu quả" -> "sửa đi, toàn bộ").

Z66 dung(kit)  — chạy TRƯỚC Z65 / Z64 (chữ mới còn được dịch):
  1. Xoá hồ sơ (màn 8): macro nút Xoá luôn FILL($M100, 0, 30) = xoá TÊN hồ sơ 01 dù đang chọn ô nào -> xoá tên đúng ô W40016.
  2. Nhật ký rang (màn 10 / 21) mở từ Cảnh báo: nút 'Trước' luôn Goto 9 -> Cài đặt·Hệ thống đè lên nền Cảnh báo (thanh dưới
     sáng 2 ô). Nút 'Số liệu mẻ' (23 / 22) đánh dấu $818 = 1, nút 'Xem đồ thị mẻ cũ' (9) đánh dấu 0; 'Trước' tách hai bản theo $818.
     Nút 'Xem đồ thị mẻ cũ' còn tự CLOSESUBSCREEN(10) sau khi mở màn 10 (lỗi có sẵn, bấm không ra gì) -> bỏ dòng đó.
  3. Ô mã cảnh báo góc phải (màn 2, 6, 12, 13): chạm vào không làm gì -> chạm mở màn Cảnh báo (chép nút Cảnh báo của dock).
  4. Tiêu đề trang Hồ sơ 1/2/3 trong suốt: bấm trang 2 -> 3 panel không xoá chữ cũ ("2" chồng "3") -> mặt đặc màu trang.
     Tiêu đề hộp thoại 8 / 11 / 16 / 17 / 18 / 20: lần mở ĐẦU sau khởi động chỉ còn đuôi câu -> mặt đặc + hiện theo $812.0
     (Lua bật ~0,5 s sau khi hộp mở; đo LO109: cả 4 hộp đủ tiêu đề ngay lần đầu).
  5. So sánh (màn 19): 'Mẻ đang rang 0:0' -> số 2 chữ số có số 0 đầu (00:00).
  6. Công nhân thấy biển cấm ⊘ của Delta đè lên số trên màn Cài đặt (ô Làm nguội sau xả, công tắc Điều khiển từ PC)
     -> tắt biển cấm, thêm ổ khoá nhỏ góc thẻ (cùng kiểu Z39 / màn thợ).
  7. Cảnh báo nghiêm trọng hiện HAI dòng ở 'Đang có' (dòng thường + dòng CHỜ XÁC NHẬN) -> tắt dòng thường của 15 mã có chốt.
  8. Hộp 'Ghi đè hồ sơ?' (16): firmware nay chỉ thay hồ sơ lúc NẠP HẠT (mẻ huỷ trước đó giữ hồ sơ cũ) -> sửa câu.
Z67 mo_ta(kit) — chạy SAU Z64: 269 / 385 phần tử bấm / nhập mang mô tả mặc định Delta ('Decrement_127', 'Numeric Entry_096')
  -> Nhật ký thao tác vô nghĩa. Mô tả = nhãn của chính nút / chữ trong nút / tên thẻ phía trên, ĐỦ 14 ngôn ngữ (lấy chữ đã dịch)."""
import re
import sys

import ui_kit_v28 as K
from ui_kit_v28 import W

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_macro_compiler as MC  # noqa: E402
import t_alarm_macro as TM  # noqa: E402

CO_TRUOC = '$818'                       # 1 = Nhật ký rang mở từ Cảnh báo (ô trống: memory panel-w-trung-o-noi-bo)
CO_TIEU_DE_HOP = '$812'                 # Lua bật 1 khi hộp thoại đã mở ~0,5 s (tiêu đề vẽ lần hai)
MAN_HO_SO = ('6', '12', '13')
MAN_HOP = ('8', '11', '16', '17', '18', '20')
MAN_O_CB = ('2', '6', '12', '13')
O_CB = (912, 13, 98, 30)               # đèn $991.0 của ô mã cảnh báo (ui_g4e.o_canh_bao)
NUT_CB_DOCK = (208, 522, 86, 70)
GHI_DE = ('Old data is replaced only at charge.', 'Dữ liệu cũ chỉ bị thay khi nạp hạt.')
SO_NGON = len(__import__('ui_da_ngon_ngu').LANGS) + 2   # 06/11/2026: theo Z64 (2 khe san co + so khe them), truoc la 14 co dinh
MAC_DINH = re.compile(r'^([A-Za-z][A-Za-z &]*_\d{1,4}|Goto (config |profile )?screen( \d+)?|Home screen)$', re.I)


def _hop(el):
    return tuple(int(float(W.getk(el, k) or 0)) for k in ('X', 'Y', 'Width', 'Height'))


def _macro(kit, sid, i, kind):
    kit.flush()
    if (W.getk(kit.el(sid, i)[0], kind + 'Len') or '0') == '0':
        return ''
    ini = bytes(kit.ini)
    mb = TM._find_block(ini, sid, i, kind)
    return MC.decompile(ini[mb['body_a']:mb['body_a'] + mb['n']])


def _ghi_macro(kit, sid, i, kind, code):
    kit.flush()
    kit.ini, _ = TM.op_macro_write(kit.ini, code, sid=sid, index=i, kind=kind)
    kit.flush()


def _mot(kit, sid, dk, ten):
    kit.flush()
    ra = [i for i in range(kit.n(sid)) if dk(*kit.el(sid, i))]
    if len(ra) != 1:
        raise K.LoiKit('Z66 màn %s: %s — thấy %d phần tử (mong 1)' % (sid, ten, len(ra)))
    return ra[0]


def _hien(kit, sid, i, bit, k):
    kit.chen_khoa(sid, i, 'VisibleLink', 1)
    kit.chen_khoa(sid, i, 'VisibleVar', bit)
    kit.chen_khoa(sid, i, 'VisibleCondition', 0 if k == 1 else 1)


# ------------------------------------------------------------------ 1. Xoá hồ sơ đúng ô
def xoa_ho_so(kit):
    i = _mot(kit, '8', lambda e, s: W.getk(e, 'Type') == '1' and W.getk(e, 'WriteVar') == '{Link2}1@W40018', 'nút Xoá')
    cu = _macro(kit, '8', i, 'AfterExecMacro')
    if 'FILL($M100, 0, 30)' not in cu or 'CLOSESUBSCREEN(8)' not in cu:
        raise K.LoiKit('Z66 màn 8: macro nút Xoá khác mẫu:\n%s' % cu)
    dong = ['CLOSESUBSCREEN(8)']
    for n in range(1, 31):
        dong.append('%s {Link2}1@W40016 == %d' % ('IF' if n == 1 else 'ELSEIF', n))
        dong.append('\tFILL($M%d, 0, 30)' % (100 + 30 * (n - 1)))
    dong += ['ENDIF', 'FILL($M1000, 0, 30)']
    _ghi_macro(kit, '8', i, 'AfterExecMacro', '\n'.join(dong) + '\n')
    return 30


# ------------------------------------------------------------------ 2. 'Trước' của Nhật ký rang về đúng nơi mở
def truoc_dung_cho(kit):
    n = 0
    for sid in ('23', '22'):
        i = _mot(kit, sid, lambda e, s: W.getk(e, 'Type') == '1' and W.getk(e, 'GoToScreenID') == '10' and _hop(e)[1] == 8,
                 'thẻ Số liệu mẻ')
        if _macro(kit, sid, i, 'AfterExecMacro'):
            raise K.LoiKit('Z66 màn %s: thẻ Số liệu mẻ đã có macro' % sid)
        _ghi_macro(kit, sid, i, 'AfterExecMacro', '%s = 1\n' % CO_TRUOC)
        n += 1
    i = _mot(kit, '9', lambda e, s: W.getk(e, 'Type') == '1' and W.getk(e, 'GoToScreenID') == '10', 'nút Xem đồ thị mẻ cũ')
    cu = _macro(kit, '9', i, 'AfterExecMacro')
    # panel thật LO108: macro Sau-bấm chạy SAU khi đã mở màn 10 -> dòng CLOSESUBSCREEN(10) đóng luôn màn vừa mở, nút "Xem đồ thị
    # mẻ cũ" chỉ rơi về phông 26 (lỗi có sẵn). Bỏ dòng đó.
    if cu.count('CLOSESUBSCREEN(10)\n') != 1:
        raise K.LoiKit('Z66 màn 9: macro nút Xem đồ thị mẻ cũ khác mẫu:\n%s' % cu)
    _ghi_macro(kit, '9', i, 'AfterExecMacro', '%s = 0\n' % CO_TRUOC + cu.replace('CLOSESUBSCREEN(10)\n', ''))
    n += 1
    for sid in ('10', '21'):
        i = _mot(kit, sid, lambda e, s: W.getk(e, 'Type') == '1' and W.getk(e, 'GoToScreenID') == '9' and _hop(e)[1] == 8,
                 'nút Trước')
        x, y, _, _ = _hop(kit.el(sid, i)[0])
        j = kit.op('copy_element', sid=sid, index=i, to_screen=sid, x=x, y=y, props={'GoToScreenID': 23})['to']['index']
        _hien(kit, sid, i, CO_TRUOC + '.0', 0)
        _hien(kit, sid, j, CO_TRUOC + '.0', 1)
        _ghi_macro(kit, sid, j, 'AfterExecMacro', 'CLOSESUBSCREEN(21)\nCLOSESUBSCREEN(10)\nCLOSESUBSCREEN(9)\n')
        n += 1
    return n


# ------------------------------------------------------------------ 3. chạm ô mã cảnh báo -> màn Cảnh báo
def o_canh_bao_cham(kit):
    n = 0
    for sid in MAN_O_CB:
        _mot(kit, sid, lambda e, s: W.getk(e, 'Type') == '2' and _hop(e) == O_CB, 'đèn ô mã cảnh báo')
        i = _mot(kit, sid, lambda e, s: W.getk(e, 'Type') == '1' and _hop(e) == NUT_CB_DOCK and W.getk(e, 'GoToScreenID') == '23',
                 'nút Cảnh báo của dock')
        x, y, w, h = O_CB
        j = kit.op('copy_element', sid=sid, index=i, to_screen=sid, x=x, y=y,
                   props={'Width': w, 'Height': h, 'Style': 3})['to']['index']
        kit.bo_anh(sid, j)
        for st in range(len(kit.el(sid, j)[1])):
            kit.text(sid, j, en='', vi='', state=st)
        n += 1
    return n


# ------------------------------------------------------------------ 4. tiêu đề mặt đặc
def tieu_de_dac(kit):
    n = 0
    for sid in MAN_HO_SO:
        i = _mot(kit, sid, lambda e, s: (W.getk(e, 'Type'), W.getk(e, 'SubType')) == ('10', '6') and _hop(e)[:2] == (106, 10),
                 'tiêu đề trang')
        n += _mat_dac(kit, sid, i)
    for sid in MAN_HOP:
        if sid not in map(str, W.screen_ids(kit.ini)):
            continue
        ds = [i for i in range(kit.n(sid)) if (W.getk(kit.el(sid, i)[0], 'Type'), W.getk(kit.el(sid, i)[0], 'SubType')) == ('10', '6')
              and _hop(kit.el(sid, i)[0])[1] <= 10 and _hop(kit.el(sid, i)[0])[3] <= 44]
        if len(ds) > 1:
            raise K.LoiKit('Z66 hộp %s: thấy %d tiêu đề' % (sid, len(ds)))
        for i in ds:
            n += _mat_dac(kit, sid, i)
    return n


def _mat_dac(kit, sid, i):
    e, sts = kit.el(sid, i)
    mau_mat = W.getk(sts[0], 'FgColor')
    kit.op('set_prop', sid=sid, index=i, props={'Style': 0})
    kit.op('set_state', sid=sid, index=i, props={'FgFillType': 1, 'FillStyle': 1, 'BgColor': mau_mat, 'FgFillColor': mau_mat,
                                                 'FgFillEndColor': mau_mat})
    if sid in MAN_HOP:
        # panel thật LO108: mặt đặc CHƯA đủ — hộp 17 / 18 mở lần đầu sau khởi động vẫn chỉ vẽ đuôi tiêu đề. Tiêu đề hiện theo
        # $812.0 do Lua bật ~0,5 s sau khi hộp mở (lua_do_thi_gian.lua tieuDeHop) -> panel vẽ ở lần thứ hai.
        # LO109 đo lại: vẫn hỏng 1/2 lần khởi động (chữ đậm vẽ lúc chạy) -> tiêu đề thành CHỮ DẠNG ẢNH (DIAScreen vẽ sẵn lúc biên dịch).
        _hien(kit, sid, i, CO_TIEU_DE_HOP + '.0', 1)
        kit.op('set_prop', sid=sid, index=i, props={'UseBMPText': 1})
    return 1


# ------------------------------------------------------------------ 5. So sánh 00:00
def so_hai_chu_so(kit):
    n = 0
    for dc in ('{Link2}1@W40068', '{Link2}1@W40069'):
        i = _mot(kit, '19', lambda e, s: W.getk(e, 'Type') == '5' and W.getk(e, 'ReadVar') == dc, 'ô ' + dc)
        kit.op('set_prop', sid='19', index=i, props={'LeadingZero': 1, 'IntNum': 2})
        n += 1
    return n


# ------------------------------------------------------------------ 6. biển cấm ⊘ màn Cài đặt -> ổ khoá góc thẻ
def bo_bien_cam(kit):
    n = 0
    for dc, khoa, cx in (('$M22', '$926.0', 1002), ('{Link2}1@W40014', '$920.0', 662)):
        i = _mot(kit, '1', lambda e, s: W.getk(e, 'WriteVar') == dc and W.getk(e, 'InterLockVar') == khoa, 'ô ' + dc)
        kit.op('set_prop', sid='1', index=i, props={'InterLockViewMode': 0})
        j = kit.them_den('1', khoa)
        kit.hop('1', j, (cx - 24, 98, cx, 122))
        kit.dat_anh('1', j, kit.icon('khoa', 24, 'muc', 'card'), states=[1])
        n += 1
    return n


# ------------------------------------------------------------------ 7. cảnh báo nghiêm trọng một dòng
def canh_bao_mot_dong(kit):
    kit.flush()
    ini = bytes(kit.ini)
    tin = {}
    for m in re.finditer(rb'\r\nwMessageLen(\d{3})-000=\d+\r\n((?:(?!\r\n)[\s\S])*)', ini):
        tin[int(m.group(1))] = m.group(2).decode('utf-16le', 'ignore').replace('\x00', '')
    chot = {t[:3] for t in tin.values() if ' - AWAITING ACK - ' in t}
    tat = sorted(no for no, t in tin.items() if t[:3] in chot and 'AWAITING ACK' not in t and re.match(r'^\d{3} - ', t))
    if len(chot) != 15 or len(tat) != 15:
        raise K.LoiKit('Z66 cảnh báo: %d mã có chốt, %d dòng thường (mong 15 / 15)' % (len(chot), len(tat)))
    kit.ini, _ = TM.op_alarm_bulk_enable(kit.ini, False, nos=tat)
    kit.flush()
    return len(tat)


# ------------------------------------------------------------------ 8. câu hộp Ghi đè
def cau_ghi_de(kit):
    i = _mot(kit, '16', lambda e, s: (W.getk(e, 'Type'), W.getk(e, 'SubType')) == ('10', '6') and _hop(e)[:2] == (20, 112),
             'dòng 2 hộp Ghi đè')
    kit.text('16', i, en=GHI_DE[0], vi=GHI_DE[1])
    return 1


def dung(kit):
    kit.flush()
    ra = {'xoa_ho_so': xoa_ho_so(kit), 'truoc': truoc_dung_cho(kit), 'o_canh_bao': o_canh_bao_cham(kit),
          'tieu_de_dac': tieu_de_dac(kit), 'so_00': so_hai_chu_so(kit), 'bien_cam': bo_bien_cam(kit),
          'canh_bao_tat': canh_bao_mot_dong(kit), 'ghi_de': cau_ghi_de(kit)}
    kit.flush()
    return ra


# ------------------------------------------------------------------ Z67 mô tả phần tử cho nhật ký thao tác
RX_O_HO_SO = re.compile(r'^\{Link2\}1@W40(2\d\d)$')       # nút chọn ô hồ sơ ghi W40201..W40230
# Nút mặt ảnh / chỉ có chữ lý do khoá: nhãn theo địa chỉ ghi, câu tiếng Anh có sẵn trong sổ câu i18n/nguon.tsv (dịch theo Z64)
DAC_BIET = {'{Link2}1@W40151': ('Start batch', 'Stop program'), '{Link2}1@W40023': ('MANUAL ROAST', 'AUTO ROAST'),
            '{Link2}1@W40107': ('DE °C',), '{Link2}1@W40110': ('FCs °C',), '$M1500': ('Web',), '$1110': ('Web',)}


def _dich_nhan(ens, _bang={}):
    """[14 khe] = các câu EN ghép ' / ', mỗi khe theo bản dịch Z64 (VI lấy cột vi của nguon.tsv; thiếu câu thì giữ tiếng Anh)."""
    import os
    import ui_da_ngon_ngu as DNN
    if not _bang:
        _bang['bd'] = DNN.BangDich()
        _bang['vi'] = {}
        for dong in open(os.path.join(DNN.I18N, 'nguon.tsv'), encoding='utf-8').read().splitlines()[1:]:
            c = dong.split('\t')
            _bang['vi'][c[5]] = c[6]
    bd, vi = _bang['bd'], _bang['vi']
    ra = [' / '.join(ens), ' / '.join(vi.get(e) or e for e in ens)]
    for k, ma, *_ in DNN.LANGS:
        ra.append(' / '.join(bd.cau(e, ma) or e for e in ens).replace('¶', ' '))
    if len(ra) != SO_NGON:
        raise K.LoiKit('Z67: %d khe ngôn ngữ (mong %d)' % (len(ra), SO_NGON))
    return ra


KHE_KHONG_CACH = (9, 10, 13)            # zh_TW, zh_CN, ja: xuống dòng giữa hai chữ Hán / kana -> nối liền, không thêm dấu cách


def _chu(st, k):
    noi = '' if k in KHE_KHONG_CACH else ' '
    return re.sub(r'\s+', ' ', (W.getstr(st, 'wTextLen%d' % k) or '').replace('\r\n', noi)).strip()


def _co_chu(t):
    return bool(t) and t != '###' and bool(re.search(r'[^\W\d_]', t))


def _trong(a, b):
    """Hộp a nằm TRỌN trong hộp b."""
    return b[0] <= a[0] and b[1] <= a[1] and a[0] + a[2] <= b[0] + b[2] and a[1] + a[3] <= b[1] + b[3]


def _nhan(cac_chu, el_hop, sts, k, o_nhap):
    """Nhãn ngôn ngữ k: chữ của chính phần tử -> chữ tĩnh KHÔNG điều kiện nằm TRỌN trong hộp (ô nhập: chỉ 60 % trên — dòng 'Thực'
    ở đáy thẻ không phải tên) -> tên thẻ sát phía trên (cách <= 60 px, chồng ngang >= nửa bề rộng) -> chữ CÓ điều kiện nằm trọn
    trong hộp, cùng hàng trên cùng thì ghép 'A / B' (thẻ Gió / Áp hút, nút Bắt đầu / Dừng)."""
    t = _chu(sts[0], k) if sts else ''
    if _co_chu(t):
        return t
    x, y, w, h = el_hop

    def trong(dk):
        return sorted((c[0][1], c[0][0], c[1][k]) for c in cac_chu if c[2] == dk and _trong(c[0], el_hop) and _co_chu(c[1][k])
                      and (not o_nhap or c[0][1] + c[0][3] / 2 <= y + 0.6 * h))
    ds = trong(False)
    if ds:
        return ds[0][2]
    tren = [(y - (c[0][1] + c[0][3]), c[1][k]) for c in cac_chu
            if not c[2] and _co_chu(c[1][k]) and -4 <= y - (c[0][1] + c[0][3]) <= 60
            and min(x + w, c[0][0] + c[0][2]) - max(x, c[0][0]) >= w / 2]
    if tren:
        return min(tren)[1]
    ds = trong(True)
    if ds:
        hang = []
        for yy, _, t in ds:
            if yy <= ds[0][0] + 4 and t not in hang:
                hang.append(t)
        return ' / '.join(hang)
    return ''


def _mac_dinh(e):
    return any(MAC_DINH.match(W.getstr(e, 'wDescTextLen%d' % k) or '') for k in (0, 1))


def _so_ho_so(wv):
    """Số ô hồ sơ của nút chọn ô (W40201..230) hoặc ô tên ($M100 + 30·(n−1)), không phải thì None."""
    m = RX_O_HO_SO.match(wv or '')
    if m and 1 <= int(m.group(1)) - 200 <= 30:
        return int(m.group(1)) - 200
    m = re.match(r'^\$M(\d+)$', wv or '')
    if m and 100 <= int(m.group(1)) < 1000 and (int(m.group(1)) - 100) % 30 == 0:
        return (int(m.group(1)) - 100) // 30 + 1
    return None


def mo_ta(kit):
    kit.flush()
    dem, thieu = 0, []
    for sid in map(str, W.screen_ids(kit.ini)):
        cac_chu = []
        for i in range(kit.n(sid)):
            e, sts = kit.el(sid, i)
            if (W.getk(e, 'Type'), W.getk(e, 'SubType')) == ('10', '6') and sts:
                cac_chu.append((_hop(e), [_chu(sts[0], k) for k in range(SO_NGON)],
                                W.getk(e, 'VisibleVar') not in (None, '', 'None')))
        # vòng 1: nhãn trực tiếp; vòng 2: ± / chuyển màn / ô hồ sơ mượn nhãn của phần tử anh em
        nhan, cho = {}, []
        for i in range(kit.n(sid)):
            e, sts = kit.el(sid, i)
            if W.getk(e, 'Type') not in ('1', '6', '7'):
                continue
            if not _mac_dinh(e):
                nhan[i] = [W.getstr(e, 'wDescTextLen%d' % k) for k in range(SO_NGON)]
                continue
            cho.append(i)
            if W.getk(e, 'WriteVar') in DAC_BIET:
                nhan[i] = _dich_nhan(DAC_BIET[W.getk(e, 'WriteVar')])
                continue
            if (W.getk(e, 'Type') == '1' and W.getk(e, 'SubType') in ('8', '9')) or _so_ho_so(W.getk(e, 'WriteVar')):
                continue
            moi = [_nhan(cac_chu, _hop(e), sts, k, W.getk(e, 'Type') == '6') for k in range(SO_NGON)]
            if moi[0]:
                nhan[i] = moi
        ten_ho_so = next((nhan[j] for j in nhan if W.getk(kit.el(sid, j)[0], 'GoToScreenID') == '6' and nhan[j][0]
                          and _hop(kit.el(sid, j)[0]) == (108, 522, 86, 70)), None)       # ô 'Hồ sơ' của dock (trang 2/3 có 'Trước' -> 6)
        for i in cho:
            e, sts = kit.el(sid, i)
            moi = nhan.get(i)
            if moi is None:
                wv, go = W.getk(e, 'WriteVar'), W.getk(e, 'GoToScreenID')
                so = _so_ho_so(wv)
                anh_em = [j for j in nhan if j != i and nhan[j][0] and (
                    (wv not in (None, '', 'None') and W.getk(kit.el(sid, j)[0], 'WriteVar') == wv and W.getk(kit.el(sid, j)[0], 'Type') == '6')
                    or (go not in (None, '', 'None', '0') and W.getk(kit.el(sid, j)[0], 'GoToScreenID') == go))]
                if so and ten_ho_so:
                    moi = ['%s %02d' % (ten_ho_so[k] or ten_ho_so[0], so) for k in range(SO_NGON)]
                elif anh_em:
                    moi = nhan[anh_em[0]]
                elif not MAC_DINH.match(W.getstr(e, 'wDescTextLen0') or ''):
                    moi = [W.getstr(e, 'wDescTextLen0')] * SO_NGON          # tiếng Anh đã có, khe khác còn mặc định
            if not moi or not moi[0]:
                thieu.append('%s:%d' % (sid, i))
                continue
            dau = {'8': ' +', '9': ' −'}.get(W.getk(e, 'SubType'), '') if W.getk(e, 'Type') == '1' else ''
            moi = [((moi[k] or moi[0])[:46] + dau).strip() for k in range(SO_NGON)]

            def ham(el, moi=moi):
                for k, t in enumerate(moi):
                    if ('\r\nwDescTextLen%d=' % k).encode() in el:
                        el = W.setstr(el, 'wDescTextLen%d' % k, t)
                return el
            kit._sua_el(sid, i, ham)
            dem += 1
        kit.flush()
    return {'mo_ta': dem, 'khong_nhan': len(thieu), 'vd_khong_nhan': thieu[:12]}
