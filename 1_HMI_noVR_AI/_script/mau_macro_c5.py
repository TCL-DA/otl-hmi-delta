# -*- coding: utf-8 -*-
"""MACRO MẪU theo Phụ lục C.5 — dùng làm CA ĐÚNG cho bộ gác (test_v28.py, CX-01) và làm điểm xuất phát cho AP3.

Chưa phải sản phẩm bàn giao: AP3 mới đưa macro vào bản v28 và thử 13 kịch bản C.6 trên HMIApp + board ảo. Ở AP2 hai macro
này chỉ chứng minh: bản viết ĐÚNG đặc tả thì ui_macro28.kiem() cho qua, bản sai thì bị chặn (mức E2: mô phỏng trên PC).
"""
import ui_macro28 as MC

# Khối tính khoá START (B3) theo C.5 — thay cho khối 'IF W40022 != 2 … IF W40022 == 2 …' của v26 (dựa số màn, tự ghi W40001)
KHOI_B3 = '''IF {Link2}1@W40001 == 0
	IF {Link2}1@W40023 == 1
		IF {Link2}1@W40119 == 1
			IF {Link2}1@W40008 == 0
				BITOFF ({Link2}1@B3)
			ELSE
				BITON ({Link2}1@B3)
			ENDIF
		ELSE
			#AUTO chua nap ho so: khoa chieu bat START o moi man
			BITON ({Link2}1@B3)
		ENDIF
	ELSE
		IF {Link2}1@W40008 == 0
			BITOFF ({Link2}1@B3)
		ELSE
			BITON ({Link2}1@B3)
		ENDIF
	ENDIF
ELSE
	#Dang co me: nut dung me luon bam duoc (R-SAF-04)
	BITOFF ({Link2}1@B3)
ENDIF'''.split('\n')

# Hai coil mới: B12 khoá đổi chế độ khi đang có mẻ (R-MOD-04) · B13 khoá ô gas khi nguồn gas là hồ sơ (R-MOD-06)
KHOI_B12_B13 = '''IF {Link2}1@W40001 == 1
	BITON ({Link2}1@B12)
ELSE
	BITOFF ({Link2}1@B12)
ENDIF
IF {Link2}1@W40015 == 2
	BITON ({Link2}1@B13)
ELSE
	BITOFF ({Link2}1@B13)
ENDIF'''.split('\n')

# Coil B14 (ĐNTĐ-23, L27): gió / trống đang chạy THEO HỒ SƠ = tự động VÀ đã nạp (W40082 ≠ 0) VÀ chưa xả (W40083 = 0) —
# điều kiện của chữ nguồn "Hồ sơ" / "Profile" trên bộ ± gió, trống, áp hút (NGU-NGHIA mục 8)
KHOI_B14 = '''IF {Link2}1@W40023 == 1
	IF {Link2}1@W40082 == 0
		BITOFF ({Link2}1@B14)
	ELSE
		IF {Link2}1@W40083 == 0
			BITON ({Link2}1@B14)
		ELSE
			BITOFF ({Link2}1@B14)
		ENDIF
	ENDIF
ELSE
	BITOFF ({Link2}1@B14)
ENDIF'''.split('\n')

