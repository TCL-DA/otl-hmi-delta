---
name: project-hmi-z64-z65-14-ngon-ngu
description: "HMI OTL-30 đa ngôn ngữ: Z64 dịch + Z65 cửa sổ cờ. 06/11/2026 CẮT CÒN 7 tiếng (EN VI AR PL FIL ID MS) = LO113, bỏ fr/ko/km/th/zh_TW/zh_CN/ja và hết cần phông cắt OTL*; LO113 chưa nạp panel"
metadata:
  node_type: memory
  type: project
  modified: 2026-10-21T05:13:34.672Z
---

**Đã làm 21/10/2026** (`113_HMI/1_HMI_noVR_AI/_script/`):
- `ui_da_ngon_ngu.py` (Z64): khe 0 EN · 1 VI · 2 fr · 3 ar · 4 pl · 5 ko · 6 km · 7 fil · 8 th · 9 zh_TW · 10 zh_CN · 11 id · 12 ms · 13 ja. Dịch ở `i18n/<mã>.tsv` (số theo `nguon.tsv`, `¶` xuống dòng, `dài‖ngắn‖ngắn hơn` = bản thay khi ô hẹp). Bề rộng = hộp − 6 px (giới hạn CỨNG).
- `ui_chon_ngon_ngu.py` (Z65): màn 37 (từ 15) + 38 (từ 1), 14 ô cờ ghi $M1535; tên bản ngữ vẽ bằng Chrome headless.
- `ui_phong_rieng.py`: cắt Microsoft JhengHei UI / YaHei UI / Yu Gothic UI / Malgun → `fonts/OTL*.ttf` (0,1–1 MB), cài HKCU. **Thêm câu mới vào tsv thì chạy lại file này trước Z64**, không thì panel hiện ô vuông.
- Nối `ui_zoom.lam`: Z65 rồi Z64 cuối. Excel soát: `i18n/BAN-DICH-14-NGON-NGU.xlsx`.
- Bản đang trên panel bàn thử: `AP4/nap/T-R0-1021-LO105.dpa` (từ `R0-1021-ZOOM105-NN`). Panel đang ở tiếng Việt.

**Web 6081 (21/10, cùng 14 ngôn ngữ):** sổ câu `i18n/web_nguon.tsv` (gom bằng `node i18n_web_gom.js` từ bảng EN của ui.html + xem_me.js), dịch `i18n/web/<mã>.tsv`, sinh `python i18n_web_xuat.py <ZOOM…-NN.dpa>` → `noVNC/i18n/<mã>.js` (DICH + MA_DICH = câu cảnh báo HMI theo mã) + `noVNC/i18n/co/*.png`. ui.html chọn ngôn ngữ ở `<head>` rồi nạp đúng 1 file; Cài đặt → Ngôn ngữ = lưới 14 cờ. Bản sao lưu trước khi sửa: `noVNC/_luu-tru/truoc-da-ngon-ngu_261021/`. Thêm câu web mới: chạy lại i18n_web_gom.js, dịch số mới, chạy i18n_web_xuat.py. Tệp tsv mất dấu cách cuối dòng → bộ sinh tự lấy khoảng trắng đầu/cuối theo câu EN.
- Z64 có thêm lượt hạ cỡ (tối đa 2) cho câu EN/VI gốc tràn hộp — chỉ câu ≥ 2 từ (`i18n/bao_cao_ha_co_goc.tsv`). Bản trên panel: LO107.
- Chuyển màn ~1 s là trễ cố định của panel (màn 27 ảnh cũng vậy; màn 2 không có ảnh tĩnh để gộp) — không làm 60 fps được.

