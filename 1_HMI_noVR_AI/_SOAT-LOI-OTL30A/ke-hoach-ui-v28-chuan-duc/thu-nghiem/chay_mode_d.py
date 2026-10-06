# -*- coding: utf-8 -*-
"""AP0 / T-MODE (d): HMI ban thu T-MODE + BOARD AO (firmware sau FW-01).
   Hoi: o che do tu dong, thao tac Dao (W40004) va Lam nguoi (W40005) co bi firmware ghi de khong?
   Do o 3 thoi diem: ranh (rang thuong) - ranh (tu dong, da nap ho so) - me tu dong dang chay (sau nap).
   python chay_mode_d.py"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
os.environ['OTL_FW_EXE'] = 'F:/Project/100_OTL_06ALS - CMS - Cacao/tools/fw_sim/out/otl_fw_sim_fw01.exe'
sys.argv = ['chay_mode_d']
import chay_T as C
M = C.M

d = C.thu_muc('MODE')
kq = {'firmware': os.environ['OTL_FW_EXE'], 'buoc': []}
START = (969, 42)


def tt():
    st = M.fw_cmd('status')
    return {'W40001': C.doc('W40001')[0], 'W40002': C.doc('W40002')[0], 'W40003': C.doc('W40003')[0], 'W40004': C.doc('W40004')[0],
            'W40005': C.doc('W40005')[0], 'W40007': C.doc('W40007')[0], 'W40015': C.doc('W40015')[0], 'W40023': C.doc('W40023')[0],
            'W40082': C.doc('W40082')[0], 'W40119': C.doc('W40119')[0], 'B2': C.doc('B2')[0], 'B3': C.doc('B3')[0], 'B12': C.doc('B12')[0],
            'bt': st.get('bt'), 'gas': st.get('gas_pct'), 'lua': st.get('flame'), 'hat': st.get('beans_kg')}


def ghi_buoc(ten, **them):
    r = dict(tt(), buoc=ten, **them)
    kq['buoc'].append(r)
    print('%-34s %s' % (ten, json.dumps({k: v for k, v in r.items() if k != 'buoc'}, ensure_ascii=False)))
    return r


def thu_dao_lam_nguoi(ten, giay=8):
    C.ghi('W40004', 1)
    C.ghi('W40005', 1)
    day = []
    for _ in range(giay):
        time.sleep(1.0)
        day.append((C.doc('W40004')[0], C.doc('W40005')[0]))
    giu = all(a == 1 and b == 1 for a, b in day)
    ghi_buoc(ten, dao_lam_nguoi_theo_giay=day, firmware_giu_nguyen=giu)
    C.ghi('W40004', 0)
    C.ghi('W40005', 0)
    time.sleep(1.5)
    return giu


C.bat('OTL30A-T-MODE', firmware=True, m_profile=True)
try:
    time.sleep(8)
    C.man(2)
    ghi_buoc('khoi dong xong')
    thu_dao_lam_nguoi('1. ranh, rang thuong')
    # nap ho so 1 nhu tho bat cong tac o man ho so (firmware chi doc the khi HMI dung o man 6/12/13)
    C.man(6)
    C.ghi('W40201', 1)
    C.ghi('W40016', 1)
    t0 = time.time()
    while time.time() - t0 < 40 and C.doc('W40119')[0] != 1:
        time.sleep(1.0)
    ghi_buoc('nap ho so 1', W40121=C.doc('W40121')[0], W40103=C.doc('W40103')[0], giay_cho=round(time.time() - t0, 1))
    C.man(2)
    C.ghi('W40023', 1)
    time.sleep(1.5)
    ghi_buoc('chuyen tu dong')
    thu_dao_lam_nguoi('2. ranh, tu dong, da nap ho so')
    nap = C.doc('W40103')[0] / 10.0
    C.cham(*START)
    ghi_buoc('bam START (macro C.5)')
    # cho gas bat + co lua, roi day BT len sat nhiet nap de firmware tu nap
    t0 = time.time()
    while time.time() - t0 < 60:
        s = tt()
        if s['W40002'] == 1 and s['lua']:
            break
        time.sleep(1.0)
    ghi_buoc('gas bat, co lua', giay_cho=round(time.time() - t0, 1))
    M.fw_cmd('set drum_wall %.1f' % (nap + 5))
    M.fw_cmd('set bt %.1f' % (nap - 1.5))
    t0 = time.time()
    while time.time() - t0 < 60 and C.doc('W40082')[0] == 0:
        time.sleep(1.0)
    ghi_buoc('sau khi dat BT sat nhiet nap %.1f' % nap, giay_cho=round(time.time() - t0, 1))
    C.chup(d, 'd1_me-tu-dong-dang-chay')
    time.sleep(8)        # cho cua nap tu dong ($M1) va vai giay rang
    ghi_buoc('me tu dong dang chay')
    giu = thu_dao_lam_nguoi('3. me tu dong dang chay', giay=12)
    C.chup(d, 'd2_sau-khi-thu-dao-lam-nguoi')
    C.cham(*START)          # DUNG
    time.sleep(2.0)
    ghi_buoc('sau khi bam DUNG')
    kq['log_firmware_cuoi'] = M._S['sys'].tail(25) if M._S.get('sys') else None
finally:
    C.tat()
json.dump(kq, open(d + '/ket-qua_d_board-ao.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
