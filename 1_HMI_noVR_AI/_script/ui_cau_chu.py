# -*- coding: utf-8 -*-
"""Z50 (12/10/2026) — CHUẨN HOÁ CÂU CHỮ trên mọi màn, chạy CUỐI bước ZOOM (sau khi mọi bước khác đã đặt chữ).

Chủ máy 12/10: "sửa tất cả câu từ, câu văn trong HMI sao cho chuẩn kỹ thuật hơn, đanh thép và dứt khoát hơn — ví dụ: PC/app điều
khiển gas, gió, trống khi không auto"; và "đừng dùng từ chủ xưởng hay thợ vận hành, nó phân biệt lắm … mode chuyên gia (chính là
mode chủ xưởng), mode tiêu chuẩn (chính là mode cho thợ vận hành)".

Luật viết (áp cho chữ thêm về sau):
  1. Thuật ngữ kỹ thuật, không khẩu ngữ: điều khiển (không 'cầm'), lỗi (không 'hỏng'), đầu đốt (không 'bếp'), trống (không 'lồng'),
     khởi động lại (không 'tắt bật lại'), dao động (không 'lên xuống').
  2. Câu lệnh ngắn, chủ động, không 'bạn', không 'thì / cứ / coi như'.
  3. Vai người dùng: CHUYÊN GIA (cấp 2, trước gọi chủ xưởng) · TIÊU CHUẨN (cấp 1, trước gọi công nhân / thợ vận hành).
     Điều khiển bằng tay ghi 'Tay', không ghi 'Thợ'.
  4. Giữ số dòng và độ dài từng dòng ≤ dòng dài nhất của câu cũ (hộp chữ không đổi) — soi lại bằng dpa_lint_text_fit + panel.
Thay theo NGUYÊN CÂU (khớp tuyệt đối): câu nào trong bảng mà không còn trên màn thì dừng dựng (bảng đã cũ so với nguồn)."""
import ui_kit_v28 as K
from ui_kit_v28 import W

