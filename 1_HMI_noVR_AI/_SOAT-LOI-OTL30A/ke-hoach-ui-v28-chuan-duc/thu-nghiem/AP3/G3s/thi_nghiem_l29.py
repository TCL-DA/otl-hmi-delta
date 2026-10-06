# -*- coding: utf-8 -*-
"""Thí nghiệm L29 (vòng sửa G3) — MỘT lần dịch, nhiều biến thể, trên BẢN SAO bản AP3 (không đổi thư viện, không đổi bản AP3):
  (1) góc bo khung 10.2 của màn 2 (ĐNTĐ-31): V1 antialiasing=1 + EnableCustomRadius=0 · V2 antialiasing=1 + EnableCustomRadius=1 ·
      V3 antialiasing=0 + EnableCustomRadius=0 — chia vòng tròn theo thứ tự phần tử; đo số màu ô 7×7 ở 4 góc (như test_ap3.p06)
  (2) khung bàn phím số (ĐNTĐ-32): 6 ô nhập màn 2 cùng khung KHUNG, TitleHeight khác nhau (TH) — mở từng bàn phím, chụp
    python thi_nghiem_l29.py
Kết quả: thu-nghiem/AP3/G3s/T-L29/*.png + ket-qua.json"""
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

BAN = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1005-v28-AP3.dpa'
SHA = '71e424c0f22fa247'
OUT = HERE + '/OTL30A-T-L29.dpa'
RA = HERE + '/T-L29'
KHUNG = (110, 100, 620, 497)                                  # cùng cỡ khung mặc định đo ở T-KPD (510 × 397), dời vào vùng đồ thị
TH = {'64': 0, '66': 28, '108': 32, '129': 36, '137': 40, '146': 44}
BIEN_THE = [('V1', {'antialiasing': '1', 'EnableCustomRadius': '0'}), ('V2', {'antialiasing': '1', 'EnableCustomRadius': '1'}),
            ('V3', {'antialiasing': '0', 'EnableCustomRadius': '0'})]


def dung():
    import hashlib
    if hashlib.sha256(open(BAN, 'rb').read()).hexdigest()[:16] != SHA:
        raise SystemExit('bản AP3 đã đổi')
    head, ini = W.decode(BAN)
    items = [[bytes(e), [bytes(s) for s in sts]] for e, sts in W.elements_of(ini, '2')]
    khung, n = [], 0
    for it in items:
        e = it[0]
        if (W.getk(e, 'Type'), W.getk(e, 'SubType')) == ('10', '2') and W.getk(e, 'RoundRadius') not in ('', '0', None):
            ten, kv = BIEN_THE[n % 3]
            for k_, v in kv.items():
                e = W.setk(e, k_, v)
            it[0] = e
            khung.append({'pid': W.getk(e, 'nPartsID'), 'bt': ten, 'hop': [int(W.getk(e, k_)) for k_ in ('X', 'Y', 'Width', 'Height')],
                          'r': W.getk(e, 'RoundRadius')})
            n += 1
        pid = W.getk(e, 'nPartsID')
        if W.getk(e, 'Type') == '6' and pid in TH:
            for k_, v in zip(('KeyPadLeft', 'KeyPadTop', 'KeyPadRight', 'KeyPadBottom'), KHUNG):
                e = W.setk(e, k_, v)
            it[0] = W.setk(e, 'TitleHeight', TH[pid])
    ini = W._rebuild_screen(ini, '2', [(e, s) for e, s in items])
    if os.path.exists(OUT):
        os.remove(OUT)
    W.save(OUT, head, ini, src=BAN)
    print('validate', W.validate(OUT).get('ok'), '| khung đổi:', n)
    return khung


def goc(im, hop):
    x, y, w, h = hop
    x0, y0, x1, y1 = x, y, x + w, y + h
    return [len(set(im.crop((gx, gy, gx + 7, gy + 7)).getdata())) for gx, gy in ((x0, y0), (x1 - 7, y0), (x0, y1 - 7), (x1 - 7, y1 - 7))]


def main():
    os.makedirs(RA, exist_ok=True)
    khung = dung()
    b = t_exact.dpa_build(OUT)
    if not b.get('build'):
        raise SystemExit('dịch lỗi: %s' % b)
    kq = {'khung_ban_phim': KHUNG, 'title_height': TH, 'goc': [], 'ban_phim': {}}
    C.bat(b['build'])
    try:
        C.man(2, 2.5)
        im = C.chup(RA, '00_ranh')
        kq['che_do_ve'] = T.che_do(im)
        for k_ in khung:
            kq['goc'].append(dict(k_, so_mau=goc(im, k_['hop'])))
        ranh = Image_open(RA + '/00_ranh.png')
        _h, ini = W.decode(OUT)
        for pid, th in TH.items():
            el = next(e for e, _s in W.elements_of(ini, '2') if W.getk(e, 'nPartsID') == pid)
            x, y, w, h = (int(W.getk(el, k_)) for k_ in ('X', 'Y', 'Width', 'Height'))
            if pid == '146':                                  # áp hút chỉ hiện khi $M47 = 1 (B11 = 0)
                C.ghi('$M47', 1)
                time.sleep(1.5)
            C.cham(x + w // 2, y + h // 2, 1.6)
            im = C.chup(RA, 'kp_%s_TH%d' % (pid, th))
            C.man(2, 1.5)
            im2 = C.chup(RA, 'kp_%s_sau-doi-man' % pid)
            kq['ban_phim'][pid] = {'th': th, 'hop_mo': C.hop_khac(im, ranh), 'con_lai_sau_doi_man': C.hop_khac(im2, ranh)}
    finally:
        C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for bt in ('V1', 'V2', 'V3'):
        ds = [min(x['so_mau']) for x in kq['goc'] if x['bt'] == bt]
        print(bt, 'góc ít màu nhất từng khung:', ds)
    print('chế độ vẽ:', kq['che_do_ve'])
    for pid, v in kq['ban_phim'].items():
        print('bàn phím', pid, v)


def Image_open(p):
    from PIL import Image
    return Image.open(p).convert('RGB')


if __name__ == '__main__':
    main()
