# -*- coding: utf-8 -*-
"""AP2 bước 3b — THÍ NGHIỆM FONT trên runtime: tên font nào được HMIApp / DIAScreen tôn trọng, font nào HẸP hơn Arial.
Bản OTL30A-T-FNT.dpa, màn thử 92. Mỗi font một hàng: chữ tĩnh thường + đậm (EN 'Afterburner', VI 'Buồng đốt khói')
và đèn 2.1 (chữ vẽ lúc chạy). Đo bề rộng mực: chữ tĩnh từ ảnh chữ của bản biên dịch, đèn từ ảnh chụp HMIApp.

    python thi_nghiem_font.py dung | do | chay | het
Kết quả: font_bien-the.json, font_do.json, font_chay.json, font_man92.png (cùng thư mục).
"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
import dpa_writer as W  # noqa: E402
import thi_nghiem_chu as C0  # noqa: E402  (dùng lại _muc)

TN = os.path.dirname(HERE)
BAN = TN + '/OTL30A-T-FNT.dpa'
T = '92'
BANG = HERE + '/font_bien-the.json'
FONT = ('Arial', 'Arial Narrow', 'Times New Roman', 'Tahoma', 'Segoe UI', 'Calibri', 'Bahnschrift Condensed', 'Bahnschrift SemiCondensed',
        'Verdana', 'Roboto Condensed')
TRANG = '#FFFFFF'


def dung():
    k = K.Kit28()
    k.op('clone_screen', sid='23', new_id=T, name_en='FNT', name_vi='FNT')
    for j in reversed(range(k.n(T))):
        k.op('delete_element', sid=T, index=j)
    P.man_chinh(k, T)
    nen = [P.the(k, T, (4, 4, 1020, 596))]
    sach = {x: K.mau(TRANG) for x in ('FgColor', 'BgColor', 'FgFillColor', 'FgFillStopColor0', 'FgFillStopColor1', 'FgFillEndColor')}
    bang = []
    for n, f in enumerate(FONT):
        y = 12 + 56 * n
        k.them_chu(T, (12, y, 200, y + 22), f, f, 'nhan', 'ink', 'l', nen=TRANG)
        for j, (dam, en, vi) in enumerate(((0, 'Afterburner', 'Buồng đốt khói'), (1, 'Afterburner', 'Buồng đốt khói'))):
            hop = (210 + 190 * j, y, 390 + 190 * j, y + 22)
            # chuỗi kèm số hàng để mỗi biến thể có ảnh chữ RIÊNG (DIAScreen gộp ảnh chữ trùng chuỗi + kiểu)
            i = k.them_chu(T, hop, '%s %d%d' % (en, n, j), '%s %d%d' % (vi, n, j), 'nhan', 'ink', 'l', nen=TRANG)
            st = dict(sach)
            st.update({'FontName0': f, 'FontName1': f, 'FontBold': dam})
            k.op('set_state', sid=T, index=i, props=st)
            bang.append({'ma': 'S%d%d' % (n, j), 'loai': 'chu', 'font': f, 'dam': dam, 'pid': k.pid(T, i), 'hop': list(hop)})
        for j, dam in enumerate((0, 1)):
            hop = (600 + 200 * j, y, 790 + 200 * j, y + 22)
            i = k.op('copy_element', sid='2', index=k.idx('2', 36), to_screen=T, x=hop[0], y=hop[1], props={'Width': 190, 'Height': 22, 'Style': 3})['to']['index']
            k.dat_doc(T, i, '{Link2}1@W40015')
            for s_ in (0, 1):
                k.op('set_state', sid=T, index=i, state=s_, props={'Twinkles': 0})
                k.text(T, i, 'Afterburner', 'Buồng đốt khói', state=s_)
            k.chu_kieu(T, i, 'nhan-dam' if dam else 'nhan', 'ink', 'l')
            k.op('set_state', sid=T, index=i, props={'FontName0': f, 'FontName1': f})
            bang.append({'ma': 'D%d%d' % (n, j), 'loai': 'den', 'font': f, 'dam': dam, 'pid': k.pid(T, i), 'hop': list(hop)})
    k.lop(T, nen)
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
            if t['ink']:
                kq.setdefault(pid_cua[t['index']], {})[lang] = (t['ink'][2] - t['ink'][0], t['ink'][3] - t['ink'][1])
    ra = {}
    for b in bang['bien_the']:
        if b['loai'] == 'chu':
            r = kq.get(str(b['pid']), {})
            ra[b['ma']] = {'font': b['font'], 'dam': b['dam'], 'EN_rong_cao': r.get(0), 'VI_rong_cao': r.get(1)}
            print('%-4s %-26s %s  EN %s  VI %s' % (b['ma'], b['font'], 'dam   ' if b['dam'] else 'thuong', r.get(0), r.get(1)))
    json.dump(ra, open(HERE + '/font_do.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def chay():
    _build()
    sys.path.insert(0, TN)
    import chay_T as C
    C.STATE = 'v28-thu'
    bang = json.load(open(BANG, encoding='utf-8'))
    C.bat('OTL30A-T-FNT')
    kq = {}
    try:
        C.man(int(T), 2.0)
        C.ghi('W40015', 0)
        time.sleep(1.5)
        im = C.chup(HERE, 'font_man92').convert('RGB')
        for b in bang['bien_the']:
            m = C0._muc(im, b['hop'], mo=0)
            kq[b['ma']] = {'font': b['font'], 'dam': b['dam'], 'loai': b['loai'], 'rong': m and m[2] - m[0], 'cao': m and m[3] - m[1]}
        for b in bang['bien_the']:
            if b['loai'] == 'den':
                print('%-4s %-26s %s  den EN rong %s cao %s' % (b['ma'], b['font'], 'dam   ' if b['dam'] else 'thuong', kq[b['ma']]['rong'], kq[b['ma']]['cao']))
    finally:
        C.tat()
    json.dump(kq, open(HERE + '/font_chay.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    p = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    for x in (('dung', 'do', 'chay') if p == 'het' else (p,)):
        {'dung': dung, 'do': do, 'chay': chay}[x]()
