# -*- coding: utf-8 -*-
"""Z53 — chạy hàm Lua choLua với bộ nhớ giả (lupa): đếm ngược chờ lửa đúng mốc firmware.
    python thu_lua_cho_lua.py <tệp .lua trích từ bản dựng>"""
import re
import sys

import lupa

sys.stdout.reconfigure(encoding='utf-8')
src = open(sys.argv[1], encoding='utf-8').read()
L = lupa.LuaRuntime()
ok = L.eval('function(s) local f, e = load(s); return f ~= nil, e end')(src)
print('biên dịch cả tệp:', ok[0], ok[1])
than = re.search(r'-- 12/10 \(Z53\).*?\nend\n', src, re.S).group(0)
KQ = []


def may(premix):
    L.execute('''INTER, STAT, TICK = {}, {}, 0
mem = {inter = {Read = function(n) return INTER[n] or 0 end, Write = function(n, v) INTER[n] = v end},
       static = {Read = function(n) return STAT[n] or 0 end}}
sys = {GetTick = function() return TICK end}
function rd(n) return mem.inter.Read(n) % 65536 end
function wr(n, v) mem.inter.Write(n, v % 65536) end
coTick = true
function msTu(t0) local x = sys.GetTick() - t0; if x < 0 then x = x + 4294967296 end; return x end
STAT[29] = ''' + str(premix))
    L.execute(than.replace('local function choLua', 'function choLua'))
    buoc = L.eval('function(t, o) TICK = t; for k, v in pairs(o) do INTER[k] = v end; choLua(); return INTER[998], INTER[999] end')
    return lambda t, **o: tuple(int(v) for v in buoc(t, L.table_from({int(k[1:]): v for k, v in o.items()})))


def kiem(ten, co, mong):
    KQ.append(co == mong)
    print('%s %s — %r%s' % ('ĐẠT' if co == mong else 'LỖI', ten, co, '' if co == mong else ' (mong %r)' % (mong,)))


# o1 relay gas, o59 lửa, o39 làm nóng, o0 START, o40 mã trạng thái
b = may(0)
b(1000)
kiem('máy rảnh, bật gas tay: đếm 75 (chốt chung đóng gas)', b(2000, o1=1), (75, 1))
kiem('… hết 75 s: thôi đếm', b(77100), (0, 0))
b(3000, o1=0)
b = may(0)
b(1000, o39=1)
kiem('làm nóng, đầu đốt thường: board mở gas -> đếm 60', b(10000, o1=1), (60, 1))
kiem('… 20 s sau còn 40', b(30000), (40, 1))
kiem('… có lửa: tắt đếm', b(31000, o59=1), (0, 0))
b = may(0)
b(1000, o39=1)
b(2000, o1=1)
kiem('làm nóng hụt lửa 60 s -> board tắt / mở lại gas: đếm lại 60', (b(62000, o1=0), b(62250, o1=1))[1], (60, 1))
b = may(1)
b(1000, o39=1)
kiem('làm nóng, đầu đốt PREMIX: đếm 65', b(2000, o1=1), (65, 1))
b = may(0)
b(1000, o0=1)
kiem('rang, đầu đốt thường: board bật gas ở bước chờ lửa -> đếm 60', b(2000, o1=1, o40=54), (60, 1))
kiem('… lửa lên', b(15000, o59=1, o40=55), (0, 0))
b = may(0)
b(1000, o0=1, o1=1)
kiem('rang, relay đã bật sẵn, board chuyển sang mã 54: đếm 60', b(2000, o40=54), (60, 1))
b = may(1)
b(1000, o0=1)
kiem('rang, đầu đốt PREMIX: chỉ còn chốt chung -> đếm 75', b(2000, o1=1, o40=54), (75, 1))
b = may(0)
b(1000, o39=1)
b(2000, o1=1)
kiem('làm nóng, hết 60 s gas vẫn mở, chưa lửa (board mồi lại trong 1 nhịp): đếm lại lần 2', b(62100), (60, 1))
kiem('… lần 3', b(122200), (60, 1))
kiem('… hết lần 3: thôi đếm', b(182400), (0, 0))
b = may(0)
b(1000, o0=1)
b(2000, o1=1, o40=54)
kiem('rang, hết 60 s: KHÔNG đếm lại (board cắt gas, báo 414)', b(62100), (0, 0))
print('KẾT QUẢ: %d / %d' % (sum(KQ), len(KQ)))
