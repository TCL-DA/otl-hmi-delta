
-- ===== DO THI TU GIAN KHUNG KHONG MEO (08/10/2026 toi, chu may: "5 phut -> 10 -> 15 -> 20 -> 30 -> 35, muot, khong dau to duoi nho") =====
-- Bo ghi 1 (do thi 2:77 + 21:11) lay mau THEO BIT $1720.0 (moi suon len = 1 dong), doc $1700..$1712 (cung bo cuc $600..$612).
-- Do thi 9.1 xep diem CACH DEU theo thu tu, 168 diem / khung (do panel that: 9 s -> 25,2 phut, 12,5 s -> 35 phut).
-- Khung 5/10/15/20/30/35 phut <=> chu ky P = khung*60/168 (1,79 / 3,57 / 5,36 / 7,14 / 10,71 / 12,5 s).
-- Lua giu so lieu goc moi giay; diem thu i = gia tri tai giay i*P. Toi 90 % khung: xoa bo ghi 1 ($1721.0) roi GHI LAI ca duong
-- theo P moi (moi nhip 250 ms toi DT_LO diem, xung DT_MS ms) -> diem luon cach deu, khong co doan dau gian duoi co.
-- $1722.0/.1/.2 = o phong / thu / ve goc cua do thi: Lua chi bam VE GOC (giu 4 s, do panel that can >= 3 s) luc dau me.
-- O theo doi (trong dai Modbus TCP $0..$1023): $700 cap khung 1..6, $701 so diem da ghi, $702 1 = dang ghi lai,
-- $703 so lan ghi lai, $704 giay tu luc bat ghi do thi. Chinh tay: $705 so diem ghi lai / nhip (0 = 6), $706 ms xung (0 = 15).
local KHUNG = {5, 10, 15, 20, 30, 35}
local NDIEM = 168
local KENH = {1, 2, 3, 5, 6, 7, 12}       -- word cua khoi $600..$612 giu goc: BT, ET, RoR, gio, trong, gas, BT moc
local MOC = 12
local goc = {}
local dtCo, dtGiay, dtPhan, dtSecCu = 0, 0, 0, -1
local dtCap, dtP, dtI = 1, 0, 0
local dtVeLai, dtJ, dtLan = false, 0, 0
local dtXung, dtGiuGoc, dtXoa = 0, 0, 0
local mocGiay, mocMau = 0, 0

-- Dong ho: sys.GetTick() (ms). Do 08/10 tren HMIApp: gio board chep sang $620..$622 chi doi theo PHUT (giay luon 0) -> khong dung.
local coTick = (sys.GetTick ~= nil)
local function msTu(t0)
    local d = sys.GetTick() - t0
    if d < 0 then d = d + 4294967296 end
    return d
end


local function dtLo() local n = rd(705) if n == 0 then n = 6 end return n end
local function dtMs() local n = rd(706) if n == 0 then n = 15 end return n end

local function dtLuuGiay(s)                 -- so lieu goc cua giay s (chi can toi lan gian cuoi)
    if dtCap >= #KHUNG then return end
    for _, k in ipairs(KENH) do
        if goc[k] == nil then goc[k] = {} end
        goc[k][s] = (k == MOC) and mocGiay or rd(600 + k)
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

local function doThi()
    local m = rd(MOC + 600)
    if m > mocGiay then mocGiay = m end
    if m > mocMau then mocMau = m end
    local co = rd(615)
    if co == 1 and dtCo == 0 then dtBatDau() end
    dtCo = co
    if dtGiuGoc > 0 then dtGiuGoc = dtGiuGoc - 1; if dtGiuGoc == 0 then wr(1722, 0) end end
    if co ~= 1 then
        if dtXung == 1 then wr(1720, 0); dtXung = 0 end
        return
    end
    dtDongHo()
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
    elseif dtCap < #KHUNG and t >= 0.9 * KHUNG[dtCap] * 60 then
        dtCap = dtCap + 1
        dtP = KHUNG[dtCap] * 60 / NDIEM
        dtVeLai, dtJ = true, 0
        dtLan = dtLan + 1
        wr(1721, 1); dtXoa = 2
    elseif dtI * dtP <= t then                               -- diem song: so hien tai, BT moc = lon nhat tu diem truoc
        for k = 0, 12 do wr(1700 + k, 0) end
        for _, k in ipairs(KENH) do wr(1700 + k, (k == MOC) and mocMau or rd(600 + k)) end
        mocMau = 0
        wr(1720, 1); dtXung = 1
        dtI = dtI + 1
    end
    wr(700, dtCap); wr(701, dtVeLai and dtJ or dtI); wr(702, dtVeLai and 1 or 0); wr(703, dtLan); wr(704, dtGiay)
end
