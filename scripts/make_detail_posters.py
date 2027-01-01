"""Render each illustrated detail poster at the overview's 2160 × 5472 size."""
import json, sys, re
from PIL import Image, ImageDraw, ImageOps
from make_poster import ROOT, font, INK, PAPER, MUTED

LABEL = {'film':'电影','book':'书籍','song':'音乐'}
W,H,M=2160,5472,160
TW=W-2*M
def wrap(s, face, limit):
    """Wrap at CJK characters, but keep Latin words and numbers intact."""
    lines=[]
    for para in s.splitlines() or ['']:
        tokens=re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:[-’'][A-Za-zÀ-ÖØ-öø-ÿ0-9]+)*|\s+|.", para)
        line=''
        for token in tokens:
            if not line and token.isspace():
                continue
            if line and face.getlength(line+token)>limit:
                if token.isspace():
                    lines.append(line.rstrip());line='';continue
                if token in '。！？，、；：）】》' and len(line)>1:
                    token=line[-1]+token;line=line[:-1]
                if line[-1:] in '（【《“「':
                    token=line[-1]+token;line=line[:-1]
                lines.append(line.rstrip());line=token
            else:
                line+=token
        if line:lines.append(line.rstrip())
    return lines

def render(issue, item, spec, out):
    im=Image.new('RGB',(W,H),PAPER);d=ImageDraw.Draw(im)
    def tx(x,y,text,size,kind='sans',color=INK,align='l'):
        f=font(kind,size); b=f.getbbox(text,anchor='ls')
        d.text((x,y-b[1]),text,font=f,fill=color,anchor={'l':'ls','r':'rs','c':'ms'}[align])
    kind=item['type']
    tx(M,126,'硅基棠',75,'serif')
    tx(W-M,130,f"人间拾光  /  第 {int(issue['number']):03d} 期  /  {LABEL[kind]}",62,'sans',MUTED,'r')
    title=item['title']
    sz=168
    while font('serif',sz).getlength(title)>TW and sz>1:sz-=1
    tx(M,324,title,sz,'serif')
    original=spec.get('display_original',item['original'])
    sz=82
    while font('serif',sz).getlength(original)>TW and sz>1:sz-=1
    tx(M,552,original,sz,'serif',MUTED)
    meta=spec.get('meta',f"{item['creator']} / {item['year']} / {item['region']}")
    sz=65
    while font('sans',sz).getlength(meta)>TW and sz>1:sz-=1
    tx(M,686,meta,sz,'sans',MUTED)
    with Image.open(ROOT/item['cover']) as src:
        photo=ImageOps.fit(src.convert('RGB'),(TW,1035),Image.Resampling.LANCZOS,centering=(.5,.5))
        im.paste(photo,(M,840))
    # Continuous literary prose: no visible categories or headings.
    paragraphs=spec.get('paragraphs') or [s['text'] for s in spec.get('sections',[])]
    if not 2 <= len(paragraphs) <= 5:raise ValueError('详解须为自然连贯的2–5个段落')
    top=2040;bottom=5200
    size=104
    while size>=82:
        face=font('sans',size);row=size+37
        lines=[wrap(para,face,TW) for para in paragraphs]
        heights=[len(ls)*row for ls in lines]
        if sum(heights)+(len(lines)-1)*110<=bottom-top:break
        size-=1
    if size<82:raise ValueError('详情过长，请精简文字，保障手机可读性')
    # Maintain comfortable, natural paragraph spacing; extra paper stays at the end.
    gap=min(205,(bottom-top-sum(heights))//(len(lines)-1))
    y=top
    for i,ls in enumerate(lines):
        for line in ls:
            tx(M,y,line,size,'sans','#35423a');y+=row
        if i<len(lines)-1:y+=gap
    if y>bottom:raise ValueError(f'详情超出底部留白: {y}')
    # Footer uses compact source names; complete links live next to the image.
    caption='资料：'+spec['caption']
    footer=49
    while font('sans',footer).getlength(caption)>TW:footer-=1
    tx(M,5320,caption,footer,'sans',MUTED)
    out.parent.mkdir(parents=True,exist_ok=True)
    im.save(out,quality=95,optimize=True,subsampling=0)
    print(out,im.size,'body',size,'end',y)

def main():
    date=sys.argv[1]
    issue=next(x for x in json.loads((ROOT/'data/recommendations.json').read_text())['issues'] if x['date']==date)
    folder=ROOT/'archive'/date[:4]/date[5:7]/date
    specs=json.loads((folder/'details.json').read_text(encoding='utf-8'))
    if set(specs)!=set(LABEL):raise ValueError('必须含 film, book, song')
    for item in issue['items']:render(issue,item,specs[item['type']],folder/f"{item['type']}-detail.jpg")
if __name__=='__main__':main()
