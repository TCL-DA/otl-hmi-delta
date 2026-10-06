# -*- coding: utf-8 -*-
"""Review lần 2 sau L24 (Claude tự review bộ gác ĐÃ SỬA): tìm cách lách các luật PH-60 … PH-64.
   python pha_lan2.py   -> ket-qua_pha_lan2.json. Không sửa thư viện."""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'F:\Project\113_HMI\1_HMI_noVR_AI\_script')
import ui_kit_v28 as K  # noqa: E402
import ui_guard2 as G  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BAN = 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/OTL30A-T-AP2.dpa'
KQ = []


def ca(ten, sua, mong_chan, nguon=None, chi_nhan_man=None):
    k = K.Kit28(src=nguon or K.SRC, kiem_nguon=nguon is None)
    try:
        sua(k)
        p = os.path.join(HERE, '_l2.dpa')
        k.save(p)
    except Exception as e:      # noqa: BLE001
        print('??  %s — không dựng được: %s' % (ten, str(e)[:200]))
        KQ.append({'ca': ten, 'ket_qua': 'khong dung duoc', 'loi': str(e)[:200]})
        return
    if chi_nhan_man:                                     # luật nhãn trên màn thử (bộ gác miễn màn thử, ở đây gọi thẳng không miễn)
        A, B = G.chup(nguon)[0], G.chup(p)[0]
        nhan = json.load(open(G.DS_NHAN, encoding='utf-8'))
        vp = [v for v in G._luat_nhan(G.chup(K.SRC)[0], B, nhan).values() if v[1].startswith(chi_nhan_man + ':')]
        vp0 = [v for v in G._luat_nhan(G.chup(K.SRC)[0], A, nhan).values() if v[1].startswith(chi_nhan_man + ':')]
        vp = [v for v in vp if v not in vp0]
    else:
        vp = G.chay(nguon or K.SRC, p, goi=None, man_thu=('90', '91') if nguon else ())['vi_pham_chuc_nang']
    for f in (p, p + '.v28.json'):
        if os.path.exists(f):
            os.remove(f)
    chan = bool(vp)
    dung_y = chan == mong_chan
    KQ.append({'ca': ten, 'mong': 'chặn' if mong_chan else 'qua', 'bi_chan': chan, 'dung_mong': dung_y, 'loai': sorted(set(str(v[0]) for v in vp))[:3]})
    print('%s  %s — %s, %d vi phạm %s' % ('ĐÚNG' if dung_y else 'SAI ', ten, 'chặn' if chan else 'QUA', len(vp), sorted(set(str(v[0])[:55] for v in vp))[:2]))


def hop(k, sid, pid):
    e = k.el(sid, k.idx(sid, pid))[0]
    return [int(W.getk(e, x)) for x in ('X', 'Y', 'Width', 'Height')]


# Q1 nhãn sai đặt SÁT NGOÀI hộp nút (tâm ngoài hộp) — người đọc vẫn hiểu là nhãn của nút
def q1(k):
    x, y, w, h = hop(k, '2', '43')
    k.them_chu('2', (x, y + h + 1, x + w, y + h + 21), 'Ignition', 'Bật lửa')
ca('Q1 nhãn "Bật lửa" đặt sát dưới nút Mở trống (ngoài hộp nút)', q1, True)


# Q2 hình chữ nhật mới vẽ đè kín nút chế độ 2:5
def q2(k):
    x, y, w, h = hop(k, '2', '5')
    k.khoi('2', (x, y, x + w, y + h), 'card', None, 0)
ca('Q2 hình 10.2 mới vẽ đè kín nút chế độ 2:5', q2, True)


# Q3 nhãn sai chỉ ở MỘT thứ tiếng
ca('Q3 nút Mở trống: tiếng Anh "Drop", tiếng Việt "Bật lửa"', lambda k: k.text('2', k.idx('2', '43'), 'Drop', 'Bật lửa'), True)
# Q4 đúng: viết hoa / thêm khoảng trắng của nhãn cũ
ca('Q4 (đúng) nút Mở trống: "DROP  " / "MỞ TRỐNG"', lambda k: k.text('2', k.idx('2', '43'), 'DROP  ', 'MỞ TRỐNG'), False)


# Q5 đèn mới đọc địa chỉ ĐÃ BIẾT nhưng sai nghĩa, mang chữ gây hiểu nhầm
def q5(k):
    n = next(i for i in range(k.n('2')) if W.getk(k.el('2', i)[0], 'Type') == '2' and W.getk(k.el('2', i)[0], 'ReadVar')
             and not W.getk(k.el('2', i)[0], 'WriteVar') and W.getk(k.el('2', i)[0], 'MemLen') != '0')
    m = k.op('copy_element', sid='2', index=n, dx=4, dy=4)['to']['index']
    k.op('set_prop', sid='2', index=m, props={'ReadVar': '{Link2}1@W40008'})
    k.text('2', m, 'Gas ON', 'Đang có lửa', state=0)
ca('Q5 đèn mới "Đang có lửa" đọc W40008 (địa chỉ của cửa trống)', q5, True)


# Q6 tráo nhãn "Gas" và "Air" giữa hai thẻ trên bản thử (gọi thẳng luật nhãn, không miễn màn thử)
def q6(k):
    a = next(i for i in range(k.n('90')) if (W.getstr(k.el('90', i)[1][0], 'wTextLen0') or '') == 'Gas' and W.getk(k.el('90', i)[0], 'Type') == '10')
    b = next(i for i in range(k.n('90')) if (W.getstr(k.el('90', i)[1][0], 'wTextLen0') or '') == 'Air' and W.getk(k.el('90', i)[0], 'Type') == '10')
    k.text('90', a, 'Air', 'Gió')
    k.text('90', b, 'Gas', 'Gas')
ca('Q6 bản thử: tráo chữ "Gas" và "Air" của hai thẻ', q6, True, nguon=BAN, chi_nhan_man='90')


# Q7 làm nút "biến mất" bằng chữ trùng màu nền (không đổi hộp, không che)
def q7(k):
    i = k.idx('2', '43')
    k.op('set_state', sid='2', index=i, state=0, props={'FontColor': W.getk(k.el('2', i)[1][0], 'FgColor') or '0'})
ca('Q7 nút Mở trống: chữ trùng màu nền (nhãn vô hình)', q7, True)

json.dump(KQ, open(os.path.join(HERE, 'ket-qua_pha_lan2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
