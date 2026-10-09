# -*- coding: utf-8 -*-
"""AP3 — MÀN VẬN HÀNH CHUNG (màn 2) của HMI OTL-30A v28. Lệnh L26 "làm AP3", L27 (ĐNTĐ-21…24), L29 (vòng sửa G3: ĐNTĐ-29…36).

    python ui_g3.py dung         # v26 -> OTL-30A-AI-<MMDD>-v28-AP3b.dpa + bộ gác (bản lượt 1 '-AP3.dpa' giữ làm bằng chứng G3 lượt 1)
    python ui_g3.py gac          # chạy lại bộ gác trên bản đã dựng

Dựng lại từ NGUỒN v26 mỗi lần (DG1); toạ độ lấy từ v28_layout.L (đóng băng ở G1); thành phần lấy từ ui_parts_v28 (đóng băng ở G2).
Việc của đợt M (sổ tay AP3 bước 1, 1a):
  · màn 2: áp thư viện lên CHÍNH các phần tử có chức năng của v26 (không chép), thêm phần hiển thị mới, xoá phần trang trí cũ
    (ĐNTĐ-21) và 11 phần tử có mục xoá; ánh xạ Phụ lục C.4 (mốc Nạp W40082, % thực W40065/67, tên hồ sơ $M1000 từ màn 3)
  · macro C.5: macro nền (B3, B5, B12, B13, B14 — không ghi W40001), macro nút START 2:10
  · macro đồng hồ: NỐI CUỐI khối báo mất nhịp board (ĐNTĐ-07, PH-24) — không dịch lại phần cũ
  · màn 1: nút "Auto mode" 1:24 sang màn 2 (MOD-01b), nút "Switch to AUTO" 1:3 khoá B12 (MOD-04c); xoá màn 3 (MOD-01a)
Kit lấy MẪU để tạo phần tử mới từ chính màn 2 của v26 (2:20, 2:26, 2:27, 2:36, 2:52, 2:138) -> mọi lần XOÁ làm ở CUỐI.
"""
import difflib
import hashlib
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
import ui_guard2 as G  # noqa: E402
import ui_macro28 as MC  # noqa: E402
import mau_macro_c5 as MM  # noqa: E402
import dpa_macro_compiler as mcc  # noqa: E402
import t_alarm_macro as TM  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

L, LE = K.L, P.LE
S = '2'
LK = '{Link2}1@'
B5, B10, B11, B12, B13, B14 = (LK + 'B%d' % n for n in (5, 10, 11, 12, 13, 14))
B3, B6, B15, B16, B17, B18, B19 = (LK + 'B%d' % n for n in (3, 6, 15, 16, 17, 18, 19))   # L29: coil hiển thị của macro nền (mau_macro_c5)
KHUNG_PHIM = {'KeyPadLeft': 110, 'KeyPadTop': 100, 'KeyPadRight': 620, 'KeyPadBottom': 463, 'TitleHeight': 34}   # ĐNTĐ-32, KPD-01 (đo T-L29b)
O_NHAP = ('64', '66', '108', '129', '137', '146')            # 6 ô nhập của màn 2
CHEP = {1: '$961', 4: '$964', 5: '$965', 6: '$966'}          # CUR-01: gas · RoR · ET · BT
NGUONG_NHIP = 2                                               # giây rang đứng ≥ 2 s (đồng hồ hệ thống) -> báo mất nhịp (R-SEM-07: ≤ 3 s)
GOC = os.path.dirname(HERE)                                   # 1_HMI_noVR_AI
OUT = '%s/OTL-30A-AI-%s-v28-AP3b.dpa' % (GOC, time.strftime('%m%d'))
RA = K.HS + '/thu-nghiem/AP3'

DOCK = [('37', 'lua', 'Gas\r\ncommand', 'Lệnh gas', False), ('39', 'nap-lieu', 'Charge', 'Nạp liệu', False),
        ('42', 'mo-cua-trong', 'Drum\r\ndrop', 'Mở cửa\r\ntrống', False), ('45', 'xa-khay', 'Tray\r\ndischarge', 'Mở cửa\r\nxả khay', False),
        ('149', 'quat-lam-nguoi', 'Cooling\r\nfan', 'Quạt\r\nlàm nguội', False), ('11', 'tay-dao', 'Mixer', 'Tay đảo', False),
        ('2', 'buong-dot-khoi', 'Afterburner', 'Buồng\r\nđốt khói', 'en')]
# 11 phần tử có chức năng được xoá theo danh sách cho phép (mục ở cột phải)
XOA_CN = [('40', 'DOCK-01'), ('46', 'DOCK-01'), ('7', 'DOCK-01'), ('150', 'DOCK-01b'), ('63', 'DOCK-01b'), ('43', 'DOCK-01c'), ('38', 'DOCK-01d'),
          ('79', 'DOCK-02'), ('152', 'SRC-01'), ('74', 'DNTD-11'), ('67', 'C4-M11')]
# khối nối cuối macro đồng hồ: bản T-HB2 đã thử ở AP0 (thu-nghiem/build_T.py MACRO_HB2), ngưỡng 3 s -> NGUONG_NHIP
MACRO_NHIP = '''#v28 AP3 (R-SEM-07, DNTD-07): giay rang W40069 dung yen >= %d giay theo dong ho he thong -> $970 = 1 (chi khi dang rang, da nap, chua xa)
#L32 (PH-85): ngoai luc dang rang thi KHOI DONG LAI bo dem - truoc nap giay rang dung yen o 0, khong duoc tinh vao lan dem sau nap
$980 = GETSYSTEMTIME
$974 = 0
IF {Link2}1@W40001 == 1
	IF {Link2}1@W40082 > 0
		IF {Link2}1@W40083 == 0
			$974 = 1
		ENDIF
	ENDIF
ENDIF
IF $974 == 0
	$971 = {Link2}1@W40069
	$975 = $986
	$977 = 0
ELSE
	IF {Link2}1@W40069 == $971
		$976 = $986 + 60
		$976 = $976 - $975
		IF $976 >= 60
			$976 = $976 - 60
		ENDIF
		IF $976 >= %d
			$977 = 1
		ENDIF
	ELSE
		$971 = {Link2}1@W40069
		$975 = $986
		$977 = 0
	ENDIF
ENDIF
$973 = $977
$970 = $973''' % (NGUONG_NHIP, NGUONG_NHIP)


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


