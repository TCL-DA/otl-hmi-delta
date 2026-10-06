# -*- coding: utf-8 -*-
"""L45 (06/10/2026, chủ máy: "chạy thử lâu tự động"): lặp toàn bộ chuỗi chuyển màn trên PANEL THẬT qua VNC để bắt lại lỗi Sig 11 (lần
đầu: màn phụ 19 mở trên màn 12, luồng PollingInvisibleVar). Board trên bàn, không tải (chủ máy cho chạm mọi nút).
Phát hiện sập: chữ đỏ nhật ký lỗi ở dải trên cùng + hộp "Error Sig" -> lưu ảnh, ghi vòng / bước / giờ, bấm YES, chờ 20 s, chạy tiếp.
    python soak_panel.py <phút>   -> thu-nghiem/AP4/panel/soak/nhat-ky.txt + ảnh lỗi"""
from panel_mk import MK  # noqa: E402  (L47: mật khẩu VNC từ biến môi trường OTL_PANEL_MK)
import os, sys, time, warnings, json
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')
from vncdotool import api
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
RA = HERE + '/panel/soak'
os.makedirs(RA, exist_ok=True)
NK = RA + '/nhat-ky.txt'
PHUT = float(sys.argv[1]) if len(sys.argv) > 1 else 45
NAV0, NAV1, NAV2 = (51, 557), (151, 557), (251, 557)
VE, SAU, CB_SO, CB_TT, TAB_DT, SO_SANH = (51, 43), (683, 43), (549, 43), (666, 43), (590, 43), (774, 449)
THE0 = (180, 160)                                                # màn 1 thẻ 0: Mở làm nóng lồng
CHUOI = [('Cai dat -> 1', NAV0), ('Lam nong -> 14', THE0), ('Truoc -> 1', SAU), ('Ho so -> 6', NAV1), ('So sanh 6 -> 19', SO_SANH),
         ('cho 19', None), ('Van hanh -> 2', VE), ('Ho so -> 6', NAV1), ('Sau -> 12', SAU), ('So sanh 12 -> 19', SO_SANH), ('cho 19', None),
         ('Canh bao (man nen) -> 23', NAV2), ('Thao tac -> 22', CB_TT), ('So lieu me -> 10', CB_SO), ('Do thi -> 21', TAB_DT),
         ('Truoc -> 9', SAU), ('Van hanh -> 2', VE)]


def ghi(s):
    line = '%s %s' % (time.strftime('%H:%M:%S'), s)
    print(line, flush=True)
    open(NK, 'a', encoding='utf-8').write(line + '\n')


def sap(p):
    """Màn sập của runtime Delta: nhật ký lỗi chữ ĐỎ THUẦN (255, 0, 0) trên nền trắng ở dải trên cùng (đo trên ảnh lỗi thật
    panel/lan1/20_loi_sig11.png: 1010 điểm; màn bình thường: 0)."""
    im = Image.open(p).convert('RGB')
    do = sum(1 for x in range(0, im.size[0], 2) for y in range(0, 80, 2) if im.getpixel((x, y)) == (255, 0, 0))
    return do > 300


def main():
    ghi('BAT DAU soak %.0f phut' % PHUT)
    t0, vong, n_sap = time.time(), 0, 0
    c = api.connect('169.254.116.153::5900', password=MK)
    try:
        while time.time() - t0 < PHUT * 60:
            vong += 1
            for buoc, xy in CHUOI:
                if xy:
                    c.mouseMove(*xy)
                    c.mousePress(1)
                time.sleep(4 if xy else 6)
                p = RA + '/_cuoi.png'
                c.captureScreen(p)
                if sap(p):
                    n_sap += 1
                    q = RA + '/sap_%02d_vong%d.png' % (n_sap, vong)
                    os.replace(p, q)
                    ghi('SAP lan %d — vong %d sau buoc "%s" -> %s' % (n_sap, vong, buoc, os.path.basename(q)))
                    c.mouseMove(448, 368)
                    c.mousePress(1)                              # YES: chạy lại HMI
                    time.sleep(20)
                    break
            if vong % 5 == 0:
                ghi('vong %d xong, %d lan sap' % (vong, n_sap))
    except Exception as e:
        ghi('LOI ket noi: %r' % (e,))
    finally:
        try:
            c.disconnect()
        except Exception:
            pass
    ghi('KET THUC: %d vong, %d lan sap, %.0f phut' % (vong, n_sap, (time.time() - t0) / 60))
    json.dump({'vong': vong, 'sap': n_sap}, open(RA + '/ket-qua.json', 'w'))


if __name__ == '__main__':
    main()
