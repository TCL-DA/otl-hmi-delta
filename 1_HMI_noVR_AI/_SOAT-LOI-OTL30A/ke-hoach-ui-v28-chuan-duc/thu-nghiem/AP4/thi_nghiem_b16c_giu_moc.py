# -*- coding: utf-8 -*-
"""08/10/2026 — tiếp T-B16/T-B16b: Delta không có kiểu vẽ "chấm" (CurveStyle 2…5 không vẽ), giá trị ngoài dải bị kéo về đáy (vẫn gai).
Ý cuối: kênh mốc GIỮ giá trị mốc gần nhất thay vì về 0 -> không còn gai từ 0; với kiểu bậc thang (CurveStyle7 = 1) mỗi mốc là một
góc vuông chạm đúng đường BT tại thời điểm mốc. Chỉ đổi SỐ LIỆU bơm vào (W40046 giữ mốc cuối), dùng lại bản dựng T-B16s0 / T-B16s1.
Nếu chọn cách này, bản thật cần 1 dòng macro đồng hồ (chỉ chép W40046 sang $612 khi > 0) — $612 đang dùng chung với Lua / web nên
phải duyệt trước.
    python thi_nghiem_b16c_giu_moc.py      -> kiem-H/b16c/ (cần HMIApp rảnh)"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
import thi_nghiem_b16_cham_moc as B  # noqa: E402

RA = HERE + '/kiem-H/b16c'


def main():
    import kiem_be as KB
    C, T3, t_exact = KB.C, KB.T3, KB.t_exact
    os.makedirs(RA, exist_ok=True)
    kq = {}
    for k in (0, 1):
        b = t_exact.dpa_build(B.ban(k))
        if not b.get('build'):
            kq[k] = {'loi_dich': str(b)[:200]}
            continue
        C.STATE = T3.STATE
        C.bat(b['build'])
        try:
            C.man(2, 2.5)
            C.ghi('W40054', 0)
            C.ghi('W40058', 1)
            t0 = time.time()
            moc = {12: 1, 35: 3, 60: 4}
            giu, ma_giu = 0, 0
            while time.time() - t0 < 80:
                s = int(time.time() - t0)
                bt = 1500 + s * 6
                C.ghi('W40061', bt)
                ma = next((m for g, m in moc.items() if g <= s < g + 15), 0)
                if ma and ma != ma_giu:
                    giu, ma_giu = bt, ma                       # chốt BT đúng lúc mốc mới tới (vòng lặp có thể trễ > 1 s)
                C.ghi('W40046', giu)
                C.ghi('W40048', ma)
                time.sleep(1.0)
            C.chup(RA, 'g%d_man2' % k)
            kq[k] = {'ok': True}
        finally:
            C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False))


if __name__ == '__main__':
    main()
