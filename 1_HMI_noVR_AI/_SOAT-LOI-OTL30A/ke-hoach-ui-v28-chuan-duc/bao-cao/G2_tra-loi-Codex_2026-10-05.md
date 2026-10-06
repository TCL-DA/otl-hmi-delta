# Trả lời review G2 của Codex — AP2 sau khi sửa 8 mục CX

Ngày 05/10/2026 · lệnh chủ máy L21 "cho phép đó" và L22 (5 quyết định, mục 7) · sửa: Claude · review lại: Codex.
Trả lời cho [`G2_phan-hoi-Codex_2026-10-05.md`](G2_phan-hoi-Codex_2026-10-05.md). Báo cáo G2 lần đầu ([`G2_review-codex.md`](G2_review-codex.md)) giữ nguyên làm mốc; số liệu ở đây thay cho mục "kết quả test" và "mã băm" của bản đó.

**Đề nghị Codex review lại.** Cả 8 mục CX-01 … CX-08 đã sửa. 11 bản phá do Codex dựng và 4 phép thử bộ đo của Codex nay đều bị chặn hoặc báo lỗi; các ca đúng đều qua. Chạy lại đủ bốn phần trên mã đã chốt:

| Phần | Lần G2 đầu | Sau khi sửa |
|---|---|---|
| Đơn vị (luật Kit + bộ gác) | 58/58 | **162/162** |
| Dựng (2 bản thử + 2 bản đối chứng không chữ) | 8/8 | **12/12** |
| Biên dịch DIAScreen 1.8 + lint chính xác | 9/9 | **11/11** |
| HMIApp, cả hai bản | 17/17 | **94/94** |

Trong lúc sửa lộ thêm 9 phát hiện (PH-50 … PH-58, mục 2). Hai việc mới cần chủ máy quyết: ĐNTĐ-18 và ĐNTĐ-19 (mục 4).

Không làm gì ngoài lệnh: không quyết ĐNTĐ-15 / 16 / 17, không sửa hồ sơ Rev 5, không mở AP3, không nạp, không commit, không sửa công cụ MCP. B0 trước và sau: 33/33 mã băm khớp; v26 vẫn `7351ef51786ad029`.

**Cập nhật 12:05 — đọc mục 7 trước.** Sau khi bản này viết xong, chủ máy đã quyết cả 5 đề nghị ĐNTĐ-15 … 19 (lệnh L22) và chọn "áp ngay, Codex review một lần". Thư viện, danh sách cho phép, công cụ `dpa_writer` và hồ sơ (Rev 6) đã đổi theo. Số test, mã băm và trạng thái ở mục 7 thay cho bảng trên, mục 4, giới hạn 9 và 11, và mục 6. Mục 1 đến 3 (cách sửa 8 mục CX) vẫn đúng.

Mức bằng chứng: bộ gác và macro là **E2** (cấu trúc file + mô phỏng macro trên PC). Hiển thị và chạm là **E3** (DIAScreen dịch + HMIApp trên PC). Chưa có E4 (panel thật).

---

## 1. Từng mục: tiêu chí nhận → đã sửa → bằng chứng

Tên ca test ghi trong ngoặc là tên dòng trong `thu-nghiem\AP2\ket-qua_don-vi.json` hoặc `ket-qua_chay.json`.

### CX-01 (P1) — kiểm macro quá rộng

Sửa: mô-đun mới `_script\ui_macro28.py`. Bộ gác không còn so chuỗi; nó làm bốn việc với macro đã đổi:

1. **Chữ phải khớp mã.** Mỗi dòng macro trong `.dpa` gồm mã lệnh 4 byte, toán hạng và câu chữ. HMI chạy theo mã và toán hạng; câu chữ chỉ để người đọc. Bộ gác dịch lại từng câu chữ bằng `dpa_macro_compiler` và đòi ra đúng mã + toán hạng đang lưu. Lệnh lạ thì chặn. (Đo trên v26: 794 dòng, 0 dòng lệch mã hay toán hạng.)
2. **Cây lệnh.** IF / ELSEIF / ELSE lồng nhau được dựng thành cây. Chú thích và dòng trống không phải lệnh.
3. **Đích ghi và dải ghi.** `FILL` / `BMOV` tính đủ n ô, `GETSYSTEMTIME` 7 ô, `FMOV` 2 ô. Ô cấm bị chạm bởi bất kỳ lệnh nào, ở bất kỳ nhánh nào, là vi phạm.
4. **Hành vi trên toàn bảng chân trị.** Cây lệnh được dịch thành hàm Python. Mỗi ô nhớ đọc trong điều kiện nhận các giá trị c − 1, c, c + 1 quanh từng hằng số bị so. Bộ gác chạy hết mọi tổ hợp.

Ba loại luật trong danh sách cho phép:

| Mục | Macro | Luật |
|---|---|---|
| MOD-07b | macro nền | Cấm ghi W40001, W40151 (kể cả theo dải). Phải ghi B3, B5, B12, B13 bằng lệnh thật. Bỏ các lệnh ghi vào ô được đổi ở cả hai bản thì phần còn lại phải ra cùng giá trị và cùng sự kiện với bản gốc ở mọi tổ hợp. B3, B5, B12, B13 phải ra đúng đặc tả C.5 (`C5-nen`). |
| MOD-07a | nút START 2:10 | Macro viết mới: chỉ được ghi W40151, W40001, chỉ được `OPENSCREEN(16)`, hành vi đúng đặc tả C.5 (`C5-start`) ở mọi tổ hợp. |
| DNTD-07, ALM-05m | macro đồng hồ | Chỉ nối cuối: phần đầu trùng từng byte bản gốc (mã, toán hạng, cờ). Phần nối chỉ ghi vào dải đã khai (`$970..$977`, `$980..$986`; `$990` từ AP4), không mở màn, không lệnh nhảy. |

Đặc tả C.5 được viết thành hai hàm tham chiếu trong `ui_macro28.DAC_TA`. B13 = (W40015 = 2) lấy từ R-MOD-06 và mục `coil_moi` của danh sách cho phép; C.5 không ghi dòng này.

