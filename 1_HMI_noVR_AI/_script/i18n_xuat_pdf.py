# -*- coding: utf-8 -*-
"""Xuất bản dịch MỘT ngôn ngữ ra PDF để người bản ngữ soát (21/10/2026, chủ máy: "tách bản dịch ba lan ra đi, pdf").
Hai phần: màn HMI (i18n/nguon.tsv + <mã>.tsv) và web 6081 (i18n/web_nguon.tsv + web/<mã>.tsv). Mỗi dòng: số · English · bản dịch;
bản ngắn cho ô hẹp ('dài‖ngắn') ghi kèm. HTML -> PDF bằng Chrome headless, luật xuống dòng của skill pdf-xuong-dong.
    python i18n_xuat_pdf.py pl"""
import html
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
I18N = os.path.join(HERE, 'i18n')
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
TEN = {'pl': ('Polish', 'Polski'), 'fr': ('French', 'Français'), 'ar': ('Arabic', 'العربية'), 'ko': ('Korean', '한국어'),
       'km': ('Khmer', 'ភាសាខ្មែរ'), 'fil': ('Filipino', 'Filipino'), 'th': ('Thai', 'ภาษาไทย'), 'zh_TW': ('Chinese (Traditional)', '繁體中文'),
       'zh_CN': ('Chinese (Simplified)', '简体中文'), 'id': ('Indonesian', 'Bahasa Indonesia'), 'ms': ('Malay', 'Bahasa Melayu'),
       'ja': ('Japanese', '日本語')}
CSS = """
@page { size: A4; margin: 14mm 12mm 14mm 12mm; }
body { font: 10pt 'Noto Sans', 'Segoe UI', sans-serif; color: #1C1917; margin: 0; }
h1 { font-size: 17pt; margin: 0 0 2mm; } h2 { font-size: 13pt; margin: 7mm 0 2mm; border-bottom: 1.5px solid #44403C; padding-bottom: 1mm; }
.dau { color: #57534E; margin: 0 0 4mm; font-size: 9.5pt; }
table { width: 100%; border-collapse: collapse; table-layout: fixed; }
th { background: #44403C; color: #fff; text-align: left; font-weight: 600; padding: 2mm; }
td { border-bottom: 0.5px solid #D6D3D1; padding: 2.4mm 2mm; vertical-align: top; }   /* hàng cách rõ: mỗi ô là một đoạn */
td.so { color: #78716C; font-variant-numeric: tabular-nums; }
td.dich { font-weight: 500; }
.ngan { display: block; color: #57534E; font-size: 8.5pt; margin-top: 0.8mm; }
.trong { color: #A8A29E; font-style: italic; }
.ngat { color: #B91C1C; font-weight: 600; }
thead { display: table-header-group; }
p, li, td, th, dd, figcaption, .note { text-wrap: pretty; }
h1, h2, h3, h4, th, .title, caption { text-wrap: balance; }
* { hyphens: manual; overflow-wrap: normal; word-break: normal; }
.nb { white-space: nowrap; }
h1, h2, h3, h4 { break-after: avoid; }
tr, li, figure, .step, .card, .note { break-inside: avoid; }
p { orphans: 3; widows: 3; }
"""


def _doc(p, cot):
    ra = []
    for d in open(p, encoding='utf-8').read().splitlines()[1:]:
        c = d.split('\t')
        ra.append((int(c[0]), c[cot]))
    return ra


def _dich(p):
    d = {}
    if os.path.exists(p):
        for dong in open(p, encoding='utf-8').read().splitlines():
            if '\t' in dong and dong[:1].isdigit():
                k, v = dong.split('\t', 1)
                d[int(k)] = v.strip()
    return d


NB = ' '


def _mot_dong(s):
    """Luật pdf-xuong-dong cho một dòng ô bảng: số dính đơn vị, ngoặc ngắn / cụm a–b không tách, hai từ cuối dính nhau."""
    s = re.sub(r'([\d}])\s+(°C|%|kg|min|s|g/l|Pa|pts|pkt|°C/min)(?=[\s.,;:)]|$)', r'\1' + NB + r'\2', s)
    s = re.sub(r'\(([^()]{1,40})\)', lambda m: '(' + m.group(1).replace(' ', NB) + ')' if len(m.group(1).split()) <= 5 else m.group(0), s)
    t = s.rsplit(' ', 1)
    if len(t) == 2 and len(t[1]) <= 14:
        s = t[0] + NB + t[1]
    return re.sub(r'\S+–\S+', lambda m: '<span class="nb">%s</span>' % m.group(0), html.escape(s))


def _o(s):
    """Chỗ xuống dòng CỐ Ý của màn (¶) hiện thành dấu ↵ giữa dòng — xuống dòng thật trong PDF sẽ thành mồ côi giả."""
    return ' <span class="ngat">↵</span> '.join(_mot_dong(d) for d in s.strip().replace('\n', '¶').split('¶'))


def _bang(nguon, dich, ten_en):
    hang = []
    for so, en in nguon:
        v = dich.get(so)
        if v is None:
            o = '<span class="trong">(kept in English)</span>'
        else:
            dai, *ngan = v.split('‖')
            o = _o(dai) + ''.join('<span class="ngan">short form for narrow boxes: %s</span>' % _o(n) for n in ngan)
        hang.append('<tr><td class="so">%d</td><td>%s</td><td class="dich">%s</td></tr>' % (so, _o(en), o))
    return ('<table><colgroup><col style="width:7%%"><col style="width:46.5%%"><col style="width:46.5%%"></colgroup>'
            '<thead><tr><th>No.</th><th>English (source)</th><th>%s</th></tr></thead><tbody>%s</tbody></table>') % (ten_en, ''.join(hang))


def xuat(ma):
    ten_en, ten_ban = TEN[ma]
    hmi = _bang(_doc(os.path.join(I18N, 'nguon.tsv'), 5), _dich(os.path.join(I18N, ma + '.tsv')), ten_en)
    web = _bang(_doc(os.path.join(I18N, 'web_nguon.tsv'), 2), _dich(os.path.join(I18N, 'web', ma + '.tsv')), ten_en)
    trang = """<!doctype html><html lang="%s"><head><meta charset="utf-8"><style>%s</style></head><body>
<h1>OTL roaster — %s translation (%s)</h1>
<p class="dau">For review by a native speaker. Each row: the English source text and its %s translation as shown on the machine.
A red <span class="ngat">↵</span> marks a line break on the screen. Where a box is narrow, the shorter form is used instead.
Roasting terms (BT, ET, RoR, Charge, TP, DE, FCs, Drop, Maillard, Agtron) stay in English on purpose.
Please mark corrections next to the row&nbsp;number.</p>
<h2>Part 1 — Machine touch screen (HMI)</h2>%s
<h2>Part 2 — Web page (port 6081)</h2>%s
</body></html>""" % (ma.replace('_', '-'), CSS, ten_en, ten_ban, ten_en, hmi, web)
    f_html = os.path.join(I18N, 'BAN-DICH-%s.html' % ma)
    f_pdf = os.path.join(I18N, 'BAN-DICH-%s.pdf' % ma)
    open(f_html, 'w', encoding='utf-8').write(trang)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--print-to-pdf=%s' % f_pdf,
                    'file:///' + f_html.replace('\\', '/')], check=True, capture_output=True, timeout=120)
    os.remove(f_html)
    return f_pdf


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(xuat(sys.argv[1]))