# ------------------------------------------------------------------ macro
def ghi_macro_giu_byte(k, kind, goc_dong, moi_chu):
    """Ghi macro chung mới mà KHÔNG dịch lại dòng không đổi (PH-24: dịch lại dòng CALL sai một byte cờ): dòng nào chữ trùng
    bản gốc thì dùng lại nguyên bản ghi đã dịch của gốc; chỉ dòng mới mới qua trình dịch."""
    goc_chu = [x.strip() for x in MC.chu(goc_dong)]
    moi = [x.strip() for x in moi_chu]
    loi = mcc.check_structure(moi_chu)
    if loi:
        raise SystemExit('cấu trúc macro %s mới sai: %s' % (kind, loi))
    dong, giu = [], 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, goc_chu, moi, autojunk=False).get_opcodes():
        if tag == 'equal':
            dong += goc_dong[i1:i2]
            giu += i2 - i1
        else:
            dong += [mcc.compile_line(s) for s in moi_chu[j1:j2]]
    k.flush()
    a, b, key = TM._macro_span(k.ini, None, None, kind, None)
    body = mcc.build(dong)
    k.ini = k.ini[:a] + ('%s=%d\r\n' % (key, len(body))).encode() + body + k.ini[b:]
    return giu, len(dong) - giu


def noi_cuoi_macro(k, kind, khoi_chu):
    """Nối khối mới vào CUỐI macro chung, giữ nguyên từng byte thân cũ (ĐNTĐ-07, PH-24)."""
    src = khoi_chu.strip('\n').split('\n')
    loi = mcc.check_structure(src)
    if loi:
        raise SystemExit('cấu trúc khối nối cuối sai: %s' % loi)
    k.flush()
    a, b, key = TM._macro_span(k.ini, None, None, kind, None)
    cu = k.ini[a:b]
    than = cu[cu.index(b'\r\n') + 2:] + mcc.build([mcc.compile_line(s) for s in src])[len(mcc.HDR):]
    k.ini = k.ini[:a] + ('%s=%d\r\n' % (key, len(than))).encode() + than + k.ini[b:]
    return len(src)


# ------------------------------------------------------------------ tiện ích dựng
class Dung:
    def __init__(self):
        self.k = K.Kit28()
        self.A = G.chup(K.SRC)[0]
        self.nen = []                                         # nPartsID của thẻ / giếng: xếp xuống đáy ở cuối
        self.viec = []                                        # nhật ký dựng (in ra + ghi JSON)
        self.khe_nguon, self.canh_bao = {}, []                # số đo bố cục cần báo cáo

    def ix(self, pid):
        return self.k.idx(S, str(pid))

    def log(self, s):
        self.viec.append(s)

    def den(self, dia_chi, chu0=('', ''), chu1=('', '')):
        return self.k.them_den(S, dia_chi, chu0, chu1)

    def so(self, dia_chi, vai='nhan', **kw):
        return self.k.them_so(S, (0, 0, 40, 20), dia_chi, vai, **kw)

    def hien(self, idx, bit, khi):
        """Phần tử (mới hoặc có mục cho phép) chỉ hiện khi bit = khi. Đo AP2: VisibleCondition 1 -> hiện khi bit = 0; 0 -> khi bit = 1."""
        self.k.op('set_prop', sid=S, index=idx, props={'VisibleLink': 1, 'VisibleVar': bit, 'VisibleCondition': 0 if khi else 1})

    def chu_cu(self, pid, hop, en, vi, vai='nhan', mau_='ink', can='l', hep=False, nen='card'):
        """Dùng lại MỘT chữ tĩnh của v26 đang mang ẩn/hiện theo coil (2:118, 2:138, 2:143, 2:145 — không xoá được): đặt hộp, chữ,
        font, làm mượt như chữ mới của Kit; giữ nguyên khoá ẩn/hiện."""
        k, i = self.k, self.ix(pid)
        x0, y0, x1, y1 = [int(round(v)) for v in hop]
        ngang = K.CAN.get(can, can) & 7
        dx = {4: -1}.get(ngang, 0)                            # chữ vẽ lúc chạy căn phải: sát mép (như Kit.them_chu)
        for t_, hp in ((en, bool(hep)), (vi, hep is True)):
            if K.rong_chu(t_, K.VAI[vai][0], K.VAI[vai][1], hp, 'chay', True) > x1 - x0:
                raise K.LoiKit('chữ %r không vừa hộp %d px (dùng lại 2:%s)' % (t_, x1 - x0, pid))
        k.op('set_prop', sid=S, index=i, props={'Style': 32768})
        k.hop(S, i, (x0 + dx, y0, x1 + dx, y1))
        k.text(S, i, en=en, vi=vi)
        k.chu_kieu_tinh(S, i, vai, mau_, can, hep)
        k.chu_muot(S, i, nen)
        k.ghi_vai(S, i, None, dong=[1, 1], hop=[x0, y0, x1, y1])
        return i

    def moc(self, hop, en, vi, gia_tri_idx=None, den_idx=None, hep=False):
        """Ô mốc như ui_parts_v28.o_moc (đèn chấm 0 vòng rỗng / 1 chấm xanh, nhãn 16 đậm, giá trị 16 đậm) nhưng nhãn nhận chữ hẹp:
        STYLEGUIDE §3 — chữ không vừa ô thì Arial Narrow cho chuỗi Latin-1 ('Charge' đậm 56 px > ô nhãn 49 px)."""
        k = self.k
        x0, y0, x1, y1 = hop
        if den_idx is not None:
            p0 = k.mat_anh('moc_0', 14, 14, lambda d, S_: P._cham(d, S_, 7, 7, 5, False, mau_rong='muted', day=1.5), nen='card')
            p1 = k.mat_anh('moc_1', 14, 14, lambda d, S_: P._cham(d, S_, 7, 7, 5, True), nen='card')
            k.hop(S, den_idx, (x0 + 4, y0 + 7, x0 + 18, y0 + 21))
            k.op('set_prop', sid=S, index=den_idx, props={'Style': 3})
            k.dat_anh(S, den_idx, p0, states=[0])
            k.dat_anh(S, den_idx, p1, states=[1])
            k.text(S, den_idx, en='', vi='')
        xn = x0 + 19 if den_idx is not None else x0 + 6       # không có chấm (mốc không có cờ riêng) thì nhãn sát lề trái ô
        P.chu(k, S, (xn, y0 + 4, x1, y0 + 24), en, vi, 'nhan-dam', 'ink', 'l', mot_dong=True, hep=hep)
        if gia_tri_idx is not None:
            P.o_so(k, S, gia_tri_idx, (x0 + 6, y0 + 25, x1 - 4, y0 + 45), 'nhan-dam', 'ink', 'l')

    def gio(self, x0, y0, phut_pid, giay_pid, mau_='ink-2'):
        """Giờ mm:ss từ HAI ô số của v26 (phút, giây — đều 2 chữ số, có số 0 đầu) + dấ ':' mới. Trả mép phải."""
        k = self.k
        w2 = int(math.ceil(K.rong_chu('00', 16, 0, 0, 'chay', True))) + 2
        P.o_so(k, S, self.ix(phut_pid), (x0, y0, x0 + w2, y0 + 20), 'nhan', mau_, 'r')
        P.chu(k, S, (x0 + w2 + 1, y0, x0 + w2 + 7, y0 + 20), ':', ':', 'nhan', mau_, 'c', mot_dong=True)
        P.o_so(k, S, self.ix(giay_pid), (x0 + w2 + 8, y0, x0 + 2 * w2 + 8, y0 + 20), 'nhan', mau_, 'l')
        return x0 + 2 * w2 + 8


