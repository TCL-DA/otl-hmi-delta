# -*- coding: utf-8 -*-
"""FW-01 — thu tren BOARD AO (firmware that chay tren PC) + HMIApp that.
   python fw01_thu_board_ao.py <exe board ao> <nhan> <kich ban: AC | B> [build HMI]
   Kich ban AC: lam nong -> (C) mat lua giua chung -> ma 49 ; (A) BT tang vot -> ma 50 + 413 (cat lua)
   Kich ban B : rang thuong, lua khong len -> het gio cho lua -> ma 410 + 414
   Ghi day ma W40041 (STT) ma HMI nhan duoc. Bo nho $M rieng '_fw01_thu', xoa khi xong."""
import os, sys, time, json, shutil, ctypes
import ctypes.wintypes as wt

sys.stdout.reconfigure(encoding='utf-8')
EXE, NHAN, KB = sys.argv[1], sys.argv[2], sys.argv[3]
BUILD = sys.argv[4] if len(sys.argv) > 4 else r'F:\Project\112_Quanly\mcp-dpa\emu\builds\OTL-30A-AI-1002-v27'
HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HS, 'fw-01', 'board-ao', '%s_%s' % (NHAN, KB))
os.makedirs(OUT, exist_ok=True)
os.environ['OTL_FW_EXE'] = EXE
sys.path.insert(0, r'F:\Project\112_Quanly\mcp-dpa')
sys.path.insert(0, r'F:\Project\112_Quanly\mcp-dpa\emu')
import run_system                      # noqa: E402
import otl_emu as E                    # noqa: E402
from otl_emu import LinkClient         # noqa: E402

STATE = '_fw01_thu'
T0 = time.time()
seq = []          # (giay, ma)
ghi = []          # dong su kien
CHUP = set()      # ma can chup man hinh khi vua toi


def log(s):
    d = '%6.1f  %s' % (time.time() - T0, s)
    ghi.append(d)
    print(d, flush=True)


def fw_cmd(cmd):
    k32 = ctypes.WinDLL('kernel32', use_last_error=True)
    k32.CreateFileW.restype = wt.HANDLE
    h = k32.CreateFileW(r'\\.\pipe\otl_fw_sim', 0xC0000000, 0, None, 3, 0, None)
    if not h or h == wt.HANDLE(-1).value:
        raise RuntimeError('board ao chua chay')
    mode = wt.DWORD(2)
    k32.SetNamedPipeHandleState(h, ctypes.byref(mode), None, None)
    n = wt.DWORD()
    b = cmd.encode()
    k32.WriteFile(h, b, len(b), ctypes.byref(n), None)
    buf = ctypes.create_string_buffer(4096)
    k32.ReadFile(h, buf, 4096, ctypes.byref(n), None)
    k32.CloseHandle(h)
    return json.loads(buf.raw[:n.value].decode('utf-8', 'replace'))


s = run_system.System(BUILD, shots=OUT)
s.start(m_profile=True, state=STATE, fresh_state=True)
lc = LinkClient().open()
last = [None]


def poll(giay, dung_khi=None):
    """doc W40041 moi 0,1 s; tra ve True neu gap ma trong dung_khi"""
    t1 = time.time() + giay
    while time.time() < t1:
        try:
            v = lc.read_words(40041, 1)[0]
        except Exception as e:      # noqa: BLE001
            log('loi doc link: %r' % e)
            time.sleep(0.5)
            continue
        if v != last[0]:
            last[0] = v
            seq.append((round(time.time() - T0, 1), v))
            log('STT = %d' % v)
            if v in CHUP:
                time.sleep(2.0)            # HMI can >= 1,2 s moi ghi nhan; FW-01 giu ma nghiem trong 3 s
                s.shot('man1_ma-%d.png' % v)
                log('da chup man 1 luc ma %d' % v)
            if dung_khi and v in dung_khi:
                return True
        time.sleep(0.1)
    return False


def tt():
    st = fw_cmd('status')
    return st


