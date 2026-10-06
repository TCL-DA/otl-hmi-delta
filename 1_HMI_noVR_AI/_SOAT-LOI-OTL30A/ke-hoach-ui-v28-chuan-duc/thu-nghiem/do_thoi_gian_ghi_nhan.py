# -*- coding: utf-8 -*-
"""T-ALM (phan do): HMI can ma trang thai W40041 dung yen BAO LAU thi moi ghi nhan canh bao?
   Chi chay HMIApp (khong firmware). Moi phep thu: ghi ma nen 21 (chu den) cho on dinh -> ghi ma do 401 trong T giay
   -> ghi 999 (khong co dong canh bao) -> cho 3 s -> chup dong trang thai man 1, dem diem anh DO.
   Co chu do  = ma 401 da duoc ghi nhan.   python do_thoi_gian_ghi_nhan.py <build HMI> <thu muc ra>"""
import os, sys, time, shutil, json
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'F:\Project\112_Quanly\mcp-dpa')
sys.path.insert(0, r'F:\Project\112_Quanly\mcp-dpa\emu')
import otl_emu as E
from otl_emu import Emu, LinkClient
from PIL import Image

BUILD, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
STATE = '_talm_do'
os.environ.setdefault('OTL_EMU_START_DELAY_MS', '0')
e = Emu()
e.prepare(BUILD, model='DOP-110WS', state=STATE, fresh_state=True)
e.start()
time.sleep(4)
lc = LinkClient().open()
VUNG = (170, 108, 700, 150)       # dong noi dung cua bang canh bao tren man 1 (toa do 1024x600)


def do(ten):
    p = os.path.join(OUT, ten + '.png')
    e.shot(p)
    im = Image.open(p).convert('RGB').crop(VUNG)
    px = im.load()
    red = dark = 0
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = px[x, y]
            if r > 150 and g < 90 and b < 90:
                red += 1
            elif r < 90 and g < 90 and b < 90:
                dark += 1
    return red, dark


kq = []
try:
    lc.write_words(40050, [1])            # man 1
    time.sleep(2)
    for T in (0.3, 0.6, 1.0, 1.2, 1.5, 2.0, 3.0):
        lc.write_words(40041, [21])       # nen: ma co chu den
        time.sleep(4)
        r0 = do('T%.1f_0-nen' % T)
        t0 = time.time()
        lc.write_words(40041, [401])      # ma do
        while time.time() - t0 < T:
            time.sleep(0.01)
        lc.write_words(40041, [999])      # ma khong co dong canh bao
        giu = time.time() - t0
        time.sleep(3)
        r1 = do('T%.1f_1-sau' % T)
        kq.append({'giu_s': round(giu, 2), 'nen_do_den': r0, 'sau_do_den': r1, 'ghi_nhan_401': r1[0] > 30})
        print('giu %.2f s | nen (do,den)=%s | sau=%s | ghi nhan 401: %s' % (giu, r0, r1, r1[0] > 30), flush=True)
    # ma do giu lau roi doi sang ma KHAC CO CHU sau dung 1,0 s (giong firmware: 410 roi 414)
    for T in (1.0, 2.0):
        lc.write_words(40041, [21]); time.sleep(4)
        t0 = time.time()
        lc.write_words(40041, [401])
        while time.time() - t0 < T:
            time.sleep(0.01)
        lc.write_words(40041, [23])       # ma thuong co chu (den)
        time.sleep(3)
        r1 = do('T%.1f_2-roi-ma-thuong' % T)
        print('401 giu %.1f s roi sang ma 23 | sau (do,den)=%s' % (T, r1), flush=True)
        kq.append({'giu_s': T, 'roi_sang': 23, 'sau_do_den': r1})
    json.dump(kq, open(os.path.join(OUT, 'ket-qua.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
finally:
    try:
        lc.close()
    except Exception:      # noqa: BLE001
        pass
    e.stop()
    p = os.path.join(E.STATE_DIR, STATE)
    if os.path.isdir(p):
        shutil.rmtree(p, ignore_errors=True)
