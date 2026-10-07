# -*- coding: utf-8 -*-
"""L48 đợt H trên HMIApp — bản AP4H (dung_AP4H.json). Chỉ ĐO.
  1. bỏ khoá B6: B6 = 1, chạm Mixer (2:11 -> W40004) / Cooling (2:149 -> W40005) trên màn 2 và 12 vẫn đổi giá trị
  2. hết dải "Locked by controller": màn 12 với B6 = 0 và B6 = 1 giống hệt (16 đèn đã xoá)
  3. dòng "RoR max" màn 2: W40044 / W40045 khác 0 -> vùng y 131…150 đổi; nằm ngoài dải 40 px của đồ thị
  4. macro đồng hồ: W40058 -> $942, W40060…69 -> $600…609, W40044…48 -> $610…614, W40049 -> $616, W40033…38 -> $620…625,
     W40041 -> $626, $618 theo $615
  5. Lua + bộ ghi 2 (USB): máy ảo không có USB — HMI vẫn đổi màn / chạm được sau 20 s ($509 = trạng thái EM, chỉ ghi lại)
  6. ảnh EN + VI màn 2, 12, 21
    python kiem_h.py [đợt=H]   -> thu-nghiem/AP4/kiem-H/ket-qua.json + ảnh"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402

C, T3, t_exact, K = KB.C, KB.T3, KB.t_exact, KB.K
W = K.W
kiem, tam, man = KB.kiem, KB.tam, KB.man
RA = HERE + '/kiem-H'
VUNG_ROR = (96, 129, 302, 152)


def doc(a):
    return C.doc(a)[0]


def hop_pt(ini, sid, pid):
    for e, _sts in W.elements_of(ini, str(sid)):
        if W.getk(e, 'nPartsID') == str(pid):
            x, y, w, h = (int(float(W.getk(e, k_))) for k_ in ('X', 'Y', 'Width', 'Height'))
            return (x, y, x + w, y + h), W.getk(e, 'WriteVar')
    return None, None


def khoa_b6(ini):
    C.ghi('B6', 1)
    time.sleep(1.0)
    for s, pid in ((2, 11), (2, 149), (12, 222), (12, 224)):
        hop, ghi = hop_pt(ini, s, pid)
        if hop is None:
            kiem('màn %d có phần tử %d' % (s, pid), False)
            continue
        dc = ghi.split('@')[-1]
        man(2, 1.0)
        if s != 2:
            man(s, 1.5)
        v0 = doc(dc)
        C.cham(*tam(hop), cho=1.5)
        v1 = doc(dc)
        kiem('B6 = 1: chạm %d:%d ghi %s %s -> %s (không bị khoá)' % (s, pid, dc, v0, v1), v1 != v0)
        if v1 != v0:
            C.cham(*tam(hop), cho=1.2)                          # trả về như cũ
    C.ghi('B6', 0)


def dai_khoa():
    man(12, 2.0)
    C.ghi('B6', 0)
    time.sleep(1.5)
    a = C.chup(RA, 'h_12_B6-0')
    C.ghi('B6', 1)
    time.sleep(1.5)
    b = C.chup(RA, 'h_12_B6-1')
    C.ghi('B6', 0)
    kh = C.hop_khac(a, b, (0, 0, 1024, 600))
    kiem('màn 12: B6 = 0 / 1 không còn khác gì (dải "Locked by controller" đã bỏ) — vùng khác %s' % (kh,), kh is None)


def ror_max():
    man(2, 2.0)
    C.ghi('W40044', 0)
    C.ghi('W40045', 0)
    time.sleep(2.0)
    a = C.chup(RA, 'h_2_ror-0')
    C.ghi('W40044', 1970)
    C.ghi('W40045', 107)
    time.sleep(2.0)
    b = C.chup(RA, 'h_2_ror-1970')
    kh = C.hop_khac(a, b)
    kiem('màn 2: W40044 = 1970, W40045 = 107 -> chỉ vùng dòng RoR max đổi (%s)' % (kh,),
         kh is not None and VUNG_ROR[0] <= kh[0] and kh[2] <= VUNG_ROR[2] and VUNG_ROR[1] <= kh[1] and kh[3] <= VUNG_ROR[3])
    C.ghi('W40044', 0)
    C.ghi('W40045', 0)


def macro_dh():
    cap = ([('W40058', '$942', 1), ('W40058', '$615', 1)] + [('W%d' % (40060 + i), '$%d' % (600 + i), 1000 + i) for i in range(10)] +
           [('W%d' % (40044 + i), '$%d' % (610 + i), 500 + i) for i in range(5)] + [('W40049', '$616', 77)] +
           [('W%d' % (40033 + i), '$%d' % (620 + i), 10 + i) for i in range(6)] + [('W40041', '$626', 287)])
    for w, _o, v in cap:
        C.ghi(w, v)
    time.sleep(3.0)
    sai = [(w, o, v, doc(o)) for w, o, v in cap if doc(o) != v]
    kiem('macro đồng hồ chép %d ô board -> $600…$626, $942' % len(cap), not sai, sai[:5])
    kiem('$618 theo $615 (= 1)', doc('$618') == 1, doc('$618'))
    C.ghi('W40058', 0)
    time.sleep(2.5)
    kiem('W40058 = 0 -> $942 = 0, $615 = 0, $618 = 0', (doc('$942'), doc('$615'), doc('$618')) == (0, 0, 0),
         (doc('$942'), doc('$615'), doc('$618')))
    for w, _o, _v in cap:
        C.ghi(w, 0)


HOP_LOI_LUA = (150, 240, 875, 420)        # hộp "Error / Lua run error" của HMI (chủ máy chụp 07/10 16:23, đổi ra toạ độ 1024×600)
THANH_LOI_LUA = (150, 562, 870, 600)      # cùng hộp khi HMIApp thu xuống đáy (ca phá T-B9: ~720 × 38 px xám đậm)


def lua_song():
    """L48: bản đo cũ chỉ xem HMI còn đổi màn -> báo ĐẠT trong khi Lua đã chết ở dòng 49 (pcall nil, $509 = 0). Nay đòi:
    $515 ≠ 0 (Lua chạy qua phần đầu, 1 = có pcall / 2 = không) và không có chữ đỏ của hộp lỗi Lua trên màn 21 (đồ thị trống)."""
    time.sleep(20.0)
    man(2, 1.5)
    man(21, 2.0)
    im = C.chup(RA, 'h_21_sau-20s')
    do = sum(1 for r, g, b in im.crop(HOP_LOI_LUA).getdata() if r > 180 and g < 80 and b < 80)
    # ca phá T-B9: HMIApp thu hộp lỗi xuống đáy màn — chỉ còn thanh tiêu đề "Error" xám đậm đè lên dock (y 562…600)
    xam = sum(1 for r, g, b in im.crop(THANH_LOI_LUA).getdata() if 50 < r < 120 and abs(r - g) < 12 and abs(g - b) < 12)
    kiem('sau 20 s: Lua đã chạy ($515 = %s: 1 có pcall / 2 không), $509 = %s (EM: 0 chưa xong, 1 được, 2 lỗi)' % (doc('$515'), doc('$509')),
         doc('$515') in (1, 2))
    kiem('không có hộp "Lua run error" (chữ đỏ giữa màn 21 = %d, thanh xám đáy màn = %d)' % (do, xam), do == 0 and xam < 2000, (do, xam))
    man(12, 1.5)
    kiem('HMI vẫn đổi màn (W40022 = %s)' % KB.w22(), KB.w22() == 12)
    man(2, 1.5)


def anh():
    for ng, w57 in (('EN', 0), ('VI', 1)):
        C.ghi('W40057', w57)
        time.sleep(1.5)
        for s in (2, 12, 21):
            man(2, 1.0)
            if s != 2:
                man(s, 2.0)
            C.chup(RA, 'h_%d_%s' % (s, ng))
    C.ghi('W40057', 0)


def main():
    global RA
    dot = sys.argv[1] if len(sys.argv) > 1 else 'H'
    if dot.endswith('.dpa'):                                  # ca phá: chạy thẳng một bản thử (vd T-B9: Lua chết ở pcall)
        ban, RA = dot, HERE + '/kiem-H/ca-pha_' + os.path.basename(dot)[:-4]
    else:
        ban = json.load(open(HERE + '/dung_AP4%s.json' % dot, encoding='utf-8'))['ban']
    os.makedirs(RA, exist_ok=True)
    ini = W.decode(ban)[1]
    b = t_exact.dpa_build(ban)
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
        for f in (lambda: khoa_b6(ini), dai_khoa, ror_max, macro_dh, lua_song, anh):
            try:
                f()
            except Exception as e:
                kiem('phần %s chạy hết' % getattr(f, '__name__', 'khoa_b6'), False, repr(e))
    finally:
        C.tat()
    json.dump(KB.KQ, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KET QUA dot H: %d/%d dat' % (sum(1 for x in KB.KQ if x['dat']), len(KB.KQ)))


if __name__ == '__main__':
    main()