Bằng chứng (27 ca mang nhãn CX-01):

- Ba ca của Codex bị chặn: START tuỳ ý `W40001 = 1`; `FILL({Link2}1@W40000, 0, 2)`; bỏ hết IF/ELSE/ENDIF với B12/B13 chỉ nằm trong chú thích.
- Ca đúng qua: macro nền mẫu đúng C.5 (118 098 tổ hợp, 1,6 s); macro START mẫu (243 tổ hợp); nối cuối khối báo mất nhịp; chốt `$990` ở AP4. Macro mẫu nằm ở `_script\mau_macro_c5.py`.
- Ca phá thêm, đều bị chặn: `BMOV` theo dải; ghi W40151; đổi một điều kiện ngoài phần được đổi (`W40084 < 46`); không mở khoá nút dừng khi đang có mẻ; START bỏ nhánh dừng; START không từ chối khi AUTO chưa nạp hồ sơ; START ghi ô khác; START mở màn khác; câu chữ ghi W40124 nhưng mã lệnh ghi W40001; nối cuối ghi W40001; `GETSYSTEMTIME` tràn dải; nối cuối mở màn; dịch lại cả macro đồng hồ (đổi cờ dòng gốc — PH-24); sai gói.

Một điều đáng nói: ca "macro nền đúng luật" của bộ test cũ (lọc bỏ dòng ghi W40001 rồi thêm B12/B13) **không** đúng C.5 — B3 vẫn tính theo số màn. Bộ gác cũ cho qua, bộ gác mới chặn (PH-55).

### CX-02 (P1) — vân tay thiếu địa chỉ và kênh đồ thị

Sửa: đổi chiều logic. Bản cũ liệt kê 42 khoá cần so; khoá nào không có tên thì vô hình. Bản mới so **mọi** khoá và chỉ bỏ qua các khoá chỉ-hiển-thị khai rõ (toạ độ, màu, font, chữ, ảnh, bóng, bo góc). Khoá lạ mặc định được bảo vệ.

| Tầng | Được bảo vệ |
|---|---|
| Phần tử | 279 tên khoá (bản cũ 42): mọi `…Var`, `…Link`, `…Addr`, `ValueCopyAddr1…60`, `CurveEnable`, `MemPos`, `TriggerVar`, `WriteLink`, `InterLockViewMode`, `SetLowSecurity`, giới hạn, định dạng… |
| State | `Value`, `Twinkles`, `SoundIndex` |
| Màn | 37 khoá (`ScreenProtect`, `ScreenLockVar`, `BaseScreenID`…) + macro của màn |
| File | băm nguyên 50 mục cấu hình khác, **gồm bảng cảnh báo** (điểm yếu số 1 của báo cáo G2 đầu); phần còn lại của `[Application]` sau khi cắt 3 macro chung và khoá project đã khai |

`MemPos1` và `CurveEnable1` Codex đề nghị phân loại: cả hai không phải khoá chỉ-hiển-thị nên được bảo vệ; đổi là bị chặn.

Bằng chứng (15 ca CX-02): kênh chép 10 và 60, bật đường 10, tắt đường 1, `MemPos1`, `TriggerVar` của 2:108, `WriteLink` của 2:10, `SetLowSecurity`, `MaxValue`, `InterLockViewMode`, một khoá lạ chưa từng có, `Value` của State, `ScreenProtect`, bảng cảnh báo, màn khởi động — đều bị chặn. Đổi toạ độ / chữ / màu / font của phần tử thật, thêm chữ tĩnh / đèn / ô số mới và CUR-01 đúng — đều qua.

### CX-03 (P1) — phần tử mới thiếu khoá vẫn được duyệt

Sửa: phần tử mới có chức năng phải là **bản sao chức năng** của một phần tử gốc v26 khai ở `nhu_pt`. Mọi khoá được bảo vệ, macro và trạng thái phải giống hệt, trừ các khoá khai ở `khac` với đúng giá trị cho phép. Mục chưa khai `nhu_pt` thì chưa dùng được.

| Mục | Phần tử gốc | Được khác |
|---|---|---|
| DNTD-11b (ô `$M23` ở màn 6) | 2:74 — giới hạn 0…250, khoá B8 mức 0, có biển cấm | không |
| C4-M11b (ô `$M11` ở màn 5/24/25) | 2:67 | không |
| NAV-01 (mục Cảnh báo) | 2:87 | `GoToScreenID` ∈ {23, 10} |
| ALM-05b (nút ghi `$990`) | **chưa khai** — AP4 phải khai trước khi dùng | — |

"Có chức năng" = loại phần tử ngoài đèn (2), thanh đo (3), ô hiển thị (5), hình và chữ tĩnh (10); hoặc mang khoá ghi, kích, chép, đích chuyển màn, macro.

Bằng chứng (13 ca CX-03): ca của Codex (thiếu B8, `InterLockLevel=1`) bị chặn; sai chiều khoá, ẩn biển cấm, đổi giới hạn, đổi coil khoá, sai màn, sai gói, đích chuyển màn ngoài danh sách, đèn mang khoá ghi — đều bị chặn; bản sao đúng của 2:74, 2:67, 2:87 qua.

Lỗ cùng loại ở phần tử có sẵn (PH-53): giá trị bắt buộc chỉ được so ở khoá có đổi. Đặt khoá B12 mức 1 lên 2:5 lọt, vì `InterLockLevel` của 2:5 trong v26 vốn đã là 1. Nay đã đổi theo mục nào thì mọi khoá của mục đó phải đúng giá trị bắt buộc.

### CX-04 (P2) — xoá không kiểm điều kiện

Sửa: mỗi mục xoá phải có `dieu_kien_may`, là điều kiện bộ gác tự kiểm. Thiếu thì chặn.

