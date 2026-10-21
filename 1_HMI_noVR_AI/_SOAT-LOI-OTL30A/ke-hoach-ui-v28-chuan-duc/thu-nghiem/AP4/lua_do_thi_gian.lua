
-- ===== DO THI TU GIAN KHUNG KHONG MEO (08/10/2026 toi, chu may: "5 phut -> 10 -> 15 -> 20 -> 30 -> 35, muot, khong dau to duoi nho") =====
-- Bo ghi 1 (do thi 2:77 + 21:11) lay mau THEO BIT $1720.0 (moi suon len = 1 dong), doc $1700..$1712 (cung bo cuc $820..$832).
-- Do thi 9.1 xep diem CACH DEU theo thu tu, 168 diem / khung (do panel that: 9 s -> 25,2 phut, 12,5 s -> 35 phut).
-- Khung 5/10/15/20/30/35 phut <=> chu ky P = khung*60/168 (1,79 / 3,57 / 5,36 / 7,14 / 10,71 / 12,5 s).
-- Lua giu so lieu goc moi giay; diem thu i = gia tri tai giay i*P. Toi 90 % khung: xoa bo ghi 1 ($1721.0) roi GHI LAI ca duong
-- theo P moi (moi nhip 250 ms toi DT_LO diem, xung DT_MS ms) -> diem luon cach deu, khong co doan dau gian duoi co.
-- $1722.0/.1/.2 = o phong / thu / ve goc cua do thi: Lua chi bam VE GOC (giu 4 s, do panel that can >= 3 s) luc dau me.
-- O theo doi (trong dai Modbus TCP $0..$1023): $700 cap khung 1..6, $701 so diem da ghi, $702 1 = dang ghi lai,
-- $703 so lan ghi lai, $704 giay tu luc bat ghi do thi. Chinh tay: $705 so diem ghi lai / nhip (0 = 6), $706 ms xung (0 = 15).
-- 09/10 chu may (xem panel that: gian 5 cap "qua xau"): khung dau 18 phut (do thi bat ~1,5 phut truoc nap + me 14-15 phut nam gon),
-- qua 90 % (16,2 phut) moi gian MOT lan len 25 phut
local KHUNG = {18, 25}
local NDIEM = 168
local KENH = {1, 2, 3, 5, 6, 7, 8, 12}    -- word cua khoi $820..$832 giu goc: BT, ET, RoR, gio, trong, gas, GIO RANG, BT moc
local MOC = 12
-- 14/10 (Z56, chu may: "nen co them phut va giay rang tuong ung"): word 8 cua BAN GHI do thi = 10000 + giay rang ($828 phut,
-- $829 giay). Lon hon truc 0..350 nen duong 8 (mau luoi) khong ve vao vung duong cong; con tro chep gia tri tai diem do ra $1124,
-- Lua giai ra $1125 phut / $1126 giay cho the con tro. Khoi $820 (web, bang lich su) KHONG doi.
local GIO = 8
-- 15/10 (panel that): do thi 2:77 nField = 7 -> Delta chi chep con tro cho 7 duong dau, duong 8 khong chep -> the 'Tai 00:00'.
-- Sua: nField = 8, duong 8 truc rieng 0..30000 (GlobeMinMax = 0), word 8 = giay rang THO (nam trong truc, ve sat day mau luoi).
local GIO_GOC = 0
local function gioRang() return GIO_GOC + rd(828) * 60 + rd(829) end
local gioCuCT = -1
local function gioConTro()                  -- giai o con tro $1124 -> $1125 phut, $1126 giay (chua cham / so la -> 0 : 0)
    local v = rd(1124)
    if v == gioCuCT then return end
    gioCuCT = v
    local s = (v >= GIO_GOC) and (v - GIO_GOC) or 0
    wr(1125, math.floor(s / 60)); wr(1126, s % 60)
end
local goc = {}
local dtCo, dtGiay, dtPhan, dtSecCu = 0, 0, 0, -1
local dtCap, dtP, dtI = 1, 0, 0
local dtVeLai, dtJ, dtLan = false, 0, 0
local dtXung, dtGiuGoc, dtXoa = 0, 0, 0
local mocGiay, mocMau = 0, 0

-- Dong ho: sys.GetTick() (ms). Do 08/10 tren HMIApp: gio board chep sang $840..$842 chi doi theo PHUT (giay luon 0) -> khong dung.
local coTick = (sys.GetTick ~= nil)
local function msTu(t0)
    local d = sys.GetTick() - t0
    if d < 0 then d = d + 4294967296 end
    return d
end


-- 09/10 DO panel that: xung 15 ms -> History bo sot phan lon diem (duong cong bop con 1/4 khung); 60 ms -> du 78 %; 120 ms -> du 102 %.
-- Chot 2 diem/nhip, xung 120 ms (~4 diem/s, ve lai 168 diem ~45 s).
local function dtLo() local n = rd(705) if n == 0 then n = 2 end return n end
-- 09/10 chu may "do thi xau": RoR chi ve tu TP (nhu Artisan) - truoc TP RoR cua doan len nap (~30) roi am sau nap ve thanh cot dung
local ROR = 3
local tpGiay = nil
local function dtMs() local n = rd(706) if n == 0 then n = 120 end return n end

