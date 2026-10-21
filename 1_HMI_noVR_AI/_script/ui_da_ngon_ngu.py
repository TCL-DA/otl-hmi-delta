# -*- coding: utf-8 -*-
"""Z64 (20/10/2026) — 14 NGÔN NGỮ cho HMI. Chủ máy: "làm thêm giao diện tiếng pháp, tiếng arab, tiếng balan, tiếng hàn quốc, tiếng
campuchia, tiếng filipino, tiếng thái, tiếng đài loan, tiếng trung quốc, tiếng indonesia, tiếng malaysia, tiếng nhật" + "có cửa sổ
chọn tiếng riêng" + chọn: HMI và web 6081, AI dịch + Excel để người bản xứ soát, có cờ.

Đo panel thật 20/10 (bản thử LO100-DOPHONG, màn 38): chữ VẼ LÚC CHẠY (UseBMPText=0) hiện đúng cả 9 hệ chữ — Ả Rập nối chữ + phải
sang trái, Khmer / Thái dấu chồng tầng đúng; chữ thành ảnh (UseBMPText=1) đảo thứ tự câu Ả Rập -> chỉ dùng chữ vẽ lúc chạy.
Thời gian nạp không đổi khi thêm 6 phông CJK / Thái / Ả Rập (ReduceFontSize=1).

Khe ngôn ngữ (thứ tự theo lời chủ máy): 0 Anh · 1 Việt · 2 Pháp · 3 Ả Rập · 4 Ba Lan · 5 Hàn · 6 Khmer · 7 Filipino · 8 Thái ·
9 Hán phồn thể (Đài Loan) · 10 Hán giản thể (Trung Quốc) · 11 Indonesia · 12 Malaysia · 13 Nhật.
Câu dịch: i18n/nguon.tsv (sổ câu gốc, số cố định) + i18n/<mã>.tsv (số -> câu, '¶' = xuống dòng bắt buộc). Thiếu câu -> giữ tiếng Anh.
Mỗi khe mới chèn NGAY SAU khe 1 đúng thứ tự khoá DIAScreen ghi (đối chiếu file silo 3 ngôn ngữ do DIAScreen lưu, 20/10):
  [State] FontSizeN · FontRatioN · FontNameN · wTextLenN+chữ   ·  đơn vị UnitFontSizeN · UnitFontNameN · UnitTextLenN+chữ
  wDescTextLenN (mô tả nhật ký thao tác: chép tiếng Anh) · bàn phím wKPFStringLenIII-NNN+chữ · KPFontSizeIII-NNN · KPFontNameIII-NNN
  (cả bàn phím chung GA/GB/GD/GH) · cảnh báo wMessageLenIII-NNN · tiêu đề bảng wTitleLenIII-NNN · tiêu đề / mô tả màn · Text Bank.
Chỉ chèn sau nhóm khe 1 ĐANG CÓ (nhóm chỉ có khe 0 thì để nguyên như bản 2 ngôn ngữ).
Ngắt dòng + cỡ chữ: đo bằng PIL đúng phông của khe; hộp cho phép = max(hộp phần tử, mực tiếng Anh hiện có); không vừa thì hạ cỡ
chẵn tới 12; vẫn không vừa -> ghi i18n/bao_cao_tran.tsv (rút gọn câu dịch rồi dựng lại).
    python ui_da_ngon_ngu.py <ZOOM vào.dpa> <ZOOM ra.dpa>"""
import os
import re
import sys

import ui_kit_v28 as K
from ui_kit_v28 import W