| Điều kiện | Nghĩa | Dùng cho |
|---|---|---|
| tham chiếu treo (luôn bật) | Không `GoToScreenID`, `…ScreenID`, `DefaultScreen`, `OPENSCREEN`, `CLOSESUBSCREEN` nào trỏ tới màn không còn | MOD-01a và mọi bản |
| `con_ban_sao` | Còn một phần tử khác cùng màn, cùng chức năng, còn nguyên ở bản sửa | DOCK-01, DOCK-02 |
| `can_co` | Có phần tử thay thế theo mục khai trong chính bản đó. Gói của mục thay thế chưa tới thì ghi **nợ bàn giao**; bản phát hành (`--goi` bỏ trống) thì là vi phạm | DNTD-11, C4-M11 |
| `bang_chung` | Tệp JSON trong hồ sơ ghi đúng mã mục, `ket_qua = DAT`, đúng mã băm nguồn đang so và các trường bắt buộc | SRC-01 |

Bằng chứng (19 ca CX-04): ca của Codex (xoá màn 3 khi 1:24 còn trỏ tới) bị chặn; đổi 1:24 sang màn 2 rồi xoá thì qua. Xoá ô `$M23` ở AP3: qua kèm 1 nợ; ở AP4 hoặc bản phát hành mà chưa có ô thay thế: chặn; có ô thay thế đúng: qua; ô thay thế thiếu khoá: chặn. SRC-01: chưa có tệp, đo trên nguồn khác, kết quả không đạt, thiếu trường, sai mã mục — đều chặn; tệp đủ thì qua.

Điều kiện `con_ban_sao` cho ra phát hiện PH-51, xem mục 2.

### CX-05 (P2) — mất chữ hoặc mực sát viền có thể báo đạt

Sửa: bỏ cách đoán mực theo màu. Mỗi bản thử có thêm một **bản đối chứng không chữ** (`OTL30A-T-AP2-0.dpa`, `OTL30A-T-AP2A-0.dpa`): cùng bố cục, mặt nút, icon, ô số, khoá; chỉ khác là chữ không nhìn thấy (chuỗi rỗng; với chữ tĩnh dạng ảnh thì giữ chuỗi, chữ trùng màu nền). Bộ gác xác nhận bản đối chứng không khác bản thử ở khoá chức năng nào. Chụp hai bản ở cùng trạng thái bộ nhớ rồi lấy hiệu: phần khác nhau là mực chữ. Không còn bỏ mép 6 px, không bỏ góc, không lọc "nét viền 85 %".

Phép đo tự kiểm tiền đề của nó: ở ngoài các ô chữ, ảnh thật phải trùng ảnh đối chứng. Lượt chốt: **0 điểm khác ở cả 16 ảnh.**

Trước mỗi ảnh, test tính **chữ nào phải đang hiện** từ bộ nhớ đọc lại (trạng thái của đèn và nút, điều kiện ẩn hiện, phần tử bị mặt đặc che). Mỗi chữ phải hiện phải đo được mực trong hộp của nó, đúng số dòng, bề rộng hợp lý. Ảnh không chữ là không đạt.

Số đo lượt chốt: 296 / 296 chữ phải hiện đo được mực ở mỗi bản (8 ảnh: màn 90 ở ba trạng thái và màn 91, EN + VI). Bản chữ vẽ lúc chạy: lề ngang nhỏ nhất 8 px, lề dọc nhỏ nhất 2 px.

Bộ đo tự kiểm trên ảnh thật đã chụp (22 ca `tự kiểm bộ đo`, chạy lại được không cần HMIApp bằng `python test_v28.py tu-kiem-do`):

| Ca cài sẵn | Kết quả đo |
|---|---|
| Ảnh không chữ (chính ảnh đối chứng), màn 90 và 91 | 42/42 và 18/18 chữ bị báo thiếu |
| Ảnh trắng | 42/42 và 16/18 chữ bị báo lỗi; cả ảnh không đạt |
| Xoá chữ của một phần tử | đúng phần tử đó bị báo thiếu |
| Mực cách mép khung 1 / 4 / 7 px trên chip 90:1 (ca của Codex) và trên nút tự sơn mặt 91:4 | đo đúng 1 / 4 / 7 px, báo lỗi |
| Mực cách mép 2 / 4 / 7 px trên nhãn nằm trong ô lệnh | đo đúng, báo lỗi |
| Mực cách mép 8 px, cả ba loại | đo 8 px, đạt |
| Vạch ngang suốt bề ngang ô ở giữa hộp; nét sát mép trên; nét dọc ngắn cách mép 1 px | đều tính là mực và báo lỗi |
| Ảnh bị vẽ nhoè của thí nghiệm PH-58 | 6 891 điểm khác ngoài ô chữ, vượt mức 20: bị bắt |

Hai chữ không bị báo ở ca ảnh trắng màn 91 là nhãn nằm cạnh công tắc tối màu: trên ảnh trắng, chỗ công tắc "biến mất" nên hiện ra như mực. Ca ảnh không chữ là ca chặt hơn và đạt 100 %.

Lưu ý cho Codex: `bang-chung\Codex-G2-20261005\test-doi-khang\probe.py` không còn chạy nguyên văn, vì `do_le` nay cần thêm ảnh đối chứng và hàm đọc bộ nhớ, còn `kiem_le` đổi tên tham số. Hai phép thử bộ đo của script đó (ảnh trắng; mực cách mép 1 px và 7 px trên chip 90:1) được dựng lại trong `tu_kiem_do`; hai phép còn lại (`WWWWW`, `InterLockLink=0`) nằm ở phần đơn vị. 11 bản DPA phá thì được chạy lại nguyên file.

### CX-06 (P2) — khẳng định ngôn ngữ và số dòng vượt phép kiểm