# ------------------------------------------------------------------ các khối của màn 2
def hang_moc(d):
    k, ix = d.k, d.ix
    d.nen.append(P.the(k, S, L['hang-moc']))
    # ---- ô hồ sơ: dòng 1 = "Hồ sơ" + số ô (rang thường, B5 = 0) HOẶC tên hồ sơ $M1000 (tự động, B5 = 1) — HS-01, ĐNTĐ-22c
    h = L['moc.ho-so']
    wl = int(math.ceil(max(k.rong(t, 16, 1, True) for t in ('Profile', 'Hồ sơ')))) + 1
    P.chu(k, S, (h[0] + LE, h[1] + 3, h[0] + LE + wl, h[1] + 23), 'Profile', 'Hồ sơ', 'nhan-dam', 'ink', 'l', mot_dong=True, hien=(B5, 0))
    P.o_so(k, S, ix(32), (h[0] + LE + wl + 4, h[1] + 3, h[2] - LE, h[1] + 23), 'nhan-dam', 'ink', 'l')
    d.hien(ix(32), B5, 0)                                     # HS-01
    ten = k.op('copy_element', sid='3', index=k.idx('3', '90'), to_screen=S, x=h[0] + LE, y=h[1] + 3)['to']['index']
    P.o_so(k, S, ten, (h[0] + LE, h[1] + 3, h[2] - LE, h[1] + 23), 'nhan-dam', 'ink', 'l')
    d.hien(ten, B5, 1)
    d.ten_ho_so = k.pid(S, ten)
    # ---- ĐNTĐ-33 (a), PH-77: hồ sơ không hợp lệ giữa mẻ tự động (B17) -> che tên bằng "Hồ sơ lỗi" (chữ mặt đặc, đỏ lỗi — D1)
    ploi = P.chu(k, S, (h[0] + LE, h[1] + 3, h[2] - LE, h[1] + 20), *K.nhan('Profile invalid', 'Hồ sơ lỗi'), 'nhan-dam', 'state-fault', 'l',
                 mot_dong=True, hien=(B17, 1), mat='card', hep='en')
    k.ghi_vai(S, ploi, 'ho-so-loi')
    # ---- đồng hồ mẻ 32 đậm: phút 2:17 ':' giây 2:16
    P.o_so(k, S, ix(17), (h[0] + LE, h[1] + 20, h[0] + 52, h[1] + 52), 'so-the', 'ink', 'r')
    P.chu(k, S, (h[0] + 52, h[1] + 20, h[0] + 62, h[1] + 52), ':', ':', 'so-the', 'ink', 'c')
    P.o_so(k, S, ix(16), (h[0] + 62, h[1] + 20, h[0] + 106, h[1] + 52), 'so-the', 'ink', 'l')
    # ---- dòng 3: chế độ (đèn đọc W40023). Mockup 02 ghi "Mẻ 1/3" — firmware chưa gửi số mẻ đang chạy (xem báo cáo G3)
    cd = d.den(LK + 'W40023', ('Manual', 'Rang thường'), ('Auto', 'Tự động'))
    P._den_chu(k, S, cd, (h[0] + LE, h[1] + 50, h[2] - LE, h[1] + 68), 'nhan', 'ink-2', 'l')
    # ---- Nạp: nhiệt nạp thực W40082 (từ màn 3 — C.4) + "Cài" $M23
    m = L['moc.nap']
    d.moc(m, 'Charge', 'Nạp', d.so(LK + 'W40082', 'nhan-dam', so_nguyen=3, so_le=1), d.den(LK + 'W40094'), hep='en')
    wc = int(math.ceil(max(k.rong(t, 16, 0, True) for t in ('Set', 'Cài')))) + 1
    P.chu(k, S, (m[0] + 6, m[1] + 46, m[0] + 6 + wc, m[1] + 66), 'Set', 'Cài', 'nhan', 'ink-2', 'l', mot_dong=True)
    P.o_so(k, S, d.so('$M23', 'nhan', so_nguyen=3, so_le=0, he_so='0.1'), (m[0] + 6 + wc + 4, m[1] + 46, m[2] - 4, m[1] + 66), 'nhan', 'ink-2', 'l')
    # ---- TP: nhiệt 2:33, giờ 2:51 : 2:54. Chấm "đã qua TP" = coil B18 (W40070 ≠ 0) của macro nền — ĐNTĐ-33 (c)
    m = L['moc.tp']
    d.moc(m, 'TP', 'TP', ix(33), d.den(B18))
    d.gio(m[0] + 6, m[1] + 46, '51', '54')
    # ---- DE, FCs: giếng ngưỡng chạm được ($M20, $M21) + nhãn + "‹ Ngưỡng" + giờ
    for ten_, gieng_pid, den_dc, phut, giay in (('de', '64', 'W40095', '88', '90'), ('fcs', '66', 'W40096', '95', '96')):
        g, c = L['moc.%s.gieng' % ten_], L['moc.' + ten_]
        d.nen += P.gieng_nguong(k, S, ix(gieng_pid), g)
        x0 = g[2] + 2
        nh = 'DE °C' if ten_ == 'de' else 'FCs °C'
        d.moc((x0, c[1], c[2], c[3]), nh, nh, None, d.den(LK + den_dc))
        P.chu(k, S, (x0 + 3, c[1] + 25, c[2] - 2, c[1] + 45), *K.nhan('‹ Threshold', '‹ Ngưỡng'), 'nhan', 'ink-2', 'l', mot_dong=True, hep='en')
        d.gio(x0 + 6, c[1] + 46, phut, giay)
    # ---- DEV: % 2:97 + giờ 2:85 : 2:91 (pha phát triển bắt đầu ở FCs -> cùng cờ W40096)
    m = L['moc.dev']
    d.moc(m, 'DEV', 'DEV', None, d.den(LK + 'W40096'))
    wn = int(math.ceil(K.rong_chu('99.9', 16, 1, 0, 'chay', True))) + 2
    P.o_so(k, S, ix(97), (m[0] + 6, m[1] + 25, m[0] + 6 + wn, m[1] + 45), 'nhan-dam', 'ink', 'r')
    P.chu(k, S, (m[0] + 6 + wn + 3, m[1] + 25, m[2] - 2, m[1] + 45), '%', '%', 'nhan', 'ink-2', 'l', mot_dong=True)
    d.gio(m[0] + 6, m[1] + 46, '85', '91')
    # ---- Xả: nhiệt xả 2:101. Chấm "đã xả" = coil B19 (W40083 ≠ 0) — ĐNTĐ-33 (c)
    d.moc(L['moc.xa'], 'Drop', 'Xả', ix(101), d.den(B19))
    for kk in ('moc.nap', 'moc.tp', 'moc.de', 'moc.fcs', 'moc.dev', 'moc.xa'):
        P.net(k, S, (L[kk][0], 14, L[kk][0] + 1, 72), 'line-card')
    P.thanh_tien_trinh(k, S, [d.den(LK + 'W40094'), d.den(LK + 'W40095'), d.den(LK + 'W40096')],
                       [(L['moc.nap'][0] + 1, L['moc.de'][2] - 1), (L['moc.fcs'][0] + 1, L['moc.fcs'][2] - 1), (L['moc.dev'][0] + 1, L['moc.xa'][2] - 1)])


