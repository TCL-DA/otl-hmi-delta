# -*- coding: utf-8 -*-
"""L48 (07/10/2026): đợt H — gộp bản thử xưởng 07/10 (T-B6 … T-B9, chạy mẻ thật 0 lỗi) vào bản phát hành (_script/ui_g4h.py).
Chủ máy chốt ở xưởng: "không nên khoá các nút" (bỏ khoá B6), đồ thị đủ mẻ 22 phút + trục 0–400, RoR max, lưu mẻ ra USB.
Mọi mục gói 'AP4b' (mục gói AP4 vẫn hiệu lực; bài kiểm L46/L47 ở gói AP4 giữ nguyên nghĩa):
  · doi_phan_tu  KHOA-L48  1:2, 1:36, 2:11, 2:149 InterLockVar {Link2}1@B6 -> None (đảo quyết định DOCK-01b của L22 — chủ máy L48)
                 TRUC-L48  đồ thị 2:77 trục 300 -> 400 °C (CurveMax, LineCurveMax1…60), MainScale 7 -> 9
  · them_phan_tu DOCK-04e-L48 / DOCK-04f-L48 (bản sao 2:149 / 2:11 không khoá) · C-DT-01-L48 (bản sao đồ thị trục 400)
  · dia_chi_moi  W40044 / W40045 (max RoR TP->FCs, giây TP->max — firmware roastMarkTask, commit 51eba14)
  · macro        DH-L48 macro đồng hồ nối cuối: $942 (cờ ghi đồ thị), $600…$618, $620…$626 (số liệu cho web PC + Lua)
  · muc_cau_hinh HIS-L48 [History] / LUA-L48 [LuaData] = đúng khối của bản thử T-B9 (luật mới L48 ở ui_guard2)
Sao lưu bản trước vào luu-tru/truoc-L48/ (một lần). Chạy lại được.
    python sua_cho_phep_l48.py"""
import copy
import hashlib
import json
import os
import shutil
import sys

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HS)), '_script'))
import ui_guard2 as G  # noqa: E402

F = os.path.join(HS, 'thiet-ke', 'cho-phep-doi-chuc-nang.json')
BK = os.path.join(HS, 'luu-tru', 'truoc-L48')
GHI_CHU = '; AP4b L48 07/10/2026 (dot H: gop ban thu xuong T-B6..T-B9 - bo khoa B6, do thi 25 phut / 0-400, RoR max, USB, Lua)'
GOI = 'AP4b'
YC = 'L48 (chu may chot o xuong 07/10; ban thu T-B6..T-B9 chay me that 0 loi)'
TB9 = os.path.join(HS, 'thu-nghiem', 'AP4', 'nap', 'T-B9_nap.dpa').replace('\\', '/')
TB10 = os.path.join(HS, 'thu-nghiem', 'AP4', 'nap', 'T-B10_nap.dpa').replace('\\', '/')    # ui_g4h.py tb10
TRUC = ['CurveMax'] + ['LineCurveMax%d' % i for i in range(1, 61)]


def dat(ds, muc):
    for i, m in enumerate(ds):
        if m.get('ma') == muc['ma']:
            ds[i] = muc
            return
    ds.append(muc)


def tim(ds, ma):
    return [m for m in ds if m.get('ma') == ma][0]


