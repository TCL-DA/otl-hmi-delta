# -*- coding: utf-8 -*-
"""Z51 — chạy hàm Lua demNguoc với bộ nhớ giả (lupa): đếm ngược CHỈ khi board thật sự tự đóng.
    python thu_lua_dem_nguoc.py <tệp .lua trích từ bản dựng>
(tệp .lua của bản dựng chứa số bí mật máy -> để ngoài repo, vd thư mục nháp)."""
import re
import sys

import lupa

sys.stdout.reconfigure(encoding='utf-8')
src = open(sys.argv[1], encoding='utf-8').read()
L = lupa.LuaRuntime()
ok = L.eval('function(s) local f, e = load(s); return f ~= nil, e end')(src)
print('biên dịch cả tệp:', ok[0], ok[1])
than = re.search(r'-- 12/10 \(Z51\).*?\nend\n', src, re.S).group(0)
DAU = '''
INTER, STAT, TICK = {}, {}, 0
mem = {inter = {Read = function(n) return INTER[n] or 0 end, Write = function(n, v) INTER[n] = v end},
       static = {Read = function(n) return STAT[n] or 0 end}}
sys = {GetTick = function() return TICK end}
function rd(n) return mem.inter.Read(n) % 65536 end
function wr(n, v) mem.inter.Write(n, v % 65536) end
coTick = true
function msTu(t0) local x = sys.GetTick() - t0; if x < 0 then x = x + 4294967296 end; return x end
STAT[1] = 12; STAT[2] = 30; STAT[3] = 20; STAT[22] = 300
'''
KQ = []


def may():
    L.execute(DAU)
    L.execute(than.replace('local function demNguoc', 'function demNguoc'))
    buoc = L.eval('''function(t, o) TICK = t; for k, v in pairs(o) do INTER[k] = v end; demNguoc()
        return INTER[962], INTER[967], INTER[968], INTER[969], INTER[963] end''')
    return lambda t, **o: tuple(int(v) for v in buoc(t, L.table_from({int(k[1:]): v for k, v in o.items()})))


def kiem(ten, co, mong):
    KQ.append(co == mong)
    print('%s %s — %r%s' % ('ĐẠT' if co == mong else 'LỖI', ten, co, '' if co == mong else ' (mong %r)' % (mong,)))


# (cửa nạp $962, cửa trống $967, xả khay $968, làm nguội $969, cờ $963)
b = may()
b(1000)
kiem('máy rảnh, bấm tay cửa nạp: KHÔNG đếm', b(2000, o6=1), (0, 0, 0, 0, 0))
kiem('… 10 s sau vẫn không đếm', b(12000), (0, 0, 0, 0, 0))
b = may()
b(1000)
kiem('máy rảnh, bấm tay cửa trống: KHÔNG đếm', b(2000, o7=1), (0, 0, 0, 0, 0))
kiem('… rồi bấm tay quạt làm nguội (cửa trống đang mở): KHÔNG đếm', b(4000, o4=1), (0, 0, 0, 0, 0))
kiem('… rồi bấm tay xả khay (quạt đang chạy): KHÔNG đếm', b(6000, o8=1), (0, 0, 0, 0, 0))
b(8000, o4=0, o8=0)
kiem('… tắt quạt rồi bấm lại xả khay: KHÔNG đếm', b(9000, o8=1), (0, 0, 0, 0, 0))
b = may()
b(1000, o0=1)
kiem('trong mẻ (START = 1), nạp: đếm 12', b(2000, o6=1), (12, 0, 0, 0, 1))
kiem('… 5,3 s sau còn 7', b(7300), (7, 0, 0, 0, 1))
kiem('… board đóng cửa: về 0', b(14100, o6=0), (0, 0, 0, 0, 0))
b(599750)                                   # Lua quay 250 ms / vòng: vòng ngay trước START còn 1
kiem('xả trong mẻ, board hạ START cùng lúc, làm nguội bật: cửa trống 30 + làm nguội 300', b(600000, o7=1, o0=0, o4=1), (0, 30, 0, 300, 10))
kiem('… 30 s: cửa trống đóng, làm nguội còn 270', b(630000, o7=0), (0, 0, 0, 270, 8))
kiem('… giữa lúc làm nguội thợ bấm tay xả khay (còn 200 s): KHÔNG đếm xả khay', b(700000, o8=1), (0, 0, 0, 200, 8))
b(701000, o8=0)
b(899750)
kiem('… hết giờ làm nguội, board mở xả khay (quạt còn bật): đếm 20', b(900000, o8=1), (0, 0, 20, 0, 4))
kiem('… 20 s sau board đóng xả khay + tắt quạt', b(921000, o8=0, o4=0), (0, 0, 0, 0, 0))
b = may()
b(1000, o0=1)
kiem('rang tự động, quạt bật sớm trước xả: đếm 300 từ lúc quạt bật', b(2000, o4=1), (0, 0, 0, 300, 8))
b(19750)
kiem('… 18 s sau xả: cửa trống 30, làm nguội còn 282', b(20000, o7=1, o0=0), (0, 30, 0, 282, 10))


# ---- Z51b: (tay đảo $994, hút liệu $995, buồng đốt khói $996, tách đá $997, cờ $963 >> 4)
def may2():
    L.execute(DAU + 'STAT[14] = 10; STAT[27] = 40; STAT[19] = 25')
    L.execute(than.replace('local function demNguoc', 'function demNguoc'))
    buoc = L.eval('''function(t, o) TICK = t; for k, v in pairs(o) do INTER[k] = v end; demNguoc()
        return INTER[994], INTER[995], INTER[996], INTER[997], math.floor(INTER[963] / 16) end''')
    return lambda t, **o: tuple(int(v) for v in buoc(t, L.table_from({int(k[1:]): v for k, v in o.items()})))


b = may2()
b(1000)
kiem('máy rảnh, bảng Phụ trợ ĐÓNG, bật tay hút liệu: đếm 10 (board luôn tự tắt) nhưng cờ hiện tắt', b(2000, o5=1), (0, 10, 0, 0, 0))
kiem('… mở bảng Phụ trợ: cờ hút liệu bật', b(3000, o811=1), (0, 9, 0, 0, 2))
kiem('… board tắt hút liệu: về 0', b(12100, o5=0), (0, 0, 0, 0, 0))
kiem('máy rảnh, bật tay buồng đốt khói + tách đá + tay đảo: KHÔNG đếm', b(13000, o11=1, o9=1, o3=1), (0, 0, 0, 0, 0))
b = may2()
b(1000, o0=1, o11=1, o811=1)
b(599750)
kiem('xả mẻ (buồng đốt đang bật): buồng đốt đếm 40; tay đảo theo làm nguội 300', b(600000, o7=1, o0=0, o4=1, o3=1), (300, 0, 40, 0, 1 + 4))
kiem('… 10 s sau', b(610000), (290, 0, 30, 0, 1 + 4))
kiem('… board tắt buồng đốt', b(640100, o11=0), (260, 0, 0, 0, 1))
kiem('… chuỗi làm nguội bật tách đá: đếm 25', b(880000, o9=1), (20, 0, 0, 25, 1 + 8))
kiem('… đóng bảng Phụ trợ: số tách đá vẫn tính, cờ tắt (tay đảo trên thanh dưới vẫn hiện)', b(881000, o811=0), (19, 0, 0, 24, 1))
print('KẾT QUẢ: %d / %d' % (sum(KQ), len(KQ)))
