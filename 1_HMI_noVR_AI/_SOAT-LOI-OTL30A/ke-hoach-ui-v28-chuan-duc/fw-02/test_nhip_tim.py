# -*- coding: utf-8 -*-
"""FW-02 mục 2 — nhịp tim W40059 (08/10/2026). HMIApp chạy HMI AP4I + board ảo firmware bản FW-02.
  1. W40059 tăng ~1 lần/giây trong 6 s (máy RẢNH — trước FW-02 không có cách nào biết board còn sống lúc rảnh)
  2. ca phá: tắt board ảo -> W40059 đứng yên
  3. ca phá: board ảo bản CHƯA có FW-02 -> W40059 luôn 0
    python test_nhip_tim.py <otl_fw_sim_fw02.exe> <otl_fw_sim.exe cũ>"""
import os
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa/emu')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
os.chdir('F:/Project/112_Quanly/mcp-dpa')
BAN = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1007-v28-AP4I.dpa'
KQ = []


def kiem(t, d, them=''):
    KQ.append(bool(d))
    print('DAT' if d else 'LOI', t, them, flush=True)


def chay(exe):
    import importlib
    os.environ['OTL_FW_EXE'] = exe
    import run_system
    importlib.reload(run_system)                      # FW_EXE đọc lúc import
    import t_emu as M
    import t_exact
    b = t_exact.dpa_build(BAN)
    M.emu_start(build=b['build'], firmware=True, fresh_state=True)
    return M


def doc(M):
    try:
        return M.emu_read('W40059')['values'][0]
    except Exception as e:  # noqa: BLE001
        return 'loi %s' % e


def mau(M, n=7, cach=1.0):
    ds = []
    for _ in range(n):
        ds.append(doc(M))
        time.sleep(cach)
    return ds


def main():
    moi, cu = sys.argv[1], sys.argv[2]
    M = chay(moi)
    try:
        time.sleep(8)                                 # board khởi động (kiểm thiết bị, bíp sẵn sàng)
        ds = mau(M)
        so = [x for x in ds if isinstance(x, int)]
        buoc = [b - a for a, b in zip(so, so[1:])]
        kiem('FW-02: W40059 tăng đều ~1/giây lúc máy rảnh', len(so) == 7 and so[-1] > so[0] and all(0 <= d <= 2 for d in buoc)
             and 4 <= so[-1] - so[0] <= 8, ds)
        subprocess.run(['taskkill', '/F', '/IM', os.path.basename(moi)], capture_output=True)
        time.sleep(2)
        ds2 = mau(M, 5)
        so2 = [x for x in ds2 if isinstance(x, int)]
        kiem('ca phá: tắt board -> W40059 đứng yên', len(set(so2)) <= 1, ds2)
    finally:
        M.emu_stop()
    M = chay(cu)
    try:
        time.sleep(8)
        ds3 = mau(M, 5)
        kiem('ca phá: board CHƯA có FW-02 -> W40059 luôn 0', all(x == 0 for x in ds3), ds3)
    finally:
        M.emu_stop()
    print('KET QUA %d/%d' % (sum(KQ), len(KQ)))


if __name__ == '__main__':
    main()
