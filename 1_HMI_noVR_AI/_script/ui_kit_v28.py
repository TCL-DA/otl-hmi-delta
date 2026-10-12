# -*- coding: utf-8 -*-
"""BỘ THÀNH PHẦN v28 — Kit v2 cho HMI OTL-30A v28 (AP2, 04/10/2026). Bản RIÊNG của v28: không sửa ui_kit.py (v27, DG1).

Một nguồn số (đóng băng ở cổng G1 — đổi phải qua ĐNTĐ):
  token  -> thiet-ke/tokens.json        màu, cỡ chữ có thật, lưới, bo
  toạ độ -> _script/v28_layout.py, L    (không gõ lại toạ độ bằng tay — sổ tay AP2 bước 3d)
  icon   -> thiet-ke/icons/<tên>_<cỡ>_<màu>.png (nét 2 px; làm phẳng lên màu ô vì Delta không trộn alpha)

Luật đã đo được gói vào hàm, không phải nhớ:
  · chỉ dùng cỡ chữ có thật (T-FONT, T-FONT4); cỡ 18 chỉ kiểu đậm (PH-38); tối thiểu 16, trừ vai 'truc' (ABW-01)
  · chữ đổi theo ngôn ngữ không bao giờ nằm trong ảnh (TK5)
  · ElementSmoothFont=1 cấp project làm mượt số, ô nhập, nút (T2/T3, T-BTN) · nút chữ vẽ lúc chạy: UseBMPText=0
  · CHỮ TĨNH 10.6 có HAI cách vẽ (đo AP2 05/10/2026, thu-nghiem/AP2/thi_nghiem_chu.py · _font.py · _rt.py):
      'anh'  (UseBMPText=1, SmoothFont=1 — đúng R-TXT-02 của hồ sơ Rev 5): DIAScreen dựng ẢNH CHỮ lúc biên dịch
             - dải nền của ảnh chữ sơn bằng FgColor (KHÔNG phải BgColor — PH-40) -> kit đặt cả 6 khoá màu = màu nền dưới
             - kiểu thường cỡ 16 chỉ 2 màu (không khử răng cưa), rộng hơn PIL 7–10 %; kiểu đậm 16 màu, hẹp hơn 3 %
             - 'Arial Narrow' và FontRatio KHÔNG có tác dụng (PH-41)
             - các chữ trùng chuỗi + kiểu dùng CHUNG một ảnh chữ, ảnh mang căn lề của chữ đầu tiên (PH-43)
             - căn giữa lệch phải 1 px (luật v7) -> kit dời hộp 1 px
      'chay' (UseBMPText=0 — đề nghị ĐNTĐ-15): runtime tự vẽ như đèn và ô số
             - khử răng cưa thật (23–50 màu), không có dải nền, bề rộng 0,91–0,98 PIL (khớp mockup)
             - Arial Narrow CÓ tác dụng (chỉ chuỗi Latin-1 — PH-37); đường chân chữ thẳng hàng với ô số
             - chưa kiểm trên panel thật (E3) — cùng nhóm rủi ro với chữ nút và ô số, chờ AP0-P
  · cả hai cách: chữ dài hơn hộp bị ngắt THEO KÝ TỰ (giữa từ); xuống dòng cứng là '\r\n' ('\n' không ngắt) (PH-42)
    -> kit tự ngắt ở dấu cách và từ chối dòng có CẬN TRÊN bề rộng vượt giới hạn dòng, kể cả chuỗi đã có '\r\n' (CX-07)
  · khoá mới chèn ngay trước 'antialiasing=' (DG5) · đổi ảnh phải sửa cả PictureOffset (PH-23)
  · viền 10.2 luôn 1 px liền (AP0) -> viền dày hơn và mặt nút nhiều trạng thái vẽ bằng ảnh PIL 4×
  · khoá liên động (khoa): chỉ coil của link; luôn ghi đủ InterLockLink=1 · InterLockVar · InterLockLevel · InterLockViewMode
    đúng thứ tự v26 rồi đọc lại (CX-08); mức 0 = khoá khi coil = 1. co_khoa() = khoá đang có hiệu lực
Sửa sau review G2 của Codex (05/10/2026):
  · khoá CHƯA có trong phần tử không bao giờ được nối vào cuối khối (W.setk làm vậy — khoá rơi sau thân macro, thiếu khoá
    Link đi kèm): set_prop / copy_element từ chối; dat_doc() chèn đủ ReadMemType · ReadLink · ReadVar (PH-54)
  · chot(): trả lại mục phụ của màn ([AuxKeyElement] rỗng ở màn 1 và 30) mà W._rebuild_screen bỏ mất (PH-52)
  · màn có CẢ ảnh chữ mượt LẪN một State mang Twinkles=1 (kể cả khi State đó không hiện) thì HMIApp vẽ nhoè cả màn: nét khung
    đồ thị 1 px đen thành 2 hàng xám, mép số đổi (PH-58, thu-nghiem/AP2/thi_nghiem_ph58.py). Chỉ một trong hai thì nét sắc
    -> thêm lý do cấm Twinkles trên màn v28 (PH-57) và thêm một rủi ro của cách 'anh'
Kit ghi kèm sổ vai trò <bản ra>.v28.json để ui_guard2.py kiểm theo vai (cỡ chữ, ngoại lệ ABW/ĐNTĐ).
"""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import server  # noqa: E402,F401  (đăng ký thêm OPS: pic_add, el_set_picture, el_import, macro_write…)
import dpa_writer as W  # noqa: E402
import dpa_picbank as PB  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import v28_layout as LY  # noqa: E402  (bảng toạ độ L + đo bề rộng chữ bằng PIL)

HMI = 'F:/Project/113_HMI/1_HMI_noVR_AI'
HS = HMI + '/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc'
TK = HS + '/thiet-ke'
SRC = HMI + '/OTL-30A-AI-1002-v26.dpa'
SRC_SHA = '7351ef51786ad029'
ANH_OUT = HMI + '/Assets/261004_v28-kit'           # ảnh nhỏ cần để dựng (mặt nút, icon đã làm phẳng)

TOK = json.load(open(TK + '/tokens.json', encoding='utf-8'))
MAU = TOK['mau']
CO_THAT = sorted(int(k) for k in TOK['co-that'])
LUOI, BO = TOK['luoi'], TOK['bo']
L = LY.L

VAI = {   # vai chữ -> (cỡ, đậm) — STYLEGUIDE §3
    'pv': (48, 1), 'so-the': (32, 1), 'tieu-de': (24, 1), 'nut': (18, 1),
    'nhan': (16, 0), 'nhan-dam': (16, 1), 'truc': (12, 0),
}
CAN = {'l': 33, 'c': 34, 'r': 36, 'tl': 17, 'tc': 18, 'tr': 20, 'bl': 65, 'bc': 66, 'br': 68}
MAU_DO = ('#C62828', '#D32F2F')                    # đỏ lỗi / đỏ thương hiệu — chỉ cho lỗi, dừng, kênh ET (D1)
MAU_THE = {'khoi': ('2', '20'), 'chu': ('2', '27'), 'so': ('2', '26'), 'chu-an': ('2', '138'),   # mẫu (màn, nPartsID) trong v26
           'den': ('2', '36'), 'anh': ('2', '52')}                 # đèn 2.1 hai trạng thái · hình 10.2 mang ảnh
BIEN_CAM = 38                                          # biển cấm của Delta khi khoá liên động: 38×38 px, giữa phần tử (đo AP2)
FD = ('C:/ProgramData/Delta Industrial Automation/DIAStudio/DIAScreen 1.8/ScrEditApp/Example/1/'
      'Example2_Full_Element_Demo/Full_Element_Demo.dpa')      # ví dụ Delta: Pie 13.2 ở màn 12 phần tử 16 (T-ARC)


FILLK = ('FgColor', 'BgColor', 'FgFillColor', 'FgFillEndColor', 'FgFillStopColor0', 'FgFillStopColor1')
# Bề rộng mực THẬT / LY.rong (PIL) — đo AP2: 57 chữ tĩnh dạng ảnh trên bản biên dịch; đèn, ô số, chữ tĩnh vẽ lúc chạy trên HMIApp
HS_RONG = {'anh': {'tb': (1.08, 0.97), 'max': (1.11, 1.06)},      # (thường, đậm): thường 1,00…1,105 · đậm cỡ 16: 0,89…0,98; cỡ 18–24: tới 1,053
           'chay': {'tb': (0.95, 0.97), 'max': (1.0, 1.0)}}        # 0,91…0,98 -> PIL là cận trên


class LoiKit(Exception):
    pass


