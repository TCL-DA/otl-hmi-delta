# Báo cáo cổng G2 — thư viện thành phần AP2 (HMI OTL-30A v28)

| | |
|---|---|
| Gói · cổng | AP2 · G2 (Codex review thư viện + bộ gác) |
| Ngày | 05/10/2026 |
| Trạng thái | **Chờ Codex review và chờ chủ máy quyết ĐNTĐ-15, 16, 17.** AP2 dừng ở đây. |
| Lệnh | L19 "làm AP2" · L20 "Cho sửa, làm tiếp AP2" (sau lỗi chặn PH-39) · "cứ làm tiếp đi nhé" |
| Nguồn | v26 `7351ef51786ad029` — không đổi. Mốc gốc Rev 5 và mốc thiết kế G1: B0 kiểm lại 05/10, 33/33 mã băm khớp |
| Mức bằng chứng | E2: cấu trúc file và bộ gác. E3: DIAScreen 1.8 biên dịch và HMIApp trên PC. **Chưa có E4 (panel thật).** |
| File thật bị sửa | Không. v26, v27, `ui_kit.py`, `ui_parts.py` (v27), `v28_layout.py`, token, icon, mockup giữ nguyên |
| Tiến trình còn chạy | Không có DIAScreen, HMIApp, board ảo |

---

## 1. Kết luận

1. Thư viện v28 làm đủ 6 bước của sổ tay AP2 và test xanh: **đơn vị 58/58 · dựng 8/8 · biên dịch 9/9 · chạy HMIApp 17/17**.
2. Lỗi chặn PH-39 đã đóng bằng số đo. Đèn kiểu bit đọc được coil của link; đèn kiểu word đọc word; lệch kiểu thì DIAScreen không dịch. Link Modbus RTU (Slave) không có địa chỉ bit-trong-word.
3. Lần chạy thật đầu tiên lộ 6 loại lỗi hiển thị mà cách kiểm bằng PIL không thấy: dải nền đỏ sau chữ, nhãn ngắt giữa từ, chữ chạm viền nút. Em đã đo nguyên nhân bằng 3 thí nghiệm rồi sửa trong thư viện. Bộ gác có thêm 7 luật. Bộ test giờ đo lề mực thật của mọi chữ trên ảnh HMIApp, cả tiếng Anh và tiếng Việt.
4. Phát hiện ảnh hưởng tới hồ sơ: cách vẽ chữ tĩnh mà R-TXT-02 quy định (ảnh chữ) **không khử răng cưa cho chữ kiểu thường**, rộng hơn mockup 7–10 % và không dùng được Arial Narrow. Chữ tĩnh vẽ lúc chạy đạt cả ba trên HMIApp. Thư viện hỗ trợ cả hai cách; hai bản thử dựng theo hai cách để anh so (mục 4).
5. Anh cần quyết 3 việc ở mục 6. Em đề nghị: ĐNTĐ-15 phương án A, ĐNTĐ-16 phương án A, ĐNTĐ-17 duyệt cả 5.
6. Codex review theo mục 7. Em đã ghi sẵn 9 điểm yếu em biết.
7. Chưa kiểm trên panel thật. AP3 cần lệnh riêng.

## 2. Sản phẩm

