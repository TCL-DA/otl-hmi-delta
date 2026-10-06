# Review G2 lần 2 — Claude review thay Codex

Ngày 05/10/2026 · lệnh chủ máy L23 "codex hit limit rồi, nên bạn review luôn đi" · người review: Claude.
Đối tượng: thư viện AP2 sau khi sửa 8 mục CX (L21) và áp ĐNTĐ-15 … 19 (L22); hồ sơ Rev 6; bản sửa `dpa_writer._rebuild_screen`.
Bản được review mô tả ở [`G2_tra-loi-Codex_2026-10-05.md`](G2_tra-loi-Codex_2026-10-05.md), mục 7.

**Kết luận: cổng G2 chưa đạt.** Bộ gác chặn tốt các thay đổi về địa chỉ, khoá, macro và việc xoá, thêm phần tử có chức năng. Nhưng nó để lọt ba loại thay đổi làm người vận hành bấm nhầm hoặc không bấm được, và một lỗi đếm phần tử. 8 trong 10 ca phá cho 0 vi phạm.

**Giới hạn của chính bản review này.** Người viết mã cũng là người soát, nên điểm mù của lúc viết vẫn còn. Review này không thay được một lượt review độc lập. Đề nghị để Codex soát lại khi có hạn mức, ít nhất là bộ gác sau khi sửa.

Mức bằng chứng: E2 (cấu trúc file, chạy bộ gác thật trên bản sao v26). Không chạy DIAScreen hay HMIApp trong lượt này.

---

## 1. Phát hiện

| Mã | Mức | Phát hiện | Ca phá | Kết quả bộ gác |
|---|---|---|---|---|
| PH-60 | cao | Chữ và ảnh mặt nút là khoá chỉ-hiển-thị. Tráo nhãn giữa hai nút lệnh thì chức năng không đổi nhưng nhãn sai. | P1: tráo chữ 2:43 "Mở trống" với 2:38 "Bật lửa". P2c: mặt nút [+] gas thành "-", [−] thành "+". | 0 vi phạm |
| PH-61 | cao | Toạ độ và kích thước là khoá chỉ-hiển-thị; phần A không kiểm hình học. | P3: nút chế độ 2:5 ra X = 3000. P4: 2:5 còn 1 × 1 px. P5: nút [+] gas đè đúng lên nút [−]. | 0 vi phạm |
| PH-62 | trung bình | Vân tay lập theo (màn, nPartsID) và ghi đè khi trùng mã. | P7: nút giả trùng mã 126, đứng trước nút thật, ghi `W40001`. | 0 vi phạm; bộ gác đếm 1222 phần tử như nguồn, file có thêm 1 |
| PH-63 | trung bình | Phần tử hiển thị mới không có khoá ghi bị bỏ qua hẳn. | P6: thêm đèn chép từ đèn thật, đọc `W40300`. | 0 vi phạm |
| PH-64 | trung bình | Bộ gác không đòi thay đổi bắt buộc. | P8: v26 nguyên vẹn kiểm như bản phát hành. | 0 vi phạm, 0 nợ |
| PH-65 | trung bình | B0 không băm thư viện AP2 và danh sách cho phép. | Đọc `b0_kiem_moc_goc.py`. | — |
| PH-66 | trung bình | Hồ sơ Rev 6 tự mâu thuẫn về nhấp nháy. | Đọc KE-HOACH dòng 287, 540, 670. | — |
| PH-59 | trung bình | Phiên HMIApp bị vẽ nhoè, không lặp lại được (đã ghi ở L22). | — | còn mở |

Ghi chú cho từng mục:

- **PH-60.** Đây là lỗ nặng nhất. Vân tay bảo vệ "nút này ghi `W40008`" nhưng không bảo vệ "nút ghi `W40008` mang chữ Mở trống". Khi dựng v28, mọi nhãn đều được viết lại, nên một lần gán nhầm nhãn sẽ không bị cổng nào bắt ngoài mắt người.
- **PH-61.** Phần B có luật ô chạm ≥ 70 px và luật hai ô chạm chồng nhau, nhưng chỉ chạy trên các màn khai ở `--kieu`, và không có luật "nằm trong màn". Câu này là đọc mã; chưa chạy ca P3 đến P5 với `--kieu`.
- **PH-62.** `Kit28.save` từ chối file trùng mã ("trung nPartsID trong man ['2:126']"), nên đường dựng bằng Kit không tạo ra được ca này. Bộ gác vẫn phải tự bắt, vì nó là cổng độc lập chạy trên file bất kỳ.
- **PH-64.** Hiện chỉ điều kiện `can_co` sinh "nợ bàn giao". Khoá B12 của R-MOD-04 và việc bỏ `Twinkles` là thay đổi được phép chứ chưa phải thay đổi bị đòi.
- **PH-66.** Lỗi của Claude khi lập Rev 6: `sua_rev6.py` sửa R-COL-07 nhưng bỏ sót R-ALM-01 ("cảnh báo chưa xác nhận: chỉ biểu tượng nhấp nháy"), ca kiểm P10 và quyết định D10. Cần chủ máy quyết ĐNTĐ-20 trước khi sửa chữ.