def do_thi(d):
    k = d.k
    d.nen += P.do_thi(k, S, d.ix(77), L['do-thi'], CHEP)      # CUR-01
    muc = [('BT', 'BT', 'ch-bt', 3), ('ET', 'ET', 'ch-et', 3), ('RoR', 'RoR', 'ch-ror', 1), ('Gas %', 'Gas %', 'ch-gas', 1.5)]
    x1 = L['do-thi.vung-ve'][2]
    rong = sum(26 + int(math.ceil(max(k.rong(m_[0], 16, 0, True), k.rong(m_[1], 16, 0, True)))) + 2 for m_ in muc) + 16 * (len(muc) - 1)
    P.chu_giai(k, S, x1 - 10 - rong, L['do-thi.dai-con-tro'][3] + 6, muc)
    d.nen += P.the_con_tro(k, S, L['con-tro'], [d.so(a, 'nhan-dam', so_nguyen=3, so_le=1 if a != '$961' else 0, co_dau=(a == '$964'),
                                                     he_so='0.1' if a == '$964' else None) for a in ('$966', '$965', '$964', '$961')],
                           **(dict(le=6, khe_toi_thieu=4, vai_nhan='nhan', g1=1) if K.FONT_UI != 'Arial' else {}))
    # (09/10 chủ máy chọn bỏ cặp Gas khi Noto — làm ở bước cuối ui_zoom.Z11 để không lệch nPartsID các đợt sau)
    # 08/10: số đậm Noto đo rộng hơn PIL (thi_nghiem_noto_ngat) -> ô số rộng ra; khe nhãn–số 2 -> 1 px (chữ thường Noto lúc chạy
    # hẹp hơn PIL ~10 % nên khe thật ≈ 3 px), lề thẻ giữ 6 (ĐNTĐ-73)
    # Noto Sans (08/10): 4 cặp cỡ 16 cần ~260 px trong thẻ 284 px -> nhãn chữ thường xám (số đậm đen tách bằng độ đậm + màu),
    # lề 6, khe ≥ 4 — thẻ chỉ hiển thị, không chạm (ngoại lệ ghi ở ui_guard2.NGOAI_LE)