| Sản phẩm | File | Mã băm | Dòng |
|---|---|---|---|
| Kit v2 | `_script\ui_kit_v28.py` | `62183c74535fc857` | 700 |
| Thư viện thành phần | `_script\ui_parts_v28.py` | `b9c2aecb8b005837` | 579 |
| Bộ gác v2 | `_script\ui_guard2.py` | `667c91c6364a78b3` | 435 |
| Danh sách đổi chức năng được phép | `thiet-ke\cho-phep-doi-chuc-nang.json` | `f1bb5367958c3fb5` | 46 |
| Bộ test | `_script\test_v28.py` | `e7b2015b0f57a410` | 656 |
| Bản thử, chữ tĩnh vẽ lúc chạy | `thu-nghiem\OTL30A-T-AP2.dpa` | `75426ac0257ba07f` | — |
| Bản thử, chữ tĩnh dạng ảnh | `thu-nghiem\OTL30A-T-AP2A.dpa` | `a3fdc439c0144439` | — |
| Thí nghiệm PH-39 (10 biến thể đèn) | `thu-nghiem\AP2\thi_nghiem_ph39.py` → `OTL30A-T-PH39.dpa` | `e2ff52bcca044bad` → `3075ceef366385da` | 88 |
| Thí nghiệm chữ (47 biến thể) | `thu-nghiem\AP2\thi_nghiem_chu.py` → `OTL30A-T-CHU.dpa` | `be8564fbcfa52ba7` → `97ab457b5480fbe3` | 229 |
| Thí nghiệm font (40 biến thể) | `thu-nghiem\AP2\thi_nghiem_font.py` → `OTL30A-T-FNT.dpa` | `ecf472457b603684` → `73be91c0e175faa9` | 123 |
| Thí nghiệm chữ vẽ lúc chạy (33 biến thể) | `thu-nghiem\AP2\thi_nghiem_rt.py` → `OTL30A-T-RT.dpa` | `3e42e047b6b097d9` → `0e188f00bba75129` | 111 |

Không đổi (mốc thiết kế G1): `_script\v28_layout.py` `f36a89e3e803a40c`, `thiet-ke\tokens.json` `4651f18bb8e920b7`, bộ icon, 6 mockup.

Mỗi hàm của thư viện làm một thành phần của STYLEGUIDE §6:

| Nhóm | Hàm trong `ui_parts_v28.py` |
|---|---|
| Khung | `man_chinh` · `the` · `gieng` · `net` · `chu` · `icon` · `o_so` |
| Dải trạng thái, PV | `dai_trang_thai` · `the_pv` |
| Bộ ± | `nut_cong_tru` · `bo_cong_tru` · `dong_thuc` |
| Chế độ, START | `nut_che_do` · `nut_start` |
| Thanh dưới | `o_dieu_huong` · `o_tab` · `o_lenh` · `thanh_duoi` |
| Hàng mốc, đồ thị | `o_moc` · `gieng_nguong` · `thanh_tien_trinh` · `do_thi` · `the_con_tro` · `chu_giai` |
| Màn phụ | `hang_tieu_de` · `the_cai_dat` · `nut_chu` · `nut_xac_nhan_canh_bao` · `hop_xac_nhan` · `cong_tac` · `pie_dem_nguoc` · `lop_mat_ket_noi` |

## 3. Kết quả test

| Phần | Lệnh | Kết quả | Bằng chứng |
|---|---|---|---|
| Đơn vị (E2) | `test_v28.py don-vi` | **58/58.** Bộ gác bắt 25 lỗi cài sẵn (15 chức năng, 10 kiểu) và cho qua đúng 6 thay đổi có trong danh sách. Kit từ chối 9 trường hợp sai và 4 cỡ chữ sai | `AP2\ket-qua_don-vi.json` `b6d16ad12d8788f9` |
| Dựng (E2) | `test_v28.py dung` | **8/8.** Hai bản thử qua `dpa_validate`. Bộ gác: 0 vi phạm chức năng; chỉ cho qua CUR-01 và TXT-02 (CURSOR-PROOF-17). Kiểu: bản chữ vẽ lúc chạy 0 vi phạm; bản chữ ảnh 10 chỗ lề chữ dưới 8 px, không có loại vi phạm khác | `AP2\ket-qua_dung.json` · `gac_ban-thu_chay.json` · `gac_ban-thu_anh.json` |
| Biên dịch + lint (E3) | `test_v28.py bien-dich` | **9/9.** DIAScreen dịch cả hai bản: không lỗi, không sập, không cảnh báo kho ảnh (31 s, 35 s). Lint EN + VI với dải giá trị thật (RoR âm, giờ 2 chữ số): màn 2 không thêm lỗi so với v26 (CURSOR-PROOF-18). Màn thử 90/91: 0 lỗi ở các mã đo chắc. Bản chữ ảnh: 100 ảnh chữ thật, mực nằm trong hộp, số dòng đúng như Kit ngắt | `AP2\ket-qua_bien-dich.json` · `lint.json` |
| Chạy HMIApp (E3) | `test_v28.py chay` | **17/17.** Xem bảng dưới | `AP2\ket-qua_chay.json` · 12 ảnh `chay_man9*.png`, `anh_man9*.png` |

