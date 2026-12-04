# -*- coding: utf-8 -*-
"""SOI BẢN DỰNG bằng ĐIỂM ẢNH trên máy mô phỏng (12/10/2026) — gộp các bài soi tạm của đợt LO62..LO68 thành một bài thường trực.

    python soi_ban_dung_emu.py <thư mục bản biên dịch> <thư mục ảnh>

Vì sao: 4 bản dựng liền (LO62..LO67) mang chữ 'Gas shuts off' và mã cảnh báo tối trên nền đỏ, tấm che hở viền 1 px, nút gạt nhoè…
mà 8 bài thử chức năng đều ĐẠT — chúng chỉ đọc ô nhớ, không ai nhìn điểm ảnh ở các TRẠNG THÁI ít gặp. Bài này đi qua 5 trạng
thái và ở mỗi trạng thái (1) đo vài điểm ảnh đã từng sai, (2) chạy soi tương phản chữ `emu/soi_chu.py` trên cả màn.
Tiết kiệm token: bài tự kết luận DAT / LOI bằng số; ảnh chỉ để mở khi có LOI (tờ ghép *_yeu.png của các hộp chữ yếu).

  L  Lua sống ($515 ≠ 0, $510 tăng)
  K  thẻ số-tại-con-trỏ có icon con trỏ (Z11) — không lẫn với số đang đo
  G  gợi ý đồ thị trống: ẩn lúc khởi động, hiện sau Start khi chưa ghi (Z44, $816)
  S  nút Stop lúc có mẻ: dòng hậu quả chữ trắng, không còn chấm (Z46)
  C  cảnh báo nghiêm trọng chờ xác nhận: mã chữ trắng trên ô đỏ, icon chớp cùng màu nền (Z45, Z46b), xác nhận xong về xám
  P  bảng Phụ trợ: nền / mặt thẻ đúng màu V7, núm trắng tinh, bật = rãnh đỏ, viền trung tính (Z47)
  H  màn Hồ sơ của thợ: tấm che không lộ viền / chữ ở mép trái (CHE_HO_SO)
  T  tương phản chữ ≥ 3 : 1 ở mỗi trạng thái (phần tử đang ẩn được bỏ theo bit thật)
"""
import json
import os
import sys
import time

from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
import t_emu as E  # noqa: E402
import soi_chu  # noqa: E402

BUILD, RA = sys.argv[1], sys.argv[2]
os.makedirs(RA, exist_ok=True)
DPA = json.load(open(os.path.join(BUILD, 'stamp.json'), encoding='utf-8'))['dpa']
KQ = []
DA, DA_NHAT, DO = (231, 229, 228), (245, 245, 244), (185, 28, 28)


def kiem(ten, dat, ct=''):
    KQ.append(bool(dat))
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % (ct,)) if ct != '' else ''), flush=True)


def rd(a):
    return E.emu_read(a, 1)['values'][0]


def shot(ten):
    p = '%s/%s.png' % (RA, ten)
    E.emu_shot(p)
    return Image.open(p).convert('RGB')


def trang(im, hop, nguong=235):
    x0, y0, x1, y1 = hop
    return sum(1 for x in range(x0, x1) for y in range(y0, y1) if min(im.getpixel((x, y))) >= nguong)


def toi(im, hop, nguong=140):
    x0, y0, x1, y1 = hop
    return sum(1 for x in range(x0, x1) for y in range(y0, y1) if max(im.getpixel((x, y))) < nguong)


def gan(a, b, sai=3):
    return all(abs(x - y) <= sai for x, y in zip(a, b))


def doc_bit(dia_chi):
    a = dia_chi.strip().split('@')[-1].upper()
    if a.startswith('$') and '.' in a:
        o, b = a[1:].split('.')
        return (rd('$' + o) >> int(b)) & 1
    if a.startswith('B'):
        return int(rd(a))
    raise ValueError(dia_chi)


def tuong_phan(ten, sid):
    """Soi tương phản chữ của màn sid ở trạng thái hiện tại; LOI thì có tờ ghép <ten>_yeu.png."""
    r = soi_chu.soi('%s/%s.png' % (RA, ten), DPA, sid, 3.0, '%s/%s_yeu.png' % (RA, ten), doc_bit)
    kiem('T %s (màn %d): %d hộp chữ, không hộp nào tương phản < 3 : 1' % (ten, sid, r['so_hop']), not r['yeu'],
         [(v['ti_le'], v['nen'], v['muc'], v['hop'], v['phan_tu'][:1]) for v in r['yeu'][:4]])