| Điểm Codex nêu | Đã sửa |
|---|---|
| `muc_anh_chu` bỏ qua mực rỗng, chỉ kiểm trần chiều cao | Mỗi chuỗi chữ tĩnh dạng ảnh khác rỗng phải có ảnh chữ với mực; thiếu là lỗi. Số dòng đo từ chiều cao mực phải **bằng** số dòng của chuỗi và số dòng Kit ghi. Kết quả: 100/100 chuỗi (EN + VI). |
| Màn 91 chỉ so cả ảnh; màn 90 VI không xác nhận | So từng ô nhãn có chữ EN ≠ VI trên cả 4 cặp ảnh của mỗi bản; nhãn nào không đổi hình là lỗi. |
| Vector A không cố định B3 | Ba trạng thái xác định a / b / c. Đặt W40119 = 1 để macro nền của v26 tính B3 = (W40008 ≠ 0) và không đụng W40001, W40151. Trước mỗi ảnh đọc lại B3, W40001, W40151, W40023, B12, B13, W40119 và so với giá trị đặt. Trạng thái c (cửa xả mở) cho ảnh START bị khoá có chủ ý. |
| Tương tác chỉ chạy cho bản `chay` | Cùng một ma trận 8 phép chạm và 2 phép đổi nguồn gas cho cả hai bản; thêm phép chạm [−] gas khi khoá. |

Thêm: biển cấm được đo trên cả 6 ảnh màn 90 của mỗi bản. Nó hiện đúng 38 × 38 px giữa phần tử khi coil khoá, không hiện khi mở và không hiện ở ô cài gas (`InterLockViewMode = 0`). Số đo khoảng cách chữ – biển cấm ở mục 3.

### CX-07 (P2) — không giữ giới hạn `rong_dong`

Sửa `ngat_dong`: giới hạn của một dòng = min(`rong_dong`, hộp), so bằng **cận trên** của bề rộng mực ở mọi nhánh, kể cả chuỗi đã có `\r\n`. Dòng còn vượt thì ngắt tiếp ở dấu cách; một từ vẫn vượt thì từ chối. Không hạ cỡ chữ, không tự nới lề.

Hệ quả: bản ảnh chữ không dựng được ô lệnh với lề 8 px ("command" có cận trên 79,8 px trên giới hạn 72). `o_lenh` và `thanh_duoi` có thêm tham số `le_nhan`; bản thử ảnh chữ khai rõ `le_nhan = 4`. Đây là cái giá đã nêu ở ĐNTĐ-15, nay lộ ra thành một tham số thay vì ẩn trong hàm.

Bằng chứng (7 ca CX-07): `WWWWW` với giới hạn 72 bị từ chối (ca của Codex); nhánh có `\r\n` cũng bị từ chối; "command" cận trên đúng 72 thì vừa; ô lệnh ảnh chữ với lề mặc định bị từ chối, với `le_nhan = 4` thì dựng được.

### CX-08 (P2) — `khoa` giữ `InterLockLink=0`

Sửa:

- `khoa()` chỉ nhận coil của link. Sau lệnh, phần tử luôn có đủ `InterLockLink=1`, `InterLockVar`, `InterLockLevel`, `InterLockViewMode` đúng thứ tự v26, rồi đọc lại. `co_khoa()` trả khoá đang có hiệu lực; thiếu một trong bốn thì coi là không khoá.
- Thành phần có giao diện khoá tự kiểm: `bo_cong_tru(khoa=True)` đòi ba phần tử khoá cùng coil cùng chiều; `nut_che_do` và `nut_start` đòi nút đang có khoá.
- Bộ gác, cho mọi phần tử của bản sửa: khoá `ReadLink` / `WriteLink` / `InterLockLink` / `VisibleLink` / `TriggerLink` phải bằng 1 khi địa chỉ đi kèm có giá trị (v26: luôn bằng 1 ở cả 1222 phần tử); khoá liên động phải là coil của link, có chiều khoá và chế độ biển cấm.
- Phần dựng đọc lại **file đã lưu** và so khoá của 5 thành phần (gas [−], ô cài, [+], nút chế độ, START).

Bằng chứng (15 ca CX-08): ca của Codex (đã có `InterLockVar`, `InterLockLink=0`) nay ra Link = 1; từ chối địa chỉ word, bit ô nhớ trong, mức ngoài 0/1, phần tử không có giao diện khoá.

Luật cặp Link/Var bắt được một lỗi của chính bản thử G2 đầu (PH-54): nút START bản thử có `ReadVar=$994` nhưng không có `ReadLink`, và khoá nằm sau thân macro.

---

## 2. Phát hiện thêm trong lúc sửa

| Mã | Phát hiện | Mức | Đã xử lý |
|---|---|---|---|
| PH-50 | Mục cho phép chỉ có hiệu lực khi `--goi` trùng đúng gói. Kiểm bản AP4 thì mọi thay đổi đã duyệt cho AP3 bị báo "ngoài danh sách". | trung bình | Mục của gói trước vẫn có hiệu lực ở gói sau; `--goi` bỏ trống = bản phát hành. |
| PH-51 | DOCK-01 / DOCK-02 ghi "nút nhãn đôi cùng địa chỉ với nút icon". Đo trên v26: 5 trong 8 nút nhãn **không** cùng chức năng với nút icon. Chi tiết dưới bảng. | cao | Bộ gác chặn xoá khi không còn bản sao chức năng. **ĐNTĐ-18.** |
| PH-52 | `W._rebuild_screen` của công cụ bỏ mất mục `[AuxKeyElement]` rỗng của màn 1 và màn 30 mỗi khi sửa một phần tử trên hai màn đó. | trung bình | Kit trả lại mục này trong `chot()` trước mọi lần ghi. Công cụ MCP **chưa sửa** (ngoài lệnh). |
| PH-53 | Giá trị bắt buộc của mục cho phép chỉ được so ở khoá có đổi (xem CX-03). | cao | Đã sửa. |
| PH-54 | `set_prop` đặt khoá chưa có thì công cụ nối khoá vào cuối khối, sau thân macro, và không thêm khoá đi kèm. | trung bình | Kit từ chối khoá chưa có; `dat_doc()` chèn đủ `ReadMemType`, `ReadLink`, `ReadVar` đúng chỗ. |
| PH-55 | Ca "macro nền đúng" của bộ test cũ không đúng C.5 (xem CX-01). | cao | Thay bằng macro mẫu đúng C.5. |
| PH-56 | Bộ đo dựa trên màu nhận nhầm viền, icon, ô số cùng màu thành chữ. Bản đầu của lần sửa này báo sai 22 mục trên ảnh đúng. | trung bình | Đổi sang ảnh đối chứng không chữ. |
| PH-57 | Ô lệnh "Mở cửa trống" khi BẬT hiện nền đen viền tím theo nhịp. Nút 2:42 của v26 mang `Twinkles=1` ở trạng thái BẬT; nhấp nháy của Delta là đảo màu (Phụ lục B). Trái R-COL-07. Lộ ra ở ảnh trạng thái c. | cao | Nút mặt ảnh của Kit đặt `Twinkles=0`. Bộ gác: phần kiểu cấm `Twinkles ≠ 0` trên màn v28; phần chức năng coi `Twinkles` là khoá được bảo vệ, nên AP3 không thể lặng lẽ bỏ nhấp nháy trên màn thật. **ĐNTĐ-19.** |
| PH-58 | Màn có **cả** chữ tĩnh dạng ảnh mượt **lẫn** một State mang `Twinkles=1` thì HMIApp vẽ nhoè cả màn, kể cả khi State đó không hiện: nét khung đồ thị 1 px đen thành hai hàng xám (43 và 204), mép số và viền cũng đổi. Chỉ có một trong hai thì nét sắc. | trung bình | Đo bằng `thu-nghiem\AP2\thi_nghiem_ph58.py` (bảng dưới). Thêm một lý do cấm `Twinkles` trên màn v28 và một rủi ro của cách ảnh chữ. Chỉ đo trên HMIApp. |

