# -*- coding: utf-8 -*-
"""07/10/2026 tối (L49, chủ máy: "các biến $M ko tự lưu lại, nhập vô xong tắt mô phỏng đi bật lại nó ko tự nhớ").
MÁY ẢO để dùng tay / thử web: HMIApp chạy bản .dpa (mặc định AP4I) + (tuỳ chọn) board ảo chạy firmware, GIỮ $M như panel thật:
  · khoá máy cố định KHOA (emu\\state\\<KHOA>\\MM.db) — không fresh_state, không xoá khi tắt (khác chay_T.bat của bài test,
    bài test cố ý bật panel mới tinh và xoá $M khi tắt)
  · lần bật đầu (chưa có $M đã nhớ): nạp bộ $M giả định m_profile_30kg.json; các lần sau: khôi phục số đã nhập
  · cất $M mỗi CAT_S giây + khi tắt -> lỡ đóng cửa sổ HMIApp / tắt ngang vẫn còn (lần bật sau còn cứu MM.db trong work)
    python may_ao_web.py [ban.dpa] [--firmware] [--khoa TEN]     # Ctrl+C hoặc đóng cửa sổ HMIApp để tắt"""
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
os.chdir('F:/Project/112_Quanly/mcp-dpa')
import t_emu as M  # noqa: E402
import t_exact  # noqa: E402

KHOA = 'OTL30A-may-ao'
CAT_S = 30


def main():
    ban = next((a for a in sys.argv[1:] if a.endswith('.dpa')), None)
    if not ban:
        import ui_g4b as G4B
        ban = G4B.out_cua('I')
    khoa = sys.argv[sys.argv.index('--khoa') + 1] if '--khoa' in sys.argv else KHOA
    b = t_exact.dpa_build(ban)
    if not b.get('build'):
        raise SystemExit('dịch lỗi %s' % b)
    r = M.emu_start(build=b['build'], firmware='--firmware' in sys.argv, m_profile='auto', fresh_state=False, state=khoa)
    print('máy ảo %s — %s, $M: %s' % (khoa, os.path.basename(ban), r['M_da_nho']), flush=True)
    e = M._S['emu']
    try:
        while e.alive():
            time.sleep(CAT_S)
            if e.alive():
                print(time.strftime('%H:%M:%S'), 'cất $M', e.save_state().get('so_o_M'), 'ô', flush=True)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            M.emu_stop()                 # emu_stop cất $M lần cuối
        finally:
            print('đã tắt máy ảo, $M giữ ở emu\\state\\%s' % khoa, flush=True)


if __name__ == '__main__':
    main()
