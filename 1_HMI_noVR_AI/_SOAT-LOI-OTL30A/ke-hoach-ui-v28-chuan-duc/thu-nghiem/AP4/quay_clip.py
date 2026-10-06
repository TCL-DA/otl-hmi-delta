# -*- coding: utf-8 -*-
"""L45 (06/10/2026, chủ máy: "quay clip thử 5 giây màn chính và tự xem lại để check lỗi"): quay màn panel thật qua VNC (chụp liên tục),
ghép MP4 bằng ffmpeg vào kho media F:/Kho-anh/10_Video/HMI-v28-panel/<YYMMDD>/ (media không để trong repo), rồi TỰ SOI:
  · tờ ghép 12 khung (xem bằng mắt)  · bản đồ điểm ĐỔI giữa các khung (nhấp nháy, nhảy số, vẽ lại dở, chữ đè)
  · số khung / giây thật, % điểm ảnh đổi mỗi khung, các vùng đổi -> nhat-ky.json (lưu cạnh clip + bản tóm tắt trong repo)
    python quay_clip.py <ten> [giay=5] [man=2]"""
from panel_mk import MK  # noqa: E402  (L47: mật khẩu VNC từ biến môi trường OTL_PANEL_MK)
import json, os, shutil, subprocess, sys, time, warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')
from vncdotool import api
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TEN = sys.argv[1]
GIAY = float(sys.argv[2]) if len(sys.argv) > 2 else 5
KHO = 'F:/Kho-anh/10_Video/HMI-v28-panel/%s' % time.strftime('%y%m%d')
TAM = KHO + '/_khung_' + TEN
TOM = HERE + '/panel/clip'


def main():
    os.makedirs(TAM, exist_ok=True)
    os.makedirs(TOM, exist_ok=True)
    c = api.connect('169.254.116.153::5900', password=MK)
    try:
        if len(sys.argv) > 3 and sys.argv[3] == '2':
            c.mouseMove(51, 43)
            c.mousePress(1)                                   # nút "Vận hành" / chạm vào vùng không có nút khi đã ở màn 2
            time.sleep(3)
        t0, n = time.time(), 0
        while time.time() - t0 < GIAY:
            c.captureScreen('%s/k%04d.png' % (TAM, n))
            n += 1
        dt = time.time() - t0
    finally:
        c.disconnect()
    fps = n / dt
    mp4 = '%s/%s_%s.mp4' % (KHO, time.strftime('%y%m%d-%H%M'), TEN)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '%.3f' % fps, '-i', TAM + '/k%04d.png', '-c:v', 'libx264',
                    '-pix_fmt', 'yuv420p', mp4], check=True)
    # ---- tự soi
    ks = [Image.open('%s/k%04d.png' % (TAM, i)).convert('RGB') for i in range(n)]
    doi, hop = [], []
    tich = Image.new('L', ks[0].size, 0)
    for a, b in zip(ks, ks[1:]):
        d = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v > 24 else 0)
        bb = d.getbbox()
        doi.append(round(100.0 * sum(d.histogram()[255:]) / (d.size[0] * d.size[1]), 3))
        hop.append(bb)
        tich = ImageChops.lighter(tich, d)
    idx = [round(i * (n - 1) / 11) for i in range(12)]
    to = Image.new('RGB', (1024, 900), 'white')
    for j, i in enumerate(idx):
        to.paste(ks[i].resize((256, 150)), ((j % 4) * 256, (j // 4) * 150))
    nen = ks[-1].convert('L').point(lambda v: v // 3)
    ban_do = Image.merge('RGB', (ImageChops.lighter(nen, tich), nen, nen))
    to.paste(ban_do.resize((512, 300)), (0, 450))
    to.paste(ks[-1].resize((512, 300)), (512, 450))
    to.save('%s/%s_to.png' % (TOM, TEN))
    kq = {'ten': TEN, 'clip': mp4, 'so_khung': n, 'giay': round(dt, 2), 'khung_giay': round(fps, 2),
          'phan_tram_doi_moi_khung': doi, 'vung_doi': [list(b) if b else None for b in hop], 'vung_doi_tong': tich.getbbox()}
    json.dump(kq, open('%s/%s_nhat-ky.json' % (TOM, TEN), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    shutil.copy2('%s/%s_nhat-ky.json' % (TOM, TEN), KHO)
    shutil.rmtree(TAM)
    print(json.dumps({k: kq[k] for k in ('clip', 'so_khung', 'giay', 'khung_giay', 'vung_doi_tong')}, ensure_ascii=False))
    print('% doi moi khung:', doi)


if __name__ == '__main__':
    main()