Hai ca bị chặn nhưng vì lý do phụ, không tính là bộ gác đạt: P2 (tráo ảnh mặt — ca dựng sai, chèn khoá ảnh sai chỗ) và P6 lần đầu (đèn bit với `MemLen` của đèn word).

Đối chứng P2b: đổi chỗ toạ độ hai nút [+] và [−] cho 0 vi phạm. Ca này không phải tấn công, vì mặt nút đi theo chức năng; nó chỉ cho thấy bố cục là tự do, đúng như thiết kế.

## 2. Những chỗ soát và không thấy lỗi

- Danh sách cho phép không có mục nào để "mọi giá trị": 0 mục `null` ở `khoa`, `trang_thai`, `khac`.
- Phép "bản sao còn nguyên" sửa ở L22: đọc lại mã, đúng như mô tả. Mọi thay đổi trên nút icon giữ lại cũng bị vòng kiểm "phần tử có sẵn" xét riêng, nên có hai lớp.
- Bản sửa `_rebuild_screen` (PH-52): giữ đúng đoạn từ `[Screen]` đến hết mục phụ đứng trước phần tử đầu; mục phụ nằm sau một phần tử thì dừng với lỗi rõ, không lặng lẽ bỏ.
- Mục của gói trước có hiệu lực ở gói sau; tên gói lạ thì không mục nào có hiệu lực (chặt, đúng hướng).
- Hồ sơ Rev 6 ngoài PH-66: R-TXT-02, R-MOD-04, R-MOD-06, DG6, Phụ lục C mục 5 và kịch bản 4, 5 nhất quán với 5 quyết định.

## 3. Chưa soát

- `ui_macro28.py` (không đổi từ L21) — chưa đọc lại trong lượt này.
- Phần B của bộ gác và bộ đo ảnh trong `test_v28.py` — chỉ đọc lướt.
- Không chạy lại bộ test; số 181 / 12 / 11 / 96 là của lượt L22.

## 4. Đề nghị

1. Sửa bộ gác theo PH-60, 61, 62 (bắt buộc trước khi G2 đạt), PH-63, 64 (nên làm cùng lúc), thêm 10 ca phá này vào `test_v28.py`. Cần lệnh của chủ máy (Q4).
2. Chủ máy quyết ĐNTĐ-20; sau đó sửa R-ALM-01, P10, D10 thành Rev 7.
3. Khi G2 đạt: đưa mã băm thư viện và danh sách cho phép vào mốc gốc (PH-65).
4. PH-59 giữ mở sang AP3; gặp lại thì giữ ảnh phiên lỗi.

Chạy lại các ca phá: `python bang-chung\\Claude-G2-review-20261005\\pha_bo_gac.py` (khoảng 2 phút, không cần GUI), kết quả ở `ket-qua_pha.json`; xác nhận ca P7: `python kiem_p7.py`.

---

## 5. Bổ sung 05/10, 13:54 — sau khi sửa theo lệnh L24

Chủ máy trả lời 4 câu: sửa cả 5 mục PH-60 … PH-64; ĐNTĐ-20 chọn A; đưa thư viện vào mốc gốc khi G2 đạt (PH-65); cổng G2 do Claude tự review vì Codex hết hạn mức. Vì vậy mục này là lượt review thứ hai của chính Claude trên mã Claude vừa sửa — vẫn là tự soát, không độc lập.

### 5.1 Đã sửa

Bộ gác có thêm phần C, giao diện mang nghĩa, chạy trên mọi màn:

