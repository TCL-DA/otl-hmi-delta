# -*- coding: utf-8 -*-
"""SỐ ĐO BỔ SUNG CHO ĐNTĐ-16 (05/10/2026) — chữ và biển cấm ở các trạng thái khoá CÓ THẬT khi vận hành.

Lượt đo trong test_v28.chay (trạng thái c) khoá START trong lúc đèn nhãn đang ở 'Dừng chương trình' — tổ hợp này KHÔNG xảy ra
với macro C.5 (đang có mẻ thì B3 = 0, R-SAF-04). Ở đây đo hai trạng thái thật, tiếng Anh và tiếng Việt, trên bản chữ vẽ lúc chạy:
  d  máy rảnh, START bị khoá chiều bật (B3 = 1):          nhãn START 'Start batch' / 'Bắt đầu mẻ' + biển cấm
  e  đang có mẻ ở chế độ rang thường, nút chế độ bị khoá (B12 = 1): 'Batch running' + biển cấm + 'Manual' / 'Rang thường'
(đang có mẻ ở chế độ tự động — 'Auto' / 'Tự động' — đã đo ở trạng thái b của test.)
Cách đo như test_v28: ảnh thật trừ ảnh đối chứng không chữ chụp cùng bộ nhớ; khe = khoảng cách hộp bao của mực chữ tới hộp
38 × 38 của biển cấm (âm = lấn vào). Ra: ket-qua_dntd16.json + zoom_dntd16.png. Chạy: python do_dntd16.py (HMIApp, state v28-thu)
"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
sys.path.insert(0, TN)
import test_v28 as T  # noqa: E402

K = T.K
A = (('W40061', 1662), ('W40062', 2284), ('W40063', -35), ('W40064', 35), ('W40068', 5), ('W40069', 12), ('W40065', 75), ('W40066', 60),
     ('W40067', 53), ('W40085', 4950), ('W40119', 1), ('W40008', 0), ('W40016', 0), ('W40001', 0), ('W40023', 0), ('W40015', 0), ('W40151', 0),
     ('W40007', 0), ('W40012', 0), ('W40094', 0), ('W40095', 0),
     ('$M36', 55), ('$M34', 75), ('$M35', 60), ('$M20', 160), ('$M21', 196), ('$995', 0), ('$996', 0), (T.ME, 0),
     ('$966', 1746), ('$965', 2309), ('$964', -97), ('$961', 55),
     ('B10', 1), ('B11', 0), ('B3', 0), ('B12', 0), ('B13', 0), ('B14', 0))
TT = {'d': ((('W40008', 1),), {'B3': 1, T.ME: 0, 'B12': 0}),                       # cửa xả mở -> macro nền v26 đặt B3 = 1
      'e': ((('W40008', 0), (T.ME, 1), ('B12', 1)), {'B3': 0, T.ME: 1, 'B12': 1})}


def main():
    from PIL import Image
    import chay_T as C
    C.STATE = 'v28-thu'
    ban = T.BAN['chay']
    L = K.L

    def dat(tt):
        for a, v in A:
            C.ghi(a, v)
        for a, v in TT[tt][0]:
            C.ghi(a, v)
        time.sleep(1.8)
        return {a: C.doc(a)[0] for a in TT[tt][1]}
    ref, kq, anh = {}, {'ban': os.path.basename(ban), 'trang_thai': {}}, {}
    C.bat(T.TEN0['chay'])
    try:
        C.man(90, 2.0)
        C.ghi('W40057', 0)
        for tt in ('d', 'e'):
            dat(tt)
            ref[tt] = C.chup(HERE, 'dntd16_0_' + tt).convert('RGB')
    finally:
        C.tat()
    C.bat(T.TEN['chay'])
    try:
        C.man(90, 2.0)
        for lang, ten_ng in ((0, 'EN'), (1, 'VI')):
            C.ghi('W40057', lang)
            time.sleep(6.0 if lang else 1.0)                   # đổi ngôn ngữ cần 1–5 s
            for tt in ('d', 'e'):
                thuc = dat(tt)
                nho = {}

                def doc(a):
                    if a not in nho:
                        nho[a] = C.doc(T._ngan(a))[0]
                    return nho[a]
                ten = 'dntd16_%s_%s' % (tt, ten_ng)
                im = C.chup(HERE, ten).convert('RGB')
                anh[ten] = im
                le = T.do_le(im, ref[tt], ban, T.T90, lang, doc)
                bien = [b for b in T.do_bien_cam(im, ban, T.T90, doc, le) if b['bien']]
                kq['trang_thai'][ten] = {'bo_nho_doc_lai': thuc, 'dung_nhu_dat': thuc == TT[tt][1],
                                         'diem_khac_ngoai_o_chu': T.ngoai_o_chu(im, ref[tt], ban, T.T90),
                                         'bien_cam': [{'nut': b['key'], 'coil': b['coil'], 'hop_bien_cam': b['bien'],
                                                       'chu': [{'chuoi': c[1], 'khe_ngang': c[2], 'khe_doc': c[3]} for c in b['chu']]} for b in bien]}
        C.ghi('W40057', 0)
    finally:
        C.tat()
    json.dump(kq, open(HERE + '/ket-qua_dntd16.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for ten, v in kq['trang_thai'].items():
        print(ten, 'đúng như đặt:', v['dung_nhu_dat'], '| điểm khác ngoài ô chữ:', v['diem_khac_ngoai_o_chu'])
        for b in v['bien_cam']:
            print('    nút %s (coil %s):' % (b['nut'], b['coil']), [(c['chuoi'], 'ngang %d' % c['khe_ngang'], 'dọc %d' % c['khe_doc']) for c in b['chu']])
    hop = (L['che-do'][0] - 6, L['che-do'][1] - 6, L['start'][2] + 6, L['start'][3] + 6)        # tờ phóng 3 lần: nút chế độ + START ở 4 ảnh
    w, h = (hop[2] - hop[0]) * 3, (hop[3] - hop[1]) * 3
    to = Image.new('RGB', (w, (h + 6) * len(anh)), (255, 0, 255))
    for i, ten in enumerate(sorted(anh)):
        to.paste(anh[ten].crop(hop).resize((w, h), Image.LANCZOS), (0, i * (h + 6)))
    to.save(HERE + '/zoom_dntd16.png')
    print('thứ tự ảnh trong zoom_dntd16.png:', sorted(anh))


if __name__ == '__main__':
    main()
