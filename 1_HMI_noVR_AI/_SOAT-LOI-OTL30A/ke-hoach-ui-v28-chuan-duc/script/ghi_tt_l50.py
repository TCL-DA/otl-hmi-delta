# -*- coding: utf-8 -*-
"""L50 (đêm 07->08/10/2026, chủ máy giao 20 việc làm tới sáng): ghi trạng thái đợt H/I + kết quả đêm vào trang-thai.json
và đưa PH / ĐNTĐ mới vào hàng đợi nhật ký (script/nk.py ghi). Chạy lại được (ghi đè khối ap4_dot_hi_l48_l50).
    python ghi_tt_l50.py && python nk.py"""
import json
import os

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'trang-thai.json')
HD = os.path.join(HS, 'script', 'nk_hang-doi.txt')

KHOI = {
    'trang_thai': 'AP4I = ban phat hanh hien tai (L49 + L50 o giay); gac 0/0/0, don-vi 337/337, kiem_i + kiem_giay dat, B0 80/80 '
                  '- CHUA nap panel that (panel dang chay T-B14 cb95df53)',
    'ban': 'OTL-30A-AI-1007-v28-AP4I.dpa 6bb70cd0 (dung lai: python _script/ui_g4i.py dung)',
    'commit': ['5916b20 L48 dot H', '2f32633 ban thu T-B11..T-B14', '4209341 L49 AP4I', '41e343a L50 o giay RoR max',
               '2e880b4 tai lieu dem 08/10'],
    'kiem': 'kiem_i: xoa do thi dat (tinh lai bo hang chu giai), tu gian 3 cap dat; kiem_giay 94/107/999 hien du; '
            'rang10_i (10 me tron he AP4I + board ao 6e33f60 x1 + web 6092) dang chay dem 08/10',
    'bao_cao': ['bao-cao/AP4I_phieu-thu-xuong.md', 'bao-cao/RA-SOAT_canh-bao_firmware-vs-AP4I.md',
                'bao-cao/AP4J_thiet-ke_thanh-3-giai-doan.md', 'bao-cao/DE-XUAT_bo-dem-bao-tri.md',
                'bao-cao/DE-XUAT_don-git-113_HMI.md', 'fw-02/README.md'],
    'viec_ke': ['O XUONG: theo bao-cao/AP4I_phieu-thu-xuong.md (buoc 2 Lua $515 la buoc chan)',
                'thanh 3 giai doan: cho duyet thiet ke AP4J, roi dung T-B15 + do px/giay do thi tren HMIApp',
                'cham moc: chay thu-nghiem/AP4/thi_nghiem_b16_cham_moc.py do (6 bien the CurveStyle7)',
                'H0003 1 dong/me: bo ghi 3 kich theo bit (Trigger03=1?) + bang 9.2 ReadBuffer=3 - can thu tren HMIApp',
                'Lua: doc giay moc tre 1 nhip; lay giay tu dong ho HMI $620..$625 (PH-113, PH-114)'],
    'cho_chu_may': ['ĐNTĐ-70 ma 421 to do + chot', 'ĐNTĐ-71 thanh 3 giai doan (vi tri, mau, nhan)',
                    'ĐNTĐ-72 bo dem gio chay bao tri (tan suat tung hang muc)', 'don git 113_HMI (de xuat nhom A-I)',
                    'lenh lay mau byte lenh ve RECTANGLE/CIRCLE trong DIAScreen (go 1 dong) de ve cham moc / thanh giai doan bang macro'],
    'ma_ke': 'PH-117, ĐNTĐ-73',
}

PH = [
    'PH¦PH-113¦AP4.Lua¦Lua the nho ghi giay Drop = 0 (doc $616 ngay luc $614 doi; macro doc W40048 va W40049 bang 2 lan Modbus rieng). '
    'Me 07/10 17:11 (the nho, me so 5)¦Lua ghi me¦Doc so lieu sai¦web du-lieu-me/261007_171148/me.json¦Web tu cuu tu ban ghi 10 s; sua goc o dot HMI sau (doc tre 1 nhip)',
    'PH¦PH-114¦AP4.Lua¦Dong ho giay Lua cham ~6 % (dem 4 vong x 250 ms): BT cham 197 °C luc 557 s theo Lua, firmware bao FCs 594 s¦Lua ghi me¦Sai thoi gian¦so sanh 261007_171148 vs 171232¦Web gian truc gio theo moc firmware; sua goc: lay giay tu $620..$625',
    'PH¦PH-115¦AP4.I6¦O giay RoR max 2:407 GainValue 0.1 chep tu khuon o RoR: 107 s hien "10", 94 hien "9" (kiem_h L48 chi xem vung doi nen lot)¦Man 2¦Hien thi sai¦kiem-H/h_2_ror-1970.png¦DA SUA L50 (41e343a), kiem_giay 94/107/999',
    'PH¦PH-116¦web¦Web keo me tu the nho khi chinh me do con dang ghi truc tiep (cho chot 30 s sau Drop) -> me trung 261007_171148¦Web 6081¦Trung du lieu¦du-lieu-me/261007_171148¦DA SUA o web (bo qua khi GHI.me trung gio); me trung CHUA xoa - cho chu may',
]
DN = [
    'DN¦ĐNTĐ-70¦Ma 421 (bu het muc ma BT khong len) to do + dong chot $990 nhu 414¦Ma doi tho hanh dong ngay (can nhac xa tay)¦Them dong chot + mau 192¦Cho chu may',
    'DN¦ĐNTĐ-71¦Thanh 3 giai doan duoi truc thoi gian man 2 + nhan % o hang chu giai¦Chu may duyet 07/10 (lam thanh 3 giai doan)¦bao-cao/AP4J_thiet-ke_thanh-3-giai-doan.md¦Cho chu may',
    'DN¦ĐNTĐ-72¦Bo dem gio chay dong co + man Bao tri (Lua dem, HMI hien, web xuat mau Maintenance)¦Mau bao cao bao tri can so lieu may chua co¦bao-cao/DE-XUAT_bo-dem-bao-tri.md¦Cho chu may',
]


def main():
    st = json.load(open(F, encoding='utf-8'))
    st['ap4_dot_hi_l48_l50'] = KHOI
    st['ph_ke_tiep'] = 'PH-117'
    json.dump(st, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(HD, 'a', encoding='utf-8') as f:
        for d in PH + DN:
            f.write(d + '\n')
    print('trang-thai: ghi ap4_dot_hi_l48_l50; hang doi +%d dong' % (len(PH) + len(DN)))


if __name__ == '__main__':
    main()