def rong_chu(s, co, dam=0, hep=0, cach='chay', tran=False):
    """Bề rộng mực của MỘT dòng chữ trên runtime (px). cach: 'anh' = chữ tĩnh dạng ảnh · 'chay' = chữ vẽ lúc chạy
    (đèn, ô số, nút UseBMPText=0, chữ tĩnh UseBMPText=0). tran=True: cận trên (để chắc chắn không bị ngắt giữa từ)."""
    hs = HS_RONG[cach]['max' if tran else 'tb'][1 if dam else 0]
    if tran and dam and cach == 'anh' and co <= 16:
        hs = 1.0                                             # ảnh chữ đậm cỡ 16 chưa bao giờ rộng hơn PIL (20 mẫu đo)
    if tran and dam and cach == 'chay' and FONT_UI != 'Arial':
        # Noto Sans đậm vẽ lúc chạy (đo HMIApp 08/10, thi_nghiem_noto_ngat.py): Delta ngắt dòng khi hộp < PIL + 1 ('Charge'),
        # + 3 ('Tray discharge'), + 4 ('FCs °C' — chủ máy chụp màn 2); số đậm cỡ 48 rộng 1,07 × PIL. Noto thường hẹp hơn PIL ~10 %.
        # Mô hình phủ cả 4 mẫu: 1,03 × PIL + 1, thêm 2 px khi có '°'; cỡ ≥ 24: 1,08 × PIL + 1
        return LY.rong(s, co, dam, 1 if hep else 0) * (1.08 if co >= 24 else 1.03) + 1 + (2 if '°' in s else 0)
    return LY.rong(s, co, dam, 1 if hep else 0) * hs + (1 if tran else 0)


FONT_UI = 'Arial'          # font chữ của giao diện; đổi bằng dung_font() TRƯỚC khi dựng (mặc định Arial = bản cũ dựng lại y hệt)
HS_DONG = 1.15             # bước dòng / cỡ: Arial vẽ lúc chạy 16 -> 18–19 px


def dung_font(ten):
    """08/10/2026 (chủ máy: font 'méo mó, chưa đẹp' -> chọn Noto Sans + chỉnh bố cục, giữ chữ ≥ 16): 'Noto Sans' đo bằng
    NotoSans-Regular/Bold (không có bản hẹp: hep = thường), bước dòng 1,375 (đo panel thật T-FONT5: cỡ 16 -> 22 px)."""
    global FONT_UI, HS_DONG
    if ten == 'Noto Sans':
        LY.FNT.update({(0, 0): 'NotoSans-Regular.ttf', (0, 1): 'NotoSans-Bold.ttf',
                       (1, 0): 'NotoSans-Regular.ttf', (1, 1): 'NotoSans-Bold.ttf'})
        HS_RONG['chay'] = {'tb': (1.0, 1.0), 'max': (1.0, 1.0)}      # chưa đo hệ số runtime của Noto: lấy PIL làm chuẩn
        FONT_UI, HS_DONG = ten, 1.375
        L.update(BO_CUC_NOTO)
        VAI['tieu-de'] = (22, 1)      # Noto 22 đậm ≈ Arial 24 (chữ thường Noto cao hơn); tiêu đề dài nhất 346 px vừa ô
    elif ten != 'Arial':
        raise LoiKit('font %r chưa có số đo' % ten)


# Noto Sans rộng hơn Arial ~10 % và không có bản hẹp: các chỗ chật dàn lại (tổng bề rộng giữ nguyên) + vài nhãn ngắn hơn.
# Hàng mốc màn 2 (710 px): Noto cần ~758 px với bố cục cũ -> Nạp 68 -> 80 ('Charge' đậm 58 px + chấm), TP 68 -> 64,
# DE / FCs 156 -> 146 ('‹ Threshold' 86 px -> '‹ Set', như 'Set 200' của cột Nạp), DEV / Xả 70 -> 72; giếng ngưỡng giữ 70 (ô chạm).
BO_CUC_NOTO = {
    'moc.nap': (130, 8, 210, 78), 'moc.tp': (210, 8, 274, 78),
    'moc.de': (274, 8, 417, 78), 'moc.de.gieng': (278, 8, 348, 78),          # 08/10: FCs lấn 3 px — 'FCs °C' đậm đo HMIApp cần 54 px
    'moc.fcs': (417, 8, 566, 78), 'moc.fcs.gieng': (421, 8, 491, 78),
    'moc.dev': (566, 8, 638, 78), 'moc.xa': (638, 8, 710 + 8, 78),
}
CRLF = chr(13) + chr(10)
NHAN_NOTO = {'Profile invalid': ('Bad profile', 'Hồ sơ lỗi'),       # 'Profile error' đậm 101 px > 100 px (ô 106 mặt đặc, đệm 3 + 3)
             'Settings · Doors, gas correction': ('Settings · Doors, gas offset', 'Cài đặt · Mở cửa, bù gas'),   # tiêu đề 22 đậm: 353 > 346
             '‹ Threshold': ('‹ Set', '‹ Đặt'),
             'Actual': ('Act.', 'Thực'),                                      # ô ± 116 px: 'Actual -250 Pa' hết lề -> cặp Set / Act.
             'Gas will shut off': ('Gas shuts off', 'Gas sẽ tắt'),             # nút Start 158 px: chấm + câu ≤ 114 px
             'Gas stays ON': ('Gas stays ON', 'Gas vẫn bật'),
             'Settings · Charge, smoke, destoner': ('Settings · Charge, destoner', 'Cài đặt · Nạp, khói, tách đá'),
             'Afterburner': ('After-' + CRLF + 'burner', 'Buồng' + CRLF + 'đốt khói'),    # dock 2 dòng, mỗi dòng ≤ 80 px
             # 09/10 panel thật: 'command' / 'discharge' sát viền nút 2 px — chủ máy chọn chữ ngắn
             'Gas' + CRLF + 'command': ('Gas' + CRLF + 'valve', 'Lệnh gas'),
             'Tray' + CRLF + 'discharge': ('Tray' + CRLF + 'door', 'Mở cửa' + CRLF + 'xả khay'),
             'Cooling' + CRLF + 'fan': ('Cooling' + CRLF + 'fan', 'Quạt làm' + CRLF + 'nguội'),
             # thẻ công tắc màn 25 (chữ mô tả 174 × 52 px = 2 dòng): 'Không chờ tín hiệu lửa;' 175 px -> 3 dòng
             'No flame signal wait;' + CRLF + 'gas limit max. 50 %': ('No flame signal wait;' + CRLF + 'gas limit max. 50 %',
                                                                    'Bỏ chờ tín hiệu lửa;' + CRLF + 'trần gas tối đa 50 %'),
             'Locked by controller': ('Locked by controller', 'Bộ điều khiển khoá'),   # dải 182 × 38 px: một dòng
             'Batch running': ('Batch active', 'Đang có mẻ'),            # lý do khoá nút chế độ: ô 104 px, Noto 108 px
             # thẻ công tắc PC/app màn 1 (174 × 52): 'drum when not on auto' 181 px -> 3 dòng
             'PC/app drives gas, air,' + CRLF + 'drum when not on auto': ('PC/app drives gas,' + CRLF + 'air, drum if not Auto',
                                                                         'PC/app cầm gas, gió,' + CRLF + 'trống khi không Auto')}


def nhan(en, vi):
    """Nhãn theo font đang dựng: Noto Sans dùng bản ngắn ở chỗ chật (NHAN_NOTO), Arial giữ nguyên."""
    return NHAN_NOTO.get(en, (en, vi)) if FONT_UI != 'Arial' else (en, vi)


def buoc_dong(co):
    """Bước dòng của chữ nhiều dòng (đo: cỡ 16 -> 18 px ảnh chữ, 18–19 px vẽ lúc chạy; Noto Sans 22 px)."""
    return int(round(co * HS_DONG))


SO_KIT = set()     # (màn, nPartsID) ô số mà nơi gọi đã đặt hộp theo số thực tế (P.o_so) — ui_font.doi không hạ cỡ theo mẫu '888…'
GOM_LOI = os.environ.get('OTL_GOM_LOI') == '1'    # 08/10: 1 = gom mọi chỗ chữ tràn của cả lượt dựng vào LOI_GOM (không dừng ở lỗi đầu)
LOI_GOM = []


def loi_chu(thong_bao, sid=None):
    """Chữ không vừa hộp: mặc định LoiKit; OTL_GOM_LOI=1 thì ghi lại (kèm hàm + dòng nơi gọi) rồi dựng tiếp. Bản gom KHÔNG được
    dùng làm bản phát hành — ui_r0 dừng trước khi ghi nếu LOI_GOM khác rỗng."""
    if not GOM_LOI:
        raise LoiKit(thong_bao)
    import traceback
    noi = [f for f in traceback.extract_stack()[:-1] if not f.filename.endswith(('ui_kit_v28.py', 'ui_parts_v28.py'))]
    goi = noi[-1] if noi else None
    LOI_GOM.append({'man': sid, 'noi': '%s:%d %s' % (os.path.basename(goi.filename), goi.lineno, goi.name) if goi else '?',
                    'loi': thong_bao})