def cot_phai(d):
    k, ix = d.k, d.ix
    d.nen += P.dai_trang_thai(k, S, d.den(LK + 'W40023'))    # huy hiệu cảnh báo: làm ở AP4 cùng R-ALM-05 (chưa có nguồn số liệu)
    d.nen += P.the_pv(k, S, L['bt'], ix(22), ix(76), 'ch-bt', 'BT °C', 'BT °C')
    d.nen += P.the_pv(k, S, L['et'], ix(26), ix(68), 'ch-et', 'ET °C', 'ET °C')
    # ---- gas: khoá B13 (MOD-06a hai nút ±, MOD-06c ô cài ẩn biển cấm)
    for p_ in ('127', '126'):
        k.khoa(S, ix(p_), B13)
    k.khoa(S, ix(108), B13, xem=0)
    d.nen += P.bo_cong_tru(k, S, 'gas', ix(127), ix(108), ix(126), ('Gas', 'Gas'),
                           thuc=(d.so(LK + 'W40067', 'nhan', so_nguyen=3, so_le=0, he_so='0.1'), '100', ('%', '%')),
                           nguon=(d.den(LK + 'W40015'), B13, None), khoa=True)
    bo_gio(d)
    # ---- trống: tốc độ thực 2:19 hiện SỐ NGUYÊN rpm (TRONG-01, ĐNTĐ-22b)
    k.op('set_prop', sid=S, index=ix(19), props={'DotNum': 0, 'GainValue': '0.0098'})
    d.nen += P.bo_cong_tru(k, S, 'trong', ix(134), ix(129), ix(133), ('Drum', 'Trống'), thuc=(ix(19), '88', ('rpm', 'rpm'), False, 8))
    nguon_ho_so(d, L['trong']['o'], ('Drum', 'Trống'), ten='trong')
    # ---- nút chế độ: khoá B12, ẩn biển cấm Delta, icon khoá (MOD-04a, ĐNTĐ-16)
    k.khoa(S, ix(5), B12, xem=0)
    P.nut_che_do(k, S, ix(5), L['che-do'], d.den(LK + 'W40023', ('Manual', 'Rang thường'), ('Auto', 'Tự động')),
                 d.den(B12, chu1=K.nhan('Batch running', 'Đang có mẻ')), khoa_idx=d.den(B12))
    # ---- START / STOP: chữ theo W40001 (trạng thái thật của firmware — NGU-NGHIA 1.5), khoá chiều bật B3 của v26 giữ nguyên
    k.khoa(S, ix(10), B3, muc=0, xem=0)                       # MOD-07c (ĐNTĐ-29): giữ khoá B3 của v26, ẩn biển cấm Delta (PH-71)
    hq = d.den('$M37', K.nhan('Gas stays ON', 'Gas KHÔNG tắt'), K.nhan('Gas will shut off', 'Gas sẽ tắt'))     # hậu quả theo $M37 (auto-off) — ĐNTĐ-27
    P.nut_start(k, S, ix(10), L['start'], d.den(LK + 'W40001', ('Start batch', 'Bắt đầu mẻ'), ('Stop program', 'Dừng chương trình')), hq)
    s = L['start']
    w, h = s[2] - s[0], s[3] - s[1]
    # dòng hậu quả chỉ có nghĩa khi đang có mẻ. Đèn 2.x của v26 không có khoá ẩn/hiện theo địa chỉ -> che bằng MỘT chữ tĩnh mặt
    # đặc màu thẻ chỉ hiện khi B12 = 0 (cách ui_parts_v28.bo_cong_tru che đèn nguồn gas); chạm xuyên qua lớp che: đo ở bước HMIApp
    eh = k.el(S, hq)[0]
    hx, hy = int(W.getk(eh, 'X')), int(W.getk(eh, 'Y'))
    # L29: lớp che kéo sang trái tới s[0] + 6 (đối xứng quanh tâm nút) — dòng lý do khoá START dùng chung hộp này (ĐNTĐ-29)
    hop_che = (s[0] + 6, hy, s[2] - 4, hy + int(W.getk(eh, 'Height')))
    che = P.chu(k, S, hop_che, '', '', 'nhan', 'ink', 'l', hien=(B12, 0), mat='card')
    k.ghi_vai(S, che, 'che-hau-qua')
    d.hop_che_hau_qua = list(hop_che)
    # mặt nút KHÔNG đổi theo W40151 (công tắc HMI có thể lệch W40001 — PH-22): hai State cùng mặt; chấm "đang chạy" là đèn đọc B12
    k.dat_anh(S, ix(10), k.mat_anh('start_0_%dx%d' % (w, h), w, h, lambda dr, S_: P._khung(dr, S_, w, h, 'card', 'ink', 2, P.BO['nut'])), states=[1])
    whq = max(K.LY.rong(t, 16) for t in ('Gas will shut off', 'Gas sẽ tắt'))
    xc = int(round(s[0] + w / 2.0 - whq / 2.0 - 12))
    cham = d.den(B12)
    k.hop(S, cham, (xc - 7, s[1] + 49, xc + 7, s[1] + 63))
    k.op('set_prop', sid=S, index=cham, props={'Style': 3})
    k.text(S, cham, '', '')
    k.dat_anh(S, cham, k.mat_anh('cham_chay', 14, 14, lambda dr, S_: P._cham(dr, S_, 7, 7, 6, True), nen='card'), states=[1])
    k.ghi_vai(S, cham, 'cham-dang-chay')
    # ---- ĐNTĐ-29 (L29): START bị khoá (B3) -> icon khoá 24 px ở giữa nút (đèn đọc B3, như nút chế độ ĐNTĐ-16) + lý do ở dòng hậu quả
    # (đang trống khi rảnh): "Chưa nạp hồ sơ" khi B15, "Cửa xả đang mở" khi B16 (B3 = B15 hoặc B16 — mau_macro_c5.KHOI_B15_B19)
    ik = d.den(B3)
    xk = s[0] + (w - 24) // 2
    k.hop(S, ik, (xk, s[1] + 22, xk + 24, s[1] + 46))
    k.text(S, ik, '', '')
    k.dat_anh(S, ik, k.icon('khoa', 24, 'muc', 'card'), states=[1])
    k.ghi_vai(S, ik, 'icon-khoa')
    d.ly_do_start = []
    for coil, en, vi in ((B15, 'No profile loaded', 'Chưa nạp hồ sơ'), (B16, 'Drop door open', 'Cửa xả đang mở')):
        i = P.chu(k, S, hop_che, en, vi, 'nhan', 'ink-2', 'c', mot_dong=True, hien=(coil, 1), mat='card')
        k.ghi_vai(S, i, 'ly-do-khoa')
        d.ly_do_start.append(k.pid(S, i))


