# -*- coding: utf-8 -*-
"""AP3 — điều kiện của mục SRC-01 (xoá nút nguồn gas 2:152 ghi W40015): xác minh trên BOARD ẢO (firmware thật chạy trên PC) +
   HMIApp bản v26 rằng giá trị HMI ghi vào W40015 bị firmware ghi lại — tức nút đó không điều khiển được nguồn gas.
   Đo ở hai lúc: máy rảnh và đang có mẻ (trước nạp). Mỗi lần ghi: lấy mẫu W40015 mỗi 0,1 s trong 4 s.
   Ra SRC-01_W40015.json (tệp bằng chứng bộ gác đọc). Bộ nhớ $M riêng '_ap3_src01', xoá khi xong.
   python src01_w40015.py"""
import ctypes, hashlib, json, os, sys, time
import ctypes.wintypes as wt
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
EXE = r'F:\Project\100_OTL_06ALS - CMS - Cacao\tools\fw_sim\out\otl_fw_sim_fw01.exe'
BUILD = r'F:\Project\112_Quanly\mcp-dpa\emu\builds\OTL-30A-AI-1002-v26'
V26 = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v26.dpa'
os.environ['OTL_FW_EXE'] = EXE
sys.path.insert(0, r'F:\Project\112_Quanly\mcp-dpa')
sys.path.insert(0, r'F:\Project\112_Quanly\mcp-dpa\emu')
import run_system                      # noqa: E402
from otl_emu import LinkClient, TcpMaster         # noqa: E402

STATE = '_ap3_src01'
T0 = time.time()
nk = []


def log(s):
    d = '%6.1f  %s' % (time.time() - T0, s)
    nk.append(d)
    print(d, flush=True)


def fw_cmd(cmd):
    k32 = ctypes.WinDLL('kernel32', use_last_error=True)
    k32.CreateFileW.restype = wt.HANDLE
    h = k32.CreateFileW(r'\\.\pipe\otl_fw_sim', 0xC0000000, 0, None, 3, 0, None)
    if not h or h == wt.HANDLE(-1).value:
        raise RuntimeError('board ảo chưa chạy')
    mode = wt.DWORD(2)
    k32.SetNamedPipeHandleState(h, ctypes.byref(mode), None, None)
    n = wt.DWORD()
    b = cmd.encode()
    k32.WriteFile(h, b, len(b), ctypes.byref(n), None)
    buf = ctypes.create_string_buffer(4096)
    k32.ReadFile(h, buf, 4096, ctypes.byref(n), None)
    k32.CloseHandle(h)
    return json.loads(buf.raw[:n.value].decode('utf-8', 'replace'))


def h16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


s = run_system.System(BUILD, shots=os.path.join(HERE, '_src01'))
s.start(m_profile=True, state=STATE, fresh_state=True)
lc = LinkClient().open()
do = []


def thu(ten, ghi):
    truoc = lc.read_words(40015, 1)[0]
    lc.write_words(40015, [ghi])
    mau = []
    t1 = time.time()
    while time.time() - t1 < 4.0:
        mau.append((round(time.time() - t1, 2), lc.read_words(40015, 1)[0]))
        time.sleep(0.1)
    cuoi = mau[-1][1]
    ve = next((t for t, v in mau if v == truoc), None)
    r = {'luc': ten, 'truoc': truoc, 'HMI_ghi': ghi, 'sau_4s': cuoi, 'firmware_ghi_lai_sau_s': ve,
         'day_gia_tri': [v for _t, v in mau][:12], 'dat': cuoi == truoc and ghi != truoc}
    do.append(r)
    log('%s: trước %s, HMI ghi %s -> sau 4 s = %s (về giá trị firmware sau %s s)' % (ten, truoc, ghi, cuoi, ve))


try:
    time.sleep(14)
    log('board ảo: %s' % json.dumps({k: v for k, v in list(fw_cmd('status').items())[:8]}))
    thu('máy rảnh', 1)
    thu('máy rảnh', 2)
    tm = TcpMaster()
    tm.write_M(23, 2000)                    # nhiệt nạp 200,0 °C (thang ×10) để trình tự mẻ chạy được
    tm.close()
    time.sleep(2)
    lc.write_words(40001, [1])
    log('bấm START rang thường (W40001 = 1); chờ firmware cầm gas (W40015 = 2)')
    t1 = time.time()
    while time.time() - t1 < 60 and lc.read_words(40015, 1)[0] != 2:
        time.sleep(0.5)
    log('W40015 = %s sau %.0f s' % (lc.read_words(40015, 1)[0], time.time() - t1))
    thu('đang có mẻ, trước nạp', 0)
    thu('đang có mẻ, trước nạp', 1)
    lc.write_words(40001, [0])
    time.sleep(3)
finally:
    try:
        lc.close()
    except Exception:      # noqa: BLE001
        pass
    s.stop()
    try:
        import t_emu
        t_emu.emu_state(action='reset', state=STATE)
    except Exception as e:      # noqa: BLE001
        log('(không xoá được state: %s)' % e)
dat = len(do) == 4 and all(r['dat'] for r in do)
kq = {'ma': 'SRC-01', 'ket_qua': 'DAT' if dat else 'KHONG DAT', 'nguon_sha256_16': h16(V26),
      'firmware': 'board ảo otl_fw_sim_fw01.exe (%s) — mã nguồn commit ca36125 (FW-01)' % h16(EXE),
      'cach_do': 'HMIApp chạy bản biên dịch v26 + board ảo; ghi W40015 từ phía HMI qua link (như nút 2:152 ghi), đọc lại mỗi 0,1 s trong 4 s; '
                 'đo lúc máy rảnh (firmware giữ 0) và lúc đang có mẻ trước nạp (firmware giữ 2)',
      'so_do': do, 'nhat_ky': nk, 'luc': time.strftime('%Y-%m-%d %H:%M')}
json.dump(kq, open(os.path.join(HERE, 'SRC-01_W40015.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('KET QUA SRC-01:', kq['ket_qua'])