local function dtLuuGiay(s)                 -- so lieu goc cua giay s (chi can toi lan gian cuoi)
    if dtCap >= #KHUNG then return end
    for _, k in ipairs(KENH) do
        if goc[k] == nil then goc[k] = {} end
        if k == MOC then goc[k][s] = mocGiay elseif k == GIO then goc[k][s] = gioRang() else goc[k][s] = rd(820 + k) end
    end
    mocGiay = 0
end

local function dtLay(k, s)                  -- gia tri goc tai giay s (thieu thi lui ve giay gan nhat truoc do)
    local t = goc[k]
    if t == nil then return 0 end
    while s > 0 and t[s] == nil do s = s - 1 end
    return t[s] or 0
end

local function dtGhiDiem(i)                 -- ghi diem thu i tu so lieu goc vao $1700.. (chua bam)
    local s1 = math.floor(i * dtP)
    local s0 = (i == 0) and 0 or (math.floor((i - 1) * dtP) + 1)
    for k = 0, 12 do wr(1700 + k, 0) end
    for _, k in ipairs(KENH) do
        if k == MOC then
            local m = 0
            for s = s0, s1 do local v = dtLay(MOC, s) if v > m then m = v end end
            wr(1700 + k, m)
        elseif k == ROR and (tpGiay == nil or s1 < tpGiay) then
            wr(1700 + k, 0)
        else
            wr(1700 + k, dtLay(k, s1))
        end
    end
end

local function dtBatDau()
    goc, dtGiay, dtPhan = {}, 0, 0
    dtSecCu = coTick and sys.GetTick() or 0      -- moc ms luc bat ghi do thi
    dtCap = 1
    dtP = KHUNG[1] * 60 / NDIEM
    dtI, dtVeLai, dtJ = 0, false, 0
    mocGiay, mocMau = 0, 0
    tpGiay = nil
    wr(1720, 0); dtXung = 0
    wr(1721, 1); dtXoa = 2                  -- xoa bo ghi 1 (History tu ha bit sau khi xoa)
    wr(1722, 4); dtGiuGoc = 16              -- bam ve goc (zoom 1) giu 4 s
    dtLuuGiay(0)
end

local function dtDongHo()                   -- giay tu luc bat ghi do thi
    if coTick then
        local tt = msTu(dtSecCu) / 1000
        while dtGiay < math.floor(tt) do dtGiay = dtGiay + 1; dtLuuGiay(dtGiay) end
        dtPhan = tt - dtGiay
    else
        dtPhan = dtPhan + 0.25
        if dtPhan >= 1 then dtPhan = 0; dtGiay = dtGiay + 1; dtLuuGiay(dtGiay) end
    end
end

-- 09/10 chu may: bam Start batch ma do thi me truoc van con (firmware chi bat ghi khi BT dang tang gan charge).
-- $848 = W40001 (START, macro dong ho chep): suon 0 -> 1 thi xoa bo ghi 1 ngay + bam ve goc; ve van cho co ghi $835.
-- 09/10 (panel that 14:17): bo ghi 2 (USB, 1 mau/giay, nhieu tep) giu du lieu qua cac lan nap, chi xoa khi luu tep xong ($837) -> cac me
-- bi cat giua chung khong luu tep, so mau don len 10000 -> hop thoai "Reach the maximum numbers of records" hien lai MOI GIAY chan man hinh.
-- $1723.0 = bit xoa bo ghi 2 (DataClearVar02): xung 2 nhip o suon Start 0 -> 1 -> moi me bat dau bo dem rong.
-- 12/10 (Z44): $816 = 1 tu luc xoa do thi khi Start toi diem dau tien -> man 2 / 21 hien dong goi y "duong cong tu ve ngay truoc
-- khi nap hat" (lam nong co khi 20-30 phut voi do thi trong). $816 nam trong $811..$819 board khong ghi.
local DT_TRONG = 816
wr(DT_TRONG, 0)
local stCu, stXoa, stXoa2 = -1, 0, 0
local function xoaKhiStart()
    local st = rd(848)
    if st == 1 and stCu == 0 then
        wr(1721, 1); stXoa = 2
        wr(1723, 1); stXoa2 = 2
        wr(1722, 4); dtGiuGoc = 16
        if rd(835) ~= 1 then wr(DT_TRONG, 1) end       -- dang ghi roi (Start khi do thi da bat) thi diem toi ngay, khong goi y
    end
    stCu = st
    if stXoa > 0 then stXoa = stXoa - 1; if stXoa == 0 then wr(1721, 0) end end
    if stXoa2 > 0 then stXoa2 = stXoa2 - 1; if stXoa2 == 0 then wr(1723, 0) end end
end

