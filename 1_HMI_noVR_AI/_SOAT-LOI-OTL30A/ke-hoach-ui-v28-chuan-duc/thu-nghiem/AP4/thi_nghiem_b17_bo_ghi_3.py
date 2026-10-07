# -*- coding: utf-8 -*-
"""08/10/2026 (việc 7 đêm 07->08, chủ máy duyệt 07/10: "H0002 lưu 1 dòng/mẻ trên HMI"): DÒ KHOÁ kích ghi theo bit của bộ ghi History.
Sách DIAScreen (tr.547): Trigger = Timer hoặc Memory Address (bit ON thì lấy mẫu). Trong .dpa: Trigger<nn>=0/1, nhưng chưa biết ô địa chỉ
kích nằm ở khoá nào -> dựng 2 biến thể từ AP4I, thêm bộ ghi 3 (chép khối bộ ghi 2) đọc $721…$732, kích bằng bit $720.0:
  T-B17a: Trigger03=1, TimerVar03=$959.0          (ô "Custom cycle" dùng chung cho địa chỉ kích?)
  T-B17b: Trigger03=1, DataSamplingVar03=$959.0   (ô điều khiển lấy mẫu?)
Bảng 9.2 màn 10 đổi ReadBuffer 1 -> 3 để nhìn số dòng. Đo: 2 xung 2 s (giá trị 101…, 201…), rồi GIỮ bit 6 s (301…) -> đếm dòng:
  3 dòng = kích theo sườn; nhiều dòng ở lần giữ = kích theo mức (lấy mẫu mỗi chu kỳ khi bit = 1); 0 dòng = khoá sai.
    python thi_nghiem_b17_bo_ghi_3.py dung   -> nap/T-B17a.dpa, T-B17b.dpa (chỉ ghi file)
    python thi_nghiem_b17_bo_ghi_3.py do     -> kiem-H/b17/ (cần HMIApp rảnh)"""
import json
import os
import re
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

SRC = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1007-v28-AP4I.dpa'
RA = HERE + '/kiem-H/b17'
BIT, DAU, SO_WORD = '$720.0', 721, 12            # $96x đã có ô dùng; Modbus TCP của HMI chỉ mở $0…$1023 -> vùng trống $720…$732
BIEN = {'a': {'TimerVar03': BIT}, 'b': {'DataSamplingVar03': BIT}}


def ban(k):
    return HERE + '/nap/T-B17%s.dpa' % k


def khoi_bo_ghi_3(sec, them):
    """Chép khối bộ ghi 2 (ReadLink02 … CSVTitleRow02) thành bộ ghi 3. Khoá ColumnXxxNN là số cột, KHÔNG đổi."""
    a = sec.index(b'ReadLink02=')
    m = re.search(rb'CSVTitleRow02=[^\r\n]*\r\n', sec)
    khoi = sec[a:m.end()]
    khoi = re.sub(rb'(?m)^(?!Column)([A-Za-z]+)02=', rb'\g<1>03=', khoi)
    khoi = re.sub(rb'(?m)^(Str(?:Date|Time)Fmt0\d)-02=', rb'\g<1>-03=', khoi)
    dat = {'ReadLink03': '0', 'ReadVar03': '$%d' % DAU, 'ReadMemLen03': str(SO_WORD), 'EnableInterlock03': '0',
           'InterlockVar03': 'None', 'SampleCycle03': '1000', 'SampleNumber03': '1000', 'Trigger03': '1',
           'Title03': 'H0003', 'EnableMultiFile03': '0', 'MultiFileName03': 'Batches', 'MultiSaveTriggerVar03': 'None'}
    dat.update(them)
    for k, v in dat.items():
        if not re.search(rb'(?m)^' + k.encode() + rb'=', khoi):
            raise SystemExit('khối bộ ghi 3 thiếu khoá %s' % k)
        khoi = W.setk(khoi, k, v)
    if khoi.count(b'Title03=') != 1 or re.search(rb'(?m)^(?!Column)[A-Za-z]+02=', khoi):
        raise SystemExit('đổi số bộ ghi sót')
    return sec[:m.end()] + khoi + sec[m.end():]


def dung():
    for k, them in BIEN.items():
        kit = K.Kit28(src=SRC, kiem_nguon=False)
        kit.flush()
        a, b = W._sec(kit.ini, 'History')
        sec = kit.ini[a:b]
        if W.getk(sec, 'HistoryCount') != '2':
            raise SystemExit('nguồn không phải 2 bộ ghi')
        sec = W.setk(khoi_bo_ghi_3(sec, them), 'HistoryCount', 3)
        kit.ini = kit.ini[:a] + sec + kit.ini[b:]
        items, n = [], 0
        for e, sts in W.elements_of(kit.ini, '10'):
            e, sts = bytes(e), [bytes(s) for s in sts]
            if W.getk(e, 'Type') == '9' and W.getk(e, 'SubType') == '2':
                e = W.setk(e, 'ReadBuffer', 3)
                n += 1
            items.append((e, sts))
        if n != 1:
            raise SystemExit('màn 10 không có đúng 1 bảng 9.2')
        kit.ini = W._rebuild_screen(kit.ini, '10', items)
        o, h = kit.save(ban(k))
        print('T-B17%s -> %s %s' % (k, os.path.basename(o), h))


def xung(C, goc, giu):
    C.ghi('$%d' % DAU, [goc + i for i in range(SO_WORD)])
    time.sleep(1.0)
    C.ghi(BIT.split('.')[0], 1)
    time.sleep(giu)
    C.ghi(BIT.split('.')[0], 0)
    time.sleep(2.0)


def do():
    import kiem_be as KB
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    os.makedirs(RA, exist_ok=True)
    kq = {}
    for k in BIEN:
        b = t_exact.dpa_build(ban(k))
        if not b.get('build'):
            kq[k] = {'loi_dich': str(b)[:400]}
            print('T-B17%s: dịch lỗi %s' % (k, str(b)[:300]))
            continue
        C.STATE = T3.STATE
        C.bat(b['build'])
        try:
            KB.man(10, 2.5)
            C.chup(RA, '%s_0_truoc' % k)
            xung(C, 100, 2.0)
            xung(C, 200, 2.0)
            xung(C, 300, 6.0)
            KB.man(2, 1.5)
            KB.man(10, 2.5)
            C.chup(RA, '%s_1_sau' % k)
            kq[k] = {'ok': True, 'doc_dau': C.doc('$%d' % DAU, 3), 'doc_bit': C.doc(BIT.split('.')[0])}
        finally:
            C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False))


if __name__ == '__main__':
    {'dung': dung, 'do': do}[sys.argv[1] if len(sys.argv) > 1 else 'dung']()
