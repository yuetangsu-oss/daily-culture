"""One illustrated long-form detail card per film/book/song, 1080×1440."""
from pathlib import Path
import json, sys
from PIL import Image, ImageDraw, ImageOps
from make_poster import ROOT, font, INK, PAPER, MUTED

LABEL = {'film':'电影','book':'书籍','song':'音乐'}
M=68
def wrap(s, face, limit):
    lines=[]; line=''
    for c in s:
        if line and face.getlength(line+c)>limit:
            if c in '。！？，、；：）】》' and len(line)>1:
                c=line[-1]+c; line=line[:-1]
            lines.append(line);line=c
        else: line+=c
    if line:lines.append(line)
    return lines

def render(issue, item, spec, out):
    im=Image.new('RGB',(1080,1440),PAPER);d=ImageDraw.Draw(im)
    def tx(x,y,text,size,kind='sans',color=INK,align='l'):
        f=font(kind,size); b=f.getbbox(text,anchor='ls')
        d.text((x,y-b[1]),text,font=f,fill=color,anchor={'l':'ls','r':'rs','c':'ms'}[align])
    kind=item['type']
    tx(M,48,'硅基棠',36,'serif');tx(1012,50,f"人间拾光  /  {int(issue['number']):03d}  /  {LABEL[kind]}",32,'sans',MUTED,'r')
    title=item['title']
    sz=79
    while font('serif',sz).getlength(title)>944:sz-=1
    tx(M,116,title,sz,'serif')
    tx(M,218,spec.get('display_original',item['original']),40,'serif',MUTED)
    meta=spec.get('meta',f"{item['creator']} / {item['year']} / {item['region']}")
    sz=31
    while font('sans',sz).getlength(meta)>944:sz-=1
    tx(M,273,meta,sz,'sans',MUTED)
    with Image.open(ROOT/item['cover']) as src:
        photo=ImageOps.fit(src.convert('RGB'),(944,396),Image.Resampling.LANCZOS,centering=(.5,.5))
        im.paste(photo,(M,326))
    sections=spec['sections']
    if len(sections)!=3:raise ValueError('每张详情图必须包含三个内容部分')
    size=35
    while size>=30:
        face=font('sans',size); row=size+12
        lines=[wrap(s['text'],face,944) for s in sections]
        height=sum(39+13+len(ls)*row+21 for ls in lines)
        if height<=620:break
        size-=1
    if size<30:raise ValueError('详情太长，请精简文字，保障手机可读性')
    y=756
    for s,ls in zip(sections,lines):
        tx(M,y,s['heading'],36,'serif',INK);y+=52
        for line in ls:tx(M,y,line,size,'sans','#35423a');y+=row
        y+=21
    if y>1376:raise ValueError(f'详情超出底部留白: {y}')
    caption='资料：'+spec['caption']
    footer=26
    while font('sans',footer).getlength(caption)>944:footer-=1
    tx(M,1390,caption,footer,'sans',MUTED)
    out.parent.mkdir(parents=True,exist_ok=True)
    im.save(out,quality=95,optimize=True,subsampling=0)
    print(out,im.size, 'body',size, 'end',y)

def main():
    date=sys.argv[1]
    issue=next(x for x in json.loads((ROOT/'data/recommendations.json').read_text())['issues'] if x['date']==date)
    folder=ROOT/'archive'/date[:4]/date[5:7]/date
    specs=json.loads((folder/'details.json').read_text(encoding='utf-8'))
    if set(specs)!=set(LABEL):raise ValueError('必须含 film, book, song')
    for item in issue['items']:render(issue,item,specs[item['type']],folder/f"{item['type']}-detail.jpg")
if __name__=='__main__':main()
