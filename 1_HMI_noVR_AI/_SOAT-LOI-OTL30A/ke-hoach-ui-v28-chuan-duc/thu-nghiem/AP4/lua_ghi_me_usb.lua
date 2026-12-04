-- OTL-30A: ghi me rang vao THE NHO (USB cam tren HMI, Extended Memory EM0) + cho web PC doc tu xa qua Modbus TCP.
-- 07/10/2026. Do tren panel that: mem.em.Write(0, dia_chi, gia_tri) / mem.em.Read(0, dia_chi) chay dung khi co USB.
-- Nguon so lieu: $600..$616 (macro dong ho chep tu board moi giay): $601 BT, $602 ET, $603 RoR BT, $605 gio,
-- $606 trong, $607 gas, $610 max RoR, $611 giay TP->max, $612 BT moc, $614 ma moc 1..5, $615 co ghi do thi, $616 giay moc.
--
-- Bo cuc EM0 (word):
--   0 = 0x4F54 ('OT'), 1 = phien ban, 2/3 = tong so ban ghi (lo/hi), 4 = so me
--   1000 + b*32 : tom tat me b  [0 so me, 1 nam%100, 2 thang, 3 ngay, 4 gio, 5 phut, 6 giay, 7/8 ban ghi dau (lo/hi),
--                 9 so ban ghi, 10 BT charge, 11 BT TP, 12 giay TP, 13 BT DE, 14 giay DE, 15 BT FCs, 16 giay FCs,
--                 17 BT drop, 18 giay drop, 19 max RoR, 20 giay TP->max, 21 xong(1), 22 giay tu Start toi Charge]
--   12/10 (ban HMI tu LO65): o tom tat ghi VONG, me b nam o (b-1) % 3092 + 1 (o 3093 cham vung su kien 100000) — doan
--                 thay the nam o ui_zoom.VONG_TOM_TAT, web doc bang panel_web.o_tom_tat
--   6/7 = tong so su kien (lo/hi); 100000 + k*4 : su kien k [ma trang thai board, nam%100*100+thang,
--                 ngay*100+gio, phut*100+giay]  (ma lay tu $626 = W40041, ghi moi lan doi)
--   400000 + i*10 : ban ghi i [0 so me, 1 giay tu Start, 2 BT, 3 ET, 4 RoR BT, 5 gas, 6 gio, 7 trong, 8 ma moc, 9 max RoR]
-- Web doc: ghi $501/$502 = dia chi EM (lo/hi), $503 = so word (<=200), roi $500 = so yeu cau moi;
--   Lua chep EM ra $300..$499, ghi $505 = 0 (1 = loi), $504 = so yeu cau da xong.
-- Trang thai: $506/$507 tong ban ghi, $508 so me, $509 1 = EM chay / 2 = loi EM, $510 dem song, $511 1 = co gio he thong,
-- $512 so lan Lua khoi dong (EM0[5]), $513/$514 tong so su kien trang thai da ghi.
-- Do 07/10 lan 1: Lua bi CHAY LAI giua me (nghi vong lap ghi ~35 o EM lien mot nhip qua lau) -> bot ghi moi nhip,
-- va khoi dong lai giua me thi NOI TIEP me cuoi chua dong.

local EM = 0
local SUM0, SUMW = 1000, 32
local REC0, RECW = 400000, 10
local CHU_KY = 10
local WIN = 300

local function emR(a) return mem.em.Read(EM, a) end
local function emW(a, v) mem.em.Write(EM, a, v % 65536) end
local function rd(n) return mem.inter.Read(n) % 65536 end
local function wr(n, v) mem.inter.Write(n, v % 65536) end

-- L48 (07/10): HMIApp KHONG co pcall ("Main.lua:49: attempt to call a nil value (global 'pcall')" -> Lua chet, hop Error de len
-- man hinh). Co pcall thi dung, khong co thi goi thang (mem.em thieu USB thi dung, khong bao loi). $515 = 1 co pcall / 2 khong (0 = Lua chua chay).
local thu = pcall or function(f, ...) f(...) return true end
wr(515, pcall and 1 or 2)

local function gio()
    -- KHONG dung os.date: do 07/10 lam may Lua cua panel sap (pcall khong do duoc). Gio lay tu HMI:
    -- macro dong ho chep W40033..W40038 (gio, phut, giay, ngay, thang, nam) sang $620..$625.
    local h, mi, se, d, mo, y = rd(620), rd(621), rd(622), rd(623), rd(624), rd(625)
    wr(511, (y > 0) and 1 or 0)
    return y % 100, mo, d, h, mi, se
end

local nrec, nb, khoiDong, nsk = 0, 0, 0, 0
local SK0 = 100000
local function luuDem()
    emW(2, nrec % 65536)
    emW(3, math.floor(nrec / 65536))
end

local function khoiTaoEM()
    return thu(function()
        if emR(0) ~= 0x4F54 then
            emW(0, 0x4F54); emW(1, 1); emW(2, 0); emW(3, 0); emW(4, 0); emW(5, 0)
        end
        nrec = emR(2) + emR(3) * 65536
        nb = emR(4)
        nsk = emR(6) + emR(7) * 65536
        khoiDong = emR(5) + 1
        emW(5, khoiDong)
    end)
end