def nguon_ho_so(d, o, nhan, hep=False, ten='', hep_nhan_vi=False):
    """Chữ nguồn "Hồ sơ" / "Profile" ở góc phải dòng nhãn của bộ ± gió, trống, áp hút: chỉ hiện khi B14 = 1 (ĐNTĐ-23).
    Hộp vừa chữ dài nhất, căn phải. Ghi khe tới nhãn của TỪNG ngôn ngữ (STYLEGUIDE K5: ≥ 6 px) — dưới 6 thì ghi cảnh báo để báo
    cáo, không tự đổi nhãn đã duyệt."""
    k = d.k
    if K.FONT_UI != 'Arial':
        # Chủ máy 08/10 (ĐNTĐ-74): Noto đậm 'Vacuum' + 'Profile' không vừa giếng 116 px (đè 18 px) -> ICON hồ sơ 24 px góc phải
        # (cùng icon nút 'Hồ sơ' của thanh dưới), đèn đọc B14: trạng thái 1 = icon, 0 = trống. Khe tới nhãn dài nhất tính lại.
        x1 = o[2] - LE
        w_nh = max(K.rong_chu(t, 16, 1, 0, 'chay', True) for t in nhan)
        khe = round((x1 - 24) - (o[0] + LE + w_nh), 1)
        d.khe_nguon[ten or nhan[0]] = {'en': khe, 'vi': khe}
        if khe < 6:
            d.canh_bao.append('icon nguồn hồ sơ cách nhãn "%s" / "%s" %.1f px (< 6, STYLEGUIDE K5)' % (nhan[0], nhan[1], khe))
        ic = d.den(B14)
        k.hop(S, ic, (x1 - 24, o[1] + 1, x1, o[1] + 25))
        k.op('set_prop', sid=S, index=ic, props={'Style': 3})
        k.text(S, ic, '', '')
        k.dat_anh(S, ic, k.icon('ho-so', 24, 'muc', 'well'), states=[1])
        k.ghi_vai(S, ic, 'icon-nguon-ho-so', mat='well')
        return ic
    hep_en = bool(hep)
    w_ng = (K.rong_chu('Profile', 16, 0, hep_en, 'chay', True), K.rong_chu('Hồ sơ', 16, 0, 0, 'chay', True))
    w_nh = (K.rong_chu(nhan[0], 16, 1, hep_en, 'chay', True), K.rong_chu(nhan[1], 16, 1, 1 if hep_nhan_vi else 0, 'chay', True))   # ĐNTĐ-35
    x1 = o[2] - LE - 1
    x0 = x1 - int(math.ceil(max(w_ng))) - 2
    khe = [round((x1 - w_ng[n_]) - (o[0] + LE + w_nh[n_]), 1) for n_ in (0, 1)]
    d.khe_nguon[ten or nhan[0]] = {'en': khe[0], 'vi': khe[1]}
    if min(khe) < 6:
        d.canh_bao.append('chữ nguồn "%s" / "%s" cách nhãn "%s" / "%s" %.1f / %.1f px (< 6, STYLEGUIDE K5)' % ('Profile', 'Hồ sơ', nhan[0], nhan[1], khe[0], khe[1]))
    return P.chu(k, S, (x0, o[1] + 3, x1, o[1] + 23), 'Profile', 'Hồ sơ', 'nhan', 'ink-2', 'r', mot_dong=True, hien=(B14, 1), hep='en' if hep else False)


def bo_gio(d):
    """Chỗ 'gió' của bảng L mang HAI nhóm thay nhau hiện như v26: gió % ($M35 — hiện khi B10 = 0) và áp hút Pa ($M48 — hiện khi
    B11 = 0; ĐNTĐ-24). Giếng, nhãn 'Thực' dùng chung; nhãn, đơn vị, số thực của từng nhóm mang đúng điều kiện ẩn/hiện của nhóm."""
    k, ix = d.k, d.ix
    b = L['gio']
    o = b['o']
    for tru, cong in (('142', '141'), ('144', '147')):
        P.nut_cong_tru(k, S, ix(tru), b['tru'], 'tru')
        P.nut_cong_tru(k, S, ix(cong), b['cong'], 'cong')
    d.nen.append(P.gieng(k, S, o))
    for o_pid in ('137', '146'):
        P.o_so(k, S, ix(o_pid), o, 'so-the', 'ink', 'c')
    wg = int(math.ceil(max(k.rong(t, 16, 1, True) for t in ('Air', 'Gió')))) + 1
    # ĐNTĐ-35 (L29): "Áp hút" chỉ có ký tự Latin-1 -> Arial Narrow đậm như "Vacuum" (STYLEGUIDE §3) để chữ nguồn "Hồ sơ" cách ≥ 6 px (K5)
    wa = int(math.ceil(max(K.rong_chu('Vacuum', 16, 1, 1, 'chay', True), K.rong_chu('Áp hút', 16, 1, 1, 'chay', True)))) + 1
    d.chu_cu('143', (o[0] + LE, o[1] + 3, o[0] + LE + wg, o[1] + 23), 'Air', 'Gió', 'nhan-dam', 'ink', 'l', nen='well')
    d.chu_cu('145', (o[0] + LE, o[1] + 3, o[0] + LE + wa, o[1] + 23), 'Vacuum', 'Áp hút', 'nhan-dam', 'ink', 'l', hep=True, nen='well')
    d.chu_cu('138', (o[2] - 28, o[1] + 26, o[2] - LE, o[1] + 46), '%', '%', 'nhan', 'ink-2', 'l', nen='well')
    d.chu_cu('118', (o[2] - 28, o[1] + 26, o[2] - LE, o[1] + 46), 'Pa', 'Pa', 'nhan', 'ink-2', 'l', hep=True, nen='well')   # 'Pa' thường 21 px > ô 20 px
    nguon_ho_so(d, o, ('Vacuum', 'Áp hút'), hep='en', ten='gio / ap hut', hep_nhan_vi=True)   # một chữ cho cả hai nhóm (xét theo nhãn dài hơn)
    # ---- dòng "Thực": nhãn chung + (số gió W40065 %, B10) / (số áp hút 2:110 Pa, B11 — VAC-01)
    gio_thuc = d.so(LK + 'W40065', 'nhan', so_nguyen=3, so_le=0, he_so='0.1')
    d.hien(gio_thuc, B10, 0)
    d.hien(ix(110), B11, 0)                                   # VAC-01 (ĐNTĐ-22a)
    y0, y1 = o[1] + 49, o[1] + 68
    nhan = K.nhan('Actual', 'Thực')
    cap = [(gio_thuc, '100', ('%', '%'), False, (B10, 0)), (ix(110), '-250', ('Pa', 'Pa'), True, (B11, 0))]
    wl = max(k.rong(t, 16, 0) for t in nhan)
    wn = max(K.rong_chu(m_, 16, 0, hp, 'chay', True) for _i, m_, _dv, hp, _h in cap)
    wu = max(k.rong(t, 16, 0) for _i, _m, dv, _hp, _h in cap for t in dv)
    khe = 4
    le = (o[2] - o[0] - (wl + khe + wn + khe + wu)) / 2.0
    if le < 6 - 0.5:
        raise K.LoiKit('dòng Thực của ô gió / áp hút: lề %.1f px < 6' % le)
    d.le_gio = le
    xl = int(round(o[0] + le + wl))
    P.chu(k, S, (o[0] + 2, y0, xl, y1), nhan[0], nhan[1], 'nhan', 'ink-2', 'r', mot_dong=True)
    xn = int(round(xl + khe + wn))
    for so_idx, _m, dv, hp, hien in cap:
        P.o_so(k, S, so_idx, (xl + khe - 2, y0, xn + 1, y1), 'nhan', 'ink-2', 'r', hep=hp)
        xu = xn + khe
        P.chu(k, S, (xu, y0, min(o[2] - 2, xu + int(math.ceil(max(k.rong(t, 16, 0, True) for t in dv))) + 1), y1), dv[0], dv[1], 'nhan', 'ink-2', 'l',
              mot_dong=True, hien=hien)