Bản chữ vẽ lúc chạy còn 4 mục X1 mỗi ngôn ngữ do `dpa_exact_lint` báo theo mô hình. Công cụ không hiểu `\r\n` của chữ tĩnh vẽ lúc chạy nên đặt sai vị trí bốn nhãn hai dòng. Ảnh thật đo đạt. Em không tính bốn mục này là lỗi và không sửa công cụ.

Chạy trên HMIApp, state `v28-thi-cong`:

| Kiểm | Kết quả |
|---|---|
| Chạm [+] gas khi chưa khoá | `$M36` 55 → 60 |
| Chạm [+] gas khi `B13` = 1 | `$M36` giữ 60 (R-MOD-06) |
| Chạm [+] trống khi `B13` = 1 | `$M34` 75 → 80: trống không khoá theo gas |
| Chạm nút chế độ khi `B12` = 1 | `W40023` giữ 0 (R-MOD-04) |
| Chạm vào đèn nhãn nằm trên nút chế độ | `W40023` đổi: đèn không chặn chạm |
| Chạm vào nhãn ô lệnh Nạp liệu (chữ tĩnh nằm trên nút) | `W40007` 0 → 1: chữ tĩnh không chặn chạm |
| Chạm vào nhãn mục Cảnh báo | Sang màn 23 |
| Chữ nguồn gas 3 giá trị | Đổi đúng khi `W40015` = 0 / 1 và khi `B13` = 1 |
| Đổi ngôn ngữ | Ghi `W40057` = 1 ra tiếng Việt, cả hai bản |
| Lề mực thật, bản chữ vẽ lúc chạy | 213 lượt đo trên 6 ảnh EN + VI. Ngang nhỏ nhất 8 px, dọc nhỏ nhất 2 px. 0 chỗ thiếu |
| Lề mực thật, bản chữ ảnh | 7 nhãn có lề ngang 4–7 px (ghi nhận, không tính trượt — xem mục 4) |
| 3c — tốc độ trống số nguyên | Được: `DotNum` 0, `GainValue` 0.0098 hiện "48" thay cho "48.5" |

Lề dọc đo trên mực thật, gồm cả nét dưới đường chân và dấu thanh. Ngưỡng 2 px này tương đương luật 4 px tính trên thân chữ mà `kiem_mockup.py` dùng ở G1.

## 4. Hai cách vẽ chữ tĩnh — số đo

Cùng thành phần, cùng toạ độ. Khác đúng một khoá: `UseBMPText`.

| Tiêu chí | Ảnh chữ — `UseBMPText=1` (R-TXT-02 hiện hành) | Vẽ lúc chạy — `UseBMPText=0` (ĐNTĐ-15) |
|---|---|---|
| Khử răng cưa, chữ 16 kiểu thường | **2 màu — không khử** | 23–50 màu |
| Khử răng cưa, chữ 16 kiểu đậm | 16 màu | 39–47 màu |
| Bề rộng so với mockup (PIL), kiểu thường | Rộng hơn 0–10,5 % (37 mẫu) | Hẹp hơn 2–9 % |
| Bề rộng so với mockup (PIL), kiểu đậm cỡ 16 | Hẹp hơn 2–11 % (20 mẫu) | Hẹp hơn 2–4 % |
| "Afterburner" cỡ 16 thường | 90 px | 77 px (PIL 82) |
| Arial Narrow | Không tác dụng: vẫn 90 px | Có: 66 px. Chỉ chuỗi Latin-1 (PH-37) |
| Dải nền sau chữ | Có, sơn bằng `FgColor`. Cả hộp chữ phải nằm trên một màu | Không có |
| Chữ trùng chuỗi | Dùng chung một ảnh chữ, mang căn lề của chữ đầu tiên | Không có ảnh chữ |
| Đường chân chữ | Căn theo hộp mực: lệch với ô số bên cạnh | Căn theo hộp dòng: thẳng hàng với ô số |
| Bộ gác kiểu trên bản thử | 10 chỗ lề chữ dưới 8 px | 0 vi phạm |
| Lề mực thật nhỏ nhất | 4 px | 8 px |
| Nhãn phải đổi so với mockup | "After-" / "burner" hai dòng · thẻ con trỏ khe 6 px · chữ nguồn "Tự động" phải dùng đèn | Không |
| Dấu tiếng Việt | Đủ | Đủ (HMIApp) |
| Panel thật | Ảnh dựng sẵn trên PC nên chắc giống HMIApp | **Chưa kiểm.** Cùng nhóm rủi ro với chữ nút và ô số đang dùng |

