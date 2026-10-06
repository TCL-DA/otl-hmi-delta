"""Dựng bộ icon vector HMI và PNG theo cùng kích thước khung."""
from pathlib import Path
import io, json, zipfile
import cairosvg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
COLOR = '#000000'
BG = '#ECEEEF'
# Các hình được dựng lại bằng vector, không cắt từ ảnh concept.
ICONS = {'01_back': ('Back', '<path d="M54 18 10 62q-2 2 0 4l44 44 11-11-27-27h78V56H38l27-27Z"/>'), '02_profile': ('Open profile', '<path fill-rule="evenodd" d="M19 24h29q5 0 9 4l10 10h30q12 0 12 12v9h-9v-9q0-3-3-3H63L50 34H19q-3 0-3 3v62l-9 4V37q0-13 12-13Z"/><path fill-rule="evenodd" d="M33 54h80q10 0 7 10l-14 39q-2 5-8 5H15q-9 0-6-9l14-37q3-8 10-8Zm0 10-13 34h78l13-34Z"/>'), '03_loader': ('Loader', '<path fill-rule="evenodd" d="M10 39h85v26L58 85 10 65ZM20 49v10l38 15 27-15V49Z"/><path d="M19 70h10v35H19ZM80 73h10v32H80ZM53 81h10v24H53ZM29 92h51v10H29Z"/><path fill="none" stroke="#000000" stroke-width="10" d="M93 77q17 0 17-17V17"/>'), '04_destoner': ('Destoner', '<path d="M25 30 9 51h10v25h12V51h10Z"/><path fill-rule="evenodd" d="M62 15h40v10h-5v55H81v25H38V85h26V25h-2ZM74 25v70H48v1h24V70h15V25Z"/>'), '05_afterburner': ('Afterburner', '<path fill-rule="evenodd" d="M37 15h54l16 24h12v51h-12l-16 23H37L21 90H9V39h12Zm-17 34v31h88V49Z"/><path d="M40 53 29 69h7v9h8v-9h7ZM64 62 55 75h6v10h7V75h6ZM87 53 76 69h7v9h8v-9h7Z"/>'), '06_drum-air': ('Drum + Air', '<path fill-rule="evenodd" d="M64 8a56 56 0 1 1 0 112A56 56 0 0 1 64 8Zm0 10a46 46 0 1 0 0 92 46 46 0 0 0 0-92Z"/><path d="M56 19h11v42l36 23-6 10-38-24-38 23-6-10 41-26Z"/><path fill="none" stroke="#000000" stroke-width="5" stroke-linecap="round" d="M77 30q22 7 26 28M77 43q12 5 15 17M37 32v25L22 66"/>'), '07_mixer': ('Mixer', '<circle cx="64" cy="64" r="11"/><path d="m12 101 9 10 34-34-8-8ZM76 51l9 8 31-30-7-11Z"/><path fill-rule="evenodd" d="M10 61h36v10H34l9 12-8 7-13-19H10Zm72 0h14L84 48l9-8 18 21h8v10H82Z"/>'), '08_cooling': ('Cooling', '<path fill-rule="evenodd" d="M64 8a56 56 0 1 1 0 112A56 56 0 0 1 64 8Zm0 9a47 47 0 1 0 0 94 47 47 0 0 0 0-94Z"/><g fill="none" stroke="#000000" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M64 37v54M41 50l46 27M41 77l46-27M54 42l10 9 10-9M54 86l10-9 10 9M42 60l13-4-3-13M76 84l-3-13 13-4M52 84l3-13-13-4M86 60l-13-4 3-13"/></g><circle cx="64" cy="27" r="2.6"/><circle cx="82" cy="32" r="2.6"/><circle cx="96" cy="46" r="2.6"/><circle cx="101" cy="64" r="2.6"/><circle cx="96" cy="82" r="2.6"/><circle cx="82" cy="96" r="2.6"/><circle cx="64" cy="101" r="2.6"/><circle cx="46" cy="96" r="2.6"/><circle cx="32" cy="82" r="2.6"/><circle cx="27" cy="64" r="2.6"/><circle cx="32" cy="46" r="2.6"/><circle cx="46" cy="32" r="2.6"/>')}

for name in ['svg', 'png-transparent', 'png-dopsoft-white-key', 'png-dopsoft-grey']:
 (ROOT/name).mkdir(parents=True, exist_ok=True)
