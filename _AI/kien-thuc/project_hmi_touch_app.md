---
name: project-hmi-touch-app
description: "App HMI cảm ứng vanilla HTML + vỏ pywebview exe cho máy rang; trạng thái, PIN, việc dở"
metadata: 
  node_type: memory
  type: project
  modified: 2026-07-22T17:26:07.951Z
---

**OTL Roast Lab HMI** — app giao diện cảm ứng công nghiệp cho máy rang, TÁCH BIỆT với app Python sim cùng tên (`tools/otl_roast_lab.py`).

- Nguồn UI: `OTL Roast Lab.html` (gốc repo) — vanilla HTML/CSS/JS 1 file, KHÔNG framework/build. Base 2560×1440 scale-to-fit, 2 theme sáng/tối, song ngữ VI/EN (data-i18n), auth PIN qua `crypto.subtle` PBKDF2 + localStorage (key `otl_users2/otl_audit2/otl_cfg2`).
- Vỏ desktop: `tools/roast_lab_hmi.py` (pywebview) + `tools/RoastLabHMI.spec` → build ra `dist/OTL Roast Lab HMI.exe` (bundle sẵn HTML). Build: `python -m PyInstaller tools/RoastLabHMI.spec --noconfirm --distpath ..\dist`. Sửa HTML xong phải build lại exe.
- PIN master dùng để test: **1108** (user tự đặt trong store WebView2 của exe).
- Tab: Tổng quan / Rang (view Chi tiết + Đơn giản, toggle "Đổi view") / Hồ sơ / Lịch sử / Cài đặt🔒 (Kết nối/Calib gas/Model nhiệt/Tài khoản-master/Nhật ký).
- Verify bằng Playwright (đã cài): script mẫu tại scratchpad `drive_hmi.py`, render file:// + tạo master 1108 + chụp.

**ĐÃ dùng icon OTL riêng:** bộ SVG ở thư mục `icon OTL/` (charge=phễu, FLAME, DROP, ESCAPE, Config, Log out, usbturn, edit, trend, COOLING…). Nhúng dạng SVG sprite `<symbol id="i-*">` + `<use>`; xử lý: namespace class `cls-`→`<id>-` tránh đè, đổi mọi hex màu → `currentColor` (monochrome ăn theo màu nút). Script gen/inject ở scratchpad (`gen_sprite.py`, `inject_icons.py`). Vài icon không có sẵn (pause/user/lock/loop/view) vẽ tay cùng phong cách. TRÁNH file có `<image xlink:href="D:\...">` (hỏng).

**Cập nhật (session 2026-07-12 tối):** font đổi Segoe UI+Bahnschrift; **exe fullscreen tự động + private_mode=False + storage_path %LOCALAPPDATA%** (PIN không mất khi đóng/build lại — pywebview mặc định private xoá localStorage, ĐÃ FIX); **bộ chọn theme** ở topbar (data-accent: otl/emerald/azure/teal/violet/amber + nền dark/light), **mặc định sáng + accent OTL đỏ+xanh** (đỏ=hành động, xanh=dữ liệu, khớp logo; user có nói "xanh lá" nhưng logo là xanh dương → để đỏ+xanh dương, thêm sẵn option đỏ+lá); dựng 3 màn theo mockup light-card: **Tổng quan** (lời chào + 4 thẻ hành động + panel Trạng thái máy + nút gradient), **Hồ sơ** (profile cards), **Lịch sử** (bảng); Rang: thêm Drum%, Loop chỉ AUTO, Thời gian to, Xả liệu (thay "Thoát"), bỏ Cài đặt trùng ở toolbar, icon đăng xuất vẽ tay.

**PANEL ĐÍCH = FHD 1920×1080 (~10–15.6″)** (user chốt 2026-07-12). App authoring ở 2560×1440 → co 0.75× trên FHD → đã thêm lớp override phóng chữ nhỏ (.cap, nhãn caps, body table/card...) để ≥16px thật. Nút Burner/Airflow/Drum bước **±5%** (OUT_STEP=5), mặc định 40/80/55. LƯU Ý: nếu sau này panel là 7″/10″ thì phải làm layout base riêng, KHÔNG co layout 2K.

