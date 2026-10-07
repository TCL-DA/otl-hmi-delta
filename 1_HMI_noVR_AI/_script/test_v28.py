# -*- coding: utf-8 -*-
"""AP2 bước 4 — TEST thư viện v28 trên BẢN SAO v26 (không bao giờ ghi v26/v27). Sửa sau review G2 của Codex (CX-01…CX-08).

    python test_v28.py don-vi     luật Kit + bộ gác (E2): mỗi lỗi cài sẵn phải bị bắt, mỗi ca ĐÚNG phải qua. Gồm các ca phá của Codex:
                                  macro START tuỳ ý, FILL/BMOV theo dải, bỏ IF, coil chỉ nằm trong chú thích, kênh chép đồ thị
                                  10/60, TriggerVar, WriteLink, ô nhập mới thiếu khoá / sai chiều khoá, xoá màn còn chỗ trỏ tới…
    python test_v28.py dung       HAI bản thử, cùng thành phần, khác cách vẽ chữ tĩnh:
                                    thu-nghiem/OTL30A-T-AP2.dpa   'chay' — chữ tĩnh vẽ lúc chạy (đề nghị ĐNTĐ-15)
                                    thu-nghiem/OTL30A-T-AP2A.dpa  'anh'  — chữ tĩnh dạng ảnh (đúng R-TXT-02 của hồ sơ Rev 5)
                                  màn thử 90 (màn vận hành dựng bằng bản sao phần tử màn 2 + mọi thành phần) và 91 (thành phần
                                  màn phụ) + áp CUR-01 lên đồ thị THẬT 2:77; chạy ui_guard2 (CURSOR-PROOF-17); kiểm khoá liên động
                                  của từng thành phần trên FILE đã lưu (E2)
    python test_v28.py bien-dich  DIAScreen dịch cả hai + dpa_exact_lint EN và VI, dải giá trị thật gồm RoR âm và giờ 2 chữ số
                                  (CURSOR-PROOF-18); so lỗi màn 2 với v26; bản 'anh': MỌI ảnh chữ phải có mực, đúng số dòng (E3 cấu trúc)
    python test_v28.py chay       HMIApp (state v28-thi-cong), CẢ HAI bản: đặt trạng thái xác định (đọc lại B3, W40001, W40151…)
                                  rồi chụp 90 ở ba trạng thái A / B / C và 91, EN + VI. Với từng ảnh: chữ nào PHẢI hiện (tính từ
                                  bộ nhớ đọc lại) thì phải đo được mực, đúng số dòng; lề mực tới khung; nhãn đổi theo ngôn ngữ;
                                  biển cấm hiện đúng chỗ và khoảng cách tới chữ (số liệu cho ĐNTĐ-16). Chạm thử ±, khoá B12/B13,
                                  ô lệnh, điều hướng, nguồn gas — cùng một ma trận cho cả hai bản (E3)
    python test_v28.py tu-kiem-do bộ ĐO lề tự kiểm trên ảnh đã chụp (không cần HMIApp): ảnh trắng, xoá một chữ, cài mực cách mép
                                  khung 1 / 2 / 4 / 7 / 8 px, vạch ngang giữa hộp — phép đo phải báo đúng (CX-05)
    python test_v28.py het
Kết quả: <hồ sơ>/thu-nghiem/AP2/ket-qua_<phần>.json + ảnh. Mã thoát 1 khi có mục không đạt.
"""
import collections
import json
import os
import re
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_parts_v28 as P  # noqa: E402
import ui_guard2 as G  # noqa: E402
import ui_macro28 as MC  # noqa: E402
import mau_macro_c5 as MM  # noqa: E402
import dpa_writer as W  # noqa: E402
import dpa_parser as dpa  # noqa: E402
import dpa_macro_compiler as mcc  # noqa: E402
import t_alarm_macro as TM  # noqa: E402

TN = K.HS + '/thu-nghiem'
RA = TN + '/AP2'
BAN = {'chay': TN + '/OTL30A-T-AP2.dpa', 'anh': TN + '/OTL30A-T-AP2A.dpa'}
TEN = {'chay': 'OTL30A-T-AP2', 'anh': 'OTL30A-T-AP2A'}
# bản ĐỐI CHỨNG không chữ của từng bản thử: cùng bố cục, mặt nút, icon, ô số, khoá — mọi chuỗi của màn 90 / 91 để rỗng.
# Chụp cùng trạng thái bộ nhớ rồi lấy hiệu hai ảnh là ra đúng mực chữ (CX-05)
BAN0 = {'chay': TN + '/OTL30A-T-AP2-0.dpa', 'anh': TN + '/OTL30A-T-AP2A-0.dpa'}
TEN0 = {'chay': 'OTL30A-T-AP2-0', 'anh': 'OTL30A-T-AP2A-0'}
T90, T91 = '90', '91'
CHEP = {1: '$961', 4: '$964', 5: '$965', 6: '$966'}          # CUR-01: gas · RoR · ET · BT (T-CURSOR)
ME = '$994'                                                   # địa chỉ THỬ cho 'trạng thái mẻ' (W40001 bị macro nền của v26 ghi đè)
LE_NHAN = {'chay': P.LE, 'anh': 4}                            # lề nhãn ô lệnh: bản ảnh chữ phải nới còn 4 px (cái giá ghi ở ĐNTĐ-15)
os.makedirs(RA, exist_ok=True)
KQ = []


def kiem(ten, dat, chi_tiet=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'chi_tiet': str(chi_tiet)[:400]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % str(chi_tiet)[:200]) if chi_tiet else ''))


