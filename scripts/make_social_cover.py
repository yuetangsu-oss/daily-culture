from PIL import Image,ImageOps,ImageDraw
from pathlib import Path
import argparse
import json
from make_poster import ROOT as root, font

parser = argparse.ArgumentParser(description='Render the approved 3:4 social media cover for one issue.')
parser.add_argument('date')
parser.add_argument('--output', type=Path)
parser.add_argument('--crop-x', type=float, help='Horizontal crop center (0–1).')
parser.add_argument('--image', type=Path, help='Optional alternate existing issue photo.')
args = parser.parse_args()
issue = next((x for x in json.loads((root/'data/recommendations.json').read_text(encoding='utf-8'))['issues'] if x['date'] == args.date), None)
if issue is None:
    parser.error('未找到该日期的期次')
theme = issue['theme'].replace('\n','')
date_label = f"第 {int(issue['number']):03d} 期  /  {args.date.replace('-', '.')}"
film = next(i for i in issue['items'] if i['type'] == 'film')
photo_path = args.image or root/film['cover']
crop_x = args.crop_x if args.crop_x is not None else {'2026-12-28':.65,'2026-12-29':.0,'2026-12-30':1.0,'2026-12-31':.73}.get(args.date,.73)
if not 0 <= crop_x <= 1:
    parser.error('--crop-x 必须在 0 与 1 之间')
theme_size = 83
while font('serif',theme_size).getlength(theme) + len(theme)-1 > 854 and theme_size > 1:
    theme_size -= 1
if theme_size < 56:
    parser.error('主题太长，请使用含义一致的简短主题，禁止折成两行')

ink='#1d352e'; muted='#615747'
im=Image.new('RGB',(1080,1440),'#f7f6f2')
d=ImageDraw.Draw(im)
def tx(x,y,s,size,kind='serif',fill=ink,align='left',tracking=0):
 f=font(kind,size); width=f.getlength(s)+tracking*(len(s)-1)
 x=x-(width/2 if align=='center' else width if align=='right' else 0)
 baseline=y-f.getbbox(s,anchor='ls')[1]
 if tracking:
  for c in s:
   d.text((round(x),baseline),c,font=f,fill=fill,anchor='ls'); x+=f.getlength(c)+tracking
 else: d.text((round(x),baseline),s,font=f,fill=fill,anchor='ls')
tx(68,80,'硅基棠',42,tracking=2)
with Image.open(root/'assets/brand/light-vignette.png') as art:
 mark=ImageOps.contain(art.convert('RGBA'),(153,153),Image.Resampling.LANCZOS)
 im.paste(mark,(855,172),mark)
tx(540,183,'人间拾光',142,'serif',ink,'center',8)
tx(540,354,'每日拾取一点人间的光亮与温情',49,'serif',ink,'center',1)
tx(540,477,'AI 优选小众书影音  每日一影一书一歌',48,'sans',ink,'center')
with Image.open(photo_path) as src:
 photo=ImageOps.fit(src.convert('RGB'),(944,690),Image.Resampling.LANCZOS,centering=(crop_x,.5))
 overlay=Image.new('L',photo.size)
 overlay.putdata([round(255*.66*max(0,min(1,((.78 if args.date=='2026-12-31' else 1.18)-x/944)/.64))*max(0,min(1,(y/690-.38)/.37))) for y in range(690) for x in range(944)])
 photo.paste('#172019',(0,0,*photo.size),overlay)
 im.paste(photo,(68,545))
tx(110,1038,date_label,39,'sans','#fbf8ee','left')
tx(110,1109,theme,theme_size,'serif','#fbf8ee','left',1)
out = args.output or root/'archive'/args.date[:4]/args.date[5:7]/args.date/'social-cover.jpg'
out.parent.mkdir(parents=True,exist_ok=True)
im.save(out,quality=95,optimize=True,subsampling=0)
print(out,im.size,out.stat().st_size)
