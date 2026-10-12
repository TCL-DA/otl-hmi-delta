
-- ===== TAI KHOAN PIN (09/10/2026, chu may: "ma PIN rieng tung nguoi", "khoi phuc bang ma goi OTL") =====
-- Macro nen kiem PIN / vai / dang xuat (ui_tai_khoan.py). Lua lam nhung viec macro khong lam duoc (tran 512 dong / macro):
--  1) Khoa 30 s sau 5 lan sai (Z34; dang co me / lam nong thi macro KHONG khoa). Bo dem nam o $M1533 (GIU khi mat dien), macro chep
--     sang $957. Lua dem TK_KHOA_S (sys.GetTick) roi xin macro xoa: $857 = 1. $859 = so giay con lai. Bat may lai dang khoa -> dem lai.
--  2) Khoi phuc PIN chu xuong: 'Reset' ($863 = 1) -> MA THU 6 so ($864 / $865). OTL tinh MA MO bang ma_mo_otl.py + bi mat RIENG TUNG
--     MAY. Nhap $866 / $867 + OK ($868 = 1): dung -> $858 = PIN tam, $869 = 1 (macro ghi nguoi 1, vai chu xuong, bat co phai doi PIN).
--  3) KIEM BANG NGUOI DUNG (chu xuong sua truc tiep $M1510.. PIN, $M1520.. vai tren man Accounts): PIN phai 0 hoac 1000..65535 va
--     KHONG TRUNG nguoi khac; vai 0..2; khong duoc bo chu xuong CUOI CUNG. Sai -> tra ve gia tri cu + $855 (bit0 PIN ngan,
--     bit1 PIN trung, bit2 phai con 1 chu xuong), tu xoa sau 6 s.
--  4) NHAT KY THEO NGUOI vao the nho USB (cung vung su kien cua ghiSuKien): ma = 9000 + loai * 16 + so nguoi (0 = khong ro)
--       loai 1 dang nhap · 2 dang xuat · 3 sai PIN · 4 bi khoa 5 phut · 5 tu doi PIN · 6 khoi phuc bang ma OTL · 7 sai ma OTL
--            8 chu xuong doi PIN cua nguoi n · 9 chu xuong doi vai nguoi n · 10 bam Start me · 11 nhap bang nguoi dung bi tu choi
--     $861 = ma su kien tai khoan gan nhat, $862 = so su kien tai khoan tu luc bat may (de kiem tren may ao khong co USB).
local TK_BI_MAT = __BI_MAT_MAY__
local TK_N, TK_PIN0, TK_VAI0 = 10, 1509, 1519
local TK_KHOA_S = 30                -- giay khoa sau 5 lan sai (truoc 300 s); dang co me / lam nong macro khong khoa
local tkKhoaT = nil
local tkThu, tkMo = nil, nil
local tkPin, tkVai = {}, {}
local tkNguoiCu, tkSaiCu, tkDoiCu, tkMoCu, tkStartCu = 0, 0, 0, 0, 0
local tkBaoT, tkDem = nil, 0
local tkCoM = (mem.static ~= nil)

local function rdM(n) return mem.static.Read(n) % 65536 end
local function wrM(n, v) mem.static.Write(n, v % 65536) end

local function tkSuKien(loai, nguoi)
    local ma = 9000 + loai * 16 + (nguoi or 0)
    tkDem = tkDem + 1
    wr(861, ma); wr(862, tkDem)
    thu(function() ghiSuKien(ma) end)
end

local function tkMaMo(thu_)
    local h = TK_BI_MAT % 999983
    local s = thu_
    for i = 1, 6 do
        local d = s % 10
        s = math.floor(s / 10)
        h = (h * 131 + d * 7919 + i * 104729 + TK_BI_MAT % 65521) % 999983
    end
    return (h * 7 + thu_) % 1000000
end

local function tkBao(bit)
    wr(855, bit); tkBaoT = sys.GetTick()
end

local function tkNapBang()
    for n = 1, TK_N do tkPin[n] = rdM(TK_PIN0 + n); tkVai[n] = rdM(TK_VAI0 + n) end
end