Ảnh so sánh, trên là vẽ lúc chạy, dưới là ảnh chữ: `AP2\so-sanh_cot-phai_chay-tren_anh-duoi.png`, `AP2\so-sanh_thanh-duoi_chay-tren_anh-duoi.png`. Tờ 6 màn của từng bản: `AP2\to_AP2_chay.png`, `AP2\to_AP2_anh.png`.

## 5. Phát hiện ở AP2

| Mã | Phát hiện | Xử lý |
|---|---|---|
| PH-39 | Bản thử không dịch được: "Element address input error". Đèn kiểu word đọc coil | **Đóng.** `Kit28.dat_doc` đặt kiểu theo địa chỉ; bộ gác 3 luật |
| PH-40 | Dải nền của ảnh chữ sơn bằng `FgColor`, không phải `BgColor` như DG6 và R-TXT-02 ghi | Đã sửa: Kit đặt cả 6 khoá màu; bộ gác kiểm cả 6. Câu chữ hồ sơ sửa ở Rev kế tiếp |
| PH-41 | Arial Narrow và `FontRatio` không có tác dụng với chữ tĩnh dạng ảnh | ĐNTĐ-15. Kit từ chối Arial Narrow cho ảnh chữ |
| PH-42 | Chữ dài hơn hộp bị ngắt theo ký tự, giữa từ. `\r\n` ngắt dòng; `\n` trần không | Đã sửa: Kit tự ngắt ở dấu cách, từ chối dòng không vừa; bộ gác bắt |
| PH-43 | DIAScreen dùng chung ảnh chữ cho chữ trùng chuỗi; chữ căn khác bị lệch tới 9 px | Đã sửa: Kit từ chối lưu khi xung đột; bộ gác bắt |
| PH-44 | Chữ của nút căn trên hoặc dưới cách mép 1–3 px, chạm viền. Lint mô hình sai chữ vẽ lúc chạy của nút | Đã sửa: nhãn lệch tâm là phần tử riêng căn giữa hộp. Không sửa công cụ lint |
| PH-45 | Bề rộng chữ thật lệch số PIL; ảnh chữ kiểu thường chỉ 2 màu | Kit hiệu chỉnh theo cách vẽ. ĐNTĐ-15 |
| PH-46 | Macro của v26 ghi đè giá trị thử: macro nền ghi `W40001`, `W40151`, `B3`; macro đồng hồ ghi `B10`, `B11` | Bản thử dùng ô thử `$994` cho trạng thái mẻ. AP3 đổi macro theo MOD-07b |
| PH-47 | Biển cấm thật của Delta rộng 38 px; mockup vẽ 26 px | ĐNTĐ-16 |
| PH-48 | Đèn nhãn mang ảnh ngọn lửa của mẫu 2:36; ô số RoR chép mẫu không dấu | Đã sửa: `them_den` bỏ ảnh; `them_so(co_dau=True)` |
| PH-49 | Hình 10.2 không viền rộng hoặc cao 1 px không được vẽ | Đã sửa: thành phần `net`; bộ gác bắt |

