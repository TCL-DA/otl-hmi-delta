# -*- coding: utf-8 -*-
"""07/10/2026 (L48, chủ máy: "chấm mốc lên giản đồ" + "làm bản thử thu phóng"): bản thử T-B11 = T-B10 +
  M1 bộ ghi 1 đọc $600 x 13 thay {Link2}1@W40060 x 10 — 10 word đầu y hệt (macro đồng hồ chép W40060..69 -> $600..609 mỗi giây),
     thêm $610..$612 (max RoR, giây, BT mốc). Kênh đồ thị chọn word bằng MemPos (đo thi_nghiem_moc.py): BT 1, ET 2, RoR 3, Gas % 7.
  M2 đồ thị 2:77 + 21:11: kênh 7 (đang tắt) -> MemPos 12 = $612 = BT tại mốc (firmware MARK_BT_W giữ 10 s > chu kỳ 9 s, ngoài mốc
     = 0): mỗi mốc Charge / TP / DE / FCs / Drop thành một vạch dựng từ 0 lên đúng BT mốc. Màu thật lấy từ CurveGradColor (đo).
  Z  XZoomInVar / XZoomOutVar / XZoomResetVar = $944.0 / $944.1 / $944.2 (chưa đặt nút — vị trí nút chờ chủ máy duyệt).
    python thi_nghiem_b11.py dung   -> nap/T-B11_nap.dpa
    python thi_nghiem_b11.py do     -> kiem-H/b11/ (HMIApp: vạch mốc + phóng/thu theo bit)"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

SRC = HERE + '/nap/T-B10_nap.dpa'
OUT = HERE + '/nap/T-B11_nap.dpa'
RA = HERE + '/kiem-H/b11'
DO_THI = (('2', '77'), ('21', '11'))
KENH_MOC, WORD_MOC = 7, 12
MAU_MOC = 230 + 140 * 256 + 0 * 65536            # cam (R 230, G 140, B 0); lưu R + G*256 + B*65536
ZOOM = {'XZoomInVar': '$944.0', 'XZoomOutVar': '$944.1', 'XZoomResetVar': '$944.2'}
BO_GHI = ((b'ReadVar01={Link2}1@W40060\r\n', b'ReadVar01=$600\r\n'), (b'ReadMemLen01=10\r\n', b'ReadMemLen01=13\r\n'))


CHI_VACH = '--chi-vach' in sys.argv                 # thử: thang riêng từng kênh (GlobeMinMax 0), kênh mốc 1…400 -> giá trị 0 ra
if CHI_VACH:                                       # ngoài vùng vẽ, mất đường cam sát trục 0
    OUT, RA = HERE + '/nap/T-B11b_nap.dpa', HERE + '/kiem-H/b11b'


def dung():
    k = K.Kit28(src=SRC, kiem_nguon=False)
    k.flush()
    if b'$944' in k.ini:
        raise SystemExit('$944 đã có chỗ dùng — chọn ô khác')
    for cu, moi in BO_GHI:
        if k.ini.count(cu) != 1:
            raise SystemExit('không thấy đúng 1 dòng %r' % cu)
        k.ini = k.ini.replace(cu, moi)
    for sid, pid in DO_THI:
        items, n = [], 0
        for e, sts in W.elements_of(k.ini, sid):
            e = bytes(e)
            if W.getk(e, 'nPartsID') == pid:
                if W.getk(e, 'CurveEnable%d' % KENH_MOC) != '0':
                    raise SystemExit('%s:%s kênh %d đang dùng' % (sid, pid, KENH_MOC))
                for kk, vv in (('CurveEnable', 1), ('MemPos', WORD_MOC), ('CurveColor', MAU_MOC), ('CurveGradColor', MAU_MOC),
                               ('CurveWidth', 2)):
                    e = W.setk(e, '%s%d' % (kk, KENH_MOC), vv)
                for kk, vv in ZOOM.items():
                    e = W.setk(e, kk, vv)
                if CHI_VACH:
                    e = W.setk(e, 'GlobeMinMax', 0)
                    e = W.setk(e, 'LineCurveMin%d' % KENH_MOC, 1)
                n += 1
            items.append((e, [bytes(s) for s in sts]))
        if n != 1:
            raise SystemExit('không thấy đồ thị %s:%s' % (sid, pid))
        k.ini = W._rebuild_screen(k.ini, sid, items)
    o, h = k.save(OUT)
    print('T-B11 -> %s %s' % (os.path.basename(o), h))


def _cam(im):
    """Các điểm màu cam của kênh mốc trong vùng vẽ: (số điểm, y nhỏ nhất)."""
    px = im.load()
    ds = [(x, y) for y in range(95, 505) for x in range(55, 712)
          if px[x, y][0] > 200 and 110 < px[x, y][1] < 170 and px[x, y][2] < 60]
    return len(ds), (min(y for _x, y in ds) if ds else None), (sorted({x for x, _y in ds})[:3] if ds else None)


def do():
    import kiem_be as KB
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(OUT)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    kq = {}
    try:
        C.man(2, 2.5)
        C.ghi('W40061', 1500)
        C.ghi('W40062', 2200)
        C.ghi('W40058', 1)                                   # bật ghi đồ thị
        time.sleep(30)
        C.ghi('W40046', 1883)                                # mốc Charge BT 188.3 (firmware giữ 10 s)
        C.ghi('W40048', 1)
        time.sleep(11)
        C.ghi('W40046', 0)
        C.ghi('W40048', 0)
        time.sleep(30)
        a = C.chup(RA, 'b11_2_moc')
        kq['moc'] = _cam(a)
        y0 = kq['moc'][1]
        kq['moc_bt_uoc'] = round((470 - y0) / 360 * 400, 1) if y0 else None
        for ten, gia_tri in (('phong', 1), ('thu', 2), ('ve', 4)):      # $944.0 / .1 / .2 — ghi cả word, sườn lên rồi hạ
            C.ghi('$944', gia_tri)
            time.sleep(1.5)
            C.ghi('$944', 0)
            time.sleep(1.5)
            im = C.chup(RA, 'b11_2_%s' % ten)
            kq[ten] = {'khac_truoc': C.hop_khac(a, im, (11, 89, 715, 505)), 'cam': _cam(im)}
            a = im
        C.ghi('W40058', 0)
    finally:
        C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False, indent=1))


def _nhip_bt(im):
    """(x trái, x phải) của đường BT xanh (21, 101, 192) trong vùng vẽ."""
    px = im.load()
    xs = [x for x in range(12, 714) for y in range(95, 500, 2) if abs(px[x, y][0] - 21) < 25 and abs(px[x, y][1] - 101) < 25
          and abs(px[x, y][2] - 192) < 25]
    return (min(xs), max(xs)) if xs else None


def thang():
    """Đo cấp thu phóng: ghi ~3 phút (20 mẫu), rồi lần lượt thu nhỏ / về mặc định / phóng to (giữ bit 2,5 s), đo bề rộng đường BT
    -> điểm ảnh mỗi mẫu -> số phút cả khung (vùng vẽ ~690 px). Chạy trên bản đang chọn (T-B11 hoặc T-B11b với --chi-vach)."""
    import kiem_be as KB
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    os.makedirs(RA, exist_ok=True)
    b = t_exact.dpa_build(OUT)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    C.STATE = T3.STATE
    C.bat(b['build'])
    kq = {'ban': os.path.basename(OUT), 'cap': []}
    try:
        C.man(2, 2.5)
        C.ghi('W40061', 1500)
        C.ghi('W40058', 1)
        t0 = time.time()
        time.sleep(180)
        so_mau = (time.time() - t0) / 9.0
        C.ghi('W40046', 1883)                    # một mốc giữa chừng để xem đường 0 có còn không
        time.sleep(11)
        C.ghi('W40046', 0)
        so_mau = (time.time() - t0) / 9.0
        time.sleep(10)
        so_mau = (time.time() - t0) / 9.0
        for buoc, v in [('mac-dinh', 0)] + [('thu', 2)] * 3 + [('ve', 4)] + [('phong', 1)] * 4 + [('ve', 4)]:
            if v:
                C.ghi('$944', v)
                time.sleep(2.5)
                C.ghi('$944', 0)
                time.sleep(2.0)
            im = C.chup(RA, 'thang_%02d_%s' % (len(kq['cap']), buoc))
            n = _nhip_bt(im)
            so_mau = (time.time() - t0) / 9.0
            ppm = (n[1] - n[0]) / max(so_mau - 1, 1) if n else None
            kq['cap'].append({'buoc': buoc, 'bt_x': n, 'mau': round(so_mau, 1), 'px_moi_mau': round(ppm, 2) if ppm else None,
                              'phut_ca_khung': round(690 / ppm * 9 / 60, 1) if ppm else None})
            print(kq['cap'][-1], flush=True)
        kq['duong_0_cam'] = _cam(im)
        C.ghi('W40058', 0)
    finally:
        C.tat()
    json.dump(kq, open(RA + '/thang.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def he_so():
    """DefScaleFactor 2…9 trên 2:77 (mỗi giá trị một bản dựng), cùng 60 s số liệu trên HMIApp -> bề rộng đường BT. Tỉ lệ so với 5
    (= khung 25,2 phút đo trên panel thật, chu kỳ 9 s) cho ra số phút cả khung ở từng hệ số."""
    import kiem_be as KB
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    os.makedirs(RA + '/he-so', exist_ok=True)
    kq = {}
    for hs in (2, 3, 4, 5, 6, 7, 8, 9):
        k = K.Kit28(src=OUT, kiem_nguon=False)
        k.flush()
        items = []
        for e, sts in W.elements_of(k.ini, '2'):
            e = bytes(e)
            if W.getk(e, 'nPartsID') == '77':
                e = W.setk(e, 'DefScaleFactor', hs)
            items.append((e, [bytes(s) for s in sts]))
        k.ini = W._rebuild_screen(k.ini, '2', items)
        p = HERE + '/nap/_T-HS%d.dpa' % hs
        k.save(p)
        b = t_exact.dpa_build(p)
        C.STATE = T3.STATE
        C.bat(b['build'])
        try:
            C.man(2, 2.5)
            C.ghi('W40061', 1500)
            C.ghi('W40058', 1)
            time.sleep(60)
            im = C.chup(RA + '/he-so', 'hs%d' % hs)
            n = _nhip_bt(im)
            kq[hs] = {'bt_x': n, 'rong': (n[1] - n[0]) if n else None}
            print(hs, kq[hs], flush=True)
        finally:
            C.tat()
    if kq.get(5, {}).get('rong'):
        for hs in kq:
            if kq[hs].get('rong'):
                kq[hs]['phut_khung_panel'] = round(25.2 * kq[5]['rong'] / kq[hs]['rong'], 1)
    json.dump(kq, open(RA + '/he-so/he-so.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False))


if __name__ == '__main__':
    if 'he_so' in sys.argv:
        he_so()
        sys.exit(0)
    if 'thang' in sys.argv:
        if not os.path.exists(OUT):
            dung()
        thang()
        sys.exit(0)
    {'dung': dung, 'do': do}[sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'dung']()
