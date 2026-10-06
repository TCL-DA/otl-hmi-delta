# -*- coding: utf-8 -*-
"""Xem cau truc tho cua vai muc canh bao trong .dpa (de viet bo them canh bao cho dung)."""
import re, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_writer as W

SRC = sys.argv[1]
head, ini = W.decode(SRC)
s0, s1 = W._sec(ini, 'Alarm')
blk = ini[s0:s1]
pos = [(int(m.group(1)), m.start()) for m in re.finditer(rb'\r\nAlarmEnable(\d{3})=', blk)]
print('so muc:', len(pos), '| do dai khoi Alarm:', len(blk))
for want in [int(x) for x in sys.argv[2:]]:
    i = [k for k, (n, _) in enumerate(pos) if n == want][0]
    a = pos[i][1] + 2
    b = pos[i + 1][1] + 2 if i + 1 < len(pos) else None
    ent = blk[a:b] if b else blk[a:a + 1500]
    out, p = [], 0
    while p < len(ent):
        q = ent.find(b'\r\n', p)
        q = len(ent) if q < 0 else q
        line = ent[p:q]
        k, eq, v = line.partition(b'=')
        key = k.decode('latin1', 'replace')
        p = q + 2
        if key.startswith('w') and 'Len' in key and v.isdigit():
            txt = ent[p:p + int(v)].decode('utf-16le', 'replace')
            out.append('%s=%s  «%s»' % (key, v.decode(), txt[:50]))
            p += int(v) + 2
        else:
            out.append(line.decode('latin1', 'replace')[:90])
    print('--- muc %d (%s):' % (want, 'toi muc ke' if b else 'MUC CUOI, cat 1500 byte'))
    print('\n'.join('   ' + l for l in out[:40]))
# phan duoi cung cua khoi (sau muc cuoi)
print('--- 400 byte cuoi khoi Alarm:')
print(blk[-400:].decode('latin1', 'replace'))