def luu_kq(phan):
    json.dump(KQ, open('%s/ket-qua_%s.json' % (RA, phan), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    n = sum(1 for x in KQ if x['dat'])
    print('KET QUA %s: %d/%d dat' % (phan, n, len(KQ)))
    return n == len(KQ)


# ================================================================== 1. đơn vị
def _co_vp(r, chu_):
    return [v for v in r['vi_pham_chuc_nang'] + r['vi_pham_kieu'] if chu_ in str(v[0])]


def _thu_gac(ten, sua, goi=None, man_thu=(), kieu=(), mong=None, khong=None, cach='anh', tho=False, bang_chung=None, no=None, trong=None, phat_hanh=False):
    """Dựng bản sửa nhỏ từ v26 bằng hàm sua(k), chạy bộ gác, kiểm có / không có loại vi phạm mong đợi.
    mong: chuỗi (hoặc bộ chuỗi) phải có trong loại vi phạm · khong='': không được có vi phạm chức năng nào · trong: chuỗi phải
    có trong chi tiết của vi phạm 'mong' · no: số 'nợ bàn giao' phải đúng · tho=True: ghi thẳng, không qua dpa_validate của Kit
    (ca phá mà chính công cụ ghi cũng từ chối)."""
    k = K.Kit28(chu_tinh=cach)
    sua(k)
    p = '%s/_don-vi_%03d.dpa' % (RA, len(KQ))                # tên ca có ':' và dấu — không dùng làm tên file
    if tho:
        ini_ = k.chot()
        if getattr(k, 'sau_cung', None):                    # sửa thẳng trên bytes sau khi Kit chốt (ca mà Kit tự chặn khi lưu)
            ini_ = k.sau_cung(ini_)
        open(p, 'wb').write(W.encode(k.head, ini_))
    else:
        k.save(p)
    r = G.chay(K.SRC, p, goi=goi, man_thu=man_thu, kieu=kieu, bang_chung=bang_chung, phat_hanh=phat_hanh)
    tat = r['vi_pham_chuc_nang'] + r['vi_pham_kieu']
    for m in ((mong,) if isinstance(mong, str) else (mong or ())):
        co = _co_vp(r, m)
        if trong:
            co = [v for v in co if trong in str(v)]
        kiem('bộ gác bắt: %s' % ten, co, (str(co[0])[:170] if co else [v[0] for v in tat][:4]))
    if khong is not None:
        vp = r['vi_pham_chuc_nang'] + ([v for v in r['vi_pham_kieu'] if khong in str(v[0])] if khong else [])
        kiem('bộ gác cho qua: %s' % ten, not vp, vp[:3] or sorted(set(str(x[-1]) for x in r['doi_duoc_phep']))[:4])
    if no is not None:
        kiem('bộ gác ghi %d nợ bàn giao: %s' % (no, ten), len(r['no_ban_giao']) == no, r['no_ban_giao'][:2])
    for f in (p, p + '.v28.json'):
        if os.path.exists(f):
            os.remove(f)
    return r


def _tu_choi(ten, ham):
    try:
        ham()
        kiem('Kit từ chối: %s' % ten, False)
    except K.LoiKit as e:
        kiem('Kit từ chối: %s' % ten, True, e)


def _dich(cau):
    """Danh sách câu chữ -> dòng macro đã dịch [(mã, chuỗi, cờ)]."""
    return dpa.macro_parse(mcc.compile_text('\n'.join(cau) + '\n')[0])


def _ghi_macro(k, cau, kind, sid=None, pid=None):
    """Ghi macro dạng chữ qua công cụ chuẩn (dpa_macro_write)."""
    kw = {'code': '\n'.join(cau) + '\n', 'kind': kind}
    if sid:
        kw.update(sid=sid, index=k.idx(sid, pid))
    k.op('macro_write', **kw)


def _ghi_macro_tho(k, dong, kind, noi_cuoi=False):
    """Ghi THẲNG dãy dòng đã dịch vào macro chung (không qua trình dịch). noi_cuoi=True: giữ nguyên từng byte thân cũ rồi nối
    thêm (cách AP3 nối macro báo mất nhịp — PH-24)."""
    k.flush()
    a, b, key = TM._macro_span(k.ini, None, None, kind, None)
    body = mcc.build(dong)
    if noi_cuoi:
        cu = k.ini[a:b]
        body = cu[cu.index(b'\r\n') + 2:] + body[len(mcc.HDR):]
    k.ini = k.ini[:a] + ('%s=%d\r\n' % (key, len(body))).encode() + body + k.ini[b:]


def _dat_tho(k, sid, pid, key, val, state=None):
    """Đặt thẳng một khoá của phần tử (hoặc State) có sẵn — bỏ qua mọi kiểm tra của Kit, để cài lỗi."""
    it = k._item(sid, k.idx(sid, pid))
    if state is None:
        it[0] = W.setk(it[0], key, val)
    else:
        it[1][state] = W.setk(it[1][state], key, val)
    k._dirty = True


def don_vi_kit():
    for co, dam, vai, ok in ((16, 0, 'nhan', True), (18, 1, 'nut', True), (12, 0, 'truc', True), (18, 0, 'nhan', False),
                             (26, 1, 'so-the', False), (12, 0, 'nhan', False), (14, 0, 'nhan', False), (64, 1, 'pv', True)):
        try:
            K.kiem_co(co, dam, vai)
            kq = True
        except K.LoiKit:
            kq = False
        kiem('kiem_co(%d, %s, %s) %s' % (co, 'đậm' if dam else 'thường', vai, 'nhận' if ok else 'từ chối'), kq == ok)
    kiem('hex_mau COLORREF', K.hex_mau(16777215) == '#FFFFFF' and K.hex_mau(255) == '#FF0000' and K.hex_mau(15724012) == '#ECEDEF')
    # ngắt dòng cứng (PH-42), bề rộng theo cách vẽ (PH-45), giới hạn dòng so bằng CẬN TRÊN ở mọi nhánh (CX-07)
    kiem("ngat_dong: 'Gas command' giới hạn 72 -> 2 dòng tại dấu cách", K.ngat_dong('Gas command', 16, 0, 80, 'chay', 0, 72) == ['Gas', 'command'])
    kiem("ngat_dong: giữ chỗ \\r\\n có sẵn", K.ngat_dong('Quạt\r\nlàm nguội', 16, 0, 80, 'chay', 0, 72) == ['Quạt', 'làm nguội'])
    kiem("ngat_dong: 'command' cận trên đúng 72 px vừa giới hạn 72 (không nới, không siết)", K.ngat_dong('command', 16, 0, 80, 'chay', 0, 72) == ['command'],
         K.rong_chu('command', 16, 0, 0, 'chay', True))
    _tu_choi("dòng một từ dài hơn hộp ('Afterburner' ảnh chữ, hộp 80)", lambda: K.ngat_dong('Afterburner', 16, 0, 80, 'anh', 0, 72))
    _tu_choi("CX-07: 'WWWWW' cận trên 76 px với giới hạn dòng 72 (ca của Codex)", lambda: K.ngat_dong('WWWWW', 16, 0, 80, 'chay', 0, 72))
    _tu_choi("CX-07: nhánh đã có \\r\\n vẫn giữ giới hạn dòng ('Gas\\r\\nWWWWW')", lambda: K.ngat_dong('Gas\r\nWWWWW', 16, 0, 80, 'chay', 0, 72))
    _tu_choi("CX-07: ảnh chữ 'Gas\\r\\ncommand' cận trên 79,8 px với giới hạn 72", lambda: K.ngat_dong('Gas\r\ncommand', 16, 0, 80, 'anh', 0, 72))
    kiem("CX-07: cùng chuỗi qua khi nơi gọi KHAI RÕ giới hạn 80", K.ngat_dong('Gas\r\ncommand', 16, 0, 80, 'anh', 0, 80) == ['Gas', 'command'])
    kiem("CX-07: dòng có \\r\\n còn vượt thì ngắt tiếp ở dấu cách", K.ngat_dong('Tray discharge\r\nnow', 16, 0, 80, 'chay', 0, 72) == ['Tray', 'discharge', 'now'])
    _tu_choi("xuống dòng bằng \\n đứng một mình", lambda: K.ngat_dong('Drum\ndrop', 16, 0, 80, 'chay'))
    kiem('rong_chu: ảnh chữ thường rộng hơn vẽ lúc chạy', K.rong_chu('command', 16, 0, 0, 'anh') > K.rong_chu('command', 16, 0, 0, 'chay') + 5,
         '%.1f > %.1f' % (K.rong_chu('command', 16, 0, 0, 'anh'), K.rong_chu('command', 16, 0, 0, 'chay')))
    kiem("ĐNTĐ-15 (A): Kit28() mặc định vẽ chữ tĩnh lúc chạy", K.Kit28().chu_tinh == 'chay')
    k = K.Kit28(chu_tinh='anh')
    i = k.idx('2', 27)                                        # chữ '°C' nằm trong khối trắng 2:20
    m, ly = k.nen_duoi('2', i)
    kiem('nen_duoi: chữ trong khối trắng -> #FFFFFF', m == '#FFFFFF', ly)
    i2 = k.them_chu('2', (800, 60, 900, 80), 'x', 'x', 'nhan', 'ink', 'l', nen='#000000')   # vắt qua mép khối 2:20 (829..1020)
    m2, ly2 = k.nen_duoi('2', i2)
    kiem('nen_duoi: chữ vắt qua mép khối -> không có một màu', m2 is None, ly2)
    st = k.el('2', i2)[1][0]
    kiem('chữ mượt dạng ảnh: cả 6 khoá màu = màu nền (PH-40)', all(K.hex_mau(W.getk(st, x)) == '#000000' for x in K.FILLK),
         {x: W.getk(st, x) for x in K.FILLK})
    _tu_choi('Arial Narrow cho chữ tĩnh dạng ảnh (PH-41)', lambda: k.them_chu('2', (10, 10, 200, 30), 'Fan', 'Fan', 'nhan', hep=True))
    _tu_choi('chữ một dòng không vừa hộp (mot_dong)', lambda: k.them_chu('2', (10, 10, 60, 30), 'Gas command', 'Lệnh gas', 'nhan', nen='page', mot_dong=True))
    _tu_choi('2 dòng trong hộp cao 20', lambda: k.them_chu('2', (10, 10, 82, 30), 'Gas command', 'Lệnh gas', 'nhan', nen='page'))
    kc = K.Kit28(chu_tinh='chay')
    _tu_choi('Arial Narrow cho chữ có dấu, chữ vẽ lúc chạy (PH-37)', lambda: kc.them_chu('2', (10, 10, 200, 30), 'Fan', 'Quạt làm nguội', 'nhan', nen='page', hep=True))
    ic = kc.them_chu('2', (10, 10, 200, 30), 'Afterburner', 'Buồng đốt khói', 'nhan', nen='page', hep='en')
    ec, sc = kc.el('2', ic)
    kiem("chữ vẽ lúc chạy: hep='en' -> UseBMPText=0, khe EN Arial Narrow, khe VI Arial", W.getk(ec, 'UseBMPText') == '0'
         and W.getk(sc[0], 'FontName0') == 'Arial Narrow' and W.getk(sc[0], 'FontName1') == 'Arial',
         (W.getk(ec, 'UseBMPText'), W.getk(sc[0], 'FontName0'), W.getk(sc[0], 'FontName1')))
    # CX-07 ở mức thành phần: ô lệnh bản ảnh chữ với lề mặc định 8 phải bị từ chối; khai rõ lề 4 thì dựng được
    ka = K.Kit28(chu_tinh='anh')
    ka.op('clone_screen', sid='23', new_id=T90, name_en='T', name_vi='T')
    b_ = ka.op('copy_element', sid='2', index=ka.idx('2', 37), to_screen=T90, x=0, y=0)['to']['index']
    _tu_choi("CX-07: o_lenh bản ảnh chữ, lề mặc định 8 ('Gas\\r\\ncommand')", lambda: P.o_lenh(ka, T90, b_, K.L['dock'][0], 'lua', 'Gas\r\ncommand', 'Lệnh gas'))
    try:
        P.o_lenh(ka, T90, b_, K.L['dock'][0], 'lua', 'Gas\r\ncommand', 'Lệnh gas', le_nhan=4)
        kiem('CX-07: o_lenh bản ảnh chữ dựng được khi nơi gọi khai rõ le_nhan=4', True)
    except K.LoiKit as e:
        kiem('CX-07: o_lenh bản ảnh chữ dựng được khi nơi gọi khai rõ le_nhan=4', False, e)
    # PH-43: hai chữ tĩnh dạng ảnh trùng chuỗi + kiểu, khác căn lề -> Kit từ chối lưu
    kx = K.Kit28(chu_tinh='anh')
    kx.them_chu('2', (10, 10, 70, 30), 'rpm', 'rpm', 'nhan', 'ink', 'l', nen='page')
    kx.them_chu('2', (10, 40, 70, 60), 'rpm', 'rpm', 'nhan', 'ink', 'r', nen='page')
    _tu_choi('lưu khi hai ảnh chữ trùng nhau khác căn lề (PH-43)', lambda: kx.save(RA + '/_don-vi_ph43.dpa'))
    i36 = k.idx('2', 36)                                      # PH-39: kiểu bit/word của đèn phải khớp địa chỉ
    k.dat_doc('2', i36, '{Link2}1@B13')
    e36 = k.el('2', i36)[0]
    kiem('Kit: đèn đọc coil -> kiểu bit MemLen=0 (PH-39)', W.getk(e36, 'MemLen') == '0' and W.getk(e36, 'ReadVar') == '{Link2}1@B13',
         'MemLen=%s ReadMemType=%s' % (W.getk(e36, 'MemLen'), W.getk(e36, 'ReadMemType')))
    k.dat_doc('2', i36, '{Link2}1@W40060')
    e36 = k.el('2', i36)[0]
    kiem('Kit: đèn đọc word -> MemLen=1 (PH-39)', W.getk(e36, 'MemLen') == '1' and W.getk(e36, 'ReadMemType') == '0',
         'MemLen=%s ReadMemType=%s' % (W.getk(e36, 'MemLen'), W.getk(e36, 'ReadMemType')))
    _tu_choi('đèn đọc bit-trong-word của link (PH-39)', lambda: k.dat_doc('2', k.idx('2', 36), '{Link2}1@W40015.1'))
    _tu_choi('ô số đọc bit (PH-39)', lambda: k.dat_doc('2', k.idx('2', 22), '{Link2}1@B13'))
    # ---- CX-08: khoá liên động
    k8 = K.Kit28()
    i10 = k8.idx('2', 10)                                     # START của v26: khoá B3, InterLockLink=1
    _dat_tho(k8, '2', '10', 'InterLockLink', 0)               # ca của Codex: phần tử ĐÃ có InterLockVar nhưng InterLockLink=0
    kiem('CX-08: co_khoa() coi InterLockLink=0 là KHÔNG khoá', k8.co_khoa('2', i10) is None, W.getk(k8.el('2', i10)[0], 'InterLockLink'))
    k8.khoa('2', i10, '{Link2}1@B12')
    e10 = bytes(k8.el('2', i10)[0])
    thu_tu = [m_.group(1).decode() for m_ in re.finditer(rb'\r\n(InterLock\w+)=', e10)]
    kiem('CX-08: khoa() trên phần tử đã có InterLockVar + Link=0 -> Link=1, đủ 4 khoá đúng thứ tự v26',
         k8.co_khoa('2', i10) == ('{Link2}1@B12', '0', '1') and thu_tu == ['InterLockLink', 'InterLockVar', 'InterLockLevel', 'InterLockViewMode'], thu_tu)
    i5 = k8.idx('2', 5)                                       # nút chế độ của v26: chưa có InterLockLink / InterLockVar
    k8.khoa('2', i5, '{Link2}1@B12')
    thu_tu = [m_.group(1).decode() for m_ in re.finditer(rb'\r\n(InterLock\w+)=', bytes(k8.el('2', i5)[0]))]
    kiem('CX-08: khoa() trên phần tử chưa có khoá -> chèn đủ, đúng thứ tự', k8.co_khoa('2', i5) == ('{Link2}1@B12', '0', '1')
         and thu_tu == ['InterLockLink', 'InterLockVar', 'InterLockLevel', 'InterLockViewMode'], thu_tu)
    _tu_choi('CX-08: khoá bằng địa chỉ word', lambda: k8.khoa('2', i5, '{Link2}1@W40015'))
    _tu_choi('CX-08: khoá bằng bit ô nhớ trong (chưa đo)', lambda: k8.khoa('2', i5, '$995.0'))
    _tu_choi('CX-08: mức khoá ngoài 0/1', lambda: k8.khoa('2', i5, '{Link2}1@B12', muc=2))
    _tu_choi('CX-08: khoá phần tử không có giao diện khoá (chữ tĩnh 2:27)', lambda: k8.khoa('2', k8.idx('2', 27), '{Link2}1@B12'))
    _tu_choi('CX-08: set_prop đặt khoá chưa có trong phần tử (sẽ nối vào cuối khối)', lambda: k8.op('set_prop', sid='2', index=i5, props={'ReadVar': '$994'}))
    k8.dat_doc('2', i5, '$994')
    dau = [m_.group(1).decode() for m_ in re.finditer(rb'\r\n([A-Za-z]\w*)=', bytes(k8.el('2', i5)[0])[:400])]
    j = dau.index('ReadMemType')
    kiem('CX-08: dat_doc() trên nút chỉ ghi -> chèn ReadMemType, ReadLink=1, ReadVar ngay trước WriteMemType',
         dau[j:j + 4] == ['ReadMemType', 'ReadLink', 'ReadVar', 'WriteMemType'] and W.getk(k8.el('2', i5)[0], 'ReadLink') == '1', dau[j:j + 4])
    # thành phần có giao diện khoá tự kiểm khoá
    kp = K.Kit28(chu_tinh='chay')
    kp.op('clone_screen', sid='23', new_id=T90, name_en='T', name_vi='T')
    md = kp.op('copy_element', sid='2', index=kp.idx('2', 5), to_screen=T90, x=0, y=0)['to']['index']
    den_ = kp.them_den(T90, '{Link2}1@W40023', ('Manual', 'Rang thường'), ('Auto', 'Tự động'))
    den_k = kp.them_den(T90, '{Link2}1@B12')
    _tu_choi('CX-08: nut_che_do khi nút chưa có khoá liên động', lambda: P.nut_che_do(kp, T90, md, K.L['che-do'], den_, khoa_idx=den_k))
    kp.khoa(T90, md, '{Link2}1@B12')
    _tu_choi('ĐNTĐ-16: nut_che_do khi khoá còn hiện biển cấm Delta (xem=1)', lambda: P.nut_che_do(kp, T90, md, K.L['che-do'], den_, khoa_idx=den_k))
    kp.khoa(T90, md, '{Link2}1@B12', xem=0)
    _tu_choi('ĐNTĐ-16: nut_che_do thiếu đèn icon khoá', lambda: P.nut_che_do(kp, T90, md, K.L['che-do'], den_))
    _tu_choi('ĐNTĐ-16: nut_che_do với đèn icon khoá đọc coil khác', lambda: P.nut_che_do(kp, T90, md, K.L['che-do'], den_, khoa_idx=kp.them_den(T90, '{Link2}1@B13')))
    tru, o, cong = [kp.op('copy_element', sid='2', index=kp.idx('2', p_), to_screen=T90, x=0, y=0)['to']['index'] for p_ in ('127', '108', '126')]
    kp.khoa(T90, tru, '{Link2}1@B13')
    kp.khoa(T90, cong, '{Link2}1@B13')
    _tu_choi('CX-08: bo_cong_tru(khoa=True) khi ô cài chưa khoá', lambda: P.bo_cong_tru(kp, T90, 'gas', tru, o, cong, ('Gas', 'Gas'), khoa=True))
    kp.khoa(T90, o, '{Link2}1@B12')
    _tu_choi('CX-08: bo_cong_tru(khoa=True) khi ba phần tử khoá khác coil', lambda: P.bo_cong_tru(kp, T90, 'gas', tru, o, cong, ('Gas', 'Gas'), khoa=True))


def don_vi_gac():
    A = G.chup(K.SRC)[0]
    goc_nen = MC.chu(A['mac_chu']['Application.BackgroundMacroLen'])
    nen_c5 = MM.nen(goc_nen)
    # ---------------- nền: không đổi, đổi CHỈ hiển thị, phần tử hiển thị mới
    _thu_gac('khong-doi', lambda k: None, khong='')

    def chi_hien_thi(k):
        i = k.idx('2', 39)
        k.hop('2', i, (200, 150, 300, 220))                  # chỗ trống của màn 2 (L24: chỗ cũ 40,40 đè lên chữ "TP" của v26 — xem ca dưới)
        k.text('2', i, 'Charge', 'Nạp liệu')
        k.op('set_state', sid='2', index=i, props={'FontColor': '#1A1D21', 'BgColor': '#FFFFFF', 'FontSize0': 16, 'FontSize1': 16})
        k.them_chu('2', (300, 300, 420, 322), 'Label', 'Nhãn', 'nhan', 'ink', 'l', nen='page')
        k.them_den('2', '{Link2}1@W40023', ('Manual', 'Rang thường'), ('Auto', 'Tự động'))
        k.them_so('2', (300, 330, 380, 360), '{Link2}1@W40061')
    _thu_gac('doi-chi-hien-thi + them-chu-den-o-so', chi_hien_thi, goi='AP2', khong='')

    def doi_len_chu(k):
        i = k.idx('2', 39)
        k.hop('2', i, (40, 40, 140, 110))
    _thu_gac('PH-60 dời nút Nạp liệu đè lên chữ "TP" có sẵn của v26: nút mang nhãn lạ', doi_len_chu, goi='AP2', mong='NHÃN không thuộc chức năng', trong="'tp'")
    # ---------------- CX-02: vân tay mặc định chặn
    _thu_gac('CUR-01', lambda k: k.con_tro_do_thi('2', k.idx('2', 77), CHEP), goi='AP2', khong='')
    _thu_gac('CUR-01-sai-dia-chi', lambda k: k.con_tro_do_thi('2', k.idx('2', 77), {1: '$962', 4: '$964', 5: '$965', 6: '$966'}),
             goi='AP2', mong='ĐỔI khoá bảo vệ')
    for ten, pid, khoa_, gt in (('CX-02 kênh chép đồ thị 10 (ca của Codex)', '77', 'ValueCopyAddr10', '{Link2}1@W40001'),
                                ('CX-02 kênh chép đồ thị 60', '77', 'ValueCopyAddr60', '{Link2}1@W40001'),
                                ('CX-02 bật đường 10 của đồ thị', '77', 'CurveEnable10', '1'),
                                ('CX-02 tắt đường 1 của đồ thị', '77', 'CurveEnable1', '0'),
                                ('CX-02 MemPos1 của đồ thị', '77', 'MemPos1', '20'),
                                ('CX-02 TriggerVar của ô gas 2:108 (ca của Codex)', '108', 'TriggerVar', '{Link2}1@W40001'),
                                ('CX-02 WriteLink của START 2:10 (ca của Codex)', '10', 'WriteLink', '0'),
                                ('CX-02 SetLowSecurity của nút 2:75', '75', 'SetLowSecurity', '0'),
                                ('CX-02 giới hạn MaxValue của ô gas', '108', 'MaxValue', '120'),
                                ('doi-dia-chi-ghi', '39', 'WriteVar', '{Link2}1@W40099')):
        _thu_gac(ten, lambda k, p_=pid, a=khoa_, b=gt: _dat_tho(k, '2', p_, a, b), goi='AP2', mong='ĐỔI khoá bảo vệ', trong=khoa_, tho=True)
    _thu_gac('CX-02 ẩn biển cấm của nút 1:3 (InterLockViewMode)', lambda k: _dat_tho(k, '1', '3', 'InterLockViewMode', 0), goi='AP3',
             mong='ĐỔI khoá bảo vệ', trong='InterLockViewMode')
    _thu_gac('CX-02 khoá LẠ thêm vào phần tử (mặc định chặn)', lambda k: k.chen_khoa('2', k.idx('2', 39), 'KhoaLaChuaBiet', 1), mong='ĐỔI khoá bảo vệ',
             trong='KhoaLaChuaBiet', tho=True)
    _thu_gac('CX-02 Value của State', lambda k: _dat_tho(k, '2', '5', 'Value', 7, state=1), mong='ĐỔI trạng thái', tho=True)

    def doi_man(k):
        k.flush()
        a, e, bnd, i, j = W.screen_range(k.ini, '2')
        scr = k.ini[bnd[i][0]:bnd[i][1]]
        k.ini = k.ini[:bnd[i][0]] + W.setk(scr, 'ScreenProtect', 1) + k.ini[bnd[i][1]:]
    _thu_gac('CX-02 khoá cấp màn (ScreenProtect)', doi_man, mong='ĐỔI khoá cấp màn', tho=True)
    # L40: bản phát hành có mục canh_bao_chot (ALM-05d) -> khối [Alarm] đổi do luật đó gác; sửa chữ dòng cũ = "phần cũ bị đổi"
    _thu_gac('CX-02 bảng cảnh báo (mục Alarm)', lambda k: k.op('set_alarm', no=1, en='X', vi='X'), mong='CẢNH BÁO', trong='phần cũ', tho=True)

    def doi_app(k):
        k.flush()
        k.ini = k.ini.replace(b'\r\nDefaultScreen=2\r\n', b'\r\nDefaultScreen=1\r\n', 1)
    _thu_gac('CX-02 màn khởi động (mục Application)', doi_app, mong='ĐỔI mục Application', tho=True)
    # ---------------- khoá liên động: danh sách cho phép + luật CX-08

    def mod04_du(k):                                           # ĐNTĐ-16 (B): nút chế độ màn 2 ẩn biển cấm Delta; nút màn 1 giữ biển cấm
        k.khoa('2', k.idx('2', 5), '{Link2}1@B12', xem=0)
        k.khoa('1', k.idx('1', 3), '{Link2}1@B12')
    _thu_gac('MOD-04a-du', mod04_du, goi='AP3', khong='')
    _thu_gac('MOD-04a kiểm ở gói SAU (AP4) vẫn qua (PH-50)', mod04_du, goi='AP4', khong='')
    _thu_gac('MOD-04a-sai-goi', mod04_du, goi='AP2', mong='ĐỔI khoá bảo vệ')
    _thu_gac('MOD-04a-thieu-1-3', lambda k: k.khoa('2', k.idx('2', 5), '{Link2}1@B12', xem=0), goi='AP3', mong='không đồng bộ')
    _thu_gac('MOD-04a sai chiều khoá (mức 1)', lambda k: (k.khoa('2', k.idx('2', 5), '{Link2}1@B12', muc=1, xem=0), k.khoa('1', k.idx('1', 3), '{Link2}1@B12')),
             goi='AP3', mong='chưa đúng giá trị bắt buộc', trong='InterLockLevel')
    _thu_gac('ĐNTĐ-16: nút chế độ 2:5 khoá mà còn hiện biển cấm Delta', lambda k: (k.khoa('2', k.idx('2', 5), '{Link2}1@B12'), k.khoa('1', k.idx('1', 3), '{Link2}1@B12')),
             goi='AP3', mong='ĐỔI khoá bảo vệ', trong='InterLockViewMode')
    _thu_gac('CUR-01 áp thiếu (chỉ bật con trỏ, không đặt ô chép)', lambda k: _dat_tho(k, '2', '77', 'EnableAnchorLine', 1), goi='AP2',
             mong='chưa đúng giá trị bắt buộc', trong='ValueCopyAddr', tho=True)
    _thu_gac('MOD-06a đủ ba phần tử gas (ô cài ẩn biển cấm — ĐNTĐ-17 mục 5)',
             lambda k: [k.khoa('2', k.idx('2', p_), '{Link2}1@B13', xem=0 if p_ == '108' else 1) for p_ in ('108', '126', '127')], goi='AP3', khong='')
    _thu_gac('MOD-06a ô cài gas còn hiện biển cấm (trái ĐNTĐ-17 mục 5)', lambda k: k.khoa('2', k.idx('2', 108), '{Link2}1@B13'), goi='AP3',
             mong='chưa đúng giá trị bắt buộc', trong='InterLockViewMode')
    _thu_gac('MOD-06a nút [+] gas ẩn biển cấm', lambda k: k.khoa('2', k.idx('2', 126), '{Link2}1@B13', xem=0), goi='AP3',
             mong='chưa đúng giá trị bắt buộc', trong='InterLockViewMode')
    _thu_gac('khoa-trong-theo-gas', lambda k: k.khoa('2', k.idx('2', 129), '{Link2}1@B13'), goi='AP3', mong='KHOÁ trống/gió')
    _thu_gac('CX-08 InterLockLink=0 khi có InterLockVar', lambda k: _dat_tho(k, '2', '10', 'InterLockLink', 0), mong=('ĐỔI khoá bảo vệ', 'KHOÁ InterLockLink=0'), tho=True)
    _thu_gac('CX-08 khoá liên động không phải coil', lambda k: _dat_tho(k, '2', '10', 'InterLockVar', '$995.0'), mong='KHOÁ LIÊN ĐỘNG không phải coil', tho=True)
    # ---------------- PH-39
    _thu_gac('den-coil-kieu-word', lambda k: k.op('set_prop', sid='2', index=k.idx('2', 36), props={'ReadVar': '{Link2}1@B13'}),
             mong='ĐÈN địa chỉ bit')
    _thu_gac('den-word-kieu-bit', lambda k: k.op('set_prop', sid='2', index=k.idx('2', 36), props={'MemLen': 0}), mong='ĐÈN địa chỉ word')
    _thu_gac('bit-trong-word-link', lambda k: k.op('set_prop', sid='2', index=k.idx('2', 36), props={'ReadVar': '{Link2}1@W40015.1', 'MemLen': 0}),
             mong='bit-trong-word')
    _thu_gac('o-so-doc-bit', lambda k: k.op('set_prop', sid='2', index=k.idx('2', 22), props={'ReadVar': '{Link2}1@B13'}), mong='không phải đèn')
    _thu_gac('muot-project', lambda k: k.bat_muot_project(), goi='AP3', khong='')
    _thu_gac('muot-project-sai-goi', lambda k: k.bat_muot_project(), goi='AP2', mong='ĐỔI khoá project')
    # ---------------- CX-03: phần tử mới có chức năng = bản sao chức năng của phần tử gốc

    trong_ = {'6': (440, 0), '5': (0, 0), '2': (0, 0)}         # chỗ trống: không nút, không chữ (L24 — luật PH-60, PH-61 xét chỗ đặt)

    def chep(k, pid, to, **sua):
        x_, y_ = trong_.get(to, (10, 10))
        i = k.op('copy_element', sid='2', index=k.idx('2', pid), to_screen=to, x=x_, y=y_)['to']['index']
        for a, b in sua.items():
            it = k._item(to, i)
            it[0] = W.setk(it[0], a, b)
            k._dirty = True
        return i
    _thu_gac('them-nut-ghi', lambda k: chep(k, '10', '2'), mong='THÊM phần tử')
    _thu_gac('CX-03 ô $M23 mới ở màn 6, đúng bản sao 2:74', lambda k: chep(k, '74', '6'), goi='AP4', khong='')
    _thu_gac('CX-03 ô $M23 mới, sai gói (AP3)', lambda k: chep(k, '74', '6'), goi='AP3', mong='THÊM phần tử')
    _thu_gac('CX-03 ô $M23 mới, sai màn (5)', lambda k: chep(k, '74', '5'), goi='AP4', mong='THÊM phần tử')
    _thu_gac('CX-03 ô $M23 mới THIẾU khoá B8 (ca của Codex)', lambda k: chep(k, '74', '6', InterLockVar='None', InterLockLevel=1), goi='AP4',
             mong='THÊM phần tử', trong='InterLockVar', tho=True)
    _thu_gac('CX-03 ô $M23 mới SAI CHIỀU khoá (mức 1)', lambda k: chep(k, '74', '6', InterLockLevel=1), goi='AP4', mong='THÊM phần tử', trong='InterLockLevel', tho=True)
    _thu_gac('CX-03 ô $M23 mới ẩn biển cấm', lambda k: chep(k, '74', '6', InterLockViewMode=0), goi='AP4', mong='THÊM phần tử', trong='InterLockViewMode', tho=True)
    _thu_gac('CX-03 ô $M23 mới đổi giới hạn (MaxValue 300)', lambda k: chep(k, '74', '6', MaxValue=300), goi='AP4', mong='THÊM phần tử', trong='MaxValue', tho=True)
    _thu_gac('CX-03 ô $M23 mới đổi địa chỉ khoá (B2)', lambda k: chep(k, '74', '6', InterLockVar='{Link2}1@B2'), goi='AP4', mong='THÊM phần tử', trong='InterLockVar', tho=True)
    # L33 (C4-M11b, ĐNTĐ-40): ô $M11 trên màn cài đặt ẩn biển cấm Delta (lý do khoá bằng chữ) — bản sao giữ biển cấm bị chặn
    _thu_gac('CX-03 ô $M11 mới ở màn 5, bản sao 2:67 ẩn biển cấm', lambda k: chep(k, '67', '5', InterLockViewMode=0), goi='AP4', khong='')
    _thu_gac('CX-03 ô $M11 mới ở màn 5 còn biển cấm Delta (trái ĐNTĐ-40)', lambda k: chep(k, '67', '5'), goi='AP4', mong='THÊM phần tử',
             trong='InterLockViewMode', tho=True)
    _thu_gac('CX-03 mục điều hướng Cảnh báo (bản sao 2:87, đích 23)', lambda k: k.text('2', chep(k, '87', '2', GoToScreenID=23), 'Alarms', 'Cảnh báo'),
             goi='AP3', khong='', tho=True)
    _thu_gac('PH-60 mục điều hướng Cảnh báo còn mang chữ "loop." của nút gốc 2:87', lambda k: chep(k, '87', '2', GoToScreenID=23), goi='AP3',
             mong='NHÃN không thuộc chức năng', trong='loop.', tho=True)
    _thu_gac('CX-03 mục điều hướng trỏ màn ngoài danh sách (5)', lambda k: chep(k, '87', '2', GoToScreenID=5), goi='AP3', mong='THÊM phần tử', trong='GoToScreenID', tho=True)
    # L40: ALM-05b đã khai phần tử gốc = nút 1.7 mẫu ngoài (nhu_mau) -> nút KHÁC loại (chép 2:75) ghi $990 vẫn bị chặn vì lệch mẫu
    _thu_gac('CX-03 nút chép 2:75 ghi $990 (không phải nút 1.7 mẫu của ALM-05b)', lambda k: chep(k, '75', '23', WriteVar='$990'), goi='AP4',
             mong='THÊM phần tử', trong='ALM-05b', tho=True)

    def den_co_ghi(k):
        i = k.them_den('2', '{Link2}1@W40023')
        k.chen_khoa('2', i, 'WriteVar', '{Link2}1@W40001')
    _thu_gac('CX-03 đèn mới mang khoá ghi', den_co_ghi, goi='AP3', mong='THÊM phần tử', tho=True)
    # ---------------- CX-04: xoá có điều kiện
    _thu_gac('xoa-ngoai-ds', lambda k: k.op('delete_element', sid='2', index=k.idx('2', 39)), goi='AP3', mong='MẤT phần tử')
    _thu_gac('xoa-DOCK-01 (2:40 còn bản sao 2:39)', lambda k: k.op('delete_element', sid='2', index=k.idx('2', 40)), goi='AP3', khong='')
    _thu_gac('xoa-DOCK-01-sai-goi', lambda k: k.op('delete_element', sid='2', index=k.idx('2', 40)), goi='AP2', mong='MẤT phần tử')
    _thu_gac('CX-04 xoá 2:40 rồi đổi luôn bản sao 2:39', lambda k: (k.op('delete_element', sid='2', index=k.idx('2', 40)), _dat_tho(k, '2', '39', 'WriteVar', '{Link2}1@W40099')),
             goi='AP3', mong='XOÁ phần tử chưa đủ điều kiện', tho=True)
    xoa = lambda pid: (lambda k: k.op('delete_element', sid='2', index=k.idx('2', pid)))
    for pid, ghi in (('150', 'nút icon 2:149 khoá B6'), ('63', 'nút icon 2:11 khoá B6'), ('43', 'nút icon 2:42 nhấp nháy'), ('38', 'khác Order'),
                     ('79', 'khác SetLowSecurity'), ('46', 'bản sao đúng nghĩa'), ('7', 'bản sao đúng nghĩa')):
        _thu_gac('ĐNTĐ-18 (A): xoá nút nhãn 2:%s — %s, theo nút icon' % (pid, ghi), xoa(pid), goi='AP3', khong='')
    _thu_gac('ĐNTĐ-18: xoá 2:150 rồi BỎ khoá B6 của nút icon 2:149', lambda k: (xoa('150')(k), _dat_tho(k, '2', '149', 'InterLockVar', 'None')), goi='AP3',
             mong=('XOÁ phần tử chưa đủ điều kiện', 'ĐỔI khoá bảo vệ'), tho=True)
    _thu_gac('ĐNTĐ-18: xoá 2:79 rồi đổi SetLowSecurity của nút icon 2:75', lambda k: (xoa('79')(k), _dat_tho(k, '2', '75', 'SetLowSecurity', 0)), goi='AP3',
             mong=('XOÁ phần tử chưa đủ điều kiện', 'ĐỔI khoá bảo vệ'), tho=True)
    _thu_gac('ĐNTĐ-18: xoá 2:38 khi nút icon 2:37 đổi địa chỉ ghi', lambda k: (xoa('38')(k), _dat_tho(k, '2', '37', 'WriteVar', '{Link2}1@W40099')), goi='AP3',
             mong='XOÁ phần tử chưa đủ điều kiện', tho=True)
    # ---------------- ĐNTĐ-19 (A): bỏ nhấp nháy đảo màu — chỉ ở phần tử có trong mục COL-07, chỉ về 0
    _thu_gac('ĐNTĐ-19 (A): bỏ Twinkles của nút 2:42 và đèn 2:36', lambda k: [k.op('set_state', sid='2', index=k.idx('2', p_), props={'Twinkles': 0}) for p_ in ('42', '36')],
             goi='AP3', khong='')
    _thu_gac('ĐNTĐ-19: bỏ Twinkles ở gói AP2 (mục COL-07 thuộc AP3)', lambda k: k.op('set_state', sid='2', index=k.idx('2', 42), props={'Twinkles': 0}), goi='AP2',
             mong='ĐỔI trạng thái')
    _thu_gac('ĐNTĐ-19: BẬT nhấp nháy ở phần tử khác (2:39)', lambda k: k.op('set_state', sid='2', index=k.idx('2', 39), state=1, props={'Twinkles': 1}), goi='AP3',
             mong='ĐỔI trạng thái', trong='Twinkles')
    _thu_gac('CX-04 xoá màn 3 khi 1:24 còn trỏ tới (ca của Codex)', lambda k: k.op('delete_screen', sid='3', force=True), goi='AP3', mong='THAM CHIẾU tới màn không còn',
             trong='1:24', tho=True)

    def xoa_man3_dung(k):
        _dat_tho(k, '1', '24', 'GoToScreenID', 2)
        k.op('delete_screen', sid='3', force=True)
    _thu_gac('CX-04 xoá màn 3 sau khi đổi 1:24 sang màn 2 (MOD-01a + MOD-01b)', xoa_man3_dung, goi='AP3', khong='', tho=True)
    xoa74 = lambda k: k.op('delete_element', sid='2', index=k.idx('2', 74))
    _thu_gac('CX-04 xoá ô $M23 ở AP3, ô thay thế thuộc AP4 -> NỢ bàn giao', xoa74, goi='AP3', khong='', no=1)
    _thu_gac('CX-04 xoá ô $M23, kiểm ở AP4 mà chưa có ô thay thế', xoa74, goi='AP4', mong='XOÁ phần tử chưa đủ điều kiện', trong='DNTD-11b')
    _thu_gac('CX-04 xoá ô $M23, bản phát hành chưa có ô thay thế', xoa74, goi=None, mong='XOÁ phần tử chưa đủ điều kiện', trong='DNTD-11b')
    _thu_gac('CX-04 xoá ô $M23 + có ô thay thế đúng ở màn 6', lambda k: (chep(k, '74', '6'), xoa74(k)), goi='AP4', khong='', no=0)
    _thu_gac('CX-04 xoá ô $M23 + ô thay thế THIẾU khoá', lambda k: (chep(k, '74', '6', InterLockVar='None'), xoa74(k)), goi='AP4',
             mong=('XOÁ phần tử chưa đủ điều kiện', 'THÊM phần tử'), tho=True)
    # bằng chứng ngoài cấu trúc (SRC-01): tệp JSON gắn mã nguồn
    xoa152 = lambda k: k.op('delete_element', sid='2', index=k.idx('2', 152))
    bc = RA + '/_don-vi_bang-chung'
    os.makedirs(bc + '/thu-nghiem/AP3', exist_ok=True)
    tep = bc + '/thu-nghiem/AP3/SRC-01_W40015.json'
    if os.path.exists(tep):
        os.remove(tep)
    _thu_gac('CX-04 xoá 2:152 (SRC-01) khi CHƯA có tệp bằng chứng', xoa152, goi='AP3', mong='XOÁ phần tử chưa đủ điều kiện', trong='chưa có tệp bằng chứng', bang_chung=bc)
    du = {'ma': 'SRC-01', 'ket_qua': 'DAT', 'nguon_sha256_16': K.SRC_SHA, 'firmware': 'BAN-THU-DON-VI', 'cach_do': 'tep gia cho test don vi', 'so_do': [1]}
    for ten, sua_, dat in (('đủ, đúng mã nguồn', {}, True), ('đo trên nguồn KHÁC', {'nguon_sha256_16': '0000000000000000'}, False),
                           ('kết quả không đạt', {'ket_qua': 'KHONG DAT'}, False), ('thiếu trường firmware', {'firmware': ''}, False),
                           ('ghi mã mục khác', {'ma': 'DOCK-02'}, False)):
        json.dump(dict(du, **sua_), open(tep, 'w', encoding='utf-8'))
        if dat:
            _thu_gac('CX-04 xoá 2:152 với bằng chứng ' + ten, xoa152, goi='AP3', khong='', bang_chung=bc)
        else:
            _thu_gac('CX-04 xoá 2:152 với bằng chứng ' + ten, xoa152, goi='AP3', mong='XOÁ phần tử chưa đủ điều kiện', bang_chung=bc)
    os.remove(tep)
    # ---------------- CX-01: macro
    nen = lambda cau: (lambda k: _ghi_macro(k, cau, 'BackgroundMacro'))
    _thu_gac('CX-01 macro nền ĐÚNG Phụ lục C.5 (mau_macro_c5)', nen(nen_c5), goi='AP3', khong='')
    _thu_gac('CX-01 macro nền đúng nhưng sai gói (AP2)', nen(nen_c5), goi='AP2', mong='ĐỔI macro chung ngoài danh sách')
    _thu_gac('macro-nen-ghi-W40001', nen(['BITON ({Link2}1@B12)', 'BITON ({Link2}1@B13)', '{Link2}1@W40001 = 0']), goi='AP3', mong='MACRO chung sai luật', trong='chạm ô cấm')
    _thu_gac('CX-01 macro nền FILL theo DẢI phủ W40001 (ca của Codex)', nen(nen_c5 + ['FILL({Link2}1@W40000, 0, 2)']), goi='AP3', mong='MACRO chung sai luật', trong='FILL')
    _thu_gac('CX-01 macro nền BMOV theo dải phủ W40001', nen(nen_c5 + ['BMOV({Link2}1@W39999, $M100, 3)']), goi='AP3', mong='MACRO chung sai luật', trong='BMOV')
    _thu_gac('CX-01 macro nền ghi W40151', nen(nen_c5 + ['{Link2}1@W40151 = 0']), goi='AP3', mong='MACRO chung sai luật', trong='W40151')
    phang = [ln for ln in nen_c5 if ln.strip().split(' ')[0].upper() not in ('IF', 'ELSE', 'ENDIF')]
    _thu_gac('CX-01 macro nền bỏ hết IF/ELSE/ENDIF (ca của Codex)', nen(phang), goi='AP3', mong='MACRO chung sai luật', trong='bản gốc ra')
    _thu_gac('CX-01 macro nền: B12/B13 chỉ có trong CHÚ THÍCH (ca của Codex)',
             nen([ln for ln in phang if '@B12' not in ln and '@B13' not in ln] + ['# {Link2}1@B12 {Link2}1@B13']), goi='AP3', mong='MACRO chung sai luật', trong='chú thích không tính')
    _thu_gac('CX-01 macro nền đổi MỘT điều kiện ngoài phần được đổi (W40084 < 46)', nen([x.replace('{Link2}1@W40084 < 45', '{Link2}1@W40084 < 46') for x in nen_c5]),
             goi='AP3', mong='MACRO chung sai luật', trong='W40124')
    loc = [ln for ln in goc_nen if not ln.strip().startswith(('{Link2}1@W40001', '{Link2}1@W40151'))] + MM.KHOI_B12_B13 + MM.KHOI_B14 + MM.KHOI_B15_B19   # L27, L29: đủ coil, chỉ sai B3
    _thu_gac('CX-01 macro nền kiểu cũ (lọc dòng ghi W40001, B3 vẫn theo số màn)', nen(loc), goi='AP3', mong='MACRO chung sai luật', trong='đặc tả C5-nen')
    sai_b3 = '\n'.join(nen_c5).replace('ELSE\n\t#Dang co me: nut dung me luon bam duoc (R-SAF-04)\n\tBITOFF ({Link2}1@B3)\nENDIF', 'ENDIF').split('\n')
    _thu_gac('CX-01 macro nền: đang có mẻ mà không mở khoá nút dừng (R-SAF-04)', nen(sai_b3), goi='AP3', mong='MACRO chung sai luật', trong='B3')
    _thu_gac('macro-nen-mat-dong-goc (chỉ còn khối khoá)', nen(MM.KHOI_B3 + MM.KHOI_B12_B13), goi='AP3', mong='MACRO chung sai luật')

    def nen_chu_khac_ma(k):                                   # câu chữ ghi W40124, mã lệnh + toán hạng ghi W40001
        dong = _dich(nen_c5)
        c, s, f = mcc.compile_line('{Link2}1@W40001 = 0')
        s = [b'{Link2}1@W40124 = 0'] + list(s[1:])
        _ghi_macro_tho(k, dong + [(c, s, f)], 'BackgroundMacro')
    _thu_gac('CX-01 macro nền: câu chữ một đằng, mã lệnh một nẻo', nen_chu_khac_ma, goi='AP3', mong='MACRO chung sai luật', trong='không khớp mã', tho=True)
    start = lambda cau: (lambda k: _ghi_macro(k, cau, 'AfterExecMacro', '2', '10'))
    _thu_gac('CX-01 macro START ĐÚNG Phụ lục C.5 (mau_macro_c5)', start(MM.START), goi='AP3', khong='')
    _thu_gac('CX-01 macro START tuỳ ý: W40001 = 1 (ca của Codex)', start(['{Link2}1@W40001 = 1']), goi='AP3', mong='MACRO phần tử sai luật', trong='C5-start')
    _thu_gac('CX-01 macro START bỏ nhánh dừng (W40151 = 0 -> W40001 = 0)', start(MM.START[:-3]), goi='AP3', mong='MACRO phần tử sai luật', trong='C5-start')
    khong_tu_choi = '\n'.join(MM.START).replace('#AUTO chua nap ho so: tu choi bat\n\t\t\t{Link2}1@W40151 = 0', '{Link2}1@W40001 = 1').split('\n')
    _thu_gac('CX-01 macro START không từ chối khi AUTO chưa nạp hồ sơ', start(khong_tu_choi), goi='AP3', mong='MACRO phần tử sai luật', trong='C5-start')
    _thu_gac('CX-01 macro START ghi thêm ô khác (W40016)', start(MM.START + ['{Link2}1@W40016 = 0']), goi='AP3', mong='MACRO phần tử sai luật', trong='ngoài đặc tả')
    _thu_gac('CX-01 macro START mở màn khác (17)', start([x.replace('OPENSCREEN(16)', 'OPENSCREEN(17)') for x in MM.START]), goi='AP3', mong='MACRO phần tử sai luật', trong='OPENSCREEN')
    _thu_gac('CX-01 macro START đúng nhưng sai gói (AP2)', start(MM.START), goi='AP2', mong='ĐỔI macro phần tử ngoài danh sách')
    _thu_gac('CX-01 đổi macro của phần tử KHÔNG có mục cho phép (2:75)', lambda k: _ghi_macro(k, ['$10 = 1'], 'AfterExecMacro', '2', '75'), goi='AP3', mong='ĐỔI macro phần tử ngoài danh sách')
    HB = ['$980 = GETSYSTEMTIME', 'IF {Link2}1@W40001 == 1', '\t$970 = 1', 'ELSE', '\t$970 = 0', 'ENDIF']
    noi = lambda cau: (lambda k: _ghi_macro_tho(k, [mcc.compile_line(s) for s in cau], 'ClockMacro', noi_cuoi=True))
    _thu_gac('CX-01 macro đồng hồ: NỐI CUỐI khối báo mất nhịp ($970, $980..$986)', noi(HB), goi='AP3', khong='', tho=True)
    _thu_gac('CX-01 macro đồng hồ: phần nối cuối ghi W40001', noi(HB + ['{Link2}1@W40001 = 0']), goi='AP3', mong='MACRO chung sai luật', trong='ngoài dải được khai', tho=True)
    _thu_gac('CX-01 macro đồng hồ: GETSYSTEMTIME 7 ô tràn khỏi dải ($985)', noi(['$985 = GETSYSTEMTIME']), goi='AP3', mong='MACRO chung sai luật', trong='7 ô', tho=True)
    _thu_gac('CX-01 macro đồng hồ: phần nối cuối mở màn', noi(HB + ['OPENSCREEN(2)']), goi='AP3', mong='MACRO chung sai luật', trong='OPENSCREEN', tho=True)
    _thu_gac('CX-01 macro đồng hồ: chốt $990 ở gói AP3 (mục ALM-05m thuộc AP4)', noi(['$990 = {Link2}1@W40041']), goi='AP3', mong='MACRO chung sai luật', trong='$990', tho=True)
    _thu_gac('CX-01 macro đồng hồ: chốt $990 ở gói AP4', noi(HB + ['IF {Link2}1@W40041 >= 401', '\t$990 = {Link2}1@W40041', 'ENDIF']), goi='AP4', khong='', tho=True)
    dong_ho = MC.chu(A['mac_chu']['Application.ClockMacroLen'])
    _thu_gac('CX-01 macro đồng hồ: DỊCH LẠI cả macro rồi nối (đổi cờ dòng gốc — PH-24)', lambda k: _ghi_macro(k, dong_ho + HB, 'ClockMacro'), goi='AP3',
             mong='MACRO chung sai luật', trong='không chỉ nối cuối')
    _thu_gac('CX-01 đổi macro khởi động (không có mục cho phép)', lambda k: _ghi_macro(k, ['$10 = 0'], 'InitialMacro'), goi='AP3', mong='ĐỔI macro chung ngoài danh sách')
    # ---------------- 11 bản phá do Codex dựng (bằng chứng review G2): chạy lại nguyên file, mọi bản phải bị chặn
    bc_cx = K.HS + '/bang-chung/Codex-G2-20261005/guard'
    if os.path.exists(bc_cx + '/results.json'):
        goi = {r['case']: r['goi'] for r in json.load(open(bc_cx + '/results.json', encoding='utf-8'))}
        lot = []
        for ten in sorted(goi):
            p = '%s/%s.dpa' % (bc_cx, ten)
            if os.path.exists(p) and not G.chay(K.SRC, p, goi=goi[ten])['vi_pham_chuc_nang']:
                lot.append(ten)
        kiem('bộ gác chặn cả %d bản phá do Codex dựng (bang-chung/Codex-G2-20261005/guard)' % len(goi), len(goi) >= 11 and not lot, lot)
    else:
        kiem('bộ gác chặn các bản phá do Codex dựng', False, 'không thấy ' + bc_cx)


def don_vi_kieu():
    # --- luật kiểu: lỗi cài sẵn trên màn thử (đặt thẳng khoá, không qua hàm của Kit)
    def tao_man(k):
        k.op('clone_screen', sid='23', new_id=T90, name_en='T', name_vi='T')
        for j in reversed(range(k.n(T90))):
            k.op('delete_element', sid=T90, index=j)
        P.man_chinh(k, T90)

    def kieu_sai(k):
        tao_man(k)
        P.the(k, T90, (100, 100, 700, 320))
        i = k.them_chu(T90, (120, 110, 380, 132), 'Label a', 'Nhãn a', 'nhan')
        k.op('set_state', sid=T90, index=i, props={'FgColor': '#FF00FF'})            # màu dải nền sai (PH-40)
        j = k.them_chu(T90, (120, 136, 380, 158), 'Label b', 'Nhãn b', 'nhan')
        k.op('set_state', sid=T90, index=j, props={'FontSize0': 18, 'FontBold': 0})  # cỡ 18 thường
        n_ = k.them_chu(T90, (120, 162, 380, 184), 'Label c', 'Label c', 'nhan')
        k.op('set_state', sid=T90, index=n_, props={'FontName0': 'Arial Narrow'})    # Arial Narrow trên ảnh chữ (PH-41)
        d_ = k.them_chu(T90, (120, 188, 380, 210), 'Label d', 'Nhãn d', 'nhan')
        k.text(T90, d_, en='A very long label that cannot fit in the box at all', vi='Nhãn d')   # dài hơn hộp (PH-42)
        x_ = k.them_chu(T90, (120, 214, 380, 258), 'Label e', 'Nhãn e', 'nhan')
        k.text(T90, x_, en='Line 1\nLine 2', vi='Nhãn e')                           # \n đứng một mình (PH-42)
        k.them_chu(T90, (104, 262, 300, 284), 'Label f', 'Nhãn f', 'nhan')           # sát mép thẻ 4 px (R-QA-04)
        b = k.op('copy_element', sid='2', index=k.idx('2', 39), to_screen=T90, x=500, y=100, props={'Width': 60, 'Height': 60})['to']['index']
        k.text(T90, b, 'X', 'X')
        k.chu_kieu(T90, b, 'nhan')
        b2 = k.op('copy_element', sid='2', index=k.idx('2', 39), to_screen=T90, x=580, y=100, props={'Width': 100, 'Height': 70})['to']['index']
        k.text(T90, b2, 'Low', 'Thấp')
        k.chu_kieu(T90, b2, 'nhan', 'ink', 'bc')                                     # chữ nút căn dưới (PH-44)
        k.op('copy_element', sid='2', index=k.idx('2', 77), to_screen=T90, x=8, y=330, props={'Width': 700, 'Height': 260})
        k.them_chu(T90, (300, 335, 380, 355), 'in band', 'trong dải', 'nhan', nen='page')  # trong dải 40 px của đồ thị
        k.khoi(T90, (720, 100, 721, 300), 'line-ctrl', None, 0)                      # vạch 1 px không viền (PH-49)
        b3 = k.op('copy_element', sid='2', index=k.idx('2', 42), to_screen=T90, x=500, y=200, props={'Width': 88, 'Height': 70})['to']['index']
        k.text(T90, b3, '', '')                                                      # nút 2:42 của v26: Twinkles=1 ở trạng thái BẬT (PH-57)
    r = _thu_gac('kieu-sai', kieu_sai, man_thu=(T90,), kieu=(T90,))
    for loai in ('MÀU DẢI NỀN', 'CỠ 18 kiểu thường', 'ARIAL NARROW không có tác dụng', 'CHỮ DÀI HƠN HỘP', 'XUỐNG DÒNG không phải', 'LỀ CHỮ',
                 'Ô CHẠM 60x60', 'CHỮ NÚT căn', 'dải 40 px', 'HÌNH 10.2 rộng/cao 1 px', 'NHẤP NHÁY kiểu Delta'):
        kiem('bộ gác kiểu bắt: %s' % loai, _co_vp(r, loai), [v for v in r['vi_pham_kieu'] if loai in str(v[0])][:1])


def _chen_trung_ma(ini, sid='2', pid='126', ghi='{Link2}1@W40001'):
    """Chép phần tử (sid, pid), đổi địa chỉ ghi, rồi đặt bản chép TRƯỚC phần tử thật với CÙNG nPartsID (PH-62)."""
    ini = W.OPS['copy_element'](ini, sid=sid, index=[W.getk(bytes(e), 'nPartsID') for e, _s in W.elements_of(ini, sid)].index(pid), dx=0, dy=0)[0]
    a, e, bnd, i, j = W.screen_range(ini, sid)
    khoi = [bytes(ini[x[0]:x[1]]) for x in bnd[i:j]]
    la_pt = [n for n, b in enumerate(khoi) if b.lstrip().startswith(b'[Element]')]
    dau = la_pt[-1]
    cum = khoi[dau:]
    cum[0] = W.setk(W.setk(cum[0], 'nPartsID', pid), 'WriteVar', ghi)
    truoc = next(n for n in la_pt if W.getk(khoi[n], 'nPartsID') == pid)
    return ini[:bnd[i][0]] + b''.join(khoi[:truoc] + cum + khoi[truoc:dau]) + ini[bnd[j - 1][1]:]


def don_vi_l24():
    """Review G2 lần 2 (Claude, lệnh L23): các ca phá đã lọt bộ gác trước L24 (bang-chung/Claude-G2-review-20261005) + ca đúng."""
    def tra_nhan(k):                                         # chữ "Mở trống" sang nút Bật lửa và ngược lại
        k.text('2', k.idx('2', '43'), 'Ignition', 'Bật lửa')
        k.text('2', k.idx('2', '38'), 'Drop', 'Mở trống')
    _thu_gac('PH-60 tráo nhãn giữa hai nút lệnh 2:43 (W40008) và 2:38 (W40002)', tra_nhan, mong='NHÃN không thuộc chức năng', trong='W40008')
    _thu_gac('PH-60 nhãn nút đổi sang nhãn khác của CÙNG chức năng ở v26 (đảo hai thứ tiếng "Drop" / "Mở trống")',
             lambda k: k.text('2', k.idx('2', '43'), 'Mở trống', 'Drop'), khong='')
    _thu_gac('PH-60 nút tăng 2:126 mang dấu "-", nút giảm 2:127 mang dấu "+"',
             lambda k: (k.text('2', k.idx('2', '126'), '-', '-'), k.text('2', k.idx('2', '127'), '+', '+')), mong='DẤU trên nút ngược chiều')
    _thu_gac('PH-61 đẩy nút chế độ 2:5 ra ngoài màn (X = 3000)', lambda k: k.op('set_prop', sid='2', index=k.idx('2', '5'), props={'X': 3000}),
             mong='nằm ngoài màn')
    _thu_gac('PH-61 thu nút chế độ 2:5 còn 1 × 1 px', lambda k: k.op('set_prop', sid='2', index=k.idx('2', '5'), props={'Width': 1, 'Height': 1}),
             mong='nhỏ hơn 20 px')

    def de_nut(k):
        e = k.el('2', k.idx('2', '127'))[0]
        k.op('set_prop', sid='2', index=k.idx('2', '126'), props={'X': int(W.getk(e, 'X')), 'Y': int(W.getk(e, 'Y'))})
    _thu_gac('PH-61 đặt nút tăng gas 2:126 đè lên nút giảm 2:127 (cùng địa chỉ $M36, khác tác dụng)', de_nut, mong='chồng lên nhau', trong='2:126')

    def doi_cho(k):
        a, b = k.el('2', k.idx('2', '126'))[0], k.el('2', k.idx('2', '127'))[0]
        xa, xb = int(W.getk(a, 'X')), int(W.getk(b, 'X'))
        k.op('set_prop', sid='2', index=k.idx('2', '126'), props={'X': xb})
        k.op('set_prop', sid='2', index=k.idx('2', '127'), props={'X': xa})
    _thu_gac('PH-61 đổi chỗ toạ độ nút tăng và giảm (mặt nút đi theo chức năng — bố cục tự do)', doi_cho, khong='')

    def che_nut(k):                                          # review lần 2 (Q2): hình mới vẽ SAU, đè kín nút chế độ
        e = k.el('2', k.idx('2', '5'))[0]
        x, y, w, h = (int(W.getk(e, q)) for q in ('X', 'Y', 'Width', 'Height'))
        k.khoi('2', (x, y, x + w, y + h), 'card', None, 0)
    _thu_gac('PH-61 hình 10.2 mới vẽ đè kín nút chế độ 2:5', che_nut, mong='HÌNH / ĐÈN vẽ đè')

    def den(k, dia_chi):
        n = next(i for i in range(k.n('2')) if W.getk(k.el('2', i)[0], 'Type') == '2' and W.getk(k.el('2', i)[0], 'ReadVar')
                 and not W.getk(k.el('2', i)[0], 'WriteVar') and W.getk(k.el('2', i)[0], 'MemLen') != '0')
        m = k.op('copy_element', sid='2', index=n, dx=4, dy=4)['to']['index']
        k.op('set_prop', sid='2', index=m, props={'ReadVar': dia_chi, 'X': 0, 'Y': 0})   # chỗ trống, không đè nút
    _thu_gac('PH-63 thêm đèn đọc W40300 (địa chỉ chưa khai)', lambda k: den(k, '{Link2}1@W40300'), mong='đọc địa chỉ chưa khai')
    _thu_gac('PH-63 thêm đèn đọc W40023 (địa chỉ v26 đã dùng)', lambda k: den(k, '{Link2}1@W40023'), khong='')

    def trung(k):
        k.sau_cung = _chen_trung_ma
    _thu_gac('PH-62 phần tử giả trùng nPartsID 126, đứng trước phần tử thật, ghi W40001', trung, mong='TRÙNG nPartsID', tho=True)
    _thu_gac('PH-64 v26 nguyên vẹn kiểm như BẢN PHÁT HÀNH (chưa có khoá B12, chưa bỏ Twinkles, macro chưa viết lại)', lambda k: None,
             mong=('THIẾU thay đổi bắt buộc khi phát hành (PH-64)', 'macro chưa viết lại'), phat_hanh=True)
    _thu_gac('PH-64 v26 nguyên vẹn KHÔNG ở chế độ phát hành: không đòi', lambda k: None, khong='')
    ds = json.load(open(G.DS_CHO_PHEP, encoding='utf-8'))
    bb = sorted(m['ma'] for m in ds['doi_phan_tu'] + ds['macro'] if m.get('bat_buoc'))
    kiem('PH-64 danh sách cho phép đánh dấu đúng 10 mục bắt buộc (R-MOD-03, 04, 06, 07, R-COL-07, R-NAV-07 — L29 thêm DOCK-03, KPD-01, MOD-07c)',
         bb == ['COL-07', 'DOCK-03', 'KPD-01', 'MOD-04a', 'MOD-04c', 'MOD-06a', 'MOD-06c', 'MOD-07a', 'MOD-07b', 'MOD-07c'], bb)


def don_vi_l27():
    """Lệnh L27 (AP3): ĐNTĐ-21 luật 'trang trí thuần' · ĐNTĐ-22 ba mục đổi khoá · ĐNTĐ-23 coil B14 trong macro nền ·
    ĐNTĐ-24 nhãn khối áp hút."""
    xoa = lambda sid, pid: (lambda k: k.op('delete_element', sid=sid, index=k.idx(sid, pid)))
    # ---- ĐNTĐ-21
    r = _thu_gac('ĐNTĐ-21 xoá chữ trang trí 2:29 "Bean temperature" ở màn 2, gói AP3', xoa('2', '29'), goi='AP3', khong='')
    kiem('ĐNTĐ-21 lần xoá đó được ghi là "xoá trang trí" theo mục TT-AP3', ('xoá trang trí', '2:29', 'TT-AP3') in [tuple(x) for x in r['doi_duoc_phep']],
         r['doi_duoc_phep'][:3])
    _thu_gac('ĐNTĐ-21 xoá khung 10.2 (2:20), vạch 10.1 (2:49), chấm 10.3 (2:98), thang 10.7 (2:73) ở màn 2, gói AP3',
             lambda k: [k.op('delete_element', sid='2', index=k.idx('2', p_)) for p_ in ('20', '49', '98', '73')], goi='AP3', khong='')
    _thu_gac('ĐNTĐ-21 xoá chữ trang trí 2:29 ở gói AP2 (mục TT-AP3 chưa có hiệu lực)', xoa('2', '29'), goi='AP2', mong='MẤT phần tử ngoài danh sách')
    A = G.chup(K.SRC)[0]
    tt5 = sorted(int(p_) for (s_, p_), v in A['el'].items() if s_ == '5' and G._trang_tri_thuan(v))
    _thu_gac('ĐNTĐ-21 xoá chữ trang trí trên màn 5 (màn không khai dựng lại ở AP3)', xoa('5', str(tt5[0])), goi='AP3', mong='MẤT phần tử ngoài danh sách')
    _thu_gac('ĐNTĐ-21 xoá chữ CÓ ẩn/hiện theo coil (2:138, B10) — không phải trang trí thuần', xoa('2', '138'), goi='AP3', mong='MẤT phần tử ngoài danh sách')
    _thu_gac('ĐNTĐ-21 xoá ô số BT 2:22 (đọc W40061) — mang số liệu', xoa('2', '22'), goi='AP3', mong='MẤT phần tử ngoài danh sách')
    _thu_gac('ĐNTĐ-21 xoá đèn 2:36 (đọc W40060)', xoa('2', '36'), goi='AP3', mong='MẤT phần tử ngoài danh sách')
    kiem('ĐNTĐ-21 màn 2 của v26: 75 phần tử trang trí thuần; 4 chữ có ẩn/hiện (118, 138, 143, 145) không thuộc luật',
         sum(1 for (s_, p_), v in A['el'].items() if s_ == '2' and G._trang_tri_thuan(v)) == 75
         and sorted(p_ for (s_, p_), v in A['el'].items() if s_ == '2' and G._g(v, 'Type') == '10' and not G._trang_tri_thuan(v)) == ['118', '138', '143', '145'])
    # ---- ĐNTĐ-22
    _thu_gac('ĐNTĐ-22a số áp hút thực 2:110 chỉ hiện theo B11 (VAC-01)', lambda k: _dat_tho(k, '2', '110', 'VisibleVar', '{Link2}1@B11'), goi='AP3', khong='', tho=True)
    _thu_gac('ĐNTĐ-22a 2:110 ẩn/hiện theo coil KHÁC (B10)', lambda k: _dat_tho(k, '2', '110', 'VisibleVar', '{Link2}1@B10'), goi='AP3',
             mong='ĐỔI khoá bảo vệ ngoài danh sách', tho=True)
    _thu_gac('ĐNTĐ-22a 2:110 theo B11 nhưng đảo điều kiện hiện (VisibleCondition 0)',
             lambda k: (_dat_tho(k, '2', '110', 'VisibleVar', '{Link2}1@B11'), _dat_tho(k, '2', '110', 'VisibleCondition', 0)), goi='AP3',
             mong='ĐỔI khoá bảo vệ ngoài danh sách', tho=True)
    _thu_gac('ĐNTĐ-22b tốc độ trống thực 2:19 số nguyên: DotNum 0 + Gain 0.0098 (TRONG-01)',
             lambda k: (_dat_tho(k, '2', '19', 'DotNum', 0), _dat_tho(k, '2', '19', 'GainValue', '0.0098')), goi='AP3', khong='', tho=True)
    _thu_gac('ĐNTĐ-22b 2:19 đổi DotNum mà QUÊN Gain (hiện sai 10 lần — A4 của sổ lỗi)', lambda k: _dat_tho(k, '2', '19', 'DotNum', 0), goi='AP3',
             mong='chưa đúng giá trị bắt buộc', tho=True)
    _thu_gac('ĐNTĐ-22c số hồ sơ 2:32 chỉ hiện khi rang thường (B5 = 0) (HS-01)', lambda k: _dat_tho(k, '2', '32', 'VisibleVar', '{Link2}1@B5'), goi='AP3',
             khong='', tho=True)
    _thu_gac('ĐNTĐ-22 đổi ẩn/hiện của ô số KHÁC không có mục (2:22 BT theo B5)', lambda k: _dat_tho(k, '2', '22', 'VisibleVar', '{Link2}1@B5'), goi='AP3',
             mong='ĐỔI khoá bảo vệ ngoài danh sách', tho=True)
    # ---- ĐNTĐ-23
    goc = MC.chu(A['mac_chu']['Application.BackgroundMacroLen'])
    nen = MM.nen(goc)
    _thu_gac('ĐNTĐ-23 macro nền C.5 có khối B14 (tự động + đã nạp + chưa xả)', lambda k: _ghi_macro(k, nen, 'BackgroundMacro'), goi='AP3', khong='')
    _thu_gac('ĐNTĐ-23 macro nền KHÔNG tính B14', lambda k: _ghi_macro(k, [x for x in nen if 'B14' not in x], 'BackgroundMacro'), goi='AP3',
             mong='MACRO chung sai luật', trong='B14')
    i14 = [n for n, x in enumerate(nen) if x.strip() == 'BITON ({Link2}1@B14)'][0]
    dao = list(nen)
    dao[i14] = dao[i14].replace('BITON', 'BITOFF')
    _thu_gac('ĐNTĐ-23 macro nền không bao giờ bật B14 (sai đặc tả)', lambda k: _ghi_macro(k, dao, 'BackgroundMacro'), goi='AP3',
             mong='MACRO chung sai luật', trong='B14')
    ds = json.load(open(G.DS_CHO_PHEP, encoding='utf-8'))
    kiem('ĐNTĐ-23 danh sách cho phép: B14 là coil mới; MOD-07b phải ghi và được đổi B14',
         '{Link2}1@B14' in ds['coil_moi'] and all('{Link2}1@B14' in m['luat'][k_] for m in ds['macro'] if m['ma'] == 'MOD-07b' for k_ in ('phai_ghi', 'duoc_doi')))

    # ---- ĐNTĐ-24: nhãn khối áp hút — chữ đặt GIỮA ô nhập $M48 (2:146)
    # Ô gió 2:137 (hiện khi B10 = 0) và ô áp hút 2:146 (hiện khi B11 = 0) TRÙNG HỘP: nhãn mang cùng điều kiện ẩn/hiện của ô nó thuộc
    def nhan_ap_hut(en, vi, hien=('{Link2}1@B11', 0)):
        def f(k):
            e = k.el('2', k.idx('2', '146'))[0]
            x, y, w, h = (int(W.getk(e, q)) for q in ('X', 'Y', 'Width', 'Height'))
            k.them_chu('2', (x + 2, y + h // 2 - 10, x + w - 2, y + h // 2 + 10), en, vi, 'nhan', 'ink', 'l', nen='page', hien=hien)
        return f
    _thu_gac('ĐNTĐ-24 nhãn "Vacuum" / "Áp hút" (hiện theo B11) trong ô áp hút đặt $M48', nhan_ap_hut('Vacuum', 'Áp hút'), goi='AP3', khong='')
    _thu_gac('ĐNTĐ-24 chữ nguồn "Profile" / "Hồ sơ" (hiện theo B11) trong ô áp hút đặt $M48', nhan_ap_hut('Profile', 'Hồ sơ'), goi='AP3', khong='')
    _thu_gac('ĐNTĐ-24 nhãn "Air" / "Gió" (hiện theo B11) đặt nhầm vào ô áp hút $M48', nhan_ap_hut('Air', 'Gió'), goi='AP3',
             mong='NHÃN không thuộc chức năng', trong='$M48')
    _thu_gac('ĐNTĐ-24 nhãn "Vacuum" LUÔN HIỆN trên chỗ ô gió và ô áp hút thay nhau: sai khi ô gió đang hiện', nhan_ap_hut('Vacuum', 'Áp hút', None), goi='AP3',
             mong='NHÃN không thuộc chức năng', trong='$M35')


def don_vi_l28():
    """Lệnh L28 (AP3): ĐNTĐ-25 — địa chỉ đọc mới đã khai; cặp ô cùng có ẩn/hiện không bị coi là chồng ô chạm."""
    def den_moi(dia_chi):
        def f(k):
            n = next(i for i in range(k.n('2')) if W.getk(k.el('2', i)[0], 'Type') == '2' and W.getk(k.el('2', i)[0], 'ReadVar')
                     and not W.getk(k.el('2', i)[0], 'WriteVar') and W.getk(k.el('2', i)[0], 'MemLen') != '0')
            m = k.op('copy_element', sid='2', index=n, dx=4, dy=4)['to']['index']
            k.op('set_prop', sid='2', index=m, props={'ReadVar': dia_chi, 'X': 0, 'Y': 0})
        return f
    for a_ in ('{Link2}1@W40094', '{Link2}1@W40096'):
        _thu_gac('ĐNTĐ-25a đèn mới đọc %s (cờ mốc đã khai ở dia_chi_moi)' % a_[9:], den_moi(a_), goi='AP3', khong='')
    _thu_gac('ĐNTĐ-25a ô số mới đọc $966 (số con trỏ đã khai)', lambda k: k.them_so('2', (0, 0, 40, 20), '$966'), goi='AP3', khong='')
    _thu_gac('ĐNTĐ-25a đèn mới đọc W40097 (sát bên, CHƯA khai)', den_moi('{Link2}1@W40097'), goi='AP3', mong='đọc địa chỉ chưa khai')
    _thu_gac('ĐNTĐ-25a ô số mới đọc $967 (CHƯA khai)', lambda k: k.them_so('2', (0, 0, 40, 20), '$967'), goi='AP3', mong='đọc địa chỉ chưa khai')

    # luật kiểu: hai nút khác tác dụng chồng nhau trên màn thử
    def chong(p1, p2):
        def f(k):
            k.op('clone_screen', sid='23', new_id=T90, name_en='T', name_vi='T')
            for j in reversed(range(k.n(T90))):
                k.op('delete_element', sid=T90, index=j)
            P.man_chinh(k, T90)
            for p_ in (p1, p2):
                i = k.op('copy_element', sid='2', index=k.idx('2', p_), to_screen=T90, x=100, y=100)['to']['index']
                P.nut_cong_tru(k, T90, i, (100, 100, 170, 170), 'cong')
        return f
    r = _thu_gac('ĐNTĐ-25b nút [+] gió (ẩn/hiện B10) và nút [+] áp hút (ẩn/hiện B11) trùng chỗ', chong('141', '147'), man_thu=(T90,), kieu=(T90,), cach='chay')
    kiem('ĐNTĐ-25b luật kiểu KHÔNG báo chồng ô chạm cho cặp cùng có ẩn/hiện', not _co_vp(r, 'HAI Ô CHẠM chồng nhau'), [v for v in r['vi_pham_kieu']][:2])
    r = _thu_gac('ĐNTĐ-25b nút [+] gió (ẩn/hiện B10) và nút [+] trống (luôn hiện) trùng chỗ', chong('141', '133'), man_thu=(T90,), kieu=(T90,), cach='chay')
    kiem('ĐNTĐ-25b luật kiểu VẪN báo chồng ô chạm khi một nút luôn hiện', _co_vp(r, 'HAI Ô CHẠM chồng nhau'), [v[0] for v in r['vi_pham_kieu']][:3])
    nh = json.load(open(G.DS_NHAN, encoding='utf-8'))['nhan']['{Link2}1@W40151']
    kiem('ĐNTĐ-27 từ điển nhãn của nút START có "Gas stays ON" / "Gas KHÔNG tắt"', 'Gas stays ON' in nh and 'Gas KHÔNG tắt' in nh, nh)


def don_vi_l29():
    """Lệnh L29 (vòng sửa G3): ĐNTĐ-29 coil B15/B16 + START ẩn biển cấm (MOD-07c) · ĐNTĐ-33 coil B17–B19 · ĐNTĐ-34 dải khoá B6
    (miễn trừ hẹp của luật che PH-61, DOCK-03) · ĐNTĐ-32 khung bàn phím (KPD-01) · ĐNTĐ-36 khối hai lớp của Kit.khoi."""
    A = G.chup(K.SRC)[0]
    nen = MM.nen(MC.chu(A['mac_chu']['Application.BackgroundMacroLen']))
    # ---- macro nền: đủ 5 coil đúng đặc tả thì qua; thiếu khối hoặc sai một nhánh thì chặn
    _thu_gac('L29 macro nền C.5 có khối B15–B19', lambda k: _ghi_macro(k, nen, 'BackgroundMacro'), goi='AP3', khong='')
    thieu = [x for x in nen if not any(('B%d)' % b) in x for b in range(15, 20))]
    _thu_gac('L29 macro nền KHÔNG tính B15–B19', lambda k: _ghi_macro(k, thieu, 'BackgroundMacro'), goi='AP3', mong='MACRO chung sai luật', trong='B15')
    i16 = [n for n, x in enumerate(nen) if x.strip() == 'BITON ({Link2}1@B16)'][0]
    dao = list(nen)
    dao[i16] = dao[i16].replace('BITON', 'BITOFF')
    _thu_gac('L29 macro nền tự động + đã nạp + cửa xả mở mà không bật B16 (sai đặc tả)', lambda k: _ghi_macro(k, dao, 'BackgroundMacro'), goi='AP3',
             mong='MACRO chung sai luật', trong='B16')
    i18 = [n for n, x in enumerate(nen) if x.strip() == 'BITON ({Link2}1@B18)'][0]
    dao = list(nen)
    dao[i18] = dao[i18].replace('B18', 'B19')
    _thu_gac('L29 macro nền bật nhầm B19 thay B18 khi qua TP', lambda k: _ghi_macro(k, dao, 'BackgroundMacro'), goi='AP3', mong='MACRO chung sai luật')
    vd = {MC._W(n): 0 for n in (40001, 40023, 40119, 40008, 40015, 40082, 40083, 40070)}
    for ten, doi, mong_ in (('rảnh, tự động, chưa nạp', {40023: 1}, {15: 1, 16: 0, 17: 0, 3: 1}),
                           ('rảnh, tự động, đã nạp, cửa xả mở', {40023: 1, 40119: 1, 40008: 1}, {15: 0, 16: 1, 3: 1}),
                           ('rảnh, rang thường, cửa xả mở', {40008: 1}, {15: 0, 16: 1, 3: 1}),
                           ('đang có mẻ tự động, hồ sơ mất hợp lệ', {40001: 1, 40023: 1}, {15: 0, 16: 0, 17: 1, 3: 0}),
                           ('qua TP, đã xả', {40070: 934, 40083: 2200}, {18: 1, 19: 1})):
        m = dict(vd)
        m.update({MC._W(a): v for a, v in doi.items()})
        ra, _ = MC._c5_nen(m)
        kiem('L29 đặc tả C5-nen: %s' % ten, all(ra[MC._B(b)] == v for b, v in mong_.items()), {b: ra[MC._B(b)] for b in mong_})
    # ---- B3 = B15 hoặc B16 trên toàn miền đặc tả
    import itertools
    D = MC.DAC_TA['C5-nen']['vao']
    sai = [t for t in itertools.product(*D.values()) for m in [dict(zip(D, t))] for ra in [MC._c5_nen(m)[0]]
           if ra[MC._B(3)] != (ra[MC._B(15)] | ra[MC._B(16)])]
    kiem('L29 đặc tả C5-nen: B3 = B15 hoặc B16 ở mọi tổ hợp (%d)' % len(list(itertools.product(*D.values()))), not sai, sai[:2])
    # ---- MOD-07c: START ẩn biển cấm, giữ khoá B3
    _thu_gac('L29 MOD-07c START 2:10 ẩn biển cấm Delta (InterLockViewMode 0), giữ B3', lambda k: k.khoa('2', k.idx('2', '10'), '{Link2}1@B3', 0, 0),
             goi='AP3', khong='')
    _thu_gac('L29 START 2:10 đổi coil khoá sang B12', lambda k: k.khoa('2', k.idx('2', '10'), '{Link2}1@B12', 0, 0), goi='AP3',
             mong='ĐỔI khoá bảo vệ ngoài danh sách')
    # ---- DOCK-03 + miễn trừ luật che: đèn đọc CHÍNH coil khoá B6, State 0 trong suốt
    def dai_b6(coil='{Link2}1@B6', anh_st0=False, khoa=True):
        def f(k):
            if khoa:
                for p_ in ('149', '11'):
                    k.khoa('2', k.idx('2', p_), '{Link2}1@B6', 0, 0)
            e = k.el('2', k.idx('2', '11'))[0]
            x, y, w, h = (int(W.getk(e, q)) for q in ('X', 'Y', 'Width', 'Height'))
            i = k.them_den('2', coil)
            k.hop('2', i, (x, y + 20, x + w, y + h))
            k.op('set_prop', sid='2', index=i, props={'Style': 3})
            pic = k.mat_anh('thu_dai_%dx%d' % (w, h - 20), w, h - 20, lambda d, S: P._khung(d, S, w, h - 20, 'card', 'line-ctrl', 1, 0), nen='page')
            k.dat_anh('2', i, pic, states=[0, 1] if anh_st0 else [1])
        return f
    _thu_gac('L29 dải khoá đọc B6 che 2:11 (State 0 trong suốt) — chỉ hiện khi nút đã khoá', dai_b6(), goi='AP3', khong='')
    _thu_gac('L29 dải đọc B12 (KHÔNG phải coil khoá của 2:11) che 2:11', dai_b6('{Link2}1@B12'), goi='AP3', mong='HÌNH / ĐÈN vẽ đè')
    _thu_gac('L29 dải đọc B6 nhưng State 0 cũng có ảnh (luôn che)', dai_b6(anh_st0=True), goi='AP3', mong='HÌNH / ĐÈN vẽ đè')
    _thu_gac('L29 Tay đảo 2:11 đổi coil khoá B6 -> B12', lambda k: k.khoa('2', k.idx('2', '11'), '{Link2}1@B12', 0, 0), goi='AP3',
             mong='ĐỔI khoá bảo vệ ngoài danh sách')
    # ---- KPD-01
    KP = {'KeyPadLeft': 110, 'KeyPadTop': 100, 'KeyPadRight': 620, 'KeyPadBottom': 463, 'TitleHeight': 34}
    _thu_gac('L29 KPD-01 khung bàn phím của 2:64 đúng giá trị', lambda k: k.op('set_prop', sid='2', index=k.idx('2', '64'), props=KP), goi='AP3', khong='')
    _thu_gac('L29 khung bàn phím 2:64 lệch (KeyPadLeft 256 — che thẻ BT)', lambda k: k.op('set_prop', sid='2', index=k.idx('2', '64'), props=dict(KP, KeyPadLeft=256)),
             goi='AP3', mong='chưa đúng giá trị bắt buộc')
    _thu_gac('L29 khung bàn phím đặt cho ô số 2:22 (không có mục)', lambda k: _dat_tho(k, '2', '22', 'KeyPadLeft', 110), goi='AP3',
             mong='ĐỔI khoá bảo vệ ngoài danh sách', tho=True)
    # ---- ĐNTĐ-36: Kit.khoi hai lớp
    k = K.Kit28()
    t = k.khoi('2', (300, 300, 400, 360), 'card', 'line-card', 8, vai='the')
    e, sts = k.el('2', t)
    ng = k.idx('2', k._lop_ngoai['2:%s' % k.pid('2', t)])
    en_, sn = k.el('2', ng)
    kiem('ĐNTĐ-36 Kit.khoi có viền + bo: lớp trong lùi 1 px, r − 1, không viền, antialiasing 1, EnableCustomRadius 0',
         K.hop_cua(e) == (301, 301, 399, 359) and W.getk(e, 'RoundRadius') == '7' and W.getk(e, 'ShowBorder') == '0'
         and W.getk(e, 'antialiasing') == '1' and W.getk(e, 'EnableCustomRadius') == '0', [W.getk(e, q) for q in ('X', 'RoundRadius', 'ShowBorder', 'antialiasing')])
    kiem('ĐNTĐ-36 lớp ngoài: hộp đủ, tô màu viền, không viền phần tử, vẽ DƯỚI lớp trong',
         K.hop_cua(en_) == (300, 300, 400, 360) and K.hex_mau(W.getk(sn[0], 'FgFillColor')) == K.mau('line-card') and W.getk(en_, 'ShowBorder') == '0' and ng < t,
         (K.hop_cua(en_), W.getk(sn[0], 'FgFillColor'), ng, t))
    n1 = k.khoi('2', (300, 400, 301, 450), 'line-ctrl', 'line-ctrl', 0, vai='net')
    kiem('ĐNTĐ-36 nét mảnh (bo 0) vẫn MỘT lớp có viền (PH-49)', '2:%s' % k.pid('2', n1) not in k._lop_ngoai and W.getk(k.el('2', n1)[0], 'ShowBorder') == '1')
    k.lop('2', [k.pid('2', t)])
    items = W.elements_of(k.ini, '2')
    pids = [W.getk(x, 'nPartsID') for x, _s in items]
    kiem('ĐNTĐ-36 Kit.lop kéo lớp ngoài xuống ngay dưới lớp trong', pids[:2] == [k._lop_ngoai['2:%s' % pids[1]], pids[1]], pids[:3])
    it = [(bytes(a), [bytes(b) for b in c]) for a, c in items]
    kiem('ĐNTĐ-36 khung chứa của lớp trong = hộp lớp ngoài (đo lề chữ R-QA-04)', K._khung_hai_lop(it, 1, K.hop_cua(it[1][0])) == (300, 300, 400, 360))
    ds = json.load(open(G.DS_NHAN, encoding='utf-8'))['nhan']['{Link2}1@W40151']
    kiem('ĐNTĐ-29 từ điển nhãn START có hai lý do khoá EN/VI', all(x in ds for x in ('No profile loaded', 'Chưa nạp hồ sơ', 'Drop door open', 'Cửa xả đang mở')))


def don_vi_l30():
    """Lệnh L30: PH-76 — luật bắt buộc khi phát hành (PH-64) không báo "mất phần tử" cho phần tử đã xoá theo mục xoá được duyệt;
    PH-75 — mô hình lint chữ vẽ lúc chạy nhiều dòng."""
    def vp_mat(r, pt):
        return [v for v in r['vi_pham_chuc_nang'] + r['vi_pham_kieu'] if 'mất phần tử' in str(v[0]) and pt in str(v)]
    r = _thu_gac('PH-76 phát hành: xoá 2:152 theo mục SRC-01', lambda k: k.op('delete_element', sid='2', index=k.idx('2', '152')), phat_hanh=True)
    kiem('PH-76 COL-07 không báo "mất phần tử" cho 2:152 đã xoá theo SRC-01', not vp_mat(r, '2:152'), vp_mat(r, '2:152')[:2])
    r = _thu_gac('PH-76 phát hành: xoá nút chế độ 2:5 (MOD-04a bắt buộc, KHÔNG có mục xoá)', lambda k: k.op('delete_element', sid='2', index=k.idx('2', '5')),
                 phat_hanh=True)
    kiem('PH-76 vẫn báo "mất phần tử" cho 2:5', bool(vp_mat(r, '2:5')), [v[0] for v in r['vi_pham_chuc_nang']][:3])
    sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
    import dpa_exact as DX
    m = DX.Build.__new__(DX.Build)                           # _runtime_text không dùng thuộc tính của bản dịch
    el = {'index': 0, 'type': 'T', 'box': (100, 100, 80, 38), 'props': {}, 'VisibleVar': None}
    for chu_, mong_ in (('Gas\r\ncommand', True), ('Gascommandxx\r\nGas', False)):
        t = m._runtime_text(0, el, 0, {'wTextLen0$': chu_, 'FontSize0': '16', 'FontAlign': '34'}, 0, 0, 0)
        trong_hop = bool(t) and t['ink'][0] >= 100 and t['ink'][2] <= 180
        kiem('PH-75 lint: %r căn giữa hộp 80 px — %s' % (chu_, 'mực nằm trong hộp' if mong_ else 'dòng dài hơn hộp VẪN bị coi là tràn'),
             trong_hop == mong_, t and t['ink'])


def _dong_alarm(ini, so_nguon, so_moi, o_chot='$990', chu=None):
    """Bytes một dòng cảnh báo mới = bản sao dòng so_nguon của khối [Alarm] (đổi số dòng, AlarmVar, chữ hai ngôn ngữ)."""
    a, b = W._sec(ini, 'Alarm')
    blk = bytes(ini[a:b])
    i = blk.index(b'\r\nAlarmEnable%03d=' % so_nguon)
    j = blk.find(b'\r\nAlarmEnable%03d=' % (so_nguon + 1), i + 2)
    dong = blk[i:j if j > 0 else len(blk)].rstrip(b'\r\n')     # dòng cuối khối mang theo CRLF kết thúc khối
    dong = re.sub(rb'(\r\n(?:Alarm[A-Za-z]+|wMessageLen))%03d' % so_nguon, rb'\g<1>%03d' % so_moi, dong)
    dong = W.setk(dong, 'AlarmVar%03d' % so_moi, o_chot)
    for lg in ('000', '001'):
        cu = W.getstr(dong, 'wMessageLen%03d-%s' % (so_moi, lg))
        dong = W.setstr(dong, 'wMessageLen%03d-%s' % (so_moi, lg), chu if chu is not None else 'CHỜ XÁC NHẬN ' + cu)
    return dong


def _noi_alarm(k, cac_dong, sua_cu=None):
    """Nối các dòng vào cuối khối [Alarm] (giữ nguyên từng byte phần cũ); sua_cu(blk) -> blk để cài lỗi vào phần cũ."""
    k.flush()
    a, b = W._sec(k.ini, 'Alarm')
    blk = bytes(k.ini[a:b])
    if sua_cu:
        blk = sua_cu(blk)
    duoi = blk[len(blk.rstrip(b'\r\n')):]
    them = b''.join(cac_dong)
    k.ini = k.ini[:a] + blk.rstrip(b'\r\n') + them + duoi + k.ini[b:]


def don_vi_l40():
    """Lệnh L40 (ĐNTĐ-65, L39): luật them_man (màn mới cho tab — PH-104) và canh_bao_chot (R-ALM-05). Mỗi luật: ca đúng phải qua,
    mỗi cách phá phải bị bắt."""
    def chep_man(sid='22', mau='23'):
        return lambda k: k.op('clone_screen', sid=mau, new_id=sid, name_en='Tab', name_vi='Tab')
    _thu_gac('them_man: màn 22 chép nguyên màn 23 (C-MAN-02)', chep_man(), goi='AP4', khong='')
    _thu_gac('them_man: màn 21 chép nguyên màn 10 (C-MAN-01)', chep_man('21', '10'), goi='AP4', khong='')
    _thu_gac('them_man: màn 27 chưa khai', chep_man('27'), goi='AP4', mong='THÊM màn ngoài danh sách')
    _thu_gac('them_man: màn 22 khai ở gói AP4, kiểm gói AP3', chep_man(), goi='AP3', mong='THÊM màn ngoài danh sách')
    _thu_gac('them_man: màn 22 chép từ màn 6 thay vì màn mẫu 23', chep_man('22', '6'), goi='AP4', mong='THÊM màn khác màn mẫu')

    def man_doi_khoa(k):
        chep_man()(k)
        k.flush()
        a, e, bnd, i, j = W.screen_range(k.ini, '22')
        k.ini = k.ini[:bnd[i][0]] + W.setk(k.ini[bnd[i][0]:bnd[i][1]], 'Height', '500') + k.ini[bnd[i][1]:]
    _thu_gac('them_man: màn 22 đổi khoá cấp màn Height', man_doi_khoa, goi='AP4', mong='THÊM màn khác màn mẫu', tho=True)
    nut = next((p for (s, p), v in G.chup(K.SRC)[0]['el'].items() if s == '23' and G._g(v, 'GoToScreenID') not in G.TRONG + ('0',)), None)

    def man_doi_nut(k):
        chep_man()(k)
        _dat_tho(k, '22', nut, 'GoToScreenID', '6' if G._g(G.chup(K.SRC)[0]['el'][('23', nut)], 'GoToScreenID') != '6' else '12')
    _thu_gac('them_man: nút chuyển màn 22:%s chép rồi đổi đích' % nut, man_doi_nut, goi='AP4', mong='THÊM phần tử có chức năng ngoài danh sách', tho=True)

    def man_nut_nho(k):                                       # lỗi hình học MỚI trên màn chép: lỗi sẵn có của màn mẫu không được che nó
        chep_man()(k)
        _dat_tho(k, '22', nut, 'Width', '10')
    _thu_gac('them_man: nút 22:%s chép rồi thu còn 10 px' % nut, man_nut_nho, goi='AP4', mong='nhỏ hơn', tho=True)
    # ---- canh_bao_chot: v26 có dòng 264…275 = mã 401…412 kích theo W40041; dòng mới bắt đầu từ 276
    ini0 = W.decode(K.SRC)[1]

    def chot(cap, sua_cu=None, **kw):
        return lambda k: _noi_alarm(k, [_dong_alarm(ini0, nguon, 276 + i, **kw) for i, nguon in enumerate(cap)], sua_cu)
    _thu_gac('canh_bao_chot: 12 dòng chốt mã 401…412 (ALM-05d)', chot(range(264, 276)), goi='AP4', khong='', tho=True)
    _thu_gac('canh_bao_chot: không khai ở gói AP3', chot([264]), goi='AP3', mong='mục cấu hình', tho=True)
    _thu_gac('canh_bao_chot: dòng chốt đọc $991 thay vì ô chốt', chot([264], o_chot='$991'), goi='AP4', mong='CẢNH BÁO', trong='ô chốt', tho=True)
    _thu_gac('canh_bao_chot: dòng chốt chép dòng 21 (mã thường 28)', chot([21]), goi='AP4', mong='CẢNH BÁO', trong='không phải mã', tho=True)
    _thu_gac('canh_bao_chot: hai dòng cùng mã 401', chot([264, 264]), goi='AP4', mong='CẢNH BÁO', trong='đã có dòng chốt', tho=True)
    _thu_gac('canh_bao_chot: chữ không mang mã', chot([264], chu='CHỜ XÁC NHẬN - FIRE ALARM'), goi='AP4', mong='CẢNH BÁO', trong='không mang mã', tho=True)

    def doi_toan_tu(k):
        chot([264])(k)
        a, b = W._sec(k.ini, 'Alarm')
        k.ini = k.ini[:a] + W.setk(bytes(k.ini[a:b]), 'AlarmTriggerOperator276-001', '4') + k.ini[b:]
    _thu_gac('canh_bao_chot: dòng chốt đổi toán tử kích', doi_toan_tu, goi='AP4', mong='CẢNH BÁO', trong='khác dòng nguồn', tho=True)

    def nhay_so(k):
        _noi_alarm(k, [_dong_alarm(ini0, 264, 277)])
    _thu_gac('canh_bao_chot: số dòng nhảy (277 thay vì 276)', nhay_so, goi='AP4', mong='CẢNH BÁO', trong='liên tiếp', tho=True)

    def khoa_la(k):
        _noi_alarm(k, [_dong_alarm(ini0, 264, 276), b'\r\nAckAllAlarmVar={Link2}1@W40001'])
    _thu_gac('canh_bao_chot: phần nối chèn khoá đầu khối AckAllAlarmVar', khoa_la, goi='AP4', mong='CẢNH BÁO', trong='khoá lạ', tho=True)

    def rac(k):
        _noi_alarm(k, [_dong_alarm(ini0, 264, 276), b'\r\n\x01\x02rac'])
    _thu_gac('canh_bao_chot: phần nối có byte rác', rac, goi='AP4', mong='CẢNH BÁO', trong='byte không thuộc', tho=True)
    # ---- ALM-05b: nút đặt giá trị 1.7 nhập từ ví dụ Delta (nhu_mau, đúng mã băm file mẫu)
    import ui_g4c as G4C

    def nut17(sid='23', ghi='$990', gt=0, en='Acknowledge', vi='Xác nhận đã xem'):
        def f(k):
            k.flush()
            k.ini, _i = G4C.nhap_nut17(k.ini, sid, (700, 500, 260, 70), ghi, gt, en, vi, ini0)
        return f
    _thu_gac('ALM-05b: nút 1.7 ghi $990 = 0 trên màn 23', nut17(), goi='AP4', khong='', tho=True)
    _thu_gac('ALM-05b: nút 1.7 ghi $990 = 5', nut17(gt=5), goi='AP4', mong='THÊM phần tử có chức năng', trong='SetValue', tho=True)
    _thu_gac('ALM-05b: nút 1.7 ghi $991', nut17(ghi='$991'), goi='AP4', mong='THÊM phần tử có chức năng', tho=True)
    _thu_gac('ALM-05b: nút 1.7 trên màn 2 (ngoài danh sách màn)', nut17(sid='2'), goi='AP4', mong='THÊM phần tử có chức năng', tho=True)
    _thu_gac('ALM-05b: nút 1.7 mang nhãn "Start batch"', nut17(en='Start batch', vi='Bắt đầu mẻ'), goi='AP4', mong='NHÃN', tho=True)

    def nut17_macro(k):
        k.flush()
        k.ini, i = G4C.nhap_nut17(k.ini, '23', (700, 500, 260, 70), '$990', 0, 'Acknowledge', 'Xác nhận đã xem', ini0)
        k.op('macro_write', code='{Link2}1@W40001 = 0\n', kind='AfterExecMacro', sid='23', index=i)
    _thu_gac('ALM-05b: nút 1.7 gắn macro ghi W40001', nut17_macro, goi='AP4', mong='THÊM phần tử có chức năng', trong='macro', tho=True)
    _v, loi = G._pt_mau_ngoai({'tep': G4C.AF, 'sha256_16': '0000000000000000', 'man': '8', 'chi_so': 26})
    kiem('ALM-05b: file mẫu sai mã băm bị từ chối', _v is None and loi and 'mã băm' in loi[0], loi)
    _thu_gac('canh_bao_chot: sửa chữ dòng cũ 275 kèm dòng chốt đúng',
             chot([264], sua_cu=lambda blk: W.setstr(blk, 'wMessageLen275-000', '412 - doi chu')), goi='AP4', mong='CẢNH BÁO', trong='phần cũ', tho=True)


def don_vi_l42():
    """L42 (ĐNTĐ-64): khoá project SaveScrDelayTime (bảo vệ màn hình) chỉ đổi được đúng giá trị khai ở mục cau_hinh SCR-01."""
    def man_hinh(phut):
        def f(k):
            k.flush()
            a, b = W._sec(k.ini, 'Application')
            k.ini = k.ini[:a] + W.setk(k.ini[a:b], 'SaveScrDelayTime', phut) + k.ini[b:]
        return f
    _thu_gac('SCR-01: bảo vệ màn hình 30 phút', man_hinh(30), goi='AP4', khong='', tho=True)
    _thu_gac('SCR-01: bảo vệ màn hình 5 phút (khác mục)', man_hinh(5), goi='AP4', mong='khoá project', tho=True)
    _thu_gac('SCR-01: khai ở gói AP4, kiểm gói AP3', man_hinh(30), goi='AP3', mong='khoá project', tho=True)
    # ĐNTĐ-61: đèn cân thấp W40124 theo 24 kg — CAN-03 (gói AP4, thay_muc MOD-07b, đặc tả C5-nen-L42) chỉ nhận đúng ngưỡng 2400
    goc_nen = MC.chu(G.chup(K.SRC)[0]['mac_chu']['Application.BackgroundMacroLen'])
    import ui_g4f as G4F                                       # L46: ở gói AP4 macro nền phải có ô gương (NEN-L46 thay CAN-03)
    nen_c5 = G4F.chen_noi_bo(MM.nen(goc_nen))
    nguong = lambda n: (lambda k: _ghi_macro(k, [x.replace('{Link2}1@W40084 < 45', '{Link2}1@W40084 < %d' % n) for x in nen_c5], 'BackgroundMacro'))
    _thu_gac('CAN-03: macro nền ngưỡng đèn cân 2400 (gói AP4)', nguong(2400), goi='AP4', khong='')
    _thu_gac('CAN-03: ngưỡng 46 (gói AP4) vẫn bị chặn', nguong(46), goi='AP4', mong='MACRO chung sai luật', trong='W40124')
    _thu_gac('CAN-03: ngưỡng 2399 (gói AP4) bị chặn', nguong(2399), goi='AP4', mong='MACRO chung sai luật', trong='W40124')
    nen_ap3 = MM.nen(goc_nen)                                  # gói AP3 chưa có ô gương (L46) -> chặn vì ngưỡng, không vì ô gương
    _thu_gac('CAN-03: ngưỡng 2400 kiểm ở gói AP3 bị chặn', lambda k: _ghi_macro(
        k, [x.replace('{Link2}1@W40084 < 45', '{Link2}1@W40084 < 2400') for x in nen_ap3], 'BackgroundMacro'),
        goi='AP3', mong='MACRO chung sai luật', trong='W40124')
    _thu_gac('CAN-03: ngưỡng 2400 nhưng ghi thêm W40001 (gói AP4)', lambda k: _ghi_macro(
        k, [x.replace('{Link2}1@W40084 < 45', '{Link2}1@W40084 < 2400') for x in nen_c5] + ['{Link2}1@W40001 = 0'], 'BackgroundMacro'),
        goi='AP4', mong='MACRO chung sai luật', trong='chạm ô cấm')


def don_vi_l45():
    """L45: luật canh_bao_chot mở rộng — dòng mới cho 15 mã FW-01 (chữ đúng bảng chủ máy duyệt) + chỉ chốt mã 401…414, 417.
    Từ v26 (dòng cuối 275): dòng mới 276…290 (413 = 282, 420 = 289), dòng chờ xác nhận 291…293."""
    import ui_g4e as G4E

    def dong_moi(sua=None):
        def f(k):
            G4E.noi_dong_moi(k)
            if sua:
                a, b = W._sec(k.ini, 'Alarm')
                k.ini = k.ini[:a] + sua(bytes(k.ini[a:b])) + k.ini[b:]
        return f
    _thu_gac('L45: 15 dòng mới + 3 dòng chờ xác nhận (413, 414, 417)', dong_moi(), goi='AP4', khong='', tho=True)
    _thu_gac('L45: chữ dòng 413 khác bảng đã duyệt', dong_moi(lambda blk: W.setstr(blk, 'wMessageLen282-001', '413 - Báo cháy (chữ tự sửa)')),
             goi='AP4', mong='CẢNH BÁO', trong='khác bảng', tho=True)
    _thu_gac('L45: dòng mới mã 51 không khai', dong_moi(lambda blk: W.setk(blk, 'AlarmTriggerMax276-001', 51)),
             goi='AP4', mong='CẢNH BÁO', trong='không khai', tho=True)
    _thu_gac('L45: dòng mới đổi toán tử kích', dong_moi(lambda blk: W.setk(blk, 'AlarmTriggerOperator276-001', 4)),
             goi='AP4', mong='CẢNH BÁO', trong='khác dòng mẫu', tho=True)
    _thu_gac('L45: dòng 420 (thông tin) tô đỏ', dong_moi(lambda blk: blk.replace(b'\r\nAlarmMemLen289=', b'\r\nAlarmColor289=192\r\nAlarmMemLen289=')),
             goi='AP4', mong='CẢNH BÁO', trong='màu', tho=True)

    def chot_420(blk):                                         # thêm dòng chờ xác nhận cho mã 420 (không thuộc danh sách chốt)
        d = G4E._so_lai(G4E._dong(blk, 289), 289, 294)
        d = W.setk(d, 'AlarmVar294', '$990')
        for lg in ('000', '001'):
            d = W.setstr(d, 'wMessageLen294-%s' % lg, '420 - CHO XAC NHAN - x')
        return blk.rstrip(b'\r\n') + d + blk[len(blk.rstrip(b'\r\n')):]
    _thu_gac('L45: dòng chờ xác nhận cho mã 420', dong_moi(chot_420), goi='AP4', mong='CẢNH BÁO', trong='không thuộc danh sách mã được chốt', tho=True)


def don_vi_l46():
    """L46 (đợt F): cờ HMI {Link2}1@Bn -> ô gương nội bộ $9(20+n).0. Bộ gác chỉ cho ĐÚNG cặp (L46-CO, gói AP4), khoá bắt buộc của
    mục cũ (B12 / B13) nhận ô gương của chính nó; macro nền: ô gương phải bằng cờ gốc ở mọi tổ hợp (C5-nen-L46); macro đồng hồ
    chỉ nối cuối $928 / $930 / $931 và chép đúng nhánh IF của v26; đèn trong suốt chỉ mang chữ không tính là che nút (PH-61)."""
    import ui_g3 as G3
    import ui_g4f as G4F

    def dat(sid, pid, key, val):
        return lambda k: _dat_tho(k, sid, pid, key, val)

    def khoa(sid, pid, var, muc, xem):
        return lambda k: k.khoa(sid, k.idx(sid, pid), var, muc=muc, xem=xem)
    _thu_gac('L46: 2:10 khoá B3 -> $923.0 (đúng cặp)', dat('2', '10', 'InterLockVar', '$923.0'), goi='AP4', khong='', tho=True)
    _thu_gac('L46: 2:10 khoá B3 -> $924.0 (sai cặp)', dat('2', '10', 'InterLockVar', '$924.0'), goi='AP4',
             mong='ĐỔI khoá bảo vệ ngoài danh sách', trong='$924.0', tho=True)
    _thu_gac('L46: 2:10 khoá B3 -> $923.0 kiểm gói AP3', dat('2', '10', 'InterLockVar', '$923.0'), goi='AP3',
             mong='ĐỔI khoá bảo vệ ngoài danh sách', trong='$923.0', tho=True)
    _thu_gac('L46: MOD-06a 2:126 khoá ô gương B13 ($933.0)', khoa('2', '126', '$933.0', 0, 1), goi='AP4', khong='')
    _thu_gac('L46: MOD-06a 2:126 khoá $934.0 (không phải gương B13)', khoa('2', '126', '$934.0', 0, 1), goi='AP4',
             mong='ĐỔI', trong='$934.0')
    # v26 còn nút chế độ 1:3 (khoá B2; đợt E mới xoá) -> 2:5 đọc $932.0 mà 1:3 không là khoá lẫn (bản AP4F: 1:3 đã xoá, gác 0)
    _thu_gac('L46: R-MOD-04 2:5 khoá $932.0, 1:3 vẫn B2 (khoá lẫn)', khoa('2', '5', '$932.0', 0, 0), goi='AP4',
             mong='KHOÁ đổi chế độ không đồng bộ', trong='1:3')
    _thu_gac('L46: gió / trống 2:129 khoá $933.0 (gương nguồn gas)', khoa('2', '129', '$933.0', 0, 1), goi='AP4',
             mong='KHOÁ trống/gió/chân không theo nguồn gas')
    # macro nền: chèn ô gương sau mỗi BITON / BITOFF (đúng cách ui_g4f dựng) + ngưỡng cân 2400 của CAN-03
    goc_nen = MC.chu(G.chup(K.SRC)[0]['mac_chu']['Application.BackgroundMacroLen'])
    nen = [x.replace('{Link2}1@W40084 < 45', '{Link2}1@W40084 < 2400') for x in G4F.chen_noi_bo(MM.nen(goc_nen))]

    def nen_sua(f):
        return lambda k: _ghi_macro(k, f(list(nen)), 'BackgroundMacro')

    def doi_dau(cu, moi):
        def f(ds):
            i = [j for j, x in enumerate(ds) if x.strip() == cu][0]
            ds[i] = ds[i].replace(cu, moi)
            return ds
        return f
    kiem('L46: macro nền có đủ ô gương', all(any(x.strip().startswith('$%d = ' % (920 + n)) for x in nen) for n in (3, 4, 5, 12, 13, 14, 15, 16, 17, 18, 19)),
         sorted({x.strip()[:4] for x in nen if x.strip().startswith('$9')}))
    _thu_gac('L46: macro nền + ô gương (gói AP4)', nen_sua(lambda ds: ds), goi='AP4', khong='')
    _thu_gac('L46: macro nền + ô gương kiểm gói AP3', nen_sua(lambda ds: ds), goi='AP3', mong='MACRO chung sai luật')
    _thu_gac('L46: ô gương $923 ghi ngược (1 -> 0)', nen_sua(doi_dau('$923 = 1', '$923 = 0')), goi='AP4', mong='MACRO chung sai luật', trong='$923')
    _thu_gac('L46: thiếu một dòng ô gương $935', nen_sua(lambda ds: [x for j, x in enumerate(ds) if j != [i for i, y in enumerate(ds) if y.strip() == '$935 = 0'][0]]),
             goi='AP4', mong='MACRO chung sai luật', trong='$935')
    _thu_gac('L46: ô gương ghi nhầm ô $926', nen_sua(doi_dau('$925 = 0', '$926 = 0')), goi='AP4', mong='MACRO chung sai luật')
    # macro đồng hồ: chỉ nối cuối 3 ô gương; nối ô khác bị chặn
    _thu_gac('L46: đồng hồ nối cuối ô gương B8 / B10 / B11', lambda k: G3.noi_cuoi_macro(k, 'ClockMacro', G4F.MACRO_DH), goi='AP4', khong='', tho=True)
    _thu_gac('L46: đồng hồ nối cuối ghi $929', lambda k: G3.noi_cuoi_macro(k, 'ClockMacro', G4F.MACRO_DH + '$929 = 1\n'), goi='AP4',
             mong='MACRO chung sai luật', trong='$929', tho=True)
    # hành vi: khối B8 / B10 / B11 của v26 và phần nối ô gương ra cùng giá trị ở mọi tổ hợp (cả nhánh không ghi)
    dh = MC.chu(G.chup(K.SRC)[0]['mac_chu']['Application.ClockMacroLen'])
    i0 = [i for i, x in enumerate(dh) if x.strip() == 'IF {Link2}1@W40023 == 1'][0]
    i1 = [i for i in range(i0, len(dh)) if dh[i].strip() == 'ENDIF'][2] + 1    # 3 khối IF: B8 · $M47 == 0 · $M47 == 1
    f_goc = MC.bien_dich(MC.phan_tich(dh[i0:i1]))
    f_moi = MC.bien_dich(MC.phan_tich(G4F.MACRO_DH.strip('\n').split('\n')))
    sai = []
    for a in (0, 1, 2):
        for b in (0, 1, 2):
            m1, m2 = {('{Link2}1@W', 40023): a, ('$M', 47): b}, {('{Link2}1@W', 40023): a, ('$M', 47): b}
            f_goc(m1)
            f_moi(m2)
            for n in (8, 10, 11):
                if m1.get(('{Link2}1@B', n), '-') != m2.get(('$', 920 + n), '-'):
                    sai.append((a, b, n, m1.get(('{Link2}1@B', n), '-'), m2.get(('$', 920 + n), '-')))
    kiem('L46: ô gương đồng hồ = khối B8 / B10 / B11 của v26 ở 9 tổ hợp', not sai and sum('@B' in x for x in dh[i0:i1]) == 6, sai[:4] or dh[i0:i1])
    # PH-61: đèn trong suốt chỉ mang chữ (chữ ẩn/hiện theo coil board) đè nút thì không tính che; có mặt / có ảnh thì vẫn tính
    hop = G.chup(K.SRC)[0]['el'][('2', '11')]['hop']

    def den_chu(sua=None):
        def f(k):
            i = k.them_chu('2', hop, 'Locked', 'Khoá', hien=('{Link2}1@B6', 1))
            if sua:
                sua(k, i)
        return f
    for ten_, sua, mong in (('đèn trong suốt chỉ chữ', None, False),
                            ('đèn mặt đặc (Style 0)', lambda k, i: k.op('set_prop', sid='2', index=i, props={'Style': 0}), True),
                            ('đèn có ảnh ở trạng thái 1', lambda k, i: k.dat_anh('2', i, k.icon('khoa', 24, 'muc', 'card'), states=[1]), True)):
        r = _thu_gac('L46: %s đè nút 2:11' % ten_, den_chu(sua), goi='AP4')
        che = [v for v in r['vi_pham_chuc_nang'] if 'PH-61' in str(v[0]) and v[1] == '2:11']
        kiem('L46 PH-61: %s đè nút 2:11 %s' % (ten_, 'bị bắt' if mong else 'không tính che'), bool(che) == mong, che[:2])


def don_vi_l47():
    """L47 (đợt G): tiêu đề ngày / giờ / STT bảng 9.x là khoá chỉ-hiển-thị; đèn "mục đang mở" ($940.0 khai ở den_dang_mo, gói AP4)
    trùng hộp nút không tính che (PH-61) — bit khác, lệch hộp, gói AP3 vẫn bị bắt; macro đồng hồ chỉ nối thêm $940 / $941."""
    import ui_g3 as G3
    import ui_g4g as G4G
    _thu_gac('L47: tiêu đề cột ngày / giờ / STT tiếng Việt bảng 10:1', G4G.bang_10, goi='AP4', khong='', tho=True)
    hop75 = G.chup(K.SRC)[0]['el'][('2', '75')]['hop']

    def den(bit='$940.0', lech=0):
        def f(k):
            m = k.them_den('2', bit)
            k.hop('2', m, (hop75[0] + lech, hop75[1], hop75[2] + lech, hop75[3]))
            k.dat_anh('2', m, k.mat_anh('g-test-mat_%dx%d' % (hop75[2] - hop75[0], hop75[3] - hop75[1]), hop75[2] - hop75[0],
                                        hop75[3] - hop75[1], lambda d, S_: d.rectangle([0, 0, 999, 999], fill=K.mau('header'))), states=[1])
        return f
    for ten_, f, goi, mong in (('đèn $940.0 trùng hộp mục Cài đặt (AP4)', den(), 'AP4', False),
                               ('đèn $940.0 kiểm gói AP3', den(), 'AP3', True),
                               ('đèn $941.0 (bit không khai)', den('$941.0'), 'AP4', True),
                               ('đèn $940.0 lệch hộp 2 px', den(lech=2), 'AP4', True)):
        r = _thu_gac('L47: %s' % ten_, f, goi=goi)
        che = [v for v in r['vi_pham_chuc_nang'] if 'PH-61' in str(v[0]) and v[1] == '2:75']
        kiem('L47 PH-61: %s %s' % (ten_, 'bị bắt' if mong else 'không tính che'), bool(che) == mong, che[:2])
    _thu_gac('L47: đồng hồ nối cuối cờ $940', lambda k: G3.noi_cuoi_macro(k, 'ClockMacro', G4G.MACRO_DH), goi='AP4', khong='', tho=True)
    _thu_gac('L47: đồng hồ nối cuối ghi $942', lambda k: G3.noi_cuoi_macro(k, 'ClockMacro', G4G.MACRO_DH + '$942 = 1\n'), goi='AP4',
             mong='MACRO chung sai luật', trong='$942', tho=True)


def don_vi_l48():
    """L48 (đợt H, gói AP4b): muc_cau_hinh — [History] / [LuaData] chỉ nhận ĐÚNG khối của bản thử T-B9 (sai một byte, kiểm gói
    AP4, khối ghép từ chỗ khác đều bị bắt); bỏ khoá B6 đúng 4 nút gốc (None, không phải coil khác); macro đồng hồ chỉ nối $942,
    $600…$618, $620…$626."""
    import ui_g3 as G3
    import ui_g4h as G4H
    muc, _ror = G4H.khoi_tb9()

    def khoi(ten, sua=None):
        def f(k):
            k.flush()
            a, b = G4H._khoi(k.ini, ten)
            blk = muc[ten] if sua is None else sua(muc[ten])
            k.ini = k.ini[:a] + blk + k.ini[b:]
        return f
    for ten, ma in (('History', 'History#1'), ('LuaData', 'LuaData#1')):
        _thu_gac('L48: [%s] = khối T-B9 (gói AP4b)' % ten, khoi(ten), goi='AP4b', khong='', tho=True)
        _thu_gac('L48: [%s] = khối T-B9 kiểm gói AP4' % ten, khoi(ten), goi='AP4', mong='mục cấu hình', trong=ma, tho=True)
    _thu_gac('L48: [History] chu kỳ 9001 ms (lệch 1 byte)', khoi('History', lambda b: b.replace(b'SampleCycle01=9000', b'SampleCycle01=9001')),
             goi='AP4b', mong='MỤC CẤU HÌNH khác khối', trong='History#1', tho=True)
    _thu_gac('L48: [LuaData] thêm một dòng Lua', khoi('LuaData', lambda b: b.replace(b'LuaPriority=0', b'LuaPriority=1')),
             goi='AP4b', mong='MỤC CẤU HÌNH khác khối', trong='LuaData#1', tho=True)
    _thu_gac('L48: 2:11 bỏ khoá B6 (gói AP4b)', lambda k: _dat_tho(k, '2', '11', 'InterLockVar', 'None'), goi='AP4b', khong='', tho=True)
    _thu_gac('L48: 2:11 khoá B6 -> B5 (không khai)', lambda k: _dat_tho(k, '2', '11', 'InterLockVar', '{Link2}1@B5'), goi='AP4b',
             mong='ĐỔI khoá bảo vệ ngoài danh sách', trong='B5', tho=True)
    _thu_gac('L48: 2:10 bỏ khoá (không thuộc KHOA-L48)', lambda k: _dat_tho(k, '2', '10', 'InterLockVar', 'None'), goi='AP4b',
             mong='ĐỔI khoá bảo vệ ngoài danh sách', tho=True)
    _thu_gac('L48: đồng hồ nối cuối $942 / $600… (gói AP4b)', lambda k: G3.noi_cuoi_macro(k, 'ClockMacro', G4H.MACRO_DH), goi='AP4b', khong='', tho=True)
    _thu_gac('L48: đồng hồ nối cuối ghi $619 (không khai)', lambda k: G3.noi_cuoi_macro(k, 'ClockMacro', G4H.MACRO_DH + '$619 = 1\n'),
             goi='AP4b', mong='MACRO chung sai luật', trong='$619', tho=True)


def don_vi():
    don_vi_kit()
    don_vi_gac()
    don_vi_l24()
    don_vi_l27()
    don_vi_l28()
    don_vi_l29()
    don_vi_l30()
    don_vi_l40()
    don_vi_l42()
    don_vi_l45()
    don_vi_l46()
    don_vi_l47()
    don_vi_l48()
    don_vi_kieu()
    return luu_kq('don-vi')


# ================================================================== 2. dựng bản thử
def chep(k, pid, to, x=0, y=0, props=None, tu='2'):
    return k.op('copy_element', sid=tu, index=k.idx(tu, pid), to_screen=to, x=x, y=y, props=props)['to']['index']


def den(k, to, dia_chi, chu0=('', ''), chu1=('', '')):
    """Đèn 2 trạng thái đọc dia_chi, chữ theo trạng thái — chỉ hiển thị (Kit28.them_den: bỏ ảnh ngọn lửa của mẫu 2:36)."""
    return k.them_den(to, dia_chi, chu0, chu1)


# nhãn ô lệnh: chỗ xuống dòng theo mockup 01 / 02 đã duyệt ở G1. 'Afterburner' (mockup: Arial Narrow một dòng) chỉ dựng được
# khi chữ tĩnh vẽ lúc chạy; với ảnh chữ phải tách 'After-' / 'burner' (ĐNTĐ-15)
DOCK = [('37', 'lua', 'Gas\r\ncommand', 'Lệnh gas'), ('39', 'nap-lieu', 'Charge', 'Nạp liệu'),
        ('42', 'mo-cua-trong', 'Drum\r\ndrop', 'Mở cửa\r\ntrống'), ('45', 'xa-khay', 'Tray\r\ndischarge', 'Mở cửa\r\nxả khay'),
        ('149', 'quat-lam-nguoi', 'Cooling\r\nfan', 'Quạt\r\nlàm nguội'), ('11', 'tay-dao', 'Mixer', 'Tay đảo'),
        ('2', 'buong-dot-khoi', {'chay': ('Afterburner', 'en'), 'anh': ('After-\r\nburner', False)}, 'Buồng\r\nđốt khói')]


def dung_ban(cach):
    L = K.L
    k = K.Kit28(chu_tinh=cach)
    if any(x in k.ini for x in (b'@B14', b'$995', b'$996', ME.encode())):
        raise SystemExit('địa chỉ thử B14/$994/$995/$996 đã dùng trong v26 — chọn địa chỉ khác')
    k.bat_muot_project()
    k.con_tro_do_thi('2', k.idx('2', 77), CHEP)              # CUR-01 trên đồ thị THẬT (bộ gác phải cho qua)
    for t, ten in ((T90, 'AP2-VAN-HANH'), (T91, 'AP2-MAN-PHU')):
        k.op('clone_screen', sid='23', new_id=t, name_en=ten, name_vi=ten)
        for j in reversed(range(k.n(t))):
            k.op('delete_element', sid=t, index=j)
        P.man_chinh(k, t)
    n90 = []
    khoa = {}                                                 # nPartsID -> (coil, mức, hiện biển cấm) phải thấy trong FILE đã lưu (CX-08)
    # ---- dải trạng thái + PV
    chip = den(k, T90, '{Link2}1@W40023')
    hb = den(k, T90, '$995')
    so_cb = k.them_so(T90, (0, 0, 40, 20), '$996', 'nut', 'on-header', 'c', so_nguyen=2, so_le=0)
    n90 += P.dai_trang_thai(k, T90, chip, hb, so_cb)
    n90 += P.the_pv(k, T90, L['bt'], chep(k, '22', T90), chep(k, '76', T90), 'ch-bt', 'BT °C', 'BT °C')
    n90 += P.the_pv(k, T90, L['et'], chep(k, '26', T90), chep(k, '68', T90), 'ch-et', 'ET °C', 'ET °C')
    # ---- bộ ± (gas khoá B13; gió, trống không khoá — R-MOD-06)
    tru, o, cong = chep(k, '127', T90), chep(k, '108', T90), chep(k, '126', T90)
    for x in (tru, cong):
        k.khoa(T90, x, '{Link2}1@B13')
        khoa[k.pid(T90, x)] = ('{Link2}1@B13', '0', '1')
    k.khoa(T90, o, '{Link2}1@B13', xem=0)                    # ô cài: khoá KHÔNG hiện biển cấm (mockup 02: biển cấm chỉ ở hai nút ±) — ĐNTĐ-17 mục 5
    khoa[k.pid(T90, o)] = ('{Link2}1@B13', '0', '0')
    n90 += P.bo_cong_tru(k, T90, 'gas', tru, o, cong, ('Gas', 'Gas'),
                         thuc=(k.them_so(T90, (0, 0, 40, 20), '{Link2}1@W40067', 'nhan', so_nguyen=3, so_le=0), '100', ('%', '%')),
                         nguon=(den(k, T90, '{Link2}1@W40015'), '{Link2}1@B13', None) + (() if cach == 'chay' else (den(k, T90, '{Link2}1@B13'),)),
                         khoa=True)
    n90 += P.bo_cong_tru(k, T90, 'gio', chep(k, '142', T90), chep(k, '137', T90), chep(k, '141', T90), ('Air', 'Gió'),
                         thuc=(k.them_so(T90, (0, 0, 40, 20), '{Link2}1@W40066', 'nhan', so_nguyen=3, so_le=0), '100', ('%', '%')))
    trong_thuc = chep(k, '19', T90)                          # 3c: tốc độ trống thực hiện SỐ NGUYÊN (DotNum 0, Gain 0.0098)
    k.op('set_prop', sid=T90, index=trong_thuc, props={'DotNum': 0, 'GainValue': '0.0098'})
    n90 += P.bo_cong_tru(k, T90, 'trong', chep(k, '134', T90), chep(k, '129', T90), chep(k, '133', T90), ('Drum', 'Trống'),
                         thuc=(trong_thuc, '88', ('rpm', 'rpm')) + ((False, 8) if cach == 'chay' else (True, 5)))
    # ---- nút chế độ (khoá B12) + START/STOP: nhãn là đèn đọc cùng địa chỉ với nút
    md = chep(k, '5', T90)
    k.khoa(T90, md, '{Link2}1@B12', xem=0)                   # ĐNTĐ-16 (B): ẩn biển cấm Delta, hiện icon khoá 24 px đọc cùng coil
    khoa[k.pid(T90, md)] = ('{Link2}1@B12', '0', '0')
    P.nut_che_do(k, T90, md, L['che-do'], den(k, T90, '{Link2}1@W40023', ('Manual', 'Rang thường'), ('Auto', 'Tự động')),
                 den(k, T90, ME, chu1=('Batch running', 'Đang có mẻ')), khoa_idx=den(k, T90, '{Link2}1@B12'))
    st_ = chep(k, '10', T90)
    khoa[k.pid(T90, st_)] = ('{Link2}1@B3', '0', '1')        # START giữ khoá chiều bật B3 của v26
    # bản thử: nút và đèn nhãn cùng đọc địa chỉ thử ME để chụp được trạng thái 'đang chạy' (trên máy thật: W40151 / trạng thái mẻ)
    k.dat_doc(T90, st_, ME)
    P.nut_start(k, T90, st_, L['start'], den(k, T90, ME, ('Start batch', 'Bắt đầu mẻ'), ('Stop program', 'Dừng chương trình')),
                den(k, T90, ME, chu1=('Gas will shut off', 'Gas sẽ tắt')))
    # ---- hàng mốc, tiến trình, đồ thị, con trỏ, chú giải
    n90.append(P.the(k, T90, L['hang-moc']))
    h = L['moc.ho-so']
    P.chu(k, T90, (h[0] + 8, h[1] + 3, h[2] - 8, h[1] + 23), 'Profile 05', 'Hồ sơ 05', 'nhan-dam', 'ink', 'l', mot_dong=True)
    P.o_so(k, T90, chep(k, '17', T90), (h[0] + 8, h[1] + 20, h[0] + 52, h[1] + 52), 'so-the', 'ink', 'r')
    P.chu(k, T90, (h[0] + 52, h[1] + 20, h[0] + 62, h[1] + 52), ':', ':', 'so-the', 'ink', 'c')
    P.o_so(k, T90, chep(k, '16', T90), (h[0] + 62, h[1] + 20, h[0] + 106, h[1] + 52), 'so-the', 'ink', 'l')
    P.o_moc(k, T90, L['moc.tp'], 'TP', 'TP', chep(k, '33', T90), chep(k, '51', T90), den(k, T90, '{Link2}1@W40094'))
    n90 += P.gieng_nguong(k, T90, chep(k, '64', T90), L['moc.de.gieng'])
    n90 += P.gieng_nguong(k, T90, chep(k, '66', T90), L['moc.fcs.gieng'])
    P.o_moc(k, T90, (L['moc.de.gieng'][2], 8, L['moc.de'][2], 78), 'DE °C', 'DE °C', None, chep(k, '88', T90), den(k, T90, '{Link2}1@W40095'))
    P.thanh_tien_trinh(k, T90, [den(k, T90, '{Link2}1@W40094'), den(k, T90, '{Link2}1@W40095'), den(k, T90, '{Link2}1@W40096')],
                       [(L['moc.nap'][0] + 1, L['moc.de'][2] - 1), (L['moc.fcs'][0] + 1, L['moc.fcs'][2] - 1), (L['moc.dev'][0] + 1, L['moc.xa'][2] - 1)])
    n90 += P.do_thi(k, T90, chep(k, '77', T90), L['do-thi'], CHEP)
    n90 += P.chu_giai(k, T90, 360, L['do-thi.dai-con-tro'][3] + 6, [('BT', 'BT', 'ch-bt', 3), ('ET', 'ET', 'ch-et', 3), ('RoR', 'RoR', 'ch-ror', 1),
                                                                     ('Gas %', 'Gas %', 'ch-gas', 1.5)])
    n90 += P.the_con_tro(k, T90, L['con-tro'], [k.them_so(T90, (0, 0, 40, 20), a, 'nhan-dam', so_nguyen=3, so_le=1 if a != '$961' else 0,
                                                           co_dau=(a == '$964'), he_so='0.1' if a == '$964' else None)
                                                 for a in ('$966', '$965', '$964', '$961')],
                         khe_toi_thieu=8 if cach == 'chay' else 6)
    # ---- thanh dưới
    canh_bao = chep(k, '87', T90, props={'GoToScreenID': 23})
    dock = []
    for pid, ic, en, vi in DOCK:
        en, hep = en[cach] if isinstance(en, dict) else (en, False)
        dock.append((chep(k, pid, T90), ic, en, vi, hep))
    n90 += P.thanh_duoi(k, T90, [(chep(k, '75', T90), 'cai-dat', 'Settings', 'Cài đặt'), (chep(k, '87', T90), 'ho-so', 'Profiles', 'Hồ sơ'),
                                 (canh_bao, 'canh-bao', 'Alarms', 'Cảnh báo')], dock, le_nhan=LE_NHAN[cach])
    k.lop(T90, n90)
    # ---- màn 91: thành phần màn phụ
    n91 = []
    P.hang_tieu_de(k, T91, chep(k, '87', T91, props={'GoToScreenID': 2}), 'Settings', 'Cài đặt', x1=L['cb.tab'][0][0] - 14)
    for i_, (en, vi) in enumerate((('Alarms', 'Cảnh báo'), ('Batch data', 'Số liệu mẻ'), ('Operations', 'Thao tác'))):
        P.o_tab(k, T91, chep(k, '87', T91), L['cb.tab'][i_], en, vi, i_ == 0)
    n91 += P.the_cai_dat(k, T91, (600, 92, 932, 246), chep(k, '64', T91), 'Charge door open (s)', 'Thời gian mở cửa nạp (s)', '10 … 100 s', '10 … 100 s')
    P.cong_tac(k, T91, chep(k, '5', T91), (850, 150, 914, 186))             # nằm trong thẻ trắng (mặt công tắc nền thẻ)
    P.pie_dem_nguoc(k, T91, (600, 260, 740, 400), '$940')
    P.nut_xac_nhan_canh_bao(k, T91, chep(k, '87', T91), (760, 260, 1016, 330))
    P.lop_mat_ket_noi(k, T91, (744, 344, 1016, 400), '{Link2}1@B14')
    n91 += P.hop_xac_nhan(k, T91, L['hop'], ('Delete profile 05?', 'Xoá hồ sơ 05?'), ('HOUSE-BLEND', 'HOUSE-BLEND'),
                          ('Roast data of this profile will be deleted. Cannot be undone.', 'Dữ liệu rang của hồ sơ này sẽ bị xoá. Không khôi phục được.'),
                          chep(k, '87', T91), chep(k, '87', T91), ('Delete profile', 'Xoá hồ sơ'))
    # 3c: tốc độ trống thực — bản gốc (DotNum 1, Gain 0.098) và số nguyên (DotNum 0, Gain 0.0098)
    n91.append(P.the(k, T91, (8, 430, 560, 590)))
    P.chu(k, T91, (20, 440, 280, 462), 'Original 1 decimal', 'Gốc 1 số lẻ', 'nhan', 'ink-2', 'l')
    P.chu(k, T91, (290, 440, 548, 462), 'Integer (DNTD-14)', 'Số nguyên (ĐNTĐ-14)', 'nhan', 'ink-2', 'l')
    a = chep(k, '19', T91)
    P.o_so(k, T91, a, (20, 470, 280, 520), 'so-the', 'ink', 'l')
    b = chep(k, '19', T91)
    k.op('set_prop', sid=T91, index=b, props={'DotNum': 0, 'GainValue': '0.0098'})
    P.o_so(k, T91, b, (290, 470, 548, 520), 'so-the', 'ink', 'l')
    k.lop(T91, n91)
    out, h = k.save(BAN[cach])
    json.dump({'ma': TEN[cach][9:], 'file': out, 'sha256_16': h, 'validate_ok': True,
               'ghi_chu': {'man': [T90, T91], 'chu_tinh': cach, 'khoa_lien_dong_man_90': khoa}},
              open('%s/%s.json' % (TN, TEN[cach]), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # ---- bản đối chứng không chữ: xoá mọi chuỗi của chữ tĩnh, đèn, nút trên hai màn thử rồi lưu thành file riêng
    n_xoa = 0
    for sid in (T90, T91):
        for i in range(k.n(sid)):
            e, sts = k.el(sid, i)
            if W.getk(e, 'Type') in ('1', '2', '10') and any(W.getstr(x, 'wTextLen0') or W.getstr(x, 'wTextLen1') for x in sts):
                if K.chu_tinh_anh(e):
                    # chữ tĩnh dạng ảnh: GIỮ chuỗi, cho chữ TRÙNG MÀU dải nền -> ảnh chữ vẫn được tạo và vẽ qua đúng đường vẽ của
                    # bản thật — bản đối chứng phải giống bản thật ở MỌI thứ trừ màu chữ. (PH-79, L30: câu cũ "ảnh chữ mượt + Twinkles
                    # làm HMIApp vẽ nhoè cả màn (PH-58)" đã rút lại — nhoè là chế độ vẽ X của HMIApp, chọn theo phiên: PH-59, PH-68)
                    k.op('set_state', sid=sid, index=i, props={'FontColor': K.hex_mau(W.getk(sts[0], 'FgColor') or 0)})
                else:
                    k.text(sid, i, en='', vi='')
                n_xoa += 1
    out0, h0 = k.save(BAN0[cach])
    json.dump({'ma': TEN0[cach][9:], 'file': out0, 'sha256_16': h0, 'validate_ok': True,
               'ghi_chu': {'man': [T90, T91], 'chu_tinh': cach, 'doi_chung_khong_chu_cua': TEN[cach], 'so_phan_tu_xoa_chu': n_xoa}},
              open('%s/%s.json' % (TN, TEN0[cach]), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return k, out, h, khoa, (out0, h0, n_xoa)


def dung():
    for cach in ('chay', 'anh'):
        k, out, h, khoa, (out0, h0, n_xoa) = dung_ban(cach)
        kiem('[%s] dựng bản thử + dpa_validate' % cach, True, '%s %s, %d thao tác' % (os.path.basename(out), h, len(k.log)))
        _h0, ini0 = W.decode(out0)                             # đọc lại từ FILE đối chứng đã lưu
        con_chu = ['%s:%s' % (sid, W.getk(e, 'nPartsID')) for sid in (T90, T91) for e, sts in W.elements_of(ini0, sid)
                   if W.getk(e, 'Type') in ('1', '2', '10') and any(W.getstr(st, 'wTextLen%d' % lg) for st in sts for lg in (0, 1))
                   and not (K.chu_tinh_anh(e) and all(W.getk(st, 'FontColor') == W.getk(st, 'FgColor') for st in sts))]
        r0 = G.chay(out, out0, goi=None, man_thu=(T90, T91))      # so bản đối chứng với CHÍNH bản thử: chỉ được khác chữ
        kiem('[%s] bản đối chứng không chữ %s %s: %d phần tử hết chữ nhìn thấy (chuỗi rỗng; ảnh chữ thì chữ trùng màu nền); so với bản thử KHÔNG khác một khoá chức năng nào'
             % (cach, os.path.basename(out0), h0, n_xoa), n_xoa > 0 and not con_chu and not r0['vi_pham_chuc_nang'] and not r0['doi_duoc_phep'],
             con_chu[:4] or r0['vi_pham_chuc_nang'][:3])
        r = G.chay(K.SRC, out, goi=None, man_thu=(T90, T91), kieu=(T90, T91), ra='%s/gac_ban-thu_%s.json' % (RA, cach))
        kiem('[%s] ui_guard2 phần chức năng: 0 vi phạm (CURSOR-PROOF-17)' % cach, not r['vi_pham_chuc_nang'], r['vi_pham_chuc_nang'][:3])
        kiem('[%s] ui_guard2 cho qua đúng CUR-01 + TXT-02' % cach, sorted(set(x[-1] for x in r['doi_duoc_phep'])) == ['CUR-01', 'TXT-02'],
             sorted(set(x[-1] for x in r['doi_duoc_phep'])))
        # CX-08: khoá liên động của từng thành phần, đọc lại từ FILE đã lưu (không tin trạng thái trong bộ nhớ của Kit)
        B = G.chup(out)[0]
        sai = []
        for pid, (coil, muc, xem) in khoa.items():
            v = B['el'][(T90, pid)]
            co = tuple(G._g(v, x) for x in ('InterLockLink', 'InterLockVar', 'InterLockLevel', 'InterLockViewMode'))
            if co != ('1', coil, muc, xem):
                sai.append((pid, co))
        kiem('[%s] %d thành phần có khoá: file đã lưu ghi đủ InterLockLink=1, coil, chiều khoá, chế độ biển cấm (CX-08)' % (cach, len(khoa)),
             len(khoa) == 5 and not sai, sai or sorted(set(x[0] for x in khoa.values())))
        # PH-60 trên bản thử thật: nhãn màn 90 thuộc từ điển (không miễn màn thử); tráo ẢNH MẶT nút tăng / giảm gas thì bị bắt
        nhan = json.load(open(G.DS_NHAN, encoding='utf-8'))
        sai_nhan = [v for v in G._luat_nhan(G.chup(K.SRC)[0], B, nhan).values() if v[1].startswith(T90 + ':')]
        kiem('[%s] PH-60 mọi nhãn nút / ô nhập của màn 90 thuộc chức năng của nó (v26 + nhan-chuc-nang.json)' % cach, not sai_nhan, sai_nhan[:3])
        h_, ini_ = W.decode(out)
        gas = {G._g(B['el'][x], 'SubType'): x for x in G._nhan(B) if x[0] == T90 and G._g(B['el'][x], 'WriteVar') == '$M36' and G._g(B['el'][x], 'Type') == '1'}
        for p_, anh_ in ((gas['8'][1], sorted(B['el'][gas['9']]['anh'])[0]), (gas['9'][1], sorted(B['el'][gas['8']]['anh'])[0])):
            n_ = [W.getk(bytes(e), 'nPartsID') for e, _s in W.elements_of(ini_, T90)].index(p_)
            a0, e0, bnd, i0, j0 = W.screen_range(ini_, T90)
            st = [x for x in range(i0 + 1, j0) if bnd[x][2] == 'Element'][n_] + 1
            ini_ = ini_[:bnd[st][0]] + W.setk(bytes(ini_[bnd[st][0]:bnd[st][1]]), 'Picture Name', anh_) + ini_[bnd[st][1]:]
        p_tra = '%s/_tra-anh_%s.dpa' % (RA, cach)
        open(p_tra, 'wb').write(W.encode(h_, ini_))
        r_ = G.chay(K.SRC, p_tra, goi=None, man_thu=(T90, T91))
        os.remove(p_tra)
        kiem('[%s] PH-60 tráo ảnh mặt nút tăng / giảm gas trên bản thử: bộ gác bắt' % cach, _co_vp(r_, 'ẢNH MẶT dùng cho cả'),
             [v[0] for v in r_['vi_pham_chuc_nang']][:3])
        # PH-67 (c): chữ nhãn ô lệnh trùng màu thẻ (nhãn vô hình) — chỉ đổi màu, không đổi khoá chức năng nào
        kv = K.Kit28(src=out, kiem_nguon=False, chu_tinh=cach)
        i_ = next(i for i in range(kv.n(T90)) if (W.getstr(kv.el(T90, i)[1][0], 'wTextLen0') or '') == 'Charge' and W.getk(kv.el(T90, i)[0], 'Type') == '10')
        pid_ = kv.pid(T90, i_)
        kv.op('set_state', sid=T90, index=i_, props={'FontColor': K.mau('card')})
        p_vh = '%s/_vo-hinh_%s.dpa' % (RA, cach)
        kv.save(p_vh)
        open(p_vh + '.v28.json', 'w', encoding='utf-8').write(open(out + '.v28.json', encoding='utf-8').read())   # sổ vai của bản thử (chỉ đổi màu)
        r_ph = G.chay(out, p_vh, man_thu=(T90, T91), phat_hanh=True)
        r_th = G.chay(out, p_vh, man_thu=(T90, T91))
        for f_ in (p_vh, p_vh + '.v28.json'):
            if os.path.exists(f_):
                os.remove(f_)
        bat_ = [v for v in r_ph['vi_pham_kieu'] if str(v[0]).startswith('TƯƠNG PHẢN') and v[1] == '%s:%s' % (T90, pid_)]
        kiem('[%s] PH-67 nhãn "Charge" trùng màu thẻ: --phat-hanh tự kiểm kiểu màn có đổi (%s) và bắt TƯƠNG PHẢN; không --phat-hanh thì không tự kiểm'
             % (cach, r_ph['kieu']), bool(bat_) and T90 in r_ph['kieu'] and not r_th['kieu'], (bat_[:1], r_ph['kieu'], r_th['kieu']))
        vk = r['vi_pham_kieu']
        if cach == 'chay':
            kiem('[chay] ui_guard2 phần kiểu màn 90/91: 0 vi phạm', not vk, vk[:6])
        else:
            # bản ảnh chữ: chữ thường rộng hơn mockup ~10 % nên một số nhãn sát lề — ghi nhận làm cái giá của cách 'anh' (ĐNTĐ-15)
            khac = [v for v in vk if not str(v[0]).startswith('LỀ CHỮ')]
            kiem('[anh] ui_guard2 phần kiểu: không có loại vi phạm nào ngoài LỀ CHỮ', not khac, khac[:6])
            json.dump(vk, open(RA + '/anh_le-chu-thieu.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
            print('    [anh] %d chỗ lề chữ < 8 px (ghi anh_le-chu-thieu.json): %s' % (len(vk), [(v[0], v[2]) for v in vk][:8]))
    return luu_kq('dung')


# ================================================================== 3. biên dịch + lint
VR = {'{Link2}1@W40061': [0, 4000], '{Link2}1@W40062': [0, 4000], '{Link2}1@W40063': [-500, 500], '{Link2}1@W40064': [-500, 500],
      '{Link2}1@W40068': [0, 99], '{Link2}1@W40069': [0, 59], '{Link2}1@W40086': [-1000, 1000], '$961': [0, 100], '$964': [-500, 500],
      '$965': [0, 4000], '$966': [0, 4000], '$996': [0, 99]}
MA_CHAC = ('X2', 'X5', 'X6', 'X7', 'X8')                    # mã lint không phụ thuộc mô hình vị trí chữ vẽ lúc chạy


def _khoa_loi(e):
    return (e.get('code'), json.dumps(e.get('chu') or e.get('text') or '', ensure_ascii=False))


def so_dong_do(cao, co):
    """Số dòng suy từ CHIỀU CAO mực: 1 dòng cỡ 16 cao tối đa ~23 px (dấu thanh chồng + nét dưới), 2 dòng tối thiểu 26 px
    (bước dòng 18 + thân chữ thường 8) -> ngưỡng tại 0,375 cỡ + bội của bước dòng."""
    return 1 + int(max(0.0, cao - 0.375 * co) // K.buoc_dong(co))


def muc_anh_chu(t_exact, ban, so_vai):
    """Bản 'anh': đo từng ẢNH CHỮ thật trong bản biên dịch. Mỗi chữ tĩnh dạng ảnh có chuỗi khác rỗng PHẢI có ảnh chữ với mực —
    thiếu là LỖI, không bỏ qua (CX-06); mực nằm trong hộp phần tử; SỐ DÒNG đo từ chiều cao mực phải BẰNG số dòng của chuỗi
    (số '\\r\\n' + 1) và bằng số dòng Kit ghi trong sổ vai. Trả (số ảnh đo được, số chuỗi phải có, lỗi)."""
    _, ini = W.decode(ban)
    loi, n, mong = [], 0, 0
    for sid in (T90, T91):
        els = list(W.elements_of(ini, sid))
        for lang in (0, 1):
            co_muc = {}
            for t in t_exact.dpa_exact_texts(int(sid), path=ban, lang=lang)['texts']:
                co_muc.setdefault(t['index'], t)
            for idx, (el, sts) in enumerate(els):
                if not K.chu_tinh_anh(el) or not sts:
                    continue
                chuoi = W.getstr(sts[0], 'wTextLen%d' % lang) or ''
                if not chuoi.strip():
                    continue
                mong += 1
                key = '%s:%s' % (sid, W.getk(el, 'nPartsID'))
                t = co_muc.get(idx)
                if t is None or not t.get('ink'):
                    loi.append(('THIẾU ảnh chữ hoặc ảnh chữ không có mực', key, lang, chuoi[:24]))
                    continue
                n += 1
                bx, ink = t['box'], t['ink']
                tran = (bx[0] - ink[0], bx[1] - ink[1], ink[2] - bx[0] - bx[2], ink[3] - bx[1] - bx[3])
                if max(tran) > 0:
                    loi.append(('mực tràn hộp', key, lang, chuoi[:24], tran))
                co = int(W.getk(sts[0], 'FontSize%d' % lang))
                dong = chuoi.count('\r\n') + 1
                ghi = (so_vai.get(key, {}).get('dong') or [dong, dong])[lang]
                do = so_dong_do(ink[3] - ink[1], co)
                if ghi != dong or do != dong:
                    loi.append(('số dòng: chuỗi %d · sổ vai %d · đo từ mực %d (cao %d px)' % (dong, ghi, do, ink[3] - ink[1]), key, lang, chuoi[:24]))
    return n, mong, loi


def bien_dich():
    sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
    import t_exact
    ok = {}
    for cach in ('chay', 'anh'):
        t0 = time.time()
        b = t_exact.dpa_build(BAN[cach])
        ok[cach] = bool(b.get('build')) and not b.get('sap_khi_dong') and not b.get('canh_bao_kho_anh')
        kiem('[%s] DIAScreen dịch bản thử (không lỗi, không sập, không cảnh báo kho ảnh)' % cach, ok[cach],
             '%s, %.0f s' % ({k_: b.get(k_) for k_ in ('build', 'cache', 'sap_khi_dong', 'canh_bao_kho_anh', 'loi')}, time.time() - t0))
        t0 = time.time()
        b = t_exact.dpa_build(BAN0[cach])
        ok[cach + '-0'] = bool(b.get('build')) and not b.get('sap_khi_dong') and not b.get('canh_bao_kho_anh')
        kiem('[%s] DIAScreen dịch bản đối chứng không chữ' % cach, ok[cach + '-0'],
             '%s, %.0f s' % ({k_: b.get(k_) for k_ in ('build', 'cache', 'sap_khi_dong', 'canh_bao_kho_anh', 'loi')}, time.time() - t0))
    if not all(ok.values()):
        return luu_kq('bien-dich')
    t_exact.dpa_build(K.SRC)
    tat_ca = {}
    for cach in ('chay', 'anh'):
        so_vai = json.load(open(BAN[cach] + '.v28.json', encoding='utf-8'))['so_vai']
        mat_nut = set(k_ for k_, v in so_vai.items() if v.get('mat') or v.get('mat_st'))
        _, ini = W.decode(BAN[cach])
        pid_cua = {sid: [W.getk(e, 'nPartsID') for e, _s in W.elements_of(ini, sid)] for sid in (T90, T91)}
        for lang in (0, 1):
            r = t_exact.dpa_exact_lint(path=BAN[cach], screens=[2, 90, 91], lang=lang, value_ranges=VR)
            moi = [e for e in r.get('loi') or [] if not e.get('co_the_loai_tru')]
            if cach == 'chay':
                r0 = t_exact.dpa_exact_lint(path=K.SRC, screens=[2], lang=lang, value_ranges=VR)
                goc2 = {_khoa_loi(e) for e in r0.get('loi') or [] if not e.get('co_the_loai_tru')}
                m2 = [e for e in moi if str(e.get('man', e.get('screen'))) == '2' and _khoa_loi(e) not in goc2]
                kiem('exact lint lang %d: màn 2 không thêm lỗi so với v26 (CURSOR-PROOF-18)' % lang, not m2, [json.dumps(e, ensure_ascii=False)[:140] for e in m2[:3]])
            m9 = [e for e in moi if str(e.get('man', e.get('screen'))) in (T90, T91)]

            def do_thiet_ke(e):
                # X10 'chữ đè nét icon' khi chữ và ảnh thuộc CÙNG một nút mặt ảnh của Kit: chữ nằm trên mặt nút là chủ ý
                if e.get('code', '').startswith('X10') and e.get('chu') is not None and e.get('chu') == e.get('anh_cua'):
                    sid = str(e.get('screen'))
                    return '%s:%s' % (sid, pid_cua[sid][e['chu']]) in mat_nut
                return False
            m9 = [e for e in m9 if not do_thiet_ke(e)]
            chac = [e for e in m9 if e.get('code', '')[:2] in MA_CHAC or (cach == 'anh' and e.get('code', '')[:2] in ('X1', 'X3', 'X4', 'X9'))]
            mo_hinh = [e for e in m9 if e not in chac]
            tat_ca['%s-%d' % (cach, lang)] = {'tom_tat': r.get('tom_tat'), 'chac': chac, 'theo_mo_hinh': mo_hinh}
            kiem('[%s] exact lint lang %d: màn thử 90/91 0 lỗi ở các mã đo chắc' % (cach, lang), not chac,
                 [json.dumps(e, ensure_ascii=False)[:150] for e in chac[:4]])
            if mo_hinh:
                print('    [%s] lang %d: %d mục lint theo MÔ HÌNH chữ vẽ lúc chạy (±2 px, kiểm bằng ảnh thật ở bước chay): %s' % (
                    cach, lang, len(mo_hinh), collections.Counter(e.get('code') for e in mo_hinh).most_common(5)))
        if cach == 'anh':
            n, mong, loi = muc_anh_chu(t_exact, BAN[cach], so_vai)
            kiem('[anh] %d/%d chuỗi chữ tĩnh (EN + VI) có ảnh chữ với mực, mực trong hộp, số dòng đo = số dòng Kit ngắt (PH-42, CX-06)' % (n, mong),
                 mong > 0 and n == mong and not loi, loi[:5])
    json.dump(tat_ca, open(RA + '/lint.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    return luu_kq('bien-dich')


# ================================================================== 4. chạy trên HMIApp
NGOAI_TOI_DA = 20                                            # điểm khác ngoài ô chữ cho phép giữa ảnh thật và ảnh đối chứng (đo lượt cuối: 0 ở cả 16 ảnh)
MUC_CAI = (255, 0, 255)                                      # màu mực CÀI trong phép tự kiểm: tím hồng, khác mọi màu của giao diện
DO_BIEN = (235, 45, 45)                                      # biển cấm của Delta: đỏ thuần (255, 0, 0) — r > 235, g < 45, b < 45 (đỏ thương hiệu #D32F2F không lọt)


def _ngan(a):
    """'{Link2}1@W40023' -> 'W40023' (tên ngắn của bộ mô phỏng)."""
    return re.sub(r'^\{Link\d+\}\d+@', '', a)


def chu_mong_doi(el, sts, lang, doc):
    """Chữ phần tử PHẢI đang hiện, tính từ bộ nhớ ĐỌC LẠI của HMIApp: trả (chuỗi, chỉ số State). Chuỗi '' = đang ẩn hoặc
    trạng thái không có chữ; None = không xác định (giá trị nằm ngoài số State). doc(địa chỉ đầy đủ) -> số.
    Luật đo ở AP2: VisibleCondition 0 -> hiện khi bit = 1, 1 -> hiện khi bit = 0; đèn 2.x và nút 1.5 hiện State = giá trị."""
    vv = W.getk(el, 'VisibleVar')
    if vv not in ('', 'None') and (doc(vv) != 0) != (W.getk(el, 'VisibleCondition') == '0'):
        return '', None
    tp, i = (W.getk(el, 'Type'), W.getk(el, 'SubType')), 0
    if tp[0] == '2' or tp == ('1', '5'):
        a = W.getk(el, 'ReadVar')
        if a in ('', 'None'):
            a = W.getk(el, 'WriteVar')
        if a not in ('', 'None'):
            i = doc(a)
        if not 0 <= i < len(sts):
            return None, None
    return (W.getstr(sts[i], 'wTextLen%d' % lang) or ''), i


def mat_na_muc(im, doi_chung, nguong=40):
    """Mặt nạ MỰC CHỮ = điểm của ảnh thật khác ảnh ĐỐI CHỨNG KHÔNG CHỮ quá 'nguong' ở một kênh màu. Ảnh đối chứng chụp từ bản
    dựng y hệt (cùng bố cục, mặt nút, icon, ô số, biển cấm) với cùng bộ nhớ, chỉ khác là mọi chuỗi chữ để rỗng — nên phần khác
    nhau chính là chữ: không cần đoán theo màu, không phải bỏ mép hay bỏ góc khung (CX-05)."""
    from PIL import ImageChops
    r, g, b = ImageChops.difference(im, doi_chung).split()
    return ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v > nguong else 0)


def ngoai_o_chu(im, doi_chung, ban, sid, noi=3):
    """Số điểm ảnh thật khác ảnh đối chứng ở NGOÀI mọi ô chữ (hộp của phần tử có chữ, nới 'noi' px). Phải ≈ 0: hai bản chỉ khác
    chữ. Khác nhiều nghĩa là hai bản không được vẽ cùng một cách (vd hai phiên khác chế độ vẽ S / X — PH-59, PH-68) — khi đó phép đo mực
    không dùng được."""
    from PIL import ImageDraw
    _, ini = W.decode(ban)
    mn = mat_na_muc(im, doi_chung).copy()
    ve = ImageDraw.Draw(mn)
    for el, sts in W.elements_of(ini, sid):
        if W.getk(el, 'Type') in ('1', '2', '10') and any(W.getstr(s, 'wTextLen0') or W.getstr(s, 'wTextLen1') for s in sts):
            h = K.hop_cua(el)
            ve.rectangle([h[0] - noi, h[1] - noi, h[2] + noi - 1, h[3] + noi - 1], fill=0)
    return mn.histogram()[255]


def _hop_muc(mn, cua_so):
    """Hộp mực (x0, y0, x1, y1) trong cửa sổ + số điểm mực; hộp = None khi dưới 4 điểm."""
    x0, y0, x1, y1 = max(cua_so[0], 0), max(cua_so[1], 0), min(cua_so[2], mn.size[0]), min(cua_so[3], mn.size[1])
    if x1 <= x0 or y1 <= y0:
        return None, 0
    c = mn.crop((x0, y0, x1, y1))
    n = c.histogram()[255]
    bb = c.getbbox()
    if n < 4 or not bb:
        return None, n
    return (x0 + bb[0], y0 + bb[1], x0 + bb[2], y0 + bb[3]), n


def do_le(im, doi_chung, ban, sid, lang, doc, chi=None):
    """3b — ĐO CHỮ THẬT trên ảnh HMIApp. Với mỗi phần tử có chữ (chữ tĩnh, đèn, nút) của màn sid:
      · tính chữ PHẢI hiện từ bộ nhớ đọc lại (chu_mong_doi; phần tử bị mặt đặc phía trên che thì coi là không hiện);
      · mực chữ = mặt nạ khác ảnh đối chứng không chữ (mat_na_muc);
      · 'muc' (có chữ không, bề rộng, số dòng) đo trong HỘP của chính phần tử; 'le' đo trên mực của hộp nới 2 px (chữ căn phải
        của Delta chạm mép hộp), tính tới KHUNG CHỨA (thẻ, giếng, mặt nút; phần tử tự sơn mặt thì khung là chính nó).
    Trả dict cho MỌI phần tử có chữ — kể cả phần tử không đo thấy mực (muc = None): bên kiểm quyết định đó là lỗi. chi: chỉ đo
    các khoá này."""
    _, ini = W.decode(ban)
    so_vai = json.load(open(ban + '.v28.json', encoding='utf-8'))['so_vai']
    items = [(bytes(e), [bytes(x) for x in sts]) for e, sts in W.elements_of(ini, sid)]
    nen_m = K.nen_man_cua(ini, sid)
    mat_anh = {k_.split(':')[1]: K.mau(v['mat']) for k_, v in so_vai.items() if k_.split(':')[0] == str(sid) and v.get('mat')}
    mn = mat_na_muc(im, doi_chung)
    thong = []
    for idx, (el, sts) in enumerate(items):
        if W.getk(el, 'Type') not in ('1', '2', '10') or not any(W.getstr(s, 'wTextLen%d' % lang) for s in sts):
            continue
        key = '%s:%s' % (sid, W.getk(el, 'nPartsID'))
        chu_, st_i = chu_mong_doi(el, sts, lang, doc)
        thong.append([idx, key, chu_, st_i])
    # che khuất: phần tử nằm TRÊN (sau trong danh sách), đang hiện, có mặt đặc (chữ tĩnh mặt đặc / đèn mặt ảnh che nguồn) phủ ≥ 80 % hộp
    che = [(i_, K.hop_cua(items[i_][0])) for i_, key, chu_, _s in thong if chu_ and so_vai.get(key, {}).get('vai') == 'nguon-tu-dong']
    ra = []
    for idx, key, chu_, st_i in thong:
        if chi is not None and key not in chi:
            continue
        el, sts = items[idx]
        sv = so_vai.get(key, {})
        hop = K.hop_cua(el)
        for j, hj in che:
            gx, gy = min(hop[2], hj[2]) - max(hop[0], hj[0]), min(hop[3], hj[3]) - max(hop[1], hj[1])
            if j > idx and gx > 0 and gy > 0 and gx * gy >= 0.8 * (hop[2] - hop[0]) * (hop[3] - hop[1]):
                chu_ = ''
        _nen, _ly, khung = K.nen_duoi_ds(items, idx, nen_m, mat_anh)
        tu_mat = bool(sv.get('mat') or sv.get('mat_st') or sv.get('vai') == 'mat-ket-noi')
        fr = hop if tu_mat else khung
        d = {'key': key, 'chu': chu_, 'vai': sv.get('vai'), 'tu_mat': tu_mat, 'hop': list(hop), 'fr': list(fr), 'state': st_i,
             'muc': None, 'le': None, 'dong': None, 'dong_mong': None, 'rong': None, 'rong_mong': None, 'day': None, 'mau_chu': None}
        if chu_:
            st = sts[st_i or 0]
            co = int(float(W.getk(st, 'FontSize%d' % lang) or 16))
            dam = W.getk(st, 'FontBold') == '1'
            hep = 'Narrow' in (W.getk(st, 'FontName%d' % lang) or '')
            d['mau_chu'] = K.hex_mau(W.getk(st, 'FontColor') or 0)
            d['dong_mong'] = chu_.count('\r\n') + 1
            d['rong_mong'] = max(K.LY.rong(x, co, dam, 1 if hep else 0) for x in chu_.split('\r\n'))
            m, _n = _hop_muc(mn, hop)
            if m:
                v = hop if tu_mat else (max(hop[0] - 2, fr[0]), max(hop[1] - 2, fr[1]), min(hop[2] + 2, fr[2]), min(hop[3] + 2, fr[3]))
                ml = _hop_muc(mn, v)[0] or m
                d['muc'] = list(m)
                d['le'] = [ml[0] - fr[0], fr[2] - ml[2], ml[1] - fr[1], fr[3] - ml[3]]
                d['dong'] = so_dong_do(m[3] - m[1], co)
                d['rong'] = m[2] - m[0]
                d['day'] = round(_n / float((m[2] - m[0]) * (m[3] - m[1])), 2)
        ra.append(d)
    return ra


def xet_le(ds, mien=(), le_doc=2):
    """Phân loại kết quả đo: thieu (chữ PHẢI hiện mà không có mực) · sai_dong (số dòng đo ≠ số dòng của chuỗi: Delta tự ngắt) ·
    la (bề rộng mực < 0,5 hoặc > 1,25 lần bề rộng tính bằng PIL, hoặc mực đặc kín > 85 % hộp mực: không phải chuỗi mong đợi) ·
    le (lề mực tới khung: ngang < 8
    hoặc dọc < 2 — mực thật gồm nét dưới đường chân và dấu thanh, tương đương luật 4 px trên thân chữ của bộ gác).
    mien = [(vai, lề ngang tối thiểu)]: ngoại lệ đã duyệt. le_doc: lề dọc tối thiểu — 2; ảnh chế độ vẽ X của HMIApp lệch nửa điểm theo
    chiều dọc nên mép chữ loang thêm một hàng: dùng 1 (PH-59). Lề ngang không đổi (nét dọc không lệch)."""
    kq = {'mong': [d for d in ds if d['chu']], 'khong_ro': [d for d in ds if d['chu'] is None], 'thieu': [], 'sai_dong': [], 'la': [], 'le': []}
    for d in kq['mong']:
        if not d['muc']:
            kq['thieu'].append(d)
            continue
        if d['dong'] != d['dong_mong']:
            kq['sai_dong'].append(d)
        dac = d['day'] > 0.85 and d['rong'] * (d['muc'][3] - d['muc'][1]) >= 150
        if (d['rong_mong'] >= 24 and not 0.5 <= d['rong'] / float(d['rong_mong']) <= 1.25) or dac:
            kq['la'].append(d)
        l, r, t, b = d['le']
        san = min([8] + [m for v_, m in mien if v_ == d['vai']])
        if min(l, r) < san or min(t, b) < le_doc:
            kq['le'].append(d)
    return kq


def _tom(ds, n=5):
    return [(d['key'], (d['chu'] or '')[:18].replace('\r\n', '/'), d['le'], d['dong'], d['rong']) for d in ds[:n]]


def kiem_le(ten, ds, bat_buoc_le=True, mien=(), le_doc=2):
    """Hai mục kiểm cho một ảnh: (1) mọi chữ PHẢI hiện đều đo được mực, đúng số dòng, bề rộng hợp lý — ảnh không chữ hay thiếu
    chữ là KHÔNG ĐẠT (CX-05, CX-06); (2) lề mực tới khung (bản 'anh': chỉ ghi nhận, là cái giá nêu ở ĐNTĐ-15)."""
    kq = xet_le(ds, mien, le_doc)
    hong = kq['thieu'] + kq['sai_dong'] + kq['la']
    kiem('%s: %d chữ phải hiện đều có mực, đúng số dòng, bề rộng hợp lý (%d không xác định trạng thái)' % (ten, len(kq['mong']), len(kq['khong_ro'])),
         len(kq['mong']) > 0 and not hong,
         {'thiếu': _tom(kq['thieu']), 'sai dòng': _tom(kq['sai_dong']), 'bề rộng lạ': _tom(kq['la'])} if hong else '')
    if bat_buoc_le:
        kiem('%s: lề mực tới khung — ngang ≥ 8, dọc ≥ %d%s (3b)' % (ten, le_doc, ' — ảnh chế độ X: dung sai nửa điểm, PH-59' if le_doc < 2 else ''),
             not kq['le'], _tom(kq['le'], 6))
    else:
        print('    %s: %d chỗ lề thiếu (cái giá của cách ảnh chữ): %s' % (ten, len(kq['le']), _tom(kq['le'], 8)))
    return kq


def do_bien_cam(im, ban, sid, doc, ds):
    """Biển cấm của Delta (38 × 38, đỏ thuần, giữa phần tử) trên ảnh thật: với mỗi phần tử có khoá liên động của màn, tính từ
    bộ nhớ đọc lại xem ĐANG khoá không, rồi tìm hộp điểm đỏ trong phần tử. Trả [{key, coil, khoa, xem, bien (hộp | None),
    dung (đúng mong đợi), chu: [(khoá chữ, chuỗi, khe ngang, khe dọc)]}] — khe âm ở cả hai chiều = chữ chạm biển cấm (ĐNTĐ-16)."""
    _, ini = W.decode(ban)
    px = im.load()
    ra = []
    for el, sts in W.elements_of(ini, sid):
        coil = W.getk(el, 'InterLockVar')
        if coil in ('', 'None') or W.getk(el, 'InterLockLink') != '1':
            continue
        hop = K.hop_cua(el)
        dang_khoa = (doc(coil) != 0) == (W.getk(el, 'InterLockLevel') == '0')
        xem = W.getk(el, 'InterLockViewMode') == '1'
        do = [(x, y) for y in range(hop[1], hop[3]) for x in range(hop[0], hop[2])
              if px[x, y][0] > DO_BIEN[0] and px[x, y][1] < DO_BIEN[1] and px[x, y][2] < DO_BIEN[2]]
        bien = None
        if len(do) >= 40:
            xs, ys = [p[0] for p in do], [p[1] for p in do]
            bien = [min(xs), min(ys), max(xs) + 1, max(ys) + 1]
        mong = dang_khoa and xem
        cx, cy = (hop[0] + hop[2]) / 2.0, (hop[1] + hop[3]) / 2.0
        dung = (bien is None) if not mong else (bien is not None and abs(bien[2] - bien[0] - K.BIEN_CAM) <= 2 and abs(bien[3] - bien[1] - K.BIEN_CAM) <= 2
                                                and abs((bien[0] + bien[2]) / 2.0 - cx) <= 2 and abs((bien[1] + bien[3]) / 2.0 - cy) <= 2)
        chu_ = []
        if bien:
            for d in ds:
                m = d['muc']
                if m and m[0] < hop[2] and m[2] > hop[0] and m[1] < hop[3] and m[3] > hop[1]:
                    chu_.append((d['key'], (d['chu'] or '')[:20], max(m[0] - bien[2], bien[0] - m[2]), max(m[1] - bien[3], bien[1] - m[3])))
        ra.append({'key': '%s:%s' % (sid, W.getk(el, 'nPartsID')), 'coil': _ngan(coil), 'khoa': dang_khoa, 'xem': xem, 'bien': bien, 'dung': dung, 'chu': chu_})
    return ra


def che_do(anh):
    """Chế độ vẽ của MỘT ảnh màn 90 của HMIApp (PH-59): 'S', 'X' hoặc '?' — dò nét ngang 1 px của khung đồ thị
    (thu-nghiem/AP2/che_do_ve.py)."""
    if TN + '/AP2' not in sys.path:
        sys.path.insert(0, TN + '/AP2')
    import che_do_ve
    return che_do_ve.che_do(anh)[0]


def che_do_phien(ds_anh):
    """Chế độ của cả một phiên HMIApp = chế độ chung của các ảnh màn 90 của phiên; lẫn lộn hoặc không xác định -> '?'."""
    cs = {che_do(im) for im in ds_anh}
    return cs.pop() if len(cs) == 1 else '?'


def tu_kiem_do(cach='chay'):
    """CX-05 — bộ ĐO phải báo đúng các lỗi CÀI SẴN trên ảnh thật đã chụp (không cần HMIApp): ảnh không chữ; ảnh trắng; xoá một
    chữ; mực cách mép khung 1 / 2 / 4 / 7 px (lỗi) và 8 px (đạt) trên phần tử tự sơn mặt, trên chip 90:1 (ca của Codex) và trên
    nhãn nằm trong ô khác; vạch ngang giữa hộp và nét sát mép khung."""
    from PIL import Image, ImageDraw
    ban = BAN[cach]
    bo = ((T90, 'man90_a', '0_man90_a'), (T91, 'man91', '0_man91'))
    for sid, ten, ten0 in bo:
        if not all(os.path.exists('%s/%s_%s' % (RA, cach, x)) for x in (ten + '.png', ten + '.bo-nho.json', ten0 + '.png')):
            kiem('tự kiểm bộ đo: có ảnh thật + ảnh đối chứng + bộ nhớ đã chụp (%s)' % ten, False, 'chạy phần chay trước')
            return False
    anh, ref, bn, goc = {}, {}, {}, {}
    for sid, ten, ten0 in bo:
        anh[sid] = Image.open('%s/%s_%s.png' % (RA, cach, ten)).convert('RGB')
        ref[sid] = Image.open('%s/%s_%s.png' % (RA, cach, ten0)).convert('RGB')
        snap = json.load(open('%s/%s_%s.bo-nho.json' % (RA, cach, ten), encoding='utf-8'))
        bn[sid] = (lambda a, s=snap: s[a])
        goc[sid] = do_le(anh[sid], ref[sid], ban, sid, 0, bn[sid])
    do = lambda sid, im, chi=None: do_le(im, ref[sid], ban, sid, 0, bn[sid], chi)
    # 0. bộ xếp chế độ vẽ (PH-59): hai ảnh mẫu đã biết. Ảnh "nhoè" của thí nghiệm PH-58 thực ra chỉ là ảnh chế độ X (PH-68).
    mau = ((RA + '/ph58_khong-anh-chu.png', 'S'), (RA + '/ph58b_anh-chu-va-twinkles.png', 'X'))
    co_mau = all(os.path.exists(p_) for p_, _m in mau)
    ra_ = [(os.path.basename(p_), che_do(Image.open(p_)), m_) for p_, m_ in mau] if co_mau else 'thiếu ảnh mẫu'
    kiem('tự kiểm bộ đo — bộ xếp chế độ vẽ nhận đúng ảnh mẫu chế độ S và chế độ X (PH-59, PH-68)', co_mau and all(c == m_ for _p, c, m_ in ra_), ra_)
    if co_mau:
        tron = che_do_phien([Image.open(mau[0][0]), Image.open(mau[1][0])])
        kiem('tự kiểm bộ đo — một "phiên" lẫn ảnh S và X bị xếp là không xác định (?)', tron == '?', tron)
    kiem('tự kiểm bộ đo — ảnh thật và ảnh đối chứng màn 90 đang dùng cùng chế độ vẽ', che_do(anh[T90]) == che_do(ref[T90]) != '?',
         (che_do(anh[T90]), che_do(ref[T90])))
    n_ng = ngoai_o_chu(anh[T90], ref[T90], ban, T90)
    kiem('tự kiểm bộ đo — ảnh thật màn 90: %d điểm khác ngoài ô chữ (≤ %d)' % (n_ng, NGOAI_TOI_DA), n_ng <= NGOAI_TOI_DA)
    # 1. ảnh KHÔNG CHỮ (chính ảnh đối chứng) và ảnh TRẮNG: không chữ nào được coi là đạt
    for sid in (T90, T91):
        r = xet_le(do(sid, ref[sid]))
        kiem('tự kiểm bộ đo — ảnh KHÔNG CHỮ màn %s: %d/%d chữ phải hiện bị báo THIẾU' % (sid, len(r['thieu']), len(r['mong'])),
             len(r['mong']) > 0 and len(r['thieu']) == len(r['mong']))
        r = xet_le(do(sid, Image.new('RGB', anh[sid].size, (255, 255, 255))))
        hong = set(d['key'] for d in r['thieu'] + r['la'] + r['le'] + r['sai_dong'])
        # ảnh trắng: chữ nằm trên thẻ trắng -> THIẾU; chữ nằm cạnh vật tối (công tắc) có thể 'thấy mực' của vật đó -> đòi ≥ 80 %
        kiem('tự kiểm bộ đo — ảnh TRẮNG màn %s: %d/%d chữ phải hiện bị báo lỗi (thiếu, bề rộng lạ hoặc lề) — cả ảnh KHÔNG ĐẠT' % (sid, len(hong), len(r['mong'])),
             len(r['mong']) > 0 and len(hong) >= 0.8 * len(r['mong']))
    # 2. xoá chữ của MỘT phần tử (dán lại đúng vùng đó của ảnh đối chứng): chỉ phần tử đó bị báo thiếu
    co = [d for d in goc[T90] if d['chu'] and d['muc'] and not d['tu_mat']]
    d0 = co[len(co) // 2]
    im2 = anh[T90].copy()
    im2.paste(ref[T90].crop(tuple(d0['hop'])), tuple(d0['hop'][:2]))
    r = xet_le(do(T90, im2))
    kiem('tự kiểm bộ đo — xoá chữ của %s (%r): chỉ phần tử đó bị báo THIẾU' % (d0['key'], d0['chu'][:14]), [d['key'] for d in r['thieu']] == [d0['key']],
         [d['key'] for d in r['thieu']])
    # 3. cài một khối mực 4 × 6 px cách mép TRÁI của khung d px
    ung_vien = {'tự sơn mặt (màn 91)': (T91, [d for d in goc[T91] if d['chu'] and d['muc'] and d['tu_mat'] and d['le'][0] >= 14]),
                'chip chế độ 90:1 (ca của Codex)': (T90, [d for d in goc[T90] if d['chu'] and d['muc'] and d['vai'] == 'chip-che-do' and d['le'][0] >= 14]),
                'nhãn trong ô lệnh (màn 90)': (T90, [d for d in goc[T90] if d['chu'] and d['muc'] and d['vai'] == 'nhan-o-lenh' and d['le'][0] >= 12])}
    for loai, (sid, ds) in ung_vien.items():
        if not ds:
            kiem('tự kiểm bộ đo — có phần tử %s để cài mực' % loai, False)
            continue
        d0 = ds[0]
        fr, cy = d0['fr'], (d0['hop'][1] + d0['hop'][3]) // 2
        nho_nhat = 1 if d0['tu_mat'] else max(d0['hop'][0] - 2 - fr[0], 1)   # nhãn trong ô khác: cửa sổ đo bắt đầu cách mép khung 2 px
        for cach_mep in sorted(set((nho_nhat, 4, 7, 8))):
            im2 = anh[sid].copy()
            ImageDraw.Draw(im2).rectangle([fr[0] + cach_mep, cy - 3, fr[0] + cach_mep + 3, cy + 2], fill=MUC_CAI)
            d1 = do(sid, im2, {d0['key']})[0]
            loi_le = bool(xet_le([d1])['le'])
            kiem('tự kiểm bộ đo — %s %s: mực cách mép khung %d px -> đo %s px, %s' % (loai, d0['key'], cach_mep, d1['le'] and d1['le'][0], 'BÁO LỖI lề' if loi_le else 'đạt'),
                 d1['le'] is not None and d1['le'][0] == cach_mep and loi_le == (cach_mep < 8), d1['le'])
    # 4. vạch ngang màu chữ dài suốt hộp, ở GIỮA hộp: phải được tính là mực (bản cũ loại mọi dòng ≥ 85 % là 'nét viền')
    sid, ds = ung_vien['nhãn trong ô lệnh (màn 90)']
    if ds:
        d0 = ds[0]
        fr, cy = d0['fr'], (d0['hop'][1] + d0['hop'][3]) // 2
        im2 = anh[sid].copy()
        ImageDraw.Draw(im2).rectangle([fr[0], cy, fr[2] - 1, cy], fill=MUC_CAI)
        d1 = do(sid, im2, {d0['key']})[0]
        kiem('tự kiểm bộ đo — vạch ngang giữa hộp %s suốt bề ngang ô: vẫn tính là mực, lề trái đo %s px, báo lỗi' % (d0['key'], d1['le'] and d1['le'][0]),
             d1['le'] is not None and d1['le'][0] <= 2 and bool(xet_le([d1])['le']), d1['le'])
    sid, ds = ung_vien['tự sơn mặt (màn 91)']
    if ds:                                                    # phần tử tự sơn mặt: cửa sổ đo là cả mặt, không bỏ mép
        d0 = ds[0]
        fr = d0['fr']
        im2 = anh[sid].copy()
        ImageDraw.Draw(im2).rectangle([fr[0] + 12, fr[1] + 1, fr[2] - 13, fr[1] + 1], fill=MUC_CAI)
        d1 = do(sid, im2, {d0['key']})[0]
        kiem('tự kiểm bộ đo — nét ngang màu chữ cách mép TRÊN khung 1 px của %s: đo lề trên %s px, báo lỗi' % (d0['key'], d1['le'] and d1['le'][2]),
             d1['le'] is not None and d1['le'][2] == 1 and bool(xet_le([d1])['le']), d1['le'])
        im2 = anh[sid].copy()
        cy = (fr[1] + fr[3]) // 2
        ImageDraw.Draw(im2).rectangle([fr[0] + 1, cy - 10, fr[0] + 1, cy + 10], fill=MUC_CAI)
        d1 = do(sid, im2, {d0['key']})[0]
        kiem('tự kiểm bộ đo — nét dọc NGẮN màu chữ cách mép khung 1 px của %s (bản cũ bỏ 6 px mép nên không thấy): đo lề trái %s px, báo lỗi'
             % (d0['key'], d1['le'] and d1['le'][0]), d1['le'] is not None and d1['le'][0] == 1 and bool(xet_le([d1])['le']), d1['le'])
    return True


def chay():
    sys.path.insert(0, TN)
    import chay_T as C
    C.STATE = 'v28-thi-cong'
    L = K.L
    tam = lambda h: ((h[0] + h[2]) // 2, (h[1] + h[3]) // 2)
    # Ba trạng thái XÁC ĐỊNH của màn 90. Macro nền của v26 (đứng ở màn ≠ 2) tính B3 = (W40008 ≠ 0) khi W40119 = 1 và KHÔNG đụng
    # W40001 / W40151 -> đặt W40119 = 1 ở cả ba; mỗi lần chụp đều đọc lại B3, W40001, W40151, W40023, B12, B13 (CX-06).
    A = (('W40061', 1662), ('W40062', 2284), ('W40063', -35), ('W40064', 35), ('W40068', 5), ('W40069', 12), ('W40065', 75), ('W40066', 60),
         ('W40067', 53), ('W40085', 4950), ('W40119', 1), ('W40008', 0), ('W40016', 0), ('W40001', 0), ('W40023', 0), ('W40015', 0), ('W40151', 0),
         ('W40057', 0), ('W40007', 0), ('W40012', 0), ('W40094', 0), ('W40095', 0),
         ('$M36', 55), ('$M34', 75), ('$M35', 60), ('$M20', 160), ('$M21', 196), ('$995', 0), ('$996', 0), (ME, 0),
         ('$966', 1746), ('$965', 2309), ('$964', -97), ('$961', 55),
         ('B10', 1), ('B11', 0), ('B3', 0), ('B12', 0), ('B13', 0), ('B14', 0))
    B = (('W40023', 1), ('W40015', 2), ('W40007', 1), ('W40012', 1), ('W40094', 1), ('W40095', 1), ('$995', 1), ('$996', 2),
         (ME, 1), ('B12', 1), ('B13', 1))
    MONG = {'a': {'B3': 0, 'W40001': 0, 'W40151': 0, 'W40023': 0, 'B12': 0, 'B13': 0, 'W40119': 1},
            'b': {'B3': 0, 'W40001': 0, 'W40151': 0, 'W40023': 1, 'B12': 1, 'B13': 1, 'W40119': 1},
            'c': {'B3': 1, 'W40001': 0, 'W40151': 0, 'W40023': 1, 'B12': 1, 'B13': 1, 'W40119': 1}}

    def dat(tt):
        """Đưa màn 90 về trạng thái a / b / c rồi chờ macro nền chạy."""
        if tt == 'a':
            for a, v in A:
                if a != 'W40057':
                    C.ghi(a, v)
        elif tt == 'b':
            for a, v in B:
                C.ghi(a, v)
            C.ghi('W40008', 0)
        else:
            C.ghi('W40008', 1)                                 # cửa xả mở -> macro nền đặt B3 = 1: START bị khoá chiều bật
        time.sleep(1.8)

    def dat_91():
        C.man(91, 2.0)
        C.ghi('B14', 1)
        C.ghi('$940', 35)
        time.sleep(1.5)
    def doi_chung(cach, pre):
        """Một phiên của bản ĐỐI CHỨNG không chữ, cùng dãy thao tác -> 4 ảnh nền (trạng thái a / b / c, màn 91) + bộ nhớ trạng thái c."""
        ref_ = {}
        C.bat(TEN0[cach])
        try:
            C.man(90, 2.0)
            C.ghi('W40057', 0)
            for tt in ('a', 'b', 'c'):
                dat(tt)
                ref_[tt] = C.chup(RA, pre + '0_man90_' + tt).convert('RGB')
            thuc_ = {a: C.doc(a)[0] for a in MONG['c']}
            dat_91()
            ref_['91'] = C.chup(RA, pre + '0_man91').convert('RGB')
        finally:
            C.tat()
        return ref_, thuc_
    tong_bien, che_do_kq = {}, {}
    for cach in ('chay', 'anh'):
        ban, pre = BAN[cach], cach + '_'
        # ---- lượt 1: bản ĐỐI CHỨNG không chữ
        ref, thuc = doi_chung(cach, pre)
        kiem('[%s] bản đối chứng không chữ: chụp đủ 4 ảnh nền; trạng thái c đúng như đặt' % cach, len(ref) == 4 and thuc == MONG['c'], thuc)
        cd_ref = che_do_phien([ref[t_] for t_ in ('a', 'b', 'c')])
        # ---- lượt 2: bản thật — CHỤP và đọc ngay bộ nhớ phép đo cần; ĐO sau, khi đã có phiên đối chứng cùng chế độ vẽ (PH-59)
        C.bat(TEN[cach])
        anh, nho_cua = {}, {}

        def chup(ten, sid, lang, tt=None):
            """Đọc lại trạng thái, chụp, đọc NGAY bộ nhớ mà phép đo cần (bộ nhớ chưa đổi), lưu bộ nhớ cạnh ảnh."""
            if tt:
                thuc_ = {a: C.doc(a)[0] for a in MONG[tt]}
                kiem('[%s] %s: trạng thái trước khi chụp đúng như đặt (B3, W40001, W40151, W40023, B12, B13, W40119)' % (cach, ten), thuc_ == MONG[tt], thuc_)
            nho = {}

            def doc(a):
                if a not in nho:
                    nho[a] = C.doc(_ngan(a))[0]
                return nho[a]
            anh[ten] = C.chup(RA, pre + ten).convert('RGB')
            do_le(anh[ten], ref[tt or '91'], ban, sid, lang, doc)           # chỉ để đọc đủ bộ nhớ lúc chụp; đo thật ở dưới
            if sid == T90:
                do_bien_cam(anh[ten], ban, sid, doc, [])
            nho_cua[ten] = (sid, lang, tt, nho)
            json.dump(nho, open('%s/%s%s.bo-nho.json' % (RA, pre, ten), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

        def cho_doi(ten_cu, toi_da=8):
            """Đổi ngôn ngữ cần 1–5 s: chờ tới khi ảnh khác ảnh cũ."""
            for _ in range(toi_da):
                time.sleep(1.0)
                if C.chup(RA, pre + '_tam').convert('RGB').tobytes() != anh[ten_cu].tobytes():
                    break
            time.sleep(1.0)
        try:
            # ---- tiếng Anh: 90 a / b / c, 91
            C.man(90, 2.0)
            C.ghi('W40057', 0)
            for tt in ('a', 'b', 'c'):
                dat(tt)
                chup('man90_' + tt, T90, 0, tt)
            dat_91()
            chup('man91', T91, 0)
            if cach == 'chay':
                C.phong(anh['man91'], (8, 430, 560, 590), 2, RA + '/zoom_3c.png')
            # ---- tiếng Việt: thanh ghi điều khiển hệ thống W40057, byte thấp = số ngôn ngữ (LanguageValue1 = 1)
            C.ghi('W40057', 1)
            cho_doi('man91')
            chup('man91_vi', T91, 1)
            kiem('[%s] đổi sang tiếng Việt bằng W40057 = 1: màn 91 đổi' % cach, anh['man91_vi'].tobytes() != anh['man91'].tobytes())
            C.man(90, 2.0)
            time.sleep(1.2)
            chup('man90_c_vi', T90, 1, 'c')
            for tt in ('b', 'a'):
                dat(tt)
                chup('man90_%s_vi' % tt, T90, 1, tt)
            C.ghi('W40057', 0)
            cho_doi('man90_a_vi')
            # ---- chạm thử: cùng một ma trận cho cả hai bản (CX-06)
            C.man(90, 2.0)
            time.sleep(1.0)
            go = L['gas']['o']
            hn = (go[0] + 56, go[1] + 2, go[2] - 6, go[1] + 24)
            cat = lambda im: im.crop(hn).tobytes()
            im_tho = C.chup(RA, pre + 'man90_nguon-tho').convert('RGB')
            C.ghi('W40015', 1)
            time.sleep(1.2)
            im_pc = C.chup(RA, pre + 'man90_nguon-pc').convert('RGB')
            C.ghi('W40015', 2)
            C.ghi('B13', 1)
            time.sleep(1.2)
            im_td = C.chup(RA, pre + 'man90_nguon-tu-dong').convert('RGB')
            C.ghi('W40015', 0)
            C.ghi('B13', 0)
            time.sleep(1.2)
            kiem('[%s] chữ nguồn gas đổi khi W40015 0 -> 1 (đèn kiểu word)' % cach, cat(im_tho) != cat(im_pc), 'ô %s' % (hn,))
            kiem('[%s] chữ nguồn gas đổi khi coil B13 = 1 (phần tử ẩn/hiện theo coil, che đèn)' % cach, cat(im_td) != cat(im_pc) and cat(im_td) != cat(im_tho), 'ô %s' % (hn,))
            for ten_, im_ in (('tho', im_tho), ('pc', im_pc), ('tu-dong', im_td)):
                C.phong(im_, (go[0] - 4, go[1] - 4, go[2] + 4, go[3] + 4), 3, '%s/%szoom_nguon-%s.png' % (RA, pre, ten_))
            g0 = C.doc('$M36')[0]
            C.cham(*tam(L['gas']['cong']))
            g1 = C.doc('$M36')[0]
            kiem('[%s] chạm [+] gas khi chưa khoá: $M36 đổi' % cach, g1 != g0, '%s -> %s' % (g0, g1))
            C.ghi('B13', 1)
            time.sleep(0.8)
            C.cham(*tam(L['gas']['cong']))
            g2 = C.doc('$M36')[0]
            kiem('[%s] chạm [+] gas khi B13 = 1: $M36 giữ nguyên (R-MOD-06)' % cach, g2 == g1, '%s -> %s' % (g1, g2))
            C.cham(*tam(L['gas']['tru']))
            g3 = C.doc('$M36')[0]
            kiem('[%s] chạm [−] gas khi B13 = 1: $M36 giữ nguyên (R-MOD-06)' % cach, g3 == g1, '%s -> %s' % (g1, g3))
            t0 = C.doc('$M34')[0]
            C.cham(*tam(L['trong']['cong']))
            t1 = C.doc('$M34')[0]
            kiem('[%s] chạm [+] trống khi B13 = 1: $M34 vẫn đổi (không khoá theo gas)' % cach, t1 != t0, '%s -> %s' % (t0, t1))
            C.ghi('B13', 0)
            C.ghi('B12', 1)
            time.sleep(0.8)
            C.cham(*tam(L['che-do']))
            m1 = C.doc('W40023')[0]
            kiem('[%s] chạm nút chế độ khi B12 = 1: W40023 giữ 0 (R-MOD-04)' % cach, m1 == 0, m1)
            C.ghi('B12', 0)
            time.sleep(0.8)
            C.cham(L['che-do'][0] + 56, L['che-do'][1] + 58)            # chạm ĐÚNG vào đèn nhãn chế độ
            m2 = C.doc('W40023')[0]
            kiem('[%s] chạm vào đèn nhãn trên nút chế độ (B12 = 0): W40023 đổi — đèn không chặn chạm' % cach, m2 == 1, m2)
            C.ghi('W40023', 0)
            n0 = C.doc('W40007')[0]
            d1 = L['dock'][1]
            C.cham((d1[0] + d1[2]) // 2, d1[1] + 49)
            n1 = C.doc('W40007')[0]
            kiem('[%s] chạm vào nhãn ô lệnh Nạp liệu: W40007 đổi — chữ tĩnh không chặn chạm' % cach, n1 != n0, '%s -> %s' % (n0, n1))
            C.ghi('W40007', 0)
            nv = L['nav'][2]
            C.cham((nv[0] + nv[2]) // 2, nv[1] + 53)
            time.sleep(1.5)
            s1 = C.doc('W40022')[0]
            kiem('[%s] chạm vào nhãn mục Cảnh báo: sang màn 23' % cach, s1 == 23, s1)
            tat = [('90 a EN', 'man90_a'), ('90 b EN', 'man90_b'), ('90 c EN', 'man90_c'), ('90 a VI', 'man90_a_vi'), ('90 b VI', 'man90_b_vi'),
                   ('90 c VI', 'man90_c_vi'), ('91 EN', 'man91'), ('91 VI', 'man91_vi')]
            C.ghep('%s/to_AP2_%s.png' % (RA, cach), 2, [(t_, '%s/%s%s.png' % (RA, pre, n_)) for t_, n_ in tat], he_so=0.5)
        finally:
            C.tat()
        tam_f = '%s/%s_tam.png' % (RA, pre)
        if os.path.exists(tam_f):
            os.remove(tam_f)
        # ---- PH-59: chỉ so ảnh CÙNG chế độ vẽ. Phiên đối chứng khác chế độ phiên thật -> chụp lại phiên đối chứng (tối đa 3 lần), GHI số lần
        cd_that = che_do_phien([anh[n_] for n_ in anh if n_.startswith('man90')])
        lan = 0
        while cd_that in ('S', 'X') and cd_ref != cd_that and lan < 3:
            lan += 1
            ref, _thuc = doi_chung(cach, pre)
            cd_ref = che_do_phien([ref[t_] for t_ in ('a', 'b', 'c')])
        che_do_kq[cach] = {'phien_that': cd_that, 'phien_doi_chung': cd_ref, 'chup_lai_doi_chung': lan}
        kiem('[%s] chế độ vẽ HMIApp (PH-59): phiên thật %s, phiên đối chứng %s, chụp lại đối chứng %d lần — chỉ đo khi cùng chế độ'
             % (cach, cd_that, cd_ref, lan), cd_that in ('S', 'X') and cd_ref == cd_that, che_do_kq[cach])
        le_doc = 1 if cd_that == 'X' else 2
        le, bien, ngoai = {}, {}, {}
        for ten, (sid, lang, tt, nho) in nho_cua.items():
            snap = (lambda a, n=nho: n[a])                                   # bộ nhớ đọc lúc chụp
            ngoai[ten] = ngoai_o_chu(anh[ten], ref[tt or '91'], ban, sid)
            le[ten] = do_le(anh[ten], ref[tt or '91'], ban, sid, lang, snap)
            if sid == T90:
                bien[ten] = do_bien_cam(anh[ten], ban, sid, snap, le[ten])
        # ---- kiểm chữ + lề từng ảnh
        tat = [('90 a EN', 'man90_a'), ('90 b EN', 'man90_b'), ('90 c EN', 'man90_c'), ('90 a VI', 'man90_a_vi'), ('90 b VI', 'man90_b_vi'),
               ('90 c VI', 'man90_c_vi'), ('91 EN', 'man91'), ('91 VI', 'man91_vi')]
        json.dump({t: le[n_] for t, n_ in tat}, open('%s/%sle-chu-that.json' % (RA, pre), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        kiem('[%s] 8 ảnh thật trùng ảnh đối chứng ở NGOÀI các ô chữ (≤ %d điểm khác mỗi ảnh) — hai bản được vẽ cùng một cách' % (cach, NGOAI_TOI_DA),
             len(ngoai) == 8 and max(ngoai.values()) <= NGOAI_TOI_DA, ngoai)
        thieu_le = {}
        for ten_, n_ in tat:
            thieu_le[ten_] = _tom(kiem_le('[%s] %s' % (cach, ten_), le[n_], bat_buoc_le=(cach == 'chay'), le_doc=le_doc)['le'], 99)
        if cach == 'anh':
            json.dump(thieu_le, open(RA + '/anh_le-chu-that-thieu.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        # ---- nhãn đổi theo ngôn ngữ: so TỪNG ô nhãn có chữ EN ≠ VI (không so cả ảnh) — CX-06
        for en_, vi_ in (('man90_a', 'man90_a_vi'), ('man90_b', 'man90_b_vi'), ('man90_c', 'man90_c_vi'), ('man91', 'man91_vi')):
            vi_theo = {d['key']: d for d in le[vi_]}
            cap = [(d, vi_theo[d['key']]) for d in le[en_] if d['chu'] and d['key'] in vi_theo and vi_theo[d['key']]['chu']
                   and vi_theo[d['key']]['chu'] != d['chu']]
            khong_doi = [(d['key'], d['chu'][:14]) for d, _v in cap if anh[en_].crop(tuple(d['hop'])).tobytes() == anh[vi_].crop(tuple(d['hop'])).tobytes()]
            kiem('[%s] %s -> %s: %d nhãn có chữ EN ≠ VI đều đổi hình trong chính ô của nó' % (cach, en_, vi_, len(cap)), len(cap) > 0 and not khong_doi, khong_doi[:5])
        # ---- biển cấm: hiện đúng 38 × 38 giữa phần tử khi coil khoá, không hiện khi mở hoặc khi InterLockViewMode = 0
        sai = [(t, b['key'], b['coil'], b['khoa'], b['xem'], b['bien']) for t, ds in bien.items() for b in ds if not b['dung']]
        co_bien = sum(1 for ds in bien.values() for b in ds if b['bien'])
        kiem('[%s] biển cấm Delta trên 6 ảnh màn 90: %d lần hiện, đúng chỗ, đúng lúc (B13 ở hai nút ± gas, B3 ở START; ô cài gas và nút chế độ ẩn biển cấm)'
             % (cach, co_bien), co_bien > 0 and not sai, sai[:4])
        tong_bien[cach] = {t: [b for b in ds if b['bien']] for t, ds in bien.items()}
        cham_bien = sorted(set((b['key'], c[1]) for ds in bien.values() for b in ds for c in b['chu'] if c[2] < 0 and c[3] < 0))
        print('    [%s] chữ CHẠM biển cấm Delta (khe ngang và dọc đều âm): %s' % (cach, cham_bien))
        # ĐNTĐ-16 (B): nút chế độ không còn biển cấm Delta; icon khoá 24 px hiện khi B12 = 1 và không chạm chữ
        cd = L['che-do']
        xk = cd[0] + (cd[2] - cd[0] - 24) // 2
        o_khoa = (xk, cd[1] + 23, xk + 24, cd[1] + 47)
        muc_cd = lambda ten: [d['muc'] for d in le[ten] if d['muc'] and d['muc'][0] < cd[2] and d['muc'][2] > cd[0] and d['muc'][1] < cd[3] and d['muc'][3] > cd[1]]
        khe = {ten: min([max(m[1] - o_khoa[3], o_khoa[1] - m[3]) for m in muc_cd(ten)] or [99]) for ten in ('man90_b', 'man90_b_vi', 'man90_c', 'man90_c_vi')}
        co_bien_cd = [t for t, ds in bien.items() for b in ds if b['bien'] and b['coil'] == 'B12']
        kiem('[%s] ĐNTĐ-16 (B): nút chế độ khoá không hiện biển cấm Delta; icon khoá hiện khi B12 = 1, tắt khi B12 = 0; chữ cách icon ≥ 2 px (đo %s)'
             % (cach, sorted(set(khe.values()))),
             not co_bien_cd and anh['man90_a'].crop(o_khoa).tobytes() != anh['man90_b'].crop(o_khoa).tobytes()
             and anh['man90_a'].crop(o_khoa).tobytes() == ref['a'].crop(o_khoa).tobytes() and min(khe.values()) >= 2, (co_bien_cd, khe))
    json.dump(tong_bien, open(RA + '/do_bien-cam.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(che_do_kq, open(RA + '/che-do-ve.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    tu_kiem_do('chay')
    return luu_kq('chay')


def tu_kiem():
    tu_kiem_do('chay')
    return luu_kq('tu-kiem-do')


if __name__ == '__main__':
    phan = sys.argv[1] if len(sys.argv) > 1 else 'don-vi'
    ok = True
    for p_ in (('don-vi', 'dung', 'bien-dich', 'chay') if phan == 'het' else (phan,)):
        KQ.clear()
        ok = {'don-vi': don_vi, 'dung': dung, 'bien-dich': bien_dich, 'chay': chay, 'tu-kiem-do': tu_kiem}[p_]() and ok
    sys.exit(0 if ok else 1)
