# -*- coding: utf-8 -*-
"""Chung minh board ghi de $600..$809 khi nap lai ngay gio ho so: ghi moi, bam 'Lam moi' man Ho so, doc lai."""
import sys, time
sys.stdout.reconfigure(encoding='utf-8')
AP4 = 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4'
sys.path.insert(0, AP4)
from thi_nghiem_acc15_vung_tcp import Mb
from panel_mk import MK
from vncdotool import api
O = [int(x) for x in sys.argv[1].split(',')]
m = Mb('169.254.116.153')
for a in O: m.ghi(a, [77])
print('truoc', {a: m.doc(3, a, 1)[0] for a in O}, flush=True)
c = api.connect('169.254.116.153::5900', password=MK)
def cham(x, y, cho):
    c.mouseMove(x, y); c.mousePress(1); time.sleep(cho)
cham(150, 557, 2.0)      # Ho so
cham(507, 45, 12.0)      # Lam moi -> board nap lai ngay gio 30 ho so
c.captureScreen(AP4 + '/panel-thu/ghi-de_ho-so.png')
print('sau  ', {a: m.doc(3, a, 1)[0] for a in O}, flush=True)
cham(52, 45, 1.5)        # ve Van hanh
c.disconnect()
