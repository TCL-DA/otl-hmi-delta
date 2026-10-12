# -*- coding: utf-8 -*-
"""KIỂM NHANH BÀN THỬ (12/10/2026) — chạy NGAY SAU KHI gắn panel thật + board thật, trước khi nạp / rang.

    python kiem_ban_thu.py [IP panel = 169.254.116.153]

CHỈ ĐỌC: không ghi ô nào lên panel, không chạm màn, KHÔNG mở COM3 (mở COM3 lúc board đang chạy -> board lỡ nhịp Modbus BT / ET
-> tự cắt gas, mã 403). In một bảng: panel có nối không, đang chạy bản HMI nào (khối $600 cũ / $820 mới), Lua + thẻ nhớ USB,
ai đang đăng nhập, board báo mã gì, BT / ET, web 6081, cổng COM của mạch giả lập BT + ET. Cuối cùng in VIỆC TIẾP THEO.
"""
import json
import socket
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
AP4 = 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4'
sys.path.insert(0, AP4)
from thi_nghiem_acc15_vung_tcp import Mb  # noqa: E402

IP = sys.argv[1] if len(sys.argv) > 1 else '169.254.116.153'
NAP = 'F:/Project/113_HMI/1_HMI_noVR_AI/NAP-CAI-NAY_BAN-THU_v28-LO68_1012.dpa'
dong, viec = [], []


def ghi(muc, gia_tri, nhan_xet=''):
    dong.append((muc, str(gia_tri), nhan_xet))


def doc(m, o, n=1):
    r = m.doc(3, o, n)
    return r if isinstance(r, list) else None


# ---- panel qua Modbus TCP 502
try:
    m = Mb(IP)
except OSError as e:
    m = None
    ghi('Panel TCP 502', 'KHÔNG NỐI ĐƯỢC', '%s — kiểm dây mạng, IP máy tính cùng dải 169.254.x.x, panel đã bật' % e)
    viec.append('Nối được panel rồi chạy lại lệnh này.')
if m:
    ghi('Panel TCP 502', 'nối được', IP)
    dau = doc(m, 819)
    moi = bool(dau) and dau[0] == 820
    ghi('Bản HMI (ô đánh dấu $819)', dau[0] if dau else 'không đọc được',
        'bản v28 khối $820 (từ ZOOM51 / LO53)' if moi else 'bản CŨ khối $600 (LO50 trở về trước) hoặc bảng TCP hẹp')
    goc = 820 if moi else 600
    rong = doc(m, 955) is not None
    ghi('Bảng TCP rộng (bản THỬ T-…-LO)', 'có' if rong else 'không', 'bản thử cho lò ảo' if rong else 'bản PHÁT HÀNH hoặc bản cũ — lò ảo không đọc được ô relay')
    lua = doc(m, 506, 10)                                 # $506..$515
    if lua:
        s1 = lua[4]
        time.sleep(2.2)
        s2 = (doc(m, 510) or [s1])[0]
        ghi('Lua', 'SỐNG' if s2 != s1 else 'ĐỨNG', '$515 = %d (%s) · đếm sống $510 %d -> %d' % (
            lua[9], {1: 'có pcall — panel thật', 2: 'không pcall — HMIApp', 0: 'Lua CHƯA chạy'}.get(lua[9], '?'), s1, s2))
        ghi('Thẻ nhớ USB (EM0)', {1: 'ghi được', 2: 'LỖI / chưa cắm USB'}.get(lua[3], lua[3]),
            'mẻ trên thẻ %d · bản ghi %d · sự kiện %d · Lua khởi động %d lần' % (
                lua[2], lua[0] + lua[1] * 65536, lua[7] + lua[8] * 65536, lua[6]))
        if s2 == s1:
            viec.append('Lua đứng: xem màn có hộp "Lua Error" không; nạp lại bản HMI.')
        if lua[3] != 1:
            viec.append('Cắm USB vào panel (mẻ + sự kiện ghi vào đó), chờ 10 s, chạy lại.')
    co = doc(m, 950, 2)
    ng = doc(m, goc + 19)                                 # $619 -> $839: người đang đăng nhập
    if co:
        ghi('Đăng nhập trên panel', 'người %s' % (ng[0] if ng else '?') if co[0] else 'CHƯA (màn khoá)',
            ('chủ xưởng' if co[1] else 'công nhân') if co[0] else 'PIN mặc định chủ xưởng 2026 · công nhân 1111')
    bd = doc(m, 40)                                       # W40041 = $40: mã trạng thái board
    nhiet = doc(m, 60, 2)                                 # W40061 / W40062: BT, ET × 10
    st = doc(m, 0)                                        # W40001: START
    if bd is not None:
        ghi('Board: mã trạng thái (W40041)', bd[0], {0: 'board CHƯA ghi gì — kiểm cáp RS485 panel ↔ board', 403: 'lỗi gas / mất Modbus cảm biến (tự nhả khi đọc lại được)',
                                                     11: 'thẻ SD board không đọc được', 281: 'mất Modbus HMI', 282: 'mất cảm biến BT', 283: 'mất cảm biến ET'}.get(bd[0], ''))
        if bd[0] == 0:
            viec.append('Board chưa nói chuyện với panel: kiểm nguồn board, cáp RS485 (USART1 115200), địa chỉ slave 1.')
    if nhiet:
        ghi('BT / ET board đang đọc', '%.1f / %.1f °C' % (nhiet[0] / 10.0, nhiet[1] / 10.0),
            '0.0 cả hai = chưa có cảm biến / mạch giả lập BT + ET chưa chạy' if not any(nhiet) else '')
    if st is not None:
        ghi('START (W40001)', st[0], 'đang có mẻ' if st[0] else 'máy rảnh')
    if not moi:
        viec.append('Panel đang bản cũ: nạp %s (xem tệp _HUONG-DAN cạnh nó).' % NAP.split('/')[-1])

