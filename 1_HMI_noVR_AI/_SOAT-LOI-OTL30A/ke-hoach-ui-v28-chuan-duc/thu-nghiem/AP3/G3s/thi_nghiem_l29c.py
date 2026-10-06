# -*- coding: utf-8 -*-
"""Thí nghiệm L29 lượt 3. Lượt 1–2: khung 10.2 CÓ viền phần tử (ShowBorder=1, BorderType=0) luôn vẽ VUÔNG (vát 1 px) dù antialiasing /
EnableCustomRadius / RoundRadius 16 (ảnh T1 của AP0 cũng vậy); KHÔNG viền thì bo tròn, mượt.
  (1) thẻ HAI LỚP: lớp ngoài = khung không viền tô màu viền (line-card), lớp trong lùi 1 px, bán kính r − 1, tô màu thẻ; cả hai antialiasing=1,
      EnableCustomRadius=0 — áp cho 7 thẻ / giếng màn 2; đo số màu 7×7 ở 4 góc hộp NGOÀI; so với nút ảnh PIL (2:127, 2:39)
  (2) bàn phím số khung chốt (110, 100)–(620, 463) + TitleHeight 34 trên 2:64: chụp, dò toạ độ phím
    python thi_nghiem_l29c.py"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(os.path.dirname(HERE))
MCP = 'F:/Project/112_Quanly/mcp-dpa'
for p_ in (MCP + '/emu', MCP, TN, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script'):
    sys.path.insert(0, p_)
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402
import t_exact  # noqa: E402
import chay_T as C  # noqa: E402
import test_v28 as T  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

BAN = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1005-v28-AP3.dpa'
OUT = HERE + '/OTL30A-T-L29c.dpa'
RA = HERE + '/T-L29c'
KHUNG, TH = (110, 100, 620, 463), 34
HAI_LOP = ('194', '197', '202', '208', '214', '8', '122')
SO_SANH = {'nut + gas 2:127': K.L['gas']['cong'], 'o lenh 2:39': K.L['dock'][1]}


def dung():
    k = K.Kit28(src=BAN, kiem_nguon=False)
    S = '2'
    hop, ngoai = {}, []
    for pid in HAI_LOP:
        i = k.idx(S, pid)
        e, sts = k.el(S, i)
        x, y, w, h = (int(W.getk(e, k_)) for k_ in ('X', 'Y', 'Width', 'Height'))
        r = int(W.getk(e, 'RoundRadius'))
        vien = W.getk(sts[0], 'FontColor')                    # Kit.khoi: nét viền 10.2 = FontColor của State
        j = k.op('copy_element', sid=S, index=i, to_screen=S, x=x, y=y, props={'Width': w, 'Height': h})['to']['index']
        p = {'antialiasing': 1, 'EnableCustomRadius': 0, 'ShowBorder': 0, 'BorderType': 6, 'RoundRadius': r}
        k.op('set_prop', sid=S, index=j, props=p)
        k.op('set_state', sid=S, index=j, props={kk: vien for kk in ('FgColor', 'BgColor', 'FgFillColor', 'FgFillEndColor', 'FgFillStopColor0', 'FgFillStopColor1')})
        k.op('set_state', sid=S, index=j, props={'BorderStyle': 0})
        i = k.idx(S, pid)
        k.op('set_prop', sid=S, index=i, props=dict(p, RoundRadius=max(r - 1, 0), X=x + 1, Y=y + 1, Width=w - 2, Height=h - 2))
        k.op('set_state', sid=S, index=i, props={'BorderStyle': 0})
        ngoai.append(k.pid(S, j))                             # Kit.lop nhận nPartsID
        hop[pid] = [x, y, w, h, r]
    k.lop(S, ngoai)                                            # lớp ngoài xuống đáy (dưới lớp trong)
    i = k.idx(S, '64')
    k.op('set_prop', sid=S, index=i, props=dict(zip(('KeyPadLeft', 'KeyPadTop', 'KeyPadRight', 'KeyPadBottom'), KHUNG), TitleHeight=TH))
    k.flush()
    if os.path.exists(OUT):
        os.remove(OUT)
    out, h = k.save(OUT)
    print('ra', out, h, '| validate', W.validate(OUT).get('ok'))
    return hop


def goc(im, x, y, w, h):
    return [len(set(im.crop((gx, gy, gx + 7, gy + 7)).getdata())) for gx, gy in ((x, y), (x + w - 7, y), (x, y + h - 7), (x + w - 7, y + h - 7))]


def phim(im):
    """Dò lưới phím: cột / hàng có viền xám phím trong khung bàn phím (đường biên ngang/dọc dài)."""
    px = im.load()
    x0, y0, x1, y1 = KHUNG[0], KHUNG[1] + TH + 40, KHUNG[2], 497
    xam = lambda p: 120 < p[0] < 175 and abs(p[0] - p[1]) < 12 and abs(p[1] - p[2]) < 12  # noqa: E731
    hang = [y for y in range(y0, y1) if sum(1 for x in range(x0, x1) if xam(px[x, y])) > 0.5 * (x1 - x0)]
    cot = [x for x in range(x0, x1) if sum(1 for y in range(y0, y1) if xam(px[x, y])) > 0.5 * (y1 - y0)]
    return hang, cot


def main():
    os.makedirs(RA, exist_ok=True)
    hop = dung()
    b = t_exact.dpa_build(OUT)
    if not b.get('build'):
        raise SystemExit('dịch lỗi: %s' % b)
    kq = {'goc': {}, 'so_sanh': {}}
    C.bat(b['build'])
    try:
        C.man(2, 2.5)
        im = C.chup(RA, '00_ranh')
        kq['che_do_ve'] = T.che_do(im)
        for pid, (x, y, w, h, r) in hop.items():
            kq['goc'][pid] = {'r': r, 'so_mau': goc(im, x, y, w, h)}
        for ten, g in SO_SANH.items():
            kq['so_sanh'][ten] = goc(im, g[0], g[1], g[2] - g[0], g[3] - g[1])
        e = K.L['moc.de.gieng']
        C.cham((e[0] + e[2]) // 2, (e[1] + e[3]) // 2, 1.8)
        im2 = C.chup(RA, 'kp_64_TH34')
        kq['ban_phim_hop'] = C.hop_khac(im2, im, (0, 90, 1024, 600))
        kq['ban_phim_luoi'] = phim(im2)
    finally:
        C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    tiles = []
    for pid, (x, y, w, h, r) in list(hop.items()) + [(t_, (g[0], g[1], g[2] - g[0], g[3] - g[1], 6)) for t_, g in SO_SANH.items()]:
        tiles.append(('%s r%d' % (pid, r), im.crop((x - 3, y - 3, x + 21, y + 21)).resize((168, 168), Image.NEAREST)))
    to = Image.new('RGB', (len(tiles) * 176, 190), (40, 40, 40))
    d = ImageDraw.Draw(to)
    for i, (t_, c) in enumerate(tiles):
        to.paste(c, (i * 176 + 4, 18))
        d.text((i * 176 + 4, 2), t_, fill=(255, 255, 255))
    to.save(RA + '/xem_goc.png')
    im2.crop((100, 90, 630, 505)).save(RA + '/xem_ban-phim.png')
    print(json.dumps(kq, ensure_ascii=False))


if __name__ == '__main__':
    main()