VI = {
    'PC/app cầm gas, gió,\ntrống khi không Auto': 'PC/app điều khiển gas,\ngió, trống ngoài Auto',
    'Không vượt số trên cân': 'Giới hạn theo số cân',
    'Rang tự động từ 2 mẻ:\nhút sau DE': 'Rang tự động ≥ 2 mẻ:\nhút liệu sau DE',
    'Thấp - cần bổ sung': 'Thấp - bổ sung hạt',
    'Tự bật lại khi BT\nhoặc ET trên 80 °C': 'Tự bật lại khi BT\nhoặc ET > 80 °C',
    'Làm nóng lồng': 'Làm nóng trống',
    'Mở làm nóng lồng': 'Mở làm nóng trống',
    'Cài đặt · Làm nóng lồng': 'Cài đặt · Làm nóng trống',
    'Đang làm nóng lồng': 'Đang làm nóng trống',
    'Bấm Start batch để bắt đầu.': 'Bấm Bắt đầu mẻ để chạy.',
    'Hạt đang chuyển nâu.\nNghe tiếng nổ đầu.': 'Hạt đang chuyển nâu.\nTheo dõi nổ lần 1.',
    'Hạt đang khô.\nKhông mở cửa.': 'Giai đoạn sấy.\nCấm mở cửa.',
    'Hạt đang nổ.\nĐứng tại máy - sắp xả.': 'Nổ lần 1.\nTrực tại máy - sắp xả.',
    'Lấy hạt khỏi khay,\nrồi chạy mẻ tiếp.': 'Dọn sạch khay\ntrước mẻ kế tiếp.',
    'Mở Hồ sơ và nạp một hồ sơ trước.': 'Vào Hồ sơ, nạp một hồ sơ trước.',
    'Thông số công thức được ẩn với thợ vận hành.': 'Thông số công thức: chỉ chế độ Chuyên gia.',
    'Thông số công thức được ẩn với thợ\nvận hành.': 'Thông số công thức chỉ hiện ở\nchế độ Chuyên gia.',
    'Thợ': 'Tay',
    'Trống đang nóng lên.\nChờ máy báo nạp hạt.': 'Đang gia nhiệt trống.\nChờ lệnh nạp hạt.',
    'Tự động: máy chỉnh gas, gió, trống': 'Auto: máy tự chỉnh gas, gió, trống',   # 14/10: 'điều khiển' 273 px > ô 272 -> gãy 'trốn/g'
    'Đường cong tự vẽ ngay trước khi nạp hạt.': 'Đồ thị tự ghi ngay trước khi nạp hạt.',
    'Độ nóng': 'Mức nhiệt',
    'Đang có mẻ: không đổi được hồ sơ': 'Đang có mẻ: khoá chọn hồ sơ',
    'Không khôi phục được.': 'Không thể khôi phục.',
    'Cả 30 hồ sơ và tên hồ sơ sẽ bị xoá.': 'Xoá toàn bộ 30 hồ sơ và tên hồ sơ.',
    'Bấm Bắt đầu mẻ thì làm nóng\ndừng, gas giữ nguyên.\nKhông chạy khi đang dò\nPID gió.':
        'Bấm Bắt đầu mẻ: làm nóng\ndừng, gas giữ nguyên.\nKhông chạy khi đang dò\nPID gió.',
    'Gas và gió do máy điều khiển;\ntrống theo thợ.': 'Gas, gió: máy điều khiển;\ntrống: chỉnh tay.',
    'Mồi lửa hỏng - kiểm\ngas': 'Mồi lửa lỗi - kiểm\ntra nguồn gas',
    'Mồi lửa thất bại (mã 25).\nKiểm tra nguồn gas và\ncảm biến lửa, rồi\nbật làm nóng lại.':
        'Mồi lửa thất bại (mã 25).\nKiểm tra nguồn gas và\ncảm biến lửa, sau đó\nkhởi động lại làm nóng.',
    'Chủ xưởng mất PIN?': 'Mất PIN Chuyên gia?',
    'Nhập mã OTL đọc cho bạn:': 'Nhập mã do OTL cung cấp:',
    'Quên PIN? Hỏi chủ xưởng.': 'Quên PIN? Liên hệ quản lý.',
    'Sai quá 5 lần - chờ 30 giây.': 'Sai quá 5 lần - khoá 30 giây.',
    'Đọc mã này cho OTL:': 'Báo mã này cho OTL:',
    'Mẻ rang thường sẽ ghi vào hồ sơ này.': 'Mẻ rang thường ghi vào hồ sơ này.',
    'Mẻ được ghi lại để làm hồ sơ.': 'Mẻ được ghi lại thành hồ sơ.',
    'Thợ điều khiển gas, gió, trống.': 'Điều khiển tay gas, gió, trống.',
    'Đứng trên màn tới khi\nbấm Xác nhận đã xem.': 'Hiển thị cho tới khi\nbấm Xác nhận đã xem.',
    'Bỏ chờ tín hiệu lửa;\ntrần gas tối đa 50 %': 'Bỏ qua tín hiệu lửa;\ngiới hạn gas 50 %',
    'Chủ xưởng': 'Chuyên gia',
    'Công nhân': 'Tiêu chuẩn',
    'Danh sách người dùng - chỉ chủ xưởng': 'Danh sách người dùng - chỉ Chuyên gia',
    'Từ chối: phải còn 1 chủ xưởng.': 'Từ chối: phải còn 1 Chuyên gia.',
    'Vai: 2 chủ · 1 thợ · 0 tắt\nPIN 1000 ... 65535': '2 Chuyên gia · 1 Tiêu chuẩn · 0 tắt\nPIN 1000 ... 65535',
    # ---- màn Giải thích: chỉ đổi từ, giữ nguyên chỗ xuống dòng
    'Mức bù gas lớn nhất được phép từ DE\n(chuyển vàng) tới FCs (nổ lần 1). Tăng\nnếu mẻ rang cứ chậm hơn hồ sơ mẫu ở\nđoạn này; giảm nếu gas lên xuống liên\ntục.':
        'Mức bù gas lớn nhất được phép từ DE\n(chuyển vàng) tới FCs (nổ lần 1). Tăng\nnếu mẻ rang luôn chậm hơn hồ sơ mẫu\nở đoạn này; giảm nếu gas dao động liên\ntục.',
    'Thời gian cửa nạp mở để hạt rơi vào\nlồng, hết giờ cửa tự đóng. Quá ngắn:\nhạt còn sót trên phễu. Quá dài: nhiệt\nthoát qua cửa đang mở.':
        'Thời gian cửa nạp mở để hạt rơi vào\ntrống, hết giờ cửa tự đóng. Quá ngắn:\nhạt còn sót trên phễu. Quá dài: nhiệt\nthoát qua cửa đang mở.',
    'Thời gian cửa trống mở khi xả để hạt rơi\nhết xuống khay làm nguội, hết giờ cửa\ntự đóng. Quá ngắn: hạt còn sót trong\nlồng, cháy lẫn sang mẻ sau.':
        'Thời gian cửa trống mở khi xả để hạt rơi\nhết xuống khay làm nguội, hết giờ cửa\ntự đóng. Quá ngắn: hạt còn sót trong\ntrống, cháy lẫn sang mẻ sau.',
    'Mức gas dùng khi lồng nóng trở lại tới\nnhiệt độ nạp. Đặt cao: chờ giữa hai mẻ\nngắn hơn nhưng dễ vọt quá nhiệt nạp.':
        'Mức gas dùng khi trống nóng trở lại tới\nnhiệt độ nạp. Đặt cao: chờ giữa hai mẻ\nngắn hơn nhưng dễ vượt quá nhiệt nạp.',
    'Sau khi bấm Bắt đầu, gas tắt cho tới khi\nBT xuống thấp hơn nhiệt độ nạp đúng\nmức này. Khi đó bếp bật lại và gia nhiệt\ntới nhiệt nạp.':
        'Sau khi bấm Bắt đầu, gas tắt cho tới khi\nBT xuống thấp hơn nhiệt độ nạp đúng\nmức này. Đầu đốt bật lại và gia nhiệt\ntới nhiệt nạp.',
    'Bật: bếp tự tắt khi xả và khi dừng\nchương trình. Tắt: giữ lửa để lồng còn\nnóng cho mẻ sau.':
        'Bật: đầu đốt tắt khi xả và khi dừng\nchương trình. Tắt: giữ lửa để trống còn\nnóng cho mẻ sau.',
    'Bật: quạt hút tự chỉnh để giữ áp hút đặt\n(Pa) trên màn vận hành. Tắt: quạt chạy\ntheo % gió bạn đặt.':
        'Bật: quạt hút tự chỉnh để giữ áp hút đặt\n(Pa) trên màn vận hành. Tắt: quạt chạy\ntheo % gió đã đặt.',
    'Thanh ghi Modbus của đồng hồ BT\nnhận giá trị đặt. Cài đặt gốc: chỉ đổi khi\ncó tài liệu của đồng hồ trong tay.':
        'Thanh ghi Modbus của đồng hồ BT\nnhận giá trị đặt. Cài đặt gốc: chỉ đổi khi\ncó tài liệu kỹ thuật của đồng hồ.',
    'Tốc độ đường nối máy tính. Phải trùng\nvới cài đặt trong phần mềm. Đổi xong\nmà máy tính không có số liệu: tắt bật lại\nmáy.':
        'Tốc độ truyền tới máy tính. Phải trùng\nvới cài đặt trong phần mềm. Đổi xong\nmà máy tính mất số liệu: khởi động lại\nmáy.',
    'Khi hút đủ cân mà cân còn trên mức\nnày, hút liệu dừng bình thường. Bằng\nhoặc thấp hơn thì coi như thùng gần\nhết: máy thổi tiếp để sạch đường ống.':
        'Khi hút đủ cân mà cân còn trên mức\nnày, hút liệu dừng bình thường. Bằng\nhoặc thấp hơn: xem là thùng gần\nhết, máy thổi tiếp để sạch đường ống.',
}

