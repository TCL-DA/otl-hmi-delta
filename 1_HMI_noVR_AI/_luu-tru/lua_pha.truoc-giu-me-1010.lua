
-- ===== Z38 (10/10/2026) THANH GIAI DOAN Say / Maillard / Phat trien tren man van hanh cua chu xuong
-- (chu may gui mau: "cai nay dep ne, them vao dc cho nao dc khong") =====
-- Vao (macro dong ho chep tu board): $694 / $695 phut / giay rang (W40068 / W40069) . $696 / $697 phut / giay het Say = Yellow (W40074 / 75)
--   . $698 / $699 phut / giay No 1 = FCs (W40077 / 78); 0 = chua toi moc
-- Ra: $680 / $681 / $682 so buoc 0..60 cua thanh do (toi hien tai) / nau (toi FCs) / xanh (toi het Say) - ba den anh chong nhau
--   $683 / $684 / $685 Say phut / giay / %  .  $686 / $687 / $688 Maillard phut / giay / %  .  $689 / $690 Phat trien phut / giay
-- Thang thanh: 20 phut tinh tu luc nap hat, rang qua 20 phut thi gian theo (T x 1,05).
local PHA_BUOC = 60
local function phaGhi(a, v) if rd(a) ~= v then wr(a, v) end end
local function phaView()
    -- 10/10 rang that: luc LAM NONG board ghi thoi gian lam nong vao W40068 / W40069 -> chi tinh khi dang co me ($628 = START);
    -- ngoai me giu so me vua rang de xem lai, bat dau lam nong ($668 = W40040) thi xoa
    if rd(628) ~= 1 then
        if rd(668) == 1 then for a = 680, 690 do phaGhi(a, 0) end end
        return
    end
    local T = rd(694) * 60 + rd(695)                   -- W40068 phut + W40069 giay (panel that 10/10: 69 khong phai tong giay)
    if T <= 0 or T > 20000 then
        for a = 680, 690 do phaGhi(a, 0) end
        return
    end
    local Y = rd(696) * 60 + rd(697)
    local F = rd(698) * 60 + rd(699)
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
    phaGhi(680, k(T))
    phaGhi(681, k(fE))
    phaGhi(682, k(yE))
    local say = yE
    local mai = 0
    if Y > 0 then mai = fE - yE end
    local dev = 0
    if F > 0 and F < T then dev = T - F end
    phaGhi(683, math.floor(say / 60)); phaGhi(684, say % 60); phaGhi(685, math.floor(say * 100 / T + 0.5))
    phaGhi(686, math.floor(mai / 60)); phaGhi(687, mai % 60); phaGhi(688, math.floor(mai * 100 / T + 0.5))
    phaGhi(689, math.floor(dev / 60)); phaGhi(690, dev % 60)
end
