---
name: reference-panel-that-coil-link2
description: "⛔ Panel DOP-110WS thật đọc coil {Link2}1@B… SAI cho đèn (luôn 0) và ẩn/hiện (nhấp nháy / sai) — HMIApp không lộ; dùng bit nội bộ $ do macro tính"
metadata:
  node_type: memory
  type: reference
  modified: 2026-10-06T11:24:53.627Z
---

Đo 06/10/2026 trên panel OTL-30A thật (169.254.116.153, firmware runtime 1.0142.4.1), board thật trên bàn, bản thử
`F:\Project\113_HMI\...\thu-nghiem\AP4\thi_nghiem_coil.py` (màn 90, clip `F:\Kho-anh\10_Video\HMI-v28-panel\261006\261006-1746_T-COIL_10s.mp4`):

- **Đèn (2.x) ReadVar = `{Link2}1@Bn` → LUÔN hiện 0**, kể cả coil đang 1 (B11 do macro đặt, B6 do board ghi).
- **Ẩn / hiện VisibleVar = `{Link2}1@Bn` → không tin được**: B5, B10, B14 nhấp nháy 0↔1 liên tục; B13 đứng giá trị SAI.
  Cùng luồng `PollingInvisibleVar` đã làm HMI **sập Sig 11** một lần (mở màn phụ 19).
- **Bit nội bộ `$n.0` do macro tính từ ô word nguồn → ổn định, đúng** (cả đèn lẫn ẩn/hiện).
- HMIApp (mô phỏng trên PC) KHÔNG có lỗi này → mọi bài thử HMIApp đều qua. Phải kiểm trên panel thật.
- Triệu chứng thấy trên màn 2 v28: thẻ Gió/Áp hút trống + chớp; "Profile 0" mất/hiện; chữ nguồn gas nhảy; dải "Locked by controller" chỉ có
  chữ, không có nền che nhãn. Ô Gió trống có từ **v26**.
- Trình dịch macro của bộ MCP chưa có `IF coil == ON`; DIAScreen KHÔNG nhận `IF coil == 1` (Clock Macro Error) → bit nội bộ phải tính từ ô
  word nguồn (vd B10/B11 theo $M47, B5 theo W40023, B13 theo W40015). Coil do BOARD ghi (B1, B2, B6…) chưa có cách chép.
- **Khoá liên động (L46, `kiem_khoa_coil.py`)**: khoá theo `{Link2}1@B11` KHÔNG khoá (macro đặt B11 = 1 mỗi giây) — đèn cũng đọc 0 → nhiều
  khả năng **B11 thật sự = 0: dòng macro v26 `BITON  {Link2}1@B11` (KHÔNG ngoặc) không ghi được trên panel thật**; dòng có ngoặc
  `BITON ({Link2}1@B4)` thì đèn khoá B4 sáng đúng. Khoá theo bit nội bộ `$953.0` khoá đúng. Đèn / khoá đọc coil = giá trị thật; chỉ ẩn/hiện
  theo coil Link2 ra rác. Đang thử B21/B22 ghi hai cách để chốt.
- **CHỐT (T-COIL3, `thi_nghiem_coil3.py` + `kiem_coil3.py`, 06/10 18:25):** B21 (chỉ macro đồng hồ BITON), B22 (chỉ macro nền BITON), B4, B11
  — cả 4: ẩn/hiện thấy "=1" ổn định, **đèn = 0, khoá KHÔNG khoá**. → Giá trị MACRO HMI ghi vào coil `{Link2}B…` (link RTU-slave) KHÔNG tới được
  đèn / khoá liên động trên panel thật, ở cả macro nền lẫn đồng hồ, có ngoặc hay không (bản dịch giống byte). ⛔ AN TOÀN: khoá do HMI tính trên
  coil Link2 (B3 START, B4, B8, B12, B13) KHÔNG có tác dụng trên máy thật — cả v26. Sửa: cờ HMI tự tính phải ở bit nội bộ `$`.
  Coil do BOARD ghi (B1, B2, B6) chưa chứng minh (đang = 0).
- ⛔ Đang nạp thì KHÔNG chụp VNC liên tục — lần nạp đứt "Cannot receive [DATA SIZE]" / DIAScreen "Abnormal SIZE information returned by
  HMI" khi chụp mỗi 10 s; nạp lại không chụp thì qua. Panel tự quay về bản cũ, không hỏng.

Liên quan: [[project-hmi-otl30-v28-ke-hoach]], [[feedback-quay-clip-tu-kiem-hmi]], [[reference-delta-luat-runtime-ap2]].