local function tkKiemBang()
    local nguoi = rd(952)
    for n = 1, TK_N do
        local p = rdM(TK_PIN0 + n)
        if p ~= tkPin[n] then
            local loi = 0
            if p ~= 0 and p < 1000 then loi = 1 end
            if loi == 0 and p ~= 0 then
                for m = 1, TK_N do
                    if m ~= n and tkPin[m] == p then loi = 2 end
                end
            end
            if loi ~= 0 then
                wrM(TK_PIN0 + n, tkPin[n]); tkBao(loi); tkSuKien(11, n)
            else
                tkPin[n] = p
                if rd(951) == 1 and nguoi ~= n then tkSuKien(8, n) end     -- chu xuong sua PIN nguoi khac (tu doi = loai 5)
            end
        end
        local v = rdM(TK_VAI0 + n)
        if v ~= tkVai[n] then
            local loi = 0
            if v > 2 then loi = 4 end
            if loi == 0 and tkVai[n] == 2 and v ~= 2 then           -- ha / tat mot chu xuong: phai con chu xuong khac
                local con = 0
                for m = 1, TK_N do
                    if m ~= n and tkVai[m] == 2 and tkPin[m] ~= 0 then con = con + 1 end
                end
                if con == 0 then loi = 4 end
            end
            if loi ~= 0 then
                wrM(TK_VAI0 + n, tkVai[n]); tkBao(loi); tkSuKien(11, n)
            else
                tkVai[n] = v
                if rd(951) == 1 then tkSuKien(9, n) end
            end
        end
    end
    if tkBaoT ~= nil and msTu(tkBaoT) > 6000 then wr(855, 0); tkBaoT = nil end
end

local function tkNhatKy()
    local nguoi = rd(952)
    if nguoi ~= tkNguoiCu then
        if nguoi ~= 0 then tkSuKien(1, nguoi) else tkSuKien(2, tkNguoiCu) end
        tkNguoiCu = nguoi
    end
    local sai = rd(957)
    if sai > tkSaiCu then
        tkSuKien(3, 0)
        if sai >= 5 and tkSaiCu < 5 then tkSuKien(4, 0) end
    end
    tkSaiCu = sai
    local doi = rd(854)
    if doi == 1 and tkDoiCu ~= 1 then tkSuKien(5, nguoi) end
    tkDoiCu = doi
    local mo = rd(869)
    if mo ~= tkMoCu then
        if mo == 4 then tkSuKien(6, 1) elseif mo == 2 then tkSuKien(7, 0) end
        tkMoCu = mo
    end
    local st = rd(848)
    if st == 1 and tkStartCu == 0 then tkSuKien(10, nguoi) end
    tkStartCu = st
end

if tkCoM then thu(tkNapBang) end
tkSaiCu = rd(957)

local tkHienT
local function taiKhoan()
    -- 0) Z18 'Show PINs' ($873): chi chu xuong, tu che lai sau 10 s
    if rd(873) == 1 then
        if rd(951) ~= 1 then
            wr(873, 0); tkHienT = nil
        else
            if tkHienT == nil then tkHienT = sys.GetTick() end
            if msTu(tkHienT) >= 10000 then wr(873, 0); tkHienT = nil end
        end
    else
        tkHienT = nil
    end
    -- 1) khoa 30 s (Z34 10/10, chu may: "may rang ma khoa 5 phut la ngu lam") - bo dem giu qua mat dien
    if rd(957) >= 5 then
        if tkKhoaT == nil then tkKhoaT = sys.GetTick() end
        local con = TK_KHOA_S - math.floor(msTu(tkKhoaT) / 1000)
        if con <= 0 then
            wr(857, 1); wr(859, 0); tkKhoaT = nil               -- macro xoa $M1533 + $959
        else
            wr(859, con)
        end
    elseif tkKhoaT ~= nil then
        tkKhoaT = nil; wr(859, 0)
    end
    -- 2) ma goi OTL
    if rd(863) == 1 then
        if tkThu == nil then
            math.randomseed(sys.GetTick() % 2147483647)
            tkThu = math.random(100000, 999999)
            tkMo = tkMaMo(tkThu)
            wr(864, math.floor(tkThu / 1000)); wr(865, tkThu % 1000)
            wr(866, 0); wr(867, 0)
        end
        if rd(868) == 1 then
            wr(868, 0)
            if rd(866) * 1000 + rd(867) == tkMo then
                local tam, trung = 0, true
                while trung do                                -- PIN tam khong duoc trung PIN nguoi khac (bang kiem se tra lai)
                    tam = math.random(1000, 9999)
                    trung = false
                    for m = 2, TK_N do if tkPin[m] == tam then trung = true end end
                end
                wr(858, tam); wr(869, 1)
                tkThu = nil                                   -- ma da dung, lan sau ma moi
            else
                wr(869, 2)
            end
        end
    elseif tkThu ~= nil then
        tkThu, tkMo = nil, nil
        wr(864, 0); wr(865, 0)
    end
    -- 3) bang nguoi dung + 4) nhat ky
    if tkCoM then tkKiemBang() end
    tkNhatKy()
end