Chi tiết PH-51 (nút nhãn bị xoá so với nút icon giữ lại):

| Nút nhãn | Nút icon | Khác nhau |
|---|---|---|
| 2:40 Nạp liệu, 2:46 Xả khay, 2:7 Đốt khói | 2:39, 2:45, 2:2 | không — xoá được |
| 2:150 Quạt làm nguội, 2:63 Cào trộn | 2:149, 2:11 | Nút icon khoá bằng B6 (firmware: khoá nhóm nút thiết bị). Nút nhãn **không khoá**. Hiện có thể bấm vòng qua nút nhãn; gộp xong thì khoá B6 có hiệu lực ở mọi chỗ chạm. |
| 2:43 Mở cửa trống | 2:42 | Nút icon nhấp nháy khi BẬT, nút nhãn không. |
| 2:38 Lệnh gas | 2:37 | Khoá `Order`: 0 và 1. Chưa rõ nghĩa của khoá này. |
| 2:79 Cài đặt | 2:75 | `SetLowSecurity`: 0 và 1. Hai macro cùng dãy lệnh. |

Số đo PH-58 (màn 90, trạng thái a, nét khung trên của đồ thị tại x = 300; `ket-qua_ph58.json`, `so-sanh_ph58_net-khung.png`):

| Bản | Ảnh chữ mượt | `Twinkles` | Hàng 86 / 87 của nét khung | Điểm khác trong vùng đồ thị so với bản thử ảnh chữ |
|---|---|---|---|---|
| T-AP2A (bản thử ảnh chữ) | có | không | (0, 0, 0) / (255, 255, 255) — sắc | — |
| T-AP2A-0 (đối chứng) | có, chữ trùng màu nền | không | sắc | 523 (chữ chú giải) |
| T-PH58 | **không** | không | sắc | 523 (chữ chú giải) |
| T-PH58B | có | **một State** của ô ghi W40008 | (43, 44, 45) / (204, 204, 204) — **nhoè** | 6 692 |
| T-AP2 (chữ vẽ lúc chạy) | không | không | sắc | 793 (chữ) |

T-PH58B có mã băm `eaf2186ee13ccf86`, trùng bản thử ảnh chữ của lượt chạy đã cho ảnh nhoè. Bản chữ vẽ lúc chạy của lượt đó cũng còn `Twinkles` nhưng không nhoè.

---

## 3. Số đo cho ĐNTĐ-16 (chữ và biển cấm)

Codex đề nghị đo mọi trạng thái và hai ngôn ngữ trước khi chủ máy quyết. Số đo giống nhau ở cả hai bản (`thu-nghiem\AP2\do_bien-cam.json`). Khe âm nghĩa là hộp bao của chữ lấn vào hộp 38 × 38 của biển cấm.

| Nút, coil khoá | Chữ | Khe dọc tới biển cấm |
|---|---|---|
| Chế độ, B12 | Batch running / Đang có mẻ | −3 px |
| Chế độ, B12 | Auto / Tự động | −1 px |
| START, B3 | Stop program / Dừng chương trình | −3 px |
| START, B3 | Gas will shut off / Gas sẽ tắt | −4 px / −7 px |

Ở bố cục đang dựng, cả 8 chuỗi trong bảng trên đều chạm biển cấm. Hai nút ± của gas không có chữ nên không chạm.

Bảng trên có một chỗ **không có thật khi vận hành**: trạng thái c khoá START trong lúc nhãn đang là "Dừng chương trình". Với macro C.5, đang có mẻ thì B3 = 0 (R-SAF-04), nên START chỉ bị khoá lúc máy rảnh. Đo bổ sung hai trạng thái thật (`thu-nghiem\AP2\do_dntd16.py`, `ket-qua_dntd16.json`, ảnh `zoom_dntd16.png`; bản chữ vẽ lúc chạy, 0 điểm khác ngoài ô chữ):

| Trạng thái thật | Nút | Chữ | Khe dọc tới biển cấm |
|---|---|---|---|
| Máy rảnh, START bị khoá (B3 = 1) | START | Start batch / Bắt đầu mẻ | 0 px — sát, không lấn |
| Đang có mẻ, rang thường (B12 = 1) | Chế độ | Batch running / Đang có mẻ | −3 px |
| Đang có mẻ, rang thường (B12 = 1) | Chế độ | Manual / Rang thường | −1 px |
| Đang có mẻ, tự động (B12 = 1) | Chế độ | Auto / Tự động | −1 px (trạng thái b) |

