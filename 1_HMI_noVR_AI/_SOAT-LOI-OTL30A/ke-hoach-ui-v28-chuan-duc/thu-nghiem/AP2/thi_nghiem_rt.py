# -*- coding: utf-8 -*-
"""AP2 bước 3b — THÍ NGHIỆM chữ tĩnh 10.6 VẼ LÚC CHẠY (UseBMPText=0) so với chữ tĩnh dạng ảnh (UseBMPText=1).
Bản OTL30A-T-RT.dpa, màn thử 92. Cột trái: ảnh chữ (mặc định). Cột phải: vẽ lúc chạy.

Câu hỏi: chữ tĩnh UseBMPText=0 có hiện không · có mượt không · Arial Narrow có tác dụng không · có vẽ dải FgColor không
(đặt FgColor đỏ cố ý) · tiếng Việt có đủ dấu không · căn trái/giữa/phải ra sao · chữ dài hơn hộp thì ngắt thế nào · '\\r\\n'.

    python thi_nghiem_rt.py het
Kết quả: rt_bien-the.json, rt_chay.json, rt_man92.png, rt_zoom*.png (cùng thư mục).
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
import thi_nghiem_chu as C0  # noqa: E402

TN = os.path.dirname(HERE)
BAN = TN + '/OTL30A-T-RT.dpa'
T = '92'
BANG = HERE + '/rt_bien-the.json'
TRANG = '#FFFFFF'
FILL6 = C0.FILL6
HANG = [  # (mã, en, vi, font0, đậm, căn, rộng hộp, cao hộp, ghi chú)
    ('a', 'Afterburner', 'Buồng đốt khói', 'Arial', 0, 'l', 200, 22, 'Arial thường'),
    ('b', 'Afterburner', 'Buồng đốt khói', 'Arial Narrow', 0, 'l', 200, 22, 'Arial Narrow thường (khe EN)'),
    ('c', 'Afterburner', 'Buồng đốt khói', 'Arial', 1, 'l', 200, 22, 'Arial đậm'),
    ('d', 'Afterburner', 'Buồng đốt khói', 'Arial Narrow', 1, 'l', 200, 22, 'Arial Narrow đậm (khe EN)'),
    ('e', 'rpm', 'rpm', 'Arial', 0, 'l', 60, 20, 'căn trái'),
    ('f', 'rpm', 'rpm', 'Arial', 0, 'c', 60, 20, 'căn giữa'),
    ('g', 'rpm', 'rpm', 'Arial', 0, 'r', 60, 20, 'căn phải'),
    ('h', 'Gas command', 'Mở cửa trống', 'Arial', 0, 'c', 72, 38, 'dài hơn hộp 72: tự ngắt'),
    ('i', 'Gas\r\ncommand', 'Mở cửa\r\ntrống', 'Arial', 0, 'c', 84, 38, 'xuống dòng cứng, hộp 84'),
    ('j', 'Mở cửa xả khay', 'Quạt làm nguội', 'Arial', 0, 'l', 200, 22, 'dấu tiếng Việt ở cả hai khe'),
    ('k', 'Đang có mẻ', 'Dừng chương trình', 'Arial', 1, 'l', 200, 24, 'dấu tiếng Việt đậm'),
]


def dung():
    k = K.Kit28()
    k.bat_muot_project()
    k.op('clone_screen', sid='23', new_id=T, name_en='RT', name_vi='RT')
    for j in reversed(range(k.n(T))):
        k.op('delete_element', sid=T, index=j)
    P.man_chinh(k, T)
    nen = [P.the(k, T, (4, 4, 1020, 596))]
    bang = []
    do = {x: K.mau('#FF0000') for x in FILL6}            # FgColor đỏ CỐ Ý: chữ ảnh sẽ lộ dải đỏ; chữ vẽ lúc chạy thì sao?
    sach = {x: K.mau(TRANG) for x in FILL6}
    for n, (ma, en, vi, font, dam, can, w, h, ghi) in enumerate(HANG):
        y = 10 + 50 * n
        for cot, (bmp, mau_nen, ten) in enumerate(((1, sach, 'anh'), (0, sach, 'chay'), (0, do, 'chay-Fg-do'))):
            x = 20 + 330 * cot
            hop = (x, y, x + w, y + h)
            i = k.them_chu(T, hop, '', '', 'nhan-dam' if dam else 'nhan', 'ink', can, nen=TRANG)
            k.text(T, i, en=en, vi=vi)                    # đặt chữ SAU để không qua bộ ngắt dòng của Kit
            st = dict(mau_nen)
            st.update({'FontName0': font, 'FontName1': 'Arial', 'FontBold': dam})
            k.op('set_state', sid=T, index=i, props=st)
            k.op('set_prop', sid=T, index=i, props={'UseBMPText': bmp})
            bang.append({'ma': '%s-%s' % (ma, ten), 'pid': k.pid(T, i), 'hop': list(hop), 'ghi': ghi, 'bmp': bmp})
    k.lop(T, nen)
    for b in bang:                                          # lop() tính lại màu nền: ghi lại màu thử
        if b['ma'].endswith('chay-Fg-do'):
            k.op('set_state', sid=T, index=k.idx(T, b['pid']), props=do)
    out, hh = k.save(BAN)
    json.dump({'file': out, 'sha256_16': hh, 'man': T, 'bien_the': bang}, open(BANG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('da dung', os.path.basename(out), hh, '-', len(bang), 'bien the')


def chay():
    sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
    import t_exact
    b = t_exact.dpa_build(BAN)
    if not b.get('build'):
        raise SystemExit('KHONG BIEN DICH DUOC: %s' % json.dumps(b, ensure_ascii=False)[:400])
    sys.path.insert(0, TN)
    import chay_T as C
    C.STATE = 'v28-thu'
    bang = json.load(open(BANG, encoding='utf-8'))
    C.bat('OTL30A-T-RT')
    kq = {}
    try:
        C.man(int(T), 2.0)
        time.sleep(1.5)
        im = C.chup(HERE, 'rt_man92').convert('RGB')
        for bt in bang['bien_the']:
            m = C0._muc(im, bt['hop'], mo=6)
            la = C0._mau_la(im, bt['hop'])
            hop = bt['hop']
            kq[bt['ma']] = {'ghi': bt['ghi'], 'rong': m and m[2] - m[0], 'cao': m and m[3] - m[1], 'le_trai': m and m[0] - hop[0],
                            'le_phai': m and hop[2] - m[2], 'le_tren': m and m[1] - hop[1], 'le_duoi': m and hop[3] - m[3],
                            'so_mau': len(set(im.crop(tuple(hop)).getdata())), 'dai_mau': la and '#%02X%02X%02X x%d' % (la[0] + (la[1],))}
            print('%-16s %-30s %s' % (bt['ma'], bt['ghi'][:30], json.dumps({k_: v for k_, v in kq[bt['ma']].items() if k_ != 'ghi'}, ensure_ascii=False)))
        C.phong(im, (0, 0, 1024, 300), 2, HERE + '/rt_zoom1.png')
        C.phong(im, (0, 300, 1024, 600), 2, HERE + '/rt_zoom2.png')
    finally:
        C.tat()
    json.dump(kq, open(HERE + '/rt_chay.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    p = sys.argv[1] if len(sys.argv) > 1 else 'het'
    for x in (('dung', 'chay') if p == 'het' else (p,)):
        {'dung': dung, 'chay': chay}[x]()
