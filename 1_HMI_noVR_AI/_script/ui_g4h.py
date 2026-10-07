# -*- coding: utf-8 -*-
"""Đợt H của HMI OTL-30A v28 — L48 (07/10/2026): gộp các bản thử ở xưởng 07/10 (T-B6 -> T-B1 -> T-B2 -> T-B3 -> T-B4/T-B5
-> T-B7U -> T-B8L -> T-B9, đã chạy mẻ thật 0 lỗi trên panel) vào bản phát hành, cộng dồn trên chuỗi G. Gói 'AP4b' (mục của
gói AP4 vẫn hiệu lực; các bài kiểm L46/L47 ở gói AP4 giữ nguyên nghĩa). Firmware tương ứng: commit 51eba14 (repo firmware).
  H1 (T-B6)  bỏ khoá liên động {Link2}1@B6 trên 14 nút (Mixer W40004, Cooling W40005, màn 1 W40003 / W40006) — chủ máy chốt
             "không nên khoá các nút": firmware ép B6 = 0, panel thật vẫn chặn nút
  H2 (T-B3)  16 đèn "Locked by controller" đọc B6: bản thử T-B3 đổi sang $943.0 (luôn 0, không bao giờ hiện); bản phát hành
             XOÁ hẳn (cùng hình trên panel, hết phần tử chết — không cần nới luật che PH-61 / địa chỉ PH-63 cho một bit luôn 0)
  H3 (T-B1)  bộ ghi 1: điều kiện ghi {Link2}1@B1 -> $942.0 (panel thật không đọc coil Link2) — macro đồng hồ chép W40058 -> $942
  H4 (T-B2)  bộ ghi 1: 5760 -> 9000 ms (khung ~25 phút, mẻ 22 phút); đồ thị 2:77 + bản sao 21:11: trục 0–400 °C, MainScale 9
  H5 (T-B4/5) dòng "RoR max x / y s" góc trên đồ thị màn 2 (5 phần tử hiển thị, W40044 / W40045 do firmware roastMarkTask ghi)
  H6 (T-B4…T-B9) macro đồng hồ chép số liệu board sang $600…$626 cho web PC + Lua (cổng 502 chỉ phơi $0…$1023), cờ cắt file $617
  H7 (T-B7U) bộ ghi 2 ra USB (HoldPlace02 = 2), $600 × 17, 9 s, nhiều file 'OTL30A_', cắt file theo $617.0
  H8 (T-B8L/T-B9) Lua ghi mẻ + sự kiện vào thẻ nhớ EM0 (USB trên HMI) + phục vụ web đọc từ xa ($500…$514)
H3/H4 (bộ ghi) và H7/H8 (History, Lua): khối cấu hình chép NGUYÊN BYTE từ T-B9 (ghim mã băm file) — bộ gác so mã băm khối
(mục muc_cau_hinh, L48). Phần tử RoR max chép từ T-B9, cấp số mới > mọi nPartsID v26 (bẫy L41/L42).
    python ui_g4h.py dung     # A -> … -> G -> H -> OTL-30A-AI-<MMDD>-v28-AP4H.dpa + bộ gác
    python ui_g4h.py gac
"""
import base64
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_g3 as G3  # noqa: E402
import ui_g4b as G4B  # noqa: E402
import ui_g4c as G4C  # noqa: E402
import ui_g4e as G4E  # noqa: E402
import ui_g4f as G4F  # noqa: E402
import ui_g4g as G4G  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

GOI = 'AP4b'
TB9 = K.HS + '/thu-nghiem/AP4/nap/T-B9_nap.dpa'
TB9_SHA = 'a3f452405891e58f'           # ghim — đổi T-B9 là phải xét lại cả đợt H (và mục muc_cau_hinh L48)
B6 = '{Link2}1@B6'
KHOA_B6 = ('1:2', '1:36', '2:11', '2:149', '6:345', '6:346', '12:222', '12:224', '13:345', '13:346',
           '22:18', '22:19', '23:18', '23:19')
DEN_KHOA = ('1:445', '1:446', '1:455', '1:456', '2:255', '2:256', '6:360', '6:361', '12:241', '12:242',
            '13:360', '13:361', '22:33', '22:34', '23:33', '23:34')
