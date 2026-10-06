# Báo cáo gói FW-01 — firmware khẩn (v3.13.0-rc1)

| | |
|---|---|
| Ngày | 04/10/2026 |
| Lệnh | L14 "làm hết, làm đi" |
| Trạng thái | **Làm xong phần mã + thử trên mô phỏng. CHƯA nạp board, CHƯA commit, CHƯA thử trên máy thật.** Chờ chủ máy duyệt. |
| Mức bằng chứng cao nhất | E3 (firmware thật chạy trên board ảo + HMIApp thật). Chưa có E4/E5. |
| Bản ứng viên | `F:\Project\112_Quanly\43_Update_CMS_26\041026\` |

---

## 1. Kết quả

- Sau khi sửa, mã **414** ("chờ lửa quá lâu — đã cắt gas, huỷ mẻ") và cả khối 401–430 đi tới được HMI. Bản cũ chặn mọi mã từ 413 trở lên.
- Mã nghiêm trọng được ghi lên HMI trước mã thường, không bị rơi khi hàng đợi đầy, và đứng yên 3 giây.
- RAM và Flash gần như không đổi: Flash +124 B (40,3 %), RAM −4 B (73,0 %).
- **Firmware một mình chưa đủ:** HMI v26/v27 chưa có dòng cảnh báo cho 15 mã (45–50, 413–421), nên chữ chưa hiện. Phải thêm 15 dòng vào HMI (PH-03).
- **Hai nhận định trong hồ sơ phải đính chính** (PH-01, PH-02): mã 413 "báo cháy" không được phát trong cấu hình máy này; và bản đã giao khách Ba Lan có cờ `$M53` = 1.

## 2. Đã sửa gì

| File | Thay đổi |
|---|---|
| `include/MachineStatus.h` | Bộ lọc: cho qua 48–50 và cả khối 401–430 (trước: 401–412). Hàng đợi: đổi sang mảng tuyến tính; mã nghiêm trọng (401–430) được ghi trước, giữ đúng thứ tự phát; hàng đợi đầy thì bỏ mã thường cũ nhất; mã nghiêm trọng đang chờ không xếp trùng; mã nghiêm trọng đứng 3000 ms trước khi mã kế ghi đè. Mã thường giữ nguyên nếp cũ (1000 ms, không gộp). |
| `include/Define.h` | `enDebug = 0` (trả về như bản commit). |
| `include/Config.h` | Bọc `MACHINE_HAS_AUTO_ESCAPE_SWITCH` bằng `#ifndef` để ghi đè lúc build; mặc định vẫn 0. Thêm ghi chú phiên bản v3.13.0 ở đầu file. |
| `tools/fw_sim/test_stt_queue.py` | Mới: test trên PC cho bộ lọc và hàng đợi (viết trước khi sửa mã). |
| Chiều khoá B2/B6 | Không sửa thêm: bản sửa 03/10 đã có sẵn trong cây mã, nay đi vào bản build. |

