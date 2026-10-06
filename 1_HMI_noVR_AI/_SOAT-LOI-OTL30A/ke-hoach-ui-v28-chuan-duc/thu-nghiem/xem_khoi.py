# -*- coding: utf-8 -*-
"""AP0 - xem khoi cap project / man.   Chi doc.
   python xem_khoi.py <file.dpa> man                 -> moi man: id, so phan tu, cac khoa cua khoi [Screen]
   python xem_khoi.py <file.dpa> app <regex>         -> khoa cap Application khop regex
   python xem_khoi.py <file.dpa> sec                 -> ten cac section + do dai
   python xem_khoi.py <file.dpa> dau <ten section> [n]  -> n dong dau cua section (bo chuoi dai)"""
import re, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_writer as W
import dpa_parser as P

f, lenh = sys.argv[1], sys.argv[2]
head, ini = W.decode(f)
if lenh == 'man':
    for sid in W.screen_ids(ini):
        a, end, bnd, i, j = W.screen_range(ini, sid)
        blk = ini[bnd[i][0]:bnd[i][1]]
        kv = W.block_kv(blk)
        n = len(W.elements_of(ini, sid))
        loc = {k: str(v)[:18] for k, v in kv.items() if re.search(r'Width|Height|Sub|Title|^X$|^Y$|Pos|Type|Macro|Center|Modal|Mono|Style|Name|BgColor|Opacity|Trans', k)}
        print('man %-3s pt %-4d %s' % (sid, n, loc))
elif lenh == 'app':
    rx = re.compile(sys.argv[3], re.I)
    data = P.load(f)
    for i, end, name in P._section_index(data):
        if name in ('Screen', 'Element', 'State', 'Picture'):
            continue
        blk = data[i:end]
        for m in re.finditer(rb'\r\n([A-Za-z_][\w\- ]*?)=([^\r\n]{0,80})', blk):
            k = m.group(1).decode('latin1')
            if rx.search(k):
                print('[%s] %s=%s' % (name, k, m.group(2).decode('latin1', 'replace')[:70]))
elif lenh == 'sec':
    data = P.load(f)
    from collections import Counter
    c = Counter()
    for i, end, name in P._section_index(data):
        c[name] += 1
        if name not in ('Screen', 'Element', 'State'):
            print('%-28s %8d B' % (name, end - i))
    print({k: v for k, v in c.items() if k in ('Screen', 'Element', 'State')})
elif lenh == 'gan':
    # python xem_khoi.py <file> gan <section> <khoa> [n]  -> n dong quanh khoa trong section
    ten, khoa = sys.argv[3], sys.argv[4]
    n = int(sys.argv[5]) if len(sys.argv) > 5 else 12
    data = P.load(f)
    for i, end, name in P._section_index(data):
        if name == ten:
            ls = data[i:end].decode('latin1', 'replace').split('\r\n')
            for k, l in enumerate(ls):
                if l.startswith(khoa + '='):
                    for m in ls[max(0, k - n):k + n + 1]:
                        print(m[:110])
                    break
            break
elif lenh == 'dau':
    ten = sys.argv[3]
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    data = P.load(f)
    for i, end, name in P._section_index(data):
        if name == ten:
            ls = data[i:end][:20000].decode('latin1', 'replace').split('\r\n')
            for l in ls[:n]:
                print(l[:110])
            break