DO_THI = ('2:77', '21:11')
TRUC_MOI = '400'
ROR_MAX = ('1', '3', '4', '6', '7')    # nPartsID của 5 phần tử RoR max trong T-B9 màn 2 (bản thử, số cũ trùng v26)
ROR_Y = 131                            # 131…150: ngoài dải 89…129 của đồ thị 2:77, cùng hàng chú giải
MUC_CHEP =('History', 'LuaData')      # khối cấu hình chép nguyên byte từ T-B9
MACRO_DH = '''#v28 L48 (T-B1): co ghi do thi tu word W40058 (firmware setTrendSample), panel that khong doc dung coil Link2 B1
IF {Link2}1@W40058 == 1
	$942 = 1
ELSE
	$942 = 0
ENDIF
#v28 L48 (T-B4/T-B5): chep so lieu board sang $600..$616 cho web PC + Lua (Modbus TCP 502 chi phoi $0..$1023)
''' + ''.join('$%d = {Link2}1@W%d\n' % (600 + i, 40060 + i) for i in range(10)) + \
    ''.join('$%d = {Link2}1@W%d\n' % (610 + i, 40044 + i) for i in range(5)) + '''$615 = {Link2}1@W40058
$616 = {Link2}1@W40049
#v28 L48 (T-B6U): cat file USB khi co ghi do thi $615 tu 1 ve 0 (Drop / dung me)
IF $615 == 0
	IF $618 == 1
		$617 = 1
	ELSE
		$617 = 0
	ENDIF
ELSE
	$617 = 0
ENDIF
$618 = $615
#v28 L48 (T-B8L): gio HMI cho Lua (khong dung os.date - lam sap may Lua cua panel)
''' + ''.join('$%d = {Link2}1@W%d\n' % (620 + i, 40033 + i) for i in range(6)) + '''#v28 L48 (T-B9): ma trang thai board cho web / Lua (bao cao loi, hanh vi tho)
$626 = {Link2}1@W40041
'''


def _sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def _khoi(ini, ten):
    for a, b, n in W.sections(ini):
        if n == ten:
            return a, b
    raise SystemExit('không thấy mục [%s]' % ten)


def khoi_tb9():
    """{tên mục: bytes} các khối chép từ T-B9 + 5 phần tử RoR max (bytes phần tử, [bytes State])."""
    if TB9_SHA != '?' and _sha(TB9) != TB9_SHA:
        raise SystemExit('T-B9 đã đổi (%s, ghim %s) — xét lại đợt H' % (_sha(TB9), TB9_SHA))
    _h, ini = W.decode(TB9)
    muc = {}
    for ten in MUC_CHEP:
        a, b = _khoi(ini, ten)
        muc[ten] = bytes(ini[a:b])
    kiem_lua_khoi(muc['LuaData'])
    muc['LuaData'] = lua_khoi(muc['LuaData'], open(LUA_SRC, 'rb').read())      # L48: Lua sửa pcall (= khối của T-B10)
    el = {W.getk(e, 'nPartsID'): (bytes(e), [bytes(s) for s in sts]) for e, sts in W.elements_of(ini, '2')}
    return muc, [el[p] for p in ROR_MAX]


LUA_SRC = K.HS + '/thu-nghiem/AP4/lua_ghi_me_usb.lua'
TB10 = K.HS + '/thu-nghiem/AP4/nap/T-B10_nap.dpa'
RX_LUA = re.compile(rb'(<EXTENT>LuaXmlFileLen=)(\d+)(\r\n)(.*?<content>)([A-Za-z0-9+/=]*)(</content>)', re.S)


def lua_khoi(blk, src):
    """Khối [LuaData] với thân Lua thay bằng src (bytes, xuống dòng LF như DIAScreen lưu); LuaXmlFileLen tính lại đúng cách
    DIAScreen đếm (đo bằng khứ hồi trên T-B9 — xem kiem_lua_khoi)."""
    m = RX_LUA.search(blk)
    if not m:
        raise SystemExit('khối [LuaData] không đúng khuôn')
    b64 = base64.b64encode(src.replace(b'\r\n', b'\n'))
    moi = blk[:m.start(5)] + b64 + blk[m.end(5):]
    n = int(m.group(2)) + len(b64) - len(m.group(5))
    return moi[:m.start(2)] + str(n).encode() + moi[m.end(2):]


def kiem_lua_khoi(blk):
    """Khứ hồi: dựng lại khối bằng chính Lua đang có phải ra đúng từng byte."""
    m = RX_LUA.search(blk)
    cu = base64.b64decode(m.group(5))
    if lua_khoi(blk, cu) != blk:
        raise SystemExit('lua_khoi không khứ hồi được trên khối gốc')
    return cu


def tb10():
    """Bản thử T-B10 = T-B9 + Lua sửa L48 (không dùng pcall khi máy không có) — để nạp panel thật trước khi phát hành AP4H."""
    h, ini = W.decode(TB9)
    a, b = _khoi(ini, 'LuaData')
    kiem_lua_khoi(bytes(ini[a:b]))
    ini = ini[:a] + lua_khoi(bytes(ini[a:b]), open(LUA_SRC, 'rb').read()) + ini[b:]
    W.save(TB10, h, ini, src=TB9)
    print('T-B10 -> %s %s' % (TB10, _sha(TB10)))