HERE = os.path.dirname(os.path.abspath(__file__))
I18N = os.path.join(HERE, 'i18n')
LANGS = (  # khe, mã file, tên bản ngữ, tên tiếng Anh, phông (None = giữ phông khe 0 — chữ Latin)
    (2, 'fr', 'Français', 'French', None),
    (3, 'ar', 'العربية', 'Arabic', 'Segoe UI'),
    (4, 'pl', 'Polski', 'Polish', None),
    (5, 'ko', '한국어', 'Korean', 'OTL KR'),         # phông Hán / Hàn / Nhật = bản CẮT của ui_phong_rieng.py (gói nạp 71 -> ~10 MB)
    (6, 'km', 'ភាសាខ្មែរ', 'Khmer', 'Leelawadee UI'),
    (7, 'fil', 'Filipino', 'Filipino', None),
    (8, 'th', 'ภาษาไทย', 'Thai', 'Leelawadee UI'),
    (9, 'zh_TW', '繁體中文', 'Chinese (Traditional)', 'OTL TC'),
    (10, 'zh_CN', '简体中文', 'Chinese (Simplified)', 'OTL SC'),
    (11, 'id', 'Bahasa Indonesia', 'Indonesian', None),
    (12, 'ms', 'Bahasa Melayu', 'Malay', None),
    (13, 'ja', '日本語', 'Japanese', 'OTL JP'),
)
KHONG_CACH = {'zh_TW', 'zh_CN', 'ja'}          # ngắt được giữa hai chữ Hán / kana
FD = 'C:/Windows/Fonts/'
TEP_PHONG = {  # (tên, đậm) -> (tệp, chỉ số trong .ttc)
    ('Noto Sans', 0): ('NotoSans-Regular.ttf', 0), ('Noto Sans', 1): ('NotoSans-Bold.ttf', 0),
    ('Arial', 0): ('arial.ttf', 0), ('Arial', 1): ('arialbd.ttf', 0),
    ('Segoe UI', 0): ('segoeui.ttf', 0), ('Segoe UI', 1): ('segoeuib.ttf', 0),
    ('Leelawadee UI', 0): ('LeelawUI.ttf', 0), ('Leelawadee UI', 1): ('LeelaUIb.ttf', 0),
    ('Malgun Gothic', 0): ('malgun.ttf', 0), ('Malgun Gothic', 1): ('malgunbd.ttf', 0),
    ('Yu Gothic UI', 0): ('YuGothM.ttc', 1), ('Yu Gothic UI', 1): ('YuGothB.ttc', 1),
    ('Microsoft YaHei UI', 0): ('msyh.ttc', 1), ('Microsoft YaHei UI', 1): ('msyhbd.ttc', 1),
    ('Microsoft JhengHei UI', 0): ('msjh.ttc', 1), ('Microsoft JhengHei UI', 1): ('msjhbd.ttc', 1),
}
for _ho in ('TC', 'SC', 'JP', 'KR'):                     # phông cắt OTL (ui_phong_rieng.py) — đo bằng đúng file sẽ vào panel
    TEP_PHONG[('OTL ' + _ho, 0)] = (os.path.join(HERE, 'fonts', 'OTL%s.ttf' % _ho), 0)
    TEP_PHONG[('OTL ' + _ho, 1)] = (os.path.join(HERE, 'fonts', 'OTL%s-Bold.ttf' % _ho), 0)
CO_MIN = 12
CO_MIN_NHAN = 10   # nhãn một từ trong ô hẹp (vd 'Air' 30 px)
TXT = rb'=\d+\r\n((?:(?!\r\n)[\s\S])*)'
MACRO_CU, MACRO_MOI = 'IF $M1535 >= 2', 'IF $M1535 >= 14'


# ------------------------------------------------------------------ câu dịch
def _phang(s):
    return re.sub(r'\s*\r\n\s*', '¶', s.strip())


class BangDich:
    def __init__(self):
        self.so = {}
        for dong in open(os.path.join(I18N, 'nguon.tsv'), encoding='utf-8').read().splitlines()[1:]:
            c = dong.split('\t')
            self.so[c[5]] = int(c[0])
        self.dich = {}
        for _, ma, _, _, _ in LANGS:
            p = os.path.join(I18N, ma + '.tsv')
            d = {}
            if os.path.exists(p):
                for dong in open(p, encoding='utf-8').read().splitlines():
                    if '\t' in dong and dong[:1].isdigit():
                        k, v = dong.split('\t', 1)
                        d[int(k)] = v.strip()
            self.dich[ma] = d
        self.thieu = {}

    def _mot(self, en, ma):
        k = self.so.get(_phang(en))
        if k is None:
            return None
        v = self.dich[ma].get(k)
        if v is None:
            self.thieu.setdefault(ma, set()).add(k)
        return v

    def cau(self, en, ma, canh_bao=False, ds=False):
        """Câu dịch ('¶' = xuống dòng bắt buộc) hoặc None (giữ tiếng Anh).
        Ô tsv có thể ghi 'dài‖ngắn': mặc định lấy bản dài; ds=True trả cả danh sách để chọn bản vừa ô."""
        t = self._cau(en, ma, canh_bao)
        if t is None:
            return None
        return t.split('‖') if ds else t.split('‖')[0]

    def _cau(self, en, ma, canh_bao):
        if not en or not en.strip():
            return None
        if canh_bao:
            m = re.match(r'^(\d+) - (.*)$', en.strip(), re.S)
            if m:
                ma_cb, than = m.group(1), m.group(2)
                ack = than.startswith('AWAITING ACK - ')
                if ack:
                    than = than[len('AWAITING ACK - '):]
                t = self._mot(than, ma)
                if t is None:
                    return None
                if ack:
                    a = (self._mot('AWAITING ACK', ma) or 'AWAITING ACK').split('‖')[0]
                    t = '%s - %s' % (a, t)
                return '%s - %s' % (ma_cb, t)
        return self._mot(en, ma)


