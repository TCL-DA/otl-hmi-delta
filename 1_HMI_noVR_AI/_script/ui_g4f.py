# -*- coding: utf-8 -*-
"""Đợt F của HMI OTL-30A v28 — L46 (06/10/2026, chủ máy: "sửa luôn theo hướng đó").

Đo trên PANEL THẬT (thu-nghiem/AP4/thi_nghiem_coil*.py, kiem_khoa_coil.py, kiem_coil3.py): sau địa chỉ {Link2}1@B… (link Modbus RTU,
panel là máy phụ) có HAI vùng nhớ — ẩn / hiện đọc vùng MACRO HMI ghi; đèn và khoá liên động đọc vùng BOARD ghi. Hệ quả:
  · cờ HMI tự tính (B3, B4, B5, B8, B10…B19) -> đèn / khoá theo chúng KHÔNG chạy trên máy thật (khoá START, đổi chế độ, gas, xoá, nhiệt nạp)
  · coil do board ghi (B1, B2, B6) -> ẩn / hiện theo chúng ra rác (Kit.them_chu nay dựng bằng đèn — ui_kit_v28 L46)
HMIApp không lộ cả hai. Sửa:
  1. macro nền: ngay sau mỗi BITON / BITOFF cờ HMI chèn '$9(20+n) = 1 / 0' (vá đúng bước ui_g3.dung sinh macro nền — NenNoiBo)
  2. macro đồng hồ: nối CUỐI khối tính $928 (B8 theo W40023), $930 / $931 (B10 / B11 theo $M47) — chép đúng từng nhánh IF của v26
     ($M47 ngoài 0 / 1 thì cả hai giữ nguyên, như B10 / B11)
  3. lượt cuối: mọi InterLockVar / ReadVar / VisibleVar = {Link2}1@Bn (n là cờ HMI) -> '$9(20+n).0'
    python ui_g4f.py dung     # A -> … -> E -> F -> OTL-30A-AI-<MMDD>-v28-AP4F.dpa + bằng chứng + bộ gác
    python ui_g4f.py gac
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import ui_kit_v28 as K  # noqa: E402
import ui_g3 as G3  # noqa: E402
import ui_g4b as G4B  # noqa: E402
import ui_g4c as G4C  # noqa: E402
import ui_g4d as G4D  # noqa: E402
import ui_g4e as G4E  # noqa: E402
import ui_macro28 as MC  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

LK = '{Link2}1@B'
CO_HMI = MC.CO_HMI_L46                                             # cờ do macro HMI tính (board chỉ ghi B1, B2, B6)
NOI = {n: '$%d' % (920 + n) for n in CO_HMI}                      # Bn -> word nội bộ $9(20+n); phần tử đọc bit 0
KEY = ('InterLockVar', 'ReadVar', 'VisibleVar')
RX_LENH = re.compile(r'^(\s*)(BITON|BITOFF)\s*\(?\s*\{Link2\}1@B(\d+)\s*\)?\s*$')
MACRO_DH = '''#v28 L46: co noi bo cho B8, B10, B11 (panel that: den / khoa doc coil Link2 do macro HMI ghi luon = 0)
IF {Link2}1@W40023 == 1
	$928 = 1
ELSE
	$928 = 0
ENDIF
IF $M47 == 0
	$930 = 0
	$931 = 1
ENDIF
IF $M47 == 1
	$930 = 1
	$931 = 0
ENDIF
'''


def chen_noi_bo(dong):
    """Dòng macro (chữ) -> chèn '$9xx = 1/0' ngay sau mỗi BITON / BITOFF cờ HMI, cùng thụt lề."""
    ra = []
    for x in dong:
        ra.append(x)
        m = RX_LENH.match(x)
        if m and int(m.group(3)) in NOI:
            ra.append('%s%s = %d' % (m.group(1), NOI[int(m.group(3))], 1 if m.group(2).upper() == 'BITON' else 0))
    return ra


class NenNoiBo:
    """ui_g3.dung sinh lại macro nền SAU móc -> vá đúng bước sinh (như ui_g4e.DenCanThap; lồng TRONG DenCanThap)."""
    def __enter__(self):
        self.goc = G3.MM.nen
        goc = self.goc
        G3.MM.nen = lambda dong: chen_noi_bo(goc(dong))
        return self

    def __exit__(self, *_):
        G3.MM.nen = self.goc


def doi_tro(k):
    """Mọi phần tử, mọi màn: InterLockVar / ReadVar / VisibleVar = {Link2}1@Bn (n cờ HMI) -> '$9(20+n).0'. Trả số khoá đã đổi."""
    k.flush()
    n_doi = 0
    for sid in [str(s) for s in W.screen_ids(k.ini)]:
        items, doi = [], False
        for el, sts in W.elements_of(k.ini, sid):
            el = bytes(el)
            for key in KEY:
                v = W.getk(el, key)
                m = re.fullmatch(r'\{Link2\}1@B(\d+)', v or '')
                if m and int(m.group(1)) in NOI:
                    el = W.setk(el, key, NOI[int(m.group(1))] + '.0')
                    n_doi += 1
                    doi = True
            items.append((el, [bytes(s) for s in sts]))
        if doi:
            k.ini = W._rebuild_screen(k.ini, sid, items)
    return n_doi


def chuoi_f(d):
    G4E.chuoi_e(d)
    k = d.k
    n = doi_tro(k)
    m = G3.noi_cuoi_macro(k, 'ClockMacro', MACRO_DH)
    d.viec.append('đợt F (L46): %d khoá / đèn / ẩn-hiện chuyển sang cờ nội bộ $920…$939; macro đồng hồ nối %d dòng' % (n, m))


def dung_f():
    os.makedirs(G4B.RA, exist_ok=True)
    with G4E.DenCanThap(), NenNoiBo():
        o, h = G3.dung(out=G4B.out_cua('F'), them=chuoi_f, ra_json=G4B.RA + '/dung_AP4F.json')
    print('  ra %s %s' % (os.path.basename(o), h))
    G4C.bang_chung_tt(o)
    G4E.bang_chung_xoa(o)
    return o, h


def gac_f(phat_hanh=False):
    G4B.MAN_DOT.setdefault('C', G4C.MAN_C)
    G4B.MAN_DOT.setdefault('D', G4D.MAN_D)
    G4B.MAN_DOT.setdefault('E', ('1',))
    return G4B.gac('E', phat_hanh=phat_hanh)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = sys.argv[1] if len(sys.argv) > 1 else 'dung'
    if lenh == 'dung':
        dung_f()
    if lenh in ('dung', 'gac'):
        import ui_guard2 as G
        r = G.chay(K.SRC, G4B.out_cua('F'), goi='AP4', kieu=('2',) + G4E.G4.MAN_A + tuple(G4B.MAN_DOT['B']) + tuple(G4C.MAN_C)
                   + tuple(G4D.MAN_D) + ('1',), ra=G4B.RA + '/gac_AP4F.json')
        print('BỘ GÁC (đợt F): %d vi phạm chức năng · %d vi phạm kiểu · %d đổi được phép' % (
            len(r['vi_pham_chuc_nang']), len(r['vi_pham_kieu']), len(r['doi_duoc_phep'])))
        for v in (r['vi_pham_chuc_nang'] + r['vi_pham_kieu'])[:80]:
            print('  ', str(v)[:250])