def ngat_dong(s, co, dam, rong_hop, cach='chay', hep=0, rong_dong=None):
    """Chia chuỗi thành các DÒNG CỨNG tại dấu cách (Delta tự ngắt theo ký tự, giữa từ — PH-42). Chỗ '\r\n' có sẵn được giữ.
    GIỚI HẠN của một dòng = min(rong_dong, hộp); rong_dong = bề rộng mực tối đa nơi gọi đòi (vd ô 88 px trừ lề 8 + 8 = 72),
    mặc định = hộp. So bằng CẬN TRÊN của bề rộng mực (rong_chu(…, tran=True)) ở MỌI nhánh, kể cả chuỗi đã có '\r\n' (CX-07,
    review G2): dòng còn vượt thì ngắt tiếp ở dấu cách; một từ vẫn vượt -> LoiKit — đổi chữ, đổi bố cục, hoặc nơi gọi khai rõ
    một giới hạn khác. Không tự hạ cỡ chữ, không tự nới lề."""
    if '\n' in s.replace('\r\n', '') or '\r' in s.replace('\r\n', ''):
        raise LoiKit('xuống dòng cứng phải là \\r\\n (đo AP2: \\n đứng một mình không ngắt dòng): %r' % s)
    muc = rong_hop if rong_dong is None else min(rong_dong, rong_hop)   # đo AP2: chữ rộng đúng bằng hộp ('Lệnh gas' 72 px) chưa bị ngắt
    dong = []
    for khuc in s.split('\r\n'):
        cur = ''
        for tu in khuc.split(' '):
            thu = (cur + ' ' + tu) if cur else tu
            if cur and rong_chu(thu, co, dam, hep, cach, True) > muc:
                dong.append(cur)
                cur = tu
            else:
                cur = thu
        dong.append(cur)
    for d in dong:
        if len(d) > 1 and rong_chu(d, co, dam, hep, cach, True) > muc:     # một ký tự thì không có gì để ngắt
            loi_chu('dòng %r rộng tới %d px > giới hạn %d px (hộp %d px): Delta ngắt GIỮA TỪ (PH-42) hoặc lề chữ thiếu '
                         '(R-QA-04) — đổi chữ, đổi bố cục, hoặc nơi gọi khai rõ giới hạn khác'
                         % (d, rong_chu(d, co, dam, hep, cach, True), muc, rong_hop))
    return dong


def chu_tinh_anh(el):
    """True nếu phần tử là chữ tĩnh 10.6 vẽ bằng ẢNH CHỮ (UseBMPText khác 0)."""
    return (W.getk(el, 'Type'), W.getk(el, 'SubType')) == ('10', '6') and W.getk(el, 'UseBMPText') != '0'


def xung_dot_anh_chu(ini):
    """PH-43 (đo AP2, biến thể H0–H2): DIAScreen dùng CHUNG một ảnh chữ cho các chữ tĩnh dạng ảnh trùng chuỗi + font +
    cỡ + đậm + màu dải; ảnh mang căn lề của chữ ĐẦU TIÊN nên chữ căn khác bị lệch (tới 9 px). Trả danh sách nhóm chữ
    mượt trùng nhau mà KHÁC FontAlign: [(ngôn ngữ, chuỗi, [(màn, nPartsID, căn)])]."""
    nhom = {}
    for sid in W.screen_ids(ini):
        for el, sts in W.elements_of(ini, str(sid)):
            if not (chu_tinh_anh(el) and W.getk(el, 'SmoothFont') == '1' and sts):
                continue
            st = sts[0]
            for lang in (0, 1):
                try:
                    t = W.getstr(st, 'wTextLen%d' % lang)
                except Exception:  # noqa: BLE001
                    t = None
                if not t:
                    continue
                key = (lang, t, W.getk(st, 'FontName%d' % lang), W.getk(st, 'FontSize%d' % lang), W.getk(st, 'FontBold'), W.getk(st, 'FgColor'))
                nhom.setdefault(key, []).append((str(sid), W.getk(el, 'nPartsID'), W.getk(st, 'FontAlign')))
    return [(k_[0], k_[1], v) for k_, v in nhom.items() if len(set(x[2] for x in v)) > 1]


def hex_mau(v):
    """Màu trong .dpa (COLORREF = 0x00BBGGRR, hoặc '#RRGGBB' chưa đổi) -> '#RRGGBB'."""
    v = str(v).strip()
    if v.startswith('#'):
        return v.upper()
    n = int(float(v)) & 0xFFFFFF
    return '#%02X%02X%02X' % (n & 255, (n >> 8) & 255, (n >> 16) & 255)


def mau(x):
    return MAU.get(x, x)


def hop_cua(el):
    x, y = int(float(W.getk(el, 'X') or 0)), int(float(W.getk(el, 'Y') or 0))
    return (x, y, x + int(float(W.getk(el, 'Width') or 0)), y + int(float(W.getk(el, 'Height') or 0)))