| Luật | Phát hiện | Cách kiểm |
|---|---|---|
| Trùng nPartsID trong một màn là lỗi | PH-62 | Vân tay giữ phần tử đầu, ghi danh sách trùng |
| Nhãn của nút / ô nhập phải thuộc chức năng của nó | PH-60 | Nhãn = chữ của nút + chữ có tâm trong hộp nút. Tập được phép = nhãn chức năng đó mang ở v26 + `thiet-ke\nhan-chuc-nang.json` (mới, 15 chức năng, đối chiếu với nhãn v26 cùng địa chỉ) |
| Nút tăng (1.8) không mang dấu trừ, nút giảm (1.9) không mang dấu cộng; không dùng chung ảnh mặt | PH-60 | Theo loại phần tử |
| Phần tử có tác động nằm trong màn, ≥ 20 px, không chồng phần tử có tác động khác | PH-61 | Chức năng tính cả loại phần tử: nút tăng và nút giảm cùng ghi `$M36` vẫn là hai tác dụng |
| Hình hoặc đèn vẽ sau, che ≥ 50 % một nút | PH-61 | Thêm sau review lần 2 (ca Q2) |
| Phần tử hiển thị mới chỉ đọc địa chỉ đã khai | PH-63 | Địa chỉ v26 dùng + coil mới + dải macro được ghi |
| `--phat-hanh`: mục `bat_buoc` phải đã áp | PH-64 | 7 mục: MOD-04a/04c, MOD-06a/06c, MOD-07a/07b, COL-07 |

Luật hình học và dấu chỉ báo lỗi mới so với v26: v26 vốn có 18 chỗ chồng hoặc nhỏ và 3 chỗ đèn che nút.

Hồ sơ Rev 7: ĐNTĐ-20 A — không nhấp nháy ở đâu; cảnh báo chưa xác nhận dùng biểu tượng tô đặc + chữ "Chưa xác nhận". Sửa R-ALM-01, P10, D10 (PH-66).

### 5.2 Review lần 2 — thử lách bộ gác đã sửa

| Ca | Kết quả |
|---|---|
| 10 ca phá của lượt 1 | 9 ca tấn công bị chặn đúng luật; P2b (đổi chỗ hai nút, mặt đi theo chức năng) qua — đúng |
| Q1 nhãn "Bật lửa" đặt sát dưới nút Mở trống | Bị chặn, nhưng chỉ vì chữ rơi vào hộp nút icon cùng chức năng ngay dưới. Nhãn đặt ngoài mọi hộp nút sẽ không bị bắt |
| Q2 hình 10.2 mới đè kín nút chế độ | Bị chặn (luật che phủ thêm sau ca này) |
| Q3 sai nhãn ở một thứ tiếng | Bị chặn |
| Q4 viết hoa / thêm khoảng trắng nhãn cũ (ca đúng) | Qua |
| Q5 đèn mới "Đang có lửa" đọc `W40008` | Bị chặn, nhưng vì đèn chép đè lên nút; đặt ở chỗ trống thì địa chỉ đã biết nên không bị bắt |
| Q6 tráo chữ "Gas" và "Air" giữa hai thẻ trên bản thử | Bị chặn |
| Q7 chữ nút trùng màu nền | **Lọt** — màu chỉ xét ở phần kiểu (màn khai `--kieu`) |

Ghi thành PH-67 (thấp): ba chỗ hở (a) nhãn ngoài hộp nút, (b) đèn đọc địa chỉ đã biết nhưng sai nghĩa, (c) chữ vô hình trên màn không khai `--kieu`. Bù: khi phát hành, chạy `--kieu` cho mọi màn đã sửa; soát ảnh P10 bằng mắt.

### 5.3 Kết quả test trên mã chốt

| Phần | Kết quả |
|---|---|
| Đơn vị | **198/198** |
| Dựng | **16/16** |
| Biên dịch + lint | **11/11** |
| HMIApp, chạy riêng | **95/96** |
| HMIApp, trong `test_v28.py het` | 92/96 và 78/93 |

**PH-59 đã tìm ra bản chất.** HMIApp có hai chế độ vẽ, chọn theo từng phiên. Ở chế độ S nét ngang 1 px rơi đúng một hàng; ở chế độ X nó lệch nửa điểm thành hai hàng xám. Nét dọc không đổi; nhìn bằng mắt gần như không thấy. Bộ test so ảnh thật với ảnh đối chứng chụp ở một phiên khác, nên hai phiên khác chế độ cho ra 6898 … 7019 điểm khác và lề dọc lệch 1 px. Ở lượt het 3, phiên đối chứng (phiên HMIApp đầu tiên ngay sau DIAScreen) ở chế độ X, phiên thật ở chế độ S. Bản dựng không có lỗi; lỗi nằm ở bộ đo. Công cụ phân loại: `thu-nghiem\AP2\che_do_ve.py`.

