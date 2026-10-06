"""Dựng bộ icon vector HMI và PNG theo cùng kích thước khung."""
from pathlib import Path
import io, json, zipfile
import cairosvg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
COLOR = '#20252B'
BG = '#ECEEEF'
# Các hình được dựng lại bằng vector, không cắt từ ảnh concept.
ICONS = {
 '01_back': ('Back', '<path d="M99 64H29m28-28L29 64l28 28"/>'),
 '02_profile': ('Open profile', '<path d="M21 95V34q0-7 7-7h25l12 13h34q7 0 7 7v12"/><path d="M21 95l14-36h75l-15 36Z"/>'),
 '03_loader': ('Loader', '<path d="M20 48h72v18L56 83 20 66Z"/><path d="M20 48V35h72v13M31 73v27m49-27v27M56 83v17M92 77q15 0 15-18V24"/><path d="M100 24h14"/>'),
 '04_destoner': ('Destoner', '<path d="M67 26h28v54H77v20H47V83h20Z"/><path d="M60 26h42M47 100h48M33 68V37m-12 14 12-14 12 14"/>'),
 '05_afterburner': ('Afterburner', '<path d="M39 27h50l13 21v36L89 105H39L26 84V48Z"/><path d="M21 48h86v36H21Z"/><path d="M44 73V58m-7 7 7-7 7 7M64 77V62m-7 7 7-7 7 7M84 73V58m-7 7 7-7 7 7"/>'),
 '06_drum-air': ('Drum + Air', '<circle cx="64" cy="64" r="43"/><circle cx="64" cy="64" r="8"/><path d="M59 56V22M57 68 28 85M68 70l27 23M76 35q17 6 21 22M74 46q10 4 13 13M47 40q-13 9-14 24"/>'),
 '07_mixer': ('Mixer', '<circle cx="64" cy="64" r="9"/><path d="M28 91 57 71m14-14 30-29M24 64h31m18 0h31"/><path d="m29 62 9 17 17-15m19 0 17-15 10 17M24 94l9 9M96 24l9 9"/>'),
 '08_cooling': ('Cooling', '<circle cx="64" cy="64" r="43"/><path d="M64 34v60M38 49l52 30M38 79l52-30M56 39l8 8 8-8M56 89l8-8 8 8M38 59l11-3-3-11M82 83l-3-11 11-3M46 83l3-11-11-3M90 59l-11-3 3-11"/>'),
}

for name in ['svg', 'png-transparent', 'png-dopsoft-white-key', 'png-dopsoft-grey']:
 (ROOT/name).mkdir(parents=True, exist_ok=True)
manifest=[]
for stem, (label, geometry) in ICONS.items():
 svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128"><title>{label}</title><g fill="none" stroke="{COLOR}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">{geometry}</g></svg>'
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

- `svg/`: tám bản vector nguồn, viewBox 128×128, màu #20252B.
- `png-transparent/`: PNG alpha 64/96/128/256 px, dùng thiết kế và ứng dụng có trộn alpha.
- `png-dopsoft-white-key/`: PNG RGB nền trắng #FFFFFF, 96/128 px. Import vào Picture Bank; đặt TransEffect=1 và TransColor=#FFFFFF. Màu nền phải khớp tuyệt đối.
- `png-dopsoft-grey/`: PNG RGB nền #ECEEEF, 96/128 px. Dùng nền nút cùng màu và tắt transparency để giữ mép khử răng cưa. Đây là lựa chọn ưu tiên cho panel xám của concept.
- `PREVIEW.png`: xem toàn bộ icon.
- `manifest.json`: mục lục kích thước và màu.
- `build_icons.py`: dựng lại bộ file.

## Dùng trong DOPSoft / DIAScreen

Import PNG vào Picture Bank; SVG là nguồn chỉnh sửa, không mặc định phần mềm nhận SVG. Không dùng PNG alpha trực tiếp khi bộ vẽ Delta không trộn alpha. Các icon cùng khung vuông và nét đồng nhất; chọn cỡ vừa vùng ảnh, không kéo vuông thành chữ nhật. Tắt PictureStretch khi muốn vẽ 1:1. Dùng cùng kích thước cho mọi trạng thái của một đối tượng. Không gán trạng thái chạy/dừng chỉ bằng icon; giữ nhãn chức năng cạnh icon.

Chưa import hoặc thử trên panel thật. Chưa đổi project .dpa. File được dựng mới, không phải trích vector chính xác từ ảnh AI.
''',encoding='utf-8')
for f in (ROOT/'png-dopsoft-grey').glob('*.png'):
 with Image.open(f) as im:
  assert im.mode=='RGB' and im.getpixel((0,0))==(236,238,239)
for f in (ROOT/'png-dopsoft-white-key').glob('*.png'):
 with Image.open(f) as im:
  assert im.mode=='RGB' and im.getpixel((0,0))==(255,255,255)
# Chép PNG vào thư mục ảnh xuất chung theo quy ước kho.
shared=ROOT.parent/'00_TAT-CA-ANH-XUAT'
shared.mkdir(exist_ok=True)
for f in ROOT.rglob('*.png'):
 suffix=f.relative_to(ROOT).as_posix().replace('/','__')
 (shared/f'261001_hmi-grey-icons__{suffix}').write_bytes(f.read_bytes())
with zipfile.ZipFile(ROOT/'HMI-Grey-Icons-v1.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ROOT.rglob('*'):
  if f.is_file() and f.suffix!='.zip': z.write(f,f.relative_to(ROOT))
print('8 SVG; 64 PNG icon; PREVIEW; ZIP:',ROOT)