Chi tiết và bằng chứng từng mục: `NHAT-KY.md`, bảng "Danh sách phát hiện".

## 6. Việc cần anh quyết

### ĐNTĐ-15 — Cách vẽ chữ tĩnh

- **A (em đề nghị): chữ tĩnh vẽ lúc chạy.** Chữ mượt thật, khớp mockup, dùng được Arial Narrow cho nhãn tiếng Anh, không còn bẫy dải nền và ảnh chữ dùng chung. Sửa R-TXT-02 và DG6. Thêm vào AP0-P hai phép thử trên panel thật: dấu tiếng Việt và Arial Narrow của chữ vẽ lúc chạy.
- B: giữ ảnh chữ như hồ sơ. Chắc trên panel, nhưng chữ kiểu thường răng cưa và 7 nhãn sát lề 4–7 px. Phải đổi 3 chỗ so với mockup.
- C: ảnh chữ với font hẹp có dấu tiếng Việt. Segoe UI hẹp hơn Arial 17 %, Bahnschrift SemiCondensed 32 %. Phải đổi họ font trong token và dựng lại 6 mockup.

Nếu anh chọn A mà panel thật vẽ sai, lùi về B chỉ cần đổi một tham số của Kit rồi dựng lại.

### ĐNTĐ-16 — Nút chế độ và START với biển cấm 38 px

Nút cao 70 px. Biển cấm thật chiếm từ +16 tới +54. Ba hàng "lý do · biển cấm · nhãn" không đủ chỗ.

- **A (em đề nghị, đã dựng ở bản thử):** dòng lý do và nhãn START đặt ở +1 … +19, cao hơn mockup 1,5 và 4,5 px. Nhãn chế độ giữ nguyên. Chữ nằm giữa nút còn chạm đỉnh hoặc đáy biển cấm tối đa 1,5 px.
- B: nút chế độ khoá nhưng không hiện biển cấm; thêm icon khoá 24 px cạnh dòng lý do. Sạch hơn, nhưng lệch K8.
- C: bỏ dòng lý do trên nút.

Một việc không đổi được: khi khoá gas, biển cấm vẽ đè lên dấu ± của hai nút. Mockup vẽ biển cấm thay cho dấu ±.

### ĐNTĐ-17 — Năm chỗ lệch nhỏ so với mockup

1. Thẻ số con trỏ không có icon con trỏ. Phải đủ chỗ cho giá trị dài nhất: 399.9 · −50.0 · 100.
2. Dòng "Thực": ô số căn phải, rộng theo số dài nhất. Số ngắn thì cách nhãn xa hơn mockup.
3. Dòng hậu quả của START đặt theo chữ dài nhất. Bản tiếng Việt lệch trái tâm nút.
4. Tốc độ trống thực hiện số nguyên. Bỏ ngoại lệ 5 px của ĐNTĐ-14.
5. Ô cài gas khi khoá không hiện biển cấm, đúng mockup.

Em đề nghị duyệt cả 5.

## 7. Đề nghị Codex review

### 7.1. Phạm vi

Bốn file mã và một file dữ liệu ở mục 2: `ui_kit_v28.py`, `ui_parts_v28.py`, `ui_guard2.py`, `test_v28.py`, `cho-phep-doi-chuc-nang.json`. Tài liệu đối chiếu: `KE-HOACH-v28.md` §5 và bảng R-MOD, `thiet-ke\STYLEGUIDE.md`, `thiet-ke\NGU-NGHIA.md`, `00_HO-SO-CHUAN-BI.md` §5 (sổ tay AP2).

