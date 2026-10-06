# -*- coding: utf-8 -*-
"""AP3 bước 2 — BỘ KIỂM CỔNG G3 cho bản màn vận hành chung (lệnh L26). Chỉ ĐO, không sửa (Q4). L29 (vòng sửa G3): bản đang kiểm lấy từ
thu-nghiem/AP3/dung_AP3.json (nay OTL-30A-AI-<MMDD>-v28-AP3b.dpa); kết quả ra thu-nghiem/AP3/G3b/ (lượt 1 giữ ở G3/ và G3_lan1/).

    python test_ap3.py tinh    P01 bộ gác (vân tay + kiểu màn 2; lượt phát hành cho mục bắt buộc) · P02 validate + đóng gói lại
                               · P03 DIAScreen dịch + đóng không sập · P04 lint chính xác EN/VI màn 1, 2 + đủ hai ngôn ngữ
                               · P10 (phần tĩnh) 0 State nhấp nháy, phần tử bị khoá có chữ lý do
    python test_ap3.py hmi     HMIApp riêng (state v28-thi-cong): ma trận ảnh EN/VI (2 chế độ × 3 nguồn gas + biến thể; coil đọc lại
                               so đặc tả C5) · P06 khử răng cưa, chữ đậm thật, ô nền, nét icon · P09 chạm từng phần tử chạm được, đọc
                               lại địa chỉ · P23 bàn phím số + popup không che BT / ET / đồng hồ mẻ / chế độ
    python test_ap3.py board   HMIApp + board ảo (firmware FW-01 ca36125, thẻ SD riêng): 13 kịch bản C.6 (P12) · P19 · P20
    python test_ap3.py het
Kết quả: <hồ sơ>/thu-nghiem/AP3/G3/ket-qua_<phần>.json + ảnh. Mã thoát 1 khi có mục không đạt. Mục 'CHO' = chờ FW-02 (không tính).
"""
import collections
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
MCP = 'F:/Project/112_Quanly/mcp-dpa'
for p_ in (MCP + '/emu', MCP, HERE):
    if p_ not in sys.path:
        sys.path.insert(0, p_)
import ui_kit_v28 as K  # noqa: E402
import ui_guard2 as G  # noqa: E402
import ui_macro28 as MC  # noqa: E402
import test_v28 as T  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

TN = K.HS + '/thu-nghiem'
RA = TN + '/AP3/G3b'                                          # L29: lượt kiểm lại sau vòng sửa
os.makedirs(RA, exist_ok=True)
DUNG = json.load(open(TN + '/AP3/dung_AP3.json', encoding='utf-8'))
BAN = DUNG['ban']
L = K.L
LK = '{Link2}1@'
STATE = 'v28-thi-cong'
FW_EXE = r'F:\Project\100_OTL_06ALS - CMS - Cacao\tools\fw_sim\out\otl_fw_sim_fw01.exe'
SD_GOC = r'F:\Project\100_OTL_06ALS - CMS - Cacao\tools\fw_sim\sdcard'
DONG_HO = (16, 28, 114, 60)                                   # 2:17 phút + ':' + 2:16 giây (đồng hồ mẻ)
QUAN_TRONG = {'BT': L['bt'], 'ET': L['et'], 'đồng hồ mẻ': DONG_HO, 'chip chế độ': L['chip-che-do'], 'nút chế độ': L['che-do']}
KQ = []


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def kiem(ma, ten, dat, chi_tiet=''):
    """dat: True / False / None (= chờ FW-02 hoặc chỉ ghi nhận — không tính đạt / không đạt)."""
    tt = 'DAT' if dat is True else 'LOI' if dat is False else 'CHO'
    KQ.append({'ma': ma, 'muc': ten, 'ket_qua': tt, 'chi_tiet': chi_tiet if isinstance(chi_tiet, (dict, list)) else str(chi_tiet)[:800]})
    print('%s [%s] %s%s' % (tt, ma, ten, (' — %s' % str(chi_tiet)[:300]) if chi_tiet not in ('', None) else ''), flush=True)
    return dat


