# -*- coding: utf-8 -*-
"""THÍ NGHIỆM PH-58 (AP2, sửa sau review G2, 05/10/2026) — vì sao MỘT lượt chạy cho ảnh bản ảnh chữ bị nhoè toàn màn?

Hiện tượng (lượt chạy thứ hai của lần sửa G2, bản ảnh chữ mã băm eaf2186ee13ccf86): nét khung đồ thị 1 px đen thành hai hàng
xám (43 và 204), mép số và viền chip cũng đổi; 7 008 điểm trong vùng đồ thị khác bản đối chứng. Bản đó còn nút mang Twinkles=1.
Hai giả thuyết được thử ở đây trên màn 90, cùng bộ nhớ (trạng thái a của test_v28.chay):
  T-AP2A     bản thử ảnh chữ hiện tại: CÓ ảnh chữ mượt, KHÔNG còn Twinkles
  T-AP2A-0   bản đối chứng: có ảnh chữ (chữ trùng màu nền), không Twinkles
  T-PH58     KHÔNG ảnh chữ (xoá chuỗi mọi chữ tĩnh dạng ảnh), không Twinkles          -> giả thuyết 1: ảnh chữ làm nhoè phần tử khác
  T-PH58B    CÓ ảnh chữ + trả lại Twinkles=1 cho trạng thái BẬT của ô lệnh ghi W40008 -> giả thuyết 2: ảnh chữ + nhấp nháy làm nhoè
Đo: màu từng hàng của nét khung trên đồ thị (x = 300, y = 84…89) và số điểm khác nhau (lệch > 40 ở một kênh) trong vùng đồ thị.
Kết quả ghi ket-qua_ph58.json + so-sanh_ph58_net-khung.png. Chạy: python thi_nghiem_ph58.py   (DIAScreen + HMIApp, state v28-thu)
"""
import hashlib
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
sys.path.insert(0, TN)
import ui_kit_v28 as K  # noqa: E402
import test_v28 as T  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

# trạng thái a của test_v28.chay (đủ để ô số và chip hiện như ảnh anh_man90_a.png)
A = (('W40061', 1662), ('W40062', 2284), ('W40063', -35), ('W40064', 35), ('W40068', 5), ('W40069', 12), ('W40065', 75), ('W40066', 60),
     ('W40067', 53), ('W40085', 4950), ('W40119', 1), ('W40008', 0), ('W40016', 0), ('W40001', 0), ('W40023', 0), ('W40015', 0), ('W40151', 0),
     ('W40057', 0), ('W40007', 0), ('W40012', 0), ('W40094', 0), ('W40095', 0),
     ('$M36', 55), ('$M34', 75), ('$M35', 60), ('$M20', 160), ('$M21', 196), ('$995', 0), ('$996', 0), (T.ME, 0),
     ('$966', 1746), ('$965', 2309), ('$964', -97), ('$961', 55),
     ('B10', 1), ('B11', 0), ('B3', 0), ('B12', 0), ('B13', 0), ('B14', 0))
DO_THI = (8, 80, 720, 520)


def dung(ma):
    k = K.Kit28(src=T.BAN['anh'], kiem_nguon=False, chu_tinh='anh')
    n = 0
    if ma == 'OTL30A-T-PH58':
        for sid in (T.T90, T.T91):
            for i in range(k.n(sid)):
                e, sts = k.el(sid, i)
                if K.chu_tinh_anh(e) and any(W.getstr(x, 'wTextLen0') or W.getstr(x, 'wTextLen1') for x in sts):
                    k.text(sid, i, en='', vi='')
                    n += 1
    else:
        for i in range(k.n(T.T90)):
            e, sts = k.el(T.T90, i)
            if W.getk(e, 'WriteVar') == '{Link2}1@W40008' and len(sts) > 1:
                k.op('set_state', sid=T.T90, index=i, state=1, props={'Twinkles': 1})
                n += 1
    out, h = k.save('%s/%s.dpa' % (TN, ma))
    return out, h, n


