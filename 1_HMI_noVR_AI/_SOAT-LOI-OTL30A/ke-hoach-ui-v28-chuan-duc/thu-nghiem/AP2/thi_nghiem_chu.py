# -*- coding: utf-8 -*-
"""AP2 bước 3b — THÍ NGHIỆM CHỮ trên runtime (một lần biên dịch + một lần chạy HMIApp), bản OTL30A-T-CHU.dpa màn thử 92.

Câu hỏi (mỗi câu một hàng trên màn thử):
  A  Chữ tĩnh mượt (SmoothFont=1, Style 32768) vẽ dải nền bằng KHOÁ MÀU nào: FgColor / BgColor / FgFill*?
  B  Tắt dải bằng FillStyle / FgFillType / Style được không?
  C  Xuống dòng cứng '\\r\\n' trong chữ tĩnh có chạy không (nhãn ô lệnh 72×38)?
  D  FontRatio0/1 có thu hẹp chữ không; 'Arial Narrow' có tác dụng không (EN)?
  E  Như D với chữ có dấu tiếng Việt.
  F  VisibleCondition 0 / 1 với VisibleVar = B14: hiện khi bit bằng mấy?
  G  Đèn 2.1 chữ 16: mực nằm đâu so với hộp khi căn phải / giữa / trái?
  H  Chữ tĩnh và ô số căn phải / trái: mực nằm đâu so với hộp?

    python thi_nghiem_chu.py dung | do | chay | het
Kết quả: chu_bien-the.json, chu_do.json, chu_chay.json, ảnh chu_*.png (cùng thư mục).
"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
import dpa_writer as W  # noqa: E402

TN = os.path.dirname(HERE)
BAN = TN + '/OTL30A-T-CHU.dpa'
T = '92'
BANG = HERE + '/chu_bien-the.json'
TRANG = '#FFFFFF'
FILL6 = ('FgColor', 'BgColor', 'FgFillColor', 'FgFillStopColor0', 'FgFillStopColor1', 'FgFillEndColor')
MAU6 = ('#FF0000', '#00C000', '#0000FF', '#FF00FF', '#00C0C0', '#C0C000')


def dung():
    k = K.Kit28()
    k.op('clone_screen', sid='23', new_id=T, name_en='CHU', name_vi='CHU')
    for j in reversed(range(k.n(T))):
        k.op('delete_element', sid=T, index=j)
    P.man_chinh(k, T)
    nen = [P.the(k, T, (4, 4, 1020, 596))]
    bang = []

    def chu(ma, hop, en, vi, vai='nhan', can='l', st=None, el=None, ghi=''):
        i = k.them_chu(T, hop, en, vi, vai, 'ink', can, nen=TRANG)
        if st:
            k.op('set_state', sid=T, index=i, props=st)
        if el:
            k.op('set_prop', sid=T, index=i, props=el)
        bang.append({'ma': ma, 'loai': 'chu', 'pid': k.pid(T, i), 'hop': list(hop), 'en': en, 'vi': vi, 'st': st, 'el': el, 'ghi': ghi})
        return i

    # A — một khoá màu khác trắng, các khoá còn lại trắng
    for n, (kk, m) in enumerate(zip(FILL6, MAU6)):
        st = {x: K.mau(TRANG) for x in FILL6}
        st[kk] = K.mau(m)
        chu('A%d' % n, (20 + 165 * n, 16, 170 + 165 * n, 40), 'Hgjy 16', 'Hgjy 16', st=st, ghi='chỉ %s = %s' % (kk, m))
    # B — thử tắt dải: cả 6 khoá đỏ trừ BgColor trắng
    do = {x: K.mau('#FF0000') for x in FILL6}
    do['BgColor'] = K.mau(TRANG)
    for n, (ten, st, el) in enumerate((('FillStyle=0', {'FillStyle': 0}, None), ('FgFillType=0', {'FgFillType': 0}, None),
                                       ('Style=0', None, {'Style': 0}), ('SmoothFont=0', None, {'SmoothFont': 0}),
                                       ('mặc định', None, None))):
        s2 = dict(do)
        s2.update(st or {})
        chu('B%d' % n, (20 + 165 * n, 56, 170 + 165 * n, 80), 'Hgjy 16', 'Hgjy 16', st=s2, el=el, ghi='Fg* đỏ, BgColor trắng, ' + ten)
    # C — xuống dòng cứng, hộp 72×38 căn giữa
    sach = {x: K.mau(TRANG) for x in FILL6}
    for n, (en, vi) in enumerate((('Gas\r\ncommand', 'Mở cửa\r\ntrống'), ('Tray\r\ndischarge', 'Quạt\r\nlàm nguội'),
                                  ('Drum\ndrop', 'Buồng\nđốt khói'), ('Gas command', 'Mở cửa trống'))):
        chu('C%d' % n, (20 + 100 * n, 100, 92 + 100 * n, 138), en, vi, can='c', st=sach, ghi='xuống dòng %r' % ('\\r\\n' if '\r' in en else '\\n' if '\n' in en else 'tự động'))
    # D — FontRatio và Arial Narrow (EN), chữ thường 16
    for n, (ty, font, dam) in enumerate(((100, 'Arial', 0), (90, 'Arial', 0), (80, 'Arial', 0), (70, 'Arial', 0), (100, 'Arial Narrow', 0),
                                         (100, 'Arial', 1), (80, 'Arial', 1), (100, 'Arial Narrow', 1))):
        st = dict(sach)
        st.update({'FontRatio0': ty, 'FontRatio1': ty, 'FontName0': font, 'FontName1': font, 'FontBold': dam})
        chu('D%d' % n, (20 + 124 * n, 160, 136 + 124 * n, 184), 'Afterburner', 'Afterburner', st=st, ghi='ratio %d font %s đậm %d' % (ty, font, dam))
    # E — tiếng Việt với FontRatio
    for n, ty in enumerate((100, 90, 85, 80, 75, 70)):
        st = dict(sach)
        st.update({'FontRatio0': ty, 'FontRatio1': ty})
        chu('E%d' % n, (20 + 165 * n, 200, 180 + 165 * n, 224), 'Buồng đốt khói', 'Buồng đốt khói', st=st, ghi='ratio %d' % ty)
    # F — VisibleCondition
    sid0, i0 = k._mau('chu-an')
    for n, vc in enumerate((0, 1)):
        hop = (20 + 165 * n, 244, 170 + 165 * n, 268)
        i = k.op('copy_element', sid=sid0, index=i0, to_screen=T, x=hop[0], y=hop[1],
                 props={'Width': hop[2] - hop[0], 'Height': hop[3] - hop[1], 'Style': 32768, 'VisibleVar': '{Link2}1@B14', 'VisibleCondition': vc})['to']['index']
        k.text(T, i, en='VC%d' % vc, vi='VC%d' % vc)
        k.chu_kieu(T, i, 'nhan', 'ink', 'l')
        k.op('set_state', sid=T, index=i, props=sach)
        bang.append({'ma': 'F%d' % n, 'loai': 'an-hien', 'pid': k.pid(T, i), 'hop': list(hop), 'ghi': 'VisibleCondition=%d, VisibleVar=B14' % vc})
    # G — đèn 2.1 chữ 16 trong hộp 60×20 (đọc W40015 = 0 -> trạng thái 0)
    for n, (can, dam) in enumerate((('r', 0), ('c', 0), ('l', 0), ('r', 1), ('c', 1))):
        hop = (20 + 120 * n, 290, 80 + 120 * n, 310)
        i = k.op('copy_element', sid='2', index=k.idx('2', 36), to_screen=T, x=hop[0], y=hop[1],
                 props={'Width': 60, 'Height': 20, 'Style': 3})['to']['index']
        k.dat_doc(T, i, '{Link2}1@W40015')
        for s_ in (0, 1):
            k.op('set_state', sid=T, index=i, state=s_, props={'Twinkles': 0})
            k.text(T, i, 'Hand', 'Thợ', state=s_)
        k.chu_kieu(T, i, 'nhan-dam' if dam else 'nhan', 'ink', can)
        bang.append({'ma': 'G%d' % n, 'loai': 'den', 'pid': k.pid(T, i), 'hop': list(hop), 'ghi': 'đèn căn %s đậm %d' % (can, dam)})
    # H — chữ tĩnh và ô số căn phải / trái / giữa trong hộp 60×20
    for n, can in enumerate(('r', 'l', 'c')):
        chu('H%d' % n, (20 + 120 * n, 330, 80 + 120 * n, 350), 'rpm', 'rpm', can=can, st=sach, ghi='chữ tĩnh căn ' + can)
    for n, can in enumerate(('r', 'l', 'c')):
        hop = (420 + 120 * n, 330, 480 + 120 * n, 350)
        i = k.op('copy_element', sid='2', index=k.idx('2', 19), to_screen=T, x=hop[0], y=hop[1], props={'Width': 60, 'Height': 20, 'Style': 3})['to']['index']
        k.chu_kieu(T, i, 'nhan', 'ink', can)
        bang.append({'ma': 'H%d' % (n + 3), 'loai': 'so', 'pid': k.pid(T, i), 'hop': list(hop), 'ghi': 'ô số W40085 căn ' + can})
    # I — chữ 18 đậm, 24 đậm, 32 đậm: bề rộng thật (hiệu chỉnh mô hình)
    for n, (vai, s) in enumerate((('nut', 'Dừng chương trình'), ('tieu-de', 'Cài đặt · Thời gian'), ('so-the', '160'), ('nhan-dam', 'Thời gian mở cửa nạp (s)'),
                                  ('nhan', 'Dữ liệu rang của hồ sơ này'))):
        chu('I%d' % n, (20, 370 + 44 * n, 500, 410 + 44 * n), s, s, vai=vai, st=sach, ghi='vai ' + vai)
    k.lop(T, nen)
    # lop() tính lại BgColor theo thẻ trắng; ghi lại màu thử cho hàng A/B sau khi xếp lớp
    for b in bang:
        if b['loai'] == 'chu' and b.get('st') and b['ma'][0] in 'AB':
            k.op('set_state', sid=T, index=k.idx(T, b['pid']), props=b['st'])
    out, h = k.save(BAN)
    json.dump({'file': out, 'sha256_16': h, 'man': T, 'bien_the': bang}, open(BANG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('da dung', os.path.basename(out), h, '-', len(bang), 'bien the')


def _build():
    sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
    import t_exact
    b = t_exact.dpa_build(BAN)
    if not b.get('build'):
        raise SystemExit('KHONG BIEN DICH DUOC: %s' % json.dumps(b, ensure_ascii=False)[:400])
    return t_exact


def do():
    t_exact = _build()
    bang = json.load(open(BANG, encoding='utf-8'))
    _, ini = W.decode(BAN)
    pid_cua = [W.getk(e, 'nPartsID') for e, _s in W.elements_of(ini, T)]
    kq = {}
    for lang in (0, 1):
        for t in t_exact.dpa_exact_texts(int(T), path=BAN, lang=lang)['texts']:
            kq.setdefault(pid_cua[t['index']], {})[lang] = {'box': list(t['box']), 'ink': list(t['ink']) if t['ink'] else None, 'nen': t['nen']}
    ra = []
    for b in bang['bien_the']:
        r = kq.get(str(b['pid']), {})
        dong = {'ma': b['ma'], 'ghi': b['ghi']}
        for lang in (0, 1):
            x = r.get(lang)
            if x and x['ink']:
                i_, bx = x['ink'], x['box']
                dong['L%d' % lang] = {'rong': i_[2] - i_[0], 'cao': i_[3] - i_[1], 'le_trai': i_[0] - bx[0], 'le_phai': bx[0] + bx[2] - i_[2],
                                      'le_tren': i_[1] - bx[1], 'le_duoi': bx[1] + bx[3] - i_[3]}
        ra.append(dong)
        print('%-3s %-46s %s' % (b['ma'], b['ghi'][:46], '  '.join('L%d %s' % (l, json.dumps(dong.get('L%d' % l), ensure_ascii=False)) for l in (0, 1) if dong.get('L%d' % l))))
    json.dump(ra, open(HERE + '/chu_do.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def _muc(im, hop, mo=8, nguong=70, nen=(255, 255, 255)):
    """Hộp mực trong vùng hop nới mo px: điểm lệch màu nền > nguong. Trả (x0, y0, x1, y1) loại trừ hoặc None."""
    px = im.load()
    x0, y0, x1, y1 = hop[0] - mo, hop[1] - mo, hop[2] + mo, hop[3] + mo
    xs, ys = [], []
    for y in range(max(0, y0), min(im.size[1], y1)):
        for x in range(max(0, x0), min(im.size[0], x1)):
            if max(abs(px[x, y][c] - nen[c]) for c in range(3)) > nguong:
                xs.append(x)
                ys.append(y)
    return (min(xs), min(ys), max(xs) + 1, max(ys) + 1) if xs else None


def _mau_la(im, hop, nen=(255, 255, 255)):
    """Màu KHÔNG phải nền, không phải mực tối chiếm nhiều nhất trong hộp (dải nền chữ mượt)."""
    import collections
    px = im.load()
    c = collections.Counter()
    for y in range(hop[1], hop[3]):
        for x in range(hop[0], hop[2]):
            p = px[x, y][:3]
            if max(abs(p[i] - nen[i]) for i in range(3)) > 40 and max(p) > 150 and (max(p) - min(p)) > 60:
                c[p] += 1
    return c.most_common(1)[0] if c else None


def chay():
    _build()
    sys.path.insert(0, TN)
    import chay_T as C
    C.STATE = 'v28-thu'
    bang = json.load(open(BANG, encoding='utf-8'))
    C.bat('OTL30A-T-CHU')
    kq = {}
    try:
        C.man(int(T), 2.0)
        C.ghi('W40015', 0)
        C.ghi('W40085', 4950)
        C.ghi('B14', 0)
        time.sleep(1.5)
        im0 = C.chup(HERE, 'chu_b14-0').convert('RGB')
        C.ghi('B14', 1)
        time.sleep(1.5)
        im1 = C.chup(HERE, 'chu_b14-1').convert('RGB')
        for b in bang['bien_the']:
            hop = b['hop']
            if b['ma'][0] in 'AB':
                la = _mau_la(im0, hop)
                kq[b['ma']] = {'ghi': b['ghi'], 'dai_mau': ('#%02X%02X%02X x%d' % (la[0] + (la[1],))) if la else None}
            elif b['loai'] == 'an-hien':
                kq[b['ma']] = {'ghi': b['ghi'], 'hien_khi_B14_0': _muc(im0, hop, 0) is not None, 'hien_khi_B14_1': _muc(im1, hop, 0) is not None}
            elif b['loai'] in ('den', 'so') or b['ma'][0] == 'H':
                m = _muc(im0, hop)
                kq[b['ma']] = {'ghi': b['ghi'], 'muc': m, 'le_trai': m and m[0] - hop[0], 'le_phai': m and hop[2] - m[2],
                               'le_tren': m and m[1] - hop[1], 'le_duoi': m and hop[3] - m[3]}
        for ma, v in kq.items():
            print(ma, json.dumps(v, ensure_ascii=False))
        C.phong(im0, (0, 0, 1024, 150), 2, HERE + '/chu_zoom_ABC.png')
        C.phong(im0, (0, 150, 1024, 360), 2, HERE + '/chu_zoom_D-H.png')
    finally:
        C.tat()
    json.dump(kq, open(HERE + '/chu_chay.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)


if __name__ == '__main__':
    p = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    for x in (('dung', 'do', 'chay') if p == 'het' else (p,)):
        {'dung': dung, 'do': do, 'chay': chay}[x]()
