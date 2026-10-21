-- ===== Z19 (09/10/2026) MAN THO: giai doan rang + muc 0..5 thay cho con so (chu may: "thay % gas thanh muc gas 5 muc",
-- "gian do thi giau di, thay bang giai doan rang") =====
-- Vao (macro dong ho chep tu board, Lua chi doc $):
--   $848 START (W40001) . $880 / $881 / $882 co Dry / Maillard / DEV (W40094..96, firmware updateRoastPhaseFlags)
--   $883 quat lam nguoi (W40005) . $939 da xa (BT luc Drop != 0, xoa khi me moi) . $935 chua co ho so
--   $821 BT x10 . $825 gio % x10 . $826 trong % x10 . $827 gas % x10
-- Ra (den nhieu trang thai tren man 2, chi hien voi tho - ui_tho.py):
--   $884 giai doan 0 cho . 1 lam nong . 2 lam kho . 3 chuyen nau . 4 phat trien . 5 lam nguoi . 6 xong me
--   $885 anh o kinh 0 trong . 1 + (gd - 1) * 3 + khung (khung 0..2 doi moi ~0,5 s) . 16 xong me (dung yen)
--   $886 cham hoat dong 0 dung . 1..3   $887 cau huong dan = giai doan, 7 = chua co ho so, 8 = cho long nguoi (ma 53)
--   $890 muc nhiet trong 1..5 . $891 gas . $892 gio . $893 trong (0..5; 0 = tat)
local thoN = 0
local function thoMucPct(x10)
    if x10 == 0 or x10 > 60000 then return 0 end
    local m = math.floor((x10 + 199) / 200)             -- 0,1..20,0 % -> 1 ... 80,1..100 % -> 5
    if m > 5 then m = 5 end
    return m
end
local function thoMucNhiet(bt10)
    if bt10 > 60000 then return 1 end                   -- so am (bu 2): cam bien loi / rat lanh
    if bt10 >= 2000 then return 5 end
    if bt10 >= 1650 then return 4 end
    if bt10 >= 1200 then return 3 end
    if bt10 >= 600 then return 2 end
    return 1
end
local function thoView()
    local gd, cau
    if rd(848) == 1 then
        if rd(882) ~= 0 then gd = 4 elseif rd(881) ~= 0 then gd = 3 elseif rd(880) ~= 0 then gd = 2 else gd = 1 end
        cau = gd
        -- 21/10 (Z66): ma 53 = long nong hon nhiet nap, board tat gas cho nguoi -> cau 8 "Cho long nguoi" (truoc day tho
        -- thay "Lam nong" ma gas tat, khong hieu vi sao lua khong len)
        if gd == 1 and rd(846) == 53 then cau = 8 end
    elseif rd(939) ~= 0 then
        if rd(883) ~= 0 then gd = 5 else gd = 6 end
        cau = gd
    else
        gd = 0
        cau = (rd(935) ~= 0) and 7 or 0
    end
    thoN = (thoN + 1) % 6
    local f = math.floor(thoN / 2)
    local kinh, cham = 0, 0
    if gd >= 1 and gd <= 5 then
        kinh = 1 + (gd - 1) * 3 + f
        cham = 1 + f
    elseif gd == 6 then
        kinh = 16
    end
    wr(884, gd); wr(885, kinh); wr(886, cham); wr(887, cau)
    wr(890, thoMucNhiet(rd(821))); wr(891, thoMucPct(rd(827))); wr(892, thoMucPct(rd(825))); wr(893, thoMucPct(rd(826)))
end