# ---- web 6081
try:
    w = json.loads(urllib.request.urlopen('http://127.0.0.1:6081/api/song', timeout=4).read().decode('utf-8'))
    ghi('Web 6081', 'chạy', 'nối panel: %s' % ('có' if w.get('ket_noi') else 'CHƯA (web tự dò lại mỗi ~30 s)'))
except Exception as e:  # noqa: BLE001
    ghi('Web 6081', 'KHÔNG CHẠY', '%s — bật: pythonw F:/Project/112_Quanly/noVNC/giu_web_song.pyw' % type(e).__name__)
    viec.append('Bật web 6081 (giu_web_song.pyw).')

# ---- cổng COM (chỉ liệt kê, không mở)
try:
    from serial.tools import list_ports
    cong = [(p.device, p.description) for p in list_ports.comports()]
    ghi('Cổng COM (không mở)', ', '.join(d for d, _m in cong) or 'không có',
        ' · '.join('%s = %s' % c for c in cong if 'CP210' in c[1] or 'CH340' in c[1]) or 'chưa thấy mạch ESP32 giả lập BT + ET (CP2102, thường COM3)')
except ImportError:
    ghi('Cổng COM', 'chưa cài pyserial', '')

# ---- VNC 5900 của panel (chỉ thử mở cổng)
try:
    socket.create_connection((IP, 5900), 2).close()
    ghi('VNC panel 5900', 'mở', 'web 6081 hiện được màn panel; quay clip được')
except OSError:
    ghi('VNC panel 5900', 'đóng / không tới', 'web không hiện được màn panel')

r1 = max(len(d[0]) for d in dong)
r2 = max(len(d[1]) for d in dong)
print('KIỂM NHANH BÀN THỬ — %s' % time.strftime('%d/%m/%Y %H:%M:%S'))
for a, b, c in dong:
    print('  %s  %s  %s' % (a.ljust(r1), b.ljust(r2), c))
print('\nVIỆC TIẾP THEO:')
for i, v in enumerate(viec or ['Bàn thử sẵn sàng. Rang thử: lo_nhiet.py <phiên> (nói trước khi mở COM3) rồi rang_that.py <CÙNG phiên>; '
                               'soát các mục "CẦN SOI TRÊN PANEL THẬT" trong tệp _HUONG-DAN của bản đang chạy.'], 1):
    print('  %d. %s' % (i, v))