E.emu_start(build=BUILD, state='_thu_tai_khoan', fresh_state=True, m_profile=True)
time.sleep(22)
try:
    E.emu_write('$955', [2026])                       # chủ xưởng
    time.sleep(5)
    s0 = rd('$510')
    time.sleep(2)
    kiem('L0 Lua chạy', rd('$515') != 0 and rd('$510') != s0, (rd('$515'), s0, rd('$510')))
    # ---- A. máy rảnh
    kiem('G0 khởi động: $816 = 0', rd('$816') == 0, rd('$816'))
    im = shot('a_ranh')
    kiem('G0 ảnh: không có chữ gợi ý giữa đồ thị', sum(1 for x in range(200, 520) if max(im.getpixel((x, 330))) < 120) == 0)
    kiem('K0 thẻ con trỏ có icon ở đầu', toi(im, (738, 483, 762, 507)) > 25, toi(im, (738, 483, 762, 507)))
    kiem('K1 ba cặp số vẫn hiện sau icon', toi(im, (768, 486, 1012, 504)) > 150, toi(im, (768, 486, 1012, 504)))
    tuong_phan('a_ranh', 2)
    # ---- B. đang có mẻ
    E.emu_write('W40001', [1])
    time.sleep(4)
    kiem('G1 sau Start: $816 = 1', rd('$816') == 1 and rd('$835') == 0, (rd('$816'), rd('$835')))
    im = shot('b_co_me')
    kiem('G1 ảnh: có chữ gợi ý', sum(1 for x in range(200, 520) if max(im.getpixel((x, 330))) < 120) > 10)
    kiem('S0 có mẻ ($932 = 1)', rd('$932') % 2 == 1, rd('$932'))
    # Z57 (14/10/2026): nút Bắt đầu 406..476 -> 400..466, chữ dưới lên 10 px; ô soi cũ (y 455..469) dính mép trên thẻ con trỏ (468)
    # Z61 (14/10): nút 858..1016 × 388..454, chữ dưới y 434..446; S2 bỏ 4 px góc bo (nền trắng lọt qua góc là đúng)
    kiem('S1 dòng hậu quả có chữ trắng trên mặt đỏ', trang(im, (866, 432, 1010, 448)) > 30, trang(im, (866, 432, 1010, 448)))
    kiem('S2 không còn chấm trắng ở mép trái nút', trang(im, (858, 394, 872, 448)) == 0, trang(im, (858, 394, 872, 448)))
    tuong_phan('b_co_me', 2)
    E.emu_write('W40001', [0])
    time.sleep(2)
    # ---- C. cảnh báo nghiêm trọng chờ xác nhận
    E.emu_write('$990', [414])
    time.sleep(3)
    kiem('C0 $991 = 1', rd('$991') % 2 == 1, rd('$991'))
    co_icon, mat_icon, lech, da_soi = 0, 0, [], False
    for i in range(10):
        ph = rd('$817')
        im = shot('c_canh_bao' if i == 0 else 'c_%d' % i)
        n_icon = trang(im, (920, 14, 948, 42))
        if ph == 0 and n_icon > 20:
            co_icon += 1
        if ph == 1 and n_icon < 5:
            mat_icon += 1
            lech += [im.getpixel((x, 28)) for x in (924, 932, 944) if im.getpixel((x, 28)) != im.getpixel((915, 28))]
        if i == 0:
            kiem('C1 số mã chữ trắng trên ô đỏ', trang(im, (954, 15, 1008, 41)) > 30, trang(im, (954, 15, 1008, 41)))
            tuong_phan('c_canh_bao', 2)
            da_soi = True
        time.sleep(0.3)
    kiem('C2 icon chớp: thấy cả pha có icon và pha mất icon', co_icon > 0 and mat_icon > 0, (co_icon, mat_icon))
    kiem('C2b pha mất icon: ô đè cùng màu nền ô ⚠', not lech, lech[:2])
    E.emu_write('$990', [0])
    time.sleep(4.5)                                   # ô ⚠ vẽ lại trễ ~1 nhịp macro sau khi $991 về 0 (3 s từng chụp trúng lúc đang đổi)
    im = shot('c_sau_xac_nhan')
    do_ = sum(1 for x in range(914, 1008) for y in range(15, 41) if gan(im.getpixel((x, y)), DO, 30))
    kiem('C3 xác nhận xong: $817 = 0, ô ⚠ hết đỏ, số mã tối trên ô xám', rd('$817') == 0 and do_ == 0 and toi(im, (954, 15, 1008, 41)) > 20,
         (rd('$817'), do_, toi(im, (954, 15, 1008, 41))))
    # ---- D. bảng Phụ trợ
    E.emu_tap(964, 557)
    time.sleep(2.5)
    kiem('P0 bảng Phụ trợ mở ($811 = 1)', rd('$811') == 1, rd('$811'))
    im = shot('d_phu_tro')
    kiem('P1 nền bảng = xám đá', gan(im.getpixel((522, 404)), DA), im.getpixel((522, 404)))
    kiem('P2 mặt thẻ = DA_NHAT', gan(im.getpixel((534, 496)), DA_NHAT), im.getpixel((534, 496)))
    kiem('P3 tắt: núm TRẮNG tinh', gan(im.getpixel((610, 483)), (255, 255, 255), 1), im.getpixel((610, 483)))
    # Z62 (14/10): mép trên nút Chế độ / Bắt đầu (y 388) không ló lên trên bảng Phụ trợ (nền ảnh giãn tới y 384)
    lo = [(x, y) for x in (740, 800, 870, 950, 1010) for y in range(386, 392) if gan(im.getpixel((x, y)), DO, 40)
          or max(im.getpixel((x, y))) < 190]
    kiem('P4 mép nút không ló trên bảng Phụ trợ', not lo, lo[:4])
    tuong_phan('d_phu_tro', 2)
    w0 = rd('W40010')
    x3 = 528 + 2 * 166
    E.emu_tap(x3 + 76, 483)                           # thẻ Tách đá
    time.sleep(2.0)
    im = shot('d_phu_tro_bat')
    kiem('P5 bấm thẻ Tách đá: W40010 đổi', rd('W40010') != w0, (w0, rd('W40010')))
    kiem('P6 bật: rãnh ĐỎ OTL', gan(im.getpixel((x3 + 152 - 12 - 36, 475)), DO, 4), im.getpixel((x3 + 152 - 12 - 36, 475)))
    kiem('P7 bật: viền thẻ trung tính (không viền đỏ)', all(not gan(im.getpixel((x3, y)), DO, 30) for y in (450, 470)))
    tuong_phan('d_phu_tro_bat', 2)
    E.emu_tap(x3 + 76, 483)
    time.sleep(1.5)
    E.emu_tap(964, 557)
    time.sleep(1.5)
    kiem('P8 đóng bảng, Tách đá trả về như cũ', rd('$811') == 0 and rd('W40010') == w0, (rd('$811'), rd('W40010')))
    # ---- E. màn Hồ sơ của thợ
    E.emu_write('$955', [1111])
    time.sleep(5)
    E.emu_tap(151, 557)
    time.sleep(3)
    im = shot('e_ho_so_tho')
    lo = [y for y in range(150, 405) if im.getpixel((732, y)) != im.getpixel((800, 300))]
    kiem('H0 mép trái tấm che không lộ viền / chữ', len(lo) == 0, lo[:6])
    tuong_phan('e_ho_so_tho', 6)
finally:
    # 06/11/2026 (chu may: "lúc nào vừa mở máy lên cũng lỗi 414"): bài này GHI $990 = 414 để thử ô cảnh báo,
    # trạng thái mô phỏng được lưu lại nên lần mở sau panel ảo hiện ngay huy hiệu 414 như máy đang lỗi.
    # Dọn ô chốt cảnh báo + mã cũ + pha chớp trước khi tắt, để bản mô phỏng mở lên là sạch.
    try:
        for _o, _v in (('$990', 0), ('$943', 0), ('$991', 0), ('$817', 0)):
            E.emu_write(_o, [_v])
        time.sleep(1)
    except Exception as _e:
        print('khong don duoc o canh bao: %s' % _e, flush=True)
    E.emu_stop()
    print('KET QUA soi ban dung: %d/%d dat' % (sum(KQ), len(KQ)), flush=True)
