# -*- coding: utf-8 -*-
"""CHẠY CẢ BỘ BÀI THỬ MÔ PHỎNG trên một bản biên dịch (12/10/2026 — trước đó nằm trong thư mục tạm của phiên, phiên sau mất).

    python chay_bai_thu.py <thư mục bản biên dịch> <thư mục ảnh / kết quả> [tên bài …]

- Chạy tuần tự (HAI bộ thử HMIApp chạy chồng = lỗi giả), gom số mục DAT / LOI của từng bài.
- Bài có LOI thì TỰ CHẠY LẠI MỘT LẦN: đo 12/10 trên LO66..LO68, bài `thu_phong_emu` (N4 / N6) và `thu_tai_khoan_emu` (T13) lỗi
  lẻ tẻ khi máy đang bận việc khác (dựng ZOOM, pytest, quét nhật ký) rồi chạy lại đạt 2/2. Lần hai vẫn lỗi mới tính là LỖI THẬT;
  dòng tổng ghi rõ bài nào phải chạy lại (cột 'lai').
- KHÔNG chạy việc nặng khác trên máy trong lúc này (dựng, biên dịch, trình duyệt ẩn) — nguồn gốc của lỗi lẻ tẻ.
- Kết quả: in '== bài: DAT n · LOI m …', cuối là 'TONG [...]' và 'KET LUAN: DAT / LOI'; mã thoát 1 nếu còn bài lỗi thật.
"""
import os
import subprocess
import sys
import time

AP4 = os.path.dirname(os.path.abspath(__file__))
BO_BAI = ['thu_phong_emu', 'thu_phu_tro_emu', 'thu_ngon_ngu_emu', 'thu_pha_emu', 'thu_giai_thich_emu',
          'thu_khoi_820_emu', 'thu_tai_khoan_emu', 'thu_tho_cham_an_emu', 'soi_ban_dung_emu']        # bài cuối: soi điểm ảnh 5 trạng thái


def chay(bai, build, ra):
    t = time.time()
    out = os.path.join(ra, bai)
    os.makedirs(out, exist_ok=True)
    p = subprocess.run([sys.executable, '-W', 'ignore', os.path.join(AP4, bai + '.py'), build, out], cwd=AP4,
                       env=dict(os.environ, PYTHONIOENCODING='utf-8'), capture_output=True, text=True, encoding='utf-8',
                       errors='replace', timeout=1500)
    dong = (p.stdout + p.stderr).splitlines()
    return {'dat': sum(1 for d in dong if d.startswith('DAT ')), 'loi': [d for d in dong if d.startswith('LOI ')],
            'rc': p.returncode, 's': round(time.time() - t), 'duoi': dong[-8:]}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    build, ra = sys.argv[1], sys.argv[2]
    tong, that = [], 0
    for b in sys.argv[3:] or BO_BAI:
        r, lai = chay(b, build, ra), 0
        if r['loi'] or r['rc']:
            print('-- %s: lần 1 có %d LOI (rc %s) -> chạy lại một lần' % (b, len(r['loi']), r['rc']), flush=True)
            for d in r['loi']:
                print('   (lần 1) ' + d[:300], flush=True)
            r, lai = chay(b, build, ra), 1
        tong.append((b, r['dat'], len(r['loi']), r['rc'], r['s'], lai))
        print('== %s: DAT %d · LOI %d · rc %s · %ds%s' % (b, r['dat'], len(r['loi']), r['rc'], r['s'], ' · ĐÃ CHẠY LẠI' if lai else ''),
              flush=True)
        for d in r['loi']:
            print('   ' + d[:300], flush=True)
        if r['rc'] and not r['loi']:
            print('   ' + '\n   '.join(r['duoi']), flush=True)
        that += bool(r['loi'] or r['rc'])
    print('TONG', tong)
    print('KET LUAN: %s — %d mục đạt, %d bài còn lỗi sau khi chạy lại, %d bài phải chạy lại' % (
        'DAT' if not that else 'LOI', sum(t[1] for t in tong), that, sum(t[5] for t in tong)))
    return 1 if that else 0


if __name__ == '__main__':
    sys.exit(main())