**Bẫy đã gặp:**
- DIAScreen nhét NGUYÊN phông CJK vào gói nạp → panel báo "Insufficient space" (gói 71 MB). Phông cắt → 20 MB nạp được.
- Panel CẮT chữ / xuống dòng giữa từ ngay ở mép hộp; hộp có icon (nút PIN) hoặc hộp lấn dưới chữ bên cạnh ("Not installed" màn 1) thì máy đo không thấy — phải soi ảnh VNC.
- Mô phỏng PC không vẽ chữ Hàn/Khmer lúc chạy; màn thật vẽ đúng. dpa_exact_lint đo sai Thái/Khmer.
- Đổi ngôn ngữ trễ vài giây (macro đồng hồ $M1535 → W40057).
- Chuyển màn đo trên panel (chạm VNC): ~1 s mới bắt đầu đổi, xong ~1,2–1,5 s; EN và KO như nhau. Màn 37 mang 197 ảnh (đèn 14 trạng thái × 14 ô) — nên đổi sang ảnh tĩnh + đèn chỉ có ảnh ở trạng thái đang chọn.
- Lỗi CŨ của tiếng Anh: màn 1 ô Auto loader "Auto roast ≥ 2 batche/s:" bẻ giữa từ.

Liên quan: [[project-hmi-z63-the-rong-num]] · [[reference-diascreen-nap-qua-mang]]


## 06/11/2026 — CẮT CÒN 7 NGÔN NGỮ (chủ máy: "quá nhiều ngôn ngữ là không tốt")

Khe nay: 0 EN · 1 VI · 2 **ar** · 3 **pl** · 4 **fil** · 5 **id** · 6 **ms**. Bỏ fr, ko, km, th, zh_TW, zh_CN, ja
(không khách nào; và là toàn bộ chỗ cần phông cắt `OTL TC/SC/JP/KR` + Leelawadee → **không còn phải chạy
`ui_phong_rieng.py`**). Giữ `ar` vì panel thật 20/10 đã chứng minh chữ VẼ LÚC CHẠY nối chữ + phải sang trái ĐÚNG,
và có khách Dubai; bản dịch 7 tiếng bỏ đi vẫn nằm trong `i18n/`, muốn bật lại chỉ thêm dòng vào `LANGS` + `DS`.

- Sửa: `ui_da_ngon_ngu.LANGS` · `ui_chon_ngon_ngu.DS` (COT 5 → 4, mỗi hàng tự căn giữa: 4 + 3 ô) ·
  `ui_sua_soat.SO_NGON` và `MACRO_MOI` nay TÍNH theo `len(LANGS)` (trước ghim 14 → đổi khe là vỡ).
- Dựng: `ui_zoom.py <R0-1009-v28-R0.dpa> <ZOOM113-NN7.dpa>` rồi `ban_thu_lo.py` → `nap/T-R0-1106-LO113.dpa`.
  .dpa 2,24 → 1,81 MB; gói biên dịch 3,2 → 2,6 MB; `tran: 0`.
- Thêm câu 634 "Config" cho pl/fil/id/ms. 12 câu `°C`/dải số **cố tình không dịch** — đừng tưởng thiếu.
- ⚠ Đếm câu thiếu: tệp `i18n/<mã>.tsv` **KHÔNG có dòng tiêu đề** (nguon.tsv thì có). Bỏ dòng đầu là báo oan câu số 1.

**Máy mới 04/11 thiếu đồ nghề (đã vá 06/11):** chưa cài **Noto Sans** → mọi lần dựng chết `OSError: cannot open
resource` (đã cài máy-rộng vào `C:\Windows\Fonts`); `mcp-dpa/emu/dia_compile.py` + `otl_emu.py` ghim `DIAScreen 1.8`
→ nay tự dò (máy chỉ có 1.9.0.13), **`emu/dia_download.py` còn ghim 1.8 — vá khi cắm panel**; `t_emu.emu_shot` hay
trả tờ trắng → đã chụp lại tới khi có điểm tối. Bài `soi_ban_dung_emu` trên máy này chập chờn 26–27/31.

**Mã 414 hiện ngay khi mở bản mô phỏng** = `soi_ban_dung_emu.py` ghi `$990 = 414` rồi không dọn, trạng thái emu lưu lại.
Đã thêm bước dọn `$990/$943/$991/$817`. Không phải lỗi firmware/HMI.
