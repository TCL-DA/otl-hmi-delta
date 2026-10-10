-- ===== Z19 (09/10/2026) MAN THO: giai doan rang + muc 0..5 thay cho con so (chu may: "thay % gas thanh muc gas 5 muc",
-- "gian do thi giau di, thay bang giai doan rang") =====
-- Vao (macro dong ho chep tu board, Lua chi doc $):
--   $628 START (W40001) . $660 / $661 / $662 co Dry / Maillard / DEV (W40094..96, firmware updateRoastPhaseFlags)
--   $663 quat lam nguoi (W40005) . $939 da xa (BT luc Drop != 0, xoa khi me moi) . $935 chua co ho so
--   $601 BT x10 . $605 gio % x10 . $606 trong % x10 . $607 gas % x10
-- Ra (den nhieu trang thai tren man 2, chi hien voi tho - ui_tho.py):
--   $664 giai doan 0 cho . 1 lam nong . 2 lam kho . 3 chuyen nau . 4 phat trien . 5 lam nguoi . 6 xong me
--   $665 anh o kinh 0 trong . 1 + (gd - 1) * 3 + khung (khung 0..2 doi moi ~0,5 s) . 16 xong me (dung yen)
--   $666 cham hoat dong 0 dung . 1..3   $667 cau huong dan = giai doan, 7 = chua co ho so
--   $670 muc nhiet trong 1..5 . $671 gas . $672 gio . $673 trong (0..5; 0 = tat)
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
    if rd(628) == 1 then
        if rd(662) ~= 0 then gd = 4 elseif rd(661) ~= 0 then gd = 3 elseif rd(660) ~= 0 then gd = 2 else gd = 1 end
        cau = gd
    elseif rd(939) ~= 0 then
        if rd(663) ~= 0 then gd = 5 else gd = 6 end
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
    wr(664, gd); wr(665, kinh); wr(666, cham); wr(667, cau)
    wr(670, thoMucNhiet(rd(601))); wr(671, thoMucPct(rd(607))); wr(672, thoMucPct(rd(605))); wr(673, thoMucPct(rd(606)))
end
