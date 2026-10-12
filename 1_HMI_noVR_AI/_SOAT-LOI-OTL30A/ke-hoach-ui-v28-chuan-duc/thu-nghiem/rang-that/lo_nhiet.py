# -*- coding: utf-8 -*-
"""09/10/2026 — chủ máy ở xưởng: "test giống tối hqua, mà trên HMI và board thực tế".
LÒ ẢO cho bàn thử board + panel THẬT: firmware thật trên board, panel thật; PC thay phần lò. Mỗi giây:
  đọc panel qua Modbus TCP 502 khối $600..$627 (board chép sang: $605 gió ×10, $607 lệnh gas ×10, $614 mã mốc, $626 mã trạng thái)
  -> bước mô hình nhiệt ĐÚNG plant_step() của tools/fw_sim/sim_core.cpp (bếp PREMIX, khớp 08/10 23:4x, hệ số chép nguyên)
  -> đặt BT của bộ giả lập BT (COM3, BT Serial Tester trong OTL Toolbox, API 127.0.0.1:8777) = đầu dò mô hình.
Không đọc được relay gas / tín hiệu lửa thật (bàn thử không có bếp) -> suy relay từ mã trạng thái W40041; có lửa sau 40 s relay bật.
Nạp hạt khi mã mốc 1 (Charge) hoặc trạng thái 86/57; xả khi mã mốc 5 hoặc trạng thái 85/88/61/62.
    python lo_nhiet.py <thư mục phiên> [bt_đầu]      # chạy tới khi có file <phiên>/DUNG
Ghi <phiên>/lo.csv mỗi giây và <phiên>/lo.json (trạng thái mới nhất cho kịch bản thợ)."""
import csv
import json
import os
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/100_OTL_06ALS - CMS - Cacao/tools')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/AP4')
from serial_terminal_auth import load_or_create_token  # noqa: E402
from thi_nghiem_acc15_vung_tcp import Mb  # noqa: E402

IP = '169.254.116.153'
AMB = 30.0
QMAX, PMIN, NEXP = 2.029248, 0.230391, 1.604767
B, BE, C, D, E = 0.001414, 0.005626, 0.012668, 0.012869, 0.006247
K1, K2, TAU, W, TAU_E = 0.000762, 0.00355, 33.79, 0.95, 10.0
IGN_DELAY = 40.0
# 09/10 chủ máy: "thực tế gas 100 % thì tầm 2 phút là nhiệt đạt khoảng 220 °C" (lồng rỗng). Hệ số trên khớp mẻ CÓ hạt; lồng rỗng
# nhân công suất bếp F_RONG (khop_long_rong.py: nguội 30 °C, gas 100, gió 20 -> BT 220 ở giây 120). Có hạt giữ nguyên.
F_RONG = float(os.environ.get('OTL_LO_F_RONG', '1.0'))
RELAY_BAT = {23, 24, 26, 27, 28, 29, 35, 36, 37, 38, 39, 40, 43, 47, 49, 54, 55, 56, 57, 58, 59, 60, 66, 67}
RELAY_TAT = {1, 3, 21, 22, 25, 30, 31, 32, 33, 34, 44, 45, 46, 51, 52, 53, 61, 62, 63}
TOK = load_or_create_token()
CO_ET = os.environ.get('OTL_LO_ET', '1') == '1'     # 1 = bộ giả lập mới (BT + ET qua COM3), 0 = chỉ BT qua Toolbox API 8777


_gui = {'bt': None}


