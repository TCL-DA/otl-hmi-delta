# -*- coding: utf-8 -*-
"""AP4 đợt E của HMI OTL-30A v28 — lệnh L42 ("dựng D rồi E liền, báo một lần"); thiết kế duyệt ở L35–L37 (bao-cao/
AP4_thiet-ke-bo-sung_dot-BE.md §6: ĐNTĐ-54…57, 60…62, 64) + L42 (ô ⚠ trên dải trạng thái). Mockup E1, E2.

    python ui_g4e.py dung     # v26 -> AP3 -> A -> B -> C -> D -> E -> OTL-30A-AI-<MMDD>-v28-AP4E.dpa + bằng chứng + bộ gác
    python ui_g4e.py gac

Màn 1 "Cài đặt · Chức năng máy": màn phụ 1024 × 514 (MP-01), lưới 3×3 — làm nóng lồng · điều khiển từ PC (B2) · làm nguội sau xả $M22 /
khối lượng trên cân (W40084 ×100 -> 2 số lẻ, ĐNTĐ-60) + đèn cân (W40124) · khối lượng hút mỗi mẻ $M32 (0.0 … 30.0, ĐNTĐ-62) · hút liệu
tự động $M33 / hút liệu W40006 (B6) · tách đá W40010 · trống + quạt hút W40003 (B6). Bỏ (ĐNTĐ-55): Switch to AUTO, dải 11.1 + nút
trên dải, Auto mode, thẻ PROFILE, 3 công tắc trùng dock (làm nguội, tay đảo, buồng đốt khói) + 3 nút nhãn đôi, nút đóng $777.
$M14 sang màn 30 (ĐNTĐ-56). Hai macro cân (ĐNTĐ-61): kẹp $M32 × 10 ≤ W40084; đèn cân thấp W40084 < 2400 (24 kg = LOADER_MIN_NETW).
Bảo vệ màn hình 1 -> 30 phút (ĐNTĐ-64). Ô ⚠ (L42): đỏ + mã khi có cảnh báo nghiêm trọng chờ xác nhận ($990 ≠ 0) trên mọi màn chính —
CHỈ HIỂN THỊ (chạm mở màn Cảnh báo chờ ĐNTĐ-67: dải trạng thái cao 40 px < ô chạm 70 px của chuẩn).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
import ui_guard2 as G  # noqa: E402
import ui_macro28 as MC  # noqa: E402
import ui_g3 as G3  # noqa: E402
import ui_g4 as G4  # noqa: E402
import ui_g4b as G4B  # noqa: E402
import ui_g4c as G4C  # noqa: E402
import ui_g4d as G4D  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

L = K.L
LK = '{Link2}1@'
B2, B6 = LK + 'B2', LK + 'B6'
MAN_E = ('1', '30')
MAN_CHINH = ('2', '6', '12', '13', '23', '22')                  # màn chính có dải trạng thái (ô ⚠, L42)
COT, HANG = G4D.COT, [86 + 142 * j for j in range(3)]           # lưới 3×3 thẻ 326 × 132 (mockup E1)
LY_DO = {B2: ('Locked while a batch runs', 'Khoá khi đang có mẻ'), B6: ('Locked by controller', 'Bộ điều khiển đang khoá')}
XOA_1 = ('3', '4', '24', '32', '42', '43', '44', '18', '28', '30', '33', '34', '39', '40', '13', '14', '37')   # E-XOA-01
BC_XOA = K.HS + '/thu-nghiem/AP4/E-XOA-01_man1.json'
CO_CB = '$991'                                                   # cờ "có mã chờ xác nhận" cho ô ⚠ (bit 0)
MACRO_CO = '''#v28 AP4 dot E (L42, ALM-05h): co $991 = 1 khi co ma nghiem trong cho xac nhan ($990 khac 0) - o canh bao tren dai trang thai
IF $990 > 0
	$991 = 1
ELSE
	$991 = 0
ENDIF
'''
KEP_M32 = ['IF $M32 >= {Link2}1@W40084 (SIGNED)', '$M32 = {Link2}1@W40084 (SIGNED)', 'ENDIF']    # v26 (1:9, 1:17): so sai thang
KEP_M32_MOI = '''#v28 (DNTD-61): kep $M32 (x10 kg) <= W40084 (x100 kg) - v26 so thang x10 voi x100
$992 = $M32 * 10
IF $992 > {Link2}1@W40084 (SIGNED)
	$M32 = {Link2}1@W40084 / 10
ENDIF
'''


# ------------------------------------------------------------------ thẻ màn 1
def dong_ly_do(a, s, x, y, coil, khi):
    """Dòng dưới thẻ: icon khoá + lý do, CHỈ hiện lúc khoá (đèn đọc chính coil khoá)."""
    k = a.k
    den = a.den(s, coil)
    k.hop(s, den, (x + 12, y, x + 36, y + 24))
    k.op('set_prop', sid=s, index=den, props={'Style': 3})
    k.text(s, den, '', '')
    k.dat_anh(s, den, k.icon('khoa', 24, 'muc', 'card'), states=[khi])
    k.ghi_vai(s, den, 'icon-khoa')
    i = P.chu(k, s, (x + 40, y + 1, x + 314, y + 23), LY_DO[coil][0], LY_DO[coil][1], 'nhan', 'ink-2', 'l', mot_dong=True, hien=(coil, khi))
    k.ghi_vai(s, i, 'ly-do-khoa')


def dong_cuoi(a, s, x, y, cuoi):
    if cuoi:
        P.chu(a.k, s, (x + 12, y + 1, x + 314, y + 23), cuoi[0], cuoi[1], 'nhan', 'ink-2', 'l', mot_dong=True)


def nen_the(a, s, o, en, vi):
    x, y = COT[o % 3], HANG[o // 3]
    a.nen[s].append(P.the(a.k, s, (x, y, x + 326, y + 132)))
    P.chu(a.k, s, (x + 12, y + 4, x + 314, y + 42), en, vi, 'nhan-dam', 'ink', 'l')
    return x, y


def the_so1(a, s, o, pid, en, vi, dai, cuoi=None):
    """Thẻ ô nhập (như G4.the_so) nhưng dòng cuối là ghi chú của chức năng (màn 1 không phải màn cần quyền dịch vụ)."""
    k = a.k
    x, y = nen_the(a, s, o, en, vi)
    g = (x + 12, y + 44, x + 128, y + 100)
    idx = a.ix(s, pid)
    a.nen[s].append(P.gieng(k, s, g))
    P.o_so(k, s, idx, g, 'so-the', 'ink', 'c')
    k.ghi_vai(s, idx, 'gieng-day')
    P.chu(k, s, (x + 140, y + 46, x + 314, y + 66), 'Allowed range', 'Dải cho phép', 'nhan', 'ink-2', 'l', mot_dong=True)
    P.chu(k, s, (x + 140, y + 70, x + 314, y + 94), dai[0], dai[1], 'nut', 'ink', 'l', mot_dong=True)
    dong_cuoi(a, s, x, y + 103, cuoi)


def the_ct(a, s, o, pid, en, vi, hq, cuoi=None):
    """Thẻ công tắc (mặt chấm + Tắt / Bật như đợt A); khoá của v26 giữ, ẩn biển cấm, lý do hiện khi khoá; không khoá thì dòng cuối = ghi chú."""
    k = a.k
    x, y = nen_the(a, s, o, en, vi)
    g = (x + 12, y + 44, x + 128, y + 100)
    idx = a.ix(s, pid)
    coil = G4._khoa_an_bien_cam(a, s, idx)
    w, h = g[2] - g[0], g[3] - g[1]

    def mat(bat):
        def ve(dr, S):
            P._khung(dr, S, w, h, 'card', 'line-ctrl', 1, K.BO['nut'])
            P._cham(dr, S, 22, h / 2.0, 8, bat, mau_dac='header', mau_rong='line-ctrl', day=2)
        return ve
    k.hop(s, idx, g)
    P._nut_trong(k, s, idx)
    for st in (0, 1):
        k.dat_anh(s, idx, k.mat_anh('cong-tac-cham_%d_%dx%d' % (st, w, h), w, h, mat(st == 1), nen='card'), states=[st])
    k.text(s, idx, en='Off', vi='Tắt', state=0)
    k.text(s, idx, en='On', vi='Bật', state=1)
    for st in (0, 1):
        k.chu_kieu(s, idx, 'nut', 'ink', 'c', state=st)
    k.ghi_vai(s, idx, 'cong-tac-cham', mat='card')
    P.chu(k, s, (x + 140, y + 46, x + 314, y + 98), hq[0], hq[1], 'nhan', 'ink-2', 'l')
    if coil:
        dong_ly_do(a, s, x, y + 103, coil[0], coil[1])
    else:
        dong_cuoi(a, s, x, y + 103, cuoi)


def the_can(a, s, o):
    """Thẻ khối lượng trên cân: ô hiển thị W40084 (1:111, 2 số lẻ — ĐNTĐ-60) + đèn cân W40124 (1:115: 1 = cân thấp)."""
    k = a.k
    x, y = nen_the(a, s, o, 'Weight on scale (kg)', 'Khối lượng trên cân (kg)')
    g = (x + 12, y + 44, x + 128, y + 100)
    a.nen[s].append(P.gieng(k, s, g, khoa=True))
    so = a.ix(s, '111')
    k.op('set_prop', sid=s, index=so, props={'DotNum': 2})          # CAN-02
    P.o_so(k, s, so, g, 'so-the', 'ink', 'c')
    k.ghi_vai(s, so, 'gia-tri')
    P.chu(k, s, (x + 140, y + 46, x + 314, y + 66), 'Auto loading', 'Hút tự động', 'nhan', 'ink-2', 'l', mot_dong=True)
    den = a.ix(s, '115')
    k.hop(s, den, (x + 142, y + 75, x + 156, y + 89))
    k.op('set_prop', sid=s, index=den, props={'Style': 3})
    k.bo_anh(s, den)
    k.text(s, den, '', '')
    k.dat_anh(s, den, k.mat_anh('can_0', 14, 14, lambda dr, S_: P._cham(dr, S_, 7, 7, 6, False, mau_rong='line-ctrl', day=2), nen='card'), states=[0])
    k.dat_anh(s, den, k.mat_anh('can_1', 14, 14, lambda dr, S_: P._cham(dr, S_, 7, 7, 6, True, mau_dac='state-warn'), nen='card'), states=[1])
    for st in (0, 1):
        k.op('set_state', sid=s, index=den, state=st, props={'Twinkles': 0})                   # COL-07 (1:115)
    k.ghi_vai(s, den, 'den')
    tt = a.den(s, LK + 'W40124', ('OK (≥ 24 kg)', 'Đủ (≥ 24 kg)'), ('Low (< 24 kg)', 'Thấp (< 24 kg)'))
    P._den_chu(k, s, tt, (x + 162, y + 70, x + 314, y + 94), 'nut', 'ink', 'l')


def man_1(a):
    k, s = a.k, '1'
    G4.man_phu(a, s)
    G4.hang_tieu_de(a, s, 'Settings · Machine functions', 'Cài đặt · Chức năng máy',
                    [(None, L['ve'], 've-van-hanh', 'Operate', 'Vận hành'), ('10', (614, 8, 718, 78), 'cai-dat', 'Parameters', 'Thông số')])
    G4.the_nut(a, s, 0, '29', 'Preheat', 'Làm nóng lồng', ('Open preheat', 'Mở làm nóng lồng'), 'lua')
    the_ct(a, s, 1, '12', 'PC control', 'Điều khiển từ PC',
           ('PC/app drives gas, air,\r\ndrum when not on auto', 'PC/app cầm gas, gió,\r\ntrống khi không tự động'))
    the_so1(a, s, 2, '23', 'Cooling after drop (s)', 'Làm nguội sau xả (s)', ('0 … 900 s', '0 … 900 s'),
            ('0 = no automatic cooling', '0 = không tự làm nguội'))
    the_can(a, s, 3)
    k.op('set_prop', sid=s, index=a.ix(s, '9'), props={'MinValue': 0, 'MaxValue': 30})          # CAN-05 (ĐNTĐ-62)
    k.op('macro_write', code=KEP_M32_MOI, kind='AfterExecMacro', sid=s, index=a.ix(s, '9'))   # CAN-04 (ĐNTĐ-61)
    the_so1(a, s, 4, '9', 'Load per batch (kg)', 'Khối lượng hút mỗi mẻ (kg)', ('0.0 … 30.0 kg', '0.0 … 30.0 kg'),
            ('Capped at the scale reading', 'Không vượt số trên cân'))
    the_ct(a, s, 5, '56', 'Auto loader', 'Hút liệu tự động',
           ('Auto roast, 2+ batches:\r\nloads after DE', 'Rang tự động từ 2 mẻ:\r\nhút sau DE'),
           ('Under 24 kg the series stops', 'Cân < 24 kg thì dừng chuỗi mẻ'))
    the_ct(a, s, 6, '2', 'Loader', 'Hút liệu', ('Stops at target\r\nweight or time', 'Tự tắt khi đủ khối\r\nlượng hoặc hết giờ'))
    the_ct(a, s, 7, '8', 'Destoner', 'Tách đá', ('Runs by itself in\r\nthe cooling sequence', 'Tự chạy trong chuỗi\r\nlàm nguội'))
    the_ct(a, s, 8, '36', 'Drum + exhaust fan', 'Trống + quạt hút',
           ('Turns back on when\r\nBT or ET is over 80 °C', 'Tự bật lại khi BT\r\nhoặc ET trên 80 °C'))


def man_30(a):
    """$M14 (1:17) sang màn 30 thẻ thứ 2 (ĐNTĐ-56, E-M14): bản sao chức năng 1:17, macro kẹp $M32 sửa thang như 1:9 (ĐNTĐ-61)."""
    k, s = a.k, '30'
    i = k.op('copy_element', sid='1', index=a.ix('1', '17'), to_screen=s, x=0, y=0)['to']['index']
    k.op('macro_write', code=KEP_M32_MOI, kind='AfterExecMacro', sid=s, index=i)
    G4.the_so(a, s, 1, k.pid(s, i), 'Feeder blow time (s)', 'Thời gian thổi cấp liệu (s)', '0 … 300 s', '0 … 300 s')
    k.lop(s, a.nen[s])


# ------------------------------------------------------------------ macro nền, bảo vệ màn hình, ô ⚠
class DenCanThap:
    """ĐNTĐ-61 (L37): đèn cân thấp W40124 theo LOADER_MIN_NETW 24 kg (Config.h:274-275) — W40084 ×100 -> < 2400 (v26: < 45).
    ui_g3.dung SINH LẠI cả macro nền từ v26 (mau_macro_c5.nen) SAU móc them() -> sửa trong móc bị ghi đè (L42 lượt 1: bản E vẫn
    < 45, đèn cân không lên ở 23 kg). Vá đúng bước sinh: bọc MM.nen trong lúc dựng (không sửa ui_g3 / mau_macro_c5)."""
    def __enter__(self):
        self.goc = G3.MM.nen
        goc = self.goc

        def nen(dong):
            ra = goc(dong)
            moi = [x.replace('IF {Link2}1@W40084 < 45', 'IF {Link2}1@W40084 < 2400') for x in ra]
            if sum(1 for x, y in zip(ra, moi) if x != y) != 1:
                raise K.LoiKit('macro nền: không thấy đúng một dòng "IF {Link2}1@W40084 < 45"')
            return moi
        G3.MM.nen = nen
        return self

    def __exit__(self, *_):
        G3.MM.nen = self.goc


def bao_ve_man_hinh(k, phut=30):
    """ĐNTĐ-64 (L37): tắt màn sau 30 phút không chạm (v26: 1 phút) — khoá project SaveScrDelayTime (SCR-01)."""
    k.flush()
    a_, b_ = W._sec(k.ini, 'Application')
    app = k.ini[a_:b_]
    if W.getk(app, 'SaveScrDelayTime') != '1':
        raise K.LoiKit('SaveScrDelayTime của v26 không phải 1')
    k.ini = k.ini[:a_] + W.setk(app, 'SaveScrDelayTime', phut) + k.ini[b_:]


def o_canh_bao(a, s):
    """Ô ⚠ trên dải trạng thái (mockup 01/06): viền xám = không có; nền đỏ + mã = có cảnh báo nghiêm trọng chờ xác nhận. Đèn đọc bit 0
    của $991 (macro ALM-05h), số = $990. Chỉ hiển thị."""
    k = a.k
    hb = P.L_('huy-hieu')
    w2, h2 = hb[2] - hb[0], hb[3] - hb[1]
    r = K.BO['vien-trang-thai'] + 4

    def mat(dac):
        def ve(d, S):
            P._khung(d, S, w2, h2, 'state-fault' if dac else 'header', None if dac else 'on-header-2', 1, r)
            P._dan_icon(d, S, 'canh-bao', 24, 'trang', 12, 3)
        return ve
    den = a.den(s, CO_CB + '.0')
    k.hop(s, den, hb)
    k.op('set_prop', sid=s, index=den, props={'Style': 3})
    k.dat_anh(s, den, k.mat_anh('huy-hieu_0', w2, h2, mat(False), nen='header'), states=[0])
    k.dat_anh(s, den, k.mat_anh('huy-hieu_1', w2, h2, mat(True), nen='header'), states=[1])
    k.text(s, den, '', '')
    k.ghi_vai(s, den, 'huy-hieu')
    so = k.them_so(s, (hb[0] + 40, hb[1], hb[2], hb[3]), G4C.O_CHOT, 'nut', 'on-header', 'c', so_nguyen=3, so_le=0)
    k.ghi_vai(s, so, 'so-canh-bao')


# ------------------------------------------------------------------ 15 dòng cảnh báo mã FW-01 (L45)
def _dong(blk, so):
    i = blk.index(b'\r\nAlarmEnable%03d=' % so)
    j = blk.find(b'\r\nAlarmEnable%03d=' % (so + 1), i + 2)
    return blk[i:j if j > 0 else len(blk)].rstrip(b'\r\n')


def _so_lai(dong, cu, moi):
    return re.sub(rb'(\r\n(?:Alarm[A-Za-z]+|wMessageLen))%03d' % cu, rb'\g<1>%03d' % moi, dong)


def noi_dong_moi(k):
    """L45: nối 15 dòng cho mã firmware FW-01 (45…50, 413…421) — bản sao dòng mẫu của v26, đổi mã kích + chữ ĐÚNG bảng chủ máy duyệt
    (đọc từ mục ALM-05d của danh sách cho phép, một nguồn) — rồi dòng "CHỜ XÁC NHẬN" ($990) cho mã mới thuộc danh sách chốt (413, 414,
    417). Số dòng nối tiếp sau dòng cuối hiện có."""
    m = [x for x in json.load(open(K.HS + '/thiet-ke/cho-phep-doi-chuc-nang.json', encoding='utf-8'))['canh_bao_chot'] if x['ma'] == 'ALM-05d'][0]
    goc = W.decode(K.SRC)[1]
    ga, gb = W._sec(goc, 'Alarm')
    gblk = bytes(goc[ga:gb])
    k.flush()
    a_, b_ = W._sec(k.ini, 'Alarm')
    blk = bytes(k.ini[a_:b_])
    so = max(int(x) for x in re.findall(rb'\r\nAlarmEnable(\d{3})=', blk)) + 1
    moi, theo_ma = [], {}
    for x in m['dong_moi']:
        d = _so_lai(_dong(gblk, int(x['mau_dong'])), int(x['mau_dong']), so)
        d = W.setk(d, 'AlarmTriggerMax%03d-001' % so, x['ma'])
        d = W.setstr(d, 'wMessageLen%03d-000' % so, x['en'])
        d = W.setstr(d, 'wMessageLen%03d-001' % so, x['vi'])
        moi.append(d)
        theo_ma[x['ma']] = (so, d)
        so += 1
    for ma in [x['ma'] for x in m['dong_moi'] if x['ma'] in m['ma_chot']]:
        cu, d = theo_ma[ma]
        d = W.setk(_so_lai(d, cu, so), 'AlarmVar%03d' % so, G4C.O_CHOT)
        for lg, chen in (('000', 'AWAITING ACK'), ('001', 'CHỜ XÁC NHẬN')):
            t = W.getstr(d, 'wMessageLen%03d-%s' % (so, lg))
            ma_, _g, con = t.partition(' - ')
            d = W.setstr(d, 'wMessageLen%03d-%s' % (so, lg), '%s - %s - %s' % (ma_, chen, con))
        moi.append(d)
        so += 1
    duoi = blk[len(blk.rstrip(b'\r\n')):]
    k.ini = k.ini[:a_] + blk.rstrip(b'\r\n') + b''.join(moi) + duoi + k.ini[b_:]
    return len(m['dong_moi']), len(moi) - len(m['dong_moi'])


# ------------------------------------------------------------------ bằng chứng xoá (E-XOA-01)
def bang_chung_xoa(out):
    """Mỗi phần tử bỏ khỏi màn 1 phải còn chức năng tương đương trong bản dựng: cùng địa chỉ ghi trên màn 2 (dock / nút chế độ), cùng
    đích chuyển màn ở thanh điều hướng, hoặc bản sao trên chính màn 1 (nút nhãn đôi)."""
    A, _ = G.chup(K.SRC)
    B, _ = G.chup(out)
    thay = {}
    for p_ in XOA_1:
        va = A['el'][('1', p_)]
        hd = G._hd(va)
        loai = '%s.%s' % (G._g(va, 'Type'), G._g(va, 'SubType'))
        if loai == '11.1':
            cho = [k_ for k_, v in B['el'].items() if k_[0] == '23' and '%s.%s' % (G._g(v, 'Type'), G._g(v, 'SubType')) == '11.1']
        elif p_ == '44':                                           # tên hồ sơ $M1000: màn 2 + màn hồ sơ
            cho = [k_ for k_, v in B['el'].items() if k_[0] in ('2', '6') and G._g(v, 'ReadVar') == '$M1000']
        elif p_ == '24':                                           # Auto mode (AP3 trỏ màn 2): nút chế độ màn 2 ghi W40023
            cho = [k_ for k_, v in B['el'].items() if k_[0] == '2' and G._g(v, 'WriteVar') == LK + 'W40023']
        elif p_ == '18':                                           # nút đóng $777: thanh điều hướng màn nền đóng màn phụ 1 (NAV-02)
            cho = [k_ for k_, v in B['el'].items() if k_[0] == '2' and any('CLOSESUBSCREEN 1' in x for x in
                                                                          MC.chu(v['mac'].get('BeforeExecMacroLen') or []))]
        else:
            cho = [k_ for k_, v in B['el'].items() if G._hd(v) == hd and (k_[0] == '2' or (k_[0] == '1' and k_[1] not in XOA_1))]
        thay['1:%s' % p_] = {'loai': loai, 'chuc_nang': hd, 'thay_the': ['%s:%s' % x for x in sorted(cho)][:6]}
    dat = all(v['thay_the'] for v in thay.values()) and not any(('1', p_) in B['el'] for p_ in XOA_1)
    import hashlib
    bc = {'ma': 'E-XOA-01', 'ket_qua': 'DAT' if dat else 'LOI', 'nguon_sha256_16': A['sha'],
          'ban': '%s %s' % (os.path.basename(out), hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16]),
          'cach_do': 'ui_guard2.chup ban dung: moi phan tu bo khoi man 1 tim phan tu cung chuc nang (_hd: dia chi ghi / dich chuyen man) tren man 2 '
                     'hoac ban sao con lai tren man 1; 11.1 -> man 23; $M1000 -> man 2/6; $777 -> nut dieu huong man nen co CLOSESUBSCREEN 1',
          'so_do': thay}
    json.dump(bc, open(BC_XOA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('  bằng chứng E-XOA-01: %s (%d phần tử)' % (bc['ket_qua'], len(thay)))
    for k_, v in thay.items():
        if not v['thay_the']:
            print('   THIẾU thay thế', k_, v)
    return dat


# ------------------------------------------------------------------ chuỗi dựng
class SoMoi:
    """Bẫy cấp lại số (L41, L42): bộ ghi chọn nPartsID TRỐNG NHỎ NHẤT -> phần tử thêm sau khi đợt trước đã xoá phần tử v26 nhận lại số
    cũ (màn 30: số của khung trang trí / ô $M38 đã xoá ở đợt A) và bộ gác thấy "phần tử v26 bị đổi". Trong khối này mọi số mới lớn hơn
    MỌI nPartsID của v26 (không sửa bộ ghi)."""
    def __init__(self, A):
        self.san = 1 + max(int(p_) for (_s, p_) in A['el'])

    def __enter__(self):
        self.goc, san = W.new_part_id, self.san

        def moi(used):
            n = max(max(used, default=0) + 1, san)
            used.add(n)
            return n
        W.new_part_id = moi
        return self

    def __exit__(self, *_):
        W.new_part_id = self.goc


def dot_e(d, a):
    with SoMoi(a.A):
        _dot_e(d, a)


def _dot_e(d, a):
    k = a.k
    man_30(a)                                                      # chép 1:17 TRƯỚC khi xoá ở màn 1
    man_1(a)
    for p_ in XOA_1 + ('17',):
        k.op('delete_element', sid='1', index=a.ix('1', p_))
    bao_ve_man_hinh(k)
    n = G3.noi_cuoi_macro(k, 'ClockMacro', MACRO_CO)
    n1, n2 = noi_dong_moi(k)
    a.viec.append('L45: %d dòng cảnh báo mã FW-01 + %d dòng chờ xác nhận' % (n1, n2))
    for s in MAN_CHINH:
        o_canh_bao(a, s)
    a.viec.append('đợt E: màn 1 (lưới 3×3, bỏ %d phần tử), $M14 sang màn 30, cân 2 số lẻ, 2 macro cân, bảo vệ màn hình 30 phút, '
                  'ô ⚠ trên %d màn chính (macro cờ %d dòng)' % (len(XOA_1) + 1, len(MAN_CHINH), n))


def chuoi_e(d):
    """Hàm them() cho ui_g3.dung: A -> B -> C -> D -> E."""
    G4.dot_a(d)
    man = list(G4B.MAN_DOT['B']) + list(G4C.MAN_C) + list(G4D.MAN_D) + ['1']
    a = G4B.A4b(d, man + ['30'])
    G4.LY_DO.setdefault(B6, LY_DO[B6])
    G4C.macro_dong_mp_c(a)
    G4B.dot_b(d, a)
    G4C.dot_c(d, a)
    G4D.dot_d(d, a)
    dot_e(d, a)
    G4B.xoa_trang_tri(a, man)                                      # màn 30 đã xoá trang trí ở đợt A (dot_a)
    d.a4b = a
    d.viec += a.viec


def dung_e():
    os.makedirs(G4B.RA, exist_ok=True)
    with DenCanThap():
        o, h = G3.dung(out=G4B.out_cua('E'), them=chuoi_e, ra_json=G4B.RA + '/dung_AP4E.json')
    print('  ra %s %s' % (os.path.basename(o), h))
    G4C.bang_chung_tt(o)
    bang_chung_xoa(o)
    return o, h


def gac_e(phat_hanh=False):
    G4B.MAN_DOT.setdefault('C', G4C.MAN_C)
    G4B.MAN_DOT.setdefault('D', G4D.MAN_D)
    G4B.MAN_DOT.setdefault('E', ('1',))
    return G4B.gac('E', phat_hanh=phat_hanh)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    if lenh == 'dung':
        dung_e()
        gac_e()
    elif lenh == 'gac':
        gac_e()
