# -*- coding: utf-8 -*-
"""07/10/2026: chạy T-LUA trên HMIApp — Lua có chạy không, mem.em gọi kiểu nào được, file EM nằm đâu."""
import os
import socket
import struct
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
from otl_emu import Emu  # noqa: E402

BUILD = sys.argv[1] if len(sys.argv) > 1 else 'F:/Project/112_Quanly/mcp-dpa/emu/builds/T-LUA'


def doc(n, so):
    s = socket.create_connection(('127.0.0.1', 502), 3)
    s.send(struct.pack('>HHHBBHH', 1, 0, 6, 1, 3, n, so))
    r = s.recv(512)
    s.close()
    return list(struct.unpack('>%dH' % so, r[9:9 + 2 * so]))


def tep(goc):
    ra = {}
    for d, _, fs in os.walk(goc):
        for f in fs:
            p = os.path.join(d, f)
            ra[p] = os.path.getsize(p)
    return ra


emu = Emu()
emu.prepare(BUILD, model='DOP-110WS')
truoc = tep(emu.work)
emu.start()
time.sleep(15)
v = doc(650, 6)
print('$650 dem =', v[0], '| A,B,C =', v[2:5], '| A doc lai =', v[5])
loi = doc(700, 40)
chu = b''.join(struct.pack('<H', x) for x in loi).split(b'\x00')[0]
print('loi:', chu.decode('latin-1', 'replace'))
emu.stop()
time.sleep(2)
for p, n in sorted(tep(emu.work).items()):
    if p not in truoc or truoc[p] != n:
        if 'Alarm' not in p and 'system.db' not in p and 'MM.db' not in p:
            print('MỚI/ĐỔI', p, n)
