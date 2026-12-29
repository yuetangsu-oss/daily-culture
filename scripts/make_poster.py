from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import os, json, sys

root = Path(__file__).resolve().parent.parent
date = sys.argv[1]
data = json.loads((root/'data/recommendations.json').read_text())
issue = next(i for i in data['issues'] if i['date'] == date)
W,H=1080,2700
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
# Header: short magazine masthead
d.rectangle((0,0,W,245),fill=green)
d.ellipse((852,-90,1180,238),outline='#44615a',width=2)
d.ellipse((900,-42,1132,190),outline='#44615a',width=2)
d.ellipse((947,5,1085,143),outline='#44615a',width=2)
text(60,37,'CULTURE COMPASS',26,gold,'bold')
text(1020,40,'VOL. '+str(issue['number']).zfill(3),28,gold,'bold','rt')
text(59,90,'每日精神旅行',77,'#f9edce','serif')
text(62,192,date.replace('-',' / '),28,'#d2ded4')
text(1019,192,'电影 · 书籍 · 音乐',28,'#d2ded4','sans','rt')
# Minimal long-image gallery: no synopses or recommendation text.
theme=issue['theme']
themef=fit_font(theme,960,50,30,'serif')
d.text((60,288),theme,font=themef,fill=green,anchor='lt')
d.line((60,361,1020,361),fill='#b8bbae',width=2)
labels={'film':('电影','#3d6357','FILM'),'book':('书籍','#86643b','BOOK'),'song':('音乐','#a05d49','MUSIC')}
bg={'film':'#e4e9db','book':'#ece1cb','song':'#eddfd6'}
for index,item in enumerate(issue['items']):
    top=390+index*723
    label,accent,en=labels[item['type']]
    d.rounded_rectangle((52,top,1028,top+685),radius=16,fill=bg[item['type']])
    # Keep the whole 2:3 cover in view at a generous size.
    rounded_photo(root/item['cover'],(70,top+18),(432,648),12)
    x=537; fit=465
    text(x,top+72,en,25,accent,'bold')
    text(x,top+110,label,33,accent,'bold')
    title='《'+item['title']+'》'; tf=font(54,'serif')
    lines=wrap(title,tf,fit,3)
    for n,line in enumerate(lines):d.text((x-5,top+206+n*66),line,font=tf,fill=ink,anchor='lt')
    pos=top+206+len(lines)*66+26
    # Original titles and creator names are metadata, not descriptions.
    of=font(28)
    for n,line in enumerate(wrap(item.get('original',''),of,fit,3)):
        d.text((x,pos+n*39),line,font=of,fill=muted,anchor='lt')
    pos+=39*len(wrap(item.get('original',''),of,fit,3))+40
    creator=item.get('creator','')
    cf=font(30,'bold')
    for n,line in enumerate(wrap(creator,cf,fit,2)):
        d.text((x,min(pos,top+510)+n*41),line,font=cf,fill=ink,anchor='lt')
    text(x,top+592,str(item.get('year','')),32,accent,'bold')
# Minimal footer with source identity clarification only.
d.line((60,2560,1020,2560),fill='#b8bbae',width=2)
text(60,2593,'yuetangsu-oss.github.io/daily-culture/',27,muted)
text(1020,2596,'原创主题插画 · 非官方封面',23,muted,'sans','rt')
out=root/issue['poster'];out.parent.mkdir(parents=True,exist_ok=True)
im.save(out,quality=89,optimize=True,subsampling=0)
print(out)
