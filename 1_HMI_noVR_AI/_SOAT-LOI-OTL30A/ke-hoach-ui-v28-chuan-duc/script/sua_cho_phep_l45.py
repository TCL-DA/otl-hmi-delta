# -*- coding: utf-8 -*-
"""L45 (06/10/2026): chủ máy duyệt bảng chữ 15 mã FW-01 (bao-cao/AP4_bang-chu-15-ma-FW01.md) và chỉ chốt "chờ xác nhận" các mã lỗi
401…414, 417. Khai vào mục ALM-05d (luật canh_bao_chot mở rộng ở ui_guard2 L45): dong_moi (chữ ĐÚNG TỪNG CHỮ bảng đã duyệt — ui_g4e đọc
chữ từ đây, một nguồn) + ma_chot. Mẫu dòng: 37 (mã 44, dòng thường, không tô màu) · 275 (mã 412, dòng đỏ AlarmColor 192).
Sao lưu bản trước vào luu-tru/truoc-L45/ (một lần). Chạy lại được.
    python sua_cho_phep_l45.py"""
import json
import os
import shutil

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'thiet-ke', 'cho-phep-doi-chuc-nang.json')
BK = os.path.join(HS, 'luu-tru', 'truoc-L45')
GHI_CHU = '; AP4 L45 06/10/2026 (15 dong canh bao FW-01, chot 401..414 + 417)'
THUONG, DO = 37, 275
DONG_MOI = [   # (mã, dòng mẫu, EN, VI) — bảng chủ máy duyệt L45
    (45, THUONG, '045 - Waiting for ET and BT to converge after cooling', '045 - Đang chờ ET và BT hội tụ sau khi làm nguội'),
    (46, THUONG, '046 - Purging the combustion chamber before ignition', '046 - Thổi sạch buồng đốt trước khi mồi lửa'),
    (47, THUONG, '047 - Precision mode: holding target ±1 °C', '047 - Chế độ chính xác: giữ nhiệt đích ±1 °C'),
    (48, THUONG, '048 - WARNING: preheat state check failed - forced to safe values', '048 - CẢNH BÁO: trạng thái làm nóng sai - đã đưa về giá trị an toàn'),
    (49, THUONG, '049 - Flame lost while heating - retrying ignition', '049 - Mất tín hiệu lửa giữa lúc đốt - đang mồi lại'),
    (50, THUONG, '050 - WARNING: BT / ET jumped over 50 °C in 5 s', '050 - CẢNH BÁO: cảm biến BT / ET nhảy bất thường > 50 °C / 5 s'),
    (413, DO, '413 - FIRE ALARM: BT rising over 500 °C/min - burner shut off', '413 - BÁO CHÁY: BT tăng trên 500 °C/phút - đã tắt lửa'),
    (414, DO, '414 - Flame wait too long - gas cut, batch cancelled', '414 - Chờ lửa quá lâu - đã cắt gas, huỷ mẻ'),
    (415, THUONG, '415 - TP window missed - TP taken from recorded low (estimate)', '415 - Lỡ cửa sổ bắt TP - TP lấy theo đáy đã ghi (ước lượng)'),
    (416, THUONG, '416 - Development too long - check drop temperature', '416 - Pha phát triển quá dài - kiểm nhiệt xả'),
    (417, DO, '417 - Drop door did not close - stopped, no new charge', '417 - Cửa xả không đóng lại - đã dừng, không nạp mẻ mới'),
    (418, THUONG, '418 - Preheat running - air auto-tuning cancelled', '418 - Đang sấy lồng - đã huỷ tự dò gió'),
    (419, THUONG, '419 - Air feed-forward table full - sweep data incomplete', '419 - Bảng học gió đã đầy - dữ liệu quét bị thiếu'),
    (420, THUONG, '420 - BT stalled near drop temp - adding gas', '420 - BT đứng sát nhiệt xả - đang bù thêm gas'),
    (421, THUONG, '421 - Gas at max, BT not rising - check gas / burner, consider manual drop',
     '421 - Bù hết mức mà BT không lên - kiểm gas / béc, cân nhắc xả tay'),
]
MA_CHOT = list(range(401, 415)) + [417]


def main():
    os.makedirs(BK, exist_ok=True)
    if not os.path.exists(os.path.join(BK, os.path.basename(F))):
        shutil.copy2(F, BK)
    d = json.load(open(F, encoding='utf-8'))
    if GHI_CHU not in d['ban']:
        d['ban'] += GHI_CHU
    m = [x for x in d['canh_bao_chot'] if x['ma'] == 'ALM-05d'][0]
    m['dong_moi'] = [{'ma': ma, 'mau_dong': mau, 'en': en, 'vi': vi} for ma, mau, en, vi in DONG_MOI]
    m['ma_chot'] = MA_CHOT
    m['yeu_cau'] = 'R-ALM-05 (DNTD-08, L39); L45: bang chu 15 ma FW-01 + chi chot ma loi 401..414, 417'
    m['ly_do'] = ('dong "CHO XAC NHAN" kich theo o chot $990 (macro ALM-05m) cho ma loi 401...414, 417; 15 dong moi cho ma firmware FW-01 '
                  '(45...50, 413...421) chu dung bang chu may duyet L45 (bao-cao/AP4_bang-chu-15-ma-FW01.md); ma canh bao / thong tin '
                  '415, 416, 418...421 chi hien o bang, khong chot')
    json.dump(d, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ALM-05d: %d dong moi, ma chot %s' % (len(m['dong_moi']), MA_CHOT))


if __name__ == '__main__':
    main()