try:
    poll(14)
    st = tt()
    log('board ao: ' + json.dumps({k: st[k] for k in list(st)[:12]}))
    if KB == 'AC':
        log('>>> bam LAM NONG (W40040 = 1)')
        lc.write_words(40040, [1])
        ok = poll(300, dung_khi={27, 28})
        log('toi giai doan dot: %s' % ok)
        poll(8)
        # --- C: mat lua giua chung
        log('>>> C: gia lap MAT LUA (flame_fault = 1)')
        fw_cmd('set flame_fault 1')
        got49 = poll(20, dung_khi={49})
        log('ma 49 (mat lua giua chung) len HMI: %s' % got49)
        fw_cmd('set flame_fault 0')
        log('>>> tra lua lai (flame_fault = 0); cho dot lai')
        poll(150, dung_khi={27, 28})
        poll(6)
        # --- A: BT tang vot
        bt0 = float(tt()['bt'])
        log('>>> A: BT tang vot tu %.1f C, +12 C moi 0,5 s' % bt0)
        for i in range(1, 15):
            fw_cmd('set bt %.1f' % (bt0 + 12 * i))
            poll(0.5)
        poll(30)
        st = tt()
        log('sau cat lua: ' + json.dumps({k: st[k] for k in list(st)[:12]}))
        lc.write_words(40040, [0])
        poll(4)
    elif KB == 'B':
        # $M23 (nhiet nap) firmware doc theo thang x10: bo gia dinh cua may ao ghi 200 (= 20,0 C)
        # -> dieu kien bat gas khong bao gio dat. Dat 2000 (= 200,0 C) cho dung thang.
        from otl_emu import TcpMaster
        tm = TcpMaster()
        tm.write_M(23, 2000)
        log('$M23 doc lai = %s' % tm.read_M(23, 1))
        tm.close()
        poll(3)
        fw_cmd('set flame_fault 1')
        log('>>> B: gia lap lua KHONG LEN (flame_fault = 1), bam START rang thuong (W40001 = 1)')
        lc.write_words(40001, [1])
        poll(45)
        lc.write_words(40050, [1])         # ve man 1 (dong trang thai = phan tu canh bao 11.1)
        log('doi sang man 1 (W40050 = 1)')
        CHUP.update({410, 414})
        poll(65)
        log('W40001 (START) cuoi = %s ; W40002 (gas) = %s' % (lc.read_words(40001, 1)[0], lc.read_words(40002, 1)[0]))
    elif KB == 'N':
        # hoi quy: khoi dong rang binh thuong (lua len) + doc chieu khoa B1..B8 luc nghi va luc dang rang
        from otl_emu import TcpMaster
        tm = TcpMaster()
        tm.write_M(23, 2000)
        tm.close()
        poll(3)
        log('B1..B8 luc NGHI = %s' % lc.read_bits(1, 8))
        log('>>> N: bam START rang thuong (W40001 = 1), lua binh thuong')
        lc.write_words(40001, [1])
        poll(8)
        log('B1..B8 luc DANG RANG = %s' % lc.read_bits(1, 8))
        poll(60)
        st = tt()
        log('board ao: gas %.0f %%, lua %s, BT %.1f' % (st['gas_pct'], st['flame'], st['bt']))
        log('W40001 (START) = %s ; W40002 (gas) = %s ; W40015 (nguon gas) = %s' % (
            lc.read_words(40001, 1)[0], lc.read_words(40002, 1)[0], lc.read_words(40015, 1)[0]))
        log('>>> bam STOP (W40001 = 0)')
        lc.write_words(40001, [0])
        poll(6)
        log('B1..B8 sau STOP = %s ; W40002 (gas) = %s' % (lc.read_bits(1, 8), lc.read_words(40002, 1)[0]))
    s.shot('cuoi.png')
finally:
    try:
        ds = sorted(set(v for _, v in seq))
        log('DAY MA: ' + ' '.join(str(v) for _, v in seq))
        log('MA DA THAY: ' + ' '.join(str(v) for v in ds))
        open(os.path.join(OUT, 'ket-qua.json'), 'w', encoding='utf-8').write(json.dumps({'exe': EXE, 'nhan': NHAN, 'kich_ban': KB, 'day_ma': seq, 'nhat_ky': ghi}, ensure_ascii=False, indent=1))
    finally:
        try:
            lc.close()
        except Exception:      # noqa: BLE001
            pass
        s.stop()
        p = os.path.join(E.STATE_DIR, STATE)
        if os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
