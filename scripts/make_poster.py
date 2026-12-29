from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import os, json, sys

root = Path(__file__).resolve().parent.parent
date = sys.argv[1]
data = json.loads((root/'data/recommendations.json').read_text())
issue = next(i for i in data['issues'] if i['date'] == date)
W,H=1080,1620
paper='#f2ede0'; green='#1c3834'; ink='#27382e'; muted='#52665d'; gold='#d8ac73'
im=Image.new('RGB',(W,H),paper)
d=ImageDraw.Draw(im)
fontbase='/usr/share/fonts/opentype/noto/'
sans=os.getenv('CJK_SANS',fontbase+'NotoSansCJK-Regular.ttc')
bold=os.getenv('CJK_BOLD',fontbase+'NotoSansCJK-Bold.ttc')
serif=os.getenv('CJK_SERIF',fontbase+'NotoSerifCJK-Bold.ttc')
def font(size,kind='sans'):
    p={'sans':sans,'bold':bold,'serif':serif}[kind]
    # The Noto collections list JP/KR/SC/TC/HK; index 2 is SC.
    try:return ImageFont.truetype(p,size,index=2)
    except OSError:return ImageFont.truetype(p,size)
def text(x,y,t,size,color=ink,kind='sans',anchor='lt'):
    d.text((x,y),str(t),font=font(size,kind),fill=color,anchor=anchor)
def fit_font(t,width,maxsize,minsize,kind='sans'):
    while maxsize>minsize and d.textlength(str(t),font=font(maxsize,kind))>width:maxsize-=1
    return font(maxsize,kind)
def wrap(t,f,maxw,maxlines):
    # Keep word groups (including Latin words) intact when possible; CJK wraps at characters.
    import re
    tokens=re.findall(r'[A-Za-z0-9]+(?:[ .’\'-][A-Za-z0-9]+)*|.',str(t),re.S)
    lines=[]; line=''
    for token in tokens:
        if line and d.textlength(line+token,font=f)>maxw:
            lines.append(line.rstrip());line=token.lstrip()
        else:line+=token
    if line:lines.append(line.rstrip())
    if len(lines)>maxlines:
        lines=lines[:maxlines];v=lines[-1]
        while v and d.textlength(v+'…',font=f)>maxw:v=v[:-1]
        lines[-1]=v+'…'
    return lines
def rounded_photo(src,xy,size,radius=14):
    photo=ImageOps.fit(Image.open(src).convert('RGB'),size,method=Image.Resampling.LANCZOS)
    mask=Image.new('L',size,0);ImageDraw.Draw(mask).rounded_rectangle((0,0,size[0]-1,size[1]-1),radius,fill=255)
    im.paste(photo,xy,mask)
# Header
d.rectangle((0,0,W,286),fill=green)
d.ellipse((852,-90,1180,238),outline='#44615a',width=2)
d.ellipse((900,-42,1132,190),outline='#44615a',width=2)
d.ellipse((947,5,1085,143),outline='#44615a',width=2)
text(62,42,'CULTURE COMPASS',25,gold,'bold')
text(1018,43,'VOL. '+str(issue['number']).zfill(3),27,gold,'bold','rt')
text(62,95,'每日精神旅行',66,'#f9edce','serif')
text(65,191,date.replace('-',' / '),31,'#d2ded4')
text(1018,196,'电影 · 阅读 · 音乐',30,'#d2ded4','sans','rt')
# Theme
theme=issue['theme']
themef=fit_font(theme,954,47,30,'serif')
d.text((62,318),theme,font=themef,fill=green,anchor='lt')
d.line((62,387,1018,387),fill='#b8bbae',width=2)
labels={'film':('电影','#3d6357'),'book':('书籍','#86643b'),'song':('音乐','#a05d49')}
for index,item in enumerate(issue['items']):
    top=414+index*350
    label,accent=labels[item['type']]
    d.rounded_rectangle((54,top,1026,top+327),radius=15,fill='#fffdfa',outline='#dcd8cc',width=2)
    rounded_photo(root/(item.get('posterCover') or item['cover']),(72,top+15),(205,297),12)
    x=307
    d.rounded_rectangle((x,top+17,x+80,top+54),radius=5,fill=accent)
    text(x+40,top+24,label,22,'#ffffff','bold','mt')
    text(1004,top+26,str(item.get('year','')),23,muted,'sans','rt')
    title='《'+item['title']+'》'
    titlef=fit_font(title,676,42,27,'serif')
    d.text((x-2,top+73),title,font=titlef,fill=ink,anchor='lt')
    meta=' · '.join([str(v) for v in [item.get('original'),item.get('creator')] if v])
    metaf=fit_font(meta,685,25,18)
    d.text((x,top+131),meta,font=metaf,fill=muted,anchor='lt')
    note=item.get('posterNote') or item['reason']
    f=font(28)
    for n,line in enumerate(wrap(note,f,682,4)):
        d.text((x,top+178+n*36),line,font=f,fill=ink,anchor='lt')
# footer
d.line((62,1478,1018,1478),fill='#b8bbae',width=2)
text(62,1501,'世界很大，每天认识一点。',28,green,'bold')
text(62,1550,'yuetangsu-oss.github.io/daily-culture/',24,muted)
text(1018,1551,'原创主题插画 · 非官方封面',22,muted,'sans','rt')
out=root/issue['poster'];out.parent.mkdir(parents=True,exist_ok=True)
im.save(out,quality=89,optimize=True,subsampling=0)
print(out)