EN = {
    'Recipe values are hidden for operators.': 'Recipe values: Expert mode only.',
    'Recipe values are hidden for\noperators.': 'Recipe values:\nExpert mode only.',
    'Master PIN lost?': 'Expert PIN lost?',
    'Forgot your PIN? Ask the shop master.': 'Forgot your PIN? Ask your manager.',
    'Master': 'Expert',
    'Worker': 'Standard',
    'User list - master only': 'User list - Expert only',
    'Rejected: keep one master.': 'Rejected: keep one Expert.',
    'Role: 2 master · 1 worker · 0 off\nPIN 1000 ... 65535': '2 Expert · 1 Standard · 0 off\nPIN 1000 ... 65535',
    'PC/app drives gas,\nair, drum if not Auto': 'PC/app controls gas,\nair, drum outside Auto',
}

import ui_cau_chu_en as _CE  # noqa: E402
EN.update(_CE.EN_MAN)

CAM = ('chủ xưởng', 'thợ vận hành', 'công nhân', 'shop master', 'worker')     # không được còn trên màn sau bước này


def canh_bao(kit):
    """Bảng cảnh báo: tiếng Việt theo ui_cau_chu_cb.CB ({số cảnh báo: (cũ, mới)}) — câu cũ không còn khớp thì dừng dựng;
    tiếng Anh theo ui_cau_chu_en.EN_CB ({mã: nội dung}) — giữ tiền tố 'NNN - ' và 'AWAITING ACK - '."""
    import re
    import ui_cau_chu_cb as CB
    import ui_cau_chu_en as CE
    kit.flush()
    ini = kit.ini
    a, b = W._sec(ini, 'Alarm')
    khoi = bytes(ini[a:b])
    so_vi = 0
    for no, (cu, moi) in sorted(CB.CB.items()):
        hien = W.getstr(khoi, 'wMessageLen%03d-001' % no)
        if hien != cu:
            raise K.LoiKit('Z50 cảnh báo %d: câu cũ không khớp %r (nguồn đã đổi?)' % (no, (hien or '')[:50]))
        ini, _ = W._op_set_alarm(ini, no, vi=moi)
        so_vi += 1
    so_en = 0
    for no in sorted(int(x) for x in re.findall(rb'\r\nAlarmVar(\d{3})=', khoi)):
        en = W.getstr(khoi, 'wMessageLen%03d-000' % no) or ''
        m = re.match(r'^(\d{3}) - (AWAITING ACK - )?(.*)$', en)
        if not m or int(m.group(1)) not in CE.EN_CB:
            continue
        moi = '%s - %s%s' % (m.group(1), m.group(2) or '', CE.EN_CB[int(m.group(1))])
        if moi != en:
            ini, _ = W._op_set_alarm(ini, no, en=moi)
            so_en += 1
    kit.ini = ini
    return {'vi': so_vi, 'en': so_en}

