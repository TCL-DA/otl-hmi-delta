# Biên bản thử nghiệm T-SVG — icon vector trong kho ảnh

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.3 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Icon `.svg` đưa vào kho ảnh (Picture Bank) có được vẽ dạng vector lúc chạy không? |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Phóng 4× không vỡ hạt ở cả hai cỡ 40 px và 80 px (vẽ vector) |
| **Kết luận** | **❌ Kho ảnh không chứa vector. 🟨 Thay bằng PNG vẽ sẵn đúng cỡ, hoặc nguồn lớn thu nhỏ; không kéo giãn lên.** |
| Mức bằng chứng | E3 cho độ sắc lúc chạy (HMIApp trên PC) · E2 cho định dạng kho ảnh (đọc cấu trúc `.dpa`) |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-SVG.dpa` `ab7736c2f32b1718` |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` (bộ mô phỏng `100_Series\100`) · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `build_T.py SVG` → `bien_dich.py SVG` → `chay_T.py SVG` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.1); đã đối chiếu `T-SVG\ket-qua.json` và soi lại ảnh ghi "đã soi" |

## 1. Mục tiêu

KE-HOACH §5.5 ghi "SVG: dùng SVG gốc nếu thử T-SVG đạt". Cần biết icon co giãn được không vỡ hạt, hay phải vẽ sẵn từng cỡ.

## 2. Cách làm

- Icon `fan.svg` (bộ Lucide). Màn thử 90 (nhân bản màn 23, xoá hết phần tử), 6 nút.
- Bản ghi ảnh trong kho của `.dpa` là DIB 32 bit, không có chỗ chứa vector. Vì vậy công cụ nạp ảnh phải đổi SVG thành bitmap trước khi đưa vào kho.
- Ba cách đưa ảnh vào nút:
  - **A** — nguồn 48 px, kéo về ô 40 px và kéo lên ô 80 px;
  - **B** — vẽ sẵn 36 px và 76 px, không kéo;
  - **C** — nguồn 192 px, thu về ô 40 px và ô 80 px.
- Đo: chụp màn, cắt từng nút, đếm số màu, số điểm đậm và số điểm tông trung gian. Tỉ lệ trung gian = trung gian / (đậm + trung gian). Tỉ lệ càng thấp, nét càng sắc.

## 3. Số đo

| Nút | Cách | Ô (px) | Số màu | Điểm đậm | Điểm trung gian | Tỉ lệ trung gian |
|---|---|---|---|---|---|---|
| A40 | nguồn 48 kéo về 40 | 40 | 245 | 346 | 229 | 0,398 |
| A80 | nguồn 48 kéo lên 80 | 80 | 633 | 1 391 | 838 | 0,376 |
| B40 | vẽ sẵn 36, không kéo | 40 | 130 | 279 | 157 | 0,360 |
| B80 | vẽ sẵn 76, không kéo | 80 | 198 | 1 423 | 309 | 0,178 |
| C40 | nguồn 192 thu về 40 | 40 | 144 | 376 | 160 | 0,299 |
| C80 | nguồn 192 thu về 80 | 80 | 296 | 1 592 | 352 | 0,181 |

Ở ô 80 px, vẽ sẵn (0,178) và nguồn lớn thu nhỏ (0,181) sắc như nhau; kéo giãn lên (0,376) mờ gấp đôi. Ở ô 40 px ba cách chênh ít (0,299–0,398).

## 4. Bằng chứng

- `T-SVG\ket-qua.json`
- `T-SVG\to_icon_phong-to.png` — đã soi: A80 nhoè viền; B80 và C80 nét gọn.
- `T-SVG\man90.png`, `T-SVG\icon_A40.png` … `icon_C80.png`
- Lần chạy hỏng: `OTL30A-T-SVG1_sai-offset-anh.dpa` `224c832bda16900a`, `T-SVG\lan1_anh-cu\`

## 5. Kết luận

- ❌ Tiêu chí "vẽ vector" không đạt: kho ảnh chỉ chứa bitmap.
- 🟨 Icon dùng PNG vẽ sẵn đúng cỡ từng ô, hoặc nguồn 4× thu nhỏ. Cấm kéo giãn lên.

## 6. Ảnh hưởng tới kế hoạch

- KE-HOACH §5.5, dòng "SVG: dùng SVG gốc nếu thử T-SVG đạt": bỏ → **ĐNTĐ-02**.
- PHU-LUC-B: K25 giữ 🟨 (PNG vẽ sẵn); phần "SVG gốc 🔷" thành ❌. Hàng "SVG" ở B.4 ghi ❌ cho kho ảnh.
- AP1 và AP2: bộ icon xuất PNG theo đúng cỡ ô của lưới; script kiểm phải chặn ảnh bị kéo giãn lên.

## 7. Bẫy đã gặp, giới hạn

- **PH-23:** `dpa_el_set_picture` không cập nhật `PictureOffset`. DIAScreen đọc ảnh theo offset nên vẽ ảnh cũ. Lần 1 hỏng vì thế (hộp icon đo được 40 × 22 px thay vì 38 × 38 px). Bản đạt dùng hàm `gan_anh()` trong `build_T.py`. Công cụ chưa sửa.
- Chưa thử nhập `.svg` bằng chính giao diện DIAScreen (quy tắc cấm tự bấm giao diện). Kết luận dựa trên định dạng bản ghi kho ảnh trong `.dpa`.
- Độ sắc trên panel thật (65 536 màu) chưa đo.
