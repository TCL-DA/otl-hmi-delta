# -*- coding: utf-8 -*-
"""AP3 / G3 — lặp ĐÚNG phép thử T-CURSOR (AP0) trên bản AP3: nạp 210 s dữ liệu biết trước (BT = 1000 + 5t, ET = 2000 + 3t,
RoR = 500 − t, mỗi giây một mẫu, đang có mẻ), chạm 5 vị trí 5 / 25 / 50 / 75 / 95 % bề rộng vùng vẽ, đọc $961…$966.
Chỉ đo (state v28-thu). Ra con_tro_210s.json + ảnh."""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, TN)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import chay_T as C  # noqa: E402
import ui_kit_v28 as K  # noqa: E402

C.STATE = 'v28-thu'
vv = K.L['do-thi.vung-ve']
kq = {'cham': []}
C.bat('OTL-30A-AI-1005-v28-AP3')
try:
    C.man(2, 2.5)
    C.ghi('B1', 1)                                            # bật bộ đệm lịch sử như T-CURSOR (chay_T.do_cursor)
    t0 = time.time()
    for t in range(210):
        C.ghi('W40060', [1, 1000 + 5 * t, 2000 + 3 * t, (500 - t) & 0xFFFF, 0, 0, 0, 400 + t, t // 60, t % 60])
        time.sleep(max(0.0, t0 + t + 1 - time.time()))
    a = C.chup(HERE, 'con-tro-210s_truoc')
    px = a.load()
    cot = [x for x in range(vv[0] + 1, vv[2] - 2) if any(px[x, y][2] > 150 and px[x, y][0] < 90 for y in range(vv[1] + 60, vv[3] - 2))]
    kq['duong_cong_x'] = [min(cot), max(cot)] if cot else None
    print('đường cong BT:', kq['duong_cong_x'])
    x1 = max(cot) if cot else vv[2]
    for p in (0.05, 0.25, 0.5, 0.75, 0.95):
        x = int(vv[0] + p * (x1 - vv[0]))
        C.cham(x, (vv[1] + vv[3]) // 2, 1.5)
        m = {a: C.doc(a)[0] for a in ('$966', '$965', '$964', '$961')}
        r = m['$964'] - 65536 if m['$964'] > 32767 else m['$964']
        kq['cham'].append({'ti_le': p, 'x': x, 'gia_tri': m, 't': [(m['$966'] - 1000) / 5.0, (m['$965'] - 2000) / 3.0, 500 - r]})
        print(kq['cham'][-1])
    C.chup(HERE, 'con-tro-210s_sau')
finally:
    C.tat()
json.dump(kq, open(HERE + '/con_tro_210s.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