Chạy lại: `python test_v28.py het` trong `_script\`. Mất khoảng 12 phút, cần DIAScreen 1.8 và HMIApp.

### 7.2. Tiêu chí

1. **Bộ gác chức năng.** Có thay đổi địa chỉ, macro, khoá liên động, đích chuyển màn nào lọt qua không. Xin Codex tự nghĩ thêm ca phá ngoài 15 ca đã có.
2. **Danh sách cho phép.** Mục nào rộng hơn điều R-MOD cho phép. Các mục xoá có điều kiện (DOCK-02, SRC-01, DNTD-11, C4-M11) hiện chỉ ghi điều kiện bằng chữ.
3. **Luật macro.** `cam_ghi`, `phai_co`, `giu_dong_khac`, `chi_noi_cuoi` có bị lách bằng cách viết khác không (`FILL`, `MOV`, khoảng trắng, chữ hoa thường).
4. **Hàm chèn khoá của Kit.** `khoa`, `chen_khoa`, `con_tro_do_thi`, `dat_doc`, `them_chu` có giữ đúng thứ tự khoá Delta tự lưu không (DG5).
5. **Hai cách vẽ chữ.** `rong_chu`, `ngat_dong`, phần bù lệch căn lề trong `them_chu`.
6. **Bộ test.** Mỗi mục có đo đúng điều nó ghi không. Riêng `do_le`: cách loại nét viền khung khỏi mực chữ.
7. **Chất lượng mã.** Hàm quá dài, lặp, lỗi bị nuốt.

### 7.3. Chín điểm yếu em đã biết

1. Bộ gác chưa lấy vân tay bảng cảnh báo. AP4 đụng tới cảnh báo nên cần bổ sung trước AP4.
2. `InterLockViewMode` (hiện hay ẩn biển cấm) không nằm trong vân tay chức năng.
3. Bề rộng chữ trước biên dịch là ước lượng theo hệ số trung bình; từng chuỗi có thể lệch vài px. Số chắc chỉ có sau biên dịch (ảnh chữ) hoặc trên ảnh HMIApp (chữ vẽ lúc chạy).
4. Khoá dùng chung ảnh chữ (PH-43) em suy ra từ một thí nghiệm. Bộ gác kiểm rộng hơn mức cần.
5. `do_le` coi dòng hoặc cột có ≥ 85 % điểm lệch nền là nét viền. Chưa thử với chữ rất ngắn trong hộp rất hẹp.
6. Chữ nguồn gas ở bản chữ ảnh dùng đèn có mặt ảnh che đèn bên dưới. Hai chữ lệch nhau 1–2 px.
7. Địa chỉ giá trị thực trong bản thử (`W40066`, `W40067`) lấy theo v26, chưa đối chiếu `tu-dien-so-lieu.csv`. AP3 phải đối chiếu.
8. Công tắc gạt chưa có trong mockup G1.
9. Macro nền đổi ở AP3 sẽ qua lại rủi ro PH-24 (DIAScreen dịch lại macro). Bộ gác chỉ so chữ nguồn của macro.

## 8. Giới hạn và việc chưa làm

- Mọi kết quả hiển thị là E3: HMIApp trên PC vẽ chữ bằng font của PC. Panel thật chưa kiểm.
- Màn thử 90 và 91 dựng bằng bản sao phần tử của màn 2. Chưa đụng màn thật nào.
- Đồ thị ở bản thử không có dữ liệu. Đường cong và con trỏ đã kiểm ở AP0 (T-CURSOR).
- Hồ sơ vẫn ở Rev 5. Câu chữ DG6, R-TXT-02, K8 và sổ tay AP2 chỉ sửa sau khi anh quyết ĐNTĐ-15, 16, 17.
- Không được tự làm khi chưa có lệnh: nạp board hay panel, commit, bản HMI vá 15 dòng cảnh báo, AP0-P, AP3 trở đi, FW-02, sửa v26 hay v27, sửa công cụ MCP.

## Phụ lục A — Ảnh đã soi bằng mắt

| Ảnh | Nội dung | Mã băm |
|---|---|---|
| `AP2\to_AP2_chay.png` | 6 màn của bản chữ vẽ lúc chạy: 90 a / b, EN / VI; 91 EN / VI | `2b59590903bc4a88` |
| `AP2\to_AP2_anh.png` | 6 màn của bản chữ ảnh | `ceaeca85a235a17d` |
| `AP2\chay_man90_a.png` · `chay_man90_b.png` | Màn 90 tiếng Anh: rang thường · rang tự động có mẻ | `dde98b9b4798f5f4` · `8698abfa52cb92ee` |
| `AP2\chay_man90_a_vi.png` · `chay_man90_b_vi.png` | Màn 90 tiếng Việt | `73bc31b2e2f5a3a1` · `7c6568dca7c9f908` |
| `AP2\chay_man91.png` · `chay_man91_vi.png` | Màn 91: thành phần màn phụ | `66736045c55488d2` · `5b50486ed42881a9` |
| `AP2\so-sanh_cot-phai_chay-tren_anh-duoi.png` | Cột phải, hai cách vẽ | `5065f235603e14a7` |
| `AP2\so-sanh_thanh-duoi_chay-tren_anh-duoi.png` | Thanh dưới, hai cách vẽ | `c4c27cef2a8b5581` |
| `AP2\zoom_3c.png` | Tốc độ trống: "48.5" và "48" | `6ddce41549da59ea` |
| `AP2\man90_a.png` · `man90_b.png` · `zoom_duoi_b.png` · `zoom_nut_b.png` | Lần chạy đầu: dải đỏ, ngắt giữa từ, chữ chạm viền | xem nhật ký AP2.10 |
| `AP2\chu_zoom_ABC.png` · `chu_zoom_D-H.png` · `font_man92.png` · `rt_zoom1.png` · `rt_zoom2.png` | Ba thí nghiệm chữ | xem nhật ký AP2.11 |

## Phụ lục B — Luật runtime đo ở AP2

Dùng khi dựng màn thật ở AP3. Mọi luật đã có trong Kit hoặc bộ gác.

| Việc | Luật đo được |
|---|---|
| Đèn 2.x đọc bit | `MemLen` = 0. Địa chỉ: coil của link (`{Link2}1@B13`) hoặc bit ô nhớ trong (`$995.0`) |
| Đèn 2.x đọc word | `MemLen` = 1 |
| Bit-trong-word của link | Không có trên link Modbus RTU (Slave): `{Link2}1@W40015.1` không dịch |
| `ReadMemType` | Không ảnh hưởng việc dịch |
| `VisibleCondition` | 0: hiện khi bit = 1 · 1: hiện khi bit = 0 |
| Ô số có dấu | `MemFmt` = 1 (mẫu 2:76). `MemFmt` = 2 là không dấu |
| Đổi ngôn ngữ | Byte thấp của `W40057` = số ngôn ngữ (0 EN, 1 VI) |
| Xuống dòng cứng | `\r\n`. `\n` trần không ngắt |
| Chữ dài hơn hộp | Bị ngắt theo ký tự, giữa từ |
| Ảnh chữ: dải nền | Sơn bằng `FgColor`, rộng bằng ảnh chữ |
| Ảnh chữ: căn lề | Giữa lệch phải 1 px · phải hụt 2 px |
| Chữ vẽ lúc chạy: căn lề | Đèn, ô số: phải hụt 1 px · chữ tĩnh: phải sát mép · giữa đúng tâm |
| Chữ tĩnh mặt đặc (`Style` 0) | Đệm trong khoảng 3 px mỗi bên |
| Biển cấm khi khoá | 38 × 38 px, giữa phần tử. `InterLockViewMode` = 0 thì không hiện |
| Hình 10.2 dày 1 px | Phải có viền, không thì không được vẽ |
| Đèn, chữ tĩnh nằm trên nút | Không chặn chạm |
| Đèn mẫu 2:36 | Trạng thái 1 mang ảnh ngọn lửa: phải bỏ ảnh khi chép |
| Font cho ảnh chữ | Nhận: Arial, Times New Roman, Tahoma, Segoe UI, Calibri, Verdana, Bahnschrift Condensed, Bahnschrift SemiCondensed. Không nhận: Arial Narrow |
| Font cho chữ vẽ lúc chạy | Nhận: Arial, Arial Narrow, Times New Roman, Tahoma, Segoe UI, Calibri, Verdana. Không nhận: hai font Bahnschrift |