manifest=[]
for stem, (label, geometry) in ICONS.items():
 svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128"><title>{label}</title><g fill="{COLOR}" stroke="none" stroke-width="0" stroke-linecap="round" stroke-linejoin="round">{geometry}</g></svg>'
 (ROOT/'svg'/f'{stem}.svg').write_text(svg, encoding='utf-8')
 for size in [64,96,128,256]:
  png = cairosvg.svg2png(bytestring=svg.encode(),output_width=size,output_height=size)
  (ROOT/'png-transparent'/f'{stem}_{size}.png').write_bytes(png)
  if size in [96,128]:
   rgba=Image.open(io.BytesIO(png)).convert('RGBA')
   for folder, bg in [('png-dopsoft-white-key','#FFFFFF'),('png-dopsoft-grey',BG)]:
    flat=Image.new('RGB',(size,size),bg)
    flat.paste(rgba,mask=rgba.getchannel('A'))
    flat.save(ROOT/folder/f'{stem}_{size}.png')
 manifest.append({'id':stem,'label':label,'viewBox':'0 0 128 128','color':COLOR,'transparent_sizes':[64,96,128,256],'opaque_sizes':[96,128]})

sheet=Image.new('RGB',(1040,540),BG)
draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',23)
for i,(stem,(label,_)) in enumerate(ICONS.items()):
 x=(i%4)*260;y=(i//4)*270
 icon=Image.open(ROOT/'png-transparent'/f'{stem}_256.png').convert('RGBA').resize((180,180),Image.Resampling.LANCZOS)
 sheet.paste(icon,(x+40,y+20),icon)
 draw.text((x+130,y+218),label,font=font,fill=COLOR,anchor='mm')
sheet.save(ROOT/'PREVIEW.png')
(ROOT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'README.md').write_text('''# Bộ 8 icon HMI xám — 01/10/2026

Dựng vector mới theo chức năng của bản concept: Back, Open profile, Loader, Destoner, Afterburner, Drum + Air, Mixer, Cooling. Công tắc Auto loader là widget, không tính vào tám icon.

## File

- `svg/`: tám bản vector nguồn, viewBox 128×128, màu #000000.
- `png-transparent/`: PNG alpha 64/96/128/256 px, dùng thiết kế và ứng dụng có trộn alpha.
- `png-dopsoft-white-key/`: PNG RGB nền trắng #FFFFFF, 96/128 px. Import vào Picture Bank; đặt TransEffect=1 và TransColor=#FFFFFF. Màu nền phải khớp tuyệt đối.
- `png-dopsoft-grey/`: PNG RGB nền #ECEEEF, 96/128 px. Dùng nền nút cùng màu và tắt transparency để giữ mép khử răng cưa. Đây là lựa chọn ưu tiên cho panel xám của concept.
- `PREVIEW.png`: xem toàn bộ icon.
- `manifest.json`: mục lục kích thước và màu.
- `build_icons.py`: dựng lại bộ file.

## Dùng trong DOPSoft / DIAScreen

Import PNG vào Picture Bank; SVG là nguồn chỉnh sửa, không mặc định phần mềm nhận SVG. Không dùng PNG alpha trực tiếp khi bộ vẽ Delta không trộn alpha. Các icon cùng khung vuông và nét đồng nhất; chọn cỡ vừa vùng ảnh, không kéo vuông thành chữ nhật. Tắt PictureStretch khi muốn vẽ 1:1. Dùng cùng kích thước cho mọi trạng thái của một đối tượng. Không gán trạng thái chạy/dừng chỉ bằng icon; giữ nhãn chức năng cạnh icon.

Chưa import hoặc thử trên panel thật. Chưa đổi project .dpa. Phiên bản v4 màu đen thuần: dựng lại đường hình học sạch từ bộ v2; giữ nhận diện mảng đặc, làm mượt vòng tròn, cân đối chi tiết và khoảng trống. Không còn đường biên răng cưa từ ảnh raster. Bộ v2 được giữ riêng để đối chiếu.
''',encoding='utf-8')
for f in (ROOT/'png-dopsoft-grey').glob('*.png'):
 with Image.open(f) as im:
  assert im.mode=='RGB' and im.getpixel((0,0))==(236,238,239)
for f in (ROOT/'png-dopsoft-white-key').glob('*.png'):
 with Image.open(f) as im:
  assert im.mode=='RGB' and im.getpixel((0,0))==(255,255,255)
# Chép PNG vào thư mục ảnh xuất chung theo quy ước kho.
shared=Path('F:/Kho-anh/99_Xuat-Photoshop/00_TAT-CA-ANH-XUAT')
shared.mkdir(exist_ok=True)
for f in ROOT.rglob('*.png'):
 suffix=f.relative_to(ROOT).as_posix().replace('/','__')
 (shared/f'261001_hmi-black-icons-v4__{suffix}').write_bytes(f.read_bytes())
with zipfile.ZipFile(ROOT/'HMI-Black-Icons-v4.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ROOT.rglob('*'):
  if f.is_file() and f.suffix!='.zip': z.write(f,f.relative_to(ROOT))
print('8 SVG; 64 PNG icon; PREVIEW; ZIP:',ROOT)

