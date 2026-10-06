# Biên bản thử nghiệm T-HB — HMI tự biết board ngừng gửi

| | |
|---|---|
| Gói · bước nhật ký | AP0 · AP0.16 |
| Ngày thử | 04/10/2026 |
| Câu hỏi | Không sửa firmware, HMI có tự biết board ngừng gửi dữ liệu không? |
| Đạt khi (sổ tay `00_HO-SO-CHUAN-BI.md` §5) | Tìm ra cách báo mất board không cần firmware, hoặc kết luận phải chờ nhịp tim của FW-02 |
| **Kết luận** | **🟨 Được một phần: macro HMI báo "mất nhịp board" trong khoảng từ nạp tới xả. Máy rảnh và trước khi nạp phải chờ nhịp tim của FW-02.** |
| Mức bằng chứng | E3 (HMIApp trên PC) |
| Nguồn → bản thử | v26 `7351ef51786ad029` → `OTL30A-T-HB.dpa` `bb18f3b046e1baea`, `OTL30A-T-HB2a.dpa` `d7afa9d80867b751` (bản đo bố cục `GETSYSTEMTIME`), `OTL30A-T-HB2.dpa` `0c7852cbb6eec071` |
| Môi trường | DIAScreen 1.8 · HMIApp `b13ad61ead3f9fec` · bộ nhớ `$M` riêng `v28-thu` |
| Lệnh | `chay_T.py HB HB2` |
| Viết biên bản | 04/10/2026, từ số đo đã lưu (`AP0_SO-DO-VA-KET-LUAN.md` §2.14); đã đối chiếu `T-HB\ket-qua.json` và `ket-qua_HB2.json` |

## 1. Mục tiêu

HMI là Modbus slave: board treo thì số trên màn đứng hình mà không ai biết (S-05). R-SEM-07 đòi trong ≤ 3 s phải báo "MẤT KẾT NỐI BOARD". Nhịp tim board → HMI thuộc FW-02; cần biết trước FW-02 thì HMI tự làm được tới đâu.

## 2. Cách làm

- Tìm tham số hệ thống báo trạng thái truyền thông trong Lua và macro: không có.
- **HB:** macro đồng hồ đếm số lần chạy kể từ lúc giây rang đổi; quá ngưỡng thì bật cờ `$970`.
- **HB2:** macro dùng `GETSYSTEMTIME` (ghi năm, tháng, ngày, thứ, giờ, phút, giây vào 7 word liền nhau), đếm giây thật kể từ lần cuối giây rang đổi; đứng yên ≥ 3 s thì bật cờ `$970`. Chỉ xét khi W40001 = 1, đã nạp (W40082 ≠ 0) và chưa xả (W40083 = 0).
- Kịch bản 6 pha, script đọc cờ mỗi giây (khoảng 1,03 s một lần đọc).

## 3. Số đo

| Pha | HB — đếm số lần chạy macro | HB2 — giờ hệ thống |
|---|---|---|
| A. Giây rang chạy đều 7 s | cờ 0 | cờ 0 ở cả 7 giây |
| B. Ngừng gửi | cờ không bật trong 6,4 s. Bộ đếm sau mỗi giây: 1, 2, 4, 5, 7, 8, 10 | cờ 0 ở lần đọc 2,06 s; **cờ 1 ở lần đọc 3,09 s** |
| C. Gửi lại một giá trị mới | cờ 0 | cờ về 0 |
| D. W40001 = 0, giây đứng 4,5 s | cờ 0 | cờ 0 |
| E. W40001 = 1, chưa nạp (W40082 = 0), giây đứng 4,5 s | cờ 0 | cờ 0 |
| F. Đã xả (W40083 ≠ 0), giây đứng 4,5 s | cờ 0 | cờ 0 |

- HB: bộ đếm lên 10 trong 6,36 s → macro đồng hồ chạy khoảng 0,65 s một lần, không phải 100 ms như `ClockMacroDelayTime` (PH-27). Phép đếm theo số lần chạy macro không dùng được.
- HB2: cờ bật ở đâu đó giữa 2,06 s và 3,09 s sau khi giây rang đứng. Script đọc mỗi giây nên không phân giải mịn hơn.

## 4. Bằng chứng

`T-HB\ket-qua.json` (bản HB), `T-HB\ket-qua_HB2.json` (bản HB2). Phép thử này không có ảnh.

## 5. Kết luận

🟨 HMI tự báo "mất nhịp board" được trong khoảng từ nạp tới xả, bằng macro so giây rang với giờ hệ thống. Ngoài khoảng đó giây rang không chạy nên không có gì để so: phải chờ nhịp tim của FW-02.

## 6. Ảnh hưởng tới kế hoạch

- Đưa macro HB2 vào AP3 làm nhịp tạm, chỉ có hiệu lực giữa nạp và xả; phần còn lại chờ FW-02 mục 2 → **ĐNTĐ-07**. Khớp với R-SEM-07 ("trước FW-02: dùng giây rang làm nhịp tạm khi đồng hồ rang đang chạy") và P20.
- R-SEM-07 và P20 đòi ≤ 3 s. Phép thử cho thấy cờ bật trong khoảng 2,06–3,09 s. Ở AP3 phải đo lại với lần đọc mau hơn và chỉnh ngưỡng macro để chắc chắn ≤ 3 s.
- Luật cho AP3: đếm thời gian bằng `GETSYSTEMTIME`, không đếm bằng số lần chạy macro.

## 7. Bẫy đã gặp, giới hạn

- **PH-24:** dịch lại cả macro đồng hồ bằng công cụ làm sai 1 byte cờ ở dòng `CALL 11`. Bản thử chỉ nối thêm bản ghi vào cuối macro (`_noi_macro_dong_ho` trong `build_T.py`).
- **PH-27:** chu kỳ macro đồng hồ trên panel thật chưa đo; đo ở AP0-P.
- Phép thử làm trên bộ mô phỏng, chưa có board thật hay panel thật.
