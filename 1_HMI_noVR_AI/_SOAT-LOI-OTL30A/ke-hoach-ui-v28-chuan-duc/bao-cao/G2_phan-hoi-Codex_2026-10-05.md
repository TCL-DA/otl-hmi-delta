# Phản hồi Codex — AP2, cổng G2, HMI OTL-30A v28

Ngày 05/10/2026. **G2 CHƯA ĐẠT: cần sửa 8 mục dưới đây trước khi nghiệm thu AP2.**

Bộ test hiện có đạt toàn bộ khi chạy lại, nhưng các ca đối kháng cho thấy bộ gác và phép đo có thể báo đạt sai. Chưa kết luận các DPA đối kháng đã gây hành vi lỗi trên panel thật.

## Bằng chứng và phạm vi

Đã đọc báo cáo G2 mục 7, bốn file Python, danh sách cho phép, bảng R-MOD, STYLEGUIDE, NGU-NGHIA và sổ tay AP2. Review logic dùng GPT-6 Astra high; review test/thành phần dùng GPT-5.6 Sol high. Codex chính kiểm lại trực tiếp ba ca DPA và bốn probe test rồi tổng hợp.

- B0 trước/sau review: 33/33 mã băm khớp; v26/v27, firmware, hồ sơ Rev 5 và thiết kế G1 giữ nguyên.
- Bốn file Python khớp báo cáo Claude: Kit 62183c74535fc857, Parts b9c2aecb8b005837, Guard 667c91c6364a78b3, Test e7b2015b0f57a410.
- Chạy đủ bốn hàm của `test_v28.py het`, chỉ đổi TN/RA/BAN/TEN trong bộ nhớ để giữ bằng chứng cũ. **58/58 đơn vị, 8/8 dựng, 9/9 biên dịch/lint, 17/17 HMIApp; mã thoát 0.** DIAScreen biên dịch mới 41 s và 39 s, không sập/cảnh báo kho ảnh.
- Hai DPA dựng lại khớp mã băm bản Claude: 75426ac0257ba07f và a3fdc439c0144439.
- Đã xem nội bộ tờ tổng hợp EN/VI hai bản. Bản chữ vẽ lúc chạy có 213 lượt đo; bản ảnh vẫn có lề thiếu đã ghi nhận. HMIApp là E3, chưa có panel E4.

[Kết quả bộ test](../bang-chung/Codex-G2-20261005/test-hien-co/), [11 ca DPA đối kháng](../bang-chung/Codex-G2-20261005/guard/results.json), [script probe test](../bang-chung/Codex-G2-20261005/test-doi-khang/probe.py), [kết quả probe test](../bang-chung/Codex-G2-20261005/test-doi-khang/results.json).

DPA và script tái hiện guard nằm trong `bang-chung/Codex-G2-20261005/guard/`. Cả 11 ca chạy G.chay trả 0 lỗi chức năng; không kiểm kiểu ở các probe này (`kieu=()`). Chưa biên dịch/runtime các bản đối kháng. Ảnh kiểm nội bộ lưu tại `F:/Kho-anh/04_Icon-HMI/Codex-G2-20261005-080702/`; không bàn giao bộ ảnh review.

## Các lỗi cần sửa

### G2-CX-01 · P1 — Kiểm macro quá rộng

Vị trí: `_script/ui_guard2.py:111–128,152–155`, MOD-07a/MOD-07b trong danh sách cho phép.

Ba ca DPA vẫn qua: thay toàn bộ START 2:10 bằng `{Link2}1@W40001 = 1`; thêm `FILL({Link2}1@W40000, 0, 2)` phủ W40001; bỏ IF/ELSE/ENDIF và chỉ nhắc B12/B13 trong chú thích. Bộ gác chỉ kiểm tên macro START, chuỗi địa chỉ và tập dòng, chưa giữ ngữ nghĩa/luồng điều kiện.