def main():
    os.makedirs(BK, exist_ok=True)
    if not os.path.exists(os.path.join(BK, os.path.basename(F))):
        shutil.copy2(F, BK)
    d = json.load(open(F, encoding='utf-8'))
    if GHI_CHU not in d['ban']:
        d['ban'] += GHI_CHU
    dat(d['doi_phan_tu'], {'ma': 'KHOA-L48', 'yeu_cau': YC + '; dao DOCK-01b (L22)', 'goi': GOI, 'pt': ['1:2', '1:36', '2:11', '2:149'],
                           'khoa': {'InterLockVar': 'None'},
                           'ly_do': 'bo khoa lien dong {Link2}1@B6: firmware ep B6 = 0 moi vong va khong cho nao dat 1 -> khoa khong bao ve gi; '
                                    'panel that chan nut Mixer / Cooling (do 07/10). Chu may: "khong nen khoa cac nut" (ban thu T-B6)'})
    dat(d['doi_phan_tu'], {'ma': 'TRUC-L48', 'yeu_cau': YC, 'goi': GOI, 'pt': ['2:77'],
                           'khoa': dict({k: '400' for k in TRUC}, MainScale='9'),
                           'ly_do': 'ET thuong > 300 C (truc cu 0-300 cat mat ET) -> truc 0-400, vach 50 C (MainScale 9) (ban thu T-B2)'})
    for ma in ('DOCK-04e', 'DOCK-04f'):
        m = copy.deepcopy(tim(d['them_phan_tu'], ma))
        m.update(ma=ma + '-L48', yeu_cau=m['yeu_cau'] + '; ' + YC, goi=GOI)
        m['khac']['InterLockVar'] = ['None']
        m['ly_do'] = m['ly_do'] + ' — L48: ban sao KHONG khoa B6 (nhu KHOA-L48 tren nut goc)'
        dat(d['them_phan_tu'], m)
    m = copy.deepcopy(tim(d['them_phan_tu'], 'C-DT-01'))
    m.update(ma='C-DT-01-L48', yeu_cau=m['yeu_cau'] + '; ' + YC, goi=GOI)
    m['khac'].update({k: ['400'] for k in TRUC}, MainScale=['9'])
    m['ly_do'] = m['ly_do'] + ' — L48: truc 0-400 nhu TRUC-L48'
    dat(d['them_phan_tu'], m)
    d['dia_chi_moi']['{Link2}1@W40044'] = 'max RoR BT tu TP toi FCs, x100 nhu RoR (firmware roastMarkTask, MAXROR_W) — dong "RoR max" man 2 (L48)'
    d['dia_chi_moi']['{Link2}1@W40045'] = 'so giay tu day TP toi luc dat max RoR (firmware MAXROR_SEC_W) — dong "RoR max" man 2 (L48)'
    dat(d['macro'], {'ma': 'DH-L48', 'yeu_cau': YC, 'goi': GOI, 'noi': 'Application.ClockMacroLen',
                     'luat': {'chi_noi_cuoi': True,
                              'duoc_ghi': ['$942'] + ['$%d' % n for n in range(600, 619)] + ['$%d' % n for n in range(620, 627)]},
                     'ly_do': '$942 = (W40058 == 1): co ghi do thi (dieu kien History 1, panel khong doc coil Link2 B1); $600..$616 chep '
                              'W40060..69, W40044..48, W40058, W40049 cho web PC (cong 502 chi phoi $0..$1023) + Lua; $617 / $618 nhip '
                              'cat file USB khi $615 1 -> 0; $620..$625 gio HMI W40033..38 cho Lua (os.date lam sap Lua); $626 = W40041'})
    sec = G.chup(TB9)[0]['sec']
    sha = hashlib.sha256(open(TB9, 'rb').read()).hexdigest()[:16]
    sec10 = G.chup(TB10)[0]['sec']
    sha10 = hashlib.sha256(open(TB10, 'rb').read()).hexdigest()[:16]
    d['muc_cau_hinh'] = [
        {'ma': 'HIS-L48', 'yeu_cau': YC, 'goi': GOI, 'muc': 'History#1', 'sha1_12': sec['History#1'], 'tep_mau': TB9, 'sha256_16': sha,
         'ly_do': 'bo ghi 1 (do thi): dieu kien $942.0 (T-B1), chu ky 5760 -> 9000 ms ~ 25 phut / khung (T-B2); them bo ghi 2 ra USB '
                  '(HoldPlace02 = 2, $600 x 17, 9 s, nhieu file OTL30A_, cat file theo $617.0 — T-B7U); HistoryCount = 2'},
        {'ma': 'LUA-L48', 'yeu_cau': YC + '; PH (L48): HMIApp khong co pcall', 'goi': GOI, 'muc': 'LuaData#1',
         'sha1_12': sec10['LuaData#1'], 'tep_mau': TB10, 'sha256_16': sha10,
         'ly_do': 'Lua ghi me + su kien vao the nho EM0 (USB tren HMI) va phuc vu web doc tu xa $500..$515 (T-B8L, T-B9); '
                  'nguon thu-nghiem/AP4/lua_ghi_me_usb.lua; khong dung os.date (lam sap may Lua cua panel). L48: T-B9 goi pcall -> '
                  'HMIApp bao "attempt to call a nil value (global pcall)", Lua chet; T-B10 = T-B9 + Lua dung pcall neu co, khong '
                  'thi goi thang, $515 = co pcall. T-B10 CHUA chay panel that — nap thu truoc khi phat hanh'}]
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('L48: KHOA-L48, TRUC-L48, DOCK-04e/f-L48, C-DT-01-L48, W40044/45, DH-L48, HIS-L48 %s, LUA-L48 %s'
          % (sec['History#1'], sec['LuaData#1']))


if __name__ == '__main__':
    main()
