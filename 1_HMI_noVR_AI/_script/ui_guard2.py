# -*- coding: utf-8 -*-
"""BỘ GÁC v2 cho v28 (AP2 bước 3, 3a, 3b; sửa sau review G2 của Codex 05/10/2026: CX-01…CX-04, CX-08).

    python ui_guard2.py <nguồn v26> <bản sửa> [--goi AP3] [--man-thu 90,91] [--kieu 2,90] [--json ra.json] [--bang-chung <thư mục>]
                        [--phat-hanh]   (bản phát hành: mọi mục 'bat_buoc' phải đã áp — PH-64)

A — CHỨC NĂNG (mọi màn). Vân tay MẶC ĐỊNH CHẶN: so MỌI khoá của phần tử, trạng thái, màn và mọi mục cấu hình của file;
    chỉ bỏ qua các khoá CHỈ-HIỂN-THỊ khai rõ (HT_EL, HT_ST, HT_SCR: toạ độ, màu, font, chữ, ảnh, bóng, bo góc) và kho ảnh.
    Khoá lạ = được bảo vệ. Mọi khác biệt phải khớp MỘT mục của thiet-ke/cho-phep-doi-chuc-nang.json:
      doi_phan_tu   đúng phần tử, đúng khoá, đúng giá trị mới, đúng gói. Macro của phần tử chỉ đổi khi mục có luat_macro.
      them_phan_tu  phần tử mới có chức năng (mọi loại ngoài đèn / ô hiển thị / hình tĩnh, hoặc có khoá ghi, macro, đích
                    chuyển màn) phải là BẢN SAO CHỨC NĂNG của phần tử gốc 'nhu_pt': mọi khoá bảo vệ, macro, trạng thái
                    giống hệt, trừ các khoá khai ở 'khac' với đúng giá trị cho phép (khoá liên động, chiều khoá, giới hạn…).
      xoa_trang_tri (ĐNTĐ-21, L27) trên màn khai ở mục này, phần tử TRANG TRÍ THUẦN — loại 10, không địa chỉ ở khoá nào,
                    không macro — được xoá; phần tử mang số liệu (số, đèn) hay có ẩn/hiện thì không.
      xoa_phan_tu   chỉ xoá khi điều kiện máy kiểm được (dieu_kien_may) đạt: còn bản sao chức năng · có phần tử thay
                    thế · có tệp bằng chứng gắn mã nguồn. Tham chiếu tới màn không còn (GoToScreenID, OPENSCREEN…) là lỗi.
      macro         macro chung: ui_macro28.kiem() — đọc mã lệnh + toán hạng (không đọc chú thích), đích ghi và DẢI ghi,
                    chạy hết bảng chân trị so với bản gốc và với đặc tả Phụ lục C.5.
                    L40: thay 'nhu_pt' bằng 'nhu_mau' {tep, sha256_16, man, chi_so} khi v26 không có loại phần tử cần dùng
                    (nút đặt giá trị 1.7 của ví dụ Delta): file mẫu phải đúng mã băm khai, so như bản sao chức năng.
      them_man      (L39, ĐNTĐ-65) màn MỚI phải khai số màn ở mục này; khoá cấp màn + macro màn giống hệt màn mẫu 'nhu_man'
                    (trừ khoá khai ở 'khac'); phần tử giống hệt phần tử cùng nPartsID của màn mẫu được nhận là bản chép màn,
                    phần tử khác phải qua them_phan_tu; mục gắn màn (AuxKeyElement) phải trùng mục của màn mẫu. Lỗi hình học
                    sẵn có của màn mẫu ở nguồn không tính là lỗi mới của màn chép.
      canh_bao_chot (L39, R-ALM-05) khối [Alarm]: phần cũ giữ nguyên từng byte; phần nối chỉ gồm dòng đánh số liên tiếp, mỗi
                    dòng là bản sao dòng nguồn (cùng 'nguon_var', mã ma_tu…ma_den) chỉ khác AlarmVar = 'o_chot', chữ (phải
                    chứa đúng mã) và màu; mỗi mã một dòng.
      muc_cau_hinh  (L48) mục cấu hình ngoài màn ([History], [LuaData]…) chỉ đổi thành ĐÚNG khối có mã băm sha1_12 khai ở
                    mục, và khối đó phải là khối cùng tên trong bản thử 'tep_mau' (đúng sha256_16) — bản đã chạy trên panel.
    Gói: mục của gói TRƯỚC vẫn có hiệu lực khi kiểm gói sau (bản AP4 chứa cả thay đổi của AP3); --goi bỏ trống = bản phát
    hành, mọi mục có hiệu lực và mọi 'nợ bàn giao' thành vi phạm. Màn thử (--man-thu) miễn luật thêm phần tử.
B — KIỂU (các màn ở --kieu, đọc sổ vai <bản sửa>.v28.json do Kit28 ghi): cỡ chữ có thật · ≥ 16 (trừ trục) · cỡ 18 chỉ
    đậm · tương phản chữ ≥ 4,5 (chữ lớn 3) · chữ đỏ chỉ cho lỗi/dừng/kênh ET · ô chạm ≥ 70 và khe ≥ 14 (ngoại lệ ABW-02,
    ABW-03) · dải 40 px trên cùng của đồ thị 9.1 không có phần tử khác (ĐNTĐ-09) · và các luật chữ ĐO ở AP2 trên runtime
    (thu-nghiem/AP2/thi_nghiem_chu.py, _font.py, _rt.py):
      PH-40  chữ tĩnh dạng ảnh mượt: CẢ 6 khoá màu (FgColor là khoá sơn dải nền) = màu nền ngay dưới
      PH-41  Arial Narrow: cấm với chữ tĩnh dạng ảnh; chữ vẽ lúc chạy chỉ cho chuỗi Latin-1 (PH-37)
      PH-42  mỗi dòng cứng ('\r\n') phải vừa hộp, không thì Delta ngắt giữa từ; '\n' đứng một mình là lỗi; đủ chiều cao
      PH-43  chữ tĩnh dạng ảnh trùng chuỗi + kiểu phải cùng căn lề (DIAScreen dùng chung một ảnh chữ)
      PH-44  chữ của nút chỉ căn giữa theo chiều dọc (căn trên / dưới chạm viền)
      PH-45  lề chữ tới khung ≥ 8 px ngang, ≥ 4 px dọc tính bằng bề rộng đã hiệu chỉnh theo cách vẽ (ngoại lệ ĐNTĐ-14)
      PH-49  hình 10.2 rộng hoặc cao 1 px phải có viền (không viền thì runtime không vẽ)
      PH-57  không State nào còn Twinkles ≠ 0 (nhấp nháy của Delta là đảo màu: nền trắng thành đen, viền xanh thành tím — R-COL-07)
C — GIAO DIỆN MANG NGHĨA (mọi màn, sau review G2 lần 2, L24): trùng nPartsID (PH-62) · nhãn của nút / ô nhập thuộc chức
    năng của nó: nhãn ở v26 + thiet-ke/nhan-chuc-nang.json (PH-60) · nút tăng / giảm không mang dấu ngược, không dùng chung
    ảnh mặt (PH-60) · phần tử có tác động nằm trong màn, ≥ 20 px, không chồng phần tử có tác động khác (PH-61) · phần tử
    hiển thị mới đọc địa chỉ đã biết (PH-63) · --phat-hanh: mục 'bat_buoc' phải đã áp (PH-64) và MỌI màn có thay đổi, kể cả
    chỉ đổi màu, tự vào phần B — kiểu (PH-67: chữ trùng màu nền).
Mã thoát 1 khi có vi phạm. Mức bằng chứng: E2 (cấu trúc file + mô phỏng macro); mực thật và hành vi đo trên HMIApp.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402  (nạp mcp-dpa + token + bảng L)
import ui_macro28 as MC  # noqa: E402
import dpa_parser as dpa  # noqa: E402
import dpa_writer as W  # noqa: E402
import v28_layout as LY  # noqa: E402
sys.path.insert(0, K.TK)
import tokens as T  # noqa: E402

DS_CHO_PHEP = K.TK + '/cho-phep-doi-chuc-nang.json'
DS_NHAN = K.TK + '/nhan-chuc-nang.json'                 # PH-60: nhãn được phép của từng chức năng (ngoài nhãn có ở v26)
THU_TU_GOI = ('AP2', 'AP3', 'AP4', 'AP4b', 'AP4c', 'AP5', 'AP6', 'AP7')
# ---- khoá CHỈ-HIỂN-THỊ (không vào vân tay). Mọi khoá KHÔNG khớp các mẫu này đều được bảo vệ (CX-02).
HT_EL = re.compile(r'''^(?:
    X|Y|Width|Height|Style|ShowBorder|BorderType|BdrDashType|BdrTwinkleSpd|LineStyle|FillStyle|ImageStretch|
    RoundRadius|RoundRadius(?:LT|LB|RT|RB)Var|EnableCustomRadius|RadOring|LnrGradAngle|antialiasing|
    SmoothFont|UseBMPText|AutoResizeByText|AutoResizeMargin|EnableShadowEffect|Shadow(?:BlurRadius|OffsetX|OffsetY)|
    \w*Color\d*|\w*Font(?:Name|Size)[\w-]*|Unit(?:Bold|Italic|Underline)|\w*Grad[A-Za-z]*\d*|
    \w*Fill(?:AngleArg|XArg|YArg|StopPos\d+|Style|Type)|w\w*TextLen[\w-]*|TitleTextLen[\w-]*|UnitTextLen\d+|
    GoToScreenName|ConfirmScreenName|
    wT(?:Date|Time|Index)Len\d+
)$''', re.X)                                             # L47: tiêu đề cột ngày / giờ / STT của bảng 9.x theo ngôn ngữ (như TitleTextLen)
HT_ST = re.compile(r'''^(?:
    \w*Color\d*|\w*Fill\w*|Font\w*|wTextLen\d+|PIB\ Name|Picture\ Name|Picture\w+|UsePictureCoord|StretchMode|
    TransEffect|BorderStyle
)$''', re.X)                                             # Twinkles (nhấp nháy) KHÔNG nằm đây: là tín hiệu gọi chú ý, đổi phải có mục cho phép (PH-57)
HT_SCR = re.compile(r'^(?:BgColor|TitleTextFont\w*|w\w*TextLen\d*)$')
DANH_TINH = ('nPartsID', 'ID')                           # khoá định danh: là chìa của vân tay, không so giá trị
MUC_RIENG = ('Screen', 'Element', 'State', 'Application', 'Picture')   # Picture = kho ảnh (chỉ hiển thị); còn lại so riêng
PROJECT_KEYS = ('ElementSmoothFont', 'SaveScrDelayTime')       # L42: bảo vệ màn hình (ĐNTĐ-64) — đổi phải có mục cau_hinh đúng giá trị
LOAI_HIEN_THI = ('2', '3', '5', '10')                    # đèn · thanh đo · ô hiển thị số/chữ/ngày/giờ · hình và chữ tĩnh
RX_HANH_DONG = re.compile(r'^(?:WriteVar|TriggerVar|OffsetWriteVar|ValueCopyAddr\d+|GoToScreenID)$')
RX_TRO_MAN = re.compile(r'ScreenID\d*$|^DefaultScreen$|^GotoSaveScrID$')
CAP_LINK = (('ReadLink', 'ReadVar'), ('WriteLink', 'WriteVar'), ('InterLockLink', 'InterLockVar'),
            ('VisibleLink', 'VisibleVar'), ('TriggerLink', 'TriggerVar'))   # v26: 1222 phần tử, khoá Link luôn = 1
RX_DIA_CHI_BIT = r'@B\d+$|^\$M?\d+\.\d+$'          # coil của link · bit ô nhớ trong (PH-39)
RX_BIT_TRONG_WORD_LINK = r'\}\d+@W\d+\.\d+$'      # '{Link2}1@W40015.1' — link Modbus Slave không có (PH-39)
RX_KV = re.compile(rb'\r\n([A-Za-z_][\w\- ]*)=([^\r\n]*)')
MACRO = re.compile(rb'(?<=\r\n)(\w*Macro\w*Len)=(\d+)\r\n')
RX_KHOA_MACRO = re.compile(r'\w*Macro\w*Len$|SubMacro\d+Len$')
TRONG = ('', None, 'None')
DO = set(K.MAU_DO)
MIEN_DO = ('ch-et', 'state-fault')                       # chữ đỏ chỉ cho kênh ET và lỗi (D1, R-COL-05)


# ------------------------------------------------------------------ vân tay
def _kv(blk):
    """{khoá: giá trị} của một khối, bỏ vùng nhị phân (chuỗi UTF-16, macro), khoá định danh và khoá độ dài macro.
    Khoá lặp lại trong khối -> bộ giá trị."""
    blk = bytes(blk)
    prot = W._protected(blk)
    out = {}
    for m in RX_KV.finditer(blk):
        p = m.start(1)
        if any(a <= p < b for a, b in prot):
            continue
        k = m.group(1).decode('latin1')
        if k in DANH_TINH or RX_KHOA_MACRO.match(k):
            continue
        out.setdefault(k, []).append(m.group(2).decode('latin1'))
    return {k: (v[0] if len(v) == 1 else tuple(v)) for k, v in out.items()}


def _macros(blob):
    """{khoá macro: (mã băm thân, dòng đã dịch)} của một khối."""
    out = {}
    for m in MACRO.finditer(blob):
        n = int(m.group(2))
        body = blob[m.end():m.end() + n]
        try:
            dong = dpa.macro_parse(body) if n else []
        except dpa.DpaError:
            dong = None                                     # không đọc được: mã băm vẫn so; luật nội dung sẽ chặn
        out[m.group(1).decode()] = (hashlib.sha1(body).hexdigest()[:12] if n else '', dong)
    return out


def _loc(kv, hien_thi):
    """Phần được BẢO VỆ của một khối: mọi khoá trừ khoá chỉ-hiển-thị."""
    return {k: v for k, v in kv.items() if not hien_thi.match(k)}


def _g(v, k):
    """Giá trị đầu của khoá k trong vân tay phần tử (khoá lặp lấy giá trị đầu, như W.getk)."""
    x = v['kv'].get(k)
    return x[0] if isinstance(x, tuple) else x


def _tro_man(noi, kv, mac, ra):
    for k, v in kv.items():
        if RX_TRO_MAN.search(k) and isinstance(v, str) and v.isdigit() and v != '0':
            ra.append((noi, k, v))
    for mk, dong in mac.items():
        for cau in MC.chu(dong or []):
            if 'SCREEN' in cau.upper():
                try:
                    l = MC._lenh(cau)
                except MC.LoiMacro:
                    continue
                if l and l[0] == 'sk' and l[1] in ('OPENSCREEN', 'CLOSESUBSCREEN') and isinstance(l[2], int):
                    ra.append((noi, 'macro %s %s' % (mk, l[1]), str(l[2])))


def _hop(el):
    x, y, w, h = (int(float(W.getk(el, k) or 0)) for k in ('X', 'Y', 'Width', 'Height'))
    return (x, y, x + w, y + h)


def _chuan_chu(t):
    """So nhãn: gộp khoảng trắng và xuống dòng, không phân biệt hoa thường."""
    return ' '.join(str(t).replace('\r\n', ' ').split()).casefold()


def _chu_cua_pt(sts):
    return {_chuan_chu(W.getstr(st, 'wTextLen%d' % lg) or '') for st in sts for lg in (0, 1)} - {''}


def _van_tay_pt(el, sts, n=0):
    """Vân tay chức năng của MỘT phần tử (bytes khối phần tử + các khối State)."""
    ms = _macros(el)
    return {'index': n, 'kv': _loc(_kv(el), HT_EL), 'macros': {k: v[0] for k, v in ms.items()}, 'mac': {k: v[1] for k, v in ms.items()},
            'states': [_loc(_kv(x), HT_ST) for x in sts],
            # phần CHỈ-HIỂN-THỊ nhưng mang nghĩa (PH-60, PH-61): hộp, chữ, ảnh mặt — so bằng luật riêng
            'hop': _hop(el), 'chu': _chu_cua_pt(sts),
            'anh': {W.getk(x, 'Picture Name') for x in sts} - {'', None},
            # L29 (ĐNTĐ-34): mặt từng State + Style — luật che (PH-61) nhận ra lớp chỉ hiện khi nút đã bị khoá
            'anh_st': [W.getk(x, 'Picture Name') or '' for x in sts], 'style': W.getk(el, 'Style')}


_MAU_NGOAI = {}


def _pt_mau_ngoai(mau):
    """L40: phần tử gốc lấy từ file ví dụ Delta (loại v26 không có, vd nút đặt giá trị 1.7). mau = {tep, sha256_16, man, chi_so}.
    Trả (vân tay, lỗi). File mẫu phải đúng mã băm khai trong mục — đổi file ví dụ là phải khai lại."""
    k = (mau['tep'], str(mau['man']), int(mau['chi_so']))
    if mau['tep'] not in _MAU_NGOAI:                          # mã băm file: tính một lần mỗi lượt, nhưng SO với mục ở MỌI lần gọi
        try:
            _MAU_NGOAI[mau['tep']] = hashlib.sha256(open(mau['tep'], 'rb').read()).hexdigest()[:16]
        except OSError as e:
            return None, ['không đọc được file mẫu %s: %s' % (mau['tep'], e)]
    h = _MAU_NGOAI[mau['tep']]
    if h != mau.get('sha256_16'):
        return None, ['file mẫu %s mã băm %s, mục khai %s' % (os.path.basename(mau['tep']), h, mau.get('sha256_16'))]
    if k not in _MAU_NGOAI:
        ini = W.decode(mau['tep'])[1]
        ds_ = W.elements_of(ini, k[1])
        if not 0 <= k[2] < len(ds_):
            return None, ['file mẫu không có màn %s phần tử %d' % k[1:]]
        el, sts = ds_[k[2]]
        _MAU_NGOAI[k] = _van_tay_pt(bytes(el), [bytes(x) for x in sts], k[2])
    return _MAU_NGOAI[k], []


def chup(path):
    """Vân tay chức năng của một file .dpa."""
    h, ini = W.decode(path)
    s = {'el': {}, 'scr': {}, 'sec': {}, 'app': {}, 'proj': {}, 'man': [str(x) for x in W.screen_ids(ini)], 'mac_chu': {},
         'tro_man': [], 'trung': [], 'scr_raw': {}, 'sha': hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]}
    tat_ca_macro = []
    for sid in s['man']:
        a, e, bnd, i, j = W.screen_range(ini, sid)
        s['scr_raw'][sid] = hashlib.sha1(bytes(ini[a:e])).hexdigest()[:12]   # cả màn, kể cả khoá chỉ-hiển-thị (PH-67: màn nào có đổi)
        scr = ini[bnd[i][0]:bnd[i][1]]
        ms = _macros(scr)
        kv = _kv(scr)
        s['scr'][sid] = {'kv': _loc(kv, HT_SCR), 'macros': {k: v[0] for k, v in ms.items()}}
        mac = {k: v[1] for k, v in ms.items()}
        tat_ca_macro += [d for d in mac.values() if d]
        _tro_man('màn %s' % sid, kv, mac, s['tro_man'])
        for n, (el, sts) in enumerate(W.elements_of(ini, sid)):
            el = bytes(el)
            sts = [bytes(x) for x in sts]
            pid = W.getk(el, 'nPartsID')
            if (sid, pid) in s['el']:
                s['trung'].append('%s:%s' % (sid, pid))   # PH-62: giữ phần tử ĐẦU, báo trùng (không lặng lẽ ghi đè)
                continue
            v = _van_tay_pt(el, sts, n)
            tat_ca_macro += [d for d in v['mac'].values() if d]
            s['el'][(sid, pid)] = v
            _tro_man('%s:%s' % (sid, pid), _kv(el), v['mac'], s['tro_man'])
    # mọi mục khác của file: băm nguyên khối (mặc định chặn). Mục nằm trong một màn (AuxKeyElement) gắn với số màn.
    dem, cur = {}, None
    for a, b, n in W.sections(ini):
        if n == 'Screen':
            cur = W.getk(ini[a:b], 'ID')
        if n in MUC_RIENG or n == 'State':
            continue
        if n != 'AuxKeyElement':
            cur = None
        ten = '%s@%s' % (n, cur) if cur else n
        dem[ten] = dem.get(ten, 0) + 1
        s['sec']['%s#%d' % (ten, dem[ten])] = hashlib.sha1(ini[a:b]).hexdigest()[:12]
    a, b = W._sec(ini, 'Application')
    app = ini[a:b]
    ms = _macros(app)
    s['app'] = {k: v[0] for k, v in ms.items()}
    for k, v in ms.items():
        s['mac_chu']['Application.' + k] = v[1]
        if v[1]:
            tat_ca_macro.append(v[1])
    # phần còn lại của [Application] (cổng truyền thông, màn khởi động, mật khẩu, thanh ghi điều khiển…): băm sau khi cắt
    # thân 3 macro chung (so riêng theo luật) và các khoá project có mục cho phép (so riêng)
    con, cuoi = [], 0
    for m in MACRO.finditer(app):
        if m.start() < cuoi:
            continue
        con.append(app[cuoi:m.start()])
        cuoi = m.end() + int(m.group(2))
    con.append(app[cuoi:])
    con = b''.join(con)
    for k in PROJECT_KEYS:
        m = re.search(rb'\r\n' + k.encode() + rb'=([^\r\n]*)\r\n', app)
        s['proj'][k] = m.group(1).decode() if m else None
        con = re.sub(rb'\r\n' + k.encode() + rb'=[^\r\n]*', b'', con)
    s['app_khac'] = hashlib.sha1(con).hexdigest()[:12]
    dm = re.search(rb'\r\nDefaultScreen=(\d+)\r\n', app)
    if dm:
        s['tro_man'].append(('Application', 'DefaultScreen', dm.group(1).decode()))
    try:
        a, b = W._sec(ini, 'SubMacro')
        for k, v in _macros(ini[a:b]).items():
            if v[1]:
                tat_ca_macro.append(v[1])
                _tro_man('SubMacro', {}, {k: v[1]}, s['tro_man'])
    except Exception:
        pass
    s['co'] = MC.co_da_gap(tat_ca_macro)
    try:
        a, b = W._sec(ini, 'Alarm')
        s['alarm'] = bytes(ini[a:b])                        # L39: luật canh_bao_chot so nguyên khối, không chỉ mã băm
    except Exception:
        s['alarm'] = b''
    return s, ini


# ------------------------------------------------------------------ danh sách cho phép
def _cho_phep(ds):
    doi, xoa, xoa_man = {}, {}, {}
    for m in ds['doi_phan_tu']:
        for pt in m['pt']:
            doi.setdefault(pt, []).append(m)
    for m in ds['xoa_phan_tu']:
        if 'xoa_man' in m:
            xoa_man[m['xoa_man']] = m
        for pt in m.get('pt', []):
            xoa[pt] = m
    return doi, xoa, xoa_man


def _dung_goi(m, goi):
    """Mục có hiệu lực ở gói đang kiểm: goi = None là bản phát hành (mọi mục); không thì mục thuộc gói này hoặc một gói
    TRƯỚC nó — bản của gói sau chứa cả thay đổi của gói trước (PH-50)."""
    if goi is None:
        return True
    gs = [g.strip() for g in m['goi'].split(',')]
    if goi in gs:
        return True
    if goi not in THU_TU_GOI:
        return False
    i = THU_TU_GOI.index(goi)
    return any(g in THU_TU_GOI and THU_TU_GOI.index(g) <= i for g in gs)


def _goi_sau_cung(m):
    """L49: thứ tự gói muộn nhất của mục — nhiều mục muc_cau_hinh cùng một khối thì mục của gói sau thay mục gói trước."""
    return max(THU_TU_GOI.index(g) if g in THU_TU_GOI else -1 for g in (x.strip() for x in m['goi'].split(',')))


KHOA_CO = ('InterLockVar', 'ReadVar', 'VisibleVar')       # L46: khoá đọc cờ — coil HMI Bn đổi được sang ô gương '$9(20+n).0'


def _co_noi_bo(ds, goi):
    """L46: {coil HMI '{Link2}1@Bn': '$9(20+n).0'} của các mục co_noi_bo có hiệu lực ở gói đang kiểm (rỗng = chưa áp)."""
    cap = {}
    for m in ds.get('co_noi_bo', []):
        if _dung_goi(m, goi):
            cap.update(m['cap'])
    return cap


def _bang(f, y, v, cap):
    """Khoá f ra y có đúng giá trị khai v không. L46: v là coil HMI Bn thì ô gương của nó cũng đúng (chỉ khoá đọc cờ)."""
    return str(y) == str(v) or (f in KHOA_CO and v in cap and str(y) == cap[v])


def _lenh_macro(v):
    """{khoá macro: dãy lệnh chuẩn hoá} — bỏ macro rỗng, dòng trống, chú thích, cờ (để so 'cùng tác dụng')."""
    return {k: MC.chuan_hoa(d) for k, d in v['mac'].items() if d and MC.chuan_hoa(d)} if all(d is not None for d in v['mac'].values()) else None


def _hieu_luc(kv):
    """Bỏ cấu hình CHƯA có hiệu lực để so 'cùng tác dụng': chiều khoá / biển cấm khi không có coil khoá, điều kiện ẩn-hiện
    khi không có địa chỉ ẩn-hiện, link kích khi không có địa chỉ kích."""
    d = dict(kv)
    for nhom, var in ((('InterLockLink', 'InterLockLevel', 'InterLockViewMode'), 'InterLockVar'),
                      (('VisibleLink', 'VisibleCondition'), 'VisibleVar'), (('TriggerLink',), 'TriggerVar')):
        if d.get(var) in TRONG:
            for k in nhom + (var,):
                d.pop(k, None)
    return d


def _khac_nhau(va, vb, bo=(), hieu_luc=False):
    """Các chỗ khác nhau về CHỨC NĂNG giữa hai phần tử: khoá bảo vệ (trừ 'bo'), macro (theo lệnh), trạng thái.
    hieu_luc=True: không tính cấu hình chưa có hiệu lực (xem _hieu_luc) — dùng khi tìm bản sao chức năng."""
    khac = []
    ka, kb = (_hieu_luc(va['kv']), _hieu_luc(vb['kv'])) if hieu_luc else (va['kv'], vb['kv'])
    for k in sorted(set(ka) | set(kb)):
        if k not in bo and ka.get(k) != kb.get(k):
            khac.append('%s: %s ≠ %s' % (k, kb.get(k, 'không có'), ka.get(k, 'không có')))
    la, lb = _lenh_macro(va), _lenh_macro(vb)
    if la is None or lb is None or la != lb:
        khac.append('macro khác')
    if len(va['states']) != len(vb['states']):
        khac.append('số State: %d ≠ %d' % (len(vb['states']), len(va['states'])))
    else:
        for i, (sa, sb) in enumerate(zip(va['states'], vb['states'])):
            khac += ['State %d %s: %s ≠ %s' % (i, k, sb.get(k, 'không có'), sa.get(k, 'không có')) for k in sorted(set(sa) | set(sb))
                     if k not in bo and sa.get(k) != sb.get(k)]
    return khac


def _trang_tri_thuan(v):
    """ĐNTĐ-21 (L27): phần tử TRANG TRÍ THUẦN = loại 10 (hình, chữ tĩnh, vạch, thang), không có địa chỉ ở BẤT KỲ khoá nào của
    phần tử lẫn của State (nên không đọc, không ghi, không ẩn/hiện, không khoá theo ô nhớ nào), không macro. Xoá nó không
    làm đổi dữ liệu hay hành vi nào của máy; nhãn của nút do luật PH-60 gác riêng."""
    if _g(v, 'Type') != '10' or any(v['macros'].values()) or _tac_dong(v):
        return False
    gt = [x for kv in [v['kv']] + list(v['states']) for val in kv.values() for x in (val if isinstance(val, tuple) else (val,))]
    return not any(RX_DC.search(str(x)) for x in gt)


def _tac_dong(v):
    """Bề mặt TÁC ĐỘNG của một phần tử: khoá ghi / kích / chép / chuyển màn đang có giá trị, và macro."""
    td = {k: x for k, x in v['kv'].items() if RX_HANH_DONG.match(k) and x not in TRONG and not (k == 'GoToScreenID' and x == '0')}
    if any(v['macros'].values()):
        td['macro'] = sorted(k for k, x in v['macros'].items() if x)
    return td


def _khop_mau(A, vb, m, cap=None):
    """Phần tử mới vb có là bản sao chức năng của phần tử gốc m['nhu_pt'] không. Trả danh sách chỗ lệch (rỗng = khớp).
    cap (L46): khoá đọc cờ của gốc là coil HMI Bn mà bản sao đọc ô gương $9(20+n).0 thì coi như giống."""
    if 'nhu_mau' in m:                                       # L40: phần tử gốc ở file ví dụ Delta (đúng mã băm)
        va, loi = _pt_mau_ngoai(m['nhu_mau'])
        if loi:
            return loi
        m = dict(m, nhu_pt='mẫu %s:%s:%s' % (os.path.basename(m['nhu_mau']['tep']), m['nhu_mau']['man'], m['nhu_mau']['chi_so']))
    elif 'nhu_pt' not in m:
        return ['mục %s chưa khai nhu_pt (phần tử gốc để so) — chưa dùng được' % m['ma']]
    else:
        va = A['el'].get(tuple(m['nhu_pt'].split(':')))
    if va is None:
        return ['nhu_pt %s không có trong nguồn' % m['nhu_pt']]
    if cap:
        va = dict(va, kv={k: (cap[x] if k in KHOA_CO and x in cap and vb['kv'].get(k) == cap[x] else x) for k, x in va['kv'].items()})
    cho = m.get('khac', {})
    loi = []
    for k, ds_ in cho.items():
        y = vb['kv'].get(k)
        if ds_ is not None and str(y) not in [str(c) for c in (ds_ if isinstance(ds_, list) else [ds_])]:
            loi.append('%s=%s ngoài %s' % (k, y, ds_))
    luat = m.get('luat_macro') or {}
    if not luat:
        return loi + ['%s (gốc %s)' % (x, m['nhu_pt']) for x in _khac_nhau(va, vb, bo=tuple(cho))]
    # L33 (ĐNTĐ-45): bản sao được mang macro KHÁC gốc ở đúng các khoá macro khai trong luat_macro, kiểm bằng ui_macro28.kiem
    # (gốc = macro của nhu_pt ở nguồn); khoá macro khác vẫn phải giống hệt gốc
    loi += ['%s (gốc %s)' % (x, m['nhu_pt']) for x in _khac_nhau(va, vb, bo=tuple(cho) + tuple(luat)) if x != 'macro khác']
    for mk in sorted(set(va['mac']) | set(vb['mac'])):
        if mk in luat:
            loi += ['macro %s: %s' % (mk, e) for e in MC.kiem(luat[mk], va['mac'].get(mk) or [], vb['mac'].get(mk) or [])[:3]]
        elif MC.chuan_hoa(va['mac'].get(mk) or []) != MC.chuan_hoa(vb['mac'].get(mk) or []):
            loi.append('macro %s khác gốc %s' % (mk, m['nhu_pt']))
    return loi


def _ban_sao(A, B, sid, pid, bo=(), doi=None):
    """nPartsID của một phần tử KHÁC cùng màn, cùng chức năng với (sid, pid) ở nguồn và còn nguyên ở bản sửa; không có thì
    trả (None, chỗ lệch của ứng viên gần nhất)."""
    va = A['el'][(sid, pid)]
    gan = None
    for (s2, p2), v2 in A['el'].items():
        if s2 != sid or p2 == pid or _g(v2, 'Type') != _g(va, 'Type'):
            continue
        kh = _khac_nhau(va, v2, bo, hieu_luc=True)
        vb2 = B['el'].get((s2, p2))
        # 'còn nguyên' = bản sao không đổi gì ngoài các khoá mà một mục doi_phan_tu cho chính nó đổi (vd COL-07: Twinkles của 2:42)
        muc2 = (doi or {}).get('%s:%s' % (s2, p2), [])
        cho = tuple(k for m in muc2 for k in list(m.get('khoa', {})) + list(m.get('trang_thai', {})))
        # L33: macro mà mục doi_phan_tu của chính bản sao cho đổi (vd NAV-02: CLOSESUBSCREEN trên 2:75) không làm mất 'còn nguyên'
        mk_cho = {k for m in muc2 for k in m.get('macro', [])}
        kh2 = _khac_nhau(v2, vb2, cho + tuple(mk_cho)) if vb2 is not None else ['mất']
        if mk_cho and 'macro khác' in kh2:
            lech = {k for k in set(v2['mac']) | set(vb2['mac']) if MC.chuan_hoa(v2['mac'].get(k) or []) != MC.chuan_hoa(vb2['mac'].get(k) or [])}
            if lech <= mk_cho:
                kh2 = [x for x in kh2 if x != 'macro khác']
        if not kh and vb2 is not None and not kh2:
            return p2, []
        if _g(v2, 'WriteVar') == _g(va, 'WriteVar') and _g(v2, 'GoToScreenID') == _g(va, 'GoToScreenID') and (gan is None or len(kh) < len(gan[1])):
            gan = (p2, kh if kh else ['bản sao %s:%s không còn nguyên ở bản sửa' % (s2, p2)])
    return None, (['gần nhất %s:%s — %s' % (sid, gan[0], '; '.join(gan[1][:3]))] if gan else ['không có phần tử nào cùng địa chỉ ghi / đích'])


def _kiem_bang_chung(bc, ma, sha_nguon, goc):
    """Tệp bằng chứng của một điều kiện không kiểm được bằng cấu trúc: phải có, ghi đúng mã mục, kết quả ĐẠT và đúng mã băm
    nguồn đang so (bằng chứng đo trên phiên bản khác là không dùng được)."""
    p = os.path.join(goc or K.HS, bc['tep'])
    if not os.path.exists(p):
        return ['chưa có tệp bằng chứng %s' % bc['tep']]
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception as e:
        return ['tệp bằng chứng %s không đọc được: %s' % (bc['tep'], str(e)[:60])]
    loi = []
    if d.get('ma') != ma:
        loi.append('bằng chứng ghi mã %r, không phải %s' % (d.get('ma'), ma))
    if d.get('ket_qua') != 'DAT':
        loi.append('bằng chứng ghi ket_qua = %r, không phải DAT' % d.get('ket_qua'))
    if d.get('nguon_sha256_16') != sha_nguon:
        loi.append('bằng chứng đo trên nguồn %r, không phải nguồn đang so %s' % (d.get('nguon_sha256_16'), sha_nguon))
    for k in bc.get('truong', []):
        if d.get(k) in TRONG:
            loi.append('bằng chứng thiếu trường %s' % k)
    return loi


_KHOI_MAU = {}


def _kiem_muc_cau_hinh(m, sha_b):
    """L48: mục cấu hình ngoài màn (bộ ghi [History], [LuaData]…) chỉ được thành ĐÚNG khối khai ở muc_cau_hinh: mã băm khối
    của bản sửa = sha1_12 của mục, và sha1_12 phải là khối cùng tên trong file bản thử 'tep_mau' (đúng mã băm file
    sha256_16) — khối được duyệt là khối đã chạy trên panel thật, không phải số gõ tay. Trả danh sách lỗi."""
    loi = []
    if sha_b != m['sha1_12']:
        loi.append('khối bản sửa %s, mục khai %s' % (sha_b, m['sha1_12']))
    tep = m.get('tep_mau')
    if not tep:
        return loi + ['mục %s thiếu tep_mau (khối phải lấy từ bản thử đã chạy)' % m['ma']]
    if tep not in _KHOI_MAU:
        try:
            _KHOI_MAU[tep] = (hashlib.sha256(open(tep, 'rb').read()).hexdigest()[:16], chup(tep)[0]['sec'])
        except OSError as e:
            return loi + ['không đọc được bản thử %s: %s' % (tep, e)]
    sha_tep, sec = _KHOI_MAU[tep]
    if sha_tep != m.get('sha256_16'):
        loi.append('bản thử %s mã băm %s, mục khai %s' % (os.path.basename(tep), sha_tep, m.get('sha256_16')))
    if sec.get(m['muc']) != m['sha1_12']:
        loi.append('khối %s của bản thử là %s, không phải %s' % (m['muc'], sec.get(m['muc']), m['sha1_12']))
    return loi


def _dieu_kien_xoa(m, sid, pid, A, B, ds, goi, da_them, bang_chung):
    """Điều kiện máy kiểm được của một mục xoá phần tử. Trả (lỗi, nợ bàn giao)."""
    dk = m.get('dieu_kien_may')
    if not dk:
        return ['mục %s chưa có điều kiện máy kiểm được (dieu_kien_may)' % m['ma']], []
    loi, no = [], []
    if dk.get('con_ban_sao'):
        doi_goi = {pt: [m for m in ms if _dung_goi(m, goi)] for pt, ms in _cho_phep(ds)[0].items()}   # L48: chỉ mục của gói đang
        p2, ly = _ban_sao(A, B, sid, pid, tuple(dk.get('khac_ban_sao', ())), doi_goi)                  # kiểm (KHOA-L48 lọt xuống AP3)
        if p2 is None:
            loi.append('không còn bản sao chức năng trên màn %s (%s)' % (sid, '; '.join(ly)))
    if 'can_co' in dk:
        muc = [x for x in ds['them_phan_tu'] if x['ma'] == dk['can_co']]
        if not muc:
            loi.append('can_co trỏ tới mục %s không có trong them_phan_tu' % dk['can_co'])
        elif not da_them.get(dk['can_co']):
            if goi is not None and not _dung_goi(muc[0], goi):
                no.append((m['ma'], '%s:%s' % (sid, pid), 'phần tử thay thế theo mục %s (gói %s) phải có trước khi phát hành' % (dk['can_co'], muc[0]['goi'])))
            else:
                loi.append('thiếu phần tử thay thế theo mục %s trong chính bản này' % dk['can_co'])
    if 'bang_chung' in dk:
        loi += _kiem_bang_chung(dk['bang_chung'], m['ma'], A['sha'], bang_chung)
    if not any(k in dk for k in ('con_ban_sao', 'can_co', 'bang_chung', 'khong_dieu_kien')):
        loi.append('dieu_kien_may của mục %s không có điều kiện nào bộ gác hiểu' % m['ma'])
    return loi, no


def _gop_luat(ms):
    """Nhiều mục cùng nhắm một macro (macro đồng hồ: DNTD-07 + ALM-05m): chỉ gộp được khi mọi mục đều 'chi_noi_cuoi'."""
    if len(ms) == 1:
        return ms[0].get('luat', {})
    if all(m.get('luat', {}).get('chi_noi_cuoi') for m in ms):
        return {'chi_noi_cuoi': True, 'duoc_ghi': [x for m in ms for x in m['luat'].get('duoc_ghi', [])],
                'su_kien': [x for m in ms for x in m['luat'].get('su_kien', [])]}
    return {}


# ------------------------------------------------------------------ L39 (ĐNTĐ-65): màn mới · dòng cảnh báo chốt (R-ALM-05)
def _man_moi(ds, goi):
    """{số màn mới: mục them_man} của các mục có hiệu lực ở gói đang kiểm."""
    return {str(s): m for m in ds.get('them_man', []) if _dung_goi(m, goi) for s in m['man']}


def _kiem_man_moi(A, vb, m):
    """Màn mới vb so với màn mẫu m['nhu_man'] ở nguồn: khoá cấp màn (trừ 'khac') và macro màn phải giống hệt."""
    va = A['scr'].get(str(m.get('nhu_man')))
    if va is None:
        return ['mục %s: màn mẫu nhu_man=%s không có trong nguồn' % (m['ma'], m.get('nhu_man'))]
    cho, loi = m.get('khac', {}), []
    for f in sorted(set(va['kv']) | set(vb['kv'])):
        x, y = va['kv'].get(f), vb['kv'].get(f)
        if x == y:
            continue
        if f in cho and (cho[f] is None or str(y) in [str(c) for c in (cho[f] if isinstance(cho[f], list) else [cho[f]])]):
            continue
        loi.append('khoá cấp màn %s: %s ≠ mẫu %s' % (f, y, x))
    if va['macros'] != vb['macros']:
        loi.append('macro màn khác màn mẫu: %s' % sorted(k for k in set(va['macros']) | set(vb['macros']) if va['macros'].get(k) != vb['macros'].get(k)))
    return loi


RX_DONG_ALM = re.compile(r'^(AlarmEnable|AlarmVar|AlarmColor|AlarmMemLen|AlarmTrigger[A-Za-z]+|wMessageLen)(\d{3})(-\d{3})?$')
HT_ALM = re.compile(r'^(?:wMessageLen-\d{3}|AlarmColor)$')     # chỉ-hiển-thị của một dòng cảnh báo: chữ hai ngôn ngữ, màu chữ


def _dong_canh_bao(blk, tu=0):
    """Đọc khối [Alarm] từ byte 'tu': ({số dòng: [(khoá bỏ số, giá trị)]}, [khoá đầu khối], số byte KHÔNG thuộc khoá / chuỗi nào)."""
    prot = W._protected(blk)
    dong, dau, phu = {}, [], []
    for m in RX_KV.finditer(blk, max(0, tu - 2)):
        if any(a <= m.start(1) < b for a, b in prot):
            continue
        phu.append((m.start(0), m.end(0)))
        k, v = m.group(1).decode('latin1'), m.group(2).decode('latin1')
        mm = RX_DONG_ALM.match(k)
        if mm:
            dong.setdefault(mm.group(2), []).append((mm.group(1) + (mm.group(3) or ''), v))
        else:
            dau.append(k)
    phu += [(a, b) for a, b in prot if b > tu]
    con = bytearray(blk[tu:])
    for a, b in phu:
        for i in range(max(a, tu), min(b, len(blk))):
            con[i - tu] = 0
    la = sum(1 for c in con if c not in (0, 0x0d, 0x0a))
    return dong, dau, la


def _bv_alm(d):
    """Phần được bảo vệ của một dòng cảnh báo, trừ AlarmVar (so riêng với ô chốt)."""
    return {k: v for k, v in d.items() if k != 'AlarmVar' and not HT_ALM.match(k)}


def _kiem_canh_bao_chot(a, b, m):
    """Luật canh_bao_chot. Trả (lỗi, các mã đã chốt).
    L45: phần nối có thể có hai loại dòng — (1) DÒNG MỚI cho mã firmware chưa có dòng (m['dong_moi'] = [{ma, en, vi, mau_dong}]): AlarmVar =
    nguon_var, bản sao dòng mẫu 'mau_dong' của nguồn chỉ khác mã kích (AlarmTriggerMax-001), chữ hai ngôn ngữ ĐÚNG TỪNG CHỮ khai trong mục,
    màu = màu dòng mẫu; (2) DÒNG CHỜ XÁC NHẬN: AlarmVar = o_chot, bản sao dòng (nguồn hoặc dòng mới) cùng mã, mã thuộc m['ma_chot'] nếu khai."""
    if b[:len(a)] != a:
        n = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
        return ['phần cũ của khối [Alarm] bị đổi từ byte %d: %r' % (n, b[max(0, n - 30):n + 30])], []
    if len(b) == len(a):
        return [], []
    nguon, _d, _l = _dong_canh_bao(a)
    moi, dau, la = _dong_canh_bao(b, len(a))
    loi = []
    if dau:
        loi.append('khoá đầu khối / khoá lạ trong phần nối: %s' % dau[:4])
    if la:
        loi.append('%d byte không thuộc khoá hay chuỗi nào trong phần nối' % la)
    o_chot, nv = m['o_chot'], m['nguon_var']
    ma_tu, ma_den = int(m['ma_tu']), int(m['ma_den'])
    ma_chot = {str(x) for x in m['ma_chot']} if m.get('ma_chot') else None
    khai_moi = {str(x['ma']): x for x in m.get('dong_moi', [])}
    theo_ma = {}
    for so_, kv in nguon.items():
        d = dict(kv)
        mx = d.get('AlarmTriggerMax-001', '')
        if d.get('AlarmVar') == nv and mx.isdigit() and ma_tu <= int(mx) <= ma_den:
            theo_ma.setdefault(mx, (so_, d))
    ma_nguon = {dict(kv).get('AlarmTriggerMax-001') for kv in nguon.values() if dict(kv).get('AlarmVar') == nv}
    cuoi = max(int(x) for x in nguon) if nguon else 0
    da, da_moi = [], []
    for i, (so_, kv) in enumerate(sorted(moi.items(), key=lambda x: int(x[0]))):
        noi = 'dòng %s' % so_
        if int(so_) != cuoi + 1 + i:
            loi.append('%s: số dòng không liên tiếp (phải là %d)' % (noi, cuoi + 1 + i))
        if len({k for k, _v in kv}) != len(kv):
            loi.append('%s: khoá lặp' % noi)
        d = dict(kv)
        ma = d.get('AlarmTriggerMax-001', '')
        if d.get('AlarmVar') == nv:                           # (1) dòng mới cho mã firmware chưa có dòng
            km = khai_moi.get(ma)
            if km is None:
                loi.append('%s: dòng mới mã %s không khai trong dong_moi của mục' % (noi, ma))
                continue
            if ma in ma_nguon or ma in da_moi:
                loi.append('%s: mã %s đã có dòng' % (noi, ma))
            mau = dict(nguon.get('%03d' % int(km['mau_dong']), []))
            if not mau:
                loi.append('%s: dòng mẫu %s không có ở nguồn' % (noi, km['mau_dong']))
                continue
            kh = sorted(set(_bv_alm(dict(d, **{'AlarmTriggerMax-001': '_'})).items()) ^ set(_bv_alm(dict(mau, **{'AlarmTriggerMax-001': '_'})).items()))
            if kh:
                loi.append('%s: khác dòng mẫu %s ở %s' % (noi, km['mau_dong'], sorted({k for k, _v in kh})[:4]))
            if d.get('AlarmColor') != mau.get('AlarmColor'):
                loi.append('%s: màu %s khác dòng mẫu (%s)' % (noi, d.get('AlarmColor'), mau.get('AlarmColor')))
            for lg, ten_ in (('000', 'en'), ('001', 'vi')):
                chu = W.getstr(b[len(a):], 'wMessageLen%s-%s' % (so_, lg)) or ''
                if chu != km[ten_]:
                    loi.append('%s: chữ %s %r khác bảng đã duyệt %r' % (noi, ten_, chu[:40], km[ten_][:40]))
            da_moi.append(ma)
            if ma_tu <= int(ma) <= ma_den:
                theo_ma.setdefault(ma, (so_, d))
            continue
        if d.get('AlarmVar') != o_chot:
            loi.append('%s: AlarmVar=%s, phải là ô chốt %s (hoặc %s cho dòng mới)' % (noi, d.get('AlarmVar'), o_chot, nv))
        goc = theo_ma.get(ma)
        if goc is None:
            loi.append('%s: mã %s không phải mã %d…%d đang có dòng (kích theo %s) ở nguồn' % (noi, ma, ma_tu, ma_den, nv))
            continue
        if ma_chot is not None and ma not in ma_chot:
            loi.append('%s: mã %s không thuộc danh sách mã được chốt %s' % (noi, ma, sorted(ma_chot, key=int)[:20]))
        if ma in da:
            loi.append('%s: mã %s đã có dòng chốt' % (noi, ma))
        da.append(ma)
        kh = sorted(set(_bv_alm(d).items()) ^ set(_bv_alm(goc[1]).items()))
        if kh:
            loi.append('%s: khác dòng nguồn %s (mã %s) ở %s' % (noi, goc[0], ma, sorted({k for k, _v in kh})[:4]))
        for lg in ('000', '001'):
            chu = W.getstr(b[len(a):], 'wMessageLen%s-%s' % (so_, lg)) or ''
            if ma not in chu:
                loi.append('%s: chữ ngôn ngữ %s không mang mã %s: %r' % (noi, lg, ma, chu[:40]))
    return loi, da + ['moi:%s' % x for x in da_moi]


# ------------------------------------------------------------------ luật giao diện mang nghĩa (review G2 lần 2: PH-60 … PH-64)
CO_MAN = (1024, 600)                                     # DOP-110; màn con lấy Width/Height của chính nó
LOAI_NUT = ('1', '6')                                    # nút, ô nhập: phần tử mang nhãn của chức năng
NHO_NHAT = 20                                            # px — dưới mức này là "làm mất nút" (ô chạm v28 đo ở phần B: ≥ 70)
DAU_SAI = {'8': {'-', '−', '–'}, '9': {'+'}}             # 1.8 = nút tăng, 1.9 = nút giảm (v26: 2:126 "+", 2:127 "-")
RX_DC = re.compile(r'\{Link\d+\}\d+@[A-Za-z]+\d+(?:\.\d+)?|\$M?\d+(?:\.\d+)?', re.I)


def _hd(v):
    """Khoá CHỨC NĂNG của một phần tử để so nhãn và chồng lấn: địa chỉ ghi / kích, hoặc đích chuyển màn."""
    for k in ('WriteVar', 'TriggerVar', 'OffsetWriteVar'):
        if _g(v, k) not in TRONG:
            return _g(v, k)
    if _g(v, 'GoToScreenID') not in TRONG + ('0',):
        return 'GoTo:' + _g(v, 'GoToScreenID')
    td = _tac_dong(v)
    return ('khac:%s' % sorted((k, str(x)) for k, x in td.items())) if td else None


def _co_man(S, sid):
    kv = S['scr'].get(sid, {}).get('kv', {})
    try:
        return int(kv['Width']), int(kv['Height'])
    except (KeyError, ValueError, TypeError):
        return CO_MAN


def _luat_hinh(S):
    """PH-61: phần tử có tác động phải nằm trọn trong màn, không nhỏ hơn NHO_NHAT, không chồng lên phần tử có tác động KHÁC
    (cùng chức năng thì là một vùng chạm). Hai phần tử cùng có điều kiện ẩn-hiện thì không xét chồng (có thể loại trừ nhau)."""
    out, theo_man = {}, {}
    for (sid, pid), v in S['el'].items():
        hd = _hd(v)
        if hd:                                               # cùng địa chỉ nhưng khác loại (nút tăng 1.8 / giảm 1.9 / ô nhập 6.1) là KHÁC tác dụng
            theo_man.setdefault(sid, []).append((pid, v, '%s|%s.%s' % (hd, _g(v, 'Type'), _g(v, 'SubType'))))
    for sid, ds_ in theo_man.items():
        w, h = _co_man(S, sid)
        for pid, v, hd in ds_:
            x0, y0, x1, y1 = v['hop']
            if x0 < 0 or y0 < 0 or x1 > w or y1 > h:
                out[('ngoai', sid, pid)] = ('PHẦN TỬ có tác động nằm ngoài màn %dx%d (PH-61)' % (w, h), '%s:%s' % (sid, pid), v['hop'], hd)
            if min(x1 - x0, y1 - y0) < NHO_NHAT:
                out[('nho', sid, pid)] = ('PHẦN TỬ có tác động nhỏ hơn %d px (PH-61)' % NHO_NHAT, '%s:%s' % (sid, pid), v['hop'], hd)
        for i in range(len(ds_)):
            for j in range(i + 1, len(ds_)):
                (pa, va, ha), (pb, vb, hb) = ds_[i], ds_[j]
                if ha == hb or (_g(va, 'VisibleVar') not in TRONG and _g(vb, 'VisibleVar') not in TRONG) or '9' in (_g(va, 'Type'), _g(vb, 'Type')):
                    continue                     # đồ thị 9.x: chồng ô chạm của nó do phần B (kiểu) xét trên màn v28 — v26 đặt nút đè lên đồ thị
                if K.giao(va['hop'], vb['hop']):
                    p = tuple(sorted((pa, pb), key=lambda x: int(x) if x.isdigit() else 0))
                    out[('chong', sid) + p] = ('HAI phần tử có tác động KHÁC nhau chồng lên nhau (PH-61)', '%s:%s' % (sid, p[0]), '%s:%s' % (sid, p[1]), ha, hb)
    return out


def _chi_hien_khi_khoa(vn, vh):
    """L29 (ĐNTĐ-34): đèn vh chỉ hiện khi nút vn ĐANG BỊ KHOÁ — không thể che một nút còn bấm được, nên luật che bỏ qua. Đòi đủ:
    vn có khoá liên động hiệu lực mức 0 (khoá khi coil = 1); vh là đèn 2.x hai State đọc CHÍNH coil đó; State 0 trong suốt
    (Style 3, không ảnh) và đèn không mang chữ nào. Thiếu một điều kiện -> vẫn tính che."""
    coil = _g(vn, 'InterLockVar')
    if _g(vn, 'InterLockLink') != '1' or coil in TRONG or _g(vn, 'InterLockLevel') != '0':
        return False
    if _g(vh, 'Type') != '2' or _g(vh, 'ReadVar') != coil or vh.get('style') != '3':
        return False
    st = vh.get('anh_st') or []
    return len(st) == 2 and st[0] == '' and not vh.get('chu')


def _den_chi_chu(v):
    """L46: đèn 2.x TRONG SUỐT (Style 3), không State nào có ảnh, có chữ = nhãn đổi theo trạng thái — dựng thay chữ ẩn/hiện theo
    coil board (B1, B2, B6), vì ẩn/hiện đọc coil board ra rác trên panel thật. Như chữ 10.6: không che nút."""
    return _g(v, 'Type') == '2' and v.get('style') == '3' and bool(v.get('anh_st')) and not any(v['anh_st']) and bool(v.get('chu'))


def _den_dang_mo(vn, vh, bit_mo=()):
    """L47 (mục 2.4): đèn "mục điều hướng đang mở" — đọc bit nội bộ KHAI ở mục den_dang_mo, trùng ĐÚNG hộp nút, Style 3, hai
    trạng thái, trạng thái 0 không ảnh, đèn không mang chữ: tắt thì không vẽ gì, bật thì vẽ mặt "đang mở" của chính nút đó
    (đèn không nhận chạm — nút dưới vẫn bấm được). Thiếu một điều kiện -> vẫn tính che."""
    rv = _g(vh, 'ReadVar') or ''
    return (rv in bit_mo and _g(vh, 'Type') == '2' and vh.get('style') == '3' and re.fullmatch(r'\$\d+\.\d+', rv) is not None
            and len(vh.get('anh_st') or []) == 2 and vh['anh_st'][0] == '' and not vh.get('chu')
            and tuple(vh['hop']) == tuple(vn['hop']))


def _luat_che(S, bit_mo=()):
    """PH-61 (review lần 2): hình hoặc đèn (loại 10 không phải chữ, loại 2) vẽ SAU một phần tử có tác động và che ≥ 50 % hộp của nó
    là làm mất nút bằng hình — chữ (10.6) và đèn nhỏ đặt trên nút là cách v28 dựng nhãn nên không tính."""
    out = {}
    theo_man = {}
    for (sid, pid), v in S['el'].items():
        theo_man.setdefault(sid, []).append((pid, v))
    for sid, ds_ in theo_man.items():
        nut = [(pid, v) for pid, v in ds_ if _hd(v) and _g(v, 'Type') != '9']
        hinh = [(pid, v) for pid, v in ds_ if not _hd(v) and not _den_chi_chu(v)
                and (_g(v, 'Type') == '2' or (_g(v, 'Type') == '10' and _g(v, 'SubType') != '6'))]
        for pn, vn in nut:
            dt = max(1, (vn['hop'][2] - vn['hop'][0]) * (vn['hop'][3] - vn['hop'][1]))
            for ph, vh in hinh:
                if vh['index'] <= vn['index'] or _chi_hien_khi_khoa(vn, vh) or _den_dang_mo(vn, vh, bit_mo):
                    continue
                w = min(vn['hop'][2], vh['hop'][2]) - max(vn['hop'][0], vh['hop'][0])
                h = min(vn['hop'][3], vh['hop'][3]) - max(vn['hop'][1], vh['hop'][1])
                if w > 0 and h > 0 and w * h >= 0.5 * dt:
                    out[('che', sid, pn, ph)] = ('HÌNH / ĐÈN vẽ đè che ≥ 50 % phần tử có tác động (PH-61)', '%s:%s' % (sid, pn), '%s:%s' % (sid, ph), round(w * h / dt, 2))
    return out


def _nhan(S):
    """{(màn, pid) của nút / ô nhập có tác động: (chức năng, {nhãn})}. Nhãn = chữ của chính nút (loại 1) + chữ của phần tử
    hiển thị có TÂM nằm trong hộp nút (lấy nút nhỏ nhất chứa nó) — cách v28 dựng nhãn đè lên nút.
    Nhiều nút TRÙNG HỘP thay nhau hiện (ô gió B10 / ô áp hút B11 của v26): chữ có ẩn/hiện chỉ thuộc nút cùng điều kiện ẩn/hiện
    (hoặc nút luôn hiện); chữ LUÔN HIỆN thì thuộc mọi nút trùng hộp — nó được thấy cùng từng nút đó (L27, ĐNTĐ-24)."""
    nut, chu = {}, {}
    for (sid, pid), v in S['el'].items():
        hd = _hd(v)
        if _g(v, 'Type') in LOAI_NUT and hd:
            nut.setdefault(sid, []).append((pid, v, hd))
        elif v['chu'] and _g(v, 'Type') in ('1', '2', '10'):
            chu.setdefault(sid, []).append(v)
    out = {}
    for sid, ns in nut.items():
        for pid, v, hd in ns:
            out[(sid, pid)] = (hd, set(v['chu']) if _g(v, 'Type') == '1' else set())
        for v2 in chu.get(sid, []):
            cx, cy = (v2['hop'][0] + v2['hop'][2]) / 2.0, (v2['hop'][1] + v2['hop'][3]) / 2.0
            chua_ = [((v['hop'][2] - v['hop'][0]) * (v['hop'][3] - v['hop'][1]), pid, v) for pid, v, hd in ns
                     if v['hop'][0] <= cx <= v['hop'][2] and v['hop'][1] <= cy <= v['hop'][3]]
            if not chua_:
                continue
            nho = min(c[0] for c in chua_)
            cung = [c for c in chua_ if c[0] == nho]
            hien2 = (_g(v2, 'VisibleVar'), _g(v2, 'VisibleCondition'))
            if hien2[0] not in TRONG:
                cung = ([c for c in cung if (_g(c[2], 'VisibleVar'), _g(c[2], 'VisibleCondition')) == hien2]
                        or [c for c in cung if _g(c[2], 'VisibleVar') in TRONG] or cung)
            for c in cung:
                out[(sid, c[1])][1].update(v2['chu'])
    return out


def _luat_nhan(A, B, nhan, man_thu=()):
    """PH-60: mọi nhãn của một nút phải thuộc tập nhãn của CHỨC NĂNG đó = nhãn nó mang ở nguồn v26 (mọi màn) + nhãn khai ở
    thiet-ke/nhan-chuc-nang.json + nhãn chung (đơn vị). Tráo nhãn giữa hai nút lệnh là vi phạm dù chức năng không đổi."""
    cho = {}
    for (hd, cs) in _nhan(A).values():
        cho.setdefault(hd, set()).update(cs)
    for hd, ds_ in (nhan or {}).get('nhan', {}).items():
        cho.setdefault(hd, set()).update(_chuan_chu(x) for x in ds_)
    chung = {_chuan_chu(x) for x in (nhan or {}).get('chung', [])}
    out = {}
    for (sid, pid), (hd, cs) in _nhan(B).items():
        if sid in man_thu:
            continue                                        # màn thử dùng chức năng giả (GoTo:6 cho mọi mục) — như luật thêm phần tử
        la = sorted(c for c in cs if c not in cho.get(hd, set()) and c not in chung)
        if la:
            out[('nhan', sid, pid, tuple(la))] = ('NHÃN không thuộc chức năng của nút (PH-60)', '%s:%s' % (sid, pid), hd, la[:4])
    return out


def _luat_dau(S):
    """PH-60: nút tăng (1.8) không mang dấu trừ, nút giảm (1.9) không mang dấu cộng; một ảnh mặt không được dùng cho cả hai loại."""
    out, anh = {}, {'8': set(), '9': set()}
    for (sid, pid), v in S['el'].items():
        st = _g(v, 'SubType')
        if _g(v, 'Type') == '1' and st in DAU_SAI:
            anh[st] |= v['anh']
            if v['chu'] & DAU_SAI[st]:
                out[('dau', sid, pid)] = ('DẤU trên nút ngược chiều tác dụng (1.%s) (PH-60)' % st, '%s:%s' % (sid, pid), sorted(v['chu']))
    ca_hai = anh['8'] & anh['9']
    if ca_hai:
        out[('anh_dau',) + tuple(sorted(ca_hai))] = ('ẢNH MẶT dùng cho cả nút tăng (1.8) lẫn nút giảm (1.9) (PH-60)', sorted(ca_hai)[:4])
    return out


def _dia_chi_biet(A, ds):
    """Dải địa chỉ được phép ĐỌC bởi phần tử hiển thị mới (PH-63): mọi địa chỉ phần tử của nguồn dùng tới + coil mới đã khai +
    ô các macro chung được phép ghi + dia_chi_moi khai trong danh sách cho phép."""
    biet = set()

    def them(s_):
        try:
            k = MC.dia_chi(s_)
            biet.add((k[0], k[1], 1))
        except MC.LoiMacro:
            pass
    for v in A['el'].values():
        for x in v['kv'].values():
            for s_ in (x if isinstance(x, tuple) else (x,)):
                for m in RX_DC.findall(str(s_)):
                    them(m)
    for s_ in list(ds.get('coil_moi', {})) + list(ds.get('dia_chi_moi', {})):
        them(s_) if '..' not in s_ else biet.add(MC.dai(s_))
    for m in ds['macro']:
        for k in ('duoc_doi', 'duoc_ghi', 'phai_ghi'):
            for s_ in m.get('luat', {}).get(k, []):
                biet.add(MC.dai(s_))
    return biet


def _luat_doc_moi(A, B, ds, man_thu):
    """PH-63: phần tử hiển thị MỚI (ngoài màn thử) chỉ được đọc địa chỉ đã biết — đèn giả đọc ô nhớ lạ là vi phạm."""
    biet, out = _dia_chi_biet(A, ds), {}
    for (sid, pid), vb in B['el'].items():
        if (sid, pid) in A['el'] or sid in man_thu:
            continue
        for k in ('ReadVar', 'VisibleVar', 'InterLockVar'):
            a = _g(vb, k)
            if a in TRONG:
                continue
            try:
                d = MC.dia_chi(a)
                ok_ = MC.trong_dai((d[0], d[1], 1), biet)
            except MC.LoiMacro:
                ok_ = False
            if not ok_:
                out[('doc', sid, pid, k)] = ('PHẦN TỬ mới đọc địa chỉ chưa khai (PH-63)', '%s:%s' % (sid, pid), '%s=%s' % (k, a))
    return out


def _luat_bat_buoc(A, B, ds):
    """PH-64 (chỉ khi kiểm BẢN PHÁT HÀNH, phat_hanh=True): mục có 'bat_buoc' phải ĐÃ được áp — khoá ra đúng giá trị,
    khoá của State ra đúng giá trị, macro đã đổi."""
    vp = []
    # PH-76 (L30): phần tử đã XOÁ theo một mục xoá được duyệt (xoa_phan_tu.pt, hoặc cả màn xoa_man) thì mục bắt buộc của nó không còn
    # đối tượng — không báo "mất phần tử". Lần xoá đó vẫn do luật xoá kiểm riêng (dieu_kien_may); ở đây chỉ bỏ báo trùng.
    xoa_pt = {p for x in ds.get('xoa_phan_tu', []) for p in x.get('pt', [])}
    xoa_man = {str(x['xoa_man']) for x in ds.get('xoa_phan_tu', []) if x.get('xoa_man')}
    cap = _co_noi_bo(ds, None)
    for m in ds['doi_phan_tu']:
        if not m.get('bat_buoc'):
            continue
        for pt in m['pt']:
            sid, pid = pt.split(':')
            vb, va = B['el'].get((sid, pid)), A['el'].get((sid, pid))
            if vb is None:
                if pt not in xoa_pt and sid not in xoa_man:
                    vp.append(('THIẾU thay đổi bắt buộc khi phát hành: mất phần tử (PH-64)', m['ma'], pt))
                continue
            for f, v in m.get('khoa', {}).items():
                if v is not None and not _bang(f, _g(vb, f), v, cap):
                    vp.append(('THIẾU thay đổi bắt buộc khi phát hành (PH-64)', m['ma'], pt, f, _g(vb, f), v))
            for f, v in m.get('trang_thai', {}).items():
                sai = [i for i, st in enumerate(vb['states']) if f in st and v is not None and str(st[f]) != str(v)]
                if sai:
                    vp.append(('THIẾU thay đổi bắt buộc khi phát hành (PH-64)', m['ma'], pt, 'State %s %s' % (sai[:3], f), v))
            for mk in m.get('macro', []):
                if va is not None and va['macros'].get(mk) == vb['macros'].get(mk):
                    vp.append(('THIẾU thay đổi bắt buộc khi phát hành: macro chưa viết lại (PH-64)', m['ma'], pt, mk))
    for m in ds['macro']:
        mk = m['noi'].split('.', 1)[1]
        if m.get('bat_buoc') and A['app'].get(mk) == B['app'].get(mk):
            vp.append(('THIẾU thay đổi bắt buộc khi phát hành: macro chưa viết lại (PH-64)', m['ma'], m['noi']))
    return vp


def so_giao_dien(A, B, ds, nhan=None, man_thu=(), phat_hanh=False, goi=None):
    """Các luật PH-60 … PH-64. Luật hình học và dấu chỉ báo lỗi MỚI so với nguồn (v26 vốn có bao nhiêu thì giữ; màn mới khai ở
    them_man mang theo lỗi sẵn có của màn mẫu — L39)."""
    vp = [('TRÙNG nPartsID trong một màn — vân tay không thấy phần tử thứ hai (PH-62)', x) for x in B['trung'] if x not in A['trung']]
    chep = {}
    for s, m in _man_moi(ds, goi).items():
        if s not in A['scr']:
            chep.setdefault(str(m['nhu_man']), []).append(s)
    bit_mo = {m['bit'] for m in ds.get('den_dang_mo', []) if _dung_goi(m, goi)}        # L47
    for luat in (_luat_hinh, lambda S_: _luat_che(S_, bit_mo), _luat_dau):
        cu = set(luat(A))
        cu |= {(k[0], s) + k[2:] for k in cu if len(k) > 1 and k[1] in chep for s in chep[k[1]]}
        vp += [v for k, v in sorted(luat(B).items(), key=lambda x: str(x[0])) if k not in cu]
    vp += list(_luat_nhan(A, B, nhan, man_thu).values())
    vp += list(_luat_doc_moi(A, B, ds, man_thu).values())
    if phat_hanh:
        vp += _luat_bat_buoc(A, B, ds)
    return vp


def so_chuc_nang(A, B, ds, goi=None, man_thu=(), bang_chung=None):
    """Phần A. Trả (vi_pham, doi_duoc_phep, no_ban_giao)."""
    vp, ok, no = [], [], []
    doi, xoa, xoa_man = _cho_phep(ds)
    xoa_tt = {s: m for m in ds.get('xoa_trang_tri', []) if _dung_goi(m, goi) for s in m['man']}   # ĐNTĐ-21: màn đang dựng lại
    tm = _man_moi(ds, goi)                                   # L39: màn mới đã khai
    cap = _co_noi_bo(ds, goi)                                # L46: coil HMI -> ô gương nội bộ
    # ---- phần tử THÊM (xét trước: điều kiện xoá 'can_co' cần biết mục nào đã có phần tử thay thế)
    da_them = {}
    for (sid, pid), vb in B['el'].items():
        if (sid, pid) in A['el'] or sid in man_thu:
            continue
        key = '%s:%s' % (sid, pid)
        td = _tac_dong(vb)
        if _g(vb, 'Type') in LOAI_HIEN_THI and not td:
            continue                                        # đèn / ô hiển thị / hình, chữ tĩnh: chỉ đọc
        if sid in tm and sid not in A['scr']:
            va = A['el'].get((str(tm[sid]['nhu_man']), pid))
            if va is not None and not _khac_nhau(va, vb):
                ok.append(('thêm theo màn chép', key, tm[sid]['ma']))   # phần tử chép nguyên từ màn mẫu, chức năng giữ hệt
                continue
        hop, ly_do = None, []
        for m in ds['them_phan_tu']:
            if not _dung_goi(m, goi) or sid not in m['man']:
                continue
            l = _khop_mau(A, vb, m, cap)
            if not l:
                hop = m
                break
            ly_do.append('%s: %s' % (m['ma'], '; '.join(l[:3])))
        if hop:
            ok.append(('thêm', key, td, hop['ma']))
            da_them.setdefault(hop['ma'], []).append(key)
        else:
            vp.append(('THÊM phần tử có chức năng ngoài danh sách', key, '%s.%s' % (_g(vb, 'Type'), _g(vb, 'SubType')), td, ly_do[:3]))
    # ---- phần tử CÓ SẴN: mất / đổi
    for (sid, pid), va in A['el'].items():
        key = '%s:%s' % (sid, pid)
        vb = B['el'].get((sid, pid))
        if vb is None:
            if sid in xoa_man and _dung_goi(xoa_man[sid], goi) and sid not in B['scr']:
                ok.append(('xoá', key, xoa_man[sid]['ma']))    # cả màn bị xoá: điều kiện kiểm ở cấp màn (tham chiếu treo)
                continue
            m = xoa.get(key)
            if not (m and _dung_goi(m, goi)):
                if sid in xoa_tt and _trang_tri_thuan(va):     # ĐNTĐ-21: trang trí thuần trên màn đang dựng lại
                    ok.append(('xoá trang trí', key, xoa_tt[sid]['ma']))
                    continue
                vp.append(('MẤT phần tử ngoài danh sách%s' % (' (sai gói)' if m else ''), key, '%s.%s' % (_g(va, 'Type'), _g(va, 'SubType')),
                           _g(va, 'WriteVar') or _g(va, 'ReadVar')))
                continue
            loi, nos = _dieu_kien_xoa(m, sid, pid, A, B, ds, goi, da_them, bang_chung)
            if loi:
                vp.append(('XOÁ phần tử chưa đủ điều kiện', key, m['ma'], loi[:3]))
            else:
                ok.append(('xoá', key, m['ma']))
                no += nos
            continue
        ms = [m for m in doi.get(key, []) if _dung_goi(m, goi)]
        da_dung = {}
        for f in sorted(set(va['kv']) | set(vb['kv'])):
            x, y = va['kv'].get(f), vb['kv'].get(f)
            if x == y:
                continue
            hop = [m for m in ms if f in m.get('khoa', {}) and (m['khoa'][f] is None or _bang(f, y, m['khoa'][f], cap))]
            if hop:
                ok.append(('đổi', key, f, x, y, hop[0]['ma']))
                da_dung[hop[0]['ma']] = hop[0]
            elif f in KHOA_CO and x in cap and str(y) == cap[x]:
                ok.append(('đổi cờ sang ô gương', key, f, x, y, 'L46'))   # đúng cặp Bn -> $9(20+n).0, không cặp nào khác
            else:
                vp.append(('ĐỔI khoá bảo vệ ngoài danh sách', key, f, x, y))
        # đã đổi theo một mục thì MỌI khoá của mục đó phải ra đúng giá trị bắt buộc — kể cả khoá không đổi so với v26
        # (vd khoá B12 đặt mức 1: InterLockLevel của 2:5 trong v26 vốn đã là 1 nên không hiện ra như một khác biệt)
        for m in da_dung.values():
            for f, v in m['khoa'].items():
                if v is not None and not _bang(f, vb['kv'].get(f), v, cap):
                    vp.append(('ĐỔI theo mục %s nhưng khoá chưa đúng giá trị bắt buộc' % m['ma'], key, f, vb['kv'].get(f), v))
        for mk in sorted(set(va['macros']) | set(vb['macros'])):
            if va['macros'].get(mk) == vb['macros'].get(mk):
                continue
            hop = [m for m in ms if mk in m.get('macro', [])]
            luat = hop[0].get('luat_macro', {}).get(mk) if hop else None
            if not hop:
                vp.append(('ĐỔI macro phần tử ngoài danh sách', key, mk))
            elif not luat:
                vp.append(('MACRO phần tử: mục cho phép không có luật nội dung', key, mk, hop[0]['ma']))
            else:
                loi = MC.kiem(luat, va['mac'].get(mk) or [], vb['mac'].get(mk) or [], A['co'])
                (vp.append(('MACRO phần tử sai luật', key, mk, loi[:4])) if loi else ok.append(('đổi macro', key, mk, hop[0]['ma'])))
        if va['states'] != vb['states']:
            if len(va['states']) != len(vb['states']):
                vp.append(('ĐỔI trạng thái ngoài danh sách (số State / Value / Twinkles / khoá bảo vệ)', key, ['số State %d -> %d' % (len(va['states']), len(vb['states']))]))
            else:
                # khoá của State chỉ đổi được khi một mục doi_phan_tu khai ở 'trang_thai' đúng khoá, đúng giá trị mới (vd COL-07: Twinkles -> 0)
                ct = [(i, k_, sa.get(k_), sb.get(k_)) for i, (sa, sb) in enumerate(zip(va['states'], vb['states']))
                      for k_ in sorted(set(sa) | set(sb)) if sa.get(k_) != sb.get(k_)]
                cho = lambda x: [m for m in ms if x[1] in m.get('trang_thai', {}) and (m['trang_thai'][x[1]] is None or str(x[3]) == str(m['trang_thai'][x[1]]))]
                ngoai = [x for x in ct if not cho(x)]
                if ngoai:
                    vp.append(('ĐỔI trạng thái ngoài danh sách (số State / Value / Twinkles / khoá bảo vệ)', key,
                               ['State %d %s: %s -> %s' % x for x in ngoai[:4]]))
                else:
                    ok.append(('đổi trạng thái', key, ['State %d %s: %s -> %s' % x for x in ct[:4]], cho(ct[0])[0]['ma']))
    # ---- màn
    for sid, va in A['scr'].items():
        if sid not in B['scr']:
            m = xoa_man.get(sid)
            (ok.append(('xoá màn', sid, m['ma'])) if m and _dung_goi(m, goi) else vp.append(('MẤT màn', sid)))
            continue
        vb = B['scr'][sid]
        # L33 (ĐNTĐ-45): doi_man = khoá cấp màn được đổi (vd kích thước / toạ độ màn phụ) với ĐÚNG giá trị mới khai trong mục
        dm = [m for m in ds.get('doi_man', []) if _dung_goi(m, goi) and sid in m['man']]
        for f in sorted(set(va['kv']) | set(vb['kv'])):
            if va['kv'].get(f) != vb['kv'].get(f):
                hop = [m for m in dm if f in m['khoa'] and (m['khoa'][f] is None or str(m['khoa'][f]) == str(vb['kv'].get(f)))]
                if hop:
                    ok.append(('đổi khoá cấp màn', sid, f, hop[0]['ma']))
                else:
                    vp.append(('ĐỔI khoá cấp màn', sid, f, va['kv'].get(f), vb['kv'].get(f)))
        if va['macros'] != vb['macros']:
            vp.append(('ĐỔI macro cấp màn', sid, sorted(k for k in set(va['macros']) | set(vb['macros']) if va['macros'].get(k) != vb['macros'].get(k))))
    for sid in B['scr']:
        if sid not in A['scr'] and sid not in man_thu:
            if sid not in tm:
                vp.append(('THÊM màn ngoài danh sách', sid))
                continue
            loi = _kiem_man_moi(A, B['scr'][sid], tm[sid])
            (vp.append(('THÊM màn khác màn mẫu', sid, tm[sid]['ma'], loi[:4])) if loi else ok.append(('thêm màn', sid, tm[sid]['ma'])))
    for s in ds['giu_nguyen']['so_man']:
        if s not in B['man']:
            vp.append(('MẤT màn phải giữ số (R-MOD-08)', s))
    # ---- tham chiếu tới màn không còn (CX-04): GoToScreenID, …ScreenID, DefaultScreen, OPENSCREEN / CLOSESUBSCREEN trong macro
    man_a, man_b = set(A['man']), set(B['man'])
    treo_cu = {r for r in A['tro_man'] if r[2] not in man_a}
    for r in B['tro_man']:
        if r[2] not in man_b and r not in treo_cu and r[0].split(':')[0].replace('màn ', '') not in man_thu:
            vp.append(('THAM CHIẾU tới màn không còn', r[0], r[1], r[2]))
    # ---- mọi mục cấu hình khác (mặc định chặn)
    for sec in sorted(set(A['sec']) | set(B['sec'])):
        if A['sec'].get(sec) == B['sec'].get(sec):
            continue
        cua_man = sec.split('#')[0].partition('@')[2]
        if cua_man and (cua_man in man_thu or (cua_man in xoa_man and cua_man not in B['scr'])):
            continue
        if cua_man in tm and cua_man not in A['scr'] and sec not in A['sec']:
            mau = sec.replace('@%s#' % cua_man, '@%s#' % tm[cua_man]['nhu_man'])
            if A['sec'].get(mau) == B['sec'][sec]:
                ok.append(('thêm mục theo màn chép', sec, tm[cua_man]['ma']))
                continue
        if sec == 'Alarm#1' and sec in A['sec'] and sec in B['sec']:
            cb = [m for m in ds.get('canh_bao_chot', []) if _dung_goi(m, goi)]
            if cb:
                loi, da = _kiem_canh_bao_chot(A['alarm'], B['alarm'], cb[0])
                (vp.append(('CẢNH BÁO: khối [Alarm] đổi ngoài luật canh_bao_chot', cb[0]['ma'], loi[:4])) if loi
                 else ok.append(('thêm dòng cảnh báo chốt', da, cb[0]['ma'])))
                continue
        mc = sorted((m for m in ds.get('muc_cau_hinh', []) if _dung_goi(m, goi) and m['muc'] == sec),
                    key=_goi_sau_cung, reverse=True)                              # L49: mục gói sau cùng thắng
        if mc and sec in B['sec']:
            loi = _kiem_muc_cau_hinh(mc[0], B['sec'][sec])
            (vp.append(('MỤC CẤU HÌNH khác khối đã khai (muc_cau_hinh)', sec, mc[0]['ma'], loi)) if loi
             else ok.append(('đổi mục cấu hình đúng khối đã khai', sec, mc[0]['ma'])))
            continue
        vp.append((('ĐỔI' if sec in A['sec'] and sec in B['sec'] else ('MẤT' if sec in A['sec'] else 'THÊM')) + ' mục cấu hình', sec))
    if A['app_khac'] != B['app_khac']:
        vp.append(('ĐỔI mục Application ngoài macro chung và khoá project đã khai', A['app_khac'], B['app_khac']))
    # ---- macro chung
    for mk in sorted(set(A['app']) | set(B['app'])):
        if A['app'].get(mk) == B['app'].get(mk):
            continue
        noi = 'Application.' + mk
        ms = [m for m in ds['macro'] if m['noi'] == noi and _dung_goi(m, goi)]
        thay = {m.get('thay_muc') for m in ms} - {None}             # L42: mục gói sau khai 'thay_muc' = mục gói trước nó thay hẳn
        ms = [m for m in ms if m['ma'] not in thay]
        if not ms:
            vp.append(('ĐỔI macro chung ngoài danh sách', noi))
            continue
        cu, moi = A['mac_chu'].get(noi), B['mac_chu'].get(noi)
        loi = ['macro không đọc được'] if cu is None or moi is None else MC.kiem(_gop_luat(ms), cu, moi, A['co'])
        (vp.append(('MACRO chung sai luật', noi, loi[:4])) if loi else ok.append(('đổi macro', noi, [m['ma'] for m in ms])))
    for k in PROJECT_KEYS:
        if A['proj'][k] != B['proj'][k]:
            hop = [m for m in ds['cau_hinh'] if _dung_goi(m, goi) and str(m['khoa_project'].get(k)) == str(B['proj'][k])]
            (ok.append(('cấu hình', k, B['proj'][k], hop[0]['ma'])) if hop else vp.append(('ĐỔI khoá project', k, A['proj'][k], B['proj'][k])))
    for pt in ds['giu_nguyen']['khong_khoa_theo_nguon_gas']:
        sid, pid = pt.split(':')
        vb = B['el'].get((sid, pid))
        if vb and _g(vb, 'InterLockVar') not in TRONG and re.search(r'@B13\b|W40015|^\$933\.0$', _g(vb, 'InterLockVar')):
            vp.append(('KHOÁ trống/gió/chân không theo nguồn gas (R-MOD-06)', pt, _g(vb, 'InterLockVar')))
    # ---- luật địa chỉ cho MỌI phần tử của bản sửa (kể cả màn thử)
    for (sid, pid), vb in B['el'].items():
        noi = '%s:%s' % (sid, pid)
        for kk, vv in vb['kv'].items():
            if isinstance(vv, str) and re.search(RX_BIT_TRONG_WORD_LINK, vv):
                # PH-39 (đo: thu-nghiem/AP2/thi_nghiem_ph39.py): DIAScreen KHÔNG dịch ('Element address input error')
                vp.append(('ĐỊA CHỈ bit-trong-word của link Modbus Slave — DIAScreen không dịch (PH-39)', noi, '%s=%s' % (kk, vv)))
        for kl, kv_ in CAP_LINK:
            if _g(vb, kv_) not in TRONG and _g(vb, kl) != '1':
                vp.append(('KHOÁ %s=%s trong khi %s có địa chỉ (v26: luôn 1) (CX-08)' % (kl, _g(vb, kl), kv_), noi, _g(vb, kv_)))
        il = _g(vb, 'InterLockVar')
        if il not in TRONG:
            if not re.fullmatch(K.RX_KHOA_COIL, il):
                vp.append(('KHOÁ LIÊN ĐỘNG không phải coil của link — chưa kiểm chứng (CX-08)', noi, il))
            if _g(vb, 'InterLockLevel') not in ('0', '1') or _g(vb, 'InterLockViewMode') not in ('0', '1'):
                vp.append(('KHOÁ LIÊN ĐỘNG thiếu chiều khoá / chế độ hiện biển cấm (CX-08)', noi, _g(vb, 'InterLockLevel'), _g(vb, 'InterLockViewMode')))
        rv = _g(vb, 'ReadVar') or ''
        if rv in TRONG:
            continue
        la_bit = bool(re.search(RX_DIA_CHI_BIT, rv))
        if _g(vb, 'Type') == '2':                           # đèn: địa chỉ bit <-> MemLen 0 · địa chỉ word <-> MemLen khác 0
            if la_bit != (_g(vb, 'MemLen') == '0'):
                vp.append(('ĐÈN địa chỉ %s nhưng MemLen=%s — DIAScreen không dịch (PH-39)' % ('bit' if la_bit else 'word', _g(vb, 'MemLen')), noi, rv))
        elif la_bit:
            vp.append(('ĐỌC bit ở phần tử không phải đèn — chưa kiểm chứng (PH-39)', noi, rv))
    viet = [(k, v) for k, v in B['el'].items() if _g(v, 'WriteVar') == '{Link2}1@W40023' and k[0] not in man_thu]
    b12 = {'{Link2}1@B12', cap.get('{Link2}1@B12')} - {None}      # L46: ô gương $932.0 là cùng một khoá
    co_b12 = [k for k, v in viet if _g(v, 'InterLockVar') in b12]
    if co_b12 and (len(co_b12) != len(viet) or len({_g(v, 'InterLockVar') for k, v in viet}) != 1):
        vp.append(('KHOÁ đổi chế độ không đồng bộ (R-MOD-04)', ['%s:%s=%s' % (k + (_g(v, 'InterLockVar'),)) for k, v in viet]))
    return vp, ok, no


# ------------------------------------------------------------------ phần B — kiểu
def _chu_cua(st):
    return (W.getstr(st, 'wTextLen0') or ''), (W.getstr(st, 'wTextLen1') or '')


def _cach_ve(el):
    """'anh' = chữ tĩnh 10.6 dạng ảnh chữ · 'chay' = mọi chữ runtime tự vẽ (đèn, nút, ô số, chữ tĩnh UseBMPText=0)."""
    return 'anh' if K.chu_tinh_anh(el) else 'chay'


def _muc_chu(el, st, txt, co, dam, hep):
    """Hộp mực ước lượng (x0, y0, x1, y1) của cả khối chữ + danh sách dòng dài hơn hộp. Mỗi DÒNG CỨNG ('\r\n') đo riêng
    bằng bề rộng đã hiệu chỉnh theo cách vẽ (K.rong_chu); căn giữa của ảnh chữ lệch phải 1 px (luật v7), căn phải hụt 2 px."""
    x0, y0, x1, y1 = K.hop_cua(el)
    wbox, hbox = x1 - x0, y1 - y0
    cach = _cach_ve(el)
    al = int(float(W.getk(st, 'FontAlign') or 33))
    dong = [d for d in txt.split('\r\n')]
    tran, xs = [], []
    for d in dong:
        if len(d) > 1 and K.rong_chu(d, co, dam, hep, cach, True) > wbox:
            tran.append(d)
        bw = K.rong_chu(d, co, dam, hep, cach)
        if al & 1:
            dx = 0
        elif al & 4:                                        # đo AP2: ảnh chữ hụt 2 px · đèn, ô số, nút hụt 1 px · chữ tĩnh vẽ lúc chạy sát mép
            dx = wbox - bw - (2 if cach == 'anh' else (0 if W.getk(el, 'Type') == '10' else 1))
        else:
            dx = (wbox - bw) / 2.0 + (1 if cach == 'anh' else 0)
        xs += [x0 + dx, x0 + dx + bw]
    # chiều dọc: hộp THÂN CHỮ (tâm dòng ± 0,375 cỡ) như kiem_mockup.py ở G1 — không tính nét dưới đường chân và dấu thanh;
    # mực thật gồm cả hai phần đó đo trên ảnh HMIApp (test_v28.py chay: ≥ 2 px)
    cao = (len(dong) - 1) * K.buoc_dong(co) + 0.75 * co
    if al & 16:
        ty = y0 + 3
    elif al & 64:
        ty = y1 - 3 - cao
    else:
        ty = y0 + (hbox - cao) / 2.0
    return (min(xs), ty, max(xs), ty + cao), tran, len(dong)


def kiem_kieu(ini, so_vai, man, ngoai_le):
    vp = []
    for sid in man:
        items = [(bytes(e), [bytes(x) for x in sts]) for e, sts in W.elements_of(ini, str(sid))]
        nen_m = K.nen_man_cua(ini, sid)
        mat_anh = {k_.split(':')[1]: K.mau(v['mat']) for k_, v in so_vai.items() if k_.split(':')[0] == str(sid) and v.get('mat')}
        cham = []
        for idx, (el, sts) in enumerate(items):
            pid = W.getk(el, 'nPartsID')
            key = '%s:%s' % (sid, pid)
            sv = so_vai.get(key, {})
            tp = (W.getk(el, 'Type'), W.getk(el, 'SubType'))
            hop = K.hop_cua(el)
            nen, ly_do, khung = K.nen_duoi_ds(items, idx, nen_m, mat_anh)
            for k_st, st in enumerate(sts):
                if W.getk(st, 'Twinkles') not in ('0', ''):
                    vp.append(('NHẤP NHÁY kiểu Delta = đảo màu, cấm trên màn v28 (R-COL-07, PH-57)', key, 'State %d' % k_st))
                en, vi = _chu_cua(st)
                if not (en or vi) or tp == ('9', '1'):
                    continue
                co = int(float(W.getk(st, 'FontSize0') or 0))
                dam = W.getk(st, 'FontBold') == '1'
                hep0 = 'Narrow' in (W.getk(st, 'FontName0') or '')
                hep1 = 'Narrow' in (W.getk(st, 'FontName1') or W.getk(st, 'FontName0') or '')
                vai = (sv.get('chu_st', {}).get(str(k_st)) or [sv.get('chu')])[0]
                if co not in K.CO_THAT:
                    vp.append(('CỠ không có thật', key, co, en[:20]))
                if co < 16 and vai != 'truc':
                    vp.append(('CỠ < 16', key, co, en[:20]))
                if co == 18 and not dam:
                    vp.append(('CỠ 18 kiểu thường (PH-38)', key, en[:20]))
                anh = K.chu_tinh_anh(el)
                if (hep0 or hep1) and anh:
                    vp.append(('ARIAL NARROW không có tác dụng với chữ tĩnh dạng ảnh (PH-41)', key, en[:20]))
                elif (hep0 and not LY.hep_duoc(en)) or (hep1 and not LY.hep_duoc(vi)):
                    vp.append(('ARIAL NARROW cho chữ có dấu (PH-37)', key, vi[:20]))
                mau_chu = K.hex_mau(W.getk(st, 'FontColor') or 0)
                mau_tk = (sv.get('chu_st', {}).get(str(k_st)) or [None, sv.get('mau')])[1]
                if mau_chu in DO and mau_tk not in MIEN_DO:
                    vp.append(('CHỮ ĐỎ ngoài lỗi/dừng/kênh ET (D1)', key, en[:20]))
                if tp == ('10', '6') and W.getk(el, 'SmoothFont') == '1':
                    tu = K.mat_cua(el, sts)
                    if tu not in (None, 'anh'):
                        nen, ly_do = tu, 'tự sơn mặt'
                    if anh:                                         # ảnh chữ: dải nền sơn bằng FgColor (PH-40)
                        if nen is None:
                            vp.append(('CHỮ MƯỢT không có một màu nền', key, ly_do))
                        else:
                            lech = [k_ for k_ in K.FILLK if K.hex_mau(W.getk(st, k_) or 0) != nen]
                            if lech:
                                vp.append(('MÀU DẢI NỀN chữ mượt ≠ màu nền dưới (PH-40)', key, lech, nen, ly_do))
                    nen_chu = nen
                else:
                    mat = (sv.get('mat_st', {}) or {}).get(str(k_st)) or sv.get('mat')
                    nen_chu = K.mau(mat) if mat else nen
                if nen_chu:
                    tp_ = T.tuong_phan(mau_chu, nen_chu)
                    nguong = 3.0 if (co >= 24 or (co >= 19 and dam)) else 4.5
                    if tp_ < nguong:
                        vp.append(('TƯƠNG PHẢN %.2f < %.1f' % (tp_, nguong), key, en[:20], mau_chu, nen_chu))
                if not co or tp[0] in ('5', '6'):
                    continue
                al = int(float(W.getk(st, 'FontAlign') or 33))
                if tp[0] == '1' and not (al & 32):
                    vp.append(('CHỮ NÚT căn trên/dưới chạm viền (PH-44)', key, en[:20]))
                tu_mat = sv.get('mat') or sv.get('mat_st') or sv.get('vai') == 'mat-ket-noi'
                fr = hop if tu_mat else khung
                for txt, hep_ in ((en, hep0), (vi, hep1)):
                    if not txt:
                        continue
                    if '\n' in txt.replace('\r\n', '') or '\r' in txt.replace('\r\n', ''):
                        vp.append(('XUỐNG DÒNG không phải \\r\\n (PH-42)', key, txt[:24]))
                        continue
                    (ax0, ay0, ax1, ay1), tran, so_dong = _muc_chu(el, st, txt, co, dam, hep_)
                    if tran:
                        vp.append(('CHỮ DÀI HƠN HỘP — Delta ngắt giữa từ (PH-42)', key, tran[0][:24], hop[2] - hop[0]))
                        continue
                    if (so_dong - 1) * K.buoc_dong(co) + co > hop[3] - hop[1] + 2:
                        vp.append(('CHỮ %d dòng cao hơn hộp %d px (PH-42)' % (so_dong, hop[3] - hop[1]), key, txt[:24]))
                    le = min(ax0 - fr[0], fr[2] - ax1)
                    mien = [x for x in ngoai_le.get('le_chu', []) if x['vai'] == sv.get('vai') and x['chu'] == txt and le >= x['toi_thieu']]
                    if le < 8 - 0.5 and not mien:
                        vp.append(('LỀ CHỮ %.1f px < 8 (R-QA-04)' % le, key, txt[:24]))
                    led = min(ay0 - fr[1], fr[3] - ay1)
                    if led < 4 - 0.5:
                        vp.append(('LỀ DỌC %.1f px < 4 (R-QA-04)' % led, key, txt[:24]))
            if tp[0] in ('1', '6') or tp == ('9', '1') or W.getk(el, 'GoToScreenID') not in TRONG + ('0',):
                hanh_dong = W.getk(el, 'WriteVar') or W.getk(el, 'GoToScreenID') or key
                cham.append((hop, key, hanh_dong, sv.get('vai'), W.getk(el, 'VisibleVar') not in TRONG))
            if tp == ('10', '2') and min(hop[2] - hop[0], hop[3] - hop[1]) <= 1 and sts and W.getk(sts[0], 'BorderStyle') in ('0', '', None):
                vp.append(('HÌNH 10.2 rộng/cao 1 px không viền — runtime không vẽ (PH-49)', key, hop))
            if tp == ('9', '1'):
                dai = (hop[0], hop[1], hop[2], hop[1] + 40)
                for j, (ej, _) in enumerate(items):
                    hj = K.hop_cua(ej)
                    # lớp trong của khối hai lớp (Kit.khoi, ĐNTĐ-36) xét bằng hộp lớp ngoài: thẻ nền chứa trọn đồ thị không tính
                    if j != idx and K.giao(hj, dai) and not K.chua(K._khung_hai_lop(items, j, hj), hop):
                        vp.append(('PHẦN TỬ trong dải 40 px của đồ thị (ĐNTĐ-09)', key, W.getk(ej, 'nPartsID')))
        for hop, key, hd, vai, _an_hien in cham:
            w, h = hop[2] - hop[0], hop[3] - hop[1]
            san = ngoai_le.get('o_cham', {}).get(vai, K.LUOI['o-cham'])
            if min(w, h) < san:
                vp.append(('Ô CHẠM %dx%d < %d' % (w, h, san), key, vai))
        for i in range(len(cham)):
            for j in range(i + 1, len(cham)):
                a, b = cham[i], cham[j]
                if a[2] == b[2]:
                    continue                                   # cùng hành động = một vùng chạm (luật X6)
                if a[4] and b[4]:
                    continue                                   # ĐNTĐ-25 (L28): hai ô CÙNG có ẩn/hiện theo coil thay nhau hiện ở một chỗ
                                                               # (gió B10 / áp hút B11 của v26) — như luật PH-61 của phần C
                dx = max(a[0][0] - b[0][2], b[0][0] - a[0][2], 0)
                dy = max(a[0][1] - b[0][3], b[0][1] - a[0][3], 0)
                khe = max(dx, dy) if (dx == 0 or dy == 0) else (dx * dx + dy * dy) ** 0.5
                if K.giao(a[0], b[0]):
                    vp.append(('HAI Ô CHẠM chồng nhau', a[1], b[1]))
                    continue
                san = min(ngoai_le.get('khe', {}).get(a[3], K.LUOI['khe-cham']), ngoai_le.get('khe', {}).get(b[3], K.LUOI['khe-cham']))
                if khe < san:
                    vp.append(('KHE %.0f px < %d' % (khe, san), a[1], b[1]))
    return vp


NGOAI_LE = {   # ngoại lệ đã duyệt ở G1 (STYLEGUIDE §9; ĐNTĐ-14)
    'o_cham': {'o-ten-ho-so': 44,                                      # ABW-03
               'gieng-day': 56, 'cong-tac-cham': 56, 'nut-the': 56},   # ABW-04 (L32, ĐNTĐ-39): màn cài đặt dày 3×3 — STYLEGUIDE §2 ≥ 56 px
    'khe': {'do-thi': 8, 'gieng-nguong': 8},                            # ABW-02
    'le_chu': [{'vai': 'nhan-dieu-huong', 'chu': 'Cảnh báo', 'toi_thieu': 5.5}],   # ĐNTĐ-14 (đo trên mockup: 6 px)
}


def chay(nguon, ban, goi=None, man_thu=(), kieu=(), ra=None, bang_chung=None, phat_hanh=False):
    A, _ = chup(nguon)
    B, ini_b = chup(ban)
    ds = json.load(open(DS_CHO_PHEP, encoding='utf-8'))
    nhan = json.load(open(DS_NHAN, encoding='utf-8')) if os.path.exists(DS_NHAN) else {}
    vp, ok, no = so_chuc_nang(A, B, ds, goi, man_thu, bang_chung)
    vp += so_giao_dien(A, B, ds, nhan, man_thu, phat_hanh, goi)
    if phat_hanh:                                           # PH-67: bản phát hành — MỌI màn có thay đổi (kể cả chỉ đổi màu) phải qua kiểm kiểu
        kieu = tuple(dict.fromkeys(tuple(kieu) + tuple(sid for sid in B['man'] if A['scr_raw'].get(sid) != B['scr_raw'].get(sid))))
    so_vai = {}
    if os.path.exists(ban + '.v28.json'):
        so_vai = json.load(open(ban + '.v28.json', encoding='utf-8')).get('so_vai', {})
    vk = kiem_kieu(ini_b, so_vai, kieu, NGOAI_LE) if kieu else []
    for lang, chuoi, ds_ in K.xung_dot_anh_chu(ini_b):      # PH-43: ảnh chữ dùng chung nhưng khác căn lề
        vk.append(('ẢNH CHỮ dùng chung, khác căn lề (PH-43)', 'lang %d' % lang, chuoi[:24], ds_[:4]))
    raw = re.findall(rb'\r\n(\w*Color\d*)=#', ini_b)
    if raw:
        vp.append(('MÀU GHI THÔ #RRGGBB', len(raw)))
    late = sum(1 for sid in W.screen_ids(ini_b) for _e, sts in W.elements_of(ini_b, str(sid)) for st in sts
               if 0 <= st.find(b'\r\nPictureAlign=') < st.find(b'\r\nPIB Name='))
    if late:
        vp.append(('KHOÁ ẢNH SAU PictureAlign', late))
    kq = {'nguon': os.path.basename(nguon), 'nguon_sha256_16': A['sha'], 'ban': os.path.basename(ban), 'ban_sha256_16': B['sha'], 'goi': goi,
          'man_thu': list(man_thu), 'kieu': list(kieu), 'vi_pham_chuc_nang': vp, 'vi_pham_kieu': vk, 'doi_duoc_phep': ok,
          'no_ban_giao': no, 'so_phan_tu': (len(A['el']), len(B['el']))}
    if ra:
        json.dump(kq, open(ra, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    return kq


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]

    def opt(k, d=None):
        return a[a.index(k) + 1] if k in a else d
    r = chay(a[0], a[1], goi=opt('--goi'), man_thu=tuple(x for x in (opt('--man-thu') or '').split(',') if x),
             kieu=tuple(x for x in (opt('--kieu') or '').split(',') if x), ra=opt('--json'), bang_chung=opt('--bang-chung'),
             phat_hanh='--phat-hanh' in a)
    print('phần tử nguồn/sửa: %s | đổi được phép: %d | VI PHẠM chức năng: %d | vi phạm kiểu: %d | nợ bàn giao: %d' % (
        r['so_phan_tu'], len(r['doi_duoc_phep']), len(r['vi_pham_chuc_nang']), len(r['vi_pham_kieu']), len(r['no_ban_giao'])))
    for v in (r['vi_pham_chuc_nang'] + r['vi_pham_kieu'])[:60]:
        print('  ', v)
    for v in r['no_ban_giao']:
        print('   NỢ', v)
    sys.exit(1 if (r['vi_pham_chuc_nang'] or r['vi_pham_kieu']) else 0)
