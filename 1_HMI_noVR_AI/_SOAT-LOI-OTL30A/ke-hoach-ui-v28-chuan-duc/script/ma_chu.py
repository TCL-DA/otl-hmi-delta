# -*- coding: utf-8 -*-
"""Doi chieu ma trang thai firmware (MachineStatus.h + cho phat) <-> bang canh bao HMI (R-ALM-04, P21).
   Cach dung:  python ma_chu.py <file.dpa> [thu muc include firmware] [--khoa]  (--khoa: in cac khoa cua bang Alarm)
   In bang: ma | ten | co phat? | qua bo loc? | HMI co chu EN/VI? ; ma thoat 0."""
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_parser as P

dpa = sys.argv[1]
inc = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 'F:/Project/100_OTL_06ALS - CMS - Cacao/include'
data = P.load(dpa)

if '--khoa' in sys.argv:
    blk = P._sections(data, 'Alarm')[0]
    keys = {}
    for m in re.finditer(rb'\r\n([A-Za-z_]+?)(\d{3})(-\d{3})?=([^\r\n]{0,60})', blk):
        k = m.group(1).decode()
        keys.setdefault(k, []).append((m.group(2).decode(), m.group(4)[:40]))
    for k, v in keys.items():
        print('%-22s x%-4d vd %s' % (k, len(v), v[:3] + v[13:15]))
    dau = blk[:1500].decode('latin1')
    print('--- dau khoi Alarm (khong gom chu):')
    print('\n'.join(l for l in dau.split('\r\n')[:40] if 'wMessage' not in l))
    sys.exit(0)

# --- HMI: canh bao -> ma (3 chu so dau cau)
hmi = {}
for a in P.alarms(data):
    en = a['messages'][0] if a['messages'] else ''
    vi = a['messages'][1] if len(a['messages']) > 1 else ''
    m = re.match(r'\s*(\d{1,3})\s*-', en) or re.match(r'\s*(\d{1,3})\s*-', vi)
    code = int(m.group(1)) if m else None
    hmi.setdefault(code, []).append((a['no'], a['addr'], a['enabled'], en, vi))

# --- firmware: dinh nghia ma
src = open(os.path.join(inc, 'MachineStatus.h'), encoding='utf-8', errors='replace').read()
# Hang so cau hinh hang doi (FW-01) cung mang tien to STT_ nhung KHONG phai ma trang thai -> loai ra.
_KHONG_PHAI_MA = {'STT_QUEUE_LEN', 'STT_FLUSH_MS', 'STT_CRIT_HOLD_MS'}
defs = {int(c): n for n, c in re.findall(r'#define\s+(STT_[A-Z0-9_]+)\s+(\d+)', src) if n not in _KHONG_PHAI_MA}

# --- firmware: bo loc (dich ham sttIsOperatorVisible sang Python bang cach chay lai logic tu ma nguon)
# Cat DUNG than ham bang cach dem ngoac nhon (sau FW-01 co ham sttIsCritical nam ngay phia sau).
_dau = src.index('inline bool sttIsOperatorVisible')
_mo = src.index('{', _dau)
_sau, _i = 0, _mo
while True:
    if src[_i] == '{':
        _sau += 1
    elif src[_i] == '}':
        _sau -= 1
        if _sau == 0:
            break
    _i += 1
py = src[_mo + 1:_i + 1]                   # than ham + dau } dong ham (ham phan tich tu bo dau } cuoi)
py = re.sub(r'//[^\n]*', '', py)
py = py.replace('&&', ' and ').replace('||', ' or ').replace('return true;', 'return True').replace('return false;', 'return False')


