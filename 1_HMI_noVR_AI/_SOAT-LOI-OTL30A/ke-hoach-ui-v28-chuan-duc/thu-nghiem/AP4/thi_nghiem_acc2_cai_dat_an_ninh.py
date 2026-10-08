# -*- coding: utf-8 -*-
"""08/10/2026 — GĐ0 kế hoạch tài khoản Rev 3 (T-ACC-02/05): bật các cài đặt an ninh của Delta trên BẢN SAO AP4I, xem có biên dịch
và chạy được trên HMIApp không, và hộp đăng nhập thay đổi ra sao. CHỈ ĐO.
  T-ACC2: LevelPrompt=1, EnableLoginFailCheck=1 (LoginFailTimes=5), FirstLogin=1, CyberSecurity=1, PasswordPolicy=1, UserPasswordPolicy=1
Đo: chụp lúc khởi động; chạm 6:140 "Xoá hồ sơ" (cấp 2) -> có hộp đăng nhập không (AP4I gốc: chặn im lặng); chạm ô Account -> chụp bàn phím.
    python thi_nghiem_acc2_cai_dat_an_ninh.py dung | do"""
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
BAN = HERE + '/nap/T-ACC2.dpa'
RA = HERE + '/kiem-H/acc2'
DAT = {'LevelPrompt': 1, 'EnableLoginFailCheck': 1, 'LoginFailTimes': 5, 'FirstLogin': 1,
       'PasswordPolicy': 1, 'UserPasswordPolicy': 1}


def dung():
    kit = K.Kit28(src=SRC, kiem_nguon=False)
    kit.flush()
    a, b = W._sec(kit.ini, 'Application')
    sec = kit.ini[a:b]
    for k, v in DAT.items():
        if W.getk(sec, k) == '':
            raise SystemExit('không có khoá %s' % k)
        sec = W.setk(sec, k, v)
    kit.ini = kit.ini[:a] + sec + kit.ini[b:]
    o, h = kit.save(BAN)
    print('T-ACC2 ->', os.path.basename(o), h)


def do():
    import kiem_be as KB
    C, T3 = KB.C, KB.T3
    os.makedirs(RA, exist_ok=True)
    b = KB.t_exact.dpa_build(BAN)
    kq = {'dich': {k: str(v)[:300] for k, v in b.items()} if isinstance(b, dict) else str(b)[:300]}
    if not b.get('build'):
        json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        raise SystemExit('dịch lỗi %s' % str(b)[:400])
    C.STATE = T3.STATE
    C.bat(b['build'])
    try:
        time.sleep(3.0)
        C.chup(RA, '0_khoi_dong')
        KB.man(6, 2.5)
        C.cham(873, 449, cho=2.0)                      # 6:140 Xoá hồ sơ, Level 2
        C.chup(RA, '1_cham_xoa_cap2')
        kq['w22_sau_cham'] = KB.w22()
        C.cham(630, 313, cho=2.0)                      # ô Account của hộp Login (đo trên ảnh T-ACC-00 màn 15)
        C.chup(RA, '2_cham_o_account')
    finally:
        C.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False)[:600])


if __name__ == '__main__':
    {'dung': dung, 'do': do}[sys.argv[1] if len(sys.argv) > 1 else 'dung']()
