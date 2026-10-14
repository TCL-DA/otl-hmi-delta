# -*- coding: utf-8 -*-
"""Z56 (14/10/2026): bài thử trên PC cho phần GIỜ RANG của lua_do_thi_gian.lua (chạy bằng lupa, rd / wr / sys giả).
  G1 điểm sống: word 8 của bản ghi ($1708) = 10000 + giây rang ($828 phút, $829 giây)
  G2 con trỏ: $1124 = 10000 + 312 -> $1125 = 5, $1126 = 12 ; $1124 = 0 (chưa chạm) -> 0 / 0
  G3 sau khi giãn khung (vẽ lại cả đường từ số gốc) word 8 vẫn mang đúng giờ rang của điểm đó
  G4 các kênh cũ không đổi: BT ($1701) vẫn ghi số của $821
    python thu_lua_gio_con_tro.py"""
import os
import sys

from lupa import LuaRuntime

sys.stdout.reconfigure(encoding='utf-8')
LUA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lua_do_thi_gian.lua')
KQ = []


def kiem(ten, dat, ct=''):
    KQ.append(bool(dat))
    print(('DAT ' if dat else 'LOI ') + ten + (' — %s' % (ct,) if ct != '' else ''), flush=True)


def moi():
    lua = LuaRuntime(unpack_returned_tuples=True)
    mem, gio = {}, {'ms': 0}
    ghi = []                                           # (ô, giá trị) mỗi lần wr vào $1700..$1712 lúc bit lấy mẫu lên

    def rd(a):
        return int(mem.get(int(a), 0))

    def wr(a, v):
        a, v = int(a), int(v)
        mem[a] = v
        if a == 1720 and v == 1:
            ghi.append({k: mem.get(1700 + k, 0) for k in range(13)})

    g = lua.globals()
    g.rd, g.wr = rd, wr
    lua.execute('sys = {}')
    g.sys.GetTick = lambda: gio['ms']
    g.sys.Sleep = lambda ms: None
    nguon = open(LUA, encoding='utf-8').read()
    f = lua.execute(nguon + '\nreturn doThi')
    return f, mem, gio, ghi


def chay(f, mem, gio, giay, bt0=900):
    """Rang `giay` giây: mỗi nhịp 250 ms gọi doThi(); board tăng phút / giây rang + BT."""
    for n in range(giay * 4):
        gio['ms'] += 250
        s = gio['ms'] // 1000
        mem[828], mem[829] = s // 60, s % 60
        mem[821] = bt0 + s
        f()


def main():
    f, mem, gio, ghi = moi()
    mem[835] = 1                                       # cờ ghi đồ thị bật (firmware)
    chay(f, mem, gio, 120)
    song = [g for g in ghi if g[8]]
    kiem('G1 có điểm sống mang giờ rang (word 8 khác 0)', len(song) > 5, len(song))
    sai = [g for g in song if not (10000 <= g[8] <= 10000 + 121)]
    kiem('G1 word 8 = 10000 + giây rang (0..120 s)', not sai, sai[:2])
    tang = all(b[8] >= a[8] for a, b in zip(song, song[1:]))
    kiem('G1 giờ rang tăng dần theo điểm', tang)
    kiem('G4 BT word 1 = $821 (900 + giây)', all(g[1] == g[8] - 10000 + 900 or abs(g[1] - (g[8] - 10000 + 900)) <= 1
                                                 for g in song), [(g[1], g[8]) for g in song[:3]])
    mem[1124] = 10000 + 312
    f()
    kiem('G2 $1124 = 10312 -> 05:12', (mem.get(1125), mem.get(1126)) == (5, 12), (mem.get(1125), mem.get(1126)))
    mem[1124] = 0
    f()
    kiem('G2 $1124 = 0 (chưa chạm) -> 00:00', (mem.get(1125), mem.get(1126)) == (0, 0), (mem.get(1125), mem.get(1126)))

    f, mem, gio, ghi = moi()
    mem[835] = 1
    chay(f, mem, gio, 18 * 60)                         # quá 90 % khung 18 phút -> giãn lên 25 phút, vẽ lại cả đường
    chay(f, mem, gio, 120)
    kiem('G3 đã giãn khung + vẽ lại ($703 >= 1)', mem.get(703, 0) >= 1, mem.get(703))
    sau = [g for g in ghi[-200:] if g[8]]
    sai = [g for g in sau if not (10000 <= g[8] <= 10000 + 20 * 60) or abs(g[1] - (g[8] - 10000 + 900)) > 2]
    kiem('G3 sau vẽ lại: word 8 vẫn khớp BT của cùng giây', sau and not sai, sai[:2])
    print('KET QUA thu_lua_gio_con_tro: %d/%d dat' % (sum(KQ), len(KQ)))
    sys.exit(0 if all(KQ) else 1)


if __name__ == '__main__':
    main()
