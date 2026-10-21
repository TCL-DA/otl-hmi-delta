# HMI CMS 30 kg — DOP-110CS — máy M06

Bản HMI đời CMS (panel **DOP-110CS**) cho máy 30 kg cacao M06. Khác hẳn thư mục
`1_HMI_noVR_AI` (OTL-30A, panel DOP-110WS, chưa thương mại) — **không chép màn/macro qua lại**.

| File | Ghi chú |
|---|---|
| `NAP-CAI-NAY_M06-anh-Hieu_30kg_HMI-110CS_v3.13.1_091026.dpa` | **Bản nạp cho máy anh Hiếu** (09/10/2026). Đi với firmware `CMS_30_2026_Update_v3.13.1_M06-anh-Hieu_Vacuum.bin` (`112_Quanly/43_Update_CMS_26/091026_M06-anh-Hieu`, nhánh `fw/m06-v3.13.1`). |
| `goc-KHONG-SUA_M06-anh-Hieu_30kg_HMI-110CS_100926.dpa` | Bản gốc `OTL-30H-100926_CMS.dpa` đã giao 10/09/2026. Chỉ để đối chiếu, không sửa. |

## 091026 so với gốc
Chỉ THÊM 12 cảnh báo số 276–287 trên `{Link2}1@W40041` cho mã firmware mới:
48, 49, 50 (làm nóng) và 413–421 (413 báo cháy RoR, 414 chờ lửa, 417 kẹt cửa xả, 420–421 bù gas cuối mẻ…).
Màu: 192 lỗi · 49407 cảnh báo · 0 thông tin. Khoá trị kích là `AlarmTriggerMax<số>-001`.

`dpa_validate` ok. **Chưa mở DIAScreen, chưa nạp panel.**

**Trả lại phần VACUUM** (file gốc 100926 làm cho máy Ba Lan KHÔNG vacuum nên đã gỡ) — chép nguyên từ
`43_Update_CMS_26/030926/OTL-30H-0826.dpa`, đúng toạ độ cũ, ảnh gán lại theo số bank M06 (025/026/036, đã so mã băm):
- PROGRAM MANUAL [2]: nhóm "### Pa" setpoint áp hút `$M48` + % gió nhỏ + nút bút — hiện theo coil B11
  (macro đồng hồ bật B11 khi `$M47`=1, B10 khi =0 → thay chỗ ô Airflow %).
- CONFIGURATION [5]: công tắc "Vacuum control" `$M47`; khung nền nới lại X 6 / rộng 334.
Không chép `$M44` (ngưỡng lực kéo hút liệu có cân) — M06 không có cân.

Màn SELECT [1]: ĐÃ XOÁ thẻ "Auto escape" (khung + chữ + công tắc + ô ON/OFF $M53, index 36–39 cũ).
Firmware build với `MACHINE_HAS_AUTO_ESCAPE_SWITCH 0` = luôn tự mở cửa xả, nên công tắc ghi OFF
mà máy vẫn xả là sai lệch nguy hiểm. Muốn trả lại: build firmware với cờ = 1 và chép thẻ từ file `goc-KHONG-SUA_…`.
