
-- ===== Z38 (10/10/2026) THANH GIAI DOAN Say / Maillard / Phat trien tren man van hanh cua chu xuong
-- (chu may gui mau: "cai nay dep ne, them vao dc cho nao dc khong") =====
-- Vao (macro dong ho chep tu board): $914 / $915 phut / giay rang (W40068 / W40069) . $916 / $917 phut / giay het Say = Yellow (W40074 / 75)
--   . $918 / $919 phut / giay No 1 = FCs (W40077 / 78); 0 = chua toi moc
-- Ra (PHA_RA = $900): +0 / +1 / +2 so buoc 0..60 cua thanh do (toi hien tai) / nau (toi FCs) / xanh (toi het Say) - ba den anh chong nhau
--   +3 / +4 / +5 Say phut / giay / %  .  +6 / +7 / +8 Maillard phut / giay / %  .  +9 / +10 Phat trien phut / giay
-- Thang thanh: 20 phut tinh tu luc nap hat, rang qua 20 phut thi gian theo (T x 1,05).
-- 10/10 chieu: O RA doi tu $680..$690 sang $900..$910. Panel la RTU Slave: W400nn cua board = $(nn-1) -> bang ngay gio 30 ho so
-- board ghi vao 40601..40810 de len $600..$809 (do tren panel that: bam 'Lam moi' man Ho so, $683 / $686 / $688 = 77 -> 0,
-- $903 / $906 giu 77). Me that LO47 + LO49: dong cua xa che do rang thuong -> board nap lai ngay gio -> Say / Maillard ve 0.
local PHA_RA = 900
local PHA_BUOC = 60
local PHA_MOI = 8                                     -- START = 1 lien tuc 8 nhip (~2 s) moi la me moi -> xoa so me cu
local phaDem = 0
local function phaGhi(a, v) if rd(a) ~= v then wr(a, v) end end
local function phaView()
    -- 10/10 rang that: luc LAM NONG board ghi thoi gian lam nong vao W40068 / W40069 -> chi tinh khi dang co me ($628 = START).
    -- Rang that LO47: 36 s sau xa, dung luc DONG CUA XA (ma 89), so me vua rang bi xoa -> ban nay KHONG xoa theo co lam nong /
    -- thoi gian bat thuong nua: moi nhip deu tinh lai tu T / Y / F, ngoai me thi GIU nguyen; chi xoa khi sang me moi that.
    if rd(628) ~= 1 then
        phaDem = 0
        return
    end
    if phaDem < PHA_MOI then
        phaDem = phaDem + 1
        if phaDem == PHA_MOI then for a = PHA_RA, PHA_RA + 10 do phaGhi(a, 0) end end
        return
    end
    local T = rd(914) * 60 + rd(915)                   -- W40068 phut + W40069 giay (panel that 10/10: 69 khong phai tong giay)
    if T <= 0 or T > 20000 then return end
    local Y = rd(916) * 60 + rd(917)
    local F = rd(918) * 60 + rd(919)
    local W = 1200
    if T * 1.05 > W then W = math.floor(T * 1.05) end
    local function k(s)
        local v = math.floor(s * PHA_BUOC / W + 0.5)
        if v > PHA_BUOC then v = PHA_BUOC end
        if v < 0 then v = 0 end
        return v
    end
    local yE = T
    if Y > 0 and Y < T then yE = Y end
    local fE = T
    if F > 0 and F < T then fE = F end
    if fE < yE then fE = yE end
    phaGhi(PHA_RA + 0, k(T))
    phaGhi(PHA_RA + 1, k(fE))
    phaGhi(PHA_RA + 2, k(yE))
    local say = yE
    local mai = 0
    if Y > 0 then mai = fE - yE end
    local dev = 0
    if F > 0 and F < T then dev = T - F end
    phaGhi(PHA_RA + 3, math.floor(say / 60)); phaGhi(PHA_RA + 4, say % 60); phaGhi(PHA_RA + 5, math.floor(say * 100 / T + 0.5))
    phaGhi(PHA_RA + 6, math.floor(mai / 60)); phaGhi(PHA_RA + 7, mai % 60); phaGhi(PHA_RA + 8, math.floor(mai * 100 / T + 0.5))
    phaGhi(PHA_RA + 9, math.floor(dev / 60)); phaGhi(PHA_RA + 10, dev % 60)
end