def _visible_factory(text):
    """Phan tich than ham C chi gom:  if (dk) lenh | if (dk) { lenh* } | return True/False
       thanh cay, roi dien giai. Khong doan: gap cu phap la la dung."""
    s = ' '.join(text.split())
    s = s[:s.rindex('}')].strip()          # bo dau } dong ham
    pos = 0

    def ws():
        nonlocal pos
        while pos < len(s) and s[pos] == ' ':
            pos += 1

    def stmt():
        nonlocal pos
        ws()
        if s.startswith('return', pos):
            m = re.match(r'return (True|False)', s[pos:])
            if not m:
                raise SystemExit('LOI phan tich bo loc tai: ' + s[pos:pos + 40])
            pos += m.end()
            return ('ret', m.group(1) == 'True')
        if s.startswith('if', pos):
            pos += 2
            ws()
            assert s[pos] == '(', s[pos:pos + 30]
            d, i = 0, pos
            while True:
                if s[i] == '(':
                    d += 1
                elif s[i] == ')':
                    d -= 1
                    if d == 0:
                        break
                i += 1
            cond = s[pos + 1:i]
            pos = i + 1
            ws()
            if s[pos] == '{':
                pos += 1
                body = []
                while True:
                    ws()
                    if s[pos] == '}':
                        pos += 1
                        break
                    body.append(stmt())
                return ('if', compile(cond, 'dk', 'eval'), body)
            return ('if', compile(cond, 'dk', 'eval'), [stmt()])
        raise SystemExit('LOI phan tich bo loc tai: ' + s[pos:pos + 40])

    cay = []
    while True:
        ws()
        if pos >= len(s):
            break
        cay.append(stmt())

    def chay(ds, code):
        for st in ds:
            if st[0] == 'ret':
                return st[1]
            if eval(st[1], {'code': code}):
                r = chay(st[2], code)
                if r is not None:
                    return r
        return None

    return lambda code: bool(chay(cay, code))


visible = _visible_factory(py)

# --- firmware: cho phat
phat = {}
for fn in sorted(os.listdir(inc)) + ['../src/main.cpp']:
    p = os.path.join(inc, fn)
    if not (fn.endswith('.h') or fn.endswith('.cpp')) or fn.startswith('Define v3.5') or not os.path.exists(p):
        continue
    for i, l in enumerate(open(p, encoding='utf-8', errors='replace').read().split('\n'), 1):
        if l.strip().startswith('//') or l.strip().startswith('#define'):
            continue
        for n in re.findall(r'\b(STT_[A-Z0-9_]+)\b', l):
            if re.search(r'(setMachineStatus|reportModbusStatus|checkMB|modbusNoteFailure|forceGasOffForModbusFault|FailStatus|failStatus|Status\s*=)', l):
                phat.setdefault(n, []).append('%s:%d' % (os.path.basename(fn), i))

rows = []
for c in sorted(defs):
    n = defs[c]
    rows.append((c, n, phat.get(n, []), visible(c), hmi.get(c, [])))

loc = [a for a in sys.argv if a.startswith('--tu=')]
tu, den = 0, 999
if loc:
    tu, den = [int(x) for x in loc[0][5:].split('-')]
print('%-4s %-28s %-5s %-5s %-4s %s' % ('ma', 'ten', 'phat', 'loc?', 'HMI', 'chu EN | cho phat'))
tk = {'tong': 0, 'phat': 0, 'phat_bi_loc': [], 'phat_qua_loc_thieu_chu': [], 'thieu_chu': []}
for c, n, ph, vis, h in rows:
    tk['tong'] += 1
    co_chu = bool(h) and all(x[3] and x[4] for x in h)
    if ph:
        tk['phat'] += 1
        if not vis:
            tk['phat_bi_loc'].append(c)
        elif not co_chu:
            tk['phat_qua_loc_thieu_chu'].append(c)
    if not co_chu:
        tk['thieu_chu'].append(c)
    if tu <= c <= den and (loc or (ph and not vis) or not co_chu):
        print('%-4d %-28s %-5s %-5s %-4s %s | %s' % (c, n[4:], 'co' if ph else '-', 'QUA' if vis else 'CHAN', 'co' if co_chu else 'THIEU',
                                                   (h[0][3][:46] if h else ''), ','.join(ph[:3])))
print('\nTONG %d ma dinh nghia; %d ma co cho phat' % (tk['tong'], tk['phat']))
print('Phat nhung bi bo loc chan (%d): %s' % (len(tk['phat_bi_loc']), tk['phat_bi_loc']))
print('Phat + qua loc nhung HMI thieu chu (%d): %s' % (len(tk['phat_qua_loc_thieu_chu']), tk['phat_qua_loc_thieu_chu']))
print('Ma dinh nghia ma HMI thieu chu EN/VI (%d): %s' % (len(tk['thieu_chu']), tk['thieu_chu']))
la = sorted(c for c in hmi if c is not None and c not in defs)
print('HMI co canh bao cho ma firmware KHONG dinh nghia (%d): %s' % (len(la), la))
print('HMI: %d canh bao; khong doc duoc ma: %d' % (sum(len(v) for v in hmi.values()), len(hmi.get(None, []))))