# ------------------------------------------------------------------ đo chữ, ngắt dòng
_fc = {}


def _phong(ten, dam, co):
    from PIL import ImageFont
    def duong(t):
        return t if os.path.isabs(t) else FD + t
    tep, ix = TEP_PHONG.get((ten, dam)) or TEP_PHONG.get((ten, 0)) or TEP_PHONG[('Noto Sans', dam)]
    if not os.path.exists(duong(tep)):
        tep, ix = TEP_PHONG.get((ten, 0)) or TEP_PHONG[('Noto Sans', 0)]
    k = (tep, ix, co)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(duong(tep), co, index=ix)
    return _fc[k]


def do_rong(s, ten, dam, co):
    return _phong(ten, dam, co).getlength(s) * (1.03 if dam else 1.0)


def buoc_dong(ten, co):
    a, d = _phong(ten, 0, co).getmetrics()
    return max(co * 1.375, a + d)


def _manh(p, ma):
    if ma in KHONG_CACH:
        return re.findall(r'[A-Za-z0-9°%.,:;/()\[\]+\-±…·→‹›#=<>$_]+\s*|[^\s][)）」』、。，．：；！？・ー]*\s*', p)
    return re.findall(r'\S+\s*', p)


def ngat(cau, ma, ten, dam, co, rong):
    dong = []
    for p in cau.split('¶'):
        hang = ''
        for t in _manh(p, ma):
            thu = hang + t
            if not hang or do_rong(thu.rstrip(), ten, dam, co) <= rong:
                hang = thu
            else:
                dong.append(hang.rstrip())
                hang = t.lstrip()
        dong.append(hang.rstrip())
    return dong


def vua(cau, ma, ten, dam, co0, rong, cao, nho=CO_MIN):
    """(các dòng, cỡ, đạt). Thử cỡ gốc rồi hạ cỡ chẵn tới nho (CO_MIN_NHAN chỉ áp cho nhãn một từ)."""
    if re.search(r'[\s¶]', cau.strip()):
        nho = max(nho, CO_MIN)
    cos = [co0] + [c for c in range(co0 - (co0 % 2) - (2 if co0 % 2 == 0 else 0), nho - 1, -2)]
    for co in cos:
        dong = ngat(cau, ma, ten, dam, co, rong)
        if max(do_rong(d, ten, dam, co) for d in dong) <= rong and len(dong) * buoc_dong(ten, co) <= cao + 2:
            return dong, co, True
    return dong, co, False


LE_NGANG = 6   # panel thật (LO103 21/10): chữ chạm mép hộp bị CẮT ('Consign') hoặc tự xuống dòng giữa từ ('ga / z')


def hop_cho_phep(en, ten0, dam, co0, w, h):
    """Bề rộng = hộp phần tử − lề (giới hạn CỨNG của panel, không nới theo mực tiếng Anh); chiều cao giữ max(hộp, tiếng Anh)."""
    dong = en.split('\r\n')
    c = max(h, len(dong) * buoc_dong(ten0, co0) - 2)
    return w - LE_NGANG, c


# ------------------------------------------------------------------ chèn khe
def _b(s):
    return s.encode('utf-16le') + b'\x00\x00'


def _dong_chu(k_len, s):
    b = _b(s)
    return ('\r\n%s=%d\r\n' % (k_len, len(b))).encode() + b


