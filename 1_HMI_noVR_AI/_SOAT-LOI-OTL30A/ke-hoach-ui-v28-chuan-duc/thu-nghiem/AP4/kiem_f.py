# -*- coding: utf-8 -*-
"""L46 đợt F trên HMIApp — bản AP4F (dung_AP4F.json). Chỉ ĐO.
  1. ô gương: ở 5 trạng thái phủ mọi cờ HMI cả 0 lẫn 1, $9(20+n) đọc lại PHẢI bằng {Link2}1@Bn (macro nền + đồng hồ chạy thật)
  2. khoá theo ô gương: START 2:10 ($923), gas + 2:126 ($933), chế độ 2:5 ($932), nhiệt nạp 6:326 ($928) — khoá thì chạm không ghi,
     mở thì chạm ghi được
  3. đèn "Locked by controller" 12:242 (đèn trong suốt chỉ chữ, đọc coil board B6): B6 = 1 hiện chữ, B6 = 0 mất
HMIApp KHÔNG lộ lỗi coil Link2 của panel thật (L46) — bài này chỉ chứng minh logic ô gương đúng; khoá thật phải thử ở xưởng.
    python kiem_f.py   -> thu-nghiem/AP4/kiem-F/ket-qua.json + ảnh"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402  (nạp đường dẫn mcp-dpa, chay_T, ui_kit)
import ui_guard2 as G  # noqa: E402
import ui_macro28 as MC  # noqa: E402

C, T3, t_exact = KB.C, KB.T3, KB.t_exact
kiem, tam, man, go, PHIM = KB.kiem, KB.tam, KB.man, KB.go, KB.PHIM
BAN_PHIM = (250, 200, 720, 500)                               # vùng bàn phím số mặc định (PHIM của kiem_be)
VAO = ('W40001', 'W40023', 'W40119', 'W40008', 'W40015', 'W40082', 'W40083', 'W40070', '$M47')
TRANG_THAI = (   # mỗi cờ HMI có mặt ở cả 0 lẫn 1 qua 5 trạng thái (đặc tả C5-nen-L46 + khối đồng hồ v26)
    (0, 1, 0, 0, 1, 0, 0, 0, 0),     # rảnh, tự động chưa nạp: B3 (B15), B5, B8, B11
    (0, 0, 0, 1, 2, 0, 0, 1, 1),     # rảnh, thường có ô hồ sơ, gas hồ sơ: B3 (B16), B13, B18, B10
    (1, 1, 0, 0, 2, 1, 0, 0, 0),     # đang mẻ tự động đã nạp chưa xả: B12, B13, B14, B17
    (1, 0, 1, 0, 1, 0, 1, 1, 1),     # đang mẻ thường đã xả: B12, B19
    (0, 1, 1, 0, 1, 0, 0, 0, 0),     # rảnh, tự động đã nạp hồ sơ: B3 = 0
)


def doc(a):
    return C.doc(a)[0]


def dat(tt, cho=3.0):
    for a, v in zip(VAO, tt):
        C.ghi(a, v)
    time.sleep(cho)                                           # macro đồng hồ (B8, B10, B11) chạy theo nhịp giây


def guong():
    sai, co1 = [], set()
    for n in MC.CO_HMI_L46:
        b, s = doc('B%d' % n), doc('$%d' % (920 + n))
        if b:
            co1.add(n)
        if b != s:
            sai.append(('B%d' % n, b, '$%d' % (920 + n), s))
    return sai, co1


def phan_guong():
    da1 = set()
    for i, tt in enumerate(TRANG_THAI):
        dat(tt)
        sai, co1 = guong()
        da1 |= co1
        kiem('trạng thái %d %s: ô gương = cờ gốc' % (i + 1, dict(zip(VAO, tt))), not sai, sai or sorted(co1))
    kiem('qua 5 trạng thái, cờ từng lên 1: %s' % sorted(da1), {3, 5, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19} <= da1, sorted(da1))


def cham_pt(S, sid, pid, cho=1.5):
    C.cham(*tam(S['el'][(sid, pid)]['hop']), cho=cho)


def phan_khoa(S, ra):
    # START 2:10 (khoá $923 = B3)
    man(2, 2.0)
    C.ghi('W40151', 0)
    dat(TRANG_THAI[0])
    k = doc('$923')
    cham_pt(S, '2', '10')
    kiem('START khi $923 = %s (tự động chưa nạp): chạm không bật, W40151 = %s' % (k, doc('W40151')), k == 1 and doc('W40151') == 0)
    dat(TRANG_THAI[4])
    k = doc('$923')
    cham_pt(S, '2', '10')
    kiem('START khi $923 = %s (đã nạp hồ sơ): chạm bật, W40151 = %s' % (k, doc('W40151')), k == 0 and doc('W40151') == 1)
    C.ghi('W40151', 0)
    C.ghi('W40001', 0)
    # gas + 2:126 (khoá $933 = B13)
    dat(TRANG_THAI[1])
    C.ghi('$M36', 55)
    time.sleep(0.8)
    k = doc('$933')
    C.chup(ra, 'f_gas_khoa')
    cham_pt(S, '2', '126')
    kiem('gas + khi $933 = %s (W40015 = 2): $M36 giữ %s' % (k, doc('$M36')), k == 1 and doc('$M36') == 55)
    C.ghi('W40015', 1)
    time.sleep(2.0)
    k = doc('$933')
    cham_pt(S, '2', '126')
    kiem('gas + khi $933 = %s (W40015 = 1): $M36 55 -> %s' % (k, doc('$M36')), k == 0 and doc('$M36') != 55)
    # chế độ 2:5 (khoá $932 = B12)
    dat(TRANG_THAI[3])
    w0, k = doc('W40023'), doc('$932')
    C.chup(ra, 'f_che-do_khoa')
    cham_pt(S, '2', '5')
    kiem('chế độ khi $932 = %s (đang có mẻ): W40023 giữ %s -> %s' % (k, w0, doc('W40023')), k == 1 and doc('W40023') == w0)
    C.ghi('W40001', 0)
    time.sleep(2.0)
    w0, k = doc('W40023'), doc('$932')
    cham_pt(S, '2', '5')
    kiem('chế độ khi $932 = %s (rảnh): W40023 %s -> %s' % (k, w0, doc('W40023')), k == 0 and doc('W40023') != w0)
    man(2, 1.5)
    # nhiệt nạp 6:326 (khoá $928 = B8, theo W40023 ở macro đồng hồ)
    man(6, 1.5)
    C.ghi('$M23', 1800)
    C.ghi('W40023', 1)
    time.sleep(3.0)
    k = doc('$928')
    a = C.chup(ra, 'f_M23_khoa_truoc')
    cham_pt(S, '6', '326')
    kp = C.hop_khac(a, C.chup(ra, 'f_M23_khoa'), BAN_PHIM)        # không bấm phím khi khoá: chạm rơi xuống ô hồ sơ bên dưới
    kiem('nhiệt nạp khi $928 = %s (tự động): không mở bàn phím (vùng khác %s), $M23 giữ %s' % (k, kp, doc('$M23')),
         k == 1 and kp is None and doc('$M23') == 1800)
    C.ghi('W40023', 0)
    time.sleep(3.0)
    k = doc('$928')
    cham_pt(S, '6', '326')
    C.chup(ra, 'f_M23_mo')
    go('195')
    kiem('nhiệt nạp khi $928 = %s (thường): nhập 195 -> $M23 = %s' % (k, doc('$M23')), k == 0 and doc('$M23') == 1950)


def phan_den(S, ra):
    hop = S['el'][('12', '242')]['hop']
    man(12, 1.5)
    C.ghi('B6', 0)
    time.sleep(1.5)
    a = C.chup(ra, 'f_12_B6-0')
    C.ghi('B6', 1)
    time.sleep(1.5)
    b = C.chup(ra, 'f_12_B6-1')
    C.ghi('B6', 0)
    time.sleep(1.5)
    c = C.chup(ra, 'f_12_B6-0b')
    kh = C.hop_khac(a, b, tuple(hop))
    kiem('đèn 12:242 "Locked by controller": B6 = 1 hiện chữ (vùng khác %s), B6 = 0 mất' % (kh,),
         kh is not None and C.hop_khac(a, c, tuple(hop)) is None, kh)


def main():
    ban = sys.argv[1] if len(sys.argv) > 1 else 'F'             # L47: chạy lại trên bản dựng sau (vd 'G')
    dung = json.load(open(HERE + '/dung_AP4%s.json' % ban, encoding='utf-8'))
    ra = HERE + '/kiem-F' + ('' if ban == 'F' else '-tren-%s' % ban)
    os.makedirs(ra, exist_ok=True)
    S, _ = G.chup(dung['ban'])
    b = t_exact.dpa_build(dung['ban'])
    kiem('DIAScreen dịch được', bool(b.get('build')), {k: b.get(k) for k in ('build', 'loi', 'sap_khi_dong') if k in b})
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        man(2, 2.5)
        for a_, v_ in T3.NEN:
            C.ghi(a_, v_)
        time.sleep(1.0)
        for f in (lambda: phan_guong(), lambda: phan_khoa(S, ra), lambda: phan_den(S, ra)):
            try:
                f()
            except Exception as e:
                kiem('phần chạy hết', False, repr(e))
    finally:
        C.tat()
    json.dump(KB.KQ, open(ra + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KET QUA dot F: %d/%d dat' % (sum(1 for x in KB.KQ if x['dat']), len(KB.KQ)))


if __name__ == '__main__':
    main()
