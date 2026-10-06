# Màn khoá — số liệu THẬT đọc qua Modbus TCP 502

Các màn CONFIG cần đăng nhập cấp 2 nên không chụp live được. Nhưng **giá trị thật**
trên đó đọc thẳng được qua Modbus 502 (cổng mở theo thiết kế, không khoá) — ghép với
ảnh render ở `05_RENDER-v23-day-du\` là đủ tài liệu cả bố cục lẫn số.

Đọc lúc ~16:43 02/10/2026, máy rảnh.

## CONFIG-1 (man5) — Timers & Auto gas steps
| Trường | $M | Giá trị |
|---|---|---|
| Charge door open (s)     | $M1  | 15 |
| Drum drop open (s)       | $M2  | 35 |
| Tray escape open (s)     | $M3  | 55 |
| Before DE – max step (%) | $M4  | 40 |
| DE to FCs – max step (%) | $M5  | 40 |
| After FCs – max step (%) | $M31 | 30 |

## CONFIG-2 (man24) — Roast parameters
| Trường | $M | Giá trị |
|---|---|---|
| Charge temp tolerance      | $M10 | 1 |
| Charge gas (%)             | $M8  | 35 |
| Gas turn-on temp           | $M9  | 10 |
| Afterburner setpoint       | $M7  | 165 |
| Afterburner restart delay (s) | $M27 | 30 |
| Early cooling offset (0.1°C) | $M30 | 5 |
| Destoner run time (s)      | $M19 | 0 |
| Destoner lead time (s)     | $M26 | 0 |
| Max gas limit (%)          | $M28 | 50 |

## CONFIG-3 (man25) — Controller & Burner
| Trường | $M | Giá trị |
|---|---|---|
| BT/ET read register   | $M6  | 18176 |
| BT setpoint           | $M24 | 0 |
| BT setpoint register  | $M25 | 4135 |
| Modbus slave ID       | $M12 | 1 |
| Modbus baud rate      | $M13 | 57600 |

⚠ Lưu ý đơn vị: một số trường nhiệt độ firmware lưu ×10 (xem CLAUDE.md). Nhãn là lấy
từ render; nghĩa chính xác tra `skills/rang-ca-phe/references/registers-M.md`.
Đây là số đang có trong máy, chưa diễn giải đơn vị.
