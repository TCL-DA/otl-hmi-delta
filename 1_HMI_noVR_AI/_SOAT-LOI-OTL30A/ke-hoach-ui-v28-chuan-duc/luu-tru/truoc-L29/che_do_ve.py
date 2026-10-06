# -*- coding: utf-8 -*-
"""PH-59 (cập nhật 05/10/2026, L24): xếp mỗi ảnh HMIApp vào một trong hai CHẾ ĐỘ VẼ bằng nét ngang 1 px của khung đồ thị
   (điểm x = 600, y = 86..87 trên màn 90; nét đen nằm ở y = 86):
     'S' (sắc)   y86 = 0,  y87 = 255   — nét ngang rơi đúng một hàng
     'X' (lệch)  y86 = 44, y87 = 204   — nét ngang lệch nửa điểm, thành hai hàng xám; nét dọc không đổi
   python che_do_ve.py <ảnh hoặc thư mục>...  -> in chế độ từng ảnh màn 90."""
import glob, os, sys
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')


def che_do(p):
    """p: đường dẫn hoặc ảnh PIL. Trả (chế độ, (giá trị y86, y87))."""
    im = (p if hasattr(p, 'getpixel') else Image.open(p)).convert('L')
    a, b = im.getpixel((600, 86)), im.getpixel((600, 87))
    if a < 20 and b > 235:
        return 'S', (a, b)
    if 30 <= a <= 60 and 190 <= b <= 215:
        return 'X', (a, b)
    return '?', (a, b)


if __name__ == '__main__':
    ds = []
    for x in sys.argv[1:]:
        ds += sorted(glob.glob(os.path.join(x, '*man90*.png'))) if os.path.isdir(x) else [x]
    for p in ds:
        c, v = che_do(p)
        print(c, v, os.path.relpath(p))