def giao(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def chua(a, b):
    return a[0] <= b[0] and a[1] <= b[1] and a[2] >= b[2] and a[3] >= b[3]


def kiem_co(co, dam, vai):
    """Từ chối cỡ chữ không có thật, dưới 16 (trừ trục) và cỡ 18 kiểu thường."""
    if co not in CO_THAT:
        raise LoiKit('cỡ %d không có thật trên panel (có: %s)' % (co, CO_THAT))
    if co < 16 and vai != 'truc':
        raise LoiKit('cỡ %d < 16 cho vai %s (chỉ trục đồ thị được cỡ 12 — ABW-01)' % (co, vai))
    if co == 18 and not dam:
        raise LoiKit('cỡ 18 kiểu thường trông như đậm trên panel (T-FONT4, PH-38): dùng 18 đậm, 16 hoặc 20 thường')


def mat_cua(el, sts):
    """Màu MẶT phần tử sơn ở State 0: '#RRGGBB', 'anh' nếu có ảnh, None nếu trong suốt (luật runtime đo ở v7)."""
    st = sts[0] if sts else b''
    if W.getk(st, 'Picture Name'):
        return 'anh'
    style = W.getk(el, 'Style')
    if style in ('3', '32768', '259'):
        return None
    tp = (W.getk(el, 'Type'), W.getk(el, 'SubType'))
    if tp == ('10', '2') and W.getk(st, 'FillStyle') not in ('1',):
        return None
    for k in ('FgFillColor', 'BgFillColor', 'BgColor'):
        v = W.getk(st, k)
        if v not in ('', None):
            return hex_mau(v)
    return None


def nen_duoi_ds(items, idx, nen_man, mat_anh=None):
    """Màu sơn ngay dưới hộp phần tử idx trong danh sách (el, sts) của một màn: duyệt các phần tử vẽ TRƯỚC nó (chỉ số
    nhỏ hơn) từ trên xuống. Trả (màu '#RRGGBB' hoặc None, lý do, hộp khung chứa). None khi phần tử dưới chỉ chồng một
    phần hoặc là ảnh — không có một màu nền duy nhất, chữ mượt sẽ lộ ô màu (T2) -> phải đổi bố cục."""
    hop = hop_cua(items[int(idx)][0])
    for j in range(int(idx) - 1, -1, -1):
        ej, sj = items[j]
        hj = hop_cua(ej)
        if not giao(hop, hj):
            continue
        m = mat_cua(ej, sj)
        if m is None:
            continue
        pj = W.getk(ej, 'nPartsID')
        if m == 'anh' and mat_anh and pj in mat_anh:
            m = mat_anh[pj]                                 # mặt nút vẽ PIL: màu nền mặt đã biết (sổ vai 'mat')
        if not chua(hj, hop):
            return None, 'chồng một phần lên pid %s' % pj, hj
        if m == 'anh':
            return None, 'nằm trên ảnh của pid %s' % pj, hj
        return m, 'pid %s' % pj, _khung_hai_lop(items, j, hj)
    return hex_mau(nen_man), 'nền màn', (0, 0, 1024, 600)


def _khung_hai_lop(items, j, hj):
    """Khối hai lớp của Kit.khoi (ĐNTĐ-36): phần tử j là lớp TRONG (10.2 không viền) khi ngay bên dưới nó có một 10.2 rộng hơn
    đúng 1 px mỗi phía (lớp ngoài tô màu viền) -> khung chứa là hộp lớp NGOÀI (lề chữ đo tới mép ngoài như khung một lớp có viền)."""
    ej = items[j][0]
    if (W.getk(ej, 'Type'), W.getk(ej, 'SubType'), W.getk(ej, 'ShowBorder')) != ('10', '2', '0'):
        return hj
    can = (hj[0] - 1, hj[1] - 1, hj[2] + 1, hj[3] + 1)
    for jj in range(j - 1, -1, -1):
        ek = items[jj][0]
        if hop_cua(ek) == can and (W.getk(ek, 'Type'), W.getk(ek, 'SubType')) == ('10', '2'):
            return can
    return hj


def nen_man_cua(ini, sid):
    a, e, bnd, i, j = W.screen_range(ini, str(sid))
    return W.getk(ini[bnd[i][0]:bnd[i][1]], 'BgColor') or 0


RX_DIA_CHI_BIT = r'@B\d+$|^\$M?\d+\.\d+$'          # coil của link · bit ô nhớ trong (PH-39)
RX_BIT_TRONG_WORD_LINK = r'\}\d+@W\d+\.\d+$'      # '{Link2}1@W40015.1' — link Modbus Slave không có (PH-39)
RX_KHOA_COIL = r'\{Link\d+\}\d+@B\d+|\$9[23]\d\.0'   # khoá liên động: coil của link (v26) hoặc bit 0 của ô cờ nội bộ $920…$939 (L46: đo panel
                                                      # thật T-COIL — khoá theo coil do MACRO HMI ghi KHÔNG tác dụng, theo bit nội bộ thì đúng)
COIL_BOARD = ('{Link2}1@B1', '{Link2}1@B2', '{Link2}1@B6')  # coil do BOARD ghi (firmware Define.h:918-923): đèn / khoá đọc đúng, ẩn/hiện ra rác


class Kit28:
    def __init__(self, src=SRC, kiem_nguon=True, chu_tinh='chay'):
        """chu_tinh: 'chay' = chữ tĩnh vẽ lúc chạy — MẶC ĐỊNH, R-TXT-02 của hồ sơ Rev 6 (ĐNTĐ-15 duyệt phương án A, lệnh L22) ·
        'anh' = chữ tĩnh dạng ảnh (R-TXT-02 của Rev 5) — chỉ còn để so sánh, không dùng cho bản v28."""
        if chu_tinh not in HS_RONG:
            raise LoiKit('chu_tinh phải là anh hoặc chay')
        self.chu_tinh = chu_tinh
        if kiem_nguon and os.path.normcase(os.path.abspath(src)) == os.path.normcase(os.path.abspath(SRC)):
            h = hashlib.sha256(open(src, 'rb').read()).hexdigest()[:16]
            if h != SRC_SHA:
                raise LoiKit('nguồn v26 lệch mã băm: %s' % h)
        self.src = src
        self.head, self.ini = W.decode(src)
        # mục phụ của từng màn nằm giữa [Screen] và phần tử đầu tiên (v26: [AuxKeyElement] rỗng ở màn 1 và 30). Mọi lệnh dựng
        # lại màn của công cụ (W._rebuild_screen: chỉ ghép [Screen] + phần tử) đều bỏ mất chúng -> Kit trả lại khi chốt (PH-52).
        self._muc_phu = {}
        for sid in W.screen_ids(self.ini):
            a, e, bnd, i, j = W.screen_range(self.ini, str(sid))
            k_ = i + 1
            while k_ < j and bnd[k_][2] not in ('Element', 'State'):
                k_ += 1
            if k_ > i + 1:
                self._muc_phu[str(sid)] = self.ini[bnd[i + 1][0]:bnd[k_ - 1][1]]
            if any(bnd[x][2] not in ('Element', 'State') for x in range(k_, j)):
                raise LoiKit('màn %s có mục phụ xen giữa các phần tử — Kit chưa biết giữ' % sid)
        self.log, self.so_vai, self._anh = [], {}, {}
        self._lop_ngoai = {}                                  # 'màn:nPartsID' lớp trong -> nPartsID lớp ngoài của khối hai lớp (Kit.khoi, ĐNTĐ-36)
        self._sid = self._items = None
        self._dirty = False
        self._pic = None

    # ------------------------------------------------------------ phiên sửa trong bộ nhớ (như Kit v27, đo 03/10)
    def _open(self, sid):
        sid = str(sid)
        if self._sid != sid:
            self.flush()
            self._items = [[bytes(e), [bytes(x) for x in sts]] for e, sts in W.elements_of(self.ini, sid)]
            self._sid = sid
        return self._items

    def flush(self):
        if self._sid is not None and self._dirty:
            self.ini = W._rebuild_screen(self.ini, self._sid, [(e, sts) for e, sts in self._items])
        self._sid = self._items = None
        self._dirty = False

    def _item(self, sid, idx):
        items = self._open(sid)
        if not 0 <= int(idx) < len(items):
            raise LoiKit('màn %s: chỉ số %s ngoài 0..%d' % (sid, idx, len(items) - 1))
        return items[int(idx)]

    def _sua_el(self, sid, idx, ham):
        it = self._item(sid, idx)
        it[0] = ham(it[0])
        self._dirty = True

    # khoá CHƯA có trong phần tử: W.setk nối vào CUỐI khối — sau cả thân macro, và thiếu các khoá đi kèm (ReadLink…). Kit chỉ
    # chèn khi biết chỗ Delta tự lưu khoá đó (đứng ngay trước khoá mốc); khoá khác phải đi qua hàm riêng (khoa, dat_doc,
    # chen_khoa) — lộ ra khi bộ gác kiểm cặp Link/Var ở bản thử AP2 (CX-08, review G2).
    CHO_CHEN = {'UseBMPText': b'\r\nAutoResizeByText='}

    def _dat_khoa(self, el, k_, v, noi):
        if ('\r\n%s=' % k_).encode() in el:
            return W.setk(el, k_, v)
        moc = self.CHO_CHEN.get(k_)
        i = el.find(moc) if moc else -1
        if i < 0:
            raise LoiKit('%s chưa có khoá %s: đặt thẳng sẽ nối khoá vào CUỐI khối (sau thân macro) — dùng khoa(), dat_doc() '
                         'hoặc chen_khoa()' % (noi, k_))
        return el[:i] + ('\r\n%s=%s' % (k_, v)).encode() + el[i:]

    def _fast_set_prop(self, sid, index, props):
        it = self._item(sid, index)
        for k_, v in props.items():
            it[0] = self._dat_khoa(it[0], k_, v, 'màn %s phần tử %s' % (sid, index))
        self._dirty = True
        return {'screen': sid, 'index': index}

    def _fast_set_state(self, sid, index, props, state=None):
        it = self._item(sid, index)
        if not it[1]:
            raise LoiKit('màn %s phần tử %s không có State' % (sid, index))
        for st in (range(len(it[1])) if state is None else [int(state)]):
            for k_, v in props.items():
                it[1][st] = W.setk(it[1][st], k_, v)
        self._dirty = True
        return {'screen': sid, 'index': index}

    def _fast_set_text(self, sid, index, en=None, vi=None, state=None):
        it = self._item(sid, index)
        for st in (range(len(it[1])) if state is None else [int(state)]):
            if en is not None:
                it[1][st] = W.setstr(it[1][st], 'wTextLen0', en)
            if vi is not None:
                it[1][st] = W.setstr(it[1][st], 'wTextLen1', vi)
        self._dirty = True
        return {'screen': sid, 'index': index}

    def op(self, name, **kw):
        fast = getattr(self, '_fast_' + name, None)
        if name == 'copy_element' and kw.get('props'):       # cùng luật 'khoá chưa có' cho bản chép (xem CHO_CHEN)
            e0 = self.el(kw['sid'], kw['index'])[0]
            la = [k_ for k_ in kw['props'] if ('\r\n%s=' % k_).encode() not in e0]
            if la:
                raise LoiKit('copy_element màn %s phần tử %s: phần tử gốc chưa có khoá %s — chép trước, đặt sau bằng hàm riêng'
                             % (kw['sid'], kw['index'], la))
        if fast is not None:
            res = fast(**kw)
        else:
            self.flush()
            self.ini, res = W.OPS[name](self.ini, **kw)
            if name == 'pic_add':
                self._pic = None
        self.log.append((name, {k_: v for k_, v in kw.items() if k_ != 'code'}))
        return res

    # ------------------------------------------------------------ tra cứu
    def el(self, sid, idx):
        it = self._item(sid, idx)
        return it[0], it[1]

    def n(self, sid):
        return len(self._open(sid))

    def pid(self, sid, idx):
        return W.getk(self.el(sid, idx)[0], 'nPartsID')

    def idx(self, sid, pid):
        for i, (e, _) in enumerate(self._open(sid)):
            if W.getk(e, 'nPartsID') == str(pid):
                return i
        raise LoiKit('màn %s không có nPartsID %s' % (sid, pid))

    def ghi_vai(self, sid, idx, vai=None, **them):
        """Sổ vai (GỘP, không ghi đè): 'vai' = thành phần; 'chu' = vai chữ; 'mau' = màu chữ; 'mat' = màu mặt ảnh nút."""
        d = self.so_vai.setdefault('%s:%s' % (sid, self.pid(sid, idx)), {})
        if vai:
            d['vai'] = vai
        d.update(them)

    # ------------------------------------------------------------ hình học, màn, project
    def hop(self, sid, idx, hop):
        """hop = (x0, y0, x1, y1) như bảng L."""
        x0, y0, x1, y1 = [int(round(v)) for v in hop]
        self.op('set_prop', sid=str(sid), index=idx, props={'X': x0, 'Y': y0, 'Width': x1 - x0, 'Height': y1 - y0})

    def nen_man(self, sid, mau_='page'):
        self.op('set_screen', sid=str(sid), bg=mau(mau_))

    def bat_muot_project(self):
        """ElementSmoothFont 0 -> 1 (khoá cấp project, đúng một chỗ) — R-TXT-02, danh sách cho phép TXT-02."""
        self.flush()
        n = self.ini.count(b'\r\nElementSmoothFont=0\r\n')
        if n == 1:
            self.ini = self.ini.replace(b'\r\nElementSmoothFont=0\r\n', b'\r\nElementSmoothFont=1\r\n')
        elif self.ini.count(b'\r\nElementSmoothFont=1\r\n') != 1:
            raise LoiKit('ElementSmoothFont xuất hiện %d lần' % n)
        self.log.append(('bat_muot_project', {}))

    def chen_khoa(self, sid, idx, key, val):
        """Khoá CHƯA có thì chèn ngay trước 'antialiasing=' (đúng thứ tự Delta tự lưu — DG5); có rồi thì đặt giá trị."""
        def ham(el):
            if ('\r\n%s=' % key).encode() in el:
                return W.setk(el, key, val)
            i = el.find(b'\r\nantialiasing=')
            if i < 0:
                raise LoiKit('không thấy antialiasing ở %s/%s' % (sid, idx))
            return el[:i] + ('\r\n%s=%s' % (key, val)).encode() + el[i:]
        self._sua_el(sid, idx, ham)

    def khoa(self, sid, idx, var, muc=0, xem=1):
        """Khoá liên động theo COIL của link (AP0 T-MODE). Sau lệnh này phần tử LUÔN có đủ bốn khoá, đúng thứ tự v26:
        InterLockLink=1 · InterLockVar=<coil> · InterLockLevel=<muc> · InterLockViewMode=<xem>, rồi ĐỌC LẠI để chắc (CX-08,
        review G2: bản cũ giữ InterLockLink=0 khi phần tử đã có InterLockVar). muc 0 = khoá khi coil = 1 (64/65 khoá của
        v26); xem 1 = hiện biển cấm 38 px của Delta. Địa chỉ không phải coil của link -> LoiKit."""
        var = str(var)
        if not re.fullmatch(RX_KHOA_COIL, var):
            raise LoiKit('khoá liên động chỉ nhận coil của link, dạng {Link2}1@B<n>: %r' % var)
        if str(muc) not in ('0', '1') or str(xem) not in ('0', '1'):
            raise LoiKit('muc và xem của khoá liên động phải là 0 hoặc 1: %r, %r' % (muc, xem))

        def ham(el):
            if b'\r\nInterLockLevel=' not in el or b'\r\nInterLockViewMode=' not in el:
                raise LoiKit('phần tử %s/%s không có giao diện khoá liên động (InterLockLevel, InterLockViewMode)' % (sid, idx))
            for k_ in (b'InterLockLink', b'InterLockVar'):       # bỏ hai khoá cũ (nếu có) rồi chèn lại đúng chỗ, đúng thứ tự
                el = re.sub(rb'\r\n' + k_ + rb'=[^\r\n]*', b'', el, count=1)
            i = el.find(b'\r\nInterLockLevel=')
            el = el[:i] + ('\r\nInterLockLink=1\r\nInterLockVar=%s' % var).encode() + el[i:]
            el = W.setk(el, 'InterLockLevel', muc)
            return W.setk(el, 'InterLockViewMode', xem)
        self._sua_el(sid, idx, ham)
        if self.co_khoa(sid, idx) != (var, str(muc), str(xem)):
            raise LoiKit('khoá liên động của %s/%s không ghi đúng: %r' % (sid, idx, self.co_khoa(sid, idx)))

    def co_khoa(self, sid, idx):
        """Khoá liên động ĐANG CÓ HIỆU LỰC của phần tử: (coil, mức, hiện biển cấm) hoặc None. Đòi đủ: InterLockLink=1, địa chỉ
        là coil của link, mức và chế độ hiện là 0/1 — thiếu một thứ thì coi là KHÔNG khoá (CX-08)."""
        e, _ = self.el(sid, idx)
        var, link, muc, xem = (W.getk(e, x, None) for x in ('InterLockVar', 'InterLockLink', 'InterLockLevel', 'InterLockViewMode'))
        if var in (None, '', 'None') or link != '1' or not re.fullmatch(RX_KHOA_COIL, var) or muc not in ('0', '1') or xem not in ('0', '1'):
            return None
        return (var, muc, xem)

    def dat_doc(self, sid, idx, dia_chi):
        """Đặt địa chỉ ĐỌC (ReadVar) ĐÚNG KIỂU DỮ LIỆU — PH-39, ĐO bằng một lần biên dịch 10 biến thể đèn
        (thu-nghiem/AP2/thi_nghiem_ph39.py, 05/10/2026):
          · đèn 2.x kiểu BIT (MemLen=0) chỉ nhận địa chỉ bit: coil của link '{Link2}1@B13' hoặc bit ô nhớ trong '$995.0';
          · đèn kiểu WORD (MemLen=1) chỉ nhận địa chỉ word;
          · lệch kiểu -> DIAScreen báo 'Element address input error' và KHÔNG dịch;
          · link Modbus RTU (Slave) KHÔNG có bit-trong-word: '{Link2}1@W40015.1' bị từ chối dù MemLen=0
            (bảng thiết bị của ModbusSlaveRTU.dll chỉ có hai loại W và B).
        ReadMemType không ảnh hưởng việc dịch (0 và 1 đều nhận); đặt theo ví dụ Delta: đèn bit = 1, đèn word = 0.
        Chỉ đèn được đọc bit; phần tử khác (ô số…) chưa kiểm chứng nên từ chối."""
        dia_chi = str(dia_chi)
        if re.search(RX_BIT_TRONG_WORD_LINK, dia_chi):
            raise LoiKit('link Modbus Slave không có bit-trong-word: %s (PH-39) — dùng coil {Link2}1@B<n>' % dia_chi)
        la_bit = bool(re.search(RX_DIA_CHI_BIT, dia_chi))
        e, _ = self.el(sid, idx)
        props = {'ReadVar': dia_chi}
        if W.getk(e, 'Type') == '2':
            props['MemLen'] = 0 if la_bit else 1
            props['ReadMemType'] = 1 if la_bit else 0
        elif la_bit:
            raise LoiKit('chỉ đèn (Type 2) đọc được địa chỉ bit: %s (PH-39)' % dia_chi)
        if b'\r\nReadVar=' not in e:
            # nút chỉ ghi (vd 2:10) chưa có bộ khoá đọc: chèn ĐỦ ReadMemType / ReadLink / ReadVar ngay trước WriteMemType,
            # đúng thứ tự của các nút 1.5 có ReadVar trong v26 (1:56, 25:24, 25:26)
            def ham(el):
                i = el.find(b'\r\nWriteMemType=')
                if i < 0 or b'\r\nReadLink=' in el or b'\r\nReadMemType=' in el:
                    raise LoiKit('phần tử %s/%s không có chỗ chuẩn để thêm địa chỉ đọc' % (sid, idx))
                return el[:i] + b'\r\nReadMemType=0\r\nReadLink=1\r\nReadVar=None' + el[i:]
            self._sua_el(sid, idx, ham)
        self.op('set_prop', sid=str(sid), index=idx, props=props)
        if W.getk(self.el(sid, idx)[0], 'ReadLink') != '1':
            raise LoiKit('phần tử %s/%s có ReadVar nhưng ReadLink ≠ 1' % (sid, idx))

    def con_tro_do_thi(self, sid, idx, chep):
        """Con trỏ native đồ thị 9.1 (ĐNTĐ-09, T-CURSOR): EnableAnchorLine=1 + ValueCopyAddr<n> cho từng đường đang bật."""
        e, _ = self.el(sid, idx)
        if (W.getk(e, 'Type'), W.getk(e, 'SubType')) != ('9', '1'):
            raise LoiKit('%s/%s không phải đồ thị 9.1' % (sid, idx))
        props = {'EnableAnchorLine': 1}
        for n_, a in chep.items():
            if W.getk(e, 'CurveEnable%d' % n_) != '1':
                raise LoiKit('đường %d của đồ thị chưa bật' % n_)
            props['ValueCopyAddr%d' % n_] = a
        self.op('set_prop', sid=str(sid), index=idx, props=props)

    def rong(self, s, co, dam=0, tran=False):
        """Bề rộng mực (px) của một dòng CHỮ TĨNH theo cách vẽ của Kit ('anh' / 'chay'); tran=True: cận trên."""
        return rong_chu(s, co, dam, 0, self.chu_tinh, tran)

    # ------------------------------------------------------------ màu nền dưới chữ (bước 2)
    def nen_duoi(self, sid, idx):
        """(màu, lý do) ngay dưới phần tử idx — xem nen_duoi_ds (sổ tay AP2 bước 2)."""
        items = [(e, sts) for e, sts in self._open(sid)]
        tu = mat_cua(*items[int(idx)])
        if tu not in (None, 'anh'):
            return tu, 'tự sơn mặt'                         # chữ 10.6 Style 0/1/2 tô kín mặt của chính nó
        self.flush()
        m, ly_do, _ = nen_duoi_ds(items, idx, nen_man_cua(self.ini, sid), self.mat_anh_cua(sid))
        return m, ly_do

    def mat_anh_cua(self, sid):
        """{nPartsID: màu mặt} của các nút mặt ảnh trên màn sid (sổ vai 'mat')."""
        return {k_.split(':')[1]: mau(v['mat']) for k_, v in self.so_vai.items() if k_.split(':')[0] == str(sid) and v.get('mat')}

    def muot_lai(self, sid):
        """Tính lại màu dải nền cho MỌI chữ tĩnh mượt của màn sau khi đổi thứ tự lớp (bước 2: theo toạ độ + thứ tự lớp).
        Chữ tự sơn mặt (Style 0/1/2) giữ màu mặt của nó. Chữ vẽ lúc chạy không có dải nền: không xác định được thì bỏ qua."""
        n = 0
        for i in range(self.n(sid)):
            e, sts = self.el(sid, i)
            if (W.getk(e, 'Type'), W.getk(e, 'SubType')) == ('10', '6') and W.getk(e, 'SmoothFont') == '1':
                m, ly_do = self.nen_duoi(sid, i)
                if m is None:
                    if not chu_tinh_anh(e):
                        continue
                    raise LoiKit('chữ %s/%s (pid %s) không có một màu nền sau khi xếp lớp: %s' % (sid, i, W.getk(e, 'nPartsID'), ly_do))
                self.op('set_state', sid=str(sid), index=i, props={k_: m for k_ in FILLK})
                n += 1
        return n

    # ------------------------------------------------------------ chữ
    def chu_kieu(self, sid, idx, vai, mau_='ink', can='l', state=None, hep=False):
        """Font theo vai (STYLEGUIDE §3). hep=True chỉ nhận khi MỌI chữ của phần tử là Latin-1 (PH-37)."""
        co, dam = VAI[vai]
        kiem_co(co, dam, vai)
        e, sts = self.el(sid, idx)
        f0 = f1 = FONT_UI
        if hep and FONT_UI != 'Arial':                  # font không có bản hẹp (Noto Sans): bố cục phải đủ chỗ cho chữ thường
            hep = False
        if hep:                                         # hep=True: cả hai ngôn ngữ; hep='en': chỉ khe tiếng Anh (FontName0)
            if chu_tinh_anh(e):
                raise LoiKit('Arial Narrow không có tác dụng với chữ tĩnh dạng ảnh (PH-41, đo AP2): đổi nhãn / bố cục, '
                             'hoặc dùng chữ vẽ lúc chạy (ĐNTĐ-15)')
            khe = ('wTextLen0',) if hep == 'en' else ('wTextLen0', 'wTextLen1')
            chu_ = [W.getstr(s, k_) or '' for s in sts for k_ in khe]
            if not all(LY.hep_duoc(c) for c in chu_):
                raise LoiKit('Arial Narrow không có chữ có dấu tiếng Việt (PH-37): %r' % [c for c in chu_ if not LY.hep_duoc(c)][:2])
            f0 = 'Arial Narrow'
            f1 = 'Arial' if hep == 'en' else 'Arial Narrow'
        props = {'FontSize0': co, 'FontSize1': co, 'FontBold': dam, 'FontColor': mau(mau_), 'FontAlign': CAN.get(can, can),
                 'FontName0': f0, 'FontName1': f1}
        kw = dict(sid=str(sid), index=idx, props=props)
        if state is not None:
            kw['state'] = state
        self.op('set_state', **kw)
        if state is None:
            self.ghi_vai(sid, idx, None, chu=vai, mau=mau_, can=can, hep=hep)
        else:
            d = self.so_vai.setdefault('%s:%s' % (sid, self.pid(sid, idx)), {})
            d.setdefault('chu_st', {})[str(state)] = [vai, mau_]

    def chu_muot(self, sid, idx, nen=None):
        """Chữ tĩnh 10.6 mượt. Cách 'anh': SmoothFont=1 + CẢ 6 khoá màu (FgColor là khoá sơn dải nền của ảnh chữ — PH-40)
        = màu nền ngay dưới (tự tính nếu nen=None; không xác định được -> lỗi). Cách 'chay': UseBMPText=0, runtime tự
        khử răng cưa trên nền thật nên không cần một màu nền duy nhất (vẫn ghi màu khi biết, để đổi cách không lộ dải)."""
        chay = self.chu_tinh == 'chay'
        if nen is None:
            nen, ly_do = self.nen_duoi(sid, idx)
            if nen is None and not chay:
                raise LoiKit('chữ %s/%s không có một màu nền duy nhất: %s' % (sid, idx, ly_do))
        self.op('set_prop', sid=str(sid), index=idx, props={'SmoothFont': 1, 'UseBMPText': 0 if chay else 1})
        if nen is not None:
            self.op('set_state', sid=str(sid), index=idx, props={k_: mau(nen) for k_ in FILLK})
        return nen

    def text(self, sid, idx, en=None, vi=None, state=None):
        self.op('set_text', sid=str(sid), index=idx, en=en, vi=vi, state=state)

    # ------------------------------------------------------------ thêm phần tử trang trí (chép mẫu v26)
    def _mau(self, loai):
        sid0, pid0 = MAU_THE[loai]
        return sid0, self.idx(sid0, pid0)

    def khoi(self, sid, hop, nen='card', vien='line-card', bo=None, vai='khoi'):
        """Hình 10.2 tô phẳng, bo góc, viền 1 px liền (vien=None: không viền). Trả chỉ số mới.
        ĐNTĐ-31 + ĐNTĐ-36 (L29, đo thu-nghiem/AP3/G3s T-L29…T-L29c): runtime vẽ khung CÓ VIỀN phần tử (ShowBorder=1,
        BorderType=0) VUÔNG — vát 1 px — dù RoundRadius / antialiasing / EnableCustomRadius thế nào (ảnh T1 của AP0 cũng vậy);
        khung KHÔNG viền thì bo tròn, mượt (antialiasing=1). Vì vậy khung có viền và bo > 0 dựng HAI LỚP: lớp ngoài tô màu viền
        (vai = vai, hộp đủ), lớp trong lùi 1 px, bán kính r − 1, tô màu nền (vai = vai + '-trong'); chép lớp ngoài TRƯỚC nên nó
        nằm dưới; trả chỉ số lớp TRONG, Kit.lop kéo lớp ngoài theo. Bo = 0 (nét mảnh) giữ một lớp có viền: hình không viền
        rộng / cao 1 px không được vẽ (PH-49)."""
        x0, y0, x1, y1 = [int(round(v)) for v in hop]
        r = BO['the'] if bo is None else bo
        if not (vien and r):
            i = self._khoi1(sid, (x0, y0, x1, y1), nen, vien, r)
            self.ghi_vai(sid, i, vai, nen=nen, vien=vien)
            return i
        if x1 - x0 < 4 or y1 - y0 < 4:
            raise LoiKit('khối hai lớp %r quá nhỏ' % (hop,))
        ngoai = self._khoi1(sid, (x0, y0, x1, y1), vien, None, r)
        self.ghi_vai(sid, ngoai, vai, nen=vien, vien=None, lop='ngoai')
        trong = self._khoi1(sid, (x0 + 1, y0 + 1, x1 - 1, y1 - 1), nen, None, r - 1)
        self.ghi_vai(sid, trong, vai + '-trong', nen=nen, vien=vien, lop='trong')
        self._lop_ngoai['%s:%s' % (sid, self.pid(sid, trong))] = str(self.pid(sid, ngoai))   # khoá (màn, nPartsID): nPartsID trùng giữa các màn
        return trong

    def _khoi1(self, sid, hop, nen, vien, r):
        """Một hình 10.2 (chép mẫu v26 2:20): bo r (antialiasing=1 khi r > 0, bán kính chung — EnableCustomRadius=0),
        viền phần tử 1 px khi vien (chỉ dùng cho bo = 0)."""
        sid0, i0 = self._mau('khoi')
        x0, y0, x1, y1 = hop
        i = self.op('copy_element', sid=sid0, index=i0, to_screen=str(sid), x=x0, y=y0,
                    props={'Width': x1 - x0, 'Height': y1 - y0})['to']['index']
        self.op('set_prop', sid=str(sid), index=i, props={
            'RoundRadius': r, 'EnableCustomRadius': 0, 'RoundRadiusLTVar': r, 'RoundRadiusRTVar': r,
            'RoundRadiusLBVar': r, 'RoundRadiusRBVar': r, 'ShowBorder': 1 if vien else 0, 'BorderType': 0 if vien else 6,
            'Style': 0, 'antialiasing': 1 if r else 0})
        c = mau(nen)
        p = {k_: c for k_ in ('FgColor', 'BgColor', 'FgFillColor', 'FgFillEndColor', 'FgFillStopColor0', 'FgFillStopColor1')}
        p.update({'FgFillType': 1, 'FillStyle': 1, 'BorderStyle': 1 if vien else 0})
        if vien:
            p['FontColor'] = mau(vien)                     # nét viền 10.2 vẽ bằng FontColor của State (đo 03/10)
        self.op('set_state', sid=str(sid), index=i, props=p)
        return i

    def them_chu(self, sid, hop, en, vi, vai='nhan', mau_='ink', can='l', nen=None, hep=False, rong_dong=None,
                 mot_dong=False, hien=None, mat=None):
        """Chữ tĩnh 10.6 mượt (chép mẫu v26 2:27; có hien thì mẫu 2:138 đã mang khoá ẩn/hiện). Trả chỉ số mới.
          · chữ dài hơn hộp: kit ngắt ở dấu cách bằng '\r\n' (PH-42); dòng không vừa -> LoiKit; mot_dong=True: cấm ngắt
          · rong_dong: bề rộng mực tối đa của một dòng (để giữ lề tới khung chứa — R-QA-04)
          · hien=(bit, k): chỉ hiện khi bit = k (đo AP2: VisibleCondition 0 -> hiện khi bit = 1; 1 -> hiện khi bit = 0)
          · mat: màu MẶT đặc (Style 0) — chữ che phần tử nằm dưới; mặc định trong suốt (Style 32768)
          · hộp là hộp MONG MUỐN: kit bù lệch căn lề của từng cách vẽ (ảnh chữ căn giữa lệch phải 1 px, căn phải hụt 2 px;
            vẽ lúc chạy căn phải sát mép) để mực nằm đúng trong hộp."""
        co, dam = VAI[vai]
        cach = self.chu_tinh
        x0, y0, x1, y1 = [int(round(v)) for v in hop]
        w, h = x1 - x0, y1 - y0
        hep_en, hep_vi = bool(hep), hep is True
        if hep and cach == 'anh':
            raise LoiKit('Arial Narrow không có tác dụng với chữ tĩnh dạng ảnh (PH-41): %r' % en)
        w_chu = w - 6 if mat else w                          # chữ tĩnh mặt đặc (Style 0) có đệm trong ~3 px mỗi bên (đo AP2)
        d_en = ngat_dong(en, co, dam, w_chu, cach, hep_en, rong_dong) if en else ['']
        d_vi = ngat_dong(vi, co, dam, w_chu, cach, hep_vi, rong_dong) if vi else ['']
        so_dong = max(len(d_en), len(d_vi))
        if mot_dong and so_dong > 1:
            loi_chu('chữ phải nằm trên một dòng nhưng không vừa hộp %d px: %r / %r' % (w, d_en, d_vi), sid)
        can_cao = (so_dong - 1) * buoc_dong(co) + co
        if FONT_UI != 'Arial' and so_dong > 1:
            can_cao = so_dong * buoc_dong(co)     # đo panel thật T-FONT5: 2 dòng Noto 16 cần 44 px — ô 38 px cụt chân dòng 2
        if can_cao > h + 2:
            loi_chu('%d dòng cỡ %d cần %d px, hộp chỉ cao %d px: %r / %r' % (so_dong, co, can_cao, h, d_en, d_vi), sid)
        ngang = CAN.get(can, can) & 7
        dx = {'anh': {2: -1, 4: 1}, 'chay': {4: -1}}[cach].get(ngang, 0)
        if hien and hien[0] in COIL_BOARD:
            # L46 (đo panel thật T-COIL, T-COIL3): ẩn / hiện theo coil {Link2}B… mà BOARD ghi (B1, B2, B6) ra RÁC trên panel thật
            # (HMIApp không lộ); ĐÈN đọc đúng vùng board ghi -> dựng chữ bằng đèn 2.1: trạng thái hien[1] mang chữ (+ mặt đặc nếu mat),
            # trạng thái kia rỗng, trong suốt.
            c = ('\r\n'.join(d_en), '\r\n'.join(d_vi))
            i = self.them_den(sid, hien[0], c if hien[1] == 0 else ('', ''), c if hien[1] == 1 else ('', ''))
            self.hop(sid, i, (x0 + dx, y0, x1 + dx, y1))
            for st in (0, 1):
                self.chu_kieu(sid, i, vai, mau_, can, state=st, hep=hep)
            if mat:
                self.dat_anh(sid, i, self.mat_anh('mat-den_%s_%dx%d' % (mat, w, h), w, h,
                                                  lambda dr, S_: dr.rectangle([0, 0, w * S_, h * S_], fill=mau(mat)), nen=mat),
                             states=[int(hien[1])])
            self.ghi_vai(sid, i, None, dong=[len(d_en), len(d_vi)], hop=[x0, y0, x1, y1], den_thay_an_hien=hien[0])
            return i
        props = {'Width': w, 'Height': h, 'Style': 0 if mat else 32768}
        if hien:
            props.update({'VisibleVar': hien[0], 'VisibleCondition': 0 if hien[1] else 1})
        sid0, i0 = self._mau('chu-an' if hien else 'chu')
        i = self.op('copy_element', sid=sid0, index=i0, to_screen=str(sid), x=x0 + dx, y=y0, props=props)['to']['index']
        self.text(sid, i, en='\r\n'.join(d_en), vi='\r\n'.join(d_vi))
        self.chu_kieu_tinh(sid, i, vai, mau_, can, hep)
        if mat:
            self.op('set_state', sid=str(sid), index=i, props={'FgFillType': 1, 'FillStyle': 1})
        self.chu_muot(sid, i, mat or nen)
        self.ghi_vai(sid, i, None, dong=[len(d_en), len(d_vi)], hop=[x0, y0, x1, y1])
        return i

    def chu_kieu_tinh(self, sid, idx, vai, mau_, can, hep):
        """Font cho chữ tĩnh vừa thêm: đặt UseBMPText theo cách vẽ TRƯỚC khi chọn font (Arial Narrow chỉ cho cách 'chay')."""
        self.op('set_prop', sid=str(sid), index=idx, props={'UseBMPText': 0 if self.chu_tinh == 'chay' else 1})
        self.chu_kieu(sid, idx, vai, mau_, can, hep=hep)

    def them_den(self, sid, dia_chi, chu0=('', ''), chu1=('', '')):
        """Đèn 2.1 hai trạng thái làm NHÃN đổi theo trạng thái (chép mẫu v26 2:36): BỎ ảnh của mẫu (trạng thái 1 của 2:36 mang
        icon ngọn lửa), tắt nhấp nháy, mặt trong suốt, đọc dia_chi đúng kiểu bit / word (PH-39). chu0, chu1 = (EN, VI)."""
        sid0, i0 = self._mau('den')
        i = self.op('copy_element', sid=sid0, index=i0, to_screen=str(sid), x=0, y=0, props={'Style': 3})['to']['index']
        self.bo_anh(sid, i)
        self.dat_doc(sid, i, dia_chi)
        for st, c in ((0, chu0), (1, chu1)):
            self.op('set_state', sid=str(sid), index=i, state=st, props={'Twinkles': 0})
            self.text(sid, i, c[0], c[1], state=st)
        return i

    def them_icon(self, sid, x, y, ten, co=24, mau_icon='muc', nen='card'):
        """Icon AP1 tĩnh (chỉ hiển thị): chép hình 10.2 mang ảnh của v26 (2:52), gắn icon đã làm phẳng lên màu ô nen.
        12/10/2026: bản nguồn R0 KHÔNG còn mẫu 2:52 (vấp 09/10 màn thợ và 12/10 thẻ con trỏ: LoiKit 'màn 2 không có nPartsID 52'
        sau 1 phút dựng) -> tự chuyển sang đèn 2.1 mang CÙNG ảnh ở hai trạng thái (đọc bit đánh dấu $819.0 — giá trị không quan trọng)."""
        try:
            sid0, i0 = self._mau('anh')
        except LoiKit:
            i = self.them_den(sid, '$819.0')
            xi, yi = int(round(x)), int(round(y))
            self.hop(sid, i, (xi, yi, xi + co, yi + co))
            self.dat_anh(sid, i, self.icon(ten, co, mau_icon, nen), states=[0, 1])
            self.ghi_vai(sid, i, 'icon')
            return i
        i = self.op('copy_element', sid=sid0, index=i0, to_screen=str(sid), x=int(round(x)), y=int(round(y)),
                    props={'Width': co, 'Height': co})['to']['index']
        self.dat_anh(sid, i, self.icon(ten, co, mau_icon, nen))
        self.ghi_vai(sid, i, 'icon')
        return i

    def them_so(self, sid, hop, dia_chi, vai='so-the', mau_='ink', can='c', so_nguyen=3, so_le=1, he_so=None, hep=False, co_dau=False):
        """Ô số hiển thị 5.1 (chép mẫu v26 2:26) đọc dia_chi — chỉ đọc, không ghi. Số hiện = thô × GainValue / 10^DotNum.
        co_dau=True: MemFmt=1 (số có dấu như ô RoR 2:76 của v26); mẫu 2:26 là MemFmt=2 (không dấu: −97 hiện thành 6543.9)."""
        sid0, i0 = self._mau('so')
        x0, y0, x1, y1 = [int(round(v)) for v in hop]
        i = self.op('copy_element', sid=sid0, index=i0, to_screen=str(sid), x=x0, y=y0,
                    props={'Width': x1 - x0, 'Height': y1 - y0})['to']['index']
        self.dat_doc(sid, i, dia_chi)
        p = {'IntNum': so_nguyen, 'DotNum': so_le}
        if co_dau:
            p['MemFmt'] = 1
        if he_so is not None:
            p['GainValue'] = he_so
        self.op('set_prop', sid=str(sid), index=i, props=p)
        self.chu_kieu(sid, i, vai, mau_, can, hep=hep)
        return i

    # ------------------------------------------------------------ ảnh
    def _pics(self):
        if self._pic is None:
            pre = PB.app_name(self.ini)
            wid = PB.name_width(self.ini, pre)
            pos, info = len(PB.MAGIC), {}
            for i, w, h, rec in PB.read(self.ini):
                info[i] = (w, h, pos, PB.pic_name(self.ini, i, pre, wid))
                pos += len(rec)
            self._pic = info
        return self._pic

    def _them_anh(self, f, nen):
        key = (f, nen)
        if key not in self._anh:
            self._anh[key] = self.op('pic_add', files=[f], background=mau(nen))['pictures'][0]['index']
        return self._anh[key]

    def icon(self, ten, co, mau_icon='muc', nen='card'):
        """Icon AP1 (nền trong suốt) làm phẳng lên màu ô nen -> số ảnh trong kho (mỗi bộ ba chỉ thêm một lần)."""
        f = '%s/icons/%s_%d_%s.png' % (TK, ten, co, mau_icon)
        if not os.path.exists(f):
            raise LoiKit('không có icon %s' % f)
        return self._them_anh(f, nen)

    def mat_anh(self, ten, w, h, ve, nen='page'):
        """Mặt nút vẽ PIL ở 4× (TK5): ve(draw, S) vẽ trên khung w×h·S. Lưu Assets/261004_v28-kit/<ten>.png -> số ảnh."""
        from PIL import Image, ImageDraw
        os.makedirs(ANH_OUT, exist_ok=True)
        S = 4
        im = Image.new('RGB', (w * S, h * S), mau(nen))
        ve(ImageDraw.Draw(im), S)
        f = '%s/%s.png' % (ANH_OUT, ten)
        im.resize((w, h), Image.LANCZOS).save(f)
        return self._them_anh(f, nen)

    def dat_anh(self, sid, idx, pic, can=34, states=None, trong_suot=None):
        """Gắn ảnh cho State (mọi State nếu states=None) + SỬA PictureOffset (PH-23) + không kéo giãn."""
        w, h, off, ten = self._pics()[int(pic)]
        it = self._item(sid, idx)
        for st in (range(len(it[1])) if states is None else [int(x) for x in states]):
            s = W.ensure_pic_keys(it[1][st], it[0])          # khoá ảnh phải nằm TRƯỚC PictureAlign (A1)
            for k_, v in (('PIB Name', 'PicBank01'), ('Picture Name', ten), ('PictureWidth', w), ('PictureHeight', h),
                          ('PictureOffset', off), ('PictureAlign', can), ('PictureStretch', 0),
                          ('TransEffect', 1 if trong_suot else 0)):
                s = W.setk(s, k_, v)
            if trong_suot:
                s = W.setk(s, 'TransColor', mau(trong_suot))
            it[1][st] = s
        self._dirty = True
        self.log.append(('dat_anh', {'sid': sid, 'idx': idx, 'pic': pic}))

    def bo_anh(self, sid, idx):
        """Bỏ ảnh khỏi mọi State: chỉ làm rỗng khoá ĐÃ có, kể cả PIB Name (A2)."""
        e, sts = self.el(sid, idx)
        for k_, st in enumerate(sts):
            props = {'PictureAlign': 34, 'PictureStretch': 0, 'StretchMode': 0}
            for key in ('PIB Name', 'Picture Name', 'PictureOffset', 'PictureWidth', 'PictureHeight'):
                if ('\r\n%s=' % key).encode() in st:
                    props[key] = ''
            self.op('set_state', sid=str(sid), index=idx, state=k_, props=props)

    # ------------------------------------------------------------ lớp vẽ, lưu
    def lop(self, sid, duoi_cung):
        """Xếp lại thứ tự vẽ: các nPartsID trong duoi_cung (theo thứ tự) xuống dưới cùng, còn lại giữ nguyên. Lớp trong của
        khối hai lớp (Kit.khoi) kéo lớp ngoài của nó theo, ngay bên dưới."""
        self.flush()
        items = W.elements_of(self.ini, str(sid))
        pid = [W.getk(e, 'nPartsID') for e, _ in items]
        want = []
        for p in (str(x) for x in duoi_cung):
            ng = self._lop_ngoai.get('%s:%s' % (sid, p))
            if ng and ng not in want:
                want.append(ng)
            want.append(p)
        lo = [items[pid.index(p)] for p in want]
        rest = [it for it, p in zip(items, pid) if p not in want]
        self.ini = W._rebuild_screen(self.ini, str(sid), lo + rest)
        self.log.append(('lop', {'sid': sid, 'duoi': want}))
        self.muot_lai(sid)

    def chot(self):
        """Đóng phiên sửa và trả lại mục phụ của các màn đã bị dựng lại (xem __init__, PH-52). Gọi trước MỌI lần ghi file."""
        self.flush()
        for sid, blk in self._muc_phu.items():
            try:
                a, e, bnd, i, j = W.screen_range(self.ini, sid)
            except W.DpaWriteError:
                continue                                     # màn đã bị xoá
            if j > i + 1 and bnd[i + 1][2] not in ('Element', 'State'):
                continue                                     # còn nguyên
            self.ini = self.ini[:bnd[i][1]] + blk + self.ini[bnd[i][1]:]
        return self.ini

    def save(self, out):
        """Ghi bản ra + sổ vai trò <out>.v28.json; kiểm cấu trúc (dpa_validate) ngay — hỏng là dừng."""
        self.chot()
        xd = xung_dot_anh_chu(self.ini)
        if xd:
            raise LoiKit('chữ tĩnh dạng ảnh trùng chuỗi + kiểu nhưng khác căn lề — DIAScreen dùng chung ảnh chữ (PH-43): %s' % xd[:3])
        W.save(out, self.head, self.ini, src=self.src)
        v = W.validate(out)
        h = hashlib.sha256(open(out, 'rb').read()).hexdigest()[:16]
        json.dump({'ban': os.path.basename(out), 'sha256_16': h, 'nguon': os.path.basename(self.src), 'so_thao_tac': len(self.log),
                   'chu_tinh': self.chu_tinh, 'so_vai': self.so_vai}, open(out + '.v28.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if not v.get('ok'):
            raise LoiKit('dpa_validate không đạt: %s' % v)
        return out, h
