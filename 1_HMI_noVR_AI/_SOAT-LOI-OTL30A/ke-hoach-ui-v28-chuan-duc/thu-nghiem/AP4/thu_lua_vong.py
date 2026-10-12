# -*- coding: utf-8 -*-
"""Chạy thử Lua ghi mẻ (lua_ghi_me_usb.lua + đoạn VONG_TOM_TAT của ui_zoom) trên PC bằng lupa: thẻ nhớ giả,
đi qua mẻ 3092 -> 3093 (ô 1) -> 3094 (ô 2). Không đụng panel."""
import sys

import lupa

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'F:\Project\113_HMI\1_HMI_noVR_AI\_script')
import ui_zoom as Z  # noqa: E402

SRC = r'F:\Project\113_HMI\1_HMI_noVR_AI\_SOAT-LOI-OTL30A\ke-hoach-ui-v28-chuan-duc\thu-nghiem\AP4\lua_ghi_me_usb.lua'
s = open(SRC, encoding='utf-8').read()
for cu, moi in Z.VONG_TOM_TAT:
    assert s.count(cu) == 1, cu[:50]
    s = s.replace(cu, moi)

EM, INTER, GHI = {}, {}, []
EM.update({0: 0x4F54, 1: 1, 2: 0, 3: 0, 4: 3091, 5: 0, 6: 0, 7: 0})
for o in (1, 2, 3):                                   # ô 1..3 đang chứa mẻ cũ 1..3 đã đóng, số liệu "999"
    a = 1000 + o * 32
    for i in range(23):
        EM[a + i] = 999
    EM[a] = o
    EM[a + 21] = 1
INTER.update({620: 10, 621: 0, 622: 0, 623: 12, 624: 10, 625: 2026, 626: 0, 615: 0, 614: 0, 612: 0, 616: 0})

KICH_BAN = []                                         # mỗi phần tử = dict ô $ đổi ở nhịp đó
for _ in range(3):
    KICH_BAN += [{615: 1, 614: 0}] + [{}] * 7 + [{614: 1, 612: 2000}] + [{}] * 110   # Charge; KHÔNG có TP/DE/FCs
    KICH_BAN += [{614: 5, 612: 2100, 616: 30}] + [{615: 0}] + [{}] * 90             # Drop rồi tắt cờ, chờ 15 s đóng mẻ
nhip = [0]


class Het(Exception):
    pass


def ngu(_ms):
    if nhip[0] >= len(KICH_BAN):
        raise Het()
    INTER.update(KICH_BAN[nhip[0]])
    nhip[0] += 1


def em_w(_k, a, v):
    GHI.append(a)
    EM[a] = v


L = lupa.LuaRuntime(unpack_returned_tuples=True)
g = L.globals()
g.mem = L.table(em=L.table(Read=lambda k, a: EM.get(a, 0), Write=em_w),
                inter=L.table(Read=lambda a: INTER.get(a, 0), Write=lambda a, v: INTER.__setitem__(a, v)))
g.sys = L.table(Sleep=ngu)
try:
    L.execute(s)
except lupa.LuaError as e:
    if 'Het' not in str(e):
        raise
except Het:
    pass

KQ = []


def kiem(ten, dat, ct=''):
    KQ.append(bool(dat))
    print('%s %s %s' % ('DAT' if dat else 'LOI', ten, ct))


o = lambda b: 1000 + ((b - 1) % 3092 + 1) * 32  # noqa: E731
kiem('so me = 3094', EM[4] == 3094, EM[4])
kiem('khong ghi o tom tat nao >= 100000', max(a for a in GHI if a < 400000) < 100000, max(a for a in GHI if a < 400000))
kiem('me 3092 o cuoi 99944', EM[o(3092)] == 3092 and EM[o(3092) + 21] == 1, (o(3092), EM[o(3092)], EM[o(3092) + 21]))
for b, slot in ((3093, 1), (3094, 2)):
    a = o(b)
    kiem('me %d nam o %d' % (b, slot), a == 1000 + slot * 32 and EM[a] == b, (a, EM[a]))
    kiem('me %d da dong' % b, EM[a + 21] == 1, EM[a + 21])
    kiem('me %d: TP/DE/FCs khong mang so 999 cua me cu' % b, all(EM.get(a + i, 0) == 0 for i in range(11, 17)),
         [EM.get(a + i) for i in range(11, 17)])
    kiem('me %d: Charge / Drop dung' % b, EM[a + 10] == 2000 and EM[a + 17] == 2100, (EM[a + 10], EM[a + 17]))
    kiem('me %d: so ban ghi > 0 va ban ghi dau dung' % b, EM[a + 9] > 0 and EM[a + 7] + EM[a + 8] * 65536 < 100, (EM[a + 9], EM[a + 7]))
kiem('o 3 (me cu 3) khong bi dong toi', EM[1000 + 3 * 32] == 3 and EM[1000 + 3 * 32 + 12] == 999)
print('KET QUA: %d/%d dat' % (sum(KQ), len(KQ)))
