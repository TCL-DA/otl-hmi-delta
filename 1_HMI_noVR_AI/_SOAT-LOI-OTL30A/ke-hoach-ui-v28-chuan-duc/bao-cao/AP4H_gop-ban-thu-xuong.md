# AP4 đợt H (L48) — gộp bản thử xưởng 07/10 vào bản phát hành

Ngày 07/10/2026. Lệnh: chủ máy chọn "Sửa bộ gác + dựng AP4H đủ". Gói kiểm `AP4b` (mục gói AP4 vẫn hiệu lực).

## 1. Bản ra

| Bản | Mã băm | Ghi chú |
|---|---|---|
| `OTL-30A-AI-1007-v28-AP4H.dpa` | xem `thu-nghiem/AP4/dung_AP4H.json` | dựng bằng `_script/ui_g4h.py dung` (chuỗi A→…→G→H) |
| `thu-nghiem/AP4/nap/T-B10_nap.dpa` | `84a4684bde39ac97` | = T-B9 + Lua sửa `pcall` (`ui_g4h.py tb10`) — bản để nạp panel thử |

Firmware đi kèm: repo firmware commit `51eba14` (W40044…49, W40058, guard ghi Modbus 10 ms).

## 2. Nội dung đợt H

| Mục | Từ bản thử | Việc |
|---|---|---|
| H1 | T-B6 | bỏ khoá `{Link2}1@B6` trên 14 nút (Mixer W40004, Cooling W40005, màn 1 W40003/W40006) |
| H2 | T-B3 | **xoá** 16 đèn "Locked by controller" đọc B6 (T-B3 chỉ đổi sang `$943.0` luôn 0) — ĐNTĐ-69 |
| H3, H4 | T-B1, T-B2 | bộ ghi 1: điều kiện `$942.0`, 9000 ms (~25 phút/khung); đồ thị 2:77 + 21:11 trục 0–400, MainScale 9 |
| H5 | T-B4/T-B5 | dòng "RoR max x / y s" màn 2, nPartsID 404…408; hạ từ y 128 xuống **y 131** cho khỏi lấn 1 px dải 40 px của đồ thị (ĐNTĐ-09), thẳng hàng chú giải |
| H6 | T-B4…T-B9 | macro đồng hồ nối cuối: `$942`, `$600…$618`, `$620…$626` |
| H7 | T-B7U | bộ ghi 2 ra USB (chép nguyên khối `[History]` của T-B9) |
| H8 | T-B8L/T-B9 + L48 | Lua thẻ nhớ (khối `[LuaData]` = T-B10) |

## 3. Bộ gác (thư viện đổi — có lệnh L48)

- Luật mới `muc_cau_hinh`: mục cấu hình ngoài màn chỉ được đổi thành ĐÚNG khối có mã băm khai, và khối đó phải lấy từ bản thử ghim mã băm (`tep_mau` + `sha256_16`). Mục HIS-L48 (T-B9), LUA-L48 (T-B10).
- Sửa lỗ cũ (PH-112): điều kiện xoá "bản sao còn nguyên" đọc mục `doi_phan_tu` của mọi gói → mục AP4b lọt xuống khi kiểm AP3 (ca ĐNTĐ-18 báo LỖI). Nay lọc theo gói đang kiểm.
- Mục cho phép: `script/sua_cho_phep_l48.py` (KHOA-L48, TRUC-L48, DOCK-04e/f-L48, C-DT-01-L48, W40044/45, DH-L48, HIS-L48, LUA-L48).
- KHOA-L48 đảo quyết định DOCK-01b (L22: "hai lệnh luôn theo khoá B6"), theo lời chủ máy ở xưởng: "không nên khoá các nút".

## 4. Kết quả

| Phép kiểm | Kết quả |
|---|---|
| Bộ gác AP4H (gói AP4b) | 0 chức năng · 0 kiểu · 1082 đổi được phép |
| `test_v28.py don-vi` (thêm `don_vi_l48`: 11 ca đúng/phá) | 337/337 (lượt trước sửa PH-112: 336/337) |
| HMIApp `kiem_h.py H` | 13/13 |
| Ca phá `kiem_h.py T-B9_nap.dpa` | bắt được Lua chết (`$515 = 0`, `$509 = 0`); thanh lỗi xám 20 994 điểm (AP4H: 928) |

## 5. Phát hiện

- **PH-111 (lỗi thật, đã sửa):** Lua T-B8L/T-B9 gọi `pcall` — HMIApp không có `pcall` → "Main.lua:49: attempt to call a nil value (global 'pcall')", Lua chết ngay, hộp Error đè màn (chủ máy chụp 16:23). Bài đo "Lua còn sống" lượt đầu chỉ xem HMI còn đổi màn nên báo ĐẠT sai (`$509 = 0`). Sửa: `local thu = pcall or function(f, ...) f(...) return true end`; `$515` = 1 có pcall / 2 không. Bài đo nay đòi `$515 ≠ 0` và không có hộp lỗi (cả khi HMIApp thu hộp xuống đáy màn).
  **Chưa biết panel thật có `pcall` không.** Ghi chép cũ "os.date làm sập Lua (pcall không đỡ)" có thể chính là lỗi này. Nạp T-B10 rồi đọc `$515` qua web là biết.
- **PH-112:** lỗ lọc gói ở điều kiện xoá (mục 3).
- **ĐNTĐ-69:** xoá 16 đèn khoá B6 thay vì giữ `$943.0` — cùng hình trên panel, hết phần tử chết, khỏi nới luật che PH-61 / địa chỉ PH-63 cho một bit luôn 0. Claude tự quyết theo hướng chủ máy đã chốt (bỏ khoá); muốn giữ như T-B3 thì báo.

## 6. Còn lại

- Nạp **T-B10** lên panel (cần chủ máy ở xưởng): đọc `$515`, `$509`, chạy 1 mẻ, kéo mẻ từ thẻ nhớ về web. Đạt rồi mới nạp AP4H.
- Câu hỏi chủ máy 07/10: giản đồ tự thu phóng — xem tin nhắn trả lời (trục thời gian có khoá `XZoomInVar/OutVar/ResetVar`, chưa thử trên DOP-110WS; trục Y tự co giãn theo dữ liệu chưa thấy cách).
