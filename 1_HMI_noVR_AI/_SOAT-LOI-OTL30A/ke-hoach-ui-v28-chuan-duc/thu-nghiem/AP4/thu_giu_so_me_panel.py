# -*- coding: utf-8 -*-
import sys, time
sys.stdout.reconfigure(encoding='utf-8')
AP4 = 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4'
sys.path.insert(0, AP4)
from thi_nghiem_acc15_vung_tcp import Mb
from panel_mk import MK
from vncdotool import api
m = Mb('169.254.116.153')
ME = [34, 25, 15, 6, 7, 45, 3, 48, 28, 3, 39]          # me 16:20: DE 06:07, FCs 09:55, xa 13:35
m.ghi(900, ME); m.ghi(683, [77])                      # $683 = o cu (doi chung)
print('truoc: $900..$910', m.doc(3, 900, 11), '· $683', m.doc(3, 683, 1), flush=True)
c = api.connect('169.254.116.153::5900', password=MK)
def cham(x, y, cho):
    c.mouseMove(x, y); c.mousePress(1); time.sleep(cho)
time.sleep(1.5); c.captureScreen(AP4 + '/panel-thu/giu_1-truoc.png')
cham(150, 557, 2.0); cham(507, 45, 12.0)               # Ho so -> Lam moi (board nap lai ngay gio 30 ho so)
c.captureScreen(AP4 + '/panel-thu/giu_2-ho-so.png')
cham(52, 45, 2.5)
c.captureScreen(AP4 + '/panel-thu/giu_3-sau.png')
sau = m.doc(3, 900, 11)
print('sau:   $900..$910', sau, '· $683', m.doc(3, 683, 1), flush=True)
print('KET QUA giu so me tren panel that:', 'DAT' if sau == ME else 'LOI', flush=True)
c.disconnect()
