# -*- coding: utf-8 -*-
"""09/10/2026 tối (chủ máy về nhà, không có panel / board): kiểm TOÀN BỘ tài khoản PIN (Z16 + Z17) trên bộ mô phỏng HMIApp.
    python thu_tai_khoan_emu.py <build> <thư mục ảnh>
Mỗi bài in DAT / LOI; ảnh từng bước vào thư mục. $M ở trạng thái riêng '_thu_tai_khoan' (không đụng $M máy thật).
Nhóm bài: T1–T9 đăng nhập / vai / đổi PIN / điều hướng · T13 bảng người dùng (gõ thật trên màn) · T10 + T14 khoá 5 lần sai, giữ qua
mất điện · T11 mã gọi OTL · T15 PIN tạm phải đổi ngay · T12 giữ qua mất điện · T16 nhật ký theo người (mã 9000 + loại × 16 + người)."""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
sys.path.insert(0, 'F:/Project/112_Quanly/tai-khoan-hmi')
import t_emu as E  # noqa: E402
import ma_mo_otl as MM  # noqa: E402

BUILD, RA = sys.argv[1], sys.argv[2]
os.makedirs(RA, exist_ok=True)
KQ, NK = [], []
MAY = 'BAN-THU-0910'
# bàn phím số bật lên của ô nhập 6.1 (đo trên ảnh t1_ban-phim.png)
PHIM = {'1': (312, 252), '2': (412, 252), '3': (512, 252), '4': (312, 322), '5': (412, 322), '6': (512, 322), '7': (312, 390),
        '8': (412, 390), '9': (512, 390), '0': (412, 460), 'ENT': (662, 460), 'CLR': (662, 390)}
O_PIN = (684, 383)                 # Z19: thẻ đăng nhập dời phải 180 px (bảng thương hiệu bên trái)
THE = [(8, 228), (349, 228), (690, 228), (8, 370), (349, 370)]


