# -*- coding: utf-8 -*-
"""BAN THU (khong giao khach): v26 + 15 dong canh bao con thieu (ma 45-50, 413-421).
   Muc dich: (1) chung minh FW-01 dua duoc ma moi len HMI va HMI hien chu;
             (2) thu kha thi cho R-ALM-04 (them canh bao bang script, DIAScreen bien dich duoc).
   Moi dong moi chep cau truc tu mot canh bao CUNG LOAI dang co, doi so hieu, dia chi, gia tri kich hoat, chu EN/VI.
   Chu o day la BAN NHAP de thu — chu chinh thuc lay tu AP0b."""
import re, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_writer as W
import dpa_parser as P
import t_alarm_macro as A

SRC = 'F:/Project/113_HMI/1_HMI_noVR_AI/OTL-30A-AI-1002-v26.dpa'
OUT = 'F:/Project/113_HMI/1_HMI_noVR_AI/_SOAT-LOI-OTL30A/ke-hoach-ui-v28-chuan-duc/thu-nghiem/OTL30A-T-ALM15.dpa'

# (ma, ma mau de chep cau truc, EN, VI)
MOI = [
    (45, 44, 'Preheat: Coast', 'Đang chờ ET và BT hội tụ sau khi làm nguội'),
    (46, 44, 'Preheat: Pre-ignite purge', 'Thổi sạch buồng đốt trước khi mồi lửa'),
    (47, 44, 'Preheat: Precision', 'Chế độ chính xác cuối: giữ nhiệt độ đích ±1°C'),
    (48, 34, 'WARNING: preheat state check failed - output forced to safe value', 'CẢNH BÁO: trạng thái làm nóng không hợp lệ - đã ép về giá trị an toàn'),
    (49, 34, 'Flame lost during preheat - retrying ignition', 'Mất lửa giữa lúc làm nóng - đang mồi lại'),
    (50, 34, 'WARNING: BT/ET sensor jumped more than 50°C in 5 s', 'CẢNH BÁO: cảm biến BT/ET nhảy bất thường hơn 50°C trong 5 giây'),
    (413, 401, 'FIRE ALARM: BT rate of rise too high - burner shut off', 'BÁO CHÁY: tốc độ tăng nhiệt BT quá lớn - đã tắt lửa'),
    (414, 410, 'No flame within ignition time - gas shut off, batch cancelled', 'Chờ lửa quá lâu - đã cắt gas, huỷ mẻ'),
    (415, 412, 'TP not detected in time - TP set from lowest recorded BT (estimate)', 'Không bắt được TP đúng lúc - chốt TP theo đáy đã ghi (số ước lượng)'),
    (416, 412, 'Development phase too long - check drop temperature', 'Pha phát triển vượt ngưỡng - kiểm nhiệt xả'),
    (417, 411, 'Drop door did not close after discharge - stopped, no new batch loaded', 'Cửa xả không đóng lại sau khi xả - đã dừng, không nạp mẻ mới'),
    (418, 412, 'Preheat is running - airflow factory tune cancelled', 'Đang làm nóng - đã huỷ dò tự động PID gió'),
    (419, 412, 'Airflow feed-forward table full - sweep data incomplete', 'Bảng feed-forward gió đã đầy - dữ liệu quét bị thiếu'),
    (420, 412, 'BT stalled near drop temperature - adding gas to reach target', 'BT đứng sát nhiệt xả - đang bù thêm gas để về đích'),
    (421, 412, 'Gas boost at maximum but BT still not rising - check gas/nozzle, consider manual drop', 'Bù gas hết mức mà BT vẫn không lên - kiểm gas/béc, cân nhắc xả tay'),
]

head, ini = W.decode(SRC)
data = P.load(SRC)
ma2no = {}
for a in P.alarms(data):
    m = re.match(r'\s*(\d{1,3})\s*-', a['messages'][0] if a['messages'] else '')
    if m:
        ma2no[int(m.group(1))] = a['no']
addr = P.alarms(data)[0]['addr']
s0, s1 = W._sec(ini, 'Alarm')
blk = ini[s0:s1]
ids = [int(x) for x in re.findall(rb'\r\nAlarmEnable(\d{3})=', blk)]
print('nguon: %d canh bao, so lon nhat %d, dia chi %s' % (len(ids), max(ids), addr))
them = []


def muc(b_, no):
    """(dau, cuoi) cua mot muc canh bao: tu 'AlarmEnableNNN=' toi truoc muc ke (muc cuoi: toi het khoi).
       Project nay KHONG co khoa AlarmGroup nen khong dung duoc A._entry (cong cu dpa_alarm_add se tu choi)."""
    pos = sorted((int(m.group(1)), m.start() + 2) for m in re.finditer(rb'\r\nAlarmEnable(\d{3})=', b_))
    i = [k for k, (n, _) in enumerate(pos) if n == no][0]
    return pos[i][1], (pos[i + 1][1] if i + 1 < len(pos) else len(b_))


if not blk.endswith(b'\r\n'):
    raise SystemExit('khoi Alarm khong ket thuc bang CRLF — dung')
for ma, mau, en, vi in MOI:
    if ma in ma2no:
        raise SystemExit('ma %d da co canh bao so %d' % (ma, ma2no[ma]))
    new = max(ids) + 1
    a, b = muc(blk, ma2no[mau])
    e = A._renumber(blk[a:b], ma2no[mau], new)
    k = '%03d' % new
    e = b'\r\n' + e
    e = W.setk(e, 'AlarmVar' + k, addr)
    e = W.setk(e, 'AlarmEnable' + k, 1)
    e = W.setk(e, 'AlarmTriggerMax%s-001' % k, ma)
    e = W.setstr(e, 'wMessageLen%s-000' % k, '%03d - %s' % (ma, en))
    e = W.setstr(e, 'wMessageLen%s-001' % k, '%03d - %s' % (ma, vi))
    blk = blk + e[2:]
    ids.append(new)
    them.append((new, ma))
ini = ini[:s0] + blk + ini[s1:]
W.save(OUT, head, ini, src=SRC)
v = W.validate(OUT)
print('da them:', them)
print('validate ok:', v['ok'], '| loi kieu:', v.get('style_errors'))

# kiem lai: 290 canh bao, 15 ma moi co gia tri kich hoat dung
d2 = P.load(OUT)
al = P.alarms(d2)
h2, i2 = W.decode(OUT)
b2 = i2[slice(*W._sec(i2, 'Alarm'))]
sai = []
for no, ma in them:
    k = '%03d' % no
    if W.getk(b2, 'AlarmTriggerMax%s-001' % k) != str(ma) or W.getk(b2, 'AlarmVar' + k) != addr:
        sai.append((no, ma, W.getk(b2, 'AlarmTriggerMax%s-001' % k)))
print('tong canh bao: %d | sai gia tri kich hoat: %s' % (len(al), sai))
for a in al[-15:]:
    print('  %3d | %s | %s' % (a['no'], a['messages'][0][:60], a['messages'][1][:50]))

# man nao co bang canh bao (Type 11)?
for sid in W.screen_ids(ini):
    for el, sts in W.elements_of(ini, sid):
        if W.getk(el, 'Type') == '11':
            print('man %s: phan tu canh bao Type 11 SubType %s tai (%s,%s) %sx%s' % (
                sid, W.getk(el, 'SubType'), W.getk(el, 'Left'), W.getk(el, 'Top'), W.getk(el, 'Width'), W.getk(el, 'Height')))
