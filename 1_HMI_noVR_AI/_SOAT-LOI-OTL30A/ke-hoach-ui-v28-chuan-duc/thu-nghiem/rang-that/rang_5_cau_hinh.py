# -*- coding: utf-8 -*-
"""R0 mục 7.2 pha B (14/10/2026) — RANG trên PANEL + BOARD THẬT (bàn thử, không tải), chủ máy chốt: 2 mẻ thường + 2 mẻ AUTO.
Bàn thử có biến tần gió ID 5 + module relay ngoài ID 7; KHÔNG có núm vặn, KHÔNG có đầu cân (chủ máy trả lời 14/10).
  C1 tắt hết                         : 1 mẻ thường + 1 mẻ AUTO
  C6 đủ bộ bàn thử có (vacuum, loader không cân, relay ngoài, đốt khói, tách đá, khuấy riêng): 1 mẻ thường + 1 mẻ AUTO
Tín hiệu lửa CH1 trên bàn = CÔNG TẮC TAY của chủ máy. Board chỉ CHỐT cấu hình khi KHÔNG có lửa (mcOptIdle) và đóng gas sau 75 s nếu
không có lửa (414) -> mỗi cấu hình: chờ công tắc TẮT -> ghi $M62 -> chờ công tắc BẬT -> rang. Bài in dòng 'CHO CHU MAY: …' và tự chờ.
Mẻ dùng hồ sơ ô 5 'thu1' (rang_5_ho_so.HO_SO[0]). Cuối bài trả bàn thử về 34496 (30 kg + đốt khói + tách đá), $M63 = 0.
    python rang_5_cau_hinh.py <thư mục tổng> [từ cấu hình thứ mấy, 1..2]"""
import os
import sys
import time

import rang_5_ho_so as R5
import thu_5_cau_hinh as C5
import thu_cau_hinh_that as T

S30 = 0x8000 | (3 << 6)
THU_TU = [  # (tên, $M62)
    ('C1_tat_ca_tat', S30),
    ('C6_du_bo_ban_thu', S30 | 0x0004 | 0x0008 | 0x0020 | 0x0200 | 0x0400 | 0x0800),
]
CHO_CHU_MAY_S = 1800


def co_lua():
    """$820.0 = gasSignal của board (chân CH1)."""
    try:
        return T.mb().doc(3, T.mb().o(600), 1)[0] & 1
    except Exception:  # noqa: BLE001
        T._mb['m'] = None
        return None


def cho_cong_tac(muon, viec):
    if co_lua() == muon:
        return True
    print('CHO CHU MAY: %s công tắc lửa (%s)' % ('BẬT' if muon else 'TẮT', viec), flush=True)
    ok = T.cho_dk(lambda: co_lua() == muon, CHO_CHU_MAY_S)
    print('   công tắc lửa = %s (%s)' % (co_lua(), 'DAT' if ok else 'HET GIO'), flush=True)
    return ok


def dat_cau_hinh(ten, v):
    if os.environ.get('OTL_DA_CHOT') == str(v) and T.M(62) == v:     # 14/10: board đã chốt v lúc trước (lửa tắt), $M62 không đổi
        print('== %s: $M62 = %s đã chốt từ trước — không chờ tắt lửa' % (ten, v), flush=True)
        return True
    if not cho_cong_tac(0, 'để board chốt cấu hình %s' % ten):
        return False
    T.ghi(955, 2026)                                   # Chuyên gia (bàn thử)
    time.sleep(4)
    T.ghi_M(63, 0)
    T.ghi_M(62, v)
    ok = T.cho_dk(lambda: T.M(62) == v and T.doc(461) == C5.guong(v), 10)
    time.sleep(3)                                      # board chốt ở vòng quét kế tiếp (máy đứng yên)
    print('== %s: $M62 = %s, gương $461 = %s (%s)' % (ten, T.M(62), T.doc(461), 'DAT' if ok else 'LOI'), flush=True)
    return ok


def main():
    tong = os.path.abspath(sys.argv[1]).replace('\\', '/')   # 14/10: đường dẫn tương đối -> ffmpeg concat ghép đôi đường dẫn
    if len(sys.argv) > 2 and sys.argv[2] in ('bu', 'c1'):
        if sys.argv[2] == 'c1':                 # 14/10 chiều: C1 thường (lưu lại ô 5 — thẻ bị xoá toàn bộ) + C1 AUTO
            BU[:] = [(THU_TU[0], ('thuong', 'auto'))]
        return chay_bu(tong)
    tu = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    os.makedirs(tong, exist_ok=True)
    R5.VIDEO = 'F:/Kho-anh/10_Video/HMI-v28-panel/' + time.strftime('%y%m%d')
    kb = R5.HO_SO[0]
    try:
        for ten, v in THU_TU[tu - 1:]:
            if T.doc(0) != 0 or T.doc(1) != 0:
                raise SystemExit('máy KHÔNG rảnh (START / gas đang bật) trước %s — dừng' % ten)
            if not dat_cau_hinh(ten, v):
                print('BO QUA %s: cấu hình không vào' % ten, flush=True)
                continue
            if not cho_cong_tac(1, 'giữ BẬT suốt 2 mẻ của %s' % ten):
                print('BO QUA %s: chưa bật công tắc lửa' % ten, flush=True)
                continue
            R5.mot_me(tong, '%s_thuong' % ten, kb, ('ho_so', 'start'))
            T.ghi(955, 2026)
            time.sleep(4)
            R5.mot_me(tong, '%s_auto' % ten, kb, ('auto',))
    finally:
        T.ghi(1, 0)
        T.ghi_M(63, 0)
        T.ghi_M(62, T.BAN_THU)
        time.sleep(4)
        print('Sau bài: $M62 = %s, $M63 = %s (board chốt lại khi công tắc lửa TẮT)' % (T.M(62), T.M(63)), flush=True)
    print('XONG rang_5_cau_hinh', flush=True)


BU = [  # 14/10 chạy bù (sáng: C1 bỏ qua vì công tắc lửa tắt, C6 AUTO hỏng vì thẻ SD 120): (cấu hình, các mẻ)
    (THU_TU[1], ('auto',)),
    (THU_TU[0], ('thuong', 'auto')),
]


def chay_bu(tong):
    os.makedirs(tong, exist_ok=True)
    R5.VIDEO = 'F:/Kho-anh/10_Video/HMI-v28-panel/' + time.strftime('%y%m%d')
    kb = R5.HO_SO[0]
    try:
        for (ten, v), me in BU:
            if T.doc(0) != 0 or T.doc(1) != 0:
                raise SystemExit('máy KHÔNG rảnh (START / gas đang bật) trước %s — dừng' % ten)
            if not dat_cau_hinh(ten, v):
                print('BO QUA %s: cấu hình không vào' % ten, flush=True)
                continue
            if not cho_cong_tac(1, 'giữ BẬT suốt các mẻ của %s' % ten):
                print('BO QUA %s: chưa bật công tắc lửa' % ten, flush=True)
                continue
            for m in me:
                T.ghi(955, 2026)
                time.sleep(4)
                R5.mot_me(tong, '%s_%s' % (ten, m), kb, ('ho_so', 'start') if m == 'thuong' else ('auto',))
    finally:
        T.ghi(1, 0)
        T.ghi_M(63, 0)
        T.ghi_M(62, T.BAN_THU)
        time.sleep(4)
        print('Sau bài: $M62 = %s, $M63 = %s (board chốt lại khi công tắc lửa TẮT)' % (T.M(62), T.M(63)), flush=True)
    print('XONG rang bu', flush=True)


if __name__ == '__main__':
    main()
