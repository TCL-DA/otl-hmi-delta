# -*- coding: utf-8 -*-
"""L48 (07/10/2026): đo bản thử T-B11 trên PANEL THẬT sau một mẻ (me_rang_that.py ... tu_nap). Chỉ ĐỌC + chụp VNC + ghi $944.
  1. $509…$515: Lua chạy (515 = 1 có pcall), EM chạy
  2. màn 2 (đồ thị mẻ vừa xong): đếm vạch cam của kênh mốc (cụm cột x liền nhau), đỉnh từng vạch -> °C ước theo trục 0–400
  3. ghi $944 = 1 / 2 / 4 (phóng to / thu nhỏ / về mặc định, sườn lên rồi hạ) -> vùng đồ thị có đổi không
    python kiem_panel_b11.py   -> panel-B11/*.png + ket-qua.json"""
import json, os, socket, struct, sys, time, warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, HERE)
import kiem_panel_g as KP  # noqa: E402

RA = HERE + '/panel-B11'
DO_THI = (11, 89, 715, 505)
Y0, Y400 = 470, 110                     # vạch 0 °C và 400 °C trên màn 2 (đo ảnh HMIApp + panel cùng toạ độ 1024×600)


def ghi(n, v):
    s = socket.create_connection((KP.IP, 502), 3)
    s.send(struct.pack('>HHHBBHH', 1, 0, 6, 1, 6, n, v))
    s.recv(64)
    s.close()


def vach_cam(im):
    px = im.load()
    cot = {}
    for x in range(DO_THI[0] + 40, DO_THI[2]):
        ys = [y for y in range(DO_THI[1], DO_THI[3]) if px[x, y][0] > 200 and 100 < px[x, y][1] < 175 and px[x, y][2] < 70]
        if ys:
            cot[x] = min(ys)
    cum, cu = [], None
    for x in sorted(cot):
        if cu is not None and x - cu <= 3:
            cum[-1].append(x)
        else:
            cum.append([x])
        cu = x
    ra = []
    for c in cum:
        y = min(cot[x] for x in c)
        if Y0 - y > 20:                                   # bỏ đường nằm sát trục 0 (kênh mốc = 0 ngoài lúc có mốc)
            ra.append({'x': c[0], 'rong': c[-1] - c[0] + 1, 'dinh_C': round((Y0 - y) / (Y0 - Y400) * 400, 1)})
    return ra


def main():
    os.makedirs(RA, exist_ok=True)
    kq = {'lua_509_515': KP.doc(509, 7)}
    P = KP.Panel()
    try:
        a = P.chup('b11_2_sau-me')
        kq['vach_moc'] = vach_cam(a)
        for ten, v in (('phong', 1), ('thu', 2), ('ve', 4)):
            ghi(944, v)
            time.sleep(1.5)
            ghi(944, 0)
            time.sleep(2.0)
            b = P.chup('b11_2_%s' % ten)
            kq[ten] = {'vung_khac': KP.khac(a, b, DO_THI), 'vach': vach_cam(b)}
            a = b
    finally:
        P.tat()
    json.dump(kq, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(kq, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
