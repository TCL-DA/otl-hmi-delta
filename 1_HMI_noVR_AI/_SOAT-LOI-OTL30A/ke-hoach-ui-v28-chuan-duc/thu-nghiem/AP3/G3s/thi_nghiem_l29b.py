# -*- coding: utf-8 -*-
"""Thí nghiệm L29 lượt 2 (sau lượt 1: antialiasing / EnableCustomRadius KHÔNG làm khung có viền bo góc; khung không viền 2:193 thì bo).
  (1) 5 cách vẽ viền cho khung 10.2 (đều antialiasing=1):
      A ShowBorder=0, BorderType=6, State BorderStyle=1, ECR=0 · B ShowBorder=0, BorderType=6, BorderStyle=0, ECR=0 (không nét viền)
      C ShowBorder=1, BorderType=6, BorderStyle=1, ECR=0 · D ShowBorder=0, BorderType=0, BorderStyle=1, ECR=0
      E như A nhưng ECR=1
  (2) bàn phím số: khung KHUNG trên 3 ô nhập, TitleHeight 28 / 34 / 40; MỖI ô một phiên HMIApp (bàn phím không tự đóng khi đổi màn — lượt 1)
    python thi_nghiem_l29b.py
Kết quả: thu-nghiem/AP3/G3s/T-L29b/"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(os.path.dirname(HERE))
MCP = 'F:/Project/112_Quanly/mcp-dpa'
for p_ in (MCP + '/emu', MCP, TN, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script'):
    sys.path.insert(0, p_)
import dpa_writer as W  # noqa: E402
import t_exact  # noqa: E402
import chay_T as C  # noqa: E402
import test_v28 as T  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

BAN = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1005-v28-AP3.dpa'
OUT = HERE + '/OTL30A-T-L29b.dpa'
RA = HERE + '/T-L29b'
KHUNG = (110, 100, 620, 497)
TH = {'64': 28, '66': 34, '108': 40}
CACH = {'A': ({'ShowBorder': '0', 'BorderType': '6', 'EnableCustomRadius': '0'}, {'BorderStyle': '1'}),
        'B': ({'ShowBorder': '0', 'BorderType': '6', 'EnableCustomRadius': '0'}, {'BorderStyle': '0'}),
        'C': ({'ShowBorder': '1', 'BorderType': '6', 'EnableCustomRadius': '0'}, {'BorderStyle': '1'}),
        'D': ({'ShowBorder': '0', 'BorderType': '0', 'EnableCustomRadius': '0'}, {'BorderStyle': '1'}),
        'E': ({'ShowBorder': '0', 'BorderType': '6', 'EnableCustomRadius': '1'}, {'BorderStyle': '1'})}
GAN = {'194': 'A', '197': 'B', '202': 'C', '208': 'D', '214': 'E', '8': 'A', '122': 'B', '155': 'C', '187': 'D', '193': 'E'}


def dung():
    head, ini = W.decode(BAN)
    items = [[bytes(e), [bytes(s) for s in sts]] for e, sts in W.elements_of(ini, '2')]
    khung = []
    for it in items:
        pid = W.getk(it[0], 'nPartsID')
        if pid in GAN:
            ke, ks = CACH[GAN[pid]]
            e = W.setk(it[0], 'antialiasing', '1')
            for k_, v in ke.items():
                e = W.setk(e, k_, v)
            it[0] = e
            it[1] = [W.setk(s, 'BorderStyle', ks['BorderStyle']) for s in it[1]]
            khung.append({'pid': pid, 'cach': GAN[pid], 'hop': [int(W.getk(e, k_)) for k_ in ('X', 'Y', 'Width', 'Height')], 'r': W.getk(e, 'RoundRadius')})
        if W.getk(it[0], 'Type') == '6' and pid in TH:
            e = it[0]
            for k_, v in zip(('KeyPadLeft', 'KeyPadTop', 'KeyPadRight', 'KeyPadBottom'), KHUNG):
                e = W.setk(e, k_, v)
            it[0] = W.setk(e, 'TitleHeight', TH[pid])
    ini = W._rebuild_screen(ini, '2', [(e, s) for e, s in items])
    if os.path.exists(OUT):
        os.remove(OUT)
    W.save(OUT, head, ini, src=BAN)
    print('validate', W.validate(OUT).get('ok'))
    return khung, ini


def goc(im, hop):
    x, y, w, h = hop
    return [len(set(im.crop((gx, gy, gx + 7, gy + 7)).getdata())) for gx, gy in ((x, y), (x + w - 7, y), (x, y + h - 7), (x + w - 7, y + h - 7))]


def main():
    os.makedirs(RA, exist_ok=True)
    khung, ini = dung()
    b = t_exact.dpa_build(OUT)
    if not b.get('build'):
        raise SystemExit('dịch lỗi: %s' % b)
    kq = {'khung_ban_phim': KHUNG, 'goc': [], 'ban_phim': {}}
    for lan, pid in enumerate(TH):
        C.bat(b['build'])
        try:
            C.man(2, 2.5)
            im = C.chup(RA, '00_ranh_%d' % lan)
            if lan == 0:
                kq['che_do_ve'] = T.che_do(im)
                for k_ in khung:
                    kq['goc'].append(dict(k_, so_mau=goc(im, k_['hop'])))
            el = next(e for e, _s in W.elements_of(ini, '2') if W.getk(e, 'nPartsID') == pid)
            x, y, w, h = (int(W.getk(el, k_)) for k_ in ('X', 'Y', 'Width', 'Height'))
            C.cham(x + w // 2, y + h // 2, 1.8)
            im2 = C.chup(RA, 'kp_%s_TH%d' % (pid, TH[pid]))
            kq['ban_phim'][pid] = {'th': TH[pid], 'hop_mo': C.hop_khac(im2, im, (0, 90, 1024, 600)), 'che_do_ve': T.che_do(im)}
        finally:
            C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    im = Image.open(RA + '/00_ranh_0.png').convert('RGB')
    tiles = []
    for k_ in kq['goc']:
        x, y, w, h = k_['hop']
        for gx, gy in ((x - 3, y - 3), (x + w - 21, y + h - 21)):
            tiles.append(('%s %s r%s %s' % (k_['cach'], k_['pid'], k_['r'], k_['so_mau']), im.crop((gx, gy, gx + 24, gy + 24)).resize((168, 168), Image.NEAREST)))
    to = Image.new('RGB', (10 * 176, 2 * 190), (40, 40, 40))
    d = ImageDraw.Draw(to)
    for i, (t_, c) in enumerate(tiles):
        cx, cy = (i // 2 % 10) * 176 + 4, (i % 2) * 190 + 18
        to.paste(c, (cx, cy))
        if i % 2 == 0:
            d.text((cx, cy - 16), t_, fill=(255, 255, 255))
    to.save(RA + '/xem_goc.png')
    kp = Image.new('RGB', (3 * 520, 430), (40, 40, 40))
    d = ImageDraw.Draw(kp)
    for i, pid in enumerate(TH):
        c = Image.open('%s/kp_%s_TH%d.png' % (RA, pid, TH[pid])).convert('RGB').crop((100, 90, 620, 505))
        kp.paste(c, (i * 520, 14))
        d.text((i * 520 + 4, 0), 'TH %d' % TH[pid], fill=(255, 255, 0))
    kp.save(RA + '/to_ban-phim.png')
    for k_ in kq['goc']:
        print(k_['cach'], k_['pid'], k_['r'], k_['so_mau'])
    print('chế độ vẽ:', kq['che_do_ve'], {p: v['che_do_ve'] for p, v in kq['ban_phim'].items()})
    for pid, v in kq['ban_phim'].items():
        print('bàn phím', pid, v)


if __name__ == '__main__':
    main()