def luu_kq(phan):
    json.dump(KQ, open('%s/ket-qua_%s.json' % (RA, phan), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    dem = collections.Counter(x['ket_qua'] for x in KQ)
    print('KET QUA %s: %d đạt · %d không đạt · %d chờ FW-02 / ghi nhận' % (phan, dem['DAT'], dem['LOI'], dem['CHO']))
    return dem['LOI'] == 0


def _ngan(a):
    return T._ngan(a)


def giao(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def tam(h):
    return ((h[0] + h[2]) // 2, (h[1] + h[3]) // 2)


# ================================================================== 1. tĩnh
VR3 = dict(T.VR)
VR3.update({LK + 'W40082': [0, 4000], '$M23': [0, 4000], LK + 'W40065': [0, 1000], LK + 'W40067': [0, 1000],
            LK + 'W40079': [0, 999]})                         # DEV % ×10: pha phát triển là một phần của mẻ -> < 100,0 % (Program.h DEV_PRO_R)
PHAM_VI_AP3 = ('1:3', '1:24')                                 # phần tử màn 1 mà AP3 đổi (MOD-04c, MOD-01b); còn lại của màn 1 thuộc AP4 đợt E
XOA_DA_DUYET = {'2:152': 'SRC-01', '3:': 'MOD-01a (xoá màn 3)'}
LY_DO_QUA = {LK + 'B13': (LK + 'W40015',),                    # đặc tả C5-nen: B13 = (W40015 == 2) -> chữ nguồn "Tự động" là lý do
             LK + 'B3': (LK + 'B15', LK + 'B16')}             # L29 (ĐNTĐ-29): B3 = B15 hoặc B16 -> hai dòng lý do của START


def thieu_ngon_ngu(ban, sid):
    _, ini = W.decode(ban)
    out = []
    for el, sts in W.elements_of(ini, sid):
        if W.getk(el, 'Type') in ('5', '6'):
            continue                                          # chuỗi của ô số là mẫu định dạng ('123.4', '###'), không phải nhãn
        for i, s in enumerate(sts):
            en, vi = (W.getstr(s, 'wTextLen0') or '').strip(), (W.getstr(s, 'wTextLen1') or '').strip()
            if bool(en) != bool(vi):
                out.append(('%s:%s' % (sid, W.getk(el, 'nPartsID')), i, en[:24], vi[:24]))
    return out


def khoa_co_ly_do(ini, sid='2'):
    """Mỗi phần tử có khoá liên động (InterLockLink = 1, có coil): tìm chữ lý do — đèn / chữ tĩnh có chữ, đọc hoặc ẩn/hiện theo
    CHÍNH coil khoá (hoặc địa chỉ suy ra coil theo đặc tả, LY_DO_QUA), cách hộp phần tử ≤ 150 px."""
    els = list(W.elements_of(ini, sid))
    ra = []
    for el, _sts in els:
        coil = W.getk(el, 'InterLockVar')
        if W.getk(el, 'InterLockLink') != '1' or coil in ('', 'None'):
            continue
        hop = K.hop_cua(el)
        ly = []
        for el2, sts2 in els:
            if el2 is el or W.getk(el2, 'Type') not in ('2', '10'):
                continue
            nguon = {W.getk(el2, 'ReadVar'), W.getk(el2, 'VisibleVar')}
            if coil not in nguon and not nguon & set(LY_DO_QUA.get(coil, ())):
                continue
            chu_ = [(W.getstr(s, 'wTextLen0') or '').replace('\r\n', '/')[:22] for s in sts2]
            if not any(chu_):
                continue
            h2 = K.hop_cua(el2)
            if max(h2[0] - hop[2], hop[0] - h2[2], h2[1] - hop[3], hop[1] - h2[3], 0) <= 150:
                ly.append((sid + ':' + W.getk(el2, 'nPartsID'), chu_))
        ra.append({'pt': sid + ':' + W.getk(el, 'nPartsID'), 'coil': _ngan(coil), 'muc': W.getk(el, 'InterLockLevel'),
                   'bien_cam': W.getk(el, 'InterLockViewMode') == '1', 'ly_do': ly})
    return ra


def tinh():
    import t_exact
    if h16(BAN) != DUNG['sha256_16']:
        raise SystemExit('bản AP3 trên đĩa khác bản đã dựng (%s ≠ %s)' % (h16(BAN), DUNG['sha256_16']))
    print('bản kiểm: %s %s' % (os.path.basename(BAN), DUNG['sha256_16']))
    # ---- P02
    v = W.validate(BAN)
    kiem('P02', 'dpa_validate: cấu trúc đúng + đóng gói lại trùng từng byte', v['ok'] and v['repack_identical'],
         {k_: v[k_] for k_ in ('ok', 'errors', 'screens', 'repack_identical')})
    # ---- P01
    r = G.chay(K.SRC, BAN, goi='AP3', kieu=('2',), ra=RA + '/gac_AP3.json')
    kiem('P01', 'bộ gác gói AP3: 0 vi phạm chức năng (vân tay mặc định chặn) · 0 vi phạm kiểu màn 2',
         not r['vi_pham_chuc_nang'] and not r['vi_pham_kieu'],
         '%d chức năng · %d kiểu · %d đổi được phép' % (len(r['vi_pham_chuc_nang']), len(r['vi_pham_kieu']), len(r['doi_duoc_phep'])))
    no = [str(x) for x in r['no_ban_giao']]
    kiem('P01', 'nợ bàn giao đúng 2 mục đã biết (DNTD-11 2:74, C4-M11 2:67 — phần thay ở AP4)',
         len(no) == 2 and any('DNTD-11' in x for x in no) and any('C4-M11' in x for x in no), no)
    rp = G.chay(K.SRC, BAN, goi='AP3', kieu=('2',), ra=RA + '/gac_AP3_phat-hanh.json', phat_hanh=True)
    tat_ca = rp['vi_pham_chuc_nang'] + rp['vi_pham_kieu']
    bb = [v_ for v_ in tat_ca if 'PH-64' in str(v_[0])]

    def pham_vi(v_):
        pt = str(v_[2]) if len(v_) > 2 else ''
        if 'mất phần tử' in str(v_[0]) and any(pt.startswith(k_) for k_ in XOA_DA_DUYET):
            return 'xoa_da_duyet'
        return 'AP3' if pt.startswith('2:') or pt in PHAM_VI_AP3 else 'AP4'
    nhom = collections.defaultdict(list)
    for v_ in bb:
        nhom[pham_vi(v_)].append(' '.join(str(x) for x in v_[1:5]))
    kiem('P01', 'lượt phát hành: mục bắt buộc trong phạm vi AP3 (màn 2, 1:3, 1:24) đã áp đủ', not nhom['AP3'], nhom['AP3'][:6])
    kiem('P01', 'lượt phát hành: mục bắt buộc báo "mất phần tử" cho phần tử đã XOÁ theo mục được duyệt (hạn chế của luật PH-64 — ghi nhận)',
         None, nhom['xoa_da_duyet'])
    kiem('P01', 'lượt phát hành: mục bắt buộc của các màn làm ở AP4 (ghi nhận)', None, nhom['AP4'])
    khac = [v_ for v_ in tat_ca if 'PH-64' not in str(v_[0])]
    kiem('P01', 'lượt phát hành: vi phạm khác (ghi nhận — màn 1 của v26 làm lại ở AP4 đợt E)', None,
         collections.Counter(str(v_[0])[:60] for v_ in khac).most_common(8))
    # ---- P03
    t0 = time.time()
    p = subprocess.run([sys.executable, MCP + '/emu/dia_compile_check.py', BAN], capture_output=True, text=True, encoding='utf-8',
                       errors='replace', timeout=1500)
    dong = [x for x in (p.stdout or '').strip().splitlines() if x.strip()]
    kq3 = dong[-1] if dong else (p.stderr or '')[-300:]
    kiem('P03', 'DIAScreen dịch bản AP3 và đóng không sập (dia_compile_check)', kq3.strip().startswith('OK'), '%s (%.0f s)' % (kq3[:200], time.time() - t0))
    b = t_exact.dpa_build(BAN)
    kiem('P03', 'bản dịch cho HMIApp: có thư mục build, không sập lúc mở DIAScreen, không cảnh báo kho ảnh',
         bool(b.get('build')) and not b.get('sap_khi_dong') and not b.get('canh_bao_kho_anh'),
         {k_: b.get(k_) for k_ in ('build', 'cache', 'sap_khi_dong', 'canh_bao_kho_anh', 'loi')})
    # ---- P04
    so_vai = json.load(open(BAN + '.v28.json', encoding='utf-8'))['so_vai']
    mat_nut = {k_ for k_, v_ in so_vai.items() if v_.get('mat') or v_.get('mat_st')}
    _, ini = W.decode(BAN)
    pid_cua = {sid: [W.getk(e, 'nPartsID') for e, _s in W.elements_of(ini, sid)] for sid in ('1', '2')}

    def man(e):
        return str(e.get('man', e.get('screen')))

    els2 = [el for el, _s in W.elements_of(ini, '2')]

    def do_thiet_ke(e):
        """Lý do thiết kế đã duyệt cho một mục lint màn 2, hoặc None.
        · X10 chữ và ảnh thuộc CÙNG một nút mặt ảnh của Kit (như AP2)
        · X4 / X9 hai phần tử THAY NHAU HIỆN theo cùng một coil, điều kiện ngược nhau (lint không xét ẩn/hiện)
        · X9 lớp 'MẤT KẾT NỐI BOARD' che hàng số BT / ET — ĐNTĐ-28 (A)"""
        c = e.get('code', '')
        if c.startswith('X10') and e.get('chu') is not None and e.get('chu') == e.get('anh_cua'):
            if '%s:%s' % (man(e), pid_cua[man(e)][e['chu']]) in mat_nut:
                return 'X10 chữ trên chính mặt nút của Kit'
        cap = [e.get(k_) for k_ in ('chu', 'phan_tu', 'o_so') if e.get(k_) is not None]
        if c[:2] in ('X4', 'X9') and man(e) == '2' and len(cap) == 2:
            a, b = (els2[i] for i in cap)
            if so_vai.get('2:' + W.getk(a, 'nPartsID'), {}).get('vai') == 'mat-ket-noi':
                return 'ĐNTĐ-28: lớp mất kết nối che hàng số BT / ET'
            va, vb = W.getk(a, 'VisibleVar'), W.getk(b, 'VisibleVar')
            if va not in ('', 'None') and va == vb and W.getk(a, 'VisibleCondition') != W.getk(b, 'VisibleCondition'):
                return 'thay nhau hiện theo %s' % _ngan(va)
        return None
    lint = {}
    for lang in (0, 1):
        r4 = t_exact.dpa_exact_lint(path=BAN, screens=[1, 2], lang=lang, value_ranges=VR3)
        loi = [e for e in r4.get('loi') or [] if not e.get('co_the_loai_tru')]
        mien = [dict(e, ly_do_thiet_ke=do_thiet_ke(e)) for e in loi if man(e) == '2' and do_thiet_ke(e)]
        m2 = [e for e in loi if man(e) == '2' and not do_thiet_ke(e)]
        chac = [e for e in m2 if e.get('code', '')[:2] in T.MA_CHAC or e.get('code', '')[:3] == 'X10']
        mo_hinh = [e for e in m2 if e not in chac]
        ten_ = 'EN' if lang == 0 else 'VI'
        kiem('P04', 'exact lint %s: màn 2 — 0 lỗi ở các mã đo chắc (X2, X5–X8, X10)' % ten_, not chac,
             [json.dumps(e, ensure_ascii=False)[:170] for e in chac[:4]])
        kiem('P04', 'exact lint %s: màn 2 — %d mục theo MÔ HÌNH chữ vẽ lúc chạy (X1, X3, X4, X9) — phải đối chiếu ảnh thật ở phần hmi' % (
            ten_, len(mo_hinh)), None if mo_hinh else True, [(e.get('code'), e.get('text'), e.get('tran_px'), e.get('box')) for e in mo_hinh[:6]])
        kiem('P04', 'exact lint %s: màn 2 — %d mục có lý do thiết kế đã duyệt (ghi nhận)' % (ten_, len(mien)), None,
             [(e.get('code'), e.get('text'), e['ly_do_thiet_ke']) for e in mien])
        r0 = t_exact.dpa_exact_lint(path=K.SRC, screens=[1], lang=lang, value_ranges=VR3)
        goc1 = {T._khoa_loi(e) for e in r0.get('loi') or [] if not e.get('co_the_loai_tru')}
        m1 = [e for e in loi if man(e) == '1' and T._khoa_loi(e) not in goc1]
        kiem('P04', 'exact lint %s: màn 1 không thêm lỗi so với v26 (màn 1 làm lại ở AP4 đợt E)' % ('EN' if lang == 0 else 'VI'), not m1,
             [json.dumps(e, ensure_ascii=False)[:170] for e in m1[:4]])
        lint[lang] = {'tom_tat': r4.get('tom_tat'), 'man2_chac': chac, 'man2_mo_hinh': mo_hinh, 'man1_moi': m1, 'man2_ly_do_thiet_ke': mien}
    json.dump(lint, open(RA + '/lint.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    th2 = thieu_ngon_ngu(BAN, '2')
    kiem('P04', 'màn 2: 0 chuỗi chỉ có một ngôn ngữ (EN/VI)', not th2, th2[:8])
    goc = set(thieu_ngon_ngu(K.SRC, '1'))
    th1 = [x for x in thieu_ngon_ngu(BAN, '1') if x not in goc]
    kiem('P04', 'màn 1: không thêm chuỗi thiếu ngôn ngữ so với v26', not th1, th1[:8])
    # ---- P10 (tĩnh)
    tw = []
    for sid in W.screen_ids(ini):
        for el, sts in W.elements_of(ini, sid):
            for i, s in enumerate(sts):
                if W.getk(s, 'Twinkles') not in ('', '0', 'None', None):
                    tw.append('%s:%s/%d' % (sid, W.getk(el, 'nPartsID'), i))
    kiem('P10', 'màn 2: 0 State có Twinkles ≠ 0 (ĐNTĐ-19, ĐNTĐ-20)', not [x for x in tw if x.startswith('2:')], [x for x in tw if x.startswith('2:')][:6])
    kiem('P10', 'toàn project: State còn nhấp nháy ở các màn làm lại ở AP4 (ghi nhận)', None, '%d State: %s' % (len(tw), tw[:12]))
    kh = khoa_co_ly_do(ini)
    json.dump(kh, open(RA + '/khoa_ly_do.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    thieu = [x for x in kh if not x['ly_do']]
    kiem('P10', 'màn 2: mọi phần tử có khoá liên động có chữ lý do gần đó (%d phần tử khoá)' % len(kh), not thieu,
         [(x['pt'], x['coil'], 'biển cấm' if x['bien_cam'] else 'ẩn biển cấm') for x in thieu])
    # nút / macro bật mẻ ở màn khác (kịch bản 3: "thử ở màn 2 và ở một màn khác")
    bat_me = []
    for sid in W.screen_ids(ini):
        for el, _sts in W.elements_of(ini, sid):
            if W.getk(el, 'WriteVar') in (LK + 'W40151', LK + 'W40001'):
                bat_me.append('%s:%s' % (sid, W.getk(el, 'nPartsID')))
    kiem('P10', 'phần tử ghi W40151 / W40001 trong cả project (ghi nhận cho kịch bản 3)', None, bat_me)
    return luu_kq('tinh')


# ================================================================== 2. HMIApp
class Bo:
    """Truy cập bộ mô phỏng qua chay_T, CÓ KHOÁ (luồng nhịp giây rang / luồng canh cờ $970 chạy song song cùng ống nối)."""

    def __init__(self, C):
        self.C = C
        self.k = threading.Lock()
        self.nhip_bat = False
        self.dung_luong = False
        self._t = None

    def ghi(self, a, v):
        with self.k:
            self.C.ghi(a, v)

    def doc(self, a):
        with self.k:
            return self.C.doc(a)[0]

    def doc_nhieu(self, ds):
        return {a: self.doc(a) for a in ds}

    def man(self, n, cho=1.5):
        with self.k:
            self.C.M.emu_screen(n) if hasattr(self.C, 'M') else self.C.man(n, 0)
        time.sleep(cho)

    def cham(self, x, y, cho=0.9):
        self.C.cham(x, y, cho)

    def chup(self, d, ten):
        return self.C.chup(d, ten)

    def _chay_nhip(self):
        while not self.dung_luong:
            time.sleep(1.0)
            if self.nhip_bat:
                try:
                    with self.k:
                        s = self.C.doc('W40069')[0]
                        self.C.ghi('W40069', (s + 1) % 60)
                except Exception:      # noqa: BLE001
                    pass

    def nhip(self, bat):
        """Giả lập giây rang của firmware (W40069 tăng mỗi giây) — không có thì macro báo mất nhịp khi đang rang (đúng thiết kế)."""
        self.nhip_bat = bat
        if self._t is None:
            self._t = threading.Thread(target=self._chay_nhip, daemon=True)
            self._t.start()

    def ket_thuc(self):
        self.dung_luong = True


def ghi_chuoi(bo, dau, chuoi, so_word):
    """Chuỗi ASCII vào so_word word bắt đầu $M<dau> (byte thấp = ký tự đầu)."""
    b = chuoi.encode('ascii')[:2 * so_word].ljust(2 * so_word, b'\0')
    for i in range(so_word):
        bo.ghi('$M%d' % (dau + i), b[2 * i] | (b[2 * i + 1] << 8))


DOC_CO = ('W40001', 'W40151', 'W40023', 'W40015', 'W40119', 'W40016', 'W40008', 'W40082', 'W40083', 'W40070', 'B3', 'B5', 'B10', 'B11', 'B12', 'B13', 'B14',
          'B15', 'B16', 'B17', 'B18', 'B19',
          '$970', 'W40057')


def mong_c5(m):
    vao = {MC._W(n): m['W%d' % n] for n in (40001, 40023, 40119, 40008, 40015, 40082, 40083, 40070)}
    ra, _ = MC._c5_nen(vao)
    return {'B%d' % k_[1]: v for k_, v in ra.items()}


NEN = (('W40061', 1662), ('W40062', 2284), ('W40063', -35), ('W40064', 35), ('W40068', 5), ('W40069', 12), ('W40065', 600), ('W40067', 530),
       ('W40085', 4950), ('W40086', 80), ('W40070', 934), ('W40071', 1), ('W40072', 15), ('W40074', 4), ('W40075', 41), ('W40077', 0),
       ('W40078', 0), ('W40079', 0), ('W40080', 0), ('W40081', 0),
       ('$M36', 55), ('$M34', 75), ('$M35', 60), ('$M48', 120), ('$M20', 160), ('$M21', 196), ('$M23', 2000), ('$M37', 1), ('$M47', 0))
RANH = (('W40001', 0), ('W40151', 0), ('W40023', 0), ('W40015', 0), ('W40119', 0), ('W40016', 0), ('W40201', 0), ('W40203', 0), ('W40008', 0),
        ('W40082', 0), ('W40083', 0), ('W40094', 0), ('W40095', 0), ('W40096', 0), ('W40060', 0), ('W40002', 0), ('W40007', 0), ('W40009', 0),
        ('W40005', 0), ('W40004', 0), ('W40012', 0), ('$M47', 0), ('$M37', 1), ('B6', 0), ('B2', 0), ('W40070', 0))
CHAY = (('W40001', 1), ('W40151', 1), ('W40082', 2000), ('W40083', 0), ('W40094', 1), ('W40060', 1), ('W40002', 1), ('W40070', 934))
# chọn ô hồ sơ n như màn 6 làm: cờ thanh gạt W4020n = 1 rồi W40016 = n (macro đồng hồ của v26 đưa W40016 về 0 khi W4020n = 0)
O1, O3 = (('W40201', 1), ('W40016', 1)), (('W40203', 1), ('W40016', 3))
TD = (('W40023', 1), ('W40119', 1)) + O1
MT = [('01_ranh_thuong', (), False),
      ('02_ranh_tu-dong_chua-nap-ho-so', (('W40023', 1),), False),
      ('03_ranh_tu-dong_da-nap-ho-so', TD, False),
      ('04_ranh_cua-xa-mo', (('W40008', 1),) + O3, False)]
for m_ in (0, 1):
    for g_ in (0, 1, 2):
        MT.append(('%02d_chay_%s_nguon-%s' % (5 + 3 * m_ + g_, ('thuong', 'tu-dong')[m_], ('tho', 'pc', 'tu-dong')[g_]),
                   CHAY + (('W40023', m_), ('W40015', g_)) + (TD if m_ else O3), True))
MT += [('11_chay_tu-dong_ap-hut', CHAY + TD + (('W40015', 2), ('$M47', 1)), True),
       ('12_chay_gas-khong-tat', CHAY + TD + (('W40015', 2), ('$M37', 0)), True),
       ('13_chay_dock-bat-het_moc-day-du', CHAY + (('W40015', 0), ('W40007', 1), ('W40008', 1), ('W40009', 1), ('W40005', 1), ('W40004', 1),
                                                   ('W40012', 1), ('W40095', 1), ('W40096', 1), ('W40077', 6), ('W40078', 2), ('W40079', 155),
                                                   ('W40080', 1), ('W40081', 5), ('W40083', 2205)), True),
       ('14_chay_mat-ket-noi', CHAY + TD + (('W40015', 2),), False),
       ('15_ranh_B6-khoa', (('B6', 1),), False),                                  # L29 ĐNTĐ-34: dải "Bộ điều khiển đang khoá"
       ('16_chay_tu-dong_ho-so-loi', CHAY + (('W40023', 1),) + O1, True)]         # L29 ĐNTĐ-33 a: W40119 = 0 giữa mẻ -> "Hồ sơ lỗi"


def dat_tt(bo, ghi, nhip):
    bo.nhip(False)
    for a, v in RANH:
        bo.ghi(a, v)
    for a, v in ghi:
        bo.ghi(a, v)
    bo.nhip(nhip)
    time.sleep(3.6 if not nhip and ('W40001', 1) in ghi else 2.4)


# ---------------------------------------------------------------- P06
def _nen_cua(px_list):
    return collections.Counter(px_list).most_common(1)[0][0]


def _kc(p, q):
    return ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2) ** 0.5


def _hien(el, doc):
    vv = W.getk(el, 'VisibleVar')
    return vv in ('', 'None') or (doc(vv) != 0) == (W.getk(el, 'VisibleCondition') == '0')


def _be_day(c, nen=None, dai_toi_da=6):
    """Bề dày nét HIỆU DỤNG (tổng độ phủ trên mỗi đoạn cắt ngang / dọc dài ≤ dai_toi_da) — trung vị, số đoạn."""
    w, h = c.size
    px = c.load()
    nen = nen or _nen_cua([px[x, y] for x in range(w) for y in range(h)])
    dmax = max(_kc(px[x, y], nen) for x in range(w) for y in range(h))
    if dmax < 60:
        return None, 0
    cov = [[min(1.0, _kc(px[x, y], nen) / dmax) for x in range(w)] for y in range(h)]
    runs = []
    for duong in ([[cov[y][x] for x in range(w)] for y in range(h)], [[cov[y][x] for y in range(h)] for x in range(w)]):
        for hang in duong:
            i = 0
            while i < len(hang):
                if hang[i] > 0.15:
                    j, s = i, 0.0
                    while j < len(hang) and hang[j] > 0.15:
                        s += hang[j]
                        j += 1
                    if j - i <= dai_toi_da and i > 0 and j < len(hang):
                        runs.append(s)
                    i = j
                else:
                    i += 1
    if not runs:
        return None, 0
    runs.sort()
    return round(runs[len(runs) // 2], 2), len(runs)


VAI_MAT = {'the', 'gieng', 'gieng-nguong', 'dai-trang-thai', 'chip-che-do', 'net', 'o-lenh', 'dieu-huong', 'nut-cong-tru', 'nut-che-do',
           'nut-start', 'do-thi', 'mat-ket-noi', 'che-hau-qua', 'icon-khoa', 'cham-dang-chay', 'den-co-lua', 'nguon-tu-dong',
           'the-trong', 'gieng-trong', 'gieng-nguong-trong', 'dai-trang-thai-trong', 'khoa-b6'}   # L29: lớp trong khối hai lớp, dải khoá B6
VAI_GOC_BO = {'the': 8, 'gieng': 6, 'gieng-nguong': 6, 'o-lenh': 6, 'dieu-huong': 6, 'nut-cong-tru': 6, 'nut-che-do': 6, 'nut-start': 6}


def _rgb(h):
    h = str(h).lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def p06(im, ini, lang, doc, sid='2', so_vai=None, do_icon_o=True):
    """Đo trên MỘT ảnh (R-TXT-02, R-SHP-01, R-ICO-01):
    (a) số màu mực trong hộp từng chữ / số đang hiện (10.x, 2.x, 5.x không có mặt riêng) — chuỗi ≥ 3 ký tự: ≥ 10 màu; chuỗi 1–2 ký tự
        (':' , 'ET'…) ít mức xám tự nhiên — ≥ 4 màu (ảnh chữ không khử răng cưa chỉ có 2–3 màu);
    (b) bề dày nét chữ đậm / thường cỡ 16;
    (c) ô nền lệch màu: màu vành trong hộp chữ / số so với màu NỀN DƯỚI phần tử theo thiết kế (K.nen_duoi_ds) — lệch > 10;
    (d) góc bo của thẻ / giếng / nút / ô lệnh: số màu trong ô 7 × 7 ở 4 góc (≥ 10 ở góc ít màu nhất);
    (e) nét icon: hộp icon tìm tự động ở phần trên 10 ô dock / điều hướng."""
    so_vai = so_vai or {}
    W_, H_ = im.size
    px = im.load()
    items = [(bytes(e), [bytes(x) for x in sts]) for e, sts in W.elements_of(ini, sid)]
    nen_m = K.nen_man_cua(ini, sid)
    mat_anh = {k_.split(':')[1]: K.mau(v['mat']) for k_, v in so_vai.items() if k_.split(':')[0] == str(sid) and v.get('mat')}
    chu, nen_lech, goc, dam = [], [], [], {True: [], False: []}
    for idx, (el, sts) in enumerate(items):
        tp = W.getk(el, 'Type')
        if not _hien(el, doc):
            continue
        key = '%s:%s' % (sid, W.getk(el, 'nPartsID'))
        sv = so_vai.get(key, {})
        x0, y0, x1, y1 = K.hop_cua(el)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W_), min(y1, H_)
        if sv.get('vai') in VAI_GOC_BO and x1 - x0 >= 20 and y1 - y0 >= 20:
            dem = [len(set(im.crop((gx, gy, gx + 7, gy + 7)).getdata())) for gx, gy in ((x0, y0), (x1 - 7, y0), (x0, y1 - 7), (x1 - 7, y1 - 7))]
            goc.append({'key': key, 'vai': sv.get('vai'), 'so_mau_goc': dem})
        if tp not in ('2', '5', '10') or sv.get('vai') in VAI_MAT or sv.get('mat') or sv.get('mat_st'):
            continue
        if x1 - x0 < 8 or y1 - y0 < 8:
            continue
        c = im.crop((x0, y0, x1, y1))
        ds = list(c.getdata())
        nen = _nen_cua(ds)
        muc = [p for p in ds if max(abs(p[0] - nen[0]), abs(p[1] - nen[1]), abs(p[2] - nen[2])) > 24]
        _st = None
        if tp == '5':
            chu_ = 'số'
        else:
            chu_, _st = T.chu_mong_doi(el, sts, lang, doc)
        if not chu_:
            continue
        if len(muc) >= 20:
            n_ky = len(chu_.replace('\r\n', '').replace(' ', '')) if tp != '5' else 3
            chu.append({'key': key, 'chu': chu_[:20].replace('\r\n', '/'), 'so_mau': len(set(muc)), 'so_diem': len(muc), 'so_ky_tu': n_ky,
                        'nguong': 10 if n_ky >= 3 else 4})
            st = sts[_st] if (tp != '5' and _st is not None and _st < len(sts)) else None
            if st is not None and str(W.getk(st, 'FontSize%d' % lang) or '').split('.')[0] == '16':
                bd, n = _be_day(c, nen, 4)
                if bd:
                    dam[W.getk(st, 'FontBold') == '1'].append((key, bd, n))
        mong, _ly, _khung = K.nen_duoi_ds(items, idx, nen_m, mat_anh)
        if mong:
            vanh = [px[x, y0 + 1] for x in range(x0 + 1, x1 - 1)] + [px[x, y1 - 2] for x in range(x0 + 1, x1 - 1)] + \
                   [px[x0 + 1, y] for y in range(y0 + 1, y1 - 1)] + [px[x1 - 2, y] for y in range(y0 + 1, y1 - 1)]
            b = _rgb(mong)
            khop = sum(1 for p in vanh if max(abs(p[i] - b[i]) for i in range(3)) <= 10) / float(max(1, len(vanh)))
            # dải nền lệch màu = gần như CẢ vành mang một màu khác nền thiết kế (vành chạm viền phần tử khác chỉ lệch một phần)
            if khop < 0.3:
                nen_lech.append({'key': key, 'chu': chu_[:16], 'hop': [x0, y0, x1, y1], 'vanh': _nen_cua(vanh), 'nen_thiet_ke': mong,
                                 'ti_le_khop': round(khop, 2)})
    icon = []
    for g in (L['nav'] + L['dock']) if do_icon_o else ():
        vung = (g[0] + 4, g[1] + 3, g[0] + 40, g[1] + 30) if g in L['dock'] else (g[0] + 4, g[1] + 3, g[2] - 4, g[1] + 40)
        c = im.crop(vung)
        ds = list(c.getdata())
        nen = _nen_cua(ds)
        cp = c.load()
        diem = [(x, y) for x in range(c.size[0]) for y in range(c.size[1]) if _kc(cp[x, y], nen) > 60]
        if not diem:
            icon.append({'o': list(g[:2]), 'hop': None, 'be_day': None, 'so_doan': 0})
            continue
        bx = (max(min(p[0] for p in diem) - 1, 0), max(min(p[1] for p in diem) - 1, 0),
              min(max(p[0] for p in diem) + 2, c.size[0]), min(max(p[1] for p in diem) + 2, c.size[1]))
        bd, n = _be_day(c.crop(bx), nen, 6)
        icon.append({'o': list(g[:2]), 'hop': [vung[0] + bx[0], vung[1] + bx[1], vung[0] + bx[2], vung[1] + bx[3]], 'be_day': bd, 'so_doan': n})
    for key, sv in so_vai.items():                            # icon trên đèn: khoá của nút chế độ, lửa trong ô "Lệnh gas" (khi đang hiện)
        if key.split(':')[0] == sid and sv.get('vai') in ('icon-khoa', 'den-co-lua'):
            el = next(e for e, _s in items if W.getk(e, 'nPartsID') == key.split(':')[1])
            if doc(W.getk(el, 'ReadVar')):
                h = K.hop_cua(el)
                bd, n = _be_day(im.crop(h), None, 6)
                icon.append({'o': sv.get('vai'), 'hop': list(h), 'be_day': bd, 'so_doan': n})
    return {'chu': chu, 'nen_lech': nen_lech, 'goc': goc, 'icon': icon,
            'dam': {('dam' if k_ else 'thuong'): v for k_, v in dam.items()}}


# ---------------------------------------------------------------- vùng khác (popup / bàn phím số)
def vung_khac(a, b, nguong=8, o=4):
    """Hộp của MẢNG khác lớn nhất giữa hai ảnh (lưới ô o px, nối 8 hướng)."""
    from PIL import Image, ImageChops
    d = ImageChops.difference(a.convert('RGB'), b.convert('RGB')).convert('L').point(lambda v: 255 if v > nguong else 0)
    gx, gy = d.size[0] // o, d.size[1] // o
    lu = d.resize((gx, gy), Image.BOX).load()
    co = [[lu[i, j] > 0 for i in range(gx)] for j in range(gy)]
    da = [[False] * gx for _ in range(gy)]
    tot, tot_n = None, 0
    for j in range(gy):
        for i in range(gx):
            if co[j][i] and not da[j][i]:
                q, n, bx = [(i, j)], 0, [i, j, i, j]
                da[j][i] = True
                while q:
                    x, y = q.pop()
                    n += 1
                    bx = [min(bx[0], x), min(bx[1], y), max(bx[2], x), max(bx[3], y)]
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            u, v = x + dx, y + dy
                            if 0 <= u < gx and 0 <= v < gy and co[v][u] and not da[v][u]:
                                da[v][u] = True
                                q.append((u, v))
                if n > tot_n:
                    tot, tot_n = bx, n
    if not tot:
        return None
    return [tot[0] * o, tot[1] * o, (tot[2] + 1) * o, (tot[3] + 1) * o]


def che_gi(hop):
    return [ten for ten, q in QUAN_TRONG.items() if hop and giao(hop, q)]


# L29 (ĐNTĐ-32, KPD-01): khung bàn phím (110, 100)–(620, 463) + TitleHeight 34 — tâm phím dò từ lưới viền phím ở T-L29c
# (hàng 211–275 · 282–346 · 353–416 · 423–487; cột 119–212 · 219–311 · 318–411 · 418–610). Khung mặc định của v26 cũ: (312, 252)…
PHIM = {'1': (165, 243), '2': (265, 243), '3': (364, 243), 'DEL': (514, 243), '4': (165, 314), '5': (265, 314), '6': (364, 314),
        '7': (165, 384), '8': (265, 384), '9': (364, 384), 'CLR': (514, 384), '0': (265, 455), '.': (364, 455), 'ENT': (514, 455)}


def go_phim(bo, chuoi, dx=0, dy=0):
    bo.cham(PHIM['CLR'][0] + dx, PHIM['CLR'][1] + dy, 0.35)
    for ch in chuoi:
        bo.cham(PHIM[ch][0] + dx, PHIM[ch][1] + dy, 0.35)
    bo.cham(PHIM['ENT'][0] + dx, PHIM['ENT'][1] + dy, 1.0)


def hmi():
    import t_exact
    sys.path.insert(0, TN)
    import chay_T as C
    C.STATE = STATE
    b = t_exact.dpa_build(BAN)
    if not b.get('build'):
        kiem('P03', 'dịch bản AP3 cho HMIApp', False, b)
        return luu_kq('hmi')
    R = RA + '/hmi'
    os.makedirs(R, exist_ok=True)
    _, ini = W.decode(BAN)
    so_vai = json.load(open(BAN + '.v28.json', encoding='utf-8'))['so_vai']
    C.bat(b['build'])
    bo = Bo(C)
    ghi_nho = {'ma_tran': {}, 'p06': {}, 'p09': [], 'p23': []}
    try:
        bo.man(2, 2.5)
        for a, v in NEN:
            bo.ghi(a, v)
        # tên hồ sơ ô 1 ở vùng tên $M100… (macro con 11 chép sang $M1000 theo W40016 — ghi thẳng $M1000 sẽ bị xoá)
        ghi_chuoi(bo, 100, 'BRAZIL-01', 15)
        # ---------------- ma trận ảnh EN / VI
        sai_coil = []
        for lang in (0, 1):
            bo.ghi('W40057', lang)
            time.sleep(3.0)
            for ten, ghi, nhip in MT:
                dat_tt(bo, ghi, nhip)
                m = bo.doc_nhieu(DOC_CO)
                mong = mong_c5(m)
                lech = {k_: (m[k_], v) for k_, v in mong.items() if m[k_] != v}
                mong970 = int(m['W40001'] == 1 and m['W40082'] > 0 and m['W40083'] == 0 and not nhip)
                if m['$970'] != mong970:
                    lech['$970'] = (m['$970'], mong970)
                if lech:
                    sai_coil.append((ten, lang, lech))
                tn = '%s_%s' % (ten, 'vi' if lang else 'en')
                im = bo.chup(R, tn)
                ghi_nho['ma_tran'][tn] = m
                if ten in ('01_ranh_thuong', '10_chay_tu-dong_nguon-tu-dong', '13_chay_dock-bat-het_moc-day-du'):
                    def doc_(a, m_=m):
                        k_ = _ngan(a)
                        if k_ not in m_:
                            if '.' in k_:                     # bit của word: '$970.0'
                                w_, bit = k_.split('.')
                                m_[k_] = (bo.doc(w_) >> int(bit)) & 1
                            else:
                                m_[k_] = bo.doc(k_)
                        return m_[k_]
                    ghi_nho['p06'][tn] = p06(im, ini, lang, doc_, so_vai=so_vai, do_icon_o=ten.startswith('01_'))
            bo.nhip(False)
        kiem('P10', 'ma trận %d ảnh (EN + VI): coil B3, B5, B12–B19 đọc lại đúng đặc tả C5; $970 đúng macro nhịp' % (2 * len(MT)),
             not sai_coil, sai_coil[:6])
        # đối chiếu X1 'theo mô hình' của lint ở nhãn ô dock / điều hướng bằng ẢNH THẬT: mực nhãn trong ô, lề ngang ≥ 5 px tới mép ô
        nhan_o = []
        from PIL import Image
        for tn in ('01_ranh_thuong_en', '01_ranh_thuong_vi', '13_chay_dock-bat-het_moc-day-du_en', '13_chay_dock-bat-het_moc-day-du_vi'):
            im = Image.open('%s/%s.png' % (R, tn)).convert('RGB')
            for g in L['nav'] + L['dock']:
                vung = (g[0] + 4, g[1] + 31, g[2] - 4, g[3] - 3)  # bỏ viền ô (≤ 3 px: xám khi tắt, xanh khi bật; chế độ vẽ S tối hơn X)
                c = im.crop(vung)
                cp = c.load()
                # mực chữ = điểm TỐI TRUNG TÍNH (chữ ink)
                xs = [x for x in range(c.size[0]) for y in range(c.size[1]) if max(cp[x, y]) < 140 and max(cp[x, y]) - min(cp[x, y]) < 40]
                le = (min(xs) + 4, c.size[0] + 3 - max(xs)) if xs else None
                nhan_o.append((tn[-2:], tn[:2], g[0], le))
        hep = [x for x in nhan_o if x[3] is None or min(x[3]) < 5]
        kiem('P04', 'ảnh thật (đối chiếu X1 theo mô hình): nhãn 10 ô dock / điều hướng nằm trong ô, lề ngang ≥ 5 px (EN, VI, rảnh + đèn bật)',
             not hep, hep[:8] or 'lề nhỏ nhất %d px' % min(min(x[3]) for x in nhan_o if x[3]))
        ghi_nho['nhan_o'] = nhan_o
        for lang in ('en', 'vi'):
            C.ghep('%s/to_ma-tran_%s.png' % (R, lang), 2, [(t_[0], '%s/%s_%s.png' % (R, t_[0], lang)) for t_ in MT], he_so=0.5)
        # ---------------- P06 (ghi chế độ vẽ của phiên HMIApp — PH-59: S nét sắc / X lệch nửa điểm, số màu khác nhau)
        try:
            ghi_nho['che_do_ve'] = T.che_do(Image.open('%s/01_ranh_thuong_en.png' % R).convert('RGB'))
        except Exception as e:     # noqa: BLE001
            ghi_nho['che_do_ve'] = 'không xác định (%s)' % e
        print('    chế độ vẽ của phiên HMIApp: %s' % ghi_nho['che_do_ve'])
        chu = [x for v in ghi_nho['p06'].values() for x in v['chu']]
        it_mau = [x for x in chu if x['so_mau'] < x['nguong']]
        ngan = sorted({(x['key'], x['chu'], x['so_mau']) for x in chu if x['nguong'] == 4})
        kiem('P06', 'khử răng cưa: chữ / số ≥ 3 ký tự có ≥ 10 màu mực, chuỗi 1–2 ký tự ≥ 4 màu (%d hộp đo trên 6 ảnh)' % len(chu),
             bool(chu) and not it_mau, sorted(it_mau, key=lambda x: x['so_mau'])[:8] or 'chuỗi ngắn: %s' % ngan[:6])
        dam = [b_ for v in ghi_nho['p06'].values() for _k, b_, _n in v['dam']['dam']]
        thuong = [b_ for v in ghi_nho['p06'].values() for _k, b_, _n in v['dam']['thuong']]
        if dam and thuong:
            md, mt = sorted(dam)[len(dam) // 2], sorted(thuong)[len(thuong) // 2]
            kiem('P06', 'chữ đậm thật: nét đậm / nét thường cỡ 16 (trung vị) ≥ 1,2', md / mt >= 1.2, 'đậm %.2f px (%d hộp) · thường %.2f px (%d hộp) · tỉ số %.2f' % (
                md, len(dam), mt, len(thuong), md / mt))
        else:
            kiem('P06', 'chữ đậm thật: đủ mẫu chữ đậm và thường cỡ 16', False, (len(dam), len(thuong)))
        lech = [x for v in ghi_nho['p06'].values() for x in v['nen_lech']]
        kiem('P06', 'ô nền lệch màu: ≥ 30 % vành trong hộp chữ / số trùng màu nền thiết kế dưới phần tử (R-TXT-02)', not lech,
             [(x['key'], x['chu'], x['vanh'], x['nen_thiet_ke'], x['ti_le_khop']) for x in lech[:8]])
        gc = [x for v in ghi_nho['p06'].values() for x in v['goc']]
        # ĐNTĐ-36 (L29): ngưỡng theo bán kính — bo 8: ≥ 10 màu, bo 6: ≥ 8 màu (đo T-L29c: khối hai lớp r8 11–13, r6 8–10; nút ảnh PIL 26)
        it_goc = [x for x in gc if min(x['so_mau_goc']) < (10 if VAI_GOC_BO[x['vai']] >= 8 else 8)]
        kiem('P06', 'góc bo thẻ / giếng / nút / ô lệnh: ở cả 4 góc ≥ 10 màu (bo 8) / ≥ 8 màu (bo 6) (R-SHP-01, ĐNTĐ-36; %d hộp)' % len(gc), bool(gc) and not it_goc,
             [(x['key'], x['vai'], x['so_mau_goc']) for x in it_goc[:8]] or 'góc ít màu nhất: %d' % min(min(x['so_mau_goc']) for x in gc))
        ic = [x for v in ghi_nho['p06'].values() for x in v['icon']]
        sai_ic = [x for x in ic if not x['be_day'] or abs(x['be_day'] - 2.0) > 0.5]
        kiem('P06', 'nét icon: 2 ± 0,5 px (10 icon dock / điều hướng + icon khoá, %d lần đo; R-ICO-01)' % len(ic), bool(ic) and not sai_ic,
             [(x['o'], x['hop'], x['be_day']) for x in sai_ic[:8]] or 'bề dày đo được: %s' % sorted({x['be_day'] for x in ic}))
        # ---------------- P09 + P23: chạm thử (EN, máy rảnh, không nhịp)
        bo.ghi('W40057', 0)
        dat_tt(bo, (), False)
        time.sleep(1.0)
        p09(bo, R, ghi_nho)
        con_tro(bo, R, ghi_nho)
    finally:
        bo.ket_thuc()
        C.tat()
    json.dump(ghi_nho, open(R + '/ghi-nho_hmi.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    return luu_kq('hmi')


def p09(bo, R, ghi_nho):
    """Chạm từng phần tử chạm được của màn 2 (26 phần tử) + đọc lại địa chỉ. Popup / bàn phím số: chụp trước-sau, hộp vùng khác
    -> P23 (không che BT, ET, đồng hồ mẻ, chip / nút chế độ)."""
    def ghi_(ten, ok, ct):
        ghi_nho['p09'].append({'muc': ten, 'dat': ok, 'ct': ct})
        return kiem('P09', ten, ok, ct)

    def bat_tat(ten, diem, dc, truoc=()):
        for a, v in truoc:
            bo.ghi(a, v)
        time.sleep(0.5)
        v0 = bo.doc(dc)
        bo.cham(*diem, cho=1.0)
        v1 = bo.doc(dc)
        bo.cham(*diem, cho=1.0)
        v2 = bo.doc(dc)
        return ghi_('%s: chạm (%d, %d) ghi %s: %s → %s → %s' % (ten, diem[0], diem[1], dc, v0, v1, v2), v0 == 0 and v1 == 1 and v2 == 0, '')

    def cong_tru(ten, b, dc, v_dau, buoc=5):
        bo.ghi(dc, v_dau)
        time.sleep(0.6)
        bo.cham(*tam(b['cong']), cho=1.0)
        v1 = bo.doc(dc)
        bo.cham(*tam(b['tru']), cho=1.0)
        v2 = bo.doc(dc)
        return ghi_('%s: [+] %s %d → %s, [−] → %s' % (ten, dc, v_dau, v1, v2), v1 == v_dau + buoc and v2 == v_dau, '')

    def popup(ten, diem, cho=1.6):
        a = bo.chup(R, 'p23_%s_truoc' % ten)
        bo.cham(*diem, cho=cho)
        b_ = bo.chup(R, 'p23_%s' % ten)
        hop = vung_khac(a, b_)
        che = che_gi(hop)
        ghi_nho['p23'].append({'ten': ten, 'hop': hop, 'che': che})
        kiem('P23', '%s: hộp hiện ra %s không che BT / ET / đồng hồ mẻ / chế độ' % (ten, hop), hop is not None and not che, che)
        return hop, a

    # ---- 7 ô lệnh máy (dock) — Nạp / Xả / Thoát khay = W40007 / 8 / 9
    for i, (ten, dc) in enumerate((('2:37 Lệnh gas', 'W40002'), ('2:39 Nạp liệu', 'W40007'), ('2:42 Mở cửa trống (xả)', 'W40008'),
                                   ('2:45 Mở cửa xả khay', 'W40009'), ('2:149 Quạt làm nguội', 'W40005'), ('2:11 Tay đảo', 'W40004'),
                                   ('2:2 Buồng đốt khói', 'W40012'))):
        bat_tat(ten, tam(L['dock'][i]), dc)
    # ---- khoá B6 của Tay đảo / Quạt làm nguội (v26): B6 = 1 -> chạm không ghi
    bo.ghi('B6', 1)
    time.sleep(0.8)
    bo.cham(*tam(L['dock'][5]), cho=1.0)
    v = bo.doc('W40004')
    bo.ghi('B6', 0)
    ghi_('2:11 Tay đảo khi B6 = 1 (khoá của v26): không ghi W40004', v == 0, 'W40004 = %s' % v)
    # ---- bộ ±
    cong_tru('Gas 2:126/2:127', L['gas'], '$M36', 55)
    cong_tru('Gió 2:141/2:142', L['gio'], '$M35', 60)
    cong_tru('Trống 2:133/2:134', L['trong'], '$M34', 75)
    bo.ghi('$M47', 1)
    time.sleep(1.5)
    cong_tru('Áp hút 2:147/2:144 ($M47 = 1)', L['gio'], '$M48', 120)
    bo.ghi('$M47', 0)
    time.sleep(1.2)
    bo.ghi('W40015', 2)                                       # B13 = 1: nguồn gas tự động
    time.sleep(1.5)
    bo.ghi('$M36', 55)
    time.sleep(0.6)
    bo.cham(*tam(L['gas']['cong']), cho=1.0)
    bo.cham(*tam(L['gas']['tru']), cho=1.0)
    im = bo.chup(R, 'p09_gas-khoa_B13')
    bo.cham(*tam(L['gas']['o']), cho=1.5)
    v = bo.doc('$M36')
    hop_kp = vung_khac(bo.chup(R, 'p09_gas-khoa_B13_cham-o-cai'), im)
    ghi_('Gas khi B13 = 1 (W40015 = 2): [+], [−], ô cài không ghi $M36, không mở bàn phím', v == 55 and hop_kp is None, '$M36 = %s, vùng khác %s' % (v, hop_kp))
    bo.ghi('W40015', 0)
    time.sleep(1.2)
    # ---- điều hướng
    for ten, diem, man_ in (('2:87 Hồ sơ', tam(L['nav'][1]), 6), ('2:227 Cảnh báo (NAV-01)', tam(L['nav'][2]), 23)):
        bo.cham(*diem, cho=2.0)
        im = bo.chup(R, 'p09_dieu-huong_%d' % man_)
        w22 = bo.doc('W40022')
        ghi_('%s: chạm → màn %d (W40022 = %s)' % (ten, man_, w22), w22 == man_, '')
        bo.man(2, 2.0)
    # ---- Cài đặt ($10 + mở / đóng màn phụ 1)
    hop, _a = popup('cai-dat_man-phu-1', tam(L['nav'][0]))
    v1 = bo.doc('$10')
    bo.cham(L['nav'][0][0] + 20, L['nav'][0][3] - 10, cho=1.6)
    v2 = bo.doc('$10')
    con = vung_khac(bo.chup(R, 'p09_cai-dat_dong'), _a)
    ghi_('2:75 Cài đặt: chạm → $10 = %s, mở màn phụ 1 %s; chạm lại → $10 = %s, đóng (còn khác %s)' % (v1, hop, v2, con),
         v1 == 1 and hop is not None and v2 == 0 and con is None, '')
    def dong_chua(ten, a, hop_popup):
        """Popup đã đóng chưa: vùng khác lớn nhất so với ảnh TRƯỚC khi mở không còn đè hộp popup. Chưa đóng -> đưa về màn 2."""
        con = vung_khac(bo.chup(R, 'p09_%s_sau-dong' % ten), a)
        da_dong = con is None or not (hop_popup and giao(con, hop_popup))
        if not da_dong:
            bo.man(2, 2.0)
        return da_dong, con

    # ---- nút chế độ: popup 17 / 18 (OK ở (125..275, 130..190) của popup 400 × 220) + khoá B12
    for ten, mong in (('che-do_popup-17', 1), ('che-do_popup-18', 0)):
        hop, _a = popup(ten, tam(L['che-do']))
        w23 = bo.doc('W40023')
        if hop:
            bo.cham(tam(hop)[0], tam(hop)[1] + 50, cho=1.5)
        da_dong, con = dong_chua(ten, _a, hop)
        ghi_('2:5 chế độ: chạm → W40023 = %s + %s; chạm OK đóng popup' % (w23, ten[-8:]), w23 == mong and hop is not None and da_dong,
             'hộp %s, sau OK còn khác %s' % (hop, con))
    bo.ghi('W40001', 1)
    time.sleep(1.5)
    a = bo.chup(R, 'p09_che-do_khoa_truoc')
    bo.cham(*tam(L['che-do']), cho=1.5)
    w23 = bo.doc('W40023')
    con = vung_khac(bo.chup(R, 'p09_che-do_khoa'), a)
    ghi_('2:5 chế độ khi đang có mẻ (B12 = 1): chạm không ghi W40023, không popup', w23 == 0 and con is None, 'W40023 = %s, vùng khác %s' % (w23, con))
    bo.ghi('W40001', 0)
    bo.ghi('W40151', 0)
    time.sleep(1.2)
    # ---- START / STOP
    s = L['start']
    bo.cham(*tam(s), cho=1.5)
    m1 = bo.doc_nhieu(('W40151', 'W40001'))
    bo.cham(*tam(s), cho=1.5)
    m2 = bo.doc_nhieu(('W40151', 'W40001'))
    ghi_('2:10 START rang thường không ô hồ sơ: bật → %s; dừng → %s' % (m1, m2), m1 == {'W40151': 1, 'W40001': 1} and m2 == {'W40151': 0, 'W40001': 0}, '')
    hc = DUNG['hop_che_hau_qua']
    bo.cham((hc[0] + hc[2]) // 2, (hc[1] + hc[3]) // 2, cho=1.5)
    m3 = bo.doc_nhieu(('W40151', 'W40001'))
    bo.cham(*tam(s), cho=1.5)
    ghi_('2:10 START: chạm vào lớp che dòng hậu quả (chữ tĩnh mặt đặc, chỉ hiện khi rảnh) vẫn bấm được nút: %s' % m3, m3['W40001'] == 1, '')
    m_ = bo.doc_nhieu(('W40151', 'W40001'))
    if m_['W40001']:
        bo.ghi('W40151', 0)
        bo.ghi('W40001', 0)
        time.sleep(1.0)
    for a_, v_ in O3:
        bo.ghi(a_, v_)
    time.sleep(1.2)
    w16 = bo.doc('W40016')
    hop, _a = popup('start_popup-16', tam(s))
    m4 = bo.doc_nhieu(('W40151', 'W40001'))
    if hop:
        bo.cham(tam(hop)[0] + 91, tam(hop)[1] + 50, cho=1.5)   # "No" ở (216..366, 130..190)
    m5 = bo.doc_nhieu(('W40151', 'W40001'))
    da_dong, con = dong_chua('popup-16_no', _a, hop)
    ghi_('2:10 START rang thường có ô hồ sơ (W40016 = %s): popup 16, W40151/W40001 = %s; "No" đóng, giữ 0 (%s)' % (w16, m4, m5),
         w16 == 3 and hop is not None and m4 == {'W40151': 0, 'W40001': 0} and m5 == {'W40151': 0, 'W40001': 0} and da_dong, 'còn khác %s' % con)
    bo.ghi('W40016', 0)
    bo.ghi('W40203', 0)
    bo.ghi('W40023', 1)
    bo.ghi('W40119', 0)
    time.sleep(1.8)
    b3 = bo.doc('B3')
    a = bo.chup(R, 'p09_start_tu-dong-chua-ho-so_truoc')
    bo.cham(*tam(s), cho=1.5)
    m6 = bo.doc_nhieu(('W40151', 'W40001'))
    ghi_('2:10 START tự động chưa nạp hồ sơ: B3 = %s, chạm không bật (%s)' % (b3, m6), b3 == 1 and m6 == {'W40151': 0, 'W40001': 0}, '')
    bo.ghi('W40023', 0)
    time.sleep(1.2)
    # ---- 6 ô nhập: bàn phím số (P23) + nhập giá trị (P09)
    # bàn phím khung KPD-01 (L29): phím ở toạ độ PHIM đo ở T-L29c
    for ten, el_hop, dc, gt, truoc in (('2:64 ngưỡng DE $M20', L['moc.de.gieng'], '$M20', '165', ()),
                                       ('2:66 ngưỡng FCs $M21', L['moc.fcs.gieng'], '$M21', '199', ()),
                                       ('2:108 cài gas $M36', L['gas']['o'], '$M36', '45', ()),
                                       ('2:137 cài gió $M35', L['gio']['o'], '$M35', '55', ()),
                                       ('2:129 cài trống $M34', L['trong']['o'], '$M34', '70', ()),
                                       ('2:146 cài áp hút $M48', L['gio']['o'], '$M48', '110', (('$M47', 1),))):
        for a_, v_ in truoc:
            bo.ghi(a_, v_)
        time.sleep(1.2 if truoc else 0.3)
        hop, _a = popup('ban-phim_%s' % dc.replace('$', ''), tam(el_hop))
        go_phim(bo, gt)
        v = bo.doc(dc)
        con = vung_khac(bo.chup(R, 'p09_ban-phim_%s_sau' % dc.replace('$', '')), _a, o=8)
        trong_o = con is None or (con[0] >= el_hop[0] - 8 and con[1] >= el_hop[1] - 8 and con[2] <= el_hop[2] + 8 and con[3] <= el_hop[3] + 8)
        ghi_('%s: bàn phím số %s, nhập %s → %s = %s; đóng bàn phím (chỉ còn ô nhập đổi số)' % (ten, hop, gt, dc, v), str(v) == gt and trong_o,
             'còn khác %s' % con)
        bo.ghi('$M47', 0)


def con_tro(bo, R, ghi_nho, giay=120):
    """P09 — con trỏ đồ thị 2:77 (CUR-01) đúng cách T-CURSOR (chay_T.do_cursor): bật bộ đệm lịch sử B1 = 1, ghi khối W40060…W40069
    mỗi giây (BT = 1000 + 5t, ET = 2000 + 3t, RoR = 500 − t, gas = 400 + t), rồi chạm 3 chỗ TRONG phần đã có đường cong; suy ngược
    t từ BT, ET, RoR — ba đường phải cho cùng một t (±1). Không có B1 thì đồ thị không lấy mẫu (đo 05/10: 210 s không vẽ gì)."""
    dat_tt(bo, (), False)
    bo.ghi('B1', 1)
    t0 = time.time()
    for t in range(giay):
        bo.ghi('W40060', [1, 1000 + 5 * t, 2000 + 3 * t, (500 - t) & 0xFFFF, 0, 0, 0, 400 + t, t // 60, t % 60])
        time.sleep(max(0.0, t0 + t + 1 - time.time()))
    a = bo.chup(R, 'p09_con-tro_truoc')
    vv = L['do-thi.vung-ve']
    px = a.load()
    cot = [x for x in range(vv[0] + 1, vv[2] - 2) if any(px[x, y][2] > 150 and px[x, y][0] < 90 for y in range(vv[1] + 60, vv[3] - 2))]   # bỏ dải chú giải
    x_cuoi = max(cot) if cot else vv[0] + 10
    ra = []
    for ti_le in (0.25, 0.5, 0.85):
        x = int(vv[0] + ti_le * (x_cuoi - vv[0]))
        bo.cham(x, (vv[1] + vv[3]) // 2, cho=1.5)
        m = bo.doc_nhieu(('$966', '$965', '$964', '$961'))
        rr = m['$964'] - 65536 if m['$964'] > 32767 else m['$964']
        t_ = ((m['$966'] - 1000) / 5.0, (m['$965'] - 2000) / 3.0, 500 - rr)
        ra.append({'x': x, 'gia_tri': m, 't': t_, 'khop': max(t_) - min(t_) <= 1.0 and m['$966'] > 0})
    bo.chup(R, 'p09_con-tro_sau')
    bo.ghi('B1', 0)
    ghi_nho['con_tro'] = {'duong_cong_x': [min(cot), x_cuoi] if cot else None, 'cham': ra}
    kiem('P09', 'con trỏ đồ thị 2:77 (CUR-01): chạm 3 chỗ trong phần có đường cong → $966 / $965 / $964 chép đúng một thời điểm (như T-CURSOR)',
         bool(cot) and all(x['khop'] for x in ra), [(x['x'], x['gia_tri'], x['t']) for x in ra])


# ================================================================== 3. board ảo — 13 kịch bản C.6, P19, P20
PCL_STEP, PCL_TROAST, PCL_MODE_W = 110, 111, 158


class Board:
    def __init__(self, bo, R):
        import t_emu
        self.M = t_emu
        self.bo = bo
        self.R = R
        self.nk = []
        self.t0 = time.time()
        self.pcl = None
        self.canh = {'bat': False, 'mau': 0, 'co1': [], 'dung': False}

    def log(self, s):
        d = '%7.1f  %s' % (time.time() - self.t0, s)
        self.nk.append(d)
        print('   ', d, flush=True)

    def fw(self, cmd):
        try:
            return self.M.fw_cmd(cmd)
        except Exception as e:     # noqa: BLE001
            return {'loi': str(e)}

    def pc(self, reg):
        from otl_emu import TcpMaster
        for _ in range(2):
            try:
                if self.pcl is None:
                    self.pcl = TcpMaster(port=1502, unit=1, timeout=2.0)
                v = self.pcl.read_holding(reg, 1)[0]
                return v - 65536 if v > 32767 else v
            except Exception:      # noqa: BLE001
                try:
                    self.pcl.close()
                except Exception:  # noqa: BLE001
                    pass
                self.pcl = None
        return None

    def pc_ghi(self, reg, v):
        from otl_emu import TcpMaster
        if self.pcl is None:
            self.pcl = TcpMaster(port=1502, unit=1, timeout=2.0)
        self.pcl.write_register(reg, v)

    def buoc(self):
        return self.pc(PCL_STEP)

    def cho(self, ham, toi_da, ten, chu_ky=0.5):
        t1 = time.time()
        while time.time() - t1 < toi_da:
            try:
                if ham():
                    self.log('%s sau %.1f s' % (ten, time.time() - t1))
                    return True
            except Exception as e:  # noqa: BLE001
                self.log('(lỗi khi chờ %s: %s)' % (ten, e))
            time.sleep(chu_ky)
        self.log('HẾT GIỜ chờ %s (%.0f s)' % (ten, toi_da))
        return False

    def anh(self, ten):
        return self.bo.chup(self.R, ten)

    def cho_het_bien_cam(self, hop_ds, toi_da=10.0, ten='màn vẽ lại khoá'):
        """PH-83 (L30): bộ nhớ HMI đổi coil khoá TRƯỚC khi màn vẽ lại -> chờ tới khi các hộp hop_ds hết điểm đỏ của biển cấm Delta
        (chạm lúc biển cấm còn trên ảnh thì bị bỏ). Trả số giây phải chờ, hoặc None khi hết giờ (ghi vào kết quả, không tự cho qua)."""
        t1 = time.time()
        while time.time() - t1 < toi_da:
            im = self.bo.chup(self.R, '_cho_bien_cam')
            do = sum(1 for h in hop_ds for p in im.crop(h).getdata() if p[0] > 180 and p[1] < 90 and p[2] < 90)
            if do < 20:
                s = round(time.time() - t1, 1)
                self.log('%s sau %.1f s' % (ten, s))
                return s
            time.sleep(0.4)
        self.log('HẾT GIỜ chờ %s (%.0f s)' % (ten, toi_da))
        return None

    def trang_thai(self, them=()):
        ds = ('W40001', 'W40151', 'W40023', 'W40015', 'W40119', 'W40016', 'W40008', 'W40082', 'W40083', 'W40069', 'W40041', 'B3', 'B12', 'B13',
              'B14', '$970') + tuple(them)
        m = self.bo.doc_nhieu(ds)
        m['buoc'] = self.buoc()
        st = self.fw('status')
        m['fw'] = {k_: st.get(k_) for k_ in ('bt', 'et', 'gas_pct', 'air_pct', 'flame', 'beans_kg', 'drum_hz', 'rl', 'hmi_ok')} if 'bt' in st else st
        return m

    # ---- canh cờ $970 khi đang rang có board: đếm báo nhầm (P20)
    def _canh(self):
        while not self.canh['dung']:
            time.sleep(0.2)
            if not self.canh['bat']:
                continue
            try:
                v = self.bo.doc('$970')
                self.canh['mau'] += 1
                if v:
                    self.canh['co1'].append(round(time.time() - self.t0, 1))
            except Exception:      # noqa: BLE001
                pass

    def bat_canh(self):
        threading.Thread(target=self._canh, daemon=True).start()


def board():
    os.environ['OTL_FW_EXE'] = FW_EXE
    import run_system
    run_system.FW_EXE = FW_EXE                                # chắc chắn board ảo FW-01 dù run_system đã nạp trước
    import t_exact
    sd = RA + '/board/sd'
    if os.path.isdir(sd):
        shutil.rmtree(sd)
    os.makedirs(sd)
    for f in ('1.csv', 'loadcfg.csv'):
        shutil.copy2(os.path.join(SD_GOC, f), sd)
    os.environ['OTL_SD_DIR'] = sd.replace('/', '\\')
    sys.path.insert(0, TN)
    import chay_T as C
    C.STATE = STATE
    b = t_exact.dpa_build(BAN)
    R = RA + '/board'
    os.makedirs(R, exist_ok=True)
    C.bat(b['build'], firmware=True, m_profile=True)
    bo = Bo(C)
    B = Board(bo, R)
    B.bat_canh()
    kb = {}
    try:
        B.cho(lambda: bo.doc('W40061') > 0 and B.buoc() is not None, 40, 'board ảo nối HMI (W40061 > 0, PC_Link trả lời)')
        bo.ghi('$M23', 2000)
        bo.ghi('W40057', 0)
        B.fw('set hopper_kg 30')
        bo.man(2, 2.0)
        B.log('đầu phiên: %s' % B.trang_thai())
        kb.update(kich_ban_ranh(B))
        kb.update(kich_ban_tu_dong(B))
        kb.update(kich_ban_thuong(B))
        kb.update(kich_ban_mat_noi(B, C))
    except Exception as e:         # noqa: BLE001
        import traceback
        B.log('LỖI KỊCH BẢN: %s' % traceback.format_exc()[-900:])
        kiem('P12', 'chạy hết bộ kịch bản không lỗi script', False, str(e))
    finally:
        B.canh['dung'] = True
        bo.ket_thuc()
        try:
            log_fw = os.path.join(MCP, 'emu', '_run', 'fw_console.log')
            if os.path.exists(log_fw):
                shutil.copy2(log_fw, R + '/fw_console.log')
        except Exception:          # noqa: BLE001
            pass
        C.tat()
    json.dump({'kich_ban': kb, 'nhat_ky': B.nk, 'canh_970': B.canh}, open(R + '/ghi-nho_board.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1, default=str)
    return luu_kq('board')


def kich_ban_ranh(B):
    """Máy rảnh: kịch bản 2 (sang tự động), 3 (tự động chưa nạp hồ sơ), 7 (màn hồ sơ), 8 (PC_Link đổi chế độ, máy rảnh)."""
    bo, kq = B.bo, {}
    # ---- KB2
    B.log('KB2: rảnh, rang thường -> chạm nút chế độ')
    a = B.anh('kb2_0_truoc')
    bo.cham(*tam(L['che-do']), cho=2.0)
    b_ = B.anh('kb2_1_popup-17')
    hop = vung_khac(a, b_)
    m = B.trang_thai()
    mode = B.pc(PCL_MODE_W)
    if hop:
        bo.cham(tam(hop)[0], tam(hop)[1] + 50, cho=1.5)
    B.anh('kb2_2_sau-ok')
    kq['KB2'] = {'W40023': m['W40023'], 'progStatus_PCL': mode, 'popup': hop, 'W40022': bo.doc('W40022')}
    kiem('P12', 'KB2 sang tự động khi rảnh: W40023 = 1, progStatus = 2 (PC_Link), popup 17, vẫn màn 2',
         m['W40023'] == 1 and mode == 2 and hop is not None and kq['KB2']['W40022'] == 2, kq['KB2'])
    # ---- KB3
    B.log('KB3: tự động, chưa nạp hồ sơ (W40119 = %s) -> chạm START' % bo.doc('W40119'))
    time.sleep(1.0)
    bo.cham(*tam(L['start']), cho=2.0)
    m = B.trang_thai()
    B.anh('kb3_start-bi-tu-choi')
    bo.man(5, 2.0)
    b3_man5 = bo.doc('B3')
    bo.man(2, 2.0)
    kq['KB3'] = {'W40001': m['W40001'], 'W40151': m['W40151'], 'B3': m['B3'], 'B3_o_man_5': b3_man5, 'W40119': m['W40119']}
    kiem('P12', 'KB3 tự động chưa nạp hồ sơ: START bị từ chối (W40001 = 0), B3 = 1 ở màn 2 và khi đứng màn 5 (START chỉ có ở màn 2)',
         m['W40001'] == 0 and m['B3'] == 1 and b3_man5 == 1, kq['KB3'])
    # ---- KB7
    B.log('KB7: mở màn hồ sơ 6 / 12 / 13, chọn ô 1')
    scr = {}
    for n in (12, 13, 6):
        bo.man(n, 2.0)
        scr[n] = bo.doc('W40022')
    bo.ghi('W40201', 1)                                       # cờ thanh gạt ô 1 (như chạm chọn ô ở màn 6)
    bo.ghi('W40016', 1)
    ok = B.cho(lambda: bo.doc('W40119') == 1, 25, 'firmware nạp hồ sơ ô 1 (W40119 = 1)')
    B.anh('kb7_man6_da-nap')
    bo.man(2, 2.0)
    B.anh('kb7_man2_da-nap')
    kq['KB7'] = {'SCRNUM': scr, 'W40119': bo.doc('W40119'), 'ten_ho_so_M1000': [bo.doc('$M%d' % (1000 + i)) for i in range(4)]}
    kiem('P12', 'KB7 màn hồ sơ 6/12/13: SCRNUM đúng, firmware đọc thẻ SD và nạp hồ sơ ô 1', scr == {12: 12, 13: 13, 6: 6} and ok, kq['KB7'])
    # ---- KB8 (rảnh)
    B.log('KB8: PC_Link đổi chế độ khi rảnh (người dùng bật PC control W40014 = 1)')
    bo.ghi('W40014', 1)
    time.sleep(2.0)
    r = {}
    for v, mong in ((1, 0), (2, 1)):
        try:
            B.pc_ghi(PCL_MODE_W, v)
        except Exception as e:     # noqa: BLE001
            r[v] = 'lỗi ghi PC_Link: %s' % e
            continue
        B.cho(lambda m_=mong: bo.doc('W40023') == m_, 8, 'W40023 = %d sau PC_Link mode %d' % (mong, v))
        r[v] = {'W40023': bo.doc('W40023'), 'W40022': bo.doc('W40022')}
        B.anh('kb8_pclink_mode-%d' % v)
    bo.ghi('W40014', 0)
    time.sleep(1.5)
    kq['KB8_ranh'] = r
    kiem('P12', 'KB8 PC_Link đổi chế độ khi rảnh: W40023 khớp (1 → 0, 2 → 1), chip đổi, vẫn màn 2',
         isinstance(r.get(1), dict) and isinstance(r.get(2), dict) and r[1]['W40023'] == 0 and r[2]['W40023'] == 1 and r[1]['W40022'] == 2 == r[2]['W40022'], r)
    return kq


def day_nhiet(B, bt, et=None):
    B.fw('set bt %s' % bt)
    if et is not None:
        B.fw('set et %s' % et)


def giu_nhiet(B, bt, dieu_kien, toi_da, ten):
    """Giữ BT của mô hình ở 'bt' (đặt lại mỗi 0,5 s — mô hình tự kéo BT về nhiệt hạt) tới khi dieu_kien() đúng."""
    t1 = time.time()
    while time.time() - t1 < toi_da:
        day_nhiet(B, bt, bt + 50)
        try:
            if dieu_kien():
                B.log('%s sau %.1f s (giữ BT %s)' % (ten, time.time() - t1, bt))
                return True
        except Exception as e:     # noqa: BLE001
            B.log('(lỗi khi chờ %s: %s)' % (ten, e))
        time.sleep(0.5)
    B.log('HẾT GIỜ chờ %s (%.0f s, giữ BT %s) — bước %s, W40041 = %s' % (ten, toi_da, bt, B.buoc(), B.bo.doc('W40041')))
    return False


def cho_truoc_nap(B, toi_da=90):
    """Sau START: chờ firmware cầm gas (W40015 = 2 — bước làm nguội đã qua ngưỡng bật gas). Máy còn nóng từ mẻ trước thì hạ BT của
    mô hình xuống dưới ngưỡng (nhiệt nạp − $M9) để khỏi chờ nguội thật."""
    bo = B.bo
    nap, nguong = bo.doc('$M23') / 10.0, bo.doc('$M9')
    t1 = time.time()
    while time.time() - t1 < toi_da:
        if bo.doc('W40015') == 2:
            B.log('W40015 = 2 (firmware cầm gas, trước nạp) sau %.1f s, bước %s' % (time.time() - t1, B.buoc()))
            return True
        if B.buoc() == 1:
            day_nhiet(B, nap - nguong - 10, nap - nguong + 10)
        time.sleep(0.5)
    B.log('HẾT GIỜ chờ W40015 = 2 — bước %s' % B.buoc())
    return False


def toi_nap(B, tay=False, toi_da=180):
    """Từ START tới khi đã nạp (W40082 = BT lúc nạp > 0). Firmware (Program.h STP_COOL_DOWN … STP_CHECK, cả hai chế độ):
    bước làm nguội (1) chờ BT ≤ nhiệt nạp − $M9 rồi bật gas; bước CHECK (4) TỰ bật nạp (CHARGE_BTN = 1) khi BT trong cửa sổ
    nhiệt nạp $M23 ± dung sai $M10, BT vượt nhiệt nạp + 5 × dung sai thì tắt gas về đầu mẻ. Kịch bản chỉ đưa BT của mô hình
    vào đúng chỗ: bước 1 hạ BT dưới ngưỡng bật gas, bước 3–4 đặt BT = nhiệt nạp. (tay: giữ tham số cũ, không dùng — thợ không
    phải chạm 'Nạp liệu')"""
    bo = B.bo
    nap = bo.doc('$M23') / 10.0
    nguong = bo.doc('$M9')
    B.log('chờ nạp: nhiệt nạp %.1f °C, ngưỡng bật gas %.1f °C, dung sai %s °C' % (nap, nap - nguong, bo.doc('$M10')))
    t1 = time.time()
    while time.time() - t1 < toi_da:
        st = B.buoc()
        w82 = bo.doc('W40082')
        if w82 > 0:
            B.log('đã nạp: W40082 = %s, bước %s, sau %.0f s' % (w82, st, time.time() - t1))
            return True
        if st == 1:
            day_nhiet(B, nap - nguong - 10, nap - nguong + 10)
        elif st in (3, 4):
            day_nhiet(B, nap, nap + 25)
        time.sleep(1.0)
    B.log('HẾT GIỜ chờ nạp — bước %s, W40082 = %s, W40041 = %s' % (B.buoc(), bo.doc('W40082'), bo.doc('W40041')))
    return False


def kich_ban_tu_dong(B):
    """Mẻ tự động: KB4 (START → nạp, khoá gas), KB13 (trống / gió trước nạp), KB5 (khoá chế độ, B2 = 0 / 1), KB10 (W40119 về 0),
    KB6 (tự xả, vòng mẻ, nguồn về thợ), KB12 (STOP khi cửa xả mở)."""
    bo, kq = B.bo, {}
    bo.ghi('W40023', 1)
    bo.ghi('$M11', 2)                                         # số vòng mẻ 2: sau xả START còn 1 (STP_LOOP_1) -> dựng được KB12
    time.sleep(1.5)
    B.log('KB4: tự động, hồ sơ đã nạp (W40119 = %s), số vòng mẻ $M11 = %s -> chạm START' % (bo.doc('W40119'), bo.doc('$M11')))
    bo.cham(*tam(L['start']), cho=2.0)
    cho_truoc_nap(B)
    B.anh('kb4_1_truoc-nap')
    # ---- KB13 (tự động): trước nạp, chỉnh ± trống / gió -> firmware nhận
    kb13 = {}
    for ten, b, dc, pcl in (('trong', L['trong'], '$M34', 107), ('gio', L['gio'], '$M35', 106)):
        v0 = bo.doc(dc)
        bo.cham(*tam(b['cong']), cho=1.2)
        v1 = bo.doc(dc)
        ok = B.cho(lambda p_=pcl, v_=v1: B.pc(p_) == v_, 8, 'firmware nhận %s = %s (PC_Link %d)' % (dc, v1, pcl))
        kb13[ten] = {'truoc': v0, 'sau': v1, 'firmware': B.pc(pcl), 'W40015': bo.doc('W40015'), 'nhan': ok}
    kq['KB13_tu-dong'] = kb13
    kiem('P12', 'KB13 (tự động) START → trước nạp, W40015 = 2: chạm [+] trống và gió được, firmware nhận giá trị',
         all(v['sau'] == v['truoc'] + 5 and v['nhan'] for v in kb13.values()), kb13)
    ok_nap = toi_nap(B, tay=False)
    B.canh['bat'] = ok_nap
    time.sleep(3.0)
    m = B.trang_thai(('W40067', 'W40065', '$M36'))
    B.anh('kb4_2_sau-nap')
    g0 = m['$M36']
    bo.cham(*tam(L['gas']['cong']), cho=1.2)
    g1 = bo.doc('$M36')
    kq['KB4'] = {'nap': ok_nap, 'trang_thai': m, 'gas_cong_khi_khoa': (g0, g1)}
    kiem('P12', 'KB4 tự động đã nạp: W40015 = 2 → B13 = 1, chạm [+] gas không đổi $M36 (biển cấm + chữ nguồn "Auto" trong ảnh)',
         ok_nap and m['W40015'] == 2 and m['B13'] == 1 and g0 == g1, {'B13': m['B13'], 'W40015': m['W40015'], '$M36': (g0, g1)})
    # con trỏ đồ thị (CUR-01) với đường cong THẬT của board: chạm giữa phần đã vẽ (đồ thị trải ~1000 s trên 624 px)
    time.sleep(12.0)
    vv = L['do-thi.vung-ve']
    a = B.anh('kb4_3_con-tro_truoc')
    px = a.load()
    cot = [x for x in range(vv[0] + 1, vv[2] - 2) if any(px[x, y][2] > 150 and px[x, y][0] < 90 for y in range(vv[1] + 60, vv[3] - 2))]   # bỏ dải chú giải
    x = (vv[0] + max(cot)) // 2 if cot else vv[0] + 4
    bo.cham(x, (vv[1] + vv[3]) // 2, cho=1.5)
    cur = {a_: bo.doc(a_) for a_ in ('$966', '$965', '$964', '$961')}
    B.anh('kb4_3_con-tro')
    kiem('P09', 'con trỏ đồ thị 2:77 (CUR-01) với đường cong thật: chạm x = %d (đường cong tới x = %s) → $966 / $965 có giá trị' % (
        x, max(cot) if cot else None), cur['$966'] > 0 and cur['$965'] > 0, cur)
    # ---- KB5: khoá đổi chế độ khi đang có mẻ, B2 = 0 và 1
    kb5 = {}
    for b2 in (0, 1):
        bo.ghi('B2', b2)
        b2_2 = bo.doc('B2')
        bo.cham(*tam(L['che-do']), cho=1.5)
        w2 = bo.doc('W40023')
        B.anh('kb5_man2_B2-%d' % b2)
        a = B.anh('kb5_man1_truoc')
        bo.cham(*tam(L['nav'][0]), cho=2.0)                    # Cài đặt -> màn phụ 1 (700 × 510)
        hop = vung_khac(a, B.anh('kb5_man1_mo'))
        w1, b2_1 = None, None
        if hop:
            ox, oy = tam(hop)[0] - 350, tam(hop)[1] - 255
            bo.ghi('B2', b2)
            b2_1 = bo.doc('B2')
            bo.cham(ox + 76, oy + 156, cho=1.5)                # 1:3 "Switch to AUTO" (12, 128, 140, 184) trong màn phụ
            w1 = bo.doc('W40023')
            B.anh('kb5_man1_B2-%d' % b2)
            bo.cham(L['nav'][0][0] + 20, L['nav'][0][3] - 10, cho=1.5)
        kb5[b2] = {'B2_luc_cham_man2': b2_2, 'B2_luc_cham_man1': b2_1, 'man2_W40023': w2, 'man1_W40023': w1, 'man_phu_1': hop, 'B12': bo.doc('B12')}
    kq['KB5'] = kb5
    kiem('P12', 'KB5 đang có mẻ: chạm nút chế độ màn 2 và "Switch to AUTO" màn 1 không đổi W40023 = 1 (B2 = 0 và B2 = 1)',
         all(v['man2_W40023'] == 1 and v['man1_W40023'] == 1 and v['B12'] == 1 for v in kb5.values()), kb5)
    # ---- KB10: W40119 về 0 khi tự động đang chạy
    bo.ghi('W40119', 0)
    time.sleep(3.0)
    a1 = bo.doc('W40001')
    b17 = bo.doc('B17')
    B.anh('kb10_1_W40119-0')
    bo.man(6, 2.0)
    bo.ghi('W40201', 0)
    bo.ghi('W40209', 1)
    bo.ghi('W40016', 9)                                       # ô hồ sơ trống
    B.cho(lambda: bo.doc('W40119') == 0, 15, 'W40119 = 0 sau khi chọn ô trống 9')
    time.sleep(2.0)
    bo.man(2, 2.0)
    a2 = bo.doc('W40001')
    B.anh('kb10_2_o-trong')
    kq['KB10'] = {'W40001_sau_ghi_0': a1, 'W40001_sau_o_trong': a2, 'W40016': bo.doc('W40016'), 'buoc': B.buoc(), 'B17': b17}
    kiem('P12', 'KB10 tự động đang chạy, W40119 → 0 (ghi thẳng và chọn ô trống): W40001 giữ 1', a1 == 1 and a2 == 1, kq['KB10'])
    kiem('P12', 'KB10 màn 2 báo hồ sơ không hợp lệ: B17 = 1 lúc W40119 = 0 giữa mẻ tự động -> "Hồ sơ lỗi" ở ô hồ sơ (ĐNTĐ-33 a; xem ảnh kb10_*)',
         kq['KB10'].get('B17') == 1, kq['KB10'])
    bo.man(6, 2.0)
    bo.ghi('W40209', 0)
    bo.ghi('W40201', 1)
    bo.ghi('W40016', 1)
    B.cho(lambda: bo.doc('W40119') == 1, 20, 'nạp lại hồ sơ ô 1')
    bo.man(2, 2.0)
    # ---- KB6: tự xả ở nhiệt xả -> vòng mẻ, nguồn về thợ. Firmware chỉ tự xả khi thời gian rang > $M58 (mặc định 120 s,
    #      Define.h autoDropMinSec) VÀ BT ≥ nhiệt xả mục tiêu (Program.h:2247-2254) -> giữ BT qua DE, FCs rồi ở 240 °C
    B.log('KB6: giữ BT qua DE / FCs / nhiệt xả (thời gian rang tối thiểu $M58 = %s s)' % bo.doc('$M58'))
    giu_nhiet(B, 170, lambda: (B.buoc() or 0) >= 7, 60, 'bước ≥ 7 (DE)')
    giu_nhiet(B, 205, lambda: (B.buoc() or 0) >= 8, 60, 'bước ≥ 8 (FCs)')
    giu_nhiet(B, 240, lambda: bo.doc('W40083') > 0 or (B.buoc() or 0) >= 10, 240, 'tự xả (W40083 > 0 / bước ≥ 10)')
    B.cho(lambda: bo.doc('W40083') > 0, 60, 'đã xả (W40083 > 0)')
    B.canh['bat'] = False
    ok6 = B.cho(lambda: bo.doc('W40015') == 0, 60, 'nguồn gas về thợ (W40015 = 0)')
    cho_ve = B.cho_het_bien_cam([L['gas']['cong'], L['gas']['tru']], ten='hai nút ± gas hết biển cấm')   # PH-83
    m = B.trang_thai()                                        # PH-83: đọc SAU khi màn đã vẽ lại (macro nền tính B13 trễ một chu kỳ)
    B.anh('kb6_sau-xa')
    g0 = bo.doc('$M36')
    bo.cham(*tam(L['gas']['cong']), cho=1.2)
    g1 = bo.doc('$M36')
    bo.cham(*tam(L['gas']['tru']), cho=1.2)
    kq['KB6'] = {'trang_thai': m, 'gas_cong': (g0, g1), 'cho_ve_lai_khoa_s': cho_ve}
    kiem('P12', 'KB6 tự động: tự xả ở nhiệt xả, sang vòng mẻ, W40015 = 0 → ô ± gas mở lại (chạm sau khi màn hết biển cấm — PH-83)',
         ok6 and m['W40083'] > 0 and m['B13'] == 0 and cho_ve is not None and g1 == g0 + 5,
         dict({k_: m.get(k_) for k_ in ('W40001', 'W40015', 'W40083', 'B13', 'buoc')}, gas=(g0, g1), cho_ve_s=cho_ve))
    # ---- KB12: vòng mẻ, cửa xả mở -> STOP
    bo.ghi('W40008', 1)
    time.sleep(1.5)
    m0 = bo.doc_nhieu(('W40001', 'W40008', 'B3'))
    B.log('KB12: trước khi bấm STOP %s, bước %s' % (m0, B.buoc()))
    bo.cham(*tam(L['start']), cho=2.0)
    m1 = bo.doc_nhieu(('W40001', 'W40151'))
    B.anh('kb12_stop-cua-xa-mo')
    bo.ghi('W40008', 0)
    kq['KB12'] = {'truoc': m0, 'sau': m1}
    kiem('P12', 'KB12 vòng mẻ tự động, cửa xả mở (W40008 ≠ 0, START = 1): bấm STOP được, W40001 = 0',
         m0['W40001'] == 1 and m0['W40008'] == 1 and m0['B3'] == 0 and m1['W40001'] == 0, kq['KB12'])
    B.cho(lambda: (B.buoc() or 0) == 0, 60, 'firmware về bước 0')
    bo.ghi('W40023', 0)
    time.sleep(2.0)
    return kq


def kich_ban_thuong(B):
    """Mẻ rang thường: KB1 (ô hồ sơ → START → hỏi ghi đè → nạp → xả, log SD), KB13 (rang thường), KB8 khi đang có mẻ."""
    bo, kq = B.bo, {}
    sd = os.environ.get('OTL_SD_DIR', '')
    bo.man(6, 2.0)
    bo.ghi('W40201', 0)
    bo.ghi('W40203', 1)
    bo.ghi('W40016', 3)
    time.sleep(3.0)
    bo.man(2, 2.0)
    truoc = set(os.listdir(sd)) if os.path.isdir(sd) else set()
    B.log('KB1: rang thường, ô hồ sơ 3 -> START')
    a = B.anh('kb1_0_truoc')
    bo.cham(*tam(L['start']), cho=2.0)
    b_ = B.anh('kb1_1_hoi-ghi-de')
    hop = vung_khac(a, b_)
    if hop:
        cx, cy = tam(hop)
        bo.cham(cx - 82, cy + 50, cho=2.0)                     # "Yes" ở (43..193, 130..190)
    w1 = bo.doc('W40001')
    cho_truoc_nap(B)
    kb13 = {}
    for ten, b, dc, pcl in (('trong', L['trong'], '$M34', 107), ('gio', L['gio'], '$M35', 106)):
        v0 = bo.doc(dc)
        bo.cham(*tam(b['tru']), cho=1.2)
        v1 = bo.doc(dc)
        ok = B.cho(lambda p_=pcl, v_=v1: B.pc(p_) == v_, 8, 'firmware nhận %s = %s' % (dc, v1))
        kb13[ten] = {'truoc': v0, 'sau': v1, 'firmware': B.pc(pcl), 'nhan': ok}
    kq['KB13_thuong'] = kb13
    kiem('P12', 'KB13 (rang thường) START → trước nạp, W40015 = 2: chạm [−] trống và gió được, firmware nhận',
         all(v['sau'] == v['truoc'] - 5 and v['nhan'] for v in kb13.values()), kb13)
    ok_nap = toi_nap(B, tay=True)
    B.canh['bat'] = ok_nap
    time.sleep(4.0)
    m = B.trang_thai()
    B.anh('kb1_2_sau-nap')
    # ---- KB8 khi đang có mẻ: ghi nhận hành vi (chờ FW-02 mục 1)
    bo.ghi('W40014', 1)
    time.sleep(2.0)
    try:
        B.pc_ghi(PCL_MODE_W, 2)
        time.sleep(3.0)
        w23 = bo.doc('W40023')
        B.anh('kb8_dang-co-me_pclink-auto')
        B.pc_ghi(PCL_MODE_W, 1)
        time.sleep(3.0)
    except Exception as e:         # noqa: BLE001
        w23 = 'lỗi %s' % e
    bo.ghi('W40014', 0)
    time.sleep(1.5)
    kq['KB8_dang-co-me'] = {'W40023_sau_PCL_mode_2': w23, 'W40023_cuoi': bo.doc('W40023')}
    kiem('P12', 'KB8 khi đang có mẻ: ghi nhận hành vi PC_Link đổi chế độ (chờ FW-02 mục 1)', None, kq['KB8_dang-co-me'])
    B.log('KB1: giữ BT qua DE / FCs, thợ chạm xả')
    giu_nhiet(B, 170, lambda: (B.buoc() or 0) >= 7, 60, 'bước ≥ 7 (DE)')
    giu_nhiet(B, 205, lambda: (B.buoc() or 0) >= 8, 60, 'bước ≥ 8 (FCs)')
    B.canh['bat'] = False
    bo.cham(*tam(L['dock'][2]), cho=2.0)                      # Mở cửa trống (xả)
    ok_xa = B.cho(lambda: bo.doc('W40001') == 0 or bo.doc('W40083') > 0, 60, 'xả (W40083 > 0) / kết thúc mẻ')
    B.cho(lambda: bo.doc('W40001') == 0, 60, 'START tắt sau xả (rang thường)')
    m2 = B.trang_thai()
    B.anh('kb1_3_sau-xa')
    if bo.doc('W40008'):
        bo.cham(*tam(L['dock'][2]), cho=1.5)
    sau = set(os.listdir(sd)) if os.path.isdir(sd) else set()
    kq['KB1'] = {'popup_ghi_de': hop, 'W40001_sau_yes': w1, 'nap': ok_nap, 'xa': ok_xa, 'sau_nap': m, 'sau_xa': m2,
                 'file_sd_moi': sorted(sau - truoc), 'file_sd': sorted(sau), 'W40022': bo.doc('W40022')}
    kiem('P12', 'KB1 rang thường: ô hồ sơ → START → hỏi ghi đè (popup 16) → Yes bật mẻ → nạp → xả; START tắt; vẫn màn 2',
         hop is not None and w1 == 1 and ok_nap and ok_xa and m2['W40001'] == 0 and kq['KB1']['W40022'] == 2,
         {k_: kq['KB1'][k_] for k_ in ('popup_ghi_de', 'W40001_sau_yes', 'nap', 'xa', 'W40022')})
    kiem('P12', 'KB1 log thẻ SD: có file ghi của ô 3 sau mẻ', any(f.startswith('3.') for f in sau), sorted(sau))
    return kq


def kich_ban_mat_noi(B, C):
    """KB9 / P19: tắt-bật HMIApp giữa mẻ (board chạy) · KB11 / P20: dừng board khi đang rang (≤ 3 s, đọc cờ mỗi 0,1 s) và khi rảnh
    · P19: bật lại board ảo. Ghi bảng trước / sau."""
    bo, kq = B.bo, {}
    M = B.M
    bo.ghi('W40016', 0)
    bo.ghi('W40203', 0)
    bo.ghi('W40023', 0)
    time.sleep(1.5)
    B.log('KB9: mẻ rang thường mới -> nạp -> tắt / bật HMIApp')
    bo.cham(*tam(L['start']), cho=2.0)
    toi_nap(B, tay=True)
    time.sleep(4.0)
    truoc = B.trang_thai(('W40002', 'W40004', 'W40005', 'W40007', 'W40012'))
    B.anh('kb9_0_truoc-tat-hmi')
    e = M._S['emu']
    for k_ in ('link', 'tcp'):
        try:
            if M._S[k_]:
                M._S[k_].close()
        except Exception:          # noqa: BLE001
            pass
        M._S[k_] = None
    e.stop()
    t_tat = time.time()
    time.sleep(8.0)
    giua = {'fw': B.fw('status'), 'buoc': B.buoc()}
    e.start()
    t_bat = time.time()
    time.sleep(1.0)
    ngay = {}
    try:
        ngay = bo.doc_nhieu(('W40001', 'W40151', 'W40023', 'W40002', 'W40007', 'W40008', 'W40012'))
    except Exception as e2:        # noqa: BLE001
        ngay = {'loi': str(e2)}
    time.sleep(8.0)
    bo.man(2, 2.0)
    sau = B.trang_thai(('W40002', 'W40004', 'W40005', 'W40007', 'W40012'))
    B.anh('kb9_1_sau-bat-hmi')
    kq['KB9'] = {'truoc': truoc, 'giua_hmi_tat': giua, 'hmi_vua_bat_1s': ngay, 'sau_8s': sau, 'tat_s': round(t_bat - t_tat, 1)}
    lenh = ('W40001', 'W40002', 'W40007', 'W40008', 'W40012', 'W40151')
    tu_phat = {k_: v for k_, v in ngay.items() if k_ in lenh and v and not truoc.get(k_)}
    rl0 = (truoc.get('fw') or {}).get('rl') or {}
    rl1 = (sau.get('fw') or {}).get('rl') or {}
    chay_lai = {k_: (rl0.get(k_), rl1.get(k_)) for k_ in rl1 if rl1.get(k_) and not rl0.get(k_)}
    kiem('P19', 'KB9 tắt / bật HMIApp giữa mẻ: HMI không tự phát lệnh (ô lệnh không tự lên 1 khi vừa bật)', not tu_phat and 'loi' not in ngay, tu_phat or ngay)
    kiem('P19', 'KB9: không cơ cấu nào tự chạy lại (rơ-le tắt trước thì sau vẫn tắt)', not chay_lai, chay_lai)
    kiem('P19', 'KB9: màn khớp firmware sau khi bật lại (W40001 HMI = START firmware qua PC_Link 150)',
         sau.get('W40001') == B.pc(150), {'W40001_HMI': sau.get('W40001'), 'START_fw': B.pc(150), 'buoc': sau.get('buoc')})
    kiem('P19', 'KB9 hành vi firmware khi HMI tắt / bật (ghi bảng — quyết FW-02 mục 4)', None,
         {'truoc': {k_: truoc.get(k_) for k_ in ('W40001', 'buoc', 'W40015')}, 'giua': giua.get('buoc'),
          'sau': {k_: sau.get(k_) for k_ in ('W40001', 'buoc', 'W40015')}, 'rl_truoc': rl0, 'rl_sau': rl1})
    # ---- KB11 / P20: dừng board khi đang rang
    if not bo.doc('W40001'):
        bo.cham(*tam(L['start']), cho=2.0)
        toi_nap(B, tay=True)
    time.sleep(5.0)
    B.canh['bat'] = False
    s = M._S['sys']
    m0 = bo.doc_nhieu(('W40001', 'W40082', 'W40083', 'W40069', '$970'))
    B.log('KB11: dừng board ảo khi đang rang %s' % m0)
    s.fw.kill()
    t0 = time.time()
    co, mau, giay = None, 0, []
    while time.time() - t0 < 6.0:
        v = bo.doc('$970')
        mau += 1
        giay.append(bo.doc('W40069'))
        if v and co is None:
            co = round(time.time() - t0, 2)
            time.sleep(0.3)
            B.anh('kb11_1_lop-mat-ket-noi')
        time.sleep(0.1)
    chu_ky = round(6.0 / max(1, mau), 3)
    kq['KB11_dang-rang'] = {'truoc': m0, 'co_970_sau_s': co, 'so_lan_doc': mau, 'chu_ky_doc_s': chu_ky, 'giay_rang_cuoi': giay[-1:]}
    kiem('P20', 'KB11 dừng board khi đang rang: cờ $970 = 1 sau ≤ 3 s (đọc mỗi %.2f s) và lớp "MẤT KẾT NỐI BOARD" hiện' % chu_ky,
         m0['W40082'] > 0 and co is not None and co <= 3.0 and chu_ky <= 0.2, kq['KB11_dang-rang'])
    can = B.canh
    kiem('P20', 'không báo nhầm khi board chạy: %d lần đọc $970 (chu kỳ 0,2 s) lúc đang rang có board, %d lần = 1' % (can['mau'], len(can['co1'])),
         can['mau'] > 50 and not can['co1'], can['co1'][:10])
    # ---- P19: bật lại board ảo — firmware khởi động với HMI đang START = 1
    import run_system
    tr = bo.doc_nhieu(('W40001', 'W40151', 'W40002', 'W40007', 'W40008', 'W40012'))
    s.fw = subprocess.Popen([run_system.FW_EXE], cwd=run_system.FW_DIR, stdout=s.fw_log, stderr=subprocess.STDOUT)
    time.sleep(15.0)
    sau_b = B.trang_thai(('W40002', 'W40007', 'W40012'))
    B.anh('kb11_2_board-bat-lai')
    rl = (sau_b.get('fw') or {}).get('rl') or {}
    kq['P19_board_bat_lai'] = {'HMI_truoc': tr, 'sau_15s': sau_b}
    kiem('P19', 'bật lại board ảo khi HMI còn START = 1: ghi nhận cơ cấu firmware bật lại (quyết FW-02 mục 4)', None,
         {'rl': rl, 'flame': (sau_b.get('fw') or {}).get('flame'), 'W40001': sau_b.get('W40001'), 'buoc': sau_b.get('buoc'), '$970': sau_b.get('$970')})
    kiem('P19', 'sau khi board nối lại: cờ mất kết nối tự tắt ($970 = 0) khi giây rang chạy lại hoặc mẻ đã dừng',
         sau_b.get('$970') == 0, sau_b.get('$970'))
    # ---- KB11 khi rảnh
    bo.cham(*tam(L['start']), cho=2.0) if bo.doc('W40001') else None
    B.cho(lambda: bo.doc('W40001') == 0, 20, 'mẻ dừng')
    time.sleep(3.0)
    s.fw.kill()
    time.sleep(4.0)
    v = bo.doc('$970')
    B.anh('kb11_3_dung-board-khi-ranh')
    kq['KB11_ranh'] = {'$970_sau_4s': v}
    kiem('P20', 'KB11 dừng board khi rảnh: chờ FW-02 (nhịp tim board) — HMI hiện chưa biết, $970 = %s' % v, None, kq['KB11_ranh'])
    return kq


if __name__ == '__main__':
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'het'
    ok = True
    if lenh in ('tinh', 'het'):
        ok = tinh() and ok
    if lenh in ('hmi', 'het'):
        KQ.clear()
        ok = hmi() and ok
    if lenh in ('board', 'het'):
        KQ.clear()
        ok = board() and ok
    sys.exit(0 if ok else 1)
