# Phiếu thử ở xưởng — bản AP4G (đợt F + G) trên panel thật + board thật không tải

Soạn 07/10/2026 (L47) cho buổi thử ngày 07/10. Panel dự phòng DOP-110WS `169.254.116.153` (đang chạy bản thử **T-COIL3**),
board trên bàn FW-01 v3.13.0-rc1 **enDebug = 1**, cổng debug COM9 (PL2303GT, 57600). Không nối tải.

Mục tiêu: chứng minh trên MÁY THẬT điều HMIApp không chứng minh được —
(1) khoá liên động theo ô gương `$9xx` (L46) khoá thật; (2) macro trên panel đọc đúng W40023 / W40022 do nút / hệ thống ghi;
(3) phần hiển thị đợt G đúng như HMIApp.

## Đã chuẩn bị sẵn (07/10 đêm)

| Thứ | Ở đâu | Ghi chú |
|---|---|---|
| File màn hình để nạp | `thu-nghiem\AP4
ap\AP4G_nap.dpa` | bản sao của `OTL-30A-AI-1006-v28-AP4G.dpa` (commit `f5a9190`) |
| Firmware thử xưởng (debug bật) | `thu-nghiem\AP4
apw\FW01_v3.13.0-rc1_enDebug1_thu-xuong.bin` | = bản board trên bàn đang chạy → **không cần nạp lại board** trừ khi board đang chạy bản khác |
| Firmware giao khách (debug tắt) | `thu-nghiem\AP4
apw\FW01_v3.13.0-rc1_enDebug0_giao-khach.bin` | mã nguồn commit `ca36125`; Flash 40,3 %, RAM 73,0 % (35 860 / 49 152 B) |
| Mô phỏng trọn hệ đã chạy | `thu-nghiem\AP4\kiem_he_thong_g.py` → `he-thong-G\` | HMIApp + AP4G + **board ảo chạy FW-01**, chỉ thao tác chạm: **13/13 đạt**, log firmware 0 lỗi |

Mô phỏng KHÔNG thay được máy thật ở đúng chỗ L46: HMIApp đọc coil Link2 khác panel thật. Các bước B1, B3 của mục 2 vẫn là phép đo chính.

## 0. Chuẩn bị (trước khi nạp)

| # | Việc | Ai | Ghi chú |
|---|---|---|---|
| 0.1 | Chép `OTL-30A-AI-1006-v28-AP4G.dpa` sang `thu-nghiem\AP4\nap\AP4G_nap.dpa` | Claude | DIAScreen **lưu đè** file lúc nạp (L44) — nạp từ bản sao |
| 0.2 | Sao lưu bản panel đang chạy (T-COIL3) | Claude | như `sao-luu-panel-truoc-AP4E\` |
| 0.3 | **Đổi mật khẩu** PLC, VNC, eRemote, web, Lua trong DIAScreen trên `AP4G_nap.dpa` | **Chủ máy** | sửa bằng tay trong DIAScreen để bảng `NETAPP` (bản mã hoá) khớp. VNC chuẩn chỉ dùng 8 ký tự đầu |
| 0.4 | Đặt `$env:OTL_PANEL_MK` = mật khẩu VNC mới, sửa tệp `nap\panel_OTL30A.vnc` | Chủ máy / Claude | các script chụp / chạm đọc mật khẩu từ biến này (`panel_mk.py`) |
| 0.5 | (Tuỳ) Tick **nút chức năng** cho bảng 9.2 màn 10 trong DIAScreen, lưu sang tên khác | **Chủ máy** | chỉ để em học cấu trúc `FunctionKeyPartID` — không nạp bản này |

## 1. Nạp

`python nap_panel.py mo <AP4G_nap.dpa>` → `python nap_panel.py tai` (USB). **Không chụp VNC lúc đang nạp.** Nạp xong: panel tự khởi động lại.

## 2. Thử tự động — `python kiem_panel_g.py` (chủ máy đứng xem, không chạm panel lúc chạy)

| Bước | Script làm | Đạt khi |
|---|---|---|
| B0 | đọc `$920…$941` qua Modbus TCP, chụp màn 2 | đọc được |
| B1 | chạm nút chế độ, chạm OK hộp báo | `$925` (B5) và `$928` (B8) đổi theo W40023 trong ≤ 3 s — **macro panel đọc được W40023 nút vừa ghi** |
| B2 | ở RANG TỰ ĐỘNG chưa nạp hồ sơ: chạm START | `$923` = 1, ổ khoá trên nút, chạm không bắt đầu mẻ (vùng nút không đổi). Lỡ bắt đầu thì script chạm lại để dừng |
| B1b | đổi lại chế độ cũ | như B1 |
| B3 | chạm Cài đặt, rồi Vận hành | `$940` = 1 trong ≤ 3 s và mục Cài đặt tối; về Vận hành thì `$940` = 0, mục sáng — **macro đọc được W40022** |
| B4 | mở màn 23 | `$991` = 0 thì ô xác nhận là thẻ "Không có cảnh báo…", không có chữ đỏ |
| B5 | chụp màn 10, màn 1 | soi bằng mắt |

Kết quả: `thu-nghiem\AP4\panel-G\ket-qua.json` + ảnh. **Bước nào LOI thì dừng, xem ảnh, KHÔNG nạp bản này cho khách.**

## 3. Thử tay (chủ máy bấm, Claude ghi kết quả qua ảnh VNC + debug COM9)

| # | Thao tác | Mong đợi | Ô gương |
|---|---|---|---|
| 3.1 | Màn hồ sơ: chọn hồ sơ, bật RANG TỰ ĐỘNG | ô nhiệt nạp khoá (biển cấm), chạm không mở bàn phím | `$928` |
| 3.2 | Bấm Bắt đầu mẻ trên bàn / app (board không tải) để có mẻ | nút chế độ khoá ("Đang có mẻ" + ổ khoá); nút Xoá hồ sơ khoá | `$932`, `$924` |
| 3.3 | Mẻ tự động đã nạp (W40015 = 2) | hai nút ± gas và ô cài gas khoá; trống / gió KHÔNG khoá | `$933` |
| 3.4 | Board báo khoá (B6) | dải "Bộ điều khiển đang khoá" phủ Quạt làm nguội + Tay đảo, hai nút không bấm được | B6 (coil board) |
| 3.5 | Công tắc PC control (B2 = 1) | ô nhiệt độ đích + nút ± màn 14 khoá | B2 (coil board) |
| 3.6 | Màn 2 khi rảnh / khi khoá / khi đang mẻ | giữa nút chế độ: ⇄ / ổ khoá; giữa START: ▶ / ổ khoá / ■ | `$923`, `$932` |
| 3.7 | Đổi ngôn ngữ VI | màn 10 tiêu đề "Giờ", "Ngày"; dòng "# = ngoài dải cho phép" ở màn cài đặt | — |

Ô gương đọc trực tiếp lúc thử: `python -c "import kiem_panel_g as k; print(k.guong())"` (trong thư mục `thu-nghiem\AP4`).

## 4. Sau thử

| # | Việc | Ghi chú |
|---|---|---|
| 4.1 | `python quay_clip.py man2_AP4G 10` — quay 10 s màn chính, tự soi | MP4 vào `F:\Kho-anh\10_Video\HMI-v28-panel\` |
| 4.2 | `python soak_panel.py 45` — chạy lâu bắt lại lỗi Sig 11 (L44) | nhật ký `panel\soak\` |
| 4.3 | Ghi kết quả vào báo cáo §16, `trang-thai.json`, nhật ký; commit | |
| 4.4 | Panel: để AP4G hay nạp lại bản chính — chủ máy quyết | bản T-COIL3 KHÔNG được để lại |
| 4.5 | Board: bản giao khách phải **enDebug = 0** (repo đã 0; board đang chạy bản build riêng = 1) | |

## 5. Nếu B1 hoặc B3 trượt (macro panel không đọc được ô Link2 do nút / hệ thống ghi)

Đó là cùng loại lỗi L46 nhưng ở chiều ĐỌC của macro. Khi đó: ghi ảnh + giá trị `$9xx`, KHÔNG sửa tại chỗ; về nhà dựng thí nghiệm
riêng (như T-COIL) trước khi đổi thiết kế. Khoá START / chế độ / gas (L46) phụ thuộc macro nền đọc W40001, W40023, W40015 — B1 trượt
nghĩa là cả khoá L46 cũng không chạy đúng trên máy thật.