Vậy chỗ có vấn đề thật là **nút chế độ**: biển cấm đè lên cả dòng lý do và nhãn chế độ, ở mọi chế độ và cả hai ngôn ngữ. Ở START, nhãn nằm sát đỉnh biển cấm nhưng không lấn. Đây là số liệu cho chủ máy; Claude chưa đổi bố cục vì đó là nội dung ĐNTĐ-16.

---

## 4. Việc chờ chủ máy

| Mã | Nội dung | Trạng thái |
|---|---|---|
| ĐNTĐ-15 | Chữ tĩnh vẽ lúc chạy thay cho ảnh chữ | **đã quyết: A** (L22) — xem mục 7 |
| ĐNTĐ-16 | Bố cục nút chế độ và START theo biển cấm thật 38 px | **đã quyết: B** (L22) |
| ĐNTĐ-17 | Năm chỗ bản dựng lệch mockup G1 | **duyệt cả 5** (L22) |
| **ĐNTĐ-18** (mới) | Gộp nút nhãn đôi khi nút nhãn không cùng chức năng với nút icon (PH-51) | **đã quyết: A** (L22) |
| **ĐNTĐ-19** (mới) | Nhấp nháy của phần tử v26 khi sang v28 (PH-57, PH-58): bỏ, làm lại cùng màu, hay giữ đảo màu | **đã quyết: A, không nhấp nháy** (L22) |

---

## 5. Giới hạn còn lại

1. Kiểm macro là mô phỏng trên PC với tập lệnh hẹp (IF / ELSEIF / ELSE, phép gán, `+`, biểu thức, BITON / BITOFF, FILL, BMOV, OPENSCREEN, CLOSESUBSCREEN). Macro có lệnh khác thì bộ gác chặn chứ không đoán. Hai macro mẫu C.5 chưa qua DIAScreen và HMIApp; việc đó thuộc AP3 (13 kịch bản C.6).
2. Cờ 12 byte của dòng macro chỉ được kiểm "thuộc tập đã gặp ở v26 cho đúng mã đó". Nghĩa của từng byte cờ chưa rõ.
3. Danh sách khoá chỉ-hiển-thị (`HT_EL`, `HT_ST`, `HT_SCR` trong `ui_guard2.py`) là chỗ duy nhất bộ gác tin không kiểm. Đề nghị Codex soi danh sách này: `Style`, `ShowBorder`, `ImageStretch`, `RoundRadius…Var`.
4. Bộ gác giả định loại phần tử 2, 3, 5, 10 không thể ghi hay chuyển màn. Đúng với 1222 phần tử của v26; chưa thử ép khoá ghi vào các loại đó trên runtime.
5. Khoá `Order` (PH-51) chưa rõ nghĩa. ALM-05b chưa khai phần tử gốc. SRC-01 mới có dạng tệp bằng chứng, chưa có tệp thật.
6. Bộ đo cần bản đối chứng cho từng bản thử: thêm một lần dịch và một lượt chạy cho mỗi bản. Phần chữ bị biển cấm che không đo được. Giá trị của ô số không thuộc phép đo này.
7. Bản ảnh chữ vẫn thiếu lề: 10 chỗ theo bộ gác, 2 đến 4 chỗ mỗi ảnh trên HMIApp. Không đổi so với G2 đầu.
8. HMIApp là E3. Dấu tiếng Việt, Arial Narrow, tốc độ và hiện tượng PH-58 trên panel thật chờ AP0-P.
9. ~~Công cụ `dpa_writer._rebuild_screen` vẫn làm mất `[AuxKeyElement]` (PH-52).~~ Đã sửa theo lệnh L22 (mục 7.2); Kit vẫn giữ `chot()`.
10. Các giới hạn cũ giữ nguyên: W40066/67 trước AP3, công tắc chưa có mockup, PH-24.
11. Ghi nhầm số tham chiếu: việc ẩn biển cấm ở ô cài gas là **ĐNTĐ-17 mục 5**, không phải ĐNTĐ-16. Chỗ ghi nhầm: `ly_do` của MOD-06a trong danh sách cho phép, tên ca `MOD-06a ẩn biển cấm ô cài (ĐNTĐ-16 chưa duyệt)` và một chú thích trong `dung_ban` của `test_v28.py`. Không ảnh hưởng hành vi. **Đã sửa cả ba chỗ khi áp L22.**

---

## 6. File, mã băm, cách chạy lại

| File | sha256 (16) | Dòng |
|---|---|---|
| `_script\ui_kit_v28.py` | `e328ac48439bd7d6` | 785 |
| `_script\ui_parts_v28.py` | `b395b1c4eb34ecd5` | 594 |
| `_script\ui_guard2.py` | `c2701463426c4263` | 757 |
| `_script\ui_macro28.py` (mới) | `b0b8b5891738862f` | 606 |
| `_script\mau_macro_c5.py` (mới) | `c72e247a196c1550` | 89 |
| `_script\test_v28.py` | `63cdc76acc67cdcf` | 1320 |
| `thiet-ke\cho-phep-doi-chuc-nang.json` | `ead6121995335b1f` | 59 |
| `thu-nghiem\OTL30A-T-AP2.dpa` (chữ vẽ lúc chạy) | `b2dc3530f1053ebb` | |
| `thu-nghiem\OTL30A-T-AP2-0.dpa` (đối chứng) | `e4f916d8836f25ef` | |
| `thu-nghiem\OTL30A-T-AP2A.dpa` (ảnh chữ) | `c18b714a498534d8` | |
| `thu-nghiem\OTL30A-T-AP2A-0.dpa` (đối chứng) | `aec2ebffc35d57e9` | |
| `thu-nghiem\AP2\ket-qua_don-vi.json` | `d906adfa2345b376` | |
| `thu-nghiem\AP2\ket-qua_dung.json` | `8123086430b54dab` | |
| `thu-nghiem\AP2\ket-qua_bien-dich.json` | `417f8e2f0040bd8f` | |
| `thu-nghiem\AP2\ket-qua_chay.json` | `7ae499593f4f1a9b` | |
| `thu-nghiem\AP2\to_AP2_chay.png`, `to_AP2_anh.png` | `732fd488bee534fb`, `b5701d35377f6f8e` | |
| `thu-nghiem\AP2\do_bien-cam.json` | `a8d2c75903ee296d` | |
| `thu-nghiem\AP2\thi_nghiem_ph58.py`, `ket-qua_ph58.json` | `468d9f928e6cc37a`, `a147bed647a2a4e4` | |
| `thu-nghiem\OTL30A-T-PH58.dpa`, `OTL30A-T-PH58B.dpa` | `9a77ca202e4df1c6`, `eaf2186ee13ccf86` | |