**Tiêu chí nhận:** nhận diện đích và dải ghi; bỏ chú thích khi kiểm logic; giữ cấu trúc điều kiện ngoài phần cho phép; START phải khớp C.5 hoặc có test hành vi từ chối START sai và giữ STOP. Ba ca trên phải bị chặn, bản đúng phải qua. Phép gán/FILL trực tiếp với biến thể khoảng trắng/hoa thường đang được chặn. Không dùng MOV chưa xác minh cú pháp làm finding chính.

### G2-CX-02 · P1 — Vân tay thiếu địa chỉ/kênh đồ thị

Vị trí: `_script/ui_guard2.py:40–44`.

`range(10)` chỉ lấy ValueCopyAddr0..9; nguồn có kênh 1..60. Bật CurveEnable10/EnableAnchorLine rồi đặt ValueCopyAddr10 tới W40001 vẫn qua; guard chỉ ghi nhận EnableAnchorLine theo CUR-01. Đổi TriggerVar của 2:108 hoặc WriteLink của 2:10 cũng lọt. Chưa khẳng định runtime đã thực thi đích chép này.

**Tiêu chí nhận:** lấy đầy đủ khóa địa chỉ/chế độ truy cập theo schema và miền kênh thật; test kênh 10/60, TriggerVar, WriteLink. Chỉ các đích CUR-01 mới được đổi. MemPos1/CurveEnable1 là khóa cần phân loại tiếp, không tự coi mọi đổi nét đồ thị là lỗi an toàn.

### G2-CX-03 · P1 — Phần tử mới thiếu khóa vẫn được duyệt

Vị trí: `_script/ui_guard2.py:163–170`, mục DNTD-11b.

Thêm ô nhập $M23 trên màn 6 với InterLockVar=None, InterLockLevel=1 vẫn qua dù danh sách yêu cầu B8. Tập cn không bao gồm ràng buộc InterLockVar.

**Tiêu chí nhận:** so mọi ràng buộc khai báo, gồm địa chỉ, khóa, chiều khóa, kiểu/giới hạn cần thiết. Thiếu B8 hoặc sai chiều phải trượt; bản đúng phải qua.

### G2-CX-04 · P2 — Xóa không kiểm điều kiện

Vị trí: `_script/ui_guard2.py:140–144,177–179`; MOD-01a, DOCK-02, SRC-01, DNTD-11, C4-M11.

Xóa màn 3 nhưng giữ 1:24 trỏ màn 3 vẫn qua. Ca phá dùng force=True để kiểm guard độc lập; writer thông thường đã chặn. Trường dieu_kien chỉ là chữ.

**Tiêu chí nhận:** bắt tham chiếu treo; kiểm ô thay thế $M23/$M11 trên cùng bản bàn giao. Điều kiện ngoài cấu trúc phải có chứng cứ gắn đúng phiên bản trước khi mở quyền xóa; thiếu chứng cứ thì chặn.

### G2-CX-05 · P2 — Mất chữ hoặc mực sát viền có thể báo đạt

Vị trí: `_script/test_v28.py:459–506`.

Ảnh trắng trả do_le=0 mục nhưng kiem_le vẫn DAT. Với hộp thật 90:1, mực cách mép 1 px bị bỏ hoàn toàn, đối chứng 7 px được đo. Nhánh tu_mat co 6 px mỗi mép, loại vùng cần đánh giá. Lọc hàng/cột 85% còn cần ca chữ ngắn/hộp hẹp.

**Tiêu chí nhận:** so tập key chữ dự kiến hiện với tập đo; ảnh trắng/thiếu chữ phải trượt. Ca lề 1/4/7 px phải đo được và trượt, 8 px đạt; không crop bỏ vi phạm trước phép đo.

### G2-CX-06 · P2 — Claim ngôn ngữ/số dòng vượt phép kiểm

Vị trí: `_script/test_v28.py:378–392,611–631`.

