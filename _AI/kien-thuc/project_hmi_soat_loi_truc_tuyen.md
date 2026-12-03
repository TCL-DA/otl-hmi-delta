---
name: project_hmi_soat_loi_truc_tuyen
description: "Soát lỗi HMI OTL-30A: 02/10 đếm ~1.941 (THỔI PHỒNG); 03/10 sửa ra v24 rồi v25 (AB thanh dưới, bảng History/OpLog, màn 19 so sánh có dữ liệu, trống 49 rpm) — CHƯA NẠP panel"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-03T06:32:27.893Z
---

## ⭐⭐⭐ 03/10/2026 tối — BẢN MỚI NHẤT `OTL-30A-AI-1002-v26.dpa` (CHƯA NẠP panel)

v26 = v25 dọn gọn.
- Bỏ 5 màn không có đường vào (4, 7, 21, 22, 31). Đã đối chiếu: firmware không đổi màn, không macro hay Lua nào mở chúng.
- Bỏ 13 phần tử trùng bị che ở màn 12. Giữ bản trên cùng.
- File −7,7 %. Runtime 21/22 màn giống v25 từng điểm ảnh.
- Sao lưu v25 ở `_archive\261003_truoc-don-gon\`.
- Chi tiết: `_SOAT-LOI-OTL30A\v26_THAY-DOI.md`.
- Ảnh đánh giá (v23 vs v25, chức năng, A/B khoá firmware, dọn gọn): `_SOAT-LOI-OTL30A\anh-ket-qua-261003\`.

## ⭐⭐ 03/10/2026 chiều — bản `OTL-30A-AI-1002-v25.dpa`
Thành chốt: trống max **49 rpm** (W40085 Gain 0,098 mọi màn), 3 việc còn lại "tự làm":
- Ô trống thanh dưới (2/3/31) → nút Afterburner W40012.
- Màn 10 bảng lịch sử 9.2.
- Màn 23 bảng nhật ký 9.5.
- Màn 19 so sánh hồ sơ nối dữ liệu thật + nút "Compare roast" ở màn 6/12/13.

Lint EN+VI = 0, đã đo runtime từng việc. Chi tiết: `_SOAT-LOI-OTL30A\v25_THAY-DOI.md`; sinh lại: `_script\make_v25.py`.

## ⭐ 03/10/2026 — ĐẾM LẠI ĐÚNG + ĐÃ SỬA ra `OTL-30A-AI-1002-v24.dpa` (CHƯA NẠP panel)
Con số 1.941 bên dưới là THỔI PHỒNG (Codex bác đúng: 116 "thiếu min/max" do đọc sai khoá, 454 "thiếu đơn vị"
là advisory…). Đếm lại bằng `dpa_exact_lint` trên bản biên dịch, cả EN + VI: v23 có ~45 lỗi hiển thị thật
(EN) + 37 ô dịch VI sai; v24 = 0, chỉ còn X7 **W40085** (màn 2 ×0,0966 vs màn 3 ×0,116 → 48,3 vs 58,0 rpm ở
50 Hz — chờ Thành cho tỉ số truyền trống). Chi tiết + việc chờ quyết:
`F:\Project\113_HMI\1_HMI_noVR_AI\_SOAT-LOI-OTL30A\v24_THAY-DOI.md`; sinh lại: `_script\make_v24.py`.
⛔ Báo cáo cũ ghi "$M52 DotNum lệch" là SAI (Gain 10 bù) — đã sửa luật X7.


Phiên **02/10/2026**: nối vào panel OTL-30A đang chạy, soi **27/27 màn**.
Panel ở `169.254.116.153` (tìm bằng `arp -a`, MAC `00-18-23` = Delta).
Panel chạy đúng `F:\Project\113_HMI\1_HMI_noVR_AI\OTL-30A-AI-1002-v21.dpa`
(màn 1 render từ file khớp 100% ảnh VNC).

**Kết quả: 48 lỗi trình bày/chức năng + 4 lỗ an ninh. CHƯA SỬA GÌ.**

## Cập nhật 02/10 chiều — bản tổng hợp ~599 lỗi (báo cáo đầy đủ)

Thành yêu cầu gom **≥300 lỗi** (bỏ lỗi dịch, coi mọi thứ tiếng Anh), tập trung UI/UX,
kèm ảnh + video. Báo cáo ở **`F:\Project\113_HMI\1_HMI_noVR_AI\_SOAT-LOI-OTL30A\`**:
`bao_cao_loi.md` (683 dòng) · `loi_chi_tiet.json` · `anh-man-hinh\` (27 màn render + 2 ảnh VNC live)
· `video-luot-man.mp4`.

- **PHẦN A — máy bắt, có địa chỉ (đã trừ dịch): 548 lỗi.** Chạy bằng `t_lint.py` trong
  `F:\Project\112_Quanly\mcp-dpa`, **monkeypatch `t_lint._hits` bỏ giới hạn 80** mới lấy đủ.
  Phân bố: nút nhỏ 328 · tương phản 95 · chồng lấn 57 · xung đột ghi 50 · mồ côi 6 ·
  thập phân 5 · macro nặng 3 · an ninh 3 · báo động trùng 1.
- **PHẦN B — soi mắt 27 màn render: 51 mục UI/UX** máy không bắt (icon mờ/vỡ bitmap,
  dead space nửa màn, hộp thoại không căn giữa + thiếu Cancel ở màn 8/11, màn 10/23 trống trơn,
  tiêu đề MANUAL/AUTO trôi nổi, nhãn cắt "[ DO_T", đơn vị "P/a" chồng, "Hand" đôi màn 4,
  nav Back/Next/Exit cùng 1 icon mũi tên 2 chiều, màn 21/22 menu cam kiểu cũ lệch style…).
- **PHẦN C — Pass 2, chiều lỗi máy đo bổ sung: 417 mục** (`gen_report2.py`, `loi_pass2.json`):
  lệch canh hàng 1–6px **269** · sát/tràn mép màn <3px **83** · nút cùng loại khác cỡ **28** ·
  trượt tương phản AAA 7:1 **17** · màu dùng ≤3 lần (palette loạn) **14** · chữ <12px **3** ·
  nút sát nhau <4px **3**. Mức độ: C3/C4/C6 nhẹ (đồng đều), C2 vừa, C1/C5/C7 nặng vừa.

- **PHẦN D — Pass 3: 229 mục** (`gen_report3.py`, `loi_pass3.json`+`loi_pass3b.json`):
  nút trượt chuẩn ergo 160×90 **22** · font không đồng nhất cùng loại **34** · nút tỷ lệ quá dẹt/cao **32**
  · hàng nút khoảng cách không đều **3** · [khuyến cáo] lề mép 3–8px **138**.

- **PHẦN E — Pass 4, lỗi HIỂN THỊ: 549** (`loi_pass4.json`+`loi_pass4b.json`): **E1 chồng CHỮ/SỐ/ẢNH 91**
  (Phần A chỉ tính nút-nút, nên text-on-text như "123.123.4" lọt lưới — đây mới bắt) · E7 trùng địa chỉ đọc 4
  · [cần rà] E2 số không có đơn vị kèm 454 (gồm cả field mm:ss/đếm, nên tách advisory).
- **PHẦN F — điểm THIẾU THÔNG MINH: 147**: **S3 ô nhập KHÔNG giới hạn min/max 116** (nhập bừa giá trị
  nguy hiểm — genuine) · S2 nút phá huỷ 11 · 20 điểm định tính (History/Log trống, Delete thiếu Cancel,
  đổi mode không hỏi trước, RoR không mũi tên, profile số thập phân, thiếu nút dừng gas khẩn cấp…).

**TỔNG CỘNG: ~1.941 lỗi/vấn đề** (A 548 · B 51 · C 417 · D 229 · E 549 · F 147). `bao_cao_loi.md` = 2131 dòng.
Cách sinh: `gen_report.py`→`append4.py` trong scratchpad (monkeypatch `t_lint._hits`; `model()` của dpa_core).
⛔ nhớ tách tier "chắc chắn" vs "cần rà/advisory" để báo cáo không bị coi là độn số.

⛔ **BẪY đã tránh: "###"/"####" trong ảnh RENDER không phải lỗi** — chỉ là ô bind register
chưa có dữ liệu sống (màn 5 render ### nhưng VNC live hiện 15/35/55). Đừng tính ### là lỗi hiển thị.

Render toàn bộ màn: `dpa_render_all`. Dựng video: `ffmpeg -f concat` (đường dẫn phải là
Windows tuyệt đối C:/…, KHÔNG dùng $PWD của Git Bash → ra /tmp/ ffmpeg không mở được).

Năm lỗi nặng nhất:

1. **Chiều khoá interlock ngược** — `rwHMICoil()` ép `B6 = 1` mỗi vòng quét, mà nút
   *Loader* (`InterLockVar = {Link2}1@B6`, `ViewMode = 1`) **đang hiện biển cấm**
   ⇒ bit 1 = KHOÁ. Bản vá 02/10 đảo 9 lệnh `LOCK_*` là **ngược**, đang khoá chết
   Loader · Drum+Air · Mixer · Cooling + Switch to AUTO + PC Control khi máy RẢNH.
   Sửa ở `include/Modbus_Master.h` + `include/Program.h`.
2. Hộp thoại xoá (màn 8 YES/NO và 11 DELETE ALL) **chỉ có nút Delete, KHÔNG có Cancel**.
3. Màn 10 History và 23 Operation logging **trống trơn, chỉ có nút Back**.
4. Màn 1: nút trong suốt `Goto Screen_004` (12,66, 676×56) phủ bảng cảnh báo →
   biển cấm đè giữa dòng `287 - Mb Vacuum Error`.
5. Màn SELECT đặt **(105,0)** thay vì căn giữa **(162,45)**.

Chồng chữ nát ở màn **2, 3, 4, 6/12/13, 9, 16, 20**. Màn 6 lặp y nguyên 3 lần.
6 màn mồ côi (4, 7, 19, 21, 22, 31) — trong đó **SAVE PROFILE (7) không ai gọi**.
Màn 21, 22 còn là bản SELECT nút CAM kiểu cũ, lệch phong cách với màn 1 đã làm lại.

⛔ **`dpa_soat_nhanh` báo `tong_loi: 0`** mà mắt thấy đầy lỗi — máy lọc hết vào
`cham_mep`/`tam_lot_tron`. `dpa_lint_score` thật hơn: **66/100**
(328/356 nút nhỏ hơn 136×76 · 499/1096 chuỗi chưa dịch · 95 tương phản kém).

**An ninh panel (chưa vá, sửa ở menu System Setting của panel chứ không trong .dpa):**
VNC 5900 **không mật khẩu và bấm được** · 5800 mở · Modbus TCP 502 **ghi được**
`$M0–$M1023` không xác thực · 12348 Remote Control + Lua debug **mật khẩu mặc định**.

⚠ BT/ET trên màn là **số mô phỏng** từ BT Serial Tester — đã kết luận nhầm
"đầu đo BT treo" một lần. Xem [[project_bt_serial_tester]].

Cách nối + mọi bẫy đã ghi vào skill `dopsoft-dpa`:
`references/hmi-truc-tuyen.md`. Liên quan [[project_ban_giao_otl30_0210]],
[[project_hmi_otl30_ban_1001_final]], [[feedback_khong_tu_bam_chuot_phim]].

⚠ Auto mode chặn bấm chuột VNC với lý do **`Remote Shell Writes`** — chụp thì qua.
Muốn AI tự soi tiếp trên máy thật thì chủ máy phải thêm quyền Bash.