def thanh_duoi(d):
    k, ix = d.k, d.ix
    canh_bao = k.op('copy_element', sid=S, index=ix(87), to_screen=S, props={'GoToScreenID': 23})['to']['index']      # NAV-01
    d.pid_canh_bao = k.pid(S, canh_bao)
    dock = [(ix(p_), ic, en, vi, hep) for p_, ic, en, vi, hep in DOCK]
    d.nen += P.thanh_duoi(k, S, [(ix(75), 'cai-dat', 'Settings', 'Cài đặt'), (ix(87), 'ho-so', 'Profiles', 'Hồ sơ'),
                                 (canh_bao, 'canh-bao', 'Alarms', 'Cảnh báo')], dock)
    # ---- đèn tín hiệu lửa 2:36 (W40060 — phản hồi thật, R-SEM-02): ô icon của "Lệnh gas"; có lửa = icon trắng trên nền xanh
    g = L['dock'][0]
    lua = ix(36)
    k.hop(S, lua, (g[0] + 8, g[1] + 5, g[0] + 32, g[1] + 29))
    k.op('set_prop', sid=S, index=lua, props={'Style': 3})
    k.op('set_state', sid=S, index=lua, props={'Twinkles': 0})   # COL-07
    k.bo_anh(S, lua)
    k.text(S, lua, '', '')
    k.dat_anh(S, lua, k.icon('lua', 24, 'trang', 'state-run'), states=[1])
    k.ghi_vai(S, lua, 'den-co-lua')
    khoa_b6(d)


def khoa_b6(d):
    """ĐNTĐ-30 + ĐNTĐ-34 (L29): Quạt làm nguội 2:149 và Tay đảo 2:11 giữ khoá B6 của v26 (firmware ghi) nhưng ẩn biển cấm Delta
    (DOCK-03). Khi B6 = 1: một dải chung che phần nhãn của hai ô (đèn đọc B6, trạng thái 1 = ảnh dải trắng viền line-ctrl, hai góc
    dưới bo như ô lệnh) + chữ "Bộ điều khiển đang khoá" / "Locked by controller" chỉ hiện khi B6 = 1. Dưới dock chỉ còn 8 px."""
    k, ix = d.k, d.ix
    for p_ in ('149', '11'):
        k.khoa(S, ix(p_), B6, muc=0, xem=0)
    g4, g5 = L['dock'][4], L['dock'][5]
    x0, y0, x1, y1 = g4[0], g4[1] + 30, g5[2], g4[3]          # +30: sát dưới hộp icon 24 px (+5…+29) — soi ảnh lượt 2: +26 cắt đáy icon
    w, h = x1 - x0, y1 - y0

    def ve(dr, S_):
        o = S_ / 2.0
        dr.rounded_rectangle([o, o, w * S_ - o - 1, h * S_ - o - 1], radius=K.BO['nut'] * S_, fill=K.mau('card'), outline=K.mau('line-ctrl'),
                             width=S_, corners=(False, False, True, True))
    dai = d.den(B6)
    k.hop(S, dai, (x0, y0, x1, y1))
    k.op('set_prop', sid=S, index=dai, props={'Style': 3})
    k.text(S, dai, '', '')
    k.dat_anh(S, dai, k.mat_anh('khoa-b6_%dx%d' % (w, h), w, h, ve, nen='page'), states=[1])
    k.ghi_vai(S, dai, 'khoa-b6', mat_st={'1': 'card'})
    i = P.chu(k, S, (x0 + 4, y0 + 1, x1 - 4, y1 - 1), 'Locked by controller', 'Bộ điều khiển đang khoá', 'nhan', 'ink-2', 'c', nen='card',
              hien=(B6, 1), rong_dong=110 if K.FONT_UI == 'Arial' else None)   # Noto: 2 dòng cần 44 px > dải 38 -> một dòng
    k.ghi_vai(S, i, 'ly-do-khoa', mat='card')                 # chỉ hiện khi B6 = 1, lúc đó nằm trọn trên dải trắng (State 1 của đèn dải)
    d.ly_do_b6 = [k.pid(S, dai), k.pid(S, i)]