class Dung:
    def __init__(self, kit):
        self.kit, self.bd = kit, BangDich()
        self.tran, self.dem, self.ha_co_goc = [], {}, []

    def _dem(self, k, n=1):
        self.dem[k] = self.dem.get(k, 0) + n

    # -- [State] của một phần tử
    def _state(self, sid, pid, e, st):
        m = re.search(rb'\r\nFontSize1=([^\r\n]*)\r\nFontRatio1=([^\r\n]*)\r\nFontName1=([^\r\n]*)\r\nwTextLen1' + TXT, st)
        if not m or b'\r\nwTextLen2=' in st:
            return st
        en = W.getstr(st, 'wTextLen0')
        ten0 = W.getk(st, 'FontName0') or 'Noto Sans'
        co0 = int(float(W.getk(st, 'FontSize0') or 16))
        dam = 1 if W.getk(st, 'FontBold') == '1' else 0
        w, h = int(float(W.getk(e, 'Width') or 0)), int(float(W.getk(e, 'Height') or 0))
        ratio = m.group(2).decode()
        them = b''
        for khe, ma, _, _, phong in LANGS:
            ten = phong or ten0
            cau, co = None, co0
            if re.search(r'[A-Za-z]', en or ''):
                cau = self.bd.cau(en, ma, ds=True)
            if cau is None:
                chu = en
                if phong:
                    co = co0
            else:
                rong, cao = hop_cho_phep(en, ten0, dam, co0, w, h) if w and h else (9999, 9999)
                # bản dài trước, không vừa mới dùng bản ngắn; hết cách mới cho nhãn một từ xuống CO_MIN_NHAN
                for nho, ban in [(n, b) for n in (CO_MIN, CO_MIN_NHAN) for b in cau]:
                    dong, co, dat = vua(ban, ma, ten, dam, co0, rong, cao, nho)
                    if dat:
                        break
                cau = ban
                chu = '\r\n'.join(dong)
                if not dat:
                    self.tran.append((sid, pid, ma, en.replace('\r\n', '¶'), cau, co, w, h))
                elif co < co0:
                    self._dem('ha_co')
                self._dem('dich')
            them += ('\r\nFontSize%d=%d\r\nFontRatio%d=%s\r\nFontName%d=%s' % (khe, co, khe, ratio, khe, ten)).encode()
            them += _dong_chu('wTextLen%d' % khe, chu)
        self._dem('state')
        ra = st[:m.end()] + them + st[m.end():]
        if w:
            ra = self._ha_co_goc(sid, pid, ra, w, dam)
        return ra

    def _ha_co_goc(self, sid, pid, st, w, dam):
        """Khe 0 (EN) và 1 (VI) có sẵn: dòng nào rộng hơn hộp − lề quá 2 px thì hạ cỡ chữ (giữ nguyên câu) — chủ máy 21/10:
        'Auto roast ≥ 2 batche / s' trên panel thật."""
        for khe in (0, 1):
            chu = W.getstr(st, 'wTextLen%d' % khe)
            # chỉ CÂU CHỮ (≥ 2 từ có chữ cái): ô số mẫu '123.4', dấu ':' / '%' trong ô hẹp là thiết kế cố ý, không đụng
            if not chu or len(re.findall(r'[^\W\d_]{2,}', chu)) < 2:
                continue
            ten = W.getk(st, 'FontName%d' % khe) or 'Noto Sans'
            co0 = int(float(W.getk(st, 'FontSize%d' % khe) or 16))
            dong = chu.split('\r\n')

            def rong(co):
                return max(do_rong(d, ten, dam, co) for d in dong)
            if rong(co0) <= w - LE_NGANG + 2:
                continue
            co = co0
            while co > max(CO_MIN, co0 - 2) and rong(co) > w - LE_NGANG:     # tối đa 2 cỡ — câu gốc chỉ tràn nhẹ
                co -= 1
            if co < co0:
                st = W.setk(st, 'FontSize%d' % khe, co)
                self._dem('ha_co_goc')
                self.ha_co_goc.append((sid, pid, khe, chu.replace('\r\n', '¶'), co0, co))
        return st

    # -- khối [Element]: đơn vị, mô tả, bàn phím
    def _element(self, e):
        m = re.search(rb'\r\nUnitFontSize1=([^\r\n]*)\r\nUnitFontName1=([^\r\n]*)\r\nUnitTextLen1' + TXT, e)
        if m and b'\r\nUnitTextLen2=' not in e:
            en, co, ten = W.getstr(e, 'UnitTextLen0'), m.group(1).decode(), W.getk(e, 'UnitFontName0') or m.group(2).decode()
            them = b''.join(('\r\nUnitFontSize%d=%s\r\nUnitFontName%d=%s' % (k, co, k, ten)).encode() + _dong_chu('UnitTextLen%d' % k, en)
                            for k, *_ in LANGS)
            e = e[:m.end()] + them + e[m.end():]
            self._dem('don_vi')
        m = re.search(rb'\r\nwDescTextLen1' + TXT, e)
        if m and b'\r\nwDescTextLen2=' not in e:
            en = W.getstr(e, 'wDescTextLen0')
            e = e[:m.end()] + b''.join(_dong_chu('wDescTextLen%d' % k, en) for k, *_ in LANGS) + e[m.end():]
            self._dem('mo_ta')
        return self._ban_phim(e, b'')

    def _ban_phim(self, blk, tien_to):
        """wKPFStringLenIII-001 + chữ + KPFontSizeIII-001 + KPFontNameIII-001 (tien_to: b'' phần tử, b'GA'.. bàn phím chung)."""
        p = re.compile(rb'\r\n' + tien_to + rb'wKPFStringLen(\d{3})-001' + TXT + rb'\r\n' + tien_to + rb'KPFontSize\1-001=([^\r\n]*)\r\n'
                       + tien_to + rb'KPFontName\1-001=([^\r\n]*)')
        ra, vt = [], 0
        for m in p.finditer(blk):
            i = m.group(1).decode()
            if (tien_to.decode() + 'wKPFStringLen%s-002=' % i).encode() in blk:
                continue
            en = W.getstr(blk[m.start() - 2000 if m.start() > 2000 else 0:m.end()], tien_to.decode() + 'wKPFStringLen%s-000' % i)
            them = b''
            for khe, ma, _, _, phong in LANGS:
                cau = self.bd.cau(en, ma) or en
                them += _dong_chu('%swKPFStringLen%s-%03d' % (tien_to.decode(), i, khe), cau.replace('¶', ' '))
                them += ('\r\n%sKPFontSize%s-%03d=%s\r\n%sKPFontName%s-%03d=%s' % (
                    tien_to.decode(), i, khe, m.group(3).decode(), tien_to.decode(), i, khe, phong or m.group(4).decode())).encode()
            ra += [blk[vt:m.end()], them]
            vt = m.end()
            self._dem('ban_phim')
        return b''.join(ra) + blk[vt:] if ra else blk

    # -- các họ nằm ngoài phần tử
    def _ho_don(self, ini, k_len, canh_bao=False, dich=True):
        """Họ một dòng chữ 'k_lenIII-001' / 'k_len001': chèn -002..-013 ngay sau khe 1."""
        co_iii = '%s' in k_len
        p = re.compile(rb'\r\n' + (k_len.replace('%s', '(\\d{3})-').encode() if co_iii else k_len.encode()) + rb'001' + TXT)
        ra, vt = [], 0
        for m in p.finditer(ini):
            iii = m.group(1).decode() + '-' if co_iii else ''
            khoa = k_len.replace('%s', '') if co_iii else k_len
            if (('\r\n%s%s002=' % (khoa, iii)).encode() in ini[m.end():m.end() + 4000]):
                continue
            goc = ini[max(0, m.start() - 4000):m.start() + 4]
            en = W.getstr(goc[goc.rfind(('\r\n%s%s000=' % (khoa, iii)).encode()):], '%s%s000' % (khoa, iii))
            them = b''
            for khe, ma, *_ in LANGS:
                cau = (self.bd.cau(en, ma, canh_bao) if dich else None) or en
                them += _dong_chu('%s%s%03d' % (khoa, iii, khe), cau.replace('¶', ' '))
            ra += [ini[vt:m.end()], them]
            vt = m.end()
            self._dem(khoa)
        return b''.join(ra) + ini[vt:] if ra else ini

    def _tieu_de_man(self, ini):
        p = re.compile(rb'\r\nwTitleTextLen001' + TXT + rb'\r\nTitleTextFontName001=([^\r\n]*)\r\nTitleTextFontSize001=([^\r\n]*)')
        ra, vt = [], 0
        for m in p.finditer(ini):
            goc = ini[max(0, m.start() - 600):m.start() + 4]
            en = W.getstr(goc[goc.rfind(b'\r\nwTitleTextLen000='):], 'wTitleTextLen000')
            them = b''
            for khe, ma, _, _, phong in LANGS:
                them += _dong_chu('wTitleTextLen%03d' % khe, self.bd.cau(en, ma) or en)
                them += ('\r\nTitleTextFontName%03d=%s\r\nTitleTextFontSize%03d=%s' % (
                    khe, phong or m.group(2).decode(), khe, m.group(3).decode())).encode()
            ra += [ini[vt:m.end()], them]
            vt = m.end()
            self._dem('tieu_de_man')
        return b''.join(ra) + ini[vt:] if ra else ini

    def _khai_bao(self, ini):
        i = ini.find(b'\r\nLanguageEnable1=1')
        if i < 0 or b'\r\nwLanguageNameLen2=' in ini:
            raise K.LoiKit('Z64: [Multi-Language] lạ hoặc đã có khe 2')
        j = i + len(b'\r\nLanguageEnable1=1')
        them = b''
        for khe, _, ten, _, phong in LANGS:
            them += _dong_chu('wLanguageNameLen%d' % khe, ten)
            them += ('\r\nLanguageFlag%d=0\r\nLanguageValue%d=%d\r\nLanguageFontName%d=%s\r\nLanguageFontSize%d=16\r\nLanguageEnable%d=1'
                     % (khe, khe, khe, khe, phong or 'Noto Sans', khe, khe)).encode()
        return ini[:j] + them + ini[j:]

    def _macro(self):
        import ui_g3 as G3
        kit = self.kit
        kit.flush()
        a, b, key = G3.TM._macro_span(kit.ini, None, None, 'ClockMacro', None)
        cu = bytes(kit.ini[a:b])
        b_cu = G3.mcc.build([G3.mcc.compile_line(MACRO_CU)])[len(G3.mcc.HDR):]
        b_moi = G3.mcc.build([G3.mcc.compile_line(MACRO_MOI)])[len(G3.mcc.HDR):]
        than = cu[cu.index(b'\r\n') + 2:]
        if than.count(b_cu) != 1:
            raise K.LoiKit('Z64: macro chặn $M1535 >= 2 thấy %d lần' % than.count(b_cu))
        # dòng macro biên dịch độc lập (như G3.noi_cuoi_macro): thay nguyên dòng, cập nhật độ dài khối
        than = than.replace(b_cu, b_moi)
        kit.ini = kit.ini[:a] + ('%s=%d\r\n' % (key, len(than))).encode() + than + kit.ini[b:]

    def chay(self):
        kit = self.kit
        kit.flush()
        if b'\r\nwLanguageNameLen2=' in bytes(kit.ini):
            return {'da_co': True}
        for sid in map(str, W.screen_ids(kit.ini)):
            items = kit._open(sid)
            for it in items:
                pid = W.getk(it[0], 'nPartsID')
                it[1] = [self._state(sid, pid, it[0], st) for st in it[1]]
                it[0] = self._element(it[0])
            kit._dirty = True
            kit.flush()
        ini = bytes(kit.ini)
        ini = self._khai_bao(ini)
        for tt in (b'GA', b'GB', b'GD', b'GH'):
            ini = self._ban_phim(ini, tt)
        ini = self._ho_don(ini, 'wMessageLen%s', canh_bao=True)
        ini = self._ho_don(ini, 'wTitleLen%s')
        ini = self._ho_don(ini, 'wTextLen%s', dich=False)
        ini = self._ho_don(ini, 'wScreenDESCTextLen', dich=False)
        ini = self._tieu_de_man(ini)
        kit.ini = bytearray(ini) if isinstance(kit.ini, bytearray) else ini
        self._macro()
        kit.flush()
        self._bao_cao()
        return dict(self.dem, tran=len(self.tran), thieu={k: len(v) for k, v in self.bd.thieu.items()})

    def _bao_cao(self):
        with open(os.path.join(I18N, 'bao_cao_tran.tsv'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('man\tpid\tma\ten\tdich\tco\trong\tcao\n')
            for r in self.tran:
                f.write('\t'.join(str(x) for x in r) + '\n')
        with open(os.path.join(I18N, 'bao_cao_ha_co_goc.tsv'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('man\tpid\tkhe\tchu\tco_cu\tco_moi\n')
            for r in self.ha_co_goc:
                f.write('\t'.join(str(x) for x in r) + '\n')


def dung(kit):
    return Dung(kit).chay()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    K.dung_font('Noto Sans')
    k_ = K.Kit28(src=sys.argv[1], kiem_nguon=False)
    print('Z64 da ngon ngu: %s' % dung(k_))
    print(k_.save(sys.argv[2]))
