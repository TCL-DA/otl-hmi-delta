"""Xuất hai trạng thái từ đúng hình học v5 đã được duyệt."""
from pathlib import Path
import ast, io, json, zipfile
import cairosvg
from PIL import Image, ImageDraw, ImageFont, ImageChops

ROOT=Path(__file__).parent
SOURCE=ROOT.parent/'261001_HMI-Black-From-Image-v5'
source_code=(SOURCE/'build_icons.py').read_text(encoding='utf-8-sig')
tree=ast.parse(source_code)
icons=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='ICONS' for t in n.targets))
states={'OFF':'#000000','ON':'#D32F2F'}
manifest=[]
for state,color in states.items():
 for folder in ['svg','png-transparent','png-dopsoft-grey','png-dopsoft-white-key']:
  (ROOT/state/folder).mkdir(parents=True,exist_ok=True)
 for stem,(label,geometry) in icons.items():
  geometry=geometry.replace('#000000',color)
  svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128"><title>{label} {state}</title><g fill="{color}" stroke="none" stroke-width="0">{geometry}</g></svg>'
  (ROOT/state/'svg'/f'{stem}_{state}.svg').write_text(svg,encoding='utf-8')
  for size in [64,96,128,256]:
   png=cairosvg.svg2png(bytestring=svg.encode(),output_width=size,output_height=size)
   name=f'{stem}_{state}_{size}.png'
   (ROOT/state/'png-transparent'/name).write_bytes(png)
   if size in [96,128]:
    rgba=Image.open(io.BytesIO(png)).convert('RGBA')
    for folder,bg in [('png-dopsoft-grey','#ECEEEF'),('png-dopsoft-white-key','#FFFFFF')]:
     flat=Image.new('RGB',(size,size),bg)
     flat.paste(rgba,mask=rgba.getchannel('A'))
     flat.save(ROOT/state/folder/name)
  manifest.append({'icon':stem,'label':label,'state':state,'color':color,'sizes':[64,96,128,256]})
# Kiểm tra từng cặp có cùng hình và vùng alpha; không chỉ cùng kích thước.
for stem in icons:
 for size in [64,96,128,256]:
  off=Image.open(ROOT/'OFF'/'png-transparent'/f'{stem}_OFF_{size}.png').convert('RGBA')
  on=Image.open(ROOT/'ON'/'png-transparent'/f'{stem}_ON_{size}.png').convert('RGBA')
  assert off.size==on.size and ImageChops.difference(off.getchannel('A'),on.getchannel('A')).getbbox() is None
  original=Image.open(SOURCE/'png-transparent'/f'{stem}_{size}.png').convert('RGBA')
  assert ImageChops.difference(off,original).getbbox() is None
  for state,color in states.items():
   im=off if state=='OFF' else on
   full=[rgb for rgb in im.getdata() if rgb[3]==255]
   expected=tuple(bytes.fromhex(color[1:]))+(255,)
   assert full and all(rgb==expected for rgb in full)

sheet=Image.new('RGB',(1120,620),'#ECEEEF')
draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',22)
small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
for i,(stem,(label,_)) in enumerate(icons.items()):
 x=i%4*280;y=i//4*310
 draw.text((x+140,y+32),label,anchor='mm',font=font,fill='black')
 for j,state in enumerate(states):
  im=Image.open(ROOT/state/'png-transparent'/f'{stem}_{state}_128.png').convert('RGBA')
  sheet.paste(im,(x+10+j*140,y+72),im)
  draw.text((x+74+j*140,y+235),state,anchor='mm',font=small,fill=states[state])
sheet.save(ROOT/'PREVIEW-OFF-ON.png')
(ROOT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'README.md').write_text('''# Icon v5 — OFF đen / ON đỏ

Ngày 01/10/2026. Giữ nguyên tám hình icon v5 đã được duyệt.

- OFF: đen thuần #000000.
- ON: đỏ #D32F2F.
- Mỗi bộ: 8 SVG và 64 PNG. PNG alpha: 64/96/128/256 px; PNG RGB nền xám #ECEEEF hoặc nền trắng: 96/128 px.
- PREVIEW-OFF-ON.png: xem các cặp cạnh nhau.

## Chuẩn bị DOPSoft / DIAScreen

Import hai PNG cùng cỡ vào Picture Bank. Gán ảnh OFF và ON theo giá trị trạng thái thực của đối tượng; kiểm tra địa chỉ/cấu hình trước khi chọn state 0/1. Chọn PictureStretch=0 khi dùng 1:1. Bản nền xám dùng trên nút #ECEEEF với transparency tắt; bản trắng dùng TransEffect=1, TransColor=#FFFFFF. Không dùng PNG alpha trực tiếp nếu bộ vẽ Delta không trộn alpha.

Cặp OFF/ON có cùng kích thước, vị trí và hình học. Đã kiểm alpha khớp từng cặp, màu phần đặc và ảnh OFF không thay đổi so với v5. Back và Profile cũng có hai màu theo yêu cầu, nhưng là nút điều hướng: không mặc định gán chúng với trạng thái thiết bị chạy/dừng.

Chưa sửa .dpa và chưa thử trên panel thật. Nguồn dựng lại: bộ v5 ở thư mục bên cạnh.
''',encoding='utf-8')
shared=Path('F:/Kho-anh/99_Xuat-Photoshop/00_TAT-CA-ANH-XUAT')
for f in ROOT.rglob('*.png'):
 name=f.relative_to(ROOT).as_posix().replace('/','__')
 (shared/f'261001_hmi-v5-off-on__{name}').write_bytes(f.read_bytes())
with zipfile.ZipFile(ROOT/'HMI-v5-OFF-Black-ON-Red.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ROOT.rglob('*'):
  if f.is_file() and f.suffix!='.zip':z.write(f,f.relative_to(ROOT))
assert zipfile.ZipFile(ROOT/'HMI-v5-OFF-Black-ON-Red.zip').testzip() is None
print('16 SVG, 128 PNG; geometry, colors and ZIP verified:',ROOT)
