# -*- coding: utf-8 -*-
"""08/10/2026 — GĐ0 đề xuất tài khoản (T-ACC-00): HMIApp có thực thi cấp bảo mật `Level` của phần tử không? CHỈ ĐO, bản AP4I gốc.
Chạm 6:140 "Xoá hồ sơ" (Level 2) và 15:4 "Chạm để đăng nhập" (Level 1) khi panel ở cấp khởi động 0 -> chụp màn.
Đạt khi hiện hộp đăng nhập / từ chối (không mở màn xác nhận xoá 8). Nếu HMIApp bỏ qua Level thì mọi phép thử tài khoản phải làm trên panel thật.
    python thi_nghiem_acc0_cap_quyen.py      -> kiem-H/acc0/"""
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/')
sys.path.insert(0, HERE)
import kiem_be as KB  # noqa: E402

RA = HERE + '/kiem-H/acc0'
BAN = json.load(open(HERE + '/dung_AP4I.json', encoding='utf-8'))['ban']


def main():
    C, T3 = KB.C, KB.T3
    os.makedirs(RA, exist_ok=True)
    b = KB.t_exact.dpa_build(BAN)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % str(b)[:300])
    kq = {}
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        KB.man(6, 2.5)
        C.chup(RA, '1_man6_truoc')
        C.cham(873, 449, cho=2.0)                      # 6:140 Xoá hồ sơ, Level 2
        C.chup(RA, '2_man6_cham_xoa')
        kq['w22_sau_cham_xoa'] = KB.w22()
        KB.man(15, 2.5)
        C.cham(512, 325, cho=2.0)                      # 15:4 Chạm để đăng nhập, Level 1
        C.chup(RA, '3_man15_cham_dang_nhap')
        kq['w22_sau_cham_15'] = KB.w22()
    finally:
        C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False))


if __name__ == '__main__':
    main()