def _chuan(s):
    return s.replace('\r\n', '\n')


def dung(kit, man=range(1, 100)):
    kit.flush()
    dem, thay = {k_: 0 for k_ in list(VI) + list(EN)}, []
    for sid in (str(m) for m in man):
        try:
            n = kit.n(sid)
        except Exception:                                   # màn không có trong project
            continue
        for i in range(n):
            for st, raw in enumerate(kit.el(sid, i)[1]):
                if b'\r\nwTextLen0=' not in raw:
                    continue
                en, vi = _chuan(W.getstr(raw, 'wTextLen0')), _chuan(W.getstr(raw, 'wTextLen1'))
                en2, vi2 = EN.get(en), VI.get(vi)
                if en2 is None and vi2 is None:
                    continue
                for cu, moi in ((en, en2), (vi, vi2)):
                    if moi is not None:
                        dem[cu] += 1
                thay.append((sid, i, st, None if en2 is None else en2.replace('\n', '\r\n'), None if vi2 is None else vi2.replace('\n', '\r\n')))
    for sid, i, st, en2, vi2 in thay:
        kit.text(sid, i, en2, vi2, state=st)
    kit.flush()
    thieu = [k_ for k_, v in dem.items() if v == 0]
    if thieu:
        raise K.LoiKit('Z50: %d câu trong bảng không còn trên màn (bảng cũ so với nguồn): %r' % (len(thieu), thieu[:5]))
    con = []
    for sid in (str(m) for m in man):
        try:
            n = kit.n(sid)
        except Exception:
            continue
        for i in range(n):
            for raw in kit.el(sid, i)[1]:
                if b'\r\nwTextLen0=' in raw:
                    c = (W.getstr(raw, 'wTextLen0') + ' | ' + W.getstr(raw, 'wTextLen1')).lower()
                    if any(t in c for t in CAM):
                        con.append((sid, i, c[:60]))
    if con:
        raise K.LoiKit('Z50: còn từ phân biệt vai trên màn: %r' % con[:5])
    return {'cau': len(dem), 'cho_thay': len(thay)}
