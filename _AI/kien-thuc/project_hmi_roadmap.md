---
name: project_hmi_roadmap
description: Lộ trình app OTL Roast Lab HMI — GĐ1 sản xuất-first là trọng tâm hiện tại; roadmap đầy đủ ở docs/plan
metadata: 
  node_type: memory
  type: project
---

Lộ trình app desktop **OTL Roast Lab HMI** ([[project_hmi_touch_app]]) ở **`docs/plan/plan-hmi-roadmap.md`** (mở hằng ngày khi code; chi tiết thiết kế §X ở `docs/ref/ref-roast-lab-hmi-architecture.md`).

**4 giai đoạn (SẢN XUẤT-FIRST):** GĐ1 chạy sản xuất thật (dùng hằng ngày) → GĐ2 bán cho người khác (auth/DPAPI/license) → GĐ3 mở rộng theo tín hiệu thật → GĐ4 quản lý xưởng (kho nhân/cupping, hướng Cropster). Nối-máy-thật là **GĐ1**, không phải GĐ3.

**GĐ1 = trọng tâm hiện tại. 6 nhóm phải xong:**
1. An toàn + dữ liệu thật — DataSource thật + poll một-chủ-serial + auto-reconnect + sensor sanity + clamp 2 tầng + heartbeat + version handshake
2. Không mất mẻ — SQLite power-safe WAL + integrity_check + auto-backup ngày + ghi mẻ/curve + export CSV
3. Uptime 16h — watchdog + autostart + soft-reload chống rò RAM + checkpoint hồi phục
4. Rang lõi — thư viện Mục tiêu rang + nền mờ background profile + bảng DONE Thực tế/Mục tiêu
5. Nhịp + đọc-từ-xa — workflow ít chạm + back-to-back preheat idle-warm + số live to + banner lỗi + FAULT
6. Giao diện — 1 theme `workshop` cực tốt + tiếng Việt

**Điều kiện XONG GĐ1:** rang thật 16h/ngày nhiều ngày liền — không sập, không mất mẻ, rút cáp/chớp điện tự hồi phục; kill HMI giữa mẻ → firmware vẫn an toàn.

**Cố tình ĐỂ LẠI GĐ2+:** auth/DPAPI/license, đa theme, đa ngôn ngữ, stats/AUC, so nhiều mẻ, alarm ~380 mã + push, kho nhân, cupping.

**Đang tiến độ:** [[project_pc_link]] (PC_Link.h + Modbus) chính là phần **DataSource nối máy** của nhóm (1) GĐ1.