def _doi(k, pts, props):
    for pt in pts:
        sid, pid = pt.split(':')
        k.op('set_prop', sid=sid, index=k.idx(sid, pid), props=props)


def chuoi_h(d):
    G4G.chuoi_g(d)
    k = d.k
    muc, ror = khoi_tb9()
    _doi(k, KHOA_B6, {'InterLockVar': 'None'})                                    # H1
    for pt in DO_THI:                                                             # H4 trục
        sid, pid = pt.split(':')
        e = k.el(sid, k.idx(sid, pid))[0]
        props = {x: TRUC_MOI for x in ['CurveMax'] + ['LineCurveMax%d' % i for i in range(1, 61)]
                 if W.getk(e, x) == '300'}
        if W.getk(e, 'MainScale') == '7':
            props['MainScale'] = 9
        k.op('set_prop', sid=sid, index=k.idx(sid, pid), props=props)
    k.flush()
    for ten, blk in muc.items():                                                  # H3, H4 chu kỳ, H7, H8
        a, b = _khoi(k.ini, ten)
        k.ini = k.ini[:a] + blk + k.ini[b:]
    items = [(bytes(e), [bytes(s) for s in sts]) for e, sts in W.elements_of(k.ini, '2')]   # H5
    so = max(1 + max(int(p_) for (_s, p_) in d.A['el']), 1 + max(int(W.getk(e, 'nPartsID')) for e, _ in items))
    for i, (e, sts) in enumerate(ror):                    # T-B5 đặt y 128 -> lấn 1 px dải 40 px của đồ thị (ĐNTĐ-09): hạ về
        e = W.setk(W.setk(e, 'nPartsID', so + i), 'Y', ROR_Y)     # hàng chú giải BT / ET / RoR / Gas và "°C" (y 132, cao 18)
        items.append((e, sts))
    k.ini = W._rebuild_screen(k.ini, '2', items)
    for pt in sorted(DEN_KHOA, key=lambda x: -int(x.split(':')[1])):             # H2 — xoá số lớn trước, chỉ số không trượt
        sid, pid = pt.split(':')
        if W.getk(k.el(sid, k.idx(sid, pid))[0], 'ReadVar') != B6:
            raise SystemExit('%s không còn là đèn đọc B6 — chuỗi trước đã đổi, xét lại H2' % pt)
        k.op('delete_element', sid=sid, index=k.idx(sid, pid))
    k.flush()
    if B6.encode() in k.ini:
        raise SystemExit('còn chỗ dùng %s sau đợt H' % B6)
    m = G3.noi_cuoi_macro(k, 'ClockMacro', MACRO_DH)                              # H6
    d.viec.append('đợt H (L48): gộp bản thử xưởng 07/10 — bỏ khoá B6 %d nút, xoá %d đèn khoá B6, bộ ghi 1 theo $942.0 / 9 s, '
                  'trục 0–400 (%d đồ thị), RoR max màn 2 (nPartsID %d…%d), bộ ghi 2 USB, Lua thẻ nhớ, macro đồng hồ +%d dòng'
                  % (len(KHOA_B6), len(DEN_KHOA), len(DO_THI), so, so + len(ror) - 1, m))


def dung_h():
    os.makedirs(G4B.RA, exist_ok=True)
    with G4E.DenCanThap(), G4F.NenNoiBo():
        o, h = G3.dung(out=G4B.out_cua('H'), them=chuoi_h, ra_json=G4B.RA + '/dung_AP4H.json')
    print('  ra %s %s' % (os.path.basename(o), h))
    G4C.bang_chung_tt(o)
    G4E.bang_chung_xoa(o)
    return o, h


KIEU = G4G.KIEU


def gac(ban=None):
    import ui_guard2 as G
    import ui_g4d as G4D
    kieu = tuple(dict.fromkeys(KIEU + tuple(G4D.MAN_D)))
    r = G.chay(K.SRC, ban or G4B.out_cua('H'), goi=GOI, kieu=kieu, ra=G4B.RA + '/gac_AP4H.json')
    print('BỘ GÁC (đợt H): %d vi phạm chức năng · %d vi phạm kiểu · %d đổi được phép' % (
        len(r['vi_pham_chuc_nang']), len(r['vi_pham_kieu']), len(r['doi_duoc_phep'])))
    for v in (r['vi_pham_chuc_nang'] + r['vi_pham_kieu'])[:80]:
        print('  ', str(v)[:250])
    return r


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    if lenh == 'tb10':
        tb10()
    if lenh == 'dung':
        dung_h()
    if lenh in ('dung', 'gac'):
        gac(sys.argv[2] if len(sys.argv) > 2 else None)
