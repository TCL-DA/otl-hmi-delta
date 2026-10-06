# -*- coding: utf-8 -*-
"""L40 (06/10/2026): ghi chỗ dừng vào trang-thai.json (khối ap4_be_thi_cong_06_10). Chạy lại được."""
import json
import os

HS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(HS, 'trang-thai.json')


def main():
    st = json.load(open(F, encoding='utf-8'))
    b = st['ap4_be_thi_cong_06_10']
    b['trang_thai'] = 'DOT B XONG; DOT C: BO GAC DA MO + NUT XAC NHAN DA THU (L40) - CHUA DUNG MAN NAO (chu may tao session moi)'
    b['dot_c_l40'] = {
        'bo_gac': 'ui_guard2: them_man (C-MAN-01 man 21 <- 10, C-MAN-02 man 22 <- 23), canh_bao_chot (ALM-05d: $990, ma 401..430, '
                  'nguon W40041), nhu_mau (phan tu goc o file vi du Delta, dung ma bam) cho ALM-05b',
        'nut_xac_nhan': 'nut dat gia tri 1.7 nhap tu "Alarm function - EN.dpa" man 8 #26 (sha ae60464b551a5f77): _script/ui_g4c.py nhap_nut17 '
                        '(chen khoi ngon ngu 1 + FgFill dung cho, xoa macro chu thich); HMIApp 12/12 thu-nghiem/AP4/thi_nghiem_nut_17.py '
                        '(chot 410, giu khi ma ve 0, cham -> $990 = 0, ma con thi macro chot lai, VI hien "Xac nhan da xem")',
        'test': 'test_v28 don-vi 286/286 (xem thu-nghiem/AP2/ket-qua_don-vi.json); gac AP4B 0/0/0; moc thu_vien_AP4C; B0 DAT',
        'script': ['script/sua_cho_phep_l40.py', 'script/ghi_moc_l40.py', 'script/ghi_tt_l40.py'],
    }
    b['dot_c_viec_ke'] = [
        'dung dot C trong _script/ui_g4c.py (them chuoi(dot) giong ui_g4b, MAN_DOT C = 10, 21, 23, 22): man 10 tab Bang so (9.2 v26) + man 21 tab Do thi '
        '(chep 10, thay 9.2 bang do thi doc cung bo dem lich su - can muc them_phan_tu cho 9.x); man 23 theo mockup 06: tab Canh bao + man 22 tab Thao tac '
        '(9.5) - chon man nao giu 9.5 phai doc mockup 06 truoc',
        'canh bao chot: noi 12 dong 276..287 cho ma 401..412 (ban sao dong 264..275, AlarmVar=$990, chu "CHO XAC NHAN <ma> ..." EN/VI) + macro ALM-05m '
        '(IF W40041 >= 401 va <= 430 -> $990 = W40041, noi cuoi ClockMacro) - cach noi khoi [Alarm] xem test_v28._dong_alarm/_noi_alarm',
        'nut Xac nhan: G4C.nhap_nut17(..., "$990", 0, "Acknowledge", "Xac nhan da xem", ini_v26) tren man 23/22, roi Kit dat kieu v28',
        'sau dung: gac (kieu gom 10, 21, 22, 23), bien dich, cham HMIApp, soi anh; roi D, E',
    ]
    b['ma_ke'] = 'DNTD-66, PH-105'
    json.dump(st, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ok')


if __name__ == '__main__':
    main()
