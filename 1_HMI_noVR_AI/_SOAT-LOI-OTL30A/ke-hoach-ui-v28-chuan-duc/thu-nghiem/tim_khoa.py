# -*- coding: utf-8 -*-
"""AP0 - tim KHOA (regex ten khoa) trong ini da giai ma cua nhieu file .dpa; in section + gia tri + vai dong quanh.
   python tim_khoa.py <regex ten khoa> [--quanh n] file1 file2 ...      (khong co file -> bo mau mac dinh)   Chi doc."""
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_writer as W
import dpa_parser as P

args = sys.argv[1:]
rx = re.compile(args[0])
quanh = 0
if '--quanh' in args:
    quanh = int(args[args.index('--quanh') + 1])
    del args[args.index('--quanh'):args.index('--quanh') + 2]
files = args[1:]
if not files:
    EX = 'C:/ProgramData/Delta Industrial Automation/DIAStudio/DIAScreen 1.8/ScrEditApp/Example/'
    files = [EX + '1/Example2_Full_Element_Demo/Full_Element_Demo.dpa', EX + '1/Alarm function/Alarm function - EN.dpa',
             EX + '1/History function/History function.dpa', EX + '2/Labeling machine/Labeling machine - EN.dpa',
             EX + '4/Start interface template/Start interface template  - EN.dpa', EX + '4/Application toolbar/Application toolbar - EN.dpa',
             'F:/HMI/2025/1_Sang/HMI_AThanh.dpa', 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v26.dpa']
for f in files:
    try:
        data = P.load(f)
    except Exception as e:      # noqa: BLE001
        print('KHONG DOC DUOC', f, e)
        continue
    dem = {}
    vd = []
    for i, end, name in P._section_index(data):
        if name == 'Picture':
            continue
        blk = data[i:end]
        ls = None
        for m in re.finditer(rb'(?<=\r\n)([A-Za-z_][\w\- ]*?)=([^\r\n]{0,90})', blk):
            k = m.group(1).decode('latin1')
            if rx.search(k):
                v = m.group(2).decode('latin1', 'replace')
                key = (name, k if not re.search(r'\d', k) else re.sub(r'\d+', '#', k))
                dem.setdefault(key, {})
                dem[key][v] = dem[key].get(v, 0) + 1
                if quanh and len(vd) < 3 and v not in ('', 'None', '0'):
                    if ls is None:
                        ls = blk.decode('latin1', 'replace').split('\r\n')
                    for n, l in enumerate(ls):
                        if l.startswith(k + '='):
                            vd.append((name, ls[max(0, n - quanh):n + quanh + 1]))
                            break
    print('== %s' % os.path.basename(f))
    for (sec, k), vals in sorted(dem.items()):
        top = sorted(vals.items(), key=lambda kv: -kv[1])[:6]
        print('   [%s] %-26s %s' % (sec, k, ', '.join('%s x%d' % (v[:28], n) for v, n in top)))
    for name, ls in vd:
        print('   --- quanh (section %s):' % name)
        for l in ls:
            print('      ' + l[:100])