# Năm coil mới (L29, vòng sửa G3) — chỉ để HIỂN THỊ, firmware đọc B1–B20 nhưng chỉ dùng coil 1–6 (Define.h:918-923):
#   B15 lý do khoá START "Chưa nạp hồ sơ" = rảnh VÀ tự động VÀ W40119 ≠ 1 (ĐNTĐ-29)
#   B16 lý do khoá START "Cửa xả đang mở" = rảnh VÀ W40008 ≠ 0 VÀ không phải B15 (ĐNTĐ-29) — B3 = B15 hoặc B16
#   B17 "Hồ sơ lỗi" ở ô hồ sơ = đang có mẻ (W40001 ≠ 0) VÀ tự động VÀ W40119 ≠ 1 (ĐNTĐ-33 a, PH-77)
#   B18 chấm mốc TP = W40070 ≠ 0 · B19 chấm mốc Xả = W40083 ≠ 0 (ĐNTĐ-33 c; NGU-NGHIA mục 12)
KHOI_B15_B19 = '''IF {Link2}1@W40001 == 0
	IF {Link2}1@W40023 == 1
		IF {Link2}1@W40119 == 1
			BITOFF ({Link2}1@B15)
			IF {Link2}1@W40008 == 0
				BITOFF ({Link2}1@B16)
			ELSE
				BITON ({Link2}1@B16)
			ENDIF
		ELSE
			BITON ({Link2}1@B15)
			BITOFF ({Link2}1@B16)
		ENDIF
	ELSE
		BITOFF ({Link2}1@B15)
		IF {Link2}1@W40008 == 0
			BITOFF ({Link2}1@B16)
		ELSE
			BITON ({Link2}1@B16)
		ENDIF
	ENDIF
	BITOFF ({Link2}1@B17)
ELSE
	BITOFF ({Link2}1@B15)
	BITOFF ({Link2}1@B16)
	IF {Link2}1@W40023 == 1
		IF {Link2}1@W40119 == 1
			BITOFF ({Link2}1@B17)
		ELSE
			BITON ({Link2}1@B17)
		ENDIF
	ELSE
		BITOFF ({Link2}1@B17)
	ENDIF
ENDIF
IF {Link2}1@W40070 == 0
	BITOFF ({Link2}1@B18)
ELSE
	BITON ({Link2}1@B18)
ENDIF
IF {Link2}1@W40083 == 0
	BITOFF ({Link2}1@B19)
ELSE
	BITON ({Link2}1@B19)
ENDIF'''.split('\n')

# Nút START (2:10) theo C.5 dòng 121–129
START = '''IF {Link2}1@W40151 == 1
	IF {Link2}1@W40023 == 1
		IF {Link2}1@W40119 == 1
			{Link2}1@W40001 = 1
		ELSE
			#AUTO chua nap ho so: tu choi bat
			{Link2}1@W40151 = 0
		ENDIF
	ELSE
		IF {Link2}1@W40023 == 0
			IF {Link2}1@W40016 > 0
				IF {Link2}1@W40001 == 0
					#Rang thuong + co o ho so: hoi ghi de
					OPENSCREEN(16)
					{Link2}1@W40151 = 0
				ELSE
					{Link2}1@W40001 = 1
				ENDIF
			ELSE
				{Link2}1@W40001 = 1
			ENDIF
		ELSE
			{Link2}1@W40001 = 1
		ENDIF
	ENDIF
ENDIF
IF {Link2}1@W40151 == 0
	{Link2}1@W40001 = 0
ENDIF'''.split('\n')


def nen(goc):
    """Macro nền C.5 dựng từ bản gốc v26 (goc = danh sách câu chữ của macro nền v26): giữ NGUYÊN mọi dòng ngoài khối tính
    khoá START; thay khối đó bằng KHOI_B3; chèn KHOI_B12_B13, KHOI_B14 và KHOI_B15_B19 (L29) ngay sau khối tính B5. Trả danh sách câu chữ."""
    s = [x.strip() for x in goc]
    a = s.index('IF {Link2}1@W40022 != 2')
    b = s.index('BITON ({Link2}1@B5)', a) - 1                # đầu khối B5 ('IF W40023 == 1'); khối B3 của v26 = [a, b)
    c = s.index('ENDIF', b) + 1                              # hết khối B5
    cu = MC.dich_ghi(MC.phan_tich(goc[a:b]))                 # khối bị thay phải tự cân IF/ENDIF và chỉ ghi B3, W40001, W40151
    duoc = {('{Link2}1@B', 3), ('{Link2}1@W', 40001), ('{Link2}1@W', 40151)}
    if s[b] != 'IF {Link2}1@W40023 == 1' or not cu or {d[:2] for d in cu} - duoc:
        raise MC.LoiMacro('macro nền gốc không đúng bố cục đã biết')
    return list(goc[:a]) + KHOI_B3 + list(goc[b:c]) + KHOI_B12_B13 + KHOI_B14 + KHOI_B15_B19 + list(goc[c:])
