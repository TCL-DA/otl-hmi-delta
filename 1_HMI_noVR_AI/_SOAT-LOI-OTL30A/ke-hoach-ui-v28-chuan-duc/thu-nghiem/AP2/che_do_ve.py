# -*- coding: utf-8 -*-
"""PH-59 (cập nhật 05/10/2026, L24; L29: dò vạch chia trục thay cho viền đồ thị): xếp mỗi ảnh HMIApp vào một trong hai CHẾ ĐỘ VẼ
   bằng một nét ngang 1 px do runtime vẽ (trước L29: viền đồ thị ở x = 600, y = 86..87):
     'S' (sắc)   y86 = 0,  y87 = 255   — nét ngang rơi đúng một hàng
     'X' (lệch)  y86 = 44, y87 = 204   — nét ngang lệch nửa điểm, thành hai hàng xám; nét dọc không đổi
   python che_do_ve.py <ảnh hoặc thư mục>...  -> in chế độ từng ảnh màn 90."""
import glob, os, sys
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')


COT_VACH, Y_DO = 51, range(95, 116)


def che_do(p):
    """p: đường dẫn hoặc ảnh PIL. Trả (chế độ, (giá trị hàng 1, hàng 2)).
    L29 (ĐNTĐ-37): đồ thị lùi 3 px và viền đồ thị lấy màu thẻ -> nét (600, 86) không còn. Dò VẠCH CHIA TRỤC TRÊN CÙNG của đồ thị
    (nét ngang 1 px do runtime vẽ, ScaleColor đen) ở cột x = 51, y 95…115: bố cục cũ y = 101 (x 46…57), bố cục L29 y = 104
    (x 49…55). Dấu hiệu như cũ: S = một hàng đen (< 20, hàng dưới > 235); X = hai hàng xám (30…60, rồi 190…215)."""
    im = (p if hasattr(p, 'getpixel') else Image.open(p)).convert('L')
    for y in Y_DO:
        a, b = im.getpixel((COT_VACH, y)), im.getpixel((COT_VACH, y + 1))
        if a > 235:
            continue
        if a < 20 and b > 235:
            return 'S', (a, b)
        if 30 <= a <= 60 and 190 <= b <= 215:
            return 'X', (a, b)
        return '?', (a, b)
    return '?', (255, 255)


if __name__ == '__main__':
    ds = []
    for x in sys.argv[1:]:
        ds += sorted(glob.glob(os.path.join(x, '*man90*.png'))) if os.path.isdir(x) else [x]
    for p in ds:
        c, v = che_do(p)
        print(c, v, os.path.relpath(p))