def mat_ket_noi(d):
    """Lớp 'MẤT KẾT NỐI BOARD' (R-SEM-07): che hàng số BT / ET — hai số đo chính không còn hiệu lực. Hiện khi $970 bit 0 = 1."""
    b, e = L['bt'], L['et']
    return P.lop_mat_ket_noi(d.k, S, (b[0] + 4, b[1] + 21, e[2] - 4, b[1] + 65), '$970.0')


def dung(out=OUT, them=None, ra_json=None):
    """them(d): việc của gói sau (AP4 — ui_g4.py) chạy cộng dồn TRÊN CÙNG chuỗi, ngay trước bước xoá (Kit còn lấy mẫu từ màn 2, 3).
    them=None -> đúng bản AP3 (mã băm không đổi)."""
    d = Dung()
    k, A = d.k, d.A
    k.bat_muot_project()                                      # TXT-02
    # ---- màn 1: đường vào màn vận hành chung + khoá đổi chế độ khi đang có mẻ
    k.op('set_prop', sid='1', index=k.idx('1', '24'), props={'GoToScreenID': 2})          # MOD-01b
    k.khoa('1', k.idx('1', '3'), B12, xem=1)                                              # MOD-04c
    # ---- màn 2
    P.man_chinh(k, S)
    hang_moc(d)                                               # chép 3:90 TRƯỚC khi xoá màn 3
    do_thi(d)
    cot_phai(d)
    thanh_duoi(d)
    mat_ket_noi(d)
    for p_ in O_NHAP:                                         # KPD-01 (ĐNTĐ-32): bàn phím số trong vùng đồ thị
        k.op('set_prop', sid=S, index=d.ix(p_), props=KHUNG_PHIM)
    if them:
        them(d)
    k.op('delete_screen', sid='3', force=True)                # MOD-01a
    # ---- xoá ở CUỐI: 11 phần tử có mục xoá + mọi phần tử trang trí thuần của v26 (ĐNTĐ-21)
    tt = sorted((p_ for (s_, p_), v in A['el'].items() if s_ == S and G._trang_tri_thuan(v)), key=int)
    for p_ in [x for x, _m in XOA_CN] + tt:
        k.op('delete_element', sid=S, index=d.ix(p_))
    d.log('xoá %d phần tử có mục + %d phần tử trang trí thuần của màn 2' % (len(XOA_CN), len(tt)))
    k.lop(S, d.nen)
    # ---- macro
    goc = A['mac_chu']['Application.BackgroundMacroLen']
    giu, moi = ghi_macro_giu_byte(k, 'BackgroundMacro', goc, MM.nen(MC.chu(goc)))
    d.log('macro nền: giữ nguyên %d bản ghi của v26, dịch mới %d dòng' % (giu, moi))
    k.op('macro_write', code='\n'.join(MM.START) + '\n', kind='AfterExecMacro', sid=S, index=d.ix(10))       # MOD-07a
    n = noi_cuoi_macro(k, 'ClockMacro', MACRO_NHIP)           # ĐNTĐ-07
    d.log('macro đồng hồ: nối cuối %d dòng (ngưỡng %d s)' % (n, NGUONG_NHIP))
    if os.path.exists(out):
        os.remove(out)
    out, h = k.save(out)
    d.log('ra %s %s (%d thao tác)' % (os.path.basename(out), h, len(k.log)))
    os.makedirs(RA, exist_ok=True)
    json.dump({'ban': out, 'sha256_16': h, 'nguon_sha256_16': A['sha'], 'thao_tac': len(k.log), 'viec': d.viec, 'xoa_co_muc': XOA_CN, 'xoa_trang_tri': tt,
               'ten_ho_so_pid': d.ten_ho_so, 'canh_bao_pid': d.pid_canh_bao, 'le_dong_thuc_gio': d.le_gio, 'nguong_nhip_s': NGUONG_NHIP,
               'khe_chu_nguon': d.khe_nguon, 'canh_bao_bo_cuc': d.canh_bao, 'hop_che_hau_qua': d.hop_che_hau_qua,
               'ly_do_start_pid': d.ly_do_start, 'ly_do_b6_pid': d.ly_do_b6, 'khung_ban_phim': KHUNG_PHIM},
              open(ra_json or (RA + '/dung_AP3.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for v in d.viec + ['CẢNH BÁO bố cục: ' + x for x in d.canh_bao]:
        print(' ', v)
    return out, h


def gac(out=OUT, phat_hanh=False):
    r = G.chay(K.SRC, out, goi='AP3', kieu=(S,), ra=RA + '/gac_AP3.json', phat_hanh=phat_hanh)
    print('BỘ GÁC (gói AP3%s): %d vi phạm chức năng · %d vi phạm kiểu · %d đổi được phép · %d nợ bàn giao' % (
        ', phát hành' if phat_hanh else '', len(r['vi_pham_chuc_nang']), len(r['vi_pham_kieu']), len(r['doi_duoc_phep']), len(r['no_ban_giao'])))
    for v in r['vi_pham_chuc_nang'][:40]:
        print('  CN', str(v)[:230])
    dem = {}
    for v in r['vi_pham_kieu']:
        dem[str(v[0])[:34]] = dem.get(str(v[0])[:34], 0) + 1
    for kk, n in sorted(dem.items(), key=lambda x: -x[1]):
        print('  KIỂU ×%d %s' % (n, kk))
    for v in r['vi_pham_kieu'][:30]:
        print('    ', str(v)[:200])
    for v in r['no_ban_giao']:
        print('  NỢ', v)
    return r


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    if lenh == 'dung':
        o, _h = dung()
        gac(o)
    elif lenh == 'gac':
        gac()