def chup(ma, ten):
    import chay_T as C
    C.STATE = 'v28-thu'
    C.bat(ma)
    try:
        C.man(90, 2.0)
        for a, v in A:
            C.ghi(a, v)
        time.sleep(1.8)
        return C.chup(HERE, ten).convert('RGB')
    finally:
        C.tat()


def main():
    from PIL import Image
    sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
    import t_exact
    kq = {'nguon': {'file': os.path.basename(T.BAN['anh']), 'sha256_16': hashlib.sha256(open(T.BAN['anh'], 'rb').read()).hexdigest()[:16]}, 'ban': {}}
    anh = {}
    for ma, ten, mo_ta in (('OTL30A-T-PH58', 'ph58_khong-anh-chu', 'so chu tinh dang anh bi xoa chuoi'),
                           ('OTL30A-T-PH58B', 'ph58b_anh-chu-va-twinkles', 'so State duoc dat lai Twinkles=1')):
        out, h, n = dung(ma)
        b = t_exact.dpa_build(out)
        if not b.get('build') or b.get('sap_khi_dong'):
            raise SystemExit('DIAScreen không dịch được %s: %s' % (ma, b))
        kq['ban'][ma] = {'sha256_16': h, mo_ta: n}
        anh[ma] = chup(ma, ten)
        print('đã dựng, dịch, chụp', ma, h, n)
    mo = lambda ten: Image.open('%s/%s.png' % (HERE, ten)).convert('RGB')
    bo = [('T-AP2A: co anh chu, khong Twinkles', mo('anh_man90_a')), ('T-AP2A-0: doi chung chu trung mau nen', mo('anh_0_man90_a')),
          ('T-PH58: KHONG anh chu', anh['OTL30A-T-PH58']), ('T-PH58B: co anh chu + Twinkles', anh['OTL30A-T-PH58B']),
          ('T-AP2: chu ve luc chay', mo('chay_man90_a'))]
    dem = lambda x, y: T.mat_na_muc(x, y).crop(DO_THI).histogram()[255]
    kq['net_khung_do_thi_x300_y84_89'] = {}
    for ten, im in bo:
        px = im.load()
        kq['net_khung_do_thi_x300_y84_89'][ten] = [list(px[300, y]) for y in range(84, 90)]
    goc = bo[0][1]
    kq['so_diem_khac_trong_vung_do_thi_so_voi_T-AP2A'] = {ten: dem(goc, im) for ten, im in bo[1:]}
    r = kq['net_khung_do_thi_x300_y84_89']
    sac = lambda ten: r[ten][2] == [0, 0, 0] and r[ten][3] == [255, 255, 255]
    kq['net_sac'] = {ten: sac(ten) for ten, _ in bo}
    kq['ket_luan'] = {
        'gia_thuyet_1 (anh chu lam nhoe phan tu khac)': 'BAC BO' if sac('T-AP2A: co anh chu, khong Twinkles') and sac('T-PH58: KHONG anh chu') else 'chua bac bo',
        'gia_thuyet_2 (anh chu + Twinkles lam nhoe)': 'XAC NHAN tren HMIApp' if not sac('T-PH58B: co anh chu + Twinkles') else 'BAC BO (khong tai hien)',
        'muc_bang_chung': 'E3 (HMIApp tren PC); chua kiem tren panel'}
    json.dump(kq, open(HERE + '/ket-qua_ph58.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k_ in ('ban', 'so_diem_khac_trong_vung_do_thi_so_voi_T-AP2A', 'net_sac', 'ket_luan'):
        print(k_, json.dumps(kq[k_], ensure_ascii=False))
    for ten, v in r.items():
        print('%-40s' % ten, [tuple(x) for x in v])
    hop = (8, 82, 120, 106)                                   # tờ so sánh phóng 6 lần: nét khung trên của đồ thị ở 5 ảnh
    w, h = (hop[2] - hop[0]) * 6, (hop[3] - hop[1]) * 6
    to = Image.new('RGB', (w, (h + 6) * len(bo)), (255, 0, 255))
    for i, (_t, im) in enumerate(bo):
        to.paste(im.crop(hop).resize((w, h), Image.NEAREST), (0, i * (h + 6)))
    to.save(HERE + '/so-sanh_ph58_net-khung.png')


if __name__ == '__main__':
    main()
