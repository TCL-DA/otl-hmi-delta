---
name: reference-delta-history-kich-bit-va-macro-chia
description: "Delta .dpa đo 08/10/2026: bộ ghi History kích 1 dòng theo bit = Trigger<nn>=1 + DataSamplingVar<nn>; macro chia số thực, cắt khi gán; trend không vẽ chấm; Modbus TCP chỉ mở $0..$1023"
metadata:
  node_type: memory
  type: reference
  modified: 2026-10-08T01:53:09.843Z
---

Đo trên HMIApp 08/10/2026 (bản thử T-B16/17/18 từ AP4I, `thu-nghiem/AP4/thi_nghiem_b1[678]*.py`):

- **History kích theo bit:** `Trigger<nn>=1` + `DataSamplingVar<nn>=$720.0` → ghi **1 dòng mỗi sườn lên** (giữ bit 6 s vẫn 1 dòng).
  `TimerVar<nn>` = bit thì **không ghi gì**. Bộ ghi mới = chép khối `ReadLink02…CSVTitleRow02`, đổi hậu tố 02→03
  (trừ khoá `ColumnXxxNN` là số cột), `HistoryCount=3`. Cột CSV: `ColumnLenNN` = độ dài UTF-16 + 2 byte null; cột rỗng Len=2.
- **Macro Delta chia SỐ THỰC** trong biểu thức (77/60*100 = 128), chỉ **cắt phần lẻ khi gán** vào word → muốn chia nguyên
  phải gán vào ô trung gian trước (`$738 = $616 / 60`). Lợi: (Drop−FCs)*100/(Drop/10) không tràn 16 bit.
- **Đồ thị 9.1 `CurveStyle`:** 0 = đường, 1 = bậc thang, 2…5 = **không vẽ**. Không có kiểu chấm. Giá trị ngoài
  `LineCurveMin/Max` bị kéo về mép (không bỏ điểm) → không dùng dải để giấu số 0.
- **Modbus TCP server của HMI OTL-30A chỉ mở $0…$1023 (4x 1…1024) và $M0…** — ghi $1200 báo ngoại lệ 2. Ô mới cho web/test phải nằm trong dải.
- Vùng $720…$738 dùng cho nhật ký mẻ T-B18 (bản thử, chưa phát hành); $96x đã có ô hiển thị.
- **Lớp chạm phủ ẩn/hiện (T-ACC-09):** nút phủ lên nút khác, `VisibleVar` = bit — hiện thì nhận chạm, **ẩn thì chạm xuyên xuống
  nút dưới**. `VisibleCondition=1` = hiện khi bit 0. Nút đi-màn (1.10) **không có khoá `VisibleVar`** → chép rồi `kit.chen_khoa`.
- **Tài khoản (T-ACC-00…02, 08/10):** `Level` thực thi trên HMIApp nhưng chặn im lặng; `LevelPrompt=1` chỉ chồng ổ khoá vàng
  (không mở hộp đăng nhập); `CyberSecurity=1` làm DIAScreen chặn biên dịch khi mật khẩu VNC mặc định; hộp Login bắt buộc tên,
  "Security Login" = chỉ mật khẩu, 12345678 bị từ chối; Lua `account.GetPassword` trả mật khẩu rõ. Panel chỉ giữ MỘT phiên đăng nhập.

Liên quan: [[project-dem-0710-20-viec]] · [[reference-delta-luat-runtime-ap2]]
