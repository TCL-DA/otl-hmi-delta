# L46 — Bàn giao phiên (06/10/2026 tối) — đợt F: cờ HMI sang bit nội bộ

Chủ máy về nhà: **không còn panel thật + board** cho tới lần sau. Phần làm được ở nhà: bộ gác, test đơn vị, HMIApp.
Phần chỉ làm được ở xưởng: nạp AP4F, thử khoá trên panel thật, quay clip, chạy lâu.

## 1. Vì sao có đợt F (đã đo trên panel thật — xem memory `reference_panel_that_coil_link2`)

Sau `{Link2}1@Bn` (link Modbus RTU, panel làm máy phụ) panel thật có HAI vùng nhớ:
- ẩn / hiện (VisibleVar) đọc vùng macro HMI ghi;
- đèn (ReadVar) và khoá liên động (InterLockVar) đọc vùng board ghi.

Hệ quả (cả v26): cờ HMI tự tính B3 (START), B4 (xoá), B8 (nhiệt nạp), B12 (chế độ), B13 (gas), B10/B11… → đèn luôn 0, khoá **không khoá**.
Coil board ghi (B1, B2, B6) → ẩn / hiện ra rác, nhấp nháy. Bit nội bộ `$n.0` chạy đúng cả ba. HMIApp không lộ lỗi này.
Chủ máy duyệt: **"Sửa luôn theo hướng đó"**.

## 2. Đã làm (chưa commit sản phẩm — commit WIP kèm file này)

| File | Nội dung |
|---|---|
| `_script/ui_g4f.py` (mới) | `CO_HMI` = B3,4,5,8,10…19 → `$9(20+n)`; `NenNoiBo` chèn `$9xx = 1/0` sau mỗi BITON/BITOFF trong macro nền; `MACRO_DH` nối cuối macro đồng hồ ($928 theo W40023, $930/$931 theo $M47); `doi_tro` đổi mọi InterLockVar/ReadVar/VisibleVar `{Link2}1@Bn` → `$9xx.0`; `dung_f` / `gac_f` |
| `_script/ui_kit_v28.py` | `RX_KHOA_COIL` nhận cả `$9[23]x.0`; `COIL_BOARD` = B1,B2,B6: `them_chu(hien=(coil board, …))` dựng **đèn 2.1 trong suốt** thay chữ ẩn/hiện |
| `thu-nghiem/AP4/thi_nghiem_coil*.py`, `kiem_khoa_coil.py`, `kiem_coil3.py`, `coil/` | thí nghiệm T-COIL / T-COIL3 + kết quả |

Dựng: `python _script/ui_g4f.py dung` → `OTL-30A-AI-1006-v28-AP4F.dpa` (3fb79d52b95b712e), 57 khoá đổi, macro đồng hồ +16 dòng.
**Bộ gác: 72 vi phạm — chưa đạt.** (file AP4F.dpa không commit; dựng lại bằng lệnh trên.)

## 3. 72 vi phạm còn lại → cách xử lý

| Số | Loại | Xử lý |
|---|---|---|
| 28 | PHẦN TỬ mới đọc địa chỉ chưa khai (PH-63) `$9xx.0` | khai `$920.0…$939.0` vào `dia_chi_moi` (lý do L46) |
| 18+3 | ĐỔI khoá bảo vệ ngoài danh sách `{Link2}1@Bn` → `$9xx.0` (cả `None`→`$9xx.0`: 2:110, 2:32) | mục cho phép mới L46 "đổi coil HMI → bit nội bộ" (bộ gác: chỉ cho đúng cặp Bn → $9(20+n).0) |
| 4 | ĐỔI theo MOD-04a / 06a / 06c nhưng khoá chưa đúng | thêm `thay_muc` cho `doi_phan_tu` trong `ui_guard2` (như đã làm cho macro) hoặc sửa giá trị bắt buộc của 3 mục đó sang `$9xx.0` |
| 12 | HÌNH / ĐÈN vẽ đè ≥ 50 % (PH-…): đèn chữ "Locked by controller" (vd 12:242 đọc B6, kiểu 3, ảnh `['','']`) đè nút dock 12:222/224 (khoá B6); tương tự 13:345/361 | `ui_guard2._luat_che`: miễn **đèn trong suốt chỉ có chữ** (Type 2, không ảnh, có chữ) như nhãn 10.6 — kèm ca phá + ca đúng |
| 4+2 | THÊM 25:93 / 6:326 / 12:151 / 13:326 (bản chép 2:67 / 2:74, InterLockVar `$928.0`) + XOÁ 2:74 / 2:67 thiếu phần tử thay | thêm `khac InterLockVar ['$928.0']` cho C4-M11b, DNTD-11b |
| 1 | Macro đồng hồ: phần nối cuối | mục `chi_noi_cuoi`, `duoc_ghi` ['$928','$930','$931'] |
| 1 | Macro nền: "$923 ra 0, bản gốc ra không ghi" | mục mới thay CAN-03 (`thay_muc`), `duoc_doi` + `$923…$939`, đặc tả `C5-nen-L46` trong `ui_macro28` (đầu ra $9(20+n) = đầu ra Bn) |

Viết các mục trên trong `script/sua_cho_phep_l46.py` (theo mẫu `sua_cho_phep_l42.py` / `l45.py`), thêm ca test vào `_script/test_v28.py` (`don_vi_l46`).

## 4. Thứ tự làm tiếp

1. Ở nhà: §3 → bộ gác 0/0/0 → `python test_v28.py don-vi` (đang 300/300) → HMIApp `kiem_c/d/e/l45.py` trên AP4F.
2. Kiểm thêm trên HMIApp: khoá START / chế độ / gas / xoá / nhiệt nạp theo `$9xx.0` khoá đúng; đèn "Locked by controller" theo B6.
3. `ghi_moc_l46.py`, `b0_kiem_moc_goc.py` thêm `thu_vien_AP4F`; báo cáo `AP4_thiet-ke-bo-sung_dot-BE.md` §14; `trang-thai.json`; commit.
4. Ở xưởng (khi chủ máy cho): chép AP4F sang tên khác trước (DIAScreen ghi đè file lúc nạp); nạp qua USB **không chụp VNC lúc nạp**;
   thử khoá thật (START B3, chế độ B12, gas B13, xoá B4, nhiệt nạp B8); bấm Start mẻ trên bàn để B2 = 1 kiểm đèn khoá board; quay clip 10 s + soi;
   chạy lâu `soak_panel.py`.

## 5. Trạng thái thiết bị (khi rời xưởng)

- Panel dự phòng 169.254.116.153 đang chạy **bản thử T-COIL3** (màn mặc định 90) — phải nạp bản chính lại. Sao lưu bản cũ: `sao-luu-panel-truoc-AP4E/`.
- Board trên bàn: FW-01 v3.13.0-rc1 + **enDebug=1** (bản build riêng; repo đã trả `Define.h:131` về 0). Cổng debug COM9 PL2303GT 57600.
