# -*- coding: utf-8 -*-
"""Phông RIÊNG cho HMI 14 ngôn ngữ (21/10/2026). Nạp bản ZOOM102 lên panel thật báo 'Insufficient space': DIAScreen nhét NGUYÊN
bộ phông Hán / Hàn / Nhật vào gói nạp (JhengHei UI 21 MB, YaHei UI 20 MB, Malgun 13 MB, Yu Gothic UI 13 MB — gói 71 MB, bản cũ
8,6 MB). Chủ máy: "tự tạo font".
-> Cắt mỗi phông CHỈ còn chữ HMI dùng (sổ câu i18n/nguon.tsv + câu dịch của khe đó + ASCII / Latin-1 / Latin mở rộng cho tên hồ
   sơ gõ bằng bàn phím Latin), đổi tên họ 'OTL …', cài cho người dùng hiện tại (không cần quyền admin), Z64 dùng tên đó.
   Thêm chữ mới vào tsv thì CHẠY LẠI file này trước Z64 (chữ thiếu trong phông -> ô vuông trên panel).
    python ui_phong_rieng.py          (tạo + cài; in cỡ từng phông)"""
import ctypes
import os
import shutil
import sys
import winreg

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
I18N = os.path.join(HERE, 'i18n')
RA = os.path.join(HERE, 'fonts')
FD = 'C:/Windows/Fonts/'
DICH_USER = os.path.join(os.environ['LOCALAPPDATA'], 'Microsoft', 'Windows', 'Fonts')
PHONG = {  # tên họ mới: (mã tsv, (tệp, chỉ số) thường, (tệp, chỉ số) đậm)
    'OTL TC': ('zh_TW', ('msjh.ttc', 1), ('msjhbd.ttc', 1)),
    'OTL SC': ('zh_CN', ('msyh.ttc', 1), ('msyhbd.ttc', 1)),
    'OTL JP': ('ja', ('YuGothM.ttc', 1), ('YuGothB.ttc', 1)),
    'OTL KR': ('ko', ('malgun.ttf', 0), ('malgunbd.ttf', 0)),
}
CHU_NEN = ''.join(map(chr, list(range(0x20, 0x7F)) + list(range(0xA0, 0x250)) + list(range(0x1E00, 0x1F00))
                      + list(range(0x2010, 0x2070)) + [0x2122, 0x2190, 0x2192, 0x2212, 0x2264, 0x2265, 0x2713, 0x25B2, 0x25BC]))


def _chu(ma):
    s = set(CHU_NEN)
    for f in ('nguon.tsv', ma + '.tsv'):
        s.update(open(os.path.join(I18N, f), encoding='utf-8').read())
    return ''.join(sorted(c for c in s if c not in '\r\n\t'))


def _doi_ten(font, ho, dam):
    kieu = 'Bold' if dam else 'Regular'
    nt = font['name']
    nt.names = [n for n in nt.names if n.nameID not in (1, 2, 3, 4, 6, 16, 17, 21, 22)]
    for nid, v in ((1, ho), (2, kieu), (3, '%s %s OTL 2026-10-21' % (ho, kieu)), (4, ho if not dam else '%s Bold' % ho),
                   (6, ('%s-%s' % (ho, kieu)).replace(' ', ''))):
        nt.setName(v, nid, 3, 1, 0x409)
        nt.setName(v, nid, 1, 0, 0)
    font['OS/2'].fsType = 0
    font['OS/2'].fsSelection = (font['OS/2'].fsSelection & ~0x61) | (0x20 if dam else 0x40)
    font['head'].macStyle = 1 if dam else 0


def tao(ho, ma, nguon, dam):
    tep, ix = nguon
    font = TTFont(FD + tep, fontNumber=ix)
    op = subset.Options()
    op.layout_features = ['*']
    op.name_IDs = ['*']
    op.name_languages = ['*']
    op.hinting = False
    op.notdef_outline = True
    op.glyph_names = False
    sub = subset.Subsetter(op)
    sub.populate(text=_chu(ma))
    sub.subset(font)
    _doi_ten(font, ho, dam)
    os.makedirs(RA, exist_ok=True)
    ra = os.path.join(RA, '%s%s.ttf' % (ho.replace(' ', ''), '-Bold' if dam else ''))
    font.save(ra)
    return ra


def cai(tep, ten_reg):
    """Cài cho người dùng hiện tại: chép vào %LOCALAPPDATA%\\Microsoft\\Windows\\Fonts + khoá HKCU + AddFontResource."""
    os.makedirs(DICH_USER, exist_ok=True)
    dich = os.path.join(DICH_USER, os.path.basename(tep))
    gdi = ctypes.windll.gdi32
    if os.path.exists(dich):
        gdi.RemoveFontResourceW(dich)
    shutil.copyfile(tep, dich)
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows NT\CurrentVersion\Fonts', 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, ten_reg, 0, winreg.REG_SZ, dich)
    if not gdi.AddFontResourceW(dich):
        raise OSError('AddFontResource lỗi: %s' % dich)
    return dich


def lam():
    kq = []
    for ho, (ma, thuong, dam) in PHONG.items():
        for nguon, d in ((thuong, False), (dam, True)):
            t = tao(ho, ma, nguon, d)
            cai(t, '%s%s (TrueType)' % (ho, ' Bold' if d else ''))
            kq.append((os.path.basename(t), round(os.path.getsize(t) / 1e6, 2)))
    ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001D, 0, 0, 0x0002, 1000, None)   # WM_FONTCHANGE
    return kq


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for r in lam():
        print(r)
