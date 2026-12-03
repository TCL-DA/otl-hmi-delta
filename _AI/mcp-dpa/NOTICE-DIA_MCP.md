# Phan gop tu repo DIA_MCP_Sever (30/09/2026)

Nguon: <https://github.com/SangTDH-HT/DIA_MCP_Sever> (tac gia SangTDH-HT).
Repo do **khong co file LICENSE** tai thoi diem lay ve - xem muc "Ban quyen" duoi.

## Lay nhung gi

| Cua repo do | Vao day |
|---|---|
| `dpa/picbank.py` - giai ma bank anh `DOP-100IMAGE1.0` | `dpa_picbank.py` (viet lai theo mo hinh byte cua bo nay, them xuat PNG + ve SVG) |
| `dpa/editor.py` - dieu khien cua so DIAScreen | `dpa_editor.py` (giu nguyen thuat toan, docstring dich sang tieng Viet) |
| `dpa/edit.py` - luat `nPartsID` + thu tu section khi them doi tuong | ap vao `dpa_writer.py` (`used_part_ids` / `new_part_id`) va `t_anh.op_el_import` |
| `import_icons.py` - cach gan anh cho doi tuong (`PIB Name` + `Picture Name`) | `t_anh.op_el_set_picture` |
| `render_dpa.py` - ve anh bank khi render | `dpa_writer.render()` |
| `assets/lucide/*.svg` - 40 icon | `assets/lucide/` (Lucide, giay phep ISC) |
| `skills/diascreen/` - so tay DIAScreen 1.6.1 viet gon tieng Viet | `~/.claude/skills/dopsoft-dpa/references/diascreen/` |
| `skills/delta-hmi-style/SKILL.md` | `.../references/phong-cach-hmi-delta.md` |
| `docs/kien-thuc-dpa.md` | `.../references/kien-thuc-dpa-dia.md` |

## Khong lay

Server MCP `dpa_mcp.py` cua repo do (24 cong cu) - moi cong cu deu da co ban manh hon
trong bo nay, va no chay theo kieu "mo project roi giu trong bo nho", trai voi kieu
khong trang thai (`path` + `out` moi lan goi) cua bo nay. Cac `build_*.py` la script
dung man cho mot may cu the, khong phai cong cu dung chung.

## Sua lai so voi ban goc

- **Do rong so thu tu anh**: ban goc ghi cung 5 chu so (`f"{prefix}{index:05d}"`).
  Tren project that cua O Tesla la **3 chu so** (`HMI-OTL-ROASTER094`). Nay tu suy tu
  ten dang co trong file (`pic_name` / `name_width`).
- Them xuat anh ra PNG (ban goc chi them anh vao, khong lay ra duoc).
- Them ve SVG -> PNG ngay trong cong cu (ban goc rasterise san ngoai).

## Ban quyen

Repo nguon chua cong bo giay phep. Phan giai ma dinh dang `.dpa` la **su that ky thuat**
(khong ai giu ban quyen duoc), nen phan nay ghi lai bang code cua minh la sach. Rieng
`dpa_editor.py` bam sat cach lam cua ban goc. Neu dinh dua bo nay len repo cong khai thi
**hoi tac gia xin giay phep truoc**, hoac viet lai `dpa_editor.py` tu dau.

Icon Lucide: giay phep ISC, dung thoai mai, giu ban quyen goc.

## Dot gop thu hai (02/10/2026) - commit b0ff042 + 004d96b

| Cua repo do | Vao day |
|---|---|
| `dpa/macro.py`: `fmov_statement`, `fillasc_statement`, `_COMPARE['<=']=0x4D` | `dpa_macro_compiler.py` - viet lai theo kien truc `_line()` cua bo nay; da doi chieu TRUNG BYTE voi ham goc |
| `render_dpa.py`: ve theo `--lang` / `--state`, canh doc theo bit align, chu nhieu dong | `dpa_writer.render(lang=, state=)` + cong cu `dpa_preview` |
| `skills/diascreen/references/`: alarm.md, history.md, macro.md, security-oplog.md | chep nguyen (4 nhom kien thuc da kiem 30/09-01/10) |
| `skills/diascreen/references/buttons.md` | GOP TAY: lay ban moi (phat hien CloseScreen/CLOSESUBSCREEN) nhung GIU ket luan Style=3 cua bo nay |
| `skills/delta-hmi-style/SKILL.md`, `docs/kien-thuc-dpa.md`, `docs/quy-trinh-lam-viec.md` | `references/phong-cach-hmi-delta.md`, `kien-thuc-dpa-dia.md`, `quy-trinh-lam-viec-sang.md` |
| `assets/lucide/*.svg` | 12 icon moi -> `assets/lucide/` (tong 52) |

### Khong lay (van giu nguyen ly ban dau)

- 15 script `build_*.py` + `silo_*.py` + `bind_plc.py`: dung rieng cho may Silo cua Sang.
- Khung `04 0f 07 01/02` cho phep tru/nhan: bo nay da ghi duoc bang dang bieu thuc
  `0500008e` (hoc tu 11 file that), khong doi.

### Cho lai Sang

- `buttons.md` ben do con ghi "Da kiem: nut khong anh luon ra xam #B4B4B4, khong doi
  mau duoc bang khoa". **Sai** - nguyen nhan la `Style=3` (Invisible) nen Delta khong
  son mat nut; dat Style 0/1/2 + du `FgFillColor`/`FgFillStopColor0`/`FgFillStopColor1`
  la co mau (kiem 01/10/2026).
- Hai muc "Chua lam" ben do bo nay da lam duoc: ghi lenh bit (`BITON`/`BITOFF`) va vong
  lap (`LABEL`/`CALL`/`GOTO LABEL`); them khoa moi vao section (`setk` noi vao cuoi khoi).

### Ban quyen - CHUA GIAI QUYET

Repo nguon **van chua co LICENSE** (kiem lai 02/10/2026). Giu nguyen canh bao o tren.
