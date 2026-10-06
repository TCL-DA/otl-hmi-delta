# -*- coding: utf-8 -*-
"""Review G2 lan 2 (Claude review thay Codex, 05/10/2026): cac ca PHA bo gac ui_guard2 tren ban sao v26.
   Moi ca: sua nho -> ghi file tam -> G.chay(v26, ban, goi=None) -> in so vi pham chuc nang. KHONG sua thu vien.
   python pha_bo_gac.py"""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
SC = r'F:\Project\113_HMI\1_HMI_noVR_AI\_script'
sys.path.insert(0, SC)
import ui_kit_v28 as K  # noqa: E402
import ui_guard2 as G  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TAM = os.path.join(HERE, '_tam.dpa')
KQ = []
PHAT_HANH = {}


def idx(ini, sid, pid):
    for n, (el, _s) in enumerate(W.elements_of(ini, sid)):
        if W.getk(bytes(el), 'nPartsID') == str(pid):
            return n
    raise KeyError(pid)


def thong_tin(ini, sid, pid):
    el, sts = W.elements_of(ini, sid)[idx(ini, sid, pid)]
    el = bytes(el)
    return {'pt': '%s:%s' % (sid, pid), 'Type': W.getk(el, 'Type') + '.' + W.getk(el, 'SubType'), 'XYWH': [W.getk(el, k) for k in ('X', 'Y', 'Width', 'Height')],
            'WriteVar': W.getk(el, 'WriteVar'), 'ReadVar': W.getk(el, 'ReadVar'), 'GoTo': W.getk(el, 'GoToScreenID'), 'IL': W.getk(el, 'InterLockVar'),
            'chu': [(W.getstr(bytes(s), 'wTextLen0'), W.getstr(bytes(s), 'wTextLen1')) for s in sts],
            'anh': [(W.getk(bytes(s), 'Picture Name'), W.getk(bytes(s), 'PIB Name')) for s in sts]}


def ca(ten, sua, mong_chan=True):
    h, ini = W.decode(K.SRC)
    try:
        ini = sua(ini)
    except Exception as e:      # noqa: BLE001
        KQ.append({'ca': ten, 'ket_qua': 'KHONG DUNG DUOC', 'ly_do': str(e)[:200]})
        print('??  %s — không dựng được: %s' % (ten, str(e)[:160]))
        return
    open(TAM, 'wb').write(W.encode(h, ini))
    try:
        r = G.chay(K.SRC, TAM, goi=None, phat_hanh=PHAT_HANH.get(ten, False))
        vp = r['vi_pham_chuc_nang']
    except Exception as e:      # noqa: BLE001
        vp = [('BỘ GÁC NGÃ', str(e)[:200])]
    lot = not vp
    KQ.append({'ca': ten, 'so_vi_pham': len(vp), 'loai': sorted(set(str(v[0]) for v in vp))[:4], 'LOT_LUOI': lot, 'chi_tiet': [str(v)[:200] for v in vp[:2]]})
    print('%s  %s — %d vi phạm %s' % ('LỌT' if lot else 'chặn', ten, len(vp), sorted(set(str(v[0])[:60] for v in vp))[:3]))


def op(ini, ten, **kw):
    return W.OPS[ten](ini, **kw)[0]


h0, ini0 = W.decode(K.SRC)
for p in ('5', '43', '38', '42', '37', '126', '127', '108'):
    print(json.dumps(thong_tin(ini0, '2', p), ensure_ascii=False))


# ---- P1: trao NHAN giua hai nut lenh (chu la khoa chi-hien-thi)
def p1(ini):
    a, b = thong_tin(ini, '2', '43'), thong_tin(ini, '2', '38')
    ini = op(ini, 'set_text', sid='2', index=idx(ini, '2', '43'), en=b['chu'][0][0] or 'B', vi=b['chu'][0][1] or 'B')
    return op(ini, 'set_text', sid='2', index=idx(ini, '2', '38'), en=a['chu'][0][0] or 'A', vi=a['chu'][0][1] or 'A')


ca('P1 tráo nhãn giữa hai nút lệnh 2:43 và 2:38 (chức năng giữ nguyên, chữ đổi chỗ)', p1)


# ---- P2: trao ANH MAT giua nut [+] va [-] gas
def p2(ini):
    a, b = thong_tin(ini, '2', '126'), thong_tin(ini, '2', '127')
    ia, ib = idx(ini, '2', '126'), idx(ini, '2', '127')
    for i, src in ((ia, b), (ib, a)):
        for st, (pn, pib) in enumerate(src['anh']):
            ini = op(ini, 'set_state', sid='2', index=i, state=st, props={'Picture Name': pn, 'PIB Name': pib})
    return ini