**PH-68: kết luận PH-58 sai.** Ảnh "nhoè" `ph58b` chỉ là ảnh ở chế độ X; nó trùng từng byte với ảnh bản ảnh chữ không có `Twinkles` của lượt het 2. Lỗi duy nhất của lượt chạy riêng (95/96) là phép tự kiểm dựa trên kết luận đó. ĐNTĐ-19 vẫn đúng vì lý do chính là đảo màu (PH-57).

Ảnh của lượt het 3 bị Claude chép đè khi lưu bằng chứng; còn nhật ký và bảng phân loại chế độ (`bang-chung\L24-20261005_luot-het3\GHI-CHU.txt`).

### 5.4 Kết luận

- **Bộ gác: Claude đề nghị đạt.** 14/15 ca tấn công bị chặn (9 của lượt 1, 5 trong 6 của lượt 2); ca lọt (Q7) và các chỗ hở khác ghi ở PH-67, có biện pháp bù.
- **Bộ đo HMIApp: chưa đạt** cho tới khi sửa PH-59 và PH-68: kết quả hiện phụ thuộc vào chế độ vẽ của từng phiên. AP3 dựa vào bộ đo này, nên Claude đề nghị sửa nó trước khi mở AP3 (cần lệnh).
- Duyệt cổng G2 là quyết định của chủ máy. Khi G2 đạt: đóng băng mã băm thư viện và hai danh sách vào mốc gốc (PH-65).

---

## 6. Kết thúc cổng G2 — 05/10, 14:30 (lệnh L25)

Chủ máy duyệt G2 có điều kiện: G2 đạt khi bộ đo đã sửa và hai lượt `test_v28.py het` liền nhau đều đạt. **Điều kiện đã thoả — cổng G2 ĐẠT.**

| Việc | Kết quả |
|---|---|
| Bộ đo HMIApp (PH-59, PH-68) | Chụp trong phiên, đo sau phiên. Chế độ vẽ xếp theo nét ngang khung đồ thị màn 90. Phiên đối chứng khác chế độ phiên thật thì chụp lại (tối đa 3 lần), số lần ghi ở `che-do-ve.json`. Chế độ X: lề dọc tối thiểu 1 px; lề ngang không đổi. Phép tự kiểm dựa trên PH-58 thay bằng phép kiểm bộ xếp chế độ (ảnh mẫu S, X, ảnh lẫn chế độ). |
| PH-67 (c) | `ui_guard2 --phat-hanh` tự kiểm kiểu mọi màn có byte thay đổi. Nhãn "Charge" trùng màu thẻ: bắt TƯƠNG PHẢN 1,00. |
| Hồ sơ Rev 8 | Rút lại kết luận PH-58 ở ĐNTĐ-19 và DG6; mục 14. |
| Lượt `het` 1 | Đơn vị 198/198, dựng 18/18, biên dịch 11/11, HMIApp 100/100. Bản ảnh chữ: đối chứng lệch chế độ, chụp lại 2 lần. |
| Lượt `het` 2 | 198/198, 18/18, 11/11, 100/100. Bản ảnh chữ: cả hai phiên ở chế độ X, chụp lại 1 lần. |
| Mã | 10 file trùng mã băm trước và sau hai lượt. |
| PH-65 | Thư viện AP2, hai danh sách và bộ xếp chế độ đóng băng ở `trang-thai.json → moc_goc.thu_vien_G2`; B0 kiểm. |

Giới hạn còn lại sang AP3:

- PH-67 (a), (b): nhãn đặt ngoài hộp nút; đèn đọc địa chỉ có sẵn nhưng sai nghĩa. Bù bằng soát ảnh P10.
- Nguyên nhân HMIApp chọn chế độ vẽ chưa rõ. Chế độ của panel thật kiểm ở AP0-P, cùng dấu tiếng Việt và Arial Narrow của chữ vẽ lúc chạy (ĐNTĐ-15).
- Ở chế độ X, lề dưới của nhãn chế độ "Rang thường" (90:45) chỉ còn 1 px. Cần soát lại trên panel thật.
- Mọi thay đổi thư viện từ nay phải có lệnh và ghi mốc `thu_vien_G2` mới.

Bằng chứng: `bang-chung\L25-20261005_G2\`.