def o_vai(n):
    x0, y0 = THE[(n - 1) // 2]
    return x0 + 106, y0 + 8 + ((n - 1) % 2) * 62 + 28


def o_pin(n):
    x0, y0 = THE[(n - 1) // 2]
    return x0 + 235, y0 + 8 + ((n - 1) % 2) * 62 + 28


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:200]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def rd(a, n=1):
    v = E.emu_read('$%d' % a, n)['values']
    return v[0] if n == 1 else v


def wr(a, v):
    E.emu_write('$%d' % a, [v])


def W(n):
    return E.emu_read('W%d' % n, 1)['values'][0]


def cham(x, y, cho=1.0):
    E.emu_tap(x, y)
    time.sleep(cho)


def chup(ten):
    p = '%s/%s.png' % (RA, ten)
    E.emu_shot(p)
    return p


def bat(moi=True):
    E.emu_start(build=BUILD, state='_thu_tai_khoan', fresh_state=moi, m_profile=True if moi else False)
    time.sleep(22)


def go(o, so, cho=1.6):
    """Gõ THẬT: chạm ô, CLR, từng chữ số, ENT."""
    cham(o[0], o[1], cho=1.5)
    cham(*PHIM['CLR'], cho=0.3)
    for ch in str(so):
        cham(*PHIM[ch], cho=0.3)
    cham(*PHIM['ENT'], cho=cho)


def nhap(pin, cho=4.0):
    """Nhập PIN bằng cách ghi ô $955 (nhanh); T3 nhập bằng chạm thật."""
    wr(955, pin)
    time.sleep(cho)


def dang_xuat():
    wr(958, 1)
    time.sleep(4.0)


def co():
    v = rd(950, 10)
    return {'dn': v[0], 'chu': v[1], 'nguoi': v[2], 'vai': v[6], 'sai': v[7], 'tb': v[9], 'cn': rd(926), 'khoa_cd': rd(927)}


def sk():
    """(mã sự kiện tài khoản gần nhất, tổng số) — Lua ghi $861 / $862 song song với thẻ nhớ USB."""
    return rd(861), rd(862)


def nk(ten, ma_mong):
    ma, n = sk()
    NK.append((ten, ma_mong, ma, n))
    kiem('T16 nhật ký: %s -> mã %d' % (ten, ma_mong), ma == ma_mong, 'đọc %d, tổng %d' % (ma, n))


def mo_accounts():
    cham(51, 557, cho=2.2)
    cham(475, 43, cho=2.2)


def ve():
    cham(51, 43, cho=2.2)


def t1():
    c = co()
    chup('t1_khoi-dong')
    kiem('T1 khởi động: chưa đăng nhập, màn Login hiện', c['dn'] == 0 and c['nguoi'] == 0, c)
    cham(*O_PIN, cho=2.0)
    chup('t1_ban-phim')
    cham(*PHIM['CLR'], cho=0.3)
    cham(*PHIM['ENT'], cho=1.0)


def t2():
    nhap(9999)
    c = co()
    chup('t2_sai-pin')
    kiem('T2 PIN sai 9999: không vào, báo sai, đếm 1 lần', c['dn'] == 0 and c['tb'] & 1 == 1 and c['sai'] == 1, c)
    nk('sai PIN', 9000 + 3 * 16)


def t3():
    go(O_PIN, 1111, cho=1.0)
    time.sleep(4.0)
    c = co()
    chup('t3_cong-nhan')
    kiem('T3 gõ PIN 1111 bằng bàn phím: người 2, vai công nhân', (c['dn'], c['chu'], c['nguoi'], c['cn']) == (1, 0, 2, 1), c)
    kiem('T3b công nhân: máy tự chuyển AUTO (W40023 = 1), khoá đổi chế độ', W(40023) == 1 and c['khoa_cd'] == 1, W(40023))
    kiem('T3c đếm sai về 0 sau khi vào đúng', c['sai'] == 0 and c['tb'] == 0, c)
    kiem('T3d web đọc được người đang đăng nhập ($839 = 2)', rd(839) == 2, rd(839))
    nk('đăng nhập người 2', 9000 + 1 * 16 + 2)


def t4():
    cham(788, 440, cho=2.0)
    chup('t4_bam-doi-che-do')
    cham(362, 371, cho=1.0)
    kiem('T4 công nhân bấm nút đổi chế độ -> vẫn AUTO', W(40023) == 1, W(40023))
    E.emu_write('W40023', [0])
    time.sleep(3.0)
    kiem('T4b ép Manual từ ngoài -> macro kéo về AUTO khi máy rảnh', W(40023) == 1, W(40023))


def t5():
    cham(51, 557, cho=2.0)
    chup('t5_settings-cong-nhan')
    cham(475, 43, cho=2.0)
    chup('t5_accounts-cong-nhan')
    # công nhân chạm vào chỗ ô PIN của người 1 (bảng đang ẩn) -> không được mở bàn phím
    cham(*o_pin(1), cho=1.5)
    chup('t5_cong-nhan-cham-bang-an')
    cham(*PHIM['CLR'], cho=0.3)
    cham(*PHIM['ENT'], cho=1.0)
    ve()


def doi_pin(cu, moi, lai):
    wr(850, cu)
    wr(851, moi)
    wr(852, lai)
    wr(853, 1)
    time.sleep(4.0)
    return rd(854)


def t6():
    r = doi_pin(1111, 3333, 3333)
    kiem('T6 công nhân đổi PIN 1111 -> 3333: báo OK', r == 1, r)
    nk('người 2 tự đổi PIN', 9000 + 5 * 16 + 2)
    dang_xuat()
    c = co()
    chup('t6_sau-dang-xuat')
    kiem('T6b đăng xuất -> về màn Login', c['dn'] == 0 and c['nguoi'] == 0, c)
    nk('đăng xuất người 2', 9000 + 2 * 16 + 2)
    nhap(1111)
    kiem('T6c PIN cũ 1111 không còn dùng được', co()['dn'] == 0, co())
    nhap(3333)
    c = co()
    kiem('T6d PIN mới 3333 vào được, vẫn là người 2', (c['dn'], c['nguoi']) == (1, 2), c)
    mo_accounts()                                # Z32: đăng xuất bằng NÚT trên màn Tài khoản (bấm thật), như người dùng
    cham(640, 43, cho=4.0)
    kiem('T6e bấm Đăng xuất trên màn Tài khoản -> về màn đăng nhập', co()['dn'] == 0, co())
    nhap(3333)
    cham(51, 557, cho=2.2)
    kiem('T6f vào lại rồi bấm Cài đặt MỘT lần -> mở ngay ($10 = 1, panel thật LO34 phải bấm 2 lần)', rd(10) == 1, rd(10))
    ve()


def t7():
    kiem('T7a PIN hiện tại sai -> mã 2', doi_pin(1234, 4444, 4444) == 2)
    kiem('T7b PIN mới không khớp -> mã 4', doi_pin(3333, 4444, 4445) == 4)
    kiem('T7c PIN mới ngắn (999) -> mã 4', doi_pin(3333, 999, 999) == 4)
    kiem('T7d PIN mới trùng người khác (2026) -> mã 8', doi_pin(3333, 2026, 2026) == 8)
    dang_xuat()
    nhap(3333)
    kiem('T7e sau 4 lần đổi hỏng PIN vẫn là 3333', co()['nguoi'] == 2, co())
    dang_xuat()


def t8():
    nhap(2026)
    c = co()
    time.sleep(1)
    chup('t8_chu-xuong-man-rang')
    kiem('T8 PIN 2026: người 1, vai chủ xưởng, không che', (c['dn'], c['chu'], c['nguoi'], c['cn']) == (1, 1, 1, 0), c)
    kiem('T8c thông báo đổi PIN của người trước đã xoá ($854 = 0)', rd(854) == 0, rd(854))
    E.emu_write('W40023', [0])
    time.sleep(3.0)
    kiem('T8b chủ xưởng: Manual giữ nguyên (không ép AUTO)', W(40023) == 0, W(40023))
    cham(51, 557, cho=2.0)
    chup('t8_settings-chu-xuong')
    cham(475, 43, cho=2.0)
    chup('t8_accounts-chu-xuong')
    ve()


def t9():
    cham(51, 557, cho=2.2)
    ve()
    kiem('T9 Settings -> Operate: ô $10 về 0', rd(10) == 0, rd(10))
    cham(51, 557, cho=2.2)
    chup('t9_settings-lan-2')
    kiem('T9b bấm Settings lần nữa: mở ngay ($10 = 1)', rd(10) == 1, rd(10))
    cham(475, 43, cho=2.2)
    ve()
    kiem('T9c Settings -> Account -> Operate: $10 về 0', rd(10) == 0, rd(10))
    cham(51, 557, cho=2.2)
    kiem('T9d bấm Settings: mở ngay', rd(10) == 1, rd(10))
    ve()


def t13():
    """Bảng người dùng — chủ xưởng gõ thật trên màn Accounts."""
    mo_accounts()
    go(o_pin(3), 500)
    time.sleep(1.5)
    chup('t13_pin-ngan')
    kiem('T13a chủ xưởng đặt PIN người 3 = 500 -> từ chối (bit 0)', rd(855) == 1, rd(855))
    nk('bảng bị từ chối (người 3)', 9000 + 11 * 16 + 3)
    time.sleep(6.5)
    kiem('T13b dòng báo tự tắt sau 6 s', rd(855) == 0, rd(855))
    go(o_pin(3), 3333)
    time.sleep(1.5)
    chup('t13_pin-trung')
    kiem('T13c PIN người 3 = 3333 (trùng người 2) -> từ chối (bit 1)', rd(855) == 2, rd(855))
    go(o_vai(1), 1)
    time.sleep(1.5)
    chup('t13_ha-chu-xuong-cuoi')
    c = co()
    kiem('T13d hạ vai chủ xưởng CUỐI CÙNG (người 1) -> từ chối (bit 2), vẫn là chủ xưởng', rd(855) == 4 and c['chu'] == 1, (rd(855), c))
    time.sleep(6.5)
    go(o_pin(3), 4444)
    time.sleep(1.5)
    kiem('T13e PIN người 3 = 4444 hợp lệ -> nhận, không báo', rd(855) == 0, rd(855))
    nk('chủ xưởng đổi PIN người 3', 9000 + 8 * 16 + 3)
    go(o_pin(4), 5555)
    go(o_vai(4), 2)
    time.sleep(1.5)
    nk('chủ xưởng đổi vai người 4', 9000 + 9 * 16 + 4)
    chup('t13_them-nguoi-4')
    ve()
    dang_xuat()
    nhap(2222)
    kiem('T13f PIN cũ 2222 của người 3 hết hiệu lực', co()['dn'] == 0, co())
    nhap(4444)
    c = co()
    kiem('T13g PIN mới 4444 -> người 3, công nhân', (c['nguoi'], c['cn']) == (3, 1), c)
    dang_xuat()
    nhap(5555)
    c = co()
    kiem('T13h người 4 mới thêm: PIN 5555, chủ xưởng', (c['nguoi'], c['chu']) == (4, 1), c)
    mo_accounts()
    go(o_vai(1), 1)
    time.sleep(1.5)
    kiem('T13i có 2 chủ xưởng -> hạ người 1 xuống công nhân ĐƯỢC', rd(855) == 0, rd(855))
    go(o_vai(3), 0)
    time.sleep(1.5)
    chup('t13_sau-sua')
    go(o_vai(1), 2)
    time.sleep(1.5)
    ve()
    dang_xuat()
    nhap(4444)
    kiem('T13j người 3 bị tắt (vai 0): PIN đúng cũng không vào', co()['dn'] == 0, co())
    nhap(2026)
    c = co()
    kiem('T13k người 1 trả lại vai chủ xưởng: vào bình thường', (c['nguoi'], c['chu']) == (1, 1), c)
    dang_xuat()


def t10():
    for _ in range(5):
        nhap(7777, cho=2.5)
    c = co()
    chup('t10_khoa')
    kiem('T10 sai 5 lần -> khoá (thông báo bit 1)', c['sai'] >= 5 and c['tb'] & 2 == 2, c)
    nk('bị khoá 5 phút', 9000 + 4 * 16)
    nhap(2026)
    kiem('T10b đang khoá: PIN đúng cũng không vào', co()['dn'] == 0, co())
    kiem('T10c Lua đếm giây khoá ($859 trong 1..300)', 0 < rd(859) <= 300, rd(859))


def t14():
    """Bộ đếm sai giữ qua mất điện: tắt / bật lại vẫn khoá, đếm lại đủ 5 phút."""
    E.emu_stop()
    time.sleep(3)
    bat(moi=False)
    time.sleep(4)
    c = co()
    chup('t14_bat-lai-van-khoa')
    kiem('T14 tắt / bật máy khi đang khoá: vẫn khoá (bộ đếm ở $M)', c['sai'] >= 5 and c['tb'] & 2 == 2, c)
    nhap(2026)
    kiem('T14b sau bật lại PIN đúng vẫn bị chặn', co()['dn'] == 0, co())
    kiem('T14c bật lại vẫn đếm giây khoá ($859 trong 1..30, Z34)', 1 <= rd(859) <= 30, rd(859))
    t0 = time.time()
    while rd(859) > 0 and time.time() - t0 < 45:   # Z34: khoá 30 s -> chờ thật
        time.sleep(2)
    time.sleep(3.0)
    c = co()
    kiem('T14d hết 30 s: bộ đếm về 0', c['sai'] == 0 and c['tb'] == 0, (round(time.time() - t0), c))
    E.emu_write('W40001', [1])                   # Z34: đang có mẻ -> sai 5 lần KHÔNG khoá, PIN đúng vào ngay
    time.sleep(2.0)
    for _ in range(5):
        nhap(7777, cho=2.5)
    nhap(2026)
    c = co()
    kiem('T14e đang có mẻ: sai 5 lần vẫn vào được bằng PIN đúng', (c['dn'], c['nguoi']) == (1, 1) and c['tb'] & 2 == 0, c)
    dang_xuat()
    E.emu_write('W40001', [0])
    time.sleep(2.0)


def t11():
    for _ in range(5):                           # khoá lại rồi mới gọi OTL (tình huống thật)
        nhap(7777, cho=2.5)
    cham(956, 562, cho=2.5)
    time.sleep(2.0)
    hi, lo = rd(864), rd(865)
    chup('t11_ma-thu')
    kiem('T11 Forgot PIN: hiện mã thử 6 số', rd(863) == 1 and 100 <= hi <= 999, (hi, lo))
    thu = hi * 1000 + lo
    mo = MM.ma_mo(MM.bi_mat(MAY), thu)
    wr(866, (mo // 1000 + 1) % 1000)
    wr(867, mo % 1000)
    wr(868, 1)
    time.sleep(3.0)
    chup('t11_ma-sai')
    kiem('T11b mã mở SAI -> báo sai, PIN không đổi', rd(869) == 2, rd(869))
    nk('sai mã OTL', 9000 + 7 * 16)
    wr(866, mo // 1000)
    wr(867, mo % 1000)
    wr(868, 1)
    time.sleep(4.0)
    tam = rd(858)
    chup('t11_ma-dung')
    kiem('T11c mã mở ĐÚNG (tool OTL tính) -> PIN tạm 4 số, xoá khoá', rd(869) == 4 and 1000 <= tam <= 9999 and rd(957) == 0, (rd(869), tam))
    nk('khôi phục bằng mã OTL', 9000 + 6 * 16 + 1)
    return tam


def t15(tam):
    """PIN tạm phải đổi ngay."""
    time.sleep(2.0)
    chup('t15_sau-ma-dung')
    kiem('T15a mã đúng: ô Mã OTL tự đóng ($863 = 0), dòng PIN tạm hiện ($869 = 4)', (rd(863), rd(869)) == (0, 4), (rd(863), rd(869)))
    go(O_PIN, tam, cho=6.0)                      # Z31: gõ THẬT trên bàn phím (panel thật 10/10: ô PIN bị ẩn khi ô Mã OTL còn mở)
    c = co()
    chup('t15_vao-bang-pin-tam')
    kiem('T15 đăng nhập bằng PIN tạm: người 1, chủ xưởng', (c['dn'], c['chu'], c['nguoi']) == (1, 1, 1), c)
    kiem('T15b cờ phải đổi PIN bật ($929 = 1), màn Accounts tự mở', rd(929) == 1 and rd(856) == 1, (rd(929), rd(856)))
    ve()                                         # bấm Operate: bị khoá
    cham(51, 557, cho=2.0)                       # bấm Settings thanh dưới: bị khoá
    chup('t15_bam-roi-di')
    kiem('T15c bấm Operate / Settings: không rời được ($10 vẫn 0)', rd(10) == 0, rd(10))
    r = doi_pin(tam, 6666, 6666)
    time.sleep(2.0)
    chup('t15_sau-doi')
    kiem('T15d đổi PIN tạm -> 6666: OK, cờ phải đổi tắt', r == 1 and rd(929) == 0, (r, rd(929)))
    ve()
    cham(51, 557, cho=2.2)
    kiem('T15e sau khi đổi: rời màn và mở Settings bình thường', rd(10) == 1, rd(10))
    ve()
    dang_xuat()
    nhap(2026)
    kiem('T15f PIN chủ xưởng cũ 2026 hết hiệu lực', co()['dn'] == 0, co())
    nhap(tam)
    kiem('T15g PIN tạm hết hiệu lực sau khi đổi', co()['dn'] == 0, co())


def t12():
    E.emu_stop()
    time.sleep(3)
    bat(moi=False)
    c = co()
    chup('t12_sau-mat-dien')
    kiem('T12 tắt / bật lại: phải đăng nhập lại', c['dn'] == 0, c)
    nhap(3333)
    kiem('T12b PIN 3333 của người 2 còn nguyên', co()['nguoi'] == 2, co())
    dang_xuat()
    nhap(6666)
    c = co()
    kiem('T12c PIN 6666 của chủ xưởng còn nguyên, KHÔNG bị ép đổi lại', c['nguoi'] == 1 and rd(929) == 0, (c, rd(929)))
    dang_xuat()
    nhap(5555)
    kiem('T12d người 4 (thêm trong phiên trước) còn nguyên', co()['nguoi'] == 4, co())


def main():
    try:
        bat(moi=True)
        t1(); t2(); t3(); t4(); t5(); t6(); t7(); t8(); t9(); t13(); t10(); t14()
        tam = t11()
        t15(tam)
        t12()
    finally:
        try:
            E.emu_stop()
        except Exception:  # noqa: BLE001
            pass
        json.dump({'kq': KQ, 'nhat_ky': NK}, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('KET QUA tai khoan PIN: %d/%d dat' % (sum(1 for x in KQ if x['dat']), len(KQ)), flush=True)


if __name__ == '__main__':
    main()
