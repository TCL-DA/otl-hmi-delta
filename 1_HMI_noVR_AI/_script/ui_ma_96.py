# -*- coding: utf-8 -*-
"""Z56 (14/10/2026) — dòng cảnh báo cho mã 96 của firmware (commit 5a0ff79): mẻ ĐANG LƯU hồ sơ vượt 50 phút (PROFILE_MAX_SECONDS).
File SD vẫn ghi đủ, nhưng nạp lại để rang AUTO thì phần sau 50 phút bị bỏ, điểm Xả mất -> AUTO không tự xả theo hồ sơ đó.
Bảng cảnh báo có dòng cho MỌI mã W40041 (đo ZOOM89: 307 dòng), riêng 96 chưa có -> HMI chỉ hiện số. Chép dòng 95 (cùng nhóm
'Sự kiện rang' 81..100, cùng địa chỉ W40041, toán tử '=' giá trị Max), đánh số lại, đặt số + chữ — cùng cách ui_cau_hinh.canh_bao."""
import re
import sys

import ui_kit_v28 as K
from ui_kit_v28 import W

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import t_alarm_macro as TM  # noqa: E402

MA, MAU = 96, 95
CHU = ('96 - Roast over 50 min - saved profile keeps the first 50 min; AUTO will not drop by itself',
       '96 - Mẻ quá 50 phút - hồ sơ chỉ giữ 50 phút đầu; rang tự động sẽ không tự xả')


def them(kit):
    kit.flush()
    ini = bytes(kit.ini)
    ids = [int(x) for x in re.findall(rb'\r\nAlarmEnable(\d{3})=', ini)]

    def dong(no):
        a_ = ini.find(('\r\nAlarmEnable%03d=' % no).encode())
        m = re.compile(('\r\nAlarmTriggerMin%03d-001=[^\r\n]*' % no).encode()).search(ini, a_)
        if a_ < 0 or not m:
            raise K.LoiKit('Z56: không tách được dòng cảnh báo %d' % no)
        return a_, m.end()

    def ma_cua(no):
        a_, b_ = dong(no)
        seg = ini[a_:b_]
        if W.getk(seg, 'AlarmVar%03d' % no) != '{Link2}1@W40041':
            return None
        return W.getk(seg, 'AlarmTriggerMax%03d-001' % no)

    if any(ma_cua(n) == str(MA) for n in ids):
        return 0
    mau = [n for n in ids if ma_cua(n) == str(MAU)]
    if len(mau) != 1:
        raise K.LoiKit('Z56: chờ đúng 1 dòng cảnh báo W40041 = %d làm mẫu, thấy %r' % (MAU, mau))
    a0, b0 = dong(mau[0])
    so = max(ids) + 1
    e = b'\r\n' + TM._renumber(ini[a0 + 2:b0], mau[0], so)
    e = W.setk(e, 'AlarmTriggerMax%03d-001' % so, MA)
    e = W.setstr(e, 'wMessageLen%03d-000' % so, CHU[0])
    e = W.setstr(e, 'wMessageLen%03d-001' % so, CHU[1])
    cuoi = dong(max(ids))[1]
    moi = ini[:cuoi] + e + ini[cuoi:]
    kit.ini = bytearray(moi) if isinstance(kit.ini, bytearray) else moi
    kit.flush()
    return so
