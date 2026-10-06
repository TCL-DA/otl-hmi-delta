# Biên bản thử nghiệm T-USER — tên và cấp người đăng nhập

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.12 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Có địa chỉ hoặc biến hệ thống chứa tên và cấp người đăng nhập để hiện lên màn không? |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Hiện đúng tên ở chỗ hiển thị người dùng |
| **Kết luận** | **✅ Làm được bằng biến hệ thống của macro (`CurrentUserLevel`, `ACCOUNT`). Lua không làm được.** |
| Mức bằng chứng | E3 cho nhánh chưa đăng nhập ("Default user") · E2 cho nhánh có tài khoản thật (theo project của Sáng) |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-USER.dpa` `8b170d692b04c285`, `OTL30A-T-USER2.dpa` `920035145ee96749`, `OTL30A-T-USER3.dpa` `7e0c36d5c5234696` |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `chay_T.py USER USER2 USER3` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.10); đã đối chiếu 3 file JSON và soi lại ảnh ghi "đã soi" |

## 1. Mục tiêu

K02 (tên người đăng nhập trên dải trạng thái) xếp 🔷: binary có `UserLoginInfoManager` nhưng chưa biết lấy tên qua đường nào.

## 2. Cách làm và số đo

| Bản | Cách | Kết quả |
|---|---|---|
| USER | Lua gọi `account.GetCurrentLogin()` theo nhịp; ghi cấp vào W40057 (cấp 1, 2, 3 dịch trái 8 bit) | Lua có chạy (ô đếm nhịp 15 → 57). Hàm luôn trả cấp 0, tên rỗng. Ghi W40057 = 256 / 512 / 768 không đổi cấp. Chạm "TOUCH TO LOGIN" ở màn 15 → hộp đăng nhập gồm Account + Password |
| USER2 | Lua `account.Add` rồi `account.Login` | Trả 65382 và 65376 (mã lỗi). Lua không tạo và không đăng nhập tài khoản được |
| USER3 | Macro `if CurrentUserLevel == 0 → FILLASC($960, "Default user") else BMOV($960, ACCOUNT, 20)`; ô chữ 5.2 đọc `$960` | `$960` = "Default user"; màn 2 hiện "Default user" cạnh nút chế độ |

Chỗ số liệu phải đọc cho đúng: `ket-qua_user3.json` ghi `o_hien_ten_co_muc=false`. Script đo tìm điểm tối, trong khi bản thử để chữ màu trắng trên nền xám nhạt. Ảnh `user3_zoom_o-ten.png` (đã soi) đọc được "Default user".

## 3. Bằng chứng

- `T-USER\ket-qua.json`, `ket-qua_user2.json`, `ket-qua_user3.json`
- `T-USER\user3_zoom_o-ten.png` (đã soi), `user3_man2.png` (đã soi), `man15_dang-nhap.png`, `man15_sau-khi-cham-LOGIN.png`, `user2_man2.png`

## 4. Kết luận

✅ Tên và cấp người đăng nhập lấy được bằng biến hệ thống của macro, đưa ra ô chữ 5.2. Không dùng Lua cho việc này.

## 5. Ảnh hưởng tới kế hoạch

- K02: 🔷 → ✅.
- Dải trạng thái v28 hiện người dùng bằng macro + ô chữ 5.2.
- Không cần ĐNTĐ.

## 6. Giới hạn

Nhánh `BMOV($960, ACCOUNT, 20)` chưa chạy với tài khoản thật. Kiểm ở AP2 khi có bảng tài khoản.