Trước khi sửa đã sao lưu: `F:\Project\112_Quanly\_backup\261004_FW-01_truoc-khi-sua\` (5 file `.h`, bản vá so với commit `9581e14`, bản build mốc gốc).

Mã băm sau khi sửa (16 ký tự đầu SHA-256): `MachineStatus.h` `7e5d38a431015040` · `Define.h` `0b4854c2e05bf218` · `Config.h` `d0dfb1db0217d4bd`.

## 3. Bằng chứng

| Mức | Việc | Kết quả | File |
|---|---|---|---|
| Test PC | Viết test trước, chạy trên mã cũ | 7 mục hỏng đúng dự kiến (mã 413+ bị chặn, không ưu tiên, mã nghiêm trọng bị rơi) | — |
| Test PC | Chạy trên mã mới | **15/15 đạt.** Có mục so từng mã 0–1000 với bộ lọc của bản commit: chỉ 48–50 và 401–430 đổi | `tools\fw_sim\test_stt_queue.py` |
| Build | 3 bản: mốc gốc, FW-01 cho HMI cũ, FW-01 cho HMI có ô `$M53` | Không lỗi. Mốc gốc dựng lại trùng mã băm bản build 03/10 (`10798469…`) | `_backup\…\build\*.log` |
| Kích thước | Mốc gốc → FW-01 (HMI cũ) | Flash 105.500 → 105.624 B; RAM 35.864 → 35.860 B (của 49.152 B = 73,0 %) | như trên |
| E3 | Kịch bản B: bắt đầu rang, lửa không lên, hết 60 s | Mốc gốc: HMI nhận 410. FW-01: 410, sau 3,1 s nhận 414. Cả hai: START về 0, gas tắt | `fw-01\board-ao\mocgoc_B`, `fw01_B` |
| E3 | Như trên, chụp dòng trạng thái màn 1 | HMI thử có 15 dòng: hiện "410 …" rồi "414 - No flame within ignition time - gas shut off, batch cancelled" (đỏ). HMI v27: hiện và giữ "410 …" như trước | `fw-01\board-ao\to_dong-trang-thai_FW-01.png` |
| E3 | Kịch bản N: rang bình thường 68 s rồi STOP | Dãy mã giống hệt mốc gốc (0 2 302 305 308 3 52 55 163 164). B2 = 0 lúc nghỉ, 1 lúc rang, 0 sau STOP | `fw-01\board-ao\mocgoc_N`, `fw01_N` |
| E3 | `enDebug` | Log board ảo của FW-01 không còn dòng debug | `tools\fw_sim\log\` |
| E3 | Đo HMI cần mã đứng bao lâu | 0,3 / 0,6 / 1,0 s: không ghi nhận. 1,2 / 1,5 / 2,0 / 3,0 s: ghi nhận | `thu-nghiem\T-ALM_thoi-gian-ghi-nhan\` |

**Chưa kiểm:** panel thật và máy thật (E4, E5); tình huống phát mã 415–421 và 417 (chỉ kiểm ở mức hàng đợi); mã 413, 48, 49, 50 (không phát trong cấu hình này).

## 4. Ba lựa chọn em đã làm trong phạm vi gói — anh cần biết

1. **Mở cả khối 401–430**, không chỉ 413–421. Lý do: lỗi gốc là dải lọc không được nới khi thêm mã mới; mở cả khối thì mã nghiêm trọng thêm sau này không bị chặn lặp lại.
2. **Giữ mã nghiêm trọng 3 giây.** Không có trong mô tả gói ban đầu. Em thêm sau khi đo thấy HMI bỏ sót mã chỉ đứng 1,0 s: không có luật này thì 410 bị 414 ghi đè sau 1 s và HMI cũ sẽ không hiện gì — tức là thụt lùi so với bản cũ.
3. **Không đổi cờ `$M53` mặc định.** Panel hiện chạy HMI chưa có ô gạt; bật cờ lên thì máy ngừng tự xả khay. Thay vào đó em build sẵn hai bản, chọn theo HMI đang chạy trên panel.

## 5. Phát hiện khi thi công — ghi nhận, không sửa (Q4)

| Mã | Mức | Nội dung | Bằng chứng | Đề xuất xử lý |
|---|---|---|---|---|
| PH-01 | Sửa hồ sơ | F-01 viết "mã 413 báo cháy có phát". Với cấu hình M03 (`PREHEAT_USE_PID = 1`) file `Preheat.h` không được biên dịch, nên 413, 48, 49, 50 **không bao giờ phát**. Bản đã giao 080926 và 100926 cũng dùng làm nóng PID. Mã bị lọc thật sự có phát là 414–421 | `Program.h:1-5`; `Config.h:301`; `43_Update_CMS_26\100926\Config.h:284` | Sửa câu chữ F-01, F12 trong hồ sơ: bỏ "báo cháy" làm tiêu đề, nêu 414 và 417 |
| PH-02 | Sửa hồ sơ | F-03 viết cờ `$M53` = 0 là nguyên nhân phàn nàn B4 của khách Ba Lan. Bản giao khách có cờ = 1. Cờ = 0 chỉ đúng với máy M03. Nguyên nhân B4 chưa rõ | `43_Update_CMS_26\100926\Config.h:598` | AP0b tìm nguyên nhân B4 trên HMI của khách |
| PH-03 | Chặn phát hành riêng lẻ | HMI v26/v27 thiếu dòng cảnh báo cho 15 mã: 45–50, 413–421. Đủ 275 dòng cho 275 mã còn lại | `script\ma_chu.py` | Thêm 15 dòng (R-ALM-04). Cân nhắc làm sớm một bản HMI vá riêng, không chờ v28 |
| PH-04 | Ghi nhận | Bảng cảnh báo HMI chỉ ghi nhận mã đứng từ khoảng 1,2 s. Firmware ghi mã thường cách nhau 1,0 s, nên mã thường trong chuỗi dồn dập có thể bị bỏ sót. FW-01 chỉ xử lý mã nghiêm trọng | `thu-nghiem\T-ALM_thoi-gian-ghi-nhan\` | FW-02: cân nhắc nâng nhịp mã thường lên 1,5 s; đo lại trên panel thật |
| PH-05 | Ghi nhận | Màn 1 chỉ hiện một dòng cảnh báo mới nhất. Mã nghiêm trọng bị mã thường kế tiếp đẩy khỏi tầm nhìn sau vài giây | Ảnh `to_dong-trang-thai` | Chỉ báo cảnh báo bền (R-ALM-02) nên làm trong v28 thay vì v28.1 |
| PH-06 | Ghi nhận | Kiểu làm nóng cũ: cắt lửa do RoR thì bộ xử lý báo nhầm nguyên nhân 264 "ET vượt 350 °C". Ngưỡng 413 thực tế là 50 °C/phút, không phải 500 như ghi chú | `Program.h:1699-1704`; `Preheat.h:168`; `Program.h:184-188` | Sửa khi còn dùng `PREHEAT_USE_PID = 0` |
| PH-07 | Công cụ | `dpa_alarm_add` từ chối project này (thiếu `AlarmGroup`) và không đặt giá trị kích hoạt | `t_alarm_macro.py:18-27, 95-112` | AP4 dùng script riêng theo mẫu `thu-nghiem\build_T-ALM15.py` |
| PH-08 | Máy ảo | Bộ cài đặt giả định ghi `$M23 = 200`; firmware đọc ô này theo thang ×10 nên rang thường đứng im, gas tắt | `Modbus_Master.h:256`; `m_profile_30kg.json` | Sửa thành 2000 |
| PH-09 | Ghi nhận | Mất lửa lúc làm nóng PID: HMI chỉ nhận mã 164, không có mã riêng; trong 20 s thử không thấy mồi lại | `fw-01\board-ao\fw01_AC` | AP0b đọc `Preheat_PID.h` |
| PH-10 | Ghi nhận | Sau khi dòng 401 hiện, ghi lại mã 21 trong 4 s có lần không đưa 21 lên dòng mới nhất | `to_dong-trang-thai.png` (hàng 1,5 s) | Thử kỹ ở T-ALM của AP0 |
| PH-11 | Tài liệu repo | `CLAUDE.md` và skill `memory-check`, `release-check` ghi RAM 20 KB; PlatformIO báo 49.152 B | Log build | Sửa tài liệu khi chủ máy cho |

## 6. Còn lại — cần lệnh của anh

1. **Nạp board:** chưa làm. Chọn file theo HMI đang chạy trên panel (xem README trong thư mục bản ứng viên).
2. **Commit:** chưa làm. Cây mã đang có thay đổi chưa commit ở `Config.h`, `Define.h`, `MachineStatus.h`, `Modbus_Master.h` và file test mới.
3. **HMI có 15 dòng cảnh báo:** cần quyết làm bản vá riêng hay chờ v28.
4. **Codex soát chéo** phần sửa `MachineStatus.h` (KT3).

## 7. Tái lập

```
python tools\fw_sim\test_stt_queue.py                                   # test PC
powershell -File ...\script\fw01_build2.ps1                             # 3 bản build + kích thước
python ...\script\fw01_thu_board_ao.py <exe board ảo> <nhãn> B|N [build HMI]
python ...\script\ma_chu.py <file.dpa>                                  # mã firmware ↔ chữ HMI
python ...\thu-nghiem\build_T-ALM15.py                                  # HMI thử có 15 dòng
python ...\thu-nghiem\do_thoi_gian_ghi_nhan.py <build HMI> <thư mục ra> # HMI cần mã đứng bao lâu
```