-- 06/11/2026 (chu may: "khong co SD/USB thi HMI van chay binh thuong, khong bao loi"): truoc day cho USB toi 10 s
-- MOI lan bat may, may khong cam the thi lan nao cung dung 10 s. Nay cho 1 s; khong thay thi chay tiep va TU THU LAI
-- moi 30 s -> cam USB vao luc may dang chay van nhan, khong phai khoi dong lai.
local okInit = false
local demThuLai = 0
for lan = 1, 4 do
    okInit = khoiTaoEM()
    if okInit then break end
    sys.Sleep(250)
end
wr(509, okInit and 1 or 2)
wr(512, khoiDong)

local coCu = rd(615)
local maCu = 0
local dangMe = false
local base, tMe, nTrong, nhip, demGiay = 0, 0, 0, 0, 0
local choDong = 0       -- giay con cho sau khi co ghi do thi tat (Drop): moc 5 thuong toi SAU co tat
local reqXong = rd(504)
local sttCu = rd(626)

local function ghiSuKien(ma)            -- moi lan ma trang thai board doi: luu vao the nho (EM0)
    if nsk >= 74999 then return end     -- vung 100000..399999 day thi thoi (75 000 su kien)
    local y, mo, d, h, mi, se = gio()
    local a = SK0 + nsk * 4
    emW(a, ma); emW(a + 1, y * 100 + mo); emW(a + 2, d * 100 + h); emW(a + 3, mi * 100 + se)
    nsk = nsk + 1
    emW(6, nsk % 65536); emW(7, math.floor(nsk / 65536))
end
local song = 0

local function moMe()
    nb = nb + 1
    base = SUM0 + nb * SUMW
    local y, mo, d, h, mi, se = gio()
    local hdr = {nb, y, mo, d, h, mi, se, nrec % 65536, math.floor(nrec / 65536)}
    for i = 1, #hdr do emW(base + i - 1, hdr[i]) end   -- vung moi trong file EM von = 0: chi ghi 9 o dau
    emW(4, nb)
    tMe, nTrong, demGiay = 0, 0, CHU_KY
    dangMe = true
end

local function noiTiep()                    -- Lua chay lai khi co ghi do thi dang = 1: noi tiep me cuoi neu chua dong
    if nb > 0 then
        base = SUM0 + nb * SUMW
        if emR(base + 21) == 0 then
            nTrong = emR(base + 9)
            tMe = nTrong * CHU_KY
            demGiay = 0
            dangMe = true
            return
        end
    end
    moMe()
end
if okInit and coCu == 1 then thu(noiTiep) end

local function ghiMoc(ma)
    local bt, t = rd(612), rd(616)
    if ma == 1 then emW(base + 10, bt); emW(base + 22, tMe)
    elseif ma == 2 then emW(base + 11, bt); emW(base + 12, t)
    elseif ma == 3 then emW(base + 13, bt); emW(base + 14, t)
    elseif ma == 4 then emW(base + 15, bt); emW(base + 16, t)
    elseif ma == 5 then emW(base + 17, bt); emW(base + 18, t) end
end

local function ghiBanGhi()
    local a = REC0 + nrec * RECW
    local v = {nb, tMe, rd(601), rd(602), rd(603), rd(607), rd(605), rd(606), rd(614), rd(610)}
    for i = 1, RECW do emW(a + i - 1, v[i]) end
    nrec = nrec + 1
    nTrong = nTrong + 1
    emW(base + 9, nTrong)
    luuDem()
end

local function dongMe()
    emW(base + 19, rd(610))
    emW(base + 20, rd(611))
    emW(base + 21, 1)
    dangMe = false
end

local function phucVu()
    local id = rd(500)
    if id == reqXong then return end
    local ok = thu(function()
        local a = rd(501) + rd(502) * 65536
        local n = math.min(rd(503), 100)
        for i = 0, n - 1 do wr(WIN + i, emR(a + i)) end
    end)
    wr(505, ok and 0 or 1)
    wr(504, id)
    reqXong = id
end

while true do
    local ok = thu(function()
        local stt = rd(626)
        if stt ~= sttCu and stt ~= 0 then ghiSuKien(stt) end
        sttCu = stt
        local co = rd(615)
        if co == 1 and coCu == 0 then
            if dangMe then dongMe() end           -- me moi bat dau khi me cu con dang cho dong
            choDong = 0
            moMe()
        end
        if dangMe then
            local ma = rd(614)
            if ma ~= 0 and ma ~= maCu then ghiMoc(ma) end
            maCu = ma
        end
        nhip = nhip + 1
        if nhip >= 4 then                    -- 4 x 250 ms = 1 giay
            nhip = 0
            if not okInit then               -- chua co USB: thu lai moi 30 s (cam vao giua chung van nhan)
                demThuLai = demThuLai + 1
                if demThuLai >= 30 then demThuLai = 0; okInit = khoiTaoEM() end
            end
            if dangMe then
                tMe = tMe + 1
                if choDong > 0 then
                    choDong = choDong - 1
                    if choDong == 0 then dongMe() end
                else
                    demGiay = demGiay + 1
                    if demGiay >= CHU_KY then demGiay = 0; ghiBanGhi() end
                end
            end
            song = song + 1
            wr(510, song)
            wr(506, nrec % 65536); wr(507, math.floor(nrec / 65536)); wr(508, nb); wr(512, khoiDong)
            wr(513, nsk % 65536); wr(514, math.floor(nsk / 65536))
        end
        if co == 0 and coCu == 1 and dangMe then choDong = 15 end   -- cho 15 s nhan moc Drop + max RoR cuoi
        coCu = co
        phucVu()
    end)
    wr(509, ok and 1 or 2)
    sys.Sleep(250)
end
