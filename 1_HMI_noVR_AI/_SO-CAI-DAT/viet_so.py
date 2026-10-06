# -*- coding: utf-8 -*-
import io, os, csv, collections
OUT = r"F:\Project\113_HMI\1_HMI_noVR_AI\_SO-CAI-DAT"
rd = lambda f: list(csv.DictReader(io.open(os.path.join(OUT, f), encoding="utf-8-sig")))
man, el, khoa, nut = rd("02-man-hinh.csv"), rd("03-doi-tuong.csv"), rd("05-khoa-lien-dong.csv"), rd("06-nut-nho-hon-ngon-tay.csv")
cs = {r["khoa"]: r["gia_tri"] for r in rd("01-cai-dat-phan-mem.csv")}

bit = collections.Counter("%s|%s" % (r["bit_khoa"].split("@")[-1], r["muc"]) for r in khoa)
dong_bit = "\n".join(
    "| `%s` | %s | %s | %s | %s |" % (b.split("|")[0], FW, b.split("|")[1], n, GC)
    for b, n in sorted(bit.items(), key=lambda x: (len(x[0]), x[0]))
    for FW, GC in [{
        "B2": ("`LOCK_BUTTON_W` (coil 2) — *Lock save*", "✅ firmware ghi ở 11 chỗ — ĐÚNG"),
        "B3": ("`LOCK_START_W` (coil 3)", "⛔ **không ai ghi** → luôn = 0 → khoá KHÔNG BAO GIỜ ăn"),
        "B4": ("`LOCK_DEL_W` (coil 4)", "⛔ **không ai ghi** → khoá không bao giờ ăn"),
        "B6": ("`LOCK_FEEDER_W` (coil 6)", "⛔ **không ai ghi** → khoá không bao giờ ăn"),
        "B8": ("— **KHÔNG CÓ trong Define.h**", "⛔⛔ coil không tồn tại → HMI đọc lỗi"),
        "B1003": ("— KHÔNG CÓ", "⛔⛔ coil không tồn tại"),
        "B1006": ("— KHÔNG CÓ", "⛔⛔ coil không tồn tại"),
        "B1008": ("— KHÔNG CÓ", "⛔⛔ coil không tồn tại"),
    }.get(b.split("|")[0], ("?", "?"))])

nho = sorted(nut, key=lambda r: int(r["rong_px"]) * int(r["cao_px"]))[:10]
dong_nut = "\n".join("| %s | %s | %s | %s×%s | %s | %s |" %
                     (r["man"], r["index"], r["type"], r["rong_px"], r["cao_px"],
                      r["canh_nho_nhat_mm"], r["nhan"] or "—") for r in nho)
theo_man = collections.Counter(r["man"] for r in nut)