-- 21/10 (Z66, soat panel that): $815 = dong goi y giua vung do thi (man 2 / 21), chi khi DANG CO ME va KHONG phai cong nhan
-- (man tho co cau rieng - hop goi y tung de len mat dong ho): 1 = do thi tu ghi truoc khi nap, 2 = ma 53 (long nong hon nhiet nap,
-- board tat gas cho BT nguoi). Dung me xong ($848 = 0) thi tat - truoc day $816 giu 1 sau khi Dung.
local function goiY()
    local v = 0
    if rd(848) == 1 and rd(926) == 0 then
        if rd(846) == 53 then v = 2 elseif rd(DT_TRONG) == 1 then v = 1 end
    end
    wr(815, v)
end

-- 21/10 (Z66): mo man Ho so (6 / 12 / 13) luc may ranh -> tu "Lam moi" (dao W40039 = $38, board doc lai ngay gio 30 o).
-- Panel khoi dong lai thi bang ngay gio ($600..$809) ve 0 -> truoc day tho thay 00/00/00 toi khi tu bam Lam moi.
local hsCu = true
local function lamMoiHoSo()
    local s = rd(21)
    local hs = (s == 6 or s == 12 or s == 13)
    if hs and not hsCu and rd(848) == 0 then wr(38, (rd(38) == 0) and 1 or 0) end
    hsCu = hs
end

-- 21/10 (Z66, panel that): hop thoai 8 / 11 / 16 / 17 / 18 / 20 MO LAN DAU sau khoi dong chi ve duoi tieu de ("DONG") -> tieu de an
-- theo $812.0, hien sau 2 nhip (~0,5 s) khi hop dang mo: panel ve tieu de o lan ve thu hai (lan nay ve du).
local hopDem = 0
local function tieuDeHop()
    local s = rd(21)
    if s == 8 or s == 11 or s == 16 or s == 17 or s == 18 or s == 20 then
        if hopDem < 2 then hopDem = hopDem + 1 end
    else
        hopDem = 0
    end
    wr(812, (hopDem >= 2) and 1 or 0)
end

local function doThi()
    xoaKhiStart()
    goiY()
    lamMoiHoSo()
    tieuDeHop()
    gioConTro()
    local m = rd(MOC + 820)
    if m > mocGiay then mocGiay = m end
    if m > mocMau then mocMau = m end
    local co = rd(835)
    if co == 1 and dtCo == 0 then dtBatDau() end
    dtCo = co
    if dtGiuGoc > 0 then dtGiuGoc = dtGiuGoc - 1; if dtGiuGoc == 0 then wr(1722, 0) end end
    -- 09/10 panel that 15:36: bam Xa luc dang ve lai khung -> co ghi tat -> bo do ve lai, chi con 1/4 duong cong.
    -- Dang ve lai thi VE CHO XONG du co da tat (khong them diem song).
    if co ~= 1 and not dtVeLai then
        if dtXung == 1 then wr(1720, 0); dtXung = 0 end
        return
    end
    if co == 1 then
        dtDongHo()
        if tpGiay == nil and rd(834) == 2 then tpGiay = dtGiay end
    end
    local t = dtGiay + dtPhan
    if dtXoa > 0 then                                        -- giu bit xoa 2 nhip roi ha, nhip sau moi ghi
        dtXoa = dtXoa - 1
        if dtXoa == 0 then wr(1721, 0) end
        return
    end
    if dtXung == 1 then wr(1720, 0); dtXung = 0; return end  -- ha bit: suon len ke tiep moi la dong moi
    if dtVeLai then                                          -- ghi lai ca duong theo chu ky moi, vai diem moi nhip
        local n = math.floor(t / dtP)
        local ms = dtMs()
        for _ = 1, dtLo() do
            if dtJ > n then break end
            dtGhiDiem(dtJ)
            wr(1720, 1); sys.Sleep(ms); wr(1720, 0); sys.Sleep(ms)
            dtJ = dtJ + 1
        end
        if dtJ > n then dtVeLai = false; dtI = dtJ; mocMau = 0 end
    elseif co ~= 1 then                                      -- me da xa: ve lai xong roi thi thoi, khong them diem
        dtVeLai = false
    elseif dtCap < #KHUNG and t >= 0.9 * KHUNG[dtCap] * 60 then
        dtCap = dtCap + 1
        dtP = KHUNG[dtCap] * 60 / NDIEM
        dtVeLai, dtJ = true, 0
        dtLan = dtLan + 1
        wr(1721, 1); dtXoa = 2
    elseif dtI * dtP <= t then                               -- diem song: so hien tai, BT moc = lon nhat tu diem truoc
        for k = 0, 12 do wr(1700 + k, 0) end
        for _, k in ipairs(KENH) do
            local v = (k == MOC) and mocMau or rd(820 + k)
            if k == GIO then v = gioRang() end
            if k == ROR and tpGiay == nil then v = 0 end
            wr(1700 + k, v)
        end
        mocMau = 0
        wr(1720, 1); dtXung = 1
        dtI = dtI + 1
        wr(DT_TRONG, 0)
    end
    wr(700, dtCap); wr(701, dtVeLai and dtJ or dtI); wr(702, dtVeLai and 1 or 0); wr(703, dtLan); wr(704, dtGiay)
end
