
---

# PHAN B — LOI UI/UX SOI BANG MAT (bo sung, may khong bat duoc)

> Da loai het "###"/"####" vi do chi la o chua co du lieu song khi render — KHONG tinh la loi.
> Anh tung man: thu muc `screens/` (screen_<n>.png) + anh VNC truc tiep.

## B1. Khoang trong / bo cuc lech (dead space, mat can doi)
B01. Man 1 (Main menu MANUAL): noi dung chi chiem ~70% be ngang, phia phai bo trong.
B02. Man 7 (Save profile): chi dung NUA TRAI man, nua phai trong tron.
B03. Man 14 (Preheat): noi dung don nua trai, nua phai trong ~60% man.
B04. Man 21 & 22 (menu kieu cu): chi dung ~55% be ngang trai, nua phai trong.
B05. Hop thoai dinh goc trai-tren, KHONG can giua, vung trong menh mong: man 8, 11, 16, 17, 18, 20.

## B2. Icon xau / mo / vo net / thieu icon
B06. Man 9: icon Menu (anh panel), Brightness (mat troi), AutoEscape (toggle) la bitmap MO/VO NET.
B07. Man 25: 3 cong tac gat (Auto flame cut-off, Premix burner, Vacuum pressure control) bitmap vo net.
B08. Man 22: toggle "Auto loader" bitmap vo net.
B09. Man 9: 2 o "Date&Time" va "Log" TRONG icon (chi co khung).
B10. Man 7: thumbnail ho so = hop den 1 vach trang — vo nghia, khong doc duoc.
B11. Nut Back/mui ten la bitmap pixel hoa, vo net: man 10, 21, 22, 23.
B12. Icon but chi (edit) nho, mo: man 2, 3, 4, 6, 21, 22.

## B3. Icon dieu huong kho phan biet
B13. Bo nut Back / Next / Exit dung CUNG icon mui ten 2 chieu giong het nhau — khong phan biet duoc: man 5, 24, 25.
B14. "Exit" khong nen la mui ten 2 chieu (khong goi y "thoat").
B15. Man 9, 30: nut dieu huong mui ten doi DON, KHONG co nhan.

## B4. Chong chu / chong nhan (soi mat, bo sung lint)
B16. Man 2 & 31 (MANUAL): tieu de "MANUAL" TROI NOI goc phai, khong nam trong header bar.
B17. Man 2 & 31: nhan "[ DO_T..." / "[ DO THI RANG ]" bi CAT.
B18. Man 2 & 31: nhan "Set drum speed" va "Set airflow speed" CHONG len nhau.
B19. Man 2 & 31: don vi "Pa" va "%" chong thanh "P/a".
B20. Man 2 & 31: "Set burner - Hand" chong voi o "Hand".
B21. Man 31: "Roasting time" hien HAI gia tri phut:giay chong nhau.
B22. Man 3 (AUTO): tieu de "AUTO" troi noi; "---" lac long canh no.
B23. Man 3: hang moc "Charge/TP/DE/FCs/DEV/DROP" qua chat, so chong nhau.
B24. Man 4 (Preheat): chu "Hand" hien HAI LAN chong nhau.
B25. Man 4: cac cum "Set temp" lech cao do, khong canh hang.
B26. Man 4: khoi trang bo goc THUA phia sau cum Airflow/Burner.
B27. Man 4: "Airflow - 60 %" chu nho chong icon but chi.
B28. Man 6/12/13 (Profile list): cot Time chong 2 gia tri, cot Date chong 3-4 gia tri len nhau.
B29. Man 6/12/13: bang Statistics chong 2 cot so (123.4 de len 123.123).
B30. Man 14: "123.4 %" troi chong nhan "Set time".
B31. Man 16: so "123.4" co QUA TO so voi dong chu, lech baseline, cham dong thong bao.
B32. Man 19: so TARGET/LIVE/%MATCH lech baseline giua 3 cot.
B33. Man 20: "123.4" de len don vi "%"; thanh tien trinh dat DUOI nut Close (sai thu tu doc).

## B5. Tuong phan kem (soi mat)
B34. Man 19: tieu de "ROAST PROFILE COMPARISON" vang nhat tren nen xam — gan nhu khong doc duoc.
B35. Man 19: nhan "TOTAL ROAST" cam nhat tren xam — mo.
B36. Hop thoai (8,11,16,17,18,20): chu thong bao mau xam nhat, co nho — kho doc.

## B6. Kho hieu / thieu chuc nang
B37. Man 10 (History): TRONG TRON, chi co nut Back — thieu bang lich su.
B38. Man 23 (Operation logging): TRONG TRON, chi co nut Back — thieu Operation Log Table.
B39. Man 8: xoa ho so CHI co nut "Delete", KHONG co Cancel/No — bam nham la mat.
B40. Man 11: xoa TAT CA ho so CHI co "Delete all", KHONG co Cancel — nguy hiem hon.
B41. Man 30: nhan viet tat kho hieu: "W ThresHigh / DifHigh / DifMedium / DifLow".
B42. Man 1: o "PROFILE" co vien giong o NHAP nhung thuc ra la tieu de — gay nham.
B43. Man 1 & 21: "Net weight 61.7 kg" kem o nho TRONG canh "kg" — khong ro cong dung.
B44. O trang thua dau dong thong bao (thieu icon info) lap o man 16, 17, 18.
B45. Man 2/3/31: 1 o nut TRONG (giua Escape va Drop); nut Ignition trong icon o trang thai MANUAL.

## B7. Trung lap / khong nhat quan
B46. Man 2 ~ 31 trung gan het (MANUAL main lap 2 lan); man 6 ~ 12 ~ 13 lap.
B47. Man 21, 22 (menu nut CAM kieu cu) con sot, lech phong cach voi man 1 (nut trang).
B48. "Switch to AUTO" (man 1) vs "Switch to auto" (man 21/22) — hoa/thuong khong nhat quan.
B49. Man 6/19: bang tong nau/dat bo goc, lech style the trang phang o cac man Setup.
B50. Man 5/24/25: o nhap cung co cho "##" lan "#####" — khong khop so chu so.
B51. 6 man mo coi (4, 7, 19, 21, 22, 31) khong noi dieu huong.