**LOGIN (xong 2026-07-13):** logo OTL ROASTER đầy đủ (symbol #otl-full, chữ→currentColor tự đổi màu theo theme, mark giữ đỏ/xanh), nền trong suốt, bỏ bước "Chạm để đăng nhập" → vào thẳng chọn tài khoản + numpad, **PIN 4 số đủ là vào luôn (không Enter)**, phím C thay OK, 1 tài khoản thì tự chọn. **Khoá: 7 lần sai → chờ 1′/3′/5′ rồi 5′ mỗi lần** (localStorage otl_locks {name:{fails,until}}). Đồng hồ+ngày góc trái, VI/EN góc phải, "Sẵn sàng" góc phải.
**Tooltip trợ giúp:** giữ ~0.7s / hover lên nút → popup (data-help gán bằng applyHelp()).

**Cụm B (xong):** Drum=RPM 0–200 (OUT_MAX), Burner/Air/Drum hiển thị 1 thập phân; drawChart refactor **tự-scale theo data HOẶC cố định** theo CFG (ch_auto/ch_tmax/ch_rmax/ch_time trong Cài đặt→Model nhiệt→Trục biểu đồ).
**Cụm C (xong):** Hồ sơ thêm date+roaster (sửa qua modal, openKb có hàng số + "/"); **mức rang tùy biến** (otl_roasts, nút 🏷 Mức rang mở modal thêm/xoá); **nút thiết bị** Drum-Fan/Mixer/Cooling/Afterburner/Loader/Destoner (dải .devstrip trong Rang, icon OTL, toggle xanh khi bật, DEV{}). LƯU Ý layout: phasetl đã tách khỏi chartcol thành sibling pane-rang (full-width), rangbody thêm overflow:hidden + chartcol min-height:0 để chart không tràn che phase bar.

**CÒN LẠI — Cụm D (chờ user chốt):**
- Tài khoản lưu ra file .txt sửa tay được (cần pywebview API read/write + PIN plaintext — CHỜ user chốt đánh đổi bảo mật).

**Cụm D — MÀN RANG CÓ TRẠNG THÁI (xong 2026-07-13):** state machine `R.phase` IDLE→RUNNING→DONE (+newRoast về IDLE), điều khiển qua `#pane-rang[data-phase]` CSS. IDLE=overlay nút tròn BẮT ĐẦU đỏ (.startcirc) phủ mờ nội dung. RUNNING=sim 1s thực=1s mẻ (roastTimer setInterval), ROAST_SECS=642(10:42), togglePause freeze. DONE=banner ✓ Mẻ hoàn tất (.roast-done) + nút Mẻ mới, tự trigger khi hết curve hoặc bấm Xả mẻ. Nút toolbar đã móc: Nạp hạt→startRoast, Tạm dừng→togglePause, Xả mẻ→finishRoast. `drawChart` bỏ drop cố định → now-line theo `R.prog`, hasData=drop>0. **Số live** BT/ET/ABT/RoR nội suy qua hàm CHUNG `curveAt(m)` (drawChart cũng dùng → khớp hình 100%), id liveBT/liveET/liveABT/liveBTror... MILES[] 5 mốc TP/DE/FCs/DEV/DROP theo giây, tự done/now/todo. **Phase bar động** updatePhaseBar(): PH_BOUND dry[0,372]/mai[372,580]/dev[580,642], class ph-active(viền trắng+thời gian trôi)/ph-past/ph-todo(mờ grayscale); áp cả .phasetl lẫn bigcards view Đơn giản. Flex+% khớp mốc thật (58/32/10, KHÔNG còn 52/34/14 cũ lệch). Verify Playwright sạch (bypass login: `session={...};finishLogin()`).

**SỬA HỒ SƠ (xong 2026-07-13):** ĐÃ có đầy đủ — editProfile(i)→modal #profedit, peTmp bản nháp, saveProfEdit lưu otl_profiles + pushAudit. Modal 7 field: Tên/Ghi chú/Mức rang(peRoast cycle)/**Nhiệt xả(peNum clamp 100-260°C)**/**Thời gian(mm:ss)**/Ngày/Thợ. openKb có hàng số + phím / : · . Filter/sort/roastMgr(otl_roasts) đều xong. Verify Playwright: set+save+clamp OK, no errors.

**MÀN TỔNG KẾT MẺ + LỊCH SỬ ĐỘNG (xong 2026-07-13):** banner DONE mở rộng (.roast-done): ✓ Mẻ hoàn tất + mã #B-xxxx + tên hồ sơ, 3 chỉ số (tổng tg/nhiệt xả/dev%), hàng mốc TP/DE/FCs/DEV/DROP (.rd-miles), 2 nút Về Tổng quan(gotoTab tongquan)+Mẻ mới. **Lịch sử giờ ĐỘNG**: otl_history localStorage, DEF_HIST seed 5 dòng cũ, renderHistory() vào tab, id histBody. **finishRoast TỰ LƯU mẻ**: nextBatchCode() tăng #B-, dev%=(dropSec-FCs)/dropSec, nhiệt=curveAt(prog).bt, date dd/mm, unshift giữ 50 mẻ + pushAudit. R.profName/profColor gán mẻ (mặc định Colombia Huila). Xả sớm → prog theo elapsed thật. Verify Playwright OK, no errors.

**NẠP HỒ SƠ THẬT + DỌN SUBNAV (xong 2026-07-13):** nút loadbtn "Nạp & rang" giờ gọi loadProfile(idx) → gán R.profName/profColor/profNo từ profile được chọn, cập nhật banner IDLE (riProfName/riProfRoast/riPfn) + toolbar Prof No (tbPfn), reset IDLE + gotoTab('rang'). Mẻ lưu Lịch sử giờ ĐÚNG tên/màu hồ sơ đã chọn (verify: chọn Sumatra No.4 → lưu Sumatra #8a4a1a). Đã đảo subnav Cài đặt: **Nhật ký TRƯỚC Tài khoản**.

**TRẠNG THÁI NOSEL — bắt buộc chọn hồ sơ trước (xong 2026-07-13, user yêu cầu):** thêm phase **NOSEL** là mặc định (data-phase="NOSEL", R.phase khởi tạo 'NOSEL', profName=''). Vào tab Rang khi CHƯA nạp hồ sơ → overlay .roast-nosel (icon trend + "Chưa chọn hồ sơ rang" + nút đỏ .ns-pick "Chọn hồ sơ rang"→gotoTab hoso), ẩn nút BẮT ĐẦU. Chỉ loadProfile() mới sang IDLE (hiện BẮT ĐẦU + nút .ri-change "Đổi hồ sơ"). Chuỗi phase: NOSEL→IDLE→RUNNING→DONE; Mẻ mới về IDLE (GIỮ hồ sơ, KHÔNG về NOSEL). updateRoastLive/updatePhaseBar dùng `started=(RUNNING||DONE)` thay các check !=='IDLE'. Nút "Bắt đầu rang" Tổng quan → goRoast() (NOSEL→hoso, else→rang). Verify Playwright OK, no errors.

**KẾ HOẠCH THƯƠNG MẠI HÓA (viết 2026-07-13, CHƯA code):** gom thẳng vào `docs/ref/ref-roast-lab-hmi-architecture.md` §14–17 (user muốn 1 file, KHÔNG tách docs/plan riêng) — kéo trust boundary từ JS/localStorage xuống Python (SQLite+DPAPI, auth Python, audit hash-chain, license Ed25519+machine_id, ký số exe, heartbeat Modbus). Lỗ hổng chính đã chỉ ra: xóa `%LOCALAPPDATA%` storage → chiếm master (otl_users2=null → màn tạo master). 3 giai đoạn: GĐ1 nền tảng (bắt buộc trước khi bán) → GĐ2 license/ký số → GĐ3 nối Modbus. Chờ user duyệt để bắt đầu GĐ1.

**TOPBAR GOM NHÓM + FIX CACHE (xong 2026-07-23 đêm):** topbar "hạ nhiệt" còn 3 điểm màu (BT/ET/chấm kết nối): VI/EN + 🎨 theme + đăng xuất + chip IP web GOM vào **menu avatar** (.userwrap/.usermenu/.umrow, toggleUserMenu, thememenu nhúng inline class `.thememenu.inline`); linkchip nối OK = im lặng (chấm xanh + chữ xám, chỉ lỗi mới đỏ); tab active tint 16%→10%; bỏ subtitle "MÁY RANG CÀ PHÊ". i18n thêm um.lang/um.web/um.logout. **BẪY ĐÃ FIX:** WebView2 private_mode=False giữ CACHE trang cũ → sửa HTML mở app vẫn thấy UI cũ; launcher giờ tự xóa Cache/Code Cache/GPUCache/Service Worker mỗi lần mở (GIỮ Local Storage). Đã token hóa toàn CSS — xem [[design-tokens-roast-lab]]. Web LAN 8555 = clone đọc chung file HTML, tự đồng bộ.

**CÒN LÀM (thấp ưu tiên / chờ chốt):**
- Login 2 bước "Chạm để đăng nhập" — KHÔNG làm, user đã chốt vào thẳng (xem đoạn LOGIN xong).
- Phóng chữ/icon cho người lớn tuổi khi panel <FHD — chờ chốt kích thước panel.
- CHƯA build lại exe sau cụm Rang/Hồ sơ/Tổng kết/Nạp-hồ-sơ (user chọn "làm thêm đã").

Liên quan [[project-repo-doc-layout]] [[feedback-preheat-gas-control]]. Nguyên tắc code: [[karpathy-guidelines]] (đã cài thành skill).
