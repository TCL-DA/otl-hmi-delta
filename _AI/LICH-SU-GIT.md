# Lịch sử commit repo HMI (mọi nhánh, mới nhất trên cùng)

```
2026-12-03 6b4e752 feat(_AI): gom bo AI lam HMI Delta - skill dopsoft-dpa + delta-lua-hmi, MCP mcp-dpa (ma nguon), 65 ghi chu kien thuc/lich su, cai-dat.ps1; da che PIN/mat khau/SDT
2026-11-30 e90275d feat(hmi): M11 v28.114.8 - truc gio do thi luon hien + 3 truc so + khung 25 phut + preheat M51=0 -> 15 phut + ap hut 50..200 Pa
2026-11-29 765e1d3 feat(M11): firmware v3.15.4 (tag v3.15.4 a8a940e) - do PID gio 5 phut + sua do khong quet gio khi chua bat giu ap hut. CHUA NAP (board dang v3.15.3)
2026-11-29 1cf72f7 fix(hmi): M11 v28.114.7 - QC lan 2 o 'Con lai' preheat: bo qua gio rang me truoc luc vua co lua (cho so ve <=10 s hoac 3 s), doc thang W40068/69 ($67/$68 tren panel that) vi macro chep $828/$829 tre toi ~8 s tren HMIApp
2026-11-29 e02bc75 feat(hmi): preheat hien "Con lai mm:ss" - M11 v28.114.7 (+ M10 / cacao / VX4 trong kho nap)
2026-11-28 1e03583 feat(M11): may du an 47 (15 kg OTL-15 AUTO) - luu ban nap: firmware v3.15.3 + HMI v28.114.5
2026-11-28 215c343 chore(nap): nap_usb_kin.py - nap USB trong GiuKin (DA THU 28/11: DIAScreen sap 0xC0000090, chua dung duoc - ghi chu huong sua)
2026-11-28 d3e485a docs(hmi): bang thu muc may 28/11 - M11 15 kg (9_HMI-110CS) + HMI v28 do thi gian o phut rang 20
2026-11-10 da66b8c feat(hmi): M10 6 kg Ca Ke (110CS) v28.114.2 + nap HMI qua USB khong chuot + bang tra thu muc may
2026-10-21 1a5bfbe feat(hmi): Z68 trang Cai dat 'Rang tu dong, an toan' (man 39: $M54 bu nhiet Agtron + $M55..$M61) + man giai thich 40, mac dinh lan dau $M53..$M61 (Lua macDinhM), 18 cau moi x 14 ngon ngu; LO111 da nap ban thu + 3 me dat, LO112 (co giai thich) da dung CHUA nap
2026-10-21 69702af chore(hmi): dong bo kit anh v28 (dung lai tu Z63-Z67), script luu-tru, HMI goc khach M06/M07, bo theo doi desktop.ini
2026-10-21 730712f fix(hmi): Z66 tieu de hop thoai ve bang chu bitmap (UseBMPText) - het cat chu lan mo dau sau khoi dong (LO110 da nap panel ban thu, me gia lap o 01 dat)
2026-10-21 1af74e0 feat(hmi): va_hmi_khach_2110.py - va HMI doi CMS cua may khach (xoa ho so dung o W40016 + 12 canh bao 48-50 / 413-421), ban v3.14.0 chua thu chua giao
2026-10-21 567fcfb feat(hmi): Z63-Z67 - the rong theo num, 14 ngon ngu + cua so co, sua loi soat panel that 21/10 (ban LO109 da nap)
2026-10-15 08966e1 fix(hmi): the con tro 'Tai mm:ss' luon 00:00 - do thi 2:77 nField 7 nen Delta khong chep duong 8 (gio rang); nField 8 + truc rieng 0..30000, word 8 = giay rang tho (T-R0-1015-LO99-DIEN, da nap panel may dien)
2026-10-14 3b32d4c feat(nap): nap_panel mang tu dang nhap + ve man rang sau khi nap (chu may: sao khong dang nhap vo di kia)
2026-10-14 fce1a3f feat(nap): nap_panel.py mang - nap HMI qua day mang MOT lenh (mcp-dpa/emu/dia_download.py)
2026-10-14 5ae1c57 feat(hmi v28): Z62 gian anh nen bang Phu tro (mep nut khong lo) + bien the may DIEN 110WS/110CS - ban ZOOM99 / LO99
2026-10-14 3577cfb feat(hmi v28): Z60-Z62 mau do thi chung, cot phai man 2, lop phu Tu dong tren the con tro - ban ZOOM97 / LO97 (da nap panel)
2026-10-14 6cbf131 fix(ban-thu): chan cham nham man - su co xoa toan bo ho so the SD ban thu 14/10
2026-10-14 1a1fc31 feat(hmi v28): Z56-Z59 gio rang tai con tro, the 2 dong, o ho so chon dao mau, boot logo moi - ban ZOOM93 / LO93
2026-10-14 fb2ed79 feat(hmi v28): Z54 chot canh bao theo suon + Z55 man Cau hinh may ($M62 / $M63) - ban ZOOM89 / LO89
2026-10-12 81920c8 feat(hmi v28): LO83 - cho lua dem ca moc 75 s cua chot chung (bam gas tay, rang premix)
2026-10-12 3659a52 feat(hmi v28): LO82 - dem nguoc cho lua (lam nong 60/65 s co dem lai, rang 60 s); kich ban rang 5 ho so luu + auto
2026-10-12 0d01ffd feat(hmi v28): LO80 - dia chi web / IP panel tren man Cai dat (110WS hien, 110CS tu an), dong bang TCP $1100
2026-10-12 0b597b8 feat(hmi v28): LO78 - tieng Anh viet lai toan bo (man + 262 canh bao), dem nguoc tay dao / hut lieu / buong dot khoi / tach da
2026-10-12 62a8e06 feat(hmi v28): ban thu LO77 12/10 - bao lua, dem nguoc tu dong, cau chu chuyen gia/tieu chuan, ao V7
2026-10-10 3a6405f feat(hmi v28): ban thu LO50 10/10 - tai khoan PIN, bo ao OTL, the tien trinh me, khoa gas, lam nong
2026-10-09 976b6ac fix(hmi v28): ban thu panel that 09/10 - do thi khung 18->25 phut, truc 0-350, RoR tu TP, nhat ky ghi de, nen man phu, bao moi hong
2026-10-08 33eeabf wip(R0-zoom): do thi tu gian 5-10-15-20-30-35 phut khong meo (History lay mau theo bit + Lua ghi lai ca duong), bo ghi USB 1 s, bo thu rang mo phong
2026-10-08 132d768 feat(R0-font): giao dien v28-R0 doi Arial/Arial Narrow -> Noto Sans + gop UI/UX mot luot (chu may 08/10)
2026-10-08 b5c15e3 feat(R0): ban HMI v28-R0 - bang Modbus TCP hep ($300,$500,$600x28,$M32), nut Lock man 9 -> Khoa web ($M1500, vien+icon do), macro $627 = $M1500; bo gac 0/0; HMIApp: TCP chan ghi $M/coil, cham doi 0/1, web 6092 bao khoa + 423
2026-10-08 0e335cd test(R0): T-ACC-15 thu hep bang Modbus TCP con vung web 6081 ($300,$500,$600..$626,$M32) - ghi $M bi tu choi; DataMode 3 tat ca dong; quay_man_hinh doc $600
2026-10-08 7a46bfb docs(tai-khoan): Q8 chu may duyet ten goi
2026-10-08 c8db4e9 docs(tai-khoan): Rev 15 - chot Q1-Q14, Q17 (EN 298 co, bien cung = cai dat hien tai, da co CE, 3 cap, PIN, 10 nguoi, PC Windows); de xuat ten goi
2026-10-08 32e0598 docs(tai-khoan): Rev 14 - VH truoc R1, kg trong dai Master dat, cong nhan chinh so me ca + nap tay/tu dong, Q15 chot rang tiep + chuong
2026-10-08 04d9398 docs(tai-khoan): Rev 13 - goi VH Master/Cong nhan an cong thuc rang (PIN cong nhan, web chi tien do, 30 ho so, v28); 77 nguoi-ngay
2026-10-08 67c53b6 docs(tai-khoan): Rev 12 - nut Khoa web tai may (chi khoa web, giu trang thai khi mat dien); R-18 ve B
2026-10-08 19499a6 docs(tai-khoan): Rev 11 - web da dang nhap = toan quyen (chu may chot); Cho phep tu xa thanh tuy chon theo may; R-18 ghi ro gia
2026-10-08 0ba338f docs(tai-khoan): Rev 10 - rang qua web (chu va tho) giu nguyen, kiem theo nguoi phia may chu W-1..W-10; H29-H31; R-18..R-21; ACC-35..41; 63 nguoi-ngay
2026-10-08 9a7eb13 docs(tai-khoan): ban HTML de doc cua Rev 9
2026-10-08 f10634e docs(tai-khoan): Rev 9 - khong phan cung/EPLAN/Codex; H26 vung Modbus TCP trung vung board doc; thu hep TCP + che do dich vu tai panel + chot chan firmware G-1..G-8; 58 nguoi-ngay
2026-10-08 b55d9c3 docs(tai-khoan): Rev 8 - 8.4 dac ta chi tiet tung goi R0..R5
2026-10-08 be2d609 docs(tai-khoan): Rev 7 - phat hanh theo 6 goi R0..R5, goi nao xong ban duoc ngay; luat ban duoc, goi toi thieu theo thi truong/thoi diem, nang cap may da giao
2026-10-08 4360c8e docs(tai-khoan): Rev 6 - T-ACC-09 lop cham phu DAT tren HMIApp; nang quyen tam theo gioi han 1 phien Delta; them T-ACC-11..13 co duong lui
2026-10-08 9e4fa29 docs(tai-khoan): Rev 5 - them 5.13 toi uu thao tac (UX-01..08, ACC-26..32), sua kha nang sau bien phap theo thang (lop cung bat buoc), moi cho co the chay, T-ACC-09/10, du toan chi phi, tru Tet
2026-10-08 c2a8614 docs(tai-khoan): Rev 4 viet lai lien mach - ma tran rui ro tra bang, 2 cot STB, FR3 board khong dat, RDP STM32, chia bo quen, phuong an B, lich 50%; T-ACC-01 hop Login Delta
2026-10-08 8c8edb6 docs(tai-khoan): Rev 3 - thang rui ro + nguong, SL-C/SL-T + bien phap bu, phan loai thong so an toan (STB), 62443-4-1/SBOM/CSRF, may da ban, 52 nguoi-ngay; T-ACC-02 HMIApp
2026-10-08 657e5d7 docs(tai-khoan): Rev 2 ke hoach an ninh truy cap - danh gia rui ro 62443-3-2, chia khoa CH2, cong web chuyen dung, T-ACC-00 HMIApp
2026-10-08 b6f3eba test(AP4J): cham UI/UX AP4I 84/100, thu moc do thi T-B16 (khong ve cham), nhat ky 1 dong/me T-B18 dat HMIApp, de xuat tai khoan chuan EU
2026-10-08 2c91a7e docs(v28): L50 trang thai dot H/I + PH-113..116, DNTD-70..72; thiet ke thanh 3 giai doan (mockup, cho duyet); thi nghiem cham moc T-B16s0..5; rang10_i (10 me tron he + web)
2026-10-08 2e880b4 docs(v28): dem 08/10 - phieu thu xuong AP4I + kiem_panel_i (chi doc), ra soat canh bao FW vs AP4I (thieu 0 dong), de xuat bo dem bao tri, FW-02 muc 2 nhip tim W40059 (ban va + test 3/3, chua nap)
2026-10-08 41e343a fix(v28): L50 o giay RoR max 2:407 he so 0.1 -> 1 (107 s hien '10') - AP4I dung lai, gac 0/0/0, don-vi 337/337, kiem_i + kiem_giay dat
2026-10-07 4209341 feat(v28): L49 ban phat hanh AP4I = AP4H + ban thu xuong T-B11..T-B14
2026-10-07 2f32633 test(v28): L48 ban thu xuong T-B11..T-B14 - moc tren do thi, xoa do thi giua me ($945.0), tu gian khung 11,7/17,5/35 phut, mau duong theo do thi mau
2026-10-07 5916b20 feat(v28): L48 dot H - gop ban thu xuong 07/10 (T-B6..T-B9) vao AP4H; Lua sua pcall (T-B10)
2026-10-07 3ef68a1 test(v28): L47 mo phong tron he HMIApp AP4G + board ao FW-01 (13/13), phieu thu xuong ghi file nap man hinh + 2 ban firmware
2026-10-07 f5a9190 feat(v28): L47 dot G theo cham diem UI/UX AP4F - o xac nhan 23 phu khi khong co ma, nut xac nhan toi, tieu de cot VI man 10, dong # 7 man, icon nut che do/START, °C truc Y, muc Cai dat dang mo ($940); phieu thu xuong + kiem_panel_g (gac 0/0/0, don-vi 326/326, HMIApp G 8/8 + B/C/D/E/L45/F dat)
2026-10-06 51a5080 docs(v28): cham diem UI/UX ban AP4F - 83/100 (UI/UX Pro Max + VDI 3850 + WCAG), 23 man x EN/VI tren HMIApp, 11 viec de nghi
2026-10-06 45434ef feat(v28): L46 dot F - co HMI coil Link2 sang o guong noi bo $920-$939 (gac 0/0/0, don-vi 319/319, HMIApp kiem_f 16/16 + B/C/D/E/L45 tren AP4F dat)
2026-10-06 5d671dd wip(v28): L46 dot F - co HMI coil Link2 sang bit noi bo $920-$939, chu an/hien theo coil board sang den; thi nghiem coil panel that (T-COIL, T-COIL3). CHUA DAT: gac 72 vi pham - xem bao-cao/AP4_L46_ban-giao-phien.md
2026-10-06 010bd15 feat(v28): L44-L45 nap panel that (AP4E) + cong cu kiem panel qua VNC; 15 dong canh bao ma FW-01, chi chot ma loi 401..414+417 (gac 0/0/0, don-vi 300/300, HMIApp L45 10/10)
2026-10-06 0cc7d07 fix(v28): L43 bang Lich su ngay DD/MM/YYYY (PH-107); o canh bao chi hien thi (DNTD-67 A) - gac 0/0/0, HMIApp 23/23
2026-10-06 0b1a2c8 test(v28): ket qua don-vi 294/294 (L42)
2026-10-06 a5bc69a feat(v28): AP4 dot E - man 1 chuc nang may 3x3, $M14 sang man 30, can 2 so le + 2 macro can (24 kg), bao ve man hinh 30 phut, o canh bao tren dai trang thai; bo gac: SaveScrDelayTime, thay_muc, dac ta C5-nen-L42 (gac 0/0/0, HMIApp 23/23, don-vi 294/294)
2026-10-06 f792113 feat(v28): AP4 dot D - hop 8/11/16/17/18/20, man 14 lam nong (khoa +/- theo B2, PH-90), man 15 man khoa (gac 0/0/0, HMIApp 24/24)
2026-10-06 efe4527 feat(v28): L42 bang canh bao - tieu de cot tieng Viet, DNTD-66 bo cot STT + gio HH:MM (gac 0/0/0, HMIApp 22/22)
2026-10-06 571dbc2 feat(v28): AP4 dot C - man 10/21 nhat ky (Bang so/Do thi), 23/22 Canh bao/Thao tac, 12 dong cho xac nhan + macro chot $990 (bo gac 0/0/0, cham HMIApp 22/22, don-vi 286/286)
2026-10-06 574ac68 wip(v28): L41 dot C dang dung - muc cho phep C-TAB/C-NK/C-DT/C-CB/C-TT, ui_g4c dot_c (chua dung xong), luu cho dung
2026-10-06 e082379 feat(v28): L40 nut Xac nhan da xem = nut 1.7 mau Delta (HMIApp 12/12), bo gac nhu_mau, don-vi 286/286; luu trang thai dot C
2026-10-06 18dfbe1 feat(v28): L40 mo bo gac dot C - them_man + canh_bao_chot (don-vi 279/279, moc thu_vien_AP4C)
2026-10-06 5de1fc3 docs(v28): luu trang thai - dot B xong, dot C da hoi chu may (L39), chua dung
2026-10-06 9a35b4d feat(v28): AP4 dot B - man ho so 6/12/13 + so sanh 19 (bo gac 0 vi pham, cham HMIApp 26/26)
2026-10-06 069c5ff docs(v28): L37 den can 24 kg, bao ve man hinh 30 phut, sua chu the hut lieu
2026-10-06 500f101 docs(v28): L36 hoi lai cho lech - bo 3 cong tac trung dock, can 2 so le, bo nut 777
2026-10-06 7b88bc3 docs(v28): ghi quyet dinh L35 (32 cau) cho thiet ke dot B-E
2026-10-06 f03b77d chore: moc ban dau ho so HMI OTL-30A (v26/v27, ho so v28 den AP4A + thiet ke B-E)
```