def _api(duong, than=None):
    rq = urllib.request.Request('http://127.0.0.1:8777' + duong, data=None if than is None else json.dumps(than).encode(),
                                headers={'Authorization': 'Bearer ' + TOK, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(rq, timeout=5).read())


def dat_bt(bt):
    """Bộ giả lập từ chối bước > 50 °C: đi từng bước ≤ 45 °C mỗi giây (chỉ xảy ra lúc mới bật lò ảo)."""
    if _gui['bt'] is None:
        _gui['bt'] = _api('/api/v1/status').get('bt_thiet_bi') or bt
    muc = max(_gui['bt'] - 45.0, min(_gui['bt'] + 45.0, bt))
    r = _api('/api/v1/set', {'bt': round(muc, 1)})
    _gui['bt'] = muc
    return r


_com = {'s': None}


def dat_bt_et(bt, et):
    """09/10: firmware giả lập mới (48_RS485_RTU_BT_SIMU, slave 1 BT + slave 2 ET) nhận lệnh tuyệt đối 'B<×10>\\n' 'E<×10>\\n'.
    Mở COM3 thẳng (Toolbox phải ĐÓNG cổng); DTR/RTS tắt TRƯỚC khi mở — RTS kéo EN làm ESP32 khởi động lại."""
    import serial
    if _com['s'] is None:
        s = serial.Serial()
        s.port, s.baudrate, s.timeout = 'COM3', 9600, 0
        s.dtr = s.rts = False
        s.open()
        _com['s'] = s
    s = _com['s']
    s.write(('B%d\nE%d\n' % (round(bt * 10), round(et * 10))).encode())
    s.read(512)


class Lo:
    def __init__(self, bt0):
        self.et = self.wall = self.probe = bt0
        self.bean = AMB
        self.loaded = False
        self.relay = False
        self.flame = False
        self.ign_t = 0.0
        self.stt_ben = 0

    def buoc(self, dt, gas_lenh, gio, stt, moc, relay=None):
        if relay is not None:                     # bản thử T-R0-1009-LO: $650 = W40002 relay gas thật của board
            self.relay = bool(relay)
        elif stt in RELAY_BAT:
            self.relay, self.stt_ben = True, stt
        elif stt in RELAY_TAT:
            self.relay, self.stt_ben = False, stt
        if self.relay:
            if not self.flame:
                self.ign_t += dt
                if self.ign_t >= IGN_DELAY:
                    self.flame = True
        else:
            self.flame, self.ign_t = False, 0.0
        if not self.loaded and (moc == 1 or stt in (86, 57)):
            self.loaded, self.bean = True, AMB
        elif self.loaded and (moc == 5 or stt in (85, 88, 61, 62)):
            self.loaded = False
        airf = 0.25 + 0.75 * gio / 100.0
        u = min(1.0, max(0.0, gas_lenh / 100.0))
        q = QMAX * (PMIN + (1.0 - PMIN) * u ** NEXP) if self.flame else 0.0
        if not self.loaded:
            q *= F_RONG
        q_loss = (self.et - AMB) * (B if self.loaded else BE) * airf
        q_beans = (self.et - self.bean) * C if self.loaded else 0.0
        q_wall = (self.et - self.wall) * D
        self.et += dt * (q - q_loss - q_beans - q_wall)
        self.wall += dt * (self.et - self.wall) * E
        if self.loaded:
            self.bean += dt * ((self.et - self.bean) * K1 + (self.wall - self.bean) * K2)
            self.probe += dt * (self.bean - self.probe) / TAU
        else:
            self.bean = AMB
            self.probe += dt * ((W * self.et + (1.0 - W) * self.wall) - self.probe) / TAU_E
        self.et = max(AMB, self.et)


def main():
    phien = sys.argv[1]
    os.makedirs(phien, exist_ok=True)
    lo = Lo(float(sys.argv[2]) if len(sys.argv) > 2 else AMB)
    if len(sys.argv) > 4:                       # chạy tiếp lò đang dở: python lo_nhiet.py <phiên> <bt> <et> <vách> [lửa 0/1]
        lo.et, lo.wall = float(sys.argv[3]), float(sys.argv[4])
        if len(sys.argv) > 5 and sys.argv[5] == '1':
            lo.relay = lo.flame = True
    f = open(phien + '/lo.csv', 'a', newline='', encoding='utf-8')
    cot = ['gio_may', 't', 'bt', 'et_mo_hinh', 'vach', 'hat', 'lua', 'relay', 'co_hat', 'gas_lenh', 'gio', 'stt', 'moc', 'trend',
           'bt_board', 'et_board', 'w_gas', 'w_start', 'w_lam_nong', 'loi']
    w = csv.DictWriter(f, cot)
    if f.tell() == 0:
        w.writeheader()
    t0 = t_cu = time.time()
    mb = None
    while not os.path.exists(phien + '/DUNG'):
        loi = ''
        try:
            mb = mb or Mb(IP)
            v = mb.doc(3, mb.o(600), 28)            # Z40: mb.o() tự chọn khối $600 (bản HMI cũ) hay $820 (từ ZOOM51) theo ô $819
            o3 = mb.doc(3, mb.o(650), 3)           # $650 relay gas · $651 START · $652 làm nóng (bản thử LO; bản mới $870..$872)
        except Exception as ex:  # noqa: BLE001
            mb, v, o3, loi = None, None, None, 'doc: %s' % ex
        if not (isinstance(o3, list) and len(o3) == 3):
            o3 = [None, None, None]
        now = time.time()
        dt, t_cu = now - t_cu, now
        if isinstance(v, list) and len(v) == 28:
            gas, gio, moc, stt = v[7] / 10.0, v[5] / 10.0, v[14], v[26]
            lo.buoc(dt, gas, gio, stt, moc, o3[0])
            try:
                if CO_ET:
                    dat_bt_et(min(299.0, lo.probe), min(599.0, lo.et))
                else:
                    dat_bt(min(299.0, lo.probe))
            except Exception as ex:  # noqa: BLE001
                _com['s'] = None
                loi += ' dat_bt: %s' % ex
            r = {'gio_may': time.strftime('%H:%M:%S'), 't': round(now - t0, 1), 'bt': round(lo.probe, 2), 'et_mo_hinh': round(lo.et, 1),
                 'vach': round(lo.wall, 1), 'hat': round(lo.bean, 1), 'lua': int(lo.flame), 'relay': int(lo.relay),
                 'co_hat': int(lo.loaded), 'gas_lenh': gas, 'gio': gio, 'stt': stt, 'moc': moc, 'trend': v[15], 'bt_board': v[1] / 10.0,
                 'et_board': v[2] / 10.0, 'w_gas': o3[0], 'w_start': o3[1], 'w_lam_nong': o3[2], 'loi': loi}
        else:
            r = {'gio_may': time.strftime('%H:%M:%S'), 't': round(now - t0, 1), 'bt': round(lo.probe, 2), 'loi': loi or 'doc: %r' % (v,)}
        w.writerow(r)
        f.flush()
        tmp = phien + '/lo.json.tmp'
        json.dump(r, open(tmp, 'w', encoding='utf-8'))
        os.replace(tmp, phien + '/lo.json')
        time.sleep(max(0.0, 1.0 - (time.time() - now)))


if __name__ == '__main__':
    main()