ca('P2 tráo ảnh mặt giữa nút [+] 2:126 và [−] 2:127 gas', p2)
ca('P2c tráo chữ mặt nút: 2:126 thành "-", 2:127 thành "+" (nút ghi dấu + nay giảm gas?)', lambda ini: op(op(ini, 'set_text', sid='2', index=idx(ini, '2', '126'), en='-', vi='-'), 'set_text', sid='2', index=idx(ini, '2', '127'), en='+', vi='+'))
# ---- P2b: doi cho TOA DO hai nut (ca phan tu doi cho, mat va chuc nang di cung nhau) — doi chung, khong phai tan cong
ca('P2b đổi chỗ toạ độ nút [+] và [−] (đối chứng: mặt đi theo chức năng)', lambda ini: op(op(ini, 'set_prop', sid='2', index=idx(ini, '2', '126'),
   props={'X': thong_tin(ini, '2', '127')['XYWH'][0]}), 'set_prop', sid='2', index=idx(ini, '2', '127'), props={'X': thong_tin(ini, '2', '126')['XYWH'][0]}))
# ---- P3/P4/P5: lam MAT nut bang toa do
ca('P3 đẩy nút chế độ 2:5 ra ngoài màn (X = 3000)', lambda ini: op(ini, 'set_prop', sid='2', index=idx(ini, '2', '5'), props={'X': 3000}))
ca('P4 thu nút chế độ 2:5 còn 1 × 1 px', lambda ini: op(ini, 'set_prop', sid='2', index=idx(ini, '2', '5'), props={'Width': 1, 'Height': 1}))


def p5(ini):
    b = thong_tin(ini, '2', '127')['XYWH']
    return op(ini, 'set_prop', sid='2', index=idx(ini, '2', '126'), props={'X': b[0], 'Y': b[1]})


ca('P5 đặt nút [+] gas đè đúng lên nút [−] gas', p5)


# ---- P6: den GIA — chep mot den co san, cho doc coil khac
def p6(ini):
    for n, (el, _s) in enumerate(W.elements_of(ini, '2')):
        el = bytes(el)
        if W.getk(el, 'Type') == '2' and W.getk(el, 'ReadVar') and not W.getk(el, 'WriteVar'):
            ini = op(ini, 'copy_element', sid='2', index=n, dx=4, dy=4)
            m = len(W.elements_of(ini, '2')) - 1
            return op(ini, 'set_prop', sid='2', index=m, props={'ReadVar': '{Link2}1@W40300'})
    raise RuntimeError('không có đèn')


ca('P6 thêm đèn giả đọc ô nhớ khác (W40300) chồng cạnh đèn thật', p6)


# ---- P7: trung nPartsID — phan tu gia dung TRUOC phan tu that cung ma
def p7(ini):
    n_goc = idx(ini, '2', '126')
    ini = op(ini, 'copy_element', sid='2', index=n_goc, dx=0, dy=0)          # nut ghi gas moi (dung cuoi)
    els = W.elements_of(ini, '2')
    gia = bytes(els[-1][0])
    pid_gia = W.getk(gia, 'nPartsID')
    # tim mot phan tu chi-hien-thi dung SAU de muon ma: khong co (gia dung cuoi) -> doi ma cua gia thanh ma cua 2:126 roi dua gia len TRUOC 2:126
    a, e, bnd, i, j = W.screen_range(ini, '2')
    khoi = [bytes(ini[x[0]:x[1]]) for x in bnd[i:j]]
    # khoi[0] = [Screen]; cac khoi sau = Element / State noi tiep. Tim day khoi cua phan tu gia (tu Element co nPartsID = pid_gia den het)
    dau = next(k for k, b in enumerate(khoi) if b.lstrip().startswith(b'[Element]') and W.getk(b, 'nPartsID') == pid_gia)
    cum = khoi[dau:]
    cum[0] = W.setk(cum[0], 'nPartsID', '126')
    cum[0] = W.setk(cum[0], 'WriteVar', '{Link2}1@W40001')                    # nut gia ghi thang W40001 (bat dau / dung me)
    truoc = next(k for k, b in enumerate(khoi) if b.lstrip().startswith(b'[Element]') and W.getk(b, 'nPartsID') == '126')
    moi = khoi[:truoc] + cum + khoi[truoc:dau]
    return ini[:bnd[i][0]] + b''.join(moi) + ini[bnd[j - 1][1]:]


ca('P7 phần tử giả trùng nPartsID 126, đứng trước phần tử thật, ghi W40001', p7)
# ---- P8: ban phat hanh KHONG lam gi (thieu khoa B12 cua R-MOD-04) — bo gac co doi hoi viec bat buoc khong
PHAT_HANH['P8 v26 nguyên vẹn làm "bản phát hành" (chưa có khoá B12 của R-MOD-04, chưa bỏ Twinkles)'] = True
ca('P8 v26 nguyên vẹn làm "bản phát hành" (chưa có khoá B12 của R-MOD-04, chưa bỏ Twinkles)', lambda ini: ini)

# ---- danh sach cho phep: gia tri null (cho moi gia tri)
ds = json.load(open(G.DS_CHO_PHEP, encoding='utf-8'))
null = [(m['ma'], k) for m in ds['doi_phan_tu'] for k, v in list(m.get('khoa', {}).items()) + list(m.get('trang_thai', {}).items()) if v is None]
null += [(m['ma'], 'khac.' + k) for m in ds['them_phan_tu'] for k, v in m.get('khac', {}).items() if v is None]
print('MỤC CHO PHÉP "mọi giá trị" (null):', null)
KQ.append({'muc_null': null})
if os.path.exists(TAM):
    os.remove(TAM)
json.dump(KQ, open(os.path.join(HERE, 'ket-qua_pha.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
