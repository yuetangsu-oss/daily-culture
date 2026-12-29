"""Render the journal's portrait sharing poster from one dated issue."""
import json
import os
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1080, 1920
PAPER, INK, MUTED, WHITE = '#f7f6f2', '#20201e', '#605f5a', '#fbf8ee'
LABELS = {'film': '电影', 'book': '书籍', 'song': '音乐'}
NOTO = Path('/usr/share/fonts/opentype/noto')
MAC = Path('/System/Library/Fonts')
FONTS = {
    'serif': os.getenv('CJK_SERIF', NOTO / 'NotoSerifCJK-Bold.ttc'),
    'sans': os.getenv('CJK_SANS', NOTO / 'NotoSansCJK-Regular.ttc'),
}
if sys.platform == 'darwin':
    assets = Path('/System/Library/AssetsV2')
    pingfang = next(assets.glob('com_apple_MobileAsset_Font*/*/AssetData/PingFang.ttc'), None)
    FONTS['sans'] = os.getenv('CJK_SANS', pingfang or MAC / 'STHeiti Light.ttc')
    FONTS['serif'] = os.getenv('CJK_SERIF', MAC / 'Supplemental/Songti.ttc')
FONTS['italic'] = next((p for p in (
    MAC / 'Supplemental/Georgia Italic.ttf',
    Path('/usr/share/fonts/truetype/liberation2/LiberationSerif-Italic.ttf'),
) if p.exists()), FONTS['serif'])


@lru_cache(None)
def font(kind, size):
    path = FONTS[kind]
    # Select Simplified Chinese from macOS and Noto collections.
    index = {'Songti.ttc': 1, 'PingFang.ttc': 3, 'STHeiti Light.ttc': 1}.get(
        Path(path).name, 2 if str(path).endswith('.ttc') else 0)
    try:
        return ImageFont.truetype(str(path), size, index=index)
    except OSError:
        return ImageFont.truetype(str(path), size)


def lines_for(value, face, width):
    if "\n" in value:
        return [line for part in value.splitlines() for line in lines_for(part, face, width)]
    lines, line = [], ''
    for char in value:
        if line and face.getlength(line + char) > width:
            if char in '，。？！、；：）》”' or line[-1] in '（《“':
                lines.append(line[:-1])
                line = line[-1]
            else:
                lines.append(line)
                line = ''
        line += char
    return lines + [line]


def render(issue):
    poster = Image.new('RGB', (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(poster)

    def text(x, y, value, size, kind='sans', color=INK, width=None):
        face = font(kind, size)
        while width and face.getlength(value) > width:
            size -= 1
            if size < 19:
                raise ValueError(f'文字过长，请精简：{value}')
            face = font(kind, size)
        draw.text((x, y), value, font=face, fill=color, anchor='lt')

    def photo(path, x, y, size, center=(.5, .5)):
        with Image.open(ROOT / path) as src:
            poster.paste(ImageOps.fit(src.convert('RGB'), size,
                                      Image.Resampling.LANCZOS, centering=center), (x, y))

    photo('assets/brand/gathering-light.jpg', 0, 0, (WIDTH, 372), (.5, .89))
    text(52, 30, '硅基棠', 31, 'serif', WHITE)
    for i, char in enumerate('人间拾光'):
        draw.text((64 + 105*i, 194), char, font=font('serif', 92), fill=WHITE, anchor='ls')
    text(68, 236, '每日拾取一点人间的光亮与温情。', 27, 'serif', '#e7e2d8')
    text(52, 407, f"第 {issue['number']:03d} 期     {issue['date'].replace('-', ' / ')}", 25, color=MUTED)
    text(50, 452, issue['theme'], 53, 'serif', width=980)

    row_height = (HEIGHT - 546) // 3
    for i, item in enumerate(issue['items']):
        top = 546 + i * row_height
        draw.line((52, top, 1028, top), fill='#c9c7bf')
        left, x = (52, 568) if i % 2 == 0 else (548, 52)
        photo(item['cover'], left, top + (row_height - 270) // 2, (480, 270))
        text(x, top+56, LABELS[item['type']], 24, 'serif', MUTED)
        text(x, top+105, item['title'], 46, 'serif', width=460)
        original = item.get('original', '')
        text(x, top+170, original, 29, 'italic' if original.isascii() else 'sans', MUTED, 460)
        meta = '   '.join(str(item[k]) for k in ('creator', 'year') if item.get(k))
        text(x, top+224, meta, 23, color=MUTED, width=460)
        note = item.get('posterNote') or item['reason']
        for size in range(28, 19, -1):
            lines = lines_for(note, font('sans', size), 460)
            if (len(lines) - 1) * (size + 20) + size <= 144:
                break
        else:
            raise ValueError(f"请缩短《{item['title']}》的 posterNote")
        # Balance the last line without adding another row.
        for width in range(450, 390, -10):
            shorter = lines_for(note, font('sans', size), width)
            if len(shorter) > len(lines):
                break
            lines = shorter
        for n, line in enumerate(lines):
            text(x, top+283+n*(size+20), line, size, color='#34332f')
    return poster


if __name__ == '__main__':
    data = json.loads((ROOT / 'data/recommendations.json').read_text())
    issue = next(i for i in data['issues'] if i['date'] == sys.argv[1])
    out = ROOT / issue['poster']
    out.parent.mkdir(parents=True, exist_ok=True)
    render(issue).save(out, quality=94, optimize=True, subsampling=0)
    print(out)