Hai bản thử đổi mã băm so với G2 đầu (`75426ac0…`, `a3fdc439…`) vì: nút mặt ảnh bỏ `Twinkles`; nút START bản thử có đủ bộ khoá đọc; `UseBMPText` chèn đúng chỗ; bản ảnh chữ nới lề nhãn ô lệnh có khai báo. Dựng lại cho ra đúng các mã băm trên; hai lượt chạy liên tiếp cho ra hai tờ ảnh trùng mã băm.

Chạy lại (thư mục `_script`):

```
python test_v28.py don-vi       # ~5 phút, không cần GUI
python test_v28.py dung         # ~1 phút
python test_v28.py bien-dich    # DIAScreen, ~2 phút
python test_v28.py chay         # HMIApp, state v28-thi-cong, ~5 phút
python test_v28.py tu-kiem-do   # bộ đo tự kiểm trên ảnh đã chụp, không cần GUI
```

Ảnh soát bằng mắt: `thu-nghiem\AP2\to_AP2_chay.png`, `to_AP2_anh.png` (8 ảnh mỗi tờ). Ảnh đối chứng: `thu-nghiem\AP2\<bản>_0_man90_a|b|c.png`, `<bản>_0_man91.png`.

---

## 7. Bổ sung 05/10, 12:05 — áp 5 quyết định của chủ máy (lệnh L22)

Chủ máy trả lời 7 câu hỏi: ĐNTĐ-15 chọn A, ĐNTĐ-16 chọn B, ĐNTĐ-17 duyệt cả 5, ĐNTĐ-18 chọn A, ĐNTĐ-19 chọn A, cho sửa công cụ theo PH-52 có kèm test, và "áp ngay, Codex review một lần". Vì vậy bản Codex review bây giờ là bản **đã áp** các quyết định.

### 7.1 Đã đổi gì

| Quyết định | Đổi trong thư viện và danh sách cho phép | Ca kiểm |
|---|---|---|
| ĐNTĐ-15, A: chữ tĩnh vẽ lúc chạy | `Kit28()` mặc định `chu_tinh='chay'`; bản ảnh chữ chỉ còn là bản đối chiếu, phải gọi `Kit28(chu_tinh='anh')`. | Ca "Kit mặc định"; các ca ảnh chữ gọi tường minh. |
| ĐNTĐ-16, B: nút chế độ ẩn biển cấm Delta | `nut_che_do` buộc nút đã có khoá coil với chế độ **ẩn** biển cấm, và một đèn bit `khoa_idx` đọc **cùng coil**; đặt icon khoá 24 px giữa nút ở trạng thái 1. Từ chối nếu: chưa có khoá, khoá còn hiện biển cấm, đèn đọc coil khác. START giữ biển cấm Delta. | 3 ca từ chối; HMIApp: icon hiện khi B12 = 1, tắt khi B12 = 0, chữ cách icon 4 px ở cả 4 ảnh. |
| ĐNTĐ-17: duyệt 5 chỗ lệch mockup | Danh sách cho phép: MOD-04a (2:5, khoá ẩn biển cấm), MOD-04c (1:3, giữ biển cấm), MOD-06a (2:126, 2:127 hiện biển cấm), MOD-06c (2:108, ô cài ẩn biển cấm). Sửa luôn chỗ ghi nhầm ĐNTĐ-16 thành ĐNTĐ-17. | Ca đúng qua; ca đảo chế độ biển cấm bị chặn. |
| ĐNTĐ-18, A: gộp nút nhãn đôi theo nút icon | Danh sách cho phép: DOCK-01b (2:150, 2:63 — khác bản sao ở khoá B6), DOCK-01c (2:43 — `Twinkles`), DOCK-01d (2:38 — `Order`), DOCK-02 (2:79 — `SetLowSecurity`). | Xoá đúng thì qua; xoá mà nút icon giữ lại bị đổi thì bị chặn. |
| ĐNTĐ-19, A: không nhấp nháy | Mục COL-07: 15 phần tử của v26 được đổi `Twinkles` về 0, hiệu lực ở AP3 đến AP5. Bộ gác chỉ cho đổi State của phần tử cũ qua trường `trang_thai` của mục cho phép. Luật kiểu vẫn chặn mọi `Twinkles ≠ 0` trên màn v28. | Đổi về 0 có khai thì qua; đổi phần tử ngoài danh sách hoặc đổi sang giá trị khác thì bị chặn. |

**Một lỗ của bộ gác lộ ra khi áp ĐNTĐ-18, đã bịt.** Phép "bản sao còn nguyên" (điều kiện để được xoá nút nhãn) bỏ qua mọi khoá nằm trong `khac_ban_sao`, nên xoá nút nhãn vẫn qua khi khoá B6 của nút icon giữ lại bị gỡ. Nay phép này chỉ bỏ qua khoá mà chính một mục cho phép cho nút icon đổi. Đề nghị Codex thử phá chỗ này.

### 7.2 Công cụ (PH-52)

`mcp-dpa\dpa_writer.py`, hàm `_rebuild_screen`: giữ các mục nằm giữa `[Screen]` và phần tử đầu tiên (ví dụ `[AuxKeyElement]`); nếu gặp mục phụ nằm xen giữa các phần tử thì dừng, không đoán. Thêm ca `test_rebuild_screen_giu_muc_phu_sau_screen` vào `test_writer_regressions.py`: 6/6 đạt; hồi quy core và parser đạt. `test_writer.py` cho 3/8, và bản công cụ trước khi sửa cũng cho 3/8 — lỗi có sẵn, không thuộc việc này. Bản trước khi sửa: `dpa_writer.py.20261005_truoc-PH52.bak`.