muc_anh_chu bỏ ink rỗng và chỉ kiểm chiều cao không vượt trần, chưa chứng minh đủ ảnh/đúng số dòng. Màn 91 chỉ so toàn ảnh khác nhau; màn 90 VI không xác nhận chữ VI. EN90a và VI90a có trạng thái biển cấm START khác nhau ở cả lần Claude và lần chạy lại. Vector A không cố định B3 trong khi macro nền có thể ghi B3; không kết luận đây là lỗi dịch chữ.

**Tiêu chí nhận:** kiểm key/count/ink và số dòng thật; so crop nhãn EN/VI, cố định B3/W40001/W40151 trước từng ảnh. Chạy cùng ma trận tương tác cho cả chay/anh; hiện nhánh tương tác chỉ chạy cho chay.

### G2-CX-07 · P2 — Không giữ giới hạn rong_dong

Vị trí: `_script/ui_kit_v28.py:102–120`, `_script/ui_parts_v28.py:339–361`.

Probe WWWWW, cỡ16 thường, chay, hộp80, rong_dong72: rộng trung bình71.25, cận trên76; vẫn được nhận một dòng. Hàm so trung bình với72 nhưng cận trên với80; nhánh CRLF cũng bỏ mức giới hạn riêng.

**Tiêu chí nhận:** so cận trên với giới hạn dòng riêng ở mọi nhánh, gồm CRLF; probe phải từ chối/ngắt đúng hợp đồng, không tự hạ font dưới chuẩn.

### G2-CX-08 · P2 — khoa giữ InterLockLink=0

Vị trí: `_script/ui_kit_v28.py:374–385`.

Phần tử đã có InterLockVar và InterLockLink=0: gọi khoa xong Link vẫn0. Hàm chỉ chèn Link khi chưa có Var. Đây là lỗi hợp đồng đầu ra liên động; chưa đo runtime ca này.

**Tiêu chí nhận:** đảm bảo Link/Var/Level sau mọi đường vào; Link thiếu/0 khi Var đã có phải được chuẩn hóa Link=1 hoặc từ chối. Kiểm địa chỉ bit và integration assertion cho các thành phần mang giao diện khóa.

## Các giới hạn và ĐNTĐ

Chưa thấy lỗi thứ tự khóa trên các đường gọi chuẩn đã kiểm: khoa chèn Link/Var trước Level; con_tro_do_thi giữ vị trí khóa sẵn có. InterLockViewMode chưa có vân tay cần bổ sung tiêu chí hiển thị. Bảng cảnh báo trước AP4, W40066/67 trước AP3, công tắc chưa có mockup và PH-24 giữ các giới hạn Claude đã ghi.

- ĐNTĐ-15: bằng chứng PC ủng hộ A; đề nghị có điều kiện kiểm dấu Việt/Arial Narrow và tốc độ trên panel; đường lùi B cần cùng test tương tác.
- ĐNTĐ-16: chưa đề nghị mặc định duyệt chữ chạm biển cấm. Cần đo mọi trạng thái/hai ngôn ngữ hoặc trình bố cục không chạm để chủ máy chọn.
- ĐNTĐ-17: số nguyên trống có bằng chứng; bốn mục còn lại để chủ máy quyết theo giá trị dài nhất/ngữ nghĩa. Codex chưa duyệt thay.

## Bàn giao

Ưu tiên CX-01/02/03, rồi CX-04…08. Thêm ca đối kháng và ca đúng vào bộ kiểm. Chạy lại phần chịu ảnh hưởng; đổi Kit/Parts thì dựng, biên dịch và kiểm runtime hai candidate. Chỉ đề nghị thông qua G2 khi ca sai bị chặn, ca đúng đạt và claim khớp điều đo.

Đây là tài liệu phát triển trong hồ sơ HMI. Không sửa mã sản phẩm, không nạp, không commit, không mở AP3, không thay Rev 5/mốc G1/quyết định chủ máy.