S = """# Sổ cài đặt HMI OTL-30A — soi 100%%

> Sinh tự động 02/10/2026 từ `OTL-30A-AI-1001-v19.dpa` bằng MCP `dpa`.
> Chạy lại khi file đổi: `python so_cai_dat.py <file.dpa>` — ghi đè cả thư mục này.
> **Đây là bản ĐỌC để sửa, không phải bản sinh ra file.** Sửa thì sửa trong DIAScreen
> hoặc bằng `dpa_batch`, rồi chạy lại sổ này để đối chiếu.

## File trong thư mục

| File | Nội dung | Dùng khi |
|---|---|---|
| `01-cai-dat-phan-mem.csv` | %(n1)s khoá cài đặt project (truyền thông, Ethernet, Modbus TCP, bảo mật, ngôn ngữ, history, recipe) | đổi baud, IP, tài khoản |
| `02-man-hinh.csv` | %(nman)s màn: cỡ, popup, màu nền, 3 macro, số đối tượng | thêm/bớt màn |
| `03-doi-tuong.csv` | **%(nel)s đối tượng**: toạ độ, địa chỉ đọc/ghi, khoá, ẩn/hiện, cấp bảo mật, cỡ chữ, căn lề, chữ EN/VI | sửa bất cứ thứ gì |
| `05-khoa-lien-dong.csv` | %(nkhoa)s đối tượng có khoá liên động | gỡ lỗi "nút bị khoá" |
| `06-nut-nho-hon-ngon-tay.csv` | %(nnut)s nút nhỏ hơn 45 px | nới nút |

## 1. Phần cứng & phần mềm

| Mục | Giá trị |
|---|---|
| Panel | **DOP-110WS** 65536 Colors, 1024×600, xoay 0° — file v19 ĐÃ đúng model |
| Giao thức | **Modbus RTU — HMI là SLAVE**, station `%(station)s`, %(baud)s 8-N-1, timeout %(timeout)s ms |
| Bên kia đường truyền | STM32F103RC chạy MASTER (`nodeHMI` trong `Modbus_Master.h`) |
| Modbus TCP | cổng %(mbport)s · coil 1–1024 → `$2000.0` · thanh ghi 1–1024 → `$0` |
| Tài khoản | **chỉ 1 tài khoản, user `1` / mật khẩu `1`**, không hạn dùng — ⛔ chưa đặt cấp 2/3 |
| Màn đăng nhập | None |

✅ **Model ĐÚNG rồi.** Hộp `Open file` của DIAScreen đọc thẳng từ v19:
`DOP-100 series, DOP-110WS 65536 Colors`, `1024x600`, project version `DIAScreen-1.8.1.19`.
Trước đó sổ này ghi "file đang để 110CS" — **sai**, tôi suy nhầm từ thanh trạng thái của
một file khác đang mở. `ModelName = 268505090` (`0x10011002`) = **DOP-110WS**.

## 2. Luồng KHOÁ (interlock) — đã lần hết firmware + 107 macro

Khoá trên HMI này **không phải** cấp bảo mật (`Level`). Nó là **Interlock**: mỗi phần tử
trỏ vào một bit `B<n>`, và Delta **chỉ cho bấm khi bit = Mức** (`InterLockLevel`); sai mức
thì vẽ biển cấm (86/87 phần tử đặt `InterLockViewMode=1`).

Bit `B<n>` = **coil số n trong vùng nhớ HMI**. Có **hai nguồn** ghi vào nó:

1. **Firmware STM32** — `writeSingleCoil(X_W - 1, …)` (thư viện đếm từ 0; bản đồ ở
   `include/Define.h` mục *Coil Register*).
2. **Macro của chính HMI** — lệnh `BITON` / `BITOFF` trong BackgroundMacro và ClockMacro.

### Bản đồ đầy đủ

| Bit | Tên firmware | Ai ghi | Dùng ở | Khoá VÌ LÝ DO GÌ |
|---|---|---|---|---|
| `B1` | `SAMPLE_COIL_W` | firmware | 1 (History) | bật/tắt lấy mẫu đồ thị trend |
| `B2` | `LOCK_BUTTON_W` | **firmware**, 11 chỗ | **62** | **đang rang thì cấm đổi hồ sơ / cấm lưu** |
| `B3` | `LOCK_START_W` | **BackgroundMacro** | 3 | **cửa xả đang mở thì cấm bấm START** |
| `B4` | `LOCK_DEL_W` | **BackgroundMacro** | 3 | **chưa chọn hồ sơ thì cấm Xoá; đang chạy cũng cấm** |
| `B5` | `LOCK_CHARGE_W` | BackgroundMacro | **0** | tính rồi **bỏ không dùng** |
| `B6` | `LOCK_FEEDER_W` | ⛔ **KHÔNG AI GHI** | **9** | *(định khoá thiết bị, nhưng chết)* |
| `B8` | — (chỉ nội bộ HMI) | **ClockMacro** | 5 | **ở chế độ AUTO thì khoá ô nhập tay** |
| `B10` `B11` | — (nội bộ) | ClockMacro theo `$M47` | 22 | **ẩn/hiện**, không phải khoá |
| `B1003` `B1006` `B1008` | — | ⛔ **KHÔNG AI GHI** | 5 | *(chết)* |

### Logic thật của từng khoá

**`B2` — khoá khi đang rang (firmware).** Đặt 1 ở đầu mẻ (`Program.h:1836`, bước
"RESET DATA"). Trả về 0 ở 10 chỗ: mồi lửa quá hạn phải huỷ mẻ, loader báo lỗi,
hết vòng lặp (`loop_R <= 1`), **cửa xả kẹt mở**, thợ tự tắt START, xả ở chế độ
manual-save, và khi kết thúc mẻ. → *Đang rang thì 62 nút/ô liên quan tới chọn hồ sơ
và lưu đều bị cấm.*

**`B3` — cấm START khi cửa xả mở (BackgroundMacro).**
`DROP_BTN (W40008) == 0` → mở khoá; khác 0 → khoá. Có nhánh riêng cho màn
PROGRAM MANUAL (`SCRNUM W40022 == 2`) và nhánh theo `FA_SUC (W40119)`; ở chế độ AUTO
(`SW_M_AUTO W40023 == 1`) mà thao tác trước chưa thành công thì ép `START = 0` và khoá.
→ *Nạp mẻ mới khi cửa xả còn mở là đổ cà phê ra ngoài.*

**`B4` — cấm xoá hồ sơ (BackgroundMacro).**
`START == 0` **và** `SELECT_FILE (W40016) == 0` → BITON (khoá, vì chưa chọn hồ sơ nào);
đã chọn → mở. `START != 0` → luôn khoá. → *Không xoá nhầm khi chưa chọn, và tuyệt đối
không xoá khi máy đang chạy.*

**`B8` — khoá theo chế độ (ClockMacro).** `SW_M_AUTO == 1` → BITON. Bốn phần tử đặt
Mức 0 (chỉ sửa được ở MANUAL), một phần tử đặt Mức 1 (chỉ sửa được ở AUTO). Nhất quán.

### ⛔ Hai lỗi thật

**1. `B6` (`LOCK_FEEDER_W`) là khoá CHẾT — 9 phần tử.**
Firmware khai báo coil 6 kèm chú thích *"Macro on HMI"*, nhưng **không macro nào ghi nó**
và firmware cũng không ghi. Coil không ai đụng thì luôn = 0; cả 9 phần tử đặt **Mức 0**
nên điều kiện luôn đúng → **khoá không bao giờ ăn**. Các nút bị ảnh hưởng:

| Màn | idx | Ghi vào | Là nút |
|---|---|---|---|
| 1 | 7 · 39 · 42 · 36 | `W40006` `W40003` `W40004` `W40005` | Loader · Drum+Air · Mixer · Cooling |
| 2 | 130 · 132 | `W40004` `W40005` | Mixer · Cooling |
| 4 · 21 · 22 | 21 · 10 · 10 | `W40006` | Loader |

→ *Ý đồ ban đầu là cấm thợ chọc tay vào Loader / Mixer / Cooling lúc máy đang chạy.
Hiện tại chúng luôn bấm được, kể cả giữa mẻ rang.*

**2. `B1008` Mức 1 — ô nhập KHOÁ VĨNH VIỄN.**
Màn **31**, idx **93**, ô nhập số (6.1) ghi `$M1011`. Bit `B1008` không ai ghi → luôn = 0,
mà phần tử đòi **Mức 1** → **không bao giờ gõ được**. Đây đúng là triệu chứng "nút bị khoá".
Bốn phần tử còn lại trên `B1003`/`B1006`/`B1008` đặt Mức 0 nên chỉ là khoá chết, vô hại.

### Hai thứ nữa nhặt được trên đường

- **`rwHMICoil()` đọc 20 coil rồi vứt đi.** `Modbus_Master.h:446`, gọi mỗi vòng ở
  `main.cpp:119`. Nó đọc B1–B20, tính `coilStatus` nhưng **mọi dòng dùng kết quả đều
  bị chú thích**; `cAddress[]` không bao giờ được điền, nên `LOCK_BUTTON_R`,
  `LOCK_START_R`, `LOCK_FEEDER_R`, `SAMPLE_COIL_R` và các bản `_CP` **khai báo rồi để đó**.
  → Tốn một lượt Modbus mỗi vòng quét, và còn **kêu bíp + đếm lỗi** nếu đọc hỏng.
  Khoá hiện là **một chiều**: firmware/macro ghi, HMI đọc. Phần đọc ngược chưa làm xong.
- **Màn 31 trỏ vào `W41xxx`** (`W41151`, `W41004`, `W41005`…) trong khi firmware chỉ có
  tới ~`W40230`. Màn 31 là bản sao của màn 2 bị dời địa chỉ +1000 — cần kiểm xem có còn
  dùng không.

### Việc cần quyết

- `B6`: cho firmware ghi coil 6 lúc đang rang (đúng ý đồ ban đầu), hay bỏ khoá khỏi 9 phần tử?
- Màn 31 idx 93: đổi về Mức 0, bỏ khoá, hay trỏ sang `B8`?
- `B5` tính rồi không dùng — bỏ hẳn khỏi BackgroundMacro?
- `rwHMICoil()`: hoàn thiện phần đọc ngược, hay gỡ hẳn cho đỡ tốn một lượt Modbus?

## 3. ⛔ Nút nhỏ hơn ngón tay — %(nnut)s nút

DOP-110CS 1024×600 trên panel ~10″ ≈ **0,22 mm/px**. Ngón tay người lớn cần
**9–10 mm ≈ 45 px**. Dưới ngưỡng đó là bấm hụt, đeo găng thì bấm không trúng.

Theo màn: %(theo_man)s

10 nút nhỏ nhất:

| Màn | idx | type | px | cạnh nhỏ nhất (mm) | Nhãn |
|---|---|---|---|---|---|
%(dong_nut)s

⚠ **Cách đo (sửa 02/10)**: một "nút" trên màn thường là **nhiều phần tử chồng nhau cùng
một địa chỉ** — ô thiết bị màn 1 = dải chữ 106×24 **+** vùng icon 106×106, bấm chỗ nào
cũng ăn. Nên phải **gộp các nút dính nhau cùng đích** rồi mới đo. Đếm từng phần tử rời
ra **63**; gộp đúng còn **25**. Bản đầu của sổ này ghi 63 — sai, đã sửa.

**Nhóm thật sự nguy hiểm (< 5 mm)**: màn 4 idx 13 (36×18) · nút "Hand" màn 2/31/3
(33×19) · màn 7 idx 63 (20×20) · "PROFILE" màn 1 (100×22 — chiều cao mới là vấn đề).

**Nhóm giáp ranh (8,8 mm)**: **START** màn 2/31/3 (88×40) và hàng **Delete / Delete all**
màn 6/7/12/13 (133×40). Tay trần thì bấm được, **đeo găng thì hụt**. Nới cao 40 → 48 px.

⛔ **Màn 2 và 31 là cặp sinh đôi** — sửa màn nào cũng phải sửa màn kia (8↔11 cũng vậy).

⛔ Nới khung nút **mang ảnh** là làm méo icon — phải render lại ảnh đúng cỡ mới,
đừng kéo khung (xem sổ lỗi trong skill `dopsoft-dpa`).

## 4. Tên máy trên tiêu đề

Màn 1, đối tượng **index 55** (Text 10.6, toạ độ 28,38, cỡ chữ 12):

- EN: `OTL-30A  ·  Main menu`
- VI: `OTL-30A  ·  Menu chính`

Chủ máy chốt 02/10: **bỏ tên máy, thay bằng phiên bản màn hình.** Chưa sửa — chờ chốt
chuỗi phiên bản (ví dụ `HMI v1.9  ·  Main menu`).
""" % dict(n1=len(rd("01-cai-dat-phan-mem.csv")), nman=len(man), nel=len(el),
           nkhoa=len(khoa), nnut=len(nut), dong_bit=dong_bit, dong_nut=dong_nut,
           station=cs.get("HMIStationNr0", "1"), baud=cs.get("baud0", "115200"),
           timeout=cs.get("CommTimeout0", "1000"), mbport=cs.get("ModbusPort", "502"),
           theo_man=" · ".join("màn %s: %d" % (k, v) for k, v in theo_man.most_common()))

io.open(os.path.join(OUT, "00-TONG-QUAN.md"), "w", encoding="utf-8", newline="\n").write(S)
print("da ghi 00-TONG-QUAN.md:", len(S), "ky tu")
