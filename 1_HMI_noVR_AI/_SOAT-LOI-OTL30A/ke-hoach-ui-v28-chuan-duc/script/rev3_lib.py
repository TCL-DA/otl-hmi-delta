# -*- coding: utf-8 -*-
"""Cong cu sua ho so Rev 2 -> Rev 3: moi phep sua phai khop DUNG MOT vi tri, sai la dung."""
import re

_NB = '   '


def _n(s):
    for c in _NB:
        s = s.replace(c, ' ')
    return s


class Doc:
    def __init__(self, path):
        self.path = path
        raw = open(path, 'rb').read()
        self.bom = raw.startswith(b'\xef\xbb\xbf')
        t = raw.decode('utf-8-sig')
        self.crlf = '\r\n' in t
        self.lines = t.replace('\r\n', '\n').split('\n')
        self.n = 0

    def _find(self, prefix):
        p = _n(prefix)
        hits = [i for i, l in enumerate(self.lines) if _n(l).startswith(p)]
        if len(hits) != 1:
            raise SystemExit('LOI: tien to %r khop %d dong' % (prefix, len(hits)))
        return hits[0]

    def thay_dong(self, prefix, new):
        i = self._find(prefix)
        self.lines[i:i + 1] = new.split('\n')
        self.n += 1

    def chen_sau(self, prefix, new):
        i = self._find(prefix)
        self.lines[i + 1:i + 1] = new.split('\n')
        self.n += 1

    def chen_truoc(self, prefix, new):
        i = self._find(prefix)
        self.lines[i:i] = new.split('\n')
        self.n += 1

    def thay_khoi(self, p_dau, p_cuoi, new):
        a = self._find(p_dau)
        b = len(self.lines) if p_cuoi is None else self._find(p_cuoi)
        if not a < b:
            raise SystemExit('LOI: khoi %r khong nam truoc %r' % (p_dau, p_cuoi))
        self.lines[a:b] = new.split('\n')
        self.n += 1

    def thay_chuoi(self, old, new):
        t = '\n'.join(self.lines)
        pat = ''.join('[    ]' if ch == ' ' else re.escape(ch) for ch in _n(old))
        ms = list(re.finditer(pat, t))
        if len(ms) != 1:
            raise SystemExit('LOI: chuoi %r khop %d cho' % (old, len(ms)))
        m = ms[0]
        self.lines = (t[:m.start()] + new + t[m.end():]).split('\n')
        self.n += 1

    def luu(self):
        t = '\n'.join(self.lines)
        if self.crlf:
            t = t.replace('\n', '\r\n')
        data = t.encode('utf-8')
        if self.bom:
            data = b'\xef\xbb\xbf' + data
        open(self.path, 'wb').write(data)
        print('OK %s: %d phep sua, %d dong' % (self.path.replace('\\', '/').split('/')[-1], self.n, len(self.lines)))
