---
name: project-mo-phong-hmi-binary
description: "Mô phỏng HMI Delta THẬT (HMIApp.exe) + board ảo firmware + soát CHÍNH XÁC ĐIỂM ẢNH dpa_exact (X1–X10, cả VI) — dựng 02–03/10/2026"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-02T16:33:43.923Z
---

Dựng 02/10/2026 theo yêu cầu "mô phỏng ở cấp độ binary, toàn quyền thao tác, kết nối như máy rang thật".
Chi tiết kỹ thuật đầy đủ (định dạng, mã lệnh, bẫy): skill `dopsoft-dpa` → `references/mo-phong-hmiapp.md`.

- **Bộ HMI**: `F:\Project\112_Quanly\mcp-dpa\emu\` — `dia_compile.py` (biên dịch .dpa bằng DIAScreen qua
  WM_COMMAND), `otl_emu.py` (Emu/LinkClient/TcpMaster: chụp, chạm, đọc-ghi W/B/$M), `run_system.py`
  (trọn hệ), `probe_interlock.py`, `emu_debug.py` (trình gỡ lỗi tự viết), `shim/` (DLL đệm, `build.py`).
- **Board ảo**: `F:\Project\100_OTL_06ALS - CMS - Cacao\tools\fw_sim\` — biên dịch `src/main.cpp` + `include/`
  bằng `python -m ziglang c++` (đã cài pip ziglang 0.16 ngày 02/10) → `out\otl_fw_sim.exe`. CHƯA COMMIT.
- $M mặc định cho mô phỏng: `emu\m_profile_30kg.json` — **GIÁ TRỊ GIẢ ĐỊNH**, chưa phải số panel thật.

**Why:** chủ máy ở nhà, không VNC; cần thấy HMI thật chạy (không phải ảnh tự vẽ của dpa_preview)
và thấy firmware tương tác với HMI.

**How to apply:** sửa .dpa xong → `dia_compile.py` → `run_system.py`/`probe_interlock.py` để kiểm bằng
runtime thật trước khi báo xong. Khi HMIApp sập: `emu_debug.py` (đừng đoán). Liên quan
[[project-ban-giao-otl30-0210]], [[project_hmi_soat_loi_truc_tuyen]], [[feedback-khong-tu-bam-chuot-phim]].

Kết quả đo 02/10 (bản v23): **B6=1 → biển cấm** Loader/Drum+Air/Mixer/Cooling; B2=1 → biển cấm PC Control/
Switch to AUTO; firmware ghi coil 5 trúng đúng B6 ⇒ `rwHMICoil()` ép B6=1 đang KHOÁ cụm nút (trái ghi chú
bàn giao). Chạy trọn hệ cũng thấy Mixer/Cooling hàng dưới mang biển cấm.

## 03/10/2026 — soát chính xác điểm ảnh (MCP nhóm chinh-xac + mo-phong, 231 công cụ, test_v7 14/14)
- Quy trình: `dpa_build` → `dpa_exact_lint` **lang 0 VÀ 1** (+ `value_ranges` dải thật) → `emu_*` ghi giá trị
  thật SAU khi đổi màn (macro mở màn reset thanh ghi) → xem ảnh. Bản VI lộ 13 lỗi mà EN không có.
- Bẫy đã đo: ô số hiện = thô×**GainValue**/10^DotNum (chỉ đổi DotNum là sai); Style 3/32768 không vẽ mặt;
  ảnh đặt tại PictureCoordX/Y, IMG lưu ảnh đã thu phóng; **khoá CRC = MTIME gzip của HMI.cin = 4 byte cuối
  HMI.IMG** (sửa cin phải `dpa_cin.save_cin`); DefaultLanguage=1 trong cin vẫn bị runtime đặt lại 0 — chưa chụp VI được.
- Kết quả: v24 hết lỗi thật ở cả EN/VI, chỉ còn X7 W40085 chờ quyết — xem [[project_hmi_soat_loi_truc_tuyen]].
- **$M nhớ qua tắt/bật** (Thành yêu cầu 03/10): `emu\state\<máy>\MM.db`; công cụ `emu_state`; `emu_start` m_profile "auto".
  Test phải dùng `state` riêng (đã lỡ ghi số thử vào máy thật rồi xoá). MCP `dpa` 232 công cụ, test_v7 23/23.
- **So A/B firmware** không đụng repo: `OTL_FW_SRC` + `OTL_FW_OUT` (build.py), `OTL_FW_EXE` (run_system). 03/10 đã dùng để
  chứng minh bản vá khoá 02/10 sai chiều → xem [[project-ban-giao-otl30-0210]].
