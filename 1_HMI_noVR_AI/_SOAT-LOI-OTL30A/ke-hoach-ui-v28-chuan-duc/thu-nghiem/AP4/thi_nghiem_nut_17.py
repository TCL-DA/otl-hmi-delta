# -*- coding: utf-8 -*-
"""L40 (đợt C, R-ALM-05): thử nút "Xác nhận đã xem" = nút ĐẶT GIÁ TRỊ 1.7 nhập từ ví dụ Delta (v26 không có loại 1.7).
Nền: bản thử T-ALM2 đã đạt ở AP0 (macro chốt $990 + dòng LATCHED 401/410 trên màn thử 90).
    python thi_nghiem_nut_17.py      -> thu-nghiem/AP4/nut17/ket-qua.json + ảnh
Đo: (1) nhập được, đặt WriteVar=$990 / SetValue=0, chữ hai ngôn ngữ; dpa_validate + DIAScreen dịch được;
    (2) HMIApp: mã 410 -> $990 = 410; mã về 0 -> $990 vẫn 410; chạm nút -> $990 = 0, W40041 không đổi; chạm khi $990 = 0 -> vẫn 0."""
import hashlib, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
TN = os.path.dirname(HERE)
MCP = 'F:/Project/112_Quanly/mcp-dpa'
for p_ in (MCP + '/emu', MCP, TN):
    sys.path.insert(0, p_)
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_g4c as G4C  # noqa: E402
import dpa_writer as W  # noqa: E402
import t_exact  # noqa: E402
import chay_T as C  # noqa: E402

NEN = TN + '/OTL30A-T-ALM2.dpa'
NEN_SHA = '8804431443f4d1bd'
AF = 'C:/ProgramData/Delta Industrial Automation/DIAStudio/DIAScreen 1.8/ScrEditApp/Example/1/Alarm function/Alarm function - EN.dpa'
OUT = HERE + '/OTL30A-T-ACK.dpa'
RA = HERE + '/nut17'
HOP = (10, 470, 260, 70)                                    # x, y, w, h trên màn thử 90 (dưới hai bảng của T-ALM2)
KQ = []


def kiem(ten, dat, ct=''):
    KQ.append({'muc': ten, 'dat': bool(dat), 'ct': str(ct)[:300]})
    print('%s %s%s' % ('DAT' if dat else 'LOI', ten, (' — %s' % str(ct)[:200]) if ct != '' else ''), flush=True)


def dung():
    h = hashlib.sha256(open(NEN, 'rb').read()).hexdigest()[:16]
    if h != NEN_SHA:
        raise SystemExit('nền T-ALM2 lệch mã băm %s' % h)
    head, ini = W.decode(NEN)
    nguon = W.decode('F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v26.dpa')[1]
    ini, i = G4C.nhap_nut17(ini, '90', HOP, '$990', 0, 'Acknowledge', 'Xác nhận đã xem', nguon)
    song_ngu = 'en+vi'
    W.save(OUT, head, ini, src=NEN)
    v = W.validate(OUT)
    el, sts = W.elements_of(ini, '90')[i]
    el = bytes(el)
    khoa = {k: W.getk(el, k) for k in ('Type', 'SubType', 'WriteVar', 'WriteLink', 'SetValue', 'MemLen', 'MemFmt', 'GroupID', 'InterLockVar')}
    chu = [(W.getstr(bytes(s), 'wTextLen0'), W.getstr(bytes(s), 'wTextLen1')) for s in sts]
    kiem('nhập 1.7 + đặt $990 / 0: validate ok=%s' % v.get('ok'), v.get('ok'), v)
    kiem('khoá nút sau khi đặt: %s' % khoa, khoa['SubType'] == '7' and khoa['WriteVar'] == '$990' and khoa['SetValue'] == '0', khoa)
    kiem('chữ hai ngôn ngữ (%s): %s' % (song_ngu, chu), song_ngu == 'en+vi' and chu and chu[0][1] == 'Xác nhận đã xem', chu)
    return i


def chay():
    b = t_exact.dpa_build(OUT)
    kiem('DIAScreen dịch được', bool(b.get('build')), {k: b.get(k) for k in ('build', 'loi', 'sap_khi_dong') if k in b})
    if not b.get('build'):
        return
    os.makedirs(RA, exist_ok=True)
    C.bat(b['build'])
    try:
        C.man(90, 2.0)
        cx, cy = HOP[0] + HOP[2] // 2, HOP[1] + HOP[3] // 2
        C.ghi('$990', 0)
        C.ghi('W40041', 410)
        time.sleep(3.0)
        kiem('mã 410 -> $990 = %s' % C.doc('$990')[0], C.doc('$990')[0] == 410)
        C.ghi('W40041', 0)
        time.sleep(3.0)
        kiem('mã về 0 -> $990 vẫn = %s' % C.doc('$990')[0], C.doc('$990')[0] == 410)
        C.chup(RA, 'a_truoc-xac-nhan')
        C.cham(cx, cy, cho=1.5)
        kiem('chạm "Xác nhận" -> $990 = %s, W40041 = %s' % (C.doc('$990')[0], C.doc('W40041')[0]),
             C.doc('$990')[0] == 0 and C.doc('W40041')[0] == 0)
        time.sleep(2.0)
        kiem('2 s sau xác nhận (macro đồng hồ chạy tiếp) $990 vẫn = %s' % C.doc('$990')[0], C.doc('$990')[0] == 0)
        C.chup(RA, 'b_sau-xac-nhan')
        C.ghi('W40041', 401)
        time.sleep(3.0)
        C.cham(cx, cy, cho=1.5)
        time.sleep(2.0)
        kiem('mã 401 VẪN đang có, chạm xác nhận -> $990 = %s (macro chốt lại ngay: đúng ý R-ALM-05)' % C.doc('$990')[0], C.doc('$990')[0] == 401)
        C.ghi('W40041', 0)
        time.sleep(2.0)
        C.cham(cx, cy, cho=1.5)
        kiem('mã hết rồi xác nhận -> $990 = %s' % C.doc('$990')[0], C.doc('$990')[0] == 0)
        en = C.chup(RA, 'c_cuoi').crop((HOP[0], HOP[1], HOP[0] + HOP[2], HOP[1] + HOP[3]))
        # ---- tiếng Việt (W40057 = 1): chữ nút đổi, chạm vẫn xoá ô chốt
        C.ghi('W40057', 1)
        time.sleep(2.0)
        vi = C.chup(RA, 'd_tieng-viet').crop((HOP[0], HOP[1], HOP[0] + HOP[2], HOP[1] + HOP[3]))
        en.resize((en.width * 2, en.height * 2)).save(RA + '/zoom_nut_en.png')
        vi.resize((vi.width * 2, vi.height * 2)).save(RA + '/zoom_nut_vi.png')
        kiem('tiếng Việt: vùng nút đổi chữ', en.tobytes() != vi.tobytes())
        C.ghi('W40041', 410)
        time.sleep(3.0)
        C.ghi('W40041', 0)
        time.sleep(2.0)
        C.cham(cx, cy, cho=1.5)
        kiem('tiếng Việt: chạm xác nhận -> $990 = %s' % C.doc('$990')[0], C.doc('$990')[0] == 0)
    finally:
        C.tat()


if __name__ == '__main__':
    dung()
    chay()
    os.makedirs(RA, exist_ok=True)
    json.dump(KQ, open(RA + '/ket-qua.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    n = sum(1 for x in KQ if x['dat'])
    print('KET QUA nut 1.7: %d/%d dat' % (n, len(KQ)))
    sys.exit(0 if n == len(KQ) else 1)
