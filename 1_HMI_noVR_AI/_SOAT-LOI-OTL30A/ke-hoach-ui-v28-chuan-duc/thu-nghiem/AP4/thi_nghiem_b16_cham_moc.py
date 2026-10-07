# -*- coding: utf-8 -*-
"""Đêm 08/10/2026 (việc 6, chủ máy đã duyệt từ 07/10: "chấm điểm mốc trên đồ thị"): thí nghiệm KIỂU VẼ kênh mốc.
Hiện kênh 7 (cam, $612 = BT tại mốc, giữ 15 s rồi 0) vẽ thành GAI NHỌN dựng từ 0. Muốn: một CHẤM trên đường BT.
Đồ thị 9.1 có khoá CurveStyle<n> (bản phát hành đều = 0) — chưa biết các giá trị khác vẽ ra sao. Thí nghiệm:
  T-B16s<k> = AP4I với CurveStyle7 = k (k = 0…5), mọi thứ khác giữ nguyên.
  Đo trên HMIApp: bật đồ thị ($942 qua W40058), cho BT tăng đều, phát 3 mốc (mã 1, 3, 4) — chụp màn 2 sau ~80 s.
  Đạt khi có biến thể vẽ chấm tại mốc mà KHÔNG có vệt ở đường 0 giữa các mốc.
    python thi_nghiem_b16_cham_moc.py dung   -> nap/T-B16s0..5.dpa (chỉ ghi file, không cần HMIApp)
    python thi_nghiem_b16_cham_moc.py do     -> kiem-H/b16/ (cần HMIApp rảnh)"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402
from ui_kit_v28 import W  # noqa: E402

SRC = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1007-v28-AP4I.dpa'
RA = HERE + '/kiem-H/b16'
KIEU = range(6)
DO_THI = {'2': '77', '21': '11'}


def ban(k):
    return HERE + '/nap/T-B16s%d.dpa' % k


def dung():
    for k in KIEU:
        kit = K.Kit28(src=SRC, kiem_nguon=False)
        kit.flush()
        for sid, pid in DO_THI.items():
            items, n = [], 0
            for e, sts in W.elements_of(kit.ini, sid):
                e, sts = bytes(e), [bytes(s) for s in sts]
                if W.getk(e, 'nPartsID') == pid:
                    if W.getk(e, 'CurveEnable7') != '1' or W.getk(e, 'MemPos7') != '12':
                        raise SystemExit('%s:%s kênh 7 không phải kênh mốc' % (sid, pid))
                    e = W.setk(e, 'CurveStyle7', k)
                    n += 1
                items.append((e, sts))
            if n != 1:
                raise SystemExit('màn %s không thấy đồ thị' % sid)
            kit.ini = W._rebuild_screen(kit.ini, sid, items)
        o, h = kit.save(ban(k))
        print('T-B16s%d -> %s %s' % (k, os.path.basename(o), h))


def do():
    import kiem_be as KB
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    os.makedirs(RA, exist_ok=True)
    kq = {}
    for k in KIEU:
        b = t_exact.dpa_build(ban(k))
        if not b.get('build'):
            kq[k] = {'loi_dich': str(b)[:200]}
            print('T-B16s%s: dịch lỗi' % k)
            continue
        C.STATE = T3.STATE
        C.bat(b['build'])
        try:
            C.man(2, 2.5)
            C.ghi('W40054', 0)
            C.ghi('W40058', 1)
            t0 = time.time()
            moc = {12: 1, 35: 3, 60: 4}                        # giây -> mã mốc (Charge, DE, FCs)
            bt = 1500
            while time.time() - t0 < 80:
                s = int(time.time() - t0)
                bt = 1500 + s * 6
                C.ghi('W40061', bt)
                ma = next((m for g, m in moc.items() if g <= s < g + 15), 0)
                C.ghi('W40046', bt if ma else 0)
                C.ghi('W40048', ma)
                time.sleep(1.0)
            C.chup(RA, 's%s_man2' % k)
            kq[k] = {'ok': True}
        finally:
            C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False))


if __name__ == '__main__':
    {'dung': dung, 'do': do}[sys.argv[1] if len(sys.argv) > 1 else 'dung']()