### 7.3 Hồ sơ Rev 6

`script\sua_rev6.py`: 15 phép sửa, mỗi phép khớp đúng một chỗ (KE-HOACH 7, 00_HO-SO 4, Phụ lục C 4). `script\kiem_rev6.py`: 16/16. Bộ 65 mã yêu cầu không đổi. Thiết kế G1 (mockup, `STYLEGUIDE.md`, `tokens.json`) giữ nguyên mã băm; chỗ nào Rev 6 khác chi tiết mockup thì ghi ở KE-HOACH mục 12. Yêu cầu đổi chữ: R-TXT-02, R-COL-07, R-MOD-04, R-MOD-06; quy tắc DG6. Bản Rev 5 lưu ở `luu-tru\Rev5\`. B0 sau khi đổi mốc gốc: đạt.

### 7.4 Kết quả test trên mã đã chốt

| Phần | Sau khi sửa CX (bảng đầu) | Sau khi áp L22 |
|---|---|---|
| Đơn vị | 162/162 | **181/181** |
| Dựng | 12/12 | **12/12** |
| Biên dịch + lint | 11/11 | **11/11** |
| HMIApp, chạy riêng | 94/94 | **96/96** (hai lượt) |
| HMIApp, lượt nằm trong `test_v28.py het` | — | **77/93 — không đạt** (PH-59) |

**PH-59, còn mở.** Trong lượt `het`, phiên HMIApp của bản chữ vẽ lúc chạy bị vẽ nhoè cả màn ở cả 8 ảnh: 6898 đến 7019 điểm khác ảnh đối chứng ngoài ô chữ trên màn 90, 1194 trên màn 91. Cùng phiên đó, chạm vào nhãn ô lệnh không ăn. Phiên đối chứng ngay trước và hai phiên của bản ảnh chữ ngay sau đều nét. Bản này không có ảnh chữ và không có `Twinkles`, nên điều kiện của PH-58 không có mặt; số điểm khác lại gần bằng ảnh nhoè của PH-58 (6891). Chạy lại riêng phần HMIApp trên đúng các bản dựng đó: 96/96. Thí nghiệm `thu-nghiem\AP2\thi_nghiem_ph59.py` (16 phiên bật – chụp – tắt xen kẽ hai bản, mỗi phiên 2 ảnh): 16/16 nét, ảnh trùng từng điểm. Ảnh chụp được cắt đúng 1024 × 600, không co giãn.

Điều rút ra được: bộ đo bắt được hiện tượng; nguyên nhân chưa rõ; kết luận của PH-58 có thể chưa đủ. Claude không thêm cơ chế tự chạy lại vì nó sẽ che hiện tượng. Ảnh của phiên lỗi đã bị lượt chạy sau ghi đè; còn giữ nhật ký của lượt đó và hai ảnh phóng to (`bang-chung\L22-20261005\`).

Ảnh đã soát bằng mắt (`to_AP2_chay.png`): nút chế độ khi khoá hiện "Đang có mẻ", icon khoá, nhãn chế độ, không còn biển cấm đè chữ. Trạng thái c của bộ test (START bị khoá trong lúc nhãn là "Dừng chương trình") vẫn cho biển cấm đè chữ; như đã nói ở mục 3, trạng thái đó không có khi vận hành với macro C.5.

### 7.5 Mã băm thay cho mục 6

| File | sha256 (16) | Dòng |
|---|---|---|
| `_script\ui_kit_v28.py` | `6d8979e57bcc4167` | 786 |
| `_script\ui_parts_v28.py` | `c71fbc2cf0324232` | 606 |
| `_script\ui_guard2.py` | `40a1c7c201aa6ba4` | 769 |
| `_script\ui_macro28.py`, `mau_macro_c5.py` | không đổi | |
| `_script\test_v28.py` | `8bc11d44399a3987` | 1357 |
| `thiet-ke\cho-phep-doi-chuc-nang.json` | `7b0dd419f5f03d67` | |
| `thu-nghiem\OTL30A-T-AP2.dpa`, `-0` | `5328f2058938451e`, `03b4f579402b8bd8` | |
| `thu-nghiem\OTL30A-T-AP2A.dpa`, `-0` | `3041975dd90439df`, `c5055da805fa8f89` | |
| `ket-qua_don-vi.json`, `ket-qua_dung.json` | `adc76f38718cc22e`, `27f2a31d1aef0d35` | |
| `ket-qua_bien-dich.json`, `ket-qua_chay.json` | `417f8e2f0040bd8f`, `5db5361ef9035ec4` | |
| `to_AP2_chay.png`, `to_AP2_anh.png` | `c4fbd2b009cc9863`, `77983ffad55900fa` | |
| `thi_nghiem_ph59.py`, `ket-qua_ph59.json` | `41bf56f69c4ede17`, `db86495e045f8a49` | |
| `mcp-dpa\dpa_writer.py`, `test_writer_regressions.py` | `4f8a90875d9fd33d`, `def907e16bb82921` | |
| `KE-HOACH-v28.md`, `00_HO-SO-CHUAN-BI.md`, Phụ lục C (Rev 6) | `43168809b954dcae`, `e3ff1950a830c7ef`, `d8bb507cd68ba866` | |

### 7.6 Việc còn lại sau mục này

1. PH-59 mở (trên).
2. ĐNTĐ-15 còn nợ phép kiểm trên panel thật: dấu tiếng Việt và Arial Narrow của chữ vẽ lúc chạy (AP0-P).
3. Giới hạn 1 đến 8 và 10 của mục 5 giữ nguyên.
4. Không còn quyết định nào chờ chủ máy. AP3 cần cổng G2 đạt và lệnh "làm AP3". Chưa nạp, chưa commit, v26 và v27 không đổi mã băm.
